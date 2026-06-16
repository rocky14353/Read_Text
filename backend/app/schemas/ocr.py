"""
app/schemas/ocr.py — Pydantic schemas for OCR endpoints.
"""
from typing import List, Optional
from pydantic import BaseModel


class OCRResponse(BaseModel):
    text: str
    language: str
    language_name: str = ""
    confidence: float = 0.0
    engine: str = "tesseract"
    warnings: List[str] = []
    truncated: bool = False


class TextProcessRequest(BaseModel):
    """For manual text input or copy-paste."""
    text: str
    language_hint: Optional[str] = None  # en|hi|gu|te


class TextProcessResponse(BaseModel):
    text: str
    language: str
    language_name: str
    confidence: float
    warnings: List[str] = []
    truncated: bool = False
