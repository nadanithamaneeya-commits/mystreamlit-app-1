"""
Risk Detection page — MyEduAgentOS
"""
import streamlit as st

from components.cards import (
    page_header, metric_card, section_header,
    risk_badge, neon_divider
)
from components.charts import risk_gauge, student_attendance_bar
from modules.risk_analysis import get_all_student_risks, summarize_risks
from modules.ai_engine import analyze_risk as ai_analyze_risk
from modules.database import (
    get_sections, save_risk_analysis, get_risk_analyses,
    get_student_att_pct, get_student_absences, get_student_late_count,
    get_student_attendance_pct
)


def show():
    page_header(
        "RISK DETECTION",
        "AI-powered student attendance risk analysis",
        "⚠️"
    )

    sections = get_sections()

    # ── SECTION FILTER ────────────────────────────────────────
    col_f, col_btn = st.columns([3, 1])
    with col_f:
        section = st.selectbox("Filter by Section", ["All"] + sections, key="risk_section")
    with col_btn:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        run_analysis = st.button("🤖 Run AI Analysis", key="run_risk", use_container_width=True)

    neon_divider()

    # ── LOAD RISK DATA ────────────────────────────────────────
    with st.spinner("Analyzing student risks..."):
        risk_data = get_all_student_risks(section)
    summary = summarize_risks(risk_data)

    # ── SUMMARY METRIC CARDS ──────────────────────────────────
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Total Students", str(summary["total"]), "👥", "cyan")
    with c2:
        metric_card("High Risk 🔴", str(summary["high"]), "🚨", "red",
                    delta="Below 60% attendance" if summary["high"] > 0 else "None critical")
    with c3:
        metric_card("Medium Risk 🟡", str(summary["medium"]), "⚠️", "orange",
                    delta="60–75% attendance")
    with c4:
        metric_card("Low Risk 🟢", str(summary["low"]), "✅", "green",
                    delta="Above 75% attendance")

    neon_divider()

    # ── STUDENT RISK TABLE ─────────────────────────────────────
    section_header("STUDENT RISK MATRIX", "Sorted by risk score (highest first)", "📋")

    if not risk_data:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">👍</div>
            <p>No students found or no attendance data available.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        for item in risk_data:
            student = item["student"]
            att_pct = item["att_pct"]
            absences = item["absences"]
            late_count = item["late_count"]
            consecutive = item["consecutive"]
            risk = item["risk"]

            level_colors = {
                "High": "#ff3366", "Medium": "#ffaa00", "Low": "#00ff88"
            }
            color = level_colors.get(risk["level"], "#00d4ff")

            with st.container():
                row_col1, row_col2, row_col3, row_col4, row_col5, row_col6 = st.columns([3, 2, 2, 2, 2, 2])
                with row_col1:
                    st.markdown(f"""
                    <div style="padding:8px 0;">
                        <div style="font-weight:600;color:#e0f2ff;">{student.name}</div>
                        <div style="font-size:0.75rem;color:#00d4ff;font-family:monospace;">
                            {student.roll_number} · Sec {student.section}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with row_col2:
                    st.markdown(f"""
                    <div style="padding:8px 0;text-align:center;">
                        <div style="font-family:monospace;font-size:1.1rem;
                                    font-weight:700;color:{color};">{att_pct:.1f}%</div>
                        <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);">Attendance</div>
                    </div>
                    """, unsafe_allow_html=True)
                with row_col3:
                    st.markdown(f"""
                    <div style="padding:8px 0;text-align:center;">
                        <div style="font-family:monospace;font-size:1.1rem;
                                    font-weight:700;color:#ff3366;">{absences}</div>
                        <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);">Absences</div>
                    </div>
                    """, unsafe_allow_html=True)
                with row_col4:
                    st.markdown(f"""
                    <div style="padding:8px 0;text-align:center;">
                        <div style="font-family:monospace;font-size:1.1rem;
                                    font-weight:700;color:#ffaa00;">{consecutive}</div>
                        <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);">Consecutive</div>
                    </div>
                    """, unsafe_allow_html=True)
                with row_col5:
                    # Risk score bar
                    score = risk["score"]
                    st.markdown(f"""
                    <div style="padding:8px 0;">
                        <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);
                                    margin-bottom:4px;">Score: {score:.0f}/100</div>
                        <div style="background:rgba(0,0,0,0.3);border-radius:10px;
                                    height:6px;overflow:hidden;">
                            <div style="width:{min(score,100):.0f}%;height:100%;
                                        background:linear-gradient(90deg,{color},{color}88);
                                        border-radius:10px;"></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with row_col6:
                    st.markdown(
                        risk_badge(risk["level"]) +
                        "<div style='height:6px'></div>",
                        unsafe_allow_html=True
                    )

                st.markdown("<hr style='border:none;border-top:1px solid rgba(0,212,255,0.06);margin:4px 0;'>",
                            unsafe_allow_html=True)

    neon_divider()

    # ── RUN AI ANALYSIS ───────────────────────────────────────
    if run_analysis:
        section_header("AI ANALYSIS RESULTS", "Generated by Gemini AI", "🤖")
        progress = st.progress(0)
        high_risk = [r for r in risk_data if r["risk"]["level"] == "High"]

        if not high_risk:
            st.success("✅ No high-risk students detected. All students have satisfactory attendance.")
        else:
            for idx, item in enumerate(high_risk):
                student = item["student"]
                progress.progress(int((idx + 1) / len(high_risk) * 100))

                ai_result = ai_analyze_risk(
                    student.name,
                    item["att_pct"],
                    item["absences"],
                    item["late_count"]
                )
                save_risk_analysis(
                    student.id,
                    ai_result["score"],
                    ai_result["level"],
                    ai_result["suggestion"]
                )

                level_colors = {"High": "#ff3366", "Medium": "#ffaa00", "Low": "#00ff88"}
                color = level_colors.get(ai_result["level"], "#00d4ff")

                st.markdown(f"""
                <div style="background:rgba(5,15,35,0.9);
                            border:1px solid rgba({
                                '255,51,102' if ai_result['level']=='High' else
                                '255,170,0' if ai_result['level']=='Medium' else
                                '0,255,136'
                            },0.25);
                            border-radius:12px;padding:16px 20px;margin-bottom:12px;">
                    <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
                        <div>
                            <span style="font-weight:700;color:#e0f2ff;">{student.name}</span>
                            <span style="color:#00d4ff;font-family:monospace;
                                         font-size:0.8rem;margin-left:8px;">
                                {student.roll_number}
                            </span>
                        </div>
                        <span style="color:{color};font-family:monospace;font-weight:700;">
                            Score: {ai_result['score']:.0f}/100
                        </span>
                    </div>
                    <div style="font-size:0.85rem;color:rgba(180,210,240,0.8);
                                line-height:1.6;border-left:3px solid {color};
                                padding-left:12px;">
                        {ai_result['suggestion']}
                    </div>
                </div>
                """, unsafe_allow_html=True)

            progress.progress(100)
            st.success(f"✅ AI analysis complete for {len(high_risk)} high-risk students. Results saved to database.")

    neon_divider()

    # ── ATTENDANCE BAR CHART ────────────────────────────────
    section_header("STUDENT ATTENDANCE OVERVIEW", "All students by attendance %", "📊")
    pct_df = get_student_attendance_pct()
    if not pct_df.empty:
        bar_fig = student_attendance_bar(pct_df)
        st.plotly_chart(bar_fig, use_container_width=True, config={"displayModeBar": False})

    neon_divider()

    # ── SAVED RISK ANALYSES ───────────────────────────────────
    with st.expander("📁 Previous AI Analyses"):
        analyses = get_risk_analyses()
        if analyses:
            import pandas as pd
            from database.schema import SessionLocal, Student
            db = SessionLocal()
            rows = []
            for a in analyses[:20]:
                stu = db.query(Student).filter(Student.id == a.student_id).first()
                rows.append({
                    "Student": stu.name if stu else "Unknown",
                    "Roll": stu.roll_number if stu else "—",
                    "Risk Score": f"{a.risk_score:.1f}",
                    "Level": a.risk_level,
                    "Date": a.analysis_date.strftime("%Y-%m-%d %H:%M"),
                    "AI Suggestion": a.ai_suggestion[:80] + "..." if len(a.ai_suggestion) > 80 else a.ai_suggestion,
                })
            db.close()
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("No AI analyses have been run yet. Click 'Run AI Analysis' above.")
