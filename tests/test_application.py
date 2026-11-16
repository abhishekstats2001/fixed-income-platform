from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from fi_platform.application.api import create_app
from fi_platform.application.service import Platform, HISTORY

ROOT=Path(__file__).resolve().parents[1]


@pytest.fixture
def platform(tmp_path):
    return Platform(ROOT,tmp_path/'app',review_token='unit-review-only',reviewer='test-owner')


@pytest.fixture
def client(platform):
    with TestClient(create_app(platform,api_token='')) as c:yield c


def test_api_auth_and_body_limit(platform):
    with TestClient(create_app(platform,api_token='isolated-test-only')) as c:
        assert c.get('/v1/catalog').status_code==401
        assert c.get('/v1/catalog',headers={'Authorization':'Bearer isolated-test-only'}).status_code==200
        assert c.post('/v1/pricing',content='x'*1_000_001).status_code==413


def test_selected_vintage_and_no_future_range(client):
    c=client.get('/v1/catalog').json()
    assert c['result']['datasets'][0]['rows']==40020
    assert c['result']['datasets'][0]['valid_rows']==40010
    r=client.get('/v1/market-data?start=2025-12-31&end=2025-12-31').json()
    assert len(r['result']['observations'])==10 and not r['live_approved']
    assert client.get('/v1/market-data?start=2026-01-01&end=2026-01-10').status_code==422
    assert client.get('/v1/market-data?start=2025-12-31&end=2025-01-01').status_code==422


@pytest.mark.parametrize('method',['linear','cubic','ns','nss'])
def test_rejected_curves_have_no_output_or_fallback(client,method):
    r=client.get('/v1/curves/2022-12-30?method='+method)
    assert r.status_code==200
    assert r.json()['result']['status']=='rejected'
    assert r.json()['result']['curve']==[]


def test_curve_to_price_to_risk_same_provenance(client):
    day='2025-12-31';saved=json.loads((ROOT/f'artifacts/completion/curves/{day}.json').read_bytes())
    method=saved['selected_research_method'];assert method
    r=client.get(f'/v1/curves/{day}?method={method}');assert r.status_code==200
    assert r.json()['result']['status']=='research_eligible'
    request=client.get('/v1/examples/fixed-bond').json()['result']
    request['settlement']=day
    request['discount_curve']={'kind':'m2_study','date':day,'method':method}
    p=client.post('/v1/pricing',json={'request':request});assert p.status_code==200,p.text
    risk=client.get('/v1/examples/bond-risk').json()['result']
    risk.update(instrument=request['instrument'],settlement=day,discount_curve=request['discount_curve'])
    r=client.post('/v1/interest-risk',json={'request':risk});assert r.status_code==200,r.text
    assert r.json()['result']['discount_provenance']['dataset_id']==p.json()['result']['discount_provenance']['dataset_id']
    assert p.json()['as_of']==r.json()['as_of']==day


@pytest.mark.parametrize('name',['fixed-bond','zero-bond','swap'])
def test_pricing_examples(client,name):
    request=client.get('/v1/examples/'+name).json()['result']
    response=client.post('/v1/pricing',json={'request':request})
    assert response.status_code==200,response.text
    assert response.json()['result']['status']=='completed'


def test_no_arbitrary_file_read(client):
    request=client.get('/v1/examples/fixed-bond').json()['result']
    request['discount_curve']={'kind':'m2_study','report':'../../.runtime/pg_password.txt'}
    assert client.post('/v1/pricing',json={'request':request}).status_code==422
    assert client.get('/v1/reports/not-registered').status_code==422


def test_market_risk_contract_and_limits(client):
    r=client.post('/v1/market-risk',json={'confidence':.95,'horizon':1,'simulations':1000})
    assert r.status_code==200,r.text
    assert r.json()['result']['forecasts'] and not r.json()['live_approved']
    assert client.post('/v1/market-risk',json={'simulations':999999999}).status_code==422
    assert client.post('/v1/market-risk',json={'horizon':2}).status_code==422


