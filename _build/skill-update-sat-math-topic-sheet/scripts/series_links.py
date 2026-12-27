#!/usr/bin/env python3
"""
series_links.py: the links between the SAT Math sheets, kept in one place.

Every topic builder ends with  html = series_links.apply(html, '<file name>')  and starts with
html = series_links.strip(html)  on the shell it reads. apply() adds one layer to a finished page:

  1. an anchor on every rule card (id="rule-3") and on every Desmos move card (id="move-3"), plus the
     script that scrolls to an anchor once the math is typeset (the same goToHash the strategies sheet uses)
  2. Desmos badges beside rule names (DESMOS_RULES): the green pill that opens the matching move
  3. strategy badges beside rule names (STRATEGY_RULES): the copper pill that opens the strategy in
     SAT Math Strategies
  4. one "Builds on:" or "More on this:" line at the end of a rule card (LINKS), naming a rule on another
     topic sheet. "Builds on" points to an earlier sheet in the work-through order, "More on this" to a later one
  5. question tags (QTAGS): the Desmos move or the strategy that fits a practice or challenge question,
     shown under its solution, so only after the student has answered
  6. a key for the two badges in the legend, and one line on the exit card that points to SAT Math Strategies
  7. the anchor on links the pages already had ("Rule 3 of Linear Equations" opens at #rule-3)

Nothing here adds, moves or renumbers a question: saved answers are stored by position.

strip() takes the layer off again and returns the page exactly as the builder made it. That is what lets
SAT-Math-1-Linear-Equations.html (built by hand, and the shell every builder reads) carry the layer: the
builders strip the shell first, and so do the ACT math builders, which read the built Triangles page.
The checkers that read a built page strip it too, so their own checks see the page they always saw;
verify_series_links.py checks this layer.

    python3 series_links.py linear          # put the layer on the Linear Equations page, in place
    python3 series_links.py strip IN OUT    # write a copy of a page without the layer
    python3 series_links.py counts          # print the totals
    python3 series_links.py tables          # read the rule names, move names and question stems from the built
                                            # pages again and write them into this file (after a rename)

To change what is tagged, edit the tables below and rebuild every sheet. The rule names, move names and
question stems under "generated tables" are there so that a renamed rule or a moved question stops the
build with a message instead of leaving a tag on the wrong card. After a rename that is meant, read every
tag of that card again, then run the tables command and rebuild.
"""
import json
import os
import re
import sys

SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/test-prep/sat/'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

# The work-through order (the same list as verify_series_order.py; verify_series_links.py compares the two).
ORDER = [
    ('SAT-Math-1-Linear-Equations', 'Linear Equations'),
    ('SAT-Math-Systems-of-Equations', 'Systems of Equations'),
    ('SAT-Math-2-Quadratics', 'Quadratics'),
    ('SAT-Math-3-Functions', 'Functions'),
    ('SAT-Math-5-Ratios-Rates-Proportions', 'Ratios, Rates and Proportions'),
    ('SAT-Math-6-Percentages', 'Percentages'),
    ('SAT-Math-7-Exponents-and-Exponential-Models', 'Exponents and Exponential Models'),
    ('SAT-Math-10-Modeling-and-Scatterplots', 'Modeling and Scatterplots'),
    ('SAT-Math-11-Inequalities-and-Absolute-Value', 'Inequalities and Absolute Value'),
    ('SAT-Math-9-Polynomials-and-Factoring', 'Polynomials and Factoring'),
    ('SAT-Math-16-Center-Spread-and-Data-Displays', 'Center, Spread and Data Displays'),
    ('SAT-Math-4-Triangles', 'Triangles'),
    ('SAT-Math-4B-Special-Right-Triangles', 'Special Right Triangles'),
    ('SAT-Math-8-Circle-Equations', 'Circle Equations'),
    ('SAT-Math-8B-Arcs-Sectors-and-Angles', 'Arcs, Sectors and Angles'),
    ('SAT-Math-4C-Similar-Figures', 'Similar Figures'),
    ('SAT-Math-13-Trigonometry', 'Trigonometry'),
    ('SAT-Math-14-Area-and-Volume', 'Area and Volume'),
    ('SAT-Math-15-Probability-and-Two-Way-Tables', 'Probability and Two-Way Tables'),
    ('SAT-Math-12-Radical-and-Rational-Equations', 'Radical and Rational Equations'),
    ('SAT-Math-17-Studies-and-Margin-of-Error', 'Studies and Margin of Error'),
]
TOPIC = dict(ORDER)
POS = {f: i for i, (f, _) in enumerate(ORDER)}
(LIN, SYS, QUAD, FUNC, RAT, PCT, EXP, MOD, INEQ, POLY, STAT, TRI, SRT, CIRC, ARC, SIM, TRIG, AREA, PROB, RAD, STUD) = [f for f, _ in ORDER]

DESMOS = {'1': ('SAT-Desmos-1-Core-Moves', 'SAT Desmos 1: Core Moves'), '2': ('SAT-Desmos-2-Next-Steps', 'SAT Desmos 2: Next Steps')}
DESMOS_FILES = [DESMOS['1'][0], DESMOS['2'][0]]
STRATEGY_SHEET = 'SAT-Math-Strategies'
NO_LAYER = ['SAT-Desmos-3-Mixed-Practice']          # built on the same shell, takes no layer: its drills name their moves in their own way
STRATEGY_TITLE = 'SAT Math Strategies'
# code: (the name a link uses, the anchor on the strategies sheet). verify_series_order.py holds the same four.
STRATEGIES = {
    'pick': ('Pick a number', 'pick-a-number'),
    'match': ('Match the pattern', 'match-the-pattern'),
    'point': ('Run a point through', 'parameters-and-variables'),
    'choices': ('Use the answer choices', 'use-the-answer-choices'),
}

# ---------------------------------------------------------------- what is tagged
# A Desmos code is d<sheet>.<move>: d1.3 is Move 3 of SAT Desmos 1. d1.8p is the card "Move 8 with percents".

# Desmos badges this layer adds beside a rule name. (Seven builders print their own badges with dbadge();
# those stay where they are.) The key is the rule number, or the tag of a side card.
# A rule where Desmos only does the arithmetic takes no badge: on 2026-12-24 Torin asked why the Pythagorean theorem
# carried one, and the badges on Rule 3 of Triangles and Rule 3 of Special Right Triangles (both d1.1) came off.
DESMOS_RULES = {
    LIN: {'1': ['d1.2'], '2': ['d2.1'], '5': ['d1.4', 'd1.5'], '7': ['d1.3']},
    QUAD: {'1': ['d2.4'], '2': ['d1.2'], '3': ['d1.2'], '4': ['d1.4', 'd2.5'], '5': ['d1.3', 'd1.5'], '7': ['d1.6']},
    FUNC: {'1': ['d1.6'], '2': ['d1.1'], '3': ['d1.6'], '4': ['d2.4'], '5': ['d1.6'], '6': ['d1.2']},
    RAT: {'6': ['d1.3']},
    PCT: {'1': ['d1.8p'], '3': ['d1.8p']},
    EXP: {'1': ['d1.6'], '4': ['d1.3'], '6': ['d2.1'], '8': ['d1.5']},
    POLY: {'1': ['d1.6'], '3': ['d2.4'], '5': ['d1.2'], '6': ['d1.6']},
    STAT: {'4': ['d2.7']},
    SRT: {'7': ['d2.8']},
    CIRC: {'2 with Desmos': ['d1.2', 'd2.6']},
}

# Strategy badges beside a rule name: rule number -> strategy code.
STRATEGY_RULES = {
    LIN: {'2': 'point', '5': 'match'},
    SYS: {'7': 'match', '8': 'point'},
    QUAD: {'1': 'match'},
    FUNC: {'1': 'point', '4': 'match'},
    RAT: {'4': 'pick'},
    PCT: {'4': 'pick', '6': 'pick'},
    EXP: {'7': 'choices', '8': 'point'},
    MOD: {'7': 'point'},
    INEQ: {'4': 'choices'},
    POLY: {'1': 'pick', '3': 'match', '4': 'point'},
    CIRC: {'1': 'match', '4': 'point'},
    AREA: {'5': 'pick'},
    PROB: {'5': 'pick'},
    RAD: {'1': 'choices', '2': 'pick'},
}

