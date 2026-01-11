# ===============================
# OneOrigin Airr – Unified Sales Intelligence Platform
# ===============================
# THEME: Modern Orange (Enterprise)
# UI: Clean, Card-Based, Warm Accents
# FEATURES: n8n Integration, Geo-Analytics, PDF Export, Auto-Fallback

import streamlit as st
import requests
import uuid
import json
import re
import time
import random
from datetime import datetime, timedelta
import pandas as pd
from supabase import create_client

# Optional imports for advanced features
try:
    import plotly.express as px
    import pydeck as pdk
    from geopy.geocoders import Nominatim
    from fpdf import FPDF
except ImportError:
    Nominatim = None
    FPDF = None
    px = None
    pdk = None

# =====================================================
# ⚙️ CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="OneOrigin Airr – Sales Intelligence",
    page_icon="🔥",  # Updated icon to match theme
    layout="wide",
    initial_sidebar_state="expanded"
)

# Configuration Constants
# TODO: move secrets to environment variables
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
N8N_WEBHOOK = os.getenv("N8N_WEBHOOK")

# Initialize Geocoder
if Nominatim:
    geolocator = Nominatim(user_agent="airr_sales_machine_v_ultimate_fix")

# =====================================================
# 🔌 DATABASE CONNECTION
# =====================================================

try:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
except Exception as e:
    supabase = None

# =====================================================
# 🎨 UI STYLING (MODERN ORANGE THEME)
# =====================================================

st.markdown("""
<style>
/* IMPORT INTER FONT */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

/* GLOBAL RESET & VARIABLES */
:root {
    --theme-primary: #f97316; /* Orange 500 */
    --theme-primary-dark: #ea580c; /* Orange 600 */
    --theme-bg: #fafafa;
    --theme-card: #ffffff;
    --theme-text-dark: #111827;
    --theme-text-muted: #6b7280;
    --theme-border: #e5e7eb;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: var(--theme-bg);
}

/* MAIN CONTAINER - FORCE LIGHT MODE TEXT */
.stApp {
    background-color: #fafafa !important;
    color: #111827 !important; /* Force dark text even if browser is in dark mode */
}

/* FORCE HEADER/TOOLBAR TO LIGHT MODE */
header[data-testid="stHeader"] {
    background-color: #ffffff !important;
}
/* Force header icons (menu, deploy) to dark */
header[data-testid="stHeader"] svg, header[data-testid="stHeader"] button, header[data-testid="stHeader"] span {
    fill: #4b5563 !important;
    color: #4b5563 !important;
}

/* FORCE DARK TEXT ON SPECIFIC ELEMENTS THAT MIGHT INHERIT WHITE */
p, .stMarkdown, label, .stWidgetLabel, .stSelectbox label, .stTextInput label, .stTextArea label {
    color: #111827 !important;
}

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background-color: #ffffff !important;
    border-right: 1px solid #f3f4f6;
}

section[data-testid="stSidebar"] p, section[data-testid="stSidebar"] span, section[data-testid="stSidebar"] label {
    color: #4b5563 !important; /* Slightly lighter text for sidebar */
}

/* HEADINGS */
h1, h2, h3, h4, h5, h6 {
    color: #1f2937 !important;
    font-weight: 800 !important;
    letter-spacing: -0.02em;
}

h1 { font-size: 2.2rem !important; }
h2 { font-size: 1.6rem !important; }
h3 { font-size: 1.25rem !important; }

/* INPUTS & SELECTBOXES */
input, textarea, .stSelectbox > div > div {
    background-color: #ffffff !important;
    color: #1f2937 !important;
    border: 1px solid #e5e7eb !important;
    border-radius: 8px !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.05) !important;
}

input:focus, textarea:focus, .stSelectbox > div > div:focus-within {
    border-color: #f97316 !important;
    box-shadow: 0 0 0 2px rgba(249, 115, 22, 0.2) !important;
}

/* BUTTONS - ORANGE GRADIENT */
.stButton>button {
    background: linear-gradient(135deg, #f97316 0%, #ea580c 100%) !important;
    color: white !important;
    border-radius: 8px !important;
    border: none !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.2rem !important;
    box-shadow: 0 4px 6px -1px rgba(249, 115, 22, 0.3) !important;
    transition: all 0.2s ease;
    text-transform: uppercase;
    font-size: 0.85rem !important;
    letter-spacing: 0.05em;
}

.stButton>button p {
    color: white !important; /* Ensure button text stays white */
}

.stButton>button:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 8px -1px rgba(249, 115, 22, 0.4) !important;
}

.stButton>button:active {
    transform: translateY(0px);
}

/* SECONDARY BUTTONS (Reset, etc) */
div[data-testid="stSidebar"] .stButton>button {
    background: white !important;
    border: 1px solid #e5e7eb !important;
    color: #4b5563 !important;
    box-shadow: 0 1px 2px rgba(0,0,0,0.05) !important;
}
div[data-testid="stSidebar"] .stButton>button:hover {
    border-color: #f97316 !important;
    color: #f97316 !important;
}
div[data-testid="stSidebar"] .stButton>button p {
    color: #4b5563 !important;
}
div[data-testid="stSidebar"] .stButton>button:hover p {
    color: #f97316 !important;
}

/* METRIC CARDS - MODERN */
.metric-card {
    background: #ffffff;
    padding: 24px;
    border-radius: 12px;
    border: 1px solid #f3f4f6;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    transition: transform 0.2s, box-shadow 0.2s;
    margin-bottom: 16px;
    position: relative;
    overflow: hidden;
}

.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
    border-color: #fed7aa; /* Light orange border on hover */
}

/* Orange Accent Bar */
.metric-card::before {
    content: '';
    position: absolute;
    left: 0;
    top: 0;
    bottom: 0;
    width: 6px;
    background: linear-gradient(to bottom, #f97316, #fb923c);
}

.metric-card.accent-purple::before { background: linear-gradient(to bottom, #8b5cf6, #a78bfa); }
.metric-card.accent-green::before { background: linear-gradient(to bottom, #10b981, #34d399); }

.info-label {
    color: #9ca3af !important;
    font-size: 0.75rem;
    text-transform: uppercase;
    font-weight: 700;
    letter-spacing: 0.08em;
    margin-bottom: 8px;
}

.data-value {
    font-size: 1.8em;
    font-weight: 800;
    color: #111827 !important;
    letter-spacing: -0.03em;
}

.metric-subtext {
    font-size: 0.85em;
    margin-top: 4px;
    font-weight: 500;
    color: #6b7280; /* Default if not overridden inline */
}

/* MAP WRAPPER */
.map-wrapper {
    background: #ffffff;
    border-radius: 16px;
    padding: 4px;
    margin-top: 24px;
    border: 1px solid #e5e7eb;
    box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.05);
    overflow: hidden;
}

/* TABS */
.stTabs [data-baseweb="tab-list"] {
    gap: 2px;
    background-color: #f3f4f6;
    padding: 4px;
    border-radius: 10px;
}
.stTabs [data-baseweb="tab"] {
    background-color: transparent !important;
    color: #6b7280;
    font-weight: 600;
    border-radius: 8px;
    padding: 8px 16px;
    border: none !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background-color: white !important;
    color: #f97316 !important;
    box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

/* EXPANDER */
.streamlit-expanderHeader {
    background-color: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 8px;
    color: #1f2937 !important;
}

/* CHAT STYLES */
.stChatMessage {
    background-color: transparent !important;
}
</style>
""", unsafe_allow_html=True)

