"""
Warning Letters page — MyEduAgentOS
"""
import streamlit as st
from datetime import date

from components.cards import page_header, section_header, neon_divider, risk_badge
from modules.database import (
    get_risk_students, get_student_att_pct,
    get_student_absences, save_warning_letter,
    get_warning_letters, mark_letter_sent
)
from modules.ai_engine import generate_warning_letter
from modules.email_service import send_warning_email, is_email_configured


def show():
    page_header(
        "WARNING LETTERS",
        "Generate and manage attendance warning letters",
        "📄"
    )

    # ── AT-RISK STUDENT SELECTOR ──────────────────────────────
    section_header("GENERATE WARNING LETTER", "Select student and generate AI letter", "✍️")

    risk_students = get_risk_students(threshold=85.0)

    if not risk_students:
        st.markdown("""
        <div style="text-align:center;padding:32px;
                    background:rgba(0,255,136,0.05);
                    border:1px solid rgba(0,255,136,0.2);
                    border-radius:12px;color:#00ff88;">
            <div style="font-size:2rem;margin-bottom:8px;">🎉</div>
            <div style="font-size:1rem;font-weight:600;">No Students Below 85% Attendance</div>
            <div style="font-size:0.82rem;color:rgba(180,210,240,0.5);margin-top:6px;">
                All students have satisfactory attendance records.
            </div>
        </div>
        """, unsafe_allow_html=True)
        neon_divider()
    else:
        # Build student options
        student_options = {}
        for student, pct in risk_students:
            label = f"{student.name} ({student.roll_number}) — {pct:.1f}%"
            student_options[label] = (student, pct)

        selected_label = st.selectbox(
            "Select At-Risk Student",
            options=list(student_options.keys()),
            key="wl_student_select"
        )

        if selected_label:
            selected_student, att_pct = student_options[selected_label]
            absences = get_student_absences(selected_student.id)

            # Student info card
            risk_color = "#ff3366" if att_pct < 60 else ("#ffaa00" if att_pct < 75 else "#00d4ff")
            st.markdown(f"""
            <div style="background:rgba(5,15,35,0.9);border:1px solid rgba(0,212,255,0.15);
                        border-radius:12px;padding:16px 20px;margin:12px 0;
                        display:flex;align-items:center;gap:20px;flex-wrap:wrap;">
                <div style="width:48px;height:48px;border-radius:50%;
                            background:linear-gradient(135deg,rgba(0,212,255,0.2),rgba(0,102,255,0.15));
                            border:2px solid rgba(0,212,255,0.3);
                            display:flex;align-items:center;justify-content:center;font-size:1.2rem;">
                    {"".join(p[0].upper() for p in selected_student.name.split()[:2])}
                </div>
                <div style="flex:1;">
                    <div style="font-weight:700;color:#e0f2ff;">{selected_student.name}</div>
                    <div style="font-size:0.78rem;color:#00d4ff;font-family:monospace;">
                        {selected_student.roll_number} · Section {selected_student.section}
                    </div>
                </div>
                <div style="text-align:center;">
                    <div style="font-size:1.5rem;font-weight:700;
                                font-family:monospace;color:{risk_color};">{att_pct:.1f}%</div>
                    <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);">Attendance</div>
                </div>
                <div style="text-align:center;">
                    <div style="font-size:1.5rem;font-weight:700;
                                font-family:monospace;color:#ff3366;">{absences}</div>
                    <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);">Absences</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Letter type
            letter_type = st.selectbox(
                "Letter Type",
                ["attendance_warning", "final_warning", "suspension_notice", "parent_meeting"],
                format_func=lambda x: x.replace("_", " ").title(),
                key="wl_letter_type"
            )

            col_gen, col_clear = st.columns([2, 1])
            with col_gen:
                generate_btn = st.button(
                    "🤖 Generate Letter with AI",
                    key="wl_generate",
                    use_container_width=True,
                    type="primary"
                )
            with col_clear:
                if st.button("🗑️ Clear", key="wl_clear", use_container_width=True):
                    if "wl_letter_content" in st.session_state:
                        del st.session_state["wl_letter_content"]
                    st.rerun()

            if generate_btn:
                with st.spinner("🤖 Generating AI warning letter..."):
                    letter_content = generate_warning_letter(
                        selected_student.name,
                        selected_student.roll_number,
                        selected_student.section,
                        att_pct,
                        absences
                    )
                st.session_state["wl_letter_content"] = letter_content
                st.session_state["wl_student_id"] = selected_student.id

            # Show letter if generated
            if "wl_letter_content" in st.session_state:
                neon_divider()
                section_header("LETTER PREVIEW", "AI-generated warning letter", "📜")

                letter_text = st.text_area(
                    "Edit letter if needed",
                    value=st.session_state["wl_letter_content"],
                    height=320,
                    key="wl_letter_edit",
                    label_visibility="collapsed"
                )

                save_col, email_col = st.columns(2)

                with save_col:
                    if st.button("💾 Save Letter to Database", key="wl_save",
                                 use_container_width=True):
                        save_warning_letter(
                            st.session_state.get("wl_student_id", selected_student.id),
                            letter_type,
                            letter_text
                        )
                        st.success("✅ Letter saved to database successfully!")

                with email_col:
                    if is_email_configured():
                        if selected_student.parent_email:
                            if st.button("📧 Send via Email", key="wl_email",
                                         use_container_width=True):
                                with st.spinner("Sending email..."):
                                    success = send_warning_email(selected_student, letter_text)
                                if success:
                                    save_warning_letter(
                                        selected_student.id, letter_type, letter_text
                                    )
                                    st.success(f"✅ Warning letter sent to {selected_student.parent_email}")
                                else:
                                    st.error("❌ Failed to send email. Check SMTP configuration.")
                        else:
                            st.markdown("""
                            <div style="background:rgba(255,170,0,0.08);
                                        border:1px solid rgba(255,170,0,0.25);
                                        border-radius:8px;padding:10px;font-size:0.82rem;
                                        color:#ffaa00;">
                                ⚠️ No parent email on file for this student.
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div style="background:rgba(255,170,0,0.08);
                                    border:1px solid rgba(255,170,0,0.25);
                                    border-radius:8px;padding:10px;font-size:0.82rem;
                                    color:#ffaa00;">
                            ⚠️ Email not configured. Set EMAIL_SENDER and EMAIL_PASSWORD in .env
                        </div>
                        """, unsafe_allow_html=True)

    neon_divider()

    # ── LETTERS HISTORY ────────────────────────────────────────
    section_header("LETTERS HISTORY", "All saved warning letters", "📁")

    letters = get_warning_letters()
    if not letters:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📭</div>
            <p>No warning letters have been generated yet.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        from database.schema import SessionLocal, Student as StudentModel
        db = SessionLocal()
        for letter in letters:
            stu = db.query(StudentModel).filter(StudentModel.id == letter.student_id).first()
            stu_name = stu.name if stu else "Unknown"
            stu_roll = stu.roll_number if stu else "—"
            status_color = "#00ff88" if letter.status == "sent" else "#ffaa00"

            with st.expander(f"📄 {stu_name} ({stu_roll}) — {letter.sent_date.strftime('%Y-%m-%d')} — {letter.letter_type.replace('_',' ').title()}"):
                st.markdown(f"""
                <div style="display:flex;justify-content:space-between;
                            margin-bottom:10px;flex-wrap:wrap;gap:8px;">
                    <div>
                        <span style="color:#00d4ff;font-weight:700;">{stu_name}</span>
                        <span style="color:rgba(180,210,240,0.5);font-size:0.8rem;
                                     margin-left:8px;">{stu_roll}</span>
                    </div>
                    <div>
                        <span style="color:{status_color};font-size:0.75rem;
                                     font-weight:700;text-transform:uppercase;
                                     background:rgba(0,0,0,0.2);
                                     border:1px solid {status_color}44;
                                     border-radius:20px;padding:2px 10px;">
                            {letter.status.upper()}
                        </span>
                    </div>
                </div>
                <div class="letter-preview">{letter.content}</div>
                """, unsafe_allow_html=True)

                if letter.status == "draft":
                    if st.button(f"Mark as Sent", key=f"mark_sent_{letter.id}"):
                        mark_letter_sent(letter.id)
                        st.success("Marked as sent!")
                        st.rerun()
        db.close()
