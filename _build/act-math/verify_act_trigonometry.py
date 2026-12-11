#!/usr/bin/env python3
"""Answer-key recomputations for ACT Math: Trigonometry (needs sympy).
Run: python3 verify_act_trigonometry.py  -> prints the number of checks; exits non-zero on a failure.
Imports build_act_trigonometry.py (keep the two files together). Each answer is worked out again here from
the question's own numbers, then compared with what the builder stores: the answer key, the accepted typed
forms, the numbers printed in the rules and solutions, and the coordinates behind every figure."""
import math, re, sys
from sympy import (symbols, sin, cos, tan, sec, atan, sqrt, pi, Rational as R, simplify, sympify, N, rad, deg,
                   solveset, Interval, S, Abs, trigsimp, nsimplify)
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
import build_act_trigonometry as B

x, a, b = symbols('x a b', positive=True)
n = 0
D = lambda d: rad(d)                         # degrees -> radians, exact


def check(label, got, want):
    global n
    n += 1
    if simplify(sympify(got) - sympify(want)) != 0:
        print('FAIL', label, got, want); sys.exit(1)


def ok(label, cond):
    global n
    n += 1
    if not cond:
        print('FAIL', label); sys.exit(1)


def about(label, value, shown, places, text=None):
    """A rounded value printed on the sheet: recompute it, round it, and confirm the sheet shows that number."""
    got = round(float(N(value)), places)
    ok('%s: %s rounds to %s, sheet says %s' % (label, N(value, 8), got, shown), abs(got - float(shown)) < 1e-9)
    if text is not None:
        ok('%s: "%s" is printed' % (label, shown), re.search(r'(?<![\d.])' + re.escape(shown) + r'(?!\.?\d)', text) is not None)


def tex(s):
    """'$-\\dfrac{\\sqrt{3}}{2}$' -> a sympy number. Handles \\dfrac, \\sqrt, \\pi, degrees and sin/cos/tan of a degree measure."""
    s = s.strip().strip('$').replace('\\left', '').replace('\\right', '').replace('{,}', '').replace('^\\circ', 'DEG')
    s = re.sub(r'\\(sin|cos|tan)\s*(\d+)DEG', r'\1(\2*pi/180)', s).replace('DEG', '')
    for _ in range(8):
        t = re.sub(r'\\dfrac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
        t = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', t)
        if t == s: break
        s = t
    s = s.replace('\\pi', 'pi').replace('^', '**')
    assert '\\' not in s, s
    return parse_expr(s, transformations=standard_transformations + (implicit_multiplication_application,))


def opts(item): return item.get('options') or item.get('opts')
def key(item): return tex(opts(item)[item['correct']])
def acc(item): return sympify(item['accept'][0], rational=True)


def accepted(label, item, want):
    """The first accepted form is the exact answer; every other form is one the grader would also take for it."""
    check(label, acc(item), want)
    w = float(N(want))
    for alt in item['accept'][1:]:
        v = float(sympify(alt, rational=True))
        ok('%s alt %s' % (label, alt), abs(v - w) < 0.0011)


def distinct(label, item):
    o = opts(item)
    ok(label + ' has four different choices', len(o) == 4 and len(set(o)) == 4 and 0 <= item['correct'] < 4)


def others_differ(label, item, want, f=tex):
    """The keyed choice equals the recomputed answer, and no other choice does."""
    for i, o in enumerate(opts(item)):
        same = abs(float(N(f(o))) - float(N(want))) < 1e-9
        ok('%s choice %s' % (label, 'ABCD'[i]), same == (i == item['correct']))


# ───────── figure geometry ─────────
def dist(p, q): return math.hypot(p[0] - q[0], p[1] - q[1])
def angle(at, p, q):
    u = (p[0] - at[0], p[1] - at[1]); v = (q[0] - at[0], q[1] - at[1])
    return math.degrees(math.acos((u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v))))
def near(label, got, want, tol=0.02): ok('%s: %.4f vs %s' % (label, got, want), abs(got - want) <= tol)
def side_len(fig, t):
    s = [g for g in B.FIGS[fig]['sides'] if g['t'] == t]
    assert len(s) == 1, (fig, t)
    return dist(s[0]['a'], s[0]['b'])
