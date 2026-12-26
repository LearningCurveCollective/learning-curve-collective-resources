#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-11-Inequalities-and-Absolute-Value.html from the linear-equations sheet's
shell. Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the
content swaps. This sheet covers solving a linear inequality, writing one from words, one inequality in
the xy-plane, systems of inequalities, absolute value equations (these five starred), then absolute value
inequalities and intervals, the greatest or least value in a region (two lines, or a line and a parabola)
and the combined range of two intervals (unstarred). All questions use original numbers.

Source: Tips 10, 11, 35 and 36 of the prep book Torin assigns (question types only, new numbers). The
book has no page on solving a one-variable inequality or on word problems; Rules 1 and 2 add them, since
no other sheet in the series teaches inequalities.

New on this sheet: the Desmos badge (a small link beside a rule's name to the matching move in the SAT
Desmos sheets; the shared copy is desmos_badge.py in the project files), number-line figures (numlineSVG),
shaded regions and dashed boundary lines in coordinate graphs, and open points.
It was copied from build_polynomials.py (the voice pass, figures carried into the tutor report, the curve
and grid extensions). Figure specs are Python dicts here, so the answer checker can read them.
Answer key: verify_inequalities.py (same folder) recomputes every answer."""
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
OUT = ROOT + '/test-prep/sat/SAT-Math-11-Inequalities-and-Absolute-Value.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINEAR_URL = SITE + 'test-prep/sat/SAT-Math-1-Linear-Equations.html'
QUAD_URL = SITE + 'test-prep/sat/SAT-Math-2-Quadratics.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
DESMOS2_URL = SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-9-Polynomials-and-Factoring.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Polynomials and Factoring'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

# ---------------------------------------------------------------- text helpers
MATH_RE = re.compile(r'\$\$.*?\$\$|\$(?:\\.|[^$\\])+?\$', re.S)


def nw(s):
    """Keep inline math glued to the punctuation that follows it (house style), and write the less-than and
    greater-than signs inside math as character entities, so that the page never holds a bare angle bracket in its text."""
    out, pos = [], 0
    for m in MATH_RE.finditer(s):
        out.append(s[pos:m.start()])
        seg, end = m.group(0).replace('<', '&lt;').replace('>', '&gt;'), m.end()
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

# ---------------------------------------------------------------- the Desmos badge (shared with the other new SAT sheets: desmos_badge.py)
DESMOS_SHEETS = {
    1: ('SAT Desmos 1: Core Moves', DESMOS1_URL),
    2: ('SAT Desmos 2: Next Steps', DESMOS2_URL),
}
DZ_ICON = ('<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M1.5 1v9.5H11" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
           '<path d="M2.6 8.8C4.4 8.4 4.9 3 6.8 3s2 3.4 3.6 3.9" fill="none" stroke="#BC6C26" stroke-width="1.3" stroke-linecap="round"/></svg>')
# The move names as the Desmos sheets print them. verify_inequalities.py compares each badge on this sheet with this table.
DESMOS_MOVES = {
    (1, 2): 'Read the gray dots',
    (1, 3): 'Intersections solve systems, and many single equations',
    (1, 7): 'Shade the inequalities',
    (2, 6): 'Curves that cross: nonlinear systems and circles',
}


def dbadge(sheet, move):
    """The badge for one move: dbadge(1, 7)."""
    title, url = DESMOS_SHEETS[sheet]
    move_name = DESMOS_MOVES[(sheet, move)]
    return ('<a class="dz-badge" href="' + url + '#move-' + str(move) + '" target="_blank" rel="noopener" title="' + title + ', Move ' + str(move) + ': ' + move_name +
            '" aria-label="Desmos route: ' + title + ', Move ' + str(move) + ', ' + move_name + ' (opens in a new tab)">' + DZ_ICON + 'Desmos ' + str(sheet) + ' &middot; Move ' + str(move) + '</a>')


DZ_BADGE_CSS = r'''.dz-badge { display: inline-flex; align-items: center; gap: 5px; margin-left: 10px; padding: 2px 10px 2px 8px; border: 1.5px solid rgba(57,134,78,0.5); border-radius: 999px; background: rgba(57,134,78,0.07); color: var(--green-dark); font-family: 'Inter', sans-serif; font-size: 10.5px; font-weight: 700; font-style: normal; letter-spacing: 0.6px; text-transform: uppercase; text-decoration: none; white-space: nowrap; vertical-align: 2px; line-height: 1.5; transition: background 0.15s, border-color 0.15s; }
.dz-badge:hover, .dz-badge:focus-visible { background: rgba(57,134,78,0.16); border-color: var(--green-light); }
.dz-badge svg { width: 12px; height: 12px; flex: none; }
.legend .dz-badge { margin-left: 0; margin-right: 6px; vertical-align: 0; }
@media (max-width: 768px) { .ref-rule-line .dz-badge { margin-left: 0; margin-top: 4px; } .ref-rule-line .rname { margin-right: 10px; } }'''
DZ_LEGEND = ('<span><span class="dz-badge" aria-hidden="true">' + DZ_ICON + 'Desmos</span><strong>Desmos route:</strong> the rule has a calculator route. '
             'The badge opens the matching move in the SAT Desmos sheets.</span>')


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


def figrow(*names):
    return '<div class="fig-row">' + ''.join(figslot(n).strip() for n in names) + '</div>\n'


def lead(text):
    return '<p class="ref-lead">' + text + '</p>\n'


def fbox(*rows):
    return '<div class="fbox">\n' + ''.join(rows) + '</div>\n'


def table(head, rows):
    """A `cases` table: the first cell of each row is the bold name cell."""
    return ('<div class="tbl-wrap"><table class="cases"><thead><tr>' + ''.join('<th>' + h + '</th>' for h in head) + '</tr></thead><tbody>\n' +
            ''.join('<tr><td class="fname">' + r[0] + '</td>' + ''.join('<td>' + c + '</td>' for c in r[1:]) + '</tr>\n' for r in rows) +
            '</tbody></table></div>\n')


def dz(rows, cap='Type this in Desmos'):
    """Mock of the Desmos expression list (the markup of desmos_common.dz, so it matches the Desmos sheets).
    rows: list of dicts {x: latex, see: text}"""
    h = '<div class="dz" role="group" aria-label="Lines to type in Desmos and what to look for"><div class="dz-cap">' + cap + '</div>'
    for i, r in enumerate(rows, 1):
        h += '<div class="dz-row"><span class="dz-n">' + str(i) + '</span><div class="dz-main"><div class="dz-x">$' + r['x'] + '$</div>'
        if r.get('see'):
            h += '<div class="dz-see">' + r['see'] + '</div>'
        h += '</div></div>'
    return h + '</div>\n'


def load_btn(lines, text):
    """A Load into Desmos button for the Rules tab (the shell's loadDesmos opens the calculator panel with these lines).
    Each line is Desmos LaTeX. Backslashes are doubled for the script string, and angle brackets are written as entities for the attribute."""
    js = ', '.join("'" + l.replace('\\', '\\\\').replace('<', '&lt;').replace('>', '&gt;') + "'" for l in lines)
    return ('<div class="dz-try"><button class="btn btn-ghost btn-sm" onclick="loadDesmos([' + js +
            '])" title="Load these lines into the calculator">&#128202; Load into Desmos</button><span>' + text + '</span></div>\n')


LINEAR_LINK = '<a href="' + LINEAR_URL + '" ' + A_STYLE + '>Linear Equations</a>'
QUAD_LINK = '<a href="' + QUAD_URL + '" ' + A_STYLE + '>Quadratics</a>'
D1_LINK = '<a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves</a>'
D2_LINK = '<a href="' + DESMOS2_URL + '" ' + A_STYLE + '>SAT Desmos 2: Next Steps</a>'

# ---------------------------------------------------------------- TAB 1: RULES
RULES = ''.join([
    r'''
<p class="ref-intro">An equation usually has one solution or two. An inequality has a whole range of solutions, so its answer is a region: part of a number line, or part of the $xy$-plane. Absolute value is on this sheet as well because it measures a distance, and a statement about a distance is a statement about a range. Rules 1 and 2 cover solving an inequality and writing one from words. Rules 3 and 4 move to the $xy$-plane, where the solutions are a shaded region. Rule 5 covers absolute value equations. Rules 6 to 8 come up less often: absolute value inequalities, the greatest or least value in a region, and the combined range of two intervals. Different forms reveal different information, so notice what you have been given before you start the algebra. As you practice, start by identifying the question type. Then decide whether Desmos or algebra makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span>''' + DZ_LEGEND + r'''</div>
''',
    rule(1, 'Solve a linear inequality', True,
         lead(r'Solve an inequality the way you solve an equation: do the same thing to both sides until the variable is alone. One step is different. When you multiply or divide both sides by a negative number, reverse the inequality sign.') +
         figrow('r_nl_a', 'r_nl_b') +
         fbox(frow('the four signs', r'$<$ less than &nbsp;·&nbsp; $>$ greater than &nbsp;·&nbsp; $\leq$ less than or equal to &nbsp;·&nbsp; $\geq$ greater than or equal to'),
              frow('add or subtract', r'the sign stays: $x + 5 < 12$ gives $x < 7$'),
              frow('multiply or divide by a positive number', r'the sign stays: $4x \geq 20$ gives $x \geq 5$'),
              frow('multiply or divide by a negative number', r'the sign reverses: $-3x < 12$ gives $x > -4$'),
              frow('why it reverses', r'$2 < 5$, but $-2 > -5$. Multiplying by a negative number reverses the order of two numbers'),
              frow('three parts', r'$-1 < 2x + 3 \leq 11$: do each step to all three parts. Subtract $3$: $-4 < 2x \leq 8$. Divide by $2$: $-2 < x \leq 4$'),
              frow('on a number line', r'an open circle for $<$ or $>$: the endpoint is not a solution. A closed circle for $\leq$ or $\geq$: the endpoint is a solution')) +
         ex('A', r'$3x - 7 > 11$: add $7$ to get $3x > 18$, then divide by $3$ to get $x > 6$. Dividing by a positive number keeps the sign. The first number line shows the solutions.') +
         ex('B', r'$5 - 2x \geq 17$: subtract $5$ to get $-2x \geq 12$. Divide by $-2$ and reverse the sign: $x \leq -6$. Check with $x = -7$: $5 + 14 = 19$, and $19 \geq 17$. ✓') +
         ex('C', r'$4x + 9 < 7x - 6$: subtract $4x$ and add $6$ to get $15 < 3x$. Divide by $3$: $5 < x$, which is the same as $x > 5$. Collecting the $x$ terms on the side with the larger coefficient avoids dividing by a negative number.') +
         ex('D', r'Integer answers: the least integer that satisfies $x > 5$ is $6$, because $5$ is not included. The greatest integer that satisfies $x \leq -6$ is $-6$, because the endpoint is included.') +
         note(r'Check a solved inequality by testing one number from your answer in the original inequality. A number outside your answer should make it false.')),
    rule(2, 'From words to an inequality', True,
         lead(r'Many inequality questions are word problems, and most of the work is the translation. Find the quantity that has a limit. Write an expression for it, then choose the sign from the words. Last, decide whether the endpoint itself is allowed.') +
         fbox(frow('at least &nbsp;·&nbsp; no less than &nbsp;·&nbsp; a minimum of', r'$\geq$ &nbsp; “at least $12$ hours” is $h \geq 12$'),
              frow('at most &nbsp;·&nbsp; no more than &nbsp;·&nbsp; a maximum of', r'$\leq$ &nbsp; “no more than $30$ pounds” is $w \leq 30$'),
              frow('more than &nbsp;·&nbsp; greater than &nbsp;·&nbsp; exceeds', r'$>$ &nbsp; “more than $50$ points” is $p > 50$'),
              frow('less than &nbsp;·&nbsp; fewer than &nbsp;·&nbsp; under', r'$<$ &nbsp; “fewer than $8$ errors” is $e < 8$'),
              frow('between, inclusive', r'“between $3$ and $9$, inclusive” is $3 \leq x \leq 9$'),
              frow('a total with a limit', r'(amount for each) $\times$ (how many) $+$ (fixed amount), compared with the limit'),
              frow('whole-number answers', r'solve first, then choose the whole number that the situation allows')) +
         ex('A', r'A print shop charges a $\$45$ setup fee plus $\$12$ for each shirt. With a budget of $\$200$, the number of shirts $n$ satisfies $12n + 45 \leq 200$, so $12n \leq 155$. Since $155 \div 12$ is about $12.9$, the greatest whole number of shirts is $12$.') +
         ex('B', r'A student has test scores of $82$, $75$ and $91$ and wants a mean of at least $85$ on four tests. With $s$ for the fourth score, $\dfrac{82 + 75 + 91 + s}{4} \geq 85$. Multiply by $4$: $248 + s \geq 340$, so $s \geq 92$.') +
         ex('C', r'Notebooks cost $\$4$ and binders cost $\$7$. Spending no more than $\$60$ on $x$ notebooks and $y$ binders means $4x + 7y \leq 60$. Buying at least $10$ items means $x + y \geq 10$.') +
         ex('D', r'A club wants to raise more than $\$900$ and earns $\$35$ for each car it washes: $35c > 900$. Since $900 \div 35$ is about $25.7$, the least whole number of cars is $26$.') +
         note(r'Round in the direction the situation allows. That is not always the nearest whole number: a budget rounds down, and a goal that has to be reached rounds up.')),
    rule(3, 'One inequality in the $xy$-plane', True,
         lead(r'An inequality in $x$ and $y$ has a whole region of solutions. Start with the boundary line: replace the inequality sign with an equals sign and graph that line. The solutions are the points on one side of it.') +
         figrow('r_half1', 'r_half2') +
         fbox(frow('solid or dashed', r'solid for $\leq$ or $\geq$: points on the line are solutions. Dashed for $<$ or $>$: points on the line are not'),
              frow('which side', r'when $y$ is alone on the left, $y >$ or $y \geq$ shades above the line, and $y <$ or $y \leq$ shades below it'),
              frow('test a point', r'substitute a point that is not on the line, often $(0, 0)$. If the inequality is true there, that side is the solution region'),
              frow('is a point a solution?', r'substitute its coordinates. A true statement means yes, and no graph is needed'),
              frow('$y$ is not alone', r'solve for $y$ first, and reverse the sign if you divide by a negative number')) +
         ex('A', r'$y \geq \dfrac{1}{2}x - 1$ is the first graph: a solid line with slope $\dfrac{1}{2}$ and $y$-intercept $-1$, shaded above. Test $(0, 0)$: $0 \geq -1$ is true, and $(0, 0)$ is on the shaded side.') +
         ex('B', r'$y < -2x + 4$ is the second graph: a dashed line, shaded below. The point $(1, 2)$ is on the line. It gives $2 < 2$, which is false, so it is not a solution.') +
         ex('C', r'Is $(3, -1)$ a solution of $4x - 3y > 12$? Substitute: $4(3) - 3(-1) = 15$, and $15 > 12$ is true. Yes. The point $(3, 0)$ gives $12 > 12$, which is false, so it is not a solution.') +
         ex('D', r'$5x - 2y \leq 10$: subtract $5x$ to get $-2y \leq -5x + 10$. Divide by $-2$ and reverse the sign: $y \geq \dfrac{5}{2}x - 5$. The region is above the line, even though the original sign is $\leq$.') +
         note(r'Desmos can draw the region: type the inequality, and Desmos shades the solutions. Move 7 of ' + D1_LINK + r' shows how to read the shading. To decide whether one point is a solution, substituting is usually quicker.'),
         dbadge(1, 7)),
    rule(4, 'A system of inequalities: the overlap', True,
         lead(r'A system of inequalities asks for the points that make each inequality true at the same time. On a graph, those points are the region where the shadings overlap. To test a point, substitute it into each inequality. It has to satisfy all of them.') +
         figrow('r_system') +
         fbox(frow('a solution of the system', r'a point that satisfies each inequality'),
              frow('on a graph', r'the overlap of the shaded regions'),
              frow('test a point', r'substitute it into each inequality. One false statement rules the point out'),
              frow('match a graph to a system', r'check each boundary line (slope, $y$-intercept, solid or dashed), then check the side with a test point'),
              frow('where the boundaries cross', r'that point is a solution only if both boundary lines are solid'),
              frow('from a word problem', r'write one inequality for each limit: a total, a budget, a minimum')) +
         ex('A', r'The graph shows $y \leq -x + 5$ and $y > 2x - 4$. For $(1, 2)$: $2 \leq 4$ is true and $2 > -2$ is true. The point is in the overlap, so it is a solution.') +
         ex('B', r'For $(4, -1)$ in the same system: $-1 \leq 1$ is true, but $-1 > 4$ is false. It is not a solution.') +
         ex('C', r'The boundary lines cross at $(3, 2)$. There, $2 \leq 2$ is true, but $2 > 2$ is false. The corner is on a dashed line, so it is not a solution.') +
         ex('D', r'A theater has $180$ seats. Adult tickets cost $\$15$, student tickets cost $\$9$, and the theater wants at least $\$1{,}800$ in sales. With $x$ adult tickets and $y$ student tickets: $x + y \leq 180$ and $15x + 9y \geq 1{,}800$.') +
         dz([{'x': r'y \leq -x + 5'}, {'x': r'y > 2x - 4', 'see': 'the solutions are the points where the two shadings overlap'}]) +
         load_btn([r'y\le -x+5', 'y>2x-4'], 'Then type a point, such as $(1, 2)$, on a new line and see where it lands.') +
         note(r'A system like this has many solutions, so a question usually asks which point is one of them, or which graph shows them. Read the answer choices before you start solving.'),
         dbadge(1, 7)),
    rule(5, 'Absolute value equations: a distance', True,
         lead(r'The absolute value of a number is its distance from $0$ on the number line, so it is never negative. In the same way, $|x - c|$ is the distance between $x$ and $c$. The equation $|x - 8| = 5$ says that $x$ is $5$ units from $8$. Two numbers fit, one on each side of $8$.') +
         figrow('r_absnl', 'r_absv') +
         fbox(frow('the meaning', r'$|7| = 7$ and $|-7| = 7$: both numbers are $7$ units from $0$'),
              frow('distance between two numbers', r'$|x - c|$ is the distance from $x$ to $c$. Read $|x + 3|$ as $|x - (-3)|$, the distance from $x$ to $-3$'),
              frow('two cases', r'if $|A| = k$ and $k$ is positive, then $A = k$ or $A = -k$'),
              frow('isolate first', r'get the absolute value alone on one side before you write the two cases'),
              frow('how many solutions', r'for $|ax + b| = k$ with $a \neq 0$: two solutions when $k > 0$, one when $k = 0$, none when $k < 0$'),
              frow('the order inside', r'$|a - b| = |b - a|$: the distance is the same in both directions')) +
         ex('A', r'$|x - 8| = 5$: write $x - 8 = 5$ or $x - 8 = -5$. Then $x = 13$ or $x = 3$. The number line shows both, each $5$ units from $8$.') +
         ex('B', r'$|2x + 1| = 15$: $2x + 1 = 15$ gives $x = 7$, and $2x + 1 = -15$ gives $x = -8$. The sum of the solutions is $-1$.') +
         ex('C', r'$3|x + 2| - 4 = 26$: add $4$ and divide by $3$ to get $|x + 2| = 10$. Then $x + 2 = 10$ or $x + 2 = -10$, so $x = 8$ or $x = -12$.') +
         ex('D', r'$|x + 6| + 10 = 7$: subtract $10$ to get $|x + 6| = -3$. A distance cannot be negative, so the equation has no solution.') +
         note(r'On a graph, $y = |x - 8|$ is a V with its lowest point at $(8, 0)$. The solutions of $|x - 8| = 5$ are the $x$-values where the V meets the line $y = 5$, as in the second figure. Move 3 of ' + D1_LINK + r' shows this route in Desmos.'),
         dbadge(1, 3)),
    rule(6, 'Absolute value inequalities and intervals', False,
         lead(r'An absolute value inequality is a statement about distance too. $|x - c| < r$ says that $x$ is less than $r$ units from $c$, so $x$ is between two endpoints. $|x - c| > r$ says that $x$ is more than $r$ units from $c$, so $x$ is outside them. You can also go the other way and write an interval as an absolute value inequality.') +
         figrow('r_absin', 'r_absout') +
         fbox(frow('less than: inside', r'for a positive number $k$, $|A| < k$ means $-k < A < k$'),
              frow('greater than: outside', r'for a positive number $k$, $|A| > k$ means $A < -k$ or $A > k$'),
              frow('the endpoints', r'$\leq$ and $\geq$ include the endpoints. $<$ and $>$ do not'),
              frow('from an interval to an absolute value', r'the center is the midpoint of the endpoints, and the distance is half the width of the interval: $|x - \text{midpoint}| \leq \text{distance}$'),
              frow('squares', r'$x^2 < 49$ is the same as $|x| < 7$, which is $-7 < x < 7$. In the same way, $x^2 > 49$ is the same as $|x| > 7$'),
              frow('a negative number on the right', r'$|A| < -2$ has no solution, and $|A| > -2$ is true for every value of $A$')) +
         ex('A', r'$|x - 7| \leq 3$: write $-3 \leq x - 7 \leq 3$, then add $7$ to all three parts: $4 \leq x \leq 10$. The first number line shows the interval.') +
         ex('B', r'$|2x + 5| > 9$: write $2x + 5 < -9$ or $2x + 5 > 9$. Then $x < -7$ or $x > 2$.') +
         ex('C', r'Write $12 \leq x \leq 40$ with an absolute value. The midpoint is $\dfrac{12 + 40}{2} = 26$, and the distance from the midpoint to each endpoint is $40 - 26 = 14$. So the interval is $|x - 26| \leq 14$.') +
         ex('D', r'Write $-10 < x < 2$ with an absolute value. The midpoint is $\dfrac{-10 + 2}{2} = -4$, and the distance is $2 - (-4) = 6$. So the interval is $|x - (-4)| < 6$, which is $|x + 4| < 6$.') +
         ex('E', r'A machine fills each bag to within $0.5$ ounces of $16$ ounces. The weight $w$ of a bag satisfies $|w - 16| \leq 0.5$, so $15.5 \leq w \leq 16.5$.') +
         note(r'This rule comes up less often than Rule 5. When it does, a quick number line usually makes the direction clear: inside for less than, outside for greater than. In Desmos, graph $y = |x - 7|$ and $y = 3$. The solutions of $|x - 7| \leq 3$ are the $x$-values where the V is on or below the line.'),
         dbadge(1, 3)),
    rule(7, 'The greatest or least value in a region', False,
         lead(r'Some questions give a system of inequalities and ask for the greatest or least possible value of one coordinate of a solution $(a, b)$. Picture the region. Its highest, lowest, leftmost and rightmost points are on its boundary, often at a point where two boundaries cross. So the main step is the one you use for a system of equations: set the boundaries equal.') +
         figrow('r_corner', 'r_parab') +
         fbox(frow('two boundary lines', r'set the two expressions equal to find where the lines cross. In the first graph, that corner is the highest point of the region'),
              frow('which coordinate', r'in a solution $(a, b)$, $a$ is the $x$-coordinate and $b$ is the $y$-coordinate. Check which one the question asks for'),
              frow('does the corner count?', r'yes, when both boundaries are solid ($\leq$ or $\geq$)'),
              frow('a line and a parabola', r'the region between them has two crossing points, and it may contain the vertex of the parabola. Compare the $y$-values of all three points'),
              frow('a sketch helps', r'a quick graph shows which point is the highest or the lowest')) +
         ex('A', r'$y \leq 3x + 2$ and $y \leq -x + 10$ (first graph). The region is below both lines, so its highest point is where they cross: $3x + 2 = -x + 10$ gives $4x = 8$, so $x = 2$ and $y = 8$. The greatest possible value of $b$ is $8$.') +
         ex('B', r'$y \geq x^2 - 7$ and $y \leq -2x + 1$ (second graph). The curves cross where $x^2 - 7 = -2x + 1$. Then $x^2 + 2x - 8 = 0$, which factors as $(x + 4)(x - 2) = 0$. The crossing points are $(-4, 9)$ and $(2, -3)$, so the greatest possible value of $b$ is $9$.') +
         ex('C', r'In Example B, the least value of $b$ is not at a crossing point. The vertex of the parabola is $(0, -7)$, and it is in the region because $-7 \leq -2(0) + 1$. So the least possible value of $b$ is $-7$.') +
         note(r'Desmos can find these points: graph the two boundary equations and click where they cross, and click a parabola to see its vertex. Moves 2 and 3 of ' + D1_LINK + r' and Move 6 of ' + D2_LINK + r' cover those clicks.'),
         dbadge(1, 3) + dbadge(2, 6)),
    rule(8, 'The combined range of two intervals', False,
         lead(r'When each of two quantities can vary over an interval, their sum, difference, product and quotient have a least value and a greatest value too. To find them, combine the endpoints. Which endpoints to pair depends on the operation.') +
         fbox(frow('the setup', r'$a \leq A \leq b$ and $c \leq B \leq d$'),
              frow('sum', r'$a + c \leq A + B \leq b + d$: least plus least, greatest plus greatest'),
              frow('difference', r'$a - d \leq A - B \leq b - c$: for the least difference, subtract the greatest $B$ from the least $A$'),
              frow('product, positive values', r'$ac \leq AB \leq bd$'),
              frow('quotient, positive values', r'$\dfrac{a}{d} \leq \dfrac{A}{B} \leq \dfrac{b}{c}$: for the least quotient, divide the least $A$ by the greatest $B$'),
              frow('when a value can be negative', r'for a product, compute all four endpoint products and take the least and the greatest')) +
         ex('A', r'For $4 \leq A \leq 12$ and $2 \leq B \leq 3$: the sum satisfies $6 \leq A + B \leq 15$, and the difference satisfies $1 \leq A - B \leq 10$. The least difference is $4 - 3$, and the greatest is $12 - 2$.') +
         ex('B', r'For the same intervals: $8 \leq AB \leq 36$ and $\dfrac{4}{3} \leq \dfrac{A}{B} \leq 6$. The greatest quotient is $12 \div 2$, and the least is $4 \div 3$.') +
         ex('C', r'For $-3 \leq x \leq 5$ and $-2 \leq y \leq 4$, the four endpoint products are $6$, $-12$, $-10$ and $20$. So $-12 \leq xy \leq 20$.') +
         note(r'This rule comes up less often. It rewards slowing down: write the endpoint pairs out, especially for a difference or a quotient.')),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'keeping the sign after dividing by a negative number', r'$-4x > 20$ gives $x < -5$, not $x > -5$. Test a value: $x = -6$ gives $24 > 20$, which is true, and $-6$ is less than $-5$.'),
    mistake(2, 'reversing the sign because a negative number appears', r'$3x > -12$ gives $x > -4$. The sign reverses only when you multiply or divide by a negative number. Here you divide by $3$.'),
    mistake(3, 'mixing up “at least” and “at most”', r'“At least $15$” means $15$ or more: $x \geq 15$. “At most $15$” means $15$ or less: $x \leq 15$.'),
    mistake(4, 'rounding to the nearest whole number', r'If $n \leq 12.9$ and $n$ counts whole items, the greatest value is $12$. Rounding up to $13$ would go over the limit.'),
    mistake(5, 'counting a point on a dashed boundary', r'For $y < -2x + 4$, the point $(1, 2)$ gives $2 < 2$, which is false. Points on a dashed line are not solutions.'),
    mistake(6, 'testing a point in only one inequality', r'In the system $y \leq -x + 5$ and $y > 2x - 4$, the point $(4, -1)$ satisfies the first inequality but not the second. It is not a solution of the system.'),
    mistake(7, 'finding only one solution of an absolute value equation', r'$|x - 8| = 5$ has two solutions, $13$ and $3$. Write both cases before you solve.'),
    mistake(8, 'writing the cases before the absolute value is alone', r'In $3|x + 2| - 4 = 26$, the absolute value is not alone yet. Add $4$ and divide by $3$ first. The two cases come from $|x + 2| = 10$.'),
    mistake(9, 'solving when an absolute value equals a negative number', r'$|x + 6| = -3$ has no solution. Check the sign of the other side before you write the cases.'),
    mistake(10, 'writing “and” where the answer is “or”', r'$|x| > 7$ means $x < -7$ or $x > 7$. No number is both less than $-7$ and greater than $7$, so a chain such as $-7 > x > 7$ describes no numbers.'),
    mistake(11, 'subtracting the least from the least', r'For $4 \leq A \leq 12$ and $2 \leq B \leq 3$, the least value of $A - B$ is $4 - 3 = 1$, not $4 - 2 = 2$.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Solve a linear inequality",
  "rule": r"same step on both sides &nbsp;·&nbsp; multiply or divide by a negative number: reverse the sign",
  "say": r"Simplify each side first. Then undo the operations in the usual order. Each time you multiply or divide, check the sign of the number you are using.",
  "prob": r"What is the least value of $x$ that satisfies $7 - 3(x + 2) \leq 16$?",
  "sol": r"<strong>Given:</strong> an inequality with $-3$ in front of the parentheses.<br><strong>Step 1: distribute.</strong> $7 - 3x - 6 \leq 16$, which is $1 - 3x \leq 16$.<br><strong>Step 2: subtract $1$.</strong> $-3x \leq 15$.<br><strong>Step 3: divide by $-3$ and reverse the sign.</strong> $x \geq -5$.<br><strong>Answer:</strong> the least value is $-5$. The endpoint is included.<br><strong>Check:</strong> $x = -5$ gives $7 - 3(-3) = 16$, and $16 \leq 16$ is true. ✓",
  "trap": r"Keeping the sign and writing $x \leq -5$. A test value shows the problem: $x = 0$ gives $1 \leq 16$, which is true, so $0$ has to be part of the answer.",
  "micro": {"q": r"The solution of $-5x + 4 > 39$ is $x < c$. Then $c =$", "accept": ["-7"],
            "exp": r"Subtract $4$: $-5x > 35$. Divide by $-5$ and reverse the sign: $x < -7$."}},
 {"ess": True, "name": "Rule 2: From words to an inequality",
  "rule": r"at least is $\geq$ &nbsp;·&nbsp; at most is $\leq$ &nbsp;·&nbsp; solve, then round the way the situation allows",
  "say": r"Name the unknown. Build the total from a rate and a fixed amount. Compare it with the limit, and choose the sign from the words in the question.",
  "prob": r"A caterer charges a delivery fee of $\$35$ plus $\$14.50$ for each meal. A club can spend at most $\$410$. What is the greatest number of meals the club can order?",
  "sol": r"<strong>Given:</strong> $\$14.50$ for each meal, a fixed $\$35$, and a limit of $\$410$.<br><strong>Step 1: write the inequality.</strong> With $m$ meals, $14.5m + 35 \leq 410$.<br><strong>Step 2: solve.</strong> $14.5m \leq 375$. Since $375 \div 14.5$ is about $25.9$, $m$ can be at most $25$.<br><strong>Answer:</strong> $25$ meals.<br><strong>Check:</strong> $25$ meals cost $14.5(25) + 35 = 397.50$ dollars, which is within the limit. $26$ meals cost $412$ dollars, which is over it. ✓",
  "trap": r"Rounding $25.9$ to $26$. The club cannot go over $\$410$, so the number of meals rounds down.",
  "micro": {"q": r"Tickets cost $\$8$ each. A group wants to spend less than $\$96$. The greatest number of tickets the group can buy is", "accept": ["11"],
            "exp": r"$8t < 96$ gives $t < 12$. Twelve tickets would cost $\$96$, which is not less than $\$96$. So the greatest number is $11$."}},
 {"ess": True, "name": "Rule 3: One inequality in the $xy$-plane", "fig": "s3",
  "rule": r"boundary line first &nbsp;·&nbsp; solid for $\leq$ or $\geq$, dashed for $<$ or $>$ &nbsp;·&nbsp; then the side",
  "say": r"Read the graph in three passes. Find the equation of the boundary line. Notice whether the line is solid or dashed. Then decide which side is shaded, and confirm it with a test point.",
  "prob": r"The shaded region in the graph above is the solution set of an inequality. The dashed boundary line passes through $(0, -2)$ and $(1, 1)$. Write the inequality.",
  "sol": r"<strong>Given:</strong> a dashed line through $(0, -2)$ and $(1, 1)$, with the region above it shaded.<br><strong>Step 1: the slope.</strong> $\dfrac{1 - (-2)}{1 - 0} = 3$.<br><strong>Step 2: the line.</strong> The $y$-intercept is $-2$, so the boundary is $y = 3x - 2$.<br><strong>Step 3: the sign.</strong> Dashed means $<$ or $>$. The shading is above the line, so the inequality is $y > 3x - 2$.<br><strong>Check:</strong> $(0, 0)$ is in the shaded region, and $0 > -2$ is true. ✓",
  "trap": r"Writing $y \geq 3x - 2$. A dashed boundary means that the points on the line are not solutions, so the sign is $>$.",
  "micro": {"q": r"The point $(4, b)$ is a solution of $y \leq 3x - 4$. The greatest possible value of $b$ is", "accept": ["8"],
            "exp": r"Substitute $x = 4$: $b \leq 3(4) - 4$, so $b \leq 8$. The boundary is included, so the greatest value is $8$."}},
 {"ess": True, "name": "Rule 4: A system of inequalities: the overlap",
  "rule": r"a solution satisfies each inequality &nbsp;·&nbsp; a point on a dashed boundary is not a solution",
  "say": r"Test each point in the first inequality, then in the second. You can stop as soon as one statement is false. Watch for a point that lands on a boundary: whether it counts depends on the sign.",
  "prob": r"$$y \geq 2x - 5$$ $$y < -x + 7$$ Which of the points $(1, 2)$, $(4, 3)$ and $(3, -2)$ are solutions of the system above?",
  "sol": r"<strong>Given:</strong> two inequalities and three points to test.<br><strong>The point $(1, 2)$.</strong> $2 \geq -3$ is true, and $2 < 6$ is true. It is a solution.<br><strong>The point $(4, 3)$.</strong> $3 \geq 3$ is true, but $3 < 3$ is false. It is not a solution.<br><strong>The point $(3, -2)$.</strong> $-2 \geq 1$ is false. It is not a solution.<br><strong>Answer:</strong> only $(1, 2)$.<br><strong>Check:</strong> the boundary lines cross where $2x - 5 = -x + 7$, at $(4, 3)$. One boundary is dashed, so that corner is left out. ✓",
  "trap": r"Counting $(4, 3)$. It satisfies the first inequality, and it is on the boundary of the second. That boundary is dashed, so the point is not a solution.",
  "micro": {"q": r"In the system $y > x + 1$ and $y \leq 6$, the point $(2, b)$ is a solution. How many integer values can $b$ have?", "accept": ["3"],
            "exp": r"With $x = 2$: $b > 3$ and $b \leq 6$. The integers are $4$, $5$ and $6$, so there are $3$ values."}},
 {"ess": True, "name": "Rule 5: Absolute value equations: a distance",
  "rule": r"isolate the absolute value &nbsp;·&nbsp; $|A| = k$ gives $A = k$ or $A = -k$ &nbsp;·&nbsp; answer what is asked",
  "say": r"Get the absolute value alone before anything else. Then write the two cases, solve each one, and check both in the original equation.",
  "prob": r"What is the sum of the solutions of $2|x - 5| - 3 = 11$?",
  "sol": r"<strong>Given:</strong> an absolute value that is not alone yet.<br><strong>Step 1: isolate.</strong> Add $3$: $2|x - 5| = 14$. Divide by $2$: $|x - 5| = 7$.<br><strong>Step 2: two cases.</strong> $x - 5 = 7$ gives $x = 12$, and $x - 5 = -7$ gives $x = -2$.<br><strong>Answer:</strong> $12 + (-2) = 10$.<br><strong>Check:</strong> $2|12 - 5| - 3 = 11$ and $2|-2 - 5| - 3 = 11$. ✓",
  "trap": r"Stopping after $x = 12$. The equation has a second solution, and the question asks for the sum of both.",
  "micro": {"q": r"The positive solution of $|3x + 6| = 21$ is $x =$", "accept": ["5"],
            "exp": r"$3x + 6 = 21$ gives $x = 5$. The other case, $3x + 6 = -21$, gives $x = -9$, which is negative."}},
 {"ess": False, "name": "Rule 6: Absolute value inequalities and intervals",
  "rule": r"$|x - \text{midpoint}| \leq \text{distance}$ &nbsp;·&nbsp; less than is inside, greater than is outside",
  "say": r"To write an interval as an absolute value inequality, find the midpoint of the endpoints. Then find the distance from the midpoint to either endpoint. Those two numbers go into the pattern.",
  "prob": r"A factory accepts a bolt when its length $x$, in millimeters, is from $47.5$ to $52.5$, inclusive. The accepted lengths can be written as $|x - c| \leq d$. What are $c$ and $d$?",
  "sol": r"<strong>Given:</strong> the interval $47.5 \leq x \leq 52.5$.<br><strong>Step 1: the midpoint.</strong> $\dfrac{47.5 + 52.5}{2} = 50$.<br><strong>Step 2: the distance.</strong> $52.5 - 50 = 2.5$.<br><strong>Answer:</strong> $c = 50$ and $d = 2.5$, so the inequality is $|x - 50| \leq 2.5$.<br><strong>Check:</strong> $|47.5 - 50| = 2.5$ and $|52.5 - 50| = 2.5$, so both endpoints are included. ✓",
  "trap": r"Using the width of the interval, $5$, as the distance. The distance is measured from the midpoint, so it is half the width.",
  "micro": {"q": r"The solutions of $|x - 9| < 4$ are $5 < x < c$. Then $c =$", "accept": ["13"],
            "exp": r"$-4 < x - 9 < 4$. Add $9$ to all three parts: $5 < x < 13$."}},
 {"ess": False, "name": "Rule 7: The greatest or least value in a region", "fig": "s7",
  "rule": r"set the boundaries equal to find the crossing points &nbsp;·&nbsp; for a parabola, check the vertex too",
  "say": r"Find the points where the boundaries cross. If one boundary is a parabola, find its vertex and check whether it is in the region. Then compare the $y$-values.",
  "prob": r"$$y \leq -x^2 + 10$$ $$y \geq x - 2$$ In the $xy$-plane, the point $(a, b)$ is a solution of the system above. The solutions are shaded in the graph. What is the greatest possible value of $b$? What is the least?",
  "sol": r"<strong>Given:</strong> the region below a parabola that opens down and above a line.<br><strong>Step 1: the crossing points.</strong> $-x^2 + 10 = x - 2$ gives $x^2 + x - 12 = 0$, which factors as $(x + 4)(x - 3) = 0$. The points are $(-4, -6)$ and $(3, 1)$.<br><strong>Step 2: the vertex.</strong> The parabola has its highest point at $(0, 10)$. It is in the region because $10 \geq 0 - 2$.<br><strong>Step 3: compare.</strong> The $y$-values are $-6$, $1$ and $10$.<br><strong>Answer:</strong> the greatest value of $b$ is $10$, and the least is $-6$.<br><strong>Check:</strong> at $(-4, -6)$, $-6 \leq -16 + 10$ and $-6 \geq -4 - 2$ are both true. ✓",
  "trap": r"Answering $1$ for the greatest value. The crossing points are $(3, 1)$ and $(-4, -6)$, but the parabola rises above both. Its vertex, $(0, 10)$, is the highest point of the region.",
  "micro": {"q": r"The point $(a, b)$ is a solution of $y \leq 3x + 10$ and $y \leq -x + 2$. The greatest possible value of $b$ is", "accept": ["4"],
            "exp": r"Set the boundaries equal: $3x + 10 = -x + 2$ gives $4x = -8$, so $x = -2$. Then $y = -(-2) + 2 = 4$."}},
 {"ess": False, "name": "Rule 8: The combined range of two intervals",
  "rule": r"least difference: least minus greatest &nbsp;·&nbsp; greatest quotient: greatest divided by least",
  "say": r"Decide what makes the result small or large before you compute. A difference is smallest when you start small and take away as much as possible. A quotient of positive numbers is largest when the top is large and the bottom is small.",
  "prob": r"If $9 \leq p \leq 21$ and $3 \leq q \leq 14$, what is the least possible value of $p - q$? What is the greatest possible value of $\dfrac{p}{q}$?",
  "sol": r"<strong>Given:</strong> two intervals with positive endpoints.<br><strong>The least difference.</strong> Use the least $p$ and the greatest $q$: $9 - 14 = -5$.<br><strong>The greatest quotient.</strong> Use the greatest $p$ and the least $q$: $\dfrac{21}{3} = 7$.<br><strong>Answer:</strong> $-5$ and $7$.<br><strong>Check:</strong> the full ranges are $-5 \leq p - q \leq 18$ and $\dfrac{9}{14} \leq \dfrac{p}{q} \leq 7$. ✓",
  "trap": r"Subtracting the least from the least: $9 - 3 = 6$. To make a difference as small as possible, subtract the greatest $q$ from the least $p$.",
  "micro": {"q": r"If $2 \leq m \leq 7$ and $1 \leq n \leq 5$, the greatest possible value of $m - n$ is", "accept": ["6"],
            "exp": r"Use the greatest $m$ and the least $n$: $7 - 1 = 6$."}},
]
LAST_STARRED_STEP_INDEX = 4  # 0-based index of the last starred step (Rule 5)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
FLUENCY = [
 {"sec": "A. Solve a linear inequality", "items": [
   {"q": r"The solution of $2x + 9 < 27$ is $x < c$. Then $c =$", "accept": ["9"], "exp": r"Subtract $9$: $2x < 18$. Divide by $2$: $x < 9$."},
   {"q": r"The solution of $-4x \geq 28$ is $x \leq c$. Then $c =$", "accept": ["-7"], "exp": r"Divide by $-4$ and reverse the sign: $x \leq -7$."},
   {"q": r"The solution of $6 - x > 10$ is $x < c$. Then $c =$", "accept": ["-4"], "exp": r"Subtract $6$: $-x > 4$. Multiply by $-1$ and reverse the sign: $x < -4$."},
   {"mc": True, "q": r"Which is the solution of $-2x + 3 \leq 15$?", "opts": [r"$x \leq -6$", r"$x \geq -6$", r"$x \leq 6$", r"$x \geq 6$"], "correct": 1,
    "exp": r"Subtract $3$: $-2x \leq 12$. Divide by $-2$ and reverse the sign: $x \geq -6$."},
   {"q": r"The least integer that satisfies $3x - 4 > 17$ is", "accept": ["8"], "exp": r"$3x > 21$, so $x > 7$. The endpoint $7$ is not included, so the least integer is $8$."},
   {"q": r"The greatest integer that satisfies $5x + 2 \leq 40$ is", "accept": ["7"], "exp": r"$5x \leq 38$, so $x \leq 7.6$. The greatest integer is $7$."},
   {"q": r"The solution of $-7 \leq 3x + 2 < 14$ is $-3 \leq x < c$. Then $c =$", "accept": ["4"], "exp": r"Subtract $2$ from all three parts: $-9 \leq 3x < 12$. Divide by $3$: $-3 \leq x < 4$."},
 ]},
 {"sec": "B. From words to an inequality", "items": [
   {"mc": True, "q": r"“A number $n$ is at least $24$” is written as", "opts": [r"$n < 24$", r"$n \leq 24$", r"$n > 24$", r"$n \geq 24$"], "correct": 3,
    "exp": r"At least $24$ means $24$ or more, so $n \geq 24$."},
   {"mc": True, "q": r"“No more than $60$ students fit on a bus,” with $s$ for the number of students, is written as", "opts": [r"$s < 60$", r"$s \leq 60$", r"$s > 60$", r"$s \geq 60$"], "correct": 1,
    "exp": r"No more than $60$ means $60$ or fewer, so $s \leq 60$."},
   {"q": r"Pens cost $\$3$ each. With $\$50$, the greatest number of pens you can buy is", "accept": ["16"], "exp": r"$3p \leq 50$. Since $50 \div 3$ is about $16.7$, the greatest whole number is $16$. Sixteen pens cost $\$48$."},
   {"q": r"A team earns $15$ points for each win and needs more than $200$ points. The least number of wins is", "accept": ["14"], "exp": r"$15w > 200$. Since $200 \div 15$ is about $13.3$, the least whole number is $14$. Fourteen wins give $210$ points."},
   {"mc": True, "q": r"A cart can hold at most $150$ pounds. It already holds $30$ pounds, and each box weighs $12$ pounds. Which inequality gives the possible numbers of boxes $b$?",
    "opts": [r"$12b + 30 \leq 150$", r"$12b + 30 \geq 150$", r"$12(b + 30) \leq 150$", r"$30b + 12 \leq 150$"], "correct": 0,
    "exp": r"The boxes weigh $12b$ pounds, and the cart already holds $30$ pounds. The total can be at most $150$, so $12b + 30 \leq 150$."},
 ]},
 {"sec": "C. Points and regions", "items": [
   {"mc": True, "q": r"Which point is a solution of $y > 3x - 1$?", "opts": [r"$(1, 2)$", r"$(2, 4)$", r"$(0, -1)$", r"$(-1, 0)$"], "correct": 3,
    "exp": r"For $(-1, 0)$: $0 > 3(-1) - 1$, which is $0 > -4$. That is true. The points $(1, 2)$ and $(0, -1)$ are on the dashed boundary, and $(2, 4)$ gives $4 > 5$, which is false."},
   {"mc": True, "q": r"The graph of $y \leq -4x + 7$ has", "opts": ["a solid boundary, shaded below", "a dashed boundary, shaded below", "a solid boundary, shaded above", "a dashed boundary, shaded above"], "correct": 0,
    "exp": r"The sign $\leq$ includes the line, so the boundary is solid. With $y$ alone on the left, $\leq$ shades below the line."},
   {"q": r"The point $(3, b)$ is a solution of $y < 2x + 1$, and $b$ is an integer. The greatest possible value of $b$ is", "accept": ["6"], "exp": r"Substitute $x = 3$: $b < 7$. The endpoint is not included, so the greatest integer is $6$."},
   {"mc": True, "q": r"Which point is a solution of the system $y \leq x + 4$ and $y \geq -x$?", "opts": [r"$(-3, 2)$", r"$(1, 3)$", r"$(2, -3)$", r"$(1, 6)$"], "correct": 1,
    "exp": r"For $(1, 3)$: $3 \leq 5$ is true and $3 \geq -1$ is true. Each of the other points makes one of the statements false."},
   {"q": r"The boundary lines of $y < x + 6$ and $y > 3x - 2$ cross at the point $(4, c)$. Then $c =$", "accept": ["10"], "exp": r"$x + 6 = 3x - 2$ gives $x = 4$. Then $y = 4 + 6 = 10$."},
   {"mc": True, "q": r"$3x - y < 6$ is the same as", "opts": [r"$y < 3x - 6$", r"$y > 3x - 6$", r"$y < -3x + 6$", r"$y > -3x + 6$"], "correct": 1,
    "exp": r"Subtract $3x$: $-y < -3x + 6$. Multiply by $-1$ and reverse the sign: $y > 3x - 6$."},
   {"q": r"In the system $y \geq x - 2$ and $y < 5$, the point $(3, b)$ is a solution. The number of integer values that $b$ can have is", "accept": ["4"], "exp": r"With $x = 3$: $b \geq 1$ and $b < 5$. The integers are $1$, $2$, $3$ and $4$."},
 ]},
 {"sec": "D. Absolute value equations", "items": [
   {"q": r"$|-12| + |5| =$", "accept": ["17"], "exp": r"$|-12| = 12$ and $|5| = 5$, and $12 + 5 = 17$."},
   {"q": r"The positive solution of $|x - 3| = 11$ is $x =$", "accept": ["14"], "exp": r"$x - 3 = 11$ gives $x = 14$. The other case, $x - 3 = -11$, gives $x = -8$."},
   {"q": r"The sum of the solutions of $|x + 9| = 2$ is", "accept": ["-18"], "exp": r"$x + 9 = 2$ gives $x = -7$, and $x + 9 = -2$ gives $x = -11$. The sum is $-18$."},
   {"q": r"The number of solutions of $|2x - 1| = -5$ is", "accept": ["0"], "exp": r"An absolute value cannot be negative, so no value of $x$ works."},
   {"q": r"The positive solution of $|4x - 6| = 30$ is $x =$", "accept": ["9"], "exp": r"$4x - 6 = 30$ gives $x = 9$. The other case, $4x - 6 = -30$, gives $x = -6$."},
   {"q": r"The positive solution of $4|x| - 7 = 13$ is $x =$", "accept": ["5"], "exp": r"Add $7$: $4|x| = 20$. Divide by $4$: $|x| = 5$, so $x = 5$ or $x = -5$."},
   {"mc": True, "q": r"$|x - 8|$ is the distance on the number line between $x$ and", "opts": [r"$-8$", r"$0$", r"$8$", r"$16$"], "correct": 2,
    "exp": r"$|x - c|$ is the distance between $x$ and $c$. Here $c = 8$."},
 ]},
 {"sec": "E. Less common: absolute value inequalities", "items": [
   {"q": r"The solutions of $|x - 2| < 6$ are $c < x < 8$. Then $c =$", "accept": ["-4"], "exp": r"$-6 < x - 2 < 6$. Add $2$ to all three parts: $-4 < x < 8$."},
   {"mc": True, "q": r"Which describes the solutions of $|x| \geq 3$?", "opts": [r"$-3 \leq x \leq 3$", r"$x \leq -3$ or $x \geq 3$", r"$x \geq 3$ only", r"$x \leq -3$ only"], "correct": 1,
    "exp": r"Greater than means outside: $x$ is at least $3$ units from $0$, on either side."},
   {"q": r"$6 \leq x \leq 20$ is the same as $|x - 13| \leq d$. Then $d =$", "accept": ["7"], "exp": r"The midpoint is $13$, and the distance from $13$ to each endpoint is $20 - 13 = 7$."},
   {"q": r"$-9 < x < 5$ is the same as $|x - c| < 7$. Then $c =$", "accept": ["-2"], "exp": r"The midpoint is $\dfrac{-9 + 5}{2} = -2$. Check the distance: $5 - (-2) = 7$."},
   {"q": r"The number of integers that satisfy $|x - 1| \leq 2$ is", "accept": ["5"], "exp": r"$-2 \leq x - 1 \leq 2$, so $-1 \leq x \leq 3$. The integers are $-1$, $0$, $1$, $2$ and $3$."},
   {"q": r"$x^2 < 81$ is the same as $|x| < c$, where $c$ is positive. Then $c =$", "accept": ["9"], "exp": r"$x^2 < 81$ means $-9 < x < 9$, which is $|x| < 9$."},
 ]},
 {"sec": "F. Less common: greatest and least values", "items": [
   {"q": r"The point $(a, b)$ is a solution of $y \leq x + 8$ and $y \leq -2x + 2$. The greatest possible value of $b$ is", "accept": ["6"], "exp": r"$x + 8 = -2x + 2$ gives $x = -2$. Then $y = -2 + 8 = 6$."},
   {"q": r"The point $(a, b)$ is a solution of $y \geq x^2 + 3$ and $y \leq 12$. The least possible value of $b$ is", "accept": ["3"], "exp": r"The region is above the parabola and below the line $y = 12$. Its lowest point is the vertex of the parabola, $(0, 3)$."},
   {"q": r"If $3 \leq x \leq 10$ and $1 \leq y \leq 4$, the greatest possible value of $x + y$ is", "accept": ["14"], "exp": r"Greatest plus greatest: $10 + 4 = 14$."},
   {"q": r"If $3 \leq x \leq 10$ and $1 \leq y \leq 4$, the least possible value of $x - y$ is", "accept": ["-1"], "exp": r"Least minus greatest: $3 - 4 = -1$."},
   {"q": r"If $2 \leq p \leq 6$ and $4 \leq q \leq 8$, the greatest possible value of $\dfrac{p}{q}$ is", "accept": ["3/2", "1.5"], "exp": r"Greatest divided by least: $\dfrac{6}{4} = \dfrac{3}{2}$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"Which of the following is the solution of $4x - 9 \geq 15$?",
  "options": [r"$x \geq 6$", r"$x \leq 6$", r"$x \geq \dfrac{3}{2}$", r"$x \geq 24$"], "correct": 0,
  "sol": r"<strong>Given:</strong> a linear inequality with a positive coefficient on $x$.<br><br>Add $9$ to both sides: $4x \geq 24$. Divide by $4$: $x \geq 6$. Dividing by a positive number keeps the sign.<br><strong>Check:</strong> $x = 6$ gives $24 - 9 = 15$, and $15 \geq 15$ is true. ✓",
  "trap": r"Choice C subtracts $9$ where the inequality needs it added. Choice D stops at $4x \geq 24$ without dividing. Choice B reverses the sign, which happens only when you multiply or divide by a negative number."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"A moving company charges $\$85$ for each hour plus a one-time truck fee of $\$120$. Ana can spend at most $\$600$. Which inequality represents the possible numbers of hours $h$ that Ana can hire the company?",
  "options": [r"$85h + 120 \geq 600$", r"$120h + 85 \leq 600$", r"$85h + 120 \leq 600$", r"$205h \leq 600$"], "correct": 2,
  "sol": r"<strong>Given:</strong> a rate of $\$85$ for each hour, a fixed fee of $\$120$, and a limit of $\$600$.<br><br>The hourly charges total $85h$, and the truck fee adds $120$. At most $\$600$ means that the total is less than or equal to $600$, so $85h + 120 \leq 600$.<br><strong>Check:</strong> $5$ hours cost $85(5) + 120 = 545$ dollars, which is within the limit. ✓",
  "trap": r"Choice A uses $\geq$, which would mean spending at least $\$600$. Choice B attaches the hourly rate to the fee. Choice D charges the truck fee again for each hour."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"What is the positive solution to the equation $|x - 6| = 15$?",
  "label": "$x =$", "accept": ["21"], "desmos": [r"y=\left|x-6\right|", "y=15"],
  "sol": r"<strong>Given:</strong> an absolute value that is already alone.<br><br>Write the two cases: $x - 6 = 15$ or $x - 6 = -15$. They give $x = 21$ or $x = -9$. The positive solution is $21$.<br><strong>Check:</strong> $|21 - 6| = 15$. ✓",
  "trap": r"Entering $9$. The second case gives $x = -9$, not $9$, and $|9 - 6|$ is $3$."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"$$y < 3x + 1$$ $$y \geq -x + 1$$ Which point $(x, y)$ is a solution to the system of inequalities above?",
  "options": [r"$(0, 1)$", r"$(1, 0)$", r"$(-1, 1)$", r"$(2, -2)$"], "correct": 1, "desmos": [r"y<3x+1", r"y\ge -x+1"],
  "sol": r"<strong>Given:</strong> two inequalities, and four points to test.<br><br><strong>Test $(1, 0)$.</strong> The first inequality gives $0 < 4$, which is true. The second gives $0 \geq 0$, which is true. The point satisfies both.<br><strong>The other points.</strong> $(0, 1)$ gives $1 < 1$, which is false. $(-1, 1)$ gives $1 < -2$, which is false. $(2, -2)$ gives $-2 \geq -1$, which is false.<br><strong>Check:</strong> $(1, 0)$ is on the solid boundary $y = -x + 1$, and a solid boundary is included. ✓",
  "trap": r"Choice A is on the dashed boundary $y = 3x + 1$, so it is not a solution. Choice D satisfies the first inequality but not the second."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"What is the greatest integer $x$ that satisfies $9 - 4x > 2x - 27$?",
  "label": "$x =$", "accept": ["5"],
  "sol": r"<strong>Given:</strong> an inequality with $x$ on both sides.<br><br><strong>Collect the terms.</strong> Add $4x$ and add $27$: $36 > 6x$.<br><strong>Divide by $6$.</strong> $6 > x$, which is the same as $x < 6$.<br><strong>The greatest integer.</strong> $6$ is not included, so the answer is $5$.<br><strong>Check:</strong> $x = 5$ gives $-11 > -17$, which is true. $x = 6$ gives $-15 > -15$, which is false. ✓",
  "trap": r"Entering $6$. The sign is $<$, so $6$ itself does not satisfy the inequality."},
 {"ess": True, "type": "mc", "diff": "Medium", "fig": "p6",
  "stem": r"Which system of inequalities is represented by the shaded region of the graph above?",
  "options": [r"$y \geq x + 2$ and $y < -2x - 1$", r"$y < x + 2$ and $y \geq -2x - 1$", r"$y \leq x + 2$ and $y > -2x - 1$", r"$y \leq x + 2$ and $y < -2x - 1$"], "correct": 2,
  "sol": r"<strong>Given:</strong> a region bounded by a solid line and a dashed line.<br><br><strong>The solid line.</strong> It passes through $(0, 2)$ with slope $1$, so it is $y = x + 2$. The shading is below it, and a solid line is included: $y \leq x + 2$.<br><strong>The dashed line.</strong> It passes through $(0, -1)$ with slope $-2$, so it is $y = -2x - 1$. The shading is above it, and a dashed line is not included: $y > -2x - 1$.<br><strong>Check:</strong> the point $(2, 0)$ is in the shaded region, and $0 \leq 4$ and $0 > -5$ are both true. ✓",
  "trap": r"Choice B shades the correct sides but gives the solid line a $<$ and the dashed line a $\geq$. Choice D shades below the dashed line. A test point from the shaded region, such as $(2, 0)$, rules out choices A and D."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"$$3|x + 4| - 5 = 16$$ What is the sum of the solutions to the given equation?",
  "label": "Sum $=$", "accept": ["-8"], "desmos": [r"y=3\left|x+4\right|-5", "y=16"],
  "sol": r"<strong>Given:</strong> an absolute value with a $3$ in front and a $5$ subtracted.<br><br><strong>Isolate.</strong> Add $5$: $3|x + 4| = 21$. Divide by $3$: $|x + 4| = 7$.<br><strong>Two cases.</strong> $x + 4 = 7$ gives $x = 3$, and $x + 4 = -7$ gives $x = -11$.<br><strong>The sum.</strong> $3 + (-11) = -8$.<br><strong>Check:</strong> $3|3 + 4| - 5 = 16$ and $3|-11 + 4| - 5 = 16$. ✓",
  "trap": r"Entering $3$, the first solution found. The question asks for the sum, so both solutions are needed."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"A florist makes small bouquets that use $6$ roses each and large bouquets that use $10$ roses each. The florist has $240$ roses and wants to make at least $30$ bouquets. If $x$ is the number of small bouquets and $y$ is the number of large bouquets, which system of inequalities represents this situation?",
  "options": [r"$x + y \leq 30$ and $6x + 10y \geq 240$", r"$x + y \geq 240$ and $6x + 10y \leq 30$", r"$6x + 10y \geq 30$ and $x + y \leq 240$", r"$x + y \geq 30$ and $6x + 10y \leq 240$"], "correct": 3,
  "sol": r"<strong>Given:</strong> two limits, one on the number of bouquets and one on the number of roses.<br><br><strong>The bouquets.</strong> There are $x + y$ bouquets, and at least $30$ means $x + y \geq 30$.<br><strong>The roses.</strong> The bouquets use $6x + 10y$ roses, and only $240$ are available, so $6x + 10y \leq 240$.<br><strong>Check:</strong> $30$ small bouquets and no large ones use $180$ roses, so the point $(30, 0)$ satisfies both inequalities. ✓",
  "trap": r"Choice A reverses both signs. Choices B and C attach each limit to the other expression: $30$ is a number of bouquets, and $240$ is a number of roses."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"Maya has saved $\$185$ and saves another $\$35$ each week. What is the least number of whole weeks after which she will have at least $\$650$?",
  "label": "Weeks $=$", "accept": ["14"],
  "sol": r"<strong>Given:</strong> a starting amount of $\$185$, a rate of $\$35$ each week, and a goal of at least $\$650$.<br><br><strong>Write the inequality.</strong> After $w$ weeks, $185 + 35w \geq 650$.<br><strong>Solve.</strong> $35w \geq 465$. Since $465 \div 35$ is about $13.3$, $w$ has to be at least $14$.<br><strong>Check:</strong> after $13$ weeks Maya has $640$ dollars, which is short of the goal. After $14$ weeks she has $675$ dollars. ✓",
  "trap": r"Rounding $13.3$ down to $13$. After $13$ weeks the total is still below $\$650$, so the number of weeks rounds up."},
 {"ess": False, "type": "mc", "diff": "Medium", "fig": "p10",
  "stem": r"Which inequality has the solutions shown on the number line above?",
  "options": [r"$|x + 4| \leq 7$", r"$|x - 4| \leq 7$", r"$|x - 7| \leq 4$", r"$|x - 4| \geq 7$"], "correct": 1,
  "sol": r"<strong>Given:</strong> a number line shaded from $-3$ to $11$, with closed circles at both endpoints.<br><br><strong>The midpoint.</strong> $\dfrac{-3 + 11}{2} = 4$.<br><strong>The distance.</strong> From $4$ to $11$ is $7$ units.<br><strong>The inequality.</strong> The solutions are within $7$ units of $4$, so $|x - 4| \leq 7$.<br><strong>Check:</strong> $|-3 - 4| = 7$ and $|11 - 4| = 7$, so both endpoints are included. ✓",
  "trap": r"Choice C swaps the midpoint and the distance. Choice A measures from $-4$, which gives $-11 \leq x \leq 3$. Choice D describes the numbers outside the interval."},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"The solution of the inequality $k - 3x \geq 5$ is $x \leq 4$, where $k$ is a constant. What is the value of $k$?",
  "label": "$k =$", "accept": ["17"],
  "sol": r"<strong>Given:</strong> an inequality with a constant $k$, and its solution.<br><br><strong>Solve for $x$ with $k$ in place.</strong> Subtract $k$: $-3x \geq 5 - k$. Divide by $-3$ and reverse the sign: $x \leq \dfrac{k - 5}{3}$.<br><strong>Match the endpoint.</strong> $\dfrac{k - 5}{3} = 4$, so $k - 5 = 12$ and $k = 17$.<br><strong>Check:</strong> $17 - 3x \geq 5$ gives $-3x \geq -12$, so $x \leq 4$. ✓",
  "trap": r"Setting $\dfrac{5 - k}{3}$ equal to $4$, which gives $k = -7$. Dividing $5 - k$ by $-3$ changes it to $\dfrac{k - 5}{3}$."},
 {"ess": False, "type": "ne", "diff": "Medium-hard",
  "stem": r"$$y \leq 2x + 15$$ $$y \leq -3x + 5$$ In the $xy$-plane, the point $(a, b)$ is a solution to the system of inequalities above. What is the maximum possible value of $b$?",
  "label": "$b =$", "accept": ["11"], "desmos": ["y=2x+15", "y=-3x+5"],
  "sol": r"<strong>Given:</strong> the region below two lines, one rising and one falling.<br><br><strong>Where the highest point is.</strong> The region is below both lines, so its highest point is where the lines cross.<br><strong>Set the boundaries equal.</strong> $2x + 15 = -3x + 5$ gives $5x = -10$, so $x = -2$.<br><strong>Find $y$.</strong> $y = 2(-2) + 15 = 11$.<br><strong>Check:</strong> the other line gives $-3(-2) + 5 = 11$ as well. Both boundaries are solid, so the corner is a solution. ✓",
  "trap": r"Entering $-2$. That is $a$, the $x$-coordinate of the corner. The question asks for $b$."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"How many integers $x$ satisfy $-2 < 5 - 3x \leq 14$?",
  "label": "Number $=$", "accept": ["6"],
  "sol": r"<strong>Given:</strong> a three-part inequality with a negative coefficient on $x$.<br><br><strong>Subtract $5$ from all three parts.</strong> $-7 < -3x \leq 9$.<br><strong>Divide by $-3$ and reverse both signs.</strong> $\dfrac{7}{3} > x \geq -3$, which reads $-3 \leq x < \dfrac{7}{3}$ from left to right.<br><strong>Count.</strong> $\dfrac{7}{3}$ is about $2.3$, so the integers are $-3$, $-2$, $-1$, $0$, $1$ and $2$. There are $6$.<br><strong>Check:</strong> $x = -3$ gives $5 + 9 = 14$, and $14 \leq 14$ is true. $x = 3$ gives $-4$, and $-2 < -4$ is false. ✓",
  "trap": r"Reversing only one of the two signs, or leaving $-3$ out of the count. The sign next to $-3$ is $\leq$, so $-3$ is included.",
  "extrasIntro": r"Three-part inequalities, with a count or an endpoint at the end. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"The number of integers $x$ that satisfy $3 \leq 2x + 5 < 12$ is", "label": "$=$", "accept": ["5"], "exp": r"Subtract $5$: $-2 \leq 2x < 7$. Divide by $2$: $-1 \leq x < 3.5$. The integers are $-1$, $0$, $1$, $2$ and $3$."},
   {"type": "ne", "q": r"The greatest integer $x$ that satisfies $-10 \leq 6 - 4x < 2$ is", "label": "$=$", "accept": ["4"], "exp": r"Subtract $6$: $-16 \leq -4x < -4$. Divide by $-4$ and reverse both signs: $4 \geq x > 1$. The greatest integer is $4$."},
   {"type": "ne", "q": r"The least integer $x$ that satisfies $-10 \leq 6 - 4x < 2$ is", "label": "$=$", "accept": ["2"], "exp": r"The solution is $1 < x \leq 4$. The endpoint $1$ is not included, so the least integer is $2$."},
  ]},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"What is the solution to the equation $|x - 5| = 2x + 2$?",
  "label": "$x =$", "accept": ["1"], "desmos": [r"y=\left|x-5\right|", "y=2x+2"],
  "sol": r"<strong>Given:</strong> an absolute value equal to an expression that contains $x$.<br><br><strong>Case 1.</strong> $x - 5 = 2x + 2$ gives $x = -7$. Test it: the right side is $2(-7) + 2 = -12$. An absolute value cannot equal $-12$, so $-7$ is not a solution.<br><strong>Case 2.</strong> $x - 5 = -(2x + 2)$ gives $3x = 3$, so $x = 1$.<br><strong>Answer:</strong> $x = 1$ is the only solution.<br><strong>Check:</strong> $|1 - 5| = 4$ and $2(1) + 2 = 4$. ✓",
  "trap": r"Keeping both cases. When the other side contains $x$, a case can produce a value that makes that side negative. Test each value in the original equation.",
  "extrasIntro": r"A variable on both sides: test the value from each case. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"The solution of $|x + 3| = 2x$ is $x =$", "label": "$=$", "accept": ["3"], "exp": r"$x + 3 = 2x$ gives $x = 3$, and $|6| = 6$. The other case, $x + 3 = -2x$, gives $x = -1$, which makes the right side $-2$. So $3$ is the only solution."},
   {"type": "ne", "q": r"The sum of the solutions of $|2x - 9| = x$ is", "label": "$=$", "accept": ["12"], "exp": r"$2x - 9 = x$ gives $x = 9$, and $|9| = 9$. $2x - 9 = -x$ gives $x = 3$, and $|-3| = 3$. Both values work, and $9 + 3 = 12$."},
   {"type": "ne", "q": r"The solution of $|x - 6| = 2x$ is $x =$", "label": "$=$", "accept": ["2"], "exp": r"$x - 6 = 2x$ gives $x = -6$, which makes the right side $-12$. $x - 6 = -2x$ gives $x = 2$, and $|-4| = 4$. So $2$ is the only solution."},
  ]},
 {"ess": True, "type": "ne", "diff": "Medium-hard · geometry blend", "fig": "c3",
  "stem": r"$$y \leq -x + 8$$ $$y \geq \dfrac{1}{3}x$$ $$x \geq 0$$ The solutions of the system of inequalities above form the shaded triangle in the $xy$-plane. What is the area of the triangle?",
  "label": "Area $=$", "accept": ["24"], "desmos": [r"y\le -x+8", r"y\ge \frac{1}{3}x", r"x\ge 0"],
  "sol": r"<strong>Given:</strong> three boundary lines: $y = -x + 8$, $y = \dfrac{1}{3}x$ and the $y$-axis.<br><br><strong>The corners on the $y$-axis.</strong> At $x = 0$ the two lines give $(0, 8)$ and $(0, 0)$.<br><strong>The third corner.</strong> $-x + 8 = \dfrac{1}{3}x$ gives $8 = \dfrac{4}{3}x$, so $x = 6$ and $y = 2$.<br><strong>The area.</strong> Use the side on the $y$-axis as the base. Its length is $8$. The height is the horizontal distance to $(6, 2)$, which is $6$. Half of $8 \cdot 6$ is $24$.<br><strong>Check:</strong> $(6, 2)$ is on both lines: $-6 + 8 = 2$ and $\dfrac{1}{3}(6) = 2$. ✓",
  "trap": r"Using $2$ as the height. The base is on the $y$-axis, so the height is measured across. It is the $x$-coordinate of the third corner."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"A food truck sold $80$ items on Friday. Each item was a taco for $\$4$ or a bowl for $\$9$, and the sales came to at least $\$500$. What is the least number of bowls the truck could have sold?",
  "label": "Bowls $=$", "accept": ["36"],
  "sol": r"<strong>Given:</strong> a total of $80$ items, and sales of at least $\$500$.<br><br><strong>One variable.</strong> With $y$ bowls, there are $80 - y$ tacos.<br><strong>The inequality.</strong> $4(80 - y) + 9y \geq 500$.<br><strong>Solve.</strong> $320 + 5y \geq 500$, so $5y \geq 180$ and $y \geq 36$.<br><strong>Check:</strong> $36$ bowls and $44$ tacos bring in $324 + 176 = 500$ dollars. ✓",
  "trap": r"Writing two inequalities and stopping there. The total of $80$ items is an equation, so you can substitute it into the sales inequality and solve for one variable."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"How many integers $x$ satisfy $|2x - 7| < 8$?",
  "label": "Number $=$", "accept": ["8"], "desmos": [r"y=\left|2x-7\right|", "y=8"],
  "sol": r"<strong>Given:</strong> an absolute value inequality with the sign $<$, so the solutions are inside an interval.<br><br><strong>Remove the absolute value.</strong> $-8 < 2x - 7 < 8$.<br><strong>Add $7$ to all three parts.</strong> $-1 < 2x < 15$.<br><strong>Divide by $2$.</strong> $-0.5 < x < 7.5$.<br><strong>Count.</strong> The integers are $0$, $1$, $2$, $3$, $4$, $5$, $6$ and $7$. There are $8$.<br><strong>Check:</strong> $x = 7$ gives $|7| = 7$, and $7 < 8$ is true. $x = 8$ gives $|9| = 9$, and $9 < 8$ is false. ✓",
  "trap": r"Counting from $1$ to $7$ and getting $7$. Zero is an integer, and it is inside the interval, so the count starts at $0$."},
 {"ess": False, "type": "ne", "diff": "Hard", "fig": "c6",
  "stem": r"$$y \geq x^2 - 6x + 4$$ $$y \leq x - 2$$ In the $xy$-plane, the point $(a, b)$ is a solution to the system of inequalities above. The solutions are shaded in the graph. What is the least possible value of $b$?",
  "label": "$b =$", "accept": ["-5"], "desmos": [r"y\ge x^2-6x+4", r"y\le x-2"],
  "sol": r"<strong>Given:</strong> the region above a parabola that opens up and below a line.<br><br><strong>The crossing points.</strong> $x^2 - 6x + 4 = x - 2$ gives $x^2 - 7x + 6 = 0$, which factors as $(x - 1)(x - 6) = 0$. The points are $(1, -1)$ and $(6, 4)$.<br><strong>The vertex.</strong> The parabola has its lowest point at $x = \dfrac{6}{2} = 3$, where $y = 9 - 18 + 4 = -5$.<br><strong>Is the vertex in the region?</strong> At $x = 3$ the line gives $y = 1$, and $-5 \leq 1$. Yes.<br><strong>Answer:</strong> the least possible value of $b$ is $-5$.<br><strong>Check:</strong> $-5$ is below the $y$-values of both crossing points, $-1$ and $4$. ✓",
  "trap": r"Entering $-1$, the lower of the two crossing points. The parabola dips below both crossing points, and its vertex is in the region."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"If $1 \leq x \leq 4$ and $6 \leq y \leq 9$, what is the least possible value of $(x - y)^2$?",
  "label": "Value $=$", "accept": ["4"],
  "sol": r"<strong>Given:</strong> two intervals, and the square of a difference.<br><br><strong>The range of the difference.</strong> Least minus greatest is $1 - 9 = -8$, and greatest minus least is $4 - 6 = -2$. So $-8 \leq x - y \leq -2$.<br><strong>Square it.</strong> Each possible value of $x - y$ is negative, and the one closest to $0$ is $-2$. Its square is $4$.<br><strong>Check:</strong> $x = 4$ and $y = 6$ give $(4 - 6)^2 = 4$. ✓",
  "trap": r"Squaring the least difference. $(-8)^2 = 64$ is the greatest value, not the least. A square is smallest when the number being squared is closest to $0$."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"q": r"Which is the solution of $10 - 2x < 4$?", "opts": [r"$x < 3$", r"$x > 3$", r"$x < -3$", r"$x > -3$"], "correct": 1,
  "exp": r"Subtract $10$: $-2x < -6$. Divide by $-2$ and reverse the sign: $x > 3$."},
 {"q": r"Which point is a solution of the system $y > x - 3$ and $y \leq -2x + 6$?", "opts": [r"$(3, 0)$", r"$(4, 2)$", r"$(1, 3)$", r"$(1, -2)$"], "correct": 2,
  "exp": r"For $(1, 3)$: $3 > -2$ is true and $3 \leq 4$ is true. The points $(3, 0)$ and $(1, -2)$ are on the dashed boundary $y = x - 3$, and $(4, 2)$ gives $2 \leq -2$, which is false."},
 {"q": r"What are the solutions of $|x + 2| = 9$?", "opts": [r"$7$ and $-11$", r"$-7$ and $11$", r"$7$ only", r"$11$ and $-11$"], "correct": 0,
  "exp": r"$x + 2 = 9$ gives $x = 7$, and $x + 2 = -9$ gives $x = -11$."},
]

# ---------------------------------------------------------------- FIGURES
# Figure text is plain SVG and not MathJax, so a minus sign and the signs ≤ and ≥ are typed as characters, and a
# less-than or greater-than sign is written as an entity. Each coordinate graph is described by its math (the boundary
# lines or curves, the side that is shaded, whether the boundary is included). The helpers below turn that description
# into the drawing, and verify_inequalities.py reads the same descriptions (FIG_SRC) to check them against the questions.
FIG_SRC = {}     # name -> the description as typed below
FIGS = {}        # name -> the spec that the page's graphSVG or numlineSVG draws


def _clip(poly, a, b, c):
    """The part of a polygon where a*x + b*y <= c (Sutherland-Hodgman, one edge)."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 1e-12:
            out.append(p)
        if (fp < -1e-12 and fq > 1e-12) or (fp > 1e-12 and fq < -1e-12):
            t = fp / (fp - fq)
            out.append([p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])])
    return out


