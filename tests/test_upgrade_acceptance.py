"""Final acceptance must not infer completion from empty, stale or failed evidence."""
from copy import deepcopy
import json
from pathlib import Path
import pytest
from fi_platform.validation.upgrade_acceptance import (
    check_receipt,junit_results,verify_test_mapping,contained,load_registry,build_snapshot,verify_learning)
ROOT=Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('case',['empty','failed_status','failed_check','integer_pass','wrong_count','wrong_revision','dirty','unknown_dirty'])
def test_receipt_rejects_unproven_completion(case):
    r={'status':'passed','checks':[{'passed':True}],'source_revision':'expected','working_tree_dirty':False}
    if case=='empty':r['checks']=[]
    if case=='failed_status':r['status']='failed'
    if case=='failed_check':r['checks'][0]['passed']=False
    if case=='integer_pass':r['checks'][0]['passed']=1
    if case=='wrong_count':r['checks'].append({'passed':True})
    if case=='wrong_revision':r['source_revision']='old'
    if case=='dirty':r['working_tree_dirty']=True
    if case=='unknown_dirty':r.pop('working_tree_dirty')
    with pytest.raises(ValueError):check_receipt(r,1,revision='expected',require_clean=True)


@pytest.mark.parametrize('child,summary',[('<failure/>','failures="1"'),('<error/>','errors="1"'),('<skipped/>','skipped="1"'),('','tests="2"')])
def test_junit_fail_skip_and_count_mismatch_block_acceptance(tmp_path,child,summary):
    path=tmp_path/'results.xml';attrs=summary if 'tests=' in summary else 'tests="1" '+summary
    path.write_text('<testsuites><testsuite '+attrs+'><testcase classname="tests.test_x" name="test_ok">'+child+'</testcase></testsuite></testsuites>')
    with pytest.raises(ValueError):junit_results(path)


def test_required_test_must_have_executed():
    registry={'capabilities':[{'test_selectors':['tests/test_expected.py::test_guard']}]}
    with pytest.raises(ValueError):verify_test_mapping(registry,{('test_other','test_guard')})
    verify_test_mapping(registry,{('test_expected','test_guard')})


def test_evidence_cannot_escape_registered_root(tmp_path):
    parent=tmp_path/'inside';parent.mkdir();outside=tmp_path/'outside.json';outside.write_text('{}')
    with pytest.raises(ValueError):contained(parent,'../outside.json')
    with pytest.raises(ValueError):contained(parent,'missing.json')


def test_learning_hash_contract_is_stable_across_git_line_endings(tmp_path):
    target=tmp_path/'docs/model_development_learning_guide';target.mkdir(parents=True)
    for source in (ROOT/'docs/model_development_learning_guide').glob('[0-9][0-9]_*.md'):
        text=source.read_text(encoding='utf-8')
        (target/source.name).write_bytes(text.replace('\n','\r\n').encode('utf-8'))
    assert verify_learning(ROOT)==verify_learning(tmp_path)


def test_actual_registry_snapshot_and_current_evidence_agree():
    registry=load_registry(ROOT);snapshot=build_snapshot(ROOT)
    assert len(registry['capabilities'])==23
    assert snapshot==json.loads((ROOT/'artifacts/upgrade_phase6_2026-11-17/capability_snapshot.json').read_bytes())
    assert snapshot['archive_preservation']['preserved_files']==717
    assert not snapshot['production_ready'] and not snapshot['organizational_independence']


def test_project_evidence_dashboard_and_authenticated_report(tmp_path,monkeypatch):
    from fastapi.testclient import TestClient
    from streamlit.testing.v1 import AppTest
    from fi_platform.application.api import create_app
    from fi_platform.application.service import Platform
    monkeypatch.setenv('FI_APP_STATE',str(tmp_path/'app'));monkeypatch.delenv('FI_API_URL',raising=False)
    with TestClient(create_app(Platform(ROOT,tmp_path/'api'),api_token='isolated_evidence_test')) as client:
        assert client.get('/v1/reports/upgrade-evidence').status_code==401
        result=client.get('/v1/reports/upgrade-evidence',headers={'Authorization':'Bearer isolated_evidence_test'})
        assert result.status_code==200 and result.json()['result']['production_ready'] is False
    app=AppTest.from_file(str(ROOT/'dashboard.py'),default_timeout=45).run()
    app.sidebar.radio[0].set_value('Project evidence').run()
    assert not app.exception and not app.error and app.metric[0].value=='23'
    app.selectbox[0].set_value(5).run()
    assert not app.exception and not app.error and app.metric[0].value=='4'
    assert len(app.get('plotly_chart'))==1
