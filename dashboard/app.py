import streamlit as st
import pandas as pd
import plotly.express as px
import time
from api_client import get_stats, get_alerts, post_simulated_attack, resolve_alert, reset_alerts

st.set_page_config(page_title="SOC Cyber Threat Center", layout="wide")

# Custom CSS for that Dark Neon Cyber aesthetic
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Share+Tech+Mono&family=Inter:wght@300;400;600&display=swap');

    /* Root container styling */
    .stApp {
        background: radial-gradient(circle at 50% 50%, #080c14, #020408);
        color: #e2f1f8;
        font-family: 'Inter', sans-serif;
    }

    /* Glowing Cyber Headers */
    h1, h2, h3, .glowing-header {
        font-family: 'Orbitron', sans-serif;
        color: #00ffff !important;
        text-shadow: 0 0 10px rgba(0, 255, 255, 0.6), 0 0 20px rgba(0, 255, 255, 0.2);
        letter-spacing: 2px;
    }
    
    /* Sidebar Styling */
    section[data-testid="stSidebar"] {
        background-color: #05080c !important;
        border-right: 1px solid #00f0ff;
        box-shadow: 0 0 15px rgba(0, 240, 255, 0.15);
    }
    
    /* System Status LED Indicator */
    .led-green {
        display: inline-block;
        width: 10px;
        height: 10px;
        background-color: #39ff14;
        border-radius: 50%;
        box-shadow: 0 0 8px #39ff14, 0 0 15px #39ff14;
        margin-right: 8px;
        vertical-align: middle;
    }

    /* Severity and Status Badges */
    .badge {
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-family: 'Share Tech Mono', monospace;
        font-size: 0.85em;
        text-align: center;
        display: inline-block;
    }
    .badge-critical {
        background-color: rgba(255, 0, 85, 0.15);
        color: #ff0055;
        border: 1px solid #ff0055;
        box-shadow: 0 0 8px rgba(255, 0, 85, 0.25);
    }
    .badge-high {
        background-color: rgba(255, 170, 0, 0.15);
        color: #ffaa00;
        border: 1px solid #ffaa00;
        box-shadow: 0 0 8px rgba(255, 170, 0, 0.25);
    }
    .badge-medium {
        background-color: rgba(255, 240, 0, 0.15);
        color: #fff000;
        border: 1px solid #fff000;
    }
    .badge-low {
        background-color: rgba(57, 255, 20, 0.15);
        color: #39ff14;
        border: 1px solid #39ff14;
    }
    .badge-resolved {
        background-color: rgba(0, 240, 255, 0.15);
        color: #00f0ff;
        border: 1px solid #00f0ff;
    }

    /* Glowing Card panel */
    .neon-card {
        background: rgba(10, 16, 26, 0.85);
        border: 1px solid #ff00ff;
        box-shadow: 0 0 12px rgba(255, 0, 255, 0.15);
        border-radius: 8px;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    /* Interactive Button Styling */
    .stButton>button {
        border: 1px solid #00f0ff !important;
        color: #00f0ff !important;
        background-color: rgba(0, 240, 255, 0.05) !important;
        box-shadow: 0 0 5px rgba(0, 240, 255, 0.1);
        font-family: 'Orbitron', sans-serif !important;
        transition: all 0.3s ease !important;
    }
    .stButton>button:hover {
        background-color: #00f0ff !important;
        color: #000000 !important;
        box-shadow: 0 0 15px rgba(0, 240, 255, 0.5) !important;
    }
    
    .resolve-btn>div>button {
        border: 1px solid #ff00ff !important;
        color: #ff00ff !important;
        background-color: rgba(255, 0, 255, 0.05) !important;
        box-shadow: 0 0 5px rgba(255, 0, 255, 0.1) !important;
    }
    .resolve-btn>div>button:hover {
        background-color: #ff00ff !important;
        color: #000000 !important;
        box-shadow: 0 0 15px rgba(255, 0, 255, 0.5) !important;
    }

    /* Customize Streamlit's container width/borders */
    .css-1d391kg { background-color: #0c1017; border: 1px solid #00f0ff; }
</style>
""", unsafe_allow_html=True)

st.title(">> SOC CYBER THREAT CENTER <<")
st.markdown("---")

# Fetch Data
stats = get_stats()
active_alerts = get_alerts(status="Active")
resolved_alerts = get_alerts(status="Resolved")

# Sidebar Status & Controls
st.sidebar.markdown("### SYSTEM CONTROLS")
st.sidebar.markdown("""
<div style="border:1px solid #00f0ff; padding:12px; border-radius:6px; background-color:rgba(0, 240, 255, 0.05); margin-bottom:15px; font-family:'Share Tech Mono', monospace;">
    <span class="led-green"></span> <strong>STATUS:</strong> <span style="color:#39ff14;">SECURE // ONLINE</span>
</div>
""", unsafe_allow_html=True)

# Sidebar Filters
st.sidebar.markdown("### ALERT FILTERS")
severity_filter = st.sidebar.multiselect("Severity Category", ["Critical", "High", "Medium", "Low"], default=["Critical", "High", "Medium", "Low"])
threats = list(set([a.get("threat_type") for a in active_alerts + resolved_alerts])) if (active_alerts or resolved_alerts) else ["brute_force", "port_scan", "exfiltration", "impossible_travel", "unknown_anomaly"]
threat_filter = st.sidebar.multiselect("Threat Classification", threats, default=threats)
min_risk = st.sidebar.slider("Minimum Risk Score", 0.0, 100.0, 0.0, 1.0)

st.sidebar.markdown("---")
st.sidebar.markdown("### DEMO SCENARIOS")
col_sync, col_reset = st.sidebar.columns(2)
with col_sync:
    if st.button("🔄 SYNC API", use_container_width=True):
        st.toast("Syncing with FastAPI Backend...")
        st.rerun()
with col_reset:
    if st.button("☢️ RESET DB", use_container_width=True):
        if reset_alerts():
            st.toast("Database reset successfully!")
            time.sleep(0.5)
            st.rerun()
        else:
            st.sidebar.error("Failed to reset.")

# Apply filters
filtered_active = active_alerts
if severity_filter:
    filtered_active = [a for a in filtered_active if a.get("severity") in severity_filter]
if threat_filter:
    filtered_active = [a for a in filtered_active if a.get("threat_type") in threat_filter]
filtered_active = [a for a in filtered_active if a.get("risk_score", 0) >= min_risk]

# KPI Metric Row
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.markdown(f"""
    <div style="border-left:4px solid #00ffff; padding-left:15px; background:rgba(255,255,255,0.02); padding-top:10px; padding-bottom:10px;">
        <span style="font-size:0.85em; color:#a3a3a3; font-family:'Orbitron';">TOTAL LOG EVENTS</span><br>
        <span style="font-size:2em; font-weight:bold; color:#00ffff; font-family:'Share Tech Mono';">{stats["total_events"]}</span>
    </div>
    """, unsafe_allow_html=True)
with k2:
    st.markdown(f"""
    <div style="border-left:4px solid #ff00ff; padding-left:15px; background:rgba(255,255,255,0.02); padding-top:10px; padding-bottom:10px;">
        <span style="font-size:0.85em; color:#a3a3a3; font-family:'Orbitron';">ACTIVE ALERTS</span><br>
        <span style="font-size:2em; font-weight:bold; color:#ff00ff; font-family:'Share Tech Mono';">{len(active_alerts)}</span>
    </div>
    """, unsafe_allow_html=True)
with k3:
    st.markdown(f"""
    <div style="border-left:4px solid #ff0055; padding-left:15px; background:rgba(255,255,255,0.02); padding-top:10px; padding-bottom:10px;">
        <span style="font-size:0.85em; color:#a3a3a3; font-family:'Orbitron';">CRITICAL THREATS</span><br>
        <span style="font-size:2em; font-weight:bold; color:#ff0055; font-family:'Share Tech Mono';">{stats["critical_alerts"]}</span>
    </div>
    """, unsafe_allow_html=True)
with k4:
    st.markdown(f"""
    <div style="border-left:4px solid #39ff14; padding-left:15px; background:rgba(255,255,255,0.02); padding-top:10px; padding-bottom:10px;">
        <span style="font-size:0.85em; color:#a3a3a3; font-family:'Orbitron';">AVG RISK LEVEL</span><br>
        <span style="font-size:2em; font-weight:bold; color:#39ff14; font-family:'Share Tech Mono';">{stats["avg_risk_score"]}/100</span>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs([
    "🖥️ THREAT CONTROL CENTER", 
    "📊 SECURITY ANALYTICS", 
    "🛠️ THREAT SIMULATOR", 
    "📜 MITIGATION ARCHIVE"
])

with tab1:
    col_logs, col_play = st.columns([2, 1])
    
    with col_logs:
        st.subheader(":: ACTIVE THREAT LOG ::")
        if filtered_active:
            df = pd.DataFrame(filtered_active)
            df = df[["id", "timestamp", "entity_id", "threat_type", "risk_score", "severity"]]
            df = df.sort_values(by="risk_score", ascending=False)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("System Normal. No active alerts match the selected filters.")
            
    with col_play:
        st.subheader(":: THREAT INVESTIGATION ::")
        if active_alerts:
            # Let the analyst choose an alert to triage
            alert_ids = [a["id"] for a in active_alerts]
            selected_id = st.selectbox("Select Target Alert ID", alert_ids)
            selected_alert = next(a for a in active_alerts if a["id"] == selected_id)
            
            # Severity color tag
            sev = selected_alert.get("severity", "Medium")
            sev_class = f"badge-{sev.lower()}"
            
            st.markdown(f"""
            <div class="neon-card">
                <h4 style="color:#ff00ff; margin-top:0; font-family:'Orbitron';">INVESTIGATING {selected_alert['id']}</h4>
                <p style="margin:5px 0;"><strong>Target Entity:</strong> <code>{selected_alert['entity_id']}</code></p>
                <p style="margin:5px 0;"><strong>Threat Type:</strong> <code>{selected_alert['threat_type']}</code></p>
                <p style="margin:5px 0;"><strong>Risk Score:</strong> <span style="color:#00ffff; font-weight:bold;">{selected_alert['risk_score']}/100</span></p>
                <p style="margin:5px 0;"><strong>Severity:</strong> <span class="badge {sev_class}">{sev}</span></p>
            </div>
            """, unsafe_allow_html=True)
            
            st.subheader(":: MITIGATION PLAYBOOK ::")
            st.markdown("Verify containment playbook actions to authorize network isolation:")
            
            recs = selected_alert.get("recommendation", [])
            checked_recs = []
            for i, rec in enumerate(recs):
                checked = st.checkbox(f"{rec}", key=f"rec_{selected_id}_{i}")
                checked_recs.append(checked)
                
            st.markdown("---")
            if all(checked_recs) if recs else False:
                st.success("Containment protocol ready. Auth signature verified.")
                st.markdown('<div class="resolve-btn">', unsafe_allow_html=True)
                if st.button("☣️ EXECUTE CONTAINMENT", use_container_width=True):
                    with st.spinner("Locking down entity and severing connections..."):
                        if resolve_alert(selected_id):
                            st.toast(f"Containment active. {selected_id} isolated.")
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error("Failed to execute containment.")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.info("Check all playbook items to unlock containment protocol.")
                st.button("☣️ CONTAINMENT LOCKED", disabled=True, use_container_width=True)
        else:
            st.success("No active threats. Playbook engine offline.")

with tab2:
    st.subheader(":: SECURITY INSIGHTS & ANALYTICS ::")
    if active_alerts:
        df_active = pd.DataFrame(active_alerts)
        
        c1, c2 = st.columns(2)
        with c1:
            # Chart 1: Threat Type Frequency
            threat_counts = df_active['threat_type'].value_counts().reset_index()
            threat_counts.columns = ['Threat Vector', 'Incidents']
            fig1 = px.bar(threat_counts, x='Threat Vector', y='Incidents',
                          color='Threat Vector',
                          title="Active Threat Vector Frequencies",
                          template="plotly_dark",
                          color_discrete_sequence=px.colors.sequential.Electric_r)
            fig1.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#00ffff',
                title_font_family='Orbitron',
                title_font_color='#00ffff'
            )
            st.plotly_chart(fig1, use_container_width=True)
            
        with c2:
            # Chart 2: Severity Pie Chart
            sev_counts = df_active['severity'].value_counts().reset_index()
            sev_counts.columns = ['Severity', 'Count']
            fig2 = px.pie(sev_counts, values='Count', names='Severity', hole=0.4,
                          color='Severity',
                          color_discrete_map={"Critical": "#ff0055", "High": "#ffaa00", "Medium": "#fff000", "Low": "#39ff14"},
                          title="Severity Category Breakdown",
                          template="plotly_dark")
            fig2.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#00ffff',
                title_font_family='Orbitron',
                title_font_color='#00ffff'
            )
            st.plotly_chart(fig2, use_container_width=True)
            
        # Chart 3: Timeline Risk Scatter
        df_timeline = df_active.copy()
        df_timeline['timestamp'] = pd.to_datetime(df_timeline['timestamp'])
        df_timeline = df_timeline.sort_values(by='timestamp')
        fig3 = px.scatter(df_timeline, x='timestamp', y='risk_score',
                          color='severity',
                          size='risk_score',
                          hover_data=['entity_id', 'threat_type'],
                          color_discrete_map={"Critical": "#ff0055", "High": "#ffaa00", "Medium": "#fff000", "Low": "#39ff14"},
                          title="Incident Timeline & Risk Score Mapping",
                          template="plotly_dark")
        fig3.update_traces(mode='lines+markers', line=dict(color='rgba(0, 240, 255, 0.2)', width=1.5))
        fig3.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#00ffff',
            title_font_family='Orbitron',
            title_font_color='#00ffff',
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)'),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', range=[0, 105])
        )
        st.plotly_chart(fig3, use_container_width=True)
    else:
        st.info("System Normal. Visual charts offline due to empty queue.")

