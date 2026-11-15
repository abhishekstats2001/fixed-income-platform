"""Vectorized exact frozen-date M3 repricing for many zero-curve scenarios.

Each PV term is coefficient*exp(exposure@decimal_shock). This is exact for the
supported fixed cash flows and simple-forward swaps, not a delta approximation.
"""
from datetime import date
import numpy as np
from fi_platform.pricing import VanillaSwap,price_swap
from fi_platform.pricing.bonds import future_flows
from fi_platform.risk.portfolio import position_value,shifted_market
from fi_platform.risk.shocks import keys_array,weights
from .metrics import matrix,integer


class ScenarioPricer:
    def __init__(self,positions,discount,projection=None,*,keys,channel='joint'):
        self.positions=tuple(positions);self.keys=keys_array(keys);projection=projection or discount
        if not self.positions or len({p.name for p in self.positions})!=len(self.positions):
            raise ValueError('Need nonempty positions with unique names')
        if len({p.currency for p in self.positions})!=1:raise ValueError('Mixed currencies are unsupported')
        shifted_market(discount,projection,self.keys,np.zeros(len(self.keys)),channel)
        self.names=[p.name for p in self.positions];self.currency=self.positions[0].currency
        self.valuation_date=discount.reference_date;self.channel=channel
        self.base_values=np.array([position_value(p,discount,projection) for p in self.positions])
        coefficients=[];exposures=[];owners=[]
        def a(day):
            t=(day-self.valuation_date).days/365
            return t*weights(t,self.keys)
        def add(owner,amount,exposure):
            coefficients.append(float(amount));exposures.append(exposure);owners.append(owner)
        for j,p in enumerate(self.positions):
            if isinstance(p.instrument,VanillaSwap):
                swap=p.instrument;sign=(1 if swap.pay_fixed else -1)*p.quantity
                result=price_swap(swap,discount,projection,p.fixings)
                for flow in result['fixed_flows']:
                    pay=date.fromisoformat(flow['payment']);ad=-a(pay) if channel!='projection' else np.zeros(len(self.keys))
                    add(j,-sign*flow['pv'],ad)
                for flow in result['floating_flows']:
                    pay=date.fromisoformat(flow['payment']);ad=-a(pay) if channel!='projection' else np.zeros(len(self.keys))
                    if flow['rate_source']=='supplied_fixing':add(j,sign*flow['pv'],ad)
                    else:
                        start=date.fromisoformat(flow['start']);end=date.fromisoformat(flow['end'])
                        ap=a(end)-a(start) if channel!='discount' else np.zeros(len(self.keys))
                        ratio=projection.discount(start)/projection.discount(end)
                        add(j,sign*swap.notional*ratio*flow['discount_factor'],ad+ap)
                        add(j,sign*swap.notional*(-1+flow['accrual']*swap.spread)*flow['discount_factor'],ad)
            else:
                for flow in future_flows(p.instrument,self.valuation_date):
                    ad=-a(flow.payment) if channel!='projection' else np.zeros(len(self.keys))
                    add(j,p.quantity*flow.amount*discount.discount(flow.payment),ad)
        # Expired swaps have no remaining cash flows and zero sensitivities.
        self.coefficients=np.asarray(coefficients)
        self.exposures=np.array(exposures).reshape(-1,len(self.keys))
        self.owners=np.asarray(owners,dtype=int)
        self.term_base=np.array([self.coefficients[self.owners==i].sum() for i in range(len(self.positions))])
        if not np.allclose(self.term_base,self.base_values,rtol=1e-12,atol=1e-7):
            raise ValueError('Compiled scenario valuation does not reconcile to M3')
        self.position_delta=np.array([(self.coefficients[self.owners==i,None]*self.exposures[self.owners==i]).sum(axis=0) for i in range(len(self.positions))])
        if not np.isfinite(self.position_delta).all():raise ValueError('Scenario sensitivity overflow')

    def pnl(self,shocks,chunk_size=4096):
        x=matrix(shocks,'Decimal curve shocks');integer(chunk_size,'Chunk size')
        if x.shape[1]!=len(self.keys):raise ValueError('Shock dimension does not match keys')
        result=np.empty((len(x),len(self.positions)))
        for start in range(0,len(x),chunk_size):
            try:
                with np.errstate(over='raise',invalid='raise'):
                    # expm1 directly computes scenario P&L, avoiding cancellation of base PV.
                    exponent=x[start:start+chunk_size]@self.exposures.T
                    if np.any(np.abs(exponent)>700):raise ValueError('Scenario outside supported exponential range; no draws discarded')
                    terms=np.expm1(exponent)*self.coefficients
            except FloatingPointError as exc:raise ValueError('Scenario valuation overflow; no draws discarded') from exc
            for i in range(len(self.positions)):result[start:start+chunk_size,i]=terms[:,self.owners==i].sum(axis=1)
        if not np.isfinite(result).all():raise ValueError('Nonfinite scenario P&L')
        return result

    def losses(self,shocks):return -self.pnl(shocks)
