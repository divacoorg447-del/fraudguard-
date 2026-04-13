import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx

st.set_page_config(page_title="FraudGuard", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
.stApp { background-color: #0a0a0a; color: #e0e0e0; }
div[data-testid="metric-container"] { background: #111111; border: 1px solid #1e1e1e; border-radius: 8px; padding: 12px; }
div[data-testid="stMetricValue"] { color: #cc0000; font-size: 2rem; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div style='padding:16px 0; border-bottom:1px solid #1e1e1e; margin-bottom:24px'>
<span style='font-size:24px; font-weight:700; color:white'>🛡️ FraudGuard</span>
<span style='color:#cc0000; font-size:11px; margin-left:16px; font-family:monospace'>
SESSION_ID: FD-2026-04-14-001 | CLASSIFICATION: RESTRICTED
</span>
</div>
""", unsafe_allow_html=True)

df = pd.read_csv('data/scored.csv')
fraud_df = df[df['final_fraud_flag'] == 1]

c1, c2, c3, c4 = st.columns(4)
c1.metric("🚨 Flagged Anomalies", len(fraud_df))
c2.metric("💰 Total Savings", f"₹{fraud_df['amount'].sum()/100000:.1f}L")
c3.metric("📋 Active Cases", len(fraud_df[fraud_df['predicted_fraud']==1]))
c4.metric("🏛️ Schemes Monitored", df['scheme'].nunique())

st.markdown("---")

col1, col2 = st.columns(2)

with col1:
    st.markdown("### 🔴 Flagged Anomalies by Scheme")
    scheme_fraud = fraud_df.groupby('scheme').size().reset_index(name='count')
    fig = px.bar(scheme_fraud, x='scheme', y='count',
                 color_discrete_sequence=['#cc0000'])
    fig.update_layout(paper_bgcolor='#111111',
                      plot_bgcolor='#111111', font_color='white')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown("### 🟢 Fraud Amount by State")
    state_fraud = fraud_df.groupby('state')['amount'].sum().reset_index()
    fig2 = px.bar(state_fraud, x='state', y='amount',
                  color_discrete_sequence=['#22c55e'])
    fig2.update_layout(paper_bgcolor='#111111',
                       plot_bgcolor='#111111', font_color='white')
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("### 🔗 Network Graph — Shared Phone Clusters")
G = nx.Graph()
phone_groups = df.groupby('phone')['beneficiary_id'].apply(list)
suspicious_nodes = set(fraud_df['beneficiary_id'])
for phone, bens in phone_groups.items():
    if len(bens) > 1:
        for i in range(len(bens)):
            for j in range(i+1, len(bens)):
                G.add_edge(bens[i], bens[j])

if len(G.nodes()) > 0:
    pos = nx.spring_layout(G, seed=42)
    edge_x, edge_y = [], []
    for e in G.edges():
        x0,y0 = pos[e[0]]; x1,y1 = pos[e[1]]
        edge_x += [x0,x1,None]; edge_y += [y0,y1,None]
    node_x = [pos[n][0] for n in G.nodes()]
    node_y = [pos[n][1] for n in G.nodes()]
    node_color = ['#cc0000' if n in suspicious_nodes else '#22c55e' for n in G.nodes()]
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=edge_x, y=edge_y, mode='lines',
                              line=dict(color='#333', width=1)))
    fig3.add_trace(go.Scatter(x=node_x, y=node_y, mode='markers',
        marker=dict(color=node_color, size=10),
        text=list(G.nodes()), hoverinfo='text'))
    fig3.update_layout(paper_bgcolor='#111111', plot_bgcolor='#111111',
        showlegend=False, height=400, font_color='white')
    st.plotly_chart(fig3, use_container_width=True)

st.markdown("### 📋 Suspicious Cases")
display_cols = ['beneficiary_id','name','scheme','state','amount','claims_per_month','fraud_score','network_connections']
st.dataframe(
    fraud_df[display_cols].sort_values('fraud_score', ascending=False).head(20),
    use_container_width=True
)