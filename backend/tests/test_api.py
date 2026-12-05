from fastapi.testclient import TestClient
from app.main import app
from app.ai.analyze import analyze_idea
from app.schemas.api import AnalyzeRequest
from app.schemas import SimulationRequest
from app.api.router import get_provider
from app.firebase_auth import current_uid
app.dependency_overrides[current_uid] = lambda: "test-user"

client=TestClient(app)

def test_health():
    assert client.get('/health').json()=={'status':'ok'}

def test_analyze():
    # Provider is called directly; use a monkeypatch in live-key environments.
    import importlib
    from unittest.mock import patch
    with patch('app.api.router.get_provider',return_value=None):
        response=client.post('/api/analyze',json={'idea':'Example kitchen','location':'Chennai','budget':1200000,'type':'food'})
    assert response.status_code==200
    assert response.json()['source']=='fallback'

def test_simulate_and_risks():
    a=analyze_idea(AnalyzeRequest(idea='Example kitchen',location='Chennai',budget=1200000,type='food')).assumptions
    body=SimulationRequest(assumptions=a).model_dump(mode='json')
    response=client.post('/api/simulate',json=body)
    assert response.status_code==200
    assert response.json()['months']==36
    assert client.post('/api/risks',json=body).status_code==200

def test_invalid_request():
    assert client.post('/api/simulate',json={}).status_code==422
