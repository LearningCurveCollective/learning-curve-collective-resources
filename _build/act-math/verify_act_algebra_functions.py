#!/usr/bin/env python3
"""Checks ACT Math: Algebra and Functions (needs sympy).

Usage:
    python3 verify_act_algebra_functions.py        (add -v to list every equality that was recomputed)

It imports build_act_algebra_functions.py (keep the two files together) and checks:
  Part 1 (since 2026-12-11): each answer worked out again from the question's own numbers, then compared with the answer
     key and the accepted typed answers.
  Part 2 (added 2026-12-22), reading the page text itself:
  2. every equality printed on the sheet (rules, worked steps, explanations, solutions, common mistakes): sides with numbers
     only must agree, a line with an unknown must hold at the solution found here (a quadratic at every root), and every
     value of y, of a sequence term or of a function (f(g(3)) and the like) must match a value worked out here;
  3. every inequality: each line of working has exactly the solution set found here, and a line with numbers only is true;
  4. every number printed in a sentence of working is a given, a number in a verified line, or a number listed with
     what it stands for;
  5. every number and expression in a question appears again in its solution (a few givens are listed);
  6. the answer choices: the key, and each wrong choice against the mistake the sheet names for it.
A mistake shown on purpose (in a trap note) is listed, and the check confirms it is still wrong.
Exit status is 1 if any check fails.
"""
import sys
from sympy import symbols, solve, Eq, Rational as R, sqrt, simplify, expand, sympify, S, solve_univariate_inequality, Interval, oo, discriminant
import build_act_algebra_functions as B

x, y, k, c, a, b, t = symbols('x y k c a b t')
n = 0
def check(label, got, want):
    global n
    n += 1
    if simplify(sympify(got) - sympify(want)) != 0:
        print('FAIL', label, got, want); sys.exit(1)
def val(s):          # '$-\\dfrac{3}{4}$' -> Rational
    s = s.strip('$').replace('\\dfrac', '').replace('}{', '/').replace('{', '').replace('}', '')
    return sympify(s, rational=True)
def acc(item): return sympify(item['accept'][0], rational=True)
def key(item): return val((item.get('options') or item.get('opts'))[item['correct']])
def distinct(item):
    global n
    o = item.get('options') or item.get('opts'); n += 1
    assert len(o) == 4 and len(set(o)) == 4, o

# rules examples
check('R1A', solve(Eq(3*(2*x-5), 4*x+7), x)[0], 11)
check('R1B', solve(Eq(x/4 + x/6, 10), x)[0], 24)
assert solve_univariate_inequality(-3*x+8 > 20, x, relational=False) == Interval.open(-oo, -4); n += 1
check('R2A', R(-5-7, 4+2), -2)
check('R2B', solve(Eq(4*x-2*y, 10), y)[0], 2*x-5)
check('R2C', expand(1 - R(4,3)*(x-6)), -R(4,3)*x+9)
check('R2fig', R(3-1, 3-0), R(2,3))
s = solve([Eq(2*x+3*y,18), Eq(5*x-3*y,3)], [x,y]); check('R3A', s[x], 3); check('R3A', s[y], 4)
s = solve([Eq(y,2*x-1), Eq(3*x+2*y,26)], [x,y]); check('R3B', s[x], 4); check('R3B', s[y], 7)
s = solve([Eq(a+b,40), Eq(9*a+6*b,294)], [a,b]); check('R3C', s[a], 18); check('R3C', s[b], 22)
assert solve([Eq(3*x-6*y,12), Eq(x-2*y,5)], [x,y]) == []; n += 1
assert set(solve(x**2-5*x-24, x)) == {8, -3}; n += 1
assert set(solve(2*x**2+7*x-15, x)) == {R(3,2), -5}; n += 1
assert set(solve(x**2-6*x+2, x)) == {3+sqrt(7), 3-sqrt(7)}; n += 1
check('R4D', (x**2-8*x+5).subs(x,4), -11)
check('R4fig', expand((x+1)*(x-3)), x**2-2*x-3); check('R4fig', (x**2-2*x-3).subs(x,1), -4)
f = lambda v: 3*v**2-2*v+1; check('R5A', f(-2), 17)
f = lambda v: 2*v+5; g = lambda v: v**2-1; check('R5B', f(g(3)), 21); check('R5B', g(f(3)), 120)
check('R5C', solve(Eq(4*a-7,21), a)[0], 7)
check('R5D', expand((x+1)**2+3), x**2+2*x+4)
check('R6', R(27)**R(2,3), 9); check('R6', R(2)**-3, R(1,8)); check('R6A', expand((2*x**3)**4), 16*x**12)
check('R6B', 4**(2+1), 8**2)
check('R7A', 7+19*4, 83); check('R7B', 3*2**7, 384); check('R7C', 14+4*5, 34); check('R7C', 14-2*5, 4)
check('M1', expand(5-2*(x-3)), 5-2*x+6)

# steps
S_ = B.STEPS
check('S1', solve(Eq((2*x-1)/3, (x+4)/2), x)[0], 14); check('S1m', solve(Eq(5-2*(x-3), 3*x-4), x)[0], acc(S_[0]['micro']))
m = R(-2-4, 5+3); check('S2', m, -R(3,4)); check('S2', expand(1 + (-1/m)*(x-3)), R(4,3)*x-3)
check('S2m', R(8-2, 7+1), acc(S_[1]['micro']))
fg = B.FIGS['s2']['lines']; check('S2fig', sympify(fg[0]['m'], rational=True)*-3 + sympify(fg[0]['b'], rational=True), 4)
check('S2fig', R(-3,4)*5 + R(7,4), -2); check('S2fig', R(4,3)*3 - 3, 1)
s = solve([Eq(a+b,31), Eq(2*a+3*b,71)], [a,b]); check('S3', s[b], 9); check('S3', s[a], 22)
check('S3m', solve([Eq(x+2*y,11), Eq(3*x-2*y,9)], [x,y])[x], acc(S_[2]['micro']))
assert set(solve(3*x**2-10*x-8, x)) == {4, -R(2,3)}; n += 1
check('S4m', max(solve(x**2+3*x-28, x)), acc(S_[3]['micro']))
f = lambda v: v**2-4*v; g = lambda v: 3*v+2; check('S5', f(g(2)), 32); check('S5', g(f(2)), -10); check('S5', f(2)*g(2), -32)
check('S5m', 2*(-3)**2-3*(-3), acc(S_[4]['micro']))
check('S6', simplify((3*a**2*b)**3/(9*a**4*b**5)), 3*a**2/b**2)
check('S6m', solve(Eq(2*x, 12), x)[0], acc(S_[5]['micro'])); check('S6m', 9**6, 27**4)
d = R(59-23, 6); check('S7', 23-3*d, 5); check('S7', 5+24*d, 149); check('S7m', 5*3**5, acc(S_[6]['micro']))

# skill practice
F = [it for sec in B.FLUENCY for it in sec['items']]
want = [solve(Eq(7*x-12,3*x+20),x)[0], solve(Eq(3*x/5-2,7),x)[0], solve(Eq(4*(x+2)-3*(x-5),30),x)[0], 5,
        R(9+3,8-2), solve(Eq(2*y,18),y)[0], -1/R(-2,5), solve([Eq(2*x+y,13),Eq(x-y,2)],[x,y])[y],
        max(solve(x**2-2*x-35,x)), sum(solve(x**2-9*x+14,x)), R(12,4), min(solve(Eq((x-6)**2,49),x)),
        5-3*(-4), (2*4-3)**2+1, R(16)**R(3,4), 50+11*(-4)]
