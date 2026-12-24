#!/usr/bin/env python3
"""Builds ACT-Math-Coordinate-Geometry-and-Conics.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_coordinate_geometry_conics.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_polygons_circles_solids.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_coordinate_geometry_conics.py imports this file and recomputes the answer key and the figures.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - every figure is a coordinate plane drawn by the shell's geometry-figure renderer: grid lines at the whole numbers,
    the two axes, and points, segments, lines, shaded regions, circles, parabolas and ellipses placed at the coordinates
    that the question uses,
    so a figure and the numbers in its question cannot drift apart;
  - a parabola or an ellipse is drawn as many short straight pieces computed from its equation.
  - a line is drawn from one edge of the grid to another, and a shaded region has its corners where the lines meet.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Coordinate Geometry and Conics'
KEY = 'act-coordinate-geometry-conics-sheet:rule'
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
# Each figure is a coordinate plane drawn from these numbers, and the text of its question uses the same numbers.
DIST = dict(a=(1, 1), b=(4, 5))                               # Rule 1: two points and the right triangle between them
MID = dict(a=(-2, 1), b=(6, 5))                               # Rule 2: a segment and its midpoint
CIRC = dict(c=(2, 1), r=3)                                    # Rule 3: a circle
REFL = dict(p=(3, 2))                                         # Rule 4: a point and its reflections across the two axes
PARAB = dict(a=1, h=2, k=-1)                                  # Rule 5: the parabola y = (x - 2)^2 - 1
ELL = dict(c=(0, 0), a=5, b=3)                                # Rule 7: an ellipse that reaches 5 across and 3 up
ROT = dict(p=(4, 1))                                          # Rule 8: a point turned 90 and 180 degrees about the origin
LINES = dict(xi=8, yi=4)                                      # Rule 9: the line x + 2y = 8, which crosses the axes at (8, 0) and (0, 4)
S1 = dict(a=(-3, -2), b=(12, 6))                              # step 1: a library and a school on a map
S4 = dict(tri=[(1, 2), (4, 2), (4, 6)], down=3)               # step 4: a triangle to reflect and translate
S8 = dict(a=(2, 1), b=(5, 3))                                 # step 8: a segment to rotate
S9 = dict(m1=1, b1=1, m2=-2, b2=10)                           # step 9: the lines y = x + 1 and y = -2x + 10
FB4 = dict(c=(-1, 2), r=4)                                    # skill B4: a circle to read from the grid
P5 = dict(a=1, h=-1, k=-4)                                    # practice 5: the parabola y = (x + 1)^2 - 4
C2 = dict(c=(5, -3))                                          # challenge 2: a circle that touches the x-axis
C3 = dict(a=(1, 2), b=(7, 2), c=(7, 10))                      # challenge 3: three corners of a rectangle

# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Circles, parabolas and ellipses in the coordinate plane are part of the Geometry reporting category, which ACT lists at $17$ to $20$ percent of the scored math questions. '
    r'The description that ACT publishes for that category names solving for missing values in triangles, circles and other figures, including with equations of conic sections. '
    r'This sheet covers five skills that questions in the coordinate plane often use: the distance between two points, the midpoint of a segment, the equation of a circle, '
    r'translations and reflections of points, and parabolas. Four less common skills complete the list: completing the square for a circle, ellipses, rotations of points, and the area that lines enclose. '
    r'In the figures on this sheet, each square of the grid is one unit. '
    r'As you practice, start by identifying the question type. Then decide which rule connects what is given to what is asked, '
    r'and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Distance between two points',
           r'The segment between two points is the hypotenuse of a right triangle. One leg is the change in $x$ and the other leg is the change in $y$, '
           r'so the distance comes from the Pythagorean theorem.',
           '<div class="fbox">\n'
           + frow('formula', r'$d = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$')
           + frow('the legs', r'the horizontal leg is the difference of the $x$-coordinates, and the vertical leg is the difference of the $y$-coordinates')
           + frow('on one line', r'when two points share an $x$-coordinate or a $y$-coordinate, the distance is the difference of the other coordinates')
           + frow('from the origin', r'the distance from $(0, 0)$ to $(x, y)$ is $\sqrt{x^2 + y^2}$')
           + frow('order', 'subtract in either order. Each difference is squared, so its sign does not matter')
           + '</div>\n'
           + figslot('r_dist')
           + ex('A', r'The figure above shows $A(1, 1)$ and $B(4, 5)$. The legs of the right triangle are $4 - 1 = 3$ and $5 - 1 = 4$, so $AB = \sqrt{3^2 + 4^2} = \sqrt{25} = 5$.')
           + ex('B', r'The points $(-2, 3)$ and $(4, -5)$ are $4 - (-2) = 6$ apart horizontally and $3 - (-5) = 8$ apart vertically, so the distance between them is $\sqrt{6^2 + 8^2} = \sqrt{100} = 10$.')
           + ex('C', r'The points $(2, -1)$ and $(2, 6)$ have the same $x$-coordinate, so the distance between them is $6 - (-1) = 7$.')
           + ex('D', r'The distance from the origin to $(5, 12)$ is $\sqrt{5^2 + 12^2} = \sqrt{169} = 13$.')
           + ex('E', r'The distance between $(-1, 2)$ and $(1, 6)$ is $\sqrt{2^2 + 4^2} = \sqrt{20}$, which simplifies to $2\sqrt{5}$ and is about $4.47$.')
           + ex('F', r'The distance between $(1, 2)$ and $(7, k)$ is $10$, and $k$ is greater than $2$. Then $6^2 + (k - 2)^2 = 10^2$, so $(k - 2)^2 = 64$. That gives $k - 2 = 8$ and $k = 10$.')
           + note(r'Sketch the right triangle when you are unsure. Its legs run along the grid lines, and the distance is its hypotenuse.'))
    + rule(2, 'Midpoint of a segment',
           r'The midpoint of a segment is halfway between its endpoints. Its $x$-coordinate is the average of the two $x$-coordinates, '
           r'and its $y$-coordinate is the average of the two $y$-coordinates.',
           '<div class="fbox">\n'
           + frow('formula', r'$M = \left(\dfrac{x_1 + x_2}{2}, \dfrac{y_1 + y_2}{2}\right)$')
           + frow('missing endpoint', 'the step from one endpoint to the midpoint is the same as the step from the midpoint to the other endpoint')
           + frow('diameter', 'the center of a circle is the midpoint of each of its diameters')
           + frow('number line', r'the point halfway between $a$ and $b$ on a number line is $\dfrac{a + b}{2}$')
           + '</div>\n'
           + figslot('r_mid')
           + ex('A', r'The figure above shows $A(-2, 1)$ and $B(6, 5)$. The midpoint of $\overline{AB}$ is $\left(\dfrac{-2 + 6}{2}, \dfrac{1 + 5}{2}\right) = (2, 3)$.')
           + ex('B', r'The midpoint of $(3, -4)$ and $(8, 2)$ is $\left(\dfrac{3 + 8}{2}, \dfrac{-4 + 2}{2}\right) = (5.5, -1)$. A coordinate of a midpoint does not have to be a whole number.')
           + ex('C', r'The point $M(4, 1)$ is the midpoint of $\overline{AB}$, and $A$ is $(1, 5)$. From $A$ to $M$, the $x$-coordinate goes up by $3$ and the $y$-coordinate goes down by $4$. '
                     r'The same step from $M$ ends at $B$: $(4 + 3, 1 - 4) = (7, -3)$.')
           + ex('D', r'A diameter of a circle has endpoints $(-3, 2)$ and $(5, 8)$. The center of the circle is the midpoint, $\left(\dfrac{-3 + 5}{2}, \dfrac{2 + 8}{2}\right) = (1, 5)$.')
           + ex('E', r'On a number line, the point halfway between $-7$ and $3$ is $\dfrac{-7 + 3}{2} = -2$.')
           + ex('F', r'The segment from $(0, 0)$ to $(16, 30)$ has a length of $\sqrt{16^2 + 30^2} = \sqrt{1{,}156} = 34$. Its midpoint, $(8, 15)$, is $\sqrt{8^2 + 15^2} = \sqrt{289} = 17$ from each endpoint, which is half of the length.')
           + note(r'A midpoint adds the coordinates and halves the sums. A distance subtracts the coordinates, squares the differences and adds. Keep the two formulas apart.'))
    + rule(3, 'Equation of a circle',
           r'A circle is the set of points that are one fixed distance, the radius, from its center. '
           r'Writing that distance with the distance formula gives the equation of the circle.',
           '<div class="fbox">\n'
           + frow('standard form', r'$(x - h)^2 + (y - k)^2 = r^2$, with center $(h, k)$ and radius $r$')
           + frow('center at the origin', r'$x^2 + y^2 = r^2$')
           + frow('signs', r'the equation subtracts each coordinate of the center, so $(x + 3)^2$ means that the $x$-coordinate of the center is $-3$')
           + frow('the right side', r'the number on the right is $r^2$. Take its square root to get the radius')
           + frow('points', r'a point is on the circle when its coordinates make the equation true. It is inside the circle when the left side comes out less than $r^2$')
           + '</div>\n'
           + figslot('r_circle')
           + ex('A', r'The circle in the figure above has its center at $(2, 1)$ and a radius of $3$. Its equation is $(x - 2)^2 + (y - 1)^2 = 9$.')
           + ex('B', r'The circle $(x + 4)^2 + (y - 3)^2 = 25$ has its center at $(-4, 3)$ and a radius of $\sqrt{25} = 5$.')
           + ex('C', r'A circle with its center at $(0, -2)$ and a radius of $6$ has the equation $x^2 + (y + 2)^2 = 36$.')
           + ex('D', r'A circle has its center at $(-3, 1)$ and passes through $(5, 16)$. Its radius is the distance between those points, $\sqrt{8^2 + 15^2} = \sqrt{289} = 17$, so its equation is $(x + 3)^2 + (y - 1)^2 = 289$.')
           + ex('E', r'The point $(5, 3)$ is on the circle $x^2 + y^2 = 34$, because $5^2 + 3^2 = 34$. The point $(4, 4)$ is inside the circle, because $4^2 + 4^2 = 32$, which is less than $34$.')
           + ex('F', r'A diameter of a circle has endpoints $(-1, 2)$ and $(5, 10)$. The center is the midpoint, $(2, 6)$. The diameter is $\sqrt{6^2 + 8^2} = 10$ long, so the radius is $5$ and the equation is $(x - 2)^2 + (y - 6)^2 = 25$.')
           + note(r'The equation is the distance formula with both sides squared: every point $(x, y)$ on the circle is a distance of $r$ from $(h, k)$.'))
    + rule(4, 'Translations and reflections of points',
           r'A translation slides a point, and every point of a figure moves the same distance in the same direction. '
           r'A reflection flips a point across a line, to the same distance on the other side of the line.',
           '<div class="fbox">\n'
           + frow('translation', r'moving $a$ units right and $b$ units up sends $(x, y)$ to $(x + a, y + b)$. Moving left or down subtracts')
           + frow('across the x-axis', r'$(x, y)$ goes to $(x, -y)$')
           + frow('across the y-axis', r'$(x, y)$ goes to $(-x, y)$')
           + frow('trading places', r'a reflection across the line $y = x$ makes the coordinates trade places, so $(x, y)$ goes to $(y, x)$')
           + frow('across another line', 'for a vertical or horizontal line, count the distance from the point to the line, then go the same distance past the line')
           + frow('what stays the same', 'a translation or a reflection does not change lengths or angles, so a figure keeps its size and shape')
           + '</div>\n'
           + figslot('r_refl')
           + ex('A', r'The point $(2, -5)$ is translated $4$ units left and $7$ units up. Its image is $(2 - 4, -5 + 7) = (-2, 2)$.')
           + ex('B', r'In the figure above, $P(3, 2)$ is reflected across the $x$-axis to $(3, -2)$ and across the $y$-axis to $(-3, 2)$.')
           + ex('C', r'The point $(4, -1)$ is reflected across the line $y = x$. The coordinates trade places, so its image is $(-1, 4)$.')
           + ex('D', r'The point $(5, 2)$ is reflected across the vertical line $x = 1$. The point is $5 - 1 = 4$ units to the right of the line, so its image is $4$ units to the left of the line, at $(-3, 2)$.')
           + ex('E', r'A translation sends $(1, 4)$ to $(6, 2)$, so it moves each point $5$ units right and $2$ units down. It sends $(-3, 0)$ to $(-3 + 5, 0 - 2) = (2, -2)$.')
           + ex('F', r'The point $(-2, 6)$ is reflected across the horizontal line $y = 1$. The point is $6 - 1 = 5$ units above the line, so its image is $5$ units below the line, at $(-2, -4)$.')
           + note(r'A reflection across the $x$-axis moves a point straight up or down, so it changes $y$. A reflection across the $y$-axis moves a point left or right, so it changes $x$.'))
    + rule(5, 'Parabolas in the plane',
           r'The graph of a quadratic equation is a parabola. Its turning point is the vertex, and the parabola is symmetric about the vertical line through the vertex.',
           '<div class="fbox">\n'
           + frow('vertex form', r'$y = a(x - h)^2 + k$ has its vertex at $(h, k)$')
           + frow('direction', r'when $a$ is positive, the parabola opens upward and the vertex is its lowest point. When $a$ is negative, it opens downward and the vertex is its highest point')
           + frow('axis of symmetry', r'the vertical line $x = h$, which passes through the vertex')
           + frow('standard form', r'$y = ax^2 + bx + c$ has its vertex where $x = -\dfrac{b}{2a}$')
           + frow('symmetry', r'two points of a parabola at the same height are the same distance from the axis of symmetry, so the axis is halfway between the two $x$-intercepts')
           + frow('y-intercept', r'the value of $y$ when $x$ is $0$')
           + '</div>\n'
           + figslot('r_parab')
           + ex('A', r'The parabola in the figure above is $y = (x - 2)^2 - 1$. Its vertex is $(2, -1)$, it opens upward, and its axis of symmetry is the line $x = 2$.')
           + ex('B', r'The parabola $y = -2(x + 1)^2 + 8$ has its vertex at $(-1, 8)$. It opens downward, so $8$ is the greatest value of $y$.')
           + ex('C', r'For $y = x^2 - 6x + 5$, the vertex is where $x = -\dfrac{-6}{2 \cdot 1} = 3$. Then $y = 3^2 - 6 \cdot 3 + 5 = -4$, so the vertex is $(3, -4)$.')
           + ex('D', r'A parabola crosses the $x$-axis at $1$ and at $7$. Its axis of symmetry is halfway between them, at $x = \dfrac{1 + 7}{2} = 4$.')
           + ex('E', r'The parabola $y = (x - 3)^2 + 2$ crosses the $y$-axis where $x$ is $0$. There, $y = (0 - 3)^2 + 2 = 11$, so the $y$-intercept is $(0, 11)$.')
           + ex('F', r'A parabola has its vertex at $(1, -4)$ and passes through $(3, 0)$. In $y = a(x - 1)^2 - 4$, the point gives $0 = a(3 - 1)^2 - 4$, so $4a = 4$ and $a = 1$. The equation is $y = (x - 1)^2 - 4$.')
           + note(r'The number inside the parentheses changes sign when you read the vertex, the same way it does for the center of a circle. The number added at the end keeps its sign.'))
    + rule(6, 'Completing the square for a circle',
           r'The equation of a circle may be written with its squares multiplied out, such as $x^2 + y^2 - 6x + 4y - 12 = 0$. '
           r'Completing the square in $x$ and in $y$ returns the equation to standard form, where the center and the radius can be read.',
           '<div class="fbox">\n'
           + frow('recognize it', r'$x^2$ and $y^2$ have the same coefficient, and no term has $x$ times $y$')
           + frow('group', r'put the $x$ terms together and the $y$ terms together, and move the constant to the other side')
           + frow('complete', r'for $x^2 + bx$, add the square of half of $b$. Half of $b$ goes inside the parentheses')
           + frow('both sides', 'add the same numbers to the other side of the equation')
           + frow('a common factor', r'when $x^2$ and $y^2$ have a coefficient other than $1$, divide the whole equation by it first')
           + '</div>\n'
           + ex('A', r'To complete the square for $x^2 + 10x$, take half of $10$, which is $5$, and square it to get $25$. Then $x^2 + 10x + 25 = (x + 5)^2$.')
           + ex('B', r'For $x^2 + y^2 - 6x + 4y - 12 = 0$, group the terms and move the constant: $(x^2 - 6x) + (y^2 + 4y) = 12$. Add $9$ and $4$ to both sides: $(x - 3)^2 + (y + 2)^2$ $= 12 + 9 + 4 = 25$. The center is $(3, -2)$ and the radius is $5$.')
           + ex('C', r'For $x^2 + y^2 + 8x = 0$, only the $x$ terms need a square. Adding $16$ to both sides gives $(x + 4)^2 + y^2 = 16$, so the center is $(-4, 0)$ and the radius is $4$.')
           + ex('D', r'For $x^2 + y^2 - 2x - 10y + 17 = 0$, add $1$ and $25$ to both sides: $(x - 1)^2 + (y - 5)^2$ $= -17 + 1 + 25 = 9$. The center is $(1, 5)$ and the radius is $3$.')
           + ex('E', r'For $2x^2 + 2y^2 = 50$, divide by $2$ first: $x^2 + y^2 = 25$. The center is the origin and the radius is $5$.')
           + note(r'Half of the coefficient of $x$ goes inside the parentheses, and its square is added to both sides.'), star=False)
    + rule(7, 'Ellipses',
           r'An ellipse is an oval curve, like a circle that is stretched in one direction. '
           r'Its equation in standard form shows its center and how far it reaches from the center in each direction.',
           '<div class="fbox">\n'
           + frow('standard form', r'$\dfrac{(x - h)^2}{a^2} + \dfrac{(y - k)^2}{b^2} = 1$, with center $(h, k)$')
           + frow('reach', r'the ellipse reaches $a$ units left and right of its center, and $b$ units above and below it')
           + frow('axes', r'the major axis is the longer one and the minor axis is the shorter one. Their lengths are $2a$ and $2b$')
           + frow('the right side', r'the right side must be $1$. When it is another number, divide the whole equation by that number')
           + frow('which curve', r'in the equation of a circle, $x^2$ and $y^2$ have the same coefficient. In an ellipse the two coefficients are different and both positive. '
                                 r'In a hyperbola they have opposite signs, and in a parabola only one of the variables is squared')
           + '</div>\n'
           + figslot('r_ellipse')
           + ex('A', r'The ellipse in the figure above is $\dfrac{x^2}{25} + \dfrac{y^2}{9} = 1$. Its center is the origin. It reaches $5$ units left and right, to $(-5, 0)$ and $(5, 0)$, and $3$ units up and down, to $(0, 3)$ and $(0, -3)$.')
           + ex('B', r'For the same ellipse, the major axis is horizontal, with a length of $2 \cdot 5 = 10$. The minor axis has a length of $2 \cdot 3 = 6$.')
           + ex('C', r'The ellipse $\dfrac{(x - 2)^2}{16} + \dfrac{(y + 1)^2}{49} = 1$ has its center at $(2, -1)$. It reaches $4$ units left and right and $7$ units up and down, so its major axis is vertical, with a length of $14$.')
           + ex('D', r'An ellipse centered at the origin reaches $6$ units left and right and $2$ units up and down. Its equation is $\dfrac{x^2}{36} + \dfrac{y^2}{4} = 1$.')
           + ex('E', r'For $4x^2 + 9y^2 = 36$, divide by $36$ to get $\dfrac{x^2}{9} + \dfrac{y^2}{4} = 1$. The ellipse reaches $3$ units left and right and $2$ units up and down.')
           + note(r'The numbers under $x^2$ and $y^2$ are squares. Take the square root of each to see how far the ellipse reaches, the same way $r^2$ gives the radius of a circle.'), star=False)
    + rule(8, 'Rotations of points',
           r'A rotation turns a point around a fixed center. On this sheet the center is the origin. The point stays the same distance from the origin, and only its direction changes.',
           '<div class="fbox">\n'
           + frow('90° counterclockwise', r'$(x, y)$ goes to $(-y, x)$')
           + frow('180°', r'$(x, y)$ goes to $(-x, -y)$. Clockwise and counterclockwise end at the same point')
           + frow('90° clockwise', r'$(x, y)$ goes to $(y, -x)$. A turn of $270^\circ$ counterclockwise ends at the same point')
           + frow('direction', 'check whether the question says clockwise or counterclockwise. The two quarter turns end at different points')
           + frow('check', 'the image is the same distance from the origin as the original point')
           + '</div>\n'
           + figslot('r_rot')
           + ex('A', r'In the figure above, $P(4, 1)$ is rotated $90^\circ$ counterclockwise about the origin. Its image is $(-1, 4)$.')
           + ex('B', r'The same point, rotated $180^\circ$ about the origin, lands at $(-4, -1)$.')
           + ex('C', r'The point $(-2, 5)$ is rotated $90^\circ$ clockwise about the origin. Its image is $(5, 2)$.')
           + ex('D', r'The point $(3, -6)$ is rotated $270^\circ$ counterclockwise about the origin. That is the same as a turn of $90^\circ$ clockwise, so its image is $(-6, -3)$.')
           + ex('E', r'The point $(0, 5)$ is on the positive $y$-axis. A rotation of $90^\circ$ counterclockwise about the origin moves it to the negative $x$-axis, at $(-5, 0)$.')
           + ex('F', r'Both $(4, 1)$ and its image $(-1, 4)$ are $\sqrt{4^2 + 1^2} = \sqrt{17}$ from the origin. A rotation does not change that distance.')
           + note(r'In a quarter turn, the two coordinates trade places and one of them changes sign. A quick sketch shows which quadrant the image is in, and the quadrant shows which sign changes.'), star=False)
    + rule(9, 'Area enclosed by lines',
           r'Two or more lines, sometimes with the axes, can enclose a triangle, a rectangle or a trapezoid in the coordinate plane. '
           r'To find its area, find the corners of the figure first. Then use a base and a height that run along the grid lines.',
           '<div class="fbox">\n'
           + frow('corners', r'a corner is a point where two of the lines cross. Set the two expressions for $y$ equal to find it. '
                             r'A line crosses the $x$-axis where $y$ is $0$, and the $y$-axis where $x$ is $0$')
           + frow('a line and the axes', 'a slanted line that does not pass through the origin forms a right triangle with the two axes. Its legs run from the origin to the two intercepts, so its area is half of the product of the legs')
           + frow('base and height', 'choose a horizontal or vertical side of a triangle as the base. On a horizontal base, the height is the vertical distance from the base to the opposite corner. '
                                     'On a vertical base, it is the horizontal distance')
           + frow('rectangle', 'two vertical lines and two horizontal lines form a rectangle. Subtract to find its width and its height')
           + frow('trapezoid', 'the area is the average of the two parallel sides, times the distance between them')
           + '</div>\n'
           + figslot('r_lines')
           + ex('A', r'The figure above shows the line $x + 2y = 8$. It crosses the $x$-axis at $(8, 0)$ and the $y$-axis at $(0, 4)$. '
                     r'The shaded triangle has legs of $8$ and $4$, so its area is $\dfrac{1}{2} \cdot 8 \cdot 4 = 16$.')
           + ex('B', r'The lines $y = x$ and $y = -x + 6$ cross where $x = -x + 6$, so $x = 3$ and the point is $(3, 3)$. With the $x$-axis, the lines form a triangle with corners at $(0, 0)$, $(6, 0)$ and $(3, 3)$. '
                     r'The base on the $x$-axis is $6$ and the height is $3$, so the area is $\dfrac{1}{2} \cdot 6 \cdot 3 = 9$.')
           + ex('C', r'The lines $x = 2$, $x = 5$, $y = -1$ and $y = 4$ form a rectangle. Its width is $5 - 2 = 3$ and its height is $4 - (-1) = 5$, so its area is $3 \cdot 5 = 15$.')
           + ex('D', r'The lines $y = x + 2$ and $y = -2x + 8$ cross the $y$-axis at $(0, 2)$ and $(0, 8)$. They cross each other at $(2, 4)$, because $2 + 2 = 4$ and $-2 \cdot 2 + 8 = 4$. '
                     r'The base on the $y$-axis is $8 - 2 = 6$. The height is the distance from $(2, 4)$ to the $y$-axis, which is $2$. The area is $\dfrac{1}{2} \cdot 6 \cdot 2 = 6$.')
           + ex('E', r'The line $y = \dfrac{1}{2}x + 2$, the $x$-axis, the $y$-axis and the line $x = 6$ enclose a trapezoid. Its parallel sides are vertical. '
                     r'One is $2$ long, and the other is $\dfrac{1}{2} \cdot 6 + 2 = 5$ long. They are $6$ apart, so the area is $\dfrac{2 + 5}{2} \cdot 6 = 21$.')
           + note(r'Sketch the lines before you compute. The sketch shows which side lies along an axis or a grid line, and that side is a good choice for the base.'), star=False)
    + '<div class="divider"></div>\n<h2>Common mistakes and what to check</h2>\n'
    + '<p>These are common setup mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'adding the two differences', r'For $(1, 2)$ and $(4, 6)$, the differences are $3$ and $4$. The distance is $\sqrt{3^2 + 4^2} = 5$, not $3 + 4 = 7$. The value $7$ is the length of a path along the grid lines.')
    + mistake(2, 'subtracting in the midpoint formula', r'The midpoint of $(6, 8)$ and $(10, 20)$ is $\left(\dfrac{6 + 10}{2}, \dfrac{8 + 20}{2}\right) = (8, 14)$. Subtracting gives $\left(\dfrac{10 - 6}{2}, \dfrac{20 - 8}{2}\right) = (2, 6)$, which is not between the two points. A midpoint is an average, so it adds.')
    + mistake(3, 'copying the signs of the center from the equation', r'The circle $(x + 4)^2 + (y - 3)^2 = 25$ has its center at $(-4, 3)$, not at $(4, -3)$. The equation subtracts each coordinate of the center.')
    + mistake(4, 'using the right side as the radius', r'The circle $x^2 + y^2 = 16$ has a radius of $\sqrt{16} = 4$, not $16$. The right side of the equation is $r^2$.')
    + mistake(5, 'changing the wrong coordinate in a reflection', r'Reflecting $(3, 2)$ across the $x$-axis gives $(3, -2)$, not $(-3, 2)$. The point moves straight down, so its $x$-coordinate stays the same.')
    + mistake(6, 'copying the sign of the vertex from the equation', r'The parabola $y = (x + 3)^2 - 5$ has its vertex at $(-3, -5)$, not at $(3, -5)$. The number inside the parentheses changes sign, and the number added at the end keeps its sign.')
    + mistake(7, 'adding to one side only', r'For $x^2 + y^2 - 6x = 7$, adding $9$ to both sides gives $(x - 3)^2 + y^2 = 7 + 9 = 16$, so the radius is $4$. Writing $(x - 3)^2 + y^2 = 7$ leaves out the $9$ on the right side.')
    + mistake(8, 'turning the wrong way', r'Rotating $(4, 1)$ by $90^\circ$ counterclockwise about the origin gives $(-1, 4)$. The point $(1, -4)$ is the result of a clockwise turn.')
    + mistake(9, 'multiplying the legs without halving', r'The line $2x + y = 12$ crosses the axes at $(6, 0)$ and $(0, 12)$. The triangle between the line and the axes has an area of $\dfrac{1}{2} \cdot 6 \cdot 12 = 36$, not $6 \cdot 12 = 72$. '
                                                         r'The product $72$ is the area of a rectangle, and the triangle is half of it.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'
# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Distance between two points',
         rule=r'$d = \sqrt{(x_2 - x_1)^2 + (y_2 - y_1)^2}$',
         say='Find the change in $x$ and the change in $y$ first. They are the legs of a right triangle, and the distance is its hypotenuse.',
         fig='s1',
         prob=r'On the map above, each unit is $1$ mile. The library is at $(-3, -2)$ and the school is at $(12, 6)$. What is the straight-line distance, in miles, between the library and the school?',
         sol=r'<strong>Given:</strong> the points $(-3, -2)$ and $(12, 6)$, with $1$ mile for each unit.<br><strong>Step 1: find the change in $x$.</strong> $12 - (-3) = 15$.<br><strong>Step 2: find the change in $y$.</strong> $6 - (-2) = 8$.<br><strong>Step 3: use the Pythagorean theorem.</strong> $\sqrt{15^2 + 8^2} = \sqrt{289} = 17$ miles.',
         trap=r'Adding the two changes: $15 + 8 = 23$. That is the distance along the grid lines, which is longer than the straight-line distance.',
         micro=dict(q=r'The distance between $(0, 0)$ and $(9, 12)$ is', accept=['15'],
                    exp=r'$\sqrt{9^2 + 12^2} = \sqrt{225} = 15$.')),
    dict(ess=True, name='Rule 2: Midpoint of a segment',
         rule=r'$M = \left(\dfrac{x_1 + x_2}{2}, \dfrac{y_1 + y_2}{2}\right)$',
         say='Decide whether the question asks for the midpoint or for an endpoint. For an endpoint, repeat the step from the known endpoint to the midpoint.',
         prob=r'The point $M(3, -2)$ is the midpoint of $\overline{AB}$, and point $A$ is at $(-1, 4)$. What are the coordinates of $B$?',
         sol=r'<strong>Given:</strong> the midpoint $M(3, -2)$ and the endpoint $A(-1, 4)$.<br><strong>Step 1: find the step from $A$ to $M$.</strong> The $x$-coordinate changes by $3 - (-1) = 4$, and the $y$-coordinate changes by $-2 - 4 = -6$.<br><strong>Step 2: repeat the step from $M$.</strong> $(3 + 4, -2 - 6) = (7, -8)$, so $B$ is at $(7, -8)$.<br><strong>Check:</strong> the midpoint of $(-1, 4)$ and $(7, -8)$ is $\left(\dfrac{-1 + 7}{2}, \dfrac{4 - 8}{2}\right) = (3, -2)$.',
         trap=r'Finding the midpoint of $A$ and $M$, which is $(1, 1)$. The question gives the midpoint, so the unknown point is an endpoint, on the far side of $M$ from $A$.',
         micro=dict(q=r'The midpoint of $(-4, 9)$ and $(10, 1)$ has an $x$-coordinate of', accept=['3'],
                    exp=r'$\dfrac{-4 + 10}{2} = 3$. The midpoint is $(3, 5)$.')),
    dict(ess=True, name='Rule 3: Equation of a circle',
         rule=r'$(x - h)^2 + (y - k)^2 = r^2$, with center $(h, k)$ and radius $r$',
         say='Find the center and the radius, then write the equation. Watch the signs, and square the radius.',
         prob=r'A circle has its center at $(3, -1)$ and passes through the point $(8, 11)$. What is the equation of the circle? Does the point $(-9, 4)$ lie on the circle?',
         sol=r'<strong>Given:</strong> the center $(3, -1)$ and the point $(8, 11)$ on the circle.<br><strong>Step 1: find the radius.</strong> It is the distance from the center to the point: $\sqrt{5^2 + 12^2} = \sqrt{169} = 13$.<br><strong>Step 2: write the equation.</strong> $(x - 3)^2 + (y + 1)^2 = 169$.<br><strong>Step 3: test the other point.</strong> $(-9 - 3)^2 + (4 + 1)^2$ $= 144 + 25 = 169$, so $(-9, 4)$ is on the circle.',
         trap=r'Writing $(x + 3)^2 + (y - 1)^2 = 13$. The equation subtracts the coordinates of the center, and the right side is the radius squared.',
         micro=dict(q=r'The circle $(x - 5)^2 + (y + 2)^2 = 49$ has a radius of', accept=['7'],
                    exp=r'The right side is $r^2$, and $\sqrt{49} = 7$.')),
    dict(ess=True, name='Rule 4: Translations and reflections of points',
         rule=r'across the $y$-axis: $(x, y)$ goes to $(-x, y)$ &nbsp;·&nbsp; down $3$: $(x, y)$ goes to $(x, y - 3)$',
         say='Take one move at a time, and write the image after each move before you start the next one.',
         fig='s4',
         prob=r'Triangle $ABC$ above has vertices $A(1, 2)$, $B(4, 2)$ and $C(4, 6)$. The triangle is reflected across the $y$-axis, and then the image is translated $3$ units down. What are the final coordinates of the image of $C$?',
         sol=r'<strong>Given:</strong> $C(4, 6)$, a reflection across the $y$-axis, then a translation of $3$ units down.<br><strong>Step 1: reflect.</strong> A reflection across the $y$-axis changes the sign of the $x$-coordinate, so $(4, 6)$ goes to $(-4, 6)$.<br><strong>Step 2: translate.</strong> Moving down subtracts from the $y$-coordinate: $(-4, 6 - 3) = (-4, 3)$.',
         trap=r'Reflecting across the $x$-axis by mistake, which gives $(4, -6)$ and then $(4, -9)$. A reflection across the $y$-axis moves a point left or right.',
         micro=dict(q=r'The point $(7, -3)$ is reflected across the $x$-axis. The $y$-coordinate of its image is', accept=['3'],
                    exp=r'The image is $(7, 3)$. A reflection across the $x$-axis changes the sign of $y$.')),
    dict(ess=True, name='Rule 5: Parabolas in the plane',
         rule=r'$y = a(x - h)^2 + k$ has its vertex at $(h, k)$',
         say='Read the vertex and the direction from the equation. To find where the parabola crosses the $x$-axis, set $y$ to $0$.',
         prob=r'A parabola has the equation $y = -(x - 3)^2 + 4$. What is its vertex? At which values of $x$ does it cross the $x$-axis?',
         sol=r'<strong>Given:</strong> $y = -(x - 3)^2 + 4$.<br><strong>Step 1: read the vertex.</strong> It is $(3, 4)$. The coefficient in front is negative, so the parabola opens downward and the vertex is its highest point.<br><strong>Step 2: set $y$ to $0$.</strong> $0 = -(x - 3)^2 + 4$, so $(x - 3)^2 = 4$.<br><strong>Step 3: solve.</strong> $x - 3 = 2$ or $x - 3 = -2$, so $x = 5$ or $x = 1$.<br><strong>Check:</strong> the two crossings, $1$ and $5$, are the same distance from the axis of symmetry, $x = 3$.',
         trap=r'Reading the vertex as $(-3, 4)$. The equation subtracts the $x$-coordinate of the vertex, so $(x - 3)$ puts the vertex at $x = 3$.',
         micro=dict(q=r'The parabola $y = 2(x - 6)^2 + 5$ opens upward. The least value of $y$ on the parabola is', accept=['5'],
                    exp=r'The vertex, $(6, 5)$, is the lowest point, so the least value of $y$ is $5$.')),
    dict(ess=False, name='Rule 6: Completing the square for a circle',
         rule=r'for $x^2 + bx$, add the square of half of $b$ to both sides',
         say='Group the $x$ terms and the $y$ terms, move the constant, then complete each square. Add the same numbers to both sides.',
         prob=r'What are the center and the radius of the circle $x^2 + y^2 + 10x - 4y - 20 = 0$?',
         sol=r'<strong>Given:</strong> $x^2 + y^2 + 10x - 4y - 20 = 0$.<br><strong>Step 1: group and move the constant.</strong> $(x^2 + 10x) + (y^2 - 4y) = 20$.<br><strong>Step 2: complete each square.</strong> Half of $10$ is $5$, and $5^2 = 25$. Half of $-4$ is $-2$, and $(-2)^2 = 4$.<br><strong>Step 3: add to both sides.</strong> $(x + 5)^2 + (y - 2)^2$ $= 20 + 25 + 4 = 49$.<br><strong>Step 4: read the circle.</strong> The center is $(-5, 2)$ and the radius is $\sqrt{49} = 7$.',
         trap=r'Adding $25$ and $4$ on the left side only, which gives $(x + 5)^2 + (y - 2)^2 = 20$ and a radius of $\sqrt{20}$. The same numbers must be added to both sides.',
         micro=dict(q=r'To complete the square for $x^2 + 12x$, the number to add is', accept=['36'],
                    exp=r'Half of $12$ is $6$, and $6^2 = 36$. Then $x^2 + 12x + 36 = (x + 6)^2$.')),
    dict(ess=False, name='Rule 7: Ellipses',
         rule=r'$\dfrac{(x - h)^2}{a^2} + \dfrac{(y - k)^2}{b^2} = 1$, with center $(h, k)$',
         say='Find the center, then take the square root of each denominator to see how far the ellipse reaches in each direction.',
         prob=r'An ellipse has the equation $\dfrac{(x - 1)^2}{9} + \dfrac{(y + 2)^2}{25} = 1$. What is its center? What is the length of its major axis? What is its highest point?',
         sol=r'<strong>Given:</strong> $\dfrac{(x - 1)^2}{9} + \dfrac{(y + 2)^2}{25} = 1$.<br><strong>Step 1: read the center.</strong> It is $(1, -2)$.<br><strong>Step 2: find the reach.</strong> $\sqrt{9} = 3$ units left and right, and $\sqrt{25} = 5$ units up and down.<br><strong>Step 3: find the major axis.</strong> The longer reach is vertical, so the major axis has a length of $2 \cdot 5 = 10$.<br><strong>Step 4: find the highest point.</strong> It is $5$ units above the center, at $(1, -2 + 5) = (1, 3)$.',
         trap=r'Using $25$ as the reach, which would put the highest point at $(1, 23)$. The denominators are squares, so the ellipse reaches $\sqrt{25} = 5$ units up and down.',
         micro=dict(q=r'The ellipse $\dfrac{x^2}{64} + \dfrac{y^2}{36} = 1$ crosses the positive $x$-axis at $x =$', accept=['8'],
                    exp=r'On the $x$-axis, $y$ is $0$, so $x^2 = 64$ and the positive value is $x = 8$.')),
    dict(ess=False, name='Rule 8: Rotations of points',
         rule=r'$90^\circ$ counterclockwise about the origin: $(x, y)$ goes to $(-y, x)$',
         say='Rotate each endpoint with the rule, then check the result against a quick sketch.',
         fig='s8',
         prob=r'The segment above has endpoints $A(2, 1)$ and $B(5, 3)$. It is rotated $90^\circ$ counterclockwise about the origin. What are the endpoints of its image?',
         sol=r'<strong>Given:</strong> $A(2, 1)$ and $B(5, 3)$, and a rotation of $90^\circ$ counterclockwise about the origin.<br><strong>Step 1: rotate $A$.</strong> The rule sends $(x, y)$ to $(-y, x)$, so $(2, 1)$ goes to $(-1, 2)$.<br><strong>Step 2: rotate $B$.</strong> $(5, 3)$ goes to $(-3, 5)$.<br><strong>Check:</strong> the segment starts in the first quadrant, and a quarter turn counterclockwise moves it to the second quadrant, where $x$ is negative and $y$ is positive.',
         trap=r'Trading the coordinates without changing a sign, which gives $(1, 2)$ and $(3, 5)$. That is a reflection across the line $y = x$, not a rotation.',
         micro=dict(q=r'The point $(6, -2)$ is rotated $180^\circ$ about the origin. The $x$-coordinate of its image is', accept=['-6'],
                    exp=r'A rotation of $180^\circ$ changes both signs, so the image is $(-6, 2)$.')),
    dict(ess=False, name='Rule 9: Area enclosed by lines',
         rule='find the corners, then use half of the base times the height',
         say='Find the three corners first. Then use the side on the $x$-axis as the base, and read the height from the third corner.',
         fig='s9',
         prob=r'The lines $y = x + 1$ and $y = -2x + 10$ and the $x$-axis enclose the shaded triangle above. What is the area of the triangle?',
         sol=r'<strong>Given:</strong> the lines $y = x + 1$ and $y = -2x + 10$, and the $x$-axis.<br><strong>Step 1: find where each line crosses the $x$-axis.</strong> Set $y$ to $0$. The first line gives $x = -1$, and the second gives $2x = 10$, so $x = 5$. Two corners are $(-1, 0)$ and $(5, 0)$.<br><strong>Step 2: find where the lines cross each other.</strong> $x + 1 = -2x + 10$ gives $3x = 9$, so $x = 3$ and $y = 3 + 1 = 4$. The third corner is $(3, 4)$.<br><strong>Step 3: find the base and the height.</strong> The base is $5 - (-1) = 6$. The height is the $y$-coordinate of the third corner, which is $4$.<br><strong>Step 4: find the area.</strong> $\dfrac{1}{2} \cdot 6 \cdot 4 = 12$.',
         trap=r'Using $10$, the $y$-intercept of the second line, as the height. That gives $\dfrac{1}{2} \cdot 6 \cdot 10 = 30$. The height is measured from the base to the opposite corner, $(3, 4)$, so it is $4$.',
         micro=dict(q=r'The line $x + 4y = 12$ and the two axes form a triangle. Its area is', accept=['18'],
                    exp=r'The line crosses the axes at $(12, 0)$ and $(0, 3)$, so the area is $\dfrac{1}{2} \cdot 12 \cdot 3 = 18$.')),
]
LAST_STARRED_STEP_INDEX = 4
# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Distance and midpoint', items=[
        dict(q=r'The distance between $(3, 1)$ and $(7, 4)$ is', accept=['5'],
             exp=r'The differences are $4$ and $3$, and $\sqrt{4^2 + 3^2} = \sqrt{25} = 5$.'),
        dict(q=r'The distance between $(-5, 2)$ and $(-5, -9)$ is', accept=['11'],
             exp=r'The points have the same $x$-coordinate, so the distance is $2 - (-9) = 11$.'),
        dict(q=r'The midpoint of $(-6, 5)$ and $(2, -1)$ has an $x$-coordinate of', accept=['-2'],
             exp=r'$\dfrac{-6 + 2}{2} = -2$. The midpoint is $(-2, 2)$.'),
        dict(q=r'The point $(5, 4)$ is the midpoint of the segment from $(2, 9)$ to $(a, b)$. The value of $b$ is', accept=['-1'],
             exp=r'From $(2, 9)$ to $(5, 4)$, the $y$-coordinate goes down by $5$. Going down by $5$ again gives $b = 4 - 5 = -1$. The other endpoint is $(8, -1)$.'),
    ]),
    dict(sec='B. Circles', items=[
        dict(q=r'The circle $(x - 3)^2 + (y + 7)^2 = 81$ has a radius of', accept=['9'],
             exp=r'The right side is $r^2$, and $\sqrt{81} = 9$.'),
        dict(q=r'The center of the circle $(x + 6)^2 + (y - 2)^2 = 10$ has an $x$-coordinate of', accept=['-6'],
             exp=r'The equation subtracts the coordinates of the center, so the center is $(-6, 2)$.'),
        dict(q=r'A circle centered at the origin passes through $(-7, 24)$. Its radius is', accept=['25'],
             exp=r'$\sqrt{(-7)^2 + 24^2} = \sqrt{625} = 25$.'),
        dict(q=r'The circle below has its center at $(-1, 2)$, and its equation is $(x + 1)^2 + (y - 2)^2 = k$. The value of $k$ is', fig='f_b4', accept=['16'],
             exp=r'The circle reaches from its center, $(-1, 2)$, to $(3, 2)$, so its radius is $4$ and $k = 4^2 = 16$.'),
    ]),
    dict(sec='C. Translations, reflections and rotations', items=[
        dict(q=r'The point $(-3, 8)$ is translated $4$ units right and $6$ units down. The $y$-coordinate of its image is', accept=['2'],
             exp=r'The image is $(-3 + 4, 8 - 6) = (1, 2)$.'),
        dict(q=r'The point $(4, -9)$ is reflected across the $y$-axis. The $x$-coordinate of its image is', accept=['-4'],
             exp=r'A reflection across the $y$-axis changes the sign of $x$, so the image is $(-4, -9)$.'),
        dict(q=r'The point $(2, 7)$ is reflected across the line $y = x$. The $x$-coordinate of its image is', accept=['7'],
             exp=r'The coordinates trade places, so the image is $(7, 2)$.'),
        dict(mc=True, q=r'The point $(5, -2)$ is rotated $90^\circ$ counterclockwise about the origin. Which point is its image?',
             opts=['$(-5, 2)$', '$(-2, -5)$', '$(2, 5)$', '$(5, 2)$'], correct=2,
             exp=r'A turn of $90^\circ$ counterclockwise sends $(x, y)$ to $(-y, x)$, so $(5, -2)$ goes to $(2, 5)$. The point $(-2, -5)$ is the result of a clockwise turn, and $(-5, 2)$ is the result of a turn of $180^\circ$.'),
    ]),
    dict(sec='D. Parabolas', items=[
        dict(q=r'The vertex of the parabola $y = 3(x - 4)^2 - 7$ has an $x$-coordinate of', accept=['4'],
             exp=r'In vertex form the vertex is $(h, k)$, which here is $(4, -7)$.'),
        dict(q=r'The vertex of the parabola $y = x^2 + 8x + 3$ has an $x$-coordinate of', accept=['-4'],
             exp=r'$x = -\dfrac{8}{2 \cdot 1} = -4$.'),
        dict(q=r'A parabola crosses the $x$-axis at $-2$ and at $10$. Its axis of symmetry is the line $x = c$. The value of $c$ is', accept=['4'],
             exp=r'The axis is halfway between the two crossings: $\dfrac{-2 + 10}{2} = 4$.'),
        dict(q=r'The greatest value of $y$ on the parabola $y = -(x + 1)^2 + 12$ is', accept=['12'],
             exp=r'The parabola opens downward, and its vertex, $(-1, 12)$, is its highest point.'),
    ]),
    dict(sec='E. Completing the square and ellipses', items=[
        dict(q=r'The circle $x^2 + y^2 - 14x = 0$ has a radius of', accept=['7'],
             exp=r'Adding $49$ to both sides gives $(x - 7)^2 + y^2 = 49$, and $\sqrt{49} = 7$.'),
        dict(q=r'The circle $x^2 + y^2 + 2x - 8y - 8 = 0$ has a radius of', accept=['5'],
             exp=r'$(x + 1)^2 + (y - 4)^2$ $= 8 + 1 + 16 = 25$, and $\sqrt{25} = 5$.'),
        dict(q=r'The major axis of the ellipse $\dfrac{x^2}{49} + \dfrac{y^2}{100} = 1$ has a length of', accept=['20'],
             exp=r'The longer reach is $\sqrt{100} = 10$, up and down, so the major axis has a length of $2 \cdot 10 = 20$.'),
        dict(q=r'The lowest point of the ellipse $\dfrac{(x - 3)^2}{4} + \dfrac{(y - 5)^2}{81} = 1$ has a $y$-coordinate of', accept=['-4'],
             exp=r'The center is $(3, 5)$, and the ellipse reaches $\sqrt{81} = 9$ units down, to $(3, 5 - 9) = (3, -4)$.'),
    ]),
    dict(sec='F. Area enclosed by lines', items=[
        dict(q=r'The line $3x + 2y = 18$ and the two axes form a triangle. Its area is', accept=['27'],
             exp=r'The line crosses the axes at $(6, 0)$ and $(0, 9)$, so the area is $\dfrac{1}{2} \cdot 6 \cdot 9 = 27$.'),
        dict(q=r'The lines $x = -3$, $x = 4$, $y = 2$ and $y = 7$ form a rectangle. Its area is', accept=['35'],
             exp=r'The width is $4 - (-3) = 7$ and the height is $7 - 2 = 5$, so the area is $7 \cdot 5 = 35$.'),
        dict(q=r'The lines $y = x$ and $y = -x + 10$ and the $x$-axis form a triangle. Its area is', accept=['25'],
             exp=r'The lines cross at $(5, 5)$. The corners on the $x$-axis are $(0, 0)$ and $(10, 0)$, so the base is $10$ and the height is $5$. The area is $\dfrac{1}{2} \cdot 10 \cdot 5 = 25$.'),
        dict(q=r'The line $y = x + 4$, the $x$-axis, the $y$-axis and the line $x = 2$ enclose a trapezoid. Its area is', accept=['10'],
             exp=r'The parallel sides are vertical. They are $4$ and $2 + 4 = 6$ long, and they are $2$ apart. The area is $\dfrac{4 + 6}{2} \cdot 2 = 10$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-style practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'What is the distance between the points $(-4, 3)$ and $(2, -5)$ in the coordinate plane?',
         options=[r'$2\sqrt{2}$', r'$2\sqrt{7}$', '$10$', '$14$'], correct=2,
         sol=r'<strong>Given:</strong> the points $(-4, 3)$ and $(2, -5)$.<br><br><strong>Find the two differences:</strong> $2 - (-4) = 6$ and $-5 - 3 = -8$.<br><strong>Use the Pythagorean theorem:</strong> $\sqrt{6^2 + (-8)^2} = \sqrt{100} = 10$.',
         trap=r'The distance is the hypotenuse of a right triangle with legs of $6$ and $8$. Choice D adds the legs. Choice B subtracts the squares, which gives $\sqrt{64 - 36} = \sqrt{28}$. Choice A adds the coordinates in place of subtracting them, which gives $\sqrt{(-2)^2 + (-2)^2} = \sqrt{8}$.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'A diameter of a circle has endpoints $(-3, 7)$ and $(9, -1)$. What are the coordinates of the center of the circle?',
         options=['$(3, 3)$', '$(6, -4)$', '$(6, 6)$', '$(12, -8)$'], correct=0,
         sol=r'<strong>Given:</strong> a diameter with endpoints $(-3, 7)$ and $(9, -1)$.<br><br><strong>Use the midpoint:</strong> the center of a circle is the midpoint of a diameter.<br><strong>Average the coordinates:</strong> $\left(\dfrac{-3 + 9}{2}, \dfrac{7 + (-1)}{2}\right) = (3, 3)$.',
         trap=r'A midpoint averages the coordinates. Choice C adds the coordinates and does not divide by $2$. Choice D subtracts them, and choice B takes half of those differences.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'Which of the following is an equation of the circle with its center at $(-2, 5)$ and a radius of $3$?',
         options=[r'$(x - 2)^2 + (y + 5)^2 = 3$', r'$(x - 2)^2 + (y + 5)^2 = 9$', r'$(x + 2)^2 + (y - 5)^2 = 3$', r'$(x + 2)^2 + (y - 5)^2 = 9$'], correct=3,
         sol=r'<strong>Given:</strong> the center $(-2, 5)$ and a radius of $3$.<br><br><strong>Write the standard form:</strong> $(x - h)^2 + (y - k)^2 = r^2$.<br><strong>Substitute:</strong> $(x - (-2))^2 + (y - 5)^2 = 3^2$, which is $(x + 2)^2 + (y - 5)^2 = 9$.',
         trap=r'The equation subtracts each coordinate of the center, and the right side is the radius squared. Choices A and B copy the signs of the center into the equation. Choices A and C leave the radius unsquared.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r"A translation maps the point $A(-2, 3)$ to the point $A'(4, -1)$. Where does the same translation map the point $B(1, -5)$?",
         options=['$(-5, -1)$', '$(5, -6)$', '$(7, -9)$', '$(7, -1)$'], correct=2,
         sol=r'<strong>Given:</strong> a translation that maps $(-2, 3)$ to $(4, -1)$, and the point $(1, -5)$.<br><br><strong>Find the move:</strong> $4 - (-2) = 6$ units right, and $-1 - 3 = -4$, which is $4$ units down.<br><strong>Apply it to $B$:</strong> $(1 + 6, -5 - 4) = (7, -9)$.',
         trap=r"A translation moves every point by the same amount, here $6$ units right and $4$ units down. Choice A moves $B$ the opposite way. Choice D moves it $4$ units up in place of $4$ units down. Choice B adds the coordinates of $A'$ to the coordinates of $B$."),
    dict(ess=True, type='mc', diff='Medium', fig='p5',
         stem=r'The parabola shown has its vertex at $(-1, -4)$ and passes through $(1, 0)$. Which of the following is an equation of the parabola?',
         options=[r'$y = (x - 1)^2 - 4$', r'$y = (x + 1)^2 - 4$', r'$y = (x + 1)^2 + 4$', r'$y = -(x + 1)^2 - 4$'], correct=1,
         sol=r'<strong>Given:</strong> a parabola that opens upward, with its vertex at $(-1, -4)$, and the point $(1, 0)$.<br><br><strong>Write the vertex form:</strong> $y = a(x + 1)^2 - 4$.<br><strong>Use the point:</strong> $0 = a(1 + 1)^2 - 4$, so $4a = 4$ and $a = 1$.<br><strong>Write the equation:</strong> $y = (x + 1)^2 - 4$.',
         trap=r'In vertex form, the number inside the parentheses has the opposite sign from the $x$-coordinate of the vertex. Choice A has its vertex at $(1, -4)$, and choice C has its vertex at $(-1, 4)$. Choice D has the right vertex, but it opens downward.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'The point $(3, -5)$ is reflected across the line $y = x$. The image is then reflected across the $y$-axis. What are the coordinates of the final image?',
         options=['$(-5, -3)$', '$(-5, 3)$', '$(-3, -5)$', '$(5, 3)$'], correct=3,
         sol=r'<strong>Given:</strong> the point $(3, -5)$, a reflection across the line $y = x$, then a reflection across the $y$-axis.<br><br><strong>First reflection:</strong> the coordinates trade places, so $(3, -5)$ goes to $(-5, 3)$.<br><strong>Second reflection:</strong> the sign of the $x$-coordinate changes, so $(-5, 3)$ goes to $(5, 3)$.',
         trap=r'Take one reflection at a time, in the order given. Choice B stops after the first reflection. Choice C reflects the original point across the $y$-axis only. Choice A does the two reflections in the opposite order.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A circle in the coordinate plane has the equation $(x - 1)^2 + (y + 2)^2 = 100$. Which of the following points lies on the circle?',
         options=['$(-7, -6)$', '$(-5, 6)$', '$(1, -2)$', '$(11, 8)$'], correct=1,
         sol=r'<strong>Given:</strong> $(x - 1)^2 + (y + 2)^2 = 100$.<br><br><strong>Test each point:</strong> a point is on the circle when its coordinates make the left side equal to $100$.<br><strong>Choice B:</strong> $(-5 - 1)^2 + (6 + 2)^2$ $= 36 + 64 = 100$, so $(-5, 6)$ is on the circle.',
         trap=r'Substitute the coordinates and compare the result with $100$. Choice C is the center, which gives $0$. Choice A gives $64 + 16 = 80$, so that point is inside the circle. Choice D gives $100 + 100 = 200$, so that point is outside the circle.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'What are the coordinates of the vertex of the parabola $y = x^2 - 10x + 21$?',
         options=['$(-5, 96)$', '$(5, -4)$', '$(5, 21)$', '$(10, 21)$'], correct=1,
         sol=r'<strong>Given:</strong> $y = x^2 - 10x + 21$.<br><br><strong>Find the $x$-coordinate:</strong> $x = -\dfrac{-10}{2 \cdot 1} = 5$.<br><strong>Find the $y$-coordinate:</strong> $y = 5^2 - 10 \cdot 5 + 21 = -4$.<br><strong>Write the vertex:</strong> $(5, -4)$.',
         trap=r'The vertex is on the axis of symmetry, and its $y$-coordinate comes from substituting that value of $x$ into the equation. Choice C keeps the constant, $21$, as the $y$-coordinate. Choice A uses $-5$ for $x$, and choice D uses $10$.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'What is the radius of the circle with the equation $x^2 + y^2 - 8x + 6y = 0$?',
         options=['$5$', '$7$', '$10$', '$25$'], correct=0,
         sol=r'<strong>Given:</strong> $x^2 + y^2 - 8x + 6y = 0$.<br><br><strong>Group the terms:</strong> $(x^2 - 8x) + (y^2 + 6y) = 0$.<br><strong>Complete each square:</strong> add $16$ and $9$ to both sides to get $(x - 4)^2 + (y + 3)^2 = 25$.<br><strong>Take the square root:</strong> the radius is $\sqrt{25} = 5$.',
         trap=r'After completing the square, the right side is $r^2$. Choice D gives $r^2$ as the radius. Choice B adds $4$ and $3$, the two numbers inside the parentheses. Choice C is the diameter.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'An ellipse in the coordinate plane has the equation $\dfrac{x^2}{16} + \dfrac{y^2}{81} = 1$. What is the length of its major axis?',
         options=['$8$', '$9$', '$18$', '$81$'], correct=2,
         sol=r'<strong>Given:</strong> $\dfrac{x^2}{16} + \dfrac{y^2}{81} = 1$.<br><br><strong>Find the reach:</strong> $\sqrt{16} = 4$ units left and right, and $\sqrt{81} = 9$ units up and down.<br><strong>Find the major axis:</strong> the longer reach is $9$, so the major axis has a length of $2 \cdot 9 = 18$.',
         trap=r'The major axis runs across the whole ellipse in its longer direction. Choice B is half of it, the distance from the center to the top. Choice A is the length of the minor axis, $2 \cdot 4 = 8$. Choice D is the denominator, which is the square of the reach.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'In the coordinate plane, the lines $y = 3x$ and $y = -x + 8$ and the $x$-axis enclose a triangle. What is the area of the triangle?',
         options=['$8$', '$24$', '$32$', '$48$'], correct=1,
         sol=r'<strong>Given:</strong> the lines $y = 3x$ and $y = -x + 8$, and the $x$-axis.<br><br><strong>Find the corners on the $x$-axis:</strong> the first line passes through $(0, 0)$, and the second line crosses the $x$-axis at $(8, 0)$.<br><strong>Find where the lines cross:</strong> $3x = -x + 8$ gives $4x = 8$, so $x = 2$ and $y = 3 \cdot 2 = 6$.<br><strong>Find the area:</strong> the base is $8$ and the height is $6$, so the area is $\dfrac{1}{2} \cdot 8 \cdot 6 = 24$.',
         trap=r'The base is the side on the $x$-axis, and the height is the $y$-coordinate of the corner where the lines cross. Choice D leaves out the $\dfrac{1}{2}$. Choice C uses $8$, the $y$-intercept of the second line, as the height. Choice A uses $2$, the $x$-coordinate of the crossing point, as the height.'),
]

# ───────────────────────── Tab 5: challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'Points $A(0, -3)$ and $B(4, 5)$ are in the coordinate plane. Which of the following is an equation of the perpendicular bisector of $\overline{AB}$?',
         options=[r'$y = -2x + 5$', r'$y = -\dfrac{1}{2}x + 2$', r'$y = \dfrac{1}{2}x$', r'$y = 2x - 3$'], correct=1,
         sol=r'<strong>Given:</strong> $A(0, -3)$ and $B(4, 5)$.<br><br><strong>Step 1: find the midpoint.</strong> $\left(\dfrac{0 + 4}{2}, \dfrac{-3 + 5}{2}\right) = (2, 1)$.<br><strong>Step 2: find the slope of $\overline{AB}$.</strong> $\dfrac{5 - (-3)}{4 - 0} = 2$.<br><strong>Step 3: find the perpendicular slope.</strong> It is the negative reciprocal of $2$, which is $-\dfrac{1}{2}$.<br><strong>Step 4: write the line through the midpoint.</strong> $y - 1 = -\dfrac{1}{2}(x - 2)$, which simplifies to $y = -\dfrac{1}{2}x + 2$.',
         trap=r'The perpendicular bisector passes through the midpoint of the segment, and its slope is the negative reciprocal of the slope of the segment. Choice D is the line through $A$ and $B$. Choices A and C pass through the midpoint, but their slopes are $-2$ and $\dfrac{1}{2}$, and neither is the negative reciprocal of $2$.'),
    dict(ess=True, type='mc', diff='Medium-hard', fig='c2',
         stem=r'The circle shown has its center at $(5, -3)$ and is tangent to the $x$-axis. Which of the following is an equation of the circle?',
         options=[r'$(x + 5)^2 + (y - 3)^2 = 9$', r'$(x - 5)^2 + (y + 3)^2 = 3$', r'$(x - 5)^2 + (y + 3)^2 = 25$', r'$(x - 5)^2 + (y + 3)^2 = 9$'], correct=3,
         sol=r'<strong>Given:</strong> the center $(5, -3)$, and a circle that touches the $x$-axis at one point.<br><br><strong>Step 1: find the radius.</strong> The circle touches the $x$-axis straight above its center, at $(5, 0)$. That point is $3$ units from the center, so the radius is $3$.<br><strong>Step 2: write the equation.</strong> $(x - 5)^2 + (y + 3)^2 = 3^2$, which is $(x - 5)^2 + (y + 3)^2 = 9$.',
         trap=r'A circle that is tangent to the $x$-axis has a radius equal to the distance from its center to that axis. Choice C uses $5$, the distance from the center to the $y$-axis. Choice B leaves the radius unsquared, and choice A copies the signs of the center.'),
    dict(ess=True, type='mc', diff='Hard', fig='c3',
         stem=r'Three vertices of a rectangle are $(1, 2)$, $(7, 2)$ and $(7, 10)$, as shown. A circle passes through all four vertices of the rectangle. Which of the following is an equation of the circle?',
         options=[r'$(x - 3)^2 + (y - 4)^2 = 25$', r'$(x - 4)^2 + (y - 6)^2 = 10$', r'$(x - 4)^2 + (y - 6)^2 = 25$', r'$(x - 4)^2 + (y - 6)^2 = 100$'], correct=2,
         sol=r'<strong>Given:</strong> a rectangle with vertices $(1, 2)$, $(7, 2)$ and $(7, 10)$, and a circle through all four of its vertices.<br><br><strong>Step 1: find a diameter.</strong> The two diagonals of a rectangle are equal and cut each other in half, so the point where they cross is the same distance from all four vertices. That point is the center of the circle, and each diagonal is a diameter.<br><strong>Step 2: find the center.</strong> The diagonal from $(1, 2)$ to $(7, 10)$ has its midpoint at $\left(\dfrac{1 + 7}{2}, \dfrac{2 + 10}{2}\right) = (4, 6)$.<br><strong>Step 3: find the radius.</strong> The diagonal is $\sqrt{6^2 + 8^2} = 10$ long, so the radius is $5$.<br><strong>Step 4: write the equation.</strong> $(x - 4)^2 + (y - 6)^2 = 25$.',
         trap=r'The center of the circle is the center of the rectangle, and the radius is half of a diagonal. Choice D uses the whole diagonal, $10$, as the radius. Choice B writes $10$ on the right side without halving it or squaring it. Choice A takes half of the differences, $3$ and $4$, as the center.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'A parabola in the coordinate plane has its vertex at $(3, -8)$ and passes through the point $(5, 0)$. What is the $y$-coordinate of the $y$-intercept of the parabola?',
         options=['$-8$', '$1$', '$10$', '$18$'], correct=2,
         sol=r'<strong>Given:</strong> the vertex $(3, -8)$ and the point $(5, 0)$.<br><br><strong>Step 1: write the vertex form.</strong> $y = a(x - 3)^2 - 8$.<br><strong>Step 2: use the point.</strong> $0 = a(5 - 3)^2 - 8$, so $4a = 8$ and $a = 2$.<br><strong>Step 3: set $x$ to $0$.</strong> $y = 2(0 - 3)^2 - 8 = 18 - 8 = 10$.',
         trap=r'The vertex gives the form of the equation, and the second point gives the value of $a$. Choice B assumes that $a$ is $1$, which gives $9 - 8 = 1$. Choice D leaves out the $-8$. Choice A is the $y$-coordinate of the vertex.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'The equation $x^2 + y^2 - 6x + 2y + k = 0$ is the equation of a circle with a radius of $5$. What is the value of $k$?',
         options=['$-25$', '$-15$', '$5$', '$15$'], correct=1,
         sol=r'<strong>Given:</strong> $x^2 + y^2 - 6x + 2y + k = 0$ and a radius of $5$.<br><br><strong>Step 1: complete each square.</strong> Add $9$ and $1$ to both sides and move $k$ to the right: $(x - 3)^2 + (y + 1)^2 = 10 - k$.<br><strong>Step 2: use the radius.</strong> The right side is $r^2$, so $10 - k = 25$.<br><strong>Step 3: solve.</strong> $k = -15$.',
         trap=r'Completing the square adds $9$ and $1$ to the right side, and the right side equals the radius squared. Choice A leaves out the $9$ and the $1$. Choice C sets $10 - k$ equal to $5$ in place of $25$. Choice D has the sign of $k$ reversed.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'The point $P(2, 5)$ is rotated $90^\circ$ clockwise about the origin. The image is then reflected across the $y$-axis. What are the coordinates of the final image?',
         options=['$(-5, -2)$', '$(-5, 2)$', '$(5, -2)$', '$(5, 2)$'], correct=0,
         sol=r'<strong>Given:</strong> $P(2, 5)$, a rotation of $90^\circ$ clockwise about the origin, then a reflection across the $y$-axis.<br><br><strong>Step 1: rotate.</strong> A turn of $90^\circ$ clockwise sends $(x, y)$ to $(y, -x)$, so $(2, 5)$ goes to $(5, -2)$.<br><strong>Step 2: reflect.</strong> A reflection across the $y$-axis changes the sign of the $x$-coordinate, so $(5, -2)$ goes to $(-5, -2)$.',
         trap=r'Take one move at a time, and check the direction of the turn with a sketch: a clockwise quarter turn moves a point in the first quadrant to the fourth quadrant. Choice C stops after the rotation. Choice B is a counterclockwise turn with no reflection, and choice D is a counterclockwise turn followed by the reflection.'),
]

# ───────────────────────── Tab 6: exit ticket ─────────────────────────
EXIT = [
    dict(q=r'What is the distance between the points $(-3, 2)$ and $(9, 7)$?',
         opts=['$7$', '$13$', '$17$', '$169$'], correct=1,
         exp=r'The differences are $12$ and $5$, and $\sqrt{12^2 + 5^2} = \sqrt{169} = 13$. The value $17$ adds the two differences, $7$ subtracts them, and $169$ is the distance squared.'),
    dict(q=r'What are the center and the radius of the circle $(x + 1)^2 + (y - 6)^2 = 64$?',
         opts=['center $(-1, 6)$, radius $8$', 'center $(-1, 6)$, radius $64$', 'center $(1, -6)$, radius $8$', 'center $(1, -6)$, radius $64$'], correct=0,
         exp=r'The equation subtracts the coordinates of the center, so the center is $(-1, 6)$. The right side is $r^2$, so the radius is $\sqrt{64} = 8$. The other choices copy the signs from the equation, or use $64$ as the radius.'),
    dict(q=r'The point $(-4, 7)$ is reflected across the $y$-axis. What are the coordinates of its image?',
         opts=['$(-4, -7)$', '$(4, -7)$', '$(4, 7)$', '$(7, -4)$'], correct=2,
         exp=r'A reflection across the $y$-axis changes the sign of the $x$-coordinate, so the image is $(4, 7)$. The point $(-4, -7)$ is the reflection across the $x$-axis, $(4, -7)$ changes both signs, and $(7, -4)$ trades the coordinates.'),
]

# ───────────────────────── Figures ─────────────────────────
# Every figure is a coordinate plane drawn by the shell's geometry-figure renderer, in the units of the plane itself:
# a point of the question at (4, 5) is drawn at (4, 5). Grid lines sit at the whole numbers.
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


def ellipse_pts(c, a, b, n=72):
    return [[r4(c[0] + a * math.cos(2 * math.pi * i / n)), r4(c[1] + b * math.sin(2 * math.pi * i / n))] for i in range(n + 1)]


def line_ends(slope, b, xr, yr):
    """The two points where the line y = slope * x + b enters and leaves the grid, from left to right."""
    slope, b = Fraction(slope), Fraction(b)
    pts = [(Fraction(x), slope * x + b) for x in xr if yr[0] <= slope * x + b <= yr[1]]
    if slope:
        pts += [((y - b) / slope, Fraction(y)) for y in yr if xr[0] < (y - b) / slope < xr[1]]
    pts = sorted(set(pts))
    assert len(pts) == 2, pts
    return [[r4(float(v)) for v in p] for p in pts]


FIGS = {}

# Rule 1: two points, and the right triangle whose legs are the change in x and the change in y
A_, B_ = DIST['a'], DIST['b']; C_ = (B_[0], A_[1])
f = plane((-1, 6), (-1, 6), u=30)
f['segs'] += [seg(A_, C_, 'dash'), seg(C_, B_, 'dash'), seg(A_, B_)]
f['rights'].append(dict(at=P(C_), a=P(A_), b=P(B_), s=9))
f['sides'] += [side(A_, C_, num(C_[0] - A_[0]), off=-13), side(C_, B_, num(B_[1] - C_[1]), off=-13), side(A_, B_, num(math.hypot(B_[0] - A_[0], B_[1] - A_[1])), off=13)]
dot(f, A_, named('A', A_), 270); dot(f, B_, named('B', B_), 90)
f['alt'] = ('a coordinate grid with the points A(1, 1) and B(4, 5) joined by a segment labeled 5; dashed legs run 3 units across and 4 units up, '
            'and they meet at a right angle')
FIGS['r_dist'] = f

# Rule 2: a segment and its midpoint
A_, B_ = MID['a'], MID['b']; M_ = ((A_[0] + B_[0]) / 2, (A_[1] + B_[1]) / 2)
f = plane((-4, 7), (-1, 6), u=24, skipy=(2,))
f['segs'].append(seg(A_, B_))
dot(f, A_, named('A', A_), 110, 20, dx=-12); dot(f, B_, named('B', B_), 90); dot(f, M_, named('M', M_), 114, 25)
f['alt'] = 'a coordinate grid with the segment from A(−2, 1) to B(6, 5) and its midpoint, M(2, 3)'
FIGS['r_mid'] = f

# Rule 3: a circle, its center and one radius
c_, r_ = CIRC['c'], CIRC['r']
f = plane((-2, 6), (-3, 5), u=26)
f['circles'].append(dict(c=P(c_), r=r_))
f['segs'].append(seg(c_, (c_[0] + r_, c_[1]), 'thin'))
f['sides'].append(side(c_, (c_[0] + r_, c_[1]), num(r_), off=12))
dot(f, c_, coords(c_), 270, 15)
f['alt'] = 'a coordinate grid with a circle; its center is at (2, 1) and a radius of 3 is drawn from the center to the right'
FIGS['r_circle'] = f

# Rule 4: a point and its reflections across the two axes
p_ = REFL['p']; px_ = (p_[0], -p_[1]); py_ = (-p_[0], p_[1])
f = plane((-4, 4), (-3, 3), u=28, skipy=(2,))
f['segs'] += [seg(p_, px_, 'dash'), seg(p_, py_, 'dash')]
dot(f, p_, named('P', p_), 90); dot(f, px_, coords(px_), 270); dot(f, py_, coords(py_), 90)
f['alt'] = 'a coordinate grid with the point P(3, 2), its reflection (3, −2) below the x-axis, and its reflection (−3, 2) on the other side of the y-axis'
FIGS['r_refl'] = f

# Rule 5: a parabola, its vertex and its axis of symmetry
a_, h_, k_ = PARAB['a'], PARAB['h'], PARAB['k']
f = plane((-1, 5), (-2, 5), u=30, skipx=(2,), skipy=(4,))
f['segs'] += [seg((h_, -2), (h_, 5), 'dash')] + curve(parabola_pts(a_, h_, k_, top=5))
f['texts'].append(dict(at=[h_, 4.4], t='<tspan font-style="italic">x</tspan> = %s' % num(h_), cls='g', dx=26))
dot(f, (h_, k_), coords((h_, k_)), -22, 37)
f['alt'] = 'a coordinate grid with a parabola that opens upward; its lowest point is the vertex (2, −1), and a dashed vertical line, x = 2, passes through the vertex'
FIGS['r_parab'] = f

# Rule 7: an ellipse and how far it reaches from its center
c_, a_, b_ = ELL['c'], ELL['a'], ELL['b']
f = plane((-6, 6), (-4, 4), u=20)
f['segs'] += curve(ellipse_pts(c_, a_, b_))
f['sides'] += [side(c_, (c_[0] + a_, c_[1]), num(a_), off=12), side(c_, (c_[0], c_[1] + b_), num(b_), off=-11)]
for q_ in ((a_, 0), (-a_, 0), (0, b_), (0, -b_)):
    dot(f, (c_[0] + q_[0], c_[1] + q_[1]))
f['alt'] = 'a coordinate grid with an ellipse centered at the origin; it crosses the x-axis at −5 and 5 and the y-axis at −3 and 3'
FIGS['r_ellipse'] = f

# Rule 8: a point, a quarter turn and a half turn about the origin
p_ = ROT['p']; q_ = (-p_[1], p_[0]); h2_ = (-p_[0], -p_[1])
f = plane((-5, 5), (-2, 5), u=24, skipx=(-4, -2), skipy=(2, 4))
f['segs'] += [seg((0, 0), p_, 'dash'), seg((0, 0), q_, 'dash'), seg((0, 0), h2_, 'dash')]
f['rights'].append(dict(at=[0, 0], a=P(p_), b=P(q_), s=9))
dot(f, p_, named('P', p_), 90); dot(f, q_, coords(q_), 90, dx=-14); dot(f, h2_, coords(h2_), 270)
f['alt'] = ('a coordinate grid with the point P(4, 1) and dashed segments from the origin to P, to (−1, 4) and to (−4, −1); '
            'the segments to P and to (−1, 4) meet at a right angle')
FIGS['r_rot'] = f

# Rule 9: a line and the triangle between it and the two axes
xi_, yi_ = LINES['xi'], LINES['yi']; xr_, yr_ = (-1, 10), (-1, 5)
f = plane(xr_, yr_, u=24, skipx=(xi_, 10), skipy=(yi_,))             # the label of each intercept gives its number, and the line ends beside the 10
f['polys'].append(dict(pts=[[0, 0], [xi_, 0], [0, yi_]], cls='shade'))
f['segs'].append(seg(*line_ends(Fraction(-yi_, xi_), yi_, xr_, yr_)))
dot(f, (xi_, 0), coords((xi_, 0)), 50, 19); dot(f, (0, yi_), coords((0, yi_)), 22, 34)
f['alt'] = ('a coordinate grid with the line x + 2y = 8; it crosses the y-axis at (0, 4) and the x-axis at (8, 0), '
            'and the triangle between the line and the two axes is shaded')
FIGS['r_lines'] = f

# step 1: two places on a map
A_, B_ = S1['a'], S1['b']
f = plane((-4, 13), (-3, 7), u=15, step=4)
dot(f, A_); dot(f, B_)
f['texts'] += [dict(at=P(A_), t='Library', cls='note', dy=13), dict(at=P(B_), t='School', cls='note', dx=-24, dy=-12)]
f['alt'] = 'a coordinate grid that shows a map: the library is at (−3, −2) and the school is at (12, 6)'
FIGS['s1'] = f

# step 4: a triangle to reflect and translate
T_ = S4['tri']
f = plane((-5, 5), (-2, 7), u=24)
f['polys'].append(dict(pts=[P(q_) for q_ in T_], cls='tile'))
for q_, t_, d_ in zip(T_, 'ABC', (225, 315, 90)):
    dot(f, q_, t_, d_, 13)
f['alt'] = 'a coordinate grid with triangle ABC: A is at (1, 2), B is at (4, 2) and C is at (4, 6)'
FIGS['s4'] = f

# step 8: a segment to rotate
A_, B_ = S8['a'], S8['b']
f = plane((-4, 6), (-1, 6), u=26)
f['segs'].append(seg(A_, B_))
dot(f, A_, 'A', 225, 13); dot(f, B_, 'B', 45, 13)
f['alt'] = 'a coordinate grid with the segment from A at (2, 1) to B at (5, 3)'
FIGS['s8'] = f

# step 9: two lines and the triangle between them and the x-axis
m1_, b1_, m2_, b2_ = S9['m1'], S9['b1'], S9['m2'], S9['b2']; xr_, yr_ = (-2, 7), (-1, 6)
x_ = Fraction(b2_ - b1_, m1_ - m2_)                           # where the two lines cross
f = plane(xr_, yr_, u=26, skipx=(-2,))
f['polys'].append(dict(pts=[[r4(float(Fraction(-b1_, m1_))), 0], [r4(float(Fraction(-b2_, m2_))), 0], [r4(float(x_)), r4(float(m1_ * x_ + b1_))]], cls='shade'))
f['segs'] += [seg(*line_ends(m1_, b1_, xr_, yr_)), seg(*line_ends(m2_, b2_, xr_, yr_))]
f['alt'] = ('a coordinate grid with two lines, y = x + 1 and y = −2x + 10, that cross above the x-axis; '
            'the triangle between the two lines and the x-axis is shaded')
FIGS['s9'] = f

# skill B4: a circle to read from the grid
c_, r_ = FB4['c'], FB4['r']
f = plane((-6, 4), (-3, 7), u=22, skipx=(-4, 2), skipy=(-2, 2, 6))
f['circles'].append(dict(c=P(c_), r=r_))
dot(f, c_)
f['alt'] = 'a coordinate grid with a circle; its center is at (−1, 2), and the circle passes through (3, 2), (−5, 2), (−1, 6) and (−1, −2)'
FIGS['f_b4'] = f

# practice 5: a parabola to match with its equation
a_, h_, k_ = P5['a'], P5['h'], P5['k']
f = plane((-5, 3), (-5, 5), u=24, skipy=(-4,))
f['segs'] += curve(parabola_pts(a_, h_, k_, top=5))
dot(f, (h_, k_)); dot(f, (1, 0))
f['alt'] = 'a coordinate grid with a parabola that opens upward; its vertex is at (−1, −4), and it crosses the x-axis at −3 and at 1'
FIGS['p5'] = f

# challenge 2: a circle that touches the x-axis
c_ = C2['c']
f = plane((-1, 9), (-7, 1), u=24, skipx=(4, 6))
f['circles'].append(dict(c=P(c_), r=abs(c_[1])))
dot(f, c_, coords(c_), 270, 15)
f['alt'] = 'a coordinate grid with a circle below the x-axis; its center is at (5, −3), and the circle touches the x-axis at one point'
FIGS['c2'] = f

# challenge 3: three corners of a rectangle
A_, B_, C_ = C3['a'], C3['b'], C3['c']; D_ = (A_[0], C_[1])
f = plane((-1, 9), (-1, 11), u=20)
f['polys'].append(dict(pts=[P(A_), P(B_), P(C_), P(D_)], cls='tile'))
dot(f, A_, coords(A_), 270, 16, dx=10); dot(f, B_, coords(B_), 270); dot(f, C_, coords(C_), 90)
f['alt'] = 'a coordinate grid with a rectangle; three of its corners are marked at (1, 2), (7, 2) and (7, 10)'
FIGS['c3'] = f
del f

# extra cases for the browser test of the typed-answer grader
TEST = dict(grader=[
    ('-6', ['-6'], True), ('−6', ['-6'], True), ('-6.0', ['-6'], True), ('6', ['-6'], False), ('-2', ['-6'], False),
    ('-1', ['-1'], True), ('1', ['-1'], False), ('16', ['16'], True), ('4', ['16'], False), ('27', ['27'], True), ('27.0', ['27'], True), ('54', ['27'], False),
], not_accepted=[('f0_2', '2'), ('f1_1', '6'), ('f2_1', '4'), ('f3_1', '4'), ('f4_3', '14'), ('f5_0', '54')])
# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for coordinate geometry and conics',
    chip='COORDINATE GEOMETRY, CONICS',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>a point is a pair of numbers, so a question about a figure in the plane becomes arithmetic with coordinates.</strong> '
               r'A distance comes from the Pythagorean theorem, a midpoint is an average, and the equation of a circle, a parabola or an ellipse shows where its center or its vertex is. '
               r'When a question has no figure, a quick sketch often shows which rule fits and whether an answer is reasonable. '
               r'Each question asks you to choose the rule, and the signs of the coordinates are the detail to check.</p>'),
    note3='There is no time limit here. Plot the points in a quick sketch when a question does not give a figure. '
          'One question is multiple choice, because its answer is a point.',
    ask='Before you compute, sketch the points or the curve and decide which rule connects what is given to what is asked. '
        'Then check the sign of each coordinate.',
    calc='These questions can be worked by hand. Graphing an equation in the calculator is one way to check a center, a vertex or an intercept.',
    second_ideas='a line through a midpoint, a radius that reaches an axis, a diagonal that is also a diameter, '
                 'a vertex and one more point, a constant that sets a radius, two moves in a row',
    shape='Before I read a center or a vertex from an equation, I ______.',
    next_time='an equation has a squared term in parentheses',
    links=[
        'For more practice with circles in the plane, see ' + link('test-prep/sat/SAT-Math-8-Circle-Equations.html', 'SAT Math: Circle Equations')
        + '. For parabolas, see ' + link('test-prep/sat/SAT-Math-2-Quadratics.html', 'SAT Math: Quadratics'),
        'For slope and the equation of a line, see ' + link('test-prep/act/ACT-Math-Algebra-and-Functions.html', 'ACT Math: Algebra and Functions')
        + '. For a list of geometry formulas, see ' + link('test-prep/act/ACT-Geometry-Review.html', 'ACT Math: Geometry Review'),
    ],
    page_css='\n.fig .grid { fill: #DDD3BC; stroke: none; }\n.fig .tip { fill: #2D2D2D; stroke: none; }',
    report_css='.fig .grid{fill:#DDD3BC;stroke:none}.fig .tip{fill:#2D2D2D;stroke:none}',
    gone=('Similar Figures', 'Ratios, Rates', 'Official extra reps'),
)
# keeps two stacked fractions on neighbouring lines from touching (a margin below a formula would lift it off the line of text)
PAGE['page_css'] = PAGE.get('page_css', '') + '\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }'
PAGE['report_css'] = PAGE.get('report_css', '') + 'mjx-container[jax="SVG"] > svg{margin-top:4px}'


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
