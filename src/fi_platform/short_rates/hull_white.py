"""Hull-White dr=(theta(t)-a*r)dt+sigma*dW using shifted OU dynamics."""
from dataclasses import dataclass
import numpy as np
from scipy.special import ndtr
from .contracts import (validate_model,finite,pricing,loading,ou_integral_variance,ou_step,simulation_inputs,Simulation)
from .initial_curve import SmoothDiscountCurve


@dataclass(frozen=True)
class HullWhite:
    a: float
    sigma: float
    curve: SmoothDiscountCurve
    measure: str

    def __post_init__(self):
        validate_model(self.a,0.,self.sigma,self.measure)
        if self.measure!='Q':raise ValueError('Curve-fitted Hull-White currently supports Q only')
        if not isinstance(self.curve,SmoothDiscountCurve):raise ValueError('Explicit smooth log-discount curve required')

    def shift(self,time):
        self.curve._times(time)
        return self.curve.instantaneous_forward(time)+.5*self.sigma**2*loading(self.a,time)**2

    def theta(self,time):
        return self.curve.forward_derivative(time)+self.a*self.curve.instantaneous_forward(time)+self.sigma**2*loading(2*self.a,time)

    def shift_integral(self,start,end):
        self.curve._times([start,end])
        if end<start:raise ValueError('Increasing integration limits required')
        return (np.log(self.curve.discount(start)/self.curve.discount(end))+
                .5*(ou_integral_variance(self.a,self.sigma,end)-ou_integral_variance(self.a,self.sigma,start)))

    def bond(self,time,maturity,rate):
        tau=pricing(self.measure,time,maturity,rate)
        value=np.exp(-loading(self.a,tau)*(rate-self.shift(time))-self.shift_integral(time,maturity)+.5*ou_integral_variance(self.a,self.sigma,tau))
        if not np.isfinite(value) or value<=0:raise ValueError('Bond price outside numerical range')
        return float(value)

    def moments(self,time,rate,dt):
        finite(time,rate,dt)
        if dt<0:raise ValueError('Nonnegative interval required')
        return float(self.shift(time+dt)+(rate-self.shift(time))*np.exp(-self.a*dt)),float(self.sigma**2*loading(2*self.a,dt))

    def rate_sensitivities(self,time,maturity,rate):
        price=self.bond(time,maturity,rate);b=loading(self.a,maturity-time)
        return {'dP_dr':-b*price,'d2P_dr2':b*b*price,'dv01_down':b*price*1e-4}

    def bond_option(self,expiry,maturity,strike,kind='call'):
        finite(expiry,maturity,strike)
        self.curve._times([expiry,maturity])
        if maturity<expiry or strike<=0 or kind not in ('call','put'):raise ValueError('Invalid bond option')
        p=self.curve.discount(maturity);q=strike*self.curve.discount(expiry)
        vol=self.sigma*loading(self.a,maturity-expiry)*np.sqrt(loading(2*self.a,expiry))
        sign=1 if kind=='call' else -1
        if vol==0:return float(max(sign*(p-q),0.))
        h=np.log(p/q)/vol+.5*vol
        return float(sign*(p*ndtr(sign*h)-q*ndtr(sign*(h-vol))))

    def simulate(self,rate,times,paths,seed):
        grid,rng=simulation_inputs(times,paths,seed,rate);self.curve._times(grid)
        rates=np.empty((paths,len(grid)));integrals=np.zeros_like(rates);rates[:,0]=rate
        for i,dt in enumerate(np.diff(grid)):
            z1,z2=rng.standard_normal((2,paths))
            state,inc=ou_step(self.a,0.,self.sigma,rates[:,i]-self.shift(grid[i]),dt,z1,z2)
            rates[:,i+1]=state+self.shift(grid[i+1])
            integrals[:,i+1]=integrals[:,i]+inc+self.shift_integral(grid[i],grid[i+1])
        return Simulation(grid,rates,integrals,self.measure,'exact_shifted_ou','exact_joint_gaussian',seed)
