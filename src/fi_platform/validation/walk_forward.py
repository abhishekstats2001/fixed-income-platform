"""Separate prediction arithmetic for Phase 5; not independent model approval.

Tree/linear checks use fitted parameters. ARIMA checks share the fitted state
representation and the first forecast state, then implement the scalar Kalman
update separately. They validate scoring, not optimizer or model correctness.
"""
from copy import deepcopy
import json
import numpy as np
from scipy.special import expit, logit
from .reference import tree_predict, xgboost_predict
from fi_platform.timeseries.data import canonical_features


def ml_reference(model, category, features):
    x=canonical_features(features,model.fi_feature_contract_)
    if hasattr(model,'steps'):
        scale,fit=(s[1] for s in model.steps)
        result=((x-scale.mean_)/scale.scale_)@fit.coef_.reshape(-1)+float(np.asarray(fit.intercept_).reshape(-1)[0])
        if category=='direction':result=expit(result)
    elif hasattr(model,'booster_'):
        dump=deepcopy(model.booster_.dump_model());dump['fi_feature_contract']='bp-8dp-v2'
        objective=dump['objective']
        if category=='direction':
            if not objective.startswith('binary sigmoid:1'):raise ValueError('Unsupported LightGBM link')
            dump['objective']='regression'
        result=tree_predict(dump,x)
        if category=='direction':result=expit(result)
    elif hasattr(model,'get_booster'):
        dump=json.loads(model.get_booster().save_raw(raw_format='json'))
        dump['fi_feature_contract']='bp-8dp-v2'
        if category=='direction':
            if dump['learner']['objective']['name']!='binary:logistic':raise ValueError('Unsupported XGBoost link')
            dump['learner']['objective']['name']='reg:squarederror'
            params=dump['learner']['learner_model_param'];base=json.loads(params['base_score'])
            base=base[0] if isinstance(base,list) else base
            params['base_score']=json.dumps(float(logit(float(base))))
        result=xgboost_predict(dump,x)
        if category=='direction':result=expit(result)
    else:
        forest=model.estimators_ if hasattr(model,'estimators_') else [model]
        estimates=[]
        for estimator in forest:
            tree=estimator.tree_;values=[]
            for row in x.astype(np.float32):
                node=0
                while tree.children_left[node]!=-1:
                    node=tree.children_left[node] if row[tree.feature[node]]<=tree.threshold[node] else tree.children_right[node]
                value=tree.value[node].reshape(-1)
                values.append(value[1]/value.sum() if category=='direction' else value[0])
            estimates.append(values)
        result=np.mean(estimates,axis=0)
    return np.maximum(result,.01) if category=='variance' else result


def arima_reference(result, training, future):
    from statsmodels.tsa.arima.model import ARIMA
    order=result.model.order;n=len(training);all_values=np.r_[training,future]
    extended=ARIMA(all_values,order=order,trend='t' if order[1] else 'c',
        enforce_stationarity=True,enforce_invertibility=True).filter(result.params)
    ssm=extended.model.ssm
    def at(name,i):
        value=np.asarray(ssm[name])
        # ssm indexing drops the last time axis for time-invariant arrays.
        ndim=1 if name.endswith('intercept') else 2
        return value if value.ndim==ndim else value[...,i if value.shape[-1]>1 else 0]
    state=extended.predicted_state[:,n].copy();cov=extended.predicted_state_cov[:,:,n].copy()
    prediction=[]
    for i in range(n,len(all_values)):
        z=at('design',i);h=at('obs_cov',i);t=at('transition',i);r=at('selection',i);q=at('state_cov',i)
        mean=float((z@state+at('obs_intercept',i))[0]);prediction.append(mean)
        f=float((z@cov@z.T+h)[0,0]);gain=(cov@z.T)/f
        state=state+gain[:,0]*(all_values[i]-mean)
        cov=cov-gain@(z@cov)
        state=t@state+at('state_intercept',i);cov=t@cov@t.T+r@q@r.T
    output=np.asarray(prediction)
    if order[1]:output-=np.r_[training[-1],future[:-1]]
    return output


def reference_check(actual, reference, *, tolerance=1e-4):
    actual=np.asarray(actual);reference=np.asarray(reference)
    if actual.shape!=reference.shape or not np.isfinite(reference).all():raise ValueError('Invalid reference output')
    error=float(np.max(np.abs(actual-reference)))
    return {'passed':error<=tolerance,'max_absolute_error':error,'absolute_tolerance':tolerance,
            'independence':'Separate scoring arithmetic; shared fitted parameters; same project authorship'}
