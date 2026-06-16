"""
app/services/pronunciation_service.py — Compare spoken text to expected text.

Uses difflib for sequence matching to identify:
- Correct words
- Skipped words
- Wrong words
- Repeated words

Optionally uses phonemizer for phoneme-level comparison.
"""
import re
from difflib import SequenceMatcher
from typing import Optional

from app.utils.logger import logger


def _tokenize(text: str) -> list[str]:
    """Split text into lowercase word tokens, removing punctuation."""
    # Handle Indic scripts (no spaces between words in some cases — use space tokenization)
    text = text.lower().strip()
    tokens = re.findall(r"[\w\u0900-\u0D7F]+", text, re.UNICODE)
    return tokens


def _get_phonemes(word: str, language: str = "en") -> Optional[str]:
    """Get phoneme string for a word using phonemizer."""
    try:
        from phonemizer import phonemize
        lang_map = {"en": "en-us", "hi": "hi", "gu": "gu", "te": "te"}
        phonemizer_lang = lang_map.get(language, "en-us")
        result = phonemize(
            [word],
            language=phonemizer_lang,
            backend="espeak",
            with_stress=False,
            njobs=1,
        )
        return result[0].strip() if result else None
    except Exception:
        return None


def compare_texts(
    expected_text: str,
    spoken_text: str,
    language: str = "en",
) -> dict:
    """
    Compare expected reading text to what the child spoke.
    
    Returns word-level analysis with:
    - accuracy_score (0.0 - 1.0)
    - words_correct, words_skipped, words_wrong, words_repeated
    - word_results: list of {word, status, position}
    - feedback: list of human-readable feedback messages
    """
    if not expected_text or not expected_text.strip():
        return {
            "accuracy_score": 0.0,
            "words_correct": 0,
            "words_skipped": 0,
            "words_wrong": 0,
            "words_repeated": 0,
            "words_total": 0,
            "word_results": [],
            "feedback": ["No expected text provided"],
            "stars": 0,
        }

    if not spoken_text or not spoken_text.strip():
        return {
            "accuracy_score": 0.0,
            "words_correct": 0,
            "words_skipped": 0,
            "words_wrong": 0,
            "words_repeated": 0,
            "words_total": 0,
            "word_results": [],
            "feedback": ["No speech detected. Please try again and speak clearly."],
            "stars": 0,
        }

    expected_tokens = _tokenize(expected_text)
    spoken_tokens = _tokenize(spoken_text)

    if not expected_tokens:
        return {
            "accuracy_score": 0.0, "words_correct": 0, "words_skipped": 0,
            "words_wrong": 0, "words_repeated": 0, "words_total": 0,
            "word_results": [], "feedback": ["Expected text has no readable words"], "stars": 0,
        }

    # Sequence matching for alignment
    matcher = SequenceMatcher(None, expected_tokens, spoken_tokens, autojunk=False)
    opcodes = matcher.get_opcodes()

    word_results = []
    words_correct = 0
    words_skipped = 0
    words_wrong = 0
    words_repeated = 0

    for tag, i1, i2, j1, j2 in opcodes:
        if tag == "equal":
            for idx, word in enumerate(expected_tokens[i1:i2]):
                word_results.append({
                    "word": word,
                    "status": "correct",
                    "position": i1 + idx,
                    "spoken": word,
                })
                words_correct += 1

        elif tag == "delete":
            # Words in expected but not in spoken = skipped
            for idx, word in enumerate(expected_tokens[i1:i2]):
                word_results.append({
                    "word": word,
                    "status": "skipped",
                    "position": i1 + idx,
                    "spoken": None,
                })
                words_skipped += 1

        elif tag == "replace":
            # Words spoken differently than expected
            expected_chunk = expected_tokens[i1:i2]
            spoken_chunk = spoken_tokens[j1:j2]

            # Detect repetitions: spoken chunk has duplicates
            seen = set()
            for idx, word in enumerate(expected_chunk):
                spoken_word = spoken_chunk[idx] if idx < len(spoken_chunk) else None
                if spoken_word and spoken_word == word:
                    status = "correct"
                    words_correct += 1
                elif spoken_word in seen:
                    status = "repeated"
                    words_repeated += 1
                elif spoken_word:
                    status = "wrong"
                    words_wrong += 1
                else:
                    status = "skipped"
                    words_skipped += 1

                word_results.append({
                    "word": word,
                    "status": status,
                    "position": i1 + idx,
                    "spoken": spoken_word,
                })
                if spoken_word:
                    seen.add(spoken_word)

        elif tag == "insert":
            # Extra words spoken (not in expected) — count as repeated if already seen
            for word in spoken_tokens[j1:j2]:
                words_repeated += 1

    # Calculate accuracy score
    total_expected = len(expected_tokens)
    accuracy = words_correct / total_expected if total_expected > 0 else 0.0
    accuracy = round(accuracy, 3)

    # Stars: 1-3 based on accuracy
    if accuracy >= 0.90:
        stars = 3
    elif accuracy >= 0.70:
        stars = 2
    else:
        stars = 1

    # Build human-readable feedback
    feedback = []
    if accuracy >= 0.95:
        feedback.append("🌟 Excellent reading! Almost perfect!")
    elif accuracy >= 0.80:
        feedback.append("😊 Great job! Keep practicing!")
    elif accuracy >= 0.60:
        feedback.append("👍 Good effort! Let's practice the tricky words.")
    else:
        feedback.append("💪 Keep trying! Practice makes perfect.")

    if words_skipped > 0:
        skipped_words = [w["word"] for w in word_results if w["status"] == "skipped"]
        feedback.append(f"Words to practice: {', '.join(skipped_words[:5])}")

    if words_wrong > 0:
        wrong_words = [w["word"] for w in word_results if w["status"] == "wrong"]
        feedback.append(f"Try saying these again: {', '.join(wrong_words[:5])}")

    return {
        "accuracy_score": accuracy,
        "words_correct": words_correct,
        "words_skipped": words_skipped,
        "words_wrong": words_wrong,
        "words_repeated": words_repeated,
        "words_total": total_expected,
        "word_results": word_results,
        "feedback": feedback,
        "stars": stars,
        "xp_earned": stars * 5 + words_correct,
    }