with tab3:
    st.subheader(":: SECURITY INCIDENT SIMULATION DECK ::")
    st.markdown("Use this deck to inject custom threat vectors. The event is ingested by the FastAPI backend, dynamically matched to SOC knowledge-base playbooks, and logged.")
    
    with st.form("simulator_form"):
        sim_entity = st.text_input("Target Entity ID", value="USR-105")
        sim_event = st.selectbox("Trigger Mechanism", ["login_bypass", "port_scan_burst", "data_exfiltration_leak", "impossible_travel_check", "anomalous_api_burst"])
        sim_threat = st.selectbox("Threat Signature", ["brute_force", "port_scan", "exfiltration", "impossible_travel", "unknown_anomaly"])
        sim_risk = st.slider("Risk Weight Score", 1.0, 100.0, 95.0, 0.5)
        
        submitted = st.form_submit_button("💥 INJECT SIMULATED INCIDENT", use_container_width=True)
        if submitted:
            with st.spinner("Compiling incident payload and streaming alerts..."):
                success = post_simulated_attack(
                    user_id=sim_entity,
                    event_type=sim_event,
                    threat_type=sim_threat,
                    risk_score=sim_risk
                )
                if success:
                     st.toast(f"Incident injected for {sim_entity}!")
                     st.success(f"Threat incident generated for entity: {sim_entity}")
                     time.sleep(0.5)
                     st.rerun()
                else:
                     st.error("Failed to inject incident. Is the backend API running?")

with tab4:
    st.subheader(":: INCIDENT MITIGATION ARCHIVE :: - RESOLVED INCIDENTS")
    st.markdown("Historical archive of all resolved incidents which have been analyzed, isolated, and mitigated.")
    
    if resolved_alerts:
        df_res = pd.DataFrame(resolved_alerts)
        df_res = df_res[["id", "timestamp", "entity_id", "threat_type", "risk_score", "resolved_at"]]
        df_res = df_res.sort_values(by="resolved_at", ascending=False)
        st.dataframe(df_res, use_container_width=True, hide_index=True)
    else:
        st.info("Archive empty. No mitigated threats logged.")