# One line at the end of a rule card: rule -> (target sheet, rule or rules on it, the words after the link).
# The line reads "Builds on:" when the target is earlier in the order and "More on this:" when it is later.
LINKS = {
    LIN: {'3': (MOD, [1], 'slope and intercept in a real situation'),
          '5': (SYS, [6, 7], 'the three cases, and a constant that sets the number of solutions'),
          '6': (CIRC, [4], 'where the distance formula gives a radius'),
          '7': (AREA, [1], 'areas from any graph')},
    SYS: {'4': (LIN, [1], 'the forms of a line'),
          '6': (LIN, [5], 'the short version of this rule')},
    QUAD: {'2': (POLY, [1], 'factoring in order'),
           '5': (LIN, [5], 'how many solutions a system has'),
           '7': (FUNC, [5], 'the same shifts for any graph')},
    FUNC: {'2': (RAD, [4], 'undefined values and asymptotes'),
           '4': (POLY, [3], 'identical equations with products and higher powers'),
           '5': (QUAD, [7], 'shifting a parabola')},
    RAT: {'2': (SIM, [1], 'proportions between matching sides'),
          '5': (MOD, [3], 'inverse variation as a model'),
          '6': (RAD, [3], 'solving an equation with $x$ in a denominator')},
    EXP: {'3': (RAD, [1], 'equations with a square root'),
          '6': (MOD, [4], 'linear or exponential'),
          '8': (LIN, [3], 'average rate of change as a slope')},
    MOD: {'5': (STUD, [5], 'when a study can show cause and effect')},
    INEQ: {'3': (LIN, [1], 'the forms of the boundary line'),
           '7': (QUAD, [3], 'the vertex of a parabola')},
    POLY: {'5': (QUAD, [1], 'where factored form shows the roots')},
    TRI: {'1': (SIM, [2], 'parallel lines make similar triangles'),
          '3': (LIN, [6], 'where the distance formula is this theorem on a graph')},
    SRT: {'7': (TRIG, [1], 'sine, cosine and tangent from the start')},
    CIRC: {'3': (ARC, [2, 3], 'a part of the circumference and a part of the area'),
           '4': (LIN, [6], 'midpoint and distance')},
    ARC: {'4': (TRI, [3], 'for the right triangle that a tangent makes'),
          '6': (TRI, [3], 'for the hypotenuse')},
    SIM: {'1': (RAT, [2], 'setting up a proportion'),
          '3': (TRIG, [4], 'where similar triangles have the same sine, cosine and tangent'),
          '6': (AREA, [5], 'scale factors for solids')},
    TRIG: {'4': (SIM, [1], 'matching sides and the scale factor'),
           '5': (ARC, [2], 'arc length in radians'),
           '6': (TRI, [3], 'the Pythagorean theorem')},
    AREA: {'1': (LIN, [7], 'area enclosed by lines'),
           '3': (TRI, [3], 'for a slant height')},
    PROB: {'7': (SIM, [5], 'for regions such as a ring')},
    RAD: {'1': (QUAD, [2], 'since the squared equation is usually a quadratic'),
          '2': (POLY, [1], 'for factoring the top and the bottom'),
          '3': (RAT, [6], 'where combined work leads to these equations'),
          '5': (STAT, [1], 'mean and median')},
    STUD: {'5': (MOD, [5], 'where a scatterplot shows an association')},
}

# Question tags: P3 is practice question 3 (GAUNTLET), C2 is challenge question 2 (CHALLENGE), counted from 1.
# The value lists the codes, the Desmos move first. Every question with a Load into Desmos button names its move.
# >>> question tags (this block is plain JSON so the table generator can read it)
QTAGS = {
    "SAT-Math-1-Linear-Equations": {"P1": "d2.1 choices", "P2": "d1.5 point", "P4": "d2.1", "P6": "d1.6", "P7": "d2.1", "P8": "d1.5 match", "P9": "d1.5 match", "P10": "d1.3", "C1": "d1.5 pick", "C2": "d1.5", "C3": "d1.6", "C4": "d1.2", "C5": "d1.2", "C6": "d1.5"},
    "SAT-Math-Systems-of-Equations": {"P1": "d1.3", "P2": "d1.3", "P4": "d1.4", "P5": "d1.3", "P7": "d1.3 choices", "P8": "d1.3", "P9": "d1.5 match", "P11": "match", "P12": "point", "C1": "d1.3", "C2": "d1.5 match", "C3": "d1.3", "C5": "match", "C6": "point"},
    "SAT-Math-2-Quadratics": {"P1": "d1.2", "P2": "d1.2", "P3": "d1.2", "P4": "d1.2", "P5": "d1.3", "P6": "d1.4", "P7": "d2.1", "P8": "d1.5 point", "P9": "d1.4", "P10": "d2.5", "C1": "d1.3", "C2": "d1.3", "C3": "pick", "C4": "pick", "C5": "d1.5", "C7": "d2.1 point"},
    "SAT-Math-3-Functions": {"P1": "d1.6", "P2": "d1.3", "P3": "d1.1", "P4": "d1.1", "P5": "point", "P6": "d2.4 match", "P8": "d1.6", "P9": "d1.2", "P10": "d2.4 match", "C1": "d1.1", "C2": "d1.1", "C3": "d1.6", "C4": "point", "C5": "d1.3", "C6": "match", "C7": "d2.4 match", "C8": "d1.5"},
    "SAT-Math-5-Ratios-Rates-Proportions": {"P3": "choices", "P7": "d1.3", "P9": "d1.3 choices", "P10": "d1.3", "C1": "pick", "C4": "pick"},
    "SAT-Math-6-Percentages": {"P1": "d1.8p", "P6": "pick", "P9": "choices", "C2": "pick", "C5": "pick", "C6": "pick", "C8": "pick"},
    "SAT-Math-7-Exponents-and-Exponential-Models": {"P2": "d1.3", "P6": "pick", "P7": "d2.1 choices", "P8": "point", "P9": "d1.6 choices", "P10": "d1.1", "P11": "point", "C4": "d1.1", "C5": "d1.6"},
    "SAT-Math-10-Modeling-and-Scatterplots": {"P6": "d2.1", "P9": "d2.1", "P10": "point", "P11": "d2.1 choices", "C4": "d2.1 point"},
    "SAT-Math-11-Inequalities-and-Absolute-Value": {"P3": "d1.3", "P4": "d1.7 choices", "P7": "d1.3", "P10": "choices", "P11": "point", "P12": "d1.3", "C2": "d1.3", "C3": "d1.7", "C5": "d1.3", "C6": "d1.7"},
    "SAT-Math-9-Polynomials-and-Factoring": {"P1": "pick", "P3": "d1.2", "P4": "d2.4 match", "P5": "d1.6 pick", "P6": "point", "P8": "d1.6", "P9": "d1.6", "P10": "d2.4 match", "P11": "point", "C3": "d1.2", "C4": "match", "C7": "match"},
    "SAT-Math-16-Center-Spread-and-Data-Displays": {"P1": "d2.7", "P4": "d2.7", "C1": "d2.7"},
    "SAT-Math-4-Triangles": {"P3": "d1.1", "C4": "choices"},
    "SAT-Math-8-Circle-Equations": {"P1": "match", "P2": "match", "P4": "d2.6", "P5": "d2.6", "P6": "choices", "P7": "choices", "P10": "d2.6", "C2": "point", "C3": "choices", "C5": "match", "C7": "d2.6"},
    "SAT-Math-4C-Similar-Figures": {"C4": "pick"},
    "SAT-Math-13-Trigonometry": {"C6": "choices"},
    "SAT-Math-14-Area-and-Volume": {"P4": "d1.2", "P7": "pick", "P8": "d1.3", "P11": "pick", "P12": "d1.3", "C1": "pick", "C3": "pick"},
    "SAT-Math-15-Probability-and-Two-Way-Tables": {"P2": "d1.1", "P5": "d1.1", "P9": "d1.1", "P11": "pick", "C3": "d1.1", "C4": "d1.1", "C5": "pick"},
    "SAT-Math-12-Radical-and-Rational-Equations": {"P1": "d1.3 choices", "P3": "pick", "P5": "d1.3", "P7": "d1.3", "P8": "choices", "P9": "point", "C1": "d1.3", "C2": "d1.3"}
}
# <<< question tags

