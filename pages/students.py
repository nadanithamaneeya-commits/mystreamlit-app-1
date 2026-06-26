"""
Students management page — MyEduAgentOS
"""
import streamlit as st

from components.cards import (
    page_header, section_header, neon_divider,
    student_card, info_banner
)
from modules.database import (
    get_students, get_sections, add_student,
    delete_student, update_parent_email,
    get_student_att_pct, get_student_absences
)


def show():
    page_header(
        "STUDENT MANAGEMENT",
        "View, add, and manage student records",
        "👥"
    )

    # ── SEARCH & FILTER ───────────────────────────────────────
    section_header("SEARCH & FILTER", "Find students quickly", "🔍")
    col_s, col_f = st.columns([3, 1])
    with col_s:
        search_query = st.text_input(
            "Search by name or roll number",
            placeholder="Type to search...",
            key="student_search",
            label_visibility="collapsed"
        )
    with col_f:
        sections = get_sections()
        filter_section = st.selectbox(
            "Section",
            ["All"] + sections,
            key="student_section_filter",
            label_visibility="collapsed"
        )

    neon_divider()

    # ── STUDENT CARDS GRID ────────────────────────────────────
    section_header("STUDENTS", "All registered students", "🎓")

    students = get_students(filter_section if filter_section != "All" else None)

    # Apply search filter
    if search_query:
        query_lower = search_query.lower()
        students = [
            s for s in students
            if query_lower in s.name.lower() or query_lower in s.roll_number.lower()
        ]

    if not students:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">🔍</div>
            <p>No students found. Try adjusting your search or add new students below.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"**{len(students)} students** found")

        # Grid layout — 4 per row
        cols_per_row = 4
        for row_start in range(0, len(students), cols_per_row):
            row_students = students[row_start:row_start + cols_per_row]
            cols = st.columns(cols_per_row)
            for col, student in zip(cols, row_students):
                with col:
                    att_pct = get_student_att_pct(student.id)
                    student_card(
                        name=student.name,
                        roll=student.roll_number,
                        section=student.section,
                        att_pct=att_pct,
                    )

    neon_divider()

    # ── STUDENT TABLE ─────────────────────────────────────────
    section_header("STUDENT ROSTER", "Detailed view with attendance stats", "📋")

    if students:
        import pandas as pd
        rows = []
        for s in students:
            att_pct = get_student_att_pct(s.id)
            absences = get_student_absences(s.id)
            rows.append({
                "Name": s.name,
                "Roll No.": s.roll_number,
                "Section": s.section,
                "Parent Email": s.parent_email or "—",
                "Phone": s.phone or "—",
                "Attendance %": f"{att_pct:.1f}%",
                "Absences": absences,
            })
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True,
            height=360,
        )

        # ── ACTIONS ───────────────────────────────────────────
        with st.expander("⚙️ Student Actions"):
            section_header("EDIT / DELETE", "Manage individual student records", "⚙️")

            action_students = get_students(filter_section if filter_section != "All" else None)
            if search_query:
                action_students = [
                    s for s in action_students
                    if search_query.lower() in s.name.lower() or
                       search_query.lower() in s.roll_number.lower()
                ]

            if action_students:
                student_options = {
                    f"{s.name} ({s.roll_number})": s
                    for s in action_students
                }
                selected_label = st.selectbox(
                    "Select Student",
                    list(student_options.keys()),
                    key="action_student_select"
                )
                selected_student = student_options[selected_label]

                a1, a2, a3 = st.columns(3)
                with a1:
                    new_email = st.text_input(
                        "Update Parent Email",
                        value=selected_student.parent_email or "",
                        key="update_email_input"
                    )
                    if st.button("📧 Update Email", key="update_email_btn", use_container_width=True):
                        update_parent_email(selected_student.id, new_email)
                        st.success(f"✅ Email updated for {selected_student.name}")
                        st.rerun()
                with a2:
                    st.markdown(f"""
                    <div style="padding:10px 0;">
                        <div style="font-size:0.75rem;color:rgba(0,212,255,0.6);
                                    text-transform:uppercase;margin-bottom:6px;">
                            Student Info
                        </div>
                        <div style="font-size:0.85rem;color:#e0f2ff;">
                            <b>{selected_student.name}</b><br>
                            Roll: {selected_student.roll_number}<br>
                            Section: {selected_student.section}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with a3:
                    st.markdown("<div style='height:36px'></div>", unsafe_allow_html=True)
                    if st.button("🗑️ Delete Student", key="delete_student_btn",
                                 use_container_width=True):
                        st.session_state["confirm_delete_id"] = selected_student.id
                        st.session_state["confirm_delete_name"] = selected_student.name

                    if st.session_state.get("confirm_delete_id") == selected_student.id:
                        st.warning(f"⚠️ Delete {selected_student.name}? This cannot be undone!")
                        c_yes, c_no = st.columns(2)
                        with c_yes:
                            if st.button("Yes, Delete", key="confirm_yes",
                                         use_container_width=True):
                                delete_student(selected_student.id)
                                del st.session_state["confirm_delete_id"]
                                st.success("Student deleted.")
                                st.rerun()
                        with c_no:
                            if st.button("Cancel", key="confirm_no",
                                         use_container_width=True):
                                del st.session_state["confirm_delete_id"]
                                st.rerun()

    neon_divider()

    # ── ADD STUDENT FORM ──────────────────────────────────────
    section_header("ADD NEW STUDENT", "Register a new student", "➕")

    with st.form("add_student_form", clear_on_submit=True):
        st.markdown("""
        <div style="background:rgba(0,212,255,0.03);border:1px solid rgba(0,212,255,0.12);
                    border-radius:12px;padding:20px;margin-bottom:16px;">
            <div style="font-size:0.72rem;color:rgba(0,212,255,0.6);
                        text-transform:uppercase;letter-spacing:0.1em;margin-bottom:16px;">
                Student Information
            </div>
        """, unsafe_allow_html=True)

        col_n, col_r = st.columns(2)
        with col_n:
            new_name = st.text_input("Full Name *", placeholder="e.g. Aarav Sharma",
                                     key="new_name")
        with col_r:
            new_roll = st.text_input("Roll Number *", placeholder="e.g. CS2411",
                                     key="new_roll")

        col_sec, col_phone = st.columns(2)
        with col_sec:
            new_section = st.selectbox("Section *", sections if sections else ["A", "B", "C"],
                                       key="new_section")
        with col_phone:
            new_phone = st.text_input("Phone Number", placeholder="e.g. 9876543210",
                                      key="new_phone")

        new_email = st.text_input("Parent Email", placeholder="parent@example.com",
                                  key="new_email")

        st.markdown("</div>", unsafe_allow_html=True)

        submitted = st.form_submit_button(
            "➕ Add Student",
            use_container_width=True,
            type="primary"
        )

    if submitted:
        if not new_name or not new_roll:
            st.error("❌ Name and Roll Number are required fields.")
        else:
            try:
                add_student(
                    name=new_name.strip(),
                    roll_number=new_roll.strip().upper(),
                    section=new_section,
                    parent_email=new_email.strip(),
                    phone=new_phone.strip()
                )
                st.success(f"✅ Student **{new_name}** ({new_roll}) added successfully!")
                st.rerun()
            except Exception as e:
                if "UNIQUE constraint" in str(e):
                    st.error(f"❌ Roll number {new_roll} already exists.")
                else:
                    st.error(f"❌ Error adding student: {e}")
