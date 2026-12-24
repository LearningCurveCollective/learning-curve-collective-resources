#!/usr/bin/env python3
"""Builds ACT-Math-Functions-and-Graphs.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_functions_graphs.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_quadratics_polynomials.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_functions_graphs.py imports this file and recomputes the answer key and the figures.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - a graph is a coordinate plane drawn by the shell's geometry-figure renderer: grid lines at the whole numbers, the
    two axes, and the graph itself drawn from the numbers of its question, so a figure and its question cannot drift apart.
    A graph made of straight pieces is drawn from its corner points. A curve is drawn as many short straight pieces
    computed from its formula, and it stops where it leaves the grid;
  - an endpoint that belongs to a graph is a filled circle and one that does not is an open circle, with the graph
    stopping at the edge of the open circle;
  - an asymptote, a mirror line or a graph shown only for comparison is drawn dashed.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Functions and Graphs'
KEY = 'act-functions-graphs-sheet:rule'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINK = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'
MINUS = '−'
FORMULA = r'(?<![\\$])\$((?:\\.|[^$\\])+)\$'          # one formula; \$ inside it is a dollar sign, not the end


def link(path, text):
    return '<a href="%s%s" %s>%s &#8594;</a>' % (SITE, path, LINK, text)


def nw(s):
    """Keep a formula together with the punctuation that follows it, or with the rest of a hyphenated word such as x-axis,
    unless the formula is long (a long one may need the whole line on a phone)."""
    def seen(tex):                                             # about the number of characters that the formula shows
        return len(re.sub(r'\s+|[{}^_]', '', re.sub(r'\\[a-zA-Z]+', 'x', tex)))

    def keep(m_):                                              # every formula is matched whole, so a match never starts at a closing dollar sign
        if not m_.group(2) or seen(m_.group(1)) > 28:
            return m_.group(0)
        return '<span class="nw">%s%s</span>' % m_.groups()
    return re.sub(r'(?<![\\$])(\$(?:\\.|[^$\\])+\$)(-[a-z]+[.,;:?]?|[.,;:?]|)', keep, s)


def ex(tag, body):
    return '<div class="ref-ex"><span class="exlab">Example %s</span>%s</div>\n' % (tag, body)


def frow(label, math_):
    return '<div class="frow"><div class="flabel">%s</div><div class="fmath">%s</div></div>\n' % (label, math_)


def note(body):
    return '<div class="ref-note">%s</div>\n' % body


def figslot(name):
    return '<div class="fig-slot" data-fig="%s"></div>\n' % name


def rule(n, name, lead, body, star=True):
    tag = ('<span class="star">&#9733;</span>' if star else '') + 'Rule %d' % n
    return ('<div class="ref-rule%s"><div class="ref-rule-line"><span class="rtag">%s</span><span class="rname">%s</span></div>\n'
            '<p class="ref-lead">%s</p>\n%s</div>\n') % (' ess' if star else '', tag, name, lead, body)


def mistake(n, name, body):
    return ('<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake %d</span>'
            '<span class="rname">%s</span></div><div class="ref-ex">%s</div></div>\n') % (n, name, body)


def table(head, rows):
    h = ''.join('<th>%s</th>' % c for c in head)
    b = ''.join('<tr><td class="fname">%s</td>%s</tr>\n' % (r[0], ''.join('<td>%s</td>' % c for c in r[1:])) for r in rows)
    return '<div class="tbl-wrap"><table class="cases"><thead><tr>%s</tr></thead><tbody>\n%s</tbody></table></div>\n' % (h, b)




def vtab(head, rows):
    """A small bordered table inside a question. The shell styles .vtab on the page and in the tutor report."""
    h = ''.join('<th>%s</th>' % c for c in head)
    b = ''.join('<tr><th>%s</th>%s</tr>' % (r[0], ''.join('<td>%s</td>' % c for c in r[1:])) for r in rows)
    return '<table class="vtab"><tr>%s</tr>%s</table>' % (h, b)


def m(v):
    """A number as math text."""
    return '$%s$' % v


# ───────────────────────── Data behind the figures ─────────────────────────
# Each graph is drawn from these numbers, and the text of its question uses the same numbers.
READ = dict(pts=[(-4, -2), (-1, 4), (3, -4), (6, 2)])         # Rule 1: a graph made of three straight pieces
DOM = dict(a=1, h=1, k=-3, lo=-1, hi=4)                       # Rule 2: y = (x - 1)^2 - 3 for -1 <= x < 4
SHIFT = dict(h=4, k=-2)                                       # Rule 3: y = |x| and y = |x - 4| - 2
FLIP = dict(h=2, k=2)                                         # Rule 4: y = (x - 2)^2 + 2 and its mirror image in the x-axis
PIECE = dict(m1=1, b1=4, m2=-2, b2=6, cut=1)                  # Rule 5: y = x + 4 for x < 1 and y = 6 - 2x for x >= 1
INV = dict(m=2, b=-3, p=(1, -1))                              # Rule 6: y = 2x - 3 and its inverse, with one point of each
END = dict(a=0.25, zeros=(-3, 0, 3))                          # Rule 7: y = (1/4)x(x + 3)(x - 3)
ASYM = dict(a=3, h=2, k=1)                                    # Rule 8: y = 3/(x - 2) + 1
S1 = dict(pts=[(-4, 5), (-1, -1), (2, 5), (6, 1)])            # step 1: a graph to read
FA = dict(pts=[(-5, 4), (2, -3), (4, 1), (6, -3)])            # skill A1 and A2: a graph to read
P1 = dict(pts=[(-5, 0), (-3, 4), (1, -4), (4, 2)])            # practice 1: a graph to read
P6 = dict(pts=[(-6, 4), (-3, -2), (1, 6), (4, 0)])            # practice 6: where a function is negative
C4 = dict(pts=[(-4, -3), (0, 5), (4, -3), (6, -2)])           # challenge 4: a function applied twice


def pw(name, *rows):
    """A piecewise function as the sheet prints it: one formula and its condition on each line."""
    return r'$%s = \begin{cases} %s \end{cases}$' % (name, r' \\ '.join(r'%s &amp; \text{if } %s' % r_ for r_ in rows))


# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">ACT lists its Functions reporting category at $17$ to $20$ percent of the scored math questions. '
    r'Its description of that category lists function definition, notation, representation and application, and it says that students find and apply important features of graphs. '
    r'This sheet covers five skills that questions about functions and their graphs often use: reading the graph of a function, domain and range, shifting a graph, '
    r'reflecting and stretching a graph, and piecewise functions. '
    r'Three less common skills complete the list: inverse functions, the end behavior of a polynomial, and the asymptotes of a rational function. '
    r'As you practice, start by identifying the question type. Then decide which rule connects what is given to what is asked, '
    r'and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Reading the graph of a function',
           r'The graph of $y = f(x)$ shows every input of the function together with its output. At each point of the graph, the $x$-coordinate is an input and the $y$-coordinate is the output, $f(x)$.',
           '<div class="fbox">\n'
           + frow('a value', r'to find $f(3)$, go to $3$ on the $x$-axis, move straight up or down to the graph, and read the $y$-coordinate there')
           + frow('an equation', r'to solve $f(x) = 2$, find every point of the graph at the height $2$ and read the $x$-coordinates. There may be more than one')
           + frow('intercepts', r'the $y$-intercept is $f(0)$. The $x$-intercepts are the solutions of $f(x) = 0$, which are also called the zeros of the function')
           + frow('positive and negative', r'$f(x)$ is positive where the graph is above the $x$-axis and negative where it is below')
           + frow('increasing and decreasing', 'a function is increasing where its graph rises from left to right, and decreasing where it falls')
           + frow('maximum and minimum', r'the maximum value is the $y$-coordinate of the highest point, and the minimum value is the $y$-coordinate of the lowest point')
           + frow('vertical line test', 'a graph is the graph of a function when no vertical line meets it more than once')
           + '</div>\n'
           + figslot('r_read')
           + ex('A', r'In the figure above, the point of the graph at $x = -1$ is $(-1, 4)$, so $f(-1) = 4$. In the same way, $f(0) = 2$ and $f(3) = -4$.')
           + ex('B', r'For the same graph, the equation $f(x) = 2$ has three solutions: $x = -2$, $x = 0$ and $x = 6$. The graph is at the height $2$ at those three values of $x$.')
           + ex('C', r'The graph crosses the $x$-axis at $-3$, $1$ and $5$, so those are the zeros of $f$. The $y$-intercept is $f(0) = 2$.')
           + ex('D', r'The graph is above the $x$-axis between $-3$ and $1$ and to the right of $5$, so $f(x)$ is positive for $-3 \lt x \lt 1$ and for $5 \lt x \leq 6$.')
           + ex('E', r'The function is increasing for $-4 \lt x \lt -1$ and for $3 \lt x \lt 6$, and it is decreasing for $-1 \lt x \lt 3$.')
           + ex('F', r'The highest point of the graph is $(-1, 4)$ and the lowest point is $(3, -4)$. The maximum value of $f$ is $4$, and the minimum value is $-4$.')
           + note(r'The notation $f(3)$ gives an input and asks for the output. The equation $f(x) = 3$ gives an output and asks for the inputs. Check which one a question gives you.'))
    + rule(2, 'Domain and range',
           r'The domain of a function is the set of inputs that it accepts, and the range is the set of outputs that it produces. '
           r'On a graph, the domain is how far the graph reaches left and right, and the range is how far it reaches down and up.',
           '<div class="fbox">\n'
           + frow('from a graph', r'read the domain along the $x$-axis and the range along the $y$-axis')
           + frow('endpoints', 'a filled circle is a point of the graph, and an open circle is not')
           + frow('a denominator', r'a value of $x$ that makes a denominator $0$ is not in the domain')
           + frow('a square root', 'the expression under a square root cannot be negative, and the square root itself is never negative')
           + frow('a quadratic', r'the range of a quadratic starts or ends at the $y$-coordinate of its vertex')
           + frow('a word problem', 'the domain is limited to the inputs that make sense, such as a time that is not negative')
           + '</div>\n'
           + figslot('r_dom')
           + ex('A', r'In the figure above, the graph reaches from $x = -1$ to $x = 4$. The filled circle at $(-1, 1)$ is a point of the graph and the open circle at $(4, 6)$ is not, so the domain is $-1 \leq x \lt 4$.')
           + ex('B', r'For the same graph, the lowest point is $(1, -3)$, and the graph rises toward the open circle at the height $6$. The range is $-3 \leq y \lt 6$.')
           + ex('C', r'For $f(x) = \dfrac{5}{x - 3}$, the denominator is $0$ when $x = 3$. The domain is every real number except $3$.')
           + ex('D', r'For $g(x) = \sqrt{x + 4}$, the expression under the root must be at least $0$: $x + 4 \geq 0$, so the domain is $x \geq -4$. A square root is never negative, so the range is $y \geq 0$.')
           + ex('E', r'For $f(x) = x^2 - 6x + 11$, the domain is every real number. The vertex is at $x = 3$, where $f(3) = 3^2 - 6 \cdot 3 + 11 = 2$, and the parabola opens upward, so the range is $y \geq 2$.')
           + ex('F', r'For $g(x) = \dfrac{1}{x^2 - 25}$, the denominator is $0$ when $x = 5$ or $x = -5$, so the domain is every real number except $5$ and $-5$.')
           + note(r'The domain is about $x$, and the range is about $y$. On a graph, scan from left to right for the domain and from bottom to top for the range.'))
    + rule(3, 'Shifting a graph',
           r'Adding a number to a function moves its graph without changing its shape. A number added outside the function moves the graph up or down, '
           r'and a number added to $x$ inside the function moves the graph left or right.',
           '<div class="fbox">\n'
           + frow('up and down', r'for a positive number $k$, $y = f(x) + k$ is the graph of $y = f(x)$ moved up $k$ units, and $y = f(x) - k$ is the graph moved down $k$ units')
           + frow('right and left', r'for a positive number $h$, $y = f(x - h)$ is the graph moved right $h$ units, and $y = f(x + h)$ is the graph moved left $h$ units')
           + frow('inside is opposite', r'a number added to $x$ moves the graph left, and a number subtracted from $x$ moves it right. Find where the inside is $0$ to see the direction')
           + frow('points', r'moving a graph right $h$ units and up $k$ units sends each point $(x, y)$ to $(x + h, y + k)$')
           + frow('vertex form', r'$y = (x - h)^2 + k$ is the graph of $y = x^2$ moved right $h$ and up $k$, so its vertex is $(h, k)$')
           + frow('absolute value', r'$y = |x - h| + k$ is a V shape with its corner at $(h, k)$')
           + '</div>\n'
           + figslot('r_shift')
           + ex('A', r'In the figure above, the dashed graph is $y = |x|$ and the solid graph is $y = |x - 4| - 2$. The solid graph is the dashed graph moved right $4$ units and down $2$ units, so its corner is at $(4, -2)$.')
           + ex('B', r'The graph of $y = x^2 + 3$ is the graph of $y = x^2$ moved up $3$ units. Its vertex is $(0, 3)$.')
           + ex('C', r'The graph of $y = (x + 5)^2$ is the graph of $y = x^2$ moved left $5$ units, because $x + 5$ is $0$ when $x$ is $-5$. Its vertex is $(-5, 0)$.')
           + ex('D', r'The point $(2, 7)$ is on the graph of $y = f(x)$. The graph of $y = f(x - 3) + 1$ is that graph moved right $3$ units and up $1$ unit, so it contains the point $(2 + 3, 7 + 1) = (5, 8)$.')
           + ex('E', r'The graph of $y = \sqrt{x}$ starts at $(0, 0)$. The graph of $y = \sqrt{x - 2} + 6$ is moved right $2$ units and up $6$ units, so it starts at $(2, 6)$.')
           + ex('F', r'The graph of $y = x^2$ is moved left $1$ unit and down $9$ units. The new graph is $y = (x + 1)^2 - 9$, and its vertex is $(-1, -9)$.')
           + ex('G', r'To move the line $y = 2x + 1$ right $3$ units, replace $x$ with $x - 3$: $y = 2(x - 3) + 1 = 2x - 5$.')
           + note(r'To check the direction of a shift, test a point. On $y = (x + 5)^2$, the lowest point is where $x + 5 = 0$, at $x = -5$, which is to the left of $0$.'))
    + rule(4, 'Reflecting and stretching a graph',
           r'Multiplying by a number changes the shape of a graph. A negative sign flips the graph over an axis, and a factor other than $1$ stretches it or presses it flatter.',
           '<div class="fbox">\n'
           + frow('over the x-axis', r'$y = -f(x)$ flips the graph over the $x$-axis, so each point $(x, y)$ goes to $(x, -y)$')
           + frow('over the y-axis', r'$y = f(-x)$ flips the graph over the $y$-axis, so each point $(x, y)$ goes to $(-x, y)$')
           + frow('vertical stretch', r'$y = a \cdot f(x)$ multiplies each $y$-coordinate by $a$. When $a$ is greater than $1$, the graph is stretched away from the $x$-axis. '
                                      r'When $a$ is between $0$ and $1$, it is pressed toward the $x$-axis')
           + frow('what stays', r'a vertical stretch and a flip over the $x$-axis leave the $x$-intercepts where they are, because $a \cdot 0 = 0$')
           + frow('vertex form', r'$y = a(x - h)^2 + k$ has its vertex at $(h, k)$. It opens upward when $a$ is positive and downward when $a$ is negative')
           + frow('even and odd', r'a function is even when $f(-x) = f(x)$ for every $x$, and its graph is its own mirror image in the $y$-axis. A function is odd when $f(-x) = -f(x)$ for every $x$')
           + '</div>\n'
           + figslot('r_flip')
           + ex('A', r'In the figure above, the dashed graph is $y = (x - 2)^2 + 2$ and the solid graph is $y = -(x - 2)^2 - 2$. Each point of the dashed graph is flipped over the $x$-axis, so the vertex $(2, 2)$ goes to $(2, -2)$.')
           + ex('B', r'The point $(3, -5)$ is on the graph of $y = f(x)$. The graph of $y = -f(x)$ contains $(3, 5)$, and the graph of $y = f(-x)$ contains $(-3, -5)$.')
           + ex('C', r'The point $(4, 6)$ is on the graph of $y = f(x)$. The graph of $y = 3f(x)$ contains $(4, 18)$, and the graph of $y = \dfrac{1}{2}f(x)$ contains $(4, 3)$.')
           + ex('D', r'The graph of $y = -2(x - 3)^2 + 5$ is the graph of $y = x^2$ flipped over the $x$-axis, stretched by a factor of $2$, and then moved right $3$ units and up $5$ units. '
                     r'Its vertex is $(3, 5)$, and it opens downward.')
           + ex('E', r'The function $f(x) = x^2 - 9$ has the zeros $3$ and $-3$. The function $4f(x) = 4x^2 - 36$ has the same zeros, so its graph crosses the $x$-axis at the same two points.')
           + ex('F', r'For $f(x) = x^4 - 3x^2$, replacing $x$ with $-x$ gives $f(-x) = (-x)^4 - 3(-x)^2$ $= x^4 - 3x^2$, which is $f(x)$ again. The function is even, and its graph is its own mirror image in the $y$-axis.')
           + note(r'A negative sign outside the function changes the outputs, so it flips the graph over the $x$-axis. A negative sign on $x$ inside the function changes the inputs, so it flips the graph over the $y$-axis.'))
    + rule(5, 'Piecewise functions',
           r'A piecewise function uses different formulas on different parts of its domain. To find a value, first decide which condition the input satisfies, and then use only the formula on that line.',
           '<div class="fbox">\n'
           + frow('a value', 'find the condition that the input satisfies, and use the formula on that line')
           + frow('the boundary', r'check which line includes the boundary value. The signs $\leq$ and $\geq$ include it, and the signs $\lt$ and $\gt$ do not')
           + frow('the graph', 'each formula is drawn only over its own part of the domain. A filled circle marks an endpoint that is included, and an open circle marks one that is not')
           + frow('an equation', r'to solve $f(x) = k$, solve with each formula, and keep only the solutions that satisfy the condition on the same line')
           + frow('a changing rate', 'a price or a rate that changes after a certain amount is a piecewise function')
           + frow('absolute value', r'$|x|$ is a piecewise function. It is $x$ when $x \geq 0$, and it is $-x$ when $x \lt 0$')
           + '</div>\n'
           + figslot('r_piece')
           + ex('A', r'The figure above shows ' + pw('f(x)', ('x + 4', r'x \lt 1'), ('6 - 2x', r'x \geq 1')) + r'. Because $-2 \lt 1$, the first formula gives $f(-2) = -2 + 4 = 2$.')
           + ex('B', r'For the same function, $f(1)$ uses the second formula, because the condition $x \geq 1$ includes $1$: $f(1) = 6 - 2 \cdot 1 = 4$. '
                     r'On the graph, the filled circle is at $(1, 4)$, and the open circle is at $(1, 5)$.')
           + ex('C', r'To solve $f(x) = 2$ for the same function, use each formula. The first gives $x + 4 = 2$, so $x = -2$, which satisfies $x \lt 1$. '
                     r'The second gives $6 - 2x = 2$, so $x = 2$, which satisfies $x \geq 1$. Both are solutions.')
           + ex('D', r'For ' + pw('g(x)', ('x^2', r'x \leq 0'), ('3x - 1', r'x \gt 0')) + r', the inputs $-3$ and $0$ use the first formula and the input $2$ uses the second: '
                     r'$g(-3) = 9$, $g(0) = 0$ and $g(2) = 5$.')
           + ex('E', r'To solve $g(x) = 4$ for the function in Example D, use each formula. The first gives $x^2 = 4$, so $x = 2$ or $x = -2$, and only $-2$ satisfies $x \leq 0$. '
                     r'The second gives $3x - 1 = 4$, so $x = \dfrac{5}{3}$, which satisfies $x \gt 0$. The solutions are $-2$ and $\dfrac{5}{3}$.')
           + ex('F', r'A parking garage charges $\$4$ for each of the first $3$ hours and $\$2$ for each hour after that. For $5$ hours, the cost is $4 \cdot 3 + 2 \cdot 2 = 16$ dollars: '
                     r'three hours at the first rate and two hours at the second.')
           + note(r'Only one formula applies to each input. Do not use both formulas and add the results.'))
    + rule(6, 'Inverse functions',
           r'An inverse function undoes the original function. If $f$ sends $a$ to $b$, then the inverse of $f$, written $f^{-1}$, sends $b$ back to $a$.',
           '<div class="fbox">\n'
           + frow('meaning', r'if $f(a) = b$, then $f^{-1}(b) = a$')
           + frow('to find it', r'write $y = f(x)$, swap $x$ and $y$, and solve for $y$')
           + frow('one value', r'to find a single value such as $f^{-1}(7)$, solve $f(x) = 7$. A formula for the inverse is not needed')
           + frow('check', r'$f(f^{-1}(x)) = x$ and $f^{-1}(f(x)) = x$')
           + frow('the graph', r'the graph of $f^{-1}$ is the graph of $f$ reflected across the line $y = x$, so each point $(a, b)$ goes to $(b, a)$')
           + frow('domain and range', r'the domain of $f^{-1}$ is the range of $f$, and the range of $f^{-1}$ is the domain of $f$')
           + frow('notation', r'$f^{-1}(x)$ does not mean $\dfrac{1}{f(x)}$. The $-1$ is part of the name of the function, not an exponent')
           + '</div>\n'
           + ex('A', r'For $f(x) = 2x - 3$, write $y = 2x - 3$ and swap the variables: $x = 2y - 3$. Then $2y = x + 3$, so $y = \dfrac{x + 3}{2}$. The inverse is $f^{-1}(x) = \dfrac{x + 3}{2}$.')
           + figslot('r_inv')
           + ex('B', r'The figure above shows $f(x) = 2x - 3$ and its inverse. The point $(1, -1)$ is on the graph of $f$, and the point $(-1, 1)$ is on the graph of $f^{-1}$. '
                     r'The two graphs are mirror images across the dashed line $y = x$.')
           + ex('C', r'To check Example A, put the inverse into $f$: $f(f^{-1}(x)) = 2 \cdot \dfrac{x + 3}{2} - 3 = x$.')
           + ex('D', r'A function has $f(1) = 6$, $f(2) = 9$ and $f(3) = 14$. Then $f^{-1}(9) = 2$, because $2$ is the input that gives the output $9$.')
           + ex('E', r'For $g(x) = x^3 + 1$, find $g^{-1}(28)$ by solving $x^3 + 1 = 28$. Then $x^3 = 27$ and $x = 3$, so $g^{-1}(28) = 3$.')
           + ex('F', r'The function $f(x) = x^2$ with the domain $x \geq 0$ has the inverse $f^{-1}(x) = \sqrt{x}$. Without the limit on the domain, the inputs $3$ and $-3$ would share the output $9$, and the function would have no inverse.')
           + note(r'An inverse reverses the steps of the function in the opposite order. The function $f(x) = 2x - 3$ multiplies by $2$ and then subtracts $3$, so its inverse adds $3$ and then divides by $2$.'), star=False)
    + rule(7, 'End behavior of polynomials',
           r'The end behavior of a graph describes what happens to $y$ as $x$ moves far to the right or far to the left. For a polynomial, the term with the highest power of $x$ decides it.',
           '<div class="fbox">\n'
           + frow('leading term', r'the term with the highest power of $x$. Its exponent is the degree, and its coefficient is the leading coefficient')
           + frow('even degree', 'both ends point the same way: up when the leading coefficient is positive, and down when it is negative')
           + frow('odd degree', 'the ends point opposite ways. When the leading coefficient is positive, the graph falls to the left and rises to the right. '
                                'When it is negative, the graph rises to the left and falls to the right')
           + frow('a product', 'to find the leading term of a product, multiply the leading terms of its factors')
           + frow('zeros and turns', r'a polynomial of degree $n$ has at most $n$ real zeros, and its graph has at most $n - 1$ turning points')
           + frow('crossing and touching', r'the graph crosses the $x$-axis at a zero that comes from a factor to the first power. At a zero that comes from a squared factor, it touches the axis and turns back')
           + '</div>\n'
           + figslot('r_end')
           + ex('A', r'The figure above shows $y = \dfrac{1}{4}x(x + 3)(x - 3)$. Its leading term is $\dfrac{1}{4}x^3$. The degree, $3$, is odd and the leading coefficient is positive, '
                     r'so the graph falls to the left and rises to the right. Its zeros are $0$, $-3$ and $3$.')
           + ex('B', r'For $y = -2x^4 + 5x^3 - 1$, the leading term is $-2x^4$. The degree is even and the leading coefficient is negative, so both ends of the graph point down.')
           + ex('C', r'For $y = 7x^2 - x^5$, the leading term is $-x^5$, although it is written last. The degree is odd and the leading coefficient is negative, so the graph rises to the left and falls to the right.')
           + ex('D', r'For $y = (x - 1)(x + 2)(3x - 4)$, the leading term is $x \cdot x \cdot 3x = 3x^3$. The graph falls to the left and rises to the right.')
           + ex('E', r'The polynomial $y = (x + 1)^2(x - 4)$ has the zeros $-1$ and $4$. Its graph touches the $x$-axis at $-1$ and turns back, because that factor is squared, and it crosses the $x$-axis at $4$.')
           + ex('F', r'The graph of a polynomial has both ends pointing up and three turning points. The degree is even, and it is at least $4$, because a polynomial of degree $n$ has at most $n - 1$ turning points.')
           + note(r'For large values of $x$, the leading term outgrows every other term. At $x = 100$, the term $x^3$ is $1{,}000{,}000$, and the term $9x$ is only $900$.'), star=False)
    + rule(8, 'Asymptotes of rational functions',
           r'An asymptote is a line that a graph gets closer and closer to. A rational function, which is a fraction with a polynomial on top and a polynomial on the bottom, '
           r'can have vertical and horizontal asymptotes.',
           '<div class="fbox">\n'
           + frow('vertical', r'simplify the fraction first. There is a vertical asymptote at each value of $x$ that makes the simplified denominator $0$')
           + frow('a hole', r'a factor that cancels leaves a hole in the graph at that value of $x$, not an asymptote')
           + frow('same degree', r'when the numerator and the denominator have the same degree, the horizontal asymptote is the line $y = c$, where $c$ is the ratio of the two leading coefficients')
           + frow('smaller on top', r'when the degree of the numerator is less than the degree of the denominator, the horizontal asymptote is $y = 0$')
           + frow('larger on top', 'when the degree of the numerator is greater than the degree of the denominator, there is no horizontal asymptote')
           + frow('shifted form', r'$y = \dfrac{a}{x - h} + k$ has the vertical asymptote $x = h$ and the horizontal asymptote $y = k$')
           + '</div>\n'
           + figslot('r_asym')
           + ex('A', r'The figure above shows $y = \dfrac{3}{x - 2} + 1$. Its vertical asymptote is the dashed line $x = 2$, where the denominator is $0$, and its horizontal asymptote is the dashed line $y = 1$.')
           + ex('B', r'For $y = \dfrac{2x + 1}{x - 4}$, the vertical asymptote is $x = 4$. The numerator and the denominator both have degree $1$, so the horizontal asymptote is $y = \dfrac{2}{1} = 2$.')
           + ex('C', r'For $y = \dfrac{5}{x^2 - 9}$, the denominator is $0$ at $x = 3$ and at $x = -3$, so the graph has two vertical asymptotes. '
                     r'The degree of the numerator is less than the degree of the denominator, so the horizontal asymptote is $y = 0$.')
           + ex('D', r'$\dfrac{x^2 - 4}{x - 2}$ $= \dfrac{(x + 2)(x - 2)}{x - 2}$ $= x + 2$ when $x$ is not $2$. The graph of $y = \dfrac{x^2 - 4}{x - 2}$ is the line $y = x + 2$ with a hole at $(2, 4)$, and it has no vertical asymptote.')
           + ex('E', r'For $y = \dfrac{6x^2 + 1}{2x^2 - 8}$, the horizontal asymptote is $y = \dfrac{6}{2} = 3$. The denominator is $0$ at $x = 2$ and at $x = -2$, and no factor cancels, so those are the vertical asymptotes.')
           + ex('F', r'For $y = \dfrac{x^2 + 1}{x - 3}$, the degree of the numerator is greater than the degree of the denominator, so there is no horizontal asymptote. The vertical asymptote is $x = 3$.')
           + note(r'To see a horizontal asymptote, try a large value of $x$. In Example B, $x = 1{,}000$ gives $y = \dfrac{2{,}001}{996}$, which is about $2.009$.'), star=False)
    + '<div class="divider"></div>\n<h2>Common mistakes and what to check</h2>\n'
    + '<p>These are common reading and direction mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'reading an output as an input', r'Suppose the points $(2, -1)$ and $(5, 2)$ are on the graph of $y = f(x)$. Then $f(2) = -1$, because $2$ is the input there. '
                 r'The solution of $f(x) = 2$ that these points show is $x = 5$, because there $2$ is the output.')
    + mistake(2, 'giving the range when the question asks for the domain', r'For $y = \sqrt{x - 3}$, the domain is $x \geq 3$ and the range is $y \geq 0$. '
                 r'The domain comes from the expression under the root, and the range comes from the outputs.')
    + mistake(3, 'moving a graph the wrong way', r'The graph of $y = (x + 2)^2$ is the graph of $y = x^2$ moved left $2$ units, not right. Its vertex is $(-2, 0)$, where $x + 2$ is $0$.')
    + mistake(4, 'flipping over the wrong axis', r'The point $(4, 3)$ is on the graph of $y = f(x)$. The graph of $y = -f(x)$ contains $(4, -3)$, not $(-4, 3)$. '
                 r'The negative sign is outside the function, so it changes the $y$-coordinate.')
    + mistake(5, 'using the wrong formula at the boundary', r'For ' + pw('f(x)', ('x^2', r'x \lt 2'), ('x + 5', r'x \geq 2')) + r', the value of $f(2)$ is $2 + 5 = 7$, not $2^2 = 4$. The condition $x \geq 2$ includes $2$.')
    + mistake(6, 'reading the inverse as a reciprocal', r'For $f(x) = x + 6$, the inverse is $f^{-1}(x) = x - 6$, not $\dfrac{1}{x + 6}$. The inverse undoes the function, so it subtracts the $6$ that $f$ adds.')
    + mistake(7, 'taking the first term as the leading term', r'In $y = 4 + 3x - x^3$, the leading term is $-x^3$, not $4$. The graph rises to the left and falls to the right.')
    + mistake(8, 'calling a hole an asymptote', r'$\dfrac{x - 3}{x^2 - 9}$ $= \dfrac{x - 3}{(x + 3)(x - 3)}$ $= \dfrac{1}{x + 3}$ when $x$ is not $3$. '
                 r'The graph of $y = \dfrac{x - 3}{x^2 - 9}$ has one vertical asymptote, $x = -3$. At $x = 3$ it has a hole, not an asymptote.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'
# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Reading the graph of a function',
         rule=r'the output $f(a)$ is the $y$-coordinate of the point of the graph at $x = a$',
         say='Read one value at a time. For an equation, picture a horizontal line at the given height and count every point where it meets the graph.',
         fig='s1',
         prob=r'The graph of $y = g(x)$ is shown above. What is the value of $g(0) + g(4)$? How many solutions does the equation $g(x) = 3$ have?',
         sol=r'<strong>Given:</strong> the graph of $y = g(x)$, which runs from $(-4, 5)$ to $(6, 1)$.<br><strong>Step 1: read $g(0)$.</strong> The graph crosses the $y$-axis at $1$, so $g(0) = 1$.<br><strong>Step 2: read $g(4)$.</strong> The point of the graph at $x = 4$ is $(4, 3)$, so $g(4) = 3$.<br><strong>Step 3: add.</strong> $g(0) + g(4) = 1 + 3 = 4$.<br><strong>Step 4: solve $g(x) = 3$.</strong> A horizontal line at the height $3$ meets the graph at $x = -3$, at $x = 1$ and at $x = 4$, so the equation has three solutions.',
         trap=r'Reporting one solution of $g(x) = 3$ after finding only $x = 4$. A horizontal line can meet a graph more than once, so follow the whole graph.',
         micro=dict(q=r'For the graph of $y = g(x)$ in this example, the minimum value of $g$ is', accept=['-1'],
                    exp=r'The lowest point of the graph is $(-1, -1)$, so the minimum value is $-1$.')),
    dict(ess=True, name='Rule 2: Domain and range',
         rule=r'a denominator cannot be $0$, and the expression under a square root cannot be negative',
         say='Look for the two things that limit a domain: a denominator and a square root. Write a condition for each one, and then combine them.',
         prob=r'What is the domain of $f(x) = \dfrac{\sqrt{x + 3}}{x - 2}$?',
         sol=r'<strong>Given:</strong> $f(x) = \dfrac{\sqrt{x + 3}}{x - 2}$.<br><strong>Step 1: use the square root.</strong> $x + 3 \geq 0$, so $x \geq -3$.<br><strong>Step 2: use the denominator.</strong> $x - 2$ cannot be $0$, so $x$ cannot be $2$.<br><strong>Step 3: combine.</strong> The domain is every number with $x \geq -3$ except $2$.',
         trap=r'Stopping at $x \geq -3$. The number $2$ satisfies that condition, but it makes the denominator $0$, so it is not in the domain.',
         micro=dict(q=r'The range of $y = x^2 - 4x + 1$ is $y \geq k$. The value of $k$ is', accept=['-3'],
                    exp=r'The vertex is at $x = -\dfrac{-4}{2 \cdot 1} = 2$, where $y = 2^2 - 4 \cdot 2 + 1 = -3$. The parabola opens upward, so the range is $y \geq -3$.')),
    dict(ess=True, name='Rule 3: Shifting a graph',
         rule=r'moving a graph right $h$ units and up $k$ units sends each point $(x, y)$ to $(x + h, y + k)$',
         say='Read the change inside the parentheses and the change outside separately. The inside change moves the graph left or right, opposite to its sign.',
         prob=r'The lowest point of the graph of $y = f(x)$ is $(-1, 4)$. What is the lowest point of the graph of $y = f(x + 3) - 6$?',
         sol=r'<strong>Given:</strong> the lowest point $(-1, 4)$ and the new graph $y = f(x + 3) - 6$.<br><strong>Step 1: read the inside.</strong> Adding $3$ to $x$ moves the graph left $3$ units.<br><strong>Step 2: read the outside.</strong> Subtracting $6$ moves the graph down $6$ units.<br><strong>Step 3: move the point.</strong> $(-1 - 3, 4 - 6) = (-4, -2)$.',
         trap=r'Moving the point right $3$ units, which gives $(2, -2)$. Adding $3$ to $x$ inside the function moves the graph to the left.',
         micro=dict(q=r'The vertex of the parabola $y = (x - 7)^2 + 3$ has an $x$-coordinate of', accept=['7'],
                    exp=r'The parabola is $y = x^2$ moved right $7$ units and up $3$ units, so its vertex is $(7, 3)$.')),
    dict(ess=True, name='Rule 4: Reflecting and stretching a graph',
         rule=r'$y = a \cdot f(x)$ multiplies each $y$-coordinate by $a$',
         say='Decide whether the change is outside the function or inside it. A change outside acts on the $y$-coordinates, and a change inside acts on the $x$-coordinates.',
         prob=r'The points $(-2, 0)$, $(1, 3)$ and $(4, -1)$ are on the graph of $y = f(x)$. Which three points must be on the graph of $y = -2f(x)$?',
         sol=r'<strong>Given:</strong> the points $(-2, 0)$, $(1, 3)$ and $(4, -1)$ on the graph of $y = f(x)$, and the new graph $y = -2f(x)$.<br><strong>Step 1: decide what changes.</strong> The $-2$ is outside the function, so each $y$-coordinate is multiplied by $-2$ and each $x$-coordinate stays the same.<br><strong>Step 2: multiply.</strong> $-2 \cdot 0 = 0$, $-2 \cdot 3 = -6$ and $-2 \cdot (-1) = 2$.<br><strong>Step 3: write the points.</strong> $(-2, 0)$, $(1, -6)$ and $(4, 2)$.',
         trap=r'Multiplying the $x$-coordinates by $-2$, which gives $(4, 0)$, $(-2, 3)$ and $(-8, -1)$. A factor outside the function changes only the outputs.',
         micro=dict(q=r'The point $(5, -8)$ is on the graph of $y = f(x)$. The graph of $y = f(-x)$ contains the point $(a, -8)$. The value of $a$ is', accept=['-5'],
                    exp=r'Replacing $x$ with $-x$ flips the graph over the $y$-axis, so $(5, -8)$ goes to $(-5, -8)$.')),
    dict(ess=True, name='Rule 5: Piecewise functions',
         rule='find the condition that the input satisfies, and use the formula on that line',
         say='Check the condition before you compute. At the boundary, look for the line whose sign includes it.',
         prob=r'A function is defined by ' + pw('f(x)', ('x^2 - 1', r'x \lt 3'), ('2x + 1', r'x \geq 3')) + r'. What is the value of $f(-2) + f(3)$? What are the solutions of $f(x) = 15$?',
         sol=r'<strong>Given:</strong> $f(x) = x^2 - 1$ when $x \lt 3$, and $f(x) = 2x + 1$ when $x \geq 3$.<br><strong>Step 1: find $f(-2)$.</strong> Because $-2 \lt 3$, $f(-2) = (-2)^2 - 1 = 3$.<br><strong>Step 2: find $f(3)$.</strong> The condition $x \geq 3$ includes $3$, so $f(3) = 2 \cdot 3 + 1 = 7$.<br><strong>Step 3: add.</strong> $3 + 7 = 10$.<br><strong>Step 4: solve with the first formula.</strong> $x^2 - 1 = 15$ gives $x^2 = 16$, so $x = 4$ or $x = -4$. Only $-4$ satisfies $x \lt 3$.<br><strong>Step 5: solve with the second formula.</strong> $2x + 1 = 15$ gives $x = 7$, which satisfies $x \geq 3$. The solutions are $-4$ and $7$.',
         trap=r'Using $x^2 - 1$ for $f(3)$, which gives $8$. The condition $x \lt 3$ does not include $3$, so the second formula applies.',
         micro=dict(q=r'For ' + pw('g(x)', ('5 - x', r'x \leq 1'), ('3x', r'x \gt 1')) + r', the value of $g(1)$ is', accept=['4'],
                    exp=r'The condition $x \leq 1$ includes $1$, so $g(1) = 5 - 1 = 4$.')),
    dict(ess=False, name='Rule 6: Inverse functions',
         rule=r'write $y = f(x)$, swap $x$ and $y$, and solve for $y$',
         say='Swap the two variables first. Then undo each operation, one step at a time, until $y$ is alone.',
         prob=r'For $f(x) = \dfrac{3x - 2}{5}$, what is $f^{-1}(x)$? What is the value of $f^{-1}(2)$?',
         sol=r'<strong>Given:</strong> $f(x) = \dfrac{3x - 2}{5}$.<br><strong>Step 1: write $y$ and swap.</strong> $y = \dfrac{3x - 2}{5}$ becomes $x = \dfrac{3y - 2}{5}$.<br><strong>Step 2: solve for $y$.</strong> $5x = 3y - 2$, so $3y = 5x + 2$ and $y = \dfrac{5x + 2}{3}$.<br><strong>Step 3: name the inverse.</strong> $f^{-1}(x) = \dfrac{5x + 2}{3}$.<br><strong>Step 4: find the value.</strong> $f^{-1}(2) = \dfrac{5 \cdot 2 + 2}{3} = 4$.<br><strong>Check:</strong> $f(4) = \dfrac{3 \cdot 4 - 2}{5} = 2$.',
         trap=r'Writing $\dfrac{5}{3x - 2}$, the reciprocal of $f(x)$. The inverse undoes the function, and the reciprocal does not.',
         micro=dict(q=r'For $f(x) = 4x + 7$, the value of $f^{-1}(19)$ is', accept=['3'],
                    exp=r'Solve $4x + 7 = 19$: $4x = 12$, so $x = 3$.')),
    dict(ess=False, name='Rule 7: End behavior of polynomials',
         rule='to find the leading term of a product, multiply the leading terms of its factors',
         say='Find the leading term first. Its degree shows whether the two ends point the same way, and its sign shows which way the right end points.',
         prob=r'What is the end behavior of the graph of $y = (2 - x)(x + 1)(x + 5)$? What are its zeros?',
         sol=r'<strong>Given:</strong> $y = (2 - x)(x + 1)(x + 5)$.<br><strong>Step 1: find the leading term.</strong> $-x \cdot x \cdot x = -x^3$.<br><strong>Step 2: read the degree and the sign.</strong> The degree, $3$, is odd, and the leading coefficient, $-1$, is negative.<br><strong>Step 3: describe the ends.</strong> The graph rises to the left and falls to the right.<br><strong>Step 4: find the zeros.</strong> Each factor is $0$ at one value of $x$, so the zeros are $2$, $-1$ and $-5$.',
         trap=r'Reading the first factor as $(x - 2)$, which makes the leading coefficient positive. In $(2 - x)$, the term with $x$ is $-x$.',
         micro=dict(q=r'The degree of the polynomial $y = (x^2 + 1)(x - 3)(x + 4)$ is', accept=['4'],
                    exp=r'The leading term is $x^2 \cdot x \cdot x = x^4$, so the degree is $4$.')),
    dict(ess=False, name='Rule 8: Asymptotes of rational functions',
         rule='the vertical asymptote comes from the denominator, and the horizontal asymptote comes from the leading coefficients',
         say='Set the denominator equal to zero for the vertical asymptote. Compare the degrees for the horizontal asymptote. Set the numerator equal to zero for the $x$-intercept.',
         prob=r'What are the asymptotes of the graph of $y = \dfrac{3x - 6}{x + 4}$? Where does the graph cross the $x$-axis?',
         sol=r'<strong>Given:</strong> $y = \dfrac{3x - 6}{x + 4}$.<br><strong>Step 1: find the vertical asymptote.</strong> The denominator is $0$ at $x = -4$, and the numerator is not $0$ there, so the vertical asymptote is $x = -4$.<br><strong>Step 2: find the horizontal asymptote.</strong> Both degrees are $1$, so the horizontal asymptote is $y = \dfrac{3}{1} = 3$.<br><strong>Step 3: find the $x$-intercept.</strong> A fraction is $0$ when its numerator is $0$: $3x - 6 = 0$, so $x = 2$. The graph crosses the $x$-axis at $(2, 0)$.',
         trap=r'Writing the asymptotes as $x = 3$ and $y = -4$. The vertical asymptote comes from the denominator, so it is a value of $x$. The horizontal asymptote comes from the leading coefficients, so it is a value of $y$.',
         micro=dict(q=r'The graph of $y = \dfrac{8x + 1}{2x - 5}$ has the horizontal asymptote $y = c$. The value of $c$ is', accept=['4'],
                    exp=r'The degrees are the same, so $c = \dfrac{8}{2} = 4$.')),
]
LAST_STARRED_STEP_INDEX = 4
# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
TABLE_D3 = dict(x=[2, 4, 6, 8], y=[11, 5, 8, 1])              # skill D3: some values of a function

FLUENCY = [
    dict(sec='A. Reading a graph, domain and range', items=[
        dict(q=r'The graph of $y = f(x)$ is shown below. The value of $f(-3)$ is', fig='f_a', accept=['2'],
             exp=r'The point of the graph at $x = -3$ is $(-3, 2)$, so $f(-3) = 2$.'),
        dict(q=r'For the graph in question $1$, the number of solutions of the equation $f(x) = -1$ is', accept=['3'],
             exp=r'A horizontal line at the height $-1$ meets the graph three times, at $x = 0$, at $x = 3$ and at $x = 5$.'),
        dict(q=r'The domain of $f(x) = \sqrt{x - 9}$ is $x \geq k$. The value of $k$ is', accept=['9'],
             exp=r'The expression under the root cannot be negative: $x - 9 \geq 0$, so $x \geq 9$.'),
        dict(q=r'One value of $x$ is not in the domain of $f(x) = \dfrac{7}{2x + 10}$. That value is', accept=['-5'],
             exp=r'The denominator is $0$ when $2x + 10 = 0$, which is at $x = -5$.'),
    ]),
    dict(sec='B. Shifts, reflections and stretches', items=[
        dict(q=r'The vertex of the parabola $y = (x + 6)^2 - 4$ has an $x$-coordinate of', accept=['-6'],
             exp=r'The parabola is $y = x^2$ moved left $6$ units and down $4$ units, so its vertex is $(-6, -4)$.'),
        dict(q=r'The point $(3, 5)$ is on the graph of $y = f(x)$. The graph of $y = f(x - 4) - 2$ contains the point $(7, b)$. The value of $b$ is', accept=['3'],
             exp=r'The graph moves right $4$ units and down $2$ units, so $(3, 5)$ goes to $(7, 3)$.'),
        dict(q=r'The point $(-2, 6)$ is on the graph of $y = f(x)$. The graph of $y = -f(x)$ contains the point $(-2, c)$. The value of $c$ is', accept=['-6'],
             exp=r'The graph is flipped over the $x$-axis, so the $y$-coordinate changes sign: $(-2, 6)$ goes to $(-2, -6)$.'),
        dict(mc=True, q=r'The graph of $y = |x|$ is moved left $3$ units and up $1$ unit. Which equation describes the new graph?',
             opts=[r'$y = |x - 3| + 1$', r'$y = |x + 3| + 1$', r'$y = |x + 1| + 3$', r'$y = |x - 1| - 3$'], correct=1,
             exp=r'Moving left $3$ units replaces $x$ with $x + 3$, and moving up $1$ unit adds $1$ outside: $y = |x + 3| + 1$. The equation $y = |x - 3| + 1$ moves the graph right $3$ units.'),
    ]),
    dict(sec='C. Piecewise functions', items=[
        dict(q=r'For ' + pw('f(x)', ('3x + 10', r'x \lt -2'), ('x^2 - 1', r'x \geq -2')) + r', the value of $f(-4)$ is', accept=['-2'],
             exp=r'Because $-4 \lt -2$, use the first formula: $3 \cdot (-4) + 10 = -2$.'),
        dict(q=r'For ' + pw('g(x)', ('2x + 7', r'x \leq 3'), ('x^2 - 5', r'x \gt 3')) + r', the value of $g(3)$ is', accept=['13'],
             exp=r'The condition $x \leq 3$ includes $3$, so use the first formula: $2 \cdot 3 + 7 = 13$.'),
        dict(q=r'For ' + pw('f(x)', ('x + 6', r'x \leq 2'), ('14 - x', r'x \gt 2')) + r', the equation $f(x) = 5$ has two solutions. The greater solution is', accept=['9'],
             exp=r'The first formula gives $x + 6 = 5$, so $x = -1$, which satisfies $x \leq 2$. The second gives $14 - x = 5$, so $x = 9$, which satisfies $x \gt 2$. The greater solution is $9$.'),
        dict(q=r'A data plan costs $\$25$ a month for up to $4$ gigabytes of data, plus $\$6$ for each gigabyte over $4$. The cost, in dollars, of a month with $7$ gigabytes of data is', accept=['43'],
             exp=r'There are $7 - 4 = 3$ gigabytes over the limit, so the cost is $25 + 6 \cdot 3 = 43$ dollars.'),
    ]),
    dict(sec='D. Inverse functions', items=[
        dict(q=r'For $f(x) = 3x - 5$, the value of $f^{-1}(10)$ is', accept=['5'],
             exp=r'Solve $3x - 5 = 10$: $3x = 15$, so $x = 5$.'),
        dict(q=r'The inverse of $f(x) = \dfrac{x + 8}{2}$ is $f^{-1}(x) = 2x - c$. The value of $c$ is', accept=['8'],
             exp=r'Swap the variables in $y = \dfrac{x + 8}{2}$ to get $x = \dfrac{y + 8}{2}$. Then $2x = y + 8$, so $y = 2x - 8$ and $c = 8$.'),
        dict(q=r'The table below gives some values of a function $f$. The value of $f^{-1}(8)$ is'
               + vtab(['$x$'] + [m(v) for v in TABLE_D3['x']], [['$f(x)$'] + [m(v) for v in TABLE_D3['y']]]), accept=['6'],
             exp=r'The output $8$ comes from the input $6$, because $f(6) = 8$. So $f^{-1}(8) = 6$.'),
        dict(q=r'The point $(-3, 8)$ is on the graph of a function $f$. The graph of $f^{-1}$ contains the point $(8, d)$. The value of $d$ is', accept=['-3'],
             exp=r'The inverse swaps the coordinates of each point, so $(-3, 8)$ goes to $(8, -3)$.'),
    ]),
    dict(sec='E. End behavior and asymptotes', items=[
        dict(q=r'The degree of the polynomial $y = 4x^3 - x^5 + 2$ is', accept=['5'],
             exp=r'The highest power of $x$ is in the term $-x^5$, so the degree is $5$.'),
        dict(q=r'When $y = (2x - 1)(3x + 5)(x - 4)$ is multiplied out, its leading coefficient is', accept=['6'],
             exp=r'The leading term is $2x \cdot 3x \cdot x = 6x^3$, so the leading coefficient is $6$.'),
        dict(q=r'The graph of $y = \dfrac{x + 2}{x - 7}$ has the vertical asymptote $x = k$. The value of $k$ is', accept=['7'],
             exp=r'The denominator is $0$ at $x = 7$, and the numerator is not $0$ there.'),
        dict(q=r'The graph of $y = \dfrac{10x - 3}{5x + 1}$ has the horizontal asymptote $y = k$. The value of $k$ is', accept=['2'],
             exp=r'The degrees are the same, so $k = \dfrac{10}{5} = 2$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-style practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy', fig='p1',
         stem=r'The graph of $y = f(x)$ is shown above. What is the value of $f(2)$?',
         options=['$-4$', '$-2$', '$3$', '$4$'], correct=1,
         sol=r'<strong>Given:</strong> the graph of $y = f(x)$.<br><br><strong>Find the input:</strong> go to $2$ on the $x$-axis.<br><strong>Read the output:</strong> the point of the graph there is $(2, -2)$, so $f(2) = -2$.',
         trap=r'The notation $f(2)$ asks for the $y$-coordinate of the point of the graph at $x = 2$. Choice D is a value of $x$ where the graph is at the height $2$. Choice A is the minimum value of the function, and choice C is where the graph crosses the $x$-axis.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'What is the domain of the function $f(x) = \sqrt{2x - 8}$?',
         options=[r'$x \geq -4$', r'$x \geq 0$', r'$x \geq 8$', r'$x \geq 4$'], correct=3,
         sol=r'<strong>Given:</strong> $f(x) = \sqrt{2x - 8}$.<br><br><strong>Write the condition:</strong> the expression under the root cannot be negative, so $2x - 8 \geq 0$.<br><strong>Solve:</strong> $2x \geq 8$, so $x \geq 4$.',
         trap=r'The whole expression under the root must be at least $0$. Choice C stops at $2x \geq 8$ and does not divide by $2$. Choice A has the wrong sign, and choice B is the domain of $\sqrt{x}$ alone.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'The graph of $y = x^2$ is moved right $4$ units and down $7$ units. Which of the following is an equation of the new graph?',
         options=[r'$y = (x - 4)^2 - 7$', r'$y = (x + 4)^2 - 7$', r'$y = (x - 7)^2 + 4$', r'$y = (x - 4)^2 + 7$'], correct=0,
         sol=r'<strong>Given:</strong> the graph of $y = x^2$, moved right $4$ units and down $7$ units.<br><br><strong>Move right:</strong> replace $x$ with $x - 4$, which gives $y = (x - 4)^2$.<br><strong>Move down:</strong> subtract $7$ outside, which gives $y = (x - 4)^2 - 7$.<br><strong>Check:</strong> the vertex is $(4, -7)$, which is $4$ units right of the origin and $7$ units below it.',
         trap=r'A move to the right subtracts from $x$ inside the parentheses, and a move down subtracts outside. Choice B moves the graph left. Choice D moves it up, and choice C trades the two numbers.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A function is defined by ' + pw('f(x)', ('x + 5', r'x \lt 0'), ('x^2 - 2', r'x \geq 0')) + r'. What is the value of $f(-3) + f(3)$?',
         options=['$7$', '$9$', '$10$', '$14$'], correct=1,
         sol=r'<strong>Given:</strong> $f(x) = x + 5$ when $x \lt 0$, and $f(x) = x^2 - 2$ when $x \geq 0$.<br><br><strong>Find $f(-3)$:</strong> $-3 \lt 0$, so $f(-3) = -3 + 5 = 2$.<br><strong>Find $f(3)$:</strong> $3 \geq 0$, so $f(3) = 3^2 - 2 = 7$.<br><strong>Add:</strong> $2 + 7 = 9$.',
         trap=r'Each input uses the formula whose condition it satisfies. Choice C uses the first formula for both inputs, which gives $2 + 8$. Choice D uses the second formula for both inputs, which gives $7 + 7$. Choice A is $f(3)$ alone.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'The point $(-4, 6)$ is on the graph of $y = f(x)$. Which of the following points must be on the graph of $y = -f(x) + 2$?',
         options=['$(-4, -8)$', '$(4, 8)$', '$(-4, -4)$', '$(4, -4)$'], correct=2,
         sol=r'<strong>Given:</strong> the point $(-4, 6)$ on the graph of $y = f(x)$, and the new graph $y = -f(x) + 2$.<br><br><strong>Flip:</strong> the negative sign outside the function changes the $y$-coordinate from $6$ to $-6$.<br><strong>Shift:</strong> adding $2$ outside moves the point up $2$ units, and $-6 + 2 = -4$.<br><strong>Write the point:</strong> $(-4, -4)$.',
         trap=r'Both changes are outside the function, so only the $y$-coordinate changes. Choice A subtracts $2$ in place of adding it. Choices B and D change the sign of the $x$-coordinate, which is what $f(-x)$ does.'),
    dict(ess=True, type='mc', diff='Medium', fig='p6',
         stem=r'The graph of $y = f(x)$ is shown above. For which values of $x$ is $f(x)$ negative?',
         options=[r'$-4 \lt x \lt -2$', r'$-6 \lt x \lt -3$', r'$-3 \lt x \lt 1$', r'$-2 \lt x \lt 4$'], correct=0,
         sol=r'<strong>Given:</strong> the graph of $y = f(x)$, which meets the $x$-axis at $-4$, $-2$ and $4$.<br><br><strong>Find where the graph is below the $x$-axis:</strong> it is below the axis only between the crossings at $-4$ and $-2$.<br><strong>Write the answer:</strong> $-4 \lt x \lt -2$.',
         trap=r'$f(x)$ is negative where the graph is below the $x$-axis, whether the graph is falling or rising there. Choice B is an interval where the function is decreasing. Choice C is an interval where it is increasing, and choice D is an interval where $f(x)$ is positive.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'What is the range of the function $f(x) = -2x^2 + 8x - 3$?',
         options=[r'$y \leq -3$', r'$y \leq 2$', r'$y \geq 5$', r'$y \leq 5$'], correct=3,
         sol=r'<strong>Given:</strong> $f(x) = -2x^2 + 8x - 3$.<br><br><strong>Find the vertex:</strong> $x = -\dfrac{8}{2 \cdot (-2)} = 2$.<br><strong>Find the value there:</strong> $f(2) = -2 \cdot 2^2 + 8 \cdot 2 - 3 = 5$.<br><strong>Read the direction:</strong> the coefficient of $x^2$ is negative, so the parabola opens downward and $5$ is the greatest output. The range is $y \leq 5$.',
         trap=r'The range of a quadratic ends at the $y$-coordinate of its vertex. Choice B uses the $x$-coordinate of the vertex. Choice C has the direction for a parabola that opens upward, and choice A uses the constant term, which is $f(0)$.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'For $f(x) = \dfrac{2x + 7}{3}$, which of the following is $f^{-1}(x)$?',
         options=[r'$\dfrac{3x + 7}{2}$', r'$\dfrac{2x - 7}{3}$', r'$\dfrac{3x - 7}{2}$', r'$\dfrac{3}{2x + 7}$'], correct=2,
         sol=r'<strong>Given:</strong> $f(x) = \dfrac{2x + 7}{3}$.<br><br><strong>Write $y$ and swap:</strong> $y = \dfrac{2x + 7}{3}$ becomes $x = \dfrac{2y + 7}{3}$.<br><strong>Solve for $y$:</strong> $3x = 2y + 7$, so $2y = 3x - 7$ and $y = \dfrac{3x - 7}{2}$.<br><strong>Name the inverse:</strong> $f^{-1}(x) = \dfrac{3x - 7}{2}$.',
         trap=r'The inverse undoes each step in the opposite order: multiply by $3$, subtract $7$, divide by $2$. Choice A adds the $7$ in place of subtracting it. Choice D is the reciprocal of $f(x)$, and choice B only changes one sign in $f(x)$.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'Which of the following describes the end behavior of the graph of $y = -2x^3 + 5x^2 - 4$?',
         options=['It rises to the left and rises to the right.', 'It rises to the left and falls to the right.', 'It falls to the left and rises to the right.', 'It falls to the left and falls to the right.'], correct=1,
         sol=r'<strong>Given:</strong> $y = -2x^3 + 5x^2 - 4$.<br><br><strong>Find the leading term:</strong> $-2x^3$.<br><strong>Read the degree:</strong> $3$ is odd, so the two ends point opposite ways.<br><strong>Read the sign:</strong> the leading coefficient, $-2$, is negative, so the graph falls to the right and rises to the left.',
         trap=r'An odd degree sends the two ends opposite ways, and the sign of the leading coefficient decides the right end. Choice C is the end behavior for a positive leading coefficient. Choices A and D describe polynomials of even degree.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'Which of the following are the asymptotes of the graph of $y = \dfrac{4x + 3}{2x - 6}$?',
         options=[r'$x = 3$ and $y = 2$', r'$x = -3$ and $y = 2$', r'$x = 2$ and $y = 3$', r'$x = 3$ and $y = 4$'], correct=0,
         sol=r'<strong>Given:</strong> $y = \dfrac{4x + 3}{2x - 6}$.<br><br><strong>Find the vertical asymptote:</strong> $2x - 6 = 0$ at $x = 3$, and the numerator is not $0$ there, so the vertical asymptote is $x = 3$.<br><strong>Find the horizontal asymptote:</strong> both degrees are $1$, so the horizontal asymptote is $y = \dfrac{4}{2} = 2$.',
         trap=r'The vertical asymptote comes from the denominator, and the horizontal asymptote is the ratio of the leading coefficients. Choice B has the wrong sign for the zero of the denominator. Choice D uses $4$ without dividing by $2$, and choice C trades the two asymptotes.'),
]

# ───────────────────────── Tab 5: challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The graph of $y = x^2 - 6x + 5$ is moved left $2$ units and up $3$ units. Which of the following is an equation of the new graph?',
         options=[r'$y = x^2 - 10x + 24$', r'$y = x^2 - 6x + 8$', r'$y = x^2 - 2x$', r'$y = x^2 - 2x - 6$'], correct=2,
         sol=r'<strong>Given:</strong> $y = x^2 - 6x + 5$, moved left $2$ units and up $3$ units.<br><br><strong>Find the vertex:</strong> $x = -\dfrac{-6}{2 \cdot 1} = 3$, where $y = 3^2 - 6 \cdot 3 + 5 = -4$. The vertex is $(3, -4)$.<br><strong>Move the vertex:</strong> $(3 - 2, -4 + 3) = (1, -1)$.<br><strong>Write the new equation:</strong> $y = (x - 1)^2 - 1$ $= x^2 - 2x + 1 - 1$ $= x^2 - 2x$.',
         trap=r'A shift moves the vertex and keeps the shape, so the coefficient of $x^2$ stays $1$. Choice A moves the graph right $2$ units. Choice D moves it down $3$ units, and choice B leaves out the move to the left.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'A function is defined by ' + pw('f(x)', ('2x + k', r'x \lt 3'), ('x^2 - 4', r'x \geq 3')) + r', where $k$ is a constant. For what value of $k$ do the two pieces of the graph meet at $x = 3$?',
         options=['$-10$', '$-1$', '$1$', '$5$'], correct=1,
         sol=r'<strong>Given:</strong> $f(x) = 2x + k$ when $x \lt 3$, and $f(x) = x^2 - 4$ when $x \geq 3$.<br><br><strong>Find the height of the second piece at $3$:</strong> $3^2 - 4 = 5$.<br><strong>Set the first formula equal to that height at $3$:</strong> $2 \cdot 3 + k = 5$.<br><strong>Solve:</strong> $6 + k = 5$, so $k = -1$.',
         trap=r'The pieces meet when both formulas give the same value at the boundary. Choice D is that shared value, not $k$. Choice C has the wrong sign, and choice A sets $6 + k$ equal to $-4$ in place of $5$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'A ball is thrown upward from the ground. Until it lands, its height in feet after $t$ seconds is $h = -16t^2 + 48t$. Which of the following gives the domain and the range of this function for the flight of the ball?',
         options=[r'domain $0 \leq t \leq 3$, range $0 \leq h \leq 36$', r'domain $0 \leq t \leq 1.5$, range $0 \leq h \leq 36$', r'domain $0 \leq t \leq 3$, range $0 \leq h \leq 48$', r'domain $0 \leq t \leq 36$, range $0 \leq h \leq 3$'], correct=0,
         sol=r'<strong>Given:</strong> $h = -16t^2 + 48t$, from the throw until the ball lands.<br><br><strong>Find when the ball lands:</strong> $-16t^2 + 48t = 0$ gives $-16t(t - 3) = 0$, so $t = 0$ or $t = 3$. The flight lasts from $t = 0$ to $t = 3$.<br><strong>Find the greatest height:</strong> the vertex is halfway between the zeros, at $t = 1.5$, where $h = -16 \cdot 1.5^2 + 48 \cdot 1.5 = 36$.<br><strong>Write the domain and the range:</strong> the times are $0 \leq t \leq 3$, and the heights are $0 \leq h \leq 36$.',
         trap=r'The domain is the set of times, and the range is the set of heights. Choice B stops the domain at the time of the greatest height. Choice C uses the coefficient $48$ as the greatest height, and choice D trades the domain and the range.'),
    dict(ess=True, type='mc', diff='Hard', fig='c4',
         stem=r'The graph of $y = f(x)$ is shown above. What is the value of $f(f(1))$?',
         options=['$-1$', '$1$', '$3$', '$9$'], correct=0,
         sol=r'<strong>Given:</strong> the graph of $y = f(x)$.<br><br><strong>Find the inside value:</strong> the point of the graph at $x = 1$ is $(1, 3)$, so $f(1) = 3$.<br><strong>Use it as the next input:</strong> $f(f(1)) = f(3)$.<br><strong>Read the output:</strong> the point of the graph at $x = 3$ is $(3, -1)$, so $f(3) = -1$.',
         trap=r'Work from the inside out: the output of the first step is the input of the second. Choice C stops at $f(1)$. Choice D multiplies $f(1)$ by itself, and choice B has the wrong sign.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'For $f(x) = \dfrac{2x + 6}{x - 1}$, what is the value of $f^{-1}(4)$?',
         options=[r'$\dfrac{3}{14}$', r'$\dfrac{7}{2}$', r'$\dfrac{14}{3}$', '$5$'], correct=3,
         sol=r'<strong>Given:</strong> $f(x) = \dfrac{2x + 6}{x - 1}$.<br><br><strong>Set the output equal to $4$:</strong> $\dfrac{2x + 6}{x - 1} = 4$.<br><strong>Multiply both sides by $x - 1$:</strong> $2x + 6 = 4(x - 1)$, so $2x + 6 = 4x - 4$.<br><strong>Solve:</strong> $10 = 2x$, so $x = 5$ and $f^{-1}(4) = 5$.<br><strong>Check:</strong> $f(5) = \dfrac{2 \cdot 5 + 6}{5 - 1} = 4$.',
         trap=r'The value of $f^{-1}(4)$ is the input whose output is $4$, so solve $f(x) = 4$. Choice C is $f(4)$, and choice A is its reciprocal. Choice B multiplies only the $x$ by $4$, which gives $2x + 6 = 4x - 1$.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'The graph of a rational function has the vertical asymptote $x = 2$ and the horizontal asymptote $y = 3$, and it crosses the $x$-axis at $-1$. Which of the following could be an equation of the graph?',
         options=[r'$y = \dfrac{3x + 3}{x + 2}$', r'$y = \dfrac{3x - 3}{x - 2}$', r'$y = \dfrac{3x + 3}{x - 2}$', r'$y = \dfrac{x + 1}{3x - 6}$'], correct=2,
         sol=r'<strong>Given:</strong> the vertical asymptote $x = 2$, the horizontal asymptote $y = 3$, and an $x$-intercept at $-1$.<br><br><strong>Use the vertical asymptote:</strong> the denominator is $0$ at $2$, so it can be $x - 2$.<br><strong>Use the $x$-intercept:</strong> the numerator is $0$ at $-1$, so it has the factor $x + 1$.<br><strong>Use the horizontal asymptote:</strong> the ratio of the leading coefficients is $3$, so the numerator is $3(x + 1) = 3x + 3$.<br><strong>Write the equation:</strong> $y = \dfrac{3x + 3}{x - 2}$.',
         trap=r'Each feature of the graph fixes one part of the fraction. Choice A has its vertical asymptote at $-2$. Choice B crosses the $x$-axis at $1$, and choice D has the horizontal asymptote $y = \dfrac{1}{3}$.'),
]

# ───────────────────────── Tab 6: exit ticket ─────────────────────────
EXIT = [
    dict(q=r'For ' + pw('f(x)', ('x - 4', r'x \leq 6'), ('2x', r'x \gt 6')) + r', what is the value of $f(6)$?',
         opts=['$-2$', '$2$', '$12$', '$14$'], correct=1,
         exp=r'The condition $x \leq 6$ includes $6$, so $f(6) = 6 - 4 = 2$. The value $12$ comes from the second formula, which applies only when $x \gt 6$. The value $14$ adds the results of both formulas, and $-2$ subtracts in the wrong order.'),
    dict(q=r'The point $(2, -5)$ is on the graph of $y = f(x)$. Which point must be on the graph of $y = f(x + 3) + 4$?',
         opts=['$(5, -1)$', '$(-1, -9)$', '$(-1, -1)$', '$(5, -9)$'], correct=2,
         exp=r'Adding $3$ to $x$ inside the function moves the graph left $3$ units, and adding $4$ outside moves it up $4$ units: $(2 - 3, -5 + 4) = (-1, -1)$. The first choice moves the point right, the second moves it down, and the last does both.'),
    dict(q=r'What is the domain of $f(x) = \dfrac{x + 1}{x - 8}$?',
         opts=[r'every real number except $8$', r'every real number except $-1$', r'every real number except $-8$', r'every real number except $-1$ and $8$'], correct=0,
         exp=r'The denominator is $0$ only when $x = 8$, so $8$ is the one number that is not in the domain. The value $-1$ makes the numerator $0$, which is allowed, and $-8$ has the wrong sign.'),
]
# ───────────────────────── Figures ─────────────────────────
# Every graph is a coordinate plane drawn by the shell's geometry-figure renderer, in the units of the plane itself:
# a point of the question at (4, 5) is drawn at (4, 5). Grid lines sit at the whole numbers.
OPEN_PX = 4.0                                                 # the radius of an open circle, in pixels


def num(v):
    """A number as a figure label, with a real minus sign."""
    return ('%g' % v).replace('-', '−')


def coords(p):
    return '(%s, %s)' % (num(p[0]), num(p[1]))


def r4(v):
    return round(v, 4)


def plane(xr, yr, u=22, step=2, skipx=(), skipy=(), shiftx=None):
    """A coordinate plane from xr[0] to xr[1] across and yr[0] to yr[1] up, at u pixels for each unit: grid lines at the
    whole numbers, the two axes with arrowheads, and a number at every `step` units along each axis. `shiftx` moves the
    number under a place where the graph crosses the x-axis a few pixels to one side, so that the graph does not run through it."""
    x0, x1 = xr; y0, y1 = yr
    m = 18.0 / u                                               # 18 pixels of margin around the grid
    f = dict(box=[r4(x0 - m), r4(y0 - m), r4(x1 + m), r4(y1 + m)], w=int(round((x1 - x0) * u + 36)), h=int(round((y1 - y0) * u + 36)), pad=0,
             polys=[], circles=[], segs=[], rights=[], ticks=[], sides=[], dots=[], pts=[], texts=[], grid=dict(x=[x0, x1], y=[y0, y1], u=u))
    hw = 0.5 / u                                               # half a pixel: a grid line is a rectangle one pixel wide
    for i in range(x0, x1 + 1):
        if i:
            f['polys'].append(dict(pts=[[r4(i - hw), y0], [r4(i + hw), y0], [r4(i + hw), y1], [r4(i - hw), y1]], cls='grid'))
    for j in range(y0, y1 + 1):
        if j:
            f['polys'].append(dict(pts=[[x0, r4(j - hw)], [x1, r4(j - hw)], [x1, r4(j + hw)], [x0, r4(j + hw)]], cls='grid'))
    e, t = 9.0 / u, 5.0 / u                                    # the axes run 9 pixels past the grid, and an arrowhead is 5 pixels long
    f['segs'] += [dict(a=[r4(x0 - e), 0], b=[r4(x1 + e), 0], cls='ax'), dict(a=[0, r4(y0 - e)], b=[0, r4(y1 + e)], cls='ax')]
    f['polys'] += [dict(pts=[[r4(x1 + e + t), 0], [r4(x1 + e - t), r4(0.7 * t)], [r4(x1 + e - t), r4(-0.7 * t)]], cls='tip'),
                   dict(pts=[[0, r4(y1 + e + t)], [r4(-0.7 * t), r4(y1 + e - t)], [r4(0.7 * t), r4(y1 + e - t)]], cls='tip')]
    f['texts'] += [dict(at=[r4(x1 + e), 0], t='x', dy=-11), dict(at=[0, r4(y1 + e)], t='y', dx=11)]
    for i in range(x0, x1 + 1):
        if i and i % step == 0 and i not in skipx:
            d = dict(at=[i, 0], t=num(i), cls='note', dy=13)
            if shiftx and i in shiftx:
                d['dx'] = shiftx[i]
            f['texts'].append(d)
    for j in range(y0, y1 + 1):
        if j and j % step == 0 and j not in skipy:
            f['texts'].append(dict(at=[0, j], t=num(j), cls='note', anc='end', dx=-6))
    return f


def P(p):
    return [r4(p[0]), r4(p[1])]


def seg(a, b, cls=None):
    d = dict(a=P(a), b=P(b))
    if cls:
        d['cls'] = cls
    return d


def label(f, at, t, anc=None, cls='g', dx=0, dy=0):
    """Words or coordinates set at a place in the plane."""
    d = dict(at=P(at), t=t, cls=cls)
    if anc:
        d['anc'] = anc
    if dx:
        d['dx'] = dx
    if dy:
        d['dy'] = dy
    f['texts'].append(d)


def dot(f, p, t=None, direction=90, d=16):
    """A filled circle, with an optional label beside it."""
    f['dots'].append(P(p))
    if t:
        f['pts'].append(dict(p=P(p), t=t, dir=direction, d=d, cls='g'))


def trimmed(pts, u, at_start=False, at_end=False):
    """The points of a path, cut back by the radius of an open circle at an end that has one, so that the path stops at the edge of the circle."""
    pts = [list(p) for p in pts]
    for flag, rev in ((at_start, True), (at_end, False)):
        if not flag:
            continue
        if rev:
            pts.reverse()
        end, rr = pts[-1], OPEN_PX / u
        while len(pts) >= 2 and math.hypot(pts[-2][0] - end[0], pts[-2][1] - end[1]) <= rr:
            pts.pop(-2)                                        # a point inside the circle is dropped
        a = pts[-2]; L = math.hypot(end[0] - a[0], end[1] - a[1])
        pts[-1] = [a[0] + (end[0] - a[0]) * (L - rr) / L, a[1] + (end[1] - a[1]) * (L - rr) / L]
        if rev:
            pts.reverse()
    return pts


def path(f, pts, cls=None, start=None, end=None):
    """A graph drawn through the points, as straight pieces. An end marked 'closed' gets a filled circle, and an end
    marked 'open' gets an open circle, with the graph stopping at its edge."""
    u = f['grid']['u']
    cut = trimmed(pts, u, start == 'open', end == 'open')
    f['segs'] += [seg(cut[i], cut[i + 1], cls) for i in range(len(cut) - 1)]
    for mark, p in ((start, pts[0]), (end, pts[-1])):
        if mark == 'closed':
            f['dots'].append(P(p))
        elif mark == 'open':
            f['circles'].append(dict(c=P(p), r=r4(OPEN_PX / u)))


def fn_pts(fn, x0, x1, ylo, yhi, u, n=64, every=None):
    """Points of y = fn(x) between x0 and x1, kept to the part that lies between the heights ylo and yhi (the part must be
    in one piece). The points are spaced evenly along the curve, so that a steep part is as smooth as a flat part:
    n equal steps, or one step for every `every` pixels of the curve."""
    inside = lambda x: ylo <= fn(x) <= yhi
    N = 2000
    xs = [x0 + (x1 - x0) * i / N for i in range(N + 1)]
    keep = [i for i, x in enumerate(xs) if inside(x)]
    lo_i, hi_i = keep[0], keep[-1]
    assert keep == list(range(lo_i, hi_i + 1)), 'the curve is inside the grid in more than one piece'

    def edge(x_in, x_out):                                     # the place between an inside sample and an outside sample where the curve leaves the grid
        for _ in range(60):
            mid = (x_in + x_out) / 2.0
            if inside(mid):
                x_in = mid
            else:
                x_out = mid
        return x_in
    xa = xs[lo_i] if lo_i == 0 else edge(xs[lo_i], xs[lo_i - 1])
    xb = xs[hi_i] if hi_i == N else edge(xs[hi_i], xs[hi_i + 1])
    dense = [(xa + (xb - xa) * i / N, fn(xa + (xb - xa) * i / N)) for i in range(N + 1)]
    run = [0.0]
    for a, b in zip(dense, dense[1:]):
        run.append(run[-1] + math.hypot((b[0] - a[0]) * u, (b[1] - a[1]) * u))
    if every:
        n = int(math.ceil(run[-1] / every))
    out, k = [], 0
    for i in range(n + 1):
        want = run[-1] * i / n
        while k < N and run[k + 1] < want:
            k += 1
        tt = 0.0 if run[k + 1] == run[k] else (want - run[k]) / (run[k + 1] - run[k])
        x = dense[k][0] + (dense[min(k + 1, N)][0] - dense[k][0]) * min(max(tt, 0.0), 1.0)
        out.append([x, fn(x)])
    out[0], out[-1] = [xa, fn(xa)], [xb, fn(xb)]
    return out


def dashes(f, pts):
    """A dashed curve through points that are one pixel apart along it: a dash of five pixels, then a gap of four."""
    for i in range(0, len(pts) - 1, 9):
        f['segs'].append(seg(pts[i], pts[min(i + 5, len(pts) - 1)], 'dash'))


def graph_through(name_pts, xr, yr, alt_verbs, **kw):
    """A graph made of straight pieces through the listed points, with a filled circle at each end."""
    f = plane(xr, yr, **kw)
    path(f, name_pts, start='closed', end='closed')
    words = ['from %s %s to %s' % (coords(name_pts[0]), alt_verbs[0], coords(name_pts[1]))] + ['%s to %s' % (v, coords(p)) for v, p in zip(alt_verbs[1:], name_pts[2:])]
    f['alt'] = 'a coordinate grid with a graph made of %s straight pieces; it runs %s' % ({3: 'three'}[len(name_pts) - 1], ', '.join(words[:-1]) + ' and ' + words[-1])
    return f


FIGS = {}

# Rule 1: a graph to read
FIGS['r_read'] = graph_through(READ['pts'], (-5, 7), (-5, 5), ('up', 'down', 'up'))

# Rule 2: part of a parabola, with one end included and one end left out
a_, h_, k_, lo_, hi_ = (DOM[c] for c in ('a', 'h', 'k', 'lo', 'hi'))
dom_fn = lambda x: a_ * (x - h_) ** 2 + k_
f = plane((-3, 6), (-4, 7), skipy=(-2,))
path(f, fn_pts(dom_fn, lo_, hi_, -4, 7, 22), start='closed', end='open')
label(f, (lo_ - 0.35, dom_fn(lo_) + 0.1), coords((lo_, dom_fn(lo_))), anc='end')
label(f, (hi_ + 0.35, dom_fn(hi_)), coords((hi_, dom_fn(hi_))), anc='start')
f['dots'].append(P((h_, k_)))
label(f, (h_ + 0.5, k_ - 0.55), coords((h_, k_)), anc='start')
f['alt'] = ('a coordinate grid with part of a parabola that opens upward; it starts at a filled circle at (−1, 1), '
            'reaches its lowest point at (1, −3) and rises to an open circle at (4, 6)')
FIGS['r_dom'] = f

# Rule 3: a V shape and the same shape moved
h_, k_ = SHIFT['h'], SHIFT['k']
f = plane((-4, 8), (-3, 5), skipx=(2, 6), skipy=(2,))
path(f, [(-4, 4), (0, 0), (5, 5)], cls='dash')
path(f, [(h_ - (5 - k_), 5), (h_, k_), (8, 8 - h_ + k_)])
f['dots'].append(P((h_, k_)))
label(f, (h_, k_ - 0.7), coords((h_, k_)))
f['alt'] = 'a coordinate grid with two V-shaped graphs; the dashed one has its corner at the origin, and the solid one has the same shape with its corner at (4, −2)'
FIGS['r_shift'] = f

# Rule 4: a parabola and its mirror image in the x-axis
h_, k_ = FLIP['h'], FLIP['k']
f = plane((-2, 6), (-6, 6), skipx=(2,), skipy=(6, -6))
dashes(f, fn_pts(lambda x: (x - h_) ** 2 + k_, -2, 6, -6, 6, 22, every=1))
path(f, fn_pts(lambda x: -(x - h_) ** 2 - k_, -2, 6, -6, 6, 22))
f['dots'] += [P((h_, k_)), P((h_, -k_))]
label(f, (h_, k_ - 0.75), coords((h_, k_)))
label(f, (h_, -k_ + 0.75), coords((h_, -k_)))
f['alt'] = 'a coordinate grid with two parabolas; the dashed one opens upward from its vertex at (2, 2), and the solid one opens downward from its vertex at (2, −2)'
FIGS['r_flip'] = f

# Rule 5: a graph in two pieces, with a jump
m1_, b1_, m2_, b2_, cut_ = (PIECE[c] for c in ('m1', 'b1', 'm2', 'b2', 'cut'))
f = plane((-5, 5), (-5, 6), skipx=(-4,), skipy=(4,))
path(f, [(-5, m1_ * -5 + b1_), (cut_, m1_ * cut_ + b1_)], end='open')
path(f, [(cut_, m2_ * cut_ + b2_), (5, m2_ * 5 + b2_)], start='closed')
label(f, (cut_ + 0.4, m1_ * cut_ + b1_), coords((cut_, m1_ * cut_ + b1_)), anc='start')
label(f, (cut_ + 0.4, m2_ * cut_ + b2_), coords((cut_, m2_ * cut_ + b2_)), anc='start')
f['alt'] = ('a coordinate grid with a graph in two straight pieces; the left piece rises to an open circle at (1, 5), '
            'and the right piece starts at a filled circle at (1, 4) and falls to the right')
FIGS['r_piece'] = f

# Rule 6: a line, its inverse, and the mirror line y = x
m_, b_, p_ = INV['m'], INV['b'], INV['p']
f = plane((-4, 6), (-4, 6), skipx=(-4,), skipy=(-4,))
path(f, [(-4, -4), (6, 6)], cls='dash')
path(f, [((-4 - b_) / float(m_), -4), ((6 - b_) / float(m_), 6)])
path(f, [(-4, (-4 - b_) / float(m_)), (6, (6 - b_) / float(m_))])
f['dots'] += [P(p_), P((p_[1], p_[0]))]
label(f, (p_[0] + 0.35, p_[1] - 0.45), coords(p_), anc='start')
label(f, (p_[1] - 0.3, p_[0] + 0.45), coords((p_[1], p_[0])), anc='end')
label(f, (3.45, 5.3), 'f', cls='g it')
label(f, (5.3, 3.3), 'f<tspan dx="3" dy="-5" font-size="10" font-style="normal">−1</tspan>', cls='g it')
label(f, (-1.9, -3.4), 'y = x', cls='g it')
f['alt'] = ('a coordinate grid with two solid lines that are mirror images across the dashed line y = x; the point (1, −1) is on the steeper line, '
            'which is labeled f, and the point (−1, 1) is on the other line, which is labeled as the inverse of f')
FIGS['r_inv'] = f

# Rule 7: a polynomial of degree three
a_, z_ = END['a'], END['zeros']
end_fn = lambda x: a_ * (x - z_[0]) * (x - z_[1]) * (x - z_[2])
f = plane((-5, 5), (-6, 6))
path(f, fn_pts(end_fn, -5, 5, -6, 6, 22, n=96))
dot(f, (z_[0], 0), num(z_[0]), 135, 15); f['dots'].append(P((z_[1], 0))); dot(f, (z_[2], 0), num(z_[2]), 135, 15)
f['alt'] = 'a coordinate grid with a curve that falls to the left and rises to the right; it crosses the x-axis at −3, at 0 and at 3'
FIGS['r_end'] = f

# Rule 8: a rational function and its two asymptotes
a_, h_, k_ = ASYM['a'], ASYM['h'], ASYM['k']
asym_fn = lambda x: a_ / float(x - h_) + k_
f = plane((-4, 8), (-5, 7), skipx=(2,))
path(f, [(h_, -5), (h_, 7)], cls='dash')
path(f, [(-4, k_), (8, k_)], cls='dash')
path(f, fn_pts(asym_fn, -4, h_ - 0.01, -5, 7, 22, n=80))
path(f, fn_pts(asym_fn, h_ + 0.01, 8, -5, 7, 22, n=80))
label(f, (h_ + 1.1, -4.5), '<tspan font-style="italic">x</tspan> = %s' % num(h_))
label(f, (-3.1, k_ + 0.6), '<tspan font-style="italic">y</tspan> = %s' % num(k_))
f['alt'] = ('a coordinate grid with a curve in two branches and two dashed lines, the vertical line x = 2 and the horizontal line y = 1; '
            'each branch gets closer and closer to both dashed lines')
FIGS['r_asym'] = f

# graphs to read in the questions
FIGS['s1'] = graph_through(S1['pts'], (-5, 7), (-2, 6), ('down', 'up', 'down'))
FIGS['f_a'] = graph_through(FA['pts'], (-6, 7), (-4, 5), ('down', 'up', 'down'))
FIGS['p1'] = graph_through(P1['pts'], (-6, 5), (-5, 5), ('up', 'down', 'up'), skipy=(-2,))
FIGS['p6'] = graph_through(P6['pts'], (-7, 5), (-3, 7), ('down', 'up', 'down'), skipy=(4,), shiftx={-4: -9, -2: 9})
FIGS['c4'] = graph_through(C4['pts'], (-5, 7), (-4, 6), ('up', 'down', 'up'), skipy=(4,))
del f

# extra cases for the browser test of the typed-answer grader
TEST = dict(grader=[
    ('-2', ['-2'], True), ('−2', ['-2'], True), ('-2.0', ['-2'], True), ('2', ['-2'], False), ('-4', ['-2'], False),
    ('13', ['13'], True), ('4', ['13'], False), ('-3', ['-3'], True), ('3', ['-3'], False),
], not_accepted=[('f0_0', '-3'), ('f0_1', '2'), ('f1_2', '6'), ('f2_1', '4'), ('f3_2', '1'), ('f4_1', '5')])
# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for functions and graphs',
    chip='FUNCTIONS, GRAPHS',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>a function pairs each input with one output, and its graph is a picture of those pairs.</strong> '
               r'At each point of the graph, the $x$-coordinate is an input and the $y$-coordinate is its output. '
               r'A change inside the function acts on the inputs, so it moves or flips the graph left and right. '
               r'A change outside the function acts on the outputs, so it moves, flips or stretches the graph up and down. '
               r'Each question asks you to decide whether it is about inputs or about outputs.</p>'),
    note3='There is no time limit here. For a question about a graph, mark the point that you are reading. '
          'One question is multiple choice, because its answer is an equation.',
    ask='Before you compute, decide whether the question gives an input or an output, and whether a change is inside the function or outside it. '
        'Then check the direction of each move.',
    calc='These questions can be worked by hand. Graphing a function in the calculator is one way to check a domain, a shift or an asymptote.',
    second_ideas='a shift of a parabola that is not in vertex form, a constant that makes two pieces meet, a domain that a situation limits, '
                 'a function applied twice, an inverse value found without an inverse formula, a rational function built from its asymptotes',
    shape='Before I read a value from a graph, I ______.',
    next_time='a function or its graph shows up',
    links=[
        'For more practice with function notation, tables and graphs, see ' + link('test-prep/sat/SAT-Math-3-Functions.html', 'SAT Math: Functions'),
        'For function notation and composition, see ' + link('test-prep/act/ACT-Math-Algebra-and-Functions.html', 'ACT Math: Algebra and Functions')
        + '. For exponential and logarithmic functions, see ' + link('test-prep/act/ACT-Math-Exponents-Radicals-and-Logarithms.html', 'ACT Math: Exponents, Radicals and Logarithms'),
    ],
    # the last rule of each keeps two stacked fractions on neighbouring lines from touching (a margin below a formula would lift it off the line of text)
    page_css='\n.fig .grid { fill: #DDD3BC; stroke: none; }\n.fig .tip { fill: #2D2D2D; stroke: none; }\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }',
    report_css='.fig .grid{fill:#DDD3BC;stroke:none}.fig .tip{fill:#2D2D2D;stroke:none}mjx-container[jax="SVG"] > svg{margin-top:4px}',
    gone=('Similar Figures', 'Ratios, Rates', 'Official extra reps'),
)
def js_data(obj):
    def walk(o):
        if isinstance(o, str):
            assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', o), 'control character in content (a string is missing its r prefix): ' + repr(o[:80])
            return nw(o)
        if isinstance(o, list):
            return [walk(x) for x in o]
        if isinstance(o, dict):
            return {k: (v if k in ('accept', 'desmos', 'options', 'opts') else walk(v)) for k, v in o.items()}
        return o
    return json.dumps(walk(obj), ensure_ascii=False).replace('</', '<\\/')


def count_words(n, one, many):
    return '%s %s' % ({1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six'}[n], one if n == 1 else many)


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

    # sheet-specific changes to the shell's scripts and styles (figure renderers, phone layout)
    for old, new in PAGE.get('swaps', []):
        swap(old, new)

    # the tutor report has no style for the axes of a coordinate figure or for the second line color,
    # and it sets a small table beside the text of its question where the page sets it on its own line
    swap('.fig .circ{fill:none;stroke:#21442B;stroke-width:2}',
         '.fig .circ{fill:none;stroke:#21442B;stroke-width:2}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln2{stroke:#BC6C26;stroke-width:2;fill:none}'
         'body table.vtab{display:table;margin:8px 0}' + PAGE.get('report_css', ''))

    # Skill Practice items can carry a figure: it sits between the question and the answer row, and goes into the tutor report
    swap("""html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
         """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")
    swap(": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")

    # tutor report: a multiple-choice answer is the sheet's own option text, so it is printed as it is, the way the report
    # already prints the correct answer; only an answer the student typed is escaped
    swap("yours: has ? gAnswerText(i) : '', correct: gCorrectText(i),", "mc: p.type === 'mc', yours: has ? gAnswerText(i) : '', correct: gCorrectText(i),")
    swap("checked: !!st.checked, ok: !!(st.checked && st.ok),", "checked: !!st.checked, ok: !!(st.checked && st.ok), mc: p.type === 'mc',")
    swap("f.items.push({ n: n, sec: sec.sec, ok: !!r.ok, yours:", "f.items.push({ n: n, sec: sec.sec, ok: !!r.ok, mc: !!it.mc, yours:")
    swap("x.items.push({ n: i + 1, ok: !!r.ok, yours:", "x.items.push({ n: i + 1, ok: !!r.ok, mc: true, yours:")
    swap("    var mark = function(ok) { return ok ? '<span class=\"ok\">&#10003;</span>'",
         "    var yours = function(i) { return i.mc ? i.yours : esc(i.yours); };\n    var mark = function(ok) { return ok ? '<span class=\"ok\">&#10003;</span>'")
    swap("(r.i.yours ? esc(r.i.yours) : '<em>nothing</em>')", "(r.i.yours ? yours(r.i) : '<em>nothing</em>')")
    swap("i.answered ? esc(i.yours) : '<em>no answer</em>'", "i.answered ? yours(i) : '<em>no answer</em>'")
    swap("esc(i.diff), esc(i.yours), i.correct, mark(i.ok)]", "esc(i.diff), yours(i), i.correct, mark(i.ok)]")
    swap("return row([i.n, esc(i.sec), i.q, esc(i.yours), i.correct, mark(i.ok)]", "return row([i.n, esc(i.sec), i.q, yours(i), i.correct, mark(i.ok)]")
    swap("return row([i.n, i.q, esc(i.yours), i.correct, mark(i.ok)]", "return row([i.n, i.q, yours(i), i.correct, mark(i.ok)]")

    # on a phone, tighter cells let a table with several columns fit the screen
    swap('.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }',
         '.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }\n@media (max-width: 480px) { .tbl-wrap table.cases th { padding: 8px 5px; letter-spacing: 0.2px; font-size: 10.5px; } '
         '.tbl-wrap table.cases td { padding: 9px 5px; font-size: 14px; } table.vtab { font-size: 16px; } table.vtab th, table.vtab td { padding: 4px 6px; } }' + PAGE.get('page_css', ''))

    # tab 1
    sub(r'<div class="ref-page">\n.*?\n</div>\n    </div>\n\n    <!-- ============ TAB 2',
        '<div class="ref-page">\n' + RULES + '</div>\n    </div>\n\n    <!-- ============ TAB 2')
    swap('<h2>Triangle rules</h2>', '<h2>%s</h2>' % PAGE['heading'])
    swap('>1. Triangle Rules</button>', '>1. The Rules</button>')

    # titles, header, footer, storage key
    swap('SAT Math: Triangles', TITLE, 2)
    swap('CONCEPT + DRILLS &bull; TRIANGLES', 'CONCEPT + DRILLS &bull; ' + PAGE['chip'])
    swap('SAT MATH SERIES', 'ACT MATH')
    swap('&bull; SAT Math Series: Triangles', '&bull; ' + TITLE)
    swap('sat-triangles-sheet:rule', KEY, 5)
    swap('4. SAT-Style Practice</button>', '4. ACT-Style Practice</button>')

    # tab 2 intro and stepper hint
    sub(r'<p>The main idea behind these rules is simple:.*?</p>', nw(PAGE['main_idea']))
    n_extra = len(STEPS) - 1 - LAST_STARRED_STEP_INDEX
    assert all(s['ess'] for s in STEPS[:LAST_STARRED_STEP_INDEX + 1]) and not any(s['ess'] for s in STEPS[LAST_STARRED_STEP_INDEX + 1:])
    swap("(i === 5 ? 'That was the last starred step. The next three cover rules that come up less often.' : '')",
         "(i === %d ? 'That was the last starred step. The next %s cover rules that come up less often.' : '')"
         % (LAST_STARRED_STEP_INDEX, {1: 'one', 2: 'two', 3: 'three', 4: 'four'}[n_extra]) if n_extra != 1 else
         "(i === %d ? 'That was the last starred step. The next one covers a rule that comes up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    swap('Step 1 of 9', 'Step 1 of %d' % len(STEPS))

    # tab 3 note
    swap('There is no time limit here. Sketch a quick figure when a question does not give one. Enter angle measures as numbers, without the degree symbol.',
         PAGE['note3'])

    # tab 4
    swap('<h2>SAT-Style Practice: Choose Your Approach</h2>', '<h2>ACT-Style Practice: Choose Your Approach</h2>')
    n_figs = sum(1 for q in GAUNTLET if q.get('fig'))
    n_tabs = sum(1 for q in GAUNTLET if '<table' in q['stem'])
    parts = ([count_words(n_figs, 'includes a figure', 'include a figure')] if n_figs else []) + ([count_words(n_tabs, 'includes a table', 'include a table')] if n_tabs else [])
    assert len(GAUNTLET) == 10 and len(CHALLENGE) == 6
    sub(r'<p>Ten SAT-style questions in the two digital-test formats:.*?</p>',
        nw('<p>Ten ACT-style questions, each with four answer choices. They move from easier questions to medium-hard at the end'
           + (', and ' + ' and '.join(parts) if parts else '') + '. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
           + PAGE['ask'] + ' '
           'A calculator is permitted on the ACT Math test, so the Desmos button is available here. ' + PAGE['calc'] + ' '
           'Once you feel comfortable, turn on the timer and aim for a steady pace of about one minute per question.</p>'))
    swap("var dirs = { mc: 'Select one answer choice.'", "var dirs = { mc: 'Choose the best answer.'")
    swap('/* ================= Gauntlet (digital SAT formats) ================= */', '/* ================= Practice set (ACT format: all multiple choice) ================= */')
    swap('/* SAT-style tolerance: a decimal truncated or rounded to 3 places counts */', '/* tolerance: a decimal truncated or rounded to 3 places counts */')

    # tab 5
    sub(r'<p>These eight questions build on the practice set,.*?</p>',
        nw('<p>These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter in the later part of the ACT Math test. '
           'Each is a rule you already have, paired with a second idea (' + PAGE['second_ideas'] + '). Work each one, then check it right away. '
           'Focus on understanding why each approach works, even when your first attempt needs adjusting. Questions marked <strong>&#9733; starred rule</strong> use the essential rules; '
           'the ones marked <em>extra</em> lean on the unstarred rules or on a note.</p>'))

    # tab 6
    sub(r'\(Shape: “When a right triangle has.*?”\)', '(Shape: “%s”)' % PAGE['shape'])
    swap('the next time a triangle shows up', 'the next time ' + PAGE['next_time'])
    sub(r'<h3 [^>]*>Official extra reps</h3>.*?</div>\n    </div>\n</div>\n\n<div class="footer">',
        '<h3 style="font-family:\'Switzer\',\'Space Grotesk\',sans-serif; color:var(--brown-dark); margin-bottom:6px;">Where to practice next</h3>\n'
        '            <p style="font-size:14px;"><strong>Start with official ACT practice.</strong> ACT publishes free practice tests and sample questions. '
        'This sheet builds the strategies; an official practice test is where you meet the real questions. '
        '<a href="https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html" ' + LINK + '>Open ACT test prep &#8594;</a></p>\n'
        + ''.join('            <p style="font-size:14px; margin-top:10px;">%s</p>\n' % p for p in PAGE['links'])
        + '        </div>\n    </div>\n</div>\n\n<div class="footer">')

    # nothing from the triangles sheet should survive
    body = re.sub(r'data:image[^"]*', '', html)
    for word in ('Triangle rules', 'Bluebook', 'College Board', 'Khan', 'transversal', 'triangle inequality', 'SAT-style', 'SAT-Style',
                 'SAT Math Series', 'digital-test', 'degree symbol') + tuple(PAGE.get('gone', ('Similar Figures', 'Ratios, Rates'))):
        if word in PAGE.get('allowed', ()):          # a sheet about triangles uses some of the shell's own words
            continue
        assert word not in body, 'shell text survived: ' + word
    assert chr(8212) not in body, 'em dash in output'
    return html


if __name__ == '__main__':
    shell_path, out_path = sys.argv[1], sys.argv[2]
    out = build(open(shell_path, encoding='utf-8').read())
    open(out_path, 'w', encoding='utf-8').write(out)
    print('wrote', out_path, len(out), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', len(FIGS), 'figures')
