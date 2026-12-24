#!/usr/bin/env python3
"""Builds ACT-Math-Polygons-Circles-and-Solids.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_polygons_circles_solids.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_triangles_similar_figures.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_polygons_circles_solids.py imports this file and recomputes the answer key and the figures.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - every figure is drawn to scale by the shell's geometry-figure renderer from coordinates that are computed here
    from the lengths and angles in the question, so a figure and the numbers in its question cannot drift apart;
  - curved edges that the renderer has no shape for (a sector, the rim of a cylinder) are drawn as many short straight pieces.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Polygons, Circles and Solids'
KEY = 'act-polygons-circles-solids-sheet:rule'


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
# Each figure is drawn to scale from these numbers, and the text of its question uses the same numbers.
QUAD = dict(pb=9, ph=4, ps=5, t1=5, t2=11, th=4)              # Rule 1: a parallelogram (base, height, slanted side) and a trapezoid (parallel sides, height)
LSH = dict(w=10, h=8, cw=4, ch=3)                             # Rule 2: a 10 by 8 rectangle with a 4 by 3 corner removed
INSQ = dict(s=8)                                              # Rule 2: a circle inside a square
HEX = dict(n=6)                                               # Rule 3: a regular hexagon with one side extended (beside a pentagon cut into triangles)
CIRC = dict(r=5)                                              # Rule 4: a circle and one radius
SECT = dict(r=6, deg=60)                                      # Rule 5: a shaded sector
BOX = dict(l=5, w=3, h=4)                                     # Rule 6: a box
CYL = dict(r=3, h=8)                                          # Rule 6: a cylinder; Rule 8 shows its surface laid flat
INSC = dict(central=80)                                       # Rule 7: a central angle and an inscribed angle on the same arc
S1 = dict(top=7, bottom=25, leg=15)                           # step 1: an isosceles trapezoid
S2 = dict(w=6, h=4)                                           # step 2: a window, a rectangle with a semicircle on top
S3 = dict(apex=130, w=8, wall=5)                              # step 3: a pentagon with two right angles
S5 = dict(r=12, deg=150)                                      # step 5: a shaded sector
S6 = dict(d=10, h=6)                                          # step 6: a cylinder labeled with its diameter
S7 = dict(central=110)                                        # step 7: a central angle and an inscribed angle
B1 = dict(w=14, h=9, cw=6, ch=4)                              # skill B1: a rectangle with a corner removed
P4 = dict(base=15, side=13, foot=5)                           # practice 4: a parallelogram with a dashed height
P5 = dict(w=12, h=6)                                          # practice 5: two circles inside a rectangle
P8 = dict(ac=30, bc=40)                                       # practice 8: a triangle on a diameter
C1 = dict(s=8)                                                # challenge 1: a square inside a circle
C2 = dict(s=6)                                                # challenge 2: a regular hexagon
C3 = dict(r=6)                                                # challenge 3: a right angle at the center
C6 = dict(r=8, pt=15)                                         # challenge 6: a tangent segment

# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Questions about polygons, circles and solids belong to the Geometry reporting category, which ACT lists at $17$ to $20$ percent of the scored math questions. '
    r'The description that ACT publishes for that category names surface area and volume measurements, the composition of objects, and solving for missing values in circles and other figures. '
    r'This sheet covers six skills that these questions often use: the area and perimeter of four-sided figures, composite figures, the angles of a polygon, '
    r'the circumference and area of a circle, arcs and sectors, and the volume of prisms and cylinders. Two less common skills complete the list: central and inscribed angles, '
    r'and surface area together with the volume of cones, pyramids and spheres. ACT states that knowledge of basic formulas is assumed and that recall of complex formulas is not required, '
    r'so the starred formulas are worth knowing from memory. ACT’s directions also say that figures are not necessarily drawn to scale, so work from the numbers and marks in a figure, not from how it looks. '
    r'As you practice, start by identifying the question type. Then decide which formula connects what is given to what is asked, '
    r'and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Area and perimeter of rectangles, parallelograms and trapezoids',
           r'Perimeter is the distance around a figure, and area is the space inside it. For each of these figures the area comes from a base and a height, '
           r'and the height is perpendicular to the base.',
           '<div class="fbox">\n'
           + frow('rectangle', r'$A = lw$ and $P = 2l + 2w$')
           + frow('square', r'with side $s$, $A = s^2$ and $P = 4s$')
           + frow('parallelogram', r'$A = bh$, where the height $h$ is perpendicular to the base $b$')
           + frow('trapezoid', r'$A = \dfrac{1}{2}(b_1 + b_2)h$, where $b_1$ and $b_2$ are the parallel sides')
           + frow('units', 'a perimeter is in units of length, and an area is in square units')
           + '</div>\n'
           + '<div class="fig-row">' + figslot('r_para') + figslot('r_trap') + '</div>\n'
           + ex('A', r'A rectangle is $12$ feet long and $7$ feet wide. Its perimeter is $2 \cdot 12 + 2 \cdot 7 = 38$ feet, and its area is $12 \cdot 7 = 84$ square feet.')
           + ex('B', r'The parallelogram in the figure above has a base of $9$, a height of $4$ and slanted sides of $5$. Its area is $9 \cdot 4 = 36$, and its perimeter is $2 \cdot 9 + 2 \cdot 5 = 28$.')
           + ex('C', r'The trapezoid in the figure above has parallel sides of $5$ and $11$ and a height of $4$. Its area is $\dfrac{1}{2}(5 + 11) \cdot 4 = 32$.')
           + ex('D', r'A square has a perimeter of $36$. Each side is $\dfrac{36}{4} = 9$, so its area is $9^2 = 81$.')
           + ex('E', r'A rectangle has an area of $96$ and a length of $12$. Its width is $\dfrac{96}{12} = 8$, so its perimeter is $2 \cdot 12 + 2 \cdot 8 = 40$.')
           + ex('F', r'The length of a rectangle is $3$ more than twice its width $w$, and its perimeter is $42$. Then $2w + 2(2w + 3) = 42$, so $6w + 6 = 42$ and $w = 6$. The length is $2 \cdot 6 + 3 = 15$, and the area is $6 \cdot 15 = 90$.')
           + note(r'The area of a trapezoid is the average of the two parallel sides, times the height. In the figure above, the average of $5$ and $11$ is $8$, and $8 \cdot 4 = 32$.'))
    + rule(2, 'Composite figures',
           r'A composite figure is made of simpler pieces. Find its area by adding the pieces, or by subtracting a piece that was removed from a larger figure. '
           r'For a perimeter, add only the edges on the outside.',
           '<div class="fbox">\n'
           + frow('add', 'split the figure into rectangles, triangles and parts of circles, then add their areas')
           + frow('subtract', 'the area of a shaded region is the area of the whole figure minus the area of the part that is not shaded')
           + frow('missing sides', 'in a figure with only right angles, find an unlabeled side by adding or subtracting the sides that are parallel to it')
           + frow('perimeter', 'add only the edges on the outside. An edge where two pieces meet is inside the figure, so it is not part of the perimeter')
           + '</div>\n'
           + figslot('r_L')
           + ex('A', r'The figure above is a rectangle that is $10$ by $8$ with a $4$ by $3$ corner removed. By subtraction, its area is $10 \cdot 8 - 4 \cdot 3 = 68$.')
           + ex('B', r'The dashed line splits the same figure into a rectangle that is $10$ by $5$ and a rectangle that is $6$ by $3$. By addition, its area is $10 \cdot 5 + 6 \cdot 3 = 68$.')
           + ex('C', r'The two unlabeled sides of the figure are $10 - 4 = 6$ and $8 - 3 = 5$. Its perimeter is $10 + 5 + 4 + 3 + 6 + 8 = 36$, the same as the perimeter of the full rectangle.')
           + figslot('r_insq')
           + ex('D', r'In the second figure, a circle touches all four sides of a square with sides of $8$. The radius of the circle is $4$, so the shaded area is $8^2 - \pi \cdot 4^2 = 64 - 16\pi$, which is about $13.7$.')
           + ex('E', r'A garden that is $20$ feet by $12$ feet is surrounded by a walkway $2$ feet wide. The outer rectangle is $24$ feet by $16$ feet, so the area of the walkway is $24 \cdot 16 - 20 \cdot 12 = 144$ square feet.')
           + note(r'A walkway or a frame adds its width on both sides, so each dimension grows by twice the width. In Example E, $20 + 2 \cdot 2 = 24$.'))
    + rule(3, 'Angles in polygons',
           r'A polygon with $n$ sides can be cut into $n - 2$ triangles, so its interior angles add to $(n - 2) \cdot 180^\circ$. '
           r'In a regular polygon, all sides are equal and all angles are equal.',
           '<div class="fbox">\n'
           + frow('angle sum', r'the interior angles of a polygon with $n$ sides add to $(n - 2) \cdot 180^\circ$')
           + frow('common sums', r'quadrilateral $360^\circ$, pentagon $540^\circ$, hexagon $720^\circ$, octagon $1{,}080^\circ$')
           + frow('regular polygon', r'each interior angle is $\dfrac{(n - 2) \cdot 180^\circ}{n}$')
           + frow('exterior angles', r'with one exterior angle at each vertex, the exterior angles of a polygon add to $360^\circ$. In a regular polygon each one is $\dfrac{360^\circ}{n}$')
           + frow('parallelogram', r'opposite angles are equal, and two angles next to each other add to $180^\circ$')
           + '</div>\n'
           + '<div class="fig-row">' + figslot('r_pent') + figslot('r_hex') + '</div>\n'
           + ex('A', r'The pentagon in the figure above is cut into $3$ triangles, so its angles add to $3 \cdot 180^\circ = 540^\circ$.')
           + ex('B', r'A regular hexagon has an angle sum of $(6 - 2) \cdot 180^\circ = 720^\circ$, so each interior angle is $\dfrac{720^\circ}{6} = 120^\circ$. Each exterior angle is $180^\circ - 120^\circ = 60^\circ$, as the figure shows.')
           + ex('C', r'Each exterior angle of a regular octagon is $\dfrac{360^\circ}{8} = 45^\circ$, so each interior angle is $180^\circ - 45^\circ = 135^\circ$.')
           + ex('D', r'Each interior angle of a regular polygon measures $150^\circ$. Each exterior angle is $180^\circ - 150^\circ = 30^\circ$, so the polygon has $\dfrac{360}{30} = 12$ sides.')
           + ex('E', r'Three angles of a quadrilateral measure $80^\circ$, $95^\circ$ and $110^\circ$. The fourth measures $360^\circ - 80^\circ - 95^\circ - 110^\circ = 75^\circ$.')
           + ex('F', r'One angle of a parallelogram measures $70^\circ$. The angle across from it is also $70^\circ$, and each of the other two is $180^\circ - 70^\circ = 110^\circ$.')
           + note(r'To find the number of sides of a regular polygon from one of its angles, work with the exterior angle. It divides evenly into $360^\circ$.'))
    + rule(4, 'Circumference and area of a circle',
           r'The measurements of a circle all come from its radius. The diameter is twice the radius, the circumference is the distance around the circle, and the area is the space inside it.',
           '<div class="fbox">\n'
           + frow('diameter', r'$d = 2r$')
           + frow('circumference', r'$C = 2\pi r$, which is also $\pi d$')
           + frow('area', r'$A = \pi r^2$')
           + frow('working backward', r'from a circumference, divide by $2\pi$ to get the radius. From an area, divide by $\pi$ and take the square root')
           + frow('exact or decimal', r'an answer such as $25\pi$ is exact. For a decimal, use the $\pi$ key of a calculator, or $3.14$ for an estimate')
           + '</div>\n'
           + figslot('r_circ')
           + ex('A', r'The circle in the figure above has a radius of $5$. Its circumference is $2\pi \cdot 5 = 10\pi$, which is about $31.4$, and its area is $\pi \cdot 5^2 = 25\pi$, which is about $78.5$.')
           + ex('B', r'A circle has a diameter of $12$. Its radius is $6$, so its area is $\pi \cdot 6^2 = 36\pi$, and its circumference is $12\pi$.')
           + ex('C', r'A circle has an area of $49\pi$. Then $r^2 = 49$ and $r = 7$, so its circumference is $2\pi \cdot 7 = 14\pi$.')
           + ex('D', r'A circle has a circumference of $20\pi$. Then $2\pi r = 20\pi$ and $r = 10$, so its area is $\pi \cdot 10^2 = 100\pi$.')
           + ex('E', r'A wheel has a diameter of $2$ feet. In one turn it rolls a distance equal to its circumference, $2\pi$ feet, so in $50$ turns it rolls $50 \cdot 2\pi = 100\pi$ feet, which is about $314$ feet.')
           + ex('F', r'A semicircle has a radius of $4$. Its area is $\dfrac{1}{2} \cdot \pi \cdot 4^2 = 8\pi$. Its curved edge is half of a circumference, $\dfrac{1}{2} \cdot 2\pi \cdot 4 = 4\pi$, and its straight edge is a diameter, $8$.')
           + note(r'Check whether a question gives the radius or the diameter before you use a formula. The area formula uses the radius.'))
    + rule(5, 'Arcs and sectors',
           r'An arc is a part of the circumference, and a sector is a slice of the circle between two radii. '
           r'Each is a fraction of the whole circle, and the fraction is the central angle over $360^\circ$.',
           '<div class="fbox">\n'
           + frow('the fraction', r'a central angle of $x^\circ$ cuts off $\dfrac{x}{360}$ of the circle')
           + frow('arc length', r'$\dfrac{x}{360} \cdot 2\pi r$')
           + frow('sector area', r'$\dfrac{x}{360} \cdot \pi r^2$')
           + frow('arc measure', 'the measure of an arc, in degrees, equals its central angle. The length of an arc is a distance, so it depends on the radius')
           + frow('working backward', r'divide an arc length by the circumference, or a sector area by the area of the circle, to get the fraction. Multiply the fraction by $360^\circ$ to get the central angle')
           + '</div>\n'
           + figslot('r_sector')
           + ex('A', r'The shaded sector in the figure above has a central angle of $60^\circ$ in a circle with a radius of $6$. The fraction is $\dfrac{60}{360} = \dfrac{1}{6}$, so the arc length is $\dfrac{1}{6} \cdot 12\pi = 2\pi$, and the area of the sector is $\dfrac{1}{6} \cdot 36\pi = 6\pi$.')
           + ex('B', r'A circle has a radius of $8$. A central angle of $90^\circ$ cuts off $\dfrac{90}{360} = \dfrac{1}{4}$ of the circle: an arc of length $\dfrac{1}{4} \cdot 16\pi = 4\pi$, and a sector with an area of $\dfrac{1}{4} \cdot 64\pi = 16\pi$.')
           + ex('C', r'An arc of length $5\pi$ lies on a circle with a radius of $10$. The circumference is $20\pi$, so the arc is $\dfrac{5\pi}{20\pi} = \dfrac{1}{4}$ of the circle, and its central angle is $\dfrac{1}{4} \cdot 360^\circ = 90^\circ$.')
           + ex('D', r'A sector has an area of $12\pi$ in a circle with a radius of $6$. The area of the circle is $36\pi$, so the sector is $\dfrac{12\pi}{36\pi} = \dfrac{1}{3}$ of the circle, and its central angle is $\dfrac{1}{3} \cdot 360^\circ = 120^\circ$.')
           + ex('E', r'A pizza with a diameter of $16$ inches is cut into $8$ equal slices. The radius is $8$ inches, so each slice has an area of $\dfrac{64\pi}{8} = 8\pi$ square inches, which is about $25.1$, and a crust of length $\dfrac{16\pi}{8} = 2\pi$ inches.')
           + ex('F', r'An arc measures $100^\circ$. The rest of the circle is an arc that measures $360^\circ - 100^\circ = 260^\circ$.')
           + note(r'Find the fraction first. The same fraction gives the arc length from the circumference and the sector area from the area of the circle.'))
    + rule(6, 'Volume of prisms and cylinders',
           r'A prism or a cylinder has the same cross-section from bottom to top, so its volume is the area of its base times its height.',
           '<div class="fbox">\n'
           + frow('the idea', r'$V = Bh$, where $B$ is the area of the base')
           + frow('box', r'$V = l w h$. A box is also called a rectangular prism')
           + frow('cube', r'$V = s^3$')
           + frow('cylinder', r'$V = \pi r^2 h$')
           + frow('triangular prism', 'the base is a triangle. Find its area, then multiply by the length of the prism')
           + frow('units', 'a volume is in cubic units')
           + '</div>\n'
           + '<div class="fig-row">' + figslot('r_box') + figslot('r_cyl') + '</div>\n'
           + ex('A', r'The box in the figure above is $5$ by $3$ by $4$. Its volume is $5 \cdot 3 \cdot 4 = 60$.')
           + ex('B', r'The cylinder in the figure above has a radius of $3$ and a height of $8$. Its volume is $\pi \cdot 3^2 \cdot 8 = 72\pi$, which is about $226$.')
           + ex('C', r'A cube has sides of $4$. Its volume is $4^3 = 64$. A cube with a volume of $125$ has sides of $5$, because $5^3 = 125$.')
           + ex('D', r'A prism is $10$ long, and its base is a right triangle with legs of $6$ and $8$. The area of the base is $\dfrac{1}{2} \cdot 6 \cdot 8 = 24$, so the volume is $24 \cdot 10 = 240$.')
           + ex('E', r'A box has a volume of $180$, and its base is $6$ by $5$. Its height is $\dfrac{180}{6 \cdot 5} = 6$.')
           + ex('F', r'A cylinder has a diameter of $10$ and a height of $4$. Its radius is $5$, so its volume is $\pi \cdot 5^2 \cdot 4 = 100\pi$.')
           + note(r'In the volume of a cylinder, the radius is squared and the height is not. Doubling the radius multiplies the volume by $4$, and doubling the height multiplies it by $2$.'))
    + rule(7, 'Central and inscribed angles',
           r'A central angle has its vertex at the center of a circle. An inscribed angle has its vertex on the circle. '
           r'When the two angles cut off the same arc, the inscribed angle is half of the central angle.',
           '<div class="fbox">\n'
           + frow('central angle', 'a central angle equals the measure of its arc')
           + frow('inscribed angle', 'an inscribed angle equals half the measure of its arc, so it is half of the central angle on the same arc')
           + frow('semicircle', 'an angle inscribed in a semicircle is a right angle. A triangle with a diameter as one side and its third vertex on the circle is a right triangle')
           + frow('radii', 'all radii of a circle are equal, so two radii and the chord between their ends make an isosceles triangle')
           + frow('tangent', 'a tangent line touches the circle at one point, and it is perpendicular to the radius at that point')
           + '</div>\n'
           + figslot('r_insc')
           + ex('A', r'In the figure above, the central angle $\angle AOB$ measures $80^\circ$, so arc $AB$ measures $80^\circ$. The inscribed angle $\angle ACB$ cuts off the same arc, so it measures $\dfrac{80^\circ}{2} = 40^\circ$.')
           + ex('B', r'An inscribed angle measures $35^\circ$. The arc that it cuts off measures $2 \cdot 35^\circ = 70^\circ$.')
           + ex('C', r'Segment $\overline{AB}$ is a diameter of a circle, and $C$ is another point on the circle. Then $\angle ACB$ is a right angle. If $\angle CAB$ measures $25^\circ$, then $\angle CBA$ measures $90^\circ - 25^\circ = 65^\circ$.')
           + ex('D', r'Two radii of a circle meet at an angle of $100^\circ$. The triangle that they make with the chord between their ends is isosceles, so each of its other angles is $\dfrac{180^\circ - 100^\circ}{2} = 40^\circ$.')
           + ex('E', r'A tangent line touches a circle with a radius of $5$ at the point $T$. A point $P$ on the tangent line is $12$ from $T$. The radius to $T$ meets the tangent at a right angle, so the distance from $P$ to the center is $\sqrt{5^2 + 12^2} = \sqrt{169} = 13$.')
           + note(r'To tell the two kinds of angle apart, find the vertex. At the center, the angle equals its arc. On the circle, the angle is half of its arc.'),
           star=False)
    + rule(8, 'Surface area, and the volume of cones, pyramids and spheres',
           r'The surface area of a solid is the total area of its outside faces. A cone or a pyramid holds one third of the volume of the cylinder or the prism with the same base and height.',
           '<div class="fbox">\n'
           + frow('surface of a box', r'$2lw + 2lh + 2wh$, from three pairs of matching faces')
           + frow('surface of a cube', r'$6s^2$')
           + frow('surface of a cylinder', r'$2\pi r^2 + 2\pi rh$, from two circles and a side that unrolls into a rectangle')
           + frow('cone or pyramid', r'$V = \dfrac{1}{3}Bh$, where $B$ is the area of the base. For a cone, $V = \dfrac{1}{3}\pi r^2 h$')
           + frow('sphere', r'$V = \dfrac{4}{3}\pi r^3$')
           + frow('scale', r'when each length of a solid is multiplied by $k$, its surface area is multiplied by $k^2$ and its volume by $k^3$')
           + '</div>\n'
           + figslot('r_net')
           + ex('A', r'A box is $5$ by $3$ by $4$. Its faces have areas of $15$, $20$ and $12$, and there are two of each, so its surface area is $2 \cdot 15 + 2 \cdot 20 + 2 \cdot 12 = 94$.')
           + ex('B', r'A cube has sides of $4$. Each face has an area of $16$, so its surface area is $6 \cdot 16 = 96$.')
           + ex('C', r'The figure above shows the surface of a closed cylinder with a radius of $3$ and a height of $8$, laid flat. The two circles have a total area of $2 \cdot \pi \cdot 3^2 = 18\pi$. The side unrolls into a rectangle that is $6\pi$ by $8$, with an area of $48\pi$. The surface area is $18\pi + 48\pi = 66\pi$.')
           + ex('D', r'A cone has a radius of $3$ and a height of $4$. Its volume is $\dfrac{1}{3} \cdot \pi \cdot 3^2 \cdot 4 = 12\pi$.')
           + ex('E', r'A sphere has a radius of $6$. Its volume is $\dfrac{4}{3} \cdot \pi \cdot 6^3 = 288\pi$.')
           + ex('F', r'A pyramid has a square base with sides of $6$ and a height of $4$. Its volume is $\dfrac{1}{3} \cdot 6^2 \cdot 4 = 48$.')
           + note(r'ACT states that recall of complex formulas is not required. A question about a cone, a pyramid or a sphere often prints the formula that it needs, so read the question for a formula before you rely on memory.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'using a slanted side as the height', r'A parallelogram has a base of $9$, slanted sides of $5$ and a height of $4$. Its area is $9 \cdot 4 = 36$, not $9 \cdot 5 = 45$. The height is perpendicular to the base.')
    + mistake(2, 'counting an inside edge in a perimeter', r'A rectangle that is $10$ by $6$ has a semicircle attached along one side of $6$. The curved edge is $3\pi$ long, so the perimeter of the whole figure is $10 + 10 + 6 + 3\pi$, not $10 + 10 + 6 + 6 + 3\pi$. The side where the two pieces meet is inside the figure.')
    + mistake(3, 'forgetting to subtract 2 in the angle sum', r'The angles of a hexagon add to $(6 - 2) \cdot 180^\circ = 720^\circ$, not $6 \cdot 180^\circ = 1{,}080^\circ$. A hexagon is cut into $4$ triangles, not $6$.')
    + mistake(4, 'using the diameter as the radius', r'A circle with a diameter of $10$ has a radius of $5$, so its area is $\pi \cdot 5^2 = 25\pi$, not $\pi \cdot 10^2 = 100\pi$.')
    + mistake(5, 'switching the circumference and area formulas', r'For a radius of $6$, the circumference is $2\pi \cdot 6 = 12\pi$ and the area is $\pi \cdot 6^2 = 36\pi$. A circumference is a length, so its formula has $r$. An area has $r^2$.')
    + mistake(6, 'giving the arc measure when the question asks for the arc length', r'In a circle with a radius of $8$, an arc with a central angle of $90^\circ$ measures $90^\circ$, but its length is $\dfrac{1}{4} \cdot 16\pi = 4\pi$. A length depends on the radius.')
    + mistake(7, 'doubling an inscribed angle that should be halved', r'A central angle of $80^\circ$ and an inscribed angle cut off the same arc. The inscribed angle is $40^\circ$, not $160^\circ$. The inscribed angle is the smaller of the two.')
    + mistake(8, 'doubling the volume when each side is doubled', r'A box that is $2$ by $3$ by $4$ has a volume of $24$. Doubling each side gives a box that is $4$ by $6$ by $8$, with a volume of $192$. That is $8$ times the volume, not $2$ times, because $2^3 = 8$.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'
# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Area and perimeter of rectangles, parallelograms and trapezoids',
         rule=r'parallelogram: $A = bh$ &nbsp;·&nbsp; trapezoid: $A = \dfrac{1}{2}(b_1 + b_2)h$',
         say='Find the base and the height that goes with it. If the height is not given, look for a right triangle that contains it.',
         fig='s1',
         prob=r'In the trapezoid above, the parallel sides are $7$ and $25$, and each of the other two sides is $15$. What is the height of the trapezoid? What is its area?',
         sol=r'<strong>Given:</strong> parallel sides of $7$ and $25$, and two slanted sides of $15$.<br><strong>Step 1: find the base of the right triangle.</strong> The longer parallel side extends past the shorter one by $25 - 7 = 18$, split evenly between the two ends, so the dashed height cuts off a right triangle with a base of $\dfrac{18}{2} = 9$.<br><strong>Step 2: find the height.</strong> $\sqrt{15^2 - 9^2} = \sqrt{144} = 12$.<br><strong>Step 3: find the area.</strong> $\dfrac{1}{2}(7 + 25) \cdot 12 = 192$.',
         trap=r'Using the slanted side as the height: $\dfrac{1}{2}(7 + 25) \cdot 15 = 240$. The height is perpendicular to the parallel sides, and it is shorter than the slanted side.',
         micro=dict(q=r'A parallelogram has a base of $12$ and a height of $5$. Its area is', accept=['60'],
                    exp=r'$12 \cdot 5 = 60$.')),
    dict(ess=True, name='Rule 2: Composite figures',
         rule=r'add the pieces, or subtract what was removed &nbsp;·&nbsp; a perimeter uses only the outside edges',
         say='Name the pieces before you compute. For a perimeter, trace the outside edge and list each part once.',
         fig='s2',
         prob=r'The window above is a rectangle that is $6$ feet wide and $4$ feet tall, with a semicircle on top. What is the area of the window? What is its perimeter?',
         sol=r'<strong>Given:</strong> a rectangle that is $6$ feet by $4$ feet, and a semicircle whose diameter is the top side of the rectangle.<br><strong>Step 1: name the pieces.</strong> A rectangle, and half of a circle with a radius of $\dfrac{6}{2} = 3$ feet.<br><strong>Step 2: add the areas.</strong> $6 \cdot 4 + \dfrac{1}{2} \cdot \pi \cdot 3^2$ $= 24 + 4.5\pi$, which is about $38.1$ square feet.<br><strong>Step 3: trace the outside edge.</strong> It has two sides of $4$, the bottom of $6$, and half of a circumference: $\dfrac{1}{2} \cdot 2\pi \cdot 3 = 3\pi$.<br><strong>Step 4: add the edges.</strong> $4 + 6 + 4 + 3\pi = 14 + 3\pi$, which is about $23.4$ feet.',
         trap=r'Adding the top side of the rectangle to the perimeter. That side is inside the window, where the rectangle meets the semicircle, so it is not part of the outside edge.',
         micro=dict(q=r'A square with sides of $10$ has a square hole with sides of $4$ cut from it. The area that remains is', accept=['84'],
                    exp=r'$10^2 - 4^2 = 100 - 16 = 84$.')),
    dict(ess=True, name='Rule 3: Angles in polygons',
         rule=r'the angles of a polygon with $n$ sides add to $(n - 2) \cdot 180^\circ$',
         say='Count the sides, find the angle sum, then subtract the angles you know.',
         fig='s3',
         prob=r'In the pentagon above, two angles are right angles, one angle measures $130^\circ$, and the other two angles each measure $x^\circ$. What is the value of $x$?',
         sol=r'<strong>Given:</strong> a pentagon with two right angles, an angle of $130^\circ$ and two angles of $x^\circ$.<br><strong>Step 1: find the angle sum.</strong> $(5 - 2) \cdot 180^\circ = 540^\circ$.<br><strong>Step 2: write the equation.</strong> $90 + 90 + 130 + 2x = 540$.<br><strong>Step 3: solve.</strong> $2x = 230$, so $x = 115$.',
         trap=r'Using $360^\circ$ for the angle sum. That is the sum for a figure with four sides. A pentagon has five sides, so its angles add to $540^\circ$.',
         micro=dict(q=r'The sum of the interior angles of a polygon with $7$ sides, in degrees, is', accept=['900'],
                    exp=r'$(7 - 2) \cdot 180^\circ = 900^\circ$.')),
    dict(ess=True, name='Rule 4: Circumference and area of a circle',
         rule=r'$C = 2\pi r$ &nbsp;·&nbsp; $A = \pi r^2$',
         say='Find the radius first. The other measurements of the circle follow from it.',
         prob=r'A circular garden has a circumference of $18\pi$ meters. What is its radius? What is its area?',
         sol=r'<strong>Given:</strong> a circumference of $18\pi$ meters.<br><strong>Step 1: find the radius.</strong> $2\pi r = 18\pi$, so $r = 9$ meters.<br><strong>Step 2: find the area.</strong> $\pi \cdot 9^2 = 81\pi$ square meters, which is about $254$.',
         trap=r'Using $18$ as the radius. Dividing the circumference by $\pi$ gives the diameter, $18$, and the radius is half of that.',
         micro=dict(q=r'A circle has a diameter of $6$. Its area is $k\pi$. The value of $k$ is', accept=['9'],
                    exp=r'The radius is $3$, and $\pi \cdot 3^2 = 9\pi$, so $k = 9$.')),
    dict(ess=True, name='Rule 5: Arcs and sectors',
         rule=r'a central angle of $x^\circ$ cuts off $\dfrac{x}{360}$ of the circle',
         say='Write the fraction of the circle first. Then take that fraction of the circumference or of the area.',
         fig='s5',
         prob=r'In the circle above, the center is $O$, the radius is $12$, and the shaded sector has a central angle of $150^\circ$. What is the length of arc $AB$? What is the area of the shaded sector?',
         sol=r'<strong>Given:</strong> a radius of $12$ and a central angle of $150^\circ$.<br><strong>Step 1: find the fraction.</strong> $\dfrac{150}{360} = \dfrac{5}{12}$.<br><strong>Step 2: find the arc length.</strong> The circumference is $2\pi \cdot 12 = 24\pi$, and $\dfrac{5}{12} \cdot 24\pi = 10\pi$.<br><strong>Step 3: find the area of the sector.</strong> The area of the circle is $\pi \cdot 12^2 = 144\pi$, and $\dfrac{5}{12} \cdot 144\pi = 60\pi$.',
         trap=r'Dividing the angle by $180^\circ$. A full circle is $360^\circ$, so the fraction is $\dfrac{150}{360}$. Dividing by $180$ would give an arc of $20\pi$, twice the correct length.',
         micro=dict(q=r'A circle has a circumference of $40\pi$. An arc with a central angle of $72^\circ$ has a length of $k\pi$. The value of $k$ is', accept=['8'],
                    exp=r'$\dfrac{72}{360} = \dfrac{1}{5}$, and $\dfrac{1}{5} \cdot 40\pi = 8\pi$, so $k = 8$.')),
    dict(ess=True, name='Rule 6: Volume of prisms and cylinders',
         rule=r'$V = Bh$ &nbsp;·&nbsp; cylinder: $V = \pi r^2 h$',
         say='Find the area of the base, then multiply by the height. For a cylinder, check that you have the radius.',
         fig='s6',
         prob=r'The cylinder above has a diameter of $10$ and a height of $6$. What is its volume? A second cylinder has the same volume and a radius of $10$. What is the height of the second cylinder?',
         sol=r'<strong>Given:</strong> a cylinder with a diameter of $10$ and a height of $6$, and a second cylinder with the same volume and a radius of $10$.<br><strong>Step 1: find the radius.</strong> $\dfrac{10}{2} = 5$.<br><strong>Step 2: find the volume.</strong> $\pi \cdot 5^2 \cdot 6 = 150\pi$.<br><strong>Step 3: set up the second cylinder.</strong> $\pi \cdot 10^2 \cdot h = 150\pi$, so $100h = 150$.<br><strong>Step 4: solve.</strong> $h = 1.5$.<br><strong>Check:</strong> the radius doubled, so the base has $4$ times the area, and the height is $\dfrac{6}{4} = 1.5$.',
         trap=r'Using the diameter in the formula: $\pi \cdot 10^2 \cdot 6 = 600\pi$. The formula uses the radius, which is $5$.',
         micro=dict(q=r'A box is $6$ by $4$ by $5$. Its volume is', accept=['120'],
                    exp=r'$6 \cdot 4 \cdot 5 = 120$.')),
    dict(ess=False, name='Rule 7: Central and inscribed angles',
         rule=r'an inscribed angle is half of the central angle on the same arc',
         say='Find the vertex of each angle. At the center, the angle equals its arc. On the circle, it is half of its arc.',
         fig='s7',
         prob=r'In the circle above, the center is $O$ and $\angle AOB$ measures $110^\circ$. What is the measure of $\angle ACB$? What is the measure of $\angle OAB$?',
         sol=r'<strong>Given:</strong> a central angle of $110^\circ$, and an inscribed angle at $C$ that cuts off the same arc.<br><strong>Step 1: halve the central angle.</strong> $\angle ACB$ measures $\dfrac{110^\circ}{2} = 55^\circ$.<br><strong>Step 2: see the isosceles triangle.</strong> $\overline{OA}$ and $\overline{OB}$ are radii, so $\triangle AOB$ is isosceles, and its angles at $A$ and $B$ are equal.<br><strong>Step 3: find the base angle.</strong> $\angle OAB$ measures $\dfrac{180^\circ - 110^\circ}{2} = 35^\circ$.',
         trap=r'Doubling the central angle to get $220^\circ$ for $\angle ACB$. The inscribed angle is half of the central angle on the same arc, so it is the smaller of the two.',
         micro=dict(q=r'An inscribed angle measures $48^\circ$. The arc that it cuts off measures, in degrees,', accept=['96'],
                    exp=r'The arc is twice the inscribed angle: $2 \cdot 48^\circ = 96^\circ$.')),
    dict(ess=False, name='Rule 8: Surface area, and the volume of cones, pyramids and spheres',
         rule=r'a surface area adds the area of each outside face &nbsp;·&nbsp; cone: $V = \dfrac{1}{3}\pi r^2 h$',
         say='For a surface area, list the faces and find each area. For a cone or a pyramid, keep the one third.',
         prob=r'A closed cylindrical can has a radius of $4$ centimeters and a height of $10$ centimeters. What is its surface area? A cone has the same radius and the same height. What is the volume of the cone?',
         sol=r'<strong>Given:</strong> a radius of $4$ centimeters and a height of $10$ centimeters, for a closed cylinder and for a cone.<br><strong>Step 1: find the two circles.</strong> $2 \cdot \pi \cdot 4^2 = 32\pi$.<br><strong>Step 2: find the side.</strong> It unrolls into a rectangle. Its length is the circumference, $2\pi \cdot 4 = 8\pi$, and its width is the height, so its area is $8\pi \cdot 10 = 80\pi$.<br><strong>Step 3: add.</strong> $32\pi + 80\pi = 112\pi$ square centimeters, which is about $352$.<br><strong>Step 4: find the volume of the cone.</strong> $\dfrac{1}{3} \cdot \pi \cdot 4^2 \cdot 10 = \dfrac{160\pi}{3}$ cubic centimeters, which is about $168$.',
         trap=r'Counting only one circle, which gives $96\pi$. A closed can has a top and a bottom, so its surface has two circles and the side.',
         micro=dict(q=r'A cube has sides of $5$. Its surface area is', accept=['150'],
                    exp=r'Each face has an area of $5^2 = 25$, and $6 \cdot 25 = 150$.')),
]
LAST_STARRED_STEP_INDEX = 5

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Rectangles, parallelograms and trapezoids', items=[
        dict(q=r'A rectangle is $15$ by $8$. Its perimeter is', accept=['46'],
             exp=r'$2 \cdot 15 + 2 \cdot 8 = 46$.'),
        dict(q=r'A parallelogram has a base of $13$, a height of $6$ and slanted sides of $8$. Its area is', accept=['78'],
             exp=r'The area uses the height, not the slanted side: $13 \cdot 6 = 78$.'),
        dict(q=r'A trapezoid has parallel sides of $9$ and $17$ and a height of $5$. Its area is', accept=['65'],
             exp=r'$\dfrac{1}{2}(9 + 17) \cdot 5 = 65$.'),
        dict(q=r'A square has an area of $144$. Its perimeter is', accept=['48'],
             exp=r'Each side is $\sqrt{144} = 12$, so the perimeter is $4 \cdot 12 = 48$.'),
    ]),
    dict(sec='B. Composite figures and polygon angles', items=[
        dict(q=r'Each corner of the figure below is a right angle. The area of the figure is', fig='f_b1', accept=['102'],
             exp=r'Subtract the missing corner from the full rectangle: $14 \cdot 9 - 6 \cdot 4 = 126 - 24 = 102$.'),
        dict(q=r'A photo that is $11$ inches by $14$ inches has a frame $2$ inches wide around it. The area of the frame, in square inches, is', accept=['116'],
             exp=r'The outer rectangle is $15$ inches by $18$ inches, and $15 \cdot 18 - 11 \cdot 14 = 270 - 154 = 116$.'),
        dict(q=r'The sum of the interior angles of an octagon, in degrees, is', accept=['1080'],
             exp=r'$(8 - 2) \cdot 180^\circ = 1{,}080^\circ$.'),
        dict(q=r'Each exterior angle of a regular polygon measures $24^\circ$. The number of sides of the polygon is', accept=['15'],
             exp=r'The exterior angles add to $360^\circ$, so the polygon has $\dfrac{360}{24} = 15$ sides.'),
    ]),
    dict(sec='C. Circles', items=[
        dict(q=r'A circle has a radius of $11$. Its area is $k\pi$. The value of $k$ is', accept=['121'],
             exp=r'$\pi \cdot 11^2 = 121\pi$, so $k = 121$.'),
        dict(q=r'A circle has a circumference of $26\pi$. Its radius is', accept=['13'],
             exp=r'$2\pi r = 26\pi$, so $r = 13$.'),
        dict(q=r'A circle has an area of $225\pi$. Its circumference is $k\pi$. The value of $k$ is', accept=['30'],
             exp=r'$r^2 = 225$, so $r = 15$. The circumference is $2\pi \cdot 15 = 30\pi$, so $k = 30$.'),
        dict(mc=True, q=r'A round table has a diameter of $40$ inches. Which value is closest to the area of the tabletop, in square inches?',
             opts=['$125.7$', '$251.3$', '$1{,}256.6$', '$5{,}026.5$'], correct=2,
             exp=r'The radius is $20$ inches, so the area is $\pi \cdot 20^2 = 400\pi$, which is about $1{,}256.6$. The value $125.7$ is the circumference, $40\pi$, and $5{,}026.5$ uses $40$ as the radius.'),
    ]),
    dict(sec='D. Arcs, sectors and angles in circles', items=[
        dict(q=r'A circle has a radius of $15$. An arc with a central angle of $48^\circ$ has a length of $k\pi$. The value of $k$ is', accept=['4'],
             exp=r'$\dfrac{48}{360} = \dfrac{2}{15}$, and the circumference is $30\pi$. The arc length is $\dfrac{2}{15} \cdot 30\pi = 4\pi$, so $k = 4$.'),
        dict(q=r'A circle has a radius of $9$. A sector with a central angle of $80^\circ$ has an area of $k\pi$. The value of $k$ is', accept=['18'],
             exp=r'$\dfrac{80}{360} = \dfrac{2}{9}$, and the area of the circle is $81\pi$. The area of the sector is $\dfrac{2}{9} \cdot 81\pi = 18\pi$, so $k = 18$.'),
        dict(q=r'An inscribed angle cuts off an arc that measures $130^\circ$. The measure, in degrees, of the inscribed angle is', accept=['65'],
             exp=r'An inscribed angle is half of its arc: $\dfrac{130^\circ}{2} = 65^\circ$.'),
        dict(q=r'An arc of length $4\pi$ lies on a circle with a radius of $18$. The measure, in degrees, of its central angle is', accept=['40'],
             exp=r'The circumference is $36\pi$, and $\dfrac{4\pi}{36\pi} = \dfrac{1}{9}$. The central angle is $\dfrac{1}{9} \cdot 360^\circ = 40^\circ$.'),
    ]),
    dict(sec='E. Solids', items=[
        dict(q=r'A box is $8$ by $7$ by $3$. Its volume is', accept=['168'],
             exp=r'$8 \cdot 7 \cdot 3 = 168$.'),
        dict(q=r'A cylinder has a radius of $6$ and a height of $5$. Its volume is $k\pi$. The value of $k$ is', accept=['180'],
             exp=r'$\pi \cdot 6^2 \cdot 5 = 180\pi$, so $k = 180$.'),
        dict(q=r'A cube has a surface area of $294$. Its volume is', accept=['343'],
             exp=r'Each face has an area of $\dfrac{294}{6} = 49$, so each side is $7$, and the volume is $7^3 = 343$.'),
        dict(q=r'A closed box is $6$ by $5$ by $2$. Its surface area is', accept=['104'],
             exp=r'The faces have areas of $30$, $12$ and $10$, with two of each: $2 \cdot 30 + 2 \cdot 12 + 2 \cdot 10 = 104$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'A rectangular garden is $24$ feet long and $15$ feet wide. Fencing costs $\$6$ per foot. What is the cost of a fence that goes around the garden?',
         options=[r'$\$78$', r'$\$234$', r'$\$360$', r'$\$468$'], correct=3,
         sol=r'<strong>Given:</strong> a rectangle that is $24$ feet by $15$ feet, and a price of $\$6$ per foot.<br><br><strong>Find the perimeter:</strong> $2 \cdot 24 + 2 \cdot 15 = 78$ feet.<br><strong>Multiply by the price:</strong> $78 \cdot 6 = 468$ dollars.',
         trap=r'A fence follows the perimeter, and the cost is the perimeter times the price. Choice A is the perimeter in feet, before the price. Choice B uses $24 + 15 = 39$ feet, half of the perimeter. Choice C is the area of the garden.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'A circle has a circumference of $16\pi$ centimeters. What is the area of the circle, in square centimeters?',
         options=[r'$16\pi$', r'$64\pi$', r'$128\pi$', r'$256\pi$'], correct=1,
         sol=r'<strong>Given:</strong> a circumference of $16\pi$ centimeters.<br><br><strong>Find the radius:</strong> $2\pi r = 16\pi$, so $r = 8$.<br><strong>Find the area:</strong> $\pi \cdot 8^2 = 64\pi$.',
         trap=r'The circumference gives the radius, and the radius gives the area. Choice D uses $16$ as the radius. Choice C multiplies the circumference by the radius, which is twice the area. Choice A repeats the circumference.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'Each interior angle of a regular polygon measures $144^\circ$. How many sides does the polygon have?',
         options=['$6$', '$8$', '$9$', '$10$'], correct=3,
         sol=r'<strong>Given:</strong> a regular polygon with interior angles of $144^\circ$.<br><br><strong>Find the exterior angle:</strong> $180^\circ - 144^\circ = 36^\circ$.<br><strong>Divide it into the full turn:</strong> $\dfrac{360}{36} = 10$ sides.',
         trap=r'The exterior angles add to $360^\circ$, so one exterior angle gives the number of sides. Choice A is a regular hexagon, with angles of $120^\circ$. Choice B is a regular octagon, with angles of $135^\circ$, and choice C has angles of $140^\circ$.'),
    dict(ess=True, type='mc', diff='Medium', fig='p4',
         stem=r'In the parallelogram shown, two sides are $15$ and the other two are $13$. The dashed height meets the bottom side $5$ from a corner. What is the area of the parallelogram?',
         options=['$56$', '$97.5$', '$180$', '$195$'], correct=2,
         sol=r'<strong>Given:</strong> a parallelogram with a base of $15$ and slanted sides of $13$, and a height whose foot is $5$ from a corner.<br><br><strong>Find the height:</strong> the slanted side, the height and the piece of $5$ make a right triangle, so the height is $\sqrt{13^2 - 5^2} = \sqrt{144} = 12$.<br><strong>Find the area:</strong> $15 \cdot 12 = 180$.',
         trap=r'The area of a parallelogram is its base times its height, and the height is not the slanted side. Choice D multiplies the base by the slanted side. Choice B takes half of that product, as if the figure were a triangle. Choice A is the perimeter.'),
    dict(ess=True, type='mc', diff='Medium', fig='p5',
         stem=r'In the figure shown, two circles of the same size fit inside a rectangle that is $12$ by $6$. Each circle touches three sides of the rectangle and the other circle. What is the area of the shaded region?',
         options=[r'$36 - 9\pi$', r'$72 - 18\pi$', r'$72 - 12\pi$', r'$72 - 9\pi$'], correct=1,
         sol=r'<strong>Given:</strong> a rectangle that is $12$ by $6$, with two equal circles inside it.<br><br><strong>Find the radius:</strong> each circle is as tall as the rectangle, so its diameter is $6$ and its radius is $3$.<br><strong>Find the two areas:</strong> the rectangle is $12 \cdot 6 = 72$, and the circles are $2 \cdot \pi \cdot 3^2 = 18\pi$.<br><strong>Subtract:</strong> $72 - 18\pi$, which is about $15.5$.',
         trap=r'The shaded region is the rectangle minus both circles. Choice D subtracts only one circle. Choice C subtracts the two circumferences, $2 \cdot 6\pi$. Choice A is half of the shaded region.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A circle has a radius of $6$ inches. What is the length, in inches, of an arc of the circle with a central angle of $30^\circ$?',
         options=[r'$\pi$', r'$2\pi$', r'$3\pi$', r'$12\pi$'], correct=0,
         sol=r'<strong>Given:</strong> a radius of $6$ inches and a central angle of $30^\circ$.<br><br><strong>Find the fraction:</strong> $\dfrac{30}{360} = \dfrac{1}{12}$.<br><strong>Find the circumference:</strong> $2\pi \cdot 6 = 12\pi$.<br><strong>Take the fraction:</strong> $\dfrac{1}{12} \cdot 12\pi = \pi$.',
         trap=r'An arc length is a fraction of the circumference. Choice D is the whole circumference. Choice C is the area of the sector, $\dfrac{1}{12} \cdot 36\pi$. Choice B divides the angle by $180^\circ$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A cylindrical glass has an inside diameter of $6$ centimeters and an inside height of $10$ centimeters. Which value is closest to the volume of the glass, in cubic centimeters?',
         options=['$283$', '$565$', '$942$', '$1{,}131$'], correct=0,
         sol=r'<strong>Given:</strong> a cylinder with a diameter of $6$ centimeters and a height of $10$ centimeters.<br><br><strong>Find the radius:</strong> $\dfrac{6}{2} = 3$.<br><strong>Find the volume:</strong> $\pi \cdot 3^2 \cdot 10 = 90\pi$, which is about $283$.',
         trap=r'The volume formula uses the radius, and only the radius is squared. Choice D uses the diameter as the radius: $\pi \cdot 6^2 \cdot 10 = 360\pi$. Choice C squares the height in place of the radius: $\pi \cdot 3 \cdot 10^2 = 300\pi$. Choice B doubles the volume, borrowing the $2$ from the circumference formula.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'In a circle, a sector with a central angle of $90^\circ$ has an area of $49\pi$. What is the radius of the circle?',
         options=['$7$', r'$7\sqrt{2}$', '$14$', '$196$'], correct=2,
         sol=r'<strong>Given:</strong> a sector with a central angle of $90^\circ$ and an area of $49\pi$.<br><br><strong>Find the fraction:</strong> $\dfrac{90}{360} = \dfrac{1}{4}$.<br><strong>Find the area of the circle:</strong> $4 \cdot 49\pi = 196\pi$.<br><strong>Find the radius:</strong> $r^2 = 196$, so $r = 14$.',
         trap=r'The sector is one fourth of the circle, so the area of the circle is $196\pi$. Choice D is $r^2$, before the square root. Choice A treats the sector as the whole circle. Choice B divides the angle by $180^\circ$, which gives a circle with an area of $98\pi$.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'The volume of a cone with radius $r$ and height $h$ is $\dfrac{1}{3}\pi r^2 h$. A cone has a base with a diameter of $12$ inches. Its slant height, the distance from its tip to the edge of its base, is $10$ inches. What is the volume of the cone, in cubic inches?',
         options=[r'$96\pi$', r'$120\pi$', r'$288\pi$', r'$360\pi$'], correct=0,
         sol=r'<strong>Given:</strong> the formula for the volume of a cone, a diameter of $12$ inches and a slant height of $10$ inches.<br><br><strong>Find the radius:</strong> $\dfrac{12}{2} = 6$.<br><strong>Find the height:</strong> the radius, the height and the slant height make a right triangle, so the height is $\sqrt{10^2 - 6^2} = \sqrt{64} = 8$.<br><strong>Use the formula:</strong> $\dfrac{1}{3} \cdot \pi \cdot 6^2 \cdot 8 = 96\pi$.',
         trap=r'The formula uses the height of the cone, which is measured straight up from the base, not along the side. Choice B uses the slant height, $10$, as the height. Choice C leaves out the one third, and choice D does both.'),
    dict(ess=False, type='mc', diff='Medium-hard', fig='p8',
         stem=r'In the figure shown, $\overline{AB}$ is a diameter of the circle, and $C$ is a point on the circle. The length of $\overline{AC}$ is $30$, and the length of $\overline{BC}$ is $40$. What is the area of the circle?',
         options=[r'$50\pi$', r'$600\pi$', r'$625\pi$', r'$2{,}500\pi$'], correct=2,
         sol=r'<strong>Given:</strong> a triangle with one side on a diameter and its third vertex on the circle, with sides of $30$ and $40$ that meet at that vertex.<br><br><strong>Find the right angle:</strong> $\angle ACB$ is inscribed in a semicircle, so it is a right angle.<br><strong>Find the diameter:</strong> $\sqrt{30^2 + 40^2} = \sqrt{2{,}500} = 50$.<br><strong>Find the area:</strong> the radius is $25$, so the area is $\pi \cdot 25^2 = 625\pi$.',
         trap=r'The diameter is the hypotenuse of a right triangle, and the area formula uses the radius. Choice D uses the diameter, $50$, as the radius. Choice A is the circumference. Choice B is the area of the triangle, $600$, times $\pi$.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard', fig='c1',
         stem=r'In the figure shown, a square with sides of $8$ is drawn inside a circle, and each corner of the square is on the circle. What is the area of the shaded region, inside the circle and outside the square?',
         options=[r'$64 - 16\pi$', r'$32\pi - 64$', r'$64\pi - 64$', r'$128\pi - 64$'], correct=1,
         sol=r'<strong>Given:</strong> a square with sides of $8$, with its four corners on a circle.<br><br><strong>Step 1: find the diagonal of the square.</strong> $\sqrt{8^2 + 8^2} = \sqrt{128} = 8\sqrt{2}$.<br><strong>Step 2: find the radius.</strong> The diagonal joins two opposite corners and passes through the center, so it is a diameter. The radius is $4\sqrt{2}$.<br><strong>Step 3: find the area of the circle.</strong> $\pi \cdot (4\sqrt{2})^2 = 32\pi$.<br><strong>Step 4: subtract the square.</strong> $32\pi - 8^2 = 32\pi - 64$, which is about $36.5$.',
         trap=r'The corners of the square are on the circle, so the diameter of the circle is the diagonal of the square, not its side. Choice C uses the side, $8$, as the radius, and choice D uses the diagonal as the radius. Choice A fits a circle drawn inside the square, with a radius of $4$.'),
    dict(ess=True, type='mc', diff='Hard', fig='c2',
         stem=r'The regular hexagon shown has sides of $6$. What is the area of the hexagon?',
         options=['$36$', r'$27\sqrt{3}$', '$54$', r'$54\sqrt{3}$'], correct=3,
         sol=r'<strong>Given:</strong> a regular hexagon with sides of $6$.<br><br><strong>Step 1: cut it into triangles.</strong> The three dashed diagonals meet at the center and cut the hexagon into $6$ triangles. Each angle at the center is $\dfrac{360^\circ}{6} = 60^\circ$, and the two sides from the center are equal, so each triangle is equilateral, with sides of $6$.<br><strong>Step 2: find the height of one triangle.</strong> The height splits it into two $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangles with a short leg of $3$, so the height is $3\sqrt{3}$.<br><strong>Step 3: find the area of one triangle.</strong> $\dfrac{1}{2} \cdot 6 \cdot 3\sqrt{3} = 9\sqrt{3}$.<br><strong>Step 4: multiply.</strong> $6 \cdot 9\sqrt{3} = 54\sqrt{3}$, which is about $93.5$.',
         trap=r'A regular hexagon is six equilateral triangles. Choice C uses $3$ as the height of each triangle, which drops the $\sqrt{3}$. Choice B counts only three of the six triangles. Choice A is the perimeter.'),
    dict(ess=True, type='mc', diff='Hard', fig='c3',
         stem=r'In the circle shown, the center is $O$, the radius is $6$, and $\angle AOB$ is a right angle. What is the area of the shaded region between chord $\overline{AB}$ and arc $AB$?',
         options=[r'$9\pi - 18$', '$18$', r'$9\pi$', r'$36\pi - 18$'], correct=0,
         sol=r'<strong>Given:</strong> a radius of $6$ and a central angle of $90^\circ$.<br><br><strong>Step 1: find the sector.</strong> $\dfrac{90}{360} = \dfrac{1}{4}$, and $\dfrac{1}{4} \cdot \pi \cdot 6^2 = 9\pi$.<br><strong>Step 2: find the triangle.</strong> $\triangle AOB$ is a right triangle with two legs of $6$, so its area is $\dfrac{1}{2} \cdot 6 \cdot 6 = 18$.<br><strong>Step 3: subtract.</strong> $9\pi - 18$, which is about $10.3$.',
         trap=r'The shaded region is the sector minus the triangle. Choice C is the whole sector, and choice B is the triangle alone. Choice D subtracts the triangle from the whole circle.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The radius of a cylinder is multiplied by $3$, and its height is cut in half. The volume of the new cylinder is how many times the volume of the original cylinder?',
         options=['$1.5$', '$3$', '$4.5$', '$9$'], correct=2,
         sol=r'<strong>Given:</strong> a radius that is $3$ times as long and a height that is $\dfrac{1}{2}$ as long.<br><br><strong>Step 1: write the new volume.</strong> $\pi (3r)^2 \cdot \dfrac{h}{2}$.<br><strong>Step 2: square the radius.</strong> $(3r)^2 = 9r^2$, so the new volume is $\dfrac{9}{2} \pi r^2 h$.<br><strong>Step 3: compare.</strong> The original volume is $\pi r^2 h$, so the new volume is $\dfrac{9}{2} = 4.5$ times as large.',
         trap=r'The radius is squared in the volume formula, and the height is not. Choice A multiplies by $3$ and by $\dfrac{1}{2}$ without squaring the $3$. Choice D squares the $3$ and leaves out the change in height. Choice B uses only the change in the radius, without squaring it.'),
    dict(ess=True, type='mc', diff='Medium-hard', fig='c5',
         stem=r'In the regular pentagon $ABCDE$ shown, diagonal $\overline{AC}$ is drawn. What is the measure of $\angle BAC$?',
         options=[r'$36^\circ$', r'$54^\circ$', r'$72^\circ$', r'$108^\circ$'], correct=0,
         sol=r'<strong>Given:</strong> a regular pentagon and one of its diagonals.<br><br><strong>Step 1: find an interior angle.</strong> $\dfrac{(5 - 2) \cdot 180^\circ}{5} = 108^\circ$.<br><strong>Step 2: see the isosceles triangle.</strong> In $\triangle ABC$, sides $\overline{AB}$ and $\overline{BC}$ are sides of the pentagon, so they are equal, and the angle between them is $108^\circ$.<br><strong>Step 3: find a base angle.</strong> $\angle BAC$ measures $\dfrac{180^\circ - 108^\circ}{2} = 36^\circ$.',
         trap=r'A diagonal of a regular polygon cuts off an isosceles triangle. Choice D is the interior angle at $B$. Choice C is $180^\circ - 108^\circ$, the sum of the two base angles. Choice B takes half of $108^\circ$, which assumes that the diagonal cuts the angle at $A$ in half.'),
    dict(ess=False, type='mc', diff='Hard', fig='c6',
         stem=r'In the figure shown, $\overline{PT}$ is tangent to the circle at $T$, and $O$ is the center of the circle. The radius of the circle is $8$, and the length of $\overline{PT}$ is $15$. What is the distance from $P$ to the nearest point on the circle?',
         options=['$7$', '$9$', '$15$', '$17$'], correct=1,
         sol=r'<strong>Given:</strong> a radius of $8$ and a tangent segment of $15$.<br><br><strong>Step 1: find the right angle.</strong> The radius $\overline{OT}$ is perpendicular to the tangent at $T$, so $\triangle OTP$ is a right triangle.<br><strong>Step 2: find the distance to the center.</strong> $\sqrt{8^2 + 15^2} = \sqrt{289} = 17$.<br><strong>Step 3: subtract the radius.</strong> The nearest point on the circle is on $\overline{OP}$, a distance of $8$ from $O$, so it is $17 - 8 = 9$ from $P$.',
         trap=r'The nearest point on the circle lies on the segment from $P$ to the center. Choice D is the distance to the center, and choice C is the length of the tangent segment. Choice A subtracts the radius from the tangent segment.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'A trapezoid has parallel sides of $10$ and $16$ and a height of $7$. What is its area?',
         opts=['$33$', '$91$', '$182$', '$1{,}120$'], correct=1,
         exp=r'$\dfrac{1}{2}(10 + 16) \cdot 7 = 91$. The value $182$ leaves out the one half, $33$ adds the three numbers, and $1{,}120$ multiplies them.'),
    dict(q=r'A circle has a radius of $12$. What is the area of a sector of the circle with a central angle of $60^\circ$?',
         opts=[r'$2\pi$', r'$4\pi$', r'$24\pi$', r'$48\pi$'], correct=2,
         exp=r'The sector is $\dfrac{60}{360} = \dfrac{1}{6}$ of the circle, and $\dfrac{1}{6} \cdot 144\pi = 24\pi$. The value $4\pi$ is the length of the arc, $48\pi$ divides the angle by $180^\circ$, and $2\pi$ is one sixth of $12\pi$, half of the circumference.'),
    dict(q=r'A cylinder has a radius of $3$ and a height of $7$. What is its volume?',
         opts=[r'$63\pi$', r'$126\pi$', r'$147\pi$', r'$252\pi$'], correct=0,
         exp=r'$\pi \cdot 3^2 \cdot 7 = 63\pi$. The value $252\pi$ uses the diameter, $6$, as the radius, $147\pi$ squares the height in place of the radius, and $126\pi$ doubles the volume.'),
]

# ───────────────────────── Figures ─────────────────────────
# Every figure is drawn to scale by the shell's geometry-figure renderer. Coordinates are computed here from the lengths
# and angles in the data lists at the top of this file, so a label and the drawing under it cannot drift apart.
DEG = '°'


def pt(x, y):
    return [round(x, 3), round(y, 3)]


def polar(o, deg, r):
    return pt(o[0] + r * math.cos(math.radians(deg)), o[1] + r * math.sin(math.radians(deg)))


def along(a, b, f):
    return pt(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)


def apex(b, c, ab, ac):
    """The third vertex of a triangle above the horizontal base b-c, at distance ab from b and ac from c."""
    d = c[0] - b[0]
    x = (ab * ab - ac * ac + d * d) / (2 * d)
    return pt(b[0] + x, b[1] + math.sqrt(ab * ab - x * x))


def frame(points, w, ml=24, mr=24, mb=24, mt=24, note=None):
    """A figure that holds the points at the largest scale that fits the width, with margins in pixels for the labels."""
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    dx, dy = max(xs) - min(xs), max(ys) - min(ys)
    sc = (w - ml - mr) / dx
    h = math.ceil(dy * sc + mb + mt)
    box = [round(min(xs) - ml / sc, 4), round(min(ys) - mb / sc, 4), round(max(xs) + mr / sc, 4), round(min(ys) - mb / sc + h / sc, 4)]
    f = dict(box=box, w=w, h=h + (22 if note else 0), pad=0)
    if note:
        f['note'] = note
    return f


def seg(a, b, cls=None):
    d = dict(a=a, b=b)
    if cls:
        d['cls'] = cls
    return d


def ang(at, a, b, t=None, r=15, lr=None, **kw):
    """An angle mark at `at` between the rays toward a and b: an arc of radius r pixels and a label lr pixels out."""
    d = dict(at=at, a=a, b=b, r=r)
    if t is not None:
        d['t'] = t
    if lr is not None:
        d['lr'] = lr
    d.update(kw)
    return d


def side(a, b, t, off=13, **kw):
    """A label beside the segment a-b; a positive offset puts it on the left of the direction a to b."""
    d = dict(a=a, b=b, t=t, off=off)
    d.update(kw)
    return d


def letter(p, t, direction, **kw):
    d = dict(p=p, t=t, dir=direction)
    d.update(kw)
    return d


def right(at, a, b, s=9):
    return dict(at=at, a=a, b=b, s=s)


def num(v):
    return ('%g' % v)


def centroid(*ps):
    return pt(sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps))


def arc_pts(c, r, a0, a1, step=4, ry=None):
    """Points along a circle of radius r (or an ellipse that is ry tall) from the angle a0 to the angle a1, in degrees."""
    n = max(2, int(math.ceil(abs(a1 - a0) / step)))
    out = []
    for i in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * i / n)
        out.append(pt(c[0] + r * math.cos(t), c[1] + (r if ry is None else ry) * math.sin(t)))
    return out


def curve(points, cls=None):
    """A curved edge, drawn as short straight pieces."""
    return [seg(points[i], points[i + 1], cls) for i in range(len(points) - 1)]


def hidden(points):
    """A curved edge at the back of a solid: every other piece, dashed."""
    return [seg(points[i], points[i + 1], 'dash') for i in range(0, len(points) - 1, 2)]


def ring(outer, *holes):
    """One polygon for a shaded region with holes: the outline counterclockwise, then a cut in to each hole, around it clockwise, and back."""
    pts = list(outer) + [outer[0]]
    for h in holes:
        pts += list(h) + [h[0], outer[0]]
    return pts


def loop(p):
    return [seg(p[i], p[(i + 1) % len(p)]) for i in range(len(p))]


def circle_box(r):
    return [pt(-r, -r), pt(r, r)]


def regular(n, r, first):
    """The corners of a regular polygon with n sides, centered at the origin, starting at the angle `first` and going counterclockwise."""
    return [polar(pt(0, 0), first + 360.0 * i / n, r) for i in range(n)]


def parallelogram(base, sd, hgt, w=240, labels='rule', foot=None):
    """A parallelogram on a horizontal base with a dashed height from its upper left corner."""
    off = math.sqrt(sd * sd - hgt * hgt)
    a, b, c, d, f0 = pt(0, 0), pt(base, 0), pt(base + off, hgt), pt(off, hgt), pt(off, 0)
    f = frame([a, b, c], w, ml=26, mr=14, mb=28, mt=24 if labels == 'top' else 12)
    f['segs'] = loop([a, b, c, d]) + [seg(d, f0, 'dash')]
    f['rights'] = [right(f0, d, b, 7)]
    if labels == 'rule':
        f['sides'] = [side(a, b, num(base), -14, f=0.62), side(a, d, num(sd), 13), side(f0, d, num(hgt), -11)]
    else:                                                   # the base is labeled on the top side, and the piece of the bottom side to the foot of the height
        f['sides'] = [side(d, c, num(base), 13), side(a, d, num(sd), 13), side(a, f0, num(foot), -14)]
    return f


def trapezoid(top, bottom, hgt=None, leg=None, w=240):
    """An isosceles trapezoid with a dashed height from its upper left corner. Give the height (the rule) or the slanted side (step 1)."""
    lead = (bottom - top) / 2.0
    if hgt is None:
        hgt = math.sqrt(leg * leg - lead * lead)
    a, b, c, d, f0 = pt(0, 0), pt(bottom, 0), pt(bottom - lead, hgt), pt(lead, hgt), pt(lead, 0)
    f = frame([a, b, c], w, ml=26 if leg else 14, mr=26 if leg else 14, mb=28, mt=24)
    f['segs'] = loop([a, b, c, d]) + [seg(d, f0, 'dash')]
    f['rights'] = [right(f0, d, b, 7)]
    f['sides'] = [side(a, b, num(bottom), -14, f=0.6), side(d, c, num(top), 13)]
    if leg:
        f['sides'] += [side(a, d, num(leg), 13), side(b, c, num(leg), -13)]
    else:
        f['sides'].append(side(f0, d, num(hgt), -11))
    return f


def l_shape(d, w=240, split=False):
    """A rectangle with its upper right corner removed. All six corners are right angles."""
    W, H, cw, ch = d['w'], d['h'], d['cw'], d['ch']
    p = [pt(0, 0), pt(W, 0), pt(W, H - ch), pt(W - cw, H - ch), pt(W - cw, H), pt(0, H)]
    f = frame(p, w, ml=28, mr=14, mb=28, mt=12)
    f['polys'] = [dict(pts=p, cls='shade')]
    f['segs'] = loop(p)
    if split:
        f['segs'].append(seg(pt(0, H - ch), p[3], 'dash'))
    f['sides'] = [side(p[0], p[1], num(W), -14), side(p[0], p[5], num(H), 13), side(p[2], p[3], num(cw), -12), side(p[3], p[4], num(ch), -11)]
    return f


def circle_in_square(s, w=180):
    a, b, c, d = pt(0, 0), pt(s, 0), pt(s, s), pt(0, s)
    o, r = pt(s / 2.0, s / 2.0), s / 2.0
    f = frame([a, c], w, ml=14, mr=14, mb=28, mt=12)
    f['polys'] = [dict(pts=ring([a, b, c, d], arc_pts(o, r, 360, 0)), cls='shade')]
    f['segs'] = loop([a, b, c, d])
    f['circles'] = [dict(c=o, r=r)]
    f['sides'] = [side(a, b, num(s), -14)]
    return f


def pentagon_cut(w=190):
    """A pentagon cut into three triangles by the two diagonals from one corner."""
    p = [pt(0, 0), pt(5, 0), pt(6.6, 3.4), pt(2.6, 6), pt(-1.2, 3)]
    f = frame(p, w, ml=14, mr=14, mb=12, mt=12)
    f['segs'] = loop(p) + [seg(p[0], p[2], 'dash'), seg(p[0], p[3], 'dash')]
    f['texts'] = [dict(at=centroid(p[0], p[1], p[2]), t='1'), dict(at=centroid(p[0], p[2], p[3]), t='2'), dict(at=centroid(p[0], p[3], p[4]), t='3')]
    return f


def hexagon_ext(n, w=220):
    """A regular polygon with its bottom side extended to the right: the interior angle and the exterior angle at that corner."""
    v = regular(n, 4, 0)
    lo = min(range(n), key=lambda i: (v[i][1], v[i][0]))               # lower left corner; the bottom side runs to the next corner
    a, b, nxt = v[lo], v[(lo + 1) % n], v[(lo + 2) % n]
    e = pt(b[0] + 3.4, b[1])
    f = frame(v + [e], w, ml=14, mr=14, mb=14, mt=12)
    f['segs'] = loop(v) + [seg(b, e, 'dash')]
    inside, outside = (n - 2) * 180 // n, 360 // n
    f['arcs'] = [ang(b, a, nxt, '%d%s' % (inside, DEG), r=13, lr=31), ang(b, e, nxt, '%d%s' % (outside, DEG), r=20, lr=37, dx=3)]
    return f


def circle_radius(r, w=180, deg=35):
    o = pt(0, 0)
    e = polar(o, deg, r)
    f = frame(circle_box(r), w, ml=12, mr=12, mb=12, mt=12)
    f['circles'] = [dict(c=o, r=r)]
    f['segs'] = [seg(o, e)]
    f['dots'] = [o]
    f['sides'] = [side(o, e, num(r), 12)]
    f['pts'] = [letter(o, 'O', 215)]
    return f


def sector_fig(r, deg, start=0, w=200, letters=False):
    """A circle with a shaded sector between two radii. With letters, the ends of the arc are named B (at `start`) and A."""
    o = pt(0, 0)
    b, a = polar(o, start, r), polar(o, start + deg, r)
    f = frame(circle_box(r), w, ml=24 if letters else 12, mr=24 if letters else 12, mb=12, mt=20 if letters else 12)
    f['polys'] = [dict(pts=[o] + arc_pts(o, r, start, start + deg), cls='shade')]
    f['circles'] = [dict(c=o, r=r)]
    f['segs'] = [seg(o, b), seg(o, a)]
    f['dots'] = [o]
    f['arcs'] = [ang(o, b, a, '%d%s' % (deg, DEG), r=15, lr=34 if deg < 90 else 30)]
    f['sides'] = [side(o, b, num(r), -13, f=0.6)]
    if letters:
        f['pts'] = [letter(o, 'O', 270), letter(a, 'A', start + deg), letter(b, 'B', start)]
    return f


def box_fig(l, wd, h, w=200):
    """A box drawn with its depth at half length along a 45 degree line, and its hidden edges dashed."""
    dx = dy = wd * 0.5 * math.cos(math.radians(45))
    a, b, c, d = pt(0, 0), pt(l, 0), pt(l, h), pt(0, h)
    a2, b2, c2, d2 = pt(dx, dy), pt(l + dx, dy), pt(l + dx, h + dy), pt(dx, h + dy)
    f = frame([a, c2], w, ml=26, mr=30, mb=28, mt=12)
    f['segs'] = loop([a, b, c, d]) + [seg(b, b2), seg(c, c2), seg(d, d2), seg(b2, c2), seg(c2, d2), seg(a, a2, 'dash'), seg(a2, b2, 'dash'), seg(a2, d2, 'dash')]
    f['sides'] = [side(a, b, num(l), -14), side(a, d, num(h), 13), side(b, b2, num(wd), -13)]
    return f


def cylinder_fig(r, h, w=170, label='r', squash=0.35):
    """A cylinder: the top rim is an ellipse, the back of the bottom rim is dashed. The label is the radius or the diameter of the top."""
    ry = r * squash
    top, bot = pt(0, h), pt(0, 0)
    f = frame([pt(-r, -ry), pt(r, h + ry)], w, ml=14, mr=32, mb=12, mt=12)
    f['polys'] = [dict(pts=arc_pts(top, r, 0, 360, 6, ry)[:-1], cls='ln')]
    px = (w - 14 - 32) / 2.0                                  # the radius in pixels
    n = int(math.ceil(180 / math.degrees(2 * math.asin(min(1.0, 8.5 / (2 * px))))))
    n += 1 - n % 2                                            # an odd number of pieces, each shorter than one dash and one gap, so the hidden rim starts and ends with a dash
    f['segs'] = [seg(pt(-r, 0), pt(-r, h)), seg(pt(r, 0), pt(r, h))] + curve(arc_pts(bot, r, 180, 360, 6, ry)) + hidden(arc_pts(bot, r, 0, 180, 180.0 / n + 1e-9, ry))
    if label == 'r':
        f['segs'].append(seg(top, pt(r, h), 'dash'))
        f['dots'] = [top]
        f['sides'] = [side(top, pt(r, h), num(r), 10, f=0.4)]
    else:
        f['segs'].append(seg(pt(-r, h), pt(r, h), 'dash'))
        f['sides'] = [side(pt(-r, h), pt(r, h), num(2 * r), 10)]
    f['sides'].append(side(pt(r, 0), pt(r, h), num(h), -13))
    return f


def inscribed_fig(central, c_deg, w=220, chord=False, marks=True):
    """A circle with the central angle AOB opening downward and the inscribed angle ACB on the same arc."""
    r, o = 5, pt(0, 0)
    a, b, c = polar(o, 270 - central / 2.0, r), polar(o, 270 + central / 2.0, r), polar(o, c_deg, r)
    f = frame(circle_box(r), w, ml=24, mr=24, mb=24, mt=24)
    f['circles'] = [dict(c=o, r=r)]
    f['segs'] = [seg(o, a), seg(o, b), seg(c, a), seg(c, b)] + ([seg(a, b)] if chord else [])
    f['dots'] = [o]
    f['arcs'] = [ang(o, a, b, '%d%s' % (central, DEG), r=13, lr=29)]
    if marks:
        f['arcs'].append(ang(c, a, b, '%d%s' % (central // 2, DEG), r=24, lr=50))
    f['pts'] = [letter(o, 'O', 100), letter(a, 'A', 270 - central / 2.0), letter(b, 'B', 270 + central / 2.0), letter(c, 'C', c_deg)]
    return f


def cylinder_net(r, h, w=230):
    """The surface of a closed cylinder laid flat: a rectangle as long as the circumference, and the two circles."""
    L = 2 * math.pi * r
    a, b, c, d = pt(0, 0), pt(L, 0), pt(L, h), pt(0, h)
    o1, o2 = pt(L * 0.22, h + r), pt(L * 0.78, -r)
    e = pt(o1[0] + r, o1[1])
    f = frame([pt(0, -2 * r), pt(L, h + 2 * r)], w, ml=26, mr=12, mb=12, mt=12)
    f['polys'] = [dict(pts=[a, b, c, d], cls='shade')]
    f['segs'] = loop([a, b, c, d]) + [seg(o1, e)]
    f['circles'] = [dict(c=o1, r=r), dict(c=o2, r=r)]
    f['dots'] = [o1]
    f['sides'] = [side(a, d, num(h), 13), side(d, c, '%gπ' % (2 * r), 13, f=0.72), side(o1, e, num(r), 10)]
    return f


def window(wd, h, w=180):
    """A rectangle with a semicircle on its top side. The top side is inside the figure, so it is dashed."""
    a, b, c, d = pt(0, 0), pt(wd, 0), pt(wd, h), pt(0, h)
    o, r = pt(wd / 2.0, h), wd / 2.0
    arc = arc_pts(o, r, 0, 180)
    f = frame([a, b, pt(wd / 2.0, h + r)], w, ml=28, mr=14, mb=28, mt=12)
    f['polys'] = [dict(pts=[a, b] + arc, cls='shade')]
    f['segs'] = [seg(d, a), seg(a, b), seg(b, c), seg(d, c, 'dash')] + curve(arc)
    f['sides'] = [side(a, b, num(wd), -14), side(a, d, num(h), 13)]
    return f


def house(apex, wd, wall, w=210):
    """A pentagon with two right angles at the bottom and the angle `apex` at the top; the other two angles are equal."""
    rise = (wd / 2.0) / math.tan(math.radians(apex / 2.0))
    a, b, c, d, e = pt(0, 0), pt(wd, 0), pt(wd, wall), pt(wd / 2.0, wall + rise), pt(0, wall)
    f = frame([a, b, d], w, ml=16, mr=16, mb=12, mt=14)
    f['segs'] = loop([a, b, c, d, e])
    f['rights'] = [right(a, b, e, 9), right(b, a, c, 9)]
    f['arcs'] = [ang(d, e, c, '%d%s' % (apex, DEG), r=14, lr=31), ang(c, b, d, 'x' + DEG, r=14, lr=30), ang(e, d, a, 'x' + DEG, r=14, lr=30)]
    return f


def two_circles(wd, h, w=280):
    """Two equal circles side by side that fill a rectangle; the rest of the rectangle is shaded."""
    r = h / 2.0
    a, b, c, d = pt(0, 0), pt(wd, 0), pt(wd, h), pt(0, h)
    o1, o2 = pt(r, r), pt(wd - r, r)
    f = frame([a, c], w, ml=28, mr=14, mb=28, mt=12)
    f['polys'] = [dict(pts=ring([a, b, c, d], arc_pts(o1, r, 360, 0), arc_pts(o2, r, 360, 0)), cls='shade')]
    f['segs'] = loop([a, b, c, d])
    f['circles'] = [dict(c=o1, r=r), dict(c=o2, r=r)]
    f['sides'] = [side(a, b, num(wd), -14), side(a, d, num(h), 13)]
    return f


def semicircle_triangle(ac, bc, w=230):
    """A circle with the diameter AB and a point C on it, at the distance ac from A and bc from B."""
    ab = math.hypot(ac, bc)
    r = ab / 2.0
    a, b, c = pt(-r, 0), pt(r, 0), pt(-r + ac * ac / ab, ac * bc / ab)
    f = frame(circle_box(r), w, ml=24, mr=24, mb=12, mt=22)
    f['circles'] = [dict(c=pt(0, 0), r=r)]
    f['segs'] = [seg(a, b), seg(a, c), seg(c, b)]
    f['sides'] = [side(a, c, num(ac), -13), side(c, b, num(bc), -13)]
    f['pts'] = [letter(a, 'A', 180), letter(b, 'B', 0), letter(c, 'C', math.degrees(math.atan2(c[1], c[0])))]
    return f


def square_in_circle(s, w=210):
    h = s / 2.0
    r, o = h * math.sqrt(2), pt(0, 0)
    q = [pt(-h, -h), pt(h, -h), pt(h, h), pt(-h, h)]
    f = frame(circle_box(r), w, ml=12, mr=12, mb=12, mt=12)
    f['polys'] = [dict(pts=ring(arc_pts(o, r, 0, 360), list(reversed(q))), cls='shade')]
    f['circles'] = [dict(c=o, r=r)]
    f['segs'] = loop(q)
    f['sides'] = [side(q[0], q[1], num(s), 13)]
    return f


def hexagon_cut(s, w=210):
    """A regular hexagon with the three diagonals through its center dashed."""
    v = regular(6, s, 0)
    f = frame(v, w, ml=14, mr=14, mb=28, mt=12)
    f['segs'] = loop(v) + [seg(v[i], v[i + 3], 'dash') for i in range(3)]
    f['sides'] = [side(v[4], v[5], num(s), -14)]
    return f


def segment_fig(r, w=210):
    """A circle with a right angle at its center; the region between the chord AB and the arc AB is shaded."""
    o, a, b = pt(0, 0), pt(r, 0), pt(0, r)
    f = frame(circle_box(r), w, ml=14, mr=24, mb=12, mt=22)
    f['polys'] = [dict(pts=arc_pts(o, r, 0, 90), cls='shade')]
    f['circles'] = [dict(c=o, r=r)]
    f['segs'] = [seg(o, a), seg(o, b), seg(a, b)]
    f['rights'] = [right(o, a, b, 9)]
    f['dots'] = [o]
    f['sides'] = [side(o, a, num(r), -13)]
    f['pts'] = [letter(o, 'O', 225), letter(a, 'A', 0), letter(b, 'B', 90)]
    return f


def pentagon_diagonal(w=210):
    """A regular pentagon ABCDE, named clockwise from the top, with the diagonal AC."""
    v = [polar(pt(0, 0), 90 - 72 * i, 5) for i in range(5)]
    f = frame(v, w, ml=24, mr=24, mb=24, mt=24)
    f['segs'] = loop(v) + [seg(v[0], v[2])]
    f['pts'] = [letter(v[i], 'ABCDE'[i], 90 - 72 * i) for i in range(5)]
    return f


def tangent_fig(r, t, w=300):
    """A circle with the radius OT drawn to the top, and the tangent segment from T to the point P."""
    o, tp, p = pt(0, 0), pt(0, r), pt(t, r)
    f = frame([pt(-r, -r), pt(t, r)], w, ml=12, mr=24, mb=12, mt=24)
    f['circles'] = [dict(c=o, r=r)]
    f['segs'] = [seg(o, tp), seg(tp, p)]
    f['dots'] = [o, p]
    f['sides'] = [side(o, tp, num(r), 12), side(tp, p, num(t), 13)]
    f['pts'] = [letter(o, 'O', 250), letter(tp, 'T', 115), letter(p, 'P', 0)]
    return f


FIGS = {}
FIGS['r_para'] = parallelogram(QUAD['pb'], QUAD['ps'], QUAD['ph'])
FIGS['r_para']['alt'] = 'a parallelogram with a base of 9 and slanted sides of 5; a dashed height of 4 meets the base at a right angle'
FIGS['r_trap'] = trapezoid(QUAD['t1'], QUAD['t2'], hgt=QUAD['th'])
FIGS['r_trap']['alt'] = 'a trapezoid with parallel sides of 5 and 11; a dashed height of 4 meets the longer side at a right angle'
FIGS['r_L'] = l_shape(LSH, split=True)
FIGS['r_L']['alt'] = ('a rectangle 10 wide and 8 tall with its upper right corner removed; the removed corner is 4 wide and 3 tall, '
                      'and a dashed line splits the figure into two rectangles')
FIGS['r_insq'] = circle_in_square(INSQ['s'])
FIGS['r_insq']['alt'] = 'a square with sides of 8 and a circle inside it that touches all four sides; the region between the circle and the square is shaded'
FIGS['r_pent'] = pentagon_cut()
FIGS['r_pent']['alt'] = 'a pentagon cut by dashed diagonals from one corner into triangles numbered 1, 2 and 3'
FIGS['r_hex'] = hexagon_ext(HEX['n'])
FIGS['r_hex']['alt'] = 'a regular hexagon with one side extended; the interior angle at that corner is marked 120 degrees and the exterior angle is marked 60 degrees'
FIGS['r_circ'] = circle_radius(CIRC['r'])
FIGS['r_circ']['alt'] = 'a circle with center O and a radius of 5'
FIGS['r_sector'] = sector_fig(SECT['r'], SECT['deg'])
FIGS['r_sector']['alt'] = 'a circle with a radius of 6; two radii that meet at an angle of 60 degrees cut off a shaded sector'
FIGS['r_box'] = box_fig(BOX['l'], BOX['w'], BOX['h'])
FIGS['r_box']['alt'] = 'a box that is 5 long, 3 deep and 4 tall'
FIGS['r_cyl'] = cylinder_fig(CYL['r'], CYL['h'], squash=0.38)
FIGS['r_cyl']['alt'] = 'a cylinder with a radius of 3 and a height of 8'
FIGS['r_insc'] = inscribed_fig(INSC['central'], 100)
FIGS['r_insc']['alt'] = ('a circle with center O and points A, B and C on it; the central angle AOB is marked 80 degrees, '
                         'and the inscribed angle ACB, on the same arc, is marked 40 degrees')
FIGS['r_net'] = cylinder_net(CYL['r'], CYL['h'])
FIGS['r_net']['alt'] = ('the surface of a cylinder laid flat: a rectangle that is 6 pi long and 8 tall, with a circle of radius 3 attached to its top edge '
                        'and another to its bottom edge')
FIGS['s1'] = trapezoid(S1['top'], S1['bottom'], leg=S1['leg'], w=320)
FIGS['s1']['alt'] = ('a trapezoid with parallel sides of 7 and 25 and two slanted sides of 15; a dashed height from one end of the shorter parallel side '
                     'meets the longer one at a right angle')
FIGS['s2'] = window(S2['w'], S2['h'])
FIGS['s2']['alt'] = 'a window made of a rectangle 6 wide and 4 tall with a semicircle on top; the top side of the rectangle is dashed'
FIGS['s3'] = house(S3['apex'], S3['w'], S3['wall'])
FIGS['s3']['alt'] = ('a pentagon shaped like a house: the two bottom angles are right angles, the top angle is marked 130 degrees, '
                     'and the other two angles are each marked x degrees')
FIGS['s5'] = sector_fig(S5['r'], S5['deg'], start=15, w=230, letters=True)
FIGS['s5']['alt'] = 'a circle with center O and a radius of 12; radii to the points A and B meet at an angle of 150 degrees, and the sector between them is shaded'
FIGS['s6'] = cylinder_fig(S6['d'] / 2.0, S6['h'], w=230, label='d')
FIGS['s6']['alt'] = 'a cylinder with a dashed diameter of 10 across its top and a height of 6'
FIGS['s7'] = inscribed_fig(S7['central'], 80, chord=True, marks=False)
FIGS['s7']['alt'] = ('a circle with center O and points A, B and C on it; radii OA and OB meet at an angle marked 110 degrees, chord AB is drawn, '
                     'and segments from C to A and from C to B make the inscribed angle ACB')
FIGS['f_b1'] = l_shape(B1)
FIGS['f_b1']['alt'] = 'a rectangle 14 wide and 9 tall with its upper right corner removed; the removed corner is 6 wide and 4 tall'
FIGS['p4'] = parallelogram(P4['base'], P4['side'], math.sqrt(P4['side'] ** 2 - P4['foot'] ** 2), w=300, labels='top', foot=P4['foot'])
FIGS['p4']['alt'] = ('a parallelogram whose top side is 15 and whose slanted sides are 13; a dashed height from the upper left corner meets the bottom side '
                     'at a right angle, 5 from the lower left corner')
FIGS['p5'] = two_circles(P5['w'], P5['h'])
FIGS['p5']['alt'] = 'a rectangle 12 wide and 6 tall with two equal circles inside it, side by side; the part of the rectangle outside the circles is shaded'
FIGS['p8'] = semicircle_triangle(P8['ac'], P8['bc'])
FIGS['p8']['alt'] = 'a circle with the diameter AB and a point C on the circle; segment AC is 30 and segment BC is 40'
FIGS['c1'] = square_in_circle(C1['s'])
FIGS['c1']['alt'] = 'a square with sides of 8 inside a circle, with its four corners on the circle; the region between the square and the circle is shaded'
FIGS['c2'] = hexagon_cut(C2['s'])
FIGS['c2']['alt'] = 'a regular hexagon with sides of 6; three dashed diagonals meet at its center'
FIGS['c3'] = segment_fig(C3['r'])
FIGS['c3']['alt'] = ('a circle with center O and a radius of 6; radii OA and OB meet at a right angle, and the region between chord AB and arc AB is shaded')
FIGS['c5'] = pentagon_diagonal()
FIGS['c5']['alt'] = 'a regular pentagon ABCDE with the diagonal from A to C'
FIGS['c6'] = tangent_fig(C6['r'], C6['pt'])
FIGS['c6']['alt'] = 'a circle with center O and a radius of 8 drawn to the point T; a segment of length 15 from T to the point P touches the circle only at T'

TEST = dict(grader=[
    ('1080', ['1080'], True), ('1,080', ['1080'], True), ('1080.0', ['1080'], True), ('1440', ['1080'], False), ('180', ['1080'], False),
    ('121', ['121'], True), ('121.0', ['121'], True), ('22', ['121'], False), ('380.13', ['121'], False),
], not_accepted=[('f0_1', '104'), ('f1_2', '1440'), ('f2_0', '22'), ('f3_0', '8'), ('f4_2', '49')])
# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for polygons, circles and solids',
    chip='POLYGONS, CIRCLES, SOLIDS',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>name the shape, write its formula, then check that each number is the one the formula asks for.</strong> '
               r'Most of these questions use one formula, or two in a row. A radius may be given as a diameter, a height may sit next to a slanted side, '
               r'and a figure may be several shapes joined together. When a question has no figure, sketch one and label it. '
               r'Each question asks you to choose the formula, and the labels on the figure usually show which one fits.</p>'),
    note3='There is no time limit here. Sketch a quick figure when a question does not give one. When an answer contains $\\pi$, the question asks for the number in front of $\\pi$. '
          'One question is multiple choice, because its answer is a rounded decimal.',
    ask='Before you compute, name the shape and write the formula you plan to use. '
        'Then check whether the question gives a radius or a diameter, and a height or a slanted side.',
    calc='These questions can be worked by hand, and the calculator can help with a decimal value of an answer that contains $\\pi$.',
    second_ideas='a diagonal that is also a diameter, a hexagon made of triangles, a sector with a triangle removed, '
                 'a formula with a squared radius, a diagonal that cuts off an isosceles triangle, a radius that meets a tangent',
    shape='Before I use a circle formula, I ______.',
    next_time='a circle or a solid shows up',
    links=[
        'For more practice with triangles inside these figures, see ' + link('test-prep/sat/SAT-Math-4-Triangles.html', 'SAT Math: Triangles') + ' and '
        + link('test-prep/sat/SAT-Math-4B-Special-Right-Triangles.html', 'SAT Math: Special Right Triangles'),
        'For a list of geometry formulas, see ' + link('test-prep/act/ACT-Geometry-Review.html', 'ACT Math: Geometry Review')
        + '. For the sine, cosine and tangent of an angle, see ' + link('test-prep/act/ACT-Math-Trigonometry.html', 'ACT Math: Trigonometry'),
    ],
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
