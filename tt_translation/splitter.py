"""Text splitting utilities for TT-Translation."""

import re


def split_into_blocks(text: str) -> list[str]:
    """
    Split German text into short readable blocks.

    Creates a new block at:
    - sentence-ending punctuation (. ! ?)
    - commas
    - blank lines
    """
    if not text or not text.strip():
        return []

    # Normalize line endings and whitespace
    text = re.sub(r'\r\n?', '\n', text.strip())
    text = re.sub(r'[ \t]+', ' ', text)

    # Split on punctuation followed by space/newline, or on blank lines
    # Includes commas, colons, semicolons as well as . ! ?
    parts = re.split(r'(?<=[,.:;!?])\s+|\n\s*\n', text)

    blocks: list[str] = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        # Clean up any leftover leading punctuation/whitespace
        part = re.sub(r'^[,.:;!?\s]+', '', part).strip()
        if part:
            blocks.append(part)

    return blocks or [text.strip()]
