#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-12-Radical-and-Rational-Equations.html from the linear-equations sheet's
shell. Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the
content swaps. This sheet covers radical equations (isolate, square, check for an extraneous result),
rational expressions (one denominator, then simplify), rational equations (clear the denominators,
then check the excluded values), and two unstarred topics: undefined values and asymptotes, and
consecutive integers. All questions use original numbers.

Source: Tips 46, 47 and 51 of the prep book Torin assigns (question types only, new numbers). The book
has no page on rational equations; Rules 2 and 3 were added because the test asks about them more
often than about asymptotes. The Functions sheet (Rule 2) covers domains; this sheet links back to it.

The small Desmos badge beside a rule name links to the matching move in the SAT Desmos sheets
(the shared design from the Inequalities and Modeling sheets).

It was copied from build_polynomials.py (the voice pass, figures carried into the tutor report, the
curve and grid extensions for coordinate graphs). Every figure here is a coordinate graph.
Answer key: verify_radical_rational.py (same folder) recomputes every answer."""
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
OUT = ROOT + '/test-prep/sat/SAT-Math-12-Radical-and-Rational-Equations.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
QUAD_URL = SITE + 'test-prep/sat/SAT-Math-2-Quadratics.html'
FUNC_URL = SITE + 'test-prep/sat/SAT-Math-3-Functions.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
DESMOS2_URL = SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-17-Studies-and-Margin-of-Error.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Studies and Margin of Error'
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
DZ_LEGEND = ('<span><span class="dz-badge" aria-hidden="true">' + DZ_ICON + 'Desmos</span><strong>Desmos route:</strong> the rule has a calculator route. '
             'The badge opens the matching move in the SAT Desmos sheets.</span>')
MOVE_CROSS = dbadge(1, 3, 'Intersections solve systems, and many single equations')
MOVE_TYPE = dbadge(1, 1, 'Type it the way the test prints it')
MOVE_MATCH = dbadge(2, 4, 'Match two expressions for every x')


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


def lead(text):
    return '<p class="ref-lead">' + text + '</p>\n'


def fbox(*rows):
    return '<div class="fbox">\n' + ''.join(rows) + '</div>\n'

# ---------------------------------------------------------------- TAB 1: RULES
FUNC_LINK = '<a href="' + FUNC_URL + '" ' + A_STYLE + '>Functions</a>'
QUAD_LINK = '<a href="' + QUAD_URL + '" ' + A_STYLE + '>Quadratics</a>'

RULES = ''.join([
    r'''
<p class="ref-intro">Some equations place the variable under a square root or in a denominator. Both kinds are solved the same way: remove the root or the fraction, solve the simpler equation that is left, and then check each result in the original equation. The check is part of the method, because the simpler equation can have a result that the original equation does not. Rule 1 covers radical equations. Rules 2 and 3 cover rational expressions and rational equations. Rules 4 and 5 add two topics that come up less often: asymptotes and consecutive integers. As you practice, start by identifying the question type. Then decide whether Desmos or algebra makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span>''' + DZ_LEGEND + r'''</div>
''',
    rule(1, 'Radical equations: isolate, square, check', True,
         lead(r'A radical equation has the variable under a square root. Squaring both sides removes the root. Squaring can also add a result that does not solve the original equation, and that result is called an extraneous solution. So the method has four parts: isolate the radical, square both sides, solve, and check each result in the original equation.') +
         figslot('r_rad') +
         fbox(frow('the method', r'isolate the radical &nbsp;·&nbsp; square both sides &nbsp;·&nbsp; solve the new equation &nbsp;·&nbsp; check each result in the original equation'),
              frow('why the check matters', r'$x = -3$ is not a solution of $x = 3$, but both values satisfy $x^2 = 9$. Squaring hides the sign'),
              frow('a square root is not negative', r'$\sqrt{25} = 5$, not $-5$. So $\sqrt{x + 1} = -4$ has no solution'),
              frow('a quick test', r'in $\sqrt{A} = B$, a solution has to make $B$ zero or positive'),
              frow('squares that cancel', r'$\sqrt{x^2 + 13} = x + 1$ squares to $x^2 + 13 = x^2 + 2x + 1$. The $x^2$ terms cancel, and a linear equation is left')) +
         ex('A', r'$\sqrt{3x + 1} = 5$. Square both sides: $3x + 1 = 25$, so $x = 8$. Check: $\sqrt{25} = 5$. ✓') +
         ex('B', r'$\sqrt{x + 10} = x - 2$. Square both sides: $x + 10 = x^2 - 4x + 4$. Then $x^2 - 5x - 6 = 0$, so $(x - 6)(x + 1) = 0$. Check $x = 6$: $\sqrt{16} = 4$ and $6 - 2 = 4$. ✓ Check $x = -1$: $\sqrt{9} = 3$, but $-1 - 2 = -3$. So $x = -1$ is extraneous, and the only solution is $x = 6$.') +
         ex('C', r'The graph shows Example B. The curve $y = \sqrt{x + 10}$ and the line $y = x - 2$ cross once, at $(6, 4)$. The dashed curve is $y = -\sqrt{x + 10}$. The line crosses it at $(-1, -3)$, and that is where the extraneous value comes from.') +
         ex('D', r'$\sqrt{2x + 9} + 5 = 2$. Isolate the radical: $\sqrt{2x + 9} = -3$. A square root is not negative, so there is no solution. Squaring would give $2x + 9 = 9$ and $x = 0$, but $\sqrt{9} + 5 = 8$, not $2$.') +
         note(r'Desmos route: graph each side of the equation as its own curve, and read the $x$-coordinate of each crossing. An extraneous value does not appear, because the two graphs do not cross there. You still need to enter each side the way the question prints it.'),
         MOVE_CROSS),
    rule(2, 'Rational expressions: one denominator, then simplify', True,
         lead(r'A rational expression is a fraction with a polynomial on the top and on the bottom. It follows the rules of number fractions. To add or subtract, write each fraction over a common denominator. To simplify, factor the top and the bottom, then cancel a factor that both share.') +
         fbox(frow('add or subtract', r'$\dfrac{a}{b} + \dfrac{c}{d} = \dfrac{ad + bc}{bd}$'),
              frow('simplify', r'factor first, then cancel a shared factor: $\dfrac{(x + 3)(x - 3)}{x(x + 3)} = \dfrac{x - 3}{x}$'),
              frow('factors cancel, terms do not', r'$\dfrac{x + 6}{x + 2}$ is not $3$. The $x$ on top is a term, not a factor'),
              frow('divide by a fraction', r'multiply by its reciprocal: $\dfrac{a}{b} \div \dfrac{c}{d} = \dfrac{ad}{bc}$'),
              frow('split the top', r'$\dfrac{6x + 5}{x} = 6 + \dfrac{5}{x}$. Each term on top is divided by the bottom')) +
         ex('A', r'$\dfrac{2}{x + 1} + \dfrac{3}{x - 2}$: the common denominator is $(x + 1)(x - 2)$. The top becomes $2(x - 2) + 3(x + 1)$, which is $5x - 1$. The result is $\dfrac{5x - 1}{(x + 1)(x - 2)}$.') +
         ex('B', r'$\dfrac{x^2 - 16}{x^2 - 4x}$ factors as $\dfrac{(x + 4)(x - 4)}{x(x - 4)}$. The factor $(x - 4)$ cancels, and the result is $\dfrac{x + 4}{x}$.') +
         ex('C', r'$\dfrac{5}{x - 3} - \dfrac{2}{x}$: the common denominator is $x(x - 3)$. The top becomes $5x - 2(x - 3)$, which is $3x + 6$. The minus sign applies to all of $2(x - 3)$. The result is $\dfrac{3x + 6}{x(x - 3)}$.') +
         ex('D', r'$\dfrac{x}{3} \div \dfrac{x^2}{12}$ becomes $\dfrac{x}{3} \cdot \dfrac{12}{x^2}$, which is $\dfrac{4}{x}$.') +
         note(r'In Example B, the original fraction is undefined at $x = 4$ and at $x = 0$. The simpler form is equal to it at each other value of $x$. Desmos route: to compare an expression with the answer choices, graph the expression and then graph each choice. Equivalent expressions give the same graph.'),
         MOVE_MATCH),
    rule(3, 'Rational equations: clear the denominators, then check', True,
         lead(r'A rational equation has the variable in a denominator. Multiply both sides by the common denominator, and the fractions are gone. Then solve the equation that is left. A result that makes a denominator of the original equation $0$ is not a solution, because division by $0$ is undefined. So compare each result with the denominators.') +
         fbox(frow('one fraction on each side', r'cross-multiply: $\dfrac{a}{b} = \dfrac{c}{d}$ gives $ad = bc$'),
              frow('more terms', r'multiply each term by the common denominator'),
              frow('excluded values', r'set each denominator equal to $0$. Those values of $x$ cannot be solutions'),
              frow('a fraction equal to $0$', r'the top is $0$ and the bottom is not'),
              frow('a number over $x$', r'$\dfrac{12}{x} = 3$ means $12 = 3x$, so $x = 4$')) +
         ex('A', r'$\dfrac{3}{x - 2} = \dfrac{5}{x + 4}$. Cross-multiply: $3(x + 4) = 5(x - 2)$. Then $3x + 12 = 5x - 10$, so $x = 11$. Check: $\dfrac{3}{9} = \dfrac{5}{15}$. ✓') +
         ex('B', r'$\dfrac{1}{x} + \dfrac{1}{x + 3} = \dfrac{1}{2}$. Multiply each term by $2x(x + 3)$: $2(x + 3) + 2x = x(x + 3)$. Then $x^2 - x - 6 = 0$, so $x = 3$ or $x = -2$. Neither value makes a denominator $0$, so both are solutions.') +
         ex('C', r'$\dfrac{x}{x - 4} = \dfrac{4}{x - 4} + 2$. Multiply each term by $(x - 4)$: $x = 4 + 2(x - 4)$, so $x = 4$. That value makes the denominator $0$, so the equation has no solution.') +
         ex('D', r'$\dfrac{x^2 - 25}{x - 5} = 0$. The top is $0$ when $x = 5$ or $x = -5$. The bottom is $0$ when $x = 5$, so that value is excluded. The solution is $x = -5$.') +
         note(r'Desmos route: graph the left side and the right side, then read the $x$-coordinate of each crossing. In Example B, the two graphs cross at $x = -2$ and at $x = 3$.'),
         MOVE_CROSS),
    rule(4, 'Undefined values and asymptotes', False,
         lead(r'A rational function is undefined where its denominator is $0$. Near that value of $x$, the graph usually rises or falls steeply beside a vertical line, called a vertical asymptote. Far to the left and far to the right, the graph can level off toward a horizontal line, called a horizontal asymptote. An asymptote is a line that the graph gets closer and closer to.') +
         figslot('r_asym') +
         fbox(frow('undefined', r'set the denominator equal to $0$ and solve'),
              frow('vertical asymptote', r'a value of $x$ where the bottom is $0$ and the top is not'),
              frow('a factor that cancels', r'gives a hole in the graph, not an asymptote: $\dfrac{(x - 1)(x + 4)}{x - 1}$ is $x + 4$ with a hole at $x = 1$'),
              frow('horizontal asymptote, same degree', r'divide the leading coefficients: $y = \dfrac{6x + 1}{2x - 5}$ levels off at $y = 3$'),
              frow('horizontal asymptote, larger degree on the bottom', r'$y = 0$, as for $y = \dfrac{4}{x - 7}$'),
              frow('rewrite to see both', r'$\dfrac{2x + 5}{x - 3} = 2 + \dfrac{11}{x - 3}$')) +
         ex('A', r'$f(x) = \dfrac{2x + 5}{x - 3}$ is graphed above. The denominator is $0$ at $x = 3$, and the top is $11$ there, so the vertical asymptote is $x = 3$. The leading coefficients are $2$ and $1$, so the horizontal asymptote is $y = 2$.') +
         ex('B', r'$g(x) = \dfrac{x^2 + 3x - 10}{x^2 - 25}$ factors as $\dfrac{(x + 5)(x - 2)}{(x + 5)(x - 5)}$. The factor $(x + 5)$ cancels, so there is a hole at $x = -5$. The vertical asymptote is $x = 5$, and the horizontal asymptote is $y = 1$.') +
         ex('C', r'$h(x) = \dfrac{7}{x^2 + 1}$: the denominator is not $0$ for any real number $x$, so there is no vertical asymptote. The degree on the bottom is larger, so the horizontal asymptote is $y = 0$.') +
         note(r'Questions on this idea often ask where a function is undefined, or ask you to match a graph to its equation. Rule 2 of ' + FUNC_LINK + r' covers domains. Desmos route: graph the function and look for the gap, then confirm the value with algebra.'),
         MOVE_TYPE),
    rule(5, 'Consecutive integers', False,
         lead(r'Consecutive integers follow one another with no gaps, such as $14$, $15$, $16$. Consecutive even integers and consecutive odd integers go up by $2$. In each of these lists the numbers are evenly spaced, so the mean equals the median, and both sit halfway between the first number and the last.') +
         fbox(frow('in algebra', r'consecutive integers: $n$, $n + 1$, $n + 2$ &nbsp;·&nbsp; consecutive even or odd integers: $n$, $n + 2$, $n + 4$'),
              frow('mean and median', r'$\text{mean} = \text{median}$, and both equal $\dfrac{\text{first} + \text{last}}{2}$'),
              frow('sum', r'$\text{sum} = \text{mean} \times \text{count}$'),
              frow('how many', r'the integers from $a$ to $b$ number $b - a + 1$. From $8$ to $20$ there are $13$'),
              frow('the median', r'an odd count: the middle number. An even count: halfway between the two middle numbers, so it is not in the list')) +
         ex('A', r'The integers from $14$ to $22$: the mean is $\dfrac{14 + 22}{2} = 18$. There are $22 - 14 + 1 = 9$ integers, so the sum is $18 \cdot 9 = 162$.') +
         ex('B', r'The sum of $7$ consecutive integers is $161$. The mean is $161 \div 7 = 23$, and it is also the middle integer. The list runs from $20$ to $26$.') +
         ex('C', r'A list of $8$ consecutive odd integers has a median of $40$. The two middle integers are $39$ and $41$. Three more odd integers follow $41$: they are $43$, $45$ and $47$, so the greatest is $47$. The sum is $40 \cdot 8 = 320$.') +
         ex('D', r'Three consecutive even integers have a sum of $78$. Write $n + (n + 2) + (n + 4) = 78$. Then $3n + 6 = 78$, so $n = 24$. The integers are $24$, $26$ and $28$.') +
         note(r'The shortcut depends on even spacing. For a list such as $3$, $4$, $9$, find the mean and the median separately.')),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'skipping the check', r'$\sqrt{x + 20} = x$ leads to $x^2 - x - 20 = 0$, so $x = 5$ or $x = -4$. Only $x = 5$ works, because $\sqrt{16} = 4$, not $-4$. Substitute each result into the original equation.'),
    mistake(2, 'squaring one term at a time', r'$(x + 3)^2$ is $x^2 + 6x + 9$, not $x^2 + 9$. Also, square only after the radical is alone. In $\sqrt{x} + 3 = 7$, subtract $3$ first: $\sqrt{x} = 4$, so $x = 16$.'),
    mistake(3, 'giving a square root two values', r'$\sqrt{49}$ is $7$. The equation $x^2 = 49$ has two solutions, $7$ and $-7$, but the square root symbol means the root that is not negative.'),
    mistake(4, 'cancelling terms', r'$\dfrac{x + 8}{x + 2}$ is not $4$. Only a factor of the whole top and the whole bottom cancels, as in $\dfrac{4(x + 2)}{x + 2} = 4$.'),
    mistake(5, 'adding the tops and adding the bottoms', r'$\dfrac{1}{x} + \dfrac{1}{3}$ is not $\dfrac{2}{x + 3}$. Use a common denominator: $\dfrac{3}{3x} + \dfrac{x}{3x} = \dfrac{x + 3}{3x}$.'),
    mistake(6, 'keeping an excluded value', r'Suppose your work on $\dfrac{x^2}{x - 6} = \dfrac{36}{x - 6}$ gives $x = 6$ and $x = -6$. Look at the denominator: $x = 6$ makes it $0$. The only solution is $x = -6$.'),
    mistake(7, 'a missing sign in a subtraction', r'$\dfrac{5}{x} - \dfrac{x - 2}{x}$ becomes $\dfrac{5 - (x - 2)}{x}$, which is $\dfrac{7 - x}{x}$, not $\dfrac{3 - x}{x}$. Put the second numerator in parentheses before you subtract.'),
    mistake(8, 'the spacing in even and odd lists', r'Consecutive odd integers are $n$, $n + 2$, $n + 4$, the same spacing as consecutive even integers. A list such as $n$, $n + 1$, $n + 3$ is not evenly spaced.'),
    mistake(9, 'the median of an even count', r'For $10$ consecutive integers, the median is halfway between the 5th and 6th numbers, such as $17.5$. It is not one of the integers.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Radical equations: isolate, square, check",
  "rule": r"isolate the radical &nbsp;·&nbsp; square both sides &nbsp;·&nbsp; solve &nbsp;·&nbsp; check each result in the original equation",
  "say": r"Get the radical alone before you square. If a number is added to the radical, move it to the other side first. After you solve, substitute each result into the original equation, and keep only the ones that work.",
  "prob": r"What is the solution to the equation $\sqrt{2x + 2} + 3 = x$?",
  "sol": r"<strong>Given:</strong> one radical, with $3$ added to it.<br><strong>Step 1: isolate the radical.</strong> $\sqrt{2x + 2} = x - 3$.<br><strong>Step 2: square both sides.</strong> $2x + 2 = x^2 - 6x + 9$.<br><strong>Step 3: solve.</strong> $x^2 - 8x + 7 = 0$, so $(x - 7)(x - 1) = 0$. The results are $x = 7$ and $x = 1$.<br><strong>Step 4: check.</strong> At $x = 7$: $\sqrt{16} + 3 = 7$. ✓ At $x = 1$: $\sqrt{4} + 3 = 5$, not $1$.<br><strong>Answer:</strong> $x = 7$.",
  "trap": r"Answering with both $7$ and $1$. The value $1$ comes from the squared equation, and it does not satisfy the original one.",
  "micro": {"q": r"$\sqrt{x - 5} = 6$. Then $x =$", "accept": ["41"],
            "exp": r"Square both sides: $x - 5 = 36$, so $x = 41$. Check: $\sqrt{36} = 6$. ✓"}},
 {"ess": True, "name": "Rule 2: Rational expressions: one denominator, then simplify",
  "rule": r"common denominator to add or subtract &nbsp;·&nbsp; factor, then cancel a shared factor",
  "say": r"Multiply the top of each fraction by the other denominator. Keep the second numerator in parentheses when you subtract. Then collect like terms on top.",
  "prob": r"The expression $\dfrac{4}{x - 1} - \dfrac{2}{x + 3}$ can be written as $\dfrac{ax + b}{(x - 1)(x + 3)}$, where $a$ and $b$ are constants. What is the value of $b$?",
  "sol": r"<strong>Given:</strong> two fractions to subtract. The common denominator is $(x - 1)(x + 3)$.<br><strong>Step 1: build the top.</strong> $4(x + 3) - 2(x - 1)$.<br><strong>Step 2: expand.</strong> $4x + 12 - 2x + 2$.<br><strong>Step 3: collect.</strong> $2x + 14$, so $a = 2$ and $b = 14$.<br><strong>Check:</strong> at $x = 0$ the original is $-4 - \dfrac{2}{3}$, which is $-\dfrac{14}{3}$. The new form gives $\dfrac{14}{-3}$. ✓",
  "trap": r"Writing $12 - 2 = 10$ for the constant. The subtraction applies to all of $2(x - 1)$, so the constant is $12 + 2 = 14$.",
  "micro": {"q": r"$\dfrac{x^2 - 49}{x + 7} = x - c$. Then $c =$", "accept": ["7"],
            "exp": r"$x^2 - 49 = (x + 7)(x - 7)$. The factor $(x + 7)$ cancels, and $x - 7$ is left."}},
 {"ess": True, "name": "Rule 3: Rational equations: clear the denominators, then check",
  "rule": r"multiply each term by the common denominator &nbsp;·&nbsp; solve &nbsp;·&nbsp; a value that makes a denominator $0$ is excluded",
  "say": r"Before you solve, write down the values of $x$ that make a denominator $0$. Then multiply each term by the common denominator and solve. Compare your results with the values you wrote down.",
  "prob": r"What is the solution to the equation $\dfrac{x}{x - 2} + \dfrac{1}{x} = \dfrac{4}{x(x - 2)}$?",
  "sol": r"<strong>Given:</strong> denominators of $x - 2$, $x$ and $x(x - 2)$, so $x$ cannot be $2$ or $0$.<br><strong>Step 1: multiply each term by $x(x - 2)$.</strong> $x^2 + (x - 2) = 4$.<br><strong>Step 2: solve.</strong> $x^2 + x - 6 = 0$, so $(x + 3)(x - 2) = 0$. The results are $x = -3$ and $x = 2$.<br><strong>Step 3: compare.</strong> $x = 2$ is excluded.<br><strong>Answer:</strong> $x = -3$.<br><strong>Check:</strong> the left side is $\dfrac{3}{5} - \dfrac{1}{3}$, which is $\dfrac{4}{15}$. The right side is $\dfrac{4}{(-3)(-5)}$. ✓",
  "trap": r"Reporting $x = 2$ as a second solution. At $x = 2$ the first fraction divides by $0$, so the original equation is undefined there.",
  "micro": {"q": r"$\dfrac{6}{x + 1} = 2$. Then $x =$", "accept": ["2"],
            "exp": r"Multiply both sides by $(x + 1)$: $6 = 2(x + 1)$, so $x + 1 = 3$ and $x = 2$."}},
 {"ess": False, "name": "Rule 4: Undefined values and asymptotes",
  "rule": r"vertical asymptote: the bottom is $0$ and the top is not &nbsp;·&nbsp; horizontal asymptote, same degree: divide the leading coefficients",
  "say": r"Work on the two asymptotes separately. For the vertical one, set the denominator equal to $0$. For the horizontal one, compare the leading terms on the top and on the bottom.",
  "prob": r"The function $f$ is defined by $f(x) = \dfrac{4x - 1}{2x + 6}$. In the $xy$-plane, the graph of $y = f(x)$ has a vertical asymptote at $x = a$ and a horizontal asymptote at $y = b$. What is the value of $a + b$?",
  "sol": r"<strong>Given:</strong> a rational function with the same degree on the top and on the bottom.<br><strong>Step 1: the vertical asymptote.</strong> $2x + 6 = 0$ gives $x = -3$. The top is $-13$ there, not $0$, so $a = -3$.<br><strong>Step 2: the horizontal asymptote.</strong> The leading coefficients are $4$ and $2$, and $4 \div 2 = 2$, so $b = 2$.<br><strong>Answer:</strong> $a + b = -1$.",
  "trap": r"Using $x = 3$ for the vertical asymptote. The denominator $2x + 6$ is $0$ at $x = -3$.",
  "micro": {"q": r"The function $g(x) = \dfrac{x + 2}{x - 9}$ is undefined at $x =$", "accept": ["9"],
            "exp": r"The denominator $x - 9$ is $0$ at $x = 9$."}},
 {"ess": False, "name": "Rule 5: Consecutive integers",
  "rule": r"evenly spaced list: mean = median = halfway between first and last &nbsp;·&nbsp; sum = mean × count",
  "say": r"Start from the median. In a list with an odd count, the median is the middle number, and the same number of integers sit on each side of it. Count how many sit above it.",
  "prob": r"The median of a list of $15$ consecutive integers is $42$. What is the greatest integer in the list?",
  "sol": r"<strong>Given:</strong> $15$ consecutive integers with a median of $42$.<br><strong>Step 1: the middle.</strong> The count is odd, so $42$ is the middle integer.<br><strong>Step 2: count one side.</strong> The other $14$ integers split evenly: $7$ below and $7$ above.<br><strong>Step 3: the greatest.</strong> $42 + 7 = 49$.<br><strong>Check:</strong> the list runs from $35$ to $49$, and $49 - 35 + 1 = 15$. ✓",
  "trap": r"Adding $15$ or $8$ to the median. Seven integers lie above the middle one, because $15 - 1 = 14$ and half of $14$ is $7$.",
  "micro": {"q": r"The mean of the integers from $30$ to $50$ is", "accept": ["40"],
            "exp": r"The list is evenly spaced, so the mean is halfway between the ends: $\dfrac{30 + 50}{2} = 40$."}},
]
LAST_STARRED_STEP_INDEX = 2  # 0-based index of the last starred step (Rule 3)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
FLUENCY = [
 {"sec": "A. Radical equations", "items": [
   {"q": r"$\sqrt{x + 4} = 7$. Then $x =$", "accept": ["45"], "exp": r"Square both sides: $x + 4 = 49$, so $x = 45$."},
   {"q": r"$\sqrt{2x - 3} = 5$. Then $x =$", "accept": ["14"], "exp": r"Square both sides: $2x - 3 = 25$, so $2x = 28$ and $x = 14$."},
   {"q": r"$3\sqrt{x} = 21$. Then $x =$", "accept": ["49"], "exp": r"Divide by $3$ first: $\sqrt{x} = 7$. Then square: $x = 49$."},
   {"mc": True, "q": r"How many solutions does $\sqrt{x - 1} = -4$ have?", "opts": ["Zero", "One", "Two", "Infinitely many"], "correct": 0,
    "exp": r"A square root is not negative, so it cannot equal $-4$. Squaring would give $x = 17$, but $\sqrt{16}$ is $4$, not $-4$."},
   {"q": r"$\sqrt{x^2 + 33} = x + 3$. Then $x =$", "accept": ["4"], "exp": r"Square both sides: $x^2 + 33 = x^2 + 6x + 9$. The $x^2$ terms cancel, so $6x = 24$ and $x = 4$. Check: $\sqrt{49} = 7$. ✓"},
   {"q": r"Squaring $\sqrt{x + 12} = x$ gives two results, $x = 4$ and $x = -3$. The one that solves the original equation is $x =$", "accept": ["4"], "exp": r"At $x = 4$: $\sqrt{16} = 4$. ✓ At $x = -3$: $\sqrt{9} = 3$, not $-3$."},
 ]},
 {"sec": "B. Rational expressions", "items": [
   {"q": r"$\dfrac{1}{x} + \dfrac{1}{2x} = \dfrac{c}{2x}$. Then $c =$", "accept": ["3"], "exp": r"Write the first fraction as $\dfrac{2}{2x}$. Then the tops add: $2 + 1 = 3$."},
   {"q": r"$\dfrac{2}{x} + \dfrac{5}{x + 1} = \dfrac{7x + c}{x(x + 1)}$. Then $c =$", "accept": ["2"], "exp": r"The top becomes $2(x + 1) + 5x$, which is $7x + 2$."},
   {"q": r"$\dfrac{x^2 - 36}{x - 6} = x + c$. Then $c =$", "accept": ["6"], "exp": r"$x^2 - 36 = (x + 6)(x - 6)$. The factor $(x - 6)$ cancels."},
   {"q": r"$\dfrac{x^2 + 8x}{4x} = \dfrac{x + c}{4}$. Then $c =$", "accept": ["8"], "exp": r"Factor the top: $x(x + 8)$. The factor $x$ cancels."},
   {"mc": True, "q": r"Which expression is equivalent to $\dfrac{x + 10}{x + 2}$?", "opts": ["$5$", r"$1 + \dfrac{8}{x + 2}$", r"$\dfrac{x + 5}{x + 1}$", "$x + 5$"], "correct": 1,
    "exp": r"Write the top as $(x + 2) + 8$. Then the fraction splits into $\dfrac{x + 2}{x + 2} + \dfrac{8}{x + 2}$. Terms do not cancel, so the other choices are not equivalent."},
   {"q": r"$\dfrac{6}{x} \div \dfrac{2}{x^2} = c \cdot x$. Then $c =$", "accept": ["3"], "exp": r"Multiply by the reciprocal: $\dfrac{6}{x} \cdot \dfrac{x^2}{2}$, which is $3x$."},
 ]},
 {"sec": "C. Rational equations", "items": [
   {"q": r"$\dfrac{12}{x} = 3$. Then $x =$", "accept": ["4"], "exp": r"Multiply both sides by $x$: $12 = 3x$."},
   {"q": r"$\dfrac{20}{x + 3} = 4$. Then $x =$", "accept": ["2"], "exp": r"$20 = 4(x + 3)$, so $x + 3 = 5$."},
   {"q": r"$\dfrac{4}{x + 1} = \dfrac{2}{x - 3}$. Then $x =$", "accept": ["7"], "exp": r"Cross-multiply: $4(x - 3) = 2(x + 1)$. Then $4x - 12 = 2x + 2$, so $2x = 14$."},
   {"q": r"$\dfrac{x}{3} + \dfrac{x}{6} = 5$. Then $x =$", "accept": ["10"], "exp": r"Multiply each term by $6$: $2x + x = 30$."},
   {"mc": True, "q": r"Which values of $x$ cannot be solutions of $\dfrac{1}{x - 8} + \dfrac{1}{x + 5} = 2$?", "opts": ["$8$ only", "$-5$ only", "$8$ and $-5$", "$-8$ and $5$"], "correct": 2,
    "exp": r"Set each denominator equal to $0$: $x - 8 = 0$ gives $8$, and $x + 5 = 0$ gives $-5$."},
   {"q": r"$\dfrac{1}{x} + \dfrac{1}{3} = \dfrac{1}{2}$. Then $x =$", "accept": ["6"], "exp": r"Subtract: $\dfrac{1}{2} - \dfrac{1}{3}$ is $\dfrac{1}{6}$, so $x = 6$."},
 ]},
 {"sec": "D. Undefined values and asymptotes", "items": [
   {"q": r"The graph of $y = \dfrac{x + 1}{x - 6}$ has a vertical asymptote at $x =$", "accept": ["6"], "exp": r"The denominator is $0$ at $x = 6$, and the top is $7$ there."},
   {"q": r"The graph of $y = \dfrac{8x + 3}{2x - 1}$ has a horizontal asymptote at $y =$", "accept": ["4"], "exp": r"The degrees match, so divide the leading coefficients: $8 \div 2 = 4$."},
   {"mc": True, "q": r"At $x = 1$, the graph of $y = \dfrac{x^2 - 1}{x - 1}$ has", "opts": ["a vertical asymptote", "a hole", "an $x$-intercept", "a $y$-intercept"], "correct": 1,
    "exp": r"$x^2 - 1 = (x + 1)(x - 1)$, so the factor $(x - 1)$ cancels. The graph is the line $y = x + 1$ with a hole at $x = 1$."},
   {"q": r"The graph of $y = \dfrac{5}{x - 2} + 7$ has a horizontal asymptote at $y =$", "accept": ["7"], "exp": r"Far from $x = 2$, the fraction is close to $0$, so $y$ is close to $7$."},
 ]},
 {"sec": "E. Consecutive integers", "items": [
   {"q": r"The mean of the integers from $21$ to $29$ is", "accept": ["25"], "exp": r"Halfway between the ends: $\dfrac{21 + 29}{2} = 25$."},
   {"q": r"The median of $9$ consecutive integers is $12$. Their sum is", "accept": ["108"], "exp": r"The mean equals the median, so the sum is $12 \cdot 9 = 108$."},
   {"q": r"How many integers are there from $15$ to $60$, counting both ends?", "accept": ["46"], "exp": r"$60 - 15 + 1 = 46$."},
   {"q": r"The sum of $6$ consecutive even integers is $102$. Their median is", "accept": ["17"], "exp": r"The median equals the mean: $102 \div 6 = 17$. It sits halfway between the middle integers, $16$ and $18$."},
   {"q": r"The median of $5$ consecutive odd integers is $33$. The greatest of them is", "accept": ["37"], "exp": r"Two odd integers lie above the middle one: $35$ and $37$."},
   {"q": r"Three consecutive integers have a sum of $96$. The least of them is", "accept": ["31"], "exp": r"The middle integer is $96 \div 3 = 32$, so the integers are $31$, $32$ and $33$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"$$\sqrt{x + 9} = x - 3$$ What is the solution set of the equation above?",
  "options": [r"$\{0\}$", r"$\{7\}$", r"$\{0, 7\}$", "There are no solutions."], "correct": 1, "desmos": [r"y=\sqrt{x+9}", "y=x-3"],
  "sol": r"<strong>Given:</strong> a radical that is already alone on one side.<br><br>Square both sides: $x + 9 = x^2 - 6x + 9$. Then $x^2 - 7x = 0$, so $x(x - 7) = 0$. The results are $x = 0$ and $x = 7$.<br><strong>Check:</strong> at $x = 7$, $\sqrt{16} = 4$ and $7 - 3 = 4$. ✓ At $x = 0$, $\sqrt{9} = 3$, but $0 - 3 = -3$. So $0$ is extraneous.",
  "trap": r"Choice C keeps both results of the squared equation. Only $7$ satisfies the original equation."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"$$\dfrac{5}{x + 2} = \dfrac{3}{x - 4}$$ What value of $x$ is the solution to the equation above?",
  "label": "$x =$", "accept": ["13"],
  "sol": r"<strong>Given:</strong> one fraction on each side.<br><br>Cross-multiply: $5(x - 4) = 3(x + 2)$. Then $5x - 20 = 3x + 6$, so $2x = 26$ and $x = 13$.<br><strong>Check:</strong> $\dfrac{5}{15} = \dfrac{3}{9}$. Both equal $\dfrac{1}{3}$. ✓",
  "trap": r"Multiplying each top by its own bottom. In a cross-multiplication, each top is multiplied by the other side's bottom."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"Which expression is equivalent to $\dfrac{3}{x - 2} + \dfrac{2}{x + 5}$, for $x > 2$?",
  "options": [r"$\dfrac{5}{2x + 3}$", r"$\dfrac{5x + 11}{(x - 2)(x + 5)}$", r"$\dfrac{5}{(x - 2)(x + 5)}$", r"$\dfrac{5x + 19}{(x - 2)(x + 5)}$"], "correct": 1,
  "sol": r"<strong>Given:</strong> two fractions to add. The common denominator is $(x - 2)(x + 5)$.<br><br>The top becomes $3(x + 5) + 2(x - 2)$, which is $5x + 11$.<br><strong>Check:</strong> at $x = 3$ the original is $3 + \dfrac{2}{8}$, which is $\dfrac{26}{8}$. Choice B gives $\dfrac{26}{(1)(8)}$. ✓",
  "trap": r"Choice A adds the tops and adds the bottoms. Choice D adds $4$ where the product $2(-2)$ gives $-4$."},
 {"ess": False, "type": "ne", "diff": "Medium",
  "stem": r"The sum of $13$ consecutive integers is $351$. What is the greatest of these integers?",
  "label": "Greatest $=$", "accept": ["33"],
  "sol": r"<strong>Given:</strong> $13$ consecutive integers with a sum of $351$.<br><br><strong>The middle.</strong> The mean is $351 \div 13 = 27$. The count is odd, so $27$ is the middle integer.<br><strong>The greatest.</strong> Six integers lie above the middle one, so the greatest is $27 + 6 = 33$.<br><strong>Check:</strong> the list runs from $21$ to $33$, and $\dfrac{21 + 33}{2} = 27$. ✓",
  "trap": r"Answering $27$. That is the middle integer, and the question asks for the greatest."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"$$\sqrt{4x + 9} - x = 1$$ What is the solution to the equation above?",
  "label": "$x =$", "accept": ["4"], "desmos": [r"y=\sqrt{4x+9}-x", "y=1"],
  "sol": r"<strong>Given:</strong> a radical with $x$ subtracted from it.<br><br><strong>Isolate.</strong> $\sqrt{4x + 9} = x + 1$.<br><strong>Square.</strong> $4x + 9 = x^2 + 2x + 1$.<br><strong>Solve.</strong> $x^2 - 2x - 8 = 0$, so $(x - 4)(x + 2) = 0$. The results are $x = 4$ and $x = -2$.<br><strong>Check:</strong> at $x = 4$, $\sqrt{25} - 4 = 1$. ✓ At $x = -2$, $\sqrt{1} + 2 = 3$, not $1$.",
  "trap": r"Entering $-2$. It solves the squared equation, but in the original equation it gives $3$ on the left side."},
 {"ess": False, "type": "mc", "diff": "Medium", "fig": "p6",
  "stem": r"The graph of a rational function is shown above. The dashed lines are its asymptotes, $x = 2$ and $y = -1$, and the graph passes through $(6, 0)$. Which equation could define the function?",
  "options": [r"$y = \dfrac{x + 6}{x - 2}$", r"$y = \dfrac{6 - x}{x - 2}$", r"$y = \dfrac{6 - x}{x + 2}$", r"$y = \dfrac{x - 2}{6 - x}$"], "correct": 1,
  "sol": r"<strong>Given:</strong> a vertical asymptote at $x = 2$, a horizontal asymptote at $y = -1$, and the point $(6, 0)$.<br><br><strong>The vertical asymptote.</strong> The denominator has to be $0$ at $x = 2$. That leaves choices A and B.<br><strong>The horizontal asymptote.</strong> In choice B the leading coefficients are $-1$ and $1$, and $-1 \div 1 = -1$. In choice A they give $1$.<br><strong>Check:</strong> choice B at $x = 6$ gives $\dfrac{0}{4} = 0$, which matches the point $(6, 0)$. ✓",
  "trap": r"Choice D switches the top and the bottom, which moves the vertical asymptote to $x = 6$. Choice C has its vertical asymptote at $x = -2$."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"$$\dfrac{6}{x} - \dfrac{6}{x + 1} = 1$$ What is the positive solution to the equation above?",
  "label": "$x =$", "accept": ["2"], "desmos": [r"y=\frac{6}{x}-\frac{6}{x+1}", "y=1"],
  "sol": r"<strong>Given:</strong> denominators of $x$ and $x + 1$, so $x$ cannot be $0$ or $-1$.<br><br><strong>Multiply each term by $x(x + 1)$.</strong> $6(x + 1) - 6x = x(x + 1)$.<br><strong>Simplify.</strong> The left side is $6$, so $x^2 + x - 6 = 0$.<br><strong>Solve.</strong> $(x + 3)(x - 2) = 0$, so $x = -3$ or $x = 2$. Neither value is excluded, and the positive one is $2$.<br><strong>Check:</strong> $\dfrac{6}{2} - \dfrac{6}{3} = 1$. ✓",
  "trap": r"Entering $-3$. It is a solution, but the question asks for the positive one."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"$$\dfrac{x^2}{x - 3} = \dfrac{x + 6}{x - 3}$$ What are all the solutions to the equation above?",
  "options": ["$-2$ only", "$3$ only", "$-2$ and $3$", "There are no solutions."], "correct": 0,
  "sol": r"<strong>Given:</strong> the same denominator on both sides, so $x$ cannot be $3$.<br><br>Multiply both sides by $(x - 3)$: $x^2 = x + 6$. Then $x^2 - x - 6 = 0$, so $(x - 3)(x + 2) = 0$. The results are $x = 3$ and $x = -2$. The value $3$ is excluded.<br><strong>Check:</strong> at $x = -2$ the left side is $\dfrac{4}{-5}$, and the right side is $\dfrac{4}{-5}$. ✓",
  "trap": r"Choice C keeps $x = 3$. At $x = 3$ both fractions divide by $0$, so the equation is undefined there."},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"In the equation $\sqrt{2x + k} = x - 1$, $k$ is a constant. If $x = 5$ is a solution to the equation, what is the value of $k$?",
  "label": "$k =$", "accept": ["6"],
  "sol": r"<strong>Given:</strong> $x = 5$ satisfies the equation.<br><br>Substitute $x = 5$: $\sqrt{10 + k} = 4$. Square both sides: $10 + k = 16$, so $k = 6$.<br><strong>Check:</strong> with $k = 6$, $\sqrt{16} = 4$ and $5 - 1 = 4$. ✓",
  "trap": r"Solving for $x$. The value of $x$ is given, so substitute it first. The unknown here is the constant $k$."},
 {"ess": False, "type": "mc", "diff": "Medium-hard",
  "stem": r"The median of a list of $12$ consecutive even integers is $51$. What is the greatest integer in the list?",
  "options": ["$56$", "$57$", "$62$", "$63$"], "correct": 2,
  "sol": r"<strong>Given:</strong> $12$ consecutive even integers with a median of $51$.<br><br><strong>The middle.</strong> The count is even, so the median is halfway between the two middle integers. They are $50$ and $52$.<br><strong>Count up.</strong> Six of the integers are above the median. The first is $52$, and five more steps of $2$ follow it: $52 + 10 = 62$.<br><strong>Check:</strong> the list runs from $40$ to $62$, and $\dfrac{40 + 62}{2} = 51$. ✓",
  "trap": r"Choice A counts up by $1$ where the spacing is $2$. Choices B and D are odd, so they cannot be in a list of even integers."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"$$\sqrt{3x + 1} = \sqrt{x + 4} + 1$$ What is the solution to the equation above?",
  "label": "$x =$", "accept": ["5"], "desmos": [r"y=\sqrt{3x+1}", r"y=\sqrt{x+4}+1"],
  "sol": r"<strong>Given:</strong> two radicals. Squaring once removes one of them.<br><br><strong>Square both sides.</strong> The right side is a sum, so it has a middle term: $3x + 1 = x + 5 + 2\sqrt{x + 4}$.<br><strong>Isolate the radical that is left.</strong> $2x - 4 = 2\sqrt{x + 4}$, so $x - 2 = \sqrt{x + 4}$.<br><strong>Square again.</strong> $x^2 - 4x + 4 = x + 4$, so $x^2 - 5x = 0$. The results are $x = 0$ and $x = 5$.<br><strong>Check:</strong> at $x = 5$, $\sqrt{16} = 4$ and $\sqrt{9} + 1 = 4$. ✓ At $x = 0$, $\sqrt{1} = 1$, but $\sqrt{4} + 1 = 3$.",
  "trap": r"Squaring the right side as $x + 4 + 1$. The square of a sum has a middle term, here $2\sqrt{x + 4}$."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"$$\dfrac{2}{x - 3} + 1 = \dfrac{12}{x^2 - 9}$$ What is the solution to the equation above?",
  "label": "$x =$", "accept": ["-5"], "desmos": [r"y=\frac{2}{x-3}+1", r"y=\frac{12}{x^2-9}"],
  "sol": r"<strong>Given:</strong> $x^2 - 9 = (x - 3)(x + 3)$, so $x$ cannot be $3$ or $-3$.<br><br><strong>Multiply each term by $(x - 3)(x + 3)$.</strong> $2(x + 3) + (x^2 - 9) = 12$.<br><strong>Solve.</strong> $x^2 + 2x - 15 = 0$, so $(x + 5)(x - 3) = 0$. The results are $x = -5$ and $x = 3$.<br><strong>Compare.</strong> $x = 3$ is excluded, so the solution is $x = -5$.<br><strong>Check:</strong> the left side is $-\dfrac{1}{4} + 1$, which is $\dfrac{3}{4}$. The right side is $\dfrac{12}{16}$. ✓",
  "trap": r"Entering $3$. It solves the equation without fractions, but it makes two denominators of the original equation $0$."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"The function $f$ is defined by $f(x) = \dfrac{ax + 5}{x - b}$, where $a$ and $b$ are constants. In the $xy$-plane, the graph of $y = f(x)$ has a vertical asymptote at $x = 4$ and a horizontal asymptote at $y = 3$. What is the value of $f(5)$?",
  "label": "$f(5) =$", "accept": ["20"],
  "sol": r"<strong>Given:</strong> a vertical asymptote at $x = 4$ and a horizontal asymptote at $y = 3$.<br><br><strong>The vertical asymptote.</strong> The denominator $x - b$ is $0$ at $x = 4$, so $b = 4$.<br><strong>The horizontal asymptote.</strong> The leading coefficients are $a$ and $1$, so $a = 3$.<br><strong>Evaluate.</strong> $f(5) = \dfrac{3(5) + 5}{5 - 4}$, which is $20$.",
  "trap": r"Reading $b = -4$ from the sign in $x - b$. The denominator is $0$ when $x = b$, and the asymptote is at $x = 4$, so $b = 4$."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"The sum of $20$ consecutive integers is $510$. What is the least of these integers?",
  "label": "Least $=$", "accept": ["16"],
  "sol": r"<strong>Given:</strong> $20$ consecutive integers with a sum of $510$.<br><br><strong>The mean.</strong> $510 \div 20 = 25.5$. The count is even, so the median is halfway between the two middle integers, $25$ and $26$.<br><strong>Count down.</strong> Ten integers are below the median. The greatest of those is $25$, and nine more steps of $1$ go down to $25 - 9 = 16$.<br><strong>Check:</strong> the list runs from $16$ to $35$, and $\dfrac{16 + 35}{2} = 25.5$. ✓",
  "trap": r"Subtracting $10$ from $25.5$. The median is not in the list. Count down from $25$, the middle integer just below it."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"In the equation $\dfrac{x + k}{x - 6} = 3$, $k$ is a constant. For what value of $k$ does the equation have no solution?",
  "label": "$k =$", "accept": ["-6"],
  "sol": r"<strong>Given:</strong> a denominator of $x - 6$, so $x$ cannot be $6$.<br><br><strong>Clear the denominator.</strong> $x + k = 3(x - 6)$, so $x + k = 3x - 18$ and $x = \dfrac{k + 18}{2}$.<br><strong>When is there no solution?</strong> There is one result for each $k$. The equation has no solution when that result is the excluded value: $\dfrac{k + 18}{2} = 6$, so $k = -6$.<br><strong>Check:</strong> with $k = -6$, the left side is $\dfrac{x - 6}{x - 6}$. That equals $1$ wherever it is defined, so it cannot equal $3$. ✓",
  "trap": r"Looking for a value of $k$ that makes the algebra fail. The linear equation has a result for each $k$. The question is when that result is the excluded value, $6$."},
]

# ---------------------------------------------------------------- TAB 6: EXIT TICKET
EXIT = [
 {"q": r"What is the solution to the equation $\sqrt{x + 6} = x$?", "opts": ["$-2$", "$3$", "$-2$ and $3$", "There is no solution."], "correct": 1,
  "exp": r"Square both sides: $x + 6 = x^2$, so $x^2 - x - 6 = 0$ and $x = 3$ or $x = -2$. At $x = 3$, $\sqrt{9} = 3$. ✓ At $x = -2$, $\sqrt{4} = 2$, not $-2$."},
 {"q": r"What is the solution to the equation $\dfrac{8}{x - 1} = \dfrac{4}{x + 2}$?", "opts": ["$-5$", "$-3$", "$3$", "$5$"], "correct": 0,
  "exp": r"Cross-multiply: $8(x + 2) = 4(x - 1)$. Then $8x + 16 = 4x - 4$, so $4x = -20$ and $x = -5$."},
 {"q": r"The median of a list of $21$ consecutive integers is $14$. What is the sum of the integers?", "opts": ["$35$", "$147$", "$294$", "$588$"], "correct": 2,
  "exp": r"In a list of consecutive integers the mean equals the median, so the sum is $14 \cdot 21 = 294$."},
]

# ---------------------------------------------------------------- FIGURES (coordinate graphs, drawn by the shell's graphSVG)
# Figure text is plain SVG and not MathJax, so a minus sign is typed as the character and a point label is plain text.
FIGS_JS = r'''var FIGS = {
    r_rad: { xmin: -11.5, xmax: 9.5, ymin: -5.5, ymax: 6.5, w: 330, h: 230, alt: 'the curve y = square root of (x + 10) and the line y = x - 2 cross once, at (6, 4); a dashed lower curve, y = minus the square root of (x + 10), meets the line at (-1, -3)',
        curves: [{ f: function(x) { return Math.sqrt(x + 10); }, from: -10, to: 9 },
                 { f: function(x) { return -Math.sqrt(x + 10); }, from: -10, to: 9, cls: 'dash' },
                 { f: function(x) { return x - 2; }, from: -3.2, to: 8.2 }],
        points: [{ x: 6, y: 4, label: '(6, 4)', dx: -44, dy: -8 }, { x: -1, y: -3, label: '(−1, −3)', dx: 20, dy: 20 }],
        labels: [{ x: -10.8, y: 2.6, text: 'y = √(x + 10)', dx: 0, dy: 0, cls: 'sm' }, { x: 4.2, y: -5.1, text: 'y = −√(x + 10)', dx: 0, dy: 0, cls: 'sm' }, { x: 3, y: 5.7, text: 'y = x − 2', dx: 0, dy: 0, cls: 'sm' }] },
    r_asym: { xmin: -9, xmax: 15, ymin: -8, ymax: 12, w: 330, h: 240, alt: 'the graph of y = (2x + 5)/(x - 3) with a dashed vertical asymptote at x = 3 and a dashed horizontal asymptote at y = 2',
        vlines: [{ x: 3, label: 'x = 3', ly: -5 }], hlines: [{ y: 2, label: 'y = 2', lx: -8.6 }],
        curves: [{ f: function(x) { return (2 * x + 5) / (x - 3); }, from: -9, to: 15, label: 'y = f(x)', lx: 8.2, ly: 6.4 }] },
    p6: { xmin: -4, xmax: 8.5, ymin: -7, ymax: 5, w: 330, h: 308, grid: { step: 1, label: 2, nudge: { '2': -9 } }, alt: 'the graph of a rational function on a grid, with a dashed vertical asymptote at x = 2 and a dashed horizontal asymptote at y = -1; the graph passes through (6, 0), (3, 3) and (1, -5)',
        vlines: [{ x: 2 }], hlines: [{ y: -1 }],
        curves: [{ f: function(x) { return (6 - x) / (x - 2); }, from: -4, to: 8.5 }],
        points: [{ x: 6, y: 0 }, { x: 3, y: 3 }, { x: 1, y: -5 }] }
};
function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }'''
N_FIGS = 3

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules is simple: <strong>remove the root or the fraction, solve the simpler equation, then check each result in the original equation.</strong> '
              r'Squaring both sides removes a square root. Multiplying by the common denominator removes a fraction. '
              r'Each of these moves can add a result that the original equation does not have, so the check is part of the method. '
              r'The last two steps cover asymptotes and consecutive integers, which come up less often.')
TAB3_TOOLBAR = ('There is no time limit here. Type each answer as a number. Negative answers need the minus sign. '
                'Sections A to C use the starred rules, and sections D and E cover the unstarred ones. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Ten SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. One includes a graph. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: is the variable under a root, in a denominator, or in a list of evenly spaced integers? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it, and <em>Load into Desmos</em> places a question&#39;s two sides in the graph when it has them. '
              r'Use Desmos when it helps: graphing both sides of an equation shows each solution as a crossing. '
              r'For adding fractions and for consecutive integers, working by hand is usually quicker.')
TAB5_INTRO = (r'These five questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (two radicals, a denominator that factors, constants found from two asymptotes, a median that is not in the list, '
              r'an equation with no solution). '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the ones marked <em>extra</em> lean on the unstarred rules.')
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time a radical or rational equation shows up. Make it an if-then. '
                   r'(Shape: “When I square both sides of an equation, I ______ before I enter an answer.”)')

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
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Radical and Rational Equations</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Radical and Rational Equations</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; RADICAL AND RATIONAL EQUATIONS')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Radical and Rational Equations')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Equation Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Radical and rational rules</h2>')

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
        '<p style="font-size:14px; margin-top:10px;">The squared equation in Rule 1 is usually a quadratic. For factoring and the quadratic formula, see <a href="' + QUAD_URL + '" ' + A_STYLE + '>Quadratics &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For domains and the values where a function is undefined, see <a href="' + FUNC_URL + '" ' + A_STYLE + '>Functions &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For calculator practice, including solving an equation by graphing both sides, see <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a> and <a href="' + DESMOS2_URL + '" ' + A_STYLE + '>SAT Desmos 2: Next Steps &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Ready for the next topic? Continue the series with <a href="' + NEXT_URL + '" ' + A_STYLE + '>' + NEXT_TITLE + ' &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)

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
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS + '\n' + DZ_BADGE_CSS)

    # --- Skill Practice items can carry a figure; it sits between the question and the answer row
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report (practice, challenge and any Skill Practice rep that has one)
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, ": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '')).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- misc: storage key, last-starred-step hint, step count
    html = html.replace('sat-linear-sheet:rule', 'sat-radical-rational-sheet:rule')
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
TAG_SOURCE = 'sat-math-radical-and-rational-equations'
TAG_TITLE = 'SAT Math 20: Radical and Rational Equations'
TAG_DIFFICULTY = {
    'medium': 'Q2 Q4 F5 F6 F8 F10 F11 F12 F15 F17 F20 F21 F24 F26 F27',
}
_CANCEL = 'procedure.terms-cancelled'
_KEEP = 'solutions.extraneous-kept'
_EXCL = 'solutions.excluded-value-kept'
_SPACE = 'setup.consecutive-spacing'
TAGS = {
    'Q1': 'radical-equation-isolate-square',
    'Q2': 'rational-simplify',
    'Q3': 'rational-equation-clear-denominators',
    'Q4': 'rational-excluded-values',
    'Q5': 'consecutive-integers',
    'F1': 'radical-equation-isolate-square',
    'F2': 'radical-equation-isolate-square',
    'F3': 'radical-equation-isolate-square',
    'F4': ('radical-equation-extraneous', {'B': ('solutions.impossible-equation-solved', 'Squared and kept x = 17. A square root cannot equal -4.'),
            'C': ('solutions', 'Thought squaring gives two answers here.'),
            'D': ('concept', 'Thought the equation is true for every x.')}),
    'F5': 'radical-equation-isolate-square',
    'F6': 'radical-equation-extraneous',
    'F7': 'rational-add-subtract',
    'F8': 'rational-add-subtract',
    'F9': 'rational-simplify',
    'F10': 'rational-simplify',
    'F11': ('rational-simplify', {'A': (_CANCEL, 'Cancelled the x terms, then divided 10 by 2.'),
            'C': (_CANCEL, 'Divided each number by 2, as if 2 were a factor of the whole top and bottom.'),
            'D': (_CANCEL, 'Divided 10 by 2 and dropped the bottom.')}),
    'F12': 'rational-simplify',
    'F13': 'rational-equation-clear-denominators',
    'F14': 'rational-equation-clear-denominators',
    'F15': 'rational-equation-cross-multiply',
    'F16': 'rational-equation-clear-denominators',
    'F17': ('rational-excluded-values', {'A': ('misread.missed-condition', 'Found only one of the two excluded values.'),
            'B': ('misread.missed-condition', 'Found only one of the two excluded values.'),
            'D': ('signs.read-off-form', 'Took the numbers with the signs written in x - 8 and x + 5.')}),
    'F18': 'rational-equation-clear-denominators',
    'F19': 'rational-function-asymptotes',
    'F20': 'rational-function-asymptotes',
    'F21': ('rational-function-asymptotes', {'A': ('concept', 'Called a factor that cancels a vertical asymptote. It leaves a hole.'),
            'C': ('concept', 'Took the zero of the cancelled factor as an x-intercept.'),
            'D': ('concept', 'Took x = 1 as a y-intercept. A y-intercept is at x = 0.')}),
    'F22': 'rational-function-asymptotes',
    'F23': 'consecutive-integers',
    'F24': 'consecutive-integers',
    'F25': 'consecutive-integers',
    'F26': 'consecutive-integers',
    'F27': 'consecutive-integers',
    'F28': 'consecutive-integers',
    'P1': ('radical-equation-extraneous', {'A': (_KEEP, 'Kept 0, which does not check, and dropped 7.'),
            'C': (_KEEP, 'Kept both results of the squared equation.'),
            'D': ('solutions', 'Rejected 7 as well, which does check.')}),
    'P2': 'rational-equation-cross-multiply',
    'P3': ('rational-add-subtract', {'A': ('procedure.fractions-added-across', 'Added the tops and added the bottoms.'),
            'C': ('procedure.denominators-changed-only', 'Built the common denominator but left the tops as they were.'),
            'D': ('signs.product-sign', 'Wrote +4 where 2(-2) gives -4.')}),
    'P4': 'consecutive-integers',
    'P5': 'radical-equation-isolate-square',
    'P6': ('rational-function-asymptotes', {'A': ('signs', 'Signs give a zero at -6 and a horizontal asymptote at y = 1.'),
            'C': ('signs.read-off-form', 'Vertical asymptote at x = -2: took the sign as written in x + 2.'),
            'D': ('concept', 'Switched the top and the bottom, which moves the vertical asymptote to x = 6.')}),
    'P7': 'rational-equation-clear-denominators',
    'P8': ('rational-equation-extraneous', {'B': (_EXCL, 'Kept x = 3, where both fractions divide by 0.'),
            'C': (_EXCL, 'Kept x = 3, where both fractions divide by 0.'),
            'D': ('solutions', 'Rejected -2 as well, which does check.')}),
    'P9': 'radical-equation-isolate-square',
    'P10': ('consecutive-integers', {'A': (_SPACE, 'Counted up by 1 where the spacing is 2.'),
            'B': (_SPACE, 'An odd number cannot be in a list of even integers.'),
            'D': (_SPACE, 'An odd number cannot be in a list of even integers.')}),
    'C1': 'radical-equation-isolate-square',
    'C2': 'rational-equation-extraneous',
    'C3': 'rational-function-asymptotes',
    'C4': 'consecutive-integers',
    'C5': 'rational-equation-extraneous',
    'X1': ('radical-equation-extraneous', {'A': (_KEEP, 'Kept -2, which does not check, and dropped 3.'),
            'C': (_KEEP, 'Kept both results of the squared equation.'),
            'D': ('solutions', 'Rejected 3 as well, which does check.')}),
    'X2': ('rational-equation-cross-multiply', {'B': ('unclassified', 'No common path to -3 found.'),
            'C': ('signs', 'Lost a negative sign while solving.'),
            'D': ('signs', 'Lost the negative sign at the last step.')}),
    'X3': ('consecutive-integers', {'A': ('setup.added-for-multiplied', 'Added the median and the count.'),
            'B': ('procedure', 'Halved the product of the median and the count.'),
            'D': ('unclassified', 'No common path to 588 found.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
