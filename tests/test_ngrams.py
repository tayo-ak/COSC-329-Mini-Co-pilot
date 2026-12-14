# Pass criteria: counts and probabilities match values worked out by hand from
# tests/data/toy.py; unseen contexts still score above 0; <UNK> mapping works;
# the obvious next word comes first.
import pytest

from models import LetterModel


def score(word, context, n, target):
    return word.scores(context, n)[word.index[target]]


def test_word_counts(word, toy_tokens):
    assert len(toy_tokens) == 47
    counts = {w: word.unigram[word.index[w]] for w in ("for", "range", "i", "j", "print")}
    assert counts == {"for": 3, "range": 3, "i": 4, "j": 2, "print": 2}


def test_word_probabilities(word):
    # "for" is followed by i twice and j once
    assert score(word, ["for"], 2, "i") == pytest.approx(2 / 3)
    assert score(word, ["for"], 2, "j") == pytest.approx(1 / 3)


def test_word_backoff(word):
    # "range" never follows "for": one step back, 0.4 * 3/47
    assert score(word, ["for"], 2, "range") == pytest.approx(0.4 * 3 / 47)
    # "range range" never occurs: two steps back, 0.4 * 0.4 * 3/47
    assert score(word, ["range", "range"], 3, "range") == pytest.approx(0.16 * 3 / 47)


def test_unk(word, toy_tokens):
    assert "total" not in word.index  # seen once
    assert word.ids[toy_tokens.index("total")] == word.index["<UNK>"]
    assert word.scores(["never_seen"], 2).max() > 0
    assert "<UNK>" not in word.predict(["never_seen"], 2, topk=50)


def test_letter_probabilities():
    # "abab ac": a is followed by b twice and c once; space (1 of 7 letters) needs backoff
    s = LetterModel("abab ac").char_scores("a", 2)
    assert s[ord("b")] == pytest.approx(2 / 3)
    assert s[ord("c")] == pytest.approx(1 / 3)
    assert s[ord(" ")] == pytest.approx(0.4 * 1 / 7)


def test_obvious_next_word(word, letter):
    assert word.predict(["for", "i", "in"], 3)[0] == "range"
    assert letter.predict("for i in ", 5)[0] == "range"


def test_prefix(word):
    assert word.predict(["for", "i", "in"], 3, prefix="ra") == ["range"]


@pytest.mark.parametrize("n", range(1, 11))
def test_every_n_runs(word, letter, n):
    assert word.predict(["for", "i", "in"], n)
    assert letter.predict("for i in ", n)
