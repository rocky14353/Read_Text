"""
app/services/nllb_service.py — Offline translation via Meta's NLLB-200
(distilled 600M, int8-quantized) running on CTranslate2.

Why this exists: Argos Translate has NO Telugu or Gujarati models, so this
engine handles every language pair involving te/gu — and can serve as a
fallback for any pair. NLLB is many-to-many: hi→te, gu→te, en→gu all work
directly without pivoting through English.

Dependencies (already installed for faster-whisper / argostranslate):
- ctranslate2
- sentencepiece
- huggingface_hub (model download on first use, ~620 MB, cached forever)

Memory: ~700 MB RAM when loaded (int8, CPU). Loaded lazily on first request.
"""
import asyncio
import re
import threading
from pathlib import Path
from typing import Optional

from app.config import get_settings
from app.utils.logger import logger

settings = get_settings()

# Hugging Face repo with the pre-converted CTranslate2 int8 model
NLLB_REPO = "JustFrederik/nllb-200-distilled-600M-ct2-int8"

# Our app language codes -> NLLB / FLORES-200 codes
NLLB_LANG_CODES = {
    "en": "eng_Latn",
    "hi": "hin_Deva",
    "gu": "guj_Gujr",
    "te": "tel_Telu",
}

_translator = None
_tokenizer = None
_load_lock = threading.Lock()
_load_failed: Optional[str] = None


def is_supported(from_lang: str, to_lang: str) -> bool:
    """True if both languages are covered by NLLB."""
    return from_lang in NLLB_LANG_CODES and to_lang in NLLB_LANG_CODES


def _download_model() -> Path:
    """Download (or reuse cached) NLLB model files. Returns local dir."""
    from huggingface_hub import snapshot_download

    target_dir = Path(settings.model_cache_dir) / "nllb-200-distilled-600M-ct2-int8"
    target_dir.mkdir(parents=True, exist_ok=True)

    logger.info(f"Ensuring NLLB model is downloaded to {target_dir} ...")
    path = snapshot_download(
        repo_id=NLLB_REPO,
        local_dir=str(target_dir),
        # Only the files CTranslate2 needs (skip HF tokenizer.json etc.)
        allow_patterns=["model.bin", "config.json", "sentencepiece.bpe.model",
                        "shared_vocabulary.txt"],
    )
    return Path(path)


def _load():
    """Load translator + tokenizer once (thread-safe)."""
    global _translator, _tokenizer, _load_failed
    if _translator is not None:
        return
    with _load_lock:
        if _translator is not None:
            return
        try:
            import ctranslate2
            import sentencepiece as spm

            model_dir = _download_model()
            logger.info("Loading NLLB translator (int8, CPU)...")
            translator = ctranslate2.Translator(
                str(model_dir),
                device="cpu",
                compute_type="int8",
                inter_threads=1,
                intra_threads=4,
            )
            tokenizer = spm.SentencePieceProcessor()
            tokenizer.Load(str(model_dir / "sentencepiece.bpe.model"))

            _translator = translator
            _tokenizer = tokenizer
            _load_failed = None
            logger.info("NLLB translator ready")
        except Exception as e:
            _load_failed = str(e)
            logger.error(f"NLLB load failed: {e}")
            raise


def _split_sentences(text: str) -> list[str]:
    """
    Split text into sentence-ish chunks so NLLB gets short inputs
    (quality and speed are much better per sentence).
    Handles Latin (.!?) and Indic danda (।) punctuation.
    """
    parts = re.split(r"(?<=[.!?।॥])\s+", text.strip())
    # Re-merge tiny fragments with the previous chunk
    chunks: list[str] = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if chunks and len(part) < 4:
            chunks[-1] += " " + part
        else:
            chunks.append(part)
    return chunks or [text.strip()]


def _translate_sync(text: str, from_lang: str, to_lang: str) -> str:
    """Blocking translation. Call via executor from async code."""
    _load()
    assert _translator is not None and _tokenizer is not None

    src_code = NLLB_LANG_CODES[from_lang]
    tgt_code = NLLB_LANG_CODES[to_lang]

    sentences = _split_sentences(text)

    # NLLB input format: [src_lang_token] + subword tokens + ["</s>"]
    batch = []
    for sentence in sentences:
        tokens = _tokenizer.EncodeAsPieces(sentence)
        batch.append([src_code] + tokens + ["</s>"])

    results = _translator.translate_batch(
        batch,
        target_prefix=[[tgt_code]] * len(batch),
        beam_size=2,            # small beam: fast on CPU, fine for short text
        max_decoding_length=256,
        no_repeat_ngram_size=3,
    )

    outputs = []
    for result in results:
        hypothesis = result.hypotheses[0]
        # Strip the leading target language token before decoding
        if hypothesis and hypothesis[0] == tgt_code:
            hypothesis = hypothesis[1:]
        outputs.append(_tokenizer.DecodePieces(hypothesis))

    return " ".join(outputs).strip()


async def translate(text: str, from_lang: str, to_lang: str) -> str:
    """
    Async wrapper. Returns translated text.
    Raises RuntimeError if the model cannot be loaded (e.g. no internet
    on very first use before the model has been downloaded).
    """
    if not is_supported(from_lang, to_lang):
        raise RuntimeError(f"NLLB does not support {from_lang}->{to_lang}")
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, _translate_sync, text, from_lang, to_lang)


def warmup_in_background():
    """Optionally pre-load the model so the first translation is fast."""
    def _bg():
        try:
            _load()
        except Exception:
            pass  # Will retry (and surface the error) on first real request
    threading.Thread(target=_bg, daemon=True).start()