def _half(poly, bd):
    """Clip a polygon to one straight boundary. bd: {'line': (m, b), 'side': 'above' | 'below'} or {'vert': x0, 'side': 'right' | 'left'}."""
    if 'vert' in bd:
        return _clip(poly, -1, 0, -bd['vert']) if bd['side'] == 'right' else _clip(poly, 1, 0, bd['vert'])
    m, b = bd['line']
    return _clip(poly, -m, 1, b) if bd['side'] == 'below' else _clip(poly, m, -1, -b)


def _between(par, lin, n=48):
    """The closed region between a parabola y = a x^2 + b x + c and a line y = m x + k, from one crossing point to the other."""
    a, b, c = par
    m, k = lin
    disc = (b - m) ** 2 - 4 * a * (c - k)
    assert disc > 0, 'the line and the parabola do not cross twice'
    x1, x2 = sorted([(-(b - m) - disc ** 0.5) / (2 * a), (-(b - m) + disc ** 0.5) / (2 * a)])
    pts = [[x1 + (x2 - x1) * i / n, 0] for i in range(n + 1)]
    for p in pts:
        p[1] = a * p[0] * p[0] + b * p[0] + c
    return pts          # the line closes the polygon from the last point back to the first


def _r(poly):
    return [[round(x, 3), round(y, 3)] for x, y in poly]


