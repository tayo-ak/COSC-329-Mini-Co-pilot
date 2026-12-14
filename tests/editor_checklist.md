# Editor checklist (manual, full models)

Pass criterion: every step gives the expected result. `[x]` means it passed.

Run `python ast_model.py` once, then `python editor.py`. Wait about 30 seconds so
all three models are loaded. The editor starts with the `ast` model and n = 3 (the default).

- [x ] **1. Open the editor.**
  Expected: the model is `ast`, and the top right shows a time in ms. The n box shows 3 and is greyed out, because `ast` has no n.

- [ ] **2. Type `def __init__(`**
  Expected: `self` is first. Screenshot: `docs/editor_ast.png`

- [ ] **3. Clear the box and type `for i in ran`**
  Expected: `range` is first.

- [ ] **4. Press Tab.**
  Expected: the word becomes `range`.

- [ ] **5. Switch the model to `word`.**
  Expected: the status shows `word n=3` and the list changes. Screenshot: `docs/editor_word.png`

- [ ] **6. Switch the model to `letter` and set n to 8.**
  Expected: the status shows `letter n=8` and suggestions appear.

- [ ] **7. Clear the box and type `x ) ( = ]]` followed by a space.**
  Expected: suggestions still appear and nothing crashes.
