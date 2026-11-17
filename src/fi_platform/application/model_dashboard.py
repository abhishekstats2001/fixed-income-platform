"""Model-study pages shared by local Streamlit and the authenticated HTTP client."""
from io import StringIO
import json
import pandas as pd
import plotly.express as px
import streamlit as st

MODEL_PAGES = {'Short-rate models': 'short_rates', 'Derivatives lab': 'derivatives',
               'Model portfolio risk': 'portfolio_risk'}


def risk_forecast_figure(forecasts):
    # Confidence is a category: continuous color would combine both observations
    # into one trace, making the visible bar look like summed VaR across levels.
    plotted = forecasts.assign(confidence=forecasts['confidence'].map(lambda x: f'{x:.0%}'))
    return px.bar(plotted, x='method', y='var', color='confidence', barmode='group',
                  labels={'var':'VaR (currency)', 'confidence':'Confidence'}, title='Frozen-date loss VaR by method')


def render(client, page):
    kind = MODEL_PAGES[page]
    catalog = client.call('/v1/model-studies')
    study = next(x for x in catalog['studies'] if x['kind'] == kind)
    st.info('Phases 1–3 models, now connected to saved runs. Inputs and calibration quotes are synthetic; results are research evidence.')
    with st.form('model_form_'+kind):
        body = dict(study['default_request'])
        a, b, c = st.columns(3)
        if kind == 'short_rates':
            body['initial_rate'] = a.number_input('Initial short rate (%)', .5, 15., 3.)/100
            body['horizon'] = b.number_input('Simulation horizon (years)', .25, 10., 5.)
            body['paths'] = c.number_input('Simulation paths', 100, 4000, 1000, 100)
            body['curve_shift'] = a.number_input('Initial curve shift (bp)', -100., 300., 0., 10.)/10000
            body['steps'] = b.number_input('Time steps', 16, 256, 64, 16)
            st.caption('Hull–White starts at its fitted curve forward rate. Other models use the initial short rate above.')
        elif kind == 'derivatives':
            body['spot'] = a.number_input('Spot', 50., 200., 100.)
            body['strike'] = b.number_input('Strike', 50., 200., 100.)
            body['expiry'] = c.number_input('Expiry (years)', .1, 3., 1.)
            body['volatility'] = a.number_input('Equity volatility (%)', 5., 80., 20.)/100
            body['rate'] = b.number_input('Discount rate (%)', -2., 10., 3.)/100
            body['dividend'] = c.number_input('Dividend yield (%)', 0., 10., 1.)/100
            body['paths'] = a.number_input('Rate-option Monte Carlo paths', 100, 2000, 1000, 100)
            st.caption('Spot/strike/expiry/rate/volatility controls apply to the equity study. Rate options and the volatility surface use the labelled fixed benchmark examples; path count applies to rate-option MC.')
        else:
            body['discount_rate'] = a.number_input('Discount curve rate (%)', 1.5, 8., 3.)/100
            body['projection_rate'] = b.number_input('Projection curve rate (%)', 1.5, 10., 3.5)/100
            body['black_volatility'] = c.number_input('Black option volatility (%)', 10., 80., 25.)/100
            body['simulations'] = a.number_input('Risk Monte Carlo draws', 32, 512, 128, 32)
            st.caption('Six-position frozen-date book; historical factors are synthetic. CIR option sensitivities are separate from portfolio VaR.')
        body['seed'] = c.number_input('Random seed', 0, 2**31-1000, 20261117)
        with st.expander('Advanced model parameters'):
            advanced = st.checkbox('Use complete bounded request', key='advanced_'+kind)
            text = st.text_area('Model request (JSON)', json.dumps(body, indent=2), height=260, key='request_'+kind)
            st.caption('The API rejects unknown fields, unsupported domains and oversized calculations.')
        submitted = st.form_submit_button('Run and save study', type='primary')
    if submitted:
        payload = json.loads(text) if advanced else body
        if not isinstance(payload, dict) or payload.get('kind') != kind:
            raise ValueError('The request kind must match the selected model workspace')
        with st.spinner('Calculating and saving evidence…'):
            response = client.call('/v1/model-runs', payload)
            st.session_state['latest_model_'+kind] = response['run_id']
            st.session_state['select_model_'+kind] = response['run_id']
    runs = [x for x in client.call('/v1/model-runs?limit=100')['runs'] if x['kind'] == kind]
    lookup = {r['run_id']: r for r in runs}
    choices = ['archived_baseline'] + list(lookup)
    selected = st.selectbox('Result to display', choices, key='select_model_'+kind,
        format_func=lambda x: 'Verified phase baseline (saved example)' if x == 'archived_baseline'
        else f"{lookup[x]['created_at']} · {lookup[x]['status']} · {x[:8]}")
    route = '/v1/model-studies/'+kind if selected == 'archived_baseline' else '/v1/model-runs/'+selected
    result = client.call(route)
    st.caption('Archived baseline' if selected == 'archived_baseline' else 'Saved run ID: '+selected)
    if result['status'] in ('failed','interrupted','running'):
        st.warning('Run status: '+result['status']+'. No successful report is available. Failed/interrupted runs remain in the history.')
        st.json({k: result[k] for k in ('run_id','status','error_code')})
        return
    report = result['report']
    st.success('Study saved and available' if selected != 'archived_baseline' else 'Archived example loaded')
    if result['status'] == 'review_required': st.warning('This study requires review; execution is not a model approval.')

    def frame(name):
        artifact = client.call(route+'/artifacts/'+name)
        return pd.read_csv(StringIO(artifact['text']))

    if kind == 'short_rates':
        curves = frame('model_curves.csv')
        st.plotly_chart(px.line(curves, x='maturity', y='zero_rate', color='model', title='Model zero yields (decimal continuous rates)'), width='stretch')
        model = st.selectbox('Simulated path model', ['vasicek','cir','hull_white'])
        paths = frame(model+'_paths.csv')
        st.plotly_chart(px.line(paths, x='time', y=[x for x in paths if x != 'time'], title='First eight simulated short-rate paths'), width='stretch')
        rows = [{'model': name, **value} for name, value in report['simulation'].items()]
        st.dataframe(pd.DataFrame(rows), hide_index=True)
        calibration = report['pricing_Q_calibration']
        st.dataframe(pd.DataFrame([{'model': name, 'fit_status': v['status'], 'maximum_price_error': v.get('max_price_error'),
                                   'weak_identification': v.get('weak_identification')} for name,v in calibration.items()]), hide_index=True)
        with st.expander('Q calibration and separate P estimation'):
            st.json(calibration); st.json(report['historical_P_estimation'])
    elif kind == 'derivatives':
        st.dataframe(pd.DataFrame(report['analytical']), hide_index=True)
        trees = frame('tree_convergence.csv')
        option = st.selectbox('Option payoff', ['call','put'])
        st.plotly_chart(px.line(trees[trees.kind == option], x='steps', y='price', color='exercise', title='CRR lattice convergence'), width='stretch')
        surface = frame('surface_comparison.csv').pivot(index='maturity', columns='strike', values='linear_vol')
        st.plotly_chart(px.imshow(surface, aspect='auto', origin='lower', labels={'color':'Implied volatility'}, title='Fixed synthetic volatility surface'), width='stretch')
        st.dataframe(frame('rate_options.csv'), hide_index=True)
        with st.expander('Monte Carlo uncertainty, implied vol and surface checks'):
            st.dataframe(frame('monte_carlo.csv'), hide_index=True)
            st.json(report['implied_volatility']); st.json(report['surface_diagnostics'])
    else:
        forecasts = frame('risk_forecasts.csv')
        st.plotly_chart(risk_forecast_figure(forecasts), width='stretch')
        st.dataframe(forecasts, hide_index=True)
        stresses = frame('stress.csv')
        st.plotly_chart(px.bar(stresses, x='name', y=['exact_pnl','linear_pnl','quadratic_pnl'], barmode='group', title='Exact repricing versus Greek approximations'), width='stretch')
        st.dataframe(frame('backtest.csv'), hide_index=True)
        st.warning('Sparse synthetic replay does not certify VaR coverage. No carry, time roll or actual trading returns.')
        with st.expander('Greeks, model-state risk and calibration'):
            st.json(report['curve_risk']); st.json(report['state_risks']); st.json(report['calibrations'])
        with st.expander('Monitoring findings and approval restrictions'): st.json(report['validation'])
    with st.expander('Evidence, assumptions and reproducibility'):
        st.json(result['reference'])
        st.json({k:report[k] for k in ('config','source_revision','working_tree_dirty','versions','warnings','limitations') if k in report})
        st.json(result['artifacts'])
    st.download_button('Download complete study report', json.dumps(result, indent=2), kind+'_report.json', 'application/json', key=kind+'_report')
    artifact_name = st.selectbox('Evidence file', list(result['artifacts']), key='artifact_'+kind)
    if st.button('Prepare evidence download', key='prepare_'+kind):
        artifact = client.call(route+'/artifacts/'+artifact_name)
        st.download_button('Download '+artifact_name, artifact['text'], artifact_name, key='download_'+kind)