def plane(name, box, size, bounds, alt, shade='overlap', points=(), labels=(), grid=None, extra=None):
    """A coordinate graph of one or more inequalities.
    bounds: each {'line': (m, b)} or {'parab': (a, b, c)} or {'vert': x0}, with 'side' and 'incl' (True for a solid boundary).
    shade: 'overlap' shades the common region once; 'each' shades every half-plane, so the overlap shows as the darker part."""
    FIG_SRC[name] = {'box': box, 'bounds': bounds, 'shade': shade, 'points': list(points)}
    xmin, xmax, ymin, ymax = box
    frame = [[xmin, ymin], [xmax, ymin], [xmax, ymax], [xmin, ymax]]
    o = {'xmin': xmin, 'xmax': xmax, 'ymin': ymin, 'ymax': ymax, 'w': size[0], 'h': size[1], 'alt': alt}
    if grid:
        o['grid'] = grid
    lines, curves, regions = [], [], []
    for bd in bounds:
        cls = 'ln' if bd['incl'] else 'lnd'
        if 'line' in bd:
            l = {'m': bd['line'][0], 'b': bd['line'][1], 'cls': cls}
            l.update(bd.get('label') or {})
            lines.append(l)
        elif 'parab' in bd:
            cv = {'a': bd['parab'][0], 'b': bd['parab'][1], 'c': bd['parab'][2], 'cls': cls}
            cv.update(bd.get('label') or {})
            curves.append(cv)
    straight = [bd for bd in bounds if 'parab' not in bd]
    par = [bd for bd in bounds if 'parab' in bd]
    if shade == 'each':
        for i, bd in enumerate(straight):
            regions.append({'cls': 'shade' if i == 0 else 'shade2', 'pts': _r(_half(frame, bd))})
    elif shade == 'overlap' and not par:
        poly = frame
        for bd in straight:
            poly = _half(poly, bd)
        regions.append({'cls': 'shade', 'pts': _r(poly)})
    elif shade == 'overlap':
        assert len(par) == 1 and len(straight) == 1 and 'line' in straight[0], 'a parabola region takes one parabola and one line'
        poly = _between(par[0]['parab'], straight[0]['line'])
        for edge in ((1, 0, xmax), (-1, 0, -xmin), (0, 1, ymax), (0, -1, -ymin)):
            poly = _clip(poly, *edge)
        regions.append({'cls': 'shade', 'pts': _r(poly)})
    o['regions'] = regions
    if lines:
        o['lines'] = lines
    if curves:
        o['curves'] = curves
    if points:
        o['points'] = list(points)
    if labels:
        o['labels'] = list(labels)
    o.update(extra or {})
    FIGS[name] = o


