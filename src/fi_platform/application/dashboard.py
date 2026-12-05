"""Interactive research workstation using the shared application/API contract."""
from datetime import date
import json
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from .client import Client
from .model_dashboard import MODEL_PAGES, render as render_model_page

PAGES=['Overview','Market data','Yield curves','Pricing','Interest-rate risk','Market risk',
       'Statistics','Machine learning','Validation','Exceptions','Credit risk', *MODEL_PAGES, 'Walk-forward research', 'Project evidence']


def table(rows):
    if rows:
        frame=pd.DataFrame(rows)
        for col in frame:
            if frame[col].map(lambda x:isinstance(x,(dict,list))).any():
                frame[col]=frame[col].map(lambda x:json.dumps(x) if isinstance(x,(dict,list)) else x)
        st.dataframe(frame,hide_index=True,width='stretch')


def export(result,name):
    st.download_button('Download report (JSON)',json.dumps(result,indent=2),name+'.json','application/json',key=name+'_json')
    with st.expander('Provenance and research status'):
        st.json({k:v for k,v in result.items() if k!='result'})


def csv_download(frame,name):
    st.download_button('Download table (CSV)',frame.to_csv(index=False),name+'.csv','text/csv',key=name+'_csv')


def plot_rows(rows,x,y,title):
    if rows:
        st.plotly_chart(px.line(pd.DataFrame(rows),x=x,y=y,title=title),width='stretch')


