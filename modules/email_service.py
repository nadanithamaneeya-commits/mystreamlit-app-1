"""
Email service for MyEduAgentOS — attendance alerts and warning letters
"""
import os
import smtplib
from datetime import date
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List, Tuple

EMAIL_SENDER = os.getenv("EMAIL_SENDER", "")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "")
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587


def is_email_configured() -> bool:
    return bool(EMAIL_SENDER and EMAIL_PASSWORD)


def build_email_html(
    student_name: str,
    roll: str,
    section: str,
    att_date: date,
    att_pct: float,
) -> str:
    """Return a styled HTML email body for absence alerts."""
    date_str = att_date.strftime("%B %d, %Y")
    pct_color = "#ff3366" if att_pct < 75 else ("#ffaa00" if att_pct < 85 else "#00ff88")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Attendance Alert</title>
</head>
<body style="margin:0;padding:0;background:#0a0e1a;font-family:Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#0a0e1a;padding:30px 0;">
    <tr>
      <td align="center">
        <table width="580" cellpadding="0" cellspacing="0"
               style="background:linear-gradient(135deg,#0d1b3e,#071428);
                      border:1px solid rgba(0,212,255,0.2);
                      border-radius:16px;overflow:hidden;">
          <!-- Header -->
          <tr>
            <td style="background:linear-gradient(135deg,#00d4ff22,#0066ff15);
                       padding:24px 32px;border-bottom:1px solid rgba(0,212,255,0.15);">
              <table width="100%">
                <tr>
                  <td>
                    <span style="font-size:24px;">🎓</span>
                    <span style="color:#00d4ff;font-size:16px;font-weight:700;
                                 letter-spacing:2px;margin-left:8px;
                                 font-family:monospace;">MyEduAgentOS</span>
                  </td>
                  <td align="right">
                    <span style="background:rgba(255,51,102,0.15);
                                 color:#ff3366;border:1px solid rgba(255,51,102,0.3);
                                 border-radius:20px;padding:4px 12px;
                                 font-size:11px;font-weight:700;letter-spacing:1px;">
                      ABSENCE ALERT
                    </span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- Body -->
          <tr>
            <td style="padding:32px;">
              <p style="color:#b4d2f0;font-size:15px;margin:0 0 8px;">Dear Parent/Guardian,</p>
              <p style="color:#e0f2ff;font-size:15px;margin:0 0 24px;line-height:1.6;">
                This is to inform you that your ward was marked
                <strong style="color:#ff3366;">Absent</strong> on
                <strong style="color:#00d4ff;">{date_str}</strong>.
              </p>

              <!-- Student Info Card -->
              <table width="100%" cellpadding="0" cellspacing="0"
                     style="background:rgba(0,0,0,0.3);
                            border:1px solid rgba(0,212,255,0.12);
                            border-radius:10px;margin-bottom:24px;">
                <tr>
                  <td style="padding:20px;">
                    <table width="100%">
                      <tr>
                        <td width="50%">
                          <p style="color:#7ab0d4;font-size:11px;
                                     text-transform:uppercase;letter-spacing:1.5px;margin:0 0 4px;">
                            Student Name</p>
                          <p style="color:#e0f2ff;font-size:16px;
                                     font-weight:600;margin:0;">{student_name}</p>
                        </td>
                        <td width="50%">
                          <p style="color:#7ab0d4;font-size:11px;
                                     text-transform:uppercase;letter-spacing:1.5px;margin:0 0 4px;">
                            Roll Number</p>
                          <p style="color:#00d4ff;font-size:16px;
                                     font-weight:600;margin:0;font-family:monospace;">{roll}</p>
                        </td>
                      </tr>
                      <tr>
                        <td width="50%" style="padding-top:16px;">
                          <p style="color:#7ab0d4;font-size:11px;
                                     text-transform:uppercase;letter-spacing:1.5px;margin:0 0 4px;">
                            Section</p>
                          <p style="color:#e0f2ff;font-size:16px;
                                     font-weight:600;margin:0;">{section}</p>
                        </td>
                        <td width="50%" style="padding-top:16px;">
                          <p style="color:#7ab0d4;font-size:11px;
                                     text-transform:uppercase;letter-spacing:1.5px;margin:0 0 4px;">
                            Attendance Rate</p>
                          <p style="color:{pct_color};font-size:16px;
                                     font-weight:700;margin:0;font-family:monospace;">{att_pct:.1f}%</p>
                        </td>
                      </tr>
                    </table>
                  </td>
                </tr>
              </table>

              <!-- Progress Bar -->
              <p style="color:#b4d2f0;font-size:13px;margin:0 0 6px;">
                Overall Attendance Progress
              </p>
              <table width="100%" cellpadding="0" cellspacing="0"
                     style="background:rgba(0,0,0,0.3);border-radius:20px;
                            height:10px;margin-bottom:8px;overflow:hidden;">
                <tr>
                  <td width="{int(att_pct)}%"
                      style="background:linear-gradient(90deg,{pct_color},{pct_color}88);
                             border-radius:20px;height:10px;"></td>
                  <td></td>
                </tr>
              </table>
              <p style="color:#7ab0d4;font-size:11px;text-align:right;margin:0 0 24px;">
                Minimum required: 75%
              </p>

              <!-- Warning -->
              {"<table width='100%' style='background:rgba(255,51,102,0.08);border:1px solid rgba(255,51,102,0.2);border-radius:8px;margin-bottom:20px;'><tr><td style='padding:14px;color:#ff9bae;font-size:13px;'>⚠️ <strong>Warning:</strong> Attendance is below the required 75% threshold. Please ensure regular attendance to avoid academic consequences.</td></tr></table>" if att_pct < 75 else ""}

              <p style="color:#b4d2f0;font-size:14px;line-height:1.6;margin:0 0 24px;">
                If this absence was due to an emergency, please provide a valid reason to the
                class teacher. For medical absences, kindly submit the doctor's certificate
                within 3 working days.
              </p>

              <p style="color:#b4d2f0;font-size:14px;line-height:1.6;margin:0;">
                Regards,<br>
                <strong style="color:#00d4ff;">MyEduAgentOS Attendance System</strong>
              </p>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="background:rgba(0,0,0,0.3);
                       border-top:1px solid rgba(0,212,255,0.08);
                       padding:16px 32px;text-align:center;">
              <p style="color:#4a7090;font-size:11px;margin:0;letter-spacing:0.5px;">
                This is an automated message from MyEduAgentOS.
                Please do not reply to this email directly.
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def _send_email(to_address: str, subject: str, html_body: str) -> bool:
    """Send an email via Gmail SMTP. Returns True on success."""
    if not is_email_configured():
        return False
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = EMAIL_SENDER
        msg["To"] = to_address
        msg.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.login(EMAIL_SENDER, EMAIL_PASSWORD)
            server.sendmail(EMAIL_SENDER, to_address, msg.as_string())
        return True
    except Exception:
        return False