@pytest.mark.parametrize('report',['market-risk','statistics','machine-learning','validation','credit'])
def test_registered_evidence_has_provenance(client,report):
    r=client.get('/v1/reports/'+report)
    assert r.status_code==200 and len(r.json()['evidence']['sha256'])==64
    assert not r.json()['live_approved']
    if report=='machine-learning':assert r.json()['result']['protocol']['feature_contract']=='bp-8dp-v2'


def test_credit_scenario_is_explicitly_synthetic(client):
    body={'borrowers':[{'debt_to_income':.4,'utilization':.5,'annual_income':70000.,'delinquencies':0,'credit_age_years':10.}]}
    r=client.post('/v1/credit/score',json=body)
    assert r.status_code==200,r.text
    assert r.json()['dataset']=='synthetic-credit-10026'
    assert r.json()['result']['scores'] and not r.json()['live_approved']


def test_authenticated_review_preserves_archive_and_rejects_stale_version(client,platform):
    source=ROOT/'artifacts/m9_exceptions/study/investigations.db'
    before=hashlib.sha256(source.read_bytes()).hexdigest()
    cases=client.get('/v1/exceptions').json()['result']['cases']
    case=next(c for c in cases if c['is_synthetic'] and c['investigation_status']=='open')
    url='/v1/exceptions/'+case['case_id']+'/review'
    body={'expected_version':case['version'],'action':'start_review','note':'Controlled integration exercise.'}
    assert client.post(url,json=body).status_code==403
    auth={'X-Review-Token':'unit-review-only'}
    r=client.post(url,json=body,headers=auth);assert r.status_code==200,r.text
    assert r.json()['result']['actor']=='test-owner'
    assert client.post(url,json=body,headers=auth).status_code==409
    assert hashlib.sha256(source.read_bytes()).hexdigest()==before
    # Reopening a service preserves the runtime ledger, not a fresh archive copy.
    p=Platform(ROOT,platform.state,review_token='unit-review-only')
    assert next(c for c in p.exceptions()['result']['cases'] if c['case_id']==case['case_id'])['version']==case['version']+1


def test_actual_concurrent_review_has_one_winner(platform):
    case=next(c for c in platform.exceptions()['result']['cases'] if c['investigation_status']=='open')
    body={'expected_version':case['version'],'action':'start_review','note':'Concurrent test'}
    def attempt(_):
        try:platform.review_case(case['case_id'],body,'unit-review-only');return 'committed'
        except ValueError:return 'conflict'
    with ThreadPoolExecutor(max_workers=2) as pool:results=list(pool.map(attempt,range(2)))
    assert sorted(results)==['committed','conflict']


def test_threshold_preview_does_not_resolve_cases(client):
    r=client.post('/v1/exceptions/preview',json={'start':'2025-01-02','end':'2025-12-31','policy':{'jump_bps':10.}})
    assert r.status_code==200,r.text
    assert r.json()['result']['persisted'] is False


def test_inventory_distinguishes_candidate_testing_from_detailed_validation(client):
    rows=client.get('/v1/models').json()['result']
    assert len(rows)==54
    reviewed=[r for r in rows if r.get('validation_card')]
    assert len(reviewed)==5
    assert any(r['model']=='xgboost_d3' and r.get('validation_card') for r in rows)
    assert all(r['live_approved'] is False for r in rows)
    assert len(client.get('/v1/modules').json()['result'])==10


def test_invalid_calculation_container_is_rejected(client):
    assert client.post('/v1/pricing',json={'request':'not an object'}).status_code==422


@pytest.mark.parametrize('replacement',[None,[],True,{'kind':'flat','reference_date':'2025-01-02','rate':'four percent'}])
def test_malformed_curve_types_are_client_errors(client,replacement):
    body=client.get('/v1/examples/fixed-bond').json()['result'];body['discount_curve']=replacement
    assert client.post('/v1/pricing',json={'request':body}).status_code==422
