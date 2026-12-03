# Mini-Copilot: progress video script (~3 minutes, ~440 spoken words)

## Before you hit record

1. Run `python editor.py` and **wait ~70 s** until the top right shows "word n=3: .. ms".
2. Open `results.md` in a second VS Code tab.
3. Make the editor font big enough to read on video.

---

## 1. Intro (0:00-0:15)

> Hi, I'm Tayo. This is my COSC 329 project, **Mini-Copilot**: a next-word
> predictor for Python code. While you type, it suggests the five most likely
> next words. It's aimed at students, so it learned from student-style code
> as well as big libraries.

## 2. Steps (0:15-0:45)

*(Show the file list in VS Code.)*

> There are five steps, one script each. First, I download 12 open-source
> repos with permissive licenses, like django and numpy, plus two
> collections of student code. Second, I clean the code, turn it into
> tokens, and split by whole repo, about 70% training and 30% test, so
> it's never tested on code it has seen. Third, two models: a word n-gram
> and a letter n-gram. They use the Markov assumption from class, so the next
> word depends only on the last few tokens, and they back off to shorter
> contexts when needed. Fourth, an evaluation on 1,500 test points. Fifth,
> this editor.

## 3. Live demo (0:45-1:45)

*(Editor: model = word, n = 3.)*

Type `def __init__(`

> "def init, bracket": the top suggestion is **self**, which is correct.

Type `for i in ran`

> Mid-word, "for i in ran", it filters by what I typed and suggests
> **range**. Tab fills it in.

*(Press Tab.)* Then on a new line type `import numpy as `

> And "import numpy as" gives **np**.

*(Switch the dropdown to letter, n = 3, retype `def __init__(`.)*

> Now I swap to the letter model with n of 3. It only sees two characters
> back, so it suggests "se", half a word.

*(Set n = 10.)*

> At n of 10 it gets **self**. The time per prediction is shown on the
> top right.

## 4. Results (1:45-2:20)

*(Show `results.md`.)*

> On 1,500 test points, the word model at n of 3 gets the exact next word
> **19.5%** of the time and has it in the top five **35.5%** of the time.
> Higher n barely helps. The letter model needs n of about 8 to catch up:
> **19.1%** and **35.2%**. One finding: my random split put science code in
> training and web code in test. On held-out science-style files, the word
> model gets **27%** top-1 instead of 19.5%, so coding style matters a lot.

## 5. Progress (2:20-2:45)

> **Done:** the corpus, cleaning and split, both models, the evaluation for
> n from 1 to 10, and this editor. **In progress:** the README and the
> license page. **Not started:** the AST model, which uses Python's syntax
> tree to know where in the code you are, plus unit tests and the report.

## 6. Limitation and close (2:45-3:00)

> One limitation: the word model only knows words from training. **20%** of
> the words in the test code never appear in training, so it can never
> suggest them, including the variable names you invent yourself.
> That's Mini-Copilot so far. Thanks for watching.

---

## After recording

- [ ] Upload with **public** / "anyone with the link" access
- [ ] Open the link in a **private/incognito window** to test it
- [ ] Submit the link on Canvas before midnight
