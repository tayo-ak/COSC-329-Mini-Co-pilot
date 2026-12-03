"""A3: Word n-gram and letter n-gram models with stupid backoff.

Markov assumption (class slides, Independence pp. 5-8, 11, 25-26): the next word
is treated as conditionally independent of everything except the previous n-1
tokens (or characters). That is what makes counting possible at all.

Run:  python models.py            (full training data)
      python models.py --slice 0.1 (first 10% of each training repo, quick test)
"""
import json
import math
import pickle
import re
import sys
import time
from collections import Counter

import numpy as np

BACKOFF = 0.4      # stupid backoff factor (DECISIONS.md)
BEAM = 8           # letter model beam width (DECISIONS.md)
MAX_WORD_LEN = 25
WORD_RE = re.compile(r"[A-Za-z_]\w*", re.ASCII)  # identifiers and keywords only


def is_word(w):
    return bool(WORD_RE.fullmatch(w))  # fullmatch: "$" would also accept a trailing "\n"


def backoff_scores(levels, unigram, size, allowed):
    """Stupid backoff. levels = next-item count arrays, longest context first.
    A candidate scores count/total at the longest context where it was seen,
    times BACKOFF for every step down. Unseen items still get a unigram score,
    so nothing gets zero unless it never appears in training."""
    score = np.zeros(size)
    filled = ~allowed
    weight = 1.0
    for counts in levels + [unigram]:
        total = counts.sum()
        if total:
            new = (counts > 0) & ~filled
            score[new] = weight * counts[new] / total
            filled |= new
        weight *= BACKOFF
    return score


class WordModel:
    """Token n-gram. Instead of storing every n-gram (tens of millions of
    entries), it keeps the training token ids and an index of where each token
    occurs, then narrows those positions one context token at a time."""

    def __init__(self, train_tokens):
        counts = Counter(train_tokens)
        self.vocab = ["<UNK>"] + sorted(w for w, c in counts.items() if c > 1)  # seen once -> <UNK>
        self.index = {w: i for i, w in enumerate(self.vocab)}
        self.ids = np.array([self.index.get(t, 0) for t in train_tokens], dtype=np.int32)
        self.order = np.argsort(self.ids, kind="stable")  # positions grouped by token id
        self.starts = np.searchsorted(self.ids[self.order], np.arange(len(self.vocab) + 1))
        self.unigram = np.bincount(self.ids, minlength=len(self.vocab))
        self.words = np.array([is_word(w) for w in self.vocab])

    def predict(self, context, n, topk=5, prefix=""):
        """context: list of tokens before the cursor. Returns up to topk words."""
        V = len(self.vocab)
        ctx = [self.index.get(t, 0) for t in context][-(n - 1):] if n > 1 else []
        allowed = self.words.copy()
        if prefix:
            allowed &= np.array([w.startswith(prefix) for w in self.vocab])
        levels = []
        if ctx:
            last = ctx[-1]
            pos = self.order[self.starts[last]:self.starts[last + 1]]
            pos = pos[pos + 1 < len(self.ids)]
            for j in range(1, len(ctx) + 1):
                if j > 1:  # keep only positions where the j-th previous token also matches
                    pos = pos[pos - j + 1 >= 0]
                    pos = pos[self.ids[pos - j + 1] == ctx[-j]]
                if len(pos) == 0:
                    break
                levels.append(np.bincount(self.ids[pos + 1], minlength=V))
        # longest context first; contexts never seen in training count as empty (pure backoff)
        levels = [np.zeros(V, int)] * (len(ctx) - len(levels)) + levels[::-1]
        score = backoff_scores(levels, self.unigram, V, allowed)
        best = np.argsort(-score)[:topk]
        return [self.vocab[i] for i in best if score[i] > 0]


