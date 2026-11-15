"""Map actual dates to the M2 curve's explicitly specified ACT/365F time axis."""
from dataclasses import dataclass
from datetime import date
from math import isfinite
import numpy as np
from fi_platform.curves.models import Curve, scalar_or_array
from .dates import qdate


class FlatCurve(Curve):
    """Analytical continuous-zero curve, typically a labelled synthetic benchmark."""
    def __init__(self, rate: float, max_time: float = 100.):
        if not isfinite(rate) or not isfinite(max_time) or max_time <= 0:
            raise ValueError('Flat rate and positive horizon must be finite')
        self.rate, self.max_time = float(rate), float(max_time)

    def zero_rate(self, time):
        times = self._times(time)
        return scalar_or_array(np.full_like(times,self.rate))


@dataclass(frozen=True)
class DatedCurve:
    reference_date: date
    curve: Curve
    label: str = 'explicitly supplied research curve'

    def __post_init__(self):
        qdate(self.reference_date)
        if not isinstance(self.curve, Curve): raise ValueError('Expected an M2 Curve implementation')

    def discount(self, payment: date) -> float:
        qdate(payment)
        return float(self.curve.discount((payment-self.reference_date).days/365.))

    def relative_discount(self, settlement: date, payment: date) -> float:
        if payment < settlement: raise ValueError('Cannot discount a past payment to settlement')
        return self.discount(payment)/self.discount(settlement)
