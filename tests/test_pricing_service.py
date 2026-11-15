import json
from pathlib import Path
import pytest
from fi_platform.cli import main
from fi_platform.pricing.service import price_request,load_curve

ROOT=Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('name',['fixed_bond','zero_bond','swap','treasury_research_bond'])
def test_saved_requests_execute_without_mutating_history(name):
    path=ROOT/f'config/pricing/{name}.json'
    r=price_request(json.loads(path.read_text()),path.parent)
    assert r['status']=='completed' and not r['live_pricing_approved']
    if name=='treasury_research_bond':
        assert r['discount_provenance']['research_decision']['status']=='research_eligible'
    elif name!='swap':
        assert r['result']['recovered_quote_yield']==pytest.approx(.042,abs=1e-11)


def test_rejected_m2_date_cannot_silently_enter_pricing():
    for extra in ({},{'method':'nss'}):
        with pytest.raises(ValueError,match='no eligible|rejected'):
            load_curve({'kind':'m2_study','report':'artifacts/completion/curves/2022-12-30.json',**extra},ROOT)


def test_pricing_cli_new_report_and_no_database_side_effects(tmp_path,capsys):
    out=tmp_path/'report.json'
    database=tmp_path/'must_not_be_created'
    args=['--data-dir',str(database),'price','--request',str(ROOT/'config/pricing/fixed_bond.json'),'--output',str(out)]
    assert main(args)==0
    r=json.loads(out.read_text())
    assert r['input_sha256'] and r['result']['curve_price']['dirty']>r['result']['curve_price']['clean']
    assert not database.exists()
    before=out.read_bytes()
    assert main(args)==1
    assert out.read_bytes()==before


def test_unknown_fields_do_not_silently_change_conventions():
    r=json.loads((ROOT/'config/pricing/fixed_bond.json').read_text())
    r['yield_convention']['daycount_typo']='ACT/360'
    with pytest.raises(ValueError,match='Unknown fields'):price_request(r)
