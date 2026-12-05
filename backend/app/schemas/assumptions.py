from typing import Literal
from .common import *
from pydantic import model_validator
class BusinessAssumptions(SchemaModel):
    name:NonEmptyString
    idea:NonEmptyString
    industry:NonEmptyString
    business_model:NonEmptyString
    location:NonEmptyString
    currency:NonEmptyString
    target_customer:NonEmptyString
    problem:str=""
    expected_funding:NonNegativeFloat=0
    monthly_quantity:PositiveInt|None=None
    business_type:str=""
class MarketAssumptions(SchemaModel):
    addressable_customers:NumericAssumption[PositiveInt]
    initial_monthly_demand:NumericAssumption[NonNegativeFloat]
    monthly_demand_growth:NumericAssumption[GrowthRate]
    max_monthly_orders:NumericAssumption[PositiveInt]
class PricingAssumptions(SchemaModel):
    average_order_value:NumericAssumption[PositiveFloat]
    orders_per_customer_per_month:NumericAssumption[PositiveFloat]
    discount_rate:NumericAssumption[Probability]
    price_elasticity:NumericAssumption[NonNegativeFloat]
class CostAssumptions(SchemaModel):
    monthly_rent:NumericAssumption[NonNegativeFloat]
    monthly_salaries:NumericAssumption[NonNegativeFloat]
    monthly_utilities:NumericAssumption[NonNegativeFloat]
    monthly_other_fixed_costs:NumericAssumption[NonNegativeFloat]
    supply_cost_per_order:NumericAssumption[NonNegativeFloat]
    packaging_cost_per_order:NumericAssumption[NonNegativeFloat]
    delivery_cost_per_order:NumericAssumption[NonNegativeFloat]
    platform_commission_rate:NumericAssumption[Probability]
    monthly_cost_inflation:NumericAssumption[GrowthRate]
class FunnelAssumptions(SchemaModel):
    initial_customers:NumericAssumption[NonNegativeInt]
    monthly_organic_leads:NumericAssumption[NonNegativeFloat]
    monthly_marketing_budget:NumericAssumption[NonNegativeFloat]
    cost_per_paid_lead:NumericAssumption[PositiveFloat]
    conversion_rate:NumericAssumption[Probability]
    monthly_churn_rate:NumericAssumption[Probability]
class CapitalAssumptions(SchemaModel):
    initial_capital:NumericAssumption[PositiveFloat]
    setup_cost:NumericAssumption[NonNegativeFloat]
    minimum_cash_reserve:NumericAssumption[NonNegativeFloat]
class UncertaintyAssumptions(SchemaModel):
    demand_volatility:NumericAssumption[Probability]
    price_volatility:NumericAssumption[Probability]
    supply_cost_volatility:NumericAssumption[Probability]
    conversion_volatility:NumericAssumption[Probability]
    churn_volatility:NumericAssumption[Probability]
    competition_volatility:NumericAssumption[Probability]
class Competitor(SchemaModel):
    name:NonEmptyString
    positioning:NonEmptyString
    estimated_average_order_value:NumericAssumption[PositiveFloat]
    estimated_market_share:NumericAssumption[Probability]
class CompetitionAssumptions(SchemaModel):
    competitors:list[Competitor]
    aggression:NumericAssumption[Probability]
    demand_impact_at_max_aggression:NumericAssumption[Probability]
class Evidence(SchemaModel):
    id:NonEmptyString
    field:NonEmptyString
    source:NonEmptyString
    url:str=''
    date:str=''
    value:float
    unit:NonEmptyString
    kind:Literal['user_record','user_source','estimate','web_snippet']='user_source'
    notes:str=''
class IdeaDimension(SchemaModel):
    dimension:Literal['problem','willingness_to_pay','differentiation','distribution','monetization','feasibility']
    status:Literal['weak','uncertain','plausible']
    reason:NonEmptyString
    validation_test:NonEmptyString
class IdeaAssessment(SchemaModel):
    summary:NonEmptyString
    dimensions:list[IdeaDimension]=Field(min_length=6,max_length=6)
    @model_validator(mode='after')
    def unique_dimensions(self):
        if len({d.dimension for d in self.dimensions})!=6: raise ValueError('Six distinct dimensions required')
        return self
class Assumptions(SchemaModel):
    idea_assessment:IdeaAssessment|None=None
    business:BusinessAssumptions
    market:MarketAssumptions
    pricing:PricingAssumptions
    costs:CostAssumptions
    funnel:FunnelAssumptions
    capital:CapitalAssumptions
    competition:CompetitionAssumptions
    uncertainty:UncertaintyAssumptions
    evidence:list[Evidence]=[]
    @model_validator(mode='after')
    def check(self):
        if max(self.market.initial_monthly_demand.value,self.funnel.initial_customers.value)>self.market.addressable_customers.value: raise ValueError('Demand/customers exceed addressable market')
        if sum(c.estimated_market_share.value for c in self.competition.competitors)>1.000000001: raise ValueError('Competitor share exceeds 100%')
        return self
