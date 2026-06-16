"""
app/routers/practice.py — Reading practice session routes.
"""
from datetime import datetime

from fastapi import APIRouter, File, Form, UploadFile
from sqlalchemy import select

from app.core.dependencies import CurrentUserDep, DBDep
from app.core.exceptions import NotFoundError
from app.models.child import Child
from app.models.lesson import ReadingSession
from app.models.pronunciation import PronunciationScore
from app.schemas.practice import PracticeResult, StartSessionRequest, StartSessionResponse
from app.services import gamification_service
from app.services.pronunciation_service import compare_texts
from app.services.whisper_service import transcribe_audio
from app.utils.file_validator import validate_audio_upload

router = APIRouter(prefix="/api/practice", tags=["Practice"])


@router.post("/start", response_model=StartSessionResponse, status_code=201)
async def start_session(body: StartSessionRequest, current_user: CurrentUserDep, db: DBDep):
    """Start a new reading practice session."""
    # Verify child belongs to current user
    result = await db.execute(
        select(Child).where(Child.id == body.child_id, Child.parent_id == current_user.id)
    )
    child = result.scalar_one_or_none()
    if not child:
        raise NotFoundError("Child profile")

    session = ReadingSession(
        child_id=body.child_id,
        source_type=body.source_type,
        language=body.language,
        original_text=body.text,
        status="pending",
    )
    db.add(session)
    await db.flush()

    word_count = len(body.text.split())
    return StartSessionResponse(
        session_id=session.id,
        text=body.text,
        language=body.language,
        word_count=word_count,
    )


@router.post("/submit", response_model=PracticeResult)
async def submit_practice(
    current_user: CurrentUserDep,
    db: DBDep,
    session_id: str = Form(...),
    audio: UploadFile = File(...),
):
    """
    Submit recorded audio for a practice session.
    - Converts audio to text via Whisper
    - Compares to expected text
    - Awards stars/XP/badges
    """
    # Validate audio
    audio_bytes = await validate_audio_upload(audio)

    # Get session
    result = await db.execute(select(ReadingSession).where(ReadingSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundError("Reading session")

    # Get child (for ownership check + gamification)
    result = await db.execute(
        select(Child).where(Child.id == session.child_id, Child.parent_id == current_user.id)
    )
    child = result.scalar_one_or_none()
    if not child:
        raise NotFoundError("Child profile")

    # Transcribe audio
    transcription = await transcribe_audio(audio_bytes, language_hint=session.language)
    spoken_text = transcription.get("text", "")

    # Compare texts
    comparison = compare_texts(session.original_text, spoken_text, session.language)

    # Save pronunciation scores per word
    for word_result in comparison["word_results"]:
        score_record = PronunciationScore(
            session_id=session.id,
            word=word_result["word"],
            score=1.0 if word_result["status"] == "correct" else 0.0,
            status=word_result["status"],
            position=word_result["position"],
            spoken_phoneme=word_result.get("spoken"),
        )
        db.add(score_record)

    # Update session
    session.spoken_text = spoken_text
    session.accuracy_score = comparison["accuracy_score"]
    session.words_correct = comparison["words_correct"]
    session.words_total = comparison["words_total"]
    session.stars_earned = comparison["stars"]
    session.xp_earned = comparison["xp_earned"]
    session.status = "completed"
    session.completed_at = datetime.now()

    # Gamification: XP, streak, badges
    xp_result = await gamification_service.add_xp(child, comparison["xp_earned"], db)
    streak_result = await gamification_service.update_streak(child, db)

    # Count vocab for badge checks
    from sqlalchemy import func
    from app.models.vocabulary import VocabularyItem
    vocab_result = await db.execute(
        select(func.count(VocabularyItem.id)).where(VocabularyItem.child_id == child.id)
    )
    vocab_count = vocab_result.scalar() or 0

    # Check distinct languages used
    langs_result = await db.execute(
        select(ReadingSession.language).distinct().where(ReadingSession.child_id == child.id)
    )
    langs_count = len(langs_result.fetchall())

    badges = await gamification_service.check_and_award_badges(
        child, db,
        trigger="session_complete",
        extra_data={
            "accuracy_score": comparison["accuracy_score"],
            "vocab_count": vocab_count,
            "languages_used": langs_count,
        },
    )

    await db.flush()

    return PracticeResult(
        session_id=session.id,
        accuracy_score=comparison["accuracy_score"],
        words_correct=comparison["words_correct"],
        words_skipped=comparison["words_skipped"],
        words_wrong=comparison["words_wrong"],
        words_repeated=comparison["words_repeated"],
        words_total=comparison["words_total"],
        word_results=comparison["word_results"],
        feedback=comparison["feedback"],
        stars=comparison["stars"],
        xp_earned=comparison["xp_earned"],
        badges_earned=badges,
        streak=streak_result["streak"],
        leveled_up=xp_result["leveled_up"],
        new_level=xp_result["level"],
    )


@router.get("/{session_id}")
async def get_session(session_id: str, current_user: CurrentUserDep, db: DBDep):
    """Get results for a completed session."""
    result = await db.execute(select(ReadingSession).where(ReadingSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise NotFoundError("Reading session")
    return session
