"""
app/schemas/translation.py — Translation request/response schemas.
"""
from typing import List, Optional
from pydantic import BaseModel


class TranslateRequest(BaseModel):
    text: str
    from_lang: str  # en|hi|gu|te
    to_lang: str


class TranslateResponse(BaseModel):
    translated: str
    transliteration: str = ""
    from_lang: str
    to_lang: str
    cached: bool = False
    warnings: List[str] = []


class WordMeaningResponse(BaseModel):
    word: str
    language: str
    meaning_en: str
    translation: str
    transliteration: str
    phonetic: str = ""
