#!/usr/bin/env python3
"""Answer-key recomputations for ACT Math: Algebra and Functions (needs sympy).
Run: python3 verify_act_algebra_functions.py  -> prints the number of checks; exits non-zero on a failure.
Imports build_act_algebra_functions.py (keep the two files together). Each answer is worked out
again here from the question's own numbers, then compared with what the builder stores."""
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
assert len(F) == len(want) == 16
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
print(n, 'checks passed')
