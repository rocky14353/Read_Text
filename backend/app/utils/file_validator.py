"""
app/utils/file_validator.py — Validate uploaded files for type, size, and integrity.
"""
import imghdr
from pathlib import Path

from fastapi import UploadFile

from app.config import get_settings
from app.core.exceptions import FileTooLargeError, UnsupportedFileTypeError

settings = get_settings()

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": [".jpg", ".jpeg"],
    "image/png": [".png"],
    "image/webp": [".webp"],
}

ALLOWED_AUDIO_TYPES = {
    "audio/webm": [".webm"],
    "audio/ogg": [".ogg"],
    "audio/wav": [".wav"],
    "audio/mpeg": [".mp3"],
}


async def validate_image_upload(file: UploadFile) -> bytes:
    """
    Validate an uploaded image file.
    - Checks MIME type and extension
    - Checks file size
    - Reads and returns content
    Raises appropriate HTTP exceptions on failure.
    """
    # Check MIME type
    content_type = file.content_type or ""
    if content_type not in ALLOWED_IMAGE_TYPES:
        raise UnsupportedFileTypeError(list(ALLOWED_IMAGE_TYPES.keys()))

    # Check extension
    suffix = Path(file.filename or "").suffix.lower()
    allowed_exts = ALLOWED_IMAGE_TYPES.get(content_type, [])
    if suffix not in allowed_exts:
        raise UnsupportedFileTypeError(allowed_exts)

    # Read and check size
    content = await file.read()
    if len(content) > settings.max_file_size_bytes:
        raise FileTooLargeError(settings.max_file_size_mb)

    if len(content) < 100:
        from app.core.exceptions import ValidationError
        raise ValidationError("Uploaded file appears to be empty or corrupted")

    return content


async def validate_audio_upload(file: UploadFile) -> bytes:
    """Validate an uploaded audio file."""
    content_type = file.content_type or "audio/webm"  # Default for browser recordings

    # Be lenient with browser-recorded audio content types
    if not any(ct in content_type for ct in ["audio", "video/webm"]):
        raise UnsupportedFileTypeError(list(ALLOWED_AUDIO_TYPES.keys()))

    content = await file.read()
    if len(content) > settings.max_file_size_bytes:
        raise FileTooLargeError(settings.max_file_size_mb)

    if len(content) < 100:
        from app.core.exceptions import ValidationError
        raise ValidationError("Audio file appears to be empty or too short")

    return content
