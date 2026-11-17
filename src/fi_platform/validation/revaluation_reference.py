"""Separate payoff-integration references for Phase 3 risk challenge.

Schedules, curve inputs and validated short-rate bond functions are shared.
Production option formulas and production risk differencing are not called.
"""
from fi_platform.pricing.rate_options import Caplet, EuropeanSwaption
from fi_platform.pricing.dates import build_schedule, year_fraction
from fi_platform.pricing.swaps import price_swap
from .options_reference import lognormal_payoff_integral
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import norm
from fi_platform.short_rates import Vasicek, HullWhite


def _gaussian_kink_integral(model, rate, expiry, raw_payoff):
    """Independent Gaussian conditional-discount quadrature split at exercise.

    A price-adequate generic quadrature can miss a tiny kink contribution that
    matters after differencing. Locate the payoff root and explicitly split there.
    """
    if isinstance(model, Vasicek):
        k = model.kappa
        mean_at = lambda t:model.theta+(rate-model.theta)*np.exp(-k*t)
    elif isinstance(model, HullWhite):
        k = model.a
        mean_at = lambda t:model.shift(t)+(rate-model.shift(0))*np.exp(-k*t)
    else:raise ValueError('Gaussian reference requires Vasicek or Hull-White')
    mean = mean_at(expiry)
    mI = quad(mean_at, 0., expiry, epsabs=1e-13, epsrel=1e-12, limit=200)[0]
    b = lambda t:t if k == 0 else -np.expm1(-k*t)/k
    var = quad(lambda t:model.sigma**2*np.exp(-2*k*t), 0., expiry, epsabs=1e-14)[0]
    vI = quad(lambda t:model.sigma**2*b(t)**2, 0., expiry, epsabs=1e-14)[0]
    cov = quad(lambda t:model.sigma**2*np.exp(-k*t)*b(t), 0., expiry, epsabs=1e-14)[0]
    if var == 0:return float(np.exp(-mI)*max(raw_payoff(mean), 0.))
    sd = np.sqrt(var)
    raw_z = lambda z:raw_payoff(mean+sd*z)
    points = [brentq(raw_z, -12., 12., xtol=1e-13)] if raw_z(-12.)*raw_z(12.) < 0 else None
    def integrand(z):
        conditional_discount = np.exp(-mI-cov/sd*z+.5*(vI-cov*cov/var))
        return conditional_discount*max(raw_z(z), 0.)*norm.pdf(z)
    return float(quad(integrand, -12., 12., points=points, epsabs=1e-13, epsrel=1e-12, limit=200)[0])


def black_rate_reference(instrument, discount, projection, volatility):
    today = discount.reference_date
    if isinstance(instrument, Caplet):
        if instrument.fixing <= today:raise ValueError('Reference requires a future fixing')
        accrual = year_fraction(instrument.start, instrument.end, instrument.day_count)
        forward = (projection.discount(instrument.start)/projection.discount(instrument.end)-1)/accrual
        return instrument.notional*accrual*lognormal_payoff_integral(forward, instrument.strike,
            (instrument.fixing-today).days/365., volatility, discount.discount(instrument.payment),
            'call' if instrument.kind == 'caplet' else 'put')
    if not isinstance(instrument, EuropeanSwaption):raise ValueError('Unsupported reference instrument')
    # Reuse the validated dated swap/annuity, but integrate the option payoff.
    swap = price_swap(instrument.swap, discount, projection)
    return instrument.swap.notional*lognormal_payoff_integral(swap['fair_fixed_rate'], instrument.swap.fixed_rate,
        (instrument.expiry-today).days/365., volatility, swap['fixed_annuity'],
        'call' if instrument.swap.pay_fixed else 'put')


def gaussian_rate_reference(instrument, today, model, rate):
    time = lambda day:(day-today).days/365.
    if isinstance(instrument, Caplet):
        expiry = time(instrument.fixing);accrual = year_fraction(instrument.start, instrument.end, instrument.day_count)
        if expiry <= 0:raise ValueError('Future reference fixing required')
        sign = 1 if instrument.kind == 'caplet' else -1
        def payoff(state):
            forward = (model.bond(expiry, time(instrument.start), state)/model.bond(expiry, time(instrument.end), state)-1)/accrual
            return instrument.notional*accrual*model.bond(expiry, time(instrument.payment), state)*sign*(forward-instrument.strike)
    elif isinstance(instrument, EuropeanSwaption):
        expiry = time(instrument.expiry);swap = instrument.swap
        fixed = build_schedule(swap.schedule(True));floating = build_schedule(swap.schedule(False))
        sign = 1 if swap.pay_fixed else -1
        def payoff(state):
            float_leg = model.bond(expiry, time(floating[0].start), state)-model.bond(expiry, time(floating[-1].end), state)
            annuity = sum(year_fraction(p.start, p.end, swap.fixed_day_count)*model.bond(expiry, time(p.payment), state) for p in fixed)
            return swap.notional*sign*(float_leg-swap.fixed_rate*annuity)
    else:raise ValueError('Unsupported reference instrument')
    return _gaussian_kink_integral(model, rate, expiry, payoff)


def five_point_derivatives(value, step):
    if not 1e-7 <= step <= .05:raise ValueError('Bounded positive reference bump required')
    mm, m, z, p, pp = [value(x*step) for x in (-2, -1, 0, 1, 2)]
    return {'delta':(mm-8*m+8*p-pp)/(12*step), 'gamma':(-pp+16*p-30*z+16*m-mm)/(12*step**2)}
