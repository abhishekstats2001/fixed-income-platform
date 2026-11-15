"""Serializable pricing requests and a gated bridge from archived M2 studies."""
from dataclasses import asdict
from datetime import date
import hashlib
import json
from pathlib import Path
import numpy as np
from fi_platform.curves.service import comparison
from fi_platform.curves.policy import assess
from . import (ScheduleSpec,FixedRateBond,ZeroCouponBond,FlatCurve,DatedCurve,
               price_bond,price_from_yield,yield_to_maturity,VanillaSwap,price_swap)


def fields(data, allowed, required=()):
    if not isinstance(data,dict): raise ValueError('Expected a JSON object')
    if set(data)-set(allowed): raise ValueError(f'Unknown fields: {sorted(set(data)-set(allowed))}')
    if set(required)-set(data): raise ValueError(f'Missing fields: {sorted(set(required)-set(data))}')


def parse_dates(data, names):
    result=dict(data)
    for name in names:
        if result.get(name) is not None: result[name]=date.fromisoformat(result[name])
    return result


def load_curve(data: dict, base: Path) -> tuple[DatedCurve,dict]:
    fields(data,('kind','reference_date','rate','max_time','label','report','method'),('kind',))
    if data['kind']=='flat':
        fields(data,('kind','reference_date','rate','max_time','label'),('reference_date','rate'))
        curve=DatedCurve(date.fromisoformat(data['reference_date']),FlatCurve(data['rate'],data.get('max_time',100)),
            data.get('label','synthetic flat continuous-zero curve'))
        return curve,{'kind':'synthetic_flat','rate':data['rate'],'time_basis':'ACT/365F'}
    if data['kind']=='m2_study':
        fields(data,('kind','report','method'),('report',))
        path=(base/data['report']).resolve()
        raw=path.read_bytes()
        report=json.loads(raw)
        method=data.get('method',report.get('selected_research_method'))
        if method is None or method not in report.get('decisions',{}):
            raise ValueError('M2 date has no eligible selected research curve; no automatic fallback')
        if report['decisions'][method]['status']!='research_eligible':
            raise ValueError('Requested M2 curve was rejected by its research policy')
        times=np.asarray(report['inputs']['times']); rates=np.asarray(report['inputs']['par_rates'])
        curves,details=comparison(times,rates)
        keep=times!=5.
        held,_=comparison(times[keep],rates[keep])
        error=float((held[method].par_yield(5.)-rates[~keep][0])*10000)
        decision=assess(details[method],error,report.get('sensitivity',{}).get(method))
        if decision['status']!='research_eligible': raise ValueError('Recomputed M2 curve fails research gates')
        return DatedCurve(date.fromisoformat(report['date']),curves[method],f'M2 Treasury research {method}'),{
            'kind':'m2_study','method':method,'source_report_sha256':hashlib.sha256(raw).hexdigest(),
            'dataset_id':report['inputs']['dataset_id'],'raw_sha256':report['inputs']['raw_sha256'],
            'research_decision':decision,'time_basis':'ACT/365F mapped to synthetic M2 year fractions',
            'live_pricing_approved':False}
    raise ValueError('Curve kind must be flat or m2_study')


def parse_bond(instrument):
    fields(instrument,('type','schedule','coupon','face','day_count','issue','maturity','calendar','payment_roll'),('type',))
    if instrument['type']=='fixed':
        fields(instrument,('type','schedule','coupon','face','day_count'),('schedule','coupon'))
        spec=ScheduleSpec(**parse_dates(instrument['schedule'],('start','end','first_coupon','penultimate_coupon')))
        return FixedRateBond(spec,instrument['coupon'],instrument.get('face',100),instrument.get('day_count','ACT/ACT-ICMA'))
    if instrument['type']=='zero':
        fields(instrument,('type','issue','maturity','face','calendar','payment_roll'),('issue','maturity'))
        return ZeroCouponBond(**parse_dates({k:v for k,v in instrument.items() if k!='type'},('issue','maturity')))
    raise ValueError('Bond type must be fixed or zero')


def price_request(request: dict, base: Path = Path('.')) -> dict:
    fields(request,('kind','instrument','settlement','discount_curve','projection_curve','fixings',
                    'yield_quote','clean_price_quote','yield_convention'),('kind','instrument','discount_curve'))
    discount,provenance=load_curve(request['discount_curve'],base)
    instrument=request['instrument']
    if request['kind']=='bond':
        if 'projection_curve' in request or 'fixings' in request: raise ValueError('Bond request has swap-only fields')
        bond=parse_bond(instrument)
        if 'settlement' not in request: raise ValueError('Bond settlement is required')
        settlement=date.fromisoformat(request['settlement'])
        yc=request.get('yield_convention',{})
        fields(yc,('frequency','basis','compounding'))
        pv=price_bond(bond,settlement,discount)
        result={'curve_price':asdict(pv),'cashflows':[asdict(f) for f in bond.cashflows()],
            'yield_convention':{'frequency':2,'basis':'ACT/365F','compounding':'periodic',**yc},
            'curve_implied_ytm':yield_to_maturity(bond,settlement,pv.clean_per_100,**yc)}
        if 'yield_quote' in request:
            quoted=price_from_yield(bond,settlement,request['yield_quote'],**yc)
            result['yield_quote_price']=asdict(quoted)
            result['recovered_quote_yield']=yield_to_maturity(bond,settlement,quoted.clean_per_100,**yc)
        if 'clean_price_quote' in request:
            result['input_clean_price_ytm']=yield_to_maturity(bond,settlement,request['clean_price_quote'],**yc)
    elif request['kind']=='swap':
        if any(k in request for k in ('settlement','yield_quote','clean_price_quote','yield_convention')):
            raise ValueError('Swap request has bond-only fields')
        swap=VanillaSwap(**parse_dates(instrument,('effective','maturity')))
        projection,projection_provenance=load_curve(request['projection_curve'],base) if 'projection_curve' in request else (discount,provenance)
        result=price_swap(swap,discount,projection,{date.fromisoformat(k):v for k,v in request.get('fixings',{}).items()})
        result['projection_provenance']=projection_provenance
    else: raise ValueError('Request kind must be bond or swap')
    return {'status':'completed','module':'M3','kind':request['kind'],'input':request,
        'discount_provenance':provenance,'result':result,'live_pricing_approved':False}


def run_request(path: Path, output: Path) -> dict:
    if output.exists(): raise ValueError('Output already exists; choose a new report path')
    raw=path.read_bytes()
    result=price_request(json.loads(raw),path.resolve().parent)
    result['input_sha256']=hashlib.sha256(raw).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    # Exclusive creation protects existing reports, including concurrent writers.
    with output.open('x',encoding='utf-8') as stream:
        json.dump(result,stream,indent=2,default=str,allow_nan=False)
    return result
