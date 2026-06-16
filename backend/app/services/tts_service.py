"""
app/services/tts_service.py — Text-to-Speech using Piper TTS.

Supports English, Hindi, Telugu. Falls back to browser Web Speech API signal
for Gujarati (since no official Piper model exists yet).

Piper TTS is invoked via subprocess:
  piper --model <model_file> --output_raw < input.txt | <encode>

Voice models are downloaded on first use.
"""
import asyncio
import base64
import io
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Optional
from urllib.request import urlretrieve

from app.config import get_settings
from app.utils.logger import logger

settings = get_settings()

# ── Piper voice model registry ────────────────────────────────
# Models hosted on GitHub releases (free, open-source Piper models)
PIPER_VOICES = {
    "en": {
        "name": "en_US-lessac-medium",
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",
    },
    "hi": {
        "name": "hi_IN-deepika-medium",
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/deepika/medium/hi_IN-deepika-medium.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/deepika/medium/hi_IN-deepika-medium.onnx.json",
    },
    "te": {
        # Telugu — fall back to English if model not available
        "name": "en_US-lessac-medium",
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json",
    },
    "gu": {
        # Gujarati — no official model; use Hindi (closest phonetically)
        "name": "hi_IN-deepika-medium",
        "url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/deepika/medium/hi_IN-deepika-medium.onnx",
        "config_url": "https://huggingface.co/rhasspy/piper-voices/resolve/main/hi/hi_IN/deepika/medium/hi_IN-deepika-medium.onnx.json",
    },
}


def _get_model_path(language: str) -> Optional[tuple[str, str]]:
    """
    Return (model_path, config_path) for a language.
    Download the model if not already cached.
    """
    voice = PIPER_VOICES.get(language, PIPER_VOICES["en"])
    piper_dir = Path(settings.piper_models_dir)
    piper_dir.mkdir(parents=True, exist_ok=True)

    model_path = piper_dir / f"{voice['name']}.onnx"
    config_path = piper_dir / f"{voice['name']}.onnx.json"

    # Download if missing
    if not model_path.exists():
        logger.info(f"Downloading Piper voice '{voice['name']}'...")
        try:
            urlretrieve(voice["url"], str(model_path))
            urlretrieve(voice["config_url"], str(config_path))
            logger.info(f"Voice '{voice['name']}' downloaded successfully")
        except Exception as e:
            logger.error(f"Failed to download Piper voice: {e}")
            return None

    return str(model_path), str(config_path)


def _synthesize_piper(text: str, language: str) -> Optional[bytes]:
    """Run Piper TTS and return WAV bytes."""
    # Skip entirely if the piper binary isn't installed (e.g. on Windows,
    # where the app uses browser voices). Avoids downloading voice models
    # that could never be used — and the request stalls that caused.
    import shutil
    if shutil.which("piper") is None:
        logger.debug("Piper binary not installed; using browser TTS")
        return None

    paths = _get_model_path(language)
    if paths is None:
        return None

    model_path, _ = paths

    try:
        result = subprocess.run(
            ["piper", "--model", model_path, "--output_raw"],
            input=text.encode("utf-8"),
            capture_output=True,
            timeout=30,
        )
        if result.returncode != 0:
            logger.warning(f"Piper stderr: {result.stderr.decode()}")
            return None

        # Piper outputs raw PCM; wrap in WAV
        raw_audio = result.stdout
        return _raw_pcm_to_wav(raw_audio, sample_rate=22050)

    except FileNotFoundError:
        logger.error("Piper binary not found. Ensure piper-tts is installed.")
        return None
    except subprocess.TimeoutExpired:
        logger.warning("Piper TTS timed out")
        return None
    except Exception as e:
        logger.error(f"Piper TTS error: {e}")
        return None


