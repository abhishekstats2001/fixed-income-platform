"""Own dated cash-flow PV, clean/dirty decomposition and bracketed YTM solver."""
from dataclasses import dataclass
from datetime import date
from math import exp, expm1, isfinite, log, log1p
import numpy as np
from scipy.optimize import brentq
from scipy.special import logsumexp
from .curves import DatedCurve
from .dates import ScheduleSpec, build_schedule, day_counter, year_fraction, adjust, qdate


@dataclass(frozen=True)
class CashFlow:
    payment: date
    amount: float
    kind: str
    accrual_start: date | None = None
    accrual_end: date | None = None
    accrual_fraction: float = 0.


def positive(value, name):
    if not isfinite(value) or value <= 0: raise ValueError(f'{name} must be positive and finite')


@dataclass(frozen=True)
class FixedRateBond:
    schedule: ScheduleSpec
    coupon: float
    face: float = 100.
    day_count: str = 'ACT/ACT-ICMA'

    def __post_init__(self):
        positive(self.face,'Face')
        if not isfinite(self.coupon) or self.coupon < 0:
            raise ValueError('Plain fixed bond requires a finite nonnegative coupon')
        day_counter(self.day_count,self.schedule)
        build_schedule(self.schedule)

    @property
    def issue(self): return self.schedule.start

    def cashflows(self) -> tuple[CashFlow, ...]:
        periods = build_schedule(self.schedule)
        coupons = tuple(CashFlow(p.payment,self.face*self.coupon*year_fraction(p.start,p.end,self.day_count,self.schedule),
            'coupon',p.start,p.end,year_fraction(p.start,p.end,self.day_count,self.schedule)) for p in periods)
        return coupons+(CashFlow(periods[-1].payment,self.face,'principal'),)

    def accrued(self, settlement: date) -> float:
        # Earliest unpaid coupon: full accrual may remain between accrual end and
        # a holiday-delayed payment. Settlement-date payments are excluded.
        for flow in self.cashflows():
            if flow.kind == 'coupon' and flow.payment > settlement:
                if settlement <= flow.accrual_start: return 0.
                return self.face*self.coupon*year_fraction(flow.accrual_start,min(settlement,flow.accrual_end),
                    self.day_count,self.schedule)
        return 0.


@dataclass(frozen=True)
class ZeroCouponBond:
    issue: date
    maturity: date
    face: float = 100.
    calendar: str = 'us_government_bond'
    payment_roll: str = 'following'

    def __post_init__(self):
        qdate(self.issue); qdate(self.maturity); positive(self.face,'Face')
        if self.issue >= self.maturity: raise ValueError('Issue must precede maturity')
        adjust(self.maturity,self.calendar,self.payment_roll)

    def cashflows(self) -> tuple[CashFlow,...]:
        return (CashFlow(adjust(self.maturity,self.calendar,self.payment_roll),self.face,'principal'),)

    def accrued(self, settlement: date) -> float: return 0.


Bond = FixedRateBond | ZeroCouponBond


@dataclass(frozen=True)
class BondPrice:
    settlement: date
    dirty: float
    accrued: float
    clean: float
    dirty_per_100: float
    clean_per_100: float


def future_flows(bond: Bond, settlement: date) -> tuple[CashFlow,...]:
    qdate(settlement)
    if settlement < bond.issue: raise ValueError('Settlement precedes issue date')
    flows = tuple(f for f in bond.cashflows() if f.payment > settlement and f.amount > 0)
    if not flows: raise ValueError('Bond has matured: no positive future cash flows')
    return flows


def result(bond: Bond, settlement: date, dirty: float) -> BondPrice:
    positive(dirty,'Dirty price')
    accrued = bond.accrued(settlement)
    return BondPrice(settlement,dirty,accrued,dirty-accrued,dirty/bond.face*100,(dirty-accrued)/bond.face*100)


def price_bond(bond: Bond, settlement: date, curve: DatedCurve) -> BondPrice:
    flows = future_flows(bond,settlement)
    dirty = sum(f.amount*curve.relative_discount(settlement,f.payment) for f in flows)
    return result(bond,settlement,dirty)


def yield_inputs(bond, settlement, basis, frequency, compounding):
    if basis not in ('ACT/365F','ACT/360'):
        raise ValueError('YTM clock must be additive ACT/365F or ACT/360; coupon accrual is separate')
    if type(frequency) is not int or frequency not in (1,2,4,12):
        raise ValueError('Yield frequency must be 1, 2, 4 or 12')
    if compounding not in ('periodic','continuous','simple'):
        raise ValueError('Compounding must be periodic, continuous or simple')
    flows = future_flows(bond,settlement)
    return np.array([f.amount for f in flows]),np.array([year_fraction(settlement,f.payment,basis) for f in flows])


def log_price(amounts, times, rate, frequency, compounding):
    if not isfinite(rate): raise ValueError('Yield must be finite')
    if compounding == 'periodic':
        if rate <= -frequency: raise ValueError('Periodic yield must exceed minus compounding frequency')
        exponents = -frequency*times*log1p(rate/frequency)
    elif compounding == 'simple':
        if np.any(1+rate*times <= 0): raise ValueError('Simple yield produces a nonpositive denominator')
        exponents = -np.log1p(rate*times)
    else:
        exponents = -rate*times
    return float(logsumexp(np.log(amounts)+exponents))


def price_from_yield(bond: Bond, settlement: date, yield_rate: float, *,
                     frequency: int = 2, compounding: str = 'periodic', basis: str = 'ACT/365F') -> BondPrice:
    amounts,times = yield_inputs(bond,settlement,basis,frequency,compounding)
    value = log_price(amounts,times,yield_rate,frequency,compounding)
    if value > 700 or value < -700: raise ValueError('Price outside supported floating-point range')
    return result(bond,settlement,exp(value))


def yield_to_maturity(bond: Bond, settlement: date, price_per_100: float, *,
                      price_type: str = 'clean', frequency: int = 2,
                      compounding: str = 'periodic', basis: str = 'ACT/365F') -> float:
    positive(price_per_100,'Quoted price per 100')
    if price_type not in ('clean','dirty'): raise ValueError('Price type must be clean or dirty')
    amounts,times = yield_inputs(bond,settlement,basis,frequency,compounding)
    dirty = price_per_100*bond.face/100+(bond.accrued(settlement) if price_type == 'clean' else 0)
    target = log(dirty)
    if compounding == 'periodic':
        # Solve in q=log(1+y/f); log-sum-exp avoids overflow near y=-f.
        objective = lambda q: float(logsumexp(np.log(amounts)-frequency*times*q))-target
        root = brentq(objective,-30.,30.,xtol=1e-14)
        rate = frequency*expm1(root)
    else:
        objective = lambda y: log_price(amounts,times,y,frequency,compounding)-target
        lo = -1000. if compounding == 'continuous' else (-1+1e-12)/max(times)
        hi = 1.
        while objective(hi) > 0 and hi < 1e12: hi *= 10
        rate = brentq(objective,lo,hi,xtol=1e-14)
    # Reject a numerically unrepresentable root, rather than report false success.
    if abs(log_price(amounts,times,rate,frequency,compounding)-target) > 1e-8:
        raise ValueError('Yield solution cannot reproduce the price within tolerance')
    return float(rate)
