"""Research yield curves with explicit synthetic instrument conventions."""

from fi_platform.curves.models import InterpolatedCurve, ParametricCurve
from fi_platform.curves.calibration import bootstrap_par, fit_parametric

__all__ = ["InterpolatedCurve", "ParametricCurve", "bootstrap_par", "fit_parametric"]
