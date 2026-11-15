"""Public-history study, synthetic controls and portable investigation evidence."""
import csv,hashlib,json
from collections import Counter,defaultdict
from dataclasses import asdict
from datetime import date
from pathlib import Path
from fi_platform.database import make_engine
from fi_platform.pricing.service import fields
from fi_platform.timeseries.service import write_csv
from .detector import Quote,Policy,detect,digest
from .fixtures import scenarios
from .ledger import initialize,import_run,review,export_ledger
from .presentation import desk_html


def load_history(request,base):
    history=request['history'];fields(history,('csv','sha256','calendar_dir'),('csv','sha256','calendar_dir'))
    path=base/history['csv'];raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=history['sha256']:raise ValueError('History checksum mismatch')
    quotes=[];vintages=defaultdict(set)
    for i,row in enumerate(csv.DictReader(raw.decode('utf-8-sig').splitlines())):
        if row['unit']!='decimal' or row['quote_type']!='par_yield':raise ValueError('Expected decimal par yields')
        day=date.fromisoformat(row['observed_on']);vintages[day.year].add(row['dataset_id'])
        rate=float(row['rate']) if row['rate'] else None
        quotes.append(Quote(day,int(row['tenor_months']),rate,str(i),row['quality_status']))
    if not quotes or any(len(ids)!=1 for ids in vintages.values()):raise ValueError('Exactly one selected vintage per year required')
    calendar=[];calendar_hashes={}
    for year in sorted(vintages):
        file=base/history['calendar_dir']/f'{year}.json';content=file.read_bytes();calendar_hashes[str(year)]=hashlib.sha256(content).hexdigest()
        dates=[date.fromisoformat(x) for x in json.loads(content)]
        if not dates or len(set(dates))!=len(dates) or any(d.year!=year for d in dates):raise ValueError('Invalid annual calendar')
        calendar.extend(dates)
    return quotes,calendar,calendar_hashes


def study_request(request,base=Path('.')):
    fields(request,('history','start','end','policy'),('history','start','end','policy'))
    policy=Policy(**request['policy']);quotes,calendar,hashes=load_history(request,base)
    start,end=date.fromisoformat(request['start']),date.fromisoformat(request['end'])
    if start<min(calendar) or end>max(calendar):raise ValueError('Requested scope outside audited calendar coverage')
    snapshot=digest({'csv_sha256':request['history']['sha256'],'calendar_sha256':hashes})
    public=detect(quotes,calendar,policy,start,end,snapshot,False)
    fixtures=scenarios()  # fixed acceptance policy, separate from user policy experiments
    return public,fixtures,{'input_rows':len(quotes),'expected_calendar_dates':len(calendar),'calendar_sha256':hashes,
                             'source_csv_sha256':request['history']['sha256']}


def export_files(engine,output):
    if output.exists():raise ValueError('Export directory exists; choose a fresh path')
    snapshot=export_ledger(engine);output.mkdir(parents=True,exist_ok=False)
    (output/'ledger_snapshot.json').write_text(json.dumps(snapshot,indent=2,allow_nan=False),encoding='utf-8')
    (output/'exception_desk.html').write_text(desk_html(snapshot),encoding='utf-8')
    rows=[]
    for c in snapshot['cases']:
        row={k:v for k,v in c.items() if k not in ('details','previous_observation','current_observation')}
        row.update(previous_observation=json.dumps(c['previous_observation']),current_observation=json.dumps(c['current_observation']),details=json.dumps(c['details']))
        rows.append(row)
    write_csv(output/'cases.csv',rows);write_csv(output/'events.csv',snapshot['events'])
    return snapshot


def run_request(path,output):
    if output.exists():raise ValueError('Study output directory already exists')
    raw=path.read_bytes();request=json.loads(raw);public,fixtures,provenance=study_request(request,path.resolve().parent)
    if not all(f['detected'] for f in fixtures):raise ValueError('Synthetic acceptance case failed')
    output.mkdir(parents=True,exist_ok=False);ledger_path=output/'investigations.db'
    engine=make_engine('sqlite:///'+ledger_path.resolve().as_posix())
    try:
        initialize(engine);imported=import_run(engine,public);replayed=import_run(engine,public)
        benchmarks=[]
        fixture_dir=output/'synthetic';fixture_dir.mkdir()
        for f in fixtures:
            import_run(engine,f['report'])
            benchmarks.append({k:f[k] for k in ('name','expected_category','expected_instrument','expected_date','detected','matched_case_id')})
            write_csv(fixture_dir/(f['name']+'.csv'),[{'observed_on':str(q.day),'tenor_months':q.tenor,'rate':q.rate,'record_id':q.record_id,'quality_status':q.quality_status,'is_synthetic':True} for q in f['quotes']])
        demo=fixtures[0]['matched_case_id']
        review(engine,demo,0,'start_review','synthetic_demo','Controlled synthetic example: investigate injected jump.')
        review(engine,demo,1,'comment','synthetic_demo','Compared with untouched synthetic generator; 100 bp injection confirmed.')
        review(engine,demo,2,'resolve','synthetic_demo','Synthetic detector test completed.','confirmed_synthetic_injection')
        review(engine,demo,3,'reopen','synthetic_demo','Exercise reopening; this is not an actual institutional investigation.')
        review(engine,demo,4,'resolve','synthetic_demo','Rechecked synthetic evidence and retained test conclusion.','confirmed_synthetic_injection')
        snap=export_files(engine,output/'desk')
    finally:engine.dispose()
    (fixture_dir/'calendar.json').write_text(json.dumps(list(map(str,fixtures[0]['calendar'])),indent=2),encoding='utf-8')
    (fixture_dir/'policy.json').write_text(json.dumps(asdict(Policy()),indent=2),encoding='utf-8')
    write_csv(output/'synthetic_benchmarks.csv',benchmarks);write_csv(output/'public_metrics.csv',public['metrics'])
    report={'status':'completed','module':'M9','request':request,'request_sha256':hashlib.sha256(raw).hexdigest(),
            'provenance':provenance,'public':{k:v for k,v in public.items() if k not in ('cases','metrics')},
            'public_case_count':len(public['cases']),'public_category_counts':dict(Counter(c['category'] for c in public['cases'])),
            'public_cases':public['cases'],'synthetic_benchmarks':benchmarks,
            'synthetic_case_count':sum(len(f['report']['cases']) for f in fixtures),
            'ledger':{'file':'investigations.db','cases':len(snap['cases']),'events':len(snap['events']),
                      'integrity_verified':snap['integrity_verified'],'idempotent_replay_inserted':replayed['inserted'],
                      'synthetic_demo_case':demo,'public_investigations_automatically_resolved':0},
            'limitations':public['limitations']+[snap['limitations'],
                'Synthetic datasets and review actors are demonstration fixtures, not actual institutional events or authenticated reviewer actions.',
                'Snapshot HTML is a read-only desk; ledger changes require the explicit CLI/API. Live alerts, authentication and final application integration are outside this milestone.',
                'M9 is an explicit batch/replay workflow; the existing daily cloud ingestion schedule is unchanged.']}
    (output/'report.json').write_text(json.dumps(report,indent=2,allow_nan=False),encoding='utf-8')
    return report
