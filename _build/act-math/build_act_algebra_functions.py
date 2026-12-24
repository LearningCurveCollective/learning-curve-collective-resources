#!/usr/bin/env python3
"""Builds ACT-Math-Algebra-and-Functions.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_algebra_functions.py <shell.html> <out.html>

<shell.html> is a built sheet from the SAT Math topic series. This builder was written
against SAT-Math-4-Triangles.html: it keeps that file's CSS, tabs, graders, calculator
panel and results kit, and swaps in ACT content. Every swap asserts that it matched, so
a drifted shell fails loudly. Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_algebra_functions.py imports this file and recomputes the answer key.
"""
import json, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links

TITLE = 'ACT Math: Algebra and Functions'
KEY = 'act-algebra-functions-sheet:rule'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINK = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'


def nw(s):
    """Keep a formula together with the punctuation that follows it, or with the rest of a hyphenated word such as x-axis."""
    def keep(m_):                                              # every formula is matched whole, so a match never starts at a closing dollar sign
        if not m_.group(2) or len(m_.group(1)) > 30:           # long formulas (more than 28 characters between the dollar signs) may wrap on a phone
            return m_.group(0)
        return '<span class="nw">%s%s</span>' % m_.groups()
    return re.sub(r'(?<![\\$])(\$(?:\\.|[^$\\])+\$)(-[a-z]+[.,;:?]?|[.,;:?]|)', keep, s)


def ex(tag, body):
    return '<div class="ref-ex"><span class="exlab">Example %s</span>%s</div>\n' % (tag, body)


def frow(label, math):
    return '<div class="frow"><div class="flabel">%s</div><div class="fmath">%s</div></div>\n' % (label, math)


def rule(n, name, lead, body, star=True):
    tag = ('<span class="star">&#9733;</span>' if star else '') + 'Rule %d' % n
    return ('<div class="ref-rule%s"><div class="ref-rule-line"><span class="rtag">%s</span><span class="rname">%s</span></div>\n'
            '<p class="ref-lead">%s</p>\n%s</div>\n') % (' ess' if star else '', tag, name, lead, body)


def mistake(n, name, body):
    return ('<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake %d</span>'
            '<span class="rname">%s</span></div><div class="ref-ex">%s</div></div>\n') % (n, name, body)


# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    '<p class="ref-intro">Algebra and functions are two of the content areas on the ACT Math test. Most of those questions '
    'draw on a short list of skills: solving linear equations and inequalities, working with slope and the equation of a line, '
    'solving a system, solving a quadratic, and reading function notation. Three less common skills complete the list: the '
    'exponent rules, arithmetic and geometric sequences, and systems of linear inequalities. As you practice, start by identifying the question type. Then '
    'decide whether a calculator or algebra makes more sense, and check that your answer addresses what the question asks.</p>\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Linear equations and inequalities',
           'To solve a linear equation, undo the operations one at a time, and do the same thing to both sides. An inequality '
           'is solved the same way, with one difference: when you multiply or divide both sides by a negative number, the '
           'inequality sign reverses.',
           '<div class="fbox">\n'
           + frow('parentheses', 'distribute first, including a negative sign: $-2(x - 3) = -2x + 6$')
           + frow('fractions', 'multiply every term on both sides by the common denominator')
           + frow('inequalities', 'dividing by a negative reverses the sign: $-3x > 12$ becomes $x < -4$')
           + frow('check', 'put your value back into the original equation')
           + '</div>\n'
           + ex('A', '$3(2x - 5) = 4x + 7$ becomes $6x - 15 = 4x + 7$, so $2x = 22$ and $x = 11$. Check: $3(17) = 51$ and $4(11) + 7 = 51$.')
           + ex('B', '$\\dfrac{x}{4} + \\dfrac{x}{6} = 10$: multiply every term by $12$ to get $3x + 2x = 120$, so $x = 24$.')
           + ex('C', '$-3x + 8 > 20$: subtract $8$ to get $-3x > 12$, then divide by $-3$ and reverse the sign: $x < -4$.')
           + '<div class="ref-note">Before you choose an answer, reread the question. It may ask for $x$, or for something built from $x$, such as $4x$ or $x + 2$.</div>\n')
    + rule(2, 'Slope and the equation of a line',
           'Slope measures how much $y$ changes for each unit that $x$ increases. Different forms of a line reveal different '
           'information: slope-intercept form shows the slope and the $y$-intercept, and standard form can be rearranged to show them.',
           '<div class="fig-slot" data-fig="r_line"></div>\n'
           '<div class="fbox">\n'
           + frow('slope', '$m = \\dfrac{y_2 - y_1}{x_2 - x_1}$ &nbsp; (change in $y$ over change in $x$)')
           + frow('slope-intercept form', '$y = mx + b$ &nbsp; (slope $m$, $y$-intercept $b$)')
           + frow('point-slope form', '$y - y_1 = m(x - x_1)$ &nbsp; (slope $m$, through the point $(x_1, y_1)$)')
           + frow('parallel lines', 'equal slopes')
           + frow('perpendicular lines', 'slopes are negative reciprocals: $\\dfrac{3}{4}$ and $-\\dfrac{4}{3}$')
           + '</div>\n'
           + ex('A', 'The line through $(-2, 7)$ and $(4, -5)$ has slope $\\dfrac{-5 - 7}{4 - (-2)} = \\dfrac{-12}{6} = -2$.')
           + ex('B', '$4x - 2y = 10$: solve for $y$ to get $y = 2x - 5$. The slope is $2$ and the $y$-intercept is $-5$.')
           + ex('C', 'A line perpendicular to $y = \\dfrac{3}{4}x + 2$ has slope $-\\dfrac{4}{3}$. Through the point $(6, 1)$: $y - 1 = -\\dfrac{4}{3}(x - 6)$, which simplifies to $y = -\\dfrac{4}{3}x + 9$.')
           + '<div class="ref-note">When a line is in standard form, solve for $y$ before you read the slope. In the figure, the line rises $2$ units for every $3$ units to the right, so its slope is $\\dfrac{2}{3}$.</div>\n')
    + rule(3, 'Systems of linear equations',
           'A system asks for the values that make two equations true at the same time. Substitution works well when one '
           'equation is already solved for a variable. Elimination works well when the coefficients line up, or can be made to with one multiplication.',
           '<div class="tbl-wrap"><table class="cases"><thead><tr><th>The two lines</th><th>How to recognize it</th><th>Solutions</th></tr></thead><tbody>\n'
           '<tr><td class="fname">cross once</td><td>different slopes</td><td>one</td></tr>\n'
           '<tr><td class="fname">parallel</td><td>same slope, different $y$-intercepts</td><td>none</td></tr>\n'
           '<tr><td class="fname">the same line</td><td>one equation is a multiple of the other</td><td>infinitely many</td></tr>\n'
           '</tbody></table></div>\n'
           + ex('A', 'Elimination: $2x + 3y = 18$ and $5x - 3y = 3$. Add the equations to get $7x = 21$, so $x = 3$. Then $2(3) + 3y = 18$ gives $y = 4$.')
           + ex('B', 'Substitution: $y = 2x - 1$ and $3x + 2y = 26$. Replace $y$ to get $3x + 2(2x - 1) = 26$, so $7x = 28$ and $x = 4$. Then $y = 7$.')
           + ex('C', 'A word problem: $40$ tickets were sold, some at $9$ dollars and the rest at $6$ dollars, for $294$ dollars in all. With $a$ and $s$ as the two counts, $a + s = 40$ and $9a + 6s = 294$. Substituting $s = 40 - a$ gives $3a + 240 = 294$, so $a = 18$ and $s = 22$.')
           + ex('D', '$3x - 6y = 12$ and $x - 2y = 5$: dividing the first equation by $3$ gives $x - 2y = 4$. The same left side cannot equal both $4$ and $5$, so the system has no solution.')
           + '<div class="ref-note">In a word problem, write down what each variable stands for before you write the equations. That makes it easier to report the quantity the question asks for.</div>\n')
    + rule(4, 'Quadratic equations',
           'A quadratic equation can have two solutions, one, or none. Set one side equal to $0$ first. Then factor when the '
           'numbers allow it, and use the quadratic formula when they do not.',
           '<div class="fig-slot" data-fig="r_par"></div>\n'
           '<div class="fbox">\n'
           + frow('zero product', 'if $(x - p)(x - q) = 0$, then $x = p$ or $x = q$')
           + frow('difference of squares', '$a^2 - b^2 = (a - b)(a + b)$')
           + frow('quadratic formula', 'for $ax^2 + bx + c = 0$: &nbsp; $x = \\dfrac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}$')
           + frow('discriminant', '$b^2 - 4ac$ positive: two real solutions; zero: one; negative: none')
           + frow('vertex', 'the graph of $y = ax^2 + bx + c$ has its vertex at $x = -\\dfrac{b}{2a}$')
           + '</div>\n'
           + ex('A', '$x^2 - 5x - 24 = 0$ factors as $(x - 8)(x + 3) = 0$, so $x = 8$ or $x = -3$.')
           + ex('B', '$2x^2 + 7x - 15 = 0$ factors as $(2x - 3)(x + 5) = 0$, so $x = \\dfrac{3}{2}$ or $x = -5$.')
           + ex('C', '$x^2 - 6x + 2 = 0$ does not factor with integers. The formula gives $x = \\dfrac{6 \\pm \\sqrt{36 - 8}}{2} = 3 \\pm \\sqrt{7}$.')
           + ex('D', 'The graph of $y = x^2 - 8x + 5$ has its vertex at $x = \\dfrac{8}{2} = 4$, where $y = 16 - 32 + 5 = -11$. The minimum value of $y$ is $-11$.')
           + '<div class="ref-note">The solutions of the equation are the $x$-intercepts of the graph. In the figure, $y = x^2 - 2x - 3 = (x + 1)(x - 3)$ crosses the $x$-axis at $-1$ and $3$, and the vertex is halfway between them, at $x = 1$. '
             'Want deeper reps on factoring? <a href="' + SITE + 'algebra/factoring-worksheet.html" ' + LINK + '>Open the Factoring worksheet &#8594;</a></div>\n')
    + rule(5, 'Function notation and composition',
           'The notation $f(x)$ names the output of the function $f$ for the input $x$. To evaluate, replace every $x$ in the '
           'rule with the input, using parentheses. In a composition such as $f(g(x))$, work from the inside out.',
           '<div class="fbox">\n'
           + frow('evaluate', '$f(3)$ means replace $x$ with $3$')
           + frow('compose', '$f(g(3))$: find $g(3)$ first, then put that result into $f$')
           + frow('solve', '$f(a) = 21$ means the output is $21$; set the rule equal to $21$ and solve for $a$')
           + frow('an expression as input', '$f(x + 1)$: replace every $x$ with $(x + 1)$')
           + '</div>\n'
           + ex('A', 'For $f(x) = 3x^2 - 2x + 1$: $f(-2) = 3(4) - 2(-2) + 1$, which is $12 + 4 + 1 = 17$.')
           + ex('B', 'For $f(x) = 2x + 5$ and $g(x) = x^2 - 1$: $g(3) = 8$, so $f(g(3)) = f(8) = 21$. In the other order, $f(3) = 11$, so $g(f(3)) = g(11) = 120$.')
           + ex('C', 'For $f(x) = 4x - 7$, if $f(a) = 21$ then $4a - 7 = 21$, so $a = 7$.')
           + ex('D', 'For $f(x) = x^2 + 3$: $f(x + 1) = (x + 1)^2 + 3$ $= x^2 + 2x + 4$.')
           + '<div class="ref-note">Parentheses matter most with negative inputs: $(-2)^2 = 4$, while $-2^2 = -4$ on most calculators.</div>\n')
    + rule(6, 'Exponent rules',
           'Each exponent rule comes from counting factors. When the bases match, the rules let you combine exponents. When '
           'two sides of an equation can be written with the same base, the exponents are equal.',
           '<div class="tbl-wrap"><table class="forms"><thead><tr><th>Rule</th><th>In symbols</th><th>Example</th></tr></thead><tbody>\n'
           '<tr><td class="fname">product</td><td class="fmath">$x^a \\cdot x^b = x^{a + b}$</td><td class="fex">$x^5 \\cdot x^2 = x^7$</td></tr>\n'
           '<tr><td class="fname">quotient</td><td class="fmath">$\\dfrac{x^a}{x^b} = x^{a - b}$</td><td class="fex">$\\dfrac{x^9}{x^4} = x^5$</td></tr>\n'
           '<tr><td class="fname">power of a power</td><td class="fmath">$(x^a)^b = x^{ab}$</td><td class="fex">$(x^3)^4 = x^{12}$</td></tr>\n'
           '<tr><td class="fname">negative exponent</td><td class="fmath">$x^{-a} = \\dfrac{1}{x^a}$</td><td class="fex">$2^{-3} = \\dfrac{1}{8}$</td></tr>\n'
           '<tr><td class="fname">fractional exponent</td><td class="fmath">$x^{a/b} = \\left(\\sqrt[b]{x}\\right)^a$</td><td class="fex">$27^{2/3} = 3^2 = 9$</td></tr>\n'
           '</tbody></table></div>\n'
           + ex('A', '$(2x^3)^4 = 2^4 \\cdot x^{12} = 16x^{12}$. The power applies to the coefficient as well as the variable.')
           + ex('B', '$4^{x + 1} = 8^x$: write both sides with base $2$ to get $2^{2x + 2} = 2^{3x}$, so $2x + 2 = 3x$ and $x = 2$.')
           + '<div class="ref-note">These rules need matching bases. $x^2 \\cdot y^3$ cannot be combined, and $x^2 + x^3$ is a sum, so no exponent rule applies to it.</div>\n',
           star=False)
    + rule(7, 'Arithmetic and geometric sequences',
           'In an arithmetic sequence, each term is the previous term plus a fixed number, the common difference $d$. In a '
           'geometric sequence, each term is the previous term times a fixed number, the common ratio $r$.',
           '<div class="fbox">\n'
           + frow('arithmetic', '$a_n = a_1 + (n - 1)d$')
           + frow('geometric', '$a_n = a_1 \\cdot r^{\\,n - 1}$')
           + frow('two terms known', 'the difference between the terms is $d$ times the number of steps between them')
           + '</div>\n'
           + ex('A', '$7, 11, 15, \\ldots$ has $d = 4$. The $20$th term is $7 + 19(4) = 83$.')
           + ex('B', '$3, 6, 12, \\ldots$ has $r = 2$. The $8$th term is $3 \\cdot 2^7 = 384$.')
           + ex('C', 'An arithmetic sequence has a $3$rd term of $14$ and a $7$th term of $34$. Four steps add $20$, so $d = 5$, and the first term is $14 - 2(5) = 4$.')
           + '<div class="ref-note">The first term has had no steps applied, which is why the formulas use $n - 1$ and not $n$.</div>\n',
           star=False)
    + rule(8, 'Systems of linear inequalities',
           'The graph of a linear inequality in $x$ and $y$ is a half-plane: all the points on one side of a boundary line. '
           'A system of inequalities is solved by the points that satisfy all of its inequalities at once, so its graph is the region where the shaded sides overlap.',
           '<div class="fig-slot" data-fig="r_ineq"></div>\n'
           '<div class="fbox">\n'
           + frow('boundary line', 'graph the inequality as if it were an equation. Draw the line solid for $\\le$ or $\\ge$, and dashed for $&lt;$ or $&gt;$')
           + frow('which side', 'with $y$ alone on the left, $y >$ or $y \\ge$ means the side above the line, and $y <$ or $y \\le$ means the side below it')
           + frow('test a point', 'put a point that is not on the line, such as $(0, 0)$, into the inequality. If the result is true, that point is on the shaded side')
           + frow('a system', 'the solutions are the points in the overlap of the shaded sides')
           + frow('a point on a boundary', 'it is a solution only when that line is solid')
           + '</div>\n'
           + ex('A', 'The figure shows the system $y \\le x + 2$ and $y > -2x + 2$. The line $y = x + 2$ is solid, and the solutions are on it or below it. The line $y = -2x + 2$ is dashed, and the solutions are above it. The shaded region is where the two sides overlap.')
           + ex('B', 'The point $(3, 1)$ is in the shaded region: $1 \\le 3 + 2$ is true, and $1 > -2(3) + 2$ is true, because the right side is $-4$. The origin is not in it: $0 > -2(0) + 2$ is false, because the right side is $2$.')
           + ex('C', 'The point $(1, 3)$ is on the solid line, because $3 = 1 + 2$, and it is above the dashed line, so it is a solution. The point $(2, -2)$ is on the dashed line, because $-2(2) + 2 = -2$, so it is not a solution.')
           + ex('D', 'To graph $2x + 3y < 12$, solve for $y$: $3y < -2x + 12$, so $y < -\\dfrac{2}{3}x + 4$. The line is dashed, and the solutions are below it. For $x - 2y \\le 6$, subtract $x$ to get $-2y \\le -x + 6$, then divide by $-2$ and reverse the sign: $y \\ge \\dfrac{1}{2}x - 3$. The line is solid, and the solutions are on it or above it.')
           + '<div class="ref-note">To write the system for a shaded graph, find the equation of each boundary line first. Then use a point inside the shaded region to choose each inequality sign.</div>\n',
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'distributing a negative to only the first term', '$5 - 2(x - 3)$ equals $5 - 2x + 6$, not $5 - 2x - 3$ or $5 - 2x - 6$. The $-2$ multiplies both terms inside the parentheses.')
    + mistake(2, 'keeping the inequality sign after dividing by a negative', '$-4x \\le 20$ becomes $x \\ge -5$. Test a value to check: $x = 0$ gives $0 \\le 20$, which is true, and $0$ is in $x \\ge -5$.')
    + mistake(3, 'writing slope as run over rise', 'Slope is the change in $y$ over the change in $x$. Between $(1, 2)$ and $(5, 10)$ the slope is $\\dfrac{8}{4} = 2$, not $\\dfrac{4}{8}$. Subtract in the same order on the top and the bottom.')
    + mistake(4, 'flipping the slope without changing its sign', 'A line perpendicular to one with slope $\\dfrac{2}{5}$ has slope $-\\dfrac{5}{2}$. Both changes are needed: the reciprocal and the opposite sign.')
    + mistake(5, 'stopping at $x$ when the question asks for something else', 'After solving a system, reread the question. It may ask for $y$, for $x + y$, or for the number of one kind of item in a word problem.')
    + mistake(6, 'squaring a sum term by term', '$(x + 3)^2 = x^2 + 6x + 9$, not $x^2 + 9$. Write the square as $(x + 3)(x + 3)$ and multiply.')
    + mistake(7, 'reversing the order of a composition', '$f(g(x))$ puts $g$ inside $f$: evaluate $g$ first. It is usually different from $g(f(x))$, and it is not the product $f(x) \\cdot g(x)$.')
    + mistake(8, 'choosing the side from the sign before solving for $y$', 'In $x - 2y \\le 6$, the sign does not mean that the solutions are below the line. Solving for $y$ divides by $-2$, which reverses the sign: $y \\ge \\dfrac{1}{2}x - 3$. The solutions are on the line or above it. A test point confirms this: $(0, 0)$ gives $0 \\le 6$, which is true, and $(0, 0)$ is above the line.')
)
RULES = nw(RULES)

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Linear equations and inequalities',
         rule='undo operations on both sides &nbsp;·&nbsp; fractions: multiply every term by the common denominator',
         say='When an equation has a fraction on each side, multiply both sides by a common denominator first. That leaves an equation without fractions, which you can solve in the usual way.',
         prob='If $\\dfrac{2x - 1}{3} = \\dfrac{x + 4}{2}$, what is the value of $x$?',
         sol='<strong>Given:</strong> one equation with denominators $3$ and $2$.<br><strong>Step 1: clear the fractions.</strong> Multiply both sides by $6$: $2(2x - 1) = 3(x + 4)$.<br><strong>Step 2: distribute and solve.</strong> $4x - 2 = 3x + 12$, so $x = 14$.<br><strong>Step 3: check.</strong> $\\dfrac{2(14) - 1}{3} = 9$ and $\\dfrac{14 + 4}{2} = 9$. ✓',
         trap='Multiplying only the first term of each numerator, which gives $4x - 1 = 3x + 4$. Keep each numerator in parentheses until you distribute.',
         micro=dict(q='Solve $5 - 2(x - 3) = 3x - 4$. Then $x =$', accept=['3'],
                    exp='Distribute the $-2$: $5 - 2x + 6 = 3x - 4$. Then $11 - 2x = 3x - 4$, so $15 = 5x$ and $x = 3$.')),
    dict(ess=True, name='Rule 2: Slope and the equation of a line',
         rule='$m = \\dfrac{y_2 - y_1}{x_2 - x_1}$ &nbsp;·&nbsp; perpendicular slopes are negative reciprocals',
         say='A question about a perpendicular line has two parts. Find the slope of the first line, then take the negative reciprocal and use the given point to write the second line.',
         fig='s2',
         prob='Line $\\ell$ passes through $(-3, 4)$ and $(5, -2)$. Line $k$ is perpendicular to line $\\ell$ and passes through $(3, 1)$. What is the $y$-intercept of line $k$?',
         sol='<strong>Given:</strong> two points on $\\ell$, and one point on $k$.<br><strong>Step 1: slope of $\\ell$.</strong> $\\dfrac{-2 - 4}{5 - (-3)} = \\dfrac{-6}{8} = -\\dfrac{3}{4}$.<br><strong>Step 2: slope of $k$.</strong> The negative reciprocal of $-\\dfrac{3}{4}$ is $\\dfrac{4}{3}$.<br><strong>Step 3: write line $k$.</strong> $y - 1 = \\dfrac{4}{3}(x - 3)$, so $y = \\dfrac{4}{3}x - 3$. The $y$-intercept is $-3$.',
         trap='Using $-\\dfrac{4}{3}$ or $\\dfrac{3}{4}$ for the slope of $k$. The first line slopes down, so a line perpendicular to it slopes up: the sign changes and the fraction flips.',
         micro=dict(q='The slope of the line through $(-1, 2)$ and $(7, 8)$ is', accept=['3/4', '0.75', '.75'],
                    exp='$\\dfrac{8 - 2}{7 - (-1)} = \\dfrac{6}{8} = \\dfrac{3}{4}$.')),
    dict(ess=True, name='Rule 3: Systems of linear equations',
         rule='name the variables &nbsp;·&nbsp; one equation for the count, one for the total',
         say='Many ACT word problems describe two kinds of items, a total count and a total value. That gives two equations. Write what each variable stands for, solve, and then check which quantity the question asks for.',
         prob='In a basketball game, a team made $31$ baskets, each worth either $2$ points or $3$ points, for $71$ points in all. How many $3$-point baskets did the team make?',
         sol='<strong>Given:</strong> $31$ baskets and $71$ points. Let $t$ be the number of $2$-point baskets and $h$ the number of $3$-point baskets.<br><strong>Step 1: write the system.</strong> $t + h = 31$ and $2t + 3h = 71$.<br><strong>Step 2: substitute.</strong> $t = 31 - h$, so $2(31 - h) + 3h = 71$. Then $62 + h = 71$ and $h = 9$.<br><strong>Step 3: check.</strong> $t = 22$, and $2(22) + 3(9) = 44 + 27 = 71$. ✓ The team made $9$ three-point baskets.',
         trap='Answering $22$, the number of $2$-point baskets. Both values come out of the system, so label them as you solve.',
         micro=dict(q='If $x + 2y = 11$ and $3x - 2y = 9$, then $x =$', accept=['5'],
                    exp='Add the equations: $4x = 20$, so $x = 5$. (Then $y = 3$.)')),
    dict(ess=True, name='Rule 4: Quadratic equations',
         rule='set equal to $0$ &nbsp;·&nbsp; factor &nbsp;·&nbsp; each factor gives a solution',
         say='When the leading coefficient is not $1$, look for two binomials whose first terms multiply to the $x^2$ term and whose last terms multiply to the constant. Multiply your factors back out to confirm the middle term.',
         prob='What are the solutions of $3x^2 - 10x - 8 = 0$?',
         sol='<strong>Given:</strong> a quadratic already set equal to $0$.<br><strong>Step 1: factor.</strong> $3x^2 - 10x - 8 = (3x + 2)(x - 4)$. Check the middle term: $-12x + 2x = -10x$. ✓<br><strong>Step 2: set each factor equal to $0$.</strong> $3x + 2 = 0$ gives $x = -\\dfrac{2}{3}$, and $x - 4 = 0$ gives $x = 4$.',
         trap='Reading the solutions off the factors with the signs unchanged, as $\\dfrac{2}{3}$ and $-4$. Each solution makes its factor equal to $0$, so the signs are the opposite of those in the factors.',
         micro=dict(q='The larger solution of $x^2 + 3x - 28 = 0$ is', accept=['4'],
                    exp='$(x + 7)(x - 4) = 0$, so $x = -7$ or $x = 4$. The larger one is $4$.')),
    dict(ess=True, name='Rule 5: Function notation and composition',
         rule='$f(g(x))$: evaluate the inside function first',
         say='A composition is two evaluations in a row. Find the inside value, then use it as the input of the outside function. Switching the order usually changes the answer.',
         prob='Let $f(x) = x^2 - 4x$ and $g(x) = 3x + 2$. What is $f(g(2))$? What is $g(f(2))$?',
         sol='<strong>Given:</strong> the rules for $f$ and $g$.<br><strong>$f(g(2))$:</strong> $g(2) = 3(2) + 2 = 8$. Then $f(8) = 64 - 32 = 32$.<br><strong>$g(f(2))$:</strong> $f(2) = 4 - 8 = -4$. Then $g(-4) = 3(-4) + 2 = -10$.',
         trap='Multiplying the two outputs: $f(2) \\cdot g(2) = (-4)(8) = -32$. A composition feeds one output into the other function. It does not multiply them.',
         micro=dict(q='If $h(x) = 2x^2 - 3x$, then $h(-3) =$', accept=['27'],
                    exp='$2(-3)^2 - 3(-3) = 2(9) + 9 = 27$.')),
    dict(ess=False, name='Rule 6: Exponent rules',
         rule='$(x^a)^b = x^{ab}$ &nbsp;·&nbsp; $\\dfrac{x^a}{x^b} = x^{a - b}$',
         say='Simplify in a fixed order: apply the outside power to every factor in the parentheses, then combine like bases by subtracting exponents.',
         prob='Which expression is equivalent to $\\dfrac{(3a^2b)^3}{9a^4b^5}$ for nonzero $a$ and $b$?',
         sol='<strong>Given:</strong> a power of a product over a single term.<br><strong>Step 1: apply the power.</strong> $(3a^2b)^3 = 27a^6b^3$.<br><strong>Step 2: divide.</strong> $\\dfrac{27a^6b^3}{9a^4b^5} = 3a^{6 - 4}b^{3 - 5}$ $= 3a^2b^{-2} = \\dfrac{3a^2}{b^2}$.',
         trap='Leaving the coefficient as $3$ in Step 1, or writing $a^5$ for $(a^2)^3$. The power applies to the $3$ as well, and a power of a power multiplies the exponents.',
         micro=dict(q='If $9^x = 27^4$, then $x =$', accept=['6'],
                    exp='Write both sides with base $3$: $3^{2x} = 3^{12}$, so $2x = 12$ and $x = 6$.')),
    dict(ess=False, name='Rule 7: Arithmetic and geometric sequences',
         rule='$a_n = a_1 + (n - 1)d$ &nbsp;·&nbsp; $a_n = a_1 \\cdot r^{\\,n - 1}$',
         say='When two terms of an arithmetic sequence are given, count the steps between them to find $d$. Then work back to the first term, or forward to the term you need.',
         prob='The $4$th term of an arithmetic sequence is $23$ and the $10$th term is $59$. What is the $25$th term?',
         sol='<strong>Given:</strong> $a_4 = 23$ and $a_{10} = 59$.<br><strong>Step 1: find $d$.</strong> Six steps add $59 - 23 = 36$, so $d = 6$.<br><strong>Step 2: find the first term.</strong> $a_1 = 23 - 3(6) = 5$.<br><strong>Step 3: find the $25$th term.</strong> $a_{25} = 5 + 24(6) = 149$.',
         trap='Using $25$ steps in Step 3, which gives $155$. The $25$th term is $24$ steps past the first term.',
         micro=dict(q='The $6$th term of the geometric sequence $5, 15, 45, \\ldots$ is', accept=['1215'],
                    exp='The common ratio is $3$, so the $6$th term is $5 \\cdot 3^5 = 5 \\cdot 243 = 1215$.')),
    dict(ess=False, name='Rule 8: Systems of linear inequalities',
         rule='solid line for $\\le$ or $\\ge$, dashed for $&lt;$ or $&gt;$ &nbsp;·&nbsp; test a point to choose the side',
         say='When a question shows a shaded graph, write the equation of each boundary line first. Then test one point from inside the shaded region to choose each sign.',
         fig='s8',
         prob='The shaded region in the figure is the graph of a system of two inequalities. One boundary line passes through $(0, 4)$ and $(4, 0)$. The other passes through $(0, -2)$ and $(2, 0)$. Both lines are solid. Which system does the graph show?',
         sol='<strong>Given:</strong> a solid line through $(0, 4)$ and $(4, 0)$, a solid line through $(0, -2)$ and $(2, 0)$, and the shaded region between them.<br><strong>Step 1: write the first line.</strong> The slope is $\\dfrac{0 - 4}{4 - 0} = -1$ and the $y$-intercept is $4$, so the line is $y = -x + 4$.<br><strong>Step 2: write the second line.</strong> The slope is $\\dfrac{0 - (-2)}{2 - 0} = 1$ and the $y$-intercept is $-2$, so the line is $y = x - 2$.<br><strong>Step 3: test a point.</strong> The origin is in the shaded region. For the first line, $0 \\le -0 + 4$ is true, so the inequality is $y \\le -x + 4$. For the second, $0 \\ge 0 - 2$ is true, so the inequality is $y \\ge x - 2$.<br><strong>Step 4: state the system.</strong> $y \\le -x + 4$ and $y \\ge x - 2$. Both lines are solid, so both signs include “or equal to.”',
         trap='Choosing the signs from which line looks higher on the page. Test a point that is clearly inside the shaded region, such as the origin, in each inequality.',
         micro=dict(q='The point $(1, k)$ is a solution of the system $y \\le -x + 4$ and $y \\ge x - 2$. The greatest possible value of $k$ is', accept=['3'],
                    exp='At $(1, k)$, the first inequality gives $k \\le 3$ and the second gives $k \\ge -1$. The greatest possible value is $3$.')),
]
LAST_STARRED_STEP_INDEX = 4

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Equations and inequalities', items=[
        dict(q='If $7x - 12 = 3x + 20$, then $x =$', accept=['8'], exp='$4x = 32$, so $x = 8$.'),
        dict(q='If $\\dfrac{3x}{5} - 2 = 7$, then $x =$', accept=['15'], exp='$\\dfrac{3x}{5} = 9$, so $3x = 45$ and $x = 15$.'),
        dict(q='If $4(x + 2) - 3(x - 5) = 30$, then $x =$', accept=['7'], exp='$4x + 8 - 3x + 15 = 30$, so $x + 23 = 30$ and $x = 7$.'),
        dict(q='The least integer that satisfies $-2x + 9 < 1$ is', accept=['5'], exp='$-2x < -8$. Dividing by $-2$ reverses the sign: $x > 4$. The least integer greater than $4$ is $5$.'),
    ]),
    dict(sec='B. Lines and systems', items=[
        dict(q='The slope of the line through $(2, -3)$ and $(8, 9)$ is', accept=['2'], exp='$\\dfrac{9 - (-3)}{8 - 2} = \\dfrac{12}{6} = 2$.'),
        dict(q='The $y$-intercept of the line $5x + 2y = 18$ is', accept=['9'], exp='Set $x = 0$: $2y = 18$, so $y = 9$.'),
        dict(q='The slope of a line perpendicular to $y = -\\dfrac{2}{5}x + 1$ is', accept=['5/2', '2.5'], exp='The negative reciprocal of $-\\dfrac{2}{5}$ is $\\dfrac{5}{2}$.'),
        dict(q='If $2x + y = 13$ and $x - y = 2$, then $y =$', accept=['3'], exp='Add the equations: $3x = 15$, so $x = 5$. Then $5 - y = 2$ gives $y = 3$.'),
    ]),
    dict(sec='C. Quadratics', items=[
        dict(q='The positive solution of $x^2 - 2x - 35 = 0$ is', accept=['7'], exp='$(x - 7)(x + 5) = 0$, so $x = 7$ or $x = -5$.'),
        dict(q='The sum of the solutions of $x^2 - 9x + 14 = 0$ is', accept=['9'], exp='$(x - 2)(x - 7) = 0$, so the solutions are $2$ and $7$, and $2 + 7 = 9$.'),
        dict(q='The $x$-coordinate of the vertex of the graph of $y = 2x^2 - 12x + 7$ is', accept=['3'], exp='$x = -\\dfrac{b}{2a} = \\dfrac{12}{4} = 3$.'),
        dict(q='The smaller solution of $(x - 6)^2 = 49$ is', accept=['-1'], exp='$x - 6 = 7$ or $x - 6 = -7$, so $x = 13$ or $x = -1$.'),
    ]),
    dict(sec='D. Functions, exponents and sequences', items=[
        dict(q='If $f(x) = 5 - 3x$, then $f(-4) =$', accept=['17'], exp='$5 - 3(-4) = 5 + 12 = 17$.'),
        dict(q='If $f(x) = x^2 + 1$ and $g(x) = 2x - 3$, then $f(g(4)) =$', accept=['26'], exp='$g(4) = 5$, and $f(5) = 25 + 1 = 26$.'),
        dict(q='$16^{3/4} =$', accept=['8'], exp='The fourth root of $16$ is $2$, and $2^3 = 8$.'),
        dict(q='The $12$th term of the arithmetic sequence $50, 46, 42, \\ldots$ is', accept=['6'], exp='$d = -4$, so the $12$th term is $50 + 11(-4) = 6$.'),
    ]),
    dict(sec='E. Systems of inequalities', items=[
        dict(q='Of the points $(0, 0)$, $(1, 2)$, $(2, 5)$ and $(3, -1)$, the number that are solutions of the system $y < 2x + 1$ and $y \\ge -x + 3$ is', accept=['1'],
             exp='Only $(1, 2)$ works: $2 < 3$ and $2 \\ge 2$ are both true. The points $(0, 0)$ and $(3, -1)$ fail the second inequality, and $(2, 5)$ is on the dashed line, because $5 < 5$ is false.'),
        dict(q='The boundary lines of $y \\le x + 5$ and $y \\ge 3x - 1$ cross at the point where $x =$', accept=['3'],
             exp='Set $x + 5 = 3x - 1$. Then $6 = 2x$, so $x = 3$. The corner of the shaded region is $(3, 8)$.'),
        dict(q='The point $(3, k)$ is on the boundary line of $4x - 2y > 10$. Then $k =$', accept=['1'],
             exp='On the boundary line, $4x - 2y = 10$. At $(3, k)$ that is $4(3) - 2k = 10$, so $2k = 2$ and $k = 1$. Solving the inequality for $y$ gives $y < 2x - 5$: a dashed line, with the solutions below it.'),
        dict(q='The point $(4, k)$ is a solution of $y > x - 1$ and $y < 6$, and $k$ is a whole number. The number of possible values of $k$ is', accept=['2'],
             exp='At $(4, k)$, the first inequality gives $k > 3$ and the second gives $k < 6$. The whole numbers between them are $4$ and $5$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem='If $5x - 9 = 3x + 7$, what is the value of $4x$?',
         options=['$-4$', '$8$', '$16$', '$32$'], correct=3,
         sol='<strong>Given:</strong> $5x - 9 = 3x + 7$. The question asks for $4x$.<br><br>Subtract $3x$ and add $9$: $2x = 16$, so $x = 8$. Then $4x = 32$.',
         trap='Choice B is $x$ and choice C is $2x$. Both appear on the way to the answer, so check what the question asks for before you choose.'),
    dict(ess=True, type='mc', diff='Easy',
         stem='What is the slope of the line $3x + 4y = 24$ in the standard $(x, y)$ coordinate plane?',
         options=['$-\\dfrac{4}{3}$', '$-\\dfrac{3}{4}$', '$\\dfrac{3}{4}$', '$6$'], correct=1,
         sol='<strong>Given:</strong> a line in standard form.<br><br>Solve for $y$: $4y = -3x + 24$, so $y = -\\dfrac{3}{4}x + 6$. The slope is $-\\dfrac{3}{4}$.',
         trap='Choice D is the $y$-intercept. Choice C drops the negative sign that appears when $3x$ moves to the other side.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem='For the function $f(x) = 2x^2 - 5x + 3$, what is $f(-3)$?',
         options=['$-30$', '$6$', '$36$', '$54$'], correct=2,
         sol='<strong>Given:</strong> $f(x) = 2x^2 - 5x + 3$ and the input $-3$.<br><br>$f(-3) = 2(-3)^2 - 5(-3) + 3$ $= 2(9) + 15 + 3 = 36$.',
         trap='Choice B comes from $-5(-3) = -15$. Choice A also treats $(-3)^2$ as $-9$. Put the input in parentheses each time it appears.'),
    dict(ess=True, type='mc', diff='Medium', fig='p4',
         stem='The line shown in the standard $(x, y)$ coordinate plane above passes through $(0, -2)$ and $(4, 1)$. Which of the following is an equation of the line?',
         options=['$y = \\dfrac{4}{3}x - 2$', '$y = \\dfrac{3}{4}x - 2$', '$y = -\\dfrac{3}{4}x - 2$', '$y = \\dfrac{3}{4}x + 2$'], correct=1,
         sol='<strong>Given:</strong> the points $(0, -2)$ and $(4, 1)$.<br><br>The slope is $\\dfrac{1 - (-2)}{4 - 0} = \\dfrac{3}{4}$. The line crosses the $y$-axis at $(0, -2)$, so $b = -2$. The equation is $y = \\dfrac{3}{4}x - 2$.',
         trap='Choice A has the slope upside down, as run over rise. The line rises $3$ units over a run of $4$.',
         desmos=['y=\\frac{3}{4}x-2', '(0,-2)', '(4,1)']),
    dict(ess=True, type='mc', diff='Medium',
         stem='A theater sold $120$ tickets to a show. Balcony tickets cost $12$ dollars each and floor tickets cost $20$ dollars each. Ticket sales totaled $2{,}040$ dollars. How many floor tickets were sold?',
         options=['$45$', '$60$', '$75$', '$102$'], correct=2,
         sol='<strong>Given:</strong> $120$ tickets and $2{,}040$ dollars. Let $b$ be the number of balcony tickets and $f$ the number of floor tickets.<br><br>$b + f = 120$ and $12b + 20f = 2{,}040$. Substitute $b = 120 - f$: $12(120 - f) + 20f = 2{,}040$, so $1{,}440 + 8f = 2{,}040$ and $f = 75$.<br>Check: $b = 45$, and $12(45) + 20(75)$ $= 540 + 1{,}500 = 2{,}040$. ✓',
         trap='Choice A is the number of balcony tickets. Label each variable when you set up the system, so you can report the one the question asks for.'),
    dict(ess=True, type='mc', diff='Medium',
         stem='What is the sum of the solutions of the equation $2x^2 - 3x - 20 = 0$?',
         options=['$-10$', '$-\\dfrac{3}{2}$', '$\\dfrac{3}{2}$', '$\\dfrac{13}{2}$'], correct=2,
         sol='<strong>Given:</strong> $2x^2 - 3x - 20 = 0$. The question asks for the sum of the solutions.<br><br>Factor: $(2x + 5)(x - 4) = 0$, so $x = -\\dfrac{5}{2}$ or $x = 4$. The sum is $4 - \\dfrac{5}{2} = \\dfrac{3}{2}$.<br>A shorter path: for $ax^2 + bx + c = 0$, the solutions add to $-\\dfrac{b}{a} = \\dfrac{3}{2}$.',
         trap='Choice A is the product of the solutions. Choice D adds $4$ and $\\dfrac{5}{2}$, which reverses the sign of one solution.',
         desmos=['y=2x^2-3x-20']),
    dict(ess=True, type='mc', diff='Medium',
         stem='Which of the following describes all solutions of the inequality $7 - 3x \\ge 2x - 18$?',
         options=['$x \\le 5$', '$x \\ge 5$', '$x \\le -5$', '$x \\ge -5$'], correct=0,
         sol='<strong>Given:</strong> $7 - 3x \\ge 2x - 18$.<br><br>Add $3x$ and add $18$: $25 \\ge 5x$, so $5 \\ge x$, which is $x \\le 5$.<br>Check with $x = 0$: $7 \\ge -18$ is true, and $0$ is in $x \\le 5$. ✓',
         trap='Choice B reads $5 \\ge x$ as $x \\ge 5$. If you move the $x$ terms the other way, you get $-5x \\ge -25$, and dividing by $-5$ reverses the sign to give the same result.'),
    dict(ess=False, type='mc', diff='Medium',
         stem='Which of the following expressions is equivalent to $\\dfrac{(2x^3y)^4}{8x^5y^6}$ for all nonzero $x$ and $y$?',
         options=['$\\dfrac{x^7}{y^2}$', '$\\dfrac{2x^2}{y^2}$', '$2x^7y^2$', '$\\dfrac{2x^7}{y^2}$'], correct=3,
         sol='<strong>Given:</strong> a power of a product, divided by a single term.<br><br>$(2x^3y)^4 = 16x^{12}y^4$. Then $\\dfrac{16x^{12}y^4}{8x^5y^6} = 2x^{12 - 5}y^{4 - 6}$ $= 2x^7y^{-2} = \\dfrac{2x^7}{y^2}$.',
         trap='Choice A uses $2 \\cdot 4 = 8$ for the coefficient in place of $2^4 = 16$. Choice B adds the exponents $3$ and $4$ where they should be multiplied.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem='Let $f(x) = x^2 - 3$ and $g(x) = 2x + 1$. Which of the following expressions is equal to $f(g(x))$?',
         options=['$2x^2 - 5$', '$4x^2 - 2$', '$4x^2 + 4x - 2$', '$2x^3 + x^2 - 6x - 3$'], correct=2,
         sol='<strong>Given:</strong> $f(x) = x^2 - 3$ and $g(x) = 2x + 1$.<br><br>Put $g(x)$ in place of $x$ in $f$: $f(g(x)) = (2x + 1)^2 - 3$ $= 4x^2 + 4x + 1 - 3$ $= 4x^2 + 4x - 2$.',
         trap='Choice A is $g(f(x))$, the other order. Choice B squares $2x + 1$ term by term and loses the $4x$. Choice D is the product $f(x) \\cdot g(x)$.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem='In an arithmetic sequence, the $3$rd term is $17$ and the $8$th term is $52$. What is the $20$th term?',
         options=['$129$', '$136$', '$140$', '$143$'], correct=1,
         sol='<strong>Given:</strong> $a_3 = 17$ and $a_8 = 52$.<br><br>Five steps add $52 - 17 = 35$, so $d = 7$. The first term is $17 - 2(7) = 3$. The $20$th term is $3 + 19(7) = 136$.<br>Another path: the $20$th term is $12$ steps past the $8$th, and $52 + 12(7) = 136$.',
         trap='Choice D uses $20$ steps from the first term. The $20$th term is $19$ steps past the first.'),
    dict(ess=False, type='mc', diff='Medium-hard', fig='p11',
         stem='The shaded region in the standard $(x, y)$ coordinate plane above is the graph of a system of two inequalities. The dashed boundary line passes through $(0, -1)$ and $(2, 3)$. The solid boundary line passes through $(0, 4)$ and $(2, 3)$. Which system does the graph show?',
         options=['$y > 2x - 1$ and $y \\le -\\dfrac{1}{2}x + 4$', '$y < 2x - 1$ and $y \\le -\\dfrac{1}{2}x + 4$', '$y \\ge 2x - 1$ and $y < -\\dfrac{1}{2}x + 4$', '$y < 2x - 1$ and $y \\ge -\\dfrac{1}{2}x + 4$'], correct=0,
         sol='<strong>Given:</strong> a dashed line through $(0, -1)$ and $(2, 3)$, a solid line through $(0, 4)$ and $(2, 3)$, and a shaded region that contains the origin.<br><br><strong>Write the dashed line:</strong> the slope is $\\dfrac{3 - (-1)}{2 - 0} = 2$ and the $y$-intercept is $-1$, so the line is $y = 2x - 1$.<br><strong>Write the solid line:</strong> the slope is $\\dfrac{3 - 4}{2 - 0} = -\\dfrac{1}{2}$ and the $y$-intercept is $4$, so the line is $y = -\\dfrac{1}{2}x + 4$.<br><strong>Test the origin:</strong> $0 > 2(0) - 1$ is true, and the line is dashed, so $y > 2x - 1$. Also, $0 \\le -\\dfrac{1}{2}(0) + 4$ is true, and the line is solid, so $y \\le -\\dfrac{1}{2}x + 4$.',
         trap='Choice B shades the side of the dashed line that does not contain the origin. Choice C switches which line is dashed: a dashed line goes with $&lt;$ or $&gt;$, and a solid line goes with $\\le$ or $\\ge$. Choice D reverses both signs, which gives the region on the far side of both lines.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem='For what value of $k$ does the system of equations below have no solution?<br><br>$$6x - 4y = 10$$ $$9x + ky = 7$$',
         options=['$-9$', '$-6$', '$6$', '$9$'], correct=1,
         sol='<strong>Given:</strong> two linear equations and an unknown coefficient $k$.<br><br>A system has no solution when the lines are parallel: same slope, different $y$-intercepts. Multiply the first equation by $\\dfrac{3}{2}$ so the $x$ terms match: $9x - 6y = 15$. For the left sides to match, $k = -6$. Then the equations read $9x - 6y = 15$ and $9x - 6y = 7$, which cannot both be true.',
         trap='Matching the $x$ and $y$ coefficients is what makes the lines parallel. Then check the constants: if they also matched, the two equations would be the same line, with infinitely many solutions.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem='The equation $x^2 - 10x + c = 0$ has exactly one real solution. What is the value of $c$?',
         options=['$-25$', '$5$', '$10$', '$25$'], correct=3,
         sol='<strong>Given:</strong> $a = 1$, $b = -10$, and one real solution.<br><br>One real solution means the discriminant is $0$: $(-10)^2 - 4(1)(c) = 0$, so $100 = 4c$ and $c = 25$. The equation is $(x - 5)^2 = 0$.',
         trap='Choice B is the solution, $x = 5$, not the value of $c$. A quadratic with one solution is a perfect square, which gives a second way to find $c$: half of $10$, squared.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem='The function $f$ is linear, with $f(2) = 7$ and $f(6) = 19$. What is $f(10)$?',
         options=['$25$', '$28$', '$31$', '$37$'], correct=2,
         sol='<strong>Given:</strong> two input-output pairs of a linear function: $(2, 7)$ and $(6, 19)$.<br><br>The slope is $\\dfrac{19 - 7}{6 - 2} = 3$. From $x = 6$ to $x = 10$ is $4$ more units, so the output rises by $4(3) = 12$: $f(10) = 19 + 12 = 31$.<br>The full rule is $f(x) = 3x + 1$, and $3(10) + 1 = 31$.',
         trap='A linear function changes by the same amount over equal steps. Here the inputs $2$, $6$ and $10$ are equally spaced, so the outputs are too: $7$, $19$, $31$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem='A ball is thrown upward, and its height, in feet, $t$ seconds after it is thrown is $h(t) = -16t^2 + 64t + 5$. What is the maximum height, in feet, that the ball reaches?',
         options=['$69$', '$101$', '$133$', '$197$'], correct=0,
         sol='<strong>Given:</strong> $h(t) = -16t^2 + 64t + 5$, a parabola that opens downward.<br><br>The maximum is at the vertex: $t = -\\dfrac{b}{2a} = -\\dfrac{64}{2(-16)} = 2$. Then $h(2) = -16(4) + 128 + 5 = 69$.',
         trap='The vertex formula gives the time, $t = 2$. The question asks for the height, so one more step is needed. Choice D comes from treating $-16(2)^2$ as $+64$.',
         desmos=['y=-16x^2+64x+5']),
    dict(ess=False, type='mc', diff='Hard',
         stem='If $2^{x + 3} \\cdot 4^x = 8^5$, what is the value of $x$?',
         options=['$3$', '$4$', '$5$', '$6$'], correct=1,
         sol='<strong>Given:</strong> powers of $2$, $4$ and $8$, which can all be written with base $2$.<br><br>$4^x = 2^{2x}$ and $8^5 = 2^{15}$. The left side is $2^{x + 3} \\cdot 2^{2x} = 2^{3x + 3}$. So $3x + 3 = 15$ and $x = 4$.<br>Check: $2^7 \\cdot 4^4 = 128 \\cdot 256 = 32{,}768 = 8^5$. ✓',
         trap='Rewrite every power with the same base before you combine exponents. Choice D treats $4^x$ as $2^x$, and choice C leaves out the $+3$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem='In the standard $(x, y)$ coordinate plane, the line $y = 2x + k$ intersects the parabola $y = x^2 - 4x + 3$ at exactly one point. What is the value of $k$?',
         options=['$-6$', '$-3$', '$3$', '$6$'], correct=0,
         sol='<strong>Given:</strong> a line and a parabola that meet at one point.<br><br><strong>Step 1: set them equal.</strong> $x^2 - 4x + 3 = 2x + k$, so $x^2 - 6x + (3 - k) = 0$.<br><strong>Step 2: one intersection means one solution.</strong> The discriminant is $0$: $36 - 4(3 - k) = 0$, so $3 - k = 9$ and $k = -6$.<br>Check: $x^2 - 6x + 9 = (x - 3)^2$, so the graphs meet only at $x = 3$.',
         trap='Two graphs meet where their equations are equal, and the number of meeting points is the number of solutions. This question pairs Rule 3 with the discriminant from Rule 4.',
         desmos=['y=x^2-4x+3', 'y=2x-6']),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q='If $3(x - 4) = 2x + 5$, what is the value of $x$?',
         opts=['$-7$', '$\\dfrac{17}{5}$', '$9$', '$17$'], correct=3,
         exp='Distribute: $3x - 12 = 2x + 5$, so $x = 17$. The value $9$ comes from multiplying only the $x$ by $3$.'),
    dict(q='Which of the following lines is parallel to the line $y = 3x - 2$?',
         opts=['$y = -3x + 2$', '$y = \\dfrac{1}{3}x - 2$', '$6x - 2y = 5$', '$x + 3y = 6$'], correct=2,
         exp='Parallel lines have equal slopes. $6x - 2y = 5$ becomes $y = 3x - \\dfrac{5}{2}$, which has slope $3$.'),
    dict(q='For $f(x) = x^2 - 2x$, what is $f(5) - f(-1)$?',
         opts=['$8$', '$12$', '$14$', '$18$'], correct=1,
         exp='$f(5) = 25 - 10 = 15$ and $f(-1) = 1 + 2 = 3$, so the difference is $12$.'),
]

