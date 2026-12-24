#!/usr/bin/env python3
"""Check the mathematics in Number Theory 10: Probability in Cryptography.

0. The generated parts (body_top.html, tabs_a.html, tabs_b.html) match what build_parts.py makes from the templates.
1. Structured data: every drill answer is recomputed from its numbers (a probability by counting the outcomes one by
   one, a fingerprint by following the toy hash letter by letter, a generator by stepping it); proof-builder orders
   are exactly the orders the dependency tables below allow.
2. Scanner: every statement inside $...$ anywhere in the sheet is read. Each side of a chain that is purely numeric is
   evaluated, and the numeric sides must agree: 10 \\cdot 9 \\cdot 8 \\cdot 7 = 5040, \\frac{40}{55} = \\frac{8}{11}
   \\approx 0.7273, \\binom{10}{2} = 45, 1 - e^{-0.7723} \\approx 0.5380, 2^{128} \\approx 3.4 \\times 10^{38},
   T(\\text{NO}) = 51, 12^{50} \\equiv 100 \\pmod{101}. "\\approx" means: within half a unit of the last digit printed.
   A congruence with no \\pmod takes its modulus from the nearest "modulo $n$" in the same unit of text. A purely
   numeric statement the scanner cannot read is reported.
3. Division lines X = q \\cdot n + r: the remainder is smaller than the divisor.
4. Tables: every table is rebuilt cell by cell (toy hash steps, square and multiply, the birthday tables, the bounds,
   the square-root rule, hash sizes, strings of bits, both generators, and the tables written by hand).
5. Theorems 1 to 9 by brute force on small cases; quiz keys; cheat-sheet figure labels; the limits and fixed words of
   the widgets in app.js; sentences tied to computed values; label numbering; numbered references; fingerprints of
   every unit.
Usage: python3 -B verify.py            (exit code 1 on any failure)
       python3 -B verify.py --leftover  (also list the statements with numbers that no check evaluates)
       python3 -B verify.py --pin       (record the fingerprints after a full reading)
Set NT10_SKIP_SYNC=1 to skip step 0 (used by the planted-error tests, which change the generated parts on purpose).
NT10_FAST=1 skips the brute-force theorem checks, NT10_NO_PINS=1 skips the fingerprints."""
import hashlib, html as _html, itertools, math, os, re, sys
from decimal import Decimal as _D, getcontext as _gc
_gc().prec = 60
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

# ───────── number helpers (written separately from nt7.py and from the page's JavaScript; brute force wherever it is cheap) ─────────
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
def xrows(a, b):
    """The rows (k, q_k, r_k, x_k, y_k) of the extended Euclidean table for a and b, down to the row with remainder 0;
    every row has a * x_k + b * y_k = r_k. Written from the definition, apart from nt9.py."""
    rows = [(0, None, a, 1, 0), (1, None, b, 0, 1)]
    k = 1
    while rows[-1][2] != 0:
        r0, r1 = rows[-2][2], rows[-1][2]
        q = r0 // r1
        rows[-1] = (rows[-1][0], q, r1, rows[-1][3], rows[-1][4])
        k += 1
        rows.append((k, None, r0 - q * r1, rows[-2][3] - q * rows[-1][3], rows[-2][4] - q * rows[-1][4]))
    return rows
def bez(a, b):
    """(g, x, y) with a * x + b * y = g, from the row of the table whose remainder is the GCD."""
    r = xrows(a, b)[-2]
    return r[2], r[3], r[4]
def elines(a, b):
    """The lines (a, q, b, r) of Euclid's algorithm on a and b, down to the line with remainder 0."""
    out = []
    while b:
        out.append((a, a // b, b, a % b)); a, b = b, a % b
    return out
def priv(e, f):
    """The private exponent: the d from 1 to f - 1 with e * d = 1 modulo f, by trying every d; None when there is none."""
    for d in range(1, f):
        if (e * d - 1) % f == 0:
            return d
    return None
def twop(n):
    """(p, q) with p < q when n is a product of two different primes, else None."""
    P = pfs(n)
    return (P[0], P[1]) if len(P) == 2 and P[0] * P[1] == n else None
def keyf(n):
    """phi(n) for an RSA modulus n = pq, computed as (p - 1)(q - 1); None when n is not a product of two different primes."""
    t = twop(n)
    return (t[0] - 1) * (t[1] - 1) if t else None
def fixedm(n, e):
    """The messages from 0 to n - 1 that are their own ciphertext."""
    return [m for m in range(n) if mpow(m, e, n) == m]
A(all(mpow(a, e, n) == pow(a, e, n) for a in (2, 3, 7, 10, 123) for e in (0, 1, 13, 90, 5001, 1000000) for n in (1, 7, 55, 100, 9999)), 'self-test: the two ways of computing a power agree with each other')
A(binstr(13) == '1101' and bsum(23) == [16, 4, 2, 1] and sqm_cost(13) == 5 and order(3, 7) == 6 and order(2, 10) is None and proots(7) == [3, 5], 'self-test: binary forms, orders and primitive roots')
A(sols([(2, 3), (3, 5)]) == ([8], 15) and crt((2, 3), (3, 5), (2, 7)) == 23 and sols([(1, 4), (2, 6)]) == ([], 12) and sols([(1, 4), (3, 6)]) == ([9], 12) and sols([(1, 2), (1, 4)])[0] == [1]
  and clist(2, 5, 17) == [2, 7, 12, 17] and pairwise([4, 9, 25]) and not pairwise([6, 10, 15]), 'self-test: systems of congruences solved by trying every number')

A([r[2:] for r in xrows(40, 7)] == [(40, 1, 0), (7, 0, 1), (5, 1, -5), (2, -1, 6), (1, 3, -17), (0, -7, 40)] and bez(40, 7) == (1, 3, -17) and priv(7, 40) == 23 and priv(5, 40) is None
  and elines(8633, 7387)[-1] == (1157, 13, 89, 0) and twop(55) == (5, 11) and twop(49) is None and twop(30) is None and keyf(2021) == 1932 == phi(2021) and fixedm(55, 7) == [0, 1, 10, 11, 21, 34, 44, 45, 54],
  'self-test: the extended table, the private exponent, Euclid lines, two-prime moduli and unchanged messages')


# ───────── Sheet 10 helpers (written separately from nt10.py and from the page's JavaScript) ─────────
def toy_steps(word):
    """The toy hash, one letter at a time: (letter, its number a, h before, h + a, the cube, h after)."""
    out, hh = [], 7
    for ch in word:
        a_ = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.index(ch)
        s_ = hh + a_
        c_ = s_ * s_ * s_
        out.append((ch, a_, hh, s_, c_, c_ - 101 * (c_ // 101)))
        hh = out[-1][5]
    return out
def toy(word):
    st = toy_steps(word)
    return st[-1][5] if st else 7
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def all_words(k):
    return [''.join(t) for t in itertools.product(ALPHA, repeat=k)]
_TOY2 = {}
for _w in all_words(2):
    _TOY2.setdefault(toy(_w), []).append(_w)
_TOY3 = {}
for _w in all_words(3):
    _TOY3[toy(_w)] = _TOY3.get(toy(_w), 0) + 1
def ceil_div(a, b):
    """The smallest integer that is at least a / b, found by counting up."""
    q = 0
    while q * b < a:
        q += 1
    return q
def pascal(n):
    row = [1]
    for _ in range(n):
        row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]
    return row
def choose(n, k):
    return pascal(n)[k] if 0 <= k <= n else 0
def pdiff(N, k):
    """P(k independent uniform draws from N values are all different), as an exact fraction: the count of sequences
    without a repeat (math.perm) over the count of all sequences."""
    return F(math.perm(N, k), N ** k) if k <= N else F(0)
def prep_(N, k):
    return 1 - pdiff(N, k)
def khalf(N):
    """The smallest k with P(a repeat) >= 1/2, by trying k = 1, 2, 3, ..."""
    k, p = 1, F(1)
    while True:
        k += 1
        p *= F(N - k + 1, N)
        if 1 - p >= F(1, 2):
            return k
def npairs(k):
    return sum(1 for i in range(k) for j in range(i + 1, k)) if k <= 400 else k * (k - 1) // 2
def krule(N):
    """The smallest k with k(k - 1) >= 2 N ln 2."""
    k = 1
    while k * (k - 1) < 2 * N * math.log(2):
        k += 1
    return k
def rnd(x, d):
    """x rounded to d decimal places, as the page prints it (a float or a Fraction; exact for Fractions)."""
    if isinstance(x, F):
        q = x * 10 ** d
        n_ = (2 * q.numerator + q.denominator) // (2 * q.denominator)
        s = str(abs(n_)).rjust(d + 1, '0')
        return ('-' if n_ < 0 else '') + s[:-d] + '.' + s[-d:] if d else str(n_)
    return '%.*f' % (d, x)
def sci(x, d=1):
    """A positive number as m \\times 10^{k} with d decimals in m, for exact Fractions."""
    x = F(x); k = 0
    while x >= 10 ** (k + 1):
        k += 1
    while x < F(10) ** k:
        k -= 1
    m = rnd(x / F(10) ** k, d)
    if m.startswith('10'):
        m = rnd(F(1), d); k += 1
    return '%s \\times 10^{%d}' % (m, k)
def lcg(a, c, m, x, count):
    out = []
    for _ in range(count):
        x = (a * x + c) % m
        out.append(x)
    return out
def lcg_fit(m, x0, x1, x2):
    """Every pair (a, c) from 0 to m - 1 whose rule sends x0 to x1 and x1 to x2, by trying every pair."""
    return [(a, c) for a in range(m) for c in [(x1 - a * x0) % m] if (a * x1 + c) % m == x2]
def bbs(p, q, s, count):
    n = p * q; x = (s * s) % n; out = [x]
    for _ in range(count):
        x = (x * x) % n; out.append(x)
    return out
def unit_squares(n):
    return sorted({(y * y) % n for y in range(1, n) if g(y, n) == 1})
def cycle_len(f, x):
    y, k = f(x), 1
    while y != x:
        y = f(y); k += 1
    return k
def bin_tail(n, lo, hi):
    """P(lo <= number of ones <= hi) for n fair bits, exact."""
    row = pascal(n)
    return F(sum(row[lo:hi + 1]), 2 ** n)
def mulberry(seed):
    """The page's general-purpose generator (mulberry32), written again here: returns a function giving 32-bit numbers."""
    state = [seed & 0xFFFFFFFF]
    def imul(a, b):
        return (a * b) & 0xFFFFFFFF
    def nxt():
        state[0] = (state[0] + 0x6D2B79F5) & 0xFFFFFFFF
        t = state[0]
        t = imul(t ^ (t >> 15), t | 1)
        t ^= (t + imul(t ^ (t >> 7), t | 61)) & 0xFFFFFFFF
        return (t ^ (t >> 14)) & 0xFFFFFFFF
    return nxt
def bits_of(src, seed):
    """The 100 bits the page's widget shows for a source and a seed."""
    if src == 'alt':
        return [i % 2 for i in range(100)]
    if src == 'lcg':
        return [v % 2 for v in lcg(12, 5, 101, seed % 101, 100)]
    r = mulberry(seed)
    if src == 'bias':
        return [1 if r() / 4294967296 < 0.6 else 0 for _ in range(100)]
    return [r() >> 31 for _ in range(100)]
def nchanges(bits):
    return sum(1 for i in range(1, len(bits)) if bits[i] != bits[i - 1])
A(toy('NO') == 51 and toy('') == 7 and toy('B') == 7 and len(_TOY2[51]) == 7 and sum(_TOY3.values()) == 26 ** 3 and ceil_div(676, 101) == 7 and ceil_div(30, 6) == 5 and choose(10, 5) == 252 and pascal(4) == [1, 4, 6, 4, 1],
  'self-test: the toy hash, ceilings and binomial coefficients')
A(pdiff(10, 4) == F(5040, 10000) and pdiff(3, 4) == 0 and khalf(365) == 23 and khalf(101) == 13 and npairs(23) == 253 and krule(365) == 23 and rnd(F(8, 11), 4) == '0.7273' and rnd(F(1, 8), 2) == '0.13' and sci(2 ** 128) == '3.4 \\times 10^{38}'
  and sci(F(10 ** 18, 2 ** 128)) == '2.9 \\times 10^{-21}', 'self-test: birthday probabilities, rounding and powers of ten')
A(lcg(12, 5, 101, 10, 3) == [24, 91, 87] and lcg_fit(101, 10, 24, 91) == [(12, 5)] and len(lcg_fit(100, 10, 30, 70)) == 20 and bbs(11, 23, 3, 3) == [9, 81, 236, 36] and len(unit_squares(253)) == 55
  and bin_tail(10, 4, 6) == F(672, 1024) and sum(bits_of('lcg', 10)) == 49 and nchanges(bits_of('lcg', 10)) == 50 and nchanges(bits_of('alt', 0)) == 99, 'self-test: generators, unit squares and strings of bits')

# ───────── 0. generated parts are up to date ─────────
if not os.environ.get('NT10_SKIP_SYNC'):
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
    return '%s = %d \\cdot %d' % (sep(x), q, n) + (' + %d' % r if r else '')
def low(a, b):
    """A fraction in lowest terms as [numerator, denominator], by dividing out every common divisor found by trial."""
    d = 2
    while d <= min(a, b):
        while a % d == 0 and b % d == 0:
            a //= d; b //= d
        d += 1
    return [a, b]
def fr(a, b):
    return '\\frac{%d}{%d}' % (a, b)
NUMWORD = {2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six'}
# the true-or-false items: each statement with the truth value computed here
_rng_sets = [[set(range(i * 7 % 100, i * 7 % 100 + 1)) for i in range(j, j + 5)] for j in range(40)]
TF = {
    'Each of $5$ events has probability $\\frac{1}{100}$. Then the probability that at least one of them happens is at most $\\frac{5}{100}$, whatever the events are.':
        all(len(set().union(*S)) <= sum(len(s_) for s_ in S) == 5 for S in _rng_sets) and 5 * F(1, 100) == F(5, 100),
    'With $23$ draws from $365$ equally likely values, a repeat has probability at most $\\frac{253}{365}$.': prep_(365, 23) <= F(253, 365) and npairs(23) == 253,
    'A source of bits that passes both tests of tab 4 cannot be predicted.':
        not (40 <= sum(bits_of('lcg', 10)) <= 60 and 40 <= nchanges(bits_of('lcg', 10)) <= 59 and lcg_fit(101, 10, 24, 91) == [(12, 5)]),
}
TF_SOL = {
    'Each of $5$ events has probability $\\frac{1}{100}$. Then the probability that at least one of them happens is at most $\\frac{5}{100}$, whatever the events are.':
        ('This is the union bound, Theorem 1 (D). It needs no condition on the events.', True),
    'With $23$ draws from $365$ equally likely values, a repeat has probability at most $\\frac{253}{365}$.':
        ('$23$ draws form $\\frac{23 \\cdot 22}{2} = %d$ pairs, and the pair bound (Theorem 6) gives at most $\\frac{%d}{365}$. The exact value is about $%s$.' % (npairs(23), npairs(23), rnd(prep_(365, 23), 4)), True),
    'A source of bits that passes both tests of tab 4 cannot be predicted.':
        ('The toy generator passes both tests, and three of its outputs reveal the rest (Theorem 8). A test shows only that one kind of flaw was not seen.', True),
}
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k, typ, q, sol = d['kind'], d['type'], d['q'], d['sol']
    A(typ in ('num', 'pair', 'tf') and (typ != 'tf' or isinstance(d['ans'], bool)) and (typ != 'pair' or (len(d['ans']) == 2 and len(d['labels']) == 2)), lab + ': type and answer shape')
    A(typ == 'tf' or k in C.DRILL_HINT, lab + ': a hint exists for this kind')
    A(typ != 'pair' or (d.get('frac') is True and d['labels'] == ['numerator', 'denominator'] and g(*d['ans']) == 1) or (k == 'lcgac' and 'frac' not in d and d['labels'] == ['a', 'c']),
      lab + ': a probability is entered as numerator and denominator in lowest terms, and marked as a fraction')
    ver = VERIFIED_DRILL.setdefault(i + 1, set())
    if k == 'count':
        n = d['n']; t = twop(n); f = sum(1 for x in range(n) if g(x, n) == 1)
        A(typ == 'pair' and t is not None and d['ans'] == low(f, n) and d['ans'] != [f, n] and q == 'One number is drawn at random from $0$ to $%d$. Enter the probability that it is coprime to $%d$.' % (n - 1, n), lab)
        A(t and sol == '$\\varphi(%d) = %d \\cdot %d = %d$, so the probability is $%s = %s$.' % (n, t[0] - 1, t[1] - 1, f, fr(f, n), fr(*low(f, n))), lab + ': the solution counts the units and reduces the fraction')
        ver.update([n, n - 1, f] + low(f, n))
    elif k == 'comp':
        n = d['n']; t = twop(n); f = sum(1 for x in range(n) if g(x, n) == 1); bad = sum(1 for x in range(n) if g(x, n) > 1)
        A(typ == 'pair' and t is not None and d['ans'] == [bad, n] == low(bad, n) and q == 'One number is drawn at random from $0$ to $%d$. Enter the probability that it shares a factor with $%d$.' % (n - 1, n), lab)
        A(t and sol == '$\\varphi(%d) = %d \\cdot %d = %d$, so $%d - %d = %d$ numbers share a factor with $%d$. The probability is $%s$.' % (n, t[0] - 1, t[1] - 1, f, n, f, bad, n, fr(bad, n)), lab + ': the solution subtracts the units from all numbers')
        ver.update([n, n - 1, f, bad])
    elif k == 'prod':
        N, a, kk = d['N'], d['a'], d['k']; P_ = [x for x in range(N) if is_prime(x)]
        hits = sum(1 for s_ in itertools.product(range(N), repeat=kk) if all(is_prime(x) for x in s_))
        A(typ == 'pair' and N == 10 and kk == 2 and a == len(P_) == 4 and d['ans'] == low(hits, N ** kk) and q == 'Two digits are drawn independently and uniformly from $0$ to $9$. Enter the probability that both are prime.', lab)
        A(sol == 'Four digits are prime: $2$, $3$, $5$ and $7$. By Theorem 2 the probability is $%s \\cdot %s = %s = %s$.' % (fr(a, N), fr(a, N), fr(a * a, N * N), fr(*low(a * a, N * N))) and P_ == [2, 3, 5, 7] and hits == a * a,
          lab + ': the solution lists the prime digits, multiplies and reduces')
        ver.update([N, a, a * a, N * N] + low(a * a, N * N) + P_)
    elif k == 'atleast':
        N, a, kk = d['N'], d['a'], d['k']
        seqs = list(itertools.product(range(N), repeat=kk)); hits = sum(1 for s_ in seqs if 0 in s_); none = len(seqs) - hits
        A(typ == 'pair' and a == 1 and kk == 2 and d['ans'] == low(hits, len(seqs)) and q == 'Two numbers are drawn independently and uniformly from $0$ to $%d$. Enter the probability that at least one of them is $0$.' % (N - 1), lab)
        A(sol == 'Neither is $0$ with probability $%s \\cdot %s = %s$. So at least one is $0$ with probability $1 - %s = %s$.' % (fr(N - 1, N), fr(N - 1, N), fr(none, len(seqs)), fr(none, len(seqs)), fr(hits, len(seqs)))
          and none == (N - 1) ** 2 and low(none, len(seqs)) == [none, len(seqs)] and low(hits, len(seqs)) == [hits, len(seqs)], lab + ': the solution goes through the complement')
        ver.update([N, N - 1, none, len(seqs), hits])
    elif k == 'ceil':
        kk, N = d['k'], d['N']; c_ = ceil_div(kk, N); qq, r_ = divmod(kk, N)
        A(typ == 'num' and r_ > 0 and d['ans'] == c_ == qq + 1, lab + ': the answer is the quotient rounded up')
        if 'fingerprints' in q:
            A(q == 'A hash function has $%d$ fingerprints. Among the $%d$ two-letter words, some fingerprint must belong to at least how many words?' % (N, kk) and kk == 26 ** 2 == len(all_words(2))
              and sol == '$%s$, so $\\left\\lceil %s \\right\\rceil = %d$ (Theorem 4).' % (divline(kk, N), fr(kk, N), c_), lab + ': question and solution')
        else:
            A(q == '$%d$ objects are placed in $%d$ boxes. Some box must hold at least how many objects?' % (kk, N)
              and sol == '$%s$, so $%s$ lies between $%d$ and $%d$, and $\\left\\lceil %s \\right\\rceil = %d$ (Theorem 3).' % (divline(kk, N), fr(kk, N), qq, qq + 1, fr(kk, N), c_), lab + ': question and solution')
        ver.update([kk, N, c_, qq, r_])
    elif k == 'pigeon':
        n = d['n']
        A(typ == 'num' and d['ans'] == n + 1 and len({x % n for x in range(n)}) == n and q == 'What is the smallest number of integers that is certain to include two that are congruent modulo $%d$?' % n, lab)
        A(sol == 'There are $%d$ residue classes modulo $%d$. Among $%d$ integers, two must share a class (Theorem 3). The $%d$ integers from $0$ to $%d$ show that $%d$ are not enough.' % (n, n, n + 1, n, n - 1, n), lab + ': the solution')
        ver.update([n, n + 1, n - 1])
    elif k == 'hash':
        w = d['w']; st = toy_steps(w)
        A(typ == 'num' and d['ans'] == toy(w) and 1 <= len(w) <= 2, lab + ': the fingerprint')
        if len(w) == 1:
            ch, a_, h0, s_, c_, h1 = st[0]
            A(q == 'Compute the toy fingerprint $T(\\text{%s})$. The letter %s is $%d$.' % (w, w, a_) and sol == '$7 + %d = %d$ and $%d^3 = %s$, so $T(\\text{%s}) = %d$.' % (a_, s_, s_, divline(c_, 101), w, h1), lab + ': question and solution')
        else:
            (c1, a1, _h, s1, k1, h1), (c2, a2, _h2, s2, k2, h2) = st
            A(q == 'Compute the toy fingerprint $T(\\text{%s})$. %s is $%d$ and %s is $%d$.' % (w, c1, a1, c2, a2)
              and sol == '%s: $7 + %d = %d$ and $%d^3 = %s$, so $h = %d$. %s: $%d + %d = %d$ and $%d^3 = %s$, so $T(\\text{%s}) = %d$.' % (c1, a1, s1, s1, divline(k1, 101), h1, c2, h1, a2, s2, s2, divline(k2, 101), w, h2), lab + ': question and solution')
        ver.update(v for row in st for v in row[1:])
    elif k == 'pairs':
        kk = d['k']
        A(typ == 'num' and d['ans'] == npairs(kk) and q == 'How many pairs are there among $%d$ draws?' % kk and sol == '$\\frac{%d \\cdot %d}{2} = %d$.' % (kk, kk - 1, npairs(kk)), lab)
        ver.update([kk, kk - 1, npairs(kk)])
    elif k == 'seq':
        N, kk = d['N'], d['k']; cnt = sum(1 for s_ in itertools.product(range(N), repeat=kk) if len(set(s_)) == kk)
        A(typ == 'num' and d['ans'] == cnt and q == 'How many sequences of $%d$ draws from $%d$ values have no repeat?' % (kk, N)
          and sol == '$%s = %d$ (Theorem 5 (A)).' % (' \\cdot '.join(str(N - j) for j in range(kk)), cnt), lab)
        ver.update([N, kk, cnt] + [N - j for j in range(kk)])
    elif k in ('bdiff', 'brep'):
        N, kk = d['N'], d['k']; seqs = list(itertools.product(range(N), repeat=kk)); diff = sum(1 for s_ in seqs if len(set(s_)) == kk); prod_ = ' \\cdot '.join(str(N - j) for j in range(kk))
        if k == 'bdiff':
            A(typ == 'pair' and d['ans'] == low(diff, len(seqs)) and q == '%s draws are made from $%d$ values. Enter the probability that all %s are different.' % (NUMWORD[kk], N, NUMWORD[kk].lower())
              and sol == '$\\frac{%s}{%d^%d} = %s = %s$.' % (prod_, N, kk, fr(diff, len(seqs)), fr(*low(diff, len(seqs)))), lab)
        else:
            lo_ = low(diff, len(seqs)); rp = low(len(seqs) - diff, len(seqs))
            A(typ == 'pair' and d['ans'] == rp and q == '%s draws are made from $%d$ values. Enter the probability of at least one repeat.' % (NUMWORD[kk], N)
              and sol == 'All different: $\\frac{%s}{%d^%d} = %s = %s$. So a repeat has probability $1 - %s = %s$.' % (prod_, N, kk, fr(diff, len(seqs)), fr(*lo_), fr(*lo_), fr(*rp)) and rp[1] == lo_[1], lab)
        ver.update([N, kk, diff, len(seqs)] + low(diff, len(seqs)) + [N - j for j in range(kk)])
    elif k == 'sqrt':
        N = d['N']; r_ = math.isqrt(N)
        A(typ == 'num' and r_ * r_ == N and d['ans'] == 118 * r_ // 100 and (118 * r_) % 100 == 0 and q == 'For $N = %s$ values, compute the estimate $1.18\\sqrt{N}$ for the number of draws that give an even chance of a repeat.' % sep(N)
          and sol == '$\\sqrt{%s} = %d$, so the estimate is $1.18 \\cdot %d = %d$ draws. The exact smallest number is $%d$.' % (sep(N), r_, r_, d['ans'], khalf(N)), lab)
        ver.update([N, r_, d['ans'], khalf(N)])
    elif k == 'binom':
        n, j = d['n'], d['j']; cnt = sum(1 for s_ in itertools.product((0, 1), repeat=n) if sum(s_) == j)
        A(typ == 'num' and j == 2 and d['ans'] == cnt == choose(n, j) and q == 'How many strings of $%d$ bits have exactly $%d$ ones?' % (n, j) and sol == '$\\binom{%d}{%d} = \\frac{%d \\cdot %d}{2} = %d$.' % (n, j, n, n - 1, cnt), lab)
        ver.update([n, j, cnt, n - 1])
    elif k == 'lcgnext':
        a, c, m, x = d['a'], d['c'], d['m'], d['x']; nx = lcg(a, c, m, x, 1)[0]
        A(typ == 'num' and d['ans'] == nx and 0 <= x < m and q == 'A generator uses $x_{i+1} = (%dx_i + %d) \\bmod %d$. Its state is $%d$. Enter the next state.' % (a, c, m, x)
          and sol == '$%d \\cdot %d + %d = %s$, so the next state is $%d$.' % (a, x, c, divline(a * x + c, m), nx) and a * x + c >= m, lab)
        ver.update([a, c, m, x, nx, a * x + c])
    elif k == 'lcgac':
        m, xs = d['m'], d['xs']; fit = lcg_fit(m, *xs); d0, d1 = xs[1] - xs[0], xs[2] - xs[1]
        A(typ == 'pair' and len(fit) == 1 and d['ans'] == list(fit[0]) and g(d0 % m, m) == 1 and d0 > 0 > d1
          and q == 'A generator $x_{i+1} = (a\\,x_i + c) \\bmod %d$ outputs $%d$, $%d$, $%d$ in a row. Enter $a$ and $c$, each from $0$ to $%d$.' % (m, xs[0], xs[1], xs[2], m - 1), lab)
        if len(fit) == 1:
            a, c = fit[0]; iv = inv(d0 % m, m)
            A(sol == '$x_1 - x_0 = %d$ and $x_2 - x_1 = %d \\equiv %d \\pmod{%d}$. The inverse of $%d$ modulo $%d$ is $%d$, because $%d \\cdot %d = %s$. So $a \\equiv %d \\cdot %d = %d \\equiv %d$ and $c \\equiv %d - %d \\cdot %d = %d \\pmod{%d}$.'
              % (d0, d1, d1 % m, m, d0, m, iv, d0, iv, divline(d0 * iv, m), d1 % m, iv, (d1 % m) * iv, a, xs[1], a, xs[0], c, m) and xs[1] - a * xs[0] == c, lab + ': the solution')
            ver.update([m, d0, d1 % m, iv, d0 * iv, (d1 % m) * iv, a, c] + xs)
    elif k == 'tf':
        A(typ == 'tf' and q in TF and d['ans'] is TF[q], lab + ': the statement is on the list of true-or-false items, with the truth value computed there')
        A(q in TF_SOL and TF_SOL[q][1] and TF_SOL[q][0] == sol and ('The statement is ' + ('true' if d['ans'] else 'false')) not in sol, lab + ': the solution gives the reason with the computed numbers')
        if q in TF and q in TF_SOL and TF_SOL[q][0] == sol:
            ver.update(int(v) for v in re.findall(r'\d+', (q + ' ' + sol).replace('{,}', '')))
    else:
        A(False, lab + ': unknown drill kind ' + k)
A(len(C.DRILL) == 20 and 'All 20' in practice and 'Twenty prompts' in practice, 'twenty drill items, as the drill tab says')
A(sorted(set(d['kind'] for d in C.DRILL if d['type'] != 'tf')) == sorted(C.DRILL_HINT), 'the hints are for exactly the drill kinds that take a number')
A(sum(1 for d in C.DRILL if d['type'] == 'tf') == len(TF) == 3 and len(set(d['q'] for d in C.DRILL)) == 20, 'three true-or-false items, each on the list above, and twenty different questions')
# the label on each item names what the item asks for
KIND_TAG = {'count': 'Counting', 'comp': 'Complement', 'prod': 'Product rule', 'atleast': 'At least one', 'ceil': 'Pigeonhole', 'pigeon': 'Pigeonhole', 'hash': 'Toy hash', 'pairs': 'Pairs',
            'seq': 'No repeat', 'bdiff': 'Birthday formula', 'brep': 'Birthday formula', 'sqrt': 'Square-root rule', 'binom': 'Strings of bits', 'lcgnext': 'Generators', 'lcgac': 'Generators'}
TF_TAG = {'Union bound': 'This is the union bound, Theorem 1 (D).', 'Birthday bounds': 'the pair bound (Theorem 6)', 'Statistical tests': 'A test shows only that one kind of flaw was not seen.'}
for i_, d in enumerate(C.DRILL):
    if d['type'] == 'tf':
        A(d['tag'] in TF_TAG and TF_TAG[d['tag']] in d['sol'], 'drill item %d: the label "%s" fits the statement' % (i_ + 1, d['tag']))
    else:
        A(KIND_TAG.get(d['kind']) == d['tag'], 'drill item %d: the label "%s" fits the kind of question (%s)' % (i_ + 1, d['tag'], d['kind']))
A(sorted(set(KIND_TAG)) == sorted(C.DRILL_HINT) and [d['tag'] for d in C.DRILL if d['type'] == 'tf'] == list(TF_TAG), 'every kind of drill question has a label, and the three true-or-false labels are in this order')
# proof builder: the accepted orders are exactly the orders in which every line comes after the lines it depends on
DEPS = {
    'Proof 1': {1: [0], 2: [0], 3: [2], 4: [1, 3], 5: [4]},
    'Proof 2': {1: [0], 2: [0], 3: [2], 4: [1, 3], 5: [4]},
    'Proof 3': {1: [0], 2: [0], 3: [2], 4: [0], 5: [1, 3, 4]},
    'Proof 4': {2: [0, 1], 3: [2], 4: [3], 5: [4]},
    'Proof 5': {1: [0], 3: [1, 2], 4: [3], 5: [4]},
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
A(len(fcards) == 60 and all(len(c.split(' ||| ')) == 3 and c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards) and all(sum(1 for c in fcards if c.split(' ||| ')[0] == t_) == 12 for t_ in C.FC_TOPICS) and len(C.FC_TOPICS) == 5, 'sixty flashcards, twelve for each of the five topics')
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
    e = re.sub(r'\\binom\{(\d+)\}\{(\d+)\}', lambda m: '(%d)' % choose(int(m.group(1)), int(m.group(2))), e)
    for _ in range(3):
        e = re.sub(r'\\d?frac\{((?:[^{}]|\{[^{}]*\})+)\}\{((?:[^{}]|\{[^{}]*\})+)\}', r'((\1)/(\2))', e)
    e = re.sub(r'(\d+(?:\.\d+)?)\s*\\%', r'((\1)/100)', e)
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
    def real(v):
        return '(%.15f)' % v
    def ceil_(m):
        v = val(m.group(1))
        return m.group(0) if v is None else '(%d)' % (-((-v.numerator) // v.denominator))
    e = re.sub(r'\\lceil(.*?)\\rceil', ceil_, e)
    def ln_(m):
        v = val(m.group(1))
        return m.group(0) if v is None or v <= 0 else real(math.log(v))
    e = re.sub(r'\\ln\s*(\d+(?:\.\d+)?|\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))', ln_, e)
    def exp_(m):
        v = val(m.group(1))
        return m.group(0) if v is None or abs(v) > 600 else real(math.exp(v))
    e = re.sub(r'(?<![A-Za-z\\])e\^\{((?:[^{}]|\{[^{}]*\})*)\}', exp_, e)
    def sqrt2_(m):
        r_ = sqrt_(m)
        if r_ != m.group(0):
            return r_
        v = val(m.group(1))
        return m.group(0) if v is None or v < 0 else real(math.sqrt(v))
    e = re.sub(r'\\sqrt\{([^{}]+)\}', sqrt2_, e)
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
    r_ = raw.strip().replace('{,}', '')
    sc = re.search(r'(\d+)(?:\.(\d+))?\s*(?:\\times|\\cdot)\s*10\^\{(-?\d+)\}\s*$', r_)
    if sc:
        return abs(x - y) <= F(1, 2) * F(10) ** (int(sc.group(3)) - len(sc.group(2) or ''))
    pc = re.search(r'(\d+)(?:\.(\d+))?\s*\\%\s*$', r_)
    if pc:
        return abs(x - y) <= F(1, 2 * 10 ** (len(pc.group(2) or '') + 2))
    mm = re.search(r'\.(\d+)\s*$', r_)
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
    m = re.sub(r'(?<![A-Za-z\\])T\(\\text\{([A-Z]+)\}\)', lambda mm: '(%d)' % toy(mm.group(1)), m)
    m = re.sub(r'(?<![A-Za-z\\])P\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)', ' Pr ', m)
    m = re.sub(r'\|[^|$]*[A-Za-z][^|$]*\|', ' Card ', m)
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
SQ_TABLE = re.compile(r'<table class="cmp sq">.*?</table>', flags=re.S)
def sq_mod(mm):
    t = mm.group(0)
    hd = re.search(r'reduced modulo \$(\d+)\$', t)
    if not hd:
        return t
    return re.sub(r'\$([^$]*\\equiv[^$]*)\$', lambda m: m.group(0) if '\\pmod' in m.group(1) else '$%s \\pmod{%s}$' % (m.group(1), hd.group(1)), t)
def prep(text):
    # a formula that continues in the next one ("$...$ $= ...$", cut by hand or by a line break so that it can wrap) is read as one;
    # inside a table whose column heading names a modulus, every congruence of the column is read with that modulus;
    # inside a square-and-multiply table every congruence is read modulo the n named in the table's heading
    return SQ_TABLE.sub(sq_mod, COL_TABLE.sub(col_mod, re.sub(r'\$(?:<br>| )\$(?==)', ' ', text)))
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
            if needs_ctx(stmt):
                ctx = ctx or nearest_mod(full, mm.start() + off, mm.end() + off)
                if ctx is None and not letters(stmt):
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
A(scanned >= 350, 'the scanner evaluated %d statements (expected at least 350)' % scanned)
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
DIV_OK = {(7, 4, 1, 3)}                               # 7 = 4 * 1 + 3 shows that 7 is 3 more than a multiple of 4: the divisor is the 4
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
A(all_lines >= 40, 'only %d division lines X = q * n + r were found (expected at least 40)' % all_lines)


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
def sq_rows(a, e, n):
    """The rows of a square-and-multiply table for a^e modulo n: exponent, working, binary digit, used."""
    bits = binstr(e)[::-1]
    out, prev, exact = [], None, True
    for i_, bit in enumerate(bits):
        x = 2 ** i_
        if i_ == 0:
            work, v = '$%s = %d$' % (ex(a, 1), a), a
            A(a < n, 'squaring table: the base %d is below the modulus %d' % (a, n))
        else:
            sq = prev * prev; v = sq % n
            lhs = ex(a, x) + (' = ' if exact else ' \\equiv ')
            mid = ('%d^2 = ' % prev) if not (x == 2 and prev == a) else ''
            work = '$%s%s%s%s$' % (lhs, mid, sep(sq), '' if v == sq else ' \\equiv %d' % v)
            exact = exact and v == sq
        out.append(['$%d$' % x, work, '$%s$' % bit, 'yes' if bit == '1' else 'no'])
        prev = v
    return out
def bias_changes(p1, n, lo, hi):
    """P(lo <= number of changes <= hi) in a string of n independent bits that are 1 with probability p1, by stepping
    through the string and keeping, for each last bit, the distribution of the number of changes so far."""
    dist = {(0, 0): 1 - p1, (1, 0): p1}
    for _ in range(n - 1):
        nd = {}
        for (b, c), pr in dist.items():
            for nb, q in ((0, 1 - p1), (1, p1)):
                key = (nb, c + (nb != b)); nd[key] = nd.get(key, 0) + pr * q
        dist = nd
    return sum(pr for (b, c), pr in dist.items() if lo <= c <= hi)
def bin_p(n, p1, lo, hi):
    return sum(choose(n, j) * p1 ** j * (1 - p1) ** (n - j) for j in range(lo, hi + 1))
A(abs(bias_changes(0.5, 100, 40, 59) - float(bin_tail(99, 40, 59))) < 1e-12, 'self-test: for fair bits the count of changes behaves like the count of ones in 99 fair bits')
def th_rows(word):
    out = []
    for ch, a_, h0, s_, c_, h1 in toy_steps(word):
        out.append([ch, '$%d$' % a_, '$%d + %d = %d$' % (h0, a_, s_), '$%d^3 = %s$' % (s_, sep(c_)), '$%s = %d \\cdot 101 + %d$, so $h = %d$' % (sep(c_), c_ // 101, h1, h1)])
    return out
def gen_rows(first, steps):
    """Rows of a generator table: step, work, state, last binary digit."""
    return [['$%d$' % i_, w_, '$%d$' % x_, '$%d$' % (x_ % 2)] for i_, (w_, x_) in enumerate([first] + steps)]
def sq_work(v, n):
    sq = v * v
    return '$%d^2 = %s$' % (v, sep(sq)) + ('' if sq < n else ', and $%s = %d \\cdot %d + %d$' % (sep(sq), sq // n, n, sq % n))
def size_cell(e):
    return '$2^{%d} = %s$' % (e, sep(2 ** e)) if 2 ** e < 10 ** 10 else '$2^{%d} \\approx %s$' % (e, sci(2 ** e))
sq_tables, xt_tables, th_tables, gen_tables = 0, 0, 0, 0
SQ_SEEN, XT_SEEN, TH_SEEN, BBS_SEEN = [], [], [], []
HALF_NS = [101, 365, 1000, 65536, 1000000]
for label, attrs, tbl, rows in TABLES:
    hd = rows[0]
    if 'class="cmp key"' in attrs:                                         # the symbol key: its formulas are read by the scanner and by the sentence ties
        table_ok(label, len(rows) == 14 and all(len(r) == 3 for r in rows[1:]), 'symbols', [])
    elif 'class="cmp sq"' in attrs:
        h = re.fullmatch(r'Power of \$(\d+)\$, reduced modulo \$(\d+)\$', hd[1]); he = re.fullmatch(r'Binary digit of \$(\d+)\$', hd[2])
        ok = bool(h and he) and hd[0] == 'Exponent' and hd[3] == 'Used'
        if ok:
            a, n, e = int(h.group(1)), int(h.group(2)), int(he.group(1))
            ok = rows[1:] == sq_rows(a, e, n)
            used = re.findall(r'<tr( class="used")?>\s*<td>', tbl)
            A([bool(u_) for u_ in used] == [b_ == '1' for b_ in binstr(e)[::-1]], '%s: the shaded rows of the squaring table are the rows whose binary digit is 1' % label)
            SQ_SEEN.append((label, a, e, n))
        sq_tables += 1
        table_ok(label, ok, 'repeated squares (%s)' % hd[1], rows)
    elif 'class="rep xt"' in attrs:
        h = re.fullmatch(r'check: \$(\d+)\\,x_k \+ (\d+)\\,y_k\$', hd[5]) if len(hd) == 6 else None
        ok = bool(h) and hd[:5] == ['$k$', '$q_k$', '$r_k$', '$x_k$', '$y_k$']
        if ok:
            a, b = int(h.group(1)), int(h.group(2)); xr = xrows(a, b); last = len(xr) - 2
            want = [['$%d$' % k_, '$%d$' % q_ if q_ is not None else '', '$%d$' % r_, '$%d$' % x_, '$%d$' % y_, '$%d(%d) + %d(%d) = %d$' % (a, x_, b, y_, r_)] for (k_, q_, r_, x_, y_) in xr]
            got_cls = re.findall(r'<tr(?: class="([^"]*)")?>', tbl)
            ok = rows[1:] == want and got_cls == [''] + ['ans' if k_ == last else ('zero' if r_ == 0 else '') for (k_, q_, r_, x_, y_) in xr]
            ok = ok and all(a * x_ + b * y_ == r_ for (k_, q_, r_, x_, y_) in xr) and xr[last][2] == g(a, b) and xr[-1][2] == 0 and a > b
            ok = ok and all(q_ is None or (xr[i_ - 1][2] == q_ * r_ + xr[i_ + 1][2] and 0 <= xr[i_ + 1][2] < r_) for i_, (k_, q_, r_, x_, y_) in enumerate(xr))
            XT_SEEN.append((label, a, b))
        xt_tables += 1
        table_ok(label, ok, 'the extended Euclidean algorithm (%s)' % hd[-1], rows)
    elif 'class="cmp th"' in attrs:                                        # the toy hash, one letter per row
        word = ''.join(r[0] for r in rows[1:])
        ok = hd == ['Letter', 'Its number $a$', 'Add: $h + a$', 'Cube', 'Reduce modulo $101$: the new $h$'] and re.fullmatch(r'[A-Z]{1,8}', word) is not None and rows[1:] == th_rows(word)
        TH_SEEN.append(word); th_tables += 1
        table_ok(label, ok, 'the toy hash of %s' % word, rows)
    elif hd == ['Experiment', 'Outcomes $N$', 'Event $A$', 'Count $|A|$', '$P(A)$']:
        f55 = sum(1 for x in range(55) if g(x, 55) == 1); pd = [x for x in range(10) if is_prime(x)]
        s3 = [''.join(map(str, s_)) for s_ in itertools.product((1, 0), repeat=3) if sum(s_) == 1]
        want = [['One random number from $0$ to $54$', '$55$', 'It is coprime to $55$', '$\\varphi(55) = %d$' % f55, '$%s = %s$' % (fr(f55, 55), fr(*low(f55, 55)))],
                ['One random number from $0$ to $54$', '$55$', 'It shares a factor with $55$', '$55 - %d = %d$' % (f55, 55 - f55), '$%s = %s$' % (fr(55 - f55, 55), fr(*low(55 - f55, 55)))],
                ['One random digit from $0$ to $9$', '$10$', 'It is a prime', '$%d$: the digits %s' % (len(pd), ', '.join('$%d$' % x for x in pd)), '$%s = %s$' % (fr(len(pd), 10), fr(*low(len(pd), 10)))],
                ['Three fair bits', '$2^3 = %d$' % 2 ** 3, 'One bit is $1$ and two are $0$', '$%d$: the strings %s' % (len(s3), ', '.join('$%s$' % x for x in s3)), '$%s$' % fr(len(s3), 8)],
                ['A random PIN of four digits', '$10^4 = %s$' % sep(10 ** 4), 'It is $2026$', '$1$', '$\\frac{1}{%s}$' % sep(10 ** 4)]]
        table_ok(label, rows[1:] == want and s3 == ['100', '010', '001'], 'experiments, events and probabilities', rows)
    elif hd == ['Modulus', 'Messages that share a factor', 'Probability']:
        def shrow(p_, q_):
            n_ = p_ * q_; bad = sum(1 for x in range(n_) if g(x, n_) > 1)
            return ['$n = %d = %d \\cdot %d$' % (n_, p_, q_), '$%d + %d - 1 = %d$' % (p_, q_, bad), '$%s \\approx %s$' % (fr(bad, n_), rnd(F(bad, n_), 4))]
        want = [shrow(5, 11), shrow(43, 47), ['Two primes of $1024$ binary digits each', 'fewer than $2^{1025}$', 'less than $2^{-1021}$']]
        # the last row: p, q < 2^1024 gives p + q - 1 < 2^1025, and p, q >= 2^1023 gives pq >= 2^2046, so the quotient is below 2^(1025 - 2046)
        table_ok(label, rows[1:] == want and 2 * 2 ** 1024 == 2 ** 1025 and 2 ** 1023 * 2 ** 1023 == 2 ** 2046 and 1025 - 2046 == -1021, 'messages that share a factor with the modulus', rows)
    elif hd == ['Word', 'Fingerprint', 'What changed, compared with NO']:
        notes = [('NO', ''), ('ON', 'the same letters in the other order'), ('NP', 'the last letter moved one step'), ('MO', 'the first letter moved one step'), ('NOW', 'one letter added'), ('ER', 'a different word with the same fingerprint')]
        ok = rows[1:] == [[w_, '$%d$' % toy(w_), n_] for w_, n_ in notes] and toy('ER') == toy('NO') and len({toy(w_) for w_, _n in notes}) == 5
        ok = ok and ALPHA.index('P') == ALPHA.index('O') + 1 and ALPHA.index('M') + 1 == ALPHA.index('N')
        table_ok(label, ok, 'six words and their fingerprints', rows)
    elif hd == ['Property', 'What nobody should be able to find in practice', 'Work by guessing alone']:
        table_ok(label, [r[0] for r in rows[1:]] == ['Preimage resistance', 'Second-preimage resistance', 'Collision resistance'] and rows[1][2] == rows[2][2] == 'about $N$ tries on average'
                 and rows[3][2] == 'about $1.18\\sqrt{N}$ tries for an even chance (tab 3)' and abs(math.sqrt(2 * math.log(2)) - 1.18) < 0.005, 'the three properties of a hash function', [])
    elif hd == ['Draws $k$', 'Pairs $\\frac{k(k - 1)}{2}$', 'All different', 'At least one repeat']:
        ks = [5, 10, 15, 20, 22, 23, 30, 40, 50, 57]
        want = [['$%d$' % k_, '$%d$' % npairs(k_), '$%s$' % rnd(pdiff(365, k_), 4), '$%s$' % rnd(prep_(365, k_), 4)] for k_ in ks]
        table_ok(label, rows[1:] == want, 'the birthday probabilities for 365 values', rows)
    elif hd == ['Draws $k$', '$x = \\frac{k(k - 1)}{2N}$', 'Lower bound $1 - e^{-x}$', 'Exact $P(\\text{a repeat})$', 'Upper bound $x$']:
        ks = [5, 10, 15, 20, 23]
        want = [['$%d$' % k_, '$%s \\approx %s$' % (fr(npairs(k_), 365), rnd(F(npairs(k_), 365), 4)), '$%s$' % rnd(1 - math.exp(-npairs(k_) / 365), 4), '$%s$' % rnd(prep_(365, k_), 4), '$%s$' % rnd(F(npairs(k_), 365), 4)] for k_ in ks]
        ok = rows[1:] == want and all(1 - math.exp(-npairs(k_) / 365) <= float(prep_(365, k_)) <= npairs(k_) / 365 for k_ in ks)
        table_ok(label, ok, 'the two bounds for 365 values', rows)
    elif hd == ['Values $N$', 'Smallest $k$ with $P(\\text{a repeat}) \\ge \\frac{1}{2}$', 'Smallest $k$ with $k(k - 1) \\ge 2N \\ln 2$', 'Estimate $1.18\\sqrt{N}$']:
        want = [['$%s$' % sep(N_), '$%d$' % khalf(N_), '$%d$' % krule(N_), '$%s$' % rnd(1.18 * math.sqrt(N_), 1)] for N_ in HALF_NS]
        table_ok(label, rows[1:] == want, 'the square-root rule', rows)
    elif hd == ['Binary digits $b$', 'Fingerprints $N = 2^b$', 'A repeat is likely after about $2^{b/2}$ draws', 'Example']:
        ex_ = [(16, 'a toy size'), (32, 'a toy size'), (64, 'too short for a fingerprint'), (128, 'MD5'), (160, 'SHA-1'), (256, 'SHA-256')]
        want = [['$%d$' % b_, size_cell(b_), size_cell(b_ // 2), n_] for b_, n_ in ex_]
        table_ok(label, rows[1:] == want and all(b_ % 2 == 0 for b_, _n in ex_), 'fingerprint sizes', rows)
    elif hd == ['Ones $j$', 'Strings $\\binom{10}{j}$', 'Probability']:
        cnt = [sum(1 for s_ in itertools.product((0, 1), repeat=10) if sum(s_) == j_) for j_ in range(11)]
        want = [['$%d$' % j_, '$%d$' % cnt[j_], '$%s \\approx %s$' % (fr(cnt[j_], 1024), rnd(F(cnt[j_], 1024), 4))] for j_ in range(11)]
        table_ok(label, rows[1:] == want and sum(cnt) == 2 ** 10 == 1024 and cnt == pascal(10), 'strings of ten bits by their number of ones', rows)
    elif hd == ['Source', 'Test 1: ones', 'Test 2: changes', 'Can the next bit be predicted?']:
        t1, t2 = bin_tail(100, 40, 60), bin_tail(99, 40, 59); alt, toyb = bits_of('alt', 0), bits_of('lcg', 10)
        b1, b2 = bin_p(100, 0.6, 40, 60), bias_changes(0.6, 100, 40, 59)
        def verdict(v, lo, hi, word):
            return '%s: $%d$ %s' % ('passes' if lo <= v <= hi else 'fails', v, word)
        want = [['Fair bits', 'passes about $%d\\%%$ of the time' % round(100 * float(t1)), 'passes about $%d\\%%$ of the time' % round(100 * float(t2)), 'No: each guess is right with probability $\\frac{1}{2}$.'],
                ['The pattern $0101\\ldots$', verdict(sum(alt), 40, 60, 'ones'), verdict(nchanges(alt), 40, 59, 'changes'), 'Yes, from the second bit on.'],
                ['A biased source, $1$ six times in ten', 'passes a little more than half the time', 'usually passes', 'Partly: the guess "$1$" is right six times in ten.'],
                ['The toy generator below, seed $10$', verdict(sum(toyb), 40, 60, 'ones'), verdict(nchanges(toyb), 40, 59, 'changes'), 'Yes, by Theorem 8.']]
        ok = rows[1:] == want and 0.5 < b1 < 0.6 and b2 > 0.85 and lcg_fit(101, 10, 24, 91) == [(12, 5)]
        table_ok(label, ok, 'four sources and two tests', rows)
    elif len(hd) == 4 and hd[0] == 'Step $i$' and hd[2:] == ['$x_i$', 'Bit: $x_i \\bmod 2$']:
        hm = re.fullmatch(r'Work modulo \$(\d+)\$', hd[1]); n = int(hm.group(1)) if hm else 0
        gen_tables += 1
        if rows[1][1] == 'the seed':                                       # the toy generator x -> 12x + 5 modulo 101
            xs = [10] + lcg(12, 5, 101, 10, 6)
            steps = [('$12 \\cdot %d + 5 = %d$, and $%d = %d \\cdot 101 + %d$' % (xs[i_], 12 * xs[i_] + 5, 12 * xs[i_] + 5, (12 * xs[i_] + 5) // 101, xs[i_ + 1]), xs[i_ + 1]) for i_ in range(6)]
            table_ok(label, n == 101 and rows[1:] == gen_rows(('the seed', 10), steps) and all(12 * x_ + 5 >= 101 for x_ in xs[:6]), 'the toy generator from the seed 10', rows)
        else:                                                              # squaring modulo n = pq
            m0 = re.fullmatch(r'\$(\d+)\^2 = (\d+)\$', rows[1][1]); s_ = int(m0.group(1)) if m0 else 0
            t = twop(n)
            xs = bbs(t[0], t[1], s_, 6) if t and s_ else []
            ok = bool(xs) and s_ * s_ < n and t[0] % 4 == 3 and t[1] % 4 == 3 and g(s_, n) == 1
            ok = ok and rows[1:] == gen_rows(('$%d^2 = %d$' % (s_, s_ * s_), xs[0]), [(sq_work(xs[i_], n), xs[i_ + 1]) for i_ in range(6)])
            BBS_SEEN.append((n, s_))
            table_ok(label, ok, 'the squaring generator modulo %d' % n, rows)
    elif hd == ['Compare', 'Sheets 1 to 9: algebra', 'This sheet: probability']:
        table_ok(label, [r[0] for r in rows[1:]] == ['A typical statement', 'What a proof gives', 'The question it answers', 'Typical tools', 'Where it shows up in RSA']
                 and rows[1][1:] == ['$m^{ed} \\equiv m \\pmod n$ for every message $m$.', 'A repeat among $k$ draws has probability at most $\\frac{k(k - 1)}{2N}$.'], 'two kinds of statements', [])
    else:
        A(False, '%s: a table that no rule recognises: %s' % (label, hd))
A(len(TABLES) == 20 and sq_tables == 2 and xt_tables == 1 and th_tables == 2 and gen_tables == 3, 'twenty tables: %d found, with %d squaring, %d extended, %d toy hash and %d generator tables' % (len(TABLES), sq_tables, xt_tables, th_tables, gen_tables))
A(sorted(TH_SEEN) == ['KEY', 'NO'] and sorted(BBS_SEEN) == [(133, 2), (253, 3)] and [(a, e, n) for _l, a, e, n in SQ_SEEN] == [(51, 67, 101), (432, 17, 2021)] and [(a, b) for _l, a, b in XT_SEEN] == [(1000, 107)],
  'the worked tables are for the words NO and KEY, the powers 51^67 and 432^17, the pair 1000 and 107, and the moduli 253 and 133')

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
if os.environ.get('NT10_DUMP'):
    open(os.environ['NT10_DUMP'], 'w', encoding='utf-8').write('\n'.join('%s\t%s' % u for u in _UT))
def T(text, cond=True, times=1, also=()):
    """A sentence that has to be printed as written (tags and line breaks aside), next to the computed condition that makes
    it the right sentence. The numbers of 3 or more in its formulas then count as supported in the unit that holds it."""
    hits = [label for label, u in _UT for _ in range(u.count(text))]
    A(bool(cond) and len(hits) == times, 'expected %d time(s), found %d (or the condition is false): %s' % (times, len(hits), text))
    nums = {int(v) for f in re.findall(r'\$([^$]+)\$', text) for v in re.findall(r'\d+', re.sub(r'_\{[^}]*\}|_\d|\^\{-1\}', '', f.replace('{,}', '')))}
    SUPPORT_OK.update((label, n_) for label in set(hits) for n_ in list(nums) + list(also))
# "from $0$ to $K$": K + 1 has to be a modulus named in the same unit, or the product of two or three of them
RANGE0 = re.compile(r'\$0\$ to \$(\d+)\$')
MODS_IN = (r'\\pmod\s*\{?(\d+)\}?', r'\\bmod\s*\{?(\d+)\}?', r'[Mm]odulo \$(\d+)\$', r'\$[nNm] = (\d+)', r'with \$(\d+)\$\??', r'to \$(\d+)\$[.,:]? ', r'\$(\d+)\$ (?:values|boxes|outcomes|fingerprints|numbers|residue classes|integers)', r'\\varphi\((\d+)\)', r'\\frac\{\d+\}\{(\d+)\}', r'multiples? of \$(\d+)\$')
ranges_seen = 0
for label, u in _UT:
    u = re.sub(r'The page takes [^.]*\.|The seed can be any whole number from [^.]*\.', ' ', u)          # the limits of a widget are tied to app.js below
    found = RANGE0.findall(u)
    if not found:
        continue
    M_ = sorted({int(v) for pat in MODS_IN for v in re.findall(pat, u)})
    ok = set(M_) | {a * b for a, b in itertools.combinations(M_, 2)} | {a * b * c for a, b, c in itertools.combinations(M_, 3)}
    if re.search(r'digits?\b', u): ok.add(10)                 # the ten digits
    if re.search(r'[Ll]etters?\b|\bZ\b', u): ok.add(26)          # the 26 letters
    if 'fingerprint' in u or 'toy hash' in u: ok.add(101)     # the 101 toy fingerprints
    for K in map(int, found):
        if K == 1:                                       # a probability is a number from 0 to 1
            continue
        ranges_seen += 1
        A(K + 1 in ok, '%s: "$0$ to $%d$", and %d is not a modulus of this unit or a product of its moduli %s' % (label, K, K + 1, M_))
        SUPPORT_OK.add((label, K))
A(ranges_seen >= 3, 'only %d ranges "$0$ to $K$" were found (expected at least 3)' % ranges_seen)
# ───────── 10c. sentences tied to computed values (each printed as written, next to the condition that makes it right) ─────────
_ex = lambda x: 1 - math.exp(-x)
_cop = lambda n: sum(1 for x in range(n) if g(x, n) == 1)
_p355 = lambda t: (354 / 355) ** t
# cheat sheet
T(r'It has $101$ fingerprints, from $0$ to $100$.', sorted(_TOY3) == list(range(101)) and sorted(_TOY2) == list(range(101)))
T(r'Used from Sheet 9: a power with exponent $1 + k(p - 1)$ returns the base modulo $p$ (Theorem 3), two moduli that share a prime (Theorem 7), and the second key, $n = 2021$.', twop(2021) == (43, 47))
T(r'There are more than $2^{1013}$ primes with $1024$ binary digits (from the prime number theorem).', 2 ** 1023 / (1024 * math.log(2)) > 2 ** 1013 and 1023 - 10 == 1013)
T(r'Example: one random number from $0$ to $54$ has $N = 55$ outcomes.', len(range(0, 55)) == 55)
T(r'Example: "the number is coprime to $55$" has $|A| = \varphi(55) = 40$.', _cop(55) == 40)
T(r'Example: a random message modulo $55$ shares a factor with $55$ with probability $1 - \frac{8}{11} = \frac{3}{11}$.', F(55 - _cop(55), 55) == F(3, 11))
T(r'SHA-256, a hash function in wide use, produces fingerprints of $256$ binary digits.')
T(r'Example: $5$ objects in $4$ boxes.', 5 > 4)
T(r'One such group: CN, ER, FY, HS, NO, VA and XC all have the fingerprint $51$.', _TOY2[51] == ['CN', 'ER', 'FY', 'HS', 'NO', 'VA', 'XC'])
T(r'For $N = 365$ and $k = 23$ this is about $0.4927$, so a repeat has probability about $0.5073$.', rnd(pdiff(365, 23), 4) == '0.4927' and rnd(prep_(365, 23), 4) == '0.5073')
T(r'Among $23$ people, two share a birthday more often than not, if all $365$ days are equally likely.', prep_(365, 23) > F(1, 2) > prep_(365, 22))
T(r'For $N = 365$, $k = 23$: $253$ pairs, $x \approx 0.6932$, and the bounds are $0.5000$ and $0.6932$.', npairs(23) == 253 and rnd(F(253, 365), 4) == '0.6932' and rnd(_ex(253 / 365), 4) == '0.5000')
T(r'$23$ people are only $23$ draws, but they form $253$ pairs.', npairs(23) == 253)
T(r'For $b = 256$: $2^{128} \approx 3.4 \times 10^{38}$.', 256 // 2 == 128 and sci(2 ** 128) == r'3.4 \times 10^{38}')
T(r'The frequency test on $100$ bits accepts a count of ones from $40$ to $60$.', 100 - 60 == 40)
T(r'Fair bits pass with probability about $0.9648$.', rnd(bin_tail(100, 40, 60), 4) == '0.9648', times=2)
T(r'The pattern $0101\ldots$ has $50$ ones and passes every time.', sum(bits_of('alt', 0)) == 50 and 40 <= 50 <= 60)
T(r'The toy generator $x_{i+1} = (12x_i + 5) \bmod 101$ with seed $10$ gives $24$, $91$, $87$, $\ldots$ From $10$, $24$, $91$ alone: $91 - 24 \equiv a \cdot (24 - 10)$, so $a \equiv 67 \cdot 14^{-1} \equiv 12$ and $c \equiv 24 - 12 \cdot 10 \equiv 5 \pmod{101}$.',
  lcg(12, 5, 101, 10, 3) == [24, 91, 87] and lcg_fit(101, 10, 24, 91) == [(12, 5)] and 91 - 24 == 67 and 24 - 10 == 14 and (67 * inv(14, 101)) % 101 == 12 and (24 - 12 * 10) % 101 == 5)
T(r'The chance of at least one success is $1 - \left(1 - \frac{1}{N}\right)^N$, which is about $0.63$ for a large $N$.', all(rnd(1 - (1 - 1 / N_) ** N_, 2) == '0.63' for N_ in (355, 10 ** 3, 10 ** 6, 10 ** 9)) and rnd(_ex(1), 2) == '0.63')
T(r'Real fingerprints have $256$ binary digits or more.')
# tab 1
T(r'The second box reports what happened in $1000$ trials.', 'for (var t = 0; t < 1000; t++)' in appjs)
T(r'The page takes $n$ from $2$ to $9999$ and up to three draws per trial.', "rd.n = clampInt(byId('rd-n').value, 2, 9999, 55); rd.k = clampInt(byId('rd-k').value, 1, 3, 1);" in appjs and 'id="rd-n" min="2" max="9999"' in tabs_a and 'id="rd-k" min="1" max="3"' in tabs_a)
T(r'Given Sheet 9 said that about one odd number in $355$ is prime near $2^{1024}$.', abs(1024 * math.log(2) / 2 - 355) < 0.5)
T(r'Model each candidate as a try that succeeds with probability $p = \frac{1}{355}$.')
T(r'Wanted: the chance that $t$ candidates contain no prime, for $t = 355$, $1000$ and $2000$.')
T(r'By Theorem 2, $t$ candidates are all composite with probability $\left(\frac{354}{355}\right)^t$.', 355 - 1 == 354)
T(r'For $t = 355$ this is about $0.3674$. For $t = 1000$ it is about $0.0596$, and for $t = 2000$ about $0.0035$.', [rnd(_p355(t_), 4) for t_ in (355, 1000, 2000)] == ['0.3674', '0.0596', '0.0035'])
T(r'On average a prime turns up after $355$ candidates. Still, more than a third of all searches need more than $355$.', _p355(355) > 1 / 3)
T(r'Given A key of $128$ fair bits, so $N = 2^{128} \approx 3.4 \times 10^{38}$ keys are equally likely.', sci(2 ** 128) == r'3.4 \times 10^{38}')
T(r'An attacker tries $t = 10^{18}$ different keys.')
T(r'By the addition rule, the probability is $\frac{t}{N} = \frac{10^{18}}{2^{128}} \approx 2.9 \times 10^{-21}$.', sci(F(10 ** 18, 2 ** 128)) == r'2.9 \times 10^{-21}')
T(r'At one billion guesses per second, $10^{18}$ guesses take about $32$ years, and the chance of success is still far below one in a billion billion.',
  round(10 ** 18 / 10 ** 9 / (365.25 * 24 * 3600)) == 32 and F(10 ** 18, 2 ** 128) < F(1, 10 ** 18) / 100)
T(r'This holds only if all $2^{128}$ keys really are equally likely.')
T(r'For $p = \frac{1}{355}$ the average is $355$ tries, and for one key out of $N$ it is about $N$ guesses when guesses may repeat.', 1 / F(1, 355) == 355)
T(r'For the last row: each prime is at least $2^{1023}$ and below $2^{1024}$, so $p + q - 1 &lt; 2^{1025}$ and $pq \ge 2^{2046}$.', 2 * 2 ** 1024 == 2 ** 1025 and (2 ** 1023) ** 2 == 2 ** 2046 and len(bin(2 ** 1023)) - 2 == 1024 == len(bin(2 ** 1024 - 1)) - 2)
T(r'The number $2^{-1021}$ has more than $300$ zeros after the decimal point.', 1021 * math.log10(2) > 301 and 1025 - 2046 == -1021)
T(r'Count the four strings $00$, $01$, $10$, $11$.', [''.join(map(str, s_)) for s_ in itertools.product((0, 1), repeat=2)] == ['00', '01', '10', '11'])
T(r'Two fair bits can hold $0$, $1$ or $2$ ones, but these three results have probabilities $\frac{1}{4}$, $\frac{1}{2}$ and $\frac{1}{4}$.', [F(c_, 4) for c_ in pascal(2)] == [F(1, 4), F(1, 2), F(1, 4)])
T(r'An event with probability $2^{-1021}$ is possible.')
T(r'The multiples of $5$ and the multiples of $11$ from $0$ to $54$ share the number $0$.', [x for x in range(55) if x % 5 == 0 and x % 11 == 0] == [0])
T(r'With $p = \frac{1}{355}$, the chance of at least one success in $355$ tries is $1 - 0.3674 = 0.6326$.', rnd(_p355(355), 4) == '0.3674' and rnd(1 - _p355(355), 4) == '0.6326')
T(r'By the complement rule, at least one shares a factor with probability $1 - \frac{64}{121} = \frac{57}{121} \approx 0.4711$.',
  F(sum(1 for a_ in range(55) for b_ in range(55) if g(a_, 55) > 1 or g(b_, 55) > 1), 55 * 55) == F(57, 121))
T(r'Answer: $\frac{57}{121}$, about $0.47$.', rnd(F(57, 121), 2) == '0.47')
T(r'Question. Two numbers are drawn independently and uniformly from $0$ to $54$. What is the probability that at least one of them shares a factor with $55$?')
T(r'Check with the union bound: the answer must be at most $\frac{3}{11} + \frac{3}{11} = \frac{6}{11} \approx 0.5455$, and it is.', F(57, 121) <= F(6, 11) and F(55 - _cop(55), 55) == F(3, 11))
# tab 2
T(r'Key Letters are numbered as in Sheets 5 and 9: A is $0$, B is $1$, and so on up to Z, which is $25$.', ALPHA.index('A') == 0 and ALPHA.index('B') == 1 and ALPHA.index('Z') == 25 and len(ALPHA) == 26)
T(r'$h$: the running value, a number from $0$ to $100$.')
T(r'Start with $h = 7$.', toy('') == 7, times=2)
T(r"For each letter of the word, from left to right: add the letter's number $a$ to $h$, cube the result, and reduce modulo $101$.", toy('A') == (7 ** 3) % 101)
T(r'So $T$ has $N = 101$ fingerprints, the numbers from $0$ to $100$.', sorted(_TOY2) == list(range(101)))
T(r'Given The word NO. N is $13$ and O is $14$. Wanted: $T(\text{NO})$.', ALPHA.index('N') == 13 and ALPHA.index('O') == 14)
T(r'Example: place $5$ objects in $4$ boxes. Some box holds at least $2$. Place $676$ objects in $101$ boxes.', ceil_div(5, 4) == 2 and 676 > 101)
T(r'For example, any $8$ integers include two whose difference is a multiple of $7$.', 8 == 7 + 1)
T(r'Example: there are $26^2 = 676$ two-letter words and $101$ toy fingerprints. So at least $7$ two-letter words share one fingerprint. The words CN, ER, FY, HS, NO, VA and XC all have the fingerprint $51$.',
  len(all_words(2)) == 676 and ceil_div(676, 101) == 7 and _TOY2[51] == ['CN', 'ER', 'FY', 'HS', 'NO', 'VA', 'XC'] and max(len(v) for v in _TOY2.values()) >= 7)
T(r'For SHA-256, look only at the inputs of $257$ bits. There are $2^{257}$ of them and $2^{256}$ fingerprints, so collisions exist among these inputs alone.', 2 ** 257 > 2 ** 256 and 257 == 256 + 1)
T(r'The cube root of $t$ modulo $101$: the class $y$ with $y^3 \equiv t \pmod{101}$.', len({mpow(y_, 3, 101) for y_ in range(101)}) == 101)
T(r'With $101$ fingerprints, trying words one after another reaches a given fingerprint after about $101$ tries on average, and tab 3 shows that $13$ random words already contain a collision more often than not.', khalf(101) == 13)
T(r'Since $3 \cdot 67 = 201 = 1 + 2 \cdot 100$, Sheet 9, Theorem 3 with the prime $101$ gives, for every integer $y$, $$\left(y^3\right)^{67} = y^{201} \equiv y \pmod{101}.$$ So raising to the power $67$ is the cube root modulo $101$.',
  is_prime(101) and all(mpow(mpow(y_, 3, 101), 67, 101) == y_ for y_ in range(101)) and 100 == 101 - 1)
T(r'Given The fingerprint $t = 51$ of the word NO.', toy('NO') == 51)
T(r'The last step of $T$ cubes $h + a$ and gets $51$. So $h + a \equiv 51^{67} \pmod{101}$, where $h$ is the value after the first letter and $a$ is the number of the second letter.', mpow(mpow(51, 67, 101), 3, 101) == 51)
T(r'Compute $51^{67}$ modulo $101$ by square and multiply (Sheet 7). $67 = 64 + 2 + 1$, so three rows are used.', bsum(67) == [64, 2, 1] and len(bsum(67)) == 3)
T(r'So $h + a \equiv 35 \pmod{101}$.', mpow(51, 67, 101) == 35)
T(r'Choose the first letter E, which is $4$. Then $h = (7 + 4)^3 \bmod 101$, and $11^3 = 1331 = 13 \cdot 101 + 18$, so $h = 18$.', ALPHA.index('E') == 4 and toy('E') == 18)
T(r'The second letter must have $a \equiv 35 - 18 = 17 \pmod{101}$. The letter with the number $17$ is R.', ALPHA[17] == 'R' and (mpow(51, 67, 101) - toy('E')) % 101 == 17)
T(r'Not every first letter works: the first letter A gives $h = 40$, and then $a \equiv 35 - 40 \equiv 96 \pmod{101}$, which is not the number of a letter.', toy('A') == 40 and (35 - 40) % 101 == 96 and 96 > 25)
T(r'The letter B is $1$, and $(7 + 1)^3 = 512 = 5 \cdot 101 + 7$. So after a leading B the value of $h$ is $7$ again, as if the B were not there: $T(\text{BNO}) = 51 = T(\text{NO})$.',
  ALPHA.index('B') == 1 and toy('B') == 7 and all(toy('B' + w_) == toy(w_) for w_ in all_words(2)))
T(r'Key The second key of Sheet 9: $n = 2021$, public exponent $17$, private exponent $341$.', twop(2021) == (43, 47) and priv(17, 42 * 46) == 341)
T(r'Given $n = 2021$, private exponent $341$, public exponent $17$, and $T(\text{NO}) = 51$.', toy('NO') == 51)
T(r'The owner computes $s = 51^{341} \bmod 2021 = 432$ by square and multiply, as in Sheet 9.', mpow(51, 341, 2021) == 432)
T(r'A reader receives the word NO with the signature $432$, computes $T(\text{NO}) = 51$, and then computes $432^{17}$ modulo $2021$. Since $17 = 16 + 1$, two rows are used.', bsum(17) == [16, 1] and mpow(432, 17, 2021) == 51)
T(r'The result is the fingerprint $51$, so the signature is accepted.', mpow(432, 17, 2021) == toy('NO'))
T(r'The signature of NO is $s = 432$. The same signature is accepted for the word ER, because the check only ever sees the fingerprint, and $T(\text{ER}) = 51$ too.', toy('ER') == 51 == mpow(432, 17, 2021))
T(r'$\frac{676}{101}$ is about $6.7$. A box cannot hold $6.7$ words, so some box holds at least $7$.', rnd(F(676, 101), 1) == '6.7' and ceil_div(676, 101) == 7)
T(r'$T(\text{NO}) = 51$ and $T(\text{ON}) = 26$.', toy('NO') == 51 and toy('ON') == 26)
T(r'Question. Show that among any $102$ words, two have the same toy fingerprint. Then compute $T(\text{HI})$.', 102 == 101 + 1)
T(r'The objects are the $102$ words and the boxes are the $101$ fingerprints. Since $102 &gt; 101$, Theorem 4 (A) gives two words with the same fingerprint.', 102 > 101)
T(r'H is $7$: $7 + 7 = 14$ and $14^3 = 2744 = 27 \cdot 101 + 17$, so $h = 17$.', ALPHA.index('H') == 7 and toy('H') == 17)
T(r'I is $8$: $17 + 8 = 25$ and $25^3 = 15{,}625 = 154 \cdot 101 + 71$, so $h = 71$.', ALPHA.index('I') == 8 and toy('HI') == 71)
T(r'Answer: $T(\text{HI}) = 71$.', toy('HI') == 71)
T(r'Its fingerprints have $256$ binary digits, so there are $N = 2^{256} \approx 1.2 \times 10^{77}$ of them. A fingerprint is usually written with $64$ hexadecimal digits, because $64 \cdot 4 = 256$.', sci(2 ** 256) == r'1.2 \times 10^{77}' and 16 == 2 ** 4)
# tab 3
_e365 = float(sum(pdiff(365, k_) for k_ in range(0, 366)))          # the average number of draws up to the first repeat: the sum over k of P(the first k draws are all different)
_others = lambda t_: 1 - (364 / 365) ** t_
T(r'"Draw once" shows one experiment, and "Run 1,000 trials" counts how many of $1000$ experiments contain a repeat. The page takes $N$ from $2$ to $1{,}000{,}000$ and $k$ from $1$ to $2000$.',
  "bd.n = clampInt(byId('bd-n').value, 2, 1000000, 365); bd.k = clampInt(byId('bd-k').value, 1, 2000, 23);" in appjs and 'id="bd-n" min="2" max="1000000"' in tabs_b and 'id="bd-k" min="1" max="2000"' in tabs_b and 'for (var t = 1; t <= 1000; t++)' in appjs)
T(r'The classic version is about birthdays: $N = 365$ days and $k$ people in a room, with every day equally likely and leap days left out.')
T(r'Example: for $N = 365$ and $k = 23$, the product is about $0.4927$. So among $23$ people, two share a birthday with probability about $0.5073$.', rnd(pdiff(365, 23), 4) == '0.4927' and rnd(prep_(365, 23), 4) == '0.5073')
T(r'Given A PIN of $k = 4$ random digits, so $N = 10$.')
T(r'With five digits the probability of a repeat is $1 - \frac{30{,}240}{100{,}000} = 0.6976$.', prep_(10, 5) == F(6976, 10000) and math.perm(10, 5) == 30240)
T(r'Almost half of all four-digit PINs contain a repeated digit.', F(49, 100) < prep_(10, 4) < F(1, 2))
T(r'For $N = 365$ the table shows how fast the probability grows.')
T(r'With $22$ people a repeat is a little less likely than not. With $23$ it is a little more likely than not. With $57$ people it has probability above $0.99$, although $57$ is far below the $366$ people that make a repeat certain.',
  F(45, 100) < prep_(365, 22) < F(1, 2) < prep_(365, 23) < F(55, 100) and prep_(365, 57) > F(99, 100) > prep_(365, 56) and prep_(365, 366) == 1 and prep_(365, 365) < 1)
T(r'$23$ people form $\frac{23 \cdot 22}{2} = 253$ pairs.', npairs(23) == 253)
T(r'Example: for $N = 365$ and $k = 10$ there are $45$ pairs, so a repeat has probability at most $\frac{45}{365} \approx 0.1233$. The exact value is about $0.1169$.', npairs(10) == 45 and rnd(prep_(365, 10), 4) == '0.1169')
T(r'Example: for $N = 365$ and $k = 23$: $23 \cdot 22 = 506$ and $2 \cdot 365 \cdot \ln 2 \approx 505.997$. So part (B) applies, and a repeat has probability at least $\frac{1}{2}$.', 506 >= 2 * 365 * math.log(2) and krule(365) == 23 and prep_(365, 23) >= F(1, 2))
T(r'Key $N \ge 1$ values. $k \ge 1$ draws, independent and uniform. $e \approx 2.718$: the base of the natural logarithm $\ln$. $\ln 2 \approx 0.6931$.', rnd(math.e, 3) == '2.718' and rnd(math.log(2), 4) == '0.6931')
T(r'For $k = 40$ the upper bound is $\frac{780}{365} \approx 2.14$, which says nothing, because every probability is at most $1$.', npairs(40) == 780 and F(780, 365) > 1)
T(r'For $N = 365$:', times=2)
T(r'Key "an even chance": probability at least $\frac{1}{2}$. $\sqrt{2 \ln 2} \approx 1.18$.', rnd(math.sqrt(2 * math.log(2)), 2) == '1.18')
T(r'In all five rows the smallest $k$ that Theorem 7 (B) accepts is also the true smallest $k$. The rough estimate $1.18\sqrt{N}$ is within about two draws of it.',
  all(khalf(N_) == krule(N_) for N_ in HALF_NS) and len(HALF_NS) == 5 and all(abs(1.18 * math.sqrt(N_) - khalf(N_)) <= 2.05 for N_ in HALF_NS))
T(r'The answer is close to $1.25\sqrt{N}$ draws. This sheet states that without proof. For $N = 365$ the exact average is about $24.6$ draws.', rnd(_e365, 1) == '24.6' and abs(math.sqrt(math.pi / 2) - 1.25) < 0.005 and abs(1.25 * math.sqrt(365) - _e365) < 1)
_tens = ['ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN']
T(r'Given The toy hash $T$ with $N = 101$ fingerprints, and the words ONE, TWO, THREE, and so on.')
T(r'Compute the fingerprints in order: ONE $33$, TWO $1$, THREE $93$, FOUR $89$, FIVE $42$, SIX $80$, SEVEN $83$, EIGHT $95$, NINE $29$, TEN $89$.',
  [toy(w_) for w_ in _tens] == [33, 1, 93, 89, 42, 80, 83, 95, 29, 89] and len(set(toy(w_) for w_ in _tens[:9])) == 9)
T(r'The tenth word repeats an earlier fingerprint: $T(\text{TEN}) = 89 = T(\text{FOUR})$.', toy('TEN') == toy('FOUR') == 89)
T(r'By Theorem 5, ten draws from $101$ values contain a repeat with probability about $0.3688$.', rnd(prep_(101, 10), 4) == '0.3688')
T(r'A collision among only ten words is not a surprise: it happens in more than a third of such experiments. With $13$ words it is more likely than not, as the table above shows.', prep_(101, 10) > F(1, 3) and khalf(101) == 13)
T(r'Under the model, hashing about $1.18 \cdot 2^{b/2}$ different inputs gives an even chance of a collision. Finding an input with one given fingerprint takes about $2^b$ tries.')
T(r'MD5 has fingerprints of $128$ binary digits. In 2004 Xiaoyun Wang and co-authors showed collisions, found by a method far faster than the $2^{64}$ steps of the birthday attack.', 128 // 2 == 64)
T(r'SHA-1 has $160$ binary digits. In February 2017 a team at CWI Amsterdam and Google announced the first collision. It took about $2^{63}$ SHA-1 computations, where the birthday attack needs about $2^{80}$. That is $2^{17} = 131{,}072$ times fewer.',
  160 // 2 == 80 and 80 - 63 == 17 and 2 ** 17 == 131072)
T(r'SHA-256 has $256$ binary digits. As of late 2026 no collision has been published. The birthday attack would need about $2^{128} \approx 3.4 \times 10^{38}$ fingerprints. Even at $10^{18}$ fingerprints per second, that takes about $10^{13}$ years.',
  256 // 2 == 128 and 0.5e13 < 2 ** 128 / 10 ** 18 / (365.25 * 24 * 3600) < 2e13)
T(r'To make $2^{128}$ steps the least an attacker must do, a hash function needs fingerprints of at least $256$ binary digits.', 2 * 128 == 256)
T(r'Key $N$: the number of primes with $1024$ binary digits.')
T(r'There are more than $2^{1013}$ primes with $1024$ binary digits. This follows from the prime number theorem, which this series states without proof. So $N &gt; 2^{1013}$.', 2 ** 10 > 1024 * math.log(2))
T(r'Suppose $10^{10}$ keys are built, more than one for every person alive. That is $k = 2 \cdot 10^{10}$ primes.', 10 ** 10 > 8.5e9)
T(r'By Theorem 6, the probability that any two of these primes are equal is at most $\frac{k(k - 1)}{2N} &lt; \frac{k^2}{2N} = \frac{2 \cdot 10^{20}}{N}$.', F((2 * 10 ** 10) ** 2, 2) == 2 * 10 ** 20)
T(r'Since $2 \cdot 10^{20} &lt; 2^{68}$, this is below $\frac{2^{68}}{2^{1013}} = 2^{-945}$.', 2 * 10 ** 20 < 2 ** 68 and 68 - 1013 == -945)
T(r'With $23$ people, the chance that one of the other $22$ has your birthday is $1 - \left(\frac{364}{365}\right)^{22} \approx 0.0586$. An even chance of that needs $253$ other people.',
  rnd(_others(22), 4) == '0.0586' and _others(253) >= 0.5 > _others(252) and 23 - 1 == 22)
T(r'$23$ draws look few next to $365$ values. The $253$ pairs are what to compare with $365$.', npairs(23) == 253)
T(r'The product for $k$ draws has $k$ factors and ends at $N - k + 1$. For $N = 10$ and $k = 4$ it is $10 \cdot 9 \cdot 8 \cdot 7$.', 10 - 4 + 1 == 7 and math.perm(10, 4) == 10 * 9 * 8 * 7)
T(r'At $k = 23$ the probability is about $0.51$. Certainty needs $k &gt; N$.', rnd(prep_(365, 23), 2) == '0.51')
T(r'Question. $13$ different words are hashed with a hash function that has $101$ fingerprints.')
T(r'There are $\frac{13 \cdot 12}{2} = 78$ pairs, so $x = \frac{78}{101} \approx 0.7723$.', npairs(13) == 78)
T(r'Upper bound, by Theorem 6: $P(\text{a collision}) \le 0.7723$.', rnd(F(78, 101), 4) == '0.7723')
T(r'Lower bound, by Theorem 7: $P(\text{a collision}) \ge 1 - e^{-x} \approx 0.5380$.', rnd(_ex(78 / 101), 4) == '0.5380')
T(r'Check against the exact value from Theorem 5: about $0.5535$, which lies between the two bounds.', rnd(prep_(101, 13), 4) == '0.5535' and _ex(78 / 101) <= float(prep_(101, 13)) <= 78 / 101)
T(r'Answer: the probability of a collision is between $0.53$ and $0.78$.', 0.53 <= _ex(78 / 101) and 78 / 101 <= 0.78)
# tab 4
_alt, _toyb = bits_of('alt', 0), bits_of('lcg', 10)
T(r'The page draws $100$ bits from the source and runs two tests. Test 1 counts the ones and accepts a count from $40$ to $60$. Test 2 counts the places where a bit differs from the bit before it and accepts a count from $40$ to $59$.',
  'ok1 = ones >= 40 && ones <= 60, ok2 = ch >= 40 && ch <= 59' in appjs and appjs.count('i < 100; i++') == 4)
T(r'The seed can be any whole number from $0$ to $9999$.', "seed = clampInt(byId('bt-seed').value, 0, 9999, 2026)" in appjs and 'id="bt-seed" min="0" max="9999" value="2026"' in tabs_b and 'rngInt(10000)' in appjs)
T(r'Tab 1 found that $10^{18}$ guesses at a key of $128$ fair bits almost surely fail. If the key comes from a source with only $2^{20}$ possible outputs, about a million guesses find it.', 2 ** 20 == 1048576)
T(r'The string $0000000000$ is as likely as $0110100111$: each has probability $\frac{1}{1024}$.', len('0000000000') == len('0110100111') == 10 and 2 ** 10 == 1024)
T(r'Take three fair bits and let $B$ be "the first two bits are $0$". Then $B$ has two outcomes, $000$ and $001$, and the third bit is $1$ in one of them. So the third bit is $1$ with probability $\frac{1}{2}$, the same as without the knowledge.',
  [''.join(map(str, s_)) for s_ in itertools.product((0, 1), repeat=3) if s_[:2] == (0, 0)] == ['000', '001'])
T(r'For $k = 10$ bits there are $2^{10} = 1024$ strings:')
T(r'Exactly five ones is the most likely count, and still it happens in fewer than a quarter of all draws. From four to six ones covers $\frac{210 + 252 + 210}{1024} = \frac{672}{1024} \approx 0.656$.',
  max(pascal(10)) == choose(10, 5) == 252 and F(252, 1024) < F(1, 4) and choose(10, 4) == choose(10, 6) == 210 and bin_tail(10, 4, 6) == F(672, 1024))
T(r'Take $100$ bits and accept when the number of ones is from $40$ to $60$. Adding $\binom{100}{j}$ for $j$ from $40$ to $60$ and dividing by $2^{100}$ shows that fair bits are accepted with probability about $0.9648$. So this test rejects a fair source in about $3.5\%$ of all runs, and it rejects a source that produces mostly zeros nearly every time.',
  rnd(bin_tail(100, 40, 60), 4) == '0.9648' and rnd(100 * (1 - bin_tail(100, 40, 60)), 1) == '3.5')
T(r'A string of $100$ bits has $99$ such places. For fair bits each one is a change with probability $\frac{1}{2}$, independently, so the number of changes behaves like the number of ones in $99$ fair bits. Accept when it is from $40$ to $59$: fair bits pass with probability about $0.9561$.',
  rnd(bin_tail(99, 40, 59), 4) == '0.9561' and 100 - 1 == 99 and 99 - 59 == 40)
T(r'The last row passes both tests, and three of its outputs reveal all the others.', 40 <= sum(_toyb) <= 60 and 40 <= nchanges(_toyb) <= 59 and lcg_fit(101, 10, 24, 91) == [(12, 5)])
T(r'The page takes $m$ from $2$ to $9999$ and outputs from $0$ to $m - 1$.', "pg.m = clampInt(byId('pg-m').value, 2, 9999, 101)" in appjs and "clampInt(byId('pg-' + i).value, 0, pg.m - 1, 0)" in appjs and 'id="pg-m" min="2" max="9999"' in tabs_b)
T(r"This sheet's toy generator has $m = 101$, $a = 12$ and $c = 5$. From the seed $x_0 = 10$:", 'var LCG = { a: 12, c: 5, m: 101 };' in appjs)
T(r'There are only $101$ seeds, so there are only $101$ possible sequences.', len({tuple(lcg(12, 5, 101, s_, 5)) for s_ in range(101)}) == 101)
T(r'Example: $m = 101$ and the outputs $10$, $24$, $91$. Then $x_1 - x_0 = 14$ and $x_2 - x_1 = 67$. The inverse of $14$ modulo $101$ is $65$, so $a \equiv 67 \cdot 65 = 4355 \equiv 12$ and $c \equiv 24 - 12 \cdot 10 = -96 \equiv 5 \pmod{101}$.',
  lcg(12, 5, 101, 10, 2) == [24, 91] and 24 - 10 == 14 and 91 - 24 == 67 and inv(14, 101) == 65 and lcg_fit(101, 10, 24, 91) == [(12, 5)])
T(r'Given $m = 101$ and three outputs in a row: $10$, $24$, $91$. Wanted: $a$, $c$ and the next output.')
T(r'$x_1 - x_0 = 24 - 10 = 14$ and $x_2 - x_1 = 91 - 24 = 67$. Since $101$ is prime and does not divide $14$, $\gcd(14, 101) = 1$.', is_prime(101) and 14 % 101 != 0)
T(r'The inverse of $14$ modulo $101$ is $65$, because $14 \cdot 65 = 910 = 9 \cdot 101 + 1$.', inv(14, 101) == 65)
T(r'$a \equiv 67 \cdot 65 = 4355 = 43 \cdot 101 + 12$, so $a = 12$.', (67 * 65) % 101 == 12)
T(r'$c \equiv 24 - 12 \cdot 10 = -96 \equiv 5 \pmod{101}$, so $c = 5$.', (24 - 120) % 101 == 5)
T(r'The next output is $12 \cdot 91 + 5 = 1097 = 10 \cdot 101 + 87$, so $x_3 = 87$.', lcg(12, 5, 101, 91, 1) == [87])
T(r'The observer never saw the rule, and now knows it: $a = 12$, $c = 5$, and the next output is $87$, as in the table above.', lcg(12, 5, 101, 10, 3)[2] == 87)
T(r'Key $y_i = x_i - 73$. The order of $12$ modulo $101$: the smallest positive exponent $t$ with $12^t \equiv 1 \pmod{101}$ (Sheet 7).', order(12, 101) == 100)
T(r'The value $73$ is a fixed point of the rule: $12 \cdot 73 + 5 = 881 = 8 \cdot 101 + 73$.', lcg(12, 5, 101, 73, 1) == [73] and [x for x in range(101) if lcg(12, 5, 101, x, 1) == [x]] == [73])
T(r'Subtracting $73 \equiv 12 \cdot 73 + 5$ from $x_{i+1} \equiv 12\,x_i + 5$ gives $y_{i+1} \equiv 12\,y_i$, so $$x_i - 73 \equiv 12^i\,(x_0 - 73) \pmod{101}.$$',
  all((lcg(12, 5, 101, x0_, i_)[-1] - 73 - mpow(12, i_, 101) * (x0_ - 73)) % 101 == 0 for x0_ in (0, 10, 50, 73, 100) for i_ in (1, 2, 7, 100)))
T(r'For a seed other than $73$, the factor $x_0 - 73$ is a unit modulo $101$, so the state returns to the seed exactly when $12^i \equiv 1$. The first time is the order of $12$ modulo $101$. That order divides $100$ (Sheet 7), so it is $100$ unless it divides $50$ or $20$.',
  order(12, 101) == 100 and [d_ for d_ in divs(100) if d_ < 100 and not any(d_ < e_ < 100 and e_ % d_ == 0 for e_ in divs(100))] == [20, 50])
T(r'Square and multiply gives $12^{50} \equiv 100$ and $12^{20} \equiv 95 \pmod{101}$. Neither is $1$, so the order is $100$.', mpow(12, 50, 101) == 100 and mpow(12, 20, 101) == 95)
T(r'So from every seed except $73$ the generator runs through all $100$ other states before it repeats.', all(sorted(lcg(12, 5, 101, s_, 100)) == [x for x in range(101) if x != 73] and lcg(12, 5, 101, s_, 100)[-1] == s_ for s_ in range(101) if s_ != 73))
T(r'That is why a seed should hold at least $128$ fair bits.')
T(r'They could compute the private keys of $0.50\%$ of the servers that used the TLS protocol, because those moduli shared a prime with another modulus (Sheet 9, Theorem 7).')
T(r'In 1986 Lenore Blum, Manuel Blum and Michael Shub proposed a generator built from the arithmetic of Sheet 9.')
T(r'For $p = 11$, $q = 23$, so $n = 253$, and the seed $s = 3$:', 11 * 23 == 253 and 11 % 4 == 3 == 23 % 4 and g(3, 253) == 1)
_r81 = [y_ for y_ in range(253) if (y_ * y_) % 253 == 81]
T(r'Example: modulo $253$, the unit square $81$ has four square roots: $9$, $101$, $152$ and $244$. Only $9 = 3^2$ is itself a unit square.', _r81 == [9, 101, 152, 244] and [y_ for y_ in _r81 if y_ in unit_squares(253)] == [9] and 81 in unit_squares(253))
T(r'Modulo $253$ there are $55$ unit squares, and squaring moves them around in cycles. The seed $3$ starts a cycle of length $20$: after $20$ steps the state is $9$ again.', len(unit_squares(253)) == 55 and cycle_len(lambda x: (x * x) % 253, 9) == 20 and bbs(11, 23, 3, 20)[-1] == 9)
T(r'For $n = 5 \cdot 13 = 65$, both $4$ and $9$ are unit squares, and $4^2 = 16$ while $9^2 = 81 \equiv 16 \pmod{65}$: two states merge into one.', 4 in unit_squares(65) and 9 in unit_squares(65) and 5 % 4 == 1 == 13 % 4)
T(r'Write $p = 4t + 3$, so $\frac{p - 1}{2} = 2t + 1$ is odd.', all((p_ - 1) // 2 == 2 * ((p_ - 3) // 4) + 1 for p_ in PRIMES[:60] if p_ % 4 == 3))
T(r'$100$ fair bits hold exactly $50$ ones with probability about $0.0796$. Most fair strings miss $50$.', rnd(F(choose(100, 50), 2 ** 100), 4) == '0.0796')
T(r'The pattern $0101\ldots$ passes test 1, and the toy generator passes both tests.', 40 <= sum(_alt) <= 60 and 40 <= sum(_toyb) <= 60 and 40 <= nchanges(_toyb) <= 59)
T(r'A generator with $101$ seeds has $101$ possible sequences, however long they are.')
T(r'Question. A generator $x_{i+1} = (a\,x_i + c) \bmod 101$ outputs $29$, $50$, $100$ in a row. Find $a$ and $c$ and the next output.', lcg_fit(101, 29, 50, 100) == [(12, 5)] and lcg(12, 5, 101, 29, 2) == [50, 100])
T(r'$x_1 - x_0 = 21$ and $x_2 - x_1 = 50$. $101$ is prime and does not divide $21$, so $\gcd(21, 101) = 1$ and Theorem 8 applies.', 50 - 29 == 21 and 100 - 50 == 50)
T(r'The inverse of $21$ modulo $101$ is $77$, because $21 \cdot 77 = 1617 = 16 \cdot 101 + 1$.', inv(21, 101) == 77)
T(r'$a \equiv 50 \cdot 77 = 3850 = 38 \cdot 101 + 12$, so $a = 12$.')
T(r'$c \equiv 50 - 12 \cdot 29 = -298 \equiv 5 \pmod{101}$, so $c = 5$.')
T(r'Next output: $12 \cdot 100 + 5 = 1205 = 11 \cdot 101 + 94$, so it is $94$.', lcg(12, 5, 101, 100, 1) == [94])
T(r'Answer: $a = 12$, $c = 5$, and the next output is $94$.', lcg(12, 5, 101, 29, 3) == [50, 100, 94])
# practice tab
T(r'Enter its toy fingerprint, a number from $0$ to $100$. Work on paper: start with $h = 7$, and for each letter add its number, cube the sum and reduce modulo $101$. Letters are numbered from A, which is $0$, to Z, which is $25$.',
  'var TH_START = 7, TH_MOD = 101;' in appjs and "word.charCodeAt(i) - 65" in appjs and ord('A') == 65)
T(r'$T$ is the toy hash: start with $h = 7$, and for each letter replace $h$ by $(h + a)^3 \bmod 101$, where A is $0$ and Z is $25$.', toy('Z') == ((7 + 25) ** 3) % 101)
# tab 5
T(r'One number is drawn at random from $0$ to $76$. Find the probability that it is coprime to $77$, and the probability that it shares a factor with $77$.')
T(r'Given $N = 77$ equally likely outcomes, and $77 = 7 \cdot 11$.', twop(77) == (7, 11))
T(r'The numbers from $0$ to $76$ that are coprime to $77$ are counted by $\varphi(77) = 6 \cdot 10 = 60$ (Sheet 6, Theorem 4).', _cop(77) == 60)
T(r'Check by counting: from $0$ to $76$ there are $11$ multiples of $7$ and $7$ multiples of $11$, and they share only the number $0$. That makes $11 + 7 - 1 = 17$.',
  sum(1 for x in range(77) if x % 7 == 0) == 11 and sum(1 for x in range(77) if x % 11 == 0) == 7 and [x for x in range(77) if x % 77 == 0] == [0] and 77 - _cop(77) == 17)
T(r'The probabilities are $\frac{60}{77}$ and $\frac{17}{77}$. The count $17 = 7 + 11 - 1$ is the formula $p + q - 1$ of tab 1.', F(_cop(77), 77) == F(60, 77) and 77 - 60 == 17)
T(r'Three numbers are drawn independently and uniformly from $0$ to $54$. Find the probability that at least one of them shares a factor with $55$.')
T(r'Given $N = 55$ values, $k = 3$ draws, and $\varphi(55) = 40$.', _cop(55) == 40)
T(r'By the complement rule, at least one shares a factor with probability $1 - \frac{512}{1331} = \frac{819}{1331} \approx 0.6153$.',
  F(sum(1 for s_ in itertools.product(range(55), repeat=3) if any(g(x, 55) > 1 for x in s_)), 55 ** 3) == F(819, 1331))
T(r'Check with the union bound: the answer is at most $3 \cdot \frac{3}{11} = \frac{9}{11} \approx 0.8182$, and it is.', F(819, 1331) <= F(9, 11))
T(r'The probability is $\frac{819}{1331}$, about $0.62$.', rnd(F(819, 1331), 2) == '0.62')
_t99 = next(t_ for t_ in range(1, 5000) if 1 - F(354, 355) ** t_ >= F(99, 100))
T(r'In a search for a prime, each candidate is prime with probability $\frac{1}{355}$, independently. How many candidates are needed so that at least one of them is prime with probability at least $0.99$?', _t99 == 1633)
T(r'Example 3: enough candidates for a $99\%$ chance', F(99, 100) == F('0.99'))
T(r'Given $p = \frac{1}{355}$ for each try. Wanted: the smallest $t$ with $1 - \left(\frac{354}{355}\right)^t \ge 0.99$. The condition is the same as $\left(\frac{354}{355}\right)^t \le 0.01$.', 1 - F('0.99') == F('0.01'))
T(r'Here $\ln\frac{354}{355} \approx -0.0028209$ and $\ln 0.01 \approx -4.6052$.', '%.7f' % math.log(354 / 355) == '-0.0028209' and '%.4f' % math.log(0.01) == '-4.6052')
T(r'Dividing by a negative number turns the inequality around: $t \ge \frac{-4.6052}{-0.0028209} \approx 1632.5$. So $t = 1633$.', rnd(math.log(0.01) / math.log(354 / 355), 1) == '1632.5' and _t99 == 1633)
T(r'$1633$ candidates are needed, about $4.6$ times the average of $355$.', rnd(F(1633, 355), 1) == '4.6')
T(r'(a) Show that among any $12$ integers, two have a difference that is a multiple of $11$. (b) Show that among any $30$ integers, at least $5$ are congruent to one another modulo $7$.', 12 == 11 + 1 and ceil_div(30, 7) == 5)
T(r'Given (a) $12$ integers and the modulus $11$. (b) $30$ integers and the modulus $7$. Wanted: a shared residue class in (a), and a class with at least $5$ of the integers in (b).')
T(r'(a) The boxes are the $11$ residue classes modulo $11$ (Sheet 1, Theorem 5). Each integer goes in the box of its class. There are $12$ objects and $11$ boxes, and $12 &gt; 11$.', 12 > 11)
T(r'(b) The boxes are the $7$ residue classes modulo $7$. By Theorem 3 (B), some class holds at least $\left\lceil \frac{30}{7} \right\rceil$ of the integers. $30 = 4 \cdot 7 + 2$, so $\frac{30}{7}$ lies between $4$ and $5$, and $\left\lceil \frac{30}{7} \right\rceil = 5$.', 4 < F(30, 7) < 5)
T(r'Check with the integers from $1$ to $30$: the class of $1$ holds $1$, $8$, $15$, $22$ and $29$, which are five numbers.', [x for x in range(1, 31) if x % 7 == 1] == [1, 8, 15, 22, 29])
T(r'Compute the toy fingerprint $T(\text{KEY})$. Then show that at least $175$ three-letter words share one fingerprint.', ceil_div(26 ** 3, 101) == 175)
T(r'K is $10$, E is $4$, Y is $24$.', [ALPHA.index(c_) for c_ in 'KEY'] == [10, 4, 24])
T(r'The last row gives $T(\text{KEY}) = 80$. There are $26^3 = 17{,}576$ three-letter words and $101$ fingerprints. $17{,}576 = 174 \cdot 101 + 2$, so $\left\lceil \frac{17{,}576}{101} \right\rceil = 175$. By Theorem 4 (B), some fingerprint belongs to at least $175$ three-letter words.',
  toy('KEY') == 80 and len(all_words(3)) == 17576 and ceil_div(17576, 101) == 175)
T(r'$T(\text{KEY}) = 80$, and some fingerprint is shared by at least $175$ three-letter words. A count by computer finds $186$ words for the most used fingerprint and $165$ for the least used.', max(_TOY3.values()) == 186 and min(_TOY3.values()) == 165 and len(_TOY3) == 101)
T(r'Five people each name the month they were born in. Treat the months as independent uniform draws from $12$ values.')
T(r'Given $N = 12$ values and $k = 5$ draws. Wanted: $P(\text{at least one repeat})$ for $k = 5$ and for $k = 4$.')
T(r'Sequences with five different months: $12 \cdot 11 \cdot 10 \cdot 9 \cdot 8 = 95{,}040$. All sequences: $12^5 = 248{,}832$.', math.perm(12, 5) == 95040)
T(r'$P(\text{all different}) = \frac{95{,}040}{248{,}832} = \frac{55}{144} \approx 0.3819$.', pdiff(12, 5) == F(55, 144))
T(r'$P(\text{a repeat}) = 1 - \frac{55}{144} = \frac{89}{144} \approx 0.6181$.', prep_(12, 5) == F(89, 144))
T(r'For four people: $12 \cdot 11 \cdot 10 \cdot 9 = 11{,}880$ and $12^4 = 20{,}736$, so $P(\text{a repeat}) = 1 - \frac{11{,}880}{20{,}736} \approx 0.4271$.', rnd(prep_(12, 4), 4) == '0.4271' and math.perm(12, 4) == 11880)
T(r'With five people the probability is about $0.62$, and with four it is about $0.43$. So five is the smallest group with an even chance. The rough estimate $1.18\sqrt{12} \approx 4.1$ points to the same answer.',
  rnd(prep_(12, 5), 2) == '0.62' and rnd(prep_(12, 4), 2) == '0.43' and khalf(12) == 5 and rnd(1.18 * math.sqrt(12), 1) == '4.1')
_x64 = F(10 ** 9 * (10 ** 9 - 1), 2 * 2 ** 64)
T(r'A storage system labels each file with a fingerprint of $64$ binary digits and holds $10^9$ files.')
T(r'Given $N = 2^{64} \approx 1.8 \times 10^{19}$ values and $k = 10^9$ draws.', sci(2 ** 64) == r'1.8 \times 10^{19}')
T(r'The number of pairs is $\frac{k(k - 1)}{2} \approx 5.0 \times 10^{17}$.', sci(F(10 ** 9 * (10 ** 9 - 1), 2)) == r'5.0 \times 10^{17}')
T(r'Since $k(k - 1) \approx 10^{18}$ and $2N = 2^{65}$, $x = \frac{k(k - 1)}{2N} \approx \frac{10^{18}}{2^{65}} \approx 0.0271$.', rnd(_x64, 4) == '0.0271' and 2 * 2 ** 64 == 2 ** 65 and abs(F(10 ** 9 * (10 ** 9 - 1), 10 ** 18) - 1) < F(1, 10 ** 8))
T(r'By Theorem 6, $P(\text{a repeat}) \le 0.0271$.', rnd(_x64, 4) == '0.0271')
T(r'By Theorem 7, $P(\text{a repeat}) \ge 1 - e^{-0.0271} \approx 0.0267$.', rnd(_ex(float(_x64)), 4) == '0.0267')
T(r'An even chance comes near $1.18 \cdot 2^{32} \approx 5.1 \times 10^{9}$ files.', sci(F(118, 100) * 2 ** 32) == r'5.1 \times 10^{9}' and 64 // 2 == 32)
T(r'The probability is about $0.027$, close to one chance in $37$.', rnd(_x64, 3) == '0.027' == rnd(_ex(float(_x64)), 3) and round(1 / 0.027) == 37)
T(r'With $128$ binary digits the same computation gives $x \approx 1.5 \times 10^{-21}$.', sci(F(10 ** 9 * (10 ** 9 - 1), 2 * 2 ** 128)) == r'1.5 \times 10^{-21}')
_b8 = [s_ for s_ in itertools.product((0, 1), repeat=8)]
T(r'Given $k = 8$ fair bits, so $2^8 = 256$ equally likely strings.', len(_b8) == 256)
T(r'(a) $\binom{8}{4} = \frac{8 \cdot 7 \cdot 6 \cdot 5}{4 \cdot 3 \cdot 2 \cdot 1} = 70$ strings have exactly four ones. The probability is $\frac{70}{256} = \frac{35}{128} \approx 0.2734$.', sum(1 for s_ in _b8 if sum(s_) == 4) == 70)
T(r'(b) $\binom{8}{3} = 56$ and $\binom{8}{5} = 56$. Together with (a): $56 + 70 + 56 = 182$ strings, so the probability is $\frac{182}{256} = \frac{91}{128} \approx 0.7109$.', sum(1 for s_ in _b8 if 3 <= sum(s_) <= 5) == 182)
T(r'(c) The event "the first four bits are $0$" has $2^4 = 16$ outcomes, one for each choice of the last four bits. In one of them the last four bits are all $1$: the string $00001111$. So the probability is $\frac{1}{16} = 0.0625$.',
  [''.join(map(str, s_)) for s_ in _b8 if s_[:4] == (0, 0, 0, 0) and s_[4:] == (1, 1, 1, 1)] == ['00001111'] and sum(1 for s_ in _b8 if s_[:4] == (0, 0, 0, 0)) == 16)
T(r'(a) about $0.27$. (b) about $0.71$. (c) $\frac{1}{16}$: the first four bits tell you nothing about the last four.', rnd(F(70, 256), 2) == '0.27' and rnd(F(182, 256), 2) == '0.71')
T(r'A generator $x_{i+1} = (a\,x_i + c) \bmod 1000$ outputs $5$, $112$, $359$ in a row. Find $a$ and $c$, and predict the next output.', lcg_fit(1000, 5, 112, 359) == [(21, 7)])
T(r'Given $m = 1000$, $x_0 = 5$, $x_1 = 112$, $x_2 = 359$. Wanted: $a$, $c$ and $x_3$.', lcg(21, 7, 1000, 5, 2) == [112, 359])
T(r"$x_1 - x_0 = 107$ and $x_2 - x_1 = 247$. The modulus is not prime, so check the condition with Euclid's algorithm: $1000 = 9 \cdot 107 + 37$, then $107 = 2 \cdot 37 + 33$, then $37 = 1 \cdot 33 + 4$, then $33 = 8 \cdot 4 + 1$, then $4 = 4 \cdot 1 + 0$. The last nonzero remainder is $1$, so $\gcd(107, 1000) = 1$ and Theorem 8 applies.",
  112 - 5 == 107 and 359 - 112 == 247 and elines(1000, 107) == [(1000, 9, 107, 37), (107, 2, 37, 33), (37, 1, 33, 4), (33, 8, 4, 1), (4, 4, 1, 0)] and not is_prime(1000))
T(r'The row with remainder $1$ reads $1000 \cdot (-26) + 107 \cdot 243 = 1$. So the inverse of $107$ is $243$. Check: $107 \cdot 243 = 26{,}001 = 26 \cdot 1000 + 1$.', bez(1000, 107) == (1, -26, 243) and inv(107, 1000) == 243)
T(r'$a \equiv 247 \cdot 243 = 60{,}021 \equiv 21 \pmod{1000}$, so $a = 21$.', (247 * 243) % 1000 == 21)
T(r'$c \equiv 112 - 21 \cdot 5 = 7 \pmod{1000}$, so $c = 7$.', 112 - 105 == 7)
T(r'Check with the third output: $21 \cdot 112 + 7 = 2359 = 2 \cdot 1000 + 359$, which gives $359$.', lcg(21, 7, 1000, 112, 1) == [359])
T(r'Next output: $21 \cdot 359 + 7 = 7546 = 7 \cdot 1000 + 546$, so $x_3 = 546$.', lcg(21, 7, 1000, 359, 1) == [546])
T(r'$a = 21$, $c = 7$, and the next output is $546$.', lcg(21, 7, 1000, 5, 3) == [112, 359, 546])
_b133 = bbs(7, 19, 2, 6)
T(r"Run the generator of tab 4's extra depth with $p = 7$, $q = 19$ and the seed $s = 2$.", 7 % 4 == 3 == 19 % 4 and g(2, 133) == 1)
T(r'Given $n = 7 \cdot 19 = 133$, with $7 = 4 \cdot 1 + 3$ and $19 = 4 \cdot 4 + 3$.')
T(r'The states are $4$, $16$, $123$, $100$, $25$, $93$, and then $4$ again. The cycle has length $6$.', _b133 == [4, 16, 123, 100, 25, 93, 4] and cycle_len(lambda x: (x * x) % 133, 4) == 6)
T(r'The bits of $x_0$ to $x_5$ are $0$, $0$, $1$, $0$, $1$, $1$.', [x % 2 for x in _b133[:6]] == [0, 0, 1, 0, 1, 1])
T(r'The state before $4$ is $93$. Check: $93^2 = 8649 = 65 \cdot 133 + 4$.', _b133[5] == 93)
_r4 = [y_ for y_ in range(133) if (y_ * y_) % 133 == 4]
T(r'Modulo $133$ the number $4$ has four square roots: $2$, $40$, $93$ and $131$. By Theorem 9, exactly one of them is a unit square. It is $93$, because $93 \equiv 25^2 \pmod{133}$.', _r4 == [2, 40, 93, 131] and [y_ for y_ in _r4 if y_ in unit_squares(133)] == [93])
T(r'The cycle is $4 \to 16 \to 123 \to 100 \to 25 \to 93 \to 4$. The seed $2$ is a square root of $4$ as well, but it is not a unit square, so the generator never returns to it.', 2 not in unit_squares(133) and 2 not in bbs(7, 19, 2, 40))
# flashcards
T(r'A random number from $0$ to $54$ shares a factor with $55$ with probability $1 - \frac{8}{11} = \frac{3}{11}$.', F(55 - _cop(55), 55) == F(3, 11))
T(r'Two random numbers modulo $55$ are both units with probability $\frac{8}{11} \cdot \frac{8}{11} = \frac{64}{121}$.', F(_cop(55) ** 2, 55 ** 2) == F(64, 121))
T(r'For $p = \frac{1}{355}$ that is $355$ tries.', 1 / F(1, 355) == 355)
T(r'The chance of at least one success is $1 - \left(1 - \frac{1}{N}\right)^N$, about $0.63$ for a large $N$.', rnd(_ex(1), 2) == '0.63')
T(r'$p + q - 1$ of the $n$ messages. For $n = 55$: $5 + 11 - 1 = 15$. For $n = 2021$: $43 + 47 - 1 = 89$.', 55 - _cop(55) == 15 and sum(1 for x in range(2021) if g(x, 2021) > 1) == 89 and twop(55) == (5, 11) and twop(2021) == (43, 47))
T(r'Start with $h = 7$. For each letter, add its number $a$ to $h$, cube the sum, and reduce modulo $101$. A is $0$, and Z is $25$.', toy('AZ') == ((toy('A') + 25) ** 3) % 101)
T(r'hash ||| $\left\lceil \frac{676}{101} \right\rceil$, and what it says ||| $7$. $676 = 6 \cdot 101 + 70$. So at least $7$ of the $676$ two-letter words share one toy fingerprint.', ceil_div(676, 101) == 7)
T(r'$256$ binary digits, so there are $2^{256} \approx 1.2 \times 10^{77}$ fingerprints. It is usually written with $64$ hexadecimal digits.', 64 * 4 == 256)
T(r'Cubing modulo $101$ has an inverse: the power $67$. $3 \cdot 67 = 201 = 1 + 2 \cdot 100$, so $(y^3)^{67} \equiv y \pmod{101}$ for every $y$.', all(mpow(mpow(y_, 3, 101), 67, 101) == y_ for y_ in range(101)))
T(r'The signature $432$ of NO under $n = 2021$ is also accepted for ER.', mpow(432, 17, 2021) == toy('NO') == toy('ER'))
T(r'bday ||| $23$ people and $365$ days ||| Two share a birthday with probability about $0.5073$. With $22$ people it is about $0.4757$.', rnd(prep_(365, 23), 4) == '0.5073' and rnd(prep_(365, 22), 4) == '0.4757')
T(r'$\frac{k(k - 1)}{2}$. $23$ draws form $253$ pairs.', npairs(23) == 253)
T(r'For $N = 365$ the smallest such $k$ is $23$.', khalf(365) == 23)
T(r'bday ||| Why does SHA-256 have $256$ binary digits? ||| So that the birthday attack needs about $2^{128}$ steps.', 256 // 2 == 128)
T(r'With $23$ people the first has probability about $0.5073$. The second has probability $1 - \left(\frac{364}{365}\right)^{22} \approx 0.0586$.', rnd(prep_(365, 23), 4) == '0.5073')
T(r'bits ||| Is $0000000000$ less likely than $0110100111$? ||| No. Each has probability $\frac{1}{1024}$.', len('0000000000') == len('0110100111') == 10)
T(r'$\binom{10}{5} = 252$ of the $1024$ strings of $10$ bits have five ones.', choose(10, 5) == 252 and 2 ** 10 == 1024)
T(r'bits ||| The frequency test on $100$ bits ||| Accept when the number of ones is from $40$ to $60$. Fair bits pass with probability about $0.9648$.')
T(r'The pattern $0101\ldots$ passes the frequency test, and the toy generator passes both tests of tab 4.', 40 <= sum(_alt) <= 60)
T(r'The toy generator has $m = 101$, $a = 12$ and $c = 5$. From the seed $10$ it gives $24$, $91$, $87$.', lcg(12, 5, 101, 10, 3) == [24, 91, 87])
T(r'bits ||| The outputs $10$, $24$, $91$ modulo $101$: find $a$ ||| $a = 12$. The inverse of $14$ is $65$, and $67 \cdot 65 = 4355 \equiv 12 \pmod{101}$.', lcg_fit(101, 10, 24, 91) == [(12, 5)] and inv(14, 101) == 65 and 24 - 10 == 14 and 91 - 24 == 67)
T(r'pre ||| Sheet 9, Theorem 3, and the cube root modulo $101$ ||| $y^{1 + k(p - 1)} \equiv y \pmod p$ for every integer $y$. $201 = 1 + 2 \cdot 100$, so $y^{201} \equiv y \pmod{101}$.', all(mpow(y_, 201, 101) == y_ for y_ in range(101)))
T(r'The order of $12$ modulo $101$ is $100$.', order(12, 101) == 100)
# quiz explanations
T(r'Draw one number from $0$ to $54$. The multiples of $5$ and the multiples of $11$ have the probabilities $\frac{11}{55}$ and $\frac{5}{55}$, both below $\frac{1}{2}$, and the sum is $\frac{16}{55}$. But the two events share the outcome $0$, so $P(A \text{ or } B) = \frac{15}{55}$.',
  sum(1 for x in range(55) if x % 5 == 0) == 11 and sum(1 for x in range(55) if x % 11 == 0) == 5 and sum(1 for x in range(55) if x % 5 == 0 or x % 11 == 0) == 15)
T(r'for two fair bits, &quot;the first bit is $1$&quot; and &quot;the second bit is $1$&quot; share the outcome $11$, and at least one of them happens with probability $\frac{3}{4}$, not $\frac{1}{2} + \frac{1}{2}$.',
  F(sum(1 for s_ in itertools.product((0, 1), repeat=2) if 1 in s_), 4) == F(3, 4))
T(r'Put all of $5$ objects into the first of $4$ boxes: three boxes are empty, and no box holds exactly two. Put $6$ objects into $4$ boxes as $2$, $2$, $1$, $1$: two boxes hold more than one.', 2 + 2 + 1 + 1 == 6 and 4 - 1 == 3)
T(r'A repeat is a pair of draws that match, and the number of pairs grows like $k^2$: $23$ draws form $253$ pairs.', npairs(23) == 253)
T(r'For $N = 365$ the smallest such $k$ is $23$, while $\frac{N}{2}$ is about $183$ and $\log_2 365$ is about $8.5$. With $9$ draws from $365$ values a repeat has probability about $0.0946$.',
  khalf(365) == 23 and round(365 / 2 + 1e-9) == 183 and rnd(math.log2(365), 1) == '8.5' and rnd(prep_(365, 9), 4) == '0.0946')
T(r'The pattern $0101\ldots$ has $50$ ones in $100$ bits and passes the frequency test, and no source is easier to predict.', sum(_alt) == 50 and len(_alt) == 100)
T(r'Balance and a long period are necessary and far from enough: the toy generator runs through $100$ states before it repeats and passes two tests, and Theorem 8 still predicts it from three outputs.', len(set(lcg(12, 5, 101, 10, 100))) == 100)
_cube_first = lambda w_: (lambda h1: ((h1 ** 3) % 101 + ALPHA.index(w_[1])) % 101)(((7 ** 3) % 101 + ALPHA.index(w_[0])) % 101)
T(r'Compute the toy fingerprint $T(\text{GO})$. G is $6$ and O is $14$.', ALPHA.index('G') == 6 and ALPHA.index('O') == 14)
T(r'G: $7 + 6 = 13$ and $13^3 = 2197 = 21 \cdot 101 + 76$, so $h = 76$. O: $76 + 14 = 90$ and $90^3 = 729{,}000 = 7217 \cdot 101 + 83$, so $T(\text{GO}) = 83$.', toy('G') == 76 and toy('GO') == 83)
T(r"The value $76$ stops after the first letter. $30$ is $T(\text{OG})$: the order of the letters matters. $87$ comes from cubing $h$ before adding the letter's number.", toy('G') == 76 and toy('OG') == 30 and _cube_first('GO') == 87)
T(r'A hash function has $1000$ fingerprints. Among $4500$ different inputs, some fingerprint must belong to at least how many inputs?', ceil_div(4500, 1000) == 5)
T(r'$\frac{4500}{1000} = 4.5$, and the smallest integer that is at least $4.5$ is $5$. Rounding down to $4$ is the common slip: if every fingerprint had at most $4$ inputs, there would be at most $4000$ inputs. The answer $2$ uses only part (A), and $45$ comes from dividing $4500$ by $100$.', 4 * 1000 == 4000 < 4500 and 4500 // 100 == 45)
T(r'$20$ draws are made from $1000$ values. How many pairs do they form, and what does the pair bound give?')
T(r'That is an upper bound: the exact value is about $0.1741$, and Theorem 7 gives the lower bound $1 - e^{-0.19} \approx 0.1730$. The count $400$ takes ordered pairs and lets a draw pair with itself. $20$ is the number of draws.',
  rnd(prep_(1000, 20), 4) == '0.1741' and 20 * 20 == 400 and npairs(20) == 190)
T(r'A hash function has fingerprints of $80$ binary digits.')
T(r'There are $N = 2^{80}$ fingerprints, and a repeat becomes likely after about $\sqrt{N} = 2^{40}$ draws, which is about $1.1 \times 10^{12}$ inputs. $2^{80}$ is the work for finding an input with one given fingerprint, and $2^{79}$ is half of that.',
  (2 ** 40) ** 2 == 2 ** 80 and sci(2 ** 40) == r'1.1 \times 10^{12}' and 2 * 2 ** 79 == 2 ** 80)
T(r'$100$ fair bits are drawn. Which statement is correct?')
T(r'$\binom{100}{50}$ strings have exactly $50$ ones, and dividing by $2^{100}$ gives about $0.0796$. So most draws miss $50$. A count from $40$ to $60$ has probability about $0.9648$, which is high and not certain. Every single string has the same probability, $\frac{1}{2^{100}}$, whatever it looks like.',
  rnd(F(choose(100, 50), 2 ** 100), 4) == '0.0796' and rnd(bin_tail(100, 40, 60), 4) == '0.9648')
T(r'Exactly $50$ ones has probability about $0.08$', rnd(F(choose(100, 50), 2 ** 100), 2) == '0.08')
#TIES#

MENTION = re.compile(r'-?\d+(?:\.\d+)?(?:\\%)?|[A-Za-z](?:_\{?\w+\}?)?(?:\^\{-1\})? = -?\d+(?:\.\d+)?')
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
            if needs_ctx(stmt):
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
# The sweep (s5_sweep.py) finds these. Each one is rebuilt here from its numbers and has to be on the page as written,
# with the condition that makes it the right sentence.
def said(src, text, cond=True):
    A(cond and text in src, 'expected text not found (or its condition is false): ' + text)
def said_n(src, text, times, cond=True):
    A(cond and src.count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))

# ───────── 7. quiz keys: the option marked correct (opts[0]) is right, and every distractor is wrong ─────────
QA, QB = C.QUIZ['qa'], C.QUIZ['qb']
def _qname(qz, i):
    return ('Quiz A' if qz is QA else 'Quiz B') + ' %d' % i
def key(qz, i, question, right, wrong, cond=True):
    """Question i of the quiz has this text; opts[0] is `right` and the distractors are `wrong`; cond is the computed
    reason that `right` is right and each of `wrong` is not."""
    q_ = qz[i - 1]; name = _qname(qz, i)
    A(q_['q'] == question, name + ': the question is the one the key was written for')
    A(q_['opts'][0] == right and sorted(q_['opts'][1:]) == sorted(wrong) and len(set(q_['opts'])) == 4, name + ': the options are the ones the key was written for, with the right one first')
    A(cond, name + ': the computed answer does not support the key')
def val_key(qz, i, question, value, wrong, show, cond=True):
    """An answer that is a number or a fraction: `value` is computed, `wrong` holds the three other options, each computed
    from the slip that produces it, and `show` writes a value the way an option prints it."""
    q_ = qz[i - 1]; name = _qname(qz, i)
    A(q_['q'] == question, name + ': the question is the one the key was written for')
    A(q_['opts'][0] == show(value) and value not in wrong and cond, name + ': the first option is the computed value %s and no other option is' % (value,))
    A(sorted(q_['opts'][1:]) == sorted(show(w_) for w_ in wrong) and len(set(wrong)) == 3, name + ': the other three options are the computed slips %s' % (wrong,))
_int = lambda v: '$%d$' % v
_frac = lambda v: '$\\frac{%d}{%d}$' % (F(v).numerator, F(v).denominator)
def subsets(n):
    return [frozenset(i for i in range(n) if (m_ >> i) & 1) for m_ in range(2 ** n)]
_S5 = subsets(5)
_ADD = all((len(a_ | b_) == len(a_) + len(b_)) == (not (a_ & b_)) for a_ in _S5 for b_ in _S5)
_UNION = all(len(a_ | b_ | c_) <= len(a_) + len(b_) + len(c_) for a_ in subsets(4) for b_ in subsets(4) for c_ in subsets(4))
_bits2 = list(itertools.product((0, 1), repeat=2))
key(QA, 1, 'An experiment has $N$ equally likely outcomes. What is the probability of an event $A$?', '$\\frac{|A|}{N}$', ['$\\frac{N}{|A|}$', '$\\frac{1}{N}$', '$\\frac{|A|}{N - |A|}$'],
    len(cop(55)) == 40 and F(40, 55) == F(8, 11) and F(55, 40) > 1 and F(40, 55 - 40) > 1 and F(1, 55) != F(40, 55))
key(QA, 2, 'When is $P(A \\text{ or } B) = P(A) + P(B)$ guaranteed?', 'When no outcome lies in both $A$ and $B$',
    ['When $A$ and $B$ are independent', 'For any two events', 'When both probabilities are below $\\frac{1}{2}$'],
    _ADD and F(11, 55) < F(1, 2) and F(5, 55) < F(1, 2) and len([x for x in range(55) if x % 5 == 0 or x % 11 == 0]) == 15 != 11 + 5
    and F(sum(1 for b_ in _bits2 if b_[0] == 1 and b_[1] == 1), 4) == F(1, 2) * F(1, 2) and F(sum(1 for b_ in _bits2 if 1 in b_), 4) == F(3, 4) != 1)
key(QA, 3, 'What does the union bound say about events $A_1, \\ldots, A_t$?', 'The probability that at least one happens is at most $P(A_1) + \\cdots + P(A_t)$',
    ['The probability that at least one happens equals $P(A_1) + \\cdots + P(A_t)$', 'The probability that all of them happen equals $P(A_1) \\cdots P(A_t)$',
     'The probability that at least one happens is at least $P(A_1) + \\cdots + P(A_t)$'],
    _UNION and F(1, 2) != F(1, 2) * F(1, 2) and F(1, 2) < F(1, 2) + F(1, 2))
def placements(k, N):
    """Every way to place k objects in N boxes, as the list of box counts."""
    return [[p_.count(b_) for b_ in range(N)] for p_ in itertools.product(range(N), repeat=k)]
_PL54, _PL64 = placements(5, 4), placements(6, 4)
key(QA, 4, '$k$ objects are placed in $N$ boxes, and $k &gt; N$. What does the pigeonhole principle say?', 'Some box holds at least two objects',
    ['Every box holds at least one object', 'Exactly one box holds more than one object', 'Some box holds exactly two objects'],
    all(max(c_) >= 2 for c_ in _PL54 + _PL64) and [5, 0, 0, 0] in _PL54 and 2 not in [5, 0, 0, 0] and [2, 2, 1, 1] in _PL64 and sum(1 for v in [2, 2, 1, 1] if v > 1) == 2)
key(QA, 5, 'Theorem 4 says that a hash function with more inputs than fingerprints has a collision. What does the theorem not provide?', 'A method for finding a collision',
    ['A proof that a collision exists', 'A reason that applies to SHA-256', 'A lower bound for the number of inputs that share some fingerprint'],
    max(len(v) for v in _TOY2.values()) >= ceil_div(676, 101) == 7)
key(QA, 6, 'What does collision resistance ask of a hash function?', 'That nobody can in practice find two different inputs with the same fingerprint',
    ['That no two different inputs have the same fingerprint', 'That nobody can in practice find an input with a given fingerprint', 'That a fingerprint cannot be computed without a secret key'],
    toy('NO') == toy('ER') and 676 > 101)
key(QA, 7, 'Why does a repeat among $k$ draws become likely long before $k$ reaches $N$?', 'Because $k$ draws form $\\frac{k(k - 1)}{2}$ pairs, and every pair can match',
    ['Because of the pigeonhole principle', 'Because later draws are less random than earlier ones', 'Because each draw repeats an earlier value with probability $\\frac{1}{2}$'],
    all(npairs(k_) == k_ * (k_ - 1) // 2 for k_ in range(0, 60)) and npairs(23) == 253 and 23 < 365 and prep_(365, 23) > F(1, 2) and F(22, 365) < F(1, 2))
key(QA, 8, 'About how many draws from $N$ values give an even chance of a repeat?', 'About $1.18\\sqrt{N}$', ['About $\\frac{N}{2}$', 'About $\\log_2 N$', 'About $N$'],
    all(abs(khalf(N_) - 1.18 * math.sqrt(N_)) <= 2 for N_ in (101, 365, 1000, 5000, 65536)) and khalf(365) == 23 and prep_(365, 9) < F(1, 2) and math.log2(365) < 9 and 365 / 2 > 23)
_lcgb, _altb = bits_of('lcg', 10), bits_of('alt', 0)
key(QA, 9, 'A source of bits passes a statistical test. What does that show?', 'That the kind of flaw the test looks for was not seen in this sample',
    ['That the bits are fair', 'That the next bit cannot be predicted', 'That the source is safe to use for keys'],
    40 <= sum(_altb) <= 60 and all(_altb[i_] == i_ % 2 for i_ in range(100)) and 40 <= sum(_lcgb) <= 60 and 40 <= nchanges(_lcgb) <= 59 and lcg_fit(101, 10, 24, 91) == [(12, 5)])
key(QA, 10, 'What must a generator offer to be called cryptographically secure?', 'No efficient method predicts its next bit noticeably better than a guess',
    ['Its output contains zeros and ones in equal numbers', 'It returns to its seed only after a very long time', 'Its rule is kept secret'],
    cycle_len(lambda x: (12 * x + 5) % 101, 10) == 100 and lcg_fit(101, 10, 24, 91) == [(12, 5)])
# Quiz B: the value is computed, and each other option is the result of the slip that its explanation names
val_key(QB, 1, 'One number is drawn at random from $0$ to $34$. What is the probability that it is coprime to $35$?', F(len(cop(35)), 35), [F(35 - 1, 35), F(35 - len(cop(35)), 35), F(5 + 7, 35)], _frac,
        twop(35) == (5, 7) and len(cop(35)) == 4 * 6 == 24 and 35 - 24 == 5 + 7 - 1)
val_key(QB, 2, 'Each try succeeds with probability $\\frac{1}{10}$, independently. What is the probability of at least one success in two tries?', 1 - F(9, 10) ** 2,
        [F(1, 10) + F(1, 10), F(1, 10) * F(1, 10), F(9, 10) ** 2], _frac,
        F(sum(1 for a_ in range(10) for b_ in range(10) if a_ == 0 or b_ == 0), 100) == F(19, 100))
val_key(QB, 3, 'Compute the toy fingerprint $T(\\text{GO})$. G is $6$ and O is $14$.', toy('GO'), [toy('OG'), toy('G'), ((((7 ** 3) % 101 + 6) ** 3) % 101 + 14) % 101], _int,
        toy_steps('GO') == [('G', 6, 7, 13, 2197, 76), ('O', 14, 76, 90, 729000, 83)])
val_key(QB, 4, 'A hash function has $1000$ fingerprints. Among $4500$ different inputs, some fingerprint must belong to at least how many inputs?', ceil_div(4500, 1000), [4500 // 1000, 2, 4500 // 100], _int,
        4 * 1000 < 4500 <= 5 * 1000)
val_key(QB, 5, 'Four draws are made from $6$ values, independently and uniformly. What is the probability that all four are different?', pdiff(6, 4), [1 - pdiff(6, 4), F(6 * 5 * 4, 6 ** 4), F(4, 6)], _frac,
        F(sum(1 for s_ in itertools.product(range(6), repeat=4) if len(set(s_)) == 4), 6 ** 4) == F(5, 18))
key(QB, 6, '$20$ draws are made from $1000$ values. How many pairs do they form, and what does the pair bound give?', '$190$ pairs, so $P(\\text{a repeat}) \\le 0.19$',
    ['$400$ pairs, so $P(\\text{a repeat}) \\le 0.4$', '$190$ pairs, so $P(\\text{a repeat}) = 0.19$ exactly', '$20$ pairs, so $P(\\text{a repeat}) \\le 0.02$'],
    npairs(20) == 190 and F(190, 1000) == F(19, 100) and prep_(1000, 20) < F(19, 100) and 20 * 20 == 400 and F(400, 1000) == F(4, 10) and F(20, 1000) == F(2, 100) and prep_(1000, 20) > F(2, 100))
key(QB, 7, 'A hash function has fingerprints of $80$ binary digits. About how many inputs does the birthday attack need for an even chance of a collision?', 'About $2^{40}$',
    ['About $2^{80}$', 'About $2^{79}$', 'About $80^2 = 6400$'], (2 ** 40) ** 2 == 2 ** 80 and 80 ** 2 == 6400 and 2 * 2 ** 79 == 2 ** 80)
_s6 = list(itertools.product((0, 1), repeat=6))
key(QB, 8, 'How many strings of $6$ fair bits have exactly $3$ ones, and what is the probability of drawing one of them?', '$20$ strings, probability $\\frac{20}{64} = \\frac{5}{16}$',
    ['$3$ strings, probability $\\frac{3}{64}$', '$32$ strings, probability $\\frac{1}{2}$', '$20$ strings, probability $\\frac{20}{36}$'],
    sum(1 for s_ in _s6 if sum(s_) == 3) == 20 == choose(6, 3) and len(_s6) == 64 and F(20, 64) == F(5, 16) and 6 ** 2 == 36 and F(20, 64) < F(1, 3) and F(32, 64) == F(1, 2))
_ac = lambda a_, c_: '$a = %d$ and $c = %d$' % (a_, c_)
_fit9 = lcg_fit(11, 3, 5, 0)
key(QB, 9, 'A generator $x_{i+1} = (a\\,x_i + c) \\bmod 11$ outputs $3$, $5$, $0$ in a row. What are $a$ and $c$?', _ac(*_fit9[0]),
    [_ac(3, (-(5 - 3 * 3)) % 11), _ac((5 - 3) * inv((0 - 5) % 11, 11) % 11, (5 - 4 * 3) % 11), _ac((0 - 5) % 11, (5 - 6 * 3) % 11)],
    _fit9 == [(3, 7)] and inv(2, 11) == 6 and (6 * 6) % 11 == 3 and (5 - 3 * 3) % 11 == 7 and lcg(3, 7, 11, 3, 2) == [5, 0] and lcg(6, 9, 11, 3, 2) == [5, 6] and lcg(4, 4, 11, 3, 2) == [5, 2] and lcg(3, 4, 11, 3, 1) == [2])
key(QB, 10, '$100$ fair bits are drawn. Which statement is correct?', 'Exactly $50$ ones has probability about $0.08$',
    ['Exactly $50$ ones has probability $\\frac{1}{2}$', 'The number of ones is certain to lie from $40$ to $60$', 'The string $0101\\ldots01$ is more likely than the string of $100$ zeros'],
    rnd(F(choose(100, 50), 2 ** 100), 2) == '0.08' and bin_tail(100, 40, 60) < 1 and F(choose(100, 50), 2 ** 100) < F(1, 2))
for qid, qs in C.QUIZ.items():
    for i, q_ in enumerate(qs):
        A(not re.search(r'\b(first|second|third|fourth|last) (option|choice|answer)|\boption [A-D]\b|\b[Cc]hoice [A-D]\b', q_['exp']), '%s q%d: the explanation names an option by its position, and the options are shuffled' % (qid, i + 1))
        A(q_['ref'] == {'qa': ['tab 1'] * 3 + ['tab 2'] * 3 + ['tab 3'] * 2 + ['tab 4'] * 2, 'qb': ['tab 1'] * 2 + ['tab 2'] * 2 + ['tab 3'] * 3 + ['tab 4'] * 3}[qid][i],
          '%s q%d: the tab to review is the tab that teaches it' % (qid, i + 1))

# ───────── 8. theorems and stated facts, by brute force on small cases ─────────
claims = 0
def THM(cond, what):
    global claims
    claims += 1
    A(cond, 'brute force: ' + what)
if not os.environ.get('NT10_FAST'):
    R_ = range
    # Theorem 1: (A) bounds, (B) complement, (C) addition, (D) union bound, for every event of a small experiment
    THM(all(0 <= F(len(a_), 5) <= 1 for a_ in _S5), 'Theorem 1 (A) for every event among 5 outcomes')
    THM(all(F(5 - len(a_), 5) == 1 - F(len(a_), 5) and len(frozenset(R_(5)) - a_) == 5 - len(a_) for a_ in _S5), 'Theorem 1 (B) for every event among 5 outcomes')
    THM(_ADD, 'Theorem 1 (C): the counts add exactly when the two events share no outcome (every pair of events among 5 outcomes)')
    THM(_UNION and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _S5 for b_ in _S5), 'Theorem 1 (D) for every three events among 4 outcomes, and the bound is not always an equality')
    # Theorem 2: (A) N^k sequences; (B) the count of sequences with draw i in S_i is the product of the sizes
    THM(all(len(set(itertools.product(R_(N_), repeat=k_))) == N_ ** k_ for N_ in R_(1, 6) for k_ in R_(1, 5)), 'Theorem 2 (A): N^k sequences')
    _S3 = subsets(3)
    THM(all(sum(1 for s_ in itertools.product(R_(3), repeat=3) if s_[0] in a_ and s_[1] in b_ and s_[2] in c_) == len(a_) * len(b_) * len(c_) for a_ in _S3 for b_ in _S3 for c_ in _S3)
        and all(sum(1 for s_ in itertools.product(R_(5), repeat=2) if s_[0] in a_ and s_[1] in b_) == len(a_) * len(b_) for a_ in _S5 for b_ in _S5),
        'Theorem 2 (B): the sequences with every draw in its allowed set are counted by the product of the sizes')
    THM(F(sum(1 for s_ in itertools.product(R_(55), repeat=2) if g(s_[0], 55) == 1 == g(s_[1], 55)), 55 ** 2) == F(64, 121), 'the example of Theorem 2: two draws modulo 55')
    # at least one success: 1 - (1 - p)^t <= t p, and the average number of tries is 1 / p
    THM(all(1 - (1 - F(1, d_)) ** t_ <= t_ * F(1, d_) for d_ in R_(1, 40) for t_ in R_(0, 30)), 'at least one success in t tries has probability at most t p')
    THM(all(abs(sum(t_ * p_ * (1 - p_) ** (t_ - 1) for t_ in R_(1, 40000)) - 1 / p_) < 1e-6 for p_ in (1 / 2, 1 / 6, 1 / 10, 1 / 355)), 'the average number of tries up to the first success is 1 / p')
    THM(rnd(1 - (1 - 1 / 10 ** 7) ** 10 ** 7, 3) == '0.632' and all(1 - (1 - F(1, N_)) ** N_ > F(63, 100) for N_ in R_(1, 400)), 'N tries at 1/N each succeed with probability about 0.63, not 1')
    # Theorem 3: every placement of k objects in N boxes
    for N_ in R_(1, 5):
        for k_ in R_(0, 8 if N_ < 4 else 7):
            mx = [max(c_) for c_ in placements(k_, N_)]
            THM(min(mx) == ceil_div(k_, N_) and (k_ <= N_ or min(mx) >= 2), 'Theorem 3 for %d objects in %d boxes: the fullest box holds at least the ceiling, and some placement holds exactly that' % (k_, N_))
    THM(all(ceil_div(a_, b_) == -((-a_) // b_) == math.ceil(F(a_, b_)) for a_ in R_(0, 300) for b_ in R_(1, 40)), 'the ceiling used by the checker')
    # Theorem 4: every rule from M inputs to N fingerprints
    THM(all(max(h_.count(v) for v in R_(N_)) >= ceil_div(M_, N_) and (M_ <= N_ or len(set(h_)) < M_) for N_ in R_(1, 5) for M_ in R_(1, 7) for h_ in itertools.product(R_(N_), repeat=M_)),
        'Theorem 4 for every rule from M inputs to N fingerprints (M up to 6, N up to 4)')
    THM(len(all_words(2)) == 676 and len(_TOY2) == 101 and _TOY2[51] == ['CN', 'ER', 'FY', 'HS', 'NO', 'VA', 'XC'] and max(len(v) for v in _TOY2.values()) >= 7
        and max(_TOY3.values()) >= ceil_div(26 ** 3, 101) == 175, 'the toy hash: the seven two-letter words with the fingerprint 51, and the three-letter count')
    # Theorem 5: (A) the count of sequences without a repeat, (B) the product, (C) the complement
    for N_ in R_(1, 7):
        for k_ in R_(1, 6 if N_ < 6 else 5):
            cnt = sum(1 for s_ in itertools.product(R_(N_), repeat=k_) if len(set(s_)) == k_)
            prod_ = 1
            for j_ in R_(k_):
                prod_ *= (N_ - j_)
            pb = F(1)
            for j_ in R_(1, k_):
                pb *= 1 - F(j_, N_)
            THM(cnt == max(prod_, 0) == math.perm(N_, k_) and (k_ <= N_ or cnt == 0) and F(cnt, N_ ** k_) == (pb if k_ <= N_ else 0) == pdiff(N_, k_) and prep_(N_, k_) == 1 - F(cnt, N_ ** k_),
                'Theorem 5 for %d draws from %d values' % (k_, N_))
    # Theorem 6 (the pair bound) and Theorem 7 (the exponential bound), with exact fractions
    THM(all(prep_(N_, k_) <= F(k_ * (k_ - 1), 2 * N_) for N_ in R_(1, 61) for k_ in R_(2, N_ + 4)), 'Theorem 6 for N up to 60 and k up to N + 3')
    THM(all(k_ * k_ > N_ or prep_(N_, k_) < F(1, 2) for N_ in R_(1, 400) for k_ in R_(1, 22)), 'the square root of N draws or fewer give a repeat with probability below 1/2')
    THM(all(float(pdiff(N_, k_)) <= math.exp(-k_ * (k_ - 1) / (2 * N_)) + 1e-15 for N_ in R_(1, 121) for k_ in R_(1, N_ + 4)), 'Theorem 7 (A) for N up to 120 and k up to N + 3')
    THM(all(1 - x_ / 100 <= math.exp(-x_ / 100) for x_ in R_(0, 2000)) and abs(math.sqrt(2 * math.log(2)) - 1.18) < 0.005, '1 - x is at most e^(-x) for x from 0 to 20, and the constant 1.18')
    THM(all(prep_(N_, krule(N_)) >= F(1, 2) for N_ in list(R_(1, 500)) + [1000, 5000, 65536]), 'Theorem 7 (B): once k(k - 1) is at least 2 N ln 2, a repeat has probability at least 1/2')
    THM([(N_, khalf(N_), krule(N_)) for N_ in (101, 365, 1000, 65536)] == [(101, 13, 13), (365, 23, 23), (1000, 38, 38), (65536, 302, 302)], 'the smallest k for an even chance, exact and by Theorem 7 (B)')
    # Theorem 8: every linear congruential generator with a small modulus
    _t8 = True; _same = True; _seen_many = 0
    for m_ in R_(2, 25):
        for a_ in R_(m_):
            for c_ in R_(m_):
                for x0 in R_(m_):
                    x1 = (a_ * x0 + c_) % m_; x2 = (a_ * x1 + c_) % m_
                    if g((x1 - x0) % m_, m_) == 1:
                        iv = inv((x1 - x0) % m_, m_)
                        if ((x2 - x1) * iv) % m_ != a_ or (x1 - a_ * x0) % m_ != c_:
                            _t8 = False
                    elif m_ <= 12:
                        fits = lcg_fit(m_, x0, x1, x2); _seen_many += len(fits) > 1
                        if len({tuple(lcg(fa, fc_, m_, x2, 6)) for fa, fc_ in fits}) != 1 or (a_, c_) not in fits:
                            _same = False
    THM(_t8, 'Theorem 8 for every generator with a modulus up to 24: the formulas return a and c')
    THM(all(lcg_fit(m_, x0, (a_ * x0 + c_) % m_, (a_ * ((a_ * x0 + c_) % m_) + c_) % m_) == [(a_, c_)] for m_ in (7, 10, 11) for a_ in R_(m_) for c_ in R_(m_) for x0 in R_(m_)
            if g(((a_ * x0 + c_) % m_ - x0) % m_, m_) == 1), 'Theorem 8: when the condition holds, a search finds no second pair (moduli 7, 10 and 11)')
    THM(_same and _seen_many > 100, 'when the condition of Theorem 8 fails, every pair that fits predicts the same later outputs (moduli up to 12)')
    THM(order(12, 101) == 100 and cycle_len(lambda x: (12 * x + 5) % 101, 10) == 100 and (12 * 73 + 5) % 101 == 73 and [x for x in R_(101) if (12 * x + 5) % 101 == x] == [73]
        and all(cycle_len(lambda x: (12 * x + 5) % 101, s_) == 100 for s_ in R_(101) if s_ != 73), 'the toy generator: one fixed state, and a cycle through the other 100')
    # Theorem 9: squaring on the unit squares, for every pair of primes that are 3 modulo 4 with a product below 1000
    _p3 = [p_ for p_ in R_(3, 80) if is_prime(p_) and p_ % 4 == 3]
    _t9 = True; _n9 = 0
    for p_ in _p3:
        for q_ in _p3:
            if p_ < q_ and p_ * q_ < 1000:
                n_ = p_ * q_; U = unit_squares(n_); _n9 += 1
                if sorted((z_ * z_) % n_ for z_ in U) != U or len(U) != (p_ - 1) * (q_ - 1) // 4:
                    _t9 = False
                if any(len([y_ for y_ in R_(n_) if (y_ * y_) % n_ == x_]) != 4 for x_ in U[:12]):
                    _t9 = False
    THM(_t9 and _n9 >= 15, 'Theorem 9 for every n = pq below 1000 with both primes 3 modulo 4: squaring sends the unit squares onto themselves one-to-one, and each has four square roots')
    THM(sorted((z_ * z_) % 65 for z_ in unit_squares(65)) != unit_squares(65), 'the condition of Theorem 9 matters: for n = 5 * 13 squaring is not one-to-one on the unit squares')
    THM([y_ for y_ in R_(253) if (y_ * y_) % 253 == 81] == [9, 101, 152, 244] and [y_ for y_ in (9, 101, 152, 244) if y_ in unit_squares(253)] == [9], 'the example of Theorem 9 modulo 253')
    # the cube map of the toy hash is undone by the power 67
    THM(sorted(mpow(y_, 3, 101) for y_ in R_(101)) == list(R_(101)) and all(mpow(mpow(y_, 3, 101), 67, 101) == y_ for y_ in R_(101)) and (3 * 67) % 100 == 1, 'cubing modulo 101 is one-to-one, and the power 67 undoes it')
    A(claims >= 80, 'only %d brute-force checks ran (expected at least 80)' % claims)

# ───────── 9. cheat-sheet figures: every label, figure by figure and in order, rebuilt from the numbers ─────────
def fig_labels(svg):
    out = []
    for t in re.findall(r'<text[^>]*>(.*?)</text>', svg, flags=re.S):
        t = re.sub(r'<tspan dy="-4"[^>]*>(.*?)</tspan>', r'^{\1}', t)
        t = re.sub(r'<tspan dy="3"[^>]*>(.*?)</tspan>', r'_{\1}', t)
        t = re.sub(r'<tspan dy="-?\d+"[^>]*>(.*?)</tspan>', r'\1', t)
        out.append(_html.unescape(re.sub(r'<[^>]+>', '', t)))
    return out
SVGS = re.findall(r'<svg.*?</svg>', body_top, flags=re.S)
FIGS = [fig_labels(f_) for f_ in SVGS]
S_ = lambda L: [str(v) for v in L]
def _grid_labels(m, n):
    """Column headings, then each row: its heading and the numbers in its cells."""
    out = S_(range(n))
    for r in range(m):
        out.append(str(r))
        out += [str(x) for s_ in range(n) for x in range(m * n) if (x % m, x % n) == (r, s_)]
    return out
_c55 = len(cop(55))
_m5, _m11 = len([x for x in range(55) if x % 5 == 0]), len([x for x in range(55) if x % 11 == 0])
_p1 = F(_c55, 55)
_st = toy_steps('NO')
_c10 = [choose(10, j_) for j_ in range(11)]
_sq = [10] + lcg(12, 5, 101, 10, 3)
_d0, _d1 = _sq[1] - _sq[0], _sq[2] - _sq[1]
def _fr(v):
    return '%d/%d' % (v.numerator, v.denominator)
FIG_WANT = [
    ['the 55 outcomes: row x mod 5, column x mod 11'] + _grid_labels(5, 11)
    + ['%d outcomes are coprime to 55' % _c55, '%d share a factor with 55 (row 0, column 0)' % (55 - _c55), 'P(coprime) = %d/55 = %s' % (_c55, _fr(_p1))],
    ['three rules', 'complement', 'P(not A) = 1 − P(A)', 'addition: A and B share no outcome', 'P(A or B) = P(A) + P(B)', 'union bound: in every case', 'P(A or B) ≤ P(A) + P(B)',
     'from 0 to 54: %d multiples of 5, %d of 11,' % (_m5, _m11), 'together %d, not %d: they share 0' % (55 - _c55, _m5 + _m11)],
    ['two draws from 0 to 54', _fr(_p1), 'draw 1 coprime', _fr(_p1), 'draw 2 coprime', _fr(_p1 * _p1), 'both coprime', '×', '=',
     '55^{2} = %d sequences, %d^{2} = %d in the event' % (55 ** 2, _c55, _c55 ** 2), '1 − %s = %s' % (_fr(_p1 * _p1), _fr(1 - _p1 * _p1)), 'the chance that at least one draw', 'shares a factor with 55'],
    ['the toy hash T: a word in, a fingerprint out', 'NO', 'T', str(toy('NO')), 'start with h = 7', 'N is %d: (%d + %d)^{3} = %d ≡ %d' % (_st[0][1], _st[0][2], _st[0][1], _st[0][4], _st[0][5]),
     'O is %d: (%d + %d)^{3} = %s ≡ %d' % (_st[1][1], _st[1][2], _st[1][1], '{:,}'.format(_st[1][4]), _st[1][5]), 'both modulo 101', 'T(NO) = %d' % toy('NO')],
    ['5 objects in 4 boxes', 'some box holds at least two', '⌈5/4⌉ = %d' % ceil_div(5, 4), 'k objects in N boxes:', 'some box holds at least ⌈k/N⌉'],
    ['seven words, one fingerprint'] + _TOY2[toy('NO')] + [str(toy('NO')), '%d two-letter words, 101 fingerprints:' % 26 ** 2, 'at least ⌈%d/101⌉ = %d share one' % (26 ** 2, ceil_div(26 ** 2, 101))],
    ['P(a repeat) among k draws, N = 365', '0', '1/2', '1', '0', '10', '40', '60', str(khalf(365)), 'k', 'k = %d: about %s' % (khalf(365), rnd(prep_(365, khalf(365)), 4))],
    ['count pairs, not draws', '6 draws', '%d pairs' % npairs(6), '23 draws', '%d pairs' % npairs(23), 'k draws', 'k(k − 1)/2 pairs', 'every pair can match'],
    ['draws for an even chance of a repeat', 'N = 365', '', 'k = %d' % khalf(365), 'N = 1,000,000', '', 'k = %d' % khalf(10 ** 6), 'N = 2^{256}', '', 'k near 2^{%d}' % (256 // 2), 'about 1.18 × √N draws,', 'far fewer than N'],
    ['strings of 10 bits, by number of ones'] + [x for j_ in range(11) for x in (str(_c10[j_]), str(j_))] + ['each of the %d strings is equally likely' % 2 ** 10, 'many strings have a count near 5'],
    ['two tests on 100 bits', 'ones', 'changes', 'accepted', '40 to 60', '40 to 59', 'pattern 0101...', '%d ✓' % sum(_altb), '%d ✗' % nchanges(_altb), 'toy generator', '%d ✓' % sum(_lcgb), '%d ✓' % nchanges(_lcgb),
     'the toy generator passes both tests,', 'and three outputs predict the rest'],
    ['x_{i+1} = (12 x_{i} + 5) mod 101'] + S_(_sq) + ['from %d, %d, %d alone:' % tuple(_sq[:3]), '%d − %d ≡ a · (%d − %d), so %d ≡ %da' % (_sq[2], _sq[1], _sq[1], _sq[0], _d1, _d0),
     'a ≡ %d · %d ≡ %d   (%d is the inverse of %d)' % (_d1, inv(_d0, 101), (_d1 * inv(_d0, 101)) % 101, inv(_d0, 101), _d0), 'c ≡ %d − %d · %d ≡ %d   (all modulo 101)' % (_sq[1], 12, _sq[0], (_sq[1] - 12 * _sq[0]) % 101),
     'the next output must be %d' % _sq[3]],
]
A(len(FIGS) == len(FIG_WANT) == 12, 'twelve cheat-sheet figures')
for i_, (got, want) in enumerate(zip(FIGS, FIG_WANT)):
    A(got == want, 'cheat-sheet figure %d: its labels are not what the numbers give: %s' % (i_ + 1, [(a_, b_) for a_, b_ in zip(got, want) if a_ != b_][:3] or (len(got), len(want))))
A(40 <= sum(_altb) <= 60 and not (40 <= nchanges(_altb) <= 59) and 40 <= sum(_lcgb) <= 60 and 40 <= nchanges(_lcgb) <= 59 and _c55 + (55 - _c55) == 55 and 55 - _c55 == _m5 + _m11 - 1 and _c10[5] == max(_c10)
  and lcg_fit(101, 10, 24, 91) == [(12, 5)] and khalf(10 ** 6) == 1178 and len(_TOY2[51]) == 7 and max(max(c_) for c_ in _PL54) >= 2 and npairs(6) == 15,
  'the fixed numbers in the figure labels, and the marks in the figure of the two tests')
# the curve of figure 7 and the bars of figure 10 are drawn from the same numbers
_pts = [tuple(float(v) for v in p_.split(',')) for p_ in re.search(r'<polyline points="([^"]*)"', SVGS[6]).group(1).split()]
A(len(_pts) == 61 and all(abs(x_ - (34 + 170 * k_ / 60)) < 0.06 and abs(y_ - (112 - 86 * float(prep_(365, k_)))) < 0.06 for k_, (x_, y_) in enumerate(_pts)),
  'figure 7: the curve passes through P(a repeat) for k = 0 to 60 with N = 365')
_bars = [(float(a_), float(b_)) for a_, b_ in re.findall(r'<rect x="[\d.]+" y="([\d.]+)" width="14" height="([\d.]+)"', SVGS[9])]
A(len(_bars) == 11 and all(abs(h_ - max(78 * c_ / 252, 0.8)) < 0.06 and abs(y_ - (110 - 78 * c_ / 252)) < 0.06 for (y_, h_), c_ in zip(_bars, _c10)), 'figure 10: the bars have the heights of the counts 1, 10, 45, ..., 1')

# ───────── 9b. the numbers the page's script uses are the numbers the sheet states ─────────
js = re.sub(r'/\*.*?\*/', ' ', appjs, flags=re.S)
A('var TH_START = 7, TH_MOD = 101;' in js and toy('') == 7, 'the script starts the toy hash at 7 and reduces modulo 101')
A('var LCG = { a: 12, c: 5, m: 101 };' in js and lcg(12, 5, 101, 10, 1) == [24], 'the script uses the toy generator of the sheet')
A('ok1 = ones >= 40 && ones <= 60, ok2 = ch >= 40 && ch <= 59' in js, 'the script accepts 40 to 60 ones and 40 to 59 changes')
A("r() / 4294967296 < 0.6 ? 1 : 0" in js and js.count('i < 100; i++') >= 3, 'the biased source gives a one with probability 0.6, and each source gives 100 bits')
LIMITS = {'rd-n': (2, 9999, 55), 'rd-k': (1, 3, 1), 'bd-n': (2, 1000000, 365), 'bd-k': (1, 2000, 23), 'bt-seed': (0, 9999, 2026), 'pg-m': (2, 9999, 101)}
for id_, (lo_, hi_, dflt_) in LIMITS.items():
    A(("clampInt(byId('%s').value, %d, %d, %d)" % (id_, lo_, hi_, dflt_)) in js and re.search(r'<input type="number" id="%s" min="%d" max="%d" value="%d" ' % (id_, lo_, hi_, dflt_), tabs_a + tabs_b),
      'the box %s takes %d to %d and starts at %d, in the script and in the page' % (id_, lo_, hi_, dflt_))
A("clampInt(byId('pg-' + i).value, 0, pg.m - 1, 0)" in js and len(re.findall(r'<input type="number" id="pg-[012]" min="0" max="9998" value="(?:10|24|91)" ', tabs_b)) == 3, 'the three outputs are limited to 0 to m - 1')
A(".replace(/[^A-Z]/g, '').slice(0, 8)" in js and 'id="th-w" maxlength="8" value="NO"' in tabs_a, 'the toy hash box takes up to eight letters and starts with NO')
A('byId(\'bt-seed\').value = rngInt(10000)' in js and 9999 + 1 == 10000, '"New seed" picks one of the 10,000 seeds the box allows')
A("fmt(17576) + ' three-letter words, '" in js and 26 ** 3 == 17576 and 'at least 7 two-letter words and by at least 175 three-letter words' in js and ceil_div(676, 101) == 7 and ceil_div(17576, 101) == 175,
  'the toy hash box quotes the counts of Theorem 4')
A(js.count('t < 1000; t++') + js.count('t <= 1000; t++') == 2 and (tabs_a + tabs_b).count('Run 1,000 trials<') == 2, 'each "Run 1,000 trials" button runs 1000 trials')
PRESETS = re.findall(r'onclick="(rdSet|thSet|bdSet|pgSet)\(([^)]*)\)">([^<]*)<', tabs_a + tabs_b)
_pw = {'rdSet': [('55, 1', 'n = 55, one draw'), ('55, 2', 'n = 55, two draws'), ('2021, 1', 'n = 2021'), ('30, 3', 'n = 30, three draws'), ('101, 1', 'n = 101')],
       'thSet': [("'%s'" % w_, w_) for w_ in ('NO', 'ON', 'NOW', 'ER', 'KEY', 'PRIME')],
       'bdSet': [('365, 23', 'birthdays: 365, 23'), ('101, 13', 'toy hash: 101, 13'), ('365, 40', '365, 40'), ('1000, 38', '1000, 38'), ('65536, 302', '65,536 and 302')],
       'pgSet': [('101, 10, 24, 91', '101: 10, 24, 91'), ('101, 29, 50, 100', '101: 29, 50, 100'), ('1000, 5, 112, 359', '1000: 5, 112, 359'), ('100, 10, 30, 70', '100: 10, 30, 70')]}
A(PRESETS == [(f_, a_, l_) for f_ in ('rdSet', 'thSet', 'bdSet', 'pgSet') for a_, l_ in _pw[f_]], 'the preset buttons carry the values their labels show')
A(khalf(101) == 13 and khalf(1000) == 38 and khalf(65536) == 302 and lcg_fit(101, 10, 24, 91) == [(12, 5)] and len(lcg_fit(101, 29, 50, 100)) == 1 and lcg_fit(1000, 5, 112, 359) == [(21, 7)]
  and g(30 - 10, 100) > 1 and len(lcg_fit(100, 10, 30, 70)) > 1 and toy('NO') == toy('ER') and toy('NO') != toy('ON'),
  'the presets show what the notes say: the smallest k for an even chance, generators that Theorem 8 reveals, and a last preset where the theorem does not apply')

# ───────── 10d. numbered references name the right thing ─────────
# "Theorem 4", "Sheet 9" and "tab 2" are labels: the scanner cannot tell whether the number is the right one. Each
# reference below is listed with the thing it has to point at (each line was read on 2026-12-22). The titles are read
# from the page, so a renumbered theorem, tab or sheet turns every stale reference into a failure, and a reference
# that is not listed fails too.
THM_TITLE = {int(n_): t.strip() for n_, t in re.findall(r'fc-title">Theorem (\d): ([^<]*)<', tabs_a + tabs_b)}
TAB_TITLE = {int(n_): t for n_, t in re.findall(r"switchTab\('t\d', this\)\">(\d) ([^<]*)<", body_top)}
SER_TITLE = {int(n_): _html.unescape(t) for n_, t in re.findall(r'class="rm-chip[^"]*"><b>(\d+)</b>([^<]*)<', body_top)}
REF_NAME = {
    'T': (THM_TITLE, {'rules': 'the rules for probabilities', 'product': 'the product rule for repeated draws', 'pigeon': 'the pigeonhole principle', 'hashcol': 'every hash function has collisions',
                      'bday': 'the birthday formula', 'pair': 'the pair bound', 'exp': 'the exponential bound', 'lcg': 'three outputs reveal a linear congruential generator',
                      'squares': 'squaring rearranges the unit squares'}),
    'B': (TAB_TITLE, {'count': 'Probability by Counting', 'hash': 'Hash Functions and Pigeonholes', 'bday': 'The Birthday Problem', 'bits': 'Random Bits and Generators', 'w': 'Worked Examples'}),
    'S': (SER_TITLE, {'mod': 'Modular Arithmetic', 'gcd': 'GCD and Euclid', 'bez': 'Bézout', 'primes': 'Primes', 'inv': 'Inverses, Prime Moduli', 'phi': "Euler's Totient",
                      'fermat': 'Fermat and Euler', 'crt': 'Chinese Remainder Theorem', 'rsa': 'RSA', 'prob': 'Side branch: Probability in Cryptography'}),
}
# titles in Sheets 1 to 9 that this sheet points at, as read in those sheets on 2026-12-22 (rechecked below when their sources sit beside this folder).
# Sheet 1 prints its Theorem 5 without a title: it says that there are exactly n distinct residue classes modulo n.
EXT_TITLE = {'1.T5': '', '1.T6': 'arithmetic with congruences',
             '5.T1': 'an inverse exists exactly when $\\gcd(a, n) = 1$', '5.T7': '$n$ is prime exactly when every nonzero class is a unit', '5.T8': 'modulo a prime, $x^2 \\equiv 1$ only for $x \\equiv \\pm 1$',
             '6.T4': '$\\varphi(pq) = (p - 1)(q - 1)$', '7.T2': "Fermat's little theorem",
             '8.T1': 'coprime moduli combine', '8.T2': 'the Chinese remainder theorem for two moduli', '8.T5': 'coprime to each factor means coprime to the product',
             '9.T3': 'one prime at a time', '9.T7': 'two moduli that share a prime'}
REFS = r'''
body_top.html | S1:mod S9:rsa | <p class="cs-intro">Sheets 1 to 9 were about exact arithmetic: congruences, inverses
body_top.html | S9:rsa | is a side branch about <strong>chance</strong>. Sheet 9 left two questions open. Keys are built from random
body_top.html | S9:rsa | 2.718$ is the base of the natural logarithm $\ln$. In Sheet 9 the letter $e$ was the public exponent. This sheet
body_top.html | E1.T5 E1.T6 E5.T1 E5.T7 E7.T2 E8.T1 E8.T2 E8.T5 E9.T3 E9.T7 S1:mod S5:inv S6:phi S7:fermat S8:crt S9:rsa | class="note-sm" style="margin:8px 0 0;"><strong>Used from Sheet 1:</strong> there are $n$ residue classes modulo $n$ (Theorem 5), and arithmetic with congruences (Theorem 6). <strong>Used from Sheet 5:</strong> an inverse modulo $n$ exists exactly when the GCD is $1$ (Theorem 1), and modulo a prime every nonzero class has one (Theorem 7). <strong>Used from Sheet 6:</strong> $\varphi(n)$ counts the units modulo $n$. <strong>Used from Sheet 7:</strong> Fermat's little theorem (Theorem 2). <strong>Used from Sheet 8:</strong> coprime moduli combine (Theorem 1), the Chinese remainder theorem (Theorem 2), and coprime to each factor means coprime to the product (Theorem 5). <strong>Used from Sheet 9:</strong> a power with exponent $1 + k(p - 1)$ returns the base modulo $p$ (Theorem 3), two moduli that share a prime (Theorem 7), and the second key, $n = 2021$.</p>
body_top.html | B1:count | likely, and the product rule for repeated draws. (tab 1)</li>
body_top.html | B2:hash | principle, and with it: a hash function has collisions. (tab 2)</li>
body_top.html | B3:bday | e^{-x}$ and $x$, where $x = \frac{k(k - 1)}{2N}$. (tab 3)</li>
body_top.html | B4:bits | one-to-one on the squares modulo a suitable $n = pq$. (tab 4)</li>
body_top.html | T7:exp | <li>Theorem 7 uses two facts from calculus: the derivative of
body_top.html | B4:bits | fast way to predict the bits of the generator in tab 4's extra depth would give a fast way to factor its
body_top.html | B4:bits | assumption about the source of the numbers, and tab 4 asks when it is justified.</p>
body_top.html | S5:inv | English</span>Three outputs and one inverse from Sheet 5 reveal the whole future of this generator. A generator
tabs_a.html | T1:rules T2:product S9:rsa | It proves the rules for combining probabilities (Theorem 1) and the product rule for repeated draws (Theorem 2), and it answers a question that Sheet 9 left open: how likely is a random message to share
tabs_a.html | S1:mod S9:rsa | probability question becomes a counting question, and Sheets 1 to 9 have already done much of the counting.</p>
tabs_a.html | B4:bits | <a href="#" onclick="goTab('t4'); return false;">Tab 4</a> asks what it takes for a computer to produce
tabs_a.html | B3:bday | one of them happens with probability at most $tp$. Tab 3 uses this with one event for every pair of draws.</div>
tabs_a.html | T2:product | <p class="fc-vars">By Theorem 2, all $t$ tries fail with probability $(1 - p)^t$.
tabs_a.html | S9:rsa | style="margin-top:8px;"><span class="gk">Given</span> Sheet 9 said that about one odd number in $355$ is prime
tabs_a.html | T2:product | <li>By Theorem 2, $t$ candidates are all composite with probability
tabs_a.html | S9:rsa | <h3>A question from Sheet 9: messages that share a factor with $n$</h3>
tabs_a.html | S9:rsa | <p>Sheet 9 needed two proofs that decryption works: a short
tabs_a.html | T2:product | <li><strong>Multiplying when the draws are not independent.</strong> Theorem 2 is about draws that can repeat a value. If the second
tabs_a.html | B3:bday | first, the second draw depends on the first, and tab 3 counts such sequences separately.</li>
tabs_a.html | T2:product | <li>By Theorem 2, both draws are coprime to $55$ with probability
tabs_a.html | S9:rsa | an input of any length into a short fingerprint. Sheet 9 said that a signature is computed from such a fingerprint.
tabs_a.html | T3:pigeon T4:hashcol B3:bday | function has two inputs with the same fingerprint (Theorems 3 and 4). Whether such a pair can be found is a different question, and tab 3 measures it.</p>
tabs_a.html | S9:rsa | section of this tab does that with the key from Sheet 9.</li>
tabs_a.html | S5:inv S9:rsa | class="gk">Key</span> Letters are numbered as in Sheets 5 and 9: A is $0$, B is $1$, and so on up to Z, which is
tabs_a.html | S9:rsa | argument that made RSA encryption one-to-one in Sheet 9, with one prime in place of two. So two different
tabs_a.html | B3:bday | fingerprint.</td><td>about $1.18\sqrt{N}$ tries for an even chance (tab 3)</td></tr>
tabs_a.html | E1.T5 S1:mod | integers. There are $n$ residue classes modulo $n$ (Sheet 1, Theorem 5), so two of the integers lie in the same class:
tabs_a.html | T3:pigeon | the objects and the fingerprints the boxes. Then Theorem 3 applies as it stands.</p></div></div>
tabs_a.html | T3:pigeon | are $M$ objects and $N$ boxes with $M &gt; N$. By Theorem 3 (A), some box holds two inputs. They are different
tabs_a.html | T3:pigeon | class="step-num">3</div><div class="step-body"><p><strong>(B).</strong> By Theorem 3 (B), some box holds at least $\left\lceil \frac{M}{N}
tabs_a.html | T4:hashcol | style="margin-bottom:0;"><strong>Exists is not the same as found.</strong> Theorem 4 proves that collisions exist. It gives no method
tabs_a.html | B3:bday | <a href="#" onclick="goTab('t3'); return false;">tab 3</a> shows that $13$ random words already contain
tabs_a.html | E9.T3 S9:rsa | undone.</strong> Since $3 \cdot 67 = 201 = 1 + 2 \cdot 100$, Sheet 9, Theorem 3 with the prime $101$ gives, for every integer $y$,
tabs_a.html | S7:fermat | <li>Compute $51^{67}$ modulo $101$ by square and multiply (Sheet 7). $67 = 64 + 2 + 1$, so three rows are used.</li>
tabs_a.html | S9:rsa | class="givens"><span class="gk">Key</span> The second key of Sheet 9: $n = 2021$, public exponent $17$, private exponent
tabs_a.html | S9:rsa | <p>Sheet 9 signed a message $m$ below $n$ by raising it to
tabs_a.html | S9:rsa | \bmod 2021 = 432$ by square and multiply, as in Sheet 9.</li>
tabs_a.html | S9:rsa | before they raise it to the private exponent, as Sheet 9 said. This example leaves the padding out.</p>
tabs_a.html | B3:bday | resistant, and the reason its fingerprints must be long. Tab 3 shows how long.</p>
tabs_a.html | T4:hashcol | good hash function to have no collisions.</strong> Theorem 4 rules that out for every hash function. What a good
tabs_a.html | T4:hashcol | are the $101$ fingerprints. Since $102 &gt; 101$, Theorem 4 (A) gives two words with the same fingerprint.</li>
tabs_b.html | T4:hashcol | <p>Theorem 4 says that collisions exist. This tab asks how many
tabs_b.html | T5:bday T6:pair T7:exp | its square root. The tab proves the exact formula (Theorem 5) and two bounds that are easier to use (Theorems 6 and 7). The same computation says how long a fingerprint
tabs_b.html | S9:rsa | be, and it sheds light on a study of RSA keys that Sheet 9 mentioned.</p>
tabs_b.html | T3:pigeon | repeat is certain, by the pigeonhole principle (Theorem 3). The question is what happens in between.</p>
tabs_b.html | T2:product | the sequences without a repeat as in the proof of Theorem 2. The difference is that each draw has one choice
tabs_b.html | T2:product | class="step-num">3</div><div class="step-body"><p><strong>(B).</strong> By Theorem 2 (A) there are $N^k$ equally likely sequences. Divide
tabs_b.html | T1:rules | values are not all different. So the complement rule, Theorem 1 (B), gives (C).</p></div></div>
tabs_b.html | T2:product | class="step-body"><p><strong>One pair.</strong> Fix a value $v$. By Theorem 2 (B), draws $i$ and $j$ both give $v$ with probability
tabs_b.html | T1:rules | at least one of the events $M_{ij}$ happens. By Theorem 1 (D), the probability is at most the sum of the $\frac{k(k
tabs_b.html | T5:bday | class="step-body"><p><strong>The case $k \le N$.</strong> By Theorem 5 (B), $P(\text{all different})$ is the product of
tabs_b.html | T5:bday | class="step-body"><p><strong>The case $k &gt; N$.</strong> By Theorem 5 (A), $P(\text{all different}) = 0$, and $0$ is below
tabs_b.html | T6:pair T7:exp | - 1)}{2N}$, the number of pairs divided by $N$. Theorems 6 and 7 say $$1 - e^{-x} \le P(\text{at least one repeat})
tabs_b.html | T7:exp | <li><strong>About $1.18\sqrt{N}$ draws are enough.</strong> By Theorem 7 (B) it is enough that $k(k - 1) \ge 2N \ln 2$. Since
tabs_b.html | T6:pair | \le \sqrt{N}$, then $k(k - 1) &lt; k^2 \le N$, and Theorem 6 gives $P(\text{a repeat}) \le \frac{k(k - 1)}{2N}
tabs_b.html | T7:exp | <p>In all five rows the smallest $k$ that Theorem 7 (B) accepts is also the true smallest $k$. The rough
tabs_b.html | T5:bday | ten fingerprints as independent uniform draws. By Theorem 5, ten draws from $101$ values contain a repeat with
tabs_b.html | E9.T7 S9:rsa | <p>Sheet 9, Theorem 7 showed that two RSA moduli with a shared prime are
tabs_b.html | T6:pair | <li>By Theorem 6, the probability that any two of these primes are
tabs_b.html | S9:rsa | not happen in practice. Yet the 2012 study that Sheet 9 cited found shared primes in keys that were in use
tabs_b.html | B4:bits | those keys: their primes were not uniform draws. Tab 4 takes up where such draws come from.</p>
tabs_b.html | T6:pair | <li>Upper bound, by Theorem 6: $P(\text{a collision}) \le 0.7723$.</li>
tabs_b.html | T7:exp | <li>Lower bound, by Theorem 7: $P(\text{a collision}) \ge 1 - e^{-x} \approx 0.5380$.</li>
tabs_b.html | T5:bday | <li>Check against the exact value from Theorem 5: about $0.5535$, which lies between the two bounds.</li>
tabs_b.html | T8:lcg | generator gives itself away after three outputs (Theorem 8). It ends with what a generator for cryptography
tabs_b.html | S9:rsa | of the required size that pass a primality test (Sheet 9).</li>
tabs_b.html | S9:rsa | <li><strong>Padding.</strong> Sheet 9 fixed the weaknesses of the bare formula by adding
tabs_b.html | B1:count | succeeds with probability $\frac{1}{N}$".</strong> Tab 1 found that $10^{18}$ guesses at a key of $128$ fair
tabs_b.html | T2:product | <p>By Theorem 2 with $N = 2$, there are $2^k$ strings of $k$ fair
tabs_b.html | T8:lcg | ones</td><td>passes: $50$ changes</td><td>Yes, by Theorem 8.</td></tr>
tabs_b.html | T8:lcg | x_i + c) \bmod m$. The page finds $a$ and $c$ by Theorem 8 and lists the next five outputs. The last preset
tabs_b.html | E1.T6 S1:mod | class="step-body"><p><strong>Subtract.</strong> Congruences can be subtracted (Sheet 1, Theorem 6): $x_2 - x_1 \equiv a\,(x_1 - x_0) \pmod m$.</p></div></div>
tabs_b.html | E5.T1 S5:inv | the number $x_1 - x_0$ has an inverse modulo $m$ (Sheet 5, Theorem 1). Multiply both sides of step 2 by it. Modulo $m$:
tabs_b.html | S7:fermat | positive exponent $t$ with $12^t \equiv 1 \pmod{101}$ (Sheet 7).</div>
tabs_b.html | S7:fermat | of $12$ modulo $101$. That order divides $100$ (Sheet 7), so it is $100$ unless it divides $50$ or $20$.
tabs_b.html | T8:lcg | repeats. A long period is necessary for a generator. Theorem 8 shows that it is far from enough.</p>
tabs_b.html | E9.T7 B3:bday S9:rsa | those moduli shared a prime with another modulus (Sheet 9, Theorem 7). Tab 3 showed that uniform draws would not produce a single
tabs_b.html | S9:rsa | proposed a generator built from the arithmetic of Sheet 9. Start with $x_0 = s^2 \bmod n$. At each step, square:
tabs_b.html | S8:crt | squares modulo $p$ cannot have the same square. Sheet 8 carries this from the two primes to $n$, and a count
tabs_b.html | E7.T2 S7:fermat | -1$. But $p \nmid w$, so Fermat's little theorem (Sheet 7, Theorem 2) gives $w^{p - 1} \equiv 1$. Then $1 \equiv -1 \pmod
tabs_b.html | E5.T8 S5:inv | so $u\,v^{-1} \equiv 1$ or $u\,v^{-1} \equiv -1$ (Sheet 5, Theorem 8). The quotient of two nonzero squares is a square,
tabs_b.html | E8.T1 S8:crt | $\gcd(p, q) = 1$, this gives $u \equiv v \pmod n$ (Sheet 8, Theorem 1). So squaring sends different unit squares to different
tabs_b.html | T3:pigeon | than there are objects, and two would share a box (Theorem 3). So every $x$ is reached, and by step 3 it is reached
tabs_b.html | S1:mod S9:rsa | <p>Sheets 1 to 9 and this sheet answer different questions about
tabs_b.html | S1:mod S9:rsa | <tr><th>Compare</th><th>Sheets 1 to 9: algebra</th><th>This sheet: probability</th></tr>
tabs_b.html | S9:rsa | style="margin-bottom:0;">A cryptosystem needs both. The algebra of Sheet 9 is correct for every key, and it protected nothing
tabs_b.html | T8:lcg | <li><strong>Forgetting the condition of Theorem 8.</strong> Check $\gcd(x_1 - x_0, m) = 1$ before
tabs_b.html | T8:lcg | does not divide $21$, so $\gcd(21, 101) = 1$ and Theorem 8 applies.</li>
tabs_b.html | B1:count | built on squaring. Examples 1 to 3 use the rules of tab 1, Examples 4 and 5 use pigeonholes, Examples 6 and
tabs_b.html | T1:rules | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 1</span>
tabs_b.html | E6.T4 S6:phi | are counted by $\varphi(77) = 6 \cdot 10 = 60$ (Sheet 6, Theorem 4).</li>
tabs_b.html | B1:count | $17 = 7 + 11 - 1$ is the formula $p + q - 1$ of tab 1.</p></div>
tabs_b.html | T2:product | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 2</span>
tabs_b.html | T2:product | <li>By Theorem 2, all three draws are coprime to $55$ with probability
tabs_b.html | T3:pigeon | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 3</span>
tabs_b.html | E1.T5 S1:mod | boxes are the $11$ residue classes modulo $11$ (Sheet 1, Theorem 5). Each integer goes in the box of its class.</li>
tabs_b.html | T3:pigeon | $12$ objects and $11$ boxes, and $12 &gt; 11$. By Theorem 3 (A), two of the integers are in the same class.
tabs_b.html | T3:pigeon | boxes are the $7$ residue classes modulo $7$. By Theorem 3 (B), some class holds at least $\left\lceil \frac{30}{7}
tabs_b.html | T4:hashcol | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 4</span>
tabs_b.html | T4:hashcol | <li>By Theorem 4 (B), some fingerprint belongs to at least $175$
tabs_b.html | T5:bday | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 5</span>
tabs_b.html | T6:pair T7:exp | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorems 6 and 7</span>
tabs_b.html | T6:pair | <li>By Theorem 6, $P(\text{a repeat}) \le 0.0271$.</li>
tabs_b.html | T7:exp | <li>By Theorem 7, $P(\text{a repeat}) \ge 1 - e^{-0.0271} \approx
tabs_b.html | T8:lcg | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 8</span>
tabs_b.html | T8:lcg | nonzero remainder is $1$, so $\gcd(107, 1000) = 1$ and Theorem 8 applies.</li>
tabs_b.html | S3:bez | of $107$ modulo $1000$ with the extended table of Sheet 3.</li>
tabs_b.html | T9:squares | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 9</span>
tabs_b.html | B4:bits | <p>Run the generator of tab 4's extra depth with $p = 7$, $q = 19$ and the seed
tabs_b.html | T9:squares | four square roots: $2$, $40$, $93$ and $131$. By Theorem 9, exactly one of them is a unit square. It is $93$,
practice.html | S1:mod S8:crt | <p><strong>This sheet completes the series.</strong> Sheets 1 to 8 built modular arithmetic, the Euclidean algorithm,
practice.html | S9:rsa | Fermat and Euler, and the Chinese remainder theorem. Sheet 9 used all of them to build RSA and to prove that
fc_data.txt | T1:rules | count ||| Theorem 1 (B): the complement rule ||| <strong>$P(\text{not
fc_data.txt | T1:rules | count ||| Theorem 1 (C): the addition rule, and its condition ||| <strong>If
fc_data.txt | T1:rules | count ||| Theorem 1 (D): the union bound ||| <strong>$P(A_1 \text{ or
fc_data.txt | T7:exp | bday ||| When does Theorem 7 give an even chance of a repeat? ||| <strong>When
fc_data.txt | B4:bits | test, and the toy generator passes both tests of tab 4.
fc_data.txt | S6:phi | pre ||| $\varphi(n)$ (Sheet 6) ||| <strong>The number of integers from $0$ to
fc_data.txt | E1.T5 S1:mod | pre ||| Residue classes modulo $n$ (Sheet 1, Theorem 5) ||| <strong>There are exactly $n$ of them.</strong>
fc_data.txt | E5.T1 S5:inv | pre ||| When does $a$ have an inverse modulo $n$? (Sheet 5, Theorem 1) ||| <strong>Exactly when $\gcd(a, n) = 1$.</strong>
fc_data.txt | E1.T6 S1:mod | pre ||| Subtracting congruences (Sheet 1, Theorem 6) ||| <strong>If $a \equiv b$ and $c \equiv d \pmod
fc_data.txt | T8:lcg | n$.</strong> This removes the unknown $c$ in the proof of Theorem 8.
fc_data.txt | E7.T2 S7:fermat | pre ||| Fermat's little theorem (Sheet 7, Theorem 2) ||| <strong>If $p$ is prime and $p \nmid a$, then
fc_data.txt | E9.T3 S9:rsa | pre ||| Sheet 9, Theorem 3, and the cube root modulo $101$ ||| <strong>$y^{1
fc_data.txt | S7:fermat | pre ||| Square and multiply (Sheet 7) ||| <strong>Square repeatedly, then multiply the
fc_data.txt | S9:rsa | pre ||| The second key of Sheet 9 ||| <strong>$n = 2021 = 43 \cdot 47$, public exponent
fc_data.txt | E9.T7 S9:rsa | pre ||| Two moduli that share a prime (Sheet 9, Theorem 7) ||| <strong>Their GCD is the shared prime, and
fc_data.txt | E8.T1 S8:crt | pre ||| Coprime moduli combine (Sheet 8, Theorem 1) ||| <strong>If $\gcd(m, n) = 1$, then $a \equiv
fc_data.txt | S7:fermat | pre ||| The order of $a$ modulo $n$ (Sheet 7) ||| <strong>The smallest positive $t$ with $a^t
content_data.py | T1:rules | $B$&quot; once only if no outcome is in both events (Theorem 1 (C)). Draw one number from $0$ to $54$. The multiples
content_data.py | T1:rules | "exp": r"Theorem 1 (D): listing the outcomes of each event in turn
content_data.py | T3:pigeon | "exp": r"Theorem 3 (A): if every box held at most one object, the boxes
content_data.py | T4:hashcol | {"q": r"Theorem 4 says that a hash function with more inputs than
content_data.py | T4:hashcol | same fingerprint exist for every hash function (Theorem 4), so asking for none is asking for the impossible.
content_data.py | T7:exp | "exp": r"By Theorem 7, a repeat has probability at least $\frac{1}{2}$
content_data.py | T6:pair | \ln 2$, which happens near $k = 1.18\sqrt{N}$. By Theorem 6, $\sqrt{N}$ draws or fewer are not enough. For $N
content_data.py | T8:lcg B4:bits | source is easier to predict. The toy generator of tab 4 passes both tests of that tab, and three of its outputs reveal the rest (Theorem 8). Failing a test is evidence against a source. Passing
content_data.py | T8:lcg | states before it repeats and passes two tests, and Theorem 8 still predicts it from three outputs. Secrecy of
content_data.py | T4:hashcol | "exp": r"By Theorem 4 (B), some fingerprint belongs to at least $\left\lceil
content_data.py | T5:bday | \cdot 3}{6^4} = \frac{360}{1296} = \frac{5}{18}$ (Theorem 5). $\frac{13}{18}$ is the complement, the probability
content_data.py | T6:pair | "exp": r"$\frac{20 \cdot 19}{2} = 190$ pairs, and Theorem 6 gives $P(\text{a repeat}) \le \frac{190}{1000} =
content_data.py | T7:exp | upper bound: the exact value is about $0.1741$, and Theorem 7 gives the lower bound $1 - e^{-0.19} \approx 0.1730$.
content_data.py | T2:product | r"Four digits are prime: $2$, $3$, $5$ and $7$. By Theorem 2 the probability is $\frac{4}{10} \cdot \frac{4}{10}
content_data.py | T1:rules | "sol": r"This is the union bound, Theorem 1 (D). It needs no condition on the events."},
content_data.py | T3:pigeon | and $\left\lceil \frac{40}{7} \right\rceil = 6$ (Theorem 3)."},
content_data.py | T4:hashcol | $\left\lceil \frac{676}{50} \right\rceil = 14$ (Theorem 4)."},
content_data.py | T3:pigeon | $12$. Among $13$ integers, two must share a class (Theorem 3). The $12$ integers from $0$ to $11$ show that $12$
content_data.py | T5:bday | "sol": r"$10 \cdot 9 \cdot 8 = 720$ (Theorem 5 (A))."},
content_data.py | T6:pair | $\frac{23 \cdot 22}{2} = 253$ pairs, and the pair bound (Theorem 6) gives at most $\frac{253}{365}$. The exact value
content_data.py | B4:bits | "q": r"A source of bits that passes both tests of tab 4 cannot be predicted.",
content_data.py | T8:lcg | tests, and three of its outputs reveal the rest (Theorem 8). A test shows only that one kind of flaw was not
content_data.py | T3:pigeon | $\left\lceil \frac{k}{N} \right\rceil$ objects. (Theorem 3, part B.)",
content_data.py | T5:bday | $1 - \frac{N(N - 1) \cdots (N - k + 1)}{N^k}$. (Theorem 5.)",
content_data.py | T2:product | are $N^k$ equally likely sequences of draws.", r"Theorem 2 (A)."],
content_data.py | T1:rules | $1$ minus that fraction.", r"The complement rule, Theorem 1 (B)."],
content_data.py | T6:pair | values, $P(\text{a repeat}) \le \frac{k(k - 1)}{2N}$. (Theorem 6.)",
content_data.py | T2:product | probability $\frac{1}{N} \cdot \frac{1}{N}$.", r"Theorem 2 (B), with one allowed value for each of the two
content_data.py | T7:exp | $P(\text{a repeat}) \ge 1 - e^{-k(k - 1)/(2N)}$. (Theorem 7, part A.)",
content_data.py | T5:bday | $1 - \frac{j}{N}$ for $j = 1, \ldots, k - 1$.", r"Theorem 5 (B)."],
content_data.py | T8:lcg | x_0)^{-1}$ and $c \equiv x_1 - a\,x_0 \pmod m$. (Theorem 8.)",
content_data.py | E1.T6 S1:mod | r"Subtract the first congruence from the second (Sheet 1, Theorem 6). The unknown $c$ drops out."],
content_data.py | E5.T1 S5:inv | $m$.", r"$\gcd(x_1 - x_0, m) = 1$ is given, and Sheet 5, Theorem 1 gives the inverse."],
content_data.py | T2:product | ["t1", r"State Theorem 2, and compute the chance of at least one success
content_data.py | T3:pigeon | ["t2", r"State and prove the pigeonhole principle (Theorem 3), including the version with $\left\lceil \frac{k}{N}
content_data.py | T4:hashcol | r"Explain why every hash function has collisions (Theorem 4), and why a collision that exists need not be easy
content_data.py | T5:bday | ["t3", r"State and prove the birthday formula (Theorem 5), and compute it for small $N$ and $k$."],
content_data.py | T6:pair T7:exp | ["t3", r"Prove the pair bound (Theorem 6) and the exponential bound (Theorem 7), and use the two together."],
content_data.py | T8:lcg | linear congruential generator from three outputs (Theorem 8), and say what a generator for cryptography must
app.js | T2:product | txt += 'By Theorem 2, ' + k + ' independent draws are all coprime with
app.js | T4:hashcol | words, ' + TH_THREE[v] + ' have this fingerprint. Theorem 4 promises that some fingerprint is shared by at least
app.js | T3:pigeon | a repeat is certain by the pigeonhole principle (Theorem 3).';
app.js | T7:exp | ' + fmt(e.pairs) + '/' + fmt(N) + ' ' + xv) + '. Theorem 7 gives at least ' + (bdNear1(e.low) ? nw('1 − e<sup>−x</sup>')
app.js | T6:pair | nw('1 − e<sup>−x</sup> ≈ ' + prob(e.low))) + ', and Theorem 6 gives at most ' + (e.up > 1 ? 'x, which is above
app.js | T8:lcg | it. Yet three of the states reveal all the others (Theorem 8), and an observer could simply try all 101 seeds.');
app.js | T8:lcg | nw('gcd(' + fmt(d0) + ', ' + fmt(m) + ') = 1') + ', so Theorem 8 applies. The inverse of ' + fmt(d0) + ' modulo '
app.js | T8:lcg | fits</span><br>' + diffs + why + ' <span class="no">Theorem 8 does not apply,</span> and a search through every
app.js | T8:lcg | '</span><br>' + diffs + why + ' <span class="no">Theorem 8 does not apply.</span> A search through every a
'''

REF_SRC = {'body_top.html': body_top, 'tabs_a.html': tabs_a, 'tabs_b.html': tabs_b, 'practice.html': practice, 'fc_data.txt': fc, 'content_data.py': cdata,
           'app.js': re.sub(r'/\*.*?\*/', ' ', appjs, flags=re.S)}
REF_WORD = {'T': r'Theorems? (?:\d+ (?:and|to) )?', 'B': r'[Tt]abs? ', 'S': r'Sheets? (?:\d+ (?:and|to) )?'}
for kind, (titles, names) in REF_NAME.items():
    A(sorted(titles.values()) == sorted(names.values()), 'the %s titles on the page are the ones the reference list was written for: %s' % ({'T': 'theorem', 'B': 'tab', 'S': 'series'}[kind], sorted(titles.items())))
ref_left = {name: nosvg(s_) for name, s_ in REF_SRC.items()}
ref_lines = [ln.split(' | ', 2) for ln in REFS.strip().split('\n')]
ext_used = set()
for name, tags, snip in ref_lines:
    tags = tags.split()
    times = ([int(t_[1:]) for t_ in tags if re.fullmatch(r'x\d', t_)] or [1])[0]
    A(REF_SRC[name].count(snip) == times, '%s: this reference is on the page %d time(s) as written: %s' % (name, times, snip))
    for t_ in tags:
        if re.fullmatch(r'x\d', t_):
            continue
        if t_.startswith('E'):                           # another sheet's theorem or tab
            sh, kind, num = t_[1], t_[3], t_[4:]
            ext_used.add(t_[1:])
            A(t_[1:] in EXT_TITLE and re.search(r'Sheet %s\b' % sh, snip) and re.search(REF_WORD[kind] + num + r'\b', snip), '%s: "%s" points at Sheet %s, %s %s' % (name, snip, sh, kind, num))
            continue
        kind, num, key = t_[0], int(t_[1:].split(':')[0]), t_.split(':')[1]
        titles, names = REF_NAME[kind]
        A(re.search(REF_WORD[kind] + r'%d\b' % num, snip) and titles.get(num) == names[key], '%s: "%s" should point at "%s", and number %d is "%s"' % (name, snip, names[key], num, titles.get(num)))
    ref_left[name] = ref_left[name].replace(snip, ' ')
A(ext_used == set(EXT_TITLE), 'the list of titles in other sheets is the list of theorems this sheet points at: %s' % sorted(ext_used ^ set(EXT_TITLE)))
for name, rest in ref_left.items():
    rest = re.sub(r'fc-title">Theorem \d:|proof-head">Proof of Theorem \d|\|\|\| Theorem \d:|"ref": "tab \d"|# Sheet 10 data', ' ', rest)     # headings, flashcard titles and quiz tags have their own checks
    stray = re.findall(r'.{0,40}(?:Theorems? \d|\bSheets? \d|\b[Tt]abs? \d).{0,20}', rest)
    A(not stray, '%s: a numbered reference that is not on the reference list: %s' % (name, stray[:3]))
# what another sheet's theorem is quoted as saying: the words next to the reference are the words of that theorem
EXT_SAYS = [
    ('1.T5', tabs_a, 'There are $n$ residue classes modulo $n$ (Sheet 1, Theorem 5)'),
    ('1.T5', tabs_b, 'The boxes are the $11$ residue classes modulo $11$ (Sheet 1, Theorem 5).'),
    ('1.T5', fc, 'pre ||| Residue classes modulo $n$ (Sheet 1, Theorem 5) ||| <strong>There are exactly $n$ of them.</strong>'),
    ('1.T6', tabs_b, 'Congruences can be subtracted (Sheet 1, Theorem 6)'),
    ('1.T6', fc, 'pre ||| Subtracting congruences (Sheet 1, Theorem 6) |||'),
    ('1.T6', cdata, 'Subtract the first congruence from the second (Sheet 1, Theorem 6).'),
    ('5.T1', tabs_b, 'has an inverse modulo $m$ (Sheet 5, Theorem 1)'),
    ('5.T1', fc, 'pre ||| When does $a$ have an inverse modulo $n$? (Sheet 5, Theorem 1) ||| <strong>Exactly when $\\gcd(a, n) = 1$.</strong>'),
    ('5.T1', cdata, '$\\gcd(x_1 - x_0, m) = 1$ is given, and Sheet 5, Theorem 1 gives the inverse.'),
    ('5.T8', tabs_b, 'so $u\\,v^{-1} \\equiv 1$ or $u\\,v^{-1} \\equiv -1$ (Sheet 5, Theorem 8)'),
    ('6.T4', tabs_b, '$\\varphi(77) = 6 \\cdot 10 = 60$ (Sheet 6, Theorem 4)'),
    ('7.T2', tabs_b, "Fermat's little theorem (Sheet 7, Theorem 2) gives $w^{p - 1} \\equiv 1$"),
    ('7.T2', fc, "pre ||| Fermat's little theorem (Sheet 7, Theorem 2) ||| <strong>If $p$ is prime and $p \\nmid a$, then $a^{p - 1} \\equiv 1 \\pmod p$.</strong>"),
    ('8.T1', tabs_b, 'this gives $u \\equiv v \\pmod n$ (Sheet 8, Theorem 1)'),
    ('8.T1', fc, 'pre ||| Coprime moduli combine (Sheet 8, Theorem 1) |||'),
    ('9.T3', tabs_a, 'Since $3 \\cdot 67 = 201 = 1 + 2 \\cdot 100$, Sheet 9, Theorem 3 with the prime $101$ gives'),
    ('9.T3', fc, 'pre ||| Sheet 9, Theorem 3, and the cube root modulo $101$ ||| <strong>$y^{1 + k(p - 1)} \\equiv y \\pmod p$ for every integer $y$.</strong>'),
    ('9.T7', tabs_b, 'Sheet 9, Theorem 7 showed that two RSA moduli with a shared prime are'),
    ('9.T7', tabs_b, 'because those moduli shared a prime with another modulus (Sheet 9, Theorem 7)'),
    ('9.T7', fc, 'pre ||| Two moduli that share a prime (Sheet 9, Theorem 7) ||| <strong>Their GCD is the shared prime'),
]
for key_, src_, words_ in EXT_SAYS:
    A(' '.join(src_.split()).count(words_) == 1, 'Sheet %s, Theorem %s is quoted with the words that fit it: %s' % (key_[0], key_[3:], words_))
_quoted = {k_ for k_, _s, _w in EXT_SAYS} | {'5.T7', '8.T2', '8.T5'}          # these three are named only in the "Used from" note, with their titles
A(_quoted == set(EXT_TITLE), 'every theorem of another sheet that this sheet names has its wording checked: %s' % sorted(_quoted ^ set(EXT_TITLE)))
_n_ext = sum(len(re.findall(r'Sheet \d, Theorem \d', s_)) for s_ in REF_SRC.values())
A(_n_ext == len(EXT_SAYS), '%d references of the form "Sheet N, Theorem M" are on the page, and %d are checked for their wording' % (_n_ext, len(EXT_SAYS)))
# a lettered part of a theorem: the words next to "Theorem N (X)" are the words of that part
PART_WORDS = {
    (1, 'B'): ['complement rule'], (1, 'C'): ['no outcome is in both events', 'If no outcome lies in both $A$ and $B$'], (1, 'D'): ['at most the sum', 'union bound'],
    (2, 'A'): ['$N^k$ equally likely sequences'], (2, 'B'): ['both give $v$ with probability'],
    (3, 'A'): ['some box holds two inputs', 'two of the integers are in the same class', 'if every box held at most one object'], (3, 'B'): ['\\left\\lceil'],
    (4, 'A'): ['gives two words with the same fingerprint'], (4, 'B'): ['some fingerprint belongs to at least'],
    (5, 'A'): ['$P(\\text{all different}) = 0$', '$10 \\cdot 9 \\cdot 8 = 720$'], (5, 'B'): ['is the product of the factors $1 - \\frac{j}{N}$'],
    (7, 'A'): ['\\ge 1 - e^{-k(k - 1)/(2N)}$'], (7, 'B'): ['$k(k - 1) \\ge 2N \\ln 2$', 'the smallest $k$ that Theorem 7 (B) accepts'],
}
PART_STATED = {1: 'ABCD', 2: 'AB', 3: 'AB', 4: 'AB', 5: 'ABC', 7: 'AB'}
for n_, letters_ in PART_STATED.items():
    blk_ = re.search(r'fc-title">Theorem %d:(.*?)proof-head' % n_, tabs_a + tabs_b, flags=re.S)
    A(blk_ is not None, 'Theorem %d has a card with its number, followed by its proof' % n_)
    blk_ = blk_.group(1) if blk_ else ''
    A(re.findall(r'<strong>\(([A-D])\)', blk_)[:len(letters_)] == list(letters_), 'Theorem %d states the parts %s' % (n_, ', '.join(letters_)))
part_refs = 0
for name, s_ in REF_SRC.items():
    flat = ' '.join(s_.split())
    for mm in re.finditer(r'Theorem (\d)(?: \(([A-D])\)|, part ([A-D]))', flat):
        k_ = (int(mm.group(1)), mm.group(2) or mm.group(3)); part_refs += 1
        near = flat[max(0, mm.start() - 260):mm.end() + 200]
        A(k_ in PART_WORDS and any(w_ in near for w_ in PART_WORDS[k_]), '%s: "%s" is used for what that part states: ...%s...' % (name, mm.group(0), flat[max(0, mm.start() - 80):mm.end() + 80]))
A(part_refs >= 26, 'only %d references to a lettered part were found (expected at least 26)' % part_refs)
# a proof sits under the theorem it proves, and every theorem of the main line has a flashcard that names it
for name, s_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b)):
    heads = re.findall(r'fc-title">Theorem (\d):|proof-head">Proof of Theorem (\d)', s_)
    last, under = None, []
    for th, pr in heads:
        if th:
            last = th
        else:
            under.append(pr == last)
    A(under and all(under), '%s: each "Proof of Theorem N" follows the statement of Theorem N' % name)
FC_THM = [('Theorem 1 (B): the complement rule', '$P(\\text{not } A) = 1 - P(A)$'), ('Theorem 1 (C): the addition rule, and its condition', '$P(A \\text{ or } B) = P(A) + P(B)$'),
          ('Theorem 1 (D): the union bound', '\\le P(A_1) + \\cdots + P(A_t)$'), ('Theorem 2: the product rule for repeated draws', '$\\frac{a_1}{N} \\cdot \\frac{a_2}{N} \\cdots \\frac{a_k}{N}$'),
          ('Theorem 3: the pigeonhole principle', '$\\left\\lceil \\frac{k}{N} \\right\\rceil$'), ('Theorem 4: why every hash function has collisions', 'It has more inputs than fingerprints'),
          ('Theorem 5: the birthday formula', '$P(\\text{all different}) = \\frac{N}{N} \\cdot \\frac{N - 1}{N} \\cdots \\frac{N - k + 1}{N}$'), ('Theorem 6: the pair bound', '$P(\\text{a repeat}) \\le \\frac{k(k - 1)}{2N}$'),
          ('Theorem 7: the exponential bound', '$P(\\text{a repeat}) \\ge 1 - e^{-k(k - 1)/(2N)}$'), ('Theorem 8: $a$ and $c$ from three outputs', '$a \\equiv (x_2 - x_1)(x_1 - x_0)^{-1}$')]
_fronts = [[x.strip() for x in c_.split('|||')] for c_ in fcards]
A([f_[1] for f_ in _fronts if f_[1].startswith('Theorem ')] == [t_ for t_, _w in FC_THM], 'the flashcards titled with a theorem are these ten, in order: %s' % [f_[1] for f_ in _fronts if f_[1].startswith('Theorem ')])
for t_, w_ in FC_THM:
    A(any(f_[1] == t_ and w_ in f_[2] for f_ in _fronts), 'the flashcard "%s" states that theorem: %s' % (t_, w_))
A('Theorem 9' not in fc and re.search(r'fc-title">Theorem 9: [^<]*<span class="status-pill proved">proved below</span>', tabs_b) is not None
  and 'Blum Blum Shub <span class="beyond-badge">extra depth</span>' in tabs_b, 'Theorem 9 belongs to the extra depth of tab 4 and has no flashcard')
# other sheets' facts quoted without a theorem number: the words are in that sheet (checked when its source sits beside this folder)
EXT_WORDS = {
    '1': ['there are exactly $n$ distinct residue classes modulo $n$'],
    '3': ['Method 2: the extended Euclidean table'],
    '5': ['$\\mathrm{A} = 0, \\mathrm{B} = 1, \\ldots, \\mathrm{Z} = 25$'],
    '6': ['So $\\varphi(n)$ counts the units modulo $n$.'],
    '7': ['the order divides $\\varphi(n)$', 'Square and multiply'],
    '9': ['So about one number in $710$ is prime, and about one odd number in $355$.', 'Letters are numbered as in Sheet 5: A is $0$, B is $1$, and so on up to Z, which is $25$.',
          'The message is first reduced to a short fingerprint by a hash function, which Sheet 10 introduces, and the fingerprint is padded.',
          'This sheet calls this key the second key: public $(2021, 17)$, private $341$.', '"Mining Your Ps and Qs," USENIX Security Symposium, 2012.',
          'Sheet 10 is a side branch on probability in cryptography: random numbers, hash functions and the birthday problem.',
          'The weak point is the random number generator, which is one of the subjects of Sheet 10.'],
}
ext_checked = 0
for sh_, words_ in EXT_WORDS.items():
    folder_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sheet-%s-src' % sh_)
    if os.path.isdir(folder_):
        other_ = ' '.join(re.sub(r'<[^>]+>', '', ''.join(open(os.path.join(folder_, f_), encoding='utf-8').read() for f_ in ('body_top.html', 'tabs_a.html', 'tabs_b.html'))).split())
        for w_ in words_:
            ext_checked += 1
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
        ext_checked += 1
        A(pat in other, 'Sheet %s still has %s %s titled "%s"' % (sh, {'T': 'Theorem', 'B': 'tab'}[kind], num, title))


# ───────── 10c. labels: numbering that has to run in order ─────────
lists_seen = 0; list_kinds = {}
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
    A(len(steps) >= 8 and runs_ok(steps, starts=(0,)), '%s: the numbered proof steps run 0, 1, 2, 3 ... without a gap: %s' % (name, steps))
    for blk in re.findall(r'<div class="solution-body">.*?(?=<button class="solution-toggle"|<h3>Example|$)', s_, flags=re.S):
        bold = [int(v) for v in re.findall(r'<strong>(\d)\. ', blk)]
        A(runs_ok(bold, starts=(1,)), '%s: the bold numbered steps of a solution run 1, 2, 3: %s' % (name, bold))
    for blk in re.findall(r'<ol[^>]*>.*?</ol>', s_, flags=re.S):
        A('<strong>1. ' not in blk, '%s: a numbered list does not number its items by hand as well' % name)
    for blk in re.findall(r'<div class="proof">.*?<p class="qed">', s_, flags=re.S):
        A('<div class="step-num">0</div><div class="step-body"><p><strong>The plan.</strong>' in blk, '%s: a proof opens with step 0, the plan' % name)
A(len(re.findall(r'<div class="proof">', tabs_a + tabs_b)) == 9 == len(re.findall(r'<div class="proof-head">Proof of Theorem \d</div>', tabs_a + tabs_b)), 'nine proofs, one under each theorem')
def pstep(src, thm, k):
    """The text of step k in the proof of Theorem thm, as written in the source."""
    i = src.find('<div class="proof-head">Proof of Theorem %d</div>' % thm); j = src.find('<p class="qed">', max(i, 0))
    if i < 0 or j < 0:
        return ''
    mm = re.search(r'<div class="step-num">%d</div><div class="step-body">(.*?)</div></div>' % k, src[i:j], re.S)
    return mm.group(1) if mm else ''
# "by step 1", "the count of step 3": the step that is named holds what the sentence takes from it
STEP_REF = [
    (tabs_a, 2, 3, 'Repeat step 1 with the allowed values only.', [(1, '<strong>Count all sequences.</strong>')]),
    (tabs_a, 2, 4, 'Divide the count of step 3 by the count of step 1:', [(3, 'So the event contains $a_1 \\cdot a_2 \\cdots a_k$ sequences.'), (1, 'After $k$ draws the count is $N \\cdot N \\cdots N = N^k$.')]),
    (tabs_b, 5, 3, 'Divide the count of step 2 by $N^k$', [(2, 'multiplying the numbers of choices gives $N(N - 1) \\cdots (N - k + 1)$')]),
    (tabs_b, 7, 2, 'and by step 1 it is at most $e^{-j/N}$', [(1, '$1 - x \\le e^{-x}$ for $x \\ge 0$')]),
    (tabs_b, 7, 4, 'So the bound of step 3 holds in every case', [(3, 'So $P(\\text{all different}) \\le e^{-k(k - 1)/(2N)}$.')]),
    (tabs_b, 8, 3, 'Multiply both sides of step 2 by it.', [(2, '$x_2 - x_1 \\equiv a\\,(x_1 - x_0) \\pmod m$')]),
    (tabs_b, 8, 4, 'The first congruence of step 1 gives $c \\equiv x_1 - a\\,x_0 \\pmod m$.', [(1, 'By the rule, $x_1 \\equiv a\\,x_0 + c$ and')]),
    (tabs_b, 8, 5, 'So steps 3 and 4 give $a$ and $c$ themselves', [(3, '<strong>Solve for $a$.</strong>'), (4, '<strong>Solve for $c$.</strong>')]),
    (tabs_b, 9, 2, 'so by step 1 it is not $-1$', [(1, '<strong>$-1$ is not a square modulo $p$.</strong>')]),
    (tabs_b, 9, 3, 'so step 2 gives $u \\equiv v \\pmod p$ and $u \\equiv v \\pmod q$', [(2, 'So $u \\equiv v \\pmod p$. The same holds modulo $q$.')]),
    (tabs_b, 9, 4, 'and by step 3 no two of them land on the same result', [(3, 'So squaring sends different unit squares to different')]),
    (tabs_b, 9, 4, 'and by step 3 it is reached exactly once', [(3, 'So squaring sends different unit squares to different')]),
]
_steps_left = re.sub(r'<div class="step-num">\d+</div>', ' ', tabs_a + tabs_b)
for src_, thm_, at_, words_, named_ in STEP_REF:
    here_ = ' '.join(pstep(src_, thm_, at_).split())
    A(here_.count(words_) == 1 and all(w_ in ' '.join(pstep(src_, thm_, k_).split()) for k_, w_ in named_) and all(k_ < at_ for k_, w_ in named_),
      'proof of Theorem %d, step %d: "%s" points at an earlier step that holds what it names' % (thm_, at_, words_))
    _steps_left = _steps_left.replace(words_, ' ')
_after8 = 'If $x_1 - x_0$ shares a factor with $m$, step 3 has no inverse to use'
A(' '.join(tabs_b.split()).count(_after8) == 1 and 'has an inverse modulo $m$' in pstep(tabs_b, 8, 3) and tabs_b.find('<div class="proof-head">Proof of Theorem 8</div>') < tabs_b.find('shares a factor with $m$, step 3 has no inverse') < tabs_b.find('fc-title">Theorem 9:'),
  'the note after the proof of Theorem 8 names step 3, which is the step that uses the inverse')
_steps_left = ' '.join(_steps_left.split()).replace(_after8, ' ')
A(not re.findall(r'.{0,40}\b[Ss]teps? \d.{0,20}', _steps_left), 'a reference to a numbered step that is not on the list: %s' % re.findall(r'.{0,40}\b[Ss]teps? \d.{0,20}', _steps_left)[:3])
_STUDY = tabs_a + tabs_b
import collections
THM_TAB = {}
_parts = re.split(r'<div id="tab-(t\d)" class="tab-content">', _STUDY)
TAB_SRC = collections.defaultdict(str, {_parts[i_]: _parts[i_ + 1] for i_ in range(1, len(_parts), 2)})
for tab_, seg_ in TAB_SRC.items():
    for n_ in re.findall(r'fc-title">Theorem (\d+):', seg_):
        THM_TAB[int(n_)] = tab_
A(THM_TAB == {1: 't1', 2: 't1', 3: 't2', 4: 't2', 5: 't3', 6: 't3', 7: 't3', 8: 't4', 9: 't4'}, 'the tab of each theorem, read from the page: %s' % THM_TAB)
_exs = re.split(r'<h3>Example (\d+):', TAB_SRC['t5'])
EX_SRC = collections.defaultdict(str, {int(_exs[i_]): _exs[i_ + 1] for i_ in range(1, len(_exs), 2)})      # a missing example reads as empty text, and the checks below then fail without a crash
A(sorted(EX_SRC) == list(range(1, 11)), 'ten worked examples in tab 5')
# a reference such as "(Theorem 5)" or "tab 3" sits in or points at the tab that holds it: theorem references in the study tabs point backwards or stay in the tab
for tab_, seg_ in TAB_SRC.items():
    if tab_ == 't5':
        continue
    for mm in re.finditer(r'(?<!Sheet \d, )(?<!Proof of )Theorems? (\d)(?: and (\d))?', re.sub(r'<[^>]+>', ' ', seg_)):
        for v in mm.groups():
            A(v is None or THM_TAB.get(int(v), 't9') <= tab_, 'tab %s refers to Theorem %s, which comes later (%s)' % (tab_[1], v, THM_TAB.get(int(v or 0))))
# the proof builder and the checklist point at the tab that holds what they name
PB_THM = {1: 3, 2: 5, 3: 6, 4: 7, 5: 8}
for i_, p_ in enumerate(C.PROOFS, 1):
    mm = re.search(r'\(Theorem (\d+)[,.]', p_['claim'])
    A(mm and int(mm.group(1)) == PB_THM[i_] and THM_TAB.get(int(mm.group(1))) == p_['ref'], 'proof builder: "%s" names %s and opens %s' % (p_['title'], mm and mm.group(0), p_['ref']))
    A(p_['title'].split(': ', 1)[1].replace(' with the ceiling', '').replace('three outputs reveal the generator', 'three outputs reveal a linear congruential generator') == THM_TITLE.get(PB_THM[i_]),
      'proof builder: "%s" carries the title of Theorem %d' % (p_['title'], PB_THM[i_]))
CHECK_MARK = [('Compute a probability by counting outcomes', '<h3>Outcomes, events and probability</h3>'), ('the complement rule, the addition rule and the union bound', 'fc-title">Theorem 1:'),
              ('State Theorem 2', 'fc-title">Theorem 2:'), ('Compute a toy fingerprint letter by letter', '<h3>The toy hash $T$</h3>'), ('(Theorem 3)', 'fc-title">Theorem 3:'),
              ('(Theorem 4)', 'fc-title">Theorem 4:'), ('(Theorem 5)', 'fc-title">Theorem 5:'), ('(Theorem 6) and the exponential bound (Theorem 7)', 'fc-title">Theorem 6:'),
              ('Explain the square-root rule', '<h3>The square-root rule</h3>'), ('Say what fair bits are', '<h3>Fair bits</h3>'),
              ('what a statistical test can and cannot show', '<h3>What a statistical test can tell you</h3>'), ('(Theorem 8)', 'fc-title">Theorem 8:')]
A(len(CHECK_MARK) == len(C.CHECKLIST) == 12, 'one marker for each checklist line')
for (tab_, line_), (words_, mark_) in zip(C.CHECKLIST, CHECK_MARK):
    A(words_ in line_ and [t for t, s_ in TAB_SRC.items() if mark_ in s_] == [tab_], 'checklist: "%s" should open the tab that holds %s, and it opens %s' % (line_[:60], mark_, tab_))
A('fc-title">Theorem 7:' in TAB_SRC['t3'] and 'three uses of a hash function' in C.CHECKLIST[3][1] and TAB_SRC['t2'].count('<li><strong>') >= 3, 'checklist: the second theorem of line 8 and the three uses of line 4 are in the tabs they open')
# counts shown on the practice tab
A('id="dr-score">Correct: 0 / %d<' % len(C.DRILL) in practice and len(C.DRILL) == 20, 'the drill score pill shows the number of drill items')
A(practice.count('id="qp-score" style="background:#8B5E3C;">Correct: 0 of 0</span>') == 1, 'the quick practice score pill starts at 0 of 0')
for qid, name in (('qa', 'Quiz A &middot; Overview'), ('qb', 'Quiz B &middot; Apply It')):
    A('<h2>%s (%d questions)</h2>' % (name, len(C.QUIZ[qid])) in practice and 'id="score-%s">Score: 0 / %d<' % (qid, len(C.QUIZ[qid])) in practice, '%s: the heading and the score pill show the number of questions' % qid)
A("</a>: Number Theory 10, Probability in Cryptography." in practice, 'the footer names Number Theory 10')
A('0 of %d mastered' % len(C.CHECKLIST) in practice, 'the checklist pill shows the number of items')
A(len(fcards) == 60 and all(c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards) and all(sum(1 for c in fcards if c.startswith(t + ' |||')) == 12 for t in C.FC_TOPICS), 'sixty flashcards, twelve for each of the five topic codes')
A(all(len(c.split(' ||| ')) == 3 for c in fcards), 'every flashcard has a code, a front and a back')
A('Ten examples' in tabs_b and 'Five proofs' in practice and 'Twenty prompts' in practice and len(C.PROOFS) == 5, 'the counts in the tab introductions')
A('Examples 1 to 3 use the rules of tab 1, Examples 4 and 5 use pigeonholes, Examples 6 and 7 are birthday computations, and Examples 8 to 10 are about bits and generators.' in ' '.join(re.sub(r'<[^>]+>', ' ', tabs_b).split()),
  'the introduction of tab 5 groups the ten examples')

# ───────── 10f. dated facts and sources, as read for this build (2026-12-22); each is on the educator review list ─────────
_ta = ' '.join(re.sub(r'<[^>]+>', ' ', tabs_a).split()); _tb = ' '.join(re.sub(r'<[^>]+>', ' ', tabs_b).split()); _bt = ' '.join(re.sub(r'<[^>]+>', ' ', nosvg(body_top)).split())
said(_ta, 'A hash function in wide use is SHA-256 , first published in 2001 as part of a United States standard.')
said(_ta, 'As of late 2026, no two inputs with the same SHA-256 fingerprint have been published.')
said(_ta, 'For the toy hash a search finds one within seconds. For SHA-256 none has been published.')
said(_bt, 'No practical method is known for finding a collision of SHA-256. This is a statement about what is known today. It is not a theorem.')
said(_tb, 'MD5 has fingerprints of $128$ binary digits. In 2004 Xiaoyun Wang and co-authors showed collisions, found by a method far faster than the $2^{64}$ steps of the birthday attack.', 128 // 2 == 64)
said(_tb, 'SHA-1 has $160$ binary digits. In February 2017 a team at CWI Amsterdam and Google announced the first collision. It took about $2^{63}$ SHA-1 computations, where the birthday attack needs about $2^{80}$. That is $2^{17} = 131{,}072$ times fewer.',
     160 // 2 == 80 and 80 - 63 == 17 and 2 ** 17 == 131072)
said(_tb, 'SHA-256 has $256$ binary digits. As of late 2026 no collision has been published.')
said(_tb, 'Yet the 2012 study that Sheet 9 cited found shared primes in keys that were in use on the internet.')
said(_tb, 'The shared primes of 2012. Nadia Heninger and three co-authors collected the RSA keys of servers across the internet and computed GCDs of the moduli. They could compute the private keys of $0.50\\%$ of the servers that used the TLS protocol,')
said(_tb, 'In 1986 Lenore Blum, Manuel Blum and Michael Shub proposed a generator built from the arithmetic of Sheet 9.')
said(_tb, 'The United States standards body NIST publishes a set of statistical tests for random bit sources, and its own text warns that statistical testing cannot serve as a substitute for cryptanalysis.')
said(cdata, 'For SHA-256 no collision has been published.')
A(1986 < 2001 < 2004 < 2012 < 2017 < 2026, 'the years of the history notes are in order')
_nobtn = lambda s_: ' '.join(re.sub(r'<[^>]+>', ' ', re.sub(r'<button[^>]*>[^<]*</button>', ' ', nosvg(s_))).split())
_years = sorted(set(re.findall(r'\b(?:19|20)\d\d\b', re.sub(r'\$[^$]*\$', ' ', ' '.join(_nobtn(s_) for s_ in (body_top, tabs_a, tabs_b, practice))))))
A(_years == ['1986', '2001', '2004', '2012', '2017', '2026'], 'the years named in the running text are the ones on the review list: %s' % _years)

# ───────── 11. cross-references ─────────
SHEET_THEOREMS = {1: 6, 2: 6, 3: 7, 4: 9, 5: 9, 6: 9, 7: 9, 8: 9, 9: 9}   # how many theorems Sheets 1 to 9 have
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
for sh_, top_ in SHEET_THEOREMS.items():
    folder_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sheet-%d-src' % sh_)
    if os.path.isdir(folder_):
        other_ = ''.join(open(os.path.join(folder_, f_), encoding='utf-8').read() for f_ in ('tabs_a.html', 'tabs_b.html'))
        A(sorted(set(int(v) for v in re.findall(r'fc-title">Theorem (\d+)', other_))) == list(range(1, top_ + 1)), 'Sheet %d has Theorems 1 to %d' % (sh_, top_))
thm = [int(n_) for n_ in re.findall(r'fc-title">Theorem (\d):', tabs_a + tabs_b)]
A(thm == list(range(1, 10)), 'Theorems 1 to 9 each have one heading, in order: %s' % thm)
exs = [int(n_) for n_ in re.findall(r'<h3>Example (\d+):', tabs_b)]
A(exs == list(range(1, 11)), 'Examples 1 to 10 each have one heading, in order: %s' % exs)
A('SHEET 10 OF 10' in body_top and body_top.count('class="rm-chip') == 10 and body_top.count('rm-chip side here') == 1 and '<span class="rm-chip side here"><b>10</b>' in body_top,
  'the header says Sheet 10 of 10 and the roadmap has ten chips, with chip 10 marked')
A('<h3>Where the series ends, and what lies beyond it</h3>' in practice and '<strong>This sheet completes the series.</strong>' in practice and '<strong>Beyond the series.</strong>' in practice, 'the closing card says that the series ends here')
# the label above each worked example names the theorem its solution uses
EX_LABEL = {1: 'Theorem 1', 2: 'Theorem 2', 3: 'At least one success', 4: 'Theorem 3', 5: 'Theorem 4', 6: 'Theorem 5', 7: 'Theorems 6 and 7', 8: 'Fair bits', 9: 'Theorem 8', 10: 'Theorem 9'}
# the method each label promises is the one its solution uses: the words that show it
EX_USES = {1: ['By the complement rule, $P(\\text{shares a factor}) = 1 - \\frac{60}{77}'],
           2: ['By Theorem 2, all three draws are coprime to $55$ with probability'],
           3: ['Wanted: the smallest $t$ with $1 - \\left(\\frac{354}{355}\\right)^t \\ge 0.99$.'],
           4: ['By Theorem 3 (A), two of the integers are in the same class.', 'By Theorem 3 (B), some class holds at least'],
           5: ['By Theorem 4 (B), some fingerprint belongs to at least $175$ three-letter words.'],
           6: ['Sequences with five different months: $12 \\cdot 11 \\cdot 10 \\cdot 9 \\cdot 8 = 95{,}040$.', '$P(\\text{a repeat}) = 1 - \\frac{55}{144}'],
           7: ['By Theorem 6, $P(\\text{a repeat}) \\le 0.0271$.', 'By Theorem 7, $P(\\text{a repeat}) \\ge 1 - e^{-0.0271}'],
           8: ['$\\binom{8}{4} =', 'equally likely strings'],
           9: ['so $\\gcd(107, 1000) = 1$ and Theorem 8 applies.'],
           10: ['By Theorem 9, exactly one of them is a unit square.']}
for blk in re.split(r'(?=<h3>Example \d+:)', tabs_b)[1:]:
    n_ = int(re.match(r'<h3>Example (\d+):', blk).group(1)); lab = re.search(r'<span class="step-label"[^>]*>([^<]*)</span>', blk).group(1)
    body_ = blk[blk.index('solution-body'):]
    A(lab == EX_LABEL.get(n_), 'Example %d is labelled "%s"' % (n_, lab))
    A(n_ in EX_USES and all(w_ in ' '.join(re.sub(r'<[^>]+>', ' ', body_).split()) for w_ in EX_USES[n_]), 'Example %d: its solution uses what its label "%s" names: %s' % (n_, lab, EX_USES.get(n_)))
    A(('Given</span>' in body_ or 'class="gk">Given' in body_) and 'Wanted:' in body_, 'Example %d: its solution opens with the givens and what is wanted' % n_)
# a status pill next to each theorem: "proved below" sits right above its proof; the stated facts are marked as not proved
for name, s_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b)):
    for blk in re.split(r'(?=<div class="fc-title">Theorem \d:)', s_)[1:]:
        n_ = int(re.match(r'<div class="fc-title">Theorem (\d):', blk).group(1))
        pill = re.search(r'status-pill \w+">([^<]*)<', blk[:400])
        nxt = re.search(r'proof-head">Proof of Theorem (\d)', blk)
        A(pill and pill.group(1) == 'proved below' and nxt and int(nxt.group(1)) == n_, '%s: Theorem %d is marked "proved below" and its proof is the next proof on the page' % (name, n_))
A((tabs_a + tabs_b).count('status-pill ') == 9 and body_top.count('status-pill proved">proved<') == 1 and len(re.findall(r'status-pill \w+">not proved here<', body_top)) == 1, 'nine theorems, nine "proved below" pills, and the two pills of the roadmap legend')

# ───────── 12. checks added after the planted-error test ─────────
# 12a. the ten boxed formulas, each printed as written, next to a count on small cases that makes it the right formula
_flat = lambda s: ' '.join(s.split())
_sub4 = [frozenset(c) for r_ in range(5) for c in itertools.combinations(range(4), r_)]
def _seqs(N, k): return itertools.product(range(N), repeat=k)
def _alld(N, k): return F(sum(1 for s_ in _seqs(N, k) if len(set(s_)) == k), N ** k)
def _places(k, N): return [[s_.count(b_) for b_ in range(N)] for s_ in _seqs(N, k)]
_small = [(N_, k_) for N_ in range(1, 6) for k_ in range(1, 6)]
_usq = lambda n: sorted({y * y % n for y in range(n) if g(y, n) == 1})
BOX = [
 (tabs_a, r'$$\boxed{\begin{aligned} &amp;P(A_1 \text{ or } \cdots \text{ or } A_t) \\ &amp;\quad \le P(A_1) + \cdots + P(A_t) \end{aligned}}$$',
  all(len(a_ | b_ | c_) <= len(a_) + len(b_) + len(c_) for a_ in _sub4 for b_ in _sub4 for c_ in _sub4), 'the union bound'),
 (tabs_a, r'$$\boxed{\frac{a_1}{N} \cdot \frac{a_2}{N} \cdots \frac{a_k}{N}}$$',
  all(sum(1 for s_ in _seqs(4, 3) if s_[0] < a1 and s_[1] < a2 and s_[2] < a3) == a1 * a2 * a3 for a1 in range(5) for a2 in range(5) for a3 in range(5)), 'the product rule'),
 (tabs_a, r'$$\boxed{\begin{aligned} &amp;P(\text{at least one success}) \\ &amp;\quad = 1 - (1 - p)^t \le tp \end{aligned}}$$',
  all(F(sum(1 for s_ in _seqs(N_, t_) if any(v < a_ for v in s_)), N_ ** t_) == 1 - (1 - F(a_, N_)) ** t_ <= t_ * F(a_, N_) for N_ in (2, 3, 6) for a_ in range(N_ + 1) for t_ in range(1, 5)), 'at least one success in t tries'),
 (tabs_a, r'$$\boxed{\left\lceil \frac{k}{N} \right\rceil \text{ objects}}$$',
  all(min(max(c_) for c_ in _places(k_, N_)) == ceil_div(k_, N_) for N_ in range(1, 5) for k_ in range(1, 7)), 'the pigeonhole principle with the ceiling'),
 (tabs_b, r'$$\boxed{\begin{aligned} &amp;P(\text{all different}) \\ &amp;= \frac{N}{N} \cdot \frac{N - 1}{N} \cdots \frac{N - k + 1}{N} \\ &amp;= \left(1 - \tfrac{1}{N}\right)\left(1 - \tfrac{2}{N}\right) \cdots \left(1 - \tfrac{k - 1}{N}\right) \end{aligned}}$$',
  all(_alld(N_, k_) == math.prod(F(N_ - i_, N_) for i_ in range(k_)) == math.prod(1 - F(i_, N_) for i_ in range(1, k_)) for N_, k_ in _small)
  and all(math.prod(F(N_ - i_, N_) for i_ in range(k_ + 1)) != _alld(N_, k_) for N_, k_ in _small if k_ < N_), 'the birthday formula'),
 (tabs_b, r'$$\boxed{P(\text{at least one repeat}) \le \frac{k(k - 1)}{2N}}$$',
  all(1 - _alld(N_, k_) <= F(k_ * (k_ - 1), 2 * N_) for N_, k_ in _small) and any(1 - _alld(N_, k_) > F(k_ * (k_ - 1), 4 * N_) for N_, k_ in _small), 'the pair bound'),
 (tabs_b, r'$$\boxed{\begin{aligned} &amp;P(\text{at least one repeat}) \\ &amp;\quad \ge 1 - e^{-\frac{k(k - 1)}{2N}} \end{aligned}}$$',
  all(1 - _alld(N_, k_) >= 1 - math.exp(-k_ * (k_ - 1) / (2 * N_)) - 1e-12 for N_, k_ in _small)
  and any(1 - _alld(N_, k_) < 1 - math.exp(-k_ * (k_ - 1) / N_) for N_, k_ in _small) and any(1 - _alld(N_, k_) < 1 - math.exp(-N_ * (N_ - 1) / (2 * k_)) for N_, k_ in _small), 'the exponential bound'),
 (tabs_b, r'$$\boxed{\binom{k}{j} = \frac{k!}{j!\,(k - j)!}}$$',
  all(sum(1 for s_ in _seqs(2, k_) if sum(s_) == j_) == F(math.factorial(k_), math.factorial(j_) * math.factorial(k_ - j_)) for k_ in range(1, 9) for j_ in range(k_ + 1)), 'strings of k bits with j ones'),
 (tabs_b, r'$$\boxed{\begin{aligned} a &amp;\equiv (x_2 - x_1)(x_1 - x_0)^{-1} \\ c &amp;\equiv x_1 - a\,x_0 \end{aligned}}$$',
  all((x2 - x1) * inv((x1 - x0) % m_, m_) % m_ == a_ and (x1 - a_ * x0) % m_ == c_
      for m_ in range(2, 13) for a_ in range(m_) for c_ in range(m_) for x0 in range(m_) for x1 in [(a_ * x0 + c_) % m_] for x2 in [(a_ * x1 + c_) % m_] if g(x1 - x0, m_) == 1)
  and any((x0 - a_ * x1) % 11 != c_ for a_ in range(11) for c_ in range(11) for x0 in range(11) for x1 in [(a_ * x0 + c_) % 11]), 'the two congruences of Theorem 8'),
 (tabs_b, r'$$\boxed{z^2 \equiv x \pmod n}$$',
  all(sum(1 for z_ in _usq(n_) if z_ * z_ % n_ == x_) == 1 for n_ in (21, 33, 77, 133, 253) for x_ in _usq(n_)), 'Theorem 9'),
]
for src_, text_, cond_, what_ in BOX:
    A(_flat(src_).count(text_) == 1 and cond_, 'the boxed formula for %s is printed once as written, next to the count that makes it right: %s' % (what_, text_[:70]))
A((tabs_a + tabs_b).count('\\boxed{') == len(BOX) == 10, 'ten boxed formulas in the study tabs, each on the list above')
A(_flat(tabs_b).count(r'<p style="margin:8px 0 0;">If $\gcd(x_1 - x_0, m) = 1$, then, modulo $m$,</p> $$\boxed{\begin{aligned} a &amp;\equiv') == 1
  and any(len(lcg_fit(m_, x0, x1, x2)) > 1 for m_ in (4, 6) for x0 in range(m_) for x1 in range(m_) for x2 in range(m_) if g(x2 - x1, m_) == 1 and g(x1 - x0, m_) != 1 or (x1 == x0 == x2)),
  'Theorem 8 asks for gcd(x_1 - x_0, m) = 1, the difference that is inverted')

# 12b. the proof builder: every statement and every reason, in order, next to a count for the formulas in it
PB_WANT = [
 [[r"Place $k$ objects in $N$ boxes, and let $c_1, \ldots, c_N$ be the numbers of objects in the boxes.", r"This sets up the names."],
  [r"$c_1 + \cdots + c_N = k$.", r"Every object is in one box, so adding over the boxes counts each object once."],
  [r"Suppose every box holds fewer than $\frac{k}{N}$ objects.", r"The start of a proof by contradiction."],
  [r"Then $c_1 + \cdots + c_N &lt; N \cdot \frac{k}{N} = k$.", r"Add the $N$ inequalities $c_i &lt; \frac{k}{N}$."],
  [r"That is impossible, so some box holds at least $\frac{k}{N}$ objects.", r"The sum cannot be equal to $k$ and less than $k$ at once."],
  [r"The number in that box is an integer, so it is at least $\left\lceil \frac{k}{N} \right\rceil$.", r"$\left\lceil \frac{k}{N} \right\rceil$ is the smallest integer that is at least $\frac{k}{N}$."]],
 [[r"Make $k$ independent uniform draws from $N$ values, with $k \le N$.", r"This is what is given."],
  [r"There are $N^k$ equally likely sequences of draws.", r"Theorem 2 (A)."],
  [r"If the first $j$ draws are all different, $N - j$ values keep the next draw different from them.", r"The first $j$ draws have used up $j$ of the $N$ values."],
  [r"So $N(N - 1) \cdots (N - k + 1)$ sequences have all values different.", r"Multiply the numbers of choices for the $k$ draws: $j$ runs from $0$ to $k - 1$."],
  [r"All values are different with probability $\frac{N(N - 1) \cdots (N - k + 1)}{N^k}$.", r"The number of sequences in the event, divided by the number of all sequences."],
  [r"So the probability of at least one repeat is $1$ minus that fraction.", r"The complement rule, Theorem 1 (B)."]],
 [[r"For two positions $i &lt; j$, let $M_{ij}$ be the event that draws $i$ and $j$ give the same value.", r"This names one event for each pair of draws."],
  [r"There are $\frac{k(k - 1)}{2}$ such events.", r"Choosing two of the $k$ draws in order gives $k(k - 1)$ choices, and each pair is listed twice."],
  [r"For one value $v$, draws $i$ and $j$ both give $v$ with probability $\frac{1}{N} \cdot \frac{1}{N}$.", r"Theorem 2 (B), with one allowed value for each of the two draws."],
  [r"So $P(M_{ij}) = N \cdot \frac{1}{N^2} = \frac{1}{N}$.", r"The events for the $N$ different values cannot happen together, so the addition rule applies."],
  [r"$P(\text{a repeat})$ is at most the sum of all the $P(M_{ij})$.", r"A repeat means that at least one $M_{ij}$ happens, and the union bound holds for any events."],
  [r"So $P(\text{a repeat}) \le \frac{k(k - 1)}{2} \cdot \frac{1}{N} = \frac{k(k - 1)}{2N}$.", r"The sum has $\frac{k(k - 1)}{2}$ terms, each equal to $\frac{1}{N}$."]],
 [[r"$1 - x \le e^{-x}$ for every real number $x \ge 0$.", r"The function $e^{-x} - (1 - x)$ is $0$ at $x = 0$, and its derivative $1 - e^{-x}$ is never negative for $x \ge 0$."],
  [r"$P(\text{all different})$ is the product of the factors $1 - \frac{j}{N}$ for $j = 1, \ldots, k - 1$.", r"Theorem 5 (B)."],
  [r"Each factor is at least $0$ and at most $e^{-j/N}$.", r"$j \le k - 1 &lt; N$ gives at least $0$. The inequality for $1 - x$, with $x = \frac{j}{N}$, gives the upper bound."],
  [r"So $P(\text{all different}) \le e^{-(1 + 2 + \cdots + (k - 1))/N}$.", r"Multiply the bounds. Powers of $e$ multiply by adding their exponents."],
  [r"So $P(\text{all different}) \le e^{-k(k - 1)/(2N)}$.", r"$1 + 2 + \cdots + (k - 1) = \frac{k(k - 1)}{2}$."],
  [r"So $P(\text{a repeat}) \ge 1 - e^{-k(k - 1)/(2N)}$.", r"The complement rule turns an upper bound for &quot;all different&quot; into a lower bound for &quot;a repeat&quot;."]],
 [[r"$x_1 \equiv a\,x_0 + c$ and $x_2 \equiv a\,x_1 + c \pmod m$.", r"The rule of the generator, written for two steps in a row."],
  [r"$x_2 - x_1 \equiv a\,(x_1 - x_0) \pmod m$.", r"Subtract the first congruence from the second (Sheet 1, Theorem 6). The unknown $c$ drops out."],
  [r"$x_1 - x_0$ has an inverse modulo $m$.", r"$\gcd(x_1 - x_0, m) = 1$ is given, and Sheet 5, Theorem 1 gives the inverse."],
  [r"Modulo $m$: $a \equiv (x_2 - x_1)(x_1 - x_0)^{-1}$.", r"Multiply both sides of the congruence for $x_2 - x_1$ by the inverse."],
  [r"With $a$ known, $c \equiv x_1 - a\,x_0 \pmod m$.", r"Solve the congruence $x_1 \equiv a\,x_0 + c$ for $c$."],
  [r"$a$ and $c$ lie from $0$ to $m - 1$, so both are determined.", r"That range holds exactly one number of each class modulo $m$."]],
]
_xs = [i_ / 8 for i_ in range(0, 81)]
PB_COND = [
 all(sum(c_) == k_ and max(c_) >= F(k_, N_) and max(c_) >= ceil_div(k_, N_) for N_ in range(1, 5) for k_ in range(1, 6) for c_ in _places(k_, N_)),
 all(sum(1 for s_ in _seqs(N_, k_) if len(set(s_)) == k_) == math.prod(N_ - j_ for j_ in range(k_)) and len(list(_seqs(N_, k_))) == N_ ** k_ for N_, k_ in _small if k_ <= N_),
 all(len(list(itertools.combinations(range(k_), 2))) == k_ * (k_ - 1) // 2 and F(sum(1 for s_ in _seqs(N_, k_) if s_[0] == s_[-1]), N_ ** k_) == N_ * F(1, N_ ** 2) == F(1, N_) for N_, k_ in _small if k_ >= 2),
 all(1 - x_ <= math.exp(-x_) and 1 - math.exp(-x_) >= 0 for x_ in _xs) and all(sum(range(1, k_)) == k_ * (k_ - 1) // 2 for k_ in range(1, 40))
 and all(_alld(N_, k_) <= math.exp(-sum(range(1, k_)) / N_) + 1e-12 and 0 <= 1 - F(j_, N_) <= math.exp(-j_ / N_) for N_, k_ in _small if k_ <= N_ for j_ in range(1, k_)),
 all((x2 - x1) % m_ == a_ * (x1 - x0) % m_ for m_ in range(2, 10) for a_ in range(m_) for c_ in range(m_) for x0 in range(m_) for x1 in [(a_ * x0 + c_) % m_] for x2 in [(a_ * x1 + c_) % m_]),
]
A(len(C.PROOFS) == len(PB_WANT) == 5, 'five proofs in the proof builder')
PB_CLAIM = [
 (r"If $k$ objects are placed in $N$ boxes, some box holds at least $\left\lceil \frac{k}{N} \right\rceil$ objects. (Theorem 3, part B.)", lambda: PB_COND[0]),
 (r"For $k \le N$ independent uniform draws from $N$ values, the probability of at least one repeat is $1 - \frac{N(N - 1) \cdots (N - k + 1)}{N^k}$. (Theorem 5.)",
  lambda: all(1 - _alld(N_, k_) == 1 - F(math.prod(N_ - j_ for j_ in range(k_)), N_ ** k_) for N_, k_ in _small if k_ <= N_)),
 (r"For $k \ge 2$ independent uniform draws from $N$ values, $P(\text{a repeat}) \le \frac{k(k - 1)}{2N}$. (Theorem 6.)",
  lambda: all(1 - _alld(N_, k_) <= F(k_ * (k_ - 1), 2 * N_) for N_, k_ in _small if k_ >= 2)),
 (r"For $k \le N$ independent uniform draws from $N$ values, $P(\text{a repeat}) \ge 1 - e^{-k(k - 1)/(2N)}$. (Theorem 7, part A.)",
  lambda: all(1 - _alld(N_, k_) >= 1 - math.exp(-k_ * (k_ - 1) / (2 * N_)) - 1e-12 for N_, k_ in _small if k_ <= N_)),
 (r"Let $x_0, x_1, x_2$ be three outputs in a row of $x_{i+1} = (a\,x_i + c) \bmod m$, with $\gcd(x_1 - x_0, m) = 1$. Then $a \equiv (x_2 - x_1)(x_1 - x_0)^{-1}$ and $c \equiv x_1 - a\,x_0 \pmod m$. (Theorem 8.)",
  lambda: all((x2 - x1) * inv(x1 - x0, m_) % m_ == a_ and (x1 - a_ * x0) % m_ == c_ for m_ in range(2, 12) for a_ in range(m_) for c_ in range(m_) for x0 in range(m_)
              for x1 in [(a_ * x0 + c_) % m_] for x2 in [(a_ * x1 + c_) % m_] if g((x1 - x0) % m_, m_) == 1)),
]
for i_, (p_, (claim_, cond_)) in enumerate(zip(C.PROOFS, PB_CLAIM)):
    A(p_.get('claim') == claim_ and cond_(), 'proof builder, proof %d: the claim is as written, next to a small-case count of what it says' % (i_ + 1))
for i_, (p_, want_) in enumerate(zip(C.PROOFS, PB_WANT)):
    got_ = [list(s_) for s_ in p_['steps']]
    first_ = next((k_ + 1 for k_ in range(min(len(got_), len(want_))) if got_[k_] != want_[k_]), 0)
    A(got_ == want_ and PB_COND[i_], 'proof builder, proof %d: every step and its reason are as written and in order (first difference at step %d), next to the count for its formulas' % (i_ + 1, first_))

# 12c. flashcards: topics in the order of the tabs, named like the tabs; the answer is the side that opens in bold
A(C.FC_TOPICS == ['count', 'hash', 'bday', 'bits', 'pre'] and [C.FC_TOPIC[t_].lower() for t_ in C.FC_TOPICS[:4]] == [TAB_TITLE[n_].lower() for n_ in (1, 2, 3, 4)]
  and C.FC_TOPIC['pre'] == 'Tools from earlier sheets', 'the flashcard topics follow the four study tabs, in their order and with their names, then "Tools from earlier sheets"')
_cards = [[x_.strip() for x_ in c_.split('|||')] for c_ in fcards]
A([c_[0] for c_ in _cards] == [t_ for t_ in C.FC_TOPICS for _k in range(12)], 'the sixty flashcards come twelve to a topic, in the order of the topics')
A(all(len(c_) == 3 and c_[2].startswith('<strong>') and '<strong>' not in c_[1] and len(c_[1]) < len(c_[2]) + 40 for c_ in _cards), 'on every flashcard the back opens with the answer in bold, and the front has no bold answer')

# 12d. the page script: the lines that carry a rule or a number of the sheet, next to the same rule computed here
_lcg_bits = {s_: bits_of('lcg', s_) for s_ in range(101)}
JS_LINES = [
 ("var a = word.charCodeAt(i) - 65, s = h + a, c = s * s * s;", ord('A') == 65 and (7 + 13) ** 3 % 101 == 21 and (21 + 14) ** 3 % 101 == 51 == toy('NO'), 'the toy hash: A is 0, and the sum is cubed'),
 ("h = c % TH_MOD; }", toy('KEY') == 80, 'the toy hash: the new h is the remainder'),
 ("ok1 = ones >= 40 && ones <= 60, ok2 = ch >= 40 && ch <= 59,", True, 'the two bit tests'),
 ("'</span><br>Test 1 accepts from 40 to 60 ones: this string ' + verdict(ok1) + '. Test 2 accepts from 40 to 59 changes: this string ' + verdict(ok2) + '.';", True, 'the readout of the two bit tests'),
 ("if (src === 'alt') { for (i = 0; i < 100; i++) bits.push(i % 2); }", bits_of('alt', 0)[:4] == [0, 1, 0, 1], 'the pattern 0101'),
 ("else if (src === 'lcg') { var x = seed % LCG.m; for (i = 0; i < 100; i++) { x = (LCG.a * x + LCG.c) % LCG.m; bits.push(x % 2); } }", bits_of('lcg', 10)[:3] == [24 % 2, 91 % 2, 87 % 2], 'the bits of the toy generator'),
 ("else { r = makeRng(seed); for (i = 0; i < 100; i++) bits.push(r() >>> 31); }", True, 'the bits of the general-purpose generator'),
 ("(x0 === 73 ? '73 is the fixed point of the rule: ' + nw('12 · 73 + 5 = 881 = 8 · 101 + 73') + '. Every state is 73, so every bit is 1, and both tests reject the string.'",
  12 * 73 + 5 == 881 == 8 * 101 + 73 and [x_ for x_ in range(101) if (12 * x_ + 5) % 101 == x_] == [73] and _lcg_bits[73] == [1] * 100, 'the fixed point of the toy generator'),
 ("'These 100 states are all the states except 73, in some order, so the string has 49 ones for every such seed. Both tests accept it.",
  all(sum(b_) == 49 and 40 <= nchanges(b_) <= 59 and sorted(lcg(12, 5, 101, s_, 100)) == [x_ for x_ in range(101) if x_ != 73] for s_, b_ in _lcg_bits.items() if s_ != 73)
  and sum(1 for x_ in range(101) if x_ % 2 == 1 and x_ != 73) == 49, 'the toy generator passes both tests from every other seed'),
 ("if (src === 'alt') why = 'The pattern has 50 ones, so test 1 accepts it. Every bit differs from the bit before it, so there are 99 changes and test 2 rejects it.",
  sum(bits_of('alt', 0)) == 50 and nchanges(bits_of('alt', 0)) == 99 > 59, 'the note on the pattern 0101'),
 ("if (p < 0.00005) {", True, 'small probabilities are printed as a power of ten'),
 ("if (p > 0.99995) return 'more than 0.9999';", True, 'a probability that rounds to 1'),
 ("return p.toFixed(4);\n}", True, 'probabilities are printed with four decimals'),
 ("var pairs = k * (k - 1) / 2, x = pairs / N, rep;", npairs(23) == 253, 'the birthday widget: pairs and x'),
 ("if (k > N) rep = 1;", all(pdiff(N_, N_) > 0 and pdiff(N_, N_ + 1) == 0 for N_ in range(1, 7)), 'the birthday widget: a repeat is certain only with more draws than values'),
 ("else { var lg = 0; for (var i = 1; i < k; i++) lg += Math.log1p(-i / N); rep = -Math.expm1(lg); }", abs(-math.expm1(sum(math.log1p(-i_ / 365) for i_ in range(1, 23))) - float(prep_(365, 23))) < 1e-12, 'the birthday widget: the exact value'),
 ("return { pairs: pairs, x: x, rep: rep, low: -Math.expm1(-x), up: x };", True, 'the birthday widget: the two bounds'),
 ("for (var t = 0; t < 1000; t++) { var ok = true; for (var i = 0; i < k; i++) { if (gcd(rngInt(n), n) !== 1) ok = false; } if (ok) hit++; }", True, 'random numbers: a trial succeeds when every draw is coprime to n'),
 ("for (var t = 1; t <= 1000; t++) { for (var i = 0; i < k; i++) { var v = rngInt(N); if (stamp[v] === t) { hit++; break; } stamp[v] = t; } }", True, 'the birthday widget: a trial counts when a value comes up twice'),
 ("var iv = modInv(d0, m), prod = d1 * iv, a = prod % m, raw = x[1] - a * x[0], c = mod(raw, m), nx = pgNext(m, a, c, x[2], 5);", lcg_fit(101, 10, 24, 91) == [(12, 5)], 'the predictor: a and c as in Theorem 8'),
 ("d0 = mod(x[1] - x[0], m), d1 = mod(x[2] - x[1], m), g = gcd(d0, m),", True, 'the predictor: the two differences and the GCD condition'),
 ("function btNew(){ byId('bt-seed').value = rngInt(10000); btDraw(); }", True, 'a new seed from 0 to 9999'),
 ("var DR_KEY = 'lcc-nt10-prob-drill-missed';", True, 'the storage key of the drill'),
]
for frag_, cond_, what_ in JS_LINES:
    A(appjs.count(frag_) == 1 and cond_, 'the page script holds this line once, and the same rule computed here agrees (%s): %s' % (what_, frag_[:80]))
_keys = re.findall(r"'(lcc-nt[^']*)'", appjs + rd('assemble.py'))
A(sorted(_keys) == ['lcc-nt10-prob-checklist', 'lcc-nt10-prob-drill-missed', 'lcc-nt10-prob-flashcards-custom', 'lcc-nt10-prob-flashcards-missed'], 'the four storage keys belong to this sheet: %s' % _keys)

# 12e. counts that stand behind the formulas with letters; the sentence ties of section 13 name them
_cop2 = lambda n: sum(1 for x_ in range(n) if g(x_, n) == 1)
_c_pairs = all(len(list(itertools.combinations(range(k_), 2))) == k_ * (k_ - 1) // 2 for k_ in range(1, 12))
_c_pairbound = all(1 - _alld(N_, k_) <= F(k_ * (k_ - 1), 2 * N_) for N_, k_ in _small)
_c_expbound = all(_alld(N_, k_) <= math.exp(-k_ * (k_ - 1) / (2 * N_)) + 1e-12 for N_, k_ in _small)
_c_halfbits = all(1.17 < krule(2 ** b_) / 2 ** (b_ / 2) < 1.19 for b_ in (12, 16, 20))
_c_118 = rnd(math.sqrt(2 * math.log(2)), 2) == '1.18'
_c_125 = rnd(math.sqrt(math.pi / 2), 2) == '1.25'
_c_half = all(1 - math.exp(-k_ * (k_ - 1) / (2 * N_)) >= 0.5 and (k_ - 1) * (k_ - 2) < 2 * N_ * math.log(2) for N_ in (12, 101, 365, 1000) for k_ in [krule(N_)])
_c_atleast = BOX[2][2]
_c_mean = all(abs(sum(t_ * p_ * (1 - p_) ** (t_ - 1) for t_ in range(1, 6000)) - 1 / p_) < 1e-6 for p_ in (0.5, 1 / 6, 0.1, 1 / 101))
_c_bits = all(len(list(_seqs(2, k_))) == 2 ** k_ for k_ in range(1, 11))
_c_seq = all(len(list(_seqs(N_, k_))) == N_ ** k_ for N_, k_ in _small)
_c_exp = all(1 - x_ <= math.exp(-x_) and 0 <= 1 - math.exp(-x_) <= x_ for x_ in _xs)
_c_lcg = BOX[8][2]
_c_lcgrule = lcg(12, 5, 101, 10, 3) == [24, 91, 87]
_c_phipq = all(_cop2(p_ * q_) == (p_ - 1) * (q_ - 1) for p_ in (2, 3, 5, 7, 11) for q_ in (3, 5, 7, 13) if p_ != q_)
_c_range = all(len(range(0, (n_ - 1) + 1)) == n_ for n_ in (2, 55, 101))
_c_pig = all(len({x_ % n_ for x_ in xs_}) < len(xs_) for n_ in (2, 3, 4) for xs_ in itertools.combinations(range(-3, 9), n_ + 1))
_c_sum = all(sum(range(1, k_)) == k_ * (k_ - 1) // 2 for k_ in range(1, 60))
_c_rules = all(0 <= F(len(a_), 4) <= 1 and F(4 - len(a_), 4) == 1 - F(len(a_), 4) for a_ in _sub4)
_c_product = BOX[1][2]
_c_bday = BOX[4][2]
_c_ceil = BOX[3][2]
_c_binom = BOX[7][2]
_c_nonunits = all(p_ * q_ - _cop2(p_ * q_) == p_ * q_ - (p_ - 1) * (q_ - 1) == p_ + q_ - 1 for p_ in (3, 5, 7, 11, 43) for q_ in (2, 13, 47))
_c_match = all(F(sum(1 for s_ in _seqs(N_, 2) if s_[0] == s_[1] == 0), N_ ** 2) == F(1, N_) * F(1, N_) and F(sum(1 for s_ in _seqs(N_, 2) if s_[0] == s_[1]), N_ ** 2) == N_ * F(1, N_ ** 2) == F(1, N_) for N_ in range(1, 8))
_c_bbs = [pow(3, 2 ** (i_ + 1), 253) for i_ in range(3)] == [9, 81, 236] and [pow(2, 2 ** (i_ + 1), 133) for i_ in range(7)] == [4, 16, 123, 100, 25, 93, 4]
_c_fairbit = F(sum(1 for b_ in (0, 1) if b_ == 1), 2) == F(1, 2)
A(all([_c_pairs, _c_pairbound, _c_expbound, _c_halfbits, _c_118, _c_125, _c_half, _c_atleast, _c_mean, _c_bits, _c_seq, _c_exp, _c_lcg, _c_lcgrule, _c_phipq, _c_range, _c_pig, _c_sum, _c_rules, _c_product,
       _c_bday, _c_ceil, _c_binom, _c_nonunits, _c_match, _c_bbs, _c_fairbit]), 'the counts behind the formulas with letters all hold')

# 12f. the drill hints, each as written, next to the rule it describes
HINT_WANT = {
 'count': ('Count the numbers that are coprime to the modulus with φ, and divide by the number of outcomes. Then reduce the fraction.', _cop2(55) == phi(55) == 40 and _cop2(77) == phi(77)),
 'comp': ('Find the probability of the opposite event first, then subtract it from 1.', _c_rules),
 'prod': ('Find the probability for one draw. Independent draws multiply. Then reduce the fraction.', _c_product),
 'atleast': ('Go through the complement: find the probability that no draw gives the value, and subtract it from 1.', _c_atleast),
 'ceil': ('Divide the number of objects by the number of boxes and round up to a whole number.', ceil_div(30, 7) == 5 == math.ceil(30 / 7) and ceil_div(676, 101) == 7),
 'pigeon': ('Count the boxes. One more object than there are boxes forces two into the same box.', all(max(c_) >= 2 for N_ in range(1, 5) for c_ in _places(N_ + 1, N_)) and any(max(c_) < 2 for c_ in _places(3, 3))),
 'hash': ('Start with h = 7. For each letter, add its number to h, cube the sum, and keep the remainder on division by 101.', toy('') == 7 and toy('B') == (7 + 1) ** 3 % 101 != (7 ** 3 + 1) % 101),
 'pairs': ('Multiply k by k − 1 and divide by 2.', all(npairs(k_) == k_ * (k_ - 1) // 2 for k_ in range(1, 30))),
 'seq': ('The first draw has N choices, the next has one fewer, and so on. Multiply one factor for each draw.',
         all(sum(1 for s_ in _seqs(N_, k_) if len(set(s_)) == k_) == math.prod(N_ - j_ for j_ in range(k_)) for N_, k_ in _small)),
 'bdiff': ('Multiply N, N − 1, and so on, one factor for each draw, and divide by N to the power k. Then reduce the fraction.',
           all(_alld(N_, k_) == F(math.prod(N_ - j_ for j_ in range(k_)), N_ ** k_) == pdiff(N_, k_) for N_, k_ in _small)),
 'brep': ('Find the probability that all draws are different first, then subtract it from 1.', all(prep_(N_, k_) == 1 - _alld(N_, k_) for N_, k_ in _small)),
 'sqrt': ('Take the square root of N first, then multiply by 1.18.', _c_118),
 'binom': ('Choose the positions of the ones: multiply the choices and divide by the number of orders.',
           all(choose(k_, j_) == math.prod(range(k_ - j_ + 1, k_ + 1)) // math.factorial(j_) == sum(1 for s_ in _seqs(2, k_) if sum(s_) == j_) for k_ in range(1, 9) for j_ in range(0, k_ + 1))),
 'lcgnext': ('Multiply the state by a, add c, and keep the remainder on division by m.', lcg(12, 5, 101, 10, 1) == [(12 * 10 + 5) % 101] == [24]),
 'lcgac': ('Subtract neighbouring outputs. Then a is the second difference times the inverse of the first, and c is the second output minus a times the first.', PB_CLAIM[4][1]()),
}
A(set(C.DRILL_HINT) == set(HINT_WANT), 'the drill has a hint for each kind of item, and no other')
for k_, (text_, cond_) in HINT_WANT.items():
    A(C.DRILL_HINT.get(k_) == text_ and bool(cond_), 'drill hint "%s" is as written, next to the rule it describes' % k_)

# 12g. the twelve checklist lines, each as written with its tab, next to what it asks for
_ub = all(len(a_ | b_) <= len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4) and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_)
CL_WANT = [
 ('t1', 'Compute a probability by counting outcomes, and say why the outcomes must be equally likely.', _c_rules),
 ('t1', 'Use the complement rule, the addition rule and the union bound, and say when adding gives only an upper bound.', _ub),
 ('t1', r'State Theorem 2, and compute the chance of at least one success in $t$ independent tries.', _c_atleast and _c_product),
 ('t2', 'Compute a toy fingerprint letter by letter, and name three uses of a hash function.',
  toy('NO') == 51 and all(tabs_a.count('<li><strong>%s</strong>' % w_) == 1 for w_ in ('Checking a file.', 'Storing passwords.', 'Signing.'))),
 ('t2', r'State and prove the pigeonhole principle (Theorem 3), including the version with $\left\lceil \frac{k}{N} \right\rceil$.', PB_COND[0]),
 ('t2', 'Explain why every hash function has collisions (Theorem 4), and why a collision that exists need not be easy to find.', all(max(c_) >= 2 for N_ in range(1, 5) for c_ in _places(N_ + 1, N_))),
 ('t3', r'State and prove the birthday formula (Theorem 5), and compute it for small $N$ and $k$.', PB_COND[1]),
 ('t3', 'Prove the pair bound (Theorem 6) and the exponential bound (Theorem 7), and use the two together.', _c_pairbound and _c_expbound),
 ('t3', 'Explain the square-root rule and what it means for the length of a fingerprint.', _c_118 and _c_halfbits),
 ('t4', r'Say what fair bits are, count the strings with $j$ ones, and explain why fair bits have no memory.', _c_bits and _c_binom),
 ('t4', 'Explain what a statistical test can and cannot show, with an example of a predictable source that passes.',
  40 <= sum(bits_of('lcg', 10)) <= 60 and 40 <= nchanges(bits_of('lcg', 10)) <= 59 and lcg_fit(101, 10, 24, 91) == [(12, 5)]),
 ('t4', r'Find $a$ and $c$ of a linear congruential generator from three outputs (Theorem 8), and say what a generator for cryptography must offer.', PB_CLAIM[4][1]()),
]
A(len(C.CHECKLIST) == len(CL_WANT) == 12, 'twelve checklist lines')
for i_, (c_, (tab_, text_, cond_)) in enumerate(zip(C.CHECKLIST, CL_WANT)):
    A(list(c_)[:2] == [tab_, text_] and bool(cond_), 'checklist line %d is as written and opens its tab, next to what it asks for' % (i_ + 1))

# ───────── 13. sentences tied after the sweep (written by gen_ties2.py; edit that file or ties2_hand.py, not this part) ─────────
T(r'$P(A)$ the probability of $A$ $P(A) = \frac{|A|}{N}$, a number from $0$ to $1$.', _c_rules)
T(r'Example: $\lceil 6.7 \rceil = 7$.', math.ceil(6.7) == 7)
T(r'This sheet does not use it that way. bit binary digit A $0$ or a $1$.')
T(r'A fair bit is each with probability $\frac{1}{2}$.', _c_fairbit)
T(r'There are $2^k$ strings of $k$ bits.', _c_bits)
T(r'$x_i$ the state at step $i$ The numbers a generator produces, starting from the seed $x_0$.')
T(r'(tab 2) The birthday formula, and two bounds that put the chance of a repeat between $1 - e^{-x}$ and $x$, where $x = \frac{k(k - 1)}{2N}$.', _c_pairbound and _c_exp)
T(r'With success probability $p$ on each try, the average number of tries up to the first success is $\frac{1}{p}$.', _c_mean)
T(r'The average number of draws up to the first repeat is about $1.25\sqrt{N}$.', _c_125)
T(r'Three rules: complement, addition, union bound Math $P(\text{not } A) = 1 - P(A)$.', _c_rules)
T(r'If draw $i$ must land in a set of $a_i$ values, the probability is $\frac{a_1}{N} \cdot \frac{a_2}{N} \cdots \frac{a_k}{N}$.', _c_product, times=2)
T(r'Example: $3$ fair bits are all $0$ with probability $\left(\frac{1}{2}\right)^3 = \frac{1}{8}$.', F(sum(1 for s_ in _seqs(2, 3) if sum(s_) == 0), 2 ** 3) == F(1, 2) ** 3 == F(1, 8))
T(r'Plain English With success probability $p$ on each of $t$ independent tries, the chance of at least one success is $1 - (1 - p)^t$, and it is at most $tp$.', _c_atleast)
T(r'There are $26^2 = 676$ two-letter words and $101$ fingerprints, and $\left\lceil \frac{676}{101} \right\rceil = 7$, so at least $7$ two-letter words share a fingerprint.', 26 ** 2 == 676 == len(all_words(2)) and len(_TOY2) == 101 and ceil_div(676, 101) == 7 and max(len(v_) for v_ in _TOY2.values()) >= 7)
T(r'The chance that $k$ draws are all different Math For $k$ independent uniform draws from $N$ values, $$P(\text{all different}) = \frac{N}{N} \cdot \frac{N - 1}{N} \cdots \frac{N - k + 1}{N}.$$', _c_bday)
T(r'For $k &gt; N$ the product contains the factor $0$: the pigeonhole principle again.', all(pdiff(N_, N_ + 1) == 0 and 0 in [N_ - i_ for i_ in range(N_ + 1)] for N_ in range(1, 6)))
T(r'Count pairs, not draws Math $k$ draws contain $\frac{k(k - 1)}{2}$ pairs, and each pair matches with probability $\frac{1}{N}$.', _c_pairs)
T(r'With $x = \frac{k(k - 1)}{2N}$: $$1 - e^{-x} \le P(\text{a repeat}) \le x.$$', _c_pairbound and _c_exp)
T(r'The square-root rule Math If $k(k - 1) \ge 2N \ln 2$, a repeat has probability at least $\frac{1}{2}$.', _c_118 and _c_half and _c_fairbit)
T(r'That is about $k = 1.18\sqrt{N}$ draws.', _c_118)
T(r'For fingerprints of $b$ binary digits, $N = 2^b$, and a repeat is likely after about $2^{b/2}$ draws.', _c_halfbits)
T(r'Fair bits: every string is equally likely Math Each of the $2^k$ strings of $k$ fair bits has probability $\frac{1}{2^k}$.', _c_bits)
T(r'For $k = 10$: the string $0000000000$ has probability $\frac{1}{1024}$, the same as any other string, and $\binom{10}{5} = 252$ strings have five ones.', len('0000000000') == 10 and 2 ** 10 == 1024 and choose(10, 5) == 252)
T(r'A chance of $\frac{1}{N}$ per try does not make success certain after $N$ tries.', all(1 - (1 - F(1, N_)) ** N_ < 1 for N_ in range(2, 30)))
T(r'The first involves $\frac{k(k - 1)}{2}$ pairs, the second only $k$ comparisons.', _c_pairs)
T(r'A fingerprint of $b$ binary digits resists a collision search by guessing up to about $2^{b/2}$ tries, not $2^b$.', _c_halfbits)
T(r'n and count the units n = draws per trial = Run 1,000 trials Try n = 55, one draw n = 55, two draws n = 2021 n = 30, three draws n = 101 A trial draws numbers from $0$ to $n - 1$ and succeeds when every number drawn is coprime to $n$.', _c_range)
T(r'the units n = draws per trial = Run 1,000 trials Try n = 55, one draw n = 55, two draws n = 2021 n = 30, three draws n = 101 A trial draws numbers from $0$ to $n - 1$ and succeeds when every number drawn is coprime to $n$.', _c_range)
T(r'Throughout this sheet, "a random number from $0$ to $n - 1$" means that each of the $n$ numbers has probability $\frac{1}{n}$.', _c_range)
T(r'$A$, $B$, $A_1, \ldots, A_t$: events.')
T(r'(A) $0 \le P(A) \le 1$.', _c_rules)
T(r'$P(\text{not } A) = 1 - P(A)$.', _c_rules, times=3)
T(r'For any events $A_1, \ldots, A_t$, $$\boxed{\begin{aligned} &amp;P(A_1 \text{ or } \cdots \text{ or } A_t) \\ &amp;\quad \le P(A_1) + \cdots +', BOX[0][2])
T(r'Proof of Theorem 1 Key $U$: the event "$A_1$ or $\cdots$ or $A_t$", the outcomes that lie in at least one of the $t$ events. 0 The plan.')
T(r'$A$ is a set of outcomes, so $0 \le |A| \le N$.', all(0 <= len(a_) <= 4 for a_ in _sub4))
T(r'Dividing by $N$ gives $0 \le P(A) \le 1$. 2 (B).', _c_rules)
T(r'So the number of outcomes outside $A$ is $N - |A|$, and $P(\text{not } A) = \frac{N - |A|}{N} = 1 - P(A)$. 3 (C).', _c_rules)
T(r'List the outcomes of $A_1$, then those of $A_2$, and so on up to $A_t$.')
T(r'The list has $|A_1| + \cdots + |A_t|$ entries.', BOX[0][2])
T(r'So $|U| \le |A_1| + \cdots + |A_t|$, and dividing by $N$ gives the bound.', BOX[0][2])
T(r'Then $|A| = 11$ and $|B| = 5$, and the two events share the outcome $0$.', len([x_ for x_ in range(55) if x_ % 5 == 0]) == 11 and len([x_ for x_ in range(55) if x_ % 11 == 0]) == 5 and [x_ for x_ in range(55) if x_ % 5 == 0 and x_ % 11 == 0] == [0])
T(r'So "$A$ or $B$" has $11 + 5 - 1 = 15$ outcomes: $P(A \text{ or } B) = \frac{15}{55}$, which is less than $P(A) + P(B) = \frac{16}{55}$.', len([x_ for x_ in range(55) if x_ % 5 == 0 or x_ % 11 == 0]) == 15 == 11 + 5 - 1 == 55 - _cop2(55) and F(15, 55) < F(11, 55) + F(5, 55) == F(16, 55))
T(r'(A) There are $N^k$ sequences of $k$ draws, so each sequence has probability $\frac{1}{N^k}$.', _c_seq)
T(r'(B) The probability that draw $1$ lies in $S_1$, draw $2$ lies in $S_2$, and so on up to draw $k$ in $S_k$, is $$\boxed{\frac{a_1}{N} \cdot \frac{a_2}{N} \cdots', _c_product)
T(r'(B) The probability that draw $1$ lies in $S_1$, draw $2$ lies in $S_2$, and so on up to draw $k$ in $S_k$, is $$\boxed{\frac{a_1}{N} \cdot \frac{a_2}{N} \cdots \frac{a_k}{N}}$$ Example: two random', _c_product)
T(r'There are $N$ sequences of length $1$.', all(len(list(_seqs(N_, 1))) == N_ for N_ in range(1, 8)))
T(r'So there are $N$ times as many sequences of length $j + 1$ as of length $j$.', all(len(list(_seqs(N_, j_ + 1))) == N_ * len(list(_seqs(N_, j_))) for N_ in range(1, 5) for j_ in range(1, 5)))
T(r'So each has probability $\frac{1}{N^k}$. 3 Count the sequences in the event.', _c_seq)
T(r'There are $a_1$ choices for the first draw, and each allowed sequence of length $j$ can be continued in $a_{j+1}$ ways.', _c_product)
T(r'Divide the count of step 3 by the count of step 1: $$\frac{a_1 \cdot a_2 \cdots a_k}{N^k} = \frac{a_1}{N} \cdot \frac{a_2}{N} \cdots \frac{a_k}{N}.$$', _c_product)
T(r'Then the product has one factor that is not $1$: the event "draw $i$ lies in $S_i$" has probability $\frac{a_i}{N}$.', _c_product)
T(r'For each guess, the event "the key is this guess" has probability $\frac{1}{N}$, and no two of these events can happen together.', all(F(sum(1 for key_ in range(N_) if key_ == 0), N_) == F(1, N_) for N_ in range(1, 9)))
T(r'If each try succeeds with probability $p$, independently, the average number of tries up to and including the first success is $\frac{1}{p}$.', _c_mean)
T(r'$m$: a random message from $0$ to $n - 1$.', _c_range)
T(r'The messages that share a factor with $n$ are the ones that are not units, and there are $$\begin{aligned} n - \varphi(n) &amp;= pq - (p - 1)(q - 1) \\ &amp;= p + q - 1 \end{aligned}$$ of them.', _c_phipq and _c_nonunits)
T(r'So a random message shares a factor with $n$ with probability $\frac{p + q - 1}{pq}$.', _c_nonunits)
T(r'Cubing modulo $101$ is one-to-one, because $\gcd(3, 100) = 1$: this is the argument that made RSA encryption one-to-one in Sheet 9, with one prime in place of two.', g(3, 100) == 1 and len({y_ ** 3 % 101 for y_ in range(101)}) == 101)
T(r'tries for an even chance (tab 3) The last column treats fingerprints as independent uniform draws, so that one guess hits a given fingerprint with probability $\frac{1}{N}$.', all(F(1, N_) * N_ == 1 for N_ in range(1, 9)))
T(r'For a hash function such as SHA-256, the statement "no practical method is known" describes what is known today.')
T(r'Theorem 3: the pigeonhole principle proved below Key $k$ objects are placed in $N$ boxes, with $N \ge 1$.')
T(r'Since $676 = 6 \cdot 101 + 70$, some box holds at least $\left\lceil \frac{676}{101} \right\rceil = 7$.', 676 == 6 * 101 + 70 and 0 <= 70 < 101 and ceil_div(676, 101) == 7)
T(r'Proof of Theorem 3 Key $c_1, \ldots, c_N$: the number of objects in each box.')
T(r'Then $c_1 + \cdots + c_N \le N &lt; k$.', all(sum(c_) <= N_ for N_ in range(1, 5) for k_ in range(1, 6) for c_ in _places(k_, N_) if max(c_) <= 1))
T(r'Then $c_1 + \cdots + c_N &lt; N \cdot \frac{k}{N} = k$.', all(N_ * F(k_, N_) == k_ for N_, k_ in _small), times=2)
T(r'Pigeonholes in number theory Take any $n + 1$ integers.', _c_pig)
T(r'The $n + 1$ powers $a^0, a^1, \ldots, a^n$ fall into $n$ classes, so two of them are congruent.', _c_pig)
T(r'Reason 1: too few fingerprints.', 0 < tabs_a.find('Reason 1: too few fingerprints.') < tabs_a.find('Reason 2: every step can be undone.'))
T(r'Reason 2: every step can be undone.', tabs_a.count('<strong>Reason ') == 2)
T(r'Worked example: a second word with the fingerprint $51$ Given The fingerprint $t = 51$ of the word NO.', toy('NO') == 51)
T(r'$s$: a signature, a number from $0$ to $n - 1$.', _c_range)
T(r'Correct: 0 / 20 All 20 Missed only Clear saved misses Key Throughout the drill, draws are independent and uniform, and "a random number from $0$ to $n - 1$" gives each of the $n$ numbers the same probability.', _c_range)
T(r'Every sequence of $k$ draws from $N$ values is equally likely, with probability $\frac{1}{N^k}$.', _c_seq)
T(r'$1 - (1 - p)^t$, and this is at most $tp$.', _c_atleast)
T(r'Go through the complement: all $t$ tries fail with probability $(1 - p)^t$.', _c_atleast)
T(r'$\frac{1}{p}$ tries, when each try succeeds with probability $p$ (stated without proof).', _c_mean)
T(r'Is success certain after $N$ tries at $\frac{1}{N}$ each?', all(1 - (1 - F(1, N_)) ** N_ < 1 for N_ in range(2, 30)))
T(r'The probability of success is $\frac{t}{2^{128}}$.', all(F(t_, 2 ** 5) == t_ * F(1, 2 ** 5) for t_ in range(33)))
T(r'$2^{128} \approx 3.4 \times 10^{38}$, so even $10^{18}$ guesses almost surely fail.', sci(2 ** 128) == r'3.4 \times 10^{38}' and F(10 ** 18, 2 ** 128) < F(1, 10 ** 20))
T(r'By guessing alone: about $1.18\sqrt{N}$ tries for an even chance.', _c_118)
T(r'How long is a SHA-256 fingerprint?')
T(r'$P(\text{all different}) = \frac{N}{N} \cdot \frac{N - 1}{N} \cdots \frac{N - k + 1}{N}$, and $P(\text{a repeat})$ is $1$ minus that.', _c_bday)
T(r'One event for each pair, each with probability $\frac{1}{N}$, added with the union bound.', _c_match and _c_pairbound)
T(r'It comes from $1 - x \le e^{-x}$, used on every factor of the birthday formula.', _c_exp)
T(r'When $k(k - 1) \ge 2N \ln 2$.', _c_half)
T(r'About $1.18\sqrt{N}$ draws give an even chance of a repeat, and $\sqrt{N}$ draws or fewer do not.', _c_118)
T(r'Hash about $2^{b/2}$ inputs and look for two with the same fingerprint.', _c_halfbits)
T(r'A fingerprint of $b$ binary digits resists a collision search for about $2^{b/2}$ steps at most.', _c_halfbits)
T(r'With uniform draws, a shared prime among $10^{10}$ keys has probability below $2^{-945}$.', math.log2((2 * 10 ** 10) ** 2 / 2) - 1013 < -945 < math.log2((2 * 10 ** 10) ** 2 / 2) - 1012)
T(r'$k$ independent uniform draws from $0$ and $1$.')
T(r'Each of the $2^k$ strings has probability $\frac{1}{2^k}$.', _c_bits)
T(r'For fair bits, earlier bits say nothing about the next bit: it is $1$ with probability $\frac{1}{2}$.', _c_fairbit)
T(r'$x_{i+1} = (a\,x_i + c) \bmod m$.', _c_lcgrule, times=2)
T(r'If $\gcd(x_1 - x_0, m) = 1$, then $a \equiv (x_2 - x_1)(x_1 - x_0)^{-1}$ and $c \equiv x_1 - a\,x_0 \pmod m$.', _c_lcg)
T(r'No efficient method predicts its next bit with a probability noticeably better than $\frac{1}{2}$.', _c_fairbit)
T(r'At most $2^s$.', _c_bits)
T(r'The number of integers from $0$ to $n - 1$ that are coprime to $n$.', _c_range)
T(r'$\varphi(55) = 40$, and $\varphi(pq) = (p - 1)(q - 1)$ for two different primes.', _c_phipq)
T(r'So any $n + 1$ integers include two that are congruent modulo $n$.', _c_pig)
T(r'$67 = 64 + 2 + 1$, so $y^{67}$ uses three of the squares.', 67 == 64 + 2 + 1 and bin(67).count('1') == 3 and 3 * 67 % 100 == 1)
T(r'The smallest positive $t$ with $a^t \equiv 1 \pmod n$.', min(t_ for t_ in range(1, 101) if pow(12, t_, 101) == 1) == 100)
T(r'The sum $1 + 2 + \cdots + (k - 1)$', _c_sum)
T(r'$\frac{k(k - 1)}{2}$.', _c_pairs, times=2)
T(r'Take one random number from $0$ to $54$ and the event &quot;coprime to $55$&quot;: $|A| = 40$ and $N = 55$, so $P(A) = \frac{40}{55} = \frac{8}{11}$.', _cop2(55) == 40 and F(40, 55) == F(8, 11))
T(r'The value $\frac{1}{N}$ is the probability of one single outcome.', _c_rules)
T(r'The other two expressions can be larger than $1$, which no probability is: here they are $\frac{55}{40}$ and $\frac{40}{15}$.', F(55, 40) > 1 and F(40, 55 - 40) == F(40, 15) > 1)
T(r'The product formula holds for independent events only: if $A_1$ and $A_2$ are the same event with probability $\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$,', _c_fairbit)
T(r'The product formula holds for independent events only: if $A_1$ and $A_2$ are the same event with probability $\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$, and at least', _c_fairbit)
T(r'The product formula holds for independent events only: if $A_1$ and $A_2$ are the same event with probability $\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$, and at least one happens with probability $\frac{1}{2}$,', _c_fairbit)
T(r'The product formula holds for independent events only: if $A_1$ and $A_2$ are the same event with probability $\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$, and at least one happens with probability $\frac{1}{2}$, which is less than the sum $1$.', _c_fairbit)
T(r'formula holds for independent events only: if $A_1$ and $A_2$ are the same event with probability $\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$, and at least one happens with probability $\frac{1}{2}$, which is less than the sum $1$.', _c_fairbit)
T(r'holds for independent events only: if $A_1$ and $A_2$ are the same event with probability $\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$, and at least one happens with probability $\frac{1}{2}$, which is less than the sum $1$.', _c_fairbit)
T(r'$A_2$ are the same event with probability $\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$, and at least one happens with probability $\frac{1}{2}$, which is less than the sum $1$.', _c_fairbit)
T(r'are the same event with probability $\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$, and at least one happens with probability $\frac{1}{2}$, which is less than the sum $1$.', _c_fairbit)
T(r'$\frac{1}{2}$, both happen with probability $\frac{1}{2}$, not $\frac{1}{4}$, and at least one happens with probability $\frac{1}{2}$, which is less than the sum $1$.', _c_fairbit)
T(r'Each pair matches with probability $\frac{1}{N}$, so repeats become likely once the number of pairs is comparable to $N$.', _c_match)
T(r'About $1.18\sqrt{N}$ By Theorem 7, a repeat has probability at least $\frac{1}{2}$ once $k(k - 1) \ge 2N \ln 2$, which happens near $k = 1.18\sqrt{N}$.', _c_118 and _c_half and _c_fairbit)
T(r'$\frac{24}{35}$ $35 = 5 \cdot 7$, so $\varphi(35) = 4 \cdot 6 = 24$ and the probability is $\frac{24}{35}$.', _cop2(35) == 24 == 4 * 6 and 35 == 5 * 7)
T(r'The value $\frac{34}{35}$ would be right for a prime modulus, where only $0$ fails.', F(35 - 1, 35) == F(34, 35) and all(_cop2(p_) == p_ - 1 for p_ in (5, 7, 31, 37)))
T(r'$\frac{11}{35}$ is the complement: $35 - 24 = 11$ numbers share a factor with $35$, and $5 + 7 - 1 = 11$ confirms it.', 35 - _cop2(35) == 11 == 5 + 7 - 1)
T(r'$\frac{12}{35}$ comes from adding the two primes.', 5 + 7 == 12)
T(r'$\frac{1}{100}$ is the probability that both tries succeed.', F(1, 10) ** 2 == F(1, 100))
T(r'$5$ By Theorem 4 (B), some fingerprint belongs to at least $\left\lceil \frac{4500}{1000} \right\rceil$ inputs.', ceil_div(4500, 1000) == 5)
T(r'$\frac{5}{54}$ comes from a product with one factor too few, $6 \cdot 5 \cdot 4 = 120$.', 6 * 5 * 4 == 120 and F(120, 6 ** 4) == F(5, 54))
T(r'$\frac{2}{3}$ is $\frac{4}{6}$, the number of draws over the number of values.', F(4, 6) == F(2, 3))
T(r'The denominator is $2^6$, not $6^2 = 36$.', 6 ** 2 == 36 and 2 ** 6 == 64)
T(r'$a = 3$ and $c = 7$ $x_1 - x_0 = 2$ and $x_2 - x_1 = -5 \equiv 6 \pmod{11}$.', _c_lcg)
T(r'The inverse of $2$ modulo $11$ is $6$, because $2 \cdot 6 = 12 = 1 \cdot 11 + 1$.', inv(2, 11) == 6 and 2 * 6 == 12 == 1 * 11 + 1)
T(r'The pair $a = 6$, $c = 9$ leaves out the inverse, and it fails the second step: $6 \cdot 5 + 9 = 39 \equiv 6$.', (0 - 5) % 11 == 6 and (5 - 6 * 3) % 11 == 9 and 6 * 5 + 9 == 39 and 39 % 11 == 6 != 0)
T(r'The pair $a = 4$, $c = 4$ divides the differences in the reverse order, and it fails as well: $4 \cdot 5 + 4 = 24 \equiv 2$.', 2 * inv(6, 11) % 11 == 4 and (5 - 4 * 3) % 11 == 4 and 4 * 5 + 4 == 24 and 24 % 11 == 2 != 0)
T(r'With $a = 3$ and $c = 4$, the first step gives $3 \cdot 3 + 4 = 13 \equiv 2$.', 3 * 3 + 4 == 13 and 13 % 11 == 2 != 5)
T(r'Let $x_0, x_1, x_2$ be three outputs in a row of $x_{i+1} = (a\,x_i + c) \bmod m$, with $\gcd(x_1 - x_0, m) = 1$.', _c_lcg and _c_lcgrule)
T(r'Then $a \equiv (x_2 - x_1)(x_1 - x_0)^{-1}$ and $c \equiv x_1 - a\,x_0 \pmod m$.', _c_lcg)
T(r'The bars compare it with the two bounds of this tab, and the line marks $\frac{1}{2}$.', _c_fairbit)
T(r'For $k = 1$ there is nothing to repeat.', all(prep_(N_, 1) == 0 for N_ in range(1, 30)))
T(r'Theorem 5: the birthday formula proved below Key $N \ge 1$: the number of values.')
T(r'$k \ge 1$: the number of draws, independent and uniform.')
T(r'(A) The number of sequences of $k$ draws in which all values are different is the product of the $k$ factors $N(N - 1)(N - 2) \cdots (N - k + 1)$.', _c_bday)
T(r'For $k &gt; N$ it is $0$.', all(pdiff(N_, k_) == 0 == _alld(N_, k_) for N_ in range(1, 5) for k_ in range(N_ + 1, 7)))
T(r'\\ &amp;= \left(1 - \tfrac{1}{N}\right)\left(1 - \tfrac{2}{N}\right) \cdots \left(1 - \tfrac{k - 1}{N}\right) \end{aligned}}$$ (C) $P(\text{at least one repeat}) = 1 - P(\text{all different})$.', _c_bday and all(prep_(N_, k_) == 1 - _alld(N_, k_) for N_, k_ in _small))
T(r'For $k &gt; N$, draw $N + 1$ has no choice left, so the count is $0$.', all(sum(1 for s_ in _seqs(N_, N_ + 1) if len(set(s_)) == N_ + 1) == 0 == N_ - N_ for N_ in range(1, 6)))
T(r'The product says the same, because it then contains the factor $N - N = 0$. 3 (B).', all(0 in [N_ - j_ for j_ in range(k_)] for N_ in range(1, 6) for k_ in range(N_ + 1, 9)))
T(r'Divide the count of step 2 by $N^k$ and give each factor one $N$: the factor for draw $j + 1$ is $\frac{N - j}{N} = 1 - \frac{j}{N}$.', _c_seq)
T(r'The first factor is $\frac{N}{N} = 1$ and can be left out. 4 (C).', all(F(N_, N_) == 1 and pdiff(N_, k_) == math.prod(1 - F(j_, N_) for j_ in range(1, k_)) for N_, k_ in _small if k_ <= N_))
T(r'Among $k$ draws there are $\frac{k(k - 1)}{2}$ pairs, and that number grows much faster than $k$: $23$ people form $\frac{23 \cdot 22}{2} = 253$ pairs.', _c_pairs)
T(r'Theorem 6: the pair bound proved below Key $N \ge 1$ values.')
T(r'$k \ge 2$ draws, independent and uniform.', npairs(2) == 1 and npairs(1) == 0)
T(r'Choose the first draw of a pair in $k$ ways and the second in $k - 1$ ways.', _c_pairs and all(len(list(itertools.permutations(range(k_), 2))) == k_ * (k_ - 1) == 2 * npairs(k_) for k_ in range(1, 12)))
T(r'So there are $\frac{k(k - 1)}{2}$ pairs. 2 One pair.', _c_pairs)
T(r'By Theorem 2 (B), draws $i$ and $j$ both give $v$ with probability $\frac{1}{N} \cdot \frac{1}{N}$.', _c_match)
T(r'These events for the $N$ different values $v$ cannot happen together, so the addition rule gives $P(M_{ij}) = N \cdot \frac{1}{N^2} = \frac{1}{N}$. 3 Union bound.', _c_match)
T(r'By Theorem 1 (D), the probability is at most the sum of the $\frac{k(k - 1)}{2}$ probabilities, each equal to $\frac{1}{N}$.', _c_pairs)
T(r'The sum is $\frac{k(k - 1)}{2N}$.', _c_pairbound)
T(r'(A) The probability that all draws are different is at most $e^{-k(k - 1)/(2N)}$.', _c_expbound)
T(r'So $$\boxed{\begin{aligned} &amp;P(\text{at least one repeat}) \\ &amp;\quad \ge 1 - e^{-\frac{k(k - 1)}{2N}} \end{aligned}}$$ (B) If $k(k - 1) \ge 2N \ln 2$, a repeat has probability at least $\frac{1}{2}$.', _c_pairbound and _c_half and _c_fairbit)
T(r'Proof of Theorem 7 Key $x$: a real number with $x \ge 0$.', all(1 - x_ <= math.exp(-x_) for x_ in _xs) and min(_xs) == 0)
T(r'$f(x) = e^{-x} - (1 - x)$. 0 The plan.', _c_exp)
T(r'Each factor $1 - \frac{j}{N}$ of the birthday formula is at most $e^{-j/N}$.', all(1 - F(j_, N_) <= math.exp(-j_ / N_) for N_ in range(1, 30) for j_ in range(0, N_ + 1)))
T(r'Powers of $e$ multiply by adding their exponents, and the exponents add up to $\frac{k(k - 1)}{2N}$. 1 An inequality from calculus: $1 - x \le e^{-x}$ for $x \ge 0$.', _c_pairbound and _c_exp)
T(r"The function $f$ has $f(0) = 1 - 1 = 0$ and the derivative $f'(x) = 1 - e^{-x}$, which is at least $0$ for $x \ge 0$.", _c_exp)
T(r'So $f(x) \ge f(0) = 0$, which is the inequality. 2 The case $k \le N$.', math.exp(-0) - (1 - 0) == 0 and all(math.exp(-x_) - (1 - x_) >= 0 for x_ in _xs))
T(r'By Theorem 5 (B), $P(\text{all different})$ is the product of the factors $1 - \frac{j}{N}$ for $j = 1, \ldots, k - 1$.', all(pdiff(N_, k_) == math.prod(1 - F(j_, N_) for j_ in range(1, k_)) for N_, k_ in _small if k_ <= N_))
T(r'Each factor is at least $0$, and by step 1 it is at most $e^{-j/N}$.', all(0 <= 1 - F(j_, N_) <= math.exp(-j_ / N_) for N_ in range(1, 30) for j_ in range(1, N_ + 1)))
T(r'So the product is at most $$\begin{aligned} &amp;e^{-1/N} \cdot e^{-2/N} \cdots e^{-(k - 1)/N} \\ &amp;\quad = e^{-(1 + 2 + \cdots + (k - 1))/N}.', _c_sum)
T(r'$1 + 2 + \cdots + (k - 1) = \frac{k(k - 1)}{2}$.', _c_pairs and _c_sum, times=2)
T(r'If $k(k - 1) \ge 2N \ln 2$, then $\frac{k(k - 1)}{2N} \ge \ln 2$, so $e^{-k(k - 1)/(2N)} \le e^{-\ln 2} = \frac{1}{2}$.', _c_pairbound and _c_expbound and _c_half and _c_fairbit)
T(r'Since $k(k - 1)$ is close to $k^2$, that happens near $k = \sqrt{2 \ln 2} \cdot \sqrt{N} \approx 1.18\sqrt{N}$.', _c_118)
T(r'If $k \le \sqrt{N}$, then $k(k - 1) &lt; k^2 \le N$, and Theorem 6 gives $P(\text{a repeat}) \le \frac{k(k - 1)}{2N} &lt; \frac{1}{2}$.', _c_pairbound and _c_fairbit)
T(r'What this means for hash functions Key $b$: the number of binary digits of a fingerprint, so $N = 2^b$.', all(len(list(_seqs(2, b_))) == 2 ** b_ for b_ in range(1, 9)))
T(r'A fingerprint of $b$ binary digits can resist a collision search for about $2^{b/2}$ steps at most.', _c_halfbits)
T(r'That is the reason for the length of SHA-256.', 256 // 2 == 128 and 2 ** (256 // 2) == 2 ** 128)
T(r'$\frac{k(k - 1)}{2N}$ is an upper bound.', _c_pairbound)
T(r'Test a source of bits source: a general-purpose generator the toy generator of this tab the pattern 0101... a biased source: 1 six times in ten seed = New seed The page draws $100$ bits from the source and runs two tests.', bits_of('alt', 1)[:4] == [0, 1, 0, 1] and F(6, 10) == F(3, 5) and 'r() / 4294967296 < 0.6 ? 1 : 0' in appjs)
T(r'Fair bits Key bit: a $0$ or a $1$.')
T(r'$k$ fair bits: $k$ independent uniform draws from the two values $0$ and $1$.', _c_bits)
T(r'By Theorem 2 with $N = 2$, there are $2^k$ strings of $k$ fair bits and each has probability $\frac{1}{2^k}$.', _c_bits)
T(r'$j$: the number of ones, from $0$ to $k$.', all(sorted({sum(s_) for s_ in _seqs(2, k_)}) == list(range(0, k_ + 1)) for k_ in range(1, 8)))
T(r'$j! = 1 \cdot 2 \cdots j$, and $0! = 1$.', math.factorial(0) == 1 and all(math.factorial(j_) == math.prod(range(1, j_ + 1)) for j_ in range(1, 9)))
T(r'The number of strings of $k$ bits with exactly $j$ ones is $$\boxed{\binom{k}{j} = \frac{k!}{j!\,(k - j)!}}$$ Why: choose the positions of the ones one after another, in $k(k - 1) \cdots (k - j + 1)$ ways.', _c_binom)
T(r'So $k$ fair bits hold exactly $j$ ones with probability $\binom{k}{j} / 2^k$.', _c_binom)
T(r'Test 1: count the ones.', tabs_b.count('<strong>Test 1: count the ones.</strong>') == 1 and tabs_b.find('Test 1: count the ones.') < tabs_b.find('Test 2: count the changes.'))
T(r'Test 2: count the changes.', tabs_b.count('<strong>Test 2: count the changes.</strong>') == 1)
T(r'Predict the toy generator from three outputs modulus m = three outputs in a row: Try 101: 10, 24, 91 101: 29, 50, 100 1000: 5, 112, 359 100: 10, 30, 70 Enter three outputs in a row of a generator of the form $x_{i+1} = (a x_i + c) \bmod m$.', _c_lcgrule)
T(r'Generators and seeds Key seed: the starting value $x_0$, chosen at random. generator: a fixed rule that turns the seed into a long sequence $x_1, x_2, \ldots$.')
T(r'$a$, $c$: the two constants of the rule, from $0$ to $m - 1$.', all(len(lcg_fit(m_, x0, (a_ * x0 + c_) % m_, (a_ * ((a_ * x0 + c_) % m_) + c_) % m_)) >= 1 for m_ in (5, 7) for a_ in range(m_) for c_ in range(m_) for x0 in range(m_)))
T(r'The simplest generators are linear congruential : $$x_{i+1} = (a\,x_i + c) \bmod m.$$', _c_lcgrule)
T(r'Weakness 1: few seeds.', tabs_b.find('Weakness 1: few seeds.') < tabs_b.find('Weakness 2: the rule gives itself away.') and tabs_b.count('<strong>Weakness ') == 2)
T(r'A generator can stretch a seed, but it cannot add to the number of possibilities: with a seed of $s$ fair bits, at most $2^s$ different output sequences can ever appear, however long the output is.', _c_bits and len({tuple(lcg(12, 5, 101, x_, 30)) for x_ in range(101)}) <= 101)
T(r'Weakness 2: the rule gives itself away.', tabs_b.count('Weakness 2: the rule gives itself away.') == 1)
T(r'Theorem 8: three outputs reveal a linear congruential generator proved below Key $m \ge 2$: the modulus.')
T(r'$a$, $c$: integers from $0$ to $m - 1$.', BOX[8][2])
T(r'$x_0, x_1, x_2$: three outputs in a row of the rule $x_{i+1} = (a\,x_i + c) \bmod m$.', _c_lcgrule)
T(r'By the rule, $x_1 \equiv a\,x_0 + c$ and $x_2 \equiv a\,x_1 + c \pmod m$. 2 Subtract.', PB_COND[4])
T(r'Since $\gcd(x_1 - x_0, m) = 1$, the number $x_1 - x_0$ has an inverse modulo $m$ (Sheet 5, Theorem 1).', _c_lcg)
T(r'Modulo $m$: $a \equiv (x_2 - x_1)(x_1 - x_0)^{-1}$. 4 Solve for $c$.', _c_lcg)
T(r'Each of $a$ and $c$ lies from $0$ to $m - 1$, and that range holds one number of each class modulo $m$.', all(sorted(x_ % m_ for x_ in range(0, m_)) == list(range(m_)) for m_ in range(2, 30)))
T(r'So steps 3 and 4 give $a$ and $c$ themselves, and the rule then gives $x_3, x_4, \ldots$ End of proof &#9632;', 'Multiply both sides of step 2 by it.' in pstep(tabs_b, 8, 3) and 'x_1 - a' in pstep(tabs_b, 8, 4))
T(r"They all predict the same later outputs: if $a$ and $a'$ both fit, then $(a - a')(x_1 - x_0) \equiv 0 \pmod{m}$, and every later difference $x_{i+1} - x_i$ is a multiple of $x_1 - x_0$ modulo $m$.", _c_lcg)
T(r'&#9654; Why the toy generator returns to its seed after 100 steps extra depth Key $y_i = x_i - 73$.', (12 * 73 + 5) % 101 == 73 and order(12, 101) == 100 and all(lcg(12, 5, 101, x_, 100)[-1] == x_ for x_ in range(101)))
T(r'has to offer Key efficient method: one that a real attacker could run, with the computers and the time available. next-bit prediction: guessing output bit $i + 1$ from the output bits $1$ to $i$, without the seed.')
T(r'efficient method: one that a real attacker could run, with the computers and the time available. next-bit prediction: guessing output bit $i + 1$ from the output bits $1$ to $i$, without the seed.')
T(r'A generator is called cryptographically secure when no efficient method predicts its next bit with a probability noticeably better than $\frac{1}{2}$.', _c_fairbit)
T(r'A generator with a seed of $s$ bits has at most $2^s$ output sequences, so someone who could try all seeds would predict it.', _c_bits)
T(r'&#9654; A generator tied to factoring: Blum Blum Shub extra depth Key $p$, $q$: two different primes that are both $3$ more than a multiple of $4$.', 7 % 4 == 3 == 19 % 4 == 11 % 4 == 23 % 4 and all(is_prime(p_) for p_ in (7, 19, 11, 23)))
T(r'$s$: a seed coprime to $n$. unit square: a class $y^2$ modulo $n$ with $\gcd(y, n) = 1$.', all(unit_squares(n_) == _usq(n_) for n_ in (21, 77, 133, 253)))
T(r'At each step, square: $$x_{i+1} = x_i^2 \bmod n.$$', _c_bbs)
T(r'One fact about it can be proved with the tools of this series: the squaring step never merges two states, so the sequence always returns to $x_0$.', all(len({u_ * u_ % n_ for u_ in unit_squares(n_)}) == len(unit_squares(n_)) and bbs(p_, q_, s_, cycle_len(lambda x_: x_ * x_ % n_, s_ * s_ % n_))[-1] == s_ * s_ % n_ for p_, q_ in ((7, 19), (11, 23), (3, 7), (7, 11)) for n_ in [p_ * q_] for s_ in range(2, n_) if g(s_, n_) == 1))
T(r'Theorem 9: squaring rearranges the unit squares proved below Key $p$, $q$: different primes with $p \equiv 3$ and $q \equiv 3 \pmod 4$.', _c_bbs)
T(r'$n = pq$. unit square: a class $y^2$ modulo $n$ with $\gcd(y, n) = 1$.', all(unit_squares(n_) == _usq(n_) for n_ in (21, 77, 133, 253)))
T(r'A nonzero square modulo $p$: a class $y^2$ with $p \nmid y$. 0 The plan.', all(0 not in {y_ * y_ % p_ for y_ in range(1, p_)} for p_ in [p_ for p_ in range(3, 80) if is_prime(p_) and p_ % 4 == 3]))
T(r'Show first that $-1$ is not a square modulo $p$.', all((p_ - 1) not in {y_ * y_ % p_ for y_ in range(p_)} for p_ in [p_ for p_ in range(3, 80) if is_prime(p_) and p_ % 4 == 3]) and (5 - 1) in {y_ * y_ % 5 for y_ in range(5)})
T(r'Suppose $w^2 \equiv -1 \pmod p$.', all((p_ - 1) not in {y_ * y_ % p_ for y_ in range(p_)} for p_ in [p_ for p_ in range(3, 80) if is_prime(p_) and p_ % 4 == 3]))
T(r'Then $w^{p - 1} = (w^2)^{2t + 1} \equiv (-1)^{2t + 1} = -1$.', all((p_ - 1) == 2 * (2 * t_ + 1) and (-1) ** (2 * t_ + 1) == -1 for p_ in [p_ for p_ in range(3, 80) if is_prime(p_) and p_ % 4 == 3] for t_ in [(p_ - 3) // 4]))
T(r'Then $1 \equiv -1 \pmod p$, so $p$ divides $2$.', [d_ for d_ in range(2, 80) if (1 - (-1)) % d_ == 0] == [2])
T(r'Let $u$ and $v$ be nonzero squares modulo $p$ with $u^2 \equiv v^2$.', all(len({u_ * u_ % p_ for u_ in {y_ * y_ % p_ for y_ in range(1, p_)}}) == (p_ - 1) // 2 for p_ in [p_ for p_ in range(3, 80) if is_prime(p_) and p_ % 4 == 3]))
T(r'Then $(u\,v^{-1})^2 \equiv 1$, so $u\,v^{-1} \equiv 1$ or $u\,v^{-1} \equiv -1$ (Sheet 5, Theorem 8).', all(sorted(y_ for y_ in range(p_) if y_ * y_ % p_ == 1) == [1, p_ - 1] for p_ in [p_ for p_ in range(3, 80) if is_prime(p_) and p_ % 4 == 3]))
T(r'Let $u$ and $v$ be unit squares modulo $n$ with $u^2 \equiv v^2 \pmod n$.', _c_bbs)
T(r'The next bit is $1$ with probability $\frac{1}{2}$ whatever came before.', _c_fairbit)
T(r'Every string of $k$ fair bits has probability $\frac{1}{2^k}$.', _c_bits)
T(r'Modulo a prime it holds whenever $x_1 \ne x_0$.', all((g((x1_ - x0_) % p_, p_) == 1) == (x1_ != x0_) for p_ in (2, 3, 5, 7, 11, 101) for x0_ in range(p_) for x1_ in range(p_)))
T(r'Wanted: $P(\text{coprime to } 77)$ and $P(\text{shares a factor with } 77)$.', 77 == 7 * 11 and _cop2(77) == 60)
T(r'Take logarithms: $t \cdot \ln\frac{354}{355} \le \ln 0.01$.', F(354, 355) == 1 - F(1, 355) and abs(math.log(354 / 355) + 0.0028209) < 5e-8 and abs(math.log(0.01) + 4.6052) < 5e-5 and 1 - 0.99 < 0.0100001)
T(r'Check: $\left(\frac{354}{355}\right)^{1633} \approx 0.00999$, and $\left(\frac{354}{355}\right)^{1632} \approx 0.01002$, which is still above $0.01$.', rnd(F(354, 355) ** 1633, 5) == '0.00999' and rnd(F(354, 355) ** 1632, 5) == '0.01002' and F(354, 355) ** 1633 <= F(1, 100) < F(354, 355) ** 1632)
T(r'Their difference is then a multiple of $11$.', all(any((a_ - b_) % 11 == 0 for a_, b_ in itertools.combinations(xs_, 2)) for xs_ in ([3 * i_ * i_ + 1 for i_ in range(12)], list(range(40, 52)), [7 ** i_ for i_ in range(12)])))
T(r'&#9654; Show solution Given The toy hash $T$: start with $h = 7$, and for each letter replace $h$ by $(h + a)^3 \bmod 101$.', toy('') == 7 and toy('B') == (7 + 1) ** 3 % 101 and toy('NO') == ((7 + 13) ** 3 % 101 + 14) ** 3 % 101)
T(r'Is five the smallest group for which this is at least $\frac{1}{2}$?', _c_fairbit)
T(r'(c) You learn that the first four bits are all $0$.', F(sum(1 for s_ in _seqs(2, 8) if sum(s_[:4]) == 0 and sum(s_[4:]) == 4), sum(1 for s_ in _seqs(2, 8) if sum(s_[:4]) == 0)) == F(1, 16))
T(r'What is the probability that the last four are all $1$?', F(sum(1 for s_ in _seqs(2, 8) if sum(s_[4:]) == 4), 2 ** 8) == F(1, 16))
T(r'That is the probability that four fair bits are all $1$ when nothing else is known.', F(sum(1 for s_ in _seqs(2, 4) if sum(s_) == 4), 2 ** 4) == F(1, 16))
T(r'Which square root of $4$ comes just before $4$ in the cycle?', bbs(7, 19, 2, 6) == [4, 16, 123, 100, 25, 93, 4] and [y_ for y_ in range(133) if y_ * y_ % 133 == 4] == [2, 40, 93, 131] and [y_ for y_ in unit_squares(133) if y_ * y_ % 133 == 4] == [93])
T(r'$x_0 = s^2 \bmod n$ and $x_{i+1} = x_i^2 \bmod n$.', _c_bbs)
T(r'Wanted: the states, the bits, the cycle length, and the state before $4$.', bbs(7, 19, 2, 6)[-2:] == [93, 4] and cycle_len(lambda x_: x_ * x_ % 133, 4) == 6)
T(r'"$A$ or $B$": the outcomes in at least one of the two.')
T(r'$k$ the number of draws A draw picks one of $N$ values.')
T(r'Draws are independent and uniform when all $N^k$ sequences of $k$ draws are equally likely.', _c_seq)
T(r'$H$ a hash function A rule that turns an input of any length into an output of one fixed length.')
T(r'Example: $T(\text{NO}) = 51$. collision Two different inputs with the same fingerprint.', len(set(_TOY2[51])) == 7 and {toy(w_) for w_ in _TOY2[51]} == {51})
T(r'$\lceil x \rceil$ the ceiling of $x$ The smallest integer that is at least $x$.', all(math.ceil(x_) == min(n_ for n_ in range(-3, 12) if n_ >= x_) for x_ in (6.7, 2.0, 0.5, 7, F(676, 101))))
T(r'$\binom{k}{j}$ $k$ choose $j$ The number of ways to choose $j$ of $k$ positions: $\binom{k}{j} = \frac{k!}{j!\,(k - j)!}$.', _c_binom)
T(r'$e$, $\ln$ $e \approx 2.718$ is the base of the natural logarithm $\ln$.', round(math.e, 3) == 2.718 and abs(math.log(math.e) - 1) < 1e-12)
T(r'(tab 3) Three outputs of the toy generator give away its rule.', lcg_fit(101, 10, 24, 91) == [(12, 5)] and len([1 for a_ in range(101) for c_ in range(101) if (a_ * 10 + c_) % 101 == 24]) == 101)
T(r'Squaring is one-to-one on the squares modulo a suitable $n = pq$.', _c_bbs)
T(r'The birthday computation treats fingerprints as independent uniform draws.')
T(r'Theorem 7 uses two facts from calculus: the derivative of $e^{-x}$ is $-e^{-x}$, and a function with a derivative that is never negative does not decrease.', _c_exp)
T(r'A linear congruential generator with a secret modulus can usually be predicted from a few more outputs.')
T(r'Count the outcomes in the event, divide by all outcomes Math If an experiment has $N$ equally likely outcomes, then $P(A) = \frac{|A|}{N}$.', _c_rules)
T(r'Example: one random number from $0$ to $54$ is coprime to $55$ with probability $\frac{\varphi(55)}{55} = \frac{40}{55} = \frac{8}{11} \approx 0.7273$.', _cop2(55) == 40 == phi(55) and F(40, 55) == F(8, 11) and rnd(F(8, 11), 4) == '0.7273')
T(r'If $A$ and $B$ share no outcome, $P(A \text{ or } B) = P(A) + P(B)$.', all(len(a_ | b_) == len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if not (a_ & b_)) and any(len(a_ | b_) != len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'In every case $P(A \text{ or } B) \le P(A) + P(B)$.', all(len(a_ | b_) <= len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4) and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'Plain English "At least one" is usually easiest through its complement, "none".', _c_atleast)
T(r'The union bound never needs the events to be separate, which is why it is used so often.', all(len(a_ | b_) <= len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4) and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'Repeated draws multiply Math $k$ independent uniform draws from $N$ values give $N^k$ equally likely sequences.', _c_seq)
T(r'A hash function gives every input a short fingerprint Math The toy hash $T$ starts with $h = 7$.', toy('') == 7)
T(r"For each letter it adds the letter's number to $h$ and replaces $h$ by the cube modulo $101$.", toy('B') == (7 + 1) ** 3 % 101 and toy('NO') == ((7 + 13) ** 3 % 101 + 14) ** 3 % 101 == 51)
T(r'Plain English The same input gives the same fingerprint every time.')
T(r'The pigeonhole principle Math If $k$ objects are placed in $N$ boxes and $k &gt; N$, some box holds at least two.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'More exactly, some box holds at least $\left\lceil \frac{k}{N} \right\rceil$ objects.', _c_ceil)
T(r'Every hash function has collisions Math More inputs than fingerprints forces two inputs to share one.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)) and len(all_words(2)) > 101)
T(r'Plain English Collisions always exist.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'What a cryptographic hash function has to offer is that nobody can find one in practice.')
T(r'Plain English Finding an input with one given fingerprint by guessing takes about $N$ tries.', _c_mean)
T(r'Finding any two inputs that agree takes only about $\sqrt{N}$.', _c_118)
T(r'So a fingerprint has to be twice as long as one might first expect.', _c_halfbits)
T(r'A statistical test can reject a source, not certify one Math The frequency test on $100$ bits accepts a count of ones from $40$ to $60$.', F(96, 100) < bin_tail(100, 40, 60) < F(97, 100))
T(r'Plain English Passing a test shows that one kind of flaw is absent.')
T(r'Facts to keep straight $P(A) = \frac{|A|}{N}$ holds when the $N$ outcomes are equally likely.', _c_rules)
T(r'Add probabilities only for events that cannot happen together.', all(len(a_ | b_) == len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if not (a_ & b_)) and any(len(a_ | b_) != len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'Otherwise the sum is an upper bound.', all(len(a_ | b_) <= len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4) and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_), times=2)
T(r'Multiply probabilities only for independent draws.', _c_product)
T(r'A repeat among $k$ draws is not the same event as a match with one chosen value.', prep_(365, 23) > F(1, 2) > 1 - (1 - F(1, 365)) ** 23)
T(r'Collisions exist for every hash function.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'Security is about the work needed to find one.')
T(r'&#9881; Probability Drill Twenty prompts: probabilities by counting, the complement and the product rule, pigeonhole counts, toy fingerprints, pairs and sequences without a repeat, small birthday computations, strings of', len(C.DRILL) == 20)
T(r'Quick practice with new words T = Check New question Correct: 0 of 0 Each question gives a word of two letters.', 'w = String.fromCharCode(65 + randInt(0, 25)) + String.fromCharCode(65 + randInt(0, 25));' in appjs)
T(r'Several topics start where these ten sheets stop: tests that decide quickly whether a large number is prime, key exchange and signatures built on the discrete', 'SHEET 10 OF 10' in body_top)
T(r'Several topics start where these ten sheets stop: tests that decide quickly whether a large number is prime, key exchange and signatures built on the discrete logarithm and on elliptic curves, and precise definitions of what it', 'SHEET 10 OF 10' in body_top)
T(r'$P(A) = \frac{|A|}{N}$: the outcomes in the event, divided by all outcomes.', _c_rules)
T(r'A random number from $0$ to $54$ is coprime to $55$ with probability $\frac{40}{55} = \frac{8}{11}$.', _cop2(55) == 40 and F(40, 55) == F(8, 11))
T(r'What "independent and uniform draws" means')
T(r'A value may come up more than once.', any(len(set(s_)) < 2 for s_ in _seqs(3, 2)))
T(r'If the events overlap, the sum is too large.', all(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'At least one success in $t$ independent tries', _c_atleast)
T(r'The average number of tries up to the first success', _c_mean)
T(r'How many messages share a factor with $n = pq$?', _c_nonunits)
T(r'Guessing a key of $128$ fair bits with $t$ different guesses', all(F(len(set(range(t_))), 2 ** 5) == F(t_, 2 ** 5) for t_ in range(33)))
T(r'When are two events independent?')
T(r'When $P(A \text{ and } B) = P(A) \cdot P(B)$.', _c_product)
T(r'Events about different draws are independent when the draws are independent and uniform.', _c_product)
T(r'A fixed public rule that turns an input of any length into a fingerprint of one fixed length.')
T(r'The same input gives the same fingerprint every time.', times=2)
T(r'Two different inputs with the same fingerprint.', len(set(_TOY2[51])) == 7 and {toy(w_) for w_ in _TOY2[51]} == {51}, times=2)
T(r'If $k$ objects are placed in $N$ boxes and $k &gt; N$, some box holds at least two.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)), times=2)
T(r'In every case some box holds at least $\left\lceil \frac{k}{N} \right\rceil$ objects.', _c_ceil)
T(r'It has more inputs than fingerprints, so two inputs share a fingerprint (pigeonhole).', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'Nobody can in practice find two different inputs with the same fingerprint.')
T(r'A signature is computed from the fingerprint, so it is valid for every message with that fingerprint.')
T(r'A PIN of four random digits has a repeated digit with what probability?', prep_(10, 4) == 1 - F(5040, 10000) == F(62, 125))
T(r'The square-root rule', _c_118, times=3)
T(r'It works against every hash function.')
T(r'"Two people share a birthday" and "someone shares mine"', prep_(365, 23) > F(1, 2) > 1 - (1 - F(1, 365)) ** 23)
T(r'Different events.', prep_(365, 23) > F(1, 2) > 1 - (1 - F(1, 365)) ** 23)
T(r'Randomness is a property of the source, not of one string.', _c_bits)
T(r'How many strings of $k$ bits have exactly $j$ ones?', _c_binom)
T(r'$\binom{k}{j} = \frac{k!}{j!\,(k - j)!}$.', _c_binom, times=2)
T(r'$P(A \text{ given } B) = \frac{|A \text{ and } B|}{|B|}$.', F(sum(1 for s_ in _seqs(2, 8) if sum(s_[:4]) == 0 and sum(s_[4:]) == 4), sum(1 for s_ in _seqs(2, 8) if sum(s_[:4]) == 0)) == F(1, 16))
T(r'Only that one kind of flaw was not seen in the sample.')
T(r'The same seed gives the same sequence.', lcg(12, 5, 101, 10, 3) == [24, 91, 87] and bits_of('gen', 7) == bits_of('gen', 7))
T(r'If $a \equiv b$ and $c \equiv d \pmod n$, then $a - c \equiv b - d \pmod n$.', all((a_ - c_) % n_ == (b_ - d_) % n_ for n_ in (2, 3, 7) for a_ in range(-3, 6) for b_ in range(-3, 9) if (a_ - b_) % n_ == 0 for c_ in range(-2, 5) for d_ in range(-2, 9) if (c_ - d_) % n_ == 0))
T(r'If $\gcd(m, n) = 1$, then $a \equiv b$ modulo $m$ and modulo $n$ together give $a \equiv b \pmod{mn}$.', all((a_ - b_) % (m_ * n_) == 0 for m_, n_ in ((2, 3), (3, 5), (4, 9), (7, 11)) for a_ in range(0, 40) for b_ in range(0, 40) if (a_ - b_) % m_ == 0 and (a_ - b_) % n_ == 0) and any((a_ - b_) % 24 != 0 for a_ in range(30) for b_ in range(30) if (a_ - b_) % 4 == 0 and (a_ - b_) % 6 == 0))
T(r'Outcomes, events and probability Key experiment: something with a result that is not known in advance. outcome: one possible result.')
T(r'Suppose an experiment has $N$ possible outcomes and each one is equally likely.')
T(r'The probability of an event $A$ is the share of the outcomes that lie in $A$: $$P(A) = \frac{|A|}{N}.$$', _c_rules)
T(r'It says nothing about a source that favours some outcomes.')
T(r'The rules for combining events Three rules cover most of what follows.', re.sub(r'<[^>]+>', '', body_top).count('Three rules: complement, addition, union bound') == 1)
T(r'"$A$ or $B$": the outcomes in at least one of $A$ and $B$.')
T(r'If no outcome lies in both $A$ and $B$, then $P(A \text{ or } B) = P(A) + P(B)$.', all(len(a_ | b_) == len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if not (a_ & b_)) and any(len(a_ | b_) != len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_), times=2)
T(r'events $A_1, \ldots, A_t$, $$\boxed{\begin{aligned} &amp;P(A_1 \text{ or } \cdots \text{ or } A_t) \\ &amp;\quad \le P(A_1) + \cdots + P(A_t) \end{aligned}}$$ Example: one random number from $0$ to $54$ shares a factor with $55$ with probability $1 - \frac{40}{55} = \frac{15}{55} = \frac{3}{11}$,', 1 - F(40, 55) == F(15, 55) == F(3, 11) and 55 - _cop2(55) == 15 and 'P(\\text{not } A) = 1 - P(A)' in tabs_a)
T(r'+ P(A_t) \end{aligned}}$$ Example: one random number from $0$ to $54$ shares a factor with $55$ with probability $1 - \frac{40}{55} = \frac{15}{55} = \frac{3}{11}$, by (B).', 1 - F(40, 55) == F(15, 55) == F(3, 11) and 55 - _cop2(55) == 15 and 'P(\\text{not } A) = 1 - P(A)' in tabs_a)
T(r'Every probability here is a count divided by $N$.', _c_rules)
T(r'So each rule is proved for the counts, and then both sides are divided by $N$. 1 (A).', '0 \\le |A| \\le N' in pstep(tabs_a, 1, 1))
T(r'Every outcome lies in $A$ or outside it, and never both.', all(len(a_) + len(set(range(4)) - a_) == 4 for a_ in _sub4))
T(r'So the count is $|A| + |B|$, and dividing by $N$ gives $P(A) + P(B)$. 4 (D).', all(len(a_ | b_) == len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if not (a_ & b_)) and any(len(a_ | b_) != len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_) and 'List the outcomes' in pstep(tabs_a, 1, 4))
T(r'Every outcome of $U$ lies in at least one of the events, so it appears in the list at least once.', all(len(a_ | b_) <= len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4) and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'The rules with numbers Draw one number from $0$ to $54$.', len(range(0, 54 + 1)) == 55)
T(r'When each of $t$ events has a small probability $p$, at least one of them happens with probability at most $tp$.', _c_atleast)
T(r'Repeated draws Key draw: one choice out of $N$ values. sequence: the values of $k$ draws, in order. independent and uniform: every sequence of $k$ draws is equally likely.')
T(r'Draw $k$ times from the same $N$ values, and allow a value to come up again.')
T(r'$k$: the number of draws, independent and uniform.', times=2)
T(r'$a_i = |S_i|$.')
T(r'in $S_2$, and so on up to draw $k$ in $S_k$, is $$\boxed{\frac{a_1}{N} \cdot \frac{a_2}{N} \cdots \frac{a_k}{N}}$$ Example: two random numbers from $0$ to $54$ are both coprime to $55$ with probability $\frac{40}{55} \cdot \frac{40}{55} = \frac{64}{121} \approx 0.5289$.', _c_product)
T(r'Proof of Theorem 2 Key a sequence of length $j$: the values of the first $j$ draws, in order. 0 The plan.')
T(r'The same count, with fewer choices at each draw, gives the number of sequences in the event. 1 Count all sequences.', _c_product)
T(r'Each sequence of length $j$ can be continued by any of the $N$ values, and two continuations are the same only if they continue the same sequence with the same value.', all(len(set(s_ + (v_,) for s_ in _seqs(N_, j_) for v_ in range(N_))) == N_ * N_ ** j_ for N_ in range(1, 5) for j_ in range(1, 4)))
T(r'After $k$ draws the count is $N \cdot N \cdots N = N^k$. 2 (A).', _c_seq)
T(r'That is what independent and uniform means.', _c_seq)
T(r'So the event contains $a_1 \cdot a_2 \cdots a_k$ sequences. 4 (B).', _c_product)
T(r'End of proof &#9632; Independent events.')
T(r'In part (B), let every set except $S_i$ be the full set of $N$ values.', _c_product)
T(r'So part (B) says that for events about different draws, the probability that all of them happen is the product of their probabilities.', _c_product)
T(r'Two events $A$ and $B$ with $P(A \text{ and } B) = P(A) \cdot P(B)$ are called independent .')
T(r'At least one success in $t$ tries Key $p$: the probability that one try succeeds.')
T(r'$t$: the number of tries, each an independent draw.')
T(r'Worked example: how many candidates until a prime?')
T(r'It does not stop after a fixed number.')
T(r'A question from Sheet 9: messages that share a factor with $n$ Key $n = pq$: an RSA modulus with two different primes.')
T(r'Sheet 9 needed two proofs that decryption works: a short one for messages coprime to $n$ and a longer one for all messages.')
T(r'If one ever did, it would give away a prime, because $\gcd(m, n)$ would be $p$ or $q$.', all(g(m_, 55) in (5, 11) for m_ in range(1, 55) if g(m_, 55) != 1) and all(g(m_, 2021) in (43, 47) for m_ in range(1, 2021) if g(m_, 2021) != 1))
T(r'Add only when no outcome is in both events.', all(len(a_ | b_) == len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if not (a_ & b_)) and any(len(a_ | b_) != len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'Reading "one in $N$" as "certain after $N$ tries".', all(1 - (1 - F(1, N_)) ** N_ < 1 for N_ in range(2, 30)))
T(r'Computing "at least one" directly.')
T(r'"At least one success" is the opposite of "every try fails", and the second one is a single product.', _c_atleast)
T(r'Treating a tiny probability as zero.')
T(r'The claim is only that it is far too unlikely to plan for.')
T(r'One draw is coprime to $55$ with probability $\frac{\varphi(55)}{55} = \frac{40}{55} = \frac{8}{11}$.', _cop2(55) == 40 == phi(55) and F(40, 55) == F(8, 11))
T(r'This tab defines a toy hash function that can be computed by hand, says what a real one has to offer, and proves that every hash function has two inputs with the same fingerprint (Theorems 3 and 4).', tabs_a.count('Theorem 3:') >= 1 and tabs_a.count('Theorem 4:') >= 1 and tabs_b.count('Theorem 4:') == 0)
T(r'The page takes words of one to eight letters.', ".replace(/[^A-Z]/g, '').slice(0, 8)" in appjs and 'id="th-w" maxlength="8"' in tabs_a)
T(r'What a hash function is Key input: a text, a file, or any string of bits, of any length. fingerprint: the output, which always has the same length.')
T(r'A hash function $H$ is a fixed, public rule that turns every input into a fingerprint.')
T(r'The rule has no key and no randomness: the same input gives the same fingerprint every time.')
T(r'Some books call the fingerprint a hash value or a digest.')
T(r'After a download you compute the fingerprint yourself and compare.')
T(r'The last section of this tab does that with the key from Sheet 9.', 43 * 47 == 2021 and 17 * 341 % (42 * 46) == 1)
T(r'This sheet uses a small one, called $T$, that works on words.')
T(r'After the last letter, $h$ is the fingerprint $T(\text{word})$.', toy('NO') == 51 and toy('') == 7)
T(r'Each row needs one addition, one cube and one division by $101$.', toy('B') == (7 + 1) ** 3 % 101 != (7 ** 3 + 1) % 101)
T(r'order NP $95$ the last letter moved one step MO $24$ the first letter moved one step NOW $66$ one letter added ER $51$ a different word with the same fingerprint Why a cube?', toy('NP') == 95 and toy('MO') == 24 and toy('NOW') == 66 and toy('ER') == 51)
T(r'So two different values of $h + a$ never give the same new $h$.', len({y_ ** 3 % 101 for y_ in range(101)}) == 101)
T(r'The last section but one of this tab shows that this also makes $T$ easy to undo.', 3 * 67 % 100 == 1 and all(pow(pow(y_, 3, 101), 67, 101) == y_ for y_ in range(101)))
T(r'What a cryptographic hash function should offer Key $H$: a hash function with $N$ possible fingerprints. collision: two different inputs with the same fingerprint.', len(set(_TOY2[51])) == 7 and {toy(w_) for w_ in _TOY2[51]} == {51})
T(r'Beyond that it should resist three searches.', all(tabs_a.count(w_) >= 1 for w_ in ('Preimage resistance', 'Second-preimage resistance', 'Collision resistance')))
T(r'to find in practice Work by guessing alone Preimage resistance Given a fingerprint, an input that has it. about $N$ tries on average Second-preimage resistance Given one input, a different input with the same fingerprint. about $N$ tries on average Collision resistance Any two different inputs', _c_mean and _c_118)
T(r'practice Work by guessing alone Preimage resistance Given a fingerprint, an input that has it. about $N$ tries on average Second-preimage resistance Given one input, a different input with the same fingerprint. about $N$ tries on average Collision resistance Any two different inputs with the same', _c_mean and _c_118)
T(r'alone Preimage resistance Given a fingerprint, an input that has it. about $N$ tries on average Second-preimage resistance Given one input, a different input with the same fingerprint. about $N$ tries on average Collision resistance Any two different inputs with the same fingerprint. about', _c_mean and _c_118)
T(r'about $N$ tries on average Second-preimage resistance Given one input, a different input with the same fingerprint. about $N$ tries on average Collision resistance Any two different inputs with the same fingerprint. about $1.18\sqrt{N}$ tries for an even chance (tab 3) The last column treats', _c_mean and _c_118 and _c_118)
T(r'$N$ tries on average Second-preimage resistance Given one input, a different input with the same fingerprint. about $N$ tries on average Collision resistance Any two different inputs with the same fingerprint. about $1.18\sqrt{N}$ tries for an even chance (tab 3) The last column treats', _c_mean and _c_118 and _c_118)
T(r'resistance Given one input, a different input with the same fingerprint. about $N$ tries on average Collision resistance Any two different inputs with the same fingerprint. about $1.18\sqrt{N}$ tries for an even chance (tab 3) The last column treats fingerprints as independent', _c_118)
T(r'The pigeonhole principle A hash function accepts more inputs than it has fingerprints.')
T(r'It is named after pigeons that share the holes of a pigeon loft.')
T(r'Every object is in one box.', all(sum(c_) == k_ for N_ in range(1, 4) for k_ in range(1, 5) for c_ in _places(k_, N_)))
T(r'$\lceil x \rceil$: the smallest integer that is at least $x$.', all(math.ceil(x_) == min(n_ for n_ in range(-3, 12) if n_ >= x_) for x_ in (6.7, 2.0, 0.5, 7, F(676, 101))))
T(r'(A) If $k &gt; N$, some box holds at least two objects.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'(B) In every case, some box holds at least $$\boxed{\left\lceil \frac{k}{N} \right\rceil \text{ objects}}$$ Example: place $5$ objects in $4$ boxes.', _c_ceil)
T(r'Their sum is $k$, because every object is in one box. 0 The plan.', all(sum(c_) == k_ for N_ in range(1, 4) for k_ in range(1, 5) for c_ in _places(k_, N_)))
T(r'If every box held too few objects, the boxes together would hold fewer than $k$. 1 (A).', PB_COND[0])
T(r'Suppose $k &gt; N$ and every box holds at most one object.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'But the sum is $k$.', all(sum(c_) == k_ for N_ in range(1, 4) for k_ in range(1, 5) for c_ in _places(k_, N_)), times=2)
T(r'So some box holds at least two. 2 (B): some box holds at least $\frac{k}{N}$.', PB_COND[0])
T(r'Suppose every box holds fewer than $\frac{k}{N}$ objects.', PB_COND[0], times=2)
T(r'So some box holds at least $\frac{k}{N}$ objects. 3 (B): round up.', PB_COND[0])
T(r'The number of objects in that box is an integer that is at least $\frac{k}{N}$.', PB_COND[0])
T(r'The smallest such integer is $\left\lceil \frac{k}{N} \right\rceil$, so the box holds at least that many.', _c_ceil)
T(r'Theorem 4: every hash function has collisions proved below Key $H$: a rule that gives each of $M$ inputs one of $N$ fingerprints. collision: two different inputs with the same fingerprint.', len(set(_TOY2[51])) == 7 and {toy(w_) for w_ in _TOY2[51]} == {51})
T(r'(A) If $M &gt; N$, then $H$ has a collision.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'(B) Some fingerprint belongs to at least $\left\lceil \frac{M}{N} \right\rceil$ of the inputs.', max(len(v_) for v_ in _TOY2.values()) >= ceil_div(676, 101) and PB_COND[0])
T(r'Take one box for each of the $N$ fingerprints, and place each input in the box of its fingerprint.', sum(len(v_) for v_ in _TOY2.values()) == 676 == 26 ** 2)
T(r'The rule $H$ gives every input one fingerprint, so every input is in one box. 2 (A).', sum(len(v_) for v_ in _TOY2.values()) == 676 == 26 ** 2)
T(r'They are different inputs with the same fingerprint. 3 (B).', len(set(_TOY2[51])) == 7 and {toy(w_) for w_ in _TOY2[51]} == {51})
T(r'End of proof &#9632; A hash function accepts inputs of every length, so it has more inputs than fingerprints, and part (A) applies.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'It gives no method for finding one.')
T(r'$T$ fails all three tests of the table above.', 3 * 67 % 100 == 1 and all(pow(pow(y_, 3, 101), 67, 101) == y_ for y_ in range(101)) and toy('B') == 7 and all(toy('B' + w_) == toy(w_) for w_ in ('NO', 'KEY', 'PRIME', 'A', '')))
T(r'Two reasons come first, and a third follows the worked example.', tabs_a.count('<strong>Reason ') == 2)
T(r'Someone who knows the fingerprint and the last letter can compute the value of $h$ before the last letter.', all((pow(pow((h_ + a_) % 101, 3, 101), 67, 101) - a_) % 101 == h_ for h_ in range(101) for a_ in range(26)))
T(r'Wanted: a different two-letter word with the same fingerprint, found without a search.', len(_TOY2[51]) == 7 and toy('NO') == 51)
T(r'$0$ no $16$ $51^{16} \equiv 58^2 = 3364 \equiv 31$ $0$ no $32$ $51^{32} \equiv 31^2 = 961 \equiv 52$ $0$ no $64$ $51^{64} \equiv 52^2 = 2704 \equiv 78$ $1$ yes Multiply the used rows modulo $101$: $51 \cdot 76 = 3876 \equiv 38$, then $38 \cdot 78 = 2964 \equiv 35$.', 51 * 76 == 3876 and 3876 % 101 == 38 and pow(51, 2, 101) == 76)
T(r'Putting B in front of any word gives a second word with the same fingerprint.', toy('B') == 7 and all(toy('B' + w_) == toy(w_) for w_ in ('NO', 'KEY', 'PRIME', 'A', '')))
T(r'A real message is far longer than $n$.')
T(r'To check a signature, compute the fingerprint of the message yourself, raise $s$ to the public exponent modulo $n$, and compare the two numbers.', pow(51, 341, 2021) == 432 and pow(432, 17, 2021) == 51)
T(r'$0$ no $8$ $432^8 \equiv 1908^2 = 3{,}640{,}464 \equiv 643$ $0$ no $16$ $432^{16} \equiv 643^2 = 413{,}449 \equiv 1165$ $1$ yes Multiply the two used rows modulo $2021$: $432 \cdot 1165 = 503{,}280 \equiv 51$.', 432 * 1165 == 503280 and 503280 % 2021 == 51 and pow(432, 16, 2021) == 1165)
T(r'If someone can find two messages with the same fingerprint, a signature given for one of them is valid for the other.')
T(r'What a good one offers is that no collision can be found in practice.')
T(r'With $k \le N$ the principle says nothing: the objects may share a box or may not.', all(any(max(c_) >= 2 for c_ in _places(k_, N_)) and any(max(c_) <= 1 for c_ in _places(k_, N_)) for N_ in range(2, 5) for k_ in range(2, N_ + 1)))
T(r'Work through the letters from left to right.', toy('NO') != toy('ON'))
T(r'Cubing before adding.', toy('B') == (7 + 1) ** 3 % 101 != (7 ** 3 + 1) % 101)
T(r"Each step adds the letter's number to $h$ first and cubes the sum.", toy('B') == (7 + 1) ** 3 % 101 != (7 ** 3 + 1) % 101)
T(r'Independent events overlap as well: for two fair bits, &quot;the first bit is $1$&quot; and &quot;the second bit is $1$&quot;', sum(1 for s_ in _seqs(2, 2) if s_[0] == 1 and s_[1] == 1) == 1 and F(1, 4) == F(1, 2) * F(1, 2))
T(r'The probability that at least one happens is at most $P(A_1) + \cdots + P(A_t)$ Theorem 1 (D): listing the outcomes of each event in turn lists every outcome of &quot;at least one&quot; at least once, so that count is at most the sum of the counts.', all(len(a_ | b_) <= len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4) and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'that at least one happens is at most $P(A_1) + \cdots + P(A_t)$ Theorem 1 (D): listing the outcomes of each event in turn lists every outcome of &quot;at least one&quot; at least once, so that count is at most the sum of the counts.', all(len(a_ | b_) <= len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4) and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'at least one happens is at most $P(A_1) + \cdots + P(A_t)$ Theorem 1 (D): listing the outcomes of each event in turn lists every outcome of &quot;at least one&quot; at least once, so that count is at most the sum of the counts.', all(len(a_ | b_) <= len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4) and any(len(a_ | b_) < len(a_) + len(b_) for a_ in _sub4 for b_ in _sub4 if a_ & b_))
T(r'Some box holds at least two objects Theorem 3 (A): if every box held at most one object, the boxes together would hold at most $N$ objects, which is fewer than $k$.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'A method for finding a collision The proof is a count: more inputs than fingerprints forces two inputs into one box.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'It applies to every hash function, SHA-256 included, and part (B) says that some fingerprint belongs to at least $\left\lceil \frac{M}{N} \right\rceil$ of the $M$ inputs.', PB_COND[0])
T(r'What the theorem does not give is a way to find two such inputs.')
T(r'That nobody can in practice find two different inputs with the same fingerprint Two inputs with the same fingerprint exist for every hash function (Theorem 4), so asking for none is asking for the impossible.', all(max(c_) >= 2 for N_ in range(1, 5) for k_ in range(N_ + 1, 6) for c_ in _places(k_, N_)) and any(max(c_) < 2 for c_ in _places(2, 2)))
T(r'Finding an input for a given fingerprint is the subject of preimage resistance, a different property.')
T(r'The pigeonhole principle needs $k &gt; N$ and gives certainty, which is a different statement.', all(prep_(N_, N_ + 1) == 1 for N_ in range(1, 30)) and 0 < prep_(365, 23) < 1)
T(r'The draws are independent and uniform throughout: a draw that follows $j$ different values repeats one of them with probability $\frac{j}{N}$.', all(F(sum(1 for v_ in range(N_) if v_ in range(j_)), N_) == F(j_, N_) for N_ in range(1, 9) for j_ in range(0, N_ + 1)))
T(r'That the kind of flaw the test looks for was not seen in this sample A test checks one property, such as the number of ones.')
T(r'Passing one proves nothing about the others.', sum(bits_of('alt', 1)) == 50 and nchanges(bits_of('alt', 1)) == 99)
T(r'Only the seed is assumed to be secret.')
T(r'$\frac{19}{100}$ Both tries fail with probability $\frac{9}{10} \cdot \frac{9}{10} = \frac{81}{100}$, so at least one succeeds with probability $1 - \frac{81}{100} = \frac{19}{100}$.', F(9, 10) ** 2 == F(81, 100) and 1 - F(81, 100) == F(19, 100))
T(r'The sum $\frac{1}{10} + \frac{1}{10} = \frac{1}{5}$ is the union bound: it counts the case of two successes twice.', F(1, 10) + F(1, 10) == F(1, 5) == F(19, 100) + F(1, 100))
T(r'The number of binary digits is not the number to square.', 2 ** 40 == math.isqrt(2 ** 80) and 80 // 2 == 40)
T(r'Half ones is the most likely count, and it still happens in fewer than a third of all draws.', choose(6, 3) == 20 == max(pascal(6)) and F(20, 64) < F(1, 3))
T(r'So $a \equiv 6 \cdot 6 = 36 \equiv 3$ and $c \equiv 5 - 3 \cdot 3 = -4 \equiv 7 \pmod{11}$.', lcg_fit(11, 3, 5, 0) == [(3, 7)] and 6 * 6 == 36 and 36 % 11 == 3 and 5 - 3 * 3 == -4 and -4 % 11 == 7)
T(r'The numbers from $0$ to $76$ that are coprime to $77$ are counted by $\varphi(77) = 6 \cdot 10 = 60$ (Sheet 6, Theorem 4).', _cop2(77) == 60 == 6 * 10 == phi(77))
T(r'For each letter, add its number $a$ to $h$, cube the sum, and reduce modulo $101$.', toy('B') == (7 + 1) ** 3 % 101 != (7 ** 3 + 1) % 101)
T(r'They use up $j$ values, so the next draw keeps all values different for $N - j$ choices, or for none if $j \ge N$. 2 (A).', all(sum(1 for v_ in range(N_) if v_ not in range(j_)) == max(N_ - j_, 0) for N_ in range(1, 8) for j_ in range(0, 10)))
T(r'Find a source that passes both tests and is still easy to predict.', 40 <= sum(bits_of('lcg', 10)) <= 60 and 40 <= nchanges(bits_of('lcg', 10)) <= 59 and lcg_fit(101, 10, 24, 91) == [(12, 5)])
T(r'The answer is far fewer than the number of fingerprints: about its square root.', _c_118)
T(r'Draw k values and look for a repeat values N = draws k = Draw once Run 1,000 trials Try birthdays: 365, 23 toy hash: 101, 13 365, 40 1000, 38 65,536 and 302 The first box gives the exact probability of a repeat among $k$ draws from $N$ values.', khalf(365) == 23 and khalf(101) == 13 and khalf(1000) == 38 and khalf(65536) == 302)
T(r'$k$: the number of draws, independent and uniform. repeat: two draws with the same value.')
T(r'What is the probability that at least two of the draws give the same value?')
T(r'Two cases are settled already.', all(prep_(N_, 1) == 0 and prep_(N_, N_ + 1) == 1 for N_ in range(1, 30)))
T(r'For $k &gt; N$ a repeat is certain, by the pigeonhole principle (Theorem 3).', all(prep_(N_, k_) == 1 for N_ in range(1, 12) for k_ in range(N_ + 1, N_ + 4)))
T(r'The exact formula "At least one repeat" is the opposite of "all different", and the second event can be counted one draw at a time.', all(prep_(N_, k_) == 1 - _alld(N_, k_) for N_, k_ in _small))
T(r'(B) The probability that all $k$ draws are different is $$\boxed{\begin{aligned} &amp;P(\text{all different}) \\ &amp;= \frac{N}{N} \cdot \frac{N - 1}{N} \cdots \frac{N - k', _c_bday)
T(r'The difference is that each draw has one choice fewer than the draw before it. 1 Count draw by draw.', PB_COND[1])
T(r'The first draw can be any of the $N$ values.', PB_COND[1])
T(r'Suppose the first $j$ draws are all different.', PB_COND[1])
T(r'For $k \le N$, multiplying the numbers of choices gives $N(N - 1) \cdots (N - k + 1)$, with one factor for each of the $k$ draws.', _c_bday)
T(r'Wanted: the probability that some digit appears more than once.', prep_(10, 4) == F(62, 125))
T(r'All four digits are different in $10 \cdot 9 \cdot 8 \cdot 7 = 5040$ of the $10^4 = 10{,}000$ sequences.', 10 * 9 * 8 * 7 == 5040 == sum(1 for s_ in _seqs(10, 4) if len(set(s_)) == 4) and 10 ** 4 == 10000)
T(r'$P(\text{all different}) = \frac{5040}{10{,}000} = 0.504$.', pdiff(10, 4) == F(504, 1000))
T(r'$P(\text{a repeat}) = 1 - 0.504 = 0.496$.', prep_(10, 4) == F(496, 1000))
T(r'Why so early: count the pairs Key pair: two of the $k$ draws.', _c_pairs)
T(r'A pair matches when its two draws give the same value.', _c_match)
T(r'Proof of Theorem 6 Key $M_{ij}$: the event "draw $i$ and draw $j$ give the same value", for two positions $i &lt; j$. 0 The plan.', all(sum(1 for i_ in range(k_) for j_ in range(k_) if i_ < j_) == npairs(k_) for k_ in range(1, 12)))
T(r'Make one event for each pair of draws, find its probability, and add the probabilities with the union bound. 1 Count the pairs.', PB_COND[2])
T(r'That lists every pair twice, once in each order.', all(len(list(itertools.permutations(range(k_), 2))) == 2 * npairs(k_) for k_ in range(1, 12)))
T(r'End of proof &#9632; The pair bound is an upper bound.', _c_pairbound)
T(r'It shows that a repeat is unlikely while the number of pairs is small next to $N$.', _c_pairbound)
T(r'The next theorem bounds the same probability from below.', _c_expbound)
T(r'A function with a derivative that is never negative does not decrease.', all(math.exp(-a_) - (1 - a_) <= math.exp(-b_) - (1 - b_) + 1e-15 for a_, b_ in zip(_xs, _xs[1:])))
T(r'\end{aligned}$$ 3 Add the exponents.', all(sum(range(1, k_)) == k_ * (k_ - 1) // 2 for k_ in range(1, 40)))
T(r'By Theorem 5 (A), $P(\text{all different}) = 0$, and $0$ is below every power of $e$.', all(pdiff(N_, N_ + 1) == 0 < math.exp(-x_) for N_ in range(1, 9) for x_ in _xs))
T(r'So the bound of step 3 holds in every case, and the complement rule turns it into (A). 5 (B).', _c_expbound)
T(r'By (A), a repeat has probability at least $1 - \frac{1}{2} = \frac{1}{2}$.', _c_fairbit)
T(r'End of proof &#9632; The two bounds together.', _c_pairbound and _c_expbound)
T(r'Write $x = \frac{k(k - 1)}{2N}$, the number of pairs divided by $N$.', _c_pairbound)
T(r'Theorems 6 and 7 say $$1 - e^{-x} \le P(\text{at least one repeat}) \le x.$$', _c_exp)
T(r'$0.2877$ $20$ $\frac{190}{365} \approx 0.5205$ $0.4058$ $0.4114$ $0.5205$ $23$ $\frac{253}{365} \approx 0.6932$ $0.5000$ $0.5073$ $0.6932$ While $x$ is small, the two bounds are close together and either one is a good estimate.', rnd(F(253, 365), 4) == '0.6932' and rnd(prep_(365, 23), 4) == '0.5073' and abs(1 - math.exp(-253 / 365) - 0.5) < 5e-5)
T(r'$0.4058$ $0.4114$ $0.5205$ $23$ $\frac{253}{365} \approx 0.6932$ $0.5000$ $0.5073$ $0.6932$ While $x$ is small, the two bounds are close together and either one is a good estimate.', rnd(F(253, 365), 4) == '0.6932' and rnd(prep_(365, 23), 4) == '0.5073' and abs(1 - math.exp(-253 / 365) - 0.5) < 5e-5)
T(r'As $x$ grows, the lower bound stays close to the exact value and the upper bound drifts away.', F(253, 365) - prep_(365, 23) > 0.18 and prep_(365, 23) - (1 - math.exp(-253 / 365)) < 0.01)
T(r'How many draws give an even chance of a repeat?', _c_half)
T(r'The two bounds answer from both sides.', _c_pairbound and _c_expbound)
T(r'A different question is how long it takes on average until the first repeat.', _c_125)
T(r'Worked example: a collision of the toy hash among ten words Given The toy hash $T$ with $N = 101$ fingerprints, and the words ONE, TWO, THREE, and so on.', [toy(w_) for w_ in ('ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN')] == [33, 1, 93, 89, 42, 80, 83, 95, 29, 89])
T(r'Wanted: the first collision.', [toy(w_) for w_ in ('ONE', 'TWO', 'THREE', 'FOUR', 'FIVE', 'SIX', 'SEVEN', 'EIGHT', 'NINE', 'TEN')] == [33, 1, 93, 89, 42, 80, 83, 95, 29, 89])
T(r'The model: the fingerprints of different inputs behave like independent uniform draws.')
T(r'So the fingerprint length sets two very different amounts of work.', _c_halfbits)
T(r'$2^{80} \approx 1.2 \times 10^{24}$ SHA-1 $256$ $2^{256} \approx 1.2 \times 10^{77}$ $2^{128} \approx 3.4 \times 10^{38}$ SHA-256 This search works against every hash function, however well it is designed, because it uses nothing but the number of fingerprints.', sci(2 ** 80) == r'1.2 \times 10^{24}' and sci(2 ** 256) == r'1.2 \times 10^{77}' and sci(2 ** 128) == r'3.4 \times 10^{38}')
T(r'Sheet 9, Theorem 7 showed that two RSA moduli with a shared prime are both broken by one GCD.', g(8633, 7387) == 89 and g(4087, 4331) == 61)
T(r'How likely is a shared prime if every owner draws primes uniformly?')
T(r'So with uniform draws a shared prime would not happen in practice.', math.log2((2 * 10 ** 10) ** 2 / 2) - 1013 < -945)
T(r'The computation above is correct, so its assumption must have failed for those keys: their primes were not uniform draws.')
T(r'Common mistakes and what to check Mixing up "two people share a birthday" with "someone shares mine".', prep_(365, 23) > F(1, 2) > 1 - (1 - F(1, 365)) ** 23)
T(r'One factor too many or too few.', pdiff(365, 23) == math.prod(F(365 - j_, 365) for j_ in range(23)))
T(r'Reading an even chance as a certainty.', F(1, 2) <= prep_(365, 23) < 1)
T(r'Model the fingerprints as independent uniform draws.', times=2)
T(r'State the model, count the pairs, and name the theorem behind each bound. 4 Random Bits and Generators Every probability on this sheet assumed draws that are independent and uniform.')
T(r'Sheet 9 fixed the weaknesses of the bare formula by adding random padding to a message before encrypting.')
T(r'Every argument of the form "a guess succeeds with probability $\frac{1}{N}$".')
T(r'So $$P(A \text{ given } B) = \frac{|A \text{ and } B|}{|B|}.$$', F(sum(1 for s_ in _seqs(2, 8) if sum(s_[:4]) == 0 and sum(s_[4:]) == 4), sum(1 for s_ in _seqs(2, 8) if sum(s_[:4]) == 0)) == F(1, 16))
T(r'The same count works for every string of earlier bits: what came before does not help to guess the next bit.', all(F(sum(1 for s_ in _seqs(2, k_ + 1) if s_[:k_] == pre_ and s_[k_] == 1), sum(1 for s_ in _seqs(2, k_ + 1) if s_[:k_] == pre_)) == F(1, 2) for k_ in range(1, 5) for pre_ in _seqs(2, k_)))
T(r'Each set of $j$ positions is then listed $j!$ times, once for every order.', all(len(list(itertools.permutations(range(k_), j_))) == math.factorial(j_) * choose(k_, j_) for k_ in range(1, 8) for j_ in range(0, k_ + 1)))
T(r'What a statistical test can tell you Key statistical test: a rule that looks at a string of bits and accepts or rejects it.')
T(r'A change is a place where a bit differs from the bit before it.', nchanges([0, 1, 1, 0]) == 2 and nchanges(bits_of('alt', 1)) == 99)
T(r'A test looks for one kind of flaw.', sum(bits_of('alt', 1)) == 50 and nchanges(bits_of('alt', 1)) == 99)
T(r'A computer cannot make fair bits by computation alone, because a computation gives the same result every time.')
T(r'The generator is deterministic: the same seed gives the same sequence.', lcg(12, 5, 101, 10, 3) == [24, 91, 87])
T(r'and $473 = 4 \cdot 101 + 69$ $69$ $1$ $6$ $12 \cdot 69 + 5 = 833$, and $833 = 8 \cdot 101 + 25$ $25$ $1$ The sequence looks irregular, and the widget above showed that its last binary digits pass two tests.', 40 <= sum(bits_of('lcg', 10)) <= 60 and 40 <= nchanges(bits_of('lcg', 10)) <= 59 and lcg(12, 5, 101, 10, 6) == [24, 91, 87, 39, 69, 25])
T(r'$473 = 4 \cdot 101 + 69$ $69$ $1$ $6$ $12 \cdot 69 + 5 = 833$, and $833 = 8 \cdot 101 + 25$ $25$ $1$ The sequence looks irregular, and the widget above showed that its last binary digits pass two tests.', 40 <= sum(bits_of('lcg', 10)) <= 60 and 40 <= nchanges(bits_of('lcg', 10)) <= 59 and lcg(12, 5, 101, 10, 6) == [24, 91, 87, 39, 69, 25])
T(r'$69$ $1$ $6$ $12 \cdot 69 + 5 = 833$, and $833 = 8 \cdot 101 + 25$ $25$ $1$ The sequence looks irregular, and the widget above showed that its last binary digits pass two tests.', 40 <= sum(bits_of('lcg', 10)) <= 60 and 40 <= nchanges(bits_of('lcg', 10)) <= 59 and lcg(12, 5, 101, 10, 6) == [24, 91, 87, 39, 69, 25])
T(r'It has two weaknesses that no test of that kind sees.', tabs_b.count('<strong>Weakness ') == 2)
T(r'An observer who knows the rule can try every seed.', len({tuple(lcg(12, 5, 101, x_, 5)) for x_ in range(101)}) == 101)
T(r'An observer who knows only the modulus can find $a$ and $c$ from three outputs in a row.', lcg_fit(101, 10, 24, 91) == [(12, 5)])
T(r'then, modulo $m$, $$\boxed{\begin{aligned} a &amp;\equiv (x_2 - x_1)(x_1 - x_0)^{-1} \\ c &amp;\equiv x_1 - a\,x_0 \end{aligned}}$$ So $a$ and $c$ are determined by the three outputs, and every later output can be computed.', _c_lcg)
T(r'a &amp;\equiv (x_2 - x_1)(x_1 - x_0)^{-1} \\ c &amp;\equiv x_1 - a\,x_0 \end{aligned}}$$ So $a$ and $c$ are determined by the three outputs, and every later output can be computed.', _c_lcg)
T(r'Write the rule for two steps in a row and subtract.', PB_COND[4])
T(r'The unknown $c$ drops out, and $a$ is left with a factor that has an inverse. 1 Two steps.', PB_COND[4])
T(r'When the condition fails.', len(lcg_fit(100, 10, 30, 70)) == 20 and g(30 - 10, 100) == 20)
T(r'If $x_1 - x_0$ shares a factor with $m$, step 3 has no inverse to use, and several pairs $(a, c)$ can fit the three outputs.', _c_lcg)
T(r'The widget above lists them.', len({tuple(lcg(a_, c_, 100, 10, 6)) for a_, c_ in lcg_fit(100, 10, 30, 70)}) == 1)
T(r'A modulus that is kept secret does not help much either: it can usually be found from a few more outputs.')
T(r'Measure every state from there.', all((x_ - 73) * 12 % 101 == ((12 * x_ + 5) % 101 - 73) % 101 for x_ in range(101)))
T(r'Three things follow from the way this is worded.')
T(r'It is a statement about every efficient method.')
T(r'Tab 3 showed that uniform draws would not produce a single shared prime.', math.log2((2 * 10 ** 10) ** 2 / 2) - 1013 < -945)
T(r'The study traced most of the weak keys to network devices that built their keys right after being switched on for the first time, before they had collected enough unpredictable input for a seed.')
T(r'Two devices of the same model could then start from the same seed and draw the same first prime.')
T(r'$n = pq$.', times=3)
T(r'The output is one bit per step, the last binary digit of $x_i$.', [x_ % 2 for x_ in bbs(7, 19, 2, 5)] == [0, 0, 1, 0, 1, 1])
T(r'So predicting it is at least as hard as factoring $n$.')
T(r'It needs one squaring modulo $n$ for every bit, which is slow, so it is studied more than it is used.')
T(r'For every unit square $x$ modulo $n$ there is exactly one unit square $z$ with $$\boxed{z^2 \equiv x \pmod n}$$ Example: modulo $253$, the unit square $81$ has four square roots: $9$, $101$, $152$ and $244$.', _c_bbs and [y_ for y_ in range(253) if y_ * y_ % 253 == 81] == [9, 101, 152, 244] and [y_ for y_ in unit_squares(253) if y_ * y_ % 253 == 81] == [9])
T(r'Proof of Theorem 9 Key $u$, $v$: two unit squares.')
T(r'Then two different nonzero squares modulo $p$ cannot have the same square.', all(len({u_ * u_ % p_ for u_ in {y_ * y_ % p_ for y_ in range(1, p_)}}) == (p_ - 1) // 2 for p_ in [p_ for p_ in range(3, 80) if is_prime(p_) and p_ % 4 == 3]) and len({u_ * u_ % 5 for u_ in {1, 4}}) == 1)
T(r'That is impossible for an odd prime. 2 Modulo $p$.', [p_ for p_ in range(2, 100) if is_prime(p_) and 2 % p_ == 0] == [2])
T(r'Modulo $p$ and modulo $q$ they are nonzero squares with the same square, so step 2 gives $u \equiv v \pmod p$ and $u \equiv v \pmod q$.', _c_bbs)
T(r'The square of a unit square is a unit square.', all(u_ * u_ % n_ in unit_squares(n_) for n_ in (21, 77, 133, 253) for u_ in unit_squares(n_)))
T(r'So squaring sends the finite set of unit squares into itself, and by step 3 no two of them land on the same result.', _c_bbs)
T(r'If some unit square $x$ were not reached, the unit squares would be placed into fewer boxes than there are objects, and two would share a box (Theorem 3).', _c_bbs)
T(r'Two kinds of statements Sheets 1 to 9 and this sheet answer different questions about the same systems.')
T(r'What a proof gives Certainty in every case.')
T(r'Common mistakes and what to check "After five zeros, a one is due.', F(sum(1 for s_ in _seqs(2, 6) if s_ == (0, 0, 0, 0, 0, 1)), sum(1 for s_ in _seqs(2, 6) if s_[:5] == (0, 0, 0, 0, 0))) == F(1, 2))
T(r'Expecting half ones on the dot.', F(choose(100, 50), 2 ** 100) < F(8, 100))
T(r'Calling one string more random than another.', _c_bits)
T(r'Check the GCD condition first, show the inverse with its check, and reduce each product with a division line. 5 Worked Examples Ten examples, from counting units to a generator built on squaring.', all(('Example %d:' % i_) in tabs_b for i_ in range(1, 11)) and 'Example 11:' not in tabs_b)
T(r'$P(\text{coprime}) = \frac{60}{77} \approx 0.7792$.', rnd(F(60, 77), 4) == '0.7792')
T(r'By the complement rule, $P(\text{shares a factor}) = 1 - \frac{60}{77} = \frac{17}{77} \approx 0.2208$.', 1 - F(60, 77) == F(17, 77) and rnd(F(17, 77), 4) == '0.2208')
T(r'Example 2: at least one of three draws Theorem 2 Three numbers are drawn independently and uniformly from $0$ to $54$.', 1 - F(8, 11) ** 3 == F(819, 1331) and _cop2(55) == 40)
T(r'Wanted: the probability that at least one draw shares a factor with $55$.', 1 - F(8, 11) ** 3 == F(819, 1331) and _cop2(55) == 40)
T(r'One draw is coprime to $55$ with probability $\frac{40}{55} = \frac{8}{11}$.', _cop2(55) == 40 and F(40, 55) == F(8, 11))
T(r'The complement turned "at least one" into a single product.', _c_atleast)
T(r'A program with a fixed limit on its search needs a generous one.', rnd(F(1633, 355), 1) == '4.6')
T(r'Both claims hold for every choice of the integers.', ceil_div(30, 7) == 5 and ceil_div(12, 11) == 2)
T(r'The principle gives no hint which class is the crowded one.')
T(r'Wanted: $T(\text{KEY})$, and a lower bound for the largest group of three-letter words with one fingerprint.', toy('KEY') == 80 and ceil_div(26 ** 3, 101) == 175 and max(_TOY3.values()) >= 175)
T(r'Find the probability that two of the five share a month.', prep_(12, 5) == 1 - F(12 * 11 * 10 * 9 * 8, 12 ** 5) and prep_(12, 5) >= F(1, 2) > prep_(12, 4))
T(r'Bound the probability that two files have the same fingerprint.', _c_pairbound and _c_expbound)
T(r'Wanted: bounds for $P(\text{at least one repeat})$.', _c_pairbound and _c_expbound)
T(r'That is far too high for a system that relies on fingerprints being different.', abs(1 / 0.027 - 37) < 0.1)
T(r'Example 8: eight fair bits Fair bits Eight fair bits are drawn.', 2 ** 8 == 256 and choose(8, 4) == 70)
T(r'Find the probability of (a) exactly four ones, (b) from three to five ones.', F(choose(8, 4), 256) == F(35, 128) and bin_tail(8, 3, 5) == F(91, 128))
T(r'Wanted: three probabilities.', F(1, 16) == F(1, 2) ** 4)
T(r'With a modulus that is not prime, the GCD condition needs a real check.', lcg_fit(1000, 5, 112, 359) == [(21, 7)] and g(112 - 5, 1000) == 1 and (21 * 359 + 7) % 1000 == 546)
T(r"Example 10: a generator that squares extra depth Theorem 9 Run the generator of tab 4's extra depth with $p = 7$, $q = 19$ and the seed $s = 2$.", bbs(7, 19, 2, 6) == [4, 16, 123, 100, 25, 93, 4])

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
KIT_COUNTS = {'keys': 35,
              'key rows': 82,
              'key notes': 9,
              'keys left as sentences': 2,
              'links': 53,
              'links to other sheets': 21,
              'citations left as text': 27,
              'statements stored': 12,
              'chains stacked': 8}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=10)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))


# ───────── 12. reviewed numbers: nothing with a number in it changes without a new reading ─────────
# Sections 1 to 11 test what can be computed. What is left (a general statement such as n >= 2, a number in running
# text, a quiz distractor) was read by a person. This section records, unit by unit, a fingerprint of every statement
# and every plain-text number, in reviewed_numbers.txt. If a unit's fingerprint changes, the check fails and names the
# unit: reread it, then run "python3 -B verify.py --pin" to record the new state. NT10_NO_PINS=1 skips this section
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
elif not os.environ.get('NT10_NO_PINS'):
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

