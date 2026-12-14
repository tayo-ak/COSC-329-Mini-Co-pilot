# Pass criterion: identical words have edit distance 0, and all scores match
# values counted by hand.
import pytest

from evaluate import best_model, levenshtein, norm_edit, score


class FixedModel:
    def predict(self, context, n, topk=5):
        return ["range", "self"]


def test_edit_distance():
    assert norm_edit("self", "self") == 0
    assert levenshtein("kitten", "sitting") == 3
    assert norm_edit("rang", "range") == pytest.approx(1 / 5)
    assert norm_edit("", "range") == 1


def test_accuracy():
    # one first-place hit, one second-place hit, two misses
    samples = [{"target": t} for t in ("range", "self", "xxxxx", "yyyyy")]
    result = score(FixedModel(), samples, 3, [""] * 4)
    assert (result["top1"], result["top5"]) == (0.25, 0.5)


def test_best_model_rule():
    def row(top5, ms):
        return {"test": {"top5": top5, "ms": ms}}
    # letter ties with word (2 points) and is faster; ast is faster still but not tied
    scores = {"word": {"4": row(0.36, 20)}, "letter": {"8": row(0.34, 10)}, "ast": {"-": row(0.30, 1)}}
    assert best_model(scores)[0][1:] == ("letter", "8")
