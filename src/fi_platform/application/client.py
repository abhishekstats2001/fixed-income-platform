"""The dashboard can use the HTTP API or the same local application service."""
import os
from urllib.parse import urlsplit, parse_qs, quote
import requests
from .service import Platform


class Client:
    def __init__(self, platform=None):
        self.url=os.environ.get('FI_API_URL','').rstrip('/')
        self.platform=platform or Platform()

    def call(self, route, body=None, review_token=''):
        if self.url:
            headers={}
            if os.environ.get('FI_API_TOKEN'):headers['Authorization']='Bearer '+os.environ['FI_API_TOKEN']
            if review_token:headers['X-Review-Token']=review_token
            response=requests.request('GET' if body is None else 'POST',self.url+route,json=body,
                                      headers=headers,timeout=(5,120))
            if response.status_code>=400:
                raise ValueError(response.json().get('detail','Application request failed'))
            return response.json()
        path=urlsplit(route);args={k:v[0] for k,v in parse_qs(path.query).items()};p=self.platform
        if path.path=='/v1/automatic-research':return p.automatic_research()
        if path.path=='/v1/automatic-research/refresh':return p.automatic_research(refresh=True)
        if path.path=='/v1/catalog':return p.catalog()
        if path.path.startswith(('/v1/model-runs','/v1/model-studies')):
            parts=path.path.strip('/').split('/')
            models=p.model_runs()
            if parts[1]=='model-studies':
                if len(parts)==2:return models.catalog()
                if len(parts)==3:return models.baseline(parts[2])
                if len(parts)==5 and parts[3]=='artifacts':return models.baseline(parts[2],parts[4])
            if parts[1]=='model-runs':
                if len(parts)==2:return models.run(body) if body is not None else models.list(int(args.get('limit',20)))
                if len(parts)==3:return models.get(parts[2])
                if len(parts)==5 and parts[3]=='artifacts':return models.artifact(parts[2],parts[4])
            raise ValueError('Unknown model application route')
        if path.path=='/v1/models':return p.model_inventory()
        if path.path=='/v1/modules':return p.inventory()
        if path.path=='/v1/market-data':return p.market_data(**args)
        if path.path.startswith('/v1/curves/'):return p.curve(path.path.rsplit('/',1)[1],**args)
        if path.path.startswith('/v1/examples/'):return p.example(path.path.rsplit('/',1)[1])
        if path.path in ('/v1/pricing','/v1/interest-risk'):return p.calculate(path.path.rsplit('/',1)[1],body)
        if path.path=='/v1/market-risk':return p.market_risk(body)
        if path.path.startswith('/v1/reports/'):return p.report(path.path.rsplit('/',1)[1])
        if path.path=='/v1/exceptions':return p.exceptions()
        if path.path=='/v1/exceptions/preview':return p.exception_preview(body)
        if path.path.startswith('/v1/exceptions/') and path.path.endswith('/review'):
            return p.review_case(path.path.split('/')[3],body,review_token)
        if path.path=='/v1/credit/score':return p.credit_score(body)
        raise ValueError('Unknown application route')
