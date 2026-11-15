"""Numerical identities and independent simple-instrument benchmarks."""

from datetime import date
import math
from pathlib import Path

import numpy as np
import pytest

from fi_platform.curves.calibration import bootstrap_par, fit_parametric, validate_quotes
from fi_platform.curves.models import InterpolatedCurve, ParametricCurve, coupon_schedule, loadings
from fi_platform.curves.service import load_curve_inputs
from fi_platform.domain import DataError
from fi_platform.history import backfill
from fi_platform.treasury import source_url

MATURITIES = np.array([0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30])


def independent_discount(t, p):
    # Scalar textbook expression, deliberately not calling production loadings.
    tau = p[3] if len(p) == 4 else p[4]
    a = (1 - math.exp(-t / tau)) / (t / tau)
    zero = p[0] + p[1] * a + p[2] * (a - math.exp(-t / tau))
    if len(p) == 6:
        x = t / p[5]
        zero += p[3] * ((1 - math.exp(-x)) / x - math.exp(-x))
    return math.exp(-zero * t)


def independent_par(t, parameters):
    if t <= 0.5:
        df = independent_discount(t, parameters)
        return (1 / df - 1) / t
    count = int(round(t * 2))
    dfs = [independent_discount((i + 1) / 2, parameters) for i in range(count)]
    return (1 - dfs[-1]) / (0.5 * sum(dfs))


@pytest.mark.parametrize("method", ["linear", "cubic"])
def test_flat_zero_curve_analytical_identities(method):
    z = 0.04
    curve = InterpolatedCurve(MATURITIES, np.exp(-z * MATURITIES), method)
    points = np.array([0, 0.1, 0.25, 0.75, 4.3, 30])
    np.testing.assert_allclose(curve.discount(points), np.exp(-z * points), atol=1e-14)
    assert curve.discount(0) == 1
    assert curve.forward_rate(2, 7) == pytest.approx(z, abs=1e-13)
    assert curve.spot_semiannual(5) == pytest.approx(2 * math.expm1(z / 2))
    assert curve.par_yield(10) == pytest.approx(2 * math.expm1(z / 2))


def test_bootstrap_flat_par_closed_form_and_coupon_repricing():
    coupon = 0.05
    result = bootstrap_par(MATURITIES, np.full(10, coupon))
    expected = (1 + coupon / 2) ** (-2 * result.synthetic_coupon_times)
    np.testing.assert_allclose(result.discounts[1:], expected, atol=2e-15)
    assert result.discounts[0] == pytest.approx(1 / (1 + coupon * 0.25))
    for method in ("linear", "cubic"):
        curve = InterpolatedCurve(result.times, result.discounts, method)
        np.testing.assert_allclose([curve.par_yield(t) for t in MATURITIES], coupon, atol=2e-15)


def test_bootstrap_matches_independent_linear_system():
    times = np.array([0.25, 0.5, 1, 1.5, 2])
    rates = np.array([0.035, 0.037, 0.04, 0.042, 0.043])
    result = bootstrap_par(times, rates)
    # Independent cash-flow matrix: each unit-par bond has PV 1.
    coupons = rates[1:] / 2
    matrix = np.tril(np.repeat(coupons[:, None], 4, axis=1)) + np.eye(4)
    expected = np.linalg.solve(matrix, np.ones(4))
    np.testing.assert_allclose(result.discounts[1:], expected, atol=2e-15)


def test_negative_rates_allow_discount_factors_above_one():
    result = bootstrap_par(MATURITIES, np.full(10, -0.01))
    assert np.all(result.discounts > 1)
    curve = InterpolatedCurve(result.times, result.discounts)
    assert curve.forward_rate(1, 2) < 0
    assert curve.par_yield(30) == pytest.approx(-0.01)


def test_inconsistent_par_inputs_rejected():
    with pytest.raises(ValueError, match="nonpositive"):
        bootstrap_par([0.25, 0.5, 1, 30], [0.01, 0.01, 0.01, 1.0])


@pytest.mark.parametrize("time", [-0.1, 31, float("nan"), float("inf")])
def test_extrapolation_and_invalid_time_rejected(time):
    curve = InterpolatedCurve([0.5, 30], [0.98, 0.30])
    with pytest.raises(ValueError):
        curve.discount(time)


