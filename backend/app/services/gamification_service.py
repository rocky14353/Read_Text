"""
app/services/gamification_service.py — Stars, XP, levels, streaks, and badges.
"""
from datetime import date, timedelta
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.child import Child
from app.models.reward import Reward, StreakRecord
from app.utils.logger import logger

# XP required per level (cumulative)
LEVEL_XP_THRESHOLDS = [0, 50, 150, 300, 500, 750, 1050, 1400, 1800, 2250, 2750]

# Badge definitions: (type, name, emoji, description, xp_value, trigger_fn)
BADGE_DEFINITIONS = [
    {
        "type": "first_lesson",
        "name": "First Steps",
        "emoji": "🎉",
        "description": "Completed your very first reading session!",
        "xp": 20,
    },
    {
        "type": "streak_3",
        "name": "On a Roll!",
        "emoji": "🔥",
        "description": "Practiced 3 days in a row!",
        "xp": 30,
    },
    {
        "type": "streak_7",
        "name": "Week Warrior",
        "emoji": "⚡",
        "description": "Practiced 7 days in a row!",
        "xp": 75,
    },
    {
        "type": "streak_30",
        "name": "Monthly Master",
        "emoji": "🏆",
        "description": "Practiced 30 days in a row!",
        "xp": 200,
    },
    {
        "type": "words_10",
        "name": "Word Explorer",
        "emoji": "📚",
        "description": "Learned 10 new vocabulary words!",
        "xp": 25,
    },
    {
        "type": "words_50",
        "name": "Vocabulary Champ",
        "emoji": "🎓",
        "description": "Learned 50 new vocabulary words!",
        "xp": 100,
    },
    {
        "type": "perfect_score",
        "name": "Perfect Reader",
        "emoji": "⭐",
        "description": "Got a perfect pronunciation score!",
        "xp": 50,
    },
    {
        "type": "multilingual",
        "name": "Language Explorer",
        "emoji": "🌍",
        "description": "Practiced in multiple languages!",
        "xp": 40,
    },
]


def calculate_level(total_xp: int) -> tuple[int, int, int]:
    """
    Returns (current_level, xp_in_current_level, xp_to_next_level).
    """
    level = 1
    for i, threshold in enumerate(LEVEL_XP_THRESHOLDS):
        if total_xp >= threshold:
            level = i + 1
        else:
            break

    level = min(level, len(LEVEL_XP_THRESHOLDS))
    current_threshold = LEVEL_XP_THRESHOLDS[level - 1]
    next_threshold = (
        LEVEL_XP_THRESHOLDS[level] if level < len(LEVEL_XP_THRESHOLDS) else current_threshold + 500
    )

    xp_in_level = total_xp - current_threshold
    xp_to_next = next_threshold - current_threshold

    return level, xp_in_level, xp_to_next


async def add_xp(child: Child, xp: int, db: AsyncSession) -> dict:
    """Add XP to a child and recalculate level."""
    old_level = child.level
    child.total_xp = (child.total_xp or 0) + xp
    new_level, xp_in_level, xp_to_next = calculate_level(child.total_xp)
    child.level = new_level

    leveled_up = new_level > old_level
    await db.flush()

    return {
        "xp_added": xp,
        "total_xp": child.total_xp,
        "level": new_level,
        "xp_in_level": xp_in_level,
        "xp_to_next_level": xp_to_next,
        "leveled_up": leveled_up,
    }


async def update_streak(child: Child, db: AsyncSession) -> dict:
    """Update streak for today's activity."""
    today = date.today()

    # Check if already recorded today
    result = await db.execute(
        select(StreakRecord).where(
            StreakRecord.child_id == child.id,
            StreakRecord.streak_date == today,
        )
    )
    existing = result.scalar_one_or_none()

    if existing:
        # Already counted today
        return {"streak": child.current_streak, "new_day": False}

    # Check if yesterday had a record (to maintain streak)
    yesterday = today - timedelta(days=1)
    result = await db.execute(
        select(StreakRecord).where(
            StreakRecord.child_id == child.id,
            StreakRecord.streak_date == yesterday,
        )
    )
    yesterday_record = result.scalar_one_or_none()

    if yesterday_record:
        child.current_streak = (child.current_streak or 0) + 1
    else:
        child.current_streak = 1  # Reset streak

    child.longest_streak = max(child.longest_streak or 0, child.current_streak)

    # Create streak record for today
    streak_record = StreakRecord(child_id=child.id, streak_date=today)
    db.add(streak_record)
    await db.flush()

    return {"streak": child.current_streak, "new_day": True, "longest": child.longest_streak}


async def check_and_award_badges(
    child: Child,
    db: AsyncSession,
    trigger: str = "",
    extra_data: Optional[dict] = None,
) -> list[dict]:
    """Check all badge conditions and award new badges."""
    awarded = []
    extra_data = extra_data or {}

    # Get already-earned badge types
    result = await db.execute(
        select(Reward.badge_type).where(Reward.child_id == child.id)
    )
    earned_types = {row[0] for row in result.fetchall()}

    for badge_def in BADGE_DEFINITIONS:
        btype = badge_def["type"]
        if btype in earned_types:
            continue  # Already earned

        should_award = False

        if btype == "first_lesson" and trigger == "session_complete":
            should_award = True
        elif btype == "streak_3" and child.current_streak >= 3:
            should_award = True
        elif btype == "streak_7" and child.current_streak >= 7:
            should_award = True
        elif btype == "streak_30" and child.current_streak >= 30:
            should_award = True
        elif btype == "perfect_score" and extra_data.get("accuracy_score", 0) >= 0.98:
            should_award = True
        elif btype == "words_10" and (extra_data.get("vocab_count", 0) >= 10):
            should_award = True
        elif btype == "words_50" and (extra_data.get("vocab_count", 0) >= 50):
            should_award = True
        elif btype == "multilingual" and (extra_data.get("languages_used", 0) >= 2):
            should_award = True

        if should_award:
            reward = Reward(
                child_id=child.id,
                badge_type=btype,
                badge_name=badge_def["name"],
                badge_emoji=badge_def["emoji"],
                description=badge_def["description"],
                xp_value=badge_def["xp"],
            )
            db.add(reward)
            awarded.append({
                "type": btype,
                "name": badge_def["name"],
                "emoji": badge_def["emoji"],
                "description": badge_def["description"],
                "xp": badge_def["xp"],
            })

    if awarded:
        await db.flush()

    return awarded
