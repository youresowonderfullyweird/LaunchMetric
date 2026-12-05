from typing import Literal
from .common import *
from .assumptions import Assumptions
from pydantic import model_validator
SIMULATION_MONTHS=36
MONTE_CARLO_RUNS=1000
MonthlySeries=Annotated[list[float],Field(min_length=36,max_length=36)]
class SimulationOverrides(SchemaModel):
    demand:NonNegativeFloat|None=None
    price:PositiveFloat|None=None
    marketing:NonNegativeFloat|None=None
    supply_cost:NonNegativeFloat|None=None
    competitor_aggression:Probability|None=None
    capital:NonNegativeFloat|None=None
class SimulationEvent(SchemaModel):
    name:NonEmptyString
    parameter:ParameterKey
    operation:EventOperation
    value:float
    start_month:Month
    end_month:Month|None=None
    @model_validator(mode='after')
    def check(self):
        if self.end_month is not None and self.end_month<self.start_month: raise ValueError('Invalid event interval')
        if self.operation!='add' and self.value<0: raise ValueError('Negative multiplier or set')
        if self.parameter=='capital' and (self.operation!='add' or self.value<=0 or self.end_month!=self.start_month): raise ValueError('Capital event must be positive one-month addition')
        return self
class SimulationRequest(SchemaModel):
    assumptions:Assumptions
    overrides:SimulationOverrides=Field(default_factory=SimulationOverrides)
    events:list[SimulationEvent]=Field(default_factory=list,max_length=50)
    seed:int=Field(42,ge=0,le=4294967295)
    runs:Literal[500,1000]=1000
class ScenarioResult(SchemaModel):
    customers:MonthlySeries
    revenue:MonthlySeries
    cost:MonthlySeries
    profit:MonthlySeries
    cash:MonthlySeries
    units:MonthlySeries
    unmet_units:MonthlySeries
class ScenarioResults(SchemaModel):
    best:ScenarioResult
    realistic:ScenarioResult
    worst:ScenarioResult
class PercentileBand(SchemaModel):
    p10:MonthlySeries
    p50:MonthlySeries
    p90:MonthlySeries
class MonteCarloBands(SchemaModel):
    customers:PercentileBand
    revenue:PercentileBand
    cost:PercentileBand
    profit:PercentileBand
    cash:PercentileBand
class BreakEvenMonthCount(SchemaModel):
    month:Month
    count:NonNegativeInt
class BreakEvenPercentiles(SchemaModel):
    p10:Month|None
    p50:Month|None
    p90:Month|None
class BreakEvenDistribution(SchemaModel):
    monthly_counts:list[BreakEvenMonthCount]
    never_count:NonNegativeInt
    percentiles:BreakEvenPercentiles
class MonteCarloResult(SchemaModel):
    runs:Literal[500,1000]
    bands:MonteCarloBands
    survival_probability:Probability
    monthly_survival_probability:list[Probability]
    monthly_ruin_probability:list[Probability]
    break_even_month_distribution:BreakEvenDistribution
class ScenarioKPIs(SchemaModel):
    total_revenue:float
    total_cost:float
    total_profit:float
    final_cash:float
    minimum_cash:float
    final_customers:float
    average_monthly_burn:float
    monthly_burn:float
    runway_months:int|None
    break_even_month:Month|None
    cash_out_month:Month|None
    profit_margin:float|None
class SimulationKPIs(SchemaModel):
    best:ScenarioKPIs
    realistic:ScenarioKPIs
    worst:ScenarioKPIs
    survival_probability:Probability
    break_even_probability:Probability
class SimulationResult(SchemaModel):
    months:Literal[36]=36
    currency:str
    scenarios:ScenarioResults
    montecarlo:MonteCarloResult
    kpis:SimulationKPIs
    execution_time_ms:NonNegativeFloat