# The totals of the plan Torin approved on 2026-12-23. verify_series_links.py compares the tables with them, so
# a tag dropped by accident shows up. Change a number here when a tag is added or removed on purpose.
TOTALS = {'desmos_rule_badges': 34, 'strategy_rule_badges': 23, 'links': 43, 'links_builds_on': 24,
          'desmos_question_tags': 102, 'strategy_question_tags': 71}

# >>> generated tables (written by `python3 series_links.py tables`: rule names, move names and question stems as the pages print them)
RULES = {
    "SAT-Math-1-Linear-Equations": {"1": "Five forms of a line", "2": "Slope from two points", "3": "Slope is a rate of change", "4": "Parallel and perpendicular", "5": "How many solutions does a system have?", "6": "Midpoint and distance", "7": "Area enclosed by lines", "8": "Reflecting a line"},
    "SAT-Math-Systems-of-Equations": {"1": "Substitution: replace one variable", "2": "Elimination: add or subtract the equations", "3": "Solve for what the question asks", "4": "The crossing point: graphs and Desmos", "5": "From words to a system", "6": "One solution, no solution, or infinitely many", "7": "A constant that sets the number of solutions", "8": "A constant from a known solution"},
    "SAT-Math-2-Quadratics": {"1": "Three forms of a parabola", "2": "Factor, then set each factor to zero", "3": "Vertex, axis of symmetry, maximum and minimum", "4": "The quadratic formula and the discriminant", "5": "A line meets a parabola", "6": "Sum and product of the roots", "7": "Shifting and reflecting a parabola"},
    "SAT-Math-3-Functions": {"1": "Function notation: input, output, point", "2": "Domain: where a function is undefined", "3": "Composition: one function feeds another", "4": "Equations that are true for every $x$", "5": "Shifting a graph: translations", "6": "Range: the outputs a function can reach"},
    "SAT-Math-5-Ratios-Rates-Proportions": {"1": "Ratios: part to part and part to whole", "2": "Proportions and unit rates", "3": "Direct variation: $y = kx$", "4": "Rates and average speed", "5": "Inverse variation: $xy = k$", "6": "Combined work: add the rates"},
    "SAT-Math-6-Percentages": {"1": "Percent of: translate the sentence", "2": "Percent change: divide by the original", "3": "The multiplier", "4": "Changes in a row multiply", "5": "Working backward to the original", "6": "Percent sentences with letters", "7": "Mixtures: track the pure amount"},
    "SAT-Math-7-Exponents-and-Exponential-Models": {"1": "The exponent laws", "2": "Negative and zero exponents", "3": "Fractional exponents and roots", "4": "One base, then compare exponents", "5": "Growth and decay factors", "6": "Reading a model", "7": "Half-life, doubling time and compound interest", "8": "A constant to find, and average rate of change"},
    "SAT-Math-10-Modeling-and-Scatterplots": {"1": "Linear models: what the slope and the intercept mean", "2": "Direct variation: $y = kx$", "3": "Inverse variation: $xy = k$", "4": "Linear or exponential: which model fits", "5": "Scatterplots and the line of best fit", "6": "The correlation coefficient $r$, and a line of best fit in Desmos", "7": "A constant in a model, and average rate of change"},
    "SAT-Math-11-Inequalities-and-Absolute-Value": {"1": "Solve a linear inequality", "2": "From words to an inequality", "3": "One inequality in the $xy$-plane", "4": "A system of inequalities: the overlap", "5": "Absolute value equations: a distance", "6": "Absolute value inequalities and intervals", "7": "The greatest or least value in a region", "8": "The combined range of two intervals"},
    "SAT-Math-9-Polynomials-and-Factoring": {"1": "Factor in order: common factor, then a pattern", "2": "A pattern inside a bigger expression", "3": "Identical equations: true for every $x$", "4": "The factor theorem", "5": "Zeros, factors and $x$-intercepts", "6": "The remainder theorem"},
    "SAT-Math-16-Center-Spread-and-Data-Displays": {"1": "Mean, median and mode", "2": "Read the display, then compute", "3": "How a change moves the mean and the median", "4": "Range and standard deviation", "5": "Box plots", "6": "Quartiles from a list and the outlier check"},
    "SAT-Math-4-Triangles": {"1": "Parallel lines and a transversal", "2": "Angles in a triangle", "3": "The Pythagorean theorem", "4": "Special right triangles", "5": "The triangle inequality", "6": "Triangles that share a height", "7": "The altitude to the hypotenuse", "8": "Congruent triangles"},
    "SAT-Math-4B-Special-Right-Triangles": {"1": "The $45$-$45$-$90$ triangle", "2": "The $30$-$60$-$90$ triangle", "3": "Find $x$ first", "4": "Squares and circles: where the $45$-$45$-$90$ triangle appears", "5": "Equilateral triangles: where the $30$-$60$-$90$ triangle appears", "6": "More figures built from these triangles", "7": "Sine, cosine and tangent of $30^\\circ$, $45^\\circ$ and $60^\\circ$"},
    "SAT-Math-8-Circle-Equations": {"1": "Standard form: read the center and the radius", "2": "Completing the square to reach standard form", "2 with Desmos": "The center and the radius from the graph", "3": "Area and circumference from the equation", "4": "Writing the equation from a center and a point, or from a diameter", "5": "Circles that touch an axis", "6": "Symmetry and semicircles"},
    "SAT-Math-8B-Arcs-Sectors-and-Angles": {"1": "Central angles and arcs", "2": "Arc length", "3": "Sector area", "4": "Tangent lines", "5": "Inscribed angles", "6": "A circle inscribed in a right triangle"},
    "SAT-Math-4C-Similar-Figures": {"1": "Matching sides and the scale factor", "2": "Parallel lines make similar triangles", "3": "Every length scales by $k$", "4": "Areas scale by $k^2$", "5": "Regions between similar figures", "6": "Volumes scale by $k^3$"},
    "SAT-Math-13-Trigonometry": {"1": "Sine, cosine and tangent in a right triangle", "2": "Use a ratio to find a side", "3": "Sine and cosine of complementary angles", "4": "Similar triangles have the same ratios", "5": "Degrees and radians", "6": "The identity $\\sin^2 x + \\cos^2 x = 1$", "7": "The unit circle"},
    "SAT-Math-14-Area-and-Volume": {"1": "Area from a graph: find the key points first", "2": "Prisms and cylinders: base area times height", "3": "Pyramids and cones: one third of base area times height", "4": "Work backward to a missing length", "5": "Scale factors: $k$, $k^2$ and $k^3$", "6": "Surface area: add the faces", "7": "Diagonals inside a solid"},
    "SAT-Math-15-Probability-and-Two-Way-Tables": {"1": "Probability is part over whole", "2": "Read a two-way table", "3": "“Given that” chooses the total", "4": "“Or”: add, then subtract the overlap", "5": "Build your own table", "6": "Two picks: multiply", "7": "Probability from area"},
    "SAT-Math-12-Radical-and-Rational-Equations": {"1": "Radical equations: isolate, square, check", "2": "Rational expressions: one denominator, then simplify", "3": "Rational equations: clear the denominators, then check", "4": "Undefined values and asymptotes", "5": "Consecutive integers"},
    "SAT-Math-17-Studies-and-Margin-of-Error": {"1": "Population, sample, parameter, statistic", "2": "A random sample speaks for its own population", "3": "Estimate a population count from a sample", "4": "Margin of error: a range of plausible values", "5": "Random assignment and cause and effect", "6": "Names for sampling methods"},
}
MOVES = {
    "d1": {"1": "Type it the way the test prints it", "2": "Read the gray dots", "3": "Intersections solve systems, and many single equations", "4": "Count the solutions", "5": "Slide an unknown constant", "6": "Name the function, then reuse it and test the choices", "7": "Shade the inequalities", "8": "Let lists do the statistics", "8 with percents": "Type a percent the way the question writes it", "9": "A table and a tilde: the line of best fit"},
    "d2": {"1": "Use a tilde to find the constants: a function through given points", "2": "Read the report before you use the values", "3": "Use square brackets for several equations at once", "4": "Match two expressions for every $x$", "5": "One solution, no solution: the touching condition", "6": "Curves that cross: nonlinear systems and circles", "7": "Lists for statistics", "8": "Degree mode for trigonometry"},
}
STEMS = {
    "SAT-Math-1-Linear-Equations": {"P1": "The table shows four values of $x$ and their correspondi", "P2": "In the $xy$-plane, the graph of $y = 2x + b$, where $b$ ", "P4": "If $f$ is a linear function with $f(2) = -1$ and $f(5) =", "P6": "Which equation represents the line that passes through t", "P7": "A tutoring center charges a one-time registration fee pl", "P8": "$$6x + ky = 11$$ $$9x - 12y = 7$$ In the system of equat", "P9": "$$ax + 3y = 12$$ $$5x + by = 20$$ In the system of equat", "P10": "In the $xy$-plane above, line $\\ell$ passes through the ", "C1": "In the $xy$-plane, line $k$ passes through the points $(", "C2": "The graph of $y = mx + 6$, where $m $24$, what is the va", "C3": "In the $xy$-plane, line $\\ell$ is the reflection of the ", "C4": "The graph of $5x - 2y = 8$ in the $xy$-plane is translat", "C5": "In the $xy$-plane above, line $m$ passes through $P(-3, ", "C6": "In the $xy$-plane, the graph of the linear function $f$ "},
    "SAT-Math-Systems-of-Equations": {"P1": "$$y = 2x - 6$$ $$x + y = 9$$ What is the solution $(x, y", "P2": "$$3x + y = 17$$ $$x - y = 3$$ If $(x, y)$ is the solutio", "P4": "$$y = -2x + 5$$ $$4x + 2y = 10$$ How many solutions does", "P5": "$$4x + 3y = 21$$ $$2x + 3y = 9$$ If $(x, y)$ is the solu", "P7": "$$2x + 5y = 4$$ $$3x - 2y = 25$$ What is the solution $(", "P8": "A hardware store sells a box of nails for $\\$3$ and a bo", "P9": "$$6x + 4y = 9$$ $$kx + 6y = 5$$ In the system of equatio", "P11": "$$ax + 4y = 10$$ $$6x + by = 15$$ In the system of equat", "P12": "$$x - 2y = 11$$ $$2x + ky = 4$$ In the system of equatio", "C1": "$$\\dfrac{1}{2}x + \\dfrac{1}{3}y = 7$$ $$\\dfrac{1}{6}x - ", "C2": "$$\\dfrac{2}{3}x - \\dfrac{1}{2}y = 4$$ $$ax - 3y = 5$$ In", "C3": "At a deli, $3$ sandwiches and $2$ salads cost $\\$41$. At", "C5": "$$4x - 6y = 9$$ $$ax + by = 2$$ In the system of equatio", "C6": "$$ax + by = 11$$ $$bx - ay = 13$$ In the system of equat"},
    "SAT-Math-2-Quadratics": {"P1": "The function $f$ is defined by $f(x) = (x - 3)(x + 5)$. ", "P2": "What is the sum of the solutions to the equation $x^2 - ", "P3": "The function $h(t) = -16t^2 + 48t + 160$ gives the heigh", "P4": "$$y = x^2 - 6x + 5$$ Which of the following is an equiva", "P5": "$$y = x^2 - 2x - 8$$ $$y = x + 2$$ The graphs of the equ", "P6": "Which of the following is true about the graph of $y = 3", "P7": "The graph of $y = x^2 + bx + c$, where $b$ and $c$ are c", "P8": "The function $f$ is defined by $f(x) = 2x^2 + 12x + k$, ", "P9": "$$y = x^2 + 2x + 5$$ $$y = -2x + 1$$ How many solutions ", "P10": "In the $xy$-plane above, the graphs of $f(x) = x + k$ an", "C1": "In the $xy$-plane above, the graphs of $y = x^2 - 5x + 1", "C2": "The graphs of the functions $f(x) = x + 3$ and $g(x) = -", "C3": "If $(x - 5)(x + 5) = a$, then $(3x - 15)(x + 5) =$", "C4": "Which of the following is equivalent to $\\left(n - \\dfra", "C5": "The equation $3x^2 - 7x + c = 0$, where $c$ is a constan", "C7": "In the $xy$-plane, the graph of a quadratic function $f$"},
    "SAT-Math-3-Functions": {"P1": "The function $f$ is defined by $f(x) = 2x^2 - 3x + 1$. W", "P2": "The function $f$ is defined by $f(x) = 5x + 2$. For what", "P3": "$$f(x) = \\dfrac{\\sqrt{x + 6}}{x - 2}$$ Which of the foll", "P4": "$$h(x) = \\dfrac{5}{(x - 2)^2 - 6(x - 2) + 8}$$ What is t", "P5": "The functions $f$ and $g$ are defined by $f(x) = 4x + 1$", "P6": "$$a(x + 2) + b(x - 3) = 7x + 4$$ In the equation above, ", "P8": "The graphs of $y = f(x)$ and $y = g(x)$ are shown in the", "P9": "In the $xy$-plane, which of the following transformation", "P10": "$$(2x + a)(x - 3) = 2x^2 + bx - 15$$ In the equation abo", "C1": "$$f(x) = \\dfrac{x + 2}{\\sqrt{x - 3}}$$ Which of the foll", "C2": "$$g(x) = \\dfrac{x^2 - 9}{2x^2 - 7x + 3}$$ What is the su", "C3": "The function $f$ is defined by $f(x) = (x - 5)(x + 1)$, ", "C4": "$$f(x) = ax + b$$ $$g(x) = 3f(x) - 2$$ In the functions ", "C5": "The functions $f$ and $g$ are defined by $f(x) = x^2$ an", "C6": "$$(ax + 3)(bx - 4) = 10x^2 + cx - 12$$ In the equation a", "C7": "$$x^2 + 10x + 23 = (x + a)^2 + b$$ In the equation above", "C8": "The function $f$ is defined by $f(x) = \\sqrt{x + a} + b$"},
    "SAT-Math-5-Ratios-Rates-Proportions": {"P3": "$x$$2$$6$$10$$y$$7$$21$$35$The table shows three pairs o", "P7": "If $\\dfrac{x}{y} = \\dfrac{5}{2}$ and $3x - 4y = 56$, wha", "P9": "Luis biked from his house to the beach at an average spe", "P10": "Machine A can complete a production order in $28$ hours ", "C1": "Trail mix A is made by mixing $3$ parts peanuts with $2$", "C4": "A delivery driver traveled from a warehouse to a store. "},
    "SAT-Math-6-Percentages": {"P1": "In a survey of $450$ people, $28\\%$ said they commute by", "P6": "The price of a concert ticket was increased by $10\\%$, a", "P9": "A store raised the price of a jacket by $25\\%$. Later, d", "C2": "The value of a collectible card rose by $8$ percent in o", "C5": "The number $a$ is $60\\%$ greater than the number $b$. Th", "C6": "How many liters of water must be added to $V$ liters of ", "C8": "The value of a machine decreases by $20\\%$ each year. Af"},
    "SAT-Math-7-Exponents-and-Exponential-Models": {"P2": "If $8^x = 2^{15}$, what is the value of $x$?", "P6": "For $x > 0$, which expression is equivalent to $\\sqrt[3]", "P7": "$x$$0$$1$$2$$3$$f(x)$$96$$72$$54$$40.5$The table shows f", "P8": "The function $c(x) = \\dfrac{180x - 540}{x} + k$ gives th", "P9": "A radioactive isotope has a half-life of $30$ years. A s", "P10": "An account opens with a deposit of $\\$5{,}000$ and earns", "P11": "The graph of the exponential function $f(x) = a \\cdot b^", "C4": "The value of a boat is modeled by $v(t) = a\\left(1 - \\df", "C5": "A culture starts with $400$ bacteria, and the number of "},
    "SAT-Math-10-Modeling-and-Scatterplots": {"P6": "The table shows four values of a function $f$.$x$$0$$1$$", "P9": "The table shows three pairs of values.$x$$4$$6$$16$$y$$3", "P10": "The function $C(x) = \\dfrac{45x + 360}{x} + k$ models th", "P11": "A candle burns at a constant rate. It is $20.4$ centimet", "C4": "The function $f$ is defined by $f(x) = a \\cdot b^x$, whe"},
    "SAT-Math-11-Inequalities-and-Absolute-Value": {"P3": "What is the positive solution to the equation $|x - 6| =", "P4": "$$y &lt; 3x + 1$$ $$y \\geq -x + 1$$ Which point $(x, y)$", "P7": "$$3|x + 4| - 5 = 16$$ What is the sum of the solutions t", "P10": "Which inequality has the solutions shown on the number l", "P11": "The solution of the inequality $k - 3x \\geq 5$ is $x \\le", "P12": "$$y \\leq 2x + 15$$ $$y \\leq -3x + 5$$ In the $xy$-plane,", "C2": "What is the solution to the equation $|x - 5| = 2x + 2$?", "C3": "$$y \\leq -x + 8$$ $$y \\geq \\dfrac{1}{3}x$$ $$x \\geq 0$$ ", "C5": "How many integers $x$ satisfy $|2x - 7| &lt; 8$?", "C6": "$$y \\geq x^2 - 6x + 4$$ $$y \\leq x - 2$$ In the $xy$-pla"},
    "SAT-Math-9-Polynomials-and-Factoring": {"P1": "Which expression is equivalent to $2x^3 - 50x$?", "P3": "In the $xy$-plane, which point is an $x$-intercept of th", "P4": "$$(3x + 4)(x - 2) = 3x^2 + bx - 8$$ In the equation abov", "P5": "Which expression is equivalent to $6x^2 - 11x - 10$?", "P6": "If $(x - 4)$ is a factor of $x^3 - 3x^2 - kx + 8$, where", "P8": "What is the remainder when $x^3 - 4x^2 + x + 9$ is divid", "P9": "Which expression is equivalent to $x^4 - 13x^2 + 36$?", "P10": "$$(x + k)(x - 3) = x^2 + 5x + m$$ In the equation above,", "P11": "The graph of $y = f(x)$ is shown in the $xy$-plane above", "C3": "The graph of $f(x) = (x - 1)(x^2 - x - 12)$ is shown in ", "C4": "$$(ax + 4)(bx + 3) = 14x^2 + cx + 12$$ In the equation a", "C7": "$$\\dfrac{3x^2 + kx + 10}{x - 2} = 3x + 11 + \\dfrac{32}{x"},
    "SAT-Math-16-Center-Spread-and-Data-Displays": {"P1": "The mean of $24$, $30$, $15$, $27$ and $x$ is $25$. What", "P4": "Books12345Students58642The table above shows the number ", "C1": "Value245$x$Frequency3421The table above shows a data set"},
    "SAT-Math-4-Triangles": {"P3": "A support cable $37$ meters long runs from the top of a ", "C4": "In quadrilateral $JKLM$ above, $JK = 5$, $JM = 9$, $KL ="},
    "SAT-Math-8-Circle-Equations": {"P1": "The equation $(x - 9)^2 + (y + 4)^2 = 36$ represents a c", "P2": "A circle in the $xy$-plane has the equation $(x + 2)^2 +", "P4": "What is the area of the circle in the $xy$-plane with eq", "P5": "The circle in the $xy$-plane with equation $x^2 + y^2 - ", "P6": "The circle shown in the $xy$-plane has its center at $(2", "P7": "In the $xy$-plane, the points $(-1, -4)$ and $(3, 8)$ ar", "P10": "In the $xy$-plane, the graph of $2x^2 + 2y^2 + 12x - 20y", "C2": "The point $(a, 5)$ lies on the circle with equation $(x ", "C3": "A circle in the $xy$-plane has center $(-2, 3)$ and radi", "C5": "A circle in the $xy$-plane has its center at $(5, -4)$ a", "C7": "In the $xy$-plane, the line $y = x + 1$ intersects the c"},
    "SAT-Math-4C-Similar-Figures": {"C4": "Each side of a triangle is increased by $20\\%$ to make a"},
    "SAT-Math-13-Trigonometry": {"C6": "The angle $\\theta$ is measured in radians, with $\\dfrac{"},
    "SAT-Math-14-Area-and-Volume": {"P4": "The graph of $y = x^2 - 6x + 5$ is shown above. Points $", "P7": "The radius of a cylinder is multiplied by $4$, and its h", "P8": "The graphs of $y = x^2$ and $y = -x^2 + 18$ are shown ab", "P11": "A cylinder has a radius of $r$, and its height is twice ", "P12": "The graphs of $y = \\dfrac{1}{4}x(x - 6)$ and $y = \\dfrac", "C1": "A cone and a cylinder have equal volumes. The height of ", "C3": "The radius of a cylinder is increased by $50\\%$, and its"},
    "SAT-Math-15-Probability-and-Two-Way-Tables": {"P2": "A box contains $60$ light bulbs, and $9$ of them are def", "P5": "The table shows the members of two clubs, by grade.Chess", "P9": "A crate holds $16$ oranges, and $6$ of them are bruised.", "P11": "Of the visitors to a park one day, $\\dfrac{5}{8}$ were l", "C3": "A survey of $350$ people recorded where each person live", "C4": "A drawer holds $8$ batteries, and $3$ of them are dead. ", "C5": "Each member of a choir is an alto or a soprano, and each"},
    "SAT-Math-12-Radical-and-Rational-Equations": {"P1": "$$\\sqrt{x + 9} = x - 3$$ What is the solution set of the", "P3": "Which expression is equivalent to $\\dfrac{3}{x - 2} + \\d", "P5": "$$\\sqrt{4x + 9} - x = 1$$ What is the solution to the eq", "P7": "$$\\dfrac{6}{x} - \\dfrac{6}{x + 1} = 1$$ What is the posi", "P8": "$$\\dfrac{x^2}{x - 3} = \\dfrac{x + 6}{x - 3}$$ What are a", "P9": "In the equation $\\sqrt{2x + k} = x - 1$, $k$ is a consta", "C1": "$$\\sqrt{3x + 1} = \\sqrt{x + 4} + 1$$ What is the solutio", "C2": "$$\\dfrac{2}{x - 3} + 1 = \\dfrac{12}{x^2 - 9}$$ What is t"},
}
# <<< generated tables


