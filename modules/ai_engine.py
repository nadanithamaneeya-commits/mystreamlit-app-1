"""
Gemini AI functions for MyEduAgentOS
"""
import os
import warnings
from typing import Optional
import pandas as pd

# Suppress deprecation warnings from google-generativeai
warnings.filterwarnings("ignore", category=FutureWarning, module="google")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

try:
    import google.generativeai as genai
    if GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)
    GENAI_AVAILABLE = True
except ImportError:
    GENAI_AVAILABLE = False

MODEL_NAME = "gemini-1.5-flash"


def _get_model():
    if not GENAI_AVAILABLE:
        return None
    if not GEMINI_API_KEY:
        return None
    try:
        return genai.GenerativeModel(MODEL_NAME)
    except Exception:
        return None


def _safe_generate(prompt: str, fallback: str = "") -> str:
    model = _get_model()
    if model is None:
        return fallback
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return fallback or f"[AI unavailable: {str(e)[:80]}]"


# ─────────────────────────────────────────────
# GENERATE AI INSIGHTS FROM ATTENDANCE DATA
# ─────────────────────────────────────────────

def generate_ai_insights(attendance_df: pd.DataFrame) -> str:
    """Analyze attendance DataFrame and return markdown insights."""
    if attendance_df is None or attendance_df.empty:
        return """
- No attendance data available for the selected period.
- Add students and record attendance to see AI-powered insights.
- Use the Voice Attendance or Upload page to get started.
"""
    fallback = """
- **Overall Trend:** Attendance data has been recorded for the period.
- **Action Recommended:** Review students with attendance below 75% immediately.
- **Pattern Note:** Monday and Friday typically show higher absenteeism — consider engagement strategies.
- **Insight:** Consistent late arrivals may indicate transportation or motivational issues.
"""
    try:
        status_counts = attendance_df["Status"].value_counts().to_dict()
        total = len(attendance_df)
        present = status_counts.get("Present", 0)
        absent = status_counts.get("Absent", 0)
        late = status_counts.get("Late", 0)
        pct = round((present + late) / total * 100, 1) if total > 0 else 0
        sections = attendance_df["Section"].unique().tolist() if "Section" in attendance_df.columns else []

        prompt = f"""You are an educational AI analyst. Analyze the following attendance data and provide exactly 4 concise bullet-point insights for a school administrator dashboard.

Attendance Summary:
- Total Records: {total}
- Present: {present} ({round(present/total*100,1) if total>0 else 0}%)
- Absent: {absent} ({round(absent/total*100,1) if total>0 else 0}%)
- Late: {late} ({round(late/total*100,1) if total>0 else 0}%)
- Overall Attendance Rate: {pct}%
- Sections: {', '.join(sections) if sections else 'N/A'}

Rules:
- Each insight starts with "- **"
- Be specific with numbers
- Include actionable recommendations
- Keep each bullet under 15 words
- Return ONLY the 4 bullet points, nothing else"""

        return _safe_generate(prompt, fallback)
    except Exception:
        return fallback


# ─────────────────────────────────────────────
# GENERATE WARNING LETTER
# ─────────────────────────────────────────────

