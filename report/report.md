# Mini-Copilot: Predicting the Next Word in Python Code

**Tayo Akere** · COSC 329, UBC Okanagan · December 13, 2026

Code: <https://github.com/tayo-ak/COSC-329-Mini-Co-pilot>

## 1. Introduction

Mini-Copilot suggests the next word while someone writes Python. I built three models and compared them on code they had never seen:

- a **word n-gram** model, which looks at the last few tokens,
- a **letter n-gram** model, which looks at the last few characters and spells out a word, and
- an **AST model**, which looks at where the cursor is in the structure of the code.

A small text editor shows the top five suggestions from any of the three as you type.

The main result is that three very different models reach almost the same accuracy: about 20% for the first suggestion and 34-36% for the top five. They get there in different ways, though. The AST model is better at keywords, and the n-gram models are better at names.

I chose this project because an AI coding assistant seemed like the most interesting thing to build.

## 2. Data

The models use 12 open-source Python repositories with MIT, BSD-3-Clause or Apache-2.0 licenses, downloaded at fixed commits (listed in `SOURCES.md`). Most are large libraries. Two, TheAlgorithms and geekcomputers, are collections of student-style code, included because the tool is aimed at students.

**Cleaning.** I skipped test, documentation, example, build and vendored folders, files over 200 KB, and files that do not parse. The rest was split into tokens. Every string became `<STR>` and comments were dropped, because I wanted to predict code rather than English text.

**Split.** The data is split by repository, not by file, so no model is tested on a project it has seen. A random order with a fixed seed put 72.0% of the 7,341,956 tokens in training:

- **Training:** numpy, pandas, scikit-learn, scrapy, sympy, TheAlgorithms
- **Testing:** sqlalchemy, requests, click, django, flask, geekcomputers

The random split put mostly scientific code in training and mostly web code in testing. Section 7 shows how much this matters.

## 3. Methods

### 3.1 N-gram models

An n-gram model estimates a conditional probability: how likely is each next word, given the words before it? Using the whole file as context is impossible, because almost every full context is unique. The **Markov assumption** (course slides, *Independence*) simplifies this: the next word is treated as conditionally independent of everything except the previous n-1 tokens:

P(next word | all previous words) ≈ P(next word | previous n-1 words) = count(context, next word) / count(context)

**Backoff.** Many contexts never appear in training, which would give a probability of zero. I used *stupid backoff*: if a word was not seen after the full context, the model drops the oldest token and tries again, multiplying the score by 0.4 for each step. The results are scores for ranking, not true probabilities.

**Unknown words.** Words seen only once in training are replaced with `<UNK>`. They make up 16.3% of the vocabulary but only 0.2% of the tokens.

**Letter model.** This uses the same idea on characters. To suggest whole words, it builds them one letter at a time with beam search, keeping the 8 best partial words at each step.

### 3.2 AST model

The AST model ignores variable names and looks only at structure. It uses tree-sitter, a parser that can still build a syntax tree when code is incomplete.

1. A placeholder name is added at the cursor, and any open brackets are closed so that the unfinished code can be parsed.
2. The placeholder's position is described by the token before it and up to three enclosing syntax levels, for example "after `(`, inside the parameters of a function definition".
3. The model suggests the words that most often appeared in that position in training. For positions it has not seen, it backs off to fewer levels with the same 0.4 factor.
4. Keywords that Python's grammar does not allow at that point are removed.

For example, after `def __init__(` its first suggestion is `self`.

## 4. Training

Training means counting; there are no weights to learn. For the evaluation, the models were trained on 4,805,308 tokens (40 million characters), leaving out the held-out files described in Section 5.

*Table 1. Training time and size (Intel Core i7-1265U, 16 GB of memory).*

| Model | Training time | Size |
|---|---|---|
| Word | 2 s | 57,978 words, 58 MB |
| Letter | 18 s | 400 MB |
| AST | 140 s | 4,116 syntax positions |

