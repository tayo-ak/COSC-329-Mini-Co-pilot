# Pass criterion: tokens match the expected list exactly.
from prep import tokenize_source


def test_known_snippet():
    code = b'def f(x):  # comment\n    return "hi" + x\n'
    assert tokenize_source(code) == ["def", "f", "(", "x", ")", ":", "<NL>", "<INDENT>",
                                     "return", "<STR>", "+", "x", "<NL>", "<DEDENT>"]


def test_fstring_is_one_token():
    assert tokenize_source(b'y = f"a{b}c"\n') == ["y", "=", "<STR>", "<NL>"]


def test_unfinished_code():
    assert tokenize_source(b"foo(a, ", partial=True) == ["foo", "(", "a", ","]
