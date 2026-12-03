# Mini-Copilot

A small next-word predictor for Python code, built for COSC 329 (UBC Okanagan).
You type code, and it suggests the five most likely next identifiers or keywords,
even halfway through a word (`for i in ran` → `range`).

It compares two classic statistical models, trained on real open-source code:

- **Word n-gram:** predicts the next token from the previous n-1 tokens.
- **Letter n-gram:** predicts the next character from the previous n-1 characters,
  and builds whole words letter by letter with a beam search.

Both use **stupid backoff** (factor 0.4): if a long context was never seen in
training, the model falls back to a shorter one, so no suggestion gets a score of zero.
The core idea is the Markov assumption from class: the next word is treated as
depending only on the last few tokens.

The copilot is aimed at **students**. Besides 10 widely used libraries, the
training data includes two MIT-licensed collections of student-style code
(TheAlgorithms/Python and geekcomputers/Python).

## Requirements

- Windows, macOS or Linux with **Python 3.12** (the tokenizer handles Python 3.12 f-strings)
- `git` (to download the corpus)
- `numpy` (the only package outside the standard library)
- About 2 GB of free RAM and 1 GB of disk space

```
pip install numpy
```

## How to run (in this order)

| Step | Command | What it does | Time (measured) |
|---|---|---|---|
| 1 | `python download_corpus.py` | Shallow-clones the 12 repos into `data/raw/` and writes `data/sources.csv` | ~15 min (network) |
| 2 | `python prep.py` | Cleans, tokenizes and splits the code by repo; writes `data/split.json` and `data/tokens.pkl` | ~3 min |
| 3 | `python models.py` | Trains both models and prints suggestions for a few hand-typed examples | ~1 min |
| 4 | `python evaluate.py` | Tests every model at n = 1..10; writes `results.json` and `results.md` | see below |
| 5 | `python editor.py` | Opens the editor window | ~70 s to load models |

`python models.py --slice 0.1` trains on 10% of the data for a quick test.

### Using the editor

Type Python code in the box. The five suggestions update when you pause typing.

- **Tab** inserts the top suggestion (only mid-word; at the start of a line Tab still indents)
- **Double-click** a suggestion to insert it
- Switch **model** (word / letter) and **n** (1-10) at the top; the time each
  prediction took is shown on the right

## Files

| File | Purpose |
|---|---|
| `download_corpus.py` | Downloads the corpus and records repo, URL, commit, license file and `.py` count |
| `prep.py` | Skips tests/docs/examples/build/vendored folders, files over 200 KB and files that do not parse; tokenizes (strings → `<STR>`, comments dropped); splits ~70/30 by repo |
| `models.py` | `WordModel` and `LetterModel` with stupid backoff |
| `evaluate.py` | Samples cut points, scores every model and n, writes the results |
| `editor.py` | Tkinter editor showing live top-5 suggestions |
| `DECISIONS.md` | Every design choice, the options considered, and why (written before the results) |
| `SOURCES.md` | Corpus repos and their licenses |

## Data

12 repos with permissive licenses, each checked against its own LICENSE file:

- **BSD-3-Clause:** click, django, flask, numpy, pandas, scikit-learn, scrapy, sympy
- **MIT:** sqlalchemy, TheAlgorithms/Python, geekcomputers/Python
- **Apache-2.0:** requests

Exact commits are in `data/sources.csv`. The downloaded code (`data/raw/`) is not in git.

**Split:** whole repos go to either training or test, so the models are never
tested on code they have seen. Repos are shuffled with seed 329 and added to
the test set while it stays at or under 30% of the tokens.

- Train (72.0% of 7,341,956 tokens): numpy, pandas, scikit-learn, scrapy, sympy, TheAlgorithms
- Test (28.0%): sqlalchemy, requests, click, django, flask, geekcomputers

## Evaluation

- **Targets:** the next identifier or keyword at random points in the test repos.
  Pure numbers are excluded, because big number tables in some files would skew the scores.
- **Samples:** 250 cut points per test repo (1,500 in total), seed 42. Every model
  is scored on the same samples.
- **Metrics:**
  - **Top-1:** the first suggestion is the right word
  - **Top-5:** the right word is among the five suggestions
  - **Edit distance:** Levenshtein distance between the first suggestion and the
    right word, divided by the longer word's length (0 = identical, 1 = nothing in common)
  - **ms/pred:** average time per prediction
  - **OOV share:** how many target words never appear in training