assert len(F) == 20 and len(want) == 16          # the last four (section E, systems of inequalities) are checked further down
for i, (it, w) in enumerate(zip(F, want)):
    check('F%d' % (i+1), acc(it), w)
    for alt in it['accept']: check('F%d alt' % (i+1), sympify(alt, rational=True), w)
assert solve_univariate_inequality(-2*x+9 < 1, x, relational=False) == Interval.open(4, oo); n += 1

# practice set
G = B.GAUNTLET
for q in G + B.CHALLENGE + B.EXIT: distinct(q)
assert all(q['type'] == 'mc' for q in G + B.CHALLENGE); n += 1
check('G1', 4*solve(Eq(5*x-9,3*x+7),x)[0], key(G[0]))
check('G2', solve(Eq(3*x+4*y,24),y)[0].coeff(x), key(G[1]))
check('G3', (2*x**2-5*x+3).subs(x,-3), key(G[2]))
assert G[3]['options'][G[3]['correct']] == '$y = \\dfrac{3}{4}x - 2$'; n += 1
line = R(3,4)*x-2; check('G4', line.subs(x,0), -2); check('G4', line.subs(x,4), 1)
check('G4fig', sympify(B.FIGS['p4']['lines'][0]['m'], rational=True), R(3,4))
s = solve([Eq(a+b,120), Eq(12*a+20*b,2040)], [a,b]); check('G5', s[b], key(G[4])); check('G5', s[a], 45)
r = solve(2*x**2-3*x-20, x); check('G6', sum(r), key(G[5])); check('G6', r[0]*r[1], -10)
assert solve_univariate_inequality(7-3*x >= 2*x-18, x, relational=False) == Interval(-oo, 5) and G[6]['options'][G[6]['correct']] == '$x \\le 5$'; n += 1
assert G[7]['options'][G[7]['correct']] == '$\\dfrac{2x^7}{y^2}$'; check('G8', simplify((2*x**3*y)**4/(8*x**5*y**6)), 2*x**7/y**2)
assert G[8]['options'][G[8]['correct']] == '$4x^2 + 4x - 2$'; check('G9', expand((2*x+1)**2-3), 4*x**2+4*x-2)
check('G9', expand(2*(x**2-3)+1), 2*x**2-5); check('G9', expand((x**2-3)*(2*x+1)), 2*x**3+x**2-6*x-3)
d = R(52-17,5); check('G10', 17-2*d+19*d, key(G[9])); check('G10', 52+12*d, 136)

# challenge
C = B.CHALLENGE
kk = key(C[0]); check('C1', R(6,9), R(-4,kk)); assert solve([Eq(6*x-4*y,10), Eq(9*x+kk*y,7)], [x,y]) == []; n += 1
check('C2', solve(discriminant(x**2-10*x+c, x), c)[0], key(C[1]))
s = solve([Eq(2*a+b,7), Eq(6*a+b,19)], [a,b]); check('C3', 10*s[a]+s[b], key(C[2]))
h = -16*t**2+64*t+5; check('C4', h.subs(t, R(-64, 2*-16)), key(C[3]))
check('C5', solve(Eq(3*x+3,15),x)[0], key(C[4])); check('C5', 2**(4+3)*4**4, 8**5); check('C5', 8**5, 32768)
check('C6', solve(discriminant(x**2-4*x+3-(2*x+k), x), k)[0], key(C[5])); check('C6', expand((x-3)**2), x**2-6*x+9)

# exit
E = B.EXIT
check('E1', solve(Eq(3*(x-4),2*x+5),x)[0], key(E[0]))
assert E[1]['opts'][E[1]['correct']] == '$6x - 2y = 5$'; check('E2', solve(Eq(6*x-2*y,5),y)[0].coeff(x), 3)
f = lambda v: v**2-2*v; check('E3', f(5)-f(-1), key(E[2]))

# systems of linear inequalities (Rule 8, added 2026-12-24)
# Each shaded figure is read back from its drawing: the boundary lines, which side of each holds the shaded polygon, and
# whether the line is dashed. The polygon itself must be the window of the figure cut down to those half-planes.
from fractions import Fraction as Fr
def fig_system(f):
    cx = sum(Fr(str(p[0])) for p in f['poly']) / len(f['poly']); cy = sum(Fr(str(p[1])) for p in f['poly']) / len(f['poly'])
    out = []
    for l in f['lines']:
        assert l.get('cls') in (None, 'lnd'), l
        m_, b_ = Fr(str(l['m'])), Fr(str(l['b']))
        assert cy != m_ * cx + b_
        out.append((m_, b_, cy > m_ * cx + b_, l.get('cls') == 'lnd'))       # slope, intercept, shaded side is above, dashed
    return out
def holds(sys_, px, py):
    px, py = Fr(px), Fr(py)
    return all((py > m_ * px + b_ if strict else py >= m_ * px + b_) if above else (py < m_ * px + b_ if strict else py <= m_ * px + b_) for m_, b_, above, strict in sys_)
def clip(f, sys_):
    pts = [(Fr(f['xmin']), Fr(f['ymin'])), (Fr(f['xmax']), Fr(f['ymin'])), (Fr(f['xmax']), Fr(f['ymax'])), (Fr(f['xmin']), Fr(f['ymax']))]
    for m_, b_, above, strict in sys_:
        side = lambda p: (p[1] - m_ * p[0] - b_) * (1 if above else -1)
        new = []
        for i in range(len(pts)):
            p, q = pts[i], pts[(i + 1) % len(pts)]
            sp_, sq_ = side(p), side(q)
            if sp_ >= 0: new.append(p)
            if sp_ * sq_ < 0:
                t_ = sp_ / (sp_ - sq_)
                new.append((p[0] + t_ * (q[0] - p[0]), p[1] + t_ * (q[1] - p[1])))
        pts = new
    return pts
def on_line(l, px, py): return Fr(str(l['m'])) * px + Fr(str(l['b'])) == py
def fig_checks(name, want_sys, on_lines, inside, outside):
    global n
    f = B.FIGS[name]; sys_ = fig_system(f)
    assert sys_ == want_sys, (name, sys_); n += 1
    got = clip(f, sys_); poly = [(Fr(str(p[0])), Fr(str(p[1]))) for p in f['poly']]
    assert len(got) == len(set(got)) == len(poly) and set(got) == set(poly), (name, got, poly); n += 1          # the shading is the system, cut to the window
    cross_x = (sys_[1][1] - sys_[0][1]) / (sys_[0][0] - sys_[1][0]); cross = (cross_x, sys_[0][0] * cross_x + sys_[0][1])
    assert cross in poly and cross[0].denominator == cross[1].denominator == 1, (name, cross); n += 1            # the corner of the region is where the lines cross, at whole numbers
    for k_, pts_ in enumerate(on_lines):
        for px, py in pts_: assert on_line(f['lines'][k_], px, py), (name, k_, px, py); n += 1
    for px, py in inside: assert holds(sys_, px, py), (name, px, py); n += 1
    for px, py in outside: assert not holds(sys_, px, py), (name, px, py); n += 1
    shown = [(p['x'], p['y']) for p in f['points']]
    labels = [(t['x'], t['y'], t['text']) for t in f['labels']]
    assert labels == [(px, py, ('(%d, %d)' % (px, py)).replace('-', '\u2212')) for px, py in shown], (name, labels); n += 1   # each marked point is labeled with its own coordinates
    assert all(f[z] == int(f[z]) for z in ('xmin', 'xmax', 'ymin', 'ymax')) and abs((f['w'] - 44) / (f['xmax'] - f['xmin']) - (f['h'] - 44) / (f['ymax'] - f['ymin'])) < 0.06, name; n += 1   # same scale on both axes
    assert f['w'] <= 392 and 'shaded' in f['alt'] and not any(ch in f['alt'] for ch in '"<>&'); n += 1
    return sys_, shown
