import {authHeaders} from '../firebase';
export async function api<T>(path:string,body?:unknown,signal?:AbortSignal):Promise<T>{const r=await fetch('/api'+path,{method:body===undefined?'GET':'POST',headers:await authHeaders(),body:body===undefined?undefined:JSON.stringify(body),signal});if(!r.ok){const e=await r.json().catch(()=>({detail:r.statusText}));throw new Error(typeof e.detail==='string'?e.detail:JSON.stringify(e.detail));}return r.json() as Promise<T>;}

export async function deleteProject(id:string):Promise<void>{
 const r=await fetch('/api/projects/'+encodeURIComponent(id),{method:'DELETE',headers:await authHeaders()});
 if(!r.ok){const e=await r.json().catch(()=>({detail:r.statusText}));throw new Error(typeof e.detail==='string'?e.detail:'Project deletion failed');}
}