# ---------------------------------------------------------------- small helpers
def _plain(s):
    """Text without tags, with runs of spaces, tabs and line breaks collapsed. The stems under STEMS use this."""
    return re.sub(r'[ \t\n\r]+', ' ', re.sub(r'<[^>]+>', '', s)).strip()


def _attr(s):
    """Plain text for a title attribute: no dollar signs, and the four characters HTML reserves are escaped."""
    s = s.replace('$', '')
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


def stem_key(stem):
    return _plain(stem)[:56]


def move_parts(code):
    """'d1.8p' -> ('1', '8 with percents', 'move-8-percents'); 'd2.4' -> ('2', '4', 'move-4')."""
    m = re.fullmatch(r'd([12])\.(\d+)(p?)', code)
    assert m, 'series_links: not a Desmos code: %r' % (code,)
    sheet, n, pct = m.groups()
    key = n + ' with percents' if pct else n
    assert key in MOVES['d' + sheet], 'series_links: SAT Desmos %s has no Move %s (code %s)' % (sheet, key, code)
    return sheet, key, 'move-' + n + ('-percents' if pct else '')


def is_desmos(code):
    return code.startswith('d')


def codes(value):
    out = value.split()
    for c in out:
        assert is_desmos(c) and move_parts(c) or c in STRATEGIES, 'series_links: unknown code %r' % (c,)
    return out