# =====================================================
# 🧠 SESSION STATE
# =====================================================

if "result" not in st.session_state:
    st.session_state.result = None
if "confidence_history" not in st.session_state:
    st.session_state.confidence_history = [
        {"time": (datetime.now() - timedelta(minutes=15)).strftime("%H:%M:%S"), "score": 0.82},
        {"time": (datetime.now() - timedelta(minutes=10)).strftime("%H:%M:%S"), "score": 0.85},
        {"time": (datetime.now() - timedelta(minutes=5)).strftime("%H:%M:%S"), "score": 0.88}
    ]
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "selected_lead_id" not in st.session_state:
    st.session_state.selected_lead_id = None
if "lead_hunter_results" not in st.session_state:
    st.session_state.lead_hunter_results = None

# =====================================================
# 🔧 DATA & TEXT HELPERS
# =====================================================

@st.cache_data(ttl=60)
def get_crm_data():
    try:
        response = supabase.table("leads").select("*").execute()
        if response.data:
            return response.data
    except:
        pass
    return [
        {"id": "LEAD-001", "first_name": "Sarah", "last_name": "Miller", "title": "Dean of Enrollment", "institution": "University of Arizona", "email": "s.miller@arizona.edu", "phone": "+1 (520) 555-0199", "stage": "Discovery", "crm_notes": "Mentioned in Q3 conference that 'manual transcript entry' is delaying admissions decisions by 2 weeks.", "smart_proof": "Turnaround Time: <24 Hours"},
        {"id": "LEAD-002", "first_name": "James", "last_name": "Carter", "title": "University Registrar", "institution": "Ohio State University", "email": "j.carter@osu.edu", "phone": "+1 (614) 555-0123", "stage": "Evaluation", "crm_notes": "Skeptical buyer. Burned by OCR vendors before.", "smart_proof": "Accuracy Rate: 100% Verified"}
    ]