def send_absence_alerts(att_date: date, section: str = "All") -> Tuple[int, int, List[str]]:
    """
    Send absence emails to parents of students absent on att_date.
    Returns: (sent_count, skipped_count, error_list)
    """
    from modules.database import get_absent_students_today, get_student_att_pct
    from modules.database import save_notification

    absent_students = get_absent_students_today(section)
    sent = 0
    skipped = 0
    errors: List[str] = []

    for student in absent_students:
        if not student.parent_email:
            skipped += 1
            continue

        att_pct = get_student_att_pct(student.id)
        html_body = build_email_html(
            student.name, student.roll_number,
            student.section, att_date, att_pct
        )
        subject = f"Attendance Alert: {student.name} was Absent on {att_date.strftime('%b %d')}"
        success = _send_email(student.parent_email, subject, html_body)

        if success:
            sent += 1
            save_notification(
                student.id, "email",
                f"Absence alert sent for {att_date}", "sent"
            )
        else:
            errors.append(f"Failed to send to {student.name} ({student.parent_email})")

    return sent, skipped, errors


def send_warning_email(student, letter_content: str) -> bool:
    """Send a warning letter email to the student's parent."""
    if not student.parent_email:
        return False

    att_pct = 0.0
    try:
        from modules.database import get_student_att_pct
        att_pct = get_student_att_pct(student.id)
    except Exception:
        pass

    html_body = f"""<!DOCTYPE html>
<html><head><meta charset="UTF-8"></head>
<body style="background:#0a0e1a;font-family:Arial,sans-serif;padding:30px;">
  <table width="580" cellpadding="0" cellspacing="0"
         style="margin:auto;background:#0d1b3e;
                border:1px solid rgba(0,212,255,0.2);
                border-radius:16px;overflow:hidden;">
    <tr>
      <td style="background:linear-gradient(135deg,#00d4ff22,#0066ff15);
                 padding:20px 32px;border-bottom:1px solid rgba(0,212,255,0.1);">
        <span style="color:#00d4ff;font-size:16px;font-weight:700;
                     letter-spacing:2px;font-family:monospace;">🎓 MyEduAgentOS</span>
        <span style="float:right;background:rgba(255,170,0,0.15);
                     color:#ffaa00;border:1px solid rgba(255,170,0,0.3);
                     border-radius:20px;padding:3px 10px;font-size:11px;
                     font-weight:700;">WARNING LETTER</span>
      </td>
    </tr>
    <tr>
      <td style="padding:28px;">
        <pre style="color:#c5dff0;font-family:Arial,sans-serif;
                    font-size:13px;line-height:1.8;white-space:pre-wrap;
                    margin:0;">{letter_content}</pre>
      </td>
    </tr>
    <tr>
      <td style="background:rgba(0,0,0,0.2);border-top:1px solid rgba(0,212,255,0.05);
                 padding:12px 32px;text-align:center;">
        <p style="color:#4a7090;font-size:11px;margin:0;">
          Automated communication from MyEduAgentOS
        </p>
      </td>
    </tr>
  </table>
</body></html>"""

    subject = f"IMPORTANT: Attendance Warning — {student.name}"
    return _send_email(student.parent_email, subject, html_body)


def send_custom_email(to_address: str, subject: str, body_text: str) -> bool:
    """Send a plain text/HTML custom email."""
    html = f"""<html><body style="background:#0a0e1a;color:#c5dff0;
               font-family:Arial;padding:24px;line-height:1.7;">
    <pre style="white-space:pre-wrap;">{body_text}</pre>
    </body></html>"""
    return _send_email(to_address, subject, html)
