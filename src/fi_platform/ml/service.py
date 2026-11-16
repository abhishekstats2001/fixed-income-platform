"""Audited M7 study orchestration and portable research artifacts."""
import hashlib,json
from datetime import date,datetime,timezone
from importlib.metadata import version
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from fi_platform.market_risk.history import load_history
from fi_platform.pricing.service import fields
from fi_platform.timeseries.data import make_features,split_masks
from fi_platform.timeseries.service import write_csv
from .models import SEED,SPECS,VARIANCE_FLOOR
from .study import segment,select,heldout,explain,seed_stability
from .unsupervised import risk_factors,states,anomaly_study


def load_data(request,base):
    required=('history','study_start','train_end','validation_end','test_end')
    fields(request,required+('feature_contract',),required); history=request['history']
    fields(history,('csv','sha256','calendar_dir'),('csv','sha256','calendar_dir'))
    panel=load_history(base/history['csv'],(.25,.5,1,2,3,5,7,10,20,30),
                       expected_sha256=history['sha256'],calendar_dir=base/history['calendar_dir'])
    dates={k:date.fromisoformat(request[k]) for k in required[1:]}
    data=make_features(panel,dates['study_start'],dates['test_end'],request.get('feature_contract','raw-v1'))
    masks=split_masks(data,dates['train_end'],dates['validation_end'],dates['test_end'])
    return panel,data,masks


@threadpool_limits.wrap(limits=1)
def ml_request(request,base=Path('.')):
    panel,data,masks=load_data(request,base)
    train,validation,test=[data.subset(masks[k]) for k in ('train','validation','test')]
    refit=data.subset(masks['train']|masks['validation'])
    valid,valid_models=segment(train,validation,'validation'); selection=select(valid)
    # Also freeze one XGBoost variant for explanation before accessing test outcomes.
    explanation_name=min((s for s in valid['scores'] if s['category']=='mean' and s['model'].startswith('xgboost')),
                         key=lambda s:(s['rmse_bp'],s['model']))['model']
    final,models=segment(refit,test,'test')
    idx=data.source_indices;changes=(panel.levels[idx]-panel.levels[idx-1])*10000
    factors=risk_factors(changes[masks['train']|masks['validation']],changes[masks['test']])
    regimes=states(train.features,refit.features,test.features)
    anomaly=anomaly_study(changes[masks['train']],changes[masks['validation']],changes[masks['test']])
    explanations=explain(models['mean',explanation_name],refit,test,data.feature_names)
    explanations['model']=explanation_name
    provenance=dict(panel.provenance);provenance['factor_mapping']='Direct observed Treasury par yields/changes; no zero-curve proxy.'
    report={'status':'completed','module':'M7','created_at_utc':datetime.now(timezone.utc).isoformat(),
            'input':request,'history_provenance':provenance,
            'versions':{name:version(name) for name in ('scikit-learn','xgboost','lightgbm')},
            'protocol':{'seed':SEED,'candidate_specs':SPECS,'variance_floor_bp2':VARIANCE_FLOOR,
                        'feature_contract':request.get('feature_contract','raw-v1'),
                        'targets':{'mean':'Next observed 10Y change in bp','direction':'Next change >0; ties not-up; decision threshold 0.5',
                                   'variance':'Next squared 10Y change in bp^2, noisy conditional second-moment proxy'},
                        'supervised':'Fit train, select validation, refit train+validation, freeze test parameters. Same six causal M6 features. No test early stopping.',
                        'unsupervised':'PCA/KMeans fitted pre-test; anomaly detector fitted train, thresholds calibrated validation. Same-date anomaly diagnosis is not a forecast.',
                        'research_reuse':'2024-2025 was already examined in M6. This is chronological out-of-sample for M7 fits, not a pristine project-wide untouched holdout.'},
            'splits':{k:{'start':str(data.subset(mask).dates[0]),'end':str(data.subset(mask).dates[-1]),'targets':int(mask.sum())} for k,mask in masks.items()},
            'feature_names':list(data.feature_names),'validation':valid,'selection':selection,'test':final,
            'heldout_findings':heldout(selection,final),'pca':factors,'states':regimes,'anomalies':anomaly,
            'explainability':explanations,'seed_stability':seed_stability(refit,test),
            'live_approved':False,'limitations':[
                'Selected archived vintages are not point-in-time revision histories; chronological splitting cannot eliminate revision bias.',
                'The test period was previously studied in M6; prospective performance requires new data and a separately governed protocol.',
                'Synthetic anomaly labels are controlled probes, not verified historical errors. Metrics depend on injection design and artificial prevalence.',
                'KMeans states have no recession/regime ground truth. PCA factors and SHAP/PDP are descriptive, not causal.',
                'One-step one-tenor forecasts; squared changes are noisy volatility targets. Clipped linear variance forecasts can perform badly.',
                'Small fixed model catalogue, no claims of exhaustive tuning or guaranteed alpha. Seeds and year-wise results are diagnostics, not model reselection.',
                'Correlated predictors complicate attribution; marginal perturbations can be off-support. No deep learning or live trading approval.']}
    tables={'features':[{'target_date':str(d),'forecast_origin':str(o),'actual_change_bp':float(y),**dict(zip(data.feature_names,map(float,x)))} for d,o,y,x in zip(data.dates,data.origin_dates,data.changes,data.features)],
            'pca_scores':[{'date':str(d),**{f'PC{i+1}_bp':float(v) for i,v in enumerate(row)}} for d,row in zip(test.dates,factors['test_scores_bp'])],
            'states':[{'target_date':str(d),'forecast_origin':str(o),'state':int(label)} for d,o,label in zip(test.dates,test.origin_dates,regimes['test_labels'])],
            'anomaly_scores':[{'date':str(d),'model':name,'score':v,'threshold':results['threshold'],'alert':flag} for name,results in anomaly['real_unlabelled'].items() for d,v,flag in zip(test.dates,results['scores'],results['alerts'])],
            'synthetic_anomaly_metrics':anomaly['synthetic_benchmarks'],
            'shap':[{'target_date':str(d),'model':explanation_name,'bias_bp':bias,**dict(zip(data.feature_names,row))} for d,bias,row in zip(test.dates,explanations['bias_bp'],explanations['shap_values_bp'])],
            'permutation_importance':explanations['blocked_permutation'],'partial_dependence':explanations['partial_dependence'],
            'seed_stability':report['seed_stability']}
    return report,tables


def run_request(path,output):
    if output.exists():raise ValueError('Output directory exists; choose a new destination')
    raw=path.read_bytes();report,tables=ml_request(json.loads(raw),path.resolve().parent)
    report['request_sha256']=hashlib.sha256(raw).hexdigest()
    body=json.dumps(report,indent=2,allow_nan=False)
    output.mkdir(parents=True,exist_ok=False);(output/'report.json').write_text(body,encoding='utf-8')
    tables['forecasts']=report['validation']['predictions']+report['test']['predictions']
    for name,rows in [('model_comparison',report['validation']['scores']+report['test']['scores']),
                      ('annual_metrics',report['heldout_findings']['annual_metrics'])]:
        tables[name]=[{k:v for k,v in r.items() if not isinstance(v,(list,dict))} for r in rows]
    for name,rows in tables.items():write_csv(output/(name+'.csv'),rows)
    return report
