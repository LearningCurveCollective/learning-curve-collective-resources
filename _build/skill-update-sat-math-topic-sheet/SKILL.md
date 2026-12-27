---
name: sat-math-topic-sheet
description: Build or revise a sheet in the Learning Curve Collective SAT Math topic series (the six-tab Learn/Drill/Check format of SAT-Math-1-Linear-Equations, SAT-Math-2-Quadratics and SAT-Math-3-Functions, with a Rules tab, worked-example stepper, fluency drills, SAT-Style Practice set, challenge questions, exit ticket, and the results kit that autosaves answers and downloads a report for the tutor). Use this whenever the user asks for the next SAT math sheet or topic sheet (exponents, percentages, geometry, trig, systems, etc.), says "like the linear sheet" or "like the quadratics one", pastes prep-book pages to turn into a topic sheet, asks to audit, renumber, or restyle an existing sheet in the series, or asks how students send their results from a sheet. Do NOT use for the four-tab interactive worksheet format (that is the sat-math-worksheet skill) or for Reading & Writing content.
---

# SAT Math Topic Sheet Builder

This skill encodes every convention agreed for the Learning Curve Collective SAT Math
topic series, so a new sheet comes out right the first time instead of needing rounds
of auditing. Read this whole file before building; the conventions below are the audit.

## The series so far

| # | File (in `test-prep/sat/`; the name keeps the number it was published with) | Topic | Builder |
|---|---|---|---|
| 0 | `SAT-Desmos-Strategies.html` | Retired 2026-11-12. The original is in `retired-sheets/`; this address holds a forwarding page to the Desmos series | (hand-built) |
| D1 | `SAT-Desmos-1-Core-Moves.html` | Desmos, part 1: what a graph shows (9 moves, plus a Bluebook Tools tab) | `scripts/build_desmos1.py` |
| D2 | `SAT-Desmos-2-Next-Steps.html` | Desmos, part 2: the tilde (8 moves) | `scripts/build_desmos2.py` |
| D3 | `SAT-Desmos-3-Mixed-Practice.html` | Desmos, part 3: drills only for the 17 moves (quick skill practice, practice by move, a timed set) | `scripts/build_desmos3.py` |
| S | `SAT-Math-Strategies.html` | Strategies: four that work across topics (pick a number, match the pattern, run a point through to find a parameter, use the answer choices), each with three examples of different kinds. Not one of the 21 topics, so it has no number | `scripts/build_strategies.py` |
| 1 | `SAT-Math-1-Linear-Equations.html` | Linear equations (this file is the SHELL SOURCE) | (hand-built; results kit injected) |
| 2 | `SAT-Math-Systems-of-Equations.html` | Systems of linear equations (added 2026-12-25; the file name has no number): substitution, elimination, solving for what the question asks, the crossing point on a graph and in Desmos, from words to a system, one solution, none or infinitely many, a constant that sets the number of solutions, a constant from a known solution (run the point through). The first sheet with skill and mistake tags | `scripts/build_systems.py` |
| 3 | `SAT-Math-2-Quadratics.html` | Quadratics | `scripts/build_quadratics.py` |
| 4 | `SAT-Math-3-Functions.html` | Functions: notation, domain, composition, identities, translations, range | `scripts/build_functions.py` |
| 5 | `SAT-Math-5-Ratios-Rates-Proportions.html` | Ratios, rates and proportions: part to part and part to whole, proportions and unit rates, direct variation, average speed with unit conversion, inverse variation, combined work | `scripts/build_ratios.py` |
| 6 | `SAT-Math-6-Percentages.html` | Percentages: percent of, percent change, the multiplier, changes in a row, working backward to the original, percent sentences with letters, mixtures | `scripts/build_percentages.py` |
| 7 | `SAT-Math-7-Exponents-and-Exponential-Models.html` | Exponents and exponential models: the exponent laws, negative and zero exponents, fractional exponents, one base, growth and decay factors, reading a model, half-life, doubling time and compound interest, a constant to find and average rate of change | `scripts/build_exponents.py` |
| 8 | `SAT-Math-10-Modeling-and-Scatterplots.html` | Modeling: what the slope and the intercept of a linear model mean, an equation from a word problem (Rule 1, Skill Practice section H), direct variation, inverse variation, linear or exponential, scatterplots and the line of best fit, the correlation coefficient, a constant in a model and average rate of change | `scripts/build_modeling.py` |
| 9 | `SAT-Math-11-Inequalities-and-Absolute-Value.html` | Inequalities and absolute value: solving a linear inequality, from words to an inequality, one inequality in the xy-plane, systems of inequalities, absolute value equations, absolute value inequalities and intervals, the greatest or least value in a region, the combined range of two intervals | `scripts/build_inequalities.py` |
| 10 | `SAT-Math-9-Polynomials-and-Factoring.html` | Polynomials and factoring: factoring in order, a pattern inside a bigger expression, identical equations and matching coefficients, the factor theorem, zeros and x-intercepts, the remainder theorem | `scripts/build_polynomials.py` |
| 11 | `SAT-Math-16-Center-Spread-and-Data-Displays.html` | Statistics 1: mean, median and mode, reading dot plots, frequency tables and histograms, how a change moves the mean and the median, range and standard deviation by comparison, box plots, quartiles from a list | `scripts/build_statistics1.py` |
| 12 | `SAT-Math-4-Triangles.html` | Triangles: parallel lines, triangle angles, Pythagorean theorem, special right triangles, triangle inequality, shared height, altitude to the hypotenuse, congruent triangles (Rule 8, Skill Practice section E) | `scripts/build_triangles.py` |
| 13 | `SAT-Math-4B-Special-Right-Triangles.html` | Special right triangles, going deeper on one rule of Triangles: the 45-45-90 and 30-60-90 patterns from memory, finding x from any side, and the figures where they appear (squares, circles, equilateral triangles, hexagons, trig values) | `scripts/build_special_right_triangles.py` |
| 14 | `SAT-Math-8-Circle-Equations.html` | Circle equations in the xy-plane: standard form, completing the square, area and circumference from the equation, writing the equation from a center or a diameter, circles tangent to an axis, symmetry and semicircles | `scripts/build_circles.py` |
| 15 | `SAT-Math-8B-Arcs-Sectors-and-Angles.html` | Arcs, sectors and angles: a short radians box before Rule 1 (pi radians = 180 degrees, converting both ways), central angles and arcs, arc length and sector area in degrees and in radians, tangent lines, inscribed angles, a circle inscribed in a right triangle | `scripts/build_arcs_sectors.py` |
| 16 | `SAT-Math-4C-Similar-Figures.html` | Similar figures: matching sides and the scale factor, similar triangles from parallel lines (nested and bowtie), lengths scale by k, areas by k squared, regions between similar figures, volumes by k cubed | `scripts/build_similar_figures.py` |
| 17 | `SAT-Math-13-Trigonometry.html` | Trigonometry: sine, cosine and tangent in a right triangle, a side from a ratio, an angle from an inverse ratio (Rule 2, Skill Practice section F), complementary angles (sin x = cos(90 - x)), ratios in similar triangles, degrees and radians, sin^2 x + cos^2 x = 1, a short unit circle rule | `scripts/build_trigonometry.py` |
| 18 | `SAT-Math-14-Area-and-Volume.html` | Area and volume: area from a graph (find the key points first), prisms and cylinders as base area times height, pyramids and cones as one third of that, working backward to a missing length, scale factors k, k squared and k cubed, surface area, diagonals inside a solid | `scripts/build_area_volume.py` |
| 19 | `SAT-Math-15-Probability-and-Two-Way-Tables.html` | Probability and two-way tables: part over whole and the complement, reading a two-way table, how "given that" chooses the total (counts, decimals and percents), "or" as add then subtract the overlap, building a table from fractions, two picks with and without replacement, probability from area | `scripts/build_probability.py` |
| 20 | `SAT-Math-12-Radical-and-Rational-Equations.html` | Radical and rational equations: isolate, square and check a radical equation, rational expressions over one denominator, clearing denominators and excluded values, undefined values and asymptotes, consecutive integers | `scripts/build_radical_rational.py` |
| 21 | `SAT-Math-17-Studies-and-Margin-of-Error.html` | Statistics 2: populations and samples, parameters and statistics, random samples and bias, estimating a population count from a sample, margin of error, observational studies and experiments, the names of the sampling methods | `scripts/build_studies.py` |