Storing every n-gram up to n = 10 would take a lot of memory. The word and letter models instead keep the training data with a sorted index and count matches when a prediction is needed, so one trained model works for every n. The AST model is slower to train because it parses unfinished code at 100,000 random training positions.

## 5. Evaluation

**Test points.** I chose 1,500 random positions in the test repositories (250 from each, seed 42). At each one, a model sees only the code before the position and predicts the next identifier or keyword. This is supervised classification, where the label is the actual next word.

**Metrics.**

- **Top-1:** the first suggestion is correct.
- **Top-5:** the correct word is among the five suggestions.
- **Edit distance:** the number of letter changes between the first suggestion and the correct word, divided by the longer word's length. 0 means identical.

With 1,500 points, the 95% margin of error is about ±2.0 points for top-1 and ±2.4 points for top-5.

**Choosing the best model.** The rule is the highest top-5 accuracy, because the editor shows five suggestions. Differences under 2.4 points count as a tie, and the faster model wins a tie.

**Held-out check.** I also left 10% of the training repositories' files out of training and tested on 250 points from them. These files are unseen but have the same style as the training code, which helps separate "new code" from "new style".

**Software tests.** The project has 45 automated tests, and all pass. Each file states its pass criterion:

*Table 2. Tests and pass criteria.*

| Feature | Pass criterion |
|---|---|
| Tokenizer | Tokens match the expected list exactly |
| Split | No repository or file in both sets; 65-75% of tokens in training |
| N-grams | Counts, probabilities and backoff match values worked out by hand |
| AST model | Only valid words returned; broken code does not crash it |
| Metrics | Scores match a count done by hand |
| Whole models | The best model beats always suggesting the most common words |
| Editor | Suggestions appear for each model; Tab completes a word |

The output is saved in `results/test_output.txt`.

## 6. Results

![Figure 1](../results/accuracy_vs_n.png)

*Figure 1. Top-5 and top-1 accuracy on the 1,500 test points. The AST model has no n, so it is shown as a dashed line.*

Figure 1 shows the word model rising quickly and levelling off at n = 3, while the letter model needs about n = 7 to catch up. Table 3 has the exact values.

*Table 3. Results for every model. "Held-out" is top-1 on the held-out training files.*

| Model | n | Top-1 | Top-5 | Edit distance | Time (ms) | Held-out |
|---|---|---|---|---|---|---|
| word | 1 | 7.4% | 18.8% | 0.825 | 3 | 5.6% |
| word | 2 | 14.7% | 30.7% | 0.760 | 10 | 14.0% |
| word | 3 | 19.5% | 35.5% | 0.717 | 18 | 27.2% |
| word | 4 | 19.7% | 35.8% | 0.714 | 20 | 26.8% |
| word | 5 | 20.1% | 35.4% | 0.710 | 20 | 27.6% |
| word | 6 | 20.1% | 35.3% | 0.707 | 22 | 28.4% |
| word | 7 | 20.3% | 35.2% | 0.704 | 24 | 28.0% |
| word | 8 | 19.5% | 35.0% | 0.711 | 25 | 28.4% |
| word | 9 | 19.7% | 35.0% | 0.709 | 27 | 28.8% |
| word | 10 | 19.6% | 34.9% | 0.710 | 24 | 29.2% |
| letter | 1 | 0.2% | 1.7% | 0.898 | 1 | 0.0% |
| letter | 2 | 0.1% | 1.5% | 0.922 | 2 | 0.0% |
| letter | 3 | 3.7% | 10.5% | 0.873 | 3 | 3.6% |
| letter | 4 | 11.7% | 27.7% | 0.800 | 5 | 10.8% |
| letter | 5 | 14.7% | 30.9% | 0.773 | 9 | 14.8% |
| letter | 6 | 18.1% | 33.3% | 0.739 | 12 | 19.6% |
| letter | 7 | 18.4% | 34.5% | 0.735 | 16 | 20.4% |
| letter | 8 | 19.1% | 35.2% | 0.729 | 24 | 21.2% |
| letter | 9 | 18.8% | 34.5% | 0.726 | 31 | 26.4% |
| letter | 10 | 19.3% | 34.3% | 0.723 | 14 | 25.6% |
| ast | - | 20.2% | 33.7% | 0.715 | 9 | 19.6% |

