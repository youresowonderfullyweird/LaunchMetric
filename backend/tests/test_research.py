from types import SimpleNamespace
from pydantic import SecretStr
from app.research import live
from app.ai.fallback import fallback_assumptions
from app.schemas.api import AnalyzeRequest

def test_grounded_extraction(monkeypatch):
    req=AnalyzeRequest(idea='Kitchen meals',location='Chennai',budget=1200000,type='food')
    a=fallback_assumptions(req)
    monkeypatch.setattr(live,'get_settings',lambda:SimpleNamespace(tavily_api_key=SecretStr('test')))
    monkeypatch.setattr(live,'search',lambda q,k:[{'url':'https://a.example/menu','title':'A','content':'Meal price INR 250 per unit'},{'url':'https://b.example/menu','title':'B','content':'Meal price INR 350 per unit'}])
    def extract(provider,prompt,payload,schema):
        return schema(observations=[{'field':'pricing.average_order_value','source_id':sid,'quote':row['content'],'value':250 if '250' in row['content'] else 350,'unit':'currency/unit'} for sid,row in payload['sources'].items()]+[{'field':'costs.monthly_rent','source_id':'fake','quote':'invented quote','value':999,'unit':'currency/month'}])
    monkeypatch.setattr(live,'validated_json',extract)
    result,status=live.research(req,a,object())
    assert result.pricing.average_order_value.value==300
    assert len(result.evidence)==2
    assert result.costs.monthly_rent==a.costs.monthly_rent
    assert '1 search-supported' in status
