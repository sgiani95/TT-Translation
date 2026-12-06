"""Content-word priority reveal logic for TT-Translation."""

import re

# Common English function words (lower priority when revealing)
FUNCTION_WORDS = {
    "a", "an", "the", "as", "at", "by", "for", "from", "in", "of", "on",
    "to", "with", "and", "or", "but", "if", "that", "this", "these", "those",
    "is", "are", "was", "were", "be", "been", "being", "have", "has", "had",
    "do", "does", "did", "will", "would", "shall", "should", "can", "could",
    "may", "might", "must", "during", "after", "before", "while", "when",
    "where", "who", "what", "which", "how", "why", "not", "no", "yes",
    "it", "its", "he", "she", "they", "we", "you", "i", "me", "him", "her",
    "us", "them", "my", "your", "his", "their", "our",
}


def content_priority_order(words: list[str]) -> list[int]:
    """
    Return indices of words ordered by content-word priority (highest first).

    Scoring:
    - Capitalized words (likely proper names) get a boost
    - Longer words get a boost
    - Non-function words get a boost
    - Function words are deprioritized
    """
    scored = []
    for i, word in enumerate(words):
        clean = re.sub(r'[^\w]', '', word).lower()
        score = 0
        if clean and clean[0].isupper() and len(clean) > 1:
            score += 3  # likely proper name
        if len(clean) >= 5:
            score += 2
        if clean and clean not in FUNCTION_WORDS:
            score += 2
        if clean in FUNCTION_WORDS:
            score -= 1
        # Stable sort: higher score first, then original order
        scored.append((score, -i, i))

    scored.sort(reverse=True)
    return [idx for _, _, idx in scored]


def reveal_order(english: str) -> list[str]:
    """
    Split English text and return words in content-priority reveal order.

    Punctuation stays attached to words for display.
    """
    raw_words = english.split()
    if not raw_words:
        return []
    order = content_priority_order(raw_words)
    return [raw_words[i] for i in order]


def build_display(full_english: str, revealed_words: list[str]) -> str:
    """
    Build a display string showing revealed words in original order
    and placeholders for unrevealed words.
    """
    full_words = full_english.split()
    revealed_set = set(revealed_words)
    parts = []
    for w in full_words:
        if w in revealed_set:
            parts.append(w)
        else:
            # Placeholder roughly matching word length
            parts.append("·" * max(1, len(w) // 2))
    return " ".join(parts)
