# Mini-Copilot

Mini-Copilot suggests the next word while you write Python code. Type
`for i in ran` and it offers `range`; type `def __init__(` and it offers `self`.

I built it for COSC 329 at UBC Okanagan to compare two simple statistical
language models on real code:

- a **word n-gram** model, which looks at the last few tokens, and
- a **letter n-gram** model, which looks at the last few characters and spells
  out the next word one letter at a time.

It comes with a small editor that shows the top 5 suggestions as you type.

## Getting started

You need Python 3.12, git, and numpy.

```
git clone https://github.com/tayo-ak/COSC-329-Mini-Co-pilot.git
cd COSC-329-Mini-Co-pilot
pip install numpy
```

Then run the scripts in order:

```
python download_corpus.py   # clone the 12 training repos into data/raw/ (~15 min)
python prep.py              # clean, tokenize and split the code (~3 min)
python models.py            # train both models and print a few examples (~1 min)
python evaluate.py          # score every model for n = 1 to 10
python editor.py            # open the editor (~70 s to load)
```

For a quick test on 10% of the data, use `python models.py --slice 0.1`.

## Using the editor

Type in the code box and the suggestions update when you pause. Press Tab
in the middle of a word to accept the top suggestion, or double-click any
suggestion. You can switch between the word and letter models and change n
from the bar at the top. The time each prediction took is shown on the right.

## How it works

**Data.** The models learn from 12 open-source Python projects: django,
flask, requests, click, scrapy, sqlalchemy, numpy, pandas, scikit-learn,
sympy, and two collections of student-style code, TheAlgorithms/Python and
geekcomputers/Python. I added the student code because the copilot is aimed
at students. All 12 use the MIT, BSD-3-Clause or Apache-2.0 license; see
[SOURCES.md](SOURCES.md) and `data/sources.csv` for the exact commits.

**Cleaning.** `prep.py` skips test, docs, example, build and vendored folders,
files over 200 KB, and files that don't parse. It turns the code into tokens,
replaces every string with `<STR>` and drops comments.

**Split.** Whole repos go into either the training or the test set, so the
models are never tested on code they've seen. Repos are shuffled with seed 329
and added to the test set as long as it stays under 30% of the tokens:

- Training (72%): numpy, pandas, scikit-learn, scrapy, sympy, TheAlgorithms
- Test (28%): sqlalchemy, requests, click, django, flask, geekcomputers

**Models.** Both models use the Markov assumption: the next word depends only
on the previous n-1 tokens (or characters). When a context never appeared in
training, they fall back to a shorter one with stupid backoff (factor 0.4).
Words seen only once in training are treated as unknown.

All of my design choices, and why I made them, are in
[DECISIONS.md](DECISIONS.md).

## Results

I tested on 1,500 random points in the test repos (250 per repo, seed 42),
predicting the next identifier or keyword. Numbers were left out because some
files contain large number tables that would skew the results.

- **Top-1:** the first suggestion is correct
- **Top-5:** the correct word is in the five suggestions
- **Edit distance:** how far the first suggestion is from the correct word,
  from 0 (identical) to 1 (nothing in common)

| Model | n | Top-1 | Top-5 | Edit distance |
|---|---|---|---|---|
| word | 1 | 7.4% | 18.8% | 0.825 |
| word | 2 | 14.7% | 30.7% | 0.760 |
| word | 3 | 19.5% | 35.5% | 0.717 |
| word | 4 | 19.7% | 35.8% | 0.714 |
| word | 5 | 20.1% | 35.4% | 0.710 |
| word | 6 | 20.1% | 35.3% | 0.707 |
| word | 7 | 20.3% | 35.2% | 0.704 |
| word | 8 | 19.5% | 35.0% | 0.711 |
| word | 9 | 19.7% | 35.0% | 0.709 |
| word | 10 | 19.6% | 34.9% | 0.710 |
| letter | 1 | 0.2% | 1.7% | 0.898 |
| letter | 2 | 0.1% | 1.5% | 0.922 |
| letter | 3 | 3.7% | 10.5% | 0.873 |
| letter | 4 | 11.7% | 27.7% | 0.800 |
| letter | 5 | 14.7% | 30.9% | 0.773 |
| letter | 6 | 18.1% | 33.3% | 0.739 |
| letter | 7 | 18.4% | 34.5% | 0.735 |
| letter | 8 | 19.1% | 35.2% | 0.729 |
| letter | 9 | 18.8% | 34.5% | 0.726 |
| letter | 10 | 19.3% | 34.3% | 0.723 |

With 1,500 samples the margin of error is about ±2 points, so the word model
from n = 3 up and the letter model from n = 7 up are effectively tied.

The word model barely improves after n = 3. The letter model needs a much
longer context before it catches up.

One thing stood out: the random split put mostly science and math code in
training and mostly web code in the test set. As a check, I held out 10% of
the training repos' files and scored them separately. On those, the word model
gets about 27-29% top-1 instead of about 20%. So the gap comes from the
change in coding style, not from a bug. Also, 20.5% of the words in the test
set never appear in training at all.

Full results, including per-repo scores, are in `results.md` and `results.json`.

## Known issues

- The letter model is weak at small n. At n = 3 it often stops halfway
  through a word (`se` instead of `self`) or just repeats what you typed.
- The word model can never suggest a word it didn't see in training,
  including your own variable names.
- Suggestions lean toward scientific names (`integrand`, `estimator`) because
  of what ended up in the training set.
- Large repos are more likely to land in training, since adding them to the
  test set would push it past 30%.
- No suggestions inside strings or comments.
- If the cursor is on a new line right after an indented block, the editor
  can't tell whether you're still inside the block.
- The editor retrains both models every time it starts, which takes about
  70 seconds.
- The timing numbers in `results.json` aren't reliable. Another program was
  running during part of the word-model run, and the letter model caches results.

## Still to do

- An AST-based model that uses Python's syntax tree to know what kind of word
  comes next (a function name, an argument, an attribute, and so on)
- Unit tests
- Fill in SOURCES.md

## Files

```
download_corpus.py   download the training repos
prep.py              clean, tokenize and split the code
models.py            word and letter n-gram models
evaluate.py          scoring on the test repos
editor.py            Tkinter editor with live suggestions
DECISIONS.md         design choices and reasons
results.md           results table
```
