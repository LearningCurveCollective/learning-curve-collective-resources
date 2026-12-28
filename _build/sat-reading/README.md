# SAT Reading series build kit (SAT Reading 3 on)

Builds the reading-skill sheets that follow SAT Reading 2: short texts of 25 to 150 words with one question each, in
the same shell and with the same parts as the comma series, so a sheet looks and behaves like SAT Grammar 3 to 11.

Built so far:

- `test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html` (SAT Reading 3: Main Idea and Details), from
  `content_reading3.py`.
- `test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html` (SAT Reading 4: Text Structure and Purpose), from
  `content_reading4.py`.
- `test-prep/sat/SAT-Reading-5-Textual-Evidence.html` (SAT Reading 5: Textual Evidence), from `content_reading5.py`.
- `test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html` (SAT Reading 6: Quantitative Evidence), from
  `content_reading6.py`.
- `test-prep/sat/SAT-Reading-7-Inferences.html` (SAT Reading 7: Inferences), from `content_reading7.py`.
- `test-prep/sat/SAT-Reading-8-Cross-Text-Connections.html` (SAT Reading 8: Cross-Text Connections), from
  `content_reading8.py`.
- `test-prep/sat/SAT-Reading-9-Reading-Skills-Mixed-Review.html` (SAT Reading 9: Reading Skills, Mixed Review),
  from `content_reading9.py`. It is the last sheet of the series.

## Tags
Every question carries a **skill tag**, and every choice that is not the answer carries a **mistake tag** with a
one-line reason. The tags feed three things: the label a student sees on a missed choice, the "How your choices
missed" count on My Answers, and the results a student sends to a tutor.

- Skill ids come from the shared skills map (`skill-map.json`, the micro-skills under each College Board skill).
  Reading 3 uses the 14 ids under `central-ideas`, Reading 4 the 10 under `text-structure`, Reading 5 the 7
  under `coe-textual`, Reading 6 the 7 under `coe-quant`, Reading 7 the 12 under `inferences` (which include the
  three "logic of claims" skills), and Reading 8 the 6 under `cross-text`. Each sheet's `SKILLS` table maps an id to the name a student sees,
  and `TAUGHT` records the tab where the sheet teaches it (both are written to the items file). Reading 9 reviews
  28 of those ids and teaches one new skill, `reading-name-the-question` (name the kind of question before
  answering it), which the map keeper added to the map for this sheet.
- Mistake tags are in `rlib.MISTAKES`, shared by the whole series: too narrow, too broad, not in the text, opposite,
  too strong, half right, same words with a different claim, does not answer the question, outside knowledge.
  Student copy says a choice "misses"; it does not use the word "wrong".
- A mistake added after a sheet was filed goes in `rlib.MORE_MISTAKES`, and a sheet that needs it names it with
  `use_mistakes()`, so the pages of earlier sheets do not change. Reading 4 adds "different part of the text" (the
  label a student sees does not say "wrong"). Reading 5 adds "on the topic, off the claim" and "half of what the
  question asks". Reading 6 adds two of the list's `data` type: "read a different row, column or line"
  (`data.other-row-or-column`) and "missed the scale or the units" (`data.scale-missed`). Reading 7 adds "if-then
  reversed" (`text.reversed-if-then`) and "link read as a cause" (`text.link-as-cause`), both already in the list.
  Reading 8 adds "the other author's view" (`text.other-author`), also already in the list.
- Mistake ids are the ids of the library's mistake list (`diagnostic-platform/mistakes.json` in the project files,
  type `text`): `text.too-narrow`, `text.reversed`, `text.off-claim` and so on. Each sheet calls `use_guide_ids()`
  after `use_mistakes()`. Reading 3 and 4 were filed with shorter placeholder ids (`too-narrow`, `wrong-part`) and
  were renamed on 2026-12-25 (Torin: "let's just do it now"); `rlib.GUIDE_IDS` is the table. A page keeps the id
  in `data-m` and the label in `data-lab`. Saved answers hold only which choice was picked, so a rename changes
  nothing a student saved. A results file downloaded before the rename carries the older ids, which the list still
  accepts as older ids.
- `write_tags.py` copies the tags of a built sheet into its tag file for the diagnostic platform
  (`python3 write_tags.py reading5_items.json <tags folder>`), and `check_tags.py` in that folder checks it. A quick
  option with no named mistake carries the type alone: `data` when the item is about reading or comparing values in a
  table or graph, `text` otherwise.

## Literary texts
Stories and poems are real public-domain excerpts, quoted word for word. Each one names its source in the sheet's
`LIT` table (a Project Gutenberg ebook, read from the GITenberg mirror on GitHub). `check_sources.py` downloads each
source and confirms that every excerpt and every quoted line appears in it; `sources_checked.json` is its record
(address and SHA-256 of each source, result for each excerpt). An em dash inside a quoted poem or story is the
author's and stays. Informational texts and all questions are original.