# ---------------------------------------------------------------- the badges
DZ_ICON = ('<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1.5 1v9.5H11" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M2.6 8.8C4.4 8.4 4.9 3 6.8 3s2 3.4 3.6 3.9" fill="none" stroke="#BC6C26" stroke-width="1.3" stroke-linecap="round"/></svg>')
_SVG = '<svg viewBox="0 0 12 12" aria-hidden="true">%s</svg>'
_STROKE = 'fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"'
ST_ICON = {
    'pick': _SVG % ('<path d="M4.4 1.6 3.4 10.4M8.6 1.6 7.6 10.4M1.6 4.3h9.2M1.2 7.7h9.2" %s/>' % _STROKE),                       # a number sign
    'match': _SVG % ('<path d="M2 4.3h8M2 7.7h8" %s/>' % _STROKE),                                                                   # an equals sign: both sides match
    'point': _SVG % ('<path d="M1.5 10.2 10.5 1.8" %s/><circle cx="6" cy="6" r="2" fill="#39864E"/>' % _STROKE),                    # a point on a line
    'choices': _SVG % ('<circle cx="6" cy="6" r="4.7" %s/><path d="M3.8 6.2 5.4 7.7 8.3 4.5" fill="none" stroke="#39864E" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>' % _STROKE),
}


