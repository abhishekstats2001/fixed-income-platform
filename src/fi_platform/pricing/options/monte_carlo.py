"""Exact-terminal GBM, independent pilot control, antithetic pair-level SE."""
import numpy as np
from .black_scholes import forward_inputs


def european_mc(spot,strike,expiry,rate,volatility,dividend=0.,kind='call',paths=20000,seed=17,method='plain',pilot_paths=4000):
    _,df,dq=forward_inputs(spot,strike,expiry,rate,dividend,volatility,kind)
    if method not in ('plain','antithetic','control','antithetic_control'):raise ValueError('Unsupported Monte Carlo method')
    if type(paths) is not int or not 4<=paths<=2_000_000 or type(pilot_paths) is not int or not 100<=pilot_paths<=100000:raise ValueError('Bounded integer main/pilot sizes required')
    if type(seed) is not int or not 0<=seed<2**63:raise ValueError('Explicit nonnegative integer seed required')
    anti=method in ('antithetic','antithetic_control');control=method in ('control','antithetic_control')
    if anti and (paths%2 or pilot_paths%2):raise ValueError('Antithetic main/pilot sizes must be even')
    streams=np.random.SeedSequence(seed).spawn(2);main=np.random.Generator(np.random.PCG64(streams[0]));pilot=np.random.Generator(np.random.PCG64(streams[1]))
    sign=1 if kind=='call' else -1
    def draw(rng,n):
        z=rng.standard_normal(n//2 if anti else n)
        if anti:z=np.column_stack((z,-z))
        terminal=spot*np.exp((rate-dividend-.5*volatility**2)*expiry+volatility*np.sqrt(expiry)*z)
        y=df*np.maximum(sign*(terminal-strike),0.);x=df*terminal
        if not np.all(np.isfinite(y)) or not np.all(np.isfinite(x)):raise ValueError('Monte Carlo overflow')
        return (y.mean(axis=1),x.mean(axis=1)) if anti else (y,x)
    beta=0.
    if control:
        py,px=draw(pilot,pilot_paths);variance=np.var(px,ddof=1)
        if variance>1e-25:beta=float(np.cov(py,px,ddof=1)[0,1]/variance)
    raw,x=draw(main,paths);adjusted=raw-beta*(x-spot*dq);n=len(adjusted)
    mean=float(np.mean(adjusted));variance=float(np.var(adjusted,ddof=1));raw_variance=float(np.var(raw,ddof=1));se=float(np.sqrt(variance/n))
    return {'price':mean,'standard_error':se,'ci95':[mean-1.959963984540054*se,mean+1.959963984540054*se],
            'paths':paths,'effective_independent_units':n,'sampling_unit':'antithetic_pair_average' if anti else 'path',
            'method':method,'seed':seed,'rng':'PCG64; independent SeedSequence child streams for main and pilot',
            'pilot_paths':pilot_paths if control else 0,'control_beta':beta,'control_expected_value':spot*dq,
            'raw_estimator_variance':raw_variance/n,'adjusted_estimator_variance':variance/n,
            'control_variance_ratio':raw_variance/variance if variance>0 else None,
            'warnings':['Normal-approximation sampling CI; extreme rare payoffs can be poorly sampled.','A control-variate estimate may be negative within sampling noise; no clipping is applied.']}