## Files
- `content_reading3.py`, `content_reading4.py`, `content_reading5.py`, `content_reading6.py`, `content_reading7.py`,
  `content_reading8.py`: all copy, texts,
  tables and graphs, questions, reasons and tags for one sheet each.
  Source of truth. Fix content here and rebuild; do not hand-edit the generated HTML.
- `rlib.py`: helpers for the series on top of the comma kit's `lib.py`: the question card (`rq`, with a tag and a
  reason for every choice), lesson, practice and exit versions of it, the own-words box, tap-a-sentence and
  quick-choice items, the mistake tags, and the items file. From Reading 6 it also draws tables and graphs:
  `fig_table`, `fig_bar`, `fig_line` and `fig_scatter` return a figure that goes into a question with
  `prose(..., fig=...)` or above a group of quick items with `figblock()`. A sheet that uses them sets
  `CSS = FIG_CSS` and prints `FIG_DEFS` once near the top of the page. Sheets that do not use them build to the
  same pages as before. From Reading 8 a question can have two texts: `pair(text1, text2)` in place of the text
  prints them under the labels Text 1 and Text 2, the items file keeps both in `texts`, and a sheet that uses pairs
  sets `CSS = PAIR_CSS`. Reading 3 to 7 build to the same pages as before that change.
- `engine_read.js`, `extra_read.css`: the reading interactions and their styles (lesson questions that allow another
  try, the own-words box, reasons for every choice after scoring, the count of labels on My Answers).
- `kit_ext_read.js`: adds the skill id and, on a miss, the mistake id and label to the results for a tutor, for
  the practice questions and for the lesson questions (there the miss is the choice picked first).
- What a sheet saves: every lesson question is saved with the Skill Practice items, as `lq<N>` for the Nth lesson
  question on the page (the tag file's `lesson-NN`): the first pick, the last pick, the tries, the choices that
  missed and the sentence typed in the own-words box. The whole format, and the test that guards it
  (`test_save_all.py`), are in `../grammar-commas/README.md` under "What a sheet saves". Run that test after a change
  to `engine_read.js` or `kit_ext_read.js`.
- `report_plain_read.js`: writes the results report for a tutor without the math renderer. The build adds it only
  to a sheet that has a dollar sign in its tabs or its Skill Practice items (Reading 5, 6 and 8 so far); see
  "Dollar signs and the results report" in the Notes.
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
- `verify_reading5.py`, `test_reading5.py`: the same two checks for Reading 5, with that sheet's own key. The
  checker's rules for evidence questions: the question matches the skill (support, weaken, a statement that
  illustrates, a quotation that illustrates) and names a claim that is a word of the text; nothing is underlined
  and no question has a source line, because every text is ours; in a quotation question the text opens with the
  title, the claim follows "In the novel", "In the story" or "In the poem", and each choice is a quotation that
  the build recorded for the source check under the work the question names; every question has a choice that is
  on the topic and off the claim; a "match every part" question has a choice that covers half of the claim. The
  browser test compares every choice on the page with the items file, and its `--planted` run breaks 23 behaviors.
- `verify_reading6.py`, `test_reading6.py`: the same two checks for Reading 6, with that sheet's own key and its
  own copy of every table and graph. For each choice the checker holds a short test written against its own copy
  of the data, and it works out from the test whether the choice is true: the answer has to be true, a choice
  labeled off the claim or half of the task has to be true, and a choice labeled as a misread row, a missed scale
  or half right has to be untrue. Every number in a choice has to be used by its test, counting repeats. The
  checker also reads each table cell, bar height, line point and dot back from the built page and compares it
  with its own data, requires every graphed value to be on a gridline or halfway between two, and applies the
  series rules on answer letters and answer lengths. The browser test checks at every width that each question
  shows the table or graph the checker expects, that no label is cut off or printed over another, that a graph
  with two or three things drawn has a key, and that no table needs sideways scrolling; its `--planted` run
  breaks 25 behaviors.
- `verify_reading7.py`, `test_reading7.py`: the same two checks for Reading 7, with that sheet's own key. The
  checker's rules for this sheet: a completion question asks "Which choice most logically completes the text?" and
  its text ends with the one blank; a story question has an introduction, a source and no blank; an if-then question
  has a choice that turns the rule around, a link question a choice that reads the link as a cause, a "not too
  strong" question a choice that is too strong or too broad, and a question that turns or rules out an explanation
  a choice that keeps the side the text sets aside; the two labels of the If-Then Claims tab appear only where that
  tab's skills are asked. For each "Use the rule" item the checker holds the kind of rule and the fact given and
  works out by itself whether anything follows. The browser test's `--planted` run breaks 24 behaviors.
