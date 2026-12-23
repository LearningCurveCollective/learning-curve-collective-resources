#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math sheet Arcs, Sectors and Angles (needs sympy).
Run: python3 verify_arcs_sectors.py   -> prints the number of checks; exits non-zero on any failure.

Four layers, so that a number cannot change in build_arcs_sectors.py without this script noticing:

1. QUESTIONS. Each question is typed again here as data (its given numbers, in the order the page prints
   them). The numbers printed in the question have to match that list.
2. ANSWERS. Every answer is recomputed here from that data with exact fractions or sympy and compared with
   what the builder stores: the accepted typed forms, the index of the correct choice, the choice strings.
3. EQUATIONS. Every equation printed in a rule, a solution, an explanation or a common mistake that is
   made only of numbers (or of the letters whose values a question leads to) is read from the page text,
   turned into arithmetic and tested, with pi kept as a number.
4. NUMBERS IN SENTENCES. Every number in a solution, an explanation or a common mistake has to be one the
   question states or one this script computed for that question. The rules tab is checked the same way,
   rule by rule, and its examples are also recomputed one by one.
The figures are checked against the questions: side ratios, angles and right angles as drawn."""
import math, os, re, sys
from fractions import Fraction as F
import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_arcs_sectors as B

n_checks = 0
def ok(cond, what):
    global n_checks
    n_checks += 1
    assert bool(cond), 'FAILED: ' + what

# ----------------------------------------------------------------------------------------- reading the page
NUM = re.compile(r'\d+\.\d+|\d+')
MATH = re.compile(r'\$((?:\\.|[^$\\])+?)\$')

def toks(text):
    """The numbers a piece of text prints, in order. Step labels, squares and degree marks are not numbers of the question."""
    t = re.sub(r'<strong>Step \d+', '', text)
    t = re.sub(r'<[^>]+>|&#?\w+;', ' ', t)
    t = re.sub(r'Rule \d+|Example [A-D]|Move \d+|Desmos \d|Math \d+B?', '', t)
    t = t.replace('^2', '').replace('^\\circ', '')
    return NUM.findall(t)

def pin(text, numbers, what):
    ok(toks(text) == [str(v) for v in numbers], what + ': prints the numbers ' + ' '.join(str(v) for v in numbers) + ' (found ' + ' '.join(toks(text)) + ')')

def within(text, allowed, what):
    extra = [t for t in toks(text) if t not in set(str(v) for v in allowed)]
    ok(not extra, what + ': every number is given or computed (unexpected: ' + ' '.join(extra) + ')')

def says(text, piece, what, times=1):
    ok(text.count(piece) == times, what + ': the text says ' + piece)

DEG = math.pi / 180
NS = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan, 'sqrt': math.sqrt, 'pi': math.pi, 'DEG': DEG,
      'SQsin': lambda t: math.sin(t) ** 2, 'SQcos': lambda t: math.cos(t) ** 2, 'SQtan': lambda t: math.tan(t) ** 2}

def to_py(s):
    s = s.replace('\\left', '').replace('\\right', '').replace('\\,', ' ').replace('&nbsp;', ' ')
    s = re.sub(r'\\text\{[^}]*\}', ' TEXT ', s)
    s = s.replace('\\dfrac', '\\frac').replace('\\tfrac', '\\frac')
    s = re.sub(r'\\div\s*(\d*\\pi)', r'/(\1)', s)                     # 'divided by 2 pi' divides by the whole of it
    for _ in range(12):
        s2 = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
        s2 = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', s2)
        s2 = re.sub(r'\\overline\{([^{}]*)\}', r'\1', s2)
        if s2 == s: break
        s = s2
    s = s.replace('^\\circ', '*DEG')
    s = re.sub(r'\\(sin|cos|tan)\^2', r'SQ\1', s)
    s = re.sub(r'\\(sin|cos|tan)', r'\1', s)
    s = re.sub(r'\b(SQsin|SQcos|SQtan|sin|cos|tan)\(([^()]*)\)\*DEG', r'\1((\2)*DEG)', s)   # sin(4x - 10) degrees: the degree mark belongs to the angle
    s = s.replace('\\pi', 'pi').replace('\\cdot', '*').replace('\\div', '/').replace('\\theta', 'theta')
    s = re.sub(r'\^\{?(\d+)\}?', r'**\1', s)
    s = re.sub(r'\b(SQsin|SQcos|SQtan|sin|cos|tan)\s*(\d+(?:\.\d+)?\*DEG)', r'\1(\2)', s)
    s = re.sub(r'(\d)\s*([A-Za-z(])', r'\1*\2', s)
    s = re.sub(r'\)\s*\(', ')*(', s)
    return s

def sides(seg, ctx):
    """The values of the sides of an equation chain that are plain arithmetic (a side with a letter that has no value is left out).
    None when fewer than two sides can be computed."""
    if '=' not in seg or '<' in seg or '>' in seg or '\\neq' in seg: return None
    out = []
    for part in seg.split('='):
        part = part.strip().rstrip('.,;:')
        try:
            out.append(float(eval(to_py(part), {'__builtins__': {}}, dict(NS, **ctx))))
        except Exception:
            pass
    return out if len(out) >= 2 else None

N_EQ = [0]
def equations(text, what, ctx=None, need=0, wrong=()):
    """Every equation in the text that is arithmetic (after the letters in ctx get their values) has to be true."""
    found = 0
    for m in MATH.finditer(text):
        v = sides(m.group(1), ctx or {})
        if v is None: continue
        found += 1; N_EQ[0] += 1
        if m.group(1) in wrong:                      # an equation the sentence itself calls not true
            ok(any(abs(v[0] - w) > 1e-6 for w in v[1:]), what + ': $' + m.group(1) + '$ is not true, as the sentence says'); continue
        ok(all(abs(v[0] - w) < 1e-9 * max(1, abs(v[0])) for w in v[1:]), what + ': $' + m.group(1) + '$ is true')
    ok(found >= need, what + ': at least %d equation(s) were tested (%d)' % (need, found))

def val(s):
    s = s.strip(); neg = s.startswith('-'); s = s.lstrip('-')
    if '/' in s:
        t, w = s.split('/'); v = F(t) / F(w)
    else:
        v = F('0' + s if s.startswith('.') else s)
    return -v if neg else v

def grid(item, true, what):
    """The accept list is: the true value first, then decimal forms (exact, or cut or rounded at 3 or more places), then an exact fraction at most."""
    acc = item['accept']; true = F(true)
    ok(val(acc[0]) == true, what + ': first accepted form ' + acc[0])
    for s in acc[1:]:
        v = val(s)
        if '/' in s: ok(v == true, what + ': accepted form ' + s)
        else: ok(abs(v - true) < F(1, 1000) and (v == true or len(s.split('.')[1]) >= 3), what + ': accepted form ' + s)
    for s in acc:                                    # a decimal is the value cut or rounded, never a different number
        if '.' in s and val(s) != true:
            d = len(s.split('.')[1]); cut = math.floor(true * 10 ** d) / F(10 ** d); rnd = F(round(true * 10 ** d), 10 ** d)
            ok(val(s) in (cut, rnd), what + ': ' + s + ' is the value cut or rounded')
    ok(len(set(acc)) == len(acc), what + ': no accepted form twice')

def tex(v):
    """A fraction as the builder writes a choice."""
    v = F(v)
    return '$%d$' % v if v.denominator == 1 else r'$\dfrac{%d}{%d}$' % (v.numerator, v.denominator)

def mc(item, strings, values, true, what, key='opts'):
    ok(item[key] == strings, what + ': choice strings match the builder')
    hits = [i for i, v in enumerate(values) if sp.simplify(sp.nsimplify(v) - sp.nsimplify(true)) == 0]
    ok(len(hits) == 1, what + ': one correct choice (found %d)' % len(hits))
    ok(item['correct'] == hits[0], what + ': the builder marks choice %d' % hits[0])
    ok(len(set(strings)) == 4, what + ': four different choices')

def mc_flags(item, strings, flags, what, key='opts'):
    ok(item[key] == strings, what + ': choice strings match the builder')
    ok(flags.count(True) == 1 and item['correct'] == flags.index(True), what + ': one correct choice, and the builder marks it')

def hyp(a, b):
    c = sp.sqrt(a * a + b * b); assert c.is_Integer, (a, b); return int(c)
def leg(c, a):
    b = sp.sqrt(c * c - a * a); assert b.is_Integer, (c, a); return int(b)

S, FL, G, C, X = B.STEPS, B.FLUENCY, B.GAUNTLET, B.CHALLENGE, B.EXIT
ok((len(S), [len(s['items']) for s in FL], len(G), len(C), len(X)) == (6, [8, 6, 6, 6], 8, 5, 3), 'the counts of steps and questions')
PI = sp.pi
def arc_deg(r, x): return sp.Rational(x, 360) * 2 * PI * r
def sec_deg(r, x): return sp.Rational(x, 360) * PI * r ** 2
def arc_rad(r, th): return r * th
def sec_rad(r, th): return sp.Rational(1, 2) * r ** 2 * th
def kpi(v):
    """An amount written as k pi: the k."""
    k = sp.nsimplify(v / PI); assert k.is_Rational, v; return F(int(k.p), int(k.q))
def ptex(k):
    """k pi as the builder writes a choice."""
    k = F(k); return r'$%d\pi$' % k if k.denominator == 1 else r'$\dfrac{%d\pi}{%d}$' % (k.numerator, k.denominator)

# ============================================================================================ TAB 1: RULES
cards = re.split(r'<div class="ref-rule(?= ess">|">)', B.RULES)
intro, cards = cards[0], cards[1:]
mist = cards[-1].split('<hr class="ref-divider">')[1]; cards[-1] = cards[-1].split('<hr class="ref-divider">')[0]
ok(len(cards) == 6, 'six rules')
ok([c.startswith(' ess">') for c in cards] == [True] * 4 + [False] * 2, 'rules 1 to 4 are starred, 5 and 6 are not')
for n, c in enumerate(cards, 1): says(c, 'Rule %d</span>' % n, 'rule %d is numbered in order' % n)
def exs(card):
    return dict(re.findall(r'<span class="exlab">Example ([A-D])</span>(.*?)</div>', card, flags=re.S))
within(re.search(r'<p class="ref-intro">(.*?)</p>', intro, flags=re.S).group(1), [], 'rules intro')
says(intro, 'href="' + B.CIRC_URL + '" ' + B.A_STYLE + '>Circle Equations</a>', 'the intro links the Circle Equations sheet by its topic name')
says(intro, 'If radians are new to you, start with the short box before Rule 1', 'the intro points to the radians box')
ok('SAT Math' not in B.RULES and 'companion' not in B.RULES, 'the rules tab names other sheets by topic, never by number')

# The radians box: a short card between the legend and Rule 1. It is not a numbered rule.
box = B.RADIANS_BOX
ok(B.RULES.count('<div class="ref-rule radians">') == 1 and intro.endswith(box) and intro.index('<div class="legend">') < intro.index(box), 'one radians box, after the legend and right before Rule 1')
says(box, '<span class="rtag">Before you start</span><span class="rname">Radians in brief</span>', 'radians box heading')
ok('&#9733;' not in box and 'Rule' not in re.search(r'<div class="ref-rule-line">(.*?)</div>', box).group(1), 'the radians box is not a starred or numbered rule')
rows = re.findall(r'<div class="flabel">(.*?)</div><div class="fmath">(.*?)</div>', box)
ok([r[0] for r in rows] == ['the fact to keep', 'radians to degrees', 'degrees to radians', 'a quick route'], 'radians box: four rows')
ok(dict(rows)['the fact to keep'] == r'$\pi \text{ radians} = 180^\circ$' and dict(rows)['radians to degrees'] == r'multiply by $\dfrac{180}{\pi}$' and dict(rows)['degrees to radians'] == r'multiply by $\dfrac{\pi}{180}$'
   and dict(rows)['a quick route'] == r'to go from radians to degrees, replace $\pi$ with $180^\circ$', 'radians box: the fact, and a factor for each direction')
ok(sp.deg(PI) == 180 and sp.rad(180) == PI and sp.deg(1) == 180 / PI and sp.rad(1) == PI / 180, 'pi radians is 180 degrees, and the two factors are 180 / pi and pi / 180')
says(box, r'Half of a full turn is $180^\circ$, and it is also $\pi$ radians', 'radians box lead'); ok(F(360, 2) == 180 and 2 * PI / 2 == PI, 'half of a full turn is 180 degrees and pi radians')
bex = re.findall(r'<span class="exlab">Example</span>(.*?)</div>', box, flags=re.S)
ok(len(bex) == 1, 'radians box: one worked example')
pin(bex[0], [2, 3, 2, 3, 180, 120, 120, 120, 180, 2, 3], 'radians box example')
ok(sp.deg(2 * PI / 3) == 120 and sp.rad(120) == 2 * PI / 3 and sp.Rational(2, 3) * 180 == 120, 'radians box example: 2 pi / 3 radians is 120 degrees, in both directions')
equations(bex[0], 'radians box example', need=2)
says(bex[0], r'so the angle measures $120^\circ$. To go back, $120 \cdot \dfrac{\pi}{180} = \dfrac{2\pi}{3}$', 'radians box example goes both ways')
within(box, [180, 2, 3, 120], 'radians box')
says(box, 'For more on radians, see Rule 5 of <a href="' + B.TRIG_URL + '" ' + B.A_STYLE + '>Trigonometry</a>', 'the radians box links the Trigonometry sheet for more on radians')
ok(B.RULES.count(B.TRIG_URL) == 1, 'the rules tab links the Trigonometry sheet once, from the radians box')
trig_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build_trigonometry.py'), encoding='utf-8').read()
ok("rule(5, 'Degrees and radians'" in trig_src, 'Rule 5 of the Trigonometry sheet is its rule on degrees and radians')
says(cards[0], 'The radians box before this rule shows how to convert', 'rule 1 points back to the radians box')

# Rule 1
E = exs(cards[0])
pin(E['A'], [70, 70, 360, 70, 290], 'R1 A'); ok(360 - 70 == 290, 'R1 A')
pin(E['B'], [2, 5, 2, 5, 2, 1, 5, 360, 5, 72], 'R1 B'); ok(sp.Rational(2, 5) * PI / (2 * PI) == sp.Rational(1, 5) and F(360, 5) == 72 and sp.deg(2 * PI / 5) == 72, 'R1 B')
pin(E['C'], [3, 10, 3, 10, 360, 108], 'R1 C'); ok(F(3, 10) * 360 == 108, 'R1 C')
for k in 'ABC': equations(E[k], 'R1 ' + k, need=1)
within(cards[0], [360, 2, 180, 70, 290, 5, 1, 72, 3, 10, 108], 'rule 1')
for piece in (r'A full turn is $360^\circ$, which is $2\pi$ radians', r'$\dfrac{x}{360}$ for a central angle of $x^\circ$', r'$\dfrac{\theta}{2\pi}$ for a central angle of $\theta$ radians',
              r'the two arcs between the same points add to $360^\circ$', r'$\pi \text{ radians} = 180^\circ$'):
    says(cards[0], piece, 'R1 rows')

# Rule 2
E = exs(cards[1]); th, r_, x_ = sp.symbols('theta r x', positive=True)
pin(E['A'], [9, 140, 18, 140, 360, 18, 7], 'R2 A'); ok(2 * 9 == 18 and arc_deg(9, 140) == 7 * PI, 'R2 A')
pin(E['B'], [15, 2, 3, 15, 2, 3, 10], 'R2 B'); ok(arc_rad(15, 2 * PI / 3) == 10 * PI, 'R2 B')
pin(E['C'], [4, 16, 4, 16, 4, 45], 'R2 C'); ok(4 * PI / 16 == PI / 4 and sp.deg(PI / 4) == 45, 'R2 C')
pin(E['D'], [5, 50, 50, 360, 5, 36, 5, 36, 5, 36, 18], 'R2 D'); ok(F(50, 360) == F(5, 36) and 5 * F(36, 5) == 36 and F(36, 2) == 18 and arc_deg(18, 50) == 5 * PI, 'R2 D')
for k in 'ABCD': equations(E[k], 'R2 ' + k, need=1)
within(cards[1], [2, 360, 9, 140, 18, 7, 15, 3, 10, 4, 16, 45, 5, 50, 36], 'rule 2')
says(cards[1], r'$\text{arc length} = \dfrac{x}{360} \cdot 2\pi r$', 'R2 degrees'); says(cards[1], r'$\text{arc length} = r\theta$', 'R2 radians'); says(cards[1], r'$\dfrac{\theta}{2\pi} \cdot 2\pi r = r\theta$', 'R2 why')
ok(sp.simplify(th / (2 * PI) * 2 * PI * r_ - r_ * th) == 0 and sp.simplify(arc_deg(r_, 1) * sp.deg(th) - r_ * th) == 0, 'R2: the two arc formulas agree')
says(cards[1], r'Multiply it by $360$ for degrees, or by $2\pi$ for radians', 'R2 backward'); says(cards[1], r'Use $r\theta$ only when the angle is in radians', 'R2 note')

# Rule 3
E = exs(cards[2])
pin(E['A'], [8, 135, 64, 135, 360, 64, 24], 'R3 A'); ok(8 ** 2 == 64 and sec_deg(8, 135) == 24 * PI, 'R3 A')
pin(E['B'], [14, 3, 7, 1, 2, 196, 3, 7, 42], 'R3 B'); ok(14 ** 2 == 196 and sec_rad(14, 3 * PI / 7) == 42 * PI, 'R3 B')
pin(E['C'], [6, 15, 36, 15, 36, 5, 12, 5, 12, 360, 150], 'R3 C'); ok(6 ** 2 == 36 and F(15, 36) == F(5, 12) and F(5, 12) * 360 == 150 and sec_deg(6, 150) == 15 * PI, 'R3 C')
pin(E['D'], [36, 10, 324, 324, 360, 100, 90], 'R3 D'); ok(360 - 36 == 324 and 10 ** 2 == 100 and sec_deg(10, 324) == 90 * PI, 'R3 D')
for k in 'ABCD': equations(E[k], 'R3 ' + k, need=1)
within(cards[2], [360, 1, 2, 8, 135, 64, 24, 14, 3, 7, 196, 42, 6, 15, 36, 5, 12, 150, 10, 324, 100, 90], 'rule 3')
says(cards[2], r'$\text{sector area} = \dfrac{x}{360} \cdot \pi r^2$', 'R3 degrees'); says(cards[2], r'$\text{sector area} = \dfrac{1}{2} r^2\theta$', 'R3 radians'); says(cards[2], r'$\dfrac{\theta}{2\pi} \cdot \pi r^2 = \dfrac{1}{2} r^2\theta$', 'R3 why')
says(cards[2], r'$\dfrac{\text{central angle}}{360^\circ} = \dfrac{\text{arc length}}{2\pi r}$, and both equal $\dfrac{\text{sector area}}{\pi r^2}$', 'R3 one fraction')
ok(sp.simplify(th / (2 * PI) * PI * r_ ** 2 - r_ ** 2 * th / 2) == 0 and sp.simplify(sec_deg(r_, 1) * sp.deg(th) - r_ ** 2 * th / 2) == 0, 'R3: the two sector formulas agree')
says(cards[2], r'Arc length uses $r$, and sector area uses $r^2$. In radians, the sector formula also has the $\dfrac{1}{2}$', 'R3 note')

# Rule 4
E = exs(cards[3]); xx = sp.Symbol('x')
pin(E['A'], [7, 24, 7, 24, 625, 25], 'R4 A'); ok(7 ** 2 + 24 ** 2 == 625 and hyp(7, 24) == 25, 'R4 A')
pin(E['B'], [40, 180, 40, 140], 'R4 B'); ok(180 - 40 == 140, 'R4 B')
pin(E['C'], [3, 4, 10, 3, 4, 10, 7, 17], 'R4 C'); ok(sp.solve(sp.Eq(3 * xx - 4, xx + 10), xx) == [7] and 3 * 7 - 4 == 17 == 7 + 10, 'R4 C')
pin(E['D'], [80, 9, 100, 100, 360, 18, 5], 'R4 D'); ok(180 - 80 == 100 and arc_deg(9, 100) == 5 * PI, 'R4 D')
equations(E['A'], 'R4 A', need=1); equations(E['B'], 'R4 B', need=1); equations(E['C'], 'R4 C', {'x': 7}, need=2); equations(E['D'], 'R4 D', need=1)
within(cards[3], [90, 180, 360, 7, 24, 625, 25, 40, 140, 3, 4, 10, 17, 80, 9, 100, 18, 5], 'rule 4')
for piece in (r'makes a $90^\circ$ angle with the tangent line', r'the same length: $QP = QR$', r'the angle at $O$ and the angle at $Q$ add to $180^\circ$', r'add to $360^\circ$, and two of them are $90^\circ$'):
    says(cards[3], piece, 'R4 rows')
ok(360 - 90 - 90 == 180, 'R4: the other two angles of the quadrilateral add to 180')

# Rule 5
E = exs(cards[4])
pin(E['A'], [124, 124, 2, 62], 'R5 A'); ok(F(124, 2) == 62, 'R5 A'); pin(E['B'], [48, 2, 48, 96], 'R5 B'); ok(2 * 48 == 96, 'R5 B')
pin(E['C'], [34, 16, 34, 16, 900, 30], 'R5 C'); ok(34 ** 2 - 16 ** 2 == 900 and leg(34, 16) == 30, 'R5 C')
for k in 'ABC': equations(E[k], 'R5 ' + k, need=1)
within(cards[4], [1, 2, 180, 124, 62, 48, 96, 34, 16, 900, 30], 'rule 5')
says(cards[4], r'an inscribed angle is $\dfrac{1}{2}$ of the central angle on the same arc', 'R5 rule'); says(cards[4], r'is a right angle, because its arc is $180^\circ$', 'R5 semicircle'); ok(F(180, 2) == 90, 'R5: half of 180 is a right angle')
# the inscribed angle theorem, on coordinates: for points on a circle, the angle at C is half of the angle at O
def ang_at(at, p, q):
    a1 = math.atan2(p[1] - at[1], p[0] - at[0]); a2 = math.atan2(q[1] - at[1], q[0] - at[0]); d = abs(a1 - a2) % (2 * math.pi)
    return min(d, 2 * math.pi - d) / DEG
for (ta, tb, tc) in ((208, 332, 90), (223, 297, 82), (10, 130, 250)):
    pa, pb, pc = [(math.cos(t * DEG), math.sin(t * DEG)) for t in (ta, tb, tc)]
    ok(abs(ang_at(pc, pa, pb) - ang_at((0, 0), pa, pb) / 2) < 1e-9, 'the inscribed angle is half of the central angle (points at %d, %d, %d)' % (ta, tb, tc))

# Rule 6
E = exs(cards[5]); a_, b_, c_ = sp.symbols('a b c', positive=True)
pin(E['A'], [12, 16, 12, 16, 400, 20, 12, 16, 20, 2, 4], 'R6 A'); ok(12 ** 2 + 16 ** 2 == 400 and hyp(12, 16) == 20 and F(12 + 16 - 20, 2) == 4, 'R6 A')
pin(E['B'], [12, 4, 8, 16, 4, 12, 8, 12, 20], 'R6 B'); ok((12 - 4, 16 - 4) == (8, 12) and 8 + 12 == 20, 'R6 B')
equations(E['A'], 'R6 A', need=2); equations(E['B'], 'R6 B', need=3)
within(cards[5], [2, 12, 16, 400, 20, 4, 8], 'rule 6')
says(cards[5], r'$r = \dfrac{a + b - c}{2}$', 'R6 formula'); says(cards[5], r'$(a - r) + (b - r) = c$', 'R6 why')
ok(sp.solve(sp.Eq((a_ - r_) + (b_ - r_), c_), r_) == [(a_ + b_ - c_) / 2], 'R6: the formula follows from the tangent segments')
# and on coordinates: the circle with that radius, centered at (r, r), touches the hypotenuse
for (la, lb) in ((12, 16), (21, 72), (24, 32), (14, 48), (6, 8)):
    lc = hyp(la, lb); rr = F(la + lb - lc, 2); dist = abs(lb * rr + la * rr - la * lb) / F(lc); ok(dist == rr, 'R6: the inscribed circle of the %d-%d-%d triangle has radius %s' % (la, lb, lc, rr))

# Common mistakes
ms = re.findall(r'<div class="ref-case">.*?<span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', mist, flags=re.S)
ok(len(ms) == 6 and [int(v) for v in re.findall(r'Common mistake (\d+)</span>', mist)] == list(range(1, 7)), 'six common mistakes, numbered in order')
pin(ms[0][1], [90, 2, 90, 20, 10], 'mistake 1'); ok(arc_deg(2, 90) == PI and arc_deg(20, 90) == 10 * PI, 'mistake 1')
pin(ms[1][1], [9, 140, 7, 22, 9, 140, 1260], 'mistake 2'); ok(arc_deg(9, 140) == 7 * PI and round(7 * math.pi) == 22 and 9 * 140 == 1260 and 1260 > 18 * math.pi, 'mistake 2')
pin(ms[2][1], [16, 8, 64, 256], 'mistake 3'); ok(F(16, 2) == 8 and 8 ** 2 == 64 and 16 ** 2 == 256, 'mistake 3')
pin(ms[3][1], [14, 3, 7, 1, 2, 14, 3, 7, 42, 14, 3, 7, 6], 'mistake 4'); ok(sec_rad(14, 3 * PI / 7) == 42 * PI and arc_rad(14, 3 * PI / 7) == 6 * PI, 'mistake 4'); equations(ms[3][1], 'mistake 4', need=2)
pin(ms[4][1], [180, 40, 140], 'mistake 5'); ok(180 - 40 == 140, 'mistake 5')
pin(ms[5][1], [48, 96, 48], 'mistake 6'); ok(2 * 48 == 96, 'mistake 6')
within(' '.join(n for n, _ in ms), [1, 2], 'mistake names')
says(ms[1][1], r'the arc length is $7\pi$, which is about $22$', 'mistake 2'); says(ms[2][1], r'The area is $64\pi$, not $256\pi$', 'mistake 3'); says(ms[4][1], r'If the tangents meet at $40^\circ$, the central angle is $140^\circ$', 'mistake 5')
says(ms[5][1], r'An inscribed angle of $48^\circ$ cuts off an arc of $96^\circ$, not $48^\circ$', 'mistake 6')

# ============================================================================================ questions
def item(what, q, given, texts, derived, ctx=None, need=0, wrong=()):
    """q: the question text; given: the numbers it prints; texts: the solution, explanation and common-mistake texts;
    derived: the numbers this script computed for the question. ctx gives letters their values in the first text only."""
    pin(q, given, what)
    steps = [int(v) for v in re.findall(r'<strong>Step (\d+)', texts[0])]
    ok(steps == list(range(1, len(steps) + 1)), what + ': the solution steps are numbered in order')
    for i, t in enumerate(texts):
        within(t, list(given) + list(derived), what + ' text %d' % (i + 1))
        equations(t, what + ' text %d' % (i + 1), ctx if i == 0 else None, need if i == 0 else 0, wrong)

# ---- steps
ok([s['ess'] for s in S] == [True] * 4 + [False] * 2 and B.LAST_STARRED_STEP_INDEX == 3, 'steps 1 to 4 are starred')
for i, s in enumerate(S): says(s['name'], 'Rule %d:' % (i + 1), 'step %d is named for its rule' % (i + 1)); within(s['rule'], [360, 2, 1, 90], 'step %d rule line' % (i + 1)); within(s['say'], [180], 'step %d lead' % (i + 1))
says(S[0]['rule'], r'$\dfrac{x}{360}$ in degrees, $\dfrac{\theta}{2\pi}$ in radians', 'step 1 rule line'); says(S[1]['rule'], r'degrees: $\dfrac{x}{360} \cdot 2\pi r$ &nbsp;·&nbsp; radians: $r\theta$', 'step 2 rule line')
says(S[2]['rule'], r'degrees: $\dfrac{x}{360} \cdot \pi r^2$ &nbsp;·&nbsp; radians: $\dfrac{1}{2} r^2\theta$', 'step 3 rule line'); says(S[3]['rule'], r'meet at $90^\circ$', 'step 4 rule line')
says(S[4]['rule'], r'inscribed angle $= \dfrac{1}{2}$ of the central angle on the same arc', 'step 5 rule line'); says(S[5]['rule'], r'$r = \dfrac{a + b - c}{2}$', 'step 6 rule line')
ok([s.get('fig') for s in S] == [None, None, 's3', 's4', 's5', None], 'step figures')

s = S[0]; item('S1', s['prob'], [7, 20], [s['sol'], s['trap']], [360, 18, 126, 180], need=1)
ok(F(7, 20) * 360 == 126 and F(360, 20) == 18 and 7 * 18 == 126, 'S1: 126 degrees'); says(s['sol'], r'Angle $AOB$ measures $126^\circ$', 'S1 answer'); says(s['trap'], r'Multiplying by $180$', 'S1 mistake')
item('S1 micro', s['micro']['q'], [54], [s['micro']['exp']], [360, 3, 20, 18], need=3); grid(s['micro'], F(54, 360), 'S1 micro'); ok(s['micro']['accept'][0] == '3/20', 'S1 micro: fraction first')

s = S[1]; v = arc_deg(48, 75)
item('S2', s['prob'], [48, 75], [s['sol'], s['trap']], [2, 96, 360, 5, 24, 20, 10], {'k': 20}, need=4)
ok(2 * 48 == 96 and F(75, 360) == F(5, 24) and kpi(v) == 20 and F(5, 24) * 48 == 10, 'S2: arc length 20 pi; the mistake gives 10 pi'); says(s['sol'], r'so $k = 20$', 'S2 answer'); says(s['trap'], r'Using $48\pi$ as the circumference, which gives $10\pi$', 'S2 mistake')
says(s['prob'], r'radius of $48$. A central angle of the circle measures $75^\circ$', 'S2')
v = arc_rad(21, 4 * PI / 7); item('S2 micro', s['micro']['q'], [21, 4, 7], [s['micro']['exp']], [12], need=1); grid(s['micro'], kpi(v), 'S2 micro'); says(s['micro']['q'], r'radius of $21$. A central angle measures $\dfrac{4\pi}{7}$ radians', 'S2 micro')

s = S[2]; v = sec_deg(9, 160)
item('S3', s['prob'], [9, 160], [s['sol'], s['trap']], [81, 360, 4, 36, 8, 18], {'k': 36}, need=4)
ok(9 ** 2 == 81 and F(160, 360) == F(4, 9) and kpi(v) == 36 and kpi(arc_deg(9, 160)) == 8 and 2 * 9 == 18, 'S3: sector area 36 pi; the arc length is 8 pi'); says(s['sol'], r'so $k = 36$', 'S3 answer'); says(s['trap'], r'Answering $8$', 'S3 mistake')
says(s['prob'], r'a radius of $9$. The measure of angle $AOB$ is $160^\circ$. The area of the shaded sector', 'S3')
v = sec_rad(4, 5 * PI / 8); item('S3 micro', s['micro']['q'], [4, 5, 8], [s['micro']['exp']], [1, 2, 16], need=1); grid(s['micro'], kpi(v), 'S3 micro'); ok(4 ** 2 == 16, 'S3 micro'); says(s['micro']['q'], r'radius of $4$. A sector has a central angle of $\dfrac{5\pi}{8}$ radians', 'S3 micro')

s = S[3]
item('S4', s['prob'], [128], [s['sol'], s['trap']], [90, 360, 308, 52, 64, 180], need=1)
ok(90 + 90 + 128 == 308 and 360 - 308 == 52 and 180 - 128 == 52 and F(128, 2) == 64, 'S4: 52 degrees'); says(s['sol'], r'Angle $PQR$ measures $360 - 308 = 52$ degrees', 'S4 answer'); says(s['sol'], r'$90 + 90 + 128 + \text{angle } PQR = 360$', 'S4 sum')
says(s['trap'], r'Answering $128$ or $64$', 'S4 mistake'); says(s['prob'], r'The measure of angle $POR$ is $128^\circ$. What is the measure of angle $PQR$', 'S4')
item('S4 micro', s['micro']['q'], [24, 51], [s['micro']['exp']], [2025, 45], need=1); grid(s['micro'], leg(51, 24), 'S4 micro'); ok(51 ** 2 - 24 ** 2 == 2025, 'S4 micro'); says(s['micro']['q'], r'If $OP = 24$ and $OQ = 51$, then $PQ =$', 'S4 micro')

s = S[4]
item('S5', s['prob'], [37], [s['sol'], s['trap']], [2, 74], need=1); ok(2 * 37 == 74, 'S5'); says(s['sol'], r'Angle $AOB$ measures $74^\circ$', 'S5 answer'); says(s['prob'], r'The measure of angle $ACB$ is $37^\circ$. What is the measure of angle $AOB$', 'S5')
item('S5 micro', s['micro']['q'], [28], [s['micro']['exp']], [90, 62], need=1); grid(s['micro'], 90 - 28, 'S5 micro'); says(s['micro']['q'], r'If angle $ABC$ measures $28^\circ$, the measure of angle $BAC$', 'S5 micro')

s = S[5]; h = hyp(21, 72); rr = F(21 + 72 - h, 2)
item('S6', s['prob'], [21, 72], [s['sol'], s['trap']], [5625, 75, 2, 18, 9, 12, 63], need=5); ok(21 ** 2 + 72 ** 2 == 5625 and h == 75 and rr == 9 and (21 - 9, 72 - 9) == (12, 63) and 21 + 72 - 75 == 18, 'S6: radius 9')
says(s['sol'], r'$r = \dfrac{21 + 72 - 75}{2} = \dfrac{18}{2} = 9$', 'S6 answer'); says(s['trap'], r'Stopping at $18$', 'S6 mistake'); says(s['trap'], r'Divide by $2$ for the radius', 'S6 mistake')
h2 = hyp(24, 32); item('S6 micro', s['micro']['q'], [24, 32], [s['micro']['exp']], [1600, 40, 2, 8], need=2); grid(s['micro'], F(24 + 32 - h2, 2), 'S6 micro'); ok(24 ** 2 + 32 ** 2 == 1600 and h2 == 40, 'S6 micro')

# ---- skill practice
ok([sec['sec'] for sec in FL] == ['A. Fractions of a circle and radians', 'B. Arc length', 'C. Sector area', 'D. Tangent lines, inscribed angles and inscribed circles'], 'skill practice sections')
a = FL[0]['items']
item('A1', a[0]['q'], [90], [a[0]['exp']], [360, 1, 4], need=1); grid(a[0], F(90, 360), 'A1')
item('A2', a[1]['q'], [3], [a[1]['exp']], [2, 1, 6], need=1); grid(a[1], F(1, 3) / 2, 'A2'); says(a[1]['q'], r'$\dfrac{\pi}{3}$ radians. Its arc is what fraction', 'A2')
item('A3', a[2]['q'], [11, 18], [a[2]['exp']], [360, 20, 220], need=1); grid(a[2], F(11, 18) * 360, 'A3')
item('A4', a[3]['q'], [145], [a[3]['exp']], [360, 215], need=1); grid(a[3], 360 - 145, 'A4'); says(a[3]['q'], 'Minor arc $AB$ measures $145^\\circ$. The measure of major arc $AB$', 'A4')
item('A5', a[4]['q'], [3, 2], [a[4]['exp']], [4], need=1); grid(a[4], F(3, 2) / 2, 'A5'); says(a[4]['q'], r'$\dfrac{3\pi}{2}$ radians. Its arc is what fraction', 'A5')
mc_flags(a[5], [r'The arc measures $20^\circ$.', r'The arc measures $40^\circ$.', r'The arc measures $80^\circ$.', 'The arc has a length of $40$.'], [False, True, False, False], 'A6'); item('A6', a[5]['q'], [40], [a[5]['exp']], [])
# A7 and A8 practise the radians box. They are the last two of the section, so the six questions before them keep their places.
ok([bool(q.get('mc')) for q in a] == [False] * 5 + [True, False, False], 'section A: six questions on fractions of a circle, then two conversions')
item('A7', a[6]['q'], [5, 6], [a[6]['exp']], [180, 150], need=1); grid(a[6], int(sp.deg(5 * PI / 6)), 'A7')
ok(sp.deg(5 * PI / 6) == 150 and sp.rad(150) == 5 * PI / 6 and F(5, 6) * 180 == 150, 'A7: 5 pi / 6 radians is 150 degrees')
says(a[6]['q'], r'An angle measures $\dfrac{5\pi}{6}$ radians. Its measure, in degrees, is', 'A7'); says(a[6]['exp'], r'Multiply by $\dfrac{180}{\pi}$', 'A7 uses the factor for radians to degrees')
item('A8', a[7]['q'], [225], [a[7]['exp']], [180, 5, 4], {'k': 1.25}, need=2); grid(a[7], kpi(sp.rad(225)), 'A8'); ok(a[7]['accept'] == ['5/4', '1.25'], 'A8: fraction first, then the exact decimal')
ok(sp.rad(225) == 5 * PI / 4 and sp.deg(5 * PI / 4) == 225 and F(225, 180) == F(5, 4), 'A8: 225 degrees is 5 pi / 4 radians')
says(a[7]['q'], r'An angle measures $225^\circ$. In radians, its measure is $k\pi$. The value of $k$ is', 'A8'); says(a[7]['exp'], r'Multiply by $\dfrac{\pi}{180}$', 'A8 uses the factor for degrees to radians')
ok(len({(2, 3), (5, 6), (5, 4)}) == 3, 'the box example and the two conversion questions use three different angles')

b = FL[1]['items']
for j, (given, v, derived) in enumerate([([6, 90], arc_deg(6, 90), [12, 360, 3]), ([30, 48], arc_deg(30, 48), [60, 360, 8]),
                                         ([5, 2, 5], arc_rad(5, 2 * PI / 5), []), ([20, 3, 4], arc_rad(20, 3 * PI / 4), [15])]):
    item('B%d' % (j + 1), b[j]['q'], given, [b[j]['exp']], derived, need=1); grid(b[j], kpi(v), 'B%d' % (j + 1))
    says(b[j]['q'], r'The arc length is $k\pi$. The value of $k$ is', 'B%d asks for the arc length' % (j + 1)); says(b[j]['q'], 'The radius is $%d$ and the central angle is' % given[0], 'B%d gives the radius' % (j + 1))
ok(2 * 6 == 12 and 2 * 30 == 60, 'B1, B2: circumferences'); says(b[0]['q'], r'central angle is $90^\circ$', 'B1'); says(b[1]['q'], r'central angle is $48^\circ$', 'B2')
says(b[2]['q'], r'central angle is $\dfrac{2\pi}{5}$ radians', 'B3'); says(b[3]['q'], r'central angle is $\dfrac{3\pi}{4}$ radians', 'B4')
item('B5', b[4]['q'], [6, 27], [b[4]['exp']], [54, 1, 9, 360, 40], need=2); grid(b[4], F(6, 2 * 27) * 360, 'B5'); ok(arc_deg(27, 40) == 6 * PI and 2 * 27 == 54, 'B5')
rad = sp.solve(sp.Eq(r_ * 3 * PI / 8, 9 * PI), r_); item('B6', b[5]['q'], [9, 3, 8], [b[5]['exp']], [24], need=1); grid(b[5], rad[0], 'B6'); ok(rad == [24], 'B6')
says(b[5]['q'], r'An arc of length $9\pi$ has a central angle of $\dfrac{3\pi}{8}$ radians. The radius of the circle is', 'B6'); says(b[4]['q'], r'An arc of length $6\pi$ is on a circle with radius $27$', 'B5')

c = FL[2]['items']
for j, (given, v, derived) in enumerate([([2, 90], sec_deg(2, 90), [4, 360]), ([3, 120], sec_deg(3, 120), [9, 360]),
                                         ([6, 2], sec_rad(6, PI / 2), [1, 36, 9]), ([10, 4, 5], sec_rad(10, 4 * PI / 5), [1, 2, 100, 40])]):
    item('C%d' % (j + 1), c[j]['q'], given, [c[j]['exp']], derived, need=1); grid(c[j], kpi(v), 'C%d' % (j + 1))
    says(c[j]['q'], r'The sector area is $k\pi$. The value of $k$ is', 'C%d asks for the sector area' % (j + 1)); says(c[j]['q'], 'The radius is $%d$ and the central angle is' % given[0], 'C%d gives the radius' % (j + 1))
says(c[0]['q'], r'central angle is $90^\circ$', 'C1'); says(c[1]['q'], r'central angle is $120^\circ$', 'C2'); says(c[2]['q'], r'central angle is $\dfrac{\pi}{2}$ radians', 'C3'); says(c[3]['q'], r'central angle is $\dfrac{4\pi}{5}$ radians', 'C4')
ok((2 ** 2, 3 ** 2, 6 ** 2, 10 ** 2) == (4, 9, 36, 100), 'C1 to C4: squares of the radii')
item('C5', c[4]['q'], [5, 10], [c[4]['exp']], [25, 2, 360, 144], need=2); grid(c[4], F(10, 25) * 360, 'C5'); ok(sec_deg(5, 144) == 10 * PI and 5 ** 2 == 25, 'C5')
item('C6', c[5]['q'], [40, 25], [c[5]['exp']], [360, 1, 9, 225, 15], need=2); grid(c[5], 15, 'C6'); ok(F(40, 360) == F(1, 9) and 9 * 25 == 225 and 15 ** 2 == 225 and sec_deg(15, 40) == 25 * PI, 'C6')
says(c[4]['q'], r'A sector of a circle with radius $5$ has an area of $10\pi$', 'C5'); says(c[5]['q'], r'A sector with a central angle of $40^\circ$ has an area of $25\pi$. The radius of the circle is', 'C6')

d = FL[3]['items']
item('D1', d[0]['q'], [], [d[0]['exp']], []); grid(d[0], 90, 'D1')
item('D2', d[1]['q'], [19], [d[1]['exp']], []); grid(d[1], 19, 'D2')
item('D3', d[2]['q'], [66], [d[2]['exp']], [180, 114], need=1); grid(d[2], 180 - 66, 'D3'); says(d[2]['q'], r'Angle $PQR$ measures $66^\circ$. The measure of angle $POR$', 'D3')
item('D4', d[3]['q'], [150], [d[3]['exp']], [2, 75], need=1); grid(d[3], F(150, 2), 'D4'); says(d[3]['q'], r'A central angle measures $150^\circ$. An inscribed angle', 'D4')
item('D5', d[4]['q'], [55], [d[4]['exp']], [2, 110], need=1); grid(d[4], 2 * 55, 'D5'); says(d[4]['q'], r'An inscribed angle measures $55^\circ$. The measure of the arc', 'D5')
item('D6', d[5]['q'], [6, 8, 10], [d[5]['exp']], [2], need=1); grid(d[5], F(6 + 8 - 10, 2), 'D6'); ok(hyp(6, 8) == 10, 'D6')

# ---- practice set
ok([q['diff'] for q in G] == ['Easy'] * 2 + ['Medium'] * 4 + ['Medium-hard'] * 2 and all(q['ess'] for q in G), 'practice: difficulty order, all on starred rules')
ok([q['type'] for q in G] == ['mc', 'ne', 'mc', 'ne', 'ne', 'mc', 'ne', 'mc'] and [q.get('fig') for q in G] == [None, None, 'g3', None, 'g5', None, 'g7', None], 'practice: formats and figures')
q = G[0]; v = sp.Rational(45, 360) * 72 * PI
mc(q, [ptex(9), ptex(18), ptex(36), ptex(45)], [9 * PI, 18 * PI, 36 * PI, 45 * PI], v, 'G1', key='options')
item('G1', q['stem'], [72, 45], [q['sol'], q['trap']], [360, 1, 8, 9, 4, 90], need=2); ok(F(45, 360) == F(1, 8) and F(72, 8) == 9 and F(90, 360) == F(1, 4) and F(72, 4) == 18 and F(72, 2) == 36, 'G1'); says(q['stem'], r'circumference of $72\pi$. A central angle of the circle measures $45^\circ$', 'G1')
q = G[1]; v = sec_deg(6, 100)
item('G2', q['stem'], [6, 100], [q['sol'], q['trap']], [36, 360, 5, 18, 10, 12, 3], {'k': 10}, need=3); grid(q, kpi(v), 'G2'); ok(F(100, 360) == F(5, 18) and 6 ** 2 == 36 and 2 * 6 == 12 and kpi(arc_deg(6, 100)) == F(10, 3), 'G2')
says(q['trap'], r'an arc length of $\dfrac{10\pi}{3}$', 'G2 mistake'); says(q['stem'], r'radius of $6$. A sector of the circle has a central angle of $100^\circ$. The area of the sector', 'G2')
q = G[2]; v = arc_rad(20, 7 * PI / 10)
mc(q, [ptex(7), ptex(14), ptex(28), ptex(140)], [7 * PI, 14 * PI, 28 * PI, 140 * PI], v, 'G3', key='options')
item('G3', q['stem'], [20, 7, 10], [q['sol'], q['trap']], [14, 1, 2, 140], need=1); ok(sec_rad(20, 7 * PI / 10) == 140 * PI and 2 * 20 * F(7, 10) == 28, 'G3: the other choices'); says(q['stem'], r'a radius of $20$. The measure of angle $AOB$ is $\dfrac{7\pi}{10}$ radians. What is the length of minor arc $AB$?', 'G3')
q = G[3]; v = sec_rad(16, 3 * PI / 8)
item('G4', q['stem'], [16, 3, 8], [q['sol'], q['trap']], [1, 2, 256, 48, 6, 96], {'k': 48}, need=2); grid(q, kpi(v), 'G4'); ok(16 ** 2 == 256 and kpi(arc_rad(16, 3 * PI / 8)) == 6 and 2 * 48 == 96, 'G4')
says(q['stem'], r'radius of $16$. A sector of the circle has a central angle of $\dfrac{3\pi}{8}$ radians. The area of the sector', 'G4'); says(q['trap'], r'Answering $6$ or $96$', 'G4 mistake')
q = G[4]; item('G5', q['stem'], [34], [q['sol'], q['trap']], [180, 146, 68], need=1); grid(q, 180 - 34, 'G5'); ok(2 * 34 == 68, 'G5'); says(q['stem'], r'The measure of angle $PQR$ is $34^\circ$. What is the measure of angle $POR$', 'G5'); says(q['trap'], r'Answering $34$ or $68$', 'G5 mistake')
q = G[5]; v = F(12, 2 * 27) * 360
mc(q, ['$40$', '$80$', '$120$', '$160$'], [40, 80, 120, 160], v, 'G6', key='options')
item('G6', q['stem'], [12, 27], [q['sol'], q['trap']], [54, 2, 9, 360, 80, 108], need=2); ok(2 * 27 == 54 and F(12, 54) == F(2, 9) and F(12, 108) * 360 == 40 and F(12, 27) * 360 == 160 and 4 * 27 == 108, 'G6: 80 degrees; the other choices')
says(q['stem'], r'has a length of $12\pi$. The radius of the circle is $27$', 'G6')
q = G[6]; v = arc_deg(24, 180 - 30)
item('G7', q['stem'], [30, 24], [q['sol'], q['trap']], [180, 150, 48, 360, 20, 4], {'k': 20}, need=2); grid(q, kpi(v), 'G7'); ok(2 * 24 == 48 and kpi(arc_deg(24, 30)) == 4, 'G7')
says(q['stem'], r'the measure of angle $PQR$ is $30^\circ$. The radius of the circle is $24$. The length of minor arc $PR$', 'G7'); says(q['sol'], r'so the central angle is $150^\circ$', 'G7 central angle'); says(q['trap'], r'which gives $4\pi$', 'G7 mistake')
q = G[7]; rad = sp.solve(sp.Eq(r_ * 3 * PI / 5, 6 * PI), r_); v = sec_rad(rad[0], 3 * PI / 5)
mc(q, [ptex(15), ptex(30), ptex(60), ptex(100)], [15 * PI, 30 * PI, 60 * PI, 100 * PI], v, 'G8', key='options')
item('G8', q['stem'], [3, 5, 6], [q['sol'], q['trap']], [10, 1, 2, 100, 30], {'r': 10}, need=2); ok(rad == [10] and PI * 10 ** 2 == 100 * PI and 2 * v == 60 * PI, 'G8: radius 10; the other choices')
says(q['stem'], r'a central angle of $\dfrac{3\pi}{5}$ radians cuts off an arc of length $6\pi$', 'G8')
for i, q in enumerate(G):
    if q['type'] == 'ne': ok(len(q['accept']) == 1 and '$' in q['label'], 'G%d: one whole-number answer and a label' % (i + 1))

# ---- challenge
ok([q['diff'] for q in C] == ['Medium-hard · geometry blend', 'Hard', 'Hard', 'Hard', 'Hard'] and [q['ess'] for q in C] == [True] * 3 + [False] * 2, 'challenge: difficulty and stars')
ok([q['type'] for q in C] == ['mc', 'ne', 'ne', 'ne', 'ne'] and [q.get('fig') for q in C] == ['c1', None, 'c3', None, None], 'challenge: formats and figures')
q = C[0]; v = sec_deg(10, 90) - sp.Rational(1, 2) * 10 * 10
mc(q, [r'$25\pi - 100$', r'$25\pi - 50$', r'$50\pi - 50$', r'$100\pi - 50$'], [25 * PI - 100, 25 * PI - 50, 50 * PI - 50, 100 * PI - 50], v, 'Ch1', key='options')
item('Ch1', q['stem'], [10], [q['sol'], q['trap']], [90, 360, 1, 4, 100, 25, 2, 50], need=2); ok(sec_deg(10, 90) == 25 * PI and F(1, 2) * 10 * 10 == 50, 'Ch1'); says(q['sol'], r'The shaded area is $25\pi - 50$', 'Ch1 answer'); says(q['stem'], r'a radius of $10$, and angle $AOB$ is a right angle', 'Ch1')
q = C[1]; v = arc_deg(9, 80)
item('Ch2', q['stem'], [9, 80, 18], [q['sol'], q['trap']], [360, 2, 4, 81], {'k': 4}, need=4); grid(q, kpi(v), 'Ch2'); ok(9 + 9 == 18 and F(80, 360) == F(2, 9) and kpi(sec_deg(9, 80)) == 18 and 9 ** 2 == 81, 'Ch2: perimeter 18 + 4 pi; the sector area is 18 pi')
says(q['stem'], r'radius of $9$ and a central angle of $80^\circ$. The perimeter of the sector is $18 + k\pi$', 'Ch2'); says(q['sol'], r'The perimeter is $18 + 4\pi$, so $k = 4$', 'Ch2 answer')
q = C[2]; qp = leg(53, 28); area = 2 * F(1, 2) * 28 * qp
item('Ch3', q['stem'], [28, 53], [q['sol'], q['trap']], [2025, 45, 1, 2, 630, 1260], need=3); grid(q, area, 'Ch3'); ok(53 ** 2 - 28 ** 2 == 2025 and qp == 45 and F(1, 2) * 28 * 45 == 630, 'Ch3: area 1260')
says(q['stem'], r'If $OP = 28$ and $OQ = 53$, what is the area of quadrilateral $OPQR$?', 'Ch3'); says(q['trap'], r'Answering $630$', 'Ch3 mistake')
q = C[3]; v = arc_deg(10, 2 * 54)
item('Ch4', q['stem'], [10, 54], [q['sol'], q['trap']], [2, 108, 20, 360, 3, 6], {'k': 6}, need=4); grid(q, kpi(v), 'Ch4'); ok(2 * 54 == 108 and F(108, 360) == F(3, 10) and 2 * 10 == 20 and kpi(arc_deg(10, 54)) == 3, 'Ch4: 6 pi; the mistake gives 3 pi')
says(q['stem'], r'a radius of $10$. Inscribed angle $ACB$ measures $54^\circ$', 'Ch4'); says(q['trap'], r'Answering $3$. That uses $54^\circ$ as the central angle', 'Ch4 mistake')
q = C[4]; h = hyp(14, 48); rr = F(14 + 48 - h, 2)
item('Ch5', q['stem'], [14, 48], [q['sol'], q['trap']], [2500, 50, 2, 6, 36, 12], {'k': 36, 'r': 6}, need=4); grid(q, rr ** 2, 'Ch5'); ok(14 ** 2 + 48 ** 2 == 2500 and h == 50 and rr == 6 and 2 * rr == 12, 'Ch5: radius 6, area 36 pi')
says(q['stem'], r'legs have lengths $14$ and $48$. The area of the circle is $k\pi$', 'Ch5'); says(q['trap'], r'Answering $6$ or $12$', 'Ch5 mistake')

# ---- exit
q = X[0]; mc(q, [ptex(5), ptex(10), ptex(15), ptex(75)], [5 * PI, 10 * PI, 15 * PI, 75 * PI], arc_deg(15, 120), 'X1'); item('X1', q['q'], [15, 120], [q['exp']], [30, 360, 10], need=1); ok(sec_deg(15, 120) == 75 * PI and 2 * 15 == 30, 'X1: choice D is the sector area')
q = X[1]; mc(q, [ptex(2), ptex(6), ptex(12), ptex(36)], [2 * PI, 6 * PI, 12 * PI, 36 * PI], sec_rad(6, PI / 3), 'X2'); item('X2', q['q'], [6, 3], [q['exp']], [1, 2, 36], need=1); ok(arc_rad(6, PI / 3) == 2 * PI, 'X2: choice A is the arc length')
q = X[2]; mc(q, [r'$29^\circ$', r'$58^\circ$', r'$116^\circ$', r'$122^\circ$'], [29, 58, 116, 122], 180 - 58, 'X3'); item('X3', q['q'], [58], [q['exp']], [180, 122], need=1)

# ============================================================================================ figures
def d2(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def P(fig, name): return next(p['p'] for p in B.FIGS[fig]['pts'] if p['t'] == name)
def marked(fig): return [a['t'] for a in B.FIGS[fig].get('arcs', []) if a.get('t')]
used = set(re.findall(r'data-fig="(\w+)"', B.RULES)) | {s['fig'] for s in S if s.get('fig')} | {q['fig'] for q in G + C if q.get('fig')}
ok(used == set(B.FIGS) and len(B.FIGS) == 13, 'every figure is used, and every figure used exists')
for name, f in B.FIGS.items():
    ok(len(f.get('alt', '')) > 40, 'figure %s has a description' % name)
    for q in f.get('rights', []): ok(abs(ang_at(q['at'], q['a'], q['b']) - 90) < 0.05, 'figure %s: each right-angle mark is on a right angle' % name)
    for a in f.get('arcs', []):
        m = re.fullmatch(r'(\d+)°', a.get('t') or '')
        if m: ok(abs(ang_at(a['at'], a['a'], a['b']) - int(m.group(1))) < 0.05, 'figure %s: the angle marked %s is drawn that size' % (name, a['t']))
    circ = f['circles'][0]
    for p in f.get('pts', []):
        if p['t'] in ('A', 'B', 'C', 'P', 'R') and name != 'r_inc': ok(abs(d2(p['p'], circ['c']) - circ['r']) < 2e-3, 'figure %s: point %s is on the circle' % (name, p['t']))
    for w in f.get('sectors', []) + f.get('csegs', []) + f.get('carcs', []):
        ends = sorted(round(math.degrees(math.atan2(P(name, n)[1], P(name, n)[0])) % 360) for n in ('A', 'B'))
        ok(w['c'] == circ['c'] and w['r'] == circ['r'] and sorted((w['a1'] % 360, w['a2'] % 360)) == ends and 0 < w['a2'] - w['a1'] < 180, 'figure %s: the shaded part runs from A to B' % name)
for name, deg_ in (('r_arc', 70), ('r_sector', 135), ('s3', 160), ('g3', 126), ('c1', 90)):
    ok(abs(ang_at(P(name, 'O'), P(name, 'A'), P(name, 'B')) - deg_) < 0.05, 'figure %s: the central angle is %d degrees' % (name, deg_))
ok(F(7, 10) * 180 == 126, 'figure g3: 7 pi / 10 radians is 126 degrees')
ok(marked('r_arc') == ['70°'] and marked('r_sector') == ['135°'] and marked('s3') == ['160°'] and marked('g3') == [] and marked('c1') == [], 'central angle labels')
ok([s['t'] for s in B.FIGS['r_sector']['sides']] == ['8'] and [s['t'] for s in B.FIGS['s3']['sides']] == ['9'] and [s['t'] for s in B.FIGS['c1']['sides']] == ['10'] and not B.FIGS['g3'].get('sides'), 'radius labels')
for name in ('r_sector', 's3', 'c1'):
    s_ = B.FIGS[name]['sides'][0]; ok(d2(s_['a'], P(name, 'O')) < 1e-6 and abs(d2(s_['b'], P(name, 'O')) - B.FIGS[name]['circles'][0]['r']) < 2e-3, 'figure %s: the length label is on a radius' % name)
ok(len(B.FIGS['c1']['csegs']) == 1 and not B.FIGS['c1'].get('sectors') and len(B.FIGS['c1']['segs']) == 3 and len(B.FIGS['c1']['rights']) == 1, 'figure c1: the segment is shaded, the chord is drawn, the right angle is marked')
for name, q_deg, o_lab, q_lab, radii in (('r_tan', 40, '140°', '40°', True), ('s4', 52, '128°', None, True), ('g5', 34, None, '34°', True), ('g7', 30, None, '30°', False), ('c3', None, None, None, True)):
    f = B.FIGS[name]; Oc = f['circles'][0]['c']; Pp, Rp, Qp = P(name, 'P'), P(name, 'R'), P(name, 'Q')
    ok(abs(ang_at(Pp, Oc, Qp) - 90) < 0.05 and abs(ang_at(Rp, Oc, Qp) - 90) < 0.05 and abs(d2(Qp, Pp) - d2(Qp, Rp)) < 2e-3, 'figure %s: both segments are tangent, and they are equal' % name)
    if q_deg: ok(abs(ang_at(Qp, Pp, Rp) - q_deg) < 0.05 and abs(ang_at(Oc, Pp, Rp) - (180 - q_deg)) < 0.05, 'figure %s: the tangents meet at %d degrees' % (name, q_deg))
    ok(sorted(marked(name)) == sorted(t for t in (o_lab, q_lab) if t), 'figure %s: angle labels' % name)
    ok((len(f['rights']) == 2) == radii and any(p['t'] == 'O' for p in f['pts']) == radii, 'figure %s: radii, right-angle marks and the letter O' % name)
f = B.FIGS['c3']; ok(abs(d2(f['circles'][0]['c'], P('c3', 'Q')) / f['circles'][0]['r'] - 53 / 28) < 2e-3 and abs(d2(P('c3', 'Q'), P('c3', 'P')) / f['circles'][0]['r'] - 45 / 28) < 2e-3, 'figure c3: OQ : OP = 53 : 28 and QP : OP = 45 : 28')
ok(sum(1 for g in f['segs'] if g.get('cls') == 'dash') == 1, 'figure c3: OQ is dashed')
for name, cdeg, ideg in (('r_ins', 124, 62), ('s5', 74, 37)):
    ok(abs(ang_at(P(name, 'O'), P(name, 'A'), P(name, 'B')) - cdeg) < 0.05 and abs(ang_at(P(name, 'C'), P(name, 'A'), P(name, 'B')) - ideg) < 0.05, 'figure %s: central angle %d, inscribed angle %d' % (name, cdeg, ideg))
ok(sorted(marked('r_ins')) == ['124°', '62°'] and marked('s5') == ['37°'], 'inscribed angle labels')
ok(d2(B.FIGS['r_ins']['arcs'][0]['at'], P('r_ins', 'O')) < 1e-6 and d2(B.FIGS['r_ins']['arcs'][1]['at'], P('r_ins', 'C')) < 1e-6 and d2(B.FIGS['s5']['arcs'][0]['at'], P('s5', 'C')) < 1e-6, 'inscribed angle labels sit at their vertices')
f = B.FIGS['r_inc']; segs = f['segs'][:3]; I_ = f['circles'][0]['c']; rI = f['circles'][0]['r']
def dist_line(p, a, b): return abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / d2(a, b)
ok(all(abs(dist_line(I_, g['a'], g['b']) - rI) < 2e-3 for g in segs), 'figure r_inc: the circle touches all three sides')
lens = sorted(d2(g['a'], g['b']) / B.U for g in segs); ok(all(abs(x - y) < 1e-2 for x, y in zip(lens, [12, 16, 20])) and abs(rI / B.U - 4) < 1e-6, 'figure r_inc: a 12-16-20 triangle with a circle of radius 4, to scale')
ok(sorted(s_['t'] for s_ in f['sides']) == ['a', 'b', 'c', 'r', 'r'] and max(segs, key=lambda g: d2(g['a'], g['b'])) == next(g for g in segs if {tuple(g['a']), tuple(g['b'])} == {tuple(s_['a']) for s_ in f['sides'] if s_['t'] == 'c'} | {tuple(s_['b']) for s_ in f['sides'] if s_['t'] == 'c'}), 'figure r_inc: c is on the hypotenuse')

# ============================================================================================ page copy
for name, n_words in (('TAB2_IDEA', []), ('TOOLBAR', [7, 3, 2.333]), ('CHALLENGE_INTRO', []), ('TAKEAWAY_PROMPT', []), ('GAUNTLET_INTRO', [1])): within(getattr(B, name), n_words, name)
ok(B.GAUNTLET_INTRO.startswith('Eight SAT-style') and len(G) == 8 and 'three include a figure' in B.GAUNTLET_INTRO and sum(1 for q in G if q.get('fig')) == 3, 'practice intro: eight questions, three figures')
ok('These five questions' in B.CHALLENGE_INTRO and len(C) == 5 and sum('geometry blend' in q['diff'] for q in C) == 1, 'challenge intro: five questions, one blend')
ok('Sections A to C use the starred rules, and section A ends with two conversions between degrees and radians. Section D starts with tangent lines and ends with the two unstarred rules' in B.TOOLBAR, 'skill practice toolbar names the sections')
# formulas written with letters, wherever they appear
import json as _json
ALL = B.RULES + _json.dumps([S, FL, G, C, X], ensure_ascii=False).replace('\\\\', '\\')
ok(set(re.findall(r'r\^(\d)', ALL)) == {'2'}, 'every power of r is a square')
ok(set(re.findall(r'\\dfrac\{(\d+)\}\{(\d+)\} ?r\^', ALL)) == {('1', '2')}, 'the radian sector formula is written with one half each time')
ok(set(re.findall(r'(\d*)\\pi r(?!\^)', ALL)) == {'2'}, 'the circumference is written 2 pi r each time')
ok(set(re.findall(r'(\d*)\\pi r\^', ALL)) == {''}, 'the area of a circle is written pi r squared each time')
lo = re.findall(r'[Ll]eav\w+ out the \$\\dfrac\{(\d+)\}\{(\d+)\}\$', ALL); ok(len(lo) == 3 and set(lo) == {('1', '2')}, 'the three notes on leaving out the one half')
says(intro + cards[0], 'Rule 2 connects the two', 'rule 1 points on to rule 2'); says(FL[0]['items'][1]['exp'], r'A full turn is $2\pi$ radians: $\dfrac{\pi}{3} \div 2\pi', 'A2 explanation')
print(n_checks, 'checks passed;', N_EQ[0], 'printed equations tested')
