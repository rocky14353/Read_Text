"""
app/services/translation_service.py — Offline translation.

Two engines:
- Argos Translate: en↔hi only (the official Argos index has NO Telugu
  or Gujarati models).
- NLLB-200 (nllb_service.py): all pairs among en/hi/gu/te, many-to-many,
  no pivoting needed. Used for everything involving te/gu, and as a
  fallback when Argos fails.

Also provides transliteration using indic-transliteration.
"""
import asyncio
import hashlib
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.translation import TranslationCache
from app.services import nllb_service
from app.utils.logger import logger

# Supported language pairs for Argos Translate (en<->hi ONLY — see above)
ARGOS_PACKAGES = [
    ("en", "hi"), ("hi", "en"),
]

_argos_initialized = False


def _init_argos():
    """Initialize Argos Translate and download missing language packages."""
    global _argos_initialized
    if _argos_initialized:
        return
    try:
        import argostranslate.package
        import argostranslate.translate

        logger.info("Checking Argos Translate packages...")
        argostranslate.package.update_package_index()
        available = argostranslate.package.get_available_packages()

        for from_lang, to_lang in ARGOS_PACKAGES:
            installed = argostranslate.translate.get_installed_languages()
            installed_codes = [l.code for l in installed]

            # Check if this pair is already installed
            from_installed = from_lang in installed_codes
            to_installed = to_lang in installed_codes
            if from_installed and to_installed:
                continue

            # Find and install the package
            for pkg in available:
                if pkg.from_code == from_lang and pkg.to_code == to_lang:
                    logger.info(f"Installing Argos package: {from_lang} → {to_lang}")
                    argostranslate.package.install_from_path(pkg.download())
                    break

        _argos_initialized = True
        logger.info("Argos Translate initialized successfully")
    except Exception as e:
        logger.error(f"Argos Translate initialization failed: {e}")


def _translate_argos(text: str, from_lang: str, to_lang: str) -> str:
    """Perform a single Argos translation step."""
    try:
        import argostranslate.translate
        installed = argostranslate.translate.get_installed_languages()
        from_lang_obj = next((l for l in installed if l.code == from_lang), None)
        if not from_lang_obj:
            return text
        translation = from_lang_obj.get_translation(
            next((l for l in installed if l.code == to_lang), None)
        )
        if not translation:
            return text
        return translation.translate(text)
    except Exception as e:
        logger.warning(f"Argos translation {from_lang}→{to_lang} failed: {e}")
        return text


async def _do_translate_async(text: str, from_lang: str, to_lang: str) -> tuple[str, list[str]]:
    """
    Translate text using the right engine for the pair.
    Returns (translated_text, warnings).
    """
    if from_lang == to_lang:
        return text, []

    loop = asyncio.get_event_loop()
    warnings: list[str] = []

    # en<->hi: Argos first (small + fast), NLLB as fallback
    if (from_lang, to_lang) in ARGOS_PACKAGES:
        await loop.run_in_executor(None, _init_argos)
        translated = await loop.run_in_executor(
            None, _translate_argos, text, from_lang, to_lang
        )
        if translated.strip() and translated.strip() != text.strip():
            return translated, warnings
        logger.warning(f"Argos {from_lang}->{to_lang} returned no change; trying NLLB")

    # Everything else (te/gu pairs, hi<->te, etc.): NLLB many-to-many
    try:
        translated = await nllb_service.translate(text, from_lang, to_lang)
        if translated.strip():
            return translated, warnings
        warnings.append("Translation produced no output")
        return text, warnings
    except Exception as e:
        logger.error(f"NLLB translation {from_lang}->{to_lang} failed: {e}")
        warnings.append(
            "Translation model is not ready yet (it downloads ~600 MB on first "
            "use — check the backend window and try again in a few minutes)"
        )
        return text, warnings


def _get_transliteration(text: str, from_lang: str) -> str:
    """Get Latin transliteration for Indic text."""
    try:
        from indic_transliteration import sanscript
        from indic_transliteration.sanscript import transliterate

        script_map = {
            "hi": sanscript.DEVANAGARI,
            "gu": sanscript.GUJARATI,
            "te": sanscript.TELUGU,
        }
        script = script_map.get(from_lang)
        if script:
            return transliterate(text, script, sanscript.IAST)
        return ""
    except Exception as e:
        logger.debug(f"Transliteration failed: {e}")
        return ""


def _make_cache_key(text: str, from_lang: str, to_lang: str) -> str:
    """Create a short hash for cache lookup."""
    payload = f"{from_lang}:{to_lang}:{text[:200]}"
    return hashlib.sha256(payload.encode()).hexdigest()[:64]


async def translate_text(
    text: str,
    from_lang: str,
    to_lang: str,
    db: Optional[AsyncSession] = None,
) -> dict:
    """
    Main translation entry point.
    Checks cache first, then uses Argos Translate.
    """
    if not text or not text.strip():
        return {"translated": "", "transliteration": "", "from_lang": from_lang,
                "to_lang": to_lang, "cached": False, "warnings": ["No text to translate"]}

    # Truncate very long text
    text = text[:2000]

    cache_key = _make_cache_key(text, from_lang, to_lang)

    # Check cache
    if db:
        result = await db.execute(
            select(TranslationCache).where(TranslationCache.cache_key == cache_key)
        )
        cached = result.scalar_one_or_none()
        if cached:
            return {
                "translated": cached.translated_text,
                "transliteration": cached.transliteration,
                "from_lang": from_lang,
                "to_lang": to_lang,
                "cached": True,
                "warnings": [],
            }

    # Perform translation (engine chosen per language pair)
    translated, warnings = await _do_translate_async(text, from_lang, to_lang)

    # Transliterate the TRANSLATED text when the target is an Indic script
    # (helps children read the new script); otherwise the source text.
    loop = asyncio.get_event_loop()
    transliteration = ""
    if to_lang != "en" and translated:
        transliteration = await loop.run_in_executor(
            None, _get_transliteration, translated, to_lang
        )
    elif from_lang != "en":
        transliteration = await loop.run_in_executor(
            None, _get_transliteration, text, from_lang
        )

    # Cache the result
    if db and translated != text:
        cache_entry = TranslationCache(
            source_text=text,
            source_lang=from_lang,
            target_lang=to_lang,
            translated_text=translated,
            transliteration=transliteration,
            cache_key=cache_key,
        )
        db.add(cache_entry)
        try:
            await db.commit()
        except Exception:
            await db.rollback()

    return {
        "translated": translated,
        "transliteration": transliteration,
        "from_lang": from_lang,
        "to_lang": to_lang,
        "cached": False,
        "warnings": warnings,
    }