SYS_R, pts_r = fig_checks('r_ineq', [(1, 2, False, False), (-2, 2, True, True)], [[(1, 3)], [(2, -2)]], [(3, 1), (1, 3)], [(0, 0), (2, -2)])
assert pts_r == [(3, 1), (1, 3), (2, -2)]; n += 1
SYS_S, pts_s = fig_checks('s8', [(-1, 4, False, False), (1, -2, True, False)], [[(0, 4), (4, 0)], [(0, -2), (2, 0)]], [(0, 0), (3, 1), (0, 4), (2, 0)], [(4, 0), (0, -2 - 1), (3, 3)])
assert pts_s == [(0, 4), (4, 0), (0, -2), (2, 0)]; n += 1
SYS_P, pts_p = fig_checks('p11', [(-R(1, 2), 4, False, False), (2, -1, True, True)], [[(0, 4), (2, 3)], [(0, -1), (2, 3)]], [(0, 0), (0, 4), (-3, 0)], [(2, 3), (0, -1), (3, 0), (0, 5)])
assert pts_p == [(0, -1), (2, 3), (0, 4)]; n += 1
assert B.STEPS[7]['fig'] == 's8' and G[10]['fig'] == 'p11' and 'data-fig="r_ineq"' in B.RULES and [q.get('fig') for q in G].count(None) == 9; n += 1
# Rule 8 Example B and C: the points tested against the figure's system
check('R8B', -2*3 + 2, -4); check('R8B', -2*0 + 2, 2); check('R8C', -2*2 + 2, -2)
# Rule 8 Example D and common mistake 8: solving for y; the sign reverses only when the coefficient of y is negative
check('R8D', solve(Eq(2*x + 3*y, 12), y)[0], -R(2, 3)*x + 4); check('R8D', solve(Eq(x - 2*y, 6), y)[0], x/2 - 3)
assert (2*x + 3*y).coeff(y) > 0 and (x - 2*y).coeff(y) < 0 and 0 > R(1, 2)*0 - 3; n += 1                     # mistake 8: (0, 0) is above the line y = x/2 - 3
# step 8: the two lines through the given points, and the quick check
check('S8', R(0 - 4, 4 - 0), SYS_S[0][0]); check('S8', R(0 + 2, 2 - 0), SYS_S[1][0]); check('S8', SYS_S[0][1], 4); check('S8', SYS_S[1][1], -2)
ks = [v for v in range(-20, 21) if holds(SYS_S, 1, v)]; check('S8m', max(ks), acc(S_[7]['micro'])); check('S8m', min(ks), -1)
# Skill Practice E
sysE1 = [(2, 1, False, True), (-1, 3, True, False)]
check('F17', sum(holds(sysE1, px, py) for px, py in [(0, 0), (1, 2), (2, 5), (3, -1)]), acc(F[16]))
assert [holds(sysE1, px, py) for px, py in [(0, 0), (1, 2), (2, 5), (3, -1)]] == [False, True, False, False] and not holds(sysE1[1:], 0, 0) and not holds(sysE1[1:], 3, -1) and holds(sysE1[:1], 0, 0) and 5 == 2*2 + 1; n += 1
xc = solve(Eq(x + 5, 3*x - 1), x)[0]; check('F18', xc, acc(F[17])); check('F18', xc + 5, 8)
check('F19', solve(Eq(4*3 - 2*k, 10), k)[0], acc(F[18])); check('F19', solve(Eq(4*x - 2*y, 10), y)[0], 2*x - 5)
sysE4 = [(1, -1, True, True), (0, 6, False, True)]
ks = [v for v in range(-20, 21) if holds(sysE4, 4, v)]; check('F20', len(ks), acc(F[19])); assert ks == [4, 5]; n += 1
for it in F[16:]: assert len(it['accept']) == 1 and not it.get('mc'); n += 1
# practice 11
assert G[10]['options'][G[10]['correct']] == '$y > 2x - 1$ and $y \\le -\\dfrac{1}{2}x + 4$' and G[10]['correct'] == 0; n += 1
check('G11', R(3 + 1, 2 - 0), SYS_P[1][0]); check('G11', R(3 - 4, 2 - 0), SYS_P[0][0])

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
LETTER_NAMES = 'xyabkcntshfdr'
NAME_SIDES = [r'[fgh]\s*\(.*\)', r'a_\{?\d+\}?', r'a_n', r'y', r'm']
NOTATION = [r'\b[fgh]\s*\(']
SHOWN_WRONG = ['practice 3 trap: -5(-3) = -15']                  # a mistake a trap note prints on purpose
EXTRA_LOCALS = {}
PRE = [(r'\^\\circ', ' ')]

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
# Each line of working with an unknown must hold at the solution found here (a planted wrong number breaks the line).

SQ7 = sp.sqrt(7)
def env(**kw):
    return {k_: sp.nsimplify(v_) for k_, v_ in kw.items()}
