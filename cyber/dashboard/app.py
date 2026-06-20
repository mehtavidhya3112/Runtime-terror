import streamlit as st
import pandas as pd
import plotly.express as px
from api_client import get_stats, get_alerts, post_simulated_attack

st.set_page_config(page_title="Cyber Threat Monitoring", layout="wide")

# Custom CSS for that Dark Neon Cyber aesthetic
st.markdown("""
<style>
    .stApp { background-color: #050505; color: #00ffff; }
    h1, h2, h3 { color: #ff00ff; text-shadow: 0 0 5px #ff00ff; }
    .css-1d391kg { background-color: #111; border: 1px solid #39ff14; }
    .stButton>button { border: 1px solid #ff00ff; color: #ff00ff; background-color: transparent; }
    .stButton>button:hover { background-color: #ff00ff; color: #000; }
</style>
""", unsafe_allow_html=True)

st.title(">> CYBER THREAT MONITORING PLATFORM <<")
st.markdown("---")

# Fetch Data
stats = get_stats()
alerts_data = get_alerts()

# KPI Row
col1, col2, col3, col4 = st.columns(4)
col1.metric("TOTAL EVENTS", stats["total_events"])
col2.metric("ACTIVE ALERTS", stats["active_alerts"])
col3.metric("CRITICAL ALERTS", stats["critical_alerts"])
col4.metric("AVG RISK SCORE", f"{stats['avg_risk_score']}/100")

st.markdown("---")

# Main Content
colA, colB = st.columns([2, 1])

with colA:
    st.subheader(":: ACTIVE THREAT LOG ::")
    if alerts_data:
        df = pd.DataFrame(alerts_data)
        st.dataframe(df[["timestamp", "entity_id", "threat_type", "severity", "risk_score"]], use_container_width=True)
        
        # Simple Visualization
        fig = px.bar(df, x="threat_type", y="risk_score", color="severity", 
                     color_discrete_map={"Critical": "#ff0000", "High": "#ffaa00", "Medium": "#ffff00", "Low": "#00ff00"},
                     title="Risk Distribution by Threat Type", template="plotly_dark")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("System Normal. No alerts detected.")

with colB:
    st.subheader(":: DEMO CONTROLS ::")
    st.markdown("Use this panel to simulate a live attack during the hackathon pitch.")
    
    if st.button("!! INJECT SIMULATED ATTACK !!", use_container_width=True):
        success = post_simulated_attack()
        if success:
            st.success("Attack simulated. Alert generated.")
            st.rerun()
        else:
            st.error("API Connection Failed. Is FastAPI running?")
            
    st.markdown("---")
    st.subheader(":: PLAYBOOK CHECKLIST ::")
    if alerts_data:
        latest_alert = alerts_data[-1]
        st.warning(f"**Target Entity:** {latest_alert['entity_id']} | **Threat:** {latest_alert['threat_type']}")
        for rec in latest_alert.get("recommendation", []):
            st.checkbox(rec)