"""TT-Translation — progressive reveal German reading tool."""

from .splitter import split_into_blocks
from .reveal import reveal_order, build_display, content_priority_order
from .translator import DeepLTranslator

__all__ = [
    "split_into_blocks",
    "reveal_order",
    "build_display",
    "content_priority_order",
    "DeepLTranslator",
]
