"""Separate development records, technical challenge and monitoring replay."""
import hashlib,json
from datetime import datetime,timezone
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from fi_platform.ml.service import load_data
from fi_platform.ml.models import fit_model,predict
from fi_platform.timeseries.models import variance_baseline
from fi_platform.timeseries.diagnostics import dependence,hac_mean_test
from fi_platform.timeseries.service import write_csv
from fi_platform.pricing.service import fields
from .reference import (qr_fit,newton_logit,reference_predict,tree_predict,xgboost_predict,feature_reference,
                        chronology,metric,loss_values)
from .monitoring import validate_thresholds,surveillance,month_ends,residual
from .governance import validate_cards,finding,decision,render_report


def coefficients_at_anchor(model,center,scale):
    scaler,fit=[step[1] for step in model.steps]
    beta=np.asarray(fit.coef_).reshape(-1)/scaler.scale_
    intercept=float(np.asarray(fit.intercept_).reshape(-1)[0])-float(beta@scaler.mean_)
    return np.r_[intercept+beta@center,beta*scale]


def replay(data,train,reference,test,cards,frozen,thresholds):
    """Fixed surveillance vintage: parameters end 2022, reference outcomes 2023."""
    rows=[];drift_rows=[];center=train.features.mean(axis=0);scale=train.features.std(axis=0)
    anchor=train.features[np.linspace(0,len(train.dates)-1,128,dtype=int)]
    for card in cards:
        mid,kind,name=card['model_id'],card['category'],card['estimator'];model=frozen[mid]
        reference_predictions=predict(model,kind,reference.features)
        for end in month_ends(test.dates):
            start=max(0,end+1-thresholds['window_observations'])
            current=test.subset((np.arange(len(test.dates))>=start)&(np.arange(len(test.dates))<=end))
            result=surveillance(reference,current,kind,reference_predictions,predict(model,kind,current.features),data.feature_names,thresholds)
            asof=test.dates[end];idx=np.flatnonzero(np.array(data.dates,dtype=object)<=asof)[-252:]
            if data.dates[idx[-1]]>asof:raise ValueError('Shadow refit uses future outcomes')
            detail={'model_id':mid,'category':kind,'as_of':str(asof),'window_start':str(current.dates[0]),
                    'frozen_parameter_end':str(train.dates[-1]),'reference_end':str(reference.dates[-1]),
                    'shadow_training_start':str(data.dates[idx[0]]),'shadow_training_end':str(data.dates[idx[-1]]),
                    **{k:v for k,v in result.items() if k not in ('data_drift','conditional_moment_effects')}}
            for d in result['data_drift']:drift_rows.append({'model_id':mid,'as_of':str(asof),**d})
            try:
                shadow=fit_model(name,kind,data.features[idx],data.changes[idx],feature_contract=data.feature_contract)
                if name=='linear':
                    a=coefficients_at_anchor(model,center,scale);b=coefficients_at_anchor(shadow,center,scale)
                    shift=float(np.linalg.norm(b-a)/max(np.linalg.norm(a),1e-8))
                    limit=thresholds['parameter_relative_shift'];label='coefficient relative L2 shift in fixed training units'
                    detail['shadow_coefficients_at_anchor']=b.tolist()
                else:
                    shift=float(np.sqrt(np.mean((predict(shadow,kind,anchor)-predict(model,kind,anchor))**2))/max(np.std(train.changes),1e-8))
                    limit=thresholds['tree_prediction_shift'];label='shadow tree prediction RMS shift / training target SD, behavioral proxy'
                detail.update(parameter_status='evaluated',parameter_shift=shift,parameter_threshold=limit,
                              parameter_alert=bool(shift>limit),parameter_measure=label)
            except (ValueError,np.linalg.LinAlgError) as exc:
                detail.update(parameter_status='refit_failed',parameter_alert=True,parameter_error=str(exc))
            detail['data_drift_alert']=any(d['alert'] for d in result['data_drift'])
            detail['any_alert']=any(detail.get(k,False) for k in ('data_drift_alert','performance_alert','concept_drift_proxy_alert','parameter_alert'))
            rows.append(detail)
    return rows,drift_rows


