"""Bounded application workflows over the existing quantitative engines.

Only registered public/synthetic datasets and report identifiers are exposed.
Historical evidence is immutable; investigations use a separate runtime ledger.
"""
from copy import deepcopy
from dataclasses import asdict
from datetime import date
from functools import lru_cache
import hashlib
import json
import math
import os
from pathlib import Path
import secrets
import shutil
import sqlite3
from threading import Lock

import numpy as np
import pandas as pd
from fi_platform import __version__
from fi_platform.database import make_engine
from fi_platform.pricing.service import price_request, load_curve, fields
from fi_platform.risk.service import risk_request
from fi_platform.curves.service import comparison, CONVENTIONS
from fi_platform.market_risk.service import market_request
from fi_platform.exceptions.service import study_request
from fi_platform.exceptions.ledger import initialize, export_ledger, review
from fi_platform.credit.scorecard import score

REPORTS = {
    'upgrade-evidence': 'artifacts/upgrade_phase6_2026-11-17/capability_snapshot.json',
    'walk-forward': 'artifacts/upgrade_phase5_2026-11-17/study/report.json',
    'market-risk': 'artifacts/m5_market_risk/study/report.json',
    'statistics': 'artifacts/m6_statistics/study/report.json',
    'machine-learning': 'artifacts/remediation_v2/ml/report.json',
    'validation': 'artifacts/remediation_v2/validation/report.json',
    'credit': 'artifacts/m10_credit/study/report.json',
}
EXAMPLES = {
    'fixed-bond': 'config/pricing/fixed_bond.json', 'zero-bond': 'config/pricing/zero_bond.json',
    'swap': 'config/pricing/swap.json', 'bond-risk': 'config/risk/bond.json',
    'portfolio-risk': 'config/risk/portfolio.json',
}
HISTORY = 'artifacts/history_audit/history_observations.csv'
HISTORY_SHA = '4951e634c484432433967972bb853294fcc437c6786e661ee1a58d83697db1c5'
_LEDGER_LOCK = Lock()


def plain(value):
    """Serialize dated and numpy results; prohibit NaN/Infinity in the contract."""
    def convert(x):
        if isinstance(x, (date,Path)): return str(x)
        if isinstance(x,np.ndarray): return x.tolist()
        if isinstance(x,np.generic): return x.item()
        raise TypeError(type(x).__name__)
    return json.loads(json.dumps(value,default=convert,allow_nan=False))


def validate_calculation_types(body):
    """Reject malformed JSON types before calling the financial engine contracts."""
    numeric={'rate','max_time','coupon','face','notional','fixed_rate','spread','quantity',
             'yield_quote','clean_price_quote','yield_rate','bump_bps','magnitude_bps'}
    dates={'reference_date','date','settlement','start','end','issue','maturity','effective',
           'first_coupon','penultimate_coupon'}
    objects={'instrument','schedule','discount_curve','projection_curve','yield_convention','fixings'}
    lists={'positions','scenarios','key_tenors_years','shifts_bps'}
    def visit(value):
        if isinstance(value,dict):
            for key,item in value.items():
                if key in numeric and (type(item) not in (int,float) or not math.isfinite(item)):
                    raise ValueError(f'{key} must be a finite number')
                if key in dates and item is not None:
                    if not isinstance(item,str):raise ValueError(f'{key} must be an ISO date string')
                    date.fromisoformat(item)
                if key in objects and not isinstance(item,dict):raise ValueError(f'{key} must be an object')
                if key in lists and not isinstance(item,list):raise ValueError(f'{key} must be an array')
                if key=='fixings':
                    for day,rate in item.items():
                        date.fromisoformat(day)
                        if type(rate) not in (int,float) or not math.isfinite(rate):raise ValueError('Fixings must be finite rates')
                visit(item)
        elif isinstance(value,list):
            if len(value)>100:raise ValueError('Calculation arrays are limited to 100 entries')
            for item in value:visit(item)
    visit(body)


