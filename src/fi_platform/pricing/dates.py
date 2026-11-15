"""Schedule/calendar conventions supplied by QuantLib; valuation is separate.

QuantLib is deliberately the calendar/day-count dependency, not an independent
benchmark of itself. Literal schedules and hand day fractions test this layer.
"""
from dataclasses import dataclass
from datetime import date
import QuantLib as ql

CONVENTIONS = {'unadjusted': ql.Unadjusted, 'following': ql.Following,
               'modified_following': ql.ModifiedFollowing, 'preceding': ql.Preceding}
CALENDARS = {'null': ql.NullCalendar, 'weekends': ql.WeekendsOnly,
             'us_government_bond': lambda: ql.UnitedStates(ql.UnitedStates.GovernmentBond),
             'target': ql.TARGET}


def qdate(value: date) -> ql.Date:
    if type(value) is not date or not 1901 <= value.year <= 2199:
        raise ValueError('Expected a date in QuantLib supported years 1901–2199')
    return ql.Date(value.day, value.month, value.year)


def pydate(value: ql.Date) -> date:
    return date(value.year(), value.month(), value.dayOfMonth())


def calendar(name: str):
    if name not in CALENDARS:
        raise ValueError(f'Unsupported calendar: {name}')
    return CALENDARS[name]()


def convention(name: str):
    if name not in CONVENTIONS:
        raise ValueError(f'Unsupported business-day convention: {name}')
    return CONVENTIONS[name]


def adjust(value: date, calendar_name: str, roll: str) -> date:
    return pydate(calendar(calendar_name).adjust(qdate(value), convention(roll)))


@dataclass(frozen=True)
class ScheduleSpec:
    start: date
    end: date
    months: int = 6
    calendar: str = 'us_government_bond'
    payment_roll: str = 'following'
    rule: str = 'backward'
    end_of_month: bool = False
    first_coupon: date | None = None
    penultimate_coupon: date | None = None
    adjust_accrual: bool = False

    def __post_init__(self):
        qdate(self.start); qdate(self.end)
        if self.start >= self.end or type(self.months) is not int or self.months not in (1, 3, 6, 12):
            raise ValueError('Schedule needs start < end and frequency 1, 3, 6 or 12 months')
        calendar(self.calendar); convention(self.payment_roll)
        if type(self.end_of_month) is not bool or type(self.adjust_accrual) is not bool:
            raise ValueError('End-of-month and accrual-adjustment flags must be booleans')
        if self.rule not in ('backward', 'forward'):
            raise ValueError('Schedule rule must be backward or forward')
        for stub in (self.first_coupon, self.penultimate_coupon):
            if stub is not None:
                qdate(stub)
                if not self.start < stub < self.end:
                    raise ValueError('Explicit coupon dates must be strictly inside the schedule')
        if self.first_coupon and self.penultimate_coupon and self.first_coupon >= self.penultimate_coupon:
            raise ValueError('First coupon must precede penultimate coupon')


@dataclass(frozen=True)
class Period:
    start: date
    end: date
    payment: date


def qschedule(spec: ScheduleSpec):
    cal = calendar(spec.calendar) if spec.adjust_accrual else ql.NullCalendar()
    roll = convention(spec.payment_roll) if spec.adjust_accrual else ql.Unadjusted
    try:
        return ql.Schedule(qdate(spec.start), qdate(spec.end), ql.Period(spec.months, ql.Months),
            cal, roll, roll, ql.DateGeneration.Backward if spec.rule == 'backward' else ql.DateGeneration.Forward,
            spec.end_of_month, qdate(spec.first_coupon) if spec.first_coupon else ql.Date(),
            qdate(spec.penultimate_coupon) if spec.penultimate_coupon else ql.Date())
    except RuntimeError as exc:
        raise ValueError(f'Invalid financial schedule: {exc}') from exc


def build_schedule(spec: ScheduleSpec) -> tuple[Period, ...]:
    dates = [pydate(d) for d in qschedule(spec)]
    if len(dates) < 2 or any(b <= a for a,b in zip(dates, dates[1:])):
        raise ValueError('Adjusted schedule has collapsed or reversed accrual periods')
    return tuple(Period(a,b,adjust(b,spec.calendar,spec.payment_roll)) for a,b in zip(dates,dates[1:]))


def day_counter(name: str, spec: ScheduleSpec | None = None):
    if name == 'ACT/365F': return ql.Actual365Fixed()
    if name == 'ACT/360': return ql.Actual360()
    if name == '30E/360': return ql.Thirty360(ql.Thirty360.EurobondBasis)
    if name == 'ACT/ACT-ICMA' and spec is not None:
        return ql.ActualActual(ql.ActualActual.ISMA, qschedule(spec))
    raise ValueError('Supported day counts: ACT/365F, ACT/360, 30E/360, ACT/ACT-ICMA (with schedule)')


def year_fraction(start: date, end: date, basis: str, spec: ScheduleSpec | None = None) -> float:
    if end < start: raise ValueError('Day-count end precedes start')
    return day_counter(basis,spec).yearFraction(qdate(start),qdate(end))
