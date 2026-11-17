"""Read-only upgrade evidence; archived proofs are distinct from release gates."""
import json
import pandas as pd
import plotly.express as px
import streamlit as st


def render(client):
    response=client.call('/v1/reports/upgrade-evidence');report=response['result']
    st.header('Project evidence')
    st.warning('Research capability evidence. No production or organizationally independent approval. Archived numerical results and current-release CI are separate evidence.')
    phase=st.selectbox('Upgrade phase',['All',1,2,3,4,5])
    rows=[r for r in report['capabilities'] if phase=='All' or r['phase']==phase]
    st.metric('Mapped capability groups',len(rows))
    st.caption('Capability groups are not a count of independently approved models.')
    table=pd.DataFrame([{k:r[k] for k in ('id','capability','phase','supported_scope','technical_validation','production_ready')} for r in rows])
    st.dataframe(table,hide_index=True,width='stretch')
    selected=st.selectbox('Inspect capability',[r['id'] for r in rows])
    row=next(r for r in rows if r['id']==selected)
    st.subheader(row['capability']);st.json(row)
    benchmarks=pd.DataFrame(report['benchmarks'])
    st.plotly_chart(px.bar(benchmarks,x='family',y='checks',title='Archived check counts by family (different check types)'),width='stretch')
    st.caption('Financial numerical comparisons, engineering checks and forecasting loss checks have different meanings; their counts are not accuracy scores.')
    st.info(report['release_evidence'])
    base='https://github.com/abhishekstats2001/fixed-income-platform/'
    st.markdown('[Interview walkthrough]('+base+'blob/main/docs/upgrade_interview_walkthrough.md) · '
                '[Executed interview notebook]('+base+'blob/main/notebooks/15_Phase6_Interview_and_Evidence.ipynb) · '
                '[Limitations]('+base+'blob/main/docs/upgrade_limitations.md) · '
                '[Final release and CI receipts]('+base+'releases/tag/upgrade-phase6-2026-11-17)')
    st.download_button('Download capability evidence',json.dumps(report,indent=2),file_name='upgrade_capability_evidence.json',mime='application/json')
