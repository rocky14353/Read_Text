"""
app/services/whisper_service.py — Speech-to-text using faster-whisper.

Converts audio recordings to text for pronunciation comparison.
Runs fully offline on CPU using the 'small' model.
"""
import asyncio
import io
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional

from app.config import get_settings
from app.utils.logger import logger

settings = get_settings()

# Lazy-loaded model
_whisper_model = None


def _load_model():
    """Load faster-whisper model (lazy, called once)."""
    global _whisper_model
    if _whisper_model is None:
        try:
            from faster_whisper import WhisperModel

            model_cache = str(settings.model_cache_path / "whisper")
            logger.info(f"Loading Whisper model '{settings.whisper_model_size}'...")
            _whisper_model = WhisperModel(
                settings.whisper_model_size,
                device=settings.whisper_device,
                compute_type=settings.whisper_compute_type,
                download_root=model_cache,
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise
    return _whisper_model


def _convert_audio_to_wav(audio_bytes: bytes) -> str:
    """
    Convert audio bytes (WebM/OGG/MP3) to WAV using ffmpeg.
    Returns path to temporary WAV file.
    """
    # Write input to temp file
    with tempfile.NamedTemporaryFile(suffix=".webm", delete=False) as tmp_in:
        tmp_in.write(audio_bytes)
        input_path = tmp_in.name

    output_path = input_path.replace(".webm", ".wav")

    try:
        result = subprocess.run(
            [
                "ffmpeg", "-y",
                "-i", input_path,
                "-ar", "16000",     # 16kHz sample rate (Whisper requirement)
                "-ac", "1",          # Mono
                "-f", "wav",
                output_path,
            ],
            capture_output=True,
            timeout=30,
        )
        if result.returncode != 0:
            logger.warning(f"ffmpeg stderr: {result.stderr.decode()}")
            raise RuntimeError("ffmpeg conversion failed")
    finally:
        try:
            os.unlink(input_path)
        except FileNotFoundError:
            pass

    return output_path


def _transcribe_wav(wav_path: str, language_hint: Optional[str] = None) -> dict:
    """
    Transcribe a WAV file using faster-whisper.
    Returns transcription dict with text, language, and segments.
    """
    model = _load_model()

    # Map our language codes to Whisper language codes
    lang_map = {"en": "en", "hi": "hi", "gu": "gu", "te": "te"}
    whisper_lang = lang_map.get(language_hint) if language_hint else None

    segments, info = model.transcribe(
        wav_path,
        language=whisper_lang,
        task="transcribe",
        beam_size=5,
        best_of=5,
        condition_on_previous_text=False,
        vad_filter=True,           # Filter silence
        vad_parameters={"min_silence_duration_ms": 500},
    )

    text_parts = []
    segment_data = []
    for seg in segments:
        text_parts.append(seg.text.strip())
        segment_data.append({
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip(),
        })

    full_text = " ".join(text_parts).strip()

    return {
        "text": full_text,
        "language": info.language,
        "language_probability": round(info.language_probability, 3),
        "segments": segment_data,
        "duration": round(info.duration, 2) if info.duration else 0,
    }


async def transcribe_audio(
    audio_bytes: bytes,
    language_hint: Optional[str] = None,
) -> dict:
    """
    Async entry point: convert audio bytes and transcribe.
    Runs transcription in a thread pool to avoid blocking the event loop.
    """
    if not audio_bytes or len(audio_bytes) < 100:
        return {
            "text": "",
            "language": language_hint or "en",
            "warnings": ["Audio data is empty or too short"],
            "segments": [],
        }

    wav_path = None
    try:
        # Convert to WAV (this is I/O + subprocess, so run in thread)
        loop = asyncio.get_event_loop()
        wav_path = await loop.run_in_executor(None, _convert_audio_to_wav, audio_bytes)

        # Transcribe
        result = await loop.run_in_executor(None, _transcribe_wav, wav_path, language_hint)

        if not result["text"]:
            result["warnings"] = ["No speech detected in the audio. Please speak clearly."]
        else:
            result["warnings"] = []

        return result

    except Exception as e:
        logger.error(f"Transcription error: {e}")
        return {
            "text": "",
            "language": language_hint or "en",
            "warnings": [f"Speech recognition failed: {str(e)}"],
            "segments": [],
        }
    finally:
        if wav_path:
            try:
                os.unlink(wav_path)
            except FileNotFoundError:
                pass
