#!/usr/bin/env python3
"""Builds test-prep/sat/SAT-Math-13-Trigonometry.html from the linear-equations sheet's shell.
Everything visual (CSS, tab layout, Desmos panel, graders, results kit) is reused; only the content
swaps. This sheet covers right triangle trigonometry as the SAT asks it: sine, cosine and tangent,
using a ratio to find a side, sine and cosine of complementary angles, the same ratios in similar
triangles, degrees and radians, the identity sin^2 x + cos^2 x = 1, and a short unit circle rule.
All questions use original numbers and figures.

Source: Tip 50 of the prep book Torin assigns (question types only, new numbers), plus radians from
Tip 49. The Special Right Triangles sheet (Rule 7) introduces the three ratios and the exact values at
30, 45 and 60 degrees; this sheet links back to it, and to Similar Figures, which comes just before it in
the series. Arcs, sectors and circle angles are in the Arcs, Sectors and Angles sheet.

It was copied from build_special_right_triangles.py and keeps that file's geoSVG figure renderer. New
here: the Desmos badge beside a rule name (rule(..., badges)), from sat-math/shared/desmos_badge.py.
Answer key: verify_trigonometry.py (same folder) recomputes every answer."""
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
OUT = ROOT + '/test-prep/sat/SAT-Math-13-Trigonometry.html'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
SRT_URL = SITE + 'test-prep/sat/SAT-Math-4B-Special-Right-Triangles.html'
TRI_URL = SITE + 'test-prep/sat/SAT-Math-4-Triangles.html'
DESMOS2_URL = SITE + 'test-prep/sat/SAT-Desmos-2-Next-Steps.html'
SIM_URL = SITE + 'test-prep/sat/SAT-Math-4C-Similar-Figures.html'
NEXT_URL = SITE + 'test-prep/sat/SAT-Math-14-Area-and-Volume.html'    # next in the work-through order; file names keep their old numbers
NEXT_TITLE = 'Area and Volume'
A_STYLE = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'

# ---------------------------------------------------------------- the Desmos badge (shared helper, pasted)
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
SRT_LINK = '<a href="' + SRT_URL + '" ' + A_STYLE + '>Special Right Triangles</a>'
DEGREE_BADGE = dbadge(2, 8, 'Degree mode for trigonometry')

RULES = r'''
<p class="ref-intro">SAT trigonometry starts from one picture: a right triangle and one of its acute angles. Sine, cosine and tangent are ratios of two sides of that triangle, named from the angle you are using. Most questions ask you to read a ratio from a triangle, use a ratio to find a side, or connect the sine of one acute angle to the cosine of the other. A smaller number of questions use radians and the unit circle. The angle is usually written as $x^\circ$ or named by its vertex, as in $\sin A$. As you practice, start by identifying the question type. Then decide whether a sketch, a ratio or Desmos makes more sense, and check that your answer addresses what the question asks.</p>
<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable with the starred rules.</span>''' + DZ_LEGEND + r'''</div>
''' + rule(1, 'Sine, cosine and tangent in a right triangle', True, r'''
<p class="ref-lead">Pick one acute angle of a right triangle. The side across from it is the opposite side. The leg that touches it is the adjacent side. The hypotenuse is across from the right angle. Sine, cosine and tangent each compare two of those three sides.</p>
''' + figslot('r_ratio') + r'''<div class="fbox">
''' + frow('sine', r'$\sin A = \dfrac{\text{opposite}}{\text{hypotenuse}}$') +
      frow('cosine', r'$\cos A = \dfrac{\text{adjacent}}{\text{hypotenuse}}$') +
      frow('tangent', r'$\tan A = \dfrac{\text{opposite}}{\text{adjacent}}$') +
      frow('how to remember it', r'<strong>SOH CAH TOA</strong>: Sine is Opposite over Hypotenuse, Cosine is Adjacent over Hypotenuse, Tangent is Opposite over Adjacent') +
      frow('a missing side', r'if the triangle shows only two sides, find the third with the Pythagorean theorem before you write a ratio') +
      frow('the size of the values', r'a leg is shorter than the hypotenuse, so the sine and the cosine of an acute angle are between $0$ and $1$. A tangent can be larger than $1$') + r'''</div>
''' + ex('A', r'In triangle $ABC$, angle $C$ is a right angle, $BC = 8$, $AC = 15$ and $AB = 17$. From angle $A$, the opposite side is $\overline{BC}$ and the adjacent side is $\overline{AC}$. So $\sin A = \dfrac{8}{17}$, $\cos A = \dfrac{15}{17}$ and $\tan A = \dfrac{8}{15}$.') +
    ex('B', r'The legs of a right triangle are $28$ and $45$. The hypotenuse is $\sqrt{28^2 + 45^2} = \sqrt{2809} = 53$. The sine of the angle across from the side of length $28$ is $\dfrac{28}{53}$.') +
    ex('C', r'For an acute angle, $\sin x^\circ = \dfrac{36}{85}$. Sketch a right triangle with opposite side $36$ and hypotenuse $85$. The adjacent side is $\sqrt{85^2 - 36^2} = \sqrt{5929} = 77$, so $\tan x^\circ = \dfrac{36}{77}$.') +
    note(r'Some questions name the angle with the Greek letter $\theta$ (theta). It is a letter for an angle, the same as $x$ or $A$: $\sin \theta$ is still opposite over hypotenuse. For the exact values at $30^\circ$, $45^\circ$ and $60^\circ$, see Rule 7 of ' + SRT_LINK + '.')) + \
rule(2, 'Use a ratio to find a side', True, r'''
<p class="ref-lead">A trig ratio is an equation with three parts: the ratio and two sides. When a question gives you two of them, write the ratio as a fraction and solve for the third. Decide first which two sides the ratio compares.</p>
<div class="fbox">
''' + frow('opposite side', r'$\text{opposite} = \text{hypotenuse} \cdot \sin A$') +
      frow('adjacent side', r'$\text{adjacent} = \text{hypotenuse} \cdot \cos A$') +
      frow('hypotenuse', r'$\text{hypotenuse} = \dfrac{\text{opposite}}{\sin A}$') +
      frow('from one leg to the other', r'$\text{opposite} = \text{adjacent} \cdot \tan A$') +
      frow('check the size', r'the hypotenuse is the longest side. If a leg comes out longer than the hypotenuse, check whether you needed to multiply or divide') +
      frow('to find an angle', r'work backward from the ratio: $A = \sin^{-1}(\text{ratio})$. Read $\sin^{-1}$ as “the angle whose sine is”. $\cos^{-1}$ and $\tan^{-1}$ work the same way') + r'''</div>
''' + ex('A', r'The hypotenuse is $40$ and $\sin A = 0.35$. The side opposite angle $A$ is $40 \cdot 0.35 = 14$.') +
    ex('B', r'The side opposite angle $A$ is $18$ and $\sin A = 0.3$. Write $\dfrac{18}{\text{hypotenuse}} = 0.3$. The hypotenuse is $\dfrac{18}{0.3} = 60$.') +
    ex('C', r'The side adjacent to angle $A$ is $14$ and $\tan A = 2.5$. The opposite side is $14 \cdot 2.5 = 35$.') +
    ex('D', r'The hypotenuse is $20$ and angle $A$ measures $37^\circ$. The side opposite angle $A$ is $20 \sin(37^\circ)$, which is about $12.04$. In Desmos, set the calculator to degrees before you type $20 \sin(37)$.') +
    ex('E', r'The side opposite angle $A$ is $13$ and the hypotenuse is $26$. Then $\sin A = \dfrac{13}{26}$, which is $0.5$. The angle whose sine is $0.5$ is $30^\circ$, so $A = \sin^{-1}(0.5) = 30^\circ$. In Desmos, with the calculator set to degrees, you can type arcsin(0.5).') +
    note(r'When the choices are expressions such as $12 \tan(35^\circ)$, you do not need a decimal. Set up the ratio and match the form.'), DEGREE_BADGE) + \
rule(3, 'Sine and cosine of complementary angles', True, r'''
<p class="ref-lead">The two acute angles of a right triangle add to $90^\circ$. The side opposite one of them is the side adjacent to the other. So the sine of one acute angle equals the cosine of the other.</p>
''' + figslot('r_co') + r'''<div class="fbox">
''' + frow('the rule', r'$\sin(x^\circ) = \cos(90^\circ - x^\circ)$') +
      frow('the same rule, from cosine', r'$\cos(x^\circ) = \sin(90^\circ - x^\circ)$') +
      frow('why it works', r'in the figure, $\sin A = \dfrac{a}{c}$ and $\cos B = \dfrac{a}{c}$. Both use the side of length $a$ and the hypotenuse') +
      frow('in reverse', r'if $\sin(a^\circ) = \cos(b^\circ)$ and both angles are acute, then $a + b = 90$') + r'''</div>
''' + ex('A', r'$\sin(24^\circ) = \cos(66^\circ)$, because $24 + 66 = 90$.') +
    ex('B', r'If $\sin(x^\circ) = \cos(57^\circ)$ and $0 < x < 90$, then $x = 90 - 57 = 33$.') +
    ex('C', r'If $\sin(4x - 10)^\circ = \cos(2x + 28)^\circ$ and both angles are acute, the angles add to $90$: $(4x - 10) + (2x + 28) = 90$. Then $6x + 18 = 90$ and $x = 12$. The angles are $38^\circ$ and $52^\circ$.') +
    ex('D', r'In triangle $ABC$, angle $C$ is a right angle and $\sin A = 0.45$. Then $\cos B = 0.45$. No side lengths are needed.') +
    note(r'This rule connects a sine to a cosine. It does not say that the two angles are equal: add the angles and set the sum equal to $90$.')) + \
