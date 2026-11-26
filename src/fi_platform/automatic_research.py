"""Automatic Treasury-only research over immutable public snapshots.

Historical study artifacts remain unchanged. Promotion is research-only; failed
references/holdout checks never advance the last-success pointer. No pickle.
"""
from datetime import date, datetime, timezone, timedelta
from pathlib import Path
import hashlib
import io
import json
import os
import subprocess
import re
from importlib.metadata import version
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
HISTORY = 'artifacts/history_audit/history_observations.csv'
HISTORY_SHA = '4951e634c484432433967972bb853294fcc437c6786e661ee1a58d83697db1c5'
from fi_platform.market_risk.history import HistoryPanel
from fi_platform.monitoring import publication_dates, latest_due
from fi_platform.timeseries.data import make_features, canonical_features
from fi_platform.ml.models import SPECS, SEED, fit_model, predict
from fi_platform.ml.walk_forward import run_study, calibrated
from fi_platform.ml.promotion import DEFAULT_POLICY, BASELINES
from fi_platform.validation.walk_forward import ml_reference, reference_check, arima_reference
from fi_platform.timeseries.models import ARIMA_SPECS, fit_arima, fit_garch, garch_recursion
from fi_platform.timeseries.regression import fit_regression
from fi_platform.validation.reference import qr_fit, newton_logit, reference_predict
from fi_platform.credit.scorecard import calibrate
from scipy.special import logit

PROTOCOL = {'version':'treasury-auto-v1','feature_contract':'bp-8dp-v2',
            'validation_folds':3,'block_observations':63,'calibration_observations':126,
            'minimum_training_observations':1000,'training_start':'2011-01-03',
            'promotion':DEFAULT_POLICY,'maximum_holdout_relative_deterioration':.10,
            'candidate_specs':SPECS,'seed':SEED}
TENORS=(3,6,12,24,36,60,84,120,240,360)


