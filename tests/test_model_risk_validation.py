from dataclasses import replace
from datetime import date, timedelta
import copy
import hashlib
import json
from pathlib import Path
import numpy as np
import pytest

from fi_platform.cli import main
from fi_platform.market_risk.metrics import empirical_tail
from fi_platform.market_risk.revaluation import FactorHistory, forecast_revaluation, rolling_revaluation_backtest
from fi_platform.pricing import ZeroCouponBond
from fi_platform.pricing.curves import DatedCurve, FlatCurve
from fi_platform.risk.portfolio import Position
from fi_platform.risk.revaluation import CurveRevaluationPricer, RateOptionPosition
from fi_platform.risk.upgrade import example_market, synthetic_history, run_request
from fi_platform.validation.derivatives_risk import (numerical_check, calibration_diagnostics, parameter_monitor,
                                                    upgrade_registry, validation_report)
from fi_platform.validation.revaluation_reference import five_point_derivatives, black_rate_reference, gaussian_rate_reference

ROOT = Path(__file__).resolve().parents[1]


def simple_pricer():
    today = date(2026, 1, 2)
    zero = ZeroCouponBond(today, today+timedelta(days=365*3), 100., 'null', 'unadjusted')
    return CurveRevaluationPricer([Position('zero', zero)], DatedCurve(today, FlatCurve(.03)), keys=[1.])


def history(pricer, n=60):
    dates = tuple(date(2024, 1, 1)+timedelta(days=i) for i in range(n))
    changes = np.random.default_rng(818).normal(0, .001, (n, len(pricer.factor_names)))
    return FactorHistory(dates, changes, pricer.factor_names, 'P', 'synthetic://test', 'synthetic')


def test_factor_forecast_reuses_loss_positive_tail_metrics():
    p = simple_pricer();h = history(p)
    report, losses = forecast_revaluation(p, h, confidences=(.9,), simulations=64, seed=9)
    expected = -100*np.exp(-.03*3)*np.expm1(-3*h.changes[:, 0])
    np.testing.assert_allclose(losses['historical'][:, 0], expected, atol=5e-14)
    empirical = empirical_tail(expected, .9)[0]
    historical = next(r for r in report['models'] if r['method'] == 'historical')
    assert historical['var'] == pytest.approx(empirical['var'], abs=1e-12)
    assert historical['expected_shortfall'] == pytest.approx(empirical['expected_shortfall'], abs=1e-12)
    again = forecast_revaluation(p, h, confidences=(.9,), simulations=64, seed=9)[1]
    np.testing.assert_array_equal(losses['monte_carlo'], again['monte_carlo'])
    assert report['scenario_measure'] == 'P' and report['valuation_measure'] == 'Q'
    assert report['live_risk_approved'] is False


def test_full_revaluation_var_exposes_option_nonlinearity_and_attribution():
    c = json.loads((ROOT/'config/model_risk/synthetic_study.json').read_text())
    today, d, p, legacy, options, models = example_market(c)
    pricer = CurveRevaluationPricer([options[0], replace(options[1], quantity=-1.)], d, p, keys=[1.], volatility_factor=True)
    h = synthetic_history(pricer, 60, 17)
    r, _ = forecast_revaluation(pricer, h, confidences=(.9,), simulations=64)
    empirical = [row for row in r['models'] if row['method'] != 'parametric']
    assert all(abs(row['es_allocation_error']) < 1e-9 for row in empirical)
    normal = next(row for row in r['models'] if row['method'] == 'parametric')
    assert abs(normal['var']-empirical[0]['var']) > .001


def test_replay_is_strictly_lagged_and_future_mutation_cannot_change_forecasts():
    p = simple_pricer();h = history(p, 30)
    first = rolling_revaluation_backtest(p, h, lookback=20, stride=2, simulations=32, confidences=(.9,))
    changes = h.changes.copy();changes[20:] += .005
    altered = replace(h, changes=changes)
    second = rolling_revaluation_backtest(p, altered, lookback=20, stride=2, simulations=32, confidences=(.9,))
    for a, b in zip(first['rows'][:3], second['rows'][:3]):
        assert a['var'] == b['var'] and a['expected_shortfall'] == b['expected_shortfall']
        assert a['realized_loss'] != b['realized_loss']
    assert all(r['training_end'] < r['date'] for r in first['rows'])
    assert all(r['transition_counts'] == [[0, 0], [0, 0]] for r in first['summaries'])
    assert all(r['christoffersen_independence'] is None for r in first['summaries'])
    assert first['forecast_count'] == 5


