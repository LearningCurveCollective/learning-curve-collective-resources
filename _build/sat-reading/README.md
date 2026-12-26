# SAT Reading series build kit (SAT Reading 3 on)

Builds the reading-skill sheets that follow SAT Reading 2: short texts of 25 to 150 words with one question each, in
the same shell and with the same parts as the comma series, so a sheet looks and behaves like SAT Grammar 3 to 11.

Built so far:

- `test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html` (SAT Reading 3: Main Idea and Details), from
  `content_reading3.py`.
- `test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html` (SAT Reading 4: Text Structure and Purpose), from
  `content_reading4.py`.

Planned, in this order: Reading 5 Textual Evidence, 6 Quantitative Evidence, 7 Inferences, 8 Cross-Text Connections,
9 Mixed Review.

## Tags
Every question carries a **skill tag**, and every choice that is not the answer carries a **mistake tag** with a
one-line reason. The tags feed three things: the label a student sees on a missed choice, the "How your choices
missed" count on My Answers, and the results a student sends to a tutor.

- Skill ids come from the shared skills map (`skill-map.json`, the micro-skills under each College Board skill).
  Reading 3 uses the 14 ids under `central-ideas`, and Reading 4 the 10 under `text-structure`. Each sheet's `SKILLS` table maps an id to the name a student sees,
  and `TAUGHT` records the tab where the sheet teaches it (both are written to the items file).
- Mistake tags are in `rlib.MISTAKES`, shared by the whole series: too narrow, too broad, not in the text, opposite,
  too strong, half right, same words with a different claim, does not answer the question, outside knowledge.
  Student copy says a choice "misses"; it does not use the word "wrong".
- A mistake added after a sheet was filed goes in `rlib.MORE_MISTAKES`, and a sheet that needs it names it with
  `use_mistakes()`, so the pages of earlier sheets do not change. Reading 4 adds "different part of the text" (id
  `wrong-part` in the skills map; the label a student sees does not say "wrong").

## Literary texts
Stories and poems are real public-domain excerpts, quoted word for word. Each one names its source in the sheet's
`LIT` table (a Project Gutenberg ebook, read from the GITenberg mirror on GitHub). `check_sources.py` downloads each
source and confirms that every excerpt and every quoted line appears in it; `sources_checked.json` is its record
(address and SHA-256 of each source, result for each excerpt). An em dash inside a quoted poem or story is the
author's and stays. Informational texts and all questions are original.

## Files
- `content_reading3.py`, `content_reading4.py`: all copy, texts, questions, reasons and tags for one sheet each.
  Source of truth. Fix content here and rebuild; do not hand-edit the generated HTML.
- `rlib.py`: helpers for the series on top of the comma kit's `lib.py`: the question card (`rq`, with a tag and a
  reason for every choice), lesson, practice and exit versions of it, the own-words box, tap-a-sentence and
  quick-choice items, the mistake tags, and the items file.
- `engine_read.js`, `extra_read.css`: the reading interactions and their styles (lesson questions that allow another
  try, the own-words box, reasons for every choice after scoring, the count of labels on My Answers).
- `kit_ext_read.js`: adds the skill id and, on a miss, the mistake id and label to the results for a tutor.
- `build_reading.py`: assembles a sheet. Shared parts are read from `../grammar-commas/` (`lib.py`, `engine.js`,
  `engine_choose.js`, `extra.css`, `extra_choose.css`, `kit_ext.js`), the shell from the live SAT Grammar 2 file, and
  the results kit from the SAT math skill folder.
- `verify_reading3.py`: answer and tag checker with its own key and its own skill tag for every question (see the
  docstring for the list of checks). `--planted` damages copies of the items and of the page and expects every one
  to be reported.
- `test_reading3.py`: browser checks, including phone widths of 390, 360 and 320px before and after the practice
  section is scored (needs Python Playwright and Chrome at `/usr/bin/google-chrome`). `--planted` breaks 14
  behaviors of the page in a temporary folder and expects the test to fail each time.
- `verify_reading4.py`, `test_reading4.py`: the same two checks for Reading 4, with that sheet's own key. The checker
  adds rules for this kind of question: the question matches the skill (purpose, function or structure), a function
  question has exactly one underlined part and no other question has any, purpose choices begin "To" and function
  choices begin "It", and a choice tagged "different part of the text" points to words outside the underlined part.
  The browser test checks that the underline is drawn, and its `--planted` run breaks 17 behaviors.
- `check_sources.py`, `sources_checked.json`, `reading4_sources_checked.json`: the word-for-word check of the
  literary texts and its record for each sheet. Give `--out` for any sheet after Reading 3, or the default name
  overwrites Reading 3's record.

