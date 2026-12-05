import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.config import get_settings
from app.api import router
from app.security import SecurityMiddleware
from fastapi.exceptions import RequestValidationError
import uuid

app = FastAPI(title='LaunchMetric',version='3.1.0')
app.add_middleware(CORSMiddleware,allow_origins=get_settings().cors_origins,allow_methods=["GET","POST","DELETE","OPTIONS"],allow_headers=["Content-Type","Authorization"],allow_credentials=False,max_age=600)
app.add_middleware(SecurityMiddleware)
app.include_router(router)

@app.get('/health')
def health():
    return {'status':'ok'}

@app.exception_handler(ValueError)
async def invalid_value(request: Request,exc: ValueError):
    return JSONResponse(status_code=422,content={'detail':'Invalid request values'})

@app.exception_handler(SQLAlchemyError)
async def database_error(request: Request,exc: SQLAlchemyError):
    logging.getLogger(__name__).error('Database operation failed: %s',type(exc).__name__)
    return JSONResponse(status_code=503,content={'detail':'Database operation failed'})

@app.exception_handler(RequestValidationError)
async def validation_error(request,exc):
    return JSONResponse(status_code=422,content={"detail":"Invalid request fields. Check the supplied values.","fields":[{"loc":e["loc"],"type":e["type"]} for e in exc.errors()]})

@app.exception_handler(Exception)
async def unexpected(request,exc):
    rid=uuid.uuid4().hex
    logging.getLogger(__name__).error("Request failed id=%s type=%s",rid,type(exc).__name__, exc_info=True)
    return JSONResponse(status_code=500,content={"detail":"Request failed","request_id":rid})