class LetterModel:
    """Character n-gram on raw source. Each position gets a 63-bit key made of
    the 9 characters before it (7 bits each, most recent first). Sorting the keys
    puts all positions with the same recent context next to each other, so any
    context of length 1..9 is one binary search away."""

    def __init__(self, text):
        self.codes = np.frombuffer(text.encode("ascii", "replace"), dtype=np.uint8)  # non-ASCII -> '?'
        key = np.zeros(len(self.codes), dtype=np.uint64)
        for j in range(1, 10):
            key[j:] |= self.codes[:-j].astype(np.uint64) << np.uint64(7 * (9 - j))
        order = np.argsort(key)
        self.keys, self.next = key[order], self.codes[order]
        self.unigram = np.bincount(self.codes, minlength=128)
        # Short contexts match millions of positions, so their counts are precomputed:
        # small[1][prev] and small[2][prev2*128 + prev] give next-character counts.
        c = self.codes.astype(np.int64)
        self.small = {1: np.bincount(c[:-1] * 128 + c[1:], minlength=128**2).reshape(128, 128),
                      2: np.bincount(c[:-2] * 128**2 + c[1:-1] * 128 + c[2:],
                                     minlength=128**3).reshape(128**2, 128)}
        self.word_chars = np.array([is_word("a" + chr(c)) for c in range(128)])
        self.cache = {}

    def char_scores(self, context, n):
        """Stupid-backoff score for every possible next character."""
        tail = context[-(n - 1):] if n > 1 else ""
        if (tail, n) in self.cache:
            return self.cache[tail, n]
        recent = [min(ord(c), 127) for c in reversed(tail)]  # most recent first
        levels = []
        for k in range(len(recent), 0, -1):
            pattern = 0
            for c in recent[:k]:
                pattern = (pattern << 7) | c
            if k <= 2:
                levels.append(self.small[k][recent[1] * 128 + recent[0] if k == 2 else recent[0]])
                continue
            lo = np.uint64(pattern << (63 - 7 * k))
            hi = np.uint64((pattern + 1) << (63 - 7 * k)) if (pattern + 1) < (1 << 7 * k) else None
            a = np.searchsorted(self.keys, lo)
            b = np.searchsorted(self.keys, hi) if hi is not None else len(self.keys)
            levels.append(np.bincount(self.next[a:b], minlength=128))
        score = backoff_scores(levels, self.unigram, 128, np.ones(128, bool))
        if len(self.cache) > 200_000:
            self.cache.clear()
        self.cache[tail, n] = score
        return score

    def predict(self, context, n, topk=5, prefix=""):
        """Beam search: grow words letter by letter, keep the BEAM best partial
        words; a word is finished when a non-identifier character comes next."""
        beams, done = [(0.0, prefix)], {}
        for _ in range(MAX_WORD_LEN):
            candidates = []
            for logp, word in beams:
                s = self.char_scores(context + word, n)
                p = s / s.sum()  # stupid-backoff scores are not probabilities; normalise per step
                if is_word(word):
                    p_end = p[~self.word_chars].sum()
                    if p_end > 0:
                        done[word] = max(done.get(word, -math.inf), logp + math.log(p_end))
                for c in np.nonzero(self.word_chars & (p > 0))[0]:
                    candidates.append((logp + math.log(p[c]), word + chr(c)))
            beams = sorted(candidates, reverse=True)[:BEAM]
            best_done = sorted(done.values(), reverse=True)[:topk]
            if not beams or (len(best_done) == topk and best_done[-1] >= beams[0][0]):
                break  # scores only go down, so no open beam can beat the finished words
        return sorted(done, key=done.get, reverse=True)[:topk]


def load_training(fraction=1.0, exclude=()):
    """Training tokens and raw training text from the train repos in data/split.json.
    exclude: file paths to leave out (the held-out diagnostic files); those runs
    re-tokenize file by file, which is slower than the data/tokens.pkl cache."""
    from prep import tokenize_source
    split = json.load(open("data/split.json"))
    with open("data/tokens.pkl", "rb") as f:
        tokens = pickle.load(f)
    exclude = set(exclude)
    train_tokens, texts = [], []
    for repo in split["train"]:
        files = [p for p in split["files"][repo] if p not in exclude]
        files = files[: max(1, int(len(files) * fraction))]
        if not exclude:
            t = tokens[repo]
            train_tokens += t[: int(len(t) * fraction)]
        for path in files:
            raw = open(f"data/raw/{path}", "rb").read()
            texts.append(raw.decode("utf-8", errors="replace"))
            if exclude:
                train_tokens += tokenize_source(raw)
    return train_tokens, "\n".join(texts)


if __name__ == "__main__":
    from prep import tokenize_source

    frac = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] == "--slice" else 1.0
    t0 = time.time()
    train_tokens, text = load_training(frac)
    print(f"Loaded {len(train_tokens):,} tokens, {len(text):,} characters in {time.time() - t0:.1f}s")
    t0 = time.time(); word = WordModel(train_tokens); print(f"WordModel built in {time.time() - t0:.1f}s")
    t0 = time.time(); letter = LetterModel(text); print(f"LetterModel built in {time.time() - t0:.1f}s")

    for code in ["def __init__(", "for i in ran", "import numpy as ", "self."]:
        toks = tokenize_source(code.encode(), partial=True)
        prefix = toks.pop() if code[-1].isalnum() or code[-1] == "_" else ""
        before = code[: len(code) - len(prefix)]
        for n in (3, 10):
            t0 = time.time(); w = word.predict(toks, n, prefix=prefix); tw = time.time() - t0
            t0 = time.time(); l = letter.predict(before, n, prefix=prefix); tl = time.time() - t0
            print(f"{code!r:20} n={n:2}  word {w} ({tw*1000:.0f} ms)\n{'':26}letter {l} ({tl*1000:.0f} ms)")