class Platform:
    def __init__(self, root=None, state=None, review_token=None, reviewer=None):
        self.root = Path(root or os.environ.get('FI_PROJECT_ROOT') or Path(__file__).resolve().parents[3]).resolve()
        self.state = Path(state or os.environ.get('FI_APP_STATE') or self.root/'.runtime/application').resolve()
        self.review_token = review_token if review_token is not None else os.environ.get('FI_REVIEW_TOKEN','')
        self.reviewer = reviewer or os.environ.get('FI_REVIEW_ACTOR','authenticated-local-owner')
        self._model_runner = None
        self._model_lock = Lock()

    def read(self, relative):
        # Callers use registry constants, never user-supplied filesystem paths.
        path = (self.root/relative).resolve()
        if not path.is_relative_to(self.root): raise ValueError('Path outside project')
        return json.loads(path.read_bytes())

    def automatic_research(self, refresh=False):
        from .automatic_research import sync, view
        if refresh:
            sync(self.root, self.state)
        return self.envelope(view(self.state), dataset='automatic-treasury-research')

    def model_runs(self):
        from .model_service import ModelRuns
        with self._model_lock:
            if self._model_runner is None:
                self._model_runner = ModelRuns(self.root, self.state)
            return self._model_runner

    def close_model_runs(self):
        with self._model_lock:
            if self._model_runner is not None:
                self._model_runner.engine.dispose()

    def envelope(self, result, *, dataset='treasury-history-2010-2025', as_of=None, evidence=None):
        return plain({'package_version':__version__,'use':'research_only','live_approved':False,
                      'dataset':dataset,'as_of':as_of,'evidence':evidence,'result':result})

    @lru_cache(maxsize=1)
    def _history(self):
        raw=(self.root/HISTORY).read_bytes()
        if hashlib.sha256(raw).hexdigest()!=HISTORY_SHA:raise ValueError('Selected history integrity failure')
        frame=pd.read_csv(self.root/HISTORY)
        if frame.groupby(frame.observed_on.str[:4]).dataset_id.nunique().max()!=1:
            raise ValueError('Ambiguous historical vintage')
        return frame

    def catalog(self):
        frame=self._history()
        return self.envelope({'datasets':[{'id':'treasury-history-2010-2025','rows':len(frame),
                    'valid_rows':int((frame.quality_status=='valid').sum()),'start':frame.observed_on.min(),
                    'end':frame.observed_on.max(),'sha256':HISTORY_SHA,'source':'US Treasury par yields',
                    'unit':'decimal','tenor_months':sorted(map(int,frame.tenor_months.unique())),
                    'vintage_policy':'One selected snapshot per year; not point-in-time revisions'},
                    {'id':'synthetic-credit-10026','source':'Explicitly synthetic borrowers','rows':17280}],
                    'reports':list(REPORTS),'examples':list(EXAMPLES),
                    'curve_dates':sorted(p.stem for p in (self.root/'artifacts/completion/curves').glob('????-??-??.json')),
                    'review_enabled':bool(self.review_token),
                    'constraints':['Research only; no live approval.',
                                   'Cloud 2026 operations snapshots are separate from the frozen 2010–2025 study.',
                                   'ML feature contract bp-8dp-v2 supersedes raw-v1 for the current application.']})

    def market_data(self, start='2025-01-01', end='2025-12-31'):
        a,b=date.fromisoformat(start),date.fromisoformat(end)
        if a>b:raise ValueError('Start must precede end')
        frame=self._history()
        if start<frame.observed_on.min() or end>frame.observed_on.max():raise ValueError('Outside selected data coverage')
        subset=frame[(frame.observed_on>=start)&(frame.observed_on<=end)]
        rows=json.loads(subset.to_json(orient='records'))
        return self.envelope({'observations':rows,'quality_counts':subset.quality_status.value_counts().to_dict(),
                             'unit':'decimal','source_sha256':HISTORY_SHA},as_of=end,evidence=HISTORY)

    def curve(self, day, method='linear'):
        date.fromisoformat(day)
        if method not in ('linear','cubic','ns','nss'):raise ValueError('Unknown curve method')
        path=f'artifacts/completion/curves/{day}.json'
        if not (self.root/path).is_file():raise ValueError('Choose a registered, validated curve date')
        saved=self.read(path)
        if saved['decisions'][method]['status']!='research_eligible':
            return self.envelope({'status':'rejected','decision':saved['decisions'][method],
                                 'all_decisions':saved['decisions'],'curve':[],
                                 'message':'No fallback or pricing on rejected curves.'},as_of=day,evidence=path)
        curve,provenance=load_curve({'kind':'m2_study','report':path,'method':method},self.root)
        times=np.linspace(.25,29.75,119); c=curve.curve
        rows=[{'years':float(t),'zero_rate':float(c.zero_rate(t)),'discount_factor':float(c.discount(t)),
               'forward_3m':float(c.forward_rate(t,t+.25)),'par_yield':float(c.par_yield(t))} for t in times]
        return self.envelope({'status':'research_eligible','curve':rows,'provenance':provenance,
                             'conventions':CONVENTIONS,'all_decisions':saved['decisions']},as_of=day,evidence=path)

    def example(self, name):
        if name not in EXAMPLES:raise ValueError('Unknown example')
        request=self.read(EXAMPLES[name])
        # Resolve registered study paths relative to their original config location.
        return self.envelope(request,evidence=EXAMPLES[name])

    def _safe_curves(self, request):
        request=deepcopy(request)
        for key in ('discount_curve','projection_curve'):
            curve=request.get(key)
            if curve and curve.get('kind')=='m2_study':
                fields(curve,('kind','date','method'),('kind','date','method'))
                date.fromisoformat(curve['date'])
                if curve['method'] not in ('linear','cubic','ns','nss'):raise ValueError('Unknown curve method')
                curve={'kind':'m2_study','report':f"artifacts/completion/curves/{curve['date']}.json",'method':curve['method']}
                request[key]=curve
        return request

    def calculate(self, operation, request):
        fields(request,('request',),('request',))
        if not isinstance(request['request'],dict):raise ValueError('Calculation request must be an object')
        validate_calculation_types(request['request'])
        body=self._safe_curves(request['request'])
        if operation not in ('pricing','interest-risk'):raise ValueError('Unknown calculation')
        result=(price_request if operation=='pricing' else risk_request)(body,self.root)
        is_flat=body['discount_curve']['kind']=='flat'
        return self.envelope(result,dataset='synthetic-flat-curve' if is_flat else 'treasury-history-2010-2025',
                             as_of=body['discount_curve'].get('reference_date') or request['request']['discount_curve'].get('date'))

    def market_risk(self, request):
        fields(request,('confidence','horizon','lookback','simulations','seed','mean_policy'))
        confidence=float(request.get('confidence',.99));horizon=request.get('horizon',1)
        sims=request.get('simulations',5000);lookback=request.get('lookback',250)
        if not .9<=confidence<=.999 or type(horizon)!=int or horizon not in (1,5,10):raise ValueError('Supported confidence .90–.999; horizons 1/5/10 observations')
        if type(sims)!=int or not 1000<=sims<=20000:raise ValueError('Use 1000–20000 simulations')
        if type(lookback)!=int or not 60<=lookback<=1000:raise ValueError('Use 60–1000 lookback observations')
        config=self.read('config/market_risk/study.json');config.pop('backtest',None)
        config.update(confidences=[confidence],horizons=[horizon],simulations=sims,lookback=lookback,
                      seed=request.get('seed',20261115),mean_policy=request.get('mean_policy','zero'))
        result,_=market_request(config,self.root/'config/market_risk')
        return self.envelope(result,as_of=result['valuation_date'])

    def report(self, name):
        if name not in REPORTS:raise ValueError('Unknown report identifier')
        path=REPORTS[name];raw=(self.root/path).read_bytes();report=json.loads(raw)
        return self.envelope(report,dataset='synthetic-credit-10026' if name=='credit' else 'treasury-history-2010-2025',
                             as_of='2025-12-31',evidence={'path':path,'sha256':hashlib.sha256(raw).hexdigest(),
                             'evaluation':'Frozen retrospective study; not a newly unseen holdout'})

    def exception_preview(self, request):
        fields(request,('start','end','policy'),('start','end'))
        if not all(isinstance(request[k],str) for k in ('start','end')):raise ValueError('Detection dates must be ISO strings')
        if 'policy' in request and not isinstance(request['policy'],dict):raise ValueError('Policy must be an object')
        config=self.read('config/exceptions/study.json');config.update(request)
        public,_,provenance=study_request(config,self.root/'config/exceptions')
        return self.envelope({'preview':public,'provenance':provenance,
                             'persisted':False,'note':'Threshold experiment only; saved investigations are unchanged.'},as_of=request['end'])

    def _ledger(self):
        if os.environ.get('FI_APP_POSTGRES_HOST'):
            from sqlalchemy import URL, select, insert, text
            from fi_platform.exceptions.ledger import batches, cases, events
            password=os.environ.get('POSTGRES_PASSWORD')
            if not password:raise ValueError('PostgreSQL password is required')
            url=URL.create('postgresql+psycopg',username=os.environ.get('FI_APP_POSTGRES_USER','fi_user'),
                           password=password,host=os.environ['FI_APP_POSTGRES_HOST'],
                           port=int(os.environ.get('FI_APP_POSTGRES_PORT','5432')),
                           database=os.environ.get('FI_APP_POSTGRES_DB','fi_platform'))
            engine=make_engine(url.render_as_string(hide_password=False))
            initialize(engine)
            with engine.begin() as conn:
                conn.execute(text('SELECT pg_advisory_xact_lock(13190011)'))
                if conn.execute(select(cases.c.case_id).limit(1)).first() is None:
                    path=self.root/'artifacts/m9_exceptions/study/investigations.db'
                    with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as source:
                        source.row_factory=sqlite3.Row
                        for table in (batches,cases,events):
                            rows=[dict(row) for row in source.execute('SELECT * FROM '+table.name)]
                            for row in rows:
                                if 'is_synthetic' in row:row['is_synthetic']=bool(row['is_synthetic'])
                            if rows:conn.execute(insert(table),rows)
            return engine
        target=self.state/'investigations.db'
        with _LEDGER_LOCK:
            self.state.mkdir(parents=True,exist_ok=True)
            if not target.exists():
                # FileLock covers concurrent API/Streamlit processes on the same host.
                from filelock import FileLock
                with FileLock(str(target)+'.init.lock'):
                    if not target.exists():
                        temporary=target.with_suffix('.initializing')
                        shutil.copyfile(self.root/'artifacts/m9_exceptions/study/investigations.db',temporary)
                        os.replace(temporary,target)
        engine=make_engine('sqlite:///'+target.as_posix());initialize(engine)
        return engine

    def exceptions(self):
        engine=self._ledger()
        try:result=export_ledger(engine)
        finally:engine.dispose()
        result['limitations']='Authenticated owner reviews via the application; legacy imported actor labels are unauthenticated. Hashes do not prevent administrator rewrites.'
        return self.envelope(result,evidence='Private runtime ledger; original research archive unchanged')

    def review_case(self, case_id, request, token):
        if not self.review_token or not secrets.compare_digest(str(token),self.review_token):
            raise PermissionError('Review requires the configured owner credential')
        fields(request,('expected_version','action','note','resolution'),('expected_version','action','note'))
        if not isinstance(request['note'],str) or len(request['note'])>4000:raise ValueError('Investigation note must be text up to 4000 characters')
        engine=self._ledger()
        try:event=review(engine,case_id,actor=self.reviewer,**request)
        finally:engine.dispose()
        return self.envelope(event)

    def credit_score(self, request):
        fields(request,('borrowers',),('borrowers',))
        rows=request['borrowers']
        if not isinstance(rows,list) or not 1<=len(rows)<=100:raise ValueError('Provide 1–100 synthetic borrower scenarios')
        card=self.read('artifacts/m10_credit/study/scorecard.json')
        frame=pd.DataFrame(rows)
        result=score(frame,card)
        return self.envelope({'scores':json.loads(result.to_json(orient='records')),
                             'notice':'Synthetic-model what-if calculation only; not lending advice.'},dataset='synthetic-credit-10026')

    def inventory(self):
        result=[]
        for milestone,title,scope in [
            ('M1','Financial Market Data Engine','Public selected vintages; no point-in-time history'),
            ('M2','Yield Curve Construction','Four research methods; rejected curves remain blocked'),
            ('M3','Fixed Income Pricing Engine','Plain bullets and term-rate swaps'),
            ('M4','Interest Rate Risk Engine','Continuous-zero sensitivities, not market-quote recalibration'),
            ('M5','Market Risk Engine','Hypothetical frozen-date P&L and proxy factors'),
            ('M6','Statistical and Time-Series Modelling','Chronological retrospective evaluation'),
            ('M7','Machine Learning for Financial Risk','All requested families; bp-8dp-v2 feature contract'),
            ('M8','Model Development and Validation','Selected models and challengers plus platform-wide evidence inventory'),
            ('M9','Market Data Exception Monitoring','Candidate flags; authenticated owner reviews'),
            ('M10','Credit Risk Modelling Extension','Synthetic scorecard and pooled loss models')]:
            result.append({'module':milestone,'name':title,'scope':scope,'implemented':True,
                           'tests':'See release test-results.xml and verification receipts',
                           'independent_organizational_validation':False,'live_approved':False})
        return self.envelope(result)

    def model_inventory(self):
        records=[]
        detailed=self.report('validation')['result']['registry']
        for name in ('statistics','machine-learning'):
            report=self.report(name)['result']
            for row in report['test']['scores']:
                category,model=row['category'],row['model']
                reviewed=next((c for c in detailed if c.get('category')==category and c.get('estimator')==model),None) if name=='machine-learning' else None
                records.append({'module':'M6' if name=='statistics' else 'M7','model':model,'target':category,
                    'status':'technical_reference_reviewed' if reviewed else 'tested_research_candidate',
                    'validation_card':reviewed.get('model_id') if reviewed else None,
                    'independent_organizational_validation':False,'live_approved':False,
                    'evidence':REPORTS[name]})
        for model in ('PD logistic WoE scorecard','pooled training-default LGD','pooled training-default CCF/EAD','absorbing rating migration'):
            records.append({'module':'M10','model':model,'target':'synthetic credit research',
                            'status':'technical_checks_and_documented_restrictions','live_approved':False,
                            'independent_organizational_validation':False,'evidence':REPORTS['credit']})
        return self.envelope(records)
