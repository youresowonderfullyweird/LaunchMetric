import pytest
from app.ai.analyze import analyze_idea
from app.ai.advise import advise
from app.ai.provider import LLMProvider
from app.schemas.api import AnalyzeRequest
from app.schemas import SimulationRequest

class InvalidProvider(LLMProvider):
    def __init__(self): self.calls=0
    def generate_json(self,system,payload):
        self.calls+=1
        return 'invalid json'

@pytest.mark.parametrize('kind',['food','saas','retail','service'])
def test_fallback(kind):
    result=analyze_idea(AnalyzeRequest(idea='Example startup',location='Chennai',budget=1200000,type=kind))
    assert result.source.startswith('fallback')
    assert len(result.personas)==3
    assert result.assumptions.capital.initial_capital.value==1200000

def test_retry(monkeypatch):
    monkeypatch.setattr("app.research.live.research", lambda req,a,provider,progress: (a,"research skipped during unit test"))
    provider=InvalidProvider()
    result=analyze_idea(AnalyzeRequest(idea='Example startup',location='Chennai',budget=1200000,type='food'),provider)
    assert result.source.startswith('fallback')
    assert provider.calls==8

def test_verified_advice():
    a=analyze_idea(AnalyzeRequest(idea='Example startup',location='Chennai',budget=1200000,type='food')).assumptions
    result=advise(SimulationRequest(assumptions=a))
    assert len(result)==5
    for r in result:
        assert r.verified
        assert r.verified_impact==pytest.approx(r.impacts[0].projected_value-r.impacts[0].baseline_value)
