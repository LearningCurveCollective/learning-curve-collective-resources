#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math sheet Exponents and Exponential Models (needs sympy).
Run: python3 verify_exponents.py   -> prints the number of checks; exits non-zero on any failure.

Every answer in the sheet is recomputed here from the question itself, then compared with what
build_exponents.py stores: the accepted grid-in forms, the index of the correct choice, and the
choice strings (so the two files cannot drift apart without this script noticing). Each
multiple-choice item is also checked to have one correct choice and three that are not."""
import os, sys
from fractions import Fraction as F
from sympy import symbols, Rational as R, sqrt, root, simplify, solve, Eq, Integer, powsimp, expand, factorint, nsimplify

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_exponents as B

n_checks = 0
def ok(cond, what):
    global n_checks
    n_checks += 1
    assert bool(cond), 'FAILED: ' + what

x, y, t, n, k, a, b, p, q, m = symbols('x y t n k a b p q m', positive=True)
def same(e1, e2): return simplify(e1 - e2) == 0

def val(s):
    """A typed answer as an exact fraction: '1/9', '.111', '6400.00'."""
    s = s.strip()
    if '/' in s:
        u, v = s.split('/'); return F(u) / F(v)
    return F(s if not s.startswith('.') else '0' + s)

def grid(item, true, what):
    """First accepted form is exact; every other form is exact or a 3-or-more-place truncation or rounding."""
    acc = item['accept']; true = F(str(true)) if not isinstance(true, F) else true
    ok(val(acc[0]) == true, what + ': first accepted form ' + acc[0])
    for s in acc[1:]:
        ok(abs(val(s) - true) < F(11, 10000) and ('.' in s or val(s) == true), what + ': accepted form ' + s)

def mc(item, values, true, strings, what, key='opts'):
    """`values` are the four choices as sympy objects (or numbers); exactly one equals `true`."""
    ok(item[key] == strings, what + ': choice strings match the builder')
    hits = [i for i, v in enumerate(values) if simplify(v - true) == 0]
    ok(len(hits) == 1, what + ': one correct choice (found %d)' % len(hits))
    ok(item['correct'] == hits[0], what + ': the builder marks choice %d' % hits[0])

def mc_test(item, flags, strings, what, key='opts'):
    """For choices that are models: `flags` says which choices pass the test; one should."""
    ok(item[key] == strings, what + ': choice strings match the builder')
    ok(flags.count(True) == 1, what + ': one correct choice')
    ok(item['correct'] == flags.index(True), what + ': the builder marks choice %d' % flags.index(True))

# ---------------- RULES (examples, formula rows, notes, common mistakes)
ok(same(x**7 * x**5, x**12) and same((3*x**4)**2, 9*x**8) and same(12*x**9 / (4*x**3), 3*x**6), 'R1 examples')
ok(same(x**2 * x**3, x**5) and same((x**2)**3, x**6) and not same((a + b)**2, a**2 + b**2), 'R1 why and note')
ok(R(4)**-2 == R(1, 16) and same(x**3 * y**-2 / x**-1, x**4 / y**2) and R(2, 5)**-2 == R(25, 4), 'R2 examples')
ok([R(2)**e for e in (3, 2, 1, 0, -1, -2)] == [8, 4, 2, 1, R(1, 2), R(1, 4)] and (-2)**4 == 16 and (-2)**3 == -8 and -2**4 == -16, 'R2 rows')
ok(same(x**3 / x**-1, x**4), 'R2 note')
ok(Integer(27)**R(2, 3) == 9 and root(27, 3) == 3 and same(root(x**3, 4), x**R(3, 4)) and same(sqrt(x**5), x**R(5, 2)), 'R3 A, B')
ok(same((x**6 * y**10)**R(1, 2), x**3 * y**5) and Integer(16)**R(-3, 4) == R(1, 8) and Integer(16)**R(3, 4) == 8, 'R3 C, D')
ok([2**e for e in (2, 3, 4, 5, 6)] == [4, 8, 16, 32, 64] and [3**2, 3**3, 3**4, 5**2, 5**3] == [9, 27, 81, 25, 125], 'R4 powers')
ok(solve(Eq(2*x, 12), x) == [6] and 9**6 == 27**4 and 3 * 3**5 == 3**6 and 5 * 5**4 == 5**5, 'R4 A, B, row')
ok(R(3)**-4 == R(9)**-2 and solve(Eq(p**-2, R(3)**-4), p) == [9] and 2**3 * 2**3 == 2**6 and 2**3 + 2**3 == 2**4, 'R4 C, note')
ok(F('1.03')**2 == F('1.0609') and 800 * F('1.0609') == F('848.72') and 1 - F('0.12') == F('0.88'), 'R5 A, B, C')
ok(F('0.6') / 100 == F('0.006') and 1 + F('0.006') == F('1.006') and 1 - F('0.006') == F('0.994') and F(4, 100) == F('0.04') and F('0.4') / 100 == F('0.004'), 'R5 rows, note')
ok([(F(s) - 1) * 100 for s in ('1.03', '1.3', '1.003')] == [3, 30, F('0.3')] and (1 - F('0.97')) * 100 == 3, 'R6 factor to rate')
ok((F('1.035') - 1) * 100 == F('3.5') and 1 - F('0.91') == F('0.09'), 'R6 A, B')
ok([80 * F(3, 2)**i for i in range(4)] == [80, 120, 180, 270] and F(120, 80) == F(180, 120) == F(270, 180) == F(3, 2), 'R6 C table')
ok(50 * 2**(12 // 4) == 400 and 12 % 4 == 0, 'R6 D')
ok([200 * F(3, 2)**i for i in range(3)] == [200, 300, 450], 'R6 figure points')
ok(100 + 50 * 0 == 100 * F(3, 2)**0 == 100 and 100 * 1.5**5 > 100 + 50 * 5, 'R6 linear and exponential figure')
RU = B.RULES
def has(text, what):
    """The page prints this piece of text exactly once in the rules tab (so a recomputation below is about what the page says)."""
    ok(RU.count(text) == 1, what + ': the rules tab prints ' + text)
has(r"$160$ milligrams of a substance that has a half-life of $6$ years", 'R7 A givens'); has(r"A(t) = 160\left(\dfrac{1}{2}\right)^{\frac{t}{6}}", 'R7 A model')
has(r"After $18$ years, $3$ half-lives have passed, so $A = 160\left(\dfrac{1}{2}\right)^3 = 20$ milligrams", 'R7 A result')
ok(F(18, 6) == 3 and 160 * F(1, 2)**3 == 20, 'R7 A')
ok("return 160 * Math.pow(0.5, x / 6)" in B.FIGS_JS and all(("x: %d, y: %d, label: '(%d, %d)'" % (6 * i, 160 // 2**i, 6 * i, 160 // 2**i)) in B.FIGS_JS for i in range(4))
   and [160 * F(1, 2)**i for i in range(4)] == [160, 80, 40, 20], 'R7 figure: the curve of Example A and its four labeled points')
ok("(0, 160) and passes through (6, 80), (12, 40) and (18, 20): every 6 years" in B.FIGS_JS and "text: 'half remains every 6 years'" in B.FIGS_JS, 'R7 figure: alt text and label')
has(r"$12{,}000$ residents, and its population grows by $20\%$ every $5$ years", 'R7 B givens'); has(r"P(t) = 12{,}000(1.2)^{\frac{t}{5}}", 'R7 B model')
has(r"After $10$ years, $2$ periods have passed, so $P = 12{,}000(1.2)^2 = 17{,}280$ residents", 'R7 B result')
ok(1 + F(20, 100) == F('1.2') and F(10, 5) == 2 and 12000 * F('1.2')**2 == 17280, 'R7 B')
has(r"An investment of $\$6{,}000$ earns $6\%$ annual interest, compounded monthly", 'R7 C givens'); has(r"\dfrac{6\%}{12} = 0.5\%", 'R7 C monthly rate')
has(r"so $A = 6{,}000(1.005)^{12t}$. After $1$ year, $A = 6{,}000(1.005)^{12}$, which is about $\$6{,}370.07$. One increase of $6\%$ would give $\$6{,}360$", 'R7 C model and result')
ok(F(6, 12) == F('0.5') and 1 + F('0.5') / 100 == F('1.005') and round(6000 * F('1.005')**12, 2) == F('6370.07') and 6000 * F('1.06') == 6360 and F('6370.07') > 6360, 'R7 C')
has(r"$y = 700(1.03)^{2t}$, with $t$ in years: the exponent $2t$ counts half years, so the quantity grows by $3\%$ every $6$ months", 'R7 D text')
ok((F('1.03') - 1) * 100 == 3 and F(12, 2) == 6, 'R7 D')
has(r"annually: $n = 1$, &nbsp; semiannually: $n = 2$, &nbsp; quarterly: $n = 4$, &nbsp; monthly: $n = 12$", 'R7 compounding words')
ok([12 // 12, 12 // 6, 12 // 3, 12 // 1] == [1, 2, 4, 12], 'R7 compounding words: periods in a year of 12 months')
P0, r_, d_, h_, k_, n_ = symbols('P0 r d h k n_', positive=True)
ok(same((P0 * 2**(t / d_)).subs(t, d_), 2 * P0) and same((P0 * R(1, 2)**(t / h_)).subs(t, h_), P0 / 2) and same((P0 * (1 + r_)**(t / k_)).subs(t, k_), P0 * (1 + r_))
   and same((P0 * (1 + r_ / n_)**(n_ * t)).subs(t, 1 / n_), P0 * (1 + r_ / n_)) and same((P0 * (1 + r_)**(t / k_)).subs(k_, 1), P0 * (1 + r_)**t), 'R7 formula rows: one period multiplies by the factor once')
has(r"$P(t) = P_0(2)^{\frac{t}{d}}$", 'R7 doubling row'); has(r"$A(t) = A_0\left(\dfrac{1}{2}\right)^{\frac{t}{h}}$", 'R7 half-life row')
has(r"$P(t) = P_0(1 + r)^{\frac{t}{k}}$", 'R7 population row'); has(r"$A = P\left(1 + \dfrac{r}{n}\right)^{nt}$", 'R7 compound interest row')
ok(F(1, 2)**2 == F(1, 4) and F(1, 2)**3 == F(1, 8), 'R7 note')
has(r"With a half-life of $6$ years, $18$ years is $3$ periods, so the factor is $\left(\dfrac{1}{2}\right)^3 = \dfrac{1}{8}$", 'mistake 10 text')
has(r"Interest of $6\%$ a year, compounded monthly, adds $0.5\%$ each month, not $6\%$", 'mistake 11 text')
import re as _re
ok(_re.findall(r'<span class="rtag">Common mistake (\d+)</span>', RU) == [str(i) for i in range(1, 12)], 'mistakes: numbered 1 to 11 in order')
ok(_re.findall(r'<span class="rtag">(<span class="star">&#9733;</span>)?Rule (\d+)</span>', RU) == [(B.STAR, str(i)) for i in range(1, 8)] + [('', '8')], 'rules: numbered 1 to 8 in order, with 1 to 7 starred')
ok(F(150 * 30 - 600, 30) == 130 and 310 - 130 == 180, 'R8 A')
ok(F(4**2 - (-1)**2, 4 - (-1)) == 3, 'R8 B')
ok(F(100 * 2**3 - 100 * 2**1, 3 - 1) == 300 and F(100 * 2**5 - 100 * 2**3, 2) == 1200 and 100 * 2**5 == 3200, 'R8 C')
ok(same(x**3 * x**4, x**7) and same((x**3)**4, x**12) and same((2*x**3)**4, 16*x**12) and R(5)**-2 == R(1, 25), 'mistakes 1 to 3')
ok(2**5 + 2**5 == 2**6 and Integer(8)**R(2, 3) == 4 and abs(float(sqrt(8**3)) - 22.6) < 0.05, 'mistakes 4, 5')
ok(1 + F('0.04') == F('1.04') and 1 - F('0.04') == F('0.96') and F('0.2') / 100 == F('0.002') and 1 - F('0.002') == F('0.998') and (1 - F('0.98')) * 100 == 2, 'mistakes 6, 7')
ok((1 - F('0.82')) * 100 == 18 and F('0.9')**3 == F('0.729') and (1 - F('0.729')) * 100 == F('27.1'), 'mistakes 8, 9')

# ---------------- STEPS
S = B.STEPS
ok(same((2*x**3)**4 * x**5 / (8*x**9), 2*x**8) and same((2*x**3)**4, 16*x**12) and F(16**4 * 32, 8 * 512) == 512 == 2 * 2**8, 'S1')
grid(S[0]['micro'], 7, 'S1 micro'); ok(same((x**4)**3 / x**5, x**7), 'S1 micro value')
r = solve(Eq(6*m**4*n**-2, 54*m**2*n**2), m); ok(len(r) == 1 and same(r[0], 3*n**2), 'S2')
ok(6 * 12**4 * F(1, 4) == 31104 == 54 * 144 * 4, 'S2 check')
grid(S[1]['micro'], F(1, 7), 'S2 micro'); ok(solve(Eq(k**-2, 49), k) == [R(1, 7)], 'S2 micro value')
ok(factorint(392) == {2: 3, 7: 2} and same((a**4*b**6)**R(1, 2), a**2*b**3), 'S3 setup')
sols = [(i, j) for i in range(1, 400) for j in range(1, 400) if i**2 * j**3 == 392]; ok(sols == [(7, 2)] and 7 + 2 == 9, 'S3 the only positive integers')
ok(7**4 * 2**6 == 153664 == 392**2 and 7**4 == 2401, 'S3 check')
grid(S[2]['micro'], 27, 'S3 micro'); ok(Integer(81)**R(3, 4) == 27, 'S3 micro value')
ok(((-3)**3 * 9**2)**2 == 3**14 == 9**7 == 4782969 and (-3)**3 * 9**2 == -(3**7) == -2187 and 27 * 81 == 2187, 'S4')
ok(solve(Eq(2*x, 14), x) == [7], 'S4 exponent'); grid(S[3]['micro'], 5, 'S4 micro'); ok(3 * 9**2 == 3**5, 'S4 micro value')
ok(6400 * F(3, 4)**3 == 2700 and F(3, 4)**3 == F('0.421875') and [6400 * F(3, 4)**i for i in range(4)] == [6400, 4800, 3600, 2700], 'S5')
ok(6400 - 3 * 1600 == 1600 and [6400 - 4800, 4800 - 3600, 3600 - 2700] == [1600, 1200, 900], 'S5 common mistake')
grid(S[4]['micro'], F('1.035'), 'S5 micro'); ok(1 + F('3.5') / 100 == F('1.035'), 'S5 micro value')
ok(5200 * F('0.96') == 4992 and 5200 - 4992 == 208 and F(208, 5200) == F('0.04') and (1 - F('0.96')) * 100 == 4, 'S6')
grid(S[5]['micro'], F('0.8'), 'S6 micro'); ok((F('1.008') - 1) * 100 == F('0.8'), 'S6 micro value')
ok(F(24, 8) == 3 and 480 * F(1, 2)**3 == 60 and F(480, 8) == 60 and [480 * F(1, 2)**i for i in range(4)] == [480, 240, 120, 60], 'S7')
ok('$480$ grams' in S[6]['prob'] and 'half-life of $8$ days' in S[6]['prob'] and 'after $24$ days' in S[6]['prob'] and r'M(t) = 480\left(\dfrac{1}{2}\right)^{\frac{t}{8}}' in S[6]['sol'] and r'$24 \div 8 = 3$ half-lives' in S[6]['sol'] and r'M(24) = 480\left(\dfrac{1}{2}\right)^3 = 480 \cdot \dfrac{1}{8} = 60$ grams' in S[6]['sol'] and '$480 \\to 240 \\to 120 \\to 60$' in S[6]['sol'], 'S7 stem and solution match the recomputation')
ok('Test the model at $t = 8$: the mass should be $240$' in S[6]['trap'] and 480 * F(1, 2)**F(8, 8) == 240, 'S7 common mistake')
grid(S[6]['micro'], 35, 'S7 micro'); ok(F(15, 5) == 3 and 280 * F(1, 2)**3 == 35 and F(280, 8) == 35 and '$280$ grams has a half-life of $5$ hours. After $15$ hours' in S[6]['micro']['q'], 'S7 micro value')
ok(F(120 * 40 - 360, 40) == 111 and 4800 - 360 == 4440 and 136 - 111 == 25, 'S8')
grid(S[7]['micro'], 4, 'S8 micro'); ok(F((5**2 + 1) - ((-1)**2 + 1), 5 - (-1)) == 4 and 5**2 + 1 == 26, 'S8 micro value')
ok(len(S) == 8 and [s['ess'] for s in S] == [True] * 7 + [False] and B.LAST_STARRED_STEP_INDEX == 6, 'steps: stars')
ok([s['name'][:7] for s in S] == ['Rule %d:' % i for i in range(1, 9)], 'steps: named Rule 1 to Rule 8 in order')

# ---------------- SKILL PRACTICE
FL = {s['sec'][0]: s['items'] for s in B.FLUENCY}
A, Bs, C, D, E, Fx = FL['A'], FL['B'], FL['C'], FL['D'], FL['E'], FL['F']
ok([len(v) for v in (A, Bs, C, D, E, Fx)] == [5, 7, 5, 8, 6, 3] and [s['sec'][0] for s in B.FLUENCY] == list('ABCDEF'), 'skill practice counts')
grid(A[0], 9, 'A1'); ok(same(x**6 * x**3, x**9), 'A1 value')
grid(A[1], 20, 'A2'); ok(same((x**5)**4, x**20), 'A2 value')
grid(A[2], 7, 'A3'); ok(same(x**11 / x**4, x**7), 'A3 value')
mc(A[3], [3*x**5, 3*x**6, 9*x**6, 27*x**6], (3*x**2)**3, ["$3x^5$", "$3x^6$", "$9x^6$", "$27x^6$"], 'A4')
grid(A[4], 5, 'A5'); ok(same((x**3)**2 * x**4 / x**5, x**5), 'A5 value')
grid(Bs[0], F(1, 8), 'B1'); ok(R(2)**-3 == R(1, 8), 'B1 value')
grid(Bs[1], 9, 'B2'); ok(R(1, 3)**-2 == 9, 'B2 value')
grid(Bs[2], 8, 'B3'); ok(7**0 + 7**1 == 8, 'B3 value')
mc(Bs[3], [-x**4, x**-4, x**4, 1/x**4], 1 / x**-4, ["$-x^4$", "$x^{-4}$", "$x^4$", r"$\dfrac{1}{x^4}$"], 'B4')
grid(Bs[4], 7, 'B5'); ok(sqrt(49) == 7, 'B5 value')
grid(Bs[5], 16, 'B6'); ok(Integer(8)**R(4, 3) == 16, 'B6 value')
mc(Bs[6], [x**R(3, 5), x**R(5, 3), x**15, x**2], root(x**5, 3), [r"$x^{\frac{3}{5}}$", r"$x^{\frac{5}{3}}$", "$x^{15}$", "$x^2$"], 'B7')
grid(C[0], 10, 'C1'); ok(4**5 == 2**10, 'C1 value')
grid(C[1], 4, 'C2'); ok(27**4 == 3**12, 'C2 value')
grid(C[2], 8, 'C3'); ok(2**7 + 2**7 == 2**8, 'C3 value')
grid(C[3], 5, 'C4'); ok(6 * 6**4 == 6**5, 'C4 value')
grid(C[4], 25, 'C5'); ok(25**3 == 5**6, 'C5 value')
grid(D[0], F('1.06'), 'D1'); grid(D[1], F('0.7'), 'D2'); grid(D[2], F('1.009'), 'D3')
ok(1 + F(6, 100) == F('1.06') and 1 - F(30, 100) == F('0.7') and 1 + F('0.9') / 100 == F('1.009'), 'D1 to D3 values')
grid(D[3], 25, 'D4'); grid(D[4], F('1.5'), 'D5'); grid(D[5], 75, 'D6')
ok((F('1.25') - 1) * 100 == 25 and (1 - F('0.985')) * 100 == F('1.5') and 75 * 3**0 == 75, 'D4 to D6 values')
mc(D[6], [2, 50, 100, 200], (2 - 1) * 100, [r"$2\%$", r"$50\%$", r"$100\%$", r"$200\%$"], 'D7')
grid(D[7], 64, 'D8'); ok(1 - F(40, 100) == F('0.6') and F('0.6')**2 == F('0.36') and (1 - F('0.36')) * 100 == 64 and 2 * 40 == 80 and 'falls by $40\\%$ each year. Over $2$ years' in D[7]['q'], 'D8 value')
grid(E[0], 9, 'E1'); ok('doubles every $9$ years' in E[0]['q'] and r'P_0(2)^{\frac{t}{k}}' in E[0]['q'] and same((P0 * 2**(t / 9)).subs(t, 9), 2 * P0), 'E1 value')
grid(E[1], 1400, 'E2'); ok(F(9, 3) == 3 and 175 * 2**3 == 1400 and '$175$ cells doubles every $3$ hours. After $9$ hours' in E[1]['q'], 'E2 value')
grid(E[2], F(1, 8), 'E3'); ok(F(12, 4) == 3 and F(1, 2)**3 == F(1, 8) and 'half-life of $4$ days. After $12$ days' in E[2]['q'], 'E3 value')
grid(E[3], F('1.07'), 'E4'); ok(1 + F(7, 100) == F('1.07') and 'grows by $7\\%$ every $2$ years' in E[3]['q'] and r'P_0(b)^{\frac{t}{2}}' in E[3]['q'], 'E4 value')
mc(E[4], [R('1.025'), R('1.1'), R('1.25'), R('1.4')], 1 + R(10, 100) / 4, ["$1.025$", "$1.1$", "$1.25$", "$1.4$"], 'E5')
ok('$10\\%$ annual interest, compounded quarterly' in E[4]['q'] and F(10, 4) == F('2.5'), 'E5 stem')
grid(E[5], 20, 'E6'); ok(4 * 5 == 20 and '(1.015)^{4t}' in E[5]['q'] and 'In $5$ years' in E[5]['q'], 'E6 value')
grid(Fx[0], 8, 'F1'); ok(20 - F(60, 5) == 8, 'F1 value')
grid(Fx[1], 8, 'F2'); ok(F(6**2 - 2**2, 6 - 2) == 8, 'F2 value')
grid(Fx[2], 4, 'F3'); ok(F(3**2 - 3**0, 2 - 0) == 4, 'F3 value')

# ---------------- SAT-STYLE PRACTICE
G = B.GAUNTLET
ok(len(G) == 12 and [g['diff'] for g in G] == ['Easy'] * 3 + ['Medium'] * 6 + ['Medium-hard'] * 3, 'practice: twelve items, difficulty order')
ok([g['ess'] for g in G] == [True] * 7 + [False] + [True] * 4, 'practice: stars')
mc(G[0], [7*x**7, 7*x**12, 10*x**7, 10*x**12], (2*x**3) * (5*x**4), ["$7x^7$", "$7x^{12}$", "$10x^7$", "$10x^{12}$"], 'P1', 'options')
ok(16 * 80 == 1280 == 10 * 2**7, 'P1 check')
grid(G[1], 5, 'P2'); ok(8**5 == 2**15 == 32768, 'P2 value')
models = [750 * R('4.5')**t, 750 * R('1.045')**t, 750 * R('1.45')**t, 750 + R('1.045')**t]
mc_test(G[2], [all(mdl.subs(t, i) == 750 * (1 + R('4.5') / 100)**i for i in range(4)) for mdl in models],
        [r"$S = 750(4.5)^t$", r"$S = 750(1.045)^t$", r"$S = 750(1.45)^t$", r"$S = 750 + (1.045)^t$"], 'P3', 'options')
ok(750 * F('1.045') == F('783.75') and 750 * F('0.045') == F('33.75') and (F('1.45') - 1) * 100 == 45, 'P3 check')
grid(G[3], F('0.982'), 'P4'); ok(1 - F('1.8') / 100 == F('0.982') and 640 * F('0.982') == F('628.48') and 640 - F('628.48') == F('11.52') and F('11.52') / 640 == F('0.018'), 'P4 value')
grid(G[4], F(1, 9), 'P5'); ok(solve(Eq(k**-2 * 3**2, 3**6), k) == [R(1, 9)] and 81 * 9 == 729 == 3**6, 'P5 value')
mc(G[5], [x**R(1, 3), x**R(3, 5), x**R(6, 7), x**R(7, 6)], root(x**2, 3) * sqrt(x), [r"$x^{\frac{1}{3}}$", r"$x^{\frac{3}{5}}$", r"$x^{\frac{6}{7}}$", r"$x^{\frac{7}{6}}$"], 'P6', 'options')
ok(root(64**2, 3) == 16 and sqrt(64) == 8 and Integer(64)**R(7, 6) == 128 == 2**7 and R(2, 3) + R(1, 2) == R(7, 6) and R(2, 3) * R(1, 2) == R(1, 3), 'P6 check')
tab = [(0, F(96)), (1, F(72)), (2, F(54)), (3, F('40.5'))]
fns = [lambda i: 96 * F(1, 4)**i, lambda i: 96 * F(3, 4)**i, lambda i: 72 * F(3, 4)**i, lambda i: 96 - 24 * i]
mc_test(G[6], [all(f(i) == v for i, v in tab) for f in fns],
        [r"$f(x) = 96(0.25)^x$", r"$f(x) = 96(0.75)^x$", r"$f(x) = 72(0.75)^x$", r"$f(x) = 96 - 24x$"], 'P7', 'options')
ok("<td>$96$</td><td>$72$</td><td>$54$</td><td>$40.5$</td>" in G[6]['stem'] and 96 - 24 * 2 == 48 and G[6]['desmos'] == ["(0,96)", "(1,72)", "(2,54)", "(3,40.5)"], 'P7 table and points')
grid(G[7], 79, 'P8'); ok(F(180 * 60 - 540, 60) == 171 and 250 - 171 == 79 and 10800 - 540 == 10260, 'P8 value')
half = [lambda u: 56 * 0.5**(30 * u), lambda u: 56 * 0.5**(u / 30), lambda u: 56 * 30.0**(u / 2), lambda u: 56 - 28 * (u / 30)]
mc_test(G[8], [all(abs(f(u) - v) < 1e-9 for u, v in ((0, 56), (30, 28), (60, 14))) for f in half],
        [r"$m = 56(0.5)^{30t}$", r"$m = 56(0.5)^{\frac{t}{30}}$", r"$m = 56(30)^{\frac{t}{2}}$", r"$m = 56 - 28\left(\dfrac{t}{30}\right)$"], 'P9', 'options')
ok(G[8]['desmos'] == ["(0,56)", "(30,28)", "(60,14)"] and [56 * F(1, 2)**i for i in range(3)] == [56, 28, 14] and 56 - 28 * 1 == 28 and 56 - 28 * 2 == 0 and F(56, 4) == 14, 'P9 points, check and common mistake')
ok('half-life of $30$ years' in G[8]['stem'] and '$56$ milligrams' in G[8]['stem'] and 'after $t$ years' in G[8]['stem'], 'P9 stem matches the recomputation')
grid(G[9], 5202, 'P10'); ok(5000 * (1 + F(4, 100) / 2)**2 == 5202 and F(4, 2) == 2 and F('1.02')**2 == F('1.0404') and [5000 * F('1.02')**i for i in range(3)] == [5000, 5100, 5202] and 5000 * F('1.04') == 5200 and 5202 - 5200 == 2, 'P10 value')
ok('$\\$5{,}000$' in G[9]['stem'] and '$4\\%$ annual interest, compounded semiannually (twice a year)' in G[9]['stem'] and 'after $1$ year' in G[9]['stem'] and G[9]['desmos'] == ['5000(1+\\frac{0.04}{2})^{2}'], 'P10 stem and calculator line match the recomputation')
grid(G[10], F(3, 2), 'P11'); ok(solve(Eq(20 * b**2, 45), b) == [R(3, 2)] and F(45, 20) == F('2.25') and 20 * F(3, 2)**2 == 45 and G[10].get('fig') == 'p9', 'P11 value')
grid(G[11], 3, 'P12'); ok(solve(Eq((a**-5 * a**3)**-2, 81), a) == [3] and 3**3 == 27 and 3**5 == 243 and F(27, 243) == F(1, 9) and F(1, 9)**-2 == 81, 'P12 value')
ok('a^{-5}b' in G[11]['stem'] and 'b = a^3' in G[11]['stem'], 'P12 stem matches the recomputation')

# ---------------- CHALLENGE
Cq = B.CHALLENGE
ok(len(Cq) == 8 and [c['ess'] for c in Cq] == [True] * 7 + [False] and [c['diff'] for c in Cq] == ['Medium-hard'] * 4 + ['Hard'] * 4, 'challenge: eight items, stars, difficulty order')
grid(Cq[0], 4, 'C1'); ok(solve(Eq(p**-2, R(6)**-4), p) == [36] and solve(Eq(q**-2, 9**2), q) == [R(1, 9)] and 36 * R(1, 9) == 4 and 36**2 == 1296 == 6**4, 'C1 value')
e = Cq[0]['extras']
grid(e[0], 16, 'C1 extra 1'); ok(solve(Eq(p**-3, R(4)**-6), p) == [16], 'C1 extra 1 value')
grid(e[1], F(1, 5), 'C1 extra 2'); ok(solve(Eq(q**-2, 25), q) == [R(1, 5)], 'C1 extra 2 value')
grid(e[2], F(1, 9), 'C1 extra 3'); ok(solve(Eq(m**R(-1, 2), 3), m) == [R(1, 9)], 'C1 extra 3 value')
r = solve(Eq(5*x**6*y**-1, 80*x**4*y**5), x); ok(len(r) == 1 and same(r[0], 4*y**3), 'C2 value')
mc_test(Cq[1], [simplify((5*x**6/y - 80*x**4*y**5).subs(x, cand)) == 0 for cand in (4*y**3, 16*y**3, 4*y**6, 4/y**3)],
        [r"$x = 4y^3$", r"$x = 16y^3$", r"$x = 4y^6$", r"$x = \dfrac{4}{y^3}$"], 'C2', 'options')
ok(5 * 2**30 * F(1, 2) == 5 * 2**29 == 80 * 2**20 * 2**5 and 32 == 4 * 2**3, 'C2 check')
grid(Cq[2], 7, 'C3'); ok(factorint(500) == {2: 2, 5: 3} and same((a**9*b**6)**R(1, 3), a**3*b**2), 'C3 setup')
sols = [(i, j) for i in range(1, 600) for j in range(1, 600) if i**3 * j**2 == 500]; ok(sols == [(5, 2)], 'C3 the only positive integers')
grid(Cq[3], 5120, 'C4'); ok(12500 * (1 - F(20, 100))**4 == 5120 and F('0.8')**4 == F('0.4096') and [12500 * F(4, 5)**i for i in range(5)] == [12500, 10000, 8000, 6400, 5120] and 12500 * F(20, 100) == 2500, 'C4 value')
ok('$4$ years after' in Cq[3]['stem'] and Cq[3]['desmos'] == ['12500(1-\\frac{20}{100})^4'], 'C4 stem and calculator line match the recomputation')
e = Cq[3]['extras']
grid(e[0], 8820, 'C4 extra 1'); ok(8000 * F('1.05')**2 == 8820 and F('1.05')**2 == F('1.1025'), 'C4 extra 1 value')
grid(e[1], 125, 'C4 extra 2'); ok(2000 * F(1, 2)**4 == 125, 'C4 extra 2 value')
grid(e[2], 13310, 'C4 extra 3'); ok(10000 * F('1.1')**3 == 13310 and F('1.1')**3 == F('1.331'), 'C4 extra 3 value')
cands = [lambda u: 400 * 3.0**(5 * u), lambda u: 400 * 3.0**(u / 5), lambda u: 400 * 5.0**(u / 3), lambda u: 400 * 1.6**u]
mc_test(Cq[4], [all(abs(f(u) - v) < 1e-6 for u, v in ((0, 400), (5, 1200), (10, 3600))) for f in cands],
        [r"$P(t) = 400(3)^{5t}$", r"$P(t) = 400(3)^{\frac{t}{5}}$", r"$P(t) = 400(5)^{\frac{t}{3}}$", r"$P(t) = 400(1.6)^{t}$"], 'C5', 'options')
ok(Cq[4]['desmos'] == ["(0,400)", "(5,1200)", "(10,3600)"], 'C5 points')
grid(Cq[5], F('8.16'), 'C6'); ok((F('1.04')**2 - 1) * 100 == F('8.16') and 1500 * F('1.0816') == F('1622.40') and F('122.40') / 1500 == F('0.0816'), 'C6 value')
grid(Cq[6], 10, 'C7'); ok(sqrt(R('1.21')) == R('1.1') and (F('1.1') - 1) * 100 == 10 and F('1.1')**2 == F('1.21') and [20000 * F('1.1')**i for i in range(3)] == [20000, 22000, 24200] and 20000 * F('1.21') == 24200, 'C7 value')
ok(F(21, 2) == F('10.5') and F('1.105')**2 == F('1.221025') and F('1.221025') > F('1.21') and '20{,}000(1.21)^{\\frac{t}{2}}' in Cq[6]['stem'] and 'increase each year' in Cq[6]['stem'] and 'Half of $21\\%$ is $10.5\\%$' in Cq[6]['trap'] and '$1.105^2 = 1.221025$' in Cq[6]['trap'] and 'more than $1.21$' in Cq[6]['trap'], 'C7 common mistake and stem')
grid(Cq[7], 7, 'C8'); ok(solve(Eq(((25 + 5*k) - (1 + k)) / 4, 13), k) == [7] and F((25 + 35) - (1 + 7), 4) == 13, 'C8 value')

# ---------------- EXIT
X = B.EXIT
mc(X[0], [y**3 / x**5, y**7 / x, x * y**3, x**5 * y**3], x**-2 * y**5 / (x**3 * y**2), [r"$\dfrac{y^3}{x^5}$", r"$\dfrac{y^7}{x}$", r"$xy^3$", r"$x^5y^3$"], 'E1')
mc(X[1], [R('0.4'), R('0.96'), R('0.996'), R('1.004')], 1 - R('0.4') / 100, [r"$60(0.4)^t$", r"$60(0.96)^t$", r"$60(0.996)^t$", r"$60(1.004)^t$"], 'E2')
mc(X[2], [6, 8, 12, 64], Integer(16)**R(3, 4), ["$6$", "$8$", "$12$", "$64$"], 'E3')
ok(len(X) == 3, 'exit: three items')

# ---------------- every answer field is covered: counts of graded items
graded = (len(S) + sum(len(s['items']) for s in B.FLUENCY) + len(G) + len(Cq) + sum(len(c.get('extras', [])) for c in Cq) + len(X))
# ---- The explanations added or changed in December 2026, word for word. Each one is compared with the
# ---- text that was read and recomputed here, so a changed number in an explanation cannot pass unnoticed.
def says(actual, expected, what):
    ok(actual == expected, what + ': the text on the page is the text that was checked')
says(S[6]['say'], 'Find the length of one period and the factor for that period. Write the exponent so that it equals $1$ when one period has passed. To evaluate the model, count the periods first.', 'S7 method')
ok(same((t / 8).subs(t, 8), 1), 'S7 method: the exponent equals 1 after one half-life')
says(S[6]['sol'], '<strong>Given:</strong> a starting mass of $480$ grams, a half-life of $8$ days, and $t = 24$.<br><strong>Step 1: the exponent.</strong> One half-life is $8$ days, so after $t$ days, $\\dfrac{t}{8}$ half-lives have passed.<br><strong>Step 2: the model.</strong> $M(t) = 480\\left(\\dfrac{1}{2}\\right)^{\\frac{t}{8}}$.<br><strong>Step 3: count the periods.</strong> $24$ days is $24 \\div 8 = 3$ half-lives.<br><strong>Step 4: evaluate.</strong> $M(24) = 480\\left(\\dfrac{1}{2}\\right)^3 = 480 \\cdot \\dfrac{1}{8} = 60$ grams.<br><strong>Check:</strong> every $8$ days, $480 \\to 240 \\to 120 \\to 60$. ✓', 'S7 solution')
ok(F(24, 8) == 3 and 480 * F(1, 2)**3 == 480 * F(1, 8) == 60, 'S7 solution: each step')
says(S[6]['trap'], 'Writing the exponent as $t$ or as $8t$. With an exponent of $t$, the mass would halve each day. Test the model at $t = 8$: the mass should be $240$.', 'S7 common mistake')
says(S[6]['micro']['q'], 'A sample of $280$ grams has a half-life of $5$ hours. After $15$ hours, the number of grams that remain is', 'S7 micro question')
says(S[6]['micro']['exp'], '$15$ hours is $3$ half-lives, and $280\\left(\\dfrac{1}{2}\\right)^3 = \\dfrac{280}{8} = 35$.', 'S7 micro explanation')
says(S[4]['sol'], '<strong>Given:</strong> a starting value of $6{,}400$, a decrease of $25\\%$ per year, and $t = 3$.<br><strong>Step 1: the factor.</strong> A decrease of $25\\%$ leaves $75\\%$, so the decay factor is $1 - 0.25 = 0.75$.<br><strong>Step 2: the model.</strong> $V(t) = 6{,}400(0.75)^t$.<br><strong>Step 3: evaluate.</strong> $V(3) = 6{,}400(0.75)^3$, which is $6{,}400(0.421875) = 2{,}700$.<br><strong>Check:</strong> year by year, $6{,}400 \\to 4{,}800 \\to 3{,}600 \\to 2{,}700$. ✓', 'S5 solution')
ok(1 - F('0.25') == F('0.75') and 100 - 25 == 75 and 6400 * F('0.75')**3 == 6400 * F('0.421875') == 2700, 'S5 solution: each step')
says(D[7]['q'], 'A value falls by $40\\%$ each year. Over $2$ years, it falls by what percent in total? (Enter the number without the percent sign.)', 'D8 question')
says(D[7]['exp'], 'The factor for $2$ years is $0.6^2 = 0.36$, and $1 - 0.36 = 0.64$, which is $64\\%$. Two decreases of $40\\%$ do not add up to $80\\%$.', 'D8 explanation')
says(E[0]['q'], 'A population doubles every $9$ years. In the model $P_0(2)^{\\frac{t}{k}}$, with $t$ in years, $k =$', 'E1 question')
says(E[0]['exp'], 'The exponent counts $9$-year periods, so it is $\\dfrac{t}{9}$.', 'E1 explanation')
says(E[1]['q'], 'A colony of $175$ cells doubles every $3$ hours. After $9$ hours, the number of cells is', 'E2 question')
says(E[1]['exp'], '$9$ hours is $3$ doubling periods, and $175 \\cdot 2^3 = 1{,}400$.', 'E2 explanation')
says(E[2]['q'], 'A substance has a half-life of $4$ days. After $12$ days, what fraction of the starting amount remains?', 'E3 question')
says(E[2]['exp'], '$12$ days is $3$ half-lives, and $\\left(\\dfrac{1}{2}\\right)^3 = \\dfrac{1}{8}$.', 'E3 explanation')
says(E[3]['q'], "A city's population grows by $7\\%$ every $2$ years. In the model $P_0(b)^{\\frac{t}{2}}$, with $t$ in years, $b =$", 'E4 question')
says(E[3]['exp'], 'The base is the factor for one $2$-year period: $1 + 0.07 = 1.07$.', 'E4 explanation')
says(E[4]['q'], 'An account earns $10\\%$ annual interest, compounded quarterly. Each quarter, the balance is multiplied by', 'E5 question')
says(E[4]['exp'], 'The annual rate is split over $4$ quarters: $\\dfrac{10\\%}{4} = 2.5\\%$ each quarter, a factor of $1.025$.', 'E5 explanation')
says(E[5]['q'], '$y = 380(1.015)^{4t}$, with $t$ in years. In $5$ years, how many times is $y$ multiplied by $1.015$?', 'E6 question')
says(E[5]['exp'], 'The exponent is $4t$, and $4 \\cdot 5 = 20$.', 'E6 explanation')
ok(same((t / 9).subs(t, 9), 1) and F(9, 3) == 3 and F(12, 4) == 3 and F(10, 4) == F('2.5') and 1 + F('2.5') / 100 == F('1.025') and 4 * 5 == 20, 'E explanations: each step')
says(G[8]['stem'], 'A radioactive isotope has a half-life of $30$ years. A sample starts with $56$ milligrams of the isotope. Which function gives the mass $m$, in milligrams, of the isotope that remains after $t$ years?', 'P9 stem')
says(G[8]['sol'], '<strong>Given:</strong> a starting mass of $56$ and a factor of $\\dfrac{1}{2}$ for each $30$ years.<br><br>The exponent has to count the $30$-year periods. After $t$ years, that count is $\\dfrac{t}{30}$, so $m = 56(0.5)^{\\frac{t}{30}}$.<br><strong>Check:</strong> at $t = 30$ the model gives $56(0.5)^1 = 28$, half of the start. At $t = 60$ it gives $56(0.5)^2 = 14$. ✓', 'P9 solution')
says(G[8]['trap'], 'Choice A halves the mass $30$ times each year. Choice D fits $t = 30$, since $56 - 28 = 28$, but it gives $0$ at $t = 60$, when one fourth of the sample should remain.', 'P9 common mistake')
says(G[9]['stem'], 'An account opens with a deposit of $\\$5{,}000$ and earns $4\\%$ annual interest, compounded semiannually (twice a year). No other deposits or withdrawals are made. What is the balance of the account, in dollars, after $1$ year?', 'P10 stem')
says(G[9]['sol'], '<strong>Given:</strong> a deposit of $5{,}000$, an annual rate of $4\\%$, and interest added $2$ times a year.<br><br><strong>The factor for one period.</strong> Each half year the balance grows by $\\dfrac{4\\%}{2} = 2\\%$, a factor of $1.02$.<br><strong>The number of periods.</strong> One year has $2$ periods.<br><strong>Evaluate.</strong> $5{,}000(1.02)^2 = 5{,}000(1.0404) = 5{,}202$.<br><strong>Check:</strong> period by period, $5{,}000 \\to 5{,}100 \\to 5{,}202$. ✓', 'P10 solution')
says(G[9]['trap'], 'Adding $4\\%$ once to get $5{,}200$. The second half year earns $2\\%$ of $5{,}100$, not of $5{,}000$, so the balance is $2$ dollars higher.', 'P10 common mistake')
ok(56 * F(1, 2)**1 == 28 and 56 * F(1, 2)**2 == 14 and 56 - 28 == 28 and 56 - 28 * F(60, 30) == 0 and F(56, 4) == 14, 'P9 solution and common mistake: each step')
ok(F(4, 2) == 2 and 1 + F(2, 100) == F('1.02') and 5000 * F('1.02')**2 == 5000 * F('1.0404') == 5202 and 5000 * F('1.04') == 5200
   and F(2, 100) * 5100 == 102 and F(2, 100) * 5000 == 100 and 102 - 100 == 2 == 5202 - 5200, 'P10 solution and common mistake: each step')
says(Cq[6]['stem'], 'The function $P(t) = 20{,}000(1.21)^{\\frac{t}{2}}$ models the population of a town $t$ years after a count. According to the model, by what percent does the population increase each year? (Enter the number without the percent sign.)', 'C7 stem')
says(Cq[6]['sol'], '<strong>Given:</strong> a factor of $1.21$ for each $2$ years, because the exponent is $\\dfrac{t}{2}$.<br><br><strong>One year.</strong> At $t = 1$ the factor is $1.21^{\\frac{1}{2}} = \\sqrt{1.21} = 1.1$.<br><strong>The rate.</strong> A factor of $1.1$ is an increase of $10\\%$ each year.<br><strong>Check:</strong> two years of $10\\%$ growth give $20{,}000 \\to 22{,}000 \\to 24{,}200$, and $20{,}000(1.21) = 24{,}200$. ✓', 'C7 solution')
says(Cq[6]['trap'], 'A factor that covers two years needs a square root, not half of the percent. Half of $21\\%$ is $10.5\\%$, but two years at $10.5\\%$ would multiply the population by $1.105^2 = 1.221025$, which is more than $1.21$.', 'C7 common mistake')
says(Cq[7]['sol'], '<strong>Given:</strong> $\\dfrac{f(5) - f(1)}{5 - 1} = 13$.<br><br><strong>Evaluate.</strong> $f(5) = 25 + 5k$ and $f(1) = 1 + k$.<br><strong>Set up.</strong> $\\dfrac{(25 + 5k) - (1 + k)}{4} = \\dfrac{24 + 4k}{4}$, which simplifies to $6 + k$.<br><strong>Solve.</strong> $6 + k = 13$, so $k = 7$.<br><strong>Check:</strong> with $k = 7$, $f(5) = 60$ and $f(1) = 8$, and $\\dfrac{60 - 8}{4} = 13$. ✓', 'C8 solution')
ok(expand((25 + 5*k) - (1 + k)) == 24 + 4*k and same((24 + 4*k) / 4, 6 + k) and 6 + 7 == 13 and 25 + 5 * 7 == 60 and 1 + 7 == 8 and F(60 - 8, 4) == 13, 'C8 solution: each step')

ok([D[7]['accept'], E[0]['accept'], E[1]['accept'], E[2]['accept'], E[3]['accept'], E[5]['accept'], S[6]['micro']['accept'], G[9]['accept'], Cq[6]['accept']]
   == [['64'], ['9'], ['1400'], ['1/8', '0.125', '.125'], ['1.07'], ['20'], ['35'], ['5202', '5202.00'], ['10']] and F(1, 8) == F('0.125'), 'the accepted answers of the added questions, form by form')

# ---- The rule card: the sentences added in December 2026 that carry a number
has(r"Rules 1 to 4 cover the expressions. Rules 5 to 7 cover the models, and Rule 8 adds two model questions that come up less often.", 'intro: which rules cover what')
ok([s['name'] for s in S[4:7]] == ['Rule 5: Growth and decay factors', 'Rule 6: Reading a model', 'Rule 7: Half-life, doubling time and compound interest']
   and S[7]['name'] == 'Rule 8: A constant to find, and average rate of change' and not S[7]['ess'], 'intro: Rules 5 to 7 are the model rules, and Rule 8 is the unstarred one')
has(r"A population doubles every $12$ years, a substance loses half of its mass every $6$ days, or interest is added $12$ times a year.", 'R7 lead')
has(r"When $k = 1$, this is the growth model in Rule 5", 'R7 population row, the note on Rule 5')
ok(same((P0 * (1 + r_)**(t / k_)).subs(k_, 1), P0 * (1 + r_)**t) and r'growth: $P_0(1 + r)^t$' in S[4]['rule'], 'R7 population row: with k = 1 it is the Rule 5 model')
has(r"let $t$ be the length of one period. The exponent should equal $1$, so the starting amount is multiplied by the factor once", 'R7 test row')
ok(same((t / k_).subs(t, k_), 1) and same((n_ * t).subs(t, 1 / n_), 1), 'R7 test row: the exponent is 1 after one period')
has(r"and $t$ years contain $12t$ months, so $A = 6{,}000(1.005)^{12t}$", 'R7 C months')
has(r"After two half-lives, one fourth of the starting amount remains. After three half-lives, one eighth remains. The amount keeps halving, so the model does not reach $0$.", 'R7 note')
ok(F(1, 2)**2 == F(1, 4) and F(1, 2)**3 == F(1, 8) and all(F(1, 2)**i > 0 for i in range(1, 200)), 'R7 note: one fourth, one eighth, never 0')
has(r"An exponent of $18$ would halve the amount once a year.", 'mistake 10, second sentence')

# ---- The half-life figure, read from the drawing instructions
_spec = _re.search(r"\n    r_half: \{(.*?)\n    s6: \{", B.FIGS_JS, _re.S).group(1)
ok(_spec.count("return 160 * Math.pow(0.5, x / 6);") == 1, 'R7 figure: the curve is 160 times one half to the power x over 6')
ok(_re.findall(r"\{ x: ([\d.]+), y: ([\d.]+), label: '\(([\d.]+), ([\d.]+)\)'", _spec) == [(str(u), str(v), str(u), str(v)) for u, v in ((0, 160), (6, 80), (12, 40), (18, 20))]
   and all(160 * F(1, 2)**F(u, 6) == v for u, v in ((0, 160), (6, 80), (12, 40), (18, 20))), 'R7 figure: the four points are on the curve, and each label names its point')
ok(_re.findall(r"\{ ([xy]): ([\d.]+), label: '([\d.]+)' \}", _spec) == [('x', '6', '6'), ('x', '12', '12'), ('x', '18', '18'), ('y', '80', '80')], 'R7 figure: axis ticks at 6, 12, 18 and 80')
ok(_spec.count("(0, 160) and passes through (6, 80), (12, 40) and (18, 20): every 6 years the height is cut in half'") == 1 and _spec.count("text: 'half remains every 6 years'") == 1, 'R7 figure: description and label')
ok(len(_re.findall(r"^    \w+: \{ xmin:", B.FIGS_JS, _re.M)) == 7, 'figures: seven in all')

# ---- The built page: the sentences outside the question data that count rules, sections and questions
import tempfile, io, contextlib
_tmp = os.path.join(tempfile.mkdtemp(prefix='verify_exponents_'), 'sheet.html')
with contextlib.redirect_stdout(io.StringIO()):
    B.build(_tmp)
PAGE = B.series_links.strip(open(_tmp, encoding='utf-8').read())          # the page without the links between sheets (verify_series_links.py checks those)
os.remove(_tmp); os.rmdir(os.path.dirname(_tmp))
def page_has(text, what):
    ok(PAGE.count(text) == 1, what + ': the built page prints ' + text)
page_has("The laws in Rules 1 to 4 are ways of counting factors. The models in Rules 5 to 7 multiply a starting amount by the same factor once per period.", 'walkthrough intro')
page_has("You can enter fractions as 1/8 or 0.125; both are accepted. Sections A to E use the starred rules, and section F covers the unstarred one.", 'skill practice intro')
ok(F(1, 8) == F('0.125') and [s['sec'][0] for s in B.FLUENCY] == list('ABCDEF') and B.FLUENCY[5]['sec'].startswith('F. Less common')
   and B.FLUENCY[4]['sec'] == 'E. Half-life, doubling time and compound interest', 'skill practice intro: sections A to E, then F for the unstarred rule')
page_has("Twelve SAT-style questions in the two digital-test formats", 'practice intro'); ok(len(G) == 12, 'practice intro: twelve questions')
page_has("chip means the question uses one of the starred rules from tab 1.", 'practice intro: where the starred rules are')
page_has("These eight questions build on the practice set", 'challenge intro'); ok(len(Cq) == 8, 'challenge intro: eight questions')
ok(PAGE.count("RK_RULE_KEY.replace(/:rule$/, ':progress2')") == 1 and "':progress')" not in PAGE and PAGE.count("var RK_RULE_KEY = 'sat-exponents-sheet:rule';") == 1,
   'saved answers: stored under the new key, because the question lists changed length')

ok(graded == 8 + 34 + 12 + 8 + 6 + 3 == 71, 'graded items: %d' % graded)
print('verify_exponents: %d checks passed' % n_checks)