rule(4, 'Similar triangles have the same ratios', True, r'''
<p class="ref-lead">Similar triangles have equal angles, and their sides are in proportion. A trig ratio compares two sides of one triangle, so the scale factor cancels. Equal angles have equal sines, cosines and tangents, whatever the size of the triangle.</p>
''' + figslot('r_sim') + r'''<div class="fbox">
''' + frow('the rule', r'if angle $A$ and angle $D$ have the same measure, then $\sin A = \sin D$, $\cos A = \cos D$ and $\tan A = \tan D$') +
      frow('why it works', r'multiply each side by $k$: $\dfrac{5k}{13k} = \dfrac{5}{13}$') +
      frow('an altitude inside a right triangle', r'the altitude to the hypotenuse makes two smaller right triangles. Both are similar to the large one, so matching angles share their ratios') + r'''</div>
''' + ex('A', r'A right triangle has sides $5$, $12$ and $13$, and angle $A$ is across from the side of length $5$: $\sin A = \dfrac{5}{13}$. A similar triangle has sides $10$, $24$ and $26$. For the matching angle $D$, $\sin D = \dfrac{10}{26} = \dfrac{5}{13}$.') +
    ex('B', r'Triangle $PQR$ is similar to triangle $STU$, where angle $P$ matches angle $S$. If $\cos P = 0.62$, then $\cos S = 0.62$, even when the sides of triangle $STU$ are $9$ times as long.') +
    note(r'Read the similarity statement in order. In "triangle $ABC$ is similar to triangle $DEF$", angle $A$ matches angle $D$, angle $B$ matches angle $E$ and angle $C$ matches angle $F$.')) + \
rule(5, 'Degrees and radians', True, r'''
<p class="ref-lead">Degrees and radians are two units for the same angle. A full circle is $360^\circ$, which is $2\pi$ radians. Half of that is the fact to keep: $180^\circ$ equals $\pi$ radians.</p>
<div class="fbox">
''' + frow('the fact to keep', r'$\pi \text{ radians} = 180^\circ$') +
      frow('degrees to radians', r'multiply by $\dfrac{\pi}{180}$') +
      frow('radians to degrees', r'multiply by $\dfrac{180}{\pi}$') +
      frow('check the size', r'$1$ radian is about $57.3^\circ$, so the number of radians is much smaller than the number of degrees') + r'''</div>
<div class="tbl-wrap"><table class="cases tight"><thead><tr><th>Degrees</th><th>$30^\circ$</th><th>$45^\circ$</th><th>$60^\circ$</th><th>$90^\circ$</th><th>$180^\circ$</th><th>$270^\circ$</th><th>$360^\circ$</th></tr></thead><tbody>
<tr><td class="fname">Radians</td><td>$\dfrac{\pi}{6}$</td><td>$\dfrac{\pi}{4}$</td><td>$\dfrac{\pi}{3}$</td><td>$\dfrac{\pi}{2}$</td><td>$\pi$</td><td>$\dfrac{3\pi}{2}$</td><td>$2\pi$</td></tr>
</tbody></table></div>
''' + ex('A', r'$135^\circ$ in radians: $135 \cdot \dfrac{\pi}{180} = \dfrac{3\pi}{4}$.') +
    ex('B', r'$\dfrac{7\pi}{9}$ radians in degrees: $\dfrac{7\pi}{9} \cdot \dfrac{180}{\pi} = 140$, so the angle measures $140^\circ$.') +
    ex('C', r'$72^\circ$ in radians: $\dfrac{72}{180} = \dfrac{2}{5}$, so the angle measures $\dfrac{2\pi}{5}$ radians.') +
    note(r'A quick route from radians to degrees: replace $\pi$ with $180^\circ$. For example, $\dfrac{\pi}{12}$ becomes $\dfrac{180^\circ}{12} = 15^\circ$. Desmos starts in radians, so check the mode before you enter an angle.'), DEGREE_BADGE) + \
rule(6, r'The identity $\sin^2 x + \cos^2 x = 1$', False, r'''
<p class="ref-lead">For one angle, the square of the sine plus the square of the cosine equals $1$. It is the Pythagorean theorem written with ratios. When you know the sine of an angle, the identity gives you the cosine, and the other way around.</p>
<div class="fbox">
''' + frow('the identity', r'$\sin^2 x + \cos^2 x = 1$') +
      frow('how to read it', r'$\sin^2 x$ means $(\sin x)^2$: find the sine first, then square it') +
      frow('why it works', r'in a right triangle with legs $a$ and $b$ and hypotenuse $c$, $\dfrac{a^2}{c^2} + \dfrac{b^2}{c^2} = \dfrac{a^2 + b^2}{c^2} = \dfrac{c^2}{c^2} = 1$') +
      frow('tangent from sine and cosine', r'$\tan x = \dfrac{\sin x}{\cos x}$') + r'''</div>
''' + ex('A', r'For an acute angle, $\sin x = 0.28$. Then $\cos^2 x = 1 - 0.28^2$, which is $1 - 0.0784 = 0.9216$, and $\cos x = 0.96$.') +
    ex('B', r'With the values from Example A, $\tan x = \dfrac{0.28}{0.96} = \dfrac{7}{24}$.') +
    ex('C', r'$\sin^2(41^\circ) + \cos^2(41^\circ) = 1$. The angle is the same in both terms, so no calculator is needed.') +
    ex('D', r'$6\sin^2 x + 6\cos^2 x$ factors to $6(\sin^2 x + \cos^2 x)$, which is $6 \cdot 1 = 6$.') +
    note(r'The identity needs the same angle in both terms, and it needs the squares. $\sin x + \cos x$ does not equal $1$ for an acute angle.')) + \
rule(7, 'The unit circle', False, r'''
<p class="ref-lead">The unit circle is the circle with radius $1$ and center at the origin. Measure an angle $\theta$ counterclockwise from the positive $x$-axis. The point where the angle meets the circle has coordinates $(\cos\theta, \sin\theta)$. This extends sine and cosine past $90^\circ$, where they can be negative.</p>
''' + figslot('r_unit') + r'''<div class="tbl-wrap"><table class="cases tight"><thead><tr><th>Quadrant</th><th>Degrees</th><th>Radians</th><th>cosine ($x$)</th><th>sine ($y$)</th></tr></thead><tbody>
<tr><td class="fname">I</td><td>$0^\circ$ to $90^\circ$</td><td>$0$ to $\dfrac{\pi}{2}$</td><td>positive</td><td>positive</td></tr>
<tr><td class="fname">II</td><td>$90^\circ$ to $180^\circ$</td><td>$\dfrac{\pi}{2}$ to $\pi$</td><td>negative</td><td>positive</td></tr>
<tr><td class="fname">III</td><td>$180^\circ$ to $270^\circ$</td><td>$\pi$ to $\dfrac{3\pi}{2}$</td><td>negative</td><td>negative</td></tr>
<tr><td class="fname">IV</td><td>$270^\circ$ to $360^\circ$</td><td>$\dfrac{3\pi}{2}$ to $2\pi$</td><td>positive</td><td>negative</td></tr>
</tbody></table></div>
<div class="fbox">
''' + frow('the point at angle $\\theta$', r'$(\cos\theta, \sin\theta)$') +
      frow('on the axes', r'$0^\circ$ is $(1, 0)$, $90^\circ$ is $(0, 1)$, $180^\circ$ is $(-1, 0)$ and $270^\circ$ is $(0, -1)$') +
      frow('other angles', r'find the acute angle between the radius and the $x$-axis. Use its sine and cosine, then choose the signs from the quadrant') + r'''</div>
''' + ex('A', r'$120^\circ$ is in Quadrant II, and it is $60^\circ$ from the negative $x$-axis. So $\cos 120^\circ = -\dfrac{1}{2}$ and $\sin 120^\circ = \dfrac{\sqrt{3}}{2}$.') +
    ex('B', r'$\dfrac{5\pi}{4}$ radians is $225^\circ$, in Quadrant III and $45^\circ$ past the negative $x$-axis. So $\sin\dfrac{5\pi}{4} = -\dfrac{\sqrt{2}}{2}$.') +
    ex('C', r'$300^\circ$ is in Quadrant IV, and it is $60^\circ$ from the positive $x$-axis. So $\cos 300^\circ = \dfrac{1}{2}$ and $\sin 300^\circ = -\dfrac{\sqrt{3}}{2}$.') +
    note(r'Unit circle questions often call the angle $\theta$ and measure it in radians. Convert to degrees first if that is easier for you to picture.')) + r'''
<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>
<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>
''' + mistake(1, 'naming the sides from the other acute angle', r'Opposite and adjacent depend on the angle you are using. In a triangle with legs $8$ and $15$, the side of length $8$ is opposite one acute angle and adjacent to the other. Mark the angle in the question before you name the sides.') + \
      mistake(2, 'using the hypotenuse as the adjacent side', r'The adjacent side is the leg that touches the angle. The hypotenuse also touches the angle, but it is across from the right angle and has its own name.') + \
      mistake(3, 'multiplying when the side should get longer', r'With an opposite side of $18$ and $\sin A = 0.3$, the hypotenuse is $\dfrac{18}{0.3} = 60$. Multiplying gives $5.4$, which is shorter than the leg. Compare sizes after each step.') + \
      mistake(4, r'setting the angles equal when $\sin(a^\circ) = \cos(b^\circ)$', r'A sine equals a cosine when the two acute angles add to $90^\circ$. Write $a + b = 90$, not $a = b$.') + \
      mistake(5, 'leaving Desmos in radians for a question in degrees', r'In degree mode, $\sin(30)$ shows $0.5$. In radian mode it shows a negative number. If the angle in the question has a degree symbol, open the wrench menu and choose Degrees.') + \
      mistake(6, 'converting in the reverse direction', r'To change degrees to radians, multiply by $\dfrac{\pi}{180}$. As a check, $180^\circ$ is about $3.14$ radians, so the number of radians should be much smaller than the number of degrees.') + \
      mistake(7, r'reading $\sin^2 x$ as $\sin(x^2)$', r'$\sin^2 x$ is the sine of $x$, squared. If $\sin x = 0.5$, then $\sin^2 x = 0.25$.') + \
      mistake(8, 'dropping the sign outside Quadrant I', r'$\cos 120^\circ$ is $-\dfrac{1}{2}$, not $\dfrac{1}{2}$. After you find the size of the value, check the quadrant: cosine follows the sign of $x$, and sine follows the sign of $y$.')

