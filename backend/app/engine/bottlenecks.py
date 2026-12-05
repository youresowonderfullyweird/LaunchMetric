import numpy as np
from app.schemas.common import SchemaModel
from .risks import diagnostics
from .simulate import first,monthly_inputs
class BottleneckResult(SchemaModel):
    bottleneck:str
    month:int
    description:str
    observed_value:float|None
    threshold_value:float

def detect_bottlenecks(r,result=None):
    z,i,p=diagnostics(r);_,x=monthly_inputs(r);reserve=r.assumptions.capital.minimum_cash_reserve.value;cash=np.r_[i,z['cash']];items=[]
    for name,mask,values,threshold,offset in [('cash',cash<reserve,cash,reserve,-1),('marketing_efficiency',(x['marketing']>0)&(p>12),p,12,0),('capacity',z['unmet_units']>0,z['units']+z['unmet_units'],r.assumptions.market.max_monthly_orders.value,0)]:
        m=first(mask)
        if m:items.append(BottleneckResult(bottleneck=name,month=m+offset,description=f'{name.replace("_"," ").title()} threshold breached',observed_value=float(values[m-1]) if np.isfinite(values[m-1]) else None,threshold_value=threshold))
    return sorted(items,key=lambda x:x.month)
def find_first_binding_bottleneck(r,result=None):
    items=detect_bottlenecks(r,result);return items[0] if items else None