KNOWN = {
    'rule 1 ex A': [env(x=11)], 'rule 1 ex B': [env(x=24)],
    'rule 2 ex B': [env(x=3, y=1)],                                   # a point on y = 2x - 5
    'rule 2 ex C': [env(x=3, y=5)],                                   # a point on y = -4/3 x + 9 other than the given (6, 1)
    'rule 3 ex A': [env(x=3, y=4)], 'rule 3 ex B': [env(x=4, y=7)], 'rule 3 ex C': [env(a=18, s=22)],
    'rule 3 ex D': [env(x=4, y=0), env(x=5, y=0)],                    # parallel lines: a point on each
    'rule 4 ex A': [env(x=8), env(x=-3)], 'rule 4 ex B': [env(x=R(3, 2)), env(x=-5)], 'rule 4 ex C': [env(x=3 + SQ7), env(x=3 - SQ7)],
    'rule 4 ex D': [env(x=4), env(x=1)],
    'rule 5 ex C': [env(a=7)], 'rule 6 ex B': [env(x=2)],
    'rule 7 ex A': [env(d=4)], 'rule 7 ex B': [env(r=2)], 'rule 7 ex C': [env(d=5)],
    'step 1 prob': [env(x=14)], 'step 1 sol': [env(x=14)], 'step 1 quick check': [env(x=3)],
    'step 2 sol': [env(x=6, y=5)],                                    # a point on y = 4/3 x - 3 other than the given (3, 1)
    'step 3 sol': [env(t=22, h=9)], 'step 3 quick check': [env(x=5, y=3)],
    'step 4 prob': [env(x=4), env(x=R(-2, 3))], 'step 4 sol': [env(x=4), env(x=R(-2, 3))], 'step 4 quick check': [env(x=-7), env(x=4)],
    'step 6 quick check': [env(x=6)], 'step 7 sol': [env(d=6)],
    'skill A1': [env(x=8)], 'skill A2': [env(x=15)], 'skill A3': [env(x=7)], 'skill B2': [env(x=0, y=9)], 'skill B4': [env(x=5, y=3)],
    'skill C1': [env(x=7), env(x=-5)], 'skill C2': [env(x=2), env(x=7)], 'skill C3': [env(x=3, a=2, b=-12)],
    'skill C4': [env(x=13), env(x=-1)], 'skill D4': [env(d=-4)],
    'skill E2': [env(x=3)], 'skill E3': [env(x=3, y=1, k=1)],                                  # the corner of the region; the point (3, k) on the boundary line
    'practice 1': [env(x=8)], 'practice 2': [env(x=4, y=3)], 'practice 4': [env(b=-2)], 'practice 5': [env(b=45, f=75)],
    'practice 6': [env(x=R(-5, 2), a=2, b=-3), env(x=4, a=2, b=-3)], 'practice 10': [env(d=7)],
    'challenge 1': [env(x=1, y=-1, k=-6), env(x=1, y=R(1, 3))],
    'challenge 2': [env(c=25, a=1, b=-10, x=5)], 'challenge 2 trap': [env(x=5)], 'challenge 3': [env(x=6), env(x=10)],
    'challenge 4': [env(t=2, a=-16, b=64)], 'challenge 4 trap': [env(t=2)], 'challenge 5': [env(x=4)],
    'challenge 6': [env(k=-6, x=3)], 'exit 1': [env(x=17)], 'exit 2': [env(x=1, y=R(1, 2))],
}
# Patterns, definitions and mistakes shown on purpose: read by a person, not computed.
EXPECTED_LEFT = [
    ('rule 4', 'x = -\\dfrac{b}{2a}'),
    ('mistake 2', 'x = 0'),                                              # a test value, checked as an inequality below
    ('step 1 trap', '4x - 1 = 3x + 4'),                                  # the mistake the trap describes
    ('practice 7', 'x = 0'),                                             # a test value, checked as an inequality below
]
EXPECTED_SKIPPED = [
    ('rule 2', 'm = \\dfrac{y_2 - y_1}{x_2 - x_1}'), ('rule 2', 'y = mx + b'), ('rule 2', 'y - y_1 = m(x - x_1)'),
    ('rule 4', '(x - p)(x - q) = 0'), ('rule 4', 'x = p'), ('rule 4', 'x = q'), ('rule 4', 'ax^2 + bx + c = 0'),
    ('rule 4', 'x = \\dfrac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}'), ('rule 4', 'y = ax^2 + bx + c'),
    ('rule 6', '(x^a)^b = x^{ab}'), ('rule 7', 'a_n = a_1 + (n - 1)d'), ('rule 7', 'a_n = a_1 \\cdot r^{\\,n - 1}'),
    ('step 2 rule', 'm = \\dfrac{y_2 - y_1}{x_2 - x_1}'), ('step 6 rule', '(x^a)^b = x^{ab}'),
    ('step 7 rule', 'a_n = a_1 + (n - 1)d'), ('step 7 rule', 'a_n = a_1 \\cdot r^{\\,n - 1}'), ('practice 6', 'ax^2 + bx + c = 0'),
]
# the line with a plus-or-minus sign: both roots must match
ok('rule 4 ex C: 3 plus or minus root 7 solves the equation and matches the formula',
   all(sp.simplify(sp.Rational(6, 2) + s_ * sp.sqrt(36 - 8) / 2 - (3 + s_ * SQ7)) == 0 and sp.expand((3 + s_ * SQ7) ** 2 - 6 * (3 + s_ * SQ7) + 2) == 0 for s_ in (1, -1)))
EXPECTED_SKIPPED.append(('rule 4 ex C', 'x = \\dfrac{6 \\pm \\sqrt{36 - 8}}{2} = 3 \\pm \\sqrt{7}'))
has('rule 4 ex C', RU, r'x = \dfrac{6 \pm \sqrt{36 - 8}}{2} = 3 \pm \sqrt{7}')

# Named values: y = ..., a_n = ..., and f(...) = ...
X, Y, T, A_, K_ = [LETTERS[c_] for c_ in 'xytak']
NAMED_VALUES = {
    ('rule 2 ex B', 'y'): [2 * X - 5], ('rule 2 ex C', 'y'): [R(3, 4) * X + 2, -R(4, 3) * X + 9],
    ('rule 3 ex A', 'y'): [4], ('rule 3 ex B', 'y'): [2 * X - 1, 7],
    ('rule 4 ex D', 'y'): [X**2 - 8 * X + 5, -11, X**2 - 2 * X - 3],
    ('step 2 sol', 'y'): [R(4, 3) * X - 3], ('step 3 quick check', 'y'): [3],
    ('skill B2', 'y'): [9], ('skill B3', 'y'): [-R(2, 5) * X + 1], ('skill B4', 'y'): [3], ('skill C3', 'y'): [2 * X**2 - 12 * X + 7],
    ('practice 2', 'y'): [-R(3, 4) * X + 6], ('practice 4', 'y'): [R(3, 4) * X - 2],
    ('challenge 6', 'y'): [2 * X + K_, X**2 - 4 * X + 3], ('exit 2', 'y'): [3 * X - 2, 3 * X - R(5, 2)],
    ('step 7 sol', 'a_4'): [23], ('step 7 sol', 'a_{10}'): [59], ('step 7 sol', 'a_1'): [5], ('step 7 sol', 'a_{25}'): [149],
    ('practice 10', 'a_3'): [17], ('practice 10', 'a_8'): [52],
    ('rule 5', 'f(a)'): [21], ('rule 5 ex C', 'f(a)'): [21],
    # the boundary lines of the three shaded figures, from the drawings (part 1)
    ('rule 8 ex A', 'y'): [sp.nsimplify(m_) * X + sp.nsimplify(b_) for m_, b_, up_, st_ in SYS_R],
    ('step 8 sol', 'y'): [sp.nsimplify(m_) * X + sp.nsimplify(b_) for m_, b_, up_, st_ in SYS_S],
    ('practice 11', 'y'): [sp.nsimplify(m_) * X + sp.nsimplify(b_) for m_, b_, up_, st_ in reversed(SYS_P)],
}
# each function as the question defines it; every value of it that the page prints is worked out from these
DEFS = {
    'rule 5 ex A': dict(f=3 * X**2 - 2 * X + 1), 'rule 5 ex B': dict(f=2 * X + 5, g=X**2 - 1), 'rule 5 ex C': dict(f=4 * X - 7),
    'rule 5 ex D': dict(f=X**2 + 3), 'step 5': dict(f=X**2 - 4 * X, g=3 * X + 2), 'step 5 quick check': dict(h=2 * X**2 - 3 * X),
    'skill D1': dict(f=5 - 3 * X), 'skill D2': dict(f=X**2 + 1, g=2 * X - 3), 'practice 3': dict(f=2 * X**2 - 5 * X + 3),
    'practice 9': dict(f=X**2 - 3, g=2 * X + 1), 'challenge 3': dict(f=3 * X + 1), 'challenge 4': dict(h=-16 * T**2 + 64 * T + 5),
    'exit 3': dict(f=X**2 - 2 * X),
}
def fvalue(label, name):
    grp = max((g_ for g_ in DEFS if label == g_ or label.startswith(g_ + ' ')), key=len)
    loc = dict(LETTERS)
    for nm_, ex_ in DEFS[grp].items():
        v_ = T if T in ex_.free_symbols else X
        loc[nm_] = sp.Lambda(v_, ex_)
    return parse_expr(name.replace(r'\cdot', '*'), local_dict=loc, transformations=standard_transformations)
for label, name, obj, f_ in NAMED:
    if re.match(r'[fgh]\(', name) and (label, name) not in (('rule 5', 'f(a)'), ('rule 5 ex C', 'f(a)')):
        NAMED_VALUES.setdefault((label, name), []).append(fvalue(label, name))
ok('every function on the sheet has its definition here', all(any(l_ == g_ or l_.startswith(g_ + ' ') for g_ in DEFS) for l_, n_, o_, f_ in NAMED if re.match(r'[fgh]\(', n_) and n_ != 'f(a)'))