# ---------------------------------------------------------------- TAB 2: STEPS
STEPS = [
 {"ess": True, "name": "Rule 1: Sine, cosine and tangent",
  "rule": r"$\sin = \dfrac{\text{opp}}{\text{hyp}}$ &nbsp;·&nbsp; $\cos = \dfrac{\text{adj}}{\text{hyp}}$ &nbsp;·&nbsp; $\tan = \dfrac{\text{opp}}{\text{adj}}$",
  "say": r"Start with the angle named in the question. The side across from it is the opposite side, the leg that touches it is the adjacent side, and the side across from the right angle is the hypotenuse. If one side is missing, the Pythagorean theorem gives it to you.",
  "fig": "s1",
  "prob": r"In the figure above, angle $C$ is a right angle, $AC = 21$ and $BC = 20$. What is the value of $\sin A$?",
  "sol": r"<strong>Step 1: find the hypotenuse.</strong> $AB = \sqrt{21^2 + 20^2} = \sqrt{841} = 29$.<br><strong>Step 2: name the sides from angle $A$.</strong> The opposite side is $\overline{BC}$, with length $20$. The hypotenuse is $29$.<br><strong>Step 3: write the ratio.</strong> $\sin A = \dfrac{20}{29}$.",
  "trap": r"Writing $\dfrac{20}{21}$. That compares the two legs, so it is $\tan A$. Sine uses the hypotenuse.",
  "micro": {"q": r"In the same triangle, the value of $\cos A$ is", "accept": ["21/29", "0.724", ".724", "0.7241", ".7241"],
            "exp": r"The side adjacent to angle $A$ is $\overline{AC}$, with length $21$, and the hypotenuse is $29$."}},
 {"ess": True, "name": "Rule 2: Use a ratio to find a side",
  "rule": r"write the ratio as a fraction of two sides, then solve for the side you need",
  "say": r"A question may give you one side and the value of a ratio. Decide which two sides the ratio compares, write the equation, and solve. Then compare sizes: each leg is shorter than the hypotenuse.",
  "prob": r"In triangle $DEF$, angle $E$ is a right angle, $DF = 65$ and $\sin D = 0.2$. What is the length of $\overline{EF}$?",
  "sol": r"<strong>Step 1: name the sides.</strong> $\overline{DF}$ is across from the right angle, so it is the hypotenuse. $\overline{EF}$ is opposite angle $D$.<br><strong>Step 2: write the ratio.</strong> $\sin D = \dfrac{EF}{65} = 0.2$.<br><strong>Step 3: solve.</strong> $EF = 65 \cdot 0.2 = 13$.<br><strong>Check:</strong> $13$ is shorter than the hypotenuse, $65$. ✓",
  "trap": r"Dividing $65$ by $0.2$. That gives $325$, a leg longer than the hypotenuse. The opposite side is the hypotenuse times the sine.",
  "micro": {"q": r"In a right triangle, the hypotenuse has length $50$ and the cosine of one acute angle is $0.7$. The length of the side adjacent to that angle is", "accept": ["35"],
            "exp": r"Adjacent equals hypotenuse times cosine: $50 \cdot 0.7 = 35$."}},
 {"ess": True, "name": "Rule 3: Complementary angles",
  "rule": r"$\sin(x^\circ) = \cos(90^\circ - x^\circ)$ &nbsp;·&nbsp; a sine equals a cosine when the acute angles add to $90^\circ$",
  "say": r"When an equation sets a sine equal to a cosine, you do not need the values of the ratios. The two acute angles add to $90^\circ$, and that gives you an equation to solve.",
  "prob": r"In a right triangle, $\sin(5x - 4)^\circ = \cos(3x + 14)^\circ$. What is the value of $x$?",
  "sol": r"<strong>Step 1: add the angles.</strong> $(5x - 4) + (3x + 14) = 90$.<br><strong>Step 2: solve.</strong> $8x + 10 = 90$, so $8x = 80$ and $x = 10$.<br><strong>Check:</strong> the angles are $46^\circ$ and $44^\circ$, and $46 + 44 = 90$. ✓",
  "trap": r"Setting $5x - 4$ equal to $3x + 14$. That gives $x = 9$ and two angles of $41^\circ$, but $\sin(41^\circ)$ does not equal $\cos(41^\circ)$.",
  "micro": {"q": r"If $\sin(x^\circ) = \cos(19^\circ)$ and $0 < x < 90$, then $x =$", "accept": ["71"],
            "exp": r"The angles add to $90$: $x = 90 - 19 = 71$."}},
 {"ess": True, "name": "Rule 4: Similar triangles",
  "rule": r"matching angles of similar triangles have the same sine, cosine and tangent",
  "say": r"A question may give the side lengths of one triangle and ask for a ratio in a similar triangle. You do not need the sides of the second triangle. Find the ratio in the triangle you know, at the matching angle.",
  "prob": r"Triangle $ABC$ is similar to triangle $DEF$, where angle $A$ matches angle $D$ and angles $C$ and $F$ are right angles. In triangle $ABC$, $AB = 39$ and $BC = 15$. Each side of triangle $DEF$ is $4$ times as long as the matching side of triangle $ABC$. What is the value of $\tan D$?",
  "sol": r"<strong>Step 1: find the missing side of triangle $ABC$.</strong> $AC = \sqrt{39^2 - 15^2} = \sqrt{1296} = 36$.<br><strong>Step 2: find the ratio at angle $A$.</strong> The opposite side is $\overline{BC}$ and the adjacent side is $\overline{AC}$: $\tan A = \dfrac{15}{36} = \dfrac{5}{12}$.<br><strong>Step 3: use the matching angle.</strong> Angle $D$ matches angle $A$, so $\tan D = \dfrac{5}{12}$.<br><strong>Check:</strong> in triangle $DEF$ the two legs are $60$ and $144$, and $\dfrac{60}{144} = \dfrac{5}{12}$. ✓",
  "trap": r"Multiplying the ratio by $4$. The scale factor multiplies both sides of the fraction, so it cancels.",
  "micro": {"q": r"Triangle $RST$ is similar to triangle $XYZ$, where angle $R$ matches angle $X$. Each side of triangle $XYZ$ is $5$ times as long as the matching side of triangle $RST$. If $\sin R = 0.36$, then $\sin X =$", "accept": ["9/25", "0.36", ".36"],
            "exp": r"Matching angles of similar triangles have the same sine. The scale factor does not change the ratio."}},
 {"ess": True, "name": "Rule 5: Degrees and radians",
  "rule": r"$\pi \text{ radians} = 180^\circ$ &nbsp;·&nbsp; to degrees: multiply by $\dfrac{180}{\pi}$ &nbsp;·&nbsp; to radians: multiply by $\dfrac{\pi}{180}$",
  "say": r"Every conversion comes from one fact: $\pi$ radians is $180^\circ$. Going from radians to degrees, you can replace $\pi$ with $180^\circ$ and simplify.",
  "prob": r"An angle has a measure of $\dfrac{7\pi}{12}$ radians. What is the measure of the angle in degrees?",
  "sol": r"<strong>Step 1: replace $\pi$ with $180^\circ$.</strong> $\dfrac{7 \cdot 180^\circ}{12}$.<br><strong>Step 2: simplify.</strong> $180 \div 12 = 15$, and $7 \cdot 15 = 105$. The angle measures $105^\circ$.<br><strong>Check:</strong> $\dfrac{7\pi}{12}$ is a little more than $\dfrac{\pi}{2}$, and $105^\circ$ is a little more than $90^\circ$. ✓",
  "trap": r"Multiplying by $\dfrac{\pi}{180}$, which is the conversion in the other direction. An answer in degrees should not contain $\pi$.",
  "micro": {"q": r"An angle of $216^\circ$ measures $k\pi$ radians. The value of $k$ is", "accept": ["6/5", "1.2"],
            "exp": r"$\dfrac{216}{180} = \dfrac{6}{5}$, so the angle measures $\dfrac{6\pi}{5}$ radians."}},
 {"ess": False, "name": "Rule 6: The identity",
  "rule": r"$\sin^2 x + \cos^2 x = 1$",
  "say": r"When a question gives the sine of an angle and asks for the cosine, the identity connects them without a triangle. Square the value you know, subtract from $1$, and take the square root. For an acute angle, choose the positive root.",
  "prob": r"For an acute angle, $\sin x = \dfrac{9}{41}$. What is the value of $\cos x$?",
  "sol": r"<strong>Step 1: use the identity.</strong> $\cos^2 x = 1 - \left(\dfrac{9}{41}\right)^2$.<br><strong>Step 2: subtract.</strong> $1 - \dfrac{81}{1681} = \dfrac{1600}{1681}$.<br><strong>Step 3: take the square root.</strong> The angle is acute, so the cosine is positive: $\cos x = \dfrac{40}{41}$.<br><strong>Another route:</strong> a right triangle with opposite side $9$ and hypotenuse $41$ has an adjacent side of $40$.",
  "trap": r"Answering $1 - \dfrac{9}{41} = \dfrac{32}{41}$. The identity uses the squares of the sine and the cosine, not the values themselves.",
  "micro": {"q": r"The value of $\sin^2(17^\circ) + \cos^2(17^\circ)$ is", "accept": ["1"],
            "exp": r"The angle is the same in both terms, so the identity gives $1$."}},
 {"ess": False, "name": "Rule 7: The unit circle",
  "rule": r"the point at angle $\theta$ is $(\cos\theta, \sin\theta)$ &nbsp;·&nbsp; the quadrant sets the signs",
  "say": r"For an angle past $90^\circ$, find its quadrant and the acute angle it makes with the $x$-axis. The acute angle gives the size of the value. The quadrant gives the sign.",
  "prob": r"What is the value of $\cos\dfrac{4\pi}{3}$?",
  "sol": r"<strong>Step 1: convert to degrees.</strong> $\dfrac{4 \cdot 180^\circ}{3} = 240^\circ$.<br><strong>Step 2: find the quadrant.</strong> $240^\circ$ is between $180^\circ$ and $270^\circ$, so it is in Quadrant III, where $x$ is negative.<br><strong>Step 3: find the acute angle.</strong> $240 - 180 = 60$, and $\cos 60^\circ = \dfrac{1}{2}$.<br><strong>Step 4: choose the sign.</strong> $\cos\dfrac{4\pi}{3} = -\dfrac{1}{2}$.",
  "trap": r"Answering $\dfrac{1}{2}$. The size is correct, but the point is to the left of the $y$-axis, so the cosine is negative.",
  "micro": {"q": r"The value of $\sin\dfrac{3\pi}{2}$ is", "accept": ["-1"],
            "exp": r"$\dfrac{3\pi}{2}$ radians is $270^\circ$, and the point on the unit circle is $(0, -1)$. The sine is the $y$-coordinate."}},
]
LAST_STARRED_STEP_INDEX = 4  # 0-based index of the last starred step (Rule 5)

