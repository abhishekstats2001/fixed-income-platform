"""Strict, reproducible M4 JSON requests; reuse the M3 gated curve loader."""
from datetime import date
import hashlib
import json
from pathlib import Path
from fi_platform.pricing import VanillaSwap,price_bond,yield_to_maturity
from fi_platform.pricing.service import fields,parse_dates,parse_bond,load_curve
from . import DEFAULT_KEYS,Position,portfolio_risk,yield_risk,bond_curve_risk,bond_curve_scenario,scenario_shifts
from .shocks import keys_array


def parse_scenarios(items,keys):
    if not isinstance(items,list):raise ValueError('Scenarios must be a list')
    result=[];names=set()
    for item in items:
        fields(item,('name','channel','shape','magnitude_bps','shifts_bps'),('name',))
        name=item['name']
        if not isinstance(name,str) or not name.strip() or name in names:raise ValueError('Scenario names must be nonempty and unique')
        names.add(name)
        channel=item.get('channel','joint')
        if channel not in ('joint','discount','projection'):raise ValueError('Unknown risk channel')
        if 'shifts_bps' in item:
            if 'shape' in item or 'magnitude_bps' in item:raise ValueError('Choose explicit shifts or a named shape')
            moves=item['shifts_bps']
        else:
            fields(item,('name','channel','shape','magnitude_bps'),('shape','magnitude_bps'))
            moves=scenario_shifts(keys,item['shape'],item['magnitude_bps']).tolist()
        result.append({'name':name,'channel':channel,'shifts_bps':moves})
    return result


def parse_positions(items):
    if not isinstance(items,list):raise ValueError('Positions must be a list')
    positions=[]
    for p in items:
        fields(p,('name','kind','instrument','quantity','currency','settlement','fixings'),('name','kind','instrument','currency'))
        if p['kind']=='bond':
            if 'fixings' in p:raise ValueError('Bonds do not accept fixings')
            instrument=parse_bond(p['instrument'])
        elif p['kind']=='swap':instrument=VanillaSwap(**parse_dates(p['instrument'],('effective','maturity')))
        else:raise ValueError('Position kind must be bond or swap')
        positions.append(Position(p['name'],instrument,p.get('quantity',1.),p['currency'],
            date.fromisoformat(p['settlement']) if 'settlement' in p else None,
            {date.fromisoformat(k):v for k,v in p.get('fixings',{}).items()}))
    return positions


def risk_request(request,base=Path('.')):
    common=('kind','discount_curve','key_tenors_years','bump_bps','scenarios')
    fields(request,common+('instrument','settlement','yield_rate','yield_convention','positions','projection_curve'),('kind','discount_curve'))
    discount,provenance=load_curve(request['discount_curve'],base)
    keys=keys_array(request.get('key_tenors_years',DEFAULT_KEYS))
    bump=request.get('bump_bps',1.)
    scenarios=parse_scenarios(request.get('scenarios',[]),keys)
    if request['kind']=='bond':
        fields(request,common+('instrument','settlement','yield_rate','yield_convention'),('instrument','settlement'))
        bond=parse_bond(request['instrument']);settlement=date.fromisoformat(request['settlement'])
        yc=request.get('yield_convention',{});fields(yc,('frequency','compounding','basis'))
        pv=price_bond(bond,settlement,discount)
        y=request.get('yield_rate')
        if y is None:y=yield_to_maturity(bond,settlement,pv.clean_per_100,**yc)
        result={'yield':yield_risk(bond,settlement,y,bump_bps=bump,**yc),
            'curve':bond_curve_risk(bond,settlement,discount,keys=keys,bump_bps=bump),'scenarios':[]}
        for scenario in scenarios:
            if scenario['channel'] not in ('joint','discount'):raise ValueError('Bond scenarios use discount or joint channel')
            result['scenarios'].append({**scenario,**bond_curve_scenario(bond,settlement,discount,keys,scenario['shifts_bps'])})
        result['yield_source']='explicit quote' if request.get('yield_rate') is not None else 'implied by curve price'
    elif request['kind']=='portfolio':
        fields(request,common+('positions','projection_curve'),('positions',))
        positions=parse_positions(request['positions'])
        projection,pp=load_curve(request['projection_curve'],base) if 'projection_curve' in request else (discount,provenance)
        result=portfolio_risk(positions,discount,projection,keys=keys,bump_bps=bump,scenarios=scenarios)
        result['projection_provenance']=pp
    else:raise ValueError('Risk kind must be bond or portfolio')
    return {'status':'completed','module':'M4','kind':request['kind'],'input':request,
        'discount_provenance':provenance,'result':result,'live_risk_approved':False}


def run_request(path,output):
    if output.exists():raise ValueError('Output already exists; choose a new report path')
    raw=path.read_bytes();report=risk_request(json.loads(raw),path.resolve().parent)
    report['input_sha256']=hashlib.sha256(raw).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x',encoding='utf-8') as stream:json.dump(report,stream,indent=2,allow_nan=False)
    return report
