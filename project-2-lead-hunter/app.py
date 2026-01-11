import streamlit as st
import pandas as pd
import time
import random
from datetime import datetime, timedelta
import json
import requests

# --- LIBRARY IMPORTS ---
# 1. Local AI Agents (Optional - for Simulation)
try:
    import google.generativeai as genai
    from tavily import TavilyClient
    REAL_AGENTS_AVAILABLE = True
except ImportError:
    REAL_AGENTS_AVAILABLE = False

# 2. Supabase (Required for Production Mode)
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False
    create_client = None

# --- CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="OneOrigin Airr - Lead Hunter",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    .stButton>button {
        width: 100%;
        background-color: #d97706; /* Amber-600 */
        color: white;
        border: none;
        font-weight: bold;
    }
    .stButton>button:hover { background-color: #b45309; }
    div[data-testid="stMetricValue"] { font-size: 28px; color: #1e293b; }
    </style>
""", unsafe_allow_html=True)

# --- STATE MANAGEMENT ---
if 'leads' not in st.session_state:
    st.session_state.leads = []

if 'logs' not in st.session_state:
    st.session_state.logs = []

# --- SIDEBAR ---
with st.sidebar:
    st.title("⚡ OneOrigin Airr")
    st.caption("Lead Acquisition System v3.0 (n8n Edition)")
    
    st.write("---")
    
    # CONNECTION CONFIGURATION
    st.markdown("### 🔌 Connections")
    connection_mode = st.selectbox("Backend Mode", ["Simulation", "n8n + Supabase (Production)"])
    
    if connection_mode == "n8n + Supabase (Production)":
        st.info("Ensure n8n workflow is Active")
        n8n_webhook = st.text_input("n8n Webhook URL", type="password", help="The POST URL from your Webhook Node")
        supabase_url = st.text_input("Supabase Project URL", type="password")
        supabase_key = st.text_input("Supabase Service Role Key", type="password")
        
        if not SUPABASE_AVAILABLE:
            st.error("⚠️ Missing libraries! Run: pip install supabase")
    
    st.write("---")
    nav = st.radio("Navigation", ["Mission Control", "Airr Leads Database"])
    
    st.write("---")
    st.markdown("### System Status")
    if connection_mode == "n8n + Supabase (Production)" and n8n_webhook and supabase_url:
        st.success("🟢 CONNECTED TO CORE")
    else:
        st.warning("🟡 LOCAL MODE")

# --- CORE FUNCTIONS ---

def add_log(message, type="info"):
    timestamp = datetime.now().strftime("%H:%M:%S")
    color = "green" if type == "success" else "blue" if type == "info" else "orange"
    st.session_state.logs.append(f"<span style='color:{color}'>[{timestamp}]</span> {message}")

def trigger_n8n_scan(webhook_url, region, keywords, limit):
    """
    Triggers the n8n workflow via Webhook.
    """
    st.session_state.logs = []
    log_container = st.empty()
    
    add_log(f"🚀 SIGNALING n8n CORE: {region}", "start")
    
    payload = {
        "region": region,
        "keywords": keywords,
        "limit": limit
    }
    
    try:
        response = requests.post(webhook_url, json=payload)
        if response.status_code == 200:
            add_log("✅ n8n Workflow Triggered Successfully", "success")
            add_log("📡 Listening to Supabase for incoming leads...", "info")
            return True
        else:
            add_log(f"❌ n8n Error: {response.status_code} - {response.text}", "error")
            return False
    except Exception as e:
        add_log(f"❌ Connection Failed: {e}", "error")
        return False

def fetch_live_leads(url, key):
    """
    Reads from Supabase 'airr_leads' table
    """
    if not SUPABASE_AVAILABLE:
        st.error("Supabase library not installed.")
        return []
        
    try:
        supabase: Client = create_client(url, key)
        response = supabase.table("airr_leads").select("*").order("created_at", desc=True).execute()
        return response.data
    except Exception as e:
        st.error(f"Supabase Read Error: {e}")
        return []

def simulate_scan(region, keywords, limit):
    """ Fallback Simulation """
    st.session_state.logs = []
    progress_bar = st.progress(0)
    
    add_log(f"STARTING SIMULATION: {region}", "start")
    time.sleep(1)
    add_log(f"Found 3 potential universities (Simulated).", "success")
    
    for i in range(1, 4):
        time.sleep(1)
        add_log(f"Processing Simulated Lead {i}...", "info")
        new_lead = {
            "name": f"Dr. Simulated Lead {i}",
            "role": "Dean of Simulation",
            "university": f"{region} Tech {i}",
            "email": f"dean@tech{i}.edu",
            "confidence": 92,
            "status": "AUTO_APPROVED",
            "source": "Simulation",
            "match_reason": "Demo Mode"
        }
        st.session_state.leads.insert(0, new_lead)
        progress_bar.progress(i/3)
    st.rerun()

# --- PAGE: MISSION CONTROL ---
if nav == "Mission Control":
    st.title("Mission Control")
    
    # Determine which dataset to show stats for
    if connection_mode == "n8n + Supabase (Production)" and supabase_url and supabase_key:
        live_data = fetch_live_leads(supabase_url, supabase_key)
        display_leads = live_data
        count = len(live_data)
    else:
        display_leads = st.session_state.leads
        count = len(st.session_state.leads)

    # Top Stats
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Leads Found", count, "Live")
    c2.metric("Workflow Status", "Active" if connection_mode == "n8n + Supabase (Production)" else "Simulated")
    c3.metric("Avg. Confidence", "94%", "High Trust")
    c4.metric("Backend", "n8n Agent" if connection_mode == "n8n + Supabase (Production)" else "Local Python")
    
    st.markdown("---")
    
    col_controls, col_visuals = st.columns([1, 2])
    
    with col_controls:
        st.subheader("Acquisition Engine")
        with st.container(border=True):
            region_input = st.text_input("Target Region / State", placeholder="e.g. Texas")
            keywords_input = st.text_input("ICP Keywords", value="Student Success, Innovation")
            limit_input = st.slider("Max Leads", 1, 10, 3)
            
            st.markdown("###") 
            if st.button("🚀 Start Airr Scan"):
                if region_input and keywords_input:
                    if connection_mode == "n8n + Supabase (Production)":
                        if n8n_webhook and supabase_url:
                            success = trigger_n8n_scan(n8n_webhook, region_input, keywords_input, limit_input)
                            if success:
                                st.toast("Scan started! Watch the table below.")
                        else:
                            st.error("Missing Connection Details")
                    else:
                        simulate_scan(region_input, keywords_input, limit_input)
                else:
                    st.error("Enter Region and Keywords")

    with col_visuals:
        st.subheader("Live Feed")
        with st.container(border=True):
            # If connected, show live logs/data
            if st.session_state.logs:
                st.markdown("<div style='height: 100px; overflow-y: auto; background-color: #0f172a; color: #cbd5e1; padding: 10px; border-radius: 5px; font-family: monospace; font-size: 12px;'>" + 
                            "<br>".join(st.session_state.logs) + 
                            "</div>", unsafe_allow_html=True)
            
            # Auto-refresh button for Supabase results
            if connection_mode == "n8n + Supabase (Production)":
                if st.button("🔄 Refresh Live Data"):
                    st.rerun()

    # Recent Leads Preview
    st.markdown("### Recently Discovered")
    df_preview = pd.DataFrame(display_leads)
    if not df_preview.empty:
        # Standardize column names for display if coming from Supabase
        cols_to_show = ['name', 'role', 'university', 'email', 'confidence', 'status']
        # Filter only existing columns
        cols_to_show = [c for c in cols_to_show if c in df_preview.columns]
        st.dataframe(df_preview[cols_to_show].head(5), use_container_width=True, hide_index=True)
    else:
        st.info("No leads found yet.")

# --- PAGE: LEADS TABLE ---
elif nav == "Airr Leads Database":
    st.title("Airr Leads Database")
    
    if connection_mode == "n8n + Supabase (Production)" and supabase_url and supabase_key:
        display_leads = fetch_live_leads(supabase_url, supabase_key)
        st.caption("Displaying LIVE data from Supabase")
    else:
        display_leads = st.session_state.leads
        st.caption("Displaying SIMULATED/LOCAL data")

    df = pd.DataFrame(display_leads)
    
    if not df.empty:
        st.data_editor(
            df,
            column_config={
                "confidence": st.column_config.ProgressColumn(
                    "confidence",
                    format="%d%%",
                    min_value=0,
                    max_value=100,
                ),
                "email": st.column_config.LinkColumn("email"),
            },
            hide_index=True,
            use_container_width=True
        )
    else:
        st.info("Database is empty.")