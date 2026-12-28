# Comma series build kit (SAT Grammar 3 to 10)

Builds the SAT comma sheets, SAT Grammar 6: Apostrophes, SAT Grammar 7 (the mixed review), SAT Grammar 8: Verbs, Agreement and Tense, SAT Grammar 9: Pronouns, Agreement and Clear Reference, SAT Grammar 10: Modifiers, Parallel Structure and Comparisons and SAT Grammar 11 (the second mixed review) in `test-prep/sat/`.

| Sheet | Content file | Output |
|---|---|---|
| SAT Grammar 3: Commas 1, Extra Information | `content_commas1.py` | `SAT-Grammar-3-Commas-1-Extra-Information.html` |
| SAT Grammar 4: Commas 2, Essential or Extra? | `content_commas2.py` | `SAT-Grammar-4-Commas-2-Essential-or-Extra.html` |
| SAT Grammar 5: Commas 3, Every Comma Needs a Job | `content_commas3.py` | `SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html` |
| SAT Grammar 6: Apostrophes | `content_apostrophes.py` | `SAT-Grammar-6-Apostrophes.html` |
| SAT Grammar 7: Transitions and Punctuation, Mixed Review | `content_review1.py` | `SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html` |
| SAT Grammar 8: Verbs, Agreement and Tense | `content_verbs.py` | `SAT-Grammar-8-Verbs-Agreement-and-Tense.html` |
| SAT Grammar 9: Pronouns, Agreement and Clear Reference | `content_pronouns.py` | `SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html` |
| SAT Grammar 10: Modifiers, Parallel Structure and Comparisons | `content_modifiers.py` | `SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html` |
| SAT Grammar 11: Verbs, Pronouns and Modifiers, Mixed Review | `content_review2.py` | `SAT-Grammar-11-Verbs-Pronouns-and-Modifiers-Mixed-Review.html` |

## Files
- `content_commas1.py`, `content_commas2.py`, `content_commas3.py`, `content_apostrophes.py`: all copy, examples and questions for each sheet. Source of truth. Fix content here and rebuild; do not hand-edit the generated HTML.
- `lib.py`: helpers shared by the three sheets (question blocks and the Skill Practice items: tap to lift, place the commas, pair or not a pair, jump the gap, quick choice, find the extra comma).
- `engine.js`: the script every sheet gets (timer, practice scoring, tools, the Commas 1 interactions, Next/Back navigation).
- `extra.css`: styles added on top of the Grammar 2 stylesheet.
- `engine_choose.js`, `extra_choose.css`: the quick-choice item used by Commas 2 and 3. `engine_spot.js`, `extra_spot.css`: the find-the-extra-comma item used by Commas 3. A content file lists the ones it needs in `EXTRA_JS` and `EXTRA_CSS`, so the Commas 1 build is unaffected by them.
- `lib_apos.py`, `engine_apos.js`, `extra_apos.css`: the three additions Grammar 6 uses on top of the kit: the possession tree with its word explorer, the walk-the-tree item, and the find-the-extra-apostrophe item (the spot item with words for buttons). The comma builds do not load them.
- `engine_subj.js`, `extra_subj.css`: the additions Grammar 8 uses on top of the kit: the tap-the-subject item (the tap-to-lift item's markup and saved state with its own painting, so the report, autosave and Reset work unchanged), the subject, verb and skipped-piece marks in examples, and the timeline figure. The helpers that write them (`subj`, `timeline`, `S`, `V`, `X`) are in `content_verbs.py`. Other builds do not load them.
- `engine_pron.js`, `extra_pron.css`: the additions Grammar 9 uses on top of the kit: the tap-the-noun item (the tap-to-lift item's markup and saved state with its own painting, like Grammar 8's tap-the-subject item) and the noun and pronoun marks in examples. The helpers that write them (`noun`, `demo`, `N`, `P`) are in `content_pronouns.py`, which also borrows `chips`, `two`, `small` and `steps3` from `content_verbs.py`.
- `engine_mod.js`, `extra_mod.css`: the additions Grammar 10 uses on top of the kit: the tap item for describing phrases and lists (the tap-to-lift item's markup and saved state with its own painting, like the tap items of Grammar 8 and 9; a gold opening phrase or a plain lead-in is fixed text, and the other pieces are buttons), the marks for a describing piece and the noun it describes, the stacked-list figure, and answer choices printed one per line. The helpers that write them (`M`, `D`, `opts`, `stack`, `tap`) are in `content_modifiers.py`, which also borrows `chips`, `two`, `small` and `steps3` from `content_verbs.py`.
- `kit_ext.js`: adds lesson questions, Skill Practice, the Exit Ticket and the takeaway to the results kit (autosave and report). See "What a sheet saves".
- `page_save.js`, `apply_page_save.py`: the same saving for the two hand-built sheets, SAT Grammar 1 and 2. `test_save_all.py`: the browser test of everything a sheet saves, for all 18 tagged verbal sheets.
- `build_sheet.py`: assembles a sheet on the Grammar 2 shell and applies the results kit. `build_commas1.py` is the original Commas 1 builder; it produces the same file as `build_sheet.py content_commas1`.
- `test_any.py`: browser checks for any sheet built with the kit that has nine or more tabs (counts are read from the page and the items file), including My Answers at phone widths once the practice section is scored. `test_sheet.py` is the original, longer Commas 1 test; it still expects the first version's counts (ten place-the-commas items, 24 skill items), so six of its checks fail on the current Grammar 3, which has twelve and 26. Run `test_any.py` for Grammar 3. Both need Python Playwright and Chrome; the Chrome path is set near the top of `main`.
- `test_phone.py`: phone-width check for any sheet on the shell (`test_any.py` and `test_review.py` measure only My Answers at phone widths, so run this one too), and the browser check for SAT Grammar 2 and ACT Grammar 2: every tab at 480, 390, 360 and 320px, before and after the practice section is scored, plus the My Answers rows. `--planted` undoes each of Grammar 2's three phone fixes in a copy of the page (in a temporary folder outside the library) and confirms that the check fails.
- `wording_check.py`: the wording check from the LCC style guide.
- Grammar 8 checks: `verify_verbs.py` (answer check: its own statement of what each blank needs, namely the kind of form, the number of the subject and the time, and its own verb tagger; an item passes only when exactly one choice fits and it is the keyed one; `--planted` plants errors in the items, the tap-the-subject keys and the built page and confirms each is reported), `test_verbs.py` (browser checks for the tap-the-subject item, the timeline, phone widths 390, 360 and 320, and links).
- Grammar 9 checks: `verify_pronouns.py` (answer check: its own statement of what each blank stands for, typed apart from the content, and its own tagger for the choices; an item passes only when exactly one choice fits and it is the keyed one; the Clear or Not clear items are worked out from a word list with no statement at all; `--planted` plants errors in the items, the tap-the-noun keys and the built page and confirms each is reported), `test_pronouns.py` (browser checks for the tap-the-noun item, the put-the-noun-back demos, phone widths 390, 360 and 320, and the links).
- Grammar 10 checks: `verify_modifiers.py` (answer check: its own statement for each item, typed apart from the content, of the noun a describing piece has to touch, the partners a list or pair item has to match, or the two sides of a comparison, with its own taggers for the choices; an item passes only when exactly one choice fits and it is the keyed one; `--planted` plants errors in the items, the tap keys and the built page and confirms each is reported), `test_modifiers.py` (browser checks for the tap item, the marks and stacked lists, phone widths 390, 360 and 320 with the practice section scored, and the links; `--planted` changes the page ten ways and confirms that each change fails).
- Grammar 11 files: `content_review2.py` (borrows `steps3` and `table` from `content_review1.py`; its `qtype` helper prints four answer choices, and for two items the words before the blank, and asks for the question type). It uses only the quick-choice item (`engine_choose.js`).
- Grammar 11 checks: `verify_review2.py` (answer check in three layers, each typed apart from the content: its own answer to every item; its own statement of what each blank needs, with a tagger for the choices, so an item passes only when exactly one choice fits and it is the keyed one; and the keys the built page uses for scoring; `--planted` plants errors in the items and the page and confirms each is reported), `test_review2.py` (`test_review.py` set for 5 exit questions, with phone widths 390, 360 and 320 measured after the practice section is scored, and an exact list of the links to other sheets; `--planted` changes the page eleven ways and confirms that each change fails).
- Grammar 6 checks: `verify_apostrophes.py` (answer-key check: a second analysis of every item, typed separately from the content file, plus checks that the built page carries the same keys), `apostrophes_reviewed_words.txt` (every word with an apostrophe on the page, read one by one; the checker fails on a word that is not listed), `planted_apostrophes.py` (plants errors in the items, the page and the sources and confirms the checker reports each one), `test_apostrophes.py` (browser checks for the tree, the two new item types, and phone widths 390, 360 and 320).

## Rebuild
From this folder, one sheet at a time:

    python3 build_sheet.py content_commas2 ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat

Swap in `content_commas1`, `content_commas3` or `content_apostrophes` for the other sheets. Each build rewrites that sheet in `test-prep/sat/` and writes `commasN_items.json` (or `apostrophes_items.json`) beside the builder: every multiple-choice item with its key, for the answer-key check (git ignores it).

Then test it:

    python3 test_any.py ../../test-prep/sat/SAT-Grammar-4-Commas-2-Essential-or-Extra.html commas2_items.json
    python3 test_phone.py ../../test-prep/sat/SAT-Grammar-4-Commas-2-Essential-or-Extra.html

For Grammar 6, run its own checks as well:

    python3 verify_apostrophes.py apostrophes_items.json ../../test-prep/sat/SAT-Grammar-6-Apostrophes.html
    python3 planted_apostrophes.py apostrophes_items.json ../../test-prep/sat/SAT-Grammar-6-Apostrophes.html
    python3 planted_apostrophes.py --sources ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py
    python3 test_any.py ../../test-prep/sat/SAT-Grammar-6-Apostrophes.html apostrophes_items.json
    python3 test_apostrophes.py ../../test-prep/sat/SAT-Grammar-6-Apostrophes.html apostrophes_items.json

For Grammar 7 (the mixed review of Grammar 1 to 6), build with `content_review1`, then run its two checks:

    python3 verify_review1.py ../../test-prep/sat/SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html review1_items.json
    python3 test_review.py ../../test-prep/sat/SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html review1_items.json

For Grammar 8, build with `content_verbs`, then run:

    python3 verify_verbs.py ../../test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html --planted
    python3 test_any.py ../../test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html verbs_items.json
    python3 test_verbs.py ../../test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html ../..

For Grammar 9, build with `content_pronouns`, then run:

    python3 verify_pronouns.py ../../test-prep/sat/SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html --planted
    python3 test_any.py ../../test-prep/sat/SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html pronouns_items.json
    python3 test_pronouns.py ../../test-prep/sat/SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html ../..

For Grammar 10, build with `content_modifiers`, then run:

    python3 verify_modifiers.py ../../test-prep/sat/SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html --planted
    python3 test_any.py ../../test-prep/sat/SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html modifiers_items.json
    python3 test_modifiers.py ../../test-prep/sat/SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html ../.. --planted

For Grammar 11 (the mixed review of Grammar 8 to 10), build with `content_review2`, then run:

    python3 verify_review2.py ../../test-prep/sat/SAT-Grammar-11-Verbs-Pronouns-and-Modifiers-Mixed-Review.html review2_items.json --planted
    python3 test_review2.py ../../test-prep/sat/SAT-Grammar-11-Verbs-Pronouns-and-Modifiers-Mixed-Review.html review2_items.json ../.. --planted

For SAT Grammar 2 and ACT Grammar 2 (hand-edited, no builder), after any change to either file:

    python3 test_phone.py ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../test-prep/act/ACT-Grammar-2-Sentence-Boundaries.html --planted

Then rebuild every sheet on the shell (Grammar 3 to 11 here, and the sheets in `_build/words-in-context/` and `_build/act-reading/`) and run their checks.

`verify_review2.py` needs no browser and writes no files. A new or changed item needs its answer in `OWN` and a line in `SPEC`: the check fails on anything it has no statement for. `test_review2.py` writes its changed copies of the page to a temporary folder outside the library.

`verify_modifiers.py` reads the content file directly and needs no browser. A new item needs a line in `SPEC` (or `TAP_SPEC`): the check fails on anything it has no statement for. Both Grammar 10 checks write their changed copies of the page to a temporary folder outside the library.

`verify_pronouns.py` reads the content file directly and needs no browser. A new item needs a line in `SPEC` (or `NOUN_SPEC`), a new noun among the choices goes in `NOUNS`, and a new word in a Clear or Not clear sentence goes in `CLEAR_NOUNS` or `CLEAR_OTHER`: the check fails on anything it has no statement for.

`verify_verbs.py` reads the content file directly (no items file needed) and needs no browser. A new verb in a question has to be added to its `VERBS` table, and a new item needs a line in `SPEC` (or `SUBJ_SPEC`): the check fails on anything it has no statement for.

`verify_review1.py` holds an answer key typed separately from the content file and compares it with the items file and with the built page. `test_review.py` is `test_any.py` set for this sheet's 8 tabs and 4 exit questions. Grammar 7 uses only the quick-choice item (`engine_choose.js`).

The page checks in `verify_apostrophes.py` need `beautifulsoup4`. After a wording change that adds a word with an apostrophe, read the word and add it to `apostrophes_reviewed_words.txt`.

## What a sheet saves

Every tagged SAT verbal sheet (SAT Grammar 1 to 11 and SAT Reading 3 to 9) saves every answer a student gives, in the browser, under one entry per sheet. The Skill Tree page and the Study Hub read this entry, so its key and its shape are a promise: add to it, never rename or reshape what is there.

```
localStorage['lcc-rk:<file name in lower case, without .html>:progress'] =
  { v: 1, t: <time saved>, name: <student's name, if typed>, s: {
      ans: { "3": 1, ... },            Practice Section: question number to the choice picked (0 is A)
      flags, struck, submitted, elapsed, started,
      sv: 2,                           this entry was written by a sheet that saves every answer
      rule: "...",                     the takeaway typed on the Exit Ticket
      sk: { "<id>": { d, f, t, p, sh, c, fp, w, own, on } } } }
```

`v` stays 1: the results kit ignores an entry with any other value. One `sk` record per question outside the Practice Section:

| Field | Meaning |
|---|---|
| `d` | `'1'` once the question is finished (answered, or the answer was shown) |
| `f` | `'1'` when the first try was right, `'0'` when it was not. A lesson question or an Exit Ticket question has it from the first pick. A quick item that allows more tries has `''` until it is finished |
| `t` | number of tries |
| `p` | the last pick: the number of the choice, counted from 0 in page order |
| `fp` | the first pick, counted the same way. Saved since `sv` 2. Left out when it is not known, and on a place-the-commas item, which has marks and no pick (`f` and `t` say how its first check went) |
| `w` | reading lesson questions only: the numbers of the choices that missed, as digits (`'02'`) |
| `own` | the sentence or word typed before the choices were shown (`''` when none was typed) |
| `sh`, `c`, `on` | the answer was shown, the item was checked, and the marks of a tap or place item |

| Id | Question | Tag file id |
|---|---|---|
| `lq7` | the 7th lesson question on the page, counted in page order | `lesson-07` |
| `tiG1`, `skA1` ... | a quick item, under the id it has on the page | the same id |
| `exit2` | the 2nd Exit Ticket question | `exit-02` |
| `lqp2`, `lqf2` | SAT Grammar 1: the 2nd predict-first question and its first step (Same, So or Switch) | none |
| `tw3` | SAT Grammar 1 and 2: the 3rd twins drill (no pick is kept) | none |
| `sp5`, `spb5` | SAT Grammar 2: the 5th sentence of the sentence-or-fragment sprint (pick 0 is Sentence, 1 is Fragment) and the 5th item of the marks sprint | `drill-05`, none |

How to read a record: a question was answered when `d` is `'1'` or `t` is above 0; the first try was right when `f` is `'1'`; the first pick is `fp`. An entry saved before `sv` 2 has no lesson questions, and its Exit Ticket records have an empty `f`: there the first try was right when `p` equals the answer. In such an entry the first pick is known only when the item had one try so far, takes one pick only, or was right the first time (`fp` is `p`). A sheet opened with such an entry fills those in and leaves the rest as it was; an item that had been tried more than once never gets a first pick, because the one that was first is not known.

A missing record does not prove a question was never answered. A browser that still holds a copy of a sheet from before `sv` 2 saves the entry again without the lesson questions and first picks, so a reader that keeps its own copy of the answers (the Study Hub does) should keep a lesson record it has when a later entry lacks it.

A record the sheet cannot read (a pick that is not one of the choices, a value of the wrong kind) is left out when the sheet opens, and the records after it still come back.

Words a student types (the takeaway, the sentence in the own-words box, the word typed before a predict-first question) are text, never markup. On the page they are escaped. In the results for a tutor, the sentence and the word are escaped and put in a `mathjax_ignore` span, because that report prints an explanation as markup and reads dollar signs as math. On a pair item, pick 1 is "A pair" and 0 is "Not a pair"; on the apostrophe tree, the pick is the path, 0 to 3.

Lesson-question ids are given when the page loads (`lqIds` in `engine.js`), not written into the page, so the Nth lesson question is always `lq<N>`. Adding a lesson question in the middle of a sheet moves the ids after it, just as it moves the tag file's `lesson-NN`: on the sheet, a student's saved picks for the later lesson questions then show on the question before or after, so add a lesson question at the end of a sheet's lesson questions where the teaching allows it, and say so when one is added in the middle. The Study Hub keys a saved answer by the question's words, so a moved question drops its old answer there.

The results for a tutor (`rkgData().sections`, and the data kept in the downloaded report) list the lesson questions as one more section, after the sections that were there before: Skill Practice, Practice section, Exit Ticket, then Lesson questions. On SAT Grammar 1 and 2 the Practice section stays first, followed by Lesson questions, Twins drills and the two sprints. A lesson question's row shows the choice picked first. Anything that reads the sections by position still finds the old ones where they were; read a section by its `key` (`skill`, `practice`, `exit`, `lesson`, `twins`, `sprint`, `sprintb`) all the same.

SAT Grammar 1 and 2 have no builder. `page_save.js` is the script that makes them save their lesson questions, twins drills and sprints, and `apply_page_save.py PAGE...` puts it into the page as its last script (`--check` says whether a page holds the current copy, `--strip` takes it out). After a change to `page_save.js`, run `apply_page_save.py` on both pages. The page's first `<script>` stays where it is, so the sheets built on the Grammar 2 shell do not change.

`test_save_all.py ../../test-prep/sat` drives every tagged verbal sheet in Chrome: it answers lesson questions, quick items, the Exit Ticket, the practice and the sprints, checks what is saved, closes and opens the sheet, checks the results for a tutor, and opens the sheet with an entry in the older form. With `--old FOLDER` (the same sheets from before a change) it also checks that nothing a student sees changed and that entries move both ways between the two versions. `--planted` breaks the saving code in a copy, one way at a time, and checks that the test notices. Run it after any change to `engine.js`, `kit_ext.js`, `page_save.js`, the reading kit's `engine_read.js` or `kit_ext_read.js`, or the results kit.

## Notes
- The shell is read from the live Grammar 2 file each time, so a change to Grammar 2's stylesheet, header or footer carries into the next build.
- Grammar 6 teaches possession with a two-question tree: one owner or more than one, then whether the owner word ends in s. Three paths add 's; only a plural that ends in s takes the apostrophe alone. In its content file, straight apostrophes are typed and the kit turns them into curly ones.
- Grammar 8 teaches verb questions as three checks (agrees with its subject, matches the time, is a real verb) and describes tense by time clues, with no tense names. Every sentence is original; `verify_verbs.py` keeps a list of the subjects used by the prep-book chapter that was read for coverage and fails if one appears.
- Grammar 9 teaches pronoun questions as three checks (the pronoun matches its noun, it is clear which noun it means, and who, whom or which) with one method: read the choices, find the noun and count it, then match and put the noun back. It has four exit questions; `test_any.py` reads the number of exit questions from the items file. Every sentence is original; `verify_pronouns.py` keeps a list of the subjects used by the prep-book chapter that was read for coverage and fails if one appears.
- Grammar 10 covers three topics in one sheet, one teaching tab each: describing phrases (an opening phrase describes the noun right after the comma; a describing piece sits next to its noun), parallel structure (items in a list or a pair take the same form) and comparisons (compare like with like; that of and those of). The practice section is 9 modifier questions, 7 on parallel structure and 4 on comparisons. The sheet prints no claim about how often each topic is tested. Every sentence is original; `verify_modifiers.py` keeps a list of the subjects used by the prep-book chapters that were read for coverage and fails if one appears.
- Grammar 11 is the mixed review of Grammar 8 to 10, built like Grammar 7: read the choices, name the question type (verb, pronoun, modifier, parallel structure or comparison), and use that sheet's check. Each question tests one skill. It has 22 practice questions (4 verb agreement, 4 verb time and form, 5 pronouns and nouns, 4 modifiers, 3 parallel structure, 2 comparisons), 26 quick items and 5 exit questions. Every sentence is original; a prep book's second cumulative review was read for coverage only, and `verify_review2.py` keeps a list of its subjects and fails if one appears. Its subjects were also chosen to differ from those in Grammar 7 to 10. Grammar 10's exit card links forward to it.
- On a phone, the By skill and By pattern rows of My Answers need a phone rule: the shell gives the row label 220px, which runs 29px past a 320px screen once the practice section is scored. The rule sits in SAT Grammar 2's own stylesheet, right after the 220px line, so every sheet built on the shell carries one copy of it: Grammar 3 to 11 from this kit, and the sheets built by `_build/words-in-context/` and `_build/act-reading/`. Keep it to one copy. The planted tests take out the first copy only, so a second copy in `extra.css` or in a sheet's own styles would hide a missing rule (`extra.css`, `extra_mod.css` and `extra_review2.css` each held a copy for a while; all three were removed). `test_any.py` and `test_review.py` measure My Answers at 390, 360 and 320px after scoring.
- SAT Grammar 2 and ACT Grammar 2 are edited by hand and have no builder. ACT Grammar 2 holds its own copy of the stylesheet, so a change to Grammar 2's styles is made in both files. Three phone fixes live there: the My Answers rule above, a rule that stacks the four fences on Game Plan below 600px (side by side they ran up to 200px off a phone), and the `g3` class on the three FANBOYS boxes, which stacks them like the sheet's other three-column boxes (an inline three-column style had kept them side by side, 29px off a 320px screen). `test_phone.py` checks all three. After a change to either file, run it on both and rebuild every sheet on the shell.
- In the Exit Ticket's takeaway line, keep the no-wrap span around the last two words of the shape sentence only (`I ___."`), as Grammar 5 and 8 to 10 do. Around the whole sentence, Grammar 5's ran 24px past a 320px screen. The kit curls a pair of straight quotation marks only when no tag sits between them, so with the span inside the sentence, type `&ldquo;` and `&rdquo;` (Grammar 5 does; Grammar 8 to 10 still print straight marks there).
- Em dashes appear only in test material (example sentences and answer choices that teach or test the dash). In content they are written as `{--}`.
- Storage keys follow the file name, for example `lcc-rk:sat-grammar-4-commas-2-essential-or-extra:progress`.
- The sheets link to each other by their published addresses (the exit cards and the Game Plan), so a renamed file needs those links updated in the content files.
