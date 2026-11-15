"""Explicit additive shocks to continuous-zero rates, without recalibration."""
from math import isfinite
import numpy as np
from fi_platform.curves.models import Curve,scalar_or_array
from fi_platform.pricing.curves import DatedCurve

BP = 1e-4
DEFAULT_KEYS = (.25,.5,1.,2.,3.,5.,7.,10.,20.,30.)


def keys_array(keys):
    values=np.array(keys,dtype=float,copy=True)
    if values.ndim!=1 or not len(values) or np.any(~np.isfinite(values)) or np.any(values<=0) or np.any(np.diff(values)<=0):
        raise ValueError('Key tenors must be finite, positive, unique and increasing')
    return values


def weights(times,keys):
    """Piecewise-linear hats with constant endpoint tails; sum to one everywhere."""
    keys=keys_array(keys);times=np.asarray(times,dtype=float)
    if np.any(~np.isfinite(times)) or np.any(times<0):raise ValueError('Risk times must be finite and nonnegative')
    eye=np.eye(len(keys))
    result=np.stack([np.interp(times.reshape(-1),keys,row) for row in eye],axis=-1)
    return result.reshape(times.shape+(len(keys),))


class ZeroRateShock(Curve):
    def __init__(self,base: Curve,keys,shifts_bps):
        if not isinstance(base,Curve):raise ValueError('Expected an M2 curve')
        self.keys=keys_array(keys)
        self.shifts=np.array(shifts_bps,dtype=float,copy=True)*BP
        if self.shifts.shape!=self.keys.shape or np.any(~np.isfinite(self.shifts)):
            raise ValueError('Supply one finite basis-point shock per key tenor')
        if self.keys[-1]>base.max_time:raise ValueError('Key tenor exceeds curve horizon')
        self.base,self.max_time=base,base.max_time
        self.keys.setflags(write=False);self.shifts.setflags(write=False)

    def zero_rate(self,time):
        times=self._times(time)
        return scalar_or_array(np.asarray(self.base.zero_rate(times))+weights(times,self.keys)@self.shifts)


def shifted(curve: DatedCurve,keys,shifts_bps) -> DatedCurve:
    return DatedCurve(curve.reference_date,ZeroRateShock(curve.curve,keys,shifts_bps),curve.label+'; additive zero-rate shock')


def scenario_shifts(keys,shape: str,magnitude_bps: float):
    keys=keys_array(keys)
    if not isfinite(magnitude_bps):raise ValueError('Scenario magnitude must be finite')
    if shape=='parallel':return np.full(len(keys),magnitude_bps)
    if shape not in ('steepener','flattener') or len(keys)<2:
        raise ValueError('Use parallel, or steepener/flattener with at least two keys')
    twist=2*(keys-keys[0])/(keys[-1]-keys[0])-1
    return magnitude_bps*twist*(1 if shape=='steepener' else -1)


def central_risk(value,bump_bps: float=1.) -> dict:
    """value accepts a rate shift in DECIMAL units, not basis points."""
    if not isfinite(bump_bps) or bump_bps<=0:raise ValueError('Bump must be positive and finite')
    h=bump_bps*BP
    if h==0 or h*h==0 or not isfinite(h*h):raise ValueError('Bump is numerically unsupported')
    base,up,down=map(float,(value(0.),value(h),value(-h)))
    if not all(isfinite(x) for x in (base,up,down)):raise ValueError('Nonfinite bumped valuation')
    delta=(up-down)/(2*h)
    gamma=(up+down-2*base)/(h*h)
    if not all(isfinite(x) for x in (delta,gamma)):raise ValueError('Bump is numerically unsupported')
    return {'bump_bps':bump_bps,'base_value':base,'up_value':up,'down_value':down,
        'delta_per_decimal_rate':delta,'gamma_per_decimal_rate_squared':gamma,
        'dv01':-delta*BP,'pv01_signed':delta*BP,
        'up_bump_pnl':up-base,'down_bump_pnl':down-base}