- `verify_reading8.py`, `test_reading8.py`: the same two checks for Reading 8, with that sheet's own key. The
  checker's rules for two-text questions: each text has 40 to 90 words and a pair no more than 160; the question
  follows the form of its skill, and a person it places in a text is named in that text; part of Text 1 is
  underlined when, and only when, the question says "underlined"; the answer's proof points to words in both
  texts; a relationship choice begins "Text 2" and a difference choice has two halves; an agreement question has a
  choice that only one author holds, an "agrees in part" question has an answer with "but", at least three choices
  with "but" and a choice that goes too far, a response or relationship question has a choice that gets the link
  backward (or, for a response, one that belongs to the other author), and a difference question has a choice that
  trades the two views. Wording must not give the answer away: the answer is never the only choice with a cautious
  word, at least three answers use a strong word that the texts support, and the answer is the only choice
  without a strong word in no more than a quarter of the questions. No text or choice has two dollar signs and no
  reason has one (see the Reading 8 notes). The browser test checks the two labeled texts of every question at
  every width, and its `--planted` run breaks 30 behaviors.
- `verify_reading9.py`, `test_reading9.py`: the same two checks for Reading 9, with that sheet's own key. The
  checker holds its own answer key, its own skill for every question (and the area each skill rolls up to, which
  is what My Answers counts), its own copy of all eight tables and graphs with a truth test for every choice that
  cites a number, and for every quick item the answer in words. It knows the stem form of each kind of question,
  so a question tagged with one kind and worded as another is caught, and it checks that the three pairs of
  questions on the Same Text tab really share a text. The length rule covers the lesson, practice, exit and
  quick-question groups. An exclamation point inside a quoted poem or story is the author's and is not counted.
  Its `--planted` run makes 1,787 errors. The browser test's `--planted` run breaks 37 behaviors.
- `write_tags.py`: writes a sheet's tag file from its items file (see Tags).
- `check_sources.py`, `sources_checked.json`, `reading4_sources_checked.json`, `reading5_sources_checked.json`,
  `reading7_sources_checked.json`, `reading9_sources_checked.json`: the
  word-for-word check of the literary texts and quotations, and its record for each sheet. Give `--out` for any
  sheet after Reading 3, or the default name overwrites Reading 3's record. On Reading 5 the things checked are the
  38 quotations (`SNIPPETS`, filled by `qt()` and `quoted()`), since the texts around them are ours.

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

For Reading 5:

    python3 build_reading.py content_reading5 ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat
    python3 verify_reading5.py ../../test-prep/sat/SAT-Reading-5-Textual-Evidence.html reading5_items.json
    python3 verify_reading5.py ../../test-prep/sat/SAT-Reading-5-Textual-Evidence.html reading5_items.json --planted
    python3 check_sources.py reading5_items.json --out reading5_sources_checked.json
    python3 ../grammar-commas/wording_check.py ../../test-prep/sat/SAT-Reading-5-Textual-Evidence.html
    python3 ../grammar-commas/test_phone.py ../../test-prep/sat/SAT-Reading-5-Textual-Evidence.html
    python3 test_reading5.py ../../test-prep/sat/SAT-Reading-5-Textual-Evidence.html reading5_items.json ../..
    python3 test_reading5.py ../../test-prep/sat/SAT-Reading-5-Textual-Evidence.html reading5_items.json --planted

For Reading 6 (no source check: every text is ours and nothing is quoted):

    python3 build_reading.py content_reading6 ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat
    python3 verify_reading6.py ../../test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html reading6_items.json
    python3 verify_reading6.py ../../test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html reading6_items.json --planted
    python3 ../grammar-commas/wording_check.py ../../test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html
    python3 ../grammar-commas/test_phone.py ../../test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html
    python3 test_reading6.py ../../test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html reading6_items.json ../..
    python3 test_reading6.py ../../test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html reading6_items.json --planted

For Reading 7:

    python3 build_reading.py content_reading7 ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat
    python3 verify_reading7.py ../../test-prep/sat/SAT-Reading-7-Inferences.html reading7_items.json
    python3 verify_reading7.py ../../test-prep/sat/SAT-Reading-7-Inferences.html reading7_items.json --planted
    python3 check_sources.py reading7_items.json --out reading7_sources_checked.json
    python3 ../grammar-commas/wording_check.py ../../test-prep/sat/SAT-Reading-7-Inferences.html
    python3 ../grammar-commas/test_phone.py ../../test-prep/sat/SAT-Reading-7-Inferences.html
    python3 test_reading7.py ../../test-prep/sat/SAT-Reading-7-Inferences.html reading7_items.json ../..
    python3 test_reading7.py ../../test-prep/sat/SAT-Reading-7-Inferences.html reading7_items.json --planted

For Reading 8 (no source check: every text is ours and nothing is quoted):

    python3 build_reading.py content_reading8 ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat
    python3 verify_reading8.py ../../test-prep/sat/SAT-Reading-8-Cross-Text-Connections.html reading8_items.json
    python3 verify_reading8.py ../../test-prep/sat/SAT-Reading-8-Cross-Text-Connections.html reading8_items.json --planted
    python3 ../grammar-commas/wording_check.py ../../test-prep/sat/SAT-Reading-8-Cross-Text-Connections.html
    python3 ../grammar-commas/test_phone.py ../../test-prep/sat/SAT-Reading-8-Cross-Text-Connections.html
    python3 test_reading8.py ../../test-prep/sat/SAT-Reading-8-Cross-Text-Connections.html reading8_items.json ../..
    python3 test_reading8.py ../../test-prep/sat/SAT-Reading-8-Cross-Text-Connections.html reading8_items.json --planted

