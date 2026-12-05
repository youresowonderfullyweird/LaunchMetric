from typing import Annotated, Self
from pydantic import Field, model_validator
from app.schemas import RecommendationDraft, MetricImpact, MetricKey, SimulationRequest, SimulationOverrides
from app.schemas.common import SchemaModel
from app.schemas.api import VerifiedRecommendation
from app.engine import simulate, detect_risks
from app.engine.sensitivity import get_parameter_values
from .provider import LLMProvider, validated_json
from .prompts import ADVISE_PROMPT
from time import perf_counter

class DraftList(SchemaModel):
    recommendations: Annotated[list[RecommendationDraft],Field(min_length=5,max_length=5)]
    @model_validator(mode='after')
    def distinct(self) -> Self:
        if len({r.proposed_overrides.model_dump_json() for r in self.recommendations}) != 5:
            raise ValueError('Five distinct changes required')
        return self

def fallback_drafts(request: SimulationRequest) -> list[RecommendationDraft]:
    values = {k.value:v for k,v in get_parameter_values(request).items()}
    changes = [('price',values['price']*1.1,'Test higher pricing'),('supply_cost',values['supply_cost']*.85,'Negotiate supply costs'),('marketing',values['marketing']*.8,'Reduce acquisition spend'),('capital',values['capital']*1.2+1,'Increase capital'),('competitor_aggression',values['competitor_aggression']*.8,'Reduce competitive exposure')]
    return [RecommendationDraft(id=f'fallback-{i}',title=title,description=title,rationale='Illustrative lever; feasibility must be validated.',proposed_overrides=SimulationOverrides.model_validate({key:value})) for i,(key,value,title) in enumerate(changes,1)]

def advise(request: SimulationRequest, provider: LLMProvider | None = None) -> list[VerifiedRecommendation]:
    request = request.model_copy(update={"runs":1000})
    baseline = simulate(request)
    risks = detect_risks(request,baseline)
    generated = validated_json(provider,ADVISE_PROMPT,{'request':request.model_dump(mode='json'),'kpis':baseline.kpis.model_dump(mode='json'),'risks':[r.model_dump(mode='json') for r in risks],'schema':DraftList.model_json_schema()},DraftList)
    candidates = generated.recommendations if generated else fallback_drafts(request)
    output = []
    for draft in candidates:
        updated = request.model_copy(deep=True)
        overrides = request.overrides.model_dump(exclude_none=True)
        overrides.update(draft.proposed_overrides.model_dump(exclude_none=True))
        updated.overrides = SimulationOverrides.model_validate(overrides)
        start = perf_counter()
        try:
            projected = simulate(updated)
        except ValueError:
            # Invalid event combinations must not be reported as verified.
            if generated:
                return advise(request,None)
            raise
        old = baseline.montecarlo.survival_probability
        new = projected.montecarlo.survival_probability
        delta = new-old
        impact = MetricImpact(metric=MetricKey.SURVIVAL_PROBABILITY,baseline_value=old,projected_value=new,absolute_change=delta,relative_change=delta/old if old else None,improved=delta>0)
        output.append(VerifiedRecommendation(**draft.model_dump(),verified=True,impacts=[impact],verification_time_ms=(perf_counter()-start)*1000,verified_impact=delta))
    return sorted(output,key=lambda r:r.verified_impact,reverse=True)
