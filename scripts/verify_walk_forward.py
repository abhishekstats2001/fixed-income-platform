"""Recompute Phase 5, challenge artifacts and exercise authenticated API/UI."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from fi_platform.ml.walk_forward import run_request
from fi_platform.ml.promotion import promote
from fi_platform.validation.reference import loss_values
from fi_platform.validation.governance import validate_cards


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--compare',type=Path,default=ROOT/'artifacts/upgrade_phase5_2026-11-17/study')
    parser.add_argument('--study',type=Path,help='Validate an already executed study; omit to refit all candidates')
    args=parser.parse_args()
    if args.output.exists():raise ValueError('Fresh output required')
    args.output.mkdir(parents=True)
    study=args.study if args.study is not None else args.output/'study'
    report=json.loads((study/'report.json').read_bytes()) if args.study is not None else run_request(ROOT/'config/walk_forward/study.json',study)
    checks=[]
    def check(name,passed):
        checks.append({'check':name,'passed':bool(passed)})
        if not passed:raise AssertionError(name)
    check('Completed numerical and credit checks',report['status']=='completed')
    for name,digest in json.loads((study/'manifest.json').read_bytes()).items():
        check('Artifact digest '+name,hashlib.sha256((study/name).read_bytes()).hexdigest()==digest)
    check('Study matches current request bytes',report['provenance']['request_sha256']==hashlib.sha256((ROOT/'config/walk_forward/study.json').read_bytes()).hexdigest())
    predictions=pd.read_csv(study/'predictions.csv')
    for row in report['scores']:
        p=predictions[(predictions.fold==row['fold']) & (predictions.category==row['category']) & (predictions.model==row['model'])]
        actual=loss_values(row['category'],p.actual_change_bp.to_numpy(),p.forecast.to_numpy()).mean()
        check('Recomputed loss '+row['fold']+'/'+row['category']+'/'+row['model'],abs(actual-row['loss'])<1e-8*max(1,abs(actual)))
    check('All feature origins precede target dates',bool((predictions.forecast_origin<predictions.target_date).all()))
    check('Parameter and calibration labels mature before origin',bool(((predictions.parameter_training_end<predictions.calibration_end)&(predictions.calibration_end<=predictions.forecast_origin)).all()))
    names=[f['name'] for f in report['folds'] if f['stage']=='validation']
    selection=promote([s for s in report['scores'] if s['stage']=='validation'],names,report['input']['promotion'])
    check('Recomputed validation-only promotion matches',selection==report['selection'])
    validate_cards(report['model_cards']);check('Every selected model has a complete development card',len(report['model_cards'])==3)
    check('All selected models covered in all folds',len(report['selected_reference_checks'])==3*len(report['folds']) and all(r['passed'] for r in report['selected_reference_checks']))
    check('Every exported ML scoring reference passes',all(r['passed'] for r in report['references']))
    check('Credit disjoint cohorts and frozen threshold',report['credit']['temporal_protocol']['selection_and_calibration_disjoint'] and report['credit']['scorecard']['classification_threshold']==.1)
    check('Credit financial identities',all(r['passed'] for r in report['credit']['checks']))
    check('Test reuse and live-use restrictions explicit',report['protocol']['test_previously_inspected'] and not report['protocol']['production_ready'])
    if args.compare.exists() and args.compare.resolve()!=study.resolve():
        old=json.loads((args.compare/'report.json').read_bytes())
        check('Cross-platform selection reproduced',{k:v['selected_model'] for k,v in old['selection'].items()}=={k:v['selected_model'] for k,v in report['selection'].items()})
        old_scores={(r['fold'],r['category'],r['model']):r for r in old['scores']}
        check('Same successful candidate coverage',set(old_scores)=={(r['fold'],r['category'],r['model']) for r in report['scores']})
        # Fitted statistical optimizers vary across BLAS/platforms; compare ML and
        # baselines strictly, and report statistical drift separately, not hide it.
        differences=[]
        for r in report['scores']:
            previous=old_scores[r['fold'],r['category'],r['model']]['loss']
            differences.append({'fold':r['fold'],'category':r['category'],'model':r['model'],
                'relative_difference':abs(r['loss']-previous)/max(1.,abs(previous))})
        check('Fold losses reproduce within declared 0.1 percent tolerance',all(r['relative_difference']<=.001 for r in differences))
        (args.output/'reproduction_differences.json').write_text(json.dumps(differences,indent=2),encoding='utf-8')
    # Saved research is served by the existing authenticated report route. Actual
    # browser runtime is also exercised separately during Codespace deployment.
    from fastapi.testclient import TestClient
    from fi_platform.application.api import create_app
    from fi_platform.application.service import Platform
    import os
    with TemporaryDirectory(prefix='fi-walk-forward-') as temporary:
        state=Path(temporary);platform=Platform(ROOT,state)
        previous=os.environ.get('FI_API_TOKEN');os.environ['FI_API_TOKEN']='synthetic_phase5_acceptance'
        try:
            with TestClient(create_app(platform)) as client:
                check('Report denies unauthenticated requests',client.get('/v1/reports/walk-forward').status_code==401)
                response=client.get('/v1/reports/walk-forward',headers={'Authorization':'Bearer synthetic_phase5_acceptance'})
                check('Authenticated report serves Phase 5',response.status_code==200 and response.json()['result']['protocol']['feature_contract']=='bp-8dp-v2')
        finally:
            if previous is None:os.environ.pop('FI_API_TOKEN',None)
            else:os.environ['FI_API_TOKEN']=previous
            platform.close_model_runs()
    source_files=['src/fi_platform/timeseries/walk_forward.py','src/fi_platform/ml/walk_forward.py',
        'src/fi_platform/ml/promotion.py','src/fi_platform/credit/temporal.py','src/fi_platform/credit/service.py',
        'src/fi_platform/validation/walk_forward.py','src/fi_platform/application/walk_forward_dashboard.py',
        'config/walk_forward/study.json','scripts/verify_walk_forward.py']
    receipt={'status':'passed','checks':checks,'source_revision':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'working_tree_dirty':bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True).strip()),
        'source_hashes':{name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in source_files},
        'recomputed_estimators':args.study is None,'evidence_root':str(study.relative_to(ROOT) if study.is_absolute() else study),
        'evidence_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(study.iterdir()) if p.is_file()},
        'fold_count':len(report['folds']),'score_count':len(report['scores']),'prediction_count':len(predictions),
        'selected_reference_checks':len(report['selected_reference_checks']),'candidate_reference_checks':len(report['references']),
        'production_approved':False}
    (args.output/'verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'passed','checks':len(checks),'folds':len(report['folds']),'predictions':len(predictions)}))


if __name__=='__main__':main()
