"""AST model: suggests the words most often used at the same place in the syntax tree.

Run:  python ast_model.py   (train, save data/ast_model.pkl, print examples)
"""
import json
import keyword
import pickle
import random
import time
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import tree_sitter_python
from tree_sitter import Language, Parser

from models import BACKOFF, is_word
from prep import tokenize_source

TRAIN_SAMPLES = 100_000 
TRAIN_SEED = 329        
CACHE = Path("data/ast_model.pkl")

LANGUAGE = Language(tree_sitter_python.language())
PARSER = Parser(LANGUAGE)
PLACEHOLDER = "PLACEHOLDER_"
CLOSER = {"(": ")", "[": "]", "{": "}"}
LINE_BREAKS = {"<NL>", "<INDENT>", "<DEDENT>"}
HEADERS = {"if", "elif", "else", "for", "while", "with", "def", "class", "try",
           "except", "finally", "async"}  # lines that need a ":"
KEYWORDS = frozenset(keyword.kwlist)
NODE_NAMES = {"None": "none", "True": "true", "False": "false"}


def closing_text(tokens):
    """Closing brackets, plus ":" for an unfinished header, so the last line can parse."""
    brackets, first, has_colon = [], None, False
    for t in tokens:
        if t in LINE_BREAKS and not brackets:
            first, has_colon = None, False
            continue
        if first is None:
            first = t
        if t in CLOSER:
            brackets.append(CLOSER[t])
        elif brackets and t == brackets[-1]:
            brackets.pop()
        elif t == ":" and not brackets:
            has_colon = True
    return "".join(reversed(brackets)) + (":" if first in HEADERS and not has_colon else "")


def find_placeholder(before, closing):
    """Parse the unfinished code and return the placeholder's node."""
    tree = PARSER.parse(before + (PLACEHOLDER + closing).encode())
    return tree.root_node.descendant_for_byte_range(len(before), len(before) + len(PLACEHOLDER))


def label(node):
    """Node type, or <START> if there is no node."""
    return node.type if node is not None else "<START>"


def last_leaf(node):
    while node is not None and node.child_count:
        node = node.children[-1]
    return node


def describe(leaf):
    """Keys for the cursor position, most specific first."""
    node = leaf
    while node.parent and node.parent.parent and node.parent.start_byte == node.start_byte:
        node = node.parent  # largest node starting at the cursor
    before = label(last_leaf(node.prev_sibling))
    if node.parent and node.parent.type in ("block", "module"):
        before = "line after " + label(node.prev_sibling)
    path = []
    up = node.parent
    while up and len(path) < 3:
        path.append(up.type)
        up = up.parent
    return [(before, *path[:k]) for k in range(len(path), -1, -1)]


def allowed_keywords(leaf):
    """Keywords Python's grammar accepts at the cursor."""
    beside = leaf.prev_sibling
    if (leaf.parent.type == "ERROR" or (beside and beside.type == "ERROR")
            or leaf.parse_state >= LANGUAGE.parse_state_count):
        return KEYWORDS  # state is unreliable after an error
    legal = set(LANGUAGE.lookahead_iterator(leaf.parse_state).names())
    return {k for k in KEYWORDS if NODE_NAMES.get(k, k) in legal}


def count_file(job):
    """(position, next word) pairs for the sampled tokens of one file."""
    path, picks = job
    raw = open(f"data/raw/{path}", "rb").read()
    tokens = tokenize_source(raw, with_pos=True)
    lines = raw.decode("utf-8", errors="replace").split("\n")
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line.encode()) + 1)
    code = "\n".join(lines).encode()
    words = [i for i, (t, _) in enumerate(tokens) if is_word(t)]
    names = [t for t, _ in tokens]
    out = []
    if not words:
        return out
    for share in picks:
        i = words[int(share * len(words))]
        row, col = tokens[i][1]
        offset = starts[row - 1] + len(lines[row - 1][:col].encode())
        leaf = find_placeholder(code[:offset], closing_text(names[:i]))
        out.append((describe(leaf), names[i]))
    return out


class ASTModel:
    check_grammar = True  # block keywords that are not legal here

    def __init__(self, files, train_tokens, samples=TRAIN_SAMPLES):
        """train_tokens: used for <UNK> and the overall word counts."""
        counts = Counter(t for t in train_tokens if is_word(t))
        self.unigram = {w: c for w, c in counts.items() if c > 1}  # seen once -> <UNK>
        self.total = sum(counts.values())
        self.positions = defaultdict(Counter)
        for found in self._sample(files, samples):
            for keys, word in found:
                for key in keys:
                    self.positions[key][word if word in self.unigram else "<UNK>"] += 1
        self.positions = dict(self.positions)

    @staticmethod
    def _sample(files, samples):
        """Parse random positions in parallel; bigger files get more."""
        rng = random.Random(TRAIN_SEED)
        sizes = [Path(f"data/raw/{f}").stat().st_size for f in files]
        picks = defaultdict(list)
        for f in rng.choices(files, weights=sizes, k=samples):
            picks[f].append(rng.random())
        with ProcessPoolExecutor() as pool:
            yield from pool.map(count_file, sorted(picks.items()), chunksize=8)

    def predict(self, context, n=None, topk=5, prefix=""):
        """context: all the code before the cursor. n is ignored."""
        tokens = tokenize_source(context.encode(), partial=True)
        leaf = find_placeholder(context.encode(), closing_text(tokens))
        banned = KEYWORDS - allowed_keywords(leaf) if self.check_grammar else frozenset()
        score, weight = {}, 1.0
        for key in describe(leaf):
            self._add(score, self.positions.get(key, {}), weight, prefix, banned)
            weight *= BACKOFF
        if len(score) < topk:
            self._add(score, self.unigram, weight, prefix, banned)
        return sorted(score, key=lambda w: (-score[w], w))[:topk]

    @staticmethod
    def _add(score, counts, weight, prefix, banned):
        """Score new words with weight * count / total."""
        total = sum(counts.values())
        for word, c in counts.items():
            if (word not in score and word not in banned and word != "<UNK>"
                    and word.startswith(prefix)):
                score[word] = weight * c / total


def load_ast_model(files, train_tokens):
    """Read the model from CACHE, or train and save it."""
    if CACHE.exists():
        with open(CACHE, "rb") as f:
            model = ASTModel.__new__(ASTModel)
            model.__dict__.update(pickle.load(f))
            return model
    model = ASTModel(files, train_tokens)
    with open(CACHE, "wb") as f:
        pickle.dump(model.__dict__, f)
    return model


if __name__ == "__main__":
    from models import load_training

    split = json.load(open("data/split.json"))
    train_files = [f for repo in split["train"] for f in split["files"][repo]]
    CACHE.unlink(missing_ok=True)  # always retrain
    t0 = time.time()
    model = load_ast_model(train_files, load_training()[0])
    print(f"Trained on {TRAIN_SAMPLES:,} positions in {time.time() - t0:.0f}s: "
          f"{len(model.positions):,} different syntax positions")
    for code in ["def __init__(", "for i in ", "import ", "class A:\n    ", "x = foo(a, ",
                 "class A:\n    def f(self):\n        return self.", "x ) ( = ]] "]:
        print(f"{code!r:55} {model.predict(code)}")