For Reading 9:

    python3 build_reading.py content_reading9 ../grammar-commas ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat
    python3 verify_reading9.py ../../test-prep/sat/SAT-Reading-9-Reading-Skills-Mixed-Review.html reading9_items.json
    python3 verify_reading9.py ../../test-prep/sat/SAT-Reading-9-Reading-Skills-Mixed-Review.html reading9_items.json --planted
    python3 check_sources.py reading9_items.json --out reading9_sources_checked.json
    python3 ../grammar-commas/wording_check.py ../../test-prep/sat/SAT-Reading-9-Reading-Skills-Mixed-Review.html
    python3 ../grammar-commas/test_phone.py ../../test-prep/sat/SAT-Reading-9-Reading-Skills-Mixed-Review.html
    python3 test_reading9.py ../../test-prep/sat/SAT-Reading-9-Reading-Skills-Mixed-Review.html reading9_items.json ../..
    python3 test_reading9.py ../../test-prep/sat/SAT-Reading-9-Reading-Skills-Mixed-Review.html reading9_items.json --planted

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

### Dollar signs and the results report
The results report that a student downloads for a tutor is written by the shared results kit (`rkgReportHtml`). It
loads a math renderer (MathJax, with `$` as the mark for a formula), because the math sheets need it. In that
report everything between two dollar signs in one run of text was shown as a formula: "the Core costs $500 and
runs for 11 hours, while the Bolt costs $650" lost both dollar signs and the spaces between them. The pages
themselves were never affected, because a reading sheet does not load the renderer. A run of text in the report
is one choice, one reason, or one question with its text or texts, so one amount in each of the two texts of a
Reading 8 pair was enough.

Fixed on 2026-12-25 in this kit, not in the shared results kit: `build_reading.py` adds `report_plain_read.js` to
every sheet that has a dollar sign in its tabs or its Skill Practice items. That script takes the renderer out of
the report and marks the report's body for a renderer to skip, so every amount prints as written. No sheet of this
series has typeset math, so nothing is lost. A sheet without a dollar sign is built exactly as before: Reading 3, 4
and 7 did not change by a byte, and Reading 5, 6 and 8 gained that one script and nothing else.

- The browser tests of Reading 5, 6 and 8 check the report: no renderer in it, the skip mark on its body, every
  line with a dollar amount in it as written, and the data for import still in it. Two planted errors take the fix
  out, one half at a time.
- Checked once by eye and by count with a local copy of MathJax 3.2.2, with every question missed in each of the
  three possible ways: 23 formulas in the reports of the three sheets before the fix, none after, and every dollar
  sign shown. The skip mark alone also stops the renderer (the class MathJax 3 skips is `mathjax_ignore`;
  `tex2jax_ignore` is the MathJax 2 name and does nothing in version 3).
- A student who types two dollar amounts in the takeaway box of a sheet without a dollar sign (Reading 3, 4, 7)
  would still see them as a formula in the report. Left as it is, because those sheets have no amounts to write
  about.
- `verify_reading8.py` still holds the rule of one dollar sign in a text or a choice and none in a reason. It is no
  longer needed. Leave it out of the checker of a later sheet.
- Sheets built with other kits (the grammar series, Words in Context) use the same results kit and are not covered
  by this fix.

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

### Reading 5
- Method: Claim First. Find the claim (often in the last sentence, so the first-and-last habit of Reading 3 still
  applies), say what would show it, then test each choice as supports, weakens or neither. The lesson tabs are
  Support and Weaken, Match Every Part, and Quotations.
- Every text is ours, including the short introductions to stories and poems, so the texts carry no source line.
  The quotations in the choices are word for word from public-domain works (the `LIT` table), and the footer says
  so. Quotations avoid lines that an edition prints in capitals or with footnote marks, because the source check
  compares letter case. Hardy's line "At once a voice outburst among" is the reading of the 1901 edition on Project
  Gutenberg; most later printings read "arose", so the sheet does not quote that line.
- Question wording was checked on 2026-12-25 against College Board's practice tests: "Which finding, if true, would
  most directly support ...?" and "Which quotation from ... most effectively illustrates the claim?" are official
  wording. No "weaken" question was found in the two tests read that day, so the weaken question is our wording and
  the sheet makes no statement about how often it appears. For educator review.
- Facts in the 21 informational texts were checked against sources on 2026-12-25 (Clever Hans, organ donor forms,
  London taxi drivers, the pitcher plant and tree shrew, the bystander study, The Migration Series, Reiniger,
  archerfish, Card and Krueger, godwits, the date of Pompeii, Redi, Kuuk Thaayorre, Loftus and Palmer, Nellie Bly,
  Kon-Tiki, Watanabe's pigeons, Steadman on Vermeer, Chaser, Galton's ox, the moai). The Skill Practice claims
  (trees, honey, herons, the late start, the two fields, the museum, bees, notes, basil, the speed limit, sparrows)
  are invented.