def arc_deg(fig, t):
    s = [g for g in B.FIGS[fig]['arcs'] if g.get('t') == t]
    assert len(s) == 1, (fig, t)
    return angle(s[0]['at'], s[0]['a'], s[0]['b'])


RU = B.RULES
# ═════════ Tab 1: rules ═════════
# Rule 1
check('R1A', R(3, 5)**2 + R(4, 5)**2, 1); check('R1A', R(3, 5) / R(4, 5), R(3, 4)); check('R1B', R(4, 5) / R(3, 5), R(4, 3))
check('R1C', sqrt(11**2 + 60**2), 61); check('R1C', 121 + 3600, 3721)
check('R1 note', R(30, 50), R(3, 5)); check('R1 note', 30**2 + 40**2, 50**2)
A_ = atan(R(3, 4)); check('R1 cofunction', sin(A_), cos(pi / 2 - A_))
# Rule 2
about('R2A', 20 * sin(D(40)), '12.9', 1, RU); about('R2B', 18 * tan(D(35)), '12.6', 1, RU)
about('R2C', 9 / sin(D(25)), '21.3', 1, RU); about('R2D', deg(atan(R(7, 10))), '35', 0, RU)
f = B.FIGS['r_elev']; arcs = f['arcs']
near('R2 fig: elevation equals depression', angle(arcs[0]['at'], arcs[0]['a'], arcs[0]['b']), angle(arcs[1]['at'], arcs[1]['a'], arcs[1]['b']), 1e-6)
# Rule 3
check('R3A', sqrt(41**2 - 9**2), 40); check('R3A', 41**2 - 9**2, 1600)
t = atan(R(9, 40)); check('R3A', sin(t), R(9, 41)); check('R3A', cos(t), R(40, 41))
t = atan(R(2, 3)); check('R3B', sin(t), 2 * sqrt(13) / 13); check('R3B', 2 / sqrt(13), 2 * sqrt(13) / 13)
check('R3C', 1 - R(5, 13)**2, R(144, 169)); check('R3C', sqrt(R(144, 169)), R(12, 13)); check('R3C', R(5, 13)**2, R(25, 169))
X = symbols('X'); check('R3D', trigsimp((sin(X)**2 + cos(X)**2) / cos(X) - sec(X)), 0)
# Rule 4: the table of exact values, read from the page itself
tables = re.findall(r'<table class="cases">.*?</table>', RU, flags=re.S)
ok('two tables', len(tables) == 2)
rows = [[c for c in re.findall(r'<td[^>]*>(.*?)</td>', r, flags=re.S)] for r in re.findall(r'<tr>(<td.*?)</tr>', tables[0], flags=re.S)]
ok('five rows of exact values', len(rows) == 5)
for r in rows:
    d = int(re.match(r'\$(\d+)\^', r[0]).group(1))
    check('R4 table radians %d' % d, tex(r[1]), D(d)); check('R4 table sin %d' % d, tex(r[2]), sin(D(d))); check('R4 table cos %d' % d, tex(r[3]), cos(D(d)))
    if d == 90: ok('R4 table tan 90', r[4] == 'undefined')
    else: check('R4 table tan %d' % d, tex(r[4]), tan(D(d)))
