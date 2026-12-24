#!/usr/bin/env python3
"""Checks ACT Math: Trigonometry (needs sympy).

Usage:
    python3 verify_act_trigonometry.py        (add -v to list every equality that was recomputed)

It imports build_act_trigonometry.py (keep the two files together) and checks:
  Part 1 (since 2026-12-11): each answer worked out again from the question's own numbers, then compared with the answer
     key, the accepted typed answers, the rounded numbers printed in the text and the coordinates behind every figure.
  Part 2 (added 2026-12-22), reading the page text itself:
  2. every equality printed on the sheet (rules, worked steps, explanations, solutions, common mistakes), with sine,
     cosine and tangent of degree measures: sides with numbers only must agree, a line with an unknown side or angle must
     hold at the value found here, and every named side or angle (AB, sin A) must match a value worked out here;
  3. every chain with a rounded value (40 sin 49 degrees ~ 40(0.75) = 30): neighbouring numbers agree to rounding;
  4. every number printed in a sentence of working is a given, a number in a verified line, or a number listed with
     what it stands for (rounded values are worked out here);
  5. every number and expression in a question appears again in its solution (a few givens are listed).
A mistake shown on purpose (in a trap note) is listed, and the check confirms it is still wrong.
Exit status is 1 if any check fails.
"""
import math, re, sys
from sympy import (symbols, sin, cos, tan, sec, atan, sqrt, pi, Rational as R, simplify, sympify, N, rad, deg,
                   solveset, Interval, S, Abs, trigsimp, nsimplify, solve, Eq)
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
check('R1 complements', simplify(sin(x) - cos(pi / 2 - x)), 0); check('R1 complements', simplify(cos(x) - sin(pi / 2 - x)), 0)
check('R1D', sin(D(32)), cos(D(58))); check('R1D', 32 + 58, 90); check('R1D', cos(D(23)), sin(D(67))); check('R1D', 90 - 23, 67)
ok('R1D text', r'$\sin 32^\circ = \cos 58^\circ$' in RU and r'$\cos 23^\circ = \sin k^\circ$' in RU and r'$k = 90 - 23 = 67$' in RU)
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
ok('24 skill practice items in 6 sections', len(F) == 24 and [len(s['items']) for s in B.FLUENCY] == [4] * 6)
t1 = atan(R(33, 56)); t2 = atan(R(10, 24)); X_ = symbols('X_')
want = [sin(t1), tan(t1), cos(t2), sin(pi / 2 - t2),
        40 * R(75, 100), 80 * R(47, 100), 25 * R(16, 10), 28 / R(80, 100),
        tan(sympify('acos(48/73)', rational=True)), 1 - R(19, 100), 1 / R(1, 4), 5,
        sin(D(120)), deg(7 * pi / 6), tan(D(135)), sin(11 * pi / 6),
        Abs(-6), pi / (2 * pi / 8), -7 + 3, sqrt(25 + 256 - 2 * 5 * 16 * cos(D(120))),
        90 - 26, 90 - 71, R(36, 100), solve(Eq((X_ + 14) + X_, 90), X_)[0]]
ok('one expected value for each skill practice item', len(want) == len(F))
for i, (it, w) in enumerate(zip(F, want)):
    if it.get('mc'):
        distinct('F%d' % (i + 1), it); others_differ('F%d' % (i + 1), it, w)
    else:
        accepted('F%d' % (i + 1), it, w)
check('F1 triple', 33**2 + 56**2, 65**2); check('F3 hypotenuse', sqrt(10**2 + 24**2), 26); check('F9', sqrt(73**2 - 48**2), 55); check('F9', 73**2 - 48**2, 3025)
check('F20', 25 + 256 + 80, 361); check('F20', sqrt(361), 19); check('F18', 2 * pi / 8, pi / 4)
about('F5 given value', sin(D(49)), '0.75', 2, F[4]['q']); about('F6 given value', cos(D(62)), '0.47', 2, F[5]['q'])
about('F7 given value', tan(D(58)), '1.6', 1, F[6]['q']); about('F8 given value', cos(D(37)), '0.80', 2, F[7]['q'])
# F21 to F24: the sine of an angle is the cosine of its complement
check('F21', sin(D(26)), cos(D(64))); check('F22', cos(D(71)), sin(D(19))); check('F24', sin(D(38 + 14)), cos(D(38))); check('F24', 2 * 38, 76)
ok('F21 and F22 name the angles they use', r'\sin 26^\circ = \cos x^\circ' in F[20]['q'] and r'\cos 71^\circ = \sin x^\circ' in F[21]['q'])
ok('F23 and F24 name what they use', r'\sin A = 0.36' in F[22]['q'] and r'\sin(x + 14)^\circ = \cos x^\circ' in F[23]['q'])
ok('F24 angles are acute', 0 < 38 < 90 and 0 < 38 + 14 < 90)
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
ok('all multiple choice', all(q['type'] == 'mc' for q in G + B.CHALLENGE) and len(G) == 11 and len(B.CHALLENGE) == 6 and len(B.EXIT) == 3)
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
# G11
x11 = solve(Eq((3 * X_ - 2) + (2 * X_ + 17), 90), X_)[0]; others_differ('G11', G[10], x11); check('G11', x11, 15)
ok('G11 stem', r'\sin(3x - 2)^\circ = \cos(2x + 17)^\circ' in G[10]['stem'] and r'$(3x - 2)^\circ$ and $(2x + 17)^\circ$' in G[10]['stem'])
check('G11 angles', 3 * x11 - 2, 43); check('G11 angles', 2 * x11 + 17, 47); check('G11 complements', sin(D(43)), cos(D(47))); ok('G11 acute', 0 < 43 < 90 and 0 < 47 < 90)
check('G11 C sets the angles equal', solve(Eq(3 * X_ - 2, 2 * X_ + 17), X_)[0], tex(G[10]['options'][2]))
check('G11 D adds to 180', solve(Eq((3 * X_ - 2) + (2 * X_ + 17), 180), X_)[0], tex(G[10]['options'][3]))
check('G11 B leaves out the constants', solve(Eq(3 * X_ + 2 * X_, 90), X_)[0], tex(G[10]['options'][1]))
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

# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════
# Part 2 (added 2026-12-22): every equality printed on the page, read from the page text itself. The checks above
# recompute the answers; the ones below read every worked step, explanation and solution, so that a wrong number in
# a line of working is caught even where the answer key is right.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════
import os, random, re
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize
if not hasattr(B, 'FORMULA'):
    B.FORMULA = r'(?<![\\$])\$((?:\\.|[^$\\])+)\$'
LETTER_NAMES = 'xyabcdhk'
NAME_SIDES = [r'[A-Z]{1,2}', r'\\(sin|cos|tan|sec|csc|cot)\s*[A-Z]', r'QR\^2']
NOTATION = []
EXTRA_LOCALS = dict(atan=sp.atan, sin=sp.sin, cos=sp.cos, tan=sp.tan, sec=sp.sec, csc=sp.csc, cot=sp.cot, theta=sp.Symbol('theta'))
PRE = [(r'\\tan\^\{-1\}', ' atan '), (r'(\d+(?:\.\d+)?)\s*\^\\circ', r' (\1*pi/180) '), (r'\\theta\s*\^\\circ', r' (theta*pi/180) '),
       (r'\b([xk])\s*\^\\circ', r' (\1*pi/180) '), (r'\(([^()$]*)\)\s*\^\\circ', r' ((\1)*pi/180) '),      # x degrees, (90 - x) degrees
       (r'\^\\circ', ' '),
       (r'\\(sin|cos|tan|sec|csc|cot)\b', r' \1 '), (r'\\theta', ' theta ')]
SHOWN_WRONG = ['step 4 trap: \\sin 60^\\circ = \\dfrac{1}{2}', 'step 7 trap: \\cos 120^\\circ = \\dfrac{1}{2}']   # mistakes the trap notes print on purpose

FAIL = []
N = [0]


def ok(label, cond, extra=''):
    N[0] += 1
    if not cond:
        FAIL.append(label)
        if label not in SHOWN_WRONG: print('FAIL', label, extra)


# ───────────────────────── TeX to sympy ─────────────────────────
TR = standard_transformations + (implicit_multiplication_application, rationalize)
LETTERS = {c: sp.Symbol(c, positive=True) for c in LETTER_NAMES}
LETTERS.update(EXTRA_LOCALS)
R = sp.Rational
F = Fraction


