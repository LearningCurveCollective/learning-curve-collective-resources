Files waiting to move into .claude/skills/sat-math-topic-sheet (the remote tools cannot write into .claude).

scripts/   Builder files for the SAT Desmos series and the SAT Math topic sheets. They already work from here: run
             python3 _build/skill-update-sat-math-topic-sheet/scripts/build_desmos1.py
             python3 _build/skill-update-sat-math-topic-sheet/scripts/build_desmos2.py
             python3 _build/skill-update-sat-math-topic-sheet/scripts/build_desmos3.py
           to rebuild the three SAT Desmos sheets in test-prep/sat/.
           desmos_common.py (shared assembly on the SAT Math 1 shell, including the drills-only layout used by
           SAT Desmos 3), desmos_voice.py (the LCC voice table for shell, results-kit and Bluebook Tools copy),
           build_desmos1.py, build_desmos2.py and build_desmos3.py (content), desmos_tools_tab.json (snapshot of
           the Bluebook Tools tab source), desmos3_source.json (snapshot of the retired sheet's practice and
           timed questions), verify_desmos.py (193 answer-key recomputations for sheets 1 and 2) and
           verify_desmos3.py (216 for sheet 3); both need sympy.
           build_quadratics.py and build_functions.py are the SAT Math 2 and SAT Math 3 builders, updated on
           2026-11-12: the Desmos link now goes to SAT Desmos 1 (the shell, SAT Math 1, was changed to match),
           and SAT Math 3 gained a forward link to SAT Desmos 2. They replace the copies already in the skill.

           build_triangles.py is the SAT Math 4 builder (2026-11-18), with verify_triangles.py (90 answer-key
           recomputations; needs sympy). build_functions.py gained the forward link from SAT Math 3 to SAT Math 4.
           Run python3 _build/skill-update-sat-math-topic-sheet/scripts/build_triangles.py to rebuild the sheet.

           build_special_right_triangles.py is the SAT Math 4B builder (2026-11-22), with
           verify_special_right_triangles.py (350 checks; needs sympy). build_triangles.py gained the link from
           sheet 4's Rule 4 note to sheet 4B. Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_special_right_triangles.py to rebuild it.

           build_ratios.py, build_percentages.py and build_exponents.py are the SAT Math 5, 6 and 7 builders (2026-11-23), with
           verify_ratios.py (215 checks), verify_percentages.py (344) and verify_exponents.py (217); all need sympy.
           build_triangles.py gained the forward link from SAT Math 4 to SAT Math 5. Run each build_*.py to rebuild its sheet.
           2026-12-22: build_exponents.py gained Rule 7 (half-life, doubling time, population growth, compound interest); the old
           Rule 7 is now Rule 8. The sheet has 8 steps, 34 skill practice items, 12 practice and 8 challenge questions, and
           verify_exponents.py now runs 344 checks. Saved answers for this sheet moved to a new browser key (":progress2"),
           because answers are stored by position and the question lists changed length.

           build_similar_figures.py and build_circles.py are the SAT Math 4C and SAT Math 8 builders (2026-11-23), with
           verify_similar_figures.py (508 checks) and verify_circles.py (254); both need sympy. build_exponents.py gained the forward
           link from SAT Math 7 to SAT Math 8, and build_triangles.py two links from SAT Math 4 to SAT Math 4C. The Khan Academy line
           was removed from the SAT Math 5, 6 and 7 builders the same day.

           build_probability.py is the SAT Math 15 builder (2026-12-23: Probability and Two-Way Tables), with verify_probability.py.
           build_statistics1.py is the SAT Math 16 builder (2026-12-22: Center, Spread and Data Displays), with verify_statistics1.py.
           build_studies.py is the SAT Math 17 builder (2026-12-22: Studies and Margin of Error), with verify_studies.py.
           build_polynomials.py is the SAT Math 9 builder (2026-12-22: Polynomials and Factoring), with verify_polynomials.py
           (1,920 checks; needs sympy). The checker reads the questions back from the page: it recomputes every answer, tests
           every printed equation, traces every loose formula in an explanation, and keeps a fingerprint of each sentence.
           build_circles.py gained the forward link from SAT Math 8 to SAT Math 9. The grid in this builder takes a
           "nudge" for an axis number that a curve would cross. Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_polynomials.py to rebuild the sheet.
           build_modeling.py is the SAT Math 10 builder (2026-12-22: Modeling and Scatterplots), with verify_modeling.py
           (2,079 checks; standard library only). Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_modeling.py to rebuild the sheet.
           build_inequalities.py is the SAT Math 11 builder (2026-12-22: Inequalities and Absolute Value), with verify_inequalities.py
           (3,607 checks; needs sympy). Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_inequalities.py to rebuild the sheet.
           build_area_volume.py is the SAT Math 14 builder (2026-12-22: Area and Volume), with verify_area_volume.py
           (3,398 checks; needs sympy). Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_area_volume.py to rebuild the sheet.
           build_trigonometry.py is the SAT Math 13 builder (2026-12-23: Trigonometry), with verify_trigonometry.py
           (1,071 checks; needs sympy).
           build_arcs_sectors.py is the SAT Math 8B builder (2026-12-23: Arcs, Sectors and Angles), with verify_arcs_sectors.py
           (937 checks; needs sympy). It links to Rule 5 of the trigonometry sheet by file name, so rebuild it if that
           sheet is renamed.
           Its figure renderer adds shaded sectors, chord segments and thick arcs (sectors, csegs, carcs).
           build_radical_rational.py is the SAT Math 12 builder (2026-12-23: Radical and Rational Equations), with
           verify_radical_rational.py (1,162 checks in the library; needs sympy). Its Desmos badges link to SAT Desmos 1 and 2.
           build_strategies.py is the SAT Math Strategies builder (2026-12-23: four strategies that work across topics), with
           verify_strategies.py (2,239 checks; needs sympy). The sheet is not one of the 20 topics and has no number.

           2026-12-23, the work-through order: the 20 topic sheets were put in the order Torin approved, and the library now
           shows them as SAT Math 1 to 20 with no letter sheets. File names did not change, so the sheet numbers in the notes
           above are the old ones and match the file names. Every builder was updated: links name the topic instead of a
           number, sheets 1 to 19 end with a next-topic link to the new neighbor, and the three previous-sheet lines
           point to the new neighbors. build_arcs_sectors.py gained a "Radians in brief" box before Rule 1 and two conversion
           questions at the end of Skill Practice section A. build_trigonometry.py gained an exit link to Similar Figures. The
           checkers were updated to match, and the 12 ACT math sheets were rebuilt (their links now read "SAT Math: Topic").
           verify_series_order.py is new: 637 checks on the order, standard library only. The order is written down in
           SKILL.md and in ORDER in that script.

           2026-12-23, the strategies sheet: SAT-Math-Strategies.html is new. It sits in the catalog in its own group,
           "Strategies", between the Desmos sheets and SAT Math 1, and each of its four strategy cards has an anchor that other
           sheets may link to (#pick-a-number, #match-the-pattern, #parameters-and-variables, #use-the-answer-choices).
           verify_series_order.py now also checks that sheet and the labels of links to it (674 checks). No other sheet was
           changed: the links from the topic sheets to the strategies are a separate pass.

           2026-12-23, the links between sheets: series_links.py is new. It holds the anchors on every rule and Desmos move,
           36 more Desmos badges and 21 strategy badges on rules, 40 "Builds on" and "More on this" lines between topic
           sheets, and the question tags (92 Desmos, 64 strategy) that show under a solution once a question is answered.
           Every SAT builder and desmos_common.py now call series_links.strip() on the shell and series_links.apply() before
           writing, and the 12 ACT builders strip the Triangles shell, so the ACT sheets did not change. The Linear Equations
           page takes the layer from "python3 series_links.py linear". verify_series_links.py is new (2,682 checks, standard
           library only), and verify_series_order.py now runs 897 checks, because there are more links to read. The seven
           checkers that read a built page strip the layer first. build_area_volume.py: the check of practice question 11
           now uses r = 2 (with r = 1 two of the choices gave the same value), and verify_area_volume.py runs 3,404 checks.

           2026-12-24, two changes to the links between sheets, both in series_links.py. The line of question tags now
           reads "Methods to solve this question:" (Torin's wording). Two Desmos badges came off rules where Desmos only
           does the arithmetic (Rule 3 of Triangles and Rule 3 of Special Right Triangles), which leaves 34 from the layer,
           and verify_series_links.py now runs 2,670 checks.
           The same day, by hand on the Linear Equations page (it has no builder): the point-splitting formula came out
           of Rule 6, because Torin finds it too niche for the SAT. Three pieces went: the formula row, Example C and one
           sentence of the Rule 6 worked example. No question changed, and every builder that reads the page as its shell
           still rebuilds its own page byte for byte.

           2026-12-25, a new topic sheet: build_systems.py builds SAT-Math-Systems-of-Equations.html (Systems of
           Equations; 8 rules, 83 questions, 9 graphs), with verify_systems.py (9,270 checks; needs sympy; imports its
           builder). It sits at place 2 of the work-through order, right after Linear Equations, so the 19 later sheets
           moved down one in the catalog (titles "SAT Math 3" to "SAT Math 21", orders 17 to 35). Torin has not yet
           reviewed the placement. No file was renamed. It is the first sheet with skill and mistake tags: every question
           names a skill of the SAT skills map, every wrong choice names a mistake of the shared mistake list, a tagged
           wrong answer shows a "What to check" note, and the tutor report lists the mistakes to review. "python3
           build_systems.py --tags" prints the tag file in the format of the tagging guide; the filed copy is
           tags/sat-math-systems-of-equations.json in the project files of the diagnostic platform, and it passes
           check_tags.py as clean. series_links.py gained the sheet's rows (TOTALS: 23 strategy badges, 43 link lines, 102 Desmos tags and
           71 strategy tags; the layer still adds 34 Desmos badges). verify_series_links.py now runs 2,876 checks and
           verify_series_order.py 943. By hand on the Linear Equations page (it has no builder): its exit card now
           continues to Systems of Equations, and "python3 series_links.py linear" put the new link line under its Rule 5.
           Every other builder still rebuilds its own page byte for byte.

SKILL.md   The skill file updated on 2026-11-12: adds the three Desmos sheets to the series table, notes that
           the older Desmos sheet is retired, points all wording at the lcc-style-guide skill, and adds a
           language step to verification. On 2026-11-18 it gained the SAT Math 4 row and a note on the geometry
           figure renderer. On 2026-11-22 it gained the SAT Math 4B row and a note on companion sheets. On 2026-11-23 it gained
           the SAT Math 5, 6 and 7 rows and a note on building sheets in parallel, then the 4C and 8 rows
           and the rule that new sheets carry no Khan Academy line. On 2026-12-22 it gained the SAT Math 9 row. On 2026-12-23 its
           series table was renumbered into the work-through order, and it gained the rules for that order (file names stay,
           the number shows only in the catalog title, links name the topic), the radians box of the arcs sheet, the catalog
           rules for builds_on, and a note on running the scripts on a machine with no Python. The same day it gained the
           row and the rules for the strategies sheet (its anchors and how other sheets label a link to it), and then the
           section "Links between sheets" with the rules for series_links.py.
           On 2026-12-25 it gained the Systems of Equations row at place 2 (the rows after it renumbered 3 to 21), the new
           counts for the links between sheets, and the section "Skill and mistake tags".

To move everything in, one Terminal line:

cd ~/Desktop/learning-curve-collective-resources && mv _build/skill-update-sat-math-topic-sheet/SKILL.md .claude/skills/sat-math-topic-sheet/SKILL.md && mv _build/skill-update-sat-math-topic-sheet/scripts/* .claude/skills/sat-math-topic-sheet/scripts/

2026-12-26: three skills the skills map listed with no sheet were added to sheets that already exist (Torin: "a line or two in
some sheet somewhere"). build_modeling.py: Rule 1 gained the row "an equation from a word problem" and Example E, and Skill
Practice gained section H (3 questions); verify_modeling.py now runs 2,139 checks. build_triangles.py: a short unstarred Rule 8,
Congruent triangles, and Skill Practice section E (4 questions); verify_triangles.py now runs 110 checks, and the new ones read
the builder. build_trigonometry.py: Rule 2 gained the row "to find an angle" and Example E (inverse sine), and Skill Practice
gained section F (3 questions); verify_trigonometry.py now runs 1,108 checks and evaluates inverse ratios. Each new section
sits at the end of its Skill Practice list, so saved answers keep their places. series_links.py lists Rule 8 of Triangles, and
verify_series_links.py expects 142 rule anchors. Triangles is the shell of the ACT Math sheets: its tab 2 intro sentence was
left as it was, because the ACT builders carry it over, and all 13 ACT Math sheets rebuild to the same bytes.