def generate_warning_letter(
    student_name: str,
    roll: str,
    section: str,
    att_pct: float,
    absences: int
) -> str:
    """Generate a professional warning letter for low attendance."""
    fallback = f"""ATTENDANCE WARNING NOTICE

Date: {__import__('datetime').date.today().strftime('%B %d, %Y')}

To: The Parents/Guardians of {student_name}

Subject: Low Attendance Warning — Immediate Action Required

Dear Parent/Guardian,

This letter serves as a formal warning regarding the attendance record of your ward, {student_name} (Roll No: {roll}, Section: {section}).

Current Attendance Record:
- Attendance Percentage: {att_pct:.1f}%
- Total Absences: {absences} days
- Required Minimum: 75%

We are deeply concerned that {student_name}'s attendance has fallen below the mandatory minimum of 75%. This level of absenteeism poses a serious risk to academic performance and may affect eligibility for examinations.

We strongly urge you to:
1. Ensure regular and punctual attendance immediately
2. Meet with the class teacher to discuss any underlying issues
3. Submit medical certificates for all previous absences

Please note that continued absence may result in:
- Detention/withholding of examination admission
- Academic penalties as per institutional policy

We request you to meet the Principal at your earliest convenience to discuss this matter.

Yours sincerely,

Principal
Academic Institution
"""
    from datetime import date
    today = date.today().strftime('%B %d, %Y')

    prompt = f"""Write a professional, formal academic attendance warning letter for the following student.

Student Details:
- Name: {student_name}
- Roll Number: {roll}
- Section: {section}
- Current Attendance: {att_pct:.1f}%
- Number of Absences: {absences}
- Required Minimum Attendance: 75%
- Date: {today}

Requirements:
- Formal, professional tone
- Include current date
- Address to Parents/Guardians
- Clearly state attendance figures
- List consequences of continued absence
- Request a parent-teacher meeting
- Include signature block for Principal
- 200-250 words
- No placeholders — write complete text"""

    return _safe_generate(prompt, fallback)


# ─────────────────────────────────────────────
# ANALYZE RISK
# ─────────────────────────────────────────────

def analyze_risk(
    student_name: str,
    att_pct: float,
    absences: int,
    late_count: int
) -> dict:
    """Return AI risk analysis dict: {score, level, suggestion}"""
    # Basic score calculation
    score = max(0.0, min(100.0, (75.0 - att_pct) * 2 + absences * 1.5 + late_count * 0.5))
    if score >= 60:
        level = "High"
    elif score >= 30:
        level = "Medium"
    else:
        level = "Low"

    fallback_suggestion = (
        f"{student_name} has {att_pct:.1f}% attendance with {absences} absences. "
        f"{'Immediate intervention required.' if level == 'High' else 'Monitor closely and encourage attendance.'}"
    )

    prompt = f"""As an educational risk analyst, provide a brief (2-sentence) AI suggestion for this student:

Student: {student_name}
Attendance: {att_pct:.1f}%
Absences: {absences}
Late Arrivals: {late_count}
Risk Level: {level}

Write ONLY the 2-sentence suggestion. Be specific and actionable. No preamble."""

    suggestion = _safe_generate(prompt, fallback_suggestion)

    return {
        "score": round(score, 1),
        "level": level,
        "suggestion": suggestion,
    }


# ─────────────────────────────────────────────
# GENERAL ASSISTANT Q&A
# ─────────────────────────────────────────────

def ask_assistant(question: str, context: str = "") -> str:
    """General-purpose Q&A about attendance data."""
    fallback = "I'm sorry, the AI assistant is currently unavailable. Please check your Gemini API key configuration."

    system_ctx = """You are MyEduAgentOS, an intelligent attendance management assistant for educational institutions.
You help administrators analyze attendance, identify at-risk students, and improve engagement.
Be concise, helpful, and data-driven in your responses."""

    full_prompt = f"""{system_ctx}

Context:
{context if context else 'No specific data provided.'}

Question: {question}

Provide a helpful, concise answer (under 150 words)."""

    return _safe_generate(full_prompt, fallback)


# ─────────────────────────────────────────────
# SECTION-WISE INSIGHTS
# ─────────────────────────────────────────────

def generate_section_insights(section: str, present: int, absent: int, late: int) -> str:
    """Quick AI insight for a specific section."""
    total = present + absent + late
    pct = round((present + late) / total * 100, 1) if total > 0 else 0
    fallback = f"Section {section} has {pct}% attendance. {'Good performance.' if pct >= 80 else 'Needs improvement.'}"

    prompt = f"""One sentence AI insight for Section {section}: {present} present, {absent} absent, {late} late out of {total} total records ({pct}% rate). Be specific."""
    return _safe_generate(prompt, fallback)