def LOG(arg, base=10):
    return sp.log(arg) / sp.log(base)


def balanced(t, k, open_='{', close='}'):
    """t[k] is an opening bracket; returns the index just past its partner."""
    assert t[k] == open_, (t, k)
    depth, j = 1, k + 1
    while depth:
        depth += {open_: 1, close: -1}.get(t[j], 0)
        j += 1
    return j


class Skip(Exception):
    pass


_OBJ = {}                                                     # formulas already read, so that a formula read many times is parsed once


def to_obj(tex, env=None):
    """One side of a formula as a sympy expression."""
    if env:
        return read_obj(tex, env)
    if tex not in _OBJ:
        try:
            _OBJ[tex] = (True, read_obj(tex))
        except Skip as e_:
            _OBJ[tex] = (False, e_.args)
    good_, v_ = _OBJ[tex]
    if not good_:
        raise Skip(*v_)
    return v_


def read_obj(tex, env=None):
    t = tex.replace('{,}', '').replace(r'\$', '').replace('&nbsp;', ' ').replace(r'\ ', ' ').replace(r'\,', ' ')
    t = t.replace(r'\left', '').replace(r'\right', '').replace(r'\cdot', '*').replace(r'\times', '*').replace(r'\div', '/')
    t = t.replace(r'\tfrac', r'\dfrac').replace(r'\frac', r'\dfrac').replace(r'\pi', ' (pi) ')
    t = t.replace('{}_nP_r', ' (factorial(n)/factorial(n - r)) ').replace('{}_nC_r', ' (factorial(n)/(factorial(r)*factorial(n - r))) ')
    t = re.sub(r'(\d+(?:\.\d+)?)\s*\\%', r'((\1)/100)', t)                      # 25\% is 25/100
    for pat, rep in PRE:
        t = re.sub(pat, rep, t)
    for bad in (r'\pm', r'\ldots', r'\cdots', r'\text', r'\approx', r'\neq', r'\leq', r'\geq', r'\%', r'\{', r'\}', '<', '>'):
        if bad in t:
            raise Skip(bad)
    for word in NOTATION:                                                   # P(A), f(x) and so on: notation, not a product
        if re.search(word, t):
            raise Skip('notation')
    # roots with an index, then square roots, then fractions (an inner command is converted on a later pass)
    while r'\sqrt[' in t:
        k = t.index(r'\sqrt[')
        e = t.index(']', k)
        j = balanced(t, e + 1)
        t = t[:k] + ' root((%s),(%s)) ' % (t[e + 2:j - 1], t[k + 6:e]) + t[j:]
    while r'\sqrt{' in t:
        k = t.index(r'\sqrt{')
        j = balanced(t, k + 5)
        t = t[:k] + ' sqrt(%s) ' % t[k + 6:j - 1] + t[j:]
    while r'\dfrac{' in t:
        k = t.index(r'\dfrac{')
        j = balanced(t, k + 6)
        e = balanced(t, j)
        t = t[:k] + '((%s)/(%s))' % (t[k + 7:j - 1], t[j + 1:e - 1]) + t[e:]
    t = re.sub(r'\|([^|]*)\|', r' Abs(\1) ', t)
    t = t.replace('[', '(').replace(']', ')')
    # exponents
    while True:
        m = re.search(r'\^\{', t)
        if not m:
            break
        j = balanced(t, m.end() - 1)
        t = t[:m.start()] + '**(%s)' % t[m.end():j - 1] + t[j:]
    t = re.sub(r'\^(\w)', r'**\1', t)
    # logarithms, the rightmost first, so that a logarithm inside a logarithm is converted before the outside one
    while True:
        ms = list(re.finditer(r'\\(log|ln)(?:_\{([^{}]*)\}|_(\w))?\s*', t))
        if not ms:
            break
        m = ms[-1]
        base = m.group(2) or m.group(3) or ('E' if m.group(1) == 'ln' else '10')
        k = m.end()
        if k < len(t) and t[k] == '(':
            j = balanced(t, k, '(', ')')
        else:
            a = re.match(r'[0-9.]+|[a-zA-Z]', t[k:])
            if not a:
                raise Skip('logarithm without an argument: ' + t)
            j = k + a.end()
        if t[j:j + 3] == '**(':
            j = balanced(t, j + 2, '(', ')')
        elif t[j:j + 2] == '**':
            j += 2 + re.match(r'\w+', t[j + 2:]).end()
        before = t[:m.start()].rstrip()
        times = '*' if before and (before[-1].isalnum() or before[-1] == ')') else ''
        t = t[:m.start()] + ' %sLOG((%s),(%s)) ' % (times, t[k:j], base) + t[j:]
    # a number or a letter written against a root is a product
    t = re.sub(r'([0-9a-zA-Z)])\s*(sqrt|root)\(', r'\1*\2(', t)
    if '\\' in t or '{' in t or '_' in t:
        raise Skip('unparsed: ' + t)
    local = dict(LETTERS)
    local.update(sqrt=sp.sqrt, root=lambda a, n: sp.root(a, n), LOG=LOG, pi=sp.pi, factorial=sp.factorial, Abs=sp.Abs)
    local.update(env or {})
    t = re.sub(r'\s+', ' ', t).strip()
    if not t:
        raise Skip('empty')
    names = set(re.findall(r'[A-Za-z]+', t)) - set(local)
    if names:
        raise Skip('letters that are not declared: ' + ' '.join(sorted(names)))
    try:
        got = parse_expr(t, local_dict=local, transformations=TR, evaluate=True)
        return sp.Tuple(*got) if isinstance(got, tuple) else got          # a point such as (2, 3) is a pair of values
    except Skip:
        raise
    except Exception as e:                                    # words inside a formula, and so on
        raise Skip('%s: %s' % (type(e).__name__, t))


def free(o):
    return o.free_symbols if hasattr(o, 'free_symbols') else set()


def same(a, b):
    """Equal as numbers; with letters, equal at several sample values (every letter gets a value above 1).
    Two points are equal when their coordinates are equal, and a point is never equal to a number."""
    a, b = sp.sympify(a), sp.sympify(b)
    if isinstance(a, sp.Tuple) or isinstance(b, sp.Tuple):
        return isinstance(a, sp.Tuple) and isinstance(b, sp.Tuple) and len(a) == len(b) and all(same(x_, y_) for x_, y_ in zip(a, b))
    d = a - b
    fs = sorted(d.free_symbols, key=str)
    if not fs:
        if d.is_Rational:
            return d == 0
        try:
            return bool(abs(sp.N(d, 60)) < sp.Float('1e-45'))
        except Exception:
            pass
        try:
            return sp.simplify(d) == 0
        except Exception:
            return False
    rnd = random.Random(7)
    good = 0
    for _ in range(40):
        pick = {s: R(rnd.randint(15, 97), rnd.randint(7, 13)) for s in fs}
        v_ = sp.N(d.subs(pick), 50)
        if v_.has(sp.nan, sp.zoo, sp.oo, -sp.oo):               # a sample value that makes a denominator zero: draw another
            continue
        if not abs(v_) < sp.Float('1e-30'):
            return False
        good += 1
        if good == 6:
            return True
    return False


def formulas(s):
    return re.findall(B.FORMULA, s)


def split_top(tex, sep='='):
    """Split on = outside braces."""
    out, depth, cur = [], 0, ''
    for ch in tex:
        if ch == '{': depth += 1
        if ch == '}': depth -= 1
        if ch == sep and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return out


def is_name(side):
    """A side that names a quantity and does not compute it: P(blue), E, the area A."""
    return any(re.fullmatch(p, side.strip()) for p in NAME_SIDES)


CHECKED, EQUATIONS, SKIPPED, PROMPTS, NAMED = [], [], [], [], []


def joined(s):
    """A long chain is printed as two or three formulas so that a phone can wrap it: "$A$ $= B$ ${} - C$" is read as "A = B - C"."""
    s = re.sub(r'\$(?:\s|<br>|<span class="nw">)*\$(?=\s*=)', ' ', s)
    return re.sub(r'\$(?:\s|<br>|<span class="nw">)*\$\{\}(?=\s*[-+] )', '', s)


