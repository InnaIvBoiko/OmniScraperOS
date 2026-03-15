"""
app/models/database.py
-----------------------
SQLAlchemy ORM models for the three core entities:
  - Job      : job listings fetched or saved by the user
  - Note     : free-form notes, optionally linked to a Job
  - Todo     : task list items with 4-level priority
"""

import enum
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Enum as SQLEnum,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.core.database import Base


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class JobStatus(str, enum.Enum):
    saved = "saved"
    applied = "applied"


class Priority(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


# ---------------------------------------------------------------------------
# Job Model
# ---------------------------------------------------------------------------

class Job(Base):
    """Represents a job listing, either fetched from SerpApi or added manually."""

    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False, index=True)
    company = Column(String(255), nullable=False)
    location = Column(String(255), nullable=True)
    salary_range = Column(String(100), nullable=True)
    post_date = Column(String(100), nullable=True)
    source_url = Column(Text, nullable=True)
    status = Column(SQLEnum(JobStatus), default=JobStatus.saved, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # One job can have many notes associated with it.
    notes = relationship("Note", back_populates="linked_job", cascade="all, delete-orphan")


# ---------------------------------------------------------------------------
# Note Model
# ---------------------------------------------------------------------------

class Note(Base):
    """Free-form note, optionally linked to a specific Job."""

    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=True)
    tags = Column(String(500), nullable=True)        # Comma-separated tag strings
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Optional FK — a note can exist independently of a job.
    linked_job_id = Column(Integer, ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True)
    linked_job = relationship("Job", back_populates="notes")


# ---------------------------------------------------------------------------
# Todo Model
# ---------------------------------------------------------------------------

class Todo(Base):
    """A task in the To-Do list with 4-level priority: low/medium/high/critical."""

    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    task = Column(Text, nullable=False)
    priority = Column(SQLEnum(Priority), default=Priority.medium, nullable=False)
    deadline = Column(DateTime, nullable=True)
    is_completed = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
