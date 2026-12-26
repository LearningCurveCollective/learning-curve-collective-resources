# Algebra Foundations: the shared builder

This folder builds every sheet of the Algebra Foundations series (21 sheets, procedure first). Sheet 5,
Multi-Step Equations, is the pilot and is the only sheet built so far. The plan for the series is the Claude
doc "Algebra Foundations: series plan"; this file says how the builder is laid out and how to start the next sheet.

## What is here

| Path | What it is |
|---|---|
| `series.py` | The 21 titles, their units, file names, and which sheets are in the library. A sheet that names another sheet reads the title here and links to it only when `built` is True. |
| `build.py` | Turns a sheet's `content.py` into one self-contained page in `out/`. Also writes `out/sheet-NN-data.json`. |
| `verify.py` | The checker (see "The checks"). |
| `shell/base.css` | The look, shared by every sheet. |
| `shell/core.js` | Exact fractions, the reader for typed answers, answer matching. |
| `shell/linear.js` | The model for linear equations: reads a problem written as text, solves it one move per line, and works out the answer each named mistake produces. |
| `shell/linear_gen.js` | The problem makers for More Practice, Try a similar one and new Exit Tickets (53 patterns). |
| `shell/engine.js` | The page engine: chains, blanks, practice cards, Find the Mistake, Exit Ticket, Results, printing. |
| `sheet-05/content.py` | Everything Sheet 5 says and asks, and the tag table. |
| `sheet-05/scale.js` | Sheet 5's See It figure: the balance scale, worked by button or by dragging (see "A See It figure a student can drag"). |
| `sheet-05/reviewed_text.txt` | The page's text as it was last read in full. `verify.py --pin` rewrites it. |
| `tools/` | `dump.js` (what the model says about every problem, for the checker), `smoke.js`, `draft_sets.js` (drafts practice sets from the makers), `show.js` (prints a problem's chain with every place a blank can sit, for writing Quick Checks). |
| `tests/` | `t_sheet.py` (browser test), `plant.py` (planted errors), `wording_check.py`, `browser.py`. Kept in the project files, not in the library. |
| `filing/file_sheet.py` | The catalog step for filing a sheet in the library. |

## Commands

```
python3 build.py sheet-05                     # build out/Algebra-Foundations-5-Multi-Step-Equations.html
python3 verify.py sheet-05                    # the checker; add --pin after reading changed text
python3 tests/wording_check.py out/Algebra-Foundations-5-Multi-Step-Equations.html
python3 tests/t_sheet.py sheet-05             # browser test, six widths (about 4 minutes)
python3 tests/plant.py sheet-05 --jobs 3      # planted errors; resumable
```

The checker needs Python 3 with sympy, and Node (set `AF_NODE` if `node` is not on the path). The browser
test needs Chrome, Python playwright and a local copy of MathJax 3 (`npm install mathjax@3`, then set
`AF_MATHJAX` to its `es5` folder and `AF_CHROME` to the Chrome binary).

## The template every sheet follows

Start (Why It Matters with a three-question check of earlier skills; See It), Learn (one tab per skill:
the steps, a worked chain, common mistakes and what to check, two faded examples, a Quick Check of eight
questions), Practice in this order (Skill Practice: 25 numbered problems per skill and 25 mixed, plus More
Practice; Find the Mistake: 5; Word Problems (Optional): two stories per skill tab), Check (Exit Ticket: 10
problems, 9 out of 10 points to the next sheet; Results for Your Tutor; Printable Worksheet). Answers are saved
in the browser. Each tab has its own link (`#s2`, `#practice-s3`, `#word`).

Torin's review of the pilot (2026-12-25) set three of these: eight questions in each Quick Check (it was
three), the optional Word Problems tab as the last tab of Practice ("optional, since that is less
procedural"), and a See It figure a student can work by hand where that is practical. `verify.py` holds the
sheet to the first two: a Quick Check that is not eight questions long, or a sheet with `WORD` that does not
have two stories per skill tab, fails.

### Quick Check

Eight problems per skill tab, easy to hard, each a chain with blanks. Run `node tools/show.js '<problem>'` to
see the chain with its step numbers and every place a blank can sit, then list the blanks as
`(step, side, term)`; step 0 is the first move. Put a blank on a value the move produces, not on one copied
from the line above. In a tab about the special cases, end each list with `'concl'`.

### Word Problems (Optional)

`WORD = {'mode': 'sol' or 'one', 'items': [...]}` in `content.py`; leave `WORD` out and the sheet has no such
tab. Each item has `skill`, `src` (the equation the story leads to, with the story's own letter), `label` (the
quantity asked for, shown beside the answer box, such as "Number of visits"), `story`, `let` ("Let $n$ be
..."), `setup` (how the story becomes the equation), `answer` (the answer in the story's words, solution
first) and `also` (the other numbers the closing sentence may name, written as arithmetic the checker works
out). Numbers written as words are declared in `words` (`{'one third': 3}`). Money is written as "dollars", so
that a dollar sign is always a math mark.

A card shows the story and an answer box, never the equation. After a miss, or on Show steps, it gives the
letter, the setup line, the full chain, the closing sentence and a button to the skill's Learn tab. A wrong
answer that matches a named mistake of the equation gets that mistake's pointer; any other wrong answer gets
"Check that your equation matches the story." Each story is saved and tagged like any other question
(`word-N`), has its own row in Results for Your Tutor, and prints at full width with room to work; the key
gives the equation and the answer.

The checker ties each story to its equation: every number in the story is a number of the equation and the
other way round, no digit sits outside math marks, the story ends with a question, the letter in `let` is the
equation's, each formula in the setup line is a piece of the printed equation, the closing sentence names the
solution first, and every other number in it is a story number or an `also` value. In mode `'sol'` one story
must have no solution and one must be true for every number.

## A See It figure a student can drag

Sheet 5's scale is the pattern. A button does a whole step (one bag from each pan). A drag changes one pan
only: the scale tips, the equals sign becomes "not equal", and from there the only moves that go on are the
same change on the other pan (the pans balance again and the step is written under the scale) or Undo, which
putting the thing back also does. Dragging a thing straight across tips the scale too, which is the "move it
to the other side" slip made visible. So every balanced line still comes from doing the same thing to both
sides, and nothing can be dragged once the equation is solved.

In the code: the model has `drop(state, item, from, to)` beside `apply(state, act)`, both pure, so `dump.js`
walks drags as well as buttons and `verify.py` checks every line they produce. The drawing marks each pan
(`data-pan`), each thing (`data-item`) and a transparent grab area over each pan and each spare (`.af-grab`,
`touch-action: none`). `mount` uses pointer events with pointer capture, draws the held thing as `.af-ghost`
(1.5 times as large and 30 px above a fingertip on a touch screen), marks the pan under it (`data-over`) and
stops the page from scrolling while a thing is held. The browser test drags with the mouse at the wide
widths and with a finger (Chrome's touch events) at 480 px and below.

## Tags

Every question carries a skill tag, and every wrong answer the page can recognize carries a mistake tag.
All of a sheet's tags are in one table at the top of its `content.py` (`SKILLS` and `MISTAKES`). Skill ids
come from the skills map and mistake ids from the shared mistake list (project files,
`diagnostic-platform/skill-map.json` and `mistakes.json`; the tagging guide is linked in that folder's
`tags/README.md`). A mistake id is `type.name`, or a type alone when no named mistake fits. Sheet 5's first
ids were renamed to the list's ids on 2026-12-25. To change an id, change it in the table and rebuild. Typed answers are
tagged by working out, for each problem, the answer each mistake would produce; a wrong answer that matches
none is recorded as `unclassified`. Results for Your Tutor shows the skill tags and counts repeated mistakes.

## The checks

1. `verify.py` reads each problem the way a student sees it and solves it with exact fractions, and again
   with sympy for the problems printed on the sheet. It reads every line of every chain and confirms the line
   is what its label says. A second model, written in Python from the definition of each mistake, works out
   every tagged wrong answer and every blank, and the two must agree. It runs each problem maker 2,000 times,
   checks every formula in the lesson text against the claim listed for it in `content.py` (`FORMULAS`,
   `IDENTITIES`), ties each word problem to its equation, walks the See It figure by button and by drag,
   checks the counts and the tags, and compares every piece of text with `reviewed_text.txt`.
2. `tests/wording_check.py` is the LCC style guide's watch list. Read each flag.
3. `tests/t_sheet.py` types answers the way a student would, right and wrong, in Chrome at 1200, 768, 480,
   390, 360 and 320 px, and compares whole sentences. It also checks that nothing runs off the screen or out
   of its card.
4. `tests/plant.py` makes 178 wrong changes, one at a time (a sign in the solver, a label, a mistake's
   definition, how a typed answer is read, a problem maker, a number in the lesson, the scale and its drags, a
   word problem's story, setup line or closing sentence, the engine, the styles, the builder), and confirms
   the checks notice each one.

Results for Sheet 5 as first filed (2026-12-25, 3:36 PM Pacific): the checker passed (173 printed problems, 71
blanks, 163 questions tagged); the browser test passed 5,245 checks; all 117 planted errors were caught. The
first planted run missed 10. Those led to the table of typed answers in `verify.py`, the sentence beside each
entry of `IDENTITIES`, the whole-sentence check of the scale's messages, the check that an element marked
hidden does not show, and the test that opens the page on a practice-set link.

Results after Torin's review (2026-12-25, evening; Quick Checks of eight, Word Problems, dragging): the checker
passes (201 printed problems, 147 blanks, 2,120 fresh problems in full and 106,000 more by answer, 60 typed
readings and 56 matches, 191 questions tagged, 8 word problems tied to their equations, 56 drags walked on the
scale); the wording check has 10 lines to reread, each kept on purpose, and no em dash; the browser test
passes 8,249 checks at six widths, with finger drags at 480 px and below; all 178 planted errors are caught
(101 by the checker, 76 by the browser test, 1 by the build). The first run of the 60 new plants missed 5.
Those led to: the rule that a drag changes only the pans it names, by one of the thing dragged; a walk that
fills a pan until the next bag is turned away, with a check that nothing hangs over the end of a tray; the
rule that the name beside a word problem's answer box is the quantity its "Let" line names; and the rule that
a closing sentence says "no ..." for a story no number fits and "every ..." or "all ..." for one every
number fits.

Lessons for the next sheet:
- In the browser test, wait on `!!(window.AFE && ...)`. A wait expression that evaluates to a function is called
  by Playwright, and `MathJax.typesetPromise` then typesets the whole page behind the page's back.
- The text comparison has to keep every string of the page's data and every string in its scripts. A filter
  that keeps only strings with a formula or only long strings drops the feedback lines and the mistake names.
- At 320 px the number badge floats, and chains and results tables get a smaller font and a scroll net
  (`base.css`, the rules for 400 px and 340 px). Test at 320 px, not only at 360 px.
- A claim made in prose across two formulas ("$-3(x - 2)$ is $-3x + 6$") is not an equation, so list it in
  `IDENTITIES` with its words.
- A maker's raw output goes through `accept`, so a planted error in a maker has to get past that filter to count.
- A figure a student can drag needs a walk that reaches its limits: a full pan, a second change on the pan that
  already changed, a drop beside the scale. A flow that runs only "if the pan happens to be full" never ran.
- A planted error has to be a mistake. Widening the tray and its capacity together changed nothing a student
  would see, so the plant was replaced by two that are mistakes (a pan that takes more than fits; bags drawn
  further apart than the tray allows).
- Under a finger the held thing has to ride above the fingertip (30 px here), or the finger hides it.

## Starting Sheet N

1. Copy `sheet-05/` to `sheet-NN/`. Rewrite `content.py`: the tag table first, then Start, Learn (eight
   Quick Check questions per tab), the practice sets, Find the Mistake, the word problems (two per skill tab),
   the Exit Ticket, and the `FORMULAS` and `IDENTITIES` the lesson text uses.
2. If the sheet's problems are not linear equations, add a model beside `linear.js` with the same functions
   (`make`, `stem`, `solve`, `mistakes`, `grade`, `blank`, `gradeBlank`, `shape`, `answerTex`) and a file of
   makers, name them in `SHEET['kinds']`, and give `verify.py` a second model for the new mistakes.
3. Write the sheet's See It figure as a model with pure functions (so `dump.js` can walk it) and a `mount`.
   Where the idea can be done by hand, let the student drag it (see "A See It figure a student can drag").
4. Build, run the four checks, read the page and the transcript (`t_sheet.py --transcript`), then `--pin`.
5. In `series.py`, set the sheet's `built` flag. Rebuild the earlier sheets that name it, so their notes
   and Exit Ticket cards link to it.

## Filing a sheet in the library

The page goes to `algebra-foundations/`. This folder, without `out/` and `tests/`, goes to
`_build/algebra-foundations/`. The tests stay with the full copy of the builder in the project files
(`algebra-foundations/builder/`), because they need Chrome and a local MathJax.

The catalog gets one record per sheet under the subject `algebra-foundations` (tile letters `AlgF`, in front
of Algebra, with the six units as its steps; a step shows on the site once it holds a sheet).

```
python3 -B filing/file_sheet.py sheet-05 <library>/catalog.js /tmp/catalog.new.js
```

adds the subject, if it is missing, and the sheet's record at the end, and stops if the catalog is not in the
state it expects. Read the catalog again right before, compare the two files, then copy the new one over.
After that, in the library: `_build/build_pages.py`, `_build/build_search_index.py`, `_build/check_catalog.py`
and `_build/add_library_links.py --check` (the page already carries its library links). To check a filed
sheet, copy this folder to a scratch place, run `build.py` and `verify.py` there, and compare the page it
builds with the filed one, byte for byte.

The subject's blurb ends with "Sheets are added as they are finished." Take that sentence out of `series.py`
and the catalog when Sheet 21 is filed.