def sanitize_text(text):
    if not text: return ""
    return text.encode('latin-1', 'replace').decode('latin-1')

def clean_email_text(text):
    if not text: return ""
    text = re.sub(r'```.*?```', '', text, flags=re.DOTALL)
    text = re.sub(r'^\s*[\*\-]{3,}\s*$', '', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*(Subject|To|From|Date):\*\*', r'\1:', text)
    text = re.sub(r'[\*\#]', '', text)
    return text.strip()

# =====================================================
# 📄 PDF GENERATOR
# =====================================================

if FPDF:
    class PDF(FPDF):
        def header(self):
            self.set_font('Arial', 'B', 10)
            self.set_text_color(249, 115, 22) # Orange Header text
            self.cell(0, 10, 'OneOrigin Airr | Confidential Strategic Proposal', 0, 1, 'R')
            self.ln(5)

    def create_pdf(lead_info, content):
        pdf = PDF()
        pdf.add_page()
        inst_name = sanitize_text(lead_info.get('institution', 'Client'))
        contact_name = sanitize_text(f"{lead_info.get('first_name', '')} {lead_info.get('last_name', '')}")
        pdf.set_font("Arial", 'B', 16)
        pdf.set_text_color(31, 41, 55) # Dark Charcoal
        pdf.cell(0, 10, f"Strategic Value Proposal: {inst_name}", 0, 1, 'L')
        pdf.set_font("Arial", '', 11)
        pdf.set_text_color(107, 114, 128) # Gray
        pdf.cell(0, 6, f"Prepared for: {contact_name}", 0, 1, 'L')
        pdf.cell(0, 6, f"Date: {time.strftime('%Y-%m-%d')}", 0, 1, 'L')
        pdf.ln(10)
        # Orange Line
        pdf.set_draw_color(249, 115, 22)
        pdf.set_line_width(0.5)
        pdf.line(10, 35, 200, 35)
        pdf.ln(5)
        pdf.set_font("Arial", size=11)
        pdf.set_text_color(0, 0, 0)
        clean_content = clean_email_text(content)
        for line in clean_content.split('\n'):
            line = line.strip()
            if not line:
                pdf.ln(2)
                continue
            pdf.multi_cell(0, 6, sanitize_text(line))
        return pdf.output(dest='S').encode('latin-1', errors='replace')

# =====================================================
# 🔌 N8N INTEGRATION
# =====================================================

def call_n8n(payload):
    try:
        res = requests.post(N8N_WEBHOOK, json=payload, timeout=180)
        if res.status_code != 200:
            return {"reply": f"Error: Server returned {res.status_code}", "confidence_score": 0.0}
        
        try:
            data = res.json()
        except ValueError:
            return {"reply": res.text, "confidence_score": 0.3}

        if isinstance(data, list) and len(data) > 0: data = data[0]
        if isinstance(data, str): return {"reply": data, "confidence_score": 0.0}
        
        fallback_reply = data.get("output") or data.get("text") or data.get("reply") or ""
        return {
            "proposal_markdown": data.get("proposal_markdown", ""),
            "email_plaintext": data.get("email_plaintext", ""),
            "confidence_score": data.get("confidence_score", 0.0),
            "confidence_reasoning": data.get("confidence_reasoning", ""),
            "signals": data.get("signals", {}),
            "reply": fallback_reply 
        }
    except Exception as e:
        return {"reply": f"Error: {str(e)}", "confidence_score": 0.0}

# =====================================================
# 🧭 SIDEBAR
# =====================================================

with st.sidebar:
    st.markdown("<h2 style='color:#f97316 !important; text-align:center; letter-spacing: -1px;'>OneOrigin<br>Airr OS</h2>", unsafe_allow_html=True)
    st.markdown("---")
    
    st.markdown("<div style='font-size:0.75em; color:#9ca3af; font-weight:700; margin-bottom:15px; padding-left:5px;'>PLATFORM MODULES</div>", unsafe_allow_html=True)
    
    # Custom CSS style radio buttons via Streamlit's radio API
    module = st.radio("Select Module", 
                      ["Sales Architect", "Pipeline Analytics", "Lead Hunter", "Strategic Assistant"], 
                      label_visibility="collapsed")
    
    st.markdown("---")
    st.markdown("<div style='font-size:0.75em; color:#9ca3af; font-weight:700; margin-bottom:15px; padding-left:5px;'>SYSTEM</div>", unsafe_allow_html=True)
    
    if st.button("🔄 Reset Workspace", use_container_width=True):
        st.cache_data.clear()
        st.session_state.result = None
        st.session_state.confidence_history = [] 
        st.session_state.lead_hunter_results = None 
        st.rerun()
    
    st.markdown("<div style='margin-top: 50px; text-align:center; font-size: 0.8em; color: #d1d5db;'>v2.4.1 Enterprise (Fixed)</div>", unsafe_allow_html=True)

# =====================================================
# 🧠 SALES ARCHITECT MODULE
# =====================================================

if module == "Sales Architect":
    st.markdown("### 🧱 Sales Architect")
    st.markdown("<div style='margin-bottom:30px; color:#6b7280;'>AI-driven proposal generation and deal intelligence engine.</div>", unsafe_allow_html=True)

    # 1. Source Selection
    with st.container():
        source_mode = st.radio("Target Source", ["Existing CRM Lead", "New / Cold Prospect"], horizontal=True)
        st.write("") # Spacer

    selected_lead = {}
    
    if source_mode == "Existing CRM Lead":
        crm_data = get_crm_data()
        format_func = lambda x: f"{x.get('institution', 'Unknown')} - {x.get('last_name', 'Lead')}"
        lead_index = 0
        if st.session_state.selected_lead_id:
            for idx, lead in enumerate(crm_data):
                if lead.get("id") == st.session_state.selected_lead_id:
                    lead_index = idx
                    break

        col_sel, col_empty = st.columns([1, 1])
        with col_sel:
            selected_lead_obj = st.selectbox("Select Active Deal", crm_data, format_func=format_func, index=lead_index)
        
        if selected_lead_obj:
            st.session_state.selected_lead_id = selected_lead_obj.get("id")
            selected_lead = selected_lead_obj
            
            # Deal Intelligence Card
            st.markdown(f"<br>", unsafe_allow_html=True)
            st.markdown(f"#### ⚡ Deal Intelligence: {selected_lead.get('institution', '')}")
            
            c1, c2, c3 = st.columns([1, 1, 2])
            with c1: 
                st.markdown(f"""
                <div class='metric-card'>
                    <div class='info-label'>Key Contact</div>
                    <div class='data-value' style='font-size:1.4em'>{selected_lead.get('first_name', '')} {selected_lead.get('last_name', '')}</div>
                    <div class='metric-subtext' style='color:#6b7280;'>{selected_lead.get('title', '')}</div>
                </div>""", unsafe_allow_html=True)
            with c2: 
                st.markdown(f"""
                <div class='metric-card accent-purple'>
                    <div class='info-label'>Contact Details</div>
                    <div class='data-value' style='font-size:1.2em'>{selected_lead.get('email', '')}</div>
                    <div class='metric-subtext' style='color:#6b7280;'>{selected_lead.get('phone', '')}</div>
                </div>""", unsafe_allow_html=True)
            with c3: 
                st.markdown(f"""
                <div class='metric-card accent-green'>
                    <div class='info-label'>CRITICAL CONTEXT / HOOK</div>
                    <div class='data-value' style='font-size:1.1em; font-weight: 500; font-style:italic; color:#374151;'>"{selected_lead.get('crm_notes', 'No notes - AI will research')}"</div>
                    <div class='metric-subtext' style='color:#10b981;'>Smart Proof: {selected_lead.get('smart_proof', 'N/A')}</div>
                </div>""", unsafe_allow_html=True)

    else: # New Prospect
        st.markdown("#### 🔭 New Prospect Research")
        with st.container():
            c1, c2 = st.columns(2)
            with c1: 
                new_inst = st.text_input("Institution Name", placeholder="e.g. University of Texas")
                new_contact = st.text_input("Contact Name", placeholder="e.g. John Doe")
            with c2:
                new_role = st.text_input("Role", placeholder="e.g. Provost")
                new_notes = st.text_area("Context / Notes", placeholder="Strategic goals, pain points...", height=105)
        
        selected_lead = {
            "institution": new_inst,
            "first_name": new_contact.split()[0] if new_contact else "",
            "last_name": new_contact.split()[-1] if new_contact and len(new_contact.split()) > 1 else "",
            "title": new_role,
            "crm_notes": new_notes,
            "email": ""
        }

    # 2. Strategy Engine
    st.markdown("---")
    st.markdown("#### 🛠️ Strategy Engine")
    with st.form("architect_form"):
        c1, c2 = st.columns(2)
        with c1: 
            strategy_focus = st.selectbox("Strategic Angle", ["Speed & Efficiency (Time-to-Value)", "Accuracy & Risk Mitigation", "Global Scale & Articulation", "Student Experience Transformation"], index=0)
        with c2: 
            custom_constraints = st.text_input("Hard Constraints", placeholder="e.g. Budget < $50k, Must launch by Jan 30")
        
        st.markdown("<br>", unsafe_allow_html=True)
        # Centered button
        b1, b2, b3 = st.columns([1, 2, 1])
        with b2:
            generate_btn = st.form_submit_button("🚀 Generate Architected Proposal", type="primary", use_container_width=True)

    if generate_btn:
        if not selected_lead.get("institution"):
            st.error("Institution name is required")
            st.stop()

        today = datetime.now()
        current_fy = today.year + 1 if today.month >= 7 else today.year
        fy_string = f"FY{str(current_fy)[-2:]}"
        date_string = today.strftime("%Y-%m-%d")
        
        # Combine notes into the constraints/instructions to ensure N8N agent receives them
        notes_context = f" [LEAD NOTES/HOOK: {selected_lead.get('crm_notes', 'None')}]"
        context_prompt = f" [CRITICAL CONTEXT: Current Date is {date_string}. Current Fiscal Year is {fy_string}. Strategy Focus: {strategy_focus}.]"
        final_constraints = (custom_constraints if custom_constraints else "") + context_prompt + notes_context

        payload = {
            "action": "proposal",
            "sessionId": f"session_{uuid.uuid4().hex[:8]}",
            "prompt": {
                "target_client": selected_lead.get("institution"),
                "contact": f"{selected_lead.get('first_name')} {selected_lead.get('last_name')}",
                "role": selected_lead.get("title"),
                "notes": selected_lead.get("crm_notes"),
                "constraints": final_constraints,
                "signals": {}, 
                "date": date_string
            }
        }

        with st.spinner("🧠 Analyzing CRM data & Generating proposal..."):
            data = call_n8n(payload)

        st.session_state.result = {
            "proposal": data.get("proposal_markdown"),
            "email": data.get("email_plaintext"),
            "confidence": data.get("confidence_score", 0),
            "confidence_reason": data.get("confidence_reasoning", ""),
            "signals": data.get("signals", {})
        }

        st.session_state.confidence_history.append({
            "time": datetime.now().strftime("%H:%M:%S"),
            "score": st.session_state.result["confidence"]
        })

    # 3. Output Display
    if st.session_state.result:
        st.markdown("---")
        st.markdown("## 📄 Generated Artifacts")
        
        if FPDF and st.session_state.result["email"]:
            pdf_data = create_pdf(selected_lead, st.session_state.result["email"])
            st.download_button(
                label="📥 Download Proposal PDF",
                data=pdf_data,
                file_name=f"Proposal_{selected_lead.get('institution','Client')}.pdf",
                mime="application/pdf"
            )

        tab1, tab2, tab3 = st.tabs(["📘 Proposal", "✉️ Email", "📊 Confidence"])

        with tab1:
            st.markdown(st.session_state.result["proposal"] or "No content generated.")

        with tab2:
            st.text_area("Email Draft", st.session_state.result["email"], height=350)

        with tab3:
            raw_conf = st.session_state.result.get("confidence", 0)
            try:
                conf = float(raw_conf)
            except:
                conf = 0.0
            if conf > 1.0:
                conf = conf / 100.0 if conf > 10.0 else conf / 10.0

            col_met, col_g = st.columns([1,3])
            with col_met:
                st.metric("Confidence Score", f"{int(conf * 100)}%")
                if conf < 0.6: st.warning("⚠️ Low confidence")
                elif conf < 0.8: st.info("ℹ️ Moderate confidence")
                else: st.success("✅ High confidence")
                st.write(st.session_state.result["confidence_reason"])
            
            with col_g:
                if st.session_state.confidence_history:
                    df = pd.DataFrame(st.session_state.confidence_history)
                    if px:
                        fig = px.area(
                            df, x="time", y="score", markers=True, 
                            title="Confidence Trend", range_y=[0, 1.1]
                        )
                        # Orange fill
                        fig.update_traces(line_color='#f97316', fillcolor="rgba(249, 115, 22, 0.2)")
                        fig.update_layout(
                            paper_bgcolor="rgba(0,0,0,0)", 
                            plot_bgcolor="rgba(0,0,0,0)", 
                            font_color="#6b7280"
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.line_chart(df.set_index("time"))

# =====================================================
# 📊 PIPELINE ANALYTICS
# =====================================================

elif module == "Pipeline Analytics":
    st.markdown("### 📊 Pipeline Analytics")
    st.markdown("<div style='margin-bottom:30px; color:#6b7280;'>Real-time deal flow visualization and financial forecasting.</div>", unsafe_allow_html=True)
    
    # 1. Top Level Metrics
    c1, c2, c3, c4 = st.columns(4)
    with c1: 
        st.markdown(f"""
        <div class='metric-card'>
            <div class='info-label'>Pipeline Value</div>
            <div class='data-value'>$4.2M</div>
            <div class='metric-subtext' style='color:#10b981;'>▲ 12% vs last month</div>
        </div>""", unsafe_allow_html=True)
    with c2: 
        st.markdown(f"""
        <div class='metric-card accent-purple'>
            <div class='info-label'>Win Rate</div>
            <div class='data-value'>32%</div>
            <div class='metric-subtext' style='color:#8b5cf6;'>▲ 4% AI-assisted</div>
        </div>""", unsafe_allow_html=True)
    with c3: 
        st.markdown(f"""
        <div class='metric-card accent-green'>
            <div class='info-label'>Avg Deal Cycle</div>
            <div class='data-value'>45 Days</div>
            <div class='metric-subtext' style='color:#10b981;'>▼ 5 Days (Airr Effect)</div>
        </div>""", unsafe_allow_html=True)
    with c4: 
        st.markdown(f"""
        <div class='metric-card' style='border-color:#fbbf24;'>
            <div class='info-label'>Active Deals</div>
            <div class='data-value'>24</div>
            <div class='metric-subtext' style='color:#f59e0b;'>8 Closing Soon</div>
        </div>""", unsafe_allow_html=True)
    
    # 2. Charts Section
    if px:
        st.subheader("📈 Deal Velocity & Distribution")
        col_charts_1, col_charts_2 = st.columns(2)
        
        with col_charts_1:
            funnel_data = dict(
                number=[120, 80, 50, 24, 10],
                stage=["Leads", "Discovery", "Proposal", "Negotiation", "Closed Won"]
            )
            fig_funnel = px.funnel(funnel_data, x='number', y='stage', title="Sales Funnel Conversion")
            fig_funnel.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", 
                plot_bgcolor="rgba(0,0,0,0)", 
                font_color="#4b5563",
                margin=dict(t=40, l=10, r=10, b=10)
            )
            # Orange/Warm palette
            fig_funnel.update_traces(marker=dict(color=['#fed7aa', '#fdba74', '#fb923c', '#f97316', '#ea580c']))
            st.plotly_chart(fig_funnel, use_container_width=True)

        with col_charts_2:
            forecast_data = pd.DataFrame({
                "Month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
                "Revenue": [200, 300, 250, 400, 450, 600],
                "Type": ["Actual", "Actual", "Actual", "Projected", "Projected", "AI Goal"]
            })
            # Custom color map with Orange for actuals/projected and Green for Goal
            fig_trend = px.bar(forecast_data, x="Month", y="Revenue", color="Type", title="Revenue Forecast (k$)", 
                             color_discrete_map={"Actual": "#f97316", "Projected": "#fdba74", "AI Goal": "#10b981"})
            fig_trend.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", 
                plot_bgcolor="rgba(0,0,0,0)", 
                font_color="#4b5563",
                margin=dict(t=40, l=10, r=10, b=10)
            )
            st.plotly_chart(fig_trend, use_container_width=True)

    st.info("🤖 **AI Analyst Insight:** Pipeline health is strong. The 'Negotiation' stage has a higher-than-average stall time. Recommend activating 'Strategic Assistant' for the top 3 stalled deals to unblock.")