check('R4 frow', D(150), 5 * pi / 6); check('R4 frow', deg(3 * pi / 4), 135)
for k_, d in enumerate((0, 30, 45, 60, 90)): check('R4 pattern', sin(D(d)), sqrt(k_) / 2); check('R4 pattern', cos(D(d)), sqrt(4 - k_) / 2)
check('R4A', 14 * sin(D(30)), 7); check('R4A', 14 * cos(D(30)), 7 * sqrt(3))
check('R4B', D(240), 4 * pi / 3); check('R4B', deg(2 * pi / 5), 72); check('R4C', sin(pi / 3), sqrt(3) / 2)
f = B.FIGS['r_45']; near('R4 fig 45', angle(f['arcs'][0]['at'], f['arcs'][0]['a'], f['arcs'][0]['b']), 45)
near('R4 fig 45', angle(f['arcs'][1]['at'], f['arcs'][1]['a'], f['arcs'][1]['b']), 45)
near('R4 fig 45 hyp', side_len('r_45', '√2') / dist(f['sides'][0]['a'], f['sides'][0]['b']), math.sqrt(2), 1e-3)
near('R4 fig 30', arc_deg('r_30', '30°'), 30); near('R4 fig 60', arc_deg('r_30', '60°'), 60)
near('R4 fig 30 long leg', side_len('r_30', '√3') / side_len('r_30', '1'), math.sqrt(3), 2e-3)
near('R4 fig 30 hyp', side_len('r_30', '2') / side_len('r_30', '1'), 2, 2e-3)
s30 = [g for g in B.FIGS['r_30']['sides'] if g['t'] == '1'][0]; a30 = [g for g in B.FIGS['r_30']['arcs'] if g['t'] == '30°'][0]
ok('R4 fig 30: the side labeled 1 is across from the 30 degree angle', a30['at'] not in (s30['a'], s30['b']))
# Rule 5: the sign table, read from the page
rows = [[c for c in re.findall(r'<td[^>]*>(.*?)</td>', r, flags=re.S)] for r in re.findall(r'<tr>(<td.*?)</tr>', tables[1], flags=re.S)]
ok('four quadrants', [r[0] for r in rows] == ['I', 'II', 'III', 'IV'])
for r in rows:
    lo, hi = [int(v) for v in re.findall(r'\$(\d+)\^', r[1])]
    mid = D(R(lo + hi, 2))
    for cell, fn in zip(r[2:], (sin, cos, tan)):
        ok('R5 sign %s %s' % (r[0], fn.__name__), cell == ('positive' if fn(mid) > 0 else 'negative'))
check('R5A', sin(D(150)), R(1, 2)); check('R5A', cos(D(150)), -sqrt(3) / 2)
check('R5B', sin(D(225)), -sqrt(2) / 2); check('R5B', cos(D(225)), -sqrt(2) / 2); check('R5B', tan(D(225)), 1)
t = pi + atan(R(4, 3)); check('R5C', cos(t), -R(3, 5)); check('R5C', sin(t), -R(4, 5)); check('R5C', tan(t), R(4, 3))
check('R5D', deg(5 * pi / 3), 300); check('R5D', cos(5 * pi / 3), R(1, 2)); check('R5D', sin(5 * pi / 3), -sqrt(3) / 2)
f = B.FIGS['r_unit']; near('R5 fig: the point is on the unit circle', dist(f['dots'][0], [0, 0]), 1, 1e-3)
ok('R5 fig: radius 1', f['circles'][0]['r'] == 1)
# Rule 6
check('R6A period', 2 * pi / 6, pi / 3); check('R6A', -1 + 4, 3); check('R6A', -1 - 4, -5)
check('R6B', 2 * pi / R(1, 2), 4 * pi); check('R6C', R(9 + 1, 2), 5); check('R6C', R(9 - 1, 2), 4)
cv = B.FIGS['r_graph']['curves']
ok('R6 fig curves', (cv[0]['trig'], cv[0]['A'], cv[0]['B']) == ('sin', 1, 1) and (cv[1]['trig'], cv[1]['A'], cv[1]['B']) == ('sin', 3, 2))
ok('R6 fig stays inside the window', B.FIGS['r_graph']['ymax'] > 3 and B.FIGS['r_graph']['ymin'] < -3)
# Rule 7
check('R7A', 10 * sin(D(45)) / sin(D(30)), 10 * sqrt(2))
check('R7B', 25 + 64 - 2 * 5 * 8 * cos(D(60)), 49); check('R7B', sqrt(49), 7)
check('R7C', R(1, 2) * 6 * 10 * sin(D(30)), 15); check('R7 note', cos(D(90)), 0)
# Common mistakes
ok('M2', R(36, 85) < 1 < R(85, 36)); check('M1 legs', sqrt(16**2 + 63**2), 65)
about('M3', 9 / sin(D(25)), '21.3', 1, RU); about('M3', 9 * sin(D(25)), '3.8', 1, RU)
about('M4', sin(30), '-0.988', 3, RU); check('M4', sin(D(30)), R(1, 2)); check('M5', cos(D(120)), -R(1, 2))
check('M6', 2 * pi / 10, pi / 5); check('M7', sin(D(30))**2 + cos(D(30))**2, 1); check('M7', sin(D(30))**2, R(1, 4))
about('M7', sin(D(30)) + cos(D(30)), '1.37', 2, RU)

