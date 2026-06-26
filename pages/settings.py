"""
Settings page — MyEduAgentOS
"""
import os

import streamlit as st

from components.cards import page_header, section_header, neon_divider, system_status_bar


def show():
    page_header(
        "SETTINGS",
        "Configure your MyEduAgentOS installation",
        "⚙️"
    )

    tabs = st.tabs(["🏫 School Info", "📧 Email", "🤖 AI Settings", "🔔 Notifications", "🎨 Appearance"])

    # ─────────────────────────────────────────────────────────
    # TAB 1 — SCHOOL INFO
    # ─────────────────────────────────────────────────────────
    with tabs[0]:
        section_header("SCHOOL INFORMATION", "Basic institution details", "🏫")

        if "school_name" not in st.session_state:
            st.session_state["school_name"] = "IEG Campus"
        if "school_tagline" not in st.session_state:
            st.session_state["school_tagline"] = "Excellence in Education"
        if "school_address" not in st.session_state:
            st.session_state["school_address"] = ""
        if "school_logo_url" not in st.session_state:
            st.session_state["school_logo_url"] = ""
        if "academic_year" not in st.session_state:
            st.session_state["academic_year"] = "2025-2026"
        if "min_attendance_pct" not in st.session_state:
            st.session_state["min_attendance_pct"] = 75

        with st.form("school_info_form"):
            col1, col2 = st.columns(2)
            with col1:
                school_name = st.text_input("School / Institution Name",
                                            value=st.session_state["school_name"])
                academic_year = st.text_input("Academic Year",
                                              value=st.session_state["academic_year"])
            with col2:
                school_tagline = st.text_input("Tagline / Motto",
                                               value=st.session_state["school_tagline"])
                min_att = st.number_input("Minimum Attendance %",
                                          min_value=50, max_value=100,
                                          value=st.session_state["min_attendance_pct"])

            school_address = st.text_area("Address",
                                          value=st.session_state["school_address"],
                                          height=80)
            logo_url = st.text_input("Logo URL (optional)",
                                     value=st.session_state["school_logo_url"],
                                     placeholder="https://example.com/logo.png")

            if st.form_submit_button("💾 Save School Info", use_container_width=False):
                st.session_state["school_name"] = school_name
                st.session_state["school_tagline"] = school_tagline
                st.session_state["school_address"] = school_address
                st.session_state["school_logo_url"] = logo_url
                st.session_state["academic_year"] = academic_year
                st.session_state["min_attendance_pct"] = min_att
                st.success("✅ School information saved!")

    # ─────────────────────────────────────────────────────────
    # TAB 2 — EMAIL
    # ─────────────────────────────────────────────────────────
    with tabs[1]:
        section_header("EMAIL CONFIGURATION", "SMTP settings for notifications", "📧")

        current_sender = os.getenv("EMAIL_SENDER", "")
        current_password = os.getenv("EMAIL_PASSWORD", "")

        if current_sender:
            st.markdown(f"""
            <div style="background:rgba(0,255,136,0.08);border:1px solid rgba(0,255,136,0.2);
                        border-radius:10px;padding:12px 16px;margin-bottom:16px;">
                <span style="color:#00ff88;font-weight:700;">✅ Email Configured</span>
                <span style="color:rgba(180,210,240,0.6);font-size:0.82rem;margin-left:8px;">
                    {current_sender}
                </span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background:rgba(255,51,102,0.08);border:1px solid rgba(255,51,102,0.2);
                        border-radius:10px;padding:12px 16px;margin-bottom:16px;">
                <span style="color:#ff3366;font-weight:700;">❌ Email Not Configured</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-panel">
            Email settings are loaded from the <code>.env</code> file.
            Editing the .env file and restarting the app will apply changes.
        </div>
        """, unsafe_allow_html=True)

        st.code("""
# .env file — Email configuration
EMAIL_SENDER=your.email@gmail.com
EMAIL_PASSWORD=your_16_char_app_password
""", language="bash")

        # Test email
        neon_divider()
        section_header("TEST EMAIL", "Send a test email to verify setup", "🧪")

        if current_sender:
            test_email_addr = st.text_input("Send test to:", placeholder="test@example.com",
                                            key="settings_test_email")
            if st.button("📤 Send Test Email", key="settings_send_test"):
                if test_email_addr:
                    from modules.email_service import send_custom_email
                    success = send_custom_email(
                        test_email_addr,
                        "MyEduAgentOS — Test Email",
                        "This is a test email from MyEduAgentOS.\n\n"
                        "Your email configuration is working correctly! ✅\n\n"
                        "— MyEduAgentOS System"
                    )
                    if success:
                        st.success(f"✅ Test email sent to {test_email_addr}")
                    else:
                        st.error("❌ Failed to send. Check your email credentials.")
                else:
                    st.warning("Enter an email address first.")
        else:
            st.info("Configure email credentials in .env to enable test sending.")

    # ─────────────────────────────────────────────────────────
    # TAB 3 — AI SETTINGS
    # ─────────────────────────────────────────────────────────
    with tabs[2]:
        section_header("AI CONFIGURATION", "Gemini AI settings", "🤖")

        api_key = os.getenv("GEMINI_API_KEY", "")
        if api_key:
            masked = api_key[:8] + "..." + api_key[-4:]
            st.markdown(f"""
            <div style="background:rgba(0,212,255,0.08);border:1px solid rgba(0,212,255,0.2);
                        border-radius:10px;padding:12px 16px;margin-bottom:16px;">
                <span style="color:#00d4ff;font-weight:700;">✅ Gemini API Key Found</span>
                <span style="color:rgba(180,210,240,0.5);font-family:monospace;
                             font-size:0.8rem;margin-left:8px;">{masked}</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="background:rgba(255,51,102,0.08);border:1px solid rgba(255,51,102,0.2);
                        border-radius:10px;padding:12px 16px;margin-bottom:16px;">
                <span style="color:#ff3366;font-weight:700;">❌ No Gemini API Key</span>
                <span style="color:rgba(180,210,240,0.5);font-size:0.82rem;margin-left:8px;">
                    AI features will use fallback text
                </span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <div class="info-panel">
            Get your free Gemini API key from
            <strong>Google AI Studio (aistudio.google.com)</strong>
            and add it to your .env file.
        </div>
        """, unsafe_allow_html=True)

        st.code("GEMINI_API_KEY=your_api_key_here", language="bash")

        neon_divider()

        with st.form("ai_settings_form"):
            section_header("AI PREFERENCES", "Tune AI behavior", "🎛️")

            ai_model = st.selectbox(
                "Gemini Model",
                ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"],
                index=0
            )
            ai_temperature = st.slider(
                "Response Creativity (Temperature)",
                min_value=0.0, max_value=1.0, value=0.7, step=0.05,
                help="Lower = more focused, Higher = more creative"
            )
            ai_max_tokens = st.number_input(
                "Max Response Length (tokens)",
                min_value=100, max_value=2000, value=500, step=50
            )
            ai_lang = st.selectbox("Response Language", ["English", "Hindi", "Tamil", "Telugu"])

            if st.form_submit_button("💾 Save AI Settings"):
                st.session_state["ai_model"] = ai_model
                st.session_state["ai_temperature"] = ai_temperature
                st.session_state["ai_max_tokens"] = ai_max_tokens
                st.session_state["ai_language"] = ai_lang
                st.success("✅ AI settings saved!")

        # Test AI
        neon_divider()
        if st.button("🤖 Test AI Connection", key="test_ai"):
            with st.spinner("Testing Gemini connection..."):
                from modules.ai_engine import ask_assistant
                resp = ask_assistant("Say hello and confirm you are working.", "")
            st.markdown(f"""
            <div style="background:rgba(0,212,255,0.05);border:1px solid rgba(0,212,255,0.2);
                        border-radius:10px;padding:14px;font-size:0.88rem;
                        color:rgba(180,210,240,0.9);line-height:1.6;">
                🤖 <strong>AI Response:</strong><br>{resp}
            </div>
            """, unsafe_allow_html=True)

    # ─────────────────────────────────────────────────────────
    # TAB 4 — NOTIFICATIONS
    # ─────────────────────────────────────────────────────────
    with tabs[3]:
        section_header("NOTIFICATION PREFERENCES", "Configure automatic alerts", "🔔")

        with st.form("notif_prefs_form"):
            st.markdown("""
            <div style="font-size:0.72rem;color:rgba(0,212,255,0.6);
                        text-transform:uppercase;letter-spacing:0.1em;margin-bottom:12px;">
                Email Notifications
            </div>
            """, unsafe_allow_html=True)

            email_absent = st.checkbox("Send email for every absence", value=True)
            email_weekly = st.checkbox("Send weekly attendance summary", value=True)
            email_risk = st.checkbox("Send alert when student becomes high risk", value=True)
            email_below_pct = st.number_input("Alert threshold %", min_value=50, max_value=90,
                                              value=75)

            neon_divider()
            st.markdown("""
            <div style="font-size:0.72rem;color:rgba(0,212,255,0.6);
                        text-transform:uppercase;letter-spacing:0.1em;margin-bottom:12px;">
                WhatsApp Notifications
            </div>
            """, unsafe_allow_html=True)

            wa_enabled = st.checkbox("Enable WhatsApp alerts", value=False)
            wa_absent = st.checkbox("WhatsApp for absences", value=False,
                                    disabled=not wa_enabled)
            wa_risk = st.checkbox("WhatsApp for high risk", value=False,
                                  disabled=not wa_enabled)

            if st.form_submit_button("💾 Save Preferences"):
                st.session_state.update({
                    "notif_email_absent": email_absent,
                    "notif_email_weekly": email_weekly,
                    "notif_email_risk": email_risk,
                    "notif_threshold": email_below_pct,
                    "notif_wa_enabled": wa_enabled,
                    "notif_wa_absent": wa_absent,
                    "notif_wa_risk": wa_risk,
                })
                st.success("✅ Notification preferences saved!")

    # ─────────────────────────────────────────────────────────
    # TAB 5 — APPEARANCE
    # ─────────────────────────────────────────────────────────
    with tabs[4]:
        section_header("APPEARANCE", "UI customization options", "🎨")

        st.markdown("""
        <div class="info-panel">
            The MyEduAgentOS futuristic theme is applied globally.
            Below are optional customizations.
        </div>
        """, unsafe_allow_html=True)

        with st.form("appearance_form"):
            accent_color = st.selectbox(
                "Accent Color",
                ["Cyan (#00d4ff)", "Blue (#0066ff)", "Green (#00ff88)",
                 "Purple (#7b2ff7)", "Orange (#ffaa00)"],
                index=0
            )
            sidebar_width = st.slider("Sidebar Width (px)", 200, 350, 260)
            chart_height = st.slider("Default Chart Height (px)", 200, 500, 300)
            compact_mode = st.checkbox("Compact Mode (reduce card padding)", value=False)
            show_animations = st.checkbox("Enable CSS Animations", value=True)

            if st.form_submit_button("💾 Save Appearance"):
                st.session_state["appearance_accent"] = accent_color
                st.session_state["appearance_sidebar_width"] = sidebar_width
                st.session_state["appearance_chart_height"] = chart_height
                st.session_state["appearance_compact"] = compact_mode
                st.session_state["appearance_animations"] = show_animations
                st.success("✅ Appearance settings saved! (Reload to apply some changes.)")

        neon_divider()
        section_header("SYSTEM STATUS", "Current system health", "💻")
        system_status_bar()

        neon_divider()
        section_header("DATABASE INFO", "Storage and data statistics", "🗄️")

        from database.schema import SessionLocal, Student, Attendance, WarningLetter, Notification, RiskAnalysis
        db = SessionLocal()
        try:
            stats = {
                "Students": db.query(Student).count(),
                "Attendance Records": db.query(Attendance).count(),
                "Warning Letters": db.query(WarningLetter).count(),
                "Notifications": db.query(Notification).count(),
                "Risk Analyses": db.query(RiskAnalysis).count(),
            }
        finally:
            db.close()

        cols = st.columns(len(stats))
        colors = ["#00d4ff", "#00ff88", "#ffaa00", "#7b2ff7", "#ff3366"]
        for col, (label, count), color in zip(cols, stats.items(), colors):
            with col:
                st.markdown(f"""
                <div style="background:rgba(5,15,35,0.9);
                            border:1px solid rgba(0,212,255,0.1);
                            border-radius:10px;padding:14px;text-align:center;">
                    <div style="font-family:monospace;font-size:1.5rem;
                                font-weight:700;color:{color};">{count}</div>
                    <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);
                                text-transform:uppercase;letter-spacing:0.06em;
                                margin-top:4px;">{label}</div>
                </div>
                """, unsafe_allow_html=True)