@threadpool_limits.wrap(limits=1)
def validation_request(request,base=Path('.')):
    required=('development_request','evidence_report','evidence_sha256','cards','thresholds')
    fields(request,required,required);validate_cards(request['cards']);validate_thresholds(request['thresholds'])
    cards=request['cards'];thresholds=request['thresholds'];source=base/request['evidence_report']
    raw=source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=request['evidence_sha256']:raise ValueError('Development evidence checksum mismatch')
    evidence=json.loads(raw);dev_path=base/request['development_request'];dev=json.loads(dev_path.read_bytes())
    if evidence['module']!='M7' or evidence['input']!=dev:raise ValueError('Development evidence/configuration mismatch')
    panel,data,masks=load_data(dev,dev_path.resolve().parent)
    train,valid,test=[data.subset(masks[k]) for k in ('train','validation','test')]
    refit=data.subset(masks['train']|masks['validation'])
    checks=[];findings=[];fits={};frozen={};predictions=[];sensitivity=[];outcomes=[];quarterly=[];diagnostics={};overfit=[];explanations={};roundoff=[]
    def check(name,error,tolerance,model='framework'):
        error=float(error)
        if not np.isfinite(error):raise ValueError('Nonfinite validation comparison')
        checks.append({'model_id':model,'check':name,'error':error,'tolerance':tolerance,'status':'pass' if error<=tolerance else 'fail'})
    reference_features,reference_targets=feature_reference(panel,data.source_indices,dev.get('feature_contract','raw-v1'))
    check('separate_feature_builder',np.max(np.abs(reference_features-data.features)),1e-8)
    check('separate_target_builder',np.max(np.abs(reference_targets-data.changes)),1e-8)
    temporal=chronology(evidence['validation']['predictions']+evidence['test']['predictions'])
    check('forecast_chronology',temporal['future_information_breaches'],0)
    baseline={'mean':np.zeros(len(test.dates)),'direction':np.full(len(test.dates),np.mean(refit.changes>0)),
              'variance':variance_baseline(refit.changes,test.changes,'rolling',60)}
    for card in cards:
        mid,kind,name=card['model_id'],card['category'],card['estimator']
        if kind not in ('mean','direction','variance') or not (name=='linear' or (name in ('lightgbm_l7','xgboost_d2','xgboost_d3') and kind=='mean')):
            raise ValueError('No independent reference adapter for requested card')
        if card['role']=='selected' and evidence['selection'][kind]['model']!=name:raise ValueError('Card changes frozen development selection')
        if card['role'] not in ('selected','challenger'):raise ValueError('Unknown card role')
        model=fit_model(name,kind,refit.features,refit.changes,feature_contract=data.feature_contract)
        frozen[mid]=fit_model(name,kind,train.features,train.changes,feature_contract=data.feature_contract)
        p=predict(model,kind,test.features)
        saved=[r for r in evidence['test']['predictions'] if r['category']==kind and r['model']==name]
        if [r['target_date'] for r in saved]!=list(map(str,test.dates)):raise ValueError('Saved prediction dates mismatch')
        check('development_reproduction',np.max(np.abs(p-[r['forecast'] for r in saved])),1e-5,mid)
        if name=='linear':
            y=(refit.changes>0).astype(float) if kind=='direction' else refit.changes**2 if kind=='variance' else refit.changes
            reference=newton_logit(reference_features[masks['train']|masks['validation']],y) if kind=='direction' else qr_fit(reference_features[masks['train']|masks['validation']],y)
            independent=reference_predict(reference,reference_features[masks['test']],kind)
            fits[mid]={'reference_kind':'Newton logistic' if kind=='direction' else 'QR least squares',
                       **{k:v.tolist() if isinstance(v,np.ndarray) else v for k,v in reference.items()}}
            explanations[mid]={'type':'coefficients per pre-test feature standard deviation',
                               'features':['intercept']+list(data.feature_names),'coefficients':reference['beta'].tolist(),
                               'interpretation':'Log-odds for direction; bp for mean; bp^2 before flooring for variance. Associations, not causal effects.'}
        else:
            is_xgb=name.startswith('xgboost')
            dump=json.loads(model.get_booster().save_raw(raw_format='json')) if is_xgb else model.booster_.dump_model()
            dump['fi_feature_contract']=data.feature_contract
            traverse=xgboost_predict if is_xgb else tree_predict
            independent=traverse(dump,test.features);fits[mid]={'tree_dump':dump,'reference_kind':'separate JSON numeric-tree traversal with versioned feature precision'}
            rebuilt=traverse(dump,reference_features[masks['test']]);difference=np.abs(rebuilt-independent)
            roundoff.append({'model_id':mid,'max_feature_difference':float(np.max(np.abs(reference_features[masks['test']]-test.features))),
                             'max_prediction_difference_bp':float(difference.max()),'affected_predictions':int(np.sum(difference>1e-8)),
                             'interpretation':'Equivalent feature arithmetic can fall on opposite sides of discrete split thresholds. Same-input traversal verification is separate from feature arithmetic robustness.'})
            if difference.max()>1e-5:findings.append(finding(mid,'floating_point_boundary','medium','Equivalent feature arithmetic changes predictions near numerical tree split boundaries.','report.json: roundoff_sensitivity','Version and preserve feature arithmetic; review boundary robustness before live use. No tolerance widening or automatic rounding is applied.'))
            importance=model.feature_importances_ if is_xgb else model.booster_.feature_importance(importance_type='gain')
            explanations[mid]={'type':'split gain','features':list(data.feature_names),'gain':importance.tolist(),
                               'interpretation':'Tree split importance is model-specific and biased by correlated predictors; not causal.'}
        check('independent_prediction',np.max(np.abs(p-independent)),1e-5,mid)
        score_name={'mean':'rmse_bp','direction':'log_loss','variance':'qlike'}[kind]
        saved_score=next(s for s in evidence['test']['scores'] if s['model']==name and s['category']==kind)
        score=metric(kind,test.changes,p);check('independent_loss',abs(score-saved_score[score_name]),1e-8,mid)
        base_score=metric(kind,test.changes,baseline[kind]);difference=loss_values(kind,test.changes,baseline[kind])-loss_values(kind,test.changes,p)
        loss_test=hac_mean_test(difference) if np.std(difference)>1e-12 else {'mean':float(difference[0]),'p_value':None}
        outcomes.append({'model_id':mid,'category':kind,'metric':score_name,'test_score':score,'baseline_score':base_score,
                         'worse_than_baseline':bool(score>base_score),'loss_difference_hac':loss_test})
        if score>base_score:findings.append(finding(mid,'out_of_sample','high','Final evaluation underperforms its declared baseline.','outcomes.csv', 'Retain research-only use; require prospective evidence before deployment.'))
        training_score=metric(kind,refit.changes,predict(model,kind,refit.features))
        validation_score=next(s for s in evidence['validation']['scores'] if s['model']==name and s['category']==kind)
        gap=score/max(abs(training_score),1e-12)-1
        overfit.append({'model_id':mid,'pretest_in_sample_metric':training_score,'test_metric':score,'test_relative_gap':gap,
                        'original_train_metric':validation_score['in_sample_'+score_name],'validation_metric':validation_score[score_name],
                        'gap_alert':bool(gap>thresholds['overfit_relative_gap']),
                        'interpretation':'Generalization gap can reflect regime changes as well as overfit; QLIKE ratios are unit-dependent diagnostics.'})
        if gap>thresholds['overfit_relative_gap']:findings.append(finding(mid,'overfit_gap','medium','In-sample to final-evaluation gap exceeds research threshold.','overfitting.csv','Investigate complexity and regime effects without tuning on this final period.'))
        err=residual(kind,test.changes,p);dep=dependence(err)
        diagnostics[mid]={'residual_mean':float(err.mean()),'residual_std':float(err.std(ddof=1)),
                          'acf':dep['acf'],'pacf':dep['pacf'],'ljung_box':dep['ljung_box'],
                          'interpretation':'Forecast errors (Bernoulli residuals for direction; relative squared-change errors for variance); exploratory dependence tests, no normality assumption for binary errors.'}
        for j,feature in enumerate(data.feature_names):
            for sign in (-1,1):
                changed=test.features.copy();bump=sign*.1*refit.features[:,j].std();changed[:,j]+=bump
                delta=predict(model,kind,changed)-p
                sensitivity.append({'model_id':mid,'feature':feature,'bump':float(bump),'training_sd_fraction':sign*.1,
                                    'mean_absolute_prediction_change':float(np.mean(np.abs(delta))),
                                    'p95_absolute_change':float(np.quantile(np.abs(delta),.95)),
                                    'max_absolute_change':float(np.max(np.abs(delta)))})
        for day,origin,yhat,yobs in zip(test.dates,test.origin_dates,p,test.changes):
            predictions.append({'model_id':mid,'target_date':str(day),'forecast_origin':str(origin),
                                'parameter_training_end':str(refit.dates[-1]),'category':kind,'prediction':float(yhat),'actual_change_bp':float(yobs)})
        for year,quarter in sorted({(d.year,(d.month-1)//3+1) for d in test.dates}):
            mask=np.array([(d.year,(d.month-1)//3+1)==(year,quarter) for d in test.dates])
            quarterly.append({'model_id':mid,'quarter':f'{year}-Q{quarter}','observations':int(mask.sum()),
                              'model_metric':metric(kind,test.changes[mask],p[mask]),'baseline_metric':metric(kind,test.changes[mask],baseline[kind][mask])})
    monitoring,drifts=replay(data,train,valid,test,cards,frozen,thresholds)
    for card in cards:
        rows=[r for r in monitoring if r['model_id']==card['model_id']]
        if any(r['any_alert'] for r in rows):findings.append(finding(card['model_id'],'monitoring','medium','Historical surveillance triggers one or more configured review signals.','monitoring.csv; drift.csv','Review flagged windows; do not confuse covariate drift with proven concept drift or automatically replace the model.'))
    for category,description in [('independence','Technical code separation does not establish organizational independence.'),
                                 ('data_vintage','Archived data is not point-in-time revision history.'),
                                 ('holdout_reuse','M6/M7 already examined the final evaluation period.')]:
        findings.append(finding('framework',category,'high',description,'registry; evidence hashes; M7 protocol','Retain research restriction; an actual deployment requires a separate independent review and prospective evidence.'))
    for c in checks:
        if c['status']=='fail':findings.append(finding(c['model_id'],'numerical','critical','Numerical comparison failed: '+c['check'],'checks.csv','Block use and investigate numerical discrepancy.'))
    disposition=decision(checks,findings)
    report={'module':'M8','status':'completed' if disposition['technical_checks']=='passed' else 'review_required',
            'created_at_utc':datetime.now(timezone.utc).isoformat(),'registry':cards,'thresholds':thresholds,
            'development_evidence_sha256':request['evidence_sha256'],'development_request':dev,
            'development_request_sha256':hashlib.sha256(dev_path.read_bytes()).hexdigest(),
            'validation_protocol':'Separate QR/Newton equations, independent raw-history feature reconstruction and exported-tree traversal challenge development predictions. Shared libraries/data and same project ownership remain; this is technical validation, not an external independent signoff.',
            'chronology':temporal,'checks':checks,'fitted_reference_state':fits,'outcomes':outcomes,
            'overfitting':overfit,'residual_diagnostics':diagnostics,'sensitivity':sensitivity,'roundoff_sensitivity':roundoff,'quarterly_backtest':quarterly,
            'monitoring':monitoring,'drift':drifts,'findings':findings,'decision':disposition,'explainability':explanations,
            'monitoring_protocol':'Frozen surveillance fits end 2022, validation reference 2023, trailing up-to-63 test outcomes reviewed at month ends. Minimum 40 observations. Shadow refits use only 252 outcomes available as of review date and never replace forecasts. Thresholds are retrospective research policy, not historically approved limits.',
            'limitations':['Same project/developer provides development and technical challenge; organizational independence is not established.',
                          'Validation of four registered M7 forecasts is demonstrated; earlier curve/pricing/risk numerical evidence is retained but is not rebranded as a fresh independent full-platform review.',
                          'Final period was previously examined; archived source vintages retain revision bias.',
                          'PSI and effect-size thresholds are configurable research heuristics. KS and residual p-values are exploratory under dependence and repeated monitoring.',
                          'Conditional residual-moment shifts are concept-drift proxies; input shifts and misspecification confound attribution.',
                          'Sensitivity perturbs correlated features marginally and may create off-support combinations; coefficients/gain are not causal explanations.',
                          'Monthly windows overlap and shadow refits are retrospective diagnostics. Historical replay does not send live notifications or change the daily ingestion schedule.',
                          'Material findings remain recorded restrictions; software completion does not grant live approval.']}
    tables={'checks':checks,'predictions':predictions,'sensitivity':sensitivity,'quarterly_backtest':quarterly,
            'outcomes':[{k:v for k,v in r.items() if not isinstance(v,dict)} for r in outcomes],
            'overfitting':overfit,'findings':findings,
            'monitoring':[{k:v for k,v in r.items() if not isinstance(v,(list,dict))} for r in monitoring],
            'drift':[{k:v for k,v in r.items() if not isinstance(v,(list,dict))} for r in drifts]}
    return report,tables


def run_request(path,output):
    if output.exists():raise ValueError('Choose a new output directory')
    raw=path.read_bytes();report,tables=validation_request(json.loads(raw),path.resolve().parent)
    report['request_sha256']=hashlib.sha256(raw).hexdigest();body=json.dumps(report,indent=2,allow_nan=False)
    output.mkdir(parents=True,exist_ok=False);(output/'report.json').write_text(body,encoding='utf-8')
    (output/'validation_report.md').write_text(render_report(report),encoding='utf-8')
    for name,rows in tables.items():write_csv(output/(name+'.csv'),rows)
    return report
