"""
All database CRUD helpers for MyEduAgentOS
"""
from __future__ import annotations

import os
from datetime import date, datetime, timedelta
from typing import List, Optional, Tuple

import pandas as pd
from sqlalchemy import func, and_

from database.schema import (
    SessionLocal, Student, Attendance, WarningLetter,
    Notification, RiskAnalysis
)


# ─────────────────────────────────────────────
# HELPER
# ─────────────────────────────────────────────

def _db():
    return SessionLocal()


# ─────────────────────────────────────────────
# STUDENTS
# ─────────────────────────────────────────────

def get_students(section: Optional[str] = None) -> List[Student]:
    db = _db()
    try:
        q = db.query(Student)
        if section and section != "All":
            q = q.filter(Student.section == section)
        return q.order_by(Student.name).all()
    finally:
        db.close()


def get_sections() -> List[str]:
    db = _db()
    try:
        rows = db.query(Student.section).distinct().all()
        return sorted([r[0] for r in rows])
    finally:
        db.close()


def add_student(name: str, roll_number: str, section: str,
                parent_email: str = "", phone: str = "") -> None:
    db = _db()
    try:
        s = Student(name=name, roll_number=roll_number, section=section,
                    parent_email=parent_email, phone=phone)
        db.add(s)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def delete_student(student_id: int) -> None:
    db = _db()
    try:
        s = db.query(Student).filter(Student.id == student_id).first()
        if s:
            db.delete(s)
            db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def update_parent_email(student_id: int, email: str) -> None:
    db = _db()
    try:
        s = db.query(Student).filter(Student.id == student_id).first()
        if s:
            s.parent_email = email
            db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


# ─────────────────────────────────────────────
# ATTENDANCE
# ─────────────────────────────────────────────

def get_attendance_df(
    start_date: date,
    end_date: date,
    section: str = "All"
) -> pd.DataFrame:
    db = _db()
    try:
        q = (
            db.query(
                Student.name,
                Student.roll_number,
                Student.section,
                Attendance.date,
                Attendance.status,
                Attendance.method,
            )
            .join(Attendance, Student.id == Attendance.student_id)
            .filter(Attendance.date >= start_date, Attendance.date <= end_date)
        )
        if section and section != "All":
            q = q.filter(Student.section == section)
        rows = q.order_by(Attendance.date.desc(), Student.name).all()
        if not rows:
            return pd.DataFrame(
                columns=["Name", "Roll Number", "Section", "Date", "Status", "Method"]
            )
        df = pd.DataFrame(rows, columns=["Name", "Roll Number", "Section", "Date", "Status", "Method"])
        df["Date"] = pd.to_datetime(df["Date"])
        return df
    finally:
        db.close()


def save_attendance(records: dict, att_date: date) -> None:
    """
    records = {student_id: status, ...}
    status one of: Present / Absent / Late
    """
    db = _db()
    try:
        for student_id, status in records.items():
            existing = (
                db.query(Attendance)
                .filter(Attendance.student_id == student_id, Attendance.date == att_date)
                .first()
            )
            if existing:
                existing.status = status
                existing.method = "manual"
            else:
                att = Attendance(
                    student_id=int(student_id),
                    date=att_date,
                    status=status,
                    method="manual"
                )
                db.add(att)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_today_summary() -> dict:
    db = _db()
    try:
        today = date.today()
        total_students = db.query(Student).count()
        records = (
            db.query(Attendance.status, func.count(Attendance.id))
            .filter(Attendance.date == today)
            .group_by(Attendance.status)
            .all()
        )
        counts = {r[0]: r[1] for r in records}
        present = counts.get("Present", 0)
        absent = counts.get("Absent", 0)
        late = counts.get("Late", 0)
        marked = present + absent + late
        pct = round((present + late) / total_students * 100, 1) if total_students > 0 else 0.0
        return {
            "total": total_students,
            "present": present,
            "absent": absent,
            "late": late,
            "marked": marked,
            "pct": pct,
        }
    finally:
        db.close()


def get_risk_students(threshold: float = 75.0) -> List[Tuple[Student, float]]:
    """Return (student, attendance_pct) for students below threshold."""
    db = _db()
    try:
        students = db.query(Student).all()
        result = []
        for student in students:
            total = db.query(Attendance).filter(Attendance.student_id == student.id).count()
            if total == 0:
                continue
            present = (
                db.query(Attendance)
                .filter(
                    Attendance.student_id == student.id,
                    Attendance.status.in_(["Present", "Late"])
                )
                .count()
            )
            pct = round(present / total * 100, 1)
            if pct < threshold:
                result.append((student, pct))
        result.sort(key=lambda x: x[1])
        return result
    finally:
        db.close()


