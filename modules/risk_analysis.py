"""
Risk scoring and analysis for MyEduAgentOS
"""
from __future__ import annotations

from typing import List, Dict

from modules.database import (
    get_students, get_student_att_pct, get_student_absences,
    get_student_late_count
)


# Color + emoji thresholds
_THRESHOLDS = [
    (60.0, "High",   "#ff3366", "🔴"),
    (30.0, "Medium", "#ffaa00", "🟡"),
    (0.0,  "Low",    "#00ff88", "🟢"),
]


def calculate_risk_score(
    att_pct: float,
    consecutive_absences: int,
    late_count: int
) -> Dict:
    """
    Compute a risk score (0–100) based on attendance metrics.
    Higher score = higher risk.

    Formula:
    - Base risk from low attendance: max(0, (75 - att_pct) * 1.5)
    - Penalty for consecutive absences: consecutive * 4
    - Penalty for repeated late: late_count * 0.8
    - Capped at 100
    """
    base = max(0.0, (75.0 - att_pct) * 1.5)
    consec_penalty = consecutive_absences * 4.0
    late_penalty = late_count * 0.8
    score = min(100.0, base + consec_penalty + late_penalty)

    for threshold, level, color, emoji in _THRESHOLDS:
        if score >= threshold:
            return {
                "score": round(score, 1),
                "level": level,
                "color": color,
                "emoji": emoji,
            }

    return {"score": 0.0, "level": "Low", "color": "#00ff88", "emoji": "🟢"}


def _get_consecutive_absences(student_id: int) -> int:
    """Count how many consecutive absences the student has had recently."""
    from database.schema import SessionLocal, Attendance
    from datetime import date, timedelta

    db = SessionLocal()
    try:
        today = date.today()
        consecutive = 0
        for i in range(1, 31):
            d = today - timedelta(days=i)
            if d.weekday() >= 5:
                continue
            record = (
                db.query(Attendance)
                .filter(Attendance.student_id == student_id, Attendance.date == d)
                .first()
            )
            if record and record.status == "Absent":
                consecutive += 1
            else:
                break
        return consecutive
    finally:
        db.close()


def get_all_student_risks(section: str = "All") -> List[Dict]:
    """
    Return list of dicts for all students with their risk data.
    Each dict: {student, att_pct, absences, late_count, consecutive, risk}
    """
    students = get_students(section if section != "All" else None)
    results = []

    for student in students:
        att_pct = get_student_att_pct(student.id)
        absences = get_student_absences(student.id)
        late_count = get_student_late_count(student.id)
        consecutive = _get_consecutive_absences(student.id)

        risk = calculate_risk_score(att_pct, consecutive, late_count)

        results.append({
            "student": student,
            "att_pct": att_pct,
            "absences": absences,
            "late_count": late_count,
            "consecutive": consecutive,
            "risk": risk,
        })

    # Sort by risk score descending
    results.sort(key=lambda x: x["risk"]["score"], reverse=True)
    return results


def summarize_risks(risk_data: List[Dict]) -> Dict:
    """Return counts by level."""
    high = sum(1 for r in risk_data if r["risk"]["level"] == "High")
    medium = sum(1 for r in risk_data if r["risk"]["level"] == "Medium")
    low = sum(1 for r in risk_data if r["risk"]["level"] == "Low")
    return {"high": high, "medium": medium, "low": low, "total": len(risk_data)}
