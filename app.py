import streamlit as st
import os
import ssl
import time
import json
from datetime import datetime, timedelta
import random

# Fix SSL in corporate environments
os.environ["GRPC_SSL_CIPHER_SUITES"] = "HIGH+ECDSA:HIGH+RSA"

from dotenv import load_dotenv
load_dotenv()

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from src.graph import app
from src.mock_db import MOCK_USERS, COMPANY_CATALOG

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# PAGE CONFIG
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.set_page_config(
    page_title="AMID — AI Multi-Agent IT Decision System",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# CUSTOM CSS — PREMIUM DARK GLASSMORPHISM
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@20..48,100..700,0..1,-50..200');

    /* ── Global Reset ── */
    * { font-family: 'Inter', sans-serif !important; }

    /* ── Preserve Material Icons for Streamlit internals ── */
    .material-symbols-rounded,
    [data-testid="stExpanderToggleIcon"] span,
    [class*="material"] {
        font-family: 'Material Symbols Rounded', sans-serif !important;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0a1628 0%, #0d1f3c 50%, #0a1628 100%);
    }

    /* Remove default Streamlit padding */
    .block-container { padding-top: 1rem !important; max-width: 1400px; }
    
    /* ── Hide Streamlit defaults ── */
    #MainMenu, footer, header { visibility: hidden; }
    .stDeployButton { display: none; }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1f3c 0%, #091428 100%) !important;
        border-right: 1px solid rgba(0, 212, 255, 0.1);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #94a3b8;
    }

    /* ── Glassmorphism Cards ── */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px;
        margin-bottom: 16px;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(0, 212, 255, 0.2);
        box-shadow: 0 8px 32px rgba(0, 212, 255, 0.08);
        transform: translateY(-2px);
    }

    /* ── Stat Cards ── */
    .stat-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 24px 28px;
        text-align: center;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
    }
    .stat-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #00d4ff, #8b5cf6);
        border-radius: 16px 16px 0 0;
    }
    .stat-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 40px rgba(0, 212, 255, 0.15);
        border-color: rgba(0, 212, 255, 0.3);
    }
    .stat-value {
        font-size: 2.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00d4ff, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        line-height: 1.2;
    }
    .stat-label {
        font-size: 0.85rem;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 600;
        margin-top: 8px;
    }

    /* ── Pipeline Nodes ── */
    .pipeline-node {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 16px;
        text-align: center;
        transition: all 0.4s ease;
        position: relative;
    }
    .pipeline-node.active {
        border-color: rgba(0, 212, 255, 0.6);
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.2), inset 0 0 20px rgba(0, 212, 255, 0.05);
        background: rgba(0, 212, 255, 0.05);
    }
    .pipeline-node.completed {
        border-color: rgba(34, 197, 94, 0.5);
        background: rgba(34, 197, 94, 0.05);
    }
    .pipeline-node.inactive {
        opacity: 0.4;
    }
    .node-icon { font-size: 1.8rem; margin-bottom: 6px; }
    .node-name { font-weight: 600; font-size: 0.85rem; color: #e2e8f0; }
    .node-status {
        font-size: 0.7rem;
        color: #64748b;
        margin-top: 4px;
        font-weight: 500;
    }

    /* ── Agent Badges ── */
    .agent-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 600;
        letter-spacing: 0.5px;
        margin-bottom: 6px;
    }
    .badge-router { background: rgba(234, 179, 8, 0.15); color: #eab308; border: 1px solid rgba(234, 179, 8, 0.3); }
    .badge-justification { background: rgba(249, 115, 22, 0.15); color: #f97316; border: 1px solid rgba(249, 115, 22, 0.3); }
    .badge-software { background: rgba(0, 212, 255, 0.15); color: #00d4ff; border: 1px solid rgba(0, 212, 255, 0.3); }
    .badge-hardware { background: rgba(168, 85, 247, 0.15); color: #a855f7; border: 1px solid rgba(168, 85, 247, 0.3); }
    .badge-compliance { background: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid rgba(239, 68, 68, 0.3); }
    .badge-action { background: rgba(34, 197, 94, 0.15); color: #22c55e; border: 1px solid rgba(34, 197, 94, 0.3); }

    /* ── Status Badges ── */
    .status-approved {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        background: rgba(34, 197, 94, 0.15);
        color: #22c55e;
        border: 1px solid rgba(34, 197, 94, 0.3);
    }
    .status-rejected {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        background: rgba(239, 68, 68, 0.15);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.3);
    }
    .status-pending {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        background: rgba(245, 158, 11, 0.15);
        color: #f59e0b;
        border: 1px solid rgba(245, 158, 11, 0.3);
    }
    .status-processing {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        background: rgba(0, 212, 255, 0.15);
        color: #00d4ff;
        border: 1px solid rgba(0, 212, 255, 0.3);
        animation: pulse-glow 2s infinite;
    }
    @keyframes pulse-glow {
        0%, 100% { box-shadow: 0 0 5px rgba(0, 212, 255, 0.2); }
        50% { box-shadow: 0 0 15px rgba(0, 212, 255, 0.4); }
    }

    /* ── Title Styles ── */
    .page-title {
        font-size: 2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00d4ff, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 4px;
        line-height: 1.3;
    }
    .page-subtitle {
        color: #64748b;
        font-size: 0.95rem;
        font-weight: 400;
        margin-bottom: 24px;
    }
    .section-title {
        font-size: 1.1rem;
        font-weight: 700;
        color: #e2e8f0;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    /* ── Asset Pills ── */
    .asset-pill {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 500;
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: #cbd5e1;
        margin: 4px;
        transition: all 0.2s ease;
    }
    .asset-pill:hover {
        border-color: rgba(0, 212, 255, 0.3);
        background: rgba(0, 212, 255, 0.08);
    }
    .asset-pill-hw {
        border-color: rgba(168, 85, 247, 0.3);
        background: rgba(168, 85, 247, 0.08);
        color: #c4b5fd;
    }
    .asset-pill-sw {
        border-color: rgba(0, 212, 255, 0.3);
        background: rgba(0, 212, 255, 0.08);
        color: #67e8f9;
    }

    /* ── Timeline ── */
    .timeline-item {
        padding: 16px 20px;
        border-left: 3px solid rgba(255, 255, 255, 0.08);
        margin-left: 12px;
        margin-bottom: 4px;
        transition: all 0.3s ease;
        border-radius: 0 12px 12px 0;
        background: rgba(255, 255, 255, 0.01);
    }
    .timeline-item:hover {
        background: rgba(255, 255, 255, 0.03);
        border-left-color: rgba(0, 212, 255, 0.5);
    }
    .timeline-item.approved { border-left-color: #22c55e; }
    .timeline-item.rejected { border-left-color: #ef4444; }
    .timeline-item.pending { border-left-color: #f59e0b; }
    .timeline-title {
        font-weight: 600;
        color: #e2e8f0;
        font-size: 0.95rem;
    }
    .timeline-meta {
        font-size: 0.8rem;
        color: #64748b;
        margin-top: 4px;
    }

    /* ── Chat Messages (custom override) ── */
    [data-testid="stChatMessage"] {
        background: rgba(255, 255, 255, 0.02) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 16px !important;
        padding: 16px !important;
        margin-bottom: 12px !important;
        backdrop-filter: blur(10px) !important;
    }
    [data-testid="stChatMessage"]:hover {
        border-color: rgba(0, 212, 255, 0.15) !important;
    }

    /* ── Fix chat avatar rendering ── */
    [data-testid="stChatMessage"] [data-testid="chatAvatarIcon-user"],
    [data-testid="stChatMessage"] [data-testid="chatAvatarIcon-assistant"] {
        display: none !important;
    }
    [data-testid="stChatMessage"] .stChatMessageAvatarContainer {
        overflow: hidden !important;
        border-radius: 50% !important;
        min-width: 36px !important;
        max-width: 36px !important;
        min-height: 36px !important;
        max-height: 36px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }

    /* ── Chat Input ── */
    [data-testid="stChatInput"] textarea {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(0, 212, 255, 0.2) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
    }
    [data-testid="stChatInput"] textarea:focus {
        border-color: rgba(0, 212, 255, 0.5) !important;
        box-shadow: 0 0 20px rgba(0, 212, 255, 0.1) !important;
    }

    /* ── Selectbox & Radio ── */
    [data-testid="stSelectbox"] > div > div {
        background: rgba(255, 255, 255, 0.05) !important;
        border-color: rgba(255, 255, 255, 0.1) !important;
        border-radius: 10px !important;
    }
    
    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background: rgba(255, 255, 255, 0.03);
        border-radius: 12px;
        padding: 4px;
        border: 1px solid rgba(255, 255, 255, 0.06);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 10px 20px;
        font-weight: 600;
        color: #64748b;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(0, 212, 255, 0.1) !important;
        color: #00d4ff !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background: transparent !important;
    }
    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }

    /* ── Dividers ── */
    hr {
        border-color: rgba(255, 255, 255, 0.06) !important;
        margin: 24px 0 !important;
    }

    /* ── Expander ── */
    [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.02) !important;
        border: 1px solid rgba(255, 255, 255, 0.06) !important;
        border-radius: 12px !important;
    }

    /* ── Compliance Cards ── */
    .compliance-check {
        padding: 14px 18px;
        border-radius: 10px;
        margin-bottom: 8px;
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 0.9rem;
    }
    .compliance-pass {
        background: rgba(34, 197, 94, 0.06);
        border-left: 3px solid #22c55e;
        color: #bbf7d0;
    }
    .compliance-fail {
        background: rgba(239, 68, 68, 0.06);
        border-left: 3px solid #ef4444;
        color: #fecaca;
    }

    /* ── Logo ── */
    .logo-text {
        font-size: 1.8rem;
        font-weight: 800;
        background: linear-gradient(135deg, #00d4ff, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: -0.5px;
    }
    .logo-sub {
        font-size: 0.7rem;
        color: #475569;
        letter-spacing: 2px;
        text-transform: uppercase;
        font-weight: 600;
    }

    /* ── Connector line between pipeline nodes ── */
    .connector {
        display: flex;
        align-items: center;
        justify-content: center;
        color: rgba(255,255,255,0.15);
        font-size: 1.2rem;
        padding: 0 2px;
    }
    .connector.active { color: rgba(0, 212, 255, 0.6); }
    .connector.completed { color: rgba(34, 197, 94, 0.5); }

    /* ── Scrollbar ── */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(255, 255, 255, 0.2);
    }

    /* ── Profile Card ── */
    .profile-card {
        text-align: center;
        padding: 32px 24px;
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        position: relative;
        overflow: hidden;
    }
    .profile-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 80px;
        background: linear-gradient(135deg, rgba(0,212,255,0.15), rgba(139,92,246,0.15));
    }
    .profile-avatar {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        background: linear-gradient(135deg, #00d4ff, #8b5cf6);
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2rem;
        margin: 0 auto 16px;
        position: relative;
        z-index: 1;
        border: 3px solid #0a1628;
    }
    .profile-name {
        font-size: 1.4rem;
        font-weight: 700;
        color: #f1f5f9;
        position: relative;
        z-index: 1;
    }
    .profile-role {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        background: rgba(0, 212, 255, 0.12);
        color: #00d4ff;
        border: 1px solid rgba(0, 212, 255, 0.25);
        margin-top: 8px;
        position: relative;
        z-index: 1;
    }

    /* ── Catalog Section ── */
    .catalog-section {
        background: rgba(255,255,255, 0.02);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 12px;
        padding: 16px 20px;
        margin-bottom: 12px;
    }
    .catalog-title {
        font-weight: 700;
        color: #00d4ff;
        font-size: 0.85rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 10px;
    }
    .catalog-item {
        font-size: 0.85rem;
        color: #94a3b8;
        padding: 4px 0;
        border-bottom: 1px solid rgba(255,255,255,0.03);
    }
</style>
""", unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# SESSION STATE INITIALIZATION
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
if "messages" not in st.session_state:
    st.session_state.messages = []

if "debug_logs" not in st.session_state:
    st.session_state.debug_logs = []

if "selected_user" not in st.session_state:
    st.session_state.selected_user = "alice"

if "request_history" not in st.session_state:
    # Simulated history for the dashboard
    st.session_state.request_history = [
        {"item": "Figma Pro License", "category": "Software", "status": "approved", "agent": "Action", "time": "2 hours ago", "user": "alice"},
        {"item": "RTX 4090", "category": "Hardware", "status": "rejected", "agent": "Compliance", "time": "5 hours ago", "user": "charlie"},
        {"item": "Cursor IDE", "category": "Software", "status": "approved", "agent": "Action", "time": "1 day ago", "user": "charlie"},
        {"item": "Dropbox Business", "category": "Software", "status": "rejected", "agent": "Compliance", "time": "1 day ago", "user": "bob"},
        {"item": "MacBook Pro M3", "category": "Hardware", "status": "approved", "agent": "Action", "time": "2 days ago", "user": "alice"},
        {"item": "Asana Premium", "category": "Software", "status": "rejected", "agent": "SoftwareEval", "time": "3 days ago", "user": "bob"},
    ]

if "pipeline_state" not in st.session_state:
    st.session_state.pipeline_state = {
        "router": "inactive",
        "justification": "inactive",
        "software_eval": "inactive",
        "hardware_eval": "inactive",
        "compliance": "inactive",
        "action": "inactive",
    }

if "system_state" not in st.session_state:
    user_data = MOCK_USERS[st.session_state.selected_user]
    st.session_state.system_state = {
        "messages": [],
        "user_metadata": user_data.copy(),
        "active_agent": "None",
        "request_category": None,
        "justification_status": None,
        "router_output": None,
        "justification_output": None,
        "eval_output": None,
        "compliance_output": None
    }


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# HELPER FUNCTIONS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
AGENT_MAP = {
    "router": ("🔀", "Router", "badge-router"),
    "justification": ("📋", "Justification", "badge-justification"),
    "software_eval": ("💻", "Software Eval", "badge-software"),
    "hardware_eval": ("🖥️", "Hardware Eval", "badge-hardware"),
    "compliance": ("🛡️", "Compliance", "badge-compliance"),
    "action": ("🚀", "Action", "badge-action"),
}

def get_agent_badge_html(agent_key):
    icon, name, css = AGENT_MAP.get(agent_key, ("🤖", "System", "badge-router"))
    return f'<span class="agent-badge {css}">{icon} {name}</span>'

def get_pipeline_node_html(key, icon, name, status="inactive"):
    css_class = status
    status_text = {"inactive": "Waiting", "active": "Processing...", "completed": "Done ✓", "error": "Failed ✗"}.get(status, "")
    return f'''<div class="pipeline-node {css_class}">
        <div class="node-icon">{icon}</div>
        <div class="node-name">{name}</div>
        <div class="node-status">{status_text}</div>
    </div>'''

def update_pipeline_state(active_agent, result_state):
    """Update pipeline visualization state based on graph result."""
    agent_order = ["router", "justification", "software_eval", "hardware_eval", "compliance", "action"]
    p = st.session_state.pipeline_state

    # Reset all
    for a in agent_order:
        p[a] = "inactive"

    if not active_agent or active_agent == "None":
        return

    # Determine which path was taken
    category = result_state.get("request_category")
    eval_key = "software_eval" if category == "Software" else "hardware_eval"
    path = ["router", "justification", eval_key, "compliance", "action"]

    found = False
    for a in path:
        if a == active_agent:
            p[a] = "active"
            found = True
            break
        p[a] = "completed"

    # If the active agent produced an end condition (rejected/clarification), mark as error-ish
    if active_agent in ["router", "justification", "software_eval", "hardware_eval", "compliance"]:
        out_key = {
            "router": "router_output", "justification": "justification_output",
            "software_eval": "eval_output", "hardware_eval": "eval_output",
            "compliance": "compliance_output"
        }.get(active_agent)
        out = result_state.get(out_key, {})
        status = out.get("status", "") if out else ""
        end_statuses = ["CLARIFICATION_NEEDED", "NEEDS_MORE_INFO", "REJECTED_OR_CLARIFICATION", "REJECTED_POLICY_VIOLATION"]
        if status in end_statuses:
            p[active_agent] = "error"

    if active_agent == "action":
        for a in path:
            p[a] = "completed"

def add_log(agent, message, log_type="info"):
    st.session_state.debug_logs.append({
        "agent": agent,
        "message": message,
        "type": log_type,
        "time": datetime.now().strftime("%H:%M:%S")
    })


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# SIDEBAR
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with st.sidebar:
    st.markdown("""
        <div style="text-align: center; padding: 16px 0 24px;">
            <div class="logo-text">🤖 AMID</div>
            <div class="logo-sub">AI Multi-Agent IT Decisions</div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # User selector
    st.markdown('<div class="section-title">👤 Active User Profile</div>', unsafe_allow_html=True)
    selected = st.selectbox(
        "Select User",
        list(MOCK_USERS.keys()),
        format_func=lambda x: f"{x.capitalize()} — {MOCK_USERS[x]['role']}",
        key="user_selector",
        label_visibility="collapsed"
    )

    if selected != st.session_state.selected_user:
        st.session_state.selected_user = selected
        user_data = MOCK_USERS[selected]
        st.session_state.system_state = {
            "messages": [],
            "user_metadata": user_data.copy(),
            "active_agent": "None",
            "request_category": None,
            "justification_status": None,
            "router_output": None,
            "justification_output": None,
            "eval_output": None,
            "compliance_output": None
        }
        st.session_state.messages = []
        st.session_state.debug_logs = []
        for a in st.session_state.pipeline_state:
            st.session_state.pipeline_state[a] = "inactive"
        st.rerun()

    user = MOCK_USERS[st.session_state.selected_user]
    st.markdown(f"""
        <div class="glass-card" style="padding: 16px;">
            <div style="font-weight: 600; color: #e2e8f0;">{st.session_state.selected_user.capitalize()}</div>
            <div style="font-size: 0.8rem; color: #64748b; margin-top: 2px;">{user['role']}</div>
            <div style="margin-top: 10px;">
                {''.join(f'<span class="asset-pill asset-pill-hw">🖥 {h}</span>' for h in user.get('current_hardware', []))}
            </div>
            <div style="margin-top: 4px;">
                {''.join(f'<span class="asset-pill asset-pill-sw">💿 {s}</span>' for s in user.get('current_software', []))}
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Agent pipeline stepper
    st.markdown('<div class="section-title">⚡ Agent Pipeline</div>', unsafe_allow_html=True)
    p = st.session_state.pipeline_state
    pipeline_steps = [
        ("router", "🔀", "Router"),
        ("justification", "📋", "Justification"),
    ]
    category = st.session_state.system_state.get("request_category")
    if category == "Software":
        pipeline_steps.append(("software_eval", "💻", "Software Eval"))
    elif category == "Hardware":
        pipeline_steps.append(("hardware_eval", "🖥️", "Hardware Eval"))
    else:
        pipeline_steps.append(("software_eval", "💻/🖥️", "Eval"))

    pipeline_steps += [
        ("compliance", "🛡️", "Compliance"),
        ("action", "🚀", "Action"),
    ]

    for key, icon, name in pipeline_steps:
        status = p.get(key, "inactive")
        color_map = {"inactive": "#334155", "active": "#00d4ff", "completed": "#22c55e", "error": "#ef4444"}
        dot_color = color_map.get(status, "#334155")
        glow = f"box-shadow: 0 0 8px {dot_color};" if status in ["active", "completed"] else ""
        st.markdown(f"""
            <div style="display: flex; align-items: center; gap: 12px; padding: 8px 4px;">
                <div style="width: 10px; height: 10px; border-radius: 50%; background: {dot_color}; {glow} flex-shrink: 0;"></div>
                <div>
                    <div style="font-size: 0.85rem; font-weight: 600; color: {'#e2e8f0' if status != 'inactive' else '#475569'};">{icon} {name}</div>
                    <div style="font-size: 0.7rem; color: #64748b;">{'Processing...' if status == 'active' else 'Done ✓' if status == 'completed' else 'Failed ✗' if status == 'error' else 'Waiting'}</div>
                </div>
            </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.debug_logs = []
        user_data = MOCK_USERS[st.session_state.selected_user]
        st.session_state.system_state = {
            "messages": [],
            "user_metadata": user_data.copy(),
            "active_agent": "None",
            "request_category": None,
            "justification_status": None,
            "router_output": None,
            "justification_output": None,
            "eval_output": None,
            "compliance_output": None
        }
        for a in st.session_state.pipeline_state:
            st.session_state.pipeline_state[a] = "inactive"
        st.rerun()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# MAIN CONTENT — TABS
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
tab_chat, tab_dashboard, tab_pipeline, tab_profile = st.tabs([
    "💬  Chat", "📊  Dashboard", "🔗  Pipeline", "👤  Profile"
])


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 1: CHAT
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab_chat:
    st.markdown('<div class="page-title">💬 AI IT Agent Chat</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="page-subtitle">Logged in as <strong>{st.session_state.selected_user.capitalize()}</strong> ({user["role"]}) — Ask for any IT hardware or software you need</div>', unsafe_allow_html=True)

    chat_col, debug_col = st.columns([3, 1])

    with chat_col:
        # Display chat
        for msg in st.session_state.messages:
            avatar = "👤" if msg["role"] == "user" else "🤖"
            with st.chat_message(msg["role"], avatar=avatar):
                if msg["role"] == "assistant" and msg.get("agent"):
                    st.markdown(get_agent_badge_html(msg["agent"]), unsafe_allow_html=True)
                st.markdown(msg["content"])

        # Chat input
        if prompt := st.chat_input("What do you need? (e.g., 'I want an RTX 3060 for 3D modeling')"):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user", avatar="👤"):
                st.markdown(prompt)

            # Call the graph
            st.session_state.system_state["messages"].append(HumanMessage(content=prompt))

            with st.spinner("🤖 Multi-Agent Graph is thinking..."):
                try:
                    result_state = app.invoke(st.session_state.system_state)
                    st.session_state.system_state = result_state

                    last_message = result_state["messages"][-1]
                    active_agent = result_state.get("active_agent", "System")
                    response_content = last_message.content

                    # Update pipeline
                    update_pipeline_state(active_agent, result_state)

                    # Store message
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response_content,
                        "agent": active_agent
                    })

                    # Add debug log
                    add_log(active_agent, response_content)

                    # Add to request history if action was taken
                    if active_agent == "action":
                        item = result_state.get("eval_output", {}).get("item_to_provision", "Unknown")
                        cat = result_state.get("request_category", "Hardware")
                        st.session_state.request_history.insert(0, {
                            "item": item, "category": cat, "status": "approved",
                            "agent": "Action", "time": "Just now",
                            "user": st.session_state.selected_user
                        })

                    with st.chat_message("assistant", avatar="🤖"):
                        st.markdown(get_agent_badge_html(active_agent), unsafe_allow_html=True)
                        st.markdown(response_content)

                except Exception as e:
                    st.error(f"❌ Error: {e}")
                    add_log("System", f"Error: {e}", "error")

                st.rerun()

    with debug_col:
        st.markdown('<div class="section-title">Debug Logs</div>', unsafe_allow_html=True)
        if st.session_state.debug_logs:
            for log in reversed(st.session_state.debug_logs[-10:]):
                agent_key = log["agent"]
                badge = get_agent_badge_html(agent_key)
                agent_display = AGENT_MAP.get(agent_key, (">", "System", ""))[1]
                truncated_msg = log['message'][:200].replace('<', '&lt;').replace('>', '&gt;')
                st.markdown(f"""
                    <div class="glass-card" style="padding: 12px 16px; margin-bottom: 8px;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                            {badge}
                            <span style="font-size: 0.7rem; color: #475569;">{log['time']}</span>
                        </div>
                        <div style="font-size: 0.8rem; color: #94a3b8; line-height: 1.4;">{truncated_msg}</div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.markdown("<div style='color: #475569; font-size: 0.85rem; text-align: center; padding: 20px;'>No logs yet. Start a conversation!</div>", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown('<div class="section-title">📦 State</div>', unsafe_allow_html=True)
        state_display = {k: v for k, v in st.session_state.system_state.items() if k != 'messages'}
        st.json(state_display)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 2: DASHBOARD
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab_dashboard:
    st.markdown('<div class="page-title">📊 System Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Overview of IT procurement activity and agent performance</div>', unsafe_allow_html=True)

    # ── Pipeline Ribbon ──
    st.markdown('<div class="section-title">🔗 Agent Pipeline</div>', unsafe_allow_html=True)
    pipeline_cols = st.columns([1, 0.3, 1, 0.3, 1, 0.3, 1, 0.3, 1])
    nodes = [
        ("🔀", "Router", "Classify"),
        None,
        ("📋", "Justify", "Validate"),
        None,
        ("💻🖥️", "Evaluate", "Check fit"),
        None,
        ("🛡️", "Comply", "Security"),
        None,
        ("🚀", "Action", "Provision"),
    ]
    for i, col in enumerate(pipeline_cols):
        with col:
            if nodes[i] is None:
                st.markdown('<div class="connector active" style="text-align: center; padding-top: 20px;">→</div>', unsafe_allow_html=True)
            else:
                icon, name, desc = nodes[i]
                st.markdown(f'''
                    <div class="pipeline-node completed">
                        <div class="node-icon">{icon}</div>
                        <div class="node-name">{name}</div>
                        <div class="node-status">{desc}</div>
                    </div>
                ''', unsafe_allow_html=True)

    st.markdown("---")

    # ── Stats Row ──
    total = len(st.session_state.request_history)
    approved = sum(1 for r in st.session_state.request_history if r["status"] == "approved")
    rejected = sum(1 for r in st.session_state.request_history if r["status"] == "rejected")
    rate = int((approved / total * 100)) if total > 0 else 0

    s1, s2, s3, s4 = st.columns(4)
    with s1:
        st.markdown(f'''<div class="stat-card">
            <div class="stat-value">{total}</div>
            <div class="stat-label">Total Requests</div>
        </div>''', unsafe_allow_html=True)
    with s2:
        st.markdown(f'''<div class="stat-card">
            <div class="stat-value">{rate}%</div>
            <div class="stat-label">Approval Rate</div>
        </div>''', unsafe_allow_html=True)
    with s3:
        st.markdown(f'''<div class="stat-card">
            <div class="stat-value">{approved}</div>
            <div class="stat-label">Approved</div>
        </div>''', unsafe_allow_html=True)
    with s4:
        st.markdown(f'''<div class="stat-card">
            <div class="stat-value">{rejected}</div>
            <div class="stat-label">Rejected</div>
        </div>''', unsafe_allow_html=True)

    st.markdown("---")

    # ── Activity Feed & Catalog ──
    feed_col, catalog_col = st.columns([2, 1])

    with feed_col:
        st.markdown('<div class="section-title">📋 Recent Activity</div>', unsafe_allow_html=True)
        for req in st.session_state.request_history[:8]:
            status_class = f"status-{req['status']}"
            status_text = req['status'].upper()
            cat_icon = "💻" if req["category"] == "Software" else "🖥️"
            st.markdown(f'''
                <div class="glass-card" style="padding: 16px 20px; display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <div style="font-weight: 600; color: #e2e8f0; font-size: 0.95rem;">{cat_icon} {req['item']}</div>
                        <div style="font-size: 0.8rem; color: #64748b; margin-top: 2px;">
                            {req['user'].capitalize()} • {req['time']} • Final: {req['agent']}
                        </div>
                    </div>
                    <div class="{status_class}">{status_text}</div>
                </div>
            ''', unsafe_allow_html=True)

    with catalog_col:
        st.markdown('<div class="section-title">📚 Company Catalog</div>', unsafe_allow_html=True)
        # Parse catalog
        sw_items = []
        hw_items = []
        in_sw = False
        in_hw = False
        for line in COMPANY_CATALOG.strip().split('\n'):
            line = line.strip()
            if line == "[SOFTWARE]":
                in_sw = True; in_hw = False; continue
            elif line == "[HARDWARE]":
                in_sw = False; in_hw = True; continue
            if line.startswith("- ") and in_sw:
                sw_items.append(line[2:])
            elif line.startswith("- ") and in_hw:
                hw_items.append(line[2:])

        st.markdown(f'''
            <div class="catalog-section">
                <div class="catalog-title">💻 Software</div>
                {''.join(f'<div class="catalog-item">{item}</div>' for item in sw_items)}
            </div>
            <div class="catalog-section">
                <div class="catalog-title">🖥️ Hardware</div>
                {''.join(f'<div class="catalog-item">{item}</div>' for item in hw_items)}
            </div>
        ''', unsafe_allow_html=True)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 3: PIPELINE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab_pipeline:
    st.markdown('<div class="page-title">🔗 Live Agent Pipeline</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">Real-time visualization of the multi-agent decision graph</div>', unsafe_allow_html=True)

    p = st.session_state.pipeline_state

    # ── Graph Visualization ──
    st.markdown('<div class="section-title">📊 Decision Graph</div>', unsafe_allow_html=True)

    # Row 1: Router
    r1c1, r1c2, r1c3 = st.columns([1, 1, 1])
    with r1c2:
        st.markdown(get_pipeline_node_html("router", "🔀", "Router Agent", p["router"]), unsafe_allow_html=True)

    # Connector
    c1c1, c1c2, c1c3 = st.columns([1, 1, 1])
    with c1c2:
        conn_status = "completed" if p["router"] == "completed" else "active" if p["router"] == "active" else ""
        st.markdown(f'<div class="connector {conn_status}" style="text-align: center;">▼</div>', unsafe_allow_html=True)

    # Row 2: Justification
    r2c1, r2c2, r2c3 = st.columns([1, 1, 1])
    with r2c2:
        st.markdown(get_pipeline_node_html("just", "📋", "Justification Agent", p["justification"]), unsafe_allow_html=True)

    # Branch connector
    b1, b2, b3 = st.columns([1, 1, 1])
    with b2:
        conn_status2 = "completed" if p["justification"] == "completed" else ""
        st.markdown(f'<div class="connector {conn_status2}" style="text-align: center;">▼ Branch ▼</div>', unsafe_allow_html=True)

    # Row 3: Software / Hardware eval (side by side)
    r3c1, r3c2 = st.columns(2)
    with r3c1:
        st.markdown(get_pipeline_node_html("sw", "💻", "Software Eval Agent", p["software_eval"]), unsafe_allow_html=True)
    with r3c2:
        st.markdown(get_pipeline_node_html("hw", "🖥️", "Hardware Eval Agent", p["hardware_eval"]), unsafe_allow_html=True)

    # Merge connector
    m1, m2, m3 = st.columns([1, 1, 1])
    with m2:
        eval_done = p["software_eval"] in ["completed", "active"] or p["hardware_eval"] in ["completed", "active"]
        conn_status3 = "completed" if eval_done else ""
        st.markdown(f'<div class="connector {conn_status3}" style="text-align: center;">▼ Merge ▼</div>', unsafe_allow_html=True)

    # Row 4: Compliance
    r4c1, r4c2, r4c3 = st.columns([1, 1, 1])
    with r4c2:
        st.markdown(get_pipeline_node_html("comp", "🛡️", "Compliance Agent", p["compliance"]), unsafe_allow_html=True)

    # Connector
    c4c1, c4c2, c4c3 = st.columns([1, 1, 1])
    with c4c2:
        conn_status4 = "completed" if p["compliance"] == "completed" else ""
        st.markdown(f'<div class="connector {conn_status4}" style="text-align: center;">▼</div>', unsafe_allow_html=True)

    # Row 5: Action
    r5c1, r5c2, r5c3 = st.columns([1, 1, 1])
    with r5c2:
        st.markdown(get_pipeline_node_html("action", "🚀", "Action Agent", p["action"]), unsafe_allow_html=True)

    st.markdown("---")

    # ── State Inspector ──
    st.markdown('<div class="section-title">🔍 State Inspector</div>', unsafe_allow_html=True)
    state_col1, state_col2 = st.columns(2)

    with state_col1:
        st.markdown("**Router Output**")
        st.json(st.session_state.system_state.get("router_output") or {"status": "Not run yet"})
        st.markdown("**Justification Output**")
        st.json(st.session_state.system_state.get("justification_output") or {"status": "Not run yet"})

    with state_col2:
        st.markdown("**Evaluation Output**")
        st.json(st.session_state.system_state.get("eval_output") or {"status": "Not run yet"})
        st.markdown("**Compliance Output**")
        st.json(st.session_state.system_state.get("compliance_output") or {"status": "Not run yet"})


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
# TAB 4: PROFILE
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
with tab_profile:
    st.markdown('<div class="page-title">👤 User Profile</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">View your IT asset inventory and request history</div>', unsafe_allow_html=True)

    prof_col, hist_col = st.columns([1, 2])

    with prof_col:
        u = MOCK_USERS[st.session_state.selected_user]
        avatar_letter = st.session_state.selected_user[0].upper()
        st.markdown(f'''
            <div class="profile-card">
                <div class="profile-avatar">{avatar_letter}</div>
                <div class="profile-name">{st.session_state.selected_user.capitalize()}</div>
                <div class="profile-role">{u['role']}</div>
            </div>
        ''', unsafe_allow_html=True)

        st.markdown("")

        # Hardware assets
        st.markdown('<div class="section-title">🖥️ Hardware Assets</div>', unsafe_allow_html=True)
        current_hw = st.session_state.system_state.get("user_metadata", {}).get("current_hardware", u.get("current_hardware", []))
        for hw in current_hw:
            st.markdown(f'<span class="asset-pill asset-pill-hw">🖥 {hw}</span>', unsafe_allow_html=True)

        st.markdown("")

        # Software assets
        st.markdown('<div class="section-title">💻 Software Assets</div>', unsafe_allow_html=True)
        current_sw = st.session_state.system_state.get("user_metadata", {}).get("current_software", u.get("current_software", []))
        for sw in current_sw:
            st.markdown(f'<span class="asset-pill asset-pill-sw">💿 {sw}</span>', unsafe_allow_html=True)

    with hist_col:
        st.markdown('<div class="section-title">📜 Request History</div>', unsafe_allow_html=True)

        user_requests = [r for r in st.session_state.request_history if r["user"] == st.session_state.selected_user]

        if user_requests:
            for req in user_requests:
                tl_class = req["status"]
                status_badge = f'<span class="status-{req["status"]}">{req["status"].upper()}</span>'
                cat_icon = "💻" if req["category"] == "Software" else "🖥️"
                st.markdown(f'''
                    <div class="timeline-item {tl_class}">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <div class="timeline-title">{cat_icon} {req['item']}</div>
                            {status_badge}
                        </div>
                        <div class="timeline-meta">
                            {req['time']} • Category: {req['category']} • Final Agent: {req['agent']}
                        </div>
                    </div>
                ''', unsafe_allow_html=True)
        else:
            st.markdown("""
                <div style="text-align: center; padding: 40px; color: #475569;">
                    <div style="font-size: 2rem; margin-bottom: 8px;">📭</div>
                    <div>No requests yet. Head to the Chat tab to make your first request!</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        # Compliance Policy Preview
        st.markdown('<div class="section-title">📜 Active Compliance Policies</div>', unsafe_allow_html=True)
        try:
            with open("compliance_policy.md", "r", encoding="utf-8") as f:
                policy_text = f.read()

            policies = [
                ("AGPL licensed software is strictly forbidden", "pass"),
                ("Dropbox and untrusted clouds are forbidden", "pass"),
                ("Huawei / ZTE hardware is strictly forbidden", "pass"),
                ("OneDrive and Box are the approved cloud storage", "pass"),
            ]
            for text, status in policies:
                css = "compliance-pass" if status == "pass" else "compliance-fail"
                icon = "✅" if status == "pass" else "❌"
                st.markdown(f'''
                    <div class="compliance-check {css}">
                        <span>{icon}</span>
                        <span>{text}</span>
                    </div>
                ''', unsafe_allow_html=True)
        except Exception:
            st.warning("Could not load compliance policy file.")
