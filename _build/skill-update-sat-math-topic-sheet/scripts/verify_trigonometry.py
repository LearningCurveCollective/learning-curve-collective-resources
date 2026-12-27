#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math sheet Trigonometry (needs sympy).
Run: python3 verify_trigonometry.py   -> prints the number of checks; exits non-zero on any failure.

Four layers, so that a number cannot change in build_trigonometry.py without this script noticing:

1. QUESTIONS. Each question is typed again here as data (its given numbers, in the order the page prints
   them). The numbers printed in the question have to match that list.
2. ANSWERS. Every answer is recomputed here from that data with exact fractions or sympy and compared with
   what the builder stores: the accepted typed forms, the index of the correct choice, the choice strings.
3. EQUATIONS. Every equation printed in a rule, a solution, an explanation or a common mistake that is
   made only of numbers (or of the letters whose values a question leads to) is read from the page text,
   turned into arithmetic and tested, with sines and cosines in degrees or radians as written.
4. NUMBERS IN SENTENCES. Every number in a solution, an explanation or a common mistake has to be one the
   question states or one this script computed for that question. The rules tab is checked the same way,
   rule by rule, and its examples are also recomputed one by one.
The figures are checked against the questions: side ratios, angles and right angles as drawn."""
import math, os, re, sys
from fractions import Fraction as F
import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_trigonometry as B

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
    t = re.sub(r'Rule \d+|Example [A-E]|Move \d+|Desmos \d|Math \d+B?', '', t)
    t = t.replace('^2', '').replace('^\\circ', '').replace('^{-1}', '')          # the -1 of an inverse ratio is a name, not a number
    return NUM.findall(t)

def pin(text, numbers, what):
    ok(toks(text) == [str(v) for v in numbers], what + ': prints the numbers ' + ' '.join(str(v) for v in numbers) + ' (found ' + ' '.join(toks(text)) + ')')

def within(text, allowed, what):
    extra = [t for t in toks(text) if t not in set(str(v) for v in allowed)]
    ok(not extra, what + ': every number is given or computed (unexpected: ' + ' '.join(extra) + ')')

def says(text, piece, what, times=1):
    ok(text.count(piece) == times, what + ': the text says ' + piece)

DEG = math.pi / 180
NS = {'sin': math.sin, 'cos': math.cos, 'tan': math.tan, 'asin': math.asin, 'acos': math.acos, 'atan': math.atan, 'sqrt': math.sqrt, 'pi': math.pi, 'DEG': DEG,
      'SQsin': lambda t: math.sin(t) ** 2, 'SQcos': lambda t: math.cos(t) ** 2, 'SQtan': lambda t: math.tan(t) ** 2}

def to_py(s):
    s = s.replace('\\left', '').replace('\\right', '').replace('\\,', ' ').replace('&nbsp;', ' ')
    s = re.sub(r'\\text\{[^}]*\}', ' TEXT ', s)
    s = s.replace('\\dfrac', '\\frac').replace('\\tfrac', '\\frac')
    for _ in range(12):
        s2 = re.sub(r'\\frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
        s2 = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', s2)
        s2 = re.sub(r'\\overline\{([^{}]*)\}', r'\1', s2)
        if s2 == s: break
        s = s2
    s = s.replace('^\\circ', '*DEG')
    s = re.sub(r'\\(sin|cos|tan)\^\{-1\}', r'a\1', s)                # an inverse ratio gives an angle, in radians here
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
ok((len(S), [len(s['items']) for s in FL], len(G), len(C), len(X)) == (7, [6, 6, 6, 6, 6, 3], 10, 6, 3), 'the counts of steps and questions')

# ============================================================================================ TAB 1: RULES
cards = re.split(r'<div class="ref-rule(?= ess">|">)', B.RULES)
intro, cards = cards[0], cards[1:]
mist = cards[-1].split('<hr class="ref-divider">')[1]; cards[-1] = cards[-1].split('<hr class="ref-divider">')[0]
ok(len(cards) == 7, 'seven rules')
ok([c.startswith(' ess">') for c in cards] == [True] * 5 + [False] * 2, 'rules 1 to 5 are starred, 6 and 7 are not')
for n, c in enumerate(cards, 1): says(c, 'Rule %d</span>' % n, 'rule %d is numbered in order' % n)
def exs(card):
    return dict(re.findall(r'<span class="exlab">Example ([A-E])</span>(.*?)</div>', card, flags=re.S))
within(re.search(r'<p class="ref-intro">(.*?)</p>', intro, flags=re.S).group(1), [], 'rules intro')

# Rule 1
E = exs(cards[0])
pin(E['A'], [8, 15, 17, 8, 17, 15, 17, 8, 15], 'R1 A'); ok(hyp(8, 15) == 17, 'R1 A: 8, 15, 17 is a right triangle')
ok((F(8, 17), F(15, 17), F(8, 15)) == (F(8, hyp(8, 15)), F(15, hyp(8, 15)), F(8, 15)), 'R1 A: the three ratios')
pin(E['B'], [28, 45, 28, 45, 2809, 53, 28, 28, 53], 'R1 B'); ok(28 ** 2 + 45 ** 2 == 2809 and hyp(28, 45) == 53, 'R1 B: hypotenuse 53')
pin(E['C'], [36, 85, 36, 85, 85, 36, 5929, 77, 36, 77], 'R1 C'); ok(85 ** 2 - 36 ** 2 == 5929 and leg(85, 36) == 77, 'R1 C: adjacent side 77')
for k in 'ABC': equations(E[k], 'R1 ' + k, need=(0 if k == 'A' else 1))
within(cards[0], [8, 15, 17, 28, 45, 2809, 53, 36, 85, 5929, 77, 0, 1, 30, 60, 7], 'rule 1')
says(cards[0], r'$\sin A = \dfrac{\text{opposite}}{\text{hypotenuse}}$', 'R1 sine'); says(cards[0], r'$\cos A = \dfrac{\text{adjacent}}{\text{hypotenuse}}$', 'R1 cosine')
says(cards[0], r'$\tan A = \dfrac{\text{opposite}}{\text{adjacent}}$', 'R1 tangent')
says(cards[0], 'Sine is Opposite over Hypotenuse, Cosine is Adjacent over Hypotenuse, Tangent is Opposite over Adjacent', 'R1 SOH CAH TOA')
says(cards[0], r'between $0$ and $1$', 'R1 size'); says(cards[0], r'$30^\circ$, $45^\circ$ and $60^\circ$, see Rule 7 of', 'R1 link to Special Right Triangles')

# Rule 2
E = exs(cards[1])
pin(E['A'], [40, 0.35, 40, 0.35, 14], 'R2 A'); ok(40 * F('0.35') == 14, 'R2 A')
pin(E['B'], [18, 0.3, 18, 0.3, 18, 0.3, 60], 'R2 B'); ok(18 / F('0.3') == 60, 'R2 B')
pin(E['C'], [14, 2.5, 14, 2.5, 35], 'R2 C'); ok(14 * F('2.5') == 35, 'R2 C')
pin(E['D'], [20, 37, 20, 37, 12.04, 20, 37], 'R2 D'); ok(round(20 * math.sin(37 * DEG), 2) == 12.04, 'R2 D: 20 sin 37 degrees is about 12.04')
pin(E['E'], [13, 26, 13, 26, 0.5, 0.5, 30, 0.5, 30, 0.5], 'R2 E'); ok(F(13, 26) == F('0.5') and abs(math.asin(13 / 26) / DEG - 30) < 1e-9, 'R2 E: 13/26 is 0.5, and the angle whose sine is 0.5 is 30 degrees')
says(E['E'], r'so $A = \sin^{-1}(0.5) = 30^\circ$', 'R2 E inverse sine'); says(E['E'], 'you can type arcsin(0.5)', 'R2 E Desmos entry'); equations(E['E'], 'R2 E', need=1)
for k in 'ABC': equations(E[k], 'R2 ' + k, need=1)
within(cards[1], [40, 0.35, 14, 18, 0.3, 60, 2.5, 35, 20, 37, 12.04, 12, 2, 8, 13, 26, 0.5, 30], 'rule 2')
says(cards[1], r'work backward from the ratio: $A = \sin^{-1}(\text{ratio})$. Read $\sin^{-1}$ as “the angle whose sine is”. $\cos^{-1}$ and $\tan^{-1}$ work the same way', 'R2 row: to find an angle')
for piece in (r'$\text{opposite} = \text{hypotenuse} \cdot \sin A$', r'$\text{adjacent} = \text{hypotenuse} \cdot \cos A$',
              r'$\text{hypotenuse} = \dfrac{\text{opposite}}{\sin A}$', r'$\text{opposite} = \text{adjacent} \cdot \tan A$', r'$12 \tan(35^\circ)$'):
    says(cards[1], piece, 'R2 formula rows')
ok(cards[1].count('Desmos 2 &middot; Move 8') == 1 and cards[4].count('Desmos 2 &middot; Move 8') == 1 and B.RULES.count('class="dz-badge" href=') == 2, 'the degree-mode badge is on rules 2 and 5')

# Rule 3
E = exs(cards[2])
pin(E['A'], [24, 66, 24, 66, 90], 'R3 A'); pin(E['B'], [57, 0, 90, 90, 57, 33], 'R3 B')
pin(E['C'], [4, 10, 2, 28, 90, 4, 10, 2, 28, 90, 6, 18, 90, 12, 38, 52], 'R3 C')
xx = sp.Symbol('x'); sol = sp.solve(sp.Eq((4 * xx - 10) + (2 * xx + 28), 90), xx)
ok(sol == [12] and (4 * 12 - 10, 2 * 12 + 28) == (38, 52) and 38 + 52 == 90 and sp.expand((4 * xx - 10) + (2 * xx + 28)) == 6 * xx + 18, 'R3 C: x = 12, angles 38 and 52')
pin(E['D'], [0.45, 0.45], 'R3 D')
equations(E['A'], 'R3 A', need=2); equations(E['B'], 'R3 B', {'x': 33}, need=2); equations(E['C'], 'R3 C', {'x': 12}, need=4)
ok(abs(math.sin(24 * DEG) - math.cos(66 * DEG)) < 1e-12, 'R3 A: sin 24 = cos 66')
within(cards[2], [90, 24, 66, 57, 33, 0, 4, 10, 2, 28, 6, 18, 12, 38, 52, 0.45], 'rule 3')
says(cards[2], r'$\sin(x^\circ) = \cos(90^\circ - x^\circ)$', 'R3 rule'); says(cards[2], r'$\cos(x^\circ) = \sin(90^\circ - x^\circ)$', 'R3 rule from cosine')
says(cards[2], r'$\sin A = \dfrac{a}{c}$ and $\cos B = \dfrac{a}{c}$', 'R3 why'); says(cards[2], r'then $a + b = 90$', 'R3 reverse')
for t in range(1, 90): ok(abs(math.sin(t * DEG) - math.cos((90 - t) * DEG)) < 1e-12, 'sin t = cos(90 - t) at %d degrees' % t)

# Rule 4
E = exs(cards[3])
pin(E['A'], [5, 12, 13, 5, 5, 13, 10, 24, 26, 10, 26, 5, 13], 'R4 A'); ok(hyp(5, 12) == 13 and hyp(10, 24) == 26 and F(10, 26) == F(5, 13) and (10, 24, 26) == (2 * 5, 2 * 12, 2 * 13), 'R4 A: similar triangles')
pin(E['B'], [0.62, 0.62, 9], 'R4 B'); equations(E['A'], 'R4 A', need=1)
within(cards[3], [5, 12, 13, 10, 24, 26, 0.62, 9], 'rule 4')
says(cards[3], r'$\dfrac{5k}{13k} = \dfrac{5}{13}$', 'R4 why'); says(cards[3], r'$\sin A = \sin D$, $\cos A = \cos D$ and $\tan A = \tan D$', 'R4 rule')

# Rule 5
E = exs(cards[4])
pin(E['A'], [135, 135, 180, 3, 4], 'R5 A'); ok(F(135, 180) == F(3, 4), 'R5 A')
pin(E['B'], [7, 9, 7, 9, 180, 140, 140], 'R5 B'); ok(F(7, 9) * 180 == 140, 'R5 B')
pin(E['C'], [72, 72, 180, 2, 5, 2, 5], 'R5 C'); ok(F(72, 180) == F(2, 5), 'R5 C')
for k in 'ABC': equations(E[k], 'R5 ' + k, need=1)
tbl = re.search(r'<thead><tr><th>Degrees</th>(.*?)</tr></thead><tbody>\s*<tr><td class="fname">Radians</td>(.*?)</tr>', cards[4], flags=re.S)
degs = [int(v) for v in re.findall(r'\$(\d+)\^\\circ\$', tbl.group(1))]; rads = re.findall(r'<td>\$(.*?)\$</td>', tbl.group(2))
ok(degs == [30, 45, 60, 90, 180, 270, 360] and len(rads) == 7, 'R5 table: seven angles')
for d, r in zip(degs, rads): ok(abs(eval(to_py(r), {}, NS) - d * DEG) < 1e-12, 'R5 table: %d degrees is %s radians' % (d, r))
ok(round(180 / math.pi, 1) == 57.3, 'R5: 1 radian is about 57.3 degrees')
note5 = re.search(r'<div class="ref-note">(.*?)</div>', cards[4], flags=re.S).group(1); pin(note5, [180, 12, 180, 12, 15], 'R5 note'); equations(note5, 'R5 note', need=1)
within(cards[4], [360, 2, 180, 1, 57.3, 30, 45, 60, 90, 270, 6, 4, 3, 135, 7, 9, 140, 72, 5, 12, 15, 8], 'rule 5')
for piece in (r'$\pi \text{ radians} = 180^\circ$', r'multiply by $\dfrac{\pi}{180}$', r'multiply by $\dfrac{180}{\pi}$', r'A full circle is $360^\circ$, which is $2\pi$ radians'):
    says(cards[4], piece, 'R5 rows')
ok(cards[4].index(r'degrees to radians') < cards[4].index(r'multiply by $\dfrac{\pi}{180}$') < cards[4].index('radians to degrees') < cards[4].index(r'multiply by $\dfrac{180}{\pi}$'), 'R5: each conversion sits with its own factor')

# Rule 6
E = exs(cards[5])
pin(E['A'], [0.28, 1, 0.28, 1, 0.0784, 0.9216, 0.96], 'R6 A'); ok(F('0.28') ** 2 == F('0.0784') and 1 - F('0.0784') == F('0.9216') and F('0.96') ** 2 == F('0.9216'), 'R6 A')
pin(E['B'], [0.28, 0.96, 7, 24], 'R6 B'); ok(F('0.28') / F('0.96') == F(7, 24), 'R6 B')
pin(E['C'], [41, 41, 1], 'R6 C'); pin(E['D'], [6, 6, 6, 6, 1, 6], 'R6 D'); says(E['D'], r'factors to $6(\sin^2 x + \cos^2 x)$, which is $6 \cdot 1 = 6$', 'R6 D')
equations(E['A'].replace(r'\cos^2 x', 'c2'), 'R6 A', {'c2': 0.9216}, need=1); equations(E['B'].replace(r'\tan x', 'tanx'), 'R6 B', {'tanx': 7 / 24}, need=1); equations(E['C'], 'R6 C', need=1)
for t in (17, 41, 52, 200): ok(abs(math.sin(t * DEG) ** 2 + math.cos(t * DEG) ** 2 - 1) < 1e-12, 'the identity at %d degrees' % t)
within(cards[5], [1, 0.28, 0.0784, 0.9216, 0.96, 7, 24, 41, 6], 'rule 6')
for piece in (r'$\sin^2 x + \cos^2 x = 1$</div>', r'$\sin^2 x$ means $(\sin x)^2$', r'$\dfrac{a^2}{c^2} + \dfrac{b^2}{c^2} = \dfrac{a^2 + b^2}{c^2} = \dfrac{c^2}{c^2} = 1$', r'$\tan x = \dfrac{\sin x}{\cos x}$'):
    says(cards[5], piece, 'R6 rows')

# Rule 7
E = exs(cards[6])
EXACT = {r'\dfrac{1}{2}': sp.Rational(1, 2), r'-\dfrac{1}{2}': -sp.Rational(1, 2), r'\dfrac{\sqrt{3}}{2}': sp.sqrt(3) / 2, r'-\dfrac{\sqrt{3}}{2}': -sp.sqrt(3) / 2,
         r'-\dfrac{\sqrt{2}}{2}': -sp.sqrt(2) / 2, r'\dfrac{\sqrt{2}}{2}': sp.sqrt(2) / 2}
def trig_says(text, fn, deg, shown, what):
    """The text prints fn(angle) = shown, and that is the exact value."""
    ok(sp.simplify(getattr(sp, fn)(sp.rad(deg)) - EXACT[shown]) == 0, what + ': %s of %d degrees' % (fn, deg))
pin(E['A'], [120, 60, 120, 1, 2, 120, 3, 2], 'R7 A'); says(E['A'], r'$\cos 120^\circ = -\dfrac{1}{2}$', 'R7 A'); says(E['A'], r'$\sin 120^\circ = \dfrac{\sqrt{3}}{2}$', 'R7 A')
trig_says(E['A'], 'cos', 120, r'-\dfrac{1}{2}', 'R7 A'); trig_says(E['A'], 'sin', 120, r'\dfrac{\sqrt{3}}{2}', 'R7 A'); ok(180 - 120 == 60 and 90 < 120 < 180 and 'Quadrant II,' in E['A'], 'R7 A: quadrant II, 60 from the axis')
pin(E['B'], [5, 4, 225, 45, 5, 4, 2, 2], 'R7 B'); says(E['B'], r'$\sin\dfrac{5\pi}{4} = -\dfrac{\sqrt{2}}{2}$', 'R7 B')
ok(F(5, 4) * 180 == 225 and 225 - 180 == 45 and 180 < 225 < 270 and 'Quadrant III ' in E['B'], 'R7 B: 225 degrees, quadrant III'); trig_says(E['B'], 'sin', 225, r'-\dfrac{\sqrt{2}}{2}', 'R7 B')
pin(E['C'], [300, 60, 300, 1, 2, 300, 3, 2], 'R7 C'); says(E['C'], r'$\cos 300^\circ = \dfrac{1}{2}$', 'R7 C'); says(E['C'], r'$\sin 300^\circ = -\dfrac{\sqrt{3}}{2}$', 'R7 C')
trig_says(E['C'], 'cos', 300, r'\dfrac{1}{2}', 'R7 C'); trig_says(E['C'], 'sin', 300, r'-\dfrac{\sqrt{3}}{2}', 'R7 C'); ok(360 - 300 == 60 and 270 < 300 < 360 and 'Quadrant IV,' in E['C'], 'R7 C: quadrant IV')
for k in 'ABC': equations(E[k], 'R7 ' + k, need=(1 if k == 'B' else 2))
rows = re.findall(r'<tr><td class="fname">(I|II|III|IV)</td><td>\$(\d+)\^\\circ\$ to \$(\d+)\^\\circ\$</td><td>\$(.*?)\$ to \$(.*?)\$</td><td>(\w+)</td><td>(\w+)</td></tr>', cards[6])
ok([r[0] for r in rows] == ['I', 'II', 'III', 'IV'], 'R7 table: four quadrants')
for q, lo, hi, rlo, rhi, cs, sn in rows:
    lo, hi = int(lo), int(hi); mid_ = (lo + hi) / 2 * DEG
    ok((lo, hi) == {'I': (0, 90), 'II': (90, 180), 'III': (180, 270), 'IV': (270, 360)}[q], 'R7 table: degrees of quadrant ' + q)
    ok(abs(eval(to_py(rlo), {}, NS) - lo * DEG) < 1e-12 and abs(eval(to_py(rhi), {}, NS) - hi * DEG) < 1e-12, 'R7 table: radians of quadrant ' + q)
    ok(cs == ('positive' if math.cos(mid_) > 0 else 'negative') and sn == ('positive' if math.sin(mid_) > 0 else 'negative'), 'R7 table: signs in quadrant ' + q)
axes = re.search(r'on the axes</div><div class="fmath">(.*?)</div>', cards[6]).group(1)
pts = re.findall(r'\$(\d+)\^\\circ\$ is \$\((-?\d), (-?\d)\)\$', axes); ok(len(pts) == 4, 'R7: four axis points')
for d, px, py in pts: ok(abs(math.cos(int(d) * DEG) - int(px)) < 1e-12 and abs(math.sin(int(d) * DEG) - int(py)) < 1e-12, 'R7: the point at %s degrees' % d)
within(cards[6], [1, 90, 0, 2, 180, 270, 3, 360, 120, 60, 5, 4, 225, 45, 300], 'rule 7')
says(cards[6], r'coordinates $(\cos\theta, \sin\theta)$', 'R7 lead'); says(cards[6], 'counterclockwise from the positive $x$-axis', 'R7 lead')

# Common mistakes
ms = re.findall(r'<div class="ref-case">.*?<span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', mist, flags=re.S)
ok(len(ms) == 8 and [int(v) for v in re.findall(r'Common mistake (\d+)</span>', mist)] == list(range(1, 9)), 'eight common mistakes, numbered in order')
pin(ms[0][1], [8, 15, 8], 'mistake 1'); ok(hyp(8, 15) == 17, 'mistake 1')
pin(ms[1][1], [], 'mistake 2')
pin(ms[2][1], [18, 0.3, 18, 0.3, 60, 5.4], 'mistake 3'); ok(18 / F('0.3') == 60 and 18 * F('0.3') == F('5.4') and F('5.4') < 18, 'mistake 3'); equations(ms[2][1], 'mistake 3', need=1)
pin(ms[3][1], [90, 90], 'mistake 4'); says(ms[3][1], r'Write $a + b = 90$, not $a = b$', 'mistake 4')
pin(ms[4][1], [30, 0.5], 'mistake 5'); ok(abs(math.sin(30 * DEG) - 0.5) < 1e-12 and math.sin(30) < 0, 'mistake 5: sin 30 in degrees and in radians')
pin(ms[5][1], [180, 180, 3.14], 'mistake 6'); ok(round(math.pi, 2) == 3.14, 'mistake 6'); says(ms[5][1], r'To change degrees to radians, multiply by $\dfrac{\pi}{180}$', 'mistake 6')
pin(ms[6][1], [0.5, 0.25], 'mistake 7'); ok(F('0.5') ** 2 == F('0.25'), 'mistake 7')
pin(ms[7][1], [120, 1, 2, 1, 2], 'mistake 8'); says(ms[7][1], r'$\cos 120^\circ$ is $-\dfrac{1}{2}$, not $\dfrac{1}{2}$', 'mistake 8'); ok(sp.cos(sp.rad(120)) == -sp.Rational(1, 2), 'mistake 8')
for name, _ in ms: within(name, [], 'mistake name')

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
ok([s['ess'] for s in S] == [True] * 5 + [False] * 2 and B.LAST_STARRED_STEP_INDEX == 4, 'steps 1 to 5 are starred')
for i, s in enumerate(S): says(s['name'], 'Rule %d:' % (i + 1), 'step %d is named for its rule' % (i + 1)); within(s['rule'], [180, 90, 2, 1], 'step %d rule line' % (i + 1)); within(s['say'], [90, 180, 1], 'step %d lead' % (i + 1))
says(S[2]['rule'], r'$\sin(x^\circ) = \cos(90^\circ - x^\circ)$', 'step 3 rule line'); says(S[4]['rule'], r'$\pi \text{ radians} = 180^\circ$', 'step 5 rule line')
says(S[4]['rule'], r'to degrees: multiply by $\dfrac{180}{\pi}$', 'step 5 rule line'); says(S[4]['rule'], r'to radians: multiply by $\dfrac{\pi}{180}$', 'step 5 rule line'); says(S[5]['rule'], r'$\sin^2 x + \cos^2 x = 1$', 'step 6 rule line')

s = S[0]; h = hyp(21, 20)
item('S1', s['prob'], [21, 20], [s['sol'], s['trap']], [h, 841], need=1)
ok(h == 29 and 21 ** 2 + 20 ** 2 == 841, 'S1: hypotenuse 29'); says(s['sol'], r'$\sin A = \dfrac{20}{29}$', 'S1 answer'); says(s['trap'], r'$\dfrac{20}{21}$', 'S1 mistake is the tangent')
pin(s['micro']['q'], [], 'S1 micro'); grid(s['micro'], F(21, h), 'S1 micro'); within(s['micro']['exp'], [21, 29], 'S1 micro exp'); ok(s['fig'] == 's1', 'S1 figure')

s = S[1]
item('S2', s['prob'], [65, 0.2], [s['sol'], s['trap']], [13, 325], need=1)
ok(65 * F('0.2') == 13 and 65 / F('0.2') == 325 and 13 < 65, 'S2: EF = 13'); says(s['sol'], r'$EF = 65 \cdot 0.2 = 13$', 'S2 answer')
item('S2 micro', s['micro']['q'], [50, 0.7], [s['micro']['exp']], [35], need=1); grid(s['micro'], 50 * F('0.7'), 'S2 micro')

s = S[2]; r = sp.solve(sp.Eq((5 * xx - 4) + (3 * xx + 14), 90), xx)
item('S3', s['prob'], [5, 4, 3, 14], [s['sol'], s['trap']], [90, 8, 10, 80, 46, 44, 9, 41], {'x': 10}, need=4)
ok(r == [10] and (5 * 10 - 4, 3 * 10 + 14) == (46, 44) and sp.expand((5 * xx - 4) + (3 * xx + 14)) == 8 * xx + 10, 'S3: x = 10, angles 46 and 44')
t = sp.solve(sp.Eq(5 * xx - 4, 3 * xx + 14), xx); ok(t == [9] and 5 * 9 - 4 == 41 and abs(math.sin(41 * DEG) - math.cos(41 * DEG)) > 0.01, 'S3 mistake: x = 9 gives two angles of 41')
says(s['sol'], '$x = 10$', 'S3 answer'); says(s['trap'], r'That gives $x = 9$ and two angles of $41^\circ$', 'S3 mistake')
item('S3 micro', s['micro']['q'], [19, 0, 90], [s['micro']['exp']], [71], {'x': 71}, need=1); grid(s['micro'], 90 - 19, 'S3 micro')

s = S[3]; ac = leg(39, 15)
item('S4', s['prob'], [39, 15, 4], [s['sol'], s['trap']], [ac, 1296, 5, 12, 60, 144], need=3)
ok(ac == 36 and 39 ** 2 - 15 ** 2 == 1296 and F(15, ac) == F(5, 12) and (4 * 15, 4 * ac) == (60, 144), 'S4: tan D = 5/12'); says(s['sol'], r'so $\tan D = \dfrac{5}{12}$', 'S4 answer')
item('S4 micro', s['micro']['q'], [5, 0.36], [s['micro']['exp']], []); grid(s['micro'], F('0.36'), 'S4 micro'); ok(s['micro']['accept'][0] == '9/25', 'S4 micro: fraction first')

s = S[4]
item('S5', s['prob'], [7, 12], [s['sol'], s['trap']], [180, 15, 105, 2, 90], need=1)
ok(F(7, 12) * 180 == 105 and 180 / 12 == 15 and 7 * 15 == 105 and F(7, 12) > F(1, 2) and 105 > 90, 'S5: 105 degrees'); says(s['sol'], r'The angle measures $105^\circ$', 'S5 answer')
says(s['trap'], r'Multiplying by $\dfrac{\pi}{180}$', 'S5 mistake')
item('S5 micro', s['micro']['q'], [216], [s['micro']['exp']], [180, 6, 5], need=1); grid(s['micro'], F(216, 180), 'S5 micro')

s = S[5]
item('S6', s['prob'], [9, 41], [s['sol'], s['trap']], [1, 81, 1681, 1600, 40, 32], need=1)
ok(9 ** 2 == 81 and 41 ** 2 == 1681 and 1681 - 81 == 1600 and leg(41, 9) == 40 and 41 - 9 == 32, 'S6: cos x = 40/41'); says(s['sol'], r'$\cos x = \dfrac{40}{41}$', 'S6 answer')
item('S6 micro', s['micro']['q'], [17, 17], [s['micro']['exp']], [1]); grid(s['micro'], 1, 'S6 micro')

s = S[6]
item('S7', s['prob'], [4, 3], [s['sol'], s['trap']], [180, 240, 270, 60, 1, 2], need=2)
ok(F(4, 3) * 180 == 240 and 180 < 240 < 270 and 240 - 180 == 60 and sp.cos(sp.rad(240)) == -sp.Rational(1, 2) and sp.cos(sp.rad(60)) == sp.Rational(1, 2), 'S7: cos(4 pi / 3) = -1/2')
says(s['sol'], r'$\cos\dfrac{4\pi}{3} = -\dfrac{1}{2}$', 'S7 answer'); says(s['sol'], 'Quadrant III, where $x$ is negative', 'S7 quadrant'); says(s['trap'], r'Answering $\dfrac{1}{2}$', 'S7 mistake')
item('S7 micro', s['micro']['q'], [3, 2], [s['micro']['exp']], [270, 0, 1]); grid(s['micro'], int(sp.sin(3 * sp.pi / 2)), 'S7 micro'); says(s['micro']['exp'], '$(0, -1)$', 'S7 micro point')
ok(abs(math.cos(270 * DEG)) < 1e-12 and F(3, 2) * 180 == 270, 'S7 micro: 270 degrees')

# ---- skill practice
ok([sec['sec'] for sec in FL] == ['A. Name the ratio', 'B. Find a side', 'C. Complementary angles', 'D. Degrees and radians', 'E. The identity and the unit circle', 'F. Find an angle'], 'skill practice sections')
a = FL[0]['items']; ok(hyp(12, 35) == 37, 'A: 12, 35, 37 is a right triangle')
for j, (true, d) in enumerate([(F(12, 37), [37]), (F(35, 37), []), (F(12, 35), [])]):
    item('A%d' % (j + 1), a[j]['q'], [12, 35, 37, 12], [a[j]['exp']], d); grid(a[j], true, 'A%d' % (j + 1))
says(a[0]['q'], r'The value of $\sin P$ is', 'A1 asks for sine'); says(a[1]['q'], r'The value of $\cos P$ is', 'A2 asks for cosine'); says(a[2]['q'], r'The value of $\tan P$ is', 'A3 asks for tangent')
mc_flags(a[3], ['sine', 'cosine', 'tangent', 'none of these'], [False, True, False, False], 'A4'); says(a[3]['q'], 'adjacent side over the hypotenuse', 'A4'); pin(a[3]['q'] + a[3]['exp'], [], 'A4')
mc_flags(a[4], ['sine', 'cosine', 'tangent', 'all three use it'], [False, False, True, False], 'A5'); says(a[4]['q'], 'does not use the hypotenuse', 'A5'); pin(a[4]['q'] + a[4]['exp'], [], 'A5')
item('A6', a[5]['q'], [11, 60, 60], [a[5]['exp']], [3721, 61], need=1); ok(11 ** 2 + 60 ** 2 == 3721 and hyp(11, 60) == 61, 'A6'); grid(a[5], F(60, 61), 'A6')

b = FL[1]['items']
for j, (given, true, kind) in enumerate([([30, '0.7'], 30 * F('0.7'), 'opp=hyp*sin'), ([27, '0.75'], 27 / F('0.75'), 'hyp=opp/sin'), ([44, '0.55'], 44 / F('0.55'), 'hyp=adj/cos'),
                                         ([16, '1.25'], 16 * F('1.25'), 'opp=adj*tan'), ([33, '1.5'], 33 / F('1.5'), 'adj=opp/tan'), ([45, '0.2'], 45 * F('0.2'), 'adj=hyp*cos')]):
    item('B%d' % (j + 1), b[j]['q'], given, [b[j]['exp']], [true], need=1); grid(b[j], true, 'B%d' % (j + 1)); ok(true.denominator == 1, 'B%d: a whole number' % (j + 1))
    fn = {'sin': r'\sin A', 'cos': r'\cos A', 'tan': r'\tan A'}[kind[-3:]]; says(b[j]['q'], '$' + fn + ' = ' + given[1] + '$', 'B%d ratio' % (j + 1))
    want, have = kind.split('=')[0], re.split(r'[*/]', kind.split('=')[1])[0]; words = {'opp': 'side opposite angle $A$', 'adj': 'side adjacent to angle $A$', 'hyp': 'hypotenuse'}
    ok(b[j]['q'].index(words[have]) < b[j]['q'].index(str(given[0])) and b[j]['q'].rstrip().endswith('The length of the ' + words[want] + ' is'), 'B%d: gives the %s, asks for the %s' % (j + 1, have, want))

c = FL[2]['items']
item('C1', c[0]['q'], [18, 0, 90], [c[0]['exp']], [72], need=1); grid(c[0], 90 - 18, 'C1')
item('C2', c[1]['q'], [61, 0, 90], [c[1]['exp']], [29], need=1); grid(c[1], 90 - 61, 'C2')
mc(c[2], [r'$\cos(13^\circ)$', r'$\cos(77^\circ)$', r'$\sin(13^\circ)$', r'$\cos(103^\circ)$'], [sp.cos(sp.rad(13)), sp.cos(sp.rad(77)), sp.sin(sp.rad(13)), sp.cos(sp.rad(103))], sp.sin(sp.rad(77)), 'C3')
item('C3', c[2]['q'], [77], [c[2]['exp']], [13, 90], need=1)
r = sp.solve(sp.Eq((xx + 20) + xx, 90), xx); item('C4', c[3]['q'], [20], [c[3]['exp']], [90, 2, 70, 35, 55], {'x': 35}, need=3); grid(c[3], r[0], 'C4'); ok(r == [35] and 35 + 20 == 55, 'C4')
item('C5', c[4]['q'], ['0.31'], [c[4]['exp']], [90]); grid(c[4], F('0.31'), 'C5'); says(c[4]['q'], r'$\cos A = 0.31$. The value of $\sin B$ is', 'C5')
mc_flags(c[5], ['$a = b$', '$a + b = 90$', '$a + b = 180$', '$a - b = 90$'], [False, True, False, False], 'C6'); item('C6', c[5]['q'], [], [c[5]['exp']], [90])

d = FL[3]['items']
mc(d[0], [r'$\dfrac{\pi}{2}$', r'$\pi$', r'$2\pi$', r'$180\pi$'], [sp.pi / 2, sp.pi, 2 * sp.pi, 180 * sp.pi], sp.rad(180), 'D1'); item('D1', d[0]['q'], [180], [d[0]['exp']], [2])
mc(d[1], [r'$\dfrac{\pi}{4}$', r'$\dfrac{\pi}{3}$', r'$\dfrac{\pi}{2}$', r'$\pi$'], [sp.pi / 4, sp.pi / 3, sp.pi / 2, sp.pi], sp.rad(90), 'D2'); item('D2', d[1]['q'], [90], [d[1]['exp']], [180])
item('D3', d[2]['q'], [2, 3], [d[2]['exp']], [180, 120], need=1); grid(d[2], F(2, 3) * 180, 'D3')
item('D4', d[3]['q'], [225], [d[3]['exp']], [180, 5, 4], need=1); grid(d[3], F(225, 180), 'D4')
item('D5', d[4]['q'], [10], [d[4]['exp']], [180, 18], need=1); grid(d[4], F(180, 10), 'D5')
item('D6', d[5]['q'], [5, 3], [d[5]['exp']], [180, 60, 300], need=1); grid(d[5], F(5, 3) * 180, 'D6')
for j in (2, 4, 5): says(d[j]['q'], 'radians measures how many degrees?', 'D%d asks for degrees' % (j + 1))
says(d[3]['q'], r'measures $k\pi$ radians. The value of $k$ is', 'D4 asks for k')

e = FL[4]['items']
item('E1', e[0]['q'], [52, 52], [e[0]['exp']], [1]); grid(e[0], 1, 'E1'); says(e[0]['q'], r'$\sin^2(52^\circ) + \cos^2(52^\circ)$', 'E1')
item('E2', e[1]['q'], [16, 65], [e[1]['exp']], [1, 256, 4225, 3969, 63], need=1); grid(e[1], F(leg(65, 16), 65), 'E2'); ok(16 ** 2 == 256 and 65 ** 2 == 4225 and 4225 - 256 == 3969 and 63 ** 2 == 3969, 'E2')
mc(e[2], ['$1$', '$3$', '$6$', '$9$'], [1, 3, 6, 9], 3 * 1, 'E3'); item('E3', e[2]['q'], [3, 3], [e[2]['exp']], [1], need=0); says(e[2]['q'], r'$3\sin^2 x + 3\cos^2 x$', 'E3')
mc_flags(e[3], ['sine and cosine are both positive', 'sine is positive and cosine is negative', 'sine is negative and cosine is positive', 'sine and cosine are both negative'],
         [math.sin(135 * DEG) > 0 and math.cos(135 * DEG) > 0, math.sin(135 * DEG) > 0 and math.cos(135 * DEG) < 0, math.sin(135 * DEG) < 0 and math.cos(135 * DEG) > 0, math.sin(135 * DEG) < 0 and math.cos(135 * DEG) < 0], 'E4')
says(e[3]['q'], 'Quadrant II,', 'E4'); pin(e[3]['q'] + e[3]['exp'], [], 'E4')
item('E5', e[4]['q'], [], [e[4]['exp']], [180, 1, 0]); grid(e[4], int(sp.cos(sp.pi)), 'E5'); says(e[4]['q'], r'$\cos(\pi)$', 'E5'); says(e[4]['exp'], '$(-1, 0)$', 'E5 point')
mc(e[5], [r'$-\dfrac{\sqrt{3}}{2}$', r'$-\dfrac{1}{2}$', r'$\dfrac{1}{2}$', r'$\dfrac{\sqrt{3}}{2}$'], [-sp.sqrt(3) / 2, -sp.Rational(1, 2), sp.Rational(1, 2), sp.sqrt(3) / 2], sp.sin(sp.rad(330)), 'E6')
item('E6', e[5]['q'], [330], [e[5]['exp']], [30, 1, 2]); ok(360 - 330 == 30 and 270 < 330 < 360 and 'Quadrant IV,' in e[5]['exp'], 'E6')

# F. Find an angle (Rule 2's inverse ratios; added 2026-12-26)
f = FL[5]['items']
ok(FL[5]['sec'] == 'F. Find an angle', 'section F title')
_o, _h = 33, 65; _a = leg(_h, _o); _A = sp.asin(sp.Rational(_o, _h))
mc(f[0], [r'$\sin^{-1}\left(\dfrac{33}{65}\right)$', r'$\cos^{-1}\left(\dfrac{33}{65}\right)$', r'$\tan^{-1}\left(\dfrac{33}{65}\right)$', r'$\sin\left(\dfrac{33}{65}\right)$'],
   [float(sp.asin(sp.Rational(33, 65))), float(sp.acos(sp.Rational(33, 65))), float(sp.atan(sp.Rational(33, 65))), float(sp.sin(sp.Rational(33, 65)))], float(sp.atan2(_o, _a)), 'F1')
item('F1', f[0]['q'], [33, 65], [f[0]['exp']], []); ok(_a == 56, 'F1: 33, 56, 65 is a right triangle'); says(f[0]['q'], 'the side opposite angle $A$ has length $33$ and the hypotenuse has length $65$', 'F1')
item('F2', f[1]['q'], ['0.5'], [f[1]['exp']], [60, 1, 2], need=2); grid(f[1], sp.nsimplify(sp.acos(sp.Rational(1, 2)) * 180 / sp.pi), 'F2'); says(f[1]['q'], r'$\cos(x^\circ) = 0.5$', 'F2'); says(f[1]['exp'], r'so $\cos^{-1}(0.5) = 60^\circ$', 'F2 inverse cosine')
item('F3', f[2]['q'], [17], [f[2]['exp']], [1, 45], need=1); grid(f[2], sp.nsimplify(sp.atan(sp.Rational(17, 17)) * 180 / sp.pi), 'F3'); says(f[2]['q'], 'The two legs of a right triangle each have length $17$', 'F3'); says(f[2]['exp'], r'so $A = \tan^{-1}(1) = 45^\circ$', 'F3 inverse tangent')

# ---- practice set
ok([q['diff'] for q in G] == ['Easy'] * 3 + ['Medium'] * 4 + ['Medium-hard'] * 3 and all(q['ess'] for q in G), 'practice: difficulty order, all on starred rules')
ok([q['type'] for q in G] == ['mc', 'ne', 'mc', 'ne', 'mc', 'ne', 'ne', 'mc', 'mc', 'ne'] and [q.get('fig') for q in G] == ['g1', None, None, None, 'g5', None, None, None, None, 'g10'], 'practice: formats and figures')
q = G[0]; ok(hyp(48, 55) == 73, 'G1: 48, 55, 73 is a right triangle')
mc(q, [tex(F(48, 73)), tex(F(55, 73)), tex(F(48, 55)), tex(F(55, 48))], [F(48, 73), F(55, 73), F(48, 55), F(55, 48)], F(55, 48), 'G1', key='options')
item('G1', q['stem'], [], [q['sol'], q['trap']], [55, 48]); says(q['stem'], r'What is the value of $\tan B$?', 'G1'); says(q['sol'], r'$\tan B = \dfrac{55}{48}$', 'G1 answer')
q = G[1]; item('G2', q['stem'], [26, 0, 90], [q['sol'], q['trap']], [64], {'x': 64}, need=2, wrong=[r'\sin(26^\circ) = \cos(26^\circ)']); grid(q, 90 - 26, 'G2')
says(q['trap'], r'would give $\sin(26^\circ) = \cos(26^\circ)$, which is not true', 'G2 mistake')
q = G[2]; mc(q, [r'$\dfrac{2\pi}{5}$', r'$\dfrac{4\pi}{5}$', r'$\dfrac{5\pi}{4}$', r'$\dfrac{8\pi}{5}$'], [2 * sp.pi / 5, 4 * sp.pi / 5, 5 * sp.pi / 4, 8 * sp.pi / 5], sp.rad(144), 'G3', key='options')
item('G3', q['stem'], [144], [q['sol'], q['trap']], [180, 4, 5, 36, 90], need=3); ok(144 == 4 * 36 and 180 == 5 * 36 and F(144, 90) == F(8, 5), 'G3')
q = G[3]; item('G4', q['stem'], [52, '0.75'], [q['sol'], q['trap']], [39, '69.3'], need=1); grid(q, 52 * F('0.75'), 'G4'); ok(round(52 / 0.75, 1) == 69.3, 'G4 mistake: about 69.3')
says(q['stem'], r'$JL = 52$ and $\cos J = 0.75$. What is the length of $\overline{JK}$?', 'G4')
q = G[4]; mc(q, [r'$12\sin(35^\circ)$', r'$12\cos(35^\circ)$', r'$12\tan(35^\circ)$', r'$\dfrac{12}{\tan(35^\circ)}$'],
             [12 * sp.sin(sp.rad(35)), 12 * sp.cos(sp.rad(35)), 12 * sp.tan(sp.rad(35)), 12 / sp.tan(sp.rad(35))], 12 * sp.tan(sp.rad(35)), 'G5', key='options')
item('G5', q['stem'], [35, 12], [q['sol'], q['trap']], []); says(q['stem'], r'the measure of angle $A$ is $35^\circ$ and $AC = 12$. Which expression gives the length of $\overline{BC}$?', 'G5')
q = G[5]; r = sp.solve(sp.Eq((3 * xx + 11) + (xx + 23), 90), xx); t = sp.solve(sp.Eq(3 * xx + 11, xx + 23), xx)
item('G6', q['stem'], [3, 11, 23], [q['sol'], q['trap']], [90, 4, 34, 56, 14, 53, 37, 6, 29], {'x': 14}, need=5); grid(q, r[0], 'G6')
ok(r == [14] and (3 * 14 + 11, 14 + 23) == (53, 37) and t == [6] and 3 * 6 + 11 == 29 == 6 + 23 and sp.expand((3 * xx + 11) + (xx + 23)) == 4 * xx + 34, 'G6: x = 14; the mistake gives 6 and 29')
q = G[6]; item('G7', q['stem'], [7, 15], [q['sol'], q['trap']], [180, 12, 84, '1.47'], need=1); grid(q, F(7, 15) * 180, 'G7'); ok(round(7 * math.pi / 15, 2) == 1.47, 'G7 mistake: about 1.47 radians')
q = G[7]; third = leg(89, 80)
mc(q, [tex(F(39, 89)), tex(F(80, 89)), tex(F(80, 267)), tex(F(240, 89))], [F(third, 89), F(80, 89), F(80, 3 * 89), F(3 * 80, 89)], F(80, 89), 'G8', key='options')
item('G8', q['stem'], [80, 89, 3], [q['sol'], q['trap']], [39]); ok(third == 39, 'G8: the third side is 39'); says(q['sol'], r'so $\cos D = \dfrac{80}{89}$', 'G8 answer'); says(q['stem'], r'What is the value of $\cos D$?', 'G8'); says(q['stem'], 'angle $B$ is a right angle, $AB = 80$ and $AC = 89$', 'G8')
q = G[8]; other = leg(85, 13)
mc(q, [tex(F(13, 85)), tex(F(13, 84)), tex(F(72, 85)), tex(F(84, 85))], [F(13, 85), F(13, other), F(85 - 13, 85), F(other, 85)], F(other, 85), 'G9', key='options')
item('G9', q['stem'], [13, 85], [q['sol'], q['trap']], [7056, 84], need=1); ok(85 ** 2 - 13 ** 2 == 7056 and other == 84, 'G9')
q = G[9]; item('G10', q['stem'], [30, '0.7'], [q['sol'], q['trap']], [90, 21], need=0); grid(q, 30 * F('0.7'), 'G10')
says(q['sol'], r'$\dfrac{BD}{30} = 0.7$, so $BD = 21$', 'G10 answer'); says(q['stem'], r'angle $ABC$ and angle $BDC$ are right angles, $BC = 30$ and $\cos A = 0.7$', 'G10')
for i, q in enumerate(G):
    if q['type'] == 'ne': ok(len(q['accept']) == 1 and '$' in q['label'], 'G%d: one whole-number answer and a label' % (i + 1))

# ---- challenge
ok([q['diff'] for q in C] == ['Medium-hard', 'Hard', 'Hard', 'Hard · geometry blend', 'Hard', 'Hard'] and [q['ess'] for q in C] == [True] * 4 + [False] * 2, 'challenge: difficulty and stars')
ok([q['type'] for q in C] == ['ne'] * 5 + ['mc'] and [q.get('fig') for q in C] == ['c1'] + [None] * 5, 'challenge: formats and figures')
q = C[0]; item('C1', q['stem'], ['0.9', '0.3'], [q['sol'], q['trap']], [3], need=1); grid(q, F('0.9') / F('0.3'), 'Ch1')
says(q['stem'], r'$\tan(BAE)$ is $0.9$, and the value of $\tan(EDC)$ is $0.3$. What is the value of $\dfrac{BE}{EC}$?', 'Ch1')
q = C[1]; k = F(130, hyp(33, 56)); item('Ch2', q['stem'], [33, 56, 130], [q['sol'], q['trap']], [4225, 65, 2, 66], {'k': 2}, need=3); grid(q, 33 * k, 'Ch2')
ok(33 ** 2 + 56 ** 2 == 4225 and hyp(33, 56) == 65 and k == 2 and hyp(66, 112) == 130, 'Ch2: BC = 66'); says(q['stem'], r'$\tan A = \dfrac{33}{56}$ and $AB = 130$. What is the length of $\overline{BC}$?', 'Ch2')
q = C[2]; item('Ch3', q['stem'], [63, 20], [q['sol'], q['trap']], [180, 7, 9], {'k': 7}, need=3); grid(q, F(63, 180) * 20, 'Ch3'); ok(63 == 7 * 9 and 180 == 20 * 9, 'Ch3')
q = C[3]; ad = 45 * F('0.8'); bd = leg(45, int(ad))
item('Ch4', q['stem'], [45, '0.8'], [q['sol'], q['trap']], [36, 729, 27, 2, 54], need=3); grid(q, 2 * bd, 'Ch4'); ok(ad == 36 and 45 ** 2 - 36 ** 2 == 729 and bd == 27, 'Ch4: BC = 54')
says(q['stem'], r'$AB = AC = 45$ and $\sin B = 0.8$. What is the length of $\overline{BC}$?', 'Ch4')
q = C[4]; sc = (1 - F('0.2') ** 2) / 2
item('Ch5', q['stem'], ['0.2'], [q['sol'], q['trap']], ['0.04', 2, 1, '0.96', '0.48'], need=0); grid(q, sc, 'Ch5'); ok(sc == F('0.48') and F('0.2') ** 2 == F('0.04') and 1 - F('0.04') == F('0.96'), 'Ch5')
u, w = sp.symbols('u w'); ok(sp.expand((u - w) ** 2 - (u ** 2 - 2 * u * w + w ** 2)) == 0 and abs(0.8 - 0.6 - 0.2) < 1e-12 and abs(0.8 * 0.6 - 0.48) < 1e-12 and abs(0.8 ** 2 + 0.6 ** 2 - 1) < 1e-12, 'Ch5: such an angle exists (sine 0.8, cosine 0.6)')
says(q['stem'], r'$\sin x - \cos x = 0.2$. What is the value of $\sin x \cos x$?', 'Ch5'); says(q['sol'], r'$\sin^2 x - 2\sin x\cos x + \cos^2 x = 0.04$', 'Ch5 expansion')
q = C[5]; opts = [2 * sp.pi / 3, 4 * sp.pi / 3, 5 * sp.pi / 3, 11 * sp.pi / 6]
ok(q['options'] == [r'$\dfrac{2\pi}{3}$', r'$\dfrac{4\pi}{3}$', r'$\dfrac{5\pi}{3}$', r'$\dfrac{11\pi}{6}$'], 'Ch6: choice strings match the builder')
hits = [i for i, t in enumerate(opts) if sp.simplify(sp.sin(t) + sp.sqrt(3) / 2) == 0 and 3 * sp.pi / 2 < t < 2 * sp.pi]; ok(hits == [2] and q['correct'] == 2, 'Ch6: one choice has that sine in that interval')
item('Ch6', q['stem'], [3, 2, 2, 3, 2], [q['sol'], q['trap']], [60, 270, 360, 300, 180, 5, 240, 330, 1], need=2)
ok(sp.sin(sp.rad(60)) == sp.sqrt(3) / 2 and 360 - 60 == 300 and F(300, 180) == F(5, 3) and sp.sin(sp.rad(240)) == -sp.sqrt(3) / 2 and F(4, 3) * 180 == 240 and F(11, 6) * 180 == 330 and sp.sin(sp.rad(330)) == -sp.Rational(1, 2), 'Ch6: 300 degrees; the other choices')
says(q['stem'], r'$\dfrac{3\pi}{2} < \theta < 2\pi$. If $\sin\theta = -\dfrac{\sqrt{3}}{2}$', 'Ch6')

# ---- exit
q = X[0]; ok(hyp(65, 72) == 97, 'X1'); mc(q, [tex(F(65, 97)), tex(F(72, 97)), tex(F(65, 72)), tex(F(72, 65))], [F(65, 97), F(72, 97), F(65, 72), F(72, 65)], F(65, 97), 'X1'); item('X1', q['q'], [65, 72, 97, 65], [q['exp']], [])
q = X[1]; mc(q, ['$42$', '$48$', '$132$', '$138$'], [42, 48, 132, 138], 90 - 48, 'X2'); item('X2', q['q'], [48, 0, 90], [q['exp']], [42], {'x': 42}, need=1)
q = X[2]; mc(q, [r'$50^\circ$', r'$100^\circ$', r'$200^\circ$', r'$324^\circ$'], [50, 100, 200, 324], F(5, 9) * 180, 'X3'); item('X3', q['q'], [5, 9], [q['exp']], [180, 20, 100], need=1)

# ============================================================================================ figures
def d2(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def angle(at, p, q):
    a1 = math.atan2(p[1] - at[1], p[0] - at[0]); a2 = math.atan2(q[1] - at[1], q[0] - at[0]); d = abs(a1 - a2) % (2 * math.pi)
    return min(d, 2 * math.pi - d) / DEG
def P(fig, name): return next(p['p'] for p in B.FIGS[fig]['pts'] if p['t'] == name)
def labels(fig): return sorted(s['t'] for s in B.FIGS[fig].get('sides', []))
def right_at(fig, name):
    return any(d2(q['at'], P(fig, name)) < 1e-6 for q in B.FIGS[fig]['rights'])
used = set(re.findall(r'data-fig="(\w+)"', B.RULES)) | {s['fig'] for s in S if s.get('fig')} | {q['fig'] for q in G + C if q.get('fig')}
ok(used == set(B.FIGS) and len(B.FIGS) == 9, 'every figure is used, and every figure used exists')
for name, f in B.FIGS.items():
    ok(len(f.get('alt', '')) > 40, 'figure %s has a description' % name)
    for q in f.get('rights', []): ok(abs(angle(q['at'], q['a'], q['b']) - 90) < 0.05, 'figure %s: each right-angle mark is on a right angle' % name)
    for a in f.get('arcs', []):
        m = re.fullmatch(r'(\d+)°', a.get('t') or '')
        if m: ok(abs(angle(a['at'], a['a'], a['b']) - int(m.group(1))) < 0.05, 'figure %s: the angle marked %s is drawn that size' % (name, a['t']))
A_, B_, C_ = P('s1', 'A'), P('s1', 'B'), P('s1', 'C')
ok(abs(d2(A_, C_) / d2(B_, C_) - 21 / 20) < 1e-3 and right_at('s1', 'C') and labels('s1') == ['20', '21'], 'figure s1: legs 21 and 20, right angle at C')
ok([s['t'] for s in B.FIGS['s1']['sides'] if d2(s['a'], A_) < 1e-6 or d2(s['b'], A_) < 1e-6] == ['21'], 'figure s1: 21 is on side AC')
A_, B_, C_ = P('g1', 'A'), P('g1', 'B'), P('g1', 'C')
ok(abs(d2(A_, C_) / d2(B_, C_) - 55 / 48) < 1e-3 and abs(d2(A_, B_) / d2(B_, C_) - 73 / 48) < 1e-3 and right_at('g1', 'C') and labels('g1') == ['48', '55', '73'], 'figure g1: sides 48, 55, 73, right angle at C')
for s in B.FIGS['g1']['sides']:
    ends = {n for n in 'ABC' for e in (s['a'], s['b']) if d2(e, P('g1', n)) < 1e-6}; ok(ends == {'55': {'A', 'C'}, '48': {'B', 'C'}, '73': {'A', 'B'}}[s['t']], 'figure g1: %s is on its side' % s['t'])
A_, B_, C_ = P('g5', 'A'), P('g5', 'B'), P('g5', 'C')
ok(abs(angle(A_, B_, C_) - 35) < 0.05 and right_at('g5', 'C') and labels('g5') == ['12'] and [a['t'] for a in B.FIGS['g5']['arcs']] == ['35°'], 'figure g5: 35 degrees at A, right angle at C, 12 on AC')
s = B.FIGS['g5']['sides'][0]; ok({tuple(s['a']), tuple(s['b'])} == {tuple(A_), tuple(C_)} and d2(B.FIGS['g5']['arcs'][0]['at'], A_) < 1e-6, 'figure g5: labels are on AC and at A')
A_, B_, C_, D_ = (P('g10', n) for n in 'ABCD')
ok(abs(angle(B_, A_, C_) - 90) < 0.05 and abs(angle(D_, B_, C_) - 90) < 0.05 and abs(d2(B_, D_) / d2(B_, C_) - 0.7) < 2e-3 and abs(d2(A_, B_) / d2(A_, C_) - 0.7) < 2e-3, 'figure g10: right angles at B and D, cos A = 0.7, BD = 0.7 BC')
ok(abs(D_[1] - A_[1]) < 1e-6 and A_[0] < D_[0] < C_[0] and labels('g10') == ['30'] and {tuple(B.FIGS['g10']['sides'][0]['a']), tuple(B.FIGS['g10']['sides'][0]['b'])} == {tuple(B_), tuple(C_)} and right_at('g10', 'B') and right_at('g10', 'D'), 'figure g10: D is on AC and 30 is on BC')
A_, B_, C_, D_, E_ = (P('c1', n) for n in 'ABCDE')
ok(abs(angle(B_, A_, C_) - 90) < 0.05 and abs(angle(C_, B_, D_) - 90) < 0.05 and abs(angle(D_, C_, A_) - 90) < 0.05 and abs(E_[0] - B_[0]) < 1e-6 and C_[1] < E_[1] < B_[1], 'figure c1: a rectangle with E on BC')
ok(abs(d2(B_, E_) / d2(A_, B_) - 0.9) < 1e-3 and abs(d2(E_, C_) / d2(D_, C_) - 0.3) < 1e-3 and abs(d2(B_, E_) / d2(E_, C_) - 3) < 1e-2, 'figure c1: tan(BAE) = 0.9, tan(EDC) = 0.3, BE / EC = 3')
f = B.FIGS['r_sim']; ok(sorted(s['t'] for s in f['sides']) == ['10', '12', '13', '24', '26', '5'], 'figure r_sim: side labels')
for s in f['sides']: ok(abs(d2(s['a'], s['b']) / 0.25 - int(s['t'])) < 0.02, 'figure r_sim: the side marked %s is drawn to scale' % s['t'])
f = B.FIGS['r_unit']; ok(f['circles'] == [dict(c=[0, 0], r=1.0)] and abs(d2(f['dots'][0], [0, 0]) - 1) < 1e-3 and f['sides'][0]['t'] == '1' and f['texts'][0]['t'] == '(cos θ, sin θ)', 'figure r_unit: the point is on the unit circle')
f = B.FIGS['r_co']; ok(sorted(s['t'] for s in f['sides']) == ['a', 'b', 'c'] and [a['t'] for a in f['arcs']] == ['x°', '(90 − x)°'], 'figure r_co: labels')
for s in f['sides']:
    ends = {n for n in 'ABC' for e_ in (s['a'], s['b']) if d2(e_, P('r_co', n)) < 1e-6}; ok(ends == {'a': {'B', 'C'}, 'b': {'A', 'C'}, 'c': {'A', 'B'}}[s['t']], 'figure r_co: side %s is across from its angle' % s['t'])
ok(d2(f['arcs'][0]['at'], P('r_co', 'A')) < 1e-6 and d2(f['arcs'][1]['at'], P('r_co', 'B')) < 1e-6 and right_at('r_co', 'C'), 'figure r_co: x at A, 90 - x at B, right angle at C')
f = B.FIGS['r_ratio']; tx = {t['t']: t['at'] for t in f['texts']}; A_, B_, C_ = (P('r_ratio', n) for n in 'ABC')
ok(right_at('r_ratio', 'C') and tx['adjacent'][1] < 0 and A_[0] < tx['adjacent'][0] < C_[0] and tx['opposite'][0] > C_[0] and tx['hypotenuse'][0] < 2.4 and d2(f['arcs'][0]['at'], A_) < 1e-6, 'figure r_ratio: side names sit by their sides, named from angle A')

# ============================================================================================ page copy
for name, n_words in (('TAB2_IDEA', []), ('TOOLBAR', [7, 3, 2.333]), ('CHALLENGE_INTRO', []), ('TAKEAWAY_PROMPT', [])): within(getattr(B, name), n_words, name)
within(B.GAUNTLET_INTRO, [1, 20, 37], 'GAUNTLET_INTRO')
ok(B.GAUNTLET_INTRO.startswith('Ten SAT-style') and len(G) == 10 and 'three include a figure' in B.GAUNTLET_INTRO and sum(1 for q in G if q.get('fig')) == 3, 'practice intro: ten questions, three figures')
ok('These six questions' in B.CHALLENGE_INTRO and len(C) == 6 and sum('geometry blend' in q['diff'] for q in C) == 1, 'challenge intro: six questions, one blend')
ok('Sections A to D use the starred rules, and section E covers the unstarred ones. Section F adds finding an angle from a ratio, which comes up less often.' in B.TOOLBAR and [s['sec'][0] for s in FL] == list('ABCDEF'), 'skill practice toolbar names the sections')
# ============================================================================================ sentences that carry an answer or a given
says(B.RULES, B.A_STYLE + '>Special Right Triangles</a>', 'the link names the Special Right Triangles sheet'); ok('SAT Math' not in B.RULES, 'the rules tab names no sheet by number')
ok((B.NEXT_URL, B.NEXT_TITLE) == (B.SITE + 'test-prep/sat/SAT-Math-14-Area-and-Volume.html', 'Area and Volume') and B.SIM_URL == B.SITE + 'test-prep/sat/SAT-Math-4C-Similar-Figures.html', 'the next sheet in the work-through order, and the link back to Similar Figures')
says(cards[4], r'$1$ radian is about $57.3^\circ$', 'R5 size'); says(cards[6], r'circle with radius $1$ and center at the origin', 'R7 radius')
says(S[0]['sol'], r'with length $20$. The hypotenuse is $29$', 'S1 sides'); says(S[2]['trap'], r'Setting $5x - 4$ equal to $3x + 14$', 'S3 mistake'); says(S[3]['trap'], r'Multiplying the ratio by $4$', 'S4 mistake')
says(S[4]['micro']['exp'], r'so the angle measures $\dfrac{6\pi}{5}$ radians', 'S5 micro'); says(S[5]['sol'], r'opposite side $9$ and hypotenuse $41$ has an adjacent side of $40$', 'S6 other route')
says(S[6]['micro']['exp'], r'$\dfrac{3\pi}{2}$ radians is $270^\circ$', 'S7 micro'); says(FL[0]['items'][5]['exp'], r'and the opposite side is $60$', 'A6')
says(FL[3]['items'][3]['exp'], r'so the angle measures $\dfrac{5\pi}{4}$ radians', 'D4'); says(FL[4]['items'][2]['exp'], r'$3(\sin^2 x + \cos^2 x) = 3 \cdot 1$', 'E3')
says(G[7]['trap'], r'the third side is $\sqrt{89^2 - 80^2} = 39$', 'G8 third side'); says(G[8]['sol'], r'the leg of length $84$: $\sin(y^\circ) = \dfrac{84}{85}$', 'G9 answer'); says(C[1]['sol'], r'so $AB = 65k$', 'Ch2 hypotenuse')
says(C[4]['sol'], r'$\sin^2 x + \cos^2 x = 1$, so $1 - 2\sin x\cos x = 0.04$', 'Ch5 identity step'); says(C[4]['trap'], r'which the identity replaces with $1$', 'Ch5 mistake')
says(C[5]['sol'], r'Between $\dfrac{3\pi}{2}$ and $2\pi$ is Quadrant IV, from $270^\circ$ to $360^\circ$', 'Ch6 quadrant'); says(C[5]['trap'], r'is in Quadrant IV but has a sine of $-\dfrac{1}{2}$', 'Ch6 mistake')
print(n_checks, 'checks passed;', N_EQ[0], 'printed equations tested')
