from app.schemas import *
from .simulate import get_parameter_values,trajectories,survival

def evaluate_survival(r):
    o,i=trajectories(r);return float(survival(o,i)[-1])
def create_perturbed_request(r,parameter,value):
    q=r.model_copy(deep=True);setattr(q.overrides,parameter.value,value);return q

def analyze_sensitivity(request,baseline_result=None,perturbation=.2):
    if not 0<perturbation<1:raise ValueError('Invalid perturbation')
    r=request.model_copy(update={'runs':1000});base=evaluate_survival(r);items=[]
    for k,v in get_parameter_values(r).items():
        lo=v*(1-perturbation);hi=v*(1+perturbation);hi=min(1,hi) if k==ParameterKey.COMPETITOR_AGGRESSION else hi
        l=evaluate_survival(create_perturbed_request(r,k,lo));h=evaluate_survival(create_perturbed_request(r,k,hi));items.append(TornadoItem(parameter=k,label=k.value.replace('_',' ').title(),metric=MetricKey.SURVIVAL_PROBABILITY,baseline_parameter_value=v,low_parameter_value=lo,high_parameter_value=hi,baseline_metric_value=base,low_metric_value=l,high_metric_value=h,low_impact=l-base,high_impact=h-base,sensitivity=abs(h-l)))
    return sorted(items,key=lambda x:-x.sensitivity)