def check_formulas(label, s):
    """Every formula in s that is a chain of equalities: all sides must be equal. A side with letters is checked as an
    identity; if it is not an identity it is an equation, which the reported values below must satisfy. A side that only
    names a quantity, such as P(blue), is set aside, and the value it is given goes on the NAMED list, where every entry
    must match a value that this script recomputes on its own."""
    s = joined(s)
    for f in formulas(s):
        if '=' not in f:
            continue
        sides = split_top(f)
        if len(sides) >= 2 and not sides[-1].strip() and all(x_.strip() for x_ in sides[:-1]):
            PROMPTS.append((label, f))                               # a question that ends "... =" and waits for the answer
            continue
        if len(sides) < 2 or any(not x_.strip() for x_ in sides):
            SKIPPED.append((label, f))
            continue
        names = [x_.strip() for x_ in sides if is_name(x_)]
        try:
            objs = [to_obj(x_) for x_ in sides if not is_name(x_)]
        except Skip:
            SKIPPED.append((label, f))
            continue
        if names:
            if not objs:
                SKIPPED.append((label, f))
                continue
            NAMED.append((label, names[0], objs[0], f))
            if len(objs) == 1:
                continue
        if any(free(o) for o in objs):
            if all(same(objs[k], objs[k + 1]) for k in range(len(objs) - 1)):
                CHECKED.append((label, f)); ok('%s: identity %s' % (label, f), True)
            else:
                EQUATIONS.append((label, f))
                nums = [o for o in objs if not free(o)]              # the sides without letters must still agree
                if len(nums) >= 2:
                    CHECKED.append((label, f + '   (sides without letters)'))
                    ok('%s: %s (sides without letters)' % (label, f), all(same(nums[k], nums[k + 1]) for k in range(len(nums) - 1)), [str(o) for o in nums])
            continue
        good = all(same(objs[k], objs[k + 1]) for k in range(len(objs) - 1))
        CHECKED.append((label, f))
        ok('%s: %s' % (label, f), good, [str(o) for o in objs])


def has(label, s, *needles):
    s = re.sub(r'</?span[^>]*>', '', s)
    for n in needles:
        ok('%s: prints %s' % (label, n), n in s, n)


def approx(label, value, shown, places, s):
    """The rounded value is right, and it is printed."""
    ok('%s: %s rounds to %s' % (label, sp.N(value, 8), shown), round(float(value), places) == float(shown), float(value))
    ok('%s: prints %s' % (label, shown), re.search(r'(?<![\d.])%s(?![\d])' % re.escape(shown), s) is not None)


# ───────────────────────── a Python copy of the sheet's grader ─────────────────────────
def normalize_ans(s):
    s = re.sub(r'\s+', '', (s or '').strip())
    s = re.sub(r'^\+', '', s)
    s = re.sub(r'^\$', '', s).replace(',', '')
    for k, v in {'½': '1/2', '⅓': '1/3', '⅔': '2/3', '¼': '1/4', '¾': '3/4', '⅕': '1/5', '−': '-', '–': '-'}.items():
        s = s.replace(k, v)
    return s


def parse_val(s):
    s = normalize_ans(s)
    if s == '':
        return None
    m = re.match(r'^(-?\d+(?:\.\d+)?|-?\.\d+)/(-?\d+(?:\.\d+)?|-?\.\d+)$', s)
    if m:
        d = float(m.group(2))
        return None if d == 0 else float(m.group(1)) / d
    if not re.match(r'^-?(\d+(\.\d*)?|\.\d+)$', s):
        return None
    return float(s)


def answer_matches(raw, accept):
    val = normalize_ans(raw)
    if val in accept:
        return True
    num = parse_val(raw)
    if num is None:
        return False
    for a in accept:
        target = parse_val(a)
        if target is None:
            continue
        if abs(num - target) < 1e-9:
            return True
        if abs(num - target) < 0.0011 and '.' in val:
            return True
    return False


def form_value(a):
    """The number a listed form stands for: a percent form such as 25% is 0.25."""
    if a.endswith('%'):
        v = parse_val(a[:-1])
        return None if v is None else v / 100
    return parse_val(a)


def typed(label, accept, value, good_forms=(), bad_forms=()):
    """The typed answer equals the recomputed value, the listed ways of typing it are accepted, and near misses are not."""
    got = parse_val(accept[0])
    ok('%s: key %s is the recomputed value' % (label, accept[0]), got is not None and abs(got - float(value)) < 1e-9, (got, value))
    for a in accept[1:]:
        v = form_value(a)
        ok('%s: listed form %s is within rounding of the value' % (label, a), v is not None and abs(v - float(value)) < 0.006, (v, value))
    for g in list(accept) + list(good_forms):
        ok('%s: accepts "%s"' % (label, g), answer_matches(g, accept))
    for b in bad_forms:
        ok('%s: does not accept "%s"' % (label, b), not answer_matches(b, accept))


def mc(label, options, correct, value, n=4, others=None):
    """Four different choices; the keyed one equals the recomputed value and no other choice does. `others` maps a
    choice letter to the value that the sheet says that choice comes from."""
    ok('%s: %d choices' % (label, n), len(options) == n, len(options))
    objs = []
    for o in options:
        f = formulas(o)
        try:
            objs.append(to_obj(f[0]) if len(f) == 1 and o.strip() == '$' + f[0] + '$' else o)
        except Skip:
            objs.append(o)
    for a in range(len(objs)):
        for b in range(a + 1, len(objs)):
            both = not isinstance(objs[a], str) and not isinstance(objs[b], str)
            ok('%s: choices %s and %s differ' % (label, 'ABCD'[a], 'ABCD'[b]), (not same(objs[a], objs[b])) if both else str(objs[a]) != str(objs[b]))
    if value is not None:
        ok('%s: keyed choice %s equals the recomputed answer' % (label, 'ABCD'[correct]),
           not isinstance(objs[correct], str) and same(objs[correct], value), (objs[correct], value))
        for k, o in enumerate(objs):
            if k != correct and not isinstance(o, str):
                ok('%s: choice %s is not the answer' % (label, 'ABCD'[k]), not same(o, value))
    for letter, v in (others or {}).items():
        k = 'ABCD'.index(letter)
        ok('%s: choice %s is the value the sheet describes for it' % (label, letter), k != correct and not isinstance(objs[k], str) and same(objs[k], v), (objs[k], v))
    return objs


def stem_tex(s, k=-1):
    """The k-th formula of a question."""
    return formulas(re.sub(r'</?span[^>]*>', '', s))[k]


def nums(s):
    """The numbers printed in a piece of text, in order (formulas that are plain numbers)."""
    out = []
    for f in formulas(re.sub(r'</?span[^>]*>', '', s)):
        g = f.replace('{,}', '').replace(r'\$', '')
        if re.fullmatch(r'-?\d+(\.\d+)?', g):
            out.append(F(g))
    return out


# ───────────────────────── 1. every equality printed on the sheet ─────────────────────────
RU = B.RULES
S, FL, G, C, E = B.STEPS, B.FLUENCY, B.GAUNTLET, B.CHALLENGE, B.EXIT
FG = B.FIGS
N_RULES = len(re.findall(r'<div class="ref-rule(?: ess)?">', RU))


def rule_text(n):
    a = RU.index('Rule %d</span>' % n)
    b = RU.index('Rule %d</span>' % (n + 1)) if n < N_RULES else RU.index('Common mistakes and what to check')
    return RU[a:b]


def example(n, tag):
    """The text of one example on the rules page, up to the next example."""
    t = rule_text(n)
    a = t.index('Example %s</span>' % tag)
    b = t.find('<span class="exlab">', a)
    return t[a:b if b != -1 else len(t)]


def mistake_text(k):
    a = RU.index('Common mistake %d</span>' % k)
    b = RU.find('Common mistake %d</span>' % (k + 1))
    return RU[a:b if b != -1 else len(RU)]


def rule_segments():
    """The rules page cut into labeled pieces: the intro, each rule's lead and formula box, each example, each common mistake."""
    out = [('rules intro', RU[:RU.index('Rule 1</span>')])]
    for n in range(1, N_RULES + 1):
        t = rule_text(n)
        cuts = [m_.start() for m_ in re.finditer(r'<span class="exlab">Example (\w)</span>', t)]
        tags = re.findall(r'<span class="exlab">Example (\w)</span>', t)
        out.append(('rule %d' % n, t[:cuts[0]] if cuts else t))
        for k, c in enumerate(cuts):
            out.append(('rule %d ex %s' % (n, tags[k]), t[c:cuts[k + 1] if k + 1 < len(cuts) else len(t)]))
    k = 1
    while 'Common mistake %d</span>' % k in RU:
        out.append(('mistake %d' % k, mistake_text(k))); k += 1
    return out


