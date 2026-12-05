import logging
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models import Project, AssumptionRecord, SimulationRun, RecommendationRecord, CompetitorRecord
from app.schemas import SimulationRequest, SimulationResult
from app.schemas.api import AnalyzeRequest, AnalyzeResponse, RiskResponse, SensitivityResponse, AdviceResponse, ProjectSave, ProjectSummary, ProjectDetail
from app.ai import analyze_idea, advise, get_provider
from app.engine import detect_risks, analyze_sensitivity, find_first_binding_bottleneck
from .cache import cache

from app.firebase_auth import current_uid, projects_for
from datetime import datetime, timezone
from uuid import uuid4
router = APIRouter(prefix='/api', dependencies=[Depends(current_uid)])

@router.post('/analyze',response_model=AnalyzeResponse)
def analyze_endpoint(body: AnalyzeRequest):
    return analyze_idea(body,get_provider())

@router.post('/simulate',response_model=SimulationResult)
def simulate_endpoint(body: SimulationRequest):
    return cache.get(body)

@router.post('/sensitivity',response_model=SensitivityResponse)
def sensitivity_endpoint(body: SimulationRequest):
    return SensitivityResponse(tornado=analyze_sensitivity(body,cache.get(body)))

@router.post('/risks',response_model=RiskResponse)
def risks_endpoint(body: SimulationRequest):
    result = cache.get(body)
    bottleneck = find_first_binding_bottleneck(body,result)
    return RiskResponse(risks=detect_risks(body,result),bottleneck=bottleneck.model_dump(mode='json') if bottleneck else None)

@router.post('/advise',response_model=AdviceResponse)
def advise_endpoint(body: SimulationRequest):
    return AdviceResponse(recommendations=advise(body,get_provider()))

@router.get('/projects',response_model=list[ProjectSummary])
def list_projects(uid: str = Depends(current_uid)):
    docs = projects_for(uid).order_by('created_at', direction='DESCENDING').limit(100).stream()
    return [ProjectSummary(id=d.id, name=d.get('name'), created_at=d.get('created_at')) for d in docs]

@router.post('/projects',response_model=ProjectDetail,status_code=201)
def save_project(body: ProjectSave, uid: str = Depends(current_uid)):
    request = body.request.model_copy(update={'runs':1000})
    result = cache.get(request)
    recommendations = advise(request, None)
    detail = ProjectDetail(id=uuid4(), name=body.name, created_at=datetime.now(timezone.utc), request=request, result=result.model_dump(mode='json'), recommendations=recommendations)
    # JSON string avoids Firestore nested-array restrictions in forecast payloads.
    payload = detail.model_dump_json()
    if len(payload.encode('utf-8')) > 900000:
        raise HTTPException(413, 'Project exceeds storage limit')
    projects_for(uid).document(str(detail.id)).set({'name':detail.name,'created_at':detail.created_at,'payload':payload})
    return detail

@router.get('/projects/{project_id}',response_model=ProjectDetail)
def get_project(project_id: UUID, uid: str = Depends(current_uid)):
    doc = projects_for(uid).document(str(project_id)).get()
    if not doc.exists:
        raise HTTPException(404,'Project not found')
    return ProjectDetail.model_validate_json(doc.get('payload'))

@router.delete('/projects/{project_id}', status_code=204)
def delete_project(project_id: UUID, uid: str = Depends(current_uid)):
    # Scope every operation to the verified UID; never accept an owner from the client.
    doc = projects_for(uid).document(str(project_id))
    if not doc.get().exists:
        raise HTTPException(404, 'Project not found')
    doc.delete()
    return Response(status_code=204)

from app.research.evidence import EvidenceRequest,DatasetRequest,apply_evidence,calibrate
@router.post('/evidence')
def evidence_endpoint(body:EvidenceRequest):return apply_evidence(body)
@router.post('/dataset')
def dataset_endpoint(body:DatasetRequest):return calibrate(body)
@router.get('/demos/{kind}')
def demo_endpoint(kind:str):
    from pathlib import Path
    import json
    if kind not in ('cloud_kitchen','saas','ev_charging'):raise HTTPException(404,'Unknown demo')
    return json.loads((Path(__file__).resolve().parents[2]/'demo_cache'/f'{kind}.json').read_text())

from app.schemas.api import StartupQuestionnaire

@router.post('/analyze/stream')
def analyze_stream(body: StartupQuestionnaire):
    import json
    from queue import Queue
    from threading import Thread
    from fastapi.responses import StreamingResponse
    q=Queue()
    def progress(stage,status,detail,sources=None):
        q.put({'stage':stage,'status':status,'detail':detail,'sources':sources or []})
    def work():
        try:
            result=analyze_idea(body,get_provider(),progress)
            q.put({'result':result.model_dump(mode='json')})
        except Exception:
            from uuid import uuid4
            rid = uuid4().hex
            logging.getLogger(__name__).exception('Research failed id=%s', rid)
            q.put({'error':f'Analysis failed. Reference: {rid}. Check backend logs.'})
        finally:q.put(None)
    def stream():
        Thread(target=work,daemon=True).start()
        while True:
            item=q.get()
            if item is None:break
            yield json.dumps(item,ensure_ascii=False)+'\n'
    return StreamingResponse(stream(),media_type='application/x-ndjson',headers={'Cache-Control':'no-cache','X-Accel-Buffering':'no'})

@router.post('/report.pdf')
def report_endpoint(body: SimulationRequest):
    from fastapi.responses import Response
    from .report import build_report
    return Response(build_report(body),media_type='application/pdf',headers={'Content-Disposition':'attachment; filename="LaunchMetric-report.pdf"'})
