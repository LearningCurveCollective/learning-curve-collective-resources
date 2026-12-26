#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-9-Polynomials-and-Factoring.html from the linear-equations sheet's
shell. Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the
content swaps. This sheet covers factoring in order (common factor, then a pattern), a pattern inside
a bigger expression, identical equations (true for every x), the factor theorem, zeros and factors and
x-intercepts, and the remainder theorem (unstarred). All questions use original numbers.

Source: Tips 16, 18, 22 and 23 of the prep book Torin assigns (question types only, new numbers).
Quadratics (Rule 2) and Functions (Rule 4) introduce factoring and identities; this sheet goes
further with higher powers, products and unknown constants, and links back to both.

It was copied from build_exponents.py (the voice pass, figures carried into the tutor report, the
curve and grid extensions for coordinate graphs). Every figure here is a coordinate graph.
Answer key: verify_polynomials.py (same folder) recomputes every answer."""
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
OUT = ROOT + '/test-prep/sat/SAT-Math-9-Polynomials-and-Factoring.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
QUAD_URL = SITE + 'test-prep/sat/SAT-Math-2-Quadratics.html'
FUNC_URL = SITE + 'test-prep/sat/SAT-Math-3-Functions.html'
PREV_URL = SITE + 'test-prep/sat/SAT-Math-11-Inequalities-and-Absolute-Value.html'    # previous and next in the work-through order; file names keep their old numbers
PREV_TITLE = 'Inequalities and Absolute Value'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-16-Center-Spread-and-Data-Displays.html'
NEXT_TITLE = 'Center, Spread and Data Displays'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
FACTORING_URL = SITE + 'algebra/factoring-worksheet.html'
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


def rule(n, name, ess, body):
    tag = (STAR if ess else '') + 'Rule ' + str(n)
    return ('<div class="ref-rule' + (' ess' if ess else '') + '"><div class="ref-rule-line"><span class="rtag">' + tag +
            '</span><span class="rname">' + name + '</span></div>\n' + body.strip('\n') + '\n</div>\n')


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


def table(head, rows):
    """A `cases` table: the first cell of each row is the bold name cell."""
    return ('<div class="tbl-wrap"><table class="cases"><thead><tr>' + ''.join('<th>' + h + '</th>' for h in head) + '</tr></thead><tbody>\n' +
            ''.join('<tr><td class="fname">' + r[0] + '</td>' + ''.join('<td>' + c + '</td>' for c in r[1:]) + '</tr>\n' for r in rows) +
            '</tbody></table></div>\n')


def vtab(xname, xs, yname, ys):
    """A small table of values, the way the SAT prints one inside a question."""
    return ("<table class='vtab'><tr><th>" + xname + "</th>" + ''.join('<td>' + v + '</td>' for v in xs) + "</tr><tr><th>" + yname + "</th>" +
            ''.join('<td>' + v + '</td>' for v in ys) + "</tr></table>")

# ---------------------------------------------------------------- TAB 1: RULES
QUAD_LINK = '<a href="' + QUAD_URL + '" ' + A_STYLE + '>Quadratics</a>'
FUNC_LINK = '<a href="' + FUNC_URL + '" ' + A_STYLE + '>Functions</a>'
FACT_LINK = '<a href="' + FACTORING_URL + '" ' + A_STYLE + '>Factoring worksheet</a>'

RULES = ''.join([
    r'''
<p class="ref-intro">A polynomial can be written as a sum of terms or as a product of factors. The sum shows the coefficients and the constant term. The product shows the zeros. Most questions on this sheet ask you to move from one form to the other, or to compare two forms of the same polynomial. Rules 1 and 2 cover factoring. Rule 3 covers equations that are true for every value of $x$. Rules 4 and 5 connect factors, zeros and graphs, and Rule 6 adds the remainder theorem, which comes up less often. Different forms reveal different information, so notice what you have been given before you start the algebra. As you practice, start by identifying the question type. Then decide whether Desmos or algebra makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span></div>
''',
    rule(1, 'Factor in order: common factor, then a pattern', True,
         lead(r'Factoring writes a sum as a product. Work in the same order each time. First pull out the greatest common factor. Then look for a pattern in what is left. Stop when no factor can be factored again, and multiply your answer back out to check it.') +
         fbox(frow('greatest common factor', r'$6x^3 - 15x^2 = 3x^2(2x - 5)$ &nbsp; (the largest number and the highest power of $x$ that divide each term)'),
              frow('difference of squares', r'$a^2 - b^2 = (a + b)(a - b)$'),
              frow('perfect squares', r'$a^2 + 2ab + b^2 = (a + b)^2$ &nbsp; and &nbsp; $a^2 - 2ab + b^2 = (a - b)^2$'),
              frow('trinomial', r'$x^2 + bx + c = (x + p)(x + q)$, where $p + q = b$ and $pq = c$'),
              frow('leading coefficient', r'for $ax^2 + bx + c$, find two numbers with product $ac$ and sum $b$. Split the middle term with them, then group'),
              frow('four terms', r'group in pairs: $x^3 + 2x^2 + 5x + 10$ becomes $x^2(x + 2) + 5(x + 2)$, which is $(x^2 + 5)(x + 2)$')) +
         ex('A', r'$5x^3 - 45x = 5x(x^2 - 9)$, which factors as $5x(x + 3)(x - 3)$. The common factor comes out first, and a difference of squares is left.') +
         ex('B', r'$3x^2 - 30x + 75$ becomes $3(x^2 - 10x + 25)$, which factors as $3(x - 5)^2$. After the $3$ comes out, the trinomial is a perfect square.') +
         ex('C', r'$2x^3 + 18x^2 + 36x$ becomes $2x(x^2 + 9x + 18)$, which factors as $2x(x + 3)(x + 6)$. The numbers $3$ and $6$ add to $9$ and multiply to $18$.') +
         ex('D', r'$4x^2 + 4x - 15$: the product $ac$ is $-60$ and the sum is $4$, so use $10$ and $-6$. Then $4x^2 + 10x - 6x - 15$ becomes $2x(2x + 5) - 3(2x + 5)$, which is $(2x - 3)(2x + 5)$.') +
         note(r'A sum of two squares, such as $x^2 + 25$, does not factor with real numbers. Rule 2 of ' + QUAD_LINK + r' uses these patterns to solve equations. Want deeper reps on the patterns? The ' + FACT_LINK + r' has practice on each one.')),
    rule(2, 'A pattern inside a bigger expression', True,
         lead(r'Harder questions place a familiar pattern inside a larger expression. Treat a whole piece, such as $x^2$ or $(x + 1)$, as one letter. Factor with that letter, then put the piece back. When a question gives you the value of an expression, look for that expression inside the one it asks about.') +
         fbox(frow('squares in disguise', r'$x^4 = \left(x^2\right)^2$, &nbsp; $9x^2 = (3x)^2$, &nbsp; $\dfrac{4}{n^2} = \left(\dfrac{2}{n}\right)^2$'),
              frow('difference of squares, twice', r'$x^4 - 81 = (x^2 + 9)(x^2 - 9)$, which factors as $(x^2 + 9)(x + 3)(x - 3)$'),
              frow('quadratic in form', r'$x^4 - 10x^2 + 9$: let $u = x^2$. Then $u^2 - 10u + 9 = (u - 1)(u - 9)$, which is $(x^2 - 1)(x^2 - 9)$'),
              frow('a product you already know', r'$x^2 - y^2 = (x + y)(x - y)$: if you know two of these three values, you can find the third'),
              frow('two squares, $4ab$ apart', r'$(a + b)^2 - (a - b)^2 = 4ab$')) +
         ex('A', r'If $x^2 - y^2 = 56$ and $x - y = 4$, then $(x + y)(4) = 56$, so $x + y = 14$. There is no need to find $x$ or $y$.') +
         ex('B', r'If $(x - 4)(x + 4) = k$, then $(5x - 20)(x + 4)$ becomes $5(x - 4)(x + 4)$, which is $5k$. The new expression contains the one you know.') +
         ex('C', r'Expand $\left(n + \dfrac{2}{n}\right)^2 - 8$. It becomes $n^2 + 4 + \dfrac{4}{n^2} - 8$, which is $n^2 - 4 + \dfrac{4}{n^2}$. That is the square $\left(n - \dfrac{2}{n}\right)^2$. Here $a = n$ and $b = \dfrac{2}{n}$, so $4ab = 8$.') +
         ex('D', r'$x^2 - y^2 = 45$ with positive integers $x$ and $y$: $(x - y)(x + y) = 45$. In each factor pair, $x - y$ is the smaller number and $x + y$ is the larger one. The pairs $1 \cdot 45$, $3 \cdot 15$ and $5 \cdot 9$ give $(x, y) = (23, 22)$, $(9, 6)$ and $(7, 2)$.') +
         note(r'After you factor with a helper letter, put the original piece back and keep factoring if you can. In the third row above, $(x^2 - 1)(x^2 - 9)$ becomes $(x + 1)(x - 1)(x + 3)(x - 3)$.')),
    rule(3, 'Identical equations: true for every $x$', True,
         lead(r'Most equations are true for one or two values of $x$. An identical equation, also called an identity, is true for every value of $x$, because its two sides are the same polynomial written in two ways. So the coefficients match: the $x^2$ terms, the $x$ terms and the constants. Each match is a small equation in the unknown constants.') +
         fbox(frow('how the question says it', r'“true for all values of $x$” &nbsp;·&nbsp; “for every $x$” &nbsp;·&nbsp; “has infinitely many solutions”'),
              frow('the method', r'expand each side, collect like terms, and match the coefficients one power at a time'),
              frow('the zero polynomial', r'$ax^2 + bx + c = 0$ for all $x$ &nbsp;means&nbsp; $a = 0$, $b = 0$ and $c = 0$'),
              frow('a second route', r'an identity stays true for any value you choose, so substitute an easy value of $x$: $0$, $1$, or a value that makes a factor equal $0$'),
              frow('variables and constants', r'$x$ is the variable: it can be any number. Letters such as $a$, $b$ and $k$ are constants: each has one value, and that value is what you solve for')) +
         ex('A', r'$(3x + 2)(x - 5) = ax^2 + bx + c$ for all $x$. Expand the left side: $3x^2 - 13x - 10$. So $a = 3$, $b = -13$ and $c = -10$.') +
         ex('B', r'$(2x + p)(x + 3) = 2x^2 + 11x + q$ for all $x$. Expand the left side: $2x^2 + (6 + p)x + 3p$. The $x$ terms give $6 + p = 11$, so $p = 5$. The constants give $q = 3p = 15$.') +
         ex('C', r'$(c - 7)x = 0$ for all $x$. The coefficient of $x$ has to be $0$, so $c = 7$. Solving for $x$ would give only $x = 0$, which is one value and not all of them.') +
         ex('D', r'The second route on Example B: at $x = -3$ the left side is $0$, so $2(9) + 11(-3) + q = 0$ and $q = 15$. At $x = 0$ the equation reads $3p = q$, so $p = 5$.') +
         note(r'Rule 4 of ' + FUNC_LINK + r' introduces identities with linear expressions. This rule extends the idea to products and higher powers.')),
    rule(4, 'The factor theorem', True,
         lead(r'Suppose $(x - a)$ is a factor of a polynomial $f(x)$. Then $f(x) = (x - a) \cdot Q(x)$ for some polynomial $Q(x)$, and that is an identical equation. It is true for every $x$, including $x = a$, where the right side is $0$. So $f(a) = 0$. The reverse is also true: if $f(a) = 0$, then $(x - a)$ is a factor.') +
         fbox(frow('the factor theorem', r'$(x - a)$ is a factor of $f(x)$ &nbsp;exactly when&nbsp; $f(a) = 0$'),
              frow('three ways to say it', r'$(x - a)$ is a factor of $f(x)$ &nbsp;·&nbsp; $f(x)$ is divisible by $(x - a)$ &nbsp;·&nbsp; $a$ is a zero, or root, of $f$'),
              frow('watch the sign', r'the factor $(x + 4)$ is $(x - (-4))$, so it goes with $f(-4) = 0$'),
              frow('a factor such as $(2x - 3)$', r'set the factor equal to $0$: the zero is $x = \dfrac{3}{2}$, so $f\left(\dfrac{3}{2}\right) = 0$'),
              frow('a constant to find', r'substitute the zero, set the result equal to $0$, and solve. One known factor gives one equation, so it finds one unknown constant. Two unknown constants need two factors')) +
         ex('A', r'Is $(x - 2)$ a factor of $f(x) = x^3 - 5x + 2$? Test $x = 2$: $f(2) = 8 - 10 + 2 = 0$. Yes, it is.') +
         ex('B', r'$(x + 2)$ is a factor of $x^3 + 3x^2 + k$. Substitute $x = -2$: $-8 + 12 + k = 0$, so $k = -4$.') +
         ex('C', r'$h(x) = 2x^2 + kx - 15$ has a factor of $(x - 3)$. Then $h(3) = 18 + 3k - 15 = 0$, so $k = -1$. Check: $2x^2 - x - 15 = (x - 3)(2x + 5)$.') +
         ex('D', r'$q(x) = 2x^2 + ax + b$ is divisible by $(x - 1)(x + 4)$. Two factors give two equations: $q(1) = 2 + a + b = 0$ and $q(-4) = 32 - 4a + b = 0$. Subtract the second from the first: $-30 + 5a = 0$, so $a = 6$ and $b = -8$. Check: $2(x - 1)(x + 4) = 2x^2 + 6x - 8$.') +
         note(r'$f(a) = 0$ is a statement about one input. It does not say that the constant term is $0$, and it does not say that $f(0) = a$.')),
    rule(5, 'Zeros, factors and $x$-intercepts', True,
         lead(r'A polynomial in factored form shows its zeros: set each factor equal to $0$. On a graph, each real zero is an $x$-intercept. So you can read the factors from a graph, or find the intercepts from the factors. The factors alone do not fix the number in front, so use one more point, often the $y$-intercept, to find it.') +
         '<div class="fig-row">' + figslot('r_cubic').strip() + figslot('r_touch').strip() + '</div>\n' +
         fbox(frow('factored form', r'$a(x - r_1)(x - r_2)(x - r_3)$ has zeros $r_1$, $r_2$ and $r_3$'),
              frow('from a graph', r'an $x$-intercept at $(r, 0)$ means that $(x - r)$ is a factor'),
              frow('the $y$-intercept', r'$f(0)$: substitute $0$ into each factor and multiply'),
              frow('the number in front', r'substitute one more known point and solve for $a$'),
              frow('a repeated factor', r'$(x - r)^2$ gives one zero, and the graph touches the $x$-axis at $(r, 0)$ without crossing it'),
              frow('how many zeros', r'a polynomial of degree $n$ has at most $n$ zeros')) +
         ex('A', r'$f(x) = (x + 2)(x - 1)(x - 3)$ has zeros $-2$, $1$ and $3$, the three $x$-intercepts in the first graph. Its $y$-intercept is $f(0) = (2)(-1)(-3) = 6$.') +
         ex('B', r'$g(x) = (x + 1)(x - 2)^2$ has two zeros, $-1$ and $2$. In the second graph, the curve crosses the $x$-axis at $-1$ and touches it at $2$.') +
         ex('C', r'$h(x) = x(2x - 5)(x + 4)$ has zeros $0$, $\dfrac{5}{2}$ and $-4$. Each one comes from setting a factor equal to $0$.') +
         ex('D', r'A cubic polynomial has zeros $-1$, $2$ and $4$, and its graph passes through $(0, 24)$. Write $f(x) = a(x + 1)(x - 2)(x - 4)$. Then $f(0) = a(1)(-2)(-4) = 8a = 24$, so $a = 3$.') +
         ex('E', r'$p(x) = x^3 - 4x^2 - 5x$ is not factored yet. Take out the $x$: $x(x^2 - 4x - 5)$, which factors as $x(x - 5)(x + 1)$. The zeros are $0$, $5$ and $-1$.') +
         note(r'Desmos can show the zeros of a polynomial: graph $y = f(x)$ and click the $x$-intercepts. That is a quick way to check a factored form. A question with an unknown constant still needs the substitution from Rule 4.')),
    rule(6, 'The remainder theorem', False,
         lead(r'When $(x - a)$ is not a factor of $f(x)$, the division leaves a remainder. Write the division as an identical equation: $f(x) = (x - a) \cdot Q(x) + R$, where $Q(x)$ is the quotient and the remainder $R$ is a number. Substitute $x = a$. The first part becomes $0$, so $f(a) = R$. The factor theorem is the case $R = 0$.') +
         fbox(frow('the remainder theorem', r'when $f(x)$ is divided by $(x - a)$, the remainder is $f(a)$'),
              frow('with whole numbers', r'$17 = 5 \cdot 3 + 2$: dividing $17$ by $5$ gives a quotient of $3$ and a remainder of $2$. Polynomials work the same way'),
              frow('reading a statement', r'$f(3) = 7$ &nbsp;means&nbsp; the remainder is $7$ when $f(x)$ is divided by $(x - 3)$'),
              frow('watch the sign', r'$f(-4) = -1$ &nbsp;means&nbsp; the remainder is $-1$ when $f(x)$ is divided by $(x + 4)$'),
              frow('as a fraction', r'$\dfrac{f(x)}{x - a} = Q(x) + \dfrac{R}{x - a}$')) +
         ex('A', r'The remainder when $f(x) = x^3 - 2x^2 + 4x - 1$ is divided by $(x - 2)$ is $f(2) = 8 - 8 + 8 - 1 = 7$. No long division is needed.') +
         ex('B', r'$f(x) = x^2 + 5x + k$ leaves a remainder of $20$ when it is divided by $(x - 2)$. Then $f(2) = 4 + 10 + k = 20$, so $k = 6$.') +
         ex('C', r'$\dfrac{x^2 + 3x + 5}{x + 1}$: the remainder is $f(-1) = 1 - 3 + 5 = 3$, and $x^2 + 3x + 5 = (x + 1)(x + 2) + 3$. So the fraction equals $x + 2 + \dfrac{3}{x + 1}$.') +
         note(r'This rule comes up less often than the factor theorem. When it does, the question usually gives the remainder in words, and the work is one substitution.')),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'stopping before the factoring is complete', r'$2x^2 - 72 = 2(x^2 - 36)$ is not finished, because $x^2 - 36$ factors again: $2(x + 6)(x - 6)$. Look at each factor once more before you stop.'),
    mistake(2, 'factoring a sum of squares', r'$x^2 + 16$ is not $(x + 4)^2$, because $(x + 4)^2 = x^2 + 8x + 16$. It is not $(x + 4)(x - 4)$ either, because that product is $x^2 - 16$.'),
    mistake(3, 'leaving out the middle term of a square', r'$(x - 7)^2 = x^2 - 14x + 49$, not $x^2 + 49$ and not $x^2 - 49$. Write the square as $(x - 7)(x - 7)$ and multiply.'),
    mistake(4, 'solving an identical equation for $x$', r'“True for all values of $x$” means that $x$ is not the unknown. The constants are. Match the coefficients instead of isolating $x$.'),
    mistake(5, 'matching only one coefficient', r'In $(x + 3)(x + c) = x^2 + 8x + 15$, the constants give $3c = 15$, so $c = 5$. Then check the $x$ terms: $c + 3 = 8$. Each power of $x$ has to agree.'),
    mistake(6, 'reading a zero with the sign as written', r'The factor $(x + 6)$ gives the zero $-6$, not $6$. The factor $(3x - 2)$ gives $\dfrac{2}{3}$: set $3x - 2 = 0$ and solve.'),
    mistake(7, 'substituting the number without changing its sign', r'To test whether $(x + 2)$ is a factor, or to find the remainder after dividing by $(x + 2)$, evaluate $f(-2)$, not $f(2)$.'),
    mistake(8, 'forgetting the number in front', r'The zeros $1$ and $5$ fit $(x - 1)(x - 5)$, and they also fit $3(x - 1)(x - 5)$. When the question gives another point, use it to find the number in front.'),
    mistake(9, 'answering with the helper letter', r'After the substitution $u = x^2$, a result such as $u = 9$ is not the answer yet. Put $x^2$ back: $x^2 = 9$, so $x = 3$ or $x = -3$.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Factor in order: common factor, then a pattern",
  "rule": r"greatest common factor first &nbsp;·&nbsp; then a pattern &nbsp;·&nbsp; stop when no factor can be factored again",
  "say": r"Look at all the terms before you choose a pattern. If they share a number or a power of $x$, take it out first. The expression that is left is smaller, and its pattern is easier to see.",
  "prob": r"Factor $3x^3 - 6x^2 - 72x$ completely.",
  "sol": r"<strong>Given:</strong> three terms that share a factor of $3x$.<br><strong>Step 1: the common factor.</strong> $3x^3 - 6x^2 - 72x$ becomes $3x(x^2 - 2x - 24)$.<br><strong>Step 2: the trinomial.</strong> Two numbers that add to $-2$ and multiply to $-24$ are $-6$ and $4$, so $x^2 - 2x - 24 = (x - 6)(x + 4)$.<br><strong>Answer:</strong> $3x(x - 6)(x + 4)$.<br><strong>Check:</strong> try $x = 1$. The original is $3 - 6 - 72 = -75$, and $3(1)(-5)(5) = -75$. ✓",
  "trap": r"Stopping at $3x(x^2 - 2x - 24)$, or taking out only the $3$. Completely factored means that no factor can be factored again.",
  "micro": {"q": r"$7x^2 - 28 = 7(x + c)(x - c)$, where $c$ is positive. Then $c =$", "accept": ["2"],
            "exp": r"$7x^2 - 28 = 7(x^2 - 4)$, which factors as $7(x + 2)(x - 2)$."}},
 {"ess": True, "name": "Rule 2: A pattern inside a bigger expression",
  "rule": r"treat a piece as one letter &nbsp;·&nbsp; $x^2 - y^2 = (x + y)(x - y)$ &nbsp;·&nbsp; look for the expression you already know",
  "say": r"Before you solve for each variable, check whether the expressions in the question are pieces of one pattern. Write the pattern, substitute the values you know, and find the piece that is missing.",
  "prob": r"If $x^2 - y^2 = 91$ and $x + y = 13$, what is the value of $x$?",
  "sol": r"<strong>Given:</strong> $x^2 - y^2 = 91$ and $x + y = 13$.<br><strong>Step 1: the pattern.</strong> $x^2 - y^2 = (x + y)(x - y)$, so $13(x - y) = 91$.<br><strong>Step 2: the missing piece.</strong> $x - y = 7$.<br><strong>Step 3: solve for $x$.</strong> Add the two equations: $(x + y) + (x - y) = 13 + 7$, so $2x = 20$ and $x = 10$.<br><strong>Check:</strong> $y = 3$, and $10^2 - 3^2 = 100 - 9 = 91$. ✓",
  "trap": r"Answering $7$. That is the value of $x - y$, and the question asks for $x$. Reread the question before you enter an answer.",
  "micro": {"q": r"$x^4 - 625$ factors as $(x^2 + 25)(x + c)(x - c)$, where $c$ is positive. Then $c =$", "accept": ["5"],
            "exp": r"$x^4 - 625 = (x^2 + 25)(x^2 - 25)$, and $x^2 - 25 = (x + 5)(x - 5)$."}},
 {"ess": True, "name": "Rule 3: Identical equations: true for every $x$",
  "rule": r"true for all $x$ &nbsp;·&nbsp; expand, collect, then match the coefficients one power at a time",
  "say": r"Expand the factored side and write it in order: the $x^2$ term, the $x$ term, the constant. Then compare it with the other side one power at a time. Start with the matches that contain one unknown each.",
  "prob": r"In the equation $(ax + 3)(2x - b) = 8x^2 + cx - 15$, $a$, $b$ and $c$ are constants. If the equation is true for all values of $x$, what is the value of $c$?",
  "sol": r"<strong>Given:</strong> an equation that is true for all $x$, with constants $a$, $b$ and $c$.<br><strong>Step 1: expand.</strong> $(ax + 3)(2x - b)$ becomes $2ax^2 + (6 - ab)x - 3b$.<br><strong>Step 2: the $x^2$ terms.</strong> $2a = 8$, so $a = 4$.<br><strong>Step 3: the constants.</strong> $-3b = -15$, so $b = 5$.<br><strong>Step 4: the $x$ terms.</strong> $c = 6 - ab = 6 - 20 = -14$.<br><strong>Check:</strong> $(4x + 3)(2x - 5)$ becomes $8x^2 - 20x + 6x - 15$, which is $8x^2 - 14x - 15$. ✓",
  "trap": r"Building $c$ from one product only, such as $-ab = -20$. The $x$ term collects two products: $ax \cdot (-b)$ and $3 \cdot 2x$.",
  "micro": {"q": r"$(x + 9)(x - 4) = x^2 + bx - 36$ for all values of $x$. Then $b =$", "accept": ["5"],
            "exp": r"$(x + 9)(x - 4)$ becomes $x^2 - 4x + 9x - 36$, which is $x^2 + 5x - 36$. So $b = 5$."}},
 {"ess": True, "name": "Rule 4: The factor theorem",
  "rule": r"$(x - a)$ is a factor of $f(x)$ exactly when $f(a) = 0$",
  "say": r"Find the value of $x$ that makes the factor equal $0$. Substitute it into the polynomial, set the result equal to $0$, and solve for the constant.",
  "prob": r"The polynomial $p(x) = 2x^3 - 3x^2 + kx + 6$ has $(x - 2)$ as a factor, where $k$ is a constant. What is the value of $k$?",
  "sol": r"<strong>Given:</strong> $(x - 2)$ is a factor, so $p(2) = 0$.<br><strong>Step 1: substitute.</strong> $p(2) = 2(8) - 3(4) + 2k + 6$, which is $10 + 2k$.<br><strong>Step 2: set the result equal to $0$.</strong> $10 + 2k = 0$, so $k = -5$.<br><strong>Check:</strong> with $k = -5$, $p(2) = 16 - 12 - 10 + 6 = 0$. ✓",
  "trap": r"Substituting $x = -2$. The factor $(x - 2)$ equals $0$ when $x = 2$, so the value to use is $2$.",
  "micro": {"q": r"If $(x + 1)$ is a factor of $x^3 + 4x^2 + c$, then $c =$", "accept": ["-3"],
            "exp": r"Substitute $x = -1$: $-1 + 4 + c = 0$, so $c = -3$."}},
 {"ess": True, "name": "Rule 5: Zeros, factors and $x$-intercepts", "fig": "s5",
  "rule": r"an $x$-intercept at $(r, 0)$ means $(x - r)$ is a factor &nbsp;·&nbsp; one more point gives the number in front",
  "say": r"Turn each $x$-intercept into a factor, and write the polynomial with an unknown number $a$ in front. Then substitute one more point from the graph to find $a$.",
  "prob": r"The graph of $y = f(x)$ is shown above, where $f$ is a polynomial of degree $3$. The graph has $x$-intercepts at $-3$, $1$ and $2$, and its $y$-intercept is $(0, 12)$. Write $f(x)$ in factored form. What is the value of $f(3)$?",
  "sol": r"<strong>Given:</strong> zeros of $-3$, $1$ and $2$, and the point $(0, 12)$.<br><strong>Step 1: the factors.</strong> $f(x) = a(x + 3)(x - 1)(x - 2)$.<br><strong>Step 2: the number in front.</strong> $f(0) = a(3)(-1)(-2) = 6a$, and $6a = 12$, so $a = 2$.<br><strong>Step 3: evaluate.</strong> $f(3) = 2(6)(2)(1) = 24$.<br><strong>Check:</strong> $f(1) = 2(4)(0)(-1) = 0$, which matches the intercept at $1$. ✓",
  "trap": r"Leaving out the number in front. $(x + 3)(x - 1)(x - 2)$ has the right zeros, but its $y$-intercept is $6$, not $12$.",
  "micro": {"q": r"A polynomial has the factor $(2x - 7)$. The zero that comes from this factor is $x =$", "accept": ["7/2", "3.5"],
            "exp": r"Set $2x - 7 = 0$: $2x = 7$, so $x = \dfrac{7}{2}$."}},
 {"ess": False, "name": "Rule 6: The remainder theorem",
  "rule": r"when $f(x)$ is divided by $(x - a)$, the remainder is $f(a)$",
  "say": r"Translate the sentence about division into a statement about one input. A remainder of $R$ after dividing by $(x - a)$ means $f(a) = R$. Then substitute and solve.",
  "prob": r"When the polynomial $f(x) = x^3 + kx^2 - 4x + 5$ is divided by $(x + 2)$, the remainder is $17$. What is the value of the constant $k$?",
  "sol": r"<strong>Given:</strong> a remainder of $17$ after dividing by $(x + 2)$, so $f(-2) = 17$.<br><strong>Step 1: substitute.</strong> $f(-2) = -8 + 4k + 8 + 5 = 4k + 5$.<br><strong>Step 2: solve.</strong> $4k + 5 = 17$, so $4k = 12$ and $k = 3$.<br><strong>Check:</strong> with $k = 3$, $f(-2) = -8 + 12 + 8 + 5 = 17$. ✓",
  "trap": r"Setting $f(-2)$ equal to $0$. That would make $(x + 2)$ a factor. A remainder of $17$ means $f(-2) = 17$.",
  "micro": {"q": r"The remainder when $x^2 - 6x + 10$ is divided by $(x - 4)$ is", "accept": ["2"],
            "exp": r"Substitute $x = 4$: $16 - 24 + 10 = 2$."}},
]
LAST_STARRED_STEP_INDEX = 4  # 0-based index of the last starred step (Rule 5)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
ALL_X = " for all values of $x$"
FLUENCY = [
 {"sec": "A. Factor in order", "items": [
   {"q": r"$4x^3 + 12x^2 = 4x^2(x + c)$. Then $c =$", "accept": ["3"], "exp": r"Each term contains $4x^2$: $4x^3 = 4x^2 \cdot x$ and $12x^2 = 4x^2 \cdot 3$."},
   {"q": r"$x^2 - 64 = (x + c)(x - c)$, where $c$ is positive. Then $c =$", "accept": ["8"], "exp": r"A difference of squares: $64 = 8^2$."},
   {"q": r"$x^2 + 14x + 49 = (x + c)^2$. Then $c =$", "accept": ["7"], "exp": r"A perfect square: $49 = 7^2$ and $14 = 2 \cdot 7$."},
   {"q": r"$x^2 + 3x - 18 = (x - 3)(x + c)$. Then $c =$", "accept": ["6"], "exp": r"The numbers $-3$ and $6$ add to $3$ and multiply to $-18$."},
   {"mc": True, "q": r"Which shows $3x^2 - 48$ factored completely?", "opts": ["$3(x^2 - 16)$", "$3(x - 4)^2$", "$3(x + 4)(x - 4)$", "$(3x + 16)(x - 3)$"], "correct": 2,
    "exp": r"Take out the $3$ first: $3(x^2 - 16)$. Then $x^2 - 16$ is a difference of squares, so the complete factoring is $3(x + 4)(x - 4)$."},
   {"q": r"$6x^2 + 7x - 5 = (2x - 1)(3x + c)$. Then $c =$", "accept": ["5"], "exp": r"The constants give $(-1)(c) = -5$, so $c = 5$. Check the middle term: $10x - 3x = 7x$."},
   {"q": r"$x^3 + 4x^2 + 3x + 12 = (x^2 + 3)(x + c)$. Then $c =$", "accept": ["4"], "exp": r"Group in pairs: $x^2(x + 4) + 3(x + 4) = (x^2 + 3)(x + 4)$."},
 ]},
 {"sec": "B. A pattern inside a bigger expression", "items": [
   {"q": r"If $x + y = 11$ and $x - y = 6$, then $x^2 - y^2 =$", "accept": ["66"], "exp": r"$x^2 - y^2 = (x + y)(x - y)$, and $11 \cdot 6 = 66$."},
   {"q": r"If $x^2 - y^2 = 72$ and $x - y = 6$, then $x + y =$", "accept": ["12"], "exp": r"$(x + y)(6) = 72$, so $x + y = 12$."},
   {"q": r"$x^4 - 5x^2 + 4 = (x^2 - 1)(x^2 - c)$. Then $c =$", "accept": ["4"], "exp": r"Let $u = x^2$: $u^2 - 5u + 4 = (u - 1)(u - 4)$."},
   {"q": r"If $(x - 7)(x + 7) = m$, then $(4x - 28)(x + 7) = c \cdot m$. Then $c =$", "accept": ["4"], "exp": r"$4x - 28 = 4(x - 7)$, so the new product is $4(x - 7)(x + 7)$, which is $4m$."},
   {"q": r"$(x + 3)^2 - 25 = (x + 8)(x - c)$. Then $c =$", "accept": ["2"], "exp": r"A difference of squares with $a = x + 3$ and $b = 5$: $(x + 3 + 5)(x + 3 - 5) = (x + 8)(x - 2)$."},
   {"q": r"$(a + b)^2 - (a - b)^2 = k \cdot ab$. Then $k =$", "accept": ["4"], "exp": r"Expand both squares. The $a^2$ and $b^2$ terms cancel, and $2ab - (-2ab) = 4ab$."},
   {"q": r"$x$ and $y$ are positive integers, and $x^2 - y^2 = 13$. Then $x =$", "accept": ["7"], "exp": r"$13$ is prime, so $x - y = 1$ and $x + y = 13$. Add: $2x = 14$, so $x = 7$ and $y = 6$."},
 ]},
 {"sec": "C. Identical equations", "items": [
   {"q": r"$(x + 5)(x + 9) = x^2 + bx + 45$" + ALL_X + r". Then $b =$", "accept": ["14"], "exp": r"The $x$ terms: $9x + 5x = 14x$."},
   {"q": r"$(2x + 1)(x + 6) = 2x^2 + bx + 6$" + ALL_X + r". Then $b =$", "accept": ["13"], "exp": r"The $x$ terms: $12x + x = 13x$."},
   {"q": r"$(x - 3)(x + c) = x^2 + 4x - 21$" + ALL_X + r". Then $c =$", "accept": ["7"], "exp": r"The constants: $-3c = -21$, so $c = 7$. The $x$ terms agree: $7 - 3 = 4$."},
   {"q": r"$(a - 6)x^2 + (b + 2)x + (c - 5) = 0$" + ALL_X + r". Then $a + b + c =$", "accept": ["9"], "exp": r"Each coefficient is $0$: $a = 6$, $b = -2$ and $c = 5$. The sum is $9$."},
   {"q": r"$(k + 2)x + 4 = ax + k$" + ALL_X + r". Then $a =$", "accept": ["6"], "exp": r"The constants: $k = 4$. The $x$ terms: $a = k + 2 = 6$."},
   {"q": r"$a(x + 3) + b(x - 3) = 8x + 6$" + ALL_X + r". Then $a =$", "accept": ["5"], "exp": r"Expand: $(a + b)x + (3a - 3b)$. So $a + b = 8$ and $a - b = 2$. Add: $2a = 10$, so $a = 5$."},
   {"q": r"The equation $3(x + 4) = 3x + c$ has infinitely many solutions. Then $c =$", "accept": ["12"], "exp": r"Infinitely many solutions means the two sides are the same expression: $3x + 12 = 3x + c$."},
 ]},
 {"sec": "D. The factor theorem", "items": [
   {"q": r"$f(x) = x^3 - 6x + 4$. Then $f(2) =$", "accept": ["0"], "exp": r"$8 - 12 + 4 = 0$. So $(x - 2)$ is a factor of $f(x)$."},
   {"mc": True, "q": r"If $f(-5) = 0$ for a polynomial $f$, which of these is a factor of $f(x)$?", "opts": ["$x - 5$", "$x + 5$", "$5x$", "$x$"], "correct": 1,
    "exp": r"$f(a) = 0$ goes with the factor $(x - a)$. Here $a = -5$, so the factor is $(x + 5)$."},
   {"q": r"If $(x - 1)$ is a factor of $x^3 + kx - 7$, then $k =$", "accept": ["6"], "exp": r"Substitute $x = 1$: $1 + k - 7 = 0$, so $k = 6$."},
   {"q": r"If $x^2 + kx + 18$ is divisible by $(x - 3)$, then $k =$", "accept": ["-9"], "exp": r"Substitute $x = 3$: $9 + 3k + 18 = 0$, so $k = -9$."},
   {"q": r"If $(x + 2)$ is a factor of $x^3 + x^2 + c$, then $c =$", "accept": ["4"], "exp": r"Substitute $x = -2$: $-8 + 4 + c = 0$, so $c = 4$."},
   {"q": r"A polynomial has the factor $(3x - 4)$. The zero that comes from this factor is $x =$", "accept": ["4/3", "1.333", "1.3333"], "exp": r"Set $3x - 4 = 0$: $3x = 4$, so $x = \dfrac{4}{3}$."},
 ]},
 {"sec": "E. Zeros, factors and intercepts", "items": [
   {"q": r"The sum of the zeros of $f(x) = (x - 4)(x + 9)(x - 1)$ is", "accept": ["-4"], "exp": r"The zeros are $4$, $-9$ and $1$. Their sum is $-4$."},
   {"q": r"The $y$-intercept of the graph of $y = 2(x + 1)(x - 3)(x - 5)$ is $y =$", "accept": ["30"], "exp": r"Substitute $x = 0$: $2(1)(-3)(-5) = 30$."},
   {"q": r"The number of distinct zeros of $f(x) = x(x - 6)^2(x + 2)$ is", "accept": ["3"], "exp": r"The zeros are $0$, $6$ and $-2$. The repeated factor $(x - 6)^2$ gives one zero."},
   {"q": r"The positive zero of $f(x) = x^3 - 49x$ is $x =$", "accept": ["7"], "exp": r"$x^3 - 49x = x(x + 7)(x - 7)$. The zeros are $0$, $-7$ and $7$."},
   {"q": r"The graph of $f(x) = a(x - 2)(x - 5)$ passes through $(0, 30)$. Then $a =$", "accept": ["3"], "exp": r"$f(0) = a(-2)(-5) = 10a$. So $10a = 30$, and $a = 3$."},
 ]},
 {"sec": "F. Less common: the remainder theorem", "items": [
   {"q": r"The remainder when $x^2 + 4x + 1$ is divided by $(x - 2)$ is", "accept": ["13"], "exp": r"Substitute $x = 2$: $4 + 8 + 1 = 13$."},
   {"q": r"If $f(-1) = 9$, the remainder when $f(x)$ is divided by $(x + 1)$ is", "accept": ["9"], "exp": r"Dividing by $(x + 1)$ goes with $x = -1$, and $f(-1) = 9$."},
   {"q": r"When $x^2 + kx + 2$ is divided by $(x - 2)$, the remainder is $12$. Then $k =$", "accept": ["3"], "exp": r"Substitute $x = 2$: $4 + 2k + 2 = 12$, so $2k = 6$ and $k = 3$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"Which expression is equivalent to $2x^3 - 50x$?",
  "options": ["$2x(x - 5)^2$", "$2x(x + 5)(x - 5)$", "$2(x + 5)(x - 5)$", "$2x(x + 25)(x - 25)$"], "correct": 1,
  "sol": r"<strong>Given:</strong> two terms that share a factor of $2x$.<br><br>Take out the common factor: $2x^3 - 50x = 2x(x^2 - 25)$. The expression $x^2 - 25$ is a difference of squares, so it factors as $(x + 5)(x - 5)$. The result is $2x(x + 5)(x - 5)$.<br><strong>Check:</strong> with $x = 1$, the original is $2 - 50 = -48$, and $2(1)(6)(-4) = -48$. ✓",
  "trap": r"Choice A treats $x^2 - 25$ as a perfect square. $(x - 5)^2$ has a middle term: $x^2 - 10x + 25$. Choice D uses $25$ where the pattern needs its square root, $5$."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"If $x^2 - y^2 = 85$ and $x - y = 5$, what is the value of $x + y$?",
  "label": "$x + y =$", "accept": ["17"],
  "sol": r"<strong>Given:</strong> the value of $x^2 - y^2$ and the value of one of its factors.<br><br>$x^2 - y^2 = (x + y)(x - y)$, so $(x + y)(5) = 85$. Divide by $5$: $x + y = 17$.<br><strong>Check:</strong> $x + y = 17$ and $x - y = 5$ give $x = 11$ and $y = 6$, and $121 - 36 = 85$. ✓",
  "trap": r"Solving for $x$ and $y$ first. That works, but the question asks only for $x + y$, and the pattern gives it in one step."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"In the $xy$-plane, which point is an $x$-intercept of the graph of $y = (x - 6)(x + 2)(x - 9)$?",
  "options": ["$(-6, 0)$", "$(-2, 0)$", "$(2, 0)$", "$(0, 108)$"], "correct": 1, "desmos": ["y=(x-6)(x+2)(x-9)"],
  "sol": r"<strong>Given:</strong> a polynomial in factored form.<br><br>An $x$-intercept is a point where $y = 0$. Set each factor equal to $0$: $x = 6$, $x = -2$ or $x = 9$. Of these, only $(-2, 0)$ is among the choices.<br><strong>Check:</strong> at $x = -2$, the middle factor is $0$, so $y = 0$. ✓",
  "trap": r"Choices A and C read a zero with the sign as written. The factor $(x + 2)$ is $0$ when $x = -2$. Choice D is the $y$-intercept."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"$$(3x + 4)(x - 2) = 3x^2 + bx - 8$$ In the equation above, $b$ is a constant. If the equation is true for all values of $x$, what is the value of $b$?",
  "label": "$b =$", "accept": ["-2"],
  "sol": r"<strong>Given:</strong> an equation that is true for all values of $x$.<br><br>Expand the left side: $3x^2 - 6x + 4x - 8$, which is $3x^2 - 2x - 8$. Match the $x$ terms: $b = -2$.<br><strong>Check:</strong> the constants agree as well, with $-8$ on each side. ✓",
  "trap": r"Entering $-6$ or $4$. The $x$ term collects two products, $-6x$ and $4x$, and their sum is $-2x$."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"Which expression is equivalent to $6x^2 - 11x - 10$?",
  "options": ["$(2x + 5)(3x - 2)$", "$(6x - 5)(x + 2)$", "$(2x - 5)(3x + 2)$", "$(6x + 1)(x - 10)$"], "correct": 2, "desmos": ["y=6x^2-11x-10"],
  "sol": r"<strong>Given:</strong> a trinomial with a leading coefficient of $6$.<br><br><strong>Two numbers.</strong> The product $ac$ is $6 \cdot (-10) = -60$, and the sum is $-11$. The numbers $-15$ and $4$ work.<br><strong>Split and group.</strong> $6x^2 - 15x + 4x - 10$ becomes $3x(2x - 5) + 2(2x - 5)$, which is $(2x - 5)(3x + 2)$.<br><strong>Check:</strong> the middle term of $(2x - 5)(3x + 2)$ is $4x - 15x = -11x$. ✓",
  "trap": r"Choice A has the right first and last terms, but its middle term is $-4x + 15x = 11x$. Each choice here starts with $6x^2$ and ends with $-10$, so the middle term decides."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"If $(x - 4)$ is a factor of $x^3 - 3x^2 - kx + 8$, where $k$ is a constant, what is the value of $k$?",
  "label": "$k =$", "accept": ["6"],
  "sol": r"<strong>Given:</strong> $(x - 4)$ is a factor, so the polynomial equals $0$ at $x = 4$.<br><br>Substitute: $64 - 48 - 4k + 8 = 0$. Simplify: $24 - 4k = 0$, so $k = 6$.<br><strong>Check:</strong> with $k = 6$, the value at $x = 4$ is $64 - 48 - 24 + 8 = 0$. ✓",
  "trap": r"Substituting $x = -4$. The factor $(x - 4)$ equals $0$ at $x = 4$."},
 {"ess": True, "type": "mc", "diff": "Medium", "fig": "p7",
  "stem": r"The graph of $y = f(x)$ is shown in the $xy$-plane above, where $f$ is a polynomial function. Which of the following could define $f(x)$?",
  "options": [r"$(x - 4)(x - 1)(x + 2)$", r"$\dfrac{1}{4}(x + 4)(x + 1)(x - 2)$", r"$(x + 4)(x + 1)(x - 2)$", r"$\dfrac{1}{4}(x - 4)(x - 1)(x + 2)$"], "correct": 1,
  "sol": r"<strong>Given:</strong> a graph with $x$-intercepts at $-4$, $-1$ and $2$, and a $y$-intercept at $(0, -2)$.<br><br><strong>The factors.</strong> The zeros $-4$, $-1$ and $2$ give the factors $(x + 4)$, $(x + 1)$ and $(x - 2)$. That leaves choices B and C.<br><strong>The number in front.</strong> At $x = 0$, the product of the three factors is $(4)(1)(-2) = -8$. The graph shows $-2$, so the number in front is $\dfrac{1}{4}$.<br><strong>Check:</strong> $-8 \div 4 = -2$, the $y$-intercept on the graph. ✓",
  "trap": r"Choice C has the right zeros, but its $y$-intercept is $-8$. Choices A and D read each zero with the sign as written in the factor."},
 {"ess": False, "type": "ne", "diff": "Medium",
  "stem": r"What is the remainder when $x^3 - 4x^2 + x + 9$ is divided by $(x - 3)$?",
  "label": "Remainder $=$", "accept": ["3"],
  "sol": r"<strong>Given:</strong> a division by $(x - 3)$, so the remainder is the value of the polynomial at $x = 3$.<br><br>Substitute: $27 - 36 + 3 + 9 = 3$. The remainder is $3$.<br><strong>Check:</strong> add the terms in pairs: $(27 - 36) + (3 + 9) = -9 + 12 = 3$. ✓",
  "trap": r"Substituting $x = -3$, which gives $-57$. Dividing by $(x - 3)$ goes with $x = 3$."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"Which expression is equivalent to $x^4 - 13x^2 + 36$?",
  "options": ["$(x^2 + 4)(x^2 + 9)$", "$(x^2 - 6)^2$", "$(x - 2)^2(x - 3)^2$", "$(x + 2)(x - 2)(x + 3)(x - 3)$"], "correct": 3, "desmos": ["y=x^4-13x^2+36"],
  "sol": r"<strong>Given:</strong> a trinomial in $x^2$.<br><br><strong>A helper letter.</strong> Let $u = x^2$. Then $u^2 - 13u + 36 = (u - 4)(u - 9)$, because $-4$ and $-9$ add to $-13$ and multiply to $36$.<br><strong>Put $x^2$ back.</strong> $(x^2 - 4)(x^2 - 9)$. Each factor is a difference of squares, so the result is $(x + 2)(x - 2)(x + 3)(x - 3)$.<br><strong>Check:</strong> at $x = 2$ the original is $16 - 52 + 36 = 0$, and the factored form is $0$ as well. ✓",
  "trap": r"Choice B squares $x^2 - 6$, which gives a middle term of $-12x^2$, not $-13x^2$. Choice A has the right constant, but its middle term is $+13x^2$."},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"$$(x + k)(x - 3) = x^2 + 5x + m$$ In the equation above, $k$ and $m$ are constants. If the equation is true for all values of $x$, what is the value of $m$?",
  "label": "$m =$", "accept": ["-24"],
  "sol": r"<strong>Given:</strong> an equation that is true for all values of $x$, with two unknown constants.<br><br><strong>Expand.</strong> $(x + k)(x - 3)$ becomes $x^2 + (k - 3)x - 3k$.<br><strong>The $x$ terms.</strong> $k - 3 = 5$, so $k = 8$.<br><strong>The constants.</strong> $m = -3k = -24$.<br><strong>Check:</strong> $(x + 8)(x - 3) = x^2 + 5x - 24$. ✓",
  "trap": r"Stopping at $k = 8$. The question asks for $m$, the constant term."},
 {"ess": True, "type": "ne", "diff": "Medium-hard", "fig": "p11",
  "stem": r"The graph of $y = f(x)$ is shown in the $xy$-plane above, where $f(x) = a(x - p)(x - q)(x - r)$ and $a$, $p$, $q$ and $r$ are constants. The graph has $x$-intercepts at $-2$, $1$ and $5$, and it passes through the point $(0, -5)$. What is the value of $a$?",
  "label": "$a =$", "accept": ["-1/2", "-0.5", "-.5"],
  "sol": r"<strong>Given:</strong> zeros of $-2$, $1$ and $5$, and the point $(0, -5)$.<br><br><strong>The factors.</strong> $f(x) = a(x + 2)(x - 1)(x - 5)$.<br><strong>Use the point.</strong> $f(0) = a(2)(-1)(-5) = 10a$. So $10a = -5$, and $a = -\dfrac{1}{2}$.<br><strong>Check:</strong> the graph falls on the far right, which fits a negative number in front. ✓",
  "trap": r"Entering $\dfrac{1}{2}$. The product $(2)(-1)(-5)$ is $10$, a positive number, and the $y$-intercept is negative. So $a$ is negative."},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"The polynomial $x^3 + ax^2 + bx - 12$, where $a$ and $b$ are constants, is divisible by $(x - 2)(x + 3)$. What is the value of $a$?",
  "label": "$a =$", "accept": ["3"],
  "sol": r"<strong>Given:</strong> two factors, so the polynomial equals $0$ at $x = 2$ and at $x = -3$.<br><br><strong>At $x = 2$.</strong> $8 + 4a + 2b - 12 = 0$, so $2a + b = 2$.<br><strong>At $x = -3$.</strong> $-27 + 9a - 3b - 12 = 0$, so $3a - b = 13$.<br><strong>Add the equations.</strong> $5a = 15$, so $a = 3$. Then $b = -4$.<br><strong>Check:</strong> $(x - 2)(x + 3)(x + 2)$ becomes $x^3 + 3x^2 - 4x - 12$. ✓",
  "trap": r"Using only one factor. One equation cannot fix two constants, so write one equation for each factor."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"Which of the following is equivalent to $\left(2n - \dfrac{3}{n}\right)^2 + 24$?",
  "options": [r"$4n^2 + \dfrac{9}{n^2} + 24$", r"$\left(2n - \dfrac{3}{n}\right)\left(2n + \dfrac{3}{n}\right)$", r"$\left(2n + \dfrac{3}{n}\right)^2$", r"$\left(2n + \dfrac{3}{n}\right)^2 + 12$"], "correct": 2,
  "sol": r"<strong>Given:</strong> the square of a difference, plus a number.<br><br><strong>The middle term.</strong> It is $-2$ times the product of $2n$ and $\dfrac{3}{n}$. That product is $6$, so the middle term is $-12$.<br><strong>Expand and add $24$.</strong> The square is $4n^2 - 12 + \dfrac{9}{n^2}$. Adding $24$ changes the $-12$ to $+12$.<br><strong>Read the pattern.</strong> A middle term of $+12$ belongs to the square of a sum, so the expression is $\left(2n + \dfrac{3}{n}\right)^2$.<br><strong>Check:</strong> with $n = 1$, the original is $(-1)^2 + 24 = 25$, and $(2 + 3)^2 = 25$. ✓",
  "trap": r"Choice A leaves out the middle term of the square. Choice D adds only $12$: going from a middle term of $-12$ to a middle term of $+12$ takes $24$.",
  "extrasIntro": r"The same pattern, used to find a value. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"If $n - \dfrac{1}{n} = 3$, then $n^2 + \dfrac{1}{n^2} =$", "label": "$=$", "accept": ["11"], "exp": r"Square both sides: $n^2 - 2 + \dfrac{1}{n^2} = 9$. Add $2$ to both sides: the value is $11$."},
   {"type": "ne", "q": r"If $n + \dfrac{1}{n} = 5$, then $n^2 + \dfrac{1}{n^2} =$", "label": "$=$", "accept": ["23"], "exp": r"Square both sides: $n^2 + 2 + \dfrac{1}{n^2} = 25$. Subtract $2$ from both sides: the value is $23$."},
   {"type": "ne", "q": r"If $a + b = 7$ and $ab = 10$, then $a^2 + b^2 =$", "label": "$=$", "accept": ["29"], "exp": r"$(a + b)^2 = a^2 + 2ab + b^2$, so $49 = a^2 + b^2 + 20$. The value is $29$."},
  ]},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"If $x^2 - y^2 = 33$, where $x$ and $y$ are positive integers, what is one possible value of $x$?",
  "label": "$x =$", "accept": ["7", "17"],
  "sol": r"<strong>Given:</strong> a difference of squares equal to $33$, with positive integers $x$ and $y$.<br><br><strong>Factor.</strong> $(x - y)(x + y) = 33$. Both factors are positive integers, and $x - y$ is the smaller one.<br><strong>Factor pairs of $33$.</strong> $1 \cdot 33$ and $3 \cdot 11$.<br><strong>Solve each pair.</strong> $x - y = 1$ and $x + y = 33$ give $x = 17$ and $y = 16$. $x - y = 3$ and $x + y = 11$ give $x = 7$ and $y = 4$.<br><strong>Check:</strong> $289 - 256 = 33$ and $49 - 16 = 33$. ✓ Either $7$ or $17$ is accepted.",
  "trap": r"Guessing pairs of squares. Factoring turns the search into a short list: each factor pair of $33$ gives one pair of values for $x$ and $y$.",
  "extrasIntro": r"Factor pairs, then two small equations. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"If $x^2 - y^2 = 21$, where $x$ and $y$ are positive integers, one possible value of $x$ is", "label": "$=$", "accept": ["5", "11"], "exp": r"$1 \cdot 21$ gives $x = 11$ and $y = 10$. $3 \cdot 7$ gives $x = 5$ and $y = 2$. Either value is accepted."},
   {"type": "ne", "q": r"If $x^2 - y^2 = 17$, where $x$ and $y$ are positive integers, then $x =$", "label": "$=$", "accept": ["9"], "exp": r"$17$ is prime, so $x - y = 1$ and $x + y = 17$. Then $x = 9$ and $y = 8$."},
   {"type": "ne", "q": r"If $x^2 - y^2 = 35$, where $x$ and $y$ are positive integers, one possible value of $x$ is", "label": "$=$", "accept": ["6", "18"], "exp": r"$1 \cdot 35$ gives $x = 18$ and $y = 17$. $5 \cdot 7$ gives $x = 6$ and $y = 1$. Either value is accepted."},
  ]},
 {"ess": True, "type": "ne", "diff": "Medium-hard · geometry blend", "fig": "c3",
  "stem": r"The graph of $f(x) = (x - 1)(x^2 - x - 12)$ is shown in the $xy$-plane above. The graph crosses the $x$-axis at point $A$, at $(1, 0)$ and at point $B$, and it crosses the $y$-axis at point $C$. What is the area of triangle $ABC$?",
  "label": "Area $=$", "accept": ["42"], "desmos": ["y=(x-1)(x^2-x-12)"],
  "sol": r"<strong>Given:</strong> a polynomial with one factor still to be factored, and a triangle whose corners are intercepts.<br><br><strong>Finish factoring.</strong> $x^2 - x - 12 = (x - 4)(x + 3)$, so the zeros are $1$, $4$ and $-3$. Point $A$ is $(-3, 0)$ and point $B$ is $(4, 0)$.<br><strong>The $y$-intercept.</strong> $f(0) = (-1)(-12) = 12$, so $C$ is $(0, 12)$.<br><strong>The area.</strong> The base $AB$ lies on the $x$-axis, and its length is $4 - (-3) = 7$. The height is $12$. Half of $7 \cdot 12$ is $42$.<br><strong>Check:</strong> $f(4) = (3)(16 - 4 - 12) = 0$, so $B$ is on the graph. ✓",
  "trap": r"Using a base of $4 - 1 = 3$. The triangle runs from $A$ to $B$, the two outer intercepts, so the base is $7$."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"$$(ax + 4)(bx + 3) = 14x^2 + cx + 12$$ In the equation above, $a$, $b$ and $c$ are constants, and the equation is true for all values of $x$. If $a + b = 9$, what is one possible value of $c$?",
  "label": "$c =$", "accept": ["29", "34"],
  "sol": r"<strong>Given:</strong> an equation that is true for all $x$, three unknown constants, and the fact that $a + b = 9$.<br><br><strong>Expand.</strong> $(ax + 4)(bx + 3)$ becomes $abx^2 + (3a + 4b)x + 12$.<br><strong>Match.</strong> $ab = 14$ and $c = 3a + 4b$.<br><strong>Find $a$ and $b$.</strong> Two numbers with a sum of $9$ and a product of $14$ are $2$ and $7$.<br><strong>Two cases.</strong> If $a = 2$ and $b = 7$, then $c = 6 + 28 = 34$. If $a = 7$ and $b = 2$, then $c = 21 + 8 = 29$.<br><strong>Check:</strong> $(7x + 4)(2x + 3)$ becomes $14x^2 + 29x + 12$. ✓ Either $29$ or $34$ is accepted.",
  "trap": r"Stopping at $ab = 14$ and choosing $a = 1$ and $b = 14$. Those numbers have a product of $14$, but their sum is $15$. The sum $a + b = 9$ decides which pair to use."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"The polynomial function $f(x) = 2x^3 + ax^2 + bx + 6$, where $a$ and $b$ are constants, has $(x - 1)$ and $(x + 2)$ as factors. What is the third zero of $f$?",
  "label": "$x =$", "accept": ["3/2", "1.5"],
  "sol": r"<strong>Given:</strong> a cubic with a leading coefficient of $2$, a constant term of $6$, and two known factors.<br><br><strong>Write the third factor.</strong> $f(x) = (x - 1)(x + 2)(2x + c)$. The third factor starts with $2x$ because the leading coefficient is $2$.<br><strong>Match the constant terms.</strong> $(-1)(2)(c) = 6$, so $c = -3$.<br><strong>The third zero.</strong> $2x - 3 = 0$ gives $x = \dfrac{3}{2}$.<br><strong>Check:</strong> $(x - 1)(x + 2)(2x - 3)$ becomes $2x^3 - x^2 - 7x + 6$, so $a = -1$ and $b = -7$. ✓",
  "trap": r"Writing the third factor as $(x + c)$. The constant terms would then give $c = -3$ and a zero of $3$. The leading coefficient is $2$, so the third factor starts with $2x$."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"The polynomial function $f$ has degree $3$. In the $xy$-plane, the graph of $y = f(x)$ crosses the $x$-axis at $(-1, 0)$, touches the $x$-axis at $(4, 0)$ without crossing it, and passes through the point $(0, 32)$. What is the value of $f(1)$?",
  "label": "$f(1) =$", "accept": ["36"],
  "sol": r"<strong>Given:</strong> a zero at $-1$, a zero at $4$ where the graph touches the axis, and the point $(0, 32)$.<br><br><strong>The factors.</strong> Touching without crossing means a repeated factor: $f(x) = a(x + 1)(x - 4)^2$. The degree is $1 + 2 = 3$, which fits.<br><strong>The number in front.</strong> $f(0) = a(1)(16) = 16a$. So $16a = 32$, and $a = 2$.<br><strong>Evaluate.</strong> $f(1) = 2(2)(-3)^2 = 2(2)(9) = 36$.<br><strong>Check:</strong> $f(0) = 2(1)(16) = 32$. ✓",
  "trap": r"Writing $f(x) = a(x + 1)(x - 4)$. That polynomial has degree $2$, and its graph would cross the $x$-axis at $4$. The repeated factor supplies the third degree."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"$$\dfrac{3x^2 + kx + 10}{x - 2} = 3x + 11 + \dfrac{32}{x - 2}$$ The equation above is true for all values of $x$ other than $2$, where $k$ is a constant. What is the value of $k$?",
  "label": "$k =$", "accept": ["5"],
  "sol": r"<strong>Given:</strong> a division written with a quotient of $3x + 11$ and a remainder of $32$.<br><br><strong>Read the remainder.</strong> Dividing $3x^2 + kx + 10$ by $(x - 2)$ leaves $32$, so the polynomial equals $32$ at $x = 2$.<br><strong>Substitute.</strong> $3(4) + 2k + 10 = 32$, so $22 + 2k = 32$ and $k = 5$.<br><strong>Check:</strong> $(x - 2)(3x + 11) + 32$ becomes $3x^2 + 5x - 22 + 32$, which is $3x^2 + 5x + 10$. ✓",
  "trap": r"Setting the polynomial equal to $0$ at $x = 2$. That is the factor theorem, and it applies only when the remainder is $0$. Here the remainder is $32$."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"q": r"Which expression is equivalent to $2x^2 - 2x - 40$?", "opts": ["$2(x - 5)(x + 4)$", "$2(x + 5)(x - 4)$", "$(2x - 8)(x + 5)$", "$2(x - 10)(x + 2)$"], "correct": 0,
  "exp": r"Take out the $2$: $2(x^2 - x - 20)$. The numbers $-5$ and $4$ add to $-1$ and multiply to $-20$, so the result is $2(x - 5)(x + 4)$."},
 {"q": r"The equation $(x + 6)(x + c) = x^2 + 10x + 24$ is true for all values of $x$. What is the value of $c$?", "opts": ["$-4$", "$4$", "$10$", "$24$"], "correct": 1,
  "exp": r"Match the constants: $6c = 24$, so $c = 4$. The $x$ terms agree: $6 + 4 = 10$."},
 {"q": r"For a polynomial $f$, $f(7) = 0$. Which statement must be true?", "opts": [r"$(x + 7)$ is a factor of $f(x)$.", r"The remainder is $7$ when $f(x)$ is divided by $x$.", r"$(x - 7)$ is a factor of $f(x)$.", r"$f(0) = 7$"], "correct": 2,
  "exp": r"By the factor theorem, $f(7) = 0$ means that $(x - 7)$ is a factor. The factor $(x + 7)$ would go with $f(-7) = 0$."},
]

# ---------------------------------------------------------------- FIGURES (coordinate graphs, drawn by the shell's graphSVG)
# Figure text is plain SVG and not MathJax, so a minus sign is typed as the character and a point label is plain text.
FIGS_JS = r'''var FIGS = {
    r_cubic: { xmin: -3.4, xmax: 4.6, ymin: -6.5, ymax: 11, w: 250, h: 200, alt: 'the graph of y = (x + 2)(x - 1)(x - 3): it crosses the x-axis at -2, 1 and 3 and crosses the y-axis at (0, 6)',
        curves: [{ f: function(x) { return (x + 2) * (x - 1) * (x - 3); }, from: -2.7, to: 3.8 }],
        points: [{ x: -2, y: 0, label: '−2', dx: -22, dy: -7 }, { x: 1, y: 0, label: '1', dx: 6, dy: -7 }, { x: 3, y: 0, label: '3', dx: 8, dy: 15 }, { x: 0, y: 6, label: '(0, 6)', dx: 8, dy: 4 }],
        labels: [{ x: 0.3, y: -6.2, text: 'crosses at each zero', dx: 0, dy: 0, cls: 'sm' }] },
    r_touch: { xmin: -2.8, xmax: 4.4, ymin: -5, ymax: 9.5, w: 250, h: 200, alt: 'the graph of y = (x + 1)(x - 2) squared: it crosses the x-axis at -1 and touches the x-axis at 2 without crossing it',
        curves: [{ f: function(x) { return (x + 1) * (x - 2) * (x - 2); }, from: -1.9, to: 3.6 }],
        points: [{ x: -1, y: 0, label: '−1', dx: -22, dy: -7 }, { x: 2, y: 0, label: '2', dx: -4, dy: 17 }],
        labels: [{ x: -2.7, y: 2.4, text: 'crosses', dx: 0, dy: 0, cls: 'sm' }, { x: 2.35, y: -3.6, text: 'touches', dx: 0, dy: 0, cls: 'sm' }] },
    s5: { xmin: -4.8, xmax: 3.9, ymin: -9, ymax: 31, w: 330, h: 250, alt: 'the graph of a polynomial of degree 3 with x-intercepts at -3, 1 and 2 and a y-intercept at (0, 12)',
        curves: [{ f: function(x) { return 2 * (x + 3) * (x - 1) * (x - 2); }, from: -3.5, to: 3.3, label: 'y = f(x)', lx: -4.5, ly: 24 }],
        points: [{ x: -3, y: 0, label: '−3', dx: -24, dy: -7 }, { x: 1, y: 0, label: '1', dx: 5, dy: -8 }, { x: 2, y: 0, label: '2', dx: 7, dy: 16 }, { x: 0, y: 12, label: '(0, 12)', dx: 9, dy: 4 }] },
    p7: { xmin: -6, xmax: 4, ymin: -4, ymax: 4, w: 304, h: 252, grid: { step: 1, label: 2, nudge: { '-4': 11, '2': 8 } }, alt: 'a polynomial graph on a grid: it crosses the x-axis at -4, -1 and 2 and crosses the y-axis at (0, -2)',
        curves: [{ f: function(x) { return 0.25 * (x + 4) * (x + 1) * (x - 2); }, from: -4.75, to: 2.75, label: 'y = f(x)', lx: -3.9, ly: 3.2 }],
        points: [{ x: -4, y: 0 }, { x: -1, y: 0 }, { x: 2, y: 0 }, { x: 0, y: -2 }] },
    p11: { xmin: -4.2, xmax: 7.2, ymin: -9.5, ymax: 13.5, w: 330, h: 250, alt: 'the graph of a polynomial with x-intercepts at (-2, 0), (1, 0) and (5, 0) and a y-intercept at (0, -5); the graph falls on the far right',
        curves: [{ f: function(x) { return -0.5 * (x + 2) * (x - 1) * (x - 5); }, from: -3, to: 6.2, label: 'y = f(x)', lx: 4.6, ly: 10.5 }],
        points: [{ x: -2, y: 0, label: '(−2, 0)', dx: -50, dy: 16 }, { x: 1, y: 0, label: '(1, 0)', dx: 8, dy: 16 }, { x: 5, y: 0, label: '(5, 0)', dx: 7, dy: -8 }, { x: 0, y: -5, label: '(0, −5)', dx: 10, dy: 12 }] },
    c3: { xmin: -5, xmax: 6, ymin: -17, ymax: 25, w: 330, h: 270, alt: 'the graph of f crossing the x-axis at point A on the left, at (1, 0) and at point B on the right, and crossing the y-axis at point C above the origin; triangle ABC is shaded',
        poly: [[-3, 0], [4, 0], [0, 12]],
        segs: [{ x1: -3, y1: 0, x2: 0, y2: 12 }, { x1: 4, y1: 0, x2: 0, y2: 12 }],
        curves: [{ f: function(x) { return (x - 1) * (x * x - x - 12); }, from: -3.7, to: 5, label: 'y = f(x)', lx: -4.8, ly: 21 }],
        points: [{ x: -3, y: 0, label: 'A', dx: -16, dy: -7 }, { x: 4, y: 0, label: 'B', dx: 9, dy: 16 }, { x: 0, y: 12, label: 'C', dx: 9, dy: -3 }, { x: 1, y: 0, label: '(1, 0)', dx: 5, dy: -6 }] }
};
function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }'''
N_FIGS = 6

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules is simple: <strong>a polynomial can be written as a sum or as a product, and the two forms are equal for every value of $x$.</strong> '
              r'Factoring moves from the sum to the product. Matching coefficients compares the two forms term by term. The factor theorem and the remainder theorem substitute one value of $x$ into both forms. '
              r'Each question asks you to notice which form you have, and which form would help.')
TAB3_TOOLBAR = ('There is no time limit here. You can enter fractions as 7/2 or 3.5; both are accepted. Negative answers need the minus sign. '
                'Sections A to E use the starred rules, and section F covers the unstarred one. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Twelve SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. Two include a graph. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: are you rewriting an expression, matching two forms of the same polynomial, or connecting a factor to a zero? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it, and <em>Load into Desmos</em> places a question&#39;s expression in the graph when it has one. '
              r'Use Desmos when it helps: finding the zeros of a polynomial, or comparing the graph of an expression with the graphs of the answer choices. '
              r'For matching coefficients and for finding a constant, working by hand is usually quicker.')
TAB5_INTRO = (r'These seven questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (a coefficient inside a squared fraction, factor pairs of an integer, a triangle built from intercepts, two possible answers, '
              r'a third factor found from the first and last coefficients, a graph that touches the axis, a division written as a fraction). '
              r'The third question blends coordinate geometry into the algebra: it uses the area of a triangle. '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the one marked <em>extra</em> leans on the unstarred rule.')
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time a polynomial question shows up. Make it an if-then. '
                   r'(Shape: “When a question says true for all values of $x$, I ______ before I solve anything.”)')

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
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Polynomials and Factoring</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Polynomials and Factoring</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; POLYNOMIALS AND FACTORING')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Polynomials and Factoring')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Polynomial Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Polynomial rules</h2>')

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
        '<p style="font-size:14px; margin-top:10px;">The factoring patterns in Rule 1 are used to solve equations in <a href="' + QUAD_URL + '" ' + A_STYLE + '>Quadratics &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For identical equations with linear expressions, and for function notation such as $f(3)$, see <a href="' + FUNC_URL + '" ' + A_STYLE + '>Functions &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">The previous sheet in the series is <a href="' + PREV_URL + '" ' + A_STYLE + '>' + PREV_TITLE + ' &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For calculator practice, see <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a></p>\n'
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
    html = html.replace('sat-linear-sheet:rule', 'sat-polynomials-sheet:rule')
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(i === %d ? 'That was the last starred step. The last one covers an idea that comes up less often.' : '')" % LAST_STARRED_STEP_INDEX)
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
TAG_SOURCE = 'sat-math-polynomials-and-factoring'
TAG_TITLE = 'SAT Math 10: Polynomials and Factoring'
TAG_DIFFICULTY = {
    'medium': 'Q2 Q4 Q6 F7 F10 F11 F12 F13 F14 F18 F19 F20 F24 F25 F26 F28 F32 F35',
}
TAGS = {
    'Q1': 'factor-completely',
    'Q2': 'factor-pattern-in-disguise',
    'Q3': 'identity-match-coefficients',
    'Q4': 'polynomial-find-constant-from-zero',
    'Q5': 'polynomial-zeros-from-factors',
    'Q6': 'remainder-theorem',
    'F1': 'factor-gcf',
    'F2': 'factor-difference-of-squares',
    'F3': 'factor-perfect-square-trinomial',
    'F4': 'factor-trinomial-leading-1',
    'F5': ('factor-completely', {'A': ('procedure.factoring-not-finished', 'Took out the 3 and stopped. x² - 16 still factors.'),
            'B': ('procedure', 'A perfect square. x² - 16 has no middle term.'),
            'D': ('procedure', 'Matched the first and last terms only. Its middle term is 7x.')}),
    'F6': 'factor-trinomial-leading-a',
    'F7': 'factor-by-grouping',
    'F8': 'factor-difference-of-squares',
    'F9': 'factor-difference-of-squares',
    'F10': 'factor-pattern-in-disguise',
    'F11': 'factor-pattern-in-disguise',
    'F12': 'factor-pattern-in-disguise',
    'F13': 'identity-expand-then-match',
    'F14': 'factor-difference-of-squares',
    'F15': 'identity-match-coefficients',
    'F16': 'identity-match-coefficients',
    'F17': 'identity-match-coefficients',
    'F18': 'identity-match-coefficients',
    'F19': 'identity-match-coefficients',
    'F20': 'identity-expand-then-match',
    'F21': 'linear-equation-find-constant-for-count',
    'F22': 'function-evaluate-at-number',
    'F23': ('factor-theorem', {'A': ('signs.read-off-form', 'Kept the sign of -5 in the factor. f(-5) = 0 goes with x + 5.'),
            'C': ('concept', 'Took 5 as a factor. The zero -5 goes with the factor x + 5.'),
            'D': ('concept', 'x is a factor only when f(0) = 0.')}),
    'F24': 'polynomial-find-constant-from-zero',
    'F25': 'polynomial-find-constant-from-zero',
    'F26': 'polynomial-find-constant-from-zero',
    'F27': 'polynomial-zeros-from-factors',
    'F28': 'polynomial-zeros-from-factors',
    'F29': 'find-y-intercept',
    'F30': 'polynomial-count-distinct-zeros',
    'F31': 'polynomial-solve-by-factoring',
    'F32': 'quadratic-equation-from-graph',
    'F33': 'remainder-theorem',
    'F34': 'remainder-theorem',
    'F35': 'remainder-theorem',
    'P1': ('factor-completely', {'A': ('procedure', 'Treated x² - 25 as a perfect square. (x - 5)² has a middle term.'),
            'C': ('procedure', 'Took out 2 and dropped the x of the common factor 2x.'),
            'D': ('procedure', 'Used 25 where the pattern needs its square root, 5.')}),
    'P2': 'factor-difference-of-squares',
    'P3': ('polynomial-zeros-are-x-intercepts', {'A': ('signs.read-off-form', 'Read the zero of x - 6 with the sign as written.'),
            'C': ('signs.read-off-form', 'Read the zero of x + 2 with the sign as written.'),
            'D': ('misread.other-quantity', '(0, 108) is the y-intercept.')}),
    'P4': 'identity-match-coefficients',
    'P5': ('factor-trinomial-leading-a', {'A': ('signs', 'The signs sit in the other factors: the middle term comes out +11x.'),
            'B': ('procedure', 'Matched the first and last terms only. Its middle term is 7x.'),
            'D': ('procedure', 'Matched the first and last terms only. Its middle term is -59x.')}),
    'P6': 'polynomial-find-constant-from-zero',
    'P7': ('polynomial-graph-from-factors', {'A': ('signs.read-off-form', 'Read each zero with the sign as written in the factor.'),
            'C': ('formula.leading-coefficient-left-out', 'The zeros are right, but with a = 1 the y-intercept is -8.'),
            'D': ('signs.read-off-form', 'Read each zero with the sign as written in the factor.')}),
    'P8': 'remainder-theorem',
    'P9': ('factor-pattern-in-disguise', {'A': ('signs', 'The constant is right, but the middle term is +13x².'),
            'B': ('procedure', 'A perfect square: its middle term is -12x², not -13x².'),
            'C': ('procedure', 'Squared the factors. (x - 2)²(x - 3)² has odd powers of x.')}),
    'P10': 'identity-match-coefficients',
    'P11': 'polynomial-graph-from-factors',
    'P12': 'polynomial-find-constant-from-zero',
    'C1': ('factor-perfect-square-trinomial', {'A': ('procedure.power-over-sum', 'Squared each term and left out the middle term.'),
            'B': ('procedure', 'A difference of squares, a different expression.'),
            'D': ('procedure', 'Added only 12. Going from a middle term of -12 to +12 takes 24.')}),
    'C1a': 'special-products',
    'C1b': 'special-products',
    'C1c': 'special-products',
    'C2': 'factor-difference-of-squares',
    'C2a': 'factor-difference-of-squares',
    'C2b': 'factor-difference-of-squares',
    'C2c': 'factor-difference-of-squares',
    'C3': 'polynomial-zeros-are-x-intercepts',
    'C4': 'identity-find-combination',
    'C5': 'polynomial-find-constant-from-zero',
    'C6': 'polynomial-graph-from-factors',
    'C7': 'identity-expand-then-match',
    'X1': ('factor-trinomial-leading-1', {'B': ('signs', 'The signs of 5 and 4 swapped: the middle term comes out +2x.'),
            'C': ('procedure', '(2x - 8)(x + 5) multiplies to 2x² + 2x - 40.'),
            'D': ('procedure', 'Numbers that multiply to -20 but add to -8.')}),
    'X2': ('identity-match-coefficients', {'A': ('signs', 'The size is right and the sign is not: 6c = 24.'),
            'C': ('misread.other-quantity', '10 is the coefficient of x, not c.'),
            'D': ('misread.other-quantity', '24 is the constant term, 6c, not c.')}),
    'X3': ('factor-theorem', {'A': ('signs.read-off-form', 'Kept the sign of 7 in the factor. f(7) = 0 goes with x - 7.'),
            'B': ('concept', 'Mixed the factor theorem with the remainder theorem. Dividing by x leaves f(0).', 'gap:remainder-theorem'),
            'D': ('concept.input-output-swapped', 'Swapped the input and the output: f(7) = 0 is not f(0) = 7.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
