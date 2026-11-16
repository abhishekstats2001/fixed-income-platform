from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('page',['Overview','Market data','Yield curves','Pricing','Interest-rate risk','Market risk','Statistics','Machine learning','Validation','Exceptions','Credit risk'])
def test_workspaces_render_without_errors(page,tmp_path,monkeypatch):
    monkeypatch.setenv('FI_PROJECT_ROOT',str(ROOT))
    monkeypatch.setenv('FI_APP_STATE',str(tmp_path/'app'))
    monkeypatch.delenv('FI_API_URL',raising=False)
    app=AppTest.from_file(str(ROOT/'dashboard.py'),default_timeout=90).run()
    app.sidebar.radio[0].set_value(page).run()
    assert not app.exception,list(app.exception)
    assert not app.error,[e.value for e in app.error]


def test_user_can_calculate_bond_price(tmp_path,monkeypatch):
    monkeypatch.setenv('FI_APP_STATE',str(tmp_path/'app'));monkeypatch.delenv('FI_API_URL',raising=False)
    app=AppTest.from_file(str(ROOT/'dashboard.py'),default_timeout=90).run()
    app.sidebar.radio[0].set_value('Pricing').run()
    next(b for b in app.button if b.label=='Calculate').click().run()
    assert not app.exception and not app.error
    assert len(app.metric)>=2
