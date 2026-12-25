# From Growth to Rotation: build files

Each sheet in `growth-to-rotation/` is one self-contained HTML file built from the source parts here. Fix content in the source parts and rebuild; do not hand-edit the HTML.

## Layout

- `shell/`: parts shared by every sheet in the series. `head.html` (CSS), `engine.js` (tabs, quizzes, flashcards, Next and Back navigation), `fc_markup_example.html` (flashcard tab markup), `logo-base64.txt`. Since Sheet 2 also `proofkit_theorems.json`, the statements of every sheet's theorems, which a later sheet shows when it cites "Sheet 1, Theorem 1", and `g2r_theorems.py`, which writes that file from the built parts.
- `sheet-1-src/`: Growth to Rotation 1: Exponential Growth and the Number e.
  - `start.tpl.html`, `tab1.tpl.html` to `tab5.tpl.html`, `summary.tpl.html`, `practice.tpl.html`, `fc_data.tpl.txt`: the templates. Edit these. The files with the same names without `.tpl` are generated.
  - `build_parts.py` and `gr1.py`: fill the templates. A computed number is never typed by hand: the template holds a placeholder such as `[[D:(1+1/4)**4:4]]`, and the value is computed and rounded when the sheet is built. `build_parts.py` also draws the summary figures.
  - `content_data.py`: quizzes, drill, proof builder, checklist and flashcard topics.
  - `app.js`: the interactive figures, question boxes, drill and proof builder. `extra.css`: styles added to the shell for this sheet.
  - `assemble.py`: runs `build_parts.py`, joins the parts and lints the result.
  - `verify.py`: the answer checker. It reads `checked_identities.txt` (formulas with letters that were read and hold as identities), `checked_forms.txt` (standard forms and how often each appears) and `reviewed_text.txt` (fingerprints of every piece of reviewed text).
- `sheet-2-src/`: Growth to Rotation 2: Imaginary Numbers and the Geometry of Multiplication. The same files as Sheet 1, with `gr2.py` as the number helper and one more reviewed list for the checker, `checked_questions.txt` (the numbers each question box prints).
- `sheet-3-src/`: Growth to Rotation 3: Discovering Euler's Formula. The same files as Sheet 2, with `gr3.py` as the number helper. Its checker works in radians and also recomputes limits, the terms of the infinite sums and the citations of theorems and sheets.
- The proof kit (since 2026-12-24): the sheet uses the reading aids of the Number Theory series. A Key is stacked with one name per line, "Theorem 4" in running text is a link that shows the statement when the reader hovers over it (or taps it on a phone), and a long chain of equalities is shown one step per line. The kit is not copied into this folder: `assemble.py` and `verify.py` load `proofkit.py`, `proofkit.css` and `proofkit.js` from `_build/number-theory/shell/`. The sources stay plain, and the layout is done while the page is assembled. See "The proof kit" in `_build/number-theory/README.md`.

## Rebuild and check

Run from the library folder. Always give the output path, so the page is written to `growth-to-rotation/` and not into the source folder.

    python3 -B _build/growth-to-rotation/sheet-1-src/assemble.py growth-to-rotation/Growth-to-Rotation-1-Exponential-Growth-and-the-Number-e.html
    python3 -B _build/growth-to-rotation/sheet-1-src/verify.py

For Sheet 2:

    python3 -B _build/growth-to-rotation/sheet-2-src/assemble.py growth-to-rotation/Growth-to-Rotation-2-Imaginary-Numbers-and-the-Geometry-of-Multiplication.html
    python3 -B _build/growth-to-rotation/sheet-2-src/verify.py

For Sheet 3:

    python3 -B _build/growth-to-rotation/sheet-3-src/assemble.py growth-to-rotation/Growth-to-Rotation-3-Discovering-Eulers-Formula.html
    python3 -B _build/growth-to-rotation/sheet-3-src/verify.py

`verify.py` should end with `ALL CHECKS PASSED`. It recomputes every stored answer, printed equality, table cell and function value, and it compares every piece of text with its reviewed fingerprint. After a change to the text, read the change, then run `verify.py --pin` (and `--identities`, `--forms` or, on Sheets 2 and 3, `--questions` if it asks for them).

After a change to a theorem card of any sheet, run `python3 g2r_theorems.py` in `shell/` and rebuild the sheets that cite that theorem. Each sheet's `verify.py` reports a `proofkit_theorems.json` that no longer matches the sources.