def get_weekly_data() -> pd.DataFrame:
    """Return last 7 working days attendance counts."""
    db = _db()
    try:
        today = date.today()
        rows = []
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            if d.weekday() >= 5:
                continue
            present = (
                db.query(Attendance)
                .filter(Attendance.date == d, Attendance.status == "Present")
                .count()
            )
            absent = (
                db.query(Attendance)
                .filter(Attendance.date == d, Attendance.status == "Absent")
                .count()
            )
            late = (
                db.query(Attendance)
                .filter(Attendance.date == d, Attendance.status == "Late")
                .count()
            )
            rows.append({"date": d, "present": present, "absent": absent, "late": late})
        if not rows:
            return pd.DataFrame(columns=["date", "present", "absent", "late"])
        return pd.DataFrame(rows)
    finally:
        db.close()


def get_student_attendance_pct() -> pd.DataFrame:
    """Return per-student attendance percentages."""
    db = _db()
    try:
        students = db.query(Student).all()
        rows = []
        for s in students:
            total = db.query(Attendance).filter(Attendance.student_id == s.id).count()
            if total == 0:
                pct = 0.0
            else:
                present = (
                    db.query(Attendance)
                    .filter(
                        Attendance.student_id == s.id,
                        Attendance.status.in_(["Present", "Late"])
                    )
                    .count()
                )
                pct = round(present / total * 100, 1)
            rows.append({"name": s.name, "roll": s.roll_number, "section": s.section, "pct": pct})
        return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["name", "roll", "section", "pct"])
    finally:
        db.close()


def get_student_detail(student_id: int) -> Optional[Student]:
    db = _db()
    try:
        return db.query(Student).filter(Student.id == student_id).first()
    finally:
        db.close()


def get_student_absences(student_id: int) -> int:
    db = _db()
    try:
        return (
            db.query(Attendance)
            .filter(Attendance.student_id == student_id, Attendance.status == "Absent")
            .count()
        )
    finally:
        db.close()


def get_student_late_count(student_id: int) -> int:
    db = _db()
    try:
        return (
            db.query(Attendance)
            .filter(Attendance.student_id == student_id, Attendance.status == "Late")
            .count()
        )
    finally:
        db.close()


def get_student_att_pct(student_id: int) -> float:
    db = _db()
    try:
        total = db.query(Attendance).filter(Attendance.student_id == student_id).count()
        if total == 0:
            return 100.0
        present = (
            db.query(Attendance)
            .filter(
                Attendance.student_id == student_id,
                Attendance.status.in_(["Present", "Late"])
            )
            .count()
        )
        return round(present / total * 100, 1)
    finally:
        db.close()


# ─────────────────────────────────────────────
# WARNING LETTERS
# ─────────────────────────────────────────────

def save_warning_letter(student_id: int, letter_type: str, content: str) -> None:
    db = _db()
    try:
        letter = WarningLetter(student_id=student_id, letter_type=letter_type,
                               content=content, status="draft")
        db.add(letter)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_warning_letters() -> List[WarningLetter]:
    db = _db()
    try:
        return (
            db.query(WarningLetter)
            .order_by(WarningLetter.sent_date.desc())
            .all()
        )
    finally:
        db.close()


def mark_letter_sent(letter_id: int) -> None:
    db = _db()
    try:
        letter = db.query(WarningLetter).filter(WarningLetter.id == letter_id).first()
        if letter:
            letter.status = "sent"
            db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


# ─────────────────────────────────────────────
# NOTIFICATIONS
# ─────────────────────────────────────────────

def save_notification(student_id: int, notif_type: str, message: str,
                      status: str = "sent") -> None:
    db = _db()
    try:
        n = Notification(student_id=student_id, type=notif_type,
                         message=message, status=status)
        db.add(n)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_recent_notifications(limit: int = 20) -> List[Notification]:
    db = _db()
    try:
        return (
            db.query(Notification)
            .order_by(Notification.sent_at.desc())
            .limit(limit)
            .all()
        )
    finally:
        db.close()


# ─────────────────────────────────────────────
# ACTIVITY FEED
# ─────────────────────────────────────────────

