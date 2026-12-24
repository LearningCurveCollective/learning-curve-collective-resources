#!/usr/bin/env python3
"""Check the mathematics in Number Theory 8: The Chinese Remainder Theorem.

0. The generated parts (body_top.html, tabs_a.html, tabs_b.html) match what build_parts.py makes from the templates.
1. Structured data: every drill answer is recomputed from its numbers (a system of congruences is solved by trying every
   number below the least common multiple of the moduli); proof-builder orders are exactly the orders the dependency
   tables below allow.
2. Scanner: every statement inside $...$ anywhere in the sheet is read. Each side of a chain that is purely numeric is
   evaluated, and the numeric sides must agree: 38 = 5 \\cdot 7 + 3, 4 \\cdot 22 + 2 \\cdot 56 = 200 \\equiv 46 \\pmod{77},
   \\varphi(72) = \\varphi(8)\\,\\varphi(9) = 4 \\cdot 6 = 24, \\operatorname{lcm}(4, 6) = 12. A congruence with no \\pmod takes
   its modulus from the nearest "modulo $n$" in the same unit of text. A purely numeric statement the scanner cannot read
   is reported.
3. Division lines X = q \\cdot n + r: the remainder is smaller than the divisor.
4. Tables: every table is rebuilt cell by cell (the walk through the remainders, the grids, the building blocks, the
   formula tables, the totients).
5. Lists: every list of three or more numbers is recognised (a class listed from its first member, the remainders of
   such a list, units, divisors, solutions spaced by the modulus, a list named in the reviewed set) or reported.
6. Systems of congruences: wherever a sentence gives congruences for x and then a class, the class is the solution of
   the system; "no solution" and "has a solution" are tested with the greatest common divisor; the congruences for one
   letter inside a worked solution all have the same solutions. Quiz keys; theorems by brute force; cheat-sheet figure
   labels; sentences tied to computed values; label numbering; numbered references; fingerprints of every unit.
Usage: python3 -B verify.py            (exit code 1 on any failure)
       python3 -B verify.py --leftover  (also list the statements with numbers that no check evaluates)
       python3 -B verify.py --pin       (record the fingerprints after a full reading)
Set NT8_SKIP_SYNC=1 to skip step 0 (used by the planted-error tests, which change the generated parts on purpose).
NT8_FAST=1 skips the brute-force theorem checks, NT8_NO_PINS=1 skips the fingerprints."""
import hashlib, html as _html, itertools, math, os, re, sys
from fractions import Fraction as F
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import content_data as C

fails, checks = [], 0
def check(cond, label):
    global checks
    checks += 1
    if not cond:
        fails.append(label)
A = check
g = math.gcd

def rd(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()

# ───────── number helpers (written separately from nt8.py and from the page's JavaScript; brute force wherever it is cheap) ─────────
def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))
PRIMES = [n for n in range(2, 2000) if is_prime(n)]
_PHI = {}
def phi(n):
    """Euler's totient by the definition: count the a from 1 to n with gcd(a, n) = 1."""
    if n not in _PHI:
        _PHI[n] = sum(1 for a in range(1, n + 1) if g(a, n) == 1)
    return _PHI[n]
def cop(n):
    """The numbers from 1 to n that are coprime to n: for n >= 2, the units modulo n."""
    return [a for a in range(1, n + 1) if g(a, n) == 1]
def divs(n):
    return [d for d in range(1, n + 1) if n % d == 0]
def pfs(n):
    return [p for p in range(2, n + 1) if n % p == 0 and is_prime(p)]
def fz(n):
    out = []
    for p in pfs(n):
        e = 0
        while n % p ** (e + 1) == 0:
            e += 1
        out.append((p, e))
    return out
def inv(a, n):
    """The inverse of a modulo n from 0 to n - 1, by trying every class; None when there is none."""
    if n < 1:
        return None
    for x in range(n):
        if (a * x - 1) % n == 0:
            return x
    return None
def mpow(a, e, n):
    """a^e modulo n by multiplying e times (for e up to 5000), otherwise by squaring; never Python's pow, so that the
    page's numbers are checked by a second route."""
    if e <= 5000:
        v = 1 % n
        for _ in range(e):
            v = (v * a) % n
        return v
    v, sq = 1 % n, a % n
    while e:
        if e & 1:
            v = (v * sq) % n
        sq = (sq * sq) % n
        e >>= 1
    return v
def plist(a, n, k):
    """The remainders of a^1, a^2, ..., a^k modulo n."""
    out, v = [], 1
    for _ in range(k):
        v = (v * a) % n
        out.append(v)
    return out
_ORD = {}
def order(a, n):
    """The smallest k >= 1 with a^k = 1 modulo n, by listing powers; None when a is not a unit."""
    if (a, n) not in _ORD:
        r = None
        if n >= 2 and g(a, n) == 1:
            v, k = a % n, 1
            while v != 1:
                v = (v * a) % n; k += 1
            r = k
        _ORD[(a, n)] = r
    return _ORD[(a, n)]
def proots(n):
    return [a for a in cop(n) if order(a, n) == phi(n)] if n >= 2 else []
def binstr(e):
    """The binary digits of e, by repeated division by 2."""
    s = ''
    while e:
        s = str(e % 2) + s; e //= 2
    return s or '0'
def bsum(e):
    """16 + 4 + 2 + 1: the powers of 2 that add up to e, largest first."""
    b = binstr(e)
    return [2 ** (len(b) - 1 - i) for i, ch in enumerate(b) if ch == '1']
def sqm_cost(e):
    b = binstr(e)
    return (len(b) - 1) + (b.count('1') - 1)
def sep(n):
    s = '{:,}'.format(abs(n)).replace(',', '{,}') if abs(n) >= 10000 else str(abs(n))
    return ('-' if n < 0 else '') + s
def pft(n):
    return ' \\cdot '.join(('%d^%d' % (p, e) if e < 10 else '%d^{%d}' % (p, e)) if e > 1 else str(p) for p, e in fz(n))
def pm(n):
    return '\\pmod %d' % n if n < 10 else '\\pmod{%d}' % n
def ex(a, e):
    return '%d^%d' % (a, e) if 0 <= e < 10 else '%d^{%d}' % (a, e)
J = lambda L: ', '.join(map(str, L))
def AND(L):
    L = ['$%s$' % v for v in L]
    return L[0] if len(L) == 1 else ', '.join(L[:-1]) + ' and ' + L[-1]
def lcm(a, b):
    return a * b // g(a, b)
def lcml(L):
    v = 1
    for n in L:
        v = lcm(v, n)
    return v
def sols(pairs):
    """Every x from 0 to L - 1 with x = a modulo n for each pair (a, n), found by trying each x; L is the least common
    multiple of the moduli. Returns (list, L)."""
    L = lcml(n for _a, n in pairs)
    return [x for x in range(L) if all((x - a) % n == 0 for a, n in pairs)], L
def crt(*pairs):
    """The one solution from 0 to L - 1, or None when there is none."""
    S, _L = sols(pairs)
    return S[0] if len(S) == 1 else None
def clist(a, n, upto):
    """a, a + n, a + 2n, ..., ending at upto."""
    return list(range(a, upto + 1, n))
def pairwise(L):
    return all(g(x, y) == 1 for i, x in enumerate(L) for y in L[i + 1:])
A(all(mpow(a, e, n) == pow(a, e, n) for a in (2, 3, 7, 10, 123) for e in (0, 1, 13, 90, 5001, 1000000) for n in (1, 7, 55, 100, 9999)), 'self-test: the two ways of computing a power agree with each other')
A(binstr(13) == '1101' and bsum(23) == [16, 4, 2, 1] and sqm_cost(13) == 5 and order(3, 7) == 6 and order(2, 10) is None and proots(7) == [3, 5], 'self-test: binary forms, orders and primitive roots')
A(sols([(2, 3), (3, 5)]) == ([8], 15) and crt((2, 3), (3, 5), (2, 7)) == 23 and sols([(1, 4), (2, 6)]) == ([], 12) and sols([(1, 4), (3, 6)]) == ([9], 12) and sols([(1, 2), (1, 4)])[0] == [1]
  and clist(2, 5, 17) == [2, 7, 12, 17] and pairwise([4, 9, 25]) and not pairwise([6, 10, 15]), 'self-test: systems of congruences solved by trying every number')

# ───────── 0. generated parts are up to date ─────────
if not os.environ.get('NT8_SKIP_SYNC'):
    import build_parts
    for stem in ('body_top', 'tabs_a', 'tabs_b'):
        A(build_parts.expand(rd(stem + '.tpl.html'), stem)[0] == rd(stem + '.html'),
          stem + '.html is not what build_parts.py makes from ' + stem + '.tpl.html (run assemble.py, and edit the template, not the generated file)')

body_top, tabs_a, tabs_b, practice, fc = rd('body_top.html'), rd('tabs_a.html'), rd('tabs_b.html'), rd('practice.html'), rd('fc_data.txt')
cdata, appjs = rd('content_data.py'), rd('app.js')
NAMES = {id(body_top): 'body_top.html', id(tabs_a): 'tabs_a.html', id(tabs_b): 'tabs_b.html', id(practice): 'practice.html', id(fc): 'fc_data.txt', id(cdata): 'content_data.py'}
fcards = fc.strip().split('\n---\n')

# ───────── 1. structured data ─────────
VERIFIED_DRILL = {}
def divline(x, n):
    """$123 = 10 \\cdot 12 + 3$ as the solutions print a division; with no remainder, $50 = 5 \\cdot 10$."""
    q, r = divmod(x, n)
    return '%d = %d \\cdot %d' % (x, q, n) + (' + %d' % r if r else '')
