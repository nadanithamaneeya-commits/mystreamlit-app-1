"""
Voice Attendance page — MyEduAgentOS
"""
import streamlit as st
from datetime import date

from components.cards import (
    page_header, section_header, waveform_animation,
    mic_ring_animation, status_badge, neon_divider
)
from modules.voice import check_voice_available, recognize_voice, parse_voice_input, get_confidence_score
from modules.database import get_students, get_sections, save_attendance
from modules.ai_engine import analyze_risk


def show():
    page_header(
        "VOICE ATTENDANCE",
        "AI-powered voice recognition attendance marking",
        "🎙️"
    )

    # Session state init
    if "voice_status" not in st.session_state:
        st.session_state.voice_status = "ready"
    if "voice_transcript" not in st.session_state:
        st.session_state.voice_transcript = ""
    if "voice_session" not in st.session_state:
        st.session_state.voice_session = {}   # {student_id: status}
    if "last_detected" not in st.session_state:
        st.session_state.last_detected = None
    if "last_confidence" not in st.session_state:
        st.session_state.last_confidence = 0.0

    # Check hardware availability
    voice_ok, voice_msg = check_voice_available()

    # ── SECTION SELECTOR ────────────────────────────────────
    sections = get_sections()
    col_s, col_d = st.columns([3, 7])
    with col_s:
        section = st.selectbox("Section", ["All"] + sections, key="voice_section")
    with col_d:
        att_date = st.date_input("Attendance Date", value=date.today(), key="voice_date")

    students = get_students(section if section != "All" else None)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    # ── VOICE CONTROL PANEL ─────────────────────────────────
    c_mic, c_result = st.columns([1, 1], gap="large")

    with c_mic:
        st.markdown("""
        <div class="glass-panel" style="min-height:360px;text-align:center;">
            <div class="glass-panel-title">🎙️ VOICE CONTROL</div>
        """, unsafe_allow_html=True)

        # Mic animation
        mic_ring_animation(st.session_state.voice_status)

        # Waveform when listening
        if st.session_state.voice_status == "listening":
            waveform_animation()

        # Transcript box
        if st.session_state.voice_transcript:
            st.markdown(f"""
            <div style="background:rgba(0,0,0,0.4);border:1px solid rgba(0,212,255,0.2);
                        border-radius:8px;padding:12px;margin:12px 0;
                        font-family:'JetBrains Mono',monospace;font-size:0.82rem;
                        color:#00d4ff;text-align:left;word-wrap:break-word;">
                "{st.session_state.voice_transcript}"
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # Hardware status notice
        if not voice_ok:
            st.markdown(f"""
            <div style="background:rgba(255,170,0,0.08);border:1px solid rgba(255,170,0,0.25);
                        border-radius:8px;padding:10px 14px;margin-top:8px;
                        font-size:0.8rem;color:#ffaa00;">
                ⚠️ {voice_msg}
            </div>
            """, unsafe_allow_html=True)

        # Action buttons
        b1, b2, b3 = st.columns(3)
        with b1:
            start_clicked = st.button("▶ LISTEN", key="voice_start",
                                      disabled=not voice_ok or
                                      st.session_state.voice_status == "listening",
                                      use_container_width=True)
        with b2:
            stop_clicked = st.button("⏹ STOP", key="voice_stop",
                                     disabled=st.session_state.voice_status != "listening",
                                     use_container_width=True)
        with b3:
            finish_clicked = st.button("✅ SAVE", key="voice_finish",
                                       disabled=not st.session_state.voice_session,
                                       use_container_width=True)

        # Manual voice trigger for demo
        demo_col1, demo_col2 = st.columns(2)
        with demo_col1:
            demo_text = st.text_input("Manual input (type name)",
                                      placeholder="e.g. Aarav Present",
                                      key="voice_demo_text",
                                      label_visibility="visible")
        with demo_col2:
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            demo_submit = st.button("Process", key="voice_demo_submit",
                                    use_container_width=True)

        # ── STATE MACHINE ────────────────────────────────
        if start_clicked and voice_ok:
            st.session_state.voice_status = "listening"
            st.session_state.voice_transcript = ""
            st.rerun()

        if stop_clicked:
            if st.session_state.voice_status == "listening":
                st.session_state.voice_status = "processing"
                with st.spinner("Listening..."):
                    text = recognize_voice(timeout=5, phrase_time_limit=8)
                if text:
                    st.session_state.voice_transcript = text
                    st.session_state.voice_status = "processing"
                    # Parse
                    detected_student, detected_status = parse_voice_input(text, students)
                    if detected_student:
                        confidence = get_confidence_score(text, detected_student.name)
                        st.session_state.last_detected = {
                            "student": detected_student,
                            "status": detected_status,
                            "confidence": confidence,
                        }
                        st.session_state.voice_session[detected_student.id] = detected_status
                        st.session_state.voice_status = "detected"
                    else:
                        st.session_state.voice_status = "ready"
                else:
                    st.session_state.voice_transcript = "[No speech detected]"
                    st.session_state.voice_status = "ready"
            st.rerun()

        if demo_submit and demo_text:
            st.session_state.voice_transcript = demo_text
            detected_student, detected_status = parse_voice_input(demo_text, students)
            if detected_student:
                confidence = get_confidence_score(demo_text, detected_student.name)
                st.session_state.last_detected = {
                    "student": detected_student,
                    "status": detected_status,
                    "confidence": confidence,
                }
                st.session_state.voice_session[detected_student.id] = detected_status
                st.session_state.voice_status = "detected"
                st.rerun()
            else:
                st.warning("No matching student found. Try typing the student name more clearly.")

        if finish_clicked and st.session_state.voice_session:
            save_attendance(st.session_state.voice_session, att_date)
            marked_count = len(st.session_state.voice_session)
            st.session_state.voice_session = {}
            st.session_state.last_detected = None
            st.session_state.voice_status = "ready"
            st.success(f"✅ Saved attendance for {marked_count} student(s) on {att_date}")
            st.rerun()

    with c_result:
        # ── DETECTION RESULT ────────────────────────────────
        section_header("DETECTION RESULT", "Last recognized student", "🔍")

        if st.session_state.last_detected:
            det = st.session_state.last_detected
            student = det["student"]
            det_status = det["status"]
            confidence = det["confidence"]

            status_color = {
                "Present": "#00ff88", "Absent": "#ff3366", "Late": "#ffaa00"
            }.get(det_status, "#00d4ff")
            badge_cls = {
                "Present": "badge-present", "Absent": "badge-absent", "Late": "badge-late"
            }.get(det_status, "badge-info")
            pct_icon = "▁▃▅▇" if confidence > 0.75 else ("▁▃▅" if confidence > 0.5 else "▁▃")

            st.markdown(f"""
            <div class="glass-panel">
                <div style="display:flex;align-items:center;gap:16px;margin-bottom:16px;">
                    <div style="width:52px;height:52px;border-radius:50%;
                                background:linear-gradient(135deg,rgba(0,212,255,0.2),rgba(0,102,255,0.15));
                                border:2px solid rgba(0,212,255,0.3);
                                display:flex;align-items:center;justify-content:center;
                                font-size:1.3rem;">
                        {"".join(p[0].upper() for p in student.name.split()[:2])}
                    </div>
                    <div>
                        <div style="font-size:1rem;font-weight:700;
                                    color:#e0f2ff;">{student.name}</div>
                        <div style="font-size:0.78rem;color:#00d4ff;
                                    font-family:monospace;">{student.roll_number}</div>
                        <div style="font-size:0.72rem;color:rgba(180,210,240,0.5);">
                            Section {student.section}
                        </div>
                    </div>
                    <div style="margin-left:auto;">
                        <span class="badge {badge_cls}">{det_status}</span>
                    </div>
                </div>

                <div style="margin-bottom:12px;">
                    <div style="font-size:0.72rem;color:rgba(0,212,255,0.6);
                                text-transform:uppercase;letter-spacing:0.1em;margin-bottom:4px;">
                        Voice Match Confidence
                    </div>
                    <div style="background:rgba(0,0,0,0.3);border-radius:20px;
                                height:8px;overflow:hidden;">
                        <div style="width:{int(confidence*100)}%;
                                    height:100%;border-radius:20px;
                                    background:linear-gradient(90deg,{status_color},{status_color}88);
                                    box-shadow:0 0 6px {status_color}66;">
                        </div>
                    </div>
                    <div style="font-size:0.75rem;color:{status_color};
                                font-family:monospace;text-align:right;margin-top:3px;">
                        {pct_icon} {int(confidence*100)}%
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Override buttons
            ov1, ov2, ov3 = st.columns(3)
            with ov1:
                if st.button("✅ Mark Present", key="ov_present", use_container_width=True):
                    st.session_state.voice_session[student.id] = "Present"
                    st.session_state.last_detected["status"] = "Present"
                    st.rerun()
            with ov2:
                if st.button("❌ Mark Absent", key="ov_absent", use_container_width=True):
                    st.session_state.voice_session[student.id] = "Absent"
                    st.session_state.last_detected["status"] = "Absent"
                    st.rerun()
            with ov3:
                if st.button("⏰ Mark Late", key="ov_late", use_container_width=True):
                    st.session_state.voice_session[student.id] = "Late"
                    st.session_state.last_detected["status"] = "Late"
                    st.rerun()
        else:
            st.markdown("""
            <div class="glass-panel" style="text-align:center;padding:40px 20px;">
                <div style="font-size:2.5rem;margin-bottom:12px;opacity:0.4;">🎤</div>
                <div style="color:rgba(180,210,240,0.4);font-size:0.9rem;">
                    Speak a student name to see detection result
                </div>
                <div style="color:rgba(0,212,255,0.4);font-size:0.78rem;margin-top:8px;">
                    Example: "Aarav Present" or "Mark Priya as Absent"
                </div>
            </div>
            """, unsafe_allow_html=True)

        neon_divider()

        # ── TODAY'S SUMMARY MINI METRICS ────────────────────
        session = st.session_state.voice_session
        s_present = sum(1 for v in session.values() if v == "Present")
        s_absent = sum(1 for v in session.values() if v == "Absent")
        s_late = sum(1 for v in session.values() if v == "Late")

        st.markdown(f"""
        <div style="display:flex;gap:10px;flex-wrap:wrap;">
            <div style="flex:1;min-width:70px;background:rgba(0,255,136,0.08);
                        border:1px solid rgba(0,255,136,0.2);border-radius:10px;
                        padding:12px;text-align:center;">
                <div style="font-size:1.4rem;font-weight:700;color:#00ff88;
                             font-family:monospace;">{s_present}</div>
                <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);
                             text-transform:uppercase;letter-spacing:0.08em;">Present</div>
            </div>
            <div style="flex:1;min-width:70px;background:rgba(255,51,102,0.08);
                        border:1px solid rgba(255,51,102,0.2);border-radius:10px;
                        padding:12px;text-align:center;">
                <div style="font-size:1.4rem;font-weight:700;color:#ff3366;
                             font-family:monospace;">{s_absent}</div>
                <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);
                             text-transform:uppercase;letter-spacing:0.08em;">Absent</div>
            </div>
            <div style="flex:1;min-width:70px;background:rgba(255,170,0,0.08);
                        border:1px solid rgba(255,170,0,0.2);border-radius:10px;
                        padding:12px;text-align:center;">
                <div style="font-size:1.4rem;font-weight:700;color:#ffaa00;
                             font-family:monospace;">{s_late}</div>
                <div style="font-size:0.7rem;color:rgba(180,210,240,0.5);
                             text-transform:uppercase;letter-spacing:0.08em;">Late</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    neon_divider()

    # ── SESSION LOG ────────────────────────────────────────
    section_header("SESSION LOG", "Students marked in this session", "📋")

    if st.session_state.voice_session:
        import pandas as pd
        log_rows = []
        for sid, sstatus in st.session_state.voice_session.items():
            for s in students:
                if s.id == sid:
                    log_rows.append({
                        "Name": s.name,
                        "Roll": s.roll_number,
                        "Section": s.section,
                        "Status": sstatus,
                        "Method": "Voice"
                    })
        if log_rows:
            log_df = pd.DataFrame(log_rows)
            st.dataframe(log_df, use_container_width=True, hide_index=True)

        if st.button("🗑️ Clear Session", key="clear_session"):
            st.session_state.voice_session = {}
            st.session_state.last_detected = None
            st.session_state.voice_status = "ready"
            st.rerun()
    else:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">📋</div>
            <p>No students marked yet in this session</p>
        </div>
        """, unsafe_allow_html=True)
