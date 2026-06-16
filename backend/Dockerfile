# ─────────────────────────────────────────────
# AI Reading Tutor — Backend Dockerfile
# Python 3.11-slim + system deps for OCR + audio
# ─────────────────────────────────────────────

FROM python:3.11-slim

# ── System dependencies ───────────────────────
RUN apt-get update && apt-get install -y --no-install-recommends \
    # Tesseract OCR + Indic language packs
    tesseract-ocr \
    tesseract-ocr-hin \
    tesseract-ocr-tel \
    tesseract-ocr-guj \
    tesseract-ocr-eng \
    # Audio processing
    ffmpeg \
    libsndfile1 \
    # Image processing
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    # Network + curl for health check
    curl \
    # Build tools for some Python packages
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# ── Working directory ─────────────────────────
WORKDIR /app

# ── Python deps (cached layer) ────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# ── Application code ──────────────────────────
COPY . .

# ── Create required directories ───────────────
RUN mkdir -p /app/model_cache/whisper \
             /app/model_cache/piper \
             /app/model_cache/argos \
             /app/data/db \
             /app/uploads \
             /app/logs

# ── Non-root user for security ────────────────
RUN useradd -m -u 1001 appuser && \
    chown -R appuser:appuser /app
USER appuser

# ── Expose port ───────────────────────────────
EXPOSE 8000

# ── Start server ──────────────────────────────
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
