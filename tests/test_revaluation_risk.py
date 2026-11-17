from dataclasses import replace
from datetime import date, timedelta
import json
from pathlib import Path
import numpy as np
import pytest

from fi_platform.market_risk.pricing import ScenarioPricer
from fi_platform.pricing import ZeroCouponBond
from fi_platform.pricing.curves import DatedCurve, FlatCurve
from fi_platform.pricing.rate_options import Caplet, caplet_black, model_price
from fi_platform.risk.portfolio import Position, portfolio_risk
from fi_platform.risk.revaluation import (RateOptionPosition, CurveRevaluationPricer, ModelStatePricer,
                                          HullWhiteCurvePricer, SmoothZeroShock, revaluation_risk)
from fi_platform.risk.upgrade import example_market
from fi_platform.short_rates import CIR, Vasicek, HullWhite
from fi_platform.validation.options_reference import lognormal_payoff_integral

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def market():
    config = json.loads((ROOT/'config/model_risk/synthetic_study.json').read_text())
    return config, example_market(config)


@pytest.mark.parametrize('channel', ['joint', 'discount', 'projection'])
def test_generic_adapter_reconciles_legacy_compiler_and_m4(channel, market):
    c, (today, d, p, legacy, options, models) = market
    keys = c['key_tenors_years'];slow = CurveRevaluationPricer(legacy, d, p, keys=keys, channel=channel)
    fast = ScenarioPricer(legacy, d, p, keys=keys, channel=channel)
    moves = np.random.default_rng(93).normal(0, .004, (35, len(keys)))
    np.testing.assert_allclose(slow.pnl(moves), fast.pnl(moves), rtol=2e-10, atol=1e-7)
    np.testing.assert_allclose(slow.base_values, fast.base_values, rtol=1e-13)
    np.testing.assert_allclose(slow.position_delta*1e-4, fast.position_delta*1e-4, atol=.001, rtol=2e-6)
    old = portfolio_risk(legacy, d, p, keys=keys)
    np.testing.assert_allclose(-slow.position_delta.sum(axis=0)*1e-4,
                               [r['dv01'] for r in old['channels'][channel]['key_rates']], atol=1e-7)
    np.testing.assert_array_equal(slow.pnl(np.zeros((1, len(keys)))), np.zeros((1, 3)))


def test_caplet_full_revaluation_against_separate_payoff_integration(market):
    c, (today, d, p, legacy, options, models) = market
    cap = options[0];pricer = CurveRevaluationPricer([cap], d, p, keys=[1.], volatility_factor=True)
    instrument = cap.instrument
    for dr, dv in [(0., 0.), (.002, .03), (-.002, -.02)]:
        dd = DatedCurve(today, FlatCurve(c['discount_rate']+dr));pp = DatedCurve(today, FlatCurve(c['projection_rate']+dr))
        f = (pp.discount(instrument.start)/pp.discount(instrument.end)-1)/instrument.accrual
        expected = instrument.notional*instrument.accrual*lognormal_payoff_integral(f, instrument.strike,
                    (instrument.fixing-today).days/365, cap.volatility+dv, dd.discount(instrument.payment))
        assert pricer.values([dr, dv])[0] == pytest.approx(expected, abs=1e-5)
    direct_vega = caplet_black(instrument, d, cap.volatility, p)['vega']
    assert pricer.position_delta[0, 1] == pytest.approx(direct_vega, rel=5e-6)


def test_signed_option_hedge_hessian_and_taylor_error(market):
    c, (today, d, p, legacy, options, models) = market
    a = options[0];b = replace(a, name='short', quantity=-1.)
    hedge = CurveRevaluationPricer([a, b], d, p, keys=[1., 5.], volatility_factor=True)
    np.testing.assert_allclose(hedge.pnl([[.001, -.002, .02]]).sum(axis=1), 0., atol=1e-12)
    pricer = CurveRevaluationPricer([a], d, p, keys=[1.], volatility_factor=True)
    r = revaluation_risk(pricer, [{'name':'small', 'shocks':[.0001, .001]}])
    h = np.array(r['hessian_per_decimal_factors'])
    np.testing.assert_allclose(h, h.T, atol=0.)
    assert abs(h[0, 1]) > 1
    assert abs(r['scenarios'][0]['quadratic_error']) < abs(r['scenarios'][0]['linear_error'])
    assert r['vega_per_vol_point'] > 0 and r['live_risk_approved'] is False
    assert len(r['bump_ladder']) == 4


