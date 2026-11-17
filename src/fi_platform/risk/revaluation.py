"""Bounded frozen-date revaluation of cash instruments and European rate options.

This adapter deliberately does not extend the exponential cash-flow compiler.
All shocks are additive decimal inputs; curves, model states and volatility have
different contracts. No Monte Carlo valuation noise is admitted into VaR ranks.
"""
from dataclasses import dataclass
from datetime import date
from math import isfinite
import hashlib

import numpy as np
from scipy.interpolate import CubicSpline

from fi_platform.curves.models import scalar_or_array
from fi_platform.pricing.curves import DatedCurve
from fi_platform.pricing.rate_options import Caplet, EuropeanSwaption, caplet_black, swaption_black, model_price
from fi_platform.short_rates import Vasicek, CIR, HullWhite
from fi_platform.short_rates.initial_curve import SmoothDiscountCurve, ModelCurve
from .portfolio import Position, position_value, shifted_market
from .shocks import BP, keys_array


@dataclass(frozen=True)
class RateOptionPosition:
    name: str
    instrument: Caplet | EuropeanSwaption
    quantity: float = 1.
    currency: str = 'USD'
    volatility: float | None = None
    fixings: dict[date, float] | None = None

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError('Position name required')
        if not isinstance(self.instrument, (Caplet, EuropeanSwaption)):
            raise ValueError('Only dated caplet/floorlet and European swaption supported')
        if isinstance(self.quantity, bool) or not isfinite(self.quantity):
            raise ValueError('Finite signed quantity required')
        if not isinstance(self.currency, str) or len(self.currency) != 3 or not self.currency.isalpha() or not self.currency.isupper():
            raise ValueError('Three-letter uppercase currency required')
        if self.volatility is not None and (isinstance(self.volatility, bool) or not isfinite(self.volatility) or self.volatility < 0):
            raise ValueError('Nonnegative decimal Black volatility required')
        if self.fixings and (not isinstance(self.instrument, Caplet) or
                             any(type(k) is not date or not isfinite(v) for k, v in self.fixings.items())):
            raise ValueError('Finite dated caplet fixings required')


class _Revaluation:
    """Internal common interface consumed by the existing market-risk models."""
    def _initialize(self, positions, today, factors, bumps):
        self.positions = tuple(positions)
        if not 1 <= len(self.positions) <= 50 or any(not isinstance(p, (Position, RateOptionPosition)) for p in self.positions):
            raise ValueError('Need 1..50 supported positions')
        self.names = [p.name for p in self.positions]
        if len(set(self.names)) != len(self.names) or len({p.currency for p in self.positions}) != 1:
            raise ValueError('Unique names and a single currency required')
        if type(today) is not date:
            raise ValueError('Explicit valuation date required')
        self.currency = self.positions[0].currency
        self.valuation_date = today
        self.factor_names = tuple(factors)
        self.bumps = np.array(bumps, dtype=float)
        self.base_values = self.values(np.zeros(len(self.factor_names)))
        self.position_delta = self.derivatives(self.bumps, hessian=False)[0]

    def _shock(self, shock):
        value = np.asarray(shock, dtype=float)
        if value.shape != (len(self.factor_names),) or not np.isfinite(value).all():
            raise ValueError('Finite shock vector must match named decimal factors')
        return value

    def values(self, shock):
        result = np.asarray(self._values(self._shock(shock)), dtype=float)
        if result.shape != (len(self.positions),) or not np.isfinite(result).all():
            raise ValueError('Nonfinite or malformed scenario valuation')
        return result

    def pnl(self, shocks):
        x = np.asarray(shocks, dtype=float)
        if x.ndim != 2 or x.shape[1] != len(self.factor_names) or not 1 <= len(x) <= 20000 or not np.isfinite(x).all():
            raise ValueError('Need 1..20000 finite scenario rows matching factor order')
        if len(x) * len(self.positions) > 200000:
            raise ValueError('Maximum 200000 instrument/scenario valuations per call')
        # Reject the entire request on domain failure. Never drop or clip a draw.
        return np.array([self.values(row) - self.base_values for row in x])

    def losses(self, shocks):
        return -self.pnl(shocks)

    def derivatives(self, bumps=None, *, hessian=True):
        h = self.bumps if bumps is None else np.asarray(bumps, dtype=float)
        n = len(self.factor_names)
        if h.shape != (n,) or not np.isfinite(h).all() or np.any(h < 1e-7) or np.any(h > .05):
            raise ValueError('Each central bump must be in [1e-7,.05] decimal units')
        zero = np.zeros(n);base = self.values(zero);directions = np.diag(h)
        delta = np.empty((len(self.positions), n))
        gamma = np.zeros((len(self.positions), n, n))
        for i, e in enumerate(directions):
            up, down = self.values(e), self.values(-e)
            delta[:, i] = (up - down) / (2 * h[i])
            gamma[:, i, i] = (up - 2 * base + down) / h[i]**2
            if hessian:
                for j in range(i):
                    f = directions[j]
                    cross = (self.values(e+f)-self.values(e-f)-self.values(-e+f)+self.values(-e-f))/(4*h[i]*h[j])
                    gamma[:, i, j] = gamma[:, j, i] = cross
        return delta, gamma


