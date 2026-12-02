import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone
from governance import generate, validate, quality_score, allowed, DOMAINS
st.set_page_config(page_title='AeroMDG | Aviation Data Governance',page_icon='✈️',layout='wide')
st.title('✈️ AeroMDG')
st.caption('Aviation aftermarket • Master data governance & analytics • Independent portfolio prototype')
@st.cache_data
def load(): return generate()
data=load(); metrics,issues=validate(data)
if 'audit' not in st.session_state: st.session_state.audit=[]
if 'reviewed' not in st.session_state: st.session_state.reviewed=set()
role=st.sidebar.selectbox('Simulated role',['Viewer','Steward','Admin'])
domains=st.sidebar.multiselect('Data domains',list(data),default=list(data))
st.sidebar.info('Synthetic data. Role selection demonstrates permissions; it is not authentication.')
m=metrics[metrics.domain.isin(domains)]; q=issues[issues.domain.isin(domains)].copy(); q['review_status']=q.issue_id.map(lambda x:'Reviewed' if x in st.session_state.reviewed else 'Open')
a,b,c,d=st.columns(4)
a.metric('Master records',f'{sum(len(data[x]) for x in domains):,}'); b.metric('Rule pass rate',f'{quality_score(m):.2f}%'); c.metric('Open findings',int((q.review_status=='Open').sum())); d.metric('High severity open',int(((q.severity=='High')&(q.review_status=='Open')).sum()))
tabs=st.tabs(['Overview','Master data','Issue workbench','Access governance','Data lineage','Documentation'])
with tabs[0]:
    if not m.empty:
        l,r=st.columns(2)
        l.plotly_chart(px.bar(m,x='domain',y='score',color='dimension',barmode='group',title='Quality by domain and dimension',range_y=[0,100]),use_container_width=True)
        r.plotly_chart(px.bar(q.groupby(['domain','severity']).size().reset_index(name='findings'),x='domain',y='findings',color='severity',title='Validation findings by severity'),use_container_width=True)
    st.dataframe(m,hide_index=True,use_container_width=True)
    st.download_button('Download KPI report',m.to_csv(index=False),'quality_kpis.csv')
    st.caption('Quality score = passed record-rule checks / total record-rule checks. Findings are not unique records. Accuracy against real-world sources is not measured.')
with tabs[1]:
    for domain in domains:
        st.subheader(domain); st.dataframe(data[domain],hide_index=True,use_container_width=True); st.download_button(f'Export {domain}',data[domain].to_csv(index=False),f'{domain.lower()}_master.csv')
with tabs[2]:
    severity=st.multiselect('Severity',['High','Medium'],default=['High','Medium']); filtered=q[q.severity.isin(severity)]
    st.dataframe(filtered,hide_index=True,use_container_width=True)
    st.download_button('Export issue register',filtered.to_csv(index=False),'issues.csv')
    pending=filtered.loc[filtered.review_status=='Open','issue_id'].tolist()
    selected=st.selectbox('Select finding to acknowledge',pending,index=None)
    if st.button('Mark as reviewed',disabled=not selected or not allowed(role,'resolve')):
        st.session_state.reviewed.add(selected); st.session_state.audit.append({'timestamp':datetime.now(timezone.utc).isoformat(),'role':role,'action':'review','target':selected}); st.rerun()
    st.caption('Review acknowledges a finding; it does not correct source data or improve quality scores.')
with tabs[3]:
    st.subheader('Role permission matrix'); st.table(pd.DataFrame([{'role':r,**{a:allowed(r,a) for a in ['read','resolve','manage']}} for r in ['Viewer','Steward','Admin']]))
    if st.button('Record access review',disabled=not allowed(role,'manage')):
        st.session_state.audit.append({'timestamp':datetime.now(timezone.utc).isoformat(),'role':role,'action':'access review','target':'permission matrix'})
    st.dataframe(pd.DataFrame(st.session_state.audit),use_container_width=True); st.download_button('Export session audit',pd.DataFrame(st.session_state.audit).to_csv(index=False),'audit.csv')
    st.warning('Demo-only controls and session audit; no production identity management or persistent audit storage.')
with tabs[4]:
    st.graphviz_chart('digraph { rankdir=LR; "Synthetic master data" -> "Pandas ingestion" -> "Validation rules" -> "KPI aggregation" -> "Dashboard"; "Validation rules" -> "Issue register" -> "Steward review" -> "Session audit"; "Supplier master" -> "Referential integrity"; "Material master" -> "Referential integrity"; "Referential integrity" -> "Validation rules"; }')
with tabs[5]:
    st.markdown('### Governance standards\nRequired fields, unique identifiers, approved reference values and supplier referential integrity. High severity findings require steward review.\n### Data dictionary')
    st.table(pd.DataFrame([{'domain':d,'field':f,'required':True} for d,fields in DOMAINS.items() for f in fields]))
    st.markdown('### Operating model\nData owner approves rules; steward investigates findings; consumers monitor KPIs. Source corrections require verified evidence and approval. No real aviation certification is implied.')
