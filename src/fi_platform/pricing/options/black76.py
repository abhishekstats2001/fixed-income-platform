"""Own lognormal forward option formula; stable OTM leg plus parity."""
import numpy as np
from scipy.special import ndtr,log_ndtr,erf
from .contracts import option_inputs,finite,valid_price,GREEK_UNITS


def price(forward,strike,expiry,volatility,discount_factor=1.,kind='call'):
    sign=option_inputs(forward,strike,expiry,volatility,kind);finite(discount_factor)
    if discount_factor<=0:raise ValueError('Positive discount factor required')
    if expiry==0 or volatility==0 or forward==0 or strike==0:
        return valid_price(discount_factor*max(sign*(forward-strike),0.))
    v=volatility*np.sqrt(expiry);d1=(np.log(forward)-np.log(strike))/v+.5*v;d2=d1-v
    if forward==strike:
        factor=erf(v/(2*np.sqrt(2)))
        return valid_price(np.exp(np.log(discount_factor)+np.log(forward)+np.log(factor)) if factor>0 else 0.)
    # Calculate the out-of-money leg with a log difference, then recover the ITM leg.
    if forward<=strike:
        first=np.log(forward)+log_ndtr(d1);second=np.log(strike)+log_ndtr(d2)
        intrinsic=0. if sign==1 else strike-forward
    else:
        first=np.log(strike)+log_ndtr(-d2);second=np.log(forward)+log_ndtr(-d1)
        intrinsic=forward-strike if sign==1 else 0.
    # An underflowed OTM tail is zero at floating-point resolution; do not
    # subtract huge negative logs and misclassify cancellation as an invalid price.
    if np.log(discount_factor)+first < np.log(np.nextafter(0.,1.)):
        return valid_price(discount_factor*intrinsic)
    difference=second-first
    if difference>1e-10:raise ValueError('Unstable tail difference outside supported range')
    factor=-np.expm1(min(difference,0.))
    otm=np.exp(np.log(discount_factor)+first+np.log(factor)) if factor>0 else 0.
    return valid_price(otm+discount_factor*intrinsic)


def greeks(forward,strike,expiry,volatility,discount_factor=1.,kind='call',discount_time=None):
    value=price(forward,strike,expiry,volatility,discount_factor,kind)
    duration=expiry if discount_time is None else discount_time;finite(duration)
    if duration<0:raise ValueError('Nonnegative discount duration required')
    rate=-np.log(discount_factor)/duration if duration>0 else 0.
    sign=1 if kind=='call' else -1;active=sign*(forward-strike)>0;kink=forward==strike
    if min(forward,strike,expiry,volatility)==0:
        delta=None if kink else (sign*discount_factor if active else 0.)
        gamma=None if kink else 0.
        vega=discount_factor*forward*np.sqrt(expiry)/np.sqrt(2*np.pi) if kink else 0.
        theta=None if expiry==0 or kink else rate*value
        fixed_theta=None if expiry==0 or kink else 0.
        status='boundary; kink Greeks unavailable; ATM zero-vol vega is right-sided'
    else:
        root=np.sqrt(expiry);d1=(np.log(forward)-np.log(strike))/(volatility*root)+.5*volatility*root
        phi=np.exp(-.5*d1*d1)/np.sqrt(2*np.pi)
        delta=sign*discount_factor*ndtr(sign*d1);gamma=discount_factor*phi/(forward*volatility*root)
        vega=discount_factor*forward*phi*root;fixed_theta=-discount_factor*forward*phi*volatility/(2*root)
        theta=rate*value+fixed_theta;status='smooth'
    return {'price':value,'delta':delta,'gamma':gamma,'vega':float(vega),'theta':theta,
            'theta_discount_fixed':fixed_theta,'rho':-duration*value,'dP_d_discount':value/discount_factor,
            'status':status,'units':GREEK_UNITS,
            'held_fixed':'delta/gamma: forward; rho: forward/vol fixed, D shifted over discount_time; theta: forward/rate fixed, expiry and discount_time decrease together',
            'discount_time':float(duration)}