class CurveRevaluationPricer(_Revaluation):
    """M4 piecewise-linear continuous-zero hats; optional common Black vol bump."""
    def __init__(self, positions, discount, projection=None, *, keys, channel='joint', volatility_factor=False):
        self.keys = keys_array(keys)
        if len(self.keys) > 12 or type(volatility_factor) is not bool:
            raise ValueError('At most 12 curve keys; explicit boolean volatility_factor')
        self.discount, self.projection = discount, projection or discount
        self.channel, self.volatility_factor = channel, volatility_factor
        shifted_market(discount, self.projection, self.keys, np.zeros(len(self.keys)), channel)
        positions = tuple(positions)
        if any(isinstance(p, RateOptionPosition) and p.volatility is None for p in positions):
            raise ValueError('Black rate options require an explicit volatility')
        if volatility_factor and not any(isinstance(p, RateOptionPosition) for p in positions):
            raise ValueError('Volatility factor requires at least one option')
        names = [f'{channel}_zero_{t:g}y' for t in self.keys]
        if volatility_factor:names.append('black_volatility')
        self.policy = 'Additive continuous-zero hat shocks; Black vol frozen except explicit common additive vol factor; no quote recalibration.'
        self._initialize(positions, discount.reference_date, names, [BP]*len(self.keys)+([.001] if volatility_factor else []))

    def _values(self, shock):
        d, p = shifted_market(self.discount, self.projection, self.keys, shock[:len(self.keys)]/BP, self.channel)
        result = []
        for position in self.positions:
            if isinstance(position, Position):
                result.append(position_value(position, d, p))
            else:
                vol = position.volatility + (shock[-1] if self.volatility_factor else 0.)
                if isinstance(position.instrument, Caplet):
                    value = caplet_black(position.instrument, d, vol, p, position.fixings)['price']
                else:value = swaption_black(position.instrument, d, vol, p)['price']
                result.append(position.quantity * value)
        return result


class SmoothZeroShock(SmoothDiscountCurve):
    """C2 cubic zero-node shock on a smooth curve; NOT M4 linear hat risk.

    Constant endpoint shock nodes at zero and the curve horizon; natural cubic
    interpolation in zero shocks. Overshoot is retained and disclosed.
    """
    def __init__(self, base, keys, shifts):
        if not isinstance(base, SmoothDiscountCurve):
            raise ValueError('Smooth initial curve required')
        keys = keys_array(keys);moves = np.asarray(shifts, dtype=float)
        if keys[-1] > base.max_time or moves.shape != keys.shape or not np.isfinite(moves).all():
            raise ValueError('Finite smooth shocks within initial-curve horizon required')
        self.base, self.max_time = base, base.max_time
        times = np.r_[0., keys];values = np.r_[moves[0], moves]
        if keys[-1] < self.max_time:
            times = np.r_[times, self.max_time];values = np.r_[values, moves[-1]]
        self.shock_spline = CubicSpline(times, values, bc_type='natural', extrapolate=False)
        self.label = base.label + '; natural cubic zero-node shock'
        self.identity = hashlib.sha256((base.identity+repr(times.tolist())+repr(values.tolist())).encode()).hexdigest()

    def zero_rate(self, time):
        t = self._times(time)
        return scalar_or_array(np.asarray(self.base.zero_rate(t)) + self.shock_spline(t))

    def discount(self, time):
        t = self._times(time);value = np.asarray(self.base.discount(t))*np.exp(-t*self.shock_spline(t))
        if not np.isfinite(value).all() or np.any(value <= 0):raise ValueError('Smooth discount shock overflow')
        return scalar_or_array(value)

    def instantaneous_forward(self, time):
        t = self._times(time)
        return scalar_or_array(np.asarray(self.base.instantaneous_forward(t))+self.shock_spline(t)+t*self.shock_spline(t, 1))

    def forward_derivative(self, time):
        t = self._times(time)
        return scalar_or_array(np.asarray(self.base.forward_derivative(t))+2*self.shock_spline(t, 1)+t*self.shock_spline(t, 2))


def _model_values(positions, today, model, rate, horizon):
    curve = DatedCurve(today, ModelCurve(model, rate, horizon), 'single Q model curve')
    result = []
    for position in positions:
        if isinstance(position, Position):result.append(position_value(position, curve, curve))
        else:
            if position.volatility is not None:raise ValueError('Model option valuation does not take a Black quote volatility')
            # CIR MC is a separate uncertainty diagnostic, not noise-free scenario P&L.
            if isinstance(model, CIR):raise ValueError('CIR option MC is excluded from deterministic portfolio/VaR; use model_mc_sensitivity')
            result.append(position.quantity*model_price(position.instrument, today, model, rate, fixings=position.fixings)['price'])
    return result