# ---------------------------------------------------------------- TAB 3: SKILL PRACTICE (the FLUENCY array)
T37 = r"A right triangle has sides of length $12$, $35$ and $37$. Angle $P$ is across from the side of length $12$. "
FLUENCY = [
 {"sec": "A. Name the ratio", "items": [
   {"q": T37 + r"The value of $\sin P$ is", "accept": ["12/37", "0.324", ".324", "0.3243", ".3243"], "exp": r"The opposite side is $12$ and the hypotenuse is $37$, the longest side."},
   {"q": T37 + r"The value of $\cos P$ is", "accept": ["35/37", "0.945", ".945", "0.946", ".946", "0.9459", ".9459"], "exp": r"The adjacent side is the other leg, $35$, and the hypotenuse is $37$."},
   {"q": T37 + r"The value of $\tan P$ is", "accept": ["12/35", "0.342", ".342", "0.343", ".343", "0.3428", ".3428", "0.3429", ".3429"], "exp": r"Tangent is opposite over adjacent: $\dfrac{12}{35}$. The hypotenuse is not used."},
   {"mc": True, "q": r"Which ratio is the adjacent side over the hypotenuse?", "opts": ["sine", "cosine", "tangent", "none of these"], "correct": 1, "exp": r"CAH: Cosine is Adjacent over Hypotenuse."},
   {"mc": True, "q": r"Which ratio does not use the hypotenuse?", "opts": ["sine", "cosine", "tangent", "all three use it"], "correct": 2, "exp": r"TOA: Tangent is Opposite over Adjacent, a ratio of the two legs."},
   {"q": r"The legs of a right triangle have lengths $11$ and $60$. The sine of the angle across from the side of length $60$ is", "accept": ["60/61", "0.983", ".983", "0.984", ".984", "0.9836", ".9836"], "exp": r"The hypotenuse is $\sqrt{11^2 + 60^2} = \sqrt{3721} = 61$, and the opposite side is $60$."},
 ]},
 {"sec": "B. Find a side", "items": [
   {"q": r"The hypotenuse of a right triangle is $30$, and $\sin A = 0.7$. The length of the side opposite angle $A$ is", "accept": ["21"], "exp": r"Opposite equals hypotenuse times sine: $30 \cdot 0.7 = 21$."},
   {"q": r"The side opposite angle $A$ in a right triangle is $27$, and $\sin A = 0.75$. The length of the hypotenuse is", "accept": ["36"], "exp": r"$\dfrac{27}{\text{hypotenuse}} = 0.75$, so the hypotenuse is $\dfrac{27}{0.75} = 36$."},
   {"q": r"The side adjacent to angle $A$ in a right triangle is $44$, and $\cos A = 0.55$. The length of the hypotenuse is", "accept": ["80"], "exp": r"$\dfrac{44}{\text{hypotenuse}} = 0.55$, so the hypotenuse is $\dfrac{44}{0.55} = 80$."},
   {"q": r"The side adjacent to angle $A$ in a right triangle is $16$, and $\tan A = 1.25$. The length of the side opposite angle $A$ is", "accept": ["20"], "exp": r"Opposite equals adjacent times tangent: $16 \cdot 1.25 = 20$."},
   {"q": r"The side opposite angle $A$ in a right triangle is $33$, and $\tan A = 1.5$. The length of the side adjacent to angle $A$ is", "accept": ["22"], "exp": r"$\dfrac{33}{\text{adjacent}} = 1.5$, so the adjacent side is $\dfrac{33}{1.5} = 22$."},
   {"q": r"The hypotenuse of a right triangle is $45$, and $\cos A = 0.2$. The length of the side adjacent to angle $A$ is", "accept": ["9"], "exp": r"Adjacent equals hypotenuse times cosine: $45 \cdot 0.2 = 9$."},
 ]},
 {"sec": "C. Complementary angles", "items": [
   {"q": r"If $\sin(18^\circ) = \cos(x^\circ)$ and $0 < x < 90$, then $x =$", "accept": ["72"], "exp": r"The angles add to $90$: $90 - 18 = 72$."},
   {"q": r"If $\cos(61^\circ) = \sin(x^\circ)$ and $0 < x < 90$, then $x =$", "accept": ["29"], "exp": r"The angles add to $90$: $90 - 61 = 29$."},
   {"mc": True, "q": r"Which expression is equal to $\sin(77^\circ)$?", "opts": [r"$\cos(13^\circ)$", r"$\cos(77^\circ)$", r"$\sin(13^\circ)$", r"$\cos(103^\circ)$"], "correct": 0, "exp": r"$77 + 13 = 90$, so the sine of $77^\circ$ equals the cosine of $13^\circ$."},
   {"q": r"If $\sin(x + 20)^\circ = \cos(x^\circ)$ and both angles are acute, then $x =$", "accept": ["35"], "exp": r"$(x + 20) + x = 90$, so $2x = 70$ and $x = 35$. The angles are $55^\circ$ and $35^\circ$."},
   {"q": r"In triangle $ABC$, angle $C$ is a right angle and $\cos A = 0.31$. The value of $\sin B$ is", "accept": ["0.31", ".31", "31/100"], "exp": r"Angles $A$ and $B$ add to $90^\circ$, so the cosine of one equals the sine of the other."},
   {"mc": True, "q": r"If $\sin(a^\circ) = \cos(b^\circ)$ and both angles are acute, which equation is true?", "opts": ["$a = b$", "$a + b = 90$", "$a + b = 180$", "$a - b = 90$"], "correct": 1, "exp": r"A sine equals a cosine when the two acute angles are the two acute angles of one right triangle, which add to $90^\circ$."},
 ]},
 {"sec": "D. Degrees and radians", "items": [
   {"mc": True, "q": r"$180^\circ$ equals how many radians?", "opts": [r"$\dfrac{\pi}{2}$", r"$\pi$", r"$2\pi$", r"$180\pi$"], "correct": 1, "exp": r"A full circle is $2\pi$ radians, and $180^\circ$ is half of a circle."},
   {"mc": True, "q": r"$90^\circ$ equals how many radians?", "opts": [r"$\dfrac{\pi}{4}$", r"$\dfrac{\pi}{3}$", r"$\dfrac{\pi}{2}$", r"$\pi$"], "correct": 2, "exp": r"$90^\circ$ is half of $180^\circ$, so it is half of $\pi$ radians."},
   {"q": r"An angle of $\dfrac{2\pi}{3}$ radians measures how many degrees?", "accept": ["120"], "exp": r"Replace $\pi$ with $180^\circ$: $\dfrac{2 \cdot 180^\circ}{3} = 120^\circ$."},
   {"q": r"An angle of $225^\circ$ measures $k\pi$ radians. The value of $k$ is", "accept": ["5/4", "1.25"], "exp": r"$\dfrac{225}{180} = \dfrac{5}{4}$, so the angle measures $\dfrac{5\pi}{4}$ radians."},
   {"q": r"An angle of $\dfrac{\pi}{10}$ radians measures how many degrees?", "accept": ["18"], "exp": r"Replace $\pi$ with $180^\circ$: $\dfrac{180^\circ}{10} = 18^\circ$."},
   {"q": r"An angle of $\dfrac{5\pi}{3}$ radians measures how many degrees?", "accept": ["300"], "exp": r"$\dfrac{5 \cdot 180^\circ}{3} = 5 \cdot 60^\circ = 300^\circ$."},
 ]},
 {"sec": "E. The identity and the unit circle", "items": [
   {"q": r"The value of $\sin^2(52^\circ) + \cos^2(52^\circ)$ is", "accept": ["1"], "exp": r"The angle is the same in both terms, so the identity gives $1$."},
   {"q": r"For an acute angle, $\cos x = \dfrac{16}{65}$. The value of $\sin x$ is", "accept": ["63/65", "0.969", ".969", "0.9692", ".9692"], "exp": r"$\sin^2 x = 1 - \dfrac{256}{4225} = \dfrac{3969}{4225}$, and $\sqrt{3969} = 63$, so $\sin x = \dfrac{63}{65}$."},
   {"mc": True, "q": r"Which expression is equal to $3\sin^2 x + 3\cos^2 x$?", "opts": ["$1$", "$3$", "$6$", "$9$"], "correct": 1, "exp": r"Factor out the $3$: $3(\sin^2 x + \cos^2 x) = 3 \cdot 1$."},
   {"mc": True, "q": r"For an angle in Quadrant II, which statement is true?", "opts": ["sine and cosine are both positive", "sine is positive and cosine is negative", "sine is negative and cosine is positive", "sine and cosine are both negative"], "correct": 1, "exp": r"In Quadrant II, $x$ is negative and $y$ is positive. Cosine follows $x$, and sine follows $y$."},
   {"q": r"The value of $\cos(\pi)$, with the angle in radians, is", "accept": ["-1"], "exp": r"$\pi$ radians is $180^\circ$, and the point on the unit circle is $(-1, 0)$. The cosine is the $x$-coordinate."},
   {"mc": True, "q": r"What is the value of $\sin 330^\circ$?", "opts": [r"$-\dfrac{\sqrt{3}}{2}$", r"$-\dfrac{1}{2}$", r"$\dfrac{1}{2}$", r"$\dfrac{\sqrt{3}}{2}$"], "correct": 1, "exp": r"$330^\circ$ is in Quadrant IV, $30^\circ$ from the positive $x$-axis. $\sin 30^\circ = \dfrac{1}{2}$, and $y$ is negative in Quadrant IV."},
 ]},
 {"sec": "F. Find an angle", "items": [
   {"mc": True, "q": r"In a right triangle, the side opposite angle $A$ has length $33$ and the hypotenuse has length $65$. Which expression gives the measure of angle $A$?", "opts": [r"$\sin^{-1}\left(\dfrac{33}{65}\right)$", r"$\cos^{-1}\left(\dfrac{33}{65}\right)$", r"$\tan^{-1}\left(\dfrac{33}{65}\right)$", r"$\sin\left(\dfrac{33}{65}\right)$"], "correct": 0, "exp": r"Opposite over hypotenuse is the sine of angle $A$. To go from the ratio back to the angle, use the inverse sine."},
   {"q": r"For an acute angle that measures $x^\circ$, $\cos(x^\circ) = 0.5$. Then $x =$", "accept": ["60"], "exp": r"$\cos(60^\circ) = \dfrac{1}{2}$, so $\cos^{-1}(0.5) = 60^\circ$."},
   {"q": r"The two legs of a right triangle each have length $17$. The measure, in degrees, of each acute angle is", "accept": ["45"], "exp": r"$\tan A = \dfrac{17}{17}$, which is $1$. The angle whose tangent is $1$ is $45^\circ$, so $A = \tan^{-1}(1) = 45^\circ$."},
 ]},
]

