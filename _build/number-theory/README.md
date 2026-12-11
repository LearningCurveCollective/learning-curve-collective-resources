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

## Rebuild and check, from the repo root

    python3 -B _build/number-theory/sheet-1-src/assemble.py number-theory/Number-Theory-1-Modular-Arithmetic.html
    python3 -B _build/number-theory/sheet-1-src/verify.py

Give `assemble.py` the output path as shown. Without it, the sheet is written into `sheet-1-src/`, and the publish step would upload that second copy.

`assemble.py` prints "lint ok" when the page has no em dash, balanced tags, every tab pane, well-formed flashcard rows and four options per quiz question. `verify.py` recomputes each drill answer, scans the numeric statements printed on the page, and checks the accepted proof orders; it prints "all checks passed" (431 checks for Sheet 1). Neither script needs a package beyond Python 3.

## What assemble.py does beyond joining the parts

- Wraps each formula together with the punctuation that follows it, so a period or comma does not start a new line. Flashcards are left as written so the Anki export stays clean.
- Copies each comparison table's column headings into its cells so the table stacks on a phone.

## Starting the next sheet

Copy `sheet-1-src/` to `sheet-2-src/`, replace the content parts, and update the title and output name at the top of `assemble.py` and the checks in `verify.py`.