def dz_badge(code):
    """The green pill for one move, in the markup the builders' dbadge() prints."""
    sheet, key, anchor = move_parts(code)
    f, title = DESMOS[sheet]
    name = _attr(MOVES['d' + sheet][key])
    return ('<a class="dz-badge" href="' + SITE + f + '.html#' + anchor + '" target="_blank" rel="noopener" title="' + title + ', Move ' + key + ': ' + name +
            '" aria-label="Desmos route: ' + title + ', Move ' + key + ', ' + name + ' (opens in a new tab)">' + DZ_ICON + 'Desmos ' + sheet + ' &middot; Move ' + key + '</a>')


def st_badge(code):
    """The copper pill for one strategy. The href comes first so that verify_series_order.py reads the link."""
    name, anchor = STRATEGIES[code]
    return ('<a href="' + SITE + STRATEGY_SHEET + '.html#' + anchor + '" class="st-badge" target="_blank" rel="noopener" title="' + STRATEGY_TITLE + ': ' + name +
            '" aria-label="Strategy: ' + name + ', in ' + STRATEGY_TITLE + ' (opens in a new tab)">' + ST_ICON[code] + name + '</a>')


def badge(code):
    return dz_badge(code) if is_desmos(code) else st_badge(code)


def link_line(key, rule):
    """The "Builds on:" or "More on this:" line of one rule, or '' when the rule has none."""
    if rule not in LINKS.get(key, {}):
        return ''
    target, nums, words = LINKS[key][rule]
    assert target != key, 'series_links: %s Rule %s links to its own sheet' % (key, rule)
    for n in nums:
        assert str(n) in RULES[target], 'series_links: %s has no Rule %s (linked from %s Rule %s)' % (target, n, key, rule)
    label = 'Builds on:' if POS[target] < POS[key] else 'More on this:'
    said = ('Rule %d' % nums[0]) if len(nums) == 1 else 'Rules ' + ', '.join(str(n) for n in nums[:-1]) + ' and ' + str(nums[-1])
    tip = TOPIC[target] + ', ' + '; '.join('Rule %d: %s' % (n, _attr(RULES[target][str(n)])) for n in nums)
    return ('<div class="sl-link"><strong>' + label + '</strong> ' + said + ' of <a href="' + SITE + target + '.html#rule-' + str(nums[0]) + '" ' + A_STYLE +
            ' title="' + tip + '">' + TOPIC[target] + '</a>, ' + words + '.</div>')


DZ_BADGE_CSS = r'''.dz-badge { display: inline-flex; align-items: center; gap: 5px; margin-left: 10px; padding: 2px 10px 2px 8px; border: 1.5px solid rgba(57,134,78,0.5); border-radius: 999px; background: rgba(57,134,78,0.07); color: var(--green-dark); font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; font-style: normal; letter-spacing: 0.6px; text-transform: uppercase; text-decoration: none; white-space: nowrap; vertical-align: 2px; line-height: 1.5; transition: background 0.15s, border-color 0.15s; }
.dz-badge:hover, .dz-badge:focus-visible { background: rgba(57,134,78,0.16); border-color: var(--green-light); }
.dz-badge svg { width: 12px; height: 12px; flex: none; }
.legend .dz-badge { margin-left: 0; margin-right: 6px; vertical-align: 0; }
@media (max-width: 768px) { .ref-rule-line .dz-badge { margin-left: 0; margin-top: 4px; } .ref-rule-line .rname { margin-right: 10px; } }'''
SL_CSS = r'''.st-badge { display: inline-flex; align-items: center; gap: 5px; margin-left: 10px; padding: 2px 10px 2px 8px; border: 1.5px solid rgba(188,108,38,0.5); border-radius: 999px; background: rgba(188,108,38,0.07); color: #8A4A12; font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; font-style: normal; letter-spacing: 0.6px; text-transform: uppercase; text-decoration: none; white-space: nowrap; vertical-align: 2px; line-height: 1.5; transition: background 0.15s, border-color 0.15s; }
.st-badge:hover, .st-badge:focus-visible { background: rgba(188,108,38,0.16); border-color: var(--copper); }
.st-badge svg { width: 12px; height: 12px; flex: none; }
.legend .st-badge { margin-left: 0; margin-right: 6px; vertical-align: 0; }
.dz-badge + .dz-badge, .dz-badge + .st-badge, .st-badge + .st-badge { margin-left: 6px; }
.sl-link { margin: 12px 0 0 48px; font-family: 'Inter', sans-serif; font-size: 13.5px; line-height: 1.55; color: var(--text-medium); }
.sl-link strong { color: var(--green-dark); }
.sl-tags { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 8px; margin-top: 10px; font-family: 'Inter', sans-serif; font-size: 12.5px; color: var(--text-medium); }
.sl-tags-label { font-weight: 700; }
.sl-tags .dz-badge, .sl-tags .st-badge { margin-left: 0; vertical-align: 0; }
@media (max-width: 768px) { .ref-rule-line .st-badge { margin-left: 0; margin-top: 4px; } .ref-rule-line .dz-badge, .ref-rule-line .st-badge { margin-right: 6px; } .ref-rule-line .rname { margin-right: 10px; } .sl-link { margin-left: 16px; } }'''

DZ_LEGEND = ('<span><span class="dz-badge" aria-hidden="true">' + DZ_ICON + 'Desmos</span><strong>Desmos route:</strong> the rule has a calculator route. '
             'The badge opens the matching move in the SAT Desmos sheets.</span>')
ST_LEGEND = ('<span><span class="st-badge" aria-hidden="true">' + ST_ICON['choices'] + 'Strategy</span><strong>Strategy:</strong> one of the four strategies fits the rule. '
             'The badge opens that strategy in ' + STRATEGY_TITLE + '.</span>')
EXIT_LINE = ('<p style="font-size:14px; margin-top:10px;">For four strategies that work across topics, see <a href="' + SITE + STRATEGY_SHEET + '.html" ' + A_STYLE + '>' +
             STRATEGY_TITLE + ' &#8594;</a></p>')
TAGS_LABEL = 'Methods to solve this question:'

# The same function the strategies sheet carries (HASH_JS in build_strategies.py); verify_series_links.py compares the two.
HASH_JS = r'''/* a link such as #match-the-pattern: show the tab that holds the card, then scroll to it once the math is typeset */
function goToHash() {
    var id = decodeURIComponent((location.hash || '').slice(1));
    var el = id ? document.getElementById(id) : null;
    if (!el) return;
    var tab = el.closest('.tab-content');
    if (tab && !tab.classList.contains('active')) {
        var name = tab.id.replace(/^tab-/, '');
        switchTab(name, document.querySelector('.tab-button[onclick*="\'' + name + '\'"]'));
    }
    var go = function() {
        var bar = document.querySelector('.tab-buttons');                 // the tab bar stays at the top of the window, so stop below it
        var off = (bar && getComputedStyle(bar).position === 'sticky' ? bar.offsetHeight : 0) + 10;
        window.scrollTo(0, el.getBoundingClientRect().top + window.pageYOffset - off);
    };
    go();
    if (window.MathJax && MathJax.startup && MathJax.startup.promise) MathJax.startup.promise.then(function() { setTimeout(go, 120); });
}
window.addEventListener('hashchange', goToHash);
window.addEventListener('load', goToHash);
document.addEventListener('click', function(e) { var a = e.target && e.target.closest ? e.target.closest('a.jump') : null; if (a) setTimeout(goToHash, 0); });
'''
TAGS_JS = r'''/* the Desmos move or the strategy that fits a question; shown under its solution, so only after the answer */
var SL_TAG = %s;
function slTags(p) {
    if (!p.sl || !p.sl.length) return '';
    return '<div class="sl-tags"><span class="sl-tags-label">%s</span>' + p.sl.map(function(c) { return SL_TAG[c] || ''; }).join('') + '</div>';
}
'''

