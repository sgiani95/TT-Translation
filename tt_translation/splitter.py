"""Text splitting utilities for TT-Translation."""

import re


def split_into_blocks(text: str) -> list[str]:
    """
    Split German text into readable blocks (sentences / paragraphs).

    Handles typical email formatting: single newlines, double newlines,
    and sentence-ending punctuation.
    """
    if not text or not text.strip():
        return []

    # Normalize line endings
    text = re.sub(r'\r\n?', '\n', text.strip())

    # Split on sentence-ending punctuation or blank lines
    parts = re.split(r'(?<=[.!?])\s+|\n\s*\n', text)

    blocks: list[str] = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        # Further split any remaining multi-sentence fragments
        sub_parts = re.split(r'(?<=[.!?])\s+', part)
        for s in sub_parts:
            s = s.strip()
            if s:
                blocks.append(s)

    return blocks or [text.strip()]
