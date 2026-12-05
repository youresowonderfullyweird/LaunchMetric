from typing import Self
from pydantic import model_validator
from app.schemas import Assumptions, Competitor
from app.schemas.common import SchemaModel
from .provider import LLMProvider, validated_json
from .prompts import COMPETITORS_PROMPT

class CompetitorList(SchemaModel):
    competitors: list[Competitor]
    @model_validator(mode='after')
    def check_share(self) -> Self:
        if sum(c.estimated_market_share.value for c in self.competitors)>1:
            raise ValueError('Total share exceeds one')
        return self

def generate_competitors(a: Assumptions, provider: LLMProvider | None) -> list[Competitor]:
    generated = validated_json(provider, COMPETITORS_PROMPT, {'business':a.business.model_dump(),'schema':CompetitorList.model_json_schema()}, CompetitorList)
    if generated and generated.competitors:
        return generated.competitors
    if a.competition.competitors:
        return a.competition.competitors
    return [Competitor.model_validate({'name':name,'positioning':position,'estimated_average_order_value':{'value':a.pricing.average_order_value.value*factor,'confidence':.2,'rationale':'Hypothetical benchmark'},'estimated_market_share':{'value':share,'confidence':.2,'rationale':'Illustrative share, not measured'}}) for name,position,factor,share in [('Budget alternative','Low price',.8,.25),('Premium alternative','Quality',1.3,.15)]]
