#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-Strategies.html from the linear-equations sheet's shell. Everything
visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the content swaps.

This sheet is not one of the numbered topic sheets. It sits in the catalog after the three Desmos
sheets and before Linear Equations, and it teaches four strategies that work across topics:

  1. Pick a number                               #pick-a-number
  2. Match the pattern                           #match-the-pattern
  3. Parameters and variables: run a point through   #parameters-and-variables
  4. Use the answer choices                      #use-the-answer-choices

Each strategy has three kinds of example (a rule card on tab 1 and three steps on tab 2), so the
stepper has twelve steps. The sheet does not reteach Desmos: a badge on a card opens the matching
move in the SAT Desmos sheets, and the notes link to the topic rules that teach each form.

Other sheets link to a strategy as STRAT_URL + '#' + anchor, with the anchors in STRATEGIES below.
The anchors are part of the page's public address: do not rename them.

What differs from a topic sheet (all of it is set in build()):
  - no starred and unstarred rules: every item carries "ess": False, and a "strat" key names its strategy
  - the Challenge chip names the strategy after the answer is checked; the stepper's hint names the next strategy
  - the tutor report lists the strategy for each practice and challenge question
  - a link such as #match-the-pattern opens tab 1 and scrolls to the card after the math is typeset
  - the last card on tab 6 points to the first topic, Linear Equations ("Ready for the first topic?")

