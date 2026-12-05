import React from 'react';
const kinds = new Set(['name','idea','problem','type','customers','location','currency','budget','funding','quantity']);
export function QuestionIcon({kind,children}:{kind:string;children:React.ReactNode}){return <span className="question-label"><span className="question-icon" aria-hidden="true"><img src={`/art/${kinds.has(kind)?kind:'name'}.svg`} alt="" width="27" height="27"/></span><span>{children}</span></span>}