@pytest.mark.parametrize('channel', ['joint', 'discount', 'projection'])
def test_cap_floor_parity_through_scenarios_and_signed_quantity(channel, market):
    c, (today, d, p, legacy, options, models) = market
    a = options[0];floor = replace(a, name='floor', instrument=replace(a.instrument, kind='floorlet'), quantity=-1.)
    pricer = CurveRevaluationPricer([a, floor], d, p, keys=[1.], channel=channel)
    for move in [-.003, 0., .003]:
        dd = DatedCurve(today, FlatCurve(c['discount_rate']+(move if channel != 'projection' else 0)))
        pp = DatedCurve(today, FlatCurve(c['projection_rate']+(move if channel != 'discount' else 0)))
        i = a.instrument;f = (pp.discount(i.start)/pp.discount(i.end)-1)/i.accrual
        expected = i.notional*i.accrual*dd.discount(i.payment)*(f-i.strike)
        assert pricer.values([move]).sum() == pytest.approx(expected, abs=1e-9)


def test_known_fixing_and_expired_caplet_keep_lifecycle(market):
    c, (today, d, p, legacy, options, models) = market
    i = replace(options[0].instrument, fixing=today, start=today+timedelta(days=2))
    with pytest.raises(ValueError, match='fixing'):
        CurveRevaluationPricer([replace(options[0], instrument=i)], d, p, keys=[1.])
    known = replace(options[0], instrument=i, fixings={today:.045})
    pricer = CurveRevaluationPricer([known], d, p, keys=[1.], volatility_factor=True)
    assert pricer.position_delta[0, 1] == 0.
    assert pricer.values([0, .05])[0] == pytest.approx(i.notional*i.accrual*d.discount(i.payment)*.01)
    old = Caplet(today-timedelta(days=400), today-timedelta(days=398), today-timedelta(days=30), today-timedelta(days=30), .03)
    expired = CurveRevaluationPricer([RateOptionPosition('expired', old, volatility=.2)], d, p, keys=[1.])
    assert expired.base_values[0] == 0.


@pytest.mark.parametrize('which', ['vasicek', 'cir', 'hull_white'])
def test_model_state_bond_risk_against_affine_derivatives(which, market):
    c, (today, d, p, legacy, options, models) = market
    model = models[which];bond = ZeroCouponBond(today, today+timedelta(days=365*5), 100.)
    pricer = ModelStatePricer([Position('zero', bond)], today, model, .03)
    maturity = (bond.cashflows()[0].payment-today).days/365.
    analytic = model.rate_sensitivities(0, maturity, .03)
    delta, gamma = pricer.derivatives()
    assert pricer.base_values[0] == pytest.approx(100*model.bond(0, maturity, .03))
    assert delta[0, 0] == pytest.approx(100*analytic['dP_dr'], rel=2e-7)
    assert gamma[0, 0, 0] == pytest.approx(100*analytic['d2P_dr2'], rel=1e-6)


def test_hw_curve_refit_is_distinct_from_frozen_shift_state(market):
    c, (today, d, p, legacy, options, models) = market
    model = models['hull_white'];keys = [.5, 1., 3., 10.]
    zero = Position('zero', ZeroCouponBond(today, today+timedelta(days=365*5), 100.))
    curve = HullWhiteCurvePricer([zero], today, model, keys=keys)
    state = ModelStatePricer([zero], today, model, model.shift(0))
    shocked = curve.values([.002]*len(keys))[0]
    maturity = (zero.instrument.cashflows()[0].payment-today).days/365.
    assert shocked == pytest.approx(100*np.exp(-(.03+.002)*maturity), abs=1e-10)
    assert abs(shocked-state.values([.002])[0]) > .1
    caps = [replace(options[0], volatility=None)]
    refit = HullWhiteCurvePricer(caps, today, model, keys=keys)
    assert refit.base_values[0] == pytest.approx(model_price(caps[0].instrument, today, model, model.shift(0))['price'])
    assert 'freeze' in refit.policy


