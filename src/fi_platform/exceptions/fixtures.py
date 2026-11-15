"""Explicitly synthetic, controlled detections; never labelled institutional events."""
from datetime import date,timedelta
from dataclasses import replace
import math
from .detector import Quote,TENORS,Policy,detect,digest


def synthetic_base(n=140):
    dates=[];d=date(2024,1,2)
    while len(dates)<n:
        if d.weekday()<5:dates.append(d)
        d+=timedelta(days=1)
    quotes=[Quote(day,t,.025+t*.000002+i*.000002+math.sin(i*.7)*.000001,f'{i}-{t}') for i,day in enumerate(dates) for t in TENORS]
    return dates,quotes


def scenarios(policy=None):
    policy=policy or Policy();dates,base=synthetic_base();target=dates[100];results=[]
    definitions=[('jump','day_over_day_move',120),('zscore','zscore_breach',120),('robust','abnormal_change',120),
                 ('slope','curve_slope_change','120M-24M'),('missing_quote','missing_observation',120),
                 ('missing_date','missing_observation',120),('stale','stale_candidate',120),
                 ('duplicate','duplicate_observation',120),('conflict','duplicate_observation',120),
                 ('maturity','maturity_inconsistency',60)]
    for name,category,instrument in definitions:
        quotes=list(base);expected_day=target
        if name in ('jump','zscore','robust','slope','maturity'):
            tenor=24 if name=='slope' else 60 if name=='maturity' else 120
            bump={'jump':.01,'zscore':.002,'robust':.002,'slope':-.006,'maturity':.025}[name]
            quotes=[replace(q,rate=q.rate+bump) if q.day==target and q.tenor==tenor else q for q in quotes]
        elif name.startswith('missing'):
            quotes=[q for q in quotes if not (q.day==target and (name=='missing_date' or q.tenor==120))]
        elif name=='stale':
            value=next(q.rate for q in quotes if q.day==target and q.tenor==120);expected_day=dates[109]
            quotes=[replace(q,rate=value) if target<=q.day<=dates[109] and q.tenor==120 else q for q in quotes]
        else:
            existing=next(q for q in quotes if q.day==target and q.tenor==120)
            quotes.append(replace(existing,record_id='additional-'+name,rate=existing.rate+(.001 if name=='conflict' else 0)))
        snapshot=digest({'synthetic_scenario':name,'version':1})
        result=detect(quotes,dates,policy,dates[0],dates[-1],snapshot,True)
        matched=[c for c in result['cases'] if c['category']==category and c['instrument']==str(instrument) and c['observed_on']==str(expected_day)]
        results.append({'name':name,'expected_category':category,'expected_instrument':str(instrument),'expected_date':str(expected_day),
                        'detected':bool(matched),'matched_case_id':matched[0]['case_id'] if matched else None,
                        'report':result,'quotes':quotes,'calendar':dates})
    return results