It was copied from build_radical_rational.py (the voice pass, figures carried into the tutor report,
the curve and grid extensions for coordinate graphs). All questions use original numbers.
Answer key: verify_strategies.py (same folder) recomputes every answer."""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = HERE
while not os.path.exists(os.path.join(ROOT, 'catalog.js')):
    parent = os.path.dirname(ROOT)
    assert parent != ROOT, 'repo root with catalog.js not found above this script'
    ROOT = parent
sys.path.insert(0, HERE)
import series_links
try:
    import desmos_voice as voice                      # the LCC voice table for shell and results-kit copy
except ImportError:                                   # e.g. when this file sits in the skill folder without it
    sys.path.insert(0, os.path.join(ROOT, '_build', 'skill-update-sat-math-topic-sheet', 'scripts'))
    import desmos_voice as voice

SRC = ROOT + '/test-prep/sat/SAT-Math-1-Linear-Equations.html'
OUT = ROOT + '/test-prep/sat/SAT-Math-Strategies.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
STRAT_URL = SITE + 'test-prep/sat/SAT-Math-Strategies.html'
LINEAR_URL = SITE + 'test-prep/sat/SAT-Math-1-Linear-Equations.html'
QUAD_URL = SITE + 'test-prep/sat/SAT-Math-2-Quadratics.html'
FUNC_URL = SITE + 'test-prep/sat/SAT-Math-3-Functions.html'
PCT_URL = SITE + 'test-prep/sat/SAT-Math-6-Percentages.html'
EXP_URL = SITE + 'test-prep/sat/SAT-Math-7-Exponents-and-Exponential-Models.html'
CIRC_URL = SITE + 'test-prep/sat/SAT-Math-8-Circle-Equations.html'
POLY_URL = SITE + 'test-prep/sat/SAT-Math-9-Polynomials-and-Factoring.html'
MODEL_URL = SITE + 'test-prep/sat/SAT-Math-10-Modeling-and-Scatterplots.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
DESMOS2_URL = SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'
FIRST_URL = LINEAR_URL                                # the first topic in the work-through order; file names keep their old numbers
FIRST_TITLE = 'Linear Equations'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

# The four strategies: key (used in the "strat" field of every question), number, the name on the card,
# the short name on chips and in the tutor report, and the anchor on tab 1.
STRATEGIES = [
    ('pick', 1, 'Pick a number', 'Pick a number', 'pick-a-number'),
    ('match', 2, 'Match the pattern', 'Match the pattern', 'match-the-pattern'),
    ('point', 3, 'Parameters and variables: run a point through', 'Run a point through', 'parameters-and-variables'),
    ('choices', 4, 'Use the answer choices', 'Use the answer choices', 'use-the-answer-choices'),
]
STRAT = {key: {'n': n, 'name': name, 'short': short, 'id': anchor} for key, n, name, short, anchor in STRATEGIES}

# ---------------------------------------------------------------- text helpers
MATH_RE = re.compile(r'\$\$.*?\$\$|\$(?:\\.|[^$\\])+?\$', re.S)


def nw(s):
    """Keep inline math glued to the punctuation that follows it (house style)."""
    out, pos = [], 0
    for m in MATH_RE.finditer(s):
        out.append(s[pos:m.start()])
        seg, end = m.group(0), m.end()
        if not seg.startswith('$$'):
            pm = re.match(r'[.,:;?!]+(?=\s|<|$)', s[end:])
            if pm:
                out.append('<span class="nw">' + seg + pm.group(0) + '</span>')
                pos = end + pm.end()
                continue
        out.append(seg)
        pos = end
    out.append(s[pos:])
    return ''.join(out)


def nw_all(o):
    if isinstance(o, str):
        return nw(o)
    if isinstance(o, list):
        return [nw_all(v) for v in o]
    if isinstance(o, dict):
        return {k: (v if k in ('desmos', 'accept', 'fig', 'type', 'diff', 'sec', 'strat') else nw_all(v)) for k, v in o.items()}
    return o


# ---------------------------------------------------------------- the Desmos badge (shared design, see the SAT Inequalities sheet)
DESMOS_SHEETS = {
    1: ('SAT Desmos 1: Core Moves', DESMOS1_URL),
    2: ('SAT Desmos 2: Next Steps', DESMOS2_URL),
}
DZ_ICON = ('<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1.5 1v9.5H11" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M2.6 8.8C4.4 8.4 4.9 3 6.8 3s2 3.4 3.6 3.9" fill="none" stroke="#BC6C26" stroke-width="1.3" stroke-linecap="round"/></svg>')


def dbadge(sheet, move, move_name):
    """The badge for one move: dbadge(1, 3, 'Intersections solve systems, and many single equations')."""
    title, url = DESMOS_SHEETS[sheet]
    return ('<a class="dz-badge" href="' + url + '#move-' + str(move) + '" target="_blank" rel="noopener" title="' + title + ', Move ' + str(move) + ': ' + move_name +
            '" aria-label="Desmos route: ' + title + ', Move ' + str(move) + ', ' + move_name + ' (opens in a new tab)">' + DZ_ICON + 'Desmos ' + str(sheet) + ' &middot; Move ' + str(move) + '</a>')


DZ_BADGE_CSS = r'''.dz-badge { display: inline-flex; align-items: center; gap: 5px; margin-left: 10px; padding: 2px 10px 2px 8px; border: 1.5px solid rgba(57,134,78,0.5); border-radius: 999px; background: rgba(57,134,78,0.07); color: var(--green-dark); font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; font-style: normal; letter-spacing: 0.6px; text-transform: uppercase; text-decoration: none; white-space: nowrap; vertical-align: 2px; line-height: 1.5; transition: background 0.15s, border-color 0.15s; }
.dz-badge:hover, .dz-badge:focus-visible { background: rgba(57,134,78,0.16); border-color: var(--green-light); }
.dz-badge svg { width: 12px; height: 12px; flex: none; }
.legend .dz-badge { margin-left: 0; margin-right: 6px; vertical-align: 0; }
@media (max-width: 768px) { .ref-rule-line .dz-badge { margin-left: 0; margin-top: 4px; } .ref-rule-line .rname { margin-right: 10px; } }'''
DZ_LEGEND = ('<span><span class="dz-badge" aria-hidden="true">' + DZ_ICON + 'Desmos</span><strong>Desmos route:</strong> the strategy has a calculator route. '
             'The badge opens the matching move in the SAT Desmos sheets.</span>')
MOVE_SLIDER = dbadge(1, 5, 'Slide an unknown constant')
MOVE_NAME = dbadge(1, 6, 'Name the function, then reuse it and test the choices')
MOVE_TILDE = dbadge(2, 1, 'Use a tilde to find the constants: a function through given points')
MOVE_MATCH = dbadge(2, 4, 'Match two expressions for every x')


def strategy(key, body, badges=''):
    """One strategy card. The id is the anchor that other sheets link to."""
    st = STRAT[key]
    return ('<div class="ref-rule ess" id="' + st['id'] + '"><div class="ref-rule-line"><span class="rtag">Strategy ' + str(st['n']) +
            '</span><span class="rname">' + st['name'] + '</span>' + badges + '</div>\n' + body.strip('\n') + '\n</div>\n')


def frow(label, math_):
    return '<div class="frow"><div class="flabel">' + label + '</div><div class="fmath">' + math_ + '</div></div>\n'


def ex(letter, kind, text):
    """An example, opened with the kind of question it shows."""
    return '<div class="ref-ex"><span class="exlab">Example ' + letter + '</span><strong>' + kind + '</strong> ' + text + '</div>\n'


def note(text):
    return '<div class="ref-note">' + text + '</div>\n'


def mistake(n, name, text):
    return ('<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake ' + str(n) + '</span><span class="rname">' +
            name + '</span></div><div class="ref-ex">' + text + '</div></div>\n')


def figslot(name):
    return '<div class="fig-slot" data-fig="' + name + '"></div>\n'


def lead(text):
    return '<p class="ref-lead">' + text + '</p>\n'


def fbox(*rows):
    return '<div class="fbox">\n' + ''.join(rows) + '</div>\n'


def mtable(head, rows):
    """A small table that lines up the parts of two sides, or the value of each answer choice.
    A cell written as (text, 'hit') is tinted: it is the part or the choice that matches."""
    h = '<div class="tbl-wrap"><table class="match"><thead><tr>' + ''.join('<th>' + c + '</th>' for c in head) + '</tr></thead><tbody>'
    for row in rows:
        h += '<tr>' + ''.join(('<td class="' + c[1] + '">' + c[0] + '</td>') if isinstance(c, tuple) else ('<td>' + c + '</td>') for c in row) + '</tr>'
    return h + '</tbody></table></div>'


def jump(key):
    """A link on this page to a strategy card."""
    return '<a class="jump" href="#' + STRAT[key]['id'] + '">' + STRAT[key]['short'] + '</a>'


def topic(url, name):
    return '<a href="' + url + '" ' + A_STYLE + '>' + name + '</a>'


# ---------------------------------------------------------------- TAB 1: THE FOUR STRATEGIES
FUNC_LINK = topic(FUNC_URL, 'Functions')
POLY_LINK = topic(POLY_URL, 'Polynomials and Factoring')
LINEAR_LINK = topic(LINEAR_URL, 'Linear Equations')
QUAD_LINK = topic(QUAD_URL, 'Quadratics')
CIRC_LINK = topic(CIRC_URL, 'Circle Equations')
PCT_LINK = topic(PCT_URL, 'Percentages')
MODEL_LINK = topic(MODEL_URL, 'Modeling and Scatterplots')
EXP_LINK = topic(EXP_URL, 'Exponents and Exponential Models')

CHOOSER = ('<div class="tbl-wrap"><table class="cases"><thead><tr><th>What you see in the question</th><th>A strategy to try</th></tr></thead><tbody>'
           '<tr><td>Letters in the answer choices, or a percent change with no starting amount</td><td class="fname">' + jump('pick') + '</td></tr>'
           '<tr><td>Two sides written in the same form, with the words <em>for every value of $x$</em>, <em>infinitely many solutions</em> or <em>no solution</em></td><td class="fname">' + jump('match') + '</td></tr>'
           '<tr><td>A constant to find, with a point, a solution or a function value that is given</td><td class="fname">' + jump('point') + '</td></tr>'
           '<tr><td>Answer choices that are numbers, points or equations you can test</td><td class="fname">' + jump('choices') + '</td></tr>'
           '</tbody></table></div>\n')

RULES = ''.join([
    r'''
<p class="ref-intro">Some SAT Math questions are quicker to answer with a strategy than with a full solution. This sheet covers four strategies that work across topics. Strategy 1 replaces letters with numbers you choose. Strategy 2 lines up two sides that are written in the same form. Strategy 3 finds a constant by substituting a point you know. Strategy 4 tests the answer choices in place of solving. Each one is another route to the same answer, and on some questions the algebra is quicker. The SAT Desmos sheets cover the calculator routes, so this sheet links to them and does not repeat them. As you practice, start by identifying the question type. Then decide whether a strategy, Desmos or algebra makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><strong>Three kinds of example:</strong> each strategy fits more than one kind of question, and Examples A to C show three of them.</span>''' + DZ_LEGEND + r'''</div>
<div class="ref-h">Which strategy fits?</div>
<p>Look at what the question gives you before you start the algebra. More than one strategy can work on a question, so use this table as a starting point.</p>
''' + CHOOSER,
    strategy('pick',
         lead(r'When the answer choices contain letters, you can choose simple numbers for the letters and work the question as arithmetic. Then put the same numbers into each choice. The choice that gives your result is the answer.') +
         fbox(frow('use it when', r'the choices are expressions with letters &nbsp;·&nbsp; a percent question gives no starting amount &nbsp;·&nbsp; the question asks which expression is equivalent'),
              frow('the steps', r'choose a number for each letter &nbsp;·&nbsp; work the question with those numbers &nbsp;·&nbsp; test each choice with the same numbers'),
              frow('numbers to choose', r'small and easy to compute with, such as $2$, $3$ or $5$. Avoid $0$ and $1$, because different expressions often give the same value there'),
              frow('for percents', r'start with $100$. Then each percent is a count out of $100$'),
              frow('if two choices match', r'choose new numbers and test those two choices again'),
              frow('when algebra is quicker', r'the question takes one short step, such as solving $3x + 5 = 20$')) +
         ex('A', 'Letters for the amounts.', r'A group buys $t$ tickets for a total of $d$ dollars. Which expression gives the cost, in dollars, of $9$ tickets at the same price? Choose $t = 3$ and $d = 12$. Then one ticket costs $4$ dollars, and $9$ tickets cost $36$ dollars. Now test each choice with the same numbers.' +
            mtable(['choice', 'with $t = 3$, $d = 12$'],
                   [[(r'$\dfrac{9d}{t}$', 'hit'), (r'$36$ ✓', 'hit')], [r'$\dfrac{9t}{d}$', r'$2.25$'], [r'$9dt$', r'$324$'], [r'$\dfrac{dt}{9}$', r'$4$']]) +
            r'Only the first choice gives $36$.') +
         ex('B', 'A percent change with no starting amount.', r'A price rises by $40\%$ and then falls by $25\%$. The final price is what percent of the original price? Start with $100$. After the increase the price is $140$. A decrease of $25\%$ takes away $35$, so the final price is $105$. That is $105\%$ of the original.') +
         ex('C', 'Which expression is equivalent.', r'Which expression is equivalent to $2(x - 4)^2 - 5(x - 4)$? Choose $x = 5$. The expression becomes $2(1)^2 - 5(1)$, which is $-3$. At $x = 5$, the choice $(x - 4)(2x - 13)$ gives $(1)(-3)$, which is $-3$. ✓ The choice $(x - 4)(2x - 5)$ gives $(1)(5)$, which is $5$, so it is not equivalent.') +
         note(r'One matching value does not prove that two expressions are equivalent, but one different value rules a choice out. That is why you test each choice. For percents, Rule 4 of ' + PCT_LINK + r' covers changes in a row, and Rule 6 covers percent sentences with letters. Desmos route: name the expression as a function, then enter each choice and compare.'),
         MOVE_NAME),
    strategy('match',
         lead(r'Some questions give two expressions that are equal for every value of $x$. Then the two sides are the same expression, so each part on one side has a mirror on the other side. Write both sides in the same form, line up the parts, and set each matching pair equal. The same idea reads a constant out of a standard form, such as vertex form or the equation of a circle.') +
         fbox(frow('use it when', r'the question says <em>for every value of $x$</em>, <em>infinitely many solutions</em> or <em>no solution</em> &nbsp;·&nbsp; an equation is given in a standard form'),
              frow('the steps', r'write both sides in the same form &nbsp;·&nbsp; line up the matching parts &nbsp;·&nbsp; set each pair equal'),
              frow('true for every $x$', r'$ax + b = cx + d$ for every value of $x$ means $a = c$ and $b = d$'),
              frow('no solution', r'the $x$ terms match and the constants do not: $a = c$ and $b \neq d$'),
              frow('a standard form', r'$y = 3(x + 2)^2 - 7$ mirrors $y = a(x - h)^2 + k$, so $a = 3$, $h = -2$ and $k = -7$'),
              frow('another route', r'an equation that is true for every $x$ is true at $x = 0$ and at $x = 1$, so you can also substitute a value, as in Strategy 3')) +
         ex('A', 'Expand, then line up the parts.', r'$(2x + 3)(ax - 5) = 8x^2 + bx - 15$ for every value of $x$, where $a$ and $b$ are constants. Expand the left side: $2ax^2 + (3a - 10)x - 15$. Now line up the parts.' +
            mtable(['part', 'left', 'right', 'so'],
                   [[r'$x^2$', r'$2a$', r'$8$', (r'$a = 4$', 'hit')], [r'$x$', r'$3a - 10$', r'$b$', (r'$b = 2$', 'hit')], ['constant', r'$-15$', r'$-15$', '✓']])) +
         ex('B', 'Infinitely many solutions.', r'The equation $4(x - 3) + 5x = kx + c$ has infinitely many solutions. Simplify the left side: $9x - 12$. The two sides have to be the same expression, so $k = 9$ and $c = -12$. With $k = 9$ and a different value of $c$, the equation has no solution.') +
         ex('C', 'A standard form.', r'A circle has the equation $(x - 6)^2 + (y + 1)^2 = 20$. The standard form is $(x - h)^2 + (y - k)^2 = r^2$.' +
            mtable(['standard form', 'this circle', 'so'],
                   [[r'$x - h$', r'$x - 6$', (r'$h = 6$', 'hit')], [r'$y - k$', r'$y + 1$', (r'$k = -1$', 'hit')], [r'$r^2$', r'$20$', (r'$r = \sqrt{20}$', 'hit')]]) +
            r'The center is $(6, -1)$.') +
         note(r'The topic sheets teach each form. Rule 4 of ' + FUNC_LINK + r' and Rule 3 of ' + POLY_LINK + r' cover equations that are true for every $x$. Rule 5 of ' + LINEAR_LINK + r' covers the number of solutions of a system. Rule 1 of ' + QUAD_LINK + r' covers vertex form, and Rule 1 of ' + CIRC_LINK + r' covers the circle. Desmos route: the badge opens the move for two expressions that are equal for every $x$.'),
         MOVE_MATCH),
    strategy('point',
         lead(r'An equation such as $y = kx + 1$ has two kinds of letters. The variables $x$ and $y$ change from point to point along the graph. The parameter $k$ is a constant: it has one value, and that value decides which line you have. When a question asks for a parameter, it usually gives a point on the graph as well. Substitute the $x$ and the $y$ of that point, and the parameter is the only letter left.') +
         figslot('r_param') +
         fbox(frow('variables', r'$x$ and $y$, or $t$ and $P$ in a model. They take many values, and each point on the graph is one pair'),
              frow('parameters', r'the letters a question calls <em>constants</em>, such as $a$, $b$, $c$ or $k$. Each has one value'),
              frow('the steps', r'find a point the question gives &nbsp;·&nbsp; substitute its $x$ and its $y$ &nbsp;·&nbsp; solve for the parameter'),
              frow('how many points', r'usually one point for each parameter. Two parameters need two points, which give two equations'),
              frow('points in disguise', r'$f(3) = 7$ is the point $(3, 7)$ &nbsp;·&nbsp; an $x$-intercept of $4$ is $(4, 0)$ &nbsp;·&nbsp; a $y$-intercept of $-2$ is $(0, -2)$ &nbsp;·&nbsp; a solution of an equation makes it true'),
              frow('an easy point', r'a point with $x = 0$ often gives one parameter in a single step')) +
         ex('A', 'One parameter, one point.', r'The graph shows $y = kx + 1$ for $k = 1$, $k = 2$ and $k = 3$. Each value of $k$ gives a different line, and one of them passes through $(2, 5)$. Substitute $x = 2$ and $y = 5$: $5 = 2k + 1$, so $k = 2$.') +
         ex('B', 'Two parameters, two points.', r'The graph of $y = ax^2 + bx$ passes through $(1, 5)$ and $(2, 16)$, where $a$ and $b$ are constants. The first point gives $a + b = 5$. The second point gives $4a + 2b = 16$, so $2a + b = 8$. Subtract the first equation from this one: $a = 3$. Then $b = 2$.') +
         ex('C', 'A point in disguise.', r'In the equation $x^2 + kx - 6 = 0$, $k$ is a constant, and $x = 3$ is a solution. A solution makes the equation true, so substitute $x = 3$: $9 + 3k - 6 = 0$. Then $3k = -3$, so $k = -1$.') +
         note(r'Models work the same way: a sentence such as <em>after $6$ hours there were $52$ thousand</em> is a point. Rule 7 of ' + MODEL_LINK + r' and Rule 8 of ' + EXP_LINK + r' find a constant from a given value. Desmos route: a slider shows how a parameter moves the graph, and a tilde can fit the parameters to the points.'),
         MOVE_SLIDER + MOVE_TILDE),
    strategy('choices',
         lead(r'A multiple-choice question gives you four candidates, and one of them is correct. When the choices are numbers, points or equations, you can test them in the question in place of solving it. This often helps when the algebra is long, or when solving could add a result that does not work in the original equation.') +
         fbox(frow('use it when', r'the choices are numbers you can substitute &nbsp;·&nbsp; the choices are points or equations &nbsp;·&nbsp; the algebra looks long'),
              frow('the steps', r'read what the choices stand for &nbsp;·&nbsp; substitute a choice into the question &nbsp;·&nbsp; stop when one works'),
              frow('where to start', r'number choices are usually listed in order. Start with a middle one. If the result is too large or too small, you know which way to move'),
              frow('choices that are equations', r'test one point in each choice and cross out the ones that fail. If more than one choice is left, test another point'),
              frow('test the original', r'use the question as it is printed, not a line of your own work'),
              frow('when solving is quicker', r'the question takes one or two short steps, or it is a student-produced response, which has no choices to test')) +
         ex('A', 'A value in an equation.', r'$\dfrac{x + 20}{x - 4} = 4$, and the choices are $6$, $9$, $12$ and $16$. Start with a middle choice. At $x = 9$ the left side is $\dfrac{29}{5}$, which is not $4$. At $x = 12$ the left side is $\dfrac{32}{8}$, which is $4$. ✓') +
         ex('B', 'A word problem.', r'A jar holds $40$ coins. Each coin is a nickel or a dime, and the total value is $275$ cents. How many dimes are in the jar? The choices are $10$, $15$, $20$ and $25$. Test $20$ dimes: that leaves $20$ nickels, and the value is $200 + 100 = 300$ cents. That is too much, so try fewer dimes. With $15$ dimes there are $25$ nickels, and the value is $150 + 125 = 275$ cents. ✓') +
         ex('C', 'The choices are equations.', r'A table gives the pairs $(1, 7)$, $(2, 13)$ and $(3, 23)$, and each choice is an equation. Test the pairs in each choice.' +
            mtable(['choice', 'at $x = 1$', 'at $x = 3$'],
                   [[r'$y = 6x + 1$', r'$7$', r'$19$'], [(r'$y = 2x^2 + 5$', 'hit'), (r'$7$', 'hit'), (r'$23$ ✓', 'hit')], [r'$y = 7x$', r'$7$', r'$21$'], [r'$y = x^2 + 6$', r'$7$', r'$15$']]) +
            r'The pair $(1, 7)$ fits all four choices, so it rules nothing out. The pair $(3, 23)$ fits only $y = 2x^2 + 5$.') +
         note(r'Testing a point in each choice is Strategy 3 in reverse: an equation is true at each point on its graph. Desmos route: name the function once, then enter each choice and compare.'),
         MOVE_NAME),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'choosing $0$ or $1$', r'At $x = 1$, the expressions $x$, $x^2$ and $x^3$ all equal $1$. At $x = 0$, each term that is a multiple of $x$ is $0$. Several choices can then give the same value, so choose a number such as $2$, $3$ or $5$.'),
    mistake(2, 'stopping at the first choice that works', r'With $x = 2$, both $2x$ and $x^2$ equal $4$. Test each choice. If two of them give your result, choose a new number and test those two again.'),
    mistake(3, 'changing the numbers partway', r'Use the same numbers in the question and in each choice. If you worked the question with $t = 3$, then $t = 3$ in the choices as well.'),
    mistake(4, 'answering with the final amount', r'Start with $100$ and increase it by $10\%$ twice: the result is $121$. If the question asks for the percent increase, the answer is $21\%$, not $121\%$ and not $20\%$.'),
    mistake(5, 'matching before the forms agree', r'In $3(x + 4) = ax + b$, the constant $b$ is not $4$. Expand first: $3x + 12 = ax + b$, so $a = 3$ and $b = 12$.'),
    mistake(6, 'solving for $x$ when the equation is true for every $x$', r'An equation that is true for every value of $x$ has no single $x$ to find. The question asks for the constants, so match the parts.'),
    mistake(7, 'swapping $x$ and $y$', r'The point $(2, 9)$ means $x = 2$ and $y = 9$. In $y = ax^2 + 1$ it gives $9 = 4a + 1$, so $a = 2$. Putting $9$ in place of $x$ uses the point backward.'),
    mistake(8, 'answering a different quantity', r'A question can ask for $a + b$ when you found $a$, or for the width when a choice is the length. After a value works, read the last line of the question again.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS (three kinds of question for each strategy)
RULE_PICK = r"choose a number for each letter &nbsp;·&nbsp; work the question &nbsp;·&nbsp; test each choice with the same numbers"
STEPS = [
 # ----- Strategy 1: pick a number
 {"ess": False, "strat": "pick", "name": "Strategy 1, Pick a number: letters in the answer choices",
  "rule": RULE_PICK,
  "say": r"The choices here contain three letters, so choose three numbers. Watch the units: one letter is in dollars and another is in cents. Easy numbers make the units easier to follow.",
  "prob": r"A parking garage charges an entry fee of $s$ dollars, plus $c$ cents for each minute. Which expression gives the total cost, in dollars, of parking for $n$ minutes?<br>A. $s + cn$<br>B. $\dfrac{s + cn}{100}$<br>C. $s + \dfrac{cn}{100}$<br>D. $100s + cn$",
  "sol": r"<strong>Given:</strong> letters in each choice, and a mix of dollars and cents.<br><strong>Step 1: choose numbers.</strong> Let $s = 5$, $c = 20$ and $n = 10$.<br><strong>Step 2: work the question.</strong> Ten minutes at $20$ cents each cost $200$ cents, which is $2$ dollars. With the entry fee, the total is $7$ dollars.<br><strong>Step 3: test each choice.</strong> A gives $5 + 200 = 205$. B gives $\dfrac{205}{100} = 2.05$. C gives $5 + \dfrac{200}{100} = 7$. ✓ D gives $500 + 200 = 700$.<br><strong>Answer:</strong> choice C.",
  "trap": r"Choice D is the total in cents. The question asks for dollars, so check the unit before you test the choices.",
  "micro": {"mc": True, "q": r"A club has $p$ members, and each member pays $d$ dollars a month. Choose $p = 2$ and $d = 3$. Which expression gives the total, in dollars, that the club collects in one year?",
            "opts": [r"$\dfrac{pd}{12}$", r"$12(p + d)$", r"$12pd$", r"$p + 12d$"], "correct": 2,
            "exp": r"Two members pay $3$ dollars a month each, so the club collects $6$ dollars a month and $72$ dollars a year. Only $12pd$ gives $72$. The other choices give $0.5$, $60$ and $38$."}},
 {"ess": False, "strat": "pick", "name": "Strategy 1, Pick a number: a percent change with no starting amount",
  "rule": r"start with $100$ &nbsp;·&nbsp; apply each change to the current amount &nbsp;·&nbsp; compare the result with $100$",
  "say": r"The question gives no starting count, so the answer does not depend on it. Choose $100$. The second change applies to the new amount, not to the original one.",
  "prob": r"The number of visitors to an aquarium increased by $20\%$ from January to February, and then decreased by $15\%$ from February to March. The number of visitors in March was what percent of the number in January? (Enter the number without the percent sign.)",
  "sol": r"<strong>Given:</strong> two percent changes and no starting amount.<br><strong>Step 1: choose a number.</strong> Let the January count be $100$.<br><strong>Step 2: the increase.</strong> $20\%$ of $100$ is $20$, so February has $120$ visitors.<br><strong>Step 3: the decrease.</strong> $15\%$ of $120$ is $18$, so March has $102$ visitors.<br><strong>Answer:</strong> $102$ out of $100$ is $102\%$.<br><strong>Check:</strong> with multipliers, $1.20 \times 0.85 = 1.02$. ✓",
  "trap": r"Adding the percents: $20 - 15 = 5$, which suggests $105\%$. The decrease is $15\%$ of the February count, $120$, not of the January count.",
  "micro": {"q": r"Start with $100$. Increase it by $50\%$, then decrease the result by $50\%$. The final value is", "accept": ["75"],
            "exp": r"The increase gives $150$. Half of $150$ is $75$, so the final value is $75$, not $100$."}},
 {"ess": False, "strat": "pick", "name": "Strategy 1, Pick a number: which expression is equivalent",
  "rule": r"choose a value of $x$ &nbsp;·&nbsp; evaluate the expression &nbsp;·&nbsp; evaluate each choice at the same $x$",
  "say": r"The question says $x > 2$, so choose a value that fits, such as $x = 3$. Compute the given expression first, then compute each choice.",
  "prob": r"Which expression is equivalent to $\dfrac{1}{x + 2} + \dfrac{1}{x - 2}$, for $x > 2$?<br>A. $\dfrac{2}{x^2 - 4}$<br>B. $\dfrac{1}{x}$<br>C. $\dfrac{x}{x^2 - 4}$<br>D. $\dfrac{2x}{x^2 - 4}$",
  "sol": r"<strong>Given:</strong> a sum of two fractions, and four expressions as choices.<br><strong>Step 1: choose a number.</strong> Let $x = 3$.<br><strong>Step 2: evaluate the expression.</strong> $\dfrac{1}{5} + \dfrac{1}{1}$ is $\dfrac{6}{5}$.<br><strong>Step 3: test each choice at $x = 3$.</strong> The denominator $x^2 - 4$ is $5$. A gives $\dfrac{2}{5}$. B gives $\dfrac{1}{3}$. C gives $\dfrac{3}{5}$. D gives $\dfrac{6}{5}$. ✓<br><strong>Answer:</strong> choice D.<br><strong>Check with algebra:</strong> the common denominator is $(x + 2)(x - 2)$, and the top is $(x - 2) + (x + 2)$, which is $2x$. ✓",
  "trap": r"Choosing a value the question does not allow. Here $x$ has to be greater than $2$, and $x = 2$ would make a denominator $0$.",
  "micro": {"q": r"To test whether $(x + 1)^2$ and $x^2 + 1$ are equivalent, let $x = 2$. The first expression equals $9$. The second expression equals", "accept": ["5"],
            "exp": r"$2^2 + 1 = 5$. The two values differ, so the expressions are not equivalent. One different value is enough to rule a choice out."}},
 # ----- Strategy 2: match the pattern
 {"ess": False, "strat": "match", "name": "Strategy 2, Match the pattern: expand, then line up the parts",
  "rule": r"write both sides in the same form &nbsp;·&nbsp; line up the matching parts &nbsp;·&nbsp; set each pair equal",
  "say": r"The equation is true for every value of $x$, so the two sides are the same expression. Expand the left side. Then match the constants first, because only one unknown appears there.",
  "prob": r"The equation $(5x + a)(x - 2) = 5x^2 + bx - 8$ is true for every value of $x$, where $a$ and $b$ are constants. What is the value of $b$?",
  "sol": r"<strong>Given:</strong> two sides that are equal for every value of $x$.<br><strong>Step 1: expand the left side.</strong> $5x^2 - 10x + ax - 2a$, which is $5x^2 + (a - 10)x - 2a$.<br><strong>Step 2: match the constants.</strong> $-2a = -8$, so $a = 4$.<br><strong>Step 3: match the $x$ terms.</strong> $b = a - 10$, so $b = -6$.<br><strong>Check:</strong> $(5x + 4)(x - 2) = 5x^2 - 6x - 8$. ✓",
  "trap": r"Answering $4$. That is the value of $a$, and the question asks for $b$.",
  "micro": {"q": r"$(x + 7)(x - 4) = x^2 + bx - 28$ for every value of $x$. Then $b =$", "accept": ["3"],
            "exp": r"Expand: $x^2 - 4x + 7x - 28$, which is $x^2 + 3x - 28$. The $x$ terms match when $b = 3$."}},
 {"ess": False, "strat": "match", "name": "Strategy 2, Match the pattern: infinitely many solutions",
  "rule": r"infinitely many solutions: the $x$ terms match and the constants match &nbsp;·&nbsp; no solution: the $x$ terms match and the constants differ",
  "say": r"A linear equation in one variable has infinitely many solutions when both sides simplify to the same expression. Simplify each side, then match the $x$ terms and the constants.",
  "prob": r"In the equation $6x + 2(ax - 5) = 14x + c$, $a$ and $c$ are constants. The equation has infinitely many solutions. What is the value of $a + c$?",
  "sol": r"<strong>Given:</strong> infinitely many solutions, so the two sides are the same expression.<br><strong>Step 1: simplify the left side.</strong> $6x + 2ax - 10$, which is $(6 + 2a)x - 10$.<br><strong>Step 2: match the $x$ terms.</strong> $6 + 2a = 14$, so $a = 4$.<br><strong>Step 3: match the constants.</strong> $c = -10$.<br><strong>Answer:</strong> $a + c = 4 + (-10)$, which is $-6$.",
  "trap": r"Matching $2a$ with $14$ and leaving out the $6x$. Collect the $x$ terms on each side before you match.",
  "micro": {"q": r"The equation $7x - 3 = ax + 9$ has no solution. Then $a =$", "accept": ["7"],
            "exp": r"With $a = 7$ the $x$ terms match, and the constants $-3$ and $9$ differ. No value of $x$ makes $7x - 3$ equal to $7x + 9$."}},
 {"ess": False, "strat": "match", "name": "Strategy 2, Match the pattern: read a standard form",
  "rule": r"vertex form: $y = a(x - h)^2 + k$ has its vertex at $(h, k)$ &nbsp;·&nbsp; circle: $(x - h)^2 + (y - k)^2 = r^2$ has its center at $(h, k)$",
  "say": r"Write the standard form above the equation you are given, and line up the parts. A plus sign inside the parentheses means the matching number is negative, because $x + 4$ is $x - (-4)$.",
  "prob": r"The function $g$ is defined by $g(x) = -3(x + 4)^2 + 17$. In the $xy$-plane, the vertex of the graph of $y = g(x)$ is $(h, k)$. What is the value of $h + k$?",
  "sol": r"<strong>Given:</strong> a quadratic function in vertex form.<br><strong>Step 1: write the pattern.</strong> $y = a(x - h)^2 + k$.<br><strong>Step 2: line up the parts.</strong> The part $x - h$ mirrors $x + 4$, so $h = -4$. The constant $k$ mirrors $17$, so $k = 17$.<br><strong>Answer:</strong> $h + k = -4 + 17$, which is $13$.<br><strong>Check:</strong> $g(-4) = -3(0)^2 + 17$, which is $17$. ✓",
  "trap": r"Reading $h = 4$ from $(x + 4)$, which gives $21$. The pattern has a minus sign, so $x + 4$ means $h = -4$.",
  "micro": {"q": r"A circle has the equation $(x - 7)^2 + (y + 2)^2 = 36$, and its center is $(h, k)$. Then $k =$", "accept": ["-2"],
            "exp": r"The pattern is $(y - k)^2$, and $y + 2$ is $y - (-2)$, so $k = -2$. The center is $(7, -2)$, and the radius is $6$."}},
 # ----- Strategy 3: run a point through
 {"ess": False, "strat": "point", "name": "Strategy 3, Run a point through: one parameter, one point",
  "rule": r"find a point the question gives &nbsp;·&nbsp; substitute its $x$ and its $y$ &nbsp;·&nbsp; solve for the parameter",
  "say": r"The letters $x$ and $y$ are variables. The letter $k$ is a parameter with one value. The point gives you a value for $x$ and a value for $y$, so after you substitute, $k$ is the only letter left.",
  "prob": r"In the equation $y = kx^2 - 13$, $k$ is a constant. In the $xy$-plane, the graph of the equation passes through the point $(4, 35)$. What is the value of $k$?",
  "sol": r"<strong>Given:</strong> one parameter, $k$, and one point on the graph.<br><strong>Step 1: substitute the point.</strong> $x = 4$ and $y = 35$ give $35 = k(4)^2 - 13$.<br><strong>Step 2: solve.</strong> $16k = 48$, so $k = 3$.<br><strong>Check:</strong> $3(16) - 13 = 35$. ✓",
  "trap": r"Swapping the coordinates. The point $(4, 35)$ means $x = 4$ and $y = 35$, so the $4$ is squared, not the $35$.",
  "micro": {"q": r"The line $y = 5x + b$ passes through the point $(4, 17)$. Then $b =$", "accept": ["-3"],
            "exp": r"Substitute $x = 4$ and $y = 17$: $17 = 20 + b$, so $b = -3$."}},
 {"ess": False, "strat": "point", "name": "Strategy 3, Run a point through: three parameters, a table of points",
  "rule": r"usually one point for each parameter &nbsp;·&nbsp; start with the point where $x = 0$",
  "say": r"Each column of the table is a point on the graph. There are three parameters, so use all three points. The column with $x = 0$ gives $c$ in one step. Then two equations are left for $a$ and $b$.",
  "prob": r"The table shows three values of $x$ and the corresponding values of $f(x)$, where $f(x) = ax^2 + bx + c$ and $a$, $b$ and $c$ are constants.<table class='vtab'><tr><th>$x$</th><td>$0$</td><td>$1$</td><td>$2$</td></tr><tr><th>$f(x)$</th><td>$-5$</td><td>$-4$</td><td>$3$</td></tr></table>What is the value of $a$?",
  "sol": r"<strong>Given:</strong> three parameters and three points.<br><strong>Step 1: use $x = 0$.</strong> $f(0) = c$, so $c = -5$.<br><strong>Step 2: use $x = 1$.</strong> $a + b - 5 = -4$, so $a + b = 1$.<br><strong>Step 3: use $x = 2$.</strong> $4a + 2b - 5 = 3$, so $4a + 2b = 8$ and $2a + b = 4$.<br><strong>Step 4: subtract.</strong> $(2a + b) - (a + b) = 4 - 1$, so $a = 3$. Then $b = -2$.<br><strong>Check:</strong> $3(2)^2 - 2(2) - 5 = 3$. ✓",
  "trap": r"Stopping after one point. One point gives one equation, and that is not enough for three parameters.",
  "micro": {"q": r"The function $f$ is defined by $f(x) = a \cdot 2^x$, and $f(3) = 56$. Then $a =$", "accept": ["7"],
            "exp": r"$f(3) = 56$ is the point $(3, 56)$. Substitute: $a \cdot 2^3 = 56$, so $8a = 56$ and $a = 7$."}},
 {"ess": False, "strat": "point", "name": "Strategy 3, Run a point through: a solution is a point",
  "rule": r"a solution of a system satisfies both equations &nbsp;·&nbsp; substitute it into each one",
  "say": r"The solution $(4, -2)$ is a point that lies on both lines. Substitute it into the first equation to find $a$, and into the second equation to find $b$. Keep the negative value of $y$ in parentheses.",
  "prob": r"$$ax + 3y = 14$$ $$5x - by = 26$$ In the system of equations above, $a$ and $b$ are constants. The solution to the system is $(4, -2)$. What is the value of $a + b$?",
  "sol": r"<strong>Given:</strong> two parameters, and one point that satisfies both equations.<br><strong>Step 1: the first equation.</strong> $a(4) + 3(-2) = 14$, so $4a - 6 = 14$ and $a = 5$.<br><strong>Step 2: the second equation.</strong> $5(4) - b(-2) = 26$, so $20 + 2b = 26$ and $b = 3$.<br><strong>Answer:</strong> $a + b = 8$.<br><strong>Check:</strong> $5(4) + 3(-2) = 14$ ✓ and $5(4) - 3(-2) = 26$. ✓",
  "trap": r"Writing $20 - 2b$ on the left side of the second equation. Subtracting $b(-2)$ adds $2b$.",
  "micro": {"q": r"The line $y = mx - 8$ has an $x$-intercept of $4$. Then $m =$", "accept": ["2"],
            "exp": r"An $x$-intercept of $4$ is the point $(4, 0)$. Substitute: $0 = 4m - 8$, so $m = 2$."}},
 # ----- Strategy 4: use the answer choices
 {"ess": False, "strat": "choices", "name": "Strategy 4, Use the answer choices: test a value in an equation",
  "rule": r"substitute a choice into the original equation &nbsp;·&nbsp; start with a middle value &nbsp;·&nbsp; stop when one works",
  "say": r"Solving this equation takes several steps: square both sides, solve a quadratic equation, then check each result. Testing a choice takes one substitution. Use the original equation, so a result that fits only the squared equation is ruled out as you go.",
  "prob": r"$$\sqrt{x + 14} = x - 6$$ What value of $x$ satisfies the equation above?<br>A. $2$<br>B. $5$<br>C. $11$<br>D. $18$",
  "sol": r"<strong>Given:</strong> four values to test.<br><strong>Test B, $x = 5$.</strong> The right side is $5 - 6$, which is negative. A square root is not negative, so $5$ does not work.<br><strong>Test C, $x = 11$.</strong> The left side is $\sqrt{25}$, which is $5$. The right side is $11 - 6$, which is $5$. ✓<br><strong>Answer:</strong> choice C.<br><strong>Why not A?</strong> At $x = 2$ the left side is $\sqrt{16}$, which is $4$, and the right side is $-4$. Squaring both sides hides that difference, so the algebra gives both $2$ and $11$, and only $11$ works.",
  "trap": r"Choosing $2$ because it solves the squared equation, $x + 14 = x^2 - 12x + 36$. Test each value in the equation as it is printed.",
  "micro": {"mc": True, "q": r"Which choice is a solution of $x^2 - 7x + 10 = 0$?", "opts": ["$1$", "$3$", "$5$", "$7$"], "correct": 2,
            "exp": r"At $x = 5$: $25 - 35 + 10 = 0$. ✓ The other choices give $4$, $-2$ and $10$."}},
 {"ess": False, "strat": "choices", "name": "Strategy 4, Use the answer choices: a word problem",
  "rule": r"read what the choices stand for &nbsp;·&nbsp; test a middle choice &nbsp;·&nbsp; use the result to decide which way to move",
  "say": r"Each choice is a possible width. For each one you can find the length and then the area, and compare the area with $90$. If the area is too large, try a smaller width.",
  "prob": r"A rectangular garden has a length that is $3$ feet more than twice its width. The area of the garden is $90$ square feet. What is the width of the garden, in feet?<br>A. $6$<br>B. $7.5$<br>C. $12$<br>D. $15$",
  "sol": r"<strong>Given:</strong> the choices are widths. For a width $w$, the length is $2w + 3$.<br><strong>Test B, $w = 7.5$.</strong> The length is $18$, and the area is $7.5 \times 18 = 135$. That is too large, so try a smaller width.<br><strong>Test A, $w = 6$.</strong> The length is $15$, and the area is $6 \times 15 = 90$. ✓<br><strong>Answer:</strong> choice A.<br><strong>Check with algebra:</strong> $w(2w + 3) = 90$ gives $2w^2 + 3w - 90 = 0$, which factors as $(2w + 15)(w - 6) = 0$. The positive solution is $w = 6$. ✓",
  "trap": r"Choice D is the length, $15$ feet. The question asks for the width, so read the last line again before you answer.",
  "micro": {"mc": True, "q": r"Two numbers have a sum of $20$ and a product of $96$. Which choice is the smaller of the two numbers?", "opts": ["$6$", "$8$", "$10$", "$12$"], "correct": 1,
            "exp": r"Test $8$: the other number is $12$, and $8 \times 12 = 96$. ✓ With $6$ the product is $84$, and with $10$ it is $100$. The choice $12$ is the larger number."}},
 {"ess": False, "strat": "choices", "name": "Strategy 4, Use the answer choices: the choices are points",
  "rule": r"test each choice in each condition &nbsp;·&nbsp; a solution has to pass both",
  "say": r"A solution of a system of inequalities makes both inequalities true. Substitute each point into both. Watch the symbols: $\geq$ allows the two sides to be equal, and $&lt;$ does not.",
  "prob": r"$$y \geq 3x - 4$$ $$y &lt; -x + 8$$ Which point $(x, y)$ is a solution to the system of inequalities above?<br>A. $(0, -5)$<br>B. $(2, 2)$<br>C. $(3, 5)$<br>D. $(5, 4)$",
  "sol": r"<strong>Given:</strong> four points and two conditions.<br><strong>Test A, $(0, -5)$.</strong> Is $-5 \geq -4$? No.<br><strong>Test B, $(2, 2)$.</strong> Is $2 \geq 2$? Yes. Is $2 &lt; 6$? Yes. ✓<br><strong>Test C, $(3, 5)$.</strong> Is $5 \geq 5$? Yes. Is $5 &lt; 5$? No.<br><strong>Test D, $(5, 4)$.</strong> Is $4 \geq 11$? No.<br><strong>Answer:</strong> choice B.",
  "trap": r"Choice C lies on the line $y = -x + 8$. The symbol $&lt;$ does not include the line, so C is not a solution.",
  "micro": {"mc": True, "q": r"Which equation has a graph that passes through the point $(2, 11)$?", "opts": ["$y = 3x + 5$", "$y = 5x + 3$", "$y = 2x + 11$", "$y = 11x + 2$"], "correct": 0,
            "exp": r"Substitute $x = 2$ into each choice. The values of $y$ are $11$, $13$, $15$ and $24$. Only $y = 3x + 5$ gives $11$."}},
]

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
FIT = ["Pick a number", "Match the pattern", "Run a point through", "Use the answer choices"]      # the choices of section A, in the order of the strategies
FLUENCY = [
 {"sec": "A. Which strategy fits?", "items": [
   {"mc": True, "q": r"A question describes a cost with the letters $n$ and $p$, and each answer choice is an expression in $n$ and $p$.", "opts": FIT, "correct": 0,
    "exp": r"Letters in the choices are the signal for picking numbers. Choose a value for $n$ and a value for $p$, work the question, and test each choice."},
   {"mc": True, "q": r"The equation $a(x + 2) + 3 = 5x + b$ is true for every value of $x$, and the question asks for $b$.", "opts": FIT, "correct": 1,
    "exp": r"The words <em>for every value of $x$</em> mean the two sides are the same expression. The left side is $ax + 2a + 3$, so $a = 5$ and $b = 13$."},
   {"mc": True, "q": r"The graph of $y = c \cdot 3^x$ passes through the point $(2, 45)$, and the question asks for $c$.", "opts": FIT, "correct": 2,
    "exp": r"A constant to find and a point on the graph: substitute the point. $45 = 9c$, so $c = 5$."},
   {"mc": True, "q": r"The equation is $\sqrt{x + 7} = x - 5$, and the choices are $2$, $5$, $9$ and $14$.", "opts": FIT, "correct": 3,
    "exp": r"The choices are numbers you can substitute. At $x = 9$ the left side is $\sqrt{16}$, which is $4$, and the right side is $4$."},
   {"mc": True, "q": r"A price rises by $10\%$ and then falls by $10\%$. No starting price is given, and the question asks for the percent change.", "opts": FIT, "correct": 0,
    "exp": r"A percent change with no starting amount: start with $100$. The price goes to $110$ and then to $99$, a decrease of $1\%$."},
   {"mc": True, "q": r"A system of two linear equations has no solution, and one coefficient is the constant $k$.", "opts": FIT, "correct": 1,
    "exp": r"No solution means the $x$ and $y$ terms match and the constants do not. Write both equations in the same form and line up the parts."},
   {"mc": True, "q": r"A table gives three pairs of values, and each answer choice is an equation.", "opts": FIT, "correct": 3,
    "exp": r"Test a pair from the table in each choice, and cross out the equations that fail."},
   {"mc": True, "q": r"The function $f$ is defined by $f(x) = ax + b$, with $f(0) = 4$ and $f(2) = 10$. The question asks for $a$.", "opts": FIT, "correct": 2,
    "exp": r"Two parameters and two points. $f(0) = 4$ gives $b = 4$. Then $f(2) = 10$ gives $2a + 4 = 10$, so $a = 3$."},
 ]},
 {"sec": "B. Pick a number", "items": [
   {"q": r"Start with $100$ and increase it by $30\%$. The result is", "accept": ["130"], "exp": r"$30\%$ of $100$ is $30$, and $100 + 30 = 130$."},
   {"q": r"Start with $100$. Increase it by $30\%$, then decrease the result by $10\%$. The final value is", "accept": ["117"], "exp": r"The increase gives $130$. Then $10\%$ of $130$ is $13$, and $130 - 13 = 117$."},
   {"q": r"$x$ is $25\%$ greater than $y$. Let $y = 100$. Then $y$ is what percent of $x$? (Enter the number without the percent sign.)", "accept": ["80"], "exp": r"With $y = 100$, $x = 125$. Then $\dfrac{100}{125} = 0.8$, which is $80\%$."},
   {"q": r"Let $x = 3$. The value of $\dfrac{x^2 + x}{x}$ is", "accept": ["4"], "exp": r"$\dfrac{9 + 3}{3} = 4$. The choice $x + 1$ also gives $4$ at $x = 3$."},
   {"q": r"A kayak travels $m$ miles in $h$ hours at a steady speed. Let $m = 3$ and $h = 2$. At this speed, the number of miles it travels in $6$ hours is", "accept": ["9"], "exp": r"$3$ miles in $2$ hours is $1.5$ miles each hour, and $6 \times 1.5 = 9$."},
   {"mc": True, "q": r"At $x = 3$, the expression $(x + 2)^2 - 4$ equals $21$. Which choice also equals $21$ at $x = 3$?", "opts": ["$x^2$", "$x^2 + 4$", "$x^2 - 4$", "$x^2 + 4x$"], "correct": 3,
    "exp": r"At $x = 3$ the choices give $9$, $13$, $5$ and $21$. Only $x^2 + 4x$ matches."},
 ]},
 {"sec": "C. Match the pattern", "items": [
   {"q": r"$3x + k = 3x + 11$ for every value of $x$. Then $k =$", "accept": ["11"], "exp": r"The $x$ terms already match, so the constants match: $k = 11$."},
   {"q": r"$(x + 4)(x + 5) = x^2 + bx + 20$ for every value of $x$. Then $b =$", "accept": ["9"], "exp": r"Expand: $x^2 + 5x + 4x + 20$, which is $x^2 + 9x + 20$."},
   {"q": r"$2(x + c) = 2x + 14$ for every value of $x$. Then $c =$", "accept": ["7"], "exp": r"Expand the left side: $2x + 2c$. The constants match when $2c = 14$."},
   {"q": r"The equation $ax - 6 = 4x + 2$ has no solution. Then $a =$", "accept": ["4"], "exp": r"With $a = 4$ the $x$ terms match, and the constants $-6$ and $2$ differ."},
   {"q": r"The vertex of the graph of $y = (x + 6)^2 - 1$ is $(h, k)$. Then $h =$", "accept": ["-6"], "exp": r"The pattern is $(x - h)^2$, and $x + 6$ is $x - (-6)$."},
   {"q": r"The circle $(x - 3)^2 + (y - 10)^2 = 64$ has a radius of", "accept": ["8"], "exp": r"The pattern has $r^2$ on the right side, so $r^2 = 64$ and $r = 8$."},
   {"q": r"The system $4x + 6y = 10$ and $2x + 3y = c$ has infinitely many solutions. Then $c =$", "accept": ["5"], "exp": r"Divide the first equation by $2$: $2x + 3y = 5$. The two equations are the same line when $c = 5$."},
 ]},
 {"sec": "D. Run a point through", "items": [
   {"q": r"The line $y = mx + 4$ passes through $(3, 19)$. Then $m =$", "accept": ["5"], "exp": r"$19 = 3m + 4$, so $3m = 15$."},
   {"q": r"The graph of $y = x^2 + c$ passes through $(2, 11)$. Then $c =$", "accept": ["7"], "exp": r"$11 = 4 + c$."},
   {"q": r"$f(x) = k \cdot 3^x$ and $f(2) = 36$. Then $k =$", "accept": ["4"], "exp": r"$f(2) = 36$ is the point $(2, 36)$. Then $9k = 36$."},
   {"q": r"The graph of $y = a(x - 1)^2$ passes through $(4, 18)$. Then $a =$", "accept": ["2"], "exp": r"$18 = a(3)^2$, so $9a = 18$."},
   {"q": r"$x = 2$ is a solution of $x^2 - kx + 12 = 0$. Then $k =$", "accept": ["8"], "exp": r"Substitute $x = 2$: $4 - 2k + 12 = 0$, so $2k = 16$."},
   {"q": r"The line $y = ax + b$ passes through $(0, 6)$ and $(2, 12)$. Then $a =$", "accept": ["3"], "exp": r"The point $(0, 6)$ gives $b = 6$. Then $12 = 2a + 6$, so $2a = 6$."},
 ]},
 {"sec": "E. Use the answer choices", "items": [
   {"mc": True, "q": r"Which choice is a solution of $x^2 + x = 42$?", "opts": ["$5$", "$6$", "$7$", "$8$"], "correct": 1,
    "exp": r"At $x = 6$: $36 + 6 = 42$. ✓ The other choices give $30$, $56$ and $72$."},
   {"mc": True, "q": r"Which choice is a solution of $\sqrt{2x + 15} = x$?", "opts": ["$-3$", "$3$", "$5$", "$15$"], "correct": 2,
    "exp": r"At $x = 5$: $\sqrt{25} = 5$. ✓ At $x = -3$ the left side is $\sqrt{9}$, which is $3$, not $-3$."},
   {"mc": True, "q": r"Which point lies on the graph of $y = x^2 - 3x$?", "opts": ["$(1, 2)$", "$(2, 2)$", "$(3, 3)$", "$(4, 4)$"], "correct": 3,
    "exp": r"At $x = 4$: $16 - 12 = 4$. ✓ At $x = 1$, $2$ and $3$ the values of $y$ are $-2$, $-2$ and $0$."},
   {"mc": True, "q": r"Twice a number, increased by $9$, equals $5$ times the number, decreased by $12$. Which choice is the number?", "opts": ["$7$", "$9$", "$11$", "$13$"], "correct": 0,
    "exp": r"Test $7$: $2(7) + 9 = 23$ and $5(7) - 12 = 23$. ✓"},
   {"mc": True, "q": r"Which equation has a graph that passes through both $(1, 4)$ and $(3, 10)$?", "opts": ["$y = 4x$", "$y = 2x + 2$", "$y = 3x + 1$", "$y = x + 3$"], "correct": 2,
    "exp": r"All four choices pass through $(1, 4)$, so test $(3, 10)$. At $x = 3$ the choices give $12$, $8$, $10$ and $6$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
FITS = "<strong>A strategy that fits:</strong> "
GAUNTLET = [
 {"ess": False, "strat": "pick", "type": "mc", "diff": "Easy",
  "stem": r"A wheel turns $p$ times in $s$ seconds. At this rate, which expression gives the number of turns the wheel makes in $m$ minutes?",
  "options": [r"$\dfrac{mp}{60s}$", r"$\dfrac{60ms}{p}$", r"$\dfrac{mps}{60}$", r"$\dfrac{60mp}{s}$"], "correct": 3,
  "sol": FITS + r"pick a number, because each choice contains the letters $p$, $s$ and $m$.<br><br><strong>Choose numbers.</strong> Let $p = 4$, $s = 10$ and $m = 2$.<br><strong>Work the question.</strong> The wheel turns $4$ times in each $10$ seconds. Two minutes is $120$ seconds, which is $12$ of those periods, so the wheel makes $48$ turns.<br><strong>Test each choice.</strong> A gives $\dfrac{8}{600}$. B gives $\dfrac{1200}{4} = 300$. C gives $\dfrac{80}{60}$. D gives $\dfrac{480}{10} = 48$. ✓",
  "trap": r"Choice A divides by $60$. There are $60$ seconds in a minute, so $m$ minutes is $60m$ seconds, and the $60$ belongs on top."},
 {"ess": False, "strat": "point", "type": "ne", "diff": "Easy",
  "stem": r"The function $f$ is defined by $f(x) = 2x^2 + c$, where $c$ is a constant. If $f(3) = 10$, what is the value of $c$?",
  "label": "$c =$", "accept": ["-8"],
  "sol": FITS + r"run a point through. $f(3) = 10$ is the point $(3, 10)$.<br><br>Substitute $x = 3$: $2(3)^2 + c = 10$, so $18 + c = 10$ and $c = -8$.<br><strong>Check:</strong> $18 - 8 = 10$. ✓",
  "trap": r"Entering $8$. The constant is negative, because $18$ has to come down to $10$."},
 {"ess": False, "strat": "choices", "type": "mc", "diff": "Easy",
  "stem": r"$$x^2 - 2x - 35 = 0$$ Which value is a solution to the equation above?",
  "options": ["$-35$", "$-7$", "$-5$", "$5$"], "correct": 2, "desmos": ["y=x^2-2x-35"],
  "sol": FITS + r"use the answer choices. Each choice is a value you can substitute.<br><br><strong>Test C, $x = -5$.</strong> $(-5)^2 - 2(-5) - 35$ becomes $25 + 10 - 35$, which is $0$. ✓<br><strong>The others.</strong> $x = -35$ gives $1260$, $x = -7$ gives $28$, and $x = 5$ gives $-20$.<br><strong>Check with algebra:</strong> $x^2 - 2x - 35 = (x - 7)(x + 5)$, so the solutions are $7$ and $-5$.",
  "trap": r"Choices B and D are the two solutions with their signs changed. The factor $(x - 7)$ gives $x = 7$, and the factor $(x + 5)$ gives $x = -5$."},
 {"ess": False, "strat": "match", "type": "ne", "diff": "Easy",
  "stem": r"$$5(x + a) - 2x = bx + 35$$ In the equation above, $a$ and $b$ are constants. If the equation is true for every value of $x$, what is the value of $a + b$?",
  "label": "$a + b =$", "accept": ["10"],
  "sol": FITS + r"match the pattern. The equation is true for every value of $x$.<br><br><strong>Simplify the left side.</strong> $5x + 5a - 2x$, which is $3x + 5a$.<br><strong>Match the $x$ terms.</strong> $b = 3$.<br><strong>Match the constants.</strong> $5a = 35$, so $a = 7$.<br><strong>Answer:</strong> $a + b = 10$.",
  "trap": r"Matching $a$ with $35$. The constant on the left side is $5a$, so expand before you match."},
 {"ess": False, "strat": "pick", "type": "mc", "diff": "Medium",
  "stem": r"A shop buys a lamp and marks its price up by $60\%$. Later, the shop sells the lamp at $25\%$ off the marked price. The sale price is what percent greater than the price the shop paid?",
  "options": [r"$15\%$", r"$20\%$", r"$35\%$", r"$120\%$"], "correct": 1,
  "sol": FITS + r"pick a number. No dollar amount is given.<br><br><strong>Choose a number.</strong> Let the shop pay $100$ dollars.<br><strong>The markup.</strong> $60\%$ of $100$ is $60$, so the marked price is $160$ dollars.<br><strong>The discount.</strong> $25\%$ of $160$ is $40$, so the sale price is $120$ dollars.<br><strong>Answer:</strong> $120$ is $20$ more than $100$, so the sale price is $20\%$ greater.",
  "trap": r"Choice C subtracts the percents: $60 - 25 = 35$. Choice D is the sale price as a percent of the cost, and the question asks how much greater it is."},
 {"ess": False, "strat": "match", "type": "ne", "diff": "Medium",
  "stem": r"$$3(4x - 5) = k(2x + 1) - 7$$ In the equation above, $k$ is a constant. If the equation has no solution, what is the value of $k$?",
  "label": "$k =$", "accept": ["6"],
  "sol": FITS + r"match the pattern. No solution means the $x$ terms match and the constants do not.<br><br><strong>Expand both sides.</strong> The left side is $12x - 15$. The right side is $2kx + k - 7$.<br><strong>Match the $x$ terms.</strong> $2k = 12$, so $k = 6$.<br><strong>Compare the constants.</strong> With $k = 6$ the right side is $12x - 1$. The constants $-15$ and $-1$ differ, so the equation has no solution. ✓",
  "trap": r"Stopping before you compare the constants. If they matched as well, the equation would have infinitely many solutions."},
 {"ess": False, "strat": "point", "type": "mc", "diff": "Medium", "fig": "p7",
  "stem": r"The graph of $y = ax^2 + c$ is shown above, where $a$ and $c$ are constants. The graph passes through the points $(0, 6)$ and $(2, -2)$. What is the value of $a$?",
  "options": ["$-2$", r"$-\dfrac{1}{2}$", "$2$", "$6$"], "correct": 0,
  "sol": FITS + r"run a point through. There are two parameters, and the graph gives two points.<br><br><strong>Use $(0, 6)$.</strong> $6 = a(0)^2 + c$, so $c = 6$.<br><strong>Use $(2, -2)$.</strong> $-2 = a(2)^2 + 6$, so $4a = -8$ and $a = -2$.<br><strong>Check:</strong> the parabola opens downward, which fits a negative value of $a$. ✓",
  "trap": r"Choice D is the value of $c$, not of $a$. Choice B comes from dividing $4$ by $-8$, and the equation $4a = -8$ gives $a = -8 \div 4$."},
 {"ess": False, "strat": "choices", "type": "mc", "diff": "Medium",
  "stem": r"Nora is $4$ years older than twice Leo's age. In $6$ years, the sum of their ages will be $46$. How old is Leo now?",
  "options": ["$8$", "$10$", "$12$", "$24$"], "correct": 1,
  "sol": FITS + r"use the answer choices. Each choice is a possible age for Leo.<br><br><strong>Test C, $12$.</strong> Nora is $2(12) + 4 = 28$. In $6$ years they are $18$ and $34$, and the sum is $52$. That is too large, so try a smaller age.<br><strong>Test B, $10$.</strong> Nora is $2(10) + 4 = 24$. In $6$ years they are $16$ and $30$, and the sum is $46$. ✓<br><strong>Check with algebra:</strong> $(L + 6) + (2L + 4 + 6) = 46$ gives $3L + 16 = 46$, so $L = 10$.",
  "trap": r"Choice D is Nora's age now. The question asks for Leo's age."},
 {"ess": False, "strat": "pick", "type": "mc", "diff": "Medium",
  "stem": r"Which expression is equivalent to $(x + 3)^2 - (x - 3)^2$?",
  "options": ["$0$", "$18$", "$12x$", "$2x^2 + 18$"], "correct": 2,
  "sol": FITS + r"pick a number, because the question asks for an equivalent expression.<br><br><strong>Choose a number.</strong> Let $x = 2$.<br><strong>Evaluate.</strong> $(5)^2 - (-1)^2 = 25 - 1$, which is $24$.<br><strong>Test each choice.</strong> A is $0$. B is $18$. C gives $12(2) = 24$. ✓ D gives $2(4) + 18 = 26$.<br><strong>Check with algebra:</strong> the squares expand to $x^2 + 6x + 9$ and $x^2 - 6x + 9$, and their difference is $12x$. ✓",
  "trap": r"Choice B comes from $9 + 9$, and choice A from cancelling each term. The middle terms are $6x$ and $-6x$, and subtracting $-6x$ adds $6x$."},
 {"ess": False, "strat": "point", "type": "ne", "diff": "Medium",
  "stem": r"The function $P$ is defined by $P(t) = c(2)^{t/3}$, where $c$ is a constant. It models the number of bacteria in a sample, in thousands, $t$ hours after the sample was collected. According to the model, there were $52$ thousand bacteria $6$ hours after the sample was collected. What is the value of $c$?",
  "label": "$c =$", "accept": ["13"],
  "sol": FITS + r"run a point through. The sentence about $6$ hours is the point $(6, 52)$.<br><br>Substitute $t = 6$ and $P = 52$: $c(2)^{6/3} = 52$. The exponent is $2$, so $4c = 52$ and $c = 13$.<br><strong>Check:</strong> $13(2)^2 = 52$. ✓",
  "trap": r"Reading $52$ as the value of $c$. The constant $c$ is the value of the model at $t = 0$, and $52$ is its value at $t = 6$."},
 {"ess": False, "strat": "match", "type": "ne", "diff": "Medium-hard",
  "stem": r"$$(ax + 3)^2 = 16x^2 + bx + 9$$ In the equation above, $a$ and $b$ are constants, and $a > 0$. If the equation is true for every value of $x$, what is the value of $b$?",
  "label": "$b =$", "accept": ["24"],
  "sol": FITS + r"match the pattern.<br><br><strong>Expand the left side.</strong> $(ax + 3)^2 = a^2x^2 + 6ax + 9$.<br><strong>Match the $x^2$ terms.</strong> $a^2 = 16$, and $a > 0$, so $a = 4$.<br><strong>Match the $x$ terms.</strong> $b = 6a$, so $b = 24$.<br><strong>Check:</strong> $(4x + 3)^2 = 16x^2 + 24x + 9$. ✓",
  "trap": r"Leaving out the middle term. The square of a sum has three terms, and here the middle one is $6ax$."},
 {"ess": False, "strat": "choices", "type": "mc", "diff": "Medium-hard",
  "stem": r"The table shows the value $V$, in dollars, of a tractor $t$ years after it was purchased.<table class='vtab'><tr><th>$t$</th><td>$0$</td><td>$2$</td><td>$4$</td></tr><tr><th>$V$</th><td>$12{,}000$</td><td>$7{,}680$</td><td>$4{,}915.20$</td></tr></table>Which equation gives $V$ in terms of $t$?",
  "options": [r"$V = 12{,}000 - 2{,}160t$", r"$V = 12{,}000(0.64)^t$", r"$V = 7{,}680(0.8)^t$", r"$V = 12{,}000(0.8)^t$"], "correct": 3,
  "sol": FITS + r"use the answer choices. Test the columns of the table in each equation.<br><br><strong>Test $t = 0$.</strong> Choices A, B and D give $12{,}000$. Choice C gives $7{,}680$, so cross it out.<br><strong>Test $t = 2$.</strong> A gives $12{,}000 - 4{,}320 = 7{,}680$. D gives $12{,}000(0.64) = 7{,}680$. B gives $12{,}000(0.4096) = 4{,}915.20$, so cross it out.<br><strong>Test $t = 4$.</strong> A gives $12{,}000 - 8{,}640 = 3{,}360$. D gives $12{,}000(0.4096) = 4{,}915.20$. ✓",
  "trap": r"Stopping after two columns. Choice A fits the first two columns of the table, and only the third column separates it from choice D."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": False, "strat": "pick", "type": "mc", "diff": "Medium-hard",
  "stem": r"The number $x$ is $p\%$ greater than the positive number $y$, where $p > 0$. Which expression gives $y$ in terms of $x$ and $p$?",
  "options": [r"$\dfrac{100x}{100 + p}$", r"$\dfrac{x(100 - p)}{100}$", r"$\dfrac{100x}{p}$", r"$x - \dfrac{p}{100}$"], "correct": 0,
  "sol": FITS + r"pick a number. Choose $y$ and $p$ first, because $x$ depends on them.<br><br><strong>Choose numbers.</strong> Let $y = 100$ and $p = 25$. Then $x$ is $25\%$ greater than $100$, so $x = 125$.<br><strong>Test each choice with $x = 125$ and $p = 25$.</strong> The result should be $100$. A gives $\dfrac{12{,}500}{125} = 100$. ✓ B gives $\dfrac{125(75)}{100} = 93.75$. C gives $\dfrac{12{,}500}{25} = 500$. D gives $125 - 0.25 = 124.75$.<br><strong>Check with algebra:</strong> $x = y\left(1 + \dfrac{p}{100}\right)$, so $y = \dfrac{100x}{100 + p}$. ✓",
  "trap": r"Choice B takes $p\%$ off $x$. An increase of $25\%$ is not undone by a decrease of $25\%$, because the decrease is taken from a larger number."},
 {"ess": False, "strat": "match", "type": "ne", "diff": "Medium-hard",
  "stem": r"$$\dfrac{2}{3}x - \dfrac{1}{2}y = 4$$ $$ax - 3y = c$$ In the system of equations above, $a$ and $c$ are constants. If the system has infinitely many solutions, what is the value of $a + c$?",
  "label": "$a + c =$", "accept": ["28"],
  "sol": FITS + r"match the pattern. Infinitely many solutions means the two equations describe the same line.<br><br><strong>Write both in the same form.</strong> The second equation has $-3y$. In the first equation the $y$ term is $-\dfrac{1}{2}y$, so multiply the first equation by $6$: $4x - 3y = 24$.<br><strong>Line up the parts.</strong> The equations $4x - 3y = 24$ and $ax - 3y = c$ match when $a = 4$ and $c = 24$.<br><strong>Answer:</strong> $a + c = 28$.",
  "trap": r"Matching before the forms agree. Setting $a$ equal to $\dfrac{2}{3}$ compares two equations whose $y$ terms are not yet the same."},
 {"ess": False, "strat": "choices", "type": "mc", "diff": "Medium-hard",
  "stem": r"$$y = x^2 - 5x + 3$$ $$y = x - 2$$ Which ordered pair $(x, y)$ is a solution to the system of equations above?",
  "options": ["$(0, -2)$", "$(1, -1)$", "$(3, 1)$", "$(4, 2)$"], "correct": 1, "desmos": ["y=x^2-5x+3", "y=x-2"],
  "sol": FITS + r"use the answer choices. A solution has to satisfy both equations.<br><br><strong>Test the line first.</strong> All four points satisfy $y = x - 2$, so the line rules nothing out.<br><strong>Test the parabola.</strong> At $x = 0$, $x^2 - 5x + 3$ is $3$, not $-2$. At $x = 1$ it is $1 - 5 + 3$, which is $-1$. ✓ At $x = 3$ it is $-3$, not $1$. At $x = 4$ it is $-1$, not $2$.<br><strong>Check with algebra:</strong> $x^2 - 5x + 3 = x - 2$ gives $x^2 - 6x + 5 = 0$, so $x = 1$ or $x = 5$. The pair with $x = 1$ is $(1, -1)$. ✓",
  "trap": r"Testing a point in one equation only. Each of the four points lies on the line, so the parabola decides."},
 {"ess": False, "strat": "pick", "type": "ne", "diff": "Hard",
  "stem": r"The radius of a circle is increased by $20\%$. By what percent does the area of the circle increase? (Enter the number without the percent sign.)",
  "label": "Percent increase $=$", "accept": ["44"],
  "sol": FITS + r"pick a number. No radius is given.<br><br><strong>Choose a number.</strong> Let the radius be $10$. The area is $\pi(10)^2$, which is $100\pi$.<br><strong>Apply the change.</strong> The new radius is $12$, and the new area is $\pi(12)^2$, which is $144\pi$.<br><strong>Compare.</strong> The area rose from $100\pi$ to $144\pi$, an increase of $44\%$.<br><strong>Check:</strong> the radius is multiplied by $1.2$, so the area is multiplied by $1.2^2 = 1.44$. ✓",
  "trap": r"Answering $20$ or $40$. The radius is squared in the area formula, so the area is multiplied by $1.2$ twice."},
 {"ess": False, "strat": "point", "type": "ne", "diff": "Hard",
  "stem": r"In the $xy$-plane, the graph of $y = a(x - 3)^2 + k$ passes through the points $(1, 11)$ and $(4, -4)$, where $a$ and $k$ are constants. What is the value of $k$?",
  "label": "$k =$", "accept": ["-9"],
  "sol": FITS + r"run a point through. Two parameters need two points.<br><br><strong>Use $(1, 11)$.</strong> $11 = a(1 - 3)^2 + k$, so $4a + k = 11$.<br><strong>Use $(4, -4)$.</strong> $-4 = a(4 - 3)^2 + k$, so $a + k = -4$.<br><strong>Subtract.</strong> $(4a + k) - (a + k) = 11 - (-4)$, so $3a = 15$ and $a = 5$. Then $k = -4 - 5$, which is $-9$.<br><strong>Check:</strong> $5(4) - 9 = 11$ ✓ and $5(1) - 9 = -4$. ✓",
  "trap": r"Reading the vertex from the two points. Neither point is the vertex, which is at $(3, k)$. Each point gives one equation in $a$ and $k$."},
 {"ess": False, "strat": "match", "type": "ne", "diff": "Hard",
  "stem": r"$$\dfrac{8x^2 + 14x - 9}{ax - 1} = 4x + b$$ In the equation above, $a$ and $b$ are constants. The equation is true for every value of $x$ other than $\dfrac{1}{a}$. What is the value of $a + b$?",
  "label": "$a + b =$", "accept": ["11"],
  "sol": FITS + r"match the pattern, after the fraction is cleared.<br><br><strong>Clear the fraction.</strong> $8x^2 + 14x - 9 = (ax - 1)(4x + b)$.<br><strong>Expand the right side.</strong> $4ax^2 + (ab - 4)x - b$.<br><strong>Match the $x^2$ terms.</strong> $4a = 8$, so $a = 2$.<br><strong>Match the constants.</strong> $-b = -9$, so $b = 9$.<br><strong>Check the $x$ terms.</strong> $ab - 4 = 18 - 4$, which is $14$. ✓<br><strong>Answer:</strong> $a + b = 11$.",
  "trap": r"Starting with long division. Multiplying both sides by $(ax - 1)$ turns the question into a match of three parts."},
]

# ---------------------------------------------------------------- TAB 6: EXIT TICKET (one question for each strategy)
EXIT = [
 {"q": r"Which expression gives the number of minutes in $d$ days and $h$ hours?", "opts": ["$24d + 60h$", "$60d + 24h$", "$1440(d + h)$", "$60(24d + h)$"], "correct": 3,
  "exp": r"Pick numbers: let $d = 1$ and $h = 2$. That is $26$ hours, which is $1560$ minutes. Only $60(24d + h)$ gives $1560$. The other choices give $144$, $108$ and $4320$."},
 {"q": r"The equation $6(x + a) = bx + 54$ is true for every value of $x$, where $a$ and $b$ are constants. What is the value of $a$?", "opts": ["$6$", "$9$", "$48$", "$54$"], "correct": 1,
  "exp": r"Match the pattern: the left side is $6x + 6a$. The $x$ terms give $b = 6$, and the constants give $6a = 54$, so $a = 9$."},
 {"q": r"In the $xy$-plane, the graph of $y = ax^2 + 2$ passes through the point $(3, 20)$, where $a$ is a constant. What is the value of $a$?", "opts": ["$2$", "$3$", "$6$", "$18$"], "correct": 0,
  "exp": r"Run the point through: $20 = a(3)^2 + 2$, so $9a = 18$ and $a = 2$."},
 {"q": r"Which value of $x$ satisfies $\dfrac{x + 9}{x - 1} = 3$?", "opts": ["$3$", "$5$", "$6$", "$12$"], "correct": 2,
  "exp": r"Use the answer choices: at $x = 6$ the left side is $\dfrac{15}{5}$, which is $3$. ✓ The other choices give $6$, $\dfrac{14}{4}$ and $\dfrac{21}{11}$."},
]

# ---------------------------------------------------------------- FIGURES (coordinate graphs, drawn by the shell's graphSVG)
# Figure text is plain SVG and not MathJax, so a minus sign is typed as the character and a point label is plain text.
FIGS_JS = r'''var FIGS = {
    r_param: { xmin: -2, xmax: 5, ymin: -2, ymax: 9, w: 330, h: 250, alt: 'three lines through (0, 1): y = x + 1, y = 2x + 1 and y = 3x + 1; only the middle line, with k = 2, passes through the marked point (2, 5)',
        lines: [{ m: 1, b: 1, cls: 'dash' }, { m: 2, b: 1 }, { m: 3, b: 1, cls: 'dash' }],
        points: [{ x: 2, y: 5, label: '(2, 5)', dx: 9, dy: 10 }],
        labels: [{ x: 2.4, y: 8.2, text: 'k = 3', dx: -40, dy: 4, cls: 'sm' }, { x: 3.6, y: 8.2, text: 'k = 2', dx: 8, dy: 4, cls: 'sm' }, { x: 4.2, y: 5.2, text: 'k = 1', dx: -5, dy: 24, cls: 'sm' }] },
    p7: { xmin: -4, xmax: 4, ymin: -5, ymax: 8, w: 330, h: 308, grid: { step: 1, label: 2, nudge: { '2': 6, '-2': -6 } }, alt: 'a parabola on a grid that opens downward, with its highest point at (0, 6); it passes through the marked points (0, 6) and (2, -2)',
        curves: [{ f: function(x) { return -2 * x * x + 6; }, from: -4, to: 4 }],
        points: [{ x: 0, y: 6 }, { x: 2, y: -2 }] }
};
function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }'''
N_FIGS = 2

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The four strategies share one idea: <strong>before you start the algebra, look at what the question gives you.</strong> '
              r'Letters in the choices, two sides in the same form, a point on a graph, and choices you can test are each a signal. '
              r'The steps below take the strategies in order, with three kinds of question for each one.')
TAB2_HOW = ('The walkthrough gives each kind of question a worked example, a common mistake to watch for, and a short check for understanding. '
            'Try each problem on paper before you reveal the solution.')
TAB3_TOOLBAR = ('There is no time limit here. Section A asks which strategy fits a question. More than one can work, so choose the one that fits most directly. '
                'In sections B to E, type each answer as a number or select a choice. Negative answers need the minus sign. '
                'Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Twelve SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. One includes a graph. '
              r'The questions are mixed, so the first step is to choose an approach. Look for letters in the choices, two sides in the same form, a point you can substitute, or choices you can test. '
              r'A student-produced response has no choices to test, so it calls for another strategy or for algebra. '
              r'Each solution names a strategy that fits and shows how it works. Often more than one route leads to the answer, so compare your route with the one shown. '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it, and <em>Load into Desmos</em> places a question&#39;s equations in the graph when it has them.')
TAB5_INTRO = (r'These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. '
              r'Each one uses a strategy from this sheet with a second idea (a letter that depends on the others, fractions to clear before you match, '
              r'a system where one equation rules nothing out, an area that depends on the square of a length, two parameters with two points, a rational expression). '
              r'Work each one, then check it right away. After you check, a chip names a strategy that fits. '
              r'Focus on understanding why each approach works, even when your first attempt needs adjusting.')
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time a question looks long. Make it an if-then. '
                   r'(Shape: “When the answer choices contain letters, I ______ before I start the algebra.”)')

# The shell draws lines, dashed segments, points, polygons. This sheet adds: general
# function curves (with gaps), polylines, horizontal and vertical dashed lines, thick
# domain/range highlights on the axes, and an optional labeled grid.
CURVES_JS = r'''    (o.curves || []).forEach(function(c) {
        // y = a x^2 + b x + c, or any function c.f, sampled across [from, to] and split at gaps
        var fn = c.f || function(x) { return c.a * x * x + c.b * x + c.c; };
        var x0 = (c.from != null ? c.from : xmin), x1 = (c.to != null ? c.to : xmax);
        var n = 240, run = [], runs = [], band = 2 * (ymax - ymin);
        for (var i = 0; i <= n; i++) {
            var x = x0 + (x1 - x0) * i / n, y = fn(x);
            if (!isFinite(y) || y < ymin - band || y > ymax + band) { if (run.length) { runs.push(run); run = []; } continue; }
            run.push(X(x).toFixed(1) + ',' + Y(y).toFixed(1));
        }
        if (run.length) runs.push(run);
        runs.forEach(function(r) { if (r.length > 1) s += '<polyline class="' + (c.cls || 'ln') + '" clip-path="url(#clip' + id + ')" points="' + r.join(' ') + '"/>'; });
        if (c.label) s += '<text class="it" x="' + (X(c.lx) + (c.dx || 0)) + '" y="' + (Y(c.ly) + (c.dy || 0)) + '">' + c.label + '</text>';
    });
    (o.polylines || []).forEach(function(c) {
        s += '<polyline class="' + (c.cls || 'ln') + '" points="' + c.pts.map(function(p) { return X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }).join(' ') + '"/>';
        if (c.label) s += '<text class="it" x="' + (X(c.lx) + (c.dx || 0)) + '" y="' + (Y(c.ly) + (c.dy || 0)) + '">' + c.label + '</text>';
    });
    (o.hlines || []).forEach(function(l) {
        s += '<line class="' + (l.cls || 'dash') + '" x1="' + X(xmin) + '" y1="' + Y(l.y) + '" x2="' + X(xmax) + '" y2="' + Y(l.y) + '"/>';
        if (l.label) s += '<text class="it" x="' + (X(l.lx != null ? l.lx : xmin) + (l.dx || 0)) + '" y="' + (Y(l.y) + (l.dy || -5)) + '">' + l.label + '</text>';
    });
    (o.vlines || []).forEach(function(l) {
        s += '<line class="' + (l.cls || 'dash') + '" x1="' + X(l.x) + '" y1="' + Y(ymin) + '" x2="' + X(l.x) + '" y2="' + Y(ymax) + '"/>';
        if (l.label) s += '<text class="it" x="' + (X(l.x) + (l.dx || 5)) + '" y="' + (Y(l.ly != null ? l.ly : ymax) + (l.dy || 12)) + '">' + l.label + '</text>';
    });
    (o.thick || []).forEach(function(t) {
        s += '<line class="dom" x1="' + X(t.x1) + '" y1="' + Y(t.y1) + '" x2="' + X(t.x2) + '" y2="' + Y(t.y2) + '"/>';
    });
'''

GRID_JS = r'''    if (o.grid) {
        var gs = o.grid.step || 1, gl = o.grid.label || 0, gn = o.grid.nudge || {}, k;   // nudge: move one x-axis number sideways, in pixels, where the curve would cross it
        for (k = Math.ceil(xmin / gs); k * gs <= xmax + 1e-9; k++) s += '<line class="grid" x1="' + X(k * gs) + '" y1="' + Y(ymin) + '" x2="' + X(k * gs) + '" y2="' + Y(ymax) + '"/>';
        for (k = Math.ceil(ymin / gs); k * gs <= ymax + 1e-9; k++) s += '<line class="grid" x1="' + X(xmin) + '" y1="' + Y(k * gs) + '" x2="' + X(xmax) + '" y2="' + Y(k * gs) + '"/>';
        if (gl && ymin <= 0 && ymax >= 0) for (k = Math.ceil(xmin / gl); k * gl <= xmax - 0.5; k++) if (k !== 0) s += '<text class="sm" text-anchor="middle" x="' + (X(k * gl) + (gn[k * gl] || 0)) + '" y="' + (Y(0) + 14) + '">' + (k * gl < 0 ? '−' + (-k * gl) : k * gl) + '</text>';
        if (gl && xmin <= 0 && xmax >= 0) for (k = Math.ceil(ymin / gl); k * gl <= ymax - 0.5; k++) if (k !== 0) s += '<text class="sm" text-anchor="end" x="' + (X(0) - 5) + '" y="' + (Y(k * gl) + 4) + '">' + (k * gl < 0 ? '−' + (-k * gl) : k * gl) + '</text>';
    }
'''

# figure classes on top of the shell's figure styles; the fig-row rules match sheet 3
FIG_RULES = [
    ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }",
    ".fig .grid { stroke: rgba(45,45,45,0.13); stroke-width: 1; }",
    ".fig .dom { stroke: #BC6C26; stroke-width: 6; stroke-linecap: round; opacity: 0.5; }",
    ".fig text.sm { font-family: 'Inter', sans-serif; font-size: 11px; font-style: normal; fill: #5A5A5A; }",
]
FIG_CSS = '\n'.join(FIG_RULES) + r'''
.fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-start; justify-content: center; margin: 4px 0 10px; }
.fig-row .fig { margin: 4px 0; }
.ref-page .fig-row { margin-left: 24px; }
.ref-ex .vtab { margin: 2px 0 8px; }
@media (max-width: 768px) { .ref-page .fig-row { margin-left: 0; } }'''
# the same figure styles, on one line, for the downloaded results report (which has its own style block)
REPORT_FIG_CSS = (".fig{display:block;margin:4px 0 10px;max-width:100%;height:auto}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln{stroke:#21442B;stroke-width:2;fill:none}"
                  ".fig .dash{stroke:#8B6914;stroke-width:1.4;stroke-dasharray:5 4;fill:none}.fig .pt{fill:#21442B}.fig .shade{fill:rgba(221,162,94,0.25);stroke:none}"
                  ".fig text{font-family:\"Times New Roman\",Georgia,serif;font-size:13px;fill:#2D2D2D}.fig text.it{font-style:italic}" +
                  ''.join(re.sub(r'\s*([{};:,])\s*', r'\1', r).replace(';}', '}') for r in FIG_RULES))

# This sheet's own styles: the match table (parts lined up, or the value of each choice), the links to a
# strategy card, and room above a card when a link scrolls to it.
STRATEGY_CSS = r'''.ref-ex .tbl-wrap { display: block; margin: 8px 0 8px; }
table.match { border-collapse: separate; border-spacing: 0; border: 1.5px solid var(--gold-light); border-radius: 10px; overflow: hidden; background: #FFFCF6; line-height: 1.5; }
table.match th { font-family: 'Inter', sans-serif; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.7px; color: #A8894F; text-align: left; padding: 7px 16px; background: var(--gold-pale); border-bottom: 1.5px solid var(--gold-light); white-space: nowrap; }
table.match td { padding: 8px 16px; border-top: 1px solid #F1E6D2; vertical-align: middle; font-size: 17px; white-space: nowrap; }
table.match tbody tr:first-child td { border-top: none; }
table.match td.hit { background: rgba(57,134,78,0.10); color: var(--green-dark); font-weight: 600; }
a.jump { color: var(--green-dark); font-weight: 700; text-decoration: underline; text-decoration-color: var(--gold); text-underline-offset: 3px; }
a.jump:hover, a.jump:focus-visible { color: var(--copper); }
.ref-page .ref-h + p { margin-bottom: 6px; }
table.match th mjx-container[jax="SVG"] { font-size: 135%; }
@media (max-width: 768px) { table.match th, table.match td { padding: 6px 9px; } table.match td { font-size: 15.5px; } table.cases td.fname { white-space: normal; } }
@media (max-width: 380px) { table.match th { white-space: normal; } table.match th, table.match td { padding: 6px 7px; } }'''
REPORT_STRATEGY_CSS = '.chip.strat{background:#E3EFE6;color:#21442B}'

# The strategies as the page's scripts use them, and the script that opens a card from a link such as #match-the-pattern.
STRAT_JS = ('/* the four strategies: the short name on chips and in the tutor report, and the anchor of the card on tab 1 */\n'
            'var STRAT = ' + json.dumps({k: {'n': v['n'], 'name': v['short'], 'id': v['id']} for k, v in STRAT.items()}, ensure_ascii=False) + ';\n'
            "function stratName(k) { return STRAT[k] ? STRAT[k].name : ''; }\n")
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


def _clean(o):
    """Content strings may arrive with backslash+quote from r-strings; drop the backslash."""
    if isinstance(o, str): return o.replace('\\"', '"')
    if isinstance(o, list): return [_clean(v) for v in o]
    if isinstance(o, dict): return {k: _clean(v) for k, v in o.items()}
    return o

def js_data(name, data):
    return 'var ' + name + ' = ' + json.dumps(_clean(nw_all(data)), ensure_ascii=False).replace('</', '<\\/') + ';\n'

def sub1(src, pattern, repl, flags=0, count=1):
    new, n = re.subn(pattern, (repl if callable(repl) else (lambda m: repl)), src, count=count, flags=flags)
    if n != count:
        sys.exit('pattern not found (%d of %d): %r' % (n, count, pattern[:80]))
    return new

def replace_once(src, old, new):
    if src.count(old) != 1:
        sys.exit('expected exactly one occurrence (%d): %r' % (src.count(old), old[:100]))
    return src.replace(old, new)

def replace_n(src, old, new, n):
    if src.count(old) != n:
        sys.exit('expected %d occurrences (%d): %r' % (n, src.count(old), old[:100]))
    return src.replace(old, new)



def build(out=OUT):
    html = series_links.strip(open(SRC, encoding='utf-8').read())          # the shell carries its own links between sheets; start from the bare shell
    html = re.sub(r'\s*<p style="font-size:14px; margin-top:10px;">Ready for the next topic\?.*?</p>', '', html, flags=re.S)

    # --- header / titles / footer
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math Strategies</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math Strategies</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; FOUR STRATEGIES')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Strategies')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Strategies</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Four strategies</h2>')

    # --- tab 1 body
    start = html.index('<div class="ref-page">') + len('<div class="ref-page">')
    end = html.index('</div>\n    </div>\n\n    <!-- ============ TAB 2')
    html = html[:start] + nw(RULES).rstrip('\n') + '\n' + html[end:]

    # --- tab 2 intro card
    html = replace_once(html,
        '<p>Everything on the rules tab runs on one idea: <strong>a line is a starting value plus a constant rate.</strong> The intercept is where you start, the slope is how fast you move, and every SAT question about lines is asking you to find one of those two numbers, or to compare them across two lines.</p>',
        '<p>' + nw(TAB2_INTRO) + '</p>')
    html = replace_once(html,
        "The walkthrough below takes the rules one at a time, each with a worked example, the trap it pairs with, and a quick check. The starred steps are the essentials. Reading a rule isn't knowing it; the check is the point.",
        TAB2_HOW)

    # --- tab 3 toolbar
    html = replace_once(html,
        'Untimed. Fractions can be entered as 7/3 or 2.333; both count. Negative slopes need the minus sign.',
        TAB3_TOOLBAR)

    # --- tab 4 and tab 5 intro cards (whole paragraphs)
    html = sub1(html, r'(<div id="tab-gauntlet".*?<div class="card">\s*<p>)(.*?)(</p>)',
                lambda m: m.group(1) + nw(TAB4_INTRO) + m.group(3), flags=re.S)
    html = sub1(html, r'(<div id="tab-challenge".*?<div class="card">\s*<p>)(.*?)(</p>)',
                lambda m: m.group(1) + nw(TAB5_INTRO) + m.group(3), flags=re.S)

    # --- tab 6: takeaway prompt and the extra-reps card
    html = replace_once(html,
        'One sentence you will say to yourself the next time a line shows up. Make it an if-then. (Shape: “When a system question says no solution, I ______ before I touch the constants.”)',
        nw(TAKEAWAY_PROMPT))
    html = sub1(html,
        r'<p style="font-size:14px; margin-top:10px;">For skill-by-skill reps.*?</p>\s*<p style="font-size:14px; margin-top:10px;">For the calculator side.*?</p>',
        '<p style="font-size:14px; margin-top:10px;">For equations that are true for every value of $x$, see <a href="' + FUNC_URL + '" ' + A_STYLE + '>Functions &#8594;</a> and <a href="' + POLY_URL + '" ' + A_STYLE + '>Polynomials and Factoring &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For the calculator routes, including a slider for a constant and a tilde that fits constants to points, see <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a> and <a href="' + DESMOS2_URL + '" ' + A_STYLE + '>SAT Desmos 2: Next Steps &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Ready for the first topic? Start the series with <a href="' + FIRST_URL + '" ' + A_STYLE + '>' + FIRST_TITLE + ' &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)
    html = replace_once(html, 'var STEPS = [', STRAT_JS + 'var STEPS = [')

    # --- figures: FIGS and fig(), then the curve renderer, the grid and a clip path inside the shell's graphSVG
    start = html.index('var FIGS = {')
    tail = "function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }"
    end = html.index(tail) + len(tail)
    html = html[:start] + FIGS_JS + html[end:]
    html = replace_once(html,
        """    s += '<defs><marker id="' + id + '" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2D2D2D"/></marker></defs>';""",
        """    s += '<defs><marker id="' + id + '" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2D2D2D"/></marker>' +
        '<clipPath id="clip' + id + '"><rect x="' + X(xmin) + '" y="' + Y(ymax) + '" width="' + (X(xmax) - X(xmin)) + '" height="' + (Y(ymin) - Y(ymax)) + '"/></clipPath></defs>';""")
    html = replace_once(html, "    if (o.poly) {\n", GRID_JS + "    if (o.poly) {\n")
    html = replace_once(html, "    (o.lines || []).forEach(function(l) {\n", CURVES_JS + "    (o.lines || []).forEach(function(l) {\n")
    # axis names other than x and y stay possible, as on the other sheets that share these figure extensions
    html = replace_once(html, """(Y(0) + 15) + '">x</text>';""", """(Y(0) + 15) + '">' + (o.xl || 'x') + '</text>';""")
    html = replace_once(html, """(Y(ymax) + 6) + '">y</text>';""", """(Y(ymax) + 6) + '">' + (o.yl || 'y') + '</text>';""")
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS + '\n' + DZ_BADGE_CSS + '\n' + STRATEGY_CSS)

    # --- Skill Practice items can carry a figure; it sits between the question and the answer row
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report (practice, challenge and any Skill Practice rep that has one)
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, ": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '') + REPORT_STRATEGY_CSS).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- strategies in place of starred rules
    # the challenge chip: nothing before the answer is checked (choosing the approach is part of the question), then the strategy
    html = replace_once(html,
        """(p.ess ? '<span class="diff-chip dark star-chip" title="Uses a starred rule">&#9733; starred rule</span>' : '<span class="diff-chip dark" style="opacity:0.7" title="Uses an unstarred rule">extra</span>')""",
        """(st.checked && p.strat ? '<span class="diff-chip dark" title="A strategy that fits this question">' + stratName(p.strat) + '</span>' : '')""")
    # the scored practice list names the strategy beside the difficulty
    html = replace_once(html, """'Q' + (i+1) + ' (' + (p.diff || '') + '): your answer: '""",
                        """'Q' + (i+1) + ' (' + (p.diff || '') + (p.strat ? ', ' + stratName(p.strat) : '') + '): your answer: '""")
    # the tutor report: the strategy of each practice and challenge question, as a chip in the review list and a column in the tables
    html = replace_n(html, "starred: !!p.ess,", "starred: !!p.ess, strat: stratName(p.strat),", 2)
    html = replace_once(html, """(r.i.starred ? '<span class="chip star">&#9733; starred rule</span>' : '')""",
                        """(r.i.starred ? '<span class="chip star">&#9733; starred rule</span>' : '') + (r.i.strat ? '<span class="chip strat">' + esc(r.i.strat) + '</span>' : '')""")
    html = replace_n(html, "table(['#', 'Difficulty', 'Your answer', 'Correct', ''],", "table(['#', 'Difficulty', 'Strategy', 'Your answer', 'Correct', ''],", 2)
    html = replace_once(html, "row(['Q' + i.n + (i.starred ? ' &#9733;' : ''), esc(i.diff), ", "row(['Q' + i.n + (i.starred ? ' &#9733;' : ''), esc(i.diff), esc(i.strat), ")
    html = replace_once(html, "row(['C' + i.n + (i.starred ? ' &#9733;' : ''), esc(i.diff), ", "row(['C' + i.n + (i.starred ? ' &#9733;' : ''), esc(i.diff), esc(i.strat), ")
    html = replace_once(html, "table(['Step', 'Rule', '']", "table(['Step', 'Strategy', '']")
    # the stepper's hint: say when the next step starts a new strategy
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(STEPS[i + 1].strat !== s.strat ? 'Next: Strategy ' + STRAT[STEPS[i + 1].strat].n + ', ' + stratName(STEPS[i + 1].strat) + '.' : '')")
    html = replace_once(html, "Step 1 of 9", "Step 1 of %d" % len(STEPS))
    # a link to a strategy card opens tab 1 and scrolls to the card
    html = replace_once(html, "    setTimeout(function(){ typeset(); }, 80);\n}\n", "    setTimeout(function(){ typeset(); }, 80);\n}\n" + HASH_JS)

    # --- misc: storage key
    html = html.replace('sat-linear-sheet:rule', 'sat-strategies-sheet:rule')

    # --- LCC voice pass: visible shell and results-kit copy (the last entry renames a column for the Desmos sheets only)
    html = voice.apply(html, voice.SHELL[:-1], 'shell')

    dash = chr(8212)                                  # the em dash, written this way so this file contains none
    if dash in html:
        i = html.index(dash)
        sys.exit('em dash found: ' + html[max(0, i - 80):i + 40])
    html = series_links.apply(html, os.path.basename(OUT)[:-len('.html')])          # anchors, badges, links between sheets and question tags
    open(out, 'w', encoding='utf-8').write(html)
    print('wrote', out, len(html), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', N_FIGS, 'figures')


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
