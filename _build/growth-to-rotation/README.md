# From Growth to Rotation: build files

Each sheet in `growth-to-rotation/` is one self-contained HTML file built from the source parts here. Fix content in the source parts and rebuild; do not hand-edit the HTML.

## Layout

- `shell/`: parts shared by every sheet in the series. `head.html` (CSS), `engine.js` (tabs, quizzes, flashcards, Next and Back navigation), `fc_markup_example.html` (flashcard tab markup), `logo-base64.txt`.
- `sheet-1-src/`: Growth to Rotation 1: Exponential Growth and the Number e.
  - `start.tpl.html`, `tab1.tpl.html` to `tab5.tpl.html`, `summary.tpl.html`, `practice.tpl.html`, `fc_data.tpl.txt`: the templates. Edit these. The files with the same names without `.tpl` are generated.
  - `build_parts.py` and `gr1.py`: fill the templates. A computed number is never typed by hand: the template holds a placeholder such as `[[D:(1+1/4)**4:4]]`, and the value is computed and rounded when the sheet is built. `build_parts.py` also draws the summary figures.
  - `content_data.py`: quizzes, drill, proof builder, checklist and flashcard topics.
  - `app.js`: the interactive figures, question boxes, drill and proof builder. `extra.css`: styles added to the shell for this sheet.
  - `assemble.py`: runs `build_parts.py`, joins the parts and lints the result.
  - `verify.py`: the answer checker. It reads `checked_identities.txt` (formulas with letters that were read and hold as identities), `checked_forms.txt` (standard forms and how often each appears) and `reviewed_text.txt` (fingerprints of every piece of reviewed text).
- The proof kit (since 2026-12-24): the sheet uses the reading aids of the Number Theory series. A Key is stacked with one name per line, "Theorem 4" in running text is a link that shows the statement when the reader hovers over it (or taps it on a phone), and a long chain of equalities is shown one step per line. The kit is not copied into this folder: `assemble.py` and `verify.py` load `proofkit.py`, `proofkit.css` and `proofkit.js` from `_build/number-theory/shell/`. The sources stay plain, and the layout is done while the page is assembled. See "The proof kit" in `_build/number-theory/README.md`.

## Rebuild and check

Run from the library folder. Always give the output path, so the page is written to `growth-to-rotation/` and not into the source folder.

    python3 -B _build/growth-to-rotation/sheet-1-src/assemble.py growth-to-rotation/Growth-to-Rotation-1-Exponential-Growth-and-the-Number-e.html
    python3 -B _build/growth-to-rotation/sheet-1-src/verify.py

`verify.py` should end with `ALL CHECKS PASSED`. It recomputes every stored answer, printed equality, table cell and function value, and it compares every piece of text with its reviewed fingerprint. After a change to the text, read the change, then run `verify.py --pin` (and `--identities` or `--forms` if it asks for them).

`verify.py` also lays the sources out with the proof kit and compares what the kit did with the counts pinned in `KIT_COUNTS` (Keys stacked, citations linked, chains stacked). `verify.py --kit` prints the full list. After a change that moves a count, read that list and then update `KIT_COUNTS`. The kit's styles and script are part of the page, so rebuild this sheet after a change to `proofkit.css` or `proofkit.js`.

The sheet carries its "Back to the library" links in its sources, so `_build/add_library_links.py` does not need to run on it.

## Checks run on Sheet 1 (2026-12-22)

- Answer checker: 56 question boxes, 20 drill items, 20 quiz questions, 196 printed equalities and inequalities, 142 table cells, 137 identities with letters, 55 function values, 206 standard forms, 51 figure controls and 312 sentences tied to a computed condition. All pass.
- Browser tests: every tab renders with no math errors; 2094 comparisons of what the page shows against values computed outside it; 399 checks of what the figures draw; no layout problem at phone widths of 360, 375 and 390 px.
- Planted errors: of 3036 printed numbers changed one at a time, 3002 were caught (the other 34 change a stored answer in its 11th digit or later, or leave the accepted answers the same). All flipped inequalities and signs, swapped letters and swapped words were caught, and so were 20 of 20 errors planted in the figure code.
- Proof kit (2026-12-24): 15 Keys stacked, 49 citation links and 2 long chains stacked. The answer checker passes with the kit's checks added. Browser tests on the rebuilt page: the render, interaction (2094 comparisons) and drawing (399 checks) tests pass, the kit test passes on a desktop width and at 360, 375 and 390 px (every link hovered or tapped, every Key and chain measured), and the phone test finds no layout problem. Planted errors after the change, with the fingerprints off: 4 of 4 errors planted in Keys and citations were caught, the flipped inequalities, signs, letters and words gave the same counts as on 2026-12-22, and 2592 of the 3036 changed numbers were caught (2585 before the kit's checks).

The browser tests and the planted-error tests are kept outside the library.
