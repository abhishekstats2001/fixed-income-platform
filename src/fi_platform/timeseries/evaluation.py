"""Out-of-sample scores and intervals in explicit basis-point units."""
import numpy as np
from scipy.stats import rankdata,norm


def paired(actual,predicted):
    a,p=np.asarray(actual,dtype=float),np.asarray(predicted,dtype=float)
    if a.ndim!=1 or a.shape!=p.shape or not len(a) or not np.isfinite(a).all() or not np.isfinite(p).all():
        raise ValueError('Need paired finite nonempty vectors')
    return a,p


def mean_scores(actual,predicted,variance=None):
    y,p=paired(actual,predicted);error=y-p
    result={'observations':len(y),'mae_bp':float(np.abs(error).mean()),'rmse_bp':float(np.sqrt(np.mean(error**2))),
        'bias_bp':float(np.mean(p-y)), 'r2_vs_zero_change':float(1-np.sum(error**2)/np.sum(y**2)) if np.sum(y**2)>0 else None,
        'direction_accuracy':float(np.mean((p>0)==(y>0)))}
    if variance is not None:
        _,v=paired(y,variance)
        if np.any(v<=0):raise ValueError('Prediction variance must be positive')
        z=norm.ppf(.975);result['prediction_interval_95_coverage']=float(np.mean(np.abs(error)<=z*np.sqrt(v)))
        result['mean_interval_width_bp']=float(np.mean(2*z*np.sqrt(v)))
    return result


def classification_scores(binary,probabilities):
    y,p=paired(binary,probabilities)
    if not np.isin(y,[0,1]).all() or np.any((p<0)|(p>1)):raise ValueError('Require binary targets and probabilities in [0,1]')
    clipped=np.clip(p,np.finfo(float).eps,1-np.finfo(float).eps);pred=p>=.5
    positives=int(y.sum());negatives=len(y)-positives
    auc=float((rankdata(p)[y==1].sum()-positives*(positives+1)/2)/(positives*negatives)) if positives and negatives else None
    bins=[]
    for i in range(5):
        mask=(p>=i/5)&((p<(i+1)/5) if i<4 else (p<=1))
        bins.append({'lower':i/5,'upper':(i+1)/5,'count':int(mask.sum()),
            'mean_probability':float(p[mask].mean()) if mask.any() else None,'observed_up_rate':float(y[mask].mean()) if mask.any() else None})
    return {'observations':len(y),'log_loss':float(-np.mean(y*np.log(clipped)+(1-y)*np.log1p(-clipped))),
        'brier_score':float(np.mean((p-y)**2)),'accuracy':float(np.mean(pred==y)),'roc_auc':auc,
        'confusion_matrix_tn_fp_fn_tp':[[int(np.sum((y==0)&~pred)),int(np.sum((y==0)&pred))],
            [int(np.sum((y==1)&~pred)),int(np.sum((y==1)&pred))]],'calibration_bins':bins,
        'target':'next yield change > 0; zero changes belong to not-up class','probability_clipping':'machine epsilon for log score only'}


def variance_scores(actual_changes,variance):
    y,v=paired(actual_changes,variance)
    if np.any(v<=0):raise ValueError('Forecast variance must be positive')
    proxy=y*y
    return {'observations':len(y),'qlike':float(np.mean(np.log(v)+proxy/v)),
        'mse_squared_change_proxy_bp4':float(np.mean((proxy-v)**2)),
        'mean_forecast_variance_bp2':float(v.mean()),'mean_squared_change_bp2':float(proxy.mean()),
        'interpretation':'Squared daily change is a noisy zero-mean variance proxy, not observed latent volatility. Lower QLIKE is better on identical observations.'}
