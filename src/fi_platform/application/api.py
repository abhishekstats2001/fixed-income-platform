"""FastAPI contracts for local/private quantitative research use."""
import os
import secrets
import logging
from typing import Annotated
from fastapi import FastAPI, Depends, Header, HTTPException, Query, Body
from fastapi.responses import JSONResponse
from fi_platform.application.service import Platform

logger=logging.getLogger(__name__)


def create_app(platform=None, api_token=None):
    service=platform or Platform()
    token=api_token if api_token is not None else os.environ.get('FI_API_TOKEN','')

    def authorize(authorization: Annotated[str|None,Header()]=None):
        if token and not secrets.compare_digest(authorization or '', 'Bearer '+token):
            raise HTTPException(401,'Valid API credential required')

    app=FastAPI(title='Fixed Income Research Platform',version='0.13.0',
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

    return app


app=create_app()