def numline(name, lo, hi, size, alt, ticks=(), nums=(), parts=(), ends=(), spans=(), cap=None):
    """A number line. parts: [from, to] pairs to shade (None runs off that end); ends: [x, open] circles; spans: [from, to, text] brackets."""
    FIG_SRC[name] = {'nl': True, 'parts': [list(p) for p in parts], 'ends': [list(e) for e in ends], 'spans': [list(s) for s in spans], 'nums': list(nums)}
    o = {'nl': 1, 'min': lo, 'max': hi, 'w': size[0], 'h': size[1], 'alt': alt, 'ticks': list(ticks), 'nums': list(nums),
         'parts': [list(p) for p in parts], 'ends': [list(e) for e in ends], 'spans': [list(s) for s in spans]}
    if cap:
        o['cap'] = cap
    FIGS[name] = o


G1 = {'step': 1, 'label': 2}     # a unit grid with every second number printed

# --- Rule 1: two number lines
numline('r_nl_a', 1, 11, (250, 58), 'a number line with an open circle at 6 and shading to the right of 6: the solutions of x greater than 6',
        ticks=range(2, 11), nums=[2, 4, 6, 8, 10], parts=[[6, None]], ends=[[6, True]], cap='x &gt; 6')
numline('r_nl_b', -11, -1, (250, 58), 'a number line with a closed circle at negative 6 and shading to the left of it: the solutions of x less than or equal to negative 6',
        ticks=range(-10, -1), nums=[-10, -8, -6, -4, -2], parts=[[None, -6]], ends=[[-6, False]], cap='x ≤ −6')

