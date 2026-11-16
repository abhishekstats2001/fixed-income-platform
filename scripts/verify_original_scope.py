"""Check original-scope traceability against actual pytest and benchmark receipts.

This checks evidence coverage, not human understanding, economic validity, or
organizational independence. A reference to a passing test is not a proof that
every aspect of the referenced requirement was tested.
"""
import argparse
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked_path(root: Path, name: str) -> Path:
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        raise ValueError(f'Missing or out-of-project evidence: {name}')
    return path


def audit(root: Path, manifest: dict, junit: Path) -> dict:
    original = checked_path(root, manifest['original_specification'])
    if digest(original) != manifest['original_sha256']:
        raise ValueError('Original specification checksum mismatch')
    if manifest['schema_version'] != 1:
        raise ValueError('Unsupported acceptance schema')
    cases = list(ET.parse(junit).getroot().iter('testcase'))
    if not cases or any(any(c.find(tag) is not None for tag in ('failure', 'error', 'skipped')) for c in cases):
        raise ValueError('Acceptance requires executed tests with zero failures/errors/skips')
    executed = Counter()
    for case in cases:
        key = case.attrib['classname'].replace('.', '/') + '.py::' + case.attrib['name'].split('[', 1)[0]
        executed[key] += 1
    seen = set()
    records = []
    files = {manifest['original_specification']: digest(original)}
    for row in manifest['requirements']:
        if row['id'] in seen or not row['requirement'].strip() or not row['validation_method'].strip():
            raise ValueError('Duplicate or incomplete requirement record')
        seen.add(row['id'])
        for name in [*row['implementation'], row['methodology']]:
            files[name] = digest(checked_path(root, name))
        if not row['tests']:
            raise ValueError(f'No execution evidence mapped: {row["id"]}')
        for reference in row['tests']:
            filename, name = reference.split('::')
            path = checked_path(root, filename)
            functions = {n.name for n in ast.walk(ast.parse(path.read_text(encoding='utf-8-sig'))) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
            if name not in functions or not executed[reference]:
                raise ValueError(f'Mapped test absent or not executed: {reference}')
            files[filename] = digest(path)
        records.append({'id': row['id'], 'area': row['area'], 'status': 'mapped_tests_passed',
                        'test_references': row['tests'], 'boundary': row['boundary']})
    for item in manifest['deliverables']:
        if item['id'] in seen:
            raise ValueError('Duplicate deliverable identifier')
        seen.add(item['id'])
        files[item['path']] = digest(checked_path(root, item['path']))
    return {'status': 'passed', 'created_at_utc': datetime.now(timezone.utc).isoformat(),
            'requirement_rows': len(records), 'areas': dict(Counter(r['area'] for r in records)),
            'deliverable_categories_present': len(manifest['deliverables']),
            'executed_test_cases': len(cases), 'junit_sha256': digest(junit),
            'requirements': records, 'evidence_sha256': files,
            'external_acceptance': manifest['external_acceptance'],
            'meaning': 'Mapped evidence exists and referenced tests actually passed. Not a weighted completion percentage, exhaustive proof, human signoff or production approval.'}


def check_benchmarks(folder: Path) -> dict:
    reports = {}
    for name in ('m3', 'm4', 'm5', 'm6', 'm7', 'm8', 'm9', 'm10'):
        path = folder / f'{name}-benchmarks' / 'verification.json'
        report = json.loads(path.read_text(encoding='utf-8-sig'))
        if report.get('status') != 'passed':
            raise ValueError(f'{name} benchmark did not pass')
        reports[name] = {'sha256': digest(path), 'status': report['status']}
    path = folder / 'remediation-ci' / 'verification.json'
    report = json.loads(path.read_text(encoding='utf-8-sig'))
    if report.get('status') != 'passed' or report.get('feature_contract') != 'bp-8dp-v2' or not report.get('protected_inputs_unchanged'):
        raise ValueError('Current feature-contract revalidation did not pass')
    reports['current_repaired_study'] = {'sha256': digest(path), 'status': report['status']}
    path = folder / 'sql-verification.json'
    report = json.loads(path.read_text(encoding='utf-8-sig'))
    if report['archive_before'] != report['archive_after'] or not report['savepoint_rollback_verified'] or not report['outer_rollback_removed_temp_table']:
        raise ValueError('SQL rollback/preservation checks failed')
    reports['sql'] = {'sha256': digest(path), 'status': 'passed'}
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--junit', required=True, type=Path)
    parser.add_argument('--benchmarks-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    source = root / 'docs/specification/acceptance.json'
    report = audit(root, json.loads(source.read_text(encoding='utf-8')), args.junit)
    report['manifest_sha256'] = digest(source)
    report['benchmarks'] = check_benchmarks(args.benchmarks_root)
    report['checkout_sha'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip()
    report['working_tree_dirty'] = bool(subprocess.check_output(['git', 'status', '--porcelain'], cwd=root, text=True).strip())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: report[k] for k in ('status', 'requirement_rows', 'deliverable_categories_present', 'executed_test_cases', 'checkout_sha', 'working_tree_dirty')}))


if __name__ == '__main__':
    main()
