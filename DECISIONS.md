# Project decisions (set before running the evaluation)

Date: 2026-12-02

## Data

### Repos
- Question: which Python projects to learn from?
- Options: any permissive-license Python repos.
- Choice: the 12 repos listed in data/sources.csv (MIT, BSD or Apache-2.0 licenses, checked against each repo's LICENSE file, see SOURCES.md):
  - BSD-3-Clause (8): click, django, flask, numpy, pandas, scikit-learn, scrapy, sympy
  - MIT (3): sqlalchemy, TheAlgorithms/Python, geekcomputers/Python
  - Apache-2.0 (1): requests
- Reason: permissive licenses allow use and citation; a mix of data science, math and student code gives varied code styles.

### Train/test split
- Question: how to divide the code into training and test sets?
- Options: split by line, by file, or by repo; chosen at random or by hand.
- Choice: about 70/30 by repo. Repos are shuffled with a fixed seed (329), then added to the test set one at a time only if the test set stays at or under 30% of the tokens. The actual token percentage will be reported.
- Result: 6 train repos (numpy, pandas, scikit-learn, scrapy, sympy, thealgorithms) and 6 test repos (sqlalchemy, requests, click, django, flask, geekcomputers). Tokens: 72.0% train, 28.0% test, of 7,341,956 total.
- Reason: splitting by repo keeps code the model has seen out of the test set, so results are not inflated. Random choice avoids picking test repos that happen to suit the model. Limitation: a very large repo may be skipped for the test set because it would exceed 30%, so large repos are more likely to be in training.

## Models

### Rare-word rule
- Question: which words should be treated as "unknown"?
- Options: words seen once, 2 times or fewer, or 5 times or fewer.
- Choice: words seen only once become <UNK>.
- Reason: in the training repos, words seen once are about 16% of the vocabulary but only 0.2% of the tokens, so this removes one-off names while losing almost no data. A stricter rule would turn 0.9% to 2.5% of tokens into <UNK>.

### Backoff value
- Question: how much should a suggestion's score drop each time the model falls back to a shorter context?
- Options: 0.2, 0.4 or 0.6.
- Choice: 0.4.
- Reason: 0.4 is the commonly used default for stupid backoff, and matches the idea that a match on longer context is more trustworthy than a match on shorter context. I did not tune it, to avoid fitting it to the test data.

### Letter model beam width
- Question: how many partial words to keep while building a word letter by letter?
- Options: 4, 8 or 16.
- Choice: 8.
- Reason: the editor shows 5 suggestions, so the beam must be wider than 5. 16 is slower for little extra benefit.

### n values
- Both the word and the letter model are tested with n = 1 to 10, as the assignment requires.

## Evaluation

### Sample size and randomness
- Question: how many cut points to test on?
- Options: 500, 1,500 or 5,000.
- Choice: 1,500 random cut points in the test repos, the same for every model, with seed 42.
- Reason: at the best model's measured accuracy (word n-gram: 35.8% top-5, 20.3% top-1), 1,500 samples gives roughly +/-2.4 points for top-5 and +/-2.0 points for top-1 (95% margin = 1.96 * sqrt(p * (1 - p) / 1500)), precise enough to compare models. 5,000 takes much longer, and 500 is too noisy.

### What counts as a target
- Question: which next words are predicted?
- Options: every token, or only identifiers and keywords.
- Choice: identifiers and keywords only.
- Reason: pure numbers (for example, big lookup tables in some files) would take a large share of the cut points and skew the scores without testing code understanding.

### How cut points are spread over the test repos
- Question: should the 1,500 cut points be spread evenly over all test code, or evenly over the test repos?
- Options: uniform over all identifier positions (big repos dominate), or an equal number per test repo.
- Choice: an equal number per test repo (250 each for the 6 test repos), seed 42.
- Reason: with uniform sampling, django and sqlalchemy would supply most of the samples and the student code (geekcomputers) only a small share. Equal samples give every repo, including the student one, a fair say, and make per-repo scores equally precise. The overall score is the average over repos.

### Diagnostic for the sanity check
- Question: if word n-gram top-1 falls outside about 10-20%, how do we tell a bug from a real difference in code style?
- Context: the random split put science and math code (numpy, pandas, scikit-learn, sympy) in training and web and command-line code (django, flask, requests, click, sqlalchemy) in test.
- Options: hold out 10% of the files from each training repo; hold out one whole training repo; no hold-out, only per-repo scores.
- Choice: hold out 10% of the files from each training repo (random, seed 329, the same seed as the repo split) and leave them out of training. Report top-1 and top-5 on these files and on each test repo separately.
- Reason: if the held-out training-style files score in the normal range but the test repos score lower, the code works and the gap comes from the style difference. Holding out 10% from every repo covers all training styles and only shrinks training by about 10%.
- Seeds: 329 decides how the data is split (test repos, held-out files); 42 decides which cut points are tested.

### Metrics
- Top-1 accuracy, top-5 accuracy, and normalized edit distance (Levenshtein distance divided by the longer word's length) of the top suggestion.

## Rule for the best model (written before seeing results)
- Primary: highest top-5 accuracy, because the editor shows five suggestions.
- Ties: differences under about 2.4 points (the margin of error for top-5 accuracy with 1,500 samples) count as ties.
- Tie-breaker: the faster model, then the simpler one.

## Second model for the editor comparison
- Choice: the letter n-gram model.
- Reason: it works from characters instead of whole words, so the comparison with the best model is informative.

## Notes and changes
- (Add dated notes here if anything changes.)
- 2026-12-02: repo folders are data/raw/<repo> (short names matching sources.csv), not data/raw/<owner>__<repo>.
- 2026-12-13: AST model added (ast_model.py). It keeps the 0.4 backoff and the <UNK> rule. Checks for these choices used files from the training repos, never the test repos:
  - Training positions: 100,000 random positions, seed 329. 300,000 gained about 1 point of top-5 but took about three times as long to train.
  - Cursor position: described by the token before it plus up to 3 enclosing syntax levels. Positions not seen in training fall back to fewer levels. I did not compare other depths.
  - Grammar check: keywords that Python's grammar does not allow at the cursor are not suggested, except where tree-sitter is recovering from an error. In a check on 1,387 positions it wrongly blocked the right word 7 times (0.5%).
- 2026-12-13: the editor's default model is now the AST model, following the best-model rule above. Its top-5 (33.7%) is 2.1 points below the highest (word n = 4, 35.8%), which counts as a tie, and it was the fastest of the tied models (9 ms per prediction). Word and letter stay in the menu.
