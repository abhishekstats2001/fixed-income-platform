"""Regular semiannual Treasury note quote conventions for benchmark verification."""
from datetime import date
from calendar import monthrange
from math import isfinite


def regular_coupon_dates(dated: date,maturity: date) -> list[date]:
    if dated>=maturity:
        raise ValueError('Dated date must precede maturity')
    eom=maturity.day==monthrange(maturity.year,maturity.month)[1]
    dates=[maturity]
    cursor=maturity
    while cursor>dated:
        month_index=cursor.year*12+cursor.month-1-6
        year,month=divmod(month_index,12)
        month+=1
        day=monthrange(year,month)[1] if eom else min(maturity.day,monthrange(year,month)[1])
        cursor=date(year,month,day)
        dates.append(cursor)
    if dates[-1]!=dated:
        raise ValueError('Odd first/last coupons are outside this regular-note benchmark')
    return list(reversed(dates))


def quote_price(dated,maturity,settlement,coupon,yield_rate,face=100.0,first_period="treasury_simple"):
    if not all(isfinite(x) for x in (coupon,yield_rate,face)) or coupon<0 or face<=0 or yield_rate<=-2:
        raise ValueError('Invalid bond quote inputs')
    if not dated<=settlement<maturity:
        raise ValueError('Settlement must lie inside bond life')
    schedule=regular_coupon_dates(dated,maturity)
    future=[d for d in schedule if d>settlement]
    previous=max(d for d in schedule if d<=settlement)
    period=(future[0]-previous).days
    fraction=(future[0]-settlement).days/period
    accrued=face*coupon/2*(settlement-previous).days/period
    if first_period not in {"treasury_simple","compound"}:
        raise ValueError('Unknown fractional-period discount convention')
    denominator=(1+yield_rate/2*fraction) if first_period=="treasury_simple" else (1+yield_rate/2)**fraction
    dirty=sum((face*coupon/2+(face if i==len(future)-1 else 0))/(1+yield_rate/2)**i for i in range(len(future)))/denominator
    return {'clean':dirty-accrued,'dirty':dirty,'accrued':accrued,'coupon_dates':[str(d) for d in future],
            'first_period':first_period,
            'convention':'Actual/Actual coupon-period accrual; nominal semiannual YTM; unadjusted coupon dates for quoted yield'}