# ---------------------------------------------------------------- TAB 4: SAT-STYLE PRACTICE (the GAUNTLET array)
GAUNTLET = [
 {"ess": True, "type": "mc", "diff": "Easy", "fig": "g1",
  "stem": r"In the figure above, angle $C$ is a right angle. What is the value of $\tan B$?",
  "options": [r"$\dfrac{48}{73}$", r"$\dfrac{55}{73}$", r"$\dfrac{48}{55}$", r"$\dfrac{55}{48}$"], "correct": 3,
  "sol": r"<strong>Given:</strong> a right triangle with all three sides labeled.<br><br>From angle $B$, the opposite side is $\overline{AC}$, with length $55$. The adjacent side is $\overline{BC}$, with length $48$. Tangent is opposite over adjacent: $\tan B = \dfrac{55}{48}$.",
  "trap": r"Choice C is $\tan A$: it names the sides from the other acute angle. Choice B is $\sin B$, which uses the hypotenuse."},
 {"ess": True, "type": "ne", "diff": "Easy",
  "stem": r"If $\sin(x^\circ) = \cos(26^\circ)$ and $0 < x < 90$, what is the value of $x$?",
  "label": "$x =$", "accept": ["64"],
  "sol": r"<strong>Given:</strong> a sine equal to a cosine, with acute angles.<br><br>The two angles add to $90$: $x + 26 = 90$, so $x = 64$.",
  "trap": r"Answering $26$. Equal angles would give $\sin(26^\circ) = \cos(26^\circ)$, which is not true. The angles are complementary, not equal."},
 {"ess": True, "type": "mc", "diff": "Easy",
  "stem": r"An angle has a measure of $144^\circ$. What is the measure of the angle in radians?",
  "options": [r"$\dfrac{2\pi}{5}$", r"$\dfrac{4\pi}{5}$", r"$\dfrac{5\pi}{4}$", r"$\dfrac{8\pi}{5}$"], "correct": 1,
  "sol": r"<strong>Given:</strong> an angle in degrees.<br><br>Multiply by $\dfrac{\pi}{180}$: $\dfrac{144\pi}{180} = \dfrac{4\pi}{5}$, because $144 = 4 \cdot 36$ and $180 = 5 \cdot 36$.",
  "trap": r"Choice C turns the fraction over. $144^\circ$ is less than $180^\circ$, so the answer has to be less than $\pi$ radians. Choice D divides by $90$ where the conversion uses $180$."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"In triangle $JKL$, angle $K$ is a right angle, $JL = 52$ and $\cos J = 0.75$. What is the length of $\overline{JK}$?",
  "label": "$JK =$", "accept": ["39"],
  "sol": r"<strong>Given:</strong> the hypotenuse and the cosine of an acute angle.<br><br>$\overline{JL}$ is across from the right angle, so it is the hypotenuse. $\overline{JK}$ touches angle $J$, so it is the adjacent side. $\cos J = \dfrac{JK}{52} = 0.75$, so $JK = 52 \cdot 0.75 = 39$.",
  "trap": r"Dividing $52$ by $0.75$ gives a leg of about $69.3$, which is longer than the hypotenuse. The adjacent side is the hypotenuse times the cosine."},
 {"ess": True, "type": "mc", "diff": "Medium", "fig": "g5",
  "stem": r"In the figure above, angle $C$ is a right angle, the measure of angle $A$ is $35^\circ$ and $AC = 12$. Which expression gives the length of $\overline{BC}$?",
  "options": [r"$12\sin(35^\circ)$", r"$12\cos(35^\circ)$", r"$12\tan(35^\circ)$", r"$\dfrac{12}{\tan(35^\circ)}$"], "correct": 2,
  "sol": r"<strong>Given:</strong> an angle and the leg that touches it. The leg across from the angle is wanted.<br><br>From angle $A$, $\overline{BC}$ is the opposite side and $\overline{AC}$ is the adjacent side. Opposite over adjacent is tangent: $\tan(35^\circ) = \dfrac{BC}{12}$, so $BC = 12\tan(35^\circ)$.",
  "trap": r"Choices A and B treat $12$ as the hypotenuse. $\overline{AC}$ is a leg, because it touches the right angle. Choice D divides where the equation calls for multiplying."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"In a right triangle, $\sin(3x + 11)^\circ = \cos(x + 23)^\circ$. What is the value of $x$?",
  "label": "$x =$", "accept": ["14"],
  "sol": r"<strong>Given:</strong> a sine equal to a cosine in a right triangle.<br><br>The two angles add to $90$: $(3x + 11) + (x + 23) = 90$. Then $4x + 34 = 90$, so $4x = 56$ and $x = 14$.<br><strong>Check:</strong> the angles are $53^\circ$ and $37^\circ$, and $53 + 37 = 90$. ✓",
  "trap": r"Setting the two expressions equal gives $x = 6$. That makes both angles $29^\circ$, and $\sin(29^\circ)$ does not equal $\cos(29^\circ)$."},
 {"ess": True, "type": "ne", "diff": "Medium",
  "stem": r"An angle has a measure of $\dfrac{7\pi}{15}$ radians. What is the measure of the angle in degrees?",
  "label": "Degrees $=$", "accept": ["84"],
  "sol": r"<strong>Given:</strong> an angle in radians.<br><br>Replace $\pi$ with $180^\circ$: $\dfrac{7 \cdot 180^\circ}{15}$. Since $180 \div 15 = 12$, the angle measures $7 \cdot 12 = 84$ degrees.",
  "trap": r"Typing a decimal such as $1.47$. That is the number of radians. The question asks for degrees, so multiply by $\dfrac{180}{\pi}$."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"In triangle $ABC$, angle $B$ is a right angle, $AB = 80$ and $AC = 89$. Triangle $DEF$ is similar to triangle $ABC$, where angle $D$ matches angle $A$ and angle $E$ matches angle $B$. Each side of triangle $DEF$ is $3$ times as long as the matching side of triangle $ABC$. What is the value of $\cos D$?",
  "options": [r"$\dfrac{39}{89}$", r"$\dfrac{80}{89}$", r"$\dfrac{80}{267}$", r"$\dfrac{240}{89}$"], "correct": 1,
  "sol": r"<strong>Given:</strong> two similar right triangles and the sides of the smaller one.<br><br>In triangle $ABC$, $\overline{AC}$ is across from the right angle, so it is the hypotenuse. $\overline{AB}$ touches angle $A$, so it is the adjacent side: $\cos A = \dfrac{80}{89}$. Angle $D$ matches angle $A$, so $\cos D = \dfrac{80}{89}$.",
  "trap": r"Choices C and D apply the scale factor to one side only. Both sides of the ratio are multiplied by $3$, so the factor cancels. Choice A is $\sin A$: the third side is $\sqrt{89^2 - 80^2} = 39$."},
 {"ess": True, "type": "mc", "diff": "Medium-hard",
  "stem": r"The acute angles of a right triangle measure $x^\circ$ and $y^\circ$. If $\sin(x^\circ) = \dfrac{13}{85}$, what is the value of $\sin(y^\circ)$?",
  "options": [r"$\dfrac{13}{85}$", r"$\dfrac{13}{84}$", r"$\dfrac{72}{85}$", r"$\dfrac{84}{85}$"], "correct": 3,
  "sol": r"<strong>Given:</strong> the sine of one acute angle. The sine of the other acute angle is wanted.<br><br><strong>Sketch the triangle.</strong> The side opposite the angle of $x^\circ$ is $13$ and the hypotenuse is $85$. The other leg is $\sqrt{85^2 - 13^2} = \sqrt{7056} = 84$.<br><strong>Change angles.</strong> From the angle of $y^\circ$, the opposite side is the leg of length $84$: $\sin(y^\circ) = \dfrac{84}{85}$.",
  "trap": r"Choice A is $\cos(y^\circ)$: the sine of one acute angle equals the cosine of the other, not its sine. Choice C subtracts $13$ from $85$, but the sides are connected by the Pythagorean theorem."},
 {"ess": True, "type": "ne", "diff": "Medium-hard", "fig": "g10",
  "stem": r"In the figure above, angle $ABC$ and angle $BDC$ are right angles, $BC = 30$ and $\cos A = 0.7$. What is the length of $\overline{BD}$?",
  "label": "$BD =$", "accept": ["21"],
  "sol": r"<strong>Given:</strong> a right triangle and the altitude to its hypotenuse.<br><br><strong>Find a matching angle.</strong> In triangle $ABC$, angles $A$ and $C$ add to $90^\circ$. In triangle $BDC$, angle $DBC$ and angle $C$ add to $90^\circ$. So angle $DBC$ has the same measure as angle $A$, and $\cos(DBC) = 0.7$.<br><strong>Use the ratio in triangle $BDC$.</strong> Its hypotenuse is $\overline{BC}$, and $\overline{BD}$ touches angle $DBC$: $\dfrac{BD}{30} = 0.7$, so $BD = 21$.",
  "trap": r"Using $\cos A$ in triangle $ABC$ with $30$ as the hypotenuse. In triangle $ABC$, $\overline{BC}$ is a leg. Move the ratio to the small triangle where $\overline{BC}$ is the hypotenuse."},
]

