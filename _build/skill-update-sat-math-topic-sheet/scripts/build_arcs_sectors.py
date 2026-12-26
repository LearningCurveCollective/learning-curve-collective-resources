#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-8B-Arcs-Sectors-and-Angles.html from the linear-equations sheet's shell.
Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the content
swaps. This sheet follows Circle Equations in the series. It covers the geometry of a circle that the
Circle Equations sheet leaves out: central angles and arcs, arc length, sector area (each formula in degrees and
in radians), tangent lines, inscribed angles, and a circle inscribed in a right triangle.
All questions use original numbers and figures.

Source: Tip 49 of the prep book Torin assigns (question types only, new numbers).

Radians. This sheet comes before Trigonometry in the work-through order, so it introduces radians itself
in a short box before Rule 1 (RADIANS_BOX: pi radians = 180 degrees, converting both ways, one worked
example) and practises the conversion in the last two questions of Skill Practice section A. They are at
the end of the section so that answers a student saved before the box was added still line up with their
questions. The Trigonometry sheet (Rule 5) teaches degrees and radians in full; the box links to it for more.

It was copied from build_trigonometry.py and keeps that file's geoSVG figure renderer. New here: three
keys for parts of a circle (`sectors`, `csegs` for the region between a chord and its arc, and `carcs`
for a thicker arc) and tangent_fig(), which draws two tangent segments from one point to scale.
Answer key: verify_arcs_sectors.py (same folder) recomputes every answer."""
import json, math, os, re, sys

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
OUT = ROOT + '/test-prep/sat/SAT-Math-8B-Arcs-Sectors-and-Angles.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
CIRC_URL = SITE + 'test-prep/sat/SAT-Math-8-Circle-Equations.html'
TRIG_URL = SITE + 'test-prep/sat/SAT-Math-13-Trigonometry.html'
TRI_URL = SITE + 'test-prep/sat/SAT-Math-4-Triangles.html'
DESMOS1_URL = SITE + 'test-prep/sat/SAT-Desmos-1-Core-Moves.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-4C-Similar-Figures.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Similar Figures'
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


# ---------------------------------------------------------------- TAB 1: RULES
TRIG_LINK = '<a href="' + TRIG_URL + '" ' + A_STYLE + '>Trigonometry</a>'
CIRC_LINK = '<a href="' + CIRC_URL + '" ' + A_STYLE + '>Circle Equations</a>'

# The radians box: a short card before Rule 1. It is not a numbered rule (its class is "ref-rule radians"),
# so the rule count and the starred steps stay as they are.
RADIANS_BOX = ('<div class="ref-rule radians"><div class="ref-rule-line"><span class="rtag">Before you start</span><span class="rname">Radians in brief</span></div>\n' +
    r'<p class="ref-lead">An angle can be measured in degrees or in radians. Half of a full turn is $180^\circ$, and it is also $\pi$ radians. Every conversion between the two units comes from that one fact.</p>' + '\n' +
    '<div class="fbox">\n' +
    frow('the fact to keep', r'$\pi \text{ radians} = 180^\circ$') +
    frow('radians to degrees', r'multiply by $\dfrac{180}{\pi}$') +
    frow('degrees to radians', r'multiply by $\dfrac{\pi}{180}$') +
    frow('a quick route', r'to go from radians to degrees, replace $\pi$ with $180^\circ$') + '</div>\n' +
    '<div class="ref-ex"><span class="exlab">Example</span>' +
    r'$\dfrac{2\pi}{3}$ radians in degrees: $\dfrac{2\pi}{3} \cdot \dfrac{180}{\pi} = 120$, so the angle measures $120^\circ$. To go back, $120 \cdot \dfrac{\pi}{180} = \dfrac{2\pi}{3}$.' + '</div>\n' +
    note(r'Each of the first three rules gives its formula in degrees and in radians. For more on radians, see Rule 5 of ' + TRIG_LINK + '.') + '</div>\n')

RULES = r'''
<p class="ref-intro">Some SAT circle questions are about a part of a circle: an arc, a sector, or an angle made by radii, chords or tangent lines. Most of them come down to one idea. A central angle takes a fraction of the full turn, and its arc and its sector take the same fraction of the circumference and of the area. The angle may be given in degrees or in radians, so each formula here is written both ways. If radians are new to you, start with the short box before Rule 1. For the equation of a circle in the $xy$-plane, see ''' + CIRC_LINK + r'''. As you practice, start by identifying the question type. Then decide whether the angle is in degrees or radians, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span></div>
''' + RADIANS_BOX + rule(1, 'Central angles and arcs', True, r'''
<p class="ref-lead">A central angle has its vertex at the center of the circle. The arc between its sides has the same measure as the angle. A full turn is $360^\circ$, which is $2\pi$ radians, so the angle also tells you what fraction of the circle the arc is.</p>
''' + figslot('r_arc') + r'''<div class="fbox">
''' + frow('arc measure', r'the measure of an arc equals the measure of its central angle') +
      frow('minor and major arcs', r'the two arcs between the same points add to $360^\circ$') +
      frow('fraction of the circle, in degrees', r'$\dfrac{x}{360}$ for a central angle of $x^\circ$') +
      frow('fraction of the circle, in radians', r'$\dfrac{\theta}{2\pi}$ for a central angle of $\theta$ radians') +
      frow('changing units', r'$\pi \text{ radians} = 180^\circ$. The radians box before this rule shows how to convert') + r'''</div>
''' + ex('A', r'A central angle measures $70^\circ$. Its minor arc measures $70^\circ$, and the major arc measures $360 - 70 = 290$ degrees.') +
    ex('B', r'A central angle measures $\dfrac{2\pi}{5}$ radians. Its arc is $\dfrac{2\pi}{5} \div 2\pi = \dfrac{1}{5}$ of the circle. In degrees, the angle is $\dfrac{360}{5} = 72$.') +
    ex('C', r'An arc is $\dfrac{3}{10}$ of a circle. Its central angle measures $\dfrac{3}{10} \cdot 360 = 108$ degrees.') +
    note(r'The measure of an arc is an angle, in degrees or radians. The length of an arc is a distance along the circle. Rule 2 connects the two.')) + \
rule(2, 'Arc length', True, r'''
<p class="ref-lead">An arc is a fraction of the circumference, $2\pi r$. The central angle gives the fraction. In radians the formula becomes short: the arc length is the radius times the angle.</p>
<div class="fbox">
''' + frow('in degrees', r'$\text{arc length} = \dfrac{x}{360} \cdot 2\pi r$') +
      frow('in radians', r'$\text{arc length} = r\theta$') +
      frow('why they agree', r'$\dfrac{\theta}{2\pi} \cdot 2\pi r = r\theta$') +
      frow('working backward', r'$\dfrac{\text{arc length}}{\text{circumference}}$ is the fraction of the circle. Multiply it by $360$ for degrees, or by $2\pi$ for radians') + r'''</div>
''' + ex('A', r'The radius is $9$ and the central angle is $140^\circ$. The circumference is $18\pi$, and the arc length is $\dfrac{140}{360} \cdot 18\pi = 7\pi$.') +
    ex('B', r'The radius is $15$ and the central angle is $\dfrac{2\pi}{3}$ radians. The arc length is $15 \cdot \dfrac{2\pi}{3} = 10\pi$.') +
    ex('C', r'An arc of length $4\pi$ is on a circle with radius $16$. The central angle is $\dfrac{4\pi}{16} = \dfrac{\pi}{4}$ radians, which is $45^\circ$.') +
    ex('D', r'An arc of length $5\pi$ has a central angle of $50^\circ$. The arc is $\dfrac{50}{360} = \dfrac{5}{36}$ of the circle, so the circumference is $5\pi \cdot \dfrac{36}{5} = 36\pi$ and the radius is $18$.') +
    note(r'Use $r\theta$ only when the angle is in radians. If the angle is in degrees, use the fraction $\dfrac{x}{360}$, or convert the angle first.')) + \
rule(3, 'Sector area', True, r'''
<p class="ref-lead">A sector is the region between two radii and their arc, like a slice of a pie. It is the same fraction of the area, $\pi r^2$, that its arc is of the circumference.</p>
''' + figslot('r_sector') + r'''<div class="fbox">
''' + frow('in degrees', r'$\text{sector area} = \dfrac{x}{360} \cdot \pi r^2$') +
      frow('in radians', r'$\text{sector area} = \dfrac{1}{2} r^2\theta$') +
      frow('why they agree', r'$\dfrac{\theta}{2\pi} \cdot \pi r^2 = \dfrac{1}{2} r^2\theta$') +
      frow('one fraction, three ways', r'$\dfrac{\text{central angle}}{360^\circ} = \dfrac{\text{arc length}}{2\pi r}$, and both equal $\dfrac{\text{sector area}}{\pi r^2}$') + r'''</div>
''' + ex('A', r'The radius is $8$ and the central angle is $135^\circ$. The area of the circle is $64\pi$, and the sector area is $\dfrac{135}{360} \cdot 64\pi = 24\pi$.') +
    ex('B', r'The radius is $14$ and the central angle is $\dfrac{3\pi}{7}$ radians. The sector area is $\dfrac{1}{2} \cdot 196 \cdot \dfrac{3\pi}{7} = 42\pi$.') +
    ex('C', r'A sector of a circle with radius $6$ has an area of $15\pi$. The area of the circle is $36\pi$, so the sector is $\dfrac{15}{36} = \dfrac{5}{12}$ of the circle. Its central angle is $\dfrac{5}{12} \cdot 360 = 150$ degrees.') +
    ex('D', r'A sector with a central angle of $36^\circ$ is cut from a circle with radius $10$. The part that remains has a central angle of $324^\circ$, so its area is $\dfrac{324}{360} \cdot 100\pi = 90\pi$.') +
    note(r'Arc length uses $r$, and sector area uses $r^2$. In radians, the sector formula also has the $\dfrac{1}{2}$.')) + \
rule(4, 'Tangent lines', True, r'''
<p class="ref-lead">A tangent line touches a circle at one point. The radius drawn to that point is perpendicular to the tangent line, so a tangent question usually contains a right angle that the figure does not mark.</p>
''' + figslot('r_tan') + r'''<div class="fbox">
''' + frow('radius and tangent', r'the radius to the point of tangency makes a $90^\circ$ angle with the tangent line') +
      frow('two tangents from one point', r'the two tangent segments have the same length: $QP = QR$') +
      frow('the angle between two tangents', r'in the figure, the angles at $P$ and $R$ are right angles, so the angle at $O$ and the angle at $Q$ add to $180^\circ$') +
      frow(r'why they add to $180^\circ$', r'the four angles of quadrilateral $OPQR$ add to $360^\circ$, and two of them are $90^\circ$') + r'''</div>
''' + ex('A', r'A line is tangent to a circle with center $O$ at point $P$, and $Q$ is another point on the line. If $OP = 7$ and $PQ = 24$, triangle $OPQ$ has a right angle at $P$, so $OQ = \sqrt{7^2 + 24^2} = \sqrt{625} = 25$.') +
    ex('B', r'Two tangent lines from point $Q$ touch a circle at $P$ and $R$, and angle $PQR$ measures $40^\circ$. The central angle $POR$ measures $180 - 40 = 140$ degrees.') +
    ex('C', r'Two tangent segments from one point have lengths $3x - 4$ and $x + 10$. They are equal, so $3x - 4 = x + 10$ and $x = 7$. Each segment has length $17$.') +
    ex('D', r'Two tangent lines from point $Q$ meet at an angle of $80^\circ$, and the radius of the circle is $9$. The central angle between the points of tangency is $100^\circ$, so the minor arc between them has length $\dfrac{100}{360} \cdot 18\pi = 5\pi$.') +
    note(r'When a figure shows a tangent line, draw the radius to the point of tangency and mark the right angle. That step often turns the question into a right triangle or an arc question.')) + \
rule(5, 'Inscribed angles', False, r'''
<p class="ref-lead">An inscribed angle has its vertex on the circle, and its sides are chords. It measures half of the central angle that cuts off the same arc.</p>
''' + figslot('r_ins') + r'''<div class="fbox">
''' + frow('the rule', r'an inscribed angle is $\dfrac{1}{2}$ of the central angle on the same arc') +
      frow('from the arc', r'an inscribed angle measures half of its arc') +
      frow('angle in a semicircle', r'an inscribed angle whose sides go to the ends of a diameter is a right angle, because its arc is $180^\circ$') + r'''</div>
''' + ex('A', r'A central angle measures $124^\circ$. An inscribed angle that cuts off the same arc measures $\dfrac{124}{2} = 62$ degrees.') +
    ex('B', r'An inscribed angle measures $48^\circ$. The arc it cuts off measures $2 \cdot 48 = 96$ degrees.') +
    ex('C', r'$\overline{AB}$ is a diameter of length $34$, and $C$ is a point on the circle with $AC = 16$. Angle $ACB$ is a right angle, so $BC = \sqrt{34^2 - 16^2} = \sqrt{900} = 30$.') +
    note(r'Check where the vertex is. At the center, the angle equals the arc. On the circle, the angle is half of the arc.')) + \
rule(6, 'A circle inscribed in a right triangle', False, r'''
<p class="ref-lead">A circle inscribed in a triangle touches all three sides. In a right triangle with legs $a$ and $b$ and hypotenuse $c$, the radius has a short formula. It comes from the tangent rule: the two tangent segments from each corner are equal.</p>
''' + figslot('r_inc') + r'''<div class="fbox">
''' + frow('the radius', r'$r = \dfrac{a + b - c}{2}$') +
      frow('why it works', r'the radii to the two legs make a square of side $r$ at the right angle. The rest of the legs, $a - r$ and $b - r$, match the two parts of the hypotenuse: $(a - r) + (b - r) = c$') + r'''</div>
''' + ex('A', r'The legs of a right triangle are $12$ and $16$. The hypotenuse is $\sqrt{12^2 + 16^2} = \sqrt{400} = 20$. The radius of the inscribed circle is $\dfrac{12 + 16 - 20}{2} = 4$.') +
    ex('B', r'A check for Example A: the two parts of the hypotenuse are $12 - 4 = 8$ and $16 - 4 = 12$, and $8 + 12 = 20$.') +
    note(r'This formula is for right triangles. Find the hypotenuse first if the question gives only the legs.')) + r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''' + mistake(1, 'mixing up arc measure and arc length', r'An arc of $90^\circ$ on a circle with radius $2$ has length $\pi$. The same $90^\circ$ arc on a circle with radius $20$ has length $10\pi$. The measure is the angle, and the length depends on the radius.') + \
      mistake(2, r'using $r\theta$ with an angle in degrees', r'With a radius of $9$ and a central angle of $140^\circ$, the arc length is $7\pi$, which is about $22$. Multiplying $9$ by $140$ gives $1260$, far more than the whole circumference. The formula $r\theta$ needs radians.') + \
      mistake(3, 'using the diameter where the formula uses the radius', r'If a question gives a diameter of $16$, the radius is $8$. The area is $64\pi$, not $256\pi$.') + \
      mistake(4, r'leaving out the $\dfrac{1}{2}$ or the square in a sector area', r'With a radius of $14$ and an angle of $\dfrac{3\pi}{7}$ radians, the sector area is $\dfrac{1}{2} \cdot 14^2 \cdot \dfrac{3\pi}{7} = 42\pi$. The arc length is $14 \cdot \dfrac{3\pi}{7} = 6\pi$. Check which one the question asks for.') + \
      mistake(5, 'setting the angle between two tangents equal to the central angle', r'The two angles add to $180^\circ$. If the tangents meet at $40^\circ$, the central angle is $140^\circ$.') + \
      mistake(6, 'treating an inscribed angle like a central angle', r'An inscribed angle of $48^\circ$ cuts off an arc of $96^\circ$, not $48^\circ$. Look at the vertex: on the circle means half.')

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Central angles and arcs",
  "rule": r"arc measure = central angle &nbsp;·&nbsp; fraction of the circle: $\dfrac{x}{360}$ in degrees, $\dfrac{\theta}{2\pi}$ in radians",
  "say": r"Many circle questions start with a fraction. If you know what fraction of the circle an arc is, you know its central angle. If you know the central angle, you know the fraction.",
  "prob": r"Points $A$ and $B$ are on a circle with center $O$. Minor arc $AB$ is $\dfrac{7}{20}$ of the circumference of the circle. What is the measure of angle $AOB$, in degrees?",
  "sol": r"<strong>Step 1: use the same fraction for the angle.</strong> The central angle is $\dfrac{7}{20}$ of a full turn.<br><strong>Step 2: multiply.</strong> $\dfrac{7}{20} \cdot 360 = 7 \cdot 18 = 126$. Angle $AOB$ measures $126^\circ$.",
  "trap": r"Multiplying by $180$. A full turn is $360^\circ$. The number $180$ belongs to $\pi$ radians, which is half of a turn.",
  "micro": {"q": r"A central angle measures $54^\circ$. Its arc is what fraction of the circle?", "accept": ["3/20", "0.15", ".15"],
            "exp": r"$\dfrac{54}{360} = \dfrac{3}{20}$, because $54 = 3 \cdot 18$ and $360 = 20 \cdot 18$."}},
 {"ess": True, "name": "Rule 2: Arc length",
  "rule": r"degrees: $\dfrac{x}{360} \cdot 2\pi r$ &nbsp;·&nbsp; radians: $r\theta$",
  "say": r"Find the circumference, then take the fraction that the central angle gives you. If the angle is in radians, multiply the radius by the angle.",
  "prob": r"A circle has a radius of $48$. A central angle of the circle measures $75^\circ$. The length of the arc it cuts off is $k\pi$. What is the value of $k$?",
  "sol": r"<strong>Step 1: find the circumference.</strong> $2\pi \cdot 48 = 96\pi$.<br><strong>Step 2: find the fraction.</strong> $\dfrac{75}{360} = \dfrac{5}{24}$.<br><strong>Step 3: multiply.</strong> $\dfrac{5}{24} \cdot 96\pi = 20\pi$, so $k = 20$.",
  "trap": r"Using $48\pi$ as the circumference, which gives $10\pi$. The circumference is $2\pi r$, so it uses the diameter, $96$.",
  "micro": {"q": r"A circle has a radius of $21$. A central angle measures $\dfrac{4\pi}{7}$ radians. The length of its arc is $k\pi$. The value of $k$ is", "accept": ["12"],
            "exp": r"The angle is in radians, so the arc length is $r\theta$: $21 \cdot \dfrac{4\pi}{7} = 12\pi$."}},
 {"ess": True, "name": "Rule 3: Sector area",
  "rule": r"degrees: $\dfrac{x}{360} \cdot \pi r^2$ &nbsp;·&nbsp; radians: $\dfrac{1}{2} r^2\theta$",
  "say": r"A sector takes the same fraction of the area that its angle takes of a full turn. Find the area of the whole circle first, then take the fraction.",
  "fig": "s3",
  "prob": r"In the figure above, the circle has center $O$ and a radius of $9$. The measure of angle $AOB$ is $160^\circ$. The area of the shaded sector is $k\pi$. What is the value of $k$?",
  "sol": r"<strong>Step 1: find the area of the circle.</strong> $\pi \cdot 9^2 = 81\pi$.<br><strong>Step 2: find the fraction.</strong> $\dfrac{160}{360} = \dfrac{4}{9}$.<br><strong>Step 3: multiply.</strong> $\dfrac{4}{9} \cdot 81\pi = 36\pi$, so $k = 36$.",
  "trap": r"Answering $8$. That is the arc length, $\dfrac{4}{9} \cdot 18\pi = 8\pi$. A sector area uses $\pi r^2$.",
  "micro": {"q": r"A circle has a radius of $4$. A sector has a central angle of $\dfrac{5\pi}{8}$ radians. The area of the sector is $k\pi$. The value of $k$ is", "accept": ["5"],
            "exp": r"In radians the sector area is $\dfrac{1}{2} r^2\theta$: $\dfrac{1}{2} \cdot 16 \cdot \dfrac{5\pi}{8} = 5\pi$."}},
 {"ess": True, "name": "Rule 4: Tangent lines",
  "rule": r"radius and tangent meet at $90^\circ$ &nbsp;·&nbsp; two tangents from one point are equal",
  "say": r"When two tangent lines come from one point, draw both radii to the points of tangency. You get a quadrilateral with two right angles, so the other two angles add to $180^\circ$.",
  "fig": "s4",
  "prob": r"In the figure above, $\overline{QP}$ and $\overline{QR}$ are tangent to the circle with center $O$ at points $P$ and $R$. The measure of angle $POR$ is $128^\circ$. What is the measure of angle $PQR$, in degrees?",
  "sol": r"<strong>Step 1: mark the right angles.</strong> A radius is perpendicular to a tangent line at the point of tangency, so the angles at $P$ and $R$ are $90^\circ$.<br><strong>Step 2: add the angles of quadrilateral $OPQR$.</strong> $90 + 90 + 128 + \text{angle } PQR = 360$.<br><strong>Step 3: solve.</strong> Angle $PQR$ measures $360 - 308 = 52$ degrees.",
  "trap": r"Answering $128$ or $64$. The angle at $Q$ is not equal to the central angle, and it is not half of it. The two angles add to $180^\circ$.",
  "micro": {"q": r"A line is tangent to a circle with center $O$ at point $P$, and $Q$ is another point on the line. If $OP = 24$ and $OQ = 51$, then $PQ =$", "accept": ["45"],
            "exp": r"The right angle is at $P$, so $\overline{OQ}$ is the hypotenuse: $PQ = \sqrt{51^2 - 24^2} = \sqrt{2025} = 45$."}},
 {"ess": False, "name": "Rule 5: Inscribed angles",
  "rule": r"inscribed angle $= \dfrac{1}{2}$ of the central angle on the same arc",
  "say": r"Find the vertex of each angle. An angle with its vertex at the center equals its arc. An angle with its vertex on the circle is half of its arc.",
  "fig": "s5",
  "prob": r"In the figure above, points $A$, $B$ and $C$ are on the circle with center $O$. The measure of angle $ACB$ is $37^\circ$. What is the measure of angle $AOB$, in degrees?",
  "sol": r"<strong>Step 1: name the angles.</strong> Angle $ACB$ has its vertex on the circle, so it is an inscribed angle. Angle $AOB$ has its vertex at the center, so it is a central angle. Both cut off arc $AB$.<br><strong>Step 2: double.</strong> The central angle is twice the inscribed angle: $2 \cdot 37 = 74$. Angle $AOB$ measures $74^\circ$.",
  "trap": r"Halving $37$. The inscribed angle is the smaller of the two, so going from the inscribed angle to the central angle doubles the measure.",
  "micro": {"q": r"$\overline{AB}$ is a diameter of a circle, and $C$ is another point on the circle. If angle $ABC$ measures $28^\circ$, the measure of angle $BAC$, in degrees, is", "accept": ["62"],
            "exp": r"Angle $ACB$ is an angle in a semicircle, so it measures $90^\circ$. The other two angles add to $90$: $90 - 28 = 62$."}},
 {"ess": False, "name": "Rule 6: A circle inscribed in a right triangle",
  "rule": r"$r = \dfrac{a + b - c}{2}$, with legs $a$ and $b$ and hypotenuse $c$",
  "say": r"Find the hypotenuse, then use the formula. The formula comes from equal tangent segments, so you can check your answer by splitting the hypotenuse into its two parts.",
  "prob": r"A circle is inscribed in a right triangle whose legs have lengths $21$ and $72$. What is the radius of the circle?",
  "sol": r"<strong>Step 1: find the hypotenuse.</strong> $\sqrt{21^2 + 72^2} = \sqrt{5625} = 75$.<br><strong>Step 2: use the formula.</strong> $r = \dfrac{21 + 72 - 75}{2} = \dfrac{18}{2} = 9$.<br><strong>Check:</strong> the two parts of the hypotenuse are $21 - 9 = 12$ and $72 - 9 = 63$, and $12 + 63 = 75$. ✓",
  "trap": r"Stopping at $18$. The sum of the legs minus the hypotenuse is the diameter of the inscribed circle. Divide by $2$ for the radius.",
  "micro": {"q": r"A circle is inscribed in a right triangle whose legs have lengths $24$ and $32$. The radius of the circle is", "accept": ["8"],
            "exp": r"The hypotenuse is $\sqrt{24^2 + 32^2} = \sqrt{1600} = 40$, and $r = \dfrac{24 + 32 - 40}{2} = 8$."}},
]
LAST_STARRED_STEP_INDEX = 3  # 0-based index of the last starred step (Rule 4)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
KQ = r" is $k\pi$. The value of $k$ is"
FLUENCY = [
 {"sec": "A. Fractions of a circle and radians", "items": [
   {"q": r"A central angle measures $90^\circ$. Its arc is what fraction of the circle?", "accept": ["1/4", "0.25", ".25"], "exp": r"$\dfrac{90}{360} = \dfrac{1}{4}$."},
   {"q": r"A central angle measures $\dfrac{\pi}{3}$ radians. Its arc is what fraction of the circle?", "accept": ["1/6", "0.166", ".166", "0.167", ".167", "0.1666", ".1666", "0.1667", ".1667"], "exp": r"A full turn is $2\pi$ radians: $\dfrac{\pi}{3} \div 2\pi = \dfrac{1}{6}$."},
   {"q": r"An arc is $\dfrac{11}{18}$ of a circle. The measure of its central angle, in degrees, is", "accept": ["220"], "exp": r"$\dfrac{11}{18} \cdot 360 = 11 \cdot 20 = 220$."},
   {"q": r"Points $A$ and $B$ are on a circle. Minor arc $AB$ measures $145^\circ$. The measure of major arc $AB$, in degrees, is", "accept": ["215"], "exp": r"The two arcs add to $360$: $360 - 145 = 215$."},
   {"q": r"A central angle measures $\dfrac{3\pi}{2}$ radians. Its arc is what fraction of the circle?", "accept": ["3/4", "0.75", ".75"], "exp": r"$\dfrac{3\pi}{2} \div 2\pi = \dfrac{3}{4}$."},
   {"mc": True, "q": r"A central angle of a circle measures $40^\circ$. Which statement is true about the arc between its sides?", "opts": [r"The arc measures $20^\circ$.", r"The arc measures $40^\circ$.", r"The arc measures $80^\circ$.", "The arc has a length of $40$."], "correct": 1, "exp": r"An arc has the same measure as its central angle. Its length depends on the radius, which is not given."},
   {"q": r"An angle measures $\dfrac{5\pi}{6}$ radians. Its measure, in degrees, is", "accept": ["150"], "exp": r"Multiply by $\dfrac{180}{\pi}$: $\dfrac{5\pi}{6} \cdot \dfrac{180}{\pi} = 150$."},
   {"q": r"An angle measures $225^\circ$. In radians, its measure is $k\pi$. The value of $k$ is", "accept": ["5/4", "1.25"], "exp": r"Multiply by $\dfrac{\pi}{180}$: $225 \cdot \dfrac{\pi}{180} = \dfrac{5\pi}{4}$, so $k = \dfrac{5}{4}$."},
 ]},
 {"sec": "B. Arc length", "items": [
   {"q": r"The radius is $6$ and the central angle is $90^\circ$. The arc length" + KQ, "accept": ["3"], "exp": r"The circumference is $12\pi$, and $\dfrac{90}{360} \cdot 12\pi = 3\pi$."},
   {"q": r"The radius is $30$ and the central angle is $48^\circ$. The arc length" + KQ, "accept": ["8"], "exp": r"The circumference is $60\pi$, and $\dfrac{48}{360} \cdot 60\pi = 8\pi$."},
   {"q": r"The radius is $5$ and the central angle is $\dfrac{2\pi}{5}$ radians. The arc length" + KQ, "accept": ["2"], "exp": r"In radians, the arc length is $r\theta$: $5 \cdot \dfrac{2\pi}{5} = 2\pi$."},
   {"q": r"The radius is $20$ and the central angle is $\dfrac{3\pi}{4}$ radians. The arc length" + KQ, "accept": ["15"], "exp": r"In radians, the arc length is $r\theta$: $20 \cdot \dfrac{3\pi}{4} = 15\pi$."},
   {"q": r"An arc of length $6\pi$ is on a circle with radius $27$. The measure of its central angle, in degrees, is", "accept": ["40"], "exp": r"The circumference is $54\pi$, so the arc is $\dfrac{6}{54} = \dfrac{1}{9}$ of the circle, and $\dfrac{360}{9} = 40$."},
   {"q": r"An arc of length $9\pi$ has a central angle of $\dfrac{3\pi}{8}$ radians. The radius of the circle is", "accept": ["24"], "exp": r"$r\theta = 9\pi$, so $r = 9\pi \div \dfrac{3\pi}{8} = 9 \cdot \dfrac{8}{3} = 24$."},
 ]},
 {"sec": "C. Sector area", "items": [
   {"q": r"The radius is $2$ and the central angle is $90^\circ$. The sector area" + KQ, "accept": ["1"], "exp": r"The area of the circle is $4\pi$, and $\dfrac{90}{360} \cdot 4\pi = \pi$."},
   {"q": r"The radius is $3$ and the central angle is $120^\circ$. The sector area" + KQ, "accept": ["3"], "exp": r"The area of the circle is $9\pi$, and $\dfrac{120}{360} \cdot 9\pi = 3\pi$."},
   {"q": r"The radius is $6$ and the central angle is $\dfrac{\pi}{2}$ radians. The sector area" + KQ, "accept": ["9"], "exp": r"In radians, the sector area is $\dfrac{1}{2} r^2\theta$: $\dfrac{1}{2} \cdot 36 \cdot \dfrac{\pi}{2} = 9\pi$."},
   {"q": r"The radius is $10$ and the central angle is $\dfrac{4\pi}{5}$ radians. The sector area" + KQ, "accept": ["40"], "exp": r"In radians, the sector area is $\dfrac{1}{2} r^2\theta$: $\dfrac{1}{2} \cdot 100 \cdot \dfrac{4\pi}{5} = 40\pi$."},
   {"q": r"A sector of a circle with radius $5$ has an area of $10\pi$. The measure of its central angle, in degrees, is", "accept": ["144"], "exp": r"The area of the circle is $25\pi$, so the sector is $\dfrac{10}{25} = \dfrac{2}{5}$ of the circle, and $\dfrac{2}{5} \cdot 360 = 144$."},
   {"q": r"A sector with a central angle of $40^\circ$ has an area of $25\pi$. The radius of the circle is", "accept": ["15"], "exp": r"The sector is $\dfrac{40}{360} = \dfrac{1}{9}$ of the circle, so the area of the circle is $9 \cdot 25\pi = 225\pi$ and the radius is $15$."},
 ]},
 {"sec": "D. Tangent lines, inscribed angles and inscribed circles", "items": [
   {"q": r"A radius is drawn to the point where a tangent line touches a circle. The measure of the angle between the radius and the tangent line, in degrees, is", "accept": ["90"], "exp": r"A radius is perpendicular to the tangent line at the point of tangency."},
   {"q": r"Two tangent segments are drawn to a circle from point $Q$. One of them has length $19$. The length of the other is", "accept": ["19"], "exp": r"Two tangent segments from the same point are equal."},
   {"q": r"Two tangent lines from point $Q$ touch a circle with center $O$ at $P$ and $R$. Angle $PQR$ measures $66^\circ$. The measure of angle $POR$, in degrees, is", "accept": ["114"], "exp": r"The two angles add to $180$: $180 - 66 = 114$."},
   {"q": r"A central angle measures $150^\circ$. An inscribed angle that cuts off the same arc has a measure, in degrees, of", "accept": ["75"], "exp": r"An inscribed angle is half of the central angle on the same arc: $\dfrac{150}{2} = 75$."},
   {"q": r"An inscribed angle measures $55^\circ$. The measure of the arc it cuts off, in degrees, is", "accept": ["110"], "exp": r"The arc is twice the inscribed angle: $2 \cdot 55 = 110$."},
   {"q": r"A circle is inscribed in a right triangle with sides of length $6$, $8$ and $10$. The radius of the circle is", "accept": ["2"], "exp": r"$r = \dfrac{6 + 8 - 10}{2} = 2$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"A circle has a circumference of $72\pi$. A central angle of the circle measures $45^\circ$. What is the length of the arc that the angle cuts off?",
  "options": [r"$9\pi$", r"$18\pi$", r"$36\pi$", r"$45\pi$"], "correct": 0,
  "sol": r"<strong>Given:</strong> the circumference and a central angle in degrees.<br><br>The arc is $\dfrac{45}{360} = \dfrac{1}{8}$ of the circle. Its length is $\dfrac{1}{8} \cdot 72\pi = 9\pi$.",
  "trap": r"Choice B uses $\dfrac{1}{4}$, the fraction for $90^\circ$. Choice C is half of the circumference. The circumference is already given, so there is no need to find the radius."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"A circle has a radius of $6$. A sector of the circle has a central angle of $100^\circ$. The area of the sector is $k\pi$. What is the value of $k$?",
  "label": "$k =$", "accept": ["10"],
  "sol": r"<strong>Given:</strong> a radius and a central angle in degrees.<br><br>The area of the circle is $36\pi$. The sector is $\dfrac{100}{360} = \dfrac{5}{18}$ of the circle, and $\dfrac{5}{18} \cdot 36\pi = 10\pi$. So $k = 10$.",
  "trap": r"Using the circumference, $12\pi$, where the question asks for an area. That gives an arc length of $\dfrac{10\pi}{3}$, which is not the area of the sector."},
 {"ess": True, "type": "mc", "diff": "Medium", "fig": "g3",
  "stem": r"In the figure above, the circle has center $O$ and a radius of $20$. The measure of angle $AOB$ is $\dfrac{7\pi}{10}$ radians. What is the length of minor arc $AB$?",
  "options": [r"$7\pi$", r"$14\pi$", r"$28\pi$", r"$140\pi$"], "correct": 1,
  "sol": r"<strong>Given:</strong> a radius and a central angle in radians.<br><br>With the angle in radians, the arc length is $r\theta$: $20 \cdot \dfrac{7\pi}{10} = 14\pi$.",
  "trap": r"Choice D is the sector area, $\dfrac{1}{2} \cdot 20^2 \cdot \dfrac{7\pi}{10} = 140\pi$. Choice C multiplies by the diameter. An arc length in radians is the radius times the angle."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"A circle has a radius of $16$. A sector of the circle has a central angle of $\dfrac{3\pi}{8}$ radians. The area of the sector is $k\pi$. What is the value of $k$?",
  "label": "$k =$", "accept": ["48"],
  "sol": r"<strong>Given:</strong> a radius and a central angle in radians.<br><br>With the angle in radians, the sector area is $\dfrac{1}{2} r^2\theta$: $\dfrac{1}{2} \cdot 256 \cdot \dfrac{3\pi}{8} = 48\pi$. So $k = 48$.",
  "trap": r"Answering $6$ or $96$. The first is the arc length, $16 \cdot \dfrac{3\pi}{8} = 6\pi$. The second leaves out the $\dfrac{1}{2}$."},
 {"ess": True, "type": "ne", "diff": "Medium", "fig": "g5",
  "stem": r"In the figure above, $\overline{QP}$ and $\overline{QR}$ are tangent to the circle with center $O$ at points $P$ and $R$. The measure of angle $PQR$ is $34^\circ$. What is the measure of angle $POR$, in degrees?",
  "label": "Degrees $=$", "accept": ["146"],
  "sol": r"<strong>Given:</strong> two tangent lines from one point.<br><br>The radii $\overline{OP}$ and $\overline{OR}$ are perpendicular to the tangent lines, so quadrilateral $OPQR$ has two right angles. The other two angles add to $180$: angle $POR$ measures $180 - 34 = 146$ degrees.",
  "trap": r"Answering $34$ or $68$. The central angle is not equal to the angle between the tangents, and it is not double that angle. The two add to $180^\circ$."},
 {"ess": True, "type": "mc", "diff": "Medium",
  "stem": r"An arc of a circle has a length of $12\pi$. The radius of the circle is $27$. What is the measure of the central angle of the arc, in degrees?",
  "options": ["$40$", "$80$", "$120$", "$160$"], "correct": 1,
  "sol": r"<strong>Given:</strong> an arc length and a radius. The angle is wanted.<br><br>The circumference is $54\pi$. The arc is $\dfrac{12}{54} = \dfrac{2}{9}$ of the circle, so the central angle is $\dfrac{2}{9} \cdot 360 = 80$ degrees.",
  "trap": r"Choice A divides by $108\pi$, which uses the diameter twice. Choice D compares the arc with $27\pi$, half of the circumference."},
 {"ess": True, "type": "ne", "diff": "Medium-hard", "fig": "g7",
  "stem": r"In the figure above, $\overline{QP}$ and $\overline{QR}$ are tangent to the circle at points $P$ and $R$, and the measure of angle $PQR$ is $30^\circ$. The radius of the circle is $24$. The length of minor arc $PR$ is $k\pi$. What is the value of $k$?",
  "label": "$k =$", "accept": ["20"],
  "sol": r"<strong>Given:</strong> two tangent lines, the angle between them and the radius.<br><br><strong>Find the central angle.</strong> The central angle of minor arc $PR$ and angle $PQR$ add to $180^\circ$, so the central angle is $150^\circ$.<br><strong>Find the arc length.</strong> The circumference is $48\pi$, and $\dfrac{150}{360} \cdot 48\pi = 20\pi$. So $k = 20$.",
  "trap": r"Using $30^\circ$ as the central angle, which gives $4\pi$. The $30^\circ$ angle has its vertex at $Q$, outside the circle. Find the angle at the center first."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"In a circle, a central angle of $\dfrac{3\pi}{5}$ radians cuts off an arc of length $6\pi$. What is the area of the sector formed by that angle?",
  "options": [r"$15\pi$", r"$30\pi$", r"$60\pi$", r"$100\pi$"], "correct": 1,
  "sol": r"<strong>Given:</strong> an arc length and its central angle in radians. The radius is not given.<br><br><strong>Find the radius.</strong> $r\theta = 6\pi$, so $r = 6\pi \div \dfrac{3\pi}{5} = 10$.<br><strong>Find the sector area.</strong> $\dfrac{1}{2} r^2\theta = \dfrac{1}{2} \cdot 100 \cdot \dfrac{3\pi}{5} = 30\pi$.",
  "trap": r"Choice D is the area of the whole circle. Choice C leaves out the $\dfrac{1}{2}$ in the sector formula."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "mc", "diff": "Medium-hard · geometry blend", "fig": "c1",
  "stem": r"In the figure above, the circle has center $O$ and a radius of $10$, and angle $AOB$ is a right angle. What is the area of the shaded region between chord $\overline{AB}$ and minor arc $AB$?",
  "options": [r"$25\pi - 100$", r"$25\pi - 50$", r"$50\pi - 50$", r"$100\pi - 50$"], "correct": 1,
  "sol": r"<strong>Given:</strong> a region that is a sector with a triangle removed.<br><br><strong>The sector.</strong> A right angle is $\dfrac{90}{360} = \dfrac{1}{4}$ of the circle, and the area of the circle is $100\pi$. The sector has area $25\pi$.<br><strong>The triangle.</strong> Triangle $AOB$ is a right triangle with two legs of length $10$: $\dfrac{1}{2} \cdot 10 \cdot 10 = 50$.<br><strong>Subtract.</strong> The shaded area is $25\pi - 50$.",
  "trap": r"Choice A subtracts $10 \cdot 10$, the area of a square, where the triangle is half of that square. Choice D starts from the whole circle."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"A sector of a circle has a radius of $9$ and a central angle of $80^\circ$. The perimeter of the sector is $18 + k\pi$. What is the value of $k$?",
  "label": "$k =$", "accept": ["4"],
  "sol": r"<strong>Given:</strong> a sector. Its perimeter is two radii and one arc.<br><br><strong>The two radii.</strong> $9 + 9 = 18$.<br><strong>The arc.</strong> The circumference is $18\pi$, and $\dfrac{80}{360} = \dfrac{2}{9}$, so the arc length is $\dfrac{2}{9} \cdot 18\pi = 4\pi$.<br>The perimeter is $18 + 4\pi$, so $k = 4$.",
  "trap": r"Answering $18$, the area of the sector divided by $\pi$: $\dfrac{2}{9} \cdot 81\pi = 18\pi$. A perimeter is made of lengths, so it uses the arc length."},
 {"ess": True, "type": "ne", "diff": "Hard", "fig": "c3",
  "stem": r"In the figure above, $\overline{QP}$ and $\overline{QR}$ are tangent to the circle with center $O$ at points $P$ and $R$. If $OP = 28$ and $OQ = 53$, what is the area of quadrilateral $OPQR$?",
  "label": "Area $=$", "accept": ["1260"],
  "sol": r"<strong>Given:</strong> two tangent segments, a radius and the distance from the center to $Q$.<br><br><strong>Mark the right angle.</strong> Angle $OPQ$ is a right angle, so $\overline{OQ}$ is the hypotenuse of triangle $OPQ$.<br><strong>Find $QP$.</strong> $QP = \sqrt{53^2 - 28^2} = \sqrt{2025} = 45$.<br><strong>Find one triangle.</strong> The area of triangle $OPQ$ is $\dfrac{1}{2} \cdot 28 \cdot 45 = 630$.<br><strong>Double it.</strong> Triangle $ORQ$ has the same three side lengths, so the quadrilateral has area $2 \cdot 630 = 1260$.",
  "trap": r"Answering $630$. That is one of the two right triangles. The quadrilateral is made of both."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"Points $A$, $B$ and $C$ are on a circle with a radius of $10$. Inscribed angle $ACB$ measures $54^\circ$. The length of the arc from $A$ to $B$ that the angle cuts off is $k\pi$. What is the value of $k$?",
  "label": "$k =$", "accept": ["6"],
  "sol": r"<strong>Given:</strong> an inscribed angle and a radius. An arc length is wanted.<br><br><strong>Find the arc measure.</strong> The arc is twice the inscribed angle: $2 \cdot 54 = 108$ degrees.<br><strong>Find the arc length.</strong> The circumference is $20\pi$, and $\dfrac{108}{360} = \dfrac{3}{10}$, so the arc length is $\dfrac{3}{10} \cdot 20\pi = 6\pi$. So $k = 6$.",
  "trap": r"Answering $3$. That uses $54^\circ$ as the central angle. The vertex of the angle is on the circle, so the arc is double the angle."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"A circle is inscribed in a right triangle whose legs have lengths $14$ and $48$. The area of the circle is $k\pi$. What is the value of $k$?",
  "label": "$k =$", "accept": ["36"],
  "sol": r"<strong>Given:</strong> the legs of a right triangle and its inscribed circle.<br><br><strong>Find the hypotenuse.</strong> $\sqrt{14^2 + 48^2} = \sqrt{2500} = 50$.<br><strong>Find the radius.</strong> $r = \dfrac{14 + 48 - 50}{2} = 6$.<br><strong>Find the area.</strong> $\pi \cdot 6^2 = 36\pi$, so $k = 36$.",
  "trap": r"Answering $6$ or $12$. The first is the radius, and the second is the diameter. The question asks for the area of the circle."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"q": r"A circle has a radius of $15$. What is the length of an arc with a central angle of $120^\circ$?", "opts": [r"$5\pi$", r"$10\pi$", r"$15\pi$", r"$75\pi$"], "correct": 1,
  "exp": r"The circumference is $30\pi$, and $\dfrac{120}{360} \cdot 30\pi = 10\pi$. Choice D is the area of the sector."},
 {"q": r"A circle has a radius of $6$. What is the area of a sector with a central angle of $\dfrac{\pi}{3}$ radians?", "opts": [r"$2\pi$", r"$6\pi$", r"$12\pi$", r"$36\pi$"], "correct": 1,
  "exp": r"In radians the sector area is $\dfrac{1}{2} r^2\theta$: $\dfrac{1}{2} \cdot 36 \cdot \dfrac{\pi}{3} = 6\pi$. Choice A is the arc length."},
 {"q": r"Two tangent lines from point $Q$ touch a circle with center $O$ at points $P$ and $R$. If angle $PQR$ measures $58^\circ$, what is the measure of angle $POR$?", "opts": [r"$29^\circ$", r"$58^\circ$", r"$116^\circ$", r"$122^\circ$"], "correct": 3,
  "exp": r"The radii meet the tangent lines at right angles, so the angles at $O$ and $Q$ add to $180^\circ$: $180 - 58 = 122$."},
]

# ---------------------------------------------------------------- PAGE COPY (placed by build())
TAB2_IDEA = r'The main idea behind these rules is simple: <strong>a central angle, its arc and its sector are the same fraction of the circle.</strong> Find that fraction from whichever one the question gives you, then apply it to the circumference or to the area. Tangent lines and inscribed angles add two facts about angles that help you find the central angle.'
TOOLBAR = 'There is no time limit here. You can enter fractions as 7/3 or 2.333; both are accepted. Sections A to C use the starred rules, and section A ends with two conversions between degrees and radians. Section D starts with tangent lines and ends with the two unstarred rules. Once you feel comfortable, try responding without pausing for long.'
GAUNTLET_INTRO = r'Eight SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). They move from easier questions through medium to medium-hard at the end, and three include a figure. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. Before you compute, identify the question type: an arc length, a sector area, or an angle to find first. Then check whether the angle is in degrees or radians. Sketch a figure if none is provided. Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it. For these questions it works mostly as a calculator. When the choices contain $\pi$, leaving $\pi$ in your work is usually quicker than a decimal.'
CHALLENGE_INTRO = r'These five questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. Each one combines two ideas: a sector with a triangle removed, a perimeter made of radii and an arc, tangent segments that form two right triangles, an inscribed angle that leads to an arc length, a circle inside a right triangle. Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the ones marked <em>extra</em> lean on the unstarred rules. One is tagged <em>geometry blend</em>: it also uses the area of a triangle, so treat it as stretch practice.'
TAKEAWAY_PROMPT = r'Write one sentence you can use the next time an arc or a sector shows up. Make it an if-then. (Shape: “When a question gives a central angle in radians, I ______ before I compute.”)'

# ---------------------------------------------------------------- FIGURES (specs in Python, drawn by geoSVG)
def pt(x, y): return [round(x, 3), round(y, 3)]
def pol(p, deg, r=1.0): return pt(p[0] + r * math.cos(math.radians(deg)), p[1] + r * math.sin(math.radians(deg)))
def mid(a, b, f=0.5): return pt(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
def cen(*ps): return pt(sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps))
def seg(a, b, cls=None):
    o = {'a': a, 'b': b}
    if cls: o['cls'] = cls
    return o
def ang(at, d1, d2, t=None, **k):
    """Angle at `at` between the directions d1 and d2 (degrees, counterclockwise from east)."""
    o = {'at': at, 'a': pol(at, d1), 'b': pol(at, d2)}
    if t: o['t'] = t
    o.update(k)
    return o
def ang3(at, a, b, t=None, **k):
    """Angle at `at` between the rays toward points a and b."""
    o = {'at': at, 'a': a, 'b': b}
    if t: o['t'] = t
    o.update(k)
    return o
def side(a, b, t, off=13, **k):
    """A label beside the middle of segment a-b; off > 0 is to the left of a->b."""
    o = {'a': a, 'b': b, 't': t, 'off': off}
    o.update(k)
    return o
def lab(p, t, deg=None, away=None, **k):
    """A letter beside point p, in direction deg (degrees) or pushed away from the point `away`; d= sets the distance in px."""
    o = {'p': p, 't': t}
    if away is not None: o['away'] = away
    else: o['dir'] = deg
    o.update(k)
    return o
def txt(at, t, **k):
    o = {'at': at, 't': t}
    o.update(k)
    return o

R3 = math.sqrt(3)
R2 = math.sqrt(2)
FIGS = {}


def turn(p, deg=0, flip=False):
    """Rotate the point p by deg degrees about the origin, after an optional mirror in the y-axis."""
    x, y = (-p[0] if flip else p[0]), p[1]
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return pt(x * c - y * s, x * s + y * c)


def bbox(points, m=1.0, mx=None, my=None):
    mx = m if mx is None else mx
    my = m if my is None else my
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    return [round(min(xs) - mx, 3), round(min(ys) - my, 3), round(max(xs) + mx, 3), round(max(ys) + my, 3)]


def oside(a, b, t, G, off=13, **k):
    """A label beside segment a-b, on the side away from the point G (usually the centroid)."""
    cross = (b[0] - a[0]) * (G[1] - a[1]) - (b[1] - a[1]) * (G[0] - a[0])
    return side(a, b, t, -off if cross > 0 else off, **k)


def sized(box, scale=38, pad=14, **k):
    """A figure sized to its box, at `scale` px per unit."""
    o = dict(box=box, w=int(round((box[2] - box[0]) * scale + 2 * pad)), h=int(round((box[3] - box[1]) * scale + 2 * pad)), pad=pad)
    o.update(k)
    return o


def wedge(c, r, a1, a2, cls=None):
    """The part of a circle from direction a1 to direction a2 (degrees, counterclockwise): a sector, a segment or an arc, by the key it is listed under."""
    o = {'c': c, 'r': r, 'a1': a1, 'a2': a2}
    if cls: o['cls'] = cls
    return o


def tangent_fig(q_deg, alt, R=1.7, radii=True, show_q=None, show_o=None, oq=False, o_name=True, scale=36, ext=0.8):
    """Two tangent segments from Q to a circle with center O, meeting at q_deg degrees; P is the upper point of tangency and R the lower."""
    h = q_deg / 2.0; d = R / math.sin(math.radians(h))
    O, Q = pt(0, 0), pt(d, 0); P, T = pol(O, 90 - h, R), pol(O, -(90 - h), R)
    P2, T2 = pol(P, 180 - h, ext), pol(T, 180 + h, ext)            # each tangent line runs a little past its point of tangency
    f = sized([-R - 0.75, -R - 0.75, d + 0.75, R + 0.75], scale=scale, alt=alt, circles=[dict(c=O, r=R)],
              segs=[seg(Q, P2), seg(Q, T2)], dots=[P, T], arcs=[], rights=[],
              pts=[lab(P, 'P', 90 - h + 12, d=15), lab(T, 'R', -(90 - h) - 12, d=15), lab(Q, 'Q', 0)])
    if radii:
        f['segs'] += [seg(O, P), seg(O, T)]; f['rights'] += [dict(at=P, a=O, b=Q, s=8), dict(at=T, a=O, b=Q, s=8)]
    if oq: f['segs'].append(seg(O, Q, 'dash'))
    if radii or o_name: f['dots'].append(O)
    if o_name: f['pts'].append(lab(O, 'O', 180))
    if show_q: f['arcs'].append(ang3(Q, P, T, show_q, r=30, lr=50))
    if show_o: f['arcs'].append(ang3(O, P, T, show_o, r=14, lr=34))
    return f


RC = 2.2; O = pt(0, 0)
# --- Rule 1: a central angle of 70 degrees and its arc
A, B = pol(O, 20, RC), pol(O, 90, RC)
FIGS['r_arc'] = sized([-2.9, -2.8, 3.1, 2.9], alt='a circle with center O; radii OA and OB make a central angle of 70 degrees, and the arc from A to B between them is drawn thicker',
    circles=[dict(c=O, r=RC)], carcs=[wedge(O, RC, 20, 90)], segs=[seg(O, A), seg(O, B)], dots=[O],
    arcs=[ang3(O, A, B, '70°', r=22, lr=42)],
    pts=[lab(O, 'O', 235), lab(A, 'A', 20), lab(B, 'B', 90)])

# --- Rule 3: a sector with radius 8 and a central angle of 135 degrees
A, B = pol(O, 15, RC), pol(O, 150, RC)
FIGS['r_sector'] = sized([-2.9, -2.8, 3.1, 2.9], alt='a circle with center O and radius 8; the sector between radii OA and OB, with a central angle of 135 degrees, is shaded',
    sectors=[wedge(O, RC, 15, 150)], circles=[dict(c=O, r=RC)], segs=[seg(O, A), seg(O, B)], dots=[O],
    arcs=[ang3(O, A, B, '135°', r=18, lr=38)], sides=[side(O, A, '8', -12)],
    pts=[lab(O, 'O', 262), lab(A, 'A', 15), lab(B, 'B', 150)])

# --- Rule 4: two tangents that meet at 40 degrees
FIGS['r_tan'] = tangent_fig(40, 'a circle with center O; two tangent segments from point Q touch the circle at P and R; the radii OP and OR meet the tangent segments at right angles; the angle at Q is 40 degrees and the angle at O is 140 degrees',
                            show_q='40°', show_o='140°')

# --- Rule 5: a central angle of 124 degrees and an inscribed angle of 62 degrees on the same arc
A, B, C = pol(O, 208, RC), pol(O, 332, RC), pol(O, 90, RC)
FIGS['r_ins'] = sized([-2.9, -2.9, 2.9, 2.9], alt='a circle with center O; points A, B and C are on the circle; the central angle AOB is 124 degrees and the inscribed angle ACB, which cuts off the same arc AB, is 62 degrees',
    circles=[dict(c=O, r=RC)], segs=[seg(O, A), seg(O, B), seg(C, A), seg(C, B)], dots=[O],
    arcs=[ang3(O, A, B, '124°', r=14, lr=30), ang3(C, A, B, '62°', r=26, lr=44)],
    pts=[lab(O, 'O', 90, d=11), lab(A, 'A', 208), lab(B, 'B', 332), lab(C, 'C', 90)])

# --- Rule 6: a circle inscribed in a right triangle (legs 12 and 16, drawn to scale at 0.3 units for each 1)
U = 0.3; Bv, Cv, Av = pt(0, 0), pt(16 * U, 0), pt(0, 12 * U); I = pt(4 * U, 4 * U)
FIGS['r_inc'] = sized([-0.9, -0.9, 5.6, 4.3], alt='a right triangle with legs a and b and hypotenuse c; a circle inside it touches all three sides; dashed radii of length r go from the center of the circle to the two legs',
    circles=[dict(c=I, r=4 * U)], segs=[seg(Bv, Cv), seg(Bv, Av), seg(Av, Cv), seg(I, pt(4 * U, 0), 'dash'), seg(I, pt(0, 4 * U), 'dash')], dots=[I],
    rights=[dict(at=Bv, a=Cv, b=Av, s=7)],
    sides=[side(Bv, Cv, 'a', -13), side(Bv, Av, 'b', 13), side(Av, Cv, 'c', 13), side(I, pt(4 * U, 0), 'r', 9), side(I, pt(0, 4 * U), 'r', 9)])

# --- Step 3: a shaded sector of 160 degrees, radius 9
A, B = pol(O, 10, RC), pol(O, 170, RC)
FIGS['s3'] = sized([-2.9, -2.8, 3.1, 2.9], alt='a circle with center O; the sector between radii OA and OB is shaded; the angle AOB is 160 degrees and the radius OA is 9',
    sectors=[wedge(O, RC, 10, 170)], circles=[dict(c=O, r=RC)], segs=[seg(O, A), seg(O, B)], dots=[O],
    arcs=[ang3(O, A, B, '160°', r=16, lr=34)], sides=[side(O, A, '9', -12)],
    pts=[lab(O, 'O', 270), lab(A, 'A', 10), lab(B, 'B', 170)])

# --- Step 4: two tangents, central angle 128 degrees
FIGS['s4'] = tangent_fig(52, 'a circle with center O; segments QP and QR are tangent to the circle at P and R; radii OP and OR are drawn, and the angle POR is 128 degrees', show_o='128°')

# --- Step 5: an inscribed angle of 37 degrees
A, B, C = pol(O, 223, RC), pol(O, 297, RC), pol(O, 82, RC)
FIGS['s5'] = sized([-2.9, -2.9, 2.9, 2.9], alt='a circle with center O; points A, B and C are on the circle; chords CA and CB and radii OA and OB are drawn; the angle ACB is 37 degrees',
    circles=[dict(c=O, r=RC)], segs=[seg(O, A), seg(O, B), seg(C, A), seg(C, B)], dots=[O],
    arcs=[ang3(C, A, B, '37°', r=34, lr=52)],
    pts=[lab(O, 'O', 90, d=11), lab(A, 'A', 223), lab(B, 'B', 297), lab(C, 'C', 82)])

# --- Practice 3: a central angle of 7 pi / 10 radians (126 degrees)
A, B = pol(O, 150, RC), pol(O, 24, RC)
FIGS['g3'] = sized([-2.9, -2.8, 3.1, 2.9], alt='a circle with center O and radii OA and OB; the angle AOB is wider than a right angle',
    circles=[dict(c=O, r=RC)], segs=[seg(O, A), seg(O, B)], dots=[O],
    pts=[lab(O, 'O', 270), lab(A, 'A', 150), lab(B, 'B', 24)])

# --- Practice 5 and 7: two tangents that meet at 34 degrees and at 30 degrees
FIGS['g5'] = tangent_fig(34, 'a circle with center O; segments QP and QR are tangent to the circle at P and R; radii OP and OR are drawn, and the angle PQR is 34 degrees', show_q='34°')
FIGS['g7'] = tangent_fig(30, 'a circle and a point Q outside it; segments QP and QR are tangent to the circle at P and R, and the angle PQR is 30 degrees', show_q='30°', radii=False, o_name=False)

# --- Challenge 1: the region between a chord and its arc, for a right central angle
A, B = pol(O, 135, RC), pol(O, 45, RC)
FIGS['c1'] = sized([-2.9, -2.8, 2.9, 2.9], alt='a circle with center O; radii OA and OB meet at a right angle; chord AB is drawn, and the region between chord AB and the minor arc AB is shaded; the radius OB is 10',
    csegs=[wedge(O, RC, 45, 135)], circles=[dict(c=O, r=RC)], segs=[seg(O, A), seg(O, B), seg(A, B)], dots=[O],
    rights=[dict(at=O, a=A, b=B, s=8)], sides=[side(O, B, '10', -12)],
    pts=[lab(O, 'O', 270), lab(A, 'A', 135), lab(B, 'B', 45)])

# --- Challenge 3: tangents with OP = 28 and OQ = 53 (drawn to scale)
FIGS['c3'] = tangent_fig(2 * math.degrees(math.asin(28 / 53.0)), 'a circle with center O; segments QP and QR are tangent to the circle at P and R; radii OP and OR are drawn, and a dashed segment joins O and Q', oq=True)

GEO_JS = r'''
/* Geometry figures: no axes, equal scale. Points are [x, y] with y up; `box` is [xmin, ymin, xmax, ymax]. */
function geoSVG(o) {
    var w = o.w || 300, h = o.h || 200, pad = o.pad == null ? 22 : o.pad, B = o.box, noteH = o.note ? 22 : 0;
    var sc = Math.min((w - 2 * pad) / (B[2] - B[0]), (h - noteH - 2 * pad) / (B[3] - B[1]));
    var ox = (w - sc * (B[2] - B[0])) / 2, oy = (h - noteH - sc * (B[3] - B[1])) / 2;
    function X(x) { return ox + (x - B[0]) * sc; }
    function Y(y) { return h - noteH - oy - (y - B[1]) * sc; }
    function P(p) { return X(p[0]).toFixed(1) + ',' + Y(p[1]).toFixed(1); }
    function U(a, b) { var dx = b[0] - a[0], dy = b[1] - a[1], L = Math.sqrt(dx * dx + dy * dy) || 1; return [dx / L, dy / L]; }
    function T(x, y, t, c, anc) {
        var k = c || (/[A-Za-zℓ]/.test(t) ? 'g it' : 'g');
        return '<text class="' + k + '" text-anchor="' + (anc || 'middle') + '" x="' + x.toFixed(1) + '" y="' + (y + 5).toFixed(1) + '">' + t + '</text>';
    }
    var s = '<svg class="fig" viewBox="0 0 ' + w + ' ' + h + '" width="' + w + '" height="' + h + '" role="img" aria-label="' + (o.alt || 'geometry figure') + '">';
    (o.semis || []).forEach(function(m) {       // a semicircle on diameter a-b, on the left of a->b
        var r = Math.sqrt(Math.pow(X(m.b[0]) - X(m.a[0]), 2) + Math.pow(Y(m.b[1]) - Y(m.a[1]), 2)) / 2;
        s += '<path class="' + (m.cls || 'tile') + '" d="M' + P(m.a) + ' A' + r.toFixed(1) + ',' + r.toFixed(1) + ' 0 0 1 ' + P(m.b) + ' Z"/>';
    });
    function wedgeD(k, mode) {                  // the arc from direction k.a1 to k.a2 (degrees, counterclockwise); mode 2 adds the center (a sector), mode 1 closes with the chord
        var t1 = k.a1 * Math.PI / 180, t2 = k.a2 * Math.PI / 180, R = k.r * sc, cx = X(k.c[0]), cy = Y(k.c[1]);
        var d = 'M' + (cx + R * Math.cos(t1)).toFixed(1) + ',' + (cy - R * Math.sin(t1)).toFixed(1) + ' A' + R.toFixed(1) + ',' + R.toFixed(1) + ' 0 ' + (k.a2 - k.a1 > 180 ? 1 : 0) + ' 0 ' + (cx + R * Math.cos(t2)).toFixed(1) + ',' + (cy - R * Math.sin(t2)).toFixed(1);
        return mode === 2 ? d + ' L' + cx.toFixed(1) + ',' + cy.toFixed(1) + ' Z' : (mode === 1 ? d + ' Z' : d);
    }
    (o.sectors || []).forEach(function(k) { s += '<path class="' + (k.cls || 'shade') + '" d="' + wedgeD(k, 2) + '"/>'; });
    (o.csegs || []).forEach(function(k) { s += '<path class="' + (k.cls || 'shade') + '" d="' + wedgeD(k, 1) + '"/>'; });
    (o.polys || []).forEach(function(pl) { s += '<polygon class="' + (pl.cls || 'shade') + '" points="' + pl.pts.map(P).join(' ') + '"/>'; });
    (o.circles || []).forEach(function(c) { s += '<circle class="circ" cx="' + X(c.c[0]).toFixed(1) + '" cy="' + Y(c.c[1]).toFixed(1) + '" r="' + (c.r * sc).toFixed(1) + '"/>'; });
    (o.carcs || []).forEach(function(k) { s += '<path class="' + (k.cls || 'arc2') + '" d="' + wedgeD(k, 0) + '"/>'; });
    (o.segs || []).forEach(function(g) { s += '<line class="' + (g.cls || 'ln') + '" x1="' + X(g.a[0]).toFixed(1) + '" y1="' + Y(g.a[1]).toFixed(1) + '" x2="' + X(g.b[0]).toFixed(1) + '" y2="' + Y(g.b[1]).toFixed(1) + '"/>'; });
    (o.rights || []).forEach(function(q) {      // right-angle mark at q.at, opening toward the points q.a and q.b
        var k = q.s || 9, u = U(q.at, q.a), v = U(q.at, q.b), px = X(q.at[0]), py = Y(q.at[1]);
        s += '<path class="sq" d="M' + (px + u[0] * k).toFixed(1) + ',' + (py - u[1] * k).toFixed(1) + ' L' + (px + (u[0] + v[0]) * k).toFixed(1) + ',' + (py - (u[1] + v[1]) * k).toFixed(1) + ' L' + (px + v[0] * k).toFixed(1) + ',' + (py - v[1] * k).toFixed(1) + '"/>';
    });
    (o.arcs || []).forEach(function(c) {        // the angle at c.at between the rays toward c.a and c.b: an arc (r > 0) and a label on the bisector
        var a1 = Math.atan2(c.a[1] - c.at[1], c.a[0] - c.at[0]), a2 = Math.atan2(c.b[1] - c.at[1], c.b[0] - c.at[0]);
        var d = a2 - a1; while (d > Math.PI) d -= 2 * Math.PI; while (d <= -Math.PI) d += 2 * Math.PI;
        var px = X(c.at[0]), py = Y(c.at[1]), r = c.r == null ? 15 : c.r, am = a1 + d / 2;
        if (r > 0) s += '<path class="arc" d="M' + (px + r * Math.cos(a1)).toFixed(1) + ',' + (py - r * Math.sin(a1)).toFixed(1) + ' A' + r + ',' + r + ' 0 0 ' + (d > 0 ? 0 : 1) + ' ' + (px + r * Math.cos(a2)).toFixed(1) + ',' + (py - r * Math.sin(a2)).toFixed(1) + '"/>';
        if (c.t) { var lr = c.lr == null ? r + 14 : c.lr; s += T(px + lr * Math.cos(am) + (c.dx || 0), py - lr * Math.sin(am) + (c.dy || 0), c.t, c.cls); }
    });
    (o.ticks || []).forEach(function(k) {       // n short marks across the middle of segment a-b (equal lengths)
        var u = U(k.a, k.b), mx = (X(k.a[0]) + X(k.b[0])) / 2, my = (Y(k.a[1]) + Y(k.b[1])) / 2, n = k.n || 1;
        for (var i = 0; i < n; i++) {
            var off = (i - (n - 1) / 2) * 4, cx = mx + u[0] * off, cy = my - u[1] * off;
            s += '<line class="tick" x1="' + (cx - u[1] * 5).toFixed(1) + '" y1="' + (cy - u[0] * 5).toFixed(1) + '" x2="' + (cx + u[1] * 5).toFixed(1) + '" y2="' + (cy + u[0] * 5).toFixed(1) + '"/>';
        }
    });
    (o.sides || []).forEach(function(l) {       // a label beside segment a-b; off > 0 puts it on the left of a->b
        var u = U(l.a, l.b), off = l.off == null ? 13 : l.off, f = l.f == null ? 0.5 : l.f;
        s += T(X(l.a[0] + (l.b[0] - l.a[0]) * f) - u[1] * off + (l.dx || 0), Y(l.a[1] + (l.b[1] - l.a[1]) * f) - u[0] * off + (l.dy || 0), l.t, l.cls);
    });
    (o.dots || []).forEach(function(p) { s += '<circle class="pt" cx="' + X(p[0]).toFixed(1) + '" cy="' + Y(p[1]).toFixed(1) + '" r="3"/>'; });
    (o.pts || []).forEach(function(p) {         // a letter beside the point p.p: in direction p.dir (degrees), or pushed away from the point p.away
        var u = p.away ? U(p.away, p.p) : [Math.cos((p.dir || 0) * Math.PI / 180), Math.sin((p.dir || 0) * Math.PI / 180)], d = p.d == null ? 13 : p.d;
        s += T(X(p.p[0]) + u[0] * d + (p.dx || 0), Y(p.p[1]) - u[1] * d + (p.dy || 0), p.t, p.cls);
    });
    (o.texts || []).forEach(function(t) { s += T(X(t.at[0]) + (t.dx || 0), Y(t.at[1]) + (t.dy || 0), t.t, t.cls, t.anc); });
    if (o.note) s += '<text class="note" text-anchor="middle" x="' + (w / 2) + '" y="' + (h - 8) + '">' + o.note + '</text>';
    return s + '</svg>';
}
function fig(name) { var f = FIGS[name]; return f ? (f.box ? geoSVG(f) : graphSVG(f)) : ''; }'''

FIGS_JS = 'var FIGS = {\n' + ',\n'.join('    ' + json.dumps(k) + ': ' + json.dumps(v, ensure_ascii=False, separators=(',', ':')) for k, v in FIGS.items()) + '\n};' + GEO_JS

# geometry classes on top of the shell's figure styles; the fig-row rules match sheet 3
FIG_RULES = [
    ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }",
    ".fig text.g { font-size: 15px; }",
    ".fig .thin { stroke: #21442B; stroke-width: 1.3; fill: none; }",
    ".fig .arc { stroke: #BC6C26; stroke-width: 1.4; fill: none; }",
    ".fig .tick { stroke: #21442B; stroke-width: 1.5; }",
    ".fig .circ { fill: none; stroke: #21442B; stroke-width: 2; }",
    ".fig .arc2 { fill: none; stroke: #BC6C26; stroke-width: 4; stroke-linecap: round; }",
    ".fig .shade2 { fill: rgba(57,134,78,0.16); stroke: none; }",
    ".fig .tile { fill: rgba(221,162,94,0.12); stroke: #21442B; stroke-width: 1.4; }",
    ".fig text.note { font-family: 'Inter', sans-serif; font-size: 11.5px; font-style: normal; fill: #5A5A5A; }",
]
FIG_CSS = '\n'.join(FIG_RULES) + r'''
.fig-row { display: flex; flex-wrap: wrap; gap: 6px 18px; align-items: flex-start; justify-content: center; margin: 4px 0 10px; }
.fig-row .fig { margin: 4px 0; }
.ref-page .fig-row { margin-left: 24px; }
@media (max-width: 768px) { .ref-page .fig-row { margin-left: 0; } }'''
# the same figure styles, on one line, for the downloaded results report (which has its own style block)
REPORT_FIG_CSS = (".fig{display:block;margin:4px 0 10px;max-width:100%;height:auto}.fig .ln{stroke:#21442B;stroke-width:2;fill:none}"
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
# A stacked fraction is as tall as its line, so two of them on neighbouring lines would touch. A small top margin keeps them apart.
SPACING_CSS = 'mjx-container[jax="SVG"] > svg { margin-top: 4px; }'
N_FIGS = len(FIGS)


def build(out=OUT):
    html = series_links.strip(open(SRC, encoding='utf-8').read())          # the shell carries its own links between sheets; start from the bare shell
    html = re.sub(r'\s*<p style="font-size:14px; margin-top:10px;">Ready for the next topic\?.*?</p>', '', html, flags=re.S)

    # --- header / titles / footer
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Arcs, Sectors and Angles</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Arcs, Sectors and Angles</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; ARCS, SECTORS AND ANGLES')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Arcs, Sectors and Angles')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Circle Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Arc, sector and angle rules</h2>')

    # --- tab 1 body
    start = html.index('<div class="ref-page">') + len('<div class="ref-page">')
    end = html.index('</div>\n    </div>\n\n    <!-- ============ TAB 2')
    html = html[:start] + nw(RULES).rstrip('\n') + '\n' + html[end:]

    # --- tab 2 intro card
    html = replace_once(html,
        '<p>Everything on the rules tab runs on one idea: <strong>a line is a starting value plus a constant rate.</strong> The intercept is where you start, the slope is how fast you move, and every SAT question about lines is asking you to find one of those two numbers, or to compare them across two lines.</p>',
        '<p>' + nw(TAB2_IDEA) + '</p>')
    html = replace_once(html,
        "The walkthrough below takes the rules one at a time, each with a worked example, the trap it pairs with, and a quick check. The starred steps are the essentials. Reading a rule isn't knowing it; the check is the point.",
        "The walkthrough covers each rule with a worked example, a common mistake to watch for, and a short check for understanding. Start with the starred rules, and try each problem on paper before you reveal the solution.")

    # --- tab 3 toolbar
    html = replace_once(html, 'Untimed. Fractions can be entered as 7/3 or 2.333; both count. Negative slopes need the minus sign.', TOOLBAR)

    # --- tab 4 and tab 5 intro cards (whole paragraphs)
    html = sub1(html, r'(<div id="tab-gauntlet".*?<div class="card">\s*<p>)(.*?)(</p>)', lambda m: m.group(1) + nw(GAUNTLET_INTRO) + m.group(3), flags=re.S)
    html = sub1(html, r'(<div id="tab-challenge".*?<div class="card">\s*<p>)(.*?)(</p>)', lambda m: m.group(1) + nw(CHALLENGE_INTRO) + m.group(3), flags=re.S)

    # --- tab 6: takeaway prompt and the extra-reps card
    html = replace_once(html,
        'One sentence you will say to yourself the next time a line shows up. Make it an if-then. (Shape: “When a system question says no solution, I ______ before I touch the constants.”)',
        nw(TAKEAWAY_PROMPT))
    html = sub1(html,
        r'<p style="font-size:14px; margin-top:10px;">For skill-by-skill reps.*?</p>\s*<p style="font-size:14px; margin-top:10px;">For the calculator side.*?</p>',
        '<p style="font-size:14px; margin-top:10px;">For the equation of a circle in the $xy$-plane, see <a href="' + CIRC_URL + '" ' + A_STYLE + '>Circle Equations &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For more on radians, and for sine and cosine on the unit circle, see <a href="' + TRIG_URL + '" ' + A_STYLE + '>Trigonometry &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For calculator practice, see <a href="' + DESMOS1_URL + '" ' + A_STYLE + '>SAT Desmos 1: Core Moves &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">Ready for the next topic? Continue the series with <a href="' + NEXT_URL + '" ' + A_STYLE + '>' + NEXT_TITLE + ' &#8594;</a></p>',
        flags=re.S)

    # --- data arrays
    for name, data in [('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)]:
        html = sub1(html, r'var ' + name + r' = \[.*?\];\n', js_data(name, data), flags=re.S)

    # --- figures: FIGS, the geometry renderer and fig(); the shell's graphSVG stays for any coordinate figure
    start = html.index('var FIGS = {')
    tail = "function fig(name) { return FIGS[name] ? graphSVG(FIGS[name]) : ''; }"
    end = html.index(tail) + len(tail)
    html = html[:start] + FIGS_JS + html[end:]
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
    html = html.replace('sat-linear-sheet:rule', 'sat-arcs-sectors-sheet:rule')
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
TAG_SOURCE = 'sat-math-arcs-sectors-and-angles'
TAG_TITLE = 'SAT Math 15: Arcs, Sectors and Angles'
TAG_DIFFICULTY = {
    'medium': 'Q2 Q3 Q4 Q5 Q6 F2 F5 F12 F13 F14 F18 F19 F20 F23 F26 X2 X3',
}
_MIX = 'concept.perimeter-area-volume-mixed'
_LEFT = 'formula.left-out-factor'
TAGS = {
    'Q1': 'arc-fraction-of-circle',
    'Q2': 'arc-length-radians',
    'Q3': 'sector-area',
    'Q4': 'tangent-perpendicular-radius',
    'Q5': 'inscribed-angle',
    'Q6': 'incircle-right-triangle',
    'F1': 'arc-fraction-of-circle',
    'F2': 'arc-fraction-of-circle',
    'F3': 'arc-fraction-of-circle',
    'F4': 'central-angle-arc-measure',
    'F5': 'arc-fraction-of-circle',
    'F6': ('central-angle-arc-measure', {'A': ('formula', 'Halved the angle, as for an inscribed angle.'),
            'C': ('formula', 'Doubled the angle.'),
            'D': ('concept.arc-measure-for-length', 'Took the arc\'s measure as its length. The length needs the radius.')}),
    'F7': 'radian-degree-convert',
    'F8': 'radian-degree-convert',
    'F9': 'arc-length-degrees',
    'F10': 'arc-length-degrees',
    'F11': 'arc-length-radians',
    'F12': 'arc-length-radians',
    'F13': 'sector-work-backward',
    'F14': 'sector-work-backward',
    'F15': 'sector-area',
    'F16': 'sector-area',
    'F17': 'sector-area',
    'F18': 'sector-area',
    'F19': 'sector-work-backward',
    'F20': 'sector-work-backward',
    'F21': 'tangent-perpendicular-radius',
    'F22': 'two-tangents-from-point',
    'F23': 'two-tangents-from-point',
    'F24': 'inscribed-angle',
    'F25': 'inscribed-angle',
    'F26': 'incircle-right-triangle',
    'P1': ('arc-length-degrees', {'B': ('formula', 'Used 1/4, the fraction for 90°.'),
            'C': ('formula', 'Used 1/2 of the circumference.'),
            'D': ('concept.arc-measure-for-length', 'Took the 45° measure as the length, 45π.')}),
    'P2': 'sector-area',
    'P3': ('arc-length-radians', {'A': ('formula', 'Put in the 1/2 from the sector formula.'),
            'C': ('formula.diameter-for-radius', 'Multiplied the angle by the diameter.'),
            'D': (_MIX, 'Gave the sector area.')}),
    'P4': 'sector-area',
    'P5': 'two-tangents-from-point',
    'P6': ('sector-work-backward', {'A': ('formula.diameter-for-radius', 'Divided by 108π, which uses the diameter twice.'),
            'C': ('unclassified', 'No common path to 120 found.'),
            'D': ('formula', 'Compared the arc with 27π, half of the circumference.')}),
    'P7': 'two-tangents-from-point',
    'P8': ('sector-area', {'A': ('unclassified', 'No common path to 15π found.'),
            'C': (_LEFT, 'Left out the 1/2 in the sector formula.'),
            'D': ('misread.other-quantity', 'Gave the area of the whole circle.')}),
    'C1': ('composite-area-add-subtract', {'A': (_LEFT, 'Subtracted the square, 10 x 10, where the triangle is half of it.'),
            'C': ('formula', 'Used half of the circle, not a quarter.'),
            'D': ('misread.other-quantity', 'Started from the whole circle, not the quarter.')}),
    'C2': 'arc-length-degrees',
    'C3': 'tangent-perpendicular-radius',
    'C4': 'inscribed-angle',
    'C5': 'incircle-right-triangle',
    'X1': ('arc-length-degrees', {'A': ('formula', 'Used πr, half of the circumference.'),
            'C': ('unclassified', 'No common path to 15π found.'),
            'D': (_MIX, 'Gave the area of the sector.')}),
    'X2': ('sector-area', {'A': (_MIX, 'Gave the arc length.'),
            'C': (_LEFT, 'Left out the 1/2 in the sector formula.'),
            'D': ('misread.other-quantity', 'Gave the area of the whole circle.')}),
    'X3': ('two-tangents-from-point', {'A': ('formula', 'Halved the angle at Q.'),
            'B': ('formula.tangent-angle-as-central', 'Set the angle at O equal to the angle at Q.'),
            'C': ('formula', 'Doubled the angle at Q.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
