import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from config import PROCESSED,REPORTS,SERIES

st.set_page_config(page_title='AETHER | Energy Intelligence',page_icon='⚡',layout='wide',initial_sidebar_state='expanded')
st.markdown('''<style>
:root{--bg:#080d16;--panel:#111a29;--muted:#8ea0b8;--line:#233148;--cyan:#37d6d0;--green:#8de0a1}
.stApp{background:linear-gradient(145deg,#080d16 0%,#0b1320 60%,#101a29 100%);color:#e8eef7}
[data-testid="stMetric"]{background:#111a29;border:1px solid #233148;padding:16px 18px;border-radius:12px}
[data-testid="stSidebar"]{background:#0d1522;border-right:1px solid #233148}
[data-testid="stHeader"]{background:transparent}
.block-container{padding-top:1.6rem;max-width:1600px}
h1,h2,h3{letter-spacing:-.03em}
.smallcap{color:#8ea0b8;font-size:11px;letter-spacing:.16em;text-transform:uppercase}
</style>''',unsafe_allow_html=True)
st.markdown('<div class="smallcap">AETHER / EUROPEAN POWER SYSTEMS / RESEARCH TERMINAL</div>',unsafe_allow_html=True)
st.title('Energy Intelligence')
st.caption('Demand & renewable generation analytics · Historical OPSD data · Research and decision support, not a trading system')
with st.sidebar:
    st.markdown('### CONTROL ROOM')
    label=st.selectbox('Market series',list(SERIES))
    st.markdown('---')
    st.markdown('**Data source**  \nOpen Power System Data · hourly historical observations')
    st.markdown('**Validation**  \nExpanding-window chronological backtest')
slug=label.split('·')[-1].strip().lower().replace(' ','_')
p=PROCESSED/f'{slug}.csv'; m=REPORTS/f'{slug}_backtest_metrics.csv'; q=REPORTS/f'{slug}_backtest_predictions.csv'
if not p.exists():
    st.warning('No real dataset has been processed yet. Run `python run_pipeline.py` from this project folder. The dashboard does not invent or substitute observations.')
    st.code('python -m pip install -r requirements.txt\npython run_pipeline.py\nstreamlit run dashboard.py',language='bash'); st.stop()
df=pd.read_csv(p,parse_dates=['timestamp'],index_col='timestamp').sort_index()
min_d,max_d=df.index.min().date(),df.index.max().date()
start,end=st.columns(2); start_date=start.date_input('From',value=max(min_d,max_d-pd.Timedelta(days=90)),min_value=min_d,max_value=max_d); end_date=end.date_input('To',value=max_d,min_value=min_d,max_value=max_d)
view=df.loc[str(start_date):str(end_date)]
if view.empty: st.info('Select a date range containing observations.'); st.stop()
latest=float(view.actual.iloc[-1]); avg=float(view.actual.mean()); peak=float(view.actual.max())
a,b,c,d=st.columns(4); a.metric('Latest observation',f'{latest:,.0f} MW'); b.metric('Period average',f'{avg:,.0f} MW'); c.metric('Period peak',f'{peak:,.0f} MW'); d.metric('Observed hours',f'{len(view):,}')
st.markdown('### SYSTEM LOAD / GENERATION')
fig=go.Figure(); fig.add_trace(go.Scatter(x=view.index,y=view.actual,mode='lines',name='Observed',line=dict(color='#37d6d0',width=1.7),fill='tozeroy',fillcolor='rgba(55,214,208,.07)'))
fig.update_layout(template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',height=390,margin=dict(l=10,r=10,t=20,b=10),xaxis_title='',yaxis_title='MW',legend=dict(orientation='h',y=1.08)); st.plotly_chart(fig,use_container_width=True)
if m.exists() and q.exists():
    metrics=pd.read_csv(m); pred=pd.read_csv(q,parse_dates=['timestamp'])
    st.markdown('### MODEL PERFORMANCE / OUT-OF-SAMPLE')
    agg=metrics.groupby('model')[['MAE','RMSE','WAPE_pct']].mean().sort_values('WAPE_pct')
    x,y,z=st.columns(3)
    best=agg.index[0]; x.metric('Lowest mean WAPE',best); y.metric('WAPE',f"{agg.loc[best,'WAPE_pct']:.2f}%"); z.metric('Backtest folds',int(metrics.fold.nunique()))
    st.dataframe(agg.style.format('{:.2f}'),use_container_width=True)
    st.caption('Scores are computed from chronological held-out windows. They are historical research results, not live forecasts or evidence of trading profitability.')
    selected=st.selectbox('Inspect held-out forecast model',pred.model.unique())
    chart=pred[pred.model==selected].tail(24*14)
    f=go.Figure(); f.add_trace(go.Scatter(x=chart.timestamp,y=chart.actual,name='Actual',line=dict(color='#e7edf7',width=1.5))); f.add_trace(go.Scatter(x=chart.timestamp,y=chart.forecast,name='Forecast',line=dict(color='#f4b860',width=1.5,dash='dot')))
    f.update_layout(template='plotly_dark',paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',height=330,margin=dict(l=10,r=10,t=20,b=10),yaxis_title='MW'); st.plotly_chart(f,use_container_width=True)
    st.download_button('Download backtest predictions',pred.to_csv(index=False).encode(),file_name=f'{slug}_predictions.csv',mime='text/csv')
else: st.info('Backtest outputs not found. Run the pipeline to train and evaluate models.')
st.markdown('### DESK NOTES')
st.info('Commercial context: improved demand and renewable forecasts can support operational planning and risk awareness. A deployment-grade day-ahead model additionally needs forecast-origin weather, outage schedules, interconnector flows, market fundamentals, monitoring and operational sign-off.')
