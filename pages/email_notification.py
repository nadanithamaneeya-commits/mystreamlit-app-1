"""
Email Notification page — MyEduAgentOS
"""
import streamlit as st
from datetime import date

from components.cards import page_header, section_header, neon_divider, info_banner
from modules.email_service import (
    is_email_configured, send_absence_alerts,
    EMAIL_SENDER
)
from modules.database import get_sections, get_absent_students_today, get_student_att_pct
from modules.database import get_recent_notifications


def show():
    page_header(
        "EMAIL NOTIFICATIONS",
        "Send automated absence alerts to parents",
        "📧"
    )

    # ── EMAIL CONFIG STATUS ───────────────────────────────────
    if is_email_configured():
        st.markdown(f"""
        <div style="background:rgba(0,255,136,0.08);
                    border:1px solid rgba(0,255,136,0.25);
                    border-radius:12px;padding:14px 20px;
                    display:flex;align-items:center;gap:12px;margin-bottom:16px;">
            <span style="font-size:1.2rem;">✅</span>
            <div>
                <div style="color:#00ff88;font-weight:700;font-size:0.9rem;">
                    Email Configured
                </div>
                <div style="color:rgba(180,210,240,0.6);font-size:0.8rem;margin-top:2px;">
                    Sending from: <code style="color:#00d4ff;">{EMAIL_SENDER}</code>
                    via Gmail SMTP
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:rgba(255,51,102,0.08);
                    border:1px solid rgba(255,51,102,0.25);
                    border-radius:12px;padding:14px 20px;
                    display:flex;align-items:center;gap:12px;margin-bottom:16px;">
            <span style="font-size:1.2rem;">❌</span>
            <div>
                <div style="color:#ff3366;font-weight:700;font-size:0.9rem;">
                    Email Not Configured
                </div>
                <div style="color:rgba(180,210,240,0.6);font-size:0.8rem;margin-top:2px;">
                    Set EMAIL_SENDER and EMAIL_PASSWORD in your .env file to enable email alerts.
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    neon_divider()

    # ── SEND SECTION ─────────────────────────────────────────
    section_header("SEND ABSENCE ALERTS", "Notify parents of absent students", "📨")

    col1, col2 = st.columns(2)
    with col1:
        alert_date = st.date_input("Attendance Date", value=date.today(), key="email_date")
    with col2:
        sections = get_sections()
        alert_section = st.selectbox("Section", ["All"] + sections, key="email_section")

    # Preview absent students
    absent_students = get_absent_students_today(alert_section if alert_section != "All" else "All")

    if absent_students:
        section_header("ABSENT STUDENTS PREVIEW", f"{len(absent_students)} students to notify", "👁️")
        for student in absent_students:
            att_pct = get_student_att_pct(student.id)
            has_email = bool(student.parent_email)
            pct_color = "#ff3366" if att_pct < 75 else ("#ffaa00" if att_pct < 85 else "#00d4ff")
            email_status_color = "#00ff88" if has_email else "#ff3366"
            email_status_text = student.parent_email if has_email else "No email on file"

            st.markdown(f"""
            <div style="background:rgba(5,15,35,0.8);
                        border:1px solid rgba(255,51,102,0.15);
                        border-radius:10px;padding:12px 16px;margin-bottom:8px;
                        display:flex;align-items:center;gap:16px;flex-wrap:wrap;">
                <div style="flex:1;min-width:150px;">
                    <div style="font-weight:600;color:#e0f2ff;">{student.name}</div>
                    <div style="font-size:0.75rem;color:#00d4ff;font-family:monospace;">
                        {student.roll_number} · Section {student.section}
                    </div>
                </div>
                <div style="text-align:center;min-width:70px;">
                    <div style="font-family:monospace;font-size:1rem;
                                font-weight:700;color:{pct_color};">{att_pct:.1f}%</div>
                    <div style="font-size:0.68rem;color:rgba(180,210,240,0.5);">Attendance</div>
                </div>
                <div style="min-width:180px;">
                    <div style="font-size:0.75rem;color:{email_status_color};">
                        {'📧 ' if has_email else '⚠️ '}{email_status_text}
                    </div>
                </div>
                <div>
                    <span style="background:rgba(255,51,102,0.12);color:#ff3366;
                                 border:1px solid rgba(255,51,102,0.3);border-radius:20px;
                                 padding:3px 10px;font-size:0.72rem;font-weight:700;">
                        ABSENT
                    </span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="text-align:center;padding:24px;
                    background:rgba(0,255,136,0.05);
                    border:1px solid rgba(0,255,136,0.15);
                    border-radius:10px;color:rgba(180,210,240,0.5);">
            No absent students found for {alert_date} in section {alert_section}
        </div>
        """, unsafe_allow_html=True)

    neon_divider()

    # ── SEND BUTTON ───────────────────────────────────────────
    col_send, col_info = st.columns([1, 2])
    with col_send:
        send_btn = st.button(
            "📤 Send Absence Alerts",
            key="send_alerts",
            disabled=not is_email_configured() or not absent_students,
            use_container_width=True,
            type="primary"
        )

    with col_info:
        if not is_email_configured():
            info_banner("Configure email settings to enable sending.", "orange")
        elif not absent_students:
            info_banner("No absent students to notify.", "cyan")
        else:
            students_with_email = sum(1 for s in absent_students if s.parent_email)
            info_banner(
                f"Will send to <strong>{students_with_email}</strong> of "
                f"{len(absent_students)} absent students (those with email on file).",
                "cyan"
            )

    if send_btn and is_email_configured():
        with st.spinner(f"Sending alerts to {len(absent_students)} parent(s)..."):
            sent, skipped, errors = send_absence_alerts(alert_date, alert_section)

        if sent > 0:
            st.success(f"✅ Successfully sent {sent} alert email(s)!")
        if skipped > 0:
            st.warning(f"⚠️ Skipped {skipped} student(s) — no parent email on file.")
        for err in errors:
            st.error(f"❌ {err}")

    neon_divider()

    # ── SENT HISTORY ──────────────────────────────────────────
    section_header("NOTIFICATION HISTORY", "Recent email notifications sent", "📋")

    notifications = get_recent_notifications(limit=20)
    if notifications:
        import pandas as pd
        from database.schema import SessionLocal, Student as StudentModel
        db = SessionLocal()
        rows = []
        for n in notifications:
            stu = db.query(StudentModel).filter(StudentModel.id == n.student_id).first()
            rows.append({
                "Student": stu.name if stu else "Unknown",
                "Roll": stu.roll_number if stu else "—",
                "Type": n.type.upper(),
                "Message": n.message[:60] + "..." if len(n.message) > 60 else n.message,
                "Sent At": n.sent_at.strftime("%Y-%m-%d %H:%M"),
                "Status": n.status.upper(),
            })
        db.close()
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📭</div>
            <p>No notifications sent yet.</p>
        </div>
        """, unsafe_allow_html=True)

    neon_divider()

    # ── EMAIL TIPS ─────────────────────────────────────────
    with st.expander("ℹ️ Gmail Setup Guide"):
        st.markdown("""
        **To use Gmail for sending alerts:**

        1. **Enable 2-Step Verification** on your Google Account
        2. **Generate an App Password:**
           - Go to Google Account → Security → 2-Step Verification → App passwords
           - Select app: Mail, device: Other → Generate
        3. **Add to `.env` file:**
           ```
           EMAIL_SENDER=your.email@gmail.com
           EMAIL_PASSWORD=your_16_char_app_password
           ```
        4. **Restart the app** after updating `.env`

        > Note: Never use your regular Gmail password. Always use App Passwords.
        """)
