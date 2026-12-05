from pathlib import Path
import json
from app.ai import analyze_idea,advise
from app.schemas.api import AnalyzeRequest
from app.schemas import SimulationRequest
from app.engine import simulate,detect_risks,analyze_sensitivity,find_first_binding_bottleneck
for slug,name,kind,budget in [('cloud_kitchen','UrbanBowl Kitchen','cloud kitchen',1200000),('saas','FlowStack SaaS','saas',2000000),('ev_charging','VoltGrid EV charging','ev charging',5000000)]:
    a=analyze_idea(AnalyzeRequest(idea=name,location='Chennai, India',budget=budget,type=kind));r=SimulationRequest(assumptions=a.assumptions);result=simulate(r);b=find_first_binding_bottleneck(r,result);dump=lambda x:x.model_dump(mode='json');Path('examples').mkdir(exist_ok=True);Path('demo_cache').mkdir(exist_ok=True);Path(f'examples/{slug}.json').write_text(r.model_dump_json(indent=2));Path(f'demo_cache/{slug}.json').write_text(json.dumps({'request':dump(r),'result':dump(result),'risks':[dump(x) for x in detect_risks(r,result)],'tornado':[dump(x) for x in analyze_sensitivity(r,result)],'bottleneck':dump(b) if b else None,'recommendations':[dump(x) for x in advise(r)],'source':'Illustrative fallback, not market research'},indent=2))
