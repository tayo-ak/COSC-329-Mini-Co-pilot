"""A2: Clean the corpus, tokenize it, and split it 70/30 by repo.

Outputs:
  data/split.json  - seed, train/test repos, kept files, token counts (small, in git)
  data/tokens.pkl  - token lists per repo, a cache for the models (not in git)
Run:  python prep.py
"""
import ast
import io
import json
import pickle
import random
import tokenize
from collections import Counter
from pathlib import Path

RAW = Path("data/raw")
SKIP_DIRS = {"tests", "test", "docs", "examples", "build", "dist", "vendor", "_vendor"}
MAX_BYTES = 200 * 1024
SPLIT_SEED = 329        # my choice for shuffling repos (see DECISIONS.md)
TEST_SHARE = 0.30       # target share of tokens in the test repos


def keep_file(path):
    """True if the file is not in a skipped folder, is small enough, and parses."""
    if SKIP_DIRS & set(path.relative_to(RAW).parts[:-1]):
        return False
    if path.stat().st_size > MAX_BYTES:
        return False
    try:
        ast.parse(path.read_bytes())
    except Exception:  # SyntaxError, ValueError, RecursionError, ...
        return False
    return True


def tokenize_source(source_bytes, partial=False, with_pos=False):
    """Turn Python source into a token list: names, numbers and operators kept,
    strings -> <STR>, line ends/indent/dedent -> <NL>/<INDENT>/<DEDENT>, comments dropped.
    partial=True is for unfinished code typed in the editor: keep the tokens read
    before any error and drop the line end / dedents Python adds at end of input.
    with_pos=True returns (token, (row, col)) pairs instead of plain tokens."""
    out = []
    try:
        _read_tokens(source_bytes, out, partial)
    except (tokenize.TokenError, SyntaxError):
        if not partial:
            raise
    while partial and out and out[-1][0] == "<DEDENT>":
        out.pop()
    return out if with_pos else [t for t, _ in out]


def _read_tokens(source_bytes, out, partial):
    fstring_depth = 0  # Python 3.12 splits f-strings into pieces; we collapse them to one <STR>
    for tok in tokenize.tokenize(io.BytesIO(source_bytes).readline):
        name = tokenize.tok_name[tok.type]
        if name == "FSTRING_START":
            fstring_depth += 1
        elif name == "FSTRING_END":
            fstring_depth -= 1
            if fstring_depth == 0:
                out.append(("<STR>", tok.start))
        elif fstring_depth > 0:
            continue
        elif name in ("NAME", "NUMBER", "OP"):
            out.append((tok.string, tok.start))
        elif name == "STRING":
            out.append(("<STR>", tok.start))
        elif name == "NEWLINE":
            if not (partial and tok.string == ""):  # "" = line end Python invented at EOF
                out.append(("<NL>", tok.start))
        elif name == "INDENT":
            out.append(("<INDENT>", tok.start))
        elif name == "DEDENT":
            out.append(("<DEDENT>", tok.start))
        # COMMENT, NL (blank/continued lines), ENCODING, ENDMARKER are dropped


def choose_test_repos(token_counts):
    """Shuffle repos with a fixed seed, then walk that order and put a repo in the
    test set if it keeps the test share at or under TEST_SHARE. Held-out repos make
    this a fair supervised-learning test (class slides: ML, supervised learning)."""
    order = sorted(token_counts)
    random.Random(SPLIT_SEED).shuffle(order)
    total = sum(token_counts.values())
    test, test_tokens = [], 0
    for repo in order:
        if (test_tokens + token_counts[repo]) / total <= TEST_SHARE:
            test.append(repo)
            test_tokens += token_counts[repo]
    return order, test


def rare_word_report(train_tokens):
    """Share of vocabulary and of all tokens made up of words seen <=1, <=2, <=5 times."""
    counts = Counter(train_tokens)
    vocab, total = len(counts), sum(counts.values())
    print(f"\nTraining vocabulary: {vocab:,} distinct tokens, {total:,} tokens")
    report = {}
    for k in (1, 2, 5):
        rare = [c for c in counts.values() if c <= k]
        report[k] = (len(rare) / vocab, sum(rare) / total)
        print(f"  seen <= {k}: {report[k][0]:6.1%} of vocabulary, {report[k][1]:6.2%} of tokens")
    return report


def main():
    repos = sorted(p.name for p in RAW.iterdir() if p.is_dir())
    files, tokens = {}, {}
    print(f"{'repo':15} {'files':>6} {'skipped':>8} {'tokens':>12}")
    for repo in repos:
        all_py = sorted((RAW / repo).rglob("*.py"))
        kept = [p for p in all_py if keep_file(p)]
        toks = []
        for p in kept:
            toks += tokenize_source(p.read_bytes())
        files[repo] = [p.relative_to(RAW).as_posix() for p in kept]
        tokens[repo] = toks
        print(f"{repo:15} {len(kept):6} {len(all_py) - len(kept):8} {len(toks):12,}")

    counts = {r: len(t) for r, t in tokens.items()}
    order, test = choose_test_repos(counts)
    train = [r for r in repos if r not in test]
    total = sum(counts.values())
    test_pct = sum(counts[r] for r in test) / total
    print(f"\nShuffled order (seed {SPLIT_SEED}): {order}")
    print(f"Train ({len(train)} repos): {train}")
    print(f"Test  ({len(test)} repos): {test}")
    print(f"Tokens: train {1 - test_pct:.1%}, test {test_pct:.1%} of {total:,}")

    rare = rare_word_report([t for r in train for t in tokens[r]])

    split = {"seed": SPLIT_SEED, "train": train, "test": test,
             "token_counts": counts, "test_token_share": round(test_pct, 4),
             "rare_words": {f"<={k}": {"vocab_share": round(v, 4), "token_share": round(t, 4)}
                            for k, (v, t) in rare.items()},
             "files": files}
    Path("data/split.json").write_text(json.dumps(split, indent=1))
    with open("data/tokens.pkl", "wb") as f:
        pickle.dump(tokens, f)
    print("Saved data/split.json and data/tokens.pkl")


if __name__ == "__main__":
    main()