# ───────────────────────── Figures ─────────────────────────
FIGS = {
    'r_line': dict(xmin=-2, xmax=6, ymin=-2, ymax=6, w=300, h=300,
                   alt='the line y = two thirds x + 1 through the points (0, 1) and (3, 3), with a run of 3 and a rise of 2 marked',
                   lines=[dict(m=2 / 3, b=1)],
                   segs=[dict(x1=0, y1=1, x2=3, y2=1), dict(x1=3, y1=1, x2=3, y2=3)],
                   points=[dict(x=0, y=1), dict(x=3, y=3)],
                   labels=[dict(x=0, y=1, text='(0, 1)', cls='up', dx=-40, dy=-6), dict(x=3, y=3, text='(3, 3)', cls='up', dx=-40, dy=-6),
                           dict(x=1.5, y=1, text='run 3', cls='up', dx=-14, dy=16), dict(x=3, y=2, text='rise 2', cls='up', dx=8, dy=4)]),
    'r_par': dict(xmin=-3, xmax=5, ymin=-5, ymax=6, w=300, h=280,
                  alt='the parabola y = x squared minus 2x minus 3, crossing the x-axis at -1 and 3, with its vertex at (1, -4)',
                  curves=[dict(a=1, b=-2, c=-3)],
                  segs=[dict(x1=1, y1=0, x2=1, y2=-4)],
                  points=[dict(x=-1, y=0), dict(x=3, y=0), dict(x=1, y=-4)],
                  labels=[dict(x=-1, y=0, text='(−1, 0)', cls='up', dx=-48, dy=-8), dict(x=3, y=0, text='(3, 0)', cls='up', dx=8, dy=-8),
                          dict(x=1, y=-4, text='vertex (1, −4)', cls='up', dx=10, dy=12)]),
    's2': dict(xmin=-5, xmax=7, ymin=-5, ymax=6, w=320, h=297,
               alt='line l through (-3, 4) and (5, -2), and line k through (3, 1), perpendicular to line l',
               lines=[dict(m=-0.75, b=1.75, label='ℓ', lx=-4.3, ly=5, dx=-12, dy=14), dict(m=4 / 3, b=-3, cls='ln2', label='k', lx=5.5, ly=4.33, dx=10, dy=6)],
               points=[dict(x=-3, y=4), dict(x=5, y=-2), dict(x=3, y=1)],
               labels=[dict(x=-3, y=4, text='(−3, 4)', cls='up', dx=6, dy=-6), dict(x=5, y=-2, text='(5, −2)', cls='up', dx=-52, dy=14),
                       dict(x=3, y=1, text='(3, 1)', cls='up', dx=10, dy=6)]),
    'p4': dict(xmin=-3, xmax=6, ymin=-4, ymax=4, w=320, h=289,
               alt='a line through the points (0, -2) and (4, 1)',
               lines=[dict(m=0.75, b=-2)],
               points=[dict(x=0, y=-2), dict(x=4, y=1)],
               labels=[dict(x=0, y=-2, text='(0, −2)', cls='up', dx=8, dy=14), dict(x=4, y=1, text='(4, 1)', cls='up', dx=-42, dy=-8)]),
    # shaded regions: `poly` is the part of the window that satisfies the system, a line with cls='lnd' is a dashed boundary
    'r_ineq': dict(xmin=-3, xmax=6, ymin=-3, ymax=6, w=300, h=300,
                   alt='the solid line y = x + 2 and the dashed line y = -2x + 2, which cross at (0, 2). The region below the solid line and above the dashed line is shaded, and it contains the point (3, 1)',
                   poly=[[0, 2], [4, 6], [6, 6], [6, -3], [2.5, -3]],
                   lines=[dict(m=1, b=2), dict(m=-2, b=2, cls='lnd')],
                   points=[dict(x=3, y=1), dict(x=1, y=3), dict(x=2, y=-2)],
                   labels=[dict(x=3, y=1, text='(3, 1)', cls='up', dx=8, dy=5), dict(x=1, y=3, text='(1, 3)', cls='up', dx=10, dy=17),
                           dict(x=2, y=-2, text='(2, −2)', cls='up', dx=-50, dy=6)]),
    's8': dict(xmin=-3, xmax=6, ymin=-3, ymax=5, w=300, h=272,
               alt='two solid lines, one through (0, 4) and (4, 0) and one through (0, -2) and (2, 0), which cross at (3, 1). The region to the left of that point, between the two lines, is shaded, and it contains the origin',
               poly=[[3, 1], [-1, 5], [-3, 5], [-3, -3], [-1, -3]],
               lines=[dict(m=-1, b=4), dict(m=1, b=-2)],
               points=[dict(x=0, y=4), dict(x=4, y=0), dict(x=0, y=-2), dict(x=2, y=0)],
               labels=[dict(x=0, y=4, text='(0, 4)', cls='up', dx=8, dy=-4), dict(x=4, y=0, text='(4, 0)', cls='up', dx=2, dy=-9),
                       dict(x=0, y=-2, text='(0, −2)', cls='up', dx=8, dy=14), dict(x=2, y=0, text='(2, 0)', cls='up', dx=9, dy=17)]),
    'p11': dict(xmin=-4, xmax=5, ymin=-3, ymax=6, w=300, h=300,
                alt='a dashed line through (0, -1) and (2, 3) and a solid line through (0, 4) and (2, 3). The region to the left of (2, 3), above the dashed line and below the solid line, is shaded, and it contains the origin',
                poly=[[2, 3], [-4, 6], [-4, -3], [-1, -3]],
                lines=[dict(m=-0.5, b=4), dict(m=2, b=-1, cls='lnd')],
                points=[dict(x=0, y=-1), dict(x=2, y=3), dict(x=0, y=4)],
                labels=[dict(x=0, y=-1, text='(0, −1)', cls='up', dx=8, dy=12), dict(x=2, y=3, text='(2, 3)', cls='up', dx=17, dy=-7),
                        dict(x=0, y=4, text='(0, 4)', cls='up', dx=8, dy=-6)]),
}

