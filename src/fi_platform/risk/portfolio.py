"""Same-currency/date signed holdings: curve DV01, bucket risk and full repricing."""
from dataclasses import dataclass
from datetime import date
from math import fsum,isfinite
import numpy as np
from fi_platform.pricing import FixedRateBond,ZeroCouponBond,VanillaSwap,price_bond,price_swap
from .shocks import BP,DEFAULT_KEYS,keys_array,shifted,central_risk


@dataclass(frozen=True)
class Position:
    name: str
    instrument: FixedRateBond | ZeroCouponBond | VanillaSwap
    quantity: float = 1.
    currency: str = 'USD'
    settlement: date | None = None
    fixings: dict[date,float] | None = None

    def __post_init__(self):
        if not isinstance(self.name,str) or not self.name.strip():raise ValueError('Position name is required')
        if not isinstance(self.instrument,(FixedRateBond,ZeroCouponBond,VanillaSwap)):raise ValueError('Unsupported instrument')
        if not isfinite(self.quantity):raise ValueError('Position quantity must be finite')
        if not isinstance(self.currency,str) or len(self.currency)!=3 or not self.currency.isalpha() or not self.currency.isupper():
            raise ValueError('Currency must be a three-letter uppercase code')
        if isinstance(self.instrument,(FixedRateBond,ZeroCouponBond)) and self.fixings:
            raise ValueError('Fixed/zero bonds do not use floating fixings')


def shifted_market(discount,projection,keys,moves,channel):
    projection=projection or discount
    if discount.reference_date!=projection.reference_date:raise ValueError('Curve reference dates differ')
    if channel not in ('joint','discount','projection'):raise ValueError('Unknown risk channel')
    d=shifted(discount,keys,moves) if channel in ('joint','discount') else discount
    p=shifted(projection,keys,moves) if channel in ('joint','projection') else projection
    return d,p


def position_value(position,discount,projection):
    if position.settlement is not None and position.settlement!=discount.reference_date:
        raise ValueError('Portfolio settlement must equal the common valuation date; no mixed-date aggregation')
    if isinstance(position.instrument,VanillaSwap):
        value=price_swap(position.instrument,discount,projection,position.fixings)['npv']
    else:
        value=price_bond(position.instrument,discount.reference_date,discount).dirty
    result=position.quantity*value
    if not isfinite(result):raise ValueError('Position valuation overflow')
    return result


def channel_risk(value,keys,bump_bps):
    keys=keys_array(keys);n=len(keys)
    parallel=central_risk(lambda x:value(np.full(n,x/BP)),bump_bps)
    rows=[]
    for i,key in enumerate(keys):
        direction=np.eye(n)[i]
        r=central_risk(lambda x:value(direction*x/BP),bump_bps)
        rows.append({'tenor_years':float(key),'dv01':r['dv01'],'pv01_signed':r['pv01_signed']})
    return {'parallel':parallel,'key_rates':rows,
        'finite_bump_key_sum_error':fsum(r['dv01'] for r in rows)-parallel['dv01']}


def portfolio_risk(positions,discount,projection=None,*,keys=DEFAULT_KEYS,bump_bps=1.,scenarios=()) -> dict:
    positions=tuple(positions);keys=keys_array(keys)
    if not positions:raise ValueError('Portfolio needs at least one position')
    if len({p.name for p in positions})!=len(positions):raise ValueError('Position names must be unique')
    currencies={p.currency for p in positions}
    if len(currencies)!=1:raise ValueError('Mixed currencies require an FX model; aggregation rejected')
    projection=projection or discount
    shifted_market(discount,projection,keys,np.zeros(len(keys)),'joint')
    base=[position_value(p,discount,projection) for p in positions]
    channel_results={};position_results=[{'name':p.name,'quantity':p.quantity,'base_value':v,'channels':{}} for p,v in zip(positions,base)]
    for channel in ('joint','discount','projection'):
        for p,row in zip(positions,position_results):
            def value(moves):
                d,f=shifted_market(discount,projection,keys,moves,channel)
                return position_value(p,d,f)
            row['channels'][channel]=channel_risk(value,keys,bump_bps)
        def total(moves):
            d,f=shifted_market(discount,projection,keys,moves,channel)
            return fsum(position_value(p,d,f) for p in positions)
        direct=channel_risk(total,keys,bump_bps)
        summed=fsum(r['channels'][channel]['parallel']['dv01'] for r in position_results)
        direct['sum_position_dv01']=summed
        direct['aggregation_error']=direct['parallel']['dv01']-summed
        direct['key_aggregation_errors']=[direct['key_rates'][i]['dv01']-fsum(r['channels'][channel]['key_rates'][i]['dv01'] for r in position_results) for i in range(len(keys))]
        channel_results[channel]=direct
    scenario_results=[];names=set()
    for scenario in scenarios:
        name=scenario['name'];channel=scenario.get('channel','joint');moves=np.asarray(scenario['shifts_bps'],dtype=float)
        if not isinstance(name,str) or not name or name in names:raise ValueError('Scenario names must be nonempty and unique')
        names.add(name)
        d,f=shifted_market(discount,projection,keys,moves,channel)
        shocked=[position_value(p,d,f) for p in positions]
        pnl=fsum(b-a for a,b in zip(base,shocked))
        cr=channel_results[channel]
        linear=-float(np.array([r['dv01'] for r in cr['key_rates']])@moves)
        quadratic=(linear+.5*cr['parallel']['gamma_per_decimal_rate_squared']*(moves[0]*BP)**2
            if np.all(moves==moves[0]) else None)
        scenario_results.append({'name':name,'channel':channel,'shifts_bps':moves.tolist(),
            'exact_pnl':pnl,'first_order_pnl':linear,'second_order_parallel_pnl':quadratic,
            'positions':[{'name':p.name,'base_value':a,'shocked_value':b,'pnl':b-a} for p,a,b in zip(positions,base,shocked)]})
    return {'currency':next(iter(currencies)),'valuation_date':str(discount.reference_date),
        'net_value':fsum(base),'gross_absolute_value':fsum(abs(v) for v in base),
        'key_tenors_years':keys.tolist(),'bump_bps':bump_bps,'positions':position_results,
        'channels':channel_results,'scenarios':scenario_results,
        'joint_decomposition_dv01_error':channel_results['joint']['parallel']['dv01']-channel_results['discount']['parallel']['dv01']-channel_results['projection']['parallel']['dv01'],
        'conventions':'Signed holdings; all values at one date in one currency. DV01=-dPV/d(rate)*1bp. No normalization by near-zero portfolio/swap NPV. Zero-rate shocks; no quote recalibration.'}
