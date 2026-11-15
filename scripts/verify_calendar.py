"""Independent rule-calendar audit; observed dates never construct expectations."""
import csv,json,hashlib
from datetime import date
from pathlib import Path
from fi_platform.monitoring import publication_dates,CALENDAR_VERSION
from fi_platform.history import write_json

root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'artifacts/history_audit/history_observations.csv').open()))
expected=publication_dates(date(2010,1,1),date(2025,12,31))
observed={date.fromisoformat(r['observed_on']) for r in rows if r['quality_status']=='valid'}
out=root/'artifacts/completion/calendar'
for year in range(2010,2028):
    dates=sorted(str(d) for d in publication_dates(date(year,1,1),date(year,12,31)))
    write_json(out/f'{year}.json',dates)
write_json(out/'audit.json',{'calendar':CALENDAR_VERSION,'expected_dates':len(expected),'usable_observed_dates':len(observed),
    'missing':[str(d) for d in sorted(expected-observed)],'unexpected':[str(d) for d in sorted(observed-expected)],
    'status':'matched' if expected==observed else 'review_required',
    'independent_of_observed_dates':True,'treasury_certified_calendar':False,
    'source':'https://github.com/lballabio/QuantLib/blob/master/ql/time/calendars/unitedstates.cpp',
    'current_schedule_reference':'https://www.sifma.org/resources/general/holiday-schedule',
    'note':'QuantLib government-bond rules include historical exceptional closures. Early closes still count as publication days. Future unexpected closures require calendar review.'})
print(json.dumps({'missing':len(expected-observed),'unexpected':len(observed-expected),'expected_dates':len(expected)}))