# ═════════ Tab 2: worked examples ═════════
S_ = B.STEPS
ok('seven steps, starred first', [s['ess'] for s in S_] == [True] * 5 + [False] * 2 and B.LAST_STARRED_STEP_INDEX == 4)
# Step 1
check('S1', sqrt(21**2 + 20**2), 29); check('S1', 21**2 + 20**2, 841)
f = B.FIGS['s1']; Aa, Cc, Bb = [p['p'] for p in f['pts']]
ok('S1 fig letters', [p['t'] for p in f['pts']] == ['A', 'C', 'B'])
near('S1 fig AC', dist(Aa, Cc), 21); near('S1 fig BC', dist(Bb, Cc), 20); near('S1 fig right angle at C', angle(Cc, Aa, Bb), 90)
near('S1 fig label 21', side_len('s1', '21'), 21); near('S1 fig label 20', side_len('s1', '20'), 20)
tA = atan(R(20, 21)); check('S1 sin A', sin(tA), R(20, 29)); check('S1 cos A', cos(tA), R(21, 29)); check('S1 tan A', tan(tA), R(20, 21))
accepted('S1 micro', S_[0]['micro'], cos(tA))
# Step 2
about('S2', 60 * tan(D(28)), '31.9', 1, S_[1]['sol']); about('S2', 60 * tan(D(28)), '32', 0, S_[1]['sol'])
about('S2', tan(D(28)), '0.532', 3, S_[1]['sol']); about('S2 mistake', 60 / tan(D(28)), '113', 0, S_[1]['trap'])
near('S2 fig angle', arc_deg('s2', '28°'), 28)
m = S_[1]['micro']; distinct('S2 micro', m); others_differ('S2 micro', m, 4 / sin(D(11))); about('S2 micro', 4 / sin(D(11)), '21', 0, m['exp'])
# Step 3
check('S3', sqrt(35**2 + 12**2), 37); check('S3', 35**2 + 12**2, 1369)
t = atan(R(35, 12)); check('S3', cos(t), R(12, 37)); check('S3 mistake', sin(t), R(35, 37))
accepted('S3 micro', S_[2]['micro'], sqrt(1 - R(39, 89)**2)); check('S3 micro', 89**2 - 39**2, 6400); check('S3 micro', sqrt(6400), 80)
# Step 4
check('S4', 18 * sin(D(60)), 9 * sqrt(3)); check('S4', 18 * cos(D(60)), 9); check('S4', (9 * sqrt(3))**2 + 9**2, 18**2)
check('S4', (9 * sqrt(3))**2, 243); about('S4 mistake', sin(D(60)), '0.87', 2, S_[3]['trap'])
near('S4 fig angle', arc_deg('s4', '60°'), 60)
f = B.FIGS['s4']; sx = [g for g in f['sides'] if g['t'] == 'x'][0]; a60 = f['arcs'][0]
ok('S4 fig: x is across from the 60 degree angle', a60['at'] not in (sx['a'], sx['b']))
near('S4 fig: x to hypotenuse', side_len('s4', 'x') / side_len('s4', '18'), math.sqrt(3) / 2, 1e-3)
accepted('S4 micro', S_[3]['micro'], deg(5 * pi / 12))
# Step 5
check('S5', sqrt(625 - 49), 24); check('S5', 625 - 49, 576)
t = pi - atan(R(24, 7)); ok('S5 quadrant II', pi / 2 < t < pi)
check('S5', cos(t), -R(7, 25)); check('S5', sin(t), R(24, 25)); check('S5', tan(t), -R(24, 7))
f = B.FIGS['s5']; ok('S5 fig point', f['dots'][0] == [-7, 24]); near('S5 fig distance', dist(f['dots'][0], [0, 0]), 25)
near('S5 fig 7', side_len('s5', '7'), 7); near('S5 fig 24', side_len('s5', '24'), 24); near('S5 fig 25', side_len('s5', '25'), 25)
near('S5 fig theta', angle(f['arcs'][0]['at'], f['arcs'][0]['a'], f['arcs'][0]['b']), math.degrees(float(t)), 0.01)
accepted('S5 micro', S_[4]['micro'], cos(D(240)))
# Step 6
check('S6 period', 2 * pi / 4, pi / 2); check('S6 max', 2 + 5, 7); check('S6 min', 2 - 5, -3)
f = B.FIGS['s6']; c = f['curves'][0]
ok('S6 fig curve', (c['trig'], c['A'], c['B'], c['D']) == ('cos', 5, 4, 2) and c['x0'] == 0 and abs(c['x1'] - math.pi) < 1e-3)
ok('S6 fig window', f['ymax'] > 7 and f['ymin'] < -3 and f['xmax'] > math.pi)
ok('S6 fig y ticks', sorted(t_['y'] for t_ in f['ticks'] if 'y' in t_) == [-3, 2, 7])
ok('S6 fig midline', (f['segs'][0]['y1'], f['segs'][0]['y2']) == (2, 2))
accepted('S6 micro', S_[5]['micro'], 2 * pi / (pi / 4))
# Step 7
check('S7', 49 + 64 - 2 * 7 * 8 * cos(D(120)), 169); check('S7', sqrt(169), 13); check('S7 mistake', 49 + 64 - 2 * 7 * 8 * R(1, 2), 57)
near('S7 fig angle', arc_deg('s7', '120°'), 120); near('S7 fig 8', side_len('s7', '8 m'), 8); near('S7 fig 7', side_len('s7', '7 m'), 7)
near('S7 fig c', side_len('s7', 'c'), 13)
accepted('S7 micro', S_[6]['micro'], 20 * R(7, 10) / R(4, 10))

