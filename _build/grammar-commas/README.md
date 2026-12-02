# Comma series build kit (SAT Grammar 3 to 5)

Builds the SAT comma sheets in `test-prep/sat/`. Commas 1 (SAT Grammar 3) was filed on 2026-12-02. Commas 2 and 3 will use the same kit with their own content files.

## Files
- `content_commas1.py`: all copy, examples and questions for Commas 1. Source of truth. Fix content here and rebuild; do not hand-edit the generated HTML.
- `lib.py`: helpers shared by the three sheets (question blocks, the tap-to-lift, place-the-commas, pair and jump items).
- `engine.js`: the sheet's script (timer, practice scoring, tools, the new interactions, Next/Back navigation).
- `extra.css`: styles added on top of the Grammar 2 stylesheet.
- `kit_ext.js`: adds Skill Practice, the Exit Ticket and the takeaway to the results kit (autosave and report).
- `build_commas1.py`: assembles the sheet on the Grammar 2 shell and applies the results kit.
- `test_sheet.py`: browser checks (204). Needs Python Playwright and Chrome; the Chrome path is set near the top of `main`.
- `wording_check.py`: the wording check from the LCC style guide.

## Rebuild
From this folder:

    python3 build_commas1.py ../../test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html ../../.claude/skills/sat-math-topic-sheet/scripts/results_kit_generic.py ../../test-prep/sat

That rewrites `test-prep/sat/SAT-Grammar-3-Commas-1-Extra-Information.html`. It also writes `commas1_items.json` beside the builder: every multiple-choice item with its key, for the answer-key check (git ignores it).

## Notes
- The shell is read from the live Grammar 2 file each time, so a change to Grammar 2's stylesheet, header or footer carries into the next build.
- Em dashes appear only in test material (example sentences and answer choices that teach or test the dash). In content they are written as `{--}`.
- Storage key: `lcc-rk:sat-grammar-3-commas-1-extra-information:progress`.