**Best model.** Word n = 4 has the highest top-5 (35.8%). The AST model is 2.1 points behind, which is a tie under my rule, and it is the fastest of the tied models (9 ms). It is therefore the editor's default. It wins on speed, not on accuracy. The timings are approximate, because other programs were running and the letter model reuses earlier calculations.

At their best n, all three models beat the baseline of always suggesting the most common words, which is the word model at n = 1 (7.4% top-1, 18.8% top-5).

## 7. Discussion

### Were the results expected?

Partly. N-gram theory predicts that accuracy rises with n and then levels off as long contexts become rare, and it did. The best values were n = 4 for words and n = 8 for letters, although the neighbouring values are effectively tied. The letter model needs a larger n because a character carries much less information than a token: eight characters often cover only one or two words.

Before running the evaluation, I expected accuracy to keep improving as n grew, since a longer context should narrow down the next word. I also expected the AST model to perform clearly worse than the n-gram models, because it ignores variable names, and names make up most of the words in code. Two results surprised me. First, the word model stopped improving after n = 3, which Table 4 explains through data sparsity. Second, the AST model matched the n-gram models overall and was the best of the three at predicting keywords (59.3% top-1), even though it never looks at a single name.

### Why does a larger n stop helping?

The reason is data sparsity. Table 4 shows how often the full context at a test point appeared anywhere in the training code.

*Table 4. Test points whose full n-1 token context was seen in training.*

| n | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| Seen | 98.9% | 80.2% | 70.7% | 50.2% | 38.5% | 26.6% | 19.7% | 14.1% | 9.6% |

At n = 3, 80.2% of contexts had been seen. At n = 10, only 9.6% had. For the rest, the model backs off to a shorter context and makes much the same prediction as a smaller n would. This is why the curve goes flat after n = 3 instead of falling: backoff protects the model from sparsity, but the extra context adds almost nothing.

### What does the AST model add?

Table 5 splits the test points by the type of word being predicted.

*Table 5. Top-1 / top-5 accuracy by type of word.*

| Next word | Points | Word n = 4 | Letter n = 8 | AST |
|---|---|---|---|---|
| All | 1,500 | 19.7% / 35.8% | 19.1% / 35.2% | 20.2% / 33.7% |
| Keywords | 344 | 48.8% / 85.2% | 50.9% / 81.4% | 59.3% / 87.8% |
| Names | 1,156 | 11.0% / 21.1% | 9.7% / 21.5% | 8.6% / 17.6% |

The AST model is clearly better at choosing the right keyword first (59.3% against 48.8% for the word model). This makes sense, because keywords depend on structure. It is worse at names (17.6% against 21.1% top-5), because it never looks at the names around the cursor. After `help_names = self.ctx.`, for example, it can only offer attributes that are common everywhere, such as `shape` and `args`.

Brackets and other punctuation were not test targets, so I cannot say which model predicts those best.

The harder problem for every model is names: they are 77% of the test points, and no model gets more than 21.5% of them in its top five.

### New code or new style?

On held-out files from the training repositories, word n = 4 gets 26.8% top-1. On the test repositories it drops to 19.7%. Both sets are unseen, so the drop most likely comes from the change in style and vocabulary, from scientific code to web code. The AST model barely changes (19.6% and 20.2%). The word model learned habits of particular projects, while the AST model learned patterns shared by most Python code.

### Unknown words

On average, 20.5% of the test words never appear in the training code, against 9.2% in the held-out files. The word and AST models can only suggest words from training, so their top-5 accuracy cannot go above about 80%. The letter model could in principle spell a new word, but it got none of the 307 unseen names right.

### Differences between repositories

