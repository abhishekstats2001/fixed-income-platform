"""Own OU transitions and Gaussian-integral bond pricing; no QuantLib calls."""
from dataclasses import dataclass
import numpy as np
from .contracts import (validate_model, finite, pricing, loading, ou_integral_variance,
                        ou_step, simulation_inputs, Simulation)


@dataclass(frozen=True)
class Vasicek:
    kappa: float
    theta: float
    sigma: float
    measure: str

    def __post_init__(self):
        validate_model(self.kappa,self.theta,self.sigma,self.measure)

    def moments(self, rate, dt):
        finite(rate,dt)
        if dt < 0: raise ValueError('Nonnegative interval required')
        return (float(rate+(self.theta-rate)*(-np.expm1(-self.kappa*dt))),
                float(self.sigma**2*loading(2*self.kappa,dt)))

    def bond(self, time, maturity, rate):
        tau = pricing(self.measure,time,maturity,rate)
        mean = self.theta*tau+(rate-self.theta)*loading(self.kappa,tau)
        result = np.exp(-mean+.5*ou_integral_variance(self.kappa,self.sigma,tau))
        if not np.isfinite(result) or result <= 0: raise ValueError('Bond price outside numerical range')
        return float(result)

    def yield_rate(self,time,maturity,rate):
        tau = pricing(self.measure,time,maturity,rate)
        return rate if tau == 0 else -np.log(self.bond(time,maturity,rate))/tau

    def instantaneous_forward(self,time,maturity,rate):
        tau = pricing(self.measure,time,maturity,rate)
        b = loading(self.kappa,tau)
        return float(self.theta+(rate-self.theta)*np.exp(-self.kappa*tau)-.5*self.sigma**2*b*b)

    def rate_sensitivities(self,time,maturity,rate):
        price = self.bond(time,maturity,rate); b = loading(self.kappa,maturity-time)
        return {'dP_dr':-b*price,'d2P_dr2':b*b*price,'dv01_down':b*price*1e-4}

    def simulate(self,rate,times,paths,seed,method='exact'):
        grid,rng = simulation_inputs(times,paths,seed,rate)
        if method not in ('exact','euler'): raise ValueError('Use exact or euler')
        rates=np.empty((paths,len(grid))); integrals=np.zeros_like(rates);rates[:,0]=rate
        for i,dt in enumerate(np.diff(grid)):
            z1,z2=rng.standard_normal((2,paths))
            if method == 'exact':
                rates[:,i+1],increment=ou_step(self.kappa,self.theta,self.sigma,rates[:,i],dt,z1,z2)
            else:
                increment=rates[:,i]*dt
                rates[:,i+1]=rates[:,i]+self.kappa*(self.theta-rates[:,i])*dt+self.sigma*np.sqrt(dt)*z1
            integrals[:,i+1]=integrals[:,i]+increment
        return Simulation(grid,rates,integrals,self.measure,method,'exact_joint_gaussian' if method=='exact' else 'left_rectangle_biased',seed)
