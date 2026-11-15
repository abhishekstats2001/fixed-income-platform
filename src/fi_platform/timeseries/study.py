"""Predeclared model comparison, validation-only selection and held-out scoring."""
import numpy as np
from scipy.stats import norm
from .regression import fit_regression
from .models import ARIMA_SPECS,fit_arima,predict_arima,fit_garch,predict_garch,variance_baseline
from .evaluation import mean_scores,classification_scores,variance_scores
from .diagnostics import dependence,hac_mean_test


def evaluate_segment(training,evaluation,stage):
    if training.dates[-1]>=evaluation.dates[0] or training.source_indices[-1]+1!=evaluation.source_indices[0]:
        raise ValueError('Evaluation must immediately follow training on observation calendar')
    if any(origin>=target for origin,target in zip(evaluation.origin_dates,evaluation.dates)):
        raise ValueError('Features must precede target dates')
    y=training.changes;future=evaluation.changes;means={};directions={};variances={};fits={};failures=[]
    for name,prediction in {'zero_change':np.zeros(len(future)),'training_mean':np.full(len(future),np.mean(y)),
        'last_change':evaluation.features[:,0]}.items():
        residual=y if name=='zero_change' else y-y.mean() if name=='training_mean' else y-training.features[:,0]
        means[name]=(prediction,np.full(len(future),max(float(np.mean(residual**2)),1e-12)))
    prior=float(np.mean(y>0));directions['training_up_rate']=np.full(len(future),prior)
    fits['baselines']={'training_up_rate':prior,'training_mean_bp':float(y.mean()),'floor_bp2':1e-12}
    for kind,label in [('linear','linear_regression'),('logistic','logistic_regression')]:
        try:
            model=fit_regression(training.features,y if kind=='linear' else (y>0).astype(int),training.feature_names,kind)
            fits[label]=model.metadata
            if kind=='linear':
                means[label]=(model.predict(evaluation.features),model.prediction_variance(evaluation.features))
                fits[label]['training_residual_diagnostics']=dependence(np.asarray(model.result.resid))
            else:directions[label]=model.predict(evaluation.features)
        except (ValueError,np.linalg.LinAlgError) as exc:failures.append({'model':label,'reason':str(exc)})
    for name,order in ARIMA_SPECS.items():
        try:
            tr=training.levels if order[1] else y;ev=evaluation.levels if order[1] else future
            model,meta=fit_arima(tr,order);means[name]=predict_arima(model,tr,ev)
            meta['training_residual_burn']=10
            meta['training_residual_diagnostics']=dependence(np.asarray(model.resid)[10:],model_df=order[0]+order[2])
            fits[name]=meta
        except (ValueError,np.linalg.LinAlgError) as exc:failures.append({'model':name,'reason':str(exc)})
    for name,kind,window in [('constant_variance','constant',20),('rolling20','rolling',20),
        ('rolling60','rolling',60),('EWMA094','ewma',20)]:
        variances[name]=variance_baseline(y,future,kind,window)
    for distribution in ('normal','t'):
        name='GARCH11_'+distribution
        try:
            model,meta=fit_garch(y,distribution);variances[name]=predict_garch(model,y,future)
            meta['standardized_residual_diagnostics']=dependence(np.asarray(model.std_resid)[10:])
            fits[name]=meta
        except (ValueError,np.linalg.LinAlgError) as exc:failures.append({'model':name,'reason':str(exc)})
    scores=[];rows=[];z=float(norm.ppf(.975))
    for category,models in [('mean',means),('direction',directions),('variance',variances)]:
        for name,prediction in models.items():
            if category=='mean':
                point,v=prediction;score=mean_scores(future,point,v)
            elif category=='direction':point=prediction;v=None;score=classification_scores((future>0).astype(int),point)
            else:point=prediction;v=None;score=variance_scores(future,point)
            scores.append({'stage':stage,'category':category,'model':name,**score})
            for i,(day,origin) in enumerate(zip(evaluation.dates,evaluation.origin_dates)):
                rows.append({'stage':stage,'category':category,'model':name,'target_date':str(day),
                    'forecast_origin':str(origin),'parameter_training_end':str(training.dates[-1]),
                    'actual_change_bp':float(future[i]),'actual_up':bool(future[i]>0),'forecast':float(point[i]),
                    'forecast_units':'bp' if category=='mean' else 'probability' if category=='direction' else 'bp^2',
                    'prediction_variance_bp2':float(v[i]) if v is not None else None,
                    'lower_95_bp':float(point[i]-z*np.sqrt(v[i])) if v is not None else None,
                    'upper_95_bp':float(point[i]+z*np.sqrt(v[i])) if v is not None else None})
    return {'stage':stage,'training_start':str(training.dates[0]),'training_end':str(training.dates[-1]),
        'training_observations':len(training.dates),'forecast_start':str(evaluation.dates[0]),'forecast_end':str(evaluation.dates[-1]),
        'forecast_dates':len(evaluation.dates),'fits':fits,'failures':failures,'scores':scores,'predictions':rows,
        'protocol':'Fit parameters/scalers on training only; one-step filtered states/features update using already-observed evaluation history. No smoothing or future-outcome calibration.'}


def select_validation(stage):
    if stage['stage']!='validation':raise ValueError('Model selection requires validation scores, never test scores')
    selection={}
    for category,metric in [('mean','rmse_bp'),('direction','log_loss'),('variance','qlike')]:
        candidates=[s for s in stage['scores'] if s['category']==category]
        if not candidates:raise ValueError(f'No eligible {category} models')
        best=min(candidates,key=lambda s:(s[metric],s['model']))
        selection[category]={'selected_model':best['model'],'selection_metric':metric,'validation_score':best[metric],
            'tie_break':'lexicographic model name','selection_date':stage['forecast_end']}
    return selection


def heldout_findings(selection,test):
    results=[]
    for category,item in selection.items():
        selected=next((s for s in test['scores'] if s['category']==category and s['model']==item['selected_model']),None)
        if selected is None:results.append({'category':category,**item,'status':'review_required','reason':'Selected model failed final refit; no automatic fallback'});continue
        baseline_name={'mean':'zero_change','direction':'training_up_rate','variance':'constant_variance'}[category]
        baseline=next(s for s in test['scores'] if s['category']==category and s['model']==baseline_name)
        metric=item['selection_metric']
        results.append({'category':category,**item,'status':'evaluated','test_score':selected[metric],
            'baseline_model':baseline_name,'baseline_test_score':baseline[metric],
            'improves_baseline_on_test':selected[metric]<baseline[metric]})
    selected_name=selection['mean']['selected_model']
    chosen=[r for r in test['predictions'] if r['category']=='mean' and r['model']==selected_name]
    reference=[r for r in test['predictions'] if r['category']=='mean' and r['model']=='zero_change']
    loss_test=None
    if chosen:
        difference=np.array([b['actual_change_bp']**2-(a['actual_change_bp']-a['forecast'])**2 for a,b in zip(chosen,reference)])
        loss_test=hac_mean_test(difference) if np.std(difference)>0 else {'mean':float(difference[0]),'p_value':None,'interpretation':'Constant loss difference; no inferential test'}
    return {'selected_models':results,'mean_model_squared_error_improvement_hac':loss_test,
        'interpretation':'Selection frozen before test. Test model rankings are descriptive; no retuning or claim of tradable alpha. Positive loss difference favors the selected mean model.'}