class HullWhiteCurvePricer(_Revaluation):
    """Refit HW deterministic shift after every smooth curve shock; freeze a/sigma."""
    def __init__(self, positions, today, model, *, keys, policy='refit_curve_freeze_parameters'):
        if not isinstance(model, HullWhite) or policy != 'refit_curve_freeze_parameters':
            raise ValueError('HW curve risk supports refit_curve_freeze_parameters only; no option-quote recalibration')
        self.model, self.keys = model, keys_array(keys)
        if len(self.keys) > 12:raise ValueError('At most 12 curve keys')
        SmoothZeroShock(model.curve, self.keys, np.zeros(len(self.keys)))
        self.policy = 'Natural cubic zero-node shocks; refit deterministic HW shift and initial r=f(0); freeze a/sigma. Not option-quote recalibration or linear-hat key risk.'
        self._initialize(positions, today, [f'hw_cubic_zero_{t:g}y' for t in self.keys], [BP]*len(self.keys))

    def _values(self, shock):
        curve = SmoothZeroShock(self.model.curve, self.keys, shock)
        model = HullWhite(self.model.a, self.model.sigma, curve, 'Q')
        return _model_values(self.positions, self.valuation_date, model, model.shift(0), curve.max_time)


class ModelStatePricer(_Revaluation):
    """Initial-short-rate shocks, with Q parameters and the HW shift frozen."""
    def __init__(self, positions, today, model, rate, *, horizon=30.):
        if not isinstance(model, (Vasicek, CIR, HullWhite)) or model.measure != 'Q':
            raise ValueError('Phase 1 risk-neutral pricing model required')
        ModelCurve(model, rate, horizon)
        self.model, self.rate, self.horizon = model, rate, horizon
        self.policy = 'Initial short-rate state shock; Q parameters and HW deterministic shift frozen. This is not a parallel market-curve shift.'
        self._initialize(positions, today, ['initial_short_rate'], [BP])

    def _values(self, shock):
        return _model_values(self.positions, self.valuation_date, self.model, self.rate+shock[0], self.horizon)


def revaluation_risk(pricer, scenarios=()):
    """Full cross-factor Hessian, bump ladder and exact/approximate stress P&L."""
    delta, gamma = pricer.derivatives()
    total_delta, total_gamma = delta.sum(axis=0), gamma.sum(axis=0)
    ladder = []
    for scale in (4., 2., 1., .5):
        d, g = pricer.derivatives(pricer.bumps*scale, hessian=False)
        ladder.append({'scale':scale, 'bumps':(pricer.bumps*scale).tolist(), 'delta':d.sum(axis=0).tolist(),
                       'diagonal_gamma':np.diag(g.sum(axis=0)).tolist()})
    rows = [];names = set()
    for item in scenarios:
        if set(item) != {'name', 'shocks'} or not isinstance(item['name'], str) or not item['name'].strip() or item['name'] in names:
            raise ValueError('Stress scenarios need unique names and explicit shocks')
        names.add(item['name']);x = pricer._shock(item['shocks']);pnl = pricer.pnl(x[None, :])[0]
        linear = float(total_delta@x);quadratic = linear+.5*float(x@total_gamma@x)
        rows.append({'name':item['name'], 'shocks':x.tolist(), 'exact_pnl':float(pnl.sum()),
                     'linear_pnl':linear, 'quadratic_pnl':quadratic, 'position_pnl':dict(zip(pricer.names, map(float, pnl))),
                     'linear_error':linear-float(pnl.sum()), 'quadratic_error':quadratic-float(pnl.sum())})
    positions = []
    for i, name in enumerate(pricer.names):
        positions.append({'name':name, 'base_value':float(pricer.base_values[i]), 'delta':delta[i].tolist(), 'hessian':gamma[i].tolist()})
    return {'valuation_date':str(pricer.valuation_date), 'currency':pricer.currency, 'factor_names':list(pricer.factor_names),
            'base_value':float(pricer.base_values.sum()), 'gross_absolute_value':float(np.abs(pricer.base_values).sum()),
            'delta_per_decimal_factor':total_delta.tolist(), 'hessian_per_decimal_factors':total_gamma.tolist(),
            'rate_dv01_down':{name:float(-total_delta[i]*BP) for i, name in enumerate(pricer.factor_names) if name != 'black_volatility'},
            'vega_per_vol_point':float(total_delta[-1]*.01) if pricer.factor_names[-1] == 'black_volatility' else None,
            'positions':positions, 'bump_ladder':ladder, 'scenarios':rows, 'policy':pricer.policy,
            'limitations':['Frozen valuation date; no theta/carry/settlement or trading P&L.',
                           'Finite-difference truncation/roundoff and interpolation/model risk remain.',
                           'Full repricing is primary; Taylor approximations can fail for large shocks or payoff kinks.'],
            'live_risk_approved':False}