def _raw_pcm_to_wav(pcm_data: bytes, sample_rate: int = 22050, num_channels: int = 1,
                     bits_per_sample: int = 16) -> bytes:
    """Wrap raw 16-bit PCM audio in a WAV header."""
    import struct
    data_size = len(pcm_data)
    byte_rate = sample_rate * num_channels * bits_per_sample // 8
    block_align = num_channels * bits_per_sample // 8

    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF",
        36 + data_size,
        b"WAVE",
        b"fmt ",
        16,
        1,                  # PCM format
        num_channels,
        sample_rate,
        byte_rate,
        block_align,
        bits_per_sample,
        b"data",
        data_size,
    )
    return header + pcm_data


# ── Edge-TTS: free Microsoft neural voices (online) ──────────
# Used when Piper isn't available (e.g. Windows). Free, no API key,
# excellent child-friendly Indian voices for ALL four languages.
EDGE_VOICES = {
    "en": "en-IN-NeerjaNeural",   # Indian English
    "hi": "hi-IN-SwaraNeural",    # Hindi
    "te": "te-IN-ShrutiNeural",   # Telugu
    "gu": "gu-IN-DhwaniNeural",   # Gujarati
}


async def _synthesize_edge(text: str, language: str) -> Optional[bytes]:
    """Generate MP3 audio via the edge-tts library. Needs internet."""
    try:
        import edge_tts
    except ImportError:
        logger.warning("edge-tts not installed; run: pip install edge-tts")
        return None
    try:
        voice = EDGE_VOICES.get(language, EDGE_VOICES["en"])
        communicate = edge_tts.Communicate(text, voice, rate="-15%")  # slower for kids
        buffer = bytearray()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                buffer.extend(chunk["data"])
        if buffer:
            logger.info(f"edge-tts OK: {voice}, {len(buffer)} bytes")
            return bytes(buffer)
        return None
    except Exception as e:
        logger.warning(f"edge-tts failed ({language}): {e}")
        return None


async def synthesize_speech(text: str, language: str = "en") -> dict:
    """
    Async entry point: synthesize speech and return base64-encoded audio.

    Engine order:
    1. Piper (offline, if the binary is installed)
    2. edge-tts (free Microsoft neural voices, needs internet)
    3. Browser Web Speech API (client-side fallback)
    """
    if not text or not text.strip():
        return {"audio_base64": None, "format": "wav", "language": language,
                "warnings": ["No text provided for TTS"]}

    # Truncate very long text for TTS
    if len(text) > 1000:
        text = text[:1000] + "..."

    try:
        loop = asyncio.get_event_loop()
        wav_bytes = await loop.run_in_executor(None, _synthesize_piper, text, language)

        if wav_bytes:
            audio_b64 = base64.b64encode(wav_bytes).decode("utf-8")
            note = ""
            if language == "gu":
                note = "Using Hindi voice for Gujarati (no dedicated Gujarati TTS voice available yet)"
            return {
                "audio_base64": audio_b64,
                "format": "wav",
                "language": language,
                "note": note,
                "warnings": [note] if note else [],
                "use_browser_tts": False,
            }

        # Piper unavailable — try free Microsoft neural voices (online)
        mp3_bytes = await _synthesize_edge(text, language)
        if mp3_bytes:
            return {
                "audio_base64": base64.b64encode(mp3_bytes).decode("utf-8"),
                "format": "mp3",
                "language": language,
                "note": "Microsoft neural voice (online)",
                "warnings": [],
                "use_browser_tts": False,
            }
        else:
            # Signal client to use browser Web Speech API as fallback
            return {
                "audio_base64": None,
                "format": None,
                "language": language,
                "use_browser_tts": True,
                "browser_tts_text": text,
                "warnings": ["TTS model not available; falling back to browser TTS"],
            }

    except Exception as e:
        logger.error(f"TTS synthesis error: {e}")
        return {
            "audio_base64": None,
            "format": None,
            "language": language,
            "use_browser_tts": True,
            "browser_tts_text": text,
            "warnings": [f"TTS failed: {str(e)}; falling back to browser TTS"],
        }
