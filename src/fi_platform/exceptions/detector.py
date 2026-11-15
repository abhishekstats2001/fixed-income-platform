"""Causal publication-calendar rules; flags are candidates, not confirmed errors."""
from collections import defaultdict,deque
from dataclasses import dataclass,asdict
from datetime import date,datetime,timezone
import hashlib,json,math
import numpy as np

TENORS=(3,6,12,24,36,60,84,120,240,360)
VERSION='m9-rules-v1'


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()


@dataclass(frozen=True)
class Policy:
    jump_bps:float=25.
    z_threshold:float=4.
    robust_z_threshold:float=4.5
    slope_change_bps:float=20.
    maturity_residual_bps:float=75.
    lookback:int=60
    minimum_history:int=40
    scale_floor_bps:float=1.
    stale_observations:int=10
    stale_tolerance_bps:float=1e-6
    min_rate:float=-.05
    max_rate:float=.30

    def __post_init__(self):
        for name in ('lookback','minimum_history','stale_observations'):
            if type(getattr(self,name)) is not int or getattr(self,name)<2:raise ValueError('Integer history/stale thresholds >=2 required')
        if self.minimum_history>self.lookback:raise ValueError('Minimum history exceeds lookback')
        for name,value in asdict(self).items():
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):raise ValueError('Finite numeric policy required')
            if name not in ('min_rate','max_rate') and value<=0:raise ValueError('Positive thresholds required')
        if self.min_rate>=self.max_rate:raise ValueError('Invalid rate bounds')


@dataclass(frozen=True)
class Quote:
    day:date
    tenor:int
    rate:float|None
    record_id:str
    quality_status:str='valid'


def breach(value,threshold):return abs(value)>threshold and not math.isclose(abs(value),threshold,rel_tol=0,abs_tol=1e-9)


def standardized(change,history,policy):
    if len(history)<policy.minimum_history:return None,None,None
    x=np.asarray(history,dtype=float);mean=float(x.mean());sd=float(x.std(ddof=1));median=float(np.median(x))
    robust_scale=1.4826*float(np.median(np.abs(x-median)))
    return ((change-mean)/max(sd,policy.scale_floor_bps),
            (change-median)/max(robust_scale,policy.scale_floor_bps),
            {'observations':len(x),'mean_change_bps':mean,'sample_std_bps':sd,'median_change_bps':median,
             'mad_scaled_bps':robust_scale,'scale_floor_bps':policy.scale_floor_bps})


