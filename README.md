# Mini-Copilot

Mini-Copilot suggests the next word while you write Python code: type
`for i in ran` and it offers `range`. I built it for COSC 329 at UBC Okanagan to
compare three models: a word n-gram model, a letter n-gram model, and a model based
on Python's syntax tree (AST).

Repo: <https://github.com/tayo-ak/COSC-329-Mini-Co-pilot> · Report: [report/report.pdf](report/report.pdf)

![The editor using the AST model](docs/editor_ast.png)

## Setup

You need Python 3.12 (with Tkinter, which is included on Windows and macOS) and git.

```
git clone https://github.com/tayo-ak/COSC-329-Mini-Co-pilot.git
cd COSC-329-Mini-Co-pilot
pip install -r requirements.txt
```

## How to run

To check the project quickly, run only the tests. They need no download:

```
python -m pytest tests -v
```

To reproduce everything, run these in order from the project folder. Only the first
step needs internet, and every later step needs the data it downloads (about 460 MB).

| Step | Command | Time | Output |
|---|---|---|---|
| 1. Download the code | `python download_corpus.py` | about 15 min | `data/raw/` |
| 2. Clean and split it | `python prep.py` | 1.5 min | `data/split.json`, `data/tokens.pkl` |
| 3. Try the n-gram models | `python models.py` | 1 min | Example predictions |
| 4. Train the AST model | `python ast_model.py` | 2 min | `data/ast_model.pkl`, example predictions |
| 5. Evaluate all models | `python evaluate.py` | about 12 min | `results/results.json`, `results.md`, `accuracy_vs_n.png` |
| 6. Extra analysis for the report | `python analyze.py` | about 5 min | `results/analysis.json` |
| 7. Open the editor | `python editor.py` | 30 s to load | Editor window |

Times are approximate, from a laptop with an Intel Core i7-1265U and 16 GB of memory.
The download time depends on your connection. All random choices use fixed seeds and
the code is downloaded at fixed commits, so a rerun should give the same accuracy.
The time per prediction will vary.

**Using the editor.** Type in the box and the suggestions update when you pause.
Press Tab in the middle of a word to accept the first suggestion, or double-click any
suggestion. Choose the model and n at the top. The editor
starts with the AST model and n = 3. The AST model has no n, so n only applies to the word
and letter models.

## File structure

| File or folder | Planned feature |
|---|---|
| `download_corpus.py`, `data/sources.csv`, `SOURCES.md` | Data pipeline: which repos are used, their licenses and commits |
| `prep.py`, `data/split.json` | Data pipeline: cleaning, tokenizing and the 70/30 split |
| `models.py` | Word and letter n-gram models, n = 1 to 10 |
| `ast_model.py` | AST model (tree-sitter) |
| `evaluate.py`, `data/samples.json` | Evaluation on 1,500 test points, results table and chart |
| `analyze.py` | Extra numbers for the report's discussion |
| `editor.py`, `docs/` | Editor demo and screenshots |
| `results/` | Results, chart, and saved output from each step |
| `tests/` | Automated tests, toy test data and the editor checklist |
| `report/` | Report, and the script that makes the PDF |
| `DECISIONS.md` | Design choices and the reasons for them |

## Feature status

| Feature | Status | Note |
|---|---|---|
| Data pipeline | Complete | 12 repos, 72.0% of tokens in training |
| Letter n-grams, n = 1-10 | Complete | Backoff and beam search |
| Word n-grams, n = 1-10 | Complete | Backoff and `<UNK>` for rare words |
| AST model | Complete | Also handles unfinished and broken code |
| Evaluation | Complete | Top-1, top-5 and edit distance |
| Results table and best model | Complete | See [results/results.md](results/results.md) |
| Editor | Complete | Live top-5 suggestions from any of the three models |
| Combining the models | Not done | No time; discussed in the report |
| Cross-validation | Not done | No time; discussed in the report |
| Online deployment | Not done | No time; the editor runs locally |

## Testing

```
python -m pytest tests -v
```

There are 45 automated tests, and they take a few seconds. Each test file starts with
its pass criterion. The test data is in `tests/data/`, and the saved output is in
[results/test_output.txt](results/test_output.txt). The editor with the full models is
checked by hand using [tests/editor_checklist.md](tests/editor_checklist.md).

## Known bugs and limitations

- **Unseen words:** 20.5% of the words in the test code never appear in the training
  code. The word and AST models cannot suggest them, and that includes your own new
  variable names.
- **Training style:** training is mostly scientific code, so some suggestions are
  scientific names such as `integrand`.
- **Rare positions:** the AST model can make odd suggestions where it has few examples,
  such as `_hard_dependencies` after `for i in ` at the top level of a file.
- **Letter model at small n:** it often suggests fragments, such as `se` for `self`.
- **Strings and comments:** suggestions inside them are not useful.
- **After an indented block:** on a new line, the editor cannot always tell whether you
  are still inside the block.
- **Loading:** the word and letter models are rebuilt each time the editor opens. The
  AST model is saved by step 4; without it, the editor trains it in about 2 minutes.
- **Timing:** the times per prediction are approximate, because other programs were
  running and the letter model reuses earlier calculations.

## Results

| Model | Top-1 | Top-5 | Edit distance | Time |
|---|---|---|---|---|
| Word, n = 4 | 19.7% | 35.8% | 0.714 | 20 ms |
| Letter, n = 8 | 19.1% | 35.2% | 0.729 | 24 ms |
| AST | 20.2% | 33.7% | 0.715 | 9 ms |
| Baseline: most common words | 7.4% | 18.8% | 0.825 | 3 ms |

Word n = 4 has the highest top-5. The AST model is 2.1 points behind, which counts as
a tie (under 2.4 points), and it is the fastest of the tied models, so it is the
editor's default.

![Accuracy against n](results/accuracy_vs_n.png)

The full table is in [results/results.md](results/results.md), and the report is
[report/report.pdf](report/report.pdf).

## AI usage

I used Claude Code (Anthropic) to help me write this project. Working from plans and prompts I prepared with Claude, it helped me write the data pipeline, the n-gram and AST models, the evaluation, the automated tests, the chart and parts of the editor, generating most of that code, and it helped me draft this README and the report. I made the design decisions recorded in `DECISIONS.md`, checked the results and edited the report.
