# Pass criterion: no repo or file is in both train and test, and the split is
# about 70/30 (65-75% of tokens in training).
import json

from conftest import ROOT
from prep import choose_test_repos

SPLIT = json.loads((ROOT / "data" / "split.json").read_text())


def test_no_overlap():
    assert not set(SPLIT["train"]) & set(SPLIT["test"])
    train, test = ({f for r in SPLIT[side] for f in SPLIT["files"][r]} for side in ("train", "test"))
    assert train and test and not train & test


def test_ratio():
    counts = SPLIT["token_counts"]
    share = sum(counts[r] for r in SPLIT["train"]) / sum(counts.values())
    assert 0.65 <= share <= 0.75


def test_same_seed_gives_same_split():
    assert sorted(choose_test_repos(SPLIT["token_counts"])[1]) == sorted(SPLIT["test"])