SEC = 'ABCDEFG'
for label, text_ in rule_segments():
    check_formulas(label, text_)
for k, s in enumerate(S, 1):
    for key in ('rule', 'say', 'prob', 'sol', 'trap'):
        check_formulas('step %d %s' % (k, key), s[key])
    check_formulas('step %d quick check' % k, s['micro']['q'] + ' ' + s['micro']['exp'])
for si, sec in enumerate(FL):
    for ii, it in enumerate(sec['items']):
        check_formulas('skill %s%d' % (SEC[si], ii + 1), it['q'] + ' ' + it['exp'])
for name, qs in (('practice', G), ('challenge', C)):
    for k, q in enumerate(qs, 1):
        check_formulas('%s %d' % (name, k), q['stem'] + ' ' + q['sol'])
        check_formulas('%s %d trap' % (name, k), q['trap'])
for k, q in enumerate(E, 1):
    check_formulas('exit %d' % k, q['q'] + ' ' + q['exp'])


def settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES):
    """Equations must hold for the values the sheet reports (KNOWN). Whatever is still not computed must be exactly the
    listed patterns, definitions and mistakes shown on purpose. Every named value must equal the recomputed one."""
    left = []
    for label, f in EQUATIONS:
        verdict = None
        for env in KNOWN.get(label, []):
            try:
                objs = [to_obj(s_, env) for s_ in split_top(f) if not is_name(s_)]
            except Skip:
                continue
            if all(same(objs[k], objs[k + 1]) for k in range(len(objs) - 1)):
                verdict = True
                break
        if verdict:
            CHECKED.append((label, f + '   (with the reported values)'))
            ok('%s: %s holds for the reported values' % (label, f), True)
        else:
            left.append((label, f))
    extra = [x_ for x_ in left if x_ not in EXPECTED_LEFT]
    gone = [x_ for x_ in EXPECTED_LEFT if x_ not in left]
    ok('every line of algebra is computed, apart from the %d listed patterns, definitions and mistakes shown on purpose' % len(EXPECTED_LEFT),
       sorted(left) == sorted(EXPECTED_LEFT), {'not computed and not listed': extra, 'listed but no longer on the page': gone})
    extra = [x_ for x_ in SKIPPED if x_ not in EXPECTED_SKIPPED]
    gone = [x_ for x_ in EXPECTED_SKIPPED if x_ not in SKIPPED]
    ok('every formula with an equals sign is read by this script, apart from the %d listed formulas written in words or symbols' % len(EXPECTED_SKIPPED),
       sorted(SKIPPED) == sorted(EXPECTED_SKIPPED), {'not read and not listed': extra, 'listed but no longer on the page': gone})
    # named values: P(blue) = 4/12 and the like, each against its own recomputation, in the order they are printed
    seen = {}
    for label, name, obj, f in NAMED:
        key = (label, name)
        k = seen.get(key, 0); seen[key] = k + 1
        want = NAMED_VALUES.get(key)
        if want is None or k >= len(want):
            ok('%s: %s = %s has a recomputed value to compare with' % (label, name, obj), False, f)
            continue
        ok('%s: %s is %s' % (label, name, want[k]), same(obj, want[k]), (str(obj), str(want[k])))
    for key, want in NAMED_VALUES.items():
        ok('%s: %s is still on the page %d time(s)' % (key[0], key[1], len(want)), seen.get(key, 0) == len(want), seen.get(key, 0))
    return left


# ───────────────────────── geometry-style figures: where the renderer puts things ─────────────────────────
def geo_frame(f):
    w, h, pad, bx = f.get('w', 300), f.get('h', 200), f.get('pad', 22), f['box']
    note_h = 22 if f.get('note') else 0
    sc = min((w - 2 * pad) / (bx[2] - bx[0]), (h - note_h - 2 * pad) / (bx[3] - bx[1]))
    ox = (w - sc * (bx[2] - bx[0])) / 2; oy = (h - note_h - sc * (bx[3] - bx[1])) / 2
    return (lambda x: ox + (x - bx[0]) * sc), (lambda y: h - note_h - oy - (y - bx[1]) * sc), sc


def text_size(t, cls):
    t = re.sub(r'<[^>]+>', '', t)                             # a label may set its letter in italics with a tspan
    if cls == 'note':
        return 6.3 * len(t), 12
    if cls == 'up':
        return 6.4 * len(t), 13
    return 7.4 * len(t), 15


def geo_text_boxes(f):
    """Pixel boxes (name, x0, y0, x1, y1) of the text in a geometry-style figure: free texts, side labels, point letters, angle labels."""
    X, Y, sc = geo_frame(f)
    out = []

    def add(name, x, y, t, cls, anc='middle'):
        k = cls or ('g it' if re.search(r'[A-Za-zℓ]', t) else 'g')
        wd, ht = text_size(t, k)
        x0 = x - wd / 2 if anc == 'middle' else (x if anc == 'start' else x - wd)
        out.append((name, x0, y + 5 - ht * 0.8, x0 + wd, y + 5 + ht * 0.2))

    def unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        return dx / L, dy / L
    for t_ in f.get('texts', []):
        add('text ' + t_['t'], X(t_['at'][0]) + t_.get('dx', 0), Y(t_['at'][1]) + t_.get('dy', 0), t_['t'], t_.get('cls'), t_.get('anc', 'middle'))
    for l_ in f.get('sides', []):
        u = unit(l_['a'], l_['b']); off = l_.get('off', 13); fr = l_.get('f', 0.5)
        add('side ' + l_['t'], X(l_['a'][0] + (l_['b'][0] - l_['a'][0]) * fr) - u[1] * off + l_.get('dx', 0),
            Y(l_['a'][1] + (l_['b'][1] - l_['a'][1]) * fr) - u[0] * off + l_.get('dy', 0), l_['t'], l_.get('cls'))
    for p_ in f.get('pts', []):
        u = unit(p_['away'], p_['p']) if p_.get('away') else (math.cos(math.radians(p_.get('dir', 0))), math.sin(math.radians(p_.get('dir', 0))))
        d = p_.get('d', 13)
        add('point ' + p_['t'], X(p_['p'][0]) + u[0] * d + p_.get('dx', 0), Y(p_['p'][1]) - u[1] * d + p_.get('dy', 0), p_['t'], p_.get('cls'))
    for c_ in f.get('arcs', []):
        if not c_.get('t'):
            continue
        a1 = math.atan2(c_['a'][1] - c_['at'][1], c_['a'][0] - c_['at'][0]); a2 = math.atan2(c_['b'][1] - c_['at'][1], c_['b'][0] - c_['at'][0])
        d = a2 - a1
        while d > math.pi: d -= 2 * math.pi
        while d <= -math.pi: d += 2 * math.pi
        r = c_.get('r', 15); lr = c_.get('lr', r + 14); am = a1 + d / 2
        add('angle ' + c_['t'], X(c_['at'][0]) + lr * math.cos(am) + c_.get('dx', 0), Y(c_['at'][1]) - lr * math.sin(am) + c_.get('dy', 0), c_['t'], c_.get('cls'))
    return out


def geo_points(f):
    """Every drawn coordinate of a geometry-style figure."""
    pts = []
    for pl in f.get('polys', []): pts += pl['pts']
    for g in f.get('segs', []): pts += [g['a'], g['b']]
    for c_ in f.get('circles', []): pts += [[c_['c'][0] - c_['r'], c_['c'][1]], [c_['c'][0] + c_['r'], c_['c'][1]], [c_['c'][0], c_['c'][1] - c_['r']], [c_['c'][0], c_['c'][1] + c_['r']]]
    for m_ in f.get('semis', []): pts += [m_['a'], m_['b']]
    pts += f.get('dots', [])
    return pts


def check_geo_figure(name, f, overlap_ok=()):
    X, Y, sc = geo_frame(f)
    w, h = f.get('w', 300), f.get('h', 200)
    note_h = 22 if f.get('note') else 0
    ok('figure %s: every drawn point is inside the picture' % name, all(-0.5 <= X(p[0]) <= w + 0.5 and -0.5 <= Y(p[1]) <= h - note_h + 0.5 for p in geo_points(f)),
       [p for p in geo_points(f) if not (-0.5 <= X(p[0]) <= w + 0.5 and -0.5 <= Y(p[1]) <= h - note_h + 0.5)][:4])
    bx = geo_text_boxes(f)
    for nm, x0, y0, x1, y1 in bx:
        ok('figure %s: "%s" is inside the picture' % (name, nm), x0 >= 0 and x1 <= w and y0 >= 0 and y1 <= h - note_h, (round(x0), round(y0), round(x1), round(y1), w, h))
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a_, b_ = bx[i], bx[j]
            if (a_[0], b_[0]) in overlap_ok or (b_[0], a_[0]) in overlap_ok:
                continue
            ok('figure %s: "%s" and "%s" do not overlap' % (name, a_[0], b_[0]), a_[3] < b_[1] or b_[3] < a_[1] or a_[4] < b_[2] or b_[4] < a_[2], (a_, b_))
    if f.get('note'):
        ok('figure %s: the caption fits the width' % name, 5.6 * len(f['note']) <= w - 8, (len(f['note']), w))
    return bx


