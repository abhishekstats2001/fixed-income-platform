"""Loss-positive VaR/ES, Gaussian factor models and additive risk attribution."""
import numpy as np
from scipy.stats import norm


def confidence_level(value):
    if isinstance(value,bool) or not np.isfinite(value) or not 0<value<1:
        raise ValueError('Confidence must be finite and strictly between zero and one')
    return float(value)


def integer(value,name,minimum=1):
    if type(value) is not int or value<minimum:raise ValueError(f'{name} must be an integer >= {minimum}')
    return value


def matrix(values,name,min_rows=1):
    x=np.asarray(values,dtype=float)
    if x.ndim!=2 or x.shape[0]<min_rows or x.shape[1]<1 or not np.isfinite(x).all():
        raise ValueError(f'{name} must be a finite matrix with >= {min_rows} rows')
    return x


def empirical_tail(losses,confidence):
    """Inverse empirical CDF VaR; ES integrates exactly the worst 1-alpha mass.

    Fractional boundary observations and ties get equal proportional weight.
    Negative loss quantiles are retained; no arbitrary floor at zero.
    """
    c=confidence_level(confidence);x=np.asarray(losses,dtype=float)
    if x.ndim!=1 or len(x)<2 or not np.isfinite(x).all():raise ValueError('Need at least two finite losses')
    n=len(x);ordered=np.sort(x);index=max(0,int(np.ceil(c*n))-1)
    var=float(ordered[index]);mass=n*(1-c)
    # Small floating errors at integer boundaries must not change the tail set.
    if round(mass)>=1 and abs(mass-round(mass))<1e-12:mass=float(round(mass))
    cutoff=np.sort(x)[-max(1,int(np.ceil(mass)))]
    weights=np.zeros(n);above=x>cutoff;equal=x==cutoff
    weights[above]=1;weights[equal]=(mass-above.sum())/equal.sum();weights/=mass
    es=float(weights@x)
    return {'var':var,'expected_shortfall':es,'confidence':c,'observations':n,
        'effective_tail_observations':mass,'sparse_tail':mass<20,
        'quantile':'inverse empirical CDF; ES fractional tail-mass integral; ties shared'},weights


def empirical_portfolio(position_losses,confidence,names=None):
    x=matrix(position_losses,'Position losses',2);total=x.sum(axis=1)
    r,w=empirical_tail(total,confidence)
    labels=list(names) if names is not None else [str(i) for i in range(x.shape[1])]
    if len(labels)!=x.shape[1]:raise ValueError('Position labels do not match loss columns')
    r['positions']=[{'name':name,'standalone_var':empirical_tail(x[:,i],confidence)[0]['var'],
        'standalone_es':empirical_tail(x[:,i],confidence)[0]['expected_shortfall'],
        'portfolio_es_contribution':float(w@x[:,i])} for i,name in enumerate(labels)]
    r['es_allocation_error']=sum(p['portfolio_es_contribution'] for p in r['positions'])-r['expected_shortfall']
    r['sum_standalone_var']=sum(p['standalone_var'] for p in r['positions'])
    r['sum_standalone_es']=sum(p['standalone_es'] for p in r['positions'])
    return r


def covariance_root(covariance):
    cov=np.asarray(covariance,dtype=float)
    if cov.ndim!=2 or cov.shape[0]!=cov.shape[1] or not len(cov) or not np.isfinite(cov).all():
        raise ValueError('Covariance must be a finite square matrix')
    scale=max(float(np.max(np.abs(cov))),np.finfo(float).tiny)
    if not np.allclose(cov,cov.T,atol=scale*1e-12,rtol=0):raise ValueError('Covariance must be symmetric')
    eigen,vectors=np.linalg.eigh((cov+cov.T)/2)
    if eigen.min() < -scale*1e-10:raise ValueError('Covariance is not positive semidefinite')
    root=vectors*np.sqrt(np.maximum(eigen,0))
    return root,{'minimum_eigenvalue':float(eigen.min()),'maximum_eigenvalue':float(eigen.max()),
        'numerical_rank':int(np.count_nonzero(eigen>scale*1e-10)),
        'roundoff_negative_eigenvalues_clipped':int(np.count_nonzero(eigen<0))}


def fit_gaussian(changes,mean_policy='zero'):
    x=matrix(changes,'Factor changes',2)
    if mean_policy not in ('zero','sample'):raise ValueError('Mean policy must be zero or sample')
    mean=x.mean(axis=0) if mean_policy=='sample' else np.zeros(x.shape[1])
    cov=np.atleast_2d(np.cov(x,rowvar=False,ddof=1));root,diagnostics=covariance_root(cov)
    return mean,cov,root,diagnostics


def gaussian_portfolio(position_pv_delta,mean,covariance,confidence,horizon=1,names=None):
    c=confidence_level(confidence);integer(horizon,'Horizon')
    delta=matrix(position_pv_delta,'Position deltas');mean=np.asarray(mean,dtype=float)
    root,diagnostics=covariance_root(covariance)
    if mean.shape!=(delta.shape[1],) or root.shape[0]!=delta.shape[1] or not np.isfinite(mean).all():
        raise ValueError('Factor dimensions do not match')
    loading=-delta;mu=loading@mean*horizon;factor=loading@root*np.sqrt(horizon)
    total_factor=factor.sum(axis=0);sigma=float(np.linalg.norm(total_factor));total_mean=float(mu.sum())
    z=float(norm.ppf(c));es_multiple=float(norm.pdf(z)/(1-c))
    variance_contrib=factor@total_factor
    risk_contrib=variance_contrib/sigma if sigma>0 else np.zeros(len(delta))
    labels=list(names) if names is not None else [str(i) for i in range(len(delta))]
    if len(labels)!=len(delta):raise ValueError('Position labels do not match deltas')
    positions=[{'name':label,'var_contribution':float(mu[i]+z*risk_contrib[i]),
        'es_contribution':float(mu[i]+es_multiple*risk_contrib[i]),
        'standalone_var':float(mu[i]+z*np.linalg.norm(factor[i])),
        'standalone_es':float(mu[i]+es_multiple*np.linalg.norm(factor[i]))} for i,label in enumerate(labels)]
    return {'var':total_mean+sigma*z,'expected_shortfall':total_mean+sigma*es_multiple,'confidence':c,
        'loss_mean':total_mean,'loss_standard_deviation':sigma,'horizon_observations':horizon,
        'positions':positions,'covariance_diagnostics':diagnostics,
        'assumption':'Delta-normal; iid daily Gaussian factor increments; mean scales h, covariance scales h.'}


def gaussian_draws(changes,simulations,seed,horizon=1,mean_policy='zero'):
    integer(simulations,'Simulations',2);integer(seed,'Seed',0);integer(horizon,'Horizon')
    mean,cov,root,diagnostics=fit_gaussian(changes,mean_policy)
    draws=np.random.default_rng(seed).standard_normal((simulations,len(mean)))@root.T*np.sqrt(horizon)+mean*horizon
    return draws,{'seed':seed,'simulations':simulations,'horizon_observations':horizon,
        'mean_policy':mean_policy,'covariance_diagnostics':diagnostics,
        'distribution':'iid multivariate normal daily rate changes, aggregated analytically over horizon'}
