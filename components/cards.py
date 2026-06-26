"""
Reusable HTML card widgets for MyEduAgentOS
"""
from __future__ import annotations

from typing import List, Optional
import streamlit as st


# ─────────────────────────────────────────────
# PAGE HEADER
# ─────────────────────────────────────────────

def page_header(title: str, subtitle: str, icon: str) -> None:
    """Render the standard page header bar."""
    st.markdown(f"""
    <div class="page-header">
        <div class="ph-icon">{icon}</div>
        <div class="ph-content">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# METRIC CARD
# ─────────────────────────────────────────────

def metric_card(
    title: str,
    value: str,
    icon: str,
    color_class: str,
    delta: Optional[str] = None,
    delta_dir: str = "up",
) -> None:
    """Render a metric card via st.markdown."""
    delta_html = ""
    if delta is not None:
        if delta_dir == "up":
            arrow = "▲"
        elif delta_dir == "down":
            arrow = "▼"
        else:
            arrow = "–"
        delta_html = f"""
        <div class="metric-delta {delta_dir}">
            {arrow} {delta}
        </div>"""

    st.markdown(f"""
    <div class="metric-card {color_class}">
        <span class="metric-icon">{icon}</span>
        <div class="metric-title">{title}</div>
        <div class="metric-value">{value}</div>
        {delta_html}
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# GLASS PANEL
# ─────────────────────────────────────────────

def glass_panel_header(title: str = "", icon: str = "") -> None:
    """Render the header of a glass panel."""
    icon_html = f'<span style="font-size:1.1rem;margin-right:8px;">{icon}</span>' if icon else ""
    title_html = f'<span>{title}</span>' if title else ""
    if title or icon:
        st.markdown(f"""
        <div class="glass-panel-title">
            {icon_html}{title_html}
        </div>
        """, unsafe_allow_html=True)


def glass_panel_wrap(content_html: str, title: str = "", icon: str = "") -> None:
    """Render a complete glass panel with title and HTML content."""
    icon_html = f'<span style="font-size:1.1rem;margin-right:8px;">{icon}</span>' if icon else ""
    title_html = f'<div class="glass-panel-title">{icon_html}<span>{title}</span></div>' if title else ""
    st.markdown(f"""
    <div class="glass-panel">
        {title_html}
        {content_html}
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# SECTION HEADER
# ─────────────────────────────────────────────

def section_header(title: str, subtitle: str = "", icon: str = "⬡") -> None:
    """Render a styled section header with icon."""
    subtitle_html = f'<p>{subtitle}</p>' if subtitle else ""
    st.markdown(f"""
    <div class="section-header">
        <div class="sh-icon">{icon}</div>
        <div class="sh-text">
            <h2>{title}</h2>
            {subtitle_html}
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# STUDENT CARD
# ─────────────────────────────────────────────

def student_card(
    name: str,
    roll: str,
    section: str,
    status: Optional[str] = None,
    att_pct: Optional[float] = None,
) -> None:
    """Render a student info card."""
    pct_color = "#00ff88"
    if att_pct is not None:
        if att_pct < 75:
            pct_color = "#ff3366"
        elif att_pct < 85:
            pct_color = "#ffaa00"

    pct_html = ""
    if att_pct is not None:
        pct_html = f'<div class="sc-pct" style="color:{pct_color};">{att_pct:.1f}%</div>'

    status_html = ""
    if status:
        badge_class = {
            "Present": "badge-present",
            "Absent": "badge-absent",
            "Late": "badge-late",
        }.get(status, "badge-info")
        status_html = f'<span class="badge {badge_class}">{status}</span>'

    initials = "".join(part[0].upper() for part in name.split()[:2])

    st.markdown(f"""
    <div class="student-card">
        <div class="sc-avatar">{initials}</div>
        <div class="sc-name">{name}</div>
        <div class="sc-roll">{roll}</div>
        <div class="sc-section">Section {section}</div>
        {pct_html}
        {status_html}
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# ACTIVITY FEED
# ─────────────────────────────────────────────

def activity_feed(activities: List[dict]) -> None:
    """Render a list of activity items."""
    if not activities:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📭</div>
            <p>No recent activities</p>
        </div>
        """, unsafe_allow_html=True)
        return

    items_html = ""
    for act in activities:
        icon = act.get("icon", "📌")
        text = act.get("text", "")
        time = act.get("time", "")
        items_html += f"""
        <div class="activity-item">
            <div class="act-icon">{icon}</div>
            <div class="act-content">
                <p class="act-text">{text}</p>
                <div class="act-time">{time}</div>
            </div>
        </div>"""

    st.markdown(f"""
    <div class="activity-feed">
        {items_html}
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# STATUS BADGE
# ─────────────────────────────────────────────

def status_badge(status: str) -> str:
    """Return an HTML span for Present/Absent/Late."""
    badge_map = {
        "Present": ("✓", "badge-present"),
        "Absent":  ("✗", "badge-absent"),
        "Late":    ("◑", "badge-late"),
    }
    icon, cls = badge_map.get(status, ("?", "badge-info"))
    return f'<span class="badge {cls}">{icon} {status}</span>'


# ─────────────────────────────────────────────
# RISK BADGE
# ─────────────────────────────────────────────

def risk_badge(level: str) -> str:
    """Return an HTML span for High/Medium/Low risk."""
    badge_map = {
        "High":   ("🔴", "badge-risk-high"),
        "Medium": ("🟡", "badge-risk-med"),
        "Low":    ("🟢", "badge-risk-low"),
    }
    icon, cls = badge_map.get(level, ("⚪", "badge-info"))
    return f'<span class="badge {cls}">{icon} {level} Risk</span>'


# ─────────────────────────────────────────────
# SYSTEM STATUS BAR
# ─────────────────────────────────────────────

def system_status_bar() -> None:
    """Render system health status indicators."""
    from modules.email_service import is_email_configured
    import os

    db_status = "online"
    db_label = "Connected"

    api_key = os.getenv("GEMINI_API_KEY", "")
    api_status = "online" if api_key else "warning"
    api_label = "Active" if api_key else "No Key"

    email_status = "online" if is_email_configured() else "offline"
    email_label = "Configured" if is_email_configured() else "Not Set"

    st.markdown(f"""
    <div style="background:rgba(0,0,0,0.3);border:1px solid rgba(0,212,255,0.1);
                border-radius:12px;padding:16px;">
        <div style="font-family:'Orbitron',monospace;font-size:0.72rem;
                    color:rgba(0,212,255,0.7);letter-spacing:0.12em;
                    text-transform:uppercase;margin-bottom:12px;">
            System Health
        </div>

        <div class="sys-stat">
            <span>Database</span>
            <span>
                <span class="status-dot {db_status}"></span>
                {db_label}
            </span>
        </div>
        <div class="sys-stat">
            <span>Gemini AI</span>
            <span>
                <span class="status-dot {api_status}"></span>
                {api_label}
            </span>
        </div>
        <div class="sys-stat">
            <span>Email SMTP</span>
            <span>
                <span class="status-dot {email_status}"></span>
                {email_label}
            </span>
        </div>
        <div class="sys-stat">
            <span>Server</span>
            <span>
                <span class="status-dot online"></span>
                Online
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# WAVEFORM ANIMATION
# ─────────────────────────────────────────────

def waveform_animation() -> None:
    """Render CSS waveform animation bars."""
    bars = "".join(f'<div class="wave-bar"></div>' for _ in range(11))
    st.markdown(f"""
    <div class="waveform">
        {bars}
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# MIC RING ANIMATION
# ─────────────────────────────────────────────

def mic_ring_animation(status: str = "ready") -> None:
    """Render the microphone with ring animations."""
    mic_emoji = "🎙️" if status == "listening" else ("⚙️" if status == "processing" else "🎤")
    ring_html = ""
    if status == "listening":
        ring_html = """
        <div class="voice-mic-ring"></div>
        <div class="voice-mic-ring"></div>
        <div class="voice-mic-ring"></div>"""

    st.markdown(f"""
    <div class="voice-mic-container">
        {ring_html}
        <div class="voice-mic-core">{mic_emoji}</div>
    </div>
    <div class="voice-status {status}">
        {"● LISTENING..." if status == "listening" else
         "⚙ PROCESSING..." if status == "processing" else
         "◉ DETECTED" if status == "detected" else
         "○ READY"}
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# NEON DIVIDER
# ─────────────────────────────────────────────

def neon_divider() -> None:
    st.markdown('<hr class="neon-divider">', unsafe_allow_html=True)


# ─────────────────────────────────────────────
# INFO BANNER
# ─────────────────────────────────────────────

def info_banner(message: str, color: str = "cyan") -> None:
    """Render a styled info/warning/success banner."""
    color_map = {
        "cyan":   ("rgba(0,212,255,0.08)",   "rgba(0,212,255,0.25)",   "#00d4ff", "ℹ"),
        "green":  ("rgba(0,255,136,0.08)",   "rgba(0,255,136,0.25)",   "#00ff88", "✓"),
        "orange": ("rgba(255,170,0,0.08)",   "rgba(255,170,0,0.25)",   "#ffaa00", "⚠"),
        "red":    ("rgba(255,51,102,0.08)",  "rgba(255,51,102,0.25)",  "#ff3366", "✗"),
    }
    bg, border, text_color, icon = color_map.get(color, color_map["cyan"])
    st.markdown(f"""
    <div style="background:{bg};border:1px solid {border};
                border-radius:10px;padding:12px 16px;
                color:{text_color};font-size:0.88rem;
                display:flex;align-items:flex-start;gap:10px;margin:8px 0;">
        <span style="font-size:1rem;flex-shrink:0;">{icon}</span>
        <span>{message}</span>
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────
# STAT PILLS ROW
# ─────────────────────────────────────────────

def stat_pills(stats: List[dict]) -> None:
    """
    Render a row of stat pills.
    Each stat: {label, value, color (optional)}
    """
    pills_html = ""
    for s in stats:
        color = s.get("color", "#00d4ff")
        pills_html += f"""
        <div class="stat-pill">
            <span class="pill-val" style="color:{color};">{s['value']}</span>
            <span class="pill-label">{s['label']}</span>
        </div>"""

    st.markdown(f"""
    <div class="stat-pills">
        {pills_html}
    </div>
    """, unsafe_allow_html=True)
