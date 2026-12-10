"""Core word frequency analysis logic.

Refactored from the original CLI script to fix punctuation/empty-token bugs
and provide structured statistics for both the CLI and FastAPI backend.
"""

from collections import Counter
import re
from typing import Any

STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
    "has", "have", "he", "in", "is", "it", "its", "of", "on", "or", "she",
    "that", "the", "their", "them", "they", "this", "to", "was", "were",
    "will", "with", "you", "your",
}

WORD_PATTERN = re.compile(r"[a-zA-Z]+(?:'[a-zA-Z]+)?")
SENTENCE_PATTERN = re.compile(r"[^.!?]+[.!?]?")


def extract_words(text: str, ignore_stop_words: bool = False) -> list[str]:
    """Extract lowercase alphabetic words (supporting internal apostrophes)."""
    words = WORD_PATTERN.findall(text.lower())
    if ignore_stop_words:
        words = [w for w in words if w not in STOP_WORDS]
    return words


def analyze_text(
    text: str,
    top_n: int = 5,
    ignore_stop_words: bool = False,
) -> dict[str, Any]:
    """Analyze text and return word frequencies, top words, and summary metrics."""
    cleaned_text = text.strip()
    if not cleaned_text:
        return {
            "total_words": 0,
            "unique_words": 0,
            "character_count": len(text),
            "character_count_no_spaces": len(text.replace(" ", "").replace("\n", "").replace("\t", "")),
            "sentence_count": 0,
            "reading_time_seconds": 0,
            "top_words": [],
            "all_words": [],
        }

    words = extract_words(cleaned_text, ignore_stop_words=ignore_stop_words)
    total_words = len(words)
    counts = Counter(words)

    sorted_items = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    formatted = [
        {
            "word": word,
            "count": count,
            "percentage": round((count / total_words) * 100, 2) if total_words else 0.0,
        }
        for word, count in sorted_items
    ]

    clamped_top_n = max(1, min(top_n, 50))
    sentences = [s.strip() for s in SENTENCE_PATTERN.findall(cleaned_text) if s.strip()]
    reading_time_seconds = max(1, round((total_words / 200) * 60)) if total_words else 0

    return {
        "total_words": total_words,
        "unique_words": len(counts),
        "character_count": len(text),
        "character_count_no_spaces": len(re.sub(r"\s+", "", text)),
        "sentence_count": len(sentences),
        "reading_time_seconds": reading_time_seconds,
        "top_words": formatted[:clamped_top_n],
        "all_words": formatted,
    }