# ---------------------------------------------------------------- the markers, and strip()
H0, H1 = '<!--sl-->', '<!--/sl-->'            # around HTML this layer adds
C0, C1 = '/*sl*/', '/*/sl*/'                  # around CSS and JavaScript this layer adds
JS_ANCHOR = "    setTimeout(function(){ typeset(); }, 80);\n}"
CALL_SITE = "(p.desmos ? '<div style=\"margin-top:8px;\">' + desmosBtn(p) + '</div>' : '')"
_ID = re.compile(r'(<div class="ref-rule[^"]*") id="(?:rule|move)-[0-9a-z-]+">')
_RULE_REF = re.compile(r'(Rules? (\d+)(?: (?:and|to|through) \d+)? of <a href="' + re.escape(SITE) + r'(SAT-Math-[^"#]+)\.html)(#rule-\d+)?"')
_MOVE_REF = re.compile(r'(Moves? (\d+)(?: and \d+)? of <a href="' + re.escape(SITE) + r'(SAT-Desmos-[12]-[^"#]+)\.html)(#move-\d+)?"')
_SL_KEY = re.compile(r'\{"sl": \["[a-z0-9.]+"(?:, "[a-z0-9.]+")*\], ')
_DATA_LINE = re.compile(r'^var (GAUNTLET|CHALLENGE) = (\[.*\]);$', flags=re.M)


def strip(html):
    """The page without this layer: exactly what the builder made."""
    html = re.sub(re.escape(H0) + r'.*?' + re.escape(H1), '', html, flags=re.S)
    html = re.sub(re.escape(C0) + r'.*?' + re.escape(C1), '', html, flags=re.S)
    html = _ID.sub(r'\1>', html)
    html = _RULE_REF.sub(lambda m: m.group(1) + '"', html)
    html = _MOVE_REF.sub(lambda m: m.group(1) + '"', html)
    html = _DATA_LINE.sub(lambda m: 'var ' + m.group(1) + ' = ' + _SL_KEY.sub('{', m.group(2)) + ';', html)
    return html


def has_layer(html):
    return html != strip(html)


# ---------------------------------------------------------------- reading a page
_CARD = re.compile(r'<div class="ref-rule([^"]*)"><div class="ref-rule-line"><span class="rtag">(?:<span class="star">&#9733;</span>)?(Rule|Move) ([^<]*)</span>'
                   r'<span class="rname">(.*?)</span>(?=</div>|<a )', flags=re.S)


def cards(html, word):
    """Every rule card (word 'Rule') or move card (word 'Move') of a page that carries no layer, in page order:
    dicts with key ('3', '2 with Desmos'), name, open_end (just before the > of the card's opening tag),
    line_end (the closing tag of the line with the name) and end (the card's own closing tag)."""
    out = []
    for m in _CARD.finditer(html):
        if m.group(2) != word:
            continue
        start = m.start()
        line_end = html.index('</div>', m.end())
        assert '<div' not in html[m.end():line_end], 'series_links: a block inside the name line of %s %s' % (word, m.group(3))
        depth, end = 0, None
        for t in re.finditer(r'<div\b|</div>', html[start:]):
            depth += 1 if t.group(0) != '</div>' else -1
            if depth == 0:
                end = start + t.start()
                break
        assert end is not None, 'series_links: the card of %s %s does not close' % (word, m.group(3))
        out.append({'key': m.group(3), 'name': _plain(m.group(4)), 'open_end': start + len('<div class="ref-rule' + m.group(1) + '"'),
                    'line_end': line_end, 'end': end})
    return out


def _object_starts(arr):
    """The index of the opening brace of each object of a JSON array, given as its text."""
    out, depth, in_str, esc = [], 0, False, False
    for i, ch in enumerate(arr):
        if in_str:
            if esc:
                esc = False
            elif ch == '\\':
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in '[{':
            if ch == '{' and depth == 1:
                out.append(i)
            depth += 1
        elif ch in ']}':
            depth -= 1
    return out


def questions(html):
    """{'P1': question, ..., 'C1': question, ...} from the page's GAUNTLET and CHALLENGE arrays."""
    out = {}
    for name, arr in _DATA_LINE.findall(html):
        for i, q in enumerate(json.loads(arr)):
            out[('P' if name == 'GAUNTLET' else 'C') + str(i + 1)] = q
    return out


# ---------------------------------------------------------------- apply()
def _once(html, old, new, what):
    assert html.count(old) == 1, 'series_links: expected one %s, found %d' % (what, html.count(old))
    return html.replace(old, new)


def _insert_all(html, inserts):
    for pos, text in sorted(inserts, key=lambda x: -x[0]):
        html = html[:pos] + text + html[pos:]
    return html


def _anchor_refs(html):
    """Links the pages already had: "Rule 3 of Linear Equations" opens at #rule-3, "Move 9 of SAT Desmos 1" at #move-9."""
    def rule(m):
        ok = m.group(3) in RULES and m.group(2) in RULES[m.group(3)]
        assert ok, 'series_links: a link names Rule %s of %s, which is not a rule of that sheet' % (m.group(2), m.group(3))
        return m.group(1) + '#rule-' + m.group(2) + '"'

    def move(m):
        d = 'd' + m.group(3)[len('SAT-Desmos-')]
        assert m.group(3) in DESMOS_FILES and m.group(2) in MOVES[d], 'series_links: a link names Move %s of %s, which is not a move of that sheet' % (m.group(2), m.group(3))
        return m.group(1) + '#move-' + m.group(2) + '"'
    return _MOVE_REF.sub(move, _RULE_REF.sub(rule, html))


def _js_block(js):
    return C0 + '\n' + js.rstrip('\n') + '\n' + C1


def apply(html, key):
    """The finished page of the sheet `key` (its file name without .html), with the layer. Safe to call twice."""
    html = strip(html)
    for mark in (H0, H1, C0, C1, 'id="rule-', 'id="move-', '"sl":', 'slTags', 'sl-link', 'st-badge'):
        assert mark not in html, 'series_links: %s is already in the page of %s, outside this layer' % (mark, key)
    clean = html

    if key in DESMOS_FILES:
        d = 'd' + key[len('SAT-Desmos-')]
        found = cards(html, 'Move')
        assert [c['key'] for c in found] == list(MOVES[d]), 'series_links: the moves of %s are now %r' % (key, [c['key'] for c in found])
        inserts = []
        for c in found:
            assert c['name'] == MOVES[d][c['key']], 'series_links: Move %s of %s is now called %r; update MOVES' % (c['key'], key, c['name'])
            inserts.append((c['open_end'], ' id="%s"' % move_parts(d + '.' + c['key'].replace(' with percents', 'p'))[2]))
        html = _insert_all(html, inserts)
        html = _once(html, JS_ANCHOR, JS_ANCHOR + _js_block(HASH_JS), 'end of the page-load script')
        html = _anchor_refs(html)
    elif key == STRATEGY_SHEET:
        html = _anchor_refs(html)                 # its own anchors and goToHash come from build_strategies.py
    elif key in TOPIC:
        html = _apply_topic(html, key)
    else:
        assert key in NO_LAYER, 'series_links: %r is not a sheet this module knows; pass the file name without .html' % (key,)

    assert strip(html) == clean, 'series_links: the layer on %s does not come off cleanly' % key
    return html


