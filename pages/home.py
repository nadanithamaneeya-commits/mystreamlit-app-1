"""
Home page — MyEduAgentOS Command Center
"""
import streamlit as st
import streamlit.components.v1 as components
from datetime import date, timedelta

from components.cards import (
    page_header, metric_card, activity_feed,
    system_status_bar, section_header
)
from components.charts import (
    attendance_pie_chart, attendance_trend_chart
)
from modules.database import (
    get_today_summary, get_weekly_data,
    get_recent_activities, get_weekly_avg,
    get_attendance_df
)
from modules.ai_engine import generate_ai_insights


def show():
    page_header(
        "COMMAND CENTER",
        "Real-time attendance intelligence & analytics overview",
        "🏛️"
    )

    # ── LIVE HUD BAR ──────────────────────────────────────────
    components.html("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&family=Orbitron:wght@600&display=swap');
    body { margin:0; background:transparent; }
    .hud {
        display:flex; align-items:center; justify-content:space-between;
        background:rgba(5,15,35,0.95); border:1px solid rgba(0,212,255,0.2);
        border-radius:14px; padding:10px 24px;
        font-family:'JetBrains Mono',monospace; font-size:12px;
        color:rgba(180,210,240,0.8);
    }
    .hud-left { display:flex; gap:24px; align-items:center; }
    .hud-right { display:flex; gap:12px; align-items:center; }
    .hud-brand { font-family:'Orbitron',monospace; font-size:11px;
                 color:#00d4ff; letter-spacing:3px; font-weight:600; }
    .hud-time { color:#00d4ff; font-weight:600; font-size:13px; }
    .hud-pill {
        padding:3px 12px; border-radius:20px; font-size:10px;
        font-weight:700; letter-spacing:1.5px; text-transform:uppercase;
    }
    .pill-green { background:rgba(0,255,136,0.12); color:#00ff88;
                  border:1px solid rgba(0,255,136,0.3); }
    .pill-cyan  { background:rgba(0,212,255,0.12); color:#00d4ff;
                  border:1px solid rgba(0,212,255,0.3); }
    .pill-blue  { background:rgba(0,102,255,0.12); color:#4488ff;
                  border:1px solid rgba(0,102,255,0.3); }
    .dot { width:7px; height:7px; border-radius:50%;
           display:inline-block; margin-right:5px;
           animation:pulse 1.5s ease-in-out infinite; }
    .dot-g { background:#00ff88; box-shadow:0 0 6px #00ff88; }
    @keyframes pulse { 0%,100%{opacity:1;} 50%{opacity:0.5;} }
    </style>
    <div class="hud">
      <div class="hud-left">
        <span class="hud-brand">MyEduAgentOS</span>
        <span id="hud-date" style="color:rgba(180,210,240,0.7);">—</span>
        <span class="hud-time" id="hud-time">--:--:--</span>
      </div>
      <div class="hud-right">
        <span class="hud-pill pill-green">
          <span class="dot dot-g"></span>SYSTEM ONLINE
        </span>
        <span class="hud-pill pill-cyan">AI ACTIVE</span>
        <span class="hud-pill pill-blue">DB CONNECTED</span>
      </div>
    </div>
    <script>
    function updateClock(){
      var now = new Date();
      var days=['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
      var months=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
      var d = document.getElementById('hud-date');
      var t = document.getElementById('hud-time');
      if(d) d.textContent = days[now.getDay()]+', '+months[now.getMonth()]+' '+now.getDate()+' '+now.getFullYear();
      if(t) t.textContent = now.toLocaleTimeString('en-US',{hour12:false});
    }
    updateClock();
    setInterval(updateClock, 1000);
    </script>
    """, height=56)

    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    # ── METRIC CARDS ROW 1 ────────────────────────────────────
    summary = get_today_summary()

    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card(
            "Total Students", str(summary["total"]),
            "👥", "cyan",
            delta=None
        )
    with c2:
        metric_card(
            "Present Today", str(summary["present"]),
            "✅", "green",
            delta=f"{summary['pct']}% rate",
            delta_dir="neutral" if summary["marked"] == 0 else ("up" if summary["pct"] >= 75 else "down")
        )
    with c3:
        metric_card(
            "Absent Today", str(summary["absent"]),
            "❌", "red",
            delta=f"{summary['absent']} students",
            delta_dir="down" if summary["absent"] > 0 else "up"
        )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── METRIC CARDS ROW 2 ────────────────────────────────────
    weekly_avg = get_weekly_avg()

    from modules.risk_analysis import get_all_student_risks, summarize_risks
    risk_data = get_all_student_risks()
    risk_summary = summarize_risks(risk_data)

    c4, c5, c6 = st.columns(3)
    with c4:
        metric_card(
            "Attendance %", f"{summary['pct']}%",
            "📊", "orange",
            delta="Today's rate",
            delta_dir="neutral" if summary["marked"] == 0 else ("up" if summary["pct"] >= 75 else "down")
        )
    with c5:
        metric_card(
            "At Risk", str(risk_summary["high"]),
            "⚠️", "purple",
            delta="High risk students",
            delta_dir="down" if risk_summary["high"] > 0 else "up"
        )
    with c6:
        metric_card(
            "Weekly Avg", f"{weekly_avg}%",
            "📈", "blue",
            delta="Last 7 days",
            delta_dir="up" if weekly_avg >= 75 else "down"
        )

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # ── CENTRAL COMMAND ───────────────────────────────────────
    col_left, col_right = st.columns([6, 4], gap="medium")

    with col_left:
        section_header("LIVE ATTENDANCE FEED", "Today's attendance records", "📋")
        today = date.today()
        att_df = get_attendance_df(today, today)
        if att_df.empty:
            st.markdown("""
            <div style="text-align:center;padding:32px;
                        background:rgba(0,0,0,0.2);
                        border:1px dashed rgba(0,212,255,0.15);
                        border-radius:12px;color:rgba(180,210,240,0.5);">
                <div style="font-size:2rem;margin-bottom:8px;">📭</div>
                <div>No attendance recorded today</div>
                <div style="font-size:0.78rem;margin-top:6px;">
                    Use Mark Attendance or Voice Attendance to get started
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # Add colored status column
            def badge_status(s):
                colors = {"Present": "#00ff88", "Absent": "#ff3366", "Late": "#ffaa00"}
                return colors.get(s, "#00d4ff")

            display_df = att_df[["Name", "Roll Number", "Section", "Status"]].copy()
            st.dataframe(
                display_df,
                use_container_width=True,
                hide_index=True,
                height=280,
            )

    with col_right:
        # Donut pie chart
        pie = attendance_pie_chart(
            summary["present"],
            summary["absent"],
            summary["late"]
        )
        st.plotly_chart(pie, use_container_width=True, config={"displayModeBar": False})

        # AI Insights
        section_header("AI INSIGHTS", "Powered by Gemini", "🤖")
        with st.spinner("Generating insights..."):
            week_start = today - timedelta(days=7)
            recent_df = get_attendance_df(week_start, today)
            insights = generate_ai_insights(recent_df)

        st.markdown(f"""
        <div style="background:rgba(0,212,255,0.04);
                    border:1px solid rgba(0,212,255,0.15);
                    border-radius:10px;padding:14px 16px;
                    font-size:0.85rem;color:rgba(180,210,240,0.85);
                    line-height:1.7;">
            {insights.replace(chr(10), '<br>')}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # ── BOTTOM ROW ────────────────────────────────────────────
    b1, b2, b3 = st.columns([4, 3, 3], gap="medium")

    with b1:
        section_header("WEEKLY TREND", "Last 7 working days", "📉")
        weekly_df = get_weekly_data()
        trend_fig = attendance_trend_chart(weekly_df)
        st.plotly_chart(trend_fig, use_container_width=True, config={"displayModeBar": False})

    with b2:
        section_header("RECENT ACTIVITY", "Latest events", "🕐")
        activities = get_recent_activities(limit=5)
        activity_feed(activities)

    with b3:
        section_header("SYSTEM HEALTH", "Infrastructure status", "💻")
        system_status_bar()

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

        # Late count pill
        st.markdown(f"""
        <div style="background:rgba(0,0,0,0.3);border:1px solid rgba(0,212,255,0.1);
                    border-radius:10px;padding:12px 16px;margin-top:8px;">
            <div style="font-size:0.7rem;color:rgba(0,212,255,0.6);
                        letter-spacing:0.12em;text-transform:uppercase;margin-bottom:8px;">
                Today's Summary
            </div>
            <div style="display:flex;justify-content:space-between;font-size:0.85rem;">
                <span style="color:rgba(180,210,240,0.6);">Late Arrivals</span>
                <span style="color:#ffaa00;font-weight:700;
                             font-family:'JetBrains Mono',monospace;">
                    {summary['late']}
                </span>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:0.85rem;margin-top:6px;">
                <span style="color:rgba(180,210,240,0.6);">Marked Today</span>
                <span style="color:#00d4ff;font-weight:700;
                             font-family:'JetBrains Mono',monospace;">
                    {summary['marked']}/{summary['total']}
                </span>
            </div>
        </div>
        """, unsafe_allow_html=True)
