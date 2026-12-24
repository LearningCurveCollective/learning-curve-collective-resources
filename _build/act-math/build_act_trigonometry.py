#!/usr/bin/env python3
"""Builds ACT-Math-Trigonometry.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_trigonometry.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, geometry-figure renderer, calculator panel and results kit, and swaps in
ACT content, the same way build_act_algebra_functions.py does. Every swap asserts that it matched, so a
drifted shell fails loudly. Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_trigonometry.py imports this file and recomputes the answer key and the figures.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links

TITLE = 'ACT Math: Trigonometry'
KEY = 'act-trigonometry-sheet:rule'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINK = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'
PI = math.pi


def nw(s):
    """Keep a formula together with the punctuation that follows it, or with the rest of a hyphenated word such as x-axis."""
    def keep(m_):                                              # every formula is matched whole, so a match never starts at a closing dollar sign
        if not m_.group(2) or len(m_.group(1)) > 30:           # long formulas (more than 28 characters between the dollar signs) may wrap on a phone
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


# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Trigonometry questions on the ACT Math test draw on a short list of skills: the three ratios in a right '
    r'triangle, using a ratio to find a side or an angle, moving from one ratio to the others, the exact values at $30^\circ$, '
    r'$45^\circ$ and $60^\circ$, and the unit circle. Two less common skills complete the list: reading the graph of a sine or cosine '
    r'function, and the law of sines and the law of cosines. The ACT Math test does not come with a formula sheet, so the starred rules '
    r'are worth knowing from memory. As you practice, start by identifying the question type. Then decide whether a sketch, an exact '
    r'value or a calculator makes more sense, and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Sine, cosine and tangent in a right triangle',
           'Each ratio compares two sides of a right triangle, and the sides are named from the angle you are using. The hypotenuse '
           'is across from the right angle. The opposite side is across from your angle, and the adjacent side is the leg that '
           'touches it. If you switch to the other acute angle, opposite and adjacent trade places.',
           figslot('r_soh')
           + '<div class="fbox">\n'
           + frow('sine', r'$\sin\theta = \dfrac{\text{opposite}}{\text{hypotenuse}}$')
           + frow('cosine', r'$\cos\theta = \dfrac{\text{adjacent}}{\text{hypotenuse}}$')
           + frow('tangent', r'$\tan\theta = \dfrac{\text{opposite}}{\text{adjacent}}$')
           + frow('memory aid', 'SOH-CAH-TOA: <strong>S</strong>ine is <strong>O</strong>pposite over <strong>H</strong>ypotenuse, '
                                '<strong>C</strong>osine is <strong>A</strong>djacent over <strong>H</strong>ypotenuse, '
                                '<strong>T</strong>angent is <strong>O</strong>pposite over <strong>A</strong>djacent')
           + frow('the other acute angle', r'if $A$ and $B$ are the two acute angles of a right triangle, $\sin A = \cos B$ and $\cos A = \sin B$')
           + frow('complementary angles', r'two angles that add to $90^\circ$ are complements. The sine of an angle equals the cosine of its complement: $\sin x^\circ = \cos(90 - x)^\circ$ and $\cos x^\circ = \sin(90 - x)^\circ$')
           + '</div>\n'
           + ex('A', r'A right triangle has sides $3$, $4$ and $5$. For the angle $\theta$ across from the side of length $3$: $\sin\theta = \dfrac{3}{5}$, $\cos\theta = \dfrac{4}{5}$ and $\tan\theta = \dfrac{3}{4}$.')
           + ex('B', r'For the other acute angle of the same triangle, the side of length $4$ is the opposite side. Its sine is $\dfrac{4}{5}$, its cosine is $\dfrac{3}{5}$ and its tangent is $\dfrac{4}{3}$.')
           + ex('C', r'When only two sides are given, find the third side first. A right triangle with legs $11$ and $60$ has a hypotenuse of $\sqrt{121 + 3{,}600} = \sqrt{3{,}721} = 61$. For the angle across from the side of length $11$, the cosine is $\dfrac{60}{61}$.')
           + ex('D', r'The angles $32^\circ$ and $58^\circ$ add to $90^\circ$, so $\sin 32^\circ = \cos 58^\circ$. In the same way, if $\cos 23^\circ = \sin k^\circ$ and $k^\circ$ is an acute angle, then $k = 90 - 23 = 67$.')
           + note(r'A ratio depends on the angle, not on the size of the triangle. Triangles with sides $3$, $4$, $5$ and $30$, $40$, $50$ have the same angles, so they have the same sine, cosine and tangent values.'))
    + rule(2, 'Finding a side or an angle',
           r'When a right triangle gives you one acute angle and one side, a ratio gives you another side. Choose the ratio that '
           r'connects the side you know with the side you want, write the equation, and solve it. In ACT-style questions the '
           r'answer choices are often expressions such as $18\tan 35^\circ$, so you may not need a decimal.',
           figslot('r_elev')
           + '<div class="fbox">\n'
           + frow('choose the ratio', 'label the side you know and the side you want as opposite, adjacent or hypotenuse, then pick the ratio that uses both')
           + frow('unknown on top', r'$\sin 40^\circ = \dfrac{x}{20}$ gives $x = 20\sin 40^\circ$ &nbsp; (multiply)')
           + frow('unknown on the bottom', r'$\sin 25^\circ = \dfrac{9}{x}$ gives $x = \dfrac{9}{\sin 25^\circ}$ &nbsp; (divide)')
           + frow('an unknown angle', r'$\tan\theta = \dfrac{7}{10}$ gives $\theta = \tan^{-1}\left(\dfrac{7}{10}\right)$ &nbsp; (the inverse function returns the angle)')
           + frow('elevation and depression', 'both angles are measured from a horizontal line: up for elevation, down for depression')
           + '</div>\n'
           + ex('A', r'A right triangle has a hypotenuse of $20$ and a $40^\circ$ angle. The side opposite that angle is $20\sin 40^\circ$, which is about $12.9$.')
           + ex('B', r'The side adjacent to a $35^\circ$ angle has length $18$. The opposite side satisfies $\tan 35^\circ = \dfrac{x}{18}$, so $x = 18\tan 35^\circ$, which is about $12.6$.')
           + ex('C', r'The side opposite a $25^\circ$ angle has length $9$. The hypotenuse satisfies $\sin 25^\circ = \dfrac{9}{x}$, so $x = \dfrac{9}{\sin 25^\circ}$, which is about $21.3$.')
           + ex('D', r'A right triangle has legs $7$ and $10$. The angle across from the side of length $7$ is $\tan^{-1}\left(\dfrac{7}{10}\right)$, which is about $35^\circ$.')
           + note(r'Before you use a calculator, check its angle mode. An angle in degrees needs degree mode. In the Desmos graphing calculator, Graph Settings (the wrench icon) switches between radians and degrees. In the figure, the angle of elevation from the ground and the angle of depression from the top are equal, because the two horizontal lines are parallel.'))
    + rule(3, 'From one ratio to the others',
           'One ratio is enough to find the others. Sketch a right triangle, put the two numbers of the ratio on the correct sides, '
           'and use the Pythagorean theorem to find the third side. Then read the ratio you need from the sketch. Two identities '
           'do the same work with algebra.',
           '<div class="fbox">\n'
           + frow('sketch a triangle', r'$\sin\theta = \dfrac{9}{41}$ means opposite $9$ and hypotenuse $41$; then $a^2 + b^2 = c^2$ gives the third side')
           + frow('tangent identity', r'$\tan\theta = \dfrac{\sin\theta}{\cos\theta}$')
           + frow('Pythagorean identity', r'$\sin^2\theta + \cos^2\theta = 1$')
           + frow('reciprocal functions', r'$\csc\theta = \dfrac{1}{\sin\theta}$, &nbsp; $\sec\theta = \dfrac{1}{\cos\theta}$, &nbsp; $\cot\theta = \dfrac{1}{\tan\theta}$')
           + '</div>\n'
           + ex('A', r'For an acute angle $\theta$, $\sin\theta = \dfrac{9}{41}$. The adjacent side is $\sqrt{41^2 - 9^2} = \sqrt{1{,}600} = 40$, so $\cos\theta = \dfrac{40}{41}$ and $\tan\theta = \dfrac{9}{40}$.')
           + ex('B', r'For an acute angle $\theta$, $\tan\theta = \dfrac{2}{3}$. With opposite $2$ and adjacent $3$, the hypotenuse is $\sqrt{4 + 9} = \sqrt{13}$, so $\sin\theta = \dfrac{2}{\sqrt{13}} = \dfrac{2\sqrt{13}}{13}$.')
           + ex('C', r'If $\sin\theta = \dfrac{5}{13}$, then $\cos^2\theta = 1 - \dfrac{25}{169} = \dfrac{144}{169}$, so $\cos\theta$ is $\dfrac{12}{13}$ or $-\dfrac{12}{13}$. Rule 5 shows how the quadrant decides the sign.')
           + ex('D', r'$\dfrac{\sin^2 x + \cos^2 x}{\cos x} = \dfrac{1}{\cos x} = \sec x$.')
           + note(r'The notation $\sin^2\theta$ means $(\sin\theta)^2$: find the sine first, then square it. The reciprocal functions appear less often. When one does, rewrite it with sine, cosine or tangent first.'))
    + rule(4, 'Exact values and radians',
           r'Two right triangles give exact values at $30^\circ$, $45^\circ$ and $60^\circ$. Answer choices often keep these exact forms, '
           r'such as $\dfrac{\sqrt{3}}{2}$, so a decimal from a calculator may not match a choice directly. Angles also appear in '
           r'radians: $\pi$ radians is the same angle as $180^\circ$.',
           '<div class="fig-row">' + figslot('r_45').strip('\n') + figslot('r_30').strip('\n') + '</div>\n'
           + table(['Angle', 'Radians', 'sine', 'cosine', 'tangent'], [
               [r'$0^\circ$', '$0$', '$0$', '$1$', '$0$'],
               [r'$30^\circ$', r'$\dfrac{\pi}{6}$', r'$\dfrac{1}{2}$', r'$\dfrac{\sqrt{3}}{2}$', r'$\dfrac{\sqrt{3}}{3}$'],
               [r'$45^\circ$', r'$\dfrac{\pi}{4}$', r'$\dfrac{\sqrt{2}}{2}$', r'$\dfrac{\sqrt{2}}{2}$', '$1$'],
               [r'$60^\circ$', r'$\dfrac{\pi}{3}$', r'$\dfrac{\sqrt{3}}{2}$', r'$\dfrac{1}{2}$', r'$\sqrt{3}$'],
               [r'$90^\circ$', r'$\dfrac{\pi}{2}$', '$1$', '$0$', 'undefined']])
           + '<div class="fbox">\n'
           + frow('degrees to radians', r'multiply by $\dfrac{\pi}{180}$: &nbsp; $150^\circ = \dfrac{150\pi}{180} = \dfrac{5\pi}{6}$')
           + frow('radians to degrees', r'multiply by $\dfrac{180}{\pi}$: &nbsp; $\dfrac{3\pi}{4} = \dfrac{3(180^\circ)}{4} = 135^\circ$')
           + frow('a pattern for sine', r'at $0^\circ$, $30^\circ$, $45^\circ$, $60^\circ$, $90^\circ$ the sine is $\dfrac{\sqrt{0}}{2}$, $\dfrac{\sqrt{1}}{2}$, $\dfrac{\sqrt{2}}{2}$, $\dfrac{\sqrt{3}}{2}$, $\dfrac{\sqrt{4}}{2}$; the cosine is the same list in reverse')
           + '</div>\n'
           + ex('A', r'A right triangle has a $30^\circ$ angle and a hypotenuse of $14$. The side opposite the $30^\circ$ angle is $14\sin 30^\circ = 7$, and the side adjacent to it is $14\cos 30^\circ = 7\sqrt{3}$.')
           + ex('B', r'$240^\circ = \dfrac{240\pi}{180} = \dfrac{4\pi}{3}$ radians, and $\dfrac{2\pi}{5}$ radians is $\dfrac{2(180^\circ)}{5} = 72^\circ$.')
           + ex('C', r'$\sin\dfrac{\pi}{3} = \sin 60^\circ = \dfrac{\sqrt{3}}{2}$. Convert to degrees first if that is easier to picture.')
           + note(r'The tangent of $90^\circ$ is undefined because it would divide by $\cos 90^\circ = 0$. In the figure, each triangle is drawn with its shortest side equal to $1$. Want more practice with these two triangles? <a href="' + SITE + 'test-prep/sat/SAT-Math-4B-Special-Right-Triangles.html" ' + LINK + '>Open SAT Math: Special Right Triangles &#8594;</a>'))
    + rule(5, 'The unit circle and the four quadrants',
           r'The unit circle has its center at the origin and a radius of $1$. Measure an angle counterclockwise from the positive '
           r'$x$-axis. The second side of the angle, called the terminal side, meets the circle at the point $(\cos\theta, \sin\theta)$. '
           r'This definition works for an angle of any size, and it shows the sign of each function in each quadrant.',
           figslot('r_unit')
           + table(['Quadrant', 'Angles', 'sine', 'cosine', 'tangent'], [
               ['I', r'$0^\circ$ to $90^\circ$', 'positive', 'positive', 'positive'],
               ['II', r'$90^\circ$ to $180^\circ$', 'positive', 'negative', 'negative'],
               ['III', r'$180^\circ$ to $270^\circ$', 'negative', 'negative', 'positive'],
               ['IV', r'$270^\circ$ to $360^\circ$', 'negative', 'positive', 'negative']])
           + '<div class="fbox">\n'
           + frow('coordinates', r'$x = \cos\theta$ and $y = \sin\theta$, so $\tan\theta = \dfrac{y}{x}$')
           + frow('reference angle', r'the acute angle between the terminal side and the $x$-axis; it gives the size of each value, and the quadrant gives the sign')
           + frow('on the axes', r'at $0^\circ$, $90^\circ$, $180^\circ$ and $270^\circ$ the point is $(1, 0)$, $(0, 1)$, $(-1, 0)$ and $(0, -1)$')
           + frow('size limit', r'$\sin\theta$ and $\cos\theta$ are between $-1$ and $1$ for every angle')
           + '</div>\n'
           + ex('A', r'$150^\circ$ is in quadrant II, and its reference angle is $180^\circ - 150^\circ = 30^\circ$. So $\sin 150^\circ = \dfrac{1}{2}$ and $\cos 150^\circ = -\dfrac{\sqrt{3}}{2}$.')
           + ex('B', r'$225^\circ$ is in quadrant III, and its reference angle is $225^\circ - 180^\circ = 45^\circ$. So $\sin 225^\circ = -\dfrac{\sqrt{2}}{2}$, $\cos 225^\circ = -\dfrac{\sqrt{2}}{2}$ and $\tan 225^\circ = 1$.')
           + ex('C', r'If $\cos\theta = -\dfrac{3}{5}$ and $\theta$ is in quadrant III, sketch a triangle with adjacent $3$ and hypotenuse $5$. The opposite side is $4$. In quadrant III the sine is negative and the tangent is positive: $\sin\theta = -\dfrac{4}{5}$ and $\tan\theta = \dfrac{4}{3}$.')
           + ex('D', r'$\dfrac{5\pi}{3}$ radians is $300^\circ$, in quadrant IV, with a reference angle of $60^\circ$. So $\cos\dfrac{5\pi}{3} = \dfrac{1}{2}$ and $\sin\dfrac{5\pi}{3} = -\dfrac{\sqrt{3}}{2}$.')
           + note('A memory aid for the signs: All Students Take Calculus. In quadrant I, <strong>A</strong>ll three functions are positive. In quadrant II only the <strong>S</strong>ine is positive, in quadrant III only the <strong>T</strong>angent, and in quadrant IV only the <strong>C</strong>osine.'))
    + rule(6, 'Graphs of sine and cosine',
           r'The graphs of $y = \sin x$ and $y = \cos x$ are waves that repeat every $2\pi$ and stay between $-1$ and $1$. '
           r'In $y = a\sin(bx) + d$ and $y = a\cos(bx) + d$, each number changes one feature of the wave.',
           figslot('r_graph')
           + '<div class="fbox">\n'
           + frow('amplitude', r'$|a|$: the distance from the midline to a maximum')
           + frow('period', r'$\dfrac{2\pi}{|b|}$: the length of one full cycle (with $x$ in degrees, $\dfrac{360^\circ}{|b|}$)')
           + frow('midline', r'the horizontal line $y = d$')
           + frow('maximum and minimum', r'$d + |a|$ and $d - |a|$')
           + frow('sine or cosine', r'at $x = 0$ the graph of $y = a\sin(bx) + d$ is on its midline; the graph of $y = a\cos(bx) + d$ is at a maximum when $a$ is positive')
           + '</div>\n'
           + ex('A', r'$y = 4\cos(6x) - 1$ has amplitude $4$, period $\dfrac{2\pi}{6} = \dfrac{\pi}{3}$ and midline $y = -1$. Its maximum is $-1 + 4 = 3$ and its minimum is $-1 - 4 = -5$.')
           + ex('B', r'$y = \sin\left(\dfrac{x}{2}\right)$ has $b = \dfrac{1}{2}$, so its period is $\dfrac{2\pi}{1/2} = 4\pi$.')
           + ex('C', r'A wave has a maximum of $9$ and a minimum of $1$. Its midline is $y = \dfrac{9 + 1}{2} = 5$ and its amplitude is $\dfrac{9 - 1}{2} = 4$.')
           + note(r'In the figure, $y = 3\sin(2x)$ is three times as tall as $y = \sin x$, and it completes two cycles in the space where $y = \sin x$ completes one. A negative $a$ reflects the wave over its midline, and the amplitude stays positive: $y = -2\sin x$ has amplitude $2$.'),
           star=False)
    + rule(7, 'The law of sines and the law of cosines',
           r'These two laws work in any triangle, including a triangle with no right angle. Label the angles $A$, $B$ and $C$, and '
           r'label the side across from each angle with the matching lowercase letter. The law of sines pairs each side with the '
           r'angle across from it. The law of cosines connects three sides and one angle.',
           figslot('r_laws')
           + '<div class="fbox">\n'
           + frow('law of sines', r'$\dfrac{a}{\sin A} = \dfrac{b}{\sin B} = \dfrac{c}{\sin C}$')
           + frow('law of cosines', r'$c^2 = a^2 + b^2 - 2ab\cos C$')
           + frow('use the law of sines', 'when you know a side and the angle across from it, plus one more angle or side')
           + frow('use the law of cosines', 'when you know two sides and the angle between them, or all three sides')
           + frow('area', r'$\text{area} = \dfrac{1}{2}ab\sin C$, for two sides and the angle between them')
           + '</div>\n'
           + ex('A', r'In triangle $ABC$, $A = 30^\circ$, $B = 45^\circ$ and $a = 10$. Then $\dfrac{b}{\sin 45^\circ} = \dfrac{10}{\sin 30^\circ}$, so $b = \dfrac{10\sin 45^\circ}{\sin 30^\circ} = 10\sqrt{2}$.')
           + ex('B', r'Two sides of a triangle are $5$ and $8$, and the angle between them is $60^\circ$. The third side satisfies $c^2 = 5^2 + 8^2 - 2(5)(8)\cos 60^\circ$. Since $\cos 60^\circ = \dfrac{1}{2}$, this is $c^2 = 89 - 40 = 49$, so $c = 7$.')
           + ex('C', r'Two sides of a triangle are $6$ and $10$, and the angle between them is $30^\circ$. The area is $\dfrac{1}{2}(6)(10)\sin 30^\circ = 15$.')
           + note(r'ACT questions that need one of these laws have often printed it in a note with the question. Read the note, then match its letters to your triangle: each side goes with the angle across from it. When $C = 90^\circ$, $\cos C = 0$ and the law of cosines becomes the Pythagorean theorem.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'naming the sides from the other angle', r'Opposite and adjacent depend on the angle you are using. In a right triangle with legs $16$ and $63$, the side of length $16$ is opposite one acute angle and adjacent to the other. Mark the angle first, then label the sides.')
    + mistake(2, 'writing a ratio upside down', r'$\dfrac{36}{85}$ and $\dfrac{85}{36}$ are different numbers, and only the first can be a sine. The hypotenuse is the longest side, so a sine or cosine greater than $1$ is a sign that the ratio is upside down.')
    + mistake(3, 'multiplying when the unknown is on the bottom', r'If $\sin 25^\circ = \dfrac{9}{x}$, then $x = \dfrac{9}{\sin 25^\circ}$, which is about $21.3$. The product $9\sin 25^\circ$ is about $3.8$. The hypotenuse is longer than either leg, so $3.8$ is too short to be the answer.')
    + mistake(4, 'using radian mode for an angle in degrees', r'In radian mode a calculator reads $\sin(30)$ as the sine of $30$ radians and shows about $-0.988$. In degree mode it shows $0.5$. Check the mode before you compute.')
    + mistake(5, 'leaving off a negative sign', r'$\cos 120^\circ$ is $-\dfrac{1}{2}$, not $\dfrac{1}{2}$. The reference angle, $60^\circ$, gives the size. The quadrant gives the sign, and the cosine is negative in quadrant II.')
    + mistake(6, 'reading the period straight from the equation', r'$y = \sin(10x)$ has period $\dfrac{2\pi}{10} = \dfrac{\pi}{5}$, not $10$ and not $20\pi$. A larger $b$ fits more cycles into the same space, so each cycle is shorter.')
    + mistake(7, 'adding sine and cosine in place of their squares', r'The identity is $\sin^2\theta + \cos^2\theta = 1$. At $30^\circ$ the squares are $\dfrac{1}{4}$ and $\dfrac{3}{4}$, which add to $1$, while $\sin 30^\circ + \cos 30^\circ$ is about $1.37$.')
    + mistake(8, 'stopping one step early', 'After you find a side or a ratio, reread the question. It may ask for a different side, for the height above the ground, or for an expression in place of a decimal.')
)
RULES = nw(RULES)

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Sine, cosine and tangent in a right triangle',
         rule=r'$\sin = \dfrac{\text{opp}}{\text{hyp}}$ &nbsp;·&nbsp; $\cos = \dfrac{\text{adj}}{\text{hyp}}$ &nbsp;·&nbsp; $\tan = \dfrac{\text{opp}}{\text{adj}}$',
         say='When a figure gives two sides, find the third side before you write a ratio. Then mark the angle the question names, and label the three sides from that angle.',
         fig='s1',
         prob=r'In right triangle $ABC$ shown above, the right angle is at $C$, $AC = 21$ and $BC = 20$. What are the values of $\sin A$, $\cos A$ and $\tan A$?',
         sol=r'<strong>Given:</strong> legs $AC = 21$ and $BC = 20$, with the right angle at $C$.<br><strong>Step 1: find the hypotenuse.</strong> $AB = \sqrt{21^2 + 20^2} = \sqrt{841} = 29$.<br><strong>Step 2: label the sides from angle $A$.</strong> The opposite side is $BC = 20$, and the adjacent side is $AC = 21$.<br><strong>Step 3: write the ratios.</strong> $\sin A = \dfrac{20}{29}$, $\cos A = \dfrac{21}{29}$ and $\tan A = \dfrac{20}{21}$.',
         trap=r'Using $21$ as the opposite side. Side $\overline{AC}$ touches angle $A$, so it is the adjacent side. The opposite side is the leg that does not touch the angle: $\overline{BC}$.',
         micro=dict(q=r'In the same triangle, $\sin B =$', accept=['21/29', '0.724', '.724'],
                    exp=r'From angle $B$, the opposite side is $AC = 21$ and the hypotenuse is $29$, so $\sin B = \dfrac{21}{29}$. That equals $\cos A$, because $A$ and $B$ are the two acute angles of one right triangle.')),
    dict(ess=True, name='Rule 2: Finding a side or an angle',
         rule='label the side you know and the side you want &nbsp;·&nbsp; choose the ratio that uses both',
         say='Start an elevation question with a sketch. The horizontal distance and the height are the legs, and the angle of elevation is at the observer. Then choose the ratio that connects the side you know with the side you want.',
         fig='s2',
         prob=r'From a point on level ground $60$ feet from the base of a flagpole, the angle of elevation to the top of the flagpole is $28^\circ$. Which expression gives the height of the flagpole, in feet? What is the height to the nearest foot?',
         sol=r'<strong>Given:</strong> the adjacent side is $60$ feet and the angle is $28^\circ$. The height $h$ is the opposite side.<br><strong>Step 1: choose the ratio.</strong> Opposite and adjacent call for the tangent: $\tan 28^\circ = \dfrac{h}{60}$.<br><strong>Step 2: solve.</strong> $h = 60\tan 28^\circ$.<br><strong>Step 3: compute.</strong> In degree mode, $60\tan 28^\circ \approx 60(0.532) \approx 31.9$, so the flagpole is about $32$ feet tall.',
         trap=r'Writing $\dfrac{60}{\tan 28^\circ}$, which is about $113$ feet. The height is on top of the ratio, so you multiply. A size check helps: an angle of elevation less than $45^\circ$ means the height is less than the distance along the ground.',
         micro=dict(mc=True, q=r'A ramp rises $4$ feet and makes an $11^\circ$ angle with the level ground. Which expression gives the length of the ramp, in feet?',
                    opts=[r'$4\sin 11^\circ$', r'$\dfrac{4}{\sin 11^\circ}$', r'$4\tan 11^\circ$', r'$\dfrac{4}{\cos 11^\circ}$'], correct=1,
                    exp=r'The rise, $4$, is opposite the $11^\circ$ angle, and the ramp is the hypotenuse. So $\sin 11^\circ = \dfrac{4}{x}$ and $x = \dfrac{4}{\sin 11^\circ}$, which is about $21$ feet.')),
    dict(ess=True, name='Rule 3: From one ratio to the others',
         rule=r'sketch the triangle &nbsp;·&nbsp; $a^2 + b^2 = c^2$ &nbsp;·&nbsp; read the new ratio',
         say='When a question gives one ratio and asks for another, you do not need the angle itself. Sketch a right triangle that fits the given ratio, find the missing side, and read the ratio you need.',
         prob=r'For an acute angle $\theta$, $\tan\theta = \dfrac{35}{12}$. What is the value of $\cos\theta$?',
         sol=r'<strong>Given:</strong> $\tan\theta = \dfrac{35}{12}$, so the opposite side is $35$ and the adjacent side is $12$.<br><strong>Step 1: find the hypotenuse.</strong> $\sqrt{35^2 + 12^2} = \sqrt{1{,}369} = 37$.<br><strong>Step 2: read the cosine.</strong> $\cos\theta = \dfrac{\text{adjacent}}{\text{hypotenuse}} = \dfrac{12}{37}$.',
         trap=r'Answering $\dfrac{35}{37}$, which is $\sin\theta$, or $\dfrac{12}{35}$, which is the reciprocal of the tangent. Label the sketch with the words opposite, adjacent and hypotenuse before you read a ratio from it.',
         micro=dict(q=r'For an acute angle $\theta$, $\sin\theta = \dfrac{39}{89}$. Then $\cos\theta =$', accept=['80/89', '0.899', '.899', '0.898', '.898'],
                    exp=r'Opposite $39$ and hypotenuse $89$ give an adjacent side of $\sqrt{89^2 - 39^2} = \sqrt{6{,}400} = 80$, so $\cos\theta = \dfrac{80}{89}$.')),
    dict(ess=True, name='Rule 4: Exact values and radians',
         rule=r'$\sin 60^\circ = \dfrac{\sqrt{3}}{2}$ &nbsp;·&nbsp; $\cos 60^\circ = \dfrac{1}{2}$ &nbsp;·&nbsp; $\pi$ radians $= 180^\circ$',
         say=r'When a triangle has a $30^\circ$, $45^\circ$ or $60^\circ$ angle, the answer choices usually keep the square roots. Use the exact value of the ratio in place of a decimal.',
         fig='s4',
         prob=r'In the right triangle shown above, one acute angle measures $60^\circ$ and the hypotenuse is $18$ centimeters long. What is the exact value of $x$, the length of the side opposite the $60^\circ$ angle? What is the length of the third side?',
         sol=r'<strong>Given:</strong> a hypotenuse of $18$ and a $60^\circ$ angle.<br><strong>Step 1: opposite side.</strong> $x = 18\sin 60^\circ = 18 \cdot \dfrac{\sqrt{3}}{2} = 9\sqrt{3}$.<br><strong>Step 2: adjacent side.</strong> $18\cos 60^\circ = 18 \cdot \dfrac{1}{2} = 9$.<br><strong>Step 3: check.</strong> $(9\sqrt{3})^2 + 9^2 = 243 + 81$ $= 324 = 18^2$. ✓',
         trap=r'Using $\sin 60^\circ = \dfrac{1}{2}$. The larger acute angle is across from the longer leg, so $\sin 60^\circ$ is the larger value, $\dfrac{\sqrt{3}}{2}$, which is about $0.87$. The value $\dfrac{1}{2}$ belongs to $\sin 30^\circ$.',
         micro=dict(q=r'In degrees, $\dfrac{5\pi}{12}$ radians $=$', accept=['75'],
                    exp=r'$\dfrac{5\pi}{12} \cdot \dfrac{180^\circ}{\pi} = 5(15^\circ) = 75^\circ$.')),
    dict(ess=True, name='Rule 5: The unit circle and the four quadrants',
         rule='the triangle gives the size &nbsp;·&nbsp; the quadrant gives the sign',
         say='For an angle outside quadrant I, answer two questions. Which quadrant is the angle in? That sets the sign. Which triangle does the given ratio describe? That sets the size.',
         fig='s5',
         prob=r'If $\cos\theta = -\dfrac{7}{25}$ and $90^\circ < \theta < 180^\circ$, what are the values of $\sin\theta$ and $\tan\theta$?',
         sol=r'<strong>Given:</strong> $\cos\theta = -\dfrac{7}{25}$, with $\theta$ in quadrant II.<br><strong>Step 1: sketch the triangle.</strong> Adjacent $7$ and hypotenuse $25$ give an opposite side of $\sqrt{625 - 49} = \sqrt{576} = 24$.<br><strong>Step 2: apply the signs for quadrant II.</strong> The sine is positive and the tangent is negative.<br><strong>Step 3: write the values.</strong> $\sin\theta = \dfrac{24}{25}$ and $\tan\theta = -\dfrac{24}{7}$.',
         trap=r'Stopping at the triangle, which gives $\tan\theta = \dfrac{24}{7}$. The triangle gives the size of each ratio. The quadrant gives the sign, and in quadrant II the tangent is negative.',
         micro=dict(q=r'$\cos 240^\circ =$', accept=['-1/2', '-0.5', '-.5'],
                    exp=r'$240^\circ$ is in quadrant III, where the cosine is negative. The reference angle is $240^\circ - 180^\circ = 60^\circ$, and $\cos 60^\circ = \dfrac{1}{2}$, so $\cos 240^\circ = -\dfrac{1}{2}$.')),
    dict(ess=False, name='Rule 6: Graphs of sine and cosine',
         rule=r'amplitude $|a|$ &nbsp;·&nbsp; period $\dfrac{2\pi}{|b|}$ &nbsp;·&nbsp; midline $y = d$',
         say=r'To read a trig function from its equation, match it to $y = a\cos(bx) + d$. Each of the numbers $a$, $b$ and $d$ answers one question about the graph.',
         fig='s6',
         prob=r'The function $f(x) = 5\cos(4x) + 2$ is graphed above for $0 \le x \le \pi$. What are the amplitude, the period and the maximum value of $f$?',
         sol=r'<strong>Given:</strong> $a = 5$, $b = 4$ and $d = 2$.<br><strong>Amplitude:</strong> $|a| = 5$.<br><strong>Period:</strong> $\dfrac{2\pi}{4} = \dfrac{\pi}{2}$. The graph completes two cycles between $0$ and $\pi$.<br><strong>Maximum:</strong> the midline is $y = 2$, so the maximum is $2 + 5 = 7$. The minimum is $2 - 5 = -3$.',
         trap=r'Reporting the period as $4$ or as $8\pi$. The period is $2\pi$ divided by $b$. A larger $b$ fits more cycles into the same space, so each cycle is shorter.',
         micro=dict(q=r'The period of $y = 7\sin\left(\dfrac{\pi}{4}x\right)$ is', accept=['8'],
                    exp=r'$\dfrac{2\pi}{\pi/4} = 2\pi \cdot \dfrac{4}{\pi} = 8$.')),
    dict(ess=False, name='Rule 7: The law of sines and the law of cosines',
         rule=r'$c^2 = a^2 + b^2 - 2ab\cos C$ &nbsp;·&nbsp; $\dfrac{a}{\sin A} = \dfrac{b}{\sin B}$',
         say='A triangle with no right angle calls for one of the two laws. Two sides and the angle between them point to the law of cosines. The unknown side is the one across from the known angle.',
         fig='s7',
         prob=r'Two sides of a triangle measure $7$ meters and $8$ meters, and the angle between them measures $120^\circ$, as shown above. What is the length, in meters, of the third side?',
         sol=r'<strong>Given:</strong> $a = 7$, $b = 8$ and $C = 120^\circ$, the angle between them.<br><strong>Step 1: write the law.</strong> $c^2 = 7^2 + 8^2 - 2(7)(8)\cos 120^\circ$.<br><strong>Step 2: use the exact value.</strong> $\cos 120^\circ = -\dfrac{1}{2}$, so $c^2 = 49 + 64 - 112\left(-\dfrac{1}{2}\right)$, which is $113 + 56 = 169$.<br><strong>Step 3: take the square root.</strong> $c = 13$.',
         trap=r'Using $\cos 120^\circ = \dfrac{1}{2}$, which gives $c^2 = 57$. An angle between $90^\circ$ and $180^\circ$ has a negative cosine, so the last term is added. A size check helps: the side across from an obtuse angle is the longest side, and $13$ is longer than $7$ and $8$.',
         micro=dict(q=r'In triangle $ABC$, $\sin A = 0.4$, $\sin B = 0.7$ and $a = 20$. Then $b =$', accept=['35'],
                    exp=r'The law of sines gives $\dfrac{b}{\sin B} = \dfrac{a}{\sin A}$, so $b = \dfrac{20(0.7)}{0.4} = 35$.')),
]
LAST_STARRED_STEP_INDEX = 4

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
ROOT_OPTS = [r'$-\dfrac{\sqrt{3}}{2}$', r'$-\dfrac{1}{2}$', r'$\dfrac{1}{2}$', r'$\dfrac{\sqrt{3}}{2}$']
FLUENCY = [
    dict(sec='A. Ratios in a right triangle', items=[
        dict(q=r'In the triangle shown, $\sin\theta =$', fig='fa1', accept=['33/65', '0.508', '.508', '0.507', '.507'],
             exp=r'The side opposite $\theta$ is $33$ and the hypotenuse is $65$, so $\sin\theta = \dfrac{33}{65}$.'),
        dict(q=r'In the same triangle, $\tan\theta =$', fig='fa1', accept=['33/56', '0.589', '.589'],
             exp=r'Tangent is opposite over adjacent: $\tan\theta = \dfrac{33}{56}$.'),
        dict(q=r'In the triangle shown, $\cos\theta =$', fig='fa2', accept=['12/13', '24/26', '0.923', '.923'],
             exp=r'The hypotenuse is $\sqrt{10^2 + 24^2} = \sqrt{676} = 26$. The side adjacent to $\theta$ is $24$, so $\cos\theta = \dfrac{24}{26} = \dfrac{12}{13}$.'),
        dict(q='In the same triangle, the sine of the other acute angle is', fig='fa2', accept=['12/13', '24/26', '0.923', '.923'],
             exp=r'From the other acute angle, the side of length $24$ is the opposite side, so its sine is $\dfrac{24}{26} = \dfrac{12}{13}$. That is the same value as $\cos\theta$.'),
    ]),
    dict(sec='B. Sides from an angle', items=[
        dict(q=r'A right triangle has a hypotenuse of $40$ and a $49^\circ$ angle. Using $\sin 49^\circ \approx 0.75$, the side opposite the $49^\circ$ angle is about', accept=['30'],
             exp=r'$\sin 49^\circ = \dfrac{x}{40}$, so $x = 40\sin 49^\circ \approx 40(0.75) = 30$.'),
        dict(q=r'A kite string is $80$ feet long and makes a $62^\circ$ angle with the level ground. Using $\cos 62^\circ \approx 0.47$, the horizontal distance, in feet, from the person holding the string to the point directly below the kite is about', accept=['37.6'],
             exp=r'The string is the hypotenuse, and the horizontal distance is adjacent to the angle: $80\cos 62^\circ \approx 80(0.47) = 37.6$.'),
        dict(q=r'From a point $25$ meters from the base of a tree, the angle of elevation to the top of the tree is $58^\circ$. Using $\tan 58^\circ \approx 1.6$, the height of the tree, in meters, is about', accept=['40'],
             exp=r'$\tan 58^\circ = \dfrac{h}{25}$, so $h = 25\tan 58^\circ \approx 25(1.6) = 40$.'),
        dict(q=r'In a right triangle, the side adjacent to a $37^\circ$ angle has length $28$. Using $\cos 37^\circ \approx 0.80$, the hypotenuse is about', accept=['35'],
             exp=r'$\cos 37^\circ = \dfrac{28}{x}$, so $x = \dfrac{28}{\cos 37^\circ} \approx \dfrac{28}{0.80} = 35$. The unknown is on the bottom of the ratio, so you divide.'),
    ]),
    dict(sec='C. One ratio to another', items=[
        dict(q=r'For an acute angle $\theta$, $\cos\theta = \dfrac{48}{73}$. Then $\tan\theta =$', accept=['55/48', '1.146', '1.145'],
             exp=r'Adjacent $48$ and hypotenuse $73$ give an opposite side of $\sqrt{73^2 - 48^2} = \sqrt{3{,}025} = 55$, so $\tan\theta = \dfrac{55}{48}$.'),
        dict(q=r'If $\sin^2\theta = 0.19$, then $\cos^2\theta =$', accept=['0.81', '.81', '81/100'],
             exp=r'$\sin^2\theta + \cos^2\theta = 1$, so $\cos^2\theta = 1 - 0.19 = 0.81$.'),
        dict(q=r'If $\cos\theta = \dfrac{1}{4}$, then $\sec\theta =$', accept=['4'],
             exp=r'The secant is the reciprocal of the cosine: $\sec\theta = \dfrac{1}{\cos\theta} = 4$.'),
        dict(q=r'For every angle $x$, $5\sin^2 x + 5\cos^2 x =$', accept=['5'],
             exp=r'Factor out the $5$: $5(\sin^2 x + \cos^2 x) = 5(1) = 5$.'),
    ]),
    dict(sec='D. Exact values, radians and quadrants', items=[
        dict(mc=True, q=r'$\sin 120^\circ =$', opts=ROOT_OPTS, correct=3,
             exp=r'$120^\circ$ is in quadrant II, where the sine is positive. The reference angle is $60^\circ$, so $\sin 120^\circ = \sin 60^\circ = \dfrac{\sqrt{3}}{2}$.'),
        dict(q=r'In degrees, $\dfrac{7\pi}{6}$ radians $=$', accept=['210'],
             exp=r'$\dfrac{7\pi}{6} \cdot \dfrac{180^\circ}{\pi} = 7(30^\circ) = 210^\circ$.'),
        dict(q=r'$\tan 135^\circ =$', accept=['-1'],
             exp=r'$135^\circ$ is in quadrant II, where the tangent is negative. The reference angle is $45^\circ$ and $\tan 45^\circ = 1$, so $\tan 135^\circ = -1$.'),
        dict(q=r'$\sin\dfrac{11\pi}{6} =$', accept=['-1/2', '-0.5', '-.5'],
             exp=r'$\dfrac{11\pi}{6}$ radians is $330^\circ$, in quadrant IV, where the sine is negative. The reference angle is $30^\circ$, so the value is $-\dfrac{1}{2}$.'),
    ]),
    dict(sec='E. Graphs and the two laws', items=[
        dict(q=r'The amplitude of $y = -6\cos(2x) + 1$ is', accept=['6'],
             exp=r'The amplitude is $|a| = |-6| = 6$. The negative sign reflects the wave; it does not change its height.'),
        dict(q=r'The period of $y = \sin(8x)$ is $\dfrac{\pi}{k}$. The value of $k$ is', accept=['4'],
             exp=r'$\dfrac{2\pi}{8} = \dfrac{\pi}{4}$, so $k = 4$.'),
        dict(q=r'The maximum value of $y = 3\sin(5x) - 7$ is', accept=['-4'],
             exp=r'The midline is $y = -7$ and the amplitude is $3$, so the maximum is $-7 + 3 = -4$.'),
        dict(q=r'Two sides of a triangle are $5$ and $16$, and the angle between them is $120^\circ$. The third side is', accept=['19'],
             exp=r'$c^2 = 25 + 256 - 2(5)(16)\cos 120^\circ$. Since $\cos 120^\circ = -\dfrac{1}{2}$, this is $c^2 = 281 + 80 = 361$, so $c = 19$.'),
    ]),
    dict(sec='F. Complementary angles', items=[
        dict(q=r'For an acute angle of $x$ degrees, $\sin 26^\circ = \cos x^\circ$. The value of $x$ is', accept=['64'],
             exp=r'The sine of an angle equals the cosine of its complement, and $90 - 26 = 64$.'),
        dict(q=r'For an acute angle of $x$ degrees, $\cos 71^\circ = \sin x^\circ$. The value of $x$ is', accept=['19'],
             exp=r'The two angles add to $90^\circ$, so $x = 90 - 71 = 19$.'),
        dict(q=r'In a right triangle, $A$ and $B$ are the two acute angles, and $\sin A = 0.36$. The value of $\cos B$ is', accept=['0.36', '.36', '9/25'],
             exp=r'The side opposite $A$ is the side adjacent to $B$, and the hypotenuse is shared, so $\cos B = \sin A = 0.36$.'),
        dict(q=r'For acute angles, $\sin(x + 14)^\circ = \cos x^\circ$. The value of $x$ is', accept=['38'],
             exp=r'The two angles add to $90^\circ$: $(x + 14) + x = 90$, so $2x = 76$ and $x = 38$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
LAW_COS = r'(Note: The law of cosines states that for any triangle with sides of length $a$, $b$ and $c$ opposite angles $A$, $B$ and $C$, respectively, $c^2 = a^2 + b^2 - 2ab\cos C$.)'
LAW_SIN = r'(Note: The law of sines states that for any triangle with sides of length $a$, $b$ and $c$ opposite angles $A$, $B$ and $C$, respectively, $\dfrac{a}{\sin A} = \dfrac{b}{\sin B} = \dfrac{c}{\sin C}$.)'
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy', fig='p1',
         stem=r'In the right triangle shown above, the side lengths are given in centimeters. What is the value of $\tan\theta$?',
         options=[r'$\dfrac{28}{53}$', r'$\dfrac{28}{45}$', r'$\dfrac{45}{53}$', r'$\dfrac{45}{28}$'], correct=1,
         sol=r'<strong>Given:</strong> a right triangle with sides $28$, $45$ and $53$, and the angle $\theta$.<br><br>From $\theta$, the opposite side is $28$ and the adjacent side is $45$. Tangent is opposite over adjacent: $\tan\theta = \dfrac{28}{45}$.',
         trap=r'Choice A is $\sin\theta$ and choice C is $\cos\theta$. Choice D is the tangent upside down. Name the three sides from the angle before you choose a ratio.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'A $15$-foot ladder leans against a vertical wall and makes an angle of $68^\circ$ with the level ground. Which of the following expressions gives the distance, in feet, from the base of the ladder to the wall?',
         options=[r'$15\tan 68^\circ$', r'$15\sin 68^\circ$', r'$15\cos 68^\circ$', r'$\dfrac{15}{\cos 68^\circ}$'], correct=2,
         sol=r'<strong>Given:</strong> the ladder is the hypotenuse, $15$ feet, and the angle at the ground is $68^\circ$. The distance along the ground is adjacent to that angle.<br><br>Adjacent and hypotenuse call for the cosine: $\cos 68^\circ = \dfrac{d}{15}$, so $d = 15\cos 68^\circ$, which is about $5.6$ feet.',
         trap=r'Choice B gives the height the ladder reaches on the wall, which is the side opposite the angle. Sketch the triangle and mark the angle before you choose between sine and cosine.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'An angle measures $\dfrac{5\pi}{9}$ radians. What is the measure of the angle in degrees?',
         options=[r'$100^\circ$', r'$200^\circ$', r'$324^\circ$', r'$648^\circ$'], correct=0,
         sol=r'<strong>Given:</strong> an angle of $\dfrac{5\pi}{9}$ radians.<br><br>Since $\pi$ radians is $180^\circ$, multiply by $\dfrac{180^\circ}{\pi}$: $\dfrac{5\pi}{9} \cdot \dfrac{180^\circ}{\pi} = 5(20^\circ) = 100^\circ$.',
         trap=r'Choice C multiplies $180^\circ$ by $\dfrac{9}{5}$ in place of $\dfrac{5}{9}$. Choice B uses $360^\circ$ for $\pi$. A quick check: $\dfrac{5\pi}{9}$ is a little more than $\dfrac{\pi}{2}$, so the angle is a little more than $90^\circ$.'),
    dict(ess=True, type='mc', diff='Medium', fig='p4',
         stem=r'A surveyor stands $200$ feet from the base of a vertical cliff, as shown above. The angle of elevation from the surveyor’s position to the top of the cliff is $42^\circ$. Which of the following is closest to the height of the cliff, in feet?<br><br>(Note: $\sin 42^\circ \approx 0.669$, $\cos 42^\circ \approx 0.743$, $\tan 42^\circ \approx 0.900$)',
         options=['$134$', '$149$', '$180$', '$222$'], correct=2,
         sol=r'<strong>Given:</strong> the adjacent side is $200$ feet and the angle is $42^\circ$. The height $h$ is the opposite side.<br><br>$\tan 42^\circ = \dfrac{h}{200}$, so $h = 200\tan 42^\circ$ $\approx 200(0.900) = 180$.',
         trap=r'Choices A and B come from $200\sin 42^\circ$ and $200\cos 42^\circ$, which would fit a hypotenuse of $200$. Here $200$ feet is a leg. Choice D divides by the tangent where it should multiply.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'For an acute angle $\theta$, $\sin\theta = \dfrac{2}{3}$. What is the value of $\cos\theta$?',
         options=[r'$\dfrac{1}{3}$', r'$\dfrac{\sqrt{5}}{3}$', r'$\dfrac{\sqrt{13}}{3}$', r'$\dfrac{3}{2}$'], correct=1,
         sol=r'<strong>Given:</strong> $\sin\theta = \dfrac{2}{3}$, so a matching triangle has opposite $2$ and hypotenuse $3$.<br><br>The adjacent side is $\sqrt{3^2 - 2^2} = \sqrt{5}$, so $\cos\theta = \dfrac{\sqrt{5}}{3}$.<br>The identity agrees: $\cos^2\theta = 1 - \dfrac{4}{9} = \dfrac{5}{9}$.',
         trap=r'Choice C adds the squares, $\sqrt{9 + 4}$, where the missing side is a leg and the squares should be subtracted. It is also greater than $1$, which a cosine cannot be. Choice A subtracts the ratio itself from $1$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'If $\cos\theta = -\dfrac{8}{17}$ and $\pi < \theta < \dfrac{3\pi}{2}$, what is the value of $\tan\theta$?',
         options=[r'$-\dfrac{15}{8}$', r'$-\dfrac{8}{15}$', r'$\dfrac{8}{15}$', r'$\dfrac{15}{8}$'], correct=3,
         sol=r'<strong>Given:</strong> $\cos\theta = -\dfrac{8}{17}$, and $\theta$ is between $\pi$ and $\dfrac{3\pi}{2}$, which is quadrant III.<br><br><strong>Size:</strong> adjacent $8$ and hypotenuse $17$ give an opposite side of $\sqrt{289 - 64} = 15$, so the tangent has size $\dfrac{15}{8}$.<br><strong>Sign:</strong> in quadrant III the sine and the cosine are both negative, so their quotient, the tangent, is positive. $\tan\theta = \dfrac{15}{8}$.',
         trap=r'Choice A keeps the negative sign from the cosine. In quadrant III the tangent is positive. Choice C is the reciprocal: tangent is opposite over adjacent, $\dfrac{15}{8}$.'),
    dict(ess=False, type='mc', diff='Medium',
         stem=r'What are the amplitude and the period of the graph of $y = 2\cos(5x) + 3$?',
         options=[r'Amplitude $2$, period $\dfrac{2\pi}{5}$', r'Amplitude $2$, period $10\pi$', r'Amplitude $3$, period $\dfrac{2\pi}{5}$', r'Amplitude $5$, period $2\pi$'], correct=0,
         sol=r'<strong>Given:</strong> $y = a\cos(bx) + d$ with $a = 2$, $b = 5$ and $d = 3$.<br><br>The amplitude is $|a| = 2$. The period is $\dfrac{2\pi}{b} = \dfrac{2\pi}{5}$. The $3$ moves the midline up to $y = 3$; it does not change the amplitude or the period.',
         trap=r'Choice B multiplies $2\pi$ by $5$ where the formula divides. Choice C reads the vertical shift, $3$, as the amplitude.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'What is the value of $\cos\dfrac{7\pi}{4}$?',
         options=[r'$-\dfrac{\sqrt{2}}{2}$', r'$-\dfrac{1}{2}$', r'$\dfrac{1}{2}$', r'$\dfrac{\sqrt{2}}{2}$'], correct=3,
         sol=r'<strong>Given:</strong> an angle of $\dfrac{7\pi}{4}$ radians, which is $\dfrac{7(180^\circ)}{4} = 315^\circ$.<br><br><strong>Quadrant:</strong> $315^\circ$ is in quadrant IV, where the cosine is positive.<br><strong>Reference angle:</strong> $360^\circ - 315^\circ = 45^\circ$, and $\cos 45^\circ = \dfrac{\sqrt{2}}{2}$.<br>So $\cos\dfrac{7\pi}{4} = \dfrac{\sqrt{2}}{2}$.',
         trap=r'Choice A has the right size and the opposite sign. It is $\sin\dfrac{7\pi}{4}$: in quadrant IV the sine is negative and the cosine is positive.'),
    dict(ess=False, type='mc', diff='Medium-hard', fig='p9',
         stem=r'In triangle $PQR$ shown above, $PQ = 9$, $PR = 14$, and the measure of angle $P$ is $50^\circ$. Which of the following expressions gives the length of $\overline{QR}$?<br><br>' + LAW_COS,
         options=[r'$\sqrt{9^2 + 14^2}$', r'$\sqrt{9^2 + 14^2 - 2(9)(14)\cos 50^\circ}$', r'$\sqrt{9^2 + 14^2 + 2(9)(14)\cos 50^\circ}$', r'$9^2 + 14^2 - 2(9)(14)\cos 50^\circ$'], correct=1,
         sol=r'<strong>Given:</strong> two sides, $9$ and $14$, and the angle between them, $50^\circ$. The side $\overline{QR}$ is across from that angle.<br><br>Match the note to the triangle: $C$ is the known angle, $50^\circ$, and $c$ is the side across from it, $QR$. Then $QR^2 = 9^2 + 14^2$ ${} - 2(9)(14)\cos 50^\circ$, and $QR$ is the square root of that expression. Its value is about $10.7$.',
         trap=r'Choice D is $QR^2$, not $QR$: the law gives the square of the side, so one more step is needed. Choice A is the Pythagorean theorem, which would fit only a right angle at $P$.'),
    dict(ess=True, type='mc', diff='Medium-hard', fig='p10',
         stem=r'In triangle $ABC$ shown above, $\overline{BD}$ is perpendicular to $\overline{AC}$. The measure of angle $A$ is $30^\circ$, $AB = 12$ and $DC = 8$. What is the length of $\overline{BC}$?',
         options=[r'$2\sqrt{7}$', '$6$', '$10$', r'$6\sqrt{3}$'], correct=2,
         sol=r'<strong>Given:</strong> right triangle $ABD$ with a $30^\circ$ angle at $A$ and hypotenuse $AB = 12$, and right triangle $BDC$ with $DC = 8$.<br><br><strong>Step 1: find the shared side.</strong> $\overline{BD}$ is opposite the $30^\circ$ angle: $BD = 12\sin 30^\circ = 6$.<br><strong>Step 2: use the second triangle.</strong> $\overline{BC}$ is its hypotenuse: $BC = \sqrt{BD^2 + DC^2}$ $= \sqrt{36 + 64} = 10$.',
         trap=r'Choice B is $BD$, which is one step short of the answer. Choice D is $AD$, the side adjacent to the $30^\circ$ angle. The two right triangles share only $\overline{BD}$, so find $BD$ first and carry it into the second triangle.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The angles with measures $(3x - 2)^\circ$ and $(2x + 17)^\circ$ are both acute, and $\sin(3x - 2)^\circ = \cos(2x + 17)^\circ$. What is the value of $x$?',
         options=[r'$15$', r'$18$', r'$19$', r'$33$'], correct=0,
         sol=r'<strong>Given:</strong> the sine of one acute angle equals the cosine of another.<br><br><strong>Step 1: use the complement.</strong> For acute angles, a sine equals a cosine when the two angles add to $90^\circ$.<br><strong>Step 2: write the equation.</strong> $(3x - 2) + (2x + 17) = 90$, so $5x + 15 = 90$.<br><strong>Step 3: solve.</strong> $5x = 75$, so $x = 15$.<br>Check: at $x = 15$, $(3x - 2)^\circ$ is $43^\circ$ and $(2x + 17)^\circ$ is $47^\circ$, and $43 + 47 = 90$.',
         trap=r'Choice C sets the two angles equal to each other: $3x - 2 = 2x + 17$ gives $x = 19$. A sine and a cosine match when the angles are complements, not when the angles are equal. Choice D makes the angles add to $180^\circ$, and choice B leaves out the $-2$ and the $17$.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard', fig='c1',
         stem=r'From the top of a lighthouse $120$ feet above the water, the angle of depression to a boat is $18^\circ$, as shown above. Which of the following expressions gives the horizontal distance, in feet, from the boat to the base of the lighthouse?',
         options=[r'$120\sin 18^\circ$', r'$120\tan 18^\circ$', r'$\dfrac{120}{\sin 18^\circ}$', r'$\dfrac{120}{\tan 18^\circ}$'], correct=3,
         sol=r'<strong>Given:</strong> a height of $120$ feet and an angle of depression of $18^\circ$, measured down from the horizontal line at the top.<br><br><strong>Step 1: move the angle into the triangle.</strong> The horizontal line at the top is parallel to the water, so the angle at the boat is also $18^\circ$.<br><strong>Step 2: choose the ratio.</strong> From the boat, the height $120$ is opposite and the distance $d$ is adjacent: $\tan 18^\circ = \dfrac{120}{d}$.<br><strong>Step 3: solve.</strong> $d = \dfrac{120}{\tan 18^\circ}$, which is about $369$ feet.',
         trap=r'An angle of depression is measured from the horizontal, not from the wall of the lighthouse. It equals the angle of elevation from the boat, which is inside the right triangle. Choice B multiplies and gives about $39$ feet, but a small angle of depression means the boat is far from the lighthouse.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'For all values of $x$ for which the expression is defined, $\dfrac{1 - \cos^2 x}{\sin x\cos x}$ is equivalent to which of the following?',
         options=[r'$\sin x$', r'$\cos x$', r'$\tan x$', r'$\dfrac{1}{\tan x}$'], correct=2,
         sol=r'<strong>Given:</strong> a fraction with $1 - \cos^2 x$ on top.<br><br><strong>Step 1: use the Pythagorean identity.</strong> Since $\sin^2 x + \cos^2 x = 1$, the numerator $1 - \cos^2 x$ equals $\sin^2 x$.<br><strong>Step 2: cancel.</strong> $\dfrac{\sin^2 x}{\sin x\cos x} = \dfrac{\sin x}{\cos x}$.<br><strong>Step 3: name it.</strong> $\dfrac{\sin x}{\cos x} = \tan x$.',
         trap=r'When an expression contains $1 - \cos^2 x$ or $1 - \sin^2 x$, replace it with a single squared function before you do anything else. You can also test a value: at $x = 30^\circ$ the expression is $\dfrac{1/4}{\sqrt{3}/4} = \dfrac{1}{\sqrt{3}}$, which is $\tan 30^\circ$.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'For $0^\circ \le \theta < 360^\circ$, what are all the values of $\theta$ for which $\sin\theta = -\dfrac{\sqrt{3}}{2}$?',
         options=[r'$60^\circ$ and $120^\circ$', r'$240^\circ$ and $300^\circ$', r'$120^\circ$ and $240^\circ$', r'$210^\circ$ and $330^\circ$'], correct=1,
         sol=r'<strong>Given:</strong> $\sin\theta = -\dfrac{\sqrt{3}}{2}$, with $\theta$ between $0^\circ$ and $360^\circ$.<br><br><strong>Size:</strong> $\sin 60^\circ = \dfrac{\sqrt{3}}{2}$, so the reference angle is $60^\circ$.<br><strong>Sign:</strong> the sine is negative in quadrants III and IV.<br><strong>Angles:</strong> in quadrant III, $180^\circ + 60^\circ = 240^\circ$. In quadrant IV, $360^\circ - 60^\circ = 300^\circ$.',
         trap=r'An equation such as $\sin\theta = -\dfrac{\sqrt{3}}{2}$ usually has two solutions in one full turn, one in each quadrant where the function has that sign. Choice D uses a reference angle of $30^\circ$, which belongs to $\sin\theta = -\dfrac{1}{2}$. Choice A has the right reference angle, but the sine is positive in quadrants I and II.'),
    dict(ess=False, type='mc', diff='Hard', fig='c4',
         stem=r'The graph of $y = a\sin(bx) + d$ is shown above for $0 \le x \le 2\pi$, where $a$ and $b$ are positive constants. The maximum value of $y$ is $5$, the minimum value is $-1$, and the graph completes one full cycle between $x = 0$ and $x = \dfrac{2\pi}{3}$. Which of the following is an equation of the graph?',
         options=[r'$y = 2\sin(3x) + 3$', r'$y = 3\sin(3x) + 2$', r'$y = 3\sin\left(\dfrac{2\pi}{3}x\right) + 2$', r'$y = 5\sin(3x) - 1$'], correct=1,
         sol=r'<strong>Given:</strong> a maximum of $5$, a minimum of $-1$ and a period of $\dfrac{2\pi}{3}$.<br><br><strong>Midline:</strong> $d = \dfrac{5 + (-1)}{2} = 2$.<br><strong>Amplitude:</strong> $a = \dfrac{5 - (-1)}{2} = 3$.<br><strong>Period:</strong> $\dfrac{2\pi}{b} = \dfrac{2\pi}{3}$, so $b = 3$.<br>The equation is $y = 3\sin(3x) + 2$. Check: the maximum is $2 + 3 = 5$ and the minimum is $2 - 3 = -1$.',
         trap=r'Choice A switches the amplitude and the midline. Choice C puts the period where $b$ belongs: $b$ is $2\pi$ divided by the period. Choice D uses the maximum as the amplitude and the minimum as the shift.'),
    dict(ess=False, type='mc', diff='Hard', fig='c5',
         stem=r'In triangle $ABC$ shown above, the measure of angle $A$ is $45^\circ$, the measure of angle $B$ is $60^\circ$, and $BC = 8$. What is the length of $\overline{AC}$?<br><br>' + LAW_SIN,
         options=[r'$\dfrac{8\sqrt{6}}{3}$', r'$4\sqrt{3}$', r'$4\sqrt{6}$', r'$8\sqrt{3}$'], correct=2,
         sol=r'<strong>Given:</strong> $A = 45^\circ$, $B = 60^\circ$ and $a = BC = 8$, the side across from angle $A$. The side $\overline{AC}$ is across from angle $B$, so it is $b$.<br><br><strong>Step 1: write the law with the two pairs.</strong> $\dfrac{b}{\sin 60^\circ} = \dfrac{8}{\sin 45^\circ}$.<br><strong>Step 2: solve with exact values.</strong> $b = \dfrac{8\sin 60^\circ}{\sin 45^\circ}$ $= 8 \cdot \dfrac{\sqrt{3}}{2} \cdot \dfrac{2}{\sqrt{2}} = \dfrac{8\sqrt{3}}{\sqrt{2}}$.<br><strong>Step 3: simplify.</strong> $\dfrac{8\sqrt{3}}{\sqrt{2}} = \dfrac{8\sqrt{6}}{2} = 4\sqrt{6}$.',
         trap=r'Choice A pairs each side with the other angle, which turns the fraction upside down. Choice B is $8\sin 60^\circ$, which leaves out the division by $\sin 45^\circ$. A size check helps: the larger angle is across from the longer side, so $AC$, across from $60^\circ$, is longer than $BC = 8$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'For an acute angle $x$, $\tan x = \dfrac{a}{b}$, where $a$ and $b$ are positive numbers. Which of the following expressions is equal to $\sin x$?',
         options=[r'$\dfrac{a}{\sqrt{a^2 + b^2}}$', r'$\dfrac{b}{\sqrt{a^2 + b^2}}$', r'$\dfrac{a}{a + b}$', r'$\dfrac{\sqrt{a^2 + b^2}}{a}$'], correct=0,
         sol=r'<strong>Given:</strong> $\tan x = \dfrac{a}{b}$ for an acute angle $x$.<br><br><strong>Step 1: sketch the triangle.</strong> The opposite side is $a$ and the adjacent side is $b$.<br><strong>Step 2: find the hypotenuse.</strong> $\sqrt{a^2 + b^2}$.<br><strong>Step 3: read the sine.</strong> $\sin x = \dfrac{\text{opposite}}{\text{hypotenuse}} = \dfrac{a}{\sqrt{a^2 + b^2}}$.<br>Check with numbers: if $a = 3$ and $b = 4$, the hypotenuse is $5$ and $\sin x = \dfrac{3}{5}$.',
         trap=r'The sketch works with letters the same way it works with numbers. Choice C adds the legs to get the hypotenuse, which skips the Pythagorean theorem. Choice B is $\cos x$.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'In right triangle $XYZ$, the right angle is at $Z$, $XZ = 6$, $YZ = 8$ and $XY = 10$. What is $\cos X$?',
         opts=[r'$\dfrac{3}{5}$', r'$\dfrac{3}{4}$', r'$\dfrac{4}{5}$', r'$\dfrac{5}{3}$'], correct=0,
         exp=r'From angle $X$, the adjacent side is $XZ = 6$ and the hypotenuse is $10$, so $\cos X = \dfrac{6}{10} = \dfrac{3}{5}$. The value $\dfrac{4}{5}$ is $\sin X$.'),
    dict(q=r'A wire runs from the top of a $30$-foot pole to the level ground and makes a $55^\circ$ angle with the ground. Which expression gives the length of the wire, in feet?',
         opts=[r'$30\sin 55^\circ$', r'$30\cos 55^\circ$', r'$\dfrac{30}{\sin 55^\circ}$', r'$\dfrac{30}{\cos 55^\circ}$'], correct=2,
         exp=r'The pole is opposite the $55^\circ$ angle and the wire is the hypotenuse, so $\sin 55^\circ = \dfrac{30}{x}$ and $x = \dfrac{30}{\sin 55^\circ}$. The wire is longer than the pole, which fits dividing by a number less than $1$.'),
    dict(q=r'For an angle $\theta$, $\sin\theta < 0$ and $\cos\theta > 0$. In which quadrant is the terminal side of $\theta$?',
         opts=['Quadrant I', 'Quadrant II', 'Quadrant III', 'Quadrant IV'], correct=3,
         exp=r'The cosine is the $x$-coordinate and the sine is the $y$-coordinate of the point on the unit circle. A positive $x$ and a negative $y$ put the point in quadrant IV.'),
]


# ───────────────────────── Figures ─────────────────────────
def pt(x, y): return [round(x, 3), round(y, 3)]
def pol(p, deg, r=1.0): return pt(p[0] + r * math.cos(math.radians(deg)), p[1] + r * math.sin(math.radians(deg)))
def seg(a, b, cls=None):
    o = {'a': a, 'b': b}
    if cls: o['cls'] = cls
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
def lab(p, t, deg=0, **k):
    """A letter beside point p, in direction deg (degrees); d= sets the distance in px."""
    o = {'p': p, 't': t, 'dir': deg}
    o.update(k)
    return o
def txt(at, t, **k):
    o = {'at': at, 't': t}
    o.update(k)
    return o
def right(at, a, b, **k):
    o = {'at': at, 'a': a, 'b': b}
    o.update(k)
    return o


FIGS = {}
R3 = math.sqrt(3)

# --- Rule 1: the three side names
A, C, B = pt(0, 0), pt(4.6, 0), pt(4.6, 3.1)
FIGS['r_soh'] = dict(box=[-0.5, -0.9, 6.5, 3.8], w=330, h=215,
    alt='a right triangle with an acute angle theta: the side across from theta is labeled opposite, the leg that touches theta is labeled adjacent, and the side across from the right angle is labeled hypotenuse',
    segs=[seg(A, C), seg(C, B), seg(A, B)], rights=[right(C, A, B)],
    arcs=[ang3(A, C, B, 'θ', r=30, lr=44)],
    sides=[side(A, C, 'adjacent', -15, cls='g'), side(C, B, 'opposite', -36, cls='g'), side(A, B, 'hypotenuse', 16, cls='g', dx=-34)])

# --- Rule 2: elevation and depression
P, Q, T, H = pt(0, 0), pt(7, 0), pt(7, 3.6), pt(0, 3.6)
FIGS['r_elev'] = dict(box=[-0.5, -1.1, 8.1, 4.7], w=340, h=235,
    alt='a right triangle made by level ground, a vertical height and a line of sight; the angle of elevation is at the ground, and the angle of depression is at the top, between the line of sight and a horizontal line',
    segs=[seg(P, Q), seg(Q, T), seg(P, T, 'thin'), seg(T, H, 'dash')], rights=[right(Q, P, T)],
    arcs=[ang3(P, Q, T, r=42), ang3(T, H, P, r=42)],
    texts=[txt(pt(0.1, -0.62), 'angle of elevation', cls='note', anc='start'), txt(pt(6.9, 4.18), 'angle of depression', cls='note', anc='end'),
           txt(pt(3.1, 2.25), 'line of sight', cls='note', anc='end'), txt(pt(1.6, 3.6), 'horizontal', cls='note', dy=-11)])

# --- Rule 4: the two special right triangles, shortest side 1
A, B, C = pt(0, 0), pt(4, 0), pt(4, 4)
FIGS['r_45'] = dict(box=[-0.5, -0.7, 5.2, 4.3], w=215, h=215,
    alt='a 45-45-90 triangle with legs 1 and 1 and hypotenuse the square root of 2',
    segs=[seg(A, B), seg(B, C), seg(A, C)], rights=[right(B, A, C)],
    sides=[side(A, B, '1', -13), side(B, C, '1', -12), side(A, C, '√2', 17)],
    arcs=[ang3(A, B, C, '45°', r=24, lr=42), ang3(C, A, B, '45°', r=24, lr=42)])
D, B, A = pt(0, 0), pt(2.3, 0), pt(0, 2.3 * R3)
FIGS['r_30'] = dict(box=[-1.0, -0.7, 3.4, 4.4], w=200, h=232,
    alt='a 30-60-90 triangle with short leg 1 across from the 30 degree angle, long leg the square root of 3, and hypotenuse 2',
    segs=[seg(D, B), seg(B, A), seg(A, D)], rights=[right(D, B, A)],
    sides=[side(D, B, '1', -13), side(D, A, '√3', 19), side(B, A, '2', -15)],
    arcs=[ang3(A, D, B, '30°', r=38, lr=62, dx=1), ang3(B, A, D, '60°', r=17, lr=32)])

# --- Rule 5: the unit circle
O = pt(0, 0); UP = pol(O, 60); UF = pt(UP[0], 0)
FIGS['r_unit'] = dict(box=[-1.75, -1.6, 2.25, 1.6], w=460, h=368,
    alt='the unit circle with an angle theta measured from the positive x-axis; the terminal side meets the circle at the point (cos theta, sin theta), and a right triangle under that point has legs cos theta and sin theta and hypotenuse 1',
    circles=[dict(c=O, r=1)],
    segs=[seg(pt(-1.45, 0), pt(1.45, 0), 'thin'), seg(pt(0, -1.45), pt(0, 1.45), 'thin'), seg(O, UP), seg(UP, UF, 'dash')],
    rights=[right(UF, O, UP, s=7)],
    arcs=[ang3(O, UF, UP, 'θ', r=24, lr=37)],
    dots=[UP, pt(1, 0), pt(0, 1), pt(-1, 0), pt(0, -1)],
    sides=[side(O, UF, 'cos θ', -13, cls='g'), side(UF, UP, 'sin θ', -21, cls='g', f=0.4), side(O, UP, '1', 11)],
    texts=[txt(UP, '(cos θ, sin θ)', cls='g', anc='start', dx=7, dy=-11),
           txt(pt(1, 0), '(1, 0)', cls='g', anc='start', dx=6, dy=14), txt(pt(0, 1), '(0, 1)', cls='g', anc='end', dx=-7, dy=-10),
           txt(pt(-1, 0), '(−1, 0)', cls='g', anc='end', dx=-6, dy=14), txt(pt(0, -1), '(0, −1)', cls='g', anc='start', dx=7, dy=14),
           txt(pt(1.45, 0), 'x', dx=9), txt(pt(0, 1.45), 'y', dy=-10),
           txt(pt(1.2, 1.25), 'I', cls='note'), txt(pt(-1.2, 1.25), 'II', cls='note'), txt(pt(-1.2, -1.3), 'III', cls='note'), txt(pt(1.2, -1.3), 'IV', cls='note')])

# --- Rule 6: y = sin x and y = 3 sin(2x)
def xticks(vals, dy=17):
    """Tick marks on the x-axis with their labels (pi fractions are text, so they are placed as labels).
    Each entry is (value, text) or (value, text, side): side 'l' or 'r' puts the label beside the tick, away from a
    curve that crosses the axis there; the default centers it under the tick."""
    def dx(t, side):
        wide = 6.4 * len(t)
        return {'c': -wide / 2, 'l': -wide - 3, 'r': 4}[side]
    vals = [(v[0], v[1], v[2] if len(v) > 2 else 'c') for v in vals]
    return ([dict(x=round(v, 4), label='') for v, _, _ in vals],
            [dict(x=round(v, 4), y=0, text=t, cls='up', dx=round(dx(t, sd), 1), dy=dy) for v, t, sd in vals])
tk, tl = xticks([(PI / 2, 'π/2', 'l'), (PI, 'π', 'r'), (3 * PI / 2, '3π/2', 'l'), (2 * PI, '2π', 'r')])
FIGS['r_graph'] = dict(xmin=-0.5, xmax=7.1, ymin=-3.7, ymax=3.9, w=400, h=265,
    alt='the graphs of y = sin x and y = 3 sin(2x) from 0 to 2 pi: y = sin x has amplitude 1 and completes one cycle, and y = 3 sin(2x) has amplitude 3 and completes two cycles',
    curves=[dict(trig='sin', A=1, B=1, x0=0, x1=round(2 * PI, 4), cls='ln2'), dict(trig='sin', A=3, B=2, x0=0, x1=round(2 * PI, 4))],
    ticks=tk + [dict(y=3, label='3'), dict(y=1, label='1'), dict(y=-1, label='−1'), dict(y=-3, label='−3')],
    labels=tl + [dict(x=1.12, y=3.2, text='y = 3 sin(2x)', cls='it'), dict(x=3.5, y=-1.75, text='y = sin x', cls='it')])

# --- Rule 7: a triangle with the standard labels
A, B, C = pt(0, 0), pt(6.4, 0), pt(4.3, 3.5)
FIGS['r_laws'] = dict(box=[-0.9, -1.0, 7.3, 4.3], w=300, h=205,
    alt='a triangle with angles A, B and C; side a is across from angle A, side b is across from angle B, and side c is across from angle C',
    segs=[seg(A, B), seg(B, C), seg(C, A)],
    pts=[lab(A, 'A', 200), lab(B, 'B', -20), lab(C, 'C', 90)],
    sides=[side(B, C, 'a', -13), side(A, C, 'b', 13), side(A, B, 'c', -13)])

# --- Step 1: legs 21 and 20
A, C, B = pt(0, 0), pt(21, 0), pt(21, 20)
FIGS['s1'] = dict(box=[-3, -4, 25, 23], w=250, h=243,
    alt='right triangle ABC with the right angle at C, AC = 21 along the bottom and BC = 20 on the right',
    segs=[seg(A, C), seg(C, B), seg(A, B)], rights=[right(C, A, B)],
    pts=[lab(A, 'A', 200), lab(C, 'C', -45), lab(B, 'B', 60)],
    sides=[side(A, C, '21', -13), side(C, B, '20', -15)])

# --- Step 2: the flagpole
P, Q = pt(0, 0), pt(6, 0); T = pt(6, 6 * math.tan(math.radians(28)))
FIGS['s2'] = dict(box=[-0.6, -1.0, 7.1, 3.9], w=330, h=212,
    alt='a right triangle: 60 feet along the ground, a flagpole of height h, and an angle of elevation of 28 degrees at the ground',
    segs=[seg(P, Q), seg(Q, T), seg(P, T, 'thin')], rights=[right(Q, P, T)],
    arcs=[ang3(P, Q, T, '28°', r=40, lr=58)],
    sides=[side(P, Q, '60 ft', -15, cls='g'), side(Q, T, 'h', -13)])

# --- Step 4: a 60 degree angle and a hypotenuse of 18
A, C = pt(0, 0), pt(2.6, 0); B = pt(2.6, 2.6 * R3)
FIGS['s4'] = dict(box=[-0.8, -0.7, 3.8, 5.0], w=200, h=248,
    alt='a right triangle with a 60 degree angle, a hypotenuse of 18, and the side opposite the 60 degree angle labeled x',
    segs=[seg(A, C), seg(C, B), seg(A, B)], rights=[right(C, A, B)],
    arcs=[ang3(A, C, B, '60°', r=20, lr=37)],
    sides=[side(A, B, '18', 15), side(C, B, 'x', -13)])

# --- Step 5: the point (-7, 24), 25 units from the origin
O, SP, SF = pt(0, 0), pt(-7, 24), pt(-7, 0)
FIGS['s5'] = dict(box=[-16, -5, 16, 29.5], w=270, h=292,
    alt='the coordinate plane with an angle theta in quadrant II; its terminal side passes through the point (-7, 24), which is 25 units from the origin, and a right triangle under that point has legs 7 and 24',
    segs=[seg(pt(-14, 0), pt(14, 0), 'thin'), seg(pt(0, -3.5), pt(0, 28), 'thin'), seg(O, SP), seg(SP, SF, 'dash')],
    rights=[right(SF, O, SP, s=7)],
    arcs=[ang3(O, pt(5, 0), SP, 'θ', r=17, lr=30)],
    dots=[SP],
    sides=[side(SF, O, '7', -13), side(SF, SP, '24', 15), side(O, SP, '25', -15, f=0.7)],
    texts=[txt(SP, '(−7, 24)', cls='g', anc='end', dx=-7, dy=-9), txt(pt(14, 0), 'x', dx=9), txt(pt(0, 28), 'y', dy=-10), txt(O, 'O', dx=9, dy=13)])

# --- Step 6: f(x) = 5 cos(4x) + 2
tk, tl = xticks([(PI / 4, 'π/4'), (PI / 2, 'π/2'), (3 * PI / 4, '3π/4'), (PI, 'π')])
FIGS['s6'] = dict(xmin=-0.28, xmax=3.6, ymin=-4.6, ymax=8.6, w=370, h=275,
    alt='the graph of f(x) = 5 cos(4x) + 2 from 0 to pi: two full cycles, with maximum value 7, minimum value -3 and the midline y = 2 drawn as a dashed line',
    curves=[dict(trig='cos', A=5, B=4, D=2, x0=0, x1=round(PI, 4))],
    segs=[dict(x1=0, y1=2, x2=round(PI, 4), y2=2)],
    ticks=tk + [dict(y=7, label='7'), dict(y=2, label='2'), dict(y=-3, label='−3')],
    labels=tl + [dict(x=round(PI, 4), y=2, text='y = 2', cls='it', dx=6, dy=4)])

# --- Step 7: sides 7 and 8 with a 120 degree angle between them
C, A = pt(0, 0), pt(8, 0); B = pol(C, 120, 7)
FIGS['s7'] = dict(box=[-4.8, -1.4, 9.2, 7.0], w=320, h=195,
    alt='a triangle with sides of 7 meters and 8 meters that meet at a 120 degree angle; the third side is labeled c',
    segs=[seg(C, A), seg(C, B), seg(A, B)],
    arcs=[ang3(C, A, B, '120°', r=16, lr=33)],
    sides=[side(C, A, '8 m', -15, cls='g'), side(C, B, '7 m', 21, cls='g'), side(A, B, 'c', -13)])

# --- Skill Practice A: 33-56-65, and legs 10 and 24
A, C, B = pt(0, 0), pt(56, 0), pt(56, 33)
FIGS['fa1'] = dict(box=[-1, -2, 58, 34], w=300, h=190,
    alt='a right triangle with legs 56 and 33 and hypotenuse 65; the angle theta is between the side of length 56 and the hypotenuse',
    segs=[seg(A, C), seg(C, B), seg(A, B)], rights=[right(C, A, B)],
    arcs=[ang3(A, C, B, 'θ', r=32, lr=45)],
    sides=[side(A, C, '56', -13), side(C, B, '33', -15), side(A, B, '65', 14)])
C, B, A = pt(0, 0), pt(24, 0), pt(0, 10)
FIGS['fa2'] = dict(box=[-2.2, -1.2, 25, 10.6], w=310, h=160,
    alt='a right triangle with legs 24 and 10; the hypotenuse is not labeled, and the angle theta is between the side of length 24 and the hypotenuse',
    segs=[seg(C, B), seg(C, A), seg(A, B)], rights=[right(C, B, A)],
    arcs=[ang3(B, C, A, 'θ', r=46, lr=60)],
    sides=[side(C, B, '24', -13), side(C, A, '10', 14)])

# --- Practice 1: 28-45-53
C, A, B = pt(0, 0), pt(45, 0), pt(0, 28)
FIGS['p1'] = dict(box=[-5, -4, 48, 30], w=290, h=196,
    alt='a right triangle with legs 45 and 28 and hypotenuse 53; the angle theta is between the side of length 45 and the hypotenuse',
    segs=[seg(C, A), seg(C, B), seg(A, B)], rights=[right(C, A, B)],
    arcs=[ang3(A, C, B, 'θ', r=32, lr=45)],
    sides=[side(C, A, '45', -13), side(C, B, '28', 15), side(A, B, '53', -14)])

# --- Practice 4: the cliff
S_, Q = pt(0, 0), pt(6.2, 0); T = pt(6.2, 6.2 * math.tan(math.radians(42)))
FIGS['p4'] = dict(box=[-0.6, -1.0, 7.4, 6.2], w=290, h=262,
    alt='a right triangle: 200 feet along the ground from the surveyor to the base of the cliff, the cliff of height h, and an angle of elevation of 42 degrees at the surveyor',
    segs=[seg(S_, Q), seg(Q, T), seg(S_, T, 'thin')], rights=[right(Q, S_, T)],
    arcs=[ang3(S_, Q, T, '42°', r=30, lr=48)],
    sides=[side(S_, Q, '200 ft', -15, cls='g'), side(Q, T, 'h', -13)])

# --- Practice 9: two sides and the angle between them
P, R_ = pt(0, 0), pt(14, 0); Q = pol(P, 50, 9)
FIGS['p9'] = dict(box=[-1.8, -1.9, 15.8, 8.3], w=320, h=186,
    alt='triangle PQR with PQ = 9, PR = 14 and a 50 degree angle at P',
    segs=[seg(P, R_), seg(P, Q), seg(Q, R_)],
    pts=[lab(P, 'P', 200), lab(R_, 'R', -20), lab(Q, 'Q', 90)],
    arcs=[ang3(P, R_, Q, '50°', r=22, lr=39)],
    sides=[side(P, Q, '9', 13), side(P, R_, '14', -13)])

# --- Practice 10: two right triangles that share BD
A, D, C, B = pt(0, 0), pt(6 * R3, 0), pt(6 * R3 + 8, 0), pt(6 * R3, 6)
FIGS['p10'] = dict(box=[-1.9, -2.1, 20.3, 7.7], w=370, h=164,
    alt='triangle ABC with point D on side AC; segment BD is perpendicular to AC, angle A is 30 degrees, AB = 12 and DC = 8',
    segs=[seg(A, C), seg(A, B), seg(B, C), seg(B, D, 'dash')], rights=[right(D, C, B, s=7)],
    pts=[lab(A, 'A', 200), lab(B, 'B', 90), lab(C, 'C', -20), lab(D, 'D', -90)],
    arcs=[ang3(A, D, B, '30°', r=36, lr=54)],
    sides=[side(A, B, '12', 13), side(D, C, '8', -13)])

# --- Challenge 1: the lighthouse
B, T = pt(0, 0), pt(0, 3.2); S_ = pt(3.2 / math.tan(math.radians(18)), 0); H = pt(6.4, 3.2)
FIGS['c1'] = dict(box=[-1.9, -1.0, 10.9, 4.2], w=390, h=175,
    alt='a lighthouse 120 feet tall beside the water and a boat at distance d from its base; the angle of depression, 18 degrees, is at the top of the lighthouse between a horizontal line and the line of sight to the boat',
    segs=[seg(B, T), seg(B, S_), seg(T, S_, 'thin'), seg(T, H, 'dash')], rights=[right(B, S_, T)],
    arcs=[ang3(T, H, S_, '18°', r=58, lr=76)],
    dots=[S_],
    sides=[side(B, T, '120 ft', 27, cls='g'), side(B, S_, 'd', -13)],
    texts=[txt(pt(5.2, 3.2), 'horizontal', cls='note', dy=-11), txt(S_, 'boat', cls='note', dy=-13, dx=4)])

# --- Challenge 4: y = 3 sin(3x) + 2
tk, tl = xticks([(2 * PI / 3, '2π/3', 'r'), (4 * PI / 3, '4π/3', 'r'), (2 * PI, '2π', 'r')])
FIGS['c4'] = dict(xmin=-0.5, xmax=7.1, ymin=-2.4, ymax=6.4, w=400, h=270,
    alt='a sine wave from 0 to 2 pi that starts at y = 2, rises to a maximum of 5, falls to a minimum of -1, and completes three full cycles; dashed lines mark y = 5 and y = -1',
    curves=[dict(trig='sin', A=3, B=3, D=2, x0=0, x1=round(2 * PI, 4))],
    segs=[dict(x1=0, y1=5, x2=round(2 * PI, 4), y2=5), dict(x1=0, y1=-1, x2=round(2 * PI, 4), y2=-1)],
    ticks=tk + [dict(y=5, label='5'), dict(y=2, label='2'), dict(y=-1, label='−1')],
    labels=tl)

# --- Challenge 5: angles of 45 and 60 degrees, BC = 8
A = pt(0, 0); C = pol(A, 45, 4 * math.sqrt(6)); B = pt(C[0] + 4, 0)
FIGS['c5'] = dict(box=[-1.7, -1.7, 12.6, 8.2], w=300, h=208,
    alt='triangle ABC with a 45 degree angle at A, a 60 degree angle at B and BC = 8',
    segs=[seg(A, B), seg(B, C), seg(C, A)],
    pts=[lab(A, 'A', 200), lab(B, 'B', -20), lab(C, 'C', 90)],
    arcs=[ang3(A, B, C, '45°', r=24, lr=42), ang3(B, C, A, '60°', r=20, lr=37)],
    sides=[side(B, C, '8', -13)])

# sine and cosine curves (and parabolas) for the shell's coordinate-figure renderer, which has none
CURVES_JS = r"""
    (o.curves || []).forEach(function(c) {
        var d = '', pen = false, n = 400;
        var x0 = c.x0 == null ? xmin : c.x0, x1 = c.x1 == null ? xmax : c.x1;
        for (var k = 0; k <= n; k++) {
            var x = x0 + (x1 - x0) * k / n, y;
            if (c.trig) { var u = (c.B == null ? 1 : c.B) * x; y = (c.A == null ? 1 : c.A) * (c.trig === 'cos' ? Math.cos(u) : Math.sin(u)) + (c.D || 0); }
            else y = c.a * x * x + c.b * x + c.c;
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

    # Skill Practice items can carry a figure: it sits between the question and the answer row, and goes into the tutor report
    swap("""html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
         """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")
    swap(": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")

    # the calculator panel: show the wrench menu, which holds the radians and degrees setting
    swap('settingsMenu: false', 'settingsMenu: true')

    swap('.fig .circ{fill:none;stroke:#21442B;stroke-width:2}',
         '.fig .circ{fill:none;stroke:#21442B;stroke-width:2}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln2{stroke:#BC6C26;stroke-width:2;fill:none}')

    # on a phone, tighter cells let the five-column tables of exact values and signs fit the screen (tighter still under 380 px)
    swap('.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }',
         '.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }\n@media (max-width: 480px) { .tbl-wrap table.cases th { padding: 8px 5px; letter-spacing: 0.2px; font-size: 10.5px; } .tbl-wrap table.cases td { padding: 9px 5px; font-size: 14px; } }'
         '\n@media (max-width: 380px) { .tbl-wrap table.cases th { padding: 8px 3px; letter-spacing: 0; font-size: 10px; } .tbl-wrap table.cases td { padding: 9px 3px; font-size: 13px; } }')

    # keeps two stacked fractions on neighbouring lines from touching, in the page and in the tutor report
    # (a margin below a formula would lift it off the line of text)
    swap('.nw { white-space: nowrap; }', '.nw { white-space: nowrap; }\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }')
    swap('.nw{white-space:nowrap}', '.nw{white-space:nowrap}mjx-container[jax="SVG"] > svg{margin-top:4px}')

    # tab 1
    sub(r'<div class="ref-page">\n.*?\n</div>\n    </div>\n\n    <!-- ============ TAB 2',
        '<div class="ref-page">\n' + RULES + '</div>\n    </div>\n\n    <!-- ============ TAB 2')
    swap('<h2>Triangle rules</h2>', '<h2>Trigonometry rules</h2>')
    swap('>1. Triangle Rules</button>', '>1. Trigonometry Rules</button>')

    # titles, header, footer, storage key
    swap('SAT Math: Triangles', TITLE, 2)
    swap('CONCEPT + DRILLS &bull; TRIANGLES', 'CONCEPT + DRILLS &bull; TRIGONOMETRY')
    swap('SAT MATH SERIES', 'ACT MATH')
    swap('&bull; SAT Math Series: Triangles', '&bull; ' + TITLE)
    swap('sat-triangles-sheet:rule', KEY, 5)
    swap('4. SAT-Style Practice</button>', '4. ACT-Style Practice</button>')

    # tab 2 intro and stepper hint
    sub(r'<p>The main idea behind these rules is simple:.*?</p>',
        nw('<p>The main idea behind these rules is simple: <strong>a trig ratio connects one angle with two sides.</strong> '
           'When you know two of those three, the ratio gives you the third. In a right triangle, name the sides from the angle. '
           'For a larger angle, use the unit circle: the reference angle gives the size of the value and the quadrant gives its sign. '
           'Each question asks you to notice what you have been given, then choose the ratio or the rule that leads to what you need.</p>'))
    swap("(i === 5 ? 'That was the last starred step. The next three cover rules that come up less often.' : '')",
         "(i === %d ? 'That was the last starred step. The next two cover rules that come up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    swap('Step 1 of 9', 'Step 1 of %d' % len(STEPS))

    # tab 3 note
    swap('There is no time limit here. Sketch a quick figure when a question does not give one. Enter angle measures as numbers, without the degree symbol.',
         'There is no time limit here. Sketch a quick figure when a question does not give one. You can enter a ratio as a fraction, such as 3/5, or as a decimal rounded to three places; both are accepted. Enter angle measures as numbers, without the degree symbol.')

    # tab 4
    swap('<h2>SAT-Style Practice: Choose Your Approach</h2>', '<h2>ACT-Style Practice: Choose Your Approach</h2>')
    n_figs = sum(1 for q in GAUNTLET if q.get('fig'))
    sub(r'<p>Ten SAT-style questions in the two digital-test formats:.*?</p>',
        nw('<p>Eleven ACT-style questions, each with four answer choices. They move from easier questions to medium-hard at the end, '
           'and %s include a figure. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
           'Before you compute, note what the question asks for: a ratio, a side, an angle or an expression. '
           'A calculator is permitted on the ACT Math test, so the Desmos button is available here. For an angle in degrees, open Graph Settings (the wrench icon) in Desmos and choose Degrees first. '
           'Once you feel comfortable, turn on the timer and aim for a steady pace of about one minute per question.</p>'
           % {2: 'two', 3: 'three', 4: 'four', 5: 'five'}[n_figs]))
    swap("var dirs = { mc: 'Select one answer choice.'", "var dirs = { mc: 'Choose the best answer.'")
    swap('/* ================= Gauntlet (digital SAT formats) ================= */', '/* ================= Practice set (ACT format: all multiple choice) ================= */')
    swap('/* SAT-style tolerance: a decimal truncated or rounded to 3 places counts */', '/* tolerance: a decimal truncated or rounded to 3 places counts */')

    # tab 5
    sub(r'<p>These eight questions build on the practice set,.*?</p>',
        '<p>These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter in the later part of the ACT Math test. '
        'Each is a rule you already have, paired with a second idea (an angle of depression, an identity inside a fraction, an equation with two solutions, '
        'a graph to match with its equation, the law of sines with exact values, a ratio written with letters). Work each one, then check it right away. '
        'Focus on understanding why each approach works, even when your first attempt needs adjusting. Questions marked <strong>&#9733; starred rule</strong> use the essential rules; '
        'the ones marked <em>extra</em> lean on the unstarred rules.</p>')

    # tab 6
    sub(r'\(Shape: “When a right triangle has.*?”\)',
        '(Shape: “When a question gives me an angle and a side, I ______ before I compute.”)')
    swap('the next time a triangle shows up', 'the next time a trigonometry question shows up')
    sub(r'<h3 [^>]*>Official extra reps</h3>.*?</div>\n    </div>\n</div>\n\n<div class="footer">',
        '<h3 style="font-family:\'Switzer\',\'Space Grotesk\',sans-serif; color:var(--brown-dark); margin-bottom:6px;">Where to practice next</h3>\n'
        '            <p style="font-size:14px;"><strong>Start with official ACT practice.</strong> ACT publishes free practice tests and sample questions. '
        'This sheet builds the strategies; an official practice test is where you meet the real questions. '
        '<a href="https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html" ' + LINK + '>Open ACT test prep &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For more practice with the two triangles behind the exact values, see '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-4B-Special-Right-Triangles.html" ' + LINK + '>SAT Math: Special Right Triangles &#8594;</a>. '
        'For the Pythagorean theorem and the angles of a triangle, see '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-4-Triangles.html" ' + LINK + '>SAT Math: Triangles &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For a one-page review of the geometry and trigonometry formulas, see '
        '<a href="' + SITE + 'test-prep/act/ACT-Geometry-Review.html" ' + LINK + '>ACT Math: Geometry Review &#8594;</a></p>\n'
        '        </div>\n    </div>\n</div>\n\n<div class="footer">')

    # nothing from the triangles sheet should survive
    body = re.sub(r'data:image[^"]*', '', html)
    for word in ('Triangle rules', 'Bluebook', 'College Board', 'Khan', 'transversal', 'triangle inequality', 'SAT-style', 'SAT-Style',
                 'SAT Math Series', 'Similar Figures', 'digital-test', 'Ratios, Rates'):
        assert word not in body, 'shell text survived: ' + word
    assert chr(8212) not in body, 'em dash in output'
    return html


if __name__ == '__main__':
    shell_path, out_path = sys.argv[1], sys.argv[2]
    out = build(open(shell_path, encoding='utf-8').read())
    open(out_path, 'w', encoding='utf-8').write(out)
    print('wrote', out_path, len(out), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', len(FIGS), 'figures')
