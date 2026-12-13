"""A4: Evaluate the word and letter models at n = 1..10, and the AST model.

Next-word prediction is treated as supervised classification (class slides: ML,
Supervised Learning pp. 10-11): the label is the next identifier/keyword, the
input is the code before it. We test only on code the models never trained on.

Groups (DECISIONS.md):
  - each of the 6 test repos: 250 cut points each (seed 42)
  - "heldout": 10% of the training repos' files (seed 329), left out of training,
    250 cut points. A diagnostic: same coding style as training, but unseen.
Outputs: results.json, results.md, data/samples.json (reused by the AST model).
Run:  python evaluate.py
"""
import json
import random
import time
from collections import defaultdict

from ast_model import ASTModel
from models import LetterModel, WordModel, is_word, load_training
from prep import tokenize_source

SAMPLE_SEED = 42
HOLDOUT_SEED = 329
PER_GROUP = 250
HOLDOUT_SHARE = 0.10
N_VALUES = range(1, 11)


def levenshtein(a, b):
    """Edit distance: fewest single-character inserts, deletes or swaps from a to b."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def norm_edit(guess, target):
    """Levenshtein distance divided by the longer word's length (0 = same, 1 = nothing in common)."""
    if not guess:
        return 1.0
    return levenshtein(guess, target) / max(len(guess), len(target))


def holdout_files(split):
    """10% of each training repo's files, chosen at random with seed 329."""
    rng = random.Random(HOLDOUT_SEED)
    held = []
    for repo in split["train"]:
        files = split["files"][repo]
        held += rng.sample(files, max(1, round(len(files) * HOLDOUT_SHARE)))
    return held


def sample_cut_points(files, rng):
    """PER_GROUP random positions whose next token is an identifier or keyword.
    Each sample keeps the tokens before it (word model) and the raw text before
    it (letter model)."""
    targets = []  # (path, token index)
    cache = {}
    for path in files:
        raw = open(f"data/raw/{path}", "rb").read()
        toks = tokenize_source(raw, with_pos=True)
        cache[path] = (raw.decode("utf-8", errors="replace"), toks)
        targets += [(path, i) for i, (t, _) in enumerate(toks) if is_word(t)]
    samples = []
    for path, i in rng.sample(targets, PER_GROUP):
        text, toks = cache[path]
        line_starts = [0] + [k + 1 for k, ch in enumerate(text) if ch == "\n"]
        row, col = toks[i][1]
        offset = line_starts[row - 1] + col
        samples.append({"file": path, "index": i, "target": toks[i][0],
                        "tokens_before": [t for t, _ in toks[max(0, i - 12):i]],
                        "text_before": text[max(0, offset - 60):offset], "offset": offset})
    return samples


def code_before(sample):
    """All the code before the cut point (the AST model needs the whole file so far)."""
    raw = open(f"data/raw/{sample['file']}", "rb").read()
    return raw.decode("utf-8", errors="replace")[:sample["offset"]]


def score(model, samples, n, contexts):
    """Top-1, top-5, mean normalized edit distance of the top-1 guess, ms per prediction."""
    top1 = top5 = edit = 0.0
    start = time.perf_counter()
    for s, context in zip(samples, contexts):
        guesses = model.predict(context, n, topk=5)
        top1 += bool(guesses) and guesses[0] == s["target"]
        top5 += s["target"] in guesses
        edit += norm_edit(guesses[0] if guesses else "", s["target"])
    k = len(samples)
    return {"top1": top1 / k, "top5": top5 / k, "edit": edit / k,
            "ms": 1000 * (time.perf_counter() - start) / k}


def main():
    split = json.load(open("data/split.json"))
    held = holdout_files(split)
    rng = random.Random(SAMPLE_SEED)
    groups = {repo: sample_cut_points(split["files"][repo], rng) for repo in split["test"]}
    groups["heldout"] = sample_cut_points(held, rng)
    json.dump(groups, open("data/samples.json", "w"))
    print("Sampled", {g: len(s) for g, s in groups.items()})

    t0 = time.time()
    train_tokens, text = load_training(exclude=held)
    vocab = set(train_tokens)
    exclude = set(held)
    train_files = [f for repo in split["train"] for f in split["files"][repo] if f not in exclude]
    # name: (model, n values to test, what the model reads before the cut point)
    models = {"word": (WordModel(train_tokens), N_VALUES, lambda s: s["tokens_before"]),
              "letter": (LetterModel(text), N_VALUES, lambda s: s["text_before"]),
              "ast": (ASTModel(train_files, train_tokens), ["-"], code_before)}  # has no n
    print(f"Trained on {len(train_tokens):,} tokens / {len(text):,} chars in {time.time() - t0:.0f}s")

    results = {"oov": {g: sum(s["target"] not in vocab for s in ss) / len(ss) for g, ss in groups.items()},
               "scores": defaultdict(dict)}
    for name, (model, n_values, get_context) in models.items():
        contexts = {g: [get_context(s) for s in ss] for g, ss in groups.items()}
        for n in n_values:
            per_group = {g: score(model, ss, n, contexts[g]) for g, ss in groups.items()}
            test = [per_group[r] for r in split["test"]]
            overall = {m: sum(r[m] for r in test) / len(test) for m in test[0]}
            results["scores"][name][n] = {"test": overall, "groups": per_group}
            print(f"{name:6} n={n:>2}  top1 {overall['top1']:.1%}  top5 {overall['top5']:.1%}  "
                  f"edit {overall['edit']:.3f}  {overall['ms']:.0f} ms  "
                  f"| heldout top1 {per_group['heldout']['top1']:.1%}", flush=True)

    json.dump(results, open("results.json", "w"), indent=1)
    write_table(results, split["test"])


def write_table(results, test_repos):
    oov_test = sum(results["oov"][r] for r in test_repos) / len(test_repos)
    lines = ["# Results", "",
             f"1,500 cut points (250 per test repo, seed 42). Share of test targets never seen "
             f"in training: {oov_test:.1%} (held-out files: {results['oov']['heldout']:.1%}).", "",
             "| Model | n | Top-1 | Top-5 | Edit dist | ms/pred | Held-out top-1 | Held-out top-5 |",
             "|---|---|---|---|---|---|---|---|"]
    for name, by_n in results["scores"].items():
        for n, r in by_n.items():
            t, h = r["test"], r["groups"]["heldout"]
            lines.append(f"| {name} | {n} | {t['top1']:.1%} | {t['top5']:.1%} | {t['edit']:.3f} | "
                         f"{t['ms']:.0f} | {h['top1']:.1%} | {h['top5']:.1%} |")
    lines += ["", "## Top-5 per group at each model's best n (by test top-5)", "",
              "| Group | " + " | ".join(results["scores"]) + " |", "|---|" + "---|" * len(results["scores"])]
    best = {m: max(by_n, key=lambda n: by_n[n]["test"]["top5"]) for m, by_n in results["scores"].items()}
    for g in list(test_repos) + ["heldout"]:
        cells = [f"{results['scores'][m][best[m]]['groups'][g]['top5']:.1%} (n={best[m]})" for m in best]
        lines.append(f"| {g} | " + " | ".join(cells) + " |")
    open("results.md", "w").write("\n".join(lines) + "\n")
    print("Saved results.json and results.md")


if __name__ == "__main__":
    main()