def seg_hits_box(a, b, box, margin=1.5):
    """Does the segment a-b (pixels) pass through the box (x0, y0, x1, y1)?"""
    x0, y0, x1, y1 = box[0] - margin, box[1] - margin, box[2] + margin, box[3] + margin
    for k in range(101):
        px = a[0] + (b[0] - a[0]) * k / 100; py = a[1] + (b[1] - a[1]) * k / 100
        if x0 <= px <= x1 and y0 <= py <= y1:
            return True
    return False


def check_lines_clear_of_text(name, f, skip=()):
    """No drawn segment or circle outline runs through a piece of text."""
    X, Y, sc = geo_frame(f)
    for nm, x0, y0, x1, y1 in geo_text_boxes(f):
        if nm in skip:
            continue
        hit = [g for g in f.get('segs', []) if seg_hits_box((X(g['a'][0]), Y(g['a'][1])), (X(g['b'][0]), Y(g['b'][1])), (x0, y0, x1, y1))]
        for pl in f.get('polys', []):
            if pl.get('cls') in ('tile', 'ln'):
                p = pl['pts']
                hit += [1 for k in range(len(p)) if seg_hits_box((X(p[k][0]), Y(p[k][1])), (X(p[(k + 1) % len(p)][0]), Y(p[(k + 1) % len(p)][1])), (x0, y0, x1, y1))]
        for c_ in f.get('circles', []):
            cx, cy, r = X(c_['c'][0]), Y(c_['c'][1]), c_['r'] * sc
            for k in range(720):
                px, py = cx + r * math.cos(math.radians(k / 2)), cy + r * math.sin(math.radians(k / 2))
                if x0 - 1.5 <= px <= x1 + 1.5 and y0 - 1.5 <= py <= y1 + 1.5:
                    hit.append(1); break
        ok('figure %s: no line runs through "%s"' % (name, nm), not hit, (nm, round(x0), round(y0), round(x1), round(y1)))


# ───────────────────────── 2. the values the sheet reports, worked out here on their own ─────────────────────────
# Each line of working with an unknown must hold at the value found here (a planted wrong number breaks the line).
# theta is the angle of the question, in radians; x, y, a, b, c, d, h, k are the lengths and coefficients.
TH, XX = sp.Symbol('theta'), LETTERS['x']
Dg = lambda d_: sp.pi * d_ / 180
def env(**kw):
    return dict(kw)