def detect(quotes,calendar,policy,start,end,snapshot_id,is_synthetic=False,checked_at=None):
    if type(is_synthetic) is not bool or not start<=end or not snapshot_id:raise ValueError('Invalid run identity/date scope')
    calendar=list(calendar)
    if not calendar or any(type(d) is not date for d in calendar):raise ValueError('Explicit publication calendar required')
    expected=sorted(set(calendar))
    if not any(start<=d<=end for d in expected):raise ValueError('No expected dates in requested scope')
    checked_at=checked_at or datetime.now(timezone.utc)
    if checked_at.tzinfo is None:raise ValueError('Aware detection timestamp required')
    groups=defaultdict(list);ids=set()
    for q in quotes:
        if type(q.day) is not date or q.tenor not in TENORS or not q.record_id or q.record_id in ids:raise ValueError('Invalid quote key/duplicate record identity')
        ids.add(q.record_id)
        if q.day<=end:groups[q.day,q.tenor].append(q)
    dates=sorted({d for d in expected if d<=end}|{d for d,_ in groups});expected_set=set(expected)
    policy_id=digest({'version':VERSION,**asdict(policy)})
    cases=[];metrics=[];previous={};histories={t:deque(maxlen=policy.lookback) for t in TENORS};streaks={t:0 for t in TENORS}
    previous_slope=None
    def emit(day,tenor,category,previous_value,current_value,change,standard,threshold,units,details,severity='warning'):
        if not start<=day<=end:return
        identity={'snapshot_id':snapshot_id,'policy_id':policy_id,'start':str(start),'end':str(end),'day':str(day),'instrument':str(tenor),'category':category,'is_synthetic':is_synthetic}
        cases.append({'case_id':digest(identity),'snapshot_id':snapshot_id,'policy_id':policy_id,'source_kind':'synthetic' if is_synthetic else 'public_history',
                      'is_synthetic':is_synthetic,'observed_on':str(day),'instrument':str(tenor),
                      'previous_observation':previous_value,'current_observation':current_value,
                      'signed_change_bps':change,'absolute_change_bps':abs(change) if change is not None else None,
                      'standardized_change':standard,'threshold':threshold,'threshold_units':units,
                      'category':category,'severity':severity,'timestamp':checked_at.astimezone(timezone.utc).isoformat(),
                      'investigation_status':'open','details':details})
    for day in dates:
        scheduled=day in expected_set;current={};day_previous=previous.copy()
        if not scheduled:emit(day,'curve','unexpected_date',None,None,None,None,0,'unexpected records',{'reason':'Source date is outside the supplied publication calendar; not automatically an error.'})
        for tenor in TENORS:
            group=groups.get((day,tenor),[])
            if not group and not scheduled:continue
            prev=previous.get(tenor);prior=None if prev is None else {'date':str(prev[0]),'rate_decimal':prev[1]}
            valid=[q for q in group if q.rate is not None and isinstance(q.rate,(float,int)) and not isinstance(q.rate,bool) and math.isfinite(q.rate) and policy.min_rate<=q.rate<=policy.max_rate and q.quality_status=='valid']
            signatures={(q.rate if q.rate is None or (isinstance(q.rate,(float,int)) and math.isfinite(q.rate)) else 'nonfinite',q.quality_status) for q in group}
            conflict=len(signatures)>1
            value=valid[0].rate if valid and len(valid)==len(group) and not conflict else None
            now={'date':str(day),'rate_decimal':value,'record_ids':[q.record_id for q in group],
                 'source_observations':[{'record_id':q.record_id,'rate':q.rate if q.rate is None or isinstance(q.rate,(int,float)) and math.isfinite(q.rate) else str(q.rate),
                                         'quality_status':q.quality_status} for q in group]}
            if len(group)>1:
                emit(day,tenor,'duplicate_observation',prior,now,None,None,1,'records per date/tenor',
                     {'count':len(group),'conflicting':conflict,'handling':'quarantined' if conflict else 'equivalent records collapsed for calculation'},'error' if conflict else 'warning')
            if value is None:
                category='missing_observation' if not group or all(q.rate is None for q in group) else 'invalid_observation'
                reason='absent_expected_record' if not group else 'conflicting_duplicate' if conflict else 'null_source_value' if all(q.rate is None for q in group) else 'invalid_or_quarantined_value'
                emit(day,tenor,category,prior,now,None,None,0,'missing/invalid values',{'reason':reason,'expected_publication_date':scheduled},'error')
                if scheduled:previous.pop(tenor,None);histories[tenor].clear();streaks[tenor]=0
                continue
            current[tenor]=value
            if not scheduled:continue
            change=None if prev is None else (value-prev[1])*10000
            z=robust=baseline=None
            if change is not None:
                z,robust,baseline=standardized(change,histories[tenor],policy)
                detail={'previous_date':str(prev[0]),'baseline':baseline,'history_excludes_current_change':True}
                if breach(change,policy.jump_bps):emit(day,tenor,'day_over_day_move',prior,now,change,z,policy.jump_bps,'bp',detail)
                if z is not None and breach(z,policy.z_threshold):emit(day,tenor,'zscore_breach',prior,now,change,z,policy.z_threshold,'standard deviations',detail)
                if robust is not None and breach(robust,policy.robust_z_threshold):emit(day,tenor,'abnormal_change',prior,now,change,robust,policy.robust_z_threshold,'robust standardized deviations',detail)
                streaks[tenor]=streaks[tenor]+1 if abs(change)<=policy.stale_tolerance_bps else 1
            else:streaks[tenor]=1
            if streaks[tenor]==policy.stale_observations:
                emit(day,tenor,'stale_candidate',prior,now,change,z,policy.stale_observations,'consecutive expected observations',
                     {'streak':streaks[tenor],'tolerance_bps':policy.stale_tolerance_bps,'meaning':'Repeated quotes may be genuine or rounded; not proven stale or late publication.'})
            if start<=day<=end:metrics.append({'observed_on':str(day),'tenor_months':tenor,'rate_decimal':value,'change_bps':change,
                                              'z_score':z,'robust_z':robust,'prior_changes':len(histories[tenor]),'stale_streak':streaks[tenor]})
            if change is not None:histories[tenor].append(change)
            previous[tenor]=(day,value)
        if not scheduled:continue
        slope=(current[120]-current[24])*10000 if 120 in current and 24 in current else None
        if slope is not None and previous_slope is not None and breach(slope-previous_slope[1],policy.slope_change_bps):
            emit(day,'120M-24M','curve_slope_change',{'date':str(previous_slope[0]),'slope_bps':previous_slope[1]},
                 {'date':str(day),'slope_bps':slope},slope-previous_slope[1],None,policy.slope_change_bps,'bp of 10Y-2Y slope',{'inversion_alone_is_not_an_error':True})
        previous_slope=(day,slope) if slope is not None else None
        for left,mid,right in zip(TENORS,TENORS[1:],TENORS[2:]):
            if all(t in current for t in (left,mid,right)):
                interpolated=current[left]+(current[right]-current[left])*(mid-left)/(right-left)
                deviation=(current[mid]-interpolated)*10000
                if breach(deviation,policy.maturity_residual_bps):
                    prev=day_previous.get(mid)
                    prior={'date':str(prev[0]),'rate_decimal':prev[1]} if prev else None
                    change=(current[mid]-prev[1])*10000 if prev else None
                    emit(day,mid,'maturity_inconsistency',prior,{'date':str(day),'rate_decimal':current[mid]},change,None,
                         policy.maturity_residual_bps,'bp versus adjacent-tenor straight line',
                         {'left_months':left,'right_months':right,'reference_rate_decimal':interpolated,'signed_residual_bps':deviation,
                          'absolute_residual_bps':abs(deviation),'meaning':'Curve-shape candidate, not a monotonicity/no-arbitrage test or confirmed error.'})
    cases.sort(key=lambda c:(c['observed_on'],c['instrument'],c['category']))
    return {'detector_version':VERSION,'policy':asdict(policy),'policy_id':policy_id,'snapshot_id':snapshot_id,'is_synthetic':is_synthetic,
            'start':str(start),'end':str(end),'checked_at':checked_at.astimezone(timezone.utc).isoformat(),'cases':cases,'metrics':metrics,
            'limitations':['Calendar is explicit; no missing-weekday guessing. Source dates outside it are separately flagged.',
                           'Temporal baselines use only earlier contiguous expected observations and reset on missing/conflicted data.',
                           'Large moves, repeated values and curve curvature may be genuine. No historical alert is automatically confirmed.',
                           'Selected normalized historical vintages cannot reconstruct duplicates already collapsed upstream; original M1 raw evidence remains available.']}
