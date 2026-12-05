from app.schemas import Assumptions
from app.schemas.api import AnalyzeRequest, AnalyzeResponse
from .provider import LLMProvider, validated_json
from .prompts import ANALYZE_PROMPT
from .fallback import fallback_assumptions
from .competitors import generate_competitors
from .personas import generate_personas

def analyze_idea(req: AnalyzeRequest, provider: LLMProvider | None = None, progress=lambda *args: None) -> AnalyzeResponse:
    progress("profile", "running", "Building business assumptions from questionnaire")
    a = validated_json(provider, ANALYZE_PROMPT, {'input':req.model_dump(),'schema':Assumptions.model_json_schema()}, Assumptions)
    source = 'llm' if a is not None else 'fallback'
    if a is None:
        a = fallback_assumptions(req)
    a.capital.initial_capital.value = req.budget
    a.business.currency = req.currency
    a.business.location = req.location
    a.business.idea = req.idea
    a.business.name = req.name or a.business.name
    a.business.target_customer = req.target_customers or a.business.target_customer
    a.business.problem = req.problem
    a.business.expected_funding = req.expected_funding
    a.business.monthly_quantity = req.monthly_quantity
    a.business.business_type = req.type
    if req.monthly_quantity is not None and req.type.lower() in ("product", "e-commerce"):
        a.market.max_monthly_orders.value = req.monthly_quantity
        a.market.max_monthly_orders.rationale = "User-stated planned monthly production capacity; not verified demand."
    progress("profile", "done", "Gemini estimates" if source == "llm" else "Illustrative fallback estimates")
    # Never trust evidence or confidence invented by the model.
    a.evidence = []
    for section in (a.market,a.pricing,a.costs,a.funnel,a.capital,a.competition,a.uncertainty):
        for value in section.__dict__.values():
            if hasattr(value,"evidence_ids"):
                value.evidence_ids=[]; value.confidence=min(value.confidence,.25)
    from app.research.live import research
    a, research_status = research(req,a,provider,progress)
    from .viability import assess, conservative_launch
    a.idea_assessment = assess(req, provider)
    a = conservative_launch(a)
    if provider is not None: source += " · " + research_status
    progress("market", "running", "Preparing hypothetical competitor and customer profiles")
    competitors = generate_competitors(a, provider)
    a.competition.competitors = competitors
    a = Assumptions.model_validate(a.model_dump())
    personas=generate_personas(a,provider)
    progress("market", "done", "Profiles are hypothetical; not verified competitor identities")
    progress("review", "done", "Assumptions ready for review; funding is not counted as secured cash")
    return AnalyzeResponse(assumptions=a,competitors=competitors,personas=personas,source=source)
