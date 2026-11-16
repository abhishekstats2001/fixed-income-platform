"""European spot options with continuous dividend yield; no QuantLib pricing."""
import numpy as np
from scipy.special import ndtr
from .contracts import option_inputs,finite,discount,GREEK_UNITS
from .black76 import price as forward_price


def forward_inputs(spot,strike,expiry,rate,dividend,volatility,kind):
    option_inputs(spot,strike,expiry,volatility,kind);finite(rate,dividend)
    df=discount(rate,expiry);dq=discount(dividend,expiry)
    forward=spot*dq/df
    if not np.isfinite(forward):raise ValueError('Forward outside numerical range')
    return forward,df,dq


def price(spot,strike,expiry,rate,volatility,dividend=0.,kind='call'):
    forward,df,_=forward_inputs(spot,strike,expiry,rate,dividend,volatility,kind)
    return forward_price(forward,strike,expiry,volatility,df,kind)


def greeks(spot,strike,expiry,rate,volatility,dividend=0.,kind='call'):
    forward,df,dq=forward_inputs(spot,strike,expiry,rate,dividend,volatility,kind)
    value=forward_price(forward,strike,expiry,volatility,df,kind);sign=1 if kind=='call' else -1
    active=sign*(forward-strike)>0;kink=forward==strike
    if min(spot,strike,expiry,volatility)==0:
        delta=None if kink else (sign*dq if active else 0.);gamma=None if kink else 0.
        vega=spot*dq*np.sqrt(expiry)/np.sqrt(2*np.pi) if kink else 0.
        rho=None if kink else (sign*expiry*strike*df if active else 0.)
        q_rho=None if kink else (-sign*expiry*spot*dq if active else 0.)
        theta=None if expiry==0 or kink else (sign*(dividend*spot*dq-rate*strike*df) if active else 0.)
        status='boundary; kink Greeks unavailable; ATM zero-vol vega is right-sided'
    else:
        root=np.sqrt(expiry);d1=(np.log(spot)-np.log(strike)+(rate-dividend+.5*volatility**2)*expiry)/(volatility*root);d2=d1-volatility*root
        phi=np.exp(-.5*d1*d1)/np.sqrt(2*np.pi)
        delta=sign*dq*ndtr(sign*d1);gamma=dq*phi/(spot*volatility*root);vega=spot*dq*phi*root
        theta=-spot*dq*phi*volatility/(2*root)+sign*(dividend*spot*dq*ndtr(sign*d1)-rate*strike*df*ndtr(sign*d2))
        rho=sign*strike*expiry*df*ndtr(sign*d2);q_rho=-sign*spot*expiry*dq*ndtr(sign*d1);status='smooth'
    return {'price':value,'delta':delta,'gamma':gamma,'vega':float(vega),'theta':theta,'rho':rho,'dividend_rho':q_rho,
            'status':status,'units':GREEK_UNITS,'held_fixed':'spot, strike, continuous rate, dividend yield and volatility; bump only the named input; theta=-dP/d remaining expiry'}