# ---------------------------------------------------------------- TAB 5: CHALLENGE
CHALLENGE = [
 {"ess": True, "type": "ne", "diff": "Medium-hard", "fig": "c1",
  "stem": r"In rectangle $ABCD$ above, point $E$ is on side $\overline{BC}$. The value of $\tan(BAE)$ is $0.9$, and the value of $\tan(EDC)$ is $0.3$. What is the value of $\dfrac{BE}{EC}$?",
  "label": r"$\dfrac{BE}{EC} =$", "accept": ["3"],
  "sol": r"<strong>Given:</strong> two right triangles that share the width of a rectangle.<br><br><strong>Triangle $ABE$.</strong> The right angle is at $B$. From angle $BAE$, the opposite side is $\overline{BE}$ and the adjacent side is $\overline{AB}$: $BE = 0.9 \cdot AB$.<br><strong>Triangle $DCE$.</strong> The right angle is at $C$. From angle $EDC$, the opposite side is $\overline{EC}$ and the adjacent side is $\overline{DC}$: $EC = 0.3 \cdot DC$.<br><strong>Divide.</strong> Opposite sides of a rectangle are equal, so $AB = DC$: $\dfrac{BE}{EC} = \dfrac{0.9}{0.3} = 3$.",
  "trap": r"The side lengths are not given, and you do not need them. Both tangents use the same adjacent length, so it cancels when you divide."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"In triangle $ABC$, angle $C$ is a right angle, $\tan A = \dfrac{33}{56}$ and $AB = 130$. What is the length of $\overline{BC}$?",
  "label": "$BC =$", "accept": ["66"],
  "sol": r"<strong>Given:</strong> a ratio of the two legs, and the hypotenuse.<br><br><strong>Write the legs with a scale factor.</strong> $\tan A = \dfrac{BC}{AC} = \dfrac{33}{56}$, so $BC = 33k$ and $AC = 56k$.<br><strong>Find the hypotenuse in terms of $k$.</strong> $\sqrt{33^2 + 56^2} = \sqrt{4225} = 65$, so $AB = 65k$.<br><strong>Solve.</strong> $65k = 130$ gives $k = 2$, and $BC = 33 \cdot 2 = 66$.",
  "trap": r"Answering $33$. A tangent gives the ratio of the legs, not their lengths. Use the hypotenuse to find the scale factor."},
 {"ess": True, "type": "ne", "diff": "Hard",
  "stem": r"An angle of $63^\circ$ has a measure of $\dfrac{k\pi}{20}$ radians. What is the value of $k$?",
  "label": "$k =$", "accept": ["7"],
  "sol": r"<strong>Given:</strong> one angle written in degrees and in radians.<br><br>Convert $63^\circ$: $63 \cdot \dfrac{\pi}{180} = \dfrac{7\pi}{20}$, because $63 = 7 \cdot 9$ and $180 = 20 \cdot 9$. So $k = 7$.",
  "trap": r"Stopping at $\dfrac{63\pi}{180}$ and typing $63$. Reduce the fraction until the denominator matches the $20$ in the question."},
 {"ess": True, "type": "ne", "diff": "Hard · geometry blend",
  "stem": r"In triangle $ABC$, $AB = AC = 45$ and $\sin B = 0.8$. What is the length of $\overline{BC}$?",
  "label": "$BC =$", "accept": ["54"],
  "sol": r"<strong>Given:</strong> an isosceles triangle, which has no right angle until you draw one.<br><br><strong>Draw the height from $A$ to $\overline{BC}$.</strong> Call its foot $D$. Triangle $ABD$ has a right angle at $D$ and a hypotenuse of $45$.<br><strong>Find the height.</strong> $AD = 45 \cdot 0.8 = 36$.<br><strong>Find $BD$.</strong> $BD = \sqrt{45^2 - 36^2} = \sqrt{729} = 27$.<br><strong>Double it.</strong> The height of an isosceles triangle meets the base at its midpoint, so $BC = 2 \cdot 27 = 54$.",
  "trap": r"Answering $36$ or $27$. The first is the height, and the second is half of the base. Reread the question after each step."},
 {"ess": False, "type": "ne", "diff": "Hard",
  "stem": r"For an angle $x$, $\sin x - \cos x = 0.2$. What is the value of $\sin x \cos x$?",
  "label": r"$\sin x \cos x =$", "accept": ["12/25", "0.48", ".48"],
  "sol": r"<strong>Given:</strong> the difference of a sine and a cosine. The product is wanted.<br><br><strong>Square both sides.</strong> $(\sin x - \cos x)^2 = 0.04$.<br><strong>Expand.</strong> $\sin^2 x - 2\sin x\cos x + \cos^2 x = 0.04$.<br><strong>Use the identity.</strong> $\sin^2 x + \cos^2 x = 1$, so $1 - 2\sin x\cos x = 0.04$.<br><strong>Solve.</strong> $2\sin x\cos x = 0.96$, and $\sin x\cos x = 0.48$.",
  "trap": r"Looking for the angle. You do not need it. Squaring the difference creates $\sin^2 x + \cos^2 x$, which the identity replaces with $1$."},
 {"ess": False, "type": "mc", "diff": "Hard",
  "stem": r"The angle $\theta$ is measured in radians, with $\dfrac{3\pi}{2} < \theta < 2\pi$. If $\sin\theta = -\dfrac{\sqrt{3}}{2}$, what is the value of $\theta$?",
  "options": [r"$\dfrac{2\pi}{3}$", r"$\dfrac{4\pi}{3}$", r"$\dfrac{5\pi}{3}$", r"$\dfrac{11\pi}{6}$"], "correct": 2,
  "sol": r"<strong>Given:</strong> a sine value and the quadrant of the angle.<br><br><strong>Find the acute angle.</strong> $\sin 60^\circ = \dfrac{\sqrt{3}}{2}$, so the angle is $60^\circ$ from the $x$-axis.<br><strong>Place it.</strong> Between $\dfrac{3\pi}{2}$ and $2\pi$ is Quadrant IV, from $270^\circ$ to $360^\circ$. The angle is $360^\circ - 60^\circ = 300^\circ$.<br><strong>Convert.</strong> $300 \cdot \dfrac{\pi}{180} = \dfrac{5\pi}{3}$.",
  "trap": r"Choice B is $240^\circ$, which has the same sine but is in Quadrant III. Choice D is $330^\circ$, which is in Quadrant IV but has a sine of $-\dfrac{1}{2}$. Use both the value and the interval."},
]

# ---------------------------------------------------------------- TAB 6: EXIT
EXIT = [
 {"q": r"A right triangle has sides of length $65$, $72$ and $97$. What is the sine of the angle across from the side of length $65$?", "opts": [r"$\dfrac{65}{97}$", r"$\dfrac{72}{97}$", r"$\dfrac{65}{72}$", r"$\dfrac{72}{65}$"], "correct": 0,
  "exp": r"The hypotenuse is the longest side, $97$. Sine is opposite over hypotenuse: $\dfrac{65}{97}$."},
 {"q": r"If $\sin(x^\circ) = \cos(48^\circ)$ and $0 < x < 90$, what is the value of $x$?", "opts": ["$42$", "$48$", "$132$", "$138$"], "correct": 0,
  "exp": r"The two acute angles add to $90$: $x = 90 - 48 = 42$."},
 {"q": r"An angle has a measure of $\dfrac{5\pi}{9}$ radians. What is its measure in degrees?", "opts": [r"$50^\circ$", r"$100^\circ$", r"$200^\circ$", r"$324^\circ$"], "correct": 1,
  "exp": r"Replace $\pi$ with $180^\circ$: $\dfrac{5 \cdot 180^\circ}{9} = 5 \cdot 20^\circ = 100^\circ$."},
]

# ---------------------------------------------------------------- PAGE COPY (placed by build())
TAB2_IDEA = r'The main idea behind these rules is simple: <strong>a trig ratio compares two sides of a right triangle, named from one acute angle.</strong> Each question asks you to find the angle, name the sides from it, and write the ratio that connects what you know to what you need.'
TOOLBAR = 'There is no time limit here. You can enter fractions as 7/3 or 2.333; both are accepted. Sections A to D use the starred rules, and section E covers the unstarred ones. Section F adds finding an angle from a ratio, which comes up less often. Once you feel comfortable, try responding without pausing for long.'
GAUNTLET_INTRO = r'Ten SAT-style questions in the two digital-test formats: four-choice multiple choice and student-produced response (type the number). They move from easier questions through medium to medium-hard at the end, and three include a figure. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. Before you compute, identify the question type: a ratio to read, a side to find, a sine equal to a cosine, or a change of units. Sketch a figure if none is provided. Desmos is available throughout the SAT Math section, so it is available here: the button in the corner opens it. It can evaluate a line such as $20\sin(37)$ once the calculator is set to degrees. Many of these questions give the ratio as a number, and for those a short equation may be quicker.'
CHALLENGE_INTRO = r'These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter later in a Math module. They ask you to combine rules: two triangles that share a side, a ratio with a scale factor, a triangle that has no right angle until you draw one. Work each one, then check it right away. Focus on understanding why each approach works, even when your first attempt needs adjusting. Questions marked <strong>&#9733; starred rule</strong> use the essential rules; the ones marked <em>extra</em> lean on the unstarred rules. One is tagged <em>geometry blend</em>: that pairing appears less often, so treat it as stretch practice.'
TAKEAWAY_PROMPT = r'Write one sentence you can use the next time a trigonometry question shows up. Make it an if-then. (Shape: “When a question sets a sine equal to a cosine, I ______ before I solve.”)'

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


