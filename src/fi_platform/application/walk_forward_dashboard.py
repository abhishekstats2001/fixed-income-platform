"""Bounded read-only exploration of verified saved Phase 5 research."""
import pandas as pd
import plotly.express as px
import streamlit as st


def render(client):
    from .automatic_research_dashboard import render as automatic
    automatic(client)
    st.divider()
    response=client.call('/v1/reports/walk-forward');report=response['result']
    st.header('Walk-forward research')
    st.warning('Retrospective research on previously inspected history. Model promotion is not live-trading approval. All credit borrowers are synthetic.')
    category=st.selectbox('Walk-forward target',['mean','direction','variance'])
    selected=report['selection'][category]
    st.metric('Policy-selected model',selected['selected_model'])
    st.caption(selected['disposition']+' | Baseline: '+selected['baseline'])
    frame=pd.DataFrame(report['scores']);frame=frame[frame.category==category]
    options=sorted(frame.model.unique());defaults=list(dict.fromkeys([selected['selected_model'],selected['baseline']]))
    chosen=st.multiselect('Compare candidates',options,default=defaults)
    metric={'mean':'rmse_bp','direction':'log_loss','variance':'qlike'}[category]
    filtered=frame[frame.model.isin(chosen)]
    st.plotly_chart(px.line(filtered,x='fold',y=metric,color='model',markers=True,title='Chronological fold performance'),width='stretch')
    st.dataframe(filtered[['fold','stage','model','observations',metric,'loss']],hide_index=True)
    with st.expander('Promotion decisions and retained failures'):
        st.dataframe(pd.DataFrame(selected['candidates']),hide_index=True)
        st.json(report['failures'])
    with st.expander('Training, calibration and evaluation dates'):
        st.dataframe(pd.DataFrame([{k:f[k] for k in ('name','refit_date','train_end','calibration_start','calibration_end','evaluation_start','evaluation_end')} for f in report['folds']]),hide_index=True)
        st.json(report['protocol'])
    with st.expander('Selected-model numerical references'):
        st.dataframe(pd.DataFrame(report['selected_reference_checks']),hide_index=True)
    st.subheader('Separate synthetic credit selection and calibration')
    credit=report['credit'];st.json(credit['temporal_protocol'])
    held=pd.DataFrame([r for r in credit['metrics'] if r['stage']=='test'])
    st.plotly_chart(px.bar(held,x='model',y='log_loss',title='Synthetic credit: retrospective test log loss'),width='stretch')
    st.dataframe(held[['model','log_loss','brier','roc_auc','ks']],hide_index=True)
    with st.expander('Credit losses, calibration and limitations'):
        st.dataframe(pd.DataFrame(credit['portfolio_totals']),hide_index=True)
        st.json(credit['findings'])
    st.download_button('Download walk-forward report',pd.Series(report).to_json(),file_name='walk_forward_report.json',mime='application/json')
