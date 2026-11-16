"""Explicit Q price calibration. Successful optimization is not identification."""
import numpy as np
from scipy.optimize import least_squares
from .vasicek import Vasicek
from .cir import CIR
from .hull_white import HullWhite


def calibrate(model,instruments,prices,starts,*,rate=None,curve=None,weights=None,tolerance=1e-7):
    if model not in ('vasicek','cir','hull_white'):raise ValueError('Unsupported calibration model')
    targets=np.asarray(prices,dtype=float);inputs=np.asarray(instruments,dtype=float)
    n=2 if model=='hull_white' else 3
    if targets.ndim!=1 or len(targets)<n+1 or not np.all(np.isfinite(targets)) or np.any(targets<=0):raise ValueError('Positive finite overdetermined price vector required')
    if inputs.shape!=((len(targets),3) if model=='hull_white' else (len(targets),)) or not np.all(np.isfinite(inputs)):raise ValueError('Bond maturities or [expiry,maturity,strike] rows required')
    if model!='hull_white' and (np.any(inputs<=0) or rate is None):raise ValueError('Positive maturities and fixed initial short rate required')
    w=np.ones_like(targets) if weights is None else np.asarray(weights,dtype=float)
    if w.shape!=targets.shape or not np.all(np.isfinite(w)) or np.any(w<=0):raise ValueError('Positive finite residual weights required')
    if not np.isfinite(tolerance) or tolerance<=0:raise ValueError('Positive price acceptance tolerance required')
    low=[1e-5,1e-5] if n==2 else [1e-5,-.5 if model=='vasicek' else 1e-6,1e-5]
    high=[10.,1.] if n==2 else [10.,.5,1.]
    def predict(p):
        if model=='hull_white':
            obj=HullWhite(*p,curve,'Q')
            return np.array([obj.bond_option(*row) for row in inputs])
        obj=(Vasicek if model=='vasicek' else CIR)(*p,'Q')
        return np.array([obj.bond(0.,t,rate) for t in inputs])
    def residual(p):return (predict(p)-targets)*w
    outcomes=[];solutions=[]
    for start in starts:
        start=np.asarray(start,dtype=float)
        if start.shape!=(n,) or not np.all(np.isfinite(start)) or np.any(start<low) or np.any(start>high):raise ValueError('Calibration start outside bounds')
        fit=least_squares(residual,start,bounds=(low,high),x_scale='jac',ftol=1e-12,xtol=1e-12,gtol=1e-12,max_nfev=2000)
        raw=predict(fit.x)-targets;error=float(np.max(np.abs(raw)))
        outcomes.append({'start':start.tolist(),'optimizer_success':bool(fit.success),'message':fit.message,'parameters':fit.x.tolist(),'max_price_error':error,'evaluations':fit.nfev})
        if fit.success and np.all(np.isfinite(raw)):solutions.append(fit)
    if not solutions:return {'status':'failed','measure':'Q','starts':outcomes,'reason':'No successful finite optimization'}
    best=min(solutions,key=lambda f:np.dot(f.fun,f.fun));raw=predict(best.x)-targets
    singular=np.linalg.svd(best.jac,compute_uv=False);rank=int(np.sum(singular>singular[0]*1e-8))
    condition=float(singular[0]/singular[-1]) if singular[-1]>0 else None
    names=('a','sigma') if n==2 else ('kappa','theta','sigma')
    at_boundary=bool(np.any(best.active_mask!=0));accepted=bool(np.max(np.abs(raw))<=tolerance)
    return {'status':'completed' if accepted else 'poor_fit','measure':'Q','model_id':model,'parameters':dict(zip(names,map(float,best.x))),
            'instruments':inputs.tolist(),'observed_prices':targets.tolist(),'fitted_prices':predict(best.x).tolist(),'residuals':raw.tolist(),
            'weights':w.tolist(),'objective':'sum((weight * price_residual)^2)','bounds':[low,high],'starts':outcomes,
            'max_price_error':float(np.max(np.abs(raw))),'acceptance_tolerance':tolerance,'jacobian_rank':rank,
            'jacobian_singular_values':singular.tolist(),'jacobian_condition':condition,'at_boundary':at_boundary,
            'weak_identification':bool(rank<n or condition is None or condition>1e6 or at_boundary),
            'warnings':['Synthetic examples are not market calibration.','Fit tolerance and local Jacobian diagnostics do not establish global identification.']}