# --- Rule 1: the three side names, from angle A
A, C, B = pt(0, 0), pt(4.8, 0), pt(4.8, 3.0)
FIGS['r_ratio'] = sized([-0.7, -1.0, 7.3, 3.7], alt='right triangle ABC with the right angle at C; from angle A, side BC is the opposite side, side AC is the adjacent side and side AB is the hypotenuse',
    segs=[seg(A, C), seg(C, B), seg(A, B)],
    rights=[dict(at=C, a=A, b=B)],
    arcs=[ang3(A, C, B, r=30)],
    pts=[lab(A, 'A', 200), lab(B, 'B', 60), lab(C, 'C', -45)],
    texts=[txt(pt(2.4, -0.42), 'adjacent', cls='g'), txt(pt(5.05, 1.5), 'opposite', cls='g', anc='start'), txt(pt(2.15, 1.75), 'hypotenuse', cls='g', anc='end')])

# --- Rule 3: the two acute angles of one right triangle
FIGS['r_co'] = sized([-0.9, -0.9, 5.6, 3.9], alt='right triangle ABC with the right angle at C; angle A measures x degrees and angle B measures 90 minus x degrees; side BC has length a, side AC has length b and the hypotenuse AB has length c',
    segs=[seg(A, C), seg(C, B), seg(A, B)],
    rights=[dict(at=C, a=A, b=B)],
    arcs=[ang3(A, C, B, 'x°', r=30, lr=46), ang3(B, A, C, '(90 − x)°', r=20, lr=54, dx=-9, dy=3)],
    sides=[side(A, C, 'b', -13), side(C, B, 'a', -13), side(A, B, 'c', 13)],
    pts=[lab(A, 'A', 200), lab(B, 'B', 60), lab(C, 'C', -45)])

# --- Rule 4: two similar right triangles, 5-12-13 and 10-24-26
A, C, B = pt(0, 0), pt(3.0, 0), pt(3.0, 1.25)
D, F, E = pt(4.7, 0), pt(10.7, 0), pt(10.7, 2.5)
FIGS['r_sim'] = sized([-0.8, -0.9, 11.7, 3.1], scale=29, alt='two similar right triangles; the smaller has sides 5, 12 and 13 and angle A across from the side of length 5; the larger has sides 10, 24 and 26 and angle D across from the side of length 10',
    segs=[seg(A, C), seg(C, B), seg(A, B), seg(D, F), seg(F, E), seg(D, E)],
    rights=[dict(at=C, a=A, b=B, s=7), dict(at=F, a=D, b=E, s=7)],
    arcs=[ang3(A, C, B, r=26), ang3(D, F, E, r=26)],
    sides=[side(A, C, '12', -13), side(C, B, '5', -11), side(A, B, '13', 12), side(D, F, '24', -13), side(F, E, '10', -13), side(D, E, '26', 12)],
    pts=[lab(A, 'A', 200), lab(D, 'D', 200)])

# --- Rule 7: the unit circle and the point at angle theta
O = pt(0, 0); P = pol(O, 50, 1.0); FOOT = pt(P[0], 0)
FIGS['r_unit'] = sized([-1.5, -1.45, 2.75, 1.45], scale=72, alt='the unit circle with center at the origin; a radius of length 1 makes an angle theta with the positive x-axis and meets the circle at the point with coordinates cosine theta, sine theta',
    circles=[dict(c=O, r=1.0)],
    segs=[seg(pt(-1.35, 0), pt(1.45, 0), 'thin'), seg(pt(0, -1.3), pt(0, 1.3), 'thin'), seg(O, P), seg(P, FOOT, 'dash')],
    arcs=[ang3(O, pt(1, 0), P, 'θ', r=20, lr=31)],
    sides=[side(O, P, '1', 12)],
    dots=[P],
    pts=[lab(pt(1.45, 0), 'x', 0, d=10), lab(pt(0, 1.3), 'y', 90, d=10)],
    texts=[txt(pt(P[0] + 0.12, P[1] + 0.12), '(cos θ, sin θ)', cls='g', anc='start')])

# --- Step 1: legs 21 and 20
A, C, B = pt(0, 0), pt(4.2, 0), pt(4.2, 4.0)
FIGS['s1'] = sized([-0.8, -0.85, 5.1, 4.7], alt='right triangle ABC with the right angle at C; side AC is 21 and side BC is 20',
    segs=[seg(A, C), seg(C, B), seg(A, B)],
    rights=[dict(at=C, a=A, b=B)],
    sides=[side(A, C, '21', -14), side(C, B, '20', -15)],
    pts=[lab(A, 'A', 200), lab(B, 'B', 60), lab(C, 'C', -45)])

# --- Practice 1: sides 48, 55 and 73, right angle at C
C, A, B = pt(0, 0), pt(4.4, 0), pt(0, 3.84)
FIGS['g1'] = sized([-1.0, -0.85, 5.2, 4.55], alt='right triangle ABC with the right angle at C; side AC is 55, side BC is 48 and side AB is 73',
    segs=[seg(C, A), seg(C, B), seg(A, B)],
    rights=[dict(at=C, a=A, b=B)],
    sides=[side(C, A, '55', -14), side(C, B, '48', 15), side(B, A, '73', 14)],
    pts=[lab(A, 'A', -20), lab(B, 'B', 110), lab(C, 'C', 225)])

# --- Practice 5: a 35 degree angle and the leg that touches it
A, C = pt(0, 0), pt(4.4, 0); B = pt(4.4, 4.4 * math.tan(math.radians(35)))
FIGS['g5'] = sized([-0.8, -0.85, 5.3, 3.8], alt='right triangle ABC with the right angle at C; the angle at A is 35 degrees and side AC is 12',
    segs=[seg(A, C), seg(C, B), seg(A, B)],
    rights=[dict(at=C, a=A, b=B)],
    arcs=[ang3(A, C, B, '35°', r=32, lr=50)],
    sides=[side(A, C, '12', -14)],
    pts=[lab(A, 'A', 200), lab(B, 'B', 60), lab(C, 'C', -45)])

# --- Practice 10: the altitude to the hypotenuse; cos A = 0.7 and BC = 30 (drawn to scale, 0.13 units for each 1)
U = 0.13; SIN_A = math.sqrt(1 - 0.7 ** 2); AC_LEN = 30 / SIN_A; AB_LEN = AC_LEN * 0.7
A, C = pt(0, 0), pt(AC_LEN * U, 0); B = pt(AB_LEN * 0.7 * U, AB_LEN * SIN_A * U); D = pt(B[0], 0)
FIGS['g10'] = sized([-0.8, -0.85, 6.3, 3.5], alt='right triangle ABC with the right angle at B and hypotenuse AC along the bottom; segment BD is drawn from B straight down to point D on side AC, making a right angle at D; side BC is 30',
    segs=[seg(A, C), seg(A, B), seg(B, C), seg(B, D)],
    rights=[dict(at=B, a=A, b=C, s=8), dict(at=D, a=B, b=C, s=8)],
    sides=[side(B, C, '30', 14)],
    pts=[lab(A, 'A', 200), lab(B, 'B', 90), lab(C, 'C', -20), lab(D, 'D', 270)])

# --- Challenge 1: a rectangle and a point E on side BC; tan(BAE) = 0.9 and tan(EDC) = 0.3 (drawn to scale)
W = 3.0; A, B, C, D = pt(0, 1.2 * W), pt(W, 1.2 * W), pt(W, 0), pt(0, 0); E = pt(W, 0.3 * W)
FIGS['c1'] = sized([-0.8, -0.8, 3.9, 4.4], alt='rectangle ABCD with A at the top left, B at the top right, C at the bottom right and D at the bottom left; point E is on side BC, closer to C; segments AE and DE are drawn',
    segs=[seg(A, B), seg(B, C), seg(C, D), seg(D, A), seg(A, E), seg(D, E)],
    dots=[E],
    pts=[lab(A, 'A', 135), lab(B, 'B', 45), lab(C, 'C', -45), lab(D, 'D', 225), lab(E, 'E', 0)])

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
    (o.polys || []).forEach(function(pl) { s += '<polygon class="' + (pl.cls || 'shade') + '" points="' + pl.pts.map(P).join(' ') + '"/>'; });
    (o.circles || []).forEach(function(c) { s += '<circle class="circ" cx="' + X(c.c[0]).toFixed(1) + '" cy="' + Y(c.c[1]).toFixed(1) + '" r="' + (c.r * sc).toFixed(1) + '"/>'; });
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
TIGHT_CSS = '@media (max-width: 480px) { table.cases.tight th { padding: 7px 4px; font-size: 10px; letter-spacing: 0; } table.cases.tight td { padding: 8px 4px; font-size: 13.5px; } table.cases.tight td.fname { font-size: 12px; } }'
N_FIGS = len(FIGS)


