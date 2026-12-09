# TT-Translation

Progressive-reveal reading tool for learning languages from real texts (emails, letters, notes, poems, etc.).

Paste a text → it is split into blocks → each block is translated with DeepL → the translation is revealed word by word (content words first by default).

## Features

- Paste text and automatic block/sentence splitting (punctuation-aware: `. ! ? , : ;`)
- DeepL translation with selectable source and target languages
- Content-word-priority reveal (function words last) or sequential reveal
- Function-word pooling: remaining short function words appear together in one step
- Multi-language function-word lists: English, German, French, Italian, Spanish, Portuguese, Dutch, Polish, Russian
- Next / previous block navigation
- Highlight of the current block in the paste area
- Optional full translation view (collapsible)
- Settings dialog:
  - Source and target language
  - DeepL API key
  - Reveal order
  - Font size
  - Light / dark theme
- “Run example” (inside Help) loads Rilke’s *Der Panther* with default settings
- Keyboard shortcuts
- Help window

## Installation

```bash
pip install -r requirements.txt
```

Set your DeepL API key (free Developer plan is sufficient for personal use):

```bash
export DEEPL_API_KEY="your-key-here"
```

Or enter it later in Settings.

## Run

```bash
python3 run.py
```

Or from the repository root:

```bash
python -m tt_translation
```

## Keyboard shortcuts

| Action              | Key          |
|---------------------|--------------|
| Translate next word    | `t` or Enter |
| Next block          | `➡️` Right arrow  |
| Previous block      | ⬅️ Left arrow   |
| Translate (mouse)      | Click on the progressive translation |

## Project structure

```
tt_translation/
├── __init__.py
├── __main__.py
├── app_tkinter.py    # Desktop UI
├── splitter.py       # Text → blocks
├── reveal.py         # Reveal order, multi-language function words
└── translator.py     # DeepL wrapper
tests/
└── test_core.py      # Unit tests (splitter + reveal + languages)
run.py                # Direct entry point
requirements.txt
```

The core modules are UI-independent, so other front-ends (Jupyter, Streamlit, etc.) can be added later.

## Settings

Open **Settings** to change:

- Source language (default: German)
- Target language (default: English US)
- DeepL API key
- Reveal order (Content-first / Sequential)
- Font size (Small / Medium / Large)
- Theme (Light / Dark)

**Run example** (available inside Help) restores the defaults and loads Rainer Maria Rilke’s poem *Der Panther*.

## Testing

```bash
pip install pytest
pytest tests/test_core.py -v
```

Tests cover:
- Block splitting (including punctuation)
- Content-priority reveal
- Function-word detection for multiple languages
- Function-word pooling

## License

GNU General Public License v3

## Reporting issues

https://github.com/sgiani95/TT-Translation/issues
