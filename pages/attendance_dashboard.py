"""
Attendance Dashboard page — MyEduAgentOS
"""
import io
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from components.cards import page_header, section_header, stat_pills, neon_divider
from components.charts import attendance_trend_chart
from modules.database import get_attendance_df, get_sections, save_attendance, get_students


def show():
    page_header(
        "ATTENDANCE DASHBOARD",
        "View, filter and manage attendance records",
        "📊"
    )

    # ── FILTERS ───────────────────────────────────────────────
    section_header("FILTERS", "Narrow down attendance data", "🔍")
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        today = date.today()
        start_date = st.date_input("From", value=today - timedelta(days=7), key="db_start")
    with f2:
        end_date = st.date_input("To", value=today, key="db_end")
    with f3:
        sections = get_sections()
        section = st.selectbox("Section", ["All"] + sections, key="db_section")
    with f4:
        status_filter = st.selectbox("Status", ["All", "Present", "Absent", "Late"], key="db_status")

    neon_divider()

    # ── LOAD DATA ─────────────────────────────────────────────
    df = get_attendance_df(start_date, end_date, section)

    if not df.empty and status_filter != "All":
        df = df[df["Status"] == status_filter]

    # ── SUMMARY PILLS ─────────────────────────────────────────
    if not df.empty:
        total_rec = len(df)
        present_cnt = len(df[df["Status"] == "Present"])
        absent_cnt = len(df[df["Status"] == "Absent"])
        late_cnt = len(df[df["Status"] == "Late"])
        pct = round((present_cnt + late_cnt) / total_rec * 100, 1) if total_rec > 0 else 0

        stat_pills([
            {"label": "Total Records", "value": str(total_rec), "color": "#00d4ff"},
            {"label": "Present",       "value": str(present_cnt), "color": "#00ff88"},
            {"label": "Absent",        "value": str(absent_cnt),  "color": "#ff3366"},
            {"label": "Late",          "value": str(late_cnt),    "color": "#ffaa00"},
            {"label": "Attendance %",  "value": f"{pct}%",        "color": "#7b2ff7"},
        ])

    neon_divider()

    # ── DATA TABLE ────────────────────────────────────────────
    section_header("ATTENDANCE RECORDS", f"{len(df)} records found", "📋")

    if df.empty:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">🗂️</div>
            <p>No attendance records for the selected filters.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        # Style the dataframe
        display_df = df.copy()
        if "Date" in display_df.columns:
            display_df["Date"] = display_df["Date"].dt.strftime("%Y-%m-%d")

        # Color rows based on status
        def highlight_status(row):
            s = row.get("Status", "")
            if s == "Present":
                return [""] * (len(row) - 1) + ["color: #00ff88"]
            elif s == "Absent":
                return [""] * (len(row) - 1) + ["color: #ff3366"]
            elif s == "Late":
                return [""] * (len(row) - 1) + ["color: #ffaa00"]
            return [""] * len(row)

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True,
            height=380,
        )

        # ── DOWNLOAD ────────────────────────────────────────
        col_dl1, col_dl2 = st.columns([8, 2])
        with col_dl2:
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="Attendance", index=False)
            output.seek(0)
            st.download_button(
                label="📥 Download Excel",
                data=output,
                file_name=f"attendance_{start_date}_{end_date}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
            )

    neon_divider()

    # ── TREND CHART ───────────────────────────────────────────
    section_header("ATTENDANCE TREND", "Over the selected period", "📈")

    if not df.empty and "Date" in df.columns:
        trend_df = df.copy()
        trend_df["Date"] = pd.to_datetime(trend_df["Date"])
        grouped = (
            trend_df.groupby(["Date", "Status"])
            .size()
            .reset_index(name="count")
            .pivot(index="Date", columns="Status", values="count")
            .fillna(0)
            .reset_index()
            .rename(columns={"Date": "date",
                             "Present": "present",
                             "Absent": "absent",
                             "Late": "late"})
        )
        for col in ["present", "absent", "late"]:
            if col not in grouped.columns:
                grouped[col] = 0
        trend_fig = attendance_trend_chart(grouped)
        st.plotly_chart(trend_fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("No data to display trend chart.")

    neon_divider()

    # ── MARK ATTENDANCE SECTION ────────────────────────────
    with st.expander("✏️ Mark / Edit Attendance", expanded=False):
        section_header("MARK ATTENDANCE", "Manually record attendance", "✍️")
        ma1, ma2 = st.columns(2)
        with ma1:
            mark_section = st.selectbox("Section", ["All"] + sections, key="mark_section")
        with ma2:
            mark_date = st.date_input("Date", value=date.today(), key="mark_date")

        students = get_students(mark_section if mark_section != "All" else None)
        if students:
            st.markdown(f"**{len(students)} students** in section {'All' if mark_section == 'All' else mark_section}")

            records: dict = {}
            cols = st.columns(2)
            for idx, student in enumerate(students):
                with cols[idx % 2]:
                    status_key = f"mark_{student.id}"
                    status = st.selectbox(
                        f"{student.name} ({student.roll_number})",
                        ["Present", "Absent", "Late"],
                        key=status_key,
                    )
                    records[student.id] = status

            if st.button("💾 Save Attendance", key="save_manual", type="primary"):
                save_attendance(records, mark_date)
                st.success(f"✅ Saved attendance for {len(records)} students on {mark_date}")
                st.rerun()
        else:
            st.info("No students found. Add students first.")
