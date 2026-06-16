"""
app/services/lesson_service.py — Generate adaptive daily lessons.

Lesson difficulty adapts based on:
- Child's level and total XP
- Average pronunciation accuracy (last 7 days)
- Streak length

Content comes from bundled word lists and stories.
"""
import json
import random
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.child import Child
from app.models.lesson import DailyLesson, ReadingSession
from app.utils.logger import logger

DATA_DIR = Path(__file__).parent.parent.parent / "data"
WORD_LISTS_DIR = DATA_DIR / "word_lists"
STORIES_DIR = DATA_DIR / "stories"

# Load word lists into memory at module load
def _load_json(path: Path) -> dict:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

# These files are created in the data/ section below
_word_cache: dict = {}
_story_cache: dict = {}


def _get_words(language: str, difficulty: str) -> list[str]:
    """Load and return word list for given language + difficulty."""
    key = f"{language}_{difficulty}"
    if key not in _word_cache:
        path = WORD_LISTS_DIR / f"{language}.json"
        data = _load_json(path)
        _word_cache[key] = data.get(difficulty, data.get("beginner", ["hello", "world"]))
    return _word_cache[key]


def _get_story(language: str, difficulty: str) -> Optional[dict]:
    """Load a random story for given language + difficulty."""
    key = f"{language}_{difficulty}"
    if key not in _story_cache:
        path = STORIES_DIR / f"{language}.json"
        data = _load_json(path)
        _story_cache[key] = data.get(difficulty, [])

    stories = _story_cache.get(key, [])
    if stories:
        return random.choice(stories)
    return None


async def _get_recent_accuracy(child_id: str, db: AsyncSession, days: int = 7) -> float:
    """Calculate average pronunciation accuracy over the last N days."""
    cutoff = datetime.now() - timedelta(days=days)
    result = await db.execute(
        select(func.avg(ReadingSession.accuracy_score)).where(
            ReadingSession.child_id == child_id,
            ReadingSession.status == "completed",
            ReadingSession.created_at >= cutoff,
            ReadingSession.accuracy_score.isnot(None),
        )
    )
    avg = result.scalar()
    return float(avg) if avg is not None else 0.7  # Default to 70%


def _determine_difficulty(level: int, accuracy: float, streak: int) -> str:
    """Adaptive difficulty algorithm."""
    score = (level * 10) + (accuracy * 50) + (streak * 2)
    if score < 40:
        return "beginner"
    elif score < 80:
        return "medium"
    else:
        return "hard"


async def get_or_create_daily_lesson(child: Child, db: AsyncSession) -> dict:
    """Return today's lesson for a child, creating it if it doesn't exist."""
    today_str = date.today().isoformat()

    # Check if lesson already exists for today
    result = await db.execute(
        select(DailyLesson).where(
            DailyLesson.child_id == child.id,
            DailyLesson.lesson_date == today_str,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        return {
            "id": existing.id,
            "date": today_str,
            "language": existing.language,
            "content": json.loads(existing.content),
            "difficulty": existing.difficulty,
            "is_completed": existing.is_completed,
            "xp_earned": existing.xp_earned,
        }

    # Create new lesson
    accuracy = await _get_recent_accuracy(child.id, db)
    difficulty = _determine_difficulty(child.level, accuracy, child.current_streak)
    language = child.preferred_language

    # Build lesson content
    words = _get_words(language, difficulty)
    random.shuffle(words)
    lesson_words = words[:8]  # Pick 8 words per lesson

    story = _get_story(language, difficulty)

    content = {
        "words": lesson_words,
        "sentences": [f"Read this: '{w.capitalize()}'" for w in lesson_words[:3]],
        "story": story,
        "exercises": [
            {"type": "word_practice", "items": lesson_words[:5]},
            {"type": "sentence_reading", "text": story["text"] if story else " ".join(lesson_words)},
            {"type": "translation", "word": lesson_words[0] if lesson_words else "hello",
             "from_lang": language, "to_lang": "en" if language != "en" else "hi"},
        ],
    }

    lesson = DailyLesson(
        child_id=child.id,
        lesson_date=today_str,
        language=language,
        content=json.dumps(content, ensure_ascii=False),
        difficulty=difficulty,
    )
    db.add(lesson)
    await db.flush()

    return {
        "id": lesson.id,
        "date": today_str,
        "language": language,
        "content": content,
        "difficulty": difficulty,
        "is_completed": False,
        "xp_earned": 0,
    }
