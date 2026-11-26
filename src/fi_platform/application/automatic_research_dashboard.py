"""View validated cloud retraining within the existing research workspace."""
import pandas as pd
import streamlit as st


def render(client):
    st.subheader('Latest automatic Treasury research')
    st.caption('Runs after successful daily ingestion when the verified input changes. Archived Phase 5 results below remain separate.')
    if st.button('Refresh automatic research from GitHub'):
        try:
            client.call('/v1/automatic-research/refresh',{})
            st.success('Cloud result verified and refreshed.')
        except ValueError as exc:st.warning(str(exc))
    data=client.call('/v1/automatic-research')['result']
    if data['status']!='available':
        if 'latest_attempt' in data:st.warning('Latest automatic attempt: '+data['latest_attempt']['status'])
        st.info('No verified cloud result cached yet. Refresh from GitHub using the button above. The server needs read access to the private repository.')
        return
    report=data['report'];attempt=data['latest_attempt'];last=data['last_success']
    st.write('Latest successful data date: **'+report['as_of']+'**')
    st.caption('Latest attempt: '+attempt['status']+' | Last successful version: '+last['run_id'][:12])
    if data.get('last_refresh',{}).get('status')=='failed':st.warning('Last refresh failed. Displaying the last verified cached result.')
    if attempt['status'] not in ('completed','skipped_unchanged'):st.warning('Latest training attempt did not pass. Previous successful result is retained.')
    st.warning('Research forecast only. Repeated rolling holdouts are retrospective; no live trading approval. Variance target is squared yield change, not observed latent volatility.')
    rows=[{'target':cat,'selected_model':result['model'],'forecast':result['forecast'],
           'units':{'mean':'bp','direction':'probability of increase','variance':'bp squared'}[cat],
           'forecast_origin':result['forecast_origin']} for cat,result in report['final_forecasts'].items()]
    st.dataframe(pd.DataFrame(rows),hide_index=True)
    st.caption(report['forecast_horizon'])
    with st.expander('Automatic training checks, scores and provenance'):
        st.json(report['gate']);st.dataframe(pd.DataFrame(report['scores']),hide_index=True)
        st.json(report['provenance']);st.json(report['failures']);st.json(report['limitations'])
    st.download_button('Download automatic research report',__import__('json').dumps(report,indent=2),file_name='automatic_research_report.json',mime='application/json')
