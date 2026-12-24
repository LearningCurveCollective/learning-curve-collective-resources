#!/usr/bin/env python3
"""Builds ACT-Math-Triangles-and-Similar-Figures.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_triangles_similar_figures.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_ratios_rates_percents.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_triangles_similar_figures.py imports this file and recomputes the answer key and the figures.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - every figure is drawn to scale by the shell's geometry-figure renderer from coordinates that are computed here
    from the lengths and angles in the question, so a figure and the numbers in its question cannot drift apart.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Triangles and Similar Figures'
KEY = 'act-triangles-similar-figures-sheet:rule'


SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINK = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'
MINUS = '−'
FORMULA = r'(?<![\\$])\$((?:\\.|[^$\\])+)\$'          # one formula; \$ inside it is a dollar sign, not the end


def link(path, text):
    return '<a href="%s%s" %s>%s &#8594;</a>' % (SITE, path, LINK, text)


def nw(s):
    """Keep a formula together with the punctuation that follows it, or with the rest of a hyphenated word such as x-axis."""
    def keep(m_):                                              # every formula is matched whole, so a match never starts at a closing dollar sign
        if not m_.group(2) or len(re.findall(r'\\.|[^$\\]', m_.group(1))) > 28:     # long formulas may wrap on a phone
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
PAR = dict(deg=65)                                            # Rule 1: the transversal meets the parallel lines at 65 degrees
TRI = dict(A=50, B=70, C=60)                                  # Rule 2: interior angles; the exterior angle sits beside C
PYTH = dict(a=3, b=4, c=5)                                    # Rule 3: a square on each side
SIM = dict(small=(4, 6, 8), k=1.5)                            # Rule 5: sides AB, BC, AC of the small triangle, and the scale factor
CUT = dict(top=6, low=3, base=12, x=8)                        # Rule 5: a segment parallel to the base
AREA = dict(base=10, height=6, over=3)                        # Rule 6: an obtuse triangle; the height falls 3 past the base
S1 = dict(deg=72, top='(3x + 12)°', bottom='(5x − 28)°')      # step 1: alternate interior angles, x = 20
S2 = dict(vertex=52, base=6)                                  # step 2: isosceles triangle with an exterior angle
S3 = dict(w=150, h=80)                                        # step 3: a rectangular lot, in feet
S4 = dict(hyp=14)                                             # step 4: 30-60-90 triangle
S5 = dict(ad=9, db=3, de=12, ae=6, x=16, y=2)                 # step 5: DE parallel to BC
S6 = dict(base=14, height=9, side=15)                         # step 6: obtuse triangle with an outside height
D3 = dict(top=9, low=6, base=20, x=12)                        # skill D3: a segment parallel to the base
P3 = dict(deg=62, given=118)                                  # practice 3: same-side interior angles
P5 = dict(small=(6, 9), large=10, x=15, deg=70)               # practice 5: two similar triangles
P8 = dict(ab=12, cd=15, ae=6, ed=7.5)                          # practice 8: two triangles between parallel segments
C1 = dict(top=41, bend=104, x=63)                             # challenge 1: a bend between parallel lines
C2 = dict(bd=6)                                               # challenge 2: a 45-45-90 and a 30-60-90 triangle that share a side
C4 = dict(ae=12, ec=6, de=5)                                  # challenge 4: a right triangle inside a larger one
SAME = dict(bd=4, dc=6, h=5, ax=8.5)                          # Rule 9: D splits the base BC, and the height from A is 5
ALT = dict(d=4, e=9, h=6)                                     # Rule 10: the height to the hypotenuse and the two pieces it makes
S9 = dict(bd=6, dc=9, h=8, ax=4, area=24)                     # step 9: the area of triangle ABD is 24
S10 = dict(d=5, e=20, h=10)                                   # step 10: pieces of the hypotenuse
P12 = dict(d=4, e=12)                                         # practice 12: pieces of the hypotenuse; the height is 4 root 3

# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Triangle questions belong to the Geometry reporting category, which ACT lists at $17$ to $20$ percent of the scored math questions. '
    r'The description that ACT publishes for that category names congruence and similarity, and solving for missing values in triangles. '
    r'This sheet covers six skills that these questions often use: angles made by lines, the angles of a triangle, the Pythagorean theorem, '
    r'the two special right triangles, similar triangles, and area. Four less common skills complete the list: the triangle inequality, '
    r'how perimeters and areas change with the scale factor, triangles that share a height, and the height to the hypotenuse of a right triangle. ACT states that knowledge of basic formulas is assumed, so the starred rules are worth knowing from memory. '
    r'ACT’s directions also say that figures are not necessarily drawn to scale, so work from the numbers and marks in a figure, not from how it looks. '
    r'As you practice, start by identifying the question type. Then decide which rule connects what is given to what is asked, '
    r'and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Angles on lines and parallel lines',
           r'Three facts cover most questions about angles made by straight lines. Angles on a straight line add to $180^\circ$. '
           r'Vertical angles, the ones across from each other where two lines cross, are equal. A line that crosses two parallel lines, '
           r'called a transversal, makes the same four angles at both crossings.',
           '<div class="fbox">\n'
           + frow('straight line', r'angles that together make a straight line add to $180^\circ$')
           + frow('vertical angles', 'when two lines cross, the angles across from each other are equal')
           + frow('around a point', r'the angles around a point add to $360^\circ$')
           + frow('parallel lines', r'a transversal makes at most two sizes of angle. The acute angles are all equal, the obtuse angles are all equal, and an acute angle plus an obtuse angle is $180^\circ$')
           + frow('the names', r'corresponding angles are equal, and alternate interior angles are equal. Same-side interior angles add to $180^\circ$')
           + '</div>\n'
           + figslot('r_par')
           + ex('A', r'Two angles form a straight line, and one measures $48^\circ$. The other measures $180^\circ - 48^\circ = 132^\circ$.')
           + ex('B', r'Two lines cross, and one of the four angles measures $70^\circ$. The angle across from it is also $70^\circ$, and each of the other two is $180^\circ - 70^\circ = 110^\circ$.')
           + ex('C', r'In the figure above, lines $\ell$ and $m$ are parallel, and one angle measures $65^\circ$. Each acute angle in the figure is $65^\circ$, and each obtuse angle is $180^\circ - 65^\circ = 115^\circ$.')
           + ex('D', r'Two angles on a straight line measure $(3x + 10)^\circ$ and $(2x + 20)^\circ$. Then $3x + 10 + 2x + 20 = 180$, so $5x = 150$ and $x = 30$. The angles are $100^\circ$ and $80^\circ$.')
           + ex('E', r'Parallel lines are cut by a transversal, and two same-side interior angles measure $(3x)^\circ$ and $(x + 20)^\circ$. They add to $180^\circ$: $3x + x + 20 = 180$, so $4x = 160$ and $x = 40$. The angles are $120^\circ$ and $60^\circ$.')
           + note(r'In a figure with parallel lines, find the transversal first. When a figure has a bend between two parallel lines and no transversal, draw a third parallel line through the bend.'))
    + rule(2, 'Angles in a triangle',
           r'The three angles of a triangle add to $180^\circ$. Most angle questions use that fact once or twice, often together with a straight line or a pair of equal sides.',
           '<div class="fbox">\n'
           + frow('angle sum', r'the three interior angles add to $180^\circ$')
           + frow('exterior angle', 'an exterior angle equals the sum of the two interior angles that are not next to it')
           + frow('isosceles', 'two sides are equal, and the angles across from the equal sides are equal')
           + frow('equilateral', r'three sides are equal, and every angle is $60^\circ$')
           + frow('right triangle', r'the two acute angles add to $90^\circ$')
           + '</div>\n'
           + figslot('r_tri')
           + ex('A', r'Two angles of a triangle measure $50^\circ$ and $70^\circ$. The third measures $180^\circ - 50^\circ - 70^\circ = 60^\circ$.')
           + ex('B', r'In the figure above, one side is extended past the $60^\circ$ angle. The exterior angle is $180^\circ - 60^\circ = 120^\circ$, which is also $50^\circ + 70^\circ$, the sum of the two far interior angles.')
           + ex('C', r'An isosceles triangle has a vertex angle of $44^\circ$. The two base angles are equal, so each is $\dfrac{180^\circ - 44^\circ}{2} = 68^\circ$.')
           + ex('D', r'An isosceles triangle has a base angle of $35^\circ$. The other base angle is also $35^\circ$, so the vertex angle is $180^\circ - 2 \cdot 35^\circ = 110^\circ$.')
           + ex('E', r'The angles of a triangle are in the ratio $2 : 3 : 4$. Then $2x + 3x + 4x = 180$, so $9x = 180$ and $x = 20$. The angles are $40^\circ$, $60^\circ$ and $80^\circ$.')
           + ex('F', r'One acute angle of a right triangle measures $27^\circ$. The other measures $90^\circ - 27^\circ = 63^\circ$.')
           + note(r'In a figure, equal sides carry the same number of tick marks. A question about an isosceles triangle tells you, in words or in the figure, whether a given angle is the vertex angle or a base angle. Check which one you have before you divide by $2$.'))
    + rule(3, 'The Pythagorean theorem and common triples',
           r'In a right triangle, the squares of the two legs add up to the square of the hypotenuse, the side across from the right angle. '
           r'Use the theorem whenever you know two sides of a right triangle and need the third.',
           '<div class="fbox">\n'
           + frow('the theorem', r'$a^2 + b^2 = c^2$, where $c$ is the hypotenuse')
           + frow('find the hypotenuse', r'$c = \sqrt{a^2 + b^2}$')
           + frow('find a leg', r'$a = \sqrt{c^2 - b^2}$')
           + frow('common triples', r'$3\text{-}4\text{-}5$, $5\text{-}12\text{-}13$, $8\text{-}15\text{-}17$ and $7\text{-}24\text{-}25$')
           + frow('multiples', r'a multiple of a triple is also a triple: $6\text{-}8\text{-}10$, $9\text{-}12\text{-}15$ and $10\text{-}24\text{-}26$')
           + frow('the converse', r'if the sides of a triangle satisfy $a^2 + b^2 = c^2$, the angle across from $c$ is a right angle')
           + '</div>\n'
           + figslot('r_pyth')
           + ex('A', r'The legs of a right triangle are $6$ and $8$. The hypotenuse is $\sqrt{6^2 + 8^2} = \sqrt{100} = 10$. This is the $3\text{-}4\text{-}5$ triple, doubled.')
           + ex('B', r'A right triangle has a hypotenuse of $13$ and one leg of $5$. The other leg is $\sqrt{13^2 - 5^2} = \sqrt{144} = 12$.')
           + ex('C', r'The legs of a right triangle are $4$ and $7$. The hypotenuse is $\sqrt{4^2 + 7^2} = \sqrt{65}$, which is about $8.06$. Many right triangles do not have whole-number sides.')
           + ex('D', r'A $17$-foot ladder leans against a wall, with its base $8$ feet from the wall. The ladder reaches $\sqrt{17^2 - 8^2} = \sqrt{225} = 15$ feet up the wall.')
           + ex('E', r'A rectangle is $7$ inches by $24$ inches. Its diagonal is the hypotenuse of a right triangle with those legs: $\sqrt{7^2 + 24^2} = \sqrt{625} = 25$ inches.')
           + ex('F', r'A triangle has sides of $9$, $40$ and $41$. Because $9^2 + 40^2 = 81 + 1{,}600 = 1{,}681$ and $41^2 = 1{,}681$, it is a right triangle. The right angle is across from the side of $41$.')
           + note(r'The hypotenuse is the longest side of a right triangle. If your answer for a leg comes out longer than the hypotenuse, the squares were added where they should have been subtracted.'))
    + rule(4, 'Special right triangles',
           r'Two right triangles have side patterns worth knowing from memory. The $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle is half of a square, '
           r'and the $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle is half of an equilateral triangle.',
           '<div class="fbox">\n'
           + frow('45-45-90', r'the sides are $x$, $x$ and $x\sqrt{2}$. The hypotenuse is a leg times $\sqrt{2}$')
           + frow('30-60-90', r'the sides are $x$, $x\sqrt{3}$ and $2x$. The hypotenuse is twice the short leg, and the long leg is the short leg times $\sqrt{3}$')
           + frow('which side is which', r'the shortest side is across from the smallest angle, so the short leg is across from the $30^\circ$ angle')
           + frow('square', r'the diagonal of a square with side $s$ is $s\sqrt{2}$')
           + frow('equilateral triangle', r'the height of an equilateral triangle with side $s$ is $\dfrac{s\sqrt{3}}{2}$')
           + '</div>\n'
           + figslot('r_special')
           + ex('A', r'A $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle has legs of $7$. Its hypotenuse is $7\sqrt{2}$, which is about $9.9$.')
           + ex('B', r'A $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle has a hypotenuse of $10$. Each leg is $\dfrac{10}{\sqrt{2}} = 5\sqrt{2}$, which is about $7.07$.')
           + ex('C', r'A $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle has a short leg of $4$. Its hypotenuse is $2 \cdot 4 = 8$, and its long leg is $4\sqrt{3}$, which is about $6.93$.')
           + ex('D', r'A $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle has a hypotenuse of $18$. Its short leg is $\dfrac{18}{2} = 9$, and its long leg is $9\sqrt{3}$.')
           + ex('E', r'A $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle has a long leg of $6$. Its short leg is $\dfrac{6}{\sqrt{3}} = 2\sqrt{3}$, and its hypotenuse is $2 \cdot 2\sqrt{3} = 4\sqrt{3}$.')
           + ex('F', r'An equilateral triangle has sides of $12$. Its height splits it into two $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangles, each with a short leg of $6$, so the height is $6\sqrt{3}$.')
           + note(r'Each pattern is a ratio. Find $x$ from the side you are given, then build the other two sides from $x$. The patterns agree with the Pythagorean theorem: $1^2 + (\sqrt{3})^2 = 1 + 3 = 4$, which is $2^2$.'))
    + rule(5, 'Similar triangles',
           r'Similar triangles have the same three angles, so one is an enlarged copy of the other. Matching sides are in the same ratio, '
           r'which is called the scale factor. Two pairs of equal angles are enough to show that two triangles are similar.',
           '<div class="fbox">\n'
           + frow('the test', 'two pairs of equal angles make two triangles similar')
           + frow('the proportion', r'matching sides have equal ratios: $\dfrac{a}{d} = \dfrac{b}{e} = \dfrac{c}{f}$, where $a$, $b$ and $c$ are the sides of one triangle and $d$, $e$ and $f$ are the sides that match them')
           + frow('matching sides', r'matching sides are across from equal angles. The statement $\triangle ABC \sim \triangle DEF$ lists the vertices in matching order: $A$ with $D$, $B$ with $E$ and $C$ with $F$')
           + frow('a parallel line', 'a line parallel to one side of a triangle cuts off a smaller triangle that is similar to the whole triangle')
           + frow('shadows', 'at the same time of day, objects and their shadows make similar right triangles')
           + '</div>\n'
           + figslot('r_sim')
           + ex('A', r'In the figure above, $\triangle ABC \sim \triangle DEF$. The scale factor from the smaller triangle to the larger one is $\dfrac{6}{4} = 1.5$, so each side of the larger triangle is $1.5$ times its match: $1.5 \cdot 6 = 9$ and $1.5 \cdot 8 = 12$.')
           + ex('B', r'Two triangles are similar. The sides of the first are $5$, $7$ and $10$, and the shortest side of the second is $15$. The scale factor is $\dfrac{15}{5} = 3$, so the other two sides are $3 \cdot 7 = 21$ and $3 \cdot 10 = 30$.')
           + figslot('r_cut')
           + ex('C', r'In the second figure, the segment of length $x$ is parallel to the base of length $12$. The small triangle at the top has a side of $6$, and the matching side of the whole triangle is $6 + 3 = 9$. So $\dfrac{x}{12} = \dfrac{6}{9}$, and $x = 8$.')
           + ex('D', r'A $6$-foot post casts a $4$-foot shadow at the same time that a tree casts a $30$-foot shadow. The heights and the shadows are in proportion: $\dfrac{h}{30} = \dfrac{6}{4}$, so $h = 45$ feet.')
           + ex('E', r'Two right triangles each have a $35^\circ$ angle. Each also has a $90^\circ$ angle, so two pairs of angles match and the triangles are similar. The third angle of each is $180^\circ - 90^\circ - 35^\circ = 55^\circ$.')
           + note(r'When a parallel line cuts a triangle, compare the small triangle with the whole triangle, not with the piece below the line. In Example C the matching sides are $6$ and $9$, not $6$ and $3$.'))
    + rule(6, 'Area and perimeter of a triangle',
           r'The area of a triangle is half of its base times its height. The height is the perpendicular distance from the base to the opposite vertex, '
           r'so it meets the base, or the line through the base, at a right angle.',
           '<div class="fbox">\n'
           + frow('area', r'$A = \dfrac{1}{2}bh$')
           + frow('right triangle', 'the two legs are a base and a height')
           + frow('any side can be the base', 'the height must be perpendicular to the side you choose. In an obtuse triangle the height can fall outside the triangle')
           + frow('working backward', r'$h = \dfrac{2A}{b}$')
           + frow('perimeter', 'add the three sides. In a right triangle, find a missing side with the Pythagorean theorem first')
           + frow('equilateral triangle', r'with side $s$, the height is $\dfrac{s\sqrt{3}}{2}$ and the area is $\dfrac{s^2\sqrt{3}}{4}$')
           + '</div>\n'
           + figslot('r_area')
           + ex('A', r'The triangle in the figure above has a base of $10$ and a height of $6$. Its area is $\dfrac{1}{2} \cdot 10 \cdot 6 = 30$. The height is drawn outside the triangle, to the line through the base.')
           + ex('B', r'A right triangle has legs of $9$ and $12$. Its area is $\dfrac{1}{2} \cdot 9 \cdot 12 = 54$. Its hypotenuse is $15$, so its perimeter is $9 + 12 + 15 = 36$.')
           + ex('C', r'A triangle has an area of $35$ and a base of $10$. Its height is $\dfrac{2 \cdot 35}{10} = 7$.')
           + ex('D', r'An isosceles triangle has two sides of $10$ and a base of $12$. The height to the base cuts the base into two pieces of $6$, so the height is $\sqrt{10^2 - 6^2} = \sqrt{64} = 8$, and the area is $\dfrac{1}{2} \cdot 12 \cdot 8 = 48$.')
           + ex('E', r'An equilateral triangle has sides of $8$. Its height is $4\sqrt{3}$, so its area is $\dfrac{1}{2} \cdot 8 \cdot 4\sqrt{3} = 16\sqrt{3}$, which is about $27.7$.')
           + note(r'A slanted side is a height only when it meets the base at a right angle. In the figure above, both slanted sides are longer than the height of $6$.'))
    + rule(7, 'The triangle inequality',
           r'Any two sides of a triangle add up to more than the third side. The rule tells you whether three lengths can form a triangle, and what range a missing side can fall in.',
           '<div class="fbox">\n'
           + frow('the rule', 'the sum of any two sides is greater than the third side')
           + frow('quick test', 'add the two shorter lengths. If the sum is greater than the longest length, the three lengths form a triangle')
           + frow('the third side', r'with sides $a$ and $b$, where $a$ is the longer one, the third side $c$ satisfies $a - b < c < a + b$')
           + frow('sides and angles', 'the longest side is across from the largest angle, and the shortest side is across from the smallest angle')
           + '</div>\n'
           + ex('A', r'Can $4$, $7$ and $12$ be the sides of a triangle? The two shorter lengths add to $4 + 7 = 11$, which is less than $12$, so they cannot.')
           + ex('B', r'Can $5$, $9$ and $13$ be the sides of a triangle? The two shorter lengths add to $5 + 9 = 14$, which is greater than $13$, so they can.')
           + ex('C', r'Two sides of a triangle are $8$ and $5$. The third side is greater than $8 - 5 = 3$ and less than $8 + 5 = 13$. If its length is a whole number, it can be any of the $9$ values from $4$ to $12$.')
           + ex('D', r'Lengths of $6$, $6$ and $12$ do not form a triangle, because $6 + 6 = 12$. The two shorter sides would lie flat along the third.')
           + ex('E', r'A triangle has angles of $35^\circ$, $65^\circ$ and $80^\circ$. Its longest side is across from the $80^\circ$ angle, and its shortest side is across from the $35^\circ$ angle.')
           + note(r'The ends of the range are not included. A third side equal to the sum or to the difference of the other two would flatten the triangle into a line segment.'),
           star=False)
    + rule(8, 'Scale factor: perimeter and area',
           r'When two figures are similar with scale factor $k$, every length in one is $k$ times its match in the other. A perimeter is a length, '
           r'so it is multiplied by $k$ as well. An area is multiplied by $k^2$, because it has two dimensions.',
           '<div class="fbox">\n'
           + frow('lengths', r'sides, heights and perimeters are multiplied by $k$')
           + frow('areas', r'areas are multiplied by $k^2$')
           + frow('from areas to lengths', r'if the area is multiplied by $n$, each length is multiplied by $\sqrt{n}$')
           + frow('other figures', 'the same rule holds for rectangles, circles and any other pair of similar figures')
           + '</div>\n'
           + figslot('r_scale')
           + ex('A', r'Two similar triangles have a scale factor of $3$. The smaller one has a perimeter of $14$ and an area of $8$, so the larger one has a perimeter of $3 \cdot 14 = 42$ and an area of $3^2 \cdot 8 = 72$.')
           + ex('B', r'In the figure above, each side of the large triangle is twice the matching side of the small triangle, and the large triangle holds $2^2 = 4$ copies of the small one.')
           + ex('C', r'Two similar triangles have areas of $18$ and $50$. The ratio of the areas is $\dfrac{50}{18} = \dfrac{25}{9}$, so the scale factor is $\sqrt{\dfrac{25}{9}} = \dfrac{5}{3}$. A side of $6$ in the smaller triangle matches a side of $\dfrac{5}{3} \cdot 6 = 10$ in the larger one.')
           + ex('D', r'A photo that is $8$ inches by $10$ inches is reduced so that each side is half as long. Its area goes from $8 \cdot 10 = 80$ square inches to $\left(\dfrac{1}{2}\right)^2 \cdot 80 = 20$ square inches. A scale factor less than $1$ makes a figure smaller.')
           + note(r'Doubling the sides of a figure does not double its area. It multiplies the area by $4$.'),
           star=False)
    + rule(9, 'Triangles with the same height',
           r'When two triangles have the same height, their areas are in the same ratio as their bases. '
           r'This happens when a segment from a vertex to the opposite side splits a triangle into two triangles.',
           '<div class="fbox">\n'
           + frow('same height', 'the ratio of the areas equals the ratio of the bases')
           + frow('a segment from a vertex', 'a segment from a vertex to the opposite side makes two triangles with the same height. Their bases are the two pieces of that side')
           + frow('a midpoint', 'a segment from a vertex to the midpoint of the opposite side makes two triangles with equal areas')
           + frow('a piece and the whole', 'a triangle whose base is a fraction of the whole side has the same fraction of the whole area')
           + frow('between parallel lines', 'triangles on the same base, each with its third vertex on one line parallel to that base, have equal areas')
           + '</div>\n'
           + figslot('r_same')
           + ex('A', r'In the figure above, $D$ is on side $\overline{BC}$, and the dashed height from $A$ is $5$. It is the height of $\triangle ABD$ and of $\triangle ADC$, because both bases lie on the same line. The areas are $\dfrac{1}{2} \cdot 4 \cdot 5 = 10$ and $\dfrac{1}{2} \cdot 6 \cdot 5 = 15$. The ratio of the areas, $\dfrac{10}{15}$, equals the ratio of the bases, $\dfrac{4}{6}$. Both are $\dfrac{2}{3}$.')
           + ex('B', r'A point on one side of a triangle splits that side into pieces of $3$ and $9$, and a segment joins that point to the opposite vertex. The triangle on the piece of $3$ has an area of $8$. The other base is $\dfrac{9}{3} = 3$ times as long, so the other triangle has an area of $3 \cdot 8 = 24$, and the whole triangle has an area of $8 + 24 = 32$.')
           + ex('C', r'A triangle has an area of $46$. A segment from one vertex to the midpoint of the opposite side makes two triangles with equal bases and the same height, so each has an area of $\dfrac{46}{2} = 23$.')
           + ex('D', r'A triangle has an area of $60$, and a point on one side is $\dfrac{1}{4}$ of the way along that side. The segment from the opposite vertex to that point cuts off a triangle with $\dfrac{1}{4}$ of the area: $\dfrac{1}{4} \cdot 60 = 15$. The other triangle has an area of $60 - 15 = 45$.')
           + ex('E', r'Lines $\ell$ and $m$ are parallel and $5$ units apart. A segment of length $8$ on line $m$ is the base of a triangle whose third vertex is on line $\ell$. The area is $\dfrac{1}{2} \cdot 8 \cdot 5 = 20$, wherever that vertex is on line $\ell$.')
           + note(r'This rule is different from Rule 8. Similar triangles have areas in the ratio $k^2$. Two triangles with the same height are usually not similar, and their areas follow their bases directly.'),
           star=False)
    + rule(10, 'The height to the hypotenuse',
           r'The height from the right angle of a right triangle to its hypotenuse splits the triangle into two smaller right triangles. '
           r'In the formulas below, the legs are $a$ and $b$, the hypotenuse is $c$, and the height to the hypotenuse is $h$. '
           r'The height splits the hypotenuse into a piece $d$ next to leg $a$ and a piece $e$ next to leg $b$.',
           '<div class="fbox">\n'
           + frow('three similar triangles', 'each small triangle shares an acute angle with the whole triangle and has a right angle, so the two small triangles and the whole triangle are similar')
           + frow('the height', r'$h^2 = d \cdot e$')
           + frow('the legs', r'$a^2 = d \cdot c$ and $b^2 = e \cdot c$')
           + frow('from the area', r'$h = \dfrac{a \cdot b}{c}$, because the area is both $\dfrac{1}{2} \cdot a \cdot b$ and $\dfrac{1}{2} \cdot c \cdot h$')
           + frow('the hypotenuse', r'$c = d + e$')
           + '</div>\n'
           + figslot('r_alt')
           + ex('A', r'In the figure above, the height from the right angle splits the hypotenuse into pieces of $4$ and $9$. Then $h^2 = 4 \cdot 9 = 36$, so $h = 6$.')
           + ex('B', r'In the same figure, the hypotenuse is $4 + 9 = 13$. The leg next to the piece of $4$ has a square of $4 \cdot 13 = 52$, so that leg is $\sqrt{52} = 2\sqrt{13}$, which is about $7.21$. The small right triangle on the left agrees: $4^2 + 6^2 = 52$.')
           + ex('C', r'A right triangle has legs of $30$ and $40$, so its hypotenuse is $50$. This is the $3\text{-}4\text{-}5$ triple times $10$. The height to the hypotenuse is $\dfrac{30 \cdot 40}{50} = 24$. Both ways of writing the area agree: $\dfrac{1}{2} \cdot 30 \cdot 40 = 600$ and $\dfrac{1}{2} \cdot 50 \cdot 24 = 600$.')
           + ex('D', r'The height to the hypotenuse of a right triangle is $8$, and one piece of the hypotenuse is $4$. The other piece is $\dfrac{8^2}{4} = 16$, so the hypotenuse is $4 + 16 = 20$.')
           + ex('E', r'The height to the hypotenuse splits it into pieces of $9$ and $16$, so the hypotenuse is $9 + 16 = 25$. The legs are $\sqrt{9 \cdot 25} = 15$ and $\sqrt{16 \cdot 25} = 20$, and the height is $\sqrt{9 \cdot 16} = 12$.')
           + note(r'These formulas apply only when the height runs from the right angle to the hypotenuse. Each one is a proportion between two of the three similar triangles.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'adding the squares when the hypotenuse is given', r'A right triangle has a hypotenuse of $13$ and a leg of $5$. The other leg is $\sqrt{13^2 - 5^2} = 12$, not $\sqrt{13^2 + 5^2}$, which is about $13.9$. Add the squares only when both given sides are legs.')
    + mistake(2, 'doubling the long leg in a 30-60-90 triangle', r'The hypotenuse is twice the short leg, not twice the long leg. With a long leg of $6$, the hypotenuse is $4\sqrt{3}$, which is about $6.93$, not $12$.')
    + mistake(3, 'multiplying by the square root of 2 in the opposite direction', r'In a $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle with a hypotenuse of $10$, each leg is $\dfrac{10}{\sqrt{2}} = 5\sqrt{2}$, not $10\sqrt{2}$. A leg is shorter than the hypotenuse.')
    + mistake(4, 'comparing a piece of a side with a whole side', r'When a line parallel to the base cuts off a small triangle with a side of $6$ on a side of $9$, the ratio of the triangles is $\dfrac{6}{9}$, not $\dfrac{6}{3}$. Match the small triangle with the whole triangle.')
    + mistake(5, 'using a slanted side as the height', r'For an isosceles triangle with sides of $10$, $10$ and $12$, the area is $\dfrac{1}{2} \cdot 12 \cdot 8 = 48$, not $\dfrac{1}{2} \cdot 12 \cdot 10 = 60$. The height is perpendicular to the base.')
    + mistake(6, 'reading a base angle as the vertex angle', r'In an isosceles triangle with a base angle of $35^\circ$, the vertex angle is $180^\circ - 2 \cdot 35^\circ = 110^\circ$. Reading $35^\circ$ as the vertex angle would give base angles of $72.5^\circ$.')
    + mistake(7, 'including the ends of the range', r'With sides of $8$ and $5$, the third side can be $4$ or $12$, but not $3$ or $13$. A third side of $3$ gives $3 + 5 = 8$, and the figure is flat.')
    + mistake(8, 'multiplying an area by the scale factor', r'When each side of a triangle is multiplied by $3$, its area is multiplied by $3^2 = 9$, not by $3$. An area of $8$ becomes $72$, not $24$.')
    + mistake(9, 'reading a ratio of two pieces as a share of the whole', r'A point splits one side of a triangle into pieces of $2$ and $6$, and a segment joins it to the opposite vertex. The triangle on the piece of $2$ has $\dfrac{2}{2 + 6} = \dfrac{1}{4}$ of the whole area, not $\dfrac{2}{6} = \dfrac{1}{3}$. With a whole area of $48$, its area is $12$, not $16$.')
    + mistake(10, 'multiplying the two pieces to find a leg', r'The height to the hypotenuse uses both pieces. A leg uses one piece and the whole hypotenuse. With pieces of $2$ and $8$, the height is $\sqrt{2 \cdot 8} = 4$, and the shorter leg is $\sqrt{2 \cdot 10} = \sqrt{20}$, which is about $4.47$, not $4$.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Angles on lines and parallel lines',
         rule=r'a straight line is $180^\circ$ &nbsp;·&nbsp; with parallel lines, alternate interior angles are equal',
         say='Find the transversal, then decide whether the two angles are equal or add to 180 degrees. One is acute and one is obtuse only when they add.',
         fig='s1',
         prob=r'In the figure above, lines $\ell$ and $m$ are parallel. What is the value of $x$? What is the measure of each obtuse angle in the figure?',
         sol=r'<strong>Given:</strong> parallel lines, and two marked angles that measure $(3x + 12)^\circ$ and $(5x - 28)^\circ$.<br><strong>Step 1: name the relationship.</strong> The marked angles are between the parallel lines and on opposite sides of the transversal. They are alternate interior angles, so they are equal.<br><strong>Step 2: write the equation.</strong> $3x + 12 = 5x - 28$.<br><strong>Step 3: solve.</strong> $40 = 2x$, so $x = 20$.<br><strong>Step 4: find the marked angles.</strong> $3 \cdot 20 + 12 = 72$, so each one measures $72^\circ$.<br><strong>Step 5: find the obtuse angles.</strong> $180^\circ - 72^\circ = 108^\circ$.',
         trap=r'Setting the two angles to add to $180^\circ$. That fits same-side interior angles. These two angles are on opposite sides of the transversal, so they are equal.',
         micro=dict(q=r'Two parallel lines are cut by a transversal, and one of the angles measures $124^\circ$. The measure, in degrees, of each acute angle is', accept=['56'],
                    exp=r'An acute angle and an obtuse angle add to $180^\circ$: $180^\circ - 124^\circ = 56^\circ$.')),
    dict(ess=True, name='Rule 2: Angles in a triangle',
         rule=r'the angles of a triangle add to $180^\circ$ &nbsp;·&nbsp; equal sides are across from equal angles',
         say='Fill in every angle you can, one at a time. Each new angle usually unlocks the next one.',
         fig='s2',
         prob=r'In the figure above, the two marked sides of $\triangle ABC$ are equal, and $D$ is on the line through $B$ and $C$. What is the measure of $\angle ACB$? What is the value of $x$?',
         sol=r'<strong>Given:</strong> an isosceles triangle with a vertex angle of $52^\circ$, and an exterior angle of $x^\circ$ at $C$.<br><strong>Step 1: find what the base angles share.</strong> $180^\circ - 52^\circ = 128^\circ$.<br><strong>Step 2: split it.</strong> The base angles are equal, so each is $\dfrac{128^\circ}{2} = 64^\circ$. The measure of $\angle ACB$ is $64^\circ$.<br><strong>Step 3: use the straight line.</strong> $x = 180 - 64 = 116$.<br><strong>Check:</strong> an exterior angle equals the sum of the two far interior angles, and $52^\circ + 64^\circ = 116^\circ$.',
         trap=r'Taking $x = 180 - 52 = 128$. The $52^\circ$ angle is at $A$. The exterior angle at $C$ makes a straight line with the base angle at $C$, not with the angle at $A$.',
         micro=dict(q=r'Two angles of a triangle measure $47^\circ$ and $68^\circ$. The measure, in degrees, of the third angle is', accept=['65'],
                    exp=r'$180^\circ - 47^\circ - 68^\circ = 65^\circ$.')),
    dict(ess=True, name='Rule 3: The Pythagorean theorem and common triples',
         rule=r'$a^2 + b^2 = c^2$ &nbsp;·&nbsp; $c$ is the hypotenuse, across from the right angle',
         say='Find the right triangle, and decide which side is the hypotenuse. Then check for a triple before you square anything.',
         fig='s3',
         prob=r'The figure above shows a rectangular lot that is $150$ feet long and $80$ feet wide. A path runs along the diagonal. How long is the path? How much shorter is it than walking along two sides of the lot from one corner to the opposite corner?',
         sol=r'<strong>Given:</strong> a rectangle that is $150$ feet by $80$ feet.<br><strong>Step 1: see the right triangle.</strong> The diagonal is the hypotenuse, and two sides of the lot are the legs.<br><strong>Step 2: use the theorem.</strong> $\sqrt{80^2 + 150^2}$ $= \sqrt{6{,}400 + 22{,}500}$ $= \sqrt{28{,}900} = 170$ feet.<br><strong>Step 3: compare.</strong> Two sides are $80 + 150 = 230$ feet, and $230 - 170 = 60$ feet.<br><strong>A shortcut:</strong> $80$ and $150$ are $10 \cdot 8$ and $10 \cdot 15$, so this is the $8\text{-}15\text{-}17$ triple times $10$.',
         trap=r'Stopping at $28{,}900$, or adding the sides without squaring them. The theorem relates the squares of the sides, so the last step is a square root.',
         micro=dict(q=r'A right triangle has legs of $20$ and $21$. The length of its hypotenuse is', accept=['29'],
                    exp=r'$\sqrt{20^2 + 21^2} = \sqrt{400 + 441}$ $= \sqrt{841} = 29$.')),
    dict(ess=True, name='Rule 4: Special right triangles',
         rule=r'$45^\circ\text{-}45^\circ\text{-}90^\circ\text{:}$ $x$, $x$, $x\sqrt{2}$ &nbsp;·&nbsp; $30^\circ\text{-}60^\circ\text{-}90^\circ\text{:}$ $x$, $x\sqrt{3}$, $2x$',
         say='Name the pattern, find x from the side you know, then write the other two sides.',
         fig='s4',
         prob=r'In the right triangle above, the hypotenuse is $14$ and one angle measures $30^\circ$. What are the exact lengths of the two legs?',
         sol=r'<strong>Given:</strong> a $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle with a hypotenuse of $14$.<br><strong>Step 1: find $x$.</strong> The hypotenuse is $2x$, so $2x = 14$ and $x = 7$.<br><strong>Step 2: write the short leg.</strong> It is $x = 7$, across from the $30^\circ$ angle.<br><strong>Step 3: write the long leg.</strong> It is $x\sqrt{3} = 7\sqrt{3}$, which is about $12.1$, across from the $60^\circ$ angle.<br><strong>Check:</strong> $7^2 + (7\sqrt{3})^2 = 49 + 147 = 196$, which is $14^2$.',
         trap=r'Placing $7\sqrt{3}$ across from the $30^\circ$ angle. The shortest side is across from the smallest angle, so the side across from $30^\circ$ is $7$.',
         micro=dict(q=r'A square has a diagonal of $9\sqrt{2}$. The length of each side is', accept=['9'],
                    exp=r'The diagonal of a square is a side times $\sqrt{2}$, so each side is $9$.')),
    dict(ess=True, name='Rule 5: Similar triangles',
         rule=r'two pairs of equal angles make similar triangles &nbsp;·&nbsp; matching sides have equal ratios',
         say='Name the two triangles in matching order. Then find the scale factor from a pair of sides you know.',
         fig='s5',
         prob=r'In the figure above, $\overline{DE}$ is parallel to $\overline{BC}$. What is the value of $x$? What is the value of $y$?',
         sol=r'<strong>Given:</strong> a segment parallel to the base, with the lengths marked in the figure.<br><strong>Step 1: name the similar triangles.</strong> The parallel segment makes equal angles at $D$ and $B$, and both triangles contain $\angle A$, so $\triangle ADE \sim \triangle ABC$.<br><strong>Step 2: find the scale factor.</strong> Side $\overline{AD}$ is $9$, and it matches $\overline{AB}$, which is $9 + 3 = 12$. The scale factor is $\dfrac{12}{9} = \dfrac{4}{3}$.<br><strong>Step 3: find $x$.</strong> $x = \dfrac{4}{3} \cdot 12 = 16$.<br><strong>Step 4: find $y$.</strong> The whole side $\overline{AC}$ is $\dfrac{4}{3} \cdot 6 = 8$, so $y = 8 - 6 = 2$.',
         trap=r'Using $\dfrac{9}{3}$ as the ratio of the triangles. The $3$ is only the lower piece of the side. The small triangle has a side of $9$, and the whole triangle has a side of $12$.',
         micro=dict(q=r'A $5$-foot fence post casts a $3$-foot shadow. At the same time, a flagpole casts a $21$-foot shadow. The height of the flagpole, in feet, is', accept=['35'],
                    exp=r'The scale factor is $\dfrac{21}{3} = 7$, so the flagpole is $7 \cdot 5 = 35$ feet tall.')),
    dict(ess=True, name='Rule 6: Area and perimeter of a triangle',
         rule=r'$A = \dfrac{1}{2}bh$ &nbsp;·&nbsp; the height is perpendicular to the base',
         say='Pick a base, then find the height that meets that base, or the line through it, at a right angle.',
         fig='s6',
         prob=r'In the triangle above, the base is $14$ and the dashed height is $9$. One of the other sides is $15$. What is the area of the triangle?',
         sol=r'<strong>Given:</strong> a base of $14$, a height of $9$ drawn to the line through the base, and a slanted side of $15$.<br><strong>Step 1: choose the base and its height.</strong> The height of $9$ is perpendicular to the line through the base of $14$.<br><strong>Step 2: use the formula.</strong> $\dfrac{1}{2} \cdot 14 \cdot 9 = 63$.<br><strong>Step 3: check what was not used.</strong> The side of $15$ is not needed. It is not perpendicular to the base.',
         trap=r'Using the slanted side as the height: $\dfrac{1}{2} \cdot 14 \cdot 15 = 105$. A height meets the line through the base at a right angle, and the side of $15$ does not.',
         micro=dict(q=r'A right triangle has legs of $11$ and $8$. Its area is', accept=['44'],
                    exp=r'The legs are a base and a height: $\dfrac{1}{2} \cdot 11 \cdot 8 = 44$.')),
    dict(ess=False, name='Rule 7: The triangle inequality',
         rule=r'the sum of any two sides is greater than the third &nbsp;·&nbsp; $a - b < c < a + b$',
         say='Subtract for the lower end and add for the upper end. The third side falls strictly between the two results.',
         prob=r'Two sides of a triangle have lengths $7$ and $11$, and the third side has a whole-number length. What are the smallest and largest possible lengths of the third side? How many whole-number lengths are possible?',
         sol=r'<strong>Given:</strong> sides of $7$ and $11$, and a third side with a whole-number length.<br><strong>Step 1: find the lower end.</strong> $11 - 7 = 4$, so the third side is greater than $4$.<br><strong>Step 2: find the upper end.</strong> $11 + 7 = 18$, so the third side is less than $18$.<br><strong>Step 3: read the range.</strong> The third side can be any whole number from $5$ to $17$.<br><strong>Step 4: count.</strong> $17 - 5 + 1 = 13$ lengths.',
         trap=r'Counting $4$ and $18$ as well, which gives $15$ lengths. A third side of $4$ or $18$ makes a flat figure, not a triangle.',
         micro=dict(q=r'Two sides of a triangle are $9$ and $4$. The largest whole-number length the third side can have is', accept=['12'],
                    exp=r'The third side is less than $9 + 4 = 13$, so the largest whole number is $12$.')),
    dict(ess=False, name='Rule 8: Scale factor: perimeter and area',
         rule=r'lengths and perimeters are multiplied by $k$ &nbsp;·&nbsp; areas are multiplied by $k^2$',
         say='Decide whether the quantity is a length or an area. A length uses the scale factor once, and an area uses it twice.',
         prob=r'Triangle $T$ has a perimeter of $30$ and an area of $36$. Triangle $U$ is similar to triangle $T$, and each side of $U$ is $2.5$ times the matching side of $T$. What are the perimeter and the area of triangle $U$?',
         sol=r'<strong>Given:</strong> a scale factor of $2.5$, a perimeter of $30$ and an area of $36$.<br><strong>Step 1: scale the perimeter.</strong> A perimeter is a length, so it is $2.5 \cdot 30 = 75$.<br><strong>Step 2: square the scale factor.</strong> $2.5^2 = 6.25$.<br><strong>Step 3: scale the area.</strong> $6.25 \cdot 36 = 225$.',
         trap=r'Multiplying the area by $2.5$, which gives $90$. The base and the height are each $2.5$ times as long, so the area is multiplied by $2.5$ twice.',
         micro=dict(q=r'Each side of a triangle is multiplied by $4$. The area of the triangle is multiplied by', accept=['16'],
                    exp=r'An area is multiplied by the square of the scale factor: $4^2 = 16$.')),
    dict(ess=False, name='Rule 9: Triangles with the same height',
         rule=r'same height: the areas are in the ratio of the bases',
         say='Find the vertex that the two triangles share. Their bases lie on one line, so they have the same height.',
         fig='s9',
         prob=r'In the figure above, $D$ is on side $\overline{BC}$ of $\triangle ABC$, and the area of $\triangle ABD$ is $24$. What is the area of $\triangle ADC$? What is the area of $\triangle ABC$?',
         sol=r'<strong>Given:</strong> pieces of $6$ and $9$ along the base, and an area of $24$ for the triangle on the piece of $6$.<br><strong>Step 1: name the shared height.</strong> Both triangles have the vertex $A$, and both bases are on the line through $B$ and $C$, so they have the same height.<br><strong>Step 2: compare the bases.</strong> $\dfrac{9}{6} = 1.5$.<br><strong>Step 3: scale the area.</strong> The area of $\triangle ADC$ is $1.5 \cdot 24 = 36$.<br><strong>Step 4: add.</strong> The area of $\triangle ABC$ is $24 + 36 = 60$.<br><strong>Check:</strong> the shared height is $\dfrac{2 \cdot 24}{6} = 8$. The whole base is $6 + 9 = 15$, and $\dfrac{1}{2} \cdot 15 \cdot 8 = 60$.',
         trap=r'Squaring the ratio of the bases, which gives $1.5^2 \cdot 24 = 54$. Squaring fits similar triangles. These two triangles are not similar. They have the same height, so their areas follow their bases.',
         micro=dict(q=r'A segment from one vertex of a triangle to the midpoint of the opposite side makes two triangles. The area of the whole triangle is $34$. The area of each of the two triangles is', accept=['17'],
                    exp=r'The two bases are equal and the height is the same, so each area is $\dfrac{34}{2} = 17$.')),
    dict(ess=False, name='Rule 10: The height to the hypotenuse',
         rule=r'$h^2 = d \cdot e$ &nbsp;·&nbsp; $a^2 = d \cdot c$, where $d$ is the piece next to leg $a$',
         say='Multiply the two pieces for the height. For a leg, multiply the piece next to it by the whole hypotenuse. Then take the square root.',
         fig='s10',
         prob=r'In the figure above, $\angle ACB$ is a right angle, and $\overline{CD}$ is perpendicular to $\overline{AB}$. What is the length of $\overline{CD}$? What is the length of $\overline{AC}$?',
         sol=r'<strong>Given:</strong> a right triangle whose height splits the hypotenuse into pieces of $5$ and $20$.<br><strong>Step 1: find the height.</strong> Its square is the product of the pieces, $5 \cdot 20 = 100$, so the length of $\overline{CD}$ is $\sqrt{100} = 10$.<br><strong>Step 2: find the hypotenuse.</strong> $5 + 20 = 25$.<br><strong>Step 3: find the leg.</strong> The piece next to $\overline{AC}$ is $5$, so the square of $\overline{AC}$ is $5 \cdot 25 = 125$. The length of $\overline{AC}$ is $\sqrt{125} = 5\sqrt{5}$, which is about $11.2$.<br><strong>Check:</strong> the small right triangle on the left has legs of $5$ and $10$, and $5^2 + 10^2 = 125$.',
         trap=r'Taking the height as the average of the two pieces, $\dfrac{5 + 20}{2} = 12.5$. The square of the height is the product of the pieces, so the height is $10$.',
         micro=dict(q=r'The height to the hypotenuse of a right triangle splits the hypotenuse into pieces of $3$ and $12$. The length of that height is', accept=['6'],
                    exp=r'The square of the height is $3 \cdot 12 = 36$, so the height is $\sqrt{36} = 6$.')),
]
LAST_STARRED_STEP_INDEX = 5

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Angles', items=[
        dict(q=r'Two angles form a straight line, and one of them measures $37^\circ$. The measure, in degrees, of the other angle is', accept=['143'],
             exp=r'$180^\circ - 37^\circ = 143^\circ$.'),
        dict(q=r'Two lines cross. One of the four angles measures $(2x + 6)^\circ$, and the angle across from it measures $84^\circ$. $x =$', accept=['39'],
             exp=r'Vertical angles are equal: $2x + 6 = 84$, so $2x = 78$ and $x = 39$.'),
        dict(q=r'The angles of a triangle measure $x^\circ$, $2x^\circ$ and $3x^\circ$. The measure, in degrees, of the largest angle is', accept=['90'],
             exp=r'$x + 2x + 3x = 180$, so $6x = 180$ and $x = 30$. The largest angle is $3 \cdot 30^\circ = 90^\circ$.'),
        dict(q=r'An isosceles triangle has a vertex angle of $96^\circ$. The measure, in degrees, of each base angle is', accept=['42'],
             exp=r'The base angles are equal, so each is $\dfrac{180^\circ - 96^\circ}{2} = 42^\circ$.'),
    ]),
    dict(sec='B. The Pythagorean theorem', items=[
        dict(q=r'A right triangle has legs of $12$ and $16$. The length of its hypotenuse is', accept=['20'],
             exp=r'$\sqrt{12^2 + 16^2} = \sqrt{400} = 20$. This is the $3\text{-}4\text{-}5$ triple times $4$.'),
        dict(q=r'A right triangle has a hypotenuse of $39$ and a leg of $15$. The length of the other leg is', accept=['36'],
             exp=r'$\sqrt{39^2 - 15^2} = \sqrt{1{,}296} = 36$. This is the $5\text{-}12\text{-}13$ triple times $3$.'),
        dict(q=r'A ship sails $12$ miles east and then $35$ miles north. Its distance, in miles, from where it started is', accept=['37'],
             exp=r'The two parts of the trip meet at a right angle: $\sqrt{12^2 + 35^2} = \sqrt{1{,}369} = 37$.'),
        dict(q=r'The diagonal of a rectangle is $15$, and one of its sides is $9$. The area of the rectangle is', accept=['108'],
             exp=r'The other side is $\sqrt{15^2 - 9^2} = \sqrt{144} = 12$, so the area is $9 \cdot 12 = 108$.'),
    ]),
    dict(sec='C. Special right triangles', items=[
        dict(q=r'A $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle has legs of $6\sqrt{2}$. The length of its hypotenuse is', accept=['12'],
             exp=r'The hypotenuse is a leg times $\sqrt{2}$: $6\sqrt{2} \cdot \sqrt{2} = 6 \cdot 2 = 12$.'),
        dict(q=r'A $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle has a hypotenuse of $22$. The length of its shortest side is', accept=['11'],
             exp=r'The hypotenuse is twice the short leg: $\dfrac{22}{2} = 11$.'),
        dict(q=r'A $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle has a long leg of $5\sqrt{3}$. The length of its hypotenuse is', accept=['10'],
             exp=r'The long leg is $x\sqrt{3}$, so $x = 5$, and the hypotenuse is $2 \cdot 5 = 10$.'),
        dict(mc=True, q=r'A square has sides of $8$. The length of its diagonal is',
             opts=[r'$8\sqrt{2}$', r'$8\sqrt{3}$', '$16$', r'$4\sqrt{2}$'], correct=0,
             exp=r'The diagonal splits the square into two $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangles, so it is a side times $\sqrt{2}$: $8\sqrt{2}$, which is about $11.3$.'),
    ]),
    dict(sec='D. Similar triangles', items=[
        dict(q=r'$\triangle ABC$ is similar to $\triangle DEF$. Side $\overline{AB}$ is $4$, and the matching side $\overline{DE}$ is $14$. If $\overline{BC}$ is $6$, the length of $\overline{EF}$ is', accept=['21'],
             exp=r'The scale factor is $\dfrac{14}{4} = 3.5$, so the matching side is $3.5 \cdot 6 = 21$.'),
        dict(q=r'A triangle with sides of $9$, $12$ and $18$ is similar to a triangle whose longest side is $24$. The length of the shortest side of the second triangle is', accept=['12'],
             exp=r'The longest sides match, so the scale factor is $\dfrac{24}{18} = \dfrac{4}{3}$. The shortest side is $\dfrac{4}{3} \cdot 9 = 12$.'),
        dict(q=r'In the figure below, the segment of length $x$ is parallel to the side of length $20$. $x =$', fig='f_d3', accept=['12'],
             exp=r'The small triangle has a side of $9$, and the matching side of the whole triangle is $9 + 6 = 15$. So $x = \dfrac{9}{15} \cdot 20 = 12$.'),
        dict(q=r'Two similar triangles have perimeters of $24$ and $60$. A side of $7$ in the smaller triangle matches a side of the larger triangle whose length is', accept=['17.5', '35/2'],
             exp=r'The scale factor is $\dfrac{60}{24} = 2.5$, so the side is $2.5 \cdot 7 = 17.5$.'),
    ]),
    dict(sec='E. Area, the triangle inequality and scale', items=[
        dict(q=r'A triangle has a base of $15$ and a height of $8$. Its area is', accept=['60'],
             exp=r'$\dfrac{1}{2} \cdot 15 \cdot 8 = 60$.'),
        dict(q=r'A triangle has an area of $52$ and a base of $13$. Its height is', accept=['8'],
             exp=r'$\dfrac{2 \cdot 52}{13} = 8$.'),
        dict(q=r'Two sides of a triangle are $6$ and $14$. The smallest whole-number length the third side can have is', accept=['9'],
             exp=r'The third side is greater than $14 - 6 = 8$, so the smallest whole number is $9$.'),
        dict(q=r'Two similar triangles have a scale factor of $5$, and the smaller triangle has an area of $7$. The area of the larger triangle is', accept=['175'],
             exp=r'Areas are multiplied by the square of the scale factor: $5^2 \cdot 7 = 25 \cdot 7 = 175$.'),
    ]),
    dict(sec='F. Triangles with the same height', items=[
        dict(q=r'A point on one side of a triangle splits that side into pieces of $5$ and $15$. A segment from the opposite vertex to that point makes two triangles, and the one on the piece of $5$ has an area of $14$. The area of the other triangle is', accept=['42'],
             exp=r'The bases are in the ratio $\dfrac{15}{5} = 3$, and the height is the same, so the area is $3 \cdot 14 = 42$.'),
        dict(q=r'A point on one side of a triangle splits that side into pieces of $8$ and $12$, and the area of the whole triangle is $90$. A segment from the opposite vertex to that point makes two triangles. The area of the one on the piece of $8$ is', accept=['36'],
             exp=r'That triangle has $\dfrac{8}{8 + 12} = \dfrac{2}{5}$ of the whole base and the same height, so its area is $\dfrac{2}{5} \cdot 90 = 36$.'),
        dict(q=r'A segment from one vertex of a triangle to the midpoint of the opposite side makes two triangles, and one of them has an area of $19.5$. The area of the whole triangle is', accept=['39'],
             exp=r'The two triangles have equal areas, so the whole area is $2 \cdot 19.5 = 39$.'),
        dict(q=r'Two triangles have the same height. Their bases are $9$ and $36$, and the triangle with the shorter base has an area of $11$. The area of the other triangle is', accept=['44'],
             exp=r'The bases are in the ratio $\dfrac{36}{9} = 4$, so the area is $4 \cdot 11 = 44$.'),
    ]),
    dict(sec='G. The height to the hypotenuse', items=[
        dict(q=r'The height to the hypotenuse of a right triangle splits the hypotenuse into pieces of $2$ and $32$. The length of the height is', accept=['8'],
             exp=r'The square of the height is $2 \cdot 32 = 64$, so the height is $\sqrt{64} = 8$.'),
        dict(q=r'A right triangle has legs of $45$ and $60$. The length of the height to its hypotenuse is', accept=['36'],
             exp=r'The hypotenuse is $75$, from the $3\text{-}4\text{-}5$ triple times $15$. The height is $\dfrac{45 \cdot 60}{75} = 36$.'),
        dict(q=r'The height to the hypotenuse of a right triangle is $12$. It splits the hypotenuse into two pieces, and one piece is $6$. The length of the other piece is', accept=['24'],
             exp=r'The product of the pieces is $12^2 = 144$, so the other piece is $\dfrac{144}{6} = 24$.'),
        dict(q=r'The height to the hypotenuse of a right triangle splits the hypotenuse into pieces of $7$ and $21$. The length of the shorter leg is', accept=['14'],
             exp=r'The hypotenuse is $7 + 21 = 28$. The shorter leg is next to the shorter piece, and its square is $7 \cdot 28 = 196$, so it is $\sqrt{196} = 14$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'In $\triangle ABC$, the measure of $\angle A$ is $62^\circ$ and the measure of $\angle B$ is $73^\circ$. What is the measure of $\angle C$?',
         options=[r'$28^\circ$', r'$45^\circ$', r'$107^\circ$', r'$135^\circ$'], correct=1,
         sol=r'<strong>Given:</strong> two angles of a triangle, $62^\circ$ and $73^\circ$.<br><br><strong>Add the known angles:</strong> $62^\circ + 73^\circ = 135^\circ$.<br><strong>Subtract from the angle sum:</strong> $180^\circ - 135^\circ = 45^\circ$.',
         trap=r'The three angles add to $180^\circ$, so the last step is a subtraction. Choice D adds the two given angles and stops. Choice C subtracts only $73^\circ$ from $180^\circ$. Choice A subtracts $62^\circ$ from $90^\circ$, which would fit a right triangle.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'A right triangle has legs that are $15$ inches and $20$ inches long. What is the length, in inches, of the hypotenuse?',
         options=['$5$', r'$5\sqrt{7}$', '$17.5$', '$25$'], correct=3,
         sol=r'<strong>Given:</strong> legs of $15$ inches and $20$ inches.<br><br><strong>Use the theorem:</strong> $\sqrt{15^2 + 20^2}$ $= \sqrt{225 + 400}$ $= \sqrt{625} = 25$ inches.<br><strong>A shortcut:</strong> $15$ and $20$ are $5 \cdot 3$ and $5 \cdot 4$, so this is the $3\text{-}4\text{-}5$ triple times $5$.',
         trap=r'Both given sides are legs, so the squares are added. Choice B subtracts the squares: $\sqrt{20^2 - 15^2} = \sqrt{175}$. Choice A subtracts the sides, and choice C averages them.'),
    dict(ess=True, type='mc', diff='Easy to medium', fig='p3',
         stem=r'In the figure shown, lines $\ell$ and $m$ are parallel. What is the value of $x$?',
         options=['$62$', '$118$', '$208$', '$242$'], correct=0,
         sol=r'<strong>Given:</strong> parallel lines, with an angle of $118^\circ$ and an angle of $x^\circ$ between them, on the same side of the transversal.<br><br><strong>Name the relationship:</strong> the two angles are same-side interior angles, so they add to $180^\circ$.<br><strong>Subtract:</strong> $x = 180 - 118 = 62$.',
         trap=r'One marked angle is obtuse and the other is acute, so they are not equal. Choice B sets them equal. Choice D subtracts from $360^\circ$, and choice C adds $90^\circ$ to $118^\circ$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'The hypotenuse of a $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle is $12$ centimeters long. What is the length, in centimeters, of each leg?',
         options=['$6$', r'$4\sqrt{3}$', r'$6\sqrt{2}$', r'$12\sqrt{2}$'], correct=2,
         sol=r'<strong>Given:</strong> a $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle with a hypotenuse of $12$.<br><br><strong>Use the pattern:</strong> the hypotenuse is a leg times $\sqrt{2}$, so each leg is the hypotenuse divided by $\sqrt{2}$.<br><strong>Simplify:</strong> $\dfrac{12}{\sqrt{2}} = \dfrac{12\sqrt{2}}{2} = 6\sqrt{2}$, which is about $8.5$.',
         trap=r'A leg is shorter than the hypotenuse, so divide by $\sqrt{2}$. Choice D multiplies by $\sqrt{2}$. Choice A takes half of the hypotenuse, which is the short leg of a $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle. Choice B divides by $\sqrt{3}$.'),
    dict(ess=True, type='mc', diff='Medium', fig='p5',
         stem=r'In the figure shown, the two triangles are similar, and equal angles are marked the same way. What is the value of $x$?',
         options=['$13$', '$15$', '$19$', '$90$'], correct=1,
         sol=r'<strong>Given:</strong> similar triangles. The sides of $6$ and $10$ match, because each is across from the angle with two arcs. The sides of $9$ and $x$ match, because each lies between the two marked angles.<br><br><strong>Find the scale factor:</strong> $\dfrac{10}{6} = \dfrac{5}{3}$.<br><strong>Scale the matching side:</strong> $x = \dfrac{5}{3} \cdot 9 = 15$.',
         trap=r'Similar triangles are related by multiplying, not by adding. Choice A adds $4$ to $9$, because $10$ is $4$ more than $6$. Choice C adds the given sides $9$ and $10$, and choice D multiplies them.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'An isosceles triangle has two sides of length $13$ and a base of length $24$. What is the area of the triangle?',
         options=['$60$', '$78$', '$120$', '$156$'], correct=0,
         sol=r'<strong>Given:</strong> two equal sides of $13$ and a base of $24$.<br><br><strong>Find the height:</strong> the height to the base cuts the base into two pieces of $12$, so the height is $\sqrt{13^2 - 12^2} = \sqrt{25} = 5$.<br><strong>Find the area:</strong> $\dfrac{1}{2} \cdot 24 \cdot 5 = 60$.',
         trap=r'The side of $13$ is slanted, so it is not the height. Choice D uses it as the height: $\dfrac{1}{2} \cdot 24 \cdot 13$. Choice C leaves out the $\dfrac{1}{2}$, and choice B pairs half of the base with the slanted side: $\dfrac{1}{2} \cdot 12 \cdot 13$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'An equilateral triangle has a perimeter of $30$ inches. What is the height of the triangle, in inches?',
         options=['$5$', r'$5\sqrt{2}$', r'$5\sqrt{3}$', '$10$'], correct=2,
         sol=r'<strong>Given:</strong> an equilateral triangle with a perimeter of $30$ inches.<br><br><strong>Find a side:</strong> $\dfrac{30}{3} = 10$ inches.<br><strong>Use the pattern:</strong> the height splits the triangle into two $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangles, each with a hypotenuse of $10$ and a short leg of $5$. The height is the long leg, $5\sqrt{3}$ inches, which is about $8.7$.',
         trap=r'The height is the long leg of a $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle. Choice A is the short leg, half of a side. Choice B uses the $45^\circ\text{-}45^\circ\text{-}90^\circ$ pattern, and choice D is a side of the triangle.'),
    dict(ess=True, type='mc', diff='Medium', fig='p8',
         stem=r'In the figure shown, $\overline{AB}$ is parallel to $\overline{CD}$, and $\overline{AD}$ and $\overline{BC}$ cross at $E$. What is the length of $\overline{AD}$?',
         options=['$7.5$', '$9$', '$10.8$', '$13.5$'], correct=3,
         sol=r'<strong>Given:</strong> parallel segments of $12$ and $15$, and a length of $6$ from $A$ to $E$.<br><br><strong>Name the similar triangles:</strong> the angles at $E$ are vertical angles, and the parallel segments make equal alternate interior angles at $A$ and $D$, so $\triangle ABE \sim \triangle DCE$.<br><strong>Find the scale factor:</strong> $\dfrac{15}{12} = 1.25$.<br><strong>Find the matching side:</strong> the side from $E$ to $D$ matches the side from $E$ to $A$, so it is $1.25 \cdot 6 = 7.5$.<br><strong>Add the two pieces:</strong> $6 + 7.5 = 13.5$.',
         trap=r'The question asks for the whole segment from $A$ to $D$. Choice A stops at the piece from $E$ to $D$. Choice B adds the difference between the parallel sides, $15 - 12 = 3$, to $6$. Choice C turns the scale factor upside down: $6 + 0.8 \cdot 6$.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'Two sides of a triangle have lengths $5$ and $12$. Which of the following could be the length of the third side?',
         options=['$5$', '$7$', '$13$', '$17$'], correct=2,
         sol=r'<strong>Given:</strong> sides of $5$ and $12$.<br><br><strong>Find the range:</strong> the third side is greater than $12 - 5 = 7$ and less than $12 + 5 = 17$.<br><strong>Check the choices:</strong> only $13$ is between $7$ and $17$.',
         trap=r'The ends of the range are not included. Choice B equals the difference of the two sides and choice D equals their sum, and each would make a flat figure. Choice A is less than the difference.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'Two similar triangles have areas of $32$ square centimeters and $72$ square centimeters. The shortest side of the smaller triangle is $12$ centimeters long. What is the length, in centimeters, of the shortest side of the larger triangle?',
         options=['$8$', '$18$', '$27$', '$52$'], correct=1,
         sol=r'<strong>Given:</strong> areas of $32$ and $72$, and a shortest side of $12$ in the smaller triangle.<br><br><strong>Compare the areas:</strong> $\dfrac{72}{32} = 2.25$.<br><strong>Find the scale factor:</strong> areas are multiplied by the square of the scale factor, so the scale factor is $\sqrt{2.25} = 1.5$.<br><strong>Scale the side:</strong> $1.5 \cdot 12 = 18$ centimeters.',
         trap=r'A ratio of areas is the square of the scale factor. Choice C multiplies the side by the ratio of the areas, $2.25$. Choice A divides the side by the scale factor, and choice D adds the difference between the areas, $40$, to the side.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'In $\triangle ABC$, point $D$ is on side $\overline{BC}$. The length of $\overline{BD}$ is $4$ inches, the length of $\overline{DC}$ is $10$ inches, and the area of $\triangle ABD$ is $18$ square inches. What is the area, in square inches, of $\triangle ABC$?',
         options=['$25.2$', '$45$', '$63$', '$112.5$'], correct=2,
         sol=r'<strong>Given:</strong> pieces of $4$ and $10$ along one side, and an area of $18$ for the triangle on the piece of $4$.<br><br><strong>Name the shared height:</strong> $\triangle ABD$ and $\triangle ADC$ both have the vertex $A$, and their bases are on the same line, so they have the same height.<br><strong>Compare the bases:</strong> $\dfrac{10}{4} = 2.5$.<br><strong>Scale the area:</strong> the area of $\triangle ADC$ is $2.5 \cdot 18 = 45$.<br><strong>Add the two areas:</strong> $18 + 45 = 63$.',
         trap=r'The question asks for the whole triangle. Choice B stops at the area of $\triangle ADC$. Choice D squares the ratio of the bases, $2.5^2 \cdot 18$, which fits similar triangles and not these two. Choice A turns the ratio upside down: $18 + 0.4 \cdot 18$.'),
    dict(ess=False, type='mc', diff='Medium-hard', fig='p12',
         stem=r'In the figure shown, $\angle ACB$ is a right angle, and $\overline{CD}$ is perpendicular to $\overline{AB}$. What is the length of $\overline{CD}$?',
         options=[r'$4\sqrt{3}$', '$8$', r'$8\sqrt{3}$', '$48$'], correct=0,
         sol=r'<strong>Given:</strong> a right triangle whose height splits the hypotenuse into pieces of $4$ and $12$.<br><br><strong>Use the height rule:</strong> the square of the height is the product of the two pieces, $4 \cdot 12 = 48$.<br><strong>Take the square root:</strong> $\sqrt{48} = 4\sqrt{3}$, which is about $6.9$.',
         trap=r'The height uses both pieces, and the last step is a square root. Choice D stops at $48$. Choices B and C are the two legs: $\sqrt{4 \cdot 16} = 8$ and $\sqrt{12 \cdot 16} = 8\sqrt{3}$.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard', fig='c1',
         stem=r'In the figure shown, lines $\ell$ and $m$ are parallel, and two segments meet at a point between them. What is the value of $x$?',
         options=['$41$', '$63$', '$76$', '$145$'], correct=1,
         sol=r'<strong>Given:</strong> parallel lines, an angle of $41^\circ$ at line $\ell$, an angle of $104^\circ$ at the bend, and an angle of $x^\circ$ at line $m$.<br><br><strong>Step 1: draw a helper line.</strong> Draw a line through the bend, parallel to $\ell$ and $m$. It splits the $104^\circ$ angle into an upper part and a lower part.<br><strong>Step 2: find the upper part.</strong> The upper part and the $41^\circ$ angle are alternate interior angles, so the upper part is $41^\circ$.<br><strong>Step 3: find the lower part.</strong> $104^\circ - 41^\circ = 63^\circ$.<br><strong>Step 4: match it to $x$.</strong> The lower part and the angle of $x^\circ$ are alternate interior angles, so $x = 63$.',
         trap=r'With a helper line through the bend, the angle at the bend is the sum of the two marked angles at the parallel lines. Choice A sets $x$ equal to the other marked angle. Choice C subtracts the bend angle from $180^\circ$, and choice D adds $41^\circ$ to $104^\circ$.'),
    dict(ess=True, type='mc', diff='Hard', fig='c2',
         stem=r'In the figure shown, $\overline{BD}$ is perpendicular to $\overline{AC}$, the measure of $\angle A$ is $45^\circ$, the measure of $\angle C$ is $30^\circ$, and the length of $\overline{AB}$ is $6\sqrt{2}$. What is the length of $\overline{AC}$?',
         options=['$12$', r'$6 + 6\sqrt{2}$', r'$6 + 6\sqrt{3}$', '$18$'], correct=2,
         sol=r'<strong>Given:</strong> a height that splits the triangle into a $45^\circ\text{-}45^\circ\text{-}90^\circ$ triangle on the left and a $30^\circ\text{-}60^\circ\text{-}90^\circ$ triangle on the right, and a hypotenuse of $6\sqrt{2}$ on the left.<br><br><strong>Step 1: solve the left triangle.</strong> Its hypotenuse is a leg times $\sqrt{2}$, so each leg is $6$. The shared height and the left piece of the base are both $6$.<br><strong>Step 2: solve the right triangle.</strong> The height of $6$ is across from the $30^\circ$ angle, so it is the short leg. The long leg, along the base, is $6\sqrt{3}$.<br><strong>Step 3: add the two pieces of the base.</strong> $6 + 6\sqrt{3}$, which is about $16.4$.',
         trap=r'The shared height links the two triangles, and each triangle has its own pattern. Choice B uses $\sqrt{2}$ for the right triangle as well. Choice D uses the hypotenuse of the right triangle, $12$, as its piece of the base. Choice A is that hypotenuse alone.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'The longer leg of a right triangle is $7$ centimeters longer than the shorter leg, and the hypotenuse is $13$ centimeters long. What is the area of the triangle, in square centimeters?',
         options=['$30$', '$32.5$', '$60$', '$78$'], correct=0,
         sol=r'<strong>Given:</strong> legs of $x$ and $x + 7$, and a hypotenuse of $13$.<br><br><strong>Step 1: look for a triple.</strong> The $5\text{-}12\text{-}13$ triple has a hypotenuse of $13$, and its legs differ by $12 - 5 = 7$. The legs are $5$ and $12$.<br><strong>Step 2: confirm with the theorem.</strong> $x^2 + (x + 7)^2 = 169$ holds for $x = 5$, because $25 + 144 = 169$.<br><strong>Step 3: find the area.</strong> $\dfrac{1}{2} \cdot 5 \cdot 12 = 30$.',
         trap=r'The two legs are the base and the height. Choice C leaves out the $\dfrac{1}{2}$. Choices B and D each use the hypotenuse as a height: $\dfrac{1}{2} \cdot 5 \cdot 13$ and $\dfrac{1}{2} \cdot 12 \cdot 13$.'),
    dict(ess=True, type='mc', diff='Hard', fig='c4',
         stem=r'In the figure shown, $\overline{DE}$ and $\overline{BC}$ are each perpendicular to $\overline{AC}$. What is the length of $\overline{AB}$?',
         options=['$6.5$', '$7.5$', '$13$', '$19.5$'], correct=3,
         sol=r'<strong>Given:</strong> two right triangles that share $\angle A$, with lengths of $12$, $6$ and $5$ marked in the figure.<br><br><strong>Step 1: find the hypotenuse of the small triangle.</strong> Its legs are $12$ and $5$, so the side from $A$ to $D$ is $\sqrt{12^2 + 5^2} = \sqrt{169} = 13$.<br><strong>Step 2: name the similar triangles.</strong> Both triangles have a right angle, and both contain $\angle A$, so $\triangle ADE \sim \triangle ABC$.<br><strong>Step 3: find the scale factor.</strong> The side from $A$ to $C$ is $12 + 6 = 18$, so the scale factor is $\dfrac{18}{12} = 1.5$.<br><strong>Step 4: scale the hypotenuse.</strong> $1.5 \cdot 13 = 19.5$.',
         trap=r'The question asks for the hypotenuse of the large triangle. Choice C stops at the hypotenuse of the small triangle. Choice B is the vertical side of the large triangle, $1.5 \cdot 5$. Choice A is the part of the hypotenuse from $D$ to $B$, $19.5 - 13$.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'In $\triangle ABC$, point $D$ is on $\overline{AB}$ and point $E$ is on $\overline{AC}$, and $\overline{DE}$ is parallel to $\overline{BC}$. The length of $\overline{AD}$ is $8$, the length of $\overline{DB}$ is $2$, and the area of $\triangle ADE$ is $32$ square inches. What is the area, in square inches, of quadrilateral $DBCE$?',
         options=['$8$', '$18$', '$40$', '$50$'], correct=1,
         sol=r'<strong>Given:</strong> a segment parallel to the base, pieces of $8$ and $2$ along one side, and a small triangle with an area of $32$.<br><br><strong>Step 1: find the scale factor.</strong> The whole side is $8 + 2 = 10$, so the scale factor from the small triangle to the whole triangle is $\dfrac{10}{8} = \dfrac{5}{4}$.<br><strong>Step 2: scale the area.</strong> Areas are multiplied by $\left(\dfrac{5}{4}\right)^2 = \dfrac{25}{16}$, and $\dfrac{25}{16} \cdot 32 = 50$.<br><strong>Step 3: subtract.</strong> The quadrilateral is the whole triangle without the small triangle: $50 - 32 = 18$.',
         trap=r'The quadrilateral is what remains when the small triangle is removed from the whole triangle. Choice D stops at the area of the whole triangle. Choice C multiplies the area by the scale factor without squaring it. Choice A takes $\dfrac{2}{8}$ of the small area.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'The lengths of two sides of a triangle are $9$ and $14$, and the length of the third side is a whole number. What is the greatest possible perimeter of the triangle?',
         options=['$22$', '$29$', '$45$', '$46$'], correct=2,
         sol=r'<strong>Given:</strong> sides of $9$ and $14$, and a third side with a whole-number length.<br><br><strong>Step 1: find the upper end.</strong> The third side is less than $9 + 14 = 23$.<br><strong>Step 2: take the largest whole number.</strong> The third side can be at most $22$.<br><strong>Step 3: add the sides.</strong> $9 + 14 + 22 = 45$.',
         trap=r'The third side has to be less than the sum of the other two, not equal to it. Choice D uses a third side of $23$, which would make a flat figure. Choice A is the longest third side, not the perimeter. Choice B is the least possible perimeter, with a third side of $6$.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'Two angles of a triangle measure $39^\circ$ and $87^\circ$. What is the measure of the third angle?',
         opts=[r'$54^\circ$', r'$93^\circ$', r'$126^\circ$', r'$141^\circ$'], correct=0,
         exp=r'The angles add to $180^\circ$, and $39^\circ + 87^\circ = 126^\circ$, so the third angle is $180^\circ - 126^\circ = 54^\circ$. The value $126^\circ$ is the sum of the two given angles, and $93^\circ$ and $141^\circ$ each subtract only one of them.'),
    dict(q=r'A right triangle has a hypotenuse of $30$ and a leg of $24$. What is the length of the other leg?',
         opts=['$6$', '$18$', r'$6\sqrt{41}$', '$54$'], correct=1,
         exp=r'$\sqrt{30^2 - 24^2} = \sqrt{324} = 18$. This is the $3\text{-}4\text{-}5$ triple times $6$. The value $6\sqrt{41}$ adds the squares, and $6$ and $54$ subtract and add the sides without squaring them.'),
    dict(q=r'A tree casts a shadow $24$ feet long at the same time that a $5$-foot post casts a shadow $8$ feet long. How tall is the tree, in feet?',
         opts=['$3$', '$13$', '$15$', '$38.4$'], correct=2,
         exp=r'The scale factor from the post to the tree is $\dfrac{24}{8} = 3$, so the tree is $3 \cdot 5 = 15$ feet tall. The value $3$ is the scale factor, $13$ adds the two measurements of the post, and $38.4$ turns the proportion upside down.'),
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


def parallel_lines(deg, marks, w=330, name_t=True):
    """Lines l and m, parallel, and a transversal that meets them at `deg` degrees. Each mark is (crossing, region, text,
    options): crossing 0 is on l and 1 is on m; regions run counterclockwise from the ray that points right."""
    y1, y2 = 2.6, 0.0
    p1 = pt(5.3, y1); p2 = pt(5.3 - (y1 - y2) / math.tan(math.radians(deg)), y2)
    top = polar(p1, deg, 1.3); bot = polar(p2, deg + 180, 1.3)
    xl, xr = 0.0, 8.6
    f = frame([pt(xl, y2), pt(xr, y1), top, bot], w, ml=12, mr=30, mb=12, mt=14)
    f['segs'] = [seg(pt(xl, y1), pt(xr, y1)), seg(pt(xl, y2), pt(xr, y2)), seg(bot, top)]
    f['arcs'] = []
    for cross, region, t, kw in marks:
        p = (p1, p2)[cross]
        rays = [pt(p[0] + 1, p[1]), polar(p, deg, 1), pt(p[0] - 1, p[1]), polar(p, deg + 180, 1)]
        f['arcs'].append(ang(p, rays[region], rays[(region + 1) % 4], t, **kw))
    f['texts'] = [dict(at=pt(xr, y1), t='ℓ', dx=12), dict(at=pt(xr, y2), t='m', dx=12)]
    if name_t:
        f['texts'].append(dict(at=top, t='t', dx=11, dy=3))
    return f


def triangle_ext(a_deg, b_deg, c_deg, w=280):
    """A triangle with the given angles at the top (A), lower left (B) and lower right (C); the base is extended past C."""
    b = pt(0, 0); c = pt(6, 0)
    a = polar(b, b_deg, 6 * math.sin(math.radians(c_deg)) / math.sin(math.radians(a_deg)))
    d = pt(8.3, 0)
    f = frame([a, b, d], w, ml=16, mr=14, mb=14, mt=14)
    f['segs'] = [seg(a, b), seg(a, c), seg(b, d)]
    f['arcs'] = [ang(a, b, c, '%d%s' % (a_deg, DEG), r=18, lr=36), ang(b, c, a, '%d%s' % (b_deg, DEG), r=16, lr=33),
                 ang(c, a, b, '%d%s' % (c_deg, DEG), r=16, lr=33), ang(c, d, a, '%d%s' % (180 - c_deg, DEG), r=11, lr=30)]
    return f


def pyth_squares(a, b, c, w=270):
    """A right triangle with legs a (up) and b (right), and a square built on each of its three sides."""
    o, u, r_ = pt(0, 0), pt(0, a), pt(b, 0)
    sq_a = [o, u, pt(-a, a), pt(-a, 0)]
    sq_b = [o, r_, pt(b, -b), pt(0, -b)]
    sq_c = [u, r_, pt(b + a, b), pt(a, a + b)]
    f = frame(sq_a + sq_b + sq_c, w, ml=10, mr=10, mb=10, mt=10, note='%d + %d = %d' % (a * a, b * b, c * c))
    f['polys'] = [dict(pts=sq_a, cls='tile'), dict(pts=sq_b, cls='tile'), dict(pts=sq_c, cls='tile'), dict(pts=[o, u, r_], cls='shade')]
    f['segs'] = [seg(o, u), seg(o, r_), seg(u, r_)]
    f['rights'] = [right(o, u, r_, 8)]
    f['texts'] = [dict(at=pt(-a / 2, a / 2), t='%d² = %d' % (a, a * a)), dict(at=pt(b / 2, -b / 2), t='%d² = %d' % (b, b * b)),
                  dict(at=pt((a + b) / 2, (a + b) / 2), t='%d² = %d' % (c, c * c))]
    return f


def special_pair(w=340):
    """The two special right triangles side by side: half of a square, and half of an equilateral triangle."""
    o, r_, t, tl = pt(0, 0), pt(4, 0), pt(4, 4), pt(0, 4)
    g = 6.6                                                   # the second drawing starts here
    e0, em, e1, et = pt(g, 0), pt(g + 2.3, 0), pt(g + 4.6, 0), pt(g + 2.3, 2.3 * math.sqrt(3))
    f = frame([o, tl, e1, et], w, ml=16, mr=30, mb=26, mt=12)
    f['segs'] = [seg(o, tl, 'dash'), seg(tl, t, 'dash'), seg(o, r_), seg(r_, t), seg(o, t),
                 seg(e0, em, 'dash'), seg(e0, et, 'dash'), seg(em, e1), seg(e1, et), seg(et, em)]
    f['rights'] = [right(r_, o, t), right(em, e1, et)]
    f['sides'] = [side(o, r_, 'x', -13), side(r_, t, 'x', -12), side(o, t, 'x√2', 18),
                  side(em, e1, 'x', -13), side(em, et, 'x√3', 21, f=0.25), side(e1, et, '2x', -15)]
    f['arcs'] = [ang(o, r_, t, '45' + DEG, r=24, lr=42), ang(t, o, r_, '45' + DEG, r=24, lr=42),
                 ang(et, em, e1, '30' + DEG, r=38, lr=68, dx=1), ang(e1, et, em, '60' + DEG, r=17, lr=32)]
    return f


def two_similar(small, k, w=340):
    """Triangle ABC with sides AB, BC, AC, and the similar triangle DEF, k times as large, beside it."""
    ab, bc, ac = small
    a, c = pt(0, 0), pt(ac, 0); b = apex(a, c, ab, bc)
    g = ac + 3.6
    d, f_ = pt(g, 0), pt(g + k * ac, 0); e = pt(g + k * b[0], k * b[1])
    f = frame([a, f_, e], w, ml=20, mr=20, mb=28, mt=22)
    f['segs'] = [seg(a, b), seg(b, c), seg(a, c), seg(d, e), seg(e, f_), seg(d, f_)]
    f['sides'] = [side(a, b, num(ab), 13), side(b, c, num(bc), 13), side(a, c, num(ac), -14),
                  side(d, e, num(k * ab), 13), side(e, f_, num(k * bc), 13), side(d, f_, num(k * ac), -14)]
    f['pts'] = [letter(a, 'A', 200), letter(b, 'B', 90), letter(c, 'C', -50), letter(d, 'D', 230), letter(e, 'E', 90), letter(f_, 'F', -20)]
    return f


def cut_triangle(top, low, base, ax, lab, w=300, letters=False, right_labels=None):
    """Triangle ABC on the base BC, with a segment DE parallel to the base. D is `top` from A along AB, and DB is `low`."""
    ab = top + low
    b, c, a = pt(0, 0), pt(base, 0), pt(ax, math.sqrt(ab * ab - ax * ax))
    d, e = along(a, b, top / ab), along(a, c, top / ab)
    f = frame([a, b, c], w, ml=30, mr=30, mb=28, mt=24 if letters else 12)
    f['segs'] = [seg(a, b), seg(a, c), seg(b, c), seg(d, e)]
    f['sides'] = [side(d, a, lab['top'], 13), side(b, d, lab['low'], 13), side(d, e, lab['seg'], -13), side(b, c, lab['base'], -14)]
    if right_labels:
        f['sides'] += [side(a, e, right_labels[0], 13), side(e, c, right_labels[1], 13)]
    if letters:
        out_l = math.degrees(math.atan2(a[1] - b[1], a[0] - b[0])) + 90      # straight out from side AB
        out_r = math.degrees(math.atan2(a[1] - c[1], a[0] - c[0])) - 90      # straight out from side AC
        f['pts'] = [letter(a, 'A', 90), letter(b, 'B', 200), letter(c, 'C', -20), letter(d, 'D', out_l, d=13), letter(e, 'E', out_r, d=13)]
    return f


def outside_height(base, height, apex_x, w=300, slanted=None, shade=True):
    """A triangle on a horizontal base whose height falls outside it: the apex is above a point past one end of the base."""
    b0, b1, t, ft = pt(0, 0), pt(base, 0), pt(apex_x, height), pt(apex_x, 0)
    near = b1 if apex_x > base else b0                      # the end of the base nearer the foot of the height
    f = frame([b0, b1, t, ft], w, ml=30 if apex_x < 0 else 14, mr=34 if apex_x > base else 14, mb=28, mt=14)
    if shade:
        f['polys'] = [dict(pts=[b0, b1, t], cls='shade')]
    f['segs'] = [seg(b0, b1), seg(b1, t), seg(b0, t), seg(near, ft, 'dash'), seg(t, ft, 'dash')]
    f['rights'] = [right(ft, t, near, 8)]
    f['sides'] = [side(b0, b1, num(base), -14), side(ft, t, num(height), -14 if apex_x > base else 14)]
    if slanted:
        f['sides'].append(side(near, t, slanted, 13 if apex_x < 0 else -13))
    return f


def scale_pair(w=320):
    """A small triangle, and a triangle with sides twice as long, cut into four copies of the small one."""
    s = [pt(0, 0), pt(2, 0), pt(0.8, 1.6)]
    g = 3.5
    big = [pt(g, 0), pt(g + 4, 0), pt(g + 1.6, 3.2)]
    m01, m02, m12 = along(big[0], big[1], 0.5), along(big[0], big[2], 0.5), along(big[1], big[2], 0.5)
    f = frame(s + big, w, ml=16, mr=16, mb=12, mt=12, note='Twice the side lengths, four times the area')
    f['polys'] = [dict(pts=s, cls='shade'), dict(pts=big, cls='shade')]
    f['segs'] = [seg(s[0], s[1]), seg(s[1], s[2]), seg(s[0], s[2]), seg(big[0], big[1]), seg(big[1], big[2]), seg(big[0], big[2]),
                 seg(m01, m02, 'thin'), seg(m02, m12, 'thin'), seg(m01, m12, 'thin')]
    mid = lambda *ps: pt(sum(p[0] for p in ps) / 3, sum(p[1] for p in ps) / 3)
    f['texts'] = [dict(at=mid(*s), t='1', cls='up'), dict(at=mid(big[0], m01, m02), t='1', cls='up'), dict(at=mid(m01, big[1], m12), t='2', cls='up'),
                  dict(at=mid(m01, m02, m12), t='3', cls='up'), dict(at=mid(m02, m12, big[2]), t='4', cls='up')]
    return f


def isosceles_ext(vertex, base, w=280):
    """Isosceles triangle ABC with its vertex angle at A; the base BC is extended to D, and the exterior angle at C is x."""
    b, c = pt(0, 0), pt(base, 0)
    a = pt(base / 2, base / 2 / math.tan(math.radians(vertex / 2)))
    d = pt(base * 1.42, 0)
    f = frame([a, b, d], w, ml=22, mr=22, mb=24, mt=24)
    f['segs'] = [seg(a, b), seg(a, c), seg(b, d)]
    f['ticks'] = [dict(a=a, b=b, n=1), dict(a=a, b=c, n=1)]
    f['arcs'] = [ang(a, b, c, '%d%s' % (vertex, DEG), r=22, lr=42), ang(c, d, a, 'x' + DEG, r=13, lr=29)]
    f['pts'] = [letter(a, 'A', 90), letter(b, 'B', 200), letter(c, 'C', 270, dx=-4), letter(d, 'D', 270)]
    return f


def lot(wd, ht, w=300):
    """A rectangle drawn to scale with its diagonal."""
    o, r_, t, tl = pt(0, 0), pt(wd / 10, 0), pt(wd / 10, ht / 10), pt(0, ht / 10)
    f = frame([o, t], w, ml=50, mr=14, mb=30, mt=12)
    f['polys'] = [dict(pts=[o, r_, t, tl], cls='tile')]
    f['segs'] = [seg(o, t, 'dash')]
    f['sides'] = [side(o, r_, '%d ft' % wd, -15, cls='up'), side(o, tl, '%d ft' % ht, 24, cls='up')]
    return f


def tri_30(hyp, w=300):
    """A 30-60-90 triangle with its right angle at the lower left and its 30 degree angle at the lower right."""
    x = hyp / 2
    c, b, a = pt(0, 0), pt(x * math.sqrt(3), 0), pt(0, x)
    f = frame([a, b, c], w, ml=16, mr=26, mb=14, mt=22)
    f['segs'] = [seg(a, b), seg(b, c), seg(c, a)]
    f['rights'] = [right(c, a, b)]
    f['sides'] = [side(a, b, num(hyp), -14)]
    f['arcs'] = [ang(b, c, a, '30' + DEG, r=36, lr=60, dy=-1)]
    return f


def similar_marked(small, large, deg, w=340):
    """Two similar triangles. In each, the lower left angle carries one arc and the lower right angle carries two arcs."""
    s_left, s_base = small
    k = large / s_left
    a, c = pt(0, 0), pt(s_base, 0); b = polar(a, deg, s_left)
    g = s_base + 2.6
    d, f_ = pt(g, 0), pt(g + k * s_base, 0); e = polar(d, deg, k * s_left)
    f = frame([a, f_, e], w, ml=22, mr=14, mb=28, mt=12)
    f['segs'] = [seg(a, b), seg(b, c), seg(a, c), seg(d, e), seg(e, f_), seg(d, f_)]
    f['arcs'] = [ang(a, c, b, r=13), ang(c, b, a, r=12), ang(c, b, a, r=16), ang(d, f_, e, r=13), ang(f_, e, d, r=12), ang(f_, e, d, r=16)]
    f['sides'] = [side(a, b, num(s_left), 13), side(a, c, num(s_base), -14), side(d, e, num(large), 13), side(d, f_, 'x', -14)]
    return f


def bowtie(ab, cd, ae, w=280, theta=125):
    """Segments AD and BC cross at E, with AB parallel to CD: two similar triangles that meet at E."""
    k = cd / ab
    e = pt(0, 0); a = polar(e, theta, ae); b = pt(a[0] + ab, a[1])
    d, c = pt(-k * a[0], -k * a[1]), pt(-k * b[0], -k * b[1])
    f = frame([a, b, c, d], w, ml=24, mr=24, mb=28, mt=28)
    f['segs'] = [seg(a, b), seg(c, d), seg(a, d), seg(b, c)]
    f['sides'] = [side(a, b, num(ab), 13), side(c, d, num(cd), -14), side(e, a, num(ae), 13)]
    f['pts'] = [letter(a, 'A', 160), letter(b, 'B', 20), letter(c, 'C', 200), letter(d, 'D', -20),
                letter(e, 'E', (math.degrees(math.atan2(b[1], b[0])) + math.degrees(math.atan2(d[1], d[0]))) / 2, d=17)]   # in the middle of the opening on the right
    return f


def zigzag(top, bend, w=320):
    """Parallel lines l and m with a bend between them: a segment leaves l at `top` degrees and a segment leaves m at x degrees."""
    x = bend - top
    y1, yq, y2 = 3.1, 1.75, 0.0
    p = pt(1.5, y1); q = pt(p[0] + (y1 - yq) / math.tan(math.radians(top)), yq); r_ = pt(q[0] - (yq - y2) / math.tan(math.radians(x)), y2)
    xl, xr = 0.0, 6.6
    f = frame([pt(xl, y2), pt(xr, y1)], w, ml=12, mr=30, mb=14, mt=14)
    f['segs'] = [seg(pt(xl, y1), pt(xr, y1)), seg(pt(xl, y2), pt(xr, y2)), seg(p, q), seg(q, r_)]
    f['arcs'] = [ang(p, pt(p[0] + 1, y1), q, '%d%s' % (top, DEG), r=30, lr=50), ang(r_, pt(r_[0] + 1, y2), q, 'x' + DEG, r=18, lr=34),
                 ang(q, p, r_, '%d%s' % (bend, DEG), r=13, lr=36)]
    f['texts'] = [dict(at=pt(xr, y1), t='ℓ', dx=12), dict(at=pt(xr, y2), t='m', dx=12)]
    return f


def two_special(bd, w=340):
    """Triangle ABC with the height BD: a 45-45-90 triangle on the left and a 30-60-90 triangle on the right."""
    a, d, b, c = pt(0, 0), pt(bd, 0), pt(bd, bd), pt(bd + bd * math.sqrt(3), 0)
    f = frame([a, b, c], w, ml=22, mr=22, mb=26, mt=24)
    f['segs'] = [seg(a, b), seg(b, c), seg(a, c), seg(b, d, 'dash')]
    f['rights'] = [right(d, b, c, 8)]
    f['arcs'] = [ang(a, d, b, '45' + DEG, r=22, lr=40), ang(c, b, d, '30' + DEG, r=36, lr=60, dy=-1)]
    f['sides'] = [side(a, b, '%d√2' % bd, 19)]
    f['pts'] = [letter(a, 'A', 200), letter(b, 'B', 90), letter(c, 'C', -20), letter(d, 'D', 270)]
    return f


def nested_right(ae, ec, de, w=340):
    """Right triangle ABC with its right angle at C, and a segment DE perpendicular to AC that cuts off the right triangle ADE."""
    a, e, c, d = pt(0, 0), pt(ae, 0), pt(ae + ec, 0), pt(ae, de)
    b = pt(ae + ec, de * (ae + ec) / ae)
    f = frame([a, c, b], w, ml=22, mr=24, mb=28, mt=24)
    f['segs'] = [seg(a, c), seg(a, b), seg(b, c), seg(d, e)]
    f['rights'] = [right(e, a, d, 8), right(c, a, b, 8)]
    f['sides'] = [side(a, e, num(ae), -14), side(e, c, num(ec), -14), side(e, d, num(de), -12)]
    f['pts'] = [letter(a, 'A', 200), letter(b, 'B', 60), letter(c, 'C', -30), letter(d, 'D', 115), letter(e, 'E', 270)]
    return f


def split_triangle(bd, dc, ax, height, w=300, show_height=None):
    """Triangle ABC on the base BC, with D on BC and the segment AD. With show_height, the dashed height from A is drawn and labeled."""
    b, d, c, a = pt(0, 0), pt(bd, 0), pt(bd + dc, 0), pt(ax, height)
    f = frame([a, b, c], w, ml=24, mr=24, mb=30, mt=24)
    f['segs'] = [seg(a, b), seg(a, c), seg(b, c), seg(a, d)]
    f['sides'] = [side(b, d, num(bd), -14), side(d, c, num(dc), -14)]
    if show_height:
        ft = pt(ax, 0)
        f['segs'].append(seg(a, ft, 'dash'))
        f['rights'] = [right(ft, a, c, 7)]
        f['sides'].append(side(ft, a, show_height, 11))
    f['pts'] = [letter(a, 'A', 90), letter(b, 'B', 200), letter(c, 'C', -20), letter(d, 'D', 270)]
    return f


def right_height(d, e, lab, w=320):
    """Right triangle ABC with its right angle at C, drawn on its hypotenuse AB. The height CD splits AB into AD = d and DB = e."""
    h = math.sqrt(d * e)
    a, ft, b, c = pt(0, 0), pt(d, 0), pt(d + e, 0), pt(d, h)
    f = frame([a, b, c], w, ml=24, mr=24, mb=30, mt=24)
    f['segs'] = [seg(a, c), seg(c, b), seg(a, b), seg(c, ft, 'dash')]
    f['rights'] = [right(c, a, b, 8), right(ft, c, b, 7)]
    f['sides'] = [side(a, ft, lab['d'], -14), side(ft, b, lab['e'], -14)] + ([side(ft, c, lab['h'], -12)] if lab.get('h') else [])
    f['pts'] = [letter(a, 'A', 200), letter(b, 'B', -20), letter(c, 'C', 90), letter(ft, 'D', 270)]
    return f


FIGS = {}
FIGS['r_par'] = parallel_lines(PAR['deg'], [(k, region, '%d%s' % (PAR['deg'] if region % 2 == 0 else 180 - PAR['deg'], DEG),
                                             dict(r=0, lr=31) if region % 2 == 0 else dict(r=0, lr=23)) for k in (0, 1) for region in range(4)])
FIGS['r_par']['alt'] = ('parallel lines l and m crossed by a transversal t; at each crossing the two acute angles are marked 65 degrees '
                        'and the two obtuse angles are marked 115 degrees')
FIGS['r_tri'] = triangle_ext(TRI['A'], TRI['B'], TRI['C'])
FIGS['r_tri']['alt'] = ('a triangle with interior angles of 50, 70 and 60 degrees; one side is extended past the 60 degree angle, '
                        'and the exterior angle there is marked 120 degrees')
FIGS['r_pyth'] = pyth_squares(PYTH['a'], PYTH['b'], PYTH['c'])
FIGS['r_pyth']['alt'] = 'a right triangle with legs 3 and 4 and hypotenuse 5, with a square built on each side; the squares have areas 9, 16 and 25, and 9 + 16 = 25'
FIGS['r_special'] = special_pair()
FIGS['r_special']['alt'] = ('two right triangles. The first is half of a square, with angles of 45 degrees, legs x and x, and hypotenuse x times the square root of 2. '
                            'The second is half of an equilateral triangle, with angles of 30 and 60 degrees, the short leg x across from the 30 degree angle, the long leg x times the square root of 3, and hypotenuse 2x')
FIGS['r_sim'] = two_similar(SIM['small'], SIM['k'])
FIGS['r_sim']['alt'] = 'triangle ABC with sides AB = 4, BC = 6 and AC = 8, and a larger similar triangle DEF with sides DE = 6, EF = 9 and DF = 12'
FIGS['r_cut'] = cut_triangle(CUT['top'], CUT['low'], CUT['base'], 4, dict(top=num(CUT['top']), low=num(CUT['low']), seg='x', base=num(CUT['base'])), w=280)
FIGS['r_cut']['alt'] = ('a triangle with a base of 12 and a segment of length x drawn parallel to the base; the segment cuts one side '
                        'into a piece of 6 next to the top vertex and a piece of 3 next to the base')
FIGS['r_area'] = outside_height(AREA['base'], AREA['height'], AREA['base'] + AREA['over'])
FIGS['r_area']['alt'] = ('an obtuse triangle with a base of 10; its height of 6 is drawn as a dashed line outside the triangle, '
                         'meeting the dashed extension of the base at a right angle')
FIGS['r_scale'] = scale_pair()
FIGS['r_scale']['alt'] = 'a small triangle, and a similar triangle with sides twice as long that is cut into 4 triangles the same size as the small one'
FIGS['s1'] = parallel_lines(S1['deg'], [(0, 2, S1['top'], dict(r=16, lr=62, dx=-12)), (1, 0, S1['bottom'], dict(r=16, lr=62, dx=12))], w=340, name_t=False)
FIGS['s1']['alt'] = ('parallel lines l and m crossed by a transversal; between the lines, the angle on the left of the transversal at line l is marked (3x + 12) degrees, '
                     'and the angle on the right of the transversal at line m is marked (5x - 28) degrees')
FIGS['s2'] = isosceles_ext(S2['vertex'], S2['base'])
FIGS['s2']['alt'] = ('isosceles triangle ABC with tick marks on sides AB and AC and an angle of 52 degrees at A; the base BC is extended '
                     'to the point D, and the exterior angle ACD is marked x degrees')
FIGS['s3'] = lot(S3['w'], S3['h'])
FIGS['s3']['alt'] = 'a rectangle 150 feet long and 80 feet wide with a dashed diagonal from one corner to the opposite corner'
FIGS['s4'] = tri_30(S4['hyp'])
FIGS['s4']['alt'] = 'a right triangle with a hypotenuse of 14 and an angle of 30 degrees; the right angle is marked, and the two legs are not labeled'
FIGS['s5'] = cut_triangle(S5['ad'], S5['db'], S5['x'], 10.5, dict(top=num(S5['ad']), low=num(S5['db']), seg=num(S5['de']), base='x'), w=360,
                          letters=True, right_labels=(num(S5['ae']), 'y'))
FIGS['s5']['alt'] = ('triangle ABC with D on side AB and E on side AC, and segment DE parallel to BC; AD = 9, DB = 3, DE = 12, AE = 6, '
                     'BC is labeled x and EC is labeled y')
FIGS['s6'] = outside_height(S6['base'], S6['height'], -math.sqrt(S6['side'] ** 2 - S6['height'] ** 2), w=320, slanted=num(S6['side']))
FIGS['s6']['alt'] = ('an obtuse triangle with a base of 14; its height of 9 is drawn as a dashed line outside the triangle, to the dashed extension '
                     'of the base, and the side that runs from the end of the base to the top of the height is 15')
FIGS['f_d3'] = cut_triangle(D3['top'], D3['low'], D3['base'], 9, dict(top=num(D3['top']), low=num(D3['low']), seg='x', base=num(D3['base'])), w=280)
FIGS['f_d3']['alt'] = ('a triangle with a base of 20 and a segment of length x drawn parallel to the base; the segment cuts one side '
                       'into a piece of 9 next to the top vertex and a piece of 6 next to the base')
FIGS['p3'] = parallel_lines(P3['deg'], [(0, 3, '%d%s' % (P3['given'], DEG), dict(r=13, lr=31)), (1, 0, 'x' + DEG, dict(r=18, lr=34))], w=320, name_t=False)
FIGS['p3']['alt'] = ('parallel lines l and m crossed by a transversal; between the lines and on the right of the transversal, '
                     'the angle at line l is marked 118 degrees and the angle at line m is marked x degrees')
FIGS['p5'] = similar_marked(P5['small'], P5['large'], P5['deg'])
FIGS['p5']['alt'] = ('two triangles; in each, the lower left angle has one arc and the lower right angle has two arcs. In the smaller triangle the left side is 6 '
                     'and the bottom side is 9. In the larger triangle the left side is 10 and the bottom side is x')
FIGS['p8'] = bowtie(P8['ab'], P8['cd'], P8['ae'])
FIGS['p8']['alt'] = ('segments AD and BC cross at E; segment AB, at the top, is 12, and segment CD, at the bottom, is 15; '
                     'the part of AD from A to E is 6')
FIGS['c1'] = zigzag(C1['top'], C1['bend'])
FIGS['c1']['alt'] = ('parallel lines l and m; a segment leaves line l at an angle of 41 degrees and a segment leaves line m at an angle of x degrees; '
                     'the two segments meet between the lines at an angle of 104 degrees')
FIGS['c2'] = two_special(C2['bd'])
FIGS['c2']['alt'] = ('triangle ABC with a dashed height from B to the point D on side AC; the angle at A is 45 degrees, the angle at C is 30 degrees, '
                     'and side AB is 6 times the square root of 2')
FIGS['c4'] = nested_right(C4['ae'], C4['ec'], C4['de'])
FIGS['c4']['alt'] = ('right triangle ABC with the right angle at C; E is on side AC and D is on side AB, and segment DE meets AC at a right angle; '
                     'AE = 12, EC = 6 and DE = 5')

FIGS['r_same'] = split_triangle(SAME['bd'], SAME['dc'], SAME['ax'], SAME['h'], show_height=num(SAME['h']))
FIGS['r_same']['alt'] = ('triangle ABC with the point D on side BC and a segment from A to D; BD = 4 and DC = 6; '
                         'a dashed height of 5 runs from A to side BC and meets it at a right angle between D and C')
FIGS['r_alt'] = right_height(ALT['d'], ALT['e'], dict(d=num(ALT['d']), e=num(ALT['e']), h='h'))
FIGS['r_alt']['alt'] = ('right triangle ABC with the right angle at C; a dashed height from C meets the hypotenuse AB at the point D, at a right angle; '
                        'AD = 4 and DB = 9, and the height CD is labeled h')
FIGS['s9'] = split_triangle(S9['bd'], S9['dc'], S9['ax'], S9['h'], w=320)
FIGS['s9']['alt'] = 'triangle ABC with the point D on side BC and a segment from A to D; BD = 6 and DC = 9'
FIGS['s10'] = right_height(S10['d'], S10['e'], dict(d=num(S10['d']), e=num(S10['e'])), w=340)
FIGS['s10']['alt'] = ('right triangle ABC with the right angle at C; a dashed height from C meets the hypotenuse AB at the point D, at a right angle; '
                      'AD = 5 and DB = 20')
FIGS['p12'] = right_height(P12['d'], P12['e'], dict(d=num(P12['d']), e=num(P12['e'])))
FIGS['p12']['alt'] = ('right triangle ABC with the right angle at C; a dashed height from C meets the hypotenuse AB at the point D, at a right angle; '
                      'AD = 4 and DB = 12')

TEST = dict(grader=[
    ('17.5', ['17.5', '35/2'], True), ('35/2', ['17.5', '35/2'], True), ('17.50', ['17.5', '35/2'], True), ('17', ['17.5', '35/2'], False), ('18', ['17.5', '35/2'], False),
    ('143', ['143'], True), ('143.0', ['143'], True), ('37', ['143'], False), ('143°', ['143'], False),
], not_accepted=[('f0_0', '37'), ('f1_1', '24'), ('f2_1', '44'), ('f3_3', '2.5'), ('f4_2', '8')])

# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for triangles and similar figures',
    chip='TRIANGLES, SIMILAR FIGURES',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>mark what you know on the figure, then find the triangle that connects it to what you need.</strong> '
               r'Most triangle questions take two or three short steps, and each step uses one rule: an angle sum, the Pythagorean theorem, a side pattern or a proportion. '
               r'When a question has no figure, sketch one and label it. When a figure has several triangles, decide which one holds the side or the angle you are after, '
               r'and whether a second triangle shares a side or an angle with it. Each question asks you to choose the rule, and the marks on the figure usually show which one fits.</p>'),
    note3='There is no time limit here. Sketch a quick figure when a question does not give one. Enter angle measures as numbers, without the degree symbol. '
          'One question is multiple choice, because its answer contains a square root.',
    ask='Before you compute, mark the given lengths and angles on the figure, or sketch a figure if there is none. '
        'Then name the rule that connects what is given to what the question asks for.',
    calc='These questions can be worked by hand, and the calculator can help with a square root or a decimal.',
    second_ideas='a bend between parallel lines, two special right triangles that share a side, a triple behind an equation, '
                 'a right triangle inside a larger one, the region between two similar triangles, a perimeter with a range of values',
    shape='When a figure has a right triangle, I ______ before I do anything else.',
    next_time='a triangle shows up',
    links=[
        'For more practice with these skills, see ' + link('test-prep/sat/SAT-Math-4-Triangles.html', 'SAT Math: Triangles') + ', '
        + link('test-prep/sat/SAT-Math-4B-Special-Right-Triangles.html', 'SAT Math: Special Right Triangles') + ' and '
        + link('test-prep/sat/SAT-Math-4C-Similar-Figures.html', 'SAT Math: Similar Figures'),
        'For the sine, cosine and tangent of an angle in a right triangle, see ' + link('test-prep/act/ACT-Math-Trigonometry.html', 'ACT Math: Trigonometry')
        + '. For a list of geometry formulas, see ' + link('test-prep/act/ACT-Geometry-Review.html', 'ACT Math: Geometry Review'),
    ],
    allowed=('transversal', 'triangle inequality', 'degree symbol'),     # words of the shell that this sheet uses in its own text
    gone=('Ratios, Rates', 'Official extra reps'),                       # this sheet's own title has the words "Similar Figures"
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
