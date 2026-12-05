"""Single-instance request protections; distributed enforcement belongs at the gateway."""
import asyncio, json, time, uuid, logging
from collections import defaultdict, deque
from threading import Lock
from starlette.responses import JSONResponse
from app.config import get_settings

class SecurityMiddleware:
    def __init__(self, app):
        self.app=app; self.hits=defaultdict(deque); self.lock=Lock(); self.day=0; self.spent=0
    async def __call__(self, scope, receive, send):
        if scope['type']!='http': return await self.app(scope,receive,send)
        rid=uuid.uuid4().hex; path=scope['path']; settings=get_settings()
        async def secure_send(message):
            if message['type']=='http.response.start':
                headers=[(k,v) for k,v in message.get('headers',[]) if k.lower()!=b'cache-control']
                headers.extend([(b'x-request-id',rid.encode()),(b'x-content-type-options',b'nosniff'),(b'x-frame-options',b'DENY'),(b'referrer-policy',b'strict-origin-when-cross-origin'),(b'permissions-policy',b'camera=(), microphone=(), geolocation=()'),(b'content-security-policy',b"default-src 'self'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'; form-action 'self'"),(b'cache-control',b'no-store'),(b'strict-transport-security',b'max-age=31536000')]);message['headers']=headers
            await send(message)
        async def reject(code,detail): await JSONResponse({'detail':detail,'request_id':rid},status_code=code)(scope,receive,secure_send)
        if scope['method'] in ('POST','PUT','PATCH'):
            content_length = next((v for k,v in scope.get('headers',[]) if k.lower() == b'content-length'), None)
            if content_length is not None:
                try:
                    if int(content_length) > 102400: return await reject(413,'Request exceeds 100 KB.')
                except ValueError: return await reject(400,'Invalid Content-Length.')
        if path.startswith('/api/') and scope['method']!='OPTIONS':
            ip=(scope.get('client') or ('unknown',0))[0]; expensive=path in ('/api/analyze','/api/analyze/stream','/api/advise','/api/simulate','/api/sensitivity','/api/risks','/api/report.pdf'); bucket='ai' if expensive else 'api'; now=time.monotonic()
            with self.lock:
                if len(self.hits)>10000:
                    for key in list(self.hits):
                        if not self.hits[key] or now-self.hits[key][-1]>=60: del self.hits[key]
                q=self.hits[(ip,bucket)];
                while q and now-q[0]>=60:q.popleft()
                day=int(time.time()//86400)
                if day!=self.day:self.day=day;self.spent=0
                denied=len(q)>=(10 if expensive else 60) or (expensive and self.spent>=settings.daily_ai_requests)
                if not denied:q.append(now);self.spent+=int(expensive)
            if denied:return await reject(429,'Request limit reached. Try again later.')
        body=bytearray()
        if scope['method'] in ('POST','PUT','PATCH'):
            try:
                async with asyncio.timeout(15):
                    while True:
                        m=await receive()
                        if m['type']=='http.disconnect':return
                        body.extend(m.get('body',b''))
                        if len(body)>102400:return await reject(413,'Request exceeds 100 KB.')
                        if not m.get('more_body'):break
            except TimeoutError:return await reject(408,'Request body timed out.')
            sent=False
            async def replay():
                nonlocal sent
                if not sent:sent=True;return {'type':'http.request','body':bytes(body),'more_body':False}
                return await receive()
            await self.app(scope,replay,secure_send)
        else:await self.app(scope,receive,secure_send)
