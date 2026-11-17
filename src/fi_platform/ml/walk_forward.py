"""Retrospective, prequential M6/M7 comparison with frozen promotion policy."""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
from importlib.metadata import version
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from threadpoolctl import threadpool_limits
from fi_platform.timeseries.walk_forward import build_folds
from fi_platform.timeseries.study import evaluate_segment
from fi_platform.timeseries.models import ARIMA_SPECS, fit_arima, fit_garch
from fi_platform.credit.scorecard import calibrate
from fi_platform.validation.reference import loss_values, qr_fit, newton_logit, reference_predict
from fi_platform.validation.walk_forward import ml_reference, arima_reference, reference_check
from .models import SPECS, SEED, fit_model, predict, scores
from .promotion import promote
from .service import load_data


def take(data, indices):
    mask=np.zeros(len(data.dates),dtype=bool);mask[list(indices)]=True
    return data.subset(mask)


def calibrated(raw, calibration):
    return expit(calibration['intercept']+calibration['slope']*logit(np.clip(raw,1e-8,1-1e-8)))


def score_fold(training, calibration_data, evaluation, fold, model_names=None):
    """All transforms fit on training; sigmoid only on preceding calibration block."""
    from fi_platform.timeseries.data import ForecastData
    combined=ForecastData(dates=calibration_data.dates+evaluation.dates,
        origin_dates=calibration_data.origin_dates+evaluation.origin_dates,
        features=np.vstack([calibration_data.features,evaluation.features]),
        changes=np.r_[calibration_data.changes,evaluation.changes],levels=np.r_[calibration_data.levels,evaluation.levels],
        source_indices=np.r_[calibration_data.source_indices,evaluation.source_indices],
        feature_names=training.feature_names,feature_contract=training.feature_contract)
    if training.feature_contract!='bp-8dp-v2':raise ValueError('Phase 5 requires bp-8dp-v2')
    if np.any(np.diff(np.r_[training.source_indices,combined.source_indices])!=1):
        raise ValueError('One-step study requires contiguous observed history')
    ncal=len(calibration_data.dates);rows=[];records=[];references=[];diagnostics=[];calibrations=[];failures=[]
    stat=evaluate_segment(training,combined,fold.stage)
    failures.extend({'fold':fold.name,'stage':fold.stage,'family':'statistics',**r} for r in stat['failures'])
    def record(category,name,values,reference=None,cal=None):
        values=np.asarray(values);p=values[ncal:];actual=evaluation.changes
        if cal is not None:calibrations.append({'category':category,'model':name,**cal})
        loss=loss_values(category,actual,p)
        records.append({'fold':fold.name,'stage':fold.stage,'category':category,'model':name,
            **scores(category,actual,p),'loss':float(np.mean(loss))})
        if reference is not None:
            references.append({'fold':fold.name,'category':category,'model':name,
                               **reference_check(p,np.asarray(reference)[ncal:])})
        error=(actual-p if category=='mean' else (actual>0).astype(float)-p if category=='direction' else actual**2-p)
        threshold=float(np.median(training.features[:,-1]));high=evaluation.features[:,-1]>threshold
        diagnostics.append({'category':category,'model':name,'residual_mean':float(error.mean()),
            'residual_lag1_correlation':float(np.corrcoef(error[:-1],error[1:])[0,1]) if np.std(error[:-1])*np.std(error[1:])>0 else None,
            'regime_threshold_train_median_past20_std_bp':threshold,
            'regimes':[{'regime':label,'observations':int(mask.sum()),'loss':float(loss[mask].mean()) if mask.any() else None}
                for label,mask in [('high_past_volatility',high),('low_past_volatility',~high)]]})
        for i,day in enumerate(evaluation.dates):
            rows.append({'fold':fold.name,'stage':fold.stage,'category':category,'model':name,
                'target_date':str(day),'forecast_origin':str(evaluation.origin_dates[i]),
                'parameter_training_end':str(training.dates[-1]),'calibration_end':str(calibration_data.dates[-1]),
                'actual_change_bp':float(actual[i]),'forecast':float(p[i])})
    for item in stat['scores']:
        name=item['model'];category=item['category']
        values=np.array([r['forecast'] for r in stat['predictions'] if r['model']==name and r['category']==category])
        record(category,name,values)
        if category=='direction' and name!='training_up_rate':
            try:
                cal=calibrate(logit(np.clip(values[:ncal],1e-8,1-1e-8)),(calibration_data.changes>0).astype(int))
                record(category,name+'_sigmoid',calibrated(values,cal),cal=cal)
            except (ValueError,np.linalg.LinAlgError) as exc:
                failures.append({'fold':fold.name,'stage':fold.stage,'category':category,'model':name+'_sigmoid','reason':str(exc)})
    stability=[];explanation=None
    for category in ('mean','direction','variance'):
        for name in (SPECS if model_names is None else model_names):
            try:
                model=fit_model(name,category,training.features,training.changes,feature_contract='bp-8dp-v2')
                values=predict(model,category,combined.features);ref=ml_reference(model,category,combined.features)
                record(category,name,values,ref)
                if category=='direction':
                    try:
                        cal=calibrate(logit(np.clip(values[:ncal],1e-8,1-1e-8)),(calibration_data.changes>0).astype(int))
                        record(category,name+'_sigmoid',calibrated(values,cal),calibrated(ref,cal),cal)
                    except (ValueError,np.linalg.LinAlgError) as exc:
                        failures.append({'fold':fold.name,'stage':fold.stage,'category':category,'model':name+'_sigmoid','reason':str(exc)})
                importance=model.steps[-1][1].coef_.reshape(-1) if hasattr(model,'steps') else model.feature_importances_
                stability.append({'category':category,'model':name,'feature_names':list(training.feature_names),
                    'coefficients_or_impurity_importance':importance.tolist(),
                    'interpretation':'Standardized signed coefficients for linear model; impurity importance otherwise; not causal'})
                if name=='forest_d4':
                    alternate=fit_model(name,category,training.features,training.changes,seed=SEED+1,feature_contract='bp-8dp-v2')
                    alt=predict(alternate,category,evaluation.features)
                    stability[-1].update(seed_primary=SEED,seed_alternate=SEED+1,
                        alternate_loss=float(loss_values(category,evaluation.changes,alt).mean()),
                        seed_prediction_mean_absolute_difference=float(np.abs(alt-values[ncal:]).mean()))
                if name=='xgboost_d2' and category=='mean':
                    # Fixed explanatory challenger; never chosen using test ranks.
                    from .study import explain
                    explanation=explain(model,training,take(evaluation,tuple(range(min(128,len(evaluation.dates))))),training.feature_names)
                    explanation['model']=name
            except (ValueError,np.linalg.LinAlgError,RuntimeError) as exc:
                failures.append({'fold':fold.name,'stage':fold.stage,'category':category,'model':name,'reason':str(exc)})
    meta={'name':fold.name,'stage':fold.stage,'refit_date':fold.refit_date,
        'train_start':str(training.dates[0]),'train_end':str(training.dates[-1]),'train_observations':len(training.dates),
        'calibration_start':str(calibration_data.dates[0]),'calibration_end':str(calibration_data.dates[-1]),'calibration_observations':ncal,
        'evaluation_start':str(evaluation.dates[0]),'evaluation_end':str(evaluation.dates[-1]),'evaluation_observations':len(evaluation.dates),
        'purged_before_calibration':fold.purged_before_calibration,'purged_before_evaluation':fold.purged_before_evaluation,
        'statistical_fits':stat['fits'],'probability_calibrations':calibrations,'diagnostics':diagnostics,'stability':stability,
        'feature_shift_standardized_mean':((evaluation.features.mean(axis=0)-training.features.mean(axis=0))/training.features.std(axis=0)).tolist(),
        'explainability':explanation}
    return {'fold':meta,'scores':records,'predictions':rows,'references':references,'failures':failures}