def test_smooth_shock_forwards_match_discount_derivatives_and_key_nodes(market):
    c, (today, d, p, legacy, options, models) = market
    base = models['hull_white'].curve;keys = [.5, 1., 3., 10.];moves = [.001, -.001, .002, 0.]
    curve = SmoothZeroShock(base, keys, moves)
    np.testing.assert_allclose(np.asarray(curve.zero_rate(keys))-base.zero_rate(keys), moves, atol=1e-15)
    for t in [.2, .5, .9, 1., 2., 3., 8., 12.]:
        h = 1e-5
        f = -(np.log(curve.discount(t+h))-np.log(curve.discount(t-h)))/(2*h)
        fd = (curve.instantaneous_forward(t+h)-curve.instantaneous_forward(t-h))/(2*h)
        assert curve.instantaneous_forward(t) == pytest.approx(f, abs=2e-10)
        # f is C1, not C2 at spline knots. The leading symmetric FD error is
        # h/4 times the jump in f'' = 3*s'' + t*s'''; retain that explicit budget.
        jump = t*(curve.shock_spline(t+1e-8, 3)-curve.shock_spline(t-1e-8, 3)) if t in keys else 0.
        assert curve.forward_derivative(t) == pytest.approx(fd, abs=abs(jump)*h/4+5e-10)
    assert curve.discount(0.) == 1.
    with pytest.raises(ValueError):curve.discount(31.)


@pytest.mark.parametrize('case', ['mixed_currency', 'duplicate', 'missing_vol', 'negative_vol', 'past_settlement', 'invalid_shape', 'nan', 'vol_domain', 'bad_channel', 'large_batch', 'bad_bump'])
def test_revaluation_rejections(case, market):
    c, (today, d, p, legacy, options, models) = market
    def run():
        if case == 'mixed_currency':return CurveRevaluationPricer([options[0], replace(options[1], currency='EUR')], d, p, keys=[1.])
        if case == 'duplicate':return CurveRevaluationPricer([options[0], options[0]], d, p, keys=[1.])
        if case == 'missing_vol':return CurveRevaluationPricer([replace(options[0], volatility=None)], d, p, keys=[1.])
        if case == 'negative_vol':return replace(options[0], volatility=-.1)
        if case == 'past_settlement':return CurveRevaluationPricer([replace(legacy[0], settlement=date(2020, 1, 1))], d, p, keys=[1.])
        if case == 'bad_channel':return CurveRevaluationPricer(legacy, d, p, keys=[1.], channel='mystery')
        pricer = CurveRevaluationPricer([options[0]], d, p, keys=[1.], volatility_factor=True)
        if case == 'invalid_shape':return pricer.pnl([[.01]])
        if case == 'nan':return pricer.values([np.nan, 0.])
        if case == 'vol_domain':return pricer.pnl([[0., -.3]])
        if case == 'large_batch':return pricer.pnl(np.zeros((20001, 2)))
        if case == 'bad_bump':return pricer.derivatives([0., .01])
    with pytest.raises(ValueError):run()


def test_model_support_measure_and_boundary_gates(market):
    c, (today, d, p, legacy, options, models) = market
    with pytest.raises(ValueError, match='risk-neutral'):ModelStatePricer(legacy, today, Vasicek(.4, .04, .01, 'P'), .03)
    with pytest.raises(ValueError, match='excluded'):ModelStatePricer([replace(options[0], volatility=None)], today, models['cir'], .03)
    with pytest.raises(ValueError, match='Black quote'):ModelStatePricer([options[0]], today, models['vasicek'], .03)
    with pytest.raises(ValueError):ModelStatePricer(legacy, today, models['cir'], 0.)
    with pytest.raises(ValueError):HullWhiteCurvePricer(legacy, today, models['hull_white'], keys=[1.], policy='recalibrate_options')
    with pytest.raises(ValueError):HullWhiteCurvePricer(legacy, today, models['hull_white'], keys=[40.])
    with pytest.raises(ValueError):CurveRevaluationPricer(legacy, d, p, keys=[1.], volatility_factor=True)


def test_stress_names_and_factor_budget_rejected(market):
    c, (today, d, p, legacy, options, models) = market
    pricer = CurveRevaluationPricer([options[0]], d, p, keys=[1.])
    with pytest.raises(ValueError):revaluation_risk(pricer, [{'name':'x', 'shocks':[0.]}, {'name':'x', 'shocks':[.01]}])
    with pytest.raises(ValueError):CurveRevaluationPricer(legacy, d, p, keys=np.arange(1., 15.))
