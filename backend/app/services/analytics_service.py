"""
app/services/analytics_service.py — Aggregate reading analytics for parent dashboard.
"""
from datetime import date, datetime, timedelta

from sqlalchemy import distinct, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.child import Child
from app.models.lesson import ReadingSession
from app.models.reward import Reward, StreakRecord
from app.models.vocabulary import VocabularyItem


async def get_child_analytics(child: Child, db: AsyncSession, days: int = 30) -> dict:
    """Compile comprehensive analytics for a child over the last N days."""
    cutoff = datetime.now() - timedelta(days=days)

    # Total sessions and accuracy
    result = await db.execute(
        select(
            func.count(ReadingSession.id),
            func.avg(ReadingSession.accuracy_score),
            func.sum(ReadingSession.duration_seconds),
        ).where(
            ReadingSession.child_id == child.id,
            ReadingSession.status == "completed",
            ReadingSession.created_at >= cutoff,
        )
    )
    total_sessions, avg_accuracy, total_duration = result.one()

    # Daily reading time (last 7 days)
    daily_data = []
    for i in range(7):
        day = date.today() - timedelta(days=6 - i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day, datetime.max.time())

        result = await db.execute(
            select(
                func.count(ReadingSession.id),
                func.sum(ReadingSession.duration_seconds),
            ).where(
                ReadingSession.child_id == child.id,
                ReadingSession.status == "completed",
                ReadingSession.created_at >= day_start,
                ReadingSession.created_at <= day_end,
            )
        )
        day_sessions, day_duration = result.one()
        daily_data.append({
            "date": day.isoformat(),
            "day": day.strftime("%a"),
            "sessions": day_sessions or 0,
            "duration_minutes": round((day_duration or 0) / 60, 1),
        })

    # Vocabulary growth
    result = await db.execute(
        select(func.count(VocabularyItem.id)).where(
            VocabularyItem.child_id == child.id,
            VocabularyItem.created_at >= cutoff,
        )
    )
    vocab_count = result.scalar() or 0

    result = await db.execute(
        select(func.count(VocabularyItem.id)).where(VocabularyItem.child_id == child.id)
    )
    total_vocab = result.scalar() or 0

    # Badges earned
    result = await db.execute(
        select(Reward).where(Reward.child_id == child.id).order_by(Reward.earned_at.desc())
    )
    badges = result.scalars().all()

    # Streak history (last 30 days)
    result = await db.execute(
        select(StreakRecord).where(
            StreakRecord.child_id == child.id,
            StreakRecord.streak_date >= cutoff.date(),
        ).order_by(StreakRecord.streak_date)
    )
    streak_records = result.scalars().all()

    level, xp_in_level, xp_to_next = _get_level_info(child.total_xp or 0)

    return {
        "child_id": child.id,
        "child_name": child.name,
        "level": child.level,
        "total_xp": child.total_xp or 0,
        "xp_in_current_level": xp_in_level,
        "xp_to_next_level": xp_to_next,
        "current_streak": child.current_streak or 0,
        "longest_streak": child.longest_streak or 0,
        "total_sessions": total_sessions or 0,
        "average_accuracy": round(float(avg_accuracy or 0), 3),
        "total_reading_minutes": round((total_duration or 0) / 60, 1),
        "vocabulary_words_this_period": vocab_count,
        "vocabulary_total": total_vocab,
        "daily_data": daily_data,
        "badges": [
            {
                "type": b.badge_type,
                "name": b.badge_name,
                "emoji": b.badge_emoji,
                "earned_at": b.earned_at.isoformat(),
            }
            for b in badges
        ],
        "streak_dates": [str(s.streak_date) for s in streak_records],
        "period_days": days,
    }


def _get_level_info(total_xp: int) -> tuple[int, int, int]:
    """Calculate level info from XP."""
    thresholds = [0, 50, 150, 300, 500, 750, 1050, 1400, 1800, 2250, 2750]
    level = 1
    for i, t in enumerate(thresholds):
        if total_xp >= t:
            level = i + 1
    level = min(level, len(thresholds))
    current = thresholds[level - 1]
    next_t = thresholds[level] if level < len(thresholds) else current + 500
    return level, total_xp - current, next_t - current