def get_recent_activities(limit: int = 10) -> List[dict]:
    """Aggregate recent attendance + notification events."""
    db = _db()
    try:
        activities = []

        # Recent attendance records
        att_rows = (
            db.query(Attendance, Student)
            .join(Student, Attendance.student_id == Student.id)
            .order_by(Attendance.id.desc())
            .limit(limit)
            .all()
        )
        for att, stu in att_rows:
            icon = "✅" if att.status == "Present" else ("⚠️" if att.status == "Late" else "❌")
            activities.append({
                "icon": icon,
                "text": f"{stu.name} marked {att.status} on {att.date}",
                "time": str(att.date),
                "type": "attendance",
            })

        # Recent notifications
        notif_rows = (
            db.query(Notification, Student)
            .join(Student, Notification.student_id == Student.id)
            .order_by(Notification.sent_at.desc())
            .limit(limit // 2)
            .all()
        )
        for notif, stu in notif_rows:
            activities.append({
                "icon": "📧",
                "text": f"Email sent to {stu.name}'s parent",
                "time": notif.sent_at.strftime("%Y-%m-%d %H:%M"),
                "type": "notification",
            })

        # Sort by combined and return top N
        activities = activities[:limit]
        return activities
    finally:
        db.close()


# ─────────────────────────────────────────────
# RISK ANALYSIS
# ─────────────────────────────────────────────

def save_risk_analysis(student_id: int, score: float, level: str,
                       suggestion: str = "") -> None:
    db = _db()
    try:
        ra = RiskAnalysis(
            student_id=student_id,
            risk_score=score,
            risk_level=level,
            ai_suggestion=suggestion
        )
        db.add(ra)
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def get_risk_analyses() -> List[RiskAnalysis]:
    db = _db()
    try:
        return (
            db.query(RiskAnalysis)
            .order_by(RiskAnalysis.analysis_date.desc())
            .all()
        )
    finally:
        db.close()


def get_latest_risk_for_student(student_id: int) -> Optional[RiskAnalysis]:
    db = _db()
    try:
        return (
            db.query(RiskAnalysis)
            .filter(RiskAnalysis.student_id == student_id)
            .order_by(RiskAnalysis.analysis_date.desc())
            .first()
        )
    finally:
        db.close()


# ─────────────────────────────────────────────
# ANALYTICS
# ─────────────────────────────────────────────

def get_monthly_data(months: int = 3) -> pd.DataFrame:
    """Return daily present counts for the past N months."""
    db = _db()
    try:
        end = date.today()
        start = end - timedelta(days=months * 30)
        rows = (
            db.query(Attendance.date, Attendance.status, func.count(Attendance.id))
            .filter(Attendance.date >= start, Attendance.date <= end)
            .group_by(Attendance.date, Attendance.status)
            .all()
        )
        if not rows:
            return pd.DataFrame(columns=["date", "status", "count"])
        df = pd.DataFrame(rows, columns=["date", "status", "count"])
        df["date"] = pd.to_datetime(df["date"])
        return df
    finally:
        db.close()


def get_section_comparison() -> pd.DataFrame:
    """Return attendance stats by section."""
    db = _db()
    try:
        students = db.query(Student).all()
        result = {}
        for s in students:
            sec = s.section
            if sec not in result:
                result[sec] = {"present": 0, "absent": 0, "late": 0}
            for status in ["Present", "Absent", "Late"]:
                cnt = (
                    db.query(Attendance)
                    .filter(Attendance.student_id == s.id, Attendance.status == status)
                    .count()
                )
                result[sec][status.lower()] += cnt
        rows = [{"section": k, **v} for k, v in result.items()]
        return pd.DataFrame(rows) if rows else pd.DataFrame(columns=["section", "present", "absent", "late"])
    finally:
        db.close()


def get_absent_students_today(section: str = "All") -> List[Student]:
    """Return students absent today."""
    db = _db()
    today = date.today()
    try:
        q = (
            db.query(Student)
            .join(Attendance, Student.id == Attendance.student_id)
            .filter(Attendance.date == today, Attendance.status == "Absent")
        )
        if section and section != "All":
            q = q.filter(Student.section == section)
        return q.all()
    finally:
        db.close()


def get_weekly_avg() -> float:
    """Return average attendance percentage over last 7 working days."""
    df = get_weekly_data()
    if df.empty:
        return 0.0
    df["total"] = df["present"] + df["absent"] + df["late"]
    df = df[df["total"] > 0]
    if df.empty:
        return 0.0
    df["pct"] = (df["present"] + df["late"]) / df["total"] * 100
    return round(df["pct"].mean(), 1)
