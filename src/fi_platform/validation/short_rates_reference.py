"""Technical references independent of production affine formulas (not human approval)."""
import numpy as np
from scipy.integrate import solve_ivp,quad


def riccati_bond(model,kappa,theta,sigma,time,rate):
    """Solve pricing PDE Riccati ODE with independent adaptive integration."""
    if model not in ('vasicek','cir'):raise ValueError('Unsupported reference')
    def derivative(_,state):
        loga,b=state
        if model=='vasicek':return [-kappa*theta*b+.5*sigma*sigma*b*b,1-kappa*b]
        return [-kappa*theta*b,1-kappa*b-.5*sigma*sigma*b*b]
    if time==0:return 1.
    result=solve_ivp(derivative,(0,time),(0.,0.),rtol=2e-11,atol=1e-13)
    if not result.success:raise ValueError('Reference ODE failed')
    a,b=result.y[:,-1]
    return float(np.exp(a-b*rate))


def gaussian_integral_bond(kappa,theta,sigma,time,rate):
    def kernel(u):return u if kappa==0 else -np.expm1(-kappa*u)/kappa
    mean=quad(lambda s:theta+(rate-theta)*np.exp(-kappa*s),0,time,epsabs=1e-12)[0]
    variance=quad(lambda u:sigma*sigma*kernel(u)**2,0,time,epsabs=1e-12)[0]
    return float(np.exp(-mean+.5*variance))


def hull_white_pde_bond(model,start,end,rate):
    """Backward PDE coefficients using time-dependent drift, not shift pricing."""
    if end==start:return 1.
    def rhs(t,state):
        loga,b=state
        return [model.theta(t)*b-.5*model.sigma**2*b*b,model.a*b-1.]
    result=solve_ivp(rhs,(end,start),(0.,0.),rtol=1e-10,atol=1e-12,max_step=.05)
    if not result.success:raise ValueError('Hull-White PDE reference failed')
    loga,b=result.y[:,-1]
    return float(np.exp(loga-b*rate))