- A blind solve of all 54 items by a separate solver that saw only the questions matched the key on 2026-12-25 and
  found no question with two defensible answers. Its doubts led to these changes: Lawrence's captions are "short"
  (some have two sentences); the archerfish answer names new faces of the same brightness; the Kon-Tiki distance was
  taken out (sources give about 7,000 and about 8,000 kilometers); the godwit text says "many of the bar-tailed
  godwits that nest in Alaska"; the bystander text says "what seemed to be other students"; the Tom Sawyer
  question got longer quotations beside its answer.
- Answer lengths: the practice answer is the longest choice in 3 of 16 questions, with the four length ranks used
  four times each. The "sort the finding" items (Supports, Weakens, Neither) are left out of the length rule.
- A tap item whose pieces are not sentences passes `unit='part'` to `tapline`, so a miss reads "Tap a different
  part."
- Refiled on 2026-12-25 with `report_plain_read.js` added and nothing else changed: the minimum wage text ("from
  $4.25 to $5.05") was shown as a formula in the results report for a tutor when that question was missed. See
  "Dollar signs and the results report" in the Notes. The browser test now runs 235 checks and its `--planted` run
  breaks 23 behaviors.
- Storage key: `lcc-rk:sat-reading-5-textual-evidence:progress`.

### Reading 6
- Method: Labels, Claim, Two Checks. Read the labels of the table or graph (title, headings, axis labels, key and
  units), find the claim in the text, then check each choice twice: is it true to the data, and does it fit every
  part of the claim? The lesson tabs are Tables, Graphs, and Match the Claim. The sheet refers back to the claim
  habit of Reading 5.
- Graphs follow the dataviz skill: one axis, thin bars with rounded tops, 2px lines, a marker of a different shape
  for each line with a white ring, hairline gridlines, and a key above the graph when two or three things are
  drawn. The colors `#3F7A3A`, `#C0870F` and `#A8452A` passed the skill's palette check on white on 2026-12-25; the
  brand green and gold did not pass its chroma floor, so graphs use these three. Graphs carry no value labels and
  no hover notes on purpose, because reading a value off the axis is the skill being practiced. Each graph has an
  `aria-label` that lists its values, and in print the second set of bars takes a hatch.
- `fig_line` stops the build when two lines share a point, because one marker hides the other. Two graphs pass
  `shared_ok=True` (the two markets in 2019, the two phones at hour 0), and their texts say the lines start equal.
- Question wording was checked on 2026-12-25 against College Board's SAT Practice Test 6: "Which choice most
  effectively uses data from the table to complete the statement?", "Which choice best describes data from the
  graph that support the researchers' conclusion?" and "Which choice most effectively uses data from the graph to
  complete the text?" are official wording. The sheet also uses the second and third with "table" in place of
  "graph", which is our substitution. For educator review.
- Real data, checked against sources on 2026-12-25: five planets (distance in AU, orbit in Earth years), the Mohs
  hardness of six minerals, the boiling point of water at four elevations (to the nearest 5°C), the year the world's
  population reached each billion (United Nations estimates; 1999 for 6 billion is the UN's long-standing date and
  later revisions give 1998), the melting points of seven metals, and five buildings that have held the title of
  world's tallest (Council on Tall Buildings and Urban Habitat: Sears Tower completed 1974, Taipei 101 508 meters;
  the table says that other buildings have held the title too). The sleep range for ages 13 to 18 is the American
  Academy of Sleep Medicine's, read on a CDC page. Every other table and graph is invented, and the footer says so.
  From general knowledge, not fetched: lettuce seed sprouts poorly in warm soil, leaves reflect green light, and
  copper, silver and gold were cast long before iron, which early furnaces left solid.
- A blind solve of all 54 items by a separate solver that saw only the questions and pictures of the graphs
  matched the key on 2026-12-25. Its doubts led to these changes: the sunflower question lost a choice that could
  be argued (two plants with different sun and the same height); the recycling graph no longer has two lines
  meeting at one point; the sleep scatterplot has no overlapping dots; the tallest-buildings text now claims only
  what its table shows, and the Sears Tower year is 1974; the Ashby text says "faster than it has in any decade
  since" and the highway opens in 1990; the tutoring conclusion compares gains and does not say what caused them;
  the school-travel conclusion compares grades and does not say students switch; the furnace in the metals text
  is at 1,100°C, below the melting point of cast iron; "percentage points" in the phone question; and four answers
  that stood out by their form were rewritten.
- Answer lengths: the practice answer is the longest choice in 1 of 16 questions, with the four length ranks used
  four times each. The fixed-option items (Matches the data, Supports the claim and so on) are left out of the
  length rule.
- Phone widths: a wide table scrolls inside its own box (`.rq-body > * { min-width: 0; }` keeps it from widening
  the question), and at 340px and under the tables use smaller type so that none needs to scroll.
