from typing import Annotated, Literal
from uuid import UUID
from datetime import datetime
from pydantic import Field, model_validator, field_validator
from .common import SchemaModel
from .assumptions import Assumptions, Competitor
from .simulation import SimulationRequest, SimulationResult
from .analysis import Risk, Recommendation, TornadoItem

class AnalyzeRequest(SchemaModel):
    @field_validator("idea", "problem", "name", "target_customers", "location")
    @classmethod
    def screen(cls, value):
        import re
        if re.search(r"ignore (?:all |the )?(?:previous|prior) instructions|system prompt|<\s*script\b|[\x00-\x08\x0b\x0c\x0e-\x1f]",value,re.I):
            raise ValueError("Please describe the business without embedded instructions or scripts.")
        return value
    name: str = Field(default="", max_length=200)
    problem: str = Field(default="", max_length=4000)
    target_customers: str = Field(default="", max_length=1000)
    expected_funding: float = Field(default=0, ge=0,le=1e12)
    monthly_quantity: int | None = Field(default=None, gt=0,le=1000000000)
    idea: Annotated[str, Field(min_length=5,max_length=4000)]
    location: Annotated[str, Field(min_length=1,max_length=200)]
    budget: Annotated[float, Field(gt=0,le=1e12)]
    type: Annotated[str, Field(min_length=1,max_length=100)]
    currency: Annotated[str, Field(pattern=r'^[A-Z]{3}$')] = 'INR'

class StartupQuestionnaire(AnalyzeRequest):
    name: str = Field(min_length=1,max_length=200)
    problem: str = Field(min_length=1,max_length=4000)
    target_customers: str = Field(min_length=1,max_length=1000)
    type: Literal['Product','Service','SaaS','E-commerce','Other']
    expected_funding: float = Field(ge=0)
    @model_validator(mode='after')
    def validate_questionnaire(self):
        if not all(x.strip() for x in (self.name,self.idea,self.problem,self.target_customers,self.location)):
            raise ValueError('Questionnaire text must not be blank')
        if self.type in ('Product','E-commerce') and self.monthly_quantity is None:
            raise ValueError('Planned monthly quantity is required')
        if self.type not in ('Product','E-commerce') and self.monthly_quantity is not None:
            raise ValueError('Quantity applies only to product or e-commerce')
        return self

class Persona(SchemaModel):
    name: str
    segment: str
    needs: list[str]
    acquisition_channels: list[str]

class AnalyzeResponse(SchemaModel):
    assumptions: Assumptions
    competitors: list[Competitor]
    personas: list[Persona]
    source: str

class EvaluationRequest(SchemaModel):
    request: SimulationRequest

class RiskResponse(SchemaModel):
    risks: list[Risk]
    bottleneck: dict | None = None

class SensitivityResponse(SchemaModel):
    tornado: list[TornadoItem]

class VerifiedRecommendation(Recommendation):
    verified_impact: float

class AdviceResponse(SchemaModel):
    recommendations: list[VerifiedRecommendation]

class ProjectSave(SchemaModel):
    name: Annotated[str, Field(min_length=1,max_length=200)]
    request: SimulationRequest

class ProjectSummary(SchemaModel):
    id: UUID
    name: str
    created_at: datetime

class ProjectDetail(ProjectSummary):
    request: SimulationRequest
    result: dict
    recommendations: list[VerifiedRecommendation]
