# Project status (Step 0 audit)

Audited 2026-12-13 by reading the code and the saved outputs. No project script
was rerun, so "Complete" means the code is there and the saved results match it.

## Step 1: Features completed (30 pts)

| Item | Status | Files | What is left |
|---|---|---|---|
| Data pipeline | Partial | `download_corpus.py`, `prep.py`, `data/sources.csv`, `data/split.json` | Works (12 repos, 72.0% / 28.0% of tokens, no repo in both sets). Left: download the exact commits in `sources.csv` instead of the latest; add license names to `sources.csv` (it only lists the license file name); fill in `SOURCES.md` (empty); save the `prep.py` output as evidence. |
| Letter n-grams, n = 1-10 | Complete | `models.py` (`LetterModel`), `results.json` | Nothing |
| Word n-grams, n = 1-10 | Complete | `models.py` (`WordModel`), `results.json` | Nothing |
| AST model | Missing | none | Install tree-sitter, design and build the model, add it to the evaluation, save an example |
| Evaluation harness | Complete | `evaluate.py`, `data/samples.json`, `results.json` | Add the AST model once it exists |
| Results table + best model | Partial | `results.md` | Accuracy-vs-n chart; state the best model using the rule in `DECISIONS.md`. Top-5 is tied, so speed decides, and the saved timings are unreliable (see README). |
| Editor demo | Partial | `editor.py` | Switching between word and letter is coded. Left: try it live, take screenshots, resolve the `DEFAULT_N` TODO (line 18), support a third model if wanted. |

## Step 2: Features working and tested (10 pts)

| Item | Status | Files | What is left |
|---|---|---|---|
| Tokenizer, split, counts, backoff, prediction, AST and metrics tests | Missing | none | Create `tests/` and the toy corpus in `tests/data/` |
| Whole models beat a baseline | Partial | `results.json` | Word n = 1 already acts as the "most common token" baseline (7.4% top-1, against 20.3% at word n = 7). Left: write it as a test. |
| Editor checklist | Missing | none | Write the checklist, run it, take screenshots |
| Saved test output | Missing | none | Save `pytest -v` output to `results/test_output.txt` |

## Step 3: Code link / testable (5 pts)

| Item | Status | Files | What is left |
|---|---|---|---|
| Pinned `requirements.txt` | Missing | none | Pin numpy, tree-sitter, pytest, matplotlib; state Python 3.12 |
| One command per stage | Partial | `README.md` | Every stage has a command except running tests |
| Fixed seeds | Partial | `prep.py`, `evaluate.py`, `download_corpus.py` | Seeds are fixed (329 and 42), but a fresh download gets newer code, so the table may not reproduce |
| `.gitignore` | Complete | `.gitignore` | Nothing |
| Repo link | Partial | GitHub | The repo is public, but the latest local commit is not pushed |

## Step 4: README (5 pts)

| Section | Status | What is left |
|---|---|---|
| Overview | Partial | Add repo and video links |
| Setup, How to run | Partial | Use `requirements.txt`; add the evaluation run time and the test command |
| File structure | Partial | Map each file to its planned feature; add missing files |
| Feature status table | Missing | Write it |
| Testing | Missing | Write it after Step 2 |
| Known bugs and limitations | Complete | Update after the AST model |
| Results | Partial | Update after the final run; link the report |
| AI usage | Missing | Write it |

## Step 5: Report (20 pts)

| Item | Status | What is left |
|---|---|---|
| Report | Missing | `report/` is empty. Every section still has to be written. |
| Discussion | Missing | Material is available: held-out gap, 20.5% unseen words, per-repo scores, flat curve after word n = 3 |
| PDF export | Missing | Pandoc is not installed, so an export method is needed |

## Other things to fix

- `DECISIONS.md` is headed "set before running the evaluation", but its sample-size
  reason quotes measured results (35.8% and 20.3%). Add a dated note.
- `prep.py` was modified after its saved outputs were written. Rerun it before the
  final evaluation.
- `video_script.md` is deleted locally, but the deletion is not committed.

## Estimated rubric score now

Each criterion is all-or-nothing, as described in the plan.

| Criterion | Points | Now | Reason |
|---|---|---|---|
| Features Completed | 30 | 0 | No AST model, chart or screenshots |
| Features Working and Tested | 10 | 0 | No tests |
| Report: Overall | 10 | 0 | Not started |
| Report: Discussion | 10 | 0 | Not started |
| Documentation (README) | 5 | 0 | No feature status, testing or AI usage sections |
| Code Link / Testable | 5 | 0-5 | Public repo with run commands, but versions and commits are not pinned |
| **Total** | **70** | **0-5** | Low because of all-or-nothing marking; most of the core code is done |
