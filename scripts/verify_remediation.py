"""Reproduce the audited arithmetic defect and validate the versioned repair."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from datetime import datetime, timezone

import numpy as np
from threadpoolctl import threadpool_limits
from fi_platform.ml.service import run_request as ml_run, load_data
from fi_platform.ml.models import fit_model, predict
from fi_platform.validation.reference import feature_reference, tree_predict
from fi_platform.validation.service import run_request as validation_run

ROOT = Path(__file__).resolve().parents[1]


@threadpool_limits.wrap(limits=1)
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'artifacts/remediation')
    args = parser.parse_args()
    output = args.output.resolve()
    if output.exists():
        raise ValueError('Choose a fresh evidence directory')
    protected = ['data/history/demo.db', 'artifacts/history_audit/history_observations.csv',
                 'artifacts/m7_ml/study/report.json', 'artifacts/m8_validation/study/report.json',
                 'data/credit/synthetic_loans.csv', 'artifacts/m9_exceptions/study/investigations.db']
    hashes = lambda: {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in protected}
    before = hashes()
    output.mkdir(parents=True)
    comparisons = []
    for contract, filename in [('raw-v1','study.json'), ('bp-8dp-v2','study_stable.json')]:
        path = ROOT/'config/ml'/filename
        request = json.loads(path.read_bytes())
        panel, data, masks = load_data(request, path.parent)
        train = masks['train'] | masks['validation']
        model = fit_model('lightgbm_l7','mean',data.features[train],data.changes[train],feature_contract=contract)
        independent, _ = feature_reference(panel,data.source_indices,contract)
        a = predict(model,'mean',data.features[masks['test']])
        b = predict(model,'mean',independent[masks['test']])
        dump = model.booster_.dump_model(); dump['fi_feature_contract'] = contract
        c = tree_predict(dump,independent[masks['test']])
        delta = np.abs(a-b)
        comparisons.append({'feature_contract':contract,'max_feature_difference':float(np.max(np.abs(data.features-independent))),
                            'max_prediction_difference_bp':float(delta.max()),'affected_predictions':int(np.sum(delta>1e-8)),
                            'reference_tree_max_error':float(np.max(np.abs(c-b)))})
        if contract == 'bp-8dp-v2':
            assert delta.max() == 0 and np.max(np.abs(c-b)) < 1e-10
            # Tiny numerical perturbations of the canonical grid are invariant.
            for perturbation in [-1e-12,1e-12]:
                np.testing.assert_array_equal(a,predict(model,'mean',data.features[masks['test']]+perturbation))
    # The archived Windows defect is 0.879522 bp. Its exact manifestation can
    # vary across BLAS/platforms; the repaired contract must pass on each platform.
    m7 = ml_run(ROOT/'config/ml/study_stable.json',output/'ml')
    request = json.loads((ROOT/'config/validation/study.json').read_bytes())
    request['development_request'] = os.path.relpath(ROOT/'config/ml/study_stable.json',output)
    request['evidence_report'] = 'ml/report.json'
    request['evidence_sha256'] = hashlib.sha256((output/'ml/report.json').read_bytes()).hexdigest()
    for card in request['cards']:
        card['version'] = '2.0'
        card['feature_engineering'] += ' Apply bp-8dp-v2 precision before training and prediction.'
        if card['role']=='selected' and m7['selection'][card['category']]['model']!=card['estimator']:
            card['role']='challenger'
    # A changed feature contract may change VALIDATION selection. Cover every
    # selected model, rather than silently keeping only the legacy mean model.
    for category,selection in m7['selection'].items():
        if not any(c['category']==category and c['role']=='selected' for c in request['cards']):
            template=next(c for c in request['cards'] if c['category']==category).copy()
            template.update(model_id='M7-'+category.upper()+'-'+selection['model'].upper(),
                            estimator=selection['model'],role='selected',
                            conceptual_framework='Frozen validation-selected '+selection['model']+' with versioned causal features.',
                            parameter_estimation='Train/validation selection; frozen final refit. Separate exported-tree traversal.')
            request['cards'].append(template)
    path = output/'validation_request.json'
    path.write_text(json.dumps(request,indent=2)+'\n',encoding='utf-8')
    m8 = validation_run(path,output/'validation')
    assert all(c['status']=='pass' for c in m8['checks']),m8['checks']
    assert all(r['max_prediction_difference_bp']==0 for r in m8['roundoff_sensitivity'])
    assert not m8['decision']['live_approved']
    assert hashes()==before
    receipt = {'status':'passed','created_at_utc':datetime.now(timezone.utc).isoformat(),
               'arithmetic_comparison':comparisons,'feature_contract':'bp-8dp-v2',
               'legacy_issue_reproduced_here':comparisons[0]['affected_predictions']>0,
               'm7_selected_results':m7['heldout_findings']['selected_models'],
               'm8_checks':len(m8['checks']),'m8_decision':m8['decision'],
               'protected_inputs_unchanged':True,'protected_sha256':before,
               'limitations':['Fix applies to the measured arithmetic defect, not every possible rounding boundary.',
                              'Results remain retrospective research, not untouched holdout or live approval.',
                              'Historical raw-v1 artifacts are deliberately preserved and superseded for current application use.']}
    (output/'verification.json').write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':main()
