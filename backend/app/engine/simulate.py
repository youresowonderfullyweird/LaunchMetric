"""Vectorized trajectories; monthly loop only. Units are orders, subscriptions or kWh."""
from time import perf_counter
import numpy as np
from app.schemas import *
MONTHS=36

def get_parameter_values(r:SimulationRequest)->dict[ParameterKey,float]:
    a=r.assumptions
    base=[a.market.initial_monthly_demand.value,a.pricing.average_order_value.value,a.funnel.monthly_marketing_budget.value,a.costs.supply_cost_per_order.value,a.competition.aggression.value,a.capital.initial_capital.value]
    return {k:float(getattr(r.overrides,k.value) if getattr(r.overrides,k.value) is not None else v) for k,v in zip(ParameterKey,base)}

def monthly_inputs(r):
    values=get_parameter_values(r)
    x={k.value:np.full(36,v) for k,v in values.items()}; x['capital']=np.zeros(36)
    for e in r.events:
        arr=x[e.parameter.value]; sl=slice(e.start_month-1,e.end_month or 36)
        if e.operation=='add': arr[sl]+=e.value
        elif e.operation=='multiply': arr[sl]*=e.value
        else: arr[sl]=e.value
    if any(not np.isfinite(v).all() or (v<0).any() for v in x.values()) or (x['price']<=0).any() or (x['competitor_aggression']>1).any(): raise ValueError('Invalid effective event parameters')
    return values,x

def trajectories(r:SimulationRequest,mode='mc'):
    a=r.assumptions; v,x=monthly_inputs(r); n=r.runs if mode=='mc' else 1
    rng=np.random.default_rng(r.seed); shape=(n,36)
    def lognoise(s): return rng.lognormal(-s*s/2,s,shape)
    u=a.uncertainty; f=a.funnel; c=a.costs; p=a.pricing; m=a.market
    if mode=='mc':
        demand=lognoise(u.demand_volatility.value); cost=lognoise(u.supply_cost_volatility.value); price_noise=lognoise(u.price_volatility.value); conv_noise=lognoise(u.conversion_volatility.value); churn=rng.normal(f.monthly_churn_rate.value,f.monthly_churn_rate.value*u.churn_volatility.value,shape); innovations=rng.normal(0,u.competition_volatility.value/4,shape); war=rng.integers(0,36,n); war=np.where(rng.random(n)<v[ParameterKey.COMPETITOR_AGGRESSION],war,-1)
    else:
        dm,cm,cd={'best':(1.25,.9,-.02),'realistic':(1,1,0),'worst':(.65,1.2,.04)}[mode]; demand=np.full(shape,dm);cost=np.full(shape,cm);price_noise=conv_noise=np.ones(shape);churn=np.full(shape,f.monthly_churn_rate.value+cd);innovations=np.zeros(shape);war=np.full(n,5 if mode=='worst' else -1)
    if mode=='mc' and a.idea_assessment is not None:
        # Persistent market-fit uncertainty, not independent monthly noise alone.
        # Explicit planning stress prior, not an empirically calibrated distribution.
        fit=rng.uniform(.1,1.5,(n,1))
        conv_noise=conv_noise*fit
        cost=cost*rng.uniform(.9,1.35,(n,1))
    out={k:np.zeros(shape) for k in ('customers','revenue','cost','profit','cash','units','unmet_units','cac','margin','fixed')}
    customers=np.full(n,float(f.initial_customers.value)); initial=v[ParameterKey.CAPITAL]-a.capital.setup_cost.value; cash=np.full(n,initial); pressure=np.full(n,x['competitor_aggression'][0]*(.15 if mode=='best' else .5)); fixed=sum(getattr(c,k).value for k in ('monthly_rent','monthly_salaries','monthly_utilities','monthly_other_fixed_costs')); ref=p.average_order_value.value
    if a.competition.competitors: ref=float(np.mean([z.estimated_average_order_value.value for z in a.competition.competitors]))
    for t in range(36):
        price=x['price'][t]*price_noise[:,t]; inflation=(1+c.monthly_cost_inflation.value)**t; pressure=np.clip(pressure+innovations[:,t]*x['competitor_aggression'][t]+(war==t)*x['competitor_aggression'][t]*.6,0,x['competitor_aggression'][t]); potential=np.minimum(m.addressable_customers.value,x['demand'][t]*(1+m.monthly_demand_growth.value)**t*demand[:,t]); conversion=np.clip(f.conversion_rate.value*conv_noise[:,t],0,1); leads=x['marketing'][t]/(f.cost_per_paid_lead.value*cost[:,t]*(1+.02*customers/1000))+f.monthly_organic_leads.value; new=np.minimum(potential,leads*conversion*(price/ref)**(-p.price_elasticity.value)*(1-pressure*a.competition.demand_impact_at_max_aggression.value)); retained=customers*(1-np.clip(churn[:,t],0,.95)); customers=np.minimum(m.addressable_customers.value,retained+new); requested=customers*p.orders_per_customer_per_month.value; units=np.minimum(requested,m.max_monthly_orders.value); net=price*(1-p.discount_rate.value); revenue=units*net; variable=(x['supply_cost'][t]+c.packaging_cost_per_order.value+c.delivery_cost_per_order.value)*inflation*cost[:,t]+net*c.platform_commission_rate.value; fc=fixed*inflation*cost[:,t]; total=fc+x['marketing'][t]+units*variable; profit=revenue-total; cash=cash+profit+x['capital'][t]; cac=np.divide(x['marketing'][t],new,out=np.full(n,np.inf),where=new>0); margin=np.divide(net-variable,net,out=np.zeros(n),where=net>0)
        for k,z in zip(out,(customers,revenue,total,profit,cash,units,requested-units,cac,margin,fc)):out[k][:,t]=z
    if not all(np.isfinite(out[k]).all() for k in ('cash','profit','cost','revenue','customers')): raise ValueError('Simulation overflow')
    return out,initial

