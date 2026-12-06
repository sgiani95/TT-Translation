"""Core unit tests for TT-Translation (splitter + reveal)."""

import pytest

from tt_translation.splitter import split_into_blocks
from tt_translation.reveal import (
    reveal_order,
    build_display,
    content_priority_order,
)


# ---------------------------------------------------------------------------
# Splitter
# ---------------------------------------------------------------------------

def test_empty_text():
    assert split_into_blocks("") == []
    assert split_into_blocks("   \n  ") == []


def test_simple_sentences():
    text = "Hallo. Wie geht es dir? Gut!"
    blocks = split_into_blocks(text)
    assert len(blocks) == 3
    assert blocks[0] == "Hallo."
    assert blocks[1] == "Wie geht es dir?"
    assert blocks[2] == "Gut!"


def test_commas_and_punctuation():
    text = "Hallo Rolf, wie heute besprochen, hier die Zahlen."
    blocks = split_into_blocks(text)
    assert len(blocks) >= 3
    assert any("Hallo Rolf" in b for b in blocks)
    assert any("Zahlen" in b for b in blocks)


def test_original_email_example():
    email = """Hallo Rolf,
Wie heute beim Kaffeepause besprochen, hier kurz die Zahlen.
Aufgrund der Zahlungen 2025 und 2026 ergibt sich ein Durchschnitt von circa CHF 45'000 pro Monat. Ich würde vorschlagen, dass wir diesen monatlichen Durchschnitt als Prognose verwenden.
Melde dich gerne, wenn ich dir die Details zeigen soll.
Freundliche Grüsse
Samuele"""
    blocks = split_into_blocks(email)
    # Should produce several blocks (exact count can vary slightly with rules)
    assert len(blocks) >= 6
    assert any("Hallo Rolf" in b for b in blocks)
    assert any("Prognose" in b for b in blocks)
    assert any("Samuele" in b for b in blocks)


def test_colons_and_quotes():
    text = 'Er sagte: "Das ist wichtig"; danach ging er.'
    blocks = split_into_blocks(text)
    assert len(blocks) >= 2


# ---------------------------------------------------------------------------
# Reveal
# ---------------------------------------------------------------------------

def test_reveal_order_content_priority():
    english = "As discussed today during the coffee break,"
    order = reveal_order(english)
    # Content words should appear before pure function words
    assert "discussed" in order
    assert "coffee" in order
    # Function words tend to be later
    if "the" in order and "discussed" in order:
        assert order.index("discussed") < order.index("the")


def test_build_display_partial():
    full = "As discussed today during the coffee break,"
    revealed = ["discussed", "today"]
    display = build_display(full, revealed)
    assert "discussed" in display
    assert "today" in display
    # Unrevealed words become placeholders
    assert "·" in display or "_" in display or "*" in display


def test_build_display_full():
    full = "Hello world"
    revealed = ["Hello", "world"]
    display = build_display(full, revealed)
    assert display == "Hello world"


def test_content_priority_order_indices():
    words = ["the", "quick", "brown", "fox"]
    indices = content_priority_order(words)
    assert len(indices) == 4
    assert set(indices) == {0, 1, 2, 3}
    # Longer / content words should rank higher than "the"
    assert indices.index(0) > indices.index(1)  # "the" after "quick"


def test_sequential_fallback():
    # Sequential is just split(); we test the helper still works
    english = "one two three"
    assert reveal_order(english)  # non-empty
    assert "one" in reveal_order(english)
