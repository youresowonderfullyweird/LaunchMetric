import {authHeaders} from '../firebase';
import type {Assumptions} from '../types';
export type StartupInput={name:string;idea:string;problem:string;type:string;target_customers:string;location:string;budget:number;expected_funding:number;monthly_quantity:number|null;currency:string};
export type Progress={stage:string;status:string;detail:string;sources:{url:string;title:string;content:string}[]};
export type ResearchResult={assumptions:Assumptions;source:string};
export async function research(input:StartupInput,onProgress:(p:Progress)=>void):Promise<ResearchResult>{
 const response=await fetch('/api/analyze/stream',{method:'POST',headers:await authHeaders(),body:JSON.stringify(input)});
 if(!response.ok){const e=await response.json().catch(()=>({}));throw new Error((typeof e.detail==='string'?e.detail:'Research request failed: '+response.status)+(e.request_id?' (reference: '+e.request_id+')':''));}
 if(!response.body)throw new Error('Research response has no body');
 const reader=response.body.getReader(),decoder=new TextDecoder();let buffer='',result:ResearchResult|undefined;
 function parse(line:string){if(!line.trim())return;const event=JSON.parse(line);if(event.error)throw new Error(event.error);if(event.result)result=event.result;else onProgress(event as Progress);}
 try{while(true){const {done,value}=await reader.read();if(done)break;buffer+=decoder.decode(value,{stream:true});const lines=buffer.split('\n');buffer=lines.pop()||'';lines.forEach(parse);}buffer+=decoder.decode();parse(buffer);if(!result)throw new Error('Research ended without a result');return result;}finally{await reader.cancel().catch(()=>{});}
}