# A line with x squared (a quadratic, or its factored form) must hold at every root, not just at one of them.
X2 = LETTERS['x']
for label_, f_ in EQUATIONS:
    envs_ = KNOWN.get(label_, [])
    if len(envs_) < 2:
        continue
    sides_ = [z_ for z_ in split_top(f_) if not is_name(z_)]
    try:
        d_ = sp.expand(to_obj(sides_[0]) - to_obj(sides_[-1]))
    except Skip:
        continue
    if d_.free_symbols <= {X2} and ('x^2' in f_ or sp.Poly(d_, X2).degree() >= 2):
        ok('%s: %s holds at every root' % (label_, f_), all(sp.simplify(d_.subs(X2, e_['x'])) == 0 for e_ in envs_ if 'x' in e_), [e_.get('x') for e_ in envs_])

# Every side of a line with function notation, such as f(g(3)) = f(8) = 21, is worked out from the definitions above.
def side_value(label, z_):
    z_ = z_.strip()
    if re.search(r'\b[fgh]\s*\(', z_):
        return fvalue(label, z_)
    return to_obj(z_)
for label_, name_, obj_, f_ in NAMED:
    if re.match(r'[fgh]\(', name_) and name_ != 'f(a)':
        vals_ = [side_value(label_, z_) for z_ in split_top(f_)]
        ok('%s: every side of %s agrees' % (label_, f_), all(same(vals_[0], v_) for v_ in vals_[1:]), [str(v_) for v_ in vals_])

# mistakes the sheet prints on purpose: still on the page, and still wrong
for lab_ in SHOWN_WRONG:
    ok('%s is printed as a mistake, and it is one' % lab_, lab_ in FAIL)
    while lab_ in FAIL: FAIL.remove(lab_)

left_ = settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES)
if '-list' in sys.argv:
    print('LEFT'); [print(repr(x_)) for x_ in left_]
    print('SKIPPED'); [print(repr(x_)) for x_ in SKIPPED]
lt4, ge_5, gt4, le5 = sp.Interval.open(-sp.oo, -4), sp.Interval(-5, sp.oo), sp.Interval.open(4, sp.oo), sp.Interval(-sp.oo, 5)
INEQ_SETS = {'rule 1': lt4, 'rule 1 ex C': lt4, 'mistake 2': ge_5, 'skill A4': gt4, 'practice 7': le5, 'practice 7 trap': le5,
             # where a point (1, k) or (4, k) is put into a system, each inequality leaves a set of values for k
             'step 8 quick check': [sp.Interval(-sp.oo, SYS_S[0][0] * 1 + SYS_S[0][1]), sp.Interval(SYS_S[1][0] * 1 + SYS_S[1][1], sp.oo)],
             'skill E4': [sp.Interval.open(4 - 1, sp.oo), sp.Interval.open(-sp.oo, 6)]}
INEQ_SHOWN_WRONG = [('practice 7 trap', 'x \\ge 5')]                 # the misreading that gives choice B
INEQ_FALSE = [('rule 8 ex B', '0 > -2(0) + 2'), ('skill E1', '5 < 5')]  # tests that the sheet reports as false
INEQ_COUNT = 63
# Half-planes (inequalities in x and y). For a figure, the system is the one read back from the drawing in part 1.
def plane(sys_):
    return [(sp.Gt if strict else sp.Ge)(LETTERS['y'], sp.nsimplify(m_) * LETTERS['x'] + sp.nsimplify(b_)) if above else (sp.Lt if strict else sp.Le)(LETTERS['y'], sp.nsimplify(m_) * LETTERS['x'] + sp.nsimplify(b_))
            for m_, b_, above, strict in sys_]
GRID = [sp.Rational(v_, 2) for v_ in range(-18, 19)]
def truth(rel_):
    fn_ = sp.lambdify((LETTERS['x'], LETTERS['y']), rel_.lhs - rel_.rhs)
    strict_ = isinstance(rel_, (sp.Gt, sp.Lt)); up_ = isinstance(rel_, (sp.Gt, sp.Ge))
    out = []
    for px in GRID:
        for py in GRID:
            d_ = fn_(px, py)
            out.append((d_ > 0 if strict_ else d_ >= 0) if up_ else (d_ < 0 if strict_ else d_ <= 0))
    return tuple(out)
_TRUTH = {}
def same_side(r1, r2):
    """Two inequalities describe the same half-plane: they agree at every point of a grid of whole and half numbers."""
    for r_ in (r1, r2):
        if r_ not in _TRUTH: _TRUTH[r_] = truth(r_)
    return _TRUTH[r1] == _TRUTH[r2]
XL, YL = LETTERS['x'], LETTERS['y']
INEQ_PLANE = {
    'rule 8 ex A': plane(SYS_R), 'step 8 sol': plane(SYS_S), 'step 8 quick check': plane(SYS_S), 'practice 11': plane(SYS_P),
    'rule 8 ex D': [sp.Lt(2 * XL + 3 * YL, 12), sp.Le(XL - 2 * YL, 6)], 'mistake 8': [sp.Le(XL - 2 * YL, 6)],
    'skill E1': plane(sysE1), 'skill E2': [sp.Le(YL, XL + 5), sp.Ge(YL, 3 * XL - 1)], 'skill E3': [sp.Gt(4 * XL - 2 * YL, 10)], 'skill E4': plane(sysE4[:1]),
}
INEQ_PLANE_SEEN, INEQ_SIGNS = [], []
EXPECTED_SIGNS = [('rule 8', '\\le'), ('rule 8', '\\ge'), ('rule 8', '&lt;'), ('rule 8', '&gt;'), ('rule 8', 'y >'), ('rule 8', 'y \\ge'), ('rule 8', 'y <'), ('rule 8', 'y \\le'),
                  ('step 8 rule', '\\le'), ('step 8 rule', '\\ge'), ('step 8 rule', '&lt;'), ('step 8 rule', '&gt;'),
                  ('practice 11 trap', '&lt;'), ('practice 11 trap', '&gt;'), ('practice 11 trap', '\\le'), ('practice 11 trap', '\\ge')]
ok('the grid test tells half-planes apart', same_side(sp.Lt(2 * XL + 3 * YL, 12), sp.Lt(YL, -sp.Rational(2, 3) * XL + 4)) and not same_side(sp.Lt(YL, XL), sp.Le(YL, XL)) and not same_side(sp.Lt(YL, XL), sp.Gt(YL, XL))
   and not same_side(sp.Le(YL, XL + 2), sp.Le(YL, XL + 3)) and not same_side(sp.Le(YL, XL / 2 - 3), sp.Le(YL, XL / 3 - 3)) and same_side(sp.Le(XL - 2 * YL, 6), sp.Ge(YL, XL / 2 - 3)))