## Rebuild
From this folder:

    python3 build_reading.py content_reading3 ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat

The build rewrites the sheet in `test-prep/sat/` and writes `reading3_items.json` beside the builder (every question
with its key, tags, reasons and the words each reason points to; git ignores it). Then check it:

    python3 verify_reading3.py ../../test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html reading3_items.json
    python3 verify_reading3.py ../../test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html reading3_items.json --planted
    python3 check_sources.py reading3_items.json
    python3 ../grammar-commas/wording_check.py ../../test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html
    python3 ../grammar-commas/test_phone.py ../../test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html
    python3 test_reading3.py ../../test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html reading3_items.json ../..
    python3 test_reading3.py ../../test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html reading3_items.json --planted
    python3 ../add_library_links.py --check

For Reading 4, the same steps with its own names:

    python3 build_reading.py content_reading4 ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat
    python3 verify_reading4.py ../../test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html reading4_items.json
    python3 verify_reading4.py ../../test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html reading4_items.json --planted
    python3 check_sources.py reading4_items.json --out reading4_sources_checked.json
    python3 ../grammar-commas/wording_check.py ../../test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html
    python3 ../grammar-commas/test_phone.py ../../test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html
    python3 test_reading4.py ../../test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html reading4_items.json ../..
    python3 test_reading4.py ../../test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html reading4_items.json --planted

## Notes
- The shell, the shared script and the shared styles are read from the comma kit and the live Grammar 2 file each
  time, so a change there carries into the next build of this sheet. Rebuild and run the checks after such a change.
- The comma kit's `test_any.py` does not apply here (it expects comma-kit item types). Use `test_reading3.py`.
- The wording check lists about 50 lines to reread. They are quoted literature, choices that are "too strong" on
  purpose, and the Venus flytrap text, where "trap" is the plant's own part. The one em dash is in a quoted poem.
- The answer checker also balances the questions: three to five of each answer letter in the practice section and no
  letter three times in a row. Answer length must not give the answer away (Torin, 2026-12-25): in each group the
  answer may be the longest choice in at most about a third of the questions and one of the two longest in at most
  five eighths, the practice section needs the answer to be the shortest choice at least three times, and the worded
  quick choices follow the same one-third rule. Reading 3 has the answer as the longest choice in 3 of 16 practice
  questions, with the four length ranks used four times each.
- Main idea method (Torin, 2026-12-25): read the first and last sentences, say the idea in your own words, read the
  middle to confirm, then match. Informational main-idea texts are written so that the last sentence carries the
  point; a text with a turn starts with the view it goes on to correct.
- A wrong choice tagged "same words, different claim" must share a word with the text, one tagged "not in the text"
  must not repeat a five-word run from the text, and one tagged "too strong" must contain a strong word. A reason
  that quotes the text in italics must quote it exactly.
- Facts in the informational texts were checked against sources on 2026-12-25; the texts on a few everyday topics
  (listed in the build thread's notes for review) were written from general knowledge.
- Test facts in the copy were checked on 2026-12-25 against College Board pages: Reading and Writing has 54 questions
  in 64 minutes, and texts run 25 to 150 words. Recheck them if the test changes.
- A blind solve of all 54 items by a separate solver that saw only the questions matched the key on 2026-12-25.
- Storage key: `lcc-rk:sat-reading-3-main-idea-and-details:progress`.

### Reading 4
- Before drafting a sheet, search the library for each subject. Seven texts of the first draft of Reading 4 reused
  subjects from earlier sheets and were replaced; `USED_BEFORE` in `verify_reading4.py` now lists them.
- The method refers back to Reading 3 (first and last sentences for the main idea), then adds "say what it does":
  start with a verb, match the verb of each choice, then the rest.
- Question wording: the purpose question and the underlined-sentence question were checked against College Board's
  sample questions on 2026-12-25. "The underlined portion" and "the overall structure of the text" were not found in
  an official source that day, so the copy describes structure questions in general words.
- Answer lengths: the practice answer is the longest choice in 3 of 16 questions, with the four length ranks used
  four times each. The fixed four-option items of Skill Practice (Name the verb, Sentence job) are left out of the
  length rule, since every item has the same options.
- Facts in the informational texts were checked against sources on 2026-12-25, and a blind solve of all 55 items by
  a separate solver that saw only the questions matched the key. Its doubts about five facts led to softer wording
  (Sequoyah, Leavitt, Eratosthenes, the 2018 marshmallow study, the penny post).
- Storage key: `lcc-rk:sat-reading-4-text-structure-and-purpose:progress`.
