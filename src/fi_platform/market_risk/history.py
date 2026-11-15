"""Read audited public par observations without filling missing rate vectors."""
import csv,hashlib,json
from dataclasses import dataclass
from datetime import date
from pathlib import Path
import numpy as np
from fi_platform.risk.shocks import keys_array
from .metrics import integer


@dataclass(frozen=True)
class HistoryPanel:
    dates: tuple
    keys: np.ndarray
    levels: np.ndarray
    provenance: dict

    def changes(self):return np.diff(self.levels,axis=0)

    def window(self,end_date,observations):
        integer(observations,'Lookback',2)
        indices=[i for i,d in enumerate(self.dates) if d<=end_date]
        if not indices:raise ValueError('No data at or before forecast date')
        end=indices[-1]
        if end<observations:raise ValueError('Insufficient history for lookback')
        block=self.levels[end-observations:end+1]
        if not np.isfinite(block).all():raise ValueError('Calibration window crosses missing/invalid data; no filling')
        return np.diff(block,axis=0),{'start':str(self.dates[end-observations]),'end':str(self.dates[end]),'observations':observations}

    def event(self,start,end,as_of):
        if not start<end<=as_of:raise ValueError('Historical stress dates must be ordered and no later than valuation')
        try:i,j=self.dates.index(start),self.dates.index(end)
        except ValueError as exc:raise ValueError('Stress endpoint is not an observed date') from exc
        if not np.isfinite(self.levels[i:j+1]).all():raise ValueError('Historical event crosses missing data')
        return self.levels[j]-self.levels[i]


def load_history(path,keys,*,expected_sha256,calendar_dir):
    path=Path(path);raw=path.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    if digest!=expected_sha256:raise ValueError('History SHA256 mismatch')
    keys=keys_array(keys);months=keys*12
    if not np.all(months==np.round(months)):raise ValueError('History keys must be integer month tenors')
    months=list(map(int,months));records={};dataset_by_year={}
    for row in csv.DictReader(raw.decode('utf-8-sig').splitlines()):
        day=date.fromisoformat(row['observed_on']);tenor=int(row['tenor_months'])
        if row['unit']!='decimal' or row['quote_type']!='par_yield':raise ValueError('History needs decimal par yields')
        if day.year in dataset_by_year and dataset_by_year[day.year]!=row['dataset_id']:
            raise ValueError('Multiple data vintages in one year')
        dataset_by_year[day.year]=row['dataset_id']
        rows=records.setdefault(day,{})
        if tenor in rows:raise ValueError('Duplicate date/tenor observation')
        valid=row['quality_status']=='valid' and row['rate']!=''
        value=float(row['rate']) if valid else np.nan
        if valid and (not np.isfinite(value) or abs(value)>1):raise ValueError('Invalid decimal par yield')
        rows[tenor]=value
    if len(records)<3:raise ValueError('Insufficient dated history')
    first,last=min(records),max(records);expected=set();calendar_hashes={}
    for year in range(first.year,last.year+1):
        p=Path(calendar_dir)/f'{year}.json';content=p.read_bytes();days=json.loads(content)
        if not isinstance(days,list):raise ValueError('Expected calendar date list')
        parsed=[date.fromisoformat(d) for d in days]
        if len(parsed)!=len(set(parsed)) or any(d.year!=year for d in parsed):raise ValueError('Invalid expected calendar')
        expected.update(d for d in parsed if first<=d<=last)
        calendar_hashes[p.name]=hashlib.sha256(content).hexdigest()
    dates=tuple(sorted(set(records)|expected))
    levels=np.array([[records.get(d,{}).get(m,np.nan) for m in months] for d in dates])
    levels.setflags(write=False);keys.setflags(write=False)
    return HistoryPanel(dates,keys,levels,{'source_sha256':digest,'calendar_sha256':calendar_hashes,
        'datasets_by_year':dataset_by_year,'first_date':str(first),'last_date':str(last),
        'date_rows':len(dates),'complete_vectors':int(np.isfinite(levels).all(axis=1).sum()),
        'incomplete_dates':[str(d) for d,x in zip(dates,levels) if not np.isfinite(x).all()],
        'factor_mapping':'Treasury par-yield changes applied as joint additive zero-rate proxy shocks; no par recalibration.',
        'vintage_limit':'Archived selected vintages, not a point-in-time revision database; chronological splits do not remove revision bias.'})


def horizon_changes(daily_changes,horizon):
    integer(horizon,'Horizon');x=np.asarray(daily_changes,dtype=float)
    if x.ndim!=2 or not np.isfinite(x).all() or len(x)<horizon+1:raise ValueError('Insufficient finite history for horizon')
    sums=np.vstack([np.zeros(x.shape[1]),np.cumsum(x,axis=0)])
    return sums[horizon:]-sums[:-horizon]
