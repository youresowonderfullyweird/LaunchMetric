from typing import Annotated
from pydantic import Field
from app.schemas.common import SchemaModel
from app.schemas import Assumptions
from app.schemas.api import Persona
from .provider import LLMProvider, validated_json
from .prompts import PERSONAS_PROMPT

class PersonaList(SchemaModel):
    personas: Annotated[list[Persona], Field(min_length=3,max_length=3)]

def generate_personas(a: Assumptions, provider: LLMProvider | None) -> list[Persona]:
    result = validated_json(provider, PERSONAS_PROMPT, {'business':a.business.model_dump(),'schema':PersonaList.model_json_schema()}, PersonaList)
    if result:
        return result.personas
    return [Persona(name=name,segment=a.business.target_customer,needs=[need],acquisition_channels=[channel]) for name,need,channel in [('Budget buyer','Affordability','Search'),('Convenience buyer','Easy access','Social media'),('Quality buyer','Reliability','Referrals')]]
