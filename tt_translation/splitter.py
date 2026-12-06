"""Text splitting utilities for TT-Translation."""

import re


def split_into_blocks(text: str) -> list[str]:
    """
    Split German text into short readable blocks.

    Creates a new block at:
    - sentence-ending punctuation (. ! ?)
    - commas, colons, semicolons
    - spaced hyphens / dashes
    - parentheses and quotation marks
    - blank lines
    """
    if not text or not text.strip():
        return []

    # Normalize line endings and whitespace
    text = re.sub(r'\r\n?', '\n', text.strip())
    text = re.sub(r'[ \t]+', ' ', text)

    # Punctuation that triggers a split when followed by whitespace
    # Includes German quotation marks as well
    punct = r'[,.:;!?()"„“«»]'

    # Also split on spaced hyphens/dashes (but not on word-internal hyphens)
    parts = re.split(
        rf'(?<={punct})\s+|'          # punctuation + space
        r'\s+[-—–]\s+|'               # spaced hyphen / dash
        r'\n\s*\n',                   # blank lines
        text
    )

    blocks: list[str] = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        # Clean up leftover leading punctuation
        part = re.sub(r'^[,.:;!?()"„“«»\s]+', '', part).strip()
        if part:
            blocks.append(part)

    return blocks or [text.strip()]