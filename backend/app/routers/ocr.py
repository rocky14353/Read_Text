"""
app/routers/ocr.py — Image OCR + text processing endpoints.
"""
import base64
from typing import Optional

from fastapi import APIRouter, File, Form, Request, UploadFile

from app.core.dependencies import CurrentUserDep, DBDep
from app.core.rate_limiter import limiter
from app.schemas.ocr import OCRResponse, TextProcessRequest, TextProcessResponse
from app.services.language_service import detect_language
from app.services.ocr_service import extract_text_from_image
from app.utils.file_validator import validate_image_upload
from app.utils.text_cleaner import clean_text

router = APIRouter(prefix="/api/ocr", tags=["OCR"])


@router.post("/upload", response_model=OCRResponse)
@limiter.limit("10/minute")
async def ocr_upload(
    request: Request,
    current_user: CurrentUserDep,
    file: UploadFile = File(...),
    language_hint: Optional[str] = Form(None),
):
    """Extract text from an uploaded image file."""
    image_bytes = await validate_image_upload(file)
    result = await extract_text_from_image(image_bytes, hint_language=language_hint)
    return OCRResponse(**result)


@router.post("/camera", response_model=OCRResponse)
@limiter.limit("10/minute")
async def ocr_camera(
    request: Request,
    current_user: CurrentUserDep,
    body: dict,
):
    """
    Extract text from a base64-encoded camera frame.
    Body: { "image_base64": "...", "language_hint": "hi" }
    """
    image_b64 = body.get("image_base64", "")
    language_hint = body.get("language_hint")

    if not image_b64:
        return OCRResponse(
            text="", language="en", confidence=0,
            warnings=["No image data provided"]
        )

    try:
        # Remove data URL prefix if present
        if "," in image_b64:
            image_b64 = image_b64.split(",", 1)[1]
        image_bytes = base64.b64decode(image_b64)
    except Exception:
        return OCRResponse(
            text="", language="en", confidence=0,
            warnings=["Invalid base64 image data"]
        )

    result = await extract_text_from_image(image_bytes, hint_language=language_hint)
    return OCRResponse(**result)


@router.post("/text", response_model=TextProcessResponse)
async def process_text(body: TextProcessRequest, current_user: CurrentUserDep):
    """
    Process manually typed or pasted text:
    - Clean HTML, emojis, control chars
    - Detect language
    """
    clean_result = clean_text(body.text)
    text = clean_result["text"]

    if not text:
        return TextProcessResponse(
            text="", language="en", language_name="English",
            confidence=0, warnings=clean_result.get("warnings", [])
        )

    if body.language_hint:
        lang_info = {"language": body.language_hint, "language_name": "", "confidence": 1.0}
    else:
        lang_info = detect_language(text)

    return TextProcessResponse(
        text=text,
        language=lang_info["language"],
        language_name=lang_info.get("language_name", ""),
        confidence=lang_info.get("confidence", 0.8),
        warnings=clean_result.get("warnings", []),
        truncated=clean_result.get("truncated", False),
    )