`verify.py` also lays the sources out with the proof kit and compares what the kit did with the counts pinned in `KIT_COUNTS` (Keys stacked, citations linked, chains stacked). `verify.py --kit` prints the full list. After a change that moves a count, read that list and then update `KIT_COUNTS`. The kit's styles and script are part of the page, so rebuild this sheet after a change to `proofkit.css` or `proofkit.js`.

The sheet carries its "Back to the library" links in its sources, so `_build/add_library_links.py` does not need to run on it.

## Checks run on Sheet 1 (2026-12-22)

- Answer checker: 56 question boxes, 20 drill items, 20 quiz questions, 196 printed equalities and inequalities, 142 table cells, 137 identities with letters, 55 function values, 206 standard forms, 51 figure controls and 312 sentences tied to a computed condition. All pass.
- Browser tests: every tab renders with no math errors; 2094 comparisons of what the page shows against values computed outside it; 399 checks of what the figures draw; no layout problem at phone widths of 360, 375 and 390 px.
- Planted errors: of 3036 printed numbers changed one at a time, 3002 were caught (the other 34 change a stored answer in its 11th digit or later, or leave the accepted answers the same). All flipped inequalities and signs, swapped letters and swapped words were caught, and so were 20 of 20 errors planted in the figure code.
- Proof kit (2026-12-24): 15 Keys stacked, 49 citation links and 2 long chains stacked. The answer checker passes with the kit's checks added. Browser tests on the rebuilt page: the render, interaction (2094 comparisons) and drawing (399 checks) tests pass, the kit test passes on a desktop width and at 360, 375 and 390 px (every link hovered or tapped, every Key and chain measured), and the phone test finds no layout problem. Planted errors after the change, with the fingerprints off: 4 of 4 errors planted in Keys and citations were caught, the flipped inequalities, signs, letters and words gave the same counts as on 2026-12-22, and 2592 of the 3036 changed numbers were caught (2585 before the kit's checks).

## Checks run on Sheet 2 (2026-12-24)

- Answer checker: 74 question boxes, 20 drill items, 20 quiz questions, 443 printed equalities and inequalities, 128 table cells, 216 identities with letters, 1011 standard forms, 21 figure controls, 292 facts stated in words (lengths, angles, points, conjugates, remainders), 93 of the 104 questions worked out a second time from their own words, and 282 sentences tied to a computed condition. All pass.
- Browser tests: every tab renders with no math errors; 1300 comparisons of what the page shows against values computed outside it; 1174 checks of what the figures draw; the proof kit test passes on a desktop width and at 360, 375 and 390 px; no layout problem at those phone widths.
- Planted errors: of 3592 printed numbers changed one at a time, 3401 were caught by recomputing alone and 3585 with the fingerprints on (the other 7 change a stored answer in its 11th digit or later, or an ordering rule of the proof builder that another rule already implies). All flipped inequalities and signs, swapped letters and swapped words were caught, and so were 32 of 32 errors planted in the figure code.
- Proof kit: 13 Keys stacked, 49 citation links (2 to Sheet 1) and 3 long chains stacked.

## Checks run on Sheet 3 (2026-12-25)

- Answer checker: 89 question boxes, 20 drill items, 20 quiz questions, 316 printed equalities and inequalities, 127 table cells, 314 identities with letters, 39 function values, 1364 standard forms, 19 figure controls, 77 facts stated in words (radians and degrees, turns, lengths, angles, real and imaginary parts), 59 limits, 22 terms of the infinite sums, 211 citations of theorems and sheets, 107 questions worked out a second time from their own words, and 220 sentences tied to a computed condition. All pass.
- Browser tests: every tab renders with no math errors; 1170 comparisons of what the page shows against values computed outside it; 2073 checks of what the figures draw, on a desktop width and on a phone width; the proof kit test passes on a desktop width and at 360, 375 and 390 px; no layout problem at those phone widths.
- Planted errors: of 3179 printed numbers changed one at a time, 2873 were caught by recomputing alone and 3146 with the fingerprints on (the other 33 change a stored answer in its 11th digit or later). All flipped inequalities and signs, swapped letters and swapped words were caught with the fingerprints on (by recomputing alone: 105 of 105 inequalities, 447 of 460 signs, 4095 of 4603 letters, 664 of 3690 words). All 50 errors planted in the figure code were caught.
- Proof kit: 14 Keys stacked, 108 citation links (25 to Sheets 1 and 2) and 1 long chain stacked.

The browser tests and the planted-error tests are kept outside the library.
