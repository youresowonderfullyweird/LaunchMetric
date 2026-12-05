from pathlib import Path
import numpy as np
import pytest
from app.schemas import SimulationRequest,SimulationResult
from app.engine import simulate,analyze_sensitivity,detect_risks,find_first_binding_bottleneck
from app.research.evidence import DatasetRequest,calibrate
@pytest.fixture
def req():return SimulationRequest.model_validate_json(Path('examples/cloud_kitchen.json').read_text())
@pytest.mark.parametrize('runs',[500,1000])
def test_simulation(req,runs):
    req.runs=runs;a=simulate(req);b=simulate(req)
    assert a.model_dump(exclude={'execution_time_ms'})==b.model_dump(exclude={'execution_time_ms'})
    assert a.montecarlo.runs==runs
    assert sum(x.count for x in a.montecarlo.break_even_month_distribution.monthly_counts)+a.montecarlo.break_even_month_distribution.never_count==runs
    assert np.all(np.diff(a.montecarlo.monthly_survival_probability)<=0)
    for s in (a.scenarios.best,a.scenarios.realistic,a.scenarios.worst):
        assert np.allclose(np.array(s.revenue)-s.cost,s.profit)
        assert max(s.units)<=req.assumptions.market.max_monthly_orders.value
    assert SimulationResult.model_validate_json(a.model_dump_json())==a

def test_cash(req):
    req.overrides.capital=0;result=simulate(req);assert result.montecarlo.survival_probability==0
    assert 'liquidity_risk' in {r.id for r in detect_risks(req,result)}
    assert find_first_binding_bottleneck(req,result).month==0

def test_sensitivity(req):
    old=req.model_dump();items=analyze_sensitivity(req);assert len(items)==6;assert req.model_dump()==old;assert [x.sensitivity for x in items]==sorted([x.sensitivity for x in items],reverse=True)

def test_dataset(req):
    csv='month,customers,units,revenue,variable_cost,fixed_cost,marketing,new_customers,lost_customers\n2025-01,100,200,40000,20000,10000,5000,20,5\n2025-02,110,220,44000,22000,10000,5000,20,10\n2025-03,120,240,48000,24000,10000,5000,20,10\n';d=calibrate(DatasetRequest(assumptions=req.assumptions,csv_text=csv));assert d['assumptions'].pricing.average_order_value.value==200;assert d['holdout']['actual_revenue']==48000

def test_loss_even_with_abundant_capital(req):
    req.overrides.capital=1e12
    req.overrides.supply_cost=100000
    result=simulate(req)
    assert result.kpis.realistic.total_profit<0
    assert result.kpis.survival_probability==1
    ids={r.id for r in detect_risks(req,result)}
    assert {'net_loss','negative_unit_margin'}<=ids

def test_weak_idea_even_with_cash(req):
    from app.schemas.assumptions import IdeaAssessment
    from app.ai.viability import conservative_launch
    req.assumptions.idea_assessment=IdeaAssessment(summary='No credible willingness to pay',dimensions=[dict(dimension=d,status='weak' if d=='willingness_to_pay' else 'uncertain',reason='Unvalidated',validation_test='Paid pilot') for d in ('problem','willingness_to_pay','differentiation','distribution','monetization','feasibility')])
    conservative_launch(req.assumptions)
    assert req.assumptions.funnel.initial_customers.value==0
    assert req.assumptions.funnel.conversion_rate.value<=.01
    req.overrides.capital=1e12
    result=simulate(req)
    assert result.kpis.survival_probability==1
    assert any(r.id=='idea_willingness_to_pay' and r.severity=='high' for r in detect_risks(req,result))

def test_unavailable_assessment(req):
    assert any(r.id=='idea_unvalidated' for r in detect_risks(req))