# the true-or-false items: each statement with the truth value computed here
_XY = [(x, y) for x in range(0, 80) for y in range(0, 80)]
TF = {
    'If $x \\equiv y \\pmod 4$ and $x \\equiv y \\pmod 6$, then $x \\equiv y \\pmod{24}$.': all((x - y) % 24 == 0 for x, y in _XY if (x - y) % 4 == 0 and (x - y) % 6 == 0),
    'If $x \\equiv y \\pmod 4$ and $x \\equiv y \\pmod 9$, then $x \\equiv y \\pmod{36}$.': all((x - y) % 36 == 0 for x, y in _XY if (x - y) % 4 == 0 and (x - y) % 9 == 0),
    'The moduli $6$, $10$, $15$ are pairwise coprime, because no prime divides all three.': pairwise([6, 10, 15]),
    'The pair $x \\equiv 2 \\pmod 6$, $x \\equiv 5 \\pmod 9$ has a solution.': bool(sols([(2, 6), (5, 9)])[0]),
    'The pair $x \\equiv 1 \\pmod 6$, $x \\equiv 4 \\pmod 8$ has a solution.': bool(sols([(1, 6), (4, 8)])[0]),
}
_s69 = sols([(2, 6), (5, 9)])
TF_SOL = {
    'If $x \\equiv y \\pmod 4$ and $x \\equiv y \\pmod 6$, then $x \\equiv y \\pmod{24}$.':
        ('Theorem 1 needs coprime moduli, and $\\gcd(4, 6) = %d$. A counterexample: $12 \\equiv 0$ modulo $4$ and modulo $6$, but $12$ is not congruent to $0$ modulo $24$. What does follow is $x \\equiv y \\pmod{%d}$, with the least common multiple.' % (g(4, 6), lcm(4, 6)),
         g(4, 6) > 1 and 12 % 4 == 0 and 12 % 6 == 0 and 12 % 24 != 0 and all((x - y) % 12 == 0 for x, y in _XY if (x - y) % 4 == 0 and (x - y) % 6 == 0)),
    'If $x \\equiv y \\pmod 4$ and $x \\equiv y \\pmod 9$, then $x \\equiv y \\pmod{36}$.': ('$\\gcd(4, 9) = %d$, so this is Theorem 1 with $m = 4$ and $n = 9$.' % g(4, 9), g(4, 9) == 1 and 4 * 9 == 36),
    'The moduli $6$, $10$, $15$ are pairwise coprime, because no prime divides all three.':
        ('Pairwise coprime asks for more: every two of the moduli must have greatest common divisor $1$. Here $\\gcd(6, 10) = %d$, $\\gcd(6, 15) = %d$ and $\\gcd(10, 15) = %d$.' % (g(6, 10), g(6, 15), g(10, 15)),
         g(g(6, 10), 15) == 1 and min(g(6, 10), g(6, 15), g(10, 15)) > 1),
    'The pair $x \\equiv 2 \\pmod 6$, $x \\equiv 5 \\pmod 9$ has a solution.':
        ('$\\gcd(6, 9) = %d$, and $%d$ divides $5 - 2 = %d$, so Theorem 7 gives a solution. One solution is $%d = %d \\cdot 6 + 2 = %d \\cdot 9 + 5$, and all solutions are $x \\equiv %d \\pmod{%d}$.'
         % (g(6, 9), g(6, 9), 5 - 2, _s69[0][0], _s69[0][0] // 6, _s69[0][0] // 9, _s69[0][0], _s69[1]), (5 - 2) % g(6, 9) == 0 and len(_s69[0]) == 1 and _s69[1] == lcm(6, 9)),
    'The pair $x \\equiv 1 \\pmod 6$, $x \\equiv 4 \\pmod 8$ has a solution.':
        ('$\\gcd(6, 8) = %d$, and $%d$ does not divide $4 - 1 = %d$. The first congruence makes $x$ odd, and the second makes it even.' % (g(6, 8), g(6, 8), 4 - 1),
         (4 - 1) % g(6, 8) != 0 and all(x % 2 == 1 for x in range(60) if x % 6 == 1) and all(x % 2 == 0 for x in range(60) if x % 8 == 4)),
}
def _xq(a, n):
    return '$x \\equiv %d %s$' % (a, pm(n))
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k, typ, q, sol = d['kind'], d['type'], d['q'], d['sol']
    A(typ in ('num', 'pair', 'tf') and (typ != 'tf' or isinstance(d['ans'], bool)) and (typ != 'pair' or (len(d['ans']) == 2 and len(d['labels']) == 2)), lab + ': type and answer shape')
    A(typ == 'tf' or k in C.DRILL_HINT, lab + ': a hint exists for this kind')
    ver = VERIFIED_DRILL.setdefault(i + 1, set())
    if k == 'rems':
        x, m, n = d['x'], d['m'], d['n']
        A(typ == 'pair' and g(m, n) == 1 and 0 <= x < m * n and d['ans'] == [x % m, x % n] and d['labels'] == ['mod %d' % m, 'mod %d' % n]
          and q == 'In the grid for $m = %d$ and $n = %d$, which cell holds $x = %d$? Enter $%d \\bmod %d$ and $%d \\bmod %d$.' % (m, n, x, x, m, x, n), lab)
        A(sol == '$%s$ and $%s$. So $%d$ sits in row $%d$ and column $%d$.' % (divline(x, m), divline(x, n), x, x % m, x % n), lab + ': the solution is the two divisions and the cell')
        ver.update([x, m, n, x % m, x % n, x // m, x // n])
    elif k == 'pair':
        a, m, b, n = d['a'], d['m'], d['b'], d['n']; x = crt((a, m), (b, n)); L = clist(b, n, x)
        A(typ == 'num' and g(m, n) == 1 and 0 <= a < m and 0 <= b < n and d['ans'] == x and q == 'Solve %s, %s.' % (_xq(a, m), _xq(b, n)), lab)
        A(sol.startswith('The class of $%d$ modulo $%d$ starts $%s$' % (b, n, J(L))) and 'So $x = %d$' % x in sol, lab + ': the solution lists the class of the second remainder up to the answer')
        how = ['Their remainders modulo $%d$ are $%s$.' % (m, J([c % m for c in L])) in sol, ', and $%s$.' % divline(x, m) in sol,
               m == 2 and len(L) == 2 and 'The number $%d$ is %s, and $%d$ is %s.' % (L[0], 'odd' if L[0] % 2 else 'even', L[1], 'odd' if L[1] % 2 else 'even') in sol]
        A(sum(1 for h in how if h) == 1, lab + ': the solution shows why the last member of the list fits the first congruence')
        A(('and all solutions are $x \\equiv %d %s$.' % (x, pm(m * n)) in sol) != ('Check: $%s$ and $%s$.' % (divline(x, m), divline(x, n)) in sol), lab + ': the solution ends with the class of all solutions or with a check by division')
        ver.update([a, m, b, n, x, m * n] + L + [c % m for c in L] + [x // m, x // n])
    elif k == 'inv':
        a, n = d['a'], d['n']; v = inv(a, n)
        mq = re.fullmatch(r'Substitution into a congruence modulo \$(\d+)\$ leaves \$(\d+)t \\equiv (\d+) \\pmod\s*\{?(\d+)\}?\$\. Which inverse is needed\? Enter \$(\d+)\^\{-1\}\$ modulo \$(\d+)\$\.', q)
        A(typ == 'num' and v is not None and d['ans'] == v and mq and [int(t_) for t_ in mq.groups()][:2] == [n, a] and [int(t_) for t_ in mq.groups()][3:] == [n, a, n], lab)
        c = int(mq.group(3)) if mq else 0
        A(sol == '$%d \\cdot %d = %s$, so $%d^{-1} \\equiv %d %s$. Then $t \\equiv %d \\cdot %d = %d \\equiv %d$.' % (a, v, divline(a * v, n), a, v, pm(n), v, c, v * c, (v * c) % n) and (a * ((v * c) % n) - c) % n == 0 and v * c >= n,
          lab + ': the solution checks the inverse by division and uses it to solve for t')
        ver.update([a, n, v, a * v, a * v // n, c, v * c, (v * c) % n])
    elif k == 'tval':
        a, m, b, n = d['a'], d['m'], d['b'], d['n']; x = crt((a, m), (b, n)); t = (x - a) // m; I = inv(m, n); r = (b - a) % n
        A(typ == 'pair' and g(m, n) == 1 and 0 <= a < m and a < b < n and d['ans'] == [t, x] and d['labels'] == ['t', 'x'] and 0 <= t < n and x == a + m * t
          and q == 'To solve %s, %s, write $x = %d + %dt$. Enter the smallest $t \\ge 0$ that works, and then $x$.' % (_xq(a, m), _xq(b, n), a, m), lab)
        A(sol == '$%d + %dt \\equiv %d %s$ gives $%dt \\equiv %d %s$. The inverse of $%d$ modulo $%d$ is $%d$, since $%d \\cdot %d = %s$. So $t \\equiv %d \\cdot %d = %d \\equiv %d$, and $x = %d + %d \\cdot %d = %d$. Check: $%s$.'
          % (a, m, b, pm(n), m, r, pm(n), m, n, I, m, I, divline(m * I, n), I, r, I * r, t, a, m, t, x, divline(x, n)) and (I * r) % n == t and r == b - a and I * r >= n and m < n,
          lab + ': the solution is the substitution, the inverse with its check, t, x and a check by division')
        ver.update([a, m, b, n, r, I, m * I, m * I // n, I * r, t, x, x // n])
    elif k == 'block':
        m, n = d['m'], d['n']; u = crt((1, m), (0, n)); L = clist(n, n, u)
        A(typ == 'num' and g(m, n) == 1 and d['ans'] == u
          and q == 'For the moduli $%d$ and $%d$, find the building block $u$: the number from $0$ to $%d$ with $u \\equiv 1 %s$ and $u \\equiv 0 %s$.' % (m, n, m * n - 1, pm(m), pm(n)), lab)
        A(sol == '$u$ is a multiple of $%d$: try $%s$. Their remainders modulo $%d$ are $%s$. So $u = %d = %d \\cdot %d$, and $%d$ is the inverse of $%d$ modulo $%d$.'
          % (n, J(L), m, J([c % m for c in L]), u, n, u // n, u // n, n, m) and inv(n, m) == u // n and len(L) >= 3, lab + ': the solution tries the multiples of the other modulus and names the inverse')
        ver.update([m, n, m * n - 1, u, u // n] + L + [c % m for c in L])
    elif k == 'formula':
        a, m, b, n, u, v = d['a'], d['m'], d['b'], d['n'], d['u'], d['v']; s_ = a * u + b * v; x = crt((a, m), (b, n))
        A(typ == 'pair' and g(m, n) == 1 and u == crt((1, m), (0, n)) and v == crt((0, m), (1, n)) and d['ans'] == [s_, x] and s_ % (m * n) == x and d['labels'] == ['%du + %dv' % (a, b), 'x']
          and q == 'For the moduli $%d$ and $%d$ the blocks are $u = %d$ and $v = %d$. For %s, %s, enter $%du + %dv$, and then the solution $x$ from $0$ to $%d$.' % (m, n, u, v, _xq(a, m), _xq(b, n), a, b, m * n - 1), lab)
        A(sol == '$%d \\cdot %d + %d \\cdot %d = %d + %d = %d = %s$. So $x = %d$. Check: $%s$ and $%s$.' % (a, u, b, v, a * u, b * v, s_, divline(s_, m * n).split(' = ', 1)[1], x, divline(x, m), divline(x, n)) and s_ >= m * n,
          lab + ': the solution adds the two products, reduces the sum and checks the answer by division')
        ver.update([a, m, b, n, u, v, a * u, b * v, s_, s_ // (m * n), m * n, m * n - 1, x, x // m, x // n])
    elif k == 'three':
        a, m, b, n, c, kk = d['a'], d['m'], d['b'], d['n'], d['c'], d['k']; y = crt((a, m), (b, n)); x = crt((a, m), (b, n), (c, kk)); L2 = clist(y, m * n, x)
        A(typ == 'num' and pairwise([m, n, kk]) and d['ans'] == x and 0 <= a < m and 0 <= b < n and 0 <= c < kk and q == 'Solve %s, %s, %s.' % (_xq(a, m), _xq(b, n), _xq(c, kk)), lab)
        if a == b:
            first = 'The first two have equal remainders, so $x \\equiv %d %s$. The class of $%d$ modulo $%d$ starts $%s$, and their remainders modulo $%d$ are $%s$.' % (y, pm(m * n), y, m * n, J(L2), kk, J([v_ % kk for v_ in L2]))
            A(y == a, lab + ': equal remainders combine into the same remainder')
        else:
            L1 = clist(b, n, y)
            first = ('First two: the class of $%d$ modulo $%d$ starts $%s$, and $%s$, so $x \\equiv %d %s$. Then the class of $%d$ modulo $%d$ starts $%s$, with remainders $%s$ modulo $%d$.'
                     % (b, n, J(L1), divline(y, m), y, pm(m * n), y, m * n, J(L2), J([v_ % kk for v_ in L2]), kk))
            ver.update(L1 + [y // m])
        A(sol == first + ' So $x = %d$, and all solutions are $x \\equiv %d %s$.' % (x, x, pm(m * n * kk)), lab + ': the solution combines the first two congruences, lists the new class up to the answer and names the class of all solutions')
        ver.update([a, m, b, n, c, kk, y, x, m * n, m * n * kk] + L2 + [v_ % kk for v_ in L2])
    elif k == 'shared':
        a, m, b, n = d['a'], d['m'], d['b'], d['n']; S, L = sols([(a, m), (b, n)]); x = S[0] if S else None; gg = g(m, n)
        A(typ == 'pair' and gg > 1 and len(S) == 1 and d['ans'] == [x, L] and L == lcm(m, n) and d['labels'] == ['x', 'modulus'] and a < b and m < n
          and q == 'The pair %s, %s has a solution. Enter the smallest solution $x \\ge 0$, and then the modulus of the solution class.' % (_xq(a, m), _xq(b, n)), lab)
        Lc = clist(b, n, x) if S else []
        A(sol == '$\\gcd(%d, %d) = %d$ divides $%d - %d = %d$. The class of $%d$ modulo $%d$ starts $%s$, with remainders $%s$ modulo $%d$. So $x = %d$. The solutions are one class modulo $\\operatorname{lcm}(%d, %d) = %d$: $x \\equiv %d %s$.'
          % (m, n, gg, b, a, b - a, b, n, J(Lc), J([v_ % m for v_ in Lc]), m, x, m, n, L, x, pm(L)) and (b - a) % gg == 0, lab + ': the solution tests the difference, lists the class up to the answer and names the least common multiple')
        ver.update([a, m, b, n, gg, b - a, x, L] + Lc + [v_ % m for v_ in Lc])
    elif k == 'phi':
        n = d['n']; mq = re.fullmatch(r'What is \$\\varphi\((\d+)\)\$\? Note that \$(\d+) = (\d+) \\cdot (\d+) \\cdot (\d+)\$\.', q)
        parts = [int(t_) for t_ in mq.groups()[2:]] if mq else [1]
        A(typ == 'num' and mq and int(mq.group(1)) == int(mq.group(2)) == n == math.prod(parts) and pairwise(parts) and d['ans'] == phi(n) == math.prod(phi(p_) for p_ in parts), lab)
        A(sol == 'The parts %s are pairwise coprime, so $\\varphi(%d) = %s = %s = %d$.' % (', '.join('$%d$' % p_ for p_ in parts), n, '\\,'.join('\\varphi(%d)' % p_ for p_ in parts), ' \\cdot '.join(str(phi(p_)) for p_ in parts), phi(n)),
          lab + ': the solution names the parts, their totients and the product')
        ver.update([n, phi(n)] + parts + [phi(p_) for p_ in parts])
    elif k == 'split':
        a, e, m, n = d['a'], d['e'], d['m'], d['n']; v = mpow(a, e, m * n)
        A(typ == 'num' and is_prime(m) and is_prime(n) and m != n and a % m and a % n and d['ans'] == v and q == 'What is $%s \\bmod %d$? Find $%s$ modulo $%d$ and modulo $%d$ first, then combine.' % (ex(a, e), m * n, ex(a, e), m, n), lab)
        pieces, rems = [], []
        for p_ in (m, n):
            r = e % (p_ - 1)
            A(mpow(a, p_ - 1, p_) == 1 and (r == 0 or a ** r < p_), lab + ': Fermat for the prime %d, and the small power needs no further reduction' % p_)
            pieces.append('Modulo $%d$: $%s \\equiv 1$ and $%s$, so $%s \\equiv %s$.' % (p_, ex(a, p_ - 1), divline(e, p_ - 1), ex(a, e), '1' if r == 0 else '%s = %d' % (ex(a, r), a ** r)))
            rems.append(mpow(a, e, p_))
            ver.update([p_, p_ - 1, e // (p_ - 1), r, a ** r])
        A(sol == ' '.join(pieces) + ' The number from $0$ to $%d$ with %s and %s is $%d$.' % (m * n - 1, _xq(rems[0], m), _xq(rems[1], n), v) and crt((rems[0], m), (rems[1], n)) == v,
          lab + ': the solution reduces the exponent for each prime and combines the two remainders')
        ver.update([a, e, m, n, m * n, m * n - 1, v] + rems)
    elif k == 'tf':
        A(typ == 'tf' and q in TF and d['ans'] is TF[q], lab + ': the statement is on the list of true-or-false items, with the truth value computed there')
        A(q in TF_SOL and TF_SOL[q][1] and TF_SOL[q][0] in sol and ('The statement is ' + ('true' if d['ans'] else 'false')) not in sol, lab + ': the solution gives the reason with the computed numbers')
    else:
        A(False, lab + ': unknown drill kind ' + k)
A(len(C.DRILL) == 20 and 'All 20' in practice and 'Twenty prompts' in practice, 'twenty drill items, as the drill tab says')
A(sorted(set(d['kind'] for d in C.DRILL if d['type'] != 'tf')) == sorted(C.DRILL_HINT), 'the hints are for exactly the drill kinds that take a number')
A(sum(1 for d in C.DRILL if d['type'] == 'tf') == len(TF) == 5, 'five true-or-false items, each on the list above')
# the hints that name numbers belong to the one drill item of their kind
_one = {k_: [d for d in C.DRILL if d['kind'] == k_] for k_ in ('inv', 'tval', 'block', 'formula')}
A(all(len(v_) == 1 for v_ in _one.values()), 'the hints that name numbers are for kinds with one drill item each')
A(C.DRILL_HINT['inv'] == 'Try the multiples of %d and look for one that leaves the remainder 1 on division by %d.' % (_one['inv'][0]['a'], _one['inv'][0]['n']), 'the hint for the inverse names the numbers of its item')
A(C.DRILL_HINT['tval'] == 'Substitute x = %d + %dt into the second congruence. That leaves a congruence for t modulo %d, which needs the inverse of %d modulo %d.'
  % (_one['tval'][0]['a'], _one['tval'][0]['m'], _one['tval'][0]['n'], _one['tval'][0]['m'], _one['tval'][0]['n']), 'the hint for the substitution names the numbers of its item')
A(C.DRILL_HINT['block'] == 'The block is a multiple of %d. Try the multiples of %d in turn and look for the one that leaves 1 on division by %d.' % (_one['block'][0]['n'], _one['block'][0]['n'], _one['block'][0]['m']), 'the hint for the block names the numbers of its item')
A(C.DRILL_HINT['formula'] == 'Multiply each remainder by its own block, add, and reduce the sum modulo %d.' % (_one['formula'][0]['m'] * _one['formula'][0]['n']), 'the hint for the formula names the product of the moduli')
# proof builder: the accepted orders are exactly the orders in which every line comes after the lines it depends on
DEPS = {
    'Proof 1': {2: [1], 3: [0, 2], 4: [0, 2], 5: [3, 4]},
    'Proof 2': {2: [1], 3: [2], 4: [3], 5: [0, 4]},
    'Proof 3': {1: [0], 2: [1], 4: [2, 3], 5: [4]},
    'Proof 4': {1: [0], 2: [1], 3: [2], 4: [3], 5: [4]},
    'Proof 5': {3: [1, 2], 4: [3], 5: [0, 4]},
}
A(all(sorted((e_, l_) for l_, es in DEPS['Proof %d' % (i_ + 1)].items() for e_ in es) == sorted(C.PROOF_DEPS[i_]) for i_ in range(5)), 'the dependency tables here are the ones recorded beside the proofs in content_data.py')

for p in C.PROOFS:
    n_ = len(p['steps']); key = p['title'][:7]
    A(p['ref'] in ('t1', 't2', 't3', 't4', 't5') and 5 <= n_ <= 7 and all(len(s) == 2 and s[0] and s[1] for s in p['steps']), p['title'] + ': shape')
    A(all(sorted(alt) == list(range(n_)) and alt != list(range(n_)) for alt in p['alt']), p['title'] + ': each alternative order is a different arrangement of the same lines')
    deps = DEPS.get(key)
    if deps is None:
        A(False, p['title'] + ': no dependency table for this title (the proof builder has Proof 1 to Proof 5)'); continue
    if isinstance(deps, tuple):
        b1, b2, tail = deps
        allowed = sorted([b1 + b2 + tail, b2 + b1 + tail])
    else:
        allowed = sorted(list(o) for o in itertools.permutations(range(n_)) if all(all(o.index(d_) < o.index(i_) for d_ in deps.get(i_, [])) for i_ in range(n_)))
    A(sorted([list(range(n_))] + p['alt']) == allowed, p['title'] + ': the accepted orders are exactly the %d orders the dependency table allows' % len(allowed))
A(len(C.PROOFS) == 5 and 'Five proofs' in practice, 'five proofs, as the proof builder tab says')
A(len(C.CHECKLIST) == 12 and '0 of 12 mastered' in practice and all(c[0] in ('t1', 't2', 't3', 't4', 't5') for c in C.CHECKLIST), 'twelve checklist lines')
A(len(fcards) == 60 and all(len(c.split(' ||| ')) == 3 and c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards), 'sixty flashcards with known topic codes')
for qid in ('qa', 'qb'):
    A(len(C.QUIZ[qid]) == 10 and all(len(q['opts']) == 4 and len(set(q['opts'])) == 4 and re.fullmatch(r'tab [1-5]', q['ref']) for q in C.QUIZ[qid]), qid + ': ten questions with four different options')

# ───────── 2. scanner ─────────
FN = {'GCD': lambda x, y: g(x, y), 'LCM': lambda x, y: abs(x * y) // g(x, y) if x and y else 0, 'MIN': min, 'MAX': max}
def protect(m):
    """\\gcd(252, 105) -> GCD[252|105] so that the comma inside is not read as a separator."""
    def one(mm):
        name = {'\\gcd': 'GCD', '\\operatorname{lcm}': 'LCM', '\\min': 'MIN', '\\max': 'MAX'}[mm.group(1)]
        return '%s[%s|%s]' % (name, mm.group(2).strip(), mm.group(3).strip())
    return re.sub(r'(\\gcd|\\operatorname\{lcm\}|\\min|\\max)\(([^(),|]+),\s*(?:\\ )?\s*([^(),|]+)\)', one, m)

BIG_EXP = 4000
def py(expr, modn=None):
    """LaTeX numeric expression -> Python expression over Fractions, or None if it is not purely numeric.
    modn: inside a congruence modulo modn, a power with an exponent above BIG_EXP is replaced by its remainder."""
    e = expr.strip()
    def ord_(m):
        o = order(int(m.group(2)), int(m.group(1)))
        return m.group(0) if o is None else '(%d)' % o
    e = re.sub(r'\\operatorname\{ord\}_\{?(\d+)\}?\((\d+)\)', ord_, e)
    e = re.sub(r'(?<![\w.}])([01]+)_2(?![\d{])', lambda m: '(%d)' % int(m.group(1), 2), e)      # 1101_2 is thirteen
    e = e.replace('{,}', '').replace('\\,', '').replace('\\;', ' ').replace('\\!', '').replace('\\ ', ' ')
    e = re.sub(r'\\(?:left|right|bigl|bigr|big|Big)(?![a-zA-Z])', '', e)
    e = re.sub(r'\\cdot(?![a-zA-Z])|\\times(?![a-zA-Z])', '*', e)
    e = re.sub(r'\\div(?![a-zA-Z])', '/', e)
    e = re.sub(r'\\bmod(?![a-zA-Z])', '%', e)
    for _ in range(3):
        e = re.sub(r'\\d?frac\{([^{}]+)\}\{([^{}]+)\}', r'((\1)/(\2))', e)
    e = re.sub(r'\|(-?\d+)\|', lambda m: str(abs(int(m.group(1)))), e)
    def fn(m):
        two = [_arith(m.group(2)), _arith(m.group(3))]
        if None in two:
            return m.group(0)
        return str(FN[m.group(1)](two[0], two[1]))
    e = re.sub(r'(GCD|LCM|MIN|MAX)\[([^\[\]|]+)\|([^\[\]|]+)\]', fn, e)
    def inner(s):
        v = _val_plain(s)
        return int(v) if v is not None and v.denominator == 1 and v >= 1 else None
    def sqrt_(m):
        v = inner(m.group(1))
        if not v:
            return m.group(0)
        if math.isqrt(v) ** 2 == v:
            return str(math.isqrt(v))
        return '(%.9f)' % math.sqrt(v)                  # a square root that is not a whole number: only "\\approx" compares it
    e = phi_sub(e)
    e = re.sub(r'\\sqrt\{([^{}]+)\}', sqrt_, e)
    e = re.sub(r'(?<![\d.])(\d{1,2})!', lambda m: str(math.factorial(int(m.group(1)))), e)
    if modn:
        e = re.sub(r'(?<![\d.^])(\d+)\^\{(\d+)\}(?!\^)', lambda m: '(%d)' % mpow(int(m.group(1)), int(m.group(2)), modn) if int(m.group(2)) > BIG_EXP else m.group(0), e)
    if any(int(x) > BIG_EXP for x in re.findall(r'\^\{(\d+)\}', e)):
        return None
    e = re.sub(r'\^\{([^{}]+)\}', r'**(\1)', e)
    e = re.sub(r'\^(\d)', r'**\1', e)
    if not re.fullmatch(r'[0-9.+\-*/%() ]+', e) or not re.search(r'\d', e):
        return None
    e = re.sub(r'(\d|\))\s*\(', r'\1*(', e)          # 2(105) and (3 + 1)(2 + 1) mean multiplication
    e = re.sub(r'\)\s*(\d)', r')*\1', e)
    return re.sub(r'\d+(?:\.\d+)?', lambda m: "F('%s')" % m.group(0), e)
PHI_MAX = 20000
def phi_sub(e):
    """\\varphi( ... ) -> its value, when what is inside the brackets is a positive whole number (the brackets may hold a
    fraction or a product, as in \\varphi((48)/(4)))."""
    out, i = '', 0
    while True:
        j = e.find('\\varphi(', i)
        if j < 0:
            return out + e[i:]
        k, depth = j + 7, 0                             # e[k] is the opening bracket
        while k < len(e):
            depth += e[k] == '('; depth -= e[k] == ')'
            if depth == 0:
                break
            k += 1
        if k >= len(e):
            return out + e[i:]
        v = val(e[j + 8:k])
        if v is not None and v.denominator == 1 and 1 <= v <= PHI_MAX:
            out += e[i:j] + '(%d)' % phi(int(v))
        else:
            out += e[i:k + 1]
        i = k + 1
def _arith(s):
    """A whole number written as a small sum, difference or product (\\gcd(4 - 1, 15)), or None."""
    t = s.replace('\\cdot', '*').replace('*', ' * ').strip()
    if not re.fullmatch(r'[0-9+\-* ]+', t) or not re.search(r'\d', t):
        return None
    try:
        return int(eval(t, {'__builtins__': {}}))
    except Exception:
        return None
def _val_plain(s):
    t = s.replace('{,}', '').replace('\\cdot', '*').strip()
    t = re.sub(r'\^\{(\d+)\}', r'**\1', t); t = re.sub(r'\^(\d)', r'**\1', t)
    if not re.fullmatch(r'[0-9+*() ]+', t):
        return None
    try:
        return F(eval(t, {'__builtins__': {}}))
    except Exception:
        return None
def val(expr, modn=None):
    e = py(expr, modn)
    if e is None:
        return None
    try:
        return eval(e, {'__builtins__': {}, 'F': F})
    except Exception:
        return None

REL = re.compile(r'(\\leq?(?![a-zA-Z])|\\geq?(?![a-zA-Z])|\\neq?(?![a-zA-Z])|\\approx(?![a-zA-Z])|=|<|>)')
RELF = {'<': lambda x, y: x < y, '>': lambda x, y: x > y, '\\le': lambda x, y: x <= y, '\\leq': lambda x, y: x <= y,
        '\\ge': lambda x, y: x >= y, '\\geq': lambda x, y: x >= y, '\\ne': lambda x, y: x != y, '\\neq': lambda x, y: x != y,
        '\\approx': None}                             # handled in evaluate(): within half a unit of the last decimal place printed
def approx_ok(x, y, raw):
    mm = re.search(r'\.(\d+)\s*$', raw.strip())
    return abs(x - y) <= F(1, 2 * 10 ** (len(mm.group(1)) if mm else 0))
def split_top(s):
    out, depth, cur = [], 0, ''
    for ch in s:
        if ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth -= 1
        if ch in ',;' and depth <= 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    return out + [cur]
def statements(seg):
    """The separate statements inside one $...$ or $$...$$."""
    m = _html.unescape(seg).strip().replace('{,}', '').replace('\\,', ' ').replace('\\;', ' ').replace('\\!', '')
    m = re.sub(r'\\boxed\{(.*)\}', r'\1', m, flags=re.S)
    m = re.sub(r'\\begin\{aligned\}|\\end\{aligned\}', ' ', m)
    rows, out = [r.strip() for r in m.split('\\\\')], []
    for r in rows:
        if r.startswith('&') and REL.match(r[1:].strip()) and out:
            out[-1] += ' ' + r[1:].strip()
        else:
            out.append(r.replace('&', ' '))
    stmts = []
    for r in out:
        r = re.sub(r'\\(?:quad|qquad)(?![a-zA-Z])|\\text\{[^}]*\}|\\iff(?![a-zA-Z])|\\Longrightarrow|\\Rightarrow|\\implies|\\l?dots(?![a-zA-Z])', ' ; ', r)
        stmts += [p.strip().rstrip('.').strip() for p in split_top(protect(r))]
    return [s for s in stmts if s]
def letters(stmt):
    return re.search(r'[A-Za-z]', re.sub(r'\\[a-zA-Z]+|GCD|LCM|MIN|MAX|NOINV|_2(?![\d{])', '', stmt)) is not None

# Statements printed false on purpose (outside the quiz distractors and the false drill statements): none in this sheet so far.
INTENDED_FALSE = set()
# Statements with their own check elsewhere: none in this sheet.
OWN_CHECK = set()
# What names a modulus in this sheet: "modulo $7$", "modulo $n = 3$", "modulo $12 = 2^2 \cdot 3$", \pmod{n}, \bmod n, (mod n),
# the subscript of \operatorname{ord}_{n}, a given "$n = 10$" or "$p = 13$" (the key of every section makes n and p the
# modulus), and the phrases "last digit" (modulo 10) and "last two digits" (modulo 100).
MODCTX = re.compile(r'[Mm]odulo \$(?:[a-z] = )?(\d+)(?=\$| =)|\\pmod\s*\{?(\d+)\}?|\\bmod\s*\{?(\d+)\}?|\(mod (\d+)\)|modulo (\d+)\b|\\operatorname\{ord\}_\{?(\d+)\}?\(|\$[np] = (\d+)\$|(last two digits)|(last digits?\b)')
def _mod_of(mm):
    if mm.group(8):
        return 100
    if mm.group(9):
        return 10
    return int(next(v for v in mm.groups()[:7] if v))
SENT_END = re.compile(r'\.\s|</li>|</p>|</td>|</div>|<br>|\|\|\||\n---\n|;\s')
def nearest_mod(text, start, end, window=900):
    """The modulus a reader would use for the segment text[start:end]: the one named nearest to it, by "modulo $n$",
    \\pmod{n}, \\bmod n or (mod n). A modulus named before the segment counts from up to `window` characters back; one
    named after it counts only inside the same sentence, and it wins a tie. None when there is none."""
    best = None
    for mm in MODCTX.finditer(text, max(0, start - window), min(len(text), end + 200)):
        if mm.start() >= end:
            if SENT_END.search(text, end, mm.start()):
                break
            d = (mm.start() - end, 0)
        elif mm.end() <= start:
            d = (start - mm.end(), 1)
        else:
            d = (0, 0)
        if best is None or d < best[0]:
            best = (d, _mod_of(mm))
    return best[1] if best else None
NOINV = object()
def modprep(side, n):
    """Inside a congruence modulo n: a^{-1} is the inverse of a, (expr)^{-1} the inverse of its value, a \\div b and \\frac{a}{b} are a times the inverse of b."""
    def inv_s(v):
        x = inv(v, n); return ' NOINV ' if x is None else '(%d)' % x
    side = re.sub(r'(?<![\w}])(-?\d+)\^\{-1\}', lambda m: inv_s(int(m.group(1))), side)
    def paren_inv(m):
        v = val(m.group(1)); return ' NOINV ' if v is None or v.denominator != 1 else inv_s(int(v))
    side = re.sub(r'\(([^()]+)\)\^\{-1\}', paren_inv, side)
    side = re.sub(r'(-?\d+)\s*\\div\s*(-?\d+)', lambda m: ' NOINV ' if inv(int(m.group(2)), n) is None else '(%s * %d)' % (m.group(1), inv(int(m.group(2)), n)), side)
    side = re.sub(r'\\d?frac\{(-?\d+)\}\{(-?\d+)\}', lambda m: ' NOINV ' if inv(int(m.group(2)), n) is None else '(%s * %d)' % (m.group(1), inv(int(m.group(2)), n)), side)
    return side
def chain_val(side, n=None):
    """One side of a congruence, which may be an '=' chain: its numeric parts must agree. Returns the value, None (nothing numeric), or False (a false '=')."""
    if n is not None:
        side = modprep(side, n)
    if 'NOINV' in side:
        return False
    nums, red = [], []
    for p in side.split('='):
        v = val(p)
        if v is None and n is not None:
            v = val(p, n)
            if v is not None:
                red.append(v); continue
        if v is not None:
            nums.append(v)
    if not nums and not red:
        return None
    if any(v != nums[0] for v in nums):
        return False
    base = nums[0] if nums else red[0]
    if any(v.denominator != 1 or base.denominator != 1 or (v - base) % n for v in red):
        return False
    return base

scanned, unparsed, leftover, modctx_used = 0, [], [], 0
def evaluate(stmt, modctx=None):
    """True / False when the statement could be checked, None when it has nothing numeric to compare.
    modctx: the modulus named near the statement, used when the statement has no \\pmod of its own."""
    global modctx_used
    for mm in re.finditer(r'\\operatorname\{ord\}_\{?(\d+)\}?\((\d+)\)', stmt):
        if order(int(mm.group(2)), int(mm.group(1))) is None:
            return False                                 # a class that is not a unit has no order
    if ('^{-1}' in stmt or '\\div' in stmt) and '\\equiv' not in stmt and '\\pmod' not in stmt and REL.search(stmt) and modctx:
        stmt = re.sub(r'(?<![<>\\])=(?!=)', ' \\\\equiv ', stmt)        # modulo n, "=" between classes means the same as \equiv
    if '\\equiv' in stmt:
        mm = re.search(r'\\pmod\s*\{?(\d+)\}?|\(\\bmod\s*(\d+)\)', stmt)
        if mm:
            n = int(mm.group(1) or mm.group(2)); body = stmt[:mm.start()] + stmt[mm.end():]
        elif modctx:
            n = modctx; body = stmt; modctx_used += 1
        else:
            # no modulus to read the congruence with (usually a letter on one side): the numeric "=" chains inside
            # its sides are still checked, so "$x \\equiv 53 \\cdot 5 = 265 = 4 \\cdot 60 + 25$" fails if the arithmetic is wrong
            bad = False
            for side in stmt.split('\\equiv'):
                if '=' in side and '^{-1}' not in side and '\\div' not in side and '\\frac' not in side:   # an inverse needs the modulus
                    vals = [val(s) for s in side.split('=')]
                    if all(v is not None for v in vals) and any(v != vals[0] for v in vals):
                        bad = True
            return False if bad else None
        if '\\not\\equiv' in body:
            two = [chain_val(s, n) for s in body.split('\\not\\equiv')]
            if len(two) != 2 or any(s is None for s in two):
                return None
            if any(s is False for s in two):
                return False
            return (two[0] - two[1]) % n != 0
        sides = [chain_val(s, n) for s in body.split('\\equiv')]
        if any(s is False for s in sides):
            return False
        nums = [s for s in sides if s is not None]
        if len(nums) < 2 or any(s.denominator != 1 for s in nums):
            return None
        return all((s - nums[0]) % n == 0 for s in nums)
    if re.search(r'\\n?mid(?![a-zA-Z])', stmt):
        mm = re.fullmatch(r'(.+?)\\(n?)mid(?![a-zA-Z])(.+)', stmt)
        if mm and '=' in mm.group(3):
            tail = [val(s) for s in mm.group(3).split('=')]
            if any(t is None for t in tail) or any(t != tail[0] for t in tail):
                return None if any(t is None for t in tail) else False
            a, b = val(mm.group(1)), tail[0]
        else:
            a, b = (val(mm.group(1)), val(mm.group(3))) if mm else (None, None)
        if a is None or b is None or a <= 0:
            return None
        return ((b / a).denominator == 1) != (mm.group(2) == 'n')
    parts = REL.split(stmt)
    if len(parts) < 3:
        return None
    raws = parts[0::2]
    sides, ops = [val(s) for s in raws], parts[1::2]
    made, ok, group = 0, True, [sides[0]]
    for idx, (op, left, right) in enumerate(zip(ops, sides, sides[1:])):
        if op == '=':
            group.append(right)
            continue
        nums = [s for s in group if s is not None]
        if len(nums) >= 2:
            made += 1; ok = ok and all(s == nums[0] for s in nums)
        if left is not None and right is not None:
            made += 1; ok = ok and (approx_ok(left, right, raws[idx + 1]) if op == '\\approx' else RELF[op](left, right))
        group = [right]
    nums = [s for s in group if s is not None]
    if len(nums) >= 2:
        made += 1; ok = ok and all(s == nums[0] for s in nums)
    return ok if made else None

COL_TABLE = re.compile(r'<table class="cmp">.*?</table>', flags=re.S)
def col_mod(mm):
    """Inside a table whose column heading names a modulus ("Part modulo $3$"), every congruence of that column is read with it."""
    t = mm.group(0)
    rows = re.findall(r'<tr[^>]*>.*?</tr>', t, flags=re.S)
    if not rows:
        return t
    heads = [re.search(r'[Mm]odulo \$(\d+)\$', h) for h in re.findall(r'<th[^>]*>(.*?)</th>', rows[0], flags=re.S)]
    if not any(heads):
        return t
    out = t
    for r in rows[1:]:
        cells = re.findall(r'<td[^>]*>.*?</td>', r, flags=re.S)
        new_r = r
        for h, c in zip(heads, cells):
            if h:
                c2 = re.sub(r'\$([^$]*\\equiv[^$]*)\$', lambda m: m.group(0) if '\\pmod' in m.group(1) else '$%s \\pmod{%s}$' % (m.group(1), h.group(1)), c)
                new_r = new_r.replace(c, c2, 1)
        out = out.replace(r, new_r, 1)
    return out
def prep(text):
    # a formula that continues in the next one ("$...$ $= ...$", cut by hand or by a line break so that it can wrap) is read as one;
    # inside a table whose column heading names a modulus, every congruence of the column is read with that modulus
    return COL_TABLE.sub(col_mod, re.sub(r'\$(?:<br>| )\$(?==)', ' ', text))
OR_RE = re.compile(r'\$([^$]+)\$ or \$([^$]+)\$')
either_or = 0
def needs_ctx(stmt):
    return ('\\equiv' in stmt and '\\pmod' not in stmt and '\\bmod' not in stmt) or (('^{-1}' in stmt or '\\div' in stmt) and '\\pmod' not in stmt and REL.search(stmt) is not None)
def scan(text, where, context=''):
    """context: text that is read only for the nearest modulus (a drill question, whose solution is scanned on its own)."""
    global scanned, either_or
    text = prep(text)
    full, off = (context + ' ' + text, len(context) + 1) if context else (text, 0)
    def either(mm):
        global either_or
        a, b = [statements(x) for x in (mm.group(1), mm.group(2))]
        if len(a) != 1 or len(b) != 1 or not ('\\mid' in a[0] and '\\mid' in b[0]):
            return mm.group(0)
        va, vb = evaluate(a[0]), evaluate(b[0])
        if va is None and vb is None:
            return mm.group(0)
        either_or += 1
        if va is not None and vb is not None:
            A(va or vb, '%s: neither side is true  $%s$ or $%s$' % (where, a[0], b[0]))
        return ' '
    text = OR_RE.sub(either, text)
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S):
        seg = mm.group(1) or mm.group(2)
        ctx = None
        for stmt in statements(seg):
            if not re.search(r'\d', stmt):
                continue
            if needs_ctx(stmt) and not letters(stmt):
                ctx = ctx or nearest_mod(full, mm.start() + off, mm.end() + off)
                if ctx is None:
                    unparsed.append('%s: a congruence or inverse with no modulus near it  $%s$' % (where, stmt))
                    continue
            ok = evaluate(stmt, ctx)
            if stmt in OWN_CHECK:
                leftover.append((where, stmt)); continue
            if ok is None:
                if not letters(stmt) and (REL.search(stmt) or '\\mid' in stmt or '\\nmid' in stmt or '\\equiv' in stmt):
                    unparsed.append('%s: numeric statement not evaluated  $%s$' % (where, stmt))
                else:
                    leftover.append((where, stmt))
                continue
            scanned += 1
            A(ok or stmt in INTENDED_FALSE, '%s: false statement  $%s$' % (where, stmt))

def nosvg(t):
    return re.sub(r'<svg.*?</svg>', ' ', t, flags=re.S)
for src in (body_top, tabs_a, tabs_b, practice, fc):
    scan(nosvg(src), NAMES[id(src)])
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        scan(q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'], '%s q%d' % (qid, i + 1))   # distractors are checked in section 7
for i, d in enumerate(C.DRILL):
    if not (d['type'] == 'tf' and d['ans'] is False):
        scan(d['q'], 'drill %d question' % (i + 1))
    scan(d['sol'], 'drill %d solution' % (i + 1), context=d['q'])
for p in C.PROOFS:
    scan(p['claim'] + ' ' + ' '.join(s[0] + ' ' + s[1] for s in p['steps']), p['title'])
for k, h in C.DRILL_HINT.items():
    scan(h, 'hint ' + k)
for c in C.CHECKLIST:
    scan(' '.join(x for x in c if isinstance(x, str)), 'checklist')
for u in unparsed:
    A(False, u)
A(scanned >= 400, 'the scanner evaluated %d statements (expected at least 400)' % scanned)
A(modctx_used >= 3, 'only %d congruences took their modulus from the text around them (expected at least 3)' % modctx_used)


# ───────── units of text (a card, an example, a flashcard, a quiz or drill item) ─────────
UNIT_SPLIT = r'(?=<h3|<h4|<div class="(?:rule-ex|idea-box|warning-box|cs-row|card|technique-section|step-example|proof)|<button class="(?:example|solution)-toggle")'
def unit_label(src, u):
    return '%s [%s]' % (NAMES[id(src)], re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', u)).strip()[:60])
quiz_text = {qid: [q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'] for q in qs] for qid, qs in C.QUIZ.items()}
drill_text = [('' if (d['type'] == 'tf' and d['ans'] is False) else d['q'] + ' ') + d['sol'] for d in C.DRILL]
UNITS = []
for src in (body_top, tabs_a, tabs_b, practice):
    for u in re.split(UNIT_SPLIT, nosvg(src)):
        UNITS.append((unit_label(src, u), u))
for ci, c in enumerate(fcards):
    UNITS.append(('flashcard %d' % (ci + 1), c))
for qid, qs in quiz_text.items():
    for i, s in enumerate(qs):
        UNITS.append(('%s q%d' % (qid, i + 1), s))
for i, s in enumerate(drill_text):
    UNITS.append(('drill %d' % (i + 1), s))
for p in C.PROOFS:
    UNITS.append(('proof builder: ' + p['title'], p['claim'] + ' ' + ' '.join(s[0] + ' ' + s[1] for s in p['steps'])))
VERIFIED = {}
def ver(label):
    return VERIFIED.setdefault(label, set())
for i in VERIFIED_DRILL:
    ver('drill %d' % i).update(VERIFIED_DRILL[i])

# ───────── 3. division lines ─────────
# A line of the shape X = q \cdot n + r is a division with remainder in this sheet: the scanner checks its arithmetic,
# and here the remainder has to be smaller than the divisor n (0 <= r < n). A line that is not a division is listed
# in DIV_OK with the reason.
DIVLINE = re.compile(r'(?<![\d^{(_])(?<!\\cdot )(\d[\d{},]*) = (\d[\d{},]*) \\cdot (\d[\d{},]*) \+ (\d+)(?![\d^_({]| \\cdot| \+)')
DIV_OK = set()
def num(s):
    return int(s.replace('{,}', ''))
all_lines, runs = 0, 0
for label, text in UNITS:
    for mm in DIVLINE.finditer(text):
        X, q, Y, r = (num(v) for v in mm.groups())
        all_lines += 1
        lab = '%s: line %d = %d * %d + %d' % (label, X, q, Y, r)
        A(X == q * Y + r, lab + ' arithmetic')
        A(0 <= r < Y or (X, q, Y, r) in DIV_OK, lab + ': the remainder is not smaller than the divisor')
        ver(label).update([X, q, Y, r])
A(all_lines >= 120, 'only %d division lines X = q * n + r were found (expected at least 120)' % all_lines)

# ───────── 4. tables ─────────
# Every table is rebuilt cell by cell from numbers computed here. A table that no rule below recognises fails.
def rows_of(table_html):
    return [[re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', c)).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, flags=re.S)] for r in re.findall(r'<tr[^>]*>(.*?)</tr>', table_html, flags=re.S)]
def nums_in(rows):
    return [int(v) for r in rows for c in r for v in re.findall(r'\d+', c.replace('{,}', ''))]
tables_rebuilt, TABLES = 0, []
for src in (body_top, tabs_a, tabs_b, practice):
    for u in re.split(UNIT_SPLIT, nosvg(src)):
        for mm in re.finditer(r'<table([^>]*)>(.*?)</table>', u, flags=re.S):
            TABLES.append((unit_label(src, u), mm.group(1), mm.group(0), rows_of(mm.group(0))))
def table_ok(label, cond, what, rows):
    global tables_rebuilt
    tables_rebuilt += 1
    A(cond, '%s: the table of %s is not what the numbers give' % (label, what))
    if cond:
        ver(label).update(nums_in(rows))
def cellv(v, n):
    """A value as the tables print it with its remainder modulo n: 56 \\equiv 11, or the bare value when it is below n."""
    return '%d' % v if v < n else '%d \\equiv %d' % (v, v % n)
grid_tables, formula_tables = 0, 0
for label, attrs, tbl, rows in TABLES:
    hd = rows[0]
    if 'class="cmp key"' in attrs:                                         # the symbol key: its formulas are read by the scanner and by the sentence ties
        table_ok(label, len(rows) >= 8 and all(len(r) == 3 for r in rows[1:]), 'symbols', [])
    elif 'op-table row pv' in attrs:
        h = re.search(r'the remainders of the numbers from 0 to (\d+) modulo (\d+) and modulo (\d+)"', attrs)
        K, m, n = (int(v) for v in h.groups()) if h else (0, 1, 1)
        want = [['$x$'] + [str(x) for x in range(K + 1)], ['$x \\bmod %d$' % m] + [str(x % m) for x in range(K + 1)], ['$x \\bmod %d$' % n] + [str(x % n) for x in range(K + 1)]]
        table_ok(label, bool(h) and K == m * n - 1 and g(m, n) == 1 and rows == want and len({(x % m, x % n) for x in range(K + 1)}) == m * n, 'the remainders of 0 to %d modulo %d and modulo %d' % (K, m, n), rows)
    elif 'op-table crt' in attrs:
        h = re.search(r'the grid of remainders modulo (\d+) and modulo (\d+)"', attrs)
        m, n = (int(v) for v in h.groups()) if h else (1, 1)
        L = lcm(m, n)
        cell = {}
        for x in range(L):
            A((x % m, x % n) not in cell, '%s: two numbers below the least common multiple share a cell' % label)
            cell[(x % m, x % n)] = x
        want = [['r \\ s'] + [str(s_) for s_ in range(n)]] + [[str(r)] + [str(cell[(r, s_)]) if (r, s_) in cell else '' for s_ in range(n)] for r in range(m)]
        ok = bool(h) and rows == want and (len(cell) == m * n) == (g(m, n) == 1)
        # shading: an empty cell is hatched; in the grid that marks the units, the marked cells are the units modulo mn and the marked headings the units modulo m and modulo n
        tds = re.findall(r'<td( class="(\w+)")?>([^<]*)</td>', tbl)
        ok = ok and all((c[1] == 'zero') == (c[2] == '') for c in tds)
        marked = sorted(int(c[2]) for c in tds if c[1] == 'one')
        if marked or 'class="u"' in tbl:
            heads = re.findall(r'<th( class="u")?>(\d+)</th>', tbl)
            col_u = [int(v) for u_, v in heads[:n] if u_]; row_u = [int(v) for u_, v in heads[n:] if u_]
            ok = ok and g(m, n) == 1 and marked == [x for x in range(m * n) if g(x, m * n) == 1] and col_u == [s_ for s_ in range(n) if g(s_, n) == 1] and row_u == [r for r in range(m) if g(r, m) == 1]
            ok = ok and marked == sorted(cell[(r, s_)] for r in row_u for s_ in col_u) and len(marked) == phi(m * n) == phi(m) * phi(n)
            A(len(heads) == m + n, '%s: the grid has %d column headings and %d row headings' % (label, n, m))
        grid_tables += 1
        table_ok(label, ok, 'the grid of remainders modulo %d and modulo %d' % (m, n), rows)
    elif len(hd) == 3 and hd[0] == 'Number' and hd[1].startswith('Remainder modulo'):
        h1, h2 = (re.fullmatch(r'Remainder modulo \$(\d+)\$', c) for c in hd[1:])
        m, n = (int(h1.group(1)), int(h2.group(1))) if h1 and h2 else (1, 1)
        u, v = crt((1, m), (0, n)), crt((0, m), (1, n))
        ok = bool(h1 and h2) and g(m, n) == 1 and len(rows) >= 4
        ok = ok and rows[1] == ['$u = %d \\cdot %d = %d$' % (n, inv(n, m), u), '$1$', '$0$'] and rows[2] == ['$v = %d \\cdot %d = %d$' % (m, inv(m, n), v), '$0$', '$1$'] and u == n * inv(n, m) and v == m * inv(m, n)
        for r in rows[3:]:
            c = re.fullmatch(r'\$(\d+)u \+ (\d+)v = (\d+)\$', r[0])
            ok = ok and bool(c)
            if c:
                a, b, t = (int(x) for x in c.groups())
                ok = ok and t == a * u + b * v and 0 <= a < m and 0 <= b < n and r[1:] == ['$%d$' % (t % m), '$%d$' % (t % n)] and (t % m, t % n) == (a, b)
        table_ok(label, ok, 'the building blocks for %d and %d' % (m, n), rows)
    elif hd == ['Method', 'What you compute', 'Good for']:
        table_ok(label, rows[1:] == [['List (tab 1)', 'The numbers in one class, each tested in the other congruence.', 'Small moduli, and a first look at a problem.'],
                                     ['Substitute (Theorem 3)', 'One inverse, then $t$, then $x = a + mt$.', 'One pair of congruences with moduli of any size.'],
                                     ['Formula (Theorem 4)', "Two inverses, then $x \\equiv a\\,n\\,n' + b\\,m\\,m'$.", 'Many pairs of remainders for the same two moduli, and proofs.']], 'the three methods', [])
    elif hd == ['Congruence', '$N_i = N / n_i$', '$N_i$ reduced modulo $n_i$', 'Inverse $y_i$ modulo $n_i$', 'Term $a_i N_i y_i$']:
        cg = [re.fullmatch(r'\$x \\equiv (\d+) \\pmod\{(\d+)\}\$', r[0]) for r in rows[1:]]
        ok = all(cg) and len(cg) == 3
        if ok:
            pairs = [(int(c.group(1)), int(c.group(2))) for c in cg]; N = math.prod(n for _a, n in pairs); terms = []
            ok = pairwise([n for _a, n in pairs]) and all(0 <= a < n for a, n in pairs)
            for (a, n), r in zip(pairs, rows[1:]):
                Ni = N // n; red = Ni % n; y = inv(red, n)
                if y is None:                         # the moduli of the table are not pairwise coprime
                    ok = False; break
                since = '$%d$, since $%d \\equiv 1$' % (y, Ni) if red == 1 else '$%d$, since $%d \\cdot %d = %s$' % (y, red, y, divline(red * y, n))
                ok = ok and y is not None and r[1:] == ['$%d$' % Ni, '$%s$' % divline(Ni, n), since, '$%d \\cdot %d \\cdot %d = %d$' % (a, Ni, y, a * Ni * y)] and (Ni * y) % n == 1
                terms.append(a * Ni * y)
            ok = ok and sum(terms) % N == crt(*pairs)
            ver(label).update([N, sum(terms), crt(*pairs)])
        formula_tables += 1
        table_ok(label, ok, 'the formula for three congruences', rows)
    elif hd == ['$n$', 'Prime-power form', 'Product of the factors $p^e - p^{e - 1}$', '$\\varphi(n)$']:
        ok = len(rows) == 5
        for r in rows[1:]:
            c = re.fullmatch(r'\$(\d+)\$', r[0]); n = int(c.group(1)) if c else 1; f_ = fz(n)
            ok = ok and bool(c) and r[1] == '$%s$' % pft(n) and r[3] == '$%d$' % phi(n) and len(f_) >= 2 and math.prod(p ** e - p ** (e - 1) for p, e in f_) == phi(n)
            ok = ok and r[2] == '$%s = %s$' % (''.join('(%d - %d)' % (p ** e, p ** (e - 1)) for p, e in f_), ' \\cdot '.join(str(p ** e - p ** (e - 1)) for p, e in f_))
        table_ok(label, ok, 'totients from the prime-power form', rows)
    elif len(hd) == 4 and hd[0] == 'Number' and hd[1].startswith('Modulo'):
        hs = [re.fullmatch(p_, c) for p_, c in zip((r'Modulo \$(\d+)\$', r'Part modulo \$(\d+)\$', r'Part modulo \$(\d+)\$'), hd[1:])]
        N, m, n = (int(h.group(1)) for h in hs) if all(hs) else (1, 1, 1)
        ok = all(hs) and N == m * n and g(m, n) == 1 and len(rows) == 6
        if ok:
            cx, cy = (re.fullmatch(r'\$(\d+)\$', rows[i_][1]) for i_ in (1, 2))
            ok = bool(cx and cy)
        if ok:
            x, y = int(cx.group(1)), int(cy.group(1))
            ok = 0 < x < N and 0 < y < N and rows[1] == ['$x$', '$%d$' % x, '$%d$' % (x % m), '$%d$' % (x % n)] and rows[2] == ['$y$', '$%d$' % y, '$%d$' % (y % m), '$%d$' % (y % n)]
            ok = ok and rows[3] == ['$x + y$', '$%s$' % cellv(x + y, N)] + ['$%d + %d = %s$' % (x % k, y % k, cellv(x % k + y % k, k)) for k in (m, n)]
            ok = ok and rows[4] == ['$xy$', '$%s$' % cellv(x * y, N)] + ['$%d \\cdot %d = %s$' % (x % k, y % k, cellv((x % k) * (y % k), k)) for k in (m, n)]
            ok = ok and rows[5] == ['$x^2$', '$%s$' % cellv(x * x, N)] + ['$%d^2 = %s$' % (x % k, cellv((x % k) ** 2, k)) for k in (m, n)]
            ok = ok and all(crt((v % m, m), (v % n, n)) == v % N for v in (x + y, x * y, x * x))
        table_ok(label, ok, 'computing through the parts', rows)
    elif hd == ['$x \\bmod 3$', '$x \\bmod 5$', '$x$', '$x^2$']:
        want = []
        for r in (1, 2):
            for s_ in (1, 4):
                x = crt((r, 3), (s_, 5))
                want.append(['$%d$' % r, '$%d$' % s_, '$%d$' % x, '$1$' if x == 1 else '$%s$' % divline(x * x, 15)])
        roots = [x for x in range(15) if (x * x) % 15 == 1]
        table_ok(label, rows[1:] == want and roots == sorted(int(w[2].strip('$')) for w in want) and [x for x in range(3) if (x * x) % 3 == 1] == [1, 2] and [x for x in range(5) if (x * x) % 5 == 1] == [1, 4],
                 'the four square roots of 1 modulo 15', rows)
    else:
        A(False, '%s: a table that no rule rebuilds, with the heading %s' % (label, hd))
A(tables_rebuilt == len(TABLES) == 12, '%d tables were rebuilt out of %d (expected 12)' % (tables_rebuilt, len(TABLES)))
A(grid_tables == 3 and formula_tables == 2, 'three grids and two formula tables (found %d and %d)' % (grid_tables, formula_tables))
# ───────── 5. lists of numbers ─────────
# A list is read with the words around it. "The class of $2$ modulo $5$ starts $2, 7, 12$" has to be that class from its
# first member, "the numbers from $0$ to $14$ that are congruent to $3$ modulo $5$ are $3, 8, 13$" has to be all of them,
# "their remainders modulo $3$ are $0, 2, 1$" has to be the remainders of the list before it, and the numbers after
# "$x \equiv 8 \pmod{15}$: the numbers" have to be members of that class, one modulus apart. A list of three or more
# numbers with none of these roles is a list of units or divisors, or it is named in LIST_OK with the reason it is printed.
LIST_OK = {}
def LK(prefix, items, why):
    LIST_OK[(prefix, tuple(items))] = why
lists_seen, list_kinds = 0, {}
MODS = range(2, 260)
def classify(L, tail, nm):
    """A list with no role in its sentence. nm: the modulus named nearest to the list (None when there is none)."""
    def fits(cands):
        cands = list(cands)
        return bool(cands) and (nm is None or nm in cands)
    if tail is None and L == divs(L[-1]) and len(L) >= 3:
        return 'divisors'
    if tail is None and L[0] == 1 and fits(n for n in MODS if L == cop(n)):
        return 'units'
    return None
MOD_KINDS = ('units',)
ROLE_BEFORE = [
    ('class', re.compile(r'class of \$(\d+)\$ modulo \$(\d+)\$(?: starts|:) $')),
    ('all of a class', re.compile(r'numbers from \$0\$ to \$(\d+)\$ that are congruent to \$(\d+)\$ modulo \$(\d+)\$ are $')),
    ('multiples', re.compile(r'multiple of \$(\d+)\$: try $')),
    ('remainders', re.compile(r'remainders modulo \$(\d+)\$ are $')),
    ('block remainders', re.compile(r'moduli \$(\d+)\$, \$(\d+)\$ and \$(\d+)\$:[^.]*\$(\d+)\$ leaves (?:the remainders )?$')),
    ('remainders after', re.compile(r'(?:with|the) remainders $')),
    ('along a modulus', re.compile(r'modulus \$(\d+)\$ would have needed the (\w+) numbers $')),
    ('solutions', re.compile(r'x \\equiv (-?\d+) \\pmod\s*\{?(\d+)\}?\$: the numbers $')),
    ('solutions named after', re.compile(r'has the solutions $')),
]
def role_of(before, after, L, tail, prev):
    """(kind, it is right, the numbers it rests on) for a list with a role, or None."""
    for kind, rx in ROLE_BEFORE:
        mm = rx.search(before)
        if not mm:
            continue
        if kind == 'class':
            a, n = int(mm.group(1)), int(mm.group(2))
            return kind, 0 <= a < n and L == clist(a, n, L[-1]) and tail is None, [a, n]
        if kind == 'all of a class':
            K, a, n = (int(v) for v in mm.groups())
            return kind, 0 <= a < n and L == [x for x in range(K + 1) if x % n == a] and tail is None, [K, a, n]
        if kind == 'multiples':
            n = int(mm.group(1))
            return kind, L == [n * i_ for i_ in range(1, len(L) + 1)] and tail is None, [n]
        if kind == 'remainders':
            m = int(mm.group(1))
            return kind, prev is not None and L == [c % m for c in prev] and tail is None, [m]
        if kind == 'remainders after':
            m2 = re.match(r' modulo \$(\d+)\$', after)
            if not m2:
                continue
            m = int(m2.group(1))
            return kind, prev is not None and L == [c % m for c in prev] and tail is None, [m]
        if kind == 'block remainders':
            ms = [int(v) for v in mm.groups()[:3]]; v = int(mm.group(4))
            return kind, L == [v % m for m in ms] and sorted(L) == [0, 0, 1] and tail is None, ms + [v]
        if kind == 'along a modulus':
            n = int(mm.group(1)); words = ['zero', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten']
            return kind, 0 <= L[0] < n and L == clist(L[0], n, L[-1]) and mm.group(2) == words[len(L)] and tail is None, [n]
        if kind == 'solutions':
            a, N = int(mm.group(1)), int(mm.group(2))
            return kind, all((x - a) % N == 0 for x in L) and all(y - x == N for x, y in zip(L, L[1:])) and a in L and re.match(r' and so on', after) is not None, [a, N]
        if kind == 'solutions named after':
            m2 = re.match(r', the class of \$(\d+)\$ modulo \$(\d+)\$', after)
            if not m2:
                return kind, False, []
            a, N = int(m2.group(1)), int(m2.group(2))
            return kind, 0 <= a < N and L == clist(a, N, L[-1]), [a, N]
    return None
role_seen = {}
for label, text in UNITS:
    plain_u = re.sub(r'<[^>]+>', ' ', re.sub(r'<table class="(?:cmp|op-table row pv|op-table crt)".*?</table>', ' ', text, flags=re.S))      # those tables are rebuilt in section 4; the symbol key is read here
    plain_u = re.sub(r'[ \t\r\n]+', ' ', plain_u)
    prev = None
    for mm in re.finditer(r'(?<!\$)\$([^$]+?)\$(?!\$)', plain_u):
        seg = mm.group(1)
        t = _html.unescape(seg).replace('{,}', '').strip()
        t = re.sub(r'^[a-z] = ', '', t)                                    # k = 0, 3, 6, 9, ...
        tail, dots = None, False
        if re.search(r',\s*\\l?dots\s*$', t):
            t = re.sub(r',\s*\\l?dots\s*$', '', t); dots = True
        m2 = re.fullmatch(r'(.+?),\s*\\l?dots\s*,\s*(\d+)', t)
        if m2:
            t, tail = m2.group(1), int(m2.group(2))
        if not re.fullmatch(r'-?\d+(?:,\s*-?\d+)+', t):
            continue
        L = [int(v) for v in re.split(r',\s*', t)]
        role = role_of(plain_u[max(0, mm.start() - 160):mm.start()], plain_u[mm.end():mm.end() + 60], L, tail, prev)
        if role is None and len(L) < 3:
            continue                                                       # two numbers with a comma and no role: left to the sentence ties
        lists_seen += 1
        if role is not None:
            kind, ok_, rest = role
            role_seen[kind] = role_seen.get(kind, 0) + 1
            A(ok_, '%s: the list $%s$ is not what its sentence says (%s)' % (label, seg, kind))
            if kind in ('class', 'all of a class', 'multiples', 'along a modulus'):
                prev = L
            if ok_:
                ver(label).update([abs(v) for v in L] + rest)
            list_kinds[kind] = list_kinds.get(kind, 0) + 1
            continue
        nm = nearest_mod(plain_u, mm.start(), mm.end(), window=260)
        kind = classify(L, tail, nm)
        if kind is None:
            hit = [why for (pre, items), why in LIST_OK.items() if label.startswith(pre) and items == tuple(L)]
            kind = 'reviewed' if hit else None
        list_kinds[kind] = list_kinds.get(kind, 0) + 1
        A(kind is not None, '%s: the list $%s$ (nearest modulus: %s) has no role in its sentence and is not a list of units or divisors' % (label, seg, nm))
        if kind is not None:
            ver(label).update([abs(v) for v in L] + ([tail] if tail else []) + ([nm] if nm and kind in MOD_KINDS else []))
A(lists_seen >= 40, 'only %d lists of numbers were found (expected at least 40)' % lists_seen)
A(role_seen.get('class', 0) >= 10 and role_seen.get('remainders', 0) + role_seen.get('remainders after', 0) >= 10 and role_seen.get('all of a class', 0) >= 3 and role_seen.get('solutions', 0) >= 3,
  'the lists with a role in their sentence were found: %s' % sorted(role_seen.items()))

# ───────── 6. sentences that make a claim about named numbers ─────────
claims = 0
NUMS = r'\$(-?\d[\d{},]*)\$'
def n_(s):
    return int(s.replace('{,}', ''))
CL_PRIME = re.compile(r'(?<!than )(?<!than the )' + NUMS + r'(?: = [^$]*\$)? (?:is|are) (not )?(prime|composite)\b(?!\?)')
CL_PRIME2 = re.compile(r'\$(\d+) = [^$]*\$ is (prime|composite)\b')
CL_UNIT = re.compile(NUMS + r' is (not )?a unit(?: modulo ' + NUMS + r')?')
CL_LAST2 = re.compile(r'[Tt]he last two digits of \$(\d+)\^\{(\d+)\}\$ are ' + NUMS)
CL_PAIRWISE = re.compile(r'((?:\$\d+\$,? (?:and )?){2,})(?:are|is|fail)( not)? pairwise coprime')
CL_COPRIME2 = re.compile(NUMS + r' and ' + NUMS + r' are (not )?coprime')
CL_COPRIMETO = re.compile(NUMS + r' is (not )?coprime to ' + NUMS + r'(?: and to ' + NUMS + r')?(?:, so it is coprime to ' + NUMS + r')?')
CL_SITS = re.compile(NUMS + r' sits in (?:the )?row ' + NUMS + r'(?:,| and) column ' + NUMS)
CL_BELONGS = re.compile(r'The remainder ' + NUMS + r' belongs to ' + NUMS)
CL_ONLY = re.compile(r'The number \$(\d+)(?: = [^$]*)?\$ (?:also )?(satisfies only the first congruence|satisfies only the second congruence|satisfies only the first|solves the pair with the (?:two )?remainders swapped|fails the first congruence|fails the first|fails the third)')
GRID_OF = re.compile(r'(?:grid for|For) \$(?:m = )?(\d+)\$ and \$(?:n = )?(\d+)\$')
for label, text in UNITS:
    pl = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', text))
    for mm in CL_PRIME.finditer(pl):
        v = n_(mm.group(1)); claims += 1
        want = (mm.group(3) == 'prime') != bool(mm.group(2))
        A(is_prime(v) == want and (want or v > 1), '%s: "%s"' % (label, mm.group(0)))
        ver(label).add(v)
    for mm in CL_PRIME2.finditer(pl):
        v = int(mm.group(1)); claims += 1
        A(is_prime(v) == (mm.group(2) == 'prime') and v > 1, '%s: "%s"' % (label, mm.group(0)))
    for mm in CL_UNIT.finditer(pl):
        a = n_(mm.group(1)); n = n_(mm.group(3)) if mm.group(3) else nearest_mod(pl, mm.start(), mm.end(), window=400); claims += 1
        A(n is not None and (g(a, n) == 1) != bool(mm.group(2)), '%s: "%s" (modulus read as %s)' % (label, mm.group(0), n))
        ver(label).update([a] + ([n] if n else []))
    for mm in CL_LAST2.finditer(pl):
        a, e, v = int(mm.group(1)), int(mm.group(2)), n_(mm.group(3)); claims += 1
        A(mpow(a, e, 100) == v and v >= 10, '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a, e, v])
    for mm in CL_PAIRWISE.finditer(pl):
        L = [int(v) for v in re.findall(r'\d+', mm.group(1))]; claims += 1
        A(pairwise(L) != bool(mm.group(2)) and len(L) >= 3, '%s: "%s"' % (label, mm.group(0)))
        ver(label).update(L)
    for mm in CL_COPRIME2.finditer(pl):
        a, b = n_(mm.group(1)), n_(mm.group(2)); claims += 1
        A((g(a, b) == 1) != bool(mm.group(3)), '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a, b])
    for mm in CL_COPRIMETO.finditer(pl):
        a = n_(mm.group(1)); others = [n_(v) for v in (mm.group(3), mm.group(4), mm.group(5)) if v]; claims += 1
        A(all((g(a, b) == 1) != bool(mm.group(2)) for b in others) and (not mm.group(5) or n_(mm.group(5)) == n_(mm.group(3)) * n_(mm.group(4))), '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a] + others)
    grid = GRID_OF.search(pl)
    gm, gn = (int(grid.group(1)), int(grid.group(2))) if grid else ((3, 5) if re.search(r'[Mm]odulo \$15\$', pl) else (None, None))
    for mm in CL_SITS.finditer(pl):
        x, r, s_ = n_(mm.group(1)), n_(mm.group(2)), n_(mm.group(3)); claims += 1
        A(gm is not None and (x % gm, x % gn) == (r, s_) and 0 <= x < lcm(gm, gn), '%s: "%s" (grid read as %s and %s)' % (label, mm.group(0), gm, gn))
        ver(label).update([x, r, s_])
    for mm in CL_BELONGS.finditer(pl):
        # "Their remainders modulo $3$ are $0, 2, 1$. The remainder $2$ belongs to $8$.": the nearest modulus before the sentence is the one of the remainders
        r, x = n_(mm.group(1)), n_(mm.group(2)); m_ = re.findall(r'remainders modulo \$(\d+)\$ are', pl[:mm.start()]); claims += 1
        A(bool(m_) and x % int(m_[-1]) == r, '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([r, x])
A(claims >= 20, 'only %d claim sentences were found (expected at least 20)' % claims)

# ───────── 6a. systems of congruences for x ─────────
# Every statement x = A (mod M) with numbers is read, unit by unit. Inside one unit, two such statements whose moduli
# divide one another have to agree (the answer class satisfies every given congruence, and a restated congruence is the
# same one). A modulus that is a multiple of two or more earlier moduli has to be their least common multiple (the class
# of all solutions is not given modulo something larger). A unit that holds more than one system is named in MULTI: there
# a new remainder for a modulus already used starts a new system. Anywhere else it is an error.
XC = re.compile(r'x\s*\\equiv\s*(.+?)\s*\\pmod\s*\{?(\d+)\}?')
def xcong(stmt):
    """(A, M) for a statement x = ... (mod M) whose right side is numeric (a chain is allowed), else None."""
    mm = XC.fullmatch(stmt.strip())
    if not mm:
        return None
    vals = []
    for side in mm.group(1).split('\\equiv'):
        for p in side.split('='):
            v = val(p)
            if v is None or v.denominator != 1:
                return None
            vals.append(int(v))
    return vals[-1], int(mm.group(2))
# A unit that holds more than one system: the number of times a new system starts in it (each was read)
MULTI = {
    'body_top.html [Moduli that share a factor': 1,                       # a pair with a solution, then a pair without
    'tabs_a.html [Worked example: $x \\equiv 2 \\pmod 3$': 1,             # the example, then the shortcut for equal remainders
    'tabs_a.html [Common mistakes and what to check Using the theorem': 1,  # the pair for 4 and 6, then the swapped remainders of the example
    'tabs_a.html [Common mistakes and what to check Taking the inverse': 1,  # the swapped pair, then the answer of the worked example
    'tabs_b.html [Reading the proof with numbers For Sunzi': 1,           # Sunzi's system, then two congruences modulo 6 and 10 that cannot both hold
    'tabs_b.html [Moduli that share a factor': 1,                         # a pair with a solution, then a pair without
    'tabs_b.html [&#9654; Another way to see the test': 2,                # the split of the pair with a solution, then of the pair without
    'tabs_b.html [Worked example: the last two digits of $7^{2026}$': 1,   # the power of 7, then the power of 10 modulo 55
    'tabs_b.html [Example 3: the building blocks for $5$': 1,             # parts (a) and (b)
    'tabs_b.html [&#9654; Show solution Given $m = 5$, $n = 8$': 3,       # (a), (b), and both answers again
    'tabs_b.html [Example 7: moduli that share a factor': 1,              # parts (a) and (b)
    'tabs_b.html [&#9654; Show solution Given $m = 6$, $n = 9$': 2,       # (a), then (b), then the answer of (a) again
    'qa q7': 1,                                                           # a pair with a solution, then a pair without
}
# A class that is printed as a mistake: "Writing $x \equiv 9 \pmod{24}$ would leave out $21$"
WRONG_CLASS = {('tabs_b.html [Common mistakes and what to check Checking only', (9, 24))}
sys_checks, sys_units, multi_seen = 0, 0, {}
for label, text in UNITS:
    seq = []
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', prep(text), flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            c = xcong(stmt)
            if c:
                seq.append(c)
    if len(seq) < 2:
        continue
    sys_units += 1
    group, starts, why = [], 0, []
    for A_, M_ in seq:
        clash = [(a, m) for a, m in group if (M_ % m == 0 or m % M_ == 0) and (a - A_) % min(m, M_)]
        if clash:
            starts += 1; why.append('x = %d (mod %d) after x = %d (mod %d)' % (A_, M_, clash[0][0], clash[0][1]))
            group = []
        sys_checks += sum(1 for a, m in group if m != M_ and (M_ % m == 0 or m % M_ == 0))
        D = sorted({m for a, m in group if M_ % m == 0 and m < M_})
        if len(D) >= 2:
            sys_checks += 1
            wrong = any(label.startswith(p) and (A_, M_) == c_ for p, c_ in WRONG_CLASS)
            A((lcml(D) == M_) != wrong, '%s: the class x = %d (mod %d) follows congruences modulo %s, whose least common multiple is %d' % (label, A_, M_, D, lcml(D)))
        group.append((A_, M_))
        ver(label).update([abs(A_), M_])
    want = [n for p, n in MULTI.items() if label.startswith(p)]
    if want or starts:
        multi_seen[label] = starts
    A(starts == (want[0] if want else 0), '%s: congruences for x that do not agree with each other (%d new start(s), %d expected): %s' % (label, starts, want[0] if want else 0, '; '.join(why)))
A(sys_checks >= 150 and sys_units >= 60, 'only %d comparisons between congruences for x in %d units (expected at least 150 in 60)' % (sys_checks, sys_units))
A(all(any(l.startswith(p) for l in multi_seen) for p in MULTI), 'the list of units with several systems names a unit that is not on the page')

# ───────── 6b. a pair that is said to have a solution, or none ─────────
PAIRX = re.compile(r'(?=(\$x \\equiv (\d+) \\pmod\s*\{?(\d+)\}?\$(?:,| and|, and) \$x \\equiv (\d+) \\pmod\s*\{?(\d+)\}?\$))')        # read with a lookahead: in a run of three congruences both neighbouring pairs are read
CUE_NO = re.compile(r'no solution|cannot both hold|^ have a solution\? \|\|\| No\b')
CUE_YES = re.compile(r'^ has a solution\.|^ (?:gives?|give) $|^ has the (?:one )?solutions? |^ passes it and has the solutions|^ hold together exactly when $|, and its solutions are|, and \$x = \d+\$ solves it|^ have a solution\? \|\|\| Yes\b')
pair_claims, pair_named = 0, 0
for label, text in UNITS:
    pl = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', text))
    for mm in PAIRX.finditer(pl):
        a, m, b, n = (int(v) for v in mm.groups()[1:])
        end_ = mm.start() + len(mm.group(1))
        after = pl[end_:end_ + 160]
        nxt = after.find('$x \\equiv')
        clause = after if nxt < 0 else after[:nxt]
        clause = re.split(r'(?<=[a-z\d$])\.\s', clause + ' ')[0] + ('.' if re.match(r' has a solution\.', clause) else '')
        S, L = sols([(a, m), (b, n)])
        if CUE_NO.search(clause):
            pair_claims += 1
            A(S == [], '%s: "%s" is said to have no solution, and %s solves it' % (label, mm.group(1), S))
        elif CUE_YES.search(clause) and not re.search(r'x \\equiv \d+ \\pmod\s*\{?\d+\}?\$(?:,| and|, and) $', pl[max(0, mm.start() - 40):mm.start()]):      # not the last two of a run of three
            pair_claims += 1
            A(len(S) == 1, '%s: "%s" is said to have a solution, and it has none' % (label, mm.group(1)))
        tail_ = re.search(r'x \\equiv \d+ \\pmod\s*\{?\d+\}?\$(?:,| and|, and) $', pl[max(0, mm.start() - 40):mm.start()])
        named = re.match(r' (?:has the (?:one )?solutions? |gives? |is )\$(\d+)\$(?! and|,)', clause)
        if named and not tail_:                       # "... has the one solution $8$", "... gives $16$": the number is the solution
            pair_named += 1
            A(S == [int(named.group(1))], '%s: "%s" is said to have the solution %s, and its solution from 0 to %d is %s' % (label, mm.group(1), named.group(1), L - 1, S))
            ver(label).add(int(named.group(1)))
        d_ = re.match(r' has \$b - a = (-?\d+)\$', after)
        if d_:
            pair_claims += 1
            A(int(d_.group(1)) == b - a, '%s: "%s" has b - a = %d' % (label, mm.group(1), b - a))
            w_ = re.match(r' has \$b - a = -?\d+\$, which \$(\d+)\$ does not divide', after)
            A(not w_ or (int(w_.group(1)) == g(m, n) and (b - a) % g(m, n) != 0), '%s: after "%s" the number that does not divide b - a is the greatest common divisor %d' % (label, mm.group(1), g(m, n)))
        ver(label).update([a, m, b, n])
A(pair_named >= 5, 'only %d pairs with their solution named as a number were found (expected at least 3)' % pair_named)
A(pair_claims >= 14, 'only %d sentences say that a pair has a solution or has none (expected at least 14)' % pair_claims)

# ───────── 6c. congruences for t and j inside a solution ─────────
# "$3 + 7t \equiv 5 \pmod{11}$, so $7t \equiv 2 \pmod{11}$ ... $t \equiv 16 \equiv 5 \pmod{11}$": each statement in one letter
# is solved here by trying every value of the letter. Inside one unit all the statements for a letter have to have the
# same solutions (compared modulo the least common multiple of their moduli, so that a congruence divided by a common
# factor still matches).
def lin_sol(stmt, ctx):
    """(letter, n, the set of values from 0 to n - 1 for which the whole chain holds), or None when the statement is not a
    congruence with numbers in the one letter t or j."""
    if '\\equiv' not in stmt or '\\not\\equiv' in stmt:
        return None
    bare = re.sub(r'\\[a-zA-Z]+', ' ', stmt)
    lets = set(re.findall(r'[A-Za-z]', bare))
    if len(lets) != 1 or not (lets <= {'t', 'j'}):
        return None
    let = lets.pop()
    mm = re.search(r'\\pmod\s*\{?(\d+)\}?', stmt)
    n = int(mm.group(1)) if mm else ctx
    if not n:
        return None
    body = stmt[:mm.start()] + stmt[mm.end():] if mm else stmt
    good = set()
    for v in range(n):
        sub = re.sub(r'(?<![A-Za-z\\])%s(?![A-Za-z])' % let, '(%d)' % v, body)
        ok_, first = True, None
        for side in sub.split('\\equiv'):
            vals = [val(p) for p in side.split('=')]
            if any(x is None or x.denominator != 1 for x in vals):
                return None
            if any(x != vals[0] for x in vals):
                ok_ = False
            if first is None:
                first = vals[0]
            elif (vals[0] - first) % n:
                ok_ = False
        if ok_:
            good.add(v)
    return let, n, good
MULTI_T = ()            # units that solve two different congruences for the same letter: none in this sheet
lin_seen, lin_units, multi_t_used = 0, 0, set()
for label, text in UNITS:
    text2 = prep(text)
    found = {}
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text2, flags=re.S):
        ctx = None
        for stmt in statements(mm.group(1) or mm.group(2)):
            if not re.search(r'\d', stmt):
                continue
            if '\\pmod' not in stmt:
                ctx = ctx or nearest_mod(text2, mm.start(), mm.end())
            r = lin_sol(stmt, ctx)
            if r:
                found.setdefault(r[0], []).append((r[1], r[2], stmt))
    if not found:
        continue
    lin_units += 1
    multi = [p for p in MULTI_T if label.startswith(p)]
    for let, items in found.items():
        groups = [[]]
        for n, S, stmt in items:
            lin_seen += 1
            cur = groups[-1]
            if cur:
                L = lcml([n] + [x[0] for x in cur])
                lift = lambda n_, S_: {v for v in range(L) if v % n_ in S_}
                if lift(n, S) != lift(cur[0][0], cur[0][1]):
                    if multi:
                        multi_t_used.update(multi); groups.append([(n, S, stmt)]); continue
                    A(False, '%s: $%s$ (solutions %s modulo %d) does not have the solutions of $%s$ (%s modulo %d)' % (label, stmt, sorted(S), n, cur[0][2], sorted(cur[0][1]), cur[0][0]))
            cur.append((n, S, stmt))
            A(len(S) >= 1, '%s: $%s$ has no solution modulo %d' % (label, stmt, n))
    ver(label).update(v for items in found.values() for n, S, _s in items for v in [n] + sorted(S))
A(lin_seen >= 45 and lin_units >= 15, 'only %d congruences for t or j in %d units (expected at least 45 in 15)' % (lin_seen, lin_units))

# ───────── 7. quiz keys: the option marked correct (opts[0]) is right, and every distractor is wrong ─────────
QA, QB = C.QUIZ['qa'], C.QUIZ['qb']
def key(qz, i, question, right, wrong, cond=True):
    """Question i of the quiz has this text; opts[0] is `right` and the distractors are `wrong` (as a set); cond is
    the computed reason that `right` is right and each of `wrong` is not."""
    q_ = qz[i - 1]
    name = ('Quiz A' if qz is QA else 'Quiz B') + ' %d' % i
    A(q_['q'] == question, name + ': the question is the one the key was written for')
    A(q_['opts'][0] == right and sorted(q_['opts'][1:]) == sorted(wrong), name + ': the options are the ones the key was written for, with the right one first')
    A(cond, name + ': the computed answer does not support the key')
def num_key(qz, i, question, value, wrong, cond=True):
    """wrong: the three other options, each computed from the slip that produces it (the explanation names them)."""
    q_ = qz[i - 1]
    name = ('Quiz A' if qz is QA else 'Quiz B') + ' %d' % i
    vals = [re.fullmatch(r'\$(\d+)\$', o) for o in q_['opts']]
    A(q_['q'] == question and all(vals), name + ': the question is the one the key was written for, with four numbers as options')
    A(all(vals) and int(vals[0].group(1)) == value and all(int(v.group(1)) != value for v in vals[1:]) and cond, name + ': the first option is the computed value %s and no other option is' % value)
    A(all(vals) and sorted(int(v.group(1)) for v in vals[1:]) == sorted(wrong) and len(set(wrong)) == 3, name + ': the other three options are the computed slips %s' % sorted(wrong))
_COP = [(m, n) for m in range(2, 13) for n in range(2, 13) if g(m, n) == 1]
_ANY = [(m, n) for m in range(2, 13) for n in range(2, 13)]
_CRT2 = all(len(sols([(a, m), (b, n)])[0]) == 1 for m, n in _COP for a in range(m) for b in range(n))
key(QA, 1, 'Let $\\gcd(m, n) = 1$. What does the Chinese remainder theorem say about the pair $x \\equiv a \\pmod m$, $x \\equiv b \\pmod n$?',
    'It has a solution, and the solutions are exactly one class modulo $mn$',
    ['It has a solution only when $a = b$', 'It has exactly one integer solution', 'It has $m + n$ solutions from $0$ to $mn - 1$'],
    _CRT2 and sols([(2, 3), (3, 5)]) == ([8], 15) and 2 != 3 and all(x % 3 == 2 and x % 5 == 3 for x in (8, 23, 38)) and len([x for x in range(15) if x % 3 == 2 and x % 5 == 3]) == 1 != 3 + 5)
_T1 = all((d % (m * n) == 0) == (d % m == 0 and d % n == 0) for m, n in _COP for d in range(-2 * m * n, 3 * m * n))
key(QA, 2, 'Theorem 1 says: if $x \\equiv y \\pmod m$ and $x \\equiv y \\pmod n$, then $x \\equiv y \\pmod{mn}$. Which condition on $m$ and $n$ does it need?',
    '$\\gcd(m, n) = 1$', ['$m$ and $n$ are both odd', '$m \\ne n$', 'No condition: it holds for all $m \\ge 2$ and $n \\ge 2$'],
    _T1 and 12 % 4 == 0 and 12 % 6 == 0 and 12 % 24 != 0 and 4 != 6 and 45 % 9 == 0 and 45 % 15 == 0 and 45 % 135 != 0 and 9 % 2 == 1 and 15 % 2 == 1 and 9 * 15 == 135)
key(QA, 3, 'The proof of the Chinese remainder theorem for two moduli (Theorem 2) is a counting proof. Which two facts does it combine?',
    'There are $mn$ numbers from $0$ to $mn - 1$ and $mn$ pairs of remainders, and two different numbers never share a pair',
    ['Every number from $0$ to $mn - 1$ is a unit modulo $mn$, and every unit has an inverse', 'The two remainders of a number are always equal, and there are $mn$ numbers', 'There are $m + n$ pairs of remainders, and each pair is shared by several numbers'],
    all(len({(x % m, x % n) for x in range(m * n)}) == m * n for m, n in _COP) and g(3, 15) > 1 and (8 % 3, 8 % 5) == (2, 3) and 3 * 5 == 15 != 3 + 5)
key(QA, 4, 'Substitution writes $x = a + mt$ and puts it into $x \\equiv b \\pmod n$. This gives $mt \\equiv b - a \\pmod n$. Which inverse is needed to solve for $t$?',
    'The inverse of $m$ modulo $n$', ['The inverse of $n$ modulo $m$', 'The inverse of $a$ modulo $n$', 'The inverse of $m$ modulo $mn$'],
    all(crt((a, m), (b, n)) == a + m * ((inv(m, n) * (b - a)) % n) for m, n in _COP for a in range(m) for b in range(n)) and inv(0, 11) is None and all(inv(m, m * n) is None and g(m, m * n) == m for m, n in _COP)
    and crt((3, 7), (5, 11)) == 38 and inv(7, 11) == 8 and (8 * 2) % 11 == 5 and 3 + 7 * 5 == 38)
key(QA, 5, "In Theorem 4 the first building block is $u = n \\cdot n'$, where $n'$ is an inverse of $n$ modulo $m$. Which remainders does $u$ have?",
    '$u \\equiv 1 \\pmod m$ and $u \\equiv 0 \\pmod n$', ['$u \\equiv 0 \\pmod m$ and $u \\equiv 1 \\pmod n$', '$u \\equiv 1 \\pmod m$ and $u \\equiv 1 \\pmod n$', '$u \\equiv 0 \\pmod m$ and $u \\equiv 0 \\pmod n$'],
    all(((n * inv(n, m)) % m, (n * inv(n, m)) % n) == (1, 0) for m, n in _COP) and (22 % 7, 22 % 11) == (1, 0) and (56 % 7, 56 % 11) == (0, 1) and (78 % 7, 78 % 11) == (1, 1) and (77 % 7, 77 % 11) == (0, 0) and 22 + 56 == 78)
key(QA, 6, 'What does it mean that the moduli $n_1, n_2, \\ldots, n_k$ are pairwise coprime?',
    'Every two of them have greatest common divisor $1$', ['No prime divides all of them at once', 'Each of them is a prime number', 'They are all different numbers'],
    not pairwise([6, 10, 15]) and g(g(6, 10), 15) == 1 and pairwise([4, 9, 25]) and not any(is_prime(v) for v in (4, 9, 25)) and 4 != 6 and g(4, 6) == 2)
_T7 = all(bool(sols([(a, m), (b, n)])[0]) == ((b - a) % g(m, n) == 0) and len(sols([(a, m), (b, n)])[0]) <= 1 for m, n in _ANY for a in range(m) for b in range(n))
key(QA, 7, 'Let $g = \\gcd(m, n)$, and let $g$ be larger than $1$. When does the pair $x \\equiv a \\pmod m$, $x \\equiv b \\pmod n$ have a solution?',
    'When $g$ divides $b - a$, and only then', ['Never, because the moduli are not coprime', 'For every choice of $a$ and $b$', 'Only when $a = b$'],
    _T7 and sols([(1, 4), (3, 6)])[0] == [9] and 1 != 3 and sols([(1, 4), (2, 6)])[0] == [] and g(4, 6) == 2)
key(QA, 8, 'The number $9$ solves the pair $x \\equiv 1 \\pmod 4$, $x \\equiv 3 \\pmod 6$. Which integers are all the solutions?',
    'The class of $9$ modulo $12$: $\\ldots, -3, 9, 21, 33, \\ldots$', ['The class of $9$ modulo $24$: $\\ldots, -15, 9, 33, 57, \\ldots$', 'All odd numbers', 'Only the number $9$'],
    sols([(1, 4), (3, 6)]) == ([9], 12) and [9 + 12 * i_ for i_ in (-1, 0, 1, 2)] == [-3, 9, 21, 33] and [9 + 24 * i_ for i_ in (-1, 0, 1, 2)] == [-15, 9, 33, 57]
    and 21 % 4 == 1 and 21 % 6 == 3 and (21 - 9) % 24 != 0 and 11 % 2 == 1 and 11 % 4 != 1)
_T8 = all(phi(m * n) == phi(m) * phi(n) for m in range(2, 41) for n in range(2, 41) if g(m, n) == 1)
key(QA, 9, 'When does the rule $\\varphi(mn) = \\varphi(m)\\,\\varphi(n)$ hold?',
    'Whenever $\\gcd(m, n) = 1$', ['For all $m \\ge 2$ and $n \\ge 2$', 'Only when $m$ and $n$ are both prime', 'Only when $m$ and $n$ are both odd'],
    _T8 and phi(4) != phi(2) * phi(2) and g(4, 9) == 1 and not is_prime(4) and not is_prime(9) and 4 % 2 == 0 and phi(36) == phi(4) * phi(9) == 12)
key(QA, 10, 'In the grid for $m = 3$ and $n = 5$, the number $x$ sits in row $x \\bmod 3$ and column $x \\bmod 5$. Where are the units modulo $15$?',
    'In the cells whose row is a unit modulo $3$ and whose column is a unit modulo $5$', ['In the cells whose row and column are the same number', 'In the row of $0$ and the column of $0$', 'In every cell except the cell of $0$'],
    cop(15) == [x for x in range(15) if g(x % 3, 3) == 1 and g(x % 5, 5) == 1] and (7 % 3, 7 % 5) == (1, 2) and g(7, 15) == 1 and all(g(x, 15) > 1 for x in range(15) if x % 3 == 0 or x % 5 == 0)
    and (3 % 3, 3 % 5) != (0, 0) and g(3, 15) > 1)
# Quiz B: the value is computed, and each wrong option is the result of the slip that its explanation names
num_key(QB, 1, 'What is the smallest $x \\ge 0$ with $x \\equiv 3 \\pmod 4$ and $x \\equiv 2 \\pmod 9$?', crt((3, 4), (2, 9)), [crt((2, 4), (3, 9)), 29, 23],
        29 % 9 == 2 and 29 % 4 != 3 and 23 % 4 == 3 and 23 % 9 != 2 and clist(2, 9, 35) == [2, 11, 20, 29])
num_key(QB, 2, 'For the moduli $7$ and $11$ the building blocks are $u = 22$ and $v = 56$. What is the solution of $x \\equiv 4 \\pmod 7$, $x \\equiv 2 \\pmod{11}$ from $0$ to $76$?', (4 * 22 + 2 * 56) % 77, [(4 * 56 + 2 * 22) % 77, 18, 13],
        crt((4, 7), (2, 11)) == (4 * 22 + 2 * 56) % 77 and 22 == crt((1, 7), (0, 11)) and 56 == crt((0, 7), (1, 11)) and 18 % 7 == 4 and 18 % 11 != 2 and 13 % 11 == 2 and 13 % 7 != 4 and 7 * 11 - 1 == 76
        and (4 * 56 + 2 * 22) % 77 == crt((2, 7), (4, 11)))
_t3 = (inv(9, 13) * (5 - 2)) % 13
num_key(QB, 3, 'Solve $x \\equiv 2 \\pmod 9$, $x \\equiv 5 \\pmod{13}$ by substitution. What is the solution from $0$ to $116$?', 2 + 9 * _t3, [_t3, 29, crt((5, 9), (2, 13))],
        crt((2, 9), (5, 13)) == 2 + 9 * _t3 and 29 % 9 == 2 and 29 % 13 != 5 and 9 * 13 - 1 == 116)
num_key(QB, 4, 'What is the smallest $x \\ge 0$ with $x \\equiv 2 \\pmod 3$, $x \\equiv 2 \\pmod 5$ and $x \\equiv 3 \\pmod 7$?', crt((2, 3), (2, 5), (3, 7)), [crt((2, 3), (2, 5)), crt((2, 3), (2, 5), (5, 7)), crt((1, 3), (2, 5), (3, 7))], True)
_b5 = ['$x \\equiv 1 \\pmod 6$, $x \\equiv 3 \\pmod 4$', '$x \\equiv 2 \\pmod 6$, $x \\equiv 5 \\pmod 9$', '$x \\equiv 3 \\pmod 5$, $x \\equiv 3 \\pmod{10}$']
key(QB, 5, 'Which pair of congruences has no solution?', '$x \\equiv 1 \\pmod 6$, $x \\equiv 2 \\pmod 4$', _b5,
    sols([(1, 6), (2, 4)])[0] == [] and sols([(1, 6), (3, 4)])[0] == [7] and sols([(2, 6), (5, 9)])[0] == [14] and sols([(3, 5), (3, 10)])[0] == [3])
key(QB, 6, 'Which line gives all the solutions of $x \\equiv 3 \\pmod 4$, $x \\equiv 5 \\pmod 6$?', '$x \\equiv 11 \\pmod{12}$', ['$x \\equiv 11 \\pmod{24}$', '$x \\equiv 5 \\pmod{12}$', 'There is no solution'],
    sols([(3, 4), (5, 6)]) == ([11], 12) and 23 % 4 == 3 and 23 % 6 == 5 and (23 - 11) % 24 != 0 and 5 % 4 != 3)
num_key(QB, 7, 'What is $\\varphi(385)$? Note that $385 = 5 \\cdot 7 \\cdot 11$.', phi(385), [385 - 1, 385 - 5 - 7 - 11, 385 * 4 // 5], 5 * 7 * 11 == 385 and phi(385) == phi(5) * phi(7) * phi(11))
num_key(QB, 8, 'What is $\\varphi(72)$?', phi(72), [7 * 8, phi(6) * phi(12), 72 // 2], 72 == 8 * 9 == 6 * 12 and g(8, 9) == 1 and g(6, 12) == 6 and phi(72) == phi(8) * phi(9))
num_key(QB, 9, 'What is $3^{50} \\bmod 35$? Work modulo $5$ and modulo $7$, then combine.', mpow(3, 50, 35), [crt((mpow(3, 50, 7), 5), (mpow(3, 50, 5), 7)), mpow(3, 50, 5) + mpow(3, 50, 7), mpow(3, 50 % 35, 35)],
        crt((mpow(3, 50, 5), 5), (mpow(3, 50, 7), 7)) == mpow(3, 50, 35) and (mpow(3, 50, 5), mpow(3, 50, 7)) == (4, 2) and phi(35) == 24)
num_key(QB, 10, 'Toy key: $n = 55 = 5 \\cdot 11$ and $d = 23$. The ciphertext is $c = 8$. Working through the parts gives $8^{23} \\equiv 2 \\pmod 5$ and $8^{23} \\equiv 6 \\pmod{11}$. What is the message $8^{23} \\bmod 55$?',
        mpow(8, 23, 55), [mpow(8, 23, 11), mpow(8, 23, 5) * mpow(8, 23, 11), crt((8 % 5, 5), (mpow(8, 23, 11), 11))],
        (mpow(8, 23, 5), mpow(8, 23, 11)) == (2, 6) and crt((2, 5), (6, 11)) == mpow(8, 23, 55) and mpow(mpow(8, 23, 55), 7, 55) == 8 and (7 * 23) % phi(55) == 1)
for qid, qs in C.QUIZ.items():
    for i, q_ in enumerate(qs):
        A(not re.search(r'\b(first|second|third|fourth|last) (option|choice|answer)|\boption [A-D]\b|\b[Cc]hoice [A-D]\b', q_['exp']), '%s q%d: the explanation names an option by its position, and the options are shuffled' % (qid, i + 1))

# ───────── 8. theorems and stated facts, by brute force ─────────
if not os.environ.get('NT8_FAST'):
    R_ = range
    _C20 = [(m, n) for m in R_(2, 21) for n in R_(2, 21) if g(m, n) == 1]
    _A16 = [(m, n) for m in R_(2, 17) for n in R_(2, 17)]
    A(all((d % (m * n) == 0) == (d % m == 0 and d % n == 0) for m, n in _C20 for d in R_(0, 3 * m * n + 1)), 'Theorem 1: for coprime m and n, both divide a difference exactly when mn divides it (m, n up to 20)')
    A(all(lcm(m, n) % m == 0 and lcm(m, n) % n == 0 and lcm(m, n) % (m * n) != 0 for m, n in _A16 if g(m, n) > 1), 'Theorem 1 fails for every pair of moduli that share a factor: their least common multiple is a counterexample')
    A(all(len({(x % m, x % n) for x in R_(m * n)}) == m * n for m, n in _C20), 'Theorem 2: for coprime m and n the numbers from 0 to mn - 1 have mn different pairs of remainders')
    A(all(sols([(a, m), (b, n)]) == ([crt((a, m), (b, n))], m * n) for m, n in _COP for a in R_(m) for b in R_(n)), 'Theorem 2: exactly one solution from 0 to mn - 1 for every pair of remainders')
    A(all([t for t in R_(n) if (a + m * t - b) % n == 0] == [(inv(m, n) * (b - a)) % n] for m, n in _COP for a in R_(m) for b in R_(n)), 'Theorem 3: x = a + mt solves the pair exactly when t = m^(-1)(b - a) modulo n')
    A(all((a * n * inv(n, m) + b * m * inv(m, n)) % (m * n) == crt((a, m), (b, n)) for m, n in _COP for a in R_(m) for b in R_(n)), "Theorem 4: the formula a n n' + b m m' gives the solution")
    A(all((n * inv(n, m) + m * inv(m, n)) % (m * n) == 1 for m, n in _C20), 'the two building blocks add up to 1 modulo mn')
    A(all((g(x, m * n) == 1) == (g(x, m) == 1 and g(x, n) == 1) for m in R_(1, 25) for n in R_(1, 25) for x in R_(0, 2 * m * n, 7 if m * n > 200 else 1)), 'Theorem 5: coprime to mn exactly when coprime to m and to n (any m and n)')
    _TR = [t_ for t_ in itertools.combinations(R_(2, 12), 3) if pairwise(t_)]
    A(len(_TR) > 20 and all(len(sols([(a % t_[0], t_[0]), (b % t_[1], t_[1]), (c % t_[2], t_[2])])[0]) == 1 for t_ in _TR for a in R_(0, 4) for b in R_(1, 5) for c in R_(2, 5)), 'Theorem 6: three pairwise coprime moduli give exactly one solution modulo their product')
    def _formula(pairs):
        N = math.prod(n for _a, n in pairs)
        return sum(a * (N // n) * inv((N // n) % n, n) for a, n in pairs) % N
    A(all(_formula([(a % t_[0], t_[0]), (b % t_[1], t_[1]), (c % t_[2], t_[2])]) == crt((a % t_[0], t_[0]), (b % t_[1], t_[1]), (c % t_[2], t_[2])) for t_ in _TR for a in R_(0, 3) for b in R_(1, 4) for c in R_(2, 5)),
      'the formula for several moduli gives the solution (three moduli up to 11)')
    A(_formula([(1, 2), (2, 3), (3, 5), (4, 7)]) == crt((1, 2), (2, 3), (3, 5), (4, 7)) and len(sols([(1, 2), (2, 3), (3, 5), (4, 7)])[0]) == 1, 'the formula and the theorem for four moduli')
    A(all(g(t_[2], t_[0] * t_[1]) == 1 for t_ in _TR), 'a modulus coprime to two others is coprime to their product (the step of the induction)')
    A(_T7 and all(bool(sols([(a, m), (b, n)])[0]) == ((b - a) % g(m, n) == 0) for m, n in _A16 for a in R_(m) for b in R_(n)), 'Theorem 7: a pair has a solution exactly when gcd(m, n) divides b - a, and then one class modulo the least common multiple')
    A(all(w % lcm(m, n) == 0 for m, n in _A16 for w in R_(0, 3 * m * n + 1) if w % m == 0 and w % n == 0), 'every common multiple of m and n is a multiple of their least common multiple')
    A(all(sum(1 for b in R_(n) for a in R_(m) if sols([(a, m), (b, n)])[0]) == lcm(m, n) for m, n in _A16), 'the number of pairs of remainders that occur is the least common multiple (half of the pairs for 4 and 6)')
    A(all(phi(m * n) == phi(m) * phi(n) for m in R_(2, 61) for n in R_(2, 61) if g(m, n) == 1), 'Theorem 8: phi(mn) = phi(m) phi(n) for coprime m and n up to 60')
    A(all(phi(m * n) > phi(m) * phi(n) for m in R_(2, 41) for n in R_(2, 41) if g(m, n) > 1), 'the rule fails whenever m and n share a factor')
    A(all(phi(n) == math.prod(p ** e - p ** (e - 1) for p, e in fz(n)) for n in R_(2, 2001)), 'Theorem 9: the product formula for n up to 2000')
    A(all(F(phi(n)) == n * math.prod(1 - F(1, p) for p in pfs(n)) for n in R_(2, 2001)), 'Theorem 9, second line: n times the product of 1 - 1/p')
    A(all(g(x, m) == g(m, x % m) for m in R_(1, 40) for x in R_(0, 200)), "Euclid's step: gcd(x, m) = gcd(m, x mod m)")
    # computing through the parts, and the two consequences in the drop-downs
    A(all(crt(((x + y) % m, m), ((x + y) % n, n)) == (x + y) % (m * n) and crt(((x * y) % m, m), ((x * y) % n, n)) == (x * y) % (m * n) for m, n in _COP[:30] for x in R_(0, m * n, 3) for y in R_(0, m * n, 5)), 'the parts of a sum and of a product determine it modulo mn')
    A(all(order(a, m * n) == lcm(order(a, m) or 1, order(a, n) or 1) for m, n in _C20 if m * n <= 150 for a in cop(m * n) if m > 2 or True), 'the order modulo mn is the least common multiple of the orders modulo m and modulo n')
    A(all(sorted(x for x in R_(p * q) if (x * x) % (p * q) == 1) == sorted(crt((r, p), (s_, q)) for r in (1, p - 1) for s_ in (1, q - 1)) for p in (3, 5, 7, 11, 13) for q in (3, 5, 7, 11, 13) if p != q),
      'modulo a product of two different odd primes, 1 has exactly four square roots')
    A(all(g(x - 1, p * q) in (p, q) for p in (3, 5, 7, 11) for q in (3, 5, 7, 11) if p != q for x in R_(2, p * q - 1) if (x * x) % (p * q) == 1), 'a square root of 1 other than 1 and -1 gives a factor')
    A(all(mpow(a, 7 * 23, 55) == a for a in R_(55)) and (7 * 23) % 40 == 1 and all(mpow(mpow(a, 7, 55), 23, 55) == a for a in R_(55)), 'the toy key n = 55, e = 7, d = 23 returns every message, units or not')
    A(all(len([x for x in R_(lo, lo + 69) if x % 7 == 3 and x % 10 == 7]) <= 1 for lo in R_(0, 300)), 'a range shorter than 70 holds at most one solution of Example 4')

# ───────── 9. cheat-sheet figures: every label, figure by figure and in order, rebuilt from the numbers ─────────
def fig_labels(svg):
    out = []
    for t in re.findall(r'<text[^>]*>(.*?)</text>', svg, flags=re.S):
        t = re.sub(r'<tspan dy="-4"[^>]*>(.*?)</tspan>', r'^{\1}', t)
        t = re.sub(r'<tspan dy="3"[^>]*>(.*?)</tspan>', r'_{\1}', t)
        t = re.sub(r'<tspan dy="-?\d+"[^>]*>(.*?)</tspan>', r'\1', t)
        out.append(_html.unescape(re.sub(r'<[^>]+>', '', t)))
    return out
FIGS = [fig_labels(f_) for f_ in re.findall(r'<svg.*?</svg>', body_top, flags=re.S)]
S_ = lambda L: [str(v) for v in L]
def dl(x, n):
    return '%d = %d · %d + %d' % (x, x // n, n, x % n)
def _grid_labels(m, n):
    """Column headings, then each row: its heading and the numbers in its cells (an empty cell has no label)."""
    out = S_(range(n))
    for r in range(m):
        out.append(str(r))
        out += [str(x) for s_ in range(n) for x in range(lcm(m, n)) if (x % m, x % n) == (r, s_)]
    return out
_x35, _x711, _I7 = crt((2, 3), (3, 5)), crt((3, 7), (5, 11)), inv(7, 11)
_u, _v = crt((1, 7), (0, 11)), crt((0, 7), (1, 11))
_sz = [(2, 3), (3, 5), (2, 7)]
_blk = [(105 // n) * inv((105 // n) % n, n) for _a, n in _sz]
_sum = sum(a * b_ for (a, _n), b_ in zip(_sz, _blk))
def _blk_label(i_):
    n = _sz[i_][1]; others = [k for _a, k in _sz if k != n]
    return '%d · %d = %d: ≡ 1 (mod %d), ≡ 0 (mod %d and %d)' % (105 // n, inv((105 // n) % n, n), _blk[i_], n, others[0], others[1])
_f360 = fz(360)
_r25 = 2026 % phi(25)
FIG_WANT = [
    ['row: x mod 3. column: x mod 5'] + _grid_labels(3, 5) + ['%d numbers, %d cells: one in each' % (15, 3 * 5), 'only %d has the remainders 2 and 3' % _x35],
    ['gcd(m, n) = 1', 'x ≡ y (mod m) and x ≡ y (mod n)', 'exactly when', 'x ≡ y (mod mn)', '115 − 38 = %d = 7 · 11' % (115 - 38), 'not for 4 and 6, where the gcd is %d:' % g(4, 6), '%d is a multiple of 4 and of 6,' % lcm(4, 6), 'but not of 4 · 6 = %d' % (4 * 6)],
    ['x ≡ 2 (mod 3):'] + S_(clist(2, 3, 14)) + ['x ≡ 3 (mod 5):'] + S_(clist(3, 5, 14)) + ['from 0 to 14 the two lists share only %d' % _x35, 'x ≡ %d (mod 15)' % _x35, 'all solutions: %s, ...' % J(clist(_x35, 15, 53)),
                                                                                            'coprime moduli m and n: exactly one', 'solution from 0 to mn − 1'],
    ['x ≡ 3 (mod 7) and x ≡ 5 (mod 11)', 'write x = 3 + 7t', '3 + 7t ≡ 5, so 7t ≡ %d (mod 11)' % (5 - 3), 'inverse of 7: 7 · %d = %d = %d · 11 + %d' % (_I7, 7 * _I7, 7 * _I7 // 11, 7 * _I7 % 11),
     't ≡ %d · %d = %d ≡ %d (mod 11)' % (_I7, 5 - 3, _I7 * (5 - 3), _I7 * (5 - 3) % 11), 'x = 3 + 7 · %d = %d' % (_I7 * (5 - 3) % 11, 3 + 7 * (_I7 * (5 - 3) % 11)), 'all solutions: x ≡ %d (mod 77)' % _x711],
    ['two building blocks for 7 and 11', str(_u), '≡ 1 (mod 7)', '≡ 0 (mod 11)', str(_v), '≡ 0 (mod 7)', '≡ 1 (mod 11)', 'x ≡ 3 · %d + 5 · %d = %d' % (_u, _v, 3 * _u + 5 * _v),
     '%d = %d · 77 + %d: x ≡ %d' % (3 * _u + 5 * _v, (3 * _u + 5 * _v) // 77, (3 * _u + 5 * _v) % 77, _x711), 'each remainder multiplies its own block', 'check: %d + %d = %d ≡ 1 (mod 77)' % (_u, _v, _u + _v)],
    ['check the answer in both congruences', '%d = %d · 7 + %d ✓' % (_x711, _x711 // 7, _x711 % 7), '%d = %d · 11 + %d ✓' % (_x711, _x711 // 11, _x711 % 11), 'the solutions repeat every 7 · 11 = %d' % (7 * 11),
     '−%d' % (77 - _x711), str(_x711), str(_x711 + 77), str(_x711 + 154), 'answer: x ≡ %d (mod 77)' % _x711],
    ['three congruences: solve two at a time', 'x ≡ 2 (mod 3)', 'x ≡ 3 (mod 5)', 'x ≡ 2 (mod 7)', 'x ≡ %d (mod 15)' % _x35, 'x ≡ %d (mod 105)' % crt(*_sz), '3, 5, 7 are pairwise coprime: 3 · 5 · 7 = %d' % (3 * 5 * 7)],
    ['one term for each modulus, N = 105', _blk_label(0), _blk_label(1), _blk_label(2), 'x ≡ 2 · %d + 3 · %d + 2 · %d' % tuple(_blk), '= %d = %d · 105 + %d' % (_sum, _sum // 105, _sum % 105), 'so x ≡ %d (mod 105)' % crt(*_sz)],
    ['moduli 4 and 6: gcd %d, lcm %d' % (g(4, 6), lcm(4, 6))] + _grid_labels(4, 6) + ['only %d of the %d cells hold a number' % (lcm(4, 6), 4 * 6), 'a solution exists when gcd(m, n) divides b − a', 'then: one class modulo lcm(m, n)'],
    ['the units modulo 15, in the grid'] + _grid_labels(3, 5) + ['%d unit rows × %d unit columns = %d units' % (phi(3), phi(5), phi(15)), 'φ(15) = φ(3) · φ(5) = %d · %d = %d' % (phi(3), phi(5), phi(15))],
    ['360 = %s' % ' · '.join('%d^{%d}' % (p, e) if e > 1 else str(p) for p, e in _f360), 'split into prime powers: they are coprime']
    + [x for p, e in _f360 for x in ('φ(%d)' % p ** e, '= %d − %d = %d' % (p ** e, p ** (e - 1), p ** e - p ** (e - 1)))]
    + ['φ(360) = %s = %d' % (' · '.join(str(p ** e - p ** (e - 1)) for p, e in _f360), phi(360)), 'each prime power: p^{e} − p^{e − 1}', 'this needs φ(mn) = φ(m) · φ(n) for coprime m, n'],
    ['7^{2026} modulo 100 = 4 · 25', 'modulo 4', '7 ≡ −1', 'so 7^{2026} ≡ %d' % mpow(7, 2026, 4), 'modulo 25', '2026 = %d · %d + %d' % (2026 // phi(25), phi(25), _r25), '7^{2026} ≡ 7^{%d} ≡ %d' % (_r25, mpow(7, _r25, 25)),
     'x ≡ %d (mod 4) and x ≡ %d (mod 25)' % (mpow(7, 2026, 4), mpow(7, 2026, 25)), 'give x ≡ %d (mod 100)' % mpow(7, 2026, 100), 'compute in each part, then combine'],
]
A(len(FIGS) == len(FIG_WANT) == 12, 'twelve cheat-sheet figures')
for i_, (got, want) in enumerate(zip(FIGS, FIG_WANT)):
    A(got == want, 'cheat-sheet figure %d: its labels are not what the numbers give: %s' % (i_ + 1, [(a_, b_) for a_, b_ in zip(got, want) if a_ != b_][:3] or (len(got), len(want))))
A(7 * 11 == 77 and (7 + 1) % 4 == 0 and 4 * 25 == 100 and g(4, 25) == 1 and _f360 == [(2, 3), (3, 2), (5, 1)] and crt((mpow(7, 2026, 4), 4), (mpow(7, 2026, 25), 25)) == mpow(7, 2026, 100)
  and len(_grid_labels(3, 5)) == 5 + 3 + 15 and len(_grid_labels(4, 6)) == 6 + 4 + 12, 'the fixed numbers in the figure labels')


# ───────── 6d. every system is closed and answered; substitution lines follow from it ─────────
# Section 6a compares congruences whose moduli divide one another. This section reads each system as a whole:
#   * a modulus is a given one, a restated one (it divides an earlier modulus), or the least common multiple of two or
#     more moduli before it (the class of all solutions). A modulus that is a multiple of only one earlier modulus is
#     an error, unless the unit merges in stages and is named in STAGED.
#   * a system of two or more given congruences that has a solution is answered: its class, or its smallest solution as
#     a number, is printed in the unit, or in the worked solution that follows a question.
#   * a line "x = A + Mt" takes A and M from a congruence of the system, every congruence for t printed after it has the
#     solutions of the next congruence with that line put in, "Take t = v" names the smallest of them, and
#     "Modulo K this is c + dt" reduces A and M modulo K.
def unit_seq(text):
    seq = []
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', prep(text), flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            c = xcong(stmt)
            if c:
                seq.append(c)
    return seq
def groups_of(seq):
    """The systems of a unit, split where section 6a starts a new one."""
    out, group = [], []
    for A_, M_ in seq:
        if any((M_ % m == 0 or m % M_ == 0) and (a - A_) % min(m, M_) for a, m in group):
            out.append(group); group = []
        group.append((A_, M_))
    if group:
        out.append(group)
    return out
def plain(text):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', text))
def has_number(text, v):
    """The number is printed in the unit, not counting the congruences for x themselves."""
    t = re.sub(r'x\s*\\equiv[^$]*', ' ', plain(text))
    return re.search(r'(?<![\d.,{^_])%s(?![\d}]|,\d|\{,\})' % re.escape(str(v) if v < 10000 else '{:,}'.format(v).replace(',', '{,}')), t) is not None
# A class that follows from one earlier class and a congruence the unit does not print again: (unit, earlier modulus, modulus)
STAGED = {
    ('flashcard 28', 15, 105): (2, 7),          # Sunzi's problem in two stages: the card prints the two classes and not the congruence modulo 7
}
# A system that is posed and not answered in its unit: (unit, the moduli of the system)
POSED = {
}
SEQS = [unit_seq(text) for label, text in UNITS]
IS_SOL = [('Show solution' in label) for label, text in UNITS]
closed, answered, restated, misprint_seen, staged_used, posed_used = 0, 0, 0, 0, set(), set()
SYSTEMS = {}             # unit number -> the given congruences of each of its systems
THIRD_OK = ()          # (unit, (a, n)): a third given congruence whose remainder happens to be the smallest solution of the first two; none in this sheet
for i, (label, text) in enumerate(UNITS):
    seq = SEQS[i]
    if not seq:
        continue
    question = SEQS[i - 1] if IS_SOL[i] and i else []       # the question that a worked solution answers
    nxt = UNITS[i + 1][1] if i + 1 < len(UNITS) and IS_SOL[i + 1] else ''
    nxt_seq = SEQS[i + 1] if nxt else []
    prev = []                                                # the systems before this one in the same unit
    for group in groups_of(seq):
        main, bases = [], []                                 # main: the given congruences and the classes of this system (not the restated ones)
        for A_, M_ in group:
            if any(m % M_ == 0 for a, m in main):
                continue                                     # restated, or reduced to a factor of an earlier modulus (section 6a compared the remainders)
            over = [(a, m) for a, m in question if m % M_ == 0]
            if over:                                         # a worked solution restates a congruence of its question
                restated += 1
                A(any((a - A_) % M_ == 0 for a, m in over), '%s: x = %d (mod %d) restates a congruence of the question (%s) with another remainder' % (label, A_, M_, over))
                main.append((A_, M_)); bases.append((A_, M_)); continue
            D = {m for a, m in main if M_ % m == 0} | {m for a, m in question + prev if M_ % m == 0 and m < M_ and (A_ - a) % m == 0}
            near = D | {m for a, m in question if M_ % m == 0}
            if not near:
                A(not question, '%s: x = %d (mod %d) is in a worked solution, and it neither restates a congruence of the question nor is it a class modulo a multiple of its moduli' % (label, A_, M_))
                if len(bases) >= 2:
                    S0, L0 = sols(bases)
                    # the smallest solution of the congruences before it, with a modulus that is not their least common multiple: a class with a misprinted modulus
                    misprint_seen += 1
                    A(not (len(S0) == 1 and S0[0] == A_ and M_ != L0) or any(label.startswith(k[0]) and (A_, M_) == k[1] for k in THIRD_OK),
                      '%s: x = %d (mod %d) follows %s, whose solutions are x = %d (mod %d): the modulus looks misprinted' % (label, A_, M_, bases, A_, L0))
                bases.append((A_, M_))
            else:
                closed += 1
                wrong = any(label.startswith(p) and (A_, M_) == c_ for p, c_ in WRONG_CLASS)
                st = [k for k in STAGED if label.startswith(k[0]) and len(D) == 1 and (min(D), M_) == k[1:]]
                staged_used.update(st)
                for k in st:                              # the class follows from the earlier class and the congruence that the unit leaves out
                    A(any(sols([(a, m), STAGED[k]]) == ([A_], M_) for a, m in main if m == k[1]), '%s: x = %d (mod %d) is not what the class modulo %d and x = %d (mod %d) give' % ((label, A_, M_, k[1]) + STAGED[k]))
                A(wrong or st or (len(D) >= 2 and lcml(sorted(D)) == M_),
                  '%s: the class x = %d (mod %d) has to be modulo the least common multiple of two or more moduli before it (found %s)' % (label, A_, M_, sorted(D)))
            main.append((A_, M_))
        SYSTEMS.setdefault(i, []).append(list(bases))
        if len(bases) >= 2:
            S, L = sols(bases)
            if len(S) == 1:
                answered += 1
                ok_ = (S[0], L) in group or has_number(text, S[0]) or (S[0], L) in nxt_seq or (nxt and has_number(nxt, S[0]))
                ps = [k for k in POSED if label.startswith(k[0]) and tuple(sorted(m for a, m in bases)) == k[1]]
                posed_used.update(ps)
                A(ok_ or ps, '%s: the system %s has the solutions x = %d (mod %d), and the unit does not give them' % (label, bases, S[0], L))
        prev += group
A(closed >= 40 and answered >= 50, 'only %d classes compared with the moduli before them and %d systems with an answer (expected at least 40 and 50)' % (closed, answered))
A(staged_used == set(STAGED) and posed_used == set(POSED), 'the lists STAGED and POSED name a unit or a system that is not on the page: %s' % sorted((set(STAGED) - staged_used) | (set(POSED) - posed_used)))

# "all solutions are x = c (mod M)", "Answer: x = c (mod M)": the class of the whole system, not of a part of it
CUE_ALL = re.compile(r'(?:all solutions are|Answer:|The answer is|The solutions are|the solutions are) \$x \\equiv (\d+) \\pmod\s*\{?(\d+)\}?\$')
cue_seen = 0
for i, (label, text) in enumerate(UNITS):
    for mm in CUE_ALL.finditer(plain(text)):
        c_, M_ = int(mm.group(1)), int(mm.group(2))
        full = [b for b in SYSTEMS.get(i, []) + (SYSTEMS.get(i - 1, []) if IS_SOL[i] and i else []) if len(b) >= 2]
        if not full:
            continue                      # the given congruences are not printed as congruences for x in this unit
        cue_seen += 1
        A(any(sols(b) == ([c_], M_) for b in full), '%s: "%s" is not the class of all solutions of a system of this unit %s' % (label, mm.group(0), full))
A(cue_seen >= 10, 'only %d sentences that give all the solutions of a system were found (expected at least 10)' % cue_seen)

SUBST = re.compile(r'x = (\d+) \+ (\d+)\s*([tj])(?![A-Za-z])')
TAKE = re.compile(r'Take \$([tj]) = (\d+)\$')
MODTHIS = re.compile(r'Modulo \$(\d+)\$ this is \$(\d+) \+ (\d*)\s*([tj])\$')
sub_seen, sub_solved, take_seen, modthis_seen = 0, 0, 0, 0
for i, (label, text) in enumerate(UNITS):
    text2 = prep(text)
    subs, lets = [], {}
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text2, flags=re.S):
        ctxn = None
        for stmt in statements(mm.group(1) or mm.group(2)):
            s_ = SUBST.fullmatch(stmt.strip())
            if s_:
                subs.append((int(s_.group(1)), int(s_.group(2)), s_.group(3), mm.start()))
            if not re.search(r'\d', stmt):
                continue
            if '\\pmod' not in stmt:
                ctxn = ctxn or nearest_mod(text2, mm.start(), mm.end())
            r = lin_sol(stmt, ctxn)
            if r:
                lets.setdefault(r[0], []).append((r[1], r[2], stmt, mm.start()))
    if not subs:
        continue
    src = label.split(' [')[0]
    back = [SEQS[j] for j in range(i - 1, -1, -1) if UNITS[j][0].split(' [')[0] == src]      # the units before this one, nearest first
    pl = plain(text)
    for k_, (A_, M_, let, pos) in enumerate(subs):
        sub_seen += 1
        pool = next((p for p in [SEQS[i]] + back if any(m == M_ and (a - A_) % m == 0 for a, m in p)), None)
        A(pool is not None, '%s: "x = %d + %d%s" does not start from a congruence x = %d (mod %d) of this unit or of a unit before it' % (label, A_, M_, let, A_ % M_, M_))
        if pool is None:
            continue
        system = list(dict.fromkeys(SEQS[i] + (SEQS[i - 1] if IS_SOL[i] and i else []) + pool))
        cands = [(b, n) for b, n in system if n % M_ != 0 and M_ % n != 0]
        end = subs[k_ + 1][3] if k_ + 1 < len(subs) and subs[k_ + 1][2] == let else len(text2)
        stm = [x for x in lets.get(let, []) if pos <= x[3] < end]
        match = None
        if stm:
            # the line as printed, or (when the unit works a second pair with the same modulus) the line for that pair
            for a0 in [A_] + [a for a, m in system if m == M_ and (a - A_) % M_]:
                for b, n in cands:
                    T_ = {v for v in range(n) if (a0 + M_ * v - b) % n == 0}
                    # the printed congruences have these solutions: lifted to a common modulus the two sets are equal
                    if T_ and all({v for v in range(lcm(n, n_)) if v % n_ in S_} == {v for v in range(lcm(n, n_)) if v % n in T_} for n_, S_, _st, _p in stm):
                        match = (b, n, T_) if a0 == A_ else (b, n, None); break
                if match:
                    break
            sub_solved += 1
            A(match is not None, '%s: after "x = %d + %d%s" the congruences for %s (%s) do not have the solutions that another congruence of the system gives' % (label, A_, M_, let, let, '; '.join(x[2] for x in stm)))
        for tk in TAKE.finditer(pl):
            if tk.group(1) != let:
                continue
            take_seen += 1
            want = (match if match and match[2] is not None else None) or next(((b, n, T_) for b, n in cands for T_ in [{v for v in range(n) if (A_ + M_ * v - b) % n == 0}] if T_ and int(tk.group(2)) == min(T_)), None)
            A(want is not None and int(tk.group(2)) == min(want[2]), '%s: "%s" is not the smallest value of %s that the system allows after x = %d + %d%s' % (label, tk.group(0), let, A_, M_, let))
        for mt in MODTHIS.finditer(pl):
            if mt.group(4) != let:
                continue
            modthis_seen += 1
            K = int(mt.group(1)); c_, d_ = int(mt.group(2)), int(mt.group(3) or 1)
            A(c_ == A_ % K and d_ == M_ % K, '%s: "%s", and %d + %d%s reduced modulo %d is %d + %d%s' % (label, mt.group(0), A_, M_, let, K, A_ % K, M_ % K, let))
        ver(label).update([A_, M_])
A(sub_seen >= 20 and sub_solved >= 18 and take_seen >= 5 and modthis_seen >= 6, 'only %d lines "x = A + Mt" (%d with congruences for t, %d "Take t =", %d "Modulo K this is") were found' % (sub_seen, sub_solved, take_seen, modthis_seen))

# ───────── 6f. a class read off a division, coprime moduli and their product, a power or a totient that is asked for ─────────
SO_CLASS = re.compile(r'= (\d[\d{},]*) \\cdot (\d+) \+ (\d+)\$, so \$x \\equiv (\d+) \\pmod\s*\{?(\d+)\}?')
WHICH_IS = re.compile(r'= (\d[\d{},]*) \\cdot (\d+) \+ (\d+)\$, which is \$(\d+)\$ modulo \$(\d+)\$')
GCD_SO = re.compile(r'\\gcd\((\d+), (\d+)\) = 1\$, so [^$.]*? modulo \$(\d+)\$')
BARE_POW = re.compile(r'\$(\d+)\^\{?(\d+)\}? \\bmod \{?(\d+)\}?\$')
BARE_PHI = re.compile(r'\$\\varphi\((\d[\d{},]*)\)\$')
so_seen, gcdso_seen, pow_seen, phi_bare_seen = 0, 0, 0, 0
PHI_NOT_ASKED = ()      # (unit, N): a totient that is named and not computed in its unit; none in this sheet
for i, (label, text) in enumerate(UNITS):
    pl = plain(re.sub(r'<svg.*?</svg>', ' ', text, flags=re.S))
    nxt = UNITS[i + 1][1] if i + 1 < len(UNITS) and IS_SOL[i + 1] else ''
    for mm in list(SO_CLASS.finditer(pl)) + list(WHICH_IS.finditer(pl)):
        if mm.group(3) != mm.group(4) and mm.group(2) != mm.group(5):
            continue                                # the division checks one congruence, and the class that follows is another statement
        so_seen += 1
        A(mm.group(3) == mm.group(4) and mm.group(2) == mm.group(5), '%s: the remainder and the modulus after the division do not match it: "%s"' % (label, mm.group(0)))
    for mm in GCD_SO.finditer(pl):
        gcdso_seen += 1
        A(int(mm.group(1)) * int(mm.group(2)) == int(mm.group(3)), '%s: the modulus is not the product of the two coprime moduli: "%s"' % (label, mm.group(0)))
    for mm in BARE_POW.finditer(pl):
        pow_seen += 1
        v = pow(int(mm.group(1)), int(mm.group(2)), int(mm.group(3)))
        A(has_number(pl[:mm.start()] + ' ' + pl[mm.end():], v) or (nxt and has_number(nxt, v)), '%s: "%s" is asked for, and its value %d is not printed in the unit' % (label, mm.group(0), v))
    for mm in BARE_PHI.finditer(pl):
        if any(label.startswith(k[0]) and mm.group(1) == k[1] for k in PHI_NOT_ASKED):
            continue
        phi_bare_seen += 1
        v = phi(int(mm.group(1).replace('{,}', '')))
        A(has_number(pl[:mm.start()] + ' ' + pl[mm.end():], v) or (nxt and has_number(nxt, v)), '%s: "%s" is named, and its value %d is not printed in the unit' % (label, mm.group(0), v))
A(so_seen >= 6 and gcdso_seen >= 2 and pow_seen >= 6 and phi_bare_seen >= 8, 'only %d classes read off a division, %d products of coprime moduli, %d powers and %d totients that are asked for were found' % (so_seen, gcdso_seen, pow_seen, phi_bare_seen))

# ───────── 6e. statements written with letters: the few numbers they hold ─────────
# A general statement of this sheet holds very few numbers, and each has one right value: a GCD of letters is compared
# with 1, a modulus is at least 2, an inverse has the exponent -1, a list of solutions or remainders runs from 0 to
# (a product of letters) - 1, an indexed list starts n_1, n_2, an induction step goes from k to k + 1, and the product
# formula has the factors 1 - 1/p. The rules read every formula of every unit.
FORM_SRC = [(label, text) for label, text in UNITS]
form_seen = {}
def form(kind, ok, label, what):
    form_seen[kind] = form_seen.get(kind, 0) + 1
    A(ok, '%s: %s' % (label, what))
GCD_LET = re.compile(r'\\gcd\(([^()$]*[A-Za-z][^()$]*)\)\s*(?:\\ge\s*[a-z]\s*)?(?:=|>|&gt;|\\ge|\\ne)\s*(\d+)')
MOD_GE = re.compile(r'(?<![A-Za-z\\])([mn])(?:_[ijk])? \\ge (\d+)')
EXP_GE = re.compile(r'(?<![A-Za-z\\])e_i \\ge (\d+)')
NEG_EXP = re.compile(r'\^\{-(\d+)\}')
RANGE_LET = re.compile(r'\$(\d+)\$ to \$([^$\d]*[A-Za-z][^$\d]*(?:_\{k \+ 1\})?) - (\d+)\$')
RANGE_BARE = re.compile(r'\$(\d+)\$ to \$([A-Za-z][A-Za-z ]*)\$')
NI_DEF = re.compile(r'N_i = ([^$]*)')
DOTS_LET = re.compile(r'\$(\d+), (\d+), \\ldots, ([^$\d]*[A-Za-z][^$\d]*) - (\d+)\$')
LE_LET = re.compile(r'\$(\d+) \\le ([a-z]) (?:<|&lt;) [A-Za-z]\$')
IDX = re.compile(r'(?<![A-Za-z\\])([A-Za-z])_(\d)')
IDX_LET = re.compile(r'(?<![A-Za-z\\])([A-Za-z])_(?:[ikr]|\{[ikr][^}]*\})')
PE = re.compile(r'p_(\d)\^\{e_(\d)(?: - (\d+))?\}')
STEP1 = re.compile(r'(?<![A-Za-z\\])([kr]) \+ (\d+)')
FRAC_P = re.compile(r'(\d+) - \\frac\{(\d+)\}\{p\}')
E_MINUS = re.compile(r'\^\{e(?:_[ir\d])? - (\d+)\}')
SUB0 = re.compile(r'(?<![A-Za-z\\])([xt])_(\d)')
for label, text in FORM_SRC:
    body = re.sub(r'<svg.*?</svg>', ' ', text, flags=re.S)
    pl = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body))
    for mm in GCD_LET.finditer(pl):
        form('gcd', mm.group(2) == '1', label, 'a greatest common divisor of letters is compared with 1 in this sheet: "%s"' % mm.group(0))
    for mm in MOD_GE.finditer(pl):
        form('modulus', mm.group(2) == '2', label, 'a modulus is at least 2: "%s"' % mm.group(0))
    for mm in EXP_GE.finditer(pl):
        form('exponent', mm.group(1) == '1', label, 'an exponent of the prime-power form is at least 1: "%s"' % mm.group(0))
    for mm in NEG_EXP.finditer(pl):
        form('inverse', mm.group(1) == '1', label, 'the only negative exponent of this sheet is -1, the inverse: "%s"' % mm.group(0))
    for mm in RANGE_LET.finditer(pl):
        sent = pl[max(0, pl.rfind('. ', 0, mm.start())):mm.end()]
        lo = '1' if re.search(r'inverse', sent) else '0'
        form('range', mm.group(1) == lo and mm.group(3) == '1', label, 'a range written with letters runs from %s to (letters) - 1: "%s"' % (lo, mm.group(0)))
    for mm in RANGE_BARE.finditer(pl):
        # the one range of this kind: the numbers from 1 to n that are counted by the totient (the symbol key)
        form('range', mm.group(0) == '$1$ to $n$' and 'that are coprime to $n$' in pl[mm.end():mm.end() + 40], label, 'a range written with letters ends at (letters) - 1: "%s"' % mm.group(0))
    for mm in NI_DEF.finditer(pl):
        form('index', re.match(r'(?:N|\d+) / n_i', mm.group(1)) is not None, label, 'N_i is N / n_i: "%s"' % mm.group(0))
    for mm in DOTS_LET.finditer(pl):
        form('range', (mm.group(1), mm.group(2), mm.group(4)) == ('0', '1', '1'), label, 'the list of all remainders is 0, 1, ..., (letters) - 1: "%s"' % mm.group(0))
    for mm in LE_LET.finditer(pl):
        form('range', mm.group(1) == '0', label, 'a remainder is at least 0: "%s"' % mm.group(0))
    for mm in STEP1.finditer(pl):
        form('step', mm.group(2) == '1', label, 'an induction step goes from %s to %s + 1: "%s"' % (mm.group(1), mm.group(1), mm.group(0)))
    for mm in FRAC_P.finditer(pl):
        form('factor', mm.group(1) == '1' and mm.group(2) == '1', label, 'the factor of the product formula is 1 - 1/p: "%s"' % mm.group(0))
    for mm in E_MINUS.finditer(pl):
        form('factor', mm.group(1) == '1', label, 'the prime power below p^e is p^(e - 1): "%s"' % mm.group(0))
    for mm in PE.finditer(pl):
        form('index', mm.group(1) == mm.group(2), label, 'a prime and its exponent carry the same index: "%s"' % mm.group(0))
    for mm in SUB0.finditer(pl):
        form('index', mm.group(2) == '0', label, 'a named solution is x_0 or t_0: "%s"' % mm.group(0))
    # an indexed list: in a formula that also holds the letter with a letter index, the number indexes are 1, or 1 and 2
    for f in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', body, flags=re.S):
        f = f[0] or f[1]
        for sym in sorted({m_.group(1) for m_ in IDX_LET.finditer(f)}):
            nums = sorted({int(m_.group(2)) for m_ in IDX.finditer(f) if m_.group(1) == sym})
            if nums:
                form('index', nums in ([1], [1, 2]), label, 'the indexed list of %s starts %s_1, %s_2: "%s"' % (sym, sym, sym, f[:80]))
A(all(form_seen.get(k, 0) >= n for k, n in (('gcd', 40), ('modulus', 12), ('inverse', 8), ('range', 30), ('step', 8), ('factor', 6), ('index', 20))),
  'fewer statements with letters than expected were read: %s' % sorted(form_seen.items()))

# ───────── 7c. congruences written with letters ─────────
# A statement such as $x \equiv a\,n\,n' + b\,m\,m' \pmod{mn}$ has no numbers for the scanner to test. Each congruence
# written with letters is listed below with the number of times it is printed, so a changed letter turns it into a form
# that is not on the list. A form marked 'two' is a statement about two coprime moduli: it is tested by substitution,
# with m and n coprime, a and b any remainders, x a solution of the pair, y another member of its class, t the integer
# with x = a + mt, n' and m' the two inverses, u = n n', v = m m' and x_0 = au + bv. It has to hold in every case. A form
# marked 'eq' is tested in the same way with equal remainders a = b. A form marked 'named' belongs to another setting
# (several moduli, the induction, a shared factor, orders, a numeric example) and is only counted.
LET_ID = {'x_0': 'X0', "n'": 'NP', "m'": 'MP', 'm^{-1}': 'MI'}
LET_TOK = re.compile(r"x_0|n'|m'|m\^\{-1\}|[a-zA-Z]|\d+|[+\-()]|\\cdot")
def let_py(expr):
    """A sum of products of letters and numbers -> a Python expression, or None when it holds anything else."""
    e = expr.replace('\\,', ' ').replace('\\ ', ' ').strip()
    toks, pos = [], 0
    for mm in LET_TOK.finditer(e):
        if e[pos:mm.start()].strip():
            return None
        toks.append(mm.group(0)); pos = mm.end()
    if e[pos:].strip() or not toks:
        return None
    out, prev = [], None
    for t_ in toks:
        cur = '*' if t_ == '\\cdot' else LET_ID.get(t_, t_)
        operand_start = cur not in ('+', '-', '*', ')')
        if prev is not None and operand_start and prev not in ('+', '-', '*', '('):
            out.append('*')
        out.append(cur); prev = cur
    return ' '.join(out)
def let_envs(equal=False):
    for m, n in ((3, 5), (4, 9), (7, 11), (5, 8), (9, 4), (11, 6)):
        for a in (1, 2, m - 1):
            for b in ((a,) if equal else (0, 3, n - 1)):
                if not equal and a == b:
                    continue
                NP, MP = inv(n, m), inv(m, n)
                u, v = n * NP, m * MP
                x = crt((a % m, m), (b % n, n)) + m * n
                yield {'m': m, 'n': n, 'a': a, 'b': b, 'x': x, 'y': x - 2 * m * n, 't': (x - a) // m, 'NP': NP, 'MP': MP, 'MI': MP, 'u': u, 'v': v, 'X0': a * u + b * v}
def let_test(stmt, hint=None, equal=False):
    """True when the congruence holds in every case, False when it fails in one, None when it cannot be read."""
    mm = re.search(r'\\pmod\s*(?:\{([^{}]+)\}|(\w))', stmt)
    body = stmt[:mm.start()] + stmt[mm.end():] if mm else stmt
    mod_e = let_py(mm.group(1) or mm.group(2)) if mm else (let_py(hint) if hint else None)
    sides = [[let_py(p) for p in side.split('=')] for side in body.split('\\equiv')]
    if mod_e is None or len(sides) < 2 or any(p is None for s_ in sides for p in s_):
        return None
    for env in let_envs(equal):
        try:
            M_ = eval(mod_e, {'__builtins__': {}}, env)
            vals = [[eval(p, {'__builtins__': {}}, env) for p in s_] for s_ in sides]
        except Exception:
            return None
        if any(v != s_[0] for s_ in vals for v in s_) or any((s_[0] - vals[0][0]) % M_ for s_ in vals):
            return False
    return True
# form: (kind, times printed, modulus to use when the form names none)
LETF = {
    'x \\equiv a \\pmod m': ('two', 18, None), 'x \\equiv b \\pmod n': ('two', 15, None),
    'x \\equiv y \\pmod m': ('two', 6, None), 'x \\equiv y \\pmod n': ('two', 6, None), 'x \\equiv y \\pmod{mn}': ('two', 7, None),
    'x \\equiv x_0 \\pmod m': ('two', 2, None), 'x \\equiv x_0 \\pmod n': ('two', 2, None), 'x \\equiv x_0 \\pmod{mn}': ('two', 2, None),
    'x_0 \\equiv a \\pmod m': ('two', 1, None), 'x_0 \\equiv b \\pmod n': ('two', 1, None),
    'x \\equiv x_0 \\equiv a \\pmod m': ('two', 1, None), 'x \\equiv x_0 \\equiv b \\pmod n': ('two', 1, None),
    'a + mt \\equiv b \\pmod n': ('two', 2, None), 'mt \\equiv b - a \\pmod n': ('two', 8, None),
    't \\equiv m^{-1}(b - a) \\pmod n': ('two', 5, None), 't \\equiv m^{-1} (b - a) \\pmod n': ('two', 1, None),
    'm \\cdot m^{-1} \\equiv 1 \\pmod n': ('two', 1, None), "n \\cdot n' \\equiv 1 \\pmod m": ('two', 1, None),
    "x \\equiv a n n' + b m m' \\pmod{mn}": ('two', 2, None), "x \\equiv a n n' + b m m'": ('two', 1, 'mn'), 'x \\equiv au + bv \\pmod{mn}': ('two', 1, None),
    'u \\equiv 1 \\pmod m': ('two', 1, None), 'u \\equiv 0 \\pmod n': ('two', 1, None), "u = n n' \\equiv 1": ('two', 1, 'm'), 'u \\equiv 0': ('two', 1, 'n'),
    'v \\equiv 0': ('two', 1, 'm'), 'v \\equiv 1': ('two', 1, 'n'), 'u + v \\equiv 1 \\pmod{mn}': ('two', 2, None),
    'x_0 = au + bv \\equiv a \\cdot 1 + b \\cdot 0 = a \\pmod m': ('two', 1, None), 'x_0 = au + bv \\equiv a \\cdot 0 + b \\cdot 1 = b \\pmod n': ('two', 1, None),
    # equal remainders: the shortcut of tab 1
    'x \\equiv a \\pmod n': ('eq', 2, None), 'x \\equiv a \\pmod{mn}': ('eq', 2, None),
    # other settings, counted only
    'x \\equiv a_1 \\pmod{n_1}': ('named', 3, None), 'x \\equiv a_2 \\pmod{n_2}': ('named', 1, None), 'x \\equiv a_k \\pmod{n_k}': ('named', 2, None),       # Theorem 6, and the hypothesis and the goal of its induction, written out
    'x \\equiv a_i \\pmod{n_i}': ('named', 2, None), 'x \\equiv a_{k + 1} \\pmod{n_{k + 1}}': ('named', 3, None), 'x \\equiv c \\pmod M': ('named', 3, None),
    'x \\equiv a_1 N_1 y_1 + a_2 N_2 y_2 + \\cdots + a_k N_k y_k \\pmod N': ('named', 1, None),
    'x \\equiv\\ a_1 N_1 y_1 + a_2 N_2 y_2 + \\cdots': ('named', 1, None), 'N_i y_i \\equiv 1 \\pmod{n_i}': ('named', 1, None), 'N_i y_i \\equiv 0 \\pmod{n_j}': ('named', 1, None),
    'x \\equiv x_0 \\pmod L': ('named', 2, None),                                                                                                  # Theorem 7
    'a^k \\equiv 1 \\pmod{mn}': ('named', 1, None), 'a^k \\equiv 1 \\pmod m': ('named', 1, None), 'a^k \\equiv 1 \\pmod n': ('named', 1, None),       # orders, in a drop-down of tab 4
    'x^2 \\equiv 1': ('named', 2, None), 'x^2 \\equiv 1 \\pmod{15}': ('named', 2, None), 'x \\equiv 1': ('named', 1, None), 'x \\equiv -1': ('named', 1, None),
    'x \\equiv \\pm 1 \\pmod 3': ('named', 2, None), 'x \\equiv \\pm 1 \\pmod 5': ('named', 2, None),
    'ax \\equiv b \\pmod n': ('named', 1, None), 'c \\equiv m^7 \\pmod{55}': ('named', 1, None),                                                    # Sheet 5's congruence; the toy key, where m is a message
    'x \\equiv y \\pmod 4': ('named', 1, None), 'x \\equiv y \\pmod 9': ('named', 1, None), 'x \\equiv y \\pmod{36}': ('named', 1, None), 'x \\equiv y \\pmod{12}': ('named', 1, None),   # the drill's true-or-false items (section 1)
    'u \\equiv 1 \\pmod 5': ('named', 1, None), 'u \\equiv 0 \\pmod 7': ('named', 1, None),                                                          # a drill question (section 1)
    'x \\equiv 2': ('named', 1, None), 'x \\equiv -2': ('named', 1, None),                                                                           # two flashcards, tied in section 10b
    "m' \\equiv -3 \\equiv 8": ('named', 1, None),                                                                                                  # tied in section 10b
    'x \\equiv 4u + 2v = 88 + 112 = 200 = 2 \\cdot 77 + 46': ('named', 1, None),                                                                    # Quiz B 2, whose key computes it
    # a sum reduced by a division: the scanner checks the arithmetic, section 3 the remainder, section 6a the class that follows
    'x \\equiv 3 \\cdot 22 + 5 \\cdot 56 = 346 = 4 \\cdot 77 + 38': ('named', 1, None), 'x \\equiv 6 \\cdot 22 + 1 \\cdot 56 = 188 = 2 \\cdot 77 + 34': ('named', 1, None),
    'x \\equiv 3 \\cdot 16 + 6 \\cdot 25 = 198 = 4 \\cdot 40 + 38': ('named', 1, None), 'x \\equiv 4 \\cdot 16 + 1 \\cdot 25 = 89 = 2 \\cdot 40 + 9': ('named', 1, None),
}
let_seen = {}
for label, text in UNITS:
    text2 = prep(text)
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text2, flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            if '\\equiv' in stmt and letters(stmt) and not xcong(stmt) and not lin_sol(stmt, 7):
                key_ = ' '.join(stmt.split())
                let_seen[key_] = let_seen.get(key_, 0) + 1
let_tested = 0
for x_, k_ in sorted(let_seen.items()):
    A(x_ in LETF, 'a congruence written with letters is not in the table of section 7c, so nothing tests it: $%s$' % x_)
    if x_ in LETF:
        kind_, times_, hint_ = LETF[x_]
        A(k_ == times_, '$%s$ is printed %d time(s); the table of section 7c expects %d' % (x_, k_, times_))
        if kind_ in ('two', 'eq'):
            got_ = let_test(x_, hint_, equal=(kind_ == 'eq'))
            let_tested += 1
            A(got_ is True, ('section 7c cannot read $%s$' if got_ is None else '$%s$ fails for some coprime moduli and remainders, and the sheet states it') % x_)
            if kind_ == 'eq':
                A(let_test(x_, hint_) is False, '$%s$ should hold only when the two remainders are equal' % x_)
for x_ in LETF:
    A(x_ in let_seen, 'the table of section 7c lists $%s$, which the sheet no longer prints' % x_)
A(let_tested >= 30, 'only %d forms were tested by substitution (expected at least 30)' % let_tested)
# the test tells the statements from their wrong forms
A(all(let_test(w_) is False for w_ in ('u \\equiv 0 \\pmod m', 'u \\equiv 1 \\pmod n', 'x \\equiv b \\pmod m', "x \\equiv a n m' + b m n' \\pmod{mn}", "x \\equiv a m m' + b n n' \\pmod{mn}", 'mt \\equiv a - b \\pmod n',
                                       't \\equiv m^{-1}(a - b) \\pmod n', 'u + v \\equiv 0 \\pmod{mn}', 'x \\equiv y \\pmod{mnn}', 'a + nt \\equiv b \\pmod n', 'x_0 = au + bv \\equiv a \\cdot 0 + b \\cdot 1 = b \\pmod m',
                                       "n \\cdot n' \\equiv 1 \\pmod n", 'm \\cdot m^{-1} \\equiv 1 \\pmod m'))
  and let_test('x \\equiv a \\pmod m') is True and let_test("u = n n' \\equiv 1", 'm') is True and let_test('v \\equiv 1', 'm') is False,
  'the substitution test of section 7c tells the statements from their wrong forms')
# ───────── 10. every number that is only mentioned is supported by a statement that was checked ─────────
# A bare number ($53$) or a named value ($n = 60$) cannot be true or false on its own. Inside one unit of text, each
# number of 3 or more in such a mention has to appear in a statement of the same unit that the scanner evaluated, in a
# list, table, division line or claim sentence that was checked, or in a sentence tied to computed values below. A
# number that fails this is a slip, or belongs on the reviewed list with the unit it is in.
SUPPORT_OK = set()
def tie(unit, nums, src, text, cond=True):
    """A sentence rebuilt from computed values has to be printed as written; its numbers then count as supported in that unit."""
    A(cond and text in src, 'expected text not found (or its condition is false): ' + text)
    SUPPORT_OK.update((unit, n_) for n_ in nums)
def fc_tie(n_, nums, text, cond=True):
    A(cond and text in fcards[n_ - 1], 'flashcard %d: expected text not found (or its condition is false): %s' % (n_, text))
    SUPPORT_OK.update(('flashcard %d' % n_, v) for v in nums)
def reviewed(unit, nums, why):
    """Numbers that are part of a general statement or a label (a step number, a size limit); each was read."""
    SUPPORT_OK.update((unit, n_) for n_ in nums)
QA, QB = C.QUIZ['qa'], C.QUIZ['qb']
_UT = [(label, ' '.join(re.sub(r'<[^>]+>', ' ', text).split())) for label, text in UNITS]
if os.environ.get('NT8_DUMP'):
    open(os.environ['NT8_DUMP'], 'w', encoding='utf-8').write('\n'.join('%s\t%s' % u for u in _UT))
def T(text, cond=True, times=1, also=()):
    """A sentence that has to be printed as written (tags and line breaks aside), next to the computed condition that makes
    it the right sentence. The numbers of 3 or more in its formulas then count as supported in the unit that holds it."""
    hits = [label for label, u in _UT for _ in range(u.count(text))]
    A(bool(cond) and len(hits) == times, 'expected %d time(s), found %d (or the condition is false): %s' % (times, len(hits), text))
    nums = {int(v) for f in re.findall(r'\$([^$]+)\$', text) for v in re.findall(r'\d+', re.sub(r'_\{[^}]*\}|_\d|\^\{-1\}', '', f.replace('{,}', '')))}
    SUPPORT_OK.update((label, n_) for label in set(hits) for n_ in list(nums) + list(also))
# "from $0$ to $K$": K + 1 has to be a modulus named in the same unit, or the product of two or three of them
RANGE0 = re.compile(r'\$0\$ to \$(\d+)\$')
MODS_IN = (r'\\pmod\s*\{?(\d+)\}?', r'\\bmod\s*\{?(\d+)\}?', r'[Mm]odulo \$(\d+)\$', r'[Ff]or \$(\d+)\$ and \$\d+\$', r'[Ff]or \$\d+\$ and \$(\d+)\$', r'\$[nN] = (\d+)')
ranges_seen = 0
for label, u in _UT:
    u = re.sub(r'The page takes [^.]*\.', ' ', u)          # the limits of a widget are tied to app.js below
    found = RANGE0.findall(u)
    if not found:
        continue
    M_ = sorted({int(v) for pat in MODS_IN for v in re.findall(pat, u)})
    ok = set(M_) | {a * b for a, b in itertools.combinations(M_, 2)} | {a * b * c for a, b, c in itertools.combinations(M_, 3)}
    for K in map(int, found):
        ranges_seen += 1
        A(K + 1 in ok, '%s: "$0$ to $%d$", and %d is not a modulus of this unit or a product of its moduli %s' % (label, K, K + 1, M_))
        SUPPORT_OK.add((label, K))
A(ranges_seen >= 10, 'only %d ranges "$0$ to $K$" were found (expected at least 10)' % ranges_seen)
CD = cdata
SUNZI = ((2, 3), (3, 5), (2, 7))
def solves(x, pairs):
    return all((x - a) % n == 0 for a, n in pairs)
def no_two_coprime(L):
    """No factor common to all the numbers, and yet no two of them are coprime."""
    return math.gcd(*L) == 1 and all(g(a, b) > 1 for a, b in itertools.combinations(L, 2))
def shared_fails(X, a, b):
    """X is a multiple of a and of b, and not of their product: the two moduli share a factor."""
    return X % a == 0 and X % b == 0 and X % (a * b) != 0 and g(a, b) > 1
def limits(src, wid, lo, hi):
    return 'id="%s" min="%d" max="%d"' % (wid, lo, hi) in src
# ── cheat sheet ──
T('Without coprime this fails: $12$ is a multiple of $4$ and of $6$, but not of $24$.', shared_fails(12, 4, 6) and 4 * 6 == 24)
T('For the moduli $3$, $5$, $7$ and the remainders $2$, $3$, $2$: $x \\equiv 2 \\cdot 70 + 3 \\cdot 21 + 2 \\cdot 15 = 233 \\equiv 23 \\pmod{105}$.',
  crt(*SUNZI) == 23 and [35 * inv(35, 3), 21 * inv(21, 5), 15 * inv(15, 7)] == [70, 21, 15] and 3 * 5 * 7 == 105)
T('write $x \\equiv 8 \\pmod{15}$, not only $x = 8$.', crt((2, 3), (3, 5)) == 8)
T('$6$, $10$ and $15$ have no common factor, and no two of them are coprime.', no_two_coprime([6, 10, 15]))
# ── tab 1 ──
T('Divide a number by $3$, then divide the same number by $5$.', '$x \\bmod 3$ and $x \\bmod 5$: its remainders on division by $3$ and by $5$.' in tabs_a)
T('The page takes $m$ and $n$ from $2$ to $9$.', "rg.m = clampInt(byId('rg-m').value, 2, 9, 3); rg.n = clampInt(byId('rg-n').value, 2, 9, 5)" in appjs and limits(tabs_a, 'rg-m', 2, 9) and limits(tabs_a, 'rg-n', 2, 9)
  and "ug.m = clampInt(byId('ug-m').value, 2, 9, 3); ug.n = clampInt(byId('ug-n').value, 2, 9, 5)" in appjs and limits(tabs_b, 'ug-m', 2, 9) and limits(tabs_b, 'ug-n', 2, 9), times=2)
T('The numbers $0$ and $12$ both have the pair $(0, 0)$, so the pairs repeat after $12$ steps, and only $12$ of the $24$ cells are ever reached.',
  lcm(4, 6) == 12 and 4 * 6 == 24 and len({(x % 4, x % 6) for x in range(24 * 5)}) == 12 and (12 % 4, 12 % 6) == (0, 0))
T('The numbers $8$ and $23$ have the same remainders modulo $3$ and modulo $5$, and they differ by $15$.', (8 % 3, 8 % 5) == (23 % 3, 23 % 5) and 23 - 8 == 15 == 3 * 5)
T('Take $m = 4$, $n = 6$ and $D = 12$. Both $4$ and $6$ divide $12$, but $24$ does not.', shared_fails(12, 4, 6) and 4 * 6 == 24)
T('Sheet 7 used a special case for the primes $3$, $11$ and $17$ to explain why $561$ passes the Fermat test.',
  3 * 11 * 17 == 561 and all(is_prime(p) for p in (3, 11, 17)) and all(mpow(a, 560, 561) == 1 for a in range(2, 561) if g(a, 561) == 1))
T('For $3$ and $5$: the numbers $0$ to $14$ have $15$ different pairs (step 2), and there are $15$ pairs (step 1). The pair $(2, 3)$ belongs to $x_0 = 8$ (step 3), and the solutions are $8 + 15k$ (step 4).',
  len({(x % 3, x % 5) for x in range(15)}) == 15 == 3 * 5 and crt((2, 3), (3, 5)) == 8)
T('The complete answer is $x \\equiv 8 \\pmod{15}$, which also contains $23$, $38$ and $-7$.', all(solves(v, ((2, 3), (3, 5))) and (v - 8) % 15 == 0 for v in (23, 38, -7)))
# ── tab 2 ──
T('The page takes $m$ and $n$ from $2$ to $999$, and $a$ and $b$ from $0$ to $9999$.',
  "sv.a = clampInt(byId('sv-a').value, 0, 9999, 3); sv.m = clampInt(byId('sv-m').value, 2, 999, 7); sv.b = clampInt(byId('sv-b').value, 0, 9999, 5); sv.n = clampInt(byId('sv-n').value, 2, 999, 11);" in appjs
  and limits(tabs_a, 'sv-a', 0, 9999) and limits(tabs_a, 'sv-m', 2, 999) and limits(tabs_a, 'sv-b', 0, 9999) and limits(tabs_a, 'sv-n', 2, 999))
T("Leaving the formula's value unreduced. $346$ is a solution, but the standard answer is its remainder modulo $77$: $x \\equiv 38 \\pmod{77}$.",
  3 * (11 * inv(11, 7)) + 5 * (7 * inv(7, 11)) == 346 and 346 % 77 == 38 == crt((3, 7), (5, 11)))
# ── tab 3 ──
T('And what happens when the moduli share a factor, as $4$ and $6$ do (Theorem 7)?', g(4, 6) > 1)
T('The last two presets contain the moduli $4$ and $6$, which share a factor.',
  g(4, 6) > 1 and re.findall(r'onclick="chSet\(([^)]*)\)"', tabs_b)[-2:] == ['1, 4, 3, 6, 2, 5', '1, 4, 2, 6, 2, 5']
  and all(pairwise([int(v) for v in p.split(', ')][1::2]) for p in re.findall(r'onclick="chSet\(([^)]*)\)"', tabs_b)[:-2]))
T('The page takes moduli from $2$ to $99$ and remainders from $0$ to $999$.',
  "ch.a[i] = clampInt(byId('ch-a' + (i + 1)).value, 0, 999, da[i]); ch.n[i] = clampInt(byId('ch-n' + (i + 1)).value, 2, 99, dn[i]);" in appjs
  and all(limits(tabs_b, 'ch-a%d' % i, 0, 999) and limits(tabs_b, 'ch-n%d' % i, 2, 99) for i in (1, 2, 3)))
T('asks for a number that leaves the remainder $2$ on division by $3$, the remainder $3$ on division by $5$, and the remainder $2$ on division by $7$.',
  SUNZI == ((2, 3), (3, 5), (2, 7)) and any('Given $x \\equiv 2 \\pmod 3$, $x \\equiv 3 \\pmod 5$ and $x \\equiv 2 \\pmod 7$.' in u for _l, u in _UT))
T('The smallest positive solution is $23$, and the next ones are $128$ and $233$.', sols(SUNZI) == ([23], 105) and [23 + 105, 23 + 2 * 105] == [128, 233])
T("Example: $3$, $5$ and $7$ are pairwise coprime and $N = 105$. Sunzi's system has the one solution $23$ from $0$ to $104$, and all its solutions are $x \\equiv 23 \\pmod{105}$.",
  pairwise([3, 5, 7]) and 3 * 5 * 7 == 105 and sols(SUNZI) == ([23], 105))
T("For Sunzi's system with $k = 2$ merged congruences: $M = 15$ and $c = 8$. The new modulus $7$ is coprime to $3$ and to $5$, so it is coprime to $15$.",
  3 * 5 == 15 and crt(*SUNZI[:2]) == 8 and g(7, 3) == g(7, 5) == g(7, 15) == 1)
T('The moduli $6$, $10$ and $15$ fail, although no prime divides all three.', no_two_coprime([6, 10, 15]))
T("For Sunzi's first congruence that is the inverse of $35$ modulo $3$, which is $2$.", 105 // 3 == 35 and inv(35, 3) == 2)
T("$233$ solves Sunzi's system, but the standard answer is its remainder modulo $105$, which is $23$.", solves(233, SUNZI) and 233 % 105 == 23)
# ── tab 4 ──
T('For $3$ and $5$: $r$ can be $1$ or $2$, and $s$ can be $1$, $2$, $3$ or $4$.', cop(3) == [1, 2] and cop(5) == [1, 2, 3, 4])
T('The toy key of Sheets 5 to 7: $n = 55 = 5 \\cdot 11$, $e = 7$, $d = 23$.', 5 * 11 == 55 and is_prime(5) and is_prime(11) and (7 * 23) % phi(55) == 1 and all(mpow(mpow(m_, 7, 55), 23, 55) == m_ for m_ in range(55)))
T('Solve the pair of congruences, which gives $49$.', crt((1, 4), (24, 25)) == 49 == mpow(7, 2026, 100))
# ── tab 5 ──
T('Given $m = 4$, $n = 7$, with $\\gcd(4, 7) = 1$, and the remainders $a = 2$, $b = 3$. Wanted: the class of solutions modulo $28$.', 4 * 7 == 28 and sols([(2, 4), (3, 7)]) == ([10], 28))
T('Given $a = 7$, $m = 13$, $b = 4$, $n = 17$, with $\\gcd(13, 17) = 1$. Wanted: the class of solutions modulo $221$.', 13 * 17 == 221 and sols([(7, 13), (4, 17)]) == ([72], 221))
T('A stack of cards has between $50$ and $100$ cards. Dealt into piles of $7$, it leaves $3$ cards over. Dealt into piles of $10$, it leaves $7$ over.',
  [x for x in range(50, 101) if x % 7 == 3 and x % 10 == 7] == [87])
T('Only $87$ lies between $50$ and $100$.', [x for x in range(50, 101) if solves(x, ((3, 7), (7, 10)))] == [87] and crt((3, 7), (7, 10)) == 17)
# ── practice ──
T('Each question gives two congruences with coprime moduli $m$ and $n$ from $3$ to $11$.', 'do { m = randInt(3, 11); n = randInt(3, 11); a = randInt(0, m - 1); b = randInt(0, n - 1); }' in appjs and 'while (gcd(m, n) !== 1 ||' in appjs)
# ── flashcards ──
T('For $m = 3$ and $n = 5$, the number $8$ sits in row $2$ and column $3$.', (8 % 3, 8 % 5) == (2, 3))
T('Example: $3$ and $5$ divide $30$, and so does $15$.', 30 % 3 == 0 and 30 % 5 == 0 and 30 % 15 == 0 and g(3, 5) == 1 and 3 * 5 == 15)
T('$12 \\equiv 0$ modulo $4$ and modulo $6$, but $12$ is not a multiple of $24$.', shared_fails(12, 4, 6) and 4 * 6 == 24, times=2)
T('Example: $x \\equiv 2$ modulo $3$ and modulo $5$ gives $x \\equiv 2 \\pmod{15}$.', sols([(2, 3), (2, 5)]) == ([2], 15))
T('How many of the $24$ cells in the grid for $4$ and $6$ hold a number? ||| $12$. The numbers $0$ and $12$ have the same pair, so the pairs repeat after $12$ steps.',
  4 * 6 == 24 and len({(x % 4, x % 6) for x in range(24 * 5)}) == 12 == lcm(4, 6))
T('As a class: $x \\equiv 8 \\pmod{15}$. The number $8$ alone is one solution. The class names all of them, such as $-7$, $8$, $23$ and $38$.',
  crt((2, 3), (3, 5)) == 8 and all((v - 8) % 15 == 0 for v in (-7, 8, 23, 38)))
T('For $7$ and $11$: $22 + 56 = 78 = 1 \\cdot 77 + 1$.', (11 * inv(11, 7), 7 * inv(7, 11)) == (22, 56) and 7 * 11 == 77)
T('$3$, $5$, $7$ are pairwise coprime. $6$, $10$, $15$ are not, although no prime divides all three.', pairwise([3, 5, 7]) and no_two_coprime([6, 10, 15]))
T('The terms are $2 \\cdot 70$, $3 \\cdot 21$ and $2 \\cdot 15$, with the building blocks $70$, $21$ and $15$.',
  [35 * inv(35, 3), 21 * inv(21, 5), 15 * inv(15, 7)] == [70, 21, 15] and [a for a, _n in SUNZI] == [2, 3, 2] and 2 * 70 + 3 * 21 + 2 * 15 == 140 + 63 + 30)
T('For $3$ and $5$: rows $1, 2$ and columns $1, 2, 3, 4$.', cop(3) == [1, 2] and cop(5) == [1, 2, 3, 4])
T('Take $15 = 3 \\cdot 5$. The parts of $7$ are $1$ modulo $3$ and $2$ modulo $5$, and the parts of $8$ are $2$ and $3$.', (7 % 3, 7 % 5, 8 % 3, 8 % 5) == (1, 2, 2, 3))
T('The four square roots of $1$ modulo $15$ ||| $1$, $4$, $11$ and $14$.', [x for x in range(15) if x * x % 15 == 1] == [1, 4, 11, 14])
T('The last two digits of $7^{2026}$, through the parts $4$ and $25$ ||| $49$.', mpow(7, 2026, 100) == 49 and 4 * 25 == 100 and g(4, 25) == 1)
T('The pair $x \\equiv 1 \\pmod 4$, $x \\equiv 24 \\pmod{25}$ gives $49$.', crt((1, 4), (24, 25)) == 49)
T('Decrypt $c = 7$ with the toy key $n = 55 = 5 \\cdot 11$, $d = 23$, through the parts ||| $13$.', mpow(7, 23, 55) == 13)
T('The pair $x \\equiv 3 \\pmod 5$, $x \\equiv 2 \\pmod{11}$ gives $13$.', crt((3, 5), (2, 11)) == 13)
T('For $n = 55$ the parts are $5$ and $11$, and the two small powers $2^3$ and $7^3$ replace one power with the exponent $23$.',
  5 * 11 == 55 and 7 % 5 == 2 and 23 % (5 - 1) == 3 and 23 % (11 - 1) == 3 and mpow(7, 23, 5) == mpow(2, 3, 5) and mpow(7, 23, 11) == mpow(7, 3, 11))
T('A stack of cards leaves $3$ in piles of $7$ and $7$ in piles of $10$. It has between $50$ and $100$ cards. How many? ||| $87$.',
  [x for x in range(50, 101) if x % 7 == 3 and x % 10 == 7] == [87])
T('and $17 + 70 = 87$ is the only member between $50$ and $100$.', [x for x in range(50, 101) if (x - 17) % 70 == 0] == [87])
T('For $4$ and $9$ it is $36$. For $4$ and $6$ it is $12$.', lcm(4, 9) == 36 == 4 * 9 and g(4, 9) == 1 and lcm(4, 6) == 12)
T('Modulo $15$ every order divides $\\operatorname{lcm}(2, 4) = 4$, so no unit has order $8$.',
  (phi(3), phi(5)) == (2, 4) and phi(15) == 8 and all(4 % order(a, 15) == 0 for a in cop(15)))
# ── quiz explanations and drill solutions ──
T('And from $0$ to $14$ there is one solution, not $3 + 5 = 8$ of them.', len(sols([(2, 3), (3, 5)])[0]) == 1)
T('Take $m = 4$ and $n = 6$: $12 \\equiv 0$ modulo $4$ and modulo $6$, but $12$ is not a multiple of $24$.', shared_fails(12, 4, 6) and 4 * 6 == 24)
T('Two odd moduli can fail as well: $45 \\equiv 0$ modulo $9$ and modulo $15$, but $45$ is not a multiple of $135$.', shared_fails(45, 9, 15) and 9 * 15 == 135 and 9 % 2 == 15 % 2 == 1)
T('$8$ leaves $2$ modulo $3$ and $3$ modulo $5$.', (8 % 3, 8 % 5) == (2, 3))
T('for $3$ and $5$ there are $15$ pairs.', 3 * 5 == 15)
T('gives $7t \\equiv 2 \\pmod{11}$, and $7^{-1} \\equiv 8$, so $t \\equiv 16 \\equiv 5$ and $x = 38$.', inv(7, 11) == 8 and (8 * 2) % 11 == 5 and 3 + 7 * 5 == 38 == crt((3, 7), (5, 11)))
T('has $g = 2$ and $b - a = 2$, and $x = 9$ solves it.', g(4, 6) == 2 and 3 - 1 == 2 and solves(9, ((1, 4), (3, 6))))
T('The number $9$ solves the pair $x \\equiv 1 \\pmod 4$, $x \\equiv 3 \\pmod 6$.', solves(9, ((1, 4), (3, 6))))
T('The class of $9$ modulo $12$: $\\ldots, -3, 9, 21, 33, \\ldots$', sols([(1, 4), (3, 6)]) == ([9], 12) and [9 + 12 * k for k in (-1, 0, 1, 2)] == [-3, 9, 21, 33])
T('is a solution, and the class modulo the product $24$ leaves it out.', 4 * 6 == 24 and (21 - 9) % 24 != 0 and solves(21, ((1, 4), (3, 6))))
T('And $9$ is not the only solution, since $21$ is one too.', solves(9, ((1, 4), (3, 6))) and solves(21, ((1, 4), (3, 6))))
T('With the remainders $1$ and $3$ the difference is $2$, and $x = 7$ works.', solves(7, ((1, 6), (3, 4))))
T('For the moduli $6$ and $9$ the GCD is $3$, and it divides $5 - 2 = 3$: $x = 14$ works.', g(6, 9) == 3 and solves(14, ((2, 6), (5, 9))))
T('For the moduli $5$ and $10$ the remainders are equal, so the difference is $0$, and $x = 3$ works.', solves(3, ((3, 5), (3, 10))))
T('The modulus $24$ is the product, and it leaves out the solution $23 = 5 \\cdot 4 + 3 = 3 \\cdot 6 + 5$.', 4 * 6 == 24 and solves(23, ((3, 4), (5, 6))) and (23 - 11) % 24 != 0)
T('A counterexample: $12 \\equiv 0$ modulo $4$ and modulo $6$, but $12$ is not congruent to $0$ modulo $24$.', shared_fails(12, 4, 6) and 4 * 6 == 24)
#TIES#
MENTION = re.compile(r'-?\d+|[A-Za-z](?:_\{?\w+\}?)?(?:\^\{-1\})? = -?\d+')
unsupported, mentions = [], 0
def read_unit(label, text):
    known, weak = set(VERIFIED.get(label, ())), []
    stated, asked = set(), []
    text = prep(text)
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S):
        ctx = None
        for stmt in statements(mm.group(1) or mm.group(2)):
            if not re.search(r'\d', stmt):
                continue
            nums = {int(v) for v in re.findall(r'\d+', re.sub(r'_\{[^}]*\}|_\d|\^\{-1\}', '', stmt.replace('{,}', '')))}
            if needs_ctx(stmt) and not letters(stmt):
                ctx = ctx or nearest_mod(text, mm.start(), mm.end())
            if evaluate(stmt, ctx):
                known |= nums
                if ctx is not None and needs_ctx(stmt):
                    known.add(ctx)                       # the modulus the statement was read with
            elif MENTION.fullmatch(stmt):
                weak.append((stmt, nums))
    return known, weak, stated, asked
READ = [read_unit(label, text) for label, text in UNITS]
for ui, (label, text) in enumerate(UNITS):
    known, weak = READ[ui][:2]
    # the question of a worked example (tab 5) is answered in the unit that follows it: its numbers are supported there
    labels = [label]
    if re.match(r'tabs_b\.html \[Example \d+:', label) and ui + 1 < len(UNITS) and 'Show solution' in UNITS[ui + 1][0]:
        known = known | READ[ui + 1][0]
        labels.append(UNITS[ui + 1][0])
    for stmt, nums in weak:
        for n_ in sorted(nums):
            if n_ < 3:                                   # 0, 1 and 2 appear in general statements (a nonzero class, the product 1); the fingerprints hold them
                continue
            mentions += 1
            if n_ not in known and not any(lb.startswith(k) and v == n_ for k, v in SUPPORT_OK for lb in labels):
                unsupported.append((label, n_, stmt))
for label, n_, stmt in unsupported:
    A(False, '%s: the number %d in $%s$ appears in no checked statement of its unit' % (label, n_, stmt))
if '--leftover' in sys.argv:
    utext = dict(UNITS)
    for label, n_, stmt in unsupported:
        pl = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', prep(utext[label])))
        hits = [mm.start() for mm in re.finditer(r'\$\s*' + re.escape(stmt).replace(r'\ ', ' ') + r'\s*\$', pl)] or [mm.start() for mm in re.finditer(re.escape(stmt), pl)]
        ctx = ' // '.join(pl[max(0, h - 110):h + len(stmt) + 80] for h in hits[:3])
        print('UNSUP %s | %d | %s | %s' % (label[:60], n_, stmt, ctx))

# ───────── 10b. sentences the scanner cannot judge on its own ─────────
# A restated given has no "=" to test, a label is not a statement, and "$4 \nmid 6$" stays true when the 4 becomes a 5.
# The sweep (s8_sweep.py) finds these. Each one is rebuilt here from its numbers and has to be on the page as written,
# with the condition that makes it the right sentence.
def said(src, text, cond=True):
    A(cond and text in src, 'expected text not found (or its condition is false): ' + text)
def said_n(src, text, times, cond=True):
    A(cond and src.count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))
# ── sentences the number sweep turned up: each is rebuilt from computed values ──
# ── ties written by hand after the planted-error test ──
_Wh = {}
def swh(src, text, cond=True, times=1):
    if id(src) not in _Wh:
        _Wh[id(src)] = ' '.join(src.split())
    A(bool(cond) and _Wh[id(src)].count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))
swh(tabs_a, 'Both terms contain the factor $mn$, so $D = mn \\cdot (jc + id)$.',
    all(n * j * c * m + m * i * d * n == m * n * (j * c + i * d) for m in range(2, 6) for n in range(2, 6) for i in range(-3, 4) for j in range(-3, 4) for c in range(-3, 4) for d in range(-3, 4))
    and any(n * j * c * m + m * i * d * n != m * n * (i * c + j * d) for m in (2, 3) for n in (3, 5) for i in (1, 2) for j in (1, 3) for c in (1, 2) for d in (-1, 1)))
swh(tabs_a, '$3 \\cdot 56 + 5 \\cdot 22 = 278 = 3 \\cdot 77 + 47$ gives $47$, which solves the swapped pair $x \\equiv 5 \\pmod 7$, $x \\equiv 3 \\pmod{11}$.',
    crt((5, 7), (3, 11)) == 47 == (3 * 56 + 5 * 22) % 77 and crt((3, 7), (5, 11)) == 38 != 47)
swh(fc, 'Solve $x \\equiv 6 \\pmod 7$, $x \\equiv 1 \\pmod{11}$ with the blocks $u = 22$, $v = 56$ |||',
    (11 * inv(11, 7), 7 * inv(7, 11)) == (22, 56) and crt((6, 7), (1, 11)) == (6 * 22 + 1 * 56) % 77 == 34)
# each quiz question points to the tab that teaches it: Theorems 1 and 2 are in tab 1, 3 and 4 in tab 2, 5 to 7 in tab 3, 8 and 9 in tab 4
QUIZ_TAB = {'qa': [1, 1, 1, 2, 2, 3, 3, 3, 4, 4], 'qb': [1, 2, 2, 3, 3, 3, 4, 4, 4, 4]}
THM_TAB = {1: 1, 2: 1, 3: 2, 4: 2, 5: 3, 6: 3, 7: 3, 8: 4, 9: 4}
for qid in ('qa', 'qb'):
    for i_, q_ in enumerate(C.QUIZ[qid]):
        A(q_['ref'] == 'tab %d' % QUIZ_TAB[qid][i_], '%s q%d points to "%s", and it was reviewed for tab %d' % (qid, i_ + 1, q_['ref'], QUIZ_TAB[qid][i_]))
        cited = [int(v) for v in re.findall(r'Theorem (\d)', q_['q'])]
        A(all(THM_TAB[t_] == QUIZ_TAB[qid][i_] for t_ in cited), '%s q%d names Theorem %s in its question, which is taught in another tab than "%s"' % (qid, i_ + 1, cited, q_['ref']))
#SAID#
# ── sentences the number sweep turned up: each has to be printed as written, next to a computed condition ──
_W = {}
def sw(src, text, cond=True, times=1):
    """The sentence (white space normalised) has to be printed exactly `times` times in this source, and the condition has to hold."""
    if id(src) not in _W:
        _W[id(src)] = ' '.join(src.split())
    A(bool(cond) and _W[id(src)].count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))
CD = rd('content_data.py')
_R = range
_COP8 = [(m, n) for m in _R(2, 12) for n in _R(2, 12) if g(m, n) == 1]
_ALL8 = [(m, n) for m in _R(2, 12) for n in _R(2, 12)]
def _pair(x, m, n):
    return (x % m, x % n)
def _blocks(m, n):
    """u = n n' and v = m m' for coprime m and n."""
    return n * inv(n, m), m * inv(m, n)
_U78 = _blocks(7, 11)
_BEZ = all(any((c * m + d * n) == 1 for c in _R(-n, n + 1) for d in _R(-m, m + 1)) for m, n in _COP8)
_T1 = all((D % (m * n) == 0) == (D % m == 0 and D % n == 0) for m, n in _COP8 for D in _R(-2 * m * n, 2 * m * n + 1))
_T2 = all(len({_pair(x, m, n) for x in _R(m * n)}) == m * n for m, n in _COP8)
_T3 = all(sols([(a, m), (b, n)])[0] == [(a + m * ((inv(m, n) * (b - a)) % n)) % (m * n)] for m, n in _COP8 for a in _R(m) for b in _R(n))
_T4 = all(_pair(_blocks(m, n)[0], m, n) == (1, 0) and _pair(_blocks(m, n)[1], m, n) == (0, 1) and _pair(sum(_blocks(m, n)), m, n) == (1 % m, 1 % n) for m, n in _COP8)
_T5 = all((g(x, m * n) == 1) == (g(x, m) == 1 and g(x, n) == 1) and (g(x, m * n) > 1) == (g(x, m) > 1 or g(x, n) > 1) for m, n in _ALL8 for x in _R(0, 2 * m * n))
_PRIMEDIV = all((g(x, k) > 1) == any(x % p == 0 and k % p == 0 for p in PRIMES[:30]) for x in _R(1, 60) for k in _R(1, 60))
_T7 = all((len(sols([(a, m), (b, n)])[0]) == 1) == ((b - a) % g(m, n) == 0) and sols([(a, m), (b, n)])[1] == lcm(m, n) for m, n in _ALL8 for a in _R(m) for b in _R(n))
_LCMDIV = all((w % m == 0 and w % n == 0) == (w % lcm(m, n) == 0) for m, n in _ALL8 for w in _R(0, 3 * m * n))
_T8 = all(phi(m * n) == phi(m) * phi(n) and len([x for x in _R(m * n) if g(x, m * n) == 1]) == len([1 for r in _R(m) for s in _R(n) if g(r, m) == 1 and g(s, n) == 1]) for m, n in _COP8)
_UNITS15 = [x for x in _R(15) if g(x, 15) == 1]
_ROOTS15 = [x for x in _R(15) if (x * x) % 15 == 1]
def _order_lcm(a, m, n):
    return order(a, m * n) == lcm(order(a, m), order(a, n))
sw(body_top, '$3$, $5$, $7$.</td>', pairwise([3, 5, 7]) and 3 * 5 * 7 == 105)
sw(body_top, 'The cell in row $2$ and column $3$ holds $8$:', _pair(8, 3, 5) == (2, 3))
sw(body_top, '$115 - 38 = 77 = 7 \\cdot 11$, so $115$ and $38$ agree modulo $7$, modulo $11$ and modulo $77$.</p>', 115 - 38 == 77 == 7 * 11 and all((115 - 38) % k == 0 for k in (7, 11, 77)))
sw(body_top, '<h4>Method 1: substitute</h4>', True)
sw(body_top, '<h4>Method 2: a formula from two inverses</h4>', True)
sw(body_top, 'For $7$ and $11$:', _U78 == (22, 56))
sw(body_top, '<span class="cs-k">Plain English</span>The number $22$ leaves the remainders $1$ and $0$, and $56$ leaves $0$ and $1$.', _pair(22, 7, 11) == (1, 0) and _pair(56, 7, 11) == (0, 1))
sw(body_top, '<span class="cs-k">Plain English</span>The term for $n_i$ is built to leave the remainder $a_i$ modulo $n_i$ and $0$ modulo every other modulus.</p>', all((crt(*SUNZI) is not None) and ((105 // n) * inv(105 // n, n)) % n == 1 and all(((105 // n) * inv(105 // n, n)) % k == 0 for k in (3, 5, 7) if k != n) for n in (3, 5, 7)))
sw(body_top, '$\\varphi(15) = \\varphi(3)\\,\\varphi(5) = 2 \\cdot 4 = 8$.</p>', phi(15) == phi(3) * phi(5) == 2 * 4 == 8)
sw(body_top, '<span class="cs-k">Math</span>To find $7^{2026}$ modulo $100 = 4 \\cdot 25$: modulo $4$ the power is $1$, and modulo $25$ it is $7^6 \\equiv 24$.', 100 == 4 * 25 and mpow(7, 2026, 4) == 1 and mpow(7, 2026, 25) == mpow(7, 6, 25) == 24 and 2026 % phi(25) == 6)
sw(body_top, "In the formula, $a$ multiplies $n\\,n'$ and $b$ multiplies $m\\,m'$: each remainder goes with the block that is $1$ modulo its own modulus.</li>", _T4)
sw(tabs_a, '<span class="sv-k">a number: the smallest $x \\ge 0$ with that row and column</span><span class="sv-k crt-empty">shaded: no number has this pair</span><span class="sv-k crt-sel">outlined: the cell you picked</span></div>', True)
sw(tabs_a, 'The pair of remainders of $x$ is written $(x \\bmod 3,\\ x \\bmod 5)$.</div>', True)
sw(tabs_a, 'Here are the numbers from $0$ to $14$ with both remainders.</p>', len(list(_R(0, 15))) == 3 * 5)
sw(tabs_a, '$8$ has the pair $(2, 3)$, and no other column has that pair.', _pair(8, 3, 5) == (2, 3) and [x for x in _R(15) if _pair(x, 3, 5) == (2, 3)] == [8])
sw(tabs_a, '$x$ sits in the row $r = x \\bmod 3$ and the column $s = x \\bmod 5$.</p>', True)
sw(tabs_a, 'After $14$ the pattern starts again:', 14 == 3 * 5 - 1 and _pair(15, 3, 5) == _pair(0, 3, 5))
sw(tabs_a, '$15$ has the pair $(0, 0)$ like $0$, and $23 = 8 + 15$ has the pair $(2, 3)$ like $8$.</p>', _pair(15, 3, 5) == (0, 0) == _pair(0, 3, 5) and 23 == 8 + 15 and _pair(23, 3, 5) == (2, 3) == _pair(8, 3, 5))
sw(tabs_a, 'Now take the moduli $4$ and $6$, which share the factor $2$.', g(4, 6) == 2)
sw(tabs_a, 'A pair such as $(1, 2)$ is impossible here: a number that leaves $1$ on division by $4$ is odd, and a number that leaves $2$ on division by $6$ is even.', not [x for x in _R(12) if _pair(x, 4, 6) == (1, 2)] and all(x % 2 == 1 for x in _R(1, 60, 4)) and all(x % 2 == 0 for x in _R(2, 60, 6)))
sw(tabs_a, '$115 - 38 = 77 = 7 \\cdot 11$, so $115$ and $38$ agree modulo $7$, modulo $11$ and modulo $77$.', 115 - 38 == 77 == 7 * 11 and all((115 - 38) % k == 0 for k in (7, 11, 77)))
sw(tabs_a, "$c$, $d$: integers with $cm + dn = 1$, from B&eacute;zout's identity.", _BEZ)
sw(tabs_a, 'For the other, write $D = D \\cdot 1$ and replace the $1$ by $cm + dn$.</p>', _BEZ and _T1)
sw(tabs_a, 'Multiply the equation of step 2 by $D$:', True)
sw(tabs_a, 'Take $m = 3$, $n = 5$ and $D = 30$.', 30 % 3 == 0 and 30 % 5 == 0 and g(3, 5) == 1)
sw(tabs_a, '$2 \\cdot 3 + (-1) \\cdot 5 = 1$, so $c = 2$ and $d = -1$.', 2 * 3 + (-1) * 5 == 1)
sw(tabs_a, 'Also $30 = 3 \\cdot 10 = 5 \\cdot 6$, so $i = 10$ and $j = 6$.', 30 == 3 * 10 == 5 * 6)
sw(tabs_a, 'Step 4 gives $30 = 15 \\cdot (6 \\cdot 2 + 10 \\cdot (-1)) = 15 \\cdot 2$.</div>', 30 == 15 * (6 * 2 + 10 * (-1)) == 15 * 2 and 15 == 3 * 5)
sw(tabs_a, 'Step 2 is not available:', g(4, 6) != 1)
sw(tabs_a, '$4c + 6d$ is always even, so it is never $1$.</div>', all((4 * c + 6 * d) % 2 == 0 for c in _R(-9, 10) for d in _R(-9, 10)))
sw(tabs_a, 'By step 2 the $mn$ numbers have $mn$ different pairs, and by step 1 there are only $mn$ pairs.', _T2)
sw(tabs_a, '<span class="gk">Given</span> $m = 3$, $n = 5$, with $\\gcd(3, 5) = 1$.', g(3, 5) == 1)
sw(tabs_a, 'Wanted: the $x$ from $0$ to $14$ with $x \\bmod 3 = 2$ and $x \\bmod 5 = 3$.</div>', sols([(2, 3), (3, 5)]) == ([8], 15) and 14 == 15 - 1)
sw(tabs_a, '$x \\equiv 2 \\pmod 3$ and $x \\equiv 2 \\pmod 5$ give $x \\equiv 2 \\pmod{15}$.</p>', sols([(2, 3), (2, 5)]) == ([2], 15))
sw(tabs_a, 'For $4$ and $6$ the pair $x \\equiv 1 \\pmod 4$, $x \\equiv 2 \\pmod 6$ has no solution.', sols([(1, 4), (2, 6)])[0] == [] and g(4, 6) > 1)
sw(tabs_a, 'In the example the remainder $2$ belongs to the modulus $3$, and the remainder $3$ belongs to the modulus $5$.', True)
sw(tabs_a, '<h3>Method 1: substitute</h3>', True)
sw(tabs_a, 'Example: for $x \\equiv 3 \\pmod 7$ and $x \\equiv 5 \\pmod{11}$, the inverse of $7$ modulo $11$ is $8$.', inv(7, 11) == 8 and g(7, 11) == 1)
sw(tabs_a, 'By steps 1 to 3, $x$ solves both congruences exactly when $x = a + mt$ with $t \\equiv m^{-1}(b - a) \\pmod n$.</p>', _T3)
sw(tabs_a, '<span class="gk">Given</span> $a = 3$, $m = 7$, $b = 5$, $n = 11$, with $\\gcd(7, 11) = 1$.', g(7, 11) == 1 and sols([(3, 7), (5, 11)]) == ([38], 77))
sw(tabs_a, 'Find the inverse of $7$ modulo $11$ with the extended Euclidean algorithm (Sheet 5).', inv(7, 11) == 8)
sw(tabs_a, 'Since $11 \\equiv 4 \\pmod 7$ and $4 \\cdot 2 = 8 \\equiv 1$, the inverse is $2$, so $t \\equiv 2 \\cdot 5 = 10 \\equiv 3 \\pmod 7$ and $x = 5 + 11 \\cdot 3 = 38$.</div>', 11 % 7 == 4 and (4 * 2) % 7 == 1 and inv(11, 7) == 2 and (2 * 5) % 7 == 3 and all((5 + 11 * t - 3) % 7 == 0 for t in (3,)) and 5 + 11 * 3 == 38)
sw(tabs_a, '<h3>Method 2: one formula from two inverses</h3>', True)
sw(tabs_a, 'Suppose you had a number $u$ with the remainders $1$ modulo $m$ and $0$ modulo $n$, and a number $v$ with the remainders $0$ and $1$.', _T4)
sw(tabs_a, "Example: for $m = 7$ and $n = 11$, $n' = 2$ because $11 \\cdot 2 = 22 = 3 \\cdot 7 + 1$, and $m' = 8$ because $7 \\cdot 8 = 56 = 5 \\cdot 11 + 1$.", inv(11, 7) == 2 and 11 * 2 == 22 == 3 * 7 + 1 and inv(7, 11) == 8 and 7 * 8 == 56 == 5 * 11 + 1)
sw(tabs_a, 'With $a = 3$ and $b = 5$:', sols([(3, 7), (5, 11)]) == ([(3 * 22 + 5 * 56) % 77], 77))
sw(tabs_a, "$2 \\cdot 11 \\equiv 1$, so $n' = 2$.", (2 * 11) % 7 == 1 and inv(11, 7) == 2)
sw(tabs_a, '$u + v$ leaves the remainder $1$ modulo $m$ and modulo $n$, so $u + v \\equiv 1 \\pmod{mn}$ by Theorem 1.', _T4 and _T1)
sw(tabs_a, 'Modulo $7$ it is congruent to $0$ and has no inverse.</li>', 7 % 7 == 0 and inv(7, 7) is None and inv(7, 11) == 8)
sw(tabs_a, "The remainder $a$ goes with $u = n\\,n'$, the block that is $1$ modulo $m$.</li>", _T4)
sw(tabs_a, 'In the worked example $t = 5$, and the answer is $x = 3 + 7 \\cdot 5 = 38$.</li>', (7 * 5) % 11 == (5 - 3) % 11 and 3 + 7 * 5 == 38)
sw(tabs_b, 'The moduli $15$ and $7$ are coprime.</li>', g(15, 7) == 1)
sw(tabs_b, '$7$ is coprime to $3$ and to $5$, so it is coprime to $15$.', g(7, 3) == 1 and g(7, 5) == 1 and g(7, 15) == 1, times=2)
sw(tabs_b, 'The number $10$ is not coprime to $15$, because $\\gcd(10, 5) = 5$.', g(10, 15) != 1 and g(10, 5) == 5)
sw(tabs_b, '$k$: a positive integer, used in step 1 for $m$, $n$ and $mn$ in turn.</div>', True)
sw(tabs_b, 'A GCD is greater than $1$ exactly when some prime divides both numbers.', _PRIMEDIV)
sw(tabs_b, 'A GCD above $1$ means a common prime.</strong>', _PRIMEDIV)
sw(tabs_b, '$\\gcd(x, mn) &gt; 1$ exactly when some prime divides $x$ and $mn$ (step 1).', _PRIMEDIV and _T5)
sw(tabs_b, 'That happens exactly when some prime divides $x$ and $m$, or $x$ and $n$ (step 2).', _T5)
sw(tabs_b, 'And that happens exactly when $\\gcd(x, m) &gt; 1$ or $\\gcd(x, n) &gt; 1$ (step 1 again).</p>', _PRIMEDIV and _T5)
sw(tabs_b, '<span class="gk">Key</span> $k$: the number of congruences, with $k \\ge 2$.', True)
sw(tabs_b, '$n_1, n_2, \\ldots, n_k$: integers that are at least $2$ and pairwise coprime, so $\\gcd(n_i, n_j) = 1$ whenever $i \\ne j$.', True)
sw(tabs_b, 'Assume $P(k)$ is true for some integer $k \\ge 2$.', True)
sw(tabs_b, '$P(2)$ is true, and whenever $P(k)$ is true, $P(k + 1)$ is true.', True)
sw(tabs_b, 'By induction, $P(k)$ is true for every integer $k \\ge 2$.</p>', True)
sw(tabs_b, 'The moduli $6$, $10$ and $15$ have no factor common to all three, but $\\gcd(6, 10) = 2$, $\\gcd(6, 15) = 3$ and $\\gcd(10, 15) = 5$.', no_two_coprime([6, 10, 15]) and (g(6, 10), g(6, 15), g(10, 15)) == (2, 3, 5))
sw(tabs_b, '$x \\equiv 3 \\pmod{5}$</td>', crt((1, 3), (3, 4), (4, 5)) == 19)
sw(tabs_b, 'Example with $m = 4$, $n = 6$, $g = 2$, $L = 12$: the pair $x \\equiv 1 \\pmod 4$, $x \\equiv 3 \\pmod 6$ has $b - a = 2$, and its solutions are $x \\equiv 9 \\pmod{12}$.', g(4, 6) == 2 and lcm(4, 6) == 12 and 3 - 1 == 2 and sols([(1, 4), (3, 6)]) == ([9], 12))
sw(tabs_b, 'Since $L$ is the smallest positive one, $r = 0$, and $L \\mid w$.</p>', _LCMDIV)
sw(tabs_b, 'So $x - x_0$ is a common multiple of $m$ and $n$, and by step 2, $x \\equiv x_0 \\pmod L$.</p>', _LCMDIV and _T7)
sw(tabs_b, '<span class="gk">Given</span> $a = 1$, $m = 4$, $b = 3$, $n = 6$.', sols([(1, 4), (3, 6)]) == ([9], 12))
sw(tabs_b, '$b - a = 2$, and $2 \\mid 2$.', 3 - 1 == 2 and g(4, 6) == 2 and 2 % 2 == 0)
sw(tabs_b, 'The next value $t = 5$ gives $x = 21 = 9 + 12$, in the same class.', sorted(t for t in _R(6) if (1 + 4 * t - 3) % 6 == 0) == [2, 5] and 1 + 4 * 5 == 21 == 9 + 12)
sw(tabs_b, '<span class="gk">Key</span> The modulus $6$ is split as $2 \\cdot 3$, with $\\gcd(2, 3) = 1$.</div>', 6 == 2 * 3 and g(2, 3) == 1)
sw(tabs_b, 'By Theorem 1 with $y = 3$, the congruence $x \\equiv 3 \\pmod 6$ holds exactly when $x \\equiv 3 \\pmod 2$ and $x \\equiv 3 \\pmod 3$, that is $x \\equiv 1 \\pmod 2$ and $x \\equiv 0 \\pmod 3$.', all(((x - 3) % 6 == 0) == ((x - 3) % 2 == 0 and (x - 3) % 3 == 0) == (x % 2 == 1 and x % 3 == 0) for x in _R(60)))
sw(tabs_b, 'For $x \\equiv 1 \\pmod 4$ and $x \\equiv 2 \\pmod 6$ the same split gives $x \\equiv 0 \\pmod 2$ from the second congruence and $x \\equiv 1 \\pmod 2$ from the first.', all(x % 2 == 0 for x in _R(2, 60, 6)) and all(x % 2 == 1 for x in _R(1, 60, 4)) and sols([(1, 4), (2, 6)])[0] == [])
sw(tabs_b, 'They disagree about $x$ modulo the shared factor $2$, so there is no solution.', g(4, 6) == 2 and sols([(1, 4), (2, 6)])[0] == [])
sw(tabs_b, 'With $m = 4$ and $n = 6$ the solutions are $12$ apart.', lcm(4, 6) == 12 and sols([(1, 4), (3, 6)])[1] == 12)
sw(tabs_b, 'A shortcut exists here: each remainder is $2$ less than its modulus, so $x + 2$ is a multiple of $3$, $4$ and $5$, and then of $60$.', all(n - a == 2 for a, n in ((1, 3), (2, 4), (3, 5))) and lcml([3, 4, 5]) == 60 and crt((1, 3), (2, 4), (3, 5)) == 60 - 2)
sw(tabs_b, 'Here is the grid for $3$ and $5$ with the units modulo $15$ marked.', g(3, 5) == 1 and 3 * 5 == 15)
sw(tabs_b, 'The units sit exactly in the rows $1$ and $2$, the units modulo $3$, crossed with the columns $1, 2, 3, 4$, the units modulo $5$.', [r for r in _R(3) if g(r, 3) == 1] == [1, 2] and [s for s in _R(5) if g(s, 5) == 1] == [1, 2, 3, 4] and all((g(x, 15) == 1) == (x % 3 in (1, 2) and x % 5 in (1, 2, 3, 4)) for x in _R(15)))
sw(tabs_b, '$\\varphi(15) = \\varphi(3)\\,\\varphi(5) = 2 \\cdot 4 = 8$ and $\\varphi(36) = \\varphi(4)\\,\\varphi(9) = 2 \\cdot 6 = 12$.', phi(15) == phi(3) * phi(5) == 2 * 4 == 8 and phi(36) == phi(4) * phi(9) == 2 * 6 == 12)
sw(tabs_b, 'By steps 1 and 3 they match the numbers $x$ from $0$ to $mn - 1$ that are coprime to $mn$, and there are $\\varphi(mn)$ of those.</p>', _T8)
sw(tabs_b, 'The pair $(2, 3)$ belongs to $8$, and $\\gcd(8, 15) = 1$.', _pair(8, 3, 5) == (2, 3) and g(8, 15) == 1)
sw(tabs_b, 'The pair $(0, 3)$ belongs to $3$, and $\\gcd(3, 15) = 3$.</div>', _pair(3, 3, 5) == (0, 3) and g(3, 15) == 3)
sw(tabs_b, 'Step 1 fails: for moduli that share a factor the numbers do not match the pairs one to one.</div>', not all(len({_pair(x, m, n) for x in _R(m * n)}) == m * n for m, n in _ALL8 if g(m, n) > 1) and all(len({_pair(x, m, n) for x in _R(m * n)}) < m * n for m, n in _ALL8 if g(m, n) > 1))
sw(tabs_b, 'Assume $P(r)$ is true for some integer $r \\ge 1$.', True)
sw(tabs_b, '$P(1)$ is true, and whenever $P(r)$ is true, $P(r + 1)$ is true.', True)
sw(tabs_b, '<h3>Use 1: a large power, one part at a time</h3>', True)
sw(tabs_b, '$\\gcd(7, 25) = 1$ and $\\varphi(25) = 20$.', g(7, 25) == 1 and phi(25) == 20)
sw(tabs_b, 'For $10^7$ modulo $55 = 5 \\cdot 11$: modulo $5$ the power is $0$, and modulo $11$ it is $(-1)^7 = -1 \\equiv 10$.', 55 == 5 * 11 and mpow(10, 7, 5) == 0 and (-1) ** 7 == -1 and 10 % 11 == (-1) % 11 and mpow(10, 7, 11) == 10)
sw(tabs_b, 'The pair $x \\equiv 0 \\pmod 5$, $x \\equiv 10 \\pmod{11}$ gives $10^7 \\equiv 10 \\pmod{55}$.</p>', crt((0, 5), (10, 11)) == 10 == mpow(10, 7, 55))
sw(tabs_b, '<h3>Use 2: decrypting with the two primes of the key <span class="beyond-badge">preview of Sheet 9</span></h3>', True)
sw(tabs_b, '<span class="step-label">Worked example: decrypt $c = 7$</span>', mpow(7, 23, 55) == 13 and mpow(13, 7, 55) == 7)
sw(tabs_b, '<span class="gk">Given</span> $c = 7$, $d = 23$, and $55 = 5 \\cdot 11$.', 55 == 5 * 11 and (7 * 23) % phi(55) == 1 and mpow(7, 23, 55) == 13)
sw(tabs_b, '$7^{23} \\bmod 55$.</div>', mpow(7, 23, 55) == 13)
sw(tabs_b, '$7 \\equiv 2$, and the exponent reduces modulo $4$:', 7 % 5 == 2 and phi(5) == 4 and 23 % 4 == 3 and mpow(7, 23, 5) == mpow(2, 3, 5) == 3)
sw(tabs_b, 'Modulo $11$: the exponent reduces modulo $10$:', phi(11) == 10 and 23 % 10 == 3 and mpow(7, 23, 11) == mpow(7, 3, 11) == 2)
sw(tabs_b, '$13^2 = 169 = 3 \\cdot 55 + 4$, so $13^2 \\equiv 4$, then $13^4 \\equiv 16$ and $13^7 = 13^4 \\cdot 13^2 \\cdot 13 \\equiv 16 \\cdot 4 \\cdot 13 = 832 = 15 \\cdot 55 + 7$.</li>', 13 ** 2 == 169 == 3 * 55 + 4 and (4 * 4) % 55 == 16 == mpow(13, 4, 55) and 16 * 4 * 13 == 832 == 15 * 55 + 7 and mpow(13, 7, 55) == 7)
sw(tabs_b, 'The two small powers $2^3$ and $7^3$ replaced one power with the exponent $23$.', 23 % phi(5) == 3 and 7 % 5 == 2 and 23 % phi(11) == 3 and 7 % 11 == 7)
sw(tabs_b, '<button class="example-toggle" onclick="toggleExample(this)"><span class="arrow">&#9654;</span><span class="tl">Why no unit modulo $15$ has order $8$ <span class="beyond-badge">extra depth</span></span></button>', phi(15) == 8 and all(order(u, 15) != 8 for u in _UNITS15))
sw(tabs_b, 'The smallest such $k \\ge 1$ is their least common multiple:', all(_order_lcm(a, m, n) for m, n in _COP8 for a in _R(1, m * n) if g(a, m * n) == 1))
sw(tabs_b, 'Modulo $3$ every order divides $\\varphi(3) = 2$, and modulo $5$ every order divides $\\varphi(5) = 4$.', phi(3) == 2 and phi(5) == 4 and all(2 % order(u, 3) == 0 for u in (1, 2)) and all(4 % order(u, 5) == 0 for u in (1, 2, 3, 4)))
sw(tabs_b, 'So modulo $15$ every order divides $\\operatorname{lcm}(2, 4) = 4$, and no unit has order $\\varphi(15) = 8$.', lcm(2, 4) == 4 and phi(15) == 8 and all(4 % order(u, 15) == 0 for u in _UNITS15))
sw(tabs_b, 'For example $\\operatorname{ord}_3(2) = 2$ and $\\operatorname{ord}_5(2) = 4$, so $\\operatorname{ord}_{15}(2) = 4$, and indeed $2^4 = 16 \\equiv 1 \\pmod{15}$.</p>', (order(2, 3), order(2, 5), order(2, 15)) == (2, 4, 4) and 2 ** 4 == 16 and 16 % 15 == 1)
sw(tabs_b, '<button class="example-toggle" onclick="toggleExample(this)"><span class="arrow">&#9654;</span><span class="tl">Four square roots of $1$ modulo $15$ <span class="beyond-badge">extra depth</span></span></button>', len(_ROOTS15) == 4)
sw(tabs_b, '<span class="gk">Key</span> $x$: a number from $0$ to $14$ with $x^2 \\equiv 1 \\pmod{15}$.</div>', 14 == 15 - 1 and _ROOTS15 == [1, 4, 11, 14])
sw(tabs_b, 'By Theorem 1, $x^2 \\equiv 1 \\pmod{15}$ exactly when $x^2 \\equiv 1$ modulo $3$ and modulo $5$.', all(((x * x) % 15 == 1) == ((x * x) % 3 == 1 and (x * x) % 5 == 1) for x in _R(15)))
sw(tabs_b, 'The solutions $4$ and $11$ are not $\\pm 1$ modulo $15$.', 4 in _ROOTS15 and 11 in _ROOTS15 and {4, 11}.isdisjoint({1, 14}))
sw(tabs_b, '$15$ divides $4^2 - 1 = (4 - 1)(4 + 1)$ but divides neither factor, and $\\gcd(4 - 1, 15) = 3$.</p>', (4 ** 2 - 1) % 15 == 0 and 4 ** 2 - 1 == (4 - 1) * (4 + 1) and (4 - 1) % 15 != 0 and (4 + 1) % 15 != 0 and g(4 - 1, 15) == 3)
sw(tabs_b, '$\\varphi(36)$ is not $\\varphi(6)\\,\\varphi(6) = 4$.', phi(36) == 12 != phi(6) * phi(6) == 4 and g(6, 6) > 1)
sw(tabs_b, '$\\varphi(8) = 8 - 4 = 4$, not $8 - 1 = 7$, and $\\varphi(9) = 9 - 3 = 6$, not $8$.', phi(8) == 8 - 4 == 4 != 8 - 1 == 7 and phi(9) == 9 - 3 == 6 != 8)
sw(tabs_b, 'For $7^{2026}$ the parts are $1$ and $24$.', (mpow(7, 2026, 4), mpow(7, 2026, 25)) == (1, 24))
sw(tabs_b, '<em>Question.</em> Find the remainder of $2^{100}$ on division by $35$.</p>', mpow(2, 100, 35) == 16)
sw(tabs_b, '$35 = 5 \\cdot 7$ with $\\gcd(5, 7) = 1$.</li>', 35 == 5 * 7 and g(5, 7) == 1)
sw(tabs_b, "$2^4 \\equiv 1$ by Fermat's little theorem, and $100 = 25 \\cdot 4$, so $2^{100} \\equiv 1 \\pmod 5$.</li>", mpow(2, 4, 5) == 1 and 100 == 25 * 4 and mpow(2, 100, 5) == 1)
sw(tabs_b, '$2^6 \\equiv 1$, and $100 = 16 \\cdot 6 + 4$, so $2^{100} \\equiv 2^4 = 16 \\equiv 2 \\pmod 7$.</li>', mpow(2, 6, 7) == 1 and 100 == 16 * 6 + 4 and 2 ** 4 == 16 and mpow(2, 100, 7) == 16 % 7 == 2)
sw(tabs_b, 'So $2^{100} \\equiv 16 \\pmod{35}$.', mpow(2, 100, 35) == 16 == crt((1, 5), (2, 7)))
sw(tabs_b, 'Inverse of $13$ modulo $17$:', inv(13, 17) is not None and sols([(7, 13), (4, 17)]) == ([72], 221))
sw(tabs_b, 'A list along the modulus $17$ would have had $13$ entries.', len(clist(4, 17, 13 * 17 - 1)) == 13)
sw(tabs_b, '<h3>Example 3: the building blocks for $5$ and $8$</h3>', g(5, 8) == 1)
sw(tabs_b, 'Find the two building blocks for the moduli $5$ and $8$.', g(5, 8) == 1)
sw(tabs_b, '<span class="gk">Given</span> $m = 5$, $n = 8$, with $\\gcd(5, 8) = 1$ and $mn = 40$.', g(5, 8) == 1 and 5 * 8 == 40)
sw(tabs_b, "$n'$: the inverse of $8$ modulo $5$.", _blocks(5, 8) == (8 * inv(8, 5), 5 * inv(5, 8)) == (16, 25))
sw(tabs_b, "$m'$: the inverse of $5$ modulo $8$.", _blocks(5, 8) == (16, 25))
sw(tabs_b, '<span class="gk">Given</span> $x$: the number of cards, with $50 \\le x \\le 100$.', len([x for x in _R(50, 101) if solves(x, ((3, 7), (7, 10)))]) == 1)
sw(tabs_b, '$x \\equiv 3 \\pmod 7$ and $x \\equiv 7 \\pmod{10}$, with $\\gcd(7, 10) = 1$.</div>', g(7, 10) == 1 and sols([(3, 7), (7, 10)]) == ([17], 70))
sw(tabs_b, '$x \\equiv 1 \\pmod{3}$</td>', crt((1, 3), (3, 4), (4, 5)) == 19)
sw(tabs_b, '$x \\equiv 3 \\pmod{4}$</td>', crt((1, 3), (3, 4), (4, 5)) == 19)
sw(tabs_b, '$x \\equiv 4 \\pmod{5}$</td>', crt((1, 3), (3, 4), (4, 5)) == 19)
sw(tabs_b, 'The building blocks for $3$, $4$, $5$ are $20 \\cdot 2 = 40$, $15 \\cdot 3 = 45$ and $12 \\cdot 3 = 36$, and they can be reused for any other remainders.</p>', [(60 // n) * inv(60 // n, n) for n in (3, 4, 5)] == [20 * 2, 15 * 3, 12 * 3] == [40, 45, 36])
sw(tabs_b, '(a) $x \\equiv 5 \\pmod 6$ and $x \\equiv 2 \\pmod 9$.', sols([(5, 6), (2, 9)]) == ([11], 18))
sw(tabs_b, 'In both parts $a = 5$.</div>', True)
sw(tabs_b, '(b) $b - a = 3 - 5 = -2$, and $3 \\nmid -2$.', 3 - 5 == -2 and g(6, 9) == 3 and (-2) % 3 != 0 and sols([(5, 6), (3, 9)])[0] == [])
sw(tabs_b, '$x \\equiv 5 \\pmod 6$ forces $x \\equiv 2 \\pmod 3$, and $x \\equiv 3 \\pmod 9$ forces $x \\equiv 0 \\pmod 3$.</li>', 5 % 3 == 2 and 3 % 3 == 0 and 6 % 3 == 0 and 9 % 3 == 0)
sw(tabs_b, 'The test compares what the two congruences say about $x$ modulo the shared factor $3$.</p>', g(6, 9) == 3)
sw(tabs_b, 'Compute (a) $\\varphi(1001)$, (b) $\\varphi(2520)$, and (c) $\\varphi(600)$.', (phi(1001), phi(2520), phi(600)) == (720, 576, 160))
sw(tabs_b, 'Find the last two digits of $3^{2026}$ by working modulo $4$ and modulo $25$.</p>', mpow(3, 2026, 100) == 29 and 100 == 4 * 25)
sw(tabs_b, '<span class="gk">Given</span> $a = 3$, the exponent $2026$, and $100 = 4 \\cdot 25$ with $\\gcd(4, 25) = 1$.', 100 == 4 * 25 and g(4, 25) == 1 and mpow(3, 2026, 100) == 29)
sw(tabs_b, '$\\gcd(3, 25) = 1$ and $\\varphi(25) = 20$.', g(3, 25) == 1 and phi(25) == 20)
sw(tabs_b, '<h3>Example 10: a message that shares a factor with the key <span class="beyond-badge">extra depth</span></h3>', g(5, 55) == 5)
sw(tabs_b, '$5 \\equiv 0$, so $5^{23} \\equiv 0 \\pmod 5$.</li>', 5 % 5 == 0 and mpow(5, 23, 5) == 0)
sw(tabs_b, '$\\gcd(5, 11) = 1$, and the exponent reduces modulo $10$:', g(5, 11) == 1 and phi(11) == 10 and 23 % 10 == 3)
sw(tabs_b, "The key works for this message too, and the parts show why: modulo $5$ both sides are $0$, and modulo $11$ Fermat's little theorem applies.", all(mpow(mpow(a, 7, 55), 23, 55) == a for a in _R(55)) and mpow(5, 23, 55) == 15 and mpow(15, 7, 55) == 5 and 15 % 5 == 0)
sw(fc, 'Theorem 1: coprime moduli combine |||', True)
sw(fc, '$cm + dn = 1$.</strong>', _BEZ)
sw(fc, 'A pair such as $(1, 2)$ is impossible: the first remainder makes the number odd and the second makes it even.', not [x for x in _R(12) if _pair(x, 4, 6) == (1, 2)])
sw(fc, '$u$ leaves $1$ modulo $m$ and $0$ modulo $n$.', _T4)
sw(fc, '$v$ leaves $0$ modulo $m$ and $1$ modulo $n$.</strong>', _T4)
sw(fc, 'Modulo $m$ the sum is $a \\cdot 1 + b \\cdot 0 = a$.', _T4)
sw(fc, 'Modulo $n$ it is $a \\cdot 0 + b \\cdot 1 = b$.', _T4)
sw(fc, 'The building blocks for the moduli $7$ and $11$ |||', _U78 == (22, 56))
sw(fc, 'Every two of the moduli have greatest common divisor $1$.</strong>', True)
sw(fc, 'Merge the first two into one congruence modulo $n_1 n_2$, then merge that with the third.</strong>', True)
sw(fc, 'Theorem 5: coprime to each factor, coprime to the product |||', True)
sw(fc, 'Theorem 7: two moduli with a shared factor |||', True)
sw(fc, 'Divide it by the least common multiple: the remainder is a common multiple that is smaller, so it is $0$.', _LCMDIV)
sw(fc, '$\\varphi(15) = \\varphi(3)\\,\\varphi(5) = 2 \\cdot 4 = 8$.', phi(15) == phi(3) * phi(5) == 2 * 4 == 8)
sw(fc, '$\\varphi(72)$ |||', phi(72) == 24)
sw(fc, '$\\varphi(100)$ |||', phi(100) == 40)
sw(fc, 'Why can $\\varphi(600)$ not be found from the split $600 = 20 \\cdot 30$? |||', g(20, 30) > 1 and phi(600) == 160 != phi(20) * phi(30))
sw(fc, 'The product $7 \\cdot 8$ has the parts $1 \\cdot 2 = 2$ modulo $3$ and $2 \\cdot 3 = 6 \\equiv 1$ modulo $5$, and it is $56 \\equiv 11 \\pmod{15}$.', 7 * 8 == 56 and (7 % 3) * (8 % 3) == 1 * 2 == 2 and (7 % 5) * (8 % 5) == 2 * 3 == 6 and 6 % 5 == 1 and 56 % 15 == 11 and _pair(11, 3, 5) == (2, 1))
sw(fc, 'Modulo $4$ the power is $1$.', mpow(7, 2026, 4) == 1)
sw(fc, '$2^{100} \\bmod 35$ |||', mpow(2, 100, 35) == 16)
sw(fc, '$2^{100} \\equiv 1$.', mpow(2, 100, 5) == 1)
sw(fc, 'The pair $x \\equiv 1 \\pmod 5$, $x \\equiv 2 \\pmod 7$ gives $16$.', crt((1, 5), (2, 7)) == 16)
sw(fc, 'The two conditions give $x \\equiv 17 \\pmod{70}$, and $17 + 70 = 87$ is the only member between $50$ and $100$.', sols([(3, 7), (7, 10)]) == ([17], 70) and 17 + 70 == 87 and [x for x in _R(50, 101) if (x - 17) % 70 == 0] == [87])
sw(fc, 'Each remainder is $2$ less than its modulus, so $x \\equiv -2$ for all three.</strong>', all(n - a == 2 for a, n in ((1, 3), (2, 4), (3, 5))) and crt((1, 3), (2, 4), (3, 5)) == 60 - 2)
sw(fc, 'What a square root of $1$ other than $\\pm 1$ gives away |||', len(_ROOTS15) == 4)
sw(CD, '$x \\equiv 2 \\pmod 3$, $x \\equiv 3 \\pmod 5$ has the solutions $8, 23, 38, \\ldots$, the class of $8$ modulo $15$.', sols([(2, 3), (3, 5)]) == ([8], 15) and clist(8, 15, 38) == [8, 23, 38])
sw(CD, 'The remainders $2$ and $3$ are not equal, so $a = b$ is not needed.', 2 != 3)
sw(CD, '"exp": r"The proof uses B&eacute;zout\'s identity $cm + dn = 1$, which needs $\\gcd(m, n) = 1$.', _BEZ)
sw(CD, 'The remainder $a$ may have no inverse at all, for example when $a = 0$.', all(inv(0, n) is None for n in _R(2, 12)))
sw(CD, '"exp": r"$u$ is a multiple of $n$, so it is congruent to $0$ modulo $n$, and $n \\cdot n\' \\equiv 1 \\pmod m$ is what an inverse means.', _T4)
sw(CD, 'For $m = 7$ and $n = 11$:', _U78 == (22, 56))
sw(CD, 'The remainders $0$ and $1$ belong to the other block, $v = 56 = 8 \\cdot 7 = 5 \\cdot 11 + 1$.', _pair(56, 7, 11) == (0, 1) and 56 == 8 * 7 == 5 * 11 + 1)
sw(CD, 'The remainders $1$ and $1$ belong to the sum $u + v = 78 = 1 \\cdot 77 + 1$.', _pair(78, 7, 11) == (1, 1) and 22 + 56 == 78 == 1 * 77 + 1)
sw(CD, 'The remainders $0$ and $0$ belong to the multiples of $77$.",', all(_pair(x, 7, 11) == (0, 0) for x in (0, 77, 154)))
sw(CD, '$4$ and $6$ are different, and $\\gcd(4, 6) = 2$.",', 4 != 6 and g(4, 6) == 2)
sw(CD, '$11$ is odd and $11 = 2 \\cdot 4 + 3$, so it fails the first congruence.', 11 % 2 == 1 and 11 == 2 * 4 + 3 and 11 % 4 != 1)
sw(CD, 'Here $4$ and $9$ are coprime, neither is prime, and $4$ is even, so the last two options ask for too much.', g(4, 9) == 1 and not is_prime(4) and not is_prime(9) and 4 % 2 == 0)
sw(CD, '$\\gcd(x, 15) = 1$ holds when $\\gcd(x, 3) = 1$ and $\\gcd(x, 5) = 1$, and only then.', all((g(x, 15) == 1) == (g(x, 3) == 1 and g(x, 5) == 1) for x in _R(60)))
sw(CD, 'So the units fill the rows $1, 2$ and the columns $1, 2, 3, 4$: that is $2 \\cdot 4 = 8$ cells, and $\\varphi(15) = 8$.', [r for r in _R(3) if g(r, 3) == 1] == [1, 2] and [s for s in _R(5) if g(s, 5) == 1] == [1, 2, 3, 4] and 2 * 4 == 8 == phi(15))
sw(CD, 'The row of $0$ and the column of $0$ hold the multiples of $3$ and the multiples of $5$, which are the numbers that are not units.', all((x % 3 == 0 or x % 5 == 0) == (g(x, 15) != 1) for x in _R(15)))
sw(CD, 'And $3$ is not in the cell of $0$, yet it is not a unit.",', _pair(3, 3, 5) != (0, 0) and g(3, 15) != 1)
sw(CD, 'The first member that leaves $3$ on division by $4$ is $11 = 2 \\cdot 4 + 3$.', 11 == 2 * 4 + 3 and [x for x in clist(2, 9, 35) if x % 4 == 3][0] == 11)
sw(CD, 'The inverse of $9$ modulo $13$ is $3$, since $9 \\cdot 3 = 27 = 2 \\cdot 13 + 1$.', inv(9, 13) == 3 and 9 * 3 == 27 == 2 * 13 + 1)
sw(CD, 'The number $2$ satisfies the first two congruences and not the third.', solves(2, ((2, 3), (2, 5))) and not solves(2, ((3, 7),)))
sw(CD, 'For the moduli $6$ and $4$ the GCD is $2$.', g(6, 4) == 2)
sw(CD, 'With the remainders $1$ and $2$ the difference is $1$, which $2$ does not divide: there is no solution.', 2 - 1 == 1 and 1 % g(6, 4) != 0 and sols([(1, 6), (2, 4)])[0] == [])
sw(CD, 'The number $308 = 385 \\cdot \\frac{4}{5}$ removes only the multiples of $5$.",', 308 * 5 == 385 * 4 and 385 == 5 * 7 * 11 and phi(385) == 240 != 308)
sw(CD, 'The number $56 = 7 \\cdot 8$ treats $8$ and $9$ as primes.', 56 == 7 * 8 == (8 - 1) * (9 - 1) and 72 == 8 * 9 and not is_prime(8) and not is_prime(9))
sw(CD, 'The number $8$ comes from the split $72 = 6 \\cdot 12$:', 72 == 6 * 12 and phi(6) * phi(12) == 8 and g(6, 12) > 1 and phi(72) == 24)
sw(CD, '$3^4 \\equiv 1$ and $50 = 12 \\cdot 4 + 2$, so $3^{50} \\equiv 3^2 = 9 \\equiv 4$.', mpow(3, 4, 5) == 1 and 50 == 12 * 4 + 2 and 3 ** 2 == 9 and mpow(3, 50, 5) == 9 % 5 == 4)
sw(CD, '$3^6 \\equiv 1$ and $50 = 8 \\cdot 6 + 2$, so $3^{50} \\equiv 9 \\equiv 2$.', mpow(3, 6, 7) == 1 and 50 == 8 * 6 + 2 and mpow(3, 50, 7) == 9 % 7 == 2)
sw(CD, 'The number from $0$ to $34$ with $x \\equiv 4 \\pmod 5$ and $x \\equiv 2 \\pmod 7$ is $9$.', sols([(4, 5), (2, 7)]) == ([9], 35) and 34 == 35 - 1 and mpow(3, 50, 35) == 9)
sw(CD, '$50 = 1 \\cdot 35 + 15$, and $3^{15} \\equiv 27 \\pmod{35}$.', 50 == 1 * 35 + 15 and mpow(3, 15, 35) == 27 != mpow(3, 50, 35))
sw(CD, '"exp": r"Solve $x \\equiv 2 \\pmod 5$, $x \\equiv 6 \\pmod{11}$: the class of $6$ modulo $11$ starts $6, 17$, and $17 = 3 \\cdot 5 + 2$.', clist(6, 11, 17) == [6, 17] and 17 == 3 * 5 + 2 and crt((2, 5), (6, 11)) == 17)
sw(CD, 'So $r = 0$.", r"', _LCMDIV)
sw(CD, 'Put $r = 0$ into the division."],', _LCMDIV)
#SW#

# ───────── 10c. labels: numbering that has to run in order ─────────
study = re.findall(r"switchTab\('t(\d)', this\)\">(\d) ", body_top)
A(study == [(str(i), str(i)) for i in range(1, 6)], 'the five study tab buttons are numbered 1 to 5 in order: %s' % study)
secs = re.findall(r'id="tab-t(\d)" class="tab-content">\s*<div class="section-header"><div class="section-number">(\d)</div>', tabs_a + tabs_b)
A(secs == [(str(i), str(i)) for i in range(1, 6)], 'each study tab shows its own number in its heading: %s' % secs)
heads_ = re.findall(r'id="tab-t(\d)" class="tab-content">\s*<div class="section-header"><div class="section-number">\d</div><h2>([^<]*)</h2>', tabs_a + tabs_b)
btns_ = re.findall(r"switchTab\('t(\d)', this\)\">\d ([^<]*)<", body_top)
A(heads_ == btns_ and len(heads_) == 5, 'each study tab has the title of its button: %s / %s' % (heads_, btns_))
chips = [int(v) for v in re.findall(r'class="rm-chip[^"]*"><b>(\d+)</b>', body_top)]
A(chips == list(range(1, 11)), 'the roadmap chips are numbered 1 to 10 in order: %s' % chips)
def runs_ok(nums, starts=(0, 1)):
    """Numbers that restart at 0 or 1 and then go up by one."""
    prev = None
    for v in nums:
        if not (v in starts or (prev is not None and v == prev + 1)):
            return False
        prev = v
    return True
for name, s_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b)):
    steps = [int(v) for v in re.findall(r'<div class="step-num">(\d+)</div>', s_)]
    A(len(steps) > 10 and runs_ok(steps, starts=(0,)), '%s: the numbered proof steps run 0, 1, 2, 3 ... without a gap: %s' % (name, steps))
    for blk in re.findall(r'<div class="solution-body">.*?(?=<button class="solution-toggle"|<h3>Example|$)', s_, flags=re.S):
        bold = [int(v) for v in re.findall(r'<strong>(\d)\. ', blk)]
        A(runs_ok(bold, starts=(1,)), '%s: the bold numbered steps of a solution run 1, 2, 3: %s' % (name, bold))
    for blk in re.findall(r'<ol[^>]*>.*?</ol>', s_, flags=re.S):
        A('<strong>1. ' not in blk, '%s: a numbered list does not number its items by hand as well' % name)
    # "By steps 1 and 2", "step 3 of Theorem 4": a proof never points at a step it does not have
    for blk in re.findall(r'<div class="proof">.*?<p class="qed">', s_, flags=re.S):
        top = max(int(v) for v in re.findall(r'<div class="step-num">(\d+)</div>', blk))
        for mm in re.finditer(r'[Ss]teps? (\d)(?: and (\d))?(?! of Theorem)', re.sub(r'<div class="step-num">\d+</div>', ' ', blk)):
            A(all(int(v) <= top for v in mm.groups() if v), '%s: a proof with steps 0 to %d refers to "%s"' % (name, top, mm.group(0)))
# each preset button is labelled with the numbers it sets
_pre = re.findall(r'onclick="rgSet\((\d+), (\d+)\)">(\d+) and (\d+)<', tabs_a)
A(len(_pre) == 6 == len(re.findall(r'onclick="rgSet\(', tabs_a)) and all(p_[:2] == p_[2:] for p_ in _pre), 'each preset of the grid widget is labelled with the two moduli it sets: %s' % _pre)
A(sum(1 for p_ in _pre if g(int(p_[0]), int(p_[1])) == 1) == 3 and sum(1 for p_ in _pre if g(int(p_[0]), int(p_[1])) > 1) == 3, 'the grid widget has three presets with coprime moduli and three with a shared factor')
_pre = re.findall(r'onclick="svSet\((\d+), (\d+), (\d+), (\d+)\)">(\d+) mod (\d+), (\d+) mod (\d+)<', tabs_a)
A(len(_pre) == 6 == len(re.findall(r'onclick="svSet\(', tabs_a)) and all(p_[:4] == p_[4:] for p_ in _pre), 'each preset of the solver widget is labelled with the pair of congruences it sets: %s' % _pre)
A([g(int(p_[1]), int(p_[3])) > 1 for p_ in _pre] == [False] * 4 + [True] * 2, 'the last two presets of the solver widget, and only those, have moduli that share a factor (the text under the widget says so)')
_pre = re.findall(r'onclick="chSet\((\d+), (\d+), (\d+), (\d+), (\d+), (\d+)\)">(\d+) mod (\d+), (\d+) mod (\d+), (\d+) mod (\d+)<', tabs_b)
A(len(_pre) == 5 == len(re.findall(r'onclick="chSet\(', tabs_b)) and all(p_[:6] == p_[6:] for p_ in _pre), 'each preset of the three-congruence widget is labelled with the congruences it sets: %s' % _pre)
A([pairwise([int(v) for v in p_[1:6:2]]) for p_ in _pre] == [True] * 3 + [False] * 2, 'the last two presets of the three-congruence widget, and only those, have moduli that are not pairwise coprime')
_pre = re.findall(r'onclick="ugSet\((\d+), (\d+)\)">(\d+) and (\d+)<', tabs_b)
A(len(_pre) == 6 == len(re.findall(r'onclick="ugSet\(', tabs_b)) and all(p_[:2] == p_[2:] for p_ in _pre), 'each preset of the units widget is labelled with the two moduli it sets: %s' % _pre)
for wid, lo, hi in (('rg-m', 2, 9), ('rg-n', 2, 9), ('sv-m', 2, 999), ('sv-n', 2, 999), ('sv-a', 0, 9999), ('sv-b', 0, 9999)):
    A(re.search(r'id="%s" min="%d" max="%d" value="(\d+)"' % (wid, lo, hi), tabs_a) is not None, 'tab 1 and 2 widgets: the input %s has the limits %d and %d' % (wid, lo, hi))
# the value a widget starts with is the value app.js falls back to
for src_, wid, call in ((tabs_a, 'rg-m', "clampInt(byId('rg-m').value, 2, 9, %s)"), (tabs_a, 'rg-n', "clampInt(byId('rg-n').value, 2, 9, %s)"), (tabs_a, 'sv-a', "clampInt(byId('sv-a').value, 0, 9999, %s)"),
                        (tabs_a, 'sv-m', "clampInt(byId('sv-m').value, 2, 999, %s)"), (tabs_a, 'sv-b', "clampInt(byId('sv-b').value, 0, 9999, %s)"), (tabs_a, 'sv-n', "clampInt(byId('sv-n').value, 2, 999, %s)"),
                        (tabs_b, 'ug-m', "clampInt(byId('ug-m').value, 2, 9, %s)"), (tabs_b, 'ug-n', "clampInt(byId('ug-n').value, 2, 9, %s)")):
    mm = re.search(r'id="%s" min="\d+" max="\d+" value="(\d+)"' % wid, src_)
    A(mm is not None and call % mm.group(1) in appjs, 'the input %s starts with the value that app.js uses when the field is empty' % wid)
_start = [re.search(r'id="ch-%s%d" min="\d+" max="\d+" value="(\d+)"' % (k, i), tabs_b).group(1) for k in 'an' for i in (1, 2, 3)]
A('var da = [%s], dn = [%s];' % (', '.join(_start[:3]), ', '.join(_start[3:])) in appjs or 'da = [%s], dn = [%s]' % (', '.join(_start[:3]), ', '.join(_start[3:])) in appjs,
  'the three-congruence widget starts with the values that app.js uses when a field is empty: %s' % _start)
A('id="dr-score">Correct: 0 / %d<' % len(C.DRILL) in practice, 'the drill score pill shows the number of drill items')
A(practice.count('id="qp-score" style="background:#8B5E3C;">Correct: 0 of 0</span>') == 1, 'the quick practice score pill starts at 0 of 0')
for qid, name in (('qa', 'Quiz A &middot; Overview'), ('qb', 'Quiz B &middot; Apply It')):
    A('<h2>%s (%d questions)</h2>' % (name, len(C.QUIZ[qid])) in practice and 'id="score-%s">Score: 0 / %d<' % (qid, len(C.QUIZ[qid])) in practice, '%s: the heading and the score pill show the number of questions' % qid)
A("</a>: Number Theory 8, The Chinese Remainder Theorem." in practice, 'the footer names Number Theory 8')
A('0 of %d mastered' % len(C.CHECKLIST) in practice and len(C.CHECKLIST) == 12, 'the checklist pill shows the number of items')
A(len(fcards) == 60 and all(c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards) and all(sum(1 for c in fcards if c.startswith(t + ' |||')) == 12 for t in C.FC_TOPICS), 'sixty flashcards, twelve for each of the five topic codes')
A(all(len(c.split(' ||| ')) == 3 for c in fcards), 'every flashcard has a code, a front and a back')
A('Ten examples' in tabs_b and 'Five proofs' in practice and 'Twenty prompts' in practice, 'the counts in the tab introductions')

# ───────── 10d. numbered references name the right thing ─────────
# "Theorem 4", "Sheet 9" and "tab 2" are labels: the scanner cannot tell whether the number is the right one. Each
# reference below is listed with the thing it has to point at (each line was read on 2026-12-17). The titles are read
# from the page, so a renumbered theorem, tab or sheet turns every stale reference into a failure, and a reference
# that is not listed fails too.
THM_TITLE = {int(n_): t.strip() for n_, t in re.findall(r'fc-title">Theorem (\d): ([^<]*)<', tabs_a + tabs_b)}
TAB_TITLE = {int(n_): t for n_, t in re.findall(r"switchTab\('t\d', this\)\">(\d) ([^<]*)<", body_top)}
SER_TITLE = {int(n_): _html.unescape(t) for n_, t in re.findall(r'class="rm-chip[^"]*"><b>(\d+)</b>([^<]*)<', body_top)}
REF_NAME = {
    'T': (THM_TITLE, {'combine': 'coprime moduli combine', 'crt2': 'the Chinese remainder theorem for two moduli', 'subst': 'solving by substitution', 'formula': 'the formula with two inverses',
                      'copprod': 'coprime to each factor means coprime to the product', 'crtk': 'the Chinese remainder theorem for several moduli', 'shared': 'two moduli with a shared factor',
                      'phimult': '$\\varphi(mn) = \\varphi(m)\\,\\varphi(n)$ for coprime $m$ and $n$', 'phiprod': 'the product formula for $\\varphi(n)$'}),
    'B': (TAB_TITLE, {'two': 'Two Remainders at Once', 'solve': 'Solving a Pair of Congruences', 'more': 'More Moduli and Shared Factors', 'units': 'Units, the Totient and Uses', 'w': 'Worked Examples'}),
    'S': (SER_TITLE, {'mod': 'Modular Arithmetic', 'gcd': 'GCD and Euclid', 'bez': 'Bézout', 'primes': 'Primes', 'inv': 'Inverses, Prime Moduli', 'phi': "Euler's Totient",
                      'fermat': 'Fermat and Euler', 'crt': 'Chinese Remainder Theorem', 'rsa': 'RSA', 'prob': 'Side branch: Probability in Cryptography'}),
}
# titles in Sheets 1 to 7 that this sheet points at, as read in those sheets on 2026-12-17 (rechecked below when their sources sit beside this folder).
# Sheet 1 prints its Theorem 3 without a title; its statement is on the list of quoted words below.
EXT_TITLE = {'1.T2': 'the division algorithm', '1.T3': '', '1.T6': 'arithmetic with congruences', '2.T3': "Euclid's step", '3.T2': "B&eacute;zout's identity",
             '4.T1': 'a prime divisor exists', '4.T5': 'a prime that divides a product divides a factor',
             '5.T1': 'an inverse exists exactly when $\\gcd(a, n) = 1$', '5.T3': 'cancellation', '5.T4': 'one solution when $\\gcd(a, n) = 1$', '5.T5': '$g$ solutions or none',
             '5.T8': 'modulo a prime, $x^2 \\equiv 1$ only for $x \\equiv \\pm 1$', '6.T3': '$\\varphi(p^k) = p^k - p^{k - 1}$',
             '7.T1': 'the rearrangement', '7.T5': 'reduce the exponent modulo $\\varphi(n)$', '7.T6': '$a^k \\equiv 1$ exactly when the order divides $k$'}
REFS = r'''
body_top.html | S5:inv S7:fermat | <p class="cs-intro">Sheets 5 to 7 worked with one modulus at a time. This sheet looks
body_top.html | S6:phi | rule $\varphi(mn) = \varphi(m)\,\varphi(n)$ that Sheet 6 left open. <span class="beyond-badge">extra depth</span>
body_top.html | S1:mod | congruent to $a$ modulo $m$</td><td>$m$ divides $x - a$ (Sheet 1). Example: $38 \equiv 3 \pmod 7$, because $38 -
body_top.html | E1.T2 S1:mod | is divided by $m$, a number from $0$ to $m - 1$ (Sheet 1, Theorem 2). Example: $38 \bmod 7 = 3$, because $38 = 5 \cdot
body_top.html | S2:gcd | only positive common divisor of $m$ and $n$ is $1$ (Sheet 2). Example: $\gcd(7, 11) = 1$, and $\gcd(4, 6) =
body_top.html | S5:inv | $n$</td><td>The class with $m \cdot m^{-1} \equiv 1 \pmod n$ (Sheet 5). It exists exactly when $\gcd(m, n) = 1$. Example:
body_top.html | S2:gcd | integer that is a multiple of both $m$ and $n$ (Sheet 2). Example: $\operatorname{lcm}(4, 6) = 12$.</td></tr>
body_top.html | S6:phi | numbers from $1$ to $n$ that are coprime to $n$ (Sheet 6). Example: $\varphi(15) = 8$.</td></tr>
body_top.html | E1.T2 E1.T3 E1.T6 E3.T2 E4.T5 E5.T1 E5.T4 E5.T5 E6.T3 B4:units S1:mod S3:bez S4:primes S5:inv S6:phi S7:fermat | class="note-sm" style="margin:8px 0 0;"><strong>Used from Sheet 1:</strong> the division algorithm (Theorem 2), "congruent means same remainder" (Theorem 3) and arithmetic with congruences (Theorem 6). <strong>Used from Sheet 3:</strong> B&eacute;zout's identity (Theorem 2): if $\gcd(m, n) = 1$, there are integers $c$ and $d$ with $cm + dn = 1$. <strong>Used from Sheet 4:</strong> a prime that divides a product divides one of the factors (Theorem 5). <strong>Used from Sheet 5:</strong> inverses (Theorem 1) and the solution of $ax \equiv b \pmod n$ (Theorems 4 and 5). <strong>Used from Sheet 6:</strong> $\varphi(p^e) = p^e - p^{e - 1}$ (Theorem 3). <strong>Used from Sheet 7:</strong> Fermat's little theorem and Euler's theorem, for the powers in tab 4.</p>
body_top.html | B1:two | and the Chinese remainder theorem for two moduli. (tab 1)</li>
body_top.html | B2:solve | substitution, and a formula built from two inverses. (tab 2)</li>
body_top.html | B3:more | moduli, and the test for moduli that share a factor. (tab 3)</li>
body_top.html | B4:units S6:phi | product formula for $\varphi(n)$ for every $n$. Sheet 6 used both without proof. (tab 4)</li>
body_top.html | T1:combine S9:rsa | <li>Sheet 9: RSA. The key is built from two primes $p$ and $q$, and this sheet's Theorem 1 is what shows that decryption returns every message,
body_top.html | S9:rsa S2:gcd | <li>Sheet 9 also returns to the gap that Sheet 2 pointed out: a GCD is cheap to compute, and no fast
body_top.html | S10:prob | <li>Sheet 10: a side branch on probability in cryptography.</li>
body_top.html | S6:phi | crossed with the unit columns. This is the rule that Sheet 6 used and did not prove.</p>
tabs_a.html | T2:crt2 T1:combine | moduli the answer is the Chinese remainder theorem (Theorem 2). Its proof rests on one fact about coprime divisors (Theorem 1). Start with the grid.</p>
tabs_a.html | B3:more | <a href="#" onclick="goTab('t3'); return false;">Tab 3</a> returns to moduli that share a factor. Until
tabs_a.html | T1:combine | modulo $3$ and modulo $5$, and they differ by $15$. Theorem 1 says this is the only way it can happen when the
tabs_a.html | S1:mod | plan.</strong> By the definition of congruence (Sheet 1), the claim is about the difference $D = x - y$:
tabs_a.html | E3.T2 S3:bez | there are integers $c$ and $d$ with $cm + dn = 1$ (Sheet 3, Theorem 2).</p></div></div>
tabs_a.html | S3:bez S7:fermat | style="margin-bottom:0;"><strong>Seen before.</strong> Sheet 3 proved the "divisors" form of this fact as its Example 10. Sheet 7 used a special case for the primes $3$, $11$ and
tabs_a.html | T1:combine | <p>Theorem 1 says that two different numbers from $0$ to $mn
tabs_a.html | E1.T3 T1:combine S1:mod | with the same pair. Same remainder means congruent (Sheet 1, Theorem 3), so $x \equiv y \pmod m$ and $x \equiv y \pmod n$. By Theorem 1, $x \equiv y \pmod{mn}$. Both numbers lie from $0$
tabs_a.html | T1:combine | congruent to $a$ modulo $m$ and to $b$ modulo $n$. By Theorem 1 that happens exactly when $x \equiv x_0 \pmod{mn}$.</p></div></div>
tabs_a.html | B2:solve | <a href="#" onclick="goTab('t2'); return false;">Tab 2</a> gives two ways to compute it.</div>
tabs_a.html | E7.T1 S7:fermat | style="margin-bottom:0;"><strong>The same counting as in Sheet 7.</strong> Step 3 uses the idea from Sheet 7, Theorem 1: a list of $mn$ different members of a set with
tabs_a.html | T1:combine | together exactly when $x \equiv a \pmod{mn}$, by Theorem 1 with $y = a$. Example: $x \equiv 2 \pmod 3$ and
tabs_a.html | T2:crt2 | <p>Theorem 2 promises exactly one solution modulo $mn$, and a
tabs_a.html | T3:subst T4:formula S5:inv | for moduli of any size. Both use the inverse from Sheet 5: substitution needs one inverse (Theorem 3), and the formula needs two (Theorem 4). Try the solver first.</p>
tabs_a.html | B3:more | moduli that share a factor, which is the subject of tab 3. The page takes $m$ and $n$ from $2$ to $999$, and
tabs_a.html | S5:inv | congruence $mt \equiv b - a \pmod n$ of the kind Sheet 5 solved.</p>
tabs_a.html | S5:inv | second congruence, and solve the result for $t$ with Sheet 5.</p></div></div>
tabs_a.html | S1:mod | \equiv a \pmod m$ means that $m$ divides $x - a$ (Sheet 1). That is the same as $x = a + mt$ for an integer
tabs_a.html | E1.T6 S1:mod | \equiv b - a \pmod n$, and adding $a$ leads back (Sheet 1, Theorem 6).</p></div></div>
tabs_a.html | E5.T4 S5:inv | holds exactly when $t \equiv m^{-1}(b - a) \pmod n$ (Sheet 5, Theorem 4).</p></div></div>
tabs_a.html | T2:crt2 T3:subst | <p class="note-sm"><strong>A second proof of Theorem 2.</strong> Theorem 3 builds a solution, so it proves again that one exists,
tabs_a.html | S5:inv | modulo $11$ with the extended Euclidean algorithm (Sheet 5). Divide: $11 = 1 \cdot 7 + 4$, then $7 = 1 \cdot
tabs_a.html | T2:crt2 | that $x_0 = au + bv$ satisfies both congruences. Theorem 2 then says that the solutions are the class of $x_0$
tabs_a.html | E1.T6 S1:mod | numbers can replace each other in sums and products (Sheet 1, Theorem 6), so $x_0 = au + bv \equiv a \cdot 1 + b \cdot 0
tabs_a.html | T2:crt2 | class="step-body"><p><strong>Conclude.</strong> So $x_0$ is a solution. By Theorem 2 the solutions are exactly the integers $x \equiv
tabs_a.html | T1:combine | and modulo $n$, so $u + v \equiv 1 \pmod{mn}$ by Theorem 1. Here $22 + 56 = 78 = 1 \cdot 77 + 1$.</div>
tabs_a.html | B1:two | <tr><td>List (tab 1)</td><td>The numbers in one class, each tested in
tabs_a.html | T3:subst | <tr><td>Substitute (Theorem 3)</td><td>One inverse, then $t$, then $x = a + mt$.</td><td>One
tabs_a.html | T4:formula | <tr><td>Formula (Theorem 4)</td><td>Two inverses, then $x \equiv a\,n\,n' +
tabs_b.html | B1:two | <p>Tabs 1 and 2 handled two coprime moduli. Two questions
tabs_b.html | T6:crtk T7:shared T5:copprod | left. What happens with three or more congruences (Theorem 6)? And what happens when the moduli share a factor, as $4$ and $6$ do (Theorem 7)? The step from two moduli to more needs one fact about coprime numbers (Theorem 5). Start with three congruences.</p>
tabs_b.html | B1:two | <li>Merge the first two. Tab 1 found that $x \equiv 2 \pmod 3$ and $x \equiv 3
tabs_b.html | T5:copprod | $128$ and $233$. Step 2 needed $\gcd(15, 7) = 1$. Theorem 5 explains why that always holds for pairwise coprime
tabs_b.html | S5:inv | does not need $\gcd(m, n) = 1$. In the language of Sheet 5: $x$ is a unit modulo $mn$ exactly when it is a
tabs_b.html | E4.T1 S4:primes | &gt; 1$, then this GCD has a prime divisor $p$ (Sheet 4, Theorem 1), and $p$ divides both $x$ and $k$. In the other
tabs_b.html | E4.T5 S4:primes | $n$.</strong> If $p \mid mn$, then $p \mid m$ or $p \mid n$ (Sheet 4, Theorem 5). And if $p \mid m$ or $p \mid n$, then $p \mid
tabs_b.html | B4:units | <a href="#" onclick="goTab('t4'); return false;">tab 4</a> it shows which numbers are units modulo $mn$.</p>
tabs_b.html | T2:crt2 | class="step-body"><p><strong>The plan.</strong> Two congruences are Theorem 2. For one more congruence, replace the first $k$
tabs_b.html | T2:crt2 T5:copprod | by the single congruence they amount to, and use Theorem 2 once more. Theorem 5 supplies the coprime moduli that Theorem 2 needs.</p></div></div>
tabs_b.html | T2:crt2 | <p>$P(2)$ is Theorem 2.</p></div>
tabs_b.html | T5:copprod | $n_{k + 1}$ is coprime to $n_1$ and to $n_2$, so by Theorem 5 it is coprime to $n_1 n_2$. It is also coprime to $n_3$, so by Theorem 5 again it is coprime to $n_1 n_2 n_3$. Going on in
tabs_b.html | T2:crt2 | <p><strong>Use Theorem 2.</strong> The whole system is now the pair $x \equiv
tabs_b.html | T2:crt2 | + 1} \pmod{n_{k + 1}}$, with coprime moduli. By Theorem 2 it has exactly one solution from $0$ to $M n_{k
tabs_b.html | T2:crt2 | coprime to $3$ and to $5$, so it is coprime to $15$. Theorem 2 then gives one class modulo $15 \cdot 7 = 105$.</div>
tabs_b.html | E5.T1 T5:copprod S5:inv | class="fc-vars"><strong>Why it works.</strong> By Theorem 5, $N_i$ is coprime to $n_i$, so the inverse $y_i$ exists (Sheet 5, Theorem 1) and $N_i y_i \equiv 1 \pmod{n_i}$. Every other
tabs_b.html | T6:crtk T4:formula | congruent to $a_i$. So the sum is a solution, and by Theorem 6 the solutions are its class modulo $N$. For two moduli this is Theorem 4.</p>
tabs_b.html | T7:shared B1:two | <p>Tab 1 showed that for $4$ and $6$ only half of the pairs of remainders occur. Theorem 7 says which pairs occur for any two moduli, and how
tabs_b.html | T2:crt2 | $b - a = 1$, and no solution. For $g = 1$ this is Theorem 2: $1$ divides every number, and $L = mn$.</p>
tabs_b.html | T3:subst S5:inv | class="step-body"><p><strong>The plan.</strong> Substitute $x = a + mt$ as in Theorem 3. Sheet 5 says exactly when the congruence for $t$ can be
tabs_b.html | E5.T5 S5:inv | solution $t$ exactly when $\gcd(m, n)$ divides $b - a$ (Sheet 5, Theorem 5).</p></div></div>
tabs_b.html | E1.T2 S1:mod | $n$. Divide: $w = qL + r$ with $0 \le r &lt; L$ (Sheet 1, Theorem 2). Both $m$ and $n$ divide $w$ and $L$, so they divide
tabs_b.html | E5.T5 S5:inv | <li>Divide the congruence, modulus included, by $g = 2$ (Sheet 5, Theorem 5): $2t \equiv 1 \pmod 3$.</li>
tabs_b.html | T1:combine | <p>By Theorem 1 with $y = 3$, the congruence $x \equiv 3 \pmod 6$
tabs_b.html | T2:crt2 | and $x \equiv 0 \pmod 3$ with coprime moduli, and Theorem 2 gives $x \equiv 9 \pmod{12}$.</p>
tabs_b.html | T6:crtk | the moduli have no factor common to all.</strong> Theorem 6 needs every two moduli to be coprime. The moduli
tabs_b.html | T8:phimult T9:phiprod S6:phi | rule $\varphi(mn) = \varphi(m)\,\varphi(n)$ that Sheet 6 used (Theorem 8) and the product formula for every $n$ (Theorem 9). It computes large powers one part at a time. And
tabs_b.html | B1:two | style="margin:10px 0 0;">The grid is the one from tab 1: row $x \bmod m$, column $x \bmod n$. For coprime
tabs_b.html | T8:phimult | units modulo $5$. That is $2 \cdot 4 = 8$ cells. Theorem 8 says this always happens for coprime moduli.</p>
tabs_b.html | S6:phi | coprime to $k$. For $k \ge 2$ this is the count from Sheet 6, because neither $0$ nor $k$ is coprime to $k$.</div>
tabs_b.html | S6:phi S8:crt | $\varphi(36) = \varphi(4)\,\varphi(9) = 2 \cdot 6 = 12$. Sheet 6 stated this rule and marked it "not proved yet: Sheet 8".</p>
tabs_b.html | T2:crt2 | class="step-body"><p><strong>The plan.</strong> By Theorem 2 the numbers from $0$ to $mn - 1$ match the pairs
tabs_b.html | T2:crt2 | remainders of exactly one $x$ from $0$ to $mn - 1$ (Theorem 2).</p></div></div>
tabs_b.html | T5:copprod | class="step-body"><p><strong>Split the condition.</strong> By Theorem 5, $\gcd(x, mn) = 1$ exactly when $\gcd(x, m) = 1$
tabs_b.html | E2.T3 S2:gcd | $q$, Euclid's step gives $\gcd(x, m) = \gcd(m, r)$ (Sheet 2, Theorem 3). In the same way $\gcd(x, n) = \gcd(n, s)$. So
tabs_b.html | S6:phi | <p>Sheet 6 proved the formula for $\varphi(n)$ when $n$ has
tabs_b.html | T8:phimult | prime factors, and checked it by counting for more. Theorem 8 finishes the job.</p>
tabs_b.html | S4:primes | primes $p_1, \ldots, p_r$ and exponents $e_i \ge 1$ (Sheet 4). $\prod_{p \mid n}$: a product with one factor
tabs_b.html | T8:phimult S6:phi | class="step-body"><p><strong>The plan.</strong> One prime factor is Sheet 6. To add a prime power, note that it is coprime to the rest and use Theorem 8. The second line of the formula is the first line
tabs_b.html | E6.T3 S6:phi | <p>$P(1)$ says $\varphi(p^e) = p^e - p^{e - 1}$. That is Sheet 6, Theorem 3.</p></div>
tabs_b.html | T8:phimult | <p><strong>Use Theorem 8.</strong> $\varphi(n) = \varphi(M)\,\varphi(p^e)$.
tabs_b.html | E6.T3 S6:phi | the $r$ factors $p_i^{e_i} - p_i^{e_i - 1}$, and Sheet 6, Theorem 3 gives $\varphi(p^e) = p^e - p^{e - 1}$. Their product
tabs_b.html | E1.T6 T2:crt2 S1:mod | multiply or raise the parts, and reduce. The reason is Sheet 1, Theorem 6, used once modulo $m$ and once modulo $n$. By Theorem 2 the parts of the result determine the result modulo
tabs_b.html | S7:fermat | \cdot 25$. In each part the exponent is reduced with Sheet 7.</div>
tabs_b.html | E7.T5 S7:fermat | Euler's theorem gives $7^{2026} \equiv 7^6 \pmod{25}$ (Sheet 7, Theorem 5).</li>
tabs_b.html | S7:fermat | style="margin-bottom:0;">$7^{2026} \equiv 49 \pmod{100}$, the value that Sheet 7 found in its Example 4 by another route. Here every
tabs_b.html | S9:rsa | of the key <span class="beyond-badge">preview of Sheet 9</span></h3>
tabs_b.html | S5:inv S7:fermat | class="givens"><span class="gk">Key</span> The toy key of Sheets 5 to 7: $n = 55 = 5 \cdot 11$, $e = 7$, $d = 23$. $m$:
tabs_b.html | S7:fermat | <p>Sheet 7 decrypted by computing $c^{23}$ modulo $55$ with
tabs_b.html | S9:rsa | the key, which only the owner of the key knows. Sheet 9 builds the whole system.</p></div>
tabs_b.html | S7:fermat | $\operatorname{ord}_k(a)$: the order of $a$ modulo $k$ (Sheet 7).</div>
tabs_b.html | E7.T6 T1:combine S7:fermat | <p>By Theorem 1, $a^k \equiv 1 \pmod{mn}$ exactly when $a^k \equiv 1 \pmod m$ and $a^k \equiv 1 \pmod n$. By Sheet 7, Theorem 6, that happens exactly when $k$ is a multiple of
tabs_b.html | S7:fermat | no unit has order $\varphi(15) = 8$. That is why Sheet 7 found no primitive root modulo $15$. For example
tabs_b.html | E5.T8 T1:combine S5:inv | \equiv 1$ only for $x \equiv 1$ and $x \equiv -1$ (Sheet 5, Theorem 8). By Theorem 1, $x^2 \equiv 1 \pmod{15}$ exactly when $x^2 \equiv
tabs_b.html | T2:crt2 | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 2</span>
tabs_b.html | T2:crt2 | <li>By Theorem 2 there is exactly one solution from $0$ to $27$.</li>
tabs_b.html | T2:crt2 | four remainders in step 3 are all different, as Theorem 2 says they must be.</p></div>
tabs_b.html | T3:subst | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 3</span>
tabs_b.html | T4:formula | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 4</span>
tabs_b.html | T2:crt2 T3:subst | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorems 2 and 3</span>
tabs_b.html | E5.T3 S5:inv | <li>$\gcd(3, 7) = 1$, so the $3$ can be cancelled (Sheet 5, Theorem 3): $t \equiv 1 \pmod 7$.</li>
tabs_b.html | T6:crtk x2 | <span class="step-label" style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 6</span>
tabs_b.html | T3:subst | \equiv 157 \pmod{180}$. Each merge was one use of Theorem 3, with the product of the merged moduli as the new
tabs_b.html | T6:crtk x2 | <span class="step-label" style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 6</span>
tabs_b.html | T7:shared | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 7</span>
tabs_b.html | E5.T5 S5:inv | <li>Divide the congruence, modulus included, by $3$ (Sheet 5, Theorem 5): $2t \equiv 2 \pmod 3$, so $t \equiv 1 \pmod 3$.</li>
tabs_b.html | T8:phimult T9:phiprod | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorems 8 and 9</span>
tabs_b.html | T8:phimult | the split $600 = 20 \cdot 30$ cannot be used with Theorem 8.</p>
tabs_b.html | T8:phimult | $600 = 20 \cdot 30$ has $\gcd(20, 30) = 10$, so Theorem 8 does not apply. Indeed $\varphi(20)\,\varphi(30)
tabs_b.html | T2:crt2 S7:fermat | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 2 with Sheet 7</span>
tabs_b.html | S7:fermat | style="margin-bottom:0;">The last two digits of $3^{2026}$ are $29$. Sheet 7 reached the same value from the order of $3$ modulo
tabs_b.html | T2:crt2 S9:rsa | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 2, preview of Sheet 9</span>
tabs_b.html | S7:fermat | that is coprime to $55$, and $\gcd(15, 55) = 5$. So Sheet 7's explanation, which reduces the exponent $7 \cdot
tabs_b.html | S9:rsa | and modulo $11$ Fermat's little theorem applies. Sheet 9 turns this into a proof for every message.</p></div>
practice.html | S9:rsa | <p><strong>Sheet 9: RSA.</strong> Everything is now in place. An RSA
practice.html | T8:phimult S7:fermat | modulo $\varphi(n) = (p - 1)(q - 1)$, a count that Theorem 8 of this sheet justifies. Encryption and decryption are each one fast power (Sheet 7). And the proof that decryption returns every message,
practice.html | T1:combine | and modulo $q$ and combines the two results with Theorem 1 of this sheet.</p>
practice.html | S9:rsa S2:gcd | <p style="margin-bottom:0;">Sheet 9 also returns to the question that Sheet 2 raised: computing a GCD is fast, and no fast method
practice.html | S10:prob | number is known. The safety of RSA rests on that gap. Sheet 10 is a side branch on probability in cryptography.</p>
fc_data.txt | T1:combine | two ||| Theorem 1, said with divisors ||| <strong>If two coprime numbers
fc_data.txt | T1:combine | two ||| The tool behind the proof of Theorem 1 ||| <strong>B&eacute;zout's identity: $cm + dn =
fc_data.txt | T1:combine | two ||| Why does Theorem 1 need $\gcd(m, n) = 1$? ||| <strong>Without it the
fc_data.txt | T2:crt2 | ||| The Chinese remainder theorem for two moduli (Theorem 2) ||| <strong>If $\gcd(m, n) = 1$, the pair $x \equiv
fc_data.txt | T2:crt2 | two ||| The idea of the counting proof of Theorem 2 ||| <strong>There are $mn$ numbers and $mn$ pairs
fc_data.txt | T3:subst | sol ||| Solving by substitution (Theorem 3): the steps ||| <strong>Write $x = a + mt$, put
fc_data.txt | T4:formula | sol ||| The formula with two inverses (Theorem 4) ||| <strong>$x \equiv au + bv \pmod{mn}$.</strong>
fc_data.txt | T6:crtk | The Chinese remainder theorem for several moduli (Theorem 6) ||| <strong>If $n_1, \ldots, n_k$ are pairwise
fc_data.txt | E4.T5 S4:primes | reason: a prime that divides $mn$ divides $m$ or $n$ (Sheet 4, Theorem 5).
fc_data.txt | T6:crtk T2:crt2 T5:copprod | sys ||| Why can the inductive step of Theorem 6 use Theorem 2? ||| <strong>The new modulus $n_{k + 1}$ is coprime to the product $M$ of the first $k$ moduli (Theorem 5).</strong> So $x \equiv c \pmod M$ and $x \equiv
fc_data.txt | T8:phimult | phi ||| Theorem 8 ||| <strong>If $\gcd(m, n) = 1$, then $\varphi(mn)
fc_data.txt | T8:phimult | phi ||| The idea of the proof of Theorem 8 ||| <strong>Count pairs.</strong> The numbers coprime
fc_data.txt | T9:phiprod | phi ||| The product formula for $\varphi(n)$ (Theorem 9) ||| <strong>Multiply one factor $p^e - p^{e - 1}$
fc_data.txt | T8:phimult | 20 \cdot 30$? ||| <strong>$\gcd(20, 30) = 10$, so Theorem 8 does not apply.</strong> $\varphi(20)\,\varphi(30)
fc_data.txt | E5.T8 S5:inv | modulus has only the two square roots $1$ and $-1$ (Sheet 5, Theorem 8).
fc_data.txt | T1:combine T8:phimult S9:rsa | use ||| What Sheet 9 takes from this sheet ||| <strong>Theorem 1 and Theorem 8.</strong> Theorem 8 justifies $\varphi(pq) = (p - 1)(q - 1)$. Theorem 1 combines a result modulo $p$ with a result modulo
fc_data.txt | T2:crt2 T4:formula T8:phimult T7:shared | use ||| The first check before Theorem 2, Theorem 4 or Theorem 8 ||| <strong>$\gcd(m, n) = 1$.</strong> For two moduli that share a factor use Theorem 7: test $g \mid (b - a)$, and work modulo the least
content_data.py | T2:crt2 | "exp": r"Theorem 2: for coprime moduli every pair of remainders is
content_data.py | T1:combine | {"q": r"Theorem 1 says: if $x \equiv y \pmod m$ and $x \equiv y \pmod
content_data.py | T2:crt2 | of the Chinese remainder theorem for two moduli (Theorem 2) is a counting proof. Which two facts does it combine?",
content_data.py | T1:combine | "exp": r"Theorem 1 shows that two different numbers from $0$ to $mn
content_data.py | E5.T1 S5:inv | $n$. That inverse exists because $\gcd(m, n) = 1$ (Sheet 5, Theorem 1). Example: $x \equiv 3 \pmod 7$, $x \equiv 5 \pmod{11}$
content_data.py | T4:formula | {"q": r"In Theorem 4 the first building block is $u = n \cdot n'$, where
content_data.py | T7:shared | "exp": r"Theorem 7: the test is $g \mid (b - a)$. The pair $x \equiv
content_data.py | T7:shared | "exp": r"Theorem 7: the solutions are one class modulo $\operatorname{lcm}(4,
content_data.py | T8:phimult | "exp": r"Theorem 8 needs coprime $m$ and $n$, and nothing more. Example:
content_data.py | T5:copprod | "exp": r"Theorem 5: $\gcd(x, 15) = 1$ holds when $\gcd(x, 3) = 1$ and
content_data.py | T4:formula | "exp": r"Theorem 4: $x \equiv 4u + 2v = 88 + 112 = 200 = 2 \cdot 77
content_data.py | T7:shared | "exp": r"Use the test of Theorem 7: $\gcd(m, n)$ has to divide $b - a$. For the moduli
content_data.py | T7:shared | $6$ starts $5, 11$, and $11 = 2 \cdot 4 + 3$. By Theorem 7 the solutions are one class modulo $\operatorname{lcm}(4,
content_data.py | T8:phimult | $\varphi(6)\,\varphi(12) = 2 \cdot 4 = 8$, but $\gcd(6, 12) = 6$, so Theorem 8 does not apply to that split. The number $36 = 72
content_data.py | T1:combine | "sol": r"Theorem 1 needs coprime moduli, and $\gcd(4, 6) = 2$. A counterexample:
content_data.py | T1:combine | "sol": r"$\gcd(4, 9) = 1$, so this is Theorem 1 with $m = 4$ and $n = 9$."},
content_data.py | T7:shared | r"$\gcd(6, 9) = 3$, and $3$ divides $5 - 2 = 3$, so Theorem 7 gives a solution. One solution is $14 = 2 \cdot
content_data.py | T1:combine | D$, then $mn \mid D$. (This is the main step of Theorem 1, with $D = x - y$.)",
content_data.py | E3.T2 S3:bez | with $cm + dn = 1$.", r"B&eacute;zout's identity (Sheet 3, Theorem 2), since $\gcd(m, n) = 1$."],
content_data.py | E1.T3 S1:mod | y \pmod n$.", r"Same remainder means congruent (Sheet 1, Theorem 3)."],
content_data.py | T1:combine | [r"So $x \equiv y \pmod{mn}$.", r"Theorem 1, since $\gcd(m, n) = 1$."],
content_data.py | E1.T6 S1:mod | - a \pmod n$.", r"Subtract $a$ from both sides (Sheet 1, Theorem 6)."],
content_data.py | E5.T1 S5:inv | [r"$m$ has an inverse $m^{-1}$ modulo $n$.", r"Sheet 5, Theorem 1, since $\gcd(m, n) = 1$."],
content_data.py | E5.T4 S5:inv | r"Multiplying by a unit gives an equivalent congruence (Sheet 5, Theorem 4)."],
content_data.py | T7:shared | then $L \mid w$. (This is step 2 in the proof of Theorem 7.)",
content_data.py | E1.T2 S1:mod | with $0 \le r &lt; L$.", r"The division algorithm (Sheet 1, Theorem 2)."],
content_data.py | T2:crt2 | s)$, and each pair belongs to exactly one $x$.", r"Theorem 2, since $\gcd(m, n) = 1$."],
content_data.py | T5:copprod | m) = 1$ and $\gcd(x, n) = 1$, and only then.", r"Theorem 5."],
content_data.py | E2.T3 S2:gcd | m) = \gcd(m, r)$ and $\gcd(x, n) = \gcd(n, s)$ (Sheet 2, Theorem 3)."],
content_data.py | T2:crt2 | number for each pair.", r"Restrict the matching of Theorem 2 to these numbers and these pairs."],
content_data.py | T1:combine | ["t1", r"State and prove Theorem 1: for coprime moduli, congruent modulo $m$ and modulo
app.js | T2:crt2 | holds exactly one number from 0 to ' + (mn - 1) + ' (Theorem 2). The cell in row ' + r + ' and column ' + s + '
app.js | T7:shared B3:more | diff + ', which is not a multiple of ' + g + ' (Theorem 7, tab 3).';
app.js | T7:shared B3:more | the class of ' + x + ' modulo ' + L + '</span> (Theorem 7, tab 3).';
app.js | T7:shared B3:more | nw('gcd(' + M + ', ' + N + ') = ' + fmt(g)) + '. By Theorem 7 (tab 3) a solution exists exactly when ' + fmt(g) + ' divides
app.js | T7:shared B3:more | class="no">No integer satisfies both congruences</span> (Theorem 7, tab 3). Modulo ' + fmt(g) + ' the first congruence says
app.js | T2:crt2 | class modulo ' + nw(M + ' · ' + N + ' = ' + mn) + ' (Theorem 2). <span class="ok">' + fmt(o.x) + ' is the solution
app.js | T7:shared | share the factor ' + fmt(g) + ', and the test of Theorem 7 passes. <span class="ok">The solutions are one class
app.js | T6:crtk | · ' + n[1] + ' · ' + n[2] + ' = ' + fmt(N)) + ' (Theorem 6). Add the terms: ' + nw(fmt(R[0][5])) + ' ' + nw('+
app.js | T6:crtk T7:shared | + p[1] + ') = ' + p[2]); })) + '. The formula of Theorem 6 does not apply, so the table merges two congruences at a time with Theorem 7. ';
app.js | T8:phimult | '</span>' + (f <= 24 ? ': ' + U.join(', ') : '') + ' (Theorem 8).';
app.js | T8:phimult | + nw('gcd(' + m + ', ' + n + ') = ' + g) + ', so Theorem 8 does not apply. Only ' + L + ' of the ' + mn + '
'''
REF_SRC = {'body_top.html': body_top, 'tabs_a.html': tabs_a, 'tabs_b.html': tabs_b, 'practice.html': practice, 'fc_data.txt': fc, 'content_data.py': cdata,
           'app.js': re.sub(r'/\*.*?\*/', ' ', appjs, flags=re.S)}
REF_WORD = {'T': r'Theorems? (?:\d+ (?:and|to) )?', 'B': r'[Tt]abs? ', 'S': r'Sheets? (?:\d+ (?:and|to) )?'}
for kind, (titles, names) in REF_NAME.items():
    A(sorted(titles.values()) == sorted(names.values()), 'the %s titles on the page are the ones the reference list was written for: %s' % ({'T': 'theorem', 'B': 'tab', 'S': 'series'}[kind], sorted(titles.items())))
ref_left = {name: nosvg(s_) for name, s_ in REF_SRC.items()}
ref_lines = [ln.split(' | ', 2) for ln in REFS.strip().split('\n')]
for name, tags, snip in ref_lines:
    tags = tags.split()
    times = ([int(t_[1:]) for t_ in tags if re.fullmatch(r'x\d', t_)] or [1])[0]
    A(REF_SRC[name].count(snip) == times, '%s: this reference is on the page %d time(s) as written: %s' % (name, times, snip))
    for t_ in tags:
        if re.fullmatch(r'x\d', t_):
            continue
        if t_.startswith('E'):                           # another sheet's theorem or tab
            sh, kind, num = t_[1], t_[3], t_[4:]
            A(t_[1:] in EXT_TITLE and re.search(r'Sheet %s\b' % sh, snip) and re.search(REF_WORD[kind] + num + r'\b', snip), '%s: "%s" points at Sheet %s, %s %s' % (name, snip, sh, kind, num))
            continue
        kind, num, key = t_[0], int(t_[1:].split(':')[0]), t_.split(':')[1]
        titles, names = REF_NAME[kind]
        A(re.search(REF_WORD[kind] + r'%d\b' % num, snip) and titles.get(num) == names[key], '%s: "%s" should point at "%s", and number %d is "%s"' % (name, snip, names[key], num, titles.get(num)))
    ref_left[name] = ref_left[name].replace(snip, ' ')
for name, rest in ref_left.items():
    rest = re.sub(r'fc-title">Theorem \d:|proof-head">Proof of Theorem \d|\|\|\| Theorem \d:|"ref": "tab \d"|# Sheet 8 data', ' ', rest)     # headings, flashcard titles and quiz tags have their own checks
    stray = re.findall(r'.{0,40}(?:Theorems? \d|\bSheets? \d|\b[Tt]abs? \d).{0,20}', rest)
    A(not stray, '%s: a numbered reference that is not on the reference list: %s' % (name, stray[:3]))
# a proof sits under the theorem it proves, and every theorem has a flashcard that names it
for name, s_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b)):
    heads = re.findall(r'fc-title">Theorem (\d):|proof-head">Proof of Theorem (\d)', s_)
    last, under = None, []
    for th, pr in heads:
        if th:
            last = th
        else:
            under.append(pr == last)
    A(under and all(under), '%s: each "Proof of Theorem N" follows the statement of Theorem N' % name)
A(sorted(int(n_) for n_ in set(re.findall(r'(?<!Sheet \d, )Theorem (\d)\b', fc))) == list(range(1, 10)), 'each of the nine theorems is named on at least one flashcard')
FC_THM = {1: 'Theorem 1, said with divisors', 2: 'The Chinese remainder theorem for two moduli (Theorem 2)', 3: 'Solving by substitution (Theorem 3): the steps', 4: 'The formula with two inverses (Theorem 4)',
          6: 'The Chinese remainder theorem for several moduli (Theorem 6)', 8: 'Theorem 8', 9: 'The product formula for $\\varphi(n)$ (Theorem 9)'}
A(all(('||| %s |||' % t) in fc for t in FC_THM.values()), 'the theorem flashcards carry the numbers of their theorems')
# other sheets' facts quoted without a theorem number: the words are in that sheet (checked when its source sits beside this folder)
EXT_WORDS = {'1': ['$a \\equiv b \\pmod n$ exactly when $a \\bmod n = b \\bmod n$'],
             '3': ['Example 10: two coprime divisors'],
             '5': ['Toy sizes: $p = 5$, $q = 11$, $(p - 1)(q - 1) = 40$, $e = 7$, and $d = 7^{-1} \\equiv 23 \\pmod{40}$'],
             '6': ['not proved yet: Sheet 8', 'This sheet uses that rule and does not prove it.'],
             '7': ['Example 4: the last two digits of a power', 'The last two digits of $7^{2026}$ are $49$.', '$3^{2026}$ ends in the digits $29$.',
                   'Composite moduli may or may not have one: $10$ does, and $8$, $12$ and $15$ do not.', 'A unit whose order is all of $\\varphi(n)$ is called a primitive root modulo $n$.',
                   'So the three different primes $3$, $11$ and $17$ all divide $a^{560} - 1$, and then their product $561$ divides it',
                   'Toy key: $n = 55$, $\\varphi(55) = 40$, $e = 7$, $d = 23$']}
for sh_, words_ in EXT_WORDS.items():
    folder_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sheet-%s-src' % sh_)
    if os.path.isdir(folder_):
        other_ = re.sub(r'<[^>]+>', '', ''.join(open(os.path.join(folder_, f_), encoding='utf-8').read() for f_ in ('body_top.html', 'tabs_a.html', 'tabs_b.html')))
        for w_ in words_:
            A(w_ in other_, 'Sheet %s still says "%s", which this sheet relies on' % (sh_, w_))
ptitles = [p_['title'] for p_ in C.PROOFS]
A([t[:9] for t in ptitles] == ['Proof %d: ' % i for i in range(1, 6)], 'the proof builder numbers its proofs 1 to 5: %s' % ptitles)
A(all(q_['ref'] in ('tab 1', 'tab 2', 'tab 3', 'tab 4', 'tab 5') for qz in C.QUIZ.values() for q_ in qz), 'each quiz question names a study tab to review')
# the same titles in the sheets this one points back to, when their sources are here
for key, title in EXT_TITLE.items():
    sh, kind, num = key[0], key[2], key[3:]
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sheet-%s-src' % sh)
    if os.path.isdir(folder):
        other = ''.join(open(os.path.join(folder, f_), encoding='utf-8').read() for f_ in ('body_top.html', 'tabs_a.html', 'tabs_b.html'))
        pat = ('fc-title">Theorem %s: %s <' % (num, title) if title else 'fc-title">Theorem %s <' % num) if kind == 'T' else "switchTab('t%s', this)\">%s %s<" % (num, num, title)
        A(pat in other, 'Sheet %s still has %s %s titled "%s"' % (sh, {'T': 'Theorem', 'B': 'tab'}[kind], num, title))


# ───────── 10f. dated facts and sources, as read for this build (2026-12-17); each is on the educator review list ─────────
said(body_top, 'This example comes from a Chinese text written between the 3rd and 5th centuries, and it gave the theorem its name.')
said(tabs_b, 'It appears in the <em>Sunzi Suanjing</em>, a Chinese text written between the 3rd and 5th centuries. In 1247 Qin Jiushao published a general method for such systems.')
said(tabs_b, 'Many RSA programs decrypt this way. The shortcut needs the primes of the key, which only the owner of the key knows.')

# ───────── 11. cross-references ─────────
SHEET_THEOREMS = {1: 6, 2: 6, 3: 7, 4: 9, 5: 9, 6: 9, 7: 9}   # how many theorems Sheets 1 to 7 have
allsrc = [('body_top.html', body_top), ('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b), ('practice.html', practice), ('fc_data.txt', fc), ('content_data.py', cdata)]
for name, s_ in allsrc:
    for mm in re.finditer(r"goTab\('t(\d)'\)[^>]*>([^<]*)<", s_):
        A(('ab ' + mm.group(1)) in mm.group(2) or not re.search(r'ab \d', mm.group(2)), '%s: a link to tab %s is labelled "%s"' % (name, mm.group(1), mm.group(2)))
    plain_ = re.sub(r'<[^>]+>', ' ', nosvg(s_))
    for mm in re.finditer(r'\b[Tt]abs? (\d+)', plain_):
        A(1 <= int(mm.group(1)) <= 5, '%s: reference to tab %s' % (name, mm.group(1)))
    for mm in re.finditer(r'\bSheets? (\d+)', plain_):
        A(1 <= int(mm.group(1)) <= 10, '%s: reference to Sheet %s' % (name, mm.group(1)))
    for mm in re.finditer(r'(?:Sheet (\d)(?:,| \()\s*)?Theorems? (\d+)', plain_):
        top = SHEET_THEOREMS.get(int(mm.group(1)), 0) if mm.group(1) else 9      # a sheet without a count fails the line below
        A(1 <= int(mm.group(2)) <= top, '%s: reference to %s' % (name, mm.group(0)))
    for mm in re.finditer(r'\bExamples? (\d+)', plain_):
        A(1 <= int(mm.group(1)) <= 10, '%s: reference to Example %s' % (name, mm.group(1)))
    for mm in re.finditer(r'\bProof (\d+)', plain_):
        A(1 <= int(mm.group(1)) <= 5, '%s: reference to Proof %s' % (name, mm.group(1)))
thm = [int(n_) for n_ in re.findall(r'fc-title">Theorem (\d):', tabs_a + tabs_b)]
A(thm == list(range(1, 10)), 'Theorems 1 to 9 each have one heading, in order: %s' % thm)
exs = [int(n_) for n_ in re.findall(r'<h3>Example (\d+):', tabs_b)]
A(exs == list(range(1, 11)), 'Examples 1 to 10 each have one heading, in order: %s' % exs)
A('SHEET 8 OF 10' in body_top and body_top.count('class="rm-chip') == 10 and body_top.count('rm-chip here') == 1 and '<span class="rm-chip here"><b>8</b>' in body_top, 'the header says Sheet 8 of 10 and the roadmap has ten chips, with chip 8 marked')
A('<strong>Sheet 9: RSA.</strong>' in practice, 'the next sheet is named in "What comes next"')
# the label above each worked example names the theorem its solution uses
EX_LABEL = {1: 'Theorem 2', 2: 'Theorem 3', 3: 'Theorem 4', 4: 'Theorems 2 and 3', 5: 'Theorem 6', 6: 'Theorem 6', 7: 'Theorem 7', 8: 'Theorems 8 and 9', 9: 'Theorem 2 with Sheet 7', 10: 'Theorem 2, preview of Sheet 9'}
# the method each label promises is the one its solution uses: the words that show it
EX_USES = {1: ['By Theorem 2 there is exactly one solution from $0$ to $27$.'],
           2: ['From the first congruence, $x = 7 + 13t$. Put it into the second'],
           3: ["so $n' = 2$ and $u = 8 \\cdot 2 = 16$", "so $m' = 5$ and $v = 5 \\cdot 5 = 25$"],
           4: ['From the second congruence, $x = 7 + 10t$. Put it into the first', 'The theorem gives a class, and the range picks one member of it.'],
           5: ['The moduli $4$, $5$, $9$ are pairwise coprime', 'Each merge was one use of Theorem 3'],
           6: ['The moduli $3$, $4$, $5$ are pairwise coprime', '$N_i = 60 / n_i$, and $y_i$ is the inverse of $N_i$ modulo $n_i$.'],
           7: ['$g = \\gcd(6, 9) = 3$ and $L = \\operatorname{lcm}(6, 9) = 18$', 'There is no solution.'],
           8: ['$\\varphi(1001) = (7 - 1)(11 - 1)(13 - 1) = 6 \\cdot 10 \\cdot 12 = 720$', 'so Theorem 8 does not apply'],
           9: ['Combine $x \\equiv 1 \\pmod 4$ and $x \\equiv 4 \\pmod{25}$', 'Sheet 7 reached the same value from the order of $3$ modulo $100$.'],
           10: ['Combine $x \\equiv 0 \\pmod 5$ and $x \\equiv 4 \\pmod{11}$', 'Sheet 9 turns this into a proof for every message.']}
for blk in re.split(r'(?=<h3>Example \d+:)', tabs_b)[1:]:
    n_ = int(re.match(r'<h3>Example (\d+):', blk).group(1)); lab = re.search(r'<span class="step-label"[^>]*>([^<]*)</span>', blk).group(1)
    body_ = blk[blk.index('solution-body'):]
    A(lab == EX_LABEL.get(n_), 'Example %d is labelled "%s"' % (n_, lab))
    A(n_ in EX_USES and all(w_ in ' '.join(re.sub(r'<[^>]+>', ' ', body_).split()) for w_ in EX_USES[n_]), 'Example %d: its solution uses what its label "%s" names: %s' % (n_, lab, EX_USES.get(n_)))
# a status pill next to each theorem: "proved below" sits right above its proof; the two stated facts are marked as not proved
for name, s_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b)):
    for blk in re.split(r'(?=<div class="fc-title">Theorem \d:)', s_)[1:]:
        n_ = int(re.match(r'<div class="fc-title">Theorem (\d):', blk).group(1))
        pill = re.search(r'status-pill \w+">([^<]*)<', blk[:400])
        nxt = re.search(r'proof-head">Proof of Theorem (\d)', blk)
        A(pill and pill.group(1) == 'proved below' and nxt and int(nxt.group(1)) == n_, '%s: Theorem %d is marked "proved below" and its proof is the next proof on the page' % (name, n_))
A((tabs_a + tabs_b).count('status-pill ') == 9 and body_top.count('status-pill proved">proved<') == 1 and body_top.count('status-pill later">not proved yet<') == 1, 'nine theorems, nine "proved below" pills, and the two pills of the roadmap legend')
# ───────── the two inductions write out their hypothesis and their goal in full ─────────
# After "Assume P(k) is true" the proof says "That is, assume:" and repeats the statement, and it does the same for the
# goal, so that a reader can match both against the end of the step. Every sheet of the series uses this wording.
_indb = open(os.path.join(HERE, 'tabs_b.html'), encoding='utf-8').read()
def _ind_check(name, start, stop, seq):
    a = _indb.find(start)
    b = _indb.find(stop, a) if a >= 0 else -1
    part, pos, at = _indb[a:b] if a >= 0 and b >= 0 else '', [], 0
    for t in seq:
        at = part.find(t, at); pos.append(at)
        if at < 0: break
        at += len(t)
    check(bool(part) and len(pos) == len(seq) and all(q >= 0 for q in pos),
          '%s: the hypothesis and the goal are written out in full, in order: %s' % (name, pos))
_T6 = ('<em>"For every list of %(k)s pairwise coprime moduli $n_1, \\ldots, n_%(i)s$ and every list of %(k)s remainders $a_1, \\ldots, a_%(i)s$, '
       'the system $x \\equiv a_1 \\pmod{n_1}$, $\\ldots$, $x \\equiv a_%(i)s \\pmod{n_%(i)s}$ has exactly one solution from $0$ to $%(M)s - 1$, '
       'where $%(M)s = n_1 n_2 \\cdots n_%(i)s$. The integers that solve the system are exactly the members of the class of that solution modulo $%(M)s$."</em>')
_ind_check('induction for Theorem 6', 'Proof of Theorem 6, by induction on $k$', 'End of proof', [
    'Assume $P(k)$ is true for some integer $k \\ge 2$. That is, assume:', _T6 % {'k': '$k$', 'i': 'k', 'M': 'M'},
    'This is the inductive hypothesis. The goal is to show $P(k + 1)$, that is:', _T6 % {'k': '$k + 1$', 'i': '{k + 1}', 'M': 'M n_{k + 1}'},
    'By the inductive hypothesis, an integer $x$ satisfies the first $k$ congruences exactly when $x \\equiv c \\pmod M$.',
    'exactly one solution from $0$ to $M n_{k + 1} - 1$, and its solutions are one class modulo $M n_{k + 1} = n_1 n_2 \\cdots n_{k + 1}$. '
    'That is the statement of $P(k + 1)$, so $P(k + 1)$ is true.'])
_PR = '\\left(p_1^{e_1} - p_1^{e_1 - 1}\\right) \\cdots \\left(p_r^{e_r} - p_r^{e_r - 1}\\right)'
# In the proof the product is written on two lines, so that it fits a phone: one factor a line, the dots opening the second.
_PB = '\\left(p_1^{e_1} - p_1^{e_1 - 1}\\right) \\\\ &amp; \\cdots \\left(p_r^{e_r} - p_r^{e_r - 1}\\right)'
_ind_check('induction for Theorem 9', 'Proof of Theorem 9, by induction on the number of prime factors', 'End of proof', [
    'Assume $P(r)$ is true for some integer $r \\ge 1$. That is, assume that for every number $M = p_1^{e_1} \\cdots p_r^{e_r}$ with exactly $r$ different prime factors:',
    '$$\\begin{aligned} \\varphi(M) = {} &amp; %s. \\end{aligned}$$' % _PB,
    'This is the inductive hypothesis. A number with $r + 1$ different prime factors can be written $n = M \\cdot p^e$',
    'The goal is to show $P(r + 1)$, that is, for every such $n$:',
    '$$\\begin{aligned} \\varphi(n) = {} &amp; %s \\\\ &amp; \\cdot \\left(p^e - p^{e - 1}\\right). \\end{aligned}$$' % _PB,
    'Their product is the right side of the goal. That is the statement of $P(r + 1)$, so $P(r + 1)$ is true.'])
# The boxed first line of Theorem 9, the hypothesis and the goal hold the same product: once on one line, twice on two.
check(_indb.count(_PR) == 1 and _indb.count(_PB) == 2,
      'Theorem 9: the product of the r factors is printed in the theorem, in the hypothesis and in the goal (%d on one line, %d on two)' % (_indb.count(_PR), _indb.count(_PB)))

# ───────── the proof kit: layout done while the page is assembled ─────────
# assemble.py hands every static part to the shell's proof kit, which stacks each Key, turns each citation of a theorem
# into a link that shows the statement, and stacks long chains of equalities (see the notes at the top of proofkit.py).
# The sources checked above keep their plain form. This block runs the same layout on them and checks the result:
# every citation finds its theorem, every link has a target, no Key with a "name: meaning" part is left on one line,
# and the numbers below are the ones that were read through when they were pinned. When a number changes, read the
# new layout (python3 <shell>/proofkit.py --report <this folder>), look at the page, and then update KIT_COUNTS.
# NT_SHELL names the shell folder when the sources are checked away from it (the planted-error tests do that).
SHELL = os.environ.get('NT_SHELL') or next(p for p in (os.path.join(HERE, '..', d) for d in ('shell', 'build', '_build')) if os.path.isfile(os.path.join(p, 'head.html')))
sys.path.insert(1, SHELL)
import proofkit
KIT_COUNTS = {'keys': 26,
              'key rows': 68,
              'key notes': 5,
              'keys left as sentences': 3,
              'links': 60,
              'links to other sheets': 31,
              'citations left as text': 30,
              'statements stored': 16,
              'chains stacked': 13}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=8)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))

# ───────── 12. reviewed numbers: nothing with a number in it changes without a new reading ─────────
# Sections 1 to 11 test what can be computed. What is left (a general statement such as n >= 2, a number in running
# text, a quiz distractor) was read by a person. This section records, unit by unit, a fingerprint of every statement
# and every plain-text number, in reviewed_numbers.txt. If a unit's fingerprint changes, the check fails and names the
# unit: reread it, then run "python3 -B verify.py --pin" to record the new state. NT8_NO_PINS=1 skips this section
# (the planted-error tests use that to measure what sections 1 to 11 catch on their own).
def unit_tokens(text):
    text = nosvg(text)
    toks = [s_ for seg in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S) for s_ in statements(seg[0] or seg[1]) if re.search(r'\d', s_)]
    masked = re.sub(r'&#?\w+;', ' ', re.sub(r'\$\$.*?\$\$|\$[^$\n]*\$', ' ', re.sub(r'<[^>]*>', ' ', text), flags=re.S))
    return toks + ['T' + m.group(0) for m in re.finditer(r'(?<![\w.])\d[\d,]*\d|(?<![\w.])\d', masked)]
pin_units = {}
def pin(label, text):
    pin_units.setdefault(label, []).extend(unit_tokens(text))
for src in (body_top, tabs_a, tabs_b, practice):
    for u in re.split(UNIT_SPLIT, nosvg(src)):
        pin(unit_label(src, u), u)
for ci, c in enumerate(fcards):
    pin('flashcard %d' % (ci + 1), c)
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        pin('%s q%d' % (qid, i + 1), ' '.join([q['q']] + q['opts'] + [q['exp'], q['ref']]))
for i, d in enumerate(C.DRILL):
    pin('drill %d' % (i + 1), d['q'] + ' ' + d['sol'] + ' ' + ' '.join(d.get('labels', [])))
for p_ in C.PROOFS:
    pin('proof builder: ' + p_['title'], p_['claim'] + ' ' + ' '.join(s_[0] + ' ' + s_[1] for s_ in p_['steps']))
pin('drill hints', ' '.join('%s: %s' % kv for kv in sorted(C.DRILL_HINT.items())))
pin('checklist', ' '.join(' '.join(x for x in c if isinstance(x, str)) for c in C.CHECKLIST))
now = {label: hashlib.sha1('\n'.join(toks).encode('utf-8')).hexdigest()[:12] for label, toks in pin_units.items() if toks}
PIN_FILE = os.path.join(HERE, 'reviewed_numbers.txt')
if '--pin' in sys.argv:
    with open(PIN_FILE, 'w', encoding='utf-8') as f:
        f.write(''.join('%s\t%s\n' % (h, label) for label, h in now.items()))
    print('recorded %d units in reviewed_numbers.txt' % len(now))
elif not os.environ.get('NT8_NO_PINS'):
    old = {}
    if os.path.isfile(PIN_FILE):
        for line in rd('reviewed_numbers.txt').splitlines():
            h, label = line.split('\t', 1)
            old[label] = h
    A(bool(old), 'reviewed_numbers.txt is missing (run verify.py --pin after reading the sheet)')
    for label, h in now.items():
        if old and label not in old:
            A(False, 'a unit with numbers is new or its heading changed since the last review: ' + label)
        elif old and old[label] != h:
            A(False, 'the numbers in this unit changed since the last review (reread it, then run verify.py --pin): ' + label)
    for label in old:
        A(label in now, 'a reviewed unit is gone or its heading changed: ' + label)

# ───────── report ─────────
if '--leftover' in sys.argv:
    seen = set()
    for where, stmt in leftover:
        if (where.split(' ')[0], stmt) not in seen:
            seen.add((where.split(' ')[0], stmt)); print('LEFT  %-16s $%s$' % (where, stmt))
print('%d checks, %d statements evaluated by the scanner, %d statements with numbers left to other checks' % (checks, scanned, len(leftover)))
print('lists: %d %s; claim sentences: %d; division lines: %d; tables: %d' % (lists_seen, list_kinds, claims, all_lines, tables_rebuilt))
if fails:
    print('FAILED: %d' % len(fails))
    for f_ in fails:
        print('  -', f_)
    sys.exit(1)
print('all checks passed')