- Refiled on 2026-12-25 with `report_plain_read.js` added and nothing else changed: choices and texts with two
  dollar amounts ("the Core costs $500 ... the Bolt costs $650", "from $2.00 to $1.50") were shown as formulas in
  the results report for a tutor. See "Dollar signs and the results report" in the Notes. The browser test now
  runs 335 checks and its `--planted` run breaks 25 behaviors.
- Storage key: `lcc-rk:sat-reading-6-quantitative-evidence:progress`.

### Reading 7
- Method: Finish It First. List the facts, finish the text in your own words (the words before the blank say what
  kind of statement is missing), then keep the choice that the facts make certain. The lesson tabs are Finish the
  Argument (cause and effect, a turn, ruling out an explanation, a story), Study Results (what a finding shows,
  explaining a surprise, a conclusion that is not too strong) and If-Then Claims (what an if-then lets you say,
  only if and requires, a link is not a cause). The Game Plan teaches "must be true, not could be true".
- Two labels are new on this sheet, "If-then reversed" and "Link read as a cause". The checker allows them only on
  the questions of the If-Then Claims tab.
- Skill Practice has four sets: must be true or could be true (three fixed options), finish the thought, use the
  rule (one option is always "Nothing follows."), and how far the finding goes. The two "after a turn" items ask
  "Which ending fits the word however?" (or although), because the turning word decides them, not the facts.
- Two story excerpts are checked against their ebooks by `check_sources.py`: Stevenson's Treasure Island and Wilde's
  "The Canterville Ghost". The excerpt has to be one unbroken run of the book, so the Wilde text is a single
  paragraph and the ghost is described in the introduction.
- Facts in the informational texts were read against sources on 2026-12-25 (mostly Wikipedia pages fetched for this
  build): the wug test, Tinbergen's beewolf and the ring of cones, the magpie mirror study (two of five birds; a
  2020 repeat with more magpies did not get the same result, and the answer's reason says so), the Vinland Map ink,
  Smyrna figs and the wasp brought in 1899, the night-light studies of 1999 and 2000, Tambora and the summer of 1816,
  Stroop 1935, Goldberger 1914, the Federalist word counts of 1964, coffee rust in Ceylon, the ultimatum game, the
  silent crickets of Kauai, Betty the crow (nine hooks; the male never bent the wire), the Senate vote of 49 to 35
  on March 19, 1920, Caro's striped coats on horses, Messerli's chocolate study, Ötzi's pollen, Asch, Sinosauropteryx,
  trilobites, Linear B, the silent k, and ultramarine.
- For educator review, not confirmed by a fetched source: Woodward's "200 years" and the wording "fewer stomata"
  (he measured stomata for a given area of leaf); "most of the children said wugs"; the details of the Wald bomber
  story, which the text calls "an often-told account"; that the fig trees grew well and came from Turkish
  cuttings; that growers ripened no figs before 1899 (a few were ripened by hand pollination about 1890); Stroop's
  "much more slowly"; the year 2012 for Messerli; printers settling spelling in the late 1400s; Roger Payne's
  first name; "orphanages and hospitals" for Goldberger; that Tambora's haze stayed in the upper air well into
  1816. The question for a story, "Based on the text, what is most likely true about ...?", is ours. The
  completion question is the wording College Board uses, but it was not read again from an official test for this
  build. Every short text in Skill Practice and on the Game Plan tab is invented.
- A blind solve of all 55 items by a separate solver that saw only the questions matched the key on 2026-12-25.
  Its notes led to these changes: the map answer now reads "cannot have been drawn before the 1920s"; the crow text
  no longer says that Betty had never been given wire; the Ceylon text asks what a planter had good reason to do,
  which the facts support, and no longer what most planters did; answers that were the only cautious choice among
  flat claims (magpies, night lights, the Federalist, chocolate, Asch, Henrich) now sit beside a choice of the
  same form; choices that could be ruled out by grammar or that were plainly silly were rewritten; and five
  quick items lost an unstated assumption.
- Answer lengths: the practice answer is the longest choice in 2 of 16 questions, with the four length ranks used
  four times each. The fixed-option set (Must be true, Could be true, Cannot be true) is left out of the length
  rule.
- Storage key: `lcc-rk:sat-reading-7-inferences:progress`.

### Reading 8
- Method: One Text at a Time. Say what Text 1 claims (and whose view it is), say what Text 2 claims, name the link
  (agrees, disagrees, agrees in part), then match. The lesson tabs are How Text 2 Responds (three ways to respond,
  the claim the question names or underlines, agreeing in part), Where They Agree (what both accept, and a
  statement that only one author holds) and How the Texts Relate (what Text 2 does with Text 1, the point of
  difference, a text that explains). The Game Plan teaches "reported or held": a view the author reports is not
  always the author's own.
- One label is new on this sheet, "The other author's view". "Opposite" here means that a choice gets the link
  backward, and "Half right" that one part of a choice matches the texts and the other does not.
- Skill Practice has four sets: whose view is it, agrees or disagrees or agrees in part (three fixed options),
  would both agree (four fixed options, two invented pairs of texts), and how the texts relate (three fixed
  options, then three "the two texts differ about" items).