# --- Rule 3: one inequality each
plane('r_half1', (-5.5, 5.5, -5.5, 5.5), (236, 236), [{'line': (0.5, -1), 'side': 'above', 'incl': True}],
      'the graph of y greater than or equal to one half x minus 1: a solid line through (0, -1) and (2, 0), with the region above the line shaded',
      grid=G1, labels=[{'x': -5.3, 'y': 4.4, 'text': 'y ≥ ½x − 1', 'cls': 'lbl'}])
plane('r_half2', (-5.5, 5.5, -5.5, 5.5), (236, 236), [{'line': (-2, 4), 'side': 'below', 'incl': False}],
      'the graph of y less than negative 2 x plus 4: a dashed line through (0, 4) and (2, 0), with the region below the line shaded and an open circle at the point (1, 2) on the line',
      grid={'step': 1, 'label': 2, 'nudge': {'2': -9}}, points=[{'x': 1, 'y': 2, 'open': 1, 'label': '(1, 2)', 'dx': 9, 'dy': 3}],
      labels=[{'x': -5.3, 'y': -4.9, 'text': 'y &lt; −2x + 4', 'cls': 'lbl'}])

# --- Rule 4: a system, each half-plane shaded so that the overlap is the darker part
plane('r_system', (-4.5, 7.5, -5.5, 7.5), (262, 282),
      [{'line': (-1, 5), 'side': 'below', 'incl': True}, {'line': (2, -4), 'side': 'above', 'incl': False}],
      'the graphs of y less than or equal to negative x plus 5, with a solid line, and y greater than 2 x minus 4, with a dashed line; the two shaded regions overlap to the left of the point (3, 2), where the lines cross; the point (1, 2) is in the overlap and the point (4, -1) is not',
      shade='each', grid={'step': 1, 'label': 2, 'nudge': {'2': 7, '4': -10}},
      points=[{'x': 1, 'y': 2, 'label': '(1, 2)', 'dx': -16, 'dy': -9}, {'x': 3, 'y': 2, 'open': 1, 'label': '(3, 2)', 'dx': 10, 'dy': 4}, {'x': 4, 'y': -1, 'label': '(4, −1)', 'dx': 4, 'dy': 18}],
      labels=[{'x': 3.0, 'y': -4.9, 'text': 'y ≤ −x + 5', 'cls': 'lbl'}, {'x': 0.45, 'y': 5.3, 'text': 'y &gt; 2x − 4', 'cls': 'lbl'}, {'x': -4.3, 'y': 3.4, 'text': 'overlap', 'cls': 'lbl'}])