# ───────────────────────── 3. every inequality printed on the sheet ─────────────────────────
# A line of working with x must have exactly the solution set found here; a line with numbers only must be true.
XR = sp.Symbol('xr', real=True)
REL = [(r'\le', sp.Le), (r'\ge', sp.Ge), ('&lt;', sp.Lt), ('&gt;', sp.Gt), ('<', sp.Lt), ('>', sp.Gt)]
INEQ_SEEN = []
def check_inequalities(label, s):
    for f_ in formulas(s):
        if '=' in f_:
            continue
        hit = [(t_, op_) for t_, op_ in REL if t_ in f_]
        if not hit:
            continue
        t_, op_ = hit[0]
        lhs, rhs = f_.split(t_)
        if not lhs.strip() or not rhs.strip():                           # a sign named on its own, or the start of a pattern such as "y >"
            INEQ_SIGNS.append((label, f_)); continue
        try:
            a_, b_ = [to_obj(z_.strip()) for z_ in (lhs, rhs)]
        except Skip:
            ok('%s: the inequality %s can be read' % (label, f_), False); continue
        INEQ_SEEN.append((label, f_))
        if (label, f_) in INEQ_SHOWN_WRONG:
            continue
        letters_ = (a_ - b_).free_symbols
        if not letters_:
            if (label, f_) in INEQ_FALSE:
                ok('%s: %s is false, as the sheet says' % (label, f_), not bool(op_(a_, b_)), f_)
            else:
                ok('%s: %s is true' % (label, f_), bool(op_(a_, b_)), f_)
            continue
        if letters_ == {LETTERS['x'], LETTERS['y']}:                      # a half-plane: it must be one of those worked out for this piece of text
            INEQ_PLANE_SEEN.append((label, f_))
            ok('%s: %s is a half-plane of the system worked out here' % (label, f_), any(same_side(op_(a_, b_), w_) for w_ in INEQ_PLANE.get(label, [])), f_)
            continue
        if len(letters_) != 1:
            ok('%s: the inequality %s can be read' % (label, f_), False); continue
        v_ = list(letters_)[0]
        rel_ = op_(a_.subs(v_, XR), b_.subs(v_, XR))
        want = INEQ_SETS.get(label)
        got = sp.solve_univariate_inequality(rel_, XR, relational=False)
        ok('%s: %s has the solution set %s' % (label, f_, want), want is not None and got in (want if isinstance(want, list) else [want]), got)
for label_, text_ in rule_segments():
    check_inequalities(label_, text_)
for si_, sec_ in enumerate(FL):
    for ii_, it_ in enumerate(sec_['items']):
        check_inequalities('skill %s%d' % (SEC[si_], ii_ + 1), it_['q'] + ' ' + it_['exp'])
for k_, q_ in enumerate(G, 1):
    check_inequalities('practice %d' % k_, q_['stem'] + ' ' + q_['sol'])
    check_inequalities('practice %d trap' % k_, q_['trap'])
for k_, s_ in enumerate(S, 1):
    for key_ in ('rule', 'say', 'prob', 'sol', 'trap'):
        check_inequalities('step %d %s' % (k_, key_), s_[key_])
    check_inequalities('step %d quick check' % k_, s_['micro']['q'] + ' ' + s_['micro']['exp'])
for k_, q_ in enumerate(C, 1):
    check_inequalities('challenge %d' % k_, q_['stem'] + ' ' + q_['sol'] + ' ' + q_['trap'])
for k_, q_ in enumerate(E, 1):
    check_inequalities('exit %d' % k_, q_['q'] + ' ' + q_['exp'])
ok('%d inequalities read, %d of them mistakes shown on purpose' % (INEQ_COUNT, len(INEQ_SHOWN_WRONG)), len(INEQ_SEEN) == INEQ_COUNT and all(w_ in INEQ_SEEN for w_ in INEQ_SHOWN_WRONG), len(INEQ_SEEN))
ok('the two tests reported as false are still on the page', all(w_ in INEQ_SEEN for w_ in INEQ_FALSE))
ok('the inequality signs named on their own are the %d listed' % len(EXPECTED_SIGNS), sorted(INEQ_SIGNS) == sorted(EXPECTED_SIGNS), sorted(set(INEQ_SIGNS) ^ set(EXPECTED_SIGNS)))
# every half-plane worked out above is printed in its piece of text, so that each system on the page is complete
for label_, wants_ in INEQ_PLANE.items():
    seen_ = [f_ for l_, f_ in INEQ_PLANE_SEEN if l_ == label_]
    def rel_of(f_):
        t_, op_ = next((t_, op_) for t_, op_ in REL if t_ in f_)
        return op_(*[to_obj(z_.strip()) for z_ in f_.split(t_)])
    ok('%s: each inequality of its system is printed' % label_, all(any(same_side(rel_of(f_), w_) for f_ in seen_) for w_ in wants_), seen_)
# the sentences that put a point into a system: the numbers are the point's own coordinates
has('rule 8 ex B', RU, 'The point $(3, 1)$ is in the shaded region: $1 \\le 3 + 2$ is true, and $1 > -2(3) + 2$ is true, because the right side is $-4$',
    'The origin is not in it: $0 > -2(0) + 2$ is false, because the right side is $2$')
has('rule 8 ex C', RU, 'The point $(1, 3)$ is on the solid line, because $3 = 1 + 2$, and it is above the dashed line, so it is a solution',
    'The point $(2, -2)$ is on the dashed line, because $-2(2) + 2 = -2$, so it is not a solution')
has('rule 8 ex A', RU, 'The line $y = x + 2$ is solid, and the solutions are on it or below it. The line $y = -2x + 2$ is dashed, and the solutions are above it')
has('rule 8 ex D', RU, 'The line is dashed, and the solutions are below it', 'then divide by $-2$ and reverse the sign', 'The line is solid, and the solutions are on it or above it')
has('rule 8', RU, 'Draw the line solid for $\\le$ or $\\ge$, and dashed for $&lt;$ or $&gt;$', '$y >$ or $y \\ge$ means the side above the line, and $y <$ or $y \\le$ means the side below it',
    'it is a solution only when that line is solid', 'the solutions are the points in the overlap of the shaded sides')
has('mistake 8', RU, 'Solving for $y$ divides by $-2$, which reverses the sign', 'The solutions are on the line or above it', '$(0, 0)$ gives $0 \\le 6$, which is true, and $(0, 0)$ is above the line')
has('step 8', S[7]['sol'], 'The origin is in the shaded region. For the first line, $0 \\le -0 + 4$ is true, so the inequality is $y \\le -x + 4$. For the second, $0 \\ge 0 - 2$ is true, so the inequality is $y \\ge x - 2$',
    'Both lines are solid, so both signs include', 'the $y$-intercept is $4$', 'the $y$-intercept is $-2$')
has('skill E1', FL[4]['items'][0]['exp'], 'Only $(1, 2)$ works: $2 < 3$ and $2 \\ge 2$ are both true', 'The points $(0, 0)$ and $(3, -1)$ fail the second inequality, and $(2, 5)$ is on the dashed line, because $5 < 5$ is false')
has('skill E3', FL[4]['items'][2]['exp'], 'a dashed line, with the solutions below it')
has('skill E4', FL[4]['items'][3]['exp'], 'The whole numbers between them are $4$ and $5$')
has('practice 11', G[10]['sol'], '$0 > 2(0) - 1$ is true, and the line is dashed, so $y > 2x - 1$', '$0 \\le -\\dfrac{1}{2}(0) + 4$ is true, and the line is solid, so $y \\le -\\dfrac{1}{2}x + 4$',
    'a shaded region that contains the origin', 'the $y$-intercept is $-1$', 'the $y$-intercept is $4$')
