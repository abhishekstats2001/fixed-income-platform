"""Explicit C2 log-discount interpolation, including the origin; no extrapolation."""
import hashlib
import numpy as np
from scipy.interpolate import CubicSpline
from fi_platform.curves.models import Curve, scalar_or_array


class SmoothDiscountCurve(Curve):
    def __init__(self,times,discounts,label):
        times=np.array(times,dtype=float,copy=True);discounts=np.array(discounts,dtype=float,copy=True)
        if times.ndim!=1 or len(times)<3 or discounts.shape!=times.shape or times[0]!=0 or discounts[0]!=1:
            raise ValueError('At least three paired nodes, including (0,1), required')
        if not np.all(np.isfinite(times)) or not np.all(np.isfinite(discounts)) or np.any(np.diff(times)<=0) or np.any(discounts<=0):
            raise ValueError('Finite increasing times and positive discounts required')
        if not isinstance(label,str) or not label.strip():raise ValueError('Curve provenance label required')
        self.times,self.discounts,self.label=times,discounts,label
        self.max_time=float(times[-1]); self._spline=CubicSpline(times,np.log(discounts),bc_type='natural',extrapolate=False)
        self.identity=hashlib.sha256(times.astype('<f8').tobytes()+discounts.astype('<f8').tobytes()).hexdigest()
        times.setflags(write=False);discounts.setflags(write=False)

    def discount(self,time):
        values=np.exp(self._spline(self._times(time)))
        if not np.all(np.isfinite(values)) or np.any(values<=0):raise ValueError('Invalid interpolated discount')
        return scalar_or_array(np.asarray(values))

    def zero_rate(self,time):
        times=self._times(time)
        value=np.divide(-self._spline(times),times,out=np.full_like(times,-self._spline(0.,1)),where=times!=0)
        return scalar_or_array(value)

    def instantaneous_forward(self,time):
        return scalar_or_array(np.asarray(-self._spline(self._times(time),1)))

    def forward_derivative(self,time):
        return scalar_or_array(np.asarray(-self._spline(self._times(time),2)))


class ModelCurve(Curve):
    """At-time-zero model discount curve usable by existing DatedCurve pricing."""
    def __init__(self,model,rate,max_time):
        if not np.isfinite(max_time) or max_time<=0:raise ValueError('Positive finite horizon required')
        model.bond(0.,0.,rate)
        if hasattr(model,'curve') and max_time>model.curve.max_time:raise ValueError('Horizon exceeds initial curve')
        self.model,self.rate,self.max_time=model,rate,float(max_time)

    def zero_rate(self,time):
        values=self._times(time)
        flat=[self.rate if t==0 else -np.log(self.model.bond(0.,float(t),self.rate))/t for t in values.flat]
        return scalar_or_array(np.array(flat).reshape(values.shape))