def survival(out,initial):return np.mean(np.logical_and.accumulate(out['cash']>=0,axis=1)&(initial>=0),axis=0)
def first(mask):
    ix=np.flatnonzero(mask);return int(ix[0]+1) if ix.size else None

def simulate(r:SimulationRequest)->SimulationResult:
    start=perf_counter(); scenarios={}; kpis={}
    for name in ('best','realistic','worst'):
        o,i=trajectories(r,name); z={k:o[k][0] for k in ('customers','revenue','cost','profit','cash','units','unmet_units')};scenarios[name]=ScenarioResult(**{k:v.tolist() for k,v in z.items()}); ruin=1 if i<0 else first(z['cash']<0); rev=float(z['revenue'].sum()); profit=float(z['profit'].sum());burn=np.maximum(-z['profit'],0);kpis[name]=ScenarioKPIs(total_revenue=rev,total_cost=float(z['cost'].sum()),total_profit=profit,final_cash=z['cash'][-1],minimum_cash=min(i,float(z['cash'].min())),final_customers=z['customers'][-1],average_monthly_burn=burn.mean(),monthly_burn=burn[0],runway_months=ruin-1 if ruin else None,break_even_month=first(z['profit']>=0),cash_out_month=ruin,profit_margin=profit/rev if rev else None)
    o,i=trajectories(r); s=survival(o,i); bands={}
    for k in ('customers','revenue','cost','profit','cash'):
        q=np.percentile(o[k],[10,50,90],axis=0);bands[k]=PercentileBand(p10=q[0].tolist(),p50=q[1].tolist(),p90=q[2].tolist())
    mask=o['profit']>=0; months=np.where(mask.any(axis=1),mask.argmax(axis=1)+1,0); counts=np.bincount(months,minlength=37); cumulative=np.cumsum(counts[1:]); quant={f'p{q}':int(np.searchsorted(cumulative,np.ceil(r.runs*q/100))+1) if cumulative[-1]>=np.ceil(r.runs*q/100) else None for q in (10,50,90)}
    mc=MonteCarloResult(runs=r.runs,bands=MonteCarloBands(**bands),survival_probability=s[-1],monthly_survival_probability=s.tolist(),monthly_ruin_probability=(1-s).tolist(),break_even_month_distribution=BreakEvenDistribution(monthly_counts=[BreakEvenMonthCount(month=j,count=int(counts[j])) for j in range(1,37)],never_count=int(counts[0]),percentiles=BreakEvenPercentiles(**quant)))
    return SimulationResult(currency=r.assumptions.business.currency,scenarios=ScenarioResults(**scenarios),montecarlo=mc,kpis=SimulationKPIs(**kpis,survival_probability=s[-1],break_even_probability=1-counts[0]/r.runs),execution_time_ms=(perf_counter()-start)*1000)