def statistical_reference(name,category,training,future):
    y=training.changes;ev=future.changes
    if name=='zero_change':return np.zeros(len(ev))
    if name=='training_mean':return np.repeat(y.mean(),len(ev))
    if name=='last_change':return future.features[:,0]
    if name=='training_up_rate':return np.repeat(np.mean(y>0),len(ev))
    if name in ('linear_regression','logistic_regression'):
        fit=qr_fit(training.features,y) if category=='mean' else newton_logit(training.features,(y>0).astype(int))
        return reference_predict(fit,future.features,category)
    if name in ARIMA_SPECS:
        order=ARIMA_SPECS[name];tr=training.levels if order[1] else y;out=future.levels if order[1] else ev
        model,_=fit_arima(tr,order)
        return arima_reference(model,tr,out)
    if name.startswith('GARCH'):
        model,_=fit_garch(y,'t' if name.endswith('_t') else 'normal');p=model.params
        v=float(model.conditional_volatility[-1]**2);last=float(y[-1]);result=[]
        for actual in ev:
            v=float(p['omega']+p['alpha[1]']*last*last+p['beta[1]']*v);result.append(v);last=float(actual)
        return np.asarray(result)
    if name in ('constant_variance','rolling20','rolling60','EWMA094'):
        history=np.r_[y,ev];result=[];v=float(np.mean(y[:20]**2))
        for a in y:v=.94*v+.06*a*a
        for i,a in enumerate(ev):
            out=np.mean(y*y) if name=='constant_variance' else v if name=='EWMA094' else np.mean(history[len(y)+i-int(name[7:]):len(y)+i]**2)
            result.append(max(float(out),1e-12));v=.94*v+.06*a*a
        return np.asarray(result)
    raise ValueError('Missing statistical reference adapter: '+name)


