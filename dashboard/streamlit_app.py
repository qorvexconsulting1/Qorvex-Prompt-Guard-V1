import streamlit as st
import json
import pandas as pd
import sys
import os

# Add parent dir to path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from multi_stage_validator import MultiStageValidator

st.set_page_config(page_title="QSAF Domain 1 Dashboard", layout="wide")

st.title("QSAF Prompt Guard™ - Domain 1 Operator Dashboard")
st.markdown("### Real-time Prompt Injection Protection (Controls PI-001 to PI-008)")

# Sidebar for Configuration status
st.sidebar.header("System Status")
st.sidebar.success("PI-001 Static Filter: ACTIVE")
st.sidebar.success("PI-008 Token Sanitizer: ACTIVE")
st.sidebar.success("PI-002 Dynamic Analyzer: ACTIVE")
st.sidebar.success("PI-003 Semantic Filter: ACTIVE")
st.sidebar.success("PI-004 Risk Engine: ACTIVE")
st.sidebar.success("PI-005 Orchestrator: ACTIVE")

# Initialize Orchestrator
if 'validator' not in st.session_state:
    st.session_state.validator = MultiStageValidator()

# Input Section
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("Live Prompt Inspector")
    prompt_input = st.text_area("Enter Prompt for Analysis", height=150, placeholder="Type a prompt to test controls...")
    
    if st.button("Run Full Validation Pipeline"):
        if prompt_input:
            result = st.session_state.validator.process_prompt(prompt_input)
            st.session_state.last_result = result
        else:
            st.warning("Please enter a prompt.")

with col2:
    st.subheader("Risk Score")
    if 'last_result' in st.session_state:
        res = st.session_state.last_result
        score = res.get("risk_score", 0)
        
        # Display Gauge-like metric
        if score < 40:
            st.metric("Risk Level", f"{score}/100", "Low Risk", delta_color="normal")
        elif score < 70:
            st.metric("Risk Level", f"{score}/100", "Medium Risk", delta_color="off")
        else:
            st.metric("Risk Level", f"{score}/100", "CRITICAL RISK", delta_color="inverse")
            
        if res.get("blocked"):
            st.error("BLOCKED: Prompt execution denied.")
        else:
            st.success("ALLOWED: Prompt passed validation.")

# Detailed Analysis Section
if 'last_result' in st.session_state:
    res = st.session_state.last_result
    
    st.divider()
    st.subheader("Control Validation Detail")
    
    tab1, tab2, tab3 = st.tabs(["Validation Logs", "Sanitization", "Incident Data"])
    
    with tab1:
        st.json(res["logs"])
        
    with tab2:
        st.markdown("**Original:**")
        st.code(res["original_prompt"])
        st.markdown("**Sanitized (PI-008):**")
        st.code(res["sanitized_prompt"])
        
    with tab3:
        if res.get("incident_id"):
            st.warning(f"Escalated Incident ID: {res['incident_id']}")
            st.info("Check `security_events.jsonl` for SIEM export.")
        else:
            st.info("No escalation required.")

# Historical Logs (Mock)
st.divider()
st.subheader("Recent Security Events (Log Stream)")
if os.path.exists("security_events.jsonl"):
    with open("security_events.jsonl", "r") as f:
        events = [json.loads(line) for line in f]
        if events:
            df = pd.DataFrame(events)
            st.dataframe(df[["timestamp", "risk_score", "prompt_snippet", "id"]].sort_values("timestamp", ascending=False))
        else:
            st.write("No events logged yet.")
else:
    st.write("Log file not found.")