def test_forward_interval_and_zero_par_maturity_rejected():
    curve = InterpolatedCurve([0.5, 30], [0.98, 0.30])
    with pytest.raises(ValueError):
        curve.forward_rate(1, 1)
    with pytest.raises(ValueError):
        curve.forward_rate(2, 1)
    with pytest.raises(ValueError):
        curve.par_yield(0)


@pytest.mark.parametrize("times,rates", [([1, 1], [0.03, 0.04]), ([2, 1], [0.03, 0.04]),
    ([0, 1], [0.03, 0.04]), ([0.5, 1], [float("nan"), 0.04]), ([0.5, 1], [4, 5]), ([1], [0.04])])
def test_bad_quotes_rejected(times, rates):
    with pytest.raises(ValueError):
        validate_quotes(times, rates)


def test_missing_bootstrap_anchors_and_non_grid_quotes_rejected():
    with pytest.raises(ValueError, match="3M and 6M"):
        bootstrap_par([0.5, 1], [0.03, 0.04])
    with pytest.raises(ValueError, match="semiannual grid"):
        bootstrap_par([0.25, 0.5, 0.75, 1], [0.03] * 4)


def test_coupon_schedule_stub():
    times, accruals = coupon_schedule(1.25)
    np.testing.assert_allclose(times, [0.5, 1, 1.25])
    np.testing.assert_allclose(accruals, [0.5, 0.5, 0.25])


def test_stable_loading_at_zero_and_small_time():
    a, b = loadings(np.array([0, 1e-12]), 2)
    np.testing.assert_allclose(a, [1, 1], atol=1e-12)
    np.testing.assert_allclose(b, [0, 0], atol=1e-12)
    curve = ParametricCurve([0.04, -0.02, 0.03, 2])
    assert curve.zero_rate(0) == pytest.approx(0.02)
    assert curve.discount(0) == 1


@pytest.mark.parametrize("p,family", [([0.04, -0.02, 0.03, 2], "ns"),
    ([0.04, -0.02, 0.025, -0.015, 1.2, 8], "nss")])
def test_parametric_formula_and_par_quotes_against_scalar_benchmark(p, family):
    curve = ParametricCurve(p, family)
    for t in MATURITIES:
        assert curve.discount(t) == pytest.approx(independent_discount(t, p), abs=1e-14)
        assert curve.par_yield(t) == pytest.approx(independent_par(t, p), abs=1e-14)


@pytest.mark.parametrize("p,family", [([0.04, -0.02, 0.03, 2], "ns"),
    ([0.04, -0.02, 0.025, -0.015, 1.2, 8], "nss")])
def test_fit_recovers_synthetic_quote_curve(p, family):
    rates = [independent_par(t, p) for t in MATURITIES]
    result = fit_parametric(MATURITIES, rates, family)
    assert result.diagnostics["rmse_bps"] < 1e-5
    np.testing.assert_allclose(result.curve.discount(MATURITIES),
                               [independent_discount(t, p) for t in MATURITIES], atol=1e-7)


def test_nonconverged_fit_is_not_reported_as_success():
    rates = [independent_par(t, [0.04, -0.02, 0.03, 2]) for t in MATURITIES]
    with pytest.raises(ValueError, match="converged"):
        fit_parametric(MATURITIES, rates, "ns", max_evaluations=1)


def test_forward_discount_identity():
    curve = ParametricCurve([0.04, -0.02, 0.03, 2])
    forward = curve.forward_rate(2, 5)
    assert curve.discount(2) * math.exp(-forward * 3) == pytest.approx(curve.discount(5), abs=1e-14)


def test_curve_input_selection_and_missing_date(engine, tmp_path, xml_feed):
    run = backfill(engine, tmp_path, 2025, 2025,
                   fetcher=lambda year: (xml_feed([("2025-01-02", {})]), source_url(year)))
    inputs = load_curve_inputs(engine, Path(run["report_path"]), date(2025, 1, 2))
    assert inputs["times"] == list(MATURITIES)
    assert len(inputs["par_rates"]) == 10
    with pytest.raises(DataError):
        load_curve_inputs(engine, Path(run["report_path"]), date(2025, 1, 3))


def test_curve_input_missing_rate_is_rejected(engine, tmp_path, xml_feed):
    run = backfill(engine, tmp_path, 2025, 2025,
                   fetcher=lambda year: (xml_feed([("2025-01-02", {"BC_10YEAR": None})]), source_url(year)))
    with pytest.raises(DataError, match="missing/quarantined"):
        load_curve_inputs(engine, Path(run["report_path"]), date(2025, 1, 2))
