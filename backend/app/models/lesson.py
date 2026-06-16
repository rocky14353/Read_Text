"""
app/models/lesson.py — Reading session + exercise ORM models.
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class ReadingSession(Base):
    """A single reading session where a child practices reading a text."""
    __tablename__ = "reading_sessions"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    child_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Source: upload | camera | manual | paste | daily
    source_type: Mapped[str] = mapped_column(String(20), nullable=False)
    language: Mapped[str] = mapped_column(String(10), nullable=False)  # en|hi|gu|te
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    image_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Results
    spoken_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    accuracy_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    words_correct: Mapped[int] = mapped_column(Integer, default=0)
    words_total: Mapped[int] = mapped_column(Integer, default=0)
    stars_earned: Mapped[int] = mapped_column(Integer, default=0)  # 1-3
    xp_earned: Mapped[int] = mapped_column(Integer, default=0)
    duration_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    status: Mapped[str] = mapped_column(String(20), default="pending")  # pending|completed|abandoned

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    child: Mapped["Child"] = relationship("Child", back_populates="sessions")  # noqa: F821
    pronunciation_scores: Mapped[list["PronunciationScore"]] = relationship(  # noqa: F821
        "PronunciationScore", back_populates="session", cascade="all, delete-orphan"
    )


class DailyLesson(Base):
    """Auto-generated daily lesson for a child."""
    __tablename__ = "daily_lessons"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    child_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True
    )
    lesson_date: Mapped[str] = mapped_column(String(10), nullable=False)  # YYYY-MM-DD
    language: Mapped[str] = mapped_column(String(10), nullable=False)
    # JSON-encoded lesson content
    content: Mapped[str] = mapped_column(Text, nullable=False)
    difficulty: Mapped[str] = mapped_column(String(20), default="beginner")  # beginner|medium|hard
    is_completed: Mapped[bool] = mapped_column(default=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    xp_earned: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