KNOWN = {
    'rule 1 ex A': [env(theta=sp.atan(R(3, 4)))],
    'rule 1 ex D': [env(k=67)],                                               # cos 23 = sin k: the complement of 23 degrees
    'rule 2': [env(x=20 * sp.sin(Dg(40))), env(x=9 / sp.sin(Dg(25))), env(theta=sp.atan(R(7, 10)))],
    'rule 2 ex B': [env(x=18 * sp.tan(Dg(35)))], 'rule 2 ex C': [env(x=9 / sp.sin(Dg(25)))], 'mistake 3': [env(x=9 / sp.sin(Dg(25)))],
    'rule 3': [env(theta=sp.asin(R(9, 41)))], 'rule 3 ex A': [env(theta=sp.atan(R(9, 40)))], 'rule 3 ex B': [env(theta=sp.atan(R(2, 3)))],
    'rule 3 ex C': [env(theta=sp.asin(R(5, 13)))],
    'rule 5': [env(theta=R(7, 10), x=sp.cos(R(7, 10)), y=sp.sin(R(7, 10)))],          # any angle: the point on the unit circle
    'rule 5 ex C': [env(theta=sp.pi + sp.atan(R(4, 3)))],
    'rule 6 ex A': [env(y=4 * sp.cos(6 * XX) - 1), env(y=-1)], 'rule 6 ex B': [env(y=sp.sin(XX / 2), b=R(1, 2))],
    'rule 6 ex C': [env(y=5), env(y=3 * sp.sin(2 * XX)), env(y=sp.sin(XX)), env(y=-2 * sp.sin(XX))],
    'rule 7 ex A': [env(a=10, b=10 * sp.sqrt(2))], 'rule 7 ex B': [env(c=7)],
    'step 2 sol': [env(h=60 * sp.tan(Dg(28)))], 'step 2 quick check': [env(x=4 / sp.sin(Dg(11)))],
    'step 3 prob': [env(theta=sp.atan(R(35, 12)))], 'step 3 sol': [env(theta=sp.atan(R(35, 12)))], 'step 3 quick check': [env(theta=sp.asin(R(39, 89)))],
    'step 4 sol': [env(x=9 * sp.sqrt(3))],
    'step 5 prob': [env(theta=sp.pi - sp.atan(R(24, 7)))], 'step 5 sol': [env(theta=sp.pi - sp.atan(R(24, 7)))],
    'step 6 sol': [env(a=5, b=4, d=2, y=2)], 'step 6 quick check': [env(y=7 * sp.sin(sp.pi * XX / 4))],
    'step 7 sol': [env(a=7, b=8, c=13)], 'step 7 quick check': [env(a=20, b=35)],
    'skill A1': [env(theta=sp.asin(R(33, 65)))], 'skill A2': [env(theta=sp.atan(R(33, 56)))], 'skill A3': [env(theta=sp.acos(R(12, 13)))],
    'skill B1': [env(x=40 * sp.sin(Dg(49)))], 'skill B3': [env(h=25 * sp.tan(Dg(58)))], 'skill B4': [env(x=28 / sp.cos(Dg(37)))],
    'skill C1': [env(theta=sp.acos(R(48, 73)))], 'skill C2': [env(theta=sp.asin(sp.sqrt(R(19, 100))))], 'skill C3': [env(theta=sp.acos(R(1, 4)))],
    'skill E1': [env(y=-6 * sp.cos(2 * XX) + 1, a=-6)], 'skill E2': [env(y=sp.sin(8 * XX), k=4)],
    'skill E3': [env(y=3 * sp.sin(5 * XX) - 7), env(y=-7)], 'skill E4': [env(c=19)],
    'skill F1': [env(x=90 - 26)], 'skill F2': [env(x=90 - 71)], 'skill F4': [env(x=R(90 - 14, 2))],      # complements add to 90 degrees
    'practice 1': [env(theta=sp.atan(R(28, 45)))], 'practice 2': [env(d=15 * sp.cos(Dg(68)))], 'practice 4': [env(h=200 * sp.tan(Dg(42)))],
    'practice 5': [env(theta=sp.asin(R(2, 3)))], 'practice 6': [env(theta=sp.pi + sp.atan(R(15, 8)))],
    'practice 7': [env(y=2 * sp.cos(5 * XX) + 3, a=2, b=5, d=3), env(y=3)],
    'practice 11': [env(x=R(90 + 2 - 17, 3 + 2))],                           # (3x - 2) + (2x + 17) = 90
    'practice 11 trap': [env(x=R(17 + 2, 3 - 2))],                           # choice C: the two angles set equal, 3x - 2 = 2x + 17
    'challenge 1': [env(d=120 / sp.tan(Dg(18)))], 'challenge 2 trap': [env(x=Dg(30))],
    'challenge 3': [env(theta=Dg(240))], 'challenge 3 trap': [env(theta=Dg(240)), env(theta=Dg(210))],
    'challenge 4': [env(x=0), env(x=2 * sp.pi / 3), env(a=3, b=3, d=2, y=3 * sp.sin(3 * XX) + 2)],
    'challenge 5': [env(a=8, b=4 * sp.sqrt(6))], 'challenge 6': [env(a=3, b=4, x=sp.atan(R(3, 4)))],
    'exit 2': [env(x=30 / sp.sin(Dg(55)))],
}
# Patterns, definitions and mistakes shown on purpose: read by a person, not computed.
EXPECTED_LEFT = [
    ('rule 3', 'a^2 + b^2 = c^2'), ('step 3 rule', 'a^2 + b^2 = c^2'),
    ('rule 6', 'y = \\sin x'), ('rule 6', 'y = \\cos x'), ('rule 6', 'y = d'), ('rule 6', 'x = 0'), ('step 6 rule', 'y = d'),
    ('mistake 6', 'y = \\sin(10x)'),                                   # the wrong reading the mistake describes
    ('step 5 trap', '\\tan\\theta = \\dfrac{24}{7}'),                  # the sign the trap warns about
    ('step 7 trap', 'c^2 = 57'),                                        # the result of the mistake in the trap
    ('challenge 2', '\\dfrac{\\sin^2 x}{\\sin x\\cos x} = \\dfrac{\\sin x}{\\cos x}'),
]
Dg30, Dg45 = Dg(30), Dg(45)
NAMED_VALUES = {                                                     # sides and angles named by capital letters
    ('rule 7 ex A', 'A'): [Dg(30)], ('rule 7 ex A', 'B'): [Dg(45)], ('rule 7 ex C', 'C'): [Dg(90)], ('rule 7 ex C', '\\cos C'): [0],
    ('skill F3', '\\sin A'): [R(36, 100)], ('skill F3', '\\cos B'): [R(36, 100)],
    ('step 1 prob', 'AC'): [21], ('step 1 prob', 'BC'): [20],
    ('step 1 sol', 'AC'): [21, 21], ('step 1 sol', 'BC'): [20, 20], ('step 1 sol', 'AB'): [29],
    ('step 1 sol', '\\sin A'): [R(20, 29)], ('step 1 sol', '\\cos A'): [R(21, 29)], ('step 1 sol', '\\tan A'): [R(20, 21)],
    ('step 1 quick check', 'AC'): [21], ('step 1 quick check', '\\sin B'): [R(21, 29)],
    ('step 7 sol', 'C'): [Dg(120)], ('step 7 quick check', '\\sin A'): [R(2, 5)], ('step 7 quick check', '\\sin B'): [R(7, 10)],
    ('practice 9', 'PQ'): [9], ('practice 9', 'PR'): [14], ('practice 9', 'QR^2'): [9**2 + 14**2 - 2 * 9 * 14 * sp.cos(Dg(50))],
    ('practice 10', 'AB'): [12, 12], ('practice 10', 'DC'): [8, 8], ('practice 10', 'BD'): [6],
    ('challenge 5', 'BC'): [8, LETTERS['a']], ('challenge 5', 'A'): [Dg(45)], ('challenge 5', 'B'): [Dg(60)], ('challenge 5 trap', 'BC'): [8],
    ('exit 1', 'XZ'): [6, 6], ('exit 1', 'YZ'): [8], ('exit 1', 'XY'): [10], ('exit 1', '\\cos X'): [R(3, 5)],
}
SKIPPED_LIST = [
    ('rule 1', '\\sin\\theta = \\dfrac{\\text{opposite}}{\\text{hypotenuse}}'),
    ('rule 1', '\\cos\\theta = \\dfrac{\\text{adjacent}}{\\text{hypotenuse}}'),
    ('rule 1', '\\tan\\theta = \\dfrac{\\text{opposite}}{\\text{adjacent}}'),
    ('rule 1', '\\sin A = \\cos B'),
    ('rule 1', '\\cos A = \\sin B'),
    ('rule 6', 'y = a\\sin(bx) + d'),
    ('rule 6', 'y = a\\cos(bx) + d'),
    ('rule 6', 'y = a\\sin(bx) + d'),
    ('rule 6', 'y = a\\cos(bx) + d'),
    ('rule 7', '\\dfrac{a}{\\sin A} = \\dfrac{b}{\\sin B} = \\dfrac{c}{\\sin C}'),
    ('rule 7', 'c^2 = a^2 + b^2 - 2ab\\cos C'),
    ('rule 7', '\\text{area} = \\dfrac{1}{2}ab\\sin C'),
    ('step 1 rule', '\\sin = \\dfrac{\\text{opp}}{\\text{hyp}}'),
    ('step 1 rule', '\\cos = \\dfrac{\\text{adj}}{\\text{hyp}}'),
    ('step 1 rule', '\\tan = \\dfrac{\\text{opp}}{\\text{adj}}'),
    ('step 3 sol', '\\cos\\theta = \\dfrac{\\text{adjacent}}{\\text{hypotenuse}} = \\dfrac{12}{37}'),
    ('step 4 rule', '= 180^\\circ'),
    ('step 4 quick check', '='),
    ('step 6 say', 'y = a\\cos(bx) + d'),
    ('step 6 prob', 'f(x) = 5\\cos(4x) + 2'),
    ('step 7 rule', 'c^2 = a^2 + b^2 - 2ab\\cos C'),
    ('step 7 rule', '\\dfrac{a}{\\sin A} = \\dfrac{b}{\\sin B}'),
    ('step 7 quick check', '\\dfrac{b}{\\sin B} = \\dfrac{a}{\\sin A}'),
    ('skill B1', 'x = 40\\sin 49^\\circ \\approx 40(0.75) = 30'),
    ('skill B2', '80\\cos 62^\\circ \\approx 80(0.47) = 37.6'),
    ('skill B3', 'h = 25\\tan 58^\\circ \\approx 25(1.6) = 40'),
    ('skill B4', 'x = \\dfrac{28}{\\cos 37^\\circ} \\approx \\dfrac{28}{0.80} = 35'),
    ('skill D2', '='),
    ('practice 4', '\\approx 200(0.900) = 180'),
    ('practice 7', 'y = a\\cos(bx) + d'),
    ('practice 9', 'c^2 = a^2 + b^2 - 2ab\\cos C'),
    ('practice 10', 'BC = \\sqrt{BD^2 + DC^2} = \\sqrt{36 + 64} = 10'),
    ('challenge 4', 'y = a\\sin(bx) + d'),
    ('challenge 5', '\\dfrac{a}{\\sin A} = \\dfrac{b}{\\sin B} = \\dfrac{c}{\\sin C}'),
    ('challenge 6', '\\sin x = \\dfrac{\\text{opposite}}{\\text{hypotenuse}} = \\dfrac{a}{\\sqrt{a^2 + b^2}}'),
]
EXPECTED_SKIPPED = SKIPPED_LIST   # formulas written in words or symbols (opposite over hypotenuse, a sin(bx) + d)
for lab_ in SHOWN_WRONG:
    ok('%s is printed as a mistake, and it is one' % lab_, lab_ in FAIL)
    while lab_ in FAIL: FAIL.remove(lab_)
left_ = settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES)
if '-list' in sys.argv:
    print('LEFT'); [print(repr(x_)) for x_ in left_]
    print('SKIPPED'); [print(repr(x_)) for x_ in SKIPPED]
    print('NAMED'); [print(repr(x_[:2]), x_[2], '|', x_[3]) for x_ in NAMED]

# ───────────────────────── rounded values and the numbers after a formula written in words ─────────────────────────
# In a chain such as  40\sin 49^\circ \approx 40(0.75) = 30 , neighbouring sides that are numbers must agree: exactly across
# an equals sign; across \approx, to the last digit printed when the side is a plain number, else within 2 percent.
def check_chain(label, f_):
    parts = re.split(r'(\\approx|(?<![<>])=)', f_)
    sides, rels = parts[0::2], parts[1::2]
    vals = []
    for s_ in sides:
        try:
            o_ = to_obj(s_.strip()) if s_.strip() else None
            vals.append(o_ if o_ is not None and not free(o_) else None)
        except Skip:
            vals.append(None)
    done_ = 0
    for k_, rel_ in enumerate(rels):
        a_, b_ = vals[k_], vals[k_ + 1]
        if a_ is None or b_ is None:
            continue
        done_ += 1
        if rel_ == '=':
            ok('%s: %s (sides %d and %d)' % (label, f_, k_ + 1, k_ + 2), same(a_, b_), (a_, b_))
        else:
            shown_ = sides[k_ + 1].strip()
            if re.fullmatch(r'-?\d+(\.\d+)?', shown_):
                dp_ = len(shown_.split('.')[1]) if '.' in shown_ else 0
                good_ = abs(float(a_) - float(b_)) <= 0.5 * 10 ** -dp_ + 1e-12
            else:
                good_ = abs(float(a_) - float(b_)) <= 0.02 * abs(float(b_))
            ok('%s: %s (sides %d and %d agree to rounding)' % (label, f_, k_ + 1, k_ + 2), good_, (sp.N(a_, 8), sp.N(b_, 8)))
    return done_
