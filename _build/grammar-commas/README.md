# Comma series build kit (SAT Grammar 3 to 5)

Builds the SAT comma sheets in `test-prep/sat/`.

| Sheet | Content file | Output |
|---|---|---|
| SAT Grammar 3: Commas 1, Extra Information | `content_commas1.py` | `SAT-Grammar-3-Commas-1-Extra-Information.html` |
| SAT Grammar 4: Commas 2, Essential or Extra? | `content_commas2.py` | `SAT-Grammar-4-Commas-2-Essential-or-Extra.html` |
| SAT Grammar 5: Commas 3, Every Comma Needs a Job | `content_commas3.py` | `SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html` |

## Files
- `content_commas1.py`, `content_commas2.py`, `content_commas3.py`: all copy, examples and questions for each sheet. Source of truth. Fix content here and rebuild; do not hand-edit the generated HTML.
- `lib.py`: helpers shared by the three sheets (question blocks and the Skill Practice items: tap to lift, place the commas, pair or not a pair, jump the gap, quick choice, find the extra comma).
- `engine.js`: the script every sheet gets (timer, practice scoring, tools, the Commas 1 interactions, Next/Back navigation).
- `extra.css`: styles added on top of the Grammar 2 stylesheet.
- `engine_choose.js`, `extra_choose.css`: the quick-choice item used by Commas 2 and 3. `engine_spot.js`, `extra_spot.css`: the find-the-extra-comma item used by Commas 3. A content file lists the ones it needs in `EXTRA_JS` and `EXTRA_CSS`, so the Commas 1 build is unaffected by them.
- `kit_ext.js`: adds Skill Practice, the Exit Ticket and the takeaway to the results kit (autosave and report).
- `build_sheet.py`: assembles a sheet on the Grammar 2 shell and applies the results kit. `build_commas1.py` is the original Commas 1 builder; it produces the same file as `build_sheet.py content_commas1`.
- `test_any.py`: browser checks for any of the three sheets (counts are read from the page and the items file). `test_sheet.py` is the original, longer Commas 1 test. Both need Python Playwright and Chrome; the Chrome path is set near the top of `main`.
- `wording_check.py`: the wording check from the LCC style guide.

## Rebuild
From this folder, one sheet at a time:

    python3 build_sheet.py content_commas2 ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat

Swap in `content_commas1` or `content_commas3` for the other sheets. Each build rewrites that sheet in `test-prep/sat/` and writes `commasN_items.json` beside the builder: every multiple-choice item with its key, for the answer-key check (git ignores it).

Then test it:

    python3 test_any.py ../../test-prep/sat/SAT-Grammar-4-Commas-2-Essential-or-Extra.html commas2_items.json

## Notes
- The shell is read from the live Grammar 2 file each time, so a change to Grammar 2's stylesheet, header or footer carries into the next build.
- Em dashes appear only in test material (example sentences and answer choices that teach or test the dash). In content they are written as `{--}`.
- Storage keys follow the file name, for example `lcc-rk:sat-grammar-4-commas-2-essential-or-extra:progress`.
- The sheets link to each other by their published addresses (the exit cards and the Game Plan), so a renamed file needs those links updated in the content files.
