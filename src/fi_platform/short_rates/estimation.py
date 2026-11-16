"""Physical-measure conditional transition MLE, with multistart diagnostics."""
import numpy as np
from scipy.optimize import minimize
from scipy.stats import ncx2


def estimate(model,rates,times,starts=None):
    rates=np.asarray(rates,dtype=float);times=np.asarray(times,dtype=float)
    if model not in ('vasicek','cir'):raise ValueError('Historical MLE supports vasicek/cir')
    if rates.ndim!=1 or rates.shape!=times.shape or len(rates)<21 or not np.all(np.isfinite(rates)) or not np.all(np.isfinite(times)) or times[0]<0 or np.any(np.diff(times)<=0):
        raise ValueError('At least 20 finite transitions on an increasing nonnegative grid required')
    if np.std(rates)<1e-10:raise ValueError('Constant data cannot identify stochastic parameters')
    if model=='cir' and np.any(rates<=0):raise ValueError('CIR MLE requires strictly positive observations; zero/rounded observations need an explicit observation model')
    x,y=rates[:-1],rates[1:];dt=np.diff(times)
    bounds=[(np.log(1e-5),np.log(20.)),((-0.5) if model=='vasicek' else 1e-6,.5),(np.log(1e-5),np.log(1.))]
    def unpack(p):return np.array([np.exp(p[0]),p[1],np.exp(p[2])])
    def objective(p):
        k,theta,sigma=unpack(p);e=np.exp(-k*dt);u=-np.expm1(-k*dt)
        if model=='vasicek':
            var=sigma*sigma*(-np.expm1(-2*k*dt))/(2*k)
            ll=-.5*(np.log(2*np.pi*var)+(y-x*e-theta*u)**2/var)
        else:
            scale=sigma*sigma*u/(4*k);df=4*k*theta/(sigma*sigma)
            ll=ncx2.logpdf(y/scale,df,x*e/scale)-np.log(scale)
        # Infinite likelihood cost explicitly rejects an undefined density candidate.
        return float(-np.mean(ll)) if np.all(np.isfinite(ll)) else float('inf')
    if starts is None:
        theta=float(np.clip(np.mean(rates),bounds[1][0]+1e-5,bounds[1][1]-1e-5))
        scale=np.sqrt(np.mean(np.diff(rates)**2/dt))
        if model=='cir':scale/=np.sqrt(np.mean(rates))
        starts=[[k,theta,float(np.clip(scale,2e-5,.8))] for k in (.1,.5,2.)]
    fits=[];solutions=[]
    for start in starts:
        p=np.asarray(start,dtype=float)
        if p.shape!=(3,) or not np.all(np.isfinite(p)) or p[0]<=0 or p[2]<=0:raise ValueError('Each start needs positive kappa/sigma and finite theta')
        z=np.array([np.log(p[0]),p[1],np.log(p[2])])
        if any(v<lo or v>hi for v,(lo,hi) in zip(z,bounds)):raise ValueError('Start outside documented estimation bounds')
        fit=minimize(objective,z,method='L-BFGS-B',bounds=bounds,options={'maxiter':1200,'ftol':1e-13,'gtol':1e-6})
        valid=bool(fit.success and np.isfinite(fit.fun))
        fits.append({'start':p.tolist(),'success':valid,'message':str(fit.message),'mean_negative_log_likelihood':float(fit.fun) if np.isfinite(fit.fun) else None,'parameters':unpack(fit.x).tolist()})
        if valid:solutions.append(fit)
    if not solutions:return {'status':'failed','measure':'P','starts':fits,'reason':'No converged finite likelihood optimum'}
    best=min(solutions,key=lambda f:f.fun);pars=unpack(best.x)
    # Observed information in transformed coordinates, then delta-method covariance.
    h=1e-4;z=best.x;f0=objective(z);H=np.empty((3,3))
    for i in range(3):
        ei=np.eye(3)[i]*h
        H[i,i]=(objective(z+ei)-2*f0+objective(z-ei))/h**2
        for j in range(i):
            ej=np.eye(3)[j]*h
            H[i,j]=H[j,i]=(objective(z+ei+ej)-objective(z+ei-ej)-objective(z-ei+ej)+objective(z-ei-ej))/(4*h*h)
    warnings=['Conditional likelihood assumes directly observed short rates; this is not a fit to Treasury 10Y yields.',
              'Asymptotic uncertainty is local, not a finite-sample recovery guarantee.']
    uncertainty=None
    near_bound=any(min(v-lo,hi-v)<1e-3 for v,(lo,hi) in zip(z,bounds))
    if np.all(np.isfinite(H)) and np.min(np.linalg.eigvalsh(H))>1e-7 and not near_bound:
        D=np.diag([pars[0],1.,pars[2]]);cov=D@np.linalg.inv(H)/len(x)@D
        se=np.sqrt(np.diag(cov));uncertainty={'standard_errors':se.tolist(),'ci95_local':np.column_stack((pars-1.96*se,pars+1.96*se)).tolist(),'method':'observed_information_delta_method'}
    else:warnings.append('Boundary or weak local information: uncertainty unavailable; do not claim identification.')
    k,theta,sigma=pars;e=np.exp(-k*dt);u=-np.expm1(-k*dt)
    var=sigma*sigma*(-np.expm1(-2*k*dt))/(2*k) if model=='vasicek' else sigma*sigma/k*(x*e*u+.5*theta*u*u)
    residuals=(y-x*e-theta*u)/np.sqrt(var)
    return {'status':'completed','measure':'P','model_id':model,'parameters':dict(zip(('kappa','theta','sigma'),map(float,pars))),
            'transitions':len(x),'starts':fits,'bounds':{'kappa':[1e-5,20.],'theta':list(bounds[1]),'sigma':[1e-5,1.]},
            'negative_log_likelihood':float(best.fun*len(x)),'uncertainty':uncertainty,'at_boundary':near_bound,
            'standardized_residuals':residuals.tolist(),'residual_mean':float(np.mean(residuals)),'residual_std':float(np.std(residuals,ddof=1)),
            'feller':bool(2*k*theta>=sigma*sigma) if model=='cir' else None,'warnings':warnings}
