"""Basic term-rate fixed/floating swap, including separate projection curves."""
from dataclasses import dataclass
from datetime import date
from math import isfinite
from .dates import ScheduleSpec,build_schedule,year_fraction,calendar,qdate,pydate
from .curves import DatedCurve
from .bonds import positive
import QuantLib as ql


@dataclass(frozen=True)
class VanillaSwap:
    effective: date
    maturity: date
    notional: float
    fixed_rate: float
    fixed_months: int = 12
    floating_months: int = 3
    fixed_day_count: str = '30E/360'
    floating_day_count: str = 'ACT/360'
    calendar: str = 'target'
    roll: str = 'modified_following'
    spread: float = 0.
    pay_fixed: bool = True
    fixing_lag: int = 2
    end_of_month: bool = False

    def __post_init__(self):
        positive(self.notional,'Notional')
        if not all(isfinite(x) for x in (self.fixed_rate,self.spread)):
            raise ValueError('Swap rates must be finite')
        if type(self.pay_fixed) is not bool or type(self.fixing_lag) is not int or not 0 <= self.fixing_lag <= 10:
            raise ValueError('Pay-fixed must be bool; fixing lag must be 0–10 business days')
        for basis in (self.fixed_day_count,self.floating_day_count):
            if basis not in ('ACT/365F','ACT/360','30E/360'):
                raise ValueError('Swap accrual requires ACT/365F, ACT/360 or 30E/360')
        build_schedule(self.schedule(True)); build_schedule(self.schedule(False))

    def schedule(self, fixed: bool) -> ScheduleSpec:
        return ScheduleSpec(self.effective,self.maturity,self.fixed_months if fixed else self.floating_months,
            self.calendar,self.roll,end_of_month=self.end_of_month,adjust_accrual=True)


def price_swap(swap: VanillaSwap, discount: DatedCurve, projection: DatedCurve | None = None,
               fixings: dict[date,float] | None = None) -> dict:
    projection = projection or discount
    if projection.reference_date != discount.reference_date:
        raise ValueError('Discount and projection curves need the same valuation date')
    today = discount.reference_date
    fixings = dict(fixings or {})
    for day, rate in fixings.items():
        qdate(day)
        if day > today or not isfinite(rate): raise ValueError('Fixings must be finite and not future-dated')
    fixed_flows, floating_flows = [], []
    annuity = 0.
    cal = calendar(swap.calendar)
    for p in build_schedule(swap.schedule(True)):
        if p.payment <= today: continue
        alpha = year_fraction(p.start,p.end,swap.fixed_day_count)
        if alpha <= 0: raise ValueError('Fixed accrual fraction must be positive')
        df = discount.discount(p.payment)
        annuity += alpha*df
        amount = swap.notional*swap.fixed_rate*alpha
        fixed_flows.append(dict(start=str(p.start),end=str(p.end),payment=str(p.payment),accrual=alpha,
            amount=amount,discount_factor=df,pv=amount*df))
    for p in build_schedule(swap.schedule(False)):
        if p.payment <= today: continue
        alpha = year_fraction(p.start,p.end,swap.floating_day_count)
        if alpha <= 0: raise ValueError('Floating accrual fraction must be positive')
        fixing_date = pydate(cal.advance(qdate(p.start),-swap.fixing_lag,ql.Days))
        if fixing_date in fixings:
            rate, source = fixings[fixing_date], 'supplied_fixing'
        elif fixing_date < today:
            raise ValueError(f'Missing historical fixing for {fixing_date}')
        else:
            rate = (projection.discount(p.start)/projection.discount(p.end)-1)/alpha
            source = 'projected_simple_forward'
        amount = swap.notional*(rate+swap.spread)*alpha
        df = discount.discount(p.payment)
        floating_flows.append(dict(start=str(p.start),end=str(p.end),payment=str(p.payment),
            fixing_date=str(fixing_date),rate_source=source,index_rate=rate,spread=swap.spread,
            accrual=alpha,amount=amount,discount_factor=df,pv=amount*df))
    fixed_pv = sum(f['pv'] for f in fixed_flows)
    floating_pv = sum(f['pv'] for f in floating_flows)
    if not all(isfinite(v) for v in (fixed_pv,floating_pv,annuity,floating_pv-fixed_pv)):
        raise ValueError('Swap valuation overflowed the supported numerical range')
    return {'valuation_date':str(today),'pay_fixed':swap.pay_fixed,'notional':swap.notional,
        'fixed_leg_pv':fixed_pv,'floating_leg_pv':floating_pv,
        'npv':(floating_pv-fixed_pv)*(1 if swap.pay_fixed else -1),
        'fair_fixed_rate':floating_pv/(swap.notional*annuity) if annuity else None,
        'fixed_annuity':annuity,'fixed_flows':fixed_flows,'floating_flows':floating_flows,
        'conventions':'Term-rate simple forwards; no principal exchange; payments on valuation date excluded',
        'discount_curve':discount.label,'projection_curve':projection.label}
