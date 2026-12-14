# Pass criterion: suggestions appear after typing, every model can be selected,
# and Tab completes a word. Uses toy models; see editor_checklist.md for the real ones.
import time
import tkinter as tk

import pytest

import editor


@pytest.fixture(scope="module")
def root():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display")
    yield root
    root.destroy()


@pytest.fixture
def app(monkeypatch, root, word, letter, ast_toy):
    monkeypatch.setattr(editor.Editor, "load_models", lambda self: self.models.update(
        ast=ast_toy, word=word, letter=letter))
    window = tk.Toplevel(root)
    yield editor.Editor(window)
    window.destroy()


def type_code(app, code):
    app.text.delete("1.0", "end")
    app.text.insert("1.0", code)
    app.schedule()
    end = time.time() + 0.4
    while time.time() < end:
        app.text.update()
        time.sleep(0.01)
    return app.box.get(0, "end")


@pytest.mark.parametrize("name", editor.MODELS)
def test_suggestions_for_each_model(app, name):
    app.model_var.set(name)
    app.n_var.set(5)
    assert type_code(app, "for i in ")[0] == "1. range"
    assert app.status.cget("text").startswith(name)


def test_tab_completes(app):
    type_code(app, "for i in ra")
    assert app.accept_top(None) == "break"
    assert app.text.get("1.0", "end-1c") == "for i in range"
