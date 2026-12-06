# TT-Translation

Progressive-reveal reading tool for learning German from real texts (emails, letters, etc.).

Paste a German text → it is split into blocks → each block is translated with DeepL → English words are revealed in **content-word priority order** (names, longer words, and non-function words first).

## Features (current)

- Paste text
- Automatic block/sentence splitting
- DeepL translation
- Content-word-priority progressive reveal
- Next-sentence navigation
- Keyboard shortcuts (Space / Enter to reveal, Right arrow for next block)

## Installation

```bash
pip install -r requirements.txt
```

Set your DeepL API key (free Developer plan is sufficient for personal use):

```bash
export DEEPL_API_KEY="your-key-here"
```

## Run (desktop)

```bash
python -m tt_translation
```

## Project structure

```
tt_translation/
├── __init__.py
├── __main__.py
├── splitter.py       # Text → blocks
├── reveal.py         # Content-word priority logic
├── translator.py     # DeepL wrapper
└── app_tkinter.py    # Desktop UI
requirements.txt
```

The core modules (`splitter`, `reveal`, `translator`) are UI-independent, so a Jupyter/ipywidgets or Streamlit interface can be added later without changing the logic.

## Controls

| Action              | Keyboard          | Button              |
|---------------------|-------------------|---------------------|
| Reveal next word    | Space or Enter    | Reveal next word    |
| Next block          | Right arrow       | Next sentence →     |
| Click English area  | —                 | also reveals        |

## License

GNU General Public License v3
