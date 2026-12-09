"""Tkinter desktop UI for TT-Translation."""

from __future__ import annotations

import os
import json
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
from pathlib import Path

from .splitter import split_into_blocks
from .reveal import reveal_order, build_display, words_to_reveal_next
from .translator import DeepLTranslator
from .pronounce import speak

VERSION = "0.3.1"

DEFAULT_CONFIG_PATH = Path.home() / ".tt-translation.json"

# Supported languages (DeepL codes)
LANGUAGES = {
    "German": "DE",
    "English (US)": "EN-US",
    "English (UK)": "EN-GB",
    "French": "FR",
    "Italian": "IT",
    "Spanish": "ES",
    "Dutch": "NL",
    "Polish": "PL",
    "Portuguese": "PT-PT",
    "Russian": "RU",
}

EXAMPLE_POEM = """Der Panther
Im Jardin des Plantes, Paris

Sein Blick ist vom Vorübergehn der Stäbe
so müd geworden, dass er nichts mehr hält.
Ihm ist, als ob es tausend Stäbe gäbe
und hinter tausend Stäben keine Welt.

Der weiche Gang geschmeidig starker Schritte,
der sich im allerkleinsten Kreise dreht,
ist wie ein Tanz von Kraft um eine Mitte,
in der betäubt ein großer Wille steht.

Nur manchmal schiebt der Vorhang der Pupille
sich lautlos auf –. Dann geht ein Bild hinein,
geht durch der Glieder angespannte Stille –
und hört im Herzen auf zu sein.
"""


class TTTranslationApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("TT-Translation")
        self.root.geometry("920x820")
        self.root.minsize(700, 600)

        # Settings (defaults)
        self.source_lang = "DE"
        self.target_lang = "EN-US"
        self.reveal_mode = "content"          # content | sequential
        self.font_size = "Medium"             # Small | Medium | Large
        self.theme = "light"                  # light | dark
        self.speech_rate = "Normal"            # Normal | Slow
        self.config_path = DEFAULT_CONFIG_PATH

        self.translator: DeepLTranslator | None = None
        self.blocks: list[str] = []
        self.translations: list[str] = []
        self.reveal_sequences: list[list[str]] = []
        self.block_ranges: list[tuple[str, str]] = []
        self.current_idx = 0
        self.revealed_count = 0
        self.full_translation_visible = False

        self._build_ui()
        self._bind_keys()
        self._load_config()
        self._apply_theme()
        self._apply_font_size()
        self._update_target_label()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_ui(self):
        # Bottom navigation
        nav_frame = ttk.Frame(self.root, padding=8)
        nav_frame.pack(side="bottom", fill="x")
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(nav_frame, textvariable=self.status_var, font=("Segoe UI", 10, "bold")).pack(side="left")
        ttk.Button(nav_frame, text="← Previous", command=self.previous_sentence).pack(side="right", padx=2)
        ttk.Button(nav_frame, text="Next →", command=self.next_sentence).pack(side="right", padx=2)
        ttk.Button(nav_frame, text="Translate next word", command=self.reveal_next).pack(side="right", padx=2)

        # Top bar
        top_frame = ttk.Frame(self.root, padding=8)
        top_frame.pack(side="top", fill="x")
        ttk.Button(top_frame, text="Settings", command=self.show_settings).pack(side="right", padx=2)
        ttk.Button(top_frame, text="Help", command=self.show_help).pack(side="right", padx=2)

        # Reading section
        self.read_frame = ttk.LabelFrame(self.root, text="Reading", padding=10)
        self.read_frame.pack(side="bottom", fill="x", padx=10, pady=5)

        src_header = ttk.Frame(self.read_frame)
        src_header.pack(fill="x")
        self.source_header_label = ttk.Label(src_header, text="Source", font=("Segoe UI", 9, "bold"))
        self.source_header_label.pack(side="left")
        ttk.Button(src_header, text="🔊 Speak", command=self.speak_current).pack(side="right")
        self.german_label = tk.Label(
            self.read_frame, text="", wraplength=860, justify="left",
            font=("Segoe UI", 13), bg="white", relief="solid",
            padx=10, pady=6, anchor="nw",
        )
        self.german_label.pack(fill="x", pady=(0, 6))

        self.target_label_title = ttk.Label(self.read_frame, text="English (progressive)", font=("Segoe UI", 9, "bold"))
        self.target_label_title.pack(anchor="w")
        self.target_label = tk.Label(
            self.read_frame, text="", wraplength=860, justify="left",
            font=("Segoe UI", 13), bg="#f0f8ff", relief="solid",
            padx=10, pady=6, anchor="nw", fg="#333",
        )
        self.target_label.pack(fill="x")

        self.toggle_btn = ttk.Button(
            self.read_frame, text="▶ Show full translation", command=self.toggle_full_translation
        )
        self.toggle_btn.pack(anchor="w", pady=(6, 0))

        # Upper area
        self.upper = ttk.Frame(self.root)
        self.upper.pack(side="top", fill="both", expand=True, padx=10, pady=5)
        self.upper.columnconfigure(0, weight=1)
        self.upper.rowconfigure(0, weight=1)
        self.upper.rowconfigure(1, weight=0)

        self.paste_frame = ttk.LabelFrame(self.upper, text="Paste text", padding=8)
        self.paste_frame.grid(row=0, column=0, sticky="nsew")

        # Button first (packed at bottom so it never disappears)
        btn_frame = ttk.Frame(self.paste_frame)
        btn_frame.pack(side="bottom", fill="x", pady=(4, 0))
        ttk.Button(btn_frame, text="Process text", command=self.process_text).pack()

        # Text area takes remaining space
        self.paste_text = scrolledtext.ScrolledText(self.paste_frame, wrap="word", font=("Segoe UI", 11))
        self.paste_text.pack(side="top", fill="both", expand=True)
        self.paste_text.tag_configure("current_block", font=("Segoe UI", 11, "bold"), background="#fff3cd")

        self.full_frame = ttk.LabelFrame(self.upper, text="Full translation", padding=8)
        self.full_text = scrolledtext.ScrolledText(
            self.full_frame, wrap="word", font=("Segoe UI", 11), state="disabled"
        )
        self.full_text.pack(fill="both", expand=True)

    def _bind_keys(self):
        self.root.bind("<t>", lambda e: self.reveal_next())
        self.root.bind("<T>", lambda e: self.reveal_next())
        self.root.bind("<Return>", lambda e: self.reveal_next())
        self.root.bind("<Right>", lambda e: self.next_sentence())
        self.root.bind("<Left>", lambda e: self.previous_sentence())
        self.root.bind("<p>", lambda e: self.speak_current())
        self.root.bind("<P>", lambda e: self.speak_current())
        self.target_label.bind("<Button-1>", lambda e: self.reveal_next())

    # ------------------------------------------------------------------
    # Settings
    # ------------------------------------------------------------------
    def _load_config(self):
        """Load settings from the config file if it exists."""
        path = self.config_path
        if not path.exists():
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.source_lang = data.get("source_lang", self.source_lang)
            self.target_lang = data.get("target_lang", self.target_lang)
            self.reveal_mode = data.get("reveal_mode", self.reveal_mode)
            self.font_size = data.get("font_size", self.font_size)
            self.theme = data.get("theme", self.theme)
            self.speech_rate = data.get("speech_rate", self.speech_rate)
            # API key is never loaded from the config file
        except Exception:
            pass  # ignore broken config

    def _save_config(self):
        """Save current settings to the config file."""
        data = {
            "source_lang": self.source_lang,
            "target_lang": self.target_lang,
            "reveal_mode": self.reveal_mode,
            "font_size": self.font_size,
            "theme": self.theme,
            "speech_rate": self.speech_rate,
        }
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            self.config_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        except Exception as e:
            messagebox.showerror("Config", f"Could not save settings:\n{e}")

    def show_settings(self):
        win = tk.Toplevel(self.root)
        win.title("Settings")
        win.geometry("460x540")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        pad = {"padx": 12, "pady": 6}

        ttk.Label(win, text="Source language").grid(row=0, column=0, sticky="w", **pad)
        src_var = tk.StringVar(value=self._lang_name(self.source_lang))
        ttk.Combobox(win, textvariable=src_var, values=list(LANGUAGES.keys()), state="readonly", width=22).grid(row=0, column=1, **pad)

        ttk.Label(win, text="Target language").grid(row=1, column=0, sticky="w", **pad)
        tgt_var = tk.StringVar(value=self._lang_name(self.target_lang))
        ttk.Combobox(win, textvariable=tgt_var, values=list(LANGUAGES.keys()), state="readonly", width=22).grid(row=1, column=1, **pad)

        ttk.Label(win, text="DeepL API key").grid(row=2, column=0, sticky="w", **pad)
        key_var = tk.StringVar(value=os.getenv("DEEPL_API_KEY", ""))
        ttk.Entry(win, textvariable=key_var, width=28, show="*").grid(row=2, column=1, **pad)

        ttk.Label(win, text="Config file").grid(row=3, column=0, sticky="w", **pad)
        path_var = tk.StringVar(value=str(self.config_path))
        path_entry = ttk.Entry(win, textvariable=path_var, width=24)
        path_entry.grid(row=3, column=1, sticky="w", **pad)

        def choose_config():
            chosen = filedialog.asksaveasfilename(
                title="Config file",
                initialfile=self.config_path.name,
                initialdir=str(self.config_path.parent),
                defaultextension=".json",
                filetypes=[("JSON", "*.json"), ("All files", "*.*")],
            )
            if chosen:
                path_var.set(chosen)

        ttk.Button(win, text="…", width=3, command=choose_config).grid(row=3, column=1, sticky="e", padx=12)

        ttk.Label(win, text="Translation order").grid(row=4, column=0, sticky="w", **pad)
        reveal_var = tk.StringVar(value="Content-first" if self.reveal_mode == "content" else "Sequential")
        ttk.Combobox(win, textvariable=reveal_var, values=["Content-first", "Sequential"], state="readonly", width=22).grid(row=4, column=1, **pad)

        ttk.Label(win, text="Font size").grid(row=5, column=0, sticky="w", **pad)
        font_var = tk.StringVar(value=self.font_size)
        ttk.Combobox(win, textvariable=font_var, values=["Small", "Medium", "Large"], state="readonly", width=22).grid(row=5, column=1, **pad)

        ttk.Label(win, text="Theme").grid(row=6, column=0, sticky="w", **pad)
        theme_var = tk.StringVar(value=self.theme.capitalize())
        ttk.Combobox(win, textvariable=theme_var, values=["Light", "Dark"], state="readonly", width=22).grid(row=6, column=1, **pad)

        ttk.Label(win, text="Speech rate").grid(row=7, column=0, sticky="w", **pad)
        rate_var = tk.StringVar(value=self.speech_rate)
        ttk.Combobox(win, textvariable=rate_var, values=["Normal", "Slow"], state="readonly", width=22).grid(row=7, column=1, **pad)

        def save():
            self.source_lang = LANGUAGES.get(src_var.get(), "DE")
            self.target_lang = LANGUAGES.get(tgt_var.get(), "EN-US")
            self.reveal_mode = "content" if reveal_var.get() == "Content-first" else "sequential"
            self.font_size = font_var.get()
            self.theme = theme_var.get().lower()
            self.speech_rate = rate_var.get()
            self.config_path = Path(path_var.get()).expanduser()

            key = key_var.get().strip()
            if key:
                os.environ["DEEPL_API_KEY"] = key
                try:
                    self.translator = DeepLTranslator(api_key=key)
                    self.translator.test_connection()
                    self.status_var.set("DeepL connected")
                except Exception as e:
                    messagebox.showerror("DeepL", str(e), parent=win)

            self._save_config()
            self._apply_font_size()
            self._apply_theme()
            self._update_target_label()
            win.destroy()

        ttk.Button(win, text="Save and close", command=save).grid(row=8, column=0, columnspan=2, pady=16)

    def _lang_name(self, code: str) -> str:
        for name, c in LANGUAGES.items():
            if c == code:
                return name
        return "English (US)"

    def _update_target_label(self):
        src_name = self._lang_name(self.source_lang)
        tgt_name = self._lang_name(self.target_lang)
        self.source_header_label.config(text=f"Source: {src_name}")
        self.target_label_title.config(text=f"Target: {tgt_name} (progressive)")

    def _apply_font_size(self):
        sizes = {"Small": 11, "Medium": 13, "Large": 16}
        size = sizes.get(self.font_size, 13)
        self.german_label.config(font=("Segoe UI", size))
        self.target_label.config(font=("Segoe UI", size))
        self.paste_text.config(font=("Segoe UI", size - 2 if size > 11 else 11))

    def _apply_theme(self):
        if self.theme == "dark":
            bg, fg, eng_bg = "#2b2b2b", "#e0e0e0", "#3a3a3a"
            self.root.configure(bg=bg)
            self.german_label.config(bg="#333", fg=fg)
            self.target_label.config(bg=eng_bg, fg=fg)
            self.paste_text.config(bg="#333", fg=fg, insertbackground=fg)
            self.full_text.config(bg="#333", fg=fg)
            # Highlight that works on dark background
            self.paste_text.tag_configure(
                "current_block",
                font=("Segoe UI", 11, "bold"),
                background="#5a4a20",
                foreground="#fff3cd",
            )
        else:
            self.root.configure(bg="#f5f5f5")
            self.german_label.config(bg="white", fg="black")
            self.target_label.config(bg="#f0f8ff", fg="#333")
            self.paste_text.config(bg="white", fg="black", insertbackground="black")
            self.full_text.config(bg="white", fg="black")
            # Original light-theme highlight
            self.paste_text.tag_configure(
                "current_block",
                font=("Segoe UI", 11, "bold"),
                background="#fff3cd",
                foreground="black",
            )

    def run_example(self):
        # Reset to defaults
        self.source_lang = "DE"
        self.target_lang = "EN-US"
        self.reveal_mode = "content"
        self.font_size = "Medium"
        self.theme = "light"
        self._apply_font_size()
        self._apply_theme()
        self._update_target_label()

        self.paste_text.delete("1.0", "end")
        self.paste_text.insert("1.0", EXAMPLE_POEM)
        self.status_var.set("Example loaded — click Process text")

    # ------------------------------------------------------------------
    # Help
    # ------------------------------------------------------------------
    def show_help(self):
        win = tk.Toplevel(self.root)
        win.title("Help — TT-Translation")
        win.geometry("540x480")
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()

        # Buttons packed first at the bottom so they never disappear
        btn_frame = ttk.Frame(win)
        btn_frame.pack(side="bottom", fill="x", pady=8)
        ttk.Button(btn_frame, text="Run example", command=lambda: [self.run_example(), win.destroy()]).pack(side="left", padx=8)
        ttk.Button(btn_frame, text="Close", command=win.destroy).pack(side="right", padx=8)

        text = scrolledtext.ScrolledText(
            win, wrap="word", font=("Segoe UI", 11), padx=12, pady=12,
            relief="flat", bg="#fafafa"
        )
        text.pack(side="top", fill="both", expand=True)

        content = (
            f"TT-Translation  v{VERSION}\n\n"
            "Progressive translation tool for learning languages from real texts.\n\n"
            "How to use\n"
            "1. Paste a text and click Process text.\n"
            "2. Translate the text word by word.\n"
            "3. Move between blocks with the buttons or arrow keys.\n"
            "4. Use Settings to change languages, font, theme, etc.\n"
            "5. Run example loads Rilke’s Der Panther.\n\n"
            "Keyboard shortcuts\n"
            "  t or Enter         Translate next word\n"
            "  p                  Speak current block\n"
            "  Right arrow →      Next block\n"
            "  Left arrow ←       Previous block\n"
            "  Click on translation also translates\n\n"
            "------8< ------[ cut here ]------\n\n"
            "Report bugs or request features\n"
            "https://github.com/sgiani95/TT-Translation/issues\n"
        )
        text.insert("1.0", content)
        text.config(state="disabled")

    # ------------------------------------------------------------------
    # Translation & reveal
    # ------------------------------------------------------------------
    def process_text(self):
        if not self.translator:
            # Try to create from env
            try:
                self.translator = DeepLTranslator()
            except Exception:
                messagebox.showwarning("DeepL", "Set the API key in Settings first.")
                return

        raw = self.paste_text.get("1.0", "end").strip()
        if not raw:
            return

        self.blocks = split_into_blocks(raw)
        self.status_var.set("Translating…")
        self.root.update()

        try:
            self.translations = self.translator.translate_blocks(
                self.blocks, target_lang=self.target_lang
            )
            if self.reveal_mode == "content":
                self.reveal_sequences = [
                    reveal_order(eng, lang=self.target_lang) for eng in self.translations
                ]
            else:
                self.reveal_sequences = [eng.split() for eng in self.translations]
        except Exception as e:
            messagebox.showerror("Translation error", str(e))
            return

        self._map_block_ranges()
        self.current_idx = 0
        self.revealed_count = 0
        self.show_current()
        self._update_full_translation()

    def _map_block_ranges(self):
        self.block_ranges = []
        search_from = "1.0"
        for block in self.blocks:
            idx = self.paste_text.search(block, search_from, stopindex="end")
            if not idx:
                self.block_ranges.append(("1.0", "1.0"))
                continue
            end_idx = self.paste_text.index(f"{idx}+{len(block)}c")
            self.block_ranges.append((idx, end_idx))
            search_from = end_idx

    def _highlight_current_block(self):
        self.paste_text.tag_remove("current_block", "1.0", "end")
        if 0 <= self.current_idx < len(self.block_ranges):
            start, end = self.block_ranges[self.current_idx]
            self.paste_text.tag_add("current_block", start, end)
            self.paste_text.see(start)

    def _update_full_translation(self):
        full = "\n".join(self.translations)
        self.full_text.config(state="normal")
        self.full_text.delete("1.0", "end")
        self.full_text.insert("1.0", full)
        self.full_text.config(state="disabled")

    def toggle_full_translation(self):
        if self.full_translation_visible:
            self.full_frame.grid_remove()
            self.upper.rowconfigure(0, weight=1)
            self.upper.rowconfigure(1, weight=0)
            self.toggle_btn.config(text="▶ Show full translation")
            self.full_translation_visible = False
        else:
            self.full_frame.grid(row=1, column=0, sticky="nsew", pady=(5, 0))
            self.upper.rowconfigure(0, weight=1)
            self.upper.rowconfigure(1, weight=1)
            self.toggle_btn.config(text="▼ Hide full translation")
            self.full_translation_visible = True

    def speak_current(self):
        """Speak the current source block."""
        if not self.blocks:
            return
        text = self.blocks[self.current_idx]
        rates = {"Normal": "+0%", "Slow": "-25%"}
        rate = rates.get(self.speech_rate, "+0%")
        import threading
        threading.Thread(
            target=speak,
            args=(text, self.source_lang),
            kwargs={"rate": rate},
            daemon=True,
        ).start()

    def show_current(self):
        if not self.blocks:
            return
        self.german_label.config(text=self.blocks[self.current_idx])
        self._update_target_display()
        self._highlight_current_block()
        self.status_var.set(f"Block {self.current_idx + 1} / {len(self.blocks)}")

    def _update_target_display(self):
        if not self.reveal_sequences:
            return
        seq = self.reveal_sequences[self.current_idx]
        shown = seq[: self.revealed_count]
        display = build_display(self.translations[self.current_idx], shown)
        self.target_label.config(text=display)

    def reveal_next(self):
        if not self.reveal_sequences:
            return
        seq = self.reveal_sequences[self.current_idx]
        if self.revealed_count < len(seq):
            step = words_to_reveal_next(seq, self.revealed_count, lang=self.target_lang)
            self.revealed_count = min(self.revealed_count + step, len(seq))
            self._update_target_display()
            if self.revealed_count >= len(seq):
                self.status_var.set(
                    f"Block {self.current_idx + 1} / {len(self.blocks)} — complete"
                )
        else:
            self.status_var.set(
                f"Block {self.current_idx + 1} / {len(self.blocks)} — complete"
            )

    def next_sentence(self):
        if not self.blocks:
            return
        if self.current_idx < len(self.blocks) - 1:
            self.current_idx += 1
            self.revealed_count = 0
            self.show_current()
        else:
            self.status_var.set("End of text")

    def previous_sentence(self):
        if not self.blocks:
            return
        if self.current_idx > 0:
            self.current_idx -= 1
            self.revealed_count = 0
            self.show_current()
        else:
            self.status_var.set("Beginning of text")


def main():
    root = tk.Tk()
    TTTranslationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
