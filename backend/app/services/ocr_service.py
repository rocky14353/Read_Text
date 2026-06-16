"""
app/services/ocr_service.py — Extract text from images using EasyOCR + Tesseract.

Pipeline:
1. Validate image data
2. Pre-process with OpenCV (deskew, denoise, enhance)
3. Try EasyOCR (better for Indic + mixed scripts)
4. Fall back to Tesseract if needed
5. Post-process and clean extracted text
"""
import io
import tempfile
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import pytesseract
from PIL import Image

from app.config import get_settings
from app.services.language_service import detect_language
from app.utils.logger import logger
from app.utils.text_cleaner import clean_text

settings = get_settings()

# Configure Tesseract path
pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd

# Tesseract language map
TESSERACT_LANG_MAP = {
    "en": "eng",
    "hi": "hin",
    "gu": "guj",
    "te": "tel",
}

# EasyOCR language map (loaded lazily)
EASYOCR_LANG_MAP = {
    "en": ["en"],
    "hi": ["hi", "en"],
    "gu": ["en"],       # EasyOCR has limited Gujarati; use Tesseract as primary
    "te": ["en"],       # Same for Telugu
}

# Lazy-loaded EasyOCR reader
_easyocr_reader = None


def _get_easyocr_reader():
    """Lazy-load EasyOCR reader to avoid startup delay."""
    global _easyocr_reader
    if _easyocr_reader is None:
        try:
            import easyocr
            # Load common languages; extend as needed
            _easyocr_reader = easyocr.Reader(["en", "hi"], gpu=False, verbose=False)
            logger.info("EasyOCR reader loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load EasyOCR: {e}")
    return _easyocr_reader


def _preprocess_image(image_bytes: bytes) -> np.ndarray:
    """
    Pre-process image for better OCR accuracy:
    - Convert to grayscale
    - Denoise
    - Adaptive threshold (handles uneven lighting)
    - Deskew if heavily rotated
    """
    # Decode image bytes to OpenCV array
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        raise ValueError("Could not decode image data")

    # Resize if too small (OCR accuracy drops below ~300 DPI equivalent)
    h, w = img.shape[:2]
    if w < 800:
        scale = 800 / w
        img = cv2.resize(img, (800, int(h * scale)), interpolation=cv2.INTER_LANCZOS4)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Denoise
    denoised = cv2.fastNlMeansDenoising(gray, h=10)

    # Adaptive threshold for better binarization
    thresh = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 31, 2
    )

    return thresh


def _ocr_tesseract(preprocessed: np.ndarray, lang_code: str) -> str:
    """Run Tesseract OCR on a pre-processed image array."""
    tess_lang = TESSERACT_LANG_MAP.get(lang_code, "eng")
    # Try target language + English for mixed content
    if tess_lang != "eng":
        tess_lang = f"{tess_lang}+eng"

    pil_image = Image.fromarray(preprocessed)
    config = r"--oem 3 --psm 6"  # LSTM + assume uniform block of text
    text = pytesseract.image_to_string(pil_image, lang=tess_lang, config=config)
    return text.strip()


def _ocr_easyocr(image_bytes: bytes) -> str:
    """Run EasyOCR on raw image bytes."""
    reader = _get_easyocr_reader()
    if reader is None:
        return ""
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        results = reader.readtext(img, detail=0, paragraph=True)
        return " ".join(results)
    except Exception as e:
        logger.warning(f"EasyOCR failed: {e}")
        return ""


async def extract_text_from_image(
    image_bytes: bytes,
    hint_language: Optional[str] = None,
) -> dict:
    """
    Main OCR entry point. Accepts raw image bytes.
    Returns extracted text, detected language, and engine metadata.
    """
    warnings = []

    # Validate image size
    if len(image_bytes) < 100:
        return {"text": "", "language": "en", "confidence": 0, "warnings": ["Image appears empty"]}

    try:
        # Pre-process image
        preprocessed = _preprocess_image(image_bytes)

        # --- Try EasyOCR first for English/Hindi ---
        easyocr_text = ""
        if hint_language in (None, "en", "hi"):
            easyocr_text = _ocr_easyocr(image_bytes)

        # --- Always run Tesseract ---
        # Detect language hint for Tesseract; default to multi-lang
        tess_lang = hint_language or "en"
        tess_text = _ocr_tesseract(preprocessed, tess_lang)

        # Pick the longer result (generally more accurate)
        if len(easyocr_text) > len(tess_text) * 1.2:
            raw_text = easyocr_text
            engine_used = "easyocr"
        else:
            raw_text = tess_text
            engine_used = "tesseract"

        if not raw_text.strip():
            # Both engines returned nothing — could be a blank/illegible image
            warnings.append(
                "No text detected. The image may be blurry, rotated, or have no readable text."
            )
            return {
                "text": "",
                "language": hint_language or "en",
                "confidence": 0,
                "engine": engine_used,
                "warnings": warnings,
            }

        # Detect language from extracted text
        if hint_language:
            lang_info = {"language": hint_language, "confidence": 1.0}
        else:
            lang_info = detect_language(raw_text)

        # Clean the text
        clean_result = clean_text(raw_text)
        warnings.extend(clean_result.get("warnings", []))

        return {
            "text": clean_result["text"],
            "language": lang_info["language"],
            "language_name": lang_info.get("language_name", ""),
            "confidence": lang_info.get("confidence", 0.8),
            "engine": engine_used,
            "warnings": warnings,
            "truncated": clean_result.get("truncated", False),
        }

    except ValueError as e:
        logger.warning(f"OCR preprocessing error: {e}")
        return {"text": "", "language": "en", "confidence": 0, "warnings": [str(e)]}
    except Exception as e:
        logger.error(f"Unexpected OCR error: {e}")
        return {
            "text": "",
            "language": "en",
            "confidence": 0,
            "warnings": ["OCR processing failed. Please try a clearer image."],
        }