**The work-through order (set 2026-12-23).** The # column is the order students work the sheets in, and it is the
number the library shows ("SAT Math 8: Modeling and Scatterplots"). Torin approved this order on 2026-12-23: algebra
first (now 1 to 10), then Center, Spread and Data Displays, then geometry (now 12 to 18), then Probability, Radical and
Rational Equations, and Studies. Systems of Equations was added at place 2 on 2026-12-25, right after Linear Equations,
and the 19 later sheets moved down one. Torin has not yet reviewed that placement. Three rules follow from the order:

- **File names never change.** A sheet keeps the file name it was published with, so `SAT-Math-10-...` is sheet 8 and
  `SAT-Math-4B-...` is sheet 13. Old links and saved answers keep working. A sheet filed after 2026-12-23 has no number
  in its file name (`SAT-Math-Systems-of-Equations.html`). The number in a file name says nothing about
  the order; the `ORDER` list in `scripts/verify_series_order.py` does.
- **The number lives only in the catalog title.** A sheet's own title is "SAT Math: Topic", with no number. No page names
  another sheet by number. There are no letter sheets any more (4B, 4C and 8B became 13, 16 and 15), and no sheet is
  called a companion.
- **Links name the topic.** A link to another sheet is labelled with the topic alone ("Quadratics &#8594;", "Rule 5 of
  Trigonometry"), and plain text says "the Percentages sheet". Torin's reason: the numbers put the sheets in order, and
  the names help students remember and build on what they learned. The ACT math sheets write "SAT Math: Topic", the
  title of the page the link opens.

Sheets 1 to 20 end their exit card with "Ready for the next topic? Continue the series with (next topic) &#8594;", and
sheet 21 has no such line. Three sheets also have a "The previous sheet in the series is" line (Ratios, Polynomials and
Circle Equations). Most builders hold the neighbor in `NEXT_URL` and `NEXT_TITLE` (and `PREV_URL` and `PREV_TITLE`). The
five oldest (Quadratics, Functions, Ratios, Percentages and Exponents) write the line in place, with the next sheet's URL
variable and its topic typed as the label, so search a builder for "Ready for the next topic" to find it.
To move a sheet: change those lines in the builders on both sides of the old place and the new place, change
`ORDER`, renumber the catalog titles and orders (the catalog orders are whole numbers that go up by one, so a sheet
added in the middle moves every later title and order down one), rebuild, and run `python3 scripts/verify_series_order.py` (943 checks;
standard library only; `-v` prints the chain). It reads the built pages and the catalog and fails on a wrong neighbor, a
link labelled with a number, a sheet number in visible text, or a catalog entry that builds on a later sheet. The ACT
math builders in `_build/act-math/` use the built Triangles sheet as their shell and link to the series, so rebuild
those 12 sheets and run their checkers whenever the Triangles sheet or a topic name changes.

The three Desmos sheets (D1 and D2 published 2026-11-12, D3 filed the same day) sit on the same shell and share `scripts/desmos_common.py`
(assembly, the "Desmos lines" mock that shows what to type and what Desmos reports, Load into Desmos on
every worked example) and `scripts/desmos_voice.py` (the label table described under Voice below). They
teach "moves", not "rules". In the catalog the three Desmos sheets come first, before sheet 1. D3 has no
new teaching: `drills=True` in its config drops the stepper tab, turns the challenge tab into Practice by
Move (headings from each question's `grp` key, a By move / Shuffled switch) and the practice set into the
Timed Practice Set, and relabels the results kit. It carries the practice questions and the timed set of
sheet 0, the older calculator sheet the series replaces (snapshot: `scripts/desmos3_source.json`).

**The strategies sheet (filed 2026-12-23).** `SAT-Math-Strategies.html` (page title "SAT Math Strategies") sits on the same
shell and teaches four strategies that work across topics. It is not one of the 21 topics: it has no number, it is not a
link in the next-topic chain, and its exit card ends "Ready for the first topic? Start the series with Linear Equations
&#8594;". In the catalog it has its own group, "Strategies", between the Desmos sheets and sheet 1 (`order: 14.5`). It teaches
"strategies", not "rules", and none is starred (`"ess"` is `False` wherever it appears). Every question carries a `"strat"` key (`pick`, `match`,
`point`, `choices`), which puts the strategy's name on a chip once a question is checked and in a Strategy column of the
tutor report. Each strategy has three examples of different kinds on tab 1 (Examples A to C) and three walkthrough steps,
and Skill Practice section A asks which strategy fits. Each card on tab 1 has an anchor that other sheets may link to. The
anchors are part of the page's address, so they never change, and the `STRATEGIES` table in the builder is where they are written:

| Strategy | Anchor | Name a link uses |
|---|---|---|
| 1. Pick a number | `#pick-a-number` | Pick a number |
| 2. Match the pattern (an equation that is true for every $x$; infinitely many or no solutions) | `#match-the-pattern` | Match the pattern |
| 3. Parameters and variables: run a point through (one point for each unknown constant) | `#parameters-and-variables` | Run a point through |
| 4. Use the answer choices | `#use-the-answer-choices` | Use the answer choices |

A link to one strategy carries its anchor and names the strategy. A link to the whole sheet says "SAT Math Strategies" or
"Strategies". Neither carries a number. `scripts/verify_series_order.py` checks those labels in every SAT, Desmos and ACT
math sheet, along with the four anchors, the first-topic line and the catalog group. The page's `goToHash` script is what
makes an anchor link work: it opens the tab that holds the card (a card on a hidden tab cannot be scrolled to) and stops
just below the tab bar, which stays at the top of the window. Copy it to any sheet that gains anchors other sheets link to.
The sheet does not reteach Desmos. Its Desmos badges open Move 5 and Move 6 of SAT Desmos 1 and Move 1 and Move 4 of SAT
Desmos 2, and its notes name rules of the topic sheets. The checker reads those move and rule names from the built pages,
so re-run it when one of them is renamed.

**Links between sheets (added 2026-12-23).** `scripts/series_links.py` holds every link from one sheet to another that is
not part of a sheet's own content, and puts them on the built pages as one layer. Torin approved the lists on 2026-12-23
(the Claude doc "Plan for SAT Math links, Desmos badges and strategy tags"). The layer adds:

- an anchor on every rule card (`id="rule-3"`; 141 of them) and on every Desmos move card (`id="move-3"`, and
  `id="move-8-percents"` for the side card of SAT Desmos 1; 18 of them), with the `goToHash` script;
- 34 Desmos badges beside rule names (`DESMOS_RULES`), next to the 27 that the builders write themselves with `dbadge()`.
  A badge means Desmos gives a method for the rule. Where Desmos only does the arithmetic, the rule takes no badge: two
  such badges (the Pythagorean theorem in Triangles, Find $x$ first in Special Right Triangles) came off on 2026-12-24;
- 23 strategy badges beside rule names (`STRATEGY_RULES`): a copper pill that carries the strategy's name and opens its card;
- 43 link lines at the end of a rule card (`LINKS`). A line reads "Builds on: Rule 6 of Linear Equations, midpoint and
  distance." when the target is earlier in the work-through order, and "More on this:" when it is later (24 and 19);
- question tags (`QTAGS`: 102 Desmos tags and 71 strategy tags on 150 practice and challenge questions). `slTags(p)` draws
  the line "Methods to solve this question:" (Torin's wording, 2026-12-24) with the badges under the solution, so a
  student sees it only after answering: in the scored results of the practice set, and on a challenge question once it
  is checked. Every question with a Load into Desmos button names its move;
- a key for each badge in the legend, one line on the exit card that points to SAT Math Strategies, and the anchor on
  sentences the pages already had ("Rule 3 of Linear Equations" now opens at `#rule-3`).

How it fits the builders. Every topic builder, `build_strategies.py` and `desmos_common.py` call `series_links.strip()` on
the shell they read and `series_links.apply(html, key)` just before they write, so a rebuild puts the layer on again.
`strip()` gives back the page exactly as the builder made it. That is what lets the Linear Equations page, which is built
by hand and is the shell of every builder, carry the layer: put it on that page with `python3 scripts/series_links.py linear`.
The ACT math builders strip the Triangles shell, so the ACT sheets carry none of the layer, and SAT Desmos 3 takes none.
The checkers that read a built page strip it first, so their checks and fingerprints do not change when a tag does;
`scripts/verify_series_links.py` checks the layer.

Rules for changing it:

- Edit the tables in `series_links.py`, never a built page. Then rebuild every sheet (a link on one page names a rule of
  another), run `python3 scripts/series_links.py linear`, and run `python3 scripts/verify_series_links.py`.
- A tag is a code: `d1.3` is Move 3 of SAT Desmos 1, `d2.4` is Move 4 of SAT Desmos 2, `d1.8p` is the percent card of
  Move 8, and `pick`, `match`, `point` and `choices` are the four strategies. A question is named by its place: `P4` is the
  fourth practice question and `C2` the second challenge question.
- A link names the topic, never a number, and its label is the topic alone: "Rule 6 of" comes before the link. The rule's
  name goes in the tooltip, read from the target page.
- `TOTALS` holds the approved counts. Change a number there when a tag is added or removed on purpose. The rows for
  Systems of Equations (2 strategy badges, 3 link lines, 10 Desmos tags and 7 strategy tags on 14 questions) came with
  that sheet on 2026-12-25 and are in the totals; Torin has not yet reviewed them.
- The tables under "generated tables" record every rule name, move name and tagged question as the pages print them. If
  one changes, the build stops with a message. Read the tags of that card again, then run
  `python3 scripts/series_links.py tables` and rebuild.
- Never add, move or renumber a question for the sake of a tag: saved answers are stored by position. The `"sl"` key that
  carries a question's tags is extra data, and the results kit does not read it.
- A new topic sheet: add it to `ORDER` in `series_links.py` and in `verify_series_order.py`, give its builder the same two
  calls, and add its rows to the tables.

**Skill and mistake tags (first used 2026-12-25, on Systems of Equations).** Torin decided on 2026-12-25 that new and
updated sheets tag every question with a skill and every wrong choice with a mistake, so that the sheets can feed a
question bank and a skill tree later. The rules are in the tagging guide
(https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7), and the lists are in the project files of the diagnostic platform
(`diagnostic-platform/skill-map.json`, `mistakes.json`, `check_tags.py`). Torin has not reviewed the guide or the lists
yet. `scripts/build_systems.py` is the pattern:

- Every question dict has `"skill"`: one micro-skill id from the skills map (lower-case words with hyphens, no sheet
  number, never changed once used). The builder's `SKILLS` table lists the ids the sheet uses.
- A multiple-choice question has `"mt"`: a list as long as its choices, with `None` for the correct choice and a mistake
  key for each wrong one. A typed question may have `"miss"`: likely wrong answers with their keys
  (`miss('dropped-negative', '2/3')`).
- `MISTAKES` maps each key to three things: a label (what happened, with no "wrong" in it), a "what to check" line, and
  the mistake's id in the shared mistake list: a named mistake (`signs.moved-term`) or a type alone (`signs`). The keys
  are the page's own short names, so one listed mistake can carry more than one check line on a sheet. Look for a
  named mistake first (`python3 check_tags.py --find <words>`); if none produces the answer, ask the guide's ten type
  questions in order. A mistake the sheet teaches or uses on several questions that the list lacks goes in
  `NEW_MISTAKES` (id, label, what, check; the check line starts with "Check"), and the thread that keeps the skills map
  adds it to the list.
- `DIFFICULTY` gives each Quick Check, Skill Practice and Exit Ticket question easy, medium or hard (the practice and
  challenge questions carry `diff`). It is the writer's call for now.
- `python3 scripts/build_systems.py --tags` prints the sheet's tag file in the guide's format. When the sheet is filed,
  save it as `tags/<source>.json` in the diagnostic platform's project files and run `python3 check_tags.py` on it; the
  result should read "clean". The source name has no number (`sat-math-systems-of-equations`), a question id is the
  source, a colon and the question's key on the page (`skill-17`, `challenge-02a`), and every question on a free sheet
  is in the practice set.
- On the page a tagged wrong answer shows a "What to check:" note, and the tutor report gains two tables, "Mistakes to
  review" and "Skills practiced". Its embedded data lists each mistake key with its list id (`tags.list_ids`).
- The checker recomputes each tagged wrong answer from the mistake it names, so a tag that does not lead to its choice
  fails, and it compares every entry of the tag file with its question. It also tests that the correct answer is not
  usually the longest choice (Torin's rule of 2026-12-25) and that the correct answers are spread over A to D.

Source material so far: Dr. Chung's "DSAT Math 63 Tips" (Quadratics from the quadratics
tips; Functions from Tips 13, 14, 15, 16 and 43; Triangles from Tips 37 to 42; Ratios from Tips 19, 20, 25, 27 and 34; Percentages from Tips 26 and 29; Exponents from Tips 30, 31 and 33; Similar Figures from Tip 28; Circle Equations from Tip 24). Torin assigns the book itself as the second
rep, so the sheets use the book's question TYPES with new numbers, never its questions.

Live URLs follow `https://learningcurvecollective.github.io/learning-curve-collective-resources/<path>`.
The site serves from `main`. Torin pushes from GitHub Desktop or `00 Publish.command`; when
a session has no git access (the desktop bridge cannot delete lock files), write the finished
files into the repo folder and tell him what to commit.

## How a sheet is built

Do not hand-write the HTML. Copy `scripts/build_functions.py` (the most complete worked
example; `build_quadratics.py` is the simpler one), rename it for the new topic, and rewrite
only its content blocks. The script reads the linear sheet as the shell (CSS, tabs, graders,
Desmos panel, results kit, the agreed voice) and swaps in content:

- `RULES` - the Rules tab HTML (rule cards, tables, examples, traps section).
- `STEPS` - the worked-example stepper (one dict per step, each with a micro check).
- `FLUENCY`, `GAUNTLET`, `CHALLENGE`, `EXIT` - the drill and practice data.
- `FIGS_JS` - figure specs for the SVG renderer, plus any custom SVG builders (`MINI`).
- A block of `replace_once` calls for topic strings: title, subtitle, tab-1 name,
  intro cards, exit-ticket links, the Desmos-guidance examples, the practice-ramp tail,
  the previous-sheet link, and the localStorage key.

The builder strips the shell's "Ready for the next topic?" forward link so a copied
sheet never links to itself; keep that guard. It then writes its own next-topic line (see the
work-through order above; a new builder should use `NEXT_URL` and `NEXT_TITLE`). Every `replace_once` asserts exactly one
match, so a drifted shell fails loudly instead of silently producing a broken page.

String literals in the content dicts are r-strings, so `\"` inside them arrives as
backslash-quote; the `_clean` pass in `js_data` strips it. Keep that pass.

### The figure renderer

The shell's `graphSVG` draws axes, `lines` (y = mx + b), `segs` (dashed), `points`,
`labels`, `poly` (shaded region), `squares` (right-angle marks) and `ticks`. The builders
inject more, and `build_functions.py` carries the full set; copy its `CURVES_JS`,
`GRID_JS` and `FIG_CSS` blocks for any new sheet:

- `curves`: `{a, b, c}` for a parabola, or `{f: function(x) {...}, from, to}` for any
  function; sampled 240 times, split at gaps, clipped to the plot box (asymptotes and
  square roots render correctly).
- `polylines`: `{pts: [[x, y], ...]}` for the zigzag "graph of f" the SAT draws.
- `grid: {step: 1, label: 2}`: light gridlines every step, tick labels every `label`
  units (needed whenever a student must read values off the graph).
- `hlines` / `vlines`: dashed horizontal and vertical lines with labels (y = c crossings,
  asymptotes).
- `thick`: copper highlight bars along an axis (domain and range pictures).
- `MINI`: named custom SVG builders for machine diagrams and small table pictures
  (`miniCurve` makes a 120x64 thumbnail of any function).
- `<div class="fig-row">` puts two `fig-slot`s side by side on the rules tab.

Every figure gets an `alt`. Label placement is checked by screenshot (below); plan on one
or two passes of nudging `dx`/`dy`.

**Geometry figures (Triangles).** `build_triangles.py` adds `geoSVG`, a renderer for plain
geometry with no axes and equal scale. A `FIGS` entry with a `box` key (`[xmin, ymin, xmax,
ymax]`) is drawn by it; anything else still goes to `graphSVG`. The specs are Python dicts,
so coordinates are computed (law of sines, special-triangle lengths) and dumped to JS. Keys:
`segs` (`cls`: `ln`, `dash`, `thin`), `polys` (`shade`, `shade2`, `tile`), `semis`, `circles`,
`rights` (right-angle marks), `arcs` (an angle arc plus a label on the bisector; `r: 0` for the
label alone), `ticks` (equal-length marks), `sides` (a label beside a segment; `off` > 0 is to the
left of a to b), `pts` (vertex letters by direction), `texts`, and `note` (the "not drawn to
scale" line). Copy that builder for the next geometry sheet. It also carries each question's
figure into the tutor report, since most geometry questions depend on one, and it applies the
voice table as its last step.

**A sheet that goes deeper on one rule (Special Right Triangles).** A sheet that expands one rule of another sheet is a
numbered sheet like any other, placed where the work-through order puts it. (Until 2026-12-23 such a sheet took a letter,
4B after 4, and was called a companion. Both are retired.) It is linked from the rule it expands ("Want more practice with
these two triangles? ..." in the Rule 4 note of Triangles). It is built for memory and speed, so it carries more Skill Practice than a topic
sheet (39 items in six lettered sections, the first one answered from memory). `build_special_right_triangles.py` adds two
things to the triangles builder: a FLUENCY item can carry a `fig` key (drawn between the question and the answer row, and
carried into the tutor report), and `tri_fig()` draws a labeled 30-60-90 or 45-45-90 triangle at any rotation, sized to the
triangle, for reps on matching each side to the angle across from it.

**Ratios, Percentages and Exponents, built in parallel (2026-11-23).** Three agents built these at the same time, one sheet each, from a shared brief that fixed every
sheet's scope, file names, storage key and links before they started. Each agent wrote only its own builder, verify script and sheet; the catalog,
the links between sheets and this file were done afterward in one place. Each builder is a copy of `build_special_right_triangles.py`.
`build_ratios.py` adds a `panels` figure type (one figure holding four small labelled graphs, for "which graph" questions), the curve and grid
extensions with `inv` for $y = k/x$, an `ox`/`oy` nudge for the origin label, and captions under rules-tab figures. `build_exponents.py` ports the
curve and grid code from `build_functions.py`, adds `xl`/`yl` to rename a graph's axes, and drops the geometry renderer. `build_percentages.py`
draws its figures (bar models, a multiplier chain, mixing containers, a bar graph) as plain SVG. Scope between the three: Ratios has no percent
content; Percentages owns "the multiplier" and points ahead to Exponents; Exponents calls the same number the growth or decay factor and links back.
Similar Figures and Circle Equations were built the same way later that day by two agents. `build_similar_figures.py` (a copy of the Special Right Triangles builder) adds a `regions` key to `geoSVG`
(a shaded circle with circular holes) and `nested()` and `bowtie()` figure helpers. Triangles links to Similar Figures
from Rule 7's note and from its exit card. `build_circles.py` (a copy of `build_ratios.py`) adds a `circles` key for coordinate graphs (a full circle or an
upper semicircle) and a `G()` helper that sizes each figure so both axes share one scale and circles stay round. Since 2026-12-02 it also has `side()` (an
unnumbered card that sits with a rule: "Rule 2 with Desmos", the top and bottom dots of a clicked circle as a second route to the center and radius), a local
`dz()` and `gdots` copied from `desmos_common.py`, and `load_btn()` (a Load into Desmos button on the Rules tab).

**Arcs, Sectors and Angles, and its radians box (2026-12-23).** `build_arcs_sectors.py` is the second circles sheet. Its
figure renderer adds shaded sectors, chord segments and thick arcs (`sectors`, `csegs`, `carcs`). The work-through order
puts it before Trigonometry, where radians are taught in full (Rule 5), so its Rules tab opens with a short "Radians in
brief" box before Rule 1 (`RADIANS_BOX`: pi radians = 180 degrees, the two conversions, one worked example, and a link
labelled "Rule 5 of Trigonometry" for more). Two conversion questions sit at the END of Skill Practice section A, because
saved answers are stored by position (`f<section>_<item>`) and adding at the end keeps the older answers in place. Use
the same pattern when a sheet needs an idea that a later sheet teaches: a short box before Rule 1, a link ahead that says
"more on", and new practice items added at the end of a section.

## Content conventions (the audit checklist)

**Voice.** Language follows the `lcc-style-guide` skill: load it before writing or revising
any student-facing copy, and run its wording check before delivery. Where this file and
that guide disagree on wording, the guide wins. The shell (sheet 1) still carries older
labels the guide retires: "Common SAT traps and how to avoid them" with Trap 1..N tags,
"Fluency Drills", "SAT-Style Practice: Apply Your Strategy", and the "got it" / "not yet"
feedback lines. Until the shell itself gets the voice pass (and Quadratics and Functions are rebuilt
from it), a builder converts those labels as its last step with the `SHELL` table in
`scripts/desmos_voice.py`, the way `desmos_common.py` does (`voice.apply(html, voice.SHELL,
'shell')`; every entry asserts an exact match count, so a drifted shell fails loudly). A
rules sheet skips that table's last entry, which renames the report's "Rule" column to
"Move" for the Desmos sheets. The built sheet then reads "Common mistakes and what to
check" (Common mistake 1..N tags), "Skill Practice", "SAT-Style Practice: Choose Your
Approach", "Correct" / "Not quite". "Quick Check: Can You Apply It?" and "Your Key
Takeaway" are unchanged. Never use em dashes anywhere, in any file, including the catalog
entry (the catalog checker flags them). Rule leads open with what-the-form-reveals framing
("Different forms reveal different information. Recognize what you have been given before
doing any algebra"), never "costumes".

**The three-part frame.** Everything teaches: identify the question type, choose an
approach, check that the answer addresses what the question asks. The rules intro ends
with the guide's sentence ("As you practice, start by identifying the question type. Then
decide whether Desmos or algebra makes more sense, and check that your answer addresses
what the question asks."); each step is rule, strategy, common mistake, quick check; the
practice intro says "Before you compute, identify the question type."

**Honesty about the SAT.** Questions are "SAT-style", written to mirror released
questions, never claimed to match the official test. The practice set "moves from easier questions
through medium to medium-hard at the end". Bluebook framing: "This sheet builds the strategies; Bluebook is
where you meet the real questions." Avoid "always in the choices"; say "usually".

**Originality.** Never copy questions from prep books or pasted sources verbatim. Keep
the structure and skill, change every number, and recompute the answer, solution, trap,
and figure. After building, sweep the output for the source's distinctive numbers and
expressions (functions, constants, answer values) to confirm none survive; the sweep in
the session that built the Functions sheet caught two echoes. Never reuse the same numbers for two
questions in the sheet (echoes between a rules example and its own step are house style
and fine).

**Rule order.** Starred (essential) rules first, unstarred extras last. Order so
dependent ideas are adjacent: the rule a later rule leans on sits directly before it
(in quadratics, the discriminant sits immediately before line-meets-parabola because
tangency reuses it; in functions, range comes right after translations because the
range of a shifted function is read from the shift). A foundation the source skips can
still be Rule 1 (functions opens with notation even though the book starts at domain).

**Stars.** Star only the rules behind most SAT questions for the topic. Steps,
practice, and challenge items carry `ess: true` only when they run on a starred rule;
unstarred-rule challenge items show the "extra" chip instead. The stepper's
`LAST_STARRED_STEP_INDEX` drives the "last starred step" hint; update it and its
wording ("The next two are the extras" / "The last one is the extra").

**Difficulty ramps.** Practice set: Easy, then Medium, capped at Medium-hard, ending on
the hardest item, with the `diff` chips saying exactly that. Challenge: picks up at
Medium-hard, finishes Hard. Two or so practice items carry figures, like the real test.

**Visuals.** Anything best explained by a picture gets one: a function machine for
notation and composition, a graph with the input and output traced, crossings of y = c,
an asymptote, a square root's starting point, the before-and-after of a shift, domain
and range highlighted on the axes, thumbnails in the domain and range tables. Graph-
reading questions (count the crossings, read f(1)) always get a gridded figure.

**Cross-domain blends.** Questions that mix in another domain (coordinate-geometry
areas, for instance) never go in the practice set. They live in the challenge tab with
a chip like `"Medium-hard · geometry blend"` and a sentence in the intro saying the
pairing appears less often, so treat it as stretch practice.

**Desmos.** The shell carries the when-to-use-Desmos sentence; retarget its examples to
the topic (what to graph, what to click) and say when straight algebra is faster. Give
`desmos` load arrays only to questions where graphing genuinely helps; structure and
equivalent-expression questions get none. Desmos accepts function notation, so loads
like `["f(x)=x^2-3", "g(x)=f(x-3)+2"]` work and are worth teaching.

**Grid-ins.** `accept` lists every form a student might type: canonical fraction first,
then decimals (3-place truncations and roundings, with and without the leading zero).
The grader also matches numerically, but be generous. A question with two valid answers
("one possible value of c") lists both.

**Links.** Deep-dive worksheets (e.g. the algebra factoring worksheet) are linked at
the point of need inside a rule note: "Want deeper reps on these patterns? ...". The
exit card links Bluebook, the earlier sheets the topic leans on, SAT Desmos 1, and last the next sheet in the series.
Every link to a sheet in the series names its topic, never its number (see the work-through order above). A link may
point ahead to a later sheet that covers an idea in full ("For more on radians ... see Trigonometry"), but the wording
around it must not assume the student has worked that sheet. No Khan Academy line on new sheets: Torin had it removed
from Ratios, Percentages and Exponents on 2026-11-23, and every sheet built since has none (Linear Equations, Quadratics,
Functions, Triangles and Special Right Triangles still carry theirs).

## The results kit (autosave + "Results for your tutor")

Students asked whether the sheets "save" (Cici, 2026-10-30: "I don't think it saved on my
end, did it save on yours?"). The answer is `scripts/results_kit.py`, which lives in the
shell, so every sheet in the series has it:

- **Autosave.** Every graded answer (quick checks, fluency drills, practice set with its
  timer, challenge questions and extras, exit ticket, takeaway sentence) is saved to
  `localStorage` under `<sheet-key>:progress` and restored on the next visit, with a
  "Welcome back" banner and a Start fresh button. Nothing leaves the browser.
- **Results for your tutor.** A button in the Check row of the tab bar, a card under the
  practice-set score, and a card on the exit ticket all open the same panel: the student
  types their name, then **Download results** (a self-contained HTML report: tiles per
  section, a review list of every miss with the question and its trap, full tables, the
  takeaway, and the raw data embedded as JSON in `<script id="lcc-results">` for a future
  hub import), **Copy summary** (a text-message-sized summary), or **Email summary**
  (`mailto:`; set `RK_TUTOR_EMAIL` in `results_kit.py` to pre-address it, left blank on
  the public sheets). The report renders its LaTeX through the MathJax CDN when opened.

Mechanics: the kit wraps the shell's `checkExp`, `checkMC`, `microExp`, `microMC`,
`renderStep`, `renderFluency`, `renderExit` and `renderGauntletResults` (JS function
bindings are reassigned, so the inline `onclick` handlers pick up the wrappers), records
each check, and replays the records after each render. State for the practice set and
challenge tab is the shell's own (`gState`, `chState`, `cxState`). The storage key is
derived at runtime from the literal `'sat-linear-sheet:rule'`, which every builder already
retargets (`html.replace('sat-linear-sheet:rule', 'sat-<topic>-sheet:rule')`), so a built
sheet gets its own key for free.

Every injected block sits between `rk:begin` / `rk:end` markers. `python3 results_kit.py
<sheet.html>` patches a sheet; re-running refreshes the blocks in place (byte-identical
when nothing changed) and `results_kit.strip(html)` restores the original exactly. To
change the kit: edit `results_kit.py`, re-run it on the linear sheet, rebuild Quadratics
and Functions from the builders (they copy the shell), and run the browser checks below on all
three. The private-hub sheets use a different, older panel (`claude/results-panel.md`
in the project: `_build/add_results.py`, a `.txt` report, recipients from `portal.json`);
this kit is the public-sheet equivalent and does not depend on a hub.

### The generic edition, for the other SAT sheets

`scripts/results_kit_generic.py` gives the same autosave, panel and report to the SAT
sheets that are not built on the topic-sheet shell. One core (floating "Results for your
tutor" pill at bottom-left, welcome-back banner, panel, report with embedded JSON) plus
an adapter per family, detected from the file:

| Family | Sheets | What it hooks |
|---|---|---|
| `verbal` | SAT-Reading-1, SAT-Grammar-1, SAT-Grammar-2 | `KEY`/`NQ`, radios `q<n>`, `submitAll`, flags, cross-outs, the elapsed timer |
| `wic` | SAT-Words-in-Context sets 1 to 3 | `QD`/`N`, radios, `doSubmit`, flags, the countdown |
| `desmos` | SAT-Desmos-Strategies | the `G`/`GQ` timed set (resumes mid-run, re-renders the summary when done) and the `FP` format drill |
| `worksheet` | anything built by the `sat-verbal-worksheet` or `sat-math-worksheet` skills (the four-tab format with a student-name field and Export My Work) | `QUESTIONS`/`responses`, `pick`/`gridInput`, `submitAll`, the name field (shared with the panel), per-question notes |

An adapter is four things: `snapshot()` / `restore(state)` for autosave, `collect()`
returning `{sections: [{title, total, attempted, correct, finished, time, items: [{label,
tag, q, yours, correct, ok, answered, note}]}]}` for the report, and `hooks` (host
functions to wrap) with an `afterHook` that mounts the "Send these results" card into the
sheet's own results area. Add a family by adding an entry to `ADAPTERS` and a detector to
`FAMILY_PATTERNS`. Those two worksheet skills tell their builds to run this script as
their last step, so new sheets from them arrive with the kit. `python3 results_kit_generic.py <sheet.html>` patches in place and is
idempotent; `--strip` restores the original byte for byte. Applied 2026-11-02 to all
seven. Not applied: the Full-Length Practice SAT (its own Export all sections button
already writes a combined work report), the PSAT/SAT Diagnostic (its own submission and
backup flow), the playbooks (no graded practice set), and the Tutor Evaluation.

## Verification (mandatory, before showing the user)

1. **Math**: verify every answer, every rules example, and every accepted grid-in form
   with sympy. Any plausible arithmetic must be recomputed, not trusted.
2. **Markup**: `<div>`/`<table>`/`<tr>` open and close counts match (count `<\/tag>` as
   well as `</tag>`, since the JSON data escapes closing tags); zero em dashes; `\"`
   appears only inside `<script>` (that is JSON quoting, expected).
3. **Browser**: run the page in headless Playwright (preinstalled). Switch every tab,
   answer every practice and challenge item with its correct answer and confirm a
   perfect score, exercise one micro check, and screenshot every figure to inspect
   label placement. The MathJax and Desmos CDNs are blocked in the sandbox: for realistic
   screenshots, `npm install mathjax@3` once and test a copy of the sheet whose MathJax
   `src` points at `node_modules/mathjax/es5/tex-svg.js`. Also check a 390px viewport.
4. **Results kit**: on the built sheet, answer a mix of right and wrong items across the
   tabs, finish the practice set, download the report (Playwright `acceptDownloads`),
   reload and confirm the banner and every restored answer, then Start fresh. Render the
   downloaded report and check the review list and the embedded JSON. Run the same on
   Linear Equations and Quadratics whenever the kit or the shell changes.
   The session that built the Functions sheet kept these as `test_sheet.js` and `test_kit.js`; they
   are short and easy to rewrite from this description.

5. **Language**: run the wording check from the `lcc-style-guide` skill on the built sheet and
   read every flag (mathematical uses such as "exactly one solution" are fine); zero em dashes.
6. **Series order**: run `python3 scripts/verify_series_order.py` (next and previous links, topic-name
   labels, no sheet numbers in the text, catalog titles and orders). It must report 0 failed.
7. **Links between sheets**: run `python3 scripts/verify_series_links.py` (anchors, badges, link lines and
   question tags; see "Links between sheets" above). It must report 0 failed. In the browser, check that no
   tag shows before a question is answered and that a link to `#rule-N` opens tab 1 with the card below the tab bar.

**On a machine with no Python or Node** (Torin's Mac, as of 2026-12-23): `/usr/bin/python3` and `/usr/bin/git` there are
placeholders that open an "install the command line developer tools" window on Torin's screen, so never call them. The
builders and checkers still run unchanged in Pyodide (Python and sympy inside a browser): serve the repo folder from a
small local server (the system Ruby has WEBrick), open a page that loads Pyodide in a browser tab, copy the repo files
into its file system, run the script, and copy the written files back. Check the setup first by rebuilding every sheet
from the published files and comparing byte for byte. One known difference: `ACT-Math-Polygons-Circles-and-Solids.html`
comes out with `"dir": 106.26020470831197` where the published file has `...196` (the last digit of one float), so keep
the published value. For git, use the copy inside GitHub Desktop
(`/Applications/GitHub Desktop.app/Contents/Resources/app/git/bin/git`), and leave commits and pushes to Torin.

## Publishing checklist

1. Add a `catalog.js` entry at the sheet's place in the work-through order: title "SAT Math N: Topic"
   with N its place in the order, a whole-number `order` (renumber the titles and orders of the
   sheets after it; ids and paths never change, and the entries sit in the file in the same order),
   `format: "Practice set"`, `difficulty: "Core"`, and `builds_on` = the earlier sheets the page
   leans on and links back to, plus any deep-dive prerequisite sheet. `builds_on` never names a later
   sheet, and it is not simply the sheet before (Triangles follows a statistics sheet and builds on
   Linear Equations). The site shows it as "Builds on" and "Leads to". No em dashes.
2. Run `python3 _build/check_catalog.py` (must report 0 problems),
   `python3 _build/build_search_index.py`, and `python3 _build/build_pages.py` (the
   subject pages render from the catalog).
3. Cross-link the series: point the next-topic line of the sheet BEFORE the new one at it
   (`NEXT_URL` and `NEXT_TITLE` in most builders; the line reads "Ready for the next topic? Continue the series with ... &#8594;" and is the last
   line of the exit card), give the new sheet its own next link, add the new sheet to `ORDER` in
   `scripts/verify_series_order.py`, rebuild both sheets, and run that script. Name every sheet by
   its topic in the links.
4. Commit builder + kit + sheets + catalog + search index + pages, or hand the files to
   Torin to commit; the live site updates about a minute after the push to `main`.

## Files

- `scripts/build_functions.py` - the complete worked example with the full figure
  renderer. Copy it for a new topic; it is the source of truth for the Functions sheet (fix content
  there and rebuild, never hand-edit the generated HTML).
- `scripts/build_quadratics.py` - the same for the Quadratics sheet.
- `scripts/verify_series_order.py` - 943 checks on the work-through order (standard library only): the next-topic chain, the previous-sheet lines, topic-name link labels in the SAT, Desmos and ACT sheets, no sheet numbers in visible text, the catalog titles, orders and `builds_on`, and the strategies sheet (its four anchors, its first-topic line, the labels of links to it, and its catalog group between the Desmos sheets and sheet 1). Its `ORDER` list is where the order is written down.
- `scripts/series_links.py` - the links between sheets, kept in one place: the tables (`DESMOS_RULES`, `STRATEGY_RULES`, `LINKS`, `QTAGS`, `TOTALS`), `apply()` and `strip()`, which every SAT builder calls, and the commands `linear` (put the layer on the hand-built Linear Equations page), `tables` (read the rule names, move names and question stems from the built pages again), `counts` and `strip IN OUT`. Standard library only.
- `scripts/verify_series_links.py` - 2,876 checks on that layer (standard library only): the tables against the approved totals and against `verify_series_order.py`, every page against a fresh `apply()`, every anchor, every link to an anchor, the name on every badge against the card it opens, the direction of every link line, the tags of every question, and where the tag line is drawn. `--sat DIR` reads the sheets from another folder and `-v` prints what each sheet carries.
- `scripts/build_triangles.py` - Triangles (source of truth; its built page is also the shell of the 12 ACT math builders in `_build/act-math/`), with the geometry figure renderer; `scripts/verify_triangles.py` - 90 answer-key recomputations for it (needs sympy).
- `scripts/build_special_right_triangles.py` - Special Right Triangles (source of truth); `scripts/verify_special_right_triangles.py` - 350 checks for it: every answer recomputed, every angle mark against the angle drawn, and the to-scale Skill Practice figures against their answers (needs sympy).
- `scripts/build_ratios.py`, `scripts/build_percentages.py`, `scripts/build_exponents.py` - Ratios, Percentages and Exponents (source of truth); `scripts/verify_ratios.py` (215 checks), `scripts/verify_percentages.py` (344) and `scripts/verify_exponents.py` (344) recompute their answer keys (need sympy; `verify_exponents.py` imports its builder, so keep the two together; since 2026-12-22 it also builds the page to a temporary file and compares the explanations of the added questions word for word).
- `scripts/build_similar_figures.py` and `scripts/build_circles.py` - Similar Figures and Circle Equations (source of truth); `scripts/verify_similar_figures.py` (508 checks, including figure labels against each question) and `scripts/verify_circles.py` (254) recompute their answer keys (need sympy; each imports its builder, so keep the pairs together).
- `scripts/build_polynomials.py` - Polynomials and Factoring (source of truth); `scripts/verify_polynomials.py` (1,920 checks; needs sympy; imports its builder) reads the questions back from the page text: every answer is recomputed, every printed equation is tested as an identity or for the values its question leads to, every loose formula in an explanation has to be traceable inside its own question, and a fingerprint table records each sentence as last checked. After editing a sentence, re-check its numbers and paste the output of `python3 verify_polynomials.py --fingerprints` over the table. Use this pair as the pattern for a new sheet's checker.
- `scripts/build_modeling.py` - Modeling and Scatterplots (source of truth). Its figures are Python dicts in `FIGS`, written to the page as data: `scatter()` and `mini()` build scatterplots with a grid, axis titles and a drawn line of best fit, and a `panels` figure puts small graphs in a row. Rules 1, 5, 6 and 7 carry the Desmos badge, and the four-model table stacks its rows on a phone (`STACK_CSS`). `scripts/verify_modeling.py` (2,079 checks; standard library only; imports its builder) types the givens again and recomputes every answer, accounts for every number printed in every piece of text (an exact list for each one, with counts for the worked solutions), tests every printed equation whose two sides can be evaluated, fits the data of each scatterplot by least squares and compares the result with the drawn line, reads the rule and move names it points to from the other sheets, and ends with fingerprints. After a reviewed change, paste the output of `python3 verify_modeling.py --fingerprints` between the `#@@FINGERPRINTS@@` and `#@@END@@` markers; `--audit` lists every problem and every equation it could not evaluate.
- `scripts/build_inequalities.py` - Inequalities and Absolute Value (source of truth). Its figures are Python calls: `plane()` draws a coordinate graph from the inequalities themselves (lines, parabolas, a vertical boundary; solid or dashed; the overlap shaded once, or each half-plane so that the overlap is the darker part) and `numline()` draws a number line with open or closed endpoints, shaded parts and distance brackets; both write plain data into `FIGS`. Rules 3 to 7 carry the Desmos badge (`dbadge(sheet, move)`, the same badge as `build_modeling.py`), and Rule 4 has a Load into Desmos button. Inside math, `nw()` writes a less-than or greater-than sign as an entity, so the page text never opens a tag by accident. `scripts/verify_inequalities.py` (3,607 checks; needs sympy; imports its builder) works in three layers: it recomputes every answer from givens typed again; it reads every equation and inequality printed on the page (chains, absolute values, "or" unions, statements said to be false) and tests each against tables typed in the checker, with the general rules listed word for word; and it ends with fingerprints of every piece of text. It also follows the operation words ("add $7$ to get", "Divide by $-2$") from one printed statement to the next, compares every rule, example, step and move a text names with a table typed in the checker, and checks that each Given line restates only numbers printed in its question or figure. It checks each figure against the inequalities typed in the checker (a point inside the shading, a point outside it, the marked points, solid or dashed boundaries, the labels and the description) and each Desmos badge against the move names printed on the Desmos sheets. After a reviewed change, run `python3 verify_inequalities.py --fingerprints` and paste the table over `FINGERPRINTS = {...}`; `VERIFY_NO_FINGERPRINTS=1` runs the first two layers alone.
- `scripts/build_radical_rational.py` - Radical and Rational Equations (source of truth). Its checker is `scripts/verify_radical_rational.py` (1,162 checks; needs sympy).
- `scripts/build_systems.py` - Systems of Equations (source of truth; place 2, added 2026-12-25). Its graphs are `plane()` calls drawn by the shell's `graphSVG`; `table()` writes a `cases` table that stacks on a phone; Rules 4 to 7 carry the Desmos badge; `SKILLS`, `MISTAKES`, `NEW_MISTAKES`, `DIFFICULTY` and `miss()` hold the skill and mistake tags, and `--tags` prints the tag file. Its checker is `scripts/verify_systems.py` (9,270 checks, and 28 more when the shared mistake list is at hand; needs sympy; imports its builder): every system is typed again and solved, every tagged wrong answer is recomputed from its mistake, every printed equation and every sentence about a coefficient, a slope, a multiplier or a point is tested, and so are the graphs, their labels, the Desmos lists, the answer positions, the answer lengths and the tag file (the ids of the mistake list are looked up in `mistakes.json` when the project files are at hand, or at the path in `LCC_MISTAKES`). `--list` prints every failure; after a change of wording, paste the fingerprints again (`--fingerprints`).
- `scripts/build_strategies.py` - SAT Math Strategies (source of truth; not a numbered topic sheet). The `STRATEGIES` table holds the four names and anchors, `strategy()` writes a card with its anchor, `mtable()` writes the small tables that line up matching parts, `jump()` writes a link to a card, and `HASH_JS` is the script that opens an anchor link on the right tab. Quick checks and Skill Practice items may be multiple choice. Its checker is `scripts/verify_strategies.py` (2,239 checks; needs sympy): every answer is solved again from the question as printed, every printed equation is tested, every formula that is not an equation has to be read by name or agree with another formula of its question (`--ground` lists the ones that do not), each question is checked to carry the strategy its solution names, and the rule and move names it quotes are read from the other built pages.
- `scripts/build_trigonometry.py` - Trigonometry (source of truth); `scripts/verify_trigonometry.py` (1,071 checks; needs sympy). Its Rule 5, "Degrees and radians", is the rule the radians box of the arcs sheet links to, and the arcs checker reads that rule's name from this builder.
- `scripts/build_arcs_sectors.py` - Arcs, Sectors and Angles (source of truth), with the radians box described above; `scripts/verify_arcs_sectors.py` (937 checks; needs sympy) also recomputes the box's conversions and its two practice questions.
- `scripts/build_probability.py` - Probability and Two-Way Tables (source of truth). Two-way tables come from the helper `tw()` (it adds the totals and can highlight a row, a column or a cell); a Skill Practice section can carry one shared table in `pre`; the Venn, rectangle and ring figures are plain SVG from `FIG_SPECS`; `prob(n, d)` writes the accepted typed answers. Rules 3 and 6 carry the Desmos badge. `scripts/verify_probability.py` (1,161 checks; needs sympy; imports its builder) reads the built page, checks that every table adds up, recomputes every answer from the numbers printed in its question, and compares the fingerprints. Run it after every build.
- `scripts/build_statistics1.py` - Center, Spread and Data Displays (source of truth). Its figures are dot plots, histograms and box plots drawn by `statSVG` from the Python dict `FIG_DATA`, and Rules 1 and 2 carry the Desmos badge. `scripts/verify_statistics1.py` (674 checks; standard library only; imports its builder) recomputes every answer from its own copy of the data, checks that every printed number can be derived from that data, and compares the numbers in each text field with a recorded fingerprint. After an intended content change run it with `--write-fingerprints`.
- `scripts/build_studies.py` - Studies and Margin of Error (source of truth; the last sheet, so it has no next-topic line). Most questions have word answers, so quick checks and Skill Practice items may be multiple choice (`"mc": True` with `opts` and `correct`). Its two figures are number lines drawn as plain SVG by `numline`. No rule carries a Desmos badge, and the z-value formula for a margin of error is left out on purpose. `scripts/verify_studies.py` (680 checks; standard library only; imports its builder) recomputes every numeric answer from the numbers printed in its question, holds its own key phrase for every word answer, tests every formula with an equals sign, lists every number that is printed only once in a unit, and ends with fingerprints (`--free` and `--fingerprints` print the two tables after a reviewed change).
- `scripts/build_area_volume.py` - Area and Volume (source of truth). Graph figures use the shell's `graphSVG`; the solids (box, cylinder, triangular prism, pyramid, cone, cube with a diagonal) are plain SVG written by Python helpers into the `SOLIDS` dict, with hidden edges dashed and the base (the "lid") tinted. Rule 1 carries two Desmos badges, Rule 5 links to Similar Figures instead of repeating it, and the two rules tables shrink on a phone. `scripts/verify_area_volume.py` (3,404 checks; needs sympy; imports its builder) recomputes every answer, tests the arithmetic of every printed equality, checks each printed number against its own question, keeps a list of the general formulas that were read (`--known`) and a fingerprint of each text field (`--fingerprints`). After an intended edit, regenerate both tables and rerun.
- `scripts/results_kit.py` - the autosave + tutor-report kit; patches the shell.
- `scripts/results_kit_generic.py` - the same kit for the verbal, Words in Context and Desmos sheets.
- `scripts/build_desmos1.py`, `scripts/build_desmos2.py`, `scripts/build_desmos3.py` - content for the three Desmos sheets (source of truth).
- `scripts/desmos3_source.json` - snapshot of the retired sheet's 26 practice and 15 timed questions; `scripts/verify_desmos3.py` - 217 answer-key recomputations for D3, including a comparison of every carried answer with that snapshot (needs sympy).
- `scripts/desmos_common.py` - their shared assembly on the shell; `scripts/desmos_voice.py` - the label table
  that converts the shell's older wording to the style guide's; `scripts/desmos_tools_tab.json` - snapshot of
  the Bluebook Tools tab source; `scripts/verify_desmos.py` - 205 answer-key recomputations (needs sympy).
