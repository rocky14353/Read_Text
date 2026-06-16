"""
app/routers/tts.py — Text-to-Speech route.
"""
from fastapi import APIRouter, Request

from app.core.dependencies import CurrentUserDep
from app.core.rate_limiter import limiter
from app.schemas.tts import TTSRequest, TTSResponse
from app.services.tts_service import synthesize_speech

router = APIRouter(prefix="/api/tts", tags=["TTS"])


@router.post("/speak", response_model=TTSResponse)
@limiter.limit("20/minute")
async def speak(request: Request, body: TTSRequest, current_user: CurrentUserDep):
    """
    Convert text to speech.
    Returns base64-encoded WAV audio or a signal to use browser TTS.
    """
    result = await synthesize_speech(body.text, body.language)
    return TTSResponse(**result)
