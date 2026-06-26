"""
Upload page — Import attendance from CSV/Excel
"""
import io
from datetime import date

import pandas as pd
import streamlit as st

from components.cards import page_header, section_header, neon_divider, info_banner
from modules.database import save_attendance, get_students


def show():
    page_header(
        "UPLOAD ATTENDANCE",
        "Import attendance records from CSV or Excel files",
        "📤"
    )

    # ── FORMAT INFO ───────────────────────────────────────────
    section_header("EXPECTED FORMAT", "How to structure your upload file", "📋")

    col_info, col_sample = st.columns([1, 1])
    with col_info:
        st.markdown("""
        <div class="info-panel">
            <strong>Required Columns:</strong><br>
            • <strong>roll_number</strong> — Student roll number (must exist in DB)<br>
            • <strong>date</strong> — Date in YYYY-MM-DD format<br>
            • <strong>status</strong> — Present / Absent / Late<br><br>
            <strong>Optional Columns:</strong><br>
            • name — Student name (for reference)<br>
            • section — Section label<br>
            • notes — Any additional notes
        </div>
        """, unsafe_allow_html=True)

    with col_sample:
        sample_data = pd.DataFrame([
            {"roll_number": "CS2401", "date": "2026-06-20", "status": "Present"},
            {"roll_number": "CS2402", "date": "2026-06-20", "status": "Absent"},
            {"roll_number": "CS2403", "date": "2026-06-20", "status": "Late"},
            {"roll_number": "CS2404", "date": "2026-06-21", "status": "Present"},
        ])

        sample_csv = sample_data.to_csv(index=False)
        col_dl, col_view = st.columns(2)
        with col_dl:
            st.download_button(
                "📥 Download Sample CSV",
                data=sample_csv,
                file_name="sample_attendance.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with col_view:
            st.dataframe(sample_data, use_container_width=True, hide_index=True, height=180)

    neon_divider()

    # ── FILE UPLOADER ─────────────────────────────────────────
    section_header("UPLOAD FILE", "Drag & drop or browse your file", "📁")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        key="upload_file",
        label_visibility="collapsed",
        help="Supports .csv, .xlsx, .xls files"
    )

    if uploaded_file is not None:
        neon_divider()
        section_header("PREVIEW", "First 20 rows of uploaded data", "👁️")

        try:
            # Parse file
            if uploaded_file.name.endswith(".csv"):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]

            st.dataframe(df.head(20), use_container_width=True, hide_index=True)

            # Validate columns
            required = {"roll_number", "status"}
            missing = required - set(df.columns)
            if missing:
                st.error(f"❌ Missing required columns: {', '.join(missing)}")
                return

            # Check date column
            has_date = "date" in df.columns
            if not has_date:
                import_date = st.date_input(
                    "No date column found — apply all records to:",
                    value=date.today(),
                    key="upload_date"
                )
            else:
                import_date = None

            # Validate status values
            valid_statuses = {"Present", "Absent", "Late"}
            df["status"] = df["status"].str.strip().str.capitalize()
            invalid_rows = df[~df["status"].isin(valid_statuses)]
            if not invalid_rows.empty:
                st.warning(f"⚠️ {len(invalid_rows)} rows have invalid status values "
                           f"(not Present/Absent/Late) — these will be skipped.")

            valid_df = df[df["status"].isin(valid_statuses)].copy()

            # Summary
            present_cnt = (valid_df["status"] == "Present").sum()
            absent_cnt = (valid_df["status"] == "Absent").sum()
            late_cnt = (valid_df["status"] == "Late").sum()

            st.markdown(f"""
            <div style="display:flex;gap:12px;flex-wrap:wrap;margin:12px 0;">
                <div style="background:rgba(0,212,255,0.08);border:1px solid rgba(0,212,255,0.2);
                            border-radius:10px;padding:12px 20px;text-align:center;">
                    <div style="font-family:monospace;font-size:1.2rem;
                                font-weight:700;color:#00d4ff;">{len(valid_df)}</div>
                    <div style="font-size:0.72rem;color:rgba(180,210,240,0.5);">Valid Records</div>
                </div>
                <div style="background:rgba(0,255,136,0.08);border:1px solid rgba(0,255,136,0.2);
                            border-radius:10px;padding:12px 20px;text-align:center;">
                    <div style="font-family:monospace;font-size:1.2rem;
                                font-weight:700;color:#00ff88;">{present_cnt}</div>
                    <div style="font-size:0.72rem;color:rgba(180,210,240,0.5);">Present</div>
                </div>
                <div style="background:rgba(255,51,102,0.08);border:1px solid rgba(255,51,102,0.2);
                            border-radius:10px;padding:12px 20px;text-align:center;">
                    <div style="font-family:monospace;font-size:1.2rem;
                                font-weight:700;color:#ff3366;">{absent_cnt}</div>
                    <div style="font-size:0.72rem;color:rgba(180,210,240,0.5);">Absent</div>
                </div>
                <div style="background:rgba(255,170,0,0.08);border:1px solid rgba(255,170,0,0.2);
                            border-radius:10px;padding:12px 20px;text-align:center;">
                    <div style="font-family:monospace;font-size:1.2rem;
                                font-weight:700;color:#ffaa00;">{late_cnt}</div>
                    <div style="font-size:0.72rem;color:rgba(180,210,240,0.5);">Late</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            neon_divider()

            # ── IMPORT BUTTON ─────────────────────────────────
            col_import, col_spacer = st.columns([1, 2])
            with col_import:
                import_btn = st.button(
                    "📥 Import Attendance",
                    key="upload_import",
                    use_container_width=True,
                    type="primary"
                )

            if import_btn:
                # Match roll numbers to student IDs
                students = get_students()
                roll_to_id = {s.roll_number.upper(): s.id for s in students}

                imported = 0
                skipped = 0
                errors = []
                progress = st.progress(0)

                if has_date:
                    # Group by date
                    try:
                        valid_df["date"] = pd.to_datetime(valid_df["date"]).dt.date
                        date_groups = valid_df.groupby("date")
                    except Exception:
                        st.error("❌ Invalid date format. Use YYYY-MM-DD.")
                        return

                    total_dates = len(date_groups)
                    for d_idx, (att_date, group) in enumerate(date_groups):
                        records = {}
                        for _, row in group.iterrows():
                            roll = str(row.get("roll_number", "")).strip().upper()
                            if roll in roll_to_id:
                                records[roll_to_id[roll]] = row["status"]
                                imported += 1
                            else:
                                skipped += 1
                        if records:
                            save_attendance(records, att_date)
                        progress.progress(int((d_idx + 1) / total_dates * 100))
                else:
                    records = {}
                    for i, (_, row) in enumerate(valid_df.iterrows()):
                        roll = str(row.get("roll_number", "")).strip().upper()
                        if roll in roll_to_id:
                            records[roll_to_id[roll]] = row["status"]
                            imported += 1
                        else:
                            skipped += 1
                        progress.progress(int((i + 1) / len(valid_df) * 100))
                    if records:
                        save_attendance(records, import_date)

                # Results
                st.success(f"✅ Successfully imported {imported} attendance records!")
                if skipped > 0:
                    st.warning(f"⚠️ Skipped {skipped} records (roll numbers not found in database).")

        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")
            st.info("Make sure the file is a valid CSV or Excel file with the correct format.")

    neon_divider()

    # ── BULK STUDENT IMPORT ────────────────────────────────────
    with st.expander("👥 Bulk Import Students from CSV"):
        section_header("IMPORT STUDENTS", "Add multiple students at once", "👥")

        st.markdown("""
        <div class="info-panel">
            <strong>Student CSV format:</strong><br>
            Columns: <code>name, roll_number, section, parent_email, phone</code>
        </div>
        """, unsafe_allow_html=True)

        student_sample = pd.DataFrame([
            {"name": "John Doe", "roll_number": "CS2420",
             "section": "A", "parent_email": "john@ex.com", "phone": "9999999999"},
        ])
        student_csv = student_sample.to_csv(index=False)
        st.download_button("📥 Download Student Template",
                           data=student_csv,
                           file_name="student_template.csv",
                           mime="text/csv")

        stu_file = st.file_uploader("Upload student CSV", type=["csv"], key="student_upload")
        if stu_file:
            try:
                stu_df = pd.read_csv(stu_file)
                stu_df.columns = [str(c).strip().lower().replace(" ", "_") for c in stu_df.columns]
                st.dataframe(stu_df.head(10), use_container_width=True, hide_index=True)

                if st.button("Import Students", key="import_students"):
                    from modules.database import add_student
                    added = 0
                    failed = 0
                    for _, row in stu_df.iterrows():
                        try:
                            add_student(
                                name=str(row.get("name", "")),
                                roll_number=str(row.get("roll_number", "")),
                                section=str(row.get("section", "A")),
                                parent_email=str(row.get("parent_email", "")),
                                phone=str(row.get("phone", ""))
                            )
                            added += 1
                        except Exception:
                            failed += 1
                    st.success(f"✅ Imported {added} students!")
                    if failed:
                        st.warning(f"⚠️ {failed} students failed (duplicate roll numbers?).")
            except Exception as e:
                st.error(f"Error: {e}")
