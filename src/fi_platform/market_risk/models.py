"""Comparable historical, delta-normal and full-revaluation Gaussian MC forecasts."""
import numpy as np
from .metrics import empirical_portfolio,fit_gaussian,gaussian_portfolio,gaussian_draws,confidence_level
from .history import horizon_changes


def forecast(pricer,changes,confidences=(.95,.99),*,horizon=1,simulations=20000,seed=17,mean_policy='zero'):
    confidence=[confidence_level(c) for c in confidences]
    if not confidence or len(set(confidence))!=len(confidence):raise ValueError('Need unique confidence levels')
    historical=pricer.losses(horizon_changes(changes,horizon))
    mean,cov,_,_=fit_gaussian(changes,mean_policy)
    draws,metadata=gaussian_draws(changes,simulations,seed,horizon,mean_policy)
    simulated=pricer.losses(draws)
    rows=[]
    for c in confidence:
        for name,losses in (('historical',historical),('monte_carlo',simulated)):
            rows.append({'method':name,'horizon_observations':horizon,**empirical_portfolio(losses,c,pricer.names)})
        rows.append({'method':'parametric',**gaussian_portfolio(pricer.position_delta,mean,cov,c,horizon,pricer.names)})
    return {'models':rows,'monte_carlo':metadata,
        'historical_assumption':'Equal-weight overlapping observed h-step rate changes; frozen-date full repricing; no sqrt(h) historical scaling.',
        'pnl_definition':'Loss = minus frozen-date hypothetical risk-only P&L; no passage of time, carry, cash-flow settlement or trading.'}, {'historical':historical,'monte_carlo':simulated}
