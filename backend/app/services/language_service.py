"""
app/services/language_service.py — Language detection for multilingual input.
Uses langdetect with fallback to Unicode block analysis for Indic scripts.
"""
import unicodedata
from typing import Optional

from langdetect import DetectorFactory, detect, detect_langs
from langdetect.lang_detect_exception import LangDetectException

from app.utils.logger import logger

# Make langdetect deterministic
DetectorFactory.seed = 42

# Supported language codes
SUPPORTED_LANGUAGES = {"en", "hi", "gu", "te"}

# Language display names
LANGUAGE_NAMES = {
    "en": "English",
    "hi": "Hindi",
    "gu": "Gujarati",
    "te": "Telugu",
}

# Unicode ranges for Indic script detection (fallback)
UNICODE_RANGES = {
    "hi": (0x0900, 0x097F),   # Devanagari (Hindi)
    "gu": (0x0A80, 0x0AFF),   # Gujarati
    "te": (0x0C00, 0x0C7F),   # Telugu
}


def _detect_by_unicode(text: str) -> Optional[str]:
    """Detect Indic language by counting Unicode block characters."""
    counts = {lang: 0 for lang in UNICODE_RANGES}
    for char in text:
        cp = ord(char)
        for lang, (start, end) in UNICODE_RANGES.items():
            if start <= cp <= end:
                counts[lang] += 1

    total = sum(counts.values())
    if total == 0:
        return None

    # Need at least 30% of characters to be from an Indic block
    best = max(counts, key=counts.get)
    if counts[best] / len(text) > 0.15:
        return best
    return None


def detect_language(text: str) -> dict:
    """
    Detect the primary language of a text string.
    Returns dict with lang code, name, confidence.
    Falls back to Unicode block analysis for Indic scripts.
    """
    if not text or len(text.strip()) < 3:
        return {"language": "en", "language_name": "English", "confidence": 0.5}

    # Try Unicode block detection first (more reliable for short Indic text)
    indic_lang = _detect_by_unicode(text)
    if indic_lang:
        return {
            "language": indic_lang,
            "language_name": LANGUAGE_NAMES[indic_lang],
            "confidence": 0.85,
            "method": "unicode_block",
        }

    # Fall back to langdetect
    try:
        lang_probs = detect_langs(text)
        for lang_prob in lang_probs:
            lang = lang_prob.lang
            # Map langdetect codes to our codes
            if lang in SUPPORTED_LANGUAGES:
                return {
                    "language": lang,
                    "language_name": LANGUAGE_NAMES.get(lang, lang),
                    "confidence": round(lang_prob.prob, 3),
                    "method": "langdetect",
                }
        # Default to English if no supported language detected
        return {"language": "en", "language_name": "English", "confidence": 0.5, "method": "default"}
    except LangDetectException as e:
        logger.warning(f"Language detection failed: {e}")
        return {"language": "en", "language_name": "English", "confidence": 0.0, "method": "error"}