- **Diagnostic:** 10% of the training repos' files (seed 329) are left out of
  training and scored separately as "held-out". Training is science and math code
  and test is mostly web code, so this shows how much of the gap comes from coding
  style rather than a bug.

## Results

From `results.md` (1,500 test cut points; margin of error about ±2.4 points
for top-5 and ±2.0 for top-1). 20.5% of test targets never appear in training
(9.2% for the held-out files).

| Model | n | Top-1 | Top-5 | Edit dist | Held-out top-1 | Held-out top-5 |
|---|---|---|---|---|---|---|
| word | 1 | 7.4% | 18.8% | 0.825 | 5.6% | 15.6% |
| word | 2 | 14.7% | 30.7% | 0.760 | 14.0% | 31.2% |
| word | 3 | 19.5% | 35.5% | 0.717 | 27.2% | 45.6% |
| word | 4 | 19.7% | **35.8%** | 0.714 | 26.8% | 46.0% |
| word | 5 | 20.1% | 35.4% | 0.710 | 27.6% | 47.6% |
| word | 6 | 20.1% | 35.3% | 0.707 | 28.4% | 47.6% |
| word | 7 | **20.3%** | 35.2% | 0.704 | 28.0% | 47.6% |
| word | 8 | 19.5% | 35.0% | 0.711 | 28.4% | 47.2% |
| word | 9 | 19.7% | 35.0% | 0.709 | 28.8% | 46.8% |
| word | 10 | 19.6% | 34.9% | 0.710 | 29.2% | 46.4% |
| letter | 1 | 0.2% | 1.7% | 0.898 | 0.0% | 0.4% |
| letter | 2 | 0.1% | 1.5% | 0.922 | 0.0% | 1.6% |
| letter | 3 | 3.7% | 10.5% | 0.873 | 3.6% | 11.6% |
| letter | 4 | 11.7% | 27.7% | 0.800 | 10.8% | 31.6% |
| letter | 5 | 14.7% | 30.9% | 0.773 | 14.8% | 37.2% |
| letter | 6 | 18.1% | 33.3% | 0.739 | 19.6% | 40.8% |
| letter | 7 | 18.4% | 34.5% | 0.735 | 20.4% | 42.4% |
| letter | 8 | 19.1% | 35.2% | 0.729 | 21.2% | 42.4% |
| letter | 9 | 18.8% | 34.5% | 0.726 | 26.4% | 44.4% |
| letter | 10 | 19.3% | 34.3% | 0.723 | 25.6% | 45.6% |

What it shows:

- The word model reaches its level by n = 3; longer contexts add almost nothing.
- The letter model needs n ≥ 6 to compete, and at n = 7-10 it ties with the word model.
- Held-out files in the training style score much higher (about 27-29% top-1 for
  the word model) than the web-style test repos (about 20%). The code works; the gap
  comes from the different coding style and the 20.5% unseen words.
- Prediction times in `results.json` are not reliable: another program ran during
  part of the word-model evaluation, and the letter model caches counts across samples.

## Known bugs and limitations

- **The letter model is weak at small n.** With n = 3 it sees only two characters,
  so it often ends words too early (`def __init__(` → `se`) or suggests the
  letters you already typed (`ran` → `ran`).
- **Training and test code differ in style.** The random split put science and math
  code in training and web/CLI code in test. Suggestions lean toward
  scientific names (`integrand`, `estimator`).
- **Large repos are more likely to end up in training**, because adding one to the
  test set would push it past 30% of the tokens.
- **Scores are not true probabilities.** Stupid backoff gives scores, not
  probabilities; the letter model's beam search rescales them at every step,
  which is an approximation.
- **Unfinished code at the end of an indented block:** when the cursor sits on a new
  line after an indented block, the editor cannot tell whether you are still inside
  the block, so it ignores the dedent.
- **No suggestions inside strings or comments**: strings become `<STR>` and
  comments are dropped during training.
- **Non-ASCII characters** become `?` in the letter model.
- **Training n-grams can cross file boundaries.** Files are joined before counting,
  so a few n-grams span the end of one file and the start of the next.
- **Slow start:** the editor retrains both models at every launch (~70 s).
- **Memory:** the letter model needs roughly 1-1.5 GB while building
  (estimated from array sizes, not measured).

## Not done yet

- AST-based model (`ast_model.py`)
- Unit tests (pytest)
- `SOURCES.md` license details

## AI assistance

This project was built with help from Claude Code (Anthropic), following a plan
and design decisions I made (see `DECISIONS.md`). I reviewed and ran all code, and
all results come from real runs.
