"""Daily cloud ingestion with immutable Git-persisted data and last-good pointers.

The SQLite working database is rebuilt per run, not committed as a growing
binary. Raw vintages, typed CSV snapshots, lineage and run receipts are durable.
"""
import hashlib
import json
from pathlib import Path
import shutil
from sqlalchemy import select
from fi_platform import database as db
from fi_platform.history import fetch_recorded,write_json
from fi_platform.monitoring import run_daily
from fi_platform.pipeline import immutable_write,utc_now
from fi_platform.reporting import export_dataset


def run_cloud(state: Path, output: Path, *, now=None, fetcher=fetch_recorded,
              code_revision='local', run_url='') -> dict:
    state,output=state.resolve(),output.resolve()
    if state==output or state.is_relative_to(output) or output.is_relative_to(state):
        raise ValueError('State and disposable run output must be separate directories')
    output.mkdir(parents=True,exist_ok=False)
    state.mkdir(parents=True,exist_ok=True)
    archive=state/'archive'
    before={p.relative_to(archive) for p in archive.rglob('*') if p.is_file()} if archive.exists() else set()
    engine=db.make_engine('sqlite:///'+(output/'monitor.db').as_posix())
    report={'status':'started','checked_at':(now or utc_now()).isoformat(),
            'code_revision':code_revision,'workflow_run_url':run_url}
    try:
        db.initialise(engine)
        daily=run_daily(engine,archive,now=now,fetcher=fetcher)
        report.update(daily)
        if daily.get('ingestion'):
            dataset_id=daily['ingestion']['dataset_id']
            with engine.connect() as conn:
                dataset=dict(conn.execute(select(db.datasets).where(db.datasets.c.dataset_id==dataset_id)).mappings().one())
            exports=export_dataset(engine,dataset_id,output/'exports')
            metadata={key:dataset[key] for key in ('dataset_id','raw_sha256','source_url','parser_version',
                'rules_json','is_synthetic','expected_year','source_rows')}
            metadata['raw_archive']='archive/'+dataset['raw_path'].replace('\\','/')
            write_json(output/'dataset.json',metadata)
            # A fresh dataset gets a complete immutable snapshot before the
            # last-success pointer changes. Partial exports cannot replace it.
            if daily['status']=='fresh':
                destination=state/'snapshots'/dataset_id
                files={'observations.csv':Path(exports['observations_csv']).read_bytes(),
                       'findings.csv':Path(exports['findings_csv']).read_bytes(),
                       'dataset.json':json.dumps(metadata,indent=2,sort_keys=True).encode()}
                for name,payload in files.items():immutable_write(destination/name,payload)
                report['snapshot']=destination.relative_to(state).as_posix()
                report['snapshot_sha256']={name:hashlib.sha256(payload).hexdigest() for name,payload in files.items()}
                write_json(state/'latest_success.json',report)
    except Exception as exc:
        # Only exception class: network/database messages can contain credentials.
        report.update(status='failed',error_type=type(exc).__name__)
        status_code=getattr(getattr(exc,'response',None),'status_code',None)
        if isinstance(status_code,int) and 100<=status_code<=599:report['http_status_code']=status_code
    finally:
        engine.dispose()
    report['cloud_finished_at']=utc_now().isoformat()
    write_json(output/'run.json',report)
    write_json(state/'latest_run.json',report)
    # Keep new raw files and receipts in the downloadable artifact too, even if
    # the later Git push fails. Existing archive data stays in the data branch.
    for source in archive.rglob('*') if archive.exists() else []:
        if source.is_file() and source.relative_to(archive) not in before:
            target=output/'archive_delta'/source.relative_to(archive)
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(source,target)
    previous=json.loads((state/'latest_success.json').read_text()) if (state/'latest_success.json').exists() else None
    latest_link=f"[{previous['snapshot']}/observations.csv]({previous['snapshot']}/observations.csv)" if previous else 'No successful snapshot yet'
    text=f'''# Daily Treasury data — cloud operation

Schedule: **23:37 UTC daily (05:07 IST); 05:37 UTC (11:07 IST) is the recovery slot**. Both are after the 18:00 New York cutoff in EST and EDT. The recovery slot skips after a recent fresh success. GitHub-hosted runner; no laptop needed.

| Check | Latest run |
|---|---|
| Status | **{report['status']}** |
| Checked at (UTC) | {report['checked_at']} |
| Expected latest publication | {report.get('expected_latest_date','unavailable')} |
| Latest complete publication in this run | {report.get('latest_complete_date','unavailable')} |
| Missing due dates | {len(report.get('missing_expected_dates',[])) if 'missing_expected_dates' in report else 'unavailable'} |
| Code revision | `{code_revision}` |

[Latest run details](latest_run.json). Workflow run: {run_url or 'local verification'}.

Last successful snapshot: {latest_link}

Last-success publication date: {previous.get('latest_complete_date') if previous else 'none'}.
If the latest run failed or needs review, this link deliberately remains on the
last successful snapshot; it is not evidence that the failed run was fresh.

`archive/` preserves public raw responses, import manifests and attempt/monitor
receipts. `snapshots/` preserves validated annual CSV versions and source metadata.
The runner's SQLite database is downloadable in its seven-day run artifact and
can be rebuilt from archived raw XML and the recorded source/rules/code revision.
It is not a permanent hosted database service. No passwords or employer data
belong here. Project code, historical research and notebooks remain on `main`.

Current snapshot covers the expected publication year's ten selected maturities.
The 2010–2025 research database remains separately on `main`. Weekend/holiday
runs need not receive a new observation. Scheduled starts may be delayed by GitHub.
'''
    (state/'README.md').write_text(text,encoding='utf-8')
    return report
