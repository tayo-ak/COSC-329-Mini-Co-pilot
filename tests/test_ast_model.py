# Pass criterion: only valid words are returned, keywords the grammar forbids are
# left out, and broken code never crashes the model.
import pytest

from ast_model import allowed_keywords, closing_text, find_placeholder
from models import is_word
from prep import tokenize_source


def keywords_after(code):
    closing = closing_text(tokenize_source(code.encode(), partial=True))
    return allowed_keywords(find_placeholder(code.encode(), closing))


def test_obvious_next_word(ast_toy):
    assert ast_toy.predict("for i in ")[0] == "range"


def test_grammar_check(ast_toy):
    inside_call = keywords_after("x = foo(")
    assert {"not", "lambda", "None"} <= inside_call
    assert not {"return", "def", "class", "import"} & inside_call
    assert "for" in ast_toy.predict("", topk=20)
    assert "for" not in ast_toy.predict("x = foo(", topk=20)


@pytest.mark.parametrize("code", ["", "x ) ( = ]] ", "def f(", "class A:\n    def ", "s = 'abc ",
                                  "if x\n  y:\n z ", "'''open ", "\x00 ", "é = ", "((((("])
def test_broken_code(ast_toy, code):
    guesses = ast_toy.predict(code)
    assert len(guesses) <= 5 and all(is_word(g) for g in guesses)
