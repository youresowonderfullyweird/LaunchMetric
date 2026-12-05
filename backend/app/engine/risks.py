import numpy as np
from app.schemas import *
from .simulate import simulate,trajectories,first

def diagnostics(r):
    o,i=trajectories(r,'realistic');z={k:v[0] for k,v in o.items()}; contribution=np.divide(z['revenue']*z['margin'],z['customers'],out=np.zeros(36),where=z['customers']>0);payback=np.divide(z['cac'],contribution,out=np.full(36,np.inf),where=contribution>0);return z,i,payback

def detect_risks(r,result=None):
    result=result or simulate(r);k=result.kpis.realistic;z,i,payback=diagnostics(r);risks=[]
    def add(id,title,category,severity,month,value,threshold,detail):
        risks.append(Risk(id=id,title=title,description=detail,category=category,severity=severity,detected_month=month,observed_value=float(value) if value is not None and np.isfinite(value) else None,threshold_value=threshold,evidence=[detail]))
    if k.runway_months is not None and k.runway_months<6:add('liquidity_risk','Critical liquidity risk','cash_flow','critical',k.cash_out_month,k.runway_months,6,f'Runway {k.runway_months} months')
    from .simulate import monthly_inputs
    _,x=monthly_inputs(r);m=first((x['marketing']>0)&(payback>12))
    if m:add('acquisition_risk','Unsustainable acquisition','acquisition','high',m,payback[m-1],12,'Estimated CAC payback exceeds 12 months')
    m=first(z['margin']<.3)
    if m:add('gross_margin_risk','Low gross margin','profitability','high',m,z['margin'][m-1],.3,'Unit gross margin below 30%')
    if k.runway_months is not None and (k.break_even_month is None or k.break_even_month>k.runway_months):add('funding_gap','Funding gap','cash_flow','critical',k.cash_out_month,k.break_even_month,k.runway_months,f'Additional cash needed through first operating break-even or horizon: {max(0,-min(i,z["cash"][:k.break_even_month or 36].min())):,.0f} {result.currency}')
    share=np.divide(z['fixed'],z['revenue'],out=np.where(z['fixed']>0,np.inf,0.),where=z['revenue']>0);m=first(share>.6)
    if m:add('operating_leverage_risk','High fixed costs','cost','high',m,share[m-1],.6,'Fixed costs exceed 60% of revenue')
    churn=r.assumptions.funnel.monthly_churn_rate.value
    if churn>.08:add('retention_risk','High churn','retention','high',1,churn,.08,'Monthly churn exceeds 8%')
    net=k.total_profit-r.assumptions.capital.setup_cost.value
    if net<0:add('net_loss','Projected loss after setup','profitability','high',None,net,0,f'36-month net result after setup: {net:,.0f} {result.currency}')
    if k.total_revenue==0:add('no_revenue','No projected revenue','demand','critical',1,0,0,'No revenue is generated under current demand and acquisition assumptions')
    m=first(z['margin']<=0)
    if m:add('negative_unit_margin','Non-positive unit margin','pricing','critical',m,z['margin'][m-1],0,'Selling price does not cover variable costs')
    m=first(z['unmet_units']>0)
    if m:add('capacity_limit','Capacity constraint','capacity','medium',m,z['unmet_units'][m-1],0,'Estimated orders exceed fulfilment capacity')
    s=result.montecarlo.survival_probability
    if s<.5:add('failure_risk','High insolvency risk','cash_flow','critical',first(np.array(result.montecarlo.monthly_survival_probability)<.5),s,.5,f'Conditional survival probability {s:.1%}')
    assessment=r.assumptions.idea_assessment
    if assessment is None:
        add('idea_unvalidated','Commercial viability not assessed','demand','high',None,None,None,'No completed idea assessment. Validate the problem, willingness to pay and distribution before relying on projections.')
    else:
        for d in assessment.dimensions:
            if d.status!='plausible':
                add('idea_'+d.dimension,d.dimension.replace('_',' ').capitalize()+' validation risk','demand','high' if d.status=='weak' else 'medium',None,None,None,d.reason+' Validation experiment: '+d.validation_test)
    if not r.assumptions.funnel.conversion_rate.evidence_ids:
        add('unverified_conversion','Unverified customer conversion','acquisition','high',None,None,None,'Conversion is an estimate, not observed paying customer behavior. Run a paid pilot.')
    if result.kpis.worst.total_profit-r.assumptions.capital.setup_cost.value<0:
        add('downside_loss','Loss in downside scenario','profitability','high',None,result.kpis.worst.total_profit-r.assumptions.capital.setup_cost.value,0,'Downside scenario loses money after setup, even if cash remains available.')
    if k.break_even_month is None:
        add('never_break_even','No operating break-even','profitability','high',None,None,None,'No non-negative operating month in the realistic forecast.')
    return sorted(risks,key=lambda x:(x.severity!='critical',x.detected_month or 37))
