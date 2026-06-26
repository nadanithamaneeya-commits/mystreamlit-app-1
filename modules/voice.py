"""
Voice recognition module for MyEduAgentOS
"""
from __future__ import annotations

import difflib
from typing import Optional, Tuple

# Optional imports — may not be available in all environments
try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False

try:
    import pyaudio
    PYAUDIO_AVAILABLE = True
except (ImportError, OSError):
    PYAUDIO_AVAILABLE = False

VOICE_AVAILABLE = SR_AVAILABLE and PYAUDIO_AVAILABLE


def check_voice_available() -> Tuple[bool, str]:
    """Return (available, reason_string)."""
    if not SR_AVAILABLE:
        return False, "SpeechRecognition library not installed. Run: pip install SpeechRecognition"
    if not PYAUDIO_AVAILABLE:
        return False, "PyAudio not installed or no audio device found. Run: pip install PyAudio"
    return True, "Voice recognition ready."


def recognize_voice(timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
    """
    Record audio from the microphone and return transcribed text.
    Returns None if recognition fails or hardware is unavailable.
    """
    if not VOICE_AVAILABLE:
        return None

    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 300
    recognizer.dynamic_energy_threshold = True
    recognizer.pause_threshold = 0.8

    try:
        with sr.Microphone() as source:
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )
        text = recognizer.recognize_google(audio, language="en-IN")
        return text.strip()
    except sr.WaitTimeoutError:
        return None
    except sr.UnknownValueError:
        return None
    except sr.RequestError:
        return None
    except Exception:
        return None


def parse_voice_input(text: str, students: list) -> Tuple[Optional[object], Optional[str]]:
    """
    Parse voice text to find a student name and attendance status.

    Returns (student_object_or_None, status_string_or_None)
    status: "Present" | "Absent" | "Late"
    """
    if not text:
        return None, None

    text_lower = text.lower().strip()

    # Detect status keywords
    status = None
    status_keywords = {
        "Present": ["present", "here", "yes", "attending", "attended"],
        "Absent":  ["absent", "not here", "missing", "away", "no", "not present"],
        "Late":    ["late", "tardy", "delay", "delayed", "came late"],
    }
    for s, keywords in status_keywords.items():
        for kw in keywords:
            if kw in text_lower:
                status = s
                break
        if status:
            break

    if status is None:
        status = "Present"  # default

    # Find best matching student name using difflib
    if not students:
        return None, status

    student_names = [s.name.lower() for s in students]

    # Try exact substring match first
    for i, name_lower in enumerate(student_names):
        parts = name_lower.split()
        for part in parts:
            if part in text_lower and len(part) >= 4:
                return students[i], status

    # Fuzzy match
    words = text_lower.split()
    best_score = 0.0
    best_student = None

    for i, name_lower in enumerate(student_names):
        # Score against full name
        score = difflib.SequenceMatcher(None, text_lower, name_lower).ratio()
        if score > best_score:
            best_score = score
            best_student = students[i]

        # Score against individual words in voice input
        for word in words:
            if len(word) < 3:
                continue
            for name_part in name_lower.split():
                part_score = difflib.SequenceMatcher(None, word, name_part).ratio()
                if part_score > best_score:
                    best_score = part_score
                    best_student = students[i]

    # Only accept match if confidence is above threshold
    if best_score >= 0.6 and best_student is not None:
        return best_student, status

    return None, status


def get_confidence_score(text: str, student_name: str) -> float:
    """Return matching confidence score between voice text and student name."""
    if not text or not student_name:
        return 0.0
    score = difflib.SequenceMatcher(
        None, text.lower(), student_name.lower()
    ).ratio()
    # Also check partial word matches
    words = text.lower().split()
    name_parts = student_name.lower().split()
    for word in words:
        for part in name_parts:
            partial = difflib.SequenceMatcher(None, word, part).ratio()
            if partial > score:
                score = partial
    return round(min(score, 1.0), 2)
