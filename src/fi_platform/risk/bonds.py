"""Analytical bond yield/zero-curve Greeks, checked against actual repricing."""
from math import isfinite,log1p
import numpy as np
from fi_platform.pricing.bonds import Bond,future_flows,price_bond,price_from_yield,yield_inputs
from fi_platform.pricing.curves import DatedCurve
from .shocks import BP,DEFAULT_KEYS,keys_array,weights,shifted,central_risk


def yield_risk(bond: Bond,settlement,yield_rate: float,*,frequency=2,compounding='periodic',
               basis='ACT/365F',bump_bps=1.) -> dict:
    price=price_from_yield(bond,settlement,yield_rate,frequency=frequency,compounding=compounding,basis=basis)
    if not isfinite(price.dirty) or price.dirty<=0:raise ValueError('Yield risk needs a positive finite dirty value')
    amounts,t=yield_inputs(bond,settlement,basis,frequency,compounding)
    if compounding=='periodic':
        q=1+yield_rate/frequency
        df=np.exp(-frequency*t*log1p(yield_rate/frequency))
        first=t/q;second=t*(t+1/frequency)/(q*q)
    elif compounding=='continuous':
        df=np.exp(-yield_rate*t);first=t;second=t*t
    else:
        q=1+yield_rate*t
        df=1/q;first=t/q;second=2*t*t/(q*q)
    pv=amounts*df;w=pv/price.dirty
    weighted_time=float(w@t)
    duration=float(w@first);convexity=float(w@second)
    delta=-price.dirty*duration;gamma=price.dirty*convexity
    if not all(isfinite(x) for x in (weighted_time,duration,convexity,delta,gamma)):
        raise ValueError('Yield sensitivity outside supported numerical range')
    fd=central_risk(lambda shift:price_from_yield(bond,settlement,yield_rate+shift,
        frequency=frequency,compounding=compounding,basis=basis).dirty,bump_bps)
    exact_up=price_from_yield(bond,settlement,yield_rate+BP,frequency=frequency,compounding=compounding,basis=basis).dirty-price.dirty
    return {'yield_rate':yield_rate,'frequency':frequency,'compounding':compounding,'basis':basis,
        'dirty_value':price.dirty,'clean_value':price.clean,'accrued':price.accrued,
        'pv_weighted_time_years':weighted_time,
        'macaulay_duration_years':weighted_time if compounding=='periodic' else None,
        'modified_duration':duration,'convexity':convexity,
        'delta_per_decimal_yield':delta,'gamma_per_decimal_yield_squared':gamma,
        'dv01':-delta*BP,'pv01_signed':delta*BP,'dv01_per_100':-delta*BP/bond.face*100,
        'exact_up_1bp_pnl':exact_up,'finite_difference':fd,
        'dv01_fd_error':fd['dv01']+delta*BP,
        'convexity_fd_error':fd['gamma_per_decimal_rate_squared']/price.dirty-convexity,
        'convention':'Dirty-PV denominator. DV01=-dPV/dy*1bp; signed PV01=dPV/dy*1bp. Cash flows and accrued interest frozen.'}


def yield_scenario(bond,settlement,yield_rate,shock_bps,**conventions):
    if not isfinite(shock_bps):raise ValueError('Yield shock must be finite')
    r=yield_risk(bond,settlement,yield_rate,**conventions)
    kwargs={k:v for k,v in conventions.items() if k!='bump_bps'}
    up=price_from_yield(bond,settlement,yield_rate+shock_bps*BP,**kwargs).dirty
    linear=r['delta_per_decimal_yield']*shock_bps*BP
    quadratic=linear+.5*r['gamma_per_decimal_yield_squared']*(shock_bps*BP)**2
    return {'shock_bps':shock_bps,'exact_pnl':up-r['dirty_value'],'first_order_pnl':linear,
        'second_order_pnl':quadratic,'second_order_error':quadratic-(up-r['dirty_value'])}


def bond_curve_risk(bond: Bond,settlement,curve: DatedCurve,*,keys=DEFAULT_KEYS,bump_bps=1.) -> dict:
    keys=keys_array(keys)
    # Validate all shock dimensions/horizon even for zero sensitivities.
    shifted(curve,keys,np.zeros(len(keys)))
    base=price_bond(bond,settlement,curve).dirty
    if not isfinite(base) or base<=0:raise ValueError('Bond risk needs a positive finite dirty value')
    flows=future_flows(bond,settlement)
    tp=np.array([(f.payment-curve.reference_date).days/365 for f in flows])
    ts=(settlement-curve.reference_date).days/365
    pv=np.array([f.amount*curve.relative_discount(settlement,f.payment) for f in flows])
    a=tp[:,None]*weights(tp,keys)-ts*weights(ts,keys)
    delta=-(pv@a)
    hessian=a.T@(pv[:,None]*a)
    if np.any(~np.isfinite(delta)) or np.any(~np.isfinite(hessian)):raise ValueError('Curve sensitivity outside supported numerical range')
    horizon=tp-ts
    parallel_delta=-float(pv@horizon)
    parallel_gamma=float(pv@(horizon*horizon))
    parallel_fd=central_risk(lambda x:price_bond(bond,settlement,shifted(curve,keys,np.full(len(keys),x/BP))).dirty,bump_bps)
    key_rows=[]
    for i,key in enumerate(keys):
        direction=np.eye(len(keys))[i]
        fd=central_risk(lambda x:price_bond(bond,settlement,shifted(curve,keys,direction*x/BP)).dirty,bump_bps)
        key_rows.append({'tenor_years':float(key),'key_rate_duration':float(-delta[i]/base),
            'dv01':float(-delta[i]*BP),'pv01_signed':float(delta[i]*BP),
            'finite_difference_dv01':fd['dv01'],'dv01_fd_error':float(fd['dv01']+delta[i]*BP)})
    return {'risk_factor':'additive continuous-zero rates; ACT/365F; no par-quote recalibration',
        'base_dirty_value':base,'key_tenors_years':keys.tolist(),'key_rates':key_rows,
        'parallel':{'duration_years':-parallel_delta/base,'convexity_years_squared':parallel_gamma/base,
            'dv01':-parallel_delta*BP,'pv01_signed':parallel_delta*BP,
            'delta_per_decimal_rate':parallel_delta,'gamma_per_decimal_rate_squared':parallel_gamma,
            'finite_difference':parallel_fd},
        'key_rate_delta':delta.tolist(),'key_rate_hessian':hessian.tolist(),
        'analytic_key_dv01_sum_error':float(sum(r['dv01'] for r in key_rows)+parallel_delta*BP),
        'endpoint_rule':'Flat shock before first/after last key; hat weights partition unity.'}


def bond_curve_scenario(bond,settlement,curve,keys,shifts_bps):
    r=bond_curve_risk(bond,settlement,curve,keys=keys)
    base=price_bond(bond,settlement,curve).dirty
    bumped=price_bond(bond,settlement,shifted(curve,keys,shifts_bps)).dirty
    moves=np.asarray(shifts_bps)*BP
    linear=float(np.asarray(r['key_rate_delta'])@moves)
    quadratic=linear+.5*float(moves@np.asarray(r['key_rate_hessian'])@moves)
    return {'shifts_bps':list(map(float,shifts_bps)),'base_value':base,'shocked_value':bumped,
        'exact_pnl':bumped-base,'first_order_pnl':linear,'second_order_pnl':quadratic,
        'second_order_error':quadratic-(bumped-base)}