# ═════════ Tab 3: Skill Practice ═════════
F = [it for sec_ in B.FLUENCY for it in sec_['items']]
ok('20 skill practice items in 5 sections', len(F) == 20 and [len(s['items']) for s in B.FLUENCY] == [4] * 5)
t1 = atan(R(33, 56)); t2 = atan(R(10, 24))
want = [sin(t1), tan(t1), cos(t2), sin(pi / 2 - t2),
        40 * R(75, 100), 80 * R(47, 100), 25 * R(16, 10), 28 / R(80, 100),
        tan(sympify('acos(48/73)', rational=True)), 1 - R(19, 100), 1 / R(1, 4), 5,
        sin(D(120)), deg(7 * pi / 6), tan(D(135)), sin(11 * pi / 6),
        Abs(-6), pi / (2 * pi / 8), -7 + 3, sqrt(25 + 256 - 2 * 5 * 16 * cos(D(120)))]
for i, (it, w) in enumerate(zip(F, want)):
    if it.get('mc'):
        distinct('F%d' % (i + 1), it); others_differ('F%d' % (i + 1), it, w)
    else:
        accepted('F%d' % (i + 1), it, w)
check('F1 triple', 33**2 + 56**2, 65**2); check('F3 hypotenuse', sqrt(10**2 + 24**2), 26); check('F9', sqrt(73**2 - 48**2), 55); check('F9', 73**2 - 48**2, 3025)
check('F20', 25 + 256 + 80, 361); check('F20', sqrt(361), 19); check('F18', 2 * pi / 8, pi / 4)
about('F5 given value', sin(D(49)), '0.75', 2, F[4]['q']); about('F6 given value', cos(D(62)), '0.47', 2, F[5]['q'])
about('F7 given value', tan(D(58)), '1.6', 1, F[6]['q']); about('F8 given value', cos(D(37)), '0.80', 2, F[7]['q'])
f = B.FIGS['fa1']; near('fa1 56', side_len('fa1', '56'), 56); near('fa1 33', side_len('fa1', '33'), 33); near('fa1 65', side_len('fa1', '65'), 65)
th = f['arcs'][0]; s7 = [g for g in f['sides'] if g['t'] == '33'][0]
ok('fa1: the side of length 33 is across from theta', th['at'] not in (s7['a'], s7['b'])); near('fa1 theta', angle(th['at'], th['a'], th['b']), math.degrees(float(t1)), 0.01)
f = B.FIGS['fa2']; near('fa2 24', side_len('fa2', '24'), 24); near('fa2 10', side_len('fa2', '10'), 10)
th = f['arcs'][0]; s10 = [g for g in f['sides'] if g['t'] == '10'][0]; s24 = [g for g in f['sides'] if g['t'] == '24'][0]
ok('fa2: 10 is across from theta and 24 touches it', th['at'] not in (s10['a'], s10['b']) and th['at'] in (s24['a'], s24['b']))
ok('fa2: no hypotenuse label', len(f['sides']) == 2)
ok('skill practice figures', [it.get('fig') for it in F[:4]] == ['fa1', 'fa1', 'fa2', 'fa2'] and not any(it.get('fig') for it in F[4:]))

