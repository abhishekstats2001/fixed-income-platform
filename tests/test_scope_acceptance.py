"""Negative controls: a coverage claim must fail if its evidence is missing/bad."""
import copy
import hashlib
import importlib.util
from pathlib import Path

import pytest

spec = importlib.util.spec_from_file_location('scope_verifier', Path(__file__).resolve().parents[1] / 'scripts/verify_original_scope.py')
verifier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(verifier)


@pytest.fixture
def evidence(tmp_path):
    for name, content in {'original.txt': 'Original requirement', 'code.py': 'value = 1', 'method.md': 'Hand formula', 'tests/test_example.py': 'def test_example(): pass'}.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
    junit = tmp_path / 'results.xml'
    junit.write_text('<testsuites><testsuite><testcase classname="tests.test_example" name="test_example[a]"/></testsuite></testsuites>', encoding='utf-8')
    manifest = {'schema_version': 1, 'original_specification': 'original.txt', 'original_sha256': hashlib.sha256((tmp_path/'original.txt').read_bytes()).hexdigest(),
                'requirements': [{'id': 'M1-01', 'area': 'M1', 'requirement': 'Example', 'implementation': ['code.py'], 'methodology': 'method.md', 'tests': ['tests/test_example.py::test_example'], 'validation_method': 'Hand formula', 'boundary': 'Fixture only'}],
                'deliverables': [{'id': 'D01', 'path': 'code.py'}], 'external_acceptance': [{'status': 'awaiting_observed_event'}]}
    return tmp_path, manifest, junit


def test_verified_mapping_preserves_external_pending(evidence):
    root, manifest, junit = evidence
    result = verifier.audit(root, manifest, junit)
    assert result['requirement_rows'] == result['executed_test_cases'] == 1
    assert result['external_acceptance'][0]['status'] == 'awaiting_observed_event'


@pytest.mark.parametrize('fault', ['changed_spec', 'missing_code', 'unexecuted_test', 'duplicate_id', 'failure', 'skipped', 'outside_root'])
def test_missing_failed_or_substituted_evidence_cannot_pass(evidence, fault):
    root, original, junit = evidence
    manifest = copy.deepcopy(original)
    if fault == 'changed_spec': (root/'original.txt').write_text('changed', encoding='utf-8')
    elif fault == 'missing_code': (root/'code.py').unlink()
    elif fault == 'unexecuted_test': junit.write_text('<testsuites><testcase classname="tests.test_other" name="test_other"/></testsuites>', encoding='utf-8')
    elif fault == 'duplicate_id': manifest['requirements'].append(copy.deepcopy(manifest['requirements'][0]))
    elif fault in ('failure', 'skipped'): junit.write_text(f'<testsuites><testcase classname="tests.test_example" name="test_example"><{fault}/></testcase></testsuites>', encoding='utf-8')
    elif fault == 'outside_root': manifest['requirements'][0]['implementation'] = ['../outside.py']
    with pytest.raises(ValueError): verifier.audit(root, manifest, junit)