def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(Path(path).read_bytes())
def encode(value):return (json.dumps(value,indent=2,allow_nan=False,default=str)+'\n').encode()
def atomic(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix('.tmp');tmp.write_bytes(encode(value));tmp.replace(path)
def contained(root,relative):
    p=(root/relative).resolve()
    if not p.is_relative_to(root.resolve()):raise ValueError('Path outside registered state')
    return p


def observations(raw, *, verified_archive=False):
    frame=pd.read_csv(io.BytesIO(raw),dtype={'dataset_id':str})
    if verified_archive and 'is_synthetic' not in frame.columns:
        # Only the exact pinned public archive may use its older schema.
        frame['is_synthetic']=False
    required={'observed_on','tenor_months','rate','is_synthetic','quote_type','unit','quality_status','dataset_id'}
    if not required.issubset(frame.columns):raise ValueError('Missing observation columns')
    if not frame.is_synthetic.astype(str).str.lower().isin(['false','0']).all():raise ValueError('Only real public observations permitted')
    if not frame.quote_type.eq('par_yield').all() or not frame.unit.eq('decimal').all():raise ValueError('Decimal Treasury par observations required')
    frame['observed_on']=pd.to_datetime(frame.observed_on,format='%Y-%m-%d',errors='raise').dt.date
    if frame.duplicated(['observed_on','tenor_months']).any():raise ValueError('Duplicate date/tenor')
    if set(frame.tenor_months)!=set(TENORS):raise ValueError('Ten selected maturities required')
    if not frame.tenor_months.isin(TENORS).all():raise ValueError('Unsupported maturity')
    valid=frame.quality_status.eq('valid') & frame.rate.notna()
    if not np.isfinite(frame.loc[valid,'rate']).all() or (frame.loc[valid,'rate'].abs()>1).any():raise ValueError('Invalid rate')
    frame.loc[~valid,'rate']=np.nan
    return frame


def load_panel(root,state,output,now):
    latest=read(state/'latest_run.json');success=read(state/'latest_success.json')
    if latest['status']!='fresh' or success['status']!='fresh' or latest['run_id']!=success['run_id']:
        raise ValueError('Latest ingestion must be fresh; stale last-success cannot train')
    if success['expected_latest_date']!=str(latest_due(now)):raise ValueError('Snapshot not current for due publication')
    snapshot=success['snapshot']
    if not re.fullmatch(r'snapshots/[a-f0-9]{64}',snapshot):raise ValueError('Invalid snapshot identity')
    folder=contained(state,snapshot);raws={}
    for name in ['observations.csv','dataset.json','findings.csv']:
        raw=(folder/name).read_bytes()
        if sha(raw)!=success['snapshot_sha256'][name]:raise ValueError('Snapshot checksum mismatch')
        raws[name]=raw
    meta=json.loads(raws['dataset.json'])
    if meta['is_synthetic'] or not meta['source_url'].startswith('https://home.treasury.gov/resource-center/data-chart-center/interest-rates/pages/xml?'):
        raise ValueError('Public Treasury snapshot required')
    if folder.name!=meta['dataset_id'] or success['ingestion']['dataset_id']!=meta['dataset_id']:raise ValueError('Dataset identity mismatch')
    archive=contained(state,meta['raw_archive'])
    if sha(archive.read_bytes())!=meta['raw_sha256']:raise ValueError('Raw Treasury checksum mismatch')
    historical=(root/HISTORY).read_bytes()
    if sha(historical)!=HISTORY_SHA:raise ValueError('Historical input changed')
    history=observations(historical,verified_archive=True);current=observations(raws['observations.csv'])
    years={d.year for d in current.observed_on}
    if years!={meta['expected_year']}:raise ValueError('Annual snapshot must have one declared year')
    # Replace an entire annual vintage, never append overlapping revisions.
    history=history[~history.observed_on.map(lambda d:d.year in years)]
    frame=pd.concat([history,current],ignore_index=True).sort_values(['observed_on','tenor_months'])
    if frame.groupby(frame.observed_on.map(lambda d:d.year)).dataset_id.nunique().max()!=1:raise ValueError('Multiple annual vintages')
    end=date.fromisoformat(success['latest_complete_date']);start=date.fromisoformat(PROTOCOL['training_start'])
    if max(current.observed_on)!=end or end>now.date():raise ValueError('Unexpected snapshot end date')
    frame=frame[(frame.observed_on>=start)&(frame.observed_on<=end)]
    expected=sorted(publication_dates(start,end));wide=frame.pivot(index='observed_on',columns='tenor_months',values='rate').reindex(index=expected,columns=TENORS)
    if set(frame.observed_on)!=set(expected) or wide.isna().any().any():raise ValueError('Missing/unexpected date or invalid rate: no gap filling')
    provenance={'history_sha256':HISTORY_SHA,'snapshot':snapshot,'snapshot_sha256':success['snapshot_sha256'],
                'raw_sha256':meta['raw_sha256'],'source_url':meta['source_url'],'ingestion_run_url':success['workflow_run_url'],
                'first_date':str(start),'last_date':str(end),'annual_vintages':{str(y):str(g.dataset_id.iloc[0]) for y,g in frame.groupby(frame.observed_on.map(lambda d:d.year))},
                'vintage_limit':'Latest selected annual vintages, not a point-in-time revision database. Repeated holdouts are retrospective.'}
    output.mkdir(parents=True,exist_ok=True)
    frame.to_csv(output/'selected_observations.csv',index=False,lineterminator='\n')
    return HistoryPanel(tuple(expected),np.array(TENORS)/12,wide.to_numpy(),provenance),provenance


def request_for(data):
    n=PROTOCOL['block_observations'];blocks=[]
    first=len(data.dates)-4*n
    if first<PROTOCOL['minimum_training_observations']+PROTOCOL['calibration_observations']:raise ValueError('Insufficient history')
    for i in range(4):
        blocks.append({'name':f'validation_{i+1}' if i<3 else 'holdout','stage':'validation' if i<3 else 'test',
                       'start':str(data.dates[first+i*n]),'end':str(data.dates[first+(i+1)*n-1])})
    return {'horizon_observations':1,'blocks':blocks,'windows':{'window':'expanding','min_train':PROTOCOL['minimum_training_observations'],
            'calibration_size':PROTOCOL['calibration_observations'],'min_evaluation':n},'promotion':PROTOCOL['promotion']}


def next_features(panel):
    j=list(panel.keys).index(10.);k=list(panel.keys).index(2.)
    y=np.diff(panel.levels[:,j])*10000
    x=[y[-1],y[-2],y[-5],panel.levels[-1,j]*10000,(panel.levels[-1,j]-panel.levels[-1,k])*10000,np.std(y[-20:],ddof=1)]
    return canonical_features([x],'bp-8dp-v2')


def model_export(model):
    if hasattr(model,'steps'):
        scaler,fit=[s[1] for s in model.steps]
        return {'format':'scaled-linear','center':scaler.mean_.tolist(),'scale':scaler.scale_.tolist(),
                'coefficient':fit.coef_.tolist(),'intercept':np.asarray(fit.intercept_).tolist()}
    if hasattr(model,'booster_'):return {'format':'lightgbm-json','model':model.booster_.dump_model()}
    if hasattr(model,'get_booster'):return {'format':'xgboost-json','model':json.loads(model.get_booster().save_raw(raw_format='json'))}
    trees=model.estimators_ if hasattr(model,'estimators_') else [model]
    return {'format':'sklearn-numeric-trees','trees':[{'left':t.tree_.children_left.tolist(),'right':t.tree_.children_right.tolist(),
            'feature':t.tree_.feature.tolist(),'threshold':t.tree_.threshold.tolist(),'value':t.tree_.value.tolist()} for t in trees]}


def final_forecast(name,category,data,x):
    """Refit chosen identity on mature history. Unknown targets never enter fitting."""
    sigmoid=name.endswith('_sigmoid');base=name.removesuffix('_sigmoid')
    n=PROTOCOL['calibration_observations'] if sigmoid else 0
    training=data.subset(np.arange(len(data.dates))<len(data.dates)-n) if n else data
    cal=data.subset(np.arange(len(data.dates))>=len(data.dates)-n) if n else None
    future_x=np.vstack([cal.features,x]) if n else x
    y=training.changes;known=cal.changes if n else np.array([])
    details={'model':name,'category':category,'parameter_training_end':str(training.dates[-1]),'training_observations':len(y)}
    if base in SPECS:
        model=fit_model(base,category,training.features,y,feature_contract='bp-8dp-v2')
        values=predict(model,category,future_x);reference=ml_reference(model,category,future_x)
        details['fit']=model_export(model)
    elif base in ('linear_regression','logistic_regression'):
        kind='linear' if category=='mean' else 'logistic';target=y if category=='mean' else (y>0).astype(int)
        model=fit_regression(training.features,target,training.feature_names,kind)
        values=model.predict(future_x);ref=qr_fit(training.features,target) if category=='mean' else newton_logit(training.features,target)
        reference=reference_predict(ref,future_x,category);details['fit']=model.metadata
    elif base in ARIMA_SPECS:
        order=ARIMA_SPECS[base];tr=training.levels if order[1] else y
        known_values=cal.levels if n and order[1] else known
        model,details['fit']=fit_arima(tr,order)
        if n:model=model.append(known_values,refit=False)
        value=float(np.asarray(model.forecast(1))[0])-(float(known_values[-1] if n else tr[-1]) if order[1] else 0)
        # Only known observations update states; the final placeholder is never fitted,
        # scored or published as an observation. It cannot affect its own prior forecast.
        reference_model,_=fit_arima(tr,order)
        reference=arima_reference(reference_model,tr,np.r_[known_values,0.])
        if n:
            from fi_platform.timeseries.models import predict_arima
            first,_=predict_arima(reference_model,tr,known_values)
            values=np.r_[first,value]
        else:values=np.array([value])
    elif base.startswith('GARCH'):
        model,details['fit']=fit_garch(y,'t' if base.endswith('_t') else 'normal');p=model.params
        values=garch_recursion(p['omega'],p['alpha[1]'],p['beta[1]'],y[-1],float(model.conditional_volatility[-1]**2),np.r_[known,0.])
        v=float(model.conditional_volatility[-1]**2);last=y[-1];reference=[]
        for actual in np.r_[known,0.]:
            v=float(p['omega']+p['alpha[1]']*last*last+p['beta[1]']*v);reference.append(v);last=actual
    else:
        history=list(y);v=float(np.mean(y[:20]**2))
        for a in y:v=.94*v+.06*a*a
        values=[]
        for i,a in enumerate(np.r_[known,0.]):
            if base=='zero_change':value=0.
            elif base=='training_mean':value=float(y.mean())
            elif base=='last_change':value=float(future_x[i,0])
            elif base=='training_up_rate':value=float(np.mean(y>0))
            elif base=='constant_variance':value=float(np.mean(y*y))
            elif base in ('rolling20','rolling60'):value=float(np.mean(np.asarray(history[-int(base[7:]):])**2))
            elif base=='EWMA094':value=v
            else:raise ValueError('Missing final adapter: '+base)
            values.append(max(value,1e-12) if category=='variance' else value);history.append(float(a));v=.94*v+.06*a*a
        reference=list(values);details['fit']={'type':'baseline','training_mean':float(y.mean()),'training_up_rate':float(np.mean(y>0)),
                'recent_changes_bp':y[-60:].tolist()}
    if sigmoid:
        calibration=calibrate(logit(np.clip(np.asarray(values)[:n],1e-8,1-1e-8)),(cal.changes>0).astype(int))
        values=calibrated(values,calibration);reference=calibrated(reference,calibration)
        details.update(probability_calibration=calibration,calibration_end=str(cal.dates[-1]))
    details['reference']=reference_check(values,reference)
    if not details['reference']['passed']:raise ValueError('Final prediction reference failed')
    value=float(values[-1])
    if not np.isfinite(value) or (category=='direction' and not 0<=value<=1) or (category=='variance' and value<=0):raise ValueError('Invalid final forecast')
    details.update(forecast=value,forecast_origin=str(data.dates[-1]),feature_contract='bp-8dp-v2',production_approved=False)
    return details


@threadpool_limits.wrap(limits=1)
def run(root,state,output,*,now=None,code_revision='local',run_url=''):
    root,state,output=Path(root).resolve(),Path(state).resolve(),Path(output).resolve()
    if output==root or output==root/'artifacts' or output==root/'data':raise ValueError('Refusing original data/artifact directory')
    if output.exists() or output==state or output.is_relative_to(state) or state.is_relative_to(output):raise ValueError('New output outside durable state required')
    output.mkdir(parents=True);now=now or datetime.now(timezone.utc)
    if now.tzinfo is None:raise ValueError('Timezone-aware clock required')
    research=state/'research';report={'status':'started','created_at':now.isoformat(),'code_revision':code_revision,'workflow_run_url':run_url,'protocol':PROTOCOL,'production_approved':False}
    try:
        report['phase']='input_validation'
        panel,provenance=load_panel(root,state,output,now)
        sources={p.relative_to(root).as_posix():sha(p.read_bytes().replace(b'\r\n',b'\n')) for p in sorted((root/'src').rglob('*.py'))}
        for rel in ['scripts/automatic_research.py','requirements-app-lock.txt','.github/workflows/automatic-research.yml']:
            if (root/rel).exists():sources[rel]=sha((root/rel).read_bytes().replace(b'\r\n',b'\n'))
        dirty=subprocess.run(['git','-C',str(root),'status','--porcelain'],capture_output=True,text=True)
        report.update(source_hashes=sources,working_tree_dirty=bool(dirty.stdout.strip()) if dirty.returncode==0 else None)
        # Receipt URLs change on every ingestion, even if annual data bytes do not.
        content_provenance={k:v for k,v in provenance.items() if k!='ingestion_run_url'}
        identity=sha(encode({'provenance':content_provenance,'protocol':PROTOCOL,'code_revision':code_revision,'source_hashes':sources}))
        report.update(run_id=identity,as_of=str(panel.dates[-1]),provenance=provenance)
        previous=read(research/'latest_success.json') if (research/'latest_success.json').exists() else None
        if previous and previous['run_id']==identity:
            report.update(status='skipped_unchanged',reason='Same verified annual snapshot, historical input, code revision and protocol')
        else:
            data=make_features(panel,date.fromisoformat(PROTOCOL['training_start'])+timedelta(days=45),panel.dates[-1],'bp-8dp-v2')
            report['phase']='chronological_evaluation'
            request=request_for(data);study,predictions=run_study(data,request)
            report['phase']='selected_model_refit'
            final={cat:final_forecast(item['selected_model'],cat,data,next_features(panel)) for cat,item in study['selection'].items()}
            holdout_ok=all(f['status']=='evaluated' and f['selected_loss']<=f['baseline_loss']+PROTOCOL['maximum_holdout_relative_deterioration']*max(abs(f['baseline_loss']),1e-12) for f in study['heldout_findings'])
            verified=study['status']=='completed' and holdout_ok
            report.update(status='completed' if verified else 'review_required',selection=study['selection'],
                heldout_findings=study['heldout_findings'],final_forecasts=final,folds=study['folds'],scores=study['scores'],
                reference_checks=study['references']+study['selected_reference_checks'],failures=study['failures'],
                gate={'numerical_references':study['status']=='completed','holdout_deterioration_within_limit':holdout_ok},
                forecast_horizon='Next observed Treasury publication after forecast_origin; outcome not yet available',
                limitations=['Repeated rolling holdouts are retrospective, not untouched prospective validation.',
                    'Treasury par yields are not short-rate observations or option-volatility quotes.',
                    'Credit, Q rate/option calibration, PCA/regimes/anomaly detectors are not automatically retrained here.',
                    'Versioned fitted-parameter JSON and reports are research artifacts; no executable pickle or trading model endpoint.',
                    'Ingestion and retraining may be delayed by GitHub scheduling.'],
                versions={n:version(n) for n in ['numpy','scipy','pandas','scikit-learn','statsmodels','arch','lightgbm','xgboost']})
            predictions.to_csv(output/'evaluation_predictions.csv',index=False,lineterminator='\n')
            (output/'request.json').write_bytes(encode(request))
            (output/'forecast.json').write_bytes(encode(final))
    except Exception as exc:
        report.update(status='failed',error_type=type(exc).__name__)
    (output/'report.json').write_bytes(encode(report))
    if 'run_id' in report and report['status'] not in ('skipped_unchanged','failed'):
        from fi_platform.pipeline import immutable_write
        # Identity-addressed outputs are published once; failure/retry receipts remain separate.
        folder=research/'runs'/report['run_id']
        if folder.exists():
            # A previous review-required result on these exact inputs is deterministic; reuse it.
            if read(folder/'report.json')['status']!=report['status']:raise ValueError('Run identity collision')
        else:
            for p in output.iterdir():
                if p.is_file():immutable_write(folder/p.name,p.read_bytes())
            manifest={p.name:sha(p.read_bytes()) for p in folder.iterdir() if p.is_file()}
            immutable_write(folder/'manifest.json',encode(manifest))
        report_pointer={'run_id':report['run_id'],'as_of':report['as_of'],'status':report['status'],
                        'manifest_sha256':sha((folder/'manifest.json').read_bytes()),'code_revision':code_revision,'workflow_run_url':run_url}
        if report['status']=='completed':atomic(research/'latest_success.json',report_pointer)
    else:report_pointer={k:v for k,v in report.items() if k not in ('folds','scores','final_forecasts','reference_checks')}
    atomic(research/'latest_run.json',report_pointer)
    last=read(research/'latest_success.json') if (research/'latest_success.json').exists() else None
    link=('runs/'+last['run_id']+'/report.json') if last else None
    text='# Automatic Treasury research\n\nLatest attempt: **'+report['status']+'**.\n\n'
    if last:
        text+='Last successful data date: **'+last['as_of']+'**. [Report]('+link+').\n\n'
    else:text+='No successful research version yet.\n\n'
    text+='[Latest attempt](latest_run.json). Completed reports contain selected mean/direction/variance forecasts, validation/holdout checks and source hashes.\n\nResearch only. Failed checks retain the previous successful version. No credit or Q-model calibration is performed. Same inputs/code/protocol skip training.\n'
    (research/'README.md').write_text(text,encoding='utf-8')
    return report
