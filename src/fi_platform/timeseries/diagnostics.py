"""Training-only descriptive, dependence and stationarity diagnostics."""
import warnings
import numpy as np
from scipy.stats import skew,kurtosis
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller,kpss,acf,pacf
from statsmodels.stats.diagnostic import acorr_ljungbox,het_arch
from statsmodels.stats.stattools import jarque_bera
from fi_platform.market_risk.metrics import integer,matrix


def series(values,min_length=40):
    x=np.asarray(values,dtype=float)
    if x.ndim!=1 or len(x)<min_length or not np.isfinite(x).all():raise ValueError(f'Need >= {min_length} finite observations')
    if np.std(x)==0:raise ValueError('Constant series is not supported for statistical diagnostics')
    return x


def descriptive(values,names):
    x=matrix(values,'Descriptive observations',3)
    if len(names)!=x.shape[1]:raise ValueError('Names must match columns')
    rows=[]
    for i,name in enumerate(names):
        y=x[:,i];constant=np.std(y)==0
        rows.append({'name':name,'count':len(y),'mean':float(np.mean(y)),'std_ddof1':float(np.std(y,ddof=1)),
            'minimum':float(np.min(y)),'q05':float(np.quantile(y,.05)),'median':float(np.median(y)),
            'q95':float(np.quantile(y,.95)),'maximum':float(np.max(y)),
            'skew_unbiased':None if constant else float(skew(y,bias=False)),
            'excess_kurtosis_unbiased':None if constant else float(kurtosis(y,bias=False))})
    cov=np.atleast_2d(np.cov(x,rowvar=False,ddof=1))
    std=np.sqrt(np.diag(cov));denominator=std[:,None]*std[None,:]
    corr=np.divide(cov,denominator,out=np.full_like(cov,np.nan),where=denominator>0)
    return {'statistics':rows,'covariance':cov.tolist(),
        'correlation':[[float(v) if np.isfinite(v) else None for v in row] for row in corr],
        'column_order':list(names),'covariance_ddof':1,'interpretation':'Descriptive dependence, not evidence of causality.'}


def hac_mean_test(values,lags=5):
    x=series(values,10);integer(lags,'HAC lags',0)
    if lags>=len(x):raise ValueError('HAC lags must be less than sample length')
    result=sm.OLS(x,np.ones((len(x),1))).fit(cov_type='HAC',cov_kwds={'maxlags':lags},use_t=False)
    return {'null':'population mean = 0','mean':float(result.params[0]),'hac_standard_error':float(result.bse[0]),
        'z_statistic':float(result.tvalues[0]),'p_value':float(result.pvalues[0]),
        'confidence_interval_95':result.conf_int(alpha=.05)[0].tolist(),'hac_lags':lags,
        'interpretation':'Asymptotic Newey-West inference; stationarity/dependence assumptions and multiple testing matter.'}


def dependence(values,lags=20,model_df=0):
    x=series(values);integer(lags,'ACF/PACF lags')
    if lags>=len(x)//2:raise ValueError('Too many lags for sample')
    a,aci=acf(x,nlags=lags,alpha=.05,fft=True,result_object=False)
    p,pci=pacf(x,nlags=lags,method='ywm',alpha=.05,result_object=False)
    integer(model_df,'Model degrees of freedom',0)
    if model_df>=min(10,lags):raise ValueError('Ljung-Box lags must exceed model degrees of freedom')
    lb=acorr_ljungbox(x,lags=sorted({min(10,lags),lags}),model_df=model_df,return_df=True)
    lm=het_arch(x,nlags=min(5,lags),result_object=False);jb=jarque_bera(x)
    return {'lags':list(range(lags+1)),'acf':a.tolist(),'acf_95_intervals':aci.tolist(),
        'pacf':p.tolist(),'pacf_95_intervals':pci.tolist(),'pacf_method':'Yule-Walker MLE',
        'ljung_box':[{'lag':int(i),'statistic':float(r.lb_stat),'p_value':float(r.lb_pvalue)} for i,r in lb.iterrows()],
        'arch_lm':{'lags':min(5,lags),'statistic':float(lm[0]),'p_value':float(lm[1])},
        'jarque_bera':{'statistic':float(jb[0]),'p_value':float(jb[1]),'null':'normality'},
        'ljung_box_model_df':model_df,'interpretation':'Pointwise confidence bands; exploratory tests are not simultaneous or causal claims.'}


def stationarity(values,max_lag=20):
    x=series(values);integer(max_lag,'ADF maximum lag',0)
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter('always')
        a=adfuller(x,maxlag=max_lag,regression='c',autolag='AIC',result_object=False)
        k=kpss(x,regression='c',nlags='auto',result_object=False)
    messages=[str(w.message) for w in captured]
    bound='greater_than' if any('greater' in m for m in messages) else 'less_than' if any('smaller' in m for m in messages) else 'table_interpolated'
    return {'adf':{'null':'unit root','statistic':float(a[0]),'p_value':float(a[1]),'lags':int(a[2]),
            'observations':int(a[3]),'critical_values':{k:float(v) for k,v in a[4].items()},'autolag':'AIC','deterministic':'constant'},
        'kpss':{'null':'level stationarity','statistic':float(k[0]),'p_value':float(k[1]),'p_value_interpretation':bound,
            'lags':int(k[2]),'critical_values':{name:float(v) for name,v in k[3].items()},'deterministic':'constant'},
        'warnings':messages,'interpretation':'Opposite null hypotheses. Failure to reject is not proof; breaks and finite-sample power matter.'}
