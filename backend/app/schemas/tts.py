"""
app/schemas/tts.py — TTS request/response schemas.
"""
from typing import List, Optional
from pydantic import BaseModel


class TTSRequest(BaseModel):
    text: str
    language: str = "en"  # en|hi|gu|te


class TTSResponse(BaseModel):
    audio_base64: Optional[str] = None
    format: Optional[str] = "wav"
    language: str
    use_browser_tts: bool = False
    browser_tts_text: Optional[str] = None
    note: str = ""
    warnings: List[str] = []
