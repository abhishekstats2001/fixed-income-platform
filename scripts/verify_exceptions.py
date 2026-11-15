"""Reproduce M9 archived public flags, controlled injections and ledger evidence."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from fi_platform import __version__
from fi_platform.database import make_engine
from fi_platform.exceptions.detector import Policy, standardized
from fi_platform.exceptions.ledger import export_ledger
from fi_platform.exceptions.service import run_request

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, default=ROOT/'artifacts/m9_exceptions')
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Choose a fresh benchmark directory')
    inputs = [ROOT/p for p in ('data/history/demo.db', 'artifacts/history_audit/history_observations.csv')]
    hashes = lambda: {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    before = hashes()
    report = run_request(ROOT/'config/exceptions/study.json', args.output/'study')
    controls = report['synthetic_benchmarks']
    assert len(controls) == 10 and all(c['detected'] for c in controls)
    required = {'day_over_day_move', 'zscore_breach', 'abnormal_change', 'curve_slope_change',
                'missing_observation', 'stale_candidate', 'duplicate_observation', 'maturity_inconsistency'}
    assert {c['expected_category'] for c in controls} == required
    assert all(not c['is_synthetic'] and c['investigation_status'] == 'open' for c in report['public_cases'])
    assert report['ledger']['idempotent_replay_inserted'] == 0
    engine = make_engine('sqlite:///' + (args.output/'study/investigations.db').resolve().as_posix())
    try:
        snapshot = export_ledger(engine)
    finally:
        engine.dispose()
    demo = report['ledger']['synthetic_demo_case']
    history = [e for e in snapshot['events'] if e['case_id'] == demo]
    assert [e['action'] for e in history] == ['detected', 'start_review', 'comment', 'resolve', 'reopen', 'resolve']
    assert history[-1]['resolution'] == 'confirmed_synthetic_injection'
    assert all(c['investigation_status'] == 'open' for c in snapshot['cases'] if not c['is_synthetic'])
    assert standardized(8., [2., 2., 2.], Policy(minimum_history=3))[:2] == (6., 6.)
    assert before == hashes()
    receipt = {'status': 'passed', 'module': 'M9', 'package_version': __version__,
               'created_at_utc': datetime.now(timezone.utc).isoformat(),
               'source_rows': report['provenance']['input_rows'],
               'expected_calendar_dates': report['provenance']['expected_calendar_dates'],
               'public_case_count': report['public_case_count'], 'public_category_counts': report['public_category_counts'],
               'required_rule_categories_verified': sorted(required), 'synthetic_scenarios_passed': len(controls),
               'synthetic_case_count': report['synthetic_case_count'], 'ledger': report['ledger'],
               'synthetic_demo_history_events': len(history), 'archived_inputs_unchanged': True,
               'input_sha256': before, 'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               'limitations': report['limitations']}
    (args.output/'verification.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
    print(json.dumps({k: receipt[k] for k in ('status', 'public_case_count', 'public_category_counts', 'synthetic_scenarios_passed', 'ledger')}, indent=2))


if __name__ == '__main__':
    main()
