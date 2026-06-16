"""
app/schemas/practice.py — Schemas for reading practice sessions.
"""
from typing import List, Optional
from pydantic import BaseModel


class StartSessionRequest(BaseModel):
    child_id: str
    text: str
    language: str = "en"
    source_type: str = "manual"  # upload|camera|manual|paste|daily


class StartSessionResponse(BaseModel):
    session_id: str
    text: str
    language: str
    word_count: int


class WordResult(BaseModel):
    word: str
    status: str  # correct|skipped|wrong|repeated
    position: int
    spoken: Optional[str] = None


class PracticeResult(BaseModel):
    session_id: str
    accuracy_score: float
    words_correct: int
    words_skipped: int
    words_wrong: int
    words_repeated: int
    words_total: int
    word_results: List[WordResult]
    feedback: List[str]
    stars: int
    xp_earned: int
    badges_earned: List[dict] = []
    streak: int = 0
    leveled_up: bool = False
    new_level: int = 1


class SubmitPracticeRequest(BaseModel):
    session_id: str
    # Audio comes as a file upload (see router)
