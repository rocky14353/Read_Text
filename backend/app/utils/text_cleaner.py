"""
app/utils/text_cleaner.py — Utilities for cleaning and normalizing text
from OCR, copy-paste, or manual input sources.
"""
import re
import unicodedata

from bs4 import BeautifulSoup


# Regex patterns
_EMOJI_PATTERN = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # emoticons
    "\U0001F300-\U0001F5FF"  # symbols & pictographs
    "\U0001F680-\U0001F6FF"  # transport & map
    "\U0001F1E0-\U0001F1FF"  # flags
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "]+",
    flags=re.UNICODE,
)
_MULTI_WHITESPACE = re.compile(r"\s{2,}")
_MULTI_NEWLINE = re.compile(r"\n{3,}")
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def clean_html(text: str) -> str:
    """Strip HTML tags from pasted content."""
    if "<" in text and ">" in text:
        soup = BeautifulSoup(text, "html.parser")
        return soup.get_text(separator=" ")
    return text


def remove_emojis(text: str) -> str:
    """Remove emoji characters from text."""
    return _EMOJI_PATTERN.sub("", text)


def normalize_unicode(text: str) -> str:
    """Normalize Unicode to NFC form (important for Indic scripts)."""
    return unicodedata.normalize("NFC", text)


def remove_control_characters(text: str) -> str:
    """Remove non-printable control characters."""
    return _CONTROL_CHARS.sub("", text)


def collapse_whitespace(text: str) -> str:
    """Replace runs of whitespace with a single space; trim leading/trailing."""
    text = _MULTI_WHITESPACE.sub(" ", text)
    text = _MULTI_NEWLINE.sub("\n\n", text)
    return text.strip()


def clean_ocr_artifacts(text: str) -> str:
    """Fix common OCR artifacts: isolated punctuation, duplicate characters."""
    # Remove lone punctuation lines
    lines = text.split("\n")
    cleaned = []
    for line in lines:
        stripped = line.strip()
        if len(stripped) > 0 and not re.fullmatch(r"[|!.,:;_\-–—]{1,3}", stripped):
            cleaned.append(line)
    return "\n".join(cleaned)


def truncate_text(text: str, max_chars: int = 5000) -> tuple[str, bool]:
    """Truncate text to max_chars. Returns (truncated_text, was_truncated)."""
    if len(text) <= max_chars:
        return text, False
    # Truncate at word boundary
    truncated = text[:max_chars].rsplit(" ", 1)[0]
    return truncated, True


def clean_text(text: str, max_chars: int = 5000) -> dict:
    """
    Full cleaning pipeline for any text input source.
    Returns dict with cleaned text and metadata.
    """
    if not text or not text.strip():
        return {"text": "", "warnings": ["Input text is empty"], "truncated": False}

    original_length = len(text)
    warnings = []

    # Pipeline steps
    text = clean_html(text)
    text = remove_control_characters(text)
    text = normalize_unicode(text)
    text = remove_emojis(text)
    text = clean_ocr_artifacts(text)
    text = collapse_whitespace(text)
    text, was_truncated = truncate_text(text, max_chars)

    if was_truncated:
        warnings.append(f"Text was truncated from {original_length} to {max_chars} characters")

    if not text.strip():
        warnings.append("After cleaning, the text is empty")

    return {
        "text": text,
        "warnings": warnings,
        "truncated": was_truncated,
        "original_length": original_length,
        "cleaned_length": len(text),
    }
