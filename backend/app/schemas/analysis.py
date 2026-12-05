from .common import *
from .simulation import SimulationOverrides
from pydantic import model_validator
class Risk(SchemaModel):
    id:str
    title:str
    description:str
    category:RiskCategory
    severity:RiskSeverity
    probability:Probability|None=None
    detected_month:Month|None=None
    metric:MetricKey|None=None
    observed_value:float|None=None
    threshold_value:float|None=None
    affected_parameters:list[ParameterKey]=[]
    evidence:list[str]=Field(min_length=1)
class RecommendationDraft(SchemaModel):
    id:str
    title:str
    description:str
    rationale:str
    addressed_risk_ids:list[str]=[]
    proposed_overrides:SimulationOverrides
    @model_validator(mode='after')
    def check(self):
        if not self.proposed_overrides.model_dump(exclude_none=True): raise ValueError('Override required')
        return self
class MetricImpact(SchemaModel):
    metric:MetricKey
    baseline_value:float|None
    projected_value:float|None
    absolute_change:float|None
    relative_change:float|None
    improved:bool|None
class Recommendation(RecommendationDraft):
    verified:bool=False
    impacts:list[MetricImpact]=[]
    verification_time_ms:NonNegativeFloat|None=None
class TornadoItem(SchemaModel):
    parameter:ParameterKey
    label:str
    metric:MetricKey
    baseline_parameter_value:float
    low_parameter_value:float
    high_parameter_value:float
    baseline_metric_value:float
    low_metric_value:float
    high_metric_value:float
    low_impact:float
    high_impact:float
    sensitivity:NonNegativeFloat
class AnalysisResult(SchemaModel):
    risks:list[Risk]
    recommendations:list[Recommendation]
    tornado:list[TornadoItem]