@pytest.mark.parametrize('bad', ['Q', 'order', 'nan', 'dates', 'duplicates', 'label', 'source', 'forecast_budget', 'seed', 'replay_budget'])
def test_factor_and_budget_rejections(bad):
    p = simple_pricer();h = history(p)
    with pytest.raises(ValueError):
        if bad == 'Q':replace(h, measure='Q')
        elif bad == 'order':forecast_revaluation(p, replace(h, factor_names=('other_rate',)))
        elif bad == 'nan':replace(h, changes=np.full_like(h.changes, np.nan))
        elif bad == 'dates':replace(h, dates=tuple(reversed(h.dates)))
        elif bad == 'duplicates':replace(h, factor_names=('rate', 'rate'), changes=np.zeros((60, 2)))
        elif bad == 'label':replace(h, data_label='live_certified')
        elif bad == 'source':replace(h, source='')
        elif bad == 'forecast_budget':forecast_revaluation(p, h, simulations=10001)
        elif bad == 'seed':forecast_revaluation(p, h, seed=-1)
        else:rolling_revaluation_backtest(p, h, lookback=59)


def test_history_is_copied_and_read_only():
    p = simple_pricer();raw = np.ones((3, 1))*.001
    h = FactorHistory(tuple(date(2024, 1, i) for i in (1, 2, 3)), raw, p.factor_names, 'P', 'synthetic://test', 'synthetic')
    raw[:] = .1
    np.testing.assert_array_equal(h.changes, np.ones((3, 1))*.001)
    with pytest.raises(ValueError):h.changes[0, 0] = .2


def test_reference_stencil_on_known_polynomial_and_invalid_domains():
    r = five_point_derivatives(lambda x:7+3*x+2*x*x+4*x**3+.5*x**4, .01)
    assert r['delta'] == pytest.approx(3., abs=1e-11)
    assert r['gamma'] == pytest.approx(4., abs=1e-9)
    with pytest.raises(ValueError):five_point_derivatives(lambda x:x, 0.)


def test_separate_rate_reference_parity_and_gaussian_option():
    c = json.loads((ROOT/'config/model_risk/synthetic_study.json').read_text())
    today, d, p, legacy, options, models = example_market(c)
    from fi_platform.pricing.rate_options import model_price
    cap, floor = options[0].instrument, options[1].instrument
    forward = (p.discount(cap.start)/p.discount(cap.end)-1)/cap.accrual
    difference = black_rate_reference(cap, d, p, .25)-black_rate_reference(floor, d, p, .25)
    assert difference == pytest.approx(cap.notional*cap.accrual*d.discount(cap.payment)*(forward-cap.strike), abs=1e-5)
    for instrument in (replace(cap, notional=1.), replace(options[-1].instrument, swap=replace(options[-1].instrument.swap, notional=1.))):
        actual = model_price(instrument, today, models['vasicek'], .03)['price']
        assert gaussian_rate_reference(instrument, today, models['vasicek'], .03) == pytest.approx(actual, abs=3e-8)
    with pytest.raises(ValueError):black_rate_reference(replace(cap, fixing=today), d, p, .25)
    with pytest.raises(ValueError):gaussian_rate_reference(replace(cap, fixing=today), today, models['vasicek'], .03)
    with pytest.raises(ValueError):black_rate_reference(legacy[0].instrument, d, p, .25)
    with pytest.raises(ValueError):gaussian_rate_reference(legacy[0].instrument, today, models['vasicek'], .03)


@pytest.mark.parametrize('name', ['vasicek', 'hull_white'])
def test_kink_split_reference_supports_state_derivatives(name):
    from fi_platform.risk.revaluation import ModelStatePricer
    c = json.loads((ROOT/'config/model_risk/synthetic_study.json').read_text())
    today, d, p, legacy, options, models = example_market(c)
    cap = replace(options[0].instrument, notional=1.);model = models[name]
    pricer = ModelStatePricer([RateOptionPosition('cap', cap)], today, model, .03)
    reference = five_point_derivatives(lambda x:gaussian_rate_reference(cap, today, model, .03+x), .0005)
    delta, gamma = pricer.derivatives()
    assert delta[0, 0] == pytest.approx(reference['delta'], abs=2e-5, rel=2e-5)
    assert gamma[0, 0, 0] == pytest.approx(reference['gamma'], abs=.015, rel=.001)
    # Also exercise the deterministic limit of the independent reference.
    deterministic = replace(model, sigma=0.)
    value = gaussian_rate_reference(cap, today, deterministic, .03)
    assert value >= 0. and np.isfinite(value)


