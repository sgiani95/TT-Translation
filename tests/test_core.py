"""Core unit tests for TT-Translation (splitter + reveal)."""

import pytest

from tt_translation.splitter import split_into_blocks
from tt_translation.reveal import (
    reveal_order,
    build_display,
    content_priority_order,
    is_function_word,
    words_to_reveal_next,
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


# ---------------------------------------------------------------------------
# Multi-language function words
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("lang,func_word,content_word", [
    ("EN", "the", "coffee"),
    ("EN-US", "during", "discussed"),
    ("DE", "der", "Durchschnitt"),
    ("FR", "le", "café"),
    ("IT", "il", "caffè"),
    ("ES", "el", "café"),
    ("PT", "o", "café"),
    ("PT-BR", "uma", "pausa"),
    ("NL", "de", "koffie"),
    ("PL", "i", "kawa"),
    ("RU", "и", "кофе"),
])
def test_is_function_word_per_language(lang, func_word, content_word):
    assert is_function_word(func_word, lang=lang)
    assert not is_function_word(content_word, lang=lang)


def test_reveal_order_italian():
    # "il caffè è buono" → content words first
    order = reveal_order("il caffè è buono", lang="IT")
    assert "caffè" in order
    assert "buono" in order
    # function word "il" should appear after a content word
    if "il" in order and "caffè" in order:
        assert order.index("caffè") < order.index("il")


def test_reveal_order_french():
    order = reveal_order("le café est bon", lang="FR")
    assert "café" in order
    assert "bon" in order
    if "le" in order and "café" in order:
        assert order.index("café") < order.index("le")


def test_reveal_order_german():
    order = reveal_order("der Kaffee ist gut", lang="DE")
    assert "Kaffee" in order
    assert "gut" in order
    if "der" in order and "Kaffee" in order:
        assert order.index("Kaffee") < order.index("der")


def test_function_word_pooling_italian():
    # After content words, remaining function words should be revealed together
    seq = reveal_order("il caffè è molto buono", lang="IT")
    # Find first function word position in the sequence
    first_func = None
    for i, w in enumerate(seq):
        if is_function_word(w, lang="IT"):
            first_func = i
            break
    if first_func is not None:
        step = words_to_reveal_next(seq, first_func, lang="IT")
        # Should reveal more than one if several function words remain
        remaining_func = sum(1 for w in seq[first_func:] if is_function_word(w, lang="IT"))
        assert step == remaining_func


def test_unknown_language_falls_back_to_english():
    # Unknown code should not crash and should treat English function words as such
    assert is_function_word("the", lang="XX")
    order = reveal_order("the quick brown fox", lang="XX")
    assert "quick" in order
    assert order.index("quick") < order.index("the")
