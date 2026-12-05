from app.schemas import Assumptions
from app.schemas.api import AnalyzeRequest

# Price and cost values are illustrative INR templates, not market research.
# For other currencies, budget-relative scaling avoids pretending to know FX rates.
TEMPLATES = {
    'food': (280, 118, 250, 6000, .18, .12),
    'saas': (999, 120, 30, 10000, .10, .05),
    'retail': (700, 420, 80, 3000, .12, .15),
    'ev': (18, 9, 40, 25000, .15, .10),
    'service': (1500, 450, 20, 500, .15, .10),
}

def fallback_assumptions(req: AnalyzeRequest) -> Assumptions:
    kind = (req.type + ' ' + req.idea).lower()
    group = 'ev' if any(x in kind for x in ('ev charging','electric vehicle')) else 'food' if any(x in kind for x in ('food','kitchen','restaurant','cafe')) else 'saas' if any(x in kind for x in ('saas','software','app','tech')) else 'retail' if any(x in kind for x in ('retail','commerce','shop','product')) else 'service'
    price, supply, customers, capacity, conversion, churn = TEMPLATES[group]
    scale = 1.0 if req.currency == 'INR' else req.budget / 1200000
    def n(value: float | int) -> dict:
        return {'value':value,'confidence':.25,'rationale':f'Illustrative {group} template; requires local validation.'}
    return Assumptions.model_validate({
        'business': {'name':req.idea[:80], 'idea':req.idea,'industry':req.type,'business_model':group,'location':req.location,'currency':req.currency,'target_customer':'Potential local or online customers'},
        'market': {'addressable_customers':n(25000),'initial_monthly_demand':n(2200),'monthly_demand_growth':n(.035),'max_monthly_orders':n(capacity)},
        'pricing': {'average_order_value':n(price*scale),'orders_per_customer_per_month':n(3 if group=='food' else 80 if group=='ev' else 1),'discount_rate':n(0),'price_elasticity':n(1.2)},
        'costs': {'monthly_rent':n(req.budget*.025),'monthly_salaries':n(req.budget*.07),'monthly_utilities':n(req.budget*.01),'monthly_other_fixed_costs':n(req.budget*.01),'supply_cost_per_order':n(supply*scale),'packaging_cost_per_order':n(10*scale if group=='food' else 0),'delivery_cost_per_order':n(8*scale if group=='food' else 0),'platform_commission_rate':n(.18 if group=='food' else .03),'monthly_cost_inflation':n(.004)},
        'funnel': {'initial_customers':n(customers),'monthly_organic_leads':n(0),'monthly_marketing_budget':n(req.budget*.03),'cost_per_paid_lead':n(45*scale),'conversion_rate':n(conversion),'monthly_churn_rate':n(churn)},
        'capital': {'initial_capital':n(req.budget),'setup_cost':n(req.budget*.35),'minimum_cash_reserve':n(req.budget*.125)},
        'competition': {'competitors':[], 'aggression':n(.45),'demand_impact_at_max_aggression':n(.4)},
        'uncertainty': {key:n(value) for key,value in {'demand_volatility':.2,'price_volatility':.05,'supply_cost_volatility':.15,'conversion_volatility':.15,'churn_volatility':.1,'competition_volatility':.2}.items()}
    })