CHAINS = []
def chains(label, s):
    for f_ in formulas(joined(s)):
        if r'\approx' in f_ or (label, f_) in SKIPPED:
            CHAINS.append((label, f_, check_chain(label, f_)))
for label_, text_ in rule_segments():
    chains(label_, text_)
for k_, s_ in enumerate(S, 1):
    for key_ in ('rule', 'say', 'prob', 'sol', 'trap'):
        chains('step %d %s' % (k_, key_), s_[key_])
    chains('step %d quick check' % k_, s_['micro']['q'] + ' ' + s_['micro']['exp'])
for si_, sec_ in enumerate(FL):
    for ii_, it_ in enumerate(sec_['items']):
        chains('skill %s%d' % (SEC[si_], ii_ + 1), it_['q'] + ' ' + it_['exp'])
for name_, qs_ in (('practice', G), ('challenge', C)):
    for k_, q_ in enumerate(qs_, 1):
        chains('%s %d' % (name_, k_), q_['stem'] + ' ' + q_['sol'])
        chains('%s %d trap' % (name_, k_), q_['trap'])
for k_, q_ in enumerate(E, 1):
    chains('exit %d' % k_, q_['q'] + ' ' + q_['exp'])
if '-list' in sys.argv: [print('CHAIN', c_) for c_ in CHAINS]
RULE_GIVENS = {}
# Numbers in sentences, each with what it stands for, worked out here. A printed number must equal one of these.
def rd(v_, places=1):
    """A value rounded as the sheet prints it."""
    r_ = round(float(sp.N(v_, 30)), places)
    return ('%.' + str(places) + 'f') % r_ if places else str(int(round(r_)))
E_ = lambda *pairs: list(pairs)
deg = lambda v_: sp.N(v_ * 180 / sp.pi, 30)
EXTRA_NUMBERS = {
    'rules intro': E_((30, 'special angle'), (45, 'special angle'), (60, 'special angle')),
    'rule 1 ex B': E_((4, 'the side opposite the other angle'), (3, 'adjacent'), (5, 'hypotenuse')),
    'rule 1 ex C': E_((11, 'given leg'), (60, 'given leg')),
    'rule 1 ex D': E_((32, 'given angle'), (58, '90 - 32'), (90, 'complements add to 90 degrees'), (23, 'given angle'),
                      (3, 'the note after the examples: sides 3, 4, 5'), (4, ''), (5, ''), (30, 'sides 30, 40, 50: ten times 3, 4, 5'), (40, ''), (50, '')),
    'rule 2': E_((18, 'the sample expression 18 tan 35'), (35, '')),
    'rule 2 ex A': E_((20, 'given hypotenuse'), (40, 'given angle'), (rd(20 * sp.sin(Dg(40))), '20 sin 40 degrees')),
    'rule 2 ex B': E_((rd(18 * sp.tan(Dg(35))), '18 tan 35 degrees')),
    'rule 2 ex C': E_((rd(9 / sp.sin(Dg(25))), '9 / sin 25 degrees')),
    'rule 2 ex D': E_((7, 'given leg'), (10, 'given leg'), (1, 'the inverse, tan^-1'), (rd(deg(sp.atan(R(7, 10))), 0), 'tan^-1(7/10) in degrees')),
    'rule 3 ex C': E_((12, 'the two values 12/13 and -12/13, from 144/169')),
    'rule 4': E_((0, 'table: angle 0, the square roots 0 to 4 in the sine pattern'), (1, ''), (2, ''), (30, ''), (45, ''), (60, ''), (90, '')),
    'rule 4 ex C': E_((1, 'shortest side 1 in the figure')),
    'rule 5': E_((0, 'table quadrant edges and axis points'), (1, ''), (90, ''), (180, ''), (270, ''), (360, '')),
    'rule 5 ex D': E_((rd(deg(5 * sp.pi / 3), 0), '5 pi / 3 in degrees'), (rd(360 - deg(5 * sp.pi / 3), 0), 'reference angle')),
    'rule 6': E_((0, 'x = 0'), (1, 'between -1 and 1'), (2, 'period 2 pi'), (360, 'period 360 degrees')),
    'rule 7': E_((1, 'area one half ab sin C'), (2, '')),
    'mistake 1': E_((16, 'given leg'), (63, 'given leg')),
    'mistake 2': E_((36, 'the ratio 36/85'), (85, ''), (1, 'a sine is at most 1')),
    'mistake 3': E_((rd(9 / sp.sin(Dg(25))), '9 / sin 25 degrees'), (rd(9 * sp.sin(Dg(25))), '9 sin 25 degrees')),
    'mistake 4': E_((30, 'the angle typed'), (rd(sp.sin(30), 3).lstrip('-'), 'sin of 30 radians'), (rd(sp.sin(Dg(30))), 'sin 30 degrees')),
    'mistake 5': E_((120, 'the angle'), (180 - 120, 'reference angle'), (1, 'cos 120 = -1/2'), (2, '')),
    'mistake 6': E_((20, 'the wrong period 20 pi')),
    'mistake 7': E_((rd(sp.sin(Dg(30)) + sp.cos(Dg(30)), 2), 'sin 30 + cos 30'), (30, ''), (3, 'the squares 1/4 and 3/4'), (4, '')),
    'step 2': E_((rd(60 * sp.tan(Dg(28)), 0), 'about 32 feet'), (45, 'the size check angle'), (rd(60 / sp.tan(Dg(28)), 0), 'the trap: 60 / tan 28')),
    'step 2 quick check': E_((rd(4 / sp.sin(Dg(11)), 0), '4 / sin 11 degrees')),
    'step 4': E_((30, 'special angles'), (45, ''), (rd(sp.sqrt(3) / 2, 2), 'root 3 over 2'), (180, 'pi radians')),
    'step 6': E_((sp.Rational(2) * 4, 'the trap period 8 pi')),
    'step 7': E_((7**2 + 8**2 - 2 * 7 * 8 * R(1, 2), 'the trap c^2 = 57'), (90, 'obtuse range'), (180, '')),
    'skill D4': E_((rd(deg(11 * sp.pi / 6), 0), '11 pi / 6 in degrees'), (30, 'reference angle'), (1, 'the value -1/2'), (2, '')),
    'practice 1': E_((53, 'the hypotenuse, given in the figure')),
    'practice 2': E_((rd(15 * sp.cos(Dg(68))), '15 cos 68 degrees')),
    'practice 3': E_((2, 'pi / 2'), (90, ''), (360, 'choice B uses 360')),
    'practice 9': E_((rd(sp.sqrt(9**2 + 14**2 - 2 * 9 * 14 * sp.cos(Dg(50)))), 'QR')),
    'practice 11': E_((3 * 15 - 2, 'the first angle at x = 15'), (2 * 15 + 17, 'the second angle at x = 15'), (180, 'choice D makes the angles add to 180')),
    'challenge 1': E_((rd(120 / sp.tan(Dg(18)), 0), '120 / tan 18 degrees'), (rd(120 * sp.tan(Dg(18)), 0), 'choice B: 120 tan 18 degrees')),
    'challenge 3': E_((30, 'the reference angle choice D uses')),
    'challenge 6': E_((2, 'the square in a^2 + b^2')),
    'exit 1': E_((4, 'sin X = 4/5')),
    'exit 2': E_((1, 'a number less than 1')),
}
EXTRA_NUMBERS = {g_: ' '.join(str(v_) for v_, why_ in pairs_) for g_, pairs_ in EXTRA_NUMBERS.items()}
ALWAYS = ''

# ───────────────────────── 4. every number printed in the working is accounted for ─────────────────────────
# A number in a sentence of working ("divide by $-3$", "the slope is $2$") is not an equation, so nothing above reads it.
# Here every number printed in a piece of text must be one of: a number given in the question (for a rules-page example,
# the givens are listed below by hand), a number in a line that this script has already verified, or a number listed in
# EXTRA_NUMBERS with what it stands for. A wrong number planted in a sentence is then a number nobody accounts for.
NUM_RE = r'(?<![\w.])\d+(?:\.\d+)?(?![\w.])'
def num_tokens(s):
    out = []
    for f_ in formulas(joined(re.sub(r'</?span[^>]*>', '', s))):
        f_ = f_.replace('{,}', '')
        f_ = re.sub(r'\^\{?(\d)\}?', r'^{\1}', f_)
        out += [t_ for t_ in re.findall(NUM_RE, re.sub(r'\\[a-zA-Z]+', ' ', f_.replace('{', ' ').replace('}', ' ')))]
    return out
