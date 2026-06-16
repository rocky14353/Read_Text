"""
app/routers/translation.py — Translation and word meaning routes.
"""
from fastapi import APIRouter

from app.core.dependencies import CurrentUserDep, DBDep
from app.schemas.translation import TranslateRequest, TranslateResponse, WordMeaningResponse
from app.services.translation_service import translate_text

router = APIRouter(prefix="/api/translate", tags=["Translation"])

SUPPORTED_PAIRS = [
    ("en", "hi"), ("hi", "en"),
    ("en", "gu"), ("gu", "en"),
    ("en", "te"), ("te", "en"),
    ("hi", "te"), ("te", "hi"),
    ("hi", "gu"), ("gu", "hi"),
    ("te", "gu"), ("gu", "te"),
]


@router.get("/languages")
async def get_languages(current_user: CurrentUserDep):
    """Return supported translation language pairs."""
    return {
        "supported_pairs": [{"from": f, "to": t} for f, t in SUPPORTED_PAIRS],
        "languages": {
            "en": "English",
            "hi": "Hindi",
            "gu": "Gujarati",
            "te": "Telugu",
        },
    }


@router.post("", response_model=TranslateResponse)
async def translate(body: TranslateRequest, current_user: CurrentUserDep, db: DBDep):
    """Translate text between supported languages (offline via Argos Translate)."""
    result = await translate_text(body.text, body.from_lang, body.to_lang, db)
    return TranslateResponse(**result)


@router.get("/word/{word}", response_model=WordMeaningResponse)
async def get_word_meaning(
    word: str,
    language: str = "en",
    current_user: CurrentUserDep = None,
    db: DBDep = None,
):
    """Get the English meaning and transliteration of a word."""
    # Translate to English for meaning
    if language != "en":
        result = await translate_text(word, language, "en", db)
        meaning_en = result.get("translated", word)
        transliteration = result.get("transliteration", "")
    else:
        meaning_en = word
        transliteration = ""

    return WordMeaningResponse(
        word=word,
        language=language,
        meaning_en=meaning_en,
        translation=meaning_en,
        transliteration=transliteration,
        phonetic="",
    )
