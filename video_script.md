# Video plan: Mini-Copilot progress video (~3 min)

## 1. Prepare (about 10 minutes before recording)

1. Close everything you don't need (notifications, Discord, browser tabs with personal stuff).
2. In VS Code, open these tabs in this order:
   - `README.md` (open the preview: right-click the tab > "Open Preview")
   - `models.py`
   - `results.md` (also in preview)
3. Make the VS Code font bigger: `Ctrl` + `=` two or three times.
4. Open a terminal in the project folder and run:
   ```
   python editor.py
   ```
   Wait about 70 seconds until the top right of the editor says
   "word n=3: .. ms". Don't record this part.
5. In the editor, check model = **word** and n = **3**. Clear the code box.
6. Do one practice run: type `def __init__(` and check that `self` appears. Then clear it.
7. Start your screen recorder. Windows: `Win` + `Alt` + `R` (Xbox Game Bar),
   or use OBS / Zoom / Loom. Record the whole screen so you can switch windows.
8. Read the script out loud once before recording. It should take about 3 minutes.

## 2. Shot list and script

| Time | Screen | What you do |
|---|---|---|
| 0:00-0:15 | README preview (top of the page) | Just talk |
| 0:15-0:45 | VS Code file list on the left, then `models.py` | Point at each file as you name it |
| 0:45-1:45 | Mini-Copilot editor window | Type the examples below |
| 1:45-2:20 | `results.md` preview | Scroll to the table |
| 2:20-3:00 | README preview, "Known issues" and "Still to do" | Scroll down slowly |

### 0:00-0:15 (screen: README preview)

> Hi, I'm Tayo. This is my COSC 329 project, Mini-Copilot. It suggests the
> next word while you write Python code, kind of like a very small GitHub
> Copilot. It's aimed at students, so besides big libraries it also learned
> from student-style code.

### 0:15-0:45 (screen: file list, then models.py)

> The project is five scripts that run in order. The first downloads 12
> open-source Python projects, like django and numpy, plus two collections of
> student code. The second cleans the code, turns it into tokens, and splits
> it by project: about 70% to learn from and 30% to test on, so it's never
> tested on code it has already seen. The third, models.py, has two models: one
> that looks at the last few words, and one that looks at the last few letters.
> They use the Markov assumption from class: the next word only depends on
> the last few. Then there's an evaluation script, and the editor.

### 0:45-1:45 (screen: editor, model = word, n = 3)

Type `def __init__(`

> When I type "def init, bracket", the top suggestion is "self", which is
> what you always write there.

Press Enter, then type `for i in ran`

> It also works halfway through a word. "for i in ran" suggests "range",
> and Tab fills it in.

Press **Tab**. Press Enter, then type `import numpy as `

> "import numpy as" suggests "np".

Clear the box. Switch the model dropdown to **letter** (keep n = 3). Type `def __init__(`

> Now I switch to the letter model with n equals 3. It only sees two
> characters back, so it suggests "se", half a word.

Change n to **10**.

> With n equals 10 it gets "self". The prediction time is shown up here.

*(Point at the top right.)*

### 1:45-2:20 (screen: results.md)

> I tested both models on 1,500 random spots in the test projects. The word
> model with n equals 3 gets the exact next word 19.5% of the time, and the
> right word is in its top five 35.5% of the time. Going past 3 barely
> helps. The letter model needs n of about 8 to catch up. Something I didn't
> expect: the random split put mostly science code in training and web code in
> the test set. On held-out science code, the word model gets about 27% instead
> of 19.5%, so coding style makes a big difference.

### 2:20-3:00 (screen: README, scroll to "Known issues" and "Still to do")

> So far, the download, cleaning, both models, the evaluation, and the editor
> are done. The README is in progress. Not started yet: a model that uses
> Python's syntax tree to know what kind of word comes next, unit tests, and
> the final report.
>
> One limitation: the word model can only suggest words it saw in training.
> About 20% of the words in the test code never appeared there, including
> people's own variable names. That's Mini-Copilot so far. Thanks for watching.

## 3. After recording

- [ ] Watch it once and check the sound and that the text is readable
- [ ] Upload (YouTube unlisted, Google Drive, or OneDrive) with "anyone with the link" access
- [ ] Open the link in a private/incognito window to make sure it plays
- [ ] Submit the link on Canvas before midnight

## If something goes wrong

- **The editor shows "Loading..."**: wait, the models take about 70 seconds.
- **A suggestion is different from the script**: just say what it shows. It's live.
- **Tab inserts spaces instead of a word**: the cursor wasn't right after a
  partial word. Click at the end of `ran` and press Tab again.