*Table 6. Top-5 accuracy by repository, and the share of words never seen in training.*

| Repository | Unseen words | Word n = 4 | Letter n = 8 | AST |
|---|---|---|---|---|
| sqlalchemy | 27.2% | 31.6% | 33.2% | 34.4% |
| requests | 20.4% | 42.4% | 38.0% | 34.4% |
| click | 12.8% | 35.2% | 36.0% | 36.8% |
| django | 22.0% | 36.0% | 36.8% | 34.8% |
| flask | 19.6% | 39.6% | 39.6% | 36.8% |
| geekcomputers | 20.8% | 30.0% | 27.6% | 25.2% |
| *Held-out training files* | 9.2% | 46.0% | 42.4% | 36.4% |

All three models score lowest on geekcomputers, the student-style code this tool is meant for. Unknown words do not explain this, since its share (20.8%) is about average. A likely reason is that student code is less consistent, but I did not test that. Each repository has only 250 points, so these scores have a margin of about ±6 points.

### Odd predictions

After `for i in ` at the top level of a file, the AST model's first suggestion is `_hard_dependencies`, a name from one of the training projects. That position is rare in training, so a few examples decide the ranking. This is a weakness of stupid backoff: it trusts the most specific context even when it was seen only a few times.

### How could it be improved?

1. **Use names from the current file.** 74% of the unseen words had already appeared earlier in the same file, which is about 15% of all test points. Adding the file's own names as candidates is the most promising change, because the models get none of these points now.
2. **Combine the models.** Word n = 4 or the AST model had the right word in its top five at 39.9% of points, against 35.8% for word n = 4 alone. That is the most a combination that always picked the right model could reach. The n-grams could propose names and the AST model could re-rank them by structure.
3. **Use better smoothing.** Interpolation would mix all context lengths, and Kneser-Ney would also consider how many different contexts a word appears in. Either should reduce odd predictions from rare contexts, and both give true probabilities.
4. **Make AST positions more specific.** Including the previous name, such as `self` in `self.`, would help the AST model with names, where it is 3.5 points behind.
5. **Use more varied training data.** Sympy alone is 48% of the training tokens, and the student-style code is 10%. More web and student code should narrow the gap between the held-out and test scores.
6. **Reduce the noise.** Thirteen models are tied within 2.4 points. Cross-validation by repository would show whether the ranking depends on this one split.

I would start with the change that targets the biggest gap: using names from the current file, since no model gets any of those 15% of test points right now.

## 8. Editor experience

The editor updates its suggestions when typing pauses. You can switch between the three models, change n, and press Tab to complete a word. It starts with the AST model and n = 3; n only applies to the word and letter models. Once trained, the AST model is saved to disk and is ready in under a second, while the word and letter models are rebuilt each time the editor opens.

<p><img src="../docs/editor_ast.png" alt="Figure 2" width="620"></p>

*Figure 2. The editor using the AST model.*

The word model felt the most helpful, because it suggests whole words, while the letter model at small n often suggests fragments.

Known limitations: there are no useful suggestions inside strings or comments, the models do not suggest your own new variable names, and the letter model often suggests word fragments at small n (such as `se` for `self` at n = 3).

## 9. Conclusion

Three models that look at code in different ways reached similar accuracy on unseen projects. Context beyond two or three tokens added little, because longer contexts are rarely seen in training. The AST model matched the n-gram models without using any names, was the fastest of the tied models, and handled the change in coding style best. The largest remaining problem is predicting names, and many of the missing ones are already in the file being edited.

**Not done:** combining the models, cross-validation and online deployment. They were left out because of time.

## 10. AI usage

I used Claude Code (Anthropic) to help me write this project. Working from plans and prompts I prepared with Claude, it helped me write the data pipeline, the n-gram and AST models, the evaluation, the automated tests, the chart and parts of the editor, generating most of that code, and it helped me draft this report from the results files. I made the design decisions recorded in `DECISIONS.md`, checked the results and edited this report.
