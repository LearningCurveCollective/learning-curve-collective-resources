#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-14-Area-and-Volume.html from the linear-equations sheet's shell.
Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the content swaps.
This sheet covers area from a graph (find the key points first), volume as base area times height for
prisms and cylinders ("a box with two lids"), one third of base area times height for pyramids and cones,
working backward to a missing length, scale factors (k, k squared, k cubed, and what happens when only
one length changes), surface area and diagonals inside a solid (both unstarred). All questions use
original numbers.

Source: Tips 12 and 63 of the prep book Torin assigns (question types only, new numbers), and Torin's
asks of 2026-12-22: teach the general base-area-times-height rules first, with the shapes as cases, and
include the scale factor rule. The Similar Figures sheet teaches scale factors in full; Rule 5 here links to it.

It was copied from build_polynomials.py (the voice pass, figures carried into the tutor report, the curve
extensions for coordinate graphs). Solids are drawn as plain SVG pieces written in this file. The Desmos
badge comes from the shared helper written for the 2026-12 SAT sheets.
Answer key: verify_area_volume.py (same folder) recomputes every answer."""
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
OUT = ROOT + '/test-prep/sat/SAT-Math-14-Area-and-Volume.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
TRI_URL = SITE + 'test-prep/sat/SAT-Math-4-Triangles.html'
SIM_URL = SITE + 'test-prep/sat/SAT-Math-4C-Similar-Figures.html'
CIRC_URL = SITE + 'test-prep/sat/SAT-Math-8-Circle-Equations.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-15-Probability-and-Two-Way-Tables.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Probability and Two-Way Tables'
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

# ---------------------------------------------------------------- the Desmos badge (shared helper of 2026-12-22, pasted in)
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

# ---------------------------------------------------------------- TAB 1: RULES
SIM_LINK = '<a href="' + SIM_URL + '" ' + A_STYLE + '>Similar Figures</a>'
TRI_LINK = '<a href="' + TRI_URL + '" ' + A_STYLE + '>Triangles</a>'

RULES = ''.join([
    r'''
<p class="ref-intro">Area and volume questions on the SAT lean on a small number of ideas. For an area, find the lengths you need, then use a basic formula. For a volume, find the area of the base, then use the height. Rule 1 covers areas built from graphs in the $xy$-plane. Rules 2 and 3 give one volume rule for solids with two matching ends and one for solids that come to a point. Boxes, cylinders, cones and pyramids are cases of those two rules. Rule 4 works backward from a volume to a missing length, and Rule 5 shows what happens to perimeter, area and volume when a figure is scaled. Rules 6 and 7, on surface area and diagonals, come up less often. As you practice, start by identifying the question type. Then decide whether Desmos or a formula by hand makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span>''' + DZ_LEGEND + r'''</div>
''',
    rule(1, 'Area from a graph: find the key points first', True,
         lead(r'When a triangle or a rectangle is drawn on a graph, its corners sit at special points: intercepts, a vertex, or a point where two graphs cross. Find the coordinates of those points first. Then turn the coordinates into a base and a height, and use a basic area formula.') +
         fbox(frow('$x$-intercepts', r'set $y = 0$ and solve'),
              frow('$y$-intercept', r'set $x = 0$'),
              frow('vertex of a parabola', r'$x = -\dfrac{b}{2a}$, which is halfway between the $x$-intercepts'),
              frow('where two graphs cross', r'set the two expressions equal and solve'),
              frow('a horizontal length', r'right $x$-coordinate minus left $x$-coordinate'),
              frow('a vertical length', r'top $y$-coordinate minus bottom $y$-coordinate'),
              frow('then the area', r'triangle: $\tfrac{1}{2}bh$ &nbsp;·&nbsp; rectangle: $bh$')) +
         '<div class="fig-row">' + figslot('r1a').strip('\n') + figslot('r1b').strip('\n') + '</div>\n' +
         ex('A', r'The graph of $y = -x^2 + 25$ crosses the $x$-axis at $(-5, 0)$ and $(5, 0)$, and its vertex is $(0, 25)$. The triangle with those three corners has a base of $5 - (-5) = 10$ and a height of $25$. Its area is $\tfrac{1}{2}(10)(25) = 125$.') +
         ex('B', r'The graph of $y = -x^2 + 8x + 3$ crosses the $y$-axis at $P(0, 3)$. A parabola is symmetric, and the axis of this one is $x = 4$, so the point $Q$ at the same height is $(8, 3)$. With $R(8, 0)$ below $Q$ and the origin $O$, rectangle $OPQR$ is $8$ wide and $3$ tall. Its area is $8 \cdot 3 = 24$.') +
         ex('C', r'The line $y = 2x$ and the parabola $y = x^2 - 4x$ cross where $x^2 - 4x = 2x$. Then $x^2 - 6x = 0$, so $x = 0$ or $x = 6$. The crossing point away from the origin is $P(6, 12)$. With $Q(6, 0)$ below $P$, right triangle $OPQ$ has legs of $6$ and $12$. Its area is $\tfrac{1}{2}(6)(12) = 36$.') +
         note(r'Desmos can help you find these points: graph the equations, then click the gray dots at the intercepts, the vertex and the crossings. You still choose which points form the base and the height. A length is a positive number, even when a coordinate is negative.'),
         dbadge(1, 2, 'Read the gray dots') + dbadge(1, 3, 'Intersections solve systems, and many single equations')),
    rule(2, 'Prisms and cylinders: base area times height', True,
         lead(r'Picture a box with two lids. A prism or a cylinder has two identical, parallel ends, and the same cross-section all the way through. Find the area of one lid, then multiply by the distance between the lids. The shape of the lid does not change the rule.') +
         fbox(frow('the rule', r'$V = Bh$, where $B$ is the area of the base (the lid) and $h$ is the height')) +
         table(['Solid', 'The lid', 'Lid area', 'Volume'],
               [['rectangular box', 'rectangle', r'$\ell w$', r'$\ell wh$'],
                ['cube', 'square', r'$s^2$', r'$s^3$'],
                ['cylinder', 'circle', r'$\pi r^2$', r'$\pi r^2 h$'],
                ['triangular prism', 'triangle', r'$\tfrac{1}{2}ba$', r'$\tfrac{1}{2}ba \cdot h$'],
                ['any other prism', 'any flat shape', r'$B$', r'$Bh$']]) +
         '<div class="fig-row">' + figslot('r2a').strip('\n') + figslot('r2b').strip('\n') + figslot('r2c').strip('\n') + '</div>\n' +
         ex('A', r'A box is $9$ long, $4$ wide and $5$ tall. The lid is a rectangle with an area of $9 \cdot 4 = 36$, so the volume is $36 \cdot 5 = 180$.') +
         ex('B', r'A cylinder has a radius of $3$ and a height of $7$. The lid is a circle with an area of $\pi(3)^2 = 9\pi$, so the volume is $9\pi \cdot 7 = 63\pi$.') +
         ex('C', r'A prism has two ends that are right triangles with legs of $6$ and $5$, and the ends are $11$ apart. Each end has an area of $\tfrac{1}{2}(6)(5) = 15$, so the volume is $15 \cdot 11 = 165$.') +
         ex('D', r'A pool has the same L-shaped floor plan at each depth. The floor has an area of $28$ square meters, and the water is $2$ meters deep. The water has a volume of $28 \cdot 2 = 56$ cubic meters. You need the area of the floor, not its shape.') +
         note(r'In the table, $b$ and $a$ are the base and the height of the triangle. The height of a prism is the distance between its two lids, measured straight across. When a prism lies on its side, that distance may be called its length. A volume is measured in cubic units, such as cubic inches.')),
    rule(3, 'Pyramids and cones: one third of base area times height', True,
         lead(r'A pyramid or a cone has one base and comes to a point. Its volume is one third of the volume of the prism or cylinder with the same base and the same height. Find the area of the base, multiply by the height, and take one third.') +
         fbox(frow('the rule', r'$V = \dfrac{1}{3}Bh$'),
              frow('cone', r'the base is a circle: $V = \dfrac{1}{3}\pi r^2 h$'),
              frow('pyramid with a rectangular base', r'$V = \dfrac{1}{3}\ell wh$'),
              frow('the height', r'measured straight down from the point to the base, at a right angle'),
              frow('slant height of a cone', r'the radius, the height and the slant height $s$ form a right triangle: $r^2 + h^2 = s^2$')) +
         '<div class="fig-row">' + figslot('r3a').strip('\n') + figslot('r3b').strip('\n') + '</div>\n' +
         ex('A', r'A cone has a radius of $6$ and a height of $5$. Its base has an area of $36\pi$, so its volume is $\dfrac{1}{3}(36\pi)(5) = 60\pi$.') +
         ex('B', r'A pyramid has a square base with sides of $9$ and a height of $4$. Its base has an area of $81$, so its volume is $\dfrac{1}{3}(81)(4) = 108$.') +
         ex('C', r'A cone has a radius of $8$ and a slant height of $17$. First find the height: $8^2 + h^2 = 17^2$ gives $h^2 = 225$, so $h = 15$. The volume is $\dfrac{1}{3}(64\pi)(15) = 320\pi$.') +
         note(r'The reference sheet in the SAT Math section lists the volume formulas for a rectangular box, a cylinder, a sphere, a cone and a pyramid. You can look them up during the test, so focus on what each letter means. A sphere is its own case: $V = \dfrac{4}{3}\pi r^3$.')),
    rule(4, 'Work backward to a missing length', True,
         lead(r'Many questions give the volume and ask for a radius, a height or an edge. Write the formula, substitute what you know, and solve for the one letter that is left. When two solids are compared, write a formula for each one and set them equal.') +
         fbox(frow('find a height', r'for a prism or a cylinder, $h = \dfrac{V}{B}$'),
              frow('find a radius', r'solve for $r^2$ first, then take the square root'),
              frow('two lengths that are related', r'if $h = 2r$, substitute so that one letter is left: $\pi r^2(2r) = 2\pi r^3$'),
              frow('equal volumes', r'set the two formulas equal. Shared factors such as $\pi$ cancel'),
              frow('density', r'mass $=$ density $\times$ volume')) +
         ex('A', r'A cylinder has a volume of $147\pi$ and a radius of $7$. Its lid has an area of $49\pi$, so $49\pi h = 147\pi$ and $h = 3$.') +
         ex('B', r'A cone has a volume of $50\pi$ and a height of $6$. Then $\dfrac{1}{3}\pi r^2(6) = 50\pi$, which is $2\pi r^2 = 50\pi$. So $r^2 = 25$ and $r = 5$.') +
         ex('C', r'A cone and a cylinder have the same radius and the same volume. If the cone has height $H$ and the cylinder has height $h$, then $\dfrac{1}{3}\pi r^2 H = \pi r^2 h$, so $H = 3h$. The cone is $3$ times as tall.') +
         ex('D', r'A metal block is $4$ cm by $5$ cm by $2$ cm, so its volume is $40$ cubic centimeters. If the metal has a density of $7$ grams per cubic centimeter, the block has a mass of $7 \cdot 40 = 280$ grams.') +
         note(r'Reread the last line of the question before you answer. It may ask for the diameter when you found the radius, or for the height when you found $r$.')),
    rule(5, r'Scale factors: $k$, $k^2$ and $k^3$', True,
         lead(r'When each length of a figure is multiplied by $k$, the perimeter is multiplied by $k$, each area by $k^2$, and the volume by $k^3$. A length counts once, an area multiplies two lengths, and a volume multiplies three. ' + SIM_LINK + r' builds this rule step by step. Here it is applied to solids.') +
         table(['What is measured', 'Multiplied by', 'If $k = 2$', 'If $k = 3$'],
               [['lengths, perimeter', r'$k$', r'$2$', r'$3$'],
                ['areas, surface area', r'$k^2$', r'$4$', r'$9$'],
                ['volume', r'$k^3$', r'$8$', r'$27$']]) +
         fbox(frow('only one length changes', r'read the formula. In $V = \pi r^2 h$, the radius is squared and the height is not'),
              frow('radius times $k$, same height', r'volume times $k^2$'),
              frow('height times $k$, same radius', r'volume times $k$'),
              frow('going back', r'from a ratio of volumes, take a cube root to get the ratio of lengths')) +
         ex('A', r'Each length of a pyramid is multiplied by $3$. Its volume, $14$, becomes $14 \cdot 3^3 = 378$.') +
         ex('B', r'A cylinder has a volume of $16\pi$. Its radius is multiplied by $3$, and its height is cut in half. The volume is multiplied by $3^2 \cdot \dfrac{1}{2} = \dfrac{9}{2}$, so it becomes $72\pi$.') +
         ex('C', r'A rectangle has a perimeter of $28$ and an area of $48$. Each side is multiplied by $1.5$. The new perimeter is $28 \cdot 1.5 = 42$, and the new area is $48 \cdot 1.5^2 = 108$.') +
         ex('D', r'The volume of a statue is $64$ times the volume of a small model with the same shape. Each length of the statue is $4$ times as long, because $4^3 = 64$. Its surface area is $4^2 = 16$ times as large.') +
         note(r'Decide first whether the whole figure is scaled or only one measurement changes. If the whole figure is scaled, use $k$, $k^2$ or $k^3$. If only one measurement changes, go back to the formula.')),
    rule(6, 'Surface area: add the faces', False,
         lead(r'The surface area of a solid is the total area of its outside faces. Picture the solid unfolded flat, find the area of each piece, and add.') +
         fbox(frow('rectangular box', r'$2(\ell w + \ell h + wh)$: three pairs of matching rectangles'),
              frow('cube', r'$6s^2$: six equal squares'),
              frow('cylinder', r'$2\pi r^2 + 2\pi rh$: two circles, and a side that unrolls into a rectangle $2\pi r$ wide and $h$ tall'),
              frow('from surface area to volume', r'find an edge first, then use Rule 2')) +
         ex('A', r'A box is $2$ by $3$ by $6$. Its faces have areas of $6$, $12$ and $18$, and each one appears twice. The surface area is $2(6 + 12 + 18) = 72$.') +
         ex('B', r'A cube has a surface area of $294$. Then $6s^2 = 294$, so $s^2 = 49$ and $s = 7$. Its volume is $7^3 = 343$.') +
         ex('C', r'A cylinder has a radius of $4$ and a height of $9$. The two circles have a total area of $2\pi(16) = 32\pi$. The side has an area of $2\pi(4)(9) = 72\pi$. The surface area is $104\pi$.') +
         ex('D', r'Three faces of a box that meet at one corner have areas of $6$, $10$ and $15$. So $\ell w = 6$, $\ell h = 10$ and $wh = 15$. Multiply the three: $(\ell wh)^2 = 900$, so the volume is $30$.') +
         note(r'Surface area is measured in square units, and volume is measured in cubic units. On a question that uses both, label each number as you find it.')),
    rule(7, 'Diagonals inside a solid', False,
         lead(r'The longest segment inside a box runs from one corner to the opposite corner. Use the Pythagorean theorem twice: once across the floor, and once more up to the top corner. The two steps combine into one formula.') +
         fbox(frow('rectangular box', r'$d = \sqrt{\ell^2 + w^2 + h^2}$'),
              frow('cube', r'$d = s\sqrt{3}$'),
              frow('cylinder', r'the longest segment is $\sqrt{(2r)^2 + h^2}$: across the diameter and up the height')) +
         figslot('r7') +
         ex('A', r'A box is $2$ by $6$ by $9$. Its diagonal is $\sqrt{4 + 36 + 81} = \sqrt{121}$, which is $11$.') +
         ex('B', r'A cube has edges of $4$. Its diagonal is $\sqrt{16 + 16 + 16} = \sqrt{48}$, which is $4\sqrt{3}$.') +
         ex('C', r'A cylinder has a radius of $6$ and a height of $5$. The longest segment that fits inside is $\sqrt{12^2 + 5^2} = \sqrt{169}$, which is $13$.') +
         note(r'For practice with the Pythagorean theorem itself, see ' + TRI_LINK + r'.')),
    r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''',
    mistake(1, 'using a slanted length as the height', r'A cone with a radius of $6$ and a slant height of $10$ has a height of $8$, because $6^2 + 8^2 = 10^2$. Use $8$ in the volume formula, not $10$. The height of a triangle meets its base at a right angle too.'),
    mistake(2, 'leaving out the one third', r'A cone with a radius of $3$ and a height of $4$ has a volume of $\dfrac{1}{3}\pi(9)(4) = 12\pi$. The value $36\pi$ is the volume of the cylinder around it.'),
    mistake(3, 'using the diameter as the radius', r'A cylinder that is $10$ across has a radius of $5$. Its lid has an area of $25\pi$, not $100\pi$.'),
    mistake(4, 'reading a coordinate as a length', r'The points $(-2, 0)$ and $(7, 0)$ are $7 - (-2) = 9$ apart. A vertex at $(3, -4)$ is $4$ below the $x$-axis, so a triangle built on that axis has a height of $4$, not $-4$.'),
    mistake(5, r'scaling a volume by $k$', r'If each edge of a box is doubled, a volume of $11$ does not become $22$. Volumes use $k^3$: $11 \cdot 2^3 = 88$.'),
    mistake(6, 'cubing when only one length changes', r'Doubling only the radius of a cylinder multiplies its volume by $4$, not by $8$. Doubling only the height multiplies its volume by $2$.'),
    mistake(7, 'mixing up surface area and volume', r'A cube with edges of $2$ has a surface area of $6 \cdot 4 = 24$ square units and a volume of $8$ cubic units. Check which one the question asks for.'),
    mistake(8, 'stopping one step early', r'After you reach $r^2 = 49$, take the square root: $r = 7$. Then check whether the question asks for the radius, the diameter or another length.'),
])

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Area from a graph: find the key points first", "fig": "s1",
  "rule": r"find the intercepts, the vertex or the crossings &nbsp;·&nbsp; turn coordinates into a base and a height &nbsp;·&nbsp; use an area formula",
  "say": r"Write the coordinates of each corner before you think about area. When a corner depends on an unknown constant, write its coordinates with that letter. The area then becomes an equation you can solve.",
  "prob": r"The graph of $y = -x^2 + k$ is shown above, where $k$ is a positive constant. Points $P$ and $R$ are the $x$-intercepts, and $Q$ is the vertex. If the area of triangle $PQR$ is $216$, what is the value of $k$?",
  "sol": r"<strong>Given:</strong> $y = -x^2 + k$, and triangle $PQR$ has an area of $216$.<br><strong>Step 1: the key points.</strong> Setting $y = 0$ gives $x^2 = k$, so the $x$-intercepts are at $-\sqrt{k}$ and $\sqrt{k}$. The vertex is $(0, k)$.<br><strong>Step 2: base and height.</strong> The base is $2\sqrt{k}$, and the height is $k$.<br><strong>Step 3: the area.</strong> $\tfrac{1}{2}\left(2\sqrt{k}\right)(k) = k\sqrt{k}$, so $k\sqrt{k} = 216$.<br><strong>Step 4: solve.</strong> Try perfect squares. With $k = 36$, $k\sqrt{k} = 36 \cdot 6 = 216$.<br><strong>Answer:</strong> $k = 36$.<br><strong>Check:</strong> the intercepts are $-6$ and $6$, so the base is $12$ and the height is $36$. $\tfrac{1}{2}(12)(36) = 216$. ✓",
  "trap": r"Using $k$ as the base. The base runs between the $x$-intercepts, which are at $-\sqrt{k}$ and $\sqrt{k}$, so its length is $2\sqrt{k}$.",
  "micro": {"q": r"The graph of $y = -x^2 + 10x + 4$ crosses the $y$-axis at $P$. Point $Q$ is on the graph at the same height as $P$, and $R$ is on the $x$-axis below $Q$. With the origin $O$, the area of rectangle $OPQR$ is", "accept": ["40"],
            "exp": r"$P$ is $(0, 4)$. Setting $-x^2 + 10x + 4 = 4$ gives $x = 0$ or $x = 10$, so $Q$ is $(10, 4)$. The rectangle is $10$ wide and $4$ tall."}},
 {"ess": True, "name": "Rule 2: Prisms and cylinders: base area times height", "fig": "s2",
  "rule": r"$V = Bh$ &nbsp;·&nbsp; find the area of the lid &nbsp;·&nbsp; multiply by the distance between the lids",
  "say": r"Find the two identical ends first. They are the lids, even when the solid lies on its side. Work out the area of one lid on its own line, then multiply by the distance between them.",
  "prob": r"The prism shown above has two identical triangular ends. Each triangle has a base of $8$ feet and a height of $3$ feet, and the prism is $10$ feet long. What is the volume of the prism, in cubic feet?",
  "sol": r"<strong>Given:</strong> triangular ends with a base of $8$ and a height of $3$, and a length of $10$.<br><strong>Step 1: the lid.</strong> Each end is a triangle with an area of $\tfrac{1}{2}(8)(3) = 12$ square feet.<br><strong>Step 2: multiply by the distance between the lids.</strong> $12 \cdot 10 = 120$.<br><strong>Answer:</strong> $120$ cubic feet.<br><strong>Check:</strong> a box that is $8$ by $3$ by $10$ has a volume of $240$. The triangle is half of the rectangle, and $120$ is half of $240$. ✓",
  "trap": r"Multiplying $8 \cdot 3 \cdot 10 = 240$. That is the volume of a box. The lid here is a triangle, so its area is half of $8 \cdot 3$.",
  "micro": {"q": r"A cylinder has a radius of $2$ and a height of $11$. Its volume is $k\pi$. Then $k =$", "accept": ["44"],
            "exp": r"The lid has an area of $\pi(2)^2 = 4\pi$, and $4\pi \cdot 11 = 44\pi$."}},
 {"ess": True, "name": "Rule 3: Pyramids and cones: one third of base area times height", "fig": "s3",
  "rule": r"$V = \dfrac{1}{3}Bh$ &nbsp;·&nbsp; the height meets the base at a right angle &nbsp;·&nbsp; $r^2 + h^2 = s^2$ for a cone",
  "say": r"Check which lengths you were given. A slant height runs along the side of a cone, so it is not the height. Find the height with the Pythagorean theorem before you use the volume rule.",
  "prob": r"The cone shown above has a base radius of $6$ and a slant height of $10$. What is the volume of the cone?",
  "sol": r"<strong>Given:</strong> $r = 6$ and a slant height of $10$. The height is not given.<br><strong>Step 1: the height.</strong> $6^2 + h^2 = 10^2$, so $h^2 = 64$ and $h = 8$.<br><strong>Step 2: the base.</strong> The base is a circle with an area of $\pi(6)^2 = 36\pi$.<br><strong>Step 3: one third of base area times height.</strong> $\dfrac{1}{3}(36\pi)(8) = 96\pi$.<br><strong>Answer:</strong> $96\pi$.<br><strong>Check:</strong> the cylinder with the same base and height has a volume of $36\pi \cdot 8 = 288\pi$, and one third of $288\pi$ is $96\pi$. ✓",
  "trap": r"Using the slant height as the height, which gives $120\pi$, or leaving out the one third, which gives $288\pi$.",
  "micro": {"q": r"A pyramid has a square base with sides of $5$ and a height of $12$. Its volume is", "accept": ["100"],
            "exp": r"The base has an area of $25$, and $\dfrac{1}{3}(25)(12) = 100$."}},
 {"ess": True, "name": "Rule 4: Work backward to a missing length",
  "rule": r"write the formula &nbsp;·&nbsp; substitute what you know &nbsp;·&nbsp; solve for the letter that is left",
  "say": r"When two lengths are related, replace one of them so that the formula has a single letter. Solve for that letter, then go back to the question to see which length it asks for.",
  "prob": r"A cylinder has a volume of $250\pi$ cubic centimeters. Its height is twice its radius. What is the height of the cylinder, in centimeters?",
  "sol": r"<strong>Given:</strong> $V = 250\pi$ and $h = 2r$.<br><strong>Step 1: one letter.</strong> $V = \pi r^2 h = \pi r^2(2r)$, which is $2\pi r^3$.<br><strong>Step 2: solve.</strong> $2\pi r^3 = 250\pi$, so $r^3 = 125$ and $r = 5$.<br><strong>Step 3: answer the question.</strong> The height is $2(5) = 10$.<br><strong>Answer:</strong> $10$ centimeters.<br><strong>Check:</strong> $\pi(5)^2(10) = 250\pi$. ✓",
  "trap": r"Answering $5$. That is the radius, and the question asks for the height.",
  "micro": {"q": r"A box has a volume of $252$. Its base is $7$ by $4$. Its height is", "accept": ["9"],
            "exp": r"The base has an area of $28$, and $252 \div 28 = 9$."}},
 {"ess": True, "name": "Rule 5: Scale factors: $k$, $k^2$ and $k^3$",
  "rule": r"whole figure scaled: lengths $k$, areas $k^2$, volumes $k^3$ &nbsp;·&nbsp; one length changed: read the formula",
  "say": r"Ask whether each length changes by the same factor. If the radius and the height change by different factors, the new solid is not a scaled copy, so $k^3$ does not apply. Use the exponents in the formula instead.",
  "prob": r"Cylinder A has a volume of $22\pi$. Cylinder B has $3$ times the radius of cylinder A and half its height. What is the volume of cylinder B?",
  "sol": r"<strong>Given:</strong> cylinder A has a volume of $22\pi$. For cylinder B, the radius is multiplied by $3$ and the height by $\dfrac{1}{2}$.<br><strong>Step 1: read the formula.</strong> In $V = \pi r^2 h$, the radius is squared and the height is not.<br><strong>Step 2: the multiplier.</strong> $3^2 \cdot \dfrac{1}{2} = \dfrac{9}{2}$.<br><strong>Step 3: scale the volume.</strong> $22\pi \cdot \dfrac{9}{2} = 99\pi$.<br><strong>Answer:</strong> $99\pi$.<br><strong>Check:</strong> if cylinder A has $r = 1$ and $h = 22$, cylinder B has $r = 3$ and $h = 11$, and $\pi(3)^2(11) = 99\pi$. ✓",
  "trap": r"Multiplying by $3 \cdot \dfrac{1}{2}$, which gives $33\pi$. The radius is squared in the formula, so tripling it multiplies the volume by $9$.",
  "micro": {"q": r"Each edge of a cube is multiplied by $5$. Its surface area is multiplied by", "accept": ["25"],
            "exp": r"A surface area is an area, so it is multiplied by $k^2 = 5^2 = 25$."}},
 {"ess": False, "name": "Rule 6: Surface area: add the faces",
  "rule": r"add the area of each outside face &nbsp;·&nbsp; box: $2(\ell w + \ell h + wh)$ &nbsp;·&nbsp; cube: $6s^2$",
  "say": r"Name the three edges $\ell$, $w$ and $h$, and write each face area as a product of two of them. Multiplying the three face areas uses each edge twice, which gives the square of the volume.",
  "prob": r"Three faces of a rectangular box meet at one corner. Their areas are $12$, $15$ and $20$. What is the volume of the box?",
  "sol": r"<strong>Given:</strong> $\ell w = 12$, $\ell h = 15$ and $wh = 20$.<br><strong>Step 1: multiply the three areas.</strong> $(\ell w)(\ell h)(wh) = (\ell wh)^2$, and $12 \cdot 15 \cdot 20 = 3{,}600$.<br><strong>Step 2: take the square root.</strong> $\ell wh = \sqrt{3{,}600}$, which is $60$.<br><strong>Answer:</strong> the volume is $60$.<br><strong>Check:</strong> edges of $3$, $4$ and $5$ give faces of $12$, $15$ and $20$, and $3 \cdot 4 \cdot 5 = 60$. ✓",
  "trap": r"Adding the three areas, or multiplying them and stopping at $3{,}600$. The product of the three face areas is the square of the volume.",
  "micro": {"q": r"A cube has a surface area of $600$. Its volume is", "accept": ["1000"],
            "exp": r"$6s^2 = 600$, so $s^2 = 100$ and $s = 10$. The volume is $10^3 = 1{,}000$."}},
 {"ess": False, "name": "Rule 7: Diagonals inside a solid",
  "rule": r"box: $d = \sqrt{\ell^2 + w^2 + h^2}$ &nbsp;·&nbsp; cube: $d = s\sqrt{3}$",
  "say": r"A diagonal question often starts one step back, with a volume or a surface area. Find the edge first. Then use all three edges under the square root.",
  "prob": r"A cube has a volume of $729$. What is the length of the diagonal that runs through the inside of the cube, from one corner to the opposite corner?",
  "sol": r"<strong>Given:</strong> a cube with a volume of $729$.<br><strong>Step 1: the edge.</strong> $s^3 = 729$, so $s = 9$.<br><strong>Step 2: the diagonal.</strong> $d = \sqrt{81 + 81 + 81} = \sqrt{243}$, which is $9\sqrt{3}$.<br><strong>Answer:</strong> $9\sqrt{3}$, which is about $15.6$.<br><strong>Check:</strong> the diagonal is longer than an edge, $9$, and longer than the diagonal of one face, $9\sqrt{2}$, which is about $12.7$. ✓",
  "trap": r"Stopping at $9\sqrt{2}$, the diagonal of one face. The diagonal through the inside uses all three edges.",
  "micro": {"q": r"A box is $3$ by $4$ by $12$. The length of its longest inside diagonal is", "accept": ["13"],
            "exp": r"$\sqrt{9 + 16 + 144} = \sqrt{169}$, which is $13$."}},
]
LAST_STARRED_STEP_INDEX = 4  # 0-based index of the last starred step (Rule 5)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
FLUENCY = [
 {"sec": "A. Area from a graph", "items": [
   {"q": r"The distance between the points $(-2, 0)$ and $(7, 0)$ is", "accept": ["9"], "exp": r"Right minus left: $7 - (-2) = 9$."},
   {"q": r"A triangle has vertices at $(-4, 0)$, $(6, 0)$ and $(2, 7)$. Its area is", "accept": ["35"], "exp": r"The base on the $x$-axis is $6 - (-4) = 10$, and the height is $7$. $\tfrac{1}{2}(10)(7) = 35$."},
   {"q": r"The graph of $y = x^2 - 10x + 16$ crosses the $x$-axis at two points. The distance between them is", "accept": ["6"], "exp": r"$x^2 - 10x + 16 = (x - 2)(x - 8)$, so the $x$-intercepts are $2$ and $8$. $8 - 2 = 6$."},
   {"q": r"The graph of $y = -x^2 + 4$ has two $x$-intercepts and a vertex. The area of the triangle with those three corners is", "accept": ["8"], "exp": r"The $x$-intercepts are $-2$ and $2$, so the base is $4$. The vertex is $(0, 4)$, so the height is $4$. $\tfrac{1}{2}(4)(4) = 8$."},
   {"q": r"The line $y = 3x$ and the parabola $y = x^2$ cross at the origin $O$ and at point $P$. Point $Q$ is on the $x$-axis below $P$. The area of triangle $OPQ$ is", "accept": ["27/2", "13.5"], "exp": r"$x^2 = 3x$ gives $x = 3$, so $P$ is $(3, 9)$ and $Q$ is $(3, 0)$. $\tfrac{1}{2}(3)(9) = 13.5$."},
   {"q": r"The graph of $y = -x^2 + 14x + 2$ crosses the $y$-axis at $P$. Point $Q$ is on the graph at the same height as $P$, and $R$ is on the $x$-axis below $Q$. With the origin $O$, the area of rectangle $OPQR$ is", "accept": ["28"], "exp": r"$P$ is $(0, 2)$. Setting $-x^2 + 14x + 2 = 2$ gives $x = 0$ or $x = 14$, so $Q$ is $(14, 2)$. $14 \cdot 2 = 28$."},
 ]},
 {"sec": "B. Prisms and cylinders", "items": [
   {"q": r"A box is $2$ by $7$ by $9$. Its volume is", "accept": ["126"], "exp": r"The lid has an area of $2 \cdot 7 = 14$, and $14 \cdot 9 = 126$."},
   {"q": r"A prism has a base with an area of $17$ and a height of $6$. Its volume is", "accept": ["102"], "exp": r"Base area times height: $17 \cdot 6 = 102$."},
   {"q": r"A cylinder has a radius of $5$ and a height of $3$. Its volume is $k\pi$. Then $k =$", "accept": ["75"], "exp": r"The lid has an area of $25\pi$, and $25\pi \cdot 3 = 75\pi$."},
   {"q": r"The two ends of a prism are right triangles with legs of $4$ and $9$. The ends are $5$ apart. The volume of the prism is", "accept": ["90"], "exp": r"Each end has an area of $\tfrac{1}{2}(4)(9) = 18$, and $18 \cdot 5 = 90$."},
   {"q": r"A cube has edges of $12$. Its volume is", "accept": ["1728"], "exp": r"The lid has an area of $144$, and $144 \cdot 12 = 1{,}728$."},
 ]},
 {"sec": "C. Pyramids and cones", "items": [
   {"q": r"A pyramid has a base with an area of $30$ and a height of $7$. Its volume is", "accept": ["70"], "exp": r"$\dfrac{1}{3}(30)(7) = 70$."},
   {"q": r"A cone has a radius of $3$ and a height of $10$. Its volume is $k\pi$. Then $k =$", "accept": ["30"], "exp": r"The base has an area of $9\pi$, and $\dfrac{1}{3}(9\pi)(10) = 30\pi$."},
   {"q": r"A pyramid has a square base with sides of $4$ and a height of $9$. Its volume is", "accept": ["48"], "exp": r"The base has an area of $16$, and $\dfrac{1}{3}(16)(9) = 48$."},
   {"q": r"A cone has a radius of $9$ and a slant height of $15$. Its volume is $k\pi$. Then $k =$", "accept": ["324"], "exp": r"$9^2 + h^2 = 15^2$ gives $h^2 = 144$, so $h = 12$. Then $\dfrac{1}{3}(81\pi)(12) = 324\pi$."},
   {"q": r"A cone and a cylinder have the same base and the same height. The cylinder has a volume of $51$. The volume of the cone is", "accept": ["17"], "exp": r"The cone holds one third as much: $51 \div 3 = 17$."},
   {"q": r"A sphere has a radius of $3$. Its volume is $k\pi$. Then $k =$", "accept": ["36"], "exp": r"$\dfrac{4}{3}\pi(3)^3 = \dfrac{4}{3}\pi(27)$, which is $36\pi$."},
 ]},
 {"sec": "D. Work backward to a missing length", "items": [
   {"q": r"A cylinder has a volume of $128\pi$ and a radius of $4$. Its height is", "accept": ["8"], "exp": r"The lid has an area of $16\pi$, and $128\pi \div 16\pi = 8$."},
   {"q": r"A box has a volume of $210$. Its base is $5$ by $6$. Its height is", "accept": ["7"], "exp": r"The base has an area of $30$, and $210 \div 30 = 7$."},
   {"q": r"A cone has a volume of $12\pi$ and a height of $4$. Its radius is", "accept": ["3"], "exp": r"$\dfrac{1}{3}\pi r^2(4) = 12\pi$ gives $r^2 = 9$, so $r = 3$."},
   {"q": r"A cube has a volume of $512$. The length of each edge is", "accept": ["8"], "exp": r"$s^3 = 512$, and $8 \cdot 8 \cdot 8 = 512$."},
   {"q": r"A stone has a volume of $30$ cubic centimeters and a density of $2.7$ grams per cubic centimeter. Its mass, in grams, is", "accept": ["81"], "exp": r"Mass is density times volume: $2.7 \cdot 30 = 81$."},
 ]},
 {"sec": "E. Scale factors", "items": [
   {"q": r"Each length of a solid is multiplied by $6$. Its volume is multiplied by", "accept": ["216"], "exp": r"Volumes are multiplied by $k^3 = 6^3 = 216$."},
   {"q": r"The radius of a cylinder is multiplied by $5$, and its height stays the same. Its volume is multiplied by", "accept": ["25"], "exp": r"In $V = \pi r^2 h$, the radius is squared: $5^2 = 25$."},
   {"q": r"The height of a cone is multiplied by $7$, and its radius stays the same. Its volume is multiplied by", "accept": ["7"], "exp": r"In $V = \dfrac{1}{3}\pi r^2 h$, the height is not squared, so the volume is multiplied by $7$."},
   {"q": r"The radius of a cylinder is doubled, and its height is tripled. Its volume is multiplied by", "accept": ["12"], "exp": r"$2^2 \cdot 3 = 12$."},
   {"q": r"Two solids have the same shape, and their volumes are in the ratio $1 : 27$. Their surface areas are in the ratio $1 : n$. Then $n =$", "accept": ["9"], "exp": r"The cube root of $27$ is $3$, so lengths are in the ratio $1 : 3$ and areas are in the ratio $1 : 9$."},
   {"q": r"A rectangle has a perimeter of $22$. Each side is multiplied by $4$. The new perimeter is", "accept": ["88"], "exp": r"A perimeter is a length, so it is multiplied by $k$: $22 \cdot 4 = 88$."},
 ]},
 {"sec": "F. Surface area", "items": [
   {"q": r"A cube has edges of $5$. Its surface area is", "accept": ["150"], "exp": r"Six squares of area $25$: $6 \cdot 25 = 150$."},
   {"q": r"A box is $1$ by $4$ by $5$. Its surface area is", "accept": ["58"], "exp": r"$2(4 + 5 + 20) = 58$."},
   {"q": r"A cylinder has a radius of $2$ and a height of $5$. Its surface area is $k\pi$. Then $k =$", "accept": ["28"], "exp": r"The two circles have a total area of $8\pi$, and the side has an area of $2\pi(2)(5) = 20\pi$. $8\pi + 20\pi = 28\pi$."},
   {"q": r"A cube has a surface area of $24$. Its volume is", "accept": ["8"], "exp": r"$6s^2 = 24$, so $s^2 = 4$ and $s = 2$. The volume is $2^3 = 8$."},
 ]},
 {"sec": "G. Diagonals inside a solid", "items": [
   {"q": r"A box is $1$ by $2$ by $2$. The length of its longest inside diagonal is", "accept": ["3"], "exp": r"$\sqrt{1 + 4 + 4} = \sqrt{9}$, which is $3$."},
   {"q": r"A box is $4$ by $4$ by $7$. The length of its longest inside diagonal is", "accept": ["9"], "exp": r"$\sqrt{16 + 16 + 49} = \sqrt{81}$, which is $9$."},
   {"q": r"A cylinder has a radius of $4$ and a height of $6$. The longest segment that fits inside it has a length of", "accept": ["10"], "exp": r"The diameter is $8$, and $\sqrt{8^2 + 6^2} = \sqrt{100}$, which is $10$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"A rectangular box is $11$ inches long, $4$ inches wide and $3$ inches tall. What is the volume of the box, in cubic inches?",
  "options": ["$18$", "$44$", "$132$", "$178$"], "correct": 2,
  "sol": r"<strong>Given:</strong> a box that is $11$ by $4$ by $3$.<br><br>The lid is a rectangle with an area of $11 \cdot 4 = 44$. Multiply by the height: $44 \cdot 3 = 132$.<br><strong>Check:</strong> in another order, $4 \cdot 3 = 12$ and $12 \cdot 11 = 132$. ✓",
  "trap": r"Choice B is the area of the lid alone. Choice A adds the three lengths, and choice D is the surface area, $2(44 + 33 + 12)$."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"A cylinder has a radius of $5$ centimeters and a height of $6$ centimeters. The volume of the cylinder is $k\pi$ cubic centimeters. What is the value of $k$?",
  "label": "$k =$", "accept": ["150"],
  "sol": r"<strong>Given:</strong> $r = 5$ and $h = 6$.<br><br>The lid is a circle with an area of $\pi(5)^2 = 25\pi$. Multiply by the height: $25\pi \cdot 6 = 150\pi$. So $k = 150$.<br><strong>Check:</strong> $\pi \cdot 5 \cdot 5 \cdot 6 = 150\pi$. ✓",
  "trap": r"Using $2\pi r$ where the area of the circle belongs, which gives $60\pi$. The lid is the area inside the circle, $\pi r^2$."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"A cone has a base radius of $4$ and a height of $6$. What is the volume of the cone?",
  "options": [r"$24\pi$", r"$32\pi$", r"$48\pi$", r"$96\pi$"], "correct": 1,
  "sol": r"<strong>Given:</strong> $r = 4$ and $h = 6$.<br><br>The base has an area of $\pi(4)^2 = 16\pi$. Take one third of base area times height: $\dfrac{1}{3}(16\pi)(6) = 32\pi$.<br><strong>Check:</strong> the cylinder with the same base and height holds $16\pi \cdot 6 = 96\pi$, and one third of $96\pi$ is $32\pi$. ✓",
  "trap": r"Choice D leaves out the one third. Choice A multiplies $\pi$, the radius and the height without squaring the radius."},
 {"ess": True, "type": "ne", "diff": "Medium", "fig": "p4", "desmos": ["y=x^2-6x+5"],
  "stem": r"The graph of $y = x^2 - 6x + 5$ is shown above. Points $A$ and $B$ are the $x$-intercepts, and $V$ is the vertex. What is the area of triangle $ABV$?",
  "label": "Area $=$", "accept": ["8"],
  "sol": r"<strong>Given:</strong> $y = x^2 - 6x + 5$, with $A$ and $B$ on the $x$-axis and $V$ at the vertex.<br><br><strong>The $x$-intercepts.</strong> $x^2 - 6x + 5 = (x - 1)(x - 5)$, so $A$ is $(1, 0)$ and $B$ is $(5, 0)$. The base is $5 - 1 = 4$.<br><strong>The vertex.</strong> It is halfway between the intercepts, at $x = 3$, and $y = 9 - 18 + 5 = -4$. So $V$ is $(3, -4)$, and the height is $4$.<br><strong>The area.</strong> $\tfrac{1}{2}(4)(4) = 8$.<br><strong>Check:</strong> in Desmos, the gray dots on this graph are at $(1, 0)$, $(5, 0)$ and $(3, -4)$. ✓",
  "trap": r"Using $-4$ as the height, which gives an area of $-8$. The vertex is $4$ units below the $x$-axis, and a length is positive."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"A cylindrical tank has a volume of $245\pi$ cubic feet and a height of $5$ feet. What is the radius of the tank, in feet?",
  "options": ["$7$", "$14$", "$24.5$", "$49$"], "correct": 0,
  "sol": r"<strong>Given:</strong> $V = 245\pi$ and $h = 5$.<br><br>Substitute into $V = \pi r^2 h$: $\pi r^2(5) = 245\pi$. Divide by $5\pi$: $r^2 = 49$. Take the square root: $r = 7$.<br><strong>Check:</strong> $\pi(7)^2(5) = 245\pi$. ✓",
  "trap": r"Choice D stops at $r^2$. Choice B is the diameter, and choice C divides $49$ by $2$ where a square root belongs."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"A prism has two identical ends that are right triangles with legs of $6$ meters and $8$ meters. The volume of the prism is $264$ cubic meters. What is the distance between the two ends, in meters?",
  "label": "Distance $=$", "accept": ["11"],
  "sol": r"<strong>Given:</strong> right triangle ends with legs of $6$ and $8$, and $V = 264$.<br><br><strong>The lid.</strong> $\tfrac{1}{2}(6)(8) = 24$ square meters.<br><strong>Work backward.</strong> $24h = 264$, so $h = 11$.<br><strong>Check:</strong> $24 \cdot 11 = 264$. ✓",
  "trap": r"Using $6 \cdot 8 = 48$ as the area of the lid, which gives $5.5$. The lid is a triangle, so its area is half of that product."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"The radius of a cylinder is multiplied by $4$, and its height is multiplied by $\dfrac{1}{2}$. The volume of the cylinder is multiplied by what number?",
  "options": ["$2$", "$8$", "$16$", "$32$"], "correct": 1,
  "sol": r"<strong>Given:</strong> the radius is multiplied by $4$ and the height by $\dfrac{1}{2}$.<br><br>In $V = \pi r^2 h$, the radius is squared and the height is not. The volume is multiplied by $4^2 \cdot \dfrac{1}{2}$, which is $8$.<br><strong>Check:</strong> a cylinder with $r = 1$ and $h = 2$ has a volume of $2\pi$. The new cylinder has $r = 4$ and $h = 1$, and its volume is $16\pi$. $16\pi \div 2\pi = 8$. ✓",
  "trap": r"Choice A multiplies $4$ by $\dfrac{1}{2}$ without squaring. Choice C leaves out the change in height, and choice D cubes the $4$ as if the whole cylinder were scaled."},
 {"ess": True, "type": "ne", "diff": "Medium", "fig": "p8", "desmos": ["y=x^2", "y=-x^2+18"],
  "stem": r"The graphs of $y = x^2$ and $y = -x^2 + 18$ are shown above. The two graphs cross at points $K$ and $L$. Points $J$ and $M$ are on the $x$-axis, directly below $K$ and $L$. What is the area of rectangle $JKLM$?",
  "label": "Area $=$", "accept": ["54"],
  "sol": r"<strong>Given:</strong> $y = x^2$ and $y = -x^2 + 18$, with $K$ and $L$ at the crossings.<br><br><strong>The crossings.</strong> Set $x^2 = -x^2 + 18$. Then $2x^2 = 18$, so $x^2 = 9$ and $x = -3$ or $x = 3$. At both, $y = 9$.<br><strong>Width and height.</strong> The width is $3 - (-3) = 6$, and the height is $9$.<br><strong>The area.</strong> $6 \cdot 9 = 54$.<br><strong>Check:</strong> at $x = 3$, the second graph gives $-9 + 18 = 9$ too. ✓",
  "trap": r"Using a width of $3$, which gives $27$. The rectangle runs from $x = -3$ to $x = 3$, so it is $6$ wide."},
 {"ess": False, "type": "mc", "diff": "Medium",
  "stem": r"Three faces of a rectangular box meet at one corner. Their areas are $12$, $21$ and $28$. What is the volume of the box?",
  "options": ["$61$", "$84$", "$168$", "$7{,}056$"], "correct": 1,
  "sol": r"<strong>Given:</strong> $\ell w = 12$, $\ell h = 21$ and $wh = 28$.<br><br>Multiply the three areas: $(\ell wh)^2 = 12 \cdot 21 \cdot 28$, which is $7{,}056$. Take the square root: $\ell wh = 84$.<br><strong>Check:</strong> edges of $3$, $4$ and $7$ give faces of $12$, $21$ and $28$, and $3 \cdot 4 \cdot 7 = 84$. ✓",
  "trap": r"Choice D stops at the product of the three areas, which is the square of the volume. Choice A adds the three areas."},
 {"ess": True, "type": "ne", "diff": "Medium-hard",
  "stem": r"A cone has a base diameter of $14$ and a slant height of $25$. The volume of the cone is $k\pi$. What is the value of $k$?",
  "label": "$k =$", "accept": ["392"],
  "sol": r"<strong>Given:</strong> a diameter of $14$, so $r = 7$, and a slant height of $25$.<br><br><strong>The height.</strong> $7^2 + h^2 = 25^2$, so $h^2 = 576$ and $h = 24$.<br><strong>The volume.</strong> The base has an area of $49\pi$, and $\dfrac{1}{3}(49\pi)(24) = 392\pi$. So $k = 392$.<br><strong>Check:</strong> $49 \cdot 8 = 392$, because one third of $24$ is $8$. ✓",
  "trap": r"Two lengths here are not ready to use. The diameter, $14$, has to be halved, and the slant height, $25$, has to be turned into the height."},
 {"ess": False, "type": "mc", "diff": "Medium-hard",
  "stem": r"A cylinder has a radius of $r$, and its height is twice its radius. Which expression gives the surface area of the cylinder, including both circular ends?",
  "options": [r"$4\pi r^2$", r"$6\pi r^2$", r"$2\pi r^3$", r"$6\pi r^3$"], "correct": 1,
  "sol": r"<strong>Given:</strong> $h = 2r$.<br><br><strong>The two circles.</strong> $2\pi r^2$.<br><strong>The side.</strong> $2\pi rh = 2\pi r(2r)$, which is $4\pi r^2$.<br><strong>Add.</strong> $2\pi r^2 + 4\pi r^2 = 6\pi r^2$.<br><strong>Check:</strong> with $r = 2$ and $h = 4$, the surface area is $8\pi + 16\pi = 24\pi$, and $6\pi(2)^2 = 24\pi$. ✓",
  "trap": r"Choice A is the side alone. Choice C is the volume of this cylinder. A surface area is an area, so the radius appears to the second power, not the third."},
 {"ess": True, "type": "ne", "diff": "Medium-hard", "fig": "p12", "desmos": ["y=x(x-6)/4", "y=x/2"],
  "stem": r"The graphs of $y = \dfrac{1}{4}x(x - 6)$ and $y = \dfrac{1}{2}x$ are shown above. The graphs cross at the origin $O$ and at point $P$. Point $Q$ is on the $x$-axis, directly below $P$. What is the area of right triangle $OPQ$?",
  "label": "Area $=$", "accept": ["16"],
  "sol": r"<strong>Given:</strong> a parabola and a line that cross at $O$ and at $P$.<br><br><strong>The crossing.</strong> Set $\dfrac{1}{4}x(x - 6) = \dfrac{1}{2}x$. Multiply both sides by $4$: $x(x - 6) = 2x$. At $P$, $x$ is not $0$, so divide by $x$: $x - 6 = 2$ and $x = 8$.<br><strong>The point.</strong> On the line, $y = \dfrac{1}{2}(8) = 4$. So $P$ is $(8, 4)$ and $Q$ is $(8, 0)$.<br><strong>The area.</strong> $\tfrac{1}{2}(8)(4) = 16$.<br><strong>Check:</strong> on the parabola, $\dfrac{1}{4}(8)(2) = 4$. ✓",
  "trap": r"Answering $32$, the product of the legs. A right triangle is half of the rectangle with the same legs."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"A cone and a cylinder have equal volumes. The height of the cylinder is $3$ times the height of the cone. What is the ratio of the radius of the cone to the radius of the cylinder?",
  "options": [r"$1$ to $3$", r"$\sqrt{3}$ to $1$", r"$3$ to $1$", r"$9$ to $1$"], "correct": 2,
  "sol": r"<strong>Given:</strong> key: the cone has radius $R$ and height $h$. The cylinder has radius $r$ and height $3h$.<br><br><strong>Write both volumes.</strong> Cone: $\dfrac{1}{3}\pi R^2 h$. Cylinder: $\pi r^2(3h)$.<br><strong>Set them equal.</strong> $\dfrac{1}{3}\pi R^2 h = 3\pi r^2 h$. Divide both sides by $\pi h$, then multiply by $3$: $R^2 = 9r^2$.<br><strong>Take the square root.</strong> $R = 3r$, so the ratio is $3$ to $1$.<br><strong>Check:</strong> with $r = 1$, $h = 1$ and $R = 3$, the cone holds $\dfrac{1}{3}\pi(9)(1) = 3\pi$, and the cylinder holds $\pi(1)(3) = 3\pi$. ✓",
  "trap": r"Choice D stops at $R^2 = 9r^2$, which compares the squares. Choice B uses only the one third and leaves out the cylinder's extra height.",
  "extrasIntro": r"The same idea, with one length to find. Three more reps.",
  "extras": [
   {"type": "ne", "q": r"A cone and a cylinder have the same radius and the same volume. The cylinder has a height of $5$. The height of the cone is", "label": "$=$", "accept": ["15"], "exp": r"$\dfrac{1}{3}\pi r^2 H = \pi r^2(5)$, so $H = 15$. The cone has to be $3$ times as tall."},
   {"type": "ne", "q": r"A cone sits inside a cylinder with the same base and the same height. The cylinder has a volume of $84\pi$. The space inside the cylinder and outside the cone has a volume of $k\pi$. Then $k =$", "label": "$k =$", "accept": ["56"], "exp": r"The cone holds one third of $84\pi$, which is $28\pi$. The space that is left is $84\pi - 28\pi = 56\pi$."},
   {"type": "ne", "q": r"A cylinder with a radius of $2$ has the same volume as a cone with a radius of $6$ and a height of $4$. The height of the cylinder is", "label": "$=$", "accept": ["12"], "exp": r"The cone holds $\dfrac{1}{3}\pi(36)(4) = 48\pi$. For the cylinder, $4\pi h = 48\pi$, so $h = 12$."},
  ]},
 {"ess": True, "type": "ne", "diff": "Medium-hard", "fig": "c2",
  "stem": r"The graph of $y = -x^2 + bx + 6$ is shown above, where $b$ is a positive constant. The graph crosses the $y$-axis at $P$. Point $Q$ is on the graph at the same height as $P$, and $R$ is on the $x$-axis, directly below $Q$. If the area of rectangle $OPQR$ is $54$, what is the value of $b$?",
  "label": "$b =$", "accept": ["9"],
  "sol": r"<strong>Given:</strong> $y = -x^2 + bx + 6$, and rectangle $OPQR$ has an area of $54$.<br><br><strong>Point $P$.</strong> At $x = 0$, $y = 6$. So $P$ is $(0, 6)$, and the rectangle is $6$ tall.<br><strong>Point $Q$.</strong> Set $-x^2 + bx + 6 = 6$. Then $-x^2 + bx = 0$, so $x(b - x) = 0$ and $x = 0$ or $x = b$. So $Q$ is $(b, 6)$, and the rectangle is $b$ wide.<br><strong>The area.</strong> $6b = 54$, so $b = 9$.<br><strong>Check:</strong> with $b = 9$, the point $(9, 6)$ is on the graph: $-81 + 81 + 6 = 6$. ✓",
  "trap": r"Using the vertex for $Q$. The vertex is at $x = \dfrac{b}{2}$, halfway across the rectangle. The point at the same height as $P$ is twice as far from the $y$-axis."},
 {"ess": True, "type": "mc", "diff": "Hard",
  "stem": r"The radius of a cylinder is increased by $50\%$, and its height is decreased by $50\%$. What happens to the volume of the cylinder?",
  "options": [r"It decreases by $25\%$.", r"It stays the same.", r"It increases by $12.5\%$.", r"It increases by $25\%$."], "correct": 2,
  "sol": r"<strong>Given:</strong> the radius is multiplied by $1.5$, and the height is multiplied by $0.5$.<br><br><strong>Read the formula.</strong> In $V = \pi r^2 h$, the radius is squared, so the volume is multiplied by $1.5^2 \cdot 0.5$.<br><strong>Compute.</strong> $1.5^2 = 2.25$, and $2.25 \cdot 0.5 = 1.125$.<br><strong>Read the multiplier.</strong> A multiplier of $1.125$ is an increase of $12.5\%$.<br><strong>Check:</strong> a cylinder with $r = 2$ and $h = 2$ has a volume of $8\pi$. The new one has $r = 3$ and $h = 1$, and its volume is $9\pi$. $9 \div 8 = 1.125$. ✓",
  "trap": r"Choice B assumes that the two changes cancel. Choice A multiplies $1.5$ by $0.5$ without squaring. Turn each percent into a multiplier, then use the exponents in the formula."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"A tank in the shape of a rectangular box has a base that is $14$ inches by $5$ inches, and it is partly filled with water. When a stone is placed in the tank, the stone is completely under water, and the water level rises by $1.5$ inches. No water spills. What is the volume of the stone, in cubic inches?",
  "label": "Volume $=$", "accept": ["105"],
  "sol": r"<strong>Given:</strong> a base of $14$ by $5$, and a rise of $1.5$.<br><br><strong>See the prism.</strong> The stone pushes up a layer of water. That layer is a box with the same base as the tank and a height of $1.5$. Its volume equals the volume of the stone.<br><strong>Base area times height.</strong> The base has an area of $14 \cdot 5 = 70$, and $70 \cdot 1.5 = 105$.<br><strong>Check:</strong> $70 + 35 = 105$, because $1.5$ layers is one layer plus half a layer. ✓",
  "trap": r"Looking for the depth of the water or the shape of the stone. Neither is needed. The rise in the water level, times the area of the base, is the volume that was added."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"A rectangular box has a square base, and its height is twice the side length of the base. The longest segment that fits inside the box has a length of $7\sqrt{6}$. What is the volume of the box?",
  "label": "Volume $=$", "accept": ["686"],
  "sol": r"<strong>Given:</strong> key: $x$ is the side of the square base, so the height is $2x$. The inside diagonal is $7\sqrt{6}$.<br><br><strong>The diagonal.</strong> $d^2 = x^2 + x^2 + (2x)^2$, which is $6x^2$. So $d = x\sqrt{6}$.<br><strong>Solve.</strong> $x\sqrt{6} = 7\sqrt{6}$, so $x = 7$. The box is $7$ by $7$ by $14$.<br><strong>The volume.</strong> The base has an area of $49$, and $49 \cdot 14 = 686$.<br><strong>Check:</strong> $49 + 49 + 196 = 294$, and $294 = 49 \cdot 6$, so the diagonal is $7\sqrt{6}$. ✓",
  "trap": r"Answering $343$, the volume of a cube with edges of $7$. The height of this box is $14$, twice the side of the base."},
 {"ess": True, "type": "mc", "diff": "Hard", "fig": "c6",
  "stem": r"A cone has a height of $9$ inches and a volume of $81\pi$ cubic inches. A cut parallel to the base, $6$ inches below the tip, divides the cone into a smaller cone and a bottom piece, as shown above. What is the volume of the bottom piece, in cubic inches?",
  "options": [r"$27\pi$", r"$45\pi$", r"$54\pi$", r"$57\pi$"], "correct": 3,
  "sol": r"<strong>Given:</strong> a cone with a height of $9$ and a volume of $81\pi$, cut $6$ below the tip.<br><br><strong>The small cone is a scaled copy.</strong> Its height is $6$, and the height of the whole cone is $9$, so $k = \dfrac{6}{9}$, which is $\dfrac{2}{3}$.<br><strong>Volumes use $k^3$.</strong> $\left(\dfrac{2}{3}\right)^3 = \dfrac{8}{27}$, and $81\pi \cdot \dfrac{8}{27} = 24\pi$.<br><strong>Subtract.</strong> The bottom piece is $81\pi - 24\pi = 57\pi$.<br><strong>Check:</strong> the bottom piece is $\dfrac{19}{27}$ of the cone, and $81 \cdot \dfrac{19}{27} = 57$. ✓",
  "trap": r"Choice A takes one third of the volume because the bottom piece has one third of the height. Choice B uses $k^2$: it removes $\dfrac{4}{9}$ of the volume. The bottom of a cone is wider, so it holds much more than its share of the height suggests."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"q": r"A prism has a base with an area of $26$ square inches and a height of $5$ inches. What is the volume of the prism, in cubic inches?", "opts": ["$31$", "$65$", "$130$", "$260$"], "correct": 2,
  "exp": r"Base area times height: $26 \cdot 5 = 130$. The shape of the base does not matter."},
 {"q": r"A pyramid has a square base with sides of $6$ and a height of $13$. What is the volume of the pyramid?", "opts": ["$78$", "$156$", "$234$", "$468$"], "correct": 1,
  "exp": r"The base has an area of $36$, and $\dfrac{1}{3}(36)(13) = 156$. The value $468$ is the volume of the box with the same base and height."},
 {"q": r"A cylinder has a volume of $35\pi$. Its radius is doubled, and its height stays the same. What is the new volume?", "opts": [r"$70\pi$", r"$105\pi$", r"$140\pi$", r"$280\pi$"], "correct": 2,
  "exp": r"In $V = \pi r^2 h$, the radius is squared, so the volume is multiplied by $2^2 = 4$: $35\pi \cdot 4 = 140\pi$. The value $280\pi$ would be right if the height doubled too."},
]

# ---------------------------------------------------------------- FIGURES
# Coordinate graphs are drawn by the shell's graphSVG. Figure text is plain SVG and not MathJax, so a minus sign is typed as the character.
GRAPHS_JS = r'''    r1a: { xmin: -9.5, xmax: 9.5, ymin: -5, ymax: 31, w: 240, h: 215, alt: 'the graph of y = -x squared + 25, with a shaded triangle whose corners are the x-intercepts (-5, 0) and (5, 0) and the vertex (0, 25)',
        poly: [[-5, 0], [5, 0], [0, 25]],
        segs: [{ x1: -5, y1: 0, x2: 0, y2: 25 }, { x1: 5, y1: 0, x2: 0, y2: 25 }],
        curves: [{ f: function(x) { return 25 - x * x; }, from: -5.45, to: 5.45 }],
        points: [{ x: -5, y: 0, label: '(−5, 0)', dx: -50, dy: -8 }, { x: 5, y: 0, label: '(5, 0)', dx: 9, dy: -8 }, { x: 0, y: 25, label: '(0, 25)', dx: 9, dy: -3 }] },
    r1b: { xmin: -2, xmax: 10.5, ymin: -4, ymax: 22, w: 250, h: 215, alt: 'the graph of y = -x squared + 8x + 3, with shaded rectangle OPQR: P is (0, 3) on the y-axis, Q is (8, 3) on the graph and R is (8, 0)',
        poly: [[0, 0], [0, 3], [8, 3], [8, 0]],
        segs: [{ x1: 0, y1: 3, x2: 8, y2: 3 }, { x1: 8, y1: 3, x2: 8, y2: 0 }],
        curves: [{ f: function(x) { return -x * x + 8 * x + 3; }, from: -0.75, to: 8.75 }],
        points: [{ x: 0, y: 3, label: 'P', dx: -15, dy: -5 }, { x: 8, y: 3, label: 'Q', dx: 8, dy: -4 }, { x: 8, y: 0, label: 'R', dx: -15, dy: 16 }] },
    s1: { xmin: -4.6, xmax: 4.6, ymin: -2.5, ymax: 11.5, w: 250, h: 215, alt: 'a parabola that opens downward with its vertex Q on the y-axis; it crosses the x-axis at P on the left and R on the right, and triangle PQR is shaded',
        poly: [[-3, 0], [3, 0], [0, 9]],
        segs: [{ x1: -3, y1: 0, x2: 0, y2: 9 }, { x1: 3, y1: 0, x2: 0, y2: 9 }],
        curves: [{ f: function(x) { return 9 - x * x; }, from: -3.35, to: 3.35 }],
        points: [{ x: -3, y: 0, label: 'P', dx: -16, dy: 16 }, { x: 3, y: 0, label: 'R', dx: 8, dy: 16 }, { x: 0, y: 9, label: 'Q', dx: 9, dy: -3 }] },
    p4: { xmin: -1.6, xmax: 7.6, ymin: -5.6, ymax: 8, w: 270, h: 230, alt: 'the graph of y = x squared - 6x + 5: it crosses the x-axis at A and at B, and its vertex V is below the x-axis; triangle ABV is shaded',
        poly: [[1, 0], [5, 0], [3, -4]],
        segs: [{ x1: 1, y1: 0, x2: 3, y2: -4 }, { x1: 5, y1: 0, x2: 3, y2: -4 }],
        curves: [{ f: function(x) { return x * x - 6 * x + 5; }, from: -0.45, to: 6.45 }],
        points: [{ x: 1, y: 0, label: 'A', dx: 6, dy: -7 }, { x: 5, y: 0, label: 'B', dx: -16, dy: -7 }, { x: 3, y: -4, label: 'V', dx: -4, dy: 17 }] },
    p8: { xmin: -6, xmax: 11, ymin: -3, ymax: 21.5, w: 310, h: 240, alt: 'two parabolas: one opens upward from the origin and one opens downward from a point on the y-axis; they cross at K on the left and L on the right, and rectangle JKLM, with J and M on the x-axis, is shaded',
        poly: [[-3, 0], [-3, 9], [3, 9], [3, 0]],
        segs: [{ x1: -3, y1: 0, x2: -3, y2: 9 }, { x1: -3, y1: 9, x2: 3, y2: 9 }, { x1: 3, y1: 9, x2: 3, y2: 0 }],
        curves: [{ f: function(x) { return x * x; }, from: -4.45, to: 4.45, label: 'y = x²', lx: 4.8, ly: 19.5 }, { f: function(x) { return 18 - x * x; }, from: -4.45, to: 4.45, label: 'y = −x² + 18', lx: 4.7, ly: 3.2 }],
        points: [{ x: -3, y: 9, label: 'K', dx: -17, dy: 4 }, { x: 3, y: 9, label: 'L', dx: 8, dy: 4 }, { x: -3, y: 0, label: 'J', dx: -14, dy: 16 }, { x: 3, y: 0, label: 'M', dx: 5, dy: 16 }] },
    p12: { xmin: -3, xmax: 10.5, ymin: -3.4, ymax: 6.6, w: 290, h: 225, alt: 'a parabola through the origin that opens upward and a line through the origin; they cross again at P, and Q is on the x-axis directly below P; triangle OPQ is shaded',
        poly: [[0, 0], [8, 4], [8, 0]],
        segs: [{ x1: 8, y1: 4, x2: 8, y2: 0 }],
        lines: [{ m: 0.5, b: 0 }],
        curves: [{ f: function(x) { return 0.25 * x * (x - 6); }, from: -2.6, to: 9.4 }],
        points: [{ x: 8, y: 4, label: 'P', dx: -16, dy: -6 }, { x: 8, y: 0, label: 'Q', dx: 6, dy: 16 }] },
    c2: { xmin: -2, xmax: 11.5, ymin: -5, ymax: 30, w: 270, h: 230, alt: 'a parabola that opens downward and crosses the y-axis at P above the origin; Q is on the parabola at the same height as P, and R is on the x-axis directly below Q; rectangle OPQR is shaded',
        poly: [[0, 0], [0, 6], [9, 6], [9, 0]],
        segs: [{ x1: 0, y1: 6, x2: 9, y2: 6 }, { x1: 9, y1: 6, x2: 9, y2: 0 }],
        curves: [{ f: function(x) { return -x * x + 9 * x + 6; }, from: -0.9, to: 9.9 }],
        points: [{ x: 0, y: 6, label: 'P', dx: -15, dy: -5 }, { x: 9, y: 6, label: 'Q', dx: 8, dy: -4 }, { x: 9, y: 0, label: 'R', dx: -15, dy: 16 }] }'''


# Solids are drawn here as plain SVG pieces (pixel coordinates), because the shell's renderer only knows the xy-plane.
def _n(v): return ('%.1f' % v).rstrip('0').rstrip('.')
def _line(x1, y1, x2, y2, cls='ln'): return '<line class="%s" x1="%s" y1="%s" x2="%s" y2="%s"/>' % (cls, _n(x1), _n(y1), _n(x2), _n(y2))
def _poly(pts, cls='shade'): return '<polygon class="%s" points="%s"/>' % (cls, ' '.join(_n(x) + ',' + _n(y) for x, y in pts))
def _text(x, y, t, anchor='middle'):
    cls = 'g it' if re.search(r'[A-Za-z]', t) else 'g'
    return '<text class="%s" text-anchor="%s" x="%s" y="%s">%s</text>' % (cls, anchor, _n(x), _n(y + 5), t)
def _dot(x, y): return '<circle class="pt" cx="%s" cy="%s" r="2.6"/>' % (_n(x), _n(y))
def _ellipse(cx, cy, rx, ry, shade=False, back='hid'):
    """An ellipse seen from above the rim: the near half solid, the far half in class `back`."""
    s = ''
    if shade: s += '<ellipse class="shade" cx="%s" cy="%s" rx="%s" ry="%s"/>' % (_n(cx), _n(cy), _n(rx), _n(ry))
    arc = 'M%s,%s A%s,%s 0 0 %%d %s,%s' % (_n(cx - rx), _n(cy), _n(rx), _n(ry), _n(cx + rx), _n(cy))
    return s + '<path class="%s" d="%s"/><path class="ln" d="%s"/>' % (back, arc % 1, arc % 0)
def _right(x, y, ux, uy, vx, vy, k=8):
    return '<path class="sq" d="M%s,%s L%s,%s L%s,%s"/>' % (_n(x + ux * k), _n(y + uy * k), _n(x + (ux + vx) * k), _n(y + (uy + vy) * k), _n(x + vx * k), _n(y + vy * k))
def solid(w, h, alt, *pieces): return {'w': w, 'h': h, 'alt': alt, 'svg': ''.join(pieces)}

def box_pieces(x0, y0, W, H, ox, oy, lids=True):
    """A box in oblique view: front face with its top-left corner at (x0, y0); the back face is shifted by (ox, -oy)."""
    A, B, C, D = (x0, y0 + H), (x0 + W, y0 + H), (x0 + W, y0), (x0, y0)
    A2, B2, C2, D2 = [(p[0] + ox, p[1] - oy) for p in (A, B, C, D)]
    s = ''
    if lids: s += _poly([D, C, C2, D2]) + _poly([A, B, B2, A2])
    for p, q in ((A, A2), (A2, B2), (A2, D2)): s += _line(p[0], p[1], q[0], q[1], 'hid')
    for p, q in ((A, B), (B, C), (C, D), (D, A), (D, D2), (C, C2), (B, B2), (D2, C2), (C2, B2)): s += _line(p[0], p[1], q[0], q[1])
    return s, dict(A=A, B=B, C=C, D=D, A2=A2, B2=B2, C2=C2, D2=D2)

def cyl_pieces(cx, ytop, rx, ry, H, lids=True):
    s = ''
    if lids: s += '<ellipse class="shade" cx="%s" cy="%s" rx="%s" ry="%s"/>' % (_n(cx), _n(ytop + H), _n(rx), _n(ry))
    s += _ellipse(cx, ytop + H, rx, ry)
    s += '<ellipse class="%s" cx="%s" cy="%s" rx="%s" ry="%s"/>' % ('lid' if lids else 'ln', _n(cx), _n(ytop), _n(rx), _n(ry))
    return s + _line(cx - rx, ytop, cx - rx, ytop + H) + _line(cx + rx, ytop, cx + rx, ytop + H)

def cone_pieces(cx, ybase, rx, ry, H, shade=True):
    s = _ellipse(cx, ybase, rx, ry, shade=shade)
    s += _line(cx - rx, ybase, cx, ybase - H) + _line(cx + rx, ybase, cx, ybase - H)
    s += _line(cx, ybase - H, cx, ybase, 'dash') + _line(cx, ybase, cx + rx, ybase, 'dash') + _right(cx, ybase, 1, 0, 0, -1) + _dot(cx, ybase)
    return s

SOLIDS = {}
# Rule 2: three solids with two lids each (the lids are shaded)
_s, _p = box_pieces(24, 52, 96, 62, 34, 24)
SOLIDS['r2a'] = solid(180, 150, 'a rectangular box; its top and bottom faces, the two lids, are shaded, and the height h runs between them',
                      _s, _text(166, 71, 'h'), _text(89, 136, 'lid area B'))
SOLIDS['r2b'] = solid(150, 150, 'a cylinder; its top and bottom circles, the two lids, are shaded, and the height h runs between them',
                      cyl_pieces(66, 30, 44, 13, 78), _text(122, 69, 'h'), _text(66, 136, 'lid area B'))
_T = [(22, 104), (82, 104), (52, 50)]; _T2 = [(x + 92, y - 26) for x, y in _T]
SOLIDS['r2c'] = solid(200, 150, 'a triangular prism lying on its side; its two triangular ends, the lids, are shaded, and the distance h runs between them',
                      _poly(_T), _poly(_T2),
                      ''.join(_line(_T[i][0], _T[i][1], _T2[i][0], _T2[i][1], 'hid' if i == 0 else 'ln') for i in range(3)),
                      _line(_T2[0][0], _T2[0][1], _T2[1][0], _T2[1][1], 'hid'), _line(_T2[0][0], _T2[0][1], _T2[2][0], _T2[2][1], 'hid'), _line(_T2[1][0], _T2[1][1], _T2[2][0], _T2[2][1]),
                      ''.join(_line(_T[i][0], _T[i][1], _T[(i + 1) % 3][0], _T[(i + 1) % 3][1]) for i in range(3)),
                      _text(140, 104, 'h'), _text(64, 136, 'lid area B'))
# Rule 3: a cone and a pyramid, each with its base shaded and its height dashed
SOLIDS['r3a'] = solid(170, 170, 'a cone with its circular base shaded; the height h runs from the tip straight down to the center of the base, the radius is r and the slant height s runs along the side',
                      cone_pieces(82, 130, 56, 20, 102), _text(72, 84, 'h'), _text(110, 138, 'r'), _text(124, 74, 's'))
_F1, _F2, _F3, _F4 = (20, 140), (116, 140), (160, 112), (64, 112); _AP = (90, 26); _CN = (90, 126)
SOLIDS['r3b'] = solid(180, 170, 'a pyramid with a shaded rectangular base; the height h runs from the tip straight down to the center of the base',
                      _poly([_F1, _F2, _F3, _F4]),
                      _line(*_F3, *_F4, 'hid'), _line(*_F4, *_F1, 'hid'), _line(*_AP, *_F4, 'hid'),
                      _line(*_F1, *_F2), _line(*_F2, *_F3), _line(*_AP, *_F1), _line(*_AP, *_F2), _line(*_AP, *_F3),
                      _line(*_AP, *_CN, 'dash'), _dot(*_CN), _text(82, 99, 'h'))
# Rule 7: the diagonal of a box
_s, _p = box_pieces(26, 50, 112, 66, 40, 28, lids=False)
SOLIDS['r7'] = solid(210, 150, 'a rectangular box with a dashed diagonal d from the front bottom left corner to the back top right corner; the edges are labeled l, w and h',
                     _s, _line(*_p['A'], *_p['C2'], 'dash'), _dot(*_p['A']), _dot(*_p['C2']),
                     _text(82, 130, 'ℓ'), _text(168, 110, 'w'), _text(190, 58, 'h'), _text(94, 62, 'd'))
# Step 2: a triangular prism with a base of 8, a height of 3 and a length of 10
_T = [(20, 118), (110, 118), (65, 84)]; _T2 = [(x + 118, y - 30) for x, y in _T]
SOLIDS['s2'] = solid(250, 150, 'a triangular prism lying on its side: each triangular end has a base of 8 and a height of 3, and the prism is 10 long',
                     _poly(_T),
                     ''.join(_line(_T[i][0], _T[i][1], _T2[i][0], _T2[i][1], 'hid' if i == 0 else 'ln') for i in range(3)),
                     _line(_T2[0][0], _T2[0][1], _T2[1][0], _T2[1][1], 'hid'), _line(_T2[0][0], _T2[0][1], _T2[2][0], _T2[2][1], 'hid'), _line(_T2[1][0], _T2[1][1], _T2[2][0], _T2[2][1]),
                     ''.join(_line(_T[i][0], _T[i][1], _T[(i + 1) % 3][0], _T[(i + 1) % 3][1]) for i in range(3)),
                     _line(65, 84, 65, 118, 'dash'), _right(65, 118, 1, 0, 0, -1, 6),
                     _text(65, 132, '8'), _text(57, 99, '3'), _text(178, 116, '10'))
# Step 3: a cone with a radius of 6 and a slant height of 10
SOLIDS['s3'] = solid(190, 180, 'a cone: the radius of the base is 6, the slant height along the side is 10, and the height h runs from the tip straight down to the center of the base',
                     cone_pieces(88, 140, 60, 21, 108), _text(78, 92, 'h'), _text(118, 148, '6'), _text(136, 80, '10'))
# Challenge 6: a cone cut by a plane parallel to its base, 6 below the tip (the whole height is 9)
SOLIDS['c6'] = solid(210, 200, 'a cone with a height of 9, cut by a plane parallel to its base; the cut is 6 below the tip and 3 above the base',
                     _ellipse(90, 164, 63, 16), _ellipse(90, 124, 42, 10.7),
                     _line(27, 164, 90, 44), _line(153, 164, 90, 44), _line(90, 44, 90, 164, 'dash'), _dot(90, 164), _dot(90, 124),
                     _line(172, 44, 172, 164, 'sq'), _line(167, 44, 177, 44, 'sq'), _line(167, 124, 177, 124, 'sq'), _line(167, 164, 177, 164, 'sq'),
                     _text(186, 84, '6'), _text(186, 144, '3'))

FIGS_JS = ('var FIGS = {\n' + GRAPHS_JS + ',\n' +
           ',\n'.join('    ' + k + ': ' + json.dumps(v, ensure_ascii=False) for k, v in SOLIDS.items()) + '\n};\n' +
           "function fig(name) {\n    var f = FIGS[name];\n    if (!f) return '';\n    if (!f.svg) return graphSVG(f);\n"
           "    return '<svg class=\"fig\" viewBox=\"0 0 ' + f.w + ' ' + f.h + '\" width=\"' + f.w + '\" height=\"' + f.h + '\" role=\"img\" aria-label=\"' + f.alt + '\">' + f.svg + '</svg>';\n}")
N_FIGS = 7 + len(SOLIDS)

# ---------------------------------------------------------------- PAGE COPY (intro cards and prompts placed by build())
TAB2_INTRO = (r'The main idea behind these rules is simple: <strong>an area is two lengths multiplied together, and a volume is a base area multiplied by a height.</strong> '
              r'A prism or a cylinder keeps its whole base all the way up. A pyramid or a cone narrows to a point, and it holds one third as much. '
              r'Each question asks you to find the lengths that the formula needs. On a graph, they come from key points. In a solid, they come from the base and the height.')
TAB3_TOOLBAR = ('There is no time limit here. You can enter fractions as 27/2 or 13.5; both are accepted. When an answer is a multiple of π, the question asks for the number in front. '
                'Sections A to E use the starred rules, and sections F and G cover the unstarred ones. Once you feel comfortable, try responding without pausing for long.')
TAB4_INTRO = (r'Twelve SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). '
              r'They move from easier questions through medium to medium-hard at the end. Three include a graph. '
              r'A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
              r'Before you compute, identify the question type: is the figure on a graph, is the solid a two-lid solid or a pointed one, and is the question asking for a volume or working backward from one? '
              r'Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it, and <em>Load into Desmos</em> places a question&#39;s equations in the graph when it has them. '
              r'Use Desmos when it helps: finding intercepts, a vertex or a crossing point on a graph. '
              r'For the solids, writing the formula by hand is usually quicker.')
TAB5_INTRO = (r'These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. '
              r'Each one pairs a rule you already have with a second idea (two solids with equal volumes, an unknown constant in a graph, two percent changes at once, '
              r'water that rises in a tank, a diagonal that leads to a volume, a cone cut into two pieces). '
              r'Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. '
              r'Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the one marked <em>extra</em> leans on an unstarred rule.')
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
TAKEAWAY_PROMPT = (r'Write one sentence you can use the next time an area or volume question shows up. Make it an if-then. '
                   r'(Shape: “When a question gives a solid, I find ______ before I use the height.”)')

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
    ".fig text.g { font-size: 15px; }",
    ".fig .hid { stroke: #21442B; stroke-width: 1.3; stroke-dasharray: 4 3; fill: none; }",
    ".fig .lid { fill: rgba(221,162,94,0.25); stroke: #21442B; stroke-width: 2; }",
    ".fig .grid { stroke: rgba(45,45,45,0.13); stroke-width: 1; }",
    ".fig .dom { stroke: #BC6C26; stroke-width: 6; stroke-linecap: round; opacity: 0.5; }",
    ".fig text.sm { font-family: 'Inter', sans-serif; font-size: 11px; font-style: normal; fill: #5A5A5A; }",
]
FIG_CSS = '\n'.join(FIG_RULES) + r'''
.fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-start; justify-content: center; margin: 4px 0 10px; }
.fig-row .fig { margin: 4px 0; }
.ref-page .fig-row { margin-left: 24px; }
.ref-ex .vtab { margin: 2px 0 8px; }
@media (max-width: 768px) { .ref-page .fig-row { margin-left: 0; } }
@media (max-width: 480px) { table.cases th { padding: 8px 8px; letter-spacing: 0.3px; } table.cases td { padding: 9px 8px; } table.cases td.fname { white-space: normal; } }
''' + DZ_BADGE_CSS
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
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Area and Volume</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Area and Volume</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; AREA AND VOLUME')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Area and Volume')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Area and Volume Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Area and volume rules</h2>')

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
        '<p style="font-size:14px; margin-top:10px;">For scale factors built step by step, with similar triangles and regions between similar figures, see <a href="' + SIM_URL + '" ' + A_STYLE + '>Similar Figures &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For the Pythagorean theorem and the area of a triangle, see <a href="' + TRI_URL + '" ' + A_STYLE + '>Triangles &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For circles in the $xy$-plane, see <a href="' + CIRC_URL + '" ' + A_STYLE + '>Circle Equations &#8594;</a></p>\n'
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
    html = html.replace('sat-linear-sheet:rule', 'sat-area-volume-sheet:rule')
    html = replace_once(html, "(i === 5 ? 'That was the last starred step. The next three are the extras.' : '')",
                        "(i === %d ? 'That was the last starred step. The last two cover ideas that come up less often.' : '')" % LAST_STARRED_STEP_INDEX)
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
TAG_SOURCE = 'sat-math-area-and-volume'
TAG_TITLE = 'SAT Math 18: Area and Volume'
TAG_DIFFICULTY = {
    'medium': 'Q1 Q5 Q6 Q7 F4 F5 F6 F15 F20 F26 F27 F31 F32 F34 F35',
}
_MIX = 'concept.perimeter-area-volume-mixed'
_P = 'formula.scale-power'
_LEFT = 'formula.left-out-factor'
TAGS = {
    'Q1': 'area-from-coordinates',
    'Q2': 'volume-prism-cylinder',
    'Q3': 'volume-pyramid-cone',
    'Q4': 'volume-work-backward',
    'Q5': 'scale-factor-areas',
    'Q6': 'surface-area',
    'Q7': 'solid-diagonal',
    'F1': 'area-from-coordinates',
    'F2': 'area-from-coordinates',
    'F3': 'area-from-coordinates',
    'F4': 'area-from-coordinates',
    'F5': 'area-from-coordinates',
    'F6': 'area-from-coordinates',
    'F7': 'volume-prism-cylinder',
    'F8': 'volume-prism-cylinder',
    'F9': 'volume-prism-cylinder',
    'F10': 'volume-prism-cylinder',
    'F11': 'volume-prism-cylinder',
    'F12': 'volume-pyramid-cone',
    'F13': 'volume-pyramid-cone',
    'F14': 'volume-pyramid-cone',
    'F15': 'volume-pyramid-cone',
    'F16': 'volume-pyramid-cone',
    'F17': 'volume-sphere',
    'F18': 'volume-work-backward',
    'F19': 'volume-work-backward',
    'F20': 'volume-work-backward',
    'F21': 'volume-work-backward',
    'F22': 'rate-formula-density',
    'F23': 'scale-factor-volumes',
    'F24': 'scale-one-dimension-change',
    'F25': 'scale-one-dimension-change',
    'F26': 'scale-one-dimension-change',
    'F27': 'scale-ratio-backward',
    'F28': 'scale-factor-lengths',
    'F29': 'surface-area',
    'F30': 'surface-area',
    'F31': 'surface-area',
    'F32': 'surface-area',
    'F33': 'solid-diagonal',
    'F34': 'solid-diagonal',
    'F35': 'solid-diagonal',
    'P1': ('volume-prism-cylinder', {'A': (_MIX, 'Added the three lengths.'),
            'B': (_LEFT, 'Gave the area of the lid alone, without the height.'),
            'D': (_MIX, 'Gave the surface area.')}),
    'P2': 'volume-prism-cylinder',
    'P3': ('volume-pyramid-cone', {'A': ('formula', 'Multiplied π, the radius and the height, without squaring the radius.'),
            'C': ('formula', 'Used one half where the cone uses one third.'),
            'D': (_LEFT, 'Left out the one third.')}),
    'P4': 'area-from-coordinates',
    'P5': ('volume-work-backward', {'B': ('formula.diameter-for-radius', 'Gave the diameter where the radius is asked.'),
            'C': ('procedure', 'Divided 49 by 2 where a square root belongs.'),
            'D': ('misread.stopped-early', 'Stopped at r squared.')}),
    'P6': 'volume-work-backward',
    'P7': ('scale-one-dimension-change', {'A': (_P, 'Multiplied 4 by 1/2 without squaring the 4.'),
            'C': (_LEFT, 'Left out the change in height.'),
            'D': (_P, 'Cubed the 4, as if the whole cylinder were scaled.')}),
    'P8': 'area-from-coordinates',
    'P9': ('volume-prism-cylinder', {'A': (_MIX, 'Added the three areas.'),
            'C': ('unclassified', 'No common path to 168 found.'),
            'D': ('misread.stopped-early', 'Stopped at the product of the areas, which is the volume squared.')}),
    'P10': 'volume-pyramid-cone',
    'P11': ('surface-area', {'A': (_LEFT, 'Gave the side alone, without the two circular ends.'),
            'C': (_MIX, 'Gave the volume of this cylinder.'),
            'D': ('formula', 'Put the radius to the third power. An area has length to the second power.')}),
    'P12': 'area-from-coordinates',
    'C1': ('volume-pyramid-cone', {'A': ('setup.words-order-reversed', 'Gave the ratio the other way round: cylinder to cone.'),
            'B': (_LEFT, 'Used only the one third and left out the cylinder\'s extra height.'),
            'D': ('misread.stopped-early', 'Stopped at the ratio of the squares of the radii.')}),
    'C1a': 'volume-pyramid-cone',
    'C1b': 'volume-pyramid-cone',
    'C1c': 'volume-pyramid-cone',
    'C2': 'area-from-coordinates',
    'C3': ('scale-one-dimension-change', {'A': (_P, 'Multiplied 1.5 by 0.5 without squaring the 1.5.'),
            'B': ('concept', 'Assumed the increase and the decrease cancel.'),
            'D': ('unclassified', 'No common path to a 25% increase found.')}),
    'C4': 'volume-prism-cylinder',
    'C5': 'solid-diagonal',
    'C6': ('scale-factor-volumes', {'A': (_P, 'Took one third of the volume for one third of the height.'),
            'B': (_P, 'Used k squared: removed 4/9 of the volume.'),
            'C': (_P, 'Scaled the small cone by k, not k cubed.')}),
    'X1': ('volume-prism-cylinder', {'A': ('setup.added-for-multiplied', 'Added the base area and the height.'),
            'B': ('formula', 'Took half, as for a triangle.'),
            'D': ('formula', 'Doubled the volume.')}),
    'X2': ('volume-pyramid-cone', {'A': ('formula', 'Multiplied a side by the height, not the base area.'),
            'C': ('formula', 'Used one half where the pyramid uses one third.'),
            'D': (_LEFT, 'Left out the one third: the volume of the box.')}),
    'X3': ('scale-one-dimension-change', {'A': (_P, 'Doubled the volume, without squaring the 2.'),
            'B': ('unclassified', 'No common path to 105π found.'),
            'D': (_P, 'Multiplied by 2 cubed, as if the height doubled too.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
