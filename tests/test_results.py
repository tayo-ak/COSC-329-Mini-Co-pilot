# Pass criterion: on the 1,500 cut points, the best model beats a baseline that
# always suggests the most common words (the word model at n = 1).
import json

from conftest import ROOT
from evaluate import best_model

SCORES = json.loads((ROOT / "results" / "results.json").read_text())["scores"]
SAMPLES = json.loads((ROOT / "data" / "samples.json").read_text())
SPLIT = json.loads((ROOT / "data" / "split.json").read_text())


def test_cut_points():
    assert [len(SAMPLES[repo]) for repo in SPLIT["test"]] == [250] * 6


def test_every_model_was_scored():
    n_values = [str(n) for n in range(1, 11)]
    assert list(SCORES["word"]) == list(SCORES["letter"]) == n_values
    assert list(SCORES["ast"]) == ["-"]


def test_best_model_beats_baseline():
    best, baseline = best_model(SCORES)[0][0], SCORES["word"]["1"]["test"]
    assert best["top1"] > baseline["top1"]
    assert best["top5"] > baseline["top5"]
    assert best["edit"] < baseline["edit"]
