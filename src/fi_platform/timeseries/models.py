"""AR/MA/ARIMA and GARCH with fixed fitted parameters and causal state updates."""
import warnings
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from arch import arch_model
from fi_platform.market_risk.metrics import integer
from .diagnostics import series

ARIMA_SPECS={'AR1':(1,0,0),'AR5':(5,0,0),'MA1':(0,0,1),'MA2':(0,0,2),'ARIMA111':(1,1,1)}


def fit_arima(values,order):
    y=series(values,100)
    if len(order)!=3 or any(type(x) is not int or x<0 for x in order):raise ValueError('Invalid ARIMA order')
    trend='t' if order[1]==1 else 'c'
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter('always')
        result=ARIMA(y,order=order,trend=trend,enforce_stationarity=True,enforce_invertibility=True).fit(method_kwargs={'maxiter':1000})
    if not result.mle_retvals.get('converged',False) or not np.isfinite(result.params).all():
        raise ValueError(f'ARIMA {order} did not converge to finite parameters')
    metadata={'order':list(order),'trend':trend,'training_observations':len(y),'converged':True,
        'parameters':dict(zip(result.param_names,map(float,result.params))),
        'aic':float(result.aic),'bic':float(result.bic),'warnings':[str(w.message) for w in captured],
        'minimum_absolute_ar_root':float(np.min(np.abs(result.arroots))) if len(result.arroots) else None,
        'minimum_absolute_ma_root':float(np.min(np.abs(result.maroots))) if len(result.maroots) else None,
        'interpretation':'AR/MA models fit yield changes; ARIMA111 fits yield levels in bp. Parameters frozen within evaluation segment.'}
    return result,metadata


def predict_arima(result,training,future):
    train=np.asarray(training,dtype=float);future=np.asarray(future,dtype=float)
    if train.ndim!=1 or future.ndim!=1 or not len(future) or not np.isfinite(np.r_[train,future]).all():raise ValueError('Invalid sequential observations')
    if len(train)!=result.nobs or not np.array_equal(np.asarray(result.model.endog).reshape(-1),train):
        raise ValueError('Training values must match fitted ARIMA history')
    # Kalman one-step predicted state uses only earlier observations. No smoother
    # or parameter refit on the evaluation data; prefix-invariance tests enforce this.
    model=ARIMA(np.r_[train,future],order=result.model.order,trend=result.model.trend,
        enforce_stationarity=True,enforce_invertibility=True)
    filtered=model.filter(result.params)
    prediction=filtered.get_prediction(start=len(train),end=len(train)+len(future)-1,information_set='predicted')
    mean=np.asarray(prediction.predicted_mean,dtype=float);variance=np.asarray(prediction.var_pred_mean,dtype=float)
    if not np.isfinite(mean).all() or not np.isfinite(variance).all() or np.any(variance<=0):raise ValueError('Invalid ARIMA forecast')
    if result.model.order[1]:mean=mean-np.r_[train[-1],future[:-1]]
    return mean,variance


def fit_garch(changes,distribution='normal'):
    y=series(changes,100)
    if distribution not in ('normal','t'):raise ValueError('GARCH distribution must be normal or t')
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter('always')
        result=arch_model(y,mean='Zero',vol='GARCH',p=1,q=1,dist=distribution,rescale=False).fit(
            disp='off',show_warning=False,options={'maxiter':1000})
    params={str(k):float(v) for k,v in result.params.items()};omega=params['omega'];alpha=params['alpha[1]'];beta=params['beta[1]']
    if result.convergence_flag!=0 or not np.isfinite(result.params).all() or omega<=0 or min(alpha,beta)<0 or alpha+beta>1+1e-7:
        raise ValueError('GARCH fit failed convergence/parameter constraints')
    meta={'distribution':distribution,'mean_model':'zero','order':[1,1],'training_observations':len(y),
        'parameters':params,'persistence':alpha+beta,'unconditional_variance_bp2':omega/(1-alpha-beta) if alpha+beta<1-1e-8 else None,
        'aic':float(result.aic),'bic':float(result.bic),'converged':True,'covariance':'arch robust',
        'warnings':[str(w.message) for w in captured],
        'parameter_confidence_intervals_95':{str(k):list(map(float,v)) for k,v in result.conf_int().iterrows()},
        'interpretation':'Yield changes in bp; conditional variance in bp^2; iid standardized innovations; zero conditional mean.'}
    return result,meta


def garch_recursion(omega,alpha,beta,last_residual,last_variance,future):
    future=np.asarray(future,dtype=float)
    if future.ndim!=1 or not len(future) or not np.isfinite(future).all():raise ValueError('Finite future observations required')
    if not np.isfinite([omega,alpha,beta,last_residual,last_variance]).all() or omega<=0 or min(alpha,beta)<0 or alpha+beta>1+1e-7 or last_variance<=0:
        raise ValueError('Invalid GARCH state/parameters')
    predictions=[];residual=float(last_residual);variance=float(last_variance)
    for observed in future:
        variance=omega+alpha*residual**2+beta*variance
        if not np.isfinite(variance) or variance<=0:raise ValueError('GARCH variance overflow')
        predictions.append(variance);residual=float(observed)
    return np.asarray(predictions)


def predict_garch(result,training,future):
    train=np.asarray(training,dtype=float)
    if len(train)!=result.nobs or not np.array_equal(np.asarray(result.resid),train):raise ValueError('Training must match zero-mean GARCH fit')
    p=result.params
    return garch_recursion(p['omega'],p['alpha[1]'],p['beta[1]'],train[-1],float(result.conditional_volatility[-1]**2),future)


def variance_baseline(training,future,kind,window=20,decay=.94):
    train=series(training,100);future=np.asarray(future,dtype=float);integer(window,'Variance window',2)
    if future.ndim!=1 or not np.isfinite(future).all() or window>len(train):raise ValueError('Invalid variance baseline observations/window')
    if kind not in ('constant','rolling','ewma'):raise ValueError('Unknown variance baseline')
    if not 0<decay<1:raise ValueError('EWMA decay must be in (0,1)')
    history=list(train);v=float(np.mean(train[:min(20,len(train))]**2))
    if kind=='ewma':
        for observed in train:v=decay*v+(1-decay)*observed**2
    constant=float(np.mean(train**2));values=[]
    for observed in future:
        prediction=constant if kind=='constant' else float(np.mean(np.array(history[-window:])**2)) if kind=='rolling' else v
        # Positive floor is explicit for perfectly calm trailing windows.
        values.append(max(prediction,1e-12))
        history.append(float(observed));v=decay*v+(1-decay)*observed**2
    return np.asarray(values)
