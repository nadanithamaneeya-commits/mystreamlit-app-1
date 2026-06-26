"""
Analytics page — MyEduAgentOS
"""
import io
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from components.cards import page_header, section_header, neon_divider, stat_pills
from components.charts import (
    monthly_heatmap, section_comparison_chart,
    day_of_week_chart, student_attendance_bar,
    attendance_trend_chart
)
from modules.database import (
    get_monthly_data, get_section_comparison,
    get_student_attendance_pct, get_attendance_df,
    get_sections, get_weekly_data
)
from modules.ai_engine import generate_ai_insights


def show():
    page_header(
        "ANALYTICS",
        "Deep-dive attendance insights and trends",
        "📈"
    )

    # ── DATE RANGE ────────────────────────────────────────────
    section_header("ANALYSIS PERIOD", "Select the date range to analyze", "🗓️")
    c1, c2, c3 = st.columns(3)
    with c1:
        today = date.today()
        start_date = st.date_input("From", value=today - timedelta(days=30), key="ana_start")
    with c2:
        end_date = st.date_input("To", value=today, key="ana_end")
    with c3:
        sections = get_sections()
        ana_section = st.selectbox("Section", ["All"] + sections, key="ana_section")

    neon_divider()

    # ── SUMMARY STATS ─────────────────────────────────────────
    att_df = get_attendance_df(start_date, end_date, ana_section)
    if not att_df.empty:
        total = len(att_df)
        present = (att_df["Status"] == "Present").sum()
        absent = (att_df["Status"] == "Absent").sum()
        late = (att_df["Status"] == "Late").sum()
        pct = round((present + late) / total * 100, 1) if total > 0 else 0

        stat_pills([
            {"label": "Total Records", "value": str(total),    "color": "#00d4ff"},
            {"label": "Present",       "value": str(present),  "color": "#00ff88"},
            {"label": "Absent",        "value": str(absent),   "color": "#ff3366"},
            {"label": "Late",          "value": str(late),     "color": "#ffaa00"},
            {"label": "Overall Rate",  "value": f"{pct}%",     "color": "#7b2ff7"},
        ])
    else:
        stat_pills([{"label": "Records", "value": "0", "color": "#00d4ff"}])

    neon_divider()

    # ── CHART ROW 1 ───────────────────────────────────────────
    section_header("MONTHLY ATTENDANCE TREND", "Daily attendance rate over time", "📅")
    monthly_df = get_monthly_data(months=3)
    monthly_fig = monthly_heatmap(monthly_df)
    st.plotly_chart(monthly_fig, use_container_width=True, config={"displayModeBar": False})

    neon_divider()

    # ── CHART ROW 2 ───────────────────────────────────────────
    col_left, col_right = st.columns(2, gap="medium")

    with col_left:
        section_header("SECTION COMPARISON", "By section", "🏫")
        sec_df = get_section_comparison()
        sec_fig = section_comparison_chart(sec_df)
        st.plotly_chart(sec_fig, use_container_width=True, config={"displayModeBar": False})

    with col_right:
        section_header("DAY-OF-WEEK ANALYSIS", "Which days have most absences", "📅")
        weekly_df = get_weekly_data()

        if not att_df.empty:
            # Build a proper daily dataframe for day-of-week
            att_df2 = att_df.copy()
            att_df2["Date"] = pd.to_datetime(att_df2["Date"])
            daily_grouped = (
                att_df2.groupby(["Date", "Status"])
                .size()
                .reset_index(name="count")
                .pivot(index="Date", columns="Status", values="count")
                .fillna(0)
                .reset_index()
                .rename(columns={
                    "Date": "date",
                    "Present": "present",
                    "Absent": "absent",
                    "Late": "late"
                })
            )
            for col in ["present", "absent", "late"]:
                if col not in daily_grouped.columns:
                    daily_grouped[col] = 0
            dow_fig = day_of_week_chart(daily_grouped)
        else:
            dow_fig = day_of_week_chart(pd.DataFrame())

        st.plotly_chart(dow_fig, use_container_width=True, config={"displayModeBar": False})

    neon_divider()

    # ── STUDENT ATTENDANCE DISTRIBUTION ─────────────────────
    section_header("STUDENT ATTENDANCE DISTRIBUTION", "All students ranked by attendance %", "👤")
    pct_df = get_student_attendance_pct()
    if not pct_df.empty:
        if ana_section != "All":
            pct_df = pct_df[pct_df["section"] == ana_section]
        student_fig = student_attendance_bar(pct_df)
        st.plotly_chart(student_fig, use_container_width=True, config={"displayModeBar": False})

    neon_divider()

    # ── AI INSIGHTS ───────────────────────────────────────────
    section_header("AI-POWERED INSIGHTS", "Gemini analysis of attendance patterns", "🤖")

    if st.button("🤖 Generate AI Insights", key="ana_ai_btn"):
        with st.spinner("Analyzing data with Gemini AI..."):
            insights = generate_ai_insights(att_df)

        st.markdown(f"""
        <div style="background:rgba(0,212,255,0.04);
                    border:1px solid rgba(0,212,255,0.15);
                    border-radius:12px;padding:20px 24px;
                    font-size:0.9rem;color:rgba(180,210,240,0.9);
                    line-height:1.8;">
            {insights.replace(chr(10), '<br>')}
        </div>
        """, unsafe_allow_html=True)

    neon_divider()

    # ── EXPORT OPTIONS ────────────────────────────────────────
    section_header("EXPORT", "Download your analytics data", "📥")

    col_ex1, col_ex2, col_ex3 = st.columns(3)

    with col_ex1:
        if not att_df.empty:
            csv_data = att_df.to_csv(index=False)
            st.download_button(
                "📄 Download Attendance CSV",
                data=csv_data,
                file_name=f"attendance_{start_date}_{end_date}.csv",
                mime="text/csv",
                use_container_width=True,
            )
        else:
            st.button("📄 No Data to Export", disabled=True, use_container_width=True)

    with col_ex2:
        if not att_df.empty:
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                att_df.to_excel(writer, sheet_name="Attendance", index=False)
                if not pct_df.empty:
                    pct_df.to_excel(writer, sheet_name="Student Summary", index=False)
                if not monthly_df.empty:
                    monthly_df.to_excel(writer, sheet_name="Monthly Data", index=False)
            output.seek(0)
            st.download_button(
                "📊 Download Excel Report",
                data=output,
                file_name=f"analytics_report_{start_date}_{end_date}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

    with col_ex3:
        if not pct_df.empty:
            pct_csv = pct_df.to_csv(index=False)
            st.download_button(
                "👤 Download Student Summary",
                data=pct_csv,
                file_name="student_attendance_summary.csv",
                mime="text/csv",
                use_container_width=True,
            )
