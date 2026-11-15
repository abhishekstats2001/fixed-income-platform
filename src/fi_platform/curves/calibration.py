"""Synthetic par bootstrap and direct NS/NSS par-quote calibration."""

from dataclasses import dataclass
import numpy as np
from scipy.optimize import least_squares

from fi_platform.curves.models import ParametricCurve, coupon_schedule, loadings


def validate_quotes(times, rates) -> tuple[np.ndarray, np.ndarray]:
    times, rates = np.asarray(times, dtype=float), np.asarray(rates, dtype=float)
    if times.ndim != 1 or times.shape != rates.shape or len(times) < 2:
        raise ValueError("At least two paired par-yield quotes are required")
    if np.any(~np.isfinite(times)) or np.any(~np.isfinite(rates)):
        raise ValueError("Quotes must be finite; missing data must be resolved explicitly")
    if np.any(times <= 0) or np.any(np.diff(times) <= 0):
        raise ValueError("Maturities must be positive, unique and strictly increasing")
    if np.any(np.abs(rates) > 1):
        raise ValueError("Rates must be decimal, with absolute value <= 1 in this research module")
    return times, rates


@dataclass(frozen=True)
class BootstrapResult:
    times: np.ndarray
    discounts: np.ndarray
    synthetic_coupon_times: np.ndarray
    synthetic_par_rates: np.ndarray


def bootstrap_par(times, rates) -> BootstrapResult:
    """Construct idealised par instruments; do not claim actual Treasury repricing.

    Sparse par quotes are linearly filled on a semiannual maturity grid. The 3M
    quote is a separate single-payment instrument. All coupons use idealised year
    fractions; semiannual instruments have coupon = par_rate / 2 and unit par.
    """
    times, rates = validate_quotes(times, rates)
    if not np.isclose(times[0], 0.25) or not np.any(np.isclose(times, 0.5)):
        raise ValueError("Bootstrap requires explicit 3M and 6M anchor quotes")
    if not np.isclose(times[-1] * 2, round(times[-1] * 2)) or times[-1] < 1:
        raise ValueError("Last maturity must be >= 1Y and a multiple of half a year")
    if any(not np.isclose(t * 2, round(t * 2)) for t in times[1:]):
        raise ValueError("Quoted maturities beyond 3M must lie on the semiannual grid")
    grid = np.arange(0.5, times[-1] + 0.25, 0.5)
    par = np.interp(grid, times, rates)
    dfs, prior_sum = [], 0.0
    for coupon in par:
        denominator = 1 + coupon * 0.5
        numerator = 1 - coupon * 0.5 * prior_sum
        if denominator <= 0 or numerator <= 0:
            raise ValueError("Par inputs imply nonpositive discount factors under bootstrap assumptions")
        discount = numerator / denominator
        dfs.append(discount)
        prior_sum += discount
    short_denominator = 1 + rates[0] * 0.25
    if short_denominator <= 0:
        raise ValueError("Invalid short-end par quote")
    arrays = (np.append(0.25, grid), np.append(1 / short_denominator, dfs), grid, par)
    for values in arrays:
        values.setflags(write=False)
    return BootstrapResult(*arrays)


@dataclass(frozen=True)
class FitResult:
    curve: ParametricCurve
    diagnostics: dict