def calibration_fixture():
    return {'measure':'Q', 'status':'completed', 'residuals':[1e-9, -1e-9, 2e-9, 0.], 'acceptance_tolerance':1e-7,
            'starts':[{'parameters':[.2, .01], 'optimizer_success':True}, {'parameters':[.21, .011], 'optimizer_success':True}],
            'weak_identification':True, 'at_boundary':False}


def test_calibration_residual_acceptance_is_separate_from_identification():
    fit = calibration_fixture();result = calibration_diagnostics(fit)
    assert result['status'] == 'accepted_research_fit' and result['weak_identification']
    assert result['residual_rmse'] == pytest.approx(np.sqrt(1.5)*1e-9)
    np.testing.assert_allclose(result['parameter_range_across_successful_starts'], [.01, .001])
    fit['residuals'][0] = .01
    assert calibration_diagnostics(fit)['status'] == 'blocked'
    assert calibration_diagnostics({'status':'failed'})['status'] == 'blocked'


def test_governance_blocks_failed_budget_and_preserves_human_approval_boundary():
    monitor = parameter_monitor({'a':.2, 'sigma':.01}, {'a':.2, 'sigma':.02})
    assert monitor['status'] == 'review_required'
    checks = [numerical_check('separate_ref', 1.01, 1., .001)]
    r = validation_report(checks, {'hull_white':calibration_fixture()}, monitor)
    assert len(r['registry']) == 8 and r['decision']['live_approved'] is False
    assert r['decision']['research_disposition'] == 'blocked_numerical_review'
    assert any(f['category'] == 'monitoring' for f in r['findings'])
    assert any(f['category'] == 'calibration' for f in r['findings'])
    assert len({c['model_id'] for c in upgrade_registry()}) == 8
    checks = [numerical_check('zero_near_reference', 1e-12, 0., 1e-10, 1e-6)]
    assert validation_report(checks, {}, monitor)['decision']['research_disposition'] == 'research_only_with_restrictions'


@pytest.mark.parametrize('bad', ['nan', 'negative_tolerance', 'budget', 'empty_monitor', 'parameter_keys', 'threshold', 'parameter_nan', 'calibration_nan'])
def test_validation_contract_rejections(bad):
    with pytest.raises(ValueError):
        if bad == 'nan':numerical_check('test', np.nan, 0., 1.)
        elif bad == 'negative_tolerance':numerical_check('test', 0., 0., -1.)
        elif bad == 'budget':numerical_check('test', 0., 0., 1., budget='global_error')
        elif bad == 'empty_monitor':parameter_monitor({}, {})
        elif bad == 'parameter_keys':parameter_monitor({'a':1.}, {'b':1.})
        elif bad == 'threshold':parameter_monitor({'a':1.}, {'a':1.}, relative_threshold=0.)
        elif bad == 'parameter_nan':parameter_monitor({'a':np.nan}, {'a':1.})
        else:
            f = calibration_fixture();f['residuals'] = [np.nan];calibration_diagnostics(f)


def test_model_risk_cli_immutable_outputs_and_provenance(tmp_path, capsys):
    config = json.loads((ROOT/'config/model_risk/synthetic_study.json').read_text())
    config.update(history_rows=40, simulations=32, lookback=20, replay_stride=10, key_tenors_years=[1., 5.])
    path = tmp_path/'config.json';path.write_text(json.dumps(config), encoding='utf-8');out = tmp_path/'study'
    assert main(['model-risk', '--request', str(path), '--output', str(out)]) == 0
    result = json.loads((out/'report.json').read_text())
    assert result['status'] == 'completed' and result['validation']['decision']['live_approved'] is False
    assert result['config_sha256'] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert len(result['cir_mc_sensitivities']) == 2
    for name, digest in result['artifact_sha256'].items():assert hashlib.sha256((out/name).read_bytes()).hexdigest() == digest
    assert main(['model-risk', '--request', str(path), '--output', str(out)]) == 1
    config['seed'] = True;path.write_text(json.dumps(config))
    with pytest.raises(ValueError):run_request(path, tmp_path/'bad')
