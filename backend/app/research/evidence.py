"""Explicit user-supplied observations; no claim of independent source verification."""
import csv,io,statistics,hashlib
from pydantic import Field
from app.schemas import Assumptions,Evidence,SchemaModel
class EvidenceRequest(SchemaModel):
    assumptions:Assumptions
    observations:list[Evidence]=Field(max_length=200)
class DatasetRequest(SchemaModel):
    assumptions:Assumptions
    csv_text:str=Field(max_length=2000000)

def apply_evidence(body:EvidenceRequest):
    a=body.assumptions.model_dump(); grouped={}
    for e in body.observations:
        parts=e.field.split('.')
        if len(parts)!=2 or parts[0] not in a or not isinstance(a[parts[0]],dict) or not isinstance(a[parts[0]].get(parts[1]),dict) or 'value' not in a[parts[0]][parts[1]]:raise ValueError(f'Unknown numeric field {e.field}')
        grouped.setdefault(e.field,[]).append(e)
    for field,rows in grouped.items():
        if len({e.unit for e in rows})!=1:raise ValueError(f'Mixed units for {field}')
        section,key=field.split('.'); values=[e.value for e in rows];a[section][key]={'value':statistics.median(values),'confidence':.6 if all(e.kind=='user_record' for e in rows) else .4,'rationale':'Median of user-supplied observations; not independently verified.','evidence_ids':[e.id for e in rows]}
    ids={e.id for e in body.observations};a['evidence']=[e for e in a['evidence'] if e['id'] not in ids]+[e.model_dump() for e in body.observations];return Assumptions.model_validate(a)

def calibrate(body:DatasetRequest):
    reader=csv.DictReader(io.StringIO(body.csv_text)); required={'month','customers','units','revenue','variable_cost','fixed_cost','marketing','new_customers','lost_customers'}
    if not required.issubset(reader.fieldnames or []):raise ValueError('CSV requires '+', '.join(sorted(required)))
    rows=[]
    import math
    for row in reader:
        try: z={k:float(row[k]) for k in required-{'month'}}
        except (ValueError,TypeError):raise ValueError('Invalid numeric CSV cell')
        if any(not math.isfinite(v) or v<0 for v in z.values()):raise ValueError('CSV values must be finite and nonnegative')
        z['month']=row['month'];rows.append(z)
    if len(rows)<3:raise ValueError('At least three monthly records required')
    from datetime import datetime
    try: dates=[datetime.strptime(z['month'],'%Y-%m') for z in rows]
    except ValueError:raise ValueError('Month must be YYYY-MM')
    if any((b.year*12+b.month)-(a.year*12+a.month)!=1 for a,b in zip(dates,dates[1:])):raise ValueError('Months must be consecutive and ordered')
    train=rows[:-1];hold=rows[-1]; total=lambda k:sum(z[k] for z in train); ratio=lambda n,d:total(n)/total(d) if total(d)>0 else None
    fields={'pricing.average_order_value':(ratio('revenue','units'),'currency/unit'),'pricing.orders_per_customer_per_month':(ratio('units','customers'),'units/customer'),'costs.supply_cost_per_order':(ratio('variable_cost','units'),'currency/unit'),'costs.monthly_rent':(0,'currency/month'),'costs.monthly_salaries':(0,'currency/month'),'costs.monthly_utilities':(0,'currency/month'),'costs.monthly_other_fixed_costs':(total('fixed_cost')/len(train),'currency/month'),'costs.packaging_cost_per_order':(0,'currency/unit'),'costs.delivery_cost_per_order':(0,'currency/unit'),'costs.platform_commission_rate':(0,'fraction'),'pricing.discount_rate':(0,'fraction'),'funnel.monthly_marketing_budget':(total('marketing')/len(train),'currency/month'),'funnel.initial_customers':(int(hold['customers']),'customers')}
    prev=sum(z['customers'] for z in train[:-1]);lost=sum(z['lost_customers'] for z in train[1:]);
    if prev>0:fields['funnel.monthly_churn_rate']=(min(1,lost/prev),'fraction')
    digest=hashlib.sha256(body.csv_text.encode()).hexdigest()[:12];obs=[Evidence(id=f'{digest}-{k}',field=k,source='Uploaded monthly CSV',date=hold['month'],value=v,unit=u,kind='user_record',notes='Aggregated training rows; initial customers from latest record. Zero components avoid double counting aggregate costs.') for k,(v,u) in fields.items() if v is not None and (v>0 or k not in ('pricing.average_order_value','pricing.orders_per_customer_per_month'))];a=apply_evidence(EvidenceRequest(assumptions=body.assumptions,observations=obs));pred=statistics.mean(z['revenue'] for z in train);return {'assumptions':a,'rows':len(rows),'holdout':{'month':hold['month'],'actual_revenue':hold['revenue'],'naive_forecast':pred,'absolute_error':abs(pred-hold['revenue'])},'warning':'Holdout evaluates a historical mean baseline, not the full simulation. Acquisition and future market demand remain uncalibrated.'}
