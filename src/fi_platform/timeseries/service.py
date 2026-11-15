"""Reproducible M6 statistics/time-series study using audited public yields."""
import csv,hashlib,json
from datetime import date,datetime,timezone
from pathlib import Path
import numpy as np
from fi_platform.market_risk.history import load_history
from fi_platform.pricing.service import fields
from .data import make_features,split_masks,rolling_std
from .diagnostics import descriptive,stationarity,dependence,hac_mean_test
from .study import evaluate_segment,select_validation,heldout_findings


def statistics_request(request,base=Path('.')):
    fields(request,('history','study_start','train_end','validation_end','test_end'),
        ('history','study_start','train_end','validation_end','test_end'))
    history=request['history'];fields(history,('csv','sha256','calendar_dir'),('csv','sha256','calendar_dir'))
    keys=(.25,.5,1,2,3,5,7,10,20,30)
    panel=load_history(base/history['csv'],keys,expected_sha256=history['sha256'],calendar_dir=base/history['calendar_dir'])
    start,train_end,validation_end,test_end=(date.fromisoformat(request[k]) for k in ('study_start','train_end','validation_end','test_end'))
    data=make_features(panel,start,test_end);masks=split_masks(data,train_end,validation_end,test_end)
    train=data.subset(masks['train']);validation=data.subset(masks['validation']);test=data.subset(masks['test'])
    # All inferential/exploratory diagnostics below use the initial train split only.
    idx=train.source_indices;levels=panel.levels[idx];changes=(panel.levels[idx]-panel.levels[idx-1])*10000
    diagnostics={'scope':'initial training split only','levels_percent':descriptive(levels*100,keys),
        'changes_bp':descriptive(changes,keys),'target_level_stationarity':stationarity(train.levels),
        'target_change_stationarity':stationarity(train.changes),'target_change_dependence':dependence(train.changes),
        'squared_change_dependence':dependence(train.changes**2),'mean_change_hac_test':hac_mean_test(train.changes)}
    valid_result=evaluate_segment(train,validation,'validation');selection=select_validation(valid_result)
    refit=data.subset(masks['train']|masks['validation']);test_result=evaluate_segment(refit,test,'test')
    findings=heldout_findings(selection,test_result)
    rolling={window:rolling_std(data.changes,window) for window in (20,60,252)}
    rolling_rows=[{'date':str(d),'change_bp':float(data.changes[i]),
        **{f'vol_{w}_bp':float(values[i]) if np.isfinite(values[i]) else None for w,values in rolling.items()},
        'annualized_vol20_bp':float(rolling[20][i]*np.sqrt(252)) if np.isfinite(rolling[20][i]) else None} for i,d in enumerate(data.dates)]
    provenance=dict(panel.provenance);provenance['factor_mapping']='Direct observed Treasury par yield levels/changes; no pricing-curve proxy mapping in M6.'
    report={'status':'completed' if not valid_result['failures'] and not test_result['failures'] else 'review_required',
        'module':'M6','created_at_utc':datetime.now(timezone.utc).isoformat(),'input':request,'history_provenance':provenance,
        'targets':{'mean':'Next observed 10Y par yield change, in basis points',
            'direction':'Probability next 10Y yield change >0; ties are not-up',
            'variance':'Conditional variance of next 10Y yield change, bp^2; squared change is a noisy zero-mean proxy'},
        'feature_names':list(data.feature_names),'splits':{name:{'start':str(data.subset(mask).dates[0]),'end':str(data.subset(mask).dates[-1]),'targets':int(mask.sum())} for name,mask in masks.items()},
        'diagnostics':diagnostics,'validation':valid_result,'selection':selection,'test':test_result,'heldout_findings':findings,
        'live_forecast_approved':False,'limitations':['Observed publication intervals can span weekends/holidays; no fixed-calendar-day horizon claim.',
            'Selected archived vintages are not point-in-time revision history; chronological splits do not remove revision bias.',
            'One tenor/one-step targets; results do not establish causality, trading profitability or universal stationarity.',
            'ARIMA/linear prediction intervals assume model innovation behavior and omit full model-selection/parameter uncertainty.',
            'GARCH uses zero-mean normal or standardized Student-t innovations; regime breaks can invalidate estimates.',
            'Squared daily change is a noisy volatility proxy; diagnostics are exploratory and p-values are not multiple-testing adjusted.',
            'Annualized rolling volatility uses sqrt(252) only as an explicit display convention, not a multi-day forecast.']}
    feature_rows=[{'target_date':str(d),'forecast_origin':str(origin),'target_change_bp':float(y),
        **dict(zip(data.feature_names,map(float,x)))} for d,origin,x,y in zip(data.dates,data.origin_dates,data.features,data.changes)]
    return report,{'features':feature_rows,'rolling_volatility':rolling_rows}


def write_csv(path,rows):
    if not rows:return
    columns=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('x',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(rows)


def run_request(path,output):
    if output.exists():raise ValueError('Output directory already exists; choose a new path')
    raw=path.read_bytes();report,tables=statistics_request(json.loads(raw),path.resolve().parent)
    report['input_sha256']=hashlib.sha256(raw).hexdigest()
    body=json.dumps(report,indent=2,allow_nan=False)
    output.mkdir(parents=True,exist_ok=False);(output/'report.json').write_text(body,encoding='utf-8')
    for name,rows in tables.items():write_csv(output/(name+'.csv'),rows)
    write_csv(output/'forecasts.csv',report['validation']['predictions']+report['test']['predictions'])
    scores=report['validation']['scores']+report['test']['scores']
    write_csv(output/'model_comparison.csv',[{k:v for k,v in s.items() if not isinstance(v,(list,dict))} for s in scores])
    write_csv(output/'coefficients.csv',[{'stage':stage,'model':name,**coefficient} for stage in ('validation','test')
        for name in ('linear_regression','logistic_regression') for coefficient in report[stage]['fits'].get(name,{}).get('coefficients',[])])
    return report
