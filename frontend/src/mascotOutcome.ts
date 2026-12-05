import {financial} from './financial';
import type {RequestData,Result,Scenario} from './types';
export function mascotOutcome(request:RequestData,result:Result,scenario:Scenario){
 const f=financial(request,result,scenario), k=result.kpis[scenario];
 const assessment=request.assumptions.idea_assessment?.dimensions??[];
 const weak=assessment.some(d=>d.status==='weak');
 const uncertain=assessment.length===0||assessment.some(d=>d.status==='uncertain');
 const highRisk=k.runway_months!==null||result.kpis.survival_probability<.75||weak;
 const tolerance=Math.max(1,f.revenue*.005);
 const mood=f.net<0?'loss':highRisk?'risk':f.net<=tolerance?'neutral':uncertain?'neutral':'profit';
 return {mood,net:f.net,highRisk,reason:k.runway_months!==null?'Cash runs out in this scenario.':result.kpis.survival_probability<.75?'Simulated cash survival is below 75%.':weak?'Commercial assessment identifies a weak dimension.':uncertain?'Commercial potential still needs validation.':'Conditional forecast, not a guarantee.'} as const;
}