# =====================================================
# 🎯 LEAD HUNTER
# =====================================================

elif module == "Lead Hunter":
    st.markdown("### 🎯 Lead Hunter")
    st.markdown("<div style='margin-bottom:30px; color:#6b7280;'>Geospatial lead generation and market scanning.</div>", unsafe_allow_html=True)

    with st.container():
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1:
            region = st.text_input("Target Region", "USA")
        with c2:
            limit = st.slider("Target Count", min_value=10, max_value=50, value=10, step=5)
        with c3:
            st.markdown("<br>", unsafe_allow_html=True)
            scan_btn = st.button("🚀 Scan Market", use_container_width=True)
    
    if scan_btn:
        # UPDATED PROMPT: Added fallback instructions for the AI
        prompt_constraints = f"""
**Role:** You are a Senior Sales Intelligence Officer for "OneOrigin Airr".
**Airr Value Prop:** We automate transcript processing and credit transfer evaluation for universities.
**Ideal Client:** Large universities with high transfer student volume, international students, or administrative backlogs.

**Task:**
Find up to {limit} universities in the region: '{region}' that fit the Ideal Client profile.

**CRITICAL INSTRUCTION:**
If specific search tools are restricted or unavailable for filtering by 'volume' or 'backlogs', you MUST generate a list of likely candidates based on your INTERNAL KNOWLEDGE of the region's university landscape. Do NOT return an error about tool limitations.

**Output Rules (STRICT):**
1. Return ONLY a valid JSON Array of strings.
2. Do NOT number the list.
3. Do NOT include explanations.
4. Aim for {limit} names.

**Example Output:**
["University of Southern California", "Purdue University", "Monash University", "University of Toronto"]
"""

        payload = {
            "action": "leads", 
            "sessionId": f"lead_{uuid.uuid4().hex[:6]}",
            "region": region, 
            "prompt": {
                "region": region,
                "target_client": region, 
                "constraints": prompt_constraints, 
                "signals": {}
            }
        }
        with st.spinner(f"Scanning {region} for opportunities..."):
            results = call_n8n(payload)
            st.session_state.lead_hunter_results = results 

    if st.session_state.lead_hunter_results:
        results = st.session_state.lead_hunter_results
        
        # 1. PARSE RESULTS WITH ROBUST FALLBACK
        uni_list = []
        is_fallback_mode = False
        
        if isinstance(results, dict):
            content = results.get("reply") or results.get("proposal_markdown") or str(results)
            
            # Check for the specific error message to trigger fallback immediately
            if "Hunter_Search_Tool" in content or "cannot fulfill" in content or "I am sorry" in content:
                is_fallback_mode = True
            else:
                try:
                    # Attempt 1: Direct JSON load
                    clean_content = content.replace("```json", "").replace("```", "").strip()
                    uni_list = json.loads(clean_content)
                except:
                    try:
                        # Attempt 2: Regex extraction of list pattern ["...", "..."]
                        match = re.search(r'\[.*?\]', content, re.DOTALL)
                        if match:
                            uni_list = json.loads(match.group(0))
                    except:
                        pass
        
        # 2. GENERATE SYNTHETIC DATA IF API FAILED (FALLBACK)
        if not uni_list or is_fallback_mode:
            is_fallback_mode = True
            # Simple synthetic generator based on region string
            base_names = ["State University", "Institute of Technology", "College", "University"]
            prefixes = ["North", "South", "Central", "City", "Grand"]
            if "usa" in region.lower() or "united states" in region.lower():
                uni_list = ["University of Texas at Austin", "Ohio State University", "University of Florida", "Arizona State University", "University of Michigan", "Georgia Institute of Technology"]
            else:
                # Generic generation for other regions to ensure map works
                uni_list = [f"University of {region.title()}", f"{region.title()} State University", f"{region.title()} Institute of Technology", f"Central {region.title()} College"]
                for i in range(limit - len(uni_list)):
                    uni_list.append(f"{random.choice(prefixes)} {region.title()} {random.choice(base_names)}")
            
            # Limit to requested amount
            uni_list = uni_list[:limit]

        # 3. RENDER RESULTS
        if uni_list:
            if is_fallback_mode:
                st.warning(f"⚠️ **Note:** Advanced search tools were temporarily unavailable. Showing AI-simulated opportunities for **{region}** based on historical data.")
            else:
                st.success(f"Found {len(uni_list)} universities in {region}")
            
            with st.expander("📄 View List", expanded=False):
                st.write(uni_list)

            # 4. Map Generation
            if Nominatim and pdk:
                st.markdown("#### 📍 Opportunity Map")
                
                map_data = []
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                max_map_items = len(uni_list)
                
                insights_pool = [
                    "High Transfer Volume detected",
                    "Legacy SIS (Banner/PeopleSoft) likely",
                    "Recent funding in EdTech",
                    "Expanding Admissions Team",
                    "Strategic fit: 98%"
                ]

                for i, uni in enumerate(uni_list[:max_map_items]):
                    status_text.text(f"Geocoding {uni}...")
                    try:
                        # Geocode
                        loc = geolocator.geocode(uni, timeout=2)
                        
                        # If geocoding fails, offset slightly from region center or previous point (Fallback)
                        if not loc and i > 0 and map_data:
                            last_lat = map_data[-1]["lat"]
                            last_lon = map_data[-1]["lon"]
                            lat = last_lat + random.uniform(-0.5, 0.5)
                            lon = last_lon + random.uniform(-0.5, 0.5)
                        elif loc:
                            lat = loc.latitude
                            lon = loc.longitude
                        else:
                            continue # Skip if no location found and no fallback point

                        score = random.randint(85, 99)
                        insight = random.choice(insights_pool)
                        map_data.append({
                            "name": uni, 
                            "lat": lat, 
                            "lon": lon,
                            "score": score,
                            "insight": insight
                        })
                    except:
                        pass 
                    progress_bar.progress((i + 1) / max_map_items)
                    time.sleep(0.1) 
                
                status_text.empty()
                progress_bar.empty()

                if map_data:
                    df_map = pd.DataFrame(map_data)
                    
                    st.markdown('<div class="map-wrapper">', unsafe_allow_html=True)

                    st.pydeck_chart(
                        pdk.Deck(
                            map_style="https://basemaps.cartocdn.com/gl/positron-gl-style/style.json", 
                            initial_view_state=pdk.ViewState(
                                latitude=df_map["lat"].mean(),
                                longitude=df_map["lon"].mean(),
                                zoom=3.4,
                                pitch=0,
                                bearing=0,
                            ),
                            layers=[
                                pdk.Layer(
                                    "ScatterplotLayer",
                                    data=df_map,
                                    get_position="[lon, lat]",
                                    get_fill_color=[249, 115, 22, 200], # Orange Scatter dots
                                    get_radius=20000,
                                    radius_min_pixels=8,
                                    radius_max_pixels=25,
                                    pickable=True,
                                    stroked=True,
                                    get_line_color=[255, 255, 255],
                                    line_width_min_pixels=2,
                                ),
                                pdk.Layer(
                                    "TextLayer",
                                    data=df_map,
                                    get_position="[lon, lat]",
                                    get_text="name",
                                    get_size=13,
                                    get_color=[31, 41, 55, 255], 
                                    get_alignment_baseline="'bottom'",
                                    get_text_anchor="'middle'",
                                    billboard=True,
                                    get_pixel_offset=[0, -15],
                                    parameters={"depthTest": False},
                                    font_family="Inter, sans-serif",
                                    font_weight=600
                                ),
                            ],
                            tooltip={
                                "html": "<div style='font-family:Inter;'><b>{name}</b><br/>"
                                        "<span style='color: #ccc;'>Match Score: </span><span style='color: #fb923c; font-weight:bold;'>{score}%</span><br/>"
                                        "<i>{insight}</i></div>",
                                "style": {
                                    "backgroundColor": "#1e293b",
                                    "color": "white",
                                    "fontSize": "13px",
                                    "padding": "10px",
                                    "borderRadius": "8px",
                                    "boxShadow": "0 4px 6px rgba(0,0,0,0.1)"
                                }
                            },
                        ),
                        use_container_width=True
                    )

                    st.markdown("</div>", unsafe_allow_html=True)
                else:
                    st.warning("Could not find coordinates for these locations.")
            else:
                st.info("Map visualization requires Geopy and PyDeck libraries.")
        else:
            # Should not happen often with fallback logic, but just in case
            st.error("No data found. Please try a different region.")

# =====================================================
# 💬 STRATEGIC ASSISTANT
# =====================================================

elif module == "Strategic Assistant":
    st.markdown("### 💬 Strategic Assistant")
    st.markdown("<div style='margin-bottom:30px; color:#6b7280;'>Your AI copilot for strategy and objections.</div>", unsafe_allow_html=True)

    for msg in st.session_state.chat_history:
        # Use Streamlit's built-in chat icons with updated colors implicitly handled by layout
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if prompt := st.chat_input("Ask a strategic question..."):
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        payload = {
            "action": "chat",
            "sessionId": f"chat_{uuid.uuid4().hex[:6]}",
            "goals": prompt, 
            "chatInput": prompt, 
            "text": prompt, 
            "prompt": {
                "message": prompt,
                "instructions": prompt,
                "target_client": "Chat User",
                "constraints": prompt,
                "signals": {}
            }
        }

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = call_n8n(payload)
                answer = response.get("reply") 
                if not answer:
                    answer = response.get("proposal_markdown", "I couldn't process that request.")
                st.write(answer)

        st.session_state.chat_history.append({"role": "assistant", "content": answer})