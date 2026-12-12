# Number Theory series: build files

Each sheet in `number-theory/` is one self-contained HTML file built from the source parts here. Fix content in the source parts and rebuild; do not hand-edit the HTML.

## Layout

- `shell/`: parts shared by every sheet in the series. `head.html` (CSS), `engine.js` (tabs, quizzes, flashcards, Next and Back navigation), `fc_markup_example.html` (flashcard tab markup), `logo-base64.txt`.
- `sheet-1-src/`: Number Theory 1: Modular Arithmetic.
  - `body_top.html`: header, tab bar and cheat sheet.
  - `tabs_a.html`, `tabs_b.html`: the five study tabs.
  - `practice.html`: the drill, proof builder, quiz and mastery checklist tabs, and "What comes next".
  - `fc_data.txt`: flashcards, one per record (`code ||| front ||| back`, records separated by `---`).
  - `content_data.py`: quizzes, drill, proof builder and checklist data.
  - `app.js`: the interactive widgets. `extra.css`: styles added to the shell for this sheet.
  - `assemble.py`: joins the parts and lints the result. `verify.py`: the math checker.
- `sheet-2-src/`: Number Theory 2: GCD and the Euclidean Algorithm. The same parts, plus two more:
  - `body_top.tpl.html` and `cheat_figures.py`: the twelve cheat-sheet figures are generated. Edit cheat-sheet text in the template and a figure in `cheat_figures.py`, then run `python3 -B _build/number-theory/sheet-2-src/cheat_figures.py`, which rewrites `body_top.html`.

## Rebuild and check, from the repo root

    python3 -B _build/number-theory/sheet-1-src/assemble.py number-theory/Number-Theory-1-Modular-Arithmetic.html
    python3 -B _build/number-theory/sheet-1-src/verify.py

    python3 -B _build/number-theory/sheet-2-src/assemble.py number-theory/Number-Theory-2-GCD-and-the-Euclidean-Algorithm.html
    python3 -B _build/number-theory/sheet-2-src/verify.py

Give `assemble.py` the output path as shown. Without it, the sheet is written into the source folder, and the publish step would upload that second copy. Keep `-B` as well, so Python leaves no `__pycache__` folder to publish.

`assemble.py` prints "lint ok" when the page has no em dash, balanced tags, every tab pane, well-formed flashcard rows and four options per quiz question. `verify.py` recomputes each drill answer, scans the numeric statements printed on the page, and checks the accepted proof orders; it prints "all checks passed" (446 checks for Sheet 1). Neither script needs a package beyond Python 3.

Sheet 2's `verify.py` checks more (1,419 checks). Besides the above, it rebuilds from the numbers every printed division line and the line after it, every list of numbers, every cheat-sheet figure label, the quiz options, and the sentences that state a fact about specific numbers. It also counts the references to tabs, sheets, theorems and examples (`XREF`): after changing one, read it against its target and update the count.

## What assemble.py does beyond joining the parts

- Wraps each formula together with the punctuation that follows it, so a period or comma does not start a new line. Flashcards are left as written so the Anki export stays clean.
- Copies each comparison table's column headings into its cells so the table stacks on a phone.

## Starting the next sheet

Copy `sheet-2-src/` to `sheet-3-src/`, replace the content parts, and update the title and output name at the top of `assemble.py` and the checks in `verify.py`. Sheet 2 is the better starting point because its checker covers more.