# --- Rule 5: the distance picture and the V graph
numline('r_absnl', 0, 16, (262, 70), 'a number line with points at 3 and 13, each 5 units from the point 8 in the middle',
        ticks=[3, 8, 13], nums=[3, 8, 13], ends=[[3, False], [13, False]], spans=[[3, 8, '5 units'], [8, 13, '5 units']])
plane('r_absv', (-2.5, 18.5, -2.5, 10.5), (262, 200), [], 'the V-shaped graph of y equals the absolute value of x minus 8, with its lowest point at (8, 0), and the horizontal line y = 5; they meet above 3 and above 13 on the x-axis',
      shade='none',
      points=[{'x': 3, 'y': 5}, {'x': 13, 'y': 5}, {'x': 8, 'y': 0}],
      extra={'polylines': [{'pts': [[-1, 9], [8, 0], [17, 9]], 'label': 'y = |x − 8|', 'lx': 5.3, 'ly': 7.0}],
             'hlines': [{'y': 5, 'cls': 'ln2', 'label': 'y = 5', 'lx': 15.2, 'dy': -6}],
             'segs': [{'x1': 3, 'y1': 5, 'x2': 3, 'y2': 0}, {'x1': 13, 'y1': 5, 'x2': 13, 'y2': 0}],
             'ticks': [{'x': 3, 'label': '3'}, {'x': 8, 'label': '8'}, {'x': 13, 'label': '13'}]})