# parabola support for the shell's coordinate-figure renderer (the triangles shell has none)
CURVES_JS = r"""
    (o.curves || []).forEach(function(c) {
        var d = '', pen = false, n = 240;
        for (var k = 0; k <= n; k++) {
            var x = xmin + (xmax - xmin) * k / n, y = c.a * x * x + c.b * x + c.c;
            if (y < ymin - 1e-9 || y > ymax + 1e-9) { pen = false; continue; }
            d += (pen ? ' L' : ' M') + X(x).toFixed(1) + ',' + Y(y).toFixed(1); pen = true;
        }
        s += '<path class="' + (c.cls || 'ln') + '" d="' + d + '"/>';
    });
"""


def js_data(obj):
    def walk(o):
        if isinstance(o, str):
            return nw(o)
        if isinstance(o, list):
            return [walk(x) for x in o]
        if isinstance(o, dict):
            return {k: (v if k in ('accept', 'desmos', 'options', 'opts') else walk(v)) for k, v in o.items()}
        return o
    return json.dumps(walk(obj), ensure_ascii=False).replace('</', '<\\/')


def build(shell):
    html = series_links.strip(shell)          # the Triangles page without its links between the SAT sheets

    def sub(pattern, repl, count=1, flags=re.S):
        nonlocal html
        html, n = re.subn(pattern, lambda m: repl, html, flags=flags)
        assert n == count, 'expected %d match(es) for %r, got %d' % (count, pattern[:60], n)

    def swap(old, new, count=1):
        nonlocal html
        n = html.count(old)
        assert n == count, 'expected %d of %r, got %d' % (count, old[:60], n)
        html = html.replace(old, new)

    # data
    for name, data in (('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)):
        sub(r'^var %s = \[.*?\];$' % name, 'var %s = %s;' % (name, js_data(data)), flags=re.M)
    sub(r'^var FIGS = \{\n.*?^\};$', 'var FIGS = ' + json.dumps(FIGS, ensure_ascii=False, indent=1) + ';', flags=re.M | re.S)
    swap("    (o.segs || []).forEach(function(g) {\n        s += '<line class=\"' + (g.cls || 'dash') + '\" x1=\"' + X(g.x1)",
         CURVES_JS + "    (o.segs || []).forEach(function(g) {\n        s += '<line class=\"' + (g.cls || 'dash') + '\" x1=\"' + X(g.x1)")

    # a dashed boundary line for a strict inequality (the shell's own dashed style is the thin one for helper segments)
    swap('.fig .ln2 { stroke: #BC6C26; stroke-width: 2; fill: none; }',
         '.fig .ln2 { stroke: #BC6C26; stroke-width: 2; fill: none; }\n.fig .lnd { stroke: #21442B; stroke-width: 2; stroke-dasharray: 7 5; fill: none; }')

    # keeps two stacked fractions on neighbouring lines from touching, in the page and in the tutor report
    # (a margin below a formula would lift it off the line of text)
    swap('.nw { white-space: nowrap; }', '.nw { white-space: nowrap; }\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }')
    swap('.nw{white-space:nowrap}', '.nw{white-space:nowrap}mjx-container[jax="SVG"] > svg{margin-top:4px}')

    # on a phone, tighter cells and smaller math let the two tables of tab 1 fit the screen, and a long rule name may take two lines
    swap('.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }',
         '.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }\n@media (max-width: 480px) { .tbl-wrap table.cases th, .tbl-wrap table.forms th { padding: 8px 5px; letter-spacing: 0.2px; font-size: 10.5px; } '
         '.tbl-wrap table.cases td, .tbl-wrap table.forms td { padding: 9px 5px; font-size: 14px; } .tbl-wrap table.forms td.fname { white-space: normal; } '
         '.tbl-wrap table.forms td.fmath { font-size: 16px; } .tbl-wrap table.forms td.fex { font-size: 14px; } }'
         '\n@media (max-width: 380px) { .tbl-wrap table.forms td.fmath { font-size: 15px; } .tbl-wrap table.forms td.fex { font-size: 13px; } }')

    # tab 1
    sub(r'<div class="ref-page">\n.*?\n</div>\n    </div>\n\n    <!-- ============ TAB 2',
        '<div class="ref-page">\n' + RULES + '</div>\n    </div>\n\n    <!-- ============ TAB 2')
    swap('<h2>Triangle rules</h2>', '<h2>Algebra and function rules</h2>')
    swap('>1. Triangle Rules</button>', '>1. Algebra &amp; Function Rules</button>')

    # titles, header, footer, storage key
    swap('SAT Math: Triangles', TITLE, 2)
    swap('CONCEPT + DRILLS &bull; TRIANGLES', 'CONCEPT + DRILLS &bull; ALGEBRA AND FUNCTIONS')
    swap('SAT MATH SERIES', 'ACT MATH')
    swap('&bull; SAT Math Series: Triangles', '&bull; ' + TITLE)
    swap('sat-triangles-sheet:rule', KEY, 5)
    swap('4. SAT-Style Practice</button>', '4. ACT-Style Practice</button>')

    # tab 2 intro and stepper hint
    sub(r'<p>The main idea behind these rules is simple:.*?</p>',
        nw('<p>The main idea behind these rules is simple: <strong>the form of an equation tells you which tool to use.</strong> '
           'A single linear equation asks you to undo operations. Two equations ask for substitution or elimination. An $x^2$ term '
           'asks you to set one side to $0$ and factor. Function notation asks you to substitute. Each question asks you to notice '
           'which of these you have been given, then use it.</p>'))
    swap("(i === 5 ? 'That was the last starred step. The next three cover rules that come up less often.' : '')",
         "(i === %d ? 'That was the last starred step. The next %s cover rules that come up less often.' : '')" % (LAST_STARRED_STEP_INDEX, {2: 'two', 3: 'three'}[len(STEPS) - 1 - LAST_STARRED_STEP_INDEX]))
    swap('Step 1 of 9', 'Step 1 of %d' % len(STEPS))

    # tab 3 note
    swap('There is no time limit here. Sketch a quick figure when a question does not give one. Enter angle measures as numbers, without the degree symbol.',
         'There is no time limit here. Work each one on paper, then type your answer. You can enter fractions as 5/2 or 2.5; both are accepted.')

    # tab 4
    swap('<h2>SAT-Style Practice: Choose Your Approach</h2>', '<h2>ACT-Style Practice: Choose Your Approach</h2>')
    sub(r'<p>Ten SAT-style questions in the two digital-test formats:.*?</p>',
        '<p>Eleven ACT-style questions, each with four answer choices. They move from easier questions through medium to medium-hard at the end, '
        'and two include a figure. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
        'Before you compute, identify the question type and note what the question asks for. A calculator is permitted on the ACT Math test, '
        'so one is available here: the button in the corner opens Desmos. Use it when it helps; for many of these questions, algebra on paper may be quicker. '
        'Once you feel comfortable, turn on the timer and aim for a steady pace of about one minute per question.</p>')
    swap("var dirs = { mc: 'Select one answer choice.'", "var dirs = { mc: 'Choose the best answer.'")
    swap('/* ================= Gauntlet (digital SAT formats) ================= */', '/* ================= Practice set (ACT format: all multiple choice) ================= */')
    swap('/* SAT-style tolerance: a decimal truncated or rounded to 3 places counts */', '/* tolerance: a decimal truncated or rounded to 3 places counts */')

    # the tutor report's own stylesheet has no axis style, so a coordinate figure would lose its axes there
    swap('.fig .circ{fill:none;stroke:#21442B;stroke-width:2}',
         '.fig .circ{fill:none;stroke:#21442B;stroke-width:2}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln2{stroke:#BC6C26;stroke-width:2;fill:none}'
         '.fig .lnd{stroke:#21442B;stroke-width:2;stroke-dasharray:7 5;fill:none}')

    # tab 5
    sub(r'<p>These eight questions build on the practice set,.*?</p>',
        '<p>These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter in the later part of the ACT Math test. '
        'Each is a rule you already have, paired with a second idea (a system with a missing coefficient, a quadratic with one solution, a linear function given by two values, '
        'a maximum in a word problem, three different bases, a line that touches a parabola). Work each one, then check it right away. '
        'Focus on understanding why each approach works, even when your first attempt needs adjusting. Questions marked <strong>&#9733; starred rule</strong> use the essential rules; '
        'the one marked <em>extra</em> leans on an unstarred rule.</p>')

    # tab 6
    sub(r'\(Shape: “When a right triangle has.*?”\)',
        nw('(Shape: “When a question gives me two equations, I ______ before I solve.”)'))
    swap('the next time a triangle shows up', 'the next time an algebra or functions question shows up')
    sub(r'<h3 [^>]*>Official extra reps</h3>.*?</div>\n    </div>\n</div>\n\n<div class="footer">',
        '<h3 style="font-family:\'Switzer\',\'Space Grotesk\',sans-serif; color:var(--brown-dark); margin-bottom:6px;">Where to practice next</h3>\n'
        '            <p style="font-size:14px;"><strong>Start with official ACT practice.</strong> ACT publishes free practice tests and sample questions. '
        'This sheet builds the strategies; an official practice test is where you meet the real questions. '
        '<a href="https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html" ' + LINK + '>Open ACT test prep &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For deeper practice on these skills, three sheets in the SAT series cover the same algebra in more detail: '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-1-Linear-Equations.html" ' + LINK + '>SAT Math: Linear Equations &#8594;</a>, '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-2-Quadratics.html" ' + LINK + '>SAT Math: Quadratics &#8594;</a> and '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-3-Functions.html" ' + LINK + '>SAT Math: Functions &#8594;</a></p>\n'
        '        </div>\n    </div>\n</div>\n\n<div class="footer">')

    # nothing from the triangles sheet should survive
    body = re.sub(r'data:image[^"]*', '', html)
    for word in ('riangle', 'Bluebook', 'College Board', 'Khan', 'hypotenuse', 'SAT-style', 'Similar Figures', 'Ready for the next topic'):
        assert word not in body, 'shell text survived: ' + word
    assert chr(8212) not in body, 'em dash in output'
    return html


if __name__ == '__main__':
    shell_path, out_path = sys.argv[1], sys.argv[2]
    out = build(open(shell_path, encoding='utf-8').read())
    open(out_path, 'w', encoding='utf-8').write(out)
    print('wrote', out_path, len(out), 'bytes')