# ═════════ Tab 4: ACT-style practice ═════════
G = B.GAUNTLET
for i, q in enumerate(G): distinct('G%d' % (i + 1), q)
for i, q in enumerate(B.CHALLENGE): distinct('C%d' % (i + 1), q)
for i, q in enumerate(B.EXIT): distinct('E%d' % (i + 1), q)
ok('all multiple choice', all(q['type'] == 'mc' for q in G + B.CHALLENGE) and len(G) == 10 and len(B.CHALLENGE) == 6 and len(B.EXIT) == 3)
# G1
check('G1 triple', 28**2 + 45**2, 53**2); t = atan(R(28, 45)); others_differ('G1', G[0], tan(t))
check('G1 A is sine', tex(G[0]['options'][0]), sin(t)); check('G1 C is cosine', tex(G[0]['options'][2]), cos(t)); check('G1 D', tex(G[0]['options'][3]), 1 / tan(t))
near('p1 45', side_len('p1', '45'), 45); near('p1 28', side_len('p1', '28'), 28); near('p1 53', side_len('p1', '53'), 53)
f = B.FIGS['p1']; th = f['arcs'][0]; s28 = [g for g in f['sides'] if g['t'] == '28'][0]
ok('p1: 28 is across from theta', th['at'] not in (s28['a'], s28['b']))
# G2
others_differ('G2', G[1], 15 * cos(D(68))); about('G2', 15 * cos(D(68)), '5.6', 1, G[1]['sol'])
check('G2 B is the height', tex(G[1]['options'][1]), 15 * sin(D(68)))
# G3
others_differ('G3', G[2], deg(5 * pi / 9)); check('G3 C', 180 * R(9, 5), 324); check('G3 B', 360 * R(5, 9), 200); ok('G3 check', pi / 2 < 5 * pi / 9 < pi)
# G4
h = 200 * tan(D(42)); vals = [float(tex(o)) for o in G[3]['options']]
ok('G4 closest', min(range(4), key=lambda i: abs(vals[i] - float(h))) == G[3]['correct'])
about('G4', 200 * R(900, 1000), '180', 0, G[3]['sol']); about('G4', h, '180', 0)
about('G4 note', sin(D(42)), '0.669', 3, G[3]['stem']); about('G4 note', cos(D(42)), '0.743', 3, G[3]['stem']); about('G4 note', tan(D(42)), '0.900', 3, G[3]['stem'])
about('G4 A', 200 * R(669, 1000), '134', 0); about('G4 B', 200 * R(743, 1000), '149', 0); about('G4 D', 200 / R(900, 1000), '222', 0)
about('G4 A exact', 200 * sin(D(42)), '134', 0); about('G4 B exact', 200 * cos(D(42)), '149', 0); about('G4 D exact', 200 / tan(D(42)), '222', 0)
ok('G4 choices', [int(v) for v in vals] == [134, 149, 180, 222]); near('p4 angle', arc_deg('p4', '42°'), 42)
# G5
t = sympify('asin(2/3)', rational=True); others_differ('G5', G[4], cos(t)); check('G5', sqrt(9 - 4) / 3, cos(t)); check('G5 identity', 1 - R(4, 9), R(5, 9))
check('G5 C', tex(G[4]['options'][2]), sqrt(9 + 4) / 3); ok('G5 C is more than 1', tex(G[4]['options'][2]) > 1); check('G5 A', tex(G[4]['options'][0]), 1 - R(2, 3))
# G6
t = pi + atan(R(15, 8)); ok('G6 quadrant III', pi < t < 3 * pi / 2); check('G6', cos(t), -R(8, 17)); check('G6', sqrt(289 - 64), 15)
others_differ('G6', G[5], tan(t))
# G7
ok('G7 key', G[6]['options'][G[6]['correct']] == r'Amplitude $2$, period $\dfrac{2\pi}{5}$'); check('G7', 2 * pi / 5, R(2, 5) * pi)
# G8
others_differ('G8', G[7], cos(7 * pi / 4)); check('G8', deg(7 * pi / 4), 315); check('G8 A', tex(G[7]['options'][0]), sin(7 * pi / 4))
# G9
qr = sqrt(9**2 + 14**2 - 2 * 9 * 14 * cos(D(50))); others_differ('G9', G[8], qr); about('G9', qr, '10.7', 1, G[8]['sol'])
check('G9 D is the square', tex(G[8]['options'][3]), qr**2)
f = B.FIGS['p9']; Pp, Rr, Qq = [p['p'] for p in f['pts']]; ok('p9 letters', [p['t'] for p in f['pts']] == ['P', 'R', 'Q'])
near('p9 PQ', dist(Pp, Qq), 9); near('p9 PR', dist(Pp, Rr), 14); near('p9 angle P', angle(Pp, Qq, Rr), 50); near('p9 QR', dist(Qq, Rr), float(qr))
near('p9 label 9', side_len('p9', '9'), 9); near('p9 label 14', side_len('p9', '14'), 14); near('p9 arc', arc_deg('p9', '50°'), 50)
# G10
bd = 12 * sin(D(30)); check('G10 BD', bd, 6); others_differ('G10', G[9], sqrt(bd**2 + 8**2))
check('G10 D is AD', tex(G[9]['options'][3]), 12 * cos(D(30))); check('G10 B is BD', tex(G[9]['options'][1]), bd); check('G10 A', tex(G[9]['options'][0]), sqrt(64 - 36))
f = B.FIGS['p10']; pts = {p['t']: p['p'] for p in f['pts']}
near('p10 AB', dist(pts['A'], pts['B']), 12); near('p10 DC', dist(pts['D'], pts['C']), 8); near('p10 BC', dist(pts['B'], pts['C']), 10)
near('p10 angle A', angle(pts['A'], pts['D'], pts['B']), 30); near('p10 BD perpendicular', angle(pts['D'], pts['C'], pts['B']), 90)
near('p10 D on AC', angle(pts['D'], pts['A'], pts['C']), 180); near('p10 label 12', side_len('p10', '12'), 12); near('p10 label 8', side_len('p10', '8'), 8)
ok('four practice figures', sum(1 for q in G if q.get('fig')) == 4)

