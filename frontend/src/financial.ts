import type {RequestData,Result,Scenario} from './types';
export const scenarios:Scenario[]=['best','realistic','worst'];
export const sum=(a:number[])=>a.reduce((x,y)=>x+y,0);
export function financial(r:RequestData,z:Result,s:Scenario){const series=z.scenarios[s],k=z.kpis[s],capital=r.overrides.capital??r.assumptions.capital.initial_capital.value,setup=r.assumptions.capital.setup_cost.value,revenue=sum(series.revenue),cost=sum(series.cost),net=sum(series.profit)-setup,roi=capital>0?net/capital:null;const state=net<0||k.runway_months!==null||z.kpis.survival_probability<.5?'loss':net>capital*.1&&z.kpis.survival_probability>=.75?'profit':'moderate';return {capital,setup,revenue,cost,net,roi,state,monthlyRevenue:revenue/series.revenue.length,monthlyCost:cost/series.cost.length};}
export function yearly(z:Result){return [0,1,2].map(y=>({year:`Year ${y+1}`,...Object.fromEntries(scenarios.map(s=>[s,sum(z.scenarios[s].profit.slice(y*12,y*12+12))]))}));}
