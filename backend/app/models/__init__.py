"""
app/models/__init__.py — Re-export all models so SQLAlchemy
can register them with the metadata.
"""
from app.models.user import User
from app.models.child import Child
from app.models.lesson import ReadingSession, DailyLesson
from app.models.pronunciation import PronunciationScore
from app.models.vocabulary import VocabularyItem
from app.models.translation import TranslationCache
from app.models.reward import Reward, StreakRecord

__all__ = [
    "User",
    "Child",
    "ReadingSession",
    "DailyLesson",
    "PronunciationScore",
    "VocabularyItem",
    "TranslationCache",
    "Reward",
    "StreakRecord",
]
