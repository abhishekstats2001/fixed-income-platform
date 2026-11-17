from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]


@pytest.mark.parametrize('page',['Overview','Market data','Yield curves','Pricing','Interest-rate risk','Market risk','Statistics','Machine learning','Validation','Exceptions','Credit risk','Short-rate models','Derivatives lab','Model portfolio risk'])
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


def test_model_study_submit_and_reopen_history(tmp_path,monkeypatch):
    monkeypatch.setenv('FI_PROJECT_ROOT',str(ROOT))
    monkeypatch.setenv('FI_APP_STATE',str(tmp_path/'app'))
    monkeypatch.delenv('FI_API_URL',raising=False)
    app=AppTest.from_file(str(ROOT/'dashboard.py'),default_timeout=120).run()
    app.sidebar.radio[0].set_value('Short-rate models').run()
    next(x for x in app.number_input if x.label=='Simulation paths').set_value(100)
    next(x for x in app.number_input if x.label=='Time steps').set_value(16)
    next(x for x in app.button if x.label=='Run and save study').click().run()
    assert not app.exception and not app.error
    selected=next(x for x in app.selectbox if x.label=='Result to display').value
    assert selected!='archived_baseline'
    reopened=AppTest.from_file(str(ROOT/'dashboard.py'),default_timeout=120).run()
    reopened.sidebar.radio[0].set_value('Short-rate models').run()
    next(x for x in reopened.selectbox if x.label=='Result to display').set_value(selected).run()
    assert not reopened.exception and not reopened.error
    assert len(reopened.get('plotly_chart'))>=2


def test_var_chart_keeps_confidence_levels_separate():
    import pandas as pd
    from fi_platform.application.model_dashboard import risk_forecast_figure
    frame=pd.DataFrame([{'method':'historical','confidence':.95,'var':503.42},
                        {'method':'historical','confidence':.99,'var':681.61}])
    figure=risk_forecast_figure(frame)
    assert figure.layout.barmode=='group'
    assert [(trace.name,list(trace.y)) for trace in figure.data]==[('95%',[503.42]),('99%',[681.61])]
