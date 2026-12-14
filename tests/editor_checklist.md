# Editor checklist (manual, full models)

Pass criterion: every step gives the expected result.

Run `python ast_model.py` once, then `python editor.py`. Wait about 30 seconds so
all three models are loaded.

| # | Do this | Expected | Pass? |
|---|---|---|---|
| 1 | Open the editor | Model is `ast`, and the top right shows a time in ms | |
| 2 | Type `def __init__(` | `self` is first; save as `docs/editor_ast.png` | |
| 3 | Clear the box and type `for i in ran` | `range` is first | |
| 4 | Press Tab | The word becomes `range` | |
| 5 | Switch the model to `word` | The status shows `word n=3` and the list changes; save as `docs/editor_word.png` | |
| 6 | Switch the model to `letter` and set n to 8 | The status shows `letter n=8` and suggestions appear | |
| 7 | Clear the box and type `x ) ( = ]] ` | Suggestions still appear and nothing crashes | |
