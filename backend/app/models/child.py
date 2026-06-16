"""
app/models/child.py — Child profile ORM model.
"""
import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Child(Base):
    __tablename__ = "children"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    parent_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    age: Mapped[int] = mapped_column(Integer, nullable=False)
    # Preferred language: en | hi | gu | te
    preferred_language: Mapped[str] = mapped_column(String(10), default="en")
    avatar_emoji: Mapped[str] = mapped_column(String(10), default="🧒")
    level: Mapped[int] = mapped_column(Integer, default=1)
    total_xp: Mapped[int] = mapped_column(Integer, default=0)
    current_streak: Mapped[int] = mapped_column(Integer, default=0)
    longest_streak: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    # Relationships
    parent: Mapped["User"] = relationship("User", back_populates="children")  # noqa: F821
    sessions: Mapped[list["ReadingSession"]] = relationship(  # noqa: F821
        "ReadingSession", back_populates="child", cascade="all, delete-orphan"
    )
    vocabulary_items: Mapped[list["VocabularyItem"]] = relationship(  # noqa: F821
        "VocabularyItem", back_populates="child", cascade="all, delete-orphan"
    )
    rewards: Mapped[list["Reward"]] = relationship(  # noqa: F821
        "Reward", back_populates="child", cascade="all, delete-orphan"
    )
    streak_records: Mapped[list["StreakRecord"]] = relationship(  # noqa: F821
        "StreakRecord", back_populates="child", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Child {self.name} (age {self.age})>"
