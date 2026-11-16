"""Bracketed inversion with price bounds and explicit nonidentifiability."""
import numpy as np
from scipy.optimize import brentq
from .black76 import price,greeks
from .black_scholes import forward_inputs
from .contracts import finite


def implied_volatility(target,forward,strike,expiry,discount_factor=1.,kind='call',max_vol=8.,price_tolerance=1e-10):
    lower=price(forward,strike,expiry,0.,discount_factor,kind);finite(target,max_vol,price_tolerance)
    if max_vol<=0 or price_tolerance<=0:raise ValueError('Positive solver bounds/tolerance required')
    upper=discount_factor*(forward if kind=='call' else strike)
    if target<lower or target>upper:raise ValueError('Option price outside no-arbitrage bounds')
    base={'bounds':[lower,upper],'price_tolerance':price_tolerance,'max_vol':max_vol,'volatility':None}
    if expiry==0 or forward==0 or strike==0:return {**base,'status':'not_identifiable','reason':'Price independent of volatility'}
    if target==upper:return {**base,'status':'no_finite_solution','reason':'Upper bound is infinite-volatility limit'}
    if target==lower:return {**base,'status':'zero_volatility_limit','volatility':0.,'residual':0.,'warning':'Finite price resolution can hide positive volatility in deep tails'}
    if min(target-lower,upper-target)<price_tolerance:return {**base,'status':'below_price_resolution','reason':'Quote too close to a bound for declared tolerance'}
    if price(forward,strike,expiry,max_vol,discount_factor,kind)<target:return {**base,'status':'unbracketed','reason':'No root within declared max_vol'}
    vol=brentq(lambda x:price(forward,strike,expiry,x,discount_factor,kind)-target,0.,max_vol,xtol=1e-12,rtol=1e-12)
    residual=price(forward,strike,expiry,vol,discount_factor,kind)-target
    vega=greeks(forward,strike,expiry,vol,discount_factor,kind)['vega']
    return {**base,'status':'completed' if abs(residual)<=price_tolerance else 'poor_fit','volatility':float(vol),
            'residual':float(residual),'vega':vega,'vol_uncertainty_per_price_tolerance':price_tolerance/vega if vega>0 else None,
            'weak_identification':bool(vega<=price_tolerance*1e4)}


def implied_volatility_bs(target,spot,strike,expiry,rate,dividend=0.,kind='call',**kwargs):
    forward,df,_=forward_inputs(spot,strike,expiry,rate,dividend,0.,kind)
    return implied_volatility(target,forward,strike,expiry,df,kind,**kwargs)
