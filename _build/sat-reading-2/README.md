# SAT Reading 2: Three Strategies, Mixed Review

Builder for `test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html`.

The sheet has 12 short SAT-style texts with one question each (words in context,
purpose, main idea, evidence, inference, sentence boundaries, three comma
questions, a transition, and student notes). The same 12 questions appear on
three strategy tabs (Text First, Question First, Check Each Choice). On each
question the student taps the proof, and the sheet shows the model proof in gold.

## Files

- `content.py`: every word a student reads (questions, choices, reasons, proof
  marking, route notes). Fix content here, then rebuild. Do not edit the HTML.
- `build_sat_reading2.py`: writes the single HTML file.
- `shell.css`, `engine.js`, `logo-base64.txt`: styles, behavior, logo.
- `verify_sat_reading2.py`: answer checker (second answer key, second proof key,
  rule engines for the grammar, transition and Student Notes questions, the
  number facts in each text with their sources, SAT format, wording rules, and
  checks on the built file).
- `tests/planted_errors.py`: plants mistakes and confirms the checker reports each.
- `tests/browser_test.py`: works every question on all three tabs in a headless
  browser, then Compare, the report download, restore, clears, Answers, tab
  navigation, keyboard, timer, and phone fit at 360 and 390 px.
- `tests/shot.py`: screenshots for a visual check.

## Rebuild and check (from the library folder)

    python3 _build/sat-reading-2/build_sat_reading2.py test-prep/sat
    python3 _build/sat-reading-2/verify_sat_reading2.py --html test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html --library test-prep/sat
    python3 _build/sat-reading-2/tests/planted_errors.py test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html

The browser test needs Playwright and a Chrome binary:

    python3 _build/sat-reading-2/tests/browser_test.py test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html /path/to/chrome

Outside requests are blocked during the test, so the layout checks use fallback
fonts unless the real ones are supplied. To test with Inter and Space Grotesk:
`npm install @fontsource/inter @fontsource/space-grotesk` in any folder, then
set `LCC_FONT_DIR` to that folder when you run the test.

## Notes

- Key: 1B 2C 3A 4D 5A 6C 7C 8B 9D 10A 11D 12B. An independent solve with no key
  given returned the same answers (2026-12-20).
- The builder writes the "Back to the library" links itself, in the form
  `_build/add_library_links.py` uses, so that script reports nothing to add.
- Saved work lives in the browser under `lcc-sat-reading-2-three-strategies:v1`.
  Changing the key, or the order of the questions, loses students' saved work.
- No em dashes anywhere in the copy. The checker fails the build if one appears.
