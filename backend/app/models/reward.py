"""
app/models/reward.py — Badges, stars, and streak records.
"""
import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Reward(Base):
    """A badge or achievement earned by a child."""
    __tablename__ = "rewards"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    child_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # Badge identifiers: first_lesson | streak_7 | words_100 | perfect_score | etc.
    badge_type: Mapped[str] = mapped_column(String(50), nullable=False)
    badge_name: Mapped[str] = mapped_column(String(100), nullable=False)
    badge_emoji: Mapped[str] = mapped_column(String(10), default="🏆")
    description: Mapped[str] = mapped_column(String(500), default="")
    xp_value: Mapped[int] = mapped_column(Integer, default=0)
    is_claimed: Mapped[bool] = mapped_column(Boolean, default=False)

    earned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    claimed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    child: Mapped["Child"] = relationship("Child", back_populates="rewards")  # noqa: F821


class StreakRecord(Base):
    """Daily streak tracking — one record per active day."""
    __tablename__ = "streak_records"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    child_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("children.id", ondelete="CASCADE"), nullable=False, index=True
    )
    streak_date: Mapped[date] = mapped_column(Date, nullable=False)
    sessions_count: Mapped[int] = mapped_column(Integer, default=1)
    xp_earned: Mapped[int] = mapped_column(Integer, default=0)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # Relationships
    child: Mapped["Child"] = relationship("Child", back_populates="streak_records")  # noqa: F821
