"""Training-only feature scaling, linear/Logit estimation and robust inference."""
from dataclasses import dataclass
import warnings
import numpy as np
import statsmodels.api as sm
from statsmodels.tools.sm_exceptions import PerfectSeparationWarning,ConvergenceWarning
from fi_platform.market_risk.metrics import matrix,integer


@dataclass
class RegressionFit:
    kind: str
    feature_names: tuple
    center: np.ndarray
    scale: np.ndarray
    result: object
    metadata: dict

    def design(self,x):
        x=matrix(x,'Prediction features')
        if x.shape[1]!=len(self.center):raise ValueError('Feature dimension mismatch')
        return np.column_stack([np.ones(len(x)),(x-self.center)/self.scale])

    def predict(self,x):return np.asarray(self.result.predict(self.design(x)),dtype=float)

    def prediction_variance(self,x):
        if self.kind!='linear':raise ValueError('Continuous prediction intervals require linear regression')
        design=self.design(x)
        return np.einsum('ij,jk,ik->i',design,self.result.cov_params(),design)+self.result.scale


def fit_regression(features,target,names,kind='linear',hac_lags=5):
    x=matrix(features,'Regression features',20);y=np.asarray(target,dtype=float);integer(hac_lags,'HAC lags',0)
    if y.shape!=(len(x),) or not np.isfinite(y).all() or len(names)!=x.shape[1]:raise ValueError('Invalid target/features')
    if len(x)<=x.shape[1]+2 or hac_lags>=len(x):raise ValueError('Insufficient regression degrees of freedom')
    center=x.mean(axis=0);scale=x.std(axis=0,ddof=0)
    if np.any(scale<=np.finfo(float).eps):raise ValueError('Constant feature cannot be standardized')
    design=np.column_stack([np.ones(len(x)),(x-center)/scale])
    if np.linalg.matrix_rank(design)<design.shape[1]:raise ValueError('Rank-deficient regression design')
    with warnings.catch_warnings(record=True) as captured:
        warnings.simplefilter('always')
        if kind=='linear':result=sm.OLS(y,design).fit(cov_type='HAC',cov_kwds={'maxlags':hac_lags},use_t=False)
        elif kind=='logistic':
            if not np.isin(y,[0,1]).all() or len(np.unique(y))!=2:raise ValueError('Logistic target needs both binary classes')
            result=sm.Logit(y,design).fit(disp=False,maxiter=200,cov_type='HAC',cov_kwds={'maxlags':hac_lags})
            if not result.mle_retvals.get('converged',False):raise ValueError('Logistic fit did not converge')
        else:raise ValueError('Regression kind must be linear or logistic')
    if any(issubclass(w.category,(PerfectSeparationWarning,ConvergenceWarning)) for w in captured):
        raise ValueError('Regression separation/convergence warning; fit not accepted')
    if (not np.isfinite(result.params).all() or not np.isfinite(result.cov_params()).all()
        or not np.isfinite(result.bse).all() or not np.isfinite(result.pvalues).all()):
        raise ValueError('Nonfinite regression fit or inference')
    terms=('intercept',)+tuple(names);ci=result.conf_int(alpha=.05)
    metadata={'kind':kind,'training_observations':len(y),'scaler_center':center.tolist(),'scaler_scale':scale.tolist(),
        'covariance':'HAC Newey-West','hac_lags':hac_lags,'converged':True,'warnings':[str(w.message) for w in captured],
        'coefficients':[{'term':name,'estimate':float(result.params[i]),'standard_error':float(result.bse[i]),
            'p_value':float(result.pvalues[i]),'confidence_interval_95':ci[i].tolist()} for i,name in enumerate(terms)],
        'coefficient_units':'Target bp per training SD of feature' if kind=='linear' else 'Log-odds per training SD of feature',
        'interpretation':'Conditional associations, not causal effects; HAC asymptotic inference and exploratory multiple testing.'}
    return RegressionFit(kind,tuple(names),center,scale,result,metadata)