has('step 8 quick check', S[7]['micro']['exp'], 'The greatest possible value is $%s$' % S[7]['micro']['accept'][0])
# the points that each question and its solution name are the ones marked on its figure, and the alt text says the same
pt_ = lambda p_: '(%d, %d)' % p_
has('step 8', S[7]['prob'], 'One boundary line passes through $%s$ and $%s$. The other passes through $%s$ and $%s$. Both lines are solid' % tuple(pt_(p_) for p_ in pts_s))
has('step 8', S[7]['sol'], 'a solid line through $%s$ and $%s$, a solid line through $%s$ and $%s$, and the shaded region between them' % tuple(pt_(p_) for p_ in pts_s))
dash_, solid_ = (pts_p[0], pts_p[1]), (pts_p[2], pts_p[1])
has('practice 11', G[10]['stem'], 'The dashed boundary line passes through $%s$ and $%s$. The solid boundary line passes through $%s$ and $%s$' % tuple(pt_(p_) for p_ in dash_ + solid_))
has('practice 11', G[10]['sol'], 'a dashed line through $%s$ and $%s$, a solid line through $%s$ and $%s$' % tuple(pt_(p_) for p_ in dash_ + solid_))
line_ = lambda m_, b_: 'y = %sx %s %d' % ({1: '', -1: '-'}.get(m_, str(m_)), '+' if b_ > 0 else '-', abs(b_))
ok('r_ineq: the alt text names the two lines, the point where they cross and the point inside',
   B.FIGS['r_ineq']['alt'] == 'the solid line %s and the dashed line %s, which cross at (0, 2). The region below the solid line and above the dashed line is shaded, and it contains the point %s'
   % (line_(*SYS_R[0][:2]), line_(*SYS_R[1][:2]), pt_(pts_r[0])) and SYS_R[0][1] == SYS_R[1][1] == 2 and SYS_R[0][2:] == (False, False) and SYS_R[1][2:] == (True, True), B.FIGS['r_ineq']['alt'])
ok('s8: the alt text names the four points, the point where the lines cross and the shaded side',
   B.FIGS['s8']['alt'] == 'two solid lines, one through %s and %s and one through %s and %s, which cross at (3, 1). The region to the left of that point, between the two lines, is shaded, and it contains the origin'
   % tuple(pt_(p_) for p_ in pts_s) and SYS_S[0][0] * 3 + SYS_S[0][1] == 1 == SYS_S[1][0] * 3 + SYS_S[1][1] and all(p_[0] <= 3 for p_ in B.FIGS['s8']['poly']), B.FIGS['s8']['alt'])
ok('p11: the alt text names the points on each line and the shaded side',
   B.FIGS['p11']['alt'] == 'a dashed line through %s and %s and a solid line through %s and %s. The region to the left of %s, above the dashed line and below the solid line, is shaded, and it contains the origin'
   % tuple(pt_(p_) for p_ in dash_ + solid_ + (pts_p[1],)) and all(p_[0] <= pts_p[1][0] for p_ in B.FIGS['p11']['poly']) and SYS_P[1][2:] == (True, True) and SYS_P[0][2:] == (False, False), B.FIGS['p11']['alt'])
# each worked step is named after its rule, and the unstarred rules come last
names_ = re.findall(r'<span class="rtag">(?:<span class="star">&#9733;</span>)?Rule (\d+)</span><span class="rname">(.*?)</span>', RU)
ok('8 rules, each with a worked step of the same name; rules 6 to 8 are the unstarred ones', [s_['name'] for s_ in S] == ['Rule %s: %s' % nm_ for nm_ in names_] and [nm_[0] for nm_ in names_] == [str(k_) for k_ in range(1, 9)]
   and [s_['ess'] for s_ in S] == [True] * 5 + [False] * 3 and B.LAST_STARRED_STEP_INDEX == 4 and len(re.findall(r'<div class="ref-rule ess">', RU)) == 5 and len(re.findall(r'Common mistake \d+</span>', RU)) == 8, names_)
ok('11 practice questions (key %s), 6 challenge questions, 3 exit questions, 5 Skill Practice sections of 4' % ''.join('ABCD'[q_['correct']] for q_ in G),
   (len(G), len(C), len(E)) == (11, 6, 3) and [len(sec_['items']) for sec_ in FL] == [4] * 5 and ''.join('ABCD'[q_['correct']] for q_ in G) == 'DBCBCCADCBA'
   and [sec_['sec'] for sec_ in FL][4] == 'E. Systems of inequalities' and [q_['diff'] for q_ in G][-3:] == ['Medium-hard'] * 3)
has('practice 11 trap', G[10]['trap'], 'Choice B shades the side of the dashed line that does not contain the origin', 'Choice C switches which line is dashed', 'Choice D reverses both signs')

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
RULE_GIVENS = {}
# Numbers in sentences, each with what it stands for, worked out here. A printed number must equal one of these.
E_ = lambda *pairs: list(pairs)
EXTRA_NUMBERS = {
    'rule 1 ex B': E_((sp.ilcm(4, 6), 'the common denominator of x/4 and x/6')),
    'rule 1 ex C': E_((8, 'the constant subtracted from -3x + 8'), (3, 'dividing by -3'), (2, 'the sample expression x + 2')),
    'rule 2': E_((3, 'perpendicular slopes 3/4 and -4/3'), (4, 'perpendicular slopes 3/4 and -4/3')),
    'rule 2 ex B': E_((2, 'the slope of y = 2x - 5')),
    'rule 3 ex C': E_((9, 'price of one kind of ticket'), (6, 'price of the other kind')),
    'rule 3 ex D': E_((sp.igcd(3, 6), 'dividing 3x - 6y = 12 by 3')),
    'rule 4': E_((0, 'set one side equal to 0')),
    'rule 4 ex C': E_((3, 'checked by hand above'), (6, 'checked by hand above'), (7, 'checked by hand above'), (8, '4ac = 4(1)(2)'), (36, '(-6)^2')),
    'rule 5': E_((3, 'the sample input in f(3)'), (1, 'the sample expression x + 1')),
    'rule 7': E_((1, 'n - 1 in the formulas')),
    'rule 7 ex A': E_((7 + 4, 'second term of 7, 11, 15'), (7 + 8, 'third term'), (20, 'the term asked for: 7 + 19(4) = 83')),
    'rule 7 ex B': E_((3 * 2, 'second term of 3, 6, 12'), (3 * 4, 'third term'), (8, 'the term asked for: 3 * 2^7 = 384')),
    'rule 8': E_((0, 'the test point (0, 0)')),
    'rule 8 ex B': E_((-2 * 3 + 2, 'the right side of the second inequality at x = 3: -4')),
    'rule 7 ex C': E_((3, 'third term index'), (7, 'seventh term index'), (34 - 14, 'four steps add 20'), (34, 'the seventh term, given')),
    'mistake 1': E_((5, 'the constant in 5 - 2(x - 3)'), (2, 'the coefficient'), (3, 'the constant inside'), (6, '-2 * -3')),
    'mistake 3': E_((1, 'point (1, 2)'), (5, 'point (5, 10)'), (10, 'point (5, 10)')),
    'mistake 4': E_((2, 'slope 2/5'), (5, 'slope 2/5')),
    'step 1': E_((sp.ilcm(3, 2), 'multiply both sides by the common denominator')),
    'step 7': E_((5 + 25 * 6, 'the 25th term with 25 steps, the trap: 155')),
    'skill A4': E_((5, 'the least integer greater than 4'), (2, 'the coefficient -2x')),
    'skill E2': E_((3 + 5, 'the y-coordinate of the corner, x + 5 at x = 3')),
    'skill E4': E_((5, 'the greater of the two whole numbers between 3 and 6')),
    'practice 7': E_((0, 'the test value x = 0')),
    'challenge 1': E_((2, 'the multiplier 3/2')),
    'exit 1': E_((sp.solve(sp.Eq(3 * LETTERS['x'] - 4, 2 * LETTERS['x'] + 5))[0], 'multiplying only the x by 3: 3x - 4 = 2x + 5 gives 9')),
    'exit 2': E_((3, 'the slope of both lines')),
    'exit 3': E_(((5**2 - 2*5) - ((-1)**2 - 2*(-1)), 'f(5) - f(-1)')),
}
ok('rule 4 ex C: 8 is 4ac and 36 is b squared', 4 * 1 * 2 == 8 and (-6)**2 == 36)
EXTRA_NUMBERS = {g_: ' '.join(str(abs(int(v_))) for v_, why_ in pairs_) for g_, pairs_ in EXTRA_NUMBERS.items()}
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
# Givens that a solution uses without printing them again. The recomputation in part 1 works from these same numbers,
# so the question must still print them exactly.
NOT_ECHOED = [('step 2', '(-3, 4)'), ('step 2', '(5, -2)'), ('step 2', '(3, 1)'), ('step 6', '\\dfrac{(3a^2b)^3}{9a^4b^5}'), ('step 7', '4'),
              ('step 2 quick check', '(-1, 2)'), ('step 2 quick check', '(7, 8)'), ('step 5 quick check', 'h(-3) ='),
              ('step 7 quick check', '5, 15, 45, \\ldots'), ('skill B1', '(2, -3)'), ('skill B1', '(8, 9)'), ('skill D1', 'f(-4) ='),
              ('skill D2', 'f(g(4)) ='), ('skill D3', '16^{3/4} ='), ('skill D4', '50, 46, 42, \\ldots'),
              ('practice 8', '\\dfrac{(2x^3y)^4}{8x^5y^6}'), ('exit 3', 'f(5) - f(-1)')]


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

