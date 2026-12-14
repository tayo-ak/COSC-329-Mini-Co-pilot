"""Extra numbers for the report, on the same cut points as evaluate.py.

Outputs: results/analysis.json
Run:  python analyze.py   (after evaluate.py)
"""
import json
import re
import time

from ast_model import KEYWORDS, ASTModel
from evaluate import code_before, holdout_files
from models import LetterModel, WordModel, load_training


def context_seen(word, tokens, n):
    """True if the last n-1 tokens occur together somewhere in training."""
    ctx = [word.index.get(t, 0) for t in tokens[-(n - 1):]]
    if len(ctx) < n - 1 or 0 in ctx:  # start of a file, or an <UNK> in the context
        return False
    pos = word.order[word.starts[ctx[-1]]:word.starts[ctx[-1] + 1]]
    pos = pos[pos < len(word.ids) - 1]
    for j in range(2, len(ctx) + 1):
        pos = pos[pos - j + 1 >= 0]
        pos = pos[word.ids[pos - j + 1] == ctx[-j]]
    return len(pos) > 0


def rate(hits):
    return sum(hits) / len(hits)


def main():
    split = json.load(open("data/split.json"))
    samples = json.load(open("data/samples.json"))
    test = [s for repo in split["test"] for s in samples[repo]]
    held = holdout_files(split)
    tokens, text = load_training(exclude=held)
    files = [f for r in split["train"] for f in split["files"][r] if f not in set(held)]

    out, seconds = {}, {}
    t = time.time(); word = WordModel(tokens); seconds["word"] = time.time() - t
    t = time.time(); letter = LetterModel(text); seconds["letter"] = time.time() - t
    t = time.time(); ast = ASTModel(files, tokens); seconds["ast"] = time.time() - t
    out["training_seconds"] = seconds
    out["size"] = {"training_tokens": len(tokens), "training_characters": len(text),
                   "vocabulary": len(word.vocab), "ast_positions": len(ast.positions),
                   "word_mb": (word.ids.nbytes + word.order.nbytes) / 1e6,
                   "letter_mb": (letter.keys.nbytes + letter.next.nbytes + letter.codes.nbytes) / 1e6}

    guesses = {"word n=4": [word.predict(s["tokens_before"], 4) for s in test],
               "letter n=8": [letter.predict(s["text_before"], 8) for s in test],
               "ast": [ast.predict(code_before(s)) for s in test]}
    vocab = set(tokens)
    kinds = {"all": lambda t: True, "keywords": lambda t: t in KEYWORDS,
             "names": lambda t: t not in KEYWORDS,
             "names seen in training": lambda t: t not in KEYWORDS and t in vocab}
    out["by_type"] = {}
    for kind, keep in kinds.items():
        rows = [i for i, s in enumerate(test) if keep(s["target"])]
        out["by_type"][kind] = {"count": len(rows)}
        for name, g in guesses.items():
            out["by_type"][kind][name] = {
                "top1": rate([g[i][:1] == [test[i]["target"]] for i in rows]),
                "top5": rate([test[i]["target"] in g[i] for i in rows])}

    hit = {name: [s["target"] in g[i] for i, s in enumerate(test)] for name, g in guesses.items()}
    pairs = list(zip(hit["word n=4"], hit["ast"]))
    out["word4_vs_ast_top5"] = {"both": rate([w and a for w, a in pairs]),
                                "only word": rate([w and not a for w, a in pairs]),
                                "only ast": rate([a and not w for w, a in pairs]),
                                "either": rate([w or a for w, a in pairs])}
    out["context_seen"] = {n: rate([context_seen(word, s["tokens_before"], n) for s in test])
                           for n in range(2, 11)}
    out["unseen_word_already_in_file"] = rate(
        [s["target"] in re.findall(r"\w+", code_before(s))
         for s in test if s["target"] not in vocab])
    out["examples"] = [{"code": s["text_before"][-40:], "target": s["target"],
                        **{name: g[i][:3] for name, g in guesses.items()}}
                       for i, s in enumerate(test) if i % 50 == 0]
    json.dump(out, open("results/analysis.json", "w"), indent=1)
    print("Saved results/analysis.json")


if __name__ == "__main__":
    main()
