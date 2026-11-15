"""As-of historical monitoring: signals are diagnostic, never auto deployment."""
import numpy as np
from scipy.stats import ks_2samp
from .reference import finite,metric


def psi(reference,current,bins=10):
    a,b=finite(reference,1),finite(current,1)
    if type(bins) is not int or bins<2:raise ValueError('At least two bins required')
    internal=np.unique(np.quantile(a,np.arange(1,bins)/bins))
    edges=np.r_[-np.inf,internal,np.inf]
    ca=np.histogram(a,edges)[0];cb=np.histogram(b,edges)[0]
    # Jeffreys half-count smoothing; bins determined by reference only.
    pa=(ca+.5)/(len(a)+.5*len(ca));pb=(cb+.5)/(len(b)+.5*len(cb))
    value=float(np.sum((pb-pa)*np.log(pb/pa)))
    return {'psi':value,'reference_counts':ca.tolist(),'current_counts':cb.tolist(),
            'internal_edges':internal.tolist(),'smoothing':.5}


def residual(kind,y,p):
    if kind=='direction':return (np.asarray(y)>0).astype(float)-p
    if kind=='variance':return (np.asarray(y)**2-p)/p
    return np.asarray(y)-p


def conditional_moments(kind,x,y,p,center,scale):
    z=(x-center)/scale;r=residual(kind,y,p)
    # Bounded covariates limit domination by extreme input levels.
    return r[:,None]*np.column_stack((np.ones(len(x)),np.clip(z,-3,3)))


def surveillance(reference,current,kind,ref_prediction,current_prediction,names,thresholds):
    """One completed outcome window; caller ensures reference precedes it."""
    x,y=reference.features,reference.changes;xx,yy=current.features,current.changes
    if reference.dates[-1]>=current.dates[0]:raise ValueError('Reference must precede surveillance window')
    if len(current.dates)<thresholds['minimum_observations']:
        return {'status':'insufficient_data','observations':len(current.dates),'data_drift':[]}
    center=x.mean(axis=0);scale=x.std(axis=0)
    if np.any(scale<=1e-12):raise ValueError('Constant surveillance reference feature')
    drifts=[]
    for j,name in enumerate(names):
        distribution=psi(x[:,j],xx[:,j]);ks=ks_2samp(x[:,j],xx[:,j],method='asymp')
        drifts.append({'feature':name,**distribution,'ks_statistic':float(ks.statistic),
                       'ks_p_value_exploratory':float(ks.pvalue),
                       'alert':distribution['psi']>thresholds['psi']})
    ref_loss=metric(kind,y,ref_prediction);current_loss=metric(kind,yy,current_prediction)
    change=current_loss/ref_loss-1 if kind=='mean' and ref_loss>0 else current_loss-ref_loss
    limit=thresholds['performance_rmse_relative'] if kind=='mean' else thresholds['performance_log_loss_delta'] if kind=='direction' else thresholds['performance_qlike_delta']
    a=conditional_moments(kind,x,y,ref_prediction,center,scale)
    b=conditional_moments(kind,xx,yy,current_prediction,center,scale)
    sd=np.maximum(a.std(axis=0,ddof=1),1e-8)
    effect=(b.mean(axis=0)-a.mean(axis=0))/sd
    shift=float(np.max(np.abs(effect)))
    return {'status':'evaluated','observations':len(yy),'data_drift':drifts,
            'reference_metric':ref_loss,'current_metric':current_loss,'performance_change':float(change),
            'performance_alert':bool(change>limit),'performance_threshold':limit,
            'conditional_moment_effects':effect.tolist(),'conditional_shift_max':shift,
            'concept_drift_proxy_alert':bool(shift>thresholds['conditional_moment_shift']),
            'residual_mean':float(np.mean(residual(kind,yy,current_prediction))),
            'interpretation':'Fixed-model conditional calibration/moment shifts are possible concept-change signals, not identification of P(Y|X) drift. Covariate shifts, noise and misspecification can also trigger them. KS p-values assume independent samples; here they are exploratory only.'}


def month_ends(dates):
    return [i for i,d in enumerate(dates) if i==len(dates)-1 or (d.year,d.month)!=(dates[i+1].year,dates[i+1].month)]


def validate_thresholds(t):
    defaults={'minimum_observations','window_observations','psi','conditional_moment_shift',
              'performance_rmse_relative','performance_log_loss_delta','performance_qlike_delta',
              'parameter_relative_shift','tree_prediction_shift','overfit_relative_gap'}
    if set(t)!=defaults:raise ValueError('Unexpected or missing monitoring thresholds')
    for key,value in t.items():
        if isinstance(value,bool) or not np.isfinite(value) or value<=0:raise ValueError('Thresholds must be finite and positive')
    for key in ('minimum_observations','window_observations'):
        if type(t[key]) is not int:raise ValueError('Window thresholds must be integers')
    if t['minimum_observations']<20 or t['window_observations']<t['minimum_observations']:raise ValueError('Invalid monitoring windows')
