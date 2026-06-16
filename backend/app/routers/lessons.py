"""
app/routers/lessons.py — Daily lesson routes.
"""
from fastapi import APIRouter
from sqlalchemy import select

from app.core.dependencies import CurrentUserDep, DBDep
from app.core.exceptions import NotFoundError
from app.models.child import Child
from app.models.lesson import DailyLesson
from app.services.lesson_service import get_or_create_daily_lesson

router = APIRouter(prefix="/api/lessons", tags=["Lessons"])


@router.get("/daily/{child_id}")
async def get_daily_lesson(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get or generate today's lesson for a child."""
    result = await db.execute(
        select(Child).where(Child.id == child_id, Child.parent_id == current_user.id)
    )
    child = result.scalar_one_or_none()
    if not child:
        raise NotFoundError("Child profile")
    return await get_or_create_daily_lesson(child, db)


@router.post("/complete/{lesson_id}")
async def complete_lesson(lesson_id: str, current_user: CurrentUserDep, db: DBDep):
    """Mark a daily lesson as completed."""
    from datetime import datetime
    result = await db.execute(select(DailyLesson).where(DailyLesson.id == lesson_id))
    lesson = result.scalar_one_or_none()
    if not lesson:
        raise NotFoundError("Lesson")

    lesson.is_completed = True
    lesson.completed_at = datetime.now()
    lesson.xp_earned = 20  # Fixed XP for completing daily lesson
    await db.flush()
    return {"message": "Lesson completed!", "xp_earned": 20}


@router.get("/history/{child_id}")
async def get_lesson_history(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get completed lesson history for a child."""
    result = await db.execute(
        select(Child).where(Child.id == child_id, Child.parent_id == current_user.id)
    )
    child = result.scalar_one_or_none()
    if not child:
        raise NotFoundError("Child profile")

    result = await db.execute(
        select(DailyLesson)
        .where(DailyLesson.child_id == child_id)
        .order_by(DailyLesson.lesson_date.desc())
        .limit(30)
    )
    lessons = result.scalars().all()
    return [
        {
            "id": l.id,
            "date": l.lesson_date,
            "difficulty": l.difficulty,
            "is_completed": l.is_completed,
            "xp_earned": l.xp_earned,
        }
        for l in lessons
    ]
