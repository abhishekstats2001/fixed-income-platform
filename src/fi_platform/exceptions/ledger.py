"""Transactional investigation ledger with optimistic versions and event hashes."""
from datetime import datetime,timezone
import json
from sqlalchemy import (MetaData,Table,Column,String,Integer,Text,Boolean,ForeignKey,
                        CheckConstraint,select,update,insert)
from .detector import canonical,digest

metadata=MetaData()
schema_versions=Table('exception_schema_versions',metadata,
                      Column('version',Integer,primary_key=True),Column('applied_at',String(40),nullable=False))
batches=Table('exception_batches',metadata,Column('batch_id',String(64),primary_key=True),
              Column('manifest_json',Text,nullable=False),Column('created_at',String(40),nullable=False))
cases=Table('exception_cases',metadata,Column('case_id',String(64),primary_key=True),
            Column('batch_id',ForeignKey('exception_batches.batch_id'),nullable=False),
            Column('evidence_json',Text,nullable=False),Column('evidence_hash',String(64),nullable=False),
            Column('is_synthetic',Boolean,nullable=False),Column('status',String(20),nullable=False),
            Column('version',Integer,nullable=False),Column('last_hash',String(64),nullable=False),
            CheckConstraint("status IN ('open','in_review','resolved')"),CheckConstraint('version >= 0'))
events=Table('exception_events',metadata,Column('case_id',ForeignKey('exception_cases.case_id'),primary_key=True),
             Column('version',Integer,primary_key=True),Column('event_json',Text,nullable=False),
             Column('event_hash',String(64),nullable=False))


def now():return datetime.now(timezone.utc).isoformat()


def initialize(engine):
    if engine.dialect.name not in ('sqlite','postgresql'):raise ValueError('SQLite or PostgreSQL required')
    metadata.create_all(engine)
    # Adopt existing ledgers without rewriting cases/events. Upgrades are forward-only.
    with engine.begin() as conn:
        versions=list(conn.execute(select(schema_versions.c.version)).scalars())
        if any(v!=1 for v in versions):raise ValueError('Unsupported exception schema version')
        if not versions:
            if engine.dialect.name=='postgresql':
                from sqlalchemy.dialects.postgresql import insert as safe_insert
            else:
                from sqlalchemy.dialects.sqlite import insert as safe_insert
            conn.execute(safe_insert(schema_versions).values(version=1,applied_at=now()).on_conflict_do_nothing())


def event_payload(case_id,version,action,actor,note,status,resolution,previous_hash,evidence_hash,timestamp):
    return dict(case_id=case_id,version=version,action=action,actor=actor,note=note,status=status,resolution=resolution,
                previous_hash=previous_hash,evidence_hash=evidence_hash,timestamp=timestamp)


def import_run(engine,report):
    manifest={k:report[k] for k in ('detector_version','policy_id','snapshot_id','is_synthetic','start','end')}
    batch_id=digest(manifest);added=0
    with engine.begin() as conn:
        existing=conn.execute(select(batches).where(batches.c.batch_id==batch_id)).mappings().first()
        if existing:
            if existing['manifest_json']!=canonical(manifest):raise ValueError('Batch identity collision')
            saved=list(conn.execute(select(cases).where(cases.c.batch_id==batch_id)).mappings())
            incoming={c['case_id']:c for c in report['cases']}
            if len(incoming)!=len(report['cases']) or set(incoming)!={c['case_id'] for c in saved}:raise ValueError('Replay changed case set')
            for row in saved:
                _,evidence,_=_verified(conn,row['case_id'])
                clean=lambda c:{k:v for k,v in c.items() if k!='timestamp'}
                if clean(evidence)!=clean(incoming[row['case_id']]):raise ValueError('Replay changed immutable evidence')
            return {'batch_id':batch_id,'inserted':0,'replayed':True}
        conn.execute(insert(batches).values(batch_id=batch_id,manifest_json=canonical(manifest),created_at=now()))
        for evidence in report['cases']:
            if evidence['is_synthetic']!=report['is_synthetic'] or evidence['investigation_status']!='open':raise ValueError('Invalid source/status evidence')
            body=canonical(evidence);h=digest(evidence);case_id=evidence['case_id']
            event=event_payload(case_id,0,'detected','system','Detected candidate; not confirmed.','open',None,'0'*64,h,now())
            eh=digest(event)
            conn.execute(insert(cases).values(case_id=case_id,batch_id=batch_id,evidence_json=body,evidence_hash=h,
                                              is_synthetic=evidence['is_synthetic'],status='open',version=0,last_hash=eh))
            conn.execute(insert(events).values(case_id=case_id,version=0,event_json=canonical(event),event_hash=eh));added+=1
    return {'batch_id':batch_id,'inserted':added,'replayed':False}