@threadpool_limits.wrap(limits=1)
def run_study(data,request,model_names=None):
    if request['horizon_observations']!=1:raise ValueError('Joint statistical/ML study supports one-step horizon only')
    folds=build_folds(data.origin_dates,data.dates,request['blocks'],**request['windows'])
    report={'folds':[],'scores':[],'references':[],'failures':[]};predictions=[];selection=None
    for fold in folds:
        if fold.stage=='test' and selection is None:
            selection=promote(report['scores'],[f.name for f in folds if f.stage=='validation'],request['promotion'])
        train,cal,ev=(take(data,ix) for ix in (fold.train,fold.calibration,fold.evaluation))
        result=score_fold(train,cal,ev,fold,model_names)
        report['folds'].append(result['fold'])
        for key in ('scores','references','failures'):report[key].extend(result[key])
        predictions.extend(result['predictions'])
    if selection is None:raise ValueError('A declared retrospective test block is required')
    report['selection']=selection;selected_refs=[];findings=[];cards=[]
    for category,item in selection.items():
        name=item['selected_model']
        for fold in folds:
            existing=next((r for r in report['references'] if (r['fold'],r['category'],r['model'])==(fold.name,category,name)),None)
            chosen=[r for r in predictions if (r['fold'],r['category'],r['model'])==(fold.name,category,name)]
            if not chosen:
                selected_refs.append({'fold':fold.name,'category':category,'model':name,'passed':False,'reason':'Selected model failed; no fallback'})
                continue
            if existing is None:
                try:
                    train=take(data,fold.train);future=take(data,fold.calibration+fold.evaluation)
                    base_name=name.removesuffix('_sigmoid');ref=statistical_reference(base_name,category,train,future)
                    if name.endswith('_sigmoid'):
                        cal=next(r for f in report['folds'] if f['name']==fold.name for r in f['probability_calibrations'] if r['model']==name)
                        ref=calibrated(ref,cal)
                    existing={'fold':fold.name,'category':category,'model':name,**reference_check([r['forecast'] for r in chosen],ref[len(fold.calibration):])}
                except (ValueError,np.linalg.LinAlgError) as exc:
                    existing={'fold':fold.name,'category':category,'model':name,'passed':False,'reason':str(exc)}
            selected_refs.append(existing)
        cards.append({'model_id':category+':'+name,'version':'phase5-v1','selected_model':name,'category':category,
            'objective':'Next observed 10Y '+category,'parameters':'Refit on each declared training block only',
            'conceptual_framework':'Prequential statistical and supervised-learning comparison with baseline promotion gates',
            'mathematical_assumptions':'One observed-day horizon; stable fitted parameters within each block; conditional second moment uses noisy squared yield changes',
            'data_selection':'Hash-verified public Treasury observations, observed calendar; chronological mature train/calibration/evaluation blocks',
            'feature_engineering':'Six causal features through forecast origin, canonical bp rounding to eight decimal places',
            'parameter_estimation':'Training-only fit; rolling states update using already observed values; fixed candidate hyperparameters',
            'implementation':'fi_platform.ml.walk_forward; shared timeseries.walk_forward folds and separate validation.walk_forward scoring adapters',
            'outputs':'Per-fold loss, residual/regime diagnostics, calibration, predictions, frozen selection and explicit failed-fit evidence',
            'feature_contract':'bp-8dp-v2','calibration':'Preceding disjoint calibration block for sigmoid variants only',
            'selection':item,'validation_coverage':'Every declared validation and test fold has an explicit reference result',
            'intended_use':'Retrospective research comparison','prohibited_use':'Live trading or lending approval',
            'limitations':'Previously inspected history; noisy squared-change variance proxy; shared data and fitted parameters in scoring references',
            'development_role':'Project implementation','validation_role':'Separate numerical adapter in same project; not organizationally independent'})
        for fold in (f for f in folds if f.stage=='test'):
            selected=next((r for r in report['scores'] if (r['fold'],r['category'],r['model'])==(fold.name,category,name)),None)
            baseline=next(r for r in report['scores'] if (r['fold'],r['category'],r['model'])==(fold.name,category,item['baseline']))
            findings.append({'fold':fold.name,'category':category,'selected_model':name,'status':'evaluated' if selected else 'failed_no_fallback',
                'selected_loss':selected['loss'] if selected else None,'baseline_loss':baseline['loss'],
                'beats_baseline':selected['loss']<baseline['loss'] if selected else False})
    from fi_platform.validation.governance import validate_cards
    validate_cards(cards)
    report.update(selected_reference_checks=selected_refs,model_cards=cards,heldout_findings=findings,
        status='completed' if all(r['passed'] for r in selected_refs+report['references']) else 'failed_verification',
        protocol={'feature_contract':'bp-8dp-v2','seed':SEED,'horizon_observations':1,
            'selection_frozen_through':max(f['evaluation_end'] for f in report['folds'] if f['stage']=='validation'),
            'test_previously_inspected':True,'test_policy':'Model identity and hyperparameters frozen before test. Parameters/calibrators refit on mature prior history at each block; earlier test observations can enter later training. No test-driven model selection.',
            'losses':{'mean':'mean squared bp error (RMSE/MAE also reported)','direction':'binary log loss (Brier also reported)','variance':'QLIKE against squared bp changes'},
            'production_ready':False,'organizationally_independent_validation':False})
    return report,pd.DataFrame(predictions)