- Every text is ours and nothing is quoted, so the sheet has no table of sources. The 30 pairs in the lessons, the
  Practice Section and the Exit Ticket are about real studies and debates. The pairs on the Game Plan tab and all
  Skill Practice texts are invented.
- Facts were read against sources on 2026-12-25 and 2026-12-26 (mostly Wikipedia pages fetched for this build, and
  the papers' own summaries where a page gave them): Van Wassenbergh's woodpeckers (2022), the Yasuokas on QWERTY
  (2011), Ericsson's violinists, Gladwell's rule and Macnamara's review (2014), Simard and the review by Karst,
  Jones and Hoeksema (2023), Fabian's moths (2024), power posing (2010 and Ranehill 2015), hand stencils (Guthrie,
  Snow 2013), the Djehutihotep painting and the Amsterdam sand experiment (2014), Spinosaurus (Ibrahim 2020, Sereno
  2022), Parry's singers (one song of 13,331 lines by a singer who could not read), the guilty look (Horowitz
  2009), income and happiness (Kahneman and Deaton 2010, Killingsworth 2021), the bluestones (John; the 2015
  quarries), Horner and the healed bite (DePalma 2013), the 1603 Hamlet (the memory theory; Sams), Lomekwi, the ice
  age mammals (Martin 1966), Beethoven's metronome (2020), the dodo (1598, 1662, no more than 50 people, pigs, rats
  and macaques), Salem and ergot (both 1976), color words (Berlin and Kay 1969, the Russian blues 2007), Columbus and
  the round Earth (Irving 1828), the giraffe's neck (Simmons and Scheepers 1996), words for snow (Boas, Pullum,
  Krupnik 2010), White Sands (2021, 2023), the hot hand (1985, Miller and Sanjurjo 2018), Cahokia (Rankin 2021),
  learning styles (Pashler 2008), the sliding rocks of Racetrack Playa (1948; Norris 2014) and the Bayeux Tapestry
  (the Matilda tradition; Odo and English embroiderers).
- For educator review, not confirmed by a fetched source or simplified: that some scholars took the pouring in the
  Djehutihotep scene for a ceremony; how Snow and Guthrie measured the hands; the 2015 quarry team's details; where
  Rankin dug at Cahokia; pollen "from land plants" at White Sands; "music academy" and the teachers' ratings in
  Ericsson's study; the exact findings of Karst's review as worded ("did not deny that fungus can link the roots");
  the Spinosaurus details; the summary of the 2020 metronome study; that critics found Homer's repeats hard to
  explain; Krupnik's conclusion as worded; Pullum's "about as numerous as those of English"; DePalma's first name;
  "a large survey" for Kahneman and Deaton; "a large majority of educators" for learning styles (one review of
  surveys puts it near 89 percent); the 1948 explanation of the sliding rocks as worded, and "rain" for the pond
  that Norris's team watched (rain and melted snow); "perhaps near Canterbury". Question wording: the "how would
  the author of Text 2 most likely respond" form was confirmed in paraphrase from College Board's sample questions.
  The agreement, relationship and difference questions are our wording, and the sheet makes no statement about how
  often each appears.
- A blind solve of all 56 items by a separate solver that saw only the questions matched the key on 2026-12-25 (30
  of 30 and 26 of 26). Its main finding was about form, not content: it could also guess the answers from the
  choices alone, because the answer was the one balanced "right that X, but Y" choice, or the one mild choice among
  absolute ones. The choices were rewritten: every "agrees in part" question now has three choices of the "but"
  form, four answers are firm ("no cushioning at all", "has nothing to do with"), most of the cartoonish extremes
  are gone, and the checker measures all of this. Its other notes led to these changes: two quick items that could
  be read two ways were rewritten (the deer herd, the oak); "none of which they could read or write" became one
  singer who could not read; the hot hand text no longer contradicts itself; the bluestone text says "most" and
  "about 150 miles"; the snow text no longer dates Pullum's essay; the survey figure for learning styles was taken
  out; "mistaken that" is gone from the choices. The rewritten choices were not sent to a second blind solve (the
  series uses one per sheet).
- Three pairs of the first draft reused subjects from other sheets and were replaced after a search of the whole
  library on the Mac: wolves in Yellowstone (Words in Context: Strategy), Tabby's Star (Words in Context 1) and the
  Voynich manuscript (Reading 1). The search in the container had missed them because that copy of the library is
  partial. Run the subject search on the Mac before drafting.
- Dollar signs: the results report for a tutor (built by the shared results kit) loads a math renderer that reads
  two dollar signs in one line as a formula. This sheet keeps to one in a text or a choice and none in a reason,
  and the checker enforces it. That was not enough: the report prints a question with both of its texts as one
  line, so the pair with "$75,000" in each text still became a formula when that question was missed. Fixed for
  Reading 5, 6 and 8 on 2026-12-25 with `report_plain_read.js` (see "Dollar signs and the results report" in the
  Notes). The page was refiled with that one script added; nothing else in it changed.