# ───────────────────────── 6. answer choices: the key, and each wrong choice against the mistake the sheet names ─────────────────────────
xs = LETTERS['x']; ys = LETTERS['y']
a1_ = 17 - 2 * R(52 - 17, 5)                                             # practice 10: first term
CHOICES = [
    ('practice 1', G[0], 4 * 8, {'B': 8, 'C': 2 * 8, 'A': 4 * R(7 - 9, 2)}),                        # x, 2x, and 2x = 7 - 9 from a sign slip
    ('practice 2', G[1], -R(3, 4), {'D': R(24, 4), 'C': R(3, 4), 'A': -R(4, 3)}),                   # y-intercept, sign dropped, upside down
    ('practice 3', G[2], 2 * 9 + 15 + 3, {'B': 2 * 9 - 15 + 3, 'A': 2 * (-9) - 15 + 3, 'D': (2 * -3)**2 + 15 + 3}),
    ('practice 5', G[4], 75, {'A': 120 - 75, 'B': R(120, 2), 'D': R(2040, 20)}),
    ('practice 6', G[5], R(3, 2), {'A': R(-20, 2), 'D': 4 + R(5, 2), 'B': -R(3, 2)}),
    ('practice 8', G[7], 2 * xs**7 / ys**2, {'A': R(8, 8) * xs**7 / ys**2, 'B': 2 * xs**(3 + 4) / xs**5 / ys**2}),
    ('practice 9', G[8], (2 * xs + 1)**2 - 3, {'A': 2 * (xs**2 - 3) + 1, 'B': (2 * xs)**2 + 1 - 3, 'D': (xs**2 - 3) * (2 * xs + 1)}),
    ('practice 10', G[9], a1_ + 19 * 7, {'D': a1_ + 20 * 7, 'A': a1_ + 18 * 7, 'C': 20 * 7}),
    ('challenge 1', C[0], -6, {}),
    ('challenge 2', C[1], 25, {'B': 5, 'A': -25}),
    ('challenge 3', C[2], 31, {}),
    ('challenge 4', C[3], -16 * 4 + 128 + 5, {'D': 64 + 128 + 5}),
    ('challenge 5', C[4], 4, {'D': sp.solve(sp.Eq(xs + 3 + xs, 15))[0], 'C': sp.solve(sp.Eq(3 * xs, 15))[0]}),
    ('challenge 6', C[5], -6, {}),
]
for label_, q_, v_, others_ in CHOICES:
    mc(label_ + ' choices', q_['options'], q_['correct'], v_, others=others_)
mc('exit 1 choices', E[0]['opts'], E[0]['correct'], 17, others={'C': 9})
mc('exit 3 choices', E[2]['opts'], E[2]['correct'], 12, others={'D': 15 + 3})
# choices written as lines or as inequalities
rhs_ = lambda o_: to_obj(formulas(o_)[0].split('=')[1])
p4_ = [rhs_(o_) for o_ in G[3]['options']]
ok('practice 4: keyed line passes through (0, -2) and (4, 1)', [p4_[G[3]['correct']].subs(xs, v_) for v_ in (0, 4)] == [-2, 1])
ok('practice 4: no other choice passes through both points', all([o_.subs(xs, v_) for v_ in (0, 4)] != [-2, 1] for k_, o_ in enumerate(p4_) if k_ != G[3]['correct']))
ok('practice 4: choice A has the slope upside down', sp.expand(p4_[0] - (R(4, 3) * xs - 2)) == 0)
def iset(o_):
    f_ = formulas(o_)[0]
    t_, op_ = next((t_, op_) for t_, op_ in REL if t_ in f_)
    a_, b_ = [to_obj(z_.strip()).subs(xs, XR) for z_ in f_.split(t_)]
    return sp.solve_univariate_inequality(op_(a_, b_), XR, relational=False)
p7_ = [iset(o_) for o_ in G[6]['options']]
ok('practice 7: the keyed choice is the solution set of 7 - 3x >= 2x - 18, and no other is',
   [s_ == sp.solve_univariate_inequality(7 - 3 * XR >= 2 * XR - 18, XR, relational=False) for s_ in p7_] == [k_ == G[6]['correct'] for k_ in range(4)])
ok('practice 7: choice B is 5 >= x read backwards', p7_[1] == sp.Interval(5, sp.oo))
def two_planes(o_):
    out_ = []
    for f_ in formulas(o_):
        t_, op_ = next((t_, op_) for t_, op_ in REL if t_ in f_)
        out_.append(op_(*[to_obj(z_.strip()) for z_ in f_.split(t_)]))
    return out_
p11_ = [two_planes(o_) for o_ in G[10]['options']]; d11_, s11_ = plane(SYS_P)[1], plane(SYS_P)[0]         # the dashed half-plane, then the solid one
match_ = lambda pair_, want_: len(pair_) == 2 and all(same_side(a_, b_) for a_, b_ in zip(pair_, want_))
ok('practice 11: the keyed choice is the system read from the figure, and no other choice is', [match_(o_, (d11_, s11_)) for o_ in p11_] == [k_ == G[10]['correct'] for k_ in range(4)])
ok('practice 11: choice B has the dashed inequality reversed', match_(p11_[1], (sp.Lt(d11_.lhs, d11_.rhs), s11_)))
ok('practice 11: choice C makes the dashed line solid and the solid line dashed', match_(p11_[2], (sp.Ge(d11_.lhs, d11_.rhs), sp.Lt(s11_.lhs, s11_.rhs))))
ok('practice 11: choice D reverses both signs', match_(p11_[3], (sp.Lt(d11_.lhs, d11_.rhs), sp.Ge(s11_.lhs, s11_.rhs))))
def line_slope(o_):
    f_ = formulas(o_)[0]; l_, r_ = [to_obj(z_) for z_ in f_.split('=')]
    sol_ = sp.solve(sp.Eq(l_, r_), ys)
    return sp.diff(sol_[0], xs)
e2_ = [line_slope(o_) for o_ in E[1]['opts']]
ok('exit 2: only the keyed choice has slope 3', [s_ == 3 for s_ in e2_] == [k_ == E[1]['correct'] for k_ in range(4)], e2_)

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