# --- Rule 6: inside and outside
numline('r_absin', 1, 13, (250, 76), 'a number line shaded from 4 to 10 with closed circles at both ends; each end is 3 units from 7',
        ticks=range(2, 13), nums=[4, 7, 10], parts=[[4, 10]], ends=[[4, False], [10, False]], spans=[[4, 7, '3'], [7, 10, '3']], cap='|x − 7| ≤ 3: inside')
numline('r_absout', 1, 13, (250, 76), 'a number line shaded to the left of 4 and to the right of 10, with open circles at 4 and 10; each is 3 units from 7',
        ticks=range(2, 13), nums=[4, 7, 10], parts=[[None, 4], [10, None]], ends=[[4, True], [10, True]], spans=[[4, 7, '3'], [7, 10, '3']], cap='|x − 7| &gt; 3: outside')

# --- Rule 7: a corner, and a region between a parabola and a line
plane('r_corner', (-3.5, 11.5, -2.5, 10.5), (250, 232),
      [{'line': (3, 2), 'side': 'below', 'incl': True}, {'line': (-1, 10), 'side': 'below', 'incl': True}],
      'two solid lines that cross at (2, 8); the region below both lines is shaded, and (2, 8) is its highest point',
      points=[{'x': 2, 'y': 8, 'label': '(2, 8)', 'dx': 10, 'dy': 0}], extra={'ox': 6})
plane('r_parab', (-5.5, 3.5, -9.5, 10.5), (226, 262),
      [{'parab': (1, 0, -7), 'side': 'above', 'incl': True}, {'line': (-2, 1), 'side': 'below', 'incl': True}],
      'a parabola that opens up with vertex (0, -7) and a falling line; they cross at (-4, 9) and (2, -3), and the region between them is shaded',
      points=[{'x': -4, 'y': 9, 'label': '(−4, 9)', 'dx': 9, 'dy': 2}, {'x': 2, 'y': -3, 'label': '(2, −3)', 'dx': 11, 'dy': 4}, {'x': 0, 'y': -7, 'label': '(0, −7)', 'dx': 8, 'dy': 16}])

# --- worked steps
plane('s3', (-4.5, 4.5, -5.5, 5.5), (228, 268), [{'line': (3, -2), 'side': 'above', 'incl': False}],
      'a dashed line through the points (0, -2) and (1, 1); the region above and to the left of the line is shaded',
      grid={'step': 1, 'label': 2, 'ynudge': {'-4': 24, '-2': -4}}, points=[{'x': 0, 'y': -2, 'open': 1, 'label': '(0, −2)', 'dx': 9, 'dy': 6}, {'x': 1, 'y': 1, 'open': 1, 'label': '(1, 1)', 'dx': 9, 'dy': 6}])
plane('s7', (-5.5, 5.5, -8.5, 12.5), (250, 280),
      [{'parab': (-1, 0, 10), 'side': 'below', 'incl': True}, {'line': (1, -2), 'side': 'above', 'incl': True}],
      'a parabola that opens down and a rising line; they cross at two points, and the region between them, below the parabola and above the line, is shaded',
      extra={'ticks': [{'y': 10, 'label': '10'}, {'x': -4, 'label': '−4'}, {'x': 3, 'label': '3'}]})

# --- practice
plane('p6', (-5.5, 5.5, -5.5, 5.5), (270, 270),
      [{'line': (1, 2), 'side': 'below', 'incl': True}, {'line': (-2, -1), 'side': 'above', 'incl': False}],
      'a grid with a solid line through (0, 2) and (-2, 0) and a dashed line through (0, -1) and (-1, 1); the shaded region is below the solid line and above the dashed line, to the right of the point where they cross',
      grid={'step': 1, 'label': 2, 'nudge': {'-2': 8}, 'ynudge': {'2': 22}}, extra={'ox': 6})
numline('p10', -6, 14, (330, 54), 'a number line shaded from negative 3 to 11, with closed circles at negative 3 and at 11',
        ticks=range(-5, 14), nums=[-5, -3, -1, 1, 3, 5, 7, 9, 11, 13], parts=[[-3, 11]], ends=[[-3, False], [11, False]])

# --- challenge
plane('c3', (-2.5, 9.5, -2.5, 9.5), (260, 260),
      [{'line': (-1, 8), 'side': 'below', 'incl': True}, {'line': (1 / 3, 0), 'side': 'above', 'incl': True}, {'vert': 0, 'side': 'right', 'incl': True}],
      'a falling line and a rising line through the origin; together with the y-axis they enclose a shaded triangle to the right of the y-axis')
plane('c6', (-1.8, 7.8, -6.5, 6.5), (260, 250),
      [{'parab': (1, -6, 4), 'side': 'above', 'incl': True}, {'line': (1, -2), 'side': 'below', 'incl': True}],
      'a parabola that opens up and a rising line that crosses it at two points; the region between them, above the parabola and below the line, is shaded')
N_FIGS = len(FIGS)

NUMLINE_JS = r'''function numlineSVG(o) {
    // a number line: shaded parts (a null end runs off the line with an arrowhead), open or closed circles, distance brackets
    var w = o.w || 300, h = o.h || 58, pad = 22, y0 = h - 24;
    function X(x) { return pad + (x - o.min) / (o.max - o.min) * (w - 2 * pad); }
    function num(v) { return v < 0 ? '−' + (-v) : String(v); }
    var s = '<svg class="fig" viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '" role="img" aria-label="' + (o.alt || 'number line') + '">';
    s += '<line class="ax" x1="9" y1="' + y0 + '" x2="' + (w - 9) + '" y2="' + y0 + '"/>';
    s += '<path class="nla" d="M2,' + y0 + ' l8,-4 v8 z"/><path class="nla" d="M' + (w - 2) + ',' + y0 + ' l-8,-4 v8 z"/>';
    (o.ticks || []).forEach(function(t) { s += '<line class="ax" x1="' + X(t) + '" y1="' + (y0 - 4) + '" x2="' + X(t) + '" y2="' + (y0 + 4) + '"/>'; });
    (o.nums || []).forEach(function(t) { s += '<text class="sm" text-anchor="middle" x="' + X(t) + '" y="' + (y0 + 19) + '">' + num(t) + '</text>'; });
    (o.parts || []).forEach(function(p) {
        var x1 = p[0] == null ? 11 : X(p[0]), x2 = p[1] == null ? w - 11 : X(p[1]);
        s += '<line class="nlr" x1="' + x1 + '" y1="' + y0 + '" x2="' + x2 + '" y2="' + y0 + '"/>';
        if (p[0] == null) s += '<path class="nlh" d="M1,' + y0 + ' l11,-5.5 v11 z"/>';
        if (p[1] == null) s += '<path class="nlh" d="M' + (w - 1) + ',' + y0 + ' l-11,-5.5 v11 z"/>';
    });
    (o.spans || []).forEach(function(sp) {
        var a = X(sp[0]) + 1.5, b = X(sp[1]) - 1.5, y = y0 - 14;
        s += '<path class="nlb" d="M' + a + ',' + (y + 5) + ' V' + y + ' H' + b + ' V' + (y + 5) + '"/>';
        s += '<text class="sm" text-anchor="middle" x="' + ((a + b) / 2) + '" y="' + (y - 5) + '">' + sp[2] + '</text>';
    });
    (o.ends || []).forEach(function(e) { s += '<circle class="' + (e[1] ? 'nlo' : 'nlc') + '" cx="' + X(e[0]) + '" cy="' + y0 + '" r="5"/>'; });
    if (o.cap) s += '<text class="lbl" x="6" y="13">' + o.cap + '</text>';
    return s + '</svg>';
}
'''
FIG_FN_JS = "function fig(name) { var f = FIGS[name]; return f ? (f.nl ? numlineSVG(f) : graphSVG(f)) : ''; }"

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules is simple: <strong>an inequality describes a set of numbers or points, and each solving step should keep that set the same.</strong> '
              r'Adding, subtracting, and multiplying or dividing by a positive number keep it. Multiplying or dividing by a negative number reverses the order of the two sides, so the sign reverses too. '
              r'Absolute value fits the same picture: it is a distance, and a statement about a distance describes an interval or the two parts outside one. '
              r'Each question asks you to notice what you are describing: part of a number line, a region of the plane, or one or two points.')
TAB3_TOOLBAR = ('There is no time limit here. You can enter fractions as 3/2 or 1.5; both are accepted. Negative answers need the minus sign. '
                'Sections A to D use the starred rules, and sections E and F cover the unstarred ones. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Twelve SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. Two include a figure. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: are you solving an inequality, translating words, testing a point, or working with a distance? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it, and <em>Load into Desmos</em> places a question&#39;s lines in the graph when it has them. '
              r'Use Desmos when it helps: shading a system to see which points are solutions, or finding where an absolute value graph meets a line. '
              r'For a short inequality or a word problem, working by hand is usually quicker.')
TAB5_INTRO = (r'These seven questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (a three-part inequality with a negative coefficient, an absolute value equal to an expression that contains $x$, '
              r'a triangle formed by three boundaries, a total that turns two unknowns into one, a count of integers, the vertex of a parabola inside a region, the square of a difference). '
              r'The third question blends coordinate geometry into the algebra: it uses the area of a triangle. '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the ones marked <em>extra</em> lean on the unstarred rules.')
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time an inequality or an absolute value shows up. Make it an if-then. '
                   r'(Shape: “When I divide both sides of an inequality by a negative number, I ______ before I write the answer.”)')

# The shell draws lines, dashed segments, points, polygons. This sheet adds: shaded regions, parabolas and other
# sampled curves (clipped to the plot box), polylines, horizontal lines, an optional labeled grid, and open points.
REGIONS_JS = r'''    (o.regions || []).forEach(function(r) {
        s += '<polygon class="' + (r.cls || 'shade') + '" points="' + r.pts.map(function(p) { return X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }).join(' ') + '"/>';
    });
'''
CURVES_JS = r'''    (o.curves || []).forEach(function(c) {
        // y = a x^2 + b x + c, sampled across [from, to] and split where it leaves the plot box by a wide margin
        var fn = function(x) { return c.a * x * x + c.b * x + c.c; };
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
'''

GRID_JS = r'''    if (o.grid) {
        var gs = o.grid.step || 1, gl = o.grid.label || 0, gn = o.grid.nudge || {}, gy = o.grid.ynudge || {}, k;   // nudge, ynudge: move one axis number sideways, in pixels, where a line would cross it
        for (k = Math.ceil(xmin / gs); k * gs <= xmax + 1e-9; k++) s += '<line class="grid" x1="' + X(k * gs) + '" y1="' + Y(ymin) + '" x2="' + X(k * gs) + '" y2="' + Y(ymax) + '"/>';
        for (k = Math.ceil(ymin / gs); k * gs <= ymax + 1e-9; k++) s += '<line class="grid" x1="' + X(xmin) + '" y1="' + Y(k * gs) + '" x2="' + X(xmax) + '" y2="' + Y(k * gs) + '"/>';
        if (gl && ymin <= 0 && ymax >= 0) for (k = Math.ceil(xmin / gl); k * gl <= xmax - 0.5; k++) if (k !== 0) s += '<text class="sm" text-anchor="middle" x="' + (X(k * gl) + (gn[k * gl] || 0)) + '" y="' + (Y(0) + 14) + '">' + (k * gl < 0 ? '−' + (-k * gl) : k * gl) + '</text>';
        if (gl && xmin <= 0 && xmax >= 0) for (k = Math.ceil(ymin / gl); k * gl <= ymax - 0.5; k++) if (k !== 0) s += '<text class="sm" text-anchor="end" x="' + (X(0) - 5 + (gy[k * gl] || 0)) + '" y="' + (Y(k * gl) + 4) + '">' + (k * gl < 0 ? '−' + (-k * gl) : k * gl) + '</text>';
    }
'''