def run_request(path: Path, output: Path):
    if output.exists():raise ValueError('Choose a fresh Phase 5 evidence directory')
    raw=path.read_bytes();request=json.loads(raw);base=path.resolve().parent
    panel,data,_=load_data(request['data'],base)
    report,predictions=run_study(data,request)
    from fi_platform.credit.data import load_data as load_credit
    from fi_platform.credit.temporal import temporal_study
    credit_path=base/request['credit_request'];credit_raw=credit_path.read_bytes();credit_request=json.loads(credit_raw)
    credit=temporal_study(load_credit(credit_request['data'],credit_path.parent),credit_request)
    report['credit']=credit['report'];report['input']=request
    report['provenance']={'request_sha256':hashlib.sha256(raw).hexdigest(),'credit_request_sha256':hashlib.sha256(credit_raw).hexdigest(),
        'history':panel.provenance,'credit_dataset_sha256':credit_request['data']['sha256'],
        'created_at_utc':datetime.now(timezone.utc).isoformat(),
        'versions':{name:version(name) for name in ('numpy','scipy','pandas','statsmodels','arch','scikit-learn','xgboost','lightgbm')}}
    if credit['report']['status']!='completed':report['status']='failed_verification'
    output.mkdir(parents=True)
    (output/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False,default=str),encoding='utf-8')
    predictions.to_csv(output/'predictions.csv',index=False,lineterminator='\n')
    credit['predictions'].to_csv(output/'credit_predictions.csv',index=False,lineterminator='\n')
    pd.DataFrame(report['scores']).to_csv(output/'fold_scores.csv',index=False,lineterminator='\n')
    manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.iterdir())}
    (output/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    return report