def _apply_topic(html, key):
    clean = html
    found = cards(html, 'Rule')
    assert [c['key'] for c in found] == list(RULES[key]), 'series_links: the rules of %s are now %r' % (key, [c['key'] for c in found])
    for table in (DESMOS_RULES, STRATEGY_RULES, LINKS):
        for r in table.get(key, {}):
            assert r in RULES[key], 'series_links: %s has no Rule %s' % (key, r)

    # 1 to 4: anchors, badges and link lines on the rule cards
    inserts, rule_badges = [], {'d': 0, 's': 0}
    for c in found:
        r = c['key']
        assert c['name'] == RULES[key][r], 'series_links: Rule %s of %s is now called %r; update RULES' % (r, key, c['name'])
        if r.isdigit():
            inserts.append((c['open_end'], ' id="rule-%s"' % r))
        pills = [dz_badge(code) for code in DESMOS_RULES.get(key, {}).get(r, [])]
        rule_badges['d'] += len(pills)
        if r in STRATEGY_RULES.get(key, {}):
            pills.append(st_badge(STRATEGY_RULES[key][r]))
            rule_badges['s'] += 1
        if pills:
            inserts.append((c['line_end'], H0 + ''.join(pills) + H1))
        line = link_line(key, r)
        if line:
            inserts.append((c['end'], H0 + line + '\n' + H1))
    html = _insert_all(html, inserts)

    # 6: the key for the two badges, and the line on the exit card
    start = html.index('<div class="legend">')
    assert html.count('<div class="legend">') == 1, 'series_links: one legend on ' + key
    end = html.index('</div>', start)
    has_dz_rule_badge = bool(rule_badges['d']) or '<a class="dz-badge"' in clean
    legend = (DZ_LEGEND if has_dz_rule_badge and 'Desmos route:' not in html[start:end] else '') + (ST_LEGEND if rule_badges['s'] else '')
    if legend:
        html = html[:end] + H0 + legend + H1 + html[end:]
    lines = [m for m in re.finditer(r'\n([ \t]*)<p style="font-size:14px; margin-top:10px;">For [^\n]*?</p>', html) if 'SAT-Desmos-' in m.group(0)]
    assert lines, 'series_links: no calculator line on the exit card of ' + key
    m = lines[-1]
    html = html[:m.end()] + H0 + '\n' + m.group(1) + EXIT_LINE + H1 + html[m.end():]

    # 7: anchors on the links the page already had
    html = _anchor_refs(html)

    # 5: question tags
    qs = questions(html)
    tags = {q: codes(v) for q, v in QTAGS.get(key, {}).items()}
    for q, cs in tags.items():
        assert q in qs, 'series_links: %s has no question %s' % (key, q)
        assert stem_key(qs[q]['stem']) == STEMS[key][q], 'series_links: question %s of %s now starts %r; a question moved, or update STEMS' % (q, key, stem_key(qs[q]['stem']))
        assert len(cs) == len(set(cs)) and sum(is_desmos(c) for c in cs) <= 1, 'series_links: the tags of %s %s' % (key, q)
    for q, item in qs.items():
        assert 'sl' not in item, 'series_links: question %s of %s already has an sl field' % (q, key)
        assert not item.get('desmos') or any(is_desmos(c) for c in tags.get(q, [])), \
            'series_links: question %s of %s has a Load into Desmos button and names no move; add it to QTAGS' % (q, key)

    def tag_line(m):
        name, arr = m.group(1), m.group(2)
        starts = _object_starts(arr)
        pre = 'P' if name == 'GAUNTLET' else 'C'
        for i in reversed(range(len(starts))):
            cs = tags.get(pre + str(i + 1))
            if cs:
                arr = arr[:starts[i] + 1] + '"sl": [' + ', '.join('"%s"' % c for c in cs) + '], ' + arr[starts[i] + 1:]
        return 'var ' + name + ' = ' + arr + ';'
    html = _DATA_LINE.sub(tag_line, html)

    # the styles, the two places a solution is shown, and the script
    used = sorted({c for cs in tags.values() for c in cs})
    table = json.dumps({c: badge(c) for c in used}, ensure_ascii=False).replace('</', '<\\/')
    css = ('' if '.dz-badge {' in clean else DZ_BADGE_CSS + '\n') + SL_CSS
    k = html.index('</style>')
    html = html[:k] + C0 + '\n' + css + '\n' + C1 + html[k:]
    assert html.count(CALL_SITE) == 2, 'series_links: the two places a solution is shown on %s (found %d)' % (key, html.count(CALL_SITE))
    html = html.replace(CALL_SITE, C0 + 'slTags(p) + ' + C1 + CALL_SITE)
    html = _once(html, JS_ANCHOR, JS_ANCHOR + _js_block(TAGS_JS % (table, TAGS_LABEL) + HASH_JS), 'end of the page-load script')
    return html


# ---------------------------------------------------------------- totals and the command line
def totals():
    d = sum(len(v) for t in DESMOS_RULES.values() for v in t.values())
    s = sum(len(t) for t in STRATEGY_RULES.values())
    links = [(k, t[0]) for k, tab in LINKS.items() for t in tab.values()]
    q = [c for t in QTAGS.values() for v in t.values() for c in v.split()]
    return {'desmos_rule_badges': d, 'strategy_rule_badges': s, 'links': len(links),
            'links_builds_on': sum(POS[t] < POS[k] for k, t in links),
            'desmos_question_tags': sum(is_desmos(c) for c in q), 'strategy_question_tags': sum(not is_desmos(c) for c in q)}


def tables_text():
    """The generated tables as text, read from the built pages with the layer taken off."""
    sat = os.path.join(_root(), 'test-prep', 'sat')

    def page(f):
        return strip(open(os.path.join(sat, f + '.html'), encoding='utf-8').read())

    def block(name, table):
        return name + ' = {\n' + '\n'.join('    %s: %s,' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in table.items()) + '\n}'

    rules, stems = {}, {}
    for f, _ in ORDER:
        p = page(f)
        rules[f] = {c['key']: c['name'] for c in cards(p, 'Rule')}
        if f in QTAGS:
            qs = questions(p)
            for q in QTAGS[f]:
                assert q in qs, 'series_links: %s has no question %s' % (f, q)
            stems[f] = {q: stem_key(qs[q]['stem']) for q in QTAGS[f]}
    moves = {'d' + n: {c['key']: c['name'] for c in cards(page(DESMOS[n][0]), 'Move')} for n in ('1', '2')}
    return '\n'.join([block('RULES', rules), block('MOVES', moves), block('STEMS', stems)]) + '\n'


def _root():
    root = os.path.dirname(os.path.abspath(__file__))
    while not os.path.exists(os.path.join(root, 'catalog.js')):
        parent = os.path.dirname(root)
        assert parent != root, 'repo root with catalog.js not found above this script'
        root = parent
    return root


def main(argv):
    if argv[:1] == ['linear']:
        path = os.path.join(_root(), 'test-prep', 'sat', LIN + '.html')
        page = open(path, encoding='utf-8').read()
        out = apply(page, LIN)
        if chr(8212) in out:
            sys.exit('em dash found in ' + path)
        open(path, 'w', encoding='utf-8').write(out)
        print('wrote', path, len(out), 'bytes;', 'unchanged' if out == page else 'the layer of links was put on a page of %d bytes' % len(strip(page)))
    elif argv[:1] == ['strip'] and len(argv) == 3:
        open(argv[2], 'w', encoding='utf-8').write(strip(open(argv[1], encoding='utf-8').read()))
        print('wrote', argv[2])
    elif argv[:1] == ['tables']:
        me = os.path.abspath(__file__)
        src = open(me, encoding='utf-8').read()
        a = src.index('\n', src.index('# >>> generated tables')) + 1
        b = src.index('# <<< generated tables')
        new = src[:a] + tables_text() + src[b:]
        if new != src:
            open(me, 'w', encoding='utf-8').write(new)
        print('the generated tables in', me, 'are unchanged' if new == src else 'were written again: read the tags of every card that changed')
    elif argv[:1] == ['counts']:
        for k, v in totals().items():
            print('%-24s %d' % (k, v))
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