def group_of(label):
    if label.startswith('step') and 'quick check' in label:
        return label
    return re.sub(r' (sol|prob|trap|rule|say)$', '', label)
VERIFIED_TOK = {}
def add_verified(label, f_):
    VERIFIED_TOK.setdefault(group_of(label), set()).update(num_tokens('$' + f_ + '$'))
for label_, f_ in CHECKED:
    add_verified(label_, f_.split('   (')[0])
for label_, f_, done_ in CHAINS:
    if done_:
        add_verified(label_, f_)
for label_, f_ in INEQ_SEEN if 'INEQ_SEEN' in globals() else []:
    add_verified(label_, f_)
for label_, name_, obj_, f_ in NAMED:
    add_verified(label_, f_)
for label_, envs_ in KNOWN.items():
    for e_ in envs_:
        for v_ in e_.values():
            v_ = sp.nsimplify(v_)
            if v_.is_Rational:
                VERIFIED_TOK.setdefault(group_of(label_), set()).update({str(abs(v_.p)), str(v_.q)})
GIVEN_TOK = {}
for k_, s_ in enumerate(S, 1):
    GIVEN_TOK['step %d' % k_] = set(num_tokens(s_['prob']))
    GIVEN_TOK['step %d quick check' % k_] = set(num_tokens(s_['micro']['q']))
for si_, sec_ in enumerate(FL):
    for ii_, it_ in enumerate(sec_['items']):
        GIVEN_TOK['skill %s%d' % (SEC[si_], ii_ + 1)] = set(num_tokens(it_['q']))
for name_, qs_ in (('practice', G), ('challenge', C)):
    for k_, q_ in enumerate(qs_, 1):
        GIVEN_TOK['%s %d' % (name_, k_)] = set(num_tokens(q_['stem']))
for k_, q_ in enumerate(E, 1):
    GIVEN_TOK['exit %d' % k_] = set(num_tokens(q_['q']))
for g_, nums_ in RULE_GIVENS.items():
    GIVEN_TOK[g_] = set(nums_.split())
UNEXPLAINED = []
def account(label, s, own_given=False):
    g_ = group_of(label)
    allowed = GIVEN_TOK.get(g_, set()) | VERIFIED_TOK.get(g_, set()) | set(EXTRA_NUMBERS.get(g_, '').split()) | set(ALWAYS.split())
    for t_ in num_tokens(s):
        if t_ not in allowed:
            UNEXPLAINED.append((g_, t_))
for label_, text_ in rule_segments():
    account(label_, text_)
for k_, s_ in enumerate(S, 1):
    for key_ in ('rule', 'say', 'sol', 'trap'):
        account('step %d %s' % (k_, key_), s_[key_])
    account('step %d quick check' % k_, s_['micro']['exp'])
for si_, sec_ in enumerate(FL):
    for ii_, it_ in enumerate(sec_['items']):
        account('skill %s%d' % (SEC[si_], ii_ + 1), it_['exp'])
for name_, qs_ in (('practice', G), ('challenge', C)):
    for k_, q_ in enumerate(qs_, 1):
        account('%s %d' % (name_, k_), q_['sol'])
        account('%s %d trap' % (name_, k_), q_['trap'])
for k_, q_ in enumerate(E, 1):
    account('exit %d' % k_, q_['exp'])
ok('every number printed in the working is a given, a verified value or a listed number', not UNEXPLAINED, sorted(set(UNEXPLAINED)))
if '-numbers' in sys.argv:
    from collections import defaultdict
    d_ = defaultdict(list)
    for g_, t_ in UNEXPLAINED: d_[g_].append(t_)
    for g_ in d_: print(repr(g_), ':', repr(' '.join(sorted(set(d_[g_]), key=lambda z: float(z)))), ',')
# Givens that a solution uses without printing them again (an angle range, the function being read). The recomputation in
# part 1 works from these same values, so the question must still print them exactly.
NOT_ECHOED = [('step 5', '90^\\circ < \\theta < 180^\\circ'), ('step 6', 'f(x) = 5\\cos(4x) + 2'), ('step 6', '0 \\le x \\le \\pi'),
              ('skill C4', '5\\sin^2 x + 5\\cos^2 x ='), ('skill D4', '\\sin\\dfrac{11\\pi}{6} ='), ('practice 6', '\\pi < \\theta < \\dfrac{3\\pi}{2}'),
              ('practice 9', 'c^2 = a^2 + b^2 - 2ab\\cos C'), ('challenge 2', '\\dfrac{1 - \\cos^2 x}{\\sin x\\cos x}'),
              ('challenge 3', '0^\\circ \\le \\theta < 360^\\circ'), ('challenge 4', '0 \\le x \\le 2\\pi'), ('exit 3', '\\sin\\theta < 0'), ('exit 3', '\\cos\\theta > 0')]

# ───────────────────────── 5. each solution works the question as printed ─────────────────────────
# A number or an expression in a question must appear again in its worked solution, so that a change to the question
# that the solution does not follow is caught. The few that a solution has no reason to repeat are listed in NOT_ECHOED.
def stem_parts(s):
    fs = [f_.replace('{,}', ',') for f_ in formulas(joined(re.sub(r'</?span[^>]*>', '', s)))]
    return fs
QUESTIONS = [('step %d' % k_, s_['prob'], ' '.join(s_[z_] for z_ in ('sol', 'trap'))) for k_, s_ in enumerate(S, 1)] \
    + [('step %d quick check' % k_, s_['micro']['q'], s_['micro']['exp']) for k_, s_ in enumerate(S, 1)] \
    + [('skill %s%d' % (SEC[si_], ii_ + 1), it_['q'], it_['exp']) for si_, sec_ in enumerate(FL) for ii_, it_ in enumerate(sec_['items'])] \
    + [('%s %d' % (nm_, k_), q_['stem'], q_['sol'] + ' ' + q_['trap']) for nm_, qs_ in (('practice', G), ('challenge', C)) for k_, q_ in enumerate(qs_, 1)] \
    + [('exit %d' % k_, q_['q'], q_['exp']) for k_, q_ in enumerate(E, 1)]
NOT_SEEN = []
VERIFIED_F = {}
for label_, f_ in CHECKED + [(l_, f_) for l_, n_, o_, f_ in NAMED] + list(globals().get('INEQ_SEEN', [])) + [(l_, f_) for l_, f_, d_ in CHAINS if d_]:
    VERIFIED_F.setdefault(group_of(label_), set()).add(f_.split('   (')[0])
for label_, q_, a_ in QUESTIONS:
    have = set(stem_parts(a_))
    have_tok = set(num_tokens(a_))
    for f_ in stem_parts(q_):
        if not re.search(r'\d', f_):
            continue
        if re.fullmatch(r'-?\d+(?:[.,]\d+)?', f_):
            seen_ = f_.replace(',', '').lstrip('-') in have_tok
        else:
            seen_ = f_ in have or any(f_ in h_ for h_ in have) or f_ in VERIFIED_F.get(group_of(label_), set())
        if not seen_ and (label_, f_) not in NOT_ECHOED:
            NOT_SEEN.append((label_, f_))
ok('every number and expression in a question appears again in its solution, apart from %d listed' % len(NOT_ECHOED), not NOT_SEEN, NOT_SEEN)
ok('every listed exception is still in its question', all(any(l_ == lab_ and f_ in stem_parts(q_) for l_, q_, a_ in QUESTIONS) for lab_, f_ in NOT_ECHOED))

# ───────────────────────── report ─────────────────────────
if '-v' in sys.argv:
    print('\nEqualities checked (%d):' % len(CHECKED))
    for label, f_ in CHECKED: print('  ', label, '|', f_)
print('Formulas left to reading (%d listed patterns and mistakes shown on purpose, %d written in words or symbols).' % (len(EXPECTED_LEFT), len(EXPECTED_SKIPPED)))
print('%d answer checks, %d page checks, %d equalities recomputed from the page text, %d named values, %d failed' % (n, N[0], len(CHECKED), len(NAMED), len(FAIL)))
if FAIL:
    for f_ in FAIL: print('  FAILED:', f_)
    sys.exit(1)
print('%d checks passed' % (n + N[0]))