- Answer lengths: the practice answer is the longest choice in 3 of 16 questions, with the four length ranks used
  four times each. The fixed-option sets of Skill Practice are left out of the length rule.
- Storage key: `lcc-rk:sat-reading-8-cross-text-connections:progress`.

### Reading 9
- What it is: a mixed review of the six kinds of reading question taught in Reading 3 to 8 (main idea and
  details, structure and purpose, textual evidence, tables and graphs, inferences, two texts). Words in Context
  is left out because it has its own sheets. The one new skill is naming the kind of question before answering
  it, taught on the Game Plan and the Name the Question tab and drilled in Skill Practice Set A.
- Tabs: Game Plan, Name the Question (the words in a question that name its kind), Same Text, Different Question
  (three texts, each asked two ways), Six Methods (one line per method with a link back to its sheet), Skill
  Practice (26 scored items in four sets: name the kind, answer this question, name the miss, quick questions),
  Practice Section (22 questions in 28 minutes, mixed in no set order), My Answers (one row for each of the six
  kinds; each question still carries its own micro-skill in `data-skill` and in the tag file), Strategy Tips and
  an Exit Ticket of six questions, one of each kind.
- Keys: practice BDACBADCADBCABDCBADCAB, exit CADBAB. Counts in the practice section: main idea and details 4,
  structure and purpose 5, textual evidence 3, tables and graphs 4, inferences 4, two texts 2.
- The Game Plan uses the school garden text of the earlier Game Plans and the soil table of Reading 6 on purpose:
  the student has met both, so the only new thing on that tab is the habit of naming the question.
- Literary texts are real public-domain excerpts (Lazarus, "The New Colossus"; Burnett, The Secret Garden;
  Austen, Pride and Prejudice; Eliot, Silas Marner), confirmed word for word by `check_sources.py` (7 excerpts
  from 4 sources). Every table, graph and survey is made up for practice, and so are the texts of Skill Practice.
- Facts in the informational texts were read against sources on 2026-12-25 and 2026-12-26 (27 subjects, mostly
  Wikipedia pages fetched for this build). College Board's line that questions testing similar skills are grouped
  together and run from easier to harder was read on its site the same day; the practice intro says only that
  questions of one kind "tend to come together".
- For educator review, not confirmed by a fetched source or simplified: Fosbury as an "American jumper"; Perkin as
  a "chemistry student in London" and the "dark residue"; Lake Missoula "in western Montana" and water that
  "rushed west across Washington"; the first names of Henry Burridge, Paul Linden, Pam Mueller, Gerald Carter and
  Gerald Wilkinson; Mpemba "in the 1960s"; that in 1859 the telegraph "was almost the only electrical network in
  use"; the letter-shape explanation of the bouba and kiki result as worded; Tu Youyou "Around 1970"; the
  Colossus as "a huge statue from ancient Greece" and the Statue of Liberty as "then being built"; "Each autumn"
  for the nutcracker; mole-rats "in large colonies", and the fructose sentence, which is a plain-words summary of
  the 2017 paper; "more than 140 students" in the repeat of the gum study; "an estimated 8,000 soldiers"; "one of
  the first synthetic dyes ever sold" (often called the first; kept measured). Carried from earlier sheets: "64
  minutes for 54 questions" and that reading questions take longer than most. "The wording of SAT reading
  questions tends to repeat" is general knowledge of the test, not a College Board statement. The two question
  wordings shown in the garden table are ours.
- A blind solve of all 66 items by a separate solver that saw only the questions (the two graphs as pictures)
  matched the key on 2026-12-26: 40 of 40 questions and 26 of 26 quick items, with no question it could answer
  two ways and no error in the data. It also guessed 39 of 40 answers from the choices alone, partly because it
  knew the studies. What changed after its report: the two exit questions whose answer was the only cautious
  choice got choices of the same form; four weak choices were replaced with plausible ones (the solar storm, the
  Seoul stream); the bird feeder question got a reversed twin of its answer; two of the longest answers were
  trimmed; five facts were tightened (the soldiers, the dye, the star "identified", the size of the gum repeat,
  the mole-rat sentence); the Bretz and Pardee answer no longer credits Pardee with the dam breaking; three quick
  items were made literal (the bakery detail, the bike lane view, the trail option). The reworked choices were
  not sent to a second blind solve (the series uses one per sheet). A strong solver who knows these studies can
  still guess many answers without the text. That is a limit of using real studies, and it is on the review list.
- Answer lengths after the fixes: the practice answer is the longest choice in 6 of 22 questions (ranks 5, 6, 5,
  6 from shortest to longest); the exit answer is never the longest choice (ranks 2, 2, 3, 1, 3, 3); the lesson
  answers are spread 2, 4, 3, 3.
- The exit cards of Reading 3 to 8 still point to Reading 2 for mixed practice. Pointing them to this sheet
  means rebuilding and refiling those six sheets, which was not done here.
- No text or choice on this sheet has a dollar sign, so the page does not need `report_plain_read.js`.
- Storage key: `lcc-rk:sat-reading-9-reading-skills-mixed-review:progress`.