# ═════════ Tab 5: challenge ═════════
C = B.CHALLENGE
# C1
d = 120 / tan(D(18)); others_differ('C1', C[0], d); about('C1', d, '369', 0, C[0]['sol']); about('C1 mistake', 120 * tan(D(18)), '39', 0, C[0]['trap'])
f = B.FIGS['c1']; near('c1 depression', arc_deg('c1', '18°'), 18)
bt = [g for g in f['sides'] if g['t'] == '120 ft'][0]; bs = [g for g in f['sides'] if g['t'] == 'd'][0]
near('c1 scale', dist(bs['a'], bs['b']) / dist(bt['a'], bt['b']), float(d) / 120, 1e-3)
# C2
expr = (1 - cos(X)**2) / (sin(X) * cos(X)); check('C2', trigsimp(expr - tan(X)), 0)
cands = [sin(X), cos(X), tan(X), 1 / tan(X)]
ok('C2 choices', C[1]['options'] == [r'$\sin x$', r'$\cos x$', r'$\tan x$', r'$\dfrac{1}{\tan x}$'])
for i, cnd in enumerate(cands):
    same = all(abs(float((expr - cnd).subs(X, v))) < 1e-9 for v in (0.4, 1.1, 2.3))
    ok('C2 choice %s' % 'ABCD'[i], same == (i == C[1]['correct']))
check('C2 test value', expr.subs(X, D(30)), tan(D(30))); check('C2 test value', R(1, 4) / (sqrt(3) / 4), 1 / sqrt(3))
# C3
sol = sorted(deg(v) for v in solveset(sin(X) + sqrt(3) / 2, X, Interval.Ropen(0, 2 * pi)))
ok('C3', sol == [240, 300] and C[2]['options'][C[2]['correct']] == r'$240^\circ$ and $300^\circ$')
check('C3 D', sin(D(210)), -R(1, 2)); check('C3 D', sin(D(330)), -R(1, 2)); check('C3 A', sin(D(60)), sqrt(3) / 2); check('C3 A', sin(D(120)), sqrt(3) / 2)
check('C3 C', sin(D(120)), sqrt(3) / 2); check('C3 angles', 180 + 60, 240); check('C3 angles', 360 - 60, 300)
# C4
ok('C4 key', C[3]['options'][C[3]['correct']] == r'$y = 3\sin(3x) + 2$')
check('C4 midline', R(5 + (-1), 2), 2); check('C4 amplitude', R(5 - (-1), 2), 3); check('C4 b', 2 * pi / (2 * pi / 3), 3)
forms = [(2, 3, 3), (3, 3, 2), (3, 2 * pi / 3, 2), (5, 3, -1)]            # (a, b, d) of the four choices
for i, (aa, bb, dd) in enumerate(forms):
    fits = (dd + aa == 5) and (dd - aa == -1) and simplify(2 * pi / bb - 2 * pi / 3) == 0
    ok('C4 choice %s' % 'ABCD'[i], fits == (i == C[3]['correct']))
