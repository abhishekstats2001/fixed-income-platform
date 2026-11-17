"""Final research acceptance: executed evidence, exact source and preserved bytes."""
import argparse,json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'src'))
from fi_platform.validation.upgrade_acceptance import (
    load_registry,check_receipt,junit_results,verify_test_mapping,verify_archives,
    verify_learning,verify_notebook,build_snapshot,contained,digest)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--junit',type=Path,required=True)
    parser.add_argument('--benchmarks-root',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--require-clean',action='store_true');args=parser.parse_args()
    if args.output.exists():raise ValueError('Choose a fresh acceptance output file')
    sha=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    dirty=bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip())
    if args.require_clean and dirty:raise ValueError('Clean checkout required for release acceptance')
    registry=load_registry(ROOT);tests,names=junit_results(args.junit);verify_test_mapping(registry,names)
    old,old_names=junit_results(ROOT/'artifacts/upgrade_phase5_2026-11-17/test-results.xml')
    if not old_names.issubset(names) or tests['tests']<old['tests']:raise ValueError('Original regression tests missing')
    checks=[]
    def check(name,value):
        checks.append({'check':name,'passed':bool(value)})
        if not value:raise AssertionError(name)
    check('All required named tests executed without failures/errors/skips',True)
    check('Phase 5 regression test functions retained',True)
    benchmarks=[]
    for key,spec in registry['receipts'].items():
        path=contained(args.benchmarks_root,spec['fresh']);r=json.loads(path.read_bytes())
        count=check_receipt(r,spec['checks'],revision=sha,require_clean=args.require_clean)
        for name,expected in r['source_hashes'].items():
            if digest(contained(ROOT,name))!=expected:raise ValueError('Stale benchmark source: '+name)
        if key=='temporal':
            if r.get('recomputed_estimators') is not True:raise ValueError('Full temporal refit required')
            evidence_root=path.parent/'study'
        else:evidence_root=path.parent
        for name,expected in r.get('evidence_sha256',{}).items():
            if digest(contained(evidence_root,name))!=expected:raise ValueError('Changed benchmark output: '+name)
        check(key+' fresh benchmark/source/artifact evidence',True)
        benchmarks.append({'family':key,'checks':count,'sha256':digest(path),'source_revision':r['source_revision'],
            'working_tree_dirty':r['working_tree_dirty'],'fresh_execution':True})
    archives=verify_archives(ROOT);check('All prior archived bytes unchanged',True)
    learning=verify_learning(ROOT);check('Eleven major chapters have twelve learning elements',True)
    snapshot=build_snapshot(ROOT);saved=json.loads((ROOT/'artifacts/upgrade_phase6_2026-11-17/capability_snapshot.json').read_bytes())
    check('Saved inventory matches registry and archived evidence exactly',saved==snapshot)
    notebooks=[]
    for stem,plots in [('10_Phase1_Short_Rate_Models',8),('11_Phase2_Derivatives',9),
                       ('12_Phase3_Portfolio_Risk',11),('13_Phase4_Model_Application',5),
                       ('14_Phase5_Walk_Forward',8),('15_Phase6_Interview_and_Evidence',4)]:
        notebooks.append(verify_notebook(ROOT,stem,plots));check(stem+' executed notebook and HTML hashes',True)
    from interview_demo import run_demo
    demo=run_demo();check('From-scratch interview numerical exercises',demo['status']=='passed' and len(demo['checks'])==12)
    # The freshly executed notebook is separately rerun in the notebook CI job.
    # This gate checks the committed notebook's execution evidence and exact bytes.
    from tempfile import TemporaryDirectory
    from fastapi.testclient import TestClient
    from fi_platform.application.api import create_app
    from fi_platform.application.service import Platform
    with TemporaryDirectory(prefix='fi-final-acceptance-') as tmp:
        platform=Platform(ROOT,Path(tmp))
        with TestClient(create_app(platform,api_token='synthetic_acceptance_only')) as client:
            check('Evidence endpoint rejects unauthenticated requests',client.get('/v1/reports/upgrade-evidence').status_code==401)
            result=client.get('/v1/reports/upgrade-evidence',headers={'Authorization':'Bearer synthetic_acceptance_only'})
            check('Authenticated evidence is the verified snapshot',result.status_code==200 and result.json()['result']==saved)
    coverage_path=args.junit.parent/'coverage.json'
    coverage=json.loads(coverage_path.read_bytes())['totals']
    check('Measured combined coverage at least existing 80 percent gate',coverage['percent_covered']>=80)
    sources=['src/fi_platform/validation/upgrade_acceptance.py','scripts/verify_upgrade_acceptance.py','scripts/interview_demo.py',
        'src/fi_platform/application/evidence_dashboard.py','src/fi_platform/application/dashboard.py','src/fi_platform/application/service.py',
        'config/validation/upgrade_acceptance.json','config/validation/upgrade_archive_baseline.json']
    report={'status':'passed','scope':'Final upgrade research acceptance; hosted security/container/publication are separate release gates',
        'source_revision':sha,'working_tree_dirty':dirty,'checks':checks,'executed_tests':tests,'new_tests_since_phase5':tests['tests']-old['tests'],
        'coverage':coverage,'capabilities':len(registry['capabilities']),'benchmarks':benchmarks,'archive_preservation':archives,
        'learning':learning,'notebooks':notebooks,'interview_exercises':demo,
        'source_hashes':{p:digest(ROOT/p) for p in sources},'junit_sha256':digest(args.junit),'coverage_sha256':digest(coverage_path),
        'production_ready':False,'organizationally_independent_approval':False,
        'release_gates':'Exact-revision CI job conclusions, security/advisory reports, deployed Codespace and published asset hashes must also be verified; this local/CI script does not manufacture them.'}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps({'status':'passed','checks':len(checks),'tests':tests['tests'],'capabilities':len(registry['capabilities']),'preserved_files':archives['preserved_files']}))


if __name__=='__main__':main()