def build(out=OUT):
    html = series_links.strip(open(SRC, encoding='utf-8').read())          # the shell carries its own links between sheets; start from the bare shell
    html = re.sub(r'\s*<p style="font-size:14px; margin-top:10px;">Ready for the next topic\?.*?</p>', '', html, flags=re.S)

    # --- header / titles / footer
    html = replace_once(html, '<title>SAT Math: Linear Equations</title>', '<title>SAT Math: Trigonometry</title>')
    html = replace_once(html, '<h1>SAT Math: Linear Equations</h1>', '<h1>SAT Math: Trigonometry</h1>')
    html = replace_once(html, 'CONCEPT + DRILLS &bull; LINEAR EQUATIONS', 'CONCEPT + DRILLS &bull; TRIGONOMETRY')
    html = replace_once(html, 'SAT Math Series: Linear Equations', 'SAT Math Series: Trigonometry')
    html = replace_once(html, '>1. Linear Rules</button>', '>1. Trig Rules</button>')
    html = replace_once(html, '<h2>Linear rules</h2>', '<h2>Trigonometry rules</h2>')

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
        '<p style="font-size:14px; margin-top:10px;">For the exact values of sine, cosine and tangent at $30^\\circ$, $45^\\circ$ and $60^\\circ$, see <a href="' + SRT_URL + '" ' + A_STYLE + '>Special Right Triangles &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For the Pythagorean theorem and the angles of a triangle, see <a href="' + TRI_URL + '" ' + A_STYLE + '>Triangles &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For similar triangles and the scale factor, see <a href="' + SIM_URL + '" ' + A_STYLE + '>Similar Figures &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For calculator practice with degree mode, see Move 8 of <a href="' + DESMOS2_URL + '" ' + A_STYLE + '>SAT Desmos 2: Next Steps &#8594;</a></p>\n'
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
    html = replace_once(html, ".fig .sq { fill: none; stroke: #2D2D2D; stroke-width: 1.2; }", FIG_CSS + '\n' + SPACING_CSS + '\n' + TIGHT_CSS + '\n' + DZ_BADGE_CSS)

    # --- Skill Practice items can carry a figure; it sits between the question and the answer row
    html = replace_once(html, """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
                        """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")

    # --- results kit: carry each question's figure into the tutor report (practice, challenge and any Skill Practice rep that has one)
    html = replace_n(html, "stem: p.stem, trap: p.trap });", "stem: p.stem, fig: p.fig ? fig(p.fig) : '', trap: p.trap });", 2)
    html = replace_once(html, """'</b></span></div><div class="stem">' + r.i.stem + '</div>""", """'</b></span></div><div class="stem">' + (r.i.fig || '') + r.i.stem + '</div>""")
    html = replace_once(html, ": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")
    html = replace_once(html, "'.nw{white-space:nowrap}table.vtab{", "'" + (REPORT_FIG_CSS + SPACING_CSS.replace(' ', '')).replace('\\', '\\\\').replace("'", "\\'") + "' +\n        '.nw{white-space:nowrap}table.vtab{")

    # --- misc: storage key, last-starred-step hint, step count
    html = html.replace('sat-linear-sheet:rule', 'sat-trigonometry-sheet:rule')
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
TAG_SOURCE = 'sat-math-trigonometry'
TAG_TITLE = 'SAT Math 17: Trigonometry'
TAG_DIFFICULTY = {
    'medium': 'Q4 Q5 Q7 F16 F17 F18 F22 F24 F26 F27 F28 F29 F30 X3',
}
_EQUAL = 'Set the two angles equal. A sine equals a cosine when the angles add to 90°.'
_180 = 'Used 180° where the two angles add to 90°.'
_RATIO = 'Mixed up which ratio is which (SOH CAH TOA).'
_PLUS = 'signs.quadrant-sign-dropped'
TAGS = {
    'Q1': 'trig-ratio-from-sides',
    'Q2': 'trig-find-side',
    'Q3': 'trig-cofunction-solve',
    'Q4': 'similar-trig-ratios',
    'Q5': 'radian-degree-convert',
    'Q6': 'trig-pythagorean-identity',
    'Q7': 'unit-circle-values',
    'F1': 'trig-ratio-from-sides',
    'F2': 'trig-ratio-from-sides',
    'F3': 'trig-ratio-from-sides',
    'F4': ('trig-ratio-from-sides', {'A': ('formula', _RATIO + ' Sine is opposite over hypotenuse.'),
            'C': ('formula', _RATIO + ' Tangent is opposite over adjacent.'),
            'D': ('formula', _RATIO)}),
    'F5': ('trig-ratio-from-sides', {'A': ('formula', _RATIO + ' Sine uses the hypotenuse.'),
            'B': ('formula', _RATIO + ' Cosine uses the hypotenuse.'),
            'D': ('formula', _RATIO + ' Tangent uses the two legs.')}),
    'F6': 'trig-ratio-from-sides',
    'F7': 'trig-find-side',
    'F8': 'trig-find-side',
    'F9': 'trig-find-side',
    'F10': 'trig-find-side',
    'F11': 'trig-find-side',
    'F12': 'trig-find-side',
    'F13': 'trig-cofunction-solve',
    'F14': 'trig-cofunction-solve',
    'F15': ('trig-cofunction', {'B': ('formula.sin-cos-complement', _EQUAL),
            'C': ('formula', 'Took the complement but kept the sine.'),
            'D': ('formula', _180)}),
    'F16': 'trig-cofunction-solve',
    'F17': 'trig-cofunction',
    'F18': ('trig-cofunction-solve', {'A': ('formula.sin-cos-complement', _EQUAL),
            'C': ('formula', _180),
            'D': ('formula', 'Took the difference of the angles as 90°, not the sum.')}),
    'F19': ('radian-degree-convert', {'A': ('formula', 'Took 180° as a quarter of a circle.'),
            'C': ('formula', 'Took 180° as a full circle.'),
            'D': ('procedure', 'Multiplied by π without dividing by 180.')}),
    'F20': ('radian-degree-convert', {'A': ('formula', 'Took 90° as π/4, which is 45°.'),
            'B': ('formula', 'Took 90° as π/3, which is 60°.'),
            'D': ('formula', 'Took 90° as π, which is 180°.')}),
    'F21': 'radian-degree-convert',
    'F22': 'radian-degree-convert',
    'F23': 'radian-degree-convert',
    'F24': 'radian-degree-convert',
    'F25': 'trig-pythagorean-identity',
    'F26': 'trig-ratio-to-ratio',
    'F27': ('trig-pythagorean-identity', {'A': ('procedure', 'Dropped the factor 3 after using the identity.'),
            'C': ('procedure', 'Added the two coefficients, 3 + 3.'),
            'D': ('procedure', 'Multiplied the two coefficients, 3 x 3.')}),
    'F28': ('unit-circle-values', {'A': (_PLUS, 'Took both signs as positive, as in Quadrant I.'),
            'C': ('concept', 'Swapped the signs: cosine follows x and sine follows y.'),
            'D': ('concept', 'Took both signs as negative. In Quadrant II, y is positive.')}),
    'F29': 'unit-circle-values',
    'F30': ('unit-circle-values', {'A': ('formula.special-triangle-sides-misplaced', 'Used √3/2, the cosine of 30°, for the sine.'),
            'C': (_PLUS, 'Missed that y is negative in Quadrant IV.'),
            'D': (_PLUS, 'Used the cosine of 30° and missed the negative sign.')}),
    'F31': ('trig-find-angle', {'B': ('formula.trig-ratio-mixed-up', _RATIO + ' Opposite over hypotenuse is the sine.'),
            'C': ('formula.trig-ratio-mixed-up', _RATIO + ' Tangent uses the two legs.'),
            'D': ('concept', 'Took the sine of the ratio. The inverse sine turns a ratio into an angle.')}),
    'F32': 'trig-find-angle',
    'F33': 'trig-find-angle',
    'P1': ('trig-ratio-from-sides', {'A': ('concept.trig-sides-mislabeled', 'Named the sides from angle A and used the hypotenuse.'),
            'B': ('formula', 'Gave sin B. Tangent uses the two legs, not the hypotenuse.'),
            'C': ('concept.trig-sides-mislabeled', 'Gave tan A: named the sides from the other acute angle.')}),
    'P2': 'trig-cofunction-solve',
    'P3': ('radian-degree-convert', {'A': ('formula', 'Divided by 360, not 180.'),
            'C': ('formula.conversion-reversed', 'Turned the fraction over: 180/144.'),
            'D': ('formula', 'Divided by 90, not 180.')}),
    'P4': 'trig-find-side',
    'P5': ('trig-find-side', {'A': ('concept', 'Treated the leg AC as the hypotenuse.', 'gap:trig-name-sides'),
            'B': ('concept', 'Treated the leg AC as the hypotenuse.', 'gap:trig-name-sides'),
            'D': ('procedure.multiply-divide-reversed', 'Divided by tan 35° where the equation multiplies.')}),
    'P6': 'trig-cofunction-solve',
    'P7': 'radian-degree-convert',
    'P8': ('similar-trig-ratios', {'A': ('formula', 'Gave sin A, opposite over hypotenuse, not the cosine.'),
            'C': ('procedure', 'Applied the scale factor 3 to the bottom of the ratio only.'),
            'D': ('procedure', 'Applied the scale factor 3 to the top of the ratio only.')}),
    'P9': ('trig-cofunction', {'A': ('formula', 'Took sin y as equal to sin x. The sine of one acute angle is the cosine of the other.'),
            'B': ('unclassified', 'No common path to 13/84 found.'),
            'C': ('procedure', 'Subtracted 13 from 85 for the third side.', 'gap:pythagorean-find-leg')}),
    'P10': 'trig-find-side',
    'C1': 'trig-find-side',
    'C2': 'trig-find-side',
    'C3': 'radian-degree-convert',
    'C4': 'trig-find-side',
    'C5': 'trig-pythagorean-identity',
    'C6': ('unit-circle-values', {'A': (_PLUS, 'Chose an angle whose sine is +√3/2, outside the interval.'),
            'B': ('misread.missed-condition', 'Same sine, but 240° is in Quadrant III, outside the interval.'),
            'D': ('formula.special-triangle-sides-misplaced', '330° is in the interval, but its sine is -1/2.')}),
    'X1': ('trig-ratio-from-sides', {'B': ('concept.trig-sides-mislabeled', 'Gave the cosine: named the sides from the other angle.'),
            'C': ('formula', 'Gave the tangent: divided by the other leg, not the hypotenuse.'),
            'D': ('concept.trig-sides-mislabeled', 'Gave the tangent of the other angle.')}),
    'X2': ('trig-cofunction-solve', {'B': ('formula.sin-cos-complement', _EQUAL),
            'C': ('formula', _180),
            'D': ('formula', 'Added 90 to 48 where it is subtracted from 90.')}),
    'X3': ('radian-degree-convert', {'A': ('arithmetic', 'Took 180/9 as 10.'),
            'C': ('arithmetic', 'Took 180/9 as 40.'),
            'D': ('formula.conversion-reversed', 'Turned the fraction over: 9 x 180/5.')}),
}
# ---------------------------------------------------------------- END OF TAGS


if __name__ == '__main__':
    build(sys.argv[1] if len(sys.argv) > 1 else OUT)
