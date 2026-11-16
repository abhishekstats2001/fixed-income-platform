"""Shared numerical domains and bounded, reproducible research simulations."""
from dataclasses import dataclass
import numpy as np


def finite(*values):
    if any(isinstance(x, (bool, np.bool_)) for x in values) or not np.all(np.isfinite(values)):
        raise ValueError('Expected finite real numbers, not booleans')


def validate_model(kappa, theta, sigma, measure):
    finite(kappa, theta, sigma)
    if kappa < 0 or sigma < 0 or measure not in ('P', 'Q'):
        raise ValueError('Nonnegative mean reversion/volatility and explicit P or Q required')


def pricing(measure, time, maturity, rate):
    finite(time, maturity, rate)
    if measure != 'Q':
        raise ValueError('Pricing requires explicit risk-neutral Q parameters')
    if time < 0 or maturity < time:
        raise ValueError('Require 0 <= time <= maturity')
    return maturity - time


def simulation_inputs(times, paths, seed, rate):
    grid = np.array(times, dtype=float, copy=True)
    finite(rate)
    if grid.ndim != 1 or len(grid) < 2 or grid[0] != 0 or not np.all(np.isfinite(grid)) or np.any(np.diff(grid) <= 0):
        raise ValueError('Finite strictly increasing grid starting at zero required')
    if type(paths) is not int or paths < 2 or paths * len(grid) > 5_000_000:
        raise ValueError('At least two paths; maximum 5 million path/grid cells')
    if type(seed) is not int or not 0 <= seed < 2**63:
        raise ValueError('Explicit integer seed in [0, 2**63) required')
    return grid, np.random.Generator(np.random.PCG64(seed))


def loading(kappa, time):
    """B(k,t)=(1-exp(-k*t))/k, including k=0."""
    return time if kappa == 0 else -np.expm1(-kappa*time)/kappa


def ou_integral_variance(kappa, sigma, time):
    """sigma^2 integral_0^t B(k,u)^2 du; stable at k*t near zero."""
    if time == 0 or sigma == 0:
        return 0.
    if kappa*time < .1:
        # Integrate a smooth bounded kernel, avoiding subtraction of three large terms.
        nodes, weights = _GL
        values = loading(kappa, (nodes+1)*time/2)
        return float(sigma**2*time/2*np.dot(weights, values*values))
    return float(sigma**2/kappa**2*(time-2*loading(kappa,time)+loading(2*kappa,time)))


_GL = np.polynomial.legendre.leggauss(24)


def ou_step(kappa, theta, sigma, state, dt, z1, z2):
    """Joint exact state and integrated-rate draw using two independent normals."""
    b = loading(kappa, dt)
    variance = sigma**2*loading(2*kappa, dt)
    integral_variance = ou_integral_variance(kappa, sigma, dt)
    covariance = .5*sigma**2*b*b
    next_mean = state + (theta-state)*(-np.expm1(-kappa*dt))
    integral_mean = theta*dt+(state-theta)*b
    if variance == 0:
        return next_mean, integral_mean
    root = np.sqrt(variance)
    conditional = integral_variance-covariance**2/variance
    if conditional < -1e-12*integral_variance:
        raise ValueError('Invalid joint OU covariance')
    return next_mean+root*z1, integral_mean+covariance/root*z1+np.sqrt(max(0.,conditional))*z2


@dataclass(frozen=True)
class Simulation:
    times: np.ndarray
    rates: np.ndarray
    integrals: np.ndarray
    measure: str
    method: str
    integration: str
    seed: int

    def discount_summary(self):
        if self.measure != 'Q':
            raise ValueError('Physical simulations cannot be presented as pricing estimates')
        values = np.exp(-self.integrals[:,-1])
        if not np.all(np.isfinite(values)) or np.any(values <= 0):
            raise ValueError('Discount overflow/underflow; reduce numerical domain')
        mean = float(np.mean(values)); se = float(np.std(values,ddof=1)/np.sqrt(len(values)))
        return {'price':mean,'standard_error':se,'ci95':[mean-1.959963984540054*se,mean+1.959963984540054*se],
                'paths':len(values),'integration':self.integration,
                'sampling_interval_excludes_discretization_bias':True}
