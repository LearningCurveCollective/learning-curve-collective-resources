# ACT Reading strategy sheet build kit

Builds `test-prep/act/ACT-Reading-One-Passage-Three-Strategies.html` (ACT Reading: One Passage, Three Strategies).

One original ACT-style passage (about 900 words, 7 paragraphs) and its 9 questions are worked three times, once on
each strategy tab: Passage First, Questions First, Paragraph by Paragraph. For every question the student taps the
sentences that prove the answer, compares them with a model proof, chooses, and reads why each choice works or does
not. A Compare tab collects time, score, proof found and the student's own rating for each strategy.

## Files
- `content_act_reading.py`: the passage, the questions, the three walks and all copy. Source of truth. Fix content
  here and rebuild; do not hand-edit the generated HTML. `SOURCES` lists where each fact in the passage comes from.
- `ar_lib.py`: helpers (the passage markup, the walk frame, the data block the page script reads).
- `engine_act_reading.js`, `extra_act_reading.css`: the step-by-step walk, the tap-the-proof interaction, the clocks,
  Compare, saving and the results report, and their styles.
- `build_act_reading.py`: assembles the sheet. The head styles, header and footer come from the live SAT Grammar 2
  file, and the results kit (autosave, "Results for your tutor") from the SAT math skill folder.
- `verify_act_reading.py`: answer and consistency checker (the docstring lists the groups of checks).
- `planted_errors.py`: plants 124 mistakes, one at a time, and expects `verify_act_reading.py` to catch each one with
  the check named for it.
- `test_act_reading.py`: browser checks (needs Python Playwright and Chrome; pass the Chrome path as a second argument
  if it is not `/usr/bin/google-chrome`). `planted_browser.py` breaks 36 behaviours and expects the browser checks to
  fail on each one.

## Rebuild
From this folder:

    python3 build_act_reading.py ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/act

Then check it:

    python3 verify_act_reading.py ../../test-prep/act/ACT-Reading-One-Passage-Three-Strategies.html
    python3 planted_errors.py ../../test-prep/act/ACT-Reading-One-Passage-Three-Strategies.html
    python3 ../grammar-commas/wording_check.py ../../test-prep/act/ACT-Reading-One-Passage-Three-Strategies.html
    python3 test_act_reading.py ../../test-prep/act/ACT-Reading-One-Passage-Three-Strategies.html
    python3 planted_browser.py ../../test-prep/act/ACT-Reading-One-Passage-Three-Strategies.html
    python3 ../add_library_links.py --check

## Changing a question or the passage
A program cannot solve a reading question, so the checker keeps its own short answer key. In
`verify_act_reading.py`, `KEY` holds each answer's letter and a few words the correct choice must contain, `PROOF`
holds a few words from each model proof sentence, and `SENTS_PER_PARA` holds the number of sentences in each
paragraph. A change to an answer, to the order of the choices, or to the sentences of the passage has to be made in
the content file and in those tables. That is on purpose.

- Sentences are named `paragraph.sentence` ("4.4"). Adding or cutting a sentence renumbers the ones after it in
  that paragraph, so recheck every `model` and `also` list that points there.
- Every choice other than the key needs one of the six labels in `FAILS` and an explanation. "One part only" is for
  whole-passage questions, and "Another meaning" is for the word question.
- Words inside `<em>` in an explanation are treated as quoted from the passage when they are three words or longer,
  and the checker fails if the passage does not contain them.
- Keep the correct choice from being the longest one too often. The checker allows it in one to three questions.
- After a change to the passage or the questions, run a blind solve: give a fresh reader the passage and the
  questions without the key, and compare the answers. The first version was solved blind 9 of 9.

## Notes
- Storage key: `lcc-rk:act-reading-one-passage-three-strategies:progress`.
- The sheet points to paragraphs, not line numbers, because line breaks move with the width of the screen. It uses
  A to D for the choices and makes no statement about how ACT letters its choices.
- Each strategy keeps its own answers and its own clock. A clock runs only while its tab is open, from the Start
  button to the last question. Labels a student types for the passage map are kept in the browser and are not part
  of the results report.
- The floating "Results for your tutor" button is hidden on the three strategy tabs, where it would cover the
  passage. It shows on Game Plan and Compare, and Compare has the "send to your tutor" card.
- The results kit saves on any button press, so the welcome-back note can appear after a visit in which nothing was
  answered. That is how the kit behaves on every sheet that uses it.
- Test facts in the copy were checked against act.org in December 2026: Reading has 36 questions (27 scored) in
  40 minutes; the practice test in *Preparing for the ACT* has four sets of 9 questions (three long passages and one
  pair of shorter ones); the three reporting categories and their shares (Key Ideas and Details 44 to 52 percent,
  Craft and Structure 26 to 33, Integration of Knowledge and Ideas 19 to 26); and ACT's two reading tips (read the
  entire passage carefully before answering; refer to the passage when answering). The trademark line names
  ACT Education Corp., the owner named on ACT's current materials. Recheck these if the test changes.
- The passage is nonfiction written for this sheet. Its facts were checked against A. E. Douglass's December 1929
  National Geographic article, the University of Arizona tree-ring laboratory's history page, and two secondary
  accounts. The list is in `SOURCES` in the content file, for an educator's review.
- The shell and the results kit are read from the live Grammar 2 file and the skill folder each time, so a change
  there carries into the next build of this sheet. Rebuild and run the checks after such a change.
