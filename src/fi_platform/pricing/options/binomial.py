"""Own CRR risk-neutral backward induction and early exercise."""
import numpy as np
from .contracts import option_inputs,finite,discount,valid_price


def crr(spot,strike,expiry,rate,volatility,dividend=0.,kind='call',steps=400,exercise='european'):
    sign=option_inputs(spot,strike,expiry,volatility,kind);finite(rate,dividend)
    if type(steps) is not int or not 2<=steps<=4000 or exercise not in ('european','american'):raise ValueError('CRR needs 2..4000 integer steps and european/american exercise')
    if expiry==0:return {'price':float(max(sign*(spot-strike),0.)),'delta':None,'early_exercise_nodes':0,'steps':steps,'status':'expired'}
    if volatility==0 or spot==0:
        grid=np.linspace(0,expiry,steps+1) if exercise=='american' else np.array([expiry])
        pv=np.exp(-rate*grid)*np.maximum(sign*(spot*np.exp((rate-dividend)*grid)-strike),0.)
        idx=int(np.argmax(pv));time=grid[idx];terminal=spot*np.exp((rate-dividend)*time)
        delta=None if terminal==strike else (sign*np.exp(-dividend*time) if sign*(terminal-strike)>0 else 0.)
        return {'price':valid_price(pv[idx]),'delta':delta,'early_exercise_nodes':int(time<expiry and pv[idx]>0),'steps':steps,'status':'deterministic_grid_exercise'}
    dt=expiry/steps;v=volatility*np.sqrt(dt);u=np.exp(v);d=np.exp(-v)
    probability=(np.exp((rate-dividend)*dt)-d)/(u-d)
    if not np.isfinite(probability) or not 0<=probability<=1:raise ValueError('Invalid CRR probability; refine grid or change parameter domain')
    df=discount(rate,dt);stocks=spot*np.exp((2*np.arange(steps+1)-steps)*v)
    if not np.all(np.isfinite(stocks)):raise ValueError('CRR terminal grid overflow')
    values=np.maximum(sign*(stocks-strike),0.);early=0;delta=None
    for level in range(steps-1,-1,-1):
        continuation=df*((1-probability)*values[:-1]+probability*values[1:])
        if exercise=='american':
            state=spot*np.exp((2*np.arange(level+1)-level)*v);intrinsic=np.maximum(sign*(state-strike),0.)
            early+=int(np.sum(intrinsic>continuation+1e-12));values=np.maximum(continuation,intrinsic)
        else:values=continuation
        if level==1:delta=float((values[1]-values[0])/(spot*(u-d)))
    return {'price':valid_price(values[0]),'delta':delta,'early_exercise_nodes':early,'steps':steps,'probability_up':float(probability),
            'exercise':exercise,'status':'completed','delta_convention':'first-layer continuation/exercise values across up/down spot nodes'}
