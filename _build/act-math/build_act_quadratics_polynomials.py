#!/usr/bin/env python3
"""Builds ACT-Math-Quadratics-and-Polynomials.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_quadratics_polynomials.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_coordinate_geometry_conics.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_quadratics_polynomials.py imports this file and recomputes the answer key and the figures.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - a graph is a coordinate plane drawn by the shell's geometry-figure renderer: grid lines at the whole numbers, the
    two axes, and a parabola drawn as many short straight pieces computed from its equation, so a figure and the
    numbers in its question cannot drift apart;
  - a number line for an inequality is drawn the same way, with an open circle for an endpoint that is left out.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Quadratics and Polynomials'
KEY = 'act-quadratics-polynomials-sheet:rule'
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
ZEROS = dict(a=0.5, r=-2, s=4)                                # Rule 5: the parabola y = (1/2)(x + 2)(x - 4)
MINQ = dict(a=1, b=-8, c=19)                                  # Rule 6: the parabola y = x^2 - 8x + 19
ABSV = dict(c=2, d=5)                                         # Rule 8: the values within 5 of 2, on a number line
S5 = dict(a=-0.5, r=-4, s=2)                                  # step 5: a parabola to write in factored form
S8 = dict(lo=-2, hi=5)                                        # step 8: the solutions of an inequality, on a number line
FD2 = dict(a=0.25, r=-2, s=6)                                 # skill D2: a parabola and its two crossings
P5 = dict(a=1, r=-2, s=3)                                     # practice 5: a parabola to match with its equation
MEET = dict(a=1, b=-2, c=-1, m=1, k=3)                        # Rule 9: the parabola y = x^2 - 2x - 1 and the line y = x + 3

# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">ACT lists its Algebra reporting category at $17$ to $20$ percent of the scored math questions, '
    r'and its description of that category names polynomial relationships among the kinds of equations that the questions use. '
    r'This sheet covers six skills that questions about quadratics and polynomials often use: multiplying polynomials, factoring, solving a quadratic equation by factoring, '
    r'the quadratic formula and its discriminant, the link between zeros, factors and graphs, and the maximum or minimum of a quadratic. '
    r'Four less common skills complete the list: rational expressions, absolute value equations and inequalities, a line that meets a parabola, and the remainder theorem. '
    r'As you practice, start by identifying the question type. Then decide which rule connects what is given to what is asked, '
    r'and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Multiplying polynomials',
           r'To multiply two polynomials, multiply each term of the first by each term of the second, then combine like terms. '
           r'For two binomials that makes four products, which many classes call FOIL: first, outer, inner, last.',
           '<div class="fbox">\n'
           + frow('distribute', r'$a(b + c) = ab + ac$')
           + frow('two binomials', r'$(x + a)(x + b)$ $= x^2 + (a + b)x + ab$')
           + frow('difference of squares', r'$(a + b)(a - b) = a^2 - b^2$')
           + frow('square of a sum', r'$(a + b)^2 = a^2 + 2ab + b^2$')
           + frow('square of a difference', r'$(a - b)^2 = a^2 - 2ab + b^2$')
           + frow('subtracting', 'a minus sign in front of parentheses changes the sign of every term inside')
           + '</div>\n'
           + ex('A', r'$3x(2x - 5) = 6x^2 - 15x$. The $3x$ multiplies both terms inside the parentheses.')
           + ex('B', r'$(x + 4)(x - 7)$ $= x^2 - 7x + 4x - 28$ $= x^2 - 3x - 28$. The four products are first, outer, inner and last, and the two middle products combine.')
           + ex('C', r'$(2x - 3)(x + 5)$ $= 2x^2 + 10x - 3x - 15$ $= 2x^2 + 7x - 15$.')
           + ex('D', r'$(x - 6)^2 = x^2 - 12x + 36$. The middle term is twice the product of $x$ and $-6$.')
           + ex('E', r'$(3x + 4)(3x - 4) = 9x^2 - 16$. The outer and inner products, $-12x$ and $12x$, cancel.')
           + ex('F', r'$(x + 2)(x^2 - 3x + 4)$ $= x^3 - 3x^2 + 4x + 2x^2 - 6x + 8$ $= x^3 - x^2 - 2x + 8$. Each of the two terms of the first factor multiplies all three terms of the second.')
           + ex('G', r'$(5x^2 - 2x + 7) - (2x^2 + 3x - 4)$ $= 5x^2 - 2x + 7 - 2x^2 - 3x + 4$ $= 3x^2 - 5x + 11$. The minus sign changes all three signs in the second polynomial.')
           + note(r'Squaring a binomial gives three terms, not two. Write $(x - 6)^2$ as $(x - 6)(x - 6)$ when you are unsure.'))
    + rule(2, 'Factoring',
           r'Factoring writes a polynomial as a product. It reverses multiplication, so you can check a factoring by multiplying it back out.',
           '<div class="fbox">\n'
           + frow('common factor first', 'take out the greatest factor that every term shares')
           + frow('trinomial', r'for $x^2 + bx + c$, find two numbers that multiply to $c$ and add to $b$. They are the numbers in the two factors')
           + frow('signs', r'when $c$ is positive, the two numbers have the same sign as $b$. When $c$ is negative, one is positive and one is negative')
           + frow('difference of squares', r'$a^2 - b^2 = (a + b)(a - b)$')
           + frow('perfect square', r'$a^2 + 2ab + b^2 = (a + b)^2$ and $a^2 - 2ab + b^2 = (a - b)^2$')
           + frow('leading coefficient', r'for $ax^2 + bx + c$, find two numbers that multiply to $ac$ and add to $b$, split the middle term with them, and factor by grouping')
           + frow('check', 'multiply the factors. The product should be the original polynomial')
           + '</div>\n'
           + ex('A', r'$6x^2 + 9x = 3x(2x + 3)$. The greatest common factor of the two terms is $3x$.')
           + ex('B', r'For $x^2 + 11x + 30$, two numbers that multiply to $30$ and add to $11$ are $5$ and $6$, so $x^2 + 11x + 30 = (x + 5)(x + 6)$.')
           + ex('C', r'For $x^2 - 2x - 24$, two numbers that multiply to $-24$ and add to $-2$ are $4$ and $-6$, so $x^2 - 2x - 24 = (x + 4)(x - 6)$.')
           + ex('D', r'$x^2 - 49 = (x + 7)(x - 7)$ and $4x^2 - 25 = (2x + 5)(2x - 5)$. Each is a difference of two squares.')
           + ex('E', r'$x^2 - 16x + 64 = (x - 8)^2$. The first and last terms are squares, and the middle term is twice the product of $x$ and $-8$.')
           + ex('F', r'For $2x^2 + 7x + 3$, the product $ac$ is $2 \cdot 3 = 6$, and two numbers that multiply to $6$ and add to $7$ are $1$ and $6$. '
                     r'Split the middle term and group: $2x^2 + x + 6x + 3$ $= x(2x + 1) + 3(2x + 1)$ $= (2x + 1)(x + 3)$.')
           + ex('G', r'$3x^2 - 12x - 36$ $= 3(x^2 - 4x - 12)$ $= 3(x + 2)(x - 6)$. Taking out the common factor, $3$, leaves a simpler trinomial to factor.')
           + note(r'A sum of two squares, such as $x^2 + 9$, does not factor with real numbers. Only a difference of two squares does.'))
    + rule(3, 'Solving quadratic equations by factoring',
           r'When a product equals zero, at least one of its factors is zero. To solve a quadratic equation, get zero on one side, factor the other side, and set each factor equal to zero.',
           '<div class="fbox">\n'
           + frow('zero product', r'if $ab = 0$, then $a = 0$ or $b = 0$')
           + frow('standard form', r'move every term to one side first, so that the other side is $0$')
           + frow('solutions', r'$(x - r)(x - s) = 0$ has the solutions $x = r$ and $x = s$')
           + frow('square roots', r'when $k$ is positive, $x^2 = k$ has two solutions, $x = \sqrt{k}$ and $x = -\sqrt{k}$')
           + frow('a factor of x', r'do not divide both sides by $x$, because that loses the solution $x = 0$. Factor $x$ out')
           + frow('names', 'the solutions of the equation are also called its roots, and they are the zeros of the quadratic')
           + '</div>\n'
           + ex('A', r'For $x^2 - 7x + 12 = 0$, factor the left side: $(x - 3)(x - 4) = 0$. Then $x - 3 = 0$ or $x - 4 = 0$, so $x = 3$ or $x = 4$.')
           + ex('B', r'For $x^2 + 3x = 40$, move the $40$ first: $x^2 + 3x - 40 = 0$. Then $(x + 8)(x - 5) = 0$, so $x = -8$ or $x = 5$.')
           + ex('C', r'For $x^2 = 9x$, move the $9x$ to the left: $x^2 - 9x = 0$. Then $x(x - 9) = 0$, so $x = 0$ or $x = 9$.')
           + ex('D', r'For $2x^2 - 5x - 3 = 0$, factor the left side: $(2x + 1)(x - 3) = 0$. Then $2x + 1 = 0$ or $x - 3 = 0$, so $x = -\dfrac{1}{2}$ or $x = 3$.')
           + ex('E', r'For $(x - 2)^2 = 81$, take the square root of both sides: $x - 2 = 9$ or $x - 2 = -9$, so $x = 11$ or $x = -7$.')
           + ex('F', r'A rectangle is $3$ feet longer than it is wide, and its area is $70$ square feet. With a width of $x$ feet, $x(x + 3) = 70$, so $x^2 + 3x - 70 = 0$ and $(x + 10)(x - 7) = 0$. '
                     r'A width cannot be negative, so $x = 7$, and the rectangle is $7$ feet by $10$ feet.')
           + note(r'Check a solution by substituting it into the original equation. For Example A, $3^2 - 7 \cdot 3 + 12 = 0$ and $4^2 - 7 \cdot 4 + 12 = 0$.'))
    + rule(4, 'The quadratic formula and the discriminant',
           r'The quadratic formula solves every quadratic equation, including the ones that do not factor. '
           r'The expression under its square root, the discriminant, shows how many real solutions the equation has.',
           '<div class="fbox">\n'
           + frow('formula', r'the solutions of $ax^2 + bx + c = 0$ are $x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a}$')
           + frow('discriminant', r'$b^2 - 4ac$')
           + frow('positive', 'two different real solutions')
           + frow('zero', 'one real solution')
           + frow('negative', 'no real solutions. The two solutions are complex numbers')
           + frow('perfect square', r'when $a$, $b$ and $c$ are integers and the discriminant is a perfect square, the solutions are rational and the quadratic factors')
           + frow('standard form first', r'write the equation with $0$ on one side before you read $a$, $b$ and $c$')
           + '</div>\n'
           + ex('A', r'In $x^2 - 4x - 3 = 0$, $a = 1$, $b = -4$ and $c = -3$. The discriminant is $(-4)^2 - 4 \cdot 1 \cdot (-3) = 28$, so $x = \dfrac{4 \pm \sqrt{28}}{2}$. '
                     r'Because $\sqrt{28} = 2\sqrt{7}$, the solutions are $x = 2 \pm \sqrt{7}$, which are about $4.65$ and $-0.65$.')
           + ex('B', r'For $2x^2 + 3x - 4 = 0$, the discriminant is $3^2 - 4 \cdot 2 \cdot (-4) = 41$. The solutions are $x = \dfrac{-3 \pm \sqrt{41}}{4}$, which are about $0.85$ and $-2.35$.')
           + ex('C', r'For $x^2 + 5x + 2 = 0$, the discriminant is $5^2 - 4 \cdot 1 \cdot 2 = 17$. It is positive, so the equation has two different real solutions. '
                     r'It is not a perfect square, so the quadratic does not factor with integers.')
           + ex('D', r'For $x^2 - 10x + 25 = 0$, the discriminant is $(-10)^2 - 4 \cdot 1 \cdot 25 = 0$, so the equation has one real solution. The left side is a perfect square, $(x - 5)^2 = 0$, and the solution is $x = 5$.')
           + ex('E', r'For $x^2 + 2x + 5 = 0$, the discriminant is $2^2 - 4 \cdot 1 \cdot 5 = -16$. It is negative, so the equation has no real solutions, and the graph of $y = x^2 + 2x + 5$ does not meet the $x$-axis.')
           + ex('F', r'The equation $x^2 + kx + 16 = 0$ has exactly one real solution, and $k$ is positive. The discriminant must be $0$: $k^2 - 4 \cdot 1 \cdot 16 = 0$, so $k^2 = 64$ and $k = 8$.')
           + note(r'Read $a$, $b$ and $c$ with their signs, and put a negative value in parentheses when you substitute it.'))
    + rule(5, 'Zeros, factors and graphs',
           r'A zero of a polynomial is a value of $x$ that makes the polynomial equal $0$. Each zero matches a factor of the polynomial and a point where its graph meets the $x$-axis.',
           '<div class="fbox">\n'
           + frow('zero and factor', r'the number $r$ is a zero of a polynomial when $(x - r)$ is a factor of it')
           + frow('on the graph', r'the real zeros are the $x$-intercepts of the graph')
           + frow('from zeros to an equation', r'a quadratic with zeros $r$ and $s$ has the form $y = a(x - r)(x - s)$. One more point of the graph gives the value of $a$')
           + frow('test', r'substitute a number into the polynomial. The number is a zero when the result is $0$')
           + frow('sum and product', r'the zeros of $x^2 + bx + c$ add to $-b$ and multiply to $c$')
           + frow('leading coefficient', r'when the first coefficient is not $1$, divide by it: the zeros of $ax^2 + bx + c$ add to $-\dfrac{b}{a}$ and multiply to $\dfrac{c}{a}$')
           + frow('how many', 'a quadratic has at most two real zeros, and a polynomial of degree three has at most three')
           + frow('a squared factor', r'a factor such as $(x - 3)^2$ gives a zero where the graph touches the $x$-axis and turns back')
           + '</div>\n'
           + figslot('r_zeros')
           + ex('A', r'The parabola in the figure above is $y = \dfrac{1}{2}(x + 2)(x - 4)$. Its zeros are $-2$ and $4$, and the graph crosses the $x$-axis at those two values.')
           + ex('B', r'The zeros of $x^2 + 2x - 15$ come from its factors. $x^2 + 2x - 15 = (x + 5)(x - 3)$, so the zeros are $-5$ and $3$.')
           + ex('C', r'A quadratic has zeros at $2$ and $-6$, and its graph passes through $(0, -24)$. In $y = a(x - 2)(x + 6)$, the point gives $-24 = a(0 - 2)(0 + 6)$, so $-12a = -24$ and $a = 2$. '
                     r'The equation is $y = 2(x - 2)(x + 6)$.')
           + ex('D', r'To test whether $2$ is a zero of $x^3 - 3x^2 + 4$, substitute it: $2^3 - 3 \cdot 2^2 + 4 = 0$. The result is $0$, so $2$ is a zero and $(x - 2)$ is a factor.')
           + ex('E', r'The polynomial $x(x + 4)(x - 1)$ has degree three, and it has three zeros: $0$, $-4$ and $1$.')
           + ex('F', r'The zeros of $x^2 - 9x + 14$ are $2$ and $7$. Their sum is $9$, the opposite of the coefficient of $x$, and their product is $14$, the constant term.')
           + ex('G', r'The solutions of $2x^2 - 12x + 5 = 0$ are not rational, but a question may ask only for their sum or their product. '
                     r'The sum is $-\dfrac{-12}{2} = 6$, and the product is $\dfrac{5}{2}$. Neither one requires solving the equation.')
           + note(r'The sign changes between a zero and its factor. The zero $-5$ comes from the factor $(x + 5)$, because $x + 5$ is $0$ when $x$ is $-5$.'))
    + rule(6, 'Maximum and minimum of a quadratic',
           r'The graph of a quadratic is a parabola, and its turning point is the vertex. In a word problem, the vertex gives the greatest or the least value: '
           r'a maximum height, a greatest area, a least cost.',
           '<div class="fbox">\n'
           + frow('where', r'for $y = ax^2 + bx + c$, the vertex is at $x = -\dfrac{b}{2a}$')
           + frow('which one', r'when $a$ is negative, the parabola opens downward and the vertex is a maximum. When $a$ is positive, it opens upward and the vertex is a minimum')
           + frow('the value', r'substitute that value of $x$ into the quadratic. The result is the maximum or minimum value')
           + frow('halfway', 'the vertex is halfway between the two zeros')
           + frow('vertex form', r'in $y = -2(x - 3)^2 + 11$, the greatest value of $y$ is $11$, and it happens at $x = 3$')
           + frow('two numbers', 'a question may ask where the maximum happens or how large it is. Check which one it asks for')
           + '</div>\n'
           + figslot('r_min')
           + ex('A', r'A ball is thrown upward, and its height in feet after $t$ seconds is $h = -16t^2 + 64t + 5$. The vertex is at $t = -\dfrac{64}{2(-16)} = 2$. '
                     r'The maximum height is $h = -16 \cdot 2^2 + 64 \cdot 2 + 5 = 69$ feet, and the ball reaches it after $2$ seconds.')
           + ex('B', r'The parabola in the figure above is $y = x^2 - 8x + 19$. Its vertex is at $x = -\dfrac{-8}{2 \cdot 1} = 4$, where $y = 4^2 - 8 \cdot 4 + 19 = 3$. '
                     r'The parabola opens upward, so $3$ is the least value of $y$.')
           + ex('C', r'The parabola $y = -(x - 1)(x - 9)$ has zeros at $1$ and $9$, so its vertex is halfway between them, at $x = \dfrac{1 + 9}{2} = 5$. The greatest value is $y = -(5 - 1)(5 - 9) = 16$.')
           + ex('D', r'A rectangle has a perimeter of $40$ feet. If one side is $x$ feet long, the side next to it is $20 - x$ feet long, and the area is $x(20 - x)$ square feet. '
                     r'The area is $0$ when $x$ is $0$ or $20$, so it is greatest halfway between, at $x = 10$. The greatest area is $10 \cdot 10 = 100$ square feet.')
           + ex('E', r'A shop models its daily profit, in dollars, as $y = -2x^2 + 120x - 1{,}000$, where $x$ is the price of one item in dollars. '
                     r'The profit is greatest at $x = -\dfrac{120}{2(-2)} = 30$, where $y = -2 \cdot 30^2 + 120 \cdot 30$ ${} - 1{,}000 = 800$. A price of $\$30$ gives the greatest profit, $\$800$.')
           + ex('F', r'The quadratic $y = 3(x + 2)^2 - 7$ is in vertex form. The squared part is never negative, so the least value of $y$ is $-7$, and it happens at $x = -2$.')
           + note(r'A question about a maximum or a minimum has two numbers in it: where the vertex is, and how high or low it is. Reread the question to see which one it asks for.'))
    + rule(7, 'Rational expressions',
           r'A rational expression is a fraction with a polynomial on top and a polynomial on the bottom. '
           r'Simplify it the way you simplify a fraction of numbers: factor the top and the bottom, then cancel the factors that they share.',
           '<div class="fbox">\n'
           + frow('simplify', 'factor the numerator and the denominator, then cancel common factors')
           + frow('factors only', r'cancel factors, not terms. Nothing cancels in $\dfrac{x + 6}{x + 2}$, because $x$ is a term there and not a factor')
           + frow('not allowed', r'a value of $x$ that makes the original denominator $0$ is not allowed, even after a factor cancels')
           + frow('multiply and divide', 'multiply straight across. To divide, multiply by the reciprocal')
           + frow('add and subtract', 'rewrite the fractions with a common denominator first')
           + frow('equations', r'multiply both sides by the common denominator, solve, and check that no solution makes a denominator $0$')
           + '</div>\n'
           + ex('A', r'$\dfrac{x^2 - 9}{x^2 + 5x + 6}$ $= \dfrac{(x + 3)(x - 3)}{(x + 3)(x + 2)}$ $= \dfrac{x - 3}{x + 2}$. The factor $(x + 3)$ cancels. The original expression is undefined at $x = -3$ and at $x = -2$.')
           + ex('B', r'$\dfrac{6x^2}{9x} = \dfrac{2x}{3}$ when $x$ is not $0$. The top and the bottom share the factor $3x$.')
           + ex('C', r'To add $\dfrac{2}{x}$ and $\dfrac{3}{x + 1}$, use the common denominator $x(x + 1)$: $\dfrac{2}{x} + \dfrac{3}{x + 1}$ $= \dfrac{2(x + 1) + 3x}{x(x + 1)}$ $= \dfrac{5x + 2}{x(x + 1)}$.')
           + ex('D', r'$\dfrac{x^2 - 4}{x + 5} \cdot \dfrac{x + 5}{x - 2}$ $= \dfrac{(x + 2)(x - 2)}{x - 2}$ $= x + 2$. The factors $(x + 5)$ and $(x - 2)$ both cancel.')
           + ex('E', r'To solve $\dfrac{12}{x} = x - 4$, multiply both sides by $x$: $12 = x^2 - 4x$, so $x^2 - 4x - 12 = 0$ and $(x - 6)(x + 2) = 0$. '
                     r'The solutions are $x = 6$ and $x = -2$, and neither one makes the denominator $0$.')
           + ex('F', r'The expression $\dfrac{x - 1}{x^2 - 16}$ is undefined when $x^2 - 16 = 0$, which is at $x = 4$ and at $x = -4$.')
           + note(r'To see that terms do not cancel, try a number. At $x = 2$, $\dfrac{x + 6}{x + 2}$ is $\dfrac{8}{4} = 2$, not $\dfrac{6}{2} = 3$.'), star=False)
    + rule(8, 'Absolute value equations and inequalities',
           r'The absolute value of a number is its distance from zero, so it is never negative. An equation or an inequality with an absolute value splits into two cases.',
           '<div class="fbox">\n'
           + frow('equation', r'when $k$ is positive, $|x| = k$ means $x = k$ or $x = -k$')
           + frow('less than', r'$|x| \lt k$ means $-k \lt x \lt k$: the values that are within $k$ of zero')
           + frow('greater than', r'$|x| \gt k$ means $x \lt -k$ or $x \gt k$: the values that are farther than $k$ from zero')
           + frow('isolate first', 'get the absolute value alone on one side before you split it into cases')
           + frow('no solution', r'an absolute value is never negative, so an equation such as $|x| = -3$ has no solution')
           + frow('distance', r'$|x - c|$ is the distance between $x$ and $c$ on a number line')
           + '</div>\n'
           + ex('A', r'For $|x - 3| = 7$, the two cases are $x - 3 = 7$ and $x - 3 = -7$, so $x = 10$ or $x = -4$. Both numbers are $7$ units from $3$.')
           + ex('B', r'For $2|x + 1| - 3 = 9$, isolate the absolute value first: $2|x + 1| = 12$, so $|x + 1| = 6$. Then $x + 1 = 6$ or $x + 1 = -6$, so $x = 5$ or $x = -7$.')
           + figslot('r_abs')
           + ex('C', r'For $|x - 2| \lt 5$, write $-5 \lt x - 2 \lt 5$ and add $2$ to all three parts: $-3 \lt x \lt 7$. The number line above shows these values, which are the numbers within $5$ units of $2$.')
           + ex('D', r'For $|2x + 1| \geq 9$, the two cases are $2x + 1 \leq -9$ and $2x + 1 \geq 9$, so $x \leq -5$ or $x \geq 4$.')
           + ex('E', r'The equation $|x + 4| = -2$ has no solution, because an absolute value is never negative.')
           + ex('F', r'A part must be within $3$ grams of $50$ grams. Its weight, $x$, satisfies $|x - 50| \leq 3$, which means $47 \leq x \leq 53$.')
           + note(r'A “less than” inequality gives one connected range, between two numbers. A “greater than” inequality gives two separate ranges, one on each side.'), star=False)
    + rule(9, 'A line and a parabola',
           r'A line and a parabola can meet at two points, at one point, or not at all. Each point where they meet is a solution of the system made of the two equations.',
           '<div class="fbox">\n'
           + frow('set them equal', r'when both equations are solved for $y$, set the two expressions equal to each other')
           + frow('solve', r'move every term to one side, and solve the quadratic equation for $x$')
           + frow('the other coordinate', r'substitute each value of $x$ into the equation of the line to find $y$')
           + frow('how many points', 'the discriminant of that quadratic equation is positive for two points, zero for one point, and negative for no points')
           + frow('one point', 'when the discriminant is zero, the line touches the parabola at one point. That line is tangent to the parabola')
           + frow('with a graph', 'graph both equations in the calculator. The points where the graphs cross are the solutions')
           + '</div>\n'
           + figslot('r_meet')
           + ex('A', r'The figure above shows the line $y = x + 3$ and the parabola $y = x^2 - 2x - 1$. Set the two expressions equal: $x^2 - 2x - 1 = x + 3$, so $x^2 - 3x - 4 = 0$ and $(x - 4)(x + 1) = 0$. '
                     r'Then $x = 4$ or $x = -1$. The line gives $y = 4 + 3 = 7$ and $y = -1 + 3 = 2$, so the graphs meet at $(4, 7)$ and $(-1, 2)$.')
           + ex('B', r'For the line $y = 2x - 4$ and the parabola $y = x^2 - 2x$, setting the expressions equal gives $x^2 - 2x = 2x - 4$, so $x^2 - 4x + 4 = 0$, which is $(x - 2)^2 = 0$. '
                     r'The only solution is $x = 2$, where $y = 2 \cdot 2 - 4 = 0$. The line touches the parabola at the one point $(2, 0)$.')
           + ex('C', r'For the line $y = x - 5$ and the parabola $y = x^2 + 1$, setting the expressions equal gives $x^2 + 1 = x - 5$, so $x^2 - x + 6 = 0$. '
                     r'The discriminant is $(-1)^2 - 4 \cdot 1 \cdot 6 = -23$. It is negative, so the system has no real solutions, and the line does not meet the parabola.')
           + ex('D', r'A horizontal line works the same way. The line $y = 7$ meets the parabola $y = x^2 - 2$ where $x^2 - 2 = 7$, so $x^2 = 9$ and $x = 3$ or $x = -3$. The points are $(3, 7)$ and $(-3, 7)$.')
           + ex('E', r'The line $y = 2x + k$ meets the parabola $y = x^2$ at exactly one point. Setting the expressions equal gives $x^2 = 2x + k$, so $x^2 - 2x - k = 0$. '
                     r'The discriminant, $(-2)^2 - 4 \cdot 1 \cdot (-k) = 4 + 4k$, must be $0$, so $k = -1$.')
           + note(r'At a point where the graphs meet, the line and the parabola give the same value of $y$. The line is usually the quicker one to use, and the parabola makes a good check.'), star=False)
    + rule(10, 'The remainder theorem',
           r'When a polynomial is divided by an expression such as $x - 2$, there may be a remainder. The remainder theorem finds that remainder by substituting, so no long division is needed.',
           '<div class="fbox">\n'
           + frow('remainder', r'the remainder when a polynomial is divided by $x - a$ is the value of the polynomial at $x = a$')
           + frow('the number to substitute', r'use the value of $x$ that makes the divisor $0$. For the divisor $x + 3$, that value is $-3$')
           + frow('a remainder of zero', r'when the remainder is $0$, the divisor $x - a$ is a factor of the polynomial, and $a$ is a zero of it')
           + frow('in a division', 'the polynomial equals the divisor times the quotient, plus the remainder')
           + frow('an unknown coefficient', 'when a question gives the remainder, substitute, set the result equal to that remainder, and solve')
           + '</div>\n'
           + ex('A', r'When $x^3 - 4x + 5$ is divided by $x - 2$, the remainder is the value at $x = 2$: $2^3 - 4 \cdot 2 + 5 = 5$.')
           + ex('B', r'When $2x^2 + 3x - 7$ is divided by $x + 3$, the number to substitute is $-3$: $2 \cdot (-3)^2 + 3 \cdot (-3) - 7 = 2$. The remainder is $2$.')
           + ex('C', r'Division gives the same result. $x^2 + 5x + 1$ divided by $x - 2$ is $x + 7$ with a remainder of $15$, because $(x - 2)(x + 7) + 15$ $= x^2 + 5x + 1$. '
                     r'The value at $x = 2$ is also $15$: $2^2 + 5 \cdot 2 + 1 = 15$.')
           + ex('D', r'When $x^3 + kx - 6$ is divided by $x - 2$, the remainder is $10$. Substituting $x = 2$ gives $8 + 2k - 6 = 10$, so $2k = 8$ and $k = 4$.')
           + ex('E', r'When $x^3 - 7x + 6$ is divided by $x - 2$, the remainder is $2^3 - 7 \cdot 2 + 6 = 0$. A remainder of $0$ means that $x - 2$ is a factor of the polynomial and that $2$ is a zero of it.')
           + note(r'The remainder theorem and the zero test of Rule 5 are the same idea. A zero is a value of $x$ that gives a remainder of $0$.'), star=False)
    + '<div class="divider"></div>\n<h2>Common mistakes and what to check</h2>\n'
    + '<p>These are common sign and setup mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'squaring a binomial term by term', r'$(x + 5)^2$ is $(x + 5)(x + 5) = x^2 + 10x + 25$, not $x^2 + 25$. The middle term, $10x$, comes from the outer and inner products.')
    + mistake(2, 'giving the factors the wrong signs', r'$x^2 - 5x - 14 = (x - 7)(x + 2)$, because $-7$ and $2$ multiply to $-14$ and add to $-5$. The product $(x + 7)(x - 2)$ multiplies out to $x^2 + 5x - 14$, which has the wrong middle term.')
    + mistake(3, 'setting a factor equal to a number other than zero', r'For $(x - 3)(x - 4) = 6$, writing $x - 3 = 6$ does not work, because the zero product rule needs a $0$. Multiply out and move the $6$ first: '
                 r'$x^2 - 7x + 12 = 6$, so $x^2 - 7x + 6 = 0$ and $(x - 1)(x - 6) = 0$. The solutions are $x = 1$ and $x = 6$.')
    + mistake(4, 'dividing both sides by x', r'For $x^2 = 6x$, dividing both sides by $x$ leaves only $x = 6$. Move every term to one side and factor: $x^2 - 6x = 0$, so $x(x - 6) = 0$, and $x = 0$ or $x = 6$.')
    + mistake(5, 'dropping a negative sign in the discriminant', r'For $x^2 - 6x - 2 = 0$, the discriminant is $(-6)^2 - 4 \cdot 1 \cdot (-2)$ $= 36 + 8 = 44$, not $36 - 8 = 28$. Subtracting a negative product adds.')
    + mistake(6, 'copying the sign of a zero into its factor', r'A quadratic with zeros $2$ and $-5$ has the factors $(x - 2)$ and $(x + 5)$, not $(x + 2)$ and $(x - 5)$. Each factor is $0$ at its own zero.')
    + mistake(7, 'giving the time when the question asks for the height', r'For $h = -16t^2 + 96t$, the vertex is at $t = 3$, and the maximum height is $h = -16 \cdot 3^2 + 96 \cdot 3 = 144$. '
                 r'When a question asks for the maximum height, the answer is $144$, not $3$.')
    + mistake(8, 'keeping only one case of an absolute value', r'The equation $|x - 1| = 4$ has two solutions. The case $x - 1 = 4$ gives $x = 5$, and the case $x - 1 = -4$ gives $x = -3$. Stopping after the first case leaves out $-3$.')
    + mistake(9, 'giving one coordinate when a question asks for the points', r'The system $y = x^2$ and $y = x + 6$ leads to $x^2 - x - 6 = 0$, so $x = 3$ or $x = -2$. '
                 r'When a question asks for the points, find $y$ as well: the points are $(3, 9)$ and $(-2, 4)$.')
    + mistake(10, 'substituting a number with the wrong sign', r'To find the remainder when $x^2 + 4x + 1$ is divided by $x + 2$, substitute $x = -2$, not $x = 2$: $(-2)^2 + 4 \cdot (-2) + 1 = -3$. '
                  r'Substituting $2$ gives $13$, which is the remainder for the divisor $x - 2$.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'
# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Multiplying polynomials',
         rule=r'$(a - b)^2 = a^2 - 2ab + b^2$ &nbsp;·&nbsp; $(a + b)(a - b) = a^2 - b^2$',
         say='Multiply each product on its own line first. Then combine, and watch the minus sign in front of the second product.',
         prob=r'Write $(2x - 5)^2 - (x + 3)(x - 3)$ as a polynomial in standard form.',
         sol=r'<strong>Given:</strong> $(2x - 5)^2 - (x + 3)(x - 3)$.<br><strong>Step 1: square the binomial.</strong> $(2x - 5)^2 = 4x^2 - 20x + 25$.<br><strong>Step 2: multiply the second pair.</strong> $(x + 3)(x - 3) = x^2 - 9$.<br><strong>Step 3: subtract.</strong> $4x^2 - 20x + 25 - (x^2 - 9)$ $= 4x^2 - 20x + 25 - x^2 + 9$ $= 3x^2 - 20x + 34$.',
         trap=r'Subtracting $9$ at the end, which gives $3x^2 - 20x + 16$. The minus sign in front of $(x^2 - 9)$ changes both signs, so the $9$ is added.',
         micro=dict(q=r'The coefficient of $x$ in the product $(x + 8)(x - 3)$ is', accept=['5'],
                    exp=r'$(x + 8)(x - 3) = x^2 + 5x - 24$, because $-3x + 8x = 5x$.')),
    dict(ess=True, name='Rule 2: Factoring',
         rule=r'common factor first, then two numbers that multiply to $c$ and add to $b$',
         say='Look for a common factor before anything else. Then factor what is left, and multiply back to check.',
         prob=r'Factor $3x^2 - 6x - 45$ completely.',
         sol=r'<strong>Given:</strong> $3x^2 - 6x - 45$.<br><strong>Step 1: take out the common factor.</strong> $3x^2 - 6x - 45 = 3(x^2 - 2x - 15)$.<br><strong>Step 2: find the two numbers.</strong> Two numbers that multiply to $-15$ and add to $-2$ are $3$ and $-5$.<br><strong>Step 3: write the factors.</strong> $3(x + 3)(x - 5)$.<br><strong>Check:</strong> $(x + 3)(x - 5) = x^2 - 2x - 15$, and multiplying by $3$ gives the original polynomial.',
         trap=r'Stopping at $3(x^2 - 2x - 15)$. The trinomial inside the parentheses still factors, so the factoring is not complete.',
         micro=dict(q=r'$x^2 - 13x + 30 = (x - 3)(x - c)$. The value of $c$ is', accept=['10'],
                    exp=r'Two numbers that multiply to $30$ and add to $-13$ are $-3$ and $-10$, so $x^2 - 13x + 30 = (x - 3)(x - 10)$.')),
    dict(ess=True, name='Rule 3: Solving quadratic equations by factoring',
         rule=r'if $ab = 0$, then $a = 0$ or $b = 0$',
         say='Get zero on one side before you factor. Then set each factor equal to zero.',
         prob=r'What are the solutions of $x^2 - 4x = 21$?',
         sol=r'<strong>Given:</strong> $x^2 - 4x = 21$.<br><strong>Step 1: get zero on one side.</strong> $x^2 - 4x - 21 = 0$.<br><strong>Step 2: factor.</strong> $(x - 7)(x + 3) = 0$.<br><strong>Step 3: set each factor equal to zero.</strong> $x - 7 = 0$ or $x + 3 = 0$, so $x = 7$ or $x = -3$.<br><strong>Check:</strong> $7^2 - 4 \cdot 7 = 21$ and $(-3)^2 - 4 \cdot (-3) = 21$.',
         trap=r'Factoring the left side as $x(x - 4) = 21$ and setting each factor equal to $21$. The zero product rule works only when the other side is $0$.',
         micro=dict(q=r'The positive solution of $x^2 + 2x - 35 = 0$ is', accept=['5'],
                    exp=r'$(x + 7)(x - 5) = 0$, so $x = -7$ or $x = 5$. The positive solution is $5$.')),
    dict(ess=True, name='Rule 4: The quadratic formula and the discriminant',
         rule=r'the solutions of $ax^2 + bx + c = 0$ are $x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a}$',
         say='Read $a$, $b$ and $c$ with their signs. Find the discriminant first, because it shows what kind of solutions to expect.',
         prob=r'What are the solutions of $x^2 + 6x + 4 = 0$? How many real solutions does $x^2 + 6x + 10 = 0$ have?',
         sol=r'<strong>Given:</strong> $x^2 + 6x + 4 = 0$ and $x^2 + 6x + 10 = 0$.<br><strong>Step 1: find the discriminant of the first equation.</strong> $6^2 - 4 \cdot 1 \cdot 4 = 20$.<br><strong>Step 2: use the formula.</strong> $x = \dfrac{-6 \pm \sqrt{20}}{2}$.<br><strong>Step 3: simplify.</strong> $\sqrt{20} = 2\sqrt{5}$, and both terms of the numerator are divided by $2$, so $x = -3 \pm \sqrt{5}$.<br><strong>Step 4: find the discriminant of the second equation.</strong> $6^2 - 4 \cdot 1 \cdot 10 = -4$. It is negative, so the second equation has no real solutions.',
         trap=r'Dividing only the $-6$ by $2$, which gives $-3 \pm \sqrt{20}$. The $2$ in the denominator divides both terms of the numerator.',
         micro=dict(q=r'The discriminant of $x^2 - 3x - 5 = 0$ is', accept=['29'],
                    exp=r'$(-3)^2 - 4 \cdot 1 \cdot (-5) = 9 + 20 = 29$.')),
    dict(ess=True, name='Rule 5: Zeros, factors and graphs',
         rule=r'a quadratic with zeros $r$ and $s$ has the form $y = a(x - r)(x - s)$',
         say='Write a factor for each zero, with the sign changed. Then use one more point of the graph to find $a$.',
         fig='s5',
         prob=r'The parabola above crosses the $x$-axis at $-4$ and at $2$, and it crosses the $y$-axis at $4$. What is an equation of the parabola in factored form?',
         sol=r'<strong>Given:</strong> zeros at $-4$ and $2$, and the point $(0, 4)$.<br><strong>Step 1: write a factor for each zero.</strong> $y = a(x + 4)(x - 2)$.<br><strong>Step 2: use the point.</strong> $4 = a(0 + 4)(0 - 2)$, so $-8a = 4$ and $a = -\dfrac{1}{2}$.<br><strong>Step 3: write the equation.</strong> $y = -\dfrac{1}{2}(x + 4)(x - 2)$.<br><strong>Check:</strong> the parabola opens downward, which matches a negative value of $a$.',
         trap=r'Stopping at $y = (x + 4)(x - 2)$. That parabola has the same zeros, but it crosses the $y$-axis at $-8$. The $y$-intercept gives the value of $a$.',
         micro=dict(q=r'The polynomial $(x - 6)(x + 1)$ has two zeros. The lesser zero is', accept=['-1'],
                    exp=r'The zeros are $6$ and $-1$, and the lesser one is $-1$.')),
    dict(ess=True, name='Rule 6: Maximum and minimum of a quadratic',
         rule=r'the vertex is halfway between the two zeros',
         say='Find where the vertex is first. Then substitute to get the greatest or least value, and check which of the two the question asks for.',
         prob=r'A rectangular garden will be fenced on three sides, with a wall as its fourth side. There are $120$ feet of fence. '
              r'When each of the two sides that meet the wall is $x$ feet long, the area of the garden is $x(120 - 2x)$ square feet. What is the greatest possible area of the garden?',
         sol=r'<strong>Given:</strong> $120$ feet of fence and an area of $x(120 - 2x)$ square feet.<br><strong>Step 1: find the zeros.</strong> The area is $0$ when $x = 0$ or when $120 - 2x = 0$, which is $x = 60$.<br><strong>Step 2: find the vertex.</strong> It is halfway between the zeros, at $x = \dfrac{0 + 60}{2} = 30$.<br><strong>Step 3: find the area.</strong> $30(120 - 2 \cdot 30) = 30 \cdot 60 = 1{,}800$ square feet.',
         trap=r'Answering $30$, which is the length of a side and not the area. A square garden, with $x = 40$, has an area of only $40 \cdot 40 = 1{,}600$ square feet.',
         micro=dict(q=r'The least value of $y = x^2 + 4x + 9$ is', accept=['5'],
                    exp=r'The vertex is at $x = -\dfrac{4}{2 \cdot 1} = -2$, where $y = (-2)^2 + 4 \cdot (-2) + 9 = 5$.')),
    dict(ess=False, name='Rule 7: Rational expressions',
         rule=r'factor the numerator and the denominator, then cancel common factors',
         say='Factor before you cancel. Then look back at the original denominator to see which values are not allowed.',
         prob=r'Simplify $\dfrac{x^2 + x - 12}{x^2 - 16}$. Which values of $x$ are not allowed?',
         sol=r'<strong>Given:</strong> $\dfrac{x^2 + x - 12}{x^2 - 16}$.<br><strong>Step 1: factor the numerator.</strong> $x^2 + x - 12 = (x + 4)(x - 3)$.<br><strong>Step 2: factor the denominator.</strong> $x^2 - 16 = (x + 4)(x - 4)$.<br><strong>Step 3: cancel the common factor.</strong> $\dfrac{(x + 4)(x - 3)}{(x + 4)(x - 4)} = \dfrac{x - 3}{x - 4}$.<br><strong>Step 4: find the values that are not allowed.</strong> The original denominator is $0$ at $x = 4$ and at $x = -4$, so neither value is allowed.',
         trap=r'Cancelling the $x^2$ on top with the $x^2$ on the bottom. Those are terms, not factors, so they do not cancel.',
         micro=dict(q=r'When $x$ is not $0$, $\dfrac{8x^3}{2x}$ simplifies to $kx^2$. The value of $k$ is', accept=['4'],
                    exp=r'$\dfrac{8x^3}{2x} = 4x^2$, so $k = 4$.')),
    dict(ess=False, name='Rule 8: Absolute value equations and inequalities',
         rule=r'$|x| \lt k$ means $-k \lt x \lt k$',
         say='Write the inequality without the absolute value bars first. Then do the same step to all three parts.',
         fig='s8',
         prob=r'Solve $|2x - 3| \leq 7$. The number line above shows the solutions.',
         sol=r'<strong>Given:</strong> $|2x - 3| \leq 7$.<br><strong>Step 1: write it without the bars.</strong> $-7 \leq 2x - 3 \leq 7$.<br><strong>Step 2: add $3$ to all three parts.</strong> $-4 \leq 2x \leq 10$.<br><strong>Step 3: divide by $2$.</strong> $-2 \leq x \leq 5$.<br><strong>Check:</strong> at $x = 0$, $|2 \cdot 0 - 3| = 3$, which is less than $7$.',
         trap=r'Writing only $2x - 3 \leq 7$, which gives $x \leq 5$ and leaves out the left end. A value such as $x = -10$ would pass that test, but $|2 \cdot (-10) - 3| = 23$.',
         micro=dict(q=r'The equation $|x + 5| = 9$ has two solutions. The lesser solution is', accept=['-14'],
                    exp=r'$x + 5 = 9$ gives $x = 4$, and $x + 5 = -9$ gives $x = -14$. The lesser solution is $-14$.')),
    dict(ess=False, name='Rule 9: A line and a parabola',
         rule=r'set the two expressions for $y$ equal, solve for $x$, then find $y$',
         say='Set the two expressions equal first. After you solve for $x$, go back for $y$, and check what the question asks for.',
         prob=r'The line $y = 2x + 3$ meets the parabola $y = x^2 - 5$ at two points. What are the coordinates of the two points?',
         sol=r'<strong>Given:</strong> $y = 2x + 3$ and $y = x^2 - 5$.<br><strong>Step 1: set the expressions equal.</strong> $x^2 - 5 = 2x + 3$.<br><strong>Step 2: get zero on one side.</strong> $x^2 - 2x - 8 = 0$.<br><strong>Step 3: factor.</strong> $(x - 4)(x + 2) = 0$, so $x = 4$ or $x = -2$.<br><strong>Step 4: find $y$ from the line.</strong> $y = 2 \cdot 4 + 3 = 11$ and $y = 2 \cdot (-2) + 3 = -1$. The points are $(4, 11)$ and $(-2, -1)$.<br><strong>Check:</strong> the parabola gives $4^2 - 5 = 11$ and $(-2)^2 - 5 = -1$.',
         trap=r'Stopping at $x = 4$ and $x = -2$. Those are the $x$-coordinates. The question asks for the points, so each one needs its $y$-coordinate.',
         micro=dict(q=r'The line $y = 3x$ meets the parabola $y = x^2 - 10$ at two points. The greater of the two $x$-coordinates is', accept=['5'],
                    exp=r'$x^2 - 10 = 3x$ gives $x^2 - 3x - 10 = 0$, so $(x - 5)(x + 2) = 0$ and $x = 5$ or $x = -2$. The greater one is $5$.')),
    dict(ess=False, name='Rule 10: The remainder theorem',
         rule=r'the remainder when a polynomial is divided by $x - a$ is the value of the polynomial at $x = a$',
         say='Find the number that makes the divisor zero. Substitute it, and keep each sign.',
         prob=r'What is the remainder when $2x^3 - 3x^2 + 4x - 5$ is divided by $x - 2$? What is the remainder when the same polynomial is divided by $x + 1$?',
         sol=r'<strong>Given:</strong> $2x^3 - 3x^2 + 4x - 5$, divided by $x - 2$ and by $x + 1$.<br><strong>Step 1: find the number for the first divisor.</strong> $x - 2$ is $0$ at $x = 2$.<br><strong>Step 2: substitute.</strong> $2 \cdot 2^3 - 3 \cdot 2^2 + 4 \cdot 2 - 5$ $= 16 - 12 + 8 - 5 = 7$.<br><strong>Step 3: find the number for the second divisor.</strong> $x + 1$ is $0$ at $x = -1$.<br><strong>Step 4: substitute.</strong> $2 \cdot (-1)^3 - 3 \cdot (-1)^2$ ${} + 4 \cdot (-1) - 5$ $= -2 - 3 - 4 - 5 = -14$. The remainders are $7$ and $-14$.',
         trap=r'Substituting $x = 1$ for the divisor $x + 1$. That divisor is $0$ at $x = -1$, so $-1$ is the number to substitute.',
         micro=dict(q=r'When $x^2 + kx + 3$ is divided by $x - 1$, the remainder is $10$. The value of $k$ is', accept=['6'],
                    exp=r'Substituting $x = 1$ gives $1 + k + 3 = 10$, so $k = 6$.')),
]
LAST_STARRED_STEP_INDEX = 5
# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Multiplying and factoring', items=[
        dict(q=r'$(x + 6)(x - 2) = x^2 + bx - 12$. The value of $b$ is', accept=['4'],
             exp=r'$(x + 6)(x - 2) = x^2 - 2x + 6x - 12$, and $-2x + 6x = 4x$.'),
        dict(q=r'The coefficient of $x$ in $(3x - 5)^2$ is', accept=['-30'],
             exp=r'$(3x - 5)^2 = 9x^2 - 30x + 25$. The middle term is twice the product of $3x$ and $-5$.'),
        dict(q=r'$x^2 + 13x + 36 = (x + 4)(x + c)$. The value of $c$ is', accept=['9'],
             exp=r'Two numbers that multiply to $36$ and add to $13$ are $4$ and $9$, so $x^2 + 13x + 36 = (x + 4)(x + 9)$.'),
        dict(mc=True, q=r'Which of the following is a factor of $x^2 - 3x - 40$?',
             opts=['$x - 8$', '$x - 5$', '$x + 4$', '$x + 8$'], correct=0,
             exp=r'$x^2 - 3x - 40 = (x - 8)(x + 5)$, so $x - 8$ is a factor. The other factor is $x + 5$, not $x - 5$ or $x + 8$.'),
    ]),
    dict(sec='B. Solving quadratic equations', items=[
        dict(q=r'The positive solution of $x^2 - 3x - 28 = 0$ is', accept=['7'],
             exp=r'$(x - 7)(x + 4) = 0$, so $x = 7$ or $x = -4$.'),
        dict(q=r'The sum of the two solutions of $x^2 - 12x + 27 = 0$ is', accept=['12'],
             exp=r'$(x - 3)(x - 9) = 0$, so the solutions are $3$ and $9$, and $3 + 9 = 12$.'),
        dict(q=r'The equation $x^2 = 10x$ has two solutions. The greater solution is', accept=['10'],
             exp=r'$x^2 - 10x = 0$, so $x(x - 10) = 0$ and $x = 0$ or $x = 10$.'),
        dict(q=r'The negative solution of $2x^2 + 3x - 20 = 0$ is', accept=['-4'],
             exp=r'$(2x - 5)(x + 4) = 0$, so $x = \dfrac{5}{2}$ or $x = -4$.'),
    ]),
    dict(sec='C. The quadratic formula and the discriminant', items=[
        dict(q=r'The discriminant of $3x^2 + 2x - 4 = 0$ is', accept=['52'],
             exp=r'$2^2 - 4 \cdot 3 \cdot (-4) = 4 + 48 = 52$.'),
        dict(q=r'The number of real solutions of $x^2 - 6x + 11 = 0$ is', accept=['0'],
             exp=r'The discriminant is $(-6)^2 - 4 \cdot 1 \cdot 11 = -8$. It is negative, so there are no real solutions.'),
        dict(q=r'The equation $x^2 + 12x + c = 0$ has exactly one real solution. The value of $c$ is', accept=['36'],
             exp=r'The discriminant must be $0$: $12^2 - 4c = 0$, so $4c = 144$ and $c = 36$.'),
        dict(q=r'The solutions of $x^2 - 2x - 11 = 0$ are $1 \pm \sqrt{k}$. The value of $k$ is', accept=['12'],
             exp=r'The discriminant is $(-2)^2 - 4 \cdot 1 \cdot (-11) = 48$, so $x = \dfrac{2 \pm \sqrt{48}}{2}$. Because $\sqrt{48} = 2\sqrt{12}$, the solutions are $1 \pm \sqrt{12}$.'),
    ]),
    dict(sec='D. Zeros, maximum and minimum', items=[
        dict(q=r'The polynomial $(x + 9)(x - 4)$ has two zeros. Their sum is', accept=['-5'],
             exp=r'The zeros are $-9$ and $4$, and $-9 + 4 = -5$.'),
        dict(q=r'The parabola below crosses the $x$-axis at $-2$ and at $6$. The $x$-coordinate of its vertex is', fig='f_d2', accept=['2'],
             exp=r'The vertex is halfway between the two crossings: $\dfrac{-2 + 6}{2} = 2$.'),
        dict(q=r'The greatest value of $y = -x^2 + 14x - 30$ is', accept=['19'],
             exp=r'The vertex is at $x = -\dfrac{14}{2 \cdot (-1)} = 7$, where $y = -7^2 + 14 \cdot 7 - 30 = 19$.'),
        dict(q=r'The height of a model rocket, in feet, $t$ seconds after it is launched is $h = -16t^2 + 160t$. The number of seconds that the rocket takes to reach its maximum height is', accept=['5'],
             exp=r'The vertex is at $t = -\dfrac{160}{2 \cdot (-16)} = 5$. The question asks for the time, not for the height.'),
    ]),
    dict(sec='E. Rational expressions and absolute value', items=[
        dict(q=r'When $x$ is not $-6$, $\dfrac{x^2 - 36}{x + 6}$ simplifies to $x - c$. The value of $c$ is', accept=['6'],
             exp=r'$\dfrac{x^2 - 36}{x + 6} = \dfrac{(x + 6)(x - 6)}{x + 6} = x - 6$.'),
        dict(q=r'The expression $\dfrac{x + 2}{x^2 - 5x}$ is undefined at $x = 0$ and at one other value of $x$. That value is', accept=['5'],
             exp=r'The denominator is $x^2 - 5x = x(x - 5)$, which is $0$ at $x = 0$ and at $x = 5$.'),
        dict(q=r'The greater solution of $|x - 6| = 10$ is', accept=['16'],
             exp=r'$x - 6 = 10$ gives $x = 16$, and $x - 6 = -10$ gives $x = -4$.'),
        dict(q=r'The solutions of $|x + 1| \lt 8$ are the values of $x$ with $a \lt x \lt 7$. The value of $a$ is', accept=['-9'],
             exp=r'$-8 \lt x + 1 \lt 8$, and subtracting $1$ from all three parts gives $-9 \lt x \lt 7$.'),
    ]),
    dict(sec='F. A line and a parabola', items=[
        dict(q=r'The line $y = 13$ meets the parabola $y = x^2 - 3$ at two points. The positive $x$-coordinate is', accept=['4'],
             exp=r'$x^2 - 3 = 13$ gives $x^2 = 16$, so $x = 4$ or $x = -4$.'),
        dict(q=r'The line $y = x - 4$ meets the parabola $y = x^2 - 4x$ at two points. The sum of the $x$-coordinates of the two points is', accept=['5'],
             exp=r'$x^2 - 4x = x - 4$ gives $x^2 - 5x + 4 = 0$, so $(x - 1)(x - 4) = 0$. The $x$-coordinates are $1$ and $4$, and $1 + 4 = 5$.'),
        dict(q=r'The line $y = 2x + 2$ meets the parabola $y = x^2 - 1$ at two points. The $y$-coordinate of the point with the greater $x$-coordinate is', accept=['8'],
             exp=r'$x^2 - 1 = 2x + 2$ gives $x^2 - 2x - 3 = 0$, so $(x - 3)(x + 1) = 0$ and $x = 3$ or $x = -1$. At $x = 3$, the line gives $y = 2 \cdot 3 + 2 = 8$.'),
        dict(q=r'The number of points where the line $y = 2x - 6$ meets the parabola $y = x^2 - 4x + 3$ is', accept=['1'],
             exp=r'$x^2 - 4x + 3 = 2x - 6$ gives $x^2 - 6x + 9 = 0$, which is $(x - 3)^2 = 0$. The only solution is $x = 3$, so the graphs meet at one point.'),
    ]),
    dict(sec='G. Remainders, sums and products', items=[
        dict(q=r'The remainder when $x^3 + 2x^2 - 5$ is divided by $x - 2$ is', accept=['11'],
             exp=r'Substitute $x = 2$: $2^3 + 2 \cdot 2^2 - 5 = 11$.'),
        dict(q=r'The remainder when $x^2 - 5x + 3$ is divided by $x + 2$ is', accept=['17'],
             exp=r'The divisor $x + 2$ is $0$ at $x = -2$. Substituting gives $(-2)^2 - 5 \cdot (-2) + 3 = 17$.'),
        dict(q=r'The sum of the two solutions of $3x^2 - 12x + 7 = 0$ is', accept=['4'],
             exp=r'The sum of the solutions of $ax^2 + bx + c = 0$ is $-\dfrac{b}{a}$, which is $-\dfrac{-12}{3} = 4$.'),
        dict(q=r'The product of the two solutions of $2x^2 + 9x - 16 = 0$ is', accept=['-8'],
             exp=r'The product of the solutions of $ax^2 + bx + c = 0$ is $\dfrac{c}{a}$, which is $\dfrac{-16}{2} = -8$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-style practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'Which of the following expressions is equivalent to $(3x - 2)(x + 5)$?',
         options=[r'$3x^2 - 10$', r'$3x^2 + 3x - 10$', r'$3x^2 + 13x - 10$', r'$3x^2 + 13x + 10$'], correct=2,
         sol=r'<strong>Given:</strong> $(3x - 2)(x + 5)$.<br><br><strong>Multiply each pair of terms:</strong> $3x^2 + 15x - 2x - 10$.<br><strong>Combine like terms:</strong> $3x^2 + 13x - 10$.',
         trap=r'Two binomials give four products. Choice A keeps only the first and last products. Choice B adds $5$ and $-2$ to get the middle coefficient, and choice D has the wrong sign on the last product.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'Which of the following is a factored form of $x^2 - 5x - 36$?',
         options=[r'$(x - 9)(x + 4)$', r'$(x - 6)(x + 6)$', r'$(x + 9)(x - 4)$', r'$(x - 12)(x + 3)$'], correct=0,
         sol=r'<strong>Given:</strong> $x^2 - 5x - 36$.<br><br><strong>Find the two numbers:</strong> two numbers that multiply to $-36$ and add to $-5$ are $-9$ and $4$.<br><strong>Write the factors:</strong> $(x - 9)(x + 4)$.<br><strong>Check:</strong> $(x - 9)(x + 4)$ $= x^2 + 4x - 9x - 36$, which is $x^2 - 5x - 36$.',
         trap=r'The two numbers must multiply to $-36$ and add to $-5$. Choice C has the signs reversed, so its middle term is $5x$. Choice D uses $-12$ and $3$, which add to $-9$. Choice B is $x^2 - 36$, which has no middle term.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'What are the solutions of the equation $x^2 - 11x + 24 = 0$?',
         options=[r'$-8$ and $-3$', r'$-8$ and $3$', r'$-3$ and $8$', r'$3$ and $8$'], correct=3,
         sol=r'<strong>Given:</strong> $x^2 - 11x + 24 = 0$.<br><br><strong>Factor:</strong> two numbers that multiply to $24$ and add to $-11$ are $-3$ and $-8$, so $(x - 3)(x - 8) = 0$.<br><strong>Set each factor equal to zero:</strong> $x - 3 = 0$ or $x - 8 = 0$, so $x = 3$ or $x = 8$.',
         trap=r'Each factor is $0$ at its own solution, so the factor $(x - 3)$ gives the solution $3$. Choice A copies the signs from the factors. Choices B and C each change the sign of one solution.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'What are the solutions of the equation $x^2 - 6x + 7 = 0$?',
         options=[r'$-3 \pm \sqrt{2}$', r'$3 \pm \sqrt{2}$', r'$3 \pm 2\sqrt{2}$', r'$6 \pm 2\sqrt{2}$'], correct=1,
         sol=r'<strong>Given:</strong> $x^2 - 6x + 7 = 0$, so $a = 1$, $b = -6$ and $c = 7$.<br><br><strong>Find the discriminant:</strong> $(-6)^2 - 4 \cdot 1 \cdot 7 = 8$.<br><strong>Use the formula:</strong> $x = \dfrac{6 \pm \sqrt{8}}{2}$.<br><strong>Simplify:</strong> $\sqrt{8} = 2\sqrt{2}$, so $x = 3 \pm \sqrt{2}$.',
         trap=r'The formula starts with $-b$, which is $6$ here, and the denominator divides both terms of the numerator. Choice A uses $-6$ for $-b$. Choice C divides only the $6$ by $2$, and choice D does not divide by $2$ at all.'),
    dict(ess=True, type='mc', diff='Medium', fig='p5',
         stem=r'The parabola shown crosses the $x$-axis at $-2$ and at $3$, and it crosses the $y$-axis at $-6$. Which of the following is an equation of the parabola?',
         options=[r'$y = (x + 2)(x - 3)$', r'$y = (x - 2)(x + 3)$', r'$y = -(x + 2)(x - 3)$', r'$y = 2(x + 2)(x - 3)$'], correct=0,
         sol=r'<strong>Given:</strong> zeros at $-2$ and $3$, and the point $(0, -6)$.<br><br><strong>Write a factor for each zero:</strong> $y = a(x + 2)(x - 3)$.<br><strong>Use the point:</strong> $-6 = a(0 + 2)(0 - 3)$, so $-6a = -6$ and $a = 1$.<br><strong>Write the equation:</strong> $y = (x + 2)(x - 3)$.',
         trap=r'Each zero gives a factor with the opposite sign, and the $y$-intercept gives the number in front. Choice B has zeros at $2$ and $-3$. Choice C opens downward and crosses the $y$-axis at $6$. Choice D has the right zeros, but it crosses the $y$-axis at $-12$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'The height, in feet, of a ball $t$ seconds after it is thrown is given by $h = -16t^2 + 80t + 6$. What is the maximum height of the ball, in feet?',
         options=['$2.5$', '$6$', '$100$', '$106$'], correct=3,
         sol=r'<strong>Given:</strong> $h = -16t^2 + 80t + 6$.<br><br><strong>Find the time of the vertex:</strong> $t = -\dfrac{80}{2 \cdot (-16)} = 2.5$.<br><strong>Find the height at that time:</strong> $h = -16 \cdot 2.5^2 + 80 \cdot 2.5 + 6$ $= -100 + 200 + 6 = 106$.',
         trap=r'The vertex gives the time of the maximum, and substituting that time gives the height. Choice A is the time, in seconds. Choice C leaves out the $6$ at the end. Choice B is the height at the start, when $t$ is $0$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'Which of the following expressions is equivalent to $(x + 4)^2 - (x - 4)^2$?',
         options=['$0$', '$16x$', '$32$', r'$2x^2 + 32$'], correct=1,
         sol=r'<strong>Given:</strong> $(x + 4)^2 - (x - 4)^2$.<br><br><strong>Square each binomial:</strong> $(x + 4)^2 = x^2 + 8x + 16$ and $(x - 4)^2 = x^2 - 8x + 16$.<br><strong>Subtract:</strong> $x^2 + 8x + 16$ ${} - x^2 + 8x - 16 = 16x$.',
         trap=r'Each square has a middle term, and the minus sign changes every sign of the second square. Choice C squares term by term, which gives $x^2 + 16 - (x^2 - 16) = 32$. Choice D adds the two squares in place of subtracting them. Choice A treats the two squares as equal.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The length of a rectangle is $5$ inches more than its width, and the area of the rectangle is $84$ square inches. What is the perimeter of the rectangle, in inches?',
         options=['$7$', '$19$', '$38$', '$84$'], correct=2,
         sol=r'<strong>Given:</strong> a width of $w$ inches, a length of $w + 5$ inches, and an area of $84$ square inches.<br><br><strong>Write the equation:</strong> $w(w + 5) = 84$, so $w^2 + 5w - 84 = 0$.<br><strong>Factor:</strong> $(w + 12)(w - 7) = 0$, so $w = -12$ or $w = 7$. A width is positive, so $w = 7$.<br><strong>Find the perimeter:</strong> the length is $7 + 5 = 12$, and the perimeter is $2 \cdot 7 + 2 \cdot 12 = 38$.',
         trap=r'The equation gives the width, and the question asks for the perimeter. Choice A is the width. Choice B adds the width and the length once, which is half of the perimeter. Choice D is the area.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'For all values of $x$ for which it is defined, the expression $\dfrac{x^2 - 2x - 15}{x^2 - 25}$ is equivalent to which of the following?',
         options=[r'$\dfrac{3}{5}$', r'$\dfrac{x - 3}{x - 5}$', r'$\dfrac{2x + 15}{25}$', r'$\dfrac{x + 3}{x + 5}$'], correct=3,
         sol=r'<strong>Given:</strong> $\dfrac{x^2 - 2x - 15}{x^2 - 25}$.<br><br><strong>Factor the numerator:</strong> $x^2 - 2x - 15 = (x - 5)(x + 3)$.<br><strong>Factor the denominator:</strong> $x^2 - 25 = (x - 5)(x + 5)$.<br><strong>Cancel the common factor:</strong> $\dfrac{(x - 5)(x + 3)}{(x - 5)(x + 5)} = \dfrac{x + 3}{x + 5}$.',
         trap=r'Only a factor of the whole numerator and the whole denominator cancels. Choice C cancels the $x^2$ terms. Choice A also cancels the $x$ terms of the simplified fraction. Choice B has the wrong signs in both factors.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'Which of the following describes all of the solutions of $|x - 4| \gt 6$?',
         options=[r'$x \lt -2$ or $x \gt 10$', r'$-2 \lt x \lt 10$', r'$x \lt -10$ or $x \gt 2$', r'$x \gt 10$'], correct=0,
         sol=r'<strong>Given:</strong> $|x - 4| \gt 6$.<br><br><strong>Write the two cases:</strong> $x - 4 \lt -6$ or $x - 4 \gt 6$.<br><strong>Add $4$ in each case:</strong> $x \lt -2$ or $x \gt 10$.',
         trap=r'The solutions are the numbers that are more than $6$ units from $4$, on either side. Choice D keeps only one case. Choice B is the solution of $|x - 4| \lt 6$. Choice C subtracts $4$ in place of adding it.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'The line $y = 2x + 1$ and the parabola $y = x^2 - 2x - 4$ intersect at two points. What is the sum of the $y$-coordinates of the two points?',
         options=['$-11$', '$4$', '$10$', '$11$'], correct=2,
         sol=r'<strong>Given:</strong> $y = 2x + 1$ and $y = x^2 - 2x - 4$.<br><br><strong>Set the expressions equal:</strong> $x^2 - 2x - 4 = 2x + 1$, so $x^2 - 4x - 5 = 0$.<br><strong>Factor:</strong> $(x - 5)(x + 1) = 0$, so $x = 5$ or $x = -1$.<br><strong>Find each $y$ from the line:</strong> $y = 2 \cdot 5 + 1 = 11$ and $y = 2 \cdot (-1) + 1 = -1$.<br><strong>Add:</strong> $11 + (-1) = 10$.',
         trap=r'The equation gives the $x$-coordinates, and the question asks about the $y$-coordinates. Choice B is the sum of the $x$-coordinates, $5 + (-1)$. Choice D is the $y$-coordinate of one point only. Choice A multiplies the two $y$-coordinates in place of adding them.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'When the polynomial $x^3 - 2x^2 + kx + 5$ is divided by $x - 3$, the remainder is $2$. What is the value of $k$?',
         options=['$-12$', '$-4$', '$2$', '$4$'], correct=1,
         sol=r'<strong>Given:</strong> $x^3 - 2x^2 + kx + 5$, the divisor $x - 3$, and a remainder of $2$.<br><br><strong>Find the number to substitute:</strong> $x - 3$ is $0$ at $x = 3$.<br><strong>Substitute and set the result equal to the remainder:</strong> $27 - 18 + 3k + 5 = 2$.<br><strong>Solve:</strong> $3k + 14 = 2$, so $3k = -12$ and $k = -4$.',
         trap=r'The remainder is the value of the polynomial at $x = 3$, so that value is set equal to $2$. Choice A stops at $3k = -12$ and does not divide by $3$. Choice C is the remainder, not $k$. Choice D has the wrong sign.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'The equation $3x^2 + 18x + 5 = 0$ has two real solutions. What is the sum of the two solutions?',
         options=['$-18$', '$-6$', r'$\dfrac{5}{3}$', '$6$'], correct=1,
         sol=r'<strong>Given:</strong> $3x^2 + 18x + 5 = 0$.<br><br><strong>Name the coefficients:</strong> $a = 3$, $b = 18$ and $c = 5$.<br><strong>Find the sum from the coefficients:</strong> the two solutions add to $-\dfrac{b}{a}$, which is $-\dfrac{18}{3} = -6$.<br><strong>Check:</strong> the quadratic formula gives $x = \dfrac{-18 \pm \sqrt{264}}{6}$. When the two solutions are added, the square roots cancel, and the sum is $\dfrac{-36}{6} = -6$.',
         trap=r'The sum is $-\dfrac{b}{a}$, so both the negative sign and the division matter. Choice A does not divide by the leading coefficient. Choice D leaves out the negative sign. Choice C is the product of the two solutions, $\dfrac{c}{a}$.'),
]

# ───────────────────────── Tab 5: challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'One solution of the equation $x^2 + kx - 12 = 0$ is $x = 4$. What is the other solution?',
         options=['$-3$', '$-1$', '$1$', '$3$'], correct=0,
         sol=r'<strong>Given:</strong> $x^2 + kx - 12 = 0$, and the solution $x = 4$.<br><br><strong>Step 1: find $k$.</strong> Substituting $x = 4$ gives $16 + 4k - 12 = 0$, so $4k = -4$ and $k = -1$.<br><strong>Step 2: factor.</strong> $x^2 - x - 12 = (x - 4)(x + 3)$.<br><strong>Step 3: read the other solution.</strong> $x + 3 = 0$ gives $x = -3$.',
         trap=r'A known solution gives the missing coefficient, and then the equation can be factored. Choice B is the value of $k$. Choice D has the wrong sign, and choice C is the opposite of $k$. As a check, the product of the two solutions, $4 \cdot (-3)$, is the constant term, $-12$.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'For which values of $k$ does the equation $x^2 + 6x + k = 0$ have two different real solutions?',
         options=[r'$k = 9$', r'$k \gt 9$', r'$k \lt 36$', r'$k \lt 9$'], correct=3,
         sol=r'<strong>Given:</strong> $x^2 + 6x + k = 0$, with two different real solutions.<br><br><strong>Step 1: write the discriminant.</strong> $6^2 - 4 \cdot 1 \cdot k = 36 - 4k$.<br><strong>Step 2: make it positive.</strong> $36 - 4k \gt 0$, so $4k \lt 36$.<br><strong>Step 3: solve.</strong> $k \lt 9$.',
         trap=r'Two different real solutions need a positive discriminant. Choice A makes the discriminant $0$, which gives one solution. Choice B makes it negative. Choice C stops at $4k \lt 36$ and does not divide by $4$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'An object is launched upward from a platform. Its height, in feet, $t$ seconds after the launch is $h = -16t^2 + 32t + 48$. After how many seconds does the object reach the ground?',
         options=['$1$', '$3$', '$48$', '$64$'], correct=1,
         sol=r'<strong>Given:</strong> $h = -16t^2 + 32t + 48$. On the ground, $h = 0$.<br><br><strong>Step 1: set the height to zero.</strong> $-16t^2 + 32t + 48 = 0$.<br><strong>Step 2: divide by $-16$.</strong> $t^2 - 2t - 3 = 0$.<br><strong>Step 3: factor.</strong> $(t - 3)(t + 1) = 0$, so $t = 3$ or $t = -1$.<br><strong>Step 4: choose the time that fits.</strong> Time after the launch is positive, so $t = 3$.',
         trap=r'The ground is a height of $0$, so the question asks for a zero and not for the vertex. Choice A is the time of the maximum height. Choice D is the maximum height, $-16 + 32 + 48 = 64$. Choice C is the height of the platform.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'A theater sells $200$ tickets to a show when the price is $\$10$ a ticket. For each $\$1$ added to the price, the theater sells $10$ fewer tickets. Which ticket price, in dollars, gives the greatest revenue?',
         options=['$5$', '$10$', '$15$', '$20$'], correct=2,
         sol=r'<strong>Given:</strong> $200$ tickets at $\$10$, and $10$ fewer tickets for each $\$1$ added.<br><br><strong>Step 1: write the revenue.</strong> After $x$ increases of $\$1$, the price is $10 + x$ dollars and $200 - 10x$ tickets are sold, so the revenue is $(10 + x)(200 - 10x)$ dollars.<br><strong>Step 2: find the zeros.</strong> $10 + x = 0$ gives $x = -10$, and $200 - 10x = 0$ gives $x = 20$.<br><strong>Step 3: find the vertex.</strong> It is halfway between the zeros, at $x = \dfrac{-10 + 20}{2} = 5$.<br><strong>Step 4: find the price.</strong> $10 + 5 = 15$ dollars.',
         trap=r'The revenue is a price times a number of tickets, and its greatest value is at the vertex. Choice A is the increase, not the price. Choice B is the price now. Choice D is the value of $x$ at which no tickets are sold.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'What are all of the solutions of the equation $\dfrac{x}{x - 3} + \dfrac{1}{x} = \dfrac{9}{x(x - 3)}$?',
         options=[r'$-4$ only', r'$3$ only', r'$-4$ and $3$', r'$-3$ and $4$'], correct=0,
         sol=r'<strong>Given:</strong> $\dfrac{x}{x - 3} + \dfrac{1}{x} = \dfrac{9}{x(x - 3)}$.<br><br><strong>Step 1: multiply both sides by $x(x - 3)$.</strong> $x^2 + (x - 3) = 9$.<br><strong>Step 2: get zero on one side.</strong> $x^2 + x - 12 = 0$.<br><strong>Step 3: factor.</strong> $(x + 4)(x - 3) = 0$, so $x = -4$ or $x = 3$.<br><strong>Step 4: check the denominators.</strong> At $x = 3$, the denominator $x - 3$ is $0$, so $3$ is not a solution. The only solution is $x = -4$.',
         trap=r'A value that makes a denominator $0$ cannot be a solution of the original equation. Choice C keeps both values from the factoring. Choice B keeps the value that is not allowed. Choice D has the signs of both values reversed.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'How many integers satisfy the inequality $|2x - 3| \lt 9$?',
         options=['$7$', '$8$', '$9$', '$10$'], correct=1,
         sol=r'<strong>Given:</strong> $|2x - 3| \lt 9$.<br><br><strong>Step 1: write it without the bars.</strong> $-9 \lt 2x - 3 \lt 9$.<br><strong>Step 2: add $3$ to all three parts.</strong> $-6 \lt 2x \lt 12$.<br><strong>Step 3: divide by $2$.</strong> $-3 \lt x \lt 6$.<br><strong>Step 4: count the integers.</strong> They are $-2$, $-1$, $0$, $1$, $2$, $3$, $4$ and $5$, which is $8$ integers.',
         trap=r'The ends, $-3$ and $6$, are not included, because the inequality is strict. Choice D counts both ends. Choice C subtracts the ends, $6 - (-3) = 9$, which is the length of the interval. Choice A leaves out $0$.'),
]

# ───────────────────────── Tab 6: exit ticket ─────────────────────────
EXIT = [
    dict(q=r'Which of the following expressions is equivalent to $(x - 7)(x + 2)$?',
         opts=[r'$x^2 - 14$', r'$x^2 - 9x - 14$', r'$x^2 - 5x - 14$', r'$x^2 + 5x - 14$'], correct=2,
         exp=r'$(x - 7)(x + 2) = x^2 + 2x - 7x - 14$, which is $x^2 - 5x - 14$. The first choice leaves out the two middle products, the second subtracts both of them, and the last has the sign of the middle term reversed.'),
    dict(q=r'What are the solutions of the equation $x^2 + 14x + 48 = 0$?',
         opts=[r'$-8$ and $-6$', r'$-8$ and $6$', r'$-6$ and $8$', r'$6$ and $8$'], correct=0,
         exp=r'$(x + 6)(x + 8) = 0$, so $x = -6$ or $x = -8$. The factor $(x + 6)$ is $0$ at $-6$, so both solutions are negative. The other choices change the sign of one solution or of both.'),
    dict(q=r'What is the greatest value of $y = -x^2 + 6x + 4$?',
         opts=['$3$', '$13$', '$22$', '$31$'], correct=1,
         exp=r'The vertex is at $x = -\dfrac{6}{2 \cdot (-1)} = 3$, where $y = -3^2 + 6 \cdot 3 + 4 = 13$. The value $3$ is where the maximum happens, not the maximum. The value $22$ leaves out the $-9$, and $31$ adds $9$ in place of subtracting it.'),
]
# ───────────────────────── Figures ─────────────────────────
# Every graph is a coordinate plane drawn by the shell's geometry-figure renderer, in the units of the plane itself:
# a point of the question at (4, 5) is drawn at (4, 5). Grid lines sit at the whole numbers. A number line is drawn the same way.
def num(v):
    """A number as a figure label, with a real minus sign."""
    return ('%g' % v).replace('-', '−')


def coords(p):
    return '(%s, %s)' % (num(p[0]), num(p[1]))


def named(name, p):
    """A point label such as A(1, 1): the letter in italics, the coordinates upright."""
    return '<tspan font-style="italic">%s</tspan>%s' % (name, coords(p))


def r4(v):
    return round(v, 4)


def plane(xr, yr, u=24, step=2, skipx=(), skipy=(), note=None):
    """A coordinate plane from xr[0] to xr[1] across and yr[0] to yr[1] up, at u pixels for each unit: grid lines at the
    whole numbers, the two axes with arrowheads, and a number at every `step` units along each axis."""
    x0, x1 = xr; y0, y1 = yr
    m = 18.0 / u                                               # 18 pixels of margin around the grid
    f = dict(box=[r4(x0 - m), r4(y0 - m), r4(x1 + m), r4(y1 + m)], w=int(round((x1 - x0) * u + 36)), h=int(round((y1 - y0) * u + 36)) + (22 if note else 0), pad=0,
             polys=[], circles=[], segs=[], rights=[], ticks=[], sides=[], dots=[], pts=[], texts=[], grid=dict(x=[x0, x1], y=[y0, y1], u=u))
    if note:
        f['note'] = note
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
            f['texts'].append(dict(at=[i, 0], t=num(i), cls='note', dy=13))
    for j in range(y0, y1 + 1):
        if j and j % step == 0 and j not in skipy:
            f['texts'].append(dict(at=[0, j], t=num(j), cls='note', anc='end', dx=-6))
    return f


def P(p):
    return [p[0], p[1]]


def dot(f, p, t=None, direction=90, d=16, **kw):
    """A point, with an optional label beside it."""
    f['dots'].append(P(p))
    if t:
        f['pts'].append(dict(p=P(p), t=t, dir=direction, d=d, cls=None if len(t) == 1 else 'g', **kw))
        if f['pts'][-1]['cls'] is None:
            del f['pts'][-1]['cls']


def seg(a, b, cls=None):
    d = dict(a=P(a), b=P(b))
    if cls:
        d['cls'] = cls
    return d


def side(a, b, t, off=13, **kw):
    """A label beside the segment a-b; a positive offset puts it on the left of the direction a to b."""
    d = dict(a=P(a), b=P(b), t=t, off=off)
    d.update(kw)
    return d


def curve(points, cls=None):
    """A curve, drawn as short straight pieces."""
    return [seg(points[i], points[i + 1], cls) for i in range(len(points) - 1)]


def parabola_pts(a, h, k, top=None, bottom=None, n=48):
    """Points of y = a(x - h)^2 + k from one edge of the grid to the other: up to y = top when it opens upward, down to y = bottom when it opens downward."""
    half = math.sqrt(((top if a > 0 else bottom) - k) / a)
    return [[r4(h - half + 2 * half * i / n), r4(a * (half * (2.0 * i / n - 1)) ** 2 + k)] for i in range(n + 1)]


def factored_pts(a, r, s, top=None, bottom=None, n=48):
    """Points of y = a(x - r)(x - s), from its zeros: the vertex is halfway between them."""
    h = (r + s) / 2.0
    return parabola_pts(a, h, a * (h - r) * (h - s), top=top, bottom=bottom, n=n)


def numline(lo, hi, u=22, tall=()):
    """A number line from lo to hi at u pixels for each unit: a mark and a number at every whole number, and an arrowhead at each end.
    The numbers listed in `tall` get a taller mark."""
    m = 18.0 / u
    below, above = 30.0 / u, 30.0 / u
    f = dict(box=[r4(lo - m), r4(-below), r4(hi + m), r4(above)], w=int(round((hi - lo) * u + 36)), h=60, pad=0,
             polys=[], circles=[], segs=[], rights=[], ticks=[], sides=[], dots=[], pts=[], texts=[], line=dict(x=[lo, hi], u=u))
    e, t = 9.0 / u, 5.0 / u
    f['polys'] += [dict(pts=[[r4(hi + e + t), 0], [r4(hi + e - t), r4(0.7 * t)], [r4(hi + e - t), r4(-0.7 * t)]], cls='tip'),
                   dict(pts=[[r4(lo - e - t), 0], [r4(lo - e + t), r4(0.7 * t)], [r4(lo - e + t), r4(-0.7 * t)]], cls='tip')]
    k = 4.0 / u                                                # a mark reaches 4 pixels above and below the line
    for i in range(lo, hi + 1):
        f['segs'].append(dict(a=[i, r4(-k)], b=[i, r4(3 * k if i in tall else k)], cls='ax'))
        f['texts'].append(dict(at=[i, 0], t=num(i), cls='note', dy=17))
    return f


def shade_line(f, a, b, open_a, open_b):
    """The part of a number line from a to b: a thick segment, with an open circle at an end that is left out and a filled circle at an end that is included.
    The line itself is drawn in pieces, so that nothing crosses the inside of an open circle."""
    lo, hi = f['line']['x']; u = f['line']['u']
    e, rr = 9.0 / u, 4.0 / u                                   # an open circle has a radius of 4 pixels
    cuts = [r4(lo - e)]
    for p, is_open in ((a, open_a), (b, open_b)):
        if is_open:
            f['circles'].append(dict(c=[p, 0], r=r4(rr)))
            cuts += [r4(p - rr), r4(p + rr)]
            f['segs'] = [g for g in f['segs'] if not (g['a'][0] == p and g['b'][0] == p)]      # no mark inside an open circle
        else:                                                  # a filled circle with a radius of 5 pixels, drawn as a polygon with 20 sides
            f['polys'].append(dict(pts=[[r4(p + 5.0 / u * math.cos(2 * math.pi * i / 20)), r4(5.0 / u * math.sin(2 * math.pi * i / 20))] for i in range(20)], cls='end'))
    cuts.append(r4(hi + e))
    for i in range(0, len(cuts), 2):
        f['segs'].append(dict(a=[cuts[i], 0], b=[cuts[i + 1], 0], cls='ax'))
    f['segs'].append(dict(a=[r4(a + rr) if open_a else a, 0], b=[r4(b - rr) if open_b else b, 0], cls='sol'))


FIGS = {}

# Rule 5: a parabola and its two zeros
a_, r_, s_ = ZEROS['a'], ZEROS['r'], ZEROS['s']
f = plane((-4, 6), (-5, 4), u=24, skipx=(r_, s_), skipy=(-4,))
f['segs'] += curve(factored_pts(a_, r_, s_, top=4))
dot(f, (r_, 0), num(r_), 45, 15); dot(f, (s_, 0), num(s_), 135, 15)
f['alt'] = 'a coordinate grid with a parabola that opens upward; it crosses the x-axis at −2 and at 4, and its lowest point is at (1, −4.5)'
FIGS['r_zeros'] = f

# Rule 6: a parabola and its lowest point
a_, b_, c_ = MINQ['a'], MINQ['b'], MINQ['c']
h_ = -b_ / (2.0 * a_); k_ = a_ * h_ * h_ + b_ * h_ + c_
f = plane((-1, 9), (-1, 10), u=22)
f['segs'] += curve(parabola_pts(a_, h_, k_, top=10))
dot(f, (h_, k_), coords((h_, k_)), 270, 16)
f['alt'] = 'a coordinate grid with a parabola that opens upward; its lowest point is the vertex, at (4, 3)'
FIGS['r_min'] = f

# Rule 8: the numbers within 5 units of 2
c_, d_ = ABSV['c'], ABSV['d']
f = numline(-4, 8, u=22, tall=(c_,))
shade_line(f, c_ - d_, c_ + d_, True, True)
f['sides'] += [side((c_ - d_, 0), (c_, 0), num(d_), off=17), side((c_, 0), (c_ + d_, 0), num(d_), off=17)]
f['alt'] = ('a number line from −4 to 8 with open circles at −3 and at 7 and a thick segment between them; '
            'a taller mark at 2 divides the segment into two parts, and each part is labeled 5')
FIGS['r_abs'] = f

# step 5: a parabola to write in factored form
a_, r_, s_ = S5['a'], S5['r'], S5['s']
f = plane((-6, 4), (-4, 5), u=24, skipx=(r_, s_), skipy=(4,))
f['segs'] += curve(factored_pts(a_, r_, s_, bottom=-4))
dot(f, (r_, 0), num(r_), 315, 16); dot(f, (s_, 0), num(s_), 225, 16); dot(f, (0, a_ * r_ * s_), num(a_ * r_ * s_), 45, 15)
f['alt'] = 'a coordinate grid with a parabola that opens downward; it crosses the x-axis at −4 and at 2, and it crosses the y-axis at 4'
FIGS['s5'] = f

# step 8: the solutions of an inequality
f = numline(-4, 7, u=24)
shade_line(f, S8['lo'], S8['hi'], False, False)
f['alt'] = 'a number line from −4 to 7 with filled circles at −2 and at 5 and a thick segment between them'
FIGS['s8'] = f

# skill D2: a parabola and its two crossings
a_, r_, s_ = FD2['a'], FD2['r'], FD2['s']
f = plane((-4, 8), (-5, 4), u=22, skipx=(r_, s_), skipy=(-2,))
f['segs'] += curve(factored_pts(a_, r_, s_, top=4))
dot(f, (r_, 0), num(r_), 45, 15); dot(f, (s_, 0), num(s_), 135, 15)
f['alt'] = 'a coordinate grid with a parabola that opens upward; it crosses the x-axis at −2 and at 6'
FIGS['f_d2'] = f

# practice 5: a parabola to match with its equation
a_, r_, s_ = P5['a'], P5['r'], P5['s']
f = plane((-4, 5), (-7, 5), u=22, skipx=(r_,), skipy=(-6, -4))
f['segs'] += curve(factored_pts(a_, r_, s_, top=5))
dot(f, (r_, 0), num(r_), 45, 15); dot(f, (s_, 0), num(s_), 135, 15); dot(f, (0, a_ * r_ * s_), num(a_ * r_ * s_), 225, 16)
f['alt'] = 'a coordinate grid with a parabola that opens upward; it crosses the x-axis at −2 and at 3, and it crosses the y-axis at −6'
FIGS['p5'] = f

# Rule 9: a line that crosses a parabola at two points; the crossings are found here from the two equations
a_, b_, c_, lm_, lk_ = MEET['a'], MEET['b'], MEET['c'], MEET['m'], MEET['k']
h_ = -b_ / (2.0 * a_); k_ = a_ * h_ * h_ + b_ * h_ + c_
root_ = math.sqrt((b_ - lm_) ** 2 - 4 * a_ * (c_ - lk_))
x1_, x2_ = (-(b_ - lm_) - root_) / (2 * a_), (-(b_ - lm_) + root_) / (2 * a_)
f = plane((-4, 6), (-3, 8), u=22, skipx=(-4, 2), skipy=(2,))
f['segs'] += curve(parabola_pts(a_, h_, k_, top=8))
f['segs'].append(seg((-4, lm_ * -4 + lk_), (5, lm_ * 5 + lk_), 'ln2'))
dot(f, (x1_, lm_ * x1_ + lk_), coords((x1_, lm_ * x1_ + lk_)), 170, 34); dot(f, (x2_, lm_ * x2_ + lk_), coords((x2_, lm_ * x2_ + lk_)), 335, 30)
f['alt'] = 'a coordinate grid with a parabola that opens upward and a line that rises from left to right; the line crosses the parabola at (−1, 2) and at (4, 7)'
FIGS['r_meet'] = f
del f

# extra cases for the browser test of the typed-answer grader
TEST = dict(grader=[
    ('-30', ['-30'], True), ('−30', ['-30'], True), ('-30.0', ['-30'], True), ('30', ['-30'], False), ('-15', ['-30'], False),
    ('-14', ['-14'], True), ('14', ['-14'], False), ('0', ['0'], True), ('2', ['0'], False),
], not_accepted=[('f0_1', '30'), ('f1_3', '2.5'), ('f2_1', '2'), ('f3_3', '400'), ('f4_3', '-7')])
# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for quadratics and polynomials',
    chip='QUADRATICS, POLYNOMIALS',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>a quadratic can be written in more than one form, and each form shows something different.</strong> '
               r'The factored form shows the zeros, the standard form gives the numbers for the quadratic formula, and the vertex shows the greatest or least value. '
               r'Multiplying and factoring move a quadratic from one form to another. '
               r'Each question asks you to choose the form that shows what is asked, and the signs are the detail to check.</p>'),
    note3='There is no time limit here. Write each step on paper, and multiply a factoring back out to check it. '
          'One question is multiple choice, because its answer is an expression.',
    ask='Before you compute, decide which form of the quadratic shows what the question asks for: factors for zeros, the formula for solutions that do not factor, '
        'the vertex for a greatest or least value. Then check each sign.',
    calc='These questions can be worked by hand. Graphing a quadratic in the calculator is one way to check its zeros or its vertex.',
    second_ideas='a known solution that gives a coefficient, a discriminant that must be positive, a height of zero, a price that changes how many are sold, '
                 'a value that a denominator rules out, a count of integers',
    shape='Before I solve a quadratic equation, I ______.',
    next_time='a quadratic shows up',
    links=[
        'For more practice with parabolas and quadratic equations, see ' + link('test-prep/sat/SAT-Math-2-Quadratics.html', 'SAT Math: Quadratics'),
        'For linear equations, systems and function notation, see ' + link('test-prep/act/ACT-Math-Algebra-and-Functions.html', 'ACT Math: Algebra and Functions')
        + '. For complex solutions of a quadratic, see ' + link('test-prep/act/ACT-Math-Complex-Numbers-Matrices-and-Vectors.html', 'ACT Math: Complex Numbers, Matrices and Vectors'),
    ],
    # the last rule of each keeps two stacked fractions on neighbouring lines from touching (a margin below a formula would lift it off the line of text)
    page_css='\n.fig .grid { fill: #DDD3BC; stroke: none; }\n.fig .tip { fill: #2D2D2D; stroke: none; }\n.fig .sol { stroke: #21442B; stroke-width: 4; fill: none; }\n.fig .end { fill: #21442B; stroke: none; }\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }',
    report_css='.fig .grid{fill:#DDD3BC;stroke:none}.fig .tip{fill:#2D2D2D;stroke:none}.fig .sol{stroke:#21442B;stroke-width:4;fill:none}.fig .end{fill:#21442B;stroke:none}mjx-container[jax="SVG"] > svg{margin-top:4px}',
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


NUMBER_WORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine', 10: 'ten', 11: 'eleven', 12: 'twelve', 13: 'thirteen', 14: 'fourteen'}


def count_words(n, one, many):
    return '%s %s' % (NUMBER_WORDS[n], one if n == 1 else many)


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
    sub(r'<p>Ten SAT-style questions in the two digital-test formats:.*?</p>',
        nw('<p>' + NUMBER_WORDS[len(GAUNTLET)].capitalize() + ' ACT-style questions, each with four answer choices. They move from easier questions to medium-hard at the end'
           + (', and ' + ' and '.join(parts) if parts else '') + '. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
           + PAGE['ask'] + ' '
           'A calculator is permitted on the ACT Math test, so the Desmos button is available here. ' + PAGE['calc'] + ' '
           'Once you feel comfortable, turn on the timer and aim for a steady pace of about one minute per question.</p>'))
    swap("var dirs = { mc: 'Select one answer choice.'", "var dirs = { mc: 'Choose the best answer.'")
    swap('/* ================= Gauntlet (digital SAT formats) ================= */', '/* ================= Practice set (ACT format: all multiple choice) ================= */')
    swap('/* SAT-style tolerance: a decimal truncated or rounded to 3 places counts */', '/* tolerance: a decimal truncated or rounded to 3 places counts */')

    # tab 5
    sub(r'<p>These eight questions build on the practice set,.*?</p>',
        nw('<p>These ' + NUMBER_WORDS[len(CHALLENGE)] + ' questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter in the later part of the ACT Math test. '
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
