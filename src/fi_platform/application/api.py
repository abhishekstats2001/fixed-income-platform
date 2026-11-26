"""FastAPI contracts for local/private quantitative research use."""
import os
import secrets
import logging
from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import FastAPI, Depends, Header, HTTPException, Query, Body
from fastapi.responses import JSONResponse
from fi_platform.application.service import Platform
from .model_contracts import ModelRequest, RunResponse, RunList, ArtifactResponse, BaselineResponse
from .model_service import RunBusy, RunMissing, EvidenceCorrupt, RunQuota

logger=logging.getLogger(__name__)


def create_app(platform=None, api_token=None):
    service=platform or Platform()
    token=api_token if api_token is not None else os.environ.get('FI_API_TOKEN','')

    def authorize(authorization: Annotated[str|None,Header()]=None):
        if token and not secrets.compare_digest(authorization or '', 'Bearer '+token):
            raise HTTPException(401,'Valid API credential required')

    def require_model_auth():
        if not token:
            raise HTTPException(503, 'Configure FI_API_TOKEN before using model study endpoints')

    @asynccontextmanager
    async def lifespan(app):
        try:
            yield
        finally:
            service.close_model_runs()

    app=FastAPI(title='Fixed Income Research Platform',version='0.13.0',lifespan=lifespan,
                description='Public/synthetic data; explicit conventions and research-only approvals.',
                dependencies=[Depends(authorize)])

    @app.middleware('http')
    async def bound_body(request,call_next):
        try:length=int(request.headers.get('content-length','0'))
        except ValueError:return JSONResponse({'detail':'Invalid content length'},status_code=400)
        if length>1_000_000:return JSONResponse({'detail':'Request exceeds 1 MB'},status_code=413)
        # Stop consuming oversized chunked requests before buffering the full body.
        body=bytearray()
        async for chunk in request.stream():
            if len(body)+len(chunk)>1_000_000:return JSONResponse({'detail':'Request exceeds 1 MB'},status_code=413)
            body.extend(chunk)
        request._body=bytes(body)
        return await call_next(request)

    @app.exception_handler(ValueError)
    async def invalid(request,exc):
        code=409 if 'Stale case version' in str(exc) or 'Concurrent review' in str(exc) else 422
        return JSONResponse({'detail':str(exc)},status_code=code)

    @app.exception_handler(RunBusy)
    async def busy(request,exc):return JSONResponse({'detail':str(exc)},status_code=409)

    @app.exception_handler(RunMissing)
    async def missing_run(request,exc):return JSONResponse({'detail':str(exc)},status_code=404)

    @app.exception_handler(EvidenceCorrupt)
    async def corrupt(request,exc):return JSONResponse({'detail':str(exc)},status_code=409)

    @app.exception_handler(RunQuota)
    async def quota(request,exc):return JSONResponse({'detail':str(exc)},status_code=429)

    @app.exception_handler(PermissionError)
    async def forbidden(request,exc):return JSONResponse({'detail':'Owner review credential required'},status_code=403)

    @app.exception_handler(FileNotFoundError)
    async def missing(request,exc):return JSONResponse({'detail':'Required evidence unavailable; run setup/verification.'},status_code=503)

    @app.get('/health')
    def health():return {'status':'ok','mode':'research_only'}

    @app.get('/v1/catalog')
    def catalog():return service.catalog()

    @app.get('/v1/models')
    def models():return service.model_inventory()

    @app.get('/v1/modules')
    def modules():return service.inventory()

    @app.get('/v1/market-data')
    def market_data(start:str='2025-01-01',end:str='2025-12-31'):return service.market_data(start,end)

    @app.get('/v1/curves/{day}')
    def curve(day:str,method:str='linear'):return service.curve(day,method)

    @app.get('/v1/examples/{name}')
    def example(name:str):return service.example(name)

    @app.post('/v1/pricing')
    def pricing(body:dict):return service.calculate('pricing',body)

    @app.post('/v1/interest-risk')
    def risk(body:dict):return service.calculate('interest-risk',body)

    @app.post('/v1/market-risk')
    def market_risk(body:dict):return service.market_risk(body)

    @app.get('/v1/reports/{name}')
    def report(name:str):return service.report(name)

    @app.get('/v1/exceptions')
    def exceptions():return service.exceptions()

    @app.post('/v1/exceptions/preview')
    def preview(body:dict):return service.exception_preview(body)

    @app.post('/v1/exceptions/{case_id}/review')
    def review_case(case_id:str,body:dict,x_review_token:Annotated[str|None,Header()]=None):
        return service.review_case(case_id,body,x_review_token or '')

    @app.post('/v1/credit/score')
    def credit_score(body:dict):return service.credit_score(body)

    @app.get('/v1/automatic-research', dependencies=[Depends(require_model_auth)])
    def automatic_research():return service.automatic_research()

    @app.post('/v1/automatic-research/refresh', dependencies=[Depends(require_model_auth)])
    def refresh_automatic_research():return service.automatic_research(refresh=True)

    @app.get('/v1/model-studies', dependencies=[Depends(require_model_auth)])
    def model_studies():return service.model_runs().catalog()

    @app.get('/v1/model-studies/{kind}', response_model=BaselineResponse, dependencies=[Depends(require_model_auth)])
    def model_baseline(kind:str):return service.model_runs().baseline(kind)

    @app.get('/v1/model-studies/{kind}/artifacts/{name}', response_model=ArtifactResponse, dependencies=[Depends(require_model_auth)])
    def model_baseline_artifact(kind:str,name:str):return service.model_runs().baseline(kind,name)

    @app.post('/v1/model-runs', response_model=RunResponse, dependencies=[Depends(require_model_auth)])
    def run_model(body:ModelRequest):return service.model_runs().run(body.model_dump())

    @app.get('/v1/model-runs', response_model=RunList, dependencies=[Depends(require_model_auth)])
    def model_runs(limit:Annotated[int,Query(ge=1,le=100)]=20):return service.model_runs().list(limit)

    @app.get('/v1/model-runs/{run_id}', response_model=RunResponse, dependencies=[Depends(require_model_auth)])
    def model_run(run_id:str):return service.model_runs().get(run_id)

    @app.get('/v1/model-runs/{run_id}/artifacts/{name}', response_model=ArtifactResponse, dependencies=[Depends(require_model_auth)])
    def model_artifact(run_id:str,name:str):return service.model_runs().artifact(run_id,name)

    return app


app=create_app()
