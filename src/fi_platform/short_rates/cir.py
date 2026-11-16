"""CIR affine prices and exact noncentral chi-square state transitions."""
from dataclasses import dataclass
import numpy as np
from .contracts import validate_model, finite, pricing, loading, simulation_inputs, Simulation


@dataclass(frozen=True)
class CIR:
    kappa: float
    theta: float
    sigma: float
    measure: str

    def __post_init__(self):
        validate_model(self.kappa,self.theta,self.sigma,self.measure)
        if self.kappa <= 0 or self.theta < 0: raise ValueError('CIR requires kappa>0 and theta>=0')

    @property
    def feller(self):
        return bool(2*self.kappa*self.theta >= self.sigma**2)

    def moments(self,rate,dt):
        finite(rate,dt)
        if rate < 0 or dt < 0: raise ValueError('CIR state and interval must be nonnegative')
        e=np.exp(-self.kappa*dt); u=-np.expm1(-self.kappa*dt)
        return float(rate*e+self.theta*u),float(self.sigma**2/self.kappa*(rate*e*u+.5*self.theta*u*u))

    def coefficients(self,tau):
        finite(tau)
        if tau < 0:raise ValueError('Nonnegative maturity required')
        if self.sigma==0:
            b=loading(self.kappa,tau)
            return -self.theta*(tau-b),b
        gamma=np.hypot(self.kappa,np.sqrt(2)*self.sigma)
        u=-np.expm1(-gamma*tau)
        denominator=2*gamma+(self.kappa-gamma)*u
        b=2*u/denominator
        # gamma-kappa evaluated without cancellation; log1p preserves short maturities.
        delta=2*self.sigma**2/(gamma+self.kappa)
        log_a=2*self.kappa*self.theta/self.sigma**2*(-delta*tau/2-np.log1p(-delta*u/(2*gamma)))
        return float(log_a),float(b)

    def bond(self,time,maturity,rate):
        tau=pricing(self.measure,time,maturity,rate)
        if rate < 0:raise ValueError('CIR rate cannot be negative')
        a,b=self.coefficients(tau);value=np.exp(a-b*rate)
        if not np.isfinite(value) or value <= 0:raise ValueError('Bond price outside numerical range')
        return float(value)

    def rate_sensitivities(self,time,maturity,rate):
        price=self.bond(time,maturity,rate);_,b=self.coefficients(maturity-time)
        return {'dP_dr':-b*price,'d2P_dr2':b*b*price,'dv01_down':b*price*1e-4}

    def simulate(self,rate,times,paths,seed):
        grid,rng=simulation_inputs(times,paths,seed,rate)
        if rate<0:raise ValueError('CIR rate cannot be negative')
        rates=np.empty((paths,len(grid))); integrals=np.zeros_like(rates);rates[:,0]=rate
        for i,dt in enumerate(np.diff(grid)):
            e=np.exp(-self.kappa*dt)
            if self.sigma==0:
                rates[:,i+1]=self.theta+(rates[:,i]-self.theta)*e
                inc=self.theta*dt+(rates[:,i]-self.theta)*loading(self.kappa,dt)
            else:
                scale=self.sigma**2*loading(self.kappa,dt)/4
                df=4*self.kappa*self.theta/self.sigma**2
                nc=rates[:,i]*e/scale
                if df==0:
                    # Noncentral chi-square with zero df has an atom at zero.
                    n=rng.poisson(nc/2); draw=np.zeros(paths); positive=n>0
                    draw[positive]=rng.gamma(n[positive],2.)
                else:draw=rng.noncentral_chisquare(df,nc)
                rates[:,i+1]=scale*draw
                inc=.5*(rates[:,i]+rates[:,i+1])*dt
            integrals[:,i+1]=integrals[:,i]+inc
        return Simulation(grid,rates,integrals,self.measure,'exact_ncx2','exact_deterministic' if self.sigma==0 else 'trapezoid_biased',seed)