def fit_parametric(times, rates, family: str = "ns", max_evaluations: int = 1500, tau_start_scale: float = 1.0) -> FitResult:
    times, rates = validate_quotes(times, rates)
    n_parameters = {"ns": 4, "nss": 6}.get(family)
    if n_parameters is None or len(times) < n_parameters:
        raise ValueError("Too few quotes or unsupported curve family")
    if type(max_evaluations) is not int or max_evaluations < 1:
        raise ValueError("max_evaluations must be a positive integer")
    if not np.isfinite(tau_start_scale) or tau_start_scale <= 0:
        raise ValueError("tau_start_scale must be positive and finite")
    # Shared time grid and coupon-weight matrix avoid building schedules per evaluation.
    schedules = [coupon_schedule(float(time)) for time in times]
    grid = np.unique(np.concatenate([schedule[0] for schedule in schedules]))
    weights = np.zeros((len(times), len(grid)))
    for index, (payment_times, accruals) in enumerate(schedules):
        weights[index, np.searchsorted(grid, payment_times)] = accruals
    maturity_indices = np.searchsorted(grid, times)

    def residuals(parameters):
        # Work in bounded physical tau coordinates; keep parameters interpretable.
        tau1 = parameters[3] if family == "ns" else parameters[4]
        level, curvature = loadings(grid, tau1)
        zeros = parameters[0] + parameters[1] * level + parameters[2] * curvature
        if family == "nss":
            zeros += parameters[3] * loadings(grid, parameters[5])[1]
        discounts = np.exp(-zeros * grid)
        model_par = (1 - discounts[maturity_indices]) / (weights @ discounts)
        return (model_par - rates) * 10000  # Equal weights in basis points.

    b0 = float(np.clip(rates[-1], -0.08, 0.25))
    b1 = float(np.clip(rates[0] - rates[-1], -0.4, 0.4))
    if family == "ns":
        lower, upper = [-0.1, -0.5, -0.5, 0.05], [0.3, 0.5, 0.5, 40]
        starts = [[b0, b1, 0.01, tau] for tau in (0.3, 1, 3, 7, 15)]
    else:
        lower, upper = [-0.1, -0.5, -0.5, -0.5, 0.05, 0.05], [0.3, 0.5, 0.5, 0.5, 40, 40]
        starts = [[b0, b1, 0.01, -0.01, t1, t2] for t1, t2 in
                  ((0.3, 2), (1, 5), (2, 10), (5, 1), (7, 15), (15, 3), (0.5, 15), (10, 20))]
    outcomes = []
    for start in starts:
        start = list(start)
        for i in range(3 if family == "ns" else 4, len(start)):
            start[i] = float(np.clip(start[i] * tau_start_scale, 0.051, 39.999))
        outcome = least_squares(residuals, start, bounds=(lower, upper), x_scale="jac",
                                max_nfev=max_evaluations, ftol=1e-10, xtol=1e-10, gtol=1e-10)
        outcomes.append(outcome)
    converged = [outcome for outcome in outcomes if outcome.success and np.all(np.isfinite(outcome.fun))]
    if not converged:
        raise ValueError(f"No {family.upper()} calibration start converged within the evaluation limit")
    best = min(converged, key=lambda outcome: float(np.dot(outcome.fun, outcome.fun)))
    condition = float(np.linalg.cond(best.jac))
    fitted = ParametricCurve(best.x, family, float(times[-1]))
    boundary = bool(np.any(np.isclose(best.x, lower, atol=1e-5)) or np.any(np.isclose(best.x, upper, atol=1e-5)))
    diagnostics = {"family": family, "objective": "equal-weight par-quote residuals in basis points",
        "parameters": best.x.tolist(), "parameter_order": ["beta0", "beta1", "beta2", "tau1"] if family == "ns" else ["beta0", "beta1", "beta2", "beta3", "tau1", "tau2"],
        "rmse_bps": float(np.sqrt(np.mean(best.fun ** 2))), "max_abs_error_bps": float(np.max(np.abs(best.fun))),
        "successful_starts": len(converged), "total_starts": len(outcomes),
        "successful_start_rmse_bps": [float(np.sqrt(np.mean(outcome.fun ** 2))) for outcome in converged],
        "best_nfev": int(best.nfev), "solver_message": str(best.message), "parameter_at_bound": boundary,
        "jacobian_condition_number": condition if np.isfinite(condition) else None,
        "weak_identification_warning": not np.isfinite(condition) or condition > 1e8,
        "bounds_lower": lower, "bounds_upper": upper,
        "global_optimum_guaranteed": False}
    return FitResult(fitted, diagnostics)
