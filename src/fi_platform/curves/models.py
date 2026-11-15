"""Pure curve calculations. Time is in idealised years, rates are decimal."""

from abc import ABC, abstractmethod
import numpy as np
from scipy.interpolate import CubicSpline


def coupon_schedule(maturity: float) -> tuple[np.ndarray, np.ndarray]:
    """Semiannual payments with a final stub; <= 6M is one simple accrual.

    Research convention only: no settlement, business calendar, Actual/Actual,
    ex-coupon, or security-specific dates. These belong to the later pricing engine.
    """
    if not np.isfinite(maturity) or maturity <= 0:
        raise ValueError("Maturity must be finite and positive")
    times = np.arange(0.5, maturity, 0.5)
    times = np.append(times[times < maturity - 1e-12], maturity)
    return times, np.diff(np.append(0.0, times))


def scalar_or_array(value: np.ndarray):
    return float(value) if value.ndim == 0 else value


class Curve(ABC):
    max_time: float

    def _times(self, time) -> np.ndarray:
        values = np.asarray(time, dtype=float)
        if np.any(~np.isfinite(values)) or np.any(values < 0) or np.any(values > self.max_time):
            raise ValueError(f"Times must lie in [0, {self.max_time}]; extrapolation is disabled")
        return values

    @abstractmethod
    def zero_rate(self, time):
        """Continuously compounded annual zero (spot) rate."""

    def discount(self, time):
        times = self._times(time)
        result = np.exp(-np.asarray(self.zero_rate(times)) * times)
        if np.any(~np.isfinite(result)) or np.any(result <= 0):
            raise ValueError("Invalid discount factor")
        return scalar_or_array(result)

    def spot_semiannual(self, time):
        result = 2 * np.expm1(np.asarray(self.zero_rate(time)) / 2)
        return scalar_or_array(result)

    def forward_rate(self, start, end):
        start, end = np.broadcast_arrays(self._times(start), self._times(end))
        if np.any(end <= start):
            raise ValueError("Forward end must be strictly after start")
        result = (np.log(self.discount(start)) - np.log(self.discount(end))) / (end - start)
        return scalar_or_array(result)

    def par_yield(self, maturity: float) -> float:
        self._times(maturity)
        times, accruals = coupon_schedule(maturity)
        dfs = np.asarray(self.discount(times))
        return float((1.0 - dfs[-1]) / np.dot(accruals, dfs))


class InterpolatedCurve(Curve):
    def __init__(self, times, discount_factors, method: str = "linear"):
        times = np.array(times, dtype=float, copy=True)
        discounts = np.array(discount_factors, dtype=float, copy=True)
        if times.ndim != 1 or len(times) < 2 or times.shape != discounts.shape:
            raise ValueError("At least two paired time/discount nodes are required")
        if np.any(~np.isfinite(times)) or np.any(times <= 0) or np.any(np.diff(times) <= 0):
            raise ValueError("Node times must be finite, positive and strictly increasing")
        if np.any(~np.isfinite(discounts)) or np.any(discounts <= 0):
            raise ValueError("Discount factors must be positive and finite")
        if method not in {"linear", "cubic"}:
            raise ValueError("Interpolation method must be linear or cubic")
        self.times, self.discounts, self.method = times, discounts, method
        self.max_time = float(times[-1])
        self.zeros = -np.log(discounts) / times
        self._spline = CubicSpline(times, self.zeros, bc_type="natural", extrapolate=False) if method == "cubic" else None
        for values in (self.times, self.discounts, self.zeros):
            values.setflags(write=False)

    def zero_rate(self, time):
        values = self._times(time)
        # Explicit short-end assumption: flat continuous zero rate before first node.
        clipped = np.maximum(values, self.times[0])
        result = np.interp(clipped, self.times, self.zeros) if self.method == "linear" else self._spline(clipped)
        return scalar_or_array(np.asarray(result))


def loadings(time, tau: float) -> tuple[np.ndarray, np.ndarray]:
    if not np.isfinite(tau) or tau <= 0:
        raise ValueError("Decay parameter tau must be positive and finite")
    x = np.asarray(time, dtype=float) / tau
    # Stable at t=0: (1-exp(-x))/x -> 1, and its curvature loading -> 0.
    first = np.ones_like(x)
    np.divide(-np.expm1(-x), x, out=first, where=x != 0)
    return first, first - np.exp(-x)


class ParametricCurve(Curve):
    def __init__(self, parameters, family: str = "ns", max_time: float = 30.0):
        values = np.array(parameters, dtype=float, copy=True)
        expected = {"ns": 4, "nss": 6}.get(family)
        if expected is None or values.shape != (expected,) or np.any(~np.isfinite(values)):
            raise ValueError("NS requires [b0,b1,b2,tau1]; NSS requires [b0,b1,b2,b3,tau1,tau2]")
        taus = values[3:] if family == "ns" else values[4:]
        if np.any(taus <= 0) or not np.isfinite(max_time) or max_time <= 0:
            raise ValueError("Decay times and supported maturity must be positive")
        self.parameters, self.family, self.max_time = values, family, float(max_time)
        self.parameters.setflags(write=False)

    def zero_rate(self, time):
        time = self._times(time)
        p = self.parameters
        tau1 = p[3] if self.family == "ns" else p[4]
        level, curvature = loadings(time, tau1)
        result = p[0] + p[1] * level + p[2] * curvature
        if self.family == "nss":
            result = result + p[3] * loadings(time, p[5])[1]
        return scalar_or_array(np.asarray(result))
