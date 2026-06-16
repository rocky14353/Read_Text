"""
app/models/pronunciation.py — Pronunciation score per word/session.
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class PronunciationScore(Base):
    """Word-level pronunciation analysis for a reading session."""
    __tablename__ = "pronunciation_scores"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("reading_sessions.id", ondelete="CASCADE"), nullable=False, index=True
    )
    word: Mapped[str] = mapped_column(String(200), nullable=False)
    expected_phoneme: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    spoken_phoneme: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    score: Mapped[float] = mapped_column(Float, default=0.0)  # 0.0-1.0
    # correct | skipped | wrong | repeated
    status: Mapped[str] = mapped_column(String(20), default="correct")
    position: Mapped[int] = mapped_column(default=0)  # word index in text

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    session: Mapped["ReadingSession"] = relationship(  # noqa: F821
        "ReadingSession", back_populates="pronunciation_scores"
    )
