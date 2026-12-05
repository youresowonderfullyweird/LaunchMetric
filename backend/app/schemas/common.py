from enum import Enum
from typing import Annotated, Generic, TypeVar
from pydantic import BaseModel, ConfigDict, Field
class SchemaModel(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False,validate_assignment=True)
Probability=Annotated[float,Field(ge=0,le=1)]
NonNegativeFloat=Annotated[float,Field(ge=0)]
PositiveFloat=Annotated[float,Field(gt=0)]
NonNegativeInt=Annotated[int,Field(ge=0)]
PositiveInt=Annotated[int,Field(gt=0)]
GrowthRate=Annotated[float,Field(ge=-1,le=1)]
Month=Annotated[int,Field(ge=1,le=36)]
NonEmptyString=Annotated[str,Field(min_length=1)]
T=TypeVar('T')
class NumericAssumption(SchemaModel,Generic[T]):
    value:T
    confidence:Probability
    rationale:NonEmptyString
    evidence_ids:list[str]=[]
class ScenarioName(str,Enum):
    BEST='best'; REALISTIC='realistic'; WORST='worst'
class ParameterKey(str,Enum):
    DEMAND='demand'; PRICE='price'; MARKETING='marketing'; SUPPLY_COST='supply_cost'; COMPETITOR_AGGRESSION='competitor_aggression'; CAPITAL='capital'
class EventOperation(str,Enum):
    MULTIPLY='multiply'; ADD='add'; SET='set'
class RiskSeverity(str,Enum):
    LOW='low'; MEDIUM='medium'; HIGH='high'; CRITICAL='critical'
class RiskCategory(str,Enum):
    CASH_FLOW='cash_flow'; DEMAND='demand'; PRICING='pricing'; COST='cost'; COMPETITION='competition'; ACQUISITION='acquisition'; RETENTION='retention'; CAPACITY='capacity'; PROFITABILITY='profitability'
class MetricKey(str,Enum):
    SURVIVAL_PROBABILITY='survival_probability'; FINAL_CASH='final_cash'; TOTAL_REVENUE='total_revenue'; TOTAL_PROFIT='total_profit'; RUNWAY_MONTHS='runway_months'; BREAK_EVEN_MONTH='break_even_month'; MONTHLY_BURN='monthly_burn'
