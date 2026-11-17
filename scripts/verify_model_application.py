"""Executed Phase 4 HTTP -> engine -> metadata -> retrieval/artifact acceptance."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fastapi.testclient import TestClient
from sqlalchemy import select
from fi_platform.application.api import create_app
from fi_platform.application.service import Platform
from fi_platform.migrations import versions


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.output.exists():raise ValueError('Choose a new evidence directory')
    args.output.mkdir(parents=True)
    checks=[];summaries=[]
    def check(name,value):
        checks.append({'check':name,'passed':bool(value)})
        if not value:raise AssertionError(name)
    with TemporaryDirectory(prefix='fi-phase4-') as temporary:
        platform=Platform(ROOT,Path(temporary)/'state')
        with TestClient(create_app(platform,api_token='isolated-phase4-verification')) as client:
            check('unauthenticated_rejected',client.get('/v1/model-studies').status_code==401)
            client.headers['Authorization']='Bearer isolated-phase4-verification'
            check('three_registered_studies',len(client.get('/v1/model-studies').json()['studies'])==3)
            requests=[{'kind':'short_rates','paths':100,'steps':16}, {'kind':'derivatives','paths':100},
                      {'kind':'portfolio_risk','simulations':32,'history_rows':40,'lookback':20}]
            for request in requests:
                kind=request['kind'];started=time.perf_counter()
                response=client.post('/v1/model-runs',json=request)
                check(kind+'_typed_http_success',response.status_code==200)
                result=response.json()
                check(kind+'_engine_completed',result['status'] in ('completed','review_required'))
                check(kind+'_research_only',not result['live_approved'] and result['use']=='research_only')
                report=result['report']
                check(kind+'_input_provenance',report['config_sha256']==result['config_sha256'])
                check(kind+'_http_retrieval',client.get('/v1/model-runs/'+result['run_id']).json()==result)
                download=client.get('/v1/model-runs/'+result['run_id']+'/artifacts/report.json').json()
                check(kind+'_report_hash',hashlib.sha256(download['text'].encode()).hexdigest()==result['artifacts']['report.json'])
                check(kind+'_archived_reference_label','not a revalidation' in result['reference']['scope'])
                target=args.output/'runs'/kind
                shutil.copytree(platform.model_runs()._path(result['run_id']),target)
                (target/'response.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
                summaries.append({'kind':kind,'status':result['status'],'run_id':result['run_id'],
                                  'seconds':time.perf_counter()-started,'artifacts':len(result['artifacts']),
                                  'config_sha256':result['config_sha256']})
            check('bounded_request_rejected',client.post('/v1/model-runs',json={'kind':'short_rates','paths':1000000}).status_code==422)
            check('no_path_input',client.post('/v1/model-runs',json={'kind':'short_rates','output':'../../file'}).status_code==422)
            check('list_saved_runs',len(client.get('/v1/model-runs').json()['runs'])==3)
            with platform.model_runs().engine.connect() as conn:
                check('schema_v3',list(conn.execute(select(versions.c.version).order_by(versions.c.version)).scalars())==[1,2,3])
        restarted=Platform(ROOT,platform.state)
        check('restart_retains_runs',len(restarted.model_runs().list()['runs'])==3)
        restarted.model_runs().engine.dispose();platform.model_runs().engine.dispose()
    source_files=['application/api.py','application/service.py','application/client.py','application/dashboard.py',
                  'application/model_contracts.py','application/model_service.py','application/model_dashboard.py',
                  'model_storage.py','migrations.py']
    sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True))
    result={'status':'passed','checks':checks,'runs':summaries,'source_revision':sha,'working_tree_dirty':dirty,
            'source_hashes':{'src/fi_platform/'+name:hashlib.sha256((ROOT/'src/fi_platform'/name).read_bytes()).hexdigest() for name in source_files},
            'limitations':['In-process HTTP acceptance; real network/container smoke is a separate CI job.',
                           'Synthetic scenarios and bounded synchronous execution, not load/HA certification.',
                           'Archived numerical references are not independent human approval or per-request revalidation.']}
    result['evidence_sha256']={p.relative_to(args.output).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(args.output.rglob('*')) if p.is_file()}
    (args.output/'verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':result['status'],'checks':len(checks),'runs':summaries}))


if __name__=='__main__':main()
