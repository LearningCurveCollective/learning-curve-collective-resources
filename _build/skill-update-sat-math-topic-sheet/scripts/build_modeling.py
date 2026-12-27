#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-10-Modeling-and-Scatterplots.html from the linear-equations sheet's
shell. Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the
content swaps. This sheet covers models: what the slope and the intercept of a linear model mean,
direct variation, inverse variation, linear or exponential, scatterplots and the line of best fit,
the correlation coefficient with a line of best fit in Desmos (unstarred), and a constant in a model
with average rate of change (unstarred). All questions use original numbers.

Source: Tips 19, 20, 33, 56 and 57 of the prep book Torin assigns (question types only, new numbers),
plus his additions: reading a slope and an intercept in a word problem, and basic linear regression.
Linear Equations (Rule 3), Ratios, Rates and Proportions (Rules 3 and 5) and Exponents and Exponential Models (Rules 5 to 8) introduce slope as a
rate, the two variations and exponential models; this sheet puts them side by side as models and
links back to each.

It was copied from build_polynomials.py (the voice pass, figures carried into the tutor report, the
curve and grid extensions for coordinate graphs). New here: figure specs are Python dicts dumped to
JS (so the answer checker reads the same data that is drawn), first-quadrant scatterplots with a
grid that has its own step on each axis and axis titles, a `panels` figure (four small labelled
graphs for a "which graph" question, from build_ratios.py), captions under rules-tab figures, and
the shared Desmos badge beside a rule that has a calculator route.
Answer key: verify_modeling.py (same folder) recomputes every answer."""
import json, os, re, sys
from fractions import Fraction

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
OUT = ROOT + '/test-prep/sat/SAT-Math-10-Modeling-and-Scatterplots.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINEAR_URL = SITE + 'test-prep/sat/SAT-Math-1-Linear-Equations.html'
RATIOS_URL = SITE + 'test-prep/sat/SAT-Math-5-Ratios-Rates-Proportions.html'
PERCENT_URL = SITE + 'test-prep/sat/SAT-Math-6-Percentages.html'
EXPO_URL = SITE + 'test-prep/sat/SAT-Math-7-Exponents-and-Exponential-Models.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
DESMOS2_URL = SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-11-Inequalities-and-Absolute-Value.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Inequalities and Absolute Value'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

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
        return {k: (v if k in ('desmos', 'accept', 'fig', 'type', 'diff', 'sec') else nw_all(v)) for k, v in o.items()}
    return o


STAR = '<span class="star">&#9733;</span>'


def rule(n, name, ess, body, badges=''):
    tag = (STAR if ess else '') + 'Rule ' + str(n)
    return ('<div class="ref-rule' + (' ess' if ess else '') + '"><div class="ref-rule-line"><span class="rtag">' + tag +
            '</span><span class="rname">' + name + '</span>' + badges + '</div>\n' + body.strip('\n') + '\n</div>\n')


def frow(label, math_):
    return '<div class="frow"><div class="flabel">' + label + '</div><div class="fmath">' + math_ + '</div></div>\n'


def ex(letter, text):
    return '<div class="ref-ex"><span class="exlab">Example ' + letter + '</span>' + text + '</div>\n'


def note(text):
    return '<div class="ref-note">' + text + '</div>\n'


def mistake(n, name, text):
    return ('<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake ' + str(n) + '</span><span class="rname">' +
            name + '</span></div><div class="ref-ex">' + text + '</div></div>\n')


def figslot(name):
    return '<div class="fig-slot" data-fig="' + name + '"></div>\n'


def figcap(name, caption):
    """A rules-tab figure with a caption under it."""
    return '<div class="figcap">' + figslot(name).strip() + '<div class="cap">' + caption + '</div></div>'


def lead(text):
    return '<p class="ref-lead">' + text + '</p>\n'


def fbox(*rows):
    return '<div class="fbox">\n' + ''.join(rows) + '</div>\n'


def table(head, rows):
    """A `cases` table: the first cell of each row is the bold name cell. On a phone each row is stacked (STACK_CSS)."""
    return ('<div class="tbl-wrap"><table class="cases stack"><thead><tr>' + ''.join('<th>' + h + '</th>' for h in head) + '</tr></thead><tbody>\n' +
            ''.join('<tr><td class="fname">' + r[0] + '</td>' + ''.join('<td>' + c + '</td>' for c in r[1:]) + '</tr>\n' for r in rows) +
            '</tbody></table></div>\n')


def vtab(xname, xs, yname, ys):
    """A small table of values, the way the SAT prints one inside a question."""
    return ("<table class='vtab'><tr><th>" + xname + "</th>" + ''.join('<td>' + v + '</td>' for v in xs) + "</tr><tr><th>" + yname + "</th>" +
            ''.join('<td>' + v + '</td>' for v in ys) + "</tr></table>")


def nums(values):
    """Table cells: each number as inline math."""
    return ['$' + str(v) + '$' for v in values]

# ---------------------------------------------------------------- the Desmos badge (shared with the other SAT Math builders)
# Torin's standing rule of 2026-12-22: wherever Desmos is a good route, a rule points to the matching SAT Desmos
# sheet and move with a small badge at the end of its title line. These three pieces are pasted, unchanged, from
# the shared helper written in the Inequalities thread (project files, sat-math/shared/desmos_badge.py), so the
# sheets match. The link carries a #move-N hash; the Desmos sheets do not have those anchors yet, so today it
# opens the sheet at the top.
DESMOS_SHEETS = {
    1: ('SAT Desmos 1: Core Moves', SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'),
    2: ('SAT Desmos 2: Next Steps', SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'),
}
DZ_ICON = ('<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1.5 1v9.5H11" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M2.6 8.8C4.4 8.4 4.9 3 6.8 3s2 3.4 3.6 3.9" fill="none" stroke="#BC6C26" stroke-width="1.3" stroke-linecap="round"/></svg>')


def dbadge(sheet, move, move_name):
    """The badge for one move: dbadge(1, 7, 'Shade the inequalities')."""
    title, url = DESMOS_SHEETS[sheet]
    return ('<a class="dz-badge" href="' + url + '#move-' + str(move) + '" target="_blank" rel="noopener" title="' + title + ', Move ' + str(move) + ': ' + move_name +
            '" aria-label="Desmos route: ' + title + ', Move ' + str(move) + ', ' + move_name + ' (opens in a new tab)">' + DZ_ICON + 'Desmos ' + str(sheet) + ' &middot; Move ' + str(move) + '</a>')


DZ_BADGE_CSS = r'''.dz-badge { display: inline-flex; align-items: center; gap: 5px; margin-left: 10px; padding: 2px 10px 2px 8px; border: 1.5px solid rgba(57,134,78,0.5); border-radius: 999px; background: rgba(57,134,78,0.07); color: var(--green-dark); font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; font-style: normal; letter-spacing: 0.6px; text-transform: uppercase; text-decoration: none; white-space: nowrap; vertical-align: 2px; line-height: 1.5; transition: background 0.15s, border-color 0.15s; }
.dz-badge:hover, .dz-badge:focus-visible { background: rgba(57,134,78,0.16); border-color: var(--green-light); }
.dz-badge svg { width: 12px; height: 12px; flex: none; }
.legend .dz-badge { margin-left: 0; margin-right: 6px; vertical-align: 0; }
@media (max-width: 768px) { .ref-rule-line .dz-badge { margin-left: 0; margin-top: 4px; } .ref-rule-line .rname { margin-right: 10px; } }'''

# A sample badge (not a link) plus one sentence, for the legend at the top of the Rules tab.
DZ_LEGEND = ('<span><span class="dz-badge" aria-hidden="true">' + DZ_ICON + 'Desmos</span><strong>Desmos route:</strong> the rule has a calculator route. '
             'The badge opens the matching move in the SAT Desmos sheets.</span>')

# The moves this sheet points to (names as printed on the Desmos sheets).
MOVE_POINTS = (2, 1, 'Use a tilde to find the constants: a function through given points')
MOVE_SLIDER = (1, 5, 'Slide an unknown constant')
MOVE_FIT = (1, 9, 'A table and a tilde: the line of best fit')

# ---------------------------------------------------------------- DATA for the scatterplots (drawn by FIGS, quoted in the text, recomputed by the checker)
# Each list holds the data points; each LINE is (slope, intercept) of the line of best fit that the figure draws.
SEED = [(1, 15), (2, 14), (3, 17), (4, 24), (5, 23), (6, 30), (7, 29), (8, 36), (9, 35), (10, 42)]            # seedlings: age in weeks, height in centimeters
SEED_LINE = (3, 10)
CARS = [(1, 24), (2, 20), (3, 21), (4, 17), (5, 15), (6, 16), (7, 13), (8, 13), (9, 9), (10, 10), (11, 7)]    # cars: age in years, resale value in thousands of dollars
CARS_LINE = (-1.5, 24)
ADS = [(1, 29), (2, 30), (3, 41), (4, 41), (5, 54), (6, 53), (7, 66), (8, 63), (9, 72), (10, 83)]              # weeks: advertising in hundreds of dollars, units sold
ADS_LINE = (6, 20)
STUDY = [(1, 44), (2, 60), (3, 51), (4, 54), (5, 61), (6, 67), (7, 81), (8, 84), (9, 84), (10, 89)]            # students: hours studied, test score
STUDY_LINE = (5, 40)
# The three small pictures of r: close to one, close to zero, close to minus one.
RC_POS = [(1, 1.5), (2, 2.2), (3, 3.6), (4, 3.9), (5, 5.4), (6, 5.8), (7, 7.3), (8, 7.9), (9, 9.2)]
RC_NONE = [(1, 5), (2, 8), (3, 2.5), (4, 6.5), (5, 4), (6, 8.5), (7, 3), (8, 6), (9, 5.2)]
RC_NEG = [(1, 9), (2, 8.4), (3, 6.9), (4, 6.6), (5, 5.1), (6, 4.3), (7, 3.2), (8, 2.4), (9, 1.1)]

# ---------------------------------------------------------------- TAB 1: RULES
LINEAR_LINK = '<a href="' + LINEAR_URL + '" ' + A_STYLE + '>Linear Equations</a>'
RATIOS_LINK = '<a href="' + RATIOS_URL + '" ' + A_STYLE + '>Ratios, Rates and Proportions</a>'
PERCENT_LINK = '<a href="' + PERCENT_URL + '" ' + A_STYLE + '>Percentages</a>'
EXPO_LINK = '<a href="' + EXPO_URL + '" ' + A_STYLE + '>Exponents and Exponential Models</a>'
DESMOS1_LINK = '<a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves</a>'
DESMOS2_LINK = '<a href="' + DESMOS2_URL + '" ' + A_STYLE + '>SAT Desmos 2: Next Steps</a>'

RULES = ''.join([
    r'''
<p class="ref-intro">A model is an equation, a table or a graph that describes a real situation. Questions about models usually ask one of three things: which kind of model fits, what a number in the model means, or what the model predicts. Rules 1 to 4 cover four kinds of model: linear, directly proportional, inversely proportional and exponential. Rule 5 covers scatterplots and the line of best fit, where the model comes from data. Rules 6 and 7 add the correlation coefficient and two more model questions, which come up less often. Different forms reveal different information, so notice what you have been given before you start the algebra. As you practice, start by identifying the question type. Then decide whether Desmos or algebra makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span>''' + DZ_LEGEND + r'''</div>
''',
    rule(1, 'Linear models: what the slope and the intercept mean', True,
         lead(r'A linear model has the form $y = mx + b$, and each of its two numbers has a meaning in the situation. The intercept $b$ is the value of $y$ when $x = 0$: a starting amount, a flat fee, an opening balance. The slope $m$ is the change in $y$ for each increase of $1$ in $x$, so you can read it with the word “per”: dollars per hour, meters per minute.') +
         fbox(frow('the intercept $b$', r'the value of $y$ when $x = 0$. In $C = 58h + 45$, a job of $0$ hours still costs $45$'),
              frow('the slope $m$', r'the change in $y$ when $x$ goes up by $1$. Its unit is the unit of $y$ per unit of $x$'),
              frow('a negative slope', r'$y$ goes down as $x$ goes up: $A = 1{,}350 - 45t$ loses $45$ for each increase of $1$ in $t$'),
              frow('a change of more than $1$', r'multiply: when $x$ goes up by $n$, $y$ changes by $m \cdot n$. The intercept is not part of a change'),
              frow('a point on the model', r'$C(6) = 393$ &nbsp;means&nbsp; when $h$ is $6$, the cost is $393$'),
              frow('a model from two data points', r'slope $= \dfrac{\text{change in } y}{\text{change in } x}$, then substitute one point to find $b$'),
              frow('an equation from a word problem', r'choose a letter for the unknown. Then write: starting amount, plus the rate times the unknown, equals the total')) +
         ex('A', r'A plumber’s charge for a job that takes $h$ hours is $C = 58h + 45$ dollars. The $45$ is a flat fee, charged even when $h = 0$. The $58$ is the charge per hour.') +
         ex('B', r'A hot-air balloon’s altitude $t$ minutes after it starts to descend is $A = 1{,}350 - 45t$ meters. It starts at $1{,}350$ meters and descends $45$ meters per minute. It lands when $1{,}350 - 45t = 0$, which is at $t = 30$.') +
         ex('C', r'A tank holds $340$ liters after $2$ minutes of filling and $460$ liters after $5$ minutes. At a constant rate, the slope is $\dfrac{460 - 340}{5 - 2} = 40$ liters per minute. Then $340 = 40(2) + b$ gives $b = 260$, the amount in the tank at the start. The model is $V = 40t + 260$.') +
         ex('D', r'In the plumber model, a job that runs $3$ hours longer costs $58 \cdot 3 = 174$ dollars more. The $45$ does not change.') +
         ex('E', r'A gym charges a sign-up fee of $35$ dollars and $22$ dollars per month. A member has paid $233$ dollars in all. Let $n$ be the number of months. The fee is the starting amount and $22$ is the rate, so $35 + 22n = 233$. Then $22n = 198$ and $n = 9$ months.') +
         note(r'Rule 3 of ' + LINEAR_LINK + r' introduces slope as a rate of change. This rule applies it to models with units. Desmos route: a tilde can find the slope and the intercept from two data points, as Move 1 of ' + DESMOS2_LINK + r' shows. With two points, the slope formula is usually just as quick.'),
         badges=dbadge(*MOVE_POINTS)),
    rule(2, 'Direct variation: $y = kx$', True,
         lead(r'Two quantities are directly proportional when one is a constant multiple of the other: $y = kx$. This is a linear model with an intercept of $0$. Its graph is a line through the origin, and the ratio $\dfrac{y}{x}$ is the same for every pair of values. A question may say “varies directly with,” “is directly proportional to,” or “at this rate.”') +
         '<div class="fig-row">' + figcap('r_direct', r'$y = 0.75x$: proportional') + figcap('r_notdirect', r'$y = 0.5x + 1$: linear, not proportional') + figcap('r_square', r'$y = 0.25x^2$: proportional to $x^2$') + '</div>\n' +
         fbox(frow('the equation', r'$y = kx$, with nothing added. The constant is $k = \dfrac{y}{x}$'),
              frow('a table', r'the ratio $\dfrac{y}{x}$ is the same for every pair'),
              frow('the graph', r'a line through the origin with slope $k$'),
              frow('two pairs', r'$\dfrac{y_1}{x_1} = \dfrac{y_2}{x_2}$, which is a proportion'),
              frow('scaling', r'when $x$ is multiplied by a number, $y$ is multiplied by the same number. Double $x$, and $y$ doubles'),
              frow('proportional to $x^2$', r'$y = kx^2$. Doubling $x$ multiplies $y$ by $4$, and the graph is a parabola with its vertex at the origin')) +
         ex('A', r'$y$ varies directly with $x$, and $y = 21$ when $x = 6$. Then $k = 21 \div 6 = 3.5$, so $y = 3.5x$. When $x = 14$, $y = 49$.') +
         ex('B', r'A printer prints $96$ pages in $4$ minutes. At this rate, it prints $96 \div 4 = 24$ pages per minute, so $264$ pages take $264 \div 24 = 11$ minutes.') +
         ex('C', vtab('$x$', nums([3, 7, 12]), '$y$', nums([13.5, 31.5, 54])) + r'Each ratio $\dfrac{y}{x}$ is $4.5$, so $y$ is directly proportional to $x$, and $y = 4.5x$.') +
         ex('D', vtab('$x$', nums([2, 4, 6]), '$y$', nums([9, 13, 17])) + r'Here $y$ rises by $4$ at each step, so the table is linear: $y = 2x + 5$. But the ratios $\dfrac{y}{x}$ are $4.5$, $3.25$ and about $2.83$. They differ, so $y$ is not proportional to $x$.') +
         ex('E', r'$y$ is directly proportional to $x^2$, and $y = 45$ when $x = 3$. Then $45 = k(3)^2$, so $k = 5$. When $x = 6$, $y = 5(36) = 180$, which is $4$ times $45$.') +
         note(r'Rule 3 of ' + RATIOS_LINK + r' introduces direct variation with proportions. Here it is one of four kinds of model to recognize.')),
    rule(3, 'Inverse variation: $xy = k$', True,
         lead(r'Two quantities are inversely proportional when their product stays the same: $xy = k$. When one is multiplied by a number, the other is divided by that number. Look for one fixed total that is covered in different ways: one job, one trip, one bill.') +
         figslot('r_inverse') +
         fbox(frow('the equation', r'$xy = k$, or $y = \dfrac{k}{x}$'),
              frow('a table', r'the product $xy$ is the same for every pair'),
              frow('two pairs', r'$x_1 y_1 = x_2 y_2$'),
              frow('the graph', r'for positive values, a curve that falls from left to right and does not touch either axis'),
              frow('workers and time', r'workers $\times$ days $=$ the size of one job, when each worker works at the same rate'),
              frow('speed and time', r'speed $\times$ time $=$ the distance of one trip'),
              frow('people and cost', r'people $\times$ cost per person $=$ one total cost')) +
         ex('A', r'$y$ varies inversely with $x$, and $y = 6$ when $x = 17$. The product is $k = 102$. When $x = 34$, $y = 102 \div 34 = 3$.') +
         ex('B', r'$9$ machines fill an order in $14$ hours. The order is $9 \cdot 14 = 126$ machine-hours of work. With $6$ machines working at the same rate, it takes $126 \div 6 = 21$ hours.') +
         ex('C', r'A trip takes $3.5$ hours at $48$ miles per hour, so the distance is $3.5 \cdot 48 = 168$ miles. At $56$ miles per hour, the same trip takes $168 \div 56 = 3$ hours.') +
         ex('D', vtab('$x$', nums([2, 6, 9]), '$y$', nums([27, 9, 6])) + r'Each product $xy$ is $54$, so $y$ varies inversely with $x$, and $y = \dfrac{54}{x}$.') +
         note(r'Before you compute, ask which way the answer should move. Fewer machines should need more hours, and a faster speed should need less time. If your answer moved the other way, the setup was a direct proportion. Rule 5 of ' + RATIOS_LINK + r' has more practice with inverse variation.')),
    rule(4, 'Linear or exponential: which model fits', True,
         lead(r'A linear model adds the same amount at each step. An exponential model multiplies by the same number at each step, which is the same as changing by a fixed percent. The wording of a question, or the pattern in a table, shows which one you have.') +
         fbox(frow('linear', r'$y = mx + b$: equal steps in $x$ add the same amount $m$ to $y$'),
              frow('exponential', r'$y = a \cdot c^x$: equal steps in $x$ multiply $y$ by the same factor $c$'),
              frow('the wording', r'“increases by $12$ each year” is linear. “Increases by $12\%$ each year” is exponential, with a factor of $1.12$'),
              frow('a percent decrease', r'“decreases by $3.5\%$ each year” gives a factor of $1 - 0.035 = 0.965$'),
              frow('testing a table', r'for equal steps in $x$, subtract neighboring outputs. If the differences match, the model is linear. If they do not, divide neighboring outputs. If the ratios match, the model is exponential'),
              frow('the starting value', r'in both models, it is the output when $x = 0$')) +
         ex('A', vtab('$t$', nums([0, 1, 2, 3]), '$V$', nums([500, 540, 580, 620])) + r'The differences are all $40$, so the model is linear: $V = 500 + 40t$.') +
         ex('B', vtab('$t$', nums([0, 1, 2, 3]), '$V$', nums([500, 600, 720, 864])) + r'The differences are $100$, $120$ and $144$, so the model is not linear. The ratios are all $1.2$, so the model is exponential: $V = 500(1.2)^t$, an increase of $20\%$ at each step.') +
         ex('C', r'A laptop bought for $\$1{,}500$ loses $18\%$ of its value each year. The factor is $1 - 0.18 = 0.82$, so $V = 1{,}500(0.82)^t$. After $2$ years, $V = 1{,}500(0.6724) = 1{,}008.60$ dollars.') +
         ex('D', r'Two savings plans start at $\$400$. Plan A adds $\$20$ each month: $400 + 20m$. Plan B grows by $5\%$ each month: $400(1.05)^m$. After $1$ month, both hold $\$420$. After $2$ months, Plan A holds $\$440$ and Plan B holds $400(1.1025) = 441$ dollars. From then on, Plan B stays ahead, because each $5\%$ is taken from a larger amount.') +
         r'<p class="ref-lead" style="margin-top:14px;">The four models side by side. Each one keeps something constant, and that is what to test for.</p>' + '\n' +
         table(['Model', 'Equation', 'What stays the same'],
               [['linear', r'$y = mx + b$', r'the difference between neighboring outputs, for equal steps in $x$'],
                ['directly proportional', r'$y = kx$', r'the ratio $\dfrac{y}{x}$'],
                ['inversely proportional', r'$xy = k$', r'the product $xy$'],
                ['exponential', r'$y = a \cdot c^x$', r'the ratio of neighboring outputs, for equal steps in $x$']]) +
         note(r'Rules 5 to 7 of ' + EXPO_LINK + r' go further with growth and decay factors, half-life and compound interest.')),
    rule(5, 'Scatterplots and the line of best fit', True,
         lead(r'A scatterplot shows pairs of data as points. When the points follow a trend, a line of best fit summarizes it. The line is a linear model, so its slope and its intercept are read as in Rule 1. A prediction comes from the line, not from a single data point.') +
         figslot('r_scatter') +
         fbox(frow('positive association', r'as $x$ increases, $y$ tends to increase. The line of best fit has a positive slope'),
              frow('negative association', r'as $x$ increases, $y$ tends to decrease. The line of best fit has a negative slope'),
              frow('strong or weak', r'strong: the points lie close to the line. Weak: the points are widely scattered around it'),
              frow('the equation of the line', r'choose two points that are on the line (they do not need to be data points), then find the slope and the intercept'),
              frow('a prediction', r'substitute the value of $x$ into the equation of the line, or read the height of the line at that $x$'),
              frow('the slope', r'the predicted change in $y$ for each increase of $1$ in $x$'),
              frow('actual and predicted', r'a data point above the line has an actual value greater than its predicted value. A point below the line has a smaller one'),
              frow('a curved trend', r'when the points bend instead of following a line, a quadratic or an exponential model may fit better than a line')) +
         ex('A', r'The scatterplot above shows the age $x$, in weeks, and the height $y$, in centimeters, of $10$ seedlings. The line of best fit passes through $(0, 10)$ and $(10, 40)$. Its slope is $\dfrac{40 - 10}{10 - 0} = 3$ and its intercept is $10$, so its equation is $y = 3x + 10$.') +
         ex('B', r'The slope $3$ means that the predicted height increases by $3$ centimeters for each additional week of age. The intercept $10$ is the predicted height at week $0$.') +
         ex('C', r'For a seedling that is $6$ weeks old, the line predicts $3(6) + 10 = 28$ centimeters. The data point at $x = 6$ is $(6, 30)$, so that seedling is $2$ centimeters taller than predicted.') +
         ex('D', r'Five of the ten points lie above the line. For those five seedlings, the actual height is greater than the predicted height. For the five below the line, it is less.') +
         ex('E', r'For $x = 14$, the line predicts $3(14) + 10 = 52$ centimeters. That value of $x$ is beyond the data, so the prediction assumes that the trend continues.') +
         note(r'Desmos route: when a question gives the data in a table, Desmos can fit the line. Move 9 of ' + DESMOS1_LINK + r' shows how: enter the table, then type the line with a tilde in place of the equals sign.'),
         badges=dbadge(*MOVE_FIT)),
    rule(6, 'The correlation coefficient $r$, and a line of best fit in Desmos', False,
         lead(r'The correlation coefficient, $r$, is a number from $-1$ to $1$ that describes how closely the points of a scatterplot follow a line. Its sign gives the direction of the association, and its distance from $0$ gives the strength. A calculator finds $r$. A question usually asks you to interpret it, or to estimate it from a scatterplot.') +
         '<div class="fig-row">' + figcap('rc_pos', r'$r$ is close to $1$') + figcap('rc_none', r'$r$ is close to $0$') + figcap('rc_neg', r'$r$ is close to $-1$') + '</div>\n' +
         fbox(frow('the range', r'$-1 \le r \le 1$'),
              frow('the sign', r'positive when the line of best fit rises, negative when it falls'),
              frow('the strength', r'near $1$ or $-1$: the points lie close to a line. Near $0$: little or no linear trend'),
              frow('a perfect fit', r'$r = 1$ when all the points lie on one rising line, and $r = -1$ when they all lie on one falling line'),
              frow('$r$ is not the slope', r'a steep line and a shallow line can have the same $r$. Only the closeness of the points to the line matters'),
              frow('in Desmos', r'enter the data in a table, then type $y_1 \sim mx_1 + b$. Desmos reports values for $m$ and $b$')) +
         ex('A', r'The points $(1, 2)$, $(2, 4)$, $(3, 6)$ and $(4, 8)$ all lie on the line $y = 2x$, which rises. So $r = 1$. The slope of the line is $2$, but $r$ is not $2$.') +
         ex('B', r'A scatterplot has a line of best fit with equation $y = -4.2x + 90$, and its points lie close to the line. Then $r$ is negative and close to $-1$. A value such as $-0.95$ fits. The value $0.95$ is positive, which does not match a falling line, and $-4.2$ is outside the range of $r$.') +
         ex('C', vtab('$x$', nums([1, 2, 3, 4, 5]), '$y$', nums([4, 9, 11, 16, 20])) + r'For this table, the least-squares line of best fit is $y = 3.9x + 0.3$, and $r$ is about $0.99$. The line predicts $3.9(8) + 0.3 = 31.5$ when $x = 8$.') +
         note(r'There is no single cutoff between strong and weak. Many textbooks call an association strong when $r$ is $0.8$ or more, or $-0.8$ or less. Desmos route: Move 9 of ' + DESMOS1_LINK + r' walks through the table and the tilde.'),
         badges=dbadge(*MOVE_FIT)),
    rule(7, 'A constant in a model, and average rate of change', False,
         lead(r'These two question types apply to any model, linear or not. In the first, the model contains an unknown constant, and a known pair of values finds it. In the second, the question asks how fast the output changes, on average, between two inputs.') +
         fbox(frow('a constant to find', r'substitute the known input and output, then solve for the constant'),
              frow('one pair for each constant', r'one known pair gives one equation, which finds one constant. Two unknown constants need two pairs'),
              frow('average rate of change', r'$\dfrac{f(b) - f(a)}{b - a}$: the change in the output divided by the change in the input'),
              frow('on a graph', r'the slope of the line through the two points'),
              frow('its unit', r'the unit of the output per unit of the input, such as meters per second'),
              frow('linear or not', r'a linear model has the same rate on every interval: its slope. For any other model, the rate depends on the interval')) +
         ex('A', r'$C(x) = \dfrac{72x + 480}{x} + k$ and $C(40) = 95$. Substitute: $\dfrac{72(40) + 480}{40} + k = 95$. The fraction is $3{,}360 \div 40 = 84$, so $84 + k = 95$ and $k = 11$.') +
         ex('B', r'The height of a ball $t$ seconds after it is thrown is $h(t) = -5t^2 + 30t$ meters. From $t = 1$ to $t = 3$, the average rate of change is $\dfrac{h(3) - h(1)}{3 - 1} = \dfrac{45 - 25}{2} = 10$ meters per second. From $t = 3$ to $t = 5$, it is $\dfrac{25 - 45}{2} = -10$ meters per second: the ball is coming down.') +
         ex('C', r'A model has the form $y = a \cdot c^x$, where $c$ is positive, and its graph passes through $(0, 40)$ and $(2, 57.6)$. The first point gives $a = 40$. The second gives $40c^2 = 57.6$, so $c^2 = 1.44$ and $c = 1.2$. Two constants needed two points.') +
         ex('D', r'A reservoir held $620$ million liters on day $4$ and $530$ million liters on day $10$. The average rate of change is $\dfrac{530 - 620}{10 - 4} = -15$ million liters per day. Only the two endpoints are used, whatever happened in between.') +
         note(r'Rule 8 of ' + EXPO_LINK + r' applies the same two ideas to exponential models. Desmos route: a slider can find an unknown constant (Move 5 of ' + DESMOS1_LINK + r'), and a tilde can find several at once (Move 1 of ' + DESMOS2_LINK + r').'),
         badges=dbadge(*MOVE_SLIDER) + dbadge(*MOVE_POINTS)),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'swapping the slope and the intercept', r'In $C = 58h + 45$, the $45$ is the flat fee and the $58$ is the hourly charge. The number that multiplies the variable is the rate. The number that stands alone is the starting value.'),
    mistake(2, 'overlooking the size of the step', r'The slope is the change for an increase of $1$ in $x$. A model that gains $35$ per week gains $35 \cdot 4 = 140$ in $4$ weeks, not $35$. Check the size of the step that the question asks about.'),
    mistake(3, 'calling every line proportional', r'$y = 2x + 5$ is linear, but $y$ is not proportional to $x$. When $x$ doubles from $2$ to $4$, $y$ goes from $9$ to $13$, which is not double. A proportional relationship has an intercept of $0$.'),
    mistake(4, 'using a direct proportion when the product is constant', r'$9$ machines need $14$ hours. Scaling $14$ by $\dfrac{6}{9}$ suggests that $6$ machines need about $9.3$ hours, but fewer machines cannot finish sooner. The product is constant: $126 \div 6 = 21$ hours.'),
    mistake(5, 'using the percent as the factor', r'A value that falls by $18\%$ each year is multiplied by $0.82$, not by $0.18$. A value that grows by $12\%$ each year is multiplied by $1.12$, not by $0.12$ or by $12$.'),
    mistake(6, 'reading a fixed amount as a percent', r'“Grows by $40$ each year” is linear: add $40$. “Grows by $40\%$ each year” is exponential: multiply by $1.4$. Look for the percent sign before you choose a model.'),
    mistake(7, 'predicting from a data point', r'A question about a line of best fit is answered from the line. In the seedling scatterplot, the prediction at $x = 6$ is $28$, read from the line. The value $30$ belongs to one data point.'),
    mistake(8, 'treating $r$ as a slope', r'$r$ stays between $-1$ and $1$, and it has no unit. A line of best fit with a slope of $-4.2$ cannot have $r = -4.2$.'),
    mistake(9, 'reading an association as a cause', r'A strong association shows that two variables tend to change together. By itself, it does not show that one of them causes the other.'),
    mistake(10, 'averaging the outputs', r'The average rate of change from $t = 1$ to $t = 3$ is $\dfrac{h(3) - h(1)}{3 - 1}$. It is not the average of $h(1)$ and $h(3)$, and it is not $h(3) \div 3$.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Linear models: what the slope and the intercept mean",
  "rule": r"$y = mx + b$ &nbsp;·&nbsp; $b$ is the value when $x = 0$ &nbsp;·&nbsp; $m$ is the change for each increase of $1$ in $x$",
  "say": r"Name the two numbers before you answer. The number that multiplies the variable is the rate, and you can say it with the word “per.” The number that stands alone is the value at the start. A question about a change uses only the rate.",
  "prob": r"The total amount $T$, in dollars, that a member has paid a gym after $m$ months is modeled by $T = 32m + 75$. What does the $75$ represent, and how much does a member pay for any $6$ additional months?",
  "sol": r"<strong>Given:</strong> a linear model with a slope of $32$ and an intercept of $75$.<br><strong>Step 1: the intercept.</strong> At $m = 0$, $T = 75$. So $75$ dollars is paid before any monthly fee: a joining fee.<br><strong>Step 2: the slope.</strong> Each additional month adds $32$ dollars.<br><strong>Step 3: a change of $6$ months.</strong> $32 \cdot 6 = 192$ dollars.<br><strong>Check:</strong> $T(6) - T(0) = 267 - 75 = 192$. ✓",
  "trap": r"Adding the $75$ to the change. The joining fee is paid once, so $6$ additional months cost $192$ dollars, not $267$.",
  "micro": {"q": r"The volume of water in a tank after $t$ minutes is $V = 860 - 43t$ liters. In $5$ minutes, the tank loses how many liters?", "accept": ["215"],
            "exp": r"The slope is $-43$, so the tank loses $43$ liters each minute. In $5$ minutes it loses $43 \cdot 5 = 215$ liters."}},
 {"ess": True, "name": "Rule 2: Direct variation: $y = kx$",
  "rule": r"$y = kx$ &nbsp;·&nbsp; the ratio $\dfrac{y}{x}$ is the same for every pair &nbsp;·&nbsp; a line through the origin",
  "say": r"Use the pair you know to find the constant, with its unit. Then multiply the new input by that constant. The constant is a rate: it says how much of $y$ goes with each unit of $x$.",
  "prob": r"The mass of a copper wire is directly proportional to its length. A piece that is $14$ meters long has a mass of $91$ grams. What is the mass, in grams, of a piece that is $22$ meters long?",
  "sol": r"<strong>Given:</strong> mass $= k \cdot$ length, and the pair $(14, 91)$.<br><strong>Step 1: the constant.</strong> $k = 91 \div 14 = 6.5$ grams per meter.<br><strong>Step 2: use it.</strong> $6.5 \cdot 22 = 143$ grams.<br><strong>Check:</strong> $143 \div 22 = 6.5$, the same ratio as $91 \div 14$. ✓",
  "trap": r"Adding the extra length. The second piece is $8$ meters longer, but its mass is not $91 + 8$. In a proportional relationship, each meter adds $6.5$ grams.",
  "micro": {"q": r"$y$ is directly proportional to $x$, and $y = 34$ when $x = 8$. When $x = 20$, $y =$", "accept": ["85"],
            "exp": r"$k = 34 \div 8 = 4.25$, and $4.25 \cdot 20 = 85$."}},
 {"ess": True, "name": "Rule 3: Inverse variation: $xy = k$",
  "rule": r"$xy = k$ &nbsp;·&nbsp; the product is the same for every pair &nbsp;·&nbsp; one goes up, the other goes down",
  "say": r"Find the product first. It is the size of the whole job, trip or bill. Then divide the product by the new value. Before you finish, check the direction: the two quantities should move in opposite ways.",
  "prob": r"With $5$ identical pumps running, a pool fills in $24$ hours. The filling time varies inversely with the number of pumps. How many hours does it take to fill the pool with $8$ pumps?",
  "sol": r"<strong>Given:</strong> pumps $\times$ hours is constant.<br><strong>Step 1: the product.</strong> $5 \cdot 24 = 120$ pump-hours.<br><strong>Step 2: divide by the new number of pumps.</strong> $120 \div 8 = 15$ hours.<br><strong>Check:</strong> more pumps should need less time, and $15$ is less than $24$. ✓",
  "trap": r"Setting up a direct proportion, $\dfrac{5}{24} = \dfrac{8}{h}$, which gives $38.4$ hours. More pumps cannot take longer. Here the product stays the same, not the ratio.",
  "micro": {"q": r"$y$ varies inversely with $x$, and $y = 16$ when $x = 5$. When $x = 20$, $y =$", "accept": ["4"],
            "exp": r"The product is $16 \cdot 5 = 80$, and $80 \div 20 = 4$."}},
 {"ess": True, "name": "Rule 4: Linear or exponential: which model fits",
  "rule": r"the same amount each step: linear, $mx + b$ &nbsp;·&nbsp; the same percent each step: exponential, $a \cdot c^x$",
  "say": r"Read how the change is described. A fixed amount each period is added, so the model is linear. A fixed percent each period is multiplied, so the model is exponential, and the factor is $1$ plus or minus the rate.",
  "prob": r"A town had $24{,}000$ residents in 2020. Model A assumes that the population increases by $600$ residents each year. Model B assumes that it increases by $2.5\%$ each year. Write each model, with $t$ in years after 2020. Which model predicts more residents for $t = 2$, and by how many?",
  "sol": r"<strong>Given:</strong> a starting value of $24{,}000$ and two kinds of growth.<br><strong>Step 1: Model A.</strong> It adds the same amount each year, so it is linear: $A(t) = 24{,}000 + 600t$.<br><strong>Step 2: Model B.</strong> It changes by the same percent each year, so it is exponential: $B(t) = 24{,}000(1.025)^t$.<br><strong>Step 3: evaluate at $t = 2$.</strong> $A(2) = 25{,}200$, and $B(2) = 24{,}000(1.050625) = 25{,}215$.<br><strong>Answer:</strong> Model B, by $15$ residents.<br><strong>Check:</strong> at $t = 1$ the two models agree, because $2.5\%$ of $24{,}000$ is $600$. In the second year, Model B takes $2.5\%$ of a larger number. ✓",
  "trap": r"Writing Model B as $24{,}000 + 0.025t$ or as $24{,}000(0.025)^t$. A percent increase multiplies by $1 + 0.025 = 1.025$ each year.",
  "micro": {"q": r"A value decreases by $6\%$ each year, so $V = 800c^t$. Then $c =$", "accept": ["0.94", ".94"],
            "exp": r"$1 - 0.06 = 0.94$. The value keeps $94\%$ of itself each year."}},
 {"ess": True, "name": "Rule 5: Scatterplots and the line of best fit", "fig": "s5",
  "rule": r"the line of best fit is a linear model &nbsp;·&nbsp; predictions come from the line, not from a data point",
  "say": r"Find two points that the line passes through, and write its equation as in Rule 1. Then answer from the equation. Use the data points only when a question asks about an actual value.",
  "prob": r"The scatterplot above shows the age $x$, in years, and the resale value $y$, in thousands of dollars, of $11$ cars of one model. A line of best fit is also shown. It passes through $(0, 24)$ and $(8, 12)$. What is the equation of the line, and what resale value does it predict for a car that is $6$ years old?",
  "sol": r"<strong>Given:</strong> two points on the line of best fit.<br><strong>Step 1: the slope.</strong> $\dfrac{12 - 24}{8 - 0} = -1.5$.<br><strong>Step 2: the intercept.</strong> The line crosses the $y$-axis at $24$, so $y = -1.5x + 24$.<br><strong>Step 3: predict.</strong> At $x = 6$: $-1.5(6) + 24 = 15$, which is $\$15{,}000$.<br><strong>What the slope means:</strong> the predicted resale value falls by $\$1{,}500$ for each additional year of age.<br><strong>Check:</strong> at $x = 8$ the equation gives $-12 + 24 = 12$, the second given point. ✓",
  "trap": r"Reading the data point at $x = 6$, which is $(6, 16)$. The question asks what the line predicts, and the line is at $15$ when $x = 6$.",
  "micro": {"q": r"For the same line of best fit, the predicted resale value of a car that is $10$ years old, in thousands of dollars, is", "accept": ["9"],
            "exp": r"$-1.5(10) + 24 = 9$, which is $\$9{,}000$."}},
 {"ess": False, "name": "Rule 6: The correlation coefficient $r$",
  "rule": r"$-1 \le r \le 1$ &nbsp;·&nbsp; the sign gives the direction &nbsp;·&nbsp; the distance from $0$ gives the strength",
  "say": r"Check three things in order: the range, the sign and the strength. A value outside $-1$ to $1$ is not possible. The sign matches the direction of the line of best fit. The closer the points are to the line, the closer $r$ is to $1$ or $-1$.",
  "prob": r"A scatterplot of $20$ data points shows a clear downward trend, and the points lie close to the line of best fit, $y = -2.6x + 50$. Which of these values could be the correlation coefficient: $-1.3$, $-0.93$, $-0.12$ or $0.93$?",
  "sol": r"<strong>Given:</strong> a falling line of best fit, with the points close to it.<br><strong>Step 1: the range.</strong> $r$ is between $-1$ and $1$, so $-1.3$ is not possible.<br><strong>Step 2: the sign.</strong> The line falls, so $r$ is negative. That rules out $0.93$.<br><strong>Step 3: the strength.</strong> The points lie close to the line, so $r$ is close to $-1$ and not close to $0$. That rules out $-0.12$.<br><strong>Answer:</strong> $-0.93$.<br><strong>Check:</strong> $-0.93$ is inside the range, negative, and close to $-1$. ✓",
  "trap": r"Looking for a value that resembles the slope. The slope, $-2.6$, has a unit and can be any size. The correlation coefficient describes how close the points are to the line.",
  "micro": {"q": r"Six data points all lie on the line $y = 7 - 2x$. The correlation coefficient is $r =$", "accept": ["-1"],
            "exp": r"All six points lie on one line, and the line falls, so $r = -1$."}},
 {"ess": False, "name": "Rule 7: A constant in a model, and average rate of change",
  "rule": r"one known pair finds one constant &nbsp;·&nbsp; average rate of change $= \dfrac{f(b) - f(a)}{b - a}$",
  "say": r"Substitute the known pair to find the constant. For an average rate of change, evaluate the model at both inputs first. Then subtract the outputs and divide by the difference of the inputs.",
  "prob": r"The function $d(t) = kt^2$ models the distance, in meters, that a cart has rolled down a ramp after $t$ seconds, where $k$ is a constant. The cart has rolled $18$ meters when $t = 3$. What is the value of $k$, and what is the average rate of change of $d$ from $t = 3$ to $t = 5$?",
  "sol": r"<strong>Given:</strong> one known pair, $d(3) = 18$.<br><strong>Step 1: the constant.</strong> $k(3)^2 = 18$, so $9k = 18$ and $k = 2$.<br><strong>Step 2: the two outputs.</strong> $d(3) = 18$ and $d(5) = 2(25) = 50$.<br><strong>Step 3: the average rate of change.</strong> $\dfrac{50 - 18}{5 - 3} = 16$ meters per second.<br><strong>Check:</strong> the cart speeds up, so the rate from $3$ to $5$ should be greater than the rate from $0$ to $3$, which is $18 \div 3 = 6$. ✓",
  "trap": r"Dividing $d(5)$ by $5$. That gives $10$, the average rate from $t = 0$ to $t = 5$. The question asks about the interval from $3$ to $5$, so subtract the outputs and divide by $2$.",
  "micro": {"q": r"For $f(x) = x^2 + 3x$, the average rate of change from $x = 2$ to $x = 5$ is", "accept": ["10"],
            "exp": r"$f(5) = 40$ and $f(2) = 10$, so the rate is $\dfrac{40 - 10}{5 - 2} = 10$."}},
]
LAST_STARRED_STEP_INDEX = 4  # 0-based index of the last starred step (Rule 5)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
FLUENCY = [
 {"sec": "A. The slope and the intercept in a model", "items": [
   {"q": r"A phone plan costs $C = 28 + 6g$ dollars for $g$ gigabytes of data. With $0$ gigabytes, the cost in dollars is", "accept": ["28"], "exp": r"At $g = 0$, $C = 28$. The intercept is the cost before any data is used."},
   {"q": r"In the same plan, $C = 28 + 6g$, each additional gigabyte adds how many dollars?", "accept": ["6"], "exp": r"The slope is $6$: the cost per gigabyte."},
   {"q": r"A pool holds $W = 5{,}400 - 150t$ gallons after $t$ minutes of draining. In $5$ minutes, the pool loses how many gallons?", "accept": ["750"], "exp": r"The pool loses $150$ gallons each minute, and $150 \cdot 5 = 750$."},
   {"q": r"For the same pool, $W = 5{,}400 - 150t$, the pool is empty when $t =$", "accept": ["36"], "exp": r"Set $5{,}400 - 150t = 0$. Then $t = 5{,}400 \div 150 = 36$ minutes."},
   {"q": r"A plant is $9$ centimeters tall at week $2$ and $25$ centimeters tall at week $6$. If it grows at a constant rate, it grows how many centimeters per week?", "accept": ["4"], "exp": r"$\dfrac{25 - 9}{6 - 2} = 4$ centimeters per week."},
 ]},
 {"sec": "B. Direct variation", "items": [
   {"q": r"$y = kx$, and $y = 28$ when $x = 4$. Then $k =$", "accept": ["7"], "exp": r"$k = 28 \div 4 = 7$."},
   {"q": r"$y$ is directly proportional to $x$, and $y = 18$ when $x = 12$. When $x = 30$, $y =$", "accept": ["45"], "exp": r"$k = 18 \div 12 = 1.5$, and $1.5 \cdot 30 = 45$."},
   {"q": r"At a constant rate, a machine fills $150$ bottles in $6$ minutes. In $16$ minutes, it fills how many bottles?", "accept": ["400"], "exp": r"The rate is $150 \div 6 = 25$ bottles per minute, and $25 \cdot 16 = 400$."},
   {"q": r"$y$ is directly proportional to $x^2$, and $y = 32$ when $x = 4$. When $x = 7$, $y =$", "accept": ["98"], "exp": r"$32 = k(4)^2$, so $k = 2$. Then $y = 2(49) = 98$."},
   {"q": r"In the $xy$-plane, the line $y = kx$ passes through $(8, 6)$. Then $k =$", "accept": ["3/4", "0.75", ".75"], "exp": r"$k = 6 \div 8 = \dfrac{3}{4}$."},
 ]},
 {"sec": "C. Inverse variation", "items": [
   {"q": r"$xy = k$, and $y = 11$ when $x = 4$. Then $k =$", "accept": ["44"], "exp": r"$k = 4 \cdot 11 = 44$."},
   {"q": r"$y$ varies inversely with $x$, and $y = 9$ when $x = 10$. When $x = 15$, $y =$", "accept": ["6"], "exp": r"The product is $9 \cdot 10 = 90$, and $90 \div 15 = 6$."},
   {"q": r"$8$ workers can finish a job in $12$ days. At the same rate, $6$ workers finish it in how many days?", "accept": ["16"], "exp": r"The job is $8 \cdot 12 = 96$ worker-days, and $96 \div 6 = 16$."},
   {"q": r"A drive takes $4$ hours at $54$ miles per hour. At $72$ miles per hour, the same drive takes how many hours?", "accept": ["3"], "exp": r"The distance is $4 \cdot 54 = 216$ miles, and $216 \div 72 = 3$."},
   {"q": r"A cabin costs $\$1{,}260$ in total. If $14$ people share the cost equally, each person pays how many dollars?", "accept": ["90"], "exp": r"$1{,}260 \div 14 = 90$."},
 ]},
 {"sec": "D. Linear or exponential", "items": [
   {"q": r"A value increases by $7\%$ each year, so $V = 300c^t$. Then $c =$", "accept": ["1.07"], "exp": r"$1 + 0.07 = 1.07$."},
   {"q": r"A value decreases by $15\%$ each year, so $V = 300c^t$. Then $c =$", "accept": ["0.85", ".85"], "exp": r"$1 - 0.15 = 0.85$."},
   {"q": r"An exponential model has outputs $80$, $100$ and $125$ at $t = 0$, $1$ and $2$. Its growth factor is", "accept": ["5/4", "1.25"], "exp": r"$100 \div 80 = 1.25$, and $125 \div 100 = 1.25$."},
   {"q": r"A bike bought for $\$600$ loses $10\%$ of its value each year. After $2$ years, its value in dollars is", "accept": ["486"], "exp": r"$600(0.9)^2 = 600(0.81) = 486$."},
   {"q": r"Savings start at $\$250$ and grow by $\$40$ each month. After $6$ months, the amount in dollars is", "accept": ["490"], "exp": r"A fixed amount each month is linear: $250 + 40(6) = 490$."},
 ]},
 {"sec": "E. Scatterplots and the line of best fit", "items": [
   {"q": r"A line of best fit has the equation $y = 2.5x + 12$. When $x = 8$, the predicted value of $y$ is", "accept": ["32"], "exp": r"$2.5(8) + 12 = 32$."},
   {"q": r"A line of best fit passes through $(0, 18)$ and $(6, 42)$. Its slope is", "accept": ["4"], "exp": r"$\dfrac{42 - 18}{6 - 0} = 4$."},
   {"q": r"The line of best fit $y = 4x + 18$ predicts $38$ when $x = 5$. A data point is $(5, 41)$. The actual value is greater than the predicted value by", "accept": ["3"], "exp": r"$41 - 38 = 3$. The point is $3$ above the line."},
   {"q": r"The line of best fit $y = 30 - 0.5x$ predicts $y = 21$ when $x =$", "accept": ["18"], "exp": r"$30 - 0.5x = 21$ gives $0.5x = 9$, so $x = 18$."},
   {"q": r"A line of best fit for hourly pay is $y = 0.75x + 14$, where $x$ is years of experience and $y$ is dollars per hour. For $4$ more years of experience, the predicted pay rises by how many dollars per hour?", "accept": ["3"], "exp": r"A change uses only the slope: $0.75 \cdot 4 = 3$."},
   {"q": r"A line of best fit is $y = 7x + 4$. A data point at $x = 5$ lies $2$ below the line. Its $y$-value is", "accept": ["37"], "exp": r"The line predicts $7(5) + 4 = 39$, and $39 - 2 = 37$."},
 ]},
 {"sec": "F. The correlation coefficient and regression", "items": [
   {"q": r"All the points of a scatterplot lie on the line $y = 3x + 2$. Then $r =$", "accept": ["1"], "exp": r"The points lie on one rising line, so $r = 1$. The slope, $3$, is a different number."},
   {"q": r"All the points of a scatterplot lie on the line $y = 10 - 4x$. Then $r =$", "accept": ["-1"], "exp": r"The points lie on one falling line, so $r = -1$."},
   {"q": r"A regression gives the line $y = 1.8x + 6.5$. When $x = 15$, the predicted value of $y$ is", "accept": ["33.5"], "exp": r"$1.8(15) + 6.5 = 27 + 6.5 = 33.5$."},
   {"q": r"The least-squares line for the points $(1, 3)$, $(2, 5)$ and $(3, 10)$ is $y = 3.5x - 1$. It predicts $y = 20$ when $x =$", "accept": ["6"], "exp": r"$3.5x - 1 = 20$ gives $3.5x = 21$, so $x = 6$."},
 ]},
 {"sec": "G. A constant, and average rate of change", "items": [
   {"q": r"$f(x) = kx + 9$ and $f(4) = 37$. Then $k =$", "accept": ["7"], "exp": r"$4k + 9 = 37$, so $4k = 28$ and $k = 7$."},
   {"q": r"$g(x) = k \cdot 2^x$ and $g(3) = 40$. Then $k =$", "accept": ["5"], "exp": r"$8k = 40$, so $k = 5$."},
   {"q": r"For $f(x) = x^2$, the average rate of change from $x = 3$ to $x = 7$ is", "accept": ["10"], "exp": r"$\dfrac{49 - 9}{7 - 3} = 10$."},
   {"q": r"For $h(t) = 80 - 5t^2$, the average rate of change from $t = 0$ to $t = 4$ is", "accept": ["-20"], "exp": r"$h(4) = 0$ and $h(0) = 80$, so the rate is $\dfrac{0 - 80}{4 - 0} = -20$."},
   {"q": r"$C(x) = \dfrac{300}{x} + k$ and $C(12) = 40$. Then $k =$", "accept": ["15"], "exp": r"$300 \div 12 = 25$, so $25 + k = 40$ and $k = 15$."},
 ]},
 {"sec": "H. Write and solve an equation from a word problem", "items": [
   {"q": r"A taxi ride costs a flat fee of $4$ dollars plus $3$ dollars per mile. A ride that costs $31$ dollars is how many miles long?", "accept": ["9"], "exp": r"Let $d$ be the number of miles: $4 + 3d = 31$. Then $3d = 27$ and $d = 9$."},
   {"q": r"A gift card starts with $150$ dollars, and $12$ dollars is spent from it each week. After how many weeks does the card have $54$ dollars left?", "accept": ["8"], "exp": r"Let $w$ be the number of weeks: $150 - 12w = 54$. Then $12w = 96$ and $w = 8$."},
   {"q": r"Three times a number, decreased by $7$, equals $44$. The number is", "accept": ["17"], "exp": r"Let $x$ be the number: $3x - 7 = 44$. Then $3x = 51$ and $x = 17$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"The function $f(t) = 18t + 250$ models the amount, in dollars, in a savings account $t$ weeks after the account was opened. Which of the following is the best interpretation of $18$ in this context?",
  "options": ["The amount in the account, in dollars, when it was opened", "The number of weeks until the account holds $\\$250$", "The amount added to the account, in dollars, each week", "The total amount in the account, in dollars, after $18$ weeks"], "correct": 2,
  "sol": r"<strong>Given:</strong> a linear model.<br><br>The $18$ multiplies $t$, so it is the slope: the change in the amount for each increase of $1$ week. The account gains $18$ dollars each week.<br><strong>Check:</strong> $f(1) - f(0) = 268 - 250 = 18$. ✓",
  "trap": r"Choice A describes the $250$, the amount at $t = 0$. The number that stands alone is the starting amount, and the number that multiplies the variable is the rate."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"The variable $y$ is directly proportional to $x$, and $y = 26$ when $x = 8$. What is the value of $y$ when $x = 20$?",
  "label": "$y =$", "accept": ["65"],
  "sol": r"<strong>Given:</strong> $y = kx$ and one pair of values.<br><br>$k = 26 \div 8 = 3.25$. When $x = 20$, $y = 3.25 \cdot 20 = 65$.<br><strong>Check:</strong> $20$ is $2.5$ times $8$, and $65$ is $2.5$ times $26$. ✓",
  "trap": r"Adding $12$ to $26$ because $x$ went up by $12$. A proportional relationship multiplies: each unit of $x$ goes with $3.25$ units of $y$."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"A team of $9$ volunteers can sort a shipment of donations in $8$ hours. If each volunteer works at the same rate, how many hours would it take $12$ volunteers to sort the same shipment?",
  "options": ["$5$", "$6$", r"$10\dfrac{2}{3}$", "$11$"], "correct": 1,
  "sol": r"<strong>Given:</strong> one job, so volunteers $\times$ hours is constant.<br><br>The job is $9 \cdot 8 = 72$ volunteer-hours. With $12$ volunteers, it takes $72 \div 12 = 6$ hours.<br><strong>Check:</strong> more volunteers should need fewer hours, and $6$ is less than $8$. ✓",
  "trap": r"Choice C comes from a direct proportion, $\dfrac{8}{9} \cdot 12$. That would mean that more volunteers take longer. Choices A and D subtract or add $3$ hours for the $3$ extra volunteers."},
 {"ess": True, "type": "mc", "diff": "Medium", "fig": "p4",
  "stem": r"Which of the graphs above could show a relationship in which $y$ is directly proportional to $x$?",
  "options": ["Graph A", "Graph B", "Graph C", "Graph D"], "correct": 2,
  "sol": r"<strong>Given:</strong> four graphs in the $xy$-plane.<br><br>A directly proportional relationship is $y = kx$: a line through the origin. Graph C is the only line that passes through the origin.<br><strong>Check:</strong> Graph A is a line, but it crosses the $y$-axis above the origin, so its equation has a constant added. ✓",
  "trap": r"Choosing Graph A because it is a straight line. Proportional asks for more than linear: the line has to pass through $(0, 0)$. Graph D is proportional to $x^2$, and Graph B shows an inverse variation."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"The value of a machine that was purchased for $\$12{,}500$ decreases by $8\%$ each year. The function $V(t) = 12{,}500c^t$ models the value, in dollars, $t$ years after the purchase. What is the value of the constant $c$?",
  "label": "$c =$", "accept": ["0.92", ".92"],
  "sol": r"<strong>Given:</strong> a decrease of $8\%$ each year.<br><br>Each year the machine keeps $100\% - 8\% = 92\%$ of its value, so the factor is $c = 0.92$.<br><strong>Check:</strong> after $1$ year, $12{,}500(0.92) = 11{,}500$. That is $1{,}000$ less, and $8\%$ of $12{,}500$ is $1{,}000$. ✓",
  "trap": r"Entering $0.08$ or $1.08$. The value $0.08$ is the rate of decrease, and $1.08$ would describe growth. A decrease of $8\%$ leaves $92\%$."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"The table shows four values of a function $f$." + vtab('$x$', nums([0, 1, 2, 3]), '$f(x)$', nums([64, 48, 36, 27])) + r"Which statement describes $f$?",
  "options": [r"$f$ is linear: $f(x)$ decreases by $16$ for each increase of $1$ in $x$.", r"$f$ is linear: $f(x)$ decreases by $12$ for each increase of $1$ in $x$.",
              r"$f$ is exponential: $f(x)$ decreases by $75\%$ for each increase of $1$ in $x$.", r"$f$ is exponential: $f(x)$ decreases by $25\%$ for each increase of $1$ in $x$."], "correct": 3,
  "desmos": ["(0,64),(1,48),(2,36),(3,27)"],
  "sol": r"<strong>Given:</strong> outputs at equal steps of $x$.<br><br><strong>Differences.</strong> $48 - 64 = -16$, $36 - 48 = -12$ and $27 - 36 = -9$. They are not equal, so $f$ is not linear.<br><strong>Ratios.</strong> $48 \div 64$, $36 \div 48$ and $27 \div 36$ are all $0.75$. They are equal, so $f$ is exponential with a factor of $0.75$.<br><strong>The percent.</strong> A factor of $0.75$ keeps $75\%$, which is a decrease of $25\%$.<br><strong>Check:</strong> $25\%$ of $64$ is $16$, and $64 - 16 = 48$. ✓",
  "trap": r"Choice C confuses the factor with the rate. The function keeps $75\%$ of its value at each step, so it loses $25\%$. Choice A looks only at the first step."},
 {"ess": True, "type": "ne", "diff": "Medium", "fig": "p7",
  "stem": r"The scatterplot above shows the amount $x$, in hundreds of dollars, that a store spent on advertising in each of $10$ weeks, and the number $y$ of units that it sold in that week. A line of best fit is also shown. It passes through $(0, 20)$ and $(5, 50)$. Based on the line of best fit, how many units are predicted for a week in which the store spends $\$1{,}200$ on advertising?",
  "label": "Units $=$", "accept": ["92"],
  "sol": r"<strong>Given:</strong> two points on the line of best fit, and an amount in dollars.<br><br><strong>The line.</strong> The slope is $\dfrac{50 - 20}{5 - 0} = 6$ and the intercept is $20$, so $y = 6x + 20$.<br><strong>The input.</strong> $x$ counts hundreds of dollars, so $\$1{,}200$ is $x = 12$.<br><strong>Predict.</strong> $6(12) + 20 = 92$ units.<br><strong>Check:</strong> at $x = 5$ the equation gives $30 + 20 = 50$, the second given point. ✓",
  "trap": r"Substituting $1{,}200$ for $x$. The variable $x$ counts hundreds of dollars, so $\$1{,}200$ is $x = 12$. Check the unit of each variable before you substitute."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"A line of best fit for the fares of $40$ taxi rides is $y = 0.45x + 3.20$, where $x$ is the length of a ride in minutes and $y$ is the predicted fare in dollars. Which of the following is the best interpretation of $0.45$ in this context?",
  "options": ["The predicted fare, in dollars, for a ride of $0$ minutes", "The predicted increase in the fare, in dollars, for each additional minute", "The predicted increase in the length of a ride, in minutes, for each additional dollar", "The average fare, in dollars, of the $40$ rides"], "correct": 1,
  "sol": r"<strong>Given:</strong> a line of best fit, which is a linear model.<br><br>The $0.45$ multiplies $x$, so it is the slope: the predicted change in $y$ for each increase of $1$ in $x$. Here that is $0.45$ dollars of fare for each additional minute.<br><strong>Check:</strong> a ride of $10$ minutes is predicted to cost $7.70$ dollars, and a ride of $11$ minutes $8.15$ dollars. The difference is $0.45$. ✓",
  "trap": r"Choice C reverses the rate. The slope is in dollars per minute, not in minutes per dollar. Choice A describes the intercept, $3.20$."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"The table shows three pairs of values." + vtab('$x$', nums([4, 6, 16]), '$y$', ['$36$', '$a$', '$9$']) + r"If $y$ varies inversely with $x$, what is the value of $a$?",
  "label": "$a =$", "accept": ["24"], "desmos": ["(4,36),(16,9)"],
  "sol": r"<strong>Given:</strong> an inverse variation, so the product $xy$ is the same for every pair.<br><br>$4 \cdot 36 = 144$ and $16 \cdot 9 = 144$. So $6a = 144$, and $a = 24$.<br><strong>Check:</strong> as $x$ rises from $4$ to $6$ to $16$, $y$ falls from $36$ to $24$ to $9$. ✓",
  "trap": r"Treating the table as linear and placing $a$ partway between $36$ and $9$. The table is not linear. The product of each pair is constant, and that product finds $a$."},
 {"ess": False, "type": "ne", "diff": "Medium-hard",
  "stem": r"The function $C(x) = \dfrac{45x + 360}{x} + k$ models the average cost, in dollars per item, when a shop produces $x$ items, where $k$ is a constant. When the shop produces $24$ items, the average cost is $\$68$ per item. What is the value of $k$?",
  "label": "$k =$", "accept": ["8"],
  "sol": r"<strong>Given:</strong> one known pair, $C(24) = 68$.<br><br><strong>Substitute.</strong> $\dfrac{45(24) + 360}{24} + k = 68$.<br><strong>The fraction.</strong> The numerator is $1{,}080 + 360 = 1{,}440$, and $1{,}440 \div 24 = 60$.<br><strong>Solve.</strong> $60 + k = 68$, so $k = 8$.<br><strong>Check:</strong> $45 + 15 + 8 = 68$, with each term of the numerator divided by $24$. ✓",
  "trap": r"Dividing only the $360$ by $24$ and leaving $45(24)$ as it is. The whole numerator is divided by $x$, so both terms are divided: $45 + 15 = 60$."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"A candle burns at a constant rate. It is $20.4$ centimeters tall after it has burned for $3$ hours, and $14.4$ centimeters tall after it has burned for $8$ hours. Which function gives the height $h$, in centimeters, of the candle after it has burned for $t$ hours?",
  "options": ["$h(t) = 20.4 - 1.2t$", "$h(t) = 24 - 6t$", "$h(t) = 24 + 1.2t$", "$h(t) = 24 - 1.2t$"], "correct": 3, "desmos": ["(3,20.4),(8,14.4)"],
  "sol": r"<strong>Given:</strong> two data points, $(3, 20.4)$ and $(8, 14.4)$.<br><br><strong>The slope.</strong> $\dfrac{14.4 - 20.4}{8 - 3} = -1.2$ centimeters per hour.<br><strong>The intercept.</strong> $20.4 = -1.2(3) + b$, so $b = 20.4 + 3.6 = 24$.<br><strong>The model.</strong> $h(t) = 24 - 1.2t$.<br><strong>Check:</strong> $h(8) = 24 - 9.6 = 14.4$. ✓",
  "trap": r"Choice A uses the height at $t = 3$ as the starting height. The intercept is the height at $t = 0$, which is $3.6$ centimeters more. Choice B uses the change in height, $6$, without dividing by the $5$ hours."},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"The distance that an object falls from rest is directly proportional to the square of the time that it has been falling. An object falls $44.1$ meters in $3$ seconds. How many meters does it fall in $5$ seconds?",
  "label": "Meters $=$", "accept": ["122.5"],
  "sol": r"<strong>Given:</strong> $d = kt^2$ and the pair $(3, 44.1)$.<br><br><strong>The constant.</strong> $44.1 = k(3)^2$, so $k = 44.1 \div 9 = 4.9$.<br><strong>Use it.</strong> At $t = 5$: $4.9(25) = 122.5$ meters.<br><strong>Check:</strong> $122.5 \div 25 = 4.9$, the same constant as $44.1 \div 9$. ✓",
  "trap": r"Using a plain proportion: $44.1 \div 3 = 14.7$, and $14.7 \cdot 5 = 73.5$. The distance is proportional to the square of the time, so square the time before you multiply by the constant."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "ne", "diff": "Medium-hard · percent blend", "fig": "c1",
  "stem": r"The scatterplot above shows the number of hours $x$ that each of $10$ students studied for a test, and the student’s score $y$. A line of best fit is also shown. It passes through $(0, 40)$ and $(10, 90)$. For the student who studied $2$ hours, the actual score is what percent greater than the score that the line of best fit predicts? (Enter the number without the percent sign.)",
  "label": "Percent $=$", "accept": ["20"],
  "sol": r"<strong>Given:</strong> a scatterplot with a line of best fit. Two values are needed at $x = 2$: one from the line and one from the data.<br><br><strong>The line.</strong> The slope is $\dfrac{90 - 40}{10 - 0} = 5$ and the intercept is $40$, so $y = 5x + 40$.<br><strong>Predicted.</strong> At $x = 2$: $5(2) + 40 = 50$.<br><strong>Actual.</strong> The data point at $x = 2$ is $(2, 60)$.<br><strong>Percent greater.</strong> $\dfrac{60 - 50}{50} = 0.20$, which is $20\%$.<br><strong>Check:</strong> $20\%$ of $50$ is $10$, and $50 + 10 = 60$. ✓",
  "trap": r"Dividing by the actual score, $60$, which gives about $16.7\%$. “Percent greater than the predicted score” compares the difference with the predicted score, so $50$ is the base.",
  "extrasIntro": r"Actual against predicted, as a percent. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"A line of best fit predicts $80$, and the actual value is $92$. The actual value is what percent greater than the predicted value?", "label": "$=$", "accept": ["15"], "exp": r"$\dfrac{92 - 80}{80} = 0.15$, which is $15\%$."},
   {"type": "ne", "q": r"A line of best fit predicts $250$, and the actual value is $235$. The actual value is what percent less than the predicted value?", "label": "$=$", "accept": ["6"], "exp": r"$\dfrac{250 - 235}{250} = 0.06$, which is $6\%$."},
   {"type": "ne", "q": r"The line of best fit $y = 12x + 30$ gives a predicted value at $x = 10$. The actual value there is $165$. The actual value is what percent greater than the predicted value?", "label": "$=$", "accept": ["10"], "exp": r"The line predicts $12(10) + 30 = 150$. Then $\dfrac{165 - 150}{150} = 0.10$, which is $10\%$."},
  ]},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"The table shows two pairs of values, where $a$ is a positive constant." + vtab('$x$', ['$3$', '$a$'], '$y$', ['$a$', '$48$']) + r"If $y$ is directly proportional to $x$, what is the value of $a$?",
  "label": "$a =$", "accept": ["12"],
  "sol": r"<strong>Given:</strong> a direct variation, so the ratio $\dfrac{y}{x}$ is the same for both pairs.<br><br><strong>Set the ratios equal.</strong> $\dfrac{a}{3} = \dfrac{48}{a}$.<br><strong>Cross-multiply.</strong> $a^2 = 144$.<br><strong>Choose the sign.</strong> $a$ is positive, so $a = 12$.<br><strong>Check:</strong> the pairs are $(3, 12)$ and $(12, 48)$, and each $y$ is $4$ times its $x$. ✓",
  "trap": r"Comparing across a row, such as $3$ with $a$. The constant ratio is inside each pair, $y$ to $x$. Write $\dfrac{y}{x}$ for each column, then set the two ratios equal.",
  "extrasIntro": r"A letter in two places. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"$y$ is directly proportional to $x$, and $a$ is positive. The pairs $(x, y)$ are $(2, a)$ and $(a, 50)$. Then $a =$", "label": "$=$", "accept": ["10"], "exp": r"$\dfrac{a}{2} = \dfrac{50}{a}$, so $a^2 = 100$ and $a = 10$."},
   {"type": "ne", "q": r"$y$ is directly proportional to $x$, and $a$ is positive. The pairs $(x, y)$ are $(5, a)$ and $(a, 45)$. Then $a =$", "label": "$=$", "accept": ["15"], "exp": r"$\dfrac{a}{5} = \dfrac{45}{a}$, so $a^2 = 225$ and $a = 15$."},
   {"type": "ne", "q": r"$y$ varies inversely with $x$, and $a$ is positive. The pairs $(x, y)$ are $(a, a)$ and $(4, 9)$. Then $a =$", "label": "$=$", "accept": ["6"], "exp": r"The products are equal: $a \cdot a = 4 \cdot 9$, so $a^2 = 36$ and $a = 6$."},
  ]},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"A crew of $10$ workers can build a wall in $39$ days, and each worker works at the same rate. After the crew has worked for $6$ days, $5$ more workers join. How many more days does it take to finish the wall?",
  "label": "Days $=$", "accept": ["22"],
  "sol": r"<strong>Given:</strong> one job, measured in worker-days, and a crew that changes partway through.<br><br><strong>The whole job.</strong> $10 \cdot 39 = 390$ worker-days.<br><strong>Done so far.</strong> $10 \cdot 6 = 60$ worker-days.<br><strong>Left.</strong> $390 - 60 = 330$ worker-days.<br><strong>The new crew.</strong> $10 + 5 = 15$ workers, and $330 \div 15 = 22$ days.<br><strong>Check:</strong> the original crew would need $33$ more days. A larger crew should need fewer, and $22$ is fewer than $33$. ✓",
  "trap": r"Dividing the whole job by the new crew: $390 \div 15 = 26$. The first $6$ days were worked by $10$ people, so find the worker-days that are left before you divide.",
 },
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"The function $f$ is defined by $f(x) = a \cdot b^x$, where $a$ and $b$ are positive constants. If $f(1) = 48$ and $f(3) = 108$, what is the value of $f(0)$?",
  "label": "$f(0) =$", "accept": ["32"], "desmos": ["(1,48),(3,108)"],
  "sol": r"<strong>Given:</strong> two known pairs for an exponential model with two constants.<br><br><strong>Divide the outputs.</strong> From $x = 1$ to $x = 3$ the output is multiplied by $b$ twice, so $b^2 = 108 \div 48 = 2.25$.<br><strong>The factor.</strong> $b$ is positive, so $b = 1.5$.<br><strong>The starting value.</strong> $f(1) = 1.5a = 48$, so $a = 32$. And $f(0) = a = 32$.<br><strong>Check:</strong> $32$, $48$, $72$, $108$: each output is $1.5$ times the one before it. ✓",
  "trap": r"Treating the function as linear. A line through $(1, 48)$ and $(3, 108)$ has a slope of $30$ and would give $f(0) = 18$. In an exponential model the outputs are multiplied by a constant factor, so divide the outputs instead of subtracting them."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"A line of best fit for the heights of the trees in an orchard is $y = 2.4x + 31$, where $x$ is the age of a tree in years and $y$ is its predicted height in feet. According to this model, how many years does it take for the predicted height of a tree to increase by $18$ feet?",
  "label": "Years $=$", "accept": ["15/2", "7.5"],
  "sol": r"<strong>Given:</strong> a slope of $2.4$ feet per year, and a change in height.<br><br>A change in $y$ uses only the slope: $2.4 \cdot (\text{years}) = 18$. So the number of years is $18 \div 2.4 = 7.5$.<br><strong>Check:</strong> $2.4(7.5) = 18$. ✓",
  "trap": r"Solving $2.4x + 31 = 18$. That asks when the height equals $18$ feet, and it gives a negative age. An increase of $18$ feet is a change, so the intercept is not part of it."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"The function $f$ is defined by $f(x) = ax^2 + 5$, where $a$ is a constant. The average rate of change of $f$ from $x = 1$ to $x = 4$ is $20$. What is the value of $a$?",
  "label": "$a =$", "accept": ["4"],
  "sol": r"<strong>Given:</strong> an average rate of change, and a model with one unknown constant.<br><br><strong>The two outputs.</strong> $f(4) = 16a + 5$ and $f(1) = a + 5$.<br><strong>The rate.</strong> $\dfrac{(16a + 5) - (a + 5)}{4 - 1} = \dfrac{15a}{3} = 5a$.<br><strong>Solve.</strong> $5a = 20$, so $a = 4$.<br><strong>Check:</strong> with $a = 4$, $f(4) = 69$ and $f(1) = 9$, and $\dfrac{69 - 9}{3} = 20$. ✓",
  "trap": r"Setting $f(4)$ equal to $20$. The $20$ is a rate: a change in the output divided by a change in the input. Write $f(4) - f(1)$ over $4 - 1$ first."},
 {"ess": False, "type": "mc", "diff": "Hard",
  "stem": r"A data set of $(x, y)$ pairs has a line of best fit with equation $y = -3.1x + 82$ and a correlation coefficient of $r = -0.88$. A new data set is made by adding $10$ to the $y$-value of each pair. Which statement about the new data set is true?",
  "options": [r"The line of best fit is $y = -3.1x + 92$, and $r$ is closer to $0$ than before.", r"The line of best fit is $y = -3.1x + 92$, and $r$ is still $-0.88$.",
              r"The line of best fit is $y = 6.9x + 82$, and $r$ is still $-0.88$.", r"The line of best fit is $y = -3.1x + 82$, and $r$ is now $0.88$."], "correct": 1,
  "sol": r"<strong>Given:</strong> each data point moves up by $10$.<br><br><strong>The line.</strong> The whole pattern of points moves up by $10$ without changing its shape, and the line of best fit moves up with it. The slope stays $-3.1$, and the intercept becomes $82 + 10 = 92$.<br><strong>The correlation.</strong> Each point is as far from the new line as it was from the old one, and the trend still falls. So $r$ stays $-0.88$.<br><strong>Check:</strong> a point that was $2$ above the old line is $2$ above the new line. ✓",
  "trap": r"Changing the slope, or the sign of $r$. Adding the same number to each $y$-value slides the scatterplot up. It does not tilt the pattern, and it does not move the points closer to the line or farther from it."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"q": r"The function $y = 220 - 12x$ gives the number of liters of water left in a tank $x$ minutes after a valve is opened. What does the $12$ represent?",
  "opts": ["The liters of water in the tank when the valve is opened", "The liters of water that leave the tank each minute", "The number of minutes until the tank is empty", "The liters of water left in the tank after $12$ minutes"], "correct": 1,
  "exp": r"The $12$ multiplies $x$, so it is the rate: $12$ liters leave the tank each minute. The $220$ is the starting amount."},
 {"q": r"$y$ varies inversely with $x$, and $y = 14$ when $x = 3$. What is the value of $y$ when $x = 7$?", "opts": ["$2$", "$6$", r"$\dfrac{98}{3}$", "$42$"], "correct": 1,
  "exp": r"The product is $14 \cdot 3 = 42$, and $42 \div 7 = 6$. The value $\dfrac{98}{3}$ comes from a direct proportion, and $42$ is the product itself."},
 {"q": r"A line of best fit has the equation $y = 1.6x + 9$. A data point at $x = 5$ lies above the line. Which could be the $y$-value of that data point?", "opts": ["$9$", "$15$", "$17$", "$20$"], "correct": 3,
  "exp": r"The line predicts $1.6(5) + 9 = 17$. A point above the line has an actual value greater than $17$, and $20$ is the only choice that is."},
]

# ---------------------------------------------------------------- FIGURES (coordinate graphs, drawn by the shell's graphSVG)
# Specs are Python dicts dumped to JS. An entry with `panels` is a row of small labelled graphs; anything else goes to
# graphSVG, which this builder extends with curves, a grid, first-quadrant axes (q1) and axis titles (xt, yt).
# Figure text is plain SVG and not MathJax, so a minus sign is typed as the character and a point label is plain text.


def scatter(pts, line, x_to, xmin, xmax, ymin, ymax, sx, sy, lx, ly, xt, yt, alt, w=330, h=270):
    """A first-quadrant scatterplot with a grid, axis titles and (when `line` is given) the line of best fit, drawn from the y-axis to x_to."""
    o = dict(q1=True, xl='', yl='', xt=xt, yt=yt, xmin=xmin, xmax=xmax, ymin=ymin, ymax=ymax, w=w, h=h, grid=dict(sx=sx, sy=sy, lx=lx, ly=ly), alt=alt,
             points=[dict(x=p[0], y=p[1]) for p in pts])
    if line:
        m, b = line
        o['segs'] = [dict(x1=0, y1=b, x2=x_to, y2=float(Fraction(str(m)) * Fraction(str(x_to)) + b), cls='ln')]
    return o


def mini(pts, alt):
    """A small scatterplot with no grid and no numbers, for the three pictures of r."""
    return dict(q1=True, xmin=-0.9, xmax=10.6, ymin=-0.9, ymax=10.6, w=150, h=140, alt=alt, points=[dict(x=p[0], y=p[1]) for p in pts])


FIGS = {}
# --- Rule 2: proportional, linear but not proportional, proportional to the square
FIGS['r_direct'] = dict(xmin=-1.2, xmax=9.6, ymin=-1.2, ymax=7.6, w=200, h=170, grid=dict(step=1, label=2),
    alt='the line y = 0.75x on a grid, passing through the origin and the points (4, 3) and (8, 6)',
    ox=-13, oy=-6, lines=[dict(m=0.75, b=0)], points=[dict(x=4, y=3), dict(x=8, y=6)])
FIGS['r_notdirect'] = dict(xmin=-1.2, xmax=9.6, ymin=-1.2, ymax=7.6, w=200, h=170, grid=dict(step=1, label=2),
    alt='the line y = 0.5x + 1 on a grid, crossing the y-axis at 1, so it misses the origin',
    lines=[dict(m=0.5, b=1)], points=[dict(x=0, y=1), dict(x=4, y=3), dict(x=8, y=5)])
FIGS['r_square'] = dict(xmin=-5.4, xmax=5.4, ymin=-1.2, ymax=7.6, w=200, h=170, grid=dict(step=1, label=2),
    alt='the parabola y = 0.25 x squared on a grid, with its vertex at the origin, passing through (2, 1) and (4, 4)',
    curves=[dict(a=0.25, b=0, c=0)], points=[dict(x=2, y=1), dict(x=4, y=4)])
# --- Rule 3: the curve xy = 24
FIGS['r_inverse'] = dict(xmin=-1.4, xmax=14.6, ymin=-1.4, ymax=14.6, w=270, h=260, grid=dict(step=2, label=4),
    alt='the curve xy = 24 in the first quadrant, falling from left to right through the points (2, 12), (4, 6) and (8, 3)',
    curves=[dict(inv=24, **{'from': 1.68, 'to': 14.3})],
    points=[dict(x=2, y=12, label='(2, 12)', dx=8, dy=-2), dict(x=4, y=6, label='(4, 6)', dx=8, dy=-4), dict(x=8, y=3, label='(8, 3)', dx=3, dy=-10)],
    labels=[dict(x=9.4, y=6.2, text='xy = 24', dx=0, dy=0)])
# --- Rule 5: seedlings, with the line y = 3x + 10
FIGS['r_scatter'] = scatter(SEED, SEED_LINE, x_to=10.4, xmin=-0.7, xmax=10.7, ymin=-3, ymax=47, sx=1, sy=5, lx=2, ly=10, xt='Age (weeks)', yt='Height (cm)',
    alt='a scatterplot of 10 points that rise from left to right, with a line of best fit through (0, 10) and (10, 40); five points are above the line and five are below it')
# --- Rule 6: three pictures of r
FIGS['rc_pos'] = mini(RC_POS, 'nine points that rise from left to right and lie close to a line: r is close to 1')
FIGS['rc_none'] = mini(RC_NONE, 'nine points scattered with no upward or downward trend: r is close to 0')
FIGS['rc_neg'] = mini(RC_NEG, 'nine points that fall from left to right and lie close to a line: r is close to -1')
# --- Step 5: cars, with the line y = -1.5x + 24
FIGS['s5'] = scatter(CARS, CARS_LINE, x_to=12, xmin=-0.8, xmax=12.7, ymin=-1.8, ymax=27.2, sx=1, sy=2, lx=2, ly=4, xt='Age (years)', yt='Resale value (thousands of dollars)',
    alt='a scatterplot of 11 points that fall from left to right, with a line of best fit through (0, 24) and (8, 12); the data point at x = 6 is (6, 16)')
# --- Practice 4: four small graphs, labelled A to D
PANEL = dict(xmin=-3.3, xmax=3.3, ymin=-3.3, ymax=3.3, w=150, h=150)
FIGS['p4a'] = dict(PANEL, alt='graph A: a rising line that crosses the y-axis above the origin', lines=[dict(m=0.7, b=1.3)])
FIGS['p4b'] = dict(PANEL, alt='graph B: a falling curve in the first quadrant that does not touch either axis', curves=[dict(inv=1.5, **{'from': 0.62, 'to': 3.2})])
FIGS['p4c'] = dict(PANEL, alt='graph C: a rising line through the origin', ox=-13, oy=-6, lines=[dict(m=1.2, b=0)])
FIGS['p4d'] = dict(PANEL, alt='graph D: a U-shaped curve with its lowest point at the origin', curves=[dict(a=0.45, b=0, c=0)])
FIGS['p4'] = dict(alt='four graphs labelled A, B, C and D',
    panels=[dict(t='A', fig='p4a'), dict(t='B', fig='p4b'), dict(t='C', fig='p4c'), dict(t='D', fig='p4d')])
# --- Practice 7: advertising and units sold, with the line y = 6x + 20
FIGS['p7'] = scatter(ADS, ADS_LINE, x_to=10.5, xmin=-0.7, xmax=10.7, ymin=-5.5, ymax=93, sx=1, sy=10, lx=2, ly=20, xt='Advertising (hundreds of dollars)', yt='Units sold',
    alt='a scatterplot of 10 points that rise from left to right, with a line of best fit through (0, 20) and (5, 50)')
# --- Challenge 1: hours studied and test score, with the line y = 5x + 40
FIGS['c1'] = scatter(STUDY, STUDY_LINE, x_to=10.4, xmin=-0.7, xmax=10.7, ymin=-6, ymax=108, sx=1, sy=10, lx=2, ly=20, xt='Hours studied', yt='Test score',
    alt='a scatterplot of 10 points that rise from left to right, with a line of best fit through (0, 40) and (10, 90); the data point at x = 2 is (2, 60), above the line')
N_FIGS = 12  # pictures on the page: 8 on the rules tab, 1 step, 2 practice (the four panels count as one), 1 challenge

FIG_JS = r'''
function fig(name) {
    var f = FIGS[name];
    if (!f) return '';
    if (f.panels) return '<div class="fig-row panels" role="group" aria-label="' + (f.alt || 'graphs') + '">' + f.panels.map(function(p) { return '<div class="panel"><div class="plab">' + p.t + '</div>' + graphSVG(FIGS[p.fig]) + '</div>'; }).join('') + '</div>';
    return graphSVG(f);
}'''
FIGS_JS = 'var FIGS = {\n' + ',\n'.join('    ' + json.dumps(k) + ': ' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in FIGS.items()) + '\n};' + FIG_JS

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules: <strong>a model describes how one quantity changes when another one changes, and each kind of model keeps something constant.</strong> '
              r'A linear model keeps the rate. A direct variation keeps the ratio. An inverse variation keeps the product. An exponential model keeps the factor. '
              r'Each question asks you to notice which kind of model you have, what its numbers mean, and what it predicts.')
TAB3_TOOLBAR = ('There is no time limit here. You can enter fractions as 3/4 or 0.75; both are accepted. Negative answers need the minus sign. '
                'Sections A to E use the starred rules, and sections F and G cover the unstarred ones. Section H returns to Rule 1: writing an equation from a word problem. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Twelve SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. Two include a graph, and two include a table. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: which kind of model is it, and does the question ask what a number means or what the model predicts? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it, and <em>Load into Desmos</em> places a question&#39;s data points in the graph when it has some. '
              r'Use Desmos when it helps: plotting data points to see a trend, or fitting a line to a table. '
              r'For the meaning of a slope or an intercept, reading the model is usually quicker.')
TAB5_INTRO = (r'These seven questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (a percent comparison on a scatterplot, a letter in two places in a table, a job with a change of crew, '
              r'an exponential model from two points, a slope used backward, an average rate with an unknown constant, a data set that shifts). '
              r'The first question blends a percent comparison into a scatterplot. The ' + 'PERCENT_LINK_HERE' + r' sheet covers percent change. '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the two marked <em>extra</em> lean on the unstarred rules.').replace('PERCENT_LINK_HERE', PERCENT_LINK)
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time a question gives you a model. Make it an if-then. '
                   r'(Shape: “When a question asks what a number in a model means, I ______ before I look at the choices.”)')
# On a phone a three-column table leaves the last column a few letters wide, so each row becomes a small block:
# the name and the equation on one line, and the last cell under them with its column heading in front.
STACK_CSS = ('@media (max-width: 560px) { .cases.stack, .cases.stack tbody, .cases.stack tr { display: block; } .cases.stack thead { display: none; } '
             '.cases.stack tr { padding: 10px 12px; border-top: 1px solid #F1E6D2; } .cases.stack tr:first-child { border-top: none; } '
             '.cases.stack td { display: inline; padding: 0; border: none; } .cases.stack td.fname { white-space: normal; margin-right: 8px; } '
             '.cases.stack td:last-child { display: block; margin-top: 5px; } '
             ".cases.stack td:last-child::before { content: 'Stays the same: '; font-family: 'Inter', sans-serif; font-size: 11px; font-weight: 700; "
             'text-transform: uppercase; letter-spacing: 0.7px; color: #A8894F; } }')

# The shell draws lines, dashed segments, points, polygons. This sheet adds: general curves (a parabola, y = inv / x,
# or any function, with gaps), polylines, horizontal and vertical dashed lines, thick highlights on the axes, a grid
# with its own step on each axis, and axis titles.
CURVES_JS = r'''    if (o.xt) s += '<text class="sm" text-anchor="middle" x="' + X((o.q1 ? xmax : xmin + xmax) / 2) + '" y="' + (Y(0) + 29) + '">' + o.xt + '</text>';
    if (o.yt) { var tyx = X(0) - (o.ytd || 30), tyy = Y((o.q1 ? ymax : ymin + ymax) / 2); s += '<text class="sm" text-anchor="middle" transform="rotate(-90 ' + tyx + ' ' + tyy + ')" x="' + tyx + '" y="' + tyy + '">' + o.yt + '</text>'; }
    (o.curves || []).forEach(function(c) {
        // y = a x^2 + b x + c, or y = inv / x, or any function c.f, sampled across [from, to] and split at gaps
        var fn = c.f || (c.inv != null ? function(x) { return c.inv / x; } : function(x) { return c.a * x * x + c.b * x + c.c; });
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

# grid: {step, label} as on the other sheets, or {sx, sy, lx, ly} for a different step on each axis. With o.q1 (a
# first-quadrant figure) the grid starts at the axes and stops at the last full step.
GRID_JS = r'''    if (o.grid) {
        var gd = o.grid, gsx = gd.sx || gd.step || 1, gsy = gd.sy || gd.step || 1, glx = gd.lx || gd.label || 0, gly = gd.ly || gd.label || 0, gn = gd.nudge || {}, k;   // nudge: move one x-axis number sideways, in pixels
        var gx0 = o.q1 ? 0 : xmin, gy0 = o.q1 ? 0 : ymin, gx1 = o.q1 ? Math.floor(xmax / gsx + 1e-9) * gsx : xmax, gy1 = o.q1 ? Math.floor(ymax / gsy + 1e-9) * gsy : ymax;
        for (k = Math.ceil(gx0 / gsx - 1e-9); k * gsx <= gx1 + 1e-9; k++) s += '<line class="grid" x1="' + X(k * gsx) + '" y1="' + Y(gy0) + '" x2="' + X(k * gsx) + '" y2="' + Y(gy1) + '"/>';
        for (k = Math.ceil(gy0 / gsy - 1e-9); k * gsy <= gy1 + 1e-9; k++) s += '<line class="grid" x1="' + X(gx0) + '" y1="' + Y(k * gsy) + '" x2="' + X(gx1) + '" y2="' + Y(k * gsy) + '"/>';
        if (glx && ymin <= 0 && ymax >= 0) for (k = Math.ceil(gx0 / glx - 1e-9); k * glx <= (o.q1 ? gx1 + 1e-9 : xmax - 0.5); k++) if (k !== 0) s += '<text class="sm" text-anchor="middle" x="' + (X(k * glx) + (gn[k * glx] || 0)) + '" y="' + (Y(0) + 14) + '">' + (k * glx < 0 ? '−' + (-k * glx) : k * glx) + '</text>';
        if (gly && xmin <= 0 && xmax >= 0) for (k = Math.ceil(gy0 / gly - 1e-9); k * gly <= (o.q1 ? gy1 + 1e-9 : ymax - 0.5); k++) if (k !== 0) s += '<text class="sm" text-anchor="end" x="' + (X(0) - 5) + '" y="' + (Y(k * gly) + 4) + '">' + (k * gly < 0 ? '−' + (-k * gly) : k * gly) + '</text>';
    }
'''

# figure classes on top of the shell's figure styles; the fig-row rules match sheet 3
FIG_RULES = [
    ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }",
    ".fig .grid { stroke: rgba(45,45,45,0.13); stroke-width: 1; }",
    ".fig .dom { stroke: #BC6C26; stroke-width: 6; stroke-linecap: round; opacity: 0.5; }",
    ".fig text.sm { font-family: 'Inter', sans-serif; font-size: 11px; font-style: normal; fill: #5A5A5A; }",
]
PANEL_RULES = [
    ".fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-start; justify-content: center; margin: 4px 0 10px; }",
    ".fig-row .fig { margin: 4px 0; }",
    ".panel { text-align: center; }",
    ".panel .plab { font-family: 'Inter', sans-serif; font-size: 13px; font-weight: 700; color: #21442B; }",
]
FIG_CSS = '\n'.join(FIG_RULES + PANEL_RULES) + r'''
.ref-page .fig-row { margin-left: 24px; }
.ref-ex .vtab { margin: 2px 0 8px; }
.figcap { text-align: center; }
.figcap .cap { font-family: 'Inter', sans-serif; font-size: 12.5px; color: #5A5A5A; margin: -2px 0 8px; }
@media (max-width: 768px) { .ref-page .fig-row { margin-left: 0; } }'''
# the same figure styles, on one line, for the downloaded results report (which has its own style block)
REPORT_FIG_CSS = (".fig{display:block;margin:4px 0 10px;max-width:100%;height:auto}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln{stroke:#21442B;stroke-width:2;fill:none}"
                  ".fig .dash{stroke:#8B6914;stroke-width:1.4;stroke-dasharray:5 4;fill:none}.fig .pt{fill:#21442B}.fig .shade{fill:rgba(221,162,94,0.25);stroke:none}"
                  ".fig text{font-family:\"Times New Roman\",Georgia,serif;font-size:13px;fill:#2D2D2D}.fig text.it{font-style:italic}" +
                  ''.join(re.sub(r'\s*([{};:,])\s*', r'\1', r).replace(';}', '}') for r in FIG_RULES + PANEL_RULES))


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
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Modeling and Scatterplots</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Modeling and Scatterplots</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; MODELING AND SCATTERPLOTS')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Modeling and Scatterplots')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Modeling Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Modeling rules</h2>')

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
        "The walkthrough covers each rule with a worked example, a common mistake to watch for, and a short check for understanding. Start with the starred rules, and try each problem on paper before you reveal the solution.")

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
        '<p style="font-size:14px; margin-top:10px;">For slope as a rate of change, see <a href="' + LINEAR_URL + '" ' + A_STYLE + '>Linear Equations &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For ratios, unit rates and more practice with the two variations, see <a href="' + RATIOS_URL + '" ' + A_STYLE + '>Ratios, Rates and Proportions &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For growth and decay factors, half-life and compound interest, see <a href="' + EXPO_URL + '" ' + A_STYLE + '>Exponents and Exponential Models &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For a line of best fit in the calculator, see Move 9 of <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Ready for the next topic? Continue the series with <a href="' + NEXT_URL + '" ' + A_STYLE + '>' + NEXT_TITLE + ' &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)

    # --- figures: FIGS and fig(), then the extensions inside the shell's graphSVG
    start = html.index('var FIGS = {')
    tail = "function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }"
    end = html.index(tail) + len(tail)
    html = html[:start] + FIGS_JS + html[end:]
    html = replace_once(html,
        """    s += '<defs><marker id="' + id + '" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2D2D2D"/></marker></defs>';""",
        """    s += '<defs><marker id="' + id + '" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2D2D2D"/></marker>' +
        '<clipPath id="clip' + id + '"><rect x="' + X(xmin) + '" y="' + Y(ymax) + '" width="' + (X(xmax) - X(xmin)) + '" height="' + (Y(ymin) - Y(ymax)) + '"/></clipPath></defs>';""")
    # q1: a first-quadrant figure, whose axes start at the origin
    html = replace_once(html, """'<line class="ax" x1="' + X(xmin) + '" y1="' + Y(0) + '" x2="' + X(xmax) + '" y2="' + Y(0) + '" marker-end""",
                        """'<line class="ax" x1="' + X(o.q1 ? 0 : xmin) + '" y1="' + Y(0) + '" x2="' + X(xmax) + '" y2="' + Y(0) + '" marker-end""")
    html = replace_once(html, """'<line class="ax" x1="' + X(0) + '" y1="' + Y(ymin) + '" x2="' + X(0) + '" y2="' + Y(ymax) + '" marker-end""",
                        """'<line class="ax" x1="' + X(0) + '" y1="' + Y(o.q1 ? 0 : ymin) + '" x2="' + X(0) + '" y2="' + Y(ymax) + '" marker-end""")
    html = replace_once(html, """s += '<text class="it" x="' + (X(0) - 12) + '" y="' + (Y(0) + 14) + '">O</text>';""",
                        """s += '<text class="it" x="' + (X(0) + (o.ox == null ? -12 : o.ox)) + '" y="' + (Y(0) + (o.oy == null ? 14 : o.oy)) + '">O</text>';""")   # ox, oy: move the O when a line runs through its usual spot
    html = replace_once(html, "    if (o.poly) {\n", GRID_JS + "    if (o.poly) {\n")
    html = replace_once(html, "    (o.lines || []).forEach(function(l) {\n", CURVES_JS + "    (o.lines || []).forEach(function(l) {\n")
    # axis names other than x and y; an empty name leaves the letter out (a scatterplot has axis titles instead)
    html = replace_once(html, """(Y(0) + 15) + '">x</text>';""", """(Y(0) + 15) + '">' + (o.xl != null ? o.xl : 'x') + '</text>';""")
    html = replace_once(html, """(Y(ymax) + 6) + '">y</text>';""", """(Y(ymax) + 6) + '">' + (o.yl != null ? o.yl : 'y') + '</text>';""")
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS + '\n' + STACK_CSS + '\n' + DZ_BADGE_CSS)

    # --- Skill Practice items can carry a figure; it sits between the question and the answer row
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report (practice, challenge and any Skill Practice rep that has one)
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, ": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '')).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- misc: storage key, last-starred-step hint, step count
    html = html.replace('sat-linear-sheet:rule', 'sat-modeling-sheet:rule')
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(i === %d ? 'That was the last starred step. The next two cover ideas that come up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    html = replace_once(html, "Step 1 of 9", "Step 1 of %d" % len(STEPS))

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


# ---------------------------------------------------------------- SKILL AND MISTAKE TAGS
# Torin, 2026-12-25 and 12-26: every question carries a skill tag (an id of the SAT skills map, skill-map.json) and every
# wrong choice a mistake tag (an id of the shared mistake list, mistakes.json), for the question bank, the skill tree and
# the diagnostic. The rules are in the tagging guide (https://claude.ai/artifact/KXgEFukJtwT8Emg8gyfhD7); the format of
# this table, and the command that prints the sheet's tag file, are in sat_tags.py. The table is data only: the page this
# builder writes does not change with it. Tagged by Opus 5.5 (high effort) on 2026-12-26, after the sheet was built.
TAG_SOURCE = 'sat-math-modeling-and-scatterplots'
TAG_TITLE = 'SAT Math 8: Modeling and Scatterplots'
TAG_DIFFICULTY = {
    'medium': 'Q7 F9 F13 F14 F18 F19 F23 F24 F26 F30 F31 F32 F33 F34 F35 X3',
}
TAGS = {
    'Q1': 'linear-function-change-in-output',
    'Q2': 'direct-variation',
    'Q3': 'inverse-variation',
    'Q4': 'exponential-growth-decay-factor',
    'Q5': 'best-fit-predict',
    'Q6': 'correlation-coefficient',
    'Q7': 'average-rate-of-change',
    'F1': 'linear-model-interpret-intercept',
    'F2': 'linear-model-interpret-slope',
    'F3': 'linear-function-change-in-output',
    'F4': 'linear-model-predict',
    'F5': 'slope-as-rate-of-change',
    'F6': 'direct-variation',
    'F7': 'direct-variation',
    'F8': 'direct-variation',
    'F9': 'direct-variation',
    'F10': 'direct-variation',
    'F11': 'inverse-variation',
    'F12': 'inverse-variation',
    'F13': 'inverse-variation',
    'F14': 'inverse-variation',
    'F15': 'inverse-variation',
    'F16': 'exponential-growth-decay-factor',
    'F17': 'exponential-growth-decay-factor',
    'F18': 'table-write-exponential',
    'F19': 'exponential-model-write',
    'F20': 'linear-model-predict',
    'F21': 'best-fit-predict',
    'F22': 'slope-from-two-points',
    'F23': 'best-fit-actual-vs-predicted',
    'F24': 'best-fit-predict',
    'F25': 'data-model-interpret-slope',
    'F26': 'best-fit-actual-vs-predicted',
    'F27': 'correlation-coefficient',
    'F28': 'correlation-coefficient',
    'F29': 'best-fit-predict',
    'F30': 'best-fit-predict',
    'F31': 'linear-model-find-constant',
    'F32': 'exponential-find-constant-from-point',
    'F33': 'average-rate-of-change',
    'F34': 'average-rate-of-change',
    'F35': 'linear-model-find-constant',
    'F36': 'linear-equation-from-words',
    'F37': 'linear-equation-from-words',
    'F38': 'linear-equation-from-words',
    'P1': ('linear-model-interpret-slope', {'A': ('setup.rate-and-start-swapped', 'Described the 250, the amount at t = 0, where 18 multiplies t.'),
            'B': ('concept.input-output-swapped', 'Read 18 as a number of weeks, an input, where it is dollars added each week.'),
            'D': ('misread.amount-for-change', 'Read 18 as a time and gave a total amount, where 18 is the change each week.')}),
    'P2': 'direct-variation',
    'P3': ('inverse-variation', {'A': ('setup.added-for-multiplied', 'Took off 3 hours for the 3 extra volunteers. Workers and hours multiply to a constant.'),
            'C': ('setup.direct-for-inverse', '8/9 · 12: a direct proportion, so more volunteers would take longer.'),
            'D': ('setup.added-for-multiplied', 'Added 3 hours for the 3 extra volunteers. Workers and hours multiply to a constant.', 'alt:setup.direct-for-inverse')}),
    'P4': ('proportional-identify', {'A': ('concept.line-called-proportional', 'A straight line that does not pass through (0, 0).'),
            'B': ('setup.direct-for-inverse', 'Graph B is an inverse variation: y goes down as x goes up.'),
            'D': ('concept', 'Graph D is proportional to x squared, a curve through the origin, not to x.')}),
    'P5': 'exponential-growth-decay-factor',
    'P6': ('linear-vs-exponential-from-table', {'A': ('misread.missed-condition', 'Looked only at the first step, 64 to 48. The next steps drop by 12 and 9.'),
            'B': ('misread.missed-condition', 'Looked only at the second step, 48 to 36. The steps are not equal, so f is not linear.'),
            'C': ('setup.rate-used-as-factor', 'Read the factor 0.75 as the percent lost. f keeps 75% of its value, so it loses 25%.', 'gap:exponential-interpret-base')}),
    'P7': 'best-fit-predict',
    'P8': ('data-model-interpret-slope', {'A': ('setup.rate-and-start-swapped', 'Described the intercept, 3.20, where 0.45 multiplies x.'),
            'C': ('concept.input-output-swapped', 'Reversed the rate: minutes per dollar, where the slope is dollars per minute.'),
            'D': ('misread.other-quantity', 'The average fare of the rides is a different quantity from the slope.')}),
    'P9': 'inverse-variation',
    'P10': 'linear-model-find-constant',
    'P11': ('linear-function-from-two-values', {'A': ('setup.point-value-as-start', 'Used the height at t = 3, 20.4, as the starting height.', 'gap:find-y-intercept'),
            'B': ('setup', 'Used the change in height, 6, as the rate, without dividing by the 5 hours.', 'gap:slope-from-two-points'),
            'C': ('signs', 'A rising slope for a candle that burns down.', 'gap:slope-from-two-points')}),
    'P12': 'direct-variation',
    'C1': 'best-fit-actual-vs-predicted',
    'C1a': 'best-fit-actual-vs-predicted',
    'C1b': 'best-fit-actual-vs-predicted',
    'C1c': 'best-fit-actual-vs-predicted',
    'C2': 'direct-variation',
    'C2a': 'direct-variation',
    'C2b': 'direct-variation',
    'C2c': 'inverse-variation',
    'C3': 'inverse-variation',
    'C4': 'exponential-find-constant-from-point',
    'C5': 'data-model-interpret-slope',
    'C6': 'average-rate-of-change',
    'C7': ('correlation-coefficient', {'A': ('concept', 'Expected r to weaken. Adding 10 to each y slides the points up together, so they stay as close to the line.'),
            'C': ('concept', 'Added the 10 to the slope. Adding 10 to each y moves the intercept and leaves the slope.'),
            'D': ('concept', 'Flipped the sign of r and kept the line. A slide up does not change the direction of the pattern.')}),
    'X1': ('linear-model-interpret-slope', {'A': ('setup.rate-and-start-swapped', 'Described the 220, the starting amount, where 12 multiplies x.'),
            'C': ('misread.other-quantity', 'The time until the tank is empty is 220/12, a different quantity.'),
            'D': ('concept.input-output-swapped', 'Read 12 as a number of minutes, an input, where it is liters per minute.')}),
    'X2': ('inverse-variation', {'A': ('setup', '14 ÷ 7, with the 3 left out of the product.'),
            'C': ('setup.direct-for-inverse', '14 · 7/3: a direct proportion where the product xy stays the same.'),
            'D': ('misread.stopped-early', '42 is the constant product k, one step before dividing by 7.')}),
    'X3': ('best-fit-actual-vs-predicted', {'A': ('misread.other-quantity', '9 is the intercept, the prediction at x = 0.'),
            'B': ('concept', '15 is less than the prediction of 17, so the point is below the line.'),
            'C': ('solutions.boundary-value-counted', '17 is the prediction itself, a point on the line, not above it.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
