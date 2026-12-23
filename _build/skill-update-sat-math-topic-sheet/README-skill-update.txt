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
           (1,914 checks; needs sympy). The checker reads the questions back from the page: it recomputes every answer, tests
           every printed equation, traces every loose formula in an explanation, and keeps a fingerprint of each sentence.
           build_circles.py gained the forward link from SAT Math 8 to SAT Math 9. The grid in this builder takes a
           "nudge" for an axis number that a curve would cross. Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_polynomials.py to rebuild the sheet.
           build_modeling.py is the SAT Math 10 builder (2026-12-22: Modeling and Scatterplots), with verify_modeling.py
           (2,068 checks; standard library only). The number 10 is provisional, so no other sheet links forward to it yet. Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_modeling.py to rebuild the sheet.
           build_inequalities.py is the SAT Math 11 builder (2026-12-22: Inequalities and Absolute Value), with verify_inequalities.py
           (3,607 checks; needs sympy). The number 11 is provisional, so no other sheet links forward to it yet. Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_inequalities.py to rebuild the sheet.
           build_area_volume.py is the SAT Math 14 builder (2026-12-22: Area and Volume), with verify_area_volume.py
           (3,396 checks; needs sympy). The number 14 is provisional, so no other sheet links forward to it yet. Run
           python3 _build/skill-update-sat-math-topic-sheet/scripts/build_area_volume.py to rebuild the sheet.
           build_trigonometry.py is the SAT Math 13 builder (2026-12-23: Trigonometry), with verify_trigonometry.py
           (1,069 checks; needs sympy). The number 13 is provisional, so no other sheet links forward to it except 8B.
           build_arcs_sectors.py is the SAT Math 8B builder (2026-12-23: Arcs, Sectors and Angles), with verify_arcs_sectors.py
           (892 checks; needs sympy). 8B is a companion to SAT Math 8 (catalog order 24.5) and links to Rule 5 of the
           trigonometry sheet by file name, so rebuild 8B if that sheet is renamed. SAT Math 8 does not link to 8B yet.
           Its figure renderer adds shaded sectors, chord segments and thick arcs (sectors, csegs, carcs).
           build_radical_rational.py is the SAT Math 12 builder (2026-12-23: Radical and Rational Equations), with
           verify_radical_rational.py (1,156 checks in the library; needs sympy). The number 12 is provisional, so the sheet carries no
           previous or next link and no other sheet links forward to it. Its Desmos badges link to SAT Desmos 1 and 2.

SKILL.md   The skill file updated on 2026-11-12: adds the three Desmos sheets to the series table, notes that
           the older Desmos sheet is retired, points all wording at the lcc-style-guide skill, and adds a
           language step to verification. On 2026-11-18 it gained the SAT Math 4 row and a note on the geometry
           figure renderer. On 2026-11-22 it gained the SAT Math 4B row and a note on companion sheets. On 2026-11-23 it gained
           the SAT Math 5, 6 and 7 rows and a note on building sheets in parallel, then the 4C and 8 rows
           and the rule that new sheets carry no Khan Academy line. On 2026-12-22 it gained the SAT Math 9 row.

To move everything in, one Terminal line:

cd ~/Desktop/learning-curve-collective-resources && mv _build/skill-update-sat-math-topic-sheet/SKILL.md .claude/skills/sat-math-topic-sheet/SKILL.md && mv _build/skill-update-sat-math-topic-sheet/scripts/* .claude/skills/sat-math-topic-sheet/scripts/
