"""
app/routers/vocabulary.py — Vocabulary management routes.
"""
from sqlalchemy import select

from fastapi import APIRouter

from app.core.dependencies import CurrentUserDep, DBDep
from app.core.exceptions import NotFoundError
from app.models.child import Child
from app.models.vocabulary import VocabularyItem

router = APIRouter(prefix="/api/vocabulary", tags=["Vocabulary"])


@router.get("/{child_id}")
async def get_vocabulary(child_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get all vocabulary words for a child."""
    await _verify_child(child_id, current_user.id, db)
    result = await db.execute(
        select(VocabularyItem)
        .where(VocabularyItem.child_id == child_id)
        .order_by(VocabularyItem.created_at.desc())
    )
    items = result.scalars().all()
    return [
        {
            "id": v.id,
            "word": v.word,
            "language": v.language,
            "meaning": v.meaning,
            "translation_en": v.translation_en,
            "transliteration": v.transliteration,
            "times_seen": v.times_seen,
            "times_practiced": v.times_practiced,
            "is_mastered": v.is_mastered,
        }
        for v in items
    ]


@router.post("/{child_id}/save")
async def save_word(child_id: str, body: dict, current_user: CurrentUserDep, db: DBDep):
    """Save a word to a child's vocabulary."""
    await _verify_child(child_id, current_user.id, db)

    word = body.get("word", "").strip()
    if not word:
        return {"error": "Word is required"}

    # Check if already exists
    result = await db.execute(
        select(VocabularyItem).where(
            VocabularyItem.child_id == child_id,
            VocabularyItem.word == word,
        )
    )
    existing = result.scalar_one_or_none()
    if existing:
        existing.times_seen += 1
        await db.flush()
        return {"message": "Word already saved", "id": existing.id}

    item = VocabularyItem(
        child_id=child_id,
        word=word,
        language=body.get("language", "en"),
        meaning=body.get("meaning", ""),
        translation_en=body.get("translation_en", ""),
        transliteration=body.get("transliteration", ""),
    )
    db.add(item)
    await db.flush()
    return {"message": "Word saved!", "id": item.id}


async def _verify_child(child_id: str, parent_id: str, db):
    result = await db.execute(
        select(Child).where(Child.id == child_id, Child.parent_id == parent_id)
    )
    if not result.scalar_one_or_none():
        raise NotFoundError("Child profile")
