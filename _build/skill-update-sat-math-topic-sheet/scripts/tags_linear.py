"""Skill and mistake tags of SAT Math 1: Linear Equations, for sat_tags.py (python3 sat_tags.py tags_linear).

SAT Math 1 has no builder: the page itself is the shell the other topic sheets are built from. This file reads the
question data straight from the page and holds the TAGS table that a builder would hold. It changes nothing on the page.
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
while not os.path.exists(os.path.join(ROOT, 'catalog.js')):
    parent = os.path.dirname(ROOT)
    assert parent != ROOT, 'repo root with catalog.js not found above this script'
    ROOT = parent
OUT = ROOT + '/test-prep/sat/SAT-Math-1-Linear-Equations.html'
_page = open(OUT, encoding='utf-8').read()


def _data(name):
    m = re.search(r'^var %s = (.*);$' % name, _page, re.M)
    assert m, 'tags_linear: no "var %s = [...]" line on the page' % name
    return json.loads(m.group(1))


STEPS, FLUENCY, GAUNTLET, CHALLENGE, EXIT = (_data(n) for n in ('STEPS', 'FLUENCY', 'GAUNTLET', 'CHALLENGE', 'EXIT'))


# ---------------------------------------------------------------- SKILL AND MISTAKE TAGS
# Torin, 2026-12-25 and 12-26: every question carries a skill tag (an id of the SAT skills map, skill-map.json) and every
# wrong choice a mistake tag (an id of the shared mistake list, mistakes.json). The rules are in the tagging guide,
# https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7, and the format of this table is in sat_tags.py.
# This sheet was the pilot of the tagging test (2026-12-25): the practice, challenge and exit tags below are the
# reference run of that test (Fable, extra high effort), with the three mistakes the test added to the list; the Quick
# Checks were not in the test and were tagged by Opus on 2026-12-26.
TAG_SOURCE = 'sat-math-linear-equations'
TAG_TITLE = 'SAT Math 1: Linear Equations'
TAG_DATE = '2026-12-26'
TAG_DIFFICULTY = {
    'medium': 'Q2 Q3 Q4 Q6 Q8 F6 F7 F8 F10 F11 F12 F13 F15 X2',
    'hard': 'X3',
}
TAGS = {
    'Q1': 'slope-from-standard-form',
    'Q2': 'linear-function-from-two-values',
    'Q3': 'linear-function-from-two-values',
    'Q4': 'average-rate-of-change',
    'Q5': ('parallel-lines-same-slope', {'A': ('signs.moved-term', '4x moved across as 2y = 4x + 8, so the slope came out 2, not -2.'),
            'B': ('misread.missed-condition', 'Slope 1/2 is the perpendicular slope. The question asks for a parallel line.'),
            'D': ('formula.slope-run-over-rise', '-B/A = -2/4: the reciprocal of the slope.')}),
    'Q6': 'system-find-constant-no-solution',
    'Q7': 'distance-formula',
    'Q8': 'area-from-coordinates',
    'Q9': 'reflect-point-or-line',
    'F1': 'slope-from-standard-form',
    'F2': 'find-y-intercept',
    'F3': 'find-x-intercept',
    'F4': ('line-from-slope-and-point', {'A': ('signs.moved-term', '-1 = 2(3) + b worked as b = 6 - 1 = 5. Swapping the coordinates gives the same line: 3 = 2(-1) + b.', 'alt:concept.input-output-swapped'),
            'B': ('setup.point-value-as-start', "The point's y-coordinate, -1, was used as b without substituting x = 3."),
            'C': ('misread.missed-condition', 'This line does pass through (3, -1), since -2(3) + 5 = -1, but its slope is -2. The point was checked and the slope was not.', 'alt:signs')}),
    'F5': 'slope-from-two-points',
    'F6': 'linear-function-from-two-values',
    'F7': 'linear-function-from-two-values',
    'F8': 'linear-function-from-two-values',
    'F9': 'linear-function-change-in-output',
    'F10': 'average-rate-of-change',
    'F11': ('line-through-point-parallel-perpendicular', {'A': ('misread.missed-condition', 'The given line itself. The slope was kept and so was the intercept, so the point (6, 0) was never used. A line with the same slope and the same intercept is the same line, not a parallel one.', 'alt:concept.same-slope-not-checked'),
            'C': ('concept', 'The perpendicular line through (6, 0): slope 3/2, the negative reciprocal, where a parallel line keeps -2/3.', 'alt:misread.missed-condition'),
            'D': ('signs.distribute-negative', '-(2/3)(x - 6) written as -(2/3)x - 4: the negative did not reach the -6. Also 0 = -4 + b worked as b = -4.', 'alt:signs.moved-term')}),
    'F12': 'perpendicular-lines-negative-reciprocal',
    'F13': 'system-find-constant-no-solution',
    'F14': ('system-solution-count-from-equations', {'A': ('concept.same-slope-not-checked', 'Both lines have slope 2, so they were called parallel. The constants match too (6 is twice 3), so this is one line.', 'alt:concept.no-solution-all-solutions-swapped'),
            'B': ('concept.number-for-special-case', 'Two equations in two unknowns taken to give one point. Doubling the first equation gives the second, so the variable terms cancel to 0 = 0.'),
            'D': ('concept.two-solutions-for-two-lines', 'Two lines cannot meet at exactly two points. Often chosen by counting x and y, or the two equations, as two solutions.')}),
    'F15': 'system-find-constant-infinite-solutions',
    'F16': 'system-solve-substitution',
    'P1': ('linear-function-from-table', {'A': ('signs.slope-subtraction-order', 'Right intercept, slope +3. (4 - 1)/(1 - 0) = 3: the outputs were subtracted in one order and the inputs in the other, so the fall of 3 for each step became a rise.'),
            'B': ('setup.rate-and-start-swapped', 'The 3 and the 4 changed places: the starting value 4 multiplies x and the step 3 stands alone.'),
            'C': ('signs', 'Right slope, intercept -4. The table gives f(0) = 4.')}),
    'P2': 'line-from-slope-and-point',
    'P3': ('linear-model-interpret-slope', {'A': ('setup.rate-and-start-swapped', 'The starting temperature is the 12. The number that multiplies m was read as the starting value.', 'alt:misread.other-quantity'),
            'C': ('concept.input-output-swapped', 'Rate reversed: minutes per degree, where 0.4 is degrees per minute. One degree takes 1/0.4 = 2.5 minutes.'),
            'D': ('misread.amount-for-change', 'An amount where 0.4 is a change. After 1 minute the temperature is 0.4(1) + 12 = 12.4.')}),
    'P4': 'linear-function-from-two-values',
    'P5': ('average-rate-of-change', {'A': ('misread', 'The rates are 0.3, 0.6, 0.9, 0.6. This interval has the least rate. It also has the largest percent growth (2 to 5), which is a different question.'),
            'B': ('data.other-row-or-column', 'The largest gain, 9 inches, belongs to 20 to 30. Here it was matched to the interval one column to the left.'),
            'D': ('formula.average-rate-of-change', 'The interval with the tallest heights, 20 and 26. The outputs were compared, not the change between them, which is 6 inches.', 'alt:misread.amount-for-change')}),
    'P6': ('line-through-point-parallel-perpendicular', {'B': ('misread.missed-condition', 'Slope -2 is the slope of the given line, so this is the parallel line through the point. The perpendicular step was left out.', 'alt:concept'),
            'C': ('signs.read-off-form', 'Right slope, but the coordinates went in with their own signs: (x - 2) and (y + 5) describe the point (2, -5).'),
            'D': ('formula.perpendicular-slope-half', 'The slope -2 was flipped to -1/2 and not negated.')}),
    'P7': 'linear-function-from-two-values',
    'P8': 'system-find-constant-no-solution',
    'P9': ('system-find-constant-infinite-solutions', {'A': ('procedure.not-every-term', 'a = 3 is right, but b = 3 was copied from the first equation and not scaled by 5/3: 3 + 3 = 6.', 'alt:misread.missed-condition'),
            'B': ('procedure.not-every-term', 'b = 5 is right, but a = 5 was copied from the second equation and not scaled: 5 + 5 = 10.', 'alt:misread.missed-condition'),
            'C': ('misread.other-quantity', 'a = 3 and b = 5 are right, then multiplied: 15 is ab, and the question asks for a + b.')}),
    'P10': ('line-from-two-points', {'A': ('procedure.not-every-term', 'a = -(3/2)a + 6 multiplied by 2 as 2a = -3a + 6: the 6 was not doubled, so 5a = 6.'),
            'B': ('data', 'An estimate from the figure: the point with equal coordinates looks close to 2.5. The exact value is 2.4.'),
            'D': ('procedure.not-every-term', 'a = -(3/2)a + 6 multiplied by 2 as a = -3a + 12: the left side was not doubled, so 4a = 12.')}),
    'C1': 'slope-from-two-points',
    'C2': ('area-from-coordinates', {'A': ('formula.slope-run-over-rise', 'The base of 8 is right, then run over rise: -8/6.'),
            'C': ('setup', 'The area, 24, was used as the x-intercept: -6/24. The base comes from 24 = (1/2)(base)(6).'),
            'D': ('procedure.multiply-divide-reversed', '24/6 = 4, then halved to a base of 2, where undoing the one half doubles it: -6/2 = -3.')}),
    'C2a': 'area-from-coordinates',
    'C2b': 'area-from-coordinates',
    'C2c': 'area-from-coordinates',
    'C3': ('reflect-point-or-line', {'A': ('concept', 'Only the constant changed sign, which is the same as replacing both x and y with their opposites: the reflection through the origin. It moves the x-intercept (5, 0).'),
            'B': ('concept', 'x was replaced with -x: the reflection across the y-axis. Across the x-axis, y changes sign.'),
            'D': ('concept.input-output-swapped', 'The coefficients 4 and 5 changed places, the swap move that belongs to y = x. No sign changed.')}),
    'C4': 'transformed-function-equation',
    'C5': 'line-through-point-parallel-perpendicular',
    'C6': ('slope-from-two-points', {'B': ('misread.other-quantity', '10 is c, the x-intercept. The question asks for d.'),
            'C': ('misread.missed-condition', 'c = d = 8 fits c + d = 16 and leaves out the slope, which gives d/c = 3/5.'),
            'D': ('setup.part-to-part-as-fraction', '(3/5)(16) = 48/5: d/c = 3/5 compares d with c, and it was read as d being 3/5 of the total.')}),
    'C6a': 'slope-from-two-points',
    'C6b': 'find-x-intercept',
    'C6c': 'line-from-two-points',
    'X1': ('slope-from-standard-form', {'A': ('signs', 'Size right, sign off. 3x moved across as 5y = 3x + 10, or A/B used without the minus.'),
            'B': ('formula.slope-from-standard-form', 'The coefficient of x read as the slope before solving for y.'),
            'C': ('formula.slope-run-over-rise', '-B/A: the reciprocal of the slope.')}),
    'X2': ('linear-function-from-two-values', {'A': ('misread.stopped-early', '3 is the slope, a value on the way to f(0).'),
            'C': ('setup.point-value-as-start', 'f(1) = 5 was given as the value at 0.'),
            'D': ('signs.moved-term', '5 = 3(1) + b worked as b = 5 + 3, or one step up from f(1) where the step to 0 goes down. 8 is f(2).')}),
    'X3': ('system-find-constant-no-solution', {'A': ('concept.same-slope-not-checked', 'k = 10 doubles the whole first equation, so the two equations are one line: infinitely many solutions.', 'alt:concept.no-solution-all-solutions-swapped'),
            'B': ('misread.missed-condition', 'k = 5 does give no solution, but so does every value other than 10. The question asks what must be true.', 'alt:tool.stopped-at-first-match'),
            'D': ('misread.missed-condition', "k = -10 does give no solution, but it is one value of many. 'Not 10' was taken to mean the opposite of 10.", 'alt:concept')}),
}