def main():
    st.set_page_config(page_title='Fixed Income Research',page_icon='📈',layout='wide')
    st.markdown('<style>.block-container{padding-top:2rem;max-width:1450px}div[data-testid="stMetric"]{background:#edf3f8;padding:16px;border-radius:8px}</style>',unsafe_allow_html=True)
    client=Client()
    st.sidebar.title('Fixed Income Research')
    page=st.sidebar.radio('Workspace',PAGES)
    st.sidebar.caption('Public Treasury data · synthetic credit\nVersioned research evidence')
    st.sidebar.warning('Research use only. No live trading, lending or regulatory approval.')
    st.title(page)
    st.caption('Pricing · risk · statistical research · model validation')
    try:
        catalog=client.call('/v1/catalog')['result']
        if page=='Overview':
            cols=st.columns(4)
            for col,label,value in zip(cols,['Research modules','Historical observations','Synthetic borrowers','Live-approved models'],[10,40020,17280,0]):col.metric(label,f'{value:,}')
            st.subheader('One research workflow, explicit evidence')
            st.write('Explore the selected Treasury archive, compare eligible curves, calculate prices and risk, inspect model evidence, and review exception candidates. Every result carries its dataset and approval status.')
            table(client.call('/v1/modules')['result'])
            st.info('ML arithmetic repair: bp-8dp-v2 replaces raw floating-point feature inputs. Predictive limitations remain visible; historical studies are not a newly unseen holdout.')
            st.subheader('Model-development upgrade')
            st.write('Open Short-rate models, Derivatives lab or Model portfolio risk in the sidebar. Each page includes a saved baseline, bounded scenario controls, graphs, evidence downloads and persistent run history.')
            st.write('Phase 5: open Walk-forward research for chronological model comparisons, promotion decisions and separate credit selection/calibration evidence.')
            st.write('Phase 6: open Project evidence for the complete upgrade capability map, validation boundaries and interview walkthrough.')
        elif page in MODEL_PAGES:
            render_model_page(client,page)
        elif page=='Market data':
            a,b=st.columns(2)
            start=a.date_input('From',date(2025,1,2),min_value=date(2010,1,4),max_value=date(2025,12,31))
            end=b.date_input('To',date(2025,12,31),min_value=date(2010,1,4),max_value=date(2025,12,31))
            response=client.call(f'/v1/market-data?start={start}&end={end}');result=response['result']
            frame=pd.DataFrame(result['observations'])
            st.write('Quality summary',result['quality_counts'])
            tenors=st.multiselect('Tenor (months)',catalog['datasets'][0]['tenor_months'],default=[24,120,360])
            if not frame.empty:
                chart=frame[frame.tenor_months.isin(tenors)].copy();chart['Yield (%)']=chart.rate*100
                st.plotly_chart(px.line(chart,x='observed_on',y='Yield (%)',color='tenor_months'),width='stretch')
                st.dataframe(frame,hide_index=True,width='stretch');csv_download(frame,'market_data')
            export(response,'market_data')
        elif page=='Yield curves':
            day=st.selectbox('Validated observation date',catalog['curve_dates'],index=len(catalog['curve_dates'])-1)
            method=st.selectbox('Method',['linear','cubic','ns','nss'])
            response=client.call(f'/v1/curves/{day}?method={method}');result=response['result']
            if result['status']=='rejected':st.warning('This curve is rejected by the research gates. Pricing is blocked; no fallback curve is substituted.')
            else:
                frame=pd.DataFrame(result['curve'])
                st.plotly_chart(px.line(frame,x='years',y=['zero_rate','par_yield','forward_3m'],title='Rates (decimal), maturities in years'),width='stretch')
                st.plotly_chart(px.line(frame,x='years',y='discount_factor'),width='stretch')
                csv_download(frame,'yield_curve')
            st.json(result['all_decisions']);export(response,'curve')
        elif page in ('Pricing','Interest-rate risk'):
            is_risk=page=='Interest-rate risk'
            example=st.selectbox('Instrument example',['bond-risk','portfolio-risk'] if is_risk else ['fixed-bond','zero-bond','swap'])
            request=client.call('/v1/examples/'+example)['result']
            st.write('Set the instrument and curve assumptions. Calculations retain explicit day-count and compounding conventions.')
            a,b=st.columns(2)
            request['discount_curve']['rate']=a.number_input('Discount zero rate (%)',-10.,30.,float(request['discount_curve']['rate']*100),.05)/100
            if 'projection_curve' in request:
                request['projection_curve']['rate']=b.number_input('Projection zero rate (%)',-10.,30.,float(request['projection_curve']['rate']*100),.05)/100
            if request.get('kind')=='bond':
                instrument=request['instrument']
                instrument['face']=b.number_input('Face amount',1.,1000000000.,float(instrument.get('face',100)),100.)
                if instrument['type']=='fixed':
                    instrument['coupon']=a.number_input('Annual coupon (%)',0.,30.,float(instrument['coupon']*100),.05)/100
                    instrument['schedule']['end']=str(b.date_input('Maturity',date.fromisoformat(instrument['schedule']['end'])))
                else:instrument['maturity']=str(b.date_input('Maturity',date.fromisoformat(instrument['maturity'])))
                request['settlement']=str(a.date_input('Settlement',date.fromisoformat(request['settlement'])))
                if not is_risk:
                    request['yield_quote']=b.number_input('Quoted annual yield (%)',-10.,30.,float(request.get('yield_quote',.04)*100),.05)/100
                    if st.checkbox('Solve YTM from a clean price'):
                        request['clean_price_quote']=st.number_input('Clean price per 100',1.,500.,100.)
            elif request.get('kind')=='swap':
                request['instrument']['fixed_rate']=a.number_input('Fixed leg rate (%)',-10.,30.,float(request['instrument']['fixed_rate']*100),.05)/100
            if is_risk:
                request['bump_bps']=st.number_input('Sensitivity bump (bp)',.01,100.,float(request.get('bump_bps',1)),.25)
            text=json.dumps(request,indent=2)
            with st.expander('Advanced conventions and portfolio specification'):
                advanced=st.checkbox('Edit complete instrument specification')
                if advanced:text=st.text_area('Calculation request',text,height=350,key='request_'+example)
            if st.button('Calculate',type='primary'):
                response=client.call('/v1/interest-risk' if is_risk else '/v1/pricing',{'request':json.loads(text)})
                st.session_state['calculation_'+page]=response
            response=st.session_state.get('calculation_'+page)
            if response:
                result=response['result']['result']
                if not is_risk and 'curve_price' in result:
                    price=result['curve_price'];cols=st.columns(3)
                    for col,label,key in zip(cols,['Clean / 100','Dirty / 100','Accrued / 100'],['clean_per_100','dirty_per_100','accrued_per_100']):
                        if key in price:col.metric(label,f'{price[key]:.6f}')
                    table(result.get('cashflows',[]))
                    if result.get('cashflows'):
                        frame=pd.DataFrame(result['cashflows'])
                        st.dataframe(frame,hide_index=True)
                if is_risk and 'yield' in result:
                    measures=result['yield'];cols=st.columns(4)
                    for col,label,key in zip(cols,['Macaulay duration (years)','Modified duration','Convexity','DV01 (currency / bp)'],
                                              ['macaulay_duration_years','modified_duration','convexity','dv01']):
                        col.metric(label,f'{measures[key]:.5f}')
                    buckets=pd.DataFrame(result['curve']['key_rates'])
                    st.plotly_chart(px.bar(buckets,x='tenor_years',y='dv01',title='Key-rate DV01 (continuous-zero shocks)'),width='stretch')
                    table(result['scenarios']);csv_download(buckets,'key_rate_risk')
                st.json(result);export(response,'interest_risk' if is_risk else 'pricing')
        elif page=='Market risk':
            st.info('Frozen-date hypothetical portfolio P&L; Treasury par changes are used as zero-rate proxies. This is not a trading return series.')
            with st.form('market_risk'):
                confidence=st.slider('Confidence',.90,.999,.99,.001)
                horizon=st.selectbox('Holding period (observations)',[1,5,10])
                lookback=st.number_input('Historical lookback',60,1000,250)
                sims=st.number_input('Monte Carlo draws',1000,20000,5000,1000)
                run=st.form_submit_button('Calculate VaR / ES',type='primary')
            if run:
                st.session_state['market_risk_result']=client.call('/v1/market-risk',{'confidence':confidence,'horizon':horizon,'lookback':lookback,'simulations':sims})
            response=st.session_state.get('market_risk_result')
            if response:
                result=response['result']
                rows=[
                    {'Method':model['method'].replace('_',' ').title(),
                     'Confidence':f"{model['confidence']:.1%}",
                     'Horizon (observations)':model['horizon_observations'],
                     'VaR':model['var'],
                     'Expected Shortfall':model['expected_shortfall']}
                    for forecast in result.get('forecasts',[])
                    for model in forecast.get('models',[])
                ]
                st.success('Market-risk calculation completed.')
                st.subheader('Value at Risk and Expected Shortfall')
                if rows:
                    frame=pd.DataFrame(rows)
                    st.caption(f"Valuation date: {result['valuation_date']} · Currency: {result['currency']}")
                    table(frame)
                    chart=frame.melt(id_vars=['Method','Horizon (observations)'],
                                     value_vars=['VaR','Expected Shortfall'],
                                     var_name='Measure',value_name='Loss')
                    st.plotly_chart(px.bar(chart,x='Method',y='Loss',color='Measure',barmode='group',
                        facet_col='Horizon (observations)',title='Portfolio loss by forecast method',
                        labels={'Loss':f"Loss ({result['currency']})"}),width='stretch')
                else:
                    st.warning('The calculation returned no forecast rows.')
                st.subheader('Stress scenarios')
                table(result.get('stresses',[]))
                with st.expander('Calculation assumptions and limitations'):
                    st.json({'historical_assumption':result.get('forecasts',[{}])[0].get('historical_assumption'),
                             'pnl_definition':result.get('forecasts',[{}])[0].get('pnl_definition'),
                             'limitations':result.get('limitations')})
                export(response,'market_risk')
            if st.checkbox('Show saved rolling backtest'):
                report=client.call('/v1/reports/market-risk');st.json(report['result']['backtest']);export(report,'market_risk_backtest')
        elif page in ('Statistics','Machine learning'):
            name='statistics' if page=='Statistics' else 'machine-learning'
            response=client.call('/v1/reports/'+name);report=response['result']
            st.warning('Retrospective chronological evaluation. The final period was previously examined; baseline failures are retained.')
            category=st.selectbox('Forecast target',['mean','direction','variance'])
            rows=[x for x in report['test']['scores'] if x['category']==category]
            table(rows)
            names=[x['model'] for x in rows];model=st.selectbox('Model',names)
            predictions=[x for x in report['test']['predictions'] if x['category']==category and x['model']==model]
            plotted=[{**r,'actual_target':r['actual_change_bp'] if category=='mean' else float(r['actual_change_bp']>0) if category=='direction' else r['actual_change_bp']**2} for r in predictions]
            units={'mean':'bp','direction':'up indicator / probability','variance':'bp²'}[category]
            plot_rows(plotted,'target_date',['actual_target','forecast'],'Observed target / model forecast ('+units+')')
            if page=='Statistics':
                diag=report['diagnostics']['changes_bp']
                st.plotly_chart(px.imshow(diag['correlation'],x=diag['column_order'],y=diag['column_order'],
                                         zmin=-1,zmax=1,color_continuous_scale='RdBu_r',title='Yield-change correlation'),width='stretch')
                rolling=pd.DataFrame(predictions)[['target_date','actual_change_bp']].copy()
                rolling['rolling_20_std_bp']=rolling.actual_change_bp.rolling(20).std()
                st.plotly_chart(px.line(rolling,x='target_date',y='rolling_20_std_bp',title='Observed rolling volatility (20 observations, bp)'),width='stretch')
                with st.expander('Descriptive statistics, correlation, stationarity and serial dependence'):st.json(report['diagnostics'])
            else:
                ex=report['explainability'];features=report['feature_names']
                shap=np.asarray(ex['shap_values_bp'])
                st.plotly_chart(px.bar(x=features,y=np.mean(np.abs(shap),axis=0),labels={'x':'Feature','y':'Mean absolute SHAP (bp)'},title='XGBoost TreeSHAP contribution'),width='stretch')
                table(ex['blocked_permutation']);table(ex['partial_dependence'])
                with st.expander('Anomaly evaluation and regimes'):st.json({'anomalies':report['anomalies']['synthetic_benchmarks'],'pca':report['pca']['explained_variance_ratio']})
            with st.expander('Selected-model findings'):st.json(report['heldout_findings'])
            csv_download(pd.DataFrame(predictions),name+'_forecasts');export(response,name)
        elif page=='Validation':
            response=client.call('/v1/reports/validation');report=response['result']
            st.warning('Technical benchmark separation is not organizational independence. No live approval has been granted.')
            st.json(report['decision']);table(report['checks']);table(report['outcomes'])
            with st.expander('Findings and recommendations',expanded=True):table(report['findings'])
            with st.expander('Historical monitoring and sensitivities'):table(report['monitoring']);table(report['sensitivity'])
            st.subheader('Model inventory and review scope');table(client.call('/v1/models')['result'])
            export(response,'validation')
        elif page=='Exceptions':
            st.caption('Candidate breaches require investigation. Resolving a case needs the owner credential and an evidence-based note. Original archived evidence is preserved.')
            response=client.call('/v1/exceptions');ledger=response['result']
            status=st.selectbox('Investigation status',['all','open','in_review','resolved'])
            rows=[r for r in ledger['cases'] if status=='all' or r['investigation_status']==status]
            table(rows)
            if rows:
                case_id=st.selectbox('Case to inspect',[r['case_id'] for r in rows])
                current=next(r for r in rows if r['case_id']==case_id)
                table([r for r in ledger['events'] if r['case_id']==case_id])
                with st.form('review_case'):
                    action=st.selectbox('Action',['start_review','comment','resolve','reopen'])
                    resolution=st.selectbox('Resolution (only for resolve)',['valid_market_move','false_positive','confirmed_data_error','confirmed_synthetic_injection'])
                    note=st.text_area('Investigation evidence / rationale')
                    credential=st.text_input('Owner review credential',type='password')
                    submit=st.form_submit_button('Save investigation update')
                if submit:
                    client.call('/v1/exceptions/'+case_id+'/review',{'expected_version':current['version'],'action':action,'note':note,'resolution':resolution if action=='resolve' else None},review_token=credential)
                    st.success('Review saved. Refresh to reload the latest case version.');st.rerun()
            with st.expander('Experiment with detection thresholds'):
                start=st.date_input('Detection start',date(2025,1,2));end=st.date_input('Detection end',date(2025,12,31))
                jump=st.number_input('Yield jump threshold (bp)',1.,200.,25.)
                z=st.number_input('Z-score threshold',1.,10.,4.)
                if st.button('Preview candidate breaches'):
                    result=client.call('/v1/exceptions/preview',{'start':str(start),'end':str(end),'policy':{'jump_bps':jump,'z_threshold':z}})
                    table(result['result']['preview']['cases']);export(result,'exception_preview')
            export(response,'investigations')
        elif page=='Project evidence':
            from .evidence_dashboard import render
            render(client)
        elif page=='Walk-forward research':
            from .walk_forward_dashboard import render
            render(client)
        elif page=='Credit risk':
            response=client.call('/v1/reports/credit');report=response['result']
            st.warning('Every borrower and outcome is synthetic. Scores and expected losses are not approved for actual lending.')
            st.json(report['metrics']);st.json(report['portfolio_totals']);table(report['monthly_backtests'])
            calibration=pd.DataFrame(report['calibration'])
            held=calibration[(calibration.stage=='test') & (calibration.observations>0)]
            if not held.empty:
                st.plotly_chart(px.scatter(held,x='mean_pd',y='observed_rate',color='model',size='observations',
                                          title='Synthetic test calibration: predicted PD versus observed default rate'),width='stretch')
            with st.expander('Calibration, migration and findings'):st.json(report['calibration']);table(report['migration_projections']);table(report['findings'])
            with st.form('credit_scenario'):
                dti=st.number_input('Debt-to-income ratio',0.,5.,.35)
                utilization=st.number_input('Utilization',0.,2.,.5)
                income=st.number_input('Annual income (USD)',0.,10000000.,70000.)
                delinquency=st.number_input('Delinquencies',0,100,0)
                age=st.number_input('Credit history (years)',0.,100.,8.)
                calculate=st.form_submit_button('Score synthetic scenario')
            if calculate:
                result=client.call('/v1/credit/score',{'borrowers':[{'debt_to_income':dti,'utilization':utilization,'annual_income':income,'delinquencies':delinquency,'credit_age_years':age}]})
                table(result['result']['scores']);export(result,'credit_scenario')
            export(response,'credit_research')
    except (ValueError,KeyError,TypeError,FileNotFoundError,PermissionError) as exc:
        st.error(str(exc))
        st.caption('The calculation was not accepted. Check inputs and setup; no substitute result has been generated.')
    finally:
        client.platform.close_model_runs()