f = B.FIGS['c4']; c = f['curves'][0]
ok('c4 curve', (c['trig'], c['A'], c['B'], c['D']) == ('sin', 3, 3, 2) and c['x0'] == 0 and abs(c['x1'] - 2 * math.pi) < 1e-3)
ok('c4 window', f['ymax'] > 5 and f['ymin'] < -1 and f['xmax'] > 2 * math.pi)
ok('c4 y ticks', sorted(t_['y'] for t_ in f['ticks'] if 'y' in t_) == [-1, 2, 5])
ok('c4 x ticks', all(abs(t_['x'] - k_ * 2 * math.pi / 3) < 1e-3 for t_, k_ in zip([t_ for t_ in f['ticks'] if 'x' in t_], (1, 2, 3))))
ok('c4 dashed lines', sorted(g['y1'] for g in f['segs']) == [-1, 5])
# C5
ac = 8 * sin(D(60)) / sin(D(45)); others_differ('C5', C[4], ac); check('C5', ac, 4 * sqrt(6)); check('C5', 8 * sqrt(3) / sqrt(2), 4 * sqrt(6))
check('C5 A', tex(C[4]['options'][0]), 8 * sin(D(45)) / sin(D(60))); check('C5 B', tex(C[4]['options'][1]), 8 * sin(D(60))); ok('C5 size', ac > 8)
f = B.FIGS['c5']; pts = {p['t']: p['p'] for p in f['pts']}
near('c5 angle A', angle(pts['A'], pts['B'], pts['C']), 45); near('c5 angle B', angle(pts['B'], pts['A'], pts['C']), 60)
near('c5 BC', dist(pts['B'], pts['C']), 8); near('c5 AC', dist(pts['A'], pts['C']), float(ac)); near('c5 label 8', side_len('c5', '8'), 8)
near('c5 arc 45', arc_deg('c5', '45°'), 45); near('c5 arc 60', arc_deg('c5', '60°'), 60)
# C6
check('C6', simplify(sin(atan(a / b)) - a / sqrt(a**2 + b**2)), 0); check('C6 B', simplify(cos(atan(a / b)) - b / sqrt(a**2 + b**2)), 0)
ok('C6 key', C[5]['options'][C[5]['correct']] == r'$\dfrac{a}{\sqrt{a^2 + b^2}}$'); check('C6 numbers', sin(atan(R(3, 4))), R(3, 5))

# ═════════ Tab 6: exit ticket ═════════
E = B.EXIT
check('E1 triple', 6**2 + 8**2, 10**2); others_differ('E1', E[0], R(6, 10)); check('E1 C is sin X', tex(E[0]['opts'][2]), R(8, 10))
others_differ('E2', E[1], 30 / sin(D(55))); ok('E2 size', 30 / sin(D(55)) > 30)
t = D(300); ok('E3', sin(t) < 0 and cos(t) > 0 and E[2]['opts'][E[2]['correct']] == 'Quadrant IV')

# ═════════ every figure: printed angle labels match the drawing, and every figure is used ═════════
for name, f in B.FIGS.items():
    for g in f.get('arcs', []):
        t_ = g.get('t', '')
        if t_.endswith('°'): near('%s arc %s' % (name, t_), angle(g['at'], g['a'], g['b']), int(t_[:-1]))
    for g in f.get('rights', []): near('%s right angle' % name, angle(g['at'], g['a'], g['b']), 90)
used = set(re.findall(r'data-fig="(\w+)"', RU)) | {s.get('fig') for s in S_} | {it.get('fig') for it in F} | {q.get('fig') for q in G + C}
used.discard(None)
ok('every figure is used and every reference exists', used == set(B.FIGS))

keys = lambda qs: ''.join('ABCD'[q['correct']] for q in qs)
print('answer keys: practice %s, challenge %s, exit %s' % (keys(G), keys(C), keys(E)))
print(n, 'checks passed')
