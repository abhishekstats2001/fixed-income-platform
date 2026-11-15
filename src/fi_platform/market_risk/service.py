"""Audited-data M5 study: forecasts, stress replay, rolling exceptions and files."""
import csv,hashlib,json
from datetime import date,datetime,timezone
from pathlib import Path
import numpy as np
from fi_platform.pricing.service import fields,load_curve
from fi_platform.risk.service import parse_positions,parse_scenarios
from fi_platform.risk.shocks import DEFAULT_KEYS
from . import ScenarioPricer,load_history,forecast,rolling_backtest
from .metrics import integer,confidence_level


def market_request(request,base=Path('.')):
    fields(request,('portfolio','history','lookback','confidences','horizons','simulations','seed','mean_policy',
        'historical_stresses','hypothetical_stresses','backtest'),('portfolio','history'))
    pp=(base/request['portfolio']).resolve();raw=pp.read_bytes();p=json.loads(raw)
    fields(p,('positions','discount_curve','projection_curve','key_tenors_years'),('positions','discount_curve'))
    positions=parse_positions(p['positions']);discount,dp=load_curve(p['discount_curve'],pp.parent)
    projection,pr=load_curve(p['projection_curve'],pp.parent) if 'projection_curve' in p else (discount,dp)
    keys=p.get('key_tenors_years',DEFAULT_KEYS);pricer=ScenarioPricer(positions,discount,projection,keys=keys)
    history=request['history'];fields(history,('csv','sha256','calendar_dir','mapping'),('csv','sha256','calendar_dir','mapping'))
    if history['mapping']!='treasury_par_changes_as_zero_proxy':raise ValueError('Explicit Treasury-par-to-zero proxy mapping is required')
    panel=load_history(base/history['csv'],keys,expected_sha256=history['sha256'],calendar_dir=base/history['calendar_dir'])
    if discount.reference_date not in panel.dates:raise ValueError('Valuation date must have a dated historical observation')
    lookback=request.get('lookback',250);integer(lookback,'Lookback',2)
    confidences=request.get('confidences',[.95,.99]);horizons=request.get('horizons',[1,10])
    if not isinstance(confidences,list) or not confidences:raise ValueError('Confidences must be a nonempty list')
    for c in confidences:confidence_level(c)
    if len(set(confidences))!=len(confidences):raise ValueError('Duplicate confidence levels')
    if not isinstance(horizons,list) or not horizons or len(set(horizons))!=len(horizons):raise ValueError('Need unique horizons')
    for h in horizons:integer(h,'Horizon')
    simulations=request.get('simulations',20000);seed=request.get('seed',17);mean_policy=request.get('mean_policy','zero')
    changes,window=panel.window(discount.reference_date,lookback)
    forecasts=[];distribution_rows=[]
    for h in horizons:
        result,losses=forecast(pricer,changes,confidences,horizon=h,simulations=simulations,seed=seed+h,mean_policy=mean_policy)
        forecasts.append(result)
        for method,values in losses.items():
            distribution_rows.extend({'method':method,'horizon_observations':h,'scenario':i,'loss':float(v)} for i,v in enumerate(values.sum(axis=1)))
    stresses=[];names=set()
    for item in request.get('historical_stresses',[]):
        fields(item,('name','start','end'),('name','start','end'))
        if not isinstance(item['name'],str) or not item['name'].strip() or item['name'] in names:raise ValueError('Stress names must be unique and nonempty')
        names.add(item['name']);moves=panel.event(date.fromisoformat(item['start']),date.fromisoformat(item['end']),discount.reference_date)
        pnl=pricer.pnl(moves[None,:])[0]
        stresses.append({**item,'kind':'historical','channel':'joint','shifts_bps':(moves*10000).tolist(),
            'pnl':float(pnl.sum()),'loss':float(-pnl.sum()),'positions':dict(zip(pricer.names,map(float,pnl)))})
    for item in parse_scenarios(request.get('hypothetical_stresses',[]),keys):
        if item['name'] in names:raise ValueError('Duplicate stress name')
        names.add(item['name']);engine=pricer if item['channel']=='joint' else ScenarioPricer(positions,discount,projection,keys=keys,channel=item['channel'])
        moves=np.asarray(item['shifts_bps'],dtype=float)/10000;pnl=engine.pnl(moves[None,:])[0]
        stresses.append({**item,'kind':'hypothetical','pnl':float(pnl.sum()),'loss':float(-pnl.sum()),
            'positions':dict(zip(pricer.names,map(float,pnl)))})
    backtest=None
    if 'backtest' in request:
        bt=request['backtest'];fields(bt,('start','end','simulations'),('start','end'))
        backtest=rolling_backtest(pricer,panel,date.fromisoformat(bt['start']),date.fromisoformat(bt['end']),
            lookback=lookback,confidences=confidences,simulations=bt.get('simulations',4000),seed=seed,mean_policy=mean_policy)
    report={'status':'completed','module':'M5','created_at_utc':datetime.now(timezone.utc).isoformat(),
        'input':request,'portfolio_sha256':hashlib.sha256(raw).hexdigest(),
        'valuation_date':str(discount.reference_date),'currency':pricer.currency,
        'portfolio_positions':[{'name':name,'value':float(v)} for name,v in zip(pricer.names,pricer.base_values)],
        'discount_provenance':dp,'projection_provenance':pr,'history_provenance':panel.provenance,
        'key_tenors_years':list(map(float,keys)),'calibration_window':window,'mean_policy':mean_policy,
        'forecasts':forecasts,'stresses':stresses,'backtest':backtest,'live_risk_approved':False,
        'limitations':['Synthetic portfolio with Treasury par changes mapped to joint zero-rate proxy shocks; no swap-basis calibration.',
            'Frozen-date risk-only P&L; no carry, cash settlements, aging, position changes, liquidity, credit or FX.',
            'Historical tail has few independent observations; overlapping multi-day windows are dependent.',
            'Gaussian models assume iid changes, constant estimated covariance and thin tails; parameter uncertainty not included.',
            'Selected archived vintages are not a point-in-time data-revision database.',
            'VaR exceptions and descriptive ES diagnostics are research evidence, not regulatory compliance or live-model approval.']}
    return report,distribution_rows


def write_csv(path,rows):
    if not rows:return
    with path.open('x',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)


def run_request(path,output):
    if output.exists():raise ValueError('Output directory already exists; choose a new path')
    raw=path.read_bytes();report,distribution=market_request(json.loads(raw),path.resolve().parent)
    report['input_sha256']=hashlib.sha256(raw).hexdigest()
    output.mkdir(parents=True,exist_ok=False)
    with (output/'report.json').open('x',encoding='utf-8') as stream:json.dump(report,stream,indent=2,allow_nan=False)
    write_csv(output/'loss_distribution.csv',distribution)
    write_csv(output/'model_comparison.csv',[{'method':m['method'],'confidence':m['confidence'],
        'horizon_observations':m['horizon_observations'],'var':m['var'],'expected_shortfall':m['expected_shortfall']}
        for f in report['forecasts'] for m in f['models']])
    if report['backtest']:
        write_csv(output/'rolling_backtest.csv',report['backtest']['rows'])
        write_csv(output/'exceptions.csv',[r for r in report['backtest']['rows'] if r['exception']])
    return report
