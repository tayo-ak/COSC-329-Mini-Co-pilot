"""A4: Evaluate the word and letter models at n = 1..10, and the AST model.

Outputs: results/results.json, results/results.md, results/accuracy_vs_n.png, data/samples.json
Run:  python evaluate.py
      python evaluate.py --report   (rebuild the table and chart from results.json)
"""
import json
import random
import sys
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
TIE_MARGIN = 0.024  # top-5 differences below this are ties (DECISIONS.md)
SIMPLEST = ["word", "letter", "ast"]


def levenshtein(a, b):
    """Edit distance between a and b."""
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def norm_edit(guess, target):
    """Edit distance divided by the longer word's length (0 = same)."""
    if not guess:
        return 1.0
    return levenshtein(guess, target) / max(len(guess), len(target))


def holdout_files(split):
    """10% of each training repo's files."""
    rng = random.Random(HOLDOUT_SEED)
    held = []
    for repo in split["train"]:
        files = split["files"][repo]
        held += rng.sample(files, max(1, round(len(files) * HOLDOUT_SHARE)))
    return held


def sample_cut_points(files, rng):
    """PER_GROUP random positions whose next token is an identifier or keyword."""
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
    """All the code before the cut point."""
    raw = open(f"data/raw/{sample['file']}", "rb").read()
    return raw.decode("utf-8", errors="replace")[:sample["offset"]]


def score(model, samples, n, contexts):
    """Top-1, top-5, mean edit distance and ms per prediction."""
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

    json.dump(results, open("results/results.json", "w"), indent=1)
    report()


def report():
    results = json.load(open("results/results.json"))
    write_table(results, json.load(open("data/split.json"))["test"])
    plot(results)
    print("Saved results/results.md and results/accuracy_vs_n.png")


def title(name, n):
    return name if n == "-" else f"{name} n={n}"


def best_model(scores):
    """Highest top-5; ties go to the fastest model, then the simplest."""
    rows = [(r["test"], name, n) for name, by_n in scores.items() for n, r in by_n.items()]
    top = max(rows, key=lambda row: row[0]["top5"])
    tied = [row for row in rows if top[0]["top5"] - row[0]["top5"] < TIE_MARGIN]
    best = min(tied, key=lambda row: (row[0]["ms"], SIMPLEST.index(row[1])))
    return best, top, tied


def plot(results):
    """Top-5 and top-1 accuracy against n."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, muted, grid = "#191919", "#666666", "#e4e4e4"
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
    for ax, metric, heading in zip(axes, ("top5", "top1"), ("Top-5 accuracy", "Top-1 accuracy")):
        ast = 100 * results["scores"]["ast"]["-"]["test"][metric]
        ax.axhline(ast, color=muted, lw=1.5, dashes=(6, 4), label="AST model (no n)", zorder=2)
        for name, color, marker in (("word", "#257de0", "o"), ("letter", "#f47230", "s")):
            by_n = results["scores"][name]
            ax.plot([int(n) for n in by_n], [100 * r["test"][metric] for r in by_n.values()],
                    color=color, lw=2, marker=marker, ms=8, mec="white", mew=1.5, clip_on=False,
                    label=f"{name.capitalize()} n-gram", zorder=3)
        ax.text(1, ast + 0.8, f"AST {ast:.1f}%", color=ink, fontsize=9, va="bottom", ha="left",
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})
        ax.set_title(heading, color=ink, fontsize=11, loc="left")
        ax.set_xlabel("n", color=muted)
        ax.set_xticks(N_VALUES)
        ax.grid(axis="y", color=grid, lw=1)
        ax.tick_params(colors=muted, length=0)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.spines["bottom"].set_color(grid)
    axes[0].set_ylim(0, 42)
    axes[0].set_ylabel("Correct predictions (%)", color=muted)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles[1:] + handles[:1], labels[1:] + labels[:1], loc="upper center", ncol=3,
               frameon=False, labelcolor=ink)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig("results/accuracy_vs_n.png", dpi=200)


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
    (b, *best_id), (t, *top_id), tied = best_model(results["scores"])
    lines += ["", f"**Best model: {title(*best_id)}** (top-5 {b['top5']:.1%}, {b['ms']:.0f} ms). "
              f"The highest top-5 is {title(*top_id)} ({t['top5']:.1%}). {len(tied)} models are within "
              f"{100 * TIE_MARGIN:.1f} points of it, which counts as a tie, and the fastest of them wins.",
              "", "![Accuracy against n](accuracy_vs_n.png)"]
    lines += ["", "## Top-5 per group at each model's best n (by test top-5)", "",
              "| Group | " + " | ".join(results["scores"]) + " |", "|---|" + "---|" * len(results["scores"])]
    best = {m: max(by_n, key=lambda n: by_n[n]["test"]["top5"]) for m, by_n in results["scores"].items()}
    for g in list(test_repos) + ["heldout"]:
        cells = [f"{results['scores'][m][best[m]]['groups'][g]['top5']:.1%}" + ("" if best[m] == "-" else f" (n={best[m]})") for m in best]
        lines.append(f"| {g} | " + " | ".join(cells) + " |")
    open("results/results.md", "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    report() if "--report" in sys.argv else main()
