"""Bounded rectangular Black-vol surface for an explicit flat-forward underlying."""
import numpy as np
from scipy.interpolate import RegularGridInterpolator,PchipInterpolator
from .options.black76 import price as black_price
from .options.contracts import finite,discount


class VolatilitySurface:
    """Strike x expiry quotes; constant forward F, deterministic discount rate.

    Calendar checks compare undiscounted calls at fixed strike for this common
    martingale underlying. This is not a surface for unrelated futures contracts.
    """
    def __init__(self,maturities,strikes,volatilities,forward,discount_rate=0.,label=''):
        t=np.array(maturities,dtype=float,copy=True);k=np.array(strikes,dtype=float,copy=True);v=np.array(volatilities,dtype=float,copy=True)
        finite(forward,discount_rate)
        if not isinstance(label,str) or not label.strip():raise ValueError('Surface provenance label required')
        if t.ndim!=1 or k.ndim!=1 or min(len(t),len(k))<3 or v.shape!=(len(t),len(k)):raise ValueError('At least 3x3 rectangular quote grid required')
        if not all(np.all(np.isfinite(a)) for a in (t,k,v)) or np.any(t<=0) or np.any(k<=0) or np.any(v<0) or np.any(np.diff(t)<=0) or np.any(np.diff(k)<=0) or forward<=0:
            raise ValueError('Increasing positive axes, positive forward and nonnegative finite vols required')
        self.maturities,self.strikes,self.vols=t,k,v;self.forward=float(forward);self.discount_rate=float(discount_rate);self.label=label
        self.variance=v*v*t[:,None];self._linear=RegularGridInterpolator((t,np.log(k/forward)),self.variance,bounds_error=True)
        self._strike=PchipInterpolator(np.log(k/forward),self.variance,axis=1,extrapolate=False)
        for a in (t,k,v,self.variance):a.setflags(write=False)

    def volatility(self,maturity,strike,method='linear',extrapolation='reject'):
        finite(maturity,strike)
        if maturity<=0 or strike<=0 or method not in ('linear','pchip') or extrapolation not in ('reject','flat_vol'):raise ValueError('Positive query and explicit supported interpolation/extrapolation policy required')
        inside=self.maturities[0]<=maturity<=self.maturities[-1] and self.strikes[0]<=strike<=self.strikes[-1]
        if not inside and extrapolation=='reject':raise ValueError('Surface extrapolation disabled')
        t=float(np.clip(maturity,self.maturities[0],self.maturities[-1]));k=float(np.clip(strike,self.strikes[0],self.strikes[-1]));x=np.log(k/self.forward)
        if method=='linear':variance=float(self._linear([[t,x]])[0])
        else:variance=float(PchipInterpolator(self.maturities,self._strike(x),extrapolate=False)(t))
        if variance<0:raise ValueError('Negative interpolated total variance')
        return float(np.sqrt(variance/t))

    def price(self,maturity,strike,kind='call',method='linear',extrapolation='reject'):
        return black_price(self.forward,strike,maturity,self.volatility(maturity,strike,method,extrapolation),discount(self.discount_rate,maturity),kind)

    def diagnostics(self,method='linear',grid_size=41,tolerance=1e-8):
        if type(grid_size) is not int or not 5<=grid_size<=201:raise ValueError('Diagnostic grid size must be 5..201')
        finite(tolerance)
        if tolerance<=0:raise ValueError('Positive diagnostic tolerance required')
        def inspect(times,strikes,vol_function):
            # Undiscounted calls: remove the deterministic discount before calendar checks.
            calls=np.array([[black_price(self.forward,k,t,vol_function(t,k),1.) for k in strikes] for t in times])
            slopes=np.diff(calls,axis=1)/np.diff(strikes)
            return {'lower_bound_violations':int(np.sum(calls<np.maximum(self.forward-strikes,0)-tolerance)),
                    'upper_bound_violations':int(np.sum(calls>self.forward+tolerance)),
                    'strike_monotonicity_violations':int(np.sum(slopes>tolerance)),
                    'vertical_spread_bound_violations':int(np.sum(slopes<-1-tolerance)),
                    'strike_convexity_violations':int(np.sum(np.diff(slopes,axis=1)<-tolerance)),
                    'calendar_violations':int(np.sum(np.diff(calls,axis=0)<-tolerance))}
        quotes=inspect(self.maturities,self.strikes,lambda t,k:self.vols[np.searchsorted(self.maturities,t),np.searchsorted(self.strikes,k)])
        dense=inspect(np.linspace(self.maturities[0],self.maturities[-1],grid_size),np.linspace(self.strikes[0],self.strikes[-1],grid_size),lambda t,k:self.volatility(t,k,method))
        return {'status':'passed' if not any([*quotes.values(),*dense.values()]) else 'failed','quotes':quotes,'interpolation_grid':dense,
                'method':method,'grid_size':grid_size,'tolerance':tolerance,'convention':'Common flat-forward underlying; total variance interpolation; undiscounted calendar comparison',
                'limitations':['Finite-grid sanity checks, not global no-arbitrage proof.','No unrelated-futures calendar inference or swaption cube.','Explicit flat-vol extrapolation is a scenario assumption, not observed quotes.']}
