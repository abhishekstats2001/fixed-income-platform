"""Separate risk-neutral integrations, not calls to production option formulas."""
import numpy as np
from scipy.integrate import quad
from scipy.stats import norm


def lognormal_payoff_integral(forward,strike,expiry,volatility,discount_factor=1.,kind='call'):
    sign=1 if kind=='call' else -1
    if expiry==0 or volatility==0:return float(discount_factor*max(sign*(forward-strike),0.))
    v=volatility*np.sqrt(expiry)
    threshold=(np.log(strike/forward)+.5*v*v)/v
    lower,upper=(max(-12.,threshold),12.) if sign==1 else (-12.,min(12.,threshold))
    if lower>=upper:return 0.
    integral=quad(lambda z:max(sign*(forward*np.exp(-.5*v*v+v*z)-strike),0.)*norm.pdf(z),lower,upper,epsabs=1e-10,epsrel=1e-10)[0]
    return float(discount_factor*integral)


def gaussian_rate_option_integral(model,rate,expiry,payoff):
    """Integrate state density times conditional discount E[exp(-I)|r_T].

    This reference integrates Gaussian kernels independently; payoff receives the
    scalar state. It deliberately does not call model.simulate or exchange formula.
    """
    from fi_platform.short_rates import Vasicek,HullWhite
    if isinstance(model,Vasicek):
        k=model.kappa;mean=model.theta+(rate-model.theta)*np.exp(-k*expiry)
        mI=quad(lambda t:model.theta+(rate-model.theta)*np.exp(-k*t),0,expiry,epsabs=1e-12)[0]
    elif isinstance(model,HullWhite):
        k=model.a;mean=model.shift(expiry)+(rate-model.shift(0))*np.exp(-k*expiry)
        mI=quad(lambda t:model.shift(t)+(rate-model.shift(0))*np.exp(-k*t),0,expiry,epsabs=1e-11,limit=200)[0]
    else:raise ValueError('Gaussian reference supports Vasicek/Hull-White only')
    b=lambda t:t if k==0 else -np.expm1(-k*t)/k
    var=quad(lambda t:model.sigma**2*np.exp(-2*k*t),0,expiry,epsabs=1e-12)[0]
    vI=quad(lambda t:model.sigma**2*b(t)**2,0,expiry,epsabs=1e-12)[0]
    cov=quad(lambda t:model.sigma**2*np.exp(-k*t)*b(t),0,expiry,epsabs=1e-12)[0]
    if var==0:return float(np.exp(-mI)*payoff(mean))
    root=np.sqrt(var)
    def integrand(z):
        conditional_discount=np.exp(-mI-cov/root*z+.5*(vI-cov*cov/var))
        return conditional_discount*payoff(mean+root*z)*norm.pdf(z)
    return float(quad(integrand,-10,10,epsabs=2e-10,epsrel=1e-8,limit=200)[0])


def cir_discounted_payoff_pde(model,rate,expiry,payoff,grid_points=401,time_steps=800,max_rate=.5):
    """CIR backward generator on a bounded rate grid; upwind drift, central diffusion.

    Zero boundary uses the CIR inward drift. At max_rate outward transitions are
    blocked (reflecting approximation). Rannacher start then Crank-Nicolson;
    grid/time/upper-boundary sensitivity must accompany a reported reference.
    """
    from scipy.linalg import solve_banded
    from fi_platform.short_rates import CIR
    if not isinstance(model,CIR) or model.measure!='Q':raise ValueError('CIR Q reference required')
    if not 0<=rate<max_rate or expiry<=0 or type(grid_points) is not int or not 21<=grid_points<=4001 or type(time_steps) is not int or not 10<=time_steps<=8000:raise ValueError('Invalid bounded CIR PDE grid')
    grid=np.linspace(0,max_rate,grid_points);h=grid[1];dt=expiry/time_steps
    drift=model.kappa*(model.theta-grid);diffusion=.5*model.sigma**2*grid/h**2
    upper=diffusion+np.maximum(drift,0)/h;lower=diffusion+np.maximum(-drift,0)/h
    lower[0]=0.;upper[-1]=0.;diagonal=-lower-upper-grid
    values=np.array([payoff(r) for r in grid],dtype=float)
    if not np.all(np.isfinite(values)) or np.any(values<0):raise ValueError('Finite nonnegative terminal payoff required')
    def apply(v):
        result=diagonal*v;result[:-1]+=upper[:-1]*v[1:];result[1:]+=lower[1:]*v[:-1]
        return result
    def step(v,length,implicit):
        ab=np.zeros((3,grid_points));ab[1]=1-implicit*length*diagonal
        ab[0,1:]=-implicit*length*upper[:-1];ab[2,:-1]=-implicit*length*lower[1:]
        return solve_banded((1,1),ab,v+(1-implicit)*length*apply(v),check_finite=False)
    values=step(step(values,dt/2,1.),dt/2,1.)
    for _ in range(time_steps-1):values=step(values,dt,.5)
    if not np.all(np.isfinite(values)) or np.min(values)<-1e-8:raise ValueError('PDE numerical instability')
    return {'price':float(np.interp(rate,grid,values)),'grid_points':grid_points,'time_steps':time_steps,'max_rate':max_rate,
            'method':'upwind-generator Crank-Nicolson with Rannacher start','boundary':'inward CIR drift at zero; reflecting truncation at max_rate'}
