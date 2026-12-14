"""A small Tkinter editor that shows the top-5 next-word suggestions as you type.

Run:  python editor.py
"""
import json
import re
import threading
import time
import tkinter as tk
from tkinter import ttk

from ast_model import CACHE, load_ast_model
from models import LetterModel, WordModel, load_training
from prep import tokenize_source

MODELS = ("ast", "word", "letter")
DEFAULT_MODEL = "ast"    # see DECISIONS.md
DEFAULT_N = 3
PARTIAL_WORD = re.compile(r"[A-Za-z_]\w*$")


class Editor:
    def __init__(self, root):
        self.models = {}
        self.pending = None
        root.title("Mini-Copilot")

        bar = ttk.Frame(root, padding=6)
        bar.pack(fill="x")
        ttk.Label(bar, text="Model:").pack(side="left")
        self.model_var = tk.StringVar(value=DEFAULT_MODEL)
        ttk.OptionMenu(bar, self.model_var, DEFAULT_MODEL, *MODELS,
                       command=lambda _: self.update()).pack(side="left", padx=(2, 12))
        ttk.Label(bar, text="n:").pack(side="left")
        self.n_var = tk.IntVar(value=DEFAULT_N)
        self.n_box = ttk.Spinbox(bar, from_=1, to=10, width=4, textvariable=self.n_var,
                                 command=self.update)
        self.n_box.pack(side="left", padx=2)
        self.status = ttk.Label(bar, text="Loading models...")
        self.status.pack(side="right")

        self.text = tk.Text(root, width=80, height=20, font=("Consolas", 12), undo=True)
        self.text.pack(fill="both", expand=True, padx=6)
        self.text.bind("<KeyRelease>", self.schedule)
        self.text.bind("<ButtonRelease-1>", self.schedule)
        self.text.bind("<Tab>", self.accept_top)

        ttk.Label(root, text="Suggestions (Tab = insert top one, double-click = insert):",
                  padding=(6, 4, 0, 0)).pack(anchor="w")
        self.box = tk.Listbox(root, height=5, font=("Consolas", 12))
        self.box.pack(fill="x", padx=6, pady=(0, 6))
        self.box.bind("<Double-Button-1>", lambda e: self.insert(self.box.get("active")))

        threading.Thread(target=self.load_models, daemon=True).start()
        self.poll(0)

    def load_models(self):
        """Load or train the models in a background thread."""
        if CACHE.exists():
            self.models["ast"] = load_ast_model(None, None)
        tokens, text = load_training()
        self.models["word"] = WordModel(tokens)
        self.models["letter"] = LetterModel(text)
        if "ast" not in self.models:
            split = json.load(open("data/split.json"))
            files = [f for repo in split["train"] for f in split["files"][repo]]
            self.models["ast"] = load_ast_model(files, tokens)

    def poll(self, ready):
        """Check every 0.5 s whether another model is ready."""
        if len(self.models) != ready:
            self.update()
        if len(self.models) < len(MODELS):
            self.text.after(500, self.poll, len(self.models))

    def schedule(self, event=None):
        """Predict once typing pauses for 120 ms."""
        if self.pending:
            self.text.after_cancel(self.pending)
        self.pending = self.text.after(120, self.update)

    def context(self):
        """Split the code before the cursor into (code, partial word)."""
        code = self.text.get("1.0", "insert")
        m = PARTIAL_WORD.search(code)
        prefix = m.group() if m else ""
        return code[: len(code) - len(prefix)], prefix

    def update(self):
        name, n = self.model_var.get(), int(self.n_var.get())
        self.n_box.config(state="disabled" if name == "ast" else "normal")
        model = self.models.get(name)
        if model is None:
            self.status.config(text=f"Loading {name} model...")
            return
        before, prefix = self.context()
        start = time.perf_counter()
        if name == "word":
            guesses = model.predict(tokenize_source(before.encode(), partial=True), n, prefix=prefix)
        elif name == "ast":
            guesses = model.predict(before, prefix=prefix)
        else:
            guesses = model.predict(before[-60:], n, prefix=prefix)
        ms = 1000 * (time.perf_counter() - start)
        self.status.config(text=f"{name}: {ms:.0f} ms" if name == "ast" else f"{name} n={n}: {ms:.0f} ms")
        self.box.delete(0, "end")
        for i, g in enumerate(guesses, 1):
            self.box.insert("end", f"{i}. {g}")

    def insert(self, item):
        """Replace the partial word with the chosen suggestion."""
        if not item:
            return
        word = item.split(". ", 1)[1]
        _, prefix = self.context()
        self.text.delete(f"insert-{len(prefix)}c", "insert")
        self.text.insert("insert", word)
        self.text.focus_set()
        self.update()

    def accept_top(self, event):
        """Tab completes mid-word; elsewhere it still indents."""
        if self.box.size() and self.context()[1]:
            self.insert(self.box.get(0))
            return "break"  # no tab character


if __name__ == "__main__":
    root = tk.Tk()
    Editor(root)
    root.mainloop()
