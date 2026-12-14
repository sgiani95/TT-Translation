# TT-Translation

Progressive translation tool for learning languages from real texts (emails, letters, notes, poems, etc.).

Paste a text → it is split into blocks → each block is translated → the translation is shown word by word (content words first by default). Text can be Spoken too.

## Screenshot

![TT-Translation with Der Panther example](docs/tt-translation-example.png)

## Features

- Paste text and automatic block/sentence splitting (punctuation-aware)
- DeepL translation (source and target language selectable)
- Content-word-priority or sequential progressive translation
- Next / previous block navigation
- Highlight of the current block in the paste area
- Optional full translation view (collapsible)
- Speak / pronunciation of the current source block (edge-tts)
- Settings dialog: source and target language, DeepL API key, translation order, font size, light / dark theme, speech rate (Normal / Slow), ”Run example”
- Keyboard shortcuts
- Help window

## Installation

```bash
pip install -r requirements.txt
```

## DeepL API key

The API key is set as an environment variable. See https://developers.deepl.com/docs/getting-started/quickstart how to get it.

### Linux / macOS

Temporary (current terminal):

```bash
export DEEPL_API_KEY="your-key-here"
```

Permanent: add the same line to `~/.bashrc`, `~/.zshrc` or `~/.profile`, then restart the terminal.

### Windows

**Command Prompt** (temporary):

```cmd
set DEEPL_API_KEY=your-key-here
```

**PowerShell** (temporary):

```powershell
$env:DEEPL_API_KEY = "your-key-here"
```

**Permanent**:

1. Open **Settings → System → About → Advanced system settings → Environment Variables**
2. Under *User variables* click **New**
3. Name: `DEEPL_API_KEY`  
   Value: your key
4. Restart the terminal or IDE

You can also paste the key into Settings for the current session only; it is never written to disk.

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
| Translate next word | `t` or Enter |
| Speak current block | `p` or 🔊 Speak button |
| Next block          | ➡️ Right arrow  |
| Previous block      | ⬅️ Left arrow   |
| Translate (mouse)   | Click on the progressive translation |

## Project structure

```
tt_translation/
├── __init__.py
├── __main__.py
├── app_tkinter.py    # Desktop UI
├── splitter.py       # Text → blocks
├── reveal.py         # Translation order and display helpers
├── pronounce.py      # edge-tts pronunciation
└── translator.py     # DeepL wrapper
run.py                # Direct entry point
requirements.txt
```

The core modules are UI-independent, so other front-ends (Jupyter, Streamlit, etc.) can be added later.

## Settings

Open **Settings** to change:

- Source language (default: German)
- Target language (default: English US)
- DeepL API key
- Translation order (Content-first / Sequential)
- Font size
- Theme (Light / Dark)
- Speech rate (Normal / Slow)

**Run example** restores the defaults and loads Rainer Maria Rilke’s poem *Der Panther*.

## Speak / Pronunciation

The current source block can be spoken aloud:

- Click the **🔊 Speak** button next to the Source label
- Or press **`p`**

The voice matches the source language selected in Settings.  
Speech rate can be set to **Normal** or **Slow** (`-25%`).

Pronunciation uses [edge-tts](https://github.com/rany2/edge-tts) (no API key required) and needs an internet connection, same as DeepL.  
`pydub` is used only to trim a short leading silence that the synthesizer sometimes adds.

## License

GNU General Public License v3

## Reporting issues
------8< ------[ cut here ;-) ]------

https://github.com/sgiani95/TT-Translation/issues
