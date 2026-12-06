"""DeepL translation wrapper for TT-Translation."""

from __future__ import annotations

import os
from typing import Optional

try:
    import deepl
except ImportError:
    deepl = None  # type: ignore


class DeepLTranslator:
    """Thin wrapper around the official DeepL Python client."""

    def __init__(self, api_key: Optional[str] = None):
        if deepl is None:
            raise ImportError(
                "The 'deepl' package is required. Install it with: pip install deepl"
            )
        key = api_key or os.getenv("DEEPL_API_KEY")
        if not key:
            raise ValueError(
                "DeepL API key required. Set DEEPL_API_KEY environment variable "
                "or pass api_key= explicitly."
            )
        self._client = deepl.DeepLClient(key)

    def translate(self, text: str, target_lang: str = "EN-US") -> str:
        """Translate a single string. Returns the translated text."""
        if not text or not text.strip():
            return ""
        result = self._client.translate_text(text, target_lang=target_lang)
        return result.text

    def translate_blocks(self, blocks: list[str], target_lang: str = "EN-US") -> list[str]:
        """Translate a list of blocks. Returns translations in the same order."""
        return [self.translate(block, target_lang) for block in blocks]

    def test_connection(self) -> bool:
        """Quick connectivity check. Raises on failure."""
        self.translate("Hallo")
        return True
