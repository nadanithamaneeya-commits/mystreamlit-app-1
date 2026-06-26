"""
WhatsApp Notifications page — MyEduAgentOS
"""
import os

import streamlit as st

from components.cards import page_header, section_header, neon_divider, info_banner


TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
TWILIO_WHATSAPP_FROM = os.getenv("TWILIO_WHATSAPP_FROM", "")


def _is_twilio_configured() -> bool:
    return bool(TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN and TWILIO_WHATSAPP_FROM)


def _send_whatsapp(to_number: str, message: str) -> bool:
    """Send WhatsApp message via Twilio API."""
    try:
        from twilio.rest import Client
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
        msg = client.messages.create(
            body=message,
            from_=f"whatsapp:{TWILIO_WHATSAPP_FROM}",
            to=f"whatsapp:{to_number}"
        )
        return msg.sid is not None
    except ImportError:
        return False
    except Exception:
        return False


def show():
    page_header(
        "WHATSAPP ALERTS",
        "Send attendance notifications via WhatsApp Business API",
        "💬"
    )

    # ── STATUS BANNER ─────────────────────────────────────────
    if _is_twilio_configured():
        st.markdown("""
        <div class="whatsapp-card">
            <div style="display:flex;align-items:center;gap:12px;">
                <span style="font-size:1.5rem;">✅</span>
                <div>
                    <div style="color:#25d366;font-weight:700;">Twilio WhatsApp API Configured</div>
                    <div style="color:rgba(180,210,240,0.6);font-size:0.82rem;">
                        Ready to send WhatsApp notifications to parents
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="background:rgba(255,170,0,0.06);
                    border:1px solid rgba(255,170,0,0.2);
                    border-radius:12px;padding:16px 20px;margin-bottom:8px;">
            <div style="display:flex;align-items:center;gap:12px;">
                <span style="font-size:1.5rem;">⚠️</span>
                <div>
                    <div style="color:#ffaa00;font-weight:700;">Twilio API Not Configured</div>
                    <div style="color:rgba(180,210,240,0.6);font-size:0.82rem;">
                        Add Twilio credentials to your .env file to enable WhatsApp messaging.
                    </div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    neon_divider()

    # ── ABOUT SECTION ─────────────────────────────────────────
    section_header("ABOUT WHATSAPP BUSINESS API", "How it works", "ℹ️")
    col_about, col_steps = st.columns([1, 1])
    with col_about:
        st.markdown("""
        <div class="info-panel">
            <strong>WhatsApp Business API</strong> allows businesses and institutions
            to send automated messages to parents and students via WhatsApp.<br><br>

            <strong>MyEduAgentOS</strong> uses <strong>Twilio</strong> as the API gateway,
            which provides a simple way to integrate WhatsApp messaging without needing
            direct Meta Business approval during development.<br><br>

            <strong>Features enabled:</strong><br>
            • Absence alerts to parents<br>
            • Risk level notifications<br>
            • Warning letter delivery<br>
            • Custom message templates
        </div>
        """, unsafe_allow_html=True)

    with col_steps:
        st.markdown("""
        <div style="background:rgba(37,211,102,0.05);
                    border:1px solid rgba(37,211,102,0.15);
                    border-radius:12px;padding:16px 20px;">
            <div style="color:#25d366;font-weight:700;margin-bottom:12px;">
                Setup Steps
            </div>
            <div style="color:rgba(180,210,240,0.8);font-size:0.85rem;line-height:1.8;">
                <b>1.</b> Create a Twilio account at twilio.com<br>
                <b>2.</b> Enable WhatsApp Sandbox in Twilio Console<br>
                <b>3.</b> Get your Account SID and Auth Token<br>
                <b>4.</b> Add to .env:<br>
                <code style="color:#25d366;font-size:0.8rem;">TWILIO_ACCOUNT_SID=ACxxxx</code><br>
                <code style="color:#25d366;font-size:0.8rem;">TWILIO_AUTH_TOKEN=your_token</code><br>
                <code style="color:#25d366;font-size:0.8rem;">TWILIO_WHATSAPP_FROM=+14155238886</code><br>
                <b>5.</b> Have parents join your WhatsApp Sandbox<br>
                <b>6.</b> Restart the app
            </div>
        </div>
        """, unsafe_allow_html=True)

    neon_divider()

    # ── CONFIGURATION PANEL ───────────────────────────────────
    section_header("CONFIGURATION", "Twilio API credentials", "⚙️")

    with st.expander("View/Test Configuration", expanded=not _is_twilio_configured()):
        st.markdown("""
        <div class="info-panel" style="margin-bottom:12px;">
            Add these variables to your <code>.env</code> file.
            Never share your Auth Token.
        </div>
        """, unsafe_allow_html=True)

        st.code("""
# .env file
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token_here
TWILIO_WHATSAPP_FROM=+14155238886
""", language="bash")

        st.info("ℹ️ For production use, apply for an official WhatsApp Business API number through Meta.")

    neon_divider()

    # ── MESSAGE TEMPLATES ─────────────────────────────────────
    section_header("MESSAGE TEMPLATES", "Configure notification messages", "📝")

    with st.form("whatsapp_template_form"):
        template_type = st.selectbox(
            "Template Type",
            ["Absence Alert", "Late Arrival", "Risk Warning", "General Notice"],
            key="wa_template_type"
        )

        default_templates = {
            "Absence Alert": "Dear Parent, your ward {student_name} (Roll: {roll}) was marked ABSENT on {date}. Current attendance: {att_pct}%. Please contact the school if this is an error. — MyEduAgentOS",
            "Late Arrival": "Dear Parent, {student_name} arrived LATE today ({date}). Current attendance: {att_pct}%. Consistent punctuality is important. — MyEduAgentOS",
            "Risk Warning": "⚠️ URGENT: {student_name}'s attendance has fallen to {att_pct}%. Below 75% may affect eligibility for exams. Please contact the school immediately. — MyEduAgentOS",
            "General Notice": "Dear Parent of {student_name}, this is a notice from the school administration. Please contact us at your earliest convenience. — MyEduAgentOS",
        }

        template_text = st.text_area(
            "Message Template",
            value=default_templates[template_type],
            height=120,
            key="wa_template_text",
            help="Available variables: {student_name}, {roll}, {date}, {att_pct}, {section}"
        )

        st.markdown("""
        <div class="info-panel" style="margin:8px 0;">
            <strong>Available variables:</strong>
            <code>{student_name}</code>, <code>{roll}</code>, <code>{date}</code>,
            <code>{att_pct}</code>, <code>{section}</code>
        </div>
        """, unsafe_allow_html=True)

        submitted = st.form_submit_button("💾 Save Template", use_container_width=True)
        if submitted:
            st.success("✅ Template saved! (Note: Templates are saved in session only. "
                       "Add database support for persistence.)")

    neon_divider()

    # ── SEND TEST MESSAGE ─────────────────────────────────────
    section_header("SEND TEST MESSAGE", "Verify your Twilio setup", "🧪")

    if _is_twilio_configured():
        col_ph, col_msg = st.columns([1, 2])
        with col_ph:
            test_phone = st.text_input(
                "Test Phone Number",
                placeholder="+91XXXXXXXXXX",
                key="wa_test_phone",
                help="Include country code, e.g. +919876543210"
            )
        with col_msg:
            test_msg = st.text_area(
                "Test Message",
                value="Hello from MyEduAgentOS! Your WhatsApp integration is working correctly. 🎓",
                key="wa_test_msg",
                height=80,
                label_visibility="visible"
            )

        if st.button("📤 Send Test Message", key="wa_test_send", use_container_width=False):
            if not test_phone:
                st.error("❌ Please enter a phone number")
            else:
                with st.spinner("Sending WhatsApp message..."):
                    success = _send_whatsapp(test_phone, test_msg)
                if success:
                    st.success(f"✅ Test message sent to {test_phone}!")
                else:
                    st.error("❌ Failed to send. Check your Twilio credentials and ensure "
                             "the recipient has joined your WhatsApp Sandbox.")
    else:
        info_banner(
            "Configure Twilio credentials in your .env file to enable sending messages.",
            "orange"
        )

    neon_divider()

    # ── SEND BULK ALERTS ──────────────────────────────────────
    section_header("BULK ABSENCE ALERTS", "Send to all absent students' parents", "📨")

    if not _is_twilio_configured():
        info_banner(
            "Twilio configuration required. Complete setup above to enable bulk sending.",
            "orange"
        )
    else:
        from modules.database import get_sections, get_absent_students_today
        from datetime import date

        col_d, col_s = st.columns(2)
        with col_d:
            wa_date = st.date_input("Date", value=date.today(), key="wa_date")
        with col_s:
            wa_sections = get_sections()
            wa_section = st.selectbox("Section", ["All"] + wa_sections, key="wa_section")

        absent_students = get_absent_students_today(
            wa_section if wa_section != "All" else "All"
        )

        if absent_students:
            students_with_phone = [s for s in absent_students if s.phone]
            st.markdown(f"""
            <div style="background:rgba(0,212,255,0.05);border:1px solid rgba(0,212,255,0.15);
                        border-radius:10px;padding:12px 16px;margin:8px 0;
                        font-size:0.85rem;color:rgba(180,210,240,0.8);">
                Found <strong style="color:#00d4ff;">{len(absent_students)}</strong> absent students.
                <strong style="color:#00ff88;">{len(students_with_phone)}</strong> have phone numbers on file.
            </div>
            """, unsafe_allow_html=True)

            if st.button("📤 Send WhatsApp Alerts", key="wa_bulk_send"):
                sent = 0
                failed = 0
                from modules.database import get_student_att_pct

                for student in students_with_phone:
                    att_pct = get_student_att_pct(student.id)
                    msg = (
                        f"Dear Parent, {student.name} (Roll: {student.roll_number}) "
                        f"was ABSENT on {wa_date}. "
                        f"Current attendance: {att_pct:.1f}%. "
                        f"Minimum required: 75%. "
                        f"— MyEduAgentOS"
                    )
                    if _send_whatsapp(student.phone, msg):
                        sent += 1
                    else:
                        failed += 1

                if sent > 0:
                    st.success(f"✅ Sent {sent} WhatsApp alerts!")
                if failed > 0:
                    st.warning(f"⚠️ Failed to send to {failed} students.")
        else:
            st.info("No absent students found for the selected date and section.")
