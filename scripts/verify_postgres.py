"""Real PostgreSQL migration, replay, value parity and EXPLAIN ANALYZE evidence."""
import json,os
from pathlib import Path
import psycopg
from sqlalchemy import URL,select,text,func
from fi_platform import database as db
from fi_platform.history import write_json
from fi_platform.migrations import upgrade,versions,LATEST
from fi_platform.pipeline import ingest,summary


def local_url():
    if os.environ.get('FI_TEST_DATABASE_URL'):
        return os.environ['FI_TEST_DATABASE_URL']
    password=Path('.runtime/pg_password.txt').read_text(encoding='ascii')
    database=os.environ.get('FI_LOCAL_VALIDATION_DB','fi_validation')
    with psycopg.connect(host='127.0.0.1',port=55432,user='fi_local',password=password,dbname='postgres',autocommit=True) as conn:
        if not conn.execute('SELECT 1 FROM pg_database WHERE datname=%s',(database,)).fetchone():
            conn.execute(psycopg.sql.SQL('CREATE DATABASE {}').format(psycopg.sql.Identifier(database)))
    return URL.create('postgresql+psycopg',username='fi_local',password=password,host='127.0.0.1',port=55432,database=database)


def main():
    root=Path(__file__).resolve().parents[1]
    out=root/'artifacts/completion/postgres'
    engine=db.make_engine(local_url())
    sqlite=db.make_engine('sqlite:///'+(root/'data/history/demo.db').as_posix())
    receipt=json.loads((root/'artifacts/history_audit/replay_verification.json').read_text())
    report=json.loads((root/receipt['history_report'].replace('\\','/')).read_text())
    with engine.connect() as conn:
        from sqlalchemy import inspect
        current=conn.execute(select(func.max(versions.c.version))).scalar() if inspect(conn).has_table('schema_migrations') else 0
    upgrade(engine,target=max(current or 0,1))
    ingested=[]
    for year in report['years']:
        with sqlite.connect() as conn:
            dataset=conn.execute(select(db.datasets).where(db.datasets.c.dataset_id==year['dataset_id'])).mappings().one()
        result=ingest(engine,(root/'data/history'/dataset['raw_path']).read_bytes(),dataset['source_url'],out/'ingestion',expected_year=year['year'])
        assert result['dataset_id']==year['dataset_id']
        ingested.append(result)
    before=summary(engine)['counts']
    upgrade(engine)
    after=summary(engine)['counts']
    assert before==after
    with engine.connect() as conn:
        pg_rows=list(conn.execute(select(db.observations).order_by(*db.observations.primary_key.columns)))
        server=conn.execute(text('SELECT version()')).scalar_one()
    ids=[y['dataset_id'] for y in report['years']]
    with sqlite.connect() as conn:
        sqlite_rows=list(conn.execute(select(db.observations).where(db.observations.c.dataset_id.in_(ids)).order_by(*db.observations.primary_key.columns)))
    assert pg_rows==sqlite_rows
    day_id=report['years'][-1]['dataset_id']
    sql='\n'.join(line for line in (root/'sql/analysis.sql').read_text().splitlines() if not line.lstrip().startswith('--'))
    queries=[q.strip() for q in sql.split(';') if q.strip()]
    plans=[]
    with engine.begin() as conn:
        conn.execute(text('ANALYZE observations'))
        conn.execute(text('ANALYZE market_series'))
        for number,query in enumerate(queries,1):
            rows=conn.execute(text(query),{'dataset_id':day_id}).fetchall()
            plan=conn.execute(text('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) '+query),{'dataset_id':day_id}).scalar_one()
            plans.append({'query':number,'row_count':len(rows),'plan':plan})
        query='SELECT * FROM observations WHERE dataset_id=:dataset_id AND observed_on=:day'
        from datetime import date
        binds={'dataset_id':day_id,'day':date(2025,12,31)}
        normal=conn.execute(text('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) '+query),binds).scalar_one()
        # Transaction-local comparison only; no global planner settings are changed.
        conn.execute(text('SET LOCAL enable_indexscan=off'))
        conn.execute(text('SET LOCAL enable_bitmapscan=off'))
        sequential=conn.execute(text('EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) '+query),binds).scalar_one()
    write_json(out/'verification.json',{'server':server,'selected_datasets':len(ids),'identical_observations':len(pg_rows),
        'schema_version':LATEST,'initial_schema_version':current,'populated_schema_upgrade_from':max(current or 0,1),
        'migration_preserved_counts':before==after,'before':before,'after':after,
        'queries':plans,'date_lookup_index_plan':normal,'date_lookup_sequential_comparison':sequential,
        'timing_note':'One warm local execution, not a production latency SLA or statistically controlled benchmark.',
        'runtime':'127.0.0.1:55432; password-authenticated project-only cluster; no system service'})
    print(json.dumps({'datasets':len(ids),'identical_rows':len(pg_rows),'query_rows':[p['row_count'] for p in plans],'schema_version':LATEST}))


if __name__=='__main__':
    main()
