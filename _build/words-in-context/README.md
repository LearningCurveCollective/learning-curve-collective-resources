# Words in Context strategy sheet build kit

Builds `test-prep/sat/SAT-Words-in-Context-Strategy.html` (SAT Words in Context: Strategy).

The sheet teaches a five-step method (cover the choices, find the clue, say your own word, match, reread) and is built
on the same shell and parts as the comma series, so it looks and behaves like SAT Grammar 3 to 5.

## The word rule
The three practice sets (SAT Words in Context 1 to 3) teach 120 study words. **No answer choice, list word or running
text on this sheet may use any of those 120 words, in any form**, so a student never meets the same word twice.
`verify_wic.py` reads the 120 words straight from the three sets and fails the build check if one appears. It also
fails if a choice here is an answer choice in the sets, or if a choice is used twice on this sheet.

## Files
- `content_wic_strategy.py`: all copy, examples and questions. Source of truth. Fix content here and rebuild; do not
  hand-edit the generated HTML.
- `wic_lib.py`: helpers for this sheet on top of the comma kit's `lib.py` (SAT-style question blocks, the
  type-your-word item, the tap-the-clue item, the word list).
- `engine_wic.js`, `extra_wic.css`: the two interactions that are new here and their styles.
- `kit_ext_wic.js`: saves the word a student types before the choices appear and adds it to the results for a tutor.
- `build_wic.py`: assembles the sheet. Shared parts are read from `../grammar-commas/` (`lib.py`, `engine.js`,
  `engine_choose.js`, `extra.css`, `extra_choose.css`, `kit_ext.js`), the shell from the live SAT Grammar 2 file, and
  the results kit from the SAT math skill folder.
- `verify_wic.py`: answer, clue and word-overlap checker (see the docstring for the full list of checks).
- `planted_errors.py`: plants 38 mistakes, one at a time, and expects `verify_wic.py` to catch each one.
- `test_wic.py`: browser checks, including My Answers at 390, 360 and 320px once the practice section is scored (needs
  Python Playwright and Chrome; pass the Chrome path as a third argument if it is not `/usr/bin/google-chrome`).
  `planted_browser.py` breaks 13 behaviors and expects `test_wic.py` to catch each one.

## Rebuild
From this folder:

    python3 build_wic.py content_wic_strategy ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat

The build rewrites the sheet in `test-prep/sat/` and writes `wic_strategy_items.json` beside the builder (every item
with its key, clue and plain word; git ignores it). Then check it:

    python3 verify_wic.py wic_strategy_items.json ../../test-prep/sat/SAT-Words-in-Context-Strategy.html ../../test-prep/sat
    python3 planted_errors.py wic_strategy_items.json ../../test-prep/sat/SAT-Words-in-Context-Strategy.html ../../test-prep/sat
    python3 ../grammar-commas/wording_check.py ../../test-prep/sat/SAT-Words-in-Context-Strategy.html
    python3 test_wic.py ../../test-prep/sat/SAT-Words-in-Context-Strategy.html wic_strategy_items.json
    python3 planted_browser.py ../../test-prep/sat/SAT-Words-in-Context-Strategy.html wic_strategy_items.json
    python3 ../grammar-commas/test_save_all.py ../../test-prep/sat --only Words-in-Context-Strategy
    python3 ../add_library_links.py --check

The sheet saves every answer the way the grammar sheets do, lesson questions and first picks included, because it
shares their script (`../grammar-commas/README.md`, "What a sheet saves"). `engine_wic.js` keeps the first pick of a
find-the-clue item. The sheet has no tag file, so `test_save_all.py` runs everything on it except the tag checks.

## Notes
- The shell, the shared script and the shared styles are read from the comma kit and the live Grammar 2 file each
  time, so a change there carries into the next build of this sheet. Rebuild and run the checks after such a change.
- The phone rule for the By skill and By pattern rows of My Answers comes from the Grammar 2 stylesheet (one copy, right
  after the 220px label rule). Without it a row runs 29px past a 320px screen once the practice section is scored.
- A quick choice (and the choices of a type-your-word item) takes the first pick: a miss shows the note for that
  choice, marks the answer and locks the item.
- Lines marked REVIEW in the checker's output are for a person to read. They list everyday words that begin like a
  study word (cover and Covert, fruit and Fruitless); they do not fail the run.
- Adding a word to the three practice sets later can make this sheet fail the check. That is intended: swap the word
  here.
- Test facts in the copy were checked on 2026-12-19 against College Board pages: Reading and Writing has 54 questions
  in 64 minutes (so "a little over a minute per question"), Words in Context sits under Craft and Structure, and the
  two question stems are quoted from an official practice test. Recheck them if the test changes.
- Storage key: `lcc-rk:sat-words-in-context-strategy:progress`.
