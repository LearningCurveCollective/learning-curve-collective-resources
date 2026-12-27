# Algebra Foundations: the shared builder

This folder builds every sheet of the Algebra Foundations series (21 sheets, procedure first). Sheet 5,
Multi-Step Equations, is the pilot. Sheet 1, Signed Numbers and Order of Operations, is the second sheet and
the first on a model of its own. Sheet 2, Fraction Operations, is the third sheet and has the third model. The plan for the series is the Claude doc "Algebra Foundations: series plan";
this file says how the builder is laid out and how to start the next sheet.

## What is here

| Path | What it is |
|---|---|
| `series.py` | The 21 titles, their units, file names, and which sheets are in the library. A sheet that names another sheet reads the title here and links to it only when `built` is True. |
| `build.py` | Turns a sheet's `content.py` into one self-contained page in `out/`. Also writes `out/sheet-NN-data.json`. |
| `verify.py` | The checker (see "The checks"). It checks a sheet of linear equations itself and hands any other sheet to `verify_<model>.py`. |
| `verify_signed.py` | The checker for a sheet on the signed-number model (Sheet 1), with its own second model. |
| `verify_frac.py` | The checker for a sheet on the fraction model (Sheet 2), with its own second model. |
| `verify_expr.py` | The checker for a sheet on the expression model (Sheet 3), with its own readers and second models. |
| `verify_first.py` | The checker for a sheet on the first-equations model (Sheet 4), with its own second model of the undo order. |
| `verify_formula.py` | The checker for a sheet on the formula model (Sheet 6): its own reader of formulas and of typed answers, polynomial fractions with exact arithmetic, and a second model of the undo order with the named mistakes. |
| `shell/base.css` | The look, shared by every sheet. |
| `shell/core.js` | Exact fractions, the reader for typed answers, answer matching. |
| `shell/linear.js` | The model for linear equations: reads a problem written as text, solves it one move per line, and works out the answer each named mistake produces. |
| `shell/linear_gen.js` | The problem makers for More Practice, Try a similar one and new Exit Tickets (53 patterns). |
| `shell/signed.js` | The model for arithmetic with signed numbers: reads an expression written as text, works it out one operation per line, and works out the answer each named mistake produces. |
| `shell/signed_gen.js` | The problem makers for the signed-number model (40 patterns). |
| `shell/frac.js` | The model for arithmetic with fractions: values to work out ('3/8 : 3/4', a colon is a division), a missing number ('2/3 = ?/12'), `gcf(12, 18)`, `lcm(4, 6)` and `rec(3/4)`. One move per line, and the answer each named mistake produces. |
| `shell/frac_gen.js` | The problem makers for the fraction model (38 patterns). |
| `shell/expr.js` | The model for expressions: a value to find ('3x^2 - 2x + 1 ; x = -2'), an expression to simplify ('2(x + 3) - 4(x - 1)'), a part to name ('coef(x, 3x^2 - 5x + 7)'). It works with `signed.js`, which does the arithmetic after a substitution. |
| `shell/expr_gen.js` | The problem makers for the expression model (34 patterns). |
| `shell/first.js` | The model for one- and two-step equations (Sheet 4): an equation to solve, a move to choose ('move: x - 6 = 10'), a move to do ('do: 5k + 10 = 45') and a value to check ('check: 3x - 5 = 13 ; x = 6'). It works with `linear.js`, which solves in the undo order for it. |
| `shell/first_gen.js` | The problem makers for the first-equations model (36 patterns). |
| `shell/formula.js` | The model for formulas (Sheet 6): a formula and the letter to solve it for ('y = mx + b ; x', 'A = (1/2)bh ; h', 'I = V/R ; R'). It takes the operations off the letter one move per line, works out the answer each named mistake gives, and reads a typed answer as a fraction of polynomials, so any equal form is right. |
| `shell/formula_gen.js` | The problem makers for the formula model (24 patterns). Each has a list of real formulas of its shape and a maker of new ones with letters drawn at random. |
| `shell/engine.js` | The page engine: chains, blanks, practice cards, Find the Mistake, Exit Ticket, Results, printing. It works with whichever model the sheet names (see "A sheet on another model"). |
| `sheet-01/content.py`, `numberline.js`, `reviewed_text.txt` | Sheet 1: what it says and asks, its See It figure (a number line with a dot to move by button, tap or drag), and its text as last read. |
| `sheet-02/content.py`, `bars.js`, `reviewed_text.txt` | Sheet 2: what it says and asks, its See It figure (two fraction bars to cut, with shaded pieces to drag from one bar to the other), and its text as last read. |
| `sheet-03/content.py`, `tiles.js`, `reviewed_text.txt` | Sheet 3: what it says and asks, its See It figure (algebra tiles to drag onto two trays, with zero pairs), and its text as last read. |
| `sheet-04/content.py`, `scale.js`, `reviewed_text.txt` | Sheet 4: what it says and asks, its See It figure (Sheet 5's balance scale, opened with one-pan equations), and its text as last read. |
| `sheet-06/content.py`, `peel.js`, `peel.css`, `reviewed_text.txt` | Sheet 6: what it says and asks, its See It figure (layers around a variable, taken off by pressing or dragging an operation onto the formula) with the figure's own styles, and its text as last read. |
| `sheet-05/content.py` | Everything Sheet 5 says and asks, and the tag table. |
| `sheet-05/scale.js` | Sheet 5's See It figure: the balance scale, worked by button or by dragging (see "A See It figure a student can drag"). |
| `sheet-05/reviewed_text.txt` | The page's text as it was last read in full. `verify.py --pin` rewrites it. |
| `tools/` | `dump.js` (what the model says about every problem, for the checker), `smoke.js`, `draft_sets.js` (drafts practice sets from the makers), `show.js` (prints a problem's chain with every place a blank can sit, for writing Quick Checks). `dump_signed.js`, `draft_signed.js` and `show_signed.js` do the same for the signed-number model. `dump_frac.js`, `draft_frac.js` and `show_frac.js` do it for the fraction model. |
| `tests/` | `t_sheet.py`, `t_signed.py`, `t_frac.py`, `t_expr.py`, `t_first.py` and `t_formula.py` (browser tests, one per model), `plant.py`, `plant_signed.py`, `plant_frac.py`, `plant_expr.py`, `plant_first.py` and `plant_formula.py` (planted errors; `plant.py` is also the runner the others use), `wording_check.py`, `browser.py` (the browser set-up and the page-reading helper every test shares). Kept in the project files, not in the library. |
| `filing/file_sheet.py` | The catalog step for filing a sheet in the library. |
| `filing/write_tags_signed.py` | Writes a signed-number sheet's tag file for the diagnostic platform (see "Tags"). |
| `filing/write_tags_frac.py` | The same for a sheet on the fraction model. |
| `filing/write_tags_expr.py` | The same for a sheet on the expression model. |
| `filing/write_tags_first.py` | The same for a sheet on the first-equations model. Questions answered by pressing an answer are written as choice questions. |
| `filing/write_tags_formula.py` | The same for a sheet on the formula model. An answer is written the way a student types it, such as (y - b)/m. |

## Commands

```
python3 build.py sheet-05                     # build out/Algebra-Foundations-5-Multi-Step-Equations.html
python3 verify.py sheet-05                    # the checker; add --pin after reading changed text
python3 tests/wording_check.py out/Algebra-Foundations-5-Multi-Step-Equations.html
python3 tests/t_sheet.py sheet-05             # browser test, six widths (about 4 minutes)
python3 tests/plant.py sheet-05 --jobs 3      # planted errors; resumable
```

Sheet 1 uses the same `build.py`, `verify.py` and `wording_check.py`, then `python3 tests/t_signed.py sheet-01`
(about 5 minutes), `python3 tests/plant_signed.py sheet-01 --jobs 3` (about 9 minutes) and
`python3 filing/write_tags_signed.py sheet-01` (the tag file, written to `out/`).

Sheet 2: `python3 tests/t_frac.py sheet-02` (about 5 minutes), `python3 tests/plant_frac.py sheet-02 --jobs 3`
(about 12 minutes) and `python3 filing/write_tags_frac.py sheet-02`. Each list of planted errors takes `--apply`,
which only checks that every plant still finds the text it changes. Run it after a change to a shared file,
before the long run.

Sheet 3: `python3 tests/t_expr.py sheet-03` (about 7 minutes), `python3 tests/plant_expr.py sheet-03 --jobs 3`
(about 75 minutes, 219 plants) and `python3 filing/write_tags_expr.py sheet-03`. Its tools are
`tools/dump_expr.js`, `show_expr.js` and `draft_expr.js`.

Sheet 4: `python3 tests/t_first.py sheet-04` (about 7 minutes), `python3 tests/plant_first.py sheet-04 --jobs 3`
(about 35 minutes, 153 plants) and `python3 filing/write_tags_first.py sheet-04`. Its tools are
`tools/dump_first.js`, `show_first.js` and `draft_first.js`.

Sheet 6: `python3 tests/t_formula.py sheet-06` (about 6 minutes), `python3 tests/plant_formula.py sheet-06 --jobs 3`
(about 40 minutes) and `python3 filing/write_tags_formula.py sheet-06`. Its tools are
`tools/dump_formula.js`, `show_formula.js` (prints a chain and every place a blank can sit) and `draft_formula.js`.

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

Sheet 1's number line is the second pattern: one dot, moved one unit at a time by button, put down by a tap on
a number, or dragged; "Land here" (or letting go) lands the jump, and a wrong landing says whether the way or
the length is off and sends the dot back. Two things it taught:

- A drawing that is redrawn while a thing moves must not be the thing the finger holds. A phone drops a drag
  (`pointercancel`) when the element the touch started on leaves the page. The number line keeps a lasting,
  transparent pad (`.af-grab`) over the drawing and redraws only the picture under it (`.af-figart`).
- The test has to read the drawing itself (the size of the picture, where each number and the dot are drawn),
  not a copy of the figure's own rule for which size to use. It also lets the finger stray up and down during
  a drag and checks that the page stays where it is.

Sheet 2's fraction bars are the third pattern: two bars of the same length, each with its own row of cut
buttons, "Show a common denominator", Add and Start over, and the shaded pieces of the bottom bar can be dragged
onto the top bar. Pieces of different sizes are not added: the figure says which piece is larger. What it added
to the pattern:

- The pad sits over the bottom bar only (the pieces a student picks up), not over the whole drawing, so the
  rest of the figure still scrolls the page under a finger.
- The pieces in the hand stay on the bar: the drag is clamped sideways to the bar's length and upward to the top
  bar. The test drags past each limit (to the left, past the right end, above the top bar) and reads where the
  pieces are drawn. A stray drag that stays inside the limits tests nothing.
- Letting go nearer the top bar than the bottom bar adds the pieces; letting go lower says where to drop them;
  a drag the phone takes back (`pointercancel`) changes nothing; nothing can be picked up after the sum.
- A bar holds 24 pieces at most, so a cut that would make more is turned off, and the test walks to that limit.

The click after a drag. A browser may send a click when a drag ends on the thing that was dragged. Sheet 6's
figure tells that click apart by what came before it, not by a timer: the end of a drag sets a mark, the next
press clears it, and a choice from the keyboard (a click with `detail` 0) is never taken for it. A mark cleared
by `setTimeout(0)` was still set 17 ms later when a key press arrived right after a finger drag, because the
browser ran the key press before the timer, and the choice was dropped.

## A sheet on another model

Sheet 1's problems are expressions to work out, not equations to solve, so it has a model of its own
(`shell/signed.js`, `AF.signed`) and the engine was made to work with either. `SHEET['kinds']` in `content.py`
names the model; `build.py` loads `shell/<kind>.js` and `shell/<kind>_gen.js`, and `verify.py` hands the sheet to
`verify_<kind>.py`. What a model gives the engine:

- `make`, `stem`, `solve`, `grade`, `blank`, `gradeBlank`, `answerTex`, `piecesTex`, as in `linear.js`.
- `readAnswer(text)`: how a typed answer is read. Sheet 1 takes one whole number, so "2 - 5" typed as an answer
  is asked for again, not graded.
- `TXT`: the sheet's own wording of the engine's prompts ("Find the value" where Sheet 5 says "Solve"), and
  `runTex` and `label` for the line under a problem and the name beside its answer box.
- Each step of a chain has `move` (the full sentence), `plain` (the move without its sign rule, which Find the
  Mistake prints, so that the label does not give the wrong line away), `goal` (the short label of a Quick
  Check), `fade` (the label of a faded example when the move names a number a blank stands for) and `work`.
- Each number of a line has `uid` when a move produced it. A blank sits on such a number. Where a later line
  repeats that number, the page shows a dashed box with the student's own entry (an "echo"), never the number.
- A parenthesis that only a negative number needs is marked `soft` and is dropped beside a blank or an echo, so
  that it does not give the sign away. A blank that is the base of a power keeps its parentheses.

Sheet 2's model (`shell/frac.js`, `AF.frac`) added these, and the other two sheets are unchanged by them:

- `prompt(prob)`: a line over a problem that needs one ("Simplify." over a bare fraction).
- `label(prob)`: the name beside the answer box ("? =" for a missing number).
- A line may have `noEq` (no equals sign in front: the lists of factors and multiples) and a right side `R`
  (the first line of '2/3 = ?/12').
- The pieces of a fraction are marked `fr` ('open', 'mid', 'close') with `part` ('n', 'd', 'w') on its numbers.
  A fraction with no blank is typeset as usual. A fraction that holds a blank or an echo is drawn by the engine
  as a top over a bar over a bottom (`.af-fr`), so the blank can sit on either one.
- A soft piece can name the number it belongs to with `own` (the sign in front of a fraction belongs to its
  numerator), and is dropped when that number is a blank.
- An item of a faded example or a Quick Check can set `work` (show the line of arithmetic or not).
- The reader refuses what the sheet does not take, with a sentence that says so: a decimal, a mixed number
  typed as "1 1/2" (which must not be read as 11/2), a fraction over zero.

Sheet 3's model (`shell/expr.js`, `AF.expr`) added these, and the other sheets are unchanged by them:

- `SHEET['uses']`: a model built on another one names the files it needs (`expr.js` works with `signed.js`),
  and `build.py` loads them first.
- `stemHtml(prob)`: a problem that is more than one formula (an expression with the values of its letters
  beside it). The cards, the chains and the printed worksheet all use it.
- `startLabel(prob)`: the label of a chain's first line ("Start with the expression.").
- `readBlank(text, prob)`: how a blank is read. A blank of this sheet can hold a term such as `-6x`, not only
  a number.
- `prompt(prob, q)`: the line over a problem, which may depend on the question (a word problem words its own).
- A blank can sit on a term a move produced or moved, and a later line that repeats the term shows the
  student's own entry, as with numbers.
- An answer that is equal to the right one and still has like terms to combine ("3x + 2x") is graded as not
  finished, with its own mistake tag, so the feedback says to combine.

Sheet 4's model (`shell/first.js`, `AF.first`) wraps `linear.js` and added these; the other sheets are unchanged by them:

- `linear.js` solves in the undo order when a problem is made with `make(src, { undo: true })`: the number that
  is added or subtracted is removed first, then the number that multiplies or divides, one move per line
  (`solveUndo`, `UNDO_KEYS`, `GOAL_UNDO`). A negative side after a multiplier is written in parentheses.
- A problem has one of four forms: an equation to solve (`3x + 5 = 20`), a move to choose (`move: x - 6 = 10`),
  a move to do (`do: 5k + 10 = 45`, the answer is the other side after the move) and a value to check
  (`check: 3x - 5 = 13 ; x = 6`).
- `picks(prob)`: the answers a card or an item offers in place of a box to type in, as `{ ask, first, options }`.
  A card with answers to choose has no box and no Check button; pressing an answer answers the card. On an
  item of a faded example or a Quick Check the answers stand right under the first line when `first` is set
  (a move to choose), and under the last line otherwise (a yes or a no after a check). On the Exit Ticket a
  chosen answer can be taken back by pressing it again.
- `itemPrompt(prob, item)`: the line over an item, when the shared one does not fit.
- `colorTypes`: the kinds of step whose line of arithmetic is in color (this sheet colors a multiplication too).
- `TXT` can reword the printed worksheet's instructions (`L_printOne`, `L_printWord`).
- After an Exit Ticket, two missed skills of one tab give one review button for that tab.
- `verify.py` has the scale check as `check_scale(dump, P, ...)`, which `verify_first.py` also calls, since this
  sheet's See It figure is Sheet 5's scale with one-pan equations.

Sheet 6's model (`shell/formula.js`, `AF.formula`) added these; the other sheets are unchanged by them:

- An answer is a formula, not a number. The model reads a typed answer as a fraction of polynomials and compares
  values, so `(y - b)/m`, `y/m - b/m` and `m = ...` typed in front all count. Its reader takes the signs of a
  phone keyboard (a long minus, a times sign, a division sign, a raised 2), a decimal, `pi`, and a lower-case
  letter for a capital when the formula has only one of the two.
- `readAnswer` can return `{ say, then }`: a note to show in place of a grade, and the reading to grade if the
  same entry is checked again. Sheet 6 uses it for `y - b/m` typed where `(y - b)/m` is the answer: the first
  check explains the parentheses, the second grades the entry as typed. The engine keeps the entry it gave the
  note for on the card (`card.__said`), grades a restored answer as it reads (`readGraded`), and on the Exit
  Ticket shows the note under its own card and counts the problem as open.
- `wide`: the width of an answer box in pixels, for answers that are formulas (170 here).
- `blankInWork`: the blanks of this model are the moves themselves, so a blank sits where its term first
  appears. When an item shows the line of work above a result, the blank is in the line of work of its own
  step and the result repeats the entry. A line further down repeats it too and never takes the blank.
- A blank's copies follow the piece's `uid`. Two pieces may share a `uid` only when they are the same term: the
  checker fails a line where a piece carries the `uid` of a piece with another value (see "Lessons from Sheet 6").
- `TXT.unreadableNum`: the note for an opening question, which asks for a number, when the model's own
  `unreadable` note is about formulas. `TXT.wordOff`: the note for a missed word problem with no named mistake,
  for a sheet whose stories show their formula.
- `SHEET['figure_css']`: a See It figure drawn with boxes brings its own style file, which `build.py` adds to
  the page's styles.
- `freshFrom(q, seen)` in the engine passes over the card's own problem and the problems a set already shows,
  so "Try a similar one", More Practice and a new Exit Ticket do not repeat a problem. This matters for a model
  whose makers draw from short lists of real formulas, and it holds for every sheet.
- The mistake key `notAlone` is graded by rule, not by value: any answer that still holds the variable.

A formula keeps the mark that follows it. A line can break between a typeset formula and a comma or a period,
which leaves the mark alone at the start of the next line. The engine puts each formula and the mark after it
(or the opening parenthesis in front of it) in one `af-nb` span as soon as the formula is typeset (`glue`), and
the browser tests fail on a formula that is followed by a bare mark.

`content.py` can also set `TEXT` (lines of the shared tabs this sheet words its own way), `SHEET['exit_mode']`
(`'one'`: every Exit Ticket answer is a number), `NEW_MISTAKES` and `NEW_MISTAKE_TEXT` (mistake ids the shared
list does not have yet, and how the tag file proposes them), and `SIGN_RULES` (see "The checks").

## Tags

Every question carries a skill tag, and every wrong answer the page can recognize carries a mistake tag.
All of a sheet's tags are in one table at the top of its `content.py` (`SKILLS` and `MISTAKES`). Skill ids
come from the skills map and mistake ids from the shared mistake list (project files,
`diagnostic-platform/skill-map.json` and `mistakes.json`; the tagging guide is linked in that folder's
`tags/README.md`). A mistake id is `type.name`, or a type alone when no named mistake fits. Sheet 5's first
ids were renamed to the list's ids on 2026-12-25. To change an id, change it in the table and rebuild. Typed answers are
tagged by working out, for each problem, the answer each mistake would produce; a wrong answer that matches
none is recorded as `unclassified`. Results for Your Tutor shows the skill tags and counts repeated mistakes.

When a sheet is filed, its tag file goes to the project files, `diagnostic-platform/tags/<source>.json`, where
the source is named for the topic (`algebra-foundations-signed-numbers-and-order-of-operations`).
`filing/write_tags_signed.py` writes Sheet 1's and `filing/write_tags_frac.py` writes Sheet 2's from the built page: one entry per question with its skill, its
answer and each wrong answer the page recognizes with the mistake it names; a faded example or a Quick Check is
one question whose wrong entries name their blank; Find the Mistake carries `shows`. Check the file with
`python3 <project files>/diagnostic-platform/check_tags.py <file>` until it reads "clean". A mistake the shared
list lacks is proposed in the file's `new_mistakes`; never edit `mistakes.json` or `skill-map.json` from here.
A proposal can carry `gap`, the skill the mistake points to. A slip that carries a type only and comes back on
three or more questions is worth a name of its own (the shared checker says so): Sheet 2 proposed one for a
multiple given where a factor is asked for. Sheet 5 has no tag file yet, and the linear model has no writer.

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

For Sheet 1 the same four are `verify.py` (which runs `verify_signed.py`), the wording check, `tests/t_signed.py`
and `tests/plant_signed.py` (121 wrong changes). `verify_signed.py` adds three rules that the next sheets can copy:

- `SIGN_RULES` in `content.py` lists every sentence of the lesson that says how a sign comes out ("When two
  negatives are added, the sum is negative"), with the case it is about and whether it is a rule or a mistake
  the text shows. The checker tries the case on many numbers, compares the result with the sentence's last
  "positive" or "negative", looks for the words in the lesson, and fails on a sentence of this kind that is
  not listed. `IDENTITIES` does the same for claims made with formulas.
- In Find the Mistake, a choice that is not the item's mistake must not be a fair description of the wrong
  line. The checker makes each other choice's mistake at the same step and compares the lines, and it knows
  the two sentences that are wider than one number: "the sign of a product or a quotient was reversed" fits
  any product, quotient or power whose sign is turned around, and "the sign or the size of the sum is off"
  fits any wrong sum of a positive and a negative. The right choice may be the longest of its four in one item
  at most, and may sit in the same place twice at most.
- A problem counts for a signed-number skill only if it holds a negative number or needs one on the way
  ($7 - 12$ does, $12 - 7$ does not), whatever its pattern is called. This holds for the printed sets and for
  every fresh problem.

For Sheet 2 the four are `verify.py` (which runs `verify_frac.py`), the wording check, `tests/t_frac.py` and
`tests/plant_frac.py` (178 wrong changes). What `verify_frac.py` adds:

- Every line is read back from the page as numbers, and its value is compared with the line above it: a chain
  of fractions keeps one value from the first line to the last (a reciprocal changes it once, at the flip).
- `TYPED_GRADES` is a table, written by hand, of typed answers and how each is graded: the right answer, each
  named mistake's answer, the answer left unsimplified, a common factor that is not the greatest. Both models
  have to agree with the table.
- `GOOD_TEXTS` lists every form of the short text, and both models work each one out in full, the forms no
  printed problem uses included (the reciprocal of a negative number, a whole number divided by a fraction).
  A sentence that only such a form reaches is checked there.
- The checker holds its own bound on the numbers of a new problem (`MOST`, 150). It had read the bound from the
  page, so a page that dropped the bound would have passed.
- In Find the Mistake the wrong lines sit in at least three different places across the five items.

Results for Sheet 2 as first filed (2026-12-25, late night, Pacific): the checker passes (203 printed problems
and 415 lines read back and compared with a second model, 429 chains with one named mistake, 1,027 typed
answers graded, 124 blanks and 59 places that repeat a blank as the student's own entry, 1,520 fresh problems
in full and 76,000 more by answer, 191 questions tagged, 8 word problems, 79 statements of `IDENTITIES`, 15
sentences about signs, the bars walked through 1,006 presses and drags with 20 sums added); the wording check
has 9 lines to reread and no em dash; the browser test passes 10,490 checks at six widths, with finger drags at
480 px and below; all 178 planted errors are caught (126 by the checker, 52 by the browser test). The first
planted run of 180 missed 5. Two of those plants were not mistakes a student would see and were taken out, and
one was reworked. The other two led to the full check of every form in `GOOD_TEXTS` and to the checker's own
bound `MOST`. Sheets 1 and 5 were rebuilt on the changed engine and styles the same night, and each passed its
checker, its browser test and its planted errors again.

Before the planted errors, the checks and the reading of the page had already found these on Sheet 2: "1 1/2"
typed as an answer was read as 11/2; a label of a Quick Check named the 1 that was a blank; one named mistake
could not be reached by any pattern; and a feedback line said "numerators" under an opening question that has
whole numbers (found while reading the tag file).

Lessons from Sheet 2:
- Stacked fractions are tall. The browser test checks that no line of math touches the line under it, and that
  a drawn fraction has its bar, with the top above it and the bottom under it.
- A sentence shared by two kinds of question has to fit both. Read the tag file: it puts each mistake's
  sentence beside every question that can show it.
- A size limit in a test that equals the size the styles set (a 30 px button, "at least 30") fails now and
  then, because a button measured while its tab slides in reads 29.99999. The fit check allows half a pixel.
- A test that stops on a missing part of the page reads as "caught" in a planted run. Make it a named failure
  first (the figure reader now lists what is missing).
- A check that takes its limit from the page it checks does not check the limit.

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

For Sheet 6 the four are `verify.py` (which runs `verify_formula.py`), the wording check, `tests/t_formula.py`
and `tests/plant_formula.py` (168 wrong changes). What `verify_formula.py` adds:

- Its own exact arithmetic for expressions in several letters (a polynomial over a polynomial) and its own way
  to solve a formula for a letter. Each line has to be the line before it with the move named in its label
  done to both sides, and the same check runs on each line with its blanks filled in.
- A piece that carries the `uid` of another piece has to be the same term.
- A line made by multiplying both sides by $-1$, or by rewriting a negative denominator, does not start a sum
  with a negative term when a positive term of that sum could stand first. The rule belongs to those two
  moves: `-r + x = T - z` after a subtraction is the natural line and passes.
- A problem counts toward a skill by what it asks (`skill_of`): one move, several moves, or the variable in a
  fraction. This holds for the printed sets and for the fresh problems of every pattern.
- Typed forms of each answer are sent to the page's reader and grader: a times sign, a raised dot, a division
  sign, a decimal in place of a fraction (`0.5(a + b)`), the answer of each named mistake, an entry that still
  holds the variable, a fraction without its parentheses, and entries that cannot be read.
- A word problem's first hint names its moves ("Subtract ... from both sides", "Undo the addition first").
  They have to be moves of the page's chain, in its order, starting with the first.
- The sentences under See It that say what the second and the third formula show have to be true of the
  formulas in those places.
- Each what-to-check line of the tag table is its own sentence and holds the words that name its mistake
  (`CHECK_WORDS`).
- A skill that an opening question takes from an earlier sheet is looked up in that sheet's own `content.py`
  when its folder is in the builder.

What `tests/t_formula.py` adds: it states the Exit Ticket bar, the sentence that goes with it and the earlier
sheet of each opening question itself, and it reads the place of a plus sign from the printed term, so a
change to the page's own data in one of those places fails. It replaces the maker with a list of its own
(`stub_maker`) to offer "Try a similar one", More Practice and a new Exit Ticket the problems already shown,
which have to be passed over. In See It it nudges an operation and lets go on the shelf (not a choice), checks
that a held operation is drawn at the pointer, or above a fingertip, and makes a keyboard choice right after a
finger drag.

Results for Sheet 6 (2026-12-26, filed about 7:12 PM Pacific): the checker passes (163 printed problems read line by
line, 428 lines; 871 wrong answers of named mistakes; 322 places a blank can sit, 58 used; 5 Find the Mistake
items; 960 fresh problems in full and 36,000 more by answer, from 24 patterns; 16,208 typed entries graded;
154 questions tagged; 6 word problems tied to their formulas; 68 formulas read; the layers of See It walked
through 10 states and 24 operations); the wording check has 5 lines to reread, each kept on purpose, and no em
dash; the browser test passes 17,097 checks at six widths; all 168 planted errors are caught (127 by the
checker, 41 by the browser test). The first run of 172 plants caught 154. Seven of the 18 that slipped were
not mistakes a student would see (the letters of a product in another order, for one) and were replaced or
dropped. Eleven new checks close the rest; they are in the two lists above. The browser test found three
defects in the page before the planted round: a "-2" copied onto two lines by a shared `uid`, "Try a similar
one" and More Practice giving a formula the student had already seen, and a keyboard choice in See It dropped
when it came right after a finger drag. Sheets 1 to 5 were rebuilt on the shared files this sheet changed
(`engine.js`, `build.py`, `series.py`): each checker passes and each browser test passes (7,918, 10,490,
13,978, 7,620 and 8,249 checks). One check of Sheet 3's test compared the answer of a new problem by the order
of its terms and failed on $-9 + 9y$, the order the lesson teaches for $-(9 - 9y)$; it now compares the value.
Their planted errors are all caught again (123, 180, 221, 153 and 180). Four plants of Sheets 3, 4 and 5 named
engine text that this sheet changed, and were given the new text first (`--apply` shows such plants).

Lessons from Sheet 6:
- Fill the blanks in before checking a line. The checker read each line as the model printed it, and a line
  with a blank showed a copied "-2" only once the blank's entry was written into every piece with its `uid`.
  Two pieces share a `uid` only when they are the same term.
- A timer is not a way to tell the click that follows a drag from a click of its own. The figure cleared its
  mark in a `setTimeout`, and a key press 17 ms after a finger drag arrived first and was dropped. Now a new
  press clears the mark, and a keyboard click (its `detail` is 0) is never taken for the drag's click.
- A maker that draws from short lists repeats itself. "Try a similar one" could give the card's own formula
  again when its pattern has only a few real formulas. The engine now passes over what is already shown, and
  the test hands the maker's place to a list of its own, so the check does not depend on chance.
- A check that fails in some runs and passes in others can be a defect in the page. The dropped key press
  showed at three widths in one run and at none in the next. Run the step again with its events written out
  before calling it noise.
- Two guards that back each other up are one plant. Taking one away changes nothing a student sees.
- A writing rule belongs to the move it is about. "A positive term stands first" is right after multiplying by
  $-1$ and is not a rule for every line.

Results for Sheet 4 (2026-12-26, filed 2:15 PM Pacific): the checker passes (201 printed problems read line by
line against a second model: 112 equations, 30 moves to choose, 15 moves to do and 44 values to check; 61
blanks and 281 entries graded; 1,440 fresh problems in full and 72,000 more by answer, from 36 patterns; 60
typed readings and 56 matches; 191 questions tagged; 8 word problems tied to their equations; 106 formulas
read; the scale walked by button and by drag, 56 drags); the wording check has 7 lines to reread, each kept on
purpose, and no em dash; the browser test passes 7,620 checks at six widths; all 153 planted errors are caught
(103 by the checker, 50 by the browser test). The first run of 150 plants missed 3 and caught 1 only through
the pinned text. One of the rules that came out of it: the first faded example of a tab shows the line of
arithmetic above each result. Sheets 1, 2, 3 and 5 were rebuilt on the shared files this sheet changed
(`engine.js`, `base.css`, `linear.js`, `verify.py`, `series.py`): each checker passes, each browser test
passes (7,918, 10,490, 13,978 and 8,249 checks), and their planted errors are all caught again (123, 180, 221
and 180; each list has two new plants, for a mark parted from the formula in front of it).

Lessons from Sheet 4:
- Look at the built page yourself at a wide and a narrow width before trusting the tests.
- A test that takes what it expects from the page's own data cannot see a typo in that data. A second source
  (the checker's own model, or the source text) has to state it.
- A plant that changes nothing a student sees is not a plant, and it can still read as caught. Sheet 3's "a
  formula pattern gives a value that is not a whole number" took away a pattern's own test for a half, but the
  model refuses a fraction that does not come out even, so 20,000 new problems came out the same. It was
  counted as caught once, when a browser check failed for another reason while three plants ran at a time, and
  as missed in the rerun on Sheet 4's shared files. The plant now takes away both protections, and the checker
  catches it. When a plant is caught by one browser line only, run it again (`--redo NAME`) before believing it,
  and compare a sample of the page's output with and without the plant.

Results for Sheet 3 (2026-12-26, Pacific): the checker passes (202 printed problems and 464 lines read back and
compared with a second model, 717 chains with one named mistake, 1,288 typed answers graded as expected, 115
blanks and 34 places that repeat a blank as the student's own entry, 34 patterns of fresh problems, 191
questions tagged, 8 word problems tied to their problems, 210 formulas read, 10 sign rules tried on many
numbers, the tiles walked with 394 moves replayed on a second model); the browser test passes at six widths;
all 219 planted errors are caught (141 by the checker, 77 by the browser test, 1 by the build; one of the 77
was a false catch, see the lessons from Sheet 4). Sheets 1, 2 and
5 were rebuilt on the shared files this sheet changed (`engine.js`, `base.css`, `build.py`): each checker
passes, each browser test passes, and their planted errors are all caught again (121, 178 and 178).

Results for Sheet 1 as first filed (2026-12-25, night, Pacific): the checker passes (196 printed problems and 428
lines read back and compared with a second model, 675 chains with one named mistake, 85 blanks and 14 places
that repeat a blank as the student's own entry, 1,600 fresh problems in full and 80,000 more by answer, 191
questions tagged, 8 word problems tied to their expressions, 49 statements of `IDENTITIES`, 26 sentences about
signs tried on many numbers, the number line walked by button and by putting the dot down with 21 wrong
landings); the wording check has 10 lines to reread and no em dash; the browser test passes 7,918 checks at
six widths, with finger taps and drags at 480 px and below; all 121 planted errors are caught (86 by the
checker, 35 by the browser test). The first planted run missed 9. Three of those plants were not mistakes (a
filter that never fires, a condition that changes nothing, a style rule that another line backs up) and were
replaced. The other six led to `SIGN_RULES`, the rule for choices that are too close, the rule that a
signed-number problem holds a negative number, the check that the Exit Ticket points to the sheet after this
one, and a test that reads the number line's drawing (it had compared the figure's own rule with a copy of
that rule). Sheet 5 was rebuilt with the shared engine changes the same night: its checker passes, its
browser test passes 8,249 checks, and its 178 planted errors are all caught again.

Before the planted errors, the checks had already found three things on Sheet 1. The second model caught a
wrong word in the first ("Subtract" on a line that adds). The phone test caught a drag that a finger could not
finish (see "A See It figure a student can drag"). Reading the page at 360 px caught a blank that stood for
the base of a power and had lost its parentheses.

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
- A blank must not be given away by what is printed around it: not by a later line that repeats the number
  (show the student's own entry there), not by a label that names it, not by parentheses that only a negative
  number would need.
- A findings list that lives in `verify.py` is not the list `verify_signed.py` reports. `verify.py` runs as the
  main program and is imported a second time by the model's checker, so a shared check has to be called from
  the checker that prints the result (`V.check_next`).
- A rule stated in words needs a table as much as a formula does. On a sheet about signs, the sentence "the
  sum is negative" is the content, and only the text comparison would have noticed it turned around.
- The checker should fail with a sentence, not stop with an error, when the page's model stops or a table
  entry is out of place. A stopped checker reads as "caught" in a planted run and hides what it would say.

## Starting Sheet N

1. Copy the sheet whose problems are most like the new one's (`sheet-05/` for equations, `sheet-01/` for
   expressions to work out, `sheet-02/` for arithmetic with fractions) to `sheet-NN/`. Rewrite `content.py`: the tag table first, then Start, Learn (eight
   Quick Check questions per tab), the practice sets, Find the Mistake, the word problems (two per skill tab),
   the Exit Ticket, and the `FORMULAS` and `IDENTITIES` the lesson text uses.
2. If no model fits the sheet's problems, add one beside `linear.js`, `signed.js` and `frac.js` with the same functions
   (see "A sheet on another model") and a file of makers, name it in `SHEET['kinds']`, and write
   `verify_<kind>.py` with a second model for it, `tools/dump_<kind>.js` for the checker to read, a browser
   test and a list of planted errors. The files of Sheets 1 and 2 are the pattern. That is most of the work of a sheet.
3. Write the sheet's See It figure as a model with pure functions (so `dump.js` can walk it) and a `mount`.
   Where the idea can be done by hand, let the student drag it (see "A See It figure a student can drag").
4. Build, run the four checks, read the page and the transcript (`t_sheet.py --transcript`), then `--pin`.
5. In `series.py`, set the sheet's `built` flag. Rebuild the earlier sheets that name it, so their notes
   and Exit Ticket cards link to it.
6. A change to a shared file (`shell/engine.js`, `shell/base.css`, `build.py`) changes every built sheet's page.
   Rebuild each one, run its checker, read the changed lines of its text and pin them, run its browser test
   and its planted errors, and file its page again.

## Filing a sheet in the library

The page goes to `algebra-foundations/`. This folder, without `out/` and `tests/`, goes to
`_build/algebra-foundations/`. The tests stay with the full copy of the builder in the project files
(`algebra-foundations/builder/`), because they need Chrome and a local MathJax.

The catalog gets one record per sheet under the subject `algebra-foundations` (tile letters `AlgF`, in front
of Algebra, with the six units as its steps; a step shows on the site once it holds a sheet). The sheet's tag
file goes to the project files (see "Tags"), not to the library.

```
python3 -B filing/file_sheet.py sheet-05 <library>/catalog.js /tmp/catalog.new.js
```

adds the subject, if it is missing, and the sheet's record at the end, and stops if the catalog is not in the
state it expects. Read the catalog again right before, compare the two files, then copy the new one over.
After that, in the library: `_build/build_pages.py`, `_build/build_search_index.py`, `_build/check_catalog.py`
and `_build/add_library_links.py --check` (the page already carries its library links). To check a filed
sheet, copy this folder to a scratch place, run `build.py` and `verify.py` there, and compare the page it
builds with the filed one, byte for byte. If `verify.py` stops there with a `PermissionError` on
`/tmp/af-verify-data-N.json`, run it again: the checker names its scratch file by process number, and a file
with that number left by another session cannot be written over. (To do with the next change to the
checkers: take the name from `tempfile` and delete the file afterwards.)

The subject's blurb ends with "Sheets are added as they are finished." Take that sentence out of `series.py`
and the catalog when Sheet 21 is filed.
