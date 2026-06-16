"""
app/utils/logger.py — Centralized loguru logger configuration.
"""
import sys
from pathlib import Path

from loguru import logger

from app.config import get_settings


def setup_logger() -> None:
    """Configure loguru for structured logging to stdout and file."""
    settings = get_settings()

    # Remove default handler
    logger.remove()

    # Console handler (human-readable)
    logger.add(
        sys.stdout,
        level=settings.log_level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | "
               "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - {message}",
        colorize=True,
    )

    # File handler (JSON for log aggregators)
    log_path = Path(settings.log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger.add(
        str(log_path),
        level=settings.log_level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {name}:{function}:{line} | {message}",
        rotation="10 MB",
        retention="30 days",
        compression="gz",
    )


# Export the configured logger
__all__ = ["logger", "setup_logger"]
