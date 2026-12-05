import json
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app
from app.firebase_auth import current_uid
app.dependency_overrides[current_uid] = lambda: "test-user"
from app.ai.provider import GeminiProvider
from types import SimpleNamespace

BODY=dict(name='TestCo',idea='Reusable packaging product',problem='Single use packaging waste',type='Product',target_customers='Local shops',location='Chennai',budget=100000,expected_funding=500000,monthly_quantity=250)

def test_stream_questionnaire():
    with patch('app.api.router.get_provider',return_value=None):
        response=TestClient(app).post('/api/analyze/stream',json=BODY)
    assert response.status_code==200
    events=[json.loads(line) for line in response.text.splitlines()]
    assert any(e.get('stage')=='search' and e['status']=='skipped' for e in events)
    a=events[-1]['result']['assumptions']
    assert a['business']['name']=='TestCo'
    assert a['business']['target_customer']=='Local shops'
    assert a['business']['expected_funding']==500000
    assert a['capital']['initial_capital']['value']==100000
    assert a['market']['max_monthly_orders']['value']==250

def test_missing_quantity():
    assert TestClient(app).post('/api/analyze/stream',json={**BODY,'monthly_quantity':None}).status_code==422

def test_gemini_provider():
    response=SimpleNamespace(raise_for_status=lambda:None,json=lambda:{'candidates':[{'content':{'parts':[{'text':'{"ok":true}'}]}}]})
    with patch('app.ai.provider.httpx.post',return_value=response) as post:
        assert json.loads(GeminiProvider('test','gemini-2.5-flash').generate_json('JSON',{}))=={'ok':True}
        assert post.call_args.kwargs['headers']['x-goog-api-key']=='test'
