"""
SQLAlchemy models and database migration for MyEduAgentOS
"""
import os
import random
from datetime import datetime, date, timedelta

from sqlalchemy import (
    create_engine, Column, Integer, String, Float, DateTime,
    Date, Text, ForeignKey, inspect
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "attendance.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ─────────────────────────────────────────────
# MODELS
# ─────────────────────────────────────────────

class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    roll_number = Column(String(30), unique=True, nullable=False)
    section = Column(String(10), nullable=False, default="A")
    parent_email = Column(String(200), default="")
    phone = Column(String(20), default="")
    created_at = Column(DateTime, default=datetime.utcnow)

    attendances = relationship("Attendance", back_populates="student", cascade="all, delete-orphan")
    warning_letters = relationship("WarningLetter", back_populates="student", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="student", cascade="all, delete-orphan")
    risk_analyses = relationship("RiskAnalysis", back_populates="student", cascade="all, delete-orphan")


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    date = Column(Date, nullable=False)
    status = Column(String(20), nullable=False, default="Present")  # Present / Absent / Late
    method = Column(String(30), default="manual")   # manual / voice / upload
    confidence = Column(Float, default=1.0)          # 0.0 – 1.0 for voice recognition
    notes = Column(Text, default="")

    student = relationship("Student", back_populates="attendances")


class WarningLetter(Base):
    __tablename__ = "warning_letters"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    letter_type = Column(String(50), default="attendance_warning")
    content = Column(Text, nullable=False)
    sent_date = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="draft")     # draft / sent

    student = relationship("Student", back_populates="warning_letters")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    type = Column(String(20), nullable=False)         # email / whatsapp / sms
    message = Column(Text, nullable=False)
    sent_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="sent")       # sent / failed / pending

    student = relationship("Student", back_populates="notifications")


class RiskAnalysis(Base):
    __tablename__ = "risk_analyses"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    risk_score = Column(Float, nullable=False, default=0.0)   # 0 – 100
    risk_level = Column(String(10), nullable=False, default="Low")  # High / Medium / Low
    analysis_date = Column(DateTime, default=datetime.utcnow)
    ai_suggestion = Column(Text, default="")

    student = relationship("Student", back_populates="risk_analyses")


# ─────────────────────────────────────────────
# MIGRATION HELPERS
# ─────────────────────────────────────────────

def _add_column_if_missing(conn, table_name: str, column: Column):
    """Add a column to an existing table if it does not already exist."""
    col_name = column.key
    col_type = column.type.compile(engine.dialect)
    try:
        conn.execute(
            __import__("sqlalchemy").text(
                f"ALTER TABLE {table_name} ADD COLUMN {col_name} {col_type}"
            )
        )
    except Exception:
        pass  # Column already exists


def _run_migrations():
    """Add any new columns introduced after initial creation."""
    new_columns = {
        "students": [
            Column("phone", String(20), default=""),
            Column("created_at", DateTime, default=datetime.utcnow),
        ],
        "attendance": [
            Column("method", String(30), default="manual"),
            Column("confidence", Float, default=1.0),
            Column("notes", Text, default=""),
        ],
        "warning_letters": [
            Column("letter_type", String(50), default="attendance_warning"),
            Column("status", String(20), default="draft"),
        ],
        "notifications": [
            Column("type", String(20), default="email"),
            Column("status", String(20), default="sent"),
        ],
        "risk_analyses": [
            Column("risk_score", Float, default=0.0),
            Column("risk_level", String(10), default="Low"),
            Column("ai_suggestion", Text, default=""),
        ],
    }
    with engine.connect() as conn:
        inspector = inspect(engine)
        for table_name, columns in new_columns.items():
            try:
                existing = {c["name"] for c in inspector.get_columns(table_name)}
                for col in columns:
                    if col.key not in existing:
                        _add_column_if_missing(conn, table_name, col)
                conn.commit()
            except Exception:
                pass


# ─────────────────────────────────────────────
# DEMO DATA SEED
# ─────────────────────────────────────────────

DEMO_STUDENTS = [
    ("Aarav Sharma",     "CS2401", "A", "parent1@example.com", "9876543210"),
    ("Priya Nair",       "CS2402", "A", "parent2@example.com", "9876543211"),
    ("Rohan Mehta",      "CS2403", "A", "parent3@example.com", "9876543212"),
    ("Ananya Iyer",      "CS2404", "B", "parent4@example.com", "9876543213"),
    ("Karthik Reddy",    "CS2405", "B", "parent5@example.com", "9876543214"),
    ("Sneha Gupta",      "CS2406", "B", "parent6@example.com", "9876543215"),
    ("Vikram Singh",     "CS2407", "C", "parent7@example.com", "9876543216"),
    ("Divya Pillai",     "CS2408", "C", "parent8@example.com", "9876543217"),
    ("Arjun Bose",       "CS2409", "C", "parent9@example.com", "9876543218"),
    ("Meera Krishnan",   "CS2410", "A", "parent10@example.com", "9876543219"),
]


def _seed_demo_data():
    """Insert 10 demo students and 30 days of attendance if tables are empty."""
    db = SessionLocal()
    try:
        if db.query(Student).count() > 0:
            return  # Already seeded

        # Insert students
        students = []
        for name, roll, sec, email, phone in DEMO_STUDENTS:
            s = Student(name=name, roll_number=roll, section=sec,
                        parent_email=email, phone=phone)
            db.add(s)
            students.append(s)
        db.flush()

        # Generate 30 days of attendance
        today = date.today()
        statuses = ["Present", "Present", "Present", "Present", "Absent", "Late"]
        # Make some students have lower attendance (risky)
        risk_overrides = {0: 0.5, 4: 0.45, 7: 0.55}  # indices with lower attendance probability

        for student_idx, student in enumerate(students):
            present_prob = risk_overrides.get(student_idx, 0.82)
            for i in range(30, -1, -1):
                att_date = today - timedelta(days=i)
                if att_date.weekday() >= 5:   # skip weekends
                    continue
                r = random.random()
                if r < present_prob:
                    status = "Present"
                elif r < present_prob + 0.08:
                    status = "Late"
                else:
                    status = "Absent"
                att = Attendance(
                    student_id=student.id,
                    date=att_date,
                    status=status,
                    method="demo"
                )
                db.add(att)

        db.commit()
    except Exception as e:
        db.rollback()
        print(f"[seed] Error: {e}")
    finally:
        db.close()


# ─────────────────────────────────────────────
# PUBLIC INIT
# ─────────────────────────────────────────────

def init_db():
    """Create tables, run migrations, and seed demo data."""
    Base.metadata.create_all(bind=engine)
    _run_migrations()
    _seed_demo_data()
