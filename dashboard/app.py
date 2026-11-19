"""Streamlit dashboard. Run: streamlit run dashboard/app.py"""
import json
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title='MATH 699P | ITSM Incident Analytics', layout='wide')
st.title('ITSM Incident Analytics & Reassignment Risk')
st.caption('Research prototype, not a live ServiceNow instance. Demo data is SYNTHETIC.')
choice = st.sidebar.radio('Data source', ['Synthetic demo','UCI event log results'])
folder = ROOT / ('outputs/demo' if choice=='Synthetic demo' else 'outputs/real')
if not (folder/'dashboard_incidents.csv').exists():
    st.warning(f'No analysis output found. Run python scripts/run_pipeline.py {"--demo" if choice=="Synthetic demo" else ""}')
    st.stop()
if choice=='Synthetic demo':
    st.warning('SYNTHETIC DEMO — values and model scores do not describe an actual company.')
data = pd.read_csv(folder/'dashboard_incidents.csv')
metrics = json.loads((folder/'metrics.json').read_text())
priority_choices = sorted(data['priority'].dropna().unique().tolist())
selected = st.sidebar.multiselect('Priorities', priority_choices, default=priority_choices)
filtered = data.loc[data['priority'].isin(selected)].copy()
a,b,c,d = st.columns(4)
a.metric('Incidents',f'{len(filtered):,}')
b.metric('Future reassignment rate',f'{filtered.future_reassignment.mean():.1%}' if len(filtered) else 'N/A')
c.metric('Median resolution (hours)',f'{filtered.resolution_hours.median():.1f}' if len(filtered) else 'N/A')
d.metric('Holdout average precision',f'{metrics["average_precision"]:.3f}')
st.subheader('Tickets by priority')
st.bar_chart(filtered.groupby('priority', dropna=False).size().rename('tickets'))
st.subheader('Reassignment rate by category')
st.bar_chart(filtered.groupby('category', dropna=False)['future_reassignment'].mean().rename('rate'))
st.subheader('High-risk cases in held-out period')
risk = filtered[filtered['predicted_risk'].notna()].sort_values('predicted_risk',ascending=False)
st.dataframe(risk[['number','opened_at','priority','category','assignment_group','predicted_risk','future_reassignment']].head(50), use_container_width=True)
st.caption('Predictions only exist for the held-out test period. The future outcome column is for retrospective evaluation, not a live-system feature.')
st.markdown('**Model evaluation:** Holdout average precision = '+f'{metrics["average_precision"]:.3f}; baseline = {metrics["baseline_average_precision"]:.3f}.')
st.info('The made_sla field from the source is not interpreted here. Its semantics and measurement timing must be validated before claiming SLA prediction.')
