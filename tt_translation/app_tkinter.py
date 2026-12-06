"""Tkinter desktop UI for TT-Translation."""

from __future__ import annotations

import os
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox

from .splitter import split_into_blocks
from .reveal import reveal_order, build_display
from .translator import DeepLTranslator


class TTTranslationApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("TT-Translation")
        self.root.geometry("900x700")
        self.root.configure(bg="#f5f5f5")

        self.translator: DeepLTranslator | None = None
        self.blocks: list[str] = []
        self.translations: list[str] = []
        self.reveal_sequences: list[list[str]] = []
        self.current_idx = 0
        self.revealed_count = 0

        self._build_ui()
        self._bind_keys()

    def _build_ui(self):
        # API key row
        key_frame = ttk.Frame(self.root, padding=10)
        key_frame.pack(fill="x")
        ttk.Label(key_frame, text="DeepL API Key:").pack(side="left")
        self.api_key_var = tk.StringVar(value=os.getenv("DEEPL_API_KEY", ""))
        self.api_entry = ttk.Entry(
            key_frame, textvariable=self.api_key_var, width=50, show="*"
        )
        self.api_entry.pack(side="left", padx=5)
        ttk.Button(key_frame, text="Connect", command=self.connect_deepl).pack(side="left")

        # Paste area
        paste_frame = ttk.LabelFrame(self.root, text="Paste German text", padding=10)
        paste_frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.paste_text = scrolledtext.ScrolledText(
            paste_frame, height=8, wrap="word", font=("Segoe UI", 11)
        )
        self.paste_text.pack(fill="both", expand=True)
        ttk.Button(paste_frame, text="Process text", command=self.process_text).pack(pady=5)

        # Reading area
        read_frame = ttk.LabelFrame(self.root, text="Reading", padding=10)
        read_frame.pack(fill="both", expand=True, padx=10, pady=5)

        ttk.Label(read_frame, text="German", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.german_label = tk.Label(
            read_frame,
            text="",
            wraplength=840,
            justify="left",
            font=("Segoe UI", 14),
            bg="white",
            relief="solid",
            padx=10,
            pady=10,
            anchor="nw",
        )
        self.german_label.pack(fill="x", pady=(0, 10))

        ttk.Label(read_frame, text="English (progressive)", font=("Segoe UI", 9, "bold")).pack(
            anchor="w"
        )
        self.english_label = tk.Label(
            read_frame,
            text="",
            wraplength=840,
            justify="left",
            font=("Segoe UI", 14),
            bg="#f0f8ff",
            relief="solid",
            padx=10,
            pady=10,
            anchor="nw",
            fg="#333",
        )
        self.english_label.pack(fill="x")

        # Navigation
        nav_frame = ttk.Frame(self.root, padding=10)
        nav_frame.pack(fill="x")
        self.status_var = tk.StringVar(value="Ready")
        ttk.Label(nav_frame, textvariable=self.status_var).pack(side="left")
        ttk.Button(nav_frame, text="Next sentence →", command=self.next_sentence).pack(
            side="right", padx=5
        )
        ttk.Button(nav_frame, text="Reveal next word", command=self.reveal_next).pack(
            side="right"
        )

    def _bind_keys(self):
        self.root.bind("<space>", lambda e: self.reveal_next())
        self.root.bind("<Right>", lambda e: self.next_sentence())
        self.root.bind("<Return>", lambda e: self.reveal_next())
        self.english_label.bind("<Button-1>", lambda e: self.reveal_next())

    def connect_deepl(self):
        key = self.api_key_var.get().strip()
        if not key:
            messagebox.showwarning("API Key", "Please enter a DeepL API key.")
            return
        try:
            self.translator = DeepLTranslator(api_key=key)
            self.translator.test_connection()
            messagebox.showinfo("DeepL", "Connected successfully.")
            self.status_var.set("DeepL connected")
        except Exception as e:
            messagebox.showerror("DeepL error", str(e))
            self.translator = None

    def process_text(self):
        if not self.translator:
            messagebox.showwarning("DeepL", "Connect to DeepL first.")
            return
        raw = self.paste_text.get("1.0", "end").strip()
        if not raw:
            return

        self.blocks = split_into_blocks(raw)
        self.translations = []
        self.reveal_sequences = []
        self.status_var.set("Translating…")
        self.root.update()

        try:
            self.translations = self.translator.translate_blocks(self.blocks)
            self.reveal_sequences = [reveal_order(eng) for eng in self.translations]
        except Exception as e:
            messagebox.showerror("Translation error", str(e))
            return

        self.current_idx = 0
        self.revealed_count = 0
        self.show_current()
        self.status_var.set(f"Block 1 / {len(self.blocks)}")

    def show_current(self):
        if not self.blocks:
            return
        self.german_label.config(text=self.blocks[self.current_idx])
        self._update_english_display()

    def _update_english_display(self):
        if not self.reveal_sequences:
            return
        seq = self.reveal_sequences[self.current_idx]
        shown = seq[: self.revealed_count]
        display = build_display(self.translations[self.current_idx], shown)
        self.english_label.config(text=display)

    def reveal_next(self):
        if not self.reveal_sequences:
            return
        seq = self.reveal_sequences[self.current_idx]
        if self.revealed_count < len(seq):
            self.revealed_count += 1
            self._update_english_display()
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
            self.status_var.set(f"Block {self.current_idx + 1} / {len(self.blocks)}")
        else:
            self.status_var.set("End of text")


def main():
    root = tk.Tk()
    TTTranslationApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