# figure classes on top of the shell's figure styles
FIG_RULES = [
    ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }",
    ".fig .grid { stroke: rgba(45,45,45,0.13); stroke-width: 1; }",
    ".fig .lnd { stroke: #21442B; stroke-width: 2; stroke-dasharray: 7 5; fill: none; }",
    ".fig .shade2 { fill: rgba(57,134,78,0.20); stroke: none; }",
    ".fig .pto { fill: #fff; stroke: #21442B; stroke-width: 1.8; }",
    ".fig .nlr { stroke: #39864E; stroke-width: 5; }",
    ".fig .nlh { fill: #39864E; }",
    ".fig .nla { fill: #2D2D2D; }",
    ".fig .nlc { fill: #21442B; }",
    ".fig .nlo { fill: #fff; stroke: #21442B; stroke-width: 2; }",
    ".fig .nlb { fill: none; stroke: #8B6914; stroke-width: 1.2; }",
    ".fig text.sm { font-family: 'Inter', sans-serif; font-size: 11px; font-style: normal; fill: #5A5A5A; }",
    ".fig text.lbl { font-family: 'Inter', sans-serif; font-size: 12px; font-style: normal; font-weight: 600; fill: #21442B; }",
]
FIG_CSS = '\n'.join(FIG_RULES) + r'''
.fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-start; justify-content: center; margin: 4px 0 10px; }
.fig-row .fig { margin: 4px 0; }
.ref-page .fig-row { margin-left: 24px; }
@media (max-width: 768px) { .ref-page .fig-row { margin-left: 0; } }
.dz { border: 1.5px solid #C9C9C9; border-radius: 8px; overflow: hidden; background: #fff; margin: 10px 0 12px; max-width: 470px; font-size: 15px; box-shadow: 0 1px 4px rgba(0,0,0,0.06); }
.ref-page .dz { margin-left: 24px; }
.dz-cap { background: #F1F1F1; border-bottom: 1px solid #DCDCDC; padding: 5px 12px; font: 700 10.5px 'Inter', sans-serif; letter-spacing: 0.8px; text-transform: uppercase; color: #5A5A5A; }
.dz-row { display: flex; align-items: stretch; border-bottom: 1px solid #E4E4E4; }
.dz-row:last-child { border-bottom: none; }
.dz-n { flex: 0 0 28px; background: #F1F1F1; border-right: 1px solid #E4E4E4; color: #8A8A8A; font: 600 11px 'Inter', sans-serif; padding: 9px 0 0 7px; }
.dz-main { flex: 1; padding: 8px 12px; min-width: 0; }
.dz-x { color: #1E1E1E; overflow-x: auto; }
.dz-see { margin-top: 5px; font: 500 12.5px 'Inter', sans-serif; color: var(--text-medium); line-height: 1.45; }
.dz-try { display: flex; flex-wrap: wrap; align-items: center; gap: 6px 12px; margin: 0 0 12px 24px; font: 500 13px 'Inter', sans-serif; color: var(--text-medium); }
@media (max-width: 768px) { .ref-page .dz, .dz-try { margin-left: 0; } }
''' + DZ_BADGE_CSS
# the same figure styles, on one line, for the downloaded results report (which has its own style block)
REPORT_FIG_CSS = (".fig{display:block;margin:4px 0 10px;max-width:100%;height:auto}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln{stroke:#21442B;stroke-width:2;fill:none}"
                  ".fig .ln2{stroke:#BC6C26;stroke-width:2;fill:none}"
                  ".fig .dash{stroke:#8B6914;stroke-width:1.4;stroke-dasharray:5 4;fill:none}.fig .pt{fill:#21442B}.fig .shade{fill:rgba(221,162,94,0.25);stroke:none}"
                  ".fig text{font-family:\"Times New Roman\",Georgia,serif;font-size:13px;fill:#2D2D2D}.fig text.it{font-style:italic}" +
                  ''.join(re.sub(r'\s*([{};:,])\s*', r'\1', r).replace(';}', '}') for r in FIG_RULES))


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
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Inequalities and Absolute Value</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Inequalities and Absolute Value</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; INEQUALITIES AND ABSOLUTE VALUE')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Inequalities and Absolute Value')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Inequality Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Inequality rules</h2>')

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
        '<p style="font-size:14px; margin-top:10px;">For boundary lines, slope and intercepts, see <a href="' + LINEAR_URL + '" ' + A_STYLE + '>Linear Equations &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For the points where a line and a parabola cross, see <a href="' + QUAD_URL + '" ' + A_STYLE + '>Quadratics &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For calculator practice with shaded inequalities and intersections, see <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Ready for the next topic? Continue the series with <a href="' + NEXT_URL + '" ' + A_STYLE + '>' + NEXT_TITLE + ' &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)

    # --- figures: FIGS (as data), the number-line renderer and fig(); then regions, curves, the grid, a clip path and open points inside the shell's graphSVG
    start = html.index('var FIGS = {')
    tail = "function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }"
    end = html.index(tail) + len(tail)
    figs_js = 'var FIGS = ' + json.dumps(FIGS, ensure_ascii=False, separators=(', ', ': ')).replace('</', '<\\/') + ';\n' + NUMLINE_JS + FIG_FN_JS
    html = html[:start] + figs_js + html[end:]
    html = replace_once(html,
        """    s += '<defs><marker id="' + id + '" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2D2D2D"/></marker></defs>';""",
        """    s += '<defs><marker id="' + id + '" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#2D2D2D"/></marker>' +
        '<clipPath id="clip' + id + '"><rect x="' + X(xmin) + '" y="' + Y(ymax) + '" width="' + (X(xmax) - X(xmin)) + '" height="' + (Y(ymin) - Y(ymax)) + '"/></clipPath></defs>';""")
    html = replace_once(html, "    if (o.poly) {\n", REGIONS_JS + GRID_JS + "    if (o.poly) {\n")
    html = replace_once(html, "    (o.lines || []).forEach(function(l) {\n", CURVES_JS + "    (o.lines || []).forEach(function(l) {\n")
    html = replace_once(html, """s += '<circle class="pt" cx="' + X(p.x)""", """s += '<circle class="' + (p.open ? 'pto' : 'pt') + '" cx="' + X(p.x)""")
    html = replace_once(html, """'<text class="it" x="' + (X(0) - 12) + '" y="' + (Y(0) + 14) + '">O</text>'""", """'<text class="it" x="' + (X(0) + (o.ox == null ? -12 : o.ox)) + '" y="' + (Y(0) + 14) + '">O</text>'""")
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS)

    # --- Skill Practice items can carry a figure; it sits between the question and the answer row
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report (practice, challenge and any Skill Practice rep that has one)
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, ": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '')).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- misc: storage key, last-starred-step hint, step count
    html = html.replace('sat-linear-sheet:rule', 'sat-inequalities-sheet:rule')
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(i === %d ? 'That was the last starred step. The next three cover ideas that come up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    html = replace_once(html, "Step 1 of 9", "Step 1 of %d" % len(STEPS))

    # --- LCC voice pass: visible shell and results-kit copy (the last entry renames a column for the Desmos sheets only)
    html = voice.apply(html, voice.SHELL[:-1], 'shell')

    dash = chr(8212)                                  # the em dash, written this way so this file contains none
    if dash in html:
        i = html.index(dash)
        sys.exit('em dash found: ' + html[max(0, i - 80):i + 40])
    # A less-than sign inside math is written as an entity (see nw), so the page text never opens a tag by accident.
    body = html[html.index('<div class="ref-page">'):html.index('<!-- ============ TAB 2')]
    for m in MATH_RE.finditer(re.sub(r'<[a-zA-Z/][^<>]*>', ' ', body)):
        if '<' in m.group(0) or '>' in m.group(0):
            sys.exit('bare angle bracket inside math on the rules tab: ' + m.group(0)[:80])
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
TAG_SOURCE = 'sat-math-inequalities-and-absolute-value'
TAG_TITLE = 'SAT Math 9: Inequalities and Absolute Value'
TAG_DIFFICULTY = {
    'medium': 'Q2 Q4 Q7 Q8 F7 F11 F12 F16 F17 F18 F19 F25 F29 F30 F31 F32 F33 F34 F36 F37 X2',
}
_NO_FLIP = 'Divided by a negative number without reversing the sign.'
_DASHED = 'The point is on the dashed boundary, which is not part of the solution.'
TAGS = {
    'Q1': 'flip-inequality-negative',
    'Q2': 'inequality-whole-number-answer',
    'Q3': 'inequality-check-point',
    'Q4': 'inequality-system-point-check',
    'Q5': 'absolute-value-equation-two-cases',
    'Q6': 'absolute-value-inequality',
    'Q7': 'inequality-region-max-min',
    'Q8': 'inequality-combined-range',
    'F1': 'solve-linear-inequality',
    'F2': 'flip-inequality-negative',
    'F3': 'flip-inequality-negative',
    'F4': ('flip-inequality-negative', {'A': ('procedure.inequality-reversal', _NO_FLIP),
            'C': ('signs', 'Lost the negative sign of -6, and did not reverse the sign.'),
            'D': ('signs', 'Lost the negative sign of -6.')}),
    'F5': 'inequality-whole-number-answer',
    'F6': 'inequality-whole-number-answer',
    'F7': 'solve-linear-inequality',
    'F8': ('inequality-from-words', {'A': ('setup.at-least-at-most', '"At least" written as less than.'),
            'B': ('setup.at-least-at-most', '"At least" written as at most.'),
            'C': ('setup', 'Left out 24 itself. "At least 24" includes 24.')}),
    'F9': ('inequality-from-words', {'A': ('setup', 'Left out 60 itself. "No more than 60" includes 60.'),
            'C': ('setup.at-least-at-most', '"No more than" written as more than.'),
            'D': ('setup.at-least-at-most', '"No more than" written as at least.')}),
    'F10': 'inequality-whole-number-answer',
    'F11': 'inequality-whole-number-answer',
    'F12': ('inequality-from-words', {'B': ('setup.at-least-at-most', '"At most" written as ≥.'),
            'C': ('setup', 'Multiplied the 30 pounds already on the cart by 12 as well.'),
            'D': ('setup.rates-on-other-unknowns', 'The 12 pounds per box and the 30 pounds traded places.')}),
    'F13': ('inequality-check-point', {'A': ('solutions.boundary-value-counted', _DASHED),
            'B': ('misread', 'Read > as <: 4 > 5 is false.'),
            'C': ('solutions.boundary-value-counted', _DASHED)}),
    'F14': ('inequality-graph-half-plane', {'B': ('concept', '≤ includes the line, so the boundary is solid.'),
            'C': ('concept', 'With y alone on the left, ≤ shades below the line.'),
            'D': ('concept', '≤ gives a solid boundary and shading below.')}),
    'F15': 'inequality-check-point',
    'F16': ('inequality-system-point-check', {'A': ('misread.missed-condition', 'Makes one of the two statements false.'),
            'C': ('misread.missed-condition', 'Makes one of the two statements false.'),
            'D': ('misread.missed-condition', 'Makes one of the two statements false.')}),
    'F17': 'inequality-system-graph-region',
    'F18': ('flip-inequality-negative', {'A': ('procedure.inequality-reversal', _NO_FLIP),
            'C': ('signs.moved-term', 'Moved 3x across without changing its sign.'),
            'D': ('signs.moved-term', 'Moved 3x across without changing its sign, then reversed the sign.')}),
    'F19': 'inequality-system-point-check',
    'F20': 'absolute-value-as-distance',
    'F21': 'absolute-value-equation-two-cases',
    'F22': 'absolute-value-equation-two-cases',
    'F23': 'absolute-value-no-solution',
    'F24': 'absolute-value-equation-two-cases',
    'F25': 'absolute-value-isolate-first',
    'F26': ('absolute-value-as-distance', {'A': ('signs.read-off-form', 'Took -8 from x - 8 with the sign as written.'),
            'B': ('concept', 'The distance from 0 is |x|, not |x - 8|.'),
            'D': ('unclassified', 'No one slip clearly gives 16.')}),
    'F27': 'absolute-value-inequality',
    'F28': ('absolute-value-inequality', {'A': ('solutions.and-for-or', 'Wrote the numbers between -3 and 3. Greater than means outside.'),
            'C': ('solutions.second-solution-missed', 'Kept only the positive side.'),
            'D': ('solutions.second-solution-missed', 'Kept only the negative side.')}),
    'F29': 'absolute-value-write-from-range',
    'F30': 'absolute-value-write-from-range',
    'F31': 'absolute-value-inequality',
    'F32': 'absolute-value-inequality',
    'F33': 'inequality-region-max-min',
    'F34': 'inequality-region-max-min',
    'F35': 'inequality-combined-range',
    'F36': 'inequality-combined-range',
    'F37': 'inequality-combined-range',
    'P1': ('solve-linear-inequality', {'B': ('procedure.inequality-reversal', 'Reversed the sign. Only dividing by a negative number reverses it.'),
            'C': ('signs.moved-term', 'Subtracted 9 where it is added: 4x ≥ 6.'),
            'D': ('misread.stopped-early', 'Stopped at 4x ≥ 24 without dividing by 4.')}),
    'P2': ('inequality-from-words', {'A': ('setup.at-least-at-most', '≥ would mean spending at least $600.'),
            'B': ('setup.rate-and-start-swapped', 'The hourly rate and the one-time fee traded places.'),
            'D': ('setup', 'Charged the truck fee again for each hour.')}),
    'P3': 'absolute-value-equation-two-cases',
    'P4': ('inequality-system-point-check', {'A': ('solutions.boundary-value-counted', _DASHED),
            'C': ('misread.missed-condition', 'Makes both statements false.'),
            'D': ('misread.missed-condition', 'Fits the first inequality but not the second.')}),
    'P5': 'inequality-whole-number-answer',
    'P6': ('inequality-system-graph-region', {'A': ('concept', 'Shades the other side of each line.'),
            'B': ('concept', 'Gives the solid line < and the dashed line ≥. A solid line goes with ≤ or ≥.'),
            'D': ('concept', 'Shades below the dashed line, where the region is above it.')}),
    'P7': 'absolute-value-isolate-first',
    'P8': ('inequality-system-from-words', {'A': ('setup.at-least-at-most', 'Both signs reversed.'),
            'B': ('setup.count-and-amount-mixed', 'Attached 240 roses to the bouquet count and 30 bouquets to the roses.'),
            'C': ('setup.count-and-amount-mixed', 'Attached 30 bouquets to the roses and 240 roses to the bouquet count.')}),
    'P9': 'inequality-whole-number-answer',
    'P10': ('absolute-value-write-from-range', {'A': ('signs.read-off-form', 'Measured from -4: |x + 4| is the distance from -4.'),
            'C': ('concept', 'Swapped the midpoint and the distance.'),
            'D': ('solutions.and-for-or', '≥ describes the numbers outside the interval.')}),
    'P11': 'solve-linear-inequality',
    'P12': 'inequality-region-max-min',
    'C1': 'inequality-whole-number-answer',
    'C1a': 'inequality-whole-number-answer',
    'C1b': 'inequality-whole-number-answer',
    'C1c': 'inequality-whole-number-answer',
    'C2': 'absolute-value-equation-two-cases',
    'C2a': 'absolute-value-equation-two-cases',
    'C2b': 'absolute-value-equation-two-cases',
    'C2c': 'absolute-value-equation-two-cases',
    'C3': 'inequality-system-graph-region',
    'C4': 'inequality-system-from-words',
    'C5': 'absolute-value-inequality',
    'C6': 'inequality-region-max-min',
    'C7': 'inequality-combined-range',
    'X1': ('flip-inequality-negative', {'A': ('procedure.inequality-reversal', _NO_FLIP),
            'C': ('signs', 'Lost the sign of 3 and did not reverse the sign.'),
            'D': ('signs', 'Lost the sign of 3.')}),
    'X2': ('inequality-system-point-check', {'A': ('solutions.boundary-value-counted', _DASHED),
            'B': ('misread.missed-condition', 'Fits the first inequality but not the second: 2 ≤ -2 is false.'),
            'D': ('solutions.boundary-value-counted', _DASHED)}),
    'X3': ('absolute-value-equation-two-cases', {'B': ('signs', 'Both solutions with the opposite sign.'),
            'C': ('solutions.second-solution-missed', 'Kept only x + 2 = 9.'),
            'D': ('unclassified', 'No one slip clearly gives 11 and -11.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
