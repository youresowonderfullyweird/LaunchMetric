from app.ai.analyze import analyze_idea
from app.schemas.api import AnalyzeRequest
from app.schemas import SimulationRequest
from app.api.report import build_report

def test_report():
    a=analyze_idea(AnalyzeRequest(idea='Example startup',location='Chennai',budget=1200000,type='food')).assumptions
    pdf=build_report(SimulationRequest(assumptions=a))
    assert pdf.startswith(b'%PDF-') and len(pdf)>1000
