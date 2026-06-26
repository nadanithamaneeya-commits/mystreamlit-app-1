"""
MyEduAgentOS — Attendance Agent
Main Streamlit application entry point
"""
import os
import sys

# Ensure project root is on Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables FIRST (before any other imports)
from dotenv import load_dotenv
load_dotenv()

import streamlit as st

# ─────────────────────────────────────────────
# PAGE CONFIG (must be first Streamlit call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="MyEduAgentOS — Attendance Agent",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# INJECT MASTER CSS
# ─────────────────────────────────────────────
from theme.styles import get_css
st.markdown(f"<style>{get_css()}</style>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# INITIALIZE DATABASE
# ─────────────────────────────────────────────
from database.schema import init_db
try:
    init_db()
except Exception as e:
    st.error(f"Database initialization error: {e}")

# ─────────────────────────────────────────────
# IMPORT PAGE MODULES
# ─────────────────────────────────────────────
from pages import (
    home,
    upload,
    students,
    voice_attendance,
    attendance_dashboard,
    risk_detection,
    warning_letters,
    email_notification,
    whatsapp,
    analytics,
    settings,
)

# ─────────────────────────────────────────────
# NAVIGATION ITEMS
# ─────────────────────────────────────────────
NAV_ITEMS = {
    "🏠  Command Center":       home,
    "👥  Students":             students,
    "📋  Attendance Dashboard": attendance_dashboard,
    "🎙️  Voice Attendance":     voice_attendance,
    "📤  Upload Data":          upload,
    "⚠️  Risk Detection":       risk_detection,
    "📄  Warning Letters":      warning_letters,
    "📧  Email Alerts":         email_notification,
    "💬  WhatsApp":             whatsapp,
    "📈  Analytics":            analytics,
    "⚙️  Settings":             settings,
}

# ─────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────
with st.sidebar:
    # Brand logo + title
    st.markdown("""
    <div class="sidebar-logo">
        <div class="logo-icon">🎓</div>
        <div class="logo-text">
            <h1>MyEduAgentOS</h1>
            <p>Attendance Agent v2.0</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Academic info banner
    from modules.database import get_today_summary
    try:
        summary = get_today_summary()
        today_pct = summary.get("pct", 0)
        pct_color = "#00ff88" if today_pct >= 75 else ("#ffaa00" if today_pct >= 60 else "#ff3366")
        st.markdown(f"""
        <div style="background:rgba(0,0,0,0.25);border:1px solid rgba(0,212,255,0.1);
                    border-radius:10px;padding:10px 14px;margin-bottom:12px;
                    text-align:center;">
            <div style="font-size:0.65rem;color:rgba(0,212,255,0.6);
                        text-transform:uppercase;letter-spacing:0.12em;">Today's Rate</div>
            <div style="font-family:'Orbitron',monospace;font-size:1.4rem;
                        font-weight:800;color:{pct_color};
                        text-shadow:0 0 12px {pct_color}44;">
                {today_pct}%
            </div>
            <div style="font-size:0.68rem;color:rgba(180,210,240,0.4);">
                {summary.get('present',0)}P · {summary.get('absent',0)}A · {summary.get('late',0)}L
            </div>
        </div>
        """, unsafe_allow_html=True)
    except Exception:
        pass

    # Navigation label
    st.markdown("""
    <div class="nav-section-title">Navigation</div>
    """, unsafe_allow_html=True)

    # Navigation radio
    selected_page = st.radio(
        "Navigate",
        list(NAV_ITEMS.keys()),
        key="main_nav",
        label_visibility="collapsed",
    )

    # ── SIDEBAR BOTTOM STATUS ────────────────────────────
    st.markdown("<div style='height: 20px'></div>", unsafe_allow_html=True)

    api_key = os.getenv("GEMINI_API_KEY", "")
    from modules.email_service import is_email_configured

    api_status = "online" if api_key else "warning"
    email_status = "online" if is_email_configured() else "offline"

    st.markdown(f"""
    <div style="background:rgba(0,0,0,0.2);border:1px solid rgba(0,212,255,0.08);
                border-radius:10px;padding:12px 14px;margin-top:auto;">
        <div style="font-size:0.62rem;color:rgba(0,212,255,0.5);
                    text-transform:uppercase;letter-spacing:0.12em;margin-bottom:8px;">
            System Status
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;
                    margin-bottom:5px;font-size:0.72rem;">
            <span style="color:rgba(180,210,240,0.5);">Database</span>
            <span style="display:flex;align-items:center;gap:5px;
                         color:rgba(180,210,240,0.7);font-family:monospace;">
                <span class="status-dot online"></span>Active
            </span>
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;
                    margin-bottom:5px;font-size:0.72rem;">
            <span style="color:rgba(180,210,240,0.5);">Gemini AI</span>
            <span style="display:flex;align-items:center;gap:5px;
                         color:rgba(180,210,240,0.7);font-family:monospace;">
                <span class="status-dot {api_status}"></span>
                {"Active" if api_key else "No Key"}
            </span>
        </div>
        <div style="display:flex;align-items:center;justify-content:space-between;
                    font-size:0.72rem;">
            <span style="color:rgba(180,210,240,0.5);">Email</span>
            <span style="display:flex;align-items:center;gap:5px;
                         color:rgba(180,210,240,0.7);font-family:monospace;">
                <span class="status-dot {email_status}"></span>
                {"Ready" if is_email_configured() else "Off"}
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div style="text-align:center;padding:14px 0 4px;
                font-size:0.62rem;color:rgba(130,170,210,0.3);
                letter-spacing:0.05em;">
        MyEduAgentOS v2.0 · Powered by Gemini AI
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────
# ROUTE TO SELECTED PAGE
# ─────────────────────────────────────────────
page_module = NAV_ITEMS.get(selected_page)
if page_module:
    try:
        page_module.show()
    except Exception as e:
        st.error(f"Error loading page: {e}")
        st.exception(e)
else:
    home.show()

# The rest of this file is superseded legacy code kept for reference only.
# It is unreachable because the routing above handles all navigation.
