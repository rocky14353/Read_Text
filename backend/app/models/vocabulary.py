"""
app/models/vocabulary.py — Words saved by children.
"""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class VocabularyItem(Base):
    """A word that a child has encountered or saved for learning."""
    __tablename__ = "vocabulary_items"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    child_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True
    )
    word: Mapped[str] = mapped_column(String(200), nullable=False)
    language: Mapped[str] = mapped_column(String(10), nullable=False)  # en|hi|gu|te
    meaning: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    translation_en: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    transliteration: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    phonetic: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    times_seen: Mapped[int] = mapped_column(Integer, default=1)
    times_practiced: Mapped[int] = mapped_column(Integer, default=0)
    is_mastered: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    last_practiced_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    # Relationships
    child: Mapped["Child"] = relationship("Child", back_populates="vocabulary_items")  # noqa: F821