def _verified(conn,case_id):
    case=conn.execute(select(cases).where(cases.c.case_id==case_id)).mappings().first()
    if case is None:raise ValueError('Unknown case')
    evidence=json.loads(case['evidence_json'])
    if digest(evidence)!=case['evidence_hash']:raise ValueError('Evidence integrity failure')
    if evidence['case_id']!=case_id or evidence['is_synthetic']!=case['is_synthetic']:
        raise ValueError('Case identity/source integrity failure')
    history=[];previous='0'*64
    for row in conn.execute(select(events).where(events.c.case_id==case_id).order_by(events.c.version)).mappings():
        event=json.loads(row['event_json'])
        if (row['version']!=len(history) or event['version']!=row['version'] or event['case_id']!=case_id
            or event['previous_hash']!=previous or event['evidence_hash']!=case['evidence_hash'] or digest(event)!=row['event_hash']):
            raise ValueError('Event history integrity failure')
        previous=row['event_hash'];history.append(event)
    if not history or case['version']!=len(history)-1 or case['last_hash']!=previous or case['status']!=history[-1]['status']:
        raise ValueError('Case/history state mismatch')
    return dict(case),evidence,history


def review(engine,case_id,expected_version,action,actor,note,resolution=None):
    if type(expected_version) is not int or expected_version<0:raise ValueError('Expected version must be a nonnegative integer')
    if not isinstance(actor,str) or not actor.strip() or not isinstance(note,str) or not note.strip():raise ValueError('Actor and investigation note required')
    if action not in ('start_review','comment','resolve','reopen'):raise ValueError('Unknown review action')
    allowed_resolutions=('confirmed_data_error','valid_market_move','false_positive','confirmed_synthetic_injection')
    if (action=='resolve' and resolution not in allowed_resolutions) or (action!='resolve' and resolution is not None):raise ValueError('Invalid resolution/action')
    with engine.begin() as conn:
        case,evidence,history=_verified(conn,case_id)
        if case['version']!=expected_version:raise ValueError('Stale case version; reload before reviewing')
        status=case['status']
        if action=='start_review':
            if status!='open':raise ValueError('Only an open case can start review')
            status='in_review'
        elif action=='resolve':
            if status!='in_review':raise ValueError('Resolve requires an active investigation')
            if resolution=='confirmed_synthetic_injection' and not case['is_synthetic']:raise ValueError('Synthetic resolution forbidden for public history')
            if case['is_synthetic'] and resolution=='confirmed_data_error':raise ValueError('Use explicit synthetic resolution for synthetic evidence')
            status='resolved'
        elif action=='reopen':
            if status!='resolved':raise ValueError('Only a resolved case can reopen')
            status='in_review'
        version=expected_version+1
        event=event_payload(case_id,version,action,actor.strip(),note.strip(),status,resolution,case['last_hash'],case['evidence_hash'],now())
        h=digest(event)
        result=conn.execute(update(cases).where(cases.c.case_id==case_id,cases.c.version==expected_version).values(status=status,version=version,last_hash=h))
        if result.rowcount!=1:raise ValueError('Concurrent review conflict; reload case')
        conn.execute(insert(events).values(case_id=case_id,version=version,event_json=canonical(event),event_hash=h))
    return event


def export_ledger(engine):
    records=[];history=[]
    with engine.connect() as conn:
        identifiers=list(conn.execute(select(cases.c.case_id).order_by(cases.c.case_id)).scalars())
        for case_id in identifiers:
            case,evidence,ev=_verified(conn,case_id)
            records.append({**evidence,'investigation_status':case['status'],'version':case['version'],'last_event_hash':case['last_hash']})
            history.extend(ev)
    return {'cases':records,'events':history,'integrity_verified':True,
            'limitations':'Application appends events transactionally; hash chains detect ordinary modification, not an administrator rewriting the whole database. Actor labels are user supplied, not authenticated identities.'}
