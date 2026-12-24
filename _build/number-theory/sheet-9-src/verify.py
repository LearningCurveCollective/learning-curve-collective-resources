#!/usr/bin/env python3
"""Check the mathematics in Number Theory 9: RSA.

0. The generated parts (body_top.html, tabs_a.html, tabs_b.html) match what build_parts.py makes from the templates.
1. Structured data: every drill answer is recomputed from its numbers (a private exponent is found by trying every
   class, a power by repeated multiplication); proof-builder orders are exactly the orders the dependency tables
   below allow.
2. Scanner: every statement inside $...$ anywhere in the sheet is read. Each side of a chain that is purely numeric is
   evaluated, and the numeric sides must agree: 7 \\cdot 23 = 161 = 4 \\cdot 40 + 1, 13^7 \\bmod 55 = 7,
   5^{40} \\equiv 45 \\pmod{55}, \\varphi(55) = 4 \\cdot 10 = 40, \\operatorname{lcm}(4, 10) = 20. A congruence with no
   \\pmod takes its modulus from the nearest "modulo $n$" in the same unit of text. A purely numeric statement the
   scanner cannot read is reported.
3. Division lines X = q \\cdot n + r: the remainder is smaller than the divisor.
4. Tables: every table is rebuilt cell by cell (the extended Euclidean tables, the square-and-multiply tables, the
   table of every message, the pairs of exponents, the cost table).
5. Lists: every list of three or more numbers is recognised (the usable exponents, the unchanged messages, the lines
   of Euclid's algorithm, a list named in the reviewed set) or reported.
6. Keys: wherever a unit of text names p, q, n, phi(n), e and d, they belong to one key; every encryption and
   decryption is recomputed. Quiz keys; theorems by brute force; cheat-sheet figure labels; sentences tied to computed
   values; label numbering; numbered references; fingerprints of every unit.
Usage: python3 -B verify.py            (exit code 1 on any failure)
       python3 -B verify.py --leftover  (also list the statements with numbers that no check evaluates)
       python3 -B verify.py --pin       (record the fingerprints after a full reading)
Set NT9_SKIP_SYNC=1 to skip step 0 (used by the planted-error tests, which change the generated parts on purpose).
NT9_FAST=1 skips the brute-force theorem checks, NT9_NO_PINS=1 skips the fingerprints."""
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

# ───────── number helpers (written separately from nt9.py and from the page's JavaScript; brute force wherever it is cheap) ─────────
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

# ───────── 0. generated parts are up to date ─────────
if not os.environ.get('NT9_SKIP_SYNC'):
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
def divline0(x, n):
    """A line of Euclid's algorithm, which keeps the remainder 0: $44 = 4 \\cdot 11 + 0$."""
    return '%d = %d \\cdot %d + %d' % (x, x // n, n, x % n)
# the true-or-false items: each statement with the truth value computed here
_KEYS = [(p, q, e) for p in PRIMES[:8] for q in PRIMES[:8] if p < q for e in range(2, (p - 1) * (q - 1)) if g(e, (p - 1) * (q - 1)) == 1]
TF = {
    'With $\\varphi(n) = 72$, the number $e = 9$ can be the public exponent.': priv(9, 72) is not None,
    'With $\\varphi(n) = 72$, the number $e = 5$ can be the public exponent.': priv(5, 72) is not None,
    'With every RSA key, the message $m = n - 1$ is its own ciphertext.': all(mpow(p * q - 1, e, p * q) == p * q - 1 for p, q, e in _KEYS),
    "Euler's theorem alone proves that decryption returns every message from $0$ to $n - 1$.": all(mpow(m, phi(55), 55) == 1 for m in range(55)),
    'If two RSA moduli have the GCD $1$, the attack of Theorem 7 factors both of them.': any(1 < g(a_, b_) < min(a_, b_) for a_ in (55, 2021) for b_ in (51, 221, 323, 667, 8633) if g(a_, b_) == 1),
}
TF_SOL = {
    'With $\\varphi(n) = 72$, the number $e = 9$ can be the public exponent.': ('$\\gcd(9, 72) = %d$, so $9$ has no inverse modulo $72$ (Theorem 1).' % g(9, 72), g(9, 72) > 1),
    'With $\\varphi(n) = 72$, the number $e = 5$ can be the public exponent.':
        ('$\\gcd(5, 72) = %d$, so $5$ has an inverse modulo $72$. It is $%d$: $5 \\cdot %d = %s$.' % (g(5, 72), priv(5, 72), priv(5, 72), divline(5 * priv(5, 72), 72)), g(5, 72) == 1),
    'With every RSA key, the message $m = n - 1$ is its own ciphertext.':
        ('$n - 1 \\equiv -1 \\pmod n$, and $e$ is odd, so $(-1)^e = -1$. The ciphertext is again $n - 1$.', all(e % 2 == 1 for _p, _q, e in _KEYS) and len(_KEYS) > 300),
    "Euler's theorem alone proves that decryption returns every message from $0$ to $n - 1$.":
        ("Euler's theorem needs $\\gcd(m, n) = 1$. The messages that share a factor with $n$ need Theorems 3 and 4.", all((mpow(m, phi(55), 55) == 1) == (g(m, 55) == 1) for m in range(55))),
    'If two RSA moduli have the GCD $1$, the attack of Theorem 7 factors both of them.':
        ('A GCD of $1$ means the moduli share no prime, and the attacker learns nothing. The attack works only when a prime is shared.', g(2021, 8633) == 1 and g(8633, 7387) == 89),
}
def _sqsol(a, e, n):
    """(the numbers a worked power a^e modulo n may print, the value): the repeated squares of a with their unreduced
    values, the exponents that are powers of 2, and the running products over the binary digits of e, largest first or
    smallest first."""
    S, v, k = set([a, e, n]), a % n, 1
    sq = {1: v}
    while 2 * k <= e:
        S.update([v * v, (v * v) % n]); v = (v * v) % n; k *= 2; sq[k] = v; S.add(k)
    for order_ in (bsum(e), bsum(e)[::-1]):
        cur = None
        for b in order_:
            if cur is None:
                cur = sq[b]
            else:
                S.update([cur * sq[b], (cur * sq[b]) % n]); cur = (cur * sq[b]) % n
    S.update(bsum(e)); S.update(sq.values())
    return S, cur
def _nums(s):
    return [int(v) for v in re.findall(r'(?<![\w.])\d+', s.replace('{,}', ''))]
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k, typ, q, sol = d['kind'], d['type'], d['q'], d['sol']
    A(typ in ('num', 'pair', 'tf') and (typ != 'tf' or isinstance(d['ans'], bool)) and (typ != 'pair' or (len(d['ans']) == 2 and len(d['labels']) == 2)), lab + ': type and answer shape')
    A(typ == 'tf' or k in C.DRILL_HINT, lab + ': a hint exists for this kind')
    ver = VERIFIED_DRILL.setdefault(i + 1, set())
    if k == 'nphi':
        p, qq = d['P'], d['Q']; n, f = p * qq, (p - 1) * (qq - 1)
        A(typ == 'pair' and is_prime(p) and is_prime(qq) and p < qq and d['ans'] == [n, f] and f == phi(n) and d['labels'] == ['n', 'φ(n)']
          and q == 'A key uses $p = %d$ and $q = %d$. Enter $n$ and $\\varphi(n)$.' % (p, qq), lab)
        A(sol == '$n = %d \\cdot %d = %d$ and $\\varphi(n) = %d \\cdot %d = %d$.' % (p, qq, n, p - 1, qq - 1, f), lab + ': the solution multiplies the primes, and the primes minus 1')
        ver.update([p, qq, n, f, p - 1, qq - 1])
    elif k == 'd':
        p, qq, e = d['P'], d['Q'], d['e']; f = (p - 1) * (qq - 1); D = priv(e, f)
        A(typ == 'num' and is_prime(p) and is_prime(qq) and p < qq and 1 < e < f and D is not None and d['ans'] == D and D != e
          and q == 'Find the private exponent $d$ for $p = %d$, $q = %d$ and $e = %d$.' % (p, qq, e), lab)
        if D is not None:
            _g, x, y = bez(f, e)
            first = '$\\varphi(n) = %d \\cdot %d = %d$. ' % (p - 1, qq - 1, f)
            short = first + 'Since $%d \\cdot %d = %s$, the inverse of $%d$ modulo $%d$ is $d = %d$.' % (e, D, divline(e * D, f), e, f, D)
            L = [l_ for l_ in elines(f, e) if l_[3]]
            long_ = first + 'Euclid: %s. Working back, $1 = %d \\cdot %d - %d \\cdot %d$. The coefficient of $%d$ is $%d$, so $d = %d + %d = %d$. Check: $%d \\cdot %d = %s$.' % (
                ', '.join('$%s$' % divline0(a_, b_) for a_, _q, b_, _r in L), x, f, -y, e, e, y, y, f, D, e, D, divline(e * D, f))
            A(sol == short or (y < 0 and x > 0 and sol == long_), lab + ': the solution gives phi(n), then the inverse with its check (directly, or by Euclid and working back)')
            ver.update([p, qq, e, f, D, p - 1, qq - 1, e * D, e * D // f, abs(x), abs(y)] + [v for l_ in L for v in l_])
    elif k == 'dneg':
        f, e, y = d['f'], d['e'], d['y']; _g, bx, by = bez(f, e); D = priv(e, f)
        A(typ == 'num' and _g == 1 and by == y and y < 0 and D == y + f and d['ans'] == D
          and q == 'The extended table for $\\varphi(n) = %d$ and $e = %d$ gives $%d \\cdot %d + %d \\cdot (%d) = 1$. What is $d$?' % (f, e, f, bx, e, y) and f * bx + e * y == 1, lab)
        A(sol == 'The coefficient of $%d$ is $%d$. Add the modulus: $d = %d + %d = %d$. Check: $%d \\cdot %d = %s$.' % (e, y, y, f, D, e, D, divline(e * D, f)), lab + ': the solution adds the modulus and checks the product')
        ver.update([f, e, abs(y), abs(bx), D, e * D, e * D // f])
    elif k == 'b26':
        a, b = d['a'], d['b']; LET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        A(typ == 'num' and 0 <= a < 26 and 0 <= b < 26 and d['ans'] == 26 * a + b
          and q == 'With A as $0$ and Z as $25$, the letter %s is $%d$ and %s is $%d$. What number is the block %s%s, read in base $26$?' % (LET[a], a, LET[b], b, LET[a], LET[b]), lab)
        A(sol == '$%d \\cdot 26 + %d = %d + %d = %d$.' % (a, b, 26 * a, b, 26 * a + b), lab + ': the solution multiplies the first letter by 26 and adds the second')
        ver.update([a, b, 26, 25, 26 * a, 26 * a + b])
    elif k in ('enc', 'dec'):
        n = d['n']; f = keyf(n)
        if k == 'enc':
            base, e = d['m'], d['e']; other = priv(e, f) if f else None
            okq = q == 'Encrypt $m = %d$ with the public key $(%d, %d)$.' % (base, n, e); letter = 'c'
        else:
            base, e = d['c'], d['d']; other = priv(e, f) if f else None
            okq = q == 'Decrypt $c = %d$ with $n = %d$ and $d = %d$.' % (base, n, e); letter = 'm'
        v = mpow(base, e, n)
        A(typ == 'num' and f is not None and other is not None and 0 <= base < n and d['ans'] == v and okq and mpow(v, other, n) == base and v != base, lab)
        S, cur = _sqsol(base, e, n)
        A(cur == v, lab + ': square and multiply reaches the same value')
        direct = '$%s = %s$, so $%s = %d$.' % (ex(base, e), divline(base ** e, n), letter, v)
        if base ** e < 1000:
            tail = sol[len(direct):] if sol.startswith(direct) else None
            okt = tail == ''
            if tail and k == 'dec':
                w = v - n
                okt = tail == ' Check with $e = %d$: $%d \\equiv %d %s$ and $(%d)^%d = %d = %d \\cdot %d + %d$.' % (other, v, w, pm(n), w, other, w ** other, (w ** other - base) // n, n, base) and (w ** other - base) % n == 0
                ver.update([other, abs(w), abs(w ** other), abs((w ** other - base) // n)])
            A(okt, lab + ': the solution is the power, its division by n and the answer (and, for a decryption, a check with e)')
            ver.update([base, e, n, base ** e, base ** e // n, v])
        else:
            quot = set(x // n for x in S)
            A(sol.endswith('So $%s = %d$.' % (letter, v)) and set(_nums(sol)) <= S | quot | {v}, lab + ': every number of the worked power is a repeated square, a product of the used rows, a quotient or the answer')
            A(all('$%s^%s' % (base, ('{%d}' % t if t >= 10 else str(t))) in sol for t in sorted(S & set(2 ** j for j in range(1, 12))) if t <= e), lab + ': the solution shows every repeated square up to the exponent')
            ver.update(S | quot | {v})
    elif k == 'k':
        p, qq, e, dd = d['P'], d['Q'], d['e'], d['d']; n, f = p * qq, (p - 1) * (qq - 1); kk = (e * dd - 1) // f
        A(typ == 'num' and is_prime(p) and is_prime(qq) and p < qq and priv(e, f) == dd and (e * dd - 1) % f == 0 and d['ans'] == kk
          and q == 'For $p = %d$, $q = %d$, $e = %d$ and $d = %d$, the product is $ed = %d = 1 + k \\cdot %d$. What is $k$?' % (p, qq, e, dd, e * dd, f), lab)
        A(sol == '$%d - 1 = %d = %d \\cdot %d$, so $k = %d$. Here $%d = \\varphi(%d)$.' % (e * dd, e * dd - 1, kk, f, kk, f, n) and phi(n) == f, lab + ': the solution subtracts 1, divides by phi(n) and names phi(n)')
        ver.update([p, qq, e, dd, n, f, kk, e * dd, e * dd - 1])
    elif k == 'dpdq':
        p, qq, dd = d['P'], d['Q'], d['d']; f = (p - 1) * (qq - 1)
        A(typ == 'pair' and is_prime(p) and is_prime(qq) and 2 < p < qq and 1 < dd < f and g(dd, f) == 1 and d['ans'] == [dd % (p - 1), dd % (qq - 1)] and d['labels'] == ['d mod %d' % (p - 1), 'd mod %d' % (qq - 1)]
          and q == 'For $p = %d$, $q = %d$ and $d = %d$, enter $d \\bmod (p - 1)$ and $d \\bmod (q - 1)$.' % (p, qq, dd), lab)
        A(sol == '$%s$ and $%s$. The small exponents are $%d$ for the prime $%d$ and $%d$ for the prime $%d$.' % (divline(dd, p - 1), divline(dd, qq - 1), dd % (p - 1), p, dd % (qq - 1), qq)
          and all(mpow(c_, dd, p) == mpow(c_, dd % (p - 1), p) and mpow(c_, dd, qq) == mpow(c_, dd % (qq - 1), qq) for c_ in range(p * qq)), lab + ': the solution is the two divisions, and the small exponents give the same remainders for every ciphertext')
        ver.update([p, qq, dd, p - 1, qq - 1, dd % (p - 1), dd % (qq - 1), dd // (p - 1), dd // (qq - 1)])
    elif k == 'pq':
        n, f = d['n'], d['f']; t = twop(n)
        A(typ == 'pair' and t is not None and f == (t[0] - 1) * (t[1] - 1) and d['ans'] == list(t) and d['labels'] == ['smaller prime', 'larger prime']
          and q == 'A modulus $n = %d$ is a product of two primes, and $\\varphi(n) = %d$. Enter the two primes.' % (n, f), lab)
        if t:
            s_, df = t[0] + t[1], t[1] - t[0]
            A(sol == '$p + q = %d - %d + 1 = %d$ and $(p - q)^2 = %d^2 - 4 \\cdot %d = %d - %d = %d$, so $p - q = %d$. The primes are $%d$ and $%d$. Check: $%d \\cdot %d = %d$.'
              % (n, f, s_, s_, n, s_ * s_, 4 * n, df * df, df, t[1], t[0], t[0], t[1], n) and s_ * s_ - 4 * n == df * df and n - f + 1 == s_, lab + ': the solution finds the sum, the square of the difference, the primes and a check')
            ver.update([n, f, s_, df, s_ * s_, 4 * n, df * df, t[0], t[1]])
    elif k == 'gcd':
        a, b = d['a'], d['b']; gg = g(a, b); L = elines(a, b)
        A(typ == 'num' and a > b and twop(a) and twop(b) and is_prime(gg) and a != b and d['ans'] == gg and q == 'The moduli $%d$ and $%d$ share a prime. Which one?' % (a, b), lab)
        A(sol == 'Euclid: %s. So $\\gcd(%d, %d) = %d$, and $%d = %d \\cdot %d$, $%d = %d \\cdot %d$.' % (', '.join('$%s$' % divline0(x_, y_) for x_, _q, y_, _r in L), a, b, gg, a, gg, a // gg, b, gg, b // gg)
          and is_prime(a // gg) and is_prime(b // gg), lab + ': the solution runs Euclid to the remainder 0, names the GCD and factors both moduli')
        ver.update([a, b, gg, a // gg, b // gg] + [v for l_ in L for v in l_])
    elif k == 'prod':
        n, e, a, b = d['n'], d['e'], d['a'], d['b']; f = keyf(n); Ea, Eb, Eab = mpow(a, e, n), mpow(b, e, n), mpow(a * b, e, n)
        A(typ == 'num' and f is not None and priv(e, f) is not None and 0 < a * b < n and d['ans'] == Eab and (Ea * Eb) % n == Eab and Ea * Eb >= n
          and q == 'With the public key $(%d, %d)$, $E(%d) = %d$ and $E(%d) = %d$. Use Theorem 8 to find $E(%d)$.' % (n, e, a, Ea, b, Eb, a * b), lab)
        A(sol == '$E(%d) \\equiv E(%d) \\cdot E(%d) = %d \\cdot %d = %s$, so $E(%d) = %d$.' % (a * b, a, b, Ea, Eb, divline(Ea * Eb, n), a * b, Eab), lab + ': the solution multiplies the two ciphertexts and reduces the product')
        ver.update([n, e, a, b, a * b, Ea, Eb, Eab, Ea * Eb, Ea * Eb // n])
    elif k == 'tf':
        A(typ == 'tf' and q in TF and d['ans'] is TF[q], lab + ': the statement is on the list of true-or-false items, with the truth value computed there')
        A(q in TF_SOL and TF_SOL[q][1] and TF_SOL[q][0] == sol and ('The statement is ' + ('true' if d['ans'] else 'false')) not in sol, lab + ': the solution gives the reason with the computed numbers')
    else:
        A(False, lab + ': unknown drill kind ' + k)
A(len(C.DRILL) == 20 and 'All 20' in practice and 'Twenty prompts' in practice, 'twenty drill items, as the drill tab says')
A(sorted(set(d['kind'] for d in C.DRILL if d['type'] != 'tf')) == sorted(C.DRILL_HINT), 'the hints are for exactly the drill kinds that take a number')
A(sum(1 for d in C.DRILL if d['type'] == 'tf') == len(TF) == 5 and len(set(d['q'] for d in C.DRILL)) == 20, 'five true-or-false items, each on the list above, and twenty different questions')
# proof builder: the accepted orders are exactly the orders in which every line comes after the lines it depends on
DEPS = {
    'Proof 1': {1: [0], 2: [1], 3: [2], 4: [3], 5: [4]},
    'Proof 2': {1: [0], 2: [1], 4: [0, 3], 5: [2, 4]},
    'Proof 3': {2: [0, 1], 3: [2], 4: [3], 5: [4]},
    'Proof 4': {1: [0], 2: [0], 4: [1, 2, 3], 5: [4]},
    'Proof 5': {2: [0, 1], 3: [0, 1], 4: [0, 1], 5: [2, 3, 4]},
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
A(all_lines >= 90, 'only %d division lines X = q * n + r were found (expected at least 90)' % all_lines)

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
def one_sig(x):
    """A positive fraction rounded to one significant digit, as (digit, power of ten): 584 gives (6, 2)."""
    k = 0
    while x >= 10:
        x /= 10; k += 1
    while x < 1:
        x *= 10; k -= 1
    m = int(x + F(1, 2))
    return (1, k + 1) if m == 10 else (m, k)
def sci_tex(m, k):
    return '10^{%d}' % k if m == 1 else '%d \\times 10^{%d}' % (m, k)
def chunk_rows(top, bottom, heads, cells, width):
    """The rows of a two-line table cut into pieces of `width` columns, with an empty row between the pieces."""
    out = []
    for k_ in range(0, len(heads), width):
        if k_:
            out.append([''])
        out.append([top] + heads[k_:k_ + width]); out.append([bottom] + cells[k_:k_ + width])
    return out
RK = (5, 11, 7)                    # the running key: p, q, e
RK_N, RK_F = RK[0] * RK[1], (RK[0] - 1) * (RK[1] - 1)
RK_D = priv(RK[2], RK_F)
A(RK_D == 23 and RK_N == 55 and RK_F == 40 == phi(55), 'the running key is n = 55, phi(n) = 40, e = 7, d = 23')
sq_tables, xt_tables, pv_tables = 0, 0, 0
SQ_SEEN, XT_SEEN = [], []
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
    elif 'op-table row pv' in attrs:
        h1 = re.search(r'aria-label="every exponent e that is coprime to (\d+) and its inverse d modulo (\d+)"', attrs)
        h2 = re.search(r'aria-label="every message m from 0 to (\d+) and its ciphertext c with the exponent (\d+) modulo (\d+)"', attrs)
        ths = re.findall(r'<th(?: class="(\w*)")?>(\d+)</th>', tbl); tds = re.findall(r'<td(?: class="(\w*)")?>(\d+)</td>', tbl)
        if h1:
            f = int(h1.group(1)); es = [e_ for e_ in range(2, f) if g(e_, f) == 1]
            ok = int(h1.group(2)) == f and rows == chunk_rows('$e$', '$d$', [str(e_) for e_ in es], [str(priv(e_, f)) for e_ in es], 8)
            ok = ok and [(c_, int(v_)) for c_, v_ in tds] == [('one' if priv(e_, f) == e_ else '', priv(e_, f)) for e_ in es] and all(c_ == '' for c_, _v in ths) and len(es) == phi(f) - 1
            ok = ok and sorted(priv(e_, f) for e_ in es) == es
            table_ok(label, ok, 'the exponents coprime to %d with their inverses' % f, rows)
        elif h2:
            K, e, n = (int(v) for v in h2.groups()); t = twop(n); f = keyf(n)
            ok = t is not None and K == n - 1 and f is not None and priv(e, f) is not None
            if ok:
                W = n if n <= 11 else (t[1] if t[1] >= 7 else 2 * t[1])
                cs = [mpow(m_, e, n) for m_ in range(n)]
                ok = rows == chunk_rows('$m$', '$c$', [str(m_) for m_ in range(n)], [str(c_) for c_ in cs], W)
                ok = ok and [(c_, int(v_)) for c_, v_ in ths] == [('nu' if g(m_, n) > 1 else '', m_) for m_ in range(n)]
                ok = ok and [(c_, int(v_)) for c_, v_ in tds] == [('one' if cs[m_] == m_ else '', cs[m_]) for m_ in range(n)] and sorted(cs) == list(range(n))
                ok = ok and all(mpow(c_, priv(e, f), n) == m_ for m_, c_ in enumerate(cs))
            table_ok(label, ok, 'every message modulo %d with its ciphertext' % n, rows)
        else:
            A(False, '%s: a two-line table with an unknown label' % label)
        pv_tables += 1
        A(len(re.findall(r'<tr class="gap"><td colspan="(\d+)"></td></tr>', tbl)) == (len(rows) - 2) // 3, '%s: an empty row between the pieces of the table' % label)
    elif hd == ['Step', 'What the owner does', 'Running example', 'Tool']:
        p, q, e = RK
        table_ok(label, rows[1:] == [['$1$', 'Choose two different primes $p$ and $q$.', '$p = %d$, $q = %d$' % (p, q), 'Sheet 4'],
                                     ['$2$', 'Multiply them: $n = pq$.', '$n = %d \\cdot %d = %d$' % (p, q, RK_N), ''],
                                     ['$3$', 'Compute $\\varphi(n) = (p - 1)(q - 1)$.', '$\\varphi(%d) = %d \\cdot %d = %d$' % (RK_N, p - 1, q - 1, RK_F), 'Sheet 6, Theorem 4'],
                                     ['$4$', 'Choose $e$ with $1 &lt; e &lt; \\varphi(n)$ and $\\gcd(e, \\varphi(n)) = 1$.', '$e = %d$, and $\\gcd(%d, %d) = %d$' % (e, e, RK_F, g(e, RK_F)), 'Sheet 2'],
                                     ['$5$', 'Compute $d$, the inverse of $e$ modulo $\\varphi(n)$.', '$d = %d$, because $%d \\cdot %d = %s$' % (RK_D, e, RK_D, divline(e * RK_D, RK_F)), 'Sheets 3 and 5']]
                 and is_prime(p) and is_prime(q) and p != q and 1 < e < RK_F, 'the five steps that build the running key', rows)
    elif hd == ['Number', 'Running example', 'Public or secret', 'Reason']:
        table_ok(label, rows[1:] == [['$n$', '$%d$' % RK_N, 'public', 'The sender needs it to encrypt.'], ['$e$', '$%d$' % RK[2], 'public', 'The sender needs it to encrypt.'], ['$d$', '$%d$' % RK_D, 'secret', 'It decrypts.'],
                                     ['$p$, $q$', '$%d$, $%d$' % RK[:2], 'secret', 'They give $\\varphi(n)$ by step 3.'], ['$\\varphi(n)$', '$%d$' % RK_F, 'secret', 'It gives $d$ by step 5.']], 'which numbers are public', rows)
    elif len(hd) == 4 and hd[0] == 'Message $m$':
        hs = [re.fullmatch(p_, c_) for p_, c_ in zip((r'\$\\gcd\(m, (\d+)\)\$', r'Ciphertext \$c = m\^(\d+) \\bmod (\d+)\$', r'\$c\^\{(\d+)\} \\bmod (\d+)\$'), hd[1:])]
        ok = all(hs)
        if ok:
            n, e, n2, dd, n3 = int(hs[0].group(1)), int(hs[1].group(1)), int(hs[1].group(2)), int(hs[2].group(1)), int(hs[2].group(2))
            ok = n == n2 == n3 == RK_N and e == RK[2] and dd == RK_D
            ms = [int(r[0].strip('$')) for r in rows[1:] if re.fullmatch(r'\$\d+\$', r[0])]
            ok = ok and len(ms) == len(rows) - 1 == 7 and len(set(ms)) == 7 and all(0 < m_ < n for m_ in ms)
            ok = ok and rows[1:] == [['$%d$' % m_, '$%d$' % g(m_, n), '$%d$' % mpow(m_, e, n), '$%d$' % mpow(mpow(m_, e, n), dd, n)] for m_ in ms] and all(mpow(mpow(m_, e, n), dd, n) == m_ for m_ in ms)
            # the sentence under the table: the first four rows are units, the last three share a factor; two messages are their own ciphertext
            ok = ok and [g(m_, n) == 1 for m_ in ms] == [True] * 4 + [False] * 3 and [m_ for m_ in ms if mpow(m_, e, n) == m_] == [54, 10]
        table_ok(label, ok, 'messages under the running key', rows)
    elif hd == ['If the attacker finds', 'then', 'How']:
        table_ok(label, [r[:2] for r in rows[1:]] == [['$p$ or $q$', 'the whole key'], ['$\\varphi(n)$', '$p$ and $q$'], ['$d$', '$p$ and $q$'], ['$m$ directly from $c$', 'that one message']]
                 and rows[2][2] == 'Sheet 6, Theorem 9. The example below shows the steps.' and rows[3][2] == 'Stated here without proof. The drop-down below shows it on the running key.', 'what the attacker would need', [])
    elif hd == ['Binary digits of $n$', 'Decimal digits of $n$, at most', 'Owner: multiplications to decrypt, at most', 'Trial division: candidates, up to about', 'Time for the trial divisions at one billion per second']:
        want, YEAR = [], 36525 * 864              # seconds in a year of 365.25 days
        for b in (11, 64, 128, 512, 1024, 2048):
            N = math.isqrt(2 ** b)                   # the candidates of trial division: the numbers up to the square root of the largest n
            secs = F(N, 10 ** 9); years = secs / YEAR
            if N < 1000:
                cand, time = '$%d$' % N, 'far less than a second'
            else:
                cand = '$%s$' % sci_tex(*one_sig(F(N)))
                if secs < 60:
                    m_, k_ = one_sig(secs); time = 'about %d seconds' % (m_ * 10 ** k_)
                elif years < 10000:
                    m_, k_ = one_sig(years); time = 'about %s years' % '{:,}'.format(m_ * 10 ** k_)
                else:
                    time = 'about $%s$ years' % sci_tex(*one_sig(years))
            want.append(['$%d$' % b, '$%d$' % len(str(2 ** b - 1)), '$%d$' % sqm_cost(2 ** b - 1), cand, time])
        table_ok(label, rows[1:] == want and all(sqm_cost(2 ** b - 1) == 2 * b - 2 for b in (11, 64, 2048)), 'the cost of decrypting and of trial division', rows)
    else:
        A(False, '%s: a table that no rule rebuilds, with the heading %s' % (label, hd))
A(tables_rebuilt == len(TABLES) == 18, '%d tables were rebuilt out of %d (expected 18)' % (tables_rebuilt, len(TABLES)))
A(sq_tables == 7 and xt_tables == 3 and pv_tables == 2, 'seven square-and-multiply tables, three extended tables and two two-line tables (found %d, %d and %d)' % (sq_tables, xt_tables, pv_tables))

# ───────── 5. lists of numbers ─────────
# A list is read with the words around it. "With the running key the unchanged messages are $0, 1, 10, ...$" has to be
# every message that is its own ciphertext under that key, "From $1$ to $40$ these are $1, 3, 7, ...$" has to be every
# number coprime to 40, "the repeated squares of $7$ modulo $55$ are $7$, $49$, ..." has to be that chain of squares, and
# "The remainders are $40$, $7$, $5$, ..." has to be the remainders of Euclid's algorithm. Lists are written two ways on
# this sheet: inside one formula ($1, 3, 7$) and as separate formulas ($55$, $51$ and $667$). Both are read here. A list
# of three or more numbers with no role is a list of units or divisors, or it is named in LIST_OK with its reason.
LIST_OK = {}
def LK(prefix, items, why):
    LIST_OK[(prefix, tuple(items))] = why
lists_seen, list_kinds = 0, {}
MODS = range(2, 260)
BC = (3, [55, 51, 667], 20)        # the broadcast example: the exponent, the three moduli, the message
A(pairwise(BC[1]) and len(BC[1]) == BC[0] and BC[2] ** BC[0] < BC[1][0] * BC[1][1] * BC[1][2] and all(BC[2] < n for n in BC[1]),
  'the broadcast example has as many pairwise coprime moduli as its exponent, and the message is below each of them')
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
    ('unchanged, running key', re.compile(r'With the running key the unchanged messages are $')),
    ('unchanged', re.compile(r'With \$n = (\d+)\$ and \$e = (\d+)\$ they are $')),
    ('same ciphertext', re.compile(r'With \$n = (\d+)\$ and \$e = (\d+)\$, the messages $')),
    ('usable exponents', re.compile(r'coprime to \$\\varphi\(n\)\$\. From \$1\$ to \$(\d+)\$ these are $')),
    ('odd candidates', re.compile(r'divides \$n\$ by \$2\$, then by $')),
    ('candidates', re.compile(r'divide \$n\$ by the candidates $')),
    ('units that come back', re.compile(r'Theorem 2 still holds: the units $')),
    ('repeated squares', re.compile(r'repeated squares of \$(\d+)\$ modulo \$(\d+)\$ are $')),
    ('Euclid remainders', re.compile(r'The remainders are $')),
    ('shares a ciphertext', re.compile(r'\$(\d+)\^(\d+) = (\d+) = (\d+) \\cdot (\d+) \+ (\d+)\$, so \$c = (\d+)\$, and \$(\d+)\^(\d+) = (\d+)\$\. The messages $')),
    ('moduli', re.compile(r'\$e = (\d+)\$(?:, the| for three owners, whose) moduli (?:are )?$')),
    ('ciphertexts', re.compile(r'(?:The|The three) ciphertexts are $')),
    ('kept secret', re.compile(r'Public key \$\((\d+), (\d+)\)\$, private exponent \$d = (\d+)\$\. The owner keeps $')),
    ('exponents to test', re.compile(r'For \$p = (\d+)\$ and \$q = (\d+)\$, decide which of $')),
    ('came back', re.compile(r'the table above showed $')),
]
ROLE_AFTER = [
    ('primes', re.compile(r' are primes')),
]
def role_of(before, after, L, tail, dots, prev):
    """(kind, it is right, the numbers it rests on) for a list with a role, or None."""
    for kind, rx in ROLE_AFTER:
        if rx.match(after):
            if kind == 'primes':
                return kind, all(is_prime(v) for v in L) and tail is None and not dots, []
    for kind, rx in ROLE_BEFORE:
        mm = rx.search(before)
        if not mm:
            continue
        plain_end = tail is None and not dots
        if kind == 'unchanged, running key':
            return kind, L == fixedm(RK_N, RK[2]) and plain_end and re.match(r': nine of them', after) is not None and len(L) == 9, [RK_N, RK[2]]
        if kind == 'unchanged':
            n, e = int(mm.group(1)), int(mm.group(2))
            return kind, L == fixedm(n, e) and plain_end and re.match(r', again nine', after) is not None and len(L) == 9, [n, e]
        if kind == 'same ciphertext':
            n, e = int(mm.group(1)), int(mm.group(2))
            m2 = re.match(r' all encrypt to \$(\d+)\$', after)
            if not m2:
                return kind, False, []
            c = int(m2.group(1))
            return kind, L == [m for m in range(n) if mpow(m, e, n) == c] and plain_end and g(e, keyf(n) or 1) > 1, [n, e, c]
        if kind == 'usable exponents':
            f = int(mm.group(1))
            return kind, L == cop(f) and plain_end and f == RK_F, [f]
        if kind == 'odd candidates':
            return kind, L == [3, 5, 7] and dots and tail is None, []
        if kind == 'candidates':
            return kind, L == [2, 3, 4] and dots and tail is None, []
        if kind == 'units that come back':
            m2 = re.search(r'\$n = (\d+) = (\d+) \\cdot (\d+)\$.*?\$e = (\d+)\$ and \$d = (\d+)\$', before)
            if not m2:
                return kind, False, []
            n, p, q, e, d = (int(v) for v in m2.groups())
            return kind, n == p * q and L == cop(n) and all(mpow(mpow(u, e, n), d, n) == u for u in L) and plain_end, [n, e, d]
        if kind == 'repeated squares':
            a, n = int(mm.group(1)), int(mm.group(2))
            return kind, L == [mpow(a, 2 ** i_, n) for i_ in range(len(L))] and plain_end and len(L) >= 3, [a, n]
        if kind == 'Euclid remainders':
            chain = [L[0]] + [ln[2] for ln in elines(L[0], L[1])] + [0] if len(L) >= 2 and L[1] else []
            return kind, L == chain and plain_end and (L[0], L[1]) == (RK_F, RK[2]), []
        if kind == 'shares a ciphertext':
            a, e, pw, q_, n, r, c, z, e2, z2 = (int(v) for v in mm.groups())
            ok_ = (a ** e == pw == q_ * n + r and 0 <= r < n and c == r and z == c and e2 == e and z2 == z ** e
                   and L == [m for m in range(n) if mpow(m, e, n) == c] and plain_end and re.match(r' all have the ciphertext \$%d\$' % c, after) is not None)
            return kind, ok_, [a, e, pw, q_, n, r, c]
        if kind == 'moduli':
            e = int(mm.group(1))
            return kind, (e, L) == BC[:2] and plain_end, [e]
        if kind == 'ciphertexts':
            return kind, prev == BC[1] and L == [mpow(BC[2], BC[0], n) for n in BC[1]] and plain_end, [BC[0], BC[2]] + BC[1]
        if kind == 'kept secret':
            n, e, d = (int(v) for v in mm.groups())
            t = twop(n)
            return kind, t is not None and L == [t[0], t[1], keyf(n)] and priv(e, keyf(n)) == d and plain_end and re.match(r' secret as well', after) is not None, [n, e, d]
        if kind == 'exponents to test':
            p, q = int(mm.group(1)), int(mm.group(2))
            f = (p - 1) * (q - 1)
            fit = [1 < x < f and g(x, f) == 1 for x in L]
            return kind, is_prime(p) and is_prime(q) and p != q and True in fit and False in fit and plain_end, [p, q]      # a question: some of the candidates are allowed and some are not
        if kind == 'came back':
            ok_ = (re.match(r' coming back too', after) is not None and plain_end
                   and all(0 < m < RK_N and g(m, RK_N) > 1 and mpow(mpow(m, RK[2], RK_N), RK_D, RK_N) == m for m in L))
            return kind, ok_, [RK_N]
    return None
role_seen = {}
ONE = r'-?\d+(?:\{,\}\d{3})*'
LIST_RX = re.compile(r'(?<!\$)\$(?P<in>[^$]+?)\$(?!\$)|(?P<sep>(?:\$' + ONE + r'\$(?:,| and|, and)\s+){2,}\$' + ONE + r'\$)')
def sep_items(s):
    return [int(v.replace('{,}', '')) for v in re.findall(r'\$(' + ONE + r')\$', s)]
SEP_RX = re.compile(r'(?:\$' + ONE + r'\$(?:,| and|, and)\s+){2,}\$' + ONE + r'\$')
for label, text in UNITS:
    plain_u = re.sub(r'<[^>]+>', ' ', re.sub(r'<table class="(?:cmp|cmp sq|cmp xt|op-table row pv|op-table crt)[^"]*".*?</table>', ' ', text, flags=re.S))      # those tables are rebuilt in section 4; the symbol key is read here
    plain_u = _html.unescape(re.sub(r'[ \t\r\n]+', ' ', plain_u))
    prev = None
    found = []
    for mm in SEP_RX.finditer(plain_u):
        found.append((mm.start(), mm.end(), mm.group(0), sep_items(mm.group(0)), None, False))
    taken = [(a, b) for a, b, *_ in found]
    for mm in re.finditer(r'(?<!\$)\$([^$]+?)\$(?!\$)', plain_u):
        if any(a <= mm.start() < b for a, b in taken):
            continue
        seg = mm.group(1)
        t = seg.replace('{,}', '').strip()
        t = re.sub(r'^[a-z] = ', '', t)                                    # k = 0, 3, 6, 9, ...
        tail, dots = None, False
        if re.search(r',\s*\\l?dots\s*$', t):
            t = re.sub(r',\s*\\l?dots\s*$', '', t); dots = True
        m2 = re.fullmatch(r'(.+?),\s*\\l?dots\s*,\s*(\d+)', t)
        if m2:
            t, tail = m2.group(1), int(m2.group(2))
        if not re.fullmatch(r'-?\d+(?:,\s*-?\d+)+', t):
            continue
        found.append((mm.start(), mm.end(), mm.group(0), [int(v) for v in re.split(r',\s*', t)], tail, dots))
    for start, end, seg, L, tail, dots in sorted(found):
        role = role_of(plain_u[max(0, start - 420):start], plain_u[end:end + 60], L, tail, dots, prev)
        if role is None and len(L) < 3:
            continue                                                       # two numbers with a comma and no role: left to the sentence ties
        lists_seen += 1
        if role is not None:
            kind, ok_, rest = role
            role_seen[kind] = role_seen.get(kind, 0) + 1
            A(ok_, '%s: the list %s is not what its sentence says (%s)' % (label, seg, kind))
            if kind == 'moduli':
                prev = L
            if ok_:
                ver(label).update([abs(v) for v in L] + rest)
            list_kinds[kind] = list_kinds.get(kind, 0) + 1
            continue
        nm = nearest_mod(plain_u, start, end, window=260)
        kind = classify(L, tail, nm) if not dots else None
        if kind is None:
            hit = [why for (pre, items), why in LIST_OK.items() if label.startswith(pre) and items == tuple(L)]
            kind = 'reviewed' if hit else None
        list_kinds[kind] = list_kinds.get(kind, 0) + 1
        A(kind is not None, '%s: the list %s (nearest modulus: %s) has no role in its sentence and is not a list of units or divisors' % (label, seg, nm))
        if kind is not None:
            ver(label).update([abs(v) for v in L] + ([tail] if tail else []) + ([nm] if nm and kind in MOD_KINDS else []))
A(lists_seen >= 15, 'only %d lists of numbers were found (expected at least 15)' % lists_seen)
NEED_ROLES = {'unchanged, running key': 1, 'unchanged': 1, 'same ciphertext': 1, 'usable exponents': 1, 'odd candidates': 1, 'candidates': 1, 'units that come back': 1, 'repeated squares': 1,
              'Euclid remainders': 1, 'shares a ciphertext': 1, 'moduli': 2, 'ciphertexts': 2, 'kept secret': 1, 'exponents to test': 1, 'came back': 1, 'primes': 1}
A(all(role_seen.get(k, 0) >= v for k, v in NEED_ROLES.items()), 'the lists with a role in their sentence were found: %s' % sorted(role_seen.items()))
# ───────── 6. sentences that make a claim about named numbers ─────────
claims = 0
NUMS = r'\$(-?\d[\d{},]*)\$'
def n_(s):
    return int(s.replace('{,}', ''))
CL_PRIME = re.compile(r'(?<!than )(?<!than the )(?<!number in )' + NUMS + r'(?: = [^$]*\$)? (?:is|are) (not )?(prime|composite)\b(?!\?)')
CL_PRIME2 = re.compile(r'\$(\d+) = [^$]*\$ is (prime|composite)\b')
CL_UNIT = re.compile(NUMS + r' is (not )?a unit(?: modulo ' + NUMS + r')?')
CL_PAIRWISE = re.compile(r'((?:\$\d+\$,? (?:and )?){2,})(?:are|is|fail)( not)? pairwise coprime')
CL_COPRIME2 = re.compile(NUMS + r' and ' + NUMS + r' are (not )?coprime')
CL_COPRIMETO = re.compile(NUMS + r' is (not )?coprime to ' + NUMS + r'(?: and to ' + NUMS + r')?(?:, so it is coprime to ' + NUMS + r')?')
CL_SHARES = re.compile(NUMS + r' shares the factor ' + NUMS + r' with ' + NUMS)
CL_INVERSE = re.compile(r'[Tt]he inverse of ' + NUMS + r' modulo (?:\$n = (\d+)\$|' + NUMS + r') is (?:\$d\' = (\d+)\$|' + NUMS + r')')
CL_BINARY = re.compile(NUMS + r'(?:, which)? is \$(1[01]*)\$ in binary')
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
    for mm in CL_SHARES.finditer(pl):
        a, f_, n = n_(mm.group(1)), n_(mm.group(2)), n_(mm.group(3)); claims += 1
        A(g(a, n) == f_ > 1, '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a, f_, n])
    for mm in CL_INVERSE.finditer(pl):
        a = n_(mm.group(1)); n = int(mm.group(2)) if mm.group(2) else n_(mm.group(3)); b = int(mm.group(4)) if mm.group(4) else n_(mm.group(5)); claims += 1
        A(0 < b < n and (a * b) % n == 1, '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a, n, b])
    for mm in CL_BINARY.finditer(pl):
        v = n_(mm.group(1)); claims += 1
        A(binstr(v) == mm.group(2), '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([v, int(mm.group(2))])
A(claims >= 10, 'only %d claim sentences were found (expected at least 10)' % claims)

# ───────── 6·E. ciphertexts written with E( ) ─────────
# "$E(2) = 18$", "$18 \cdot 42 = 756 \equiv 41 = E(6)$": every E(number) on this sheet belongs to the running key. Each is
# replaced by the computed ciphertext, and the statement is then evaluated modulo the running n.
E_RX = re.compile(r'E\((\d+)\)')
e_claims = 0
for label, text in UNITS:
    if not E_RX.search(text):
        continue
    e_here = 0
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', prep(nosvg(text)), flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            if not E_RX.search(stmt):
                continue
            sub = E_RX.sub(lambda m_: str(mpow(int(m_.group(1)), RK[2], RK_N)), stmt)
            if letters(sub) or not (REL.search(sub) or '\\equiv' in sub):
                continue
            e_claims += 1; e_here += 1
            A(evaluate(sub, RK_N) is True, '%s: with the running key, $%s$ is not true' % (label, stmt))
            ver(label).update(int(v) for v in re.findall(r'\d+', stmt))
    A(not e_here or re.search(r'[Rr]unning key|\(%d, %d\)|modulo %d\b' % (RK_N, RK[2], RK_N), re.sub(r'<[^>]+>', ' ', text)) is not None, '%s: E( ) is used with a number, and the running key is not named near it' % label)
A(e_claims >= 8, 'only %d statements with E(number) were found (expected at least 8)' % e_claims)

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
#MULTI#
}
# A class that is printed as a mistake: "Writing $x \equiv 9 \pmod{24}$ would leave out $21$"
WRONG_CLASS = set()
sys_checks, sys_units, multi_seen = 0, 0, {}
SYS_MIN = (3, 1)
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
A(sys_checks >= SYS_MIN[0] and sys_units >= SYS_MIN[1], 'only %d comparisons between congruences for x in %d units (expected at least %d in %d)' % (sys_checks, sys_units, SYS_MIN[0], SYS_MIN[1]))
A(all(any(l.startswith(p) for l in multi_seen) for p in MULTI), 'the list of units with several systems names a unit that is not on the page')

# ───────── 6c. congruences for t and s inside a solution ─────────
# "$3 + 7t \equiv 5 \pmod{11}$, so $7t \equiv 2 \pmod{11}$ ... $t \equiv 16 \equiv 5 \pmod{11}$": each statement in one letter
# is solved here by trying every value of the letter. Inside one unit all the statements for a letter have to have the
# same solutions (compared modulo the least common multiple of their moduli, so that a congruence divided by a common
# factor still matches).
def lin_sol(stmt, ctx):
    """(letter, n, the set of values from 0 to n - 1 for which the whole chain holds), or None when the statement is not a
    congruence with numbers in the one letter t or s."""
    if '\\equiv' not in stmt or '\\not\\equiv' in stmt:
        return None
    bare = re.sub(r'\\[a-zA-Z]+', ' ', stmt)
    lets = set(re.findall(r'[A-Za-z]', bare))
    if len(lets) != 1 or not (lets <= {'t', 's'}):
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
A(lin_seen >= 6 and lin_units >= 3, 'only %d congruences for t in %d units (expected at least 6 in 3)' % (lin_seen, lin_units))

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
    vals = [re.fullmatch(r"\$(-?\d+)\$", o) for o in q_['opts']]
    A(q_['q'] == question and all(vals), name + ': the question is the one the key was written for, with four numbers as options')
    A(all(vals) and int(vals[0].group(1)) == value and all(int(v.group(1)) != value for v in vals[1:]) and cond, name + ': the first option is the computed value %s and no other option is' % value)
    A(all(vals) and sorted(int(v.group(1)) for v in vals[1:]) == sorted(wrong) and len(set(wrong)) == 3, name + ': the other three options are the computed slips %s' % sorted(wrong))
p_, q_r, e_r = RK
KB = (43, 47, 17)                  # the second key of the sheet
KB_N, KB_F = KB[0] * KB[1], (KB[0] - 1) * (KB[1] - 1)
KB_D = priv(KB[2], KB_F)
A((KB_N, KB_F, KB_D) == (2021, 1932, 341) and is_prime(43) and is_prime(47) and g(17, 1932) == 1, 'the second key is n = 2021, phi(n) = 1932, e = 17, d = 341')
def enc(m):
    return mpow(m, RK[2], RK_N)
def dec(c):
    return mpow(c, RK_D, RK_N)
key(QA, 1, 'Which numbers of an RSA key are published?', '$n$ and $e$', ['$n$ and $d$', '$p$, $q$ and $e$', '$n$, $e$ and $\\varphi(n)$'],
    (RK_N, e_r, RK_D, p_, q_r, RK_F) == (55, 7, 23, 5, 11, 40) and priv(e_r, RK_F) == RK_D and (p_ - 1) * (q_r - 1) == RK_F and enc(13) == 7 and dec(7) == 13)
key(QA, 2, 'How is the private exponent $d$ defined?', 'It is the inverse of $e$ modulo $\\varphi(n)$',
    ['It is the inverse of $e$ modulo $n$', 'It is the remainder of $n$ on division by $e$', 'It is any number coprime to $\\varphi(n)$'],
    7 * 23 == 161 == 4 * 40 + 1 and inv(7, 55) == 8 != RK_D and any(mpow(enc(m), 8, 55) != m for m in range(55)) and g(3, 40) == 1 and (7 * 3) % 40 != 1 and 7 * 3 == 21 and 55 % 7 != RK_D
    and any(mpow(enc(m), 55 % 7, 55) != m for m in range(55)))
_T1 = all((len([d for d in range(1, f) if (e * d) % f == 1]) == 1) == (g(e, f) == 1) and (g(e, f) == 1 or not [d for d in range(0, 2 * f) if (e * d) % f == 1]) for f in range(2, 121) for e in range(1, f))
key(QA, 3, 'For which exponents $e$ does a private exponent exist (Theorem 1)?', 'Exactly for the $e$ with $\\gcd(e, \\varphi(n)) = 1$',
    ['Exactly for the prime numbers $e$', 'Exactly for the $e$ with $\\gcd(e, n) = 1$', 'For every odd $e$'],
    _T1 and is_prime(5) and 5 % 2 == 1 and g(5, 40) == 5 and priv(5, 40) is None and not is_prime(9) and g(9, 40) == 1 and priv(9, 40) is not None and g(2, 55) == 1 and g(2, 40) == 2 and priv(2, 40) is None)
key(QA, 4, 'A sender wants to encrypt the message $m$ for the owner of a key. What does the sender compute?', "$m^e \\bmod n$, with the owner's public key $(n, e)$",
    ["$m^d \\bmod n$, with the owner's private exponent $d$", '$m \\cdot e \\bmod n$', '$m^e \\bmod \\varphi(n)$'],
    enc(13) == 7 and mpow(13, RK_D, RK_N) != 7 and (13 * 7) % 55 != 7 and mpow(13, 7, RK_F) != 7)
key(QA, 5, 'What does Theorem 2 prove, and with which tool?', "Decryption returns every message that is coprime to $n$, by Euler's theorem",
    ["Decryption returns every message from $0$ to $n - 1$, by Euler's theorem", 'Decryption returns every message that is coprime to $n$, by the Chinese remainder theorem',
     "Encryption cannot be undone without $d$, by Fermat's little theorem"],
    all(mpow(m, 40, 55) == 1 for m in cop(55)) and all(mpow(m, 40, 55) != 1 for m in range(55) if g(m, 55) > 1) and mpow(5, 40, 55) == 45 and all(mpow(m, 161, 55) == m for m in range(55)))
_PR = [p for p in range(2, 60) if is_prime(p)]
key(QA, 6, 'Why does the proof of Theorem 4 work modulo $p$ and modulo $q$ separately?', 'Modulo a prime, every $m$ is either a unit or a multiple of the prime, and both cases are short',
    ['Because $ed \\equiv 1$ modulo $p$ and modulo $q$', "Because Euler's theorem holds for every $m$ modulo a prime", 'Because every message is smaller than $p$ and smaller than $q$'],
    all(g(m, p) == 1 or m % p == 0 for p in _PR for m in range(2 * p)) and g(15, 55) == 5 and 15 % 55 != 0 and (161 % 4, 161 % 10) == (1, 1) and 161 % 11 != 1 and all(mpow(0, p - 1, p) != 1 for p in _PR) and 54 > 11 > 5)
_COMB = all(((x - y) % (p * q) == 0) == ((x - y) % p == 0 and (x - y) % q == 0) for p in _PR[:8] for q in _PR[:8] if p != q for x in range(0, p * q, 3) for y in range(0, 2 * p * q, 5))
key(QA, 7, 'Which earlier result joins $m^{ed} \\equiv m \\pmod p$ and $m^{ed} \\equiv m \\pmod q$ into one congruence modulo $pq$?', 'Sheet 8, Theorem 1: coprime moduli combine',
    ["Sheet 7, Theorem 4: Euler's theorem", 'Sheet 5, Theorem 2: the inverse is unique', 'Sheet 6, Theorem 4: $\\varphi(pq) = (p - 1)(q - 1)$'],
    _COMB and all(g(p, q) == 1 for p in _PR for q in _PR if p != q))
key(QA, 8, 'What does Theorem 5 say about encryption with a proper key?', 'Different messages have different ciphertexts',
    ['Every message is changed by encryption', 'The ciphertext is larger than the message', 'Two messages can share a ciphertext, but only if both share a factor with $n$'],
    len({enc(m) for m in range(55)}) == 55 and enc(10) == 10 and enc(13) == 7 < 13 and len({enc(m) for m in range(55) if g(m, 55) > 1}) == 15)
key(QA, 9, 'What does the safety of an RSA key rest on?', 'No fast method for factoring a large $n$ is known',
    ['A proof that factoring a large $n$ is impossible', 'Keeping the method of encryption secret', 'Keeping the public exponent $e$ secret'], True)
key(QA, 10, 'Two RSA moduli $n_1$ and $n_2$ share one prime. What can an attacker do (Theorem 7)?',
    "Compute $\\gcd(n_1, n_2)$ with Euclid's algorithm. It is the shared prime, and it factors both moduli",
    ['Nothing, because a GCD of two large numbers takes too long', 'Factor only the smaller of the two moduli', 'Read the messages, but not find the primes'],
    g(8633, 7387) == 89 and 8633 == 89 * 97 and 7387 == 89 * 83 and all(g(p * a, p * b) == p for p in _PR[:9] for a in _PR[:9] for b in _PR[:9] if len({p, a, b}) == 3) and len(elines(8633, 7387)) == 4)
# Quiz B: the value is computed, and each wrong option is the result of the slip that its explanation names
num_key(QB, 1, 'A key uses $p = 7$ and $q = 13$. What is $\\varphi(n)$?', (7 - 1) * (13 - 1), [7 * 13 - 1, 7 * 13, 7 * (13 - 1)], phi(91) == 72)
num_key(QB, 2, 'Which of these numbers can be the public exponent when $\\varphi(n) = 60$?', [x for x in (7, 9, 15, 25) if g(x, 60) == 1][0], [9, 15, 25],
        fz(60) == [(2, 2), (3, 1), (5, 1)] and (g(7, 60), g(9, 60), g(15, 60), g(25, 60)) == (1, 3, 15, 5))
num_key(QB, 3, 'The extended table for $\\varphi(n) = 60$ and $e = 17$ ends with the row $60 \\cdot 2 + 17 \\cdot (-7) = 1$. What is $d$?', priv(17, 60), [bez(60, 17)[2], -bez(60, 17)[2], bez(60, 17)[1]],
        bez(60, 17) == (1, 2, -7) and priv(17, 60) == -7 + 60 and 17 * 53 == 901 == 15 * 60 + 1 and 17 * 7 == 119 == 1 * 60 + 59)
num_key(QB, 4, 'What is the private exponent for $p = 3$, $q = 11$ and $e = 7$?', priv(7, 2 * 10), [inv(7, 33), 20 - 7, 7],
        7 * 3 == 21 == 1 * 20 + 1 and 7 * 19 == 133 == 4 * 33 + 1 and 7 * 13 == 91 == 4 * 20 + 11 and 7 * 7 == 49 == 2 * 20 + 9)
num_key(QB, 5, 'With the public key $(55, 7)$, what is the ciphertext of $m = 2$?', enc(2), [2 ** 7, 2 * 7, 2 ** 7 % RK_F], 2 ** 7 == 128 == 2 * 55 + 18 and 128 == 3 * 40 + 8)
num_key(QB, 6, 'The owner of the key $n = 55$, $d = 23$ receives $c = 2$. Which message was sent?', dec(2), [enc(2), 2 * 23, dec(7)],
        2 ** 5 == 32 and 2 ** 10 == 1024 == 18 * 55 + 34 and 34 ** 2 == 1156 == 21 * 55 + 1 and mpow(2, 20, 55) == 1 and (2 ** 3) % 55 == 8 and enc(8) == 2 and enc(13) == 7)
key(QB, 7, 'For the running key, $ed = 161$. Which line shows that $m^{161} \\equiv m \\pmod{11}$ for every integer $m$?', '$161 = 1 + 16 \\cdot 10$, and Theorem 3 for the prime $11$',
    ['$161 = 14 \\cdot 11 + 7$, so $m^{161} \\equiv m^7$', "$161 = 1 + 4 \\cdot 40$, and Euler's theorem modulo $55$", '$161 \\equiv 7 \\pmod{11}$, and $7$ is the public exponent'],
    e_r * RK_D == 161 == 1 + 16 * 10 == 14 * 11 + 7 == 1 + 4 * 40 and all(mpow(m, 161, 11) == m % 11 for m in range(0, 44)) and mpow(2, 7, 11) != 2 and any(mpow(m, 40, 55) != 1 for m in range(1, 55)) and 161 % 11 == 7)
_b8 = lambda a, b: '$%d$ and $%d$' % (a, b)
key(QB, 8, 'Theorem 6 uses the exponents $d \\bmod (p - 1)$ and $d \\bmod (q - 1)$. What are they for $p = 43$, $q = 47$ and $d = 341$?', _b8(KB_D % 42, KB_D % 46),
    [_b8(KB_D % 43, KB_D % 47), _b8(KB_D % 46, KB_D % 42), _b8(KB[2], KB[2])],
    (KB_D % 42, KB_D % 46) == (5, 19) and 341 == 8 * 42 + 5 == 7 * 46 + 19 == 7 * 43 + 40 == 7 * 47 + 12)
_s9 = 221 - 192 + 1
key(QB, 9, 'A modulus $n = 221$ is a product of two primes, and $\\varphi(n) = 192$. What are the primes?', _b8(*twop(221)), [_b8(11, 19), _b8(13 - 1, 17 - 1), _b8(7, 23)],
    twop(221) == (13, 17) and keyf(221) == 192 and _s9 == 30 == 13 + 17 == 11 + 19 == 7 + 23 and _s9 ** 2 - 4 * 221 == 900 - 884 == 16 == (17 - 13) ** 2 and 11 * 19 == 209 and 7 * 23 == 161)
num_key(QB, 10, 'With the public key $(55, 7)$, $E(2) = 18$ and $E(4) = 49$. Without computing a seventh power, what is $E(8)$?', enc(8), [(enc(2) + enc(4)) % 55, 2 * enc(2), enc(2) * enc(4)],
        (enc(2), enc(4)) == (18, 49) and 18 * 49 == 882 == 16 * 55 + 2 and 18 + 49 == 67 == 1 * 55 + 12)
for qid, qs in C.QUIZ.items():
    for i, q_ in enumerate(qs):
        A(not re.search(r'\b(first|second|third|fourth|last) (option|choice|answer)|\boption [A-D]\b|\b[Cc]hoice [A-D]\b', q_['exp']), '%s q%d: the explanation names an option by its position, and the options are shuffled' % (qid, i + 1))

# ───────── 8. theorems and stated facts, by brute force ─────────
if not os.environ.get('NT9_FAST'):
    R_ = range
    _P = [p for p in R_(2, 32) if is_prime(p)]
    def _keys(primes, emax=None):
        """Every key (p, q, e, d) with p < q from the list and every allowed e (up to emax when it is given)."""
        for i_, p in enumerate(primes):
            for q in primes[i_ + 1:]:
                f = (p - 1) * (q - 1)
                for e in R_(2, f if emax is None else min(f, emax + 1)):
                    if g(e, f) == 1:
                        yield p, q, e, priv(e, f)
    _K_ALL = list(_keys(_P[:6]))                     # primes up to 13: every allowed exponent
    _K_BIG = list(_keys(_P, 9))                      # primes up to 31: the exponents up to 9
    A(len(_K_ALL) > 120 and len(_K_BIG) > 100, 'the brute-force checks run over %d + %d keys' % (len(_K_ALL), len(_K_BIG)))
    A(_T1 and all(priv(e, f) is None for f in R_(2, 200) for e in R_(1, f) if g(e, f) > 1) and all((e * priv(e, f)) % f == 1 for f in R_(2, 200) for e in R_(1, f) if g(e, f) == 1),
      'Theorem 1: exactly one d from 1 to f - 1 with ed = 1 modulo f when gcd(e, f) = 1, and none otherwise (f up to 199)')
    A(all(priv(e, (p - 1) * (q - 1)) == bez((p - 1) * (q - 1), e)[2] % ((p - 1) * (q - 1)) for p, q, e, d in _K_ALL), 'the extended table gives the private exponent: the coefficient of e, reduced modulo phi(n)')
    A(all(mpow(mpow(m, e, p * q), d, p * q) == m for p, q, e, d in _K_ALL for m in cop(p * q)), 'Theorem 2: decryption returns every message coprime to n (every key with primes up to 13)')
    A(all(mpow(m, p * q - p - q + 1, p * q) == 1 for p, q, e, d in _K_ALL[::7] for m in cop(p * q)) and all(mpow(m, (p - 1) * (q - 1), p * q) != 1 for p, q, e, d in _K_ALL[::7] for m in R_(p * q) if g(m, p * q) > 1),
      "Euler's theorem holds for the units modulo pq and for no other number")
    A(all(mpow(m, 1 + k * (p - 1), p) == m % p for p in [x for x in R_(2, 60) if is_prime(x)] for k in R_(0, 13) for m in R_(-p, 2 * p + 1)), 'Theorem 3: m^(1 + k(p - 1)) = m modulo p for every m (primes below 60, k up to 12)')
    A(all(mpow(m, e * d, p * q) == m and mpow(mpow(m, e, p * q), d, p * q) == m for p, q, e, d in _K_ALL for m in R_(p * q)), 'Theorem 4: decryption returns every message (every key with primes up to 13)')
    A(all(mpow(mpow(m, e, p * q), d, p * q) == m for p, q, e, d in _K_BIG for m in R_(p * q)), 'Theorem 4: decryption returns every message (primes up to 31, exponents up to 9)')
    A(all(mpow(mpow(m, d, p * q), e, p * q) == m for p, q, e, d in _K_ALL for m in R_(p * q)), 'the other order, m^d and then the power e, also returns every message')
    A(all(sorted(mpow(m, e, p * q) for m in R_(p * q)) == list(R_(p * q)) for p, q, e, d in _K_ALL), 'Theorem 5: the ciphertexts of 0 to n - 1 are 0 to n - 1, each once')
    A(all(len({mpow(m, e, p * q) for m in R_(p * q)}) < p * q for p in _P[:6] for q in _P[:6] if p < q for e in R_(2, (p - 1) * (q - 1)) if g(e, (p - 1) * (q - 1)) > 1),
      'with an exponent that is not coprime to phi(n), two messages share a ciphertext (every such exponent, primes up to 13)')
    A(all(crt((mpow(c, d % (p - 1), p), p), (mpow(c, d % (q - 1), q), q)) == mpow(c, d, p * q) for p, q, e, d in _K_ALL if p > 2 for c in R_(p * q)), 'Theorem 6: the two small powers and the Chinese remainder theorem give c^d mod n')
    A(all(g(p * a, p * b) == p for p in _P for a in _P for b in _P if len({p, a, b}) == 3), 'Theorem 7: gcd(p q1, p q2) = p for three different primes up to 31')
    A(all(divs(a * b) == sorted({1, a, b, a * b}) for a in _P for b in _P if a != b), 'a product of two different primes has the four divisors 1, a, b, ab')
    A(all((mpow(a, e, p * q) * mpow(b, e, p * q)) % (p * q) == mpow(a * b, e, p * q) for p, q, e, d in _K_ALL[::5] for a in R_(0, p * q, 3) for b in R_(0, p * q, 7)), 'Theorem 8: E(a) E(b) = E(ab) modulo n')
    A(any((mpow(a, 7, 55) + mpow(b, 7, 55)) % 55 != mpow(a + b, 7, 55) for a in R_(55) for b in R_(55)), 'sums do not pass through')
    _TR3 = [t_ for t_ in itertools.combinations(R_(5, 40, 2), 3) if pairwise(t_)]
    A(len(_TR3) > 100 and all(crt(*[(mpow(m, 3, n), n) for n in t_]) == m ** 3 for t_ in _TR3[::9] for m in R_(0, min(t_))), 'Theorem 9 for e = 3: the solution of the three congruences is m^3 itself')
    _PR2 = [(a, b) for a in R_(3, 60) for b in R_(a + 1, 60) if g(a, b) == 1]
    A(all(sols([(mpow(m, 2, a), a), (mpow(m, 2, b), b)])[0] == [m * m] for a, b in _PR2[::11] for m in R_(0, a)), 'Theorem 9 for e = 2: two coprime moduli')
    A(crt(*[(mpow(BC[2], 3, n), n) for n in BC[1]]) == BC[2] ** 3 == 8000 and round(8000 ** (1 / 3)) ** 3 == 8000, 'the broadcast example: the solution is 8000, the cube of 20')
    # the drop-downs
    A(all(mpow(mpow(m, e, p * q), priv(e, lcm(p - 1, q - 1)), p * q) == m and priv(e, lcm(p - 1, q - 1)) == d % lcm(p - 1, q - 1) for p, q, e, d in _K_ALL for m in R_(p * q)),
      "the inverse of e modulo lcm(p - 1, q - 1) decrypts every message, and it is d mod the least common multiple")
    A(lcm(4, 10) == 20 and priv(7, 20) == 3 == 23 % 20 and all(mpow(enc(m), 3, 55) == m for m in R_(55)) and 7 ** 3 == 343 == 6 * 55 + 13, 'the running key with the exponent 3 in place of 23')
    A(all((x % lcm(m, n) == 0) == (x % m == 0 and x % n == 0) for m in R_(1, 25) for n in R_(1, 25) for x in R_(0, 2 * m * n)), 'a multiple of p - 1 and of q - 1 is the same as a multiple of their least common multiple')
    A(phi(9) == 6 and (5 * 5) % 6 == 1 and [m for m in R_(9) if mpow(mpow(m, 5, 9), 5, 9) != m] == [3, 6] and all(mpow(mpow(u, 5, 9), 5, 9) == u for u in cop(9)), 'p = q = 3 with e = d = 5: the units come back, and 3 and 6 do not')
    _odd = [(p, q, e, d) for p, q, e, d in _K_ALL if p > 2]
    A(all(len(fixedm(p * q, e)) == (1 + g(e - 1, p - 1)) * (1 + g(e - 1, q - 1)) >= 9 for p, q, e, d in _odd), 'unchanged messages: (1 + gcd(e - 1, p - 1))(1 + gcd(e - 1, q - 1)) of them, at least nine for odd primes')
    A(all(set(crt((r, p), (s_, q)) for r in (0, 1, p - 1) for s_ in (0, 1, q - 1)) <= set(fixedm(p * q, e)) for p, q, e, d in _odd), 'the nine messages with remainders 0, 1 or -1 modulo each prime are unchanged')
    A(crt((0, 5), (1, 11)) == 45 and crt((4, 5), (1, 11)) == 34 and len(fixedm(55, 7)) == 9 == len(fixedm(33, 3)), 'the two pairs named for n = 55, and nine unchanged messages for both keys')
    A(all(e % 2 == 1 for p, q, e, d in _odd), 'with odd primes every allowed exponent is odd')
    # d gives the factors: the running example, and the general step
    A(7 * 23 - 1 == 160 == 2 ** 5 * 5 and mpow(2, 5, 55) == 32 and mpow(2, 10, 55) == 34 and mpow(2, 20, 55) == 1 and 34 not in (1, 54) and (34 * 34 - 1) == 33 * 35 and g(33, 55) == 11 and g(35, 55) == 5,
      'd gives the factors on the running key: 34 is a square root of 1, and the two GCDs are 11 and 5')
    A(all(g(x - 1, p * q) in (p, q) and g(x + 1, p * q) in (p, q) for p in _P[1:7] for q in _P[1:7] if p < q for x in R_(2, p * q - 1) if (x * x) % (p * q) == 1), 'a square root of 1 other than 1 and -1 gives both primes')
    A(all(len([x for x in R_(p * q) if (x * x) % (p * q) == 1]) == 4 for p in _P[1:7] for q in _P[1:7] if p < q), 'modulo a product of two different odd primes, 1 has four square roots')
    def _splits(n, e, d, a):
        """The attack of the drop-down with the base a: True when it finds a factor of n."""
        t = e * d - 1
        while t % 2 == 0:
            t //= 2
        x = mpow(a, t, n)
        while x != 1:
            y = (x * x) % n
            if y == 1:
                return x != n - 1
            x = y
        return False
    A(all(2 * sum(1 for a in cop(p * q) if _splits(p * q, e, d, a)) >= len(cop(p * q)) for p, q, e, d in _odd), 'for every key with odd primes up to 13, at least half of the bases split n')
    # the key from n and phi(n), and the counts in tab 4
    A(all(sorted([((n - f + 1) + math.isqrt((n - f + 1) ** 2 - 4 * n)) // 2, ((n - f + 1) - math.isqrt((n - f + 1) ** 2 - 4 * n)) // 2]) == [p, q] for p in _P for q in _P if p < q for n, f in [(p * q, (p - 1) * (q - 1))]),
      'p and q from n and phi(n): p + q = n - phi(n) + 1, and (p - q)^2 = (p + q)^2 - 4n')
    A(all(sqm_cost(e) <= 2 * (len(binstr(e)) - 1) for e in R_(1, 5000)) and all(len(binstr(d)) <= len(binstr(n)) for n in (55, 2021, 3127) for d in R_(1, n)), 'square and multiply: at most 2(b - 1) multiplications for an exponent of b binary digits')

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
    """Column headings, then each row: its heading and the numbers in its cells."""
    out = S_(range(n))
    for r in range(m):
        out.append(str(r))
        out += [str(x) for s_ in range(n) for x in range(m * n) if (x % m, x % n) == (r, s_)]
    return out
_ed = e_r * RK_D
_c13 = enc(13)
_s2, _s4 = 13 ** 2 % RK_N, (13 ** 2 % RK_N) ** 2
_sq7 = [mpow(_c13, 2 ** i_, RK_N) for i_ in range(5)]
_used = [v for i_, v in enumerate(_sq7) if 2 ** i_ in bsum(RK_D)]
_el2 = elines(KB_F, KB[2])
_bz = bez(KB_F, KB[2])
_sg = mpow(13, RK_D, RK_N)
_el = elines(8633, 7387)
_sh = g(8633, 7387)
_td = one_sig(F(2 ** (2048 // 2)))
FIG_WANT = [
    ['one key, two parts', 'public', 'n = %d' % RK_N, 'e = %d' % e_r, 'private', 'd = %d' % RK_D, 'p = %d, q = %d' % (p_, q_r), 'anyone may know it', 'only the owner', 'encrypt: c = m^{e} mod n', 'decrypt: m = c^{d} mod n'],
    ['building a key', 'two primes: p = %d, q = %d' % (p_, q_r), 'n = %d · %d = %d' % (p_, q_r, RK_N), 'φ(n) = %d · %d = %d' % (p_ - 1, q_r - 1, RK_F), 'e = %d, with gcd(%d, %d) = %d' % (e_r, e_r, RK_F, g(e_r, RK_F)),
     'd = %d: %d · %d = %s' % (RK_D, e_r, RK_D, '%d = %d · %d + %d' % (_ed, _ed // RK_F, RK_F, _ed % RK_F)), 'public: (%d, %d). private: %d' % (RK_N, e_r, RK_D)],
    ['d for n = %d, e = %d: φ(n) = %d' % (KB_N, KB[2], KB_F)] + ['%d = %d · %d + %d' % ln for ln in _el2[:-1]]
    + ['work back through the lines:', '%d · %d − %d · %d = 1' % (_bz[2], KB[2], -_bz[1], KB_F), 'd = %d' % KB_D, 'check: %d · %d = %s' % (KB[2], KB_D, dl(KB[2] * KB_D, KB_F))],
    ['encrypt m = 13 with the public key (%d, %d)' % (RK_N, e_r), '13^{2} = %s, so 13^{2} ≡ %d' % (dl(169, RK_N), _s2), '13^{4} ≡ %d^{2} = %d' % (_s2, _s4), '%d = %s' % (e_r, ' + '.join(S_(bsum(e_r)))),
     '13^{%d} ≡ %d · %d · 13 = %d' % (e_r, _s4, _s2, _s4 * _s2 * 13), dl(_s4 * _s2 * 13, RK_N), 'c = %d' % _c13, '%d squarings and %d more multiplications' % (len(binstr(e_r)) - 1, binstr(e_r).count('1') - 1)],
    ['decrypt c = %d with the private exponent %d' % (_c13, RK_D), 'exponent', 'power of %d' % _c13] + [x for i_ in range(5) for x in (str(2 ** i_), str(_sq7[i_]))]
    + ['%d = %s: use the gold columns' % (RK_D, ' + '.join(S_(bsum(RK_D)))), '%s ≡ %d (mod %d)' % (' · '.join(S_(_used)), dec(_c13), RK_N), 'm = %d' % dec(_c13),
       '%d squarings and %d more multiplications,' % (len(binstr(RK_D)) - 1, binstr(RK_D).count('1') - 1), 'not the %d of the direct way' % (RK_D - 1)],
    ['both orders give the message back', 'encrypt, then decrypt', '13', str(_c13), str(dec(_c13)), 'e = %d' % e_r, 'd = %d' % RK_D, 'sign, then check', '13', str(_sg), str(mpow(_sg, e_r, RK_N)), 'd = %d' % RK_D, 'e = %d' % e_r,
     '(m^{e})^{d} = m^{ed} = (m^{d})^{e}', 'all modulo n = %d' % RK_N],
    ['a message m with gcd(m, %d) = 1' % RK_N, 'ed = %d · %d = %d = %d · %d + %d' % (e_r, RK_D, _ed, _ed // RK_F, RK_F, _ed % RK_F), 'm^{%d} = (m^{%d})^{%d} · m' % (_ed, RK_F, _ed // RK_F), 'Euler: m^{%d} ≡ 1 (mod %d)' % (RK_F, RK_N),
     'm^{%d} ≡ m (mod %d)' % (_ed, RK_N), 'this covers the %d units modulo %d' % (len(cop(RK_N)), RK_N), 'and says nothing about the other %d' % (RK_N - len(cop(RK_N)))],
    ['modulo the prime %d: %d = %d · %d + %d' % (p_, _ed, _ed // (p_ - 1), p_ - 1, _ed % (p_ - 1)), '%d does not divide m' % p_, 'Fermat: m^{%d} ≡ 1' % (p_ - 1), 'm^{%d} = (m^{%d})^{%d} m ≡ m' % (_ed, p_ - 1, _ed // (p_ - 1)), '%d divides m' % p_, 'm ≡ 0',
     'm^{%d} ≡ 0 ≡ m' % _ed, 'm^{%d} ≡ m (mod %d) for every m' % (_ed, p_), 'the same modulo %d: %d = %d · %d + %d' % (q_r, _ed, _ed // (q_r - 1), q_r - 1, _ed % (q_r - 1)), 'then Sheet 8 combines the two primes'],
    ['the %d messages: row m mod %d, column m mod %d' % (RK_N, p_, q_r)] + _grid_labels(p_, q_r)
    + ["%d units: Euler's theorem is enough" % len(cop(RK_N)), '%d share a factor with %d (row 0, column 0)' % (RK_N - len(cop(RK_N)), RK_N), 'decryption returns all %d' % RK_N],
    ['the same key, seen from two sides', 'the owner', 'knows p and q', 'φ(n) = (p − 1)(q − 1)', 'd by Euclid: fast', 'everyone else', 'knows n and e', 'must factor n first', 'no fast method known', 'for n with 2048 binary digits:',
     'decrypt: at most %d multiplications' % (2 * (2048 - 1)), 'trial division: about %d × 10^{%d} candidates' % _td, 'better methods exist, and are still far too slow'],
    ['two moduli with a shared prime', 'n_{1} = 8633 and n_{2} = 7387'] + ['%d = %d · %d + %d' % ln for ln in _el]
    + ['gcd = %d, found in %d lines' % (_sh, len(_el)), '8633 = %d · %d,  7387 = %d · %d' % (_sh, 8633 // _sh, _sh, 7387 // _sh), 'both keys are broken, with no factoring'],
    ['what plain RSA gives away', 'the same message gives the same ciphertext,', 'so a guess can be checked', 'a small message: 12^{3} = %d < 3127' % 12 ** 3, 'nothing was reduced, so take the cube root', 'products pass through: modulo %d,' % RK_N,
     'E(2) · E(3) = %d · %d ≡ %d = E(6)' % (enc(2), enc(3), enc(2) * enc(3) % RK_N), 'the fix: add random padding to m', 'before encrypting'],
]
A(len(FIGS) == len(FIG_WANT) == 12, 'twelve cheat-sheet figures')
for i_, (got, want) in enumerate(zip(FIGS, FIG_WANT)):
    A(got == want, 'cheat-sheet figure %d: its labels are not what the numbers give: %s' % (i_ + 1, [(a_, b_) for a_, b_ in zip(got, want) if a_ != b_][:3] or (len(got), len(want))))
A(_s4 < RK_N and _el2[-2][3] == 1 and _bz[0] == 1 and _bz[1] < 0 < _bz[2] and _bz[2] == KB_D and twop(3127) == (53, 59) and 12 ** 3 < 3127 and enc(6) == enc(2) * enc(3) % RK_N and 8633 // _sh * _sh == 8633 and 7387 // _sh * _sh == 7387
  and is_prime(_sh) and _ed % (p_ - 1) == 1 == _ed % (q_r - 1) and len(_grid_labels(5, 11)) == 11 + 5 + 55 and len(cop(RK_N)) == RK_F and 2048 % 2 == 0,
  'the fixed numbers in the figure labels')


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
A(closed >= 1 and answered >= 1, 'only %d classes compared with the moduli before them and %d systems with an answer (expected at least 1 and 1)' % (closed, answered))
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

SUBST = re.compile(r'x = (\d+) \+ (\d+)\s*([ts])(?![A-Za-z])')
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
A(sub_seen >= 2 and sub_solved >= 2, 'only %d lines "x = A + Mt" (%d with congruences for t, %d "Take t =", %d "Modulo K this is") were found' % (sub_seen, sub_solved, take_seen, modthis_seen))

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
A(pow_seen >= 2, 'only %d classes read off a division, %d products of coprime moduli, %d powers and %d totients that are asked for were found' % (so_seen, gcdso_seen, pow_seen, phi_bare_seen))


# ───────── 6g. decrypting one prime at a time ─────────
# A unit that writes "m = A + Pt" decrypts with Theorem 6. Its givens name p, q, d and c. From them: d_p and d_q, the two
# small powers m_p and m_q, the line m = m_p + p t, the value of t (every congruence for t in the unit has that one
# solution modulo q), and the message, which is also c^d mod n computed directly.
CRT_GIVEN = re.compile(r'\$p = (\d+)\$, \$q = (\d+)\$,(?: \$n = (\d+)\$,)? \$d = (\d+)\$, \$c = (\d+)\$')
SUBST_M = re.compile(r'\$m = (\d+) \+ (\d+)t\$')
crt_dec = 0
for i, (label, text) in enumerate(UNITS):
    pl = plain(text)
    sm = SUBST_M.search(pl)
    if not sm:
        continue
    gv = CRT_GIVEN.search(pl)
    A(gv is not None, '%s: "m = A + Pt" is used, and the unit does not give p, q, d and c' % label)
    if not gv:
        continue
    crt_dec += 1
    p, q, d, c = int(gv.group(1)), int(gv.group(2)), int(gv.group(4)), int(gv.group(5))
    n = p * q
    dp, dq = d % (p - 1), d % (q - 1)
    mp, mq, m = mpow(c, dp, p), mpow(c, dq, q), mpow(c, d, n)
    t0 = ((mq - mp) * inv(p, q)) % q
    A(is_prime(p) and is_prime(q) and 2 < p < q and (not gv.group(3) or int(gv.group(3)) == n) and 0 <= c < n and any(priv(e, (p - 1) * (q - 1)) == d for e in range(2, (p - 1) * (q - 1))), '%s: p, q, d and c are a key with its private exponent and a ciphertext' % label)
    A('$d_p = %d \\bmod %d = %d$' % (d, p - 1, dp) in pl and '$d_q = %d \\bmod %d = %d$' % (d, q - 1, dq) in pl, '%s: the two small exponents are d_p = %d and d_q = %d' % (label, dp, dq))
    A('$m_p = %d$' % mp in pl and '$m_q = %d$' % mq in pl, '%s: the two remainders are m_p = %d and m_q = %d' % (label, mp, mq))
    A((int(sm.group(1)), int(sm.group(2))) == (mp, p), '%s: the substitution line is m = %d + %dt' % (label, mp, p))
    A('$m = %d + %d \\cdot %d = %s$' % (mp, p, t0, sep(m)) in pl and mp + p * t0 == m and crt((mp, p), (mq, q)) == m, '%s: the message is m = %d + %d * %d = %d' % (label, mp, p, t0, m))
    A('$m = %s$' % sep(m) in pl, '%s: the answer m = %d is stated' % (label, m))
    text2 = prep(text)
    tst = []
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text2, flags=re.S):
        ctxn = None
        for stmt in statements(mm.group(1) or mm.group(2)):
            if not re.search(r'\d', stmt):
                continue
            if '\\pmod' not in stmt:
                ctxn = ctxn or nearest_mod(text2, mm.start(), mm.end())
            r = lin_sol(stmt, ctxn)
            if r and r[0] == 't':
                tst.append(r)
    A(len(tst) >= 2 and all(n_ == q and S == {t0} for _l, n_, S in tst), '%s: every congruence for t has the one solution t = %d modulo %d' % (label, t0, q))
    ver(label).update([p, q, d, c, dp, dq, mp, mq, t0, m, n])
A(crt_dec == 2, '%d units decrypt one prime at a time (expected 2: the worked example of tab 3 and Example 8)' % crt_dec)

# (section 6e, the terms and bounds written with letters, follows section 7c in this sheet)

# ───────── 7c. statements written with letters, tested on real keys ─────────
# "$ed = 1 + k\varphi(n)$", "$m^{ed} \equiv m \pmod n$", "$d = 23$", "$\varphi(n) = 40$": a statement with letters has no
# numbers for the scanner to compare. Each one is translated to an expression and evaluated in "worlds":
#   * an RSA world is a key (p, q, e) with n, phi(n), d, k, d_p, d_q, L, d' computed from it, and one message m with its
#     ciphertext c (a and b are two more messages, j the quotient of d by p - 1);
#   * a shared-prime world is three primes p, q_1, q_2 with n_1 = p q_1 and n_2 = p q_2.
# A general statement has to hold in every world of the small test keys, for every message. A statement that holds only
# for messages coprime to n (or to p), or only for multiples of p, is listed in PROFILE with that reading. Any other
# statement names numbers, so it belongs to a key of the sheet: it has to hold for one of the keys in KEYS (for every
# message), and the statements of one unit have to fit one key, unless the unit is listed in MULTI_KEY with the number
# of keys it uses. A statement the translator cannot read is listed in NAMED with the number of times it is printed.
def _lt_brace(s):
    """^{...} -> **(...), from the inside out; ^x -> **x."""
    while True:
        mm = re.search(r'\^\{([^{}]*)\}', s)
        if not mm:
            break
        s = s[:mm.start()] + '**(' + mm.group(1) + ')' + s[mm.end():]
    return re.sub(r'\^(\d|[A-Za-z])', r'**\1', s)
LT_TOK = re.compile(r'GCD_|LCM_|E_|D_|Fr|F_|D2|DP|DQ|MP|MQ|Q1|Q2|N1|N2|\*\*|[A-Za-z]|\d+|[-+*%(),]')
LT_FUNCS = ('GCD_', 'LCM_', 'E_', 'D_', 'Fr')
LT_NAMES_RSA = {'p', 'q', 'n', 'e', 'd', 'k', 'm', 'c', 'a', 'b', 'f', 'j', 's', 'L', 'F_', 'D2', 'DP', 'DQ', 'MP', 'MQ'}
LT_NAMES_SH = {'p', 'Q1', 'Q2', 'N1', 'N2'}
def lt_expr(s):
    """A LaTeX expression with letters -> (Python source, the names it uses), or None when it holds anything else."""
    s = s.replace('{,}', '')
    s = re.sub(r'\\(?:bigl|bigr|Bigl|Bigr|left|right)(?![a-zA-Z])', '', s)
    for a_, b_ in (('\\,', ' '), ('\\;', ' '), ('\\!', ''), ('\\ ', ' '), ('\\cdot', '*'), ('\\bmod', '%')):
        s = s.replace(a_, b_)
    while True:
        mm = re.search(r'\\d?frac\{([^{}]*)\}\{([^{}]*)\}', s)
        if not mm:
            break
        s = s[:mm.start()] + ' Fr((%s), (%s)) ' % (mm.group(1), mm.group(2)) + s[mm.end():]
    s = re.sub(r'\\varphi\((?:n|pq)\)', ' F_ ', s)
    s = re.sub(r'\\gcd\(([^(),]*),([^(),]*)\)', r' GCD_((\1), (\2)) ', s)
    s = re.sub(r'GCD\[([^\[\]|]*)\|([^\[\]|]*)\]', r' GCD_((\1), (\2)) ', s)
    s = re.sub(r'LCM\[([^\[\]|]*)\|([^\[\]|]*)\]', r' LCM_((\1), (\2)) ', s)
    s = s.replace('[', '(').replace(']', ')')
    s = re.sub(r'(?<![A-Za-z_\\])E\(', ' E_(', s)
    s = re.sub(r'(?<![A-Za-z_\\])D\(', ' D_(', s)
    for a_, b_ in (("d'", ' D2 '), ('d_p', ' DP '), ('d_q', ' DQ '), ('m_p', ' MP '), ('m_q', ' MQ '), ('q_1', ' Q1 '), ('q_2', ' Q2 '), ('n_1', ' N1 '), ('n_2', ' N2 ')):
        s = s.replace(a_, b_)
    s = _lt_brace(s)
    if re.search(r'[\\{}^\'|&<>=]', s):
        return None
    toks, pos = [], 0
    for mm in LT_TOK.finditer(s):
        if s[pos:mm.start()].strip():
            return None
        toks.append(mm.group(0)); pos = mm.end()
    if s[pos:].strip() or not toks:
        return None
    out, names, prev = [], set(), None
    for t_ in toks:
        is_name = re.fullmatch(r'[A-Za-z]\w*', t_) is not None and t_ not in LT_FUNCS
        starts = is_name or t_.isdigit() or t_ == '(' or t_ in LT_FUNCS
        ends_prev = prev is not None and (prev == ')' or prev.isdigit() or (re.fullmatch(r'[A-Za-z]\w*', prev) is not None and prev not in LT_FUNCS))
        if starts and ends_prev:
            out.append('*')
        if is_name:
            names.add(t_)
        out.append(t_); prev = t_
    return ' '.join(out), names
LT_REL = re.compile(r'(\\not\\equiv|\\equiv|\\leq?(?![a-zA-Z])|\\geq?(?![a-zA-Z])|\\neq?(?![a-zA-Z])|=|<|>)')
def lt_stmt(stmt):
    """(sides, relations, modulus, names) for a statement, or None when it cannot be read."""
    s = _html.unescape(stmt)
    mm = re.search(r'\\pmod\s*(?:\{((?:[^{}]|\{[^{}]*\})+)\}|(\w))', s)
    mod, names = None, set()
    if mm:
        r_ = lt_expr(mm.group(1) or mm.group(2))
        if r_ is None:
            return None
        mod = r_[0]; names |= r_[1]
        s = s[:mm.start()] + s[mm.end():]
    parts = LT_REL.split(s)
    if len(parts) < 3:
        return None
    sides = []
    for x_ in parts[0::2]:
        r_ = lt_expr(x_)
        if r_ is None:
            return None
        sides.append(r_[0]); names |= r_[1]
    big = any(int(v) >= 3 for v in re.findall(r'\d+', re.sub(r'_\{?\w+\}?', '', s)))
    return sides, parts[1::2], mod, names, big
_LT_OPS = {'=': lambda x, y: x == y, '<': lambda x, y: x < y, '>': lambda x, y: x > y, '\\le': lambda x, y: x <= y, '\\leq': lambda x, y: x <= y, '\\ge': lambda x, y: x >= y, '\\geq': lambda x, y: x >= y,
           '\\ne': lambda x, y: x != y, '\\neq': lambda x, y: x != y}
def lt_eval(tr, w, modname=None):
    """True or False in the world w; None when the world lacks a name or a value (a key without a private exponent)."""
    sides, ops, mod, names = tr[:4]
    try:
        vals = [eval(x_, {'__builtins__': {}}, w) for x_ in sides]
        M_ = eval(mod, {'__builtins__': {}}, w) if mod else (w.get(modname) if modname else None)
    except Exception:
        return None
    for L_, op, R_ in zip(vals, ops, vals[1:]):
        if op in ('\\equiv', '\\not\\equiv'):
            if not M_:
                return None
            if ((L_ - R_) % M_ == 0) != (op == '\\equiv'):
                return False
        elif not _LT_OPS[op](L_, R_):
            return False
    return True
def rsa_world(p, q, e, m, d=None, m2=None):
    """The world of the key (p, q, e) and the message m. d is given only for the improper key p = q."""
    n = p * q
    f = (p - 1) * (q - 1) if p != q else p * p - p
    if d is None:
        d = priv(e, f)
    L_ = lcm(p - 1, q - 1)
    w = {'p': p, 'q': q, 'n': n, 'F_': f, 'f': f, 'e': e, 'd': d, 'm': m, 'a': m, 'b': (3 * m + 2) % n if m2 is None else m2, 'L': L_,
         'GCD_': g, 'LCM_': lcm, 'Fr': F, 'E_': lambda x_: mpow(x_, e, n)}
    if d is not None:
        c = mpow(m, e, n)
        w.update({'k': (e * d - 1) // f, 'c': c, 'D2': priv(e, L_), 'DP': d % (p - 1), 'DQ': d % (q - 1), 'j': d // (p - 1), 'D_': lambda x_: mpow(x_, d, n)})
        w.update({'MP': mpow(c, w['DP'], p), 'MQ': mpow(c, w['DQ'], q), 's': mpow(m, d, n)})
    return w
def sh_world(p, q1, q2):
    return {'p': p, 'Q1': q1, 'Q2': q2, 'N1': p * q1, 'N2': p * q2, 'GCD_': g, 'LCM_': lcm, 'Fr': F}
def msgs(p, q, full):
    n = p * q
    if full or n <= 100:
        return list(range(n))
    return sorted({0, 1, 2, 3, p, q, 2 * p, 3 * q, p * (q - 1), n - 1, n - 2, n // 2, n // 3} & set(range(n)))
GEN_KEYS = [(3, 11, 3), (5, 11, 7), (11, 5, 3), (5, 7, 5), (7, 11, 13), (3, 5, 3), (7, 3, 5), (13, 5, 11)]
GEN_RSA = [rsa_world(p, q, e, m) for p, q, e in GEN_KEYS for m in msgs(p, q, True)]
GEN_SH = [sh_world(p, a_, b_) for p, a_, b_ in ((3, 5, 7), (7, 3, 5), (5, 11, 3), (11, 13, 2), (2, 3, 5), (13, 7, 11))]
A(all(priv(e, (p - 1) * (q - 1)) is not None for p, q, e in GEN_KEYS), 'the test keys of section 7c are proper keys')
# the keys of the sheet: (p, q, e), and each is also tried with p and q swapped. A key whose e is not allowed has no d.
KEYS = [(5, 11, 7), (43, 47, 17), (3, 11, 3), (13, 17, 11), (7, 11, 17), (53, 59, 3), (41, 89, 3), (61, 67, 17), (7, 13, 5), (3, 11, 7), (5, 13, 5), (11, 13, 7), (11, 17, 3),
        (5, 11, 23), (5, 11, 3), (7, 11, 11), (7, 11, 13),
        (5, 11, 5), (7, 11, 9), (7, 11, 25), (5, 11, 8)]                 # the last four: exponents that are tested and rejected
KEY_WORLDS = {}
for p, q, e in KEYS:
    for pp, qq in ((p, q), (q, p)):
        KEY_WORLDS[(pp, qq, e)] = [rsa_world(pp, qq, e, m) for m in msgs(pp, qq, False)]
KEY_WORLDS[(3, 3, 5)] = [rsa_world(3, 3, 5, m, d=5) for m in range(9)]     # the improper key of the drop-down "What goes wrong when p = q"
SHARED = [(89, 97, 83), (61, 67, 71), (17, 19, 13)]
SH_WORLDS = {('shared',) + t_: [sh_world(*t_)] for t_ in SHARED}
def profile(tr):
    """How a statement behaves on the test keys: 'all' (every message), 'units' (every message coprime to n, and not all
    others), 'not p' (every message that p does not divide, and not all others), 'p' (every multiple of p, and not all
    others), or None. A congruence without a modulus is read modulo n, p, q or phi(n), whichever makes it hold."""
    names = tr[3]
    if names <= LT_NAMES_SH and not names <= {'p'}:
        r_ = [lt_eval(tr, w) for w in GEN_SH]
        return ('all', None) if all(v is True for v in r_) else (None, None)
    if not names <= LT_NAMES_RSA:
        return ('unreadable', None)
    cong = any(op in ('\\equiv', '\\not\\equiv') for op in tr[1]) and tr[2] is None
    for modname in (('n', 'p', 'q', 'F_', 'L') if cong else (None,)):
        r_ = [(w, lt_eval(tr, w, modname)) for w in GEN_RSA]
        if any(v is None for _w, v in r_):
            continue
        if all(v for _w, v in r_):
            return 'all', modname
        if tr[4]:
            continue                                    # a statement that names a number of 3 or more is general, or it belongs to a key
        for name, test in (('not p', lambda w: w['m'] % w['p'] != 0), ('units', lambda w: g(w['m'], w['n']) == 1), ('p', lambda w: w['m'] % w['p'] == 0)):
            if all(v for w, v in r_ if test(w)) and not all(v for w, v in r_ if not test(w)):
                return name, modname
    return None, None
def keys_for(tr, units_only=False):
    """The keys of the sheet for which the statement holds with every message (every unit when units_only)."""
    names = tr[3]
    out = set()
    if names <= LT_NAMES_SH and not names <= {'p'}:
        return {k_ for k_, W in SH_WORLDS.items() if all(lt_eval(tr, w) is True for w in W)}
    cong = any(op in ('\\equiv', '\\not\\equiv') for op in tr[1]) and tr[2] is None
    for k_, W in KEY_WORLDS.items():
        if 'm' not in names and 'c' not in names and 'a' not in names and 'b' not in names and 'MP' not in names and 'MQ' not in names:
            W = W[:1]
        elif units_only:
            W = [w for w in W if g(w['m'], w['n']) == 1]
        for modname in (('n', 'p', 'q', 'F_', 'L') if cong else (None,)):
            if all(lt_eval(tr, w, modname) is True for w in W):
                out.add(k_); break
    return out
# statements that hold under the condition their sentence names: (reading, times printed)
PROFILE = {
    'GCD[m|n] = 1': ('units', 12), 'GCD[a|n] = 1': ('units', 2),                                                  # the hypothesis of Theorem 2 and of Euler's theorem
    'm^{\\varphi(n)} \\equiv 1': ('units', 2), 'm^{\\varphi(n)} \\equiv 1 \\pmod n': ('units', 3), 'a^{\\varphi(n)} \\equiv 1 \\pmod n': ('units', 1),
    '\\bigl(m^{\\varphi(n)}\\bigr)^k \\equiv 1^k = 1': ('units', 1), '\\bigl(m^{\\varphi(n)}\\bigr)^k \\equiv 1^k = 1 \\pmod n': ('units', 1),
    'm^{p - 1} \\equiv 1': ('not p', 3), 'm^{p - 1} \\equiv 1 \\pmod p': ('not p', 2), 'a^{p - 1} \\equiv 1 \\pmod p': ('not p', 1), 'c^{p - 1} \\equiv 1 \\pmod p': ('not p', 1),      # Fermat's little theorem: case 1
    'm \\equiv 0 \\pmod p': ('p', 2), 'm^{1 + k(p - 1)} \\equiv 0 \\equiv m \\pmod p': ('p', 2),                                                        # case 2: p divides m
}
# statements that hold for no key of the sheet, each for the reason given: times printed
OTHER = {
    'e = 65537 = 2^{16} + 1': 2,                 # the exponent of real keys; no key of the sheet uses it
    'ed = 1': 1,                                 # "this does not mean ed = 1"
    'ed \\equiv 0 \\pmod{p - 1}': 1,             # a supposition that the proof of Theorem 6 refutes
    'p q_1 = p q_2': 2, 'q_1 = q_2': 2,          # a supposition that the proof of Theorem 7 refutes
    '\\varphi(n) = n - 1': 1,                    # true for a prime n only: a distractor that the explanation corrects
    'm = n - 1': 1,                              # a choice of message
    'm^e < n': 1,                                # the condition of the small-message attack
    'm^e \\equiv m \\pmod n': 1, 'm^e \\equiv m \\pmod{pq}': 1,       # the condition that defines an unchanged message
}
# statements that are counted and not evaluated: other letters (x, y, g, an indexed family, another cipher), or a
# letter with a local meaning in its unit
NAMED = {
    'd = x \\bmod f': 2, 'd \\equiv x': 2, 'd \\equiv y': 1, 'ex \\equiv 1 \\pmod f': 2, 'ed \\equiv ex \\equiv 1 \\pmod f': 1,           # the proof of Theorem 1: x is any inverse of e
    'e \\cdot y \\equiv 1 \\pmod{\\varphi(n)}': 1, '\\varphi(n) \\cdot x + e \\cdot y = 1': 3, '\\varphi(n) \\cdot x_k + e \\cdot y_k = r_k': 1, 'a \\cdot x_k + b \\cdot y_k = r_k': 1, 'a = e': 1,   # the extended table
    'g = GCD[e|f]': 1, 'g = GCD[e|f] > 1': 1, 'g > 1': 1,                                                                              # part (B) of Theorem 1
    'd = d\'': 2, 'd \\equiv d\' \\pmod f': 2,                                                                                         # uniqueness in Theorem 1: d' is a second solution there
    'b = 2048': 1,                                                                                                                     # b counts binary digits in tab 4 (tied in section 10b)
    'k = 40': 1, 'k = 1': 1,                                                                                                           # the k of Theorem 3 (tied in section 10b)
    'm = 11 + 43t': 1, 'm = 2 + 7t': 1, 'x = 25 + 55t': 1, 'x = 2390 + 2805s': 1,                                                      # substitution lines: sections 6d and 6g
    'E(m_1) = E(m_2)': 3, 'm_1 = m_2': 2, 'm_1 = D(E(m_1)) = D(E(m_2)) = m_2': 1,                                                      # Theorem 5
    '0 \\le m < n_i': 2, 'N = n_1 n_2 \\cdots n_e': 1, 'm^e < n_1 n_2 \\cdots n_e = N': 1, 'm^e \\equiv c_i \\pmod{n_i}': 1, 'c_i = m^e \\bmod n_i': 1, 'x \\equiv c_i \\pmod{n_i}': 2,
    'x = m^3': 1, 'x = m^e': 2,                                                                                                        # Theorem 9
    '\\equiv E(ab) \\pmod n': 1, '\\equiv m \\cdot 1^k = m \\pmod p': 1,                                                               # the second line of a displayed chain
    'E(x) = 7x + 3 \\bmod 26': 1,                                                                                                      # Sheet 5's affine cipher
    '\\varphi(p^2) = p^2 - p': 1,                                                                                                      # Sheet 6, Theorem 3
}
# a statement that names numbers and holds for the units of its key only: times printed
KEYED_UNITS = {
    'a^{160} \\equiv 1 \\pmod{55}': 1,
}
# units that use more than one key: the number of keys
MULTI_KEY = {
    'tabs_a.html [Build a key from two primes and an exponent': 2,                # the caption names two exponents to try
    'tabs_a.html [Messages are numbers': 2,                                       # the two keys of the tab
    'tabs_a.html [Which exponents can be chosen?': 2,                             # e = 7 with d = 23, and e = 23 with d = 7
    'tabs_a.html [Why the private exponent exists': 2,                            # e = 7, and the rejected e = 5
    'tabs_a.html [Worked example: the second key, with the message': 2,           # the second key, compared with the running key
    'tabs_b.html [&#9654; Show solution Given $\\varphi(n) = 6 \\cdot 10 = 60': 4,  # Example 3 tests four exponents
    'tabs_b.html [&#9654; Show solution Given $n_1 = 4087$': 2,                   # the shared prime, then the key of the first modulus
    'tabs_b.html [&#9654; Why nine messages': 2,                                  # the running key and the key n = 33
    'tabs_b.html [Every message under one key': 2,                                # the running key and the improper key p = q = 3
    'tabs_b.html [Proof of Theorem 5': 2,                                         # the key n = 33 in the table, and the rejected e = 5 for n = 55
}
MSG_TERM = re.compile(r'(?:[mcxysa]|m_[pq]|m\^3) (?:=|\\equiv) (.+)')
def msg_value(stmt):
    """A message, ciphertext or coefficient with a value or a numeric chain after it ("$c = 46$", "$m = 2 + 7 \\cdot 4 = 30$",
    "$c \\equiv 41 \\equiv -2$"): the scanner checks the arithmetic, and sections 6g, 10 and 10c tie the value to its key."""
    mm = MSG_TERM.fullmatch(stmt)
    return mm is not None and not letters(mm.group(1))
lt_seen, lt_general, lt_keyed, lt_units = {}, 0, 0, {}
LT_KIND = {}
def lt_kind(stmt):
    if stmt not in LT_KIND:
        tr = lt_stmt(stmt)
        if tr is None:
            LT_KIND[stmt] = ('unreadable', None, None)
        else:
            pr, _mod = profile(tr)
            LT_KIND[stmt] = (pr, tr, keys_for(tr, stmt in KEYED_UNITS) if pr is None else None)
    return LT_KIND[stmt]
for label, text in UNITS:
    text2 = prep(nosvg(text))
    need = []
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text2, flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            stmt = ' '.join(stmt.split())
            if not letters(stmt) or not LT_REL.search(_html.unescape(stmt)) or xcong(stmt) or lin_sol(stmt, 7) or msg_value(stmt) or re.search(r'E\(\d+\)', stmt):
                continue
            lt_seen[stmt] = lt_seen.get(stmt, 0) + 1
            if stmt in NAMED:
                continue
            pr, tr, ks = lt_kind(stmt)
            if pr == 'all':
                lt_general += 1
            elif pr is None and ks:
                lt_keyed += 1
                need.append((stmt, ks))
    if need:
        cand = sorted(set().union(*[ks for _s, ks in need]), key=str)
        size = next((r_ for r_ in range(1, 6) if any(all(ks & set(combo) for _s, ks in need) for combo in itertools.combinations(cand, r_))), 99)
        lt_units[label] = (size, need)
for stmt, k_ in sorted(lt_seen.items()):
    if stmt in NAMED:
        A(NAMED[stmt] == k_, '$%s$ is printed %d time(s); NAMED expects %d' % (stmt, k_, NAMED[stmt]))
        continue
    pr, tr, ks = lt_kind(stmt)
    if pr == 'all':
        continue
    if pr == 'unreadable':
        A(False, 'section 7c cannot read $%s$ (printed %d time(s)), and NAMED does not list it' % (stmt, k_))
    elif pr in ('units', 'not p', 'p'):
        A(PROFILE.get(stmt) == (pr, k_), '$%s$ holds only for %s (printed %d time(s)); PROFILE does not list it so' % (stmt, {'units': 'messages coprime to n', 'not p': 'messages that p does not divide', 'p': 'multiples of p'}[pr], k_))
    elif not ks:
        A(stmt in KEYED_UNITS or OTHER.get(stmt) == k_, '$%s$ (printed %d time(s)) holds for no key of the sheet, and OTHER does not list it with that count' % (stmt, k_))
for name, table in (('PROFILE', PROFILE), ('OTHER', OTHER), ('NAMED', NAMED), ('KEYED_UNITS', KEYED_UNITS)):
    for stmt in table:
        A(stmt in lt_seen, 'the table %s of section 7c lists $%s$, which the sheet no longer prints' % (name, stmt))
for stmt, times_ in KEYED_UNITS.items():
    pr, tr, ks = lt_kind(stmt)
    A(lt_seen.get(stmt) == times_ and pr is None and bool(ks) and not keys_for(tr), '$%s$ is listed as holding for the units of one key only (%d time(s))' % (stmt, times_))
multi_used = set()
for label, (size, need) in sorted(lt_units.items()):
    want = [v for k_, v in MULTI_KEY.items() if label.startswith(k_)]
    multi_used.update(k_ for k_ in MULTI_KEY if label.startswith(k_))
    A(size == (want[0] if want else 1), '%s: its statements need %s key(s) of the sheet (%d expected): %s' % (label, size if size < 99 else 'more than 5', want[0] if want else 1,
                                                                                                          '; '.join('$%s$' % s_ for s_, _k in need[:8])))
A(multi_used == set(MULTI_KEY), 'MULTI_KEY names a unit that is not on the page: %s' % sorted(set(MULTI_KEY) - multi_used))
A(lt_general >= 150 and lt_keyed >= 250, 'only %d general statements and %d statements about a key were tested (expected at least 150 and 250)' % (lt_general, lt_keyed))
# the test tells the statements from their wrong forms
def _pr(s_):
    return profile(lt_stmt(s_))[0]
A(_pr('ed = 1 + k\\varphi(n)') == 'all' and _pr('m^{ed} \\equiv m \\pmod n') == 'all' and _pr('m^{\\varphi(n)} \\equiv 1 \\pmod n') == 'units' and _pr('m^{p - 1} \\equiv 1 \\pmod p') == 'not p'
  and _pr('m \\equiv 0 \\pmod p') == 'p' and _pr('\\varphi(n) = (p - 1)(q - 1)') == 'all' and _pr('GCD[n_1|n_2] = p') == 'all' and _pr('m^{ed} \\equiv m') == 'all'
  and all(_pr(w_) in (None, 'p') for w_ in ('ed = 1 + k\\varphi(n) + 1', 'ed = 2 + k\\varphi(n)', 'm^{ed} \\equiv m + 1 \\pmod n', 'm^{e + d} \\equiv m \\pmod n', '\\varphi(n) = (p - 1)(q + 1)', '\\varphi(n) = pq - 1',
                                       'ed \\equiv 1 \\pmod n', 'ed \\equiv 2 \\pmod{\\varphi(n)}', 'GCD[n_1|n_2] = q_1', 'm^{1 + k(p - 2)} \\equiv m \\pmod p', 'c^d \\equiv c^{d_q} \\pmod p', 'd_p = d \\bmod (p - 2)',
                                       'E(a) \\cdot E(b) \\equiv E(a + b) \\pmod n', 'p + q = n - \\varphi(n) - 1', '(p - q)^2 = (p + q)^2 - 2n', 'm^{2 + k(p - 1)} \\equiv m \\pmod p')),
  'the test of section 7c tells the general statements from their wrong forms')
A(keys_for(lt_stmt('d = 23')) == {(5, 11, 7), (11, 5, 7)} and keys_for(lt_stmt('\\varphi(n) = 1932')) == {(43, 47, 17), (47, 43, 17)} and not keys_for(lt_stmt('d = 24')) and not keys_for(lt_stmt('n = 56'))
  and keys_for(lt_stmt('n_1 = 8633')) == {('shared', 89, 97, 83)} and keys_for(lt_stmt('ed = 7 \\cdot 23 = 161 = 1 + 4 \\cdot 40')) == {(5, 11, 7), (11, 5, 7), (5, 11, 23), (11, 5, 23)},
  'the test of section 7c finds the key that a statement with numbers belongs to')

# ───────── 6e. terms and bounds written with letters ─────────
# A term such as $p - 1$ or $2b - 2$ is no statement, and a bound such as $d \ge 1$ or $1 < e < \varphi(n)$ stays true on
# the keys of the sheet when its number is made smaller. Both are listed here as they are printed, with the number of
# times. A bound also has to hold on every test key, for every message, and to be as sharp as its reason allows: the
# improper keys in SHARP (p = 2, e = 1, a prime taken twice) reach the bound, so a bound moved by one fails there.
TERMS = {
    'p - 1': 11, 'q - 1': 8, 'n - 1': 36, 'N - 1': 4, 'f - 1': 4, '\\varphi(n) - 1': 5, 'ed - 1': 7, 'pq - 1': 1, 'mn - 1': 1, 'p + q - 1': 1, 'e^2 - 1': 2,    # one less than a named number
    '(p - 1)(q - 1)': 2, '(p - 1)^2': 1, '1 + k(p - 1)': 3, 'm^{1 + k(p - 1)}': 1, 'm^{p - 1}': 1, 'd \\bmod (p - 1)': 3, 'd \\bmod (q - 1)': 2,
    '2b - 2': 3, '2m': 1, 'n^2': 3, 'p^2': 1, 'm^3': 1,
    'a^5': 1, 'a^{160}': 1, 'c^{23} \\bmod 55': 1, 'GCD[m|55]': 1, 'E(12)': 1, 'E(8)': 1, 'E(2) \\cdot c \\bmod n': 1,
    '40 x_k + 7 y_k': 1, '1932 x_k + 17 y_k': 1, '60 x_k + 17 y_k': 1,                                                                                    # the headings of the extended tables (rebuilt in section 4)
}
BOUNDS = {
    '0 \\le m < n': 2, '0 \\le m < n_i': 2, '0 \\le d < f': 2, '1 \\le d < f': 2, '1 \\le d < \\varphi(n)': 5, '1 < e < \\varphi(n)': 3, '1 \\le d < 40': 1,
    'd \\ge 1': 4, 'd \\ne 0': 2, 'd_p \\ge 1': 1, 'e \\ge 1': 2, 'e \\ge 2': 2, 'ed - 1 \\ge 0': 1, 'f \\ge 2': 3, 'f = (p - 1)(q - 1) \\ge 1 \\cdot 2 = 2': 1, 'p - 1 \\ge 2': 1,
    'k \\ge 0': 9, 'j \\ge 0': 1, 'm^e \\ge 0': 1, 'g > 1': 1, 'g = GCD[e|f] > 1': 1, '\\gcd(e, \\varphi(n)) > 1': 1,
}
_INEQ = re.compile(r'\\leq?(?![a-zA-Z])|\\geq?(?![a-zA-Z])|\\neq?(?![a-zA-Z])|<|>')
terms_seen, bounds_seen = {}, {}
for label, text in UNITS:
    text2 = prep(nosvg(text))
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text2, flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            stmt = ' '.join(_html.unescape(stmt).split())
            if not letters(stmt):
                continue
            bare = re.sub(r'_\{[^}]*\}|_\w', '', stmt)
            if not LT_REL.search(stmt):
                if re.search(r'\d', bare):
                    terms_seen[stmt] = terms_seen.get(stmt, 0) + 1
            elif _INEQ.search(stmt) and re.search(r'\d', bare):
                bounds_seen[stmt] = bounds_seen.get(stmt, 0) + 1
for name, seen_, table in (('TERMS', terms_seen, TERMS), ('BOUNDS', bounds_seen, BOUNDS)):
    for stmt, k_ in sorted(seen_.items()):
        A(table.get(stmt) == k_, '$%s$ is printed %d time(s); the table %s of section 6e expects %s' % (stmt, k_, name, table.get(stmt, 'nothing')))
    for stmt in table:
        A(stmt in seen_, 'the table %s of section 6e lists $%s$, which the sheet no longer prints' % (name, stmt))
# the bounds, on the test keys and on keys that reach them
SHARP = [rsa_world(2, 3, 1, m) for m in range(6)] + [rsa_world(3, 2, 1, m) for m in range(6)] + [rsa_world(2, 5, 3, m) for m in range(10)] + [rsa_world(3, 5, 1, m) for m in range(15)]
def _b(s_, worlds):
    tr = lt_stmt(s_)
    return [lt_eval(tr, w) for w in worlds]
A(all(v is True for s_ in ('0 \\le m < n', '0 \\le d < f', '1 \\le d < f', '1 \\le d < \\varphi(n)', 'd \\ge 1', 'd \\ne 0', 'e \\ge 1', 'ed - 1 \\ge 0', 'f \\ge 2', 'f = (p - 1)(q - 1) \\ge 1 \\cdot 2 = 2', 'k \\ge 0', 'j \\ge 0', 'm^e \\ge 0')
      for v in _b(s_, GEN_RSA + SHARP)), 'the bounds of section 6e hold on every test key, the improper ones included')
A(all(v is True for s_ in ('1 < e < \\varphi(n)', 'd_p \\ge 1', 'p - 1 \\ge 2', 'e \\ge 2') for v in _b(s_, GEN_RSA)), 'the bounds that need odd primes or a proper exponent hold on every proper test key')
A(all(not all(_b(s_, GEN_RSA + SHARP)) for s_ in ('1 \\le m < n', '0 \\le m < n - 1', '1 \\le d < f - 1', '2 \\le d < f', 'd \\ge 2', 'e \\ge 2', 'ed - 1 \\ge 1', 'f \\ge 3', 'k \\ge 1', 'j \\ge 1', 'm^e \\ge 1', 'd_p \\ge 1', 'p - 1 \\ge 2'))
  and not all(_b('d_p \\ge 2', GEN_RSA)) and not all(_b('p - 1 \\ge 3', GEN_RSA)) and not all(_b('1 < e < \\varphi(n) - 1', [rsa_world(3, 11, 19, 1), rsa_world(5, 11, 39, 1)])),
  'each bound of section 6e is sharp: moved by one, it fails on some key')
A(priv(19, 20) == 19 and priv(39, 40) == 39 and RK_D < 40 <= RK_F, 'the largest allowed exponent is phi(n) - 1, and the running d is below 40')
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
if os.environ.get('NT9_DUMP'):
    open(os.environ['NT9_DUMP'], 'w', encoding='utf-8').write('\n'.join('%s\t%s' % u for u in _UT))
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
A(ranges_seen >= 3, 'only %d ranges "$0$ to $K$" were found (expected at least 3)' % ranges_seen)
CD = cdata
def limits(src, wid, lo, hi):
    return 'id="%s" min="%d" max="%d"' % (wid, lo, hi) in src
def cost(E):
    """(squarings, further multiplications) of square and multiply for the exponent E."""
    b = binstr(E)
    return (len(b) - 1, b.count('1') - 1)
def rk_enc(m): return mpow(m, RK[2], RK_N)
def rk_dec(c): return mpow(c, RK_D, RK_N)
A(cost(23) == (4, 3) and cost(17) == (4, 1) and rk_enc(13) == 7 and rk_dec(7) == 13, 'self-test: costs and the running key')
# ── givens: a sentence that names parts of a key has to name one key of the sheet ──
def _sentences(u):
    out, cur, in_m = [], '', False
    for i, ch in enumerate(u):
        if ch == '$':
            in_m = not in_m
        cur += ch
        if not in_m and ((ch in '.?' and (i + 1 == len(u) or u[i + 1] == ' ')) or cur.endswith(' ||| ')):
            out.append(cur.strip()); cur = ''
    if cur.strip():
        out.append(cur.strip())
    return out
def _kattr(p, q, e):
    f = (p - 1) * (q - 1)
    return {'p': p, 'q': q, 'n': p * q, '\\varphi(n)': f, 'e': e, 'd': priv(e, f)}
SHEET_KEYS = [_kattr(pp, qq, e) for p, q, e in KEYS for pp, qq in ((p, q), (q, p))]
SHEET_KEYS.append({'p': 3, 'q': 3, 'n': 9, '\\varphi(n)': phi(9), 'e': 5, 'd': 5})          # the improper key of the drop-down "What goes wrong when p = q"
A(phi(9) == 6 and (5 * 5 - 1) % 6 == 0, 'the improper key: 5 is its own inverse modulo phi(9) = 6')
GIV = re.compile(r'^(p|q|n|e|d|\\varphi\(n\)) = (.+)$')
givens_seen = givens_strong = 0
for label, u in _UT:
    for s_ in _sentences(u):
        got = {}
        for f_ in re.findall(r'\$([^$]+)\$', s_):
            for st in f_.replace('{,}', '').split(', '):
                mm = GIV.match(st.strip())
                if not mm:
                    continue
                plain = {int(x) for x in mm.group(2).split(' = ') if x.strip().isdigit()}
                if plain:
                    got.setdefault(mm.group(1), set()).update(plain)
        if not got or any(len(v) > 1 for v in got.values()):
            continue                                     # no givens, or two keys in one sentence (tied by hand below)
        want = {k: min(v) for k, v in got.items()}
        fit = [K for K in SHEET_KEYS if all(K[k] == v for k, v in want.items())]
        givens_seen += 1
        if len(want) == 1 and not (set(want) & {'n', '\\varphi(n)'}):
            continue                                     # a lone p, q, e or d says too little to count as checked
        A(bool(fit), '%s: "%s" names parts of a key that fit no key of this sheet: %s' % (label, s_[:120], want))
        givens_strong += 1
        SUPPORT_OK.update((label, v) for v in want.values())
A(givens_strong >= 40, 'only %d sentences with the parts of a key were found (expected at least 40)' % givens_strong)
# ── "which is $10111$ in binary", after a sum of powers of 2 or a named exponent ──
bin_seen = 0
for label, u in _UT:
    for mm in re.finditer(r'\$(?:[a-z] = )?(\d+)(?: = ([\d +]+))?\$, which is \$(1[01]*)\$ in binary', u):
        v = int(mm.group(1)); bin_seen += 1
        A(binstr(v) == mm.group(3) and (mm.group(2) is None or [int(x) for x in mm.group(2).split(' + ')] == bsum(v)), '%s: "%s"' % (label, mm.group(0)))
        SUPPORT_OK.update([(label, v), (label, int(mm.group(3)))])
A(bin_seen >= 5, 'only %d binary forms were found (expected at least 5)' % bin_seen)
# ── ties for this sheet: cheat sheet ──
KEYBITS = 2048                     # the key size the sheet speaks of (reviewed: NIST guidance, checked on the web 2026-12-17)
T(r'A modulus with $2048$ binary digits has $617$ decimal digits.', KEYBITS == 2048 and len(str(2 ** 2047)) == 617 == len(str(2 ** 2048 - 1)), times=2)
T(r'That is $4$ squarings and $3$ more multiplications. Multiplying by $7$ again and again would take $22$.', cost(RK_D) == (4, 3) and rk_enc(13) == 7 and RK_D - 1 == 22)
T(r'With the running key, $13 \to 7 \to 13$ when $e$ is used first, and $13 \to 52 \to 13$ when $d$ is used first.', rk_enc(13) == 7 and rk_dec(7) == 13 and rk_dec(13) == 52 and rk_enc(52) == 13)
T(r'The owner computes $52$ with the private exponent, and anyone can check it with the public key.', rk_dec(13) == 52 and rk_enc(52) == 13)
T(r'This covers the $40$ units modulo $55$. It says nothing about the $15$ messages that share a factor with $55$.', len(cop(RK_N)) == 40 == RK_F and RK_N == 55 and RK_N - RK_F == 15)
T(r'For a modulus with $2048$ binary digits, decrypting takes at most $4094$ multiplications.', 2 * KEYBITS - 2 == 4094)
T(r'Keys in use today usually have a modulus of $2048$ binary digits or more.', KEYBITS == 2048)
# ── tab 1 ──
T(r'Try $e = 5$ and then $e = 8$ with the primes $5$ and $11$, and read what goes wrong.', RK[:2] == (5, 11) and priv(5, RK_F) is None and priv(8, RK_F) is None)
T(r'The page takes primes from $2$ to $997$.', limits(tabs_a, 'kb-p', 2, 997) and limits(tabs_a, 'kb-q', 2, 997) and limits(tabs_a, 'ed-p', 2, 997) and limits(tabs_a, 'ed-q', 2, 997) and is_prime(997), times=2)
T(r'Sheet 5 encrypted the word MOD with the rule $E(x) = 7x + 3 \bmod 26$. To decrypt, the receiver needs the numbers $7$ and $3$, and anyone else who has them can decrypt as well.',
  ''.join(chr(65 + (7 * (ord(ch) - 65) + 3) % 26) for ch in 'MOD') == 'JXY' and g(7, 26) == 1)
T(r'The primes $p$ and $q$ are different, so one of them is at least $3$.', PRIMES[:2] == [2, 3])
T(r'So $y = 341$, which already lies from $1$ to $1931$.', KB_D == 341 and KB_F - 1 == 1931)
T(r'A number with $2048$ binary digits can be halved at most $2048$ times, so the table has a few thousand lines at most.', KEYBITS == 2048 and 2000 <= 2 * KEYBITS <= 9000)
T(r'It is prime, and its binary form $10000000000000001$ has only two ones, so encrypting takes $16$ squarings and $1$ more multiplication (Sheet 7, Theorem 9).',
  is_prime(65537) and binstr(65537) == '10000000000000001' and cost(65537) == (16, 1) and 65537 == 2 ** 16 + 1)
T(r'Here is what that means for a key with a modulus of $2048$ binary digits, which needs two primes of about $1024$ binary digits each.', KEYBITS == 2048 == 2 * 1024)
T(r'For numbers with $1024$ binary digits, $\ln N$ is about $710$. So about one number in $710$ is prime, and about one odd number in $355$.',
  round(1024 * math.log(2)) == 710 and 710 == 2 * 355 and KEYBITS // 2 == 1024)
T(r'For the running key, the inverse of $7$ modulo $55$ is $8$, and it does not decrypt: $7^8 \equiv 31 \pmod{55}$, not $13$.',
  RK[2] == 7 and inv(7, RK_N) == 8 and mpow(7, 8, RK_N) == 31 and rk_dec(7) == 13 != 31)
T(r'For $n = 55$ the value is $40$, not $54$.', RK_N == 55 and RK_F == 40 and RK_N - 1 == 54)
T(r'With $\varphi(n) = 40$, the exponents $5$ and $8$ have no inverse.', RK_F == 40 and g(5, 40) > 1 and g(8, 40) > 1)
# ── tab 2 ──
T(r'With the running key, $n = 55$, one letter fits in a message. The letter N is the number $13$. With the second key, $n = 2021$, two letters fit.',
  26 <= RK_N < 26 ** 2 <= KB_N < 26 ** 3 and ord('N') - ord('A') == 13 and RK_N == 55 and KB_N == 2021)
T(r'The largest such block is ZZ, which is $25 \cdot 26 + 25 = 675$, and it is below $2021$.', 26 ** 2 - 1 == 675 < KB_N == 2021)
T(r'Letters are numbered as in Sheet 5: A is $0$, B is $1$, and so on up to Z, which is $25$.', ord('Z') - ord('A') == 25)
T(r'Cost (Sheet 7, Theorem 9): $23$ has $5$ binary digits and $4$ of them are $1$, so the work is $4$ squarings and $3$ more multiplications, $7$ in all.',
  RK_D == 23 and len(binstr(23)) == 5 and binstr(23).count('1') == 4 and cost(23) == (4, 3) and sqm_cost(23) == 7)
T(r'$m = 13$. The message $13$, the letter N, is back.', rk_dec(7) == 13 and chr(65 + 13) == 'N')
T(r'which is $101010101$ in binary, so five rows are used.', binstr(KB_D) == '101010101' and binstr(KB_D).count('1') == 5)
T(r'Decrypting took $8$ squarings and $4$ more multiplications, $12$ in all, where multiplying by $1159$ again and again would take $340$.',
  cost(KB_D) == (8, 4) and sqm_cost(KB_D) == 12 and mpow(1000, KB[2], KB_N) == 1159 and KB_D - 1 == 340)
T(r'The messages that share a factor with $55$ are the multiples of $5$ and of $11$: $55 - 40 = 15$ of the $55$ messages.',
  [m for m in range(RK_N) if g(m, RK_N) > 1] == sorted(set(range(0, 55, 5)) | set(range(0, 55, 11))) and RK_N - RK_F == 15)
T(r'Using $e$ a second time does not decrypt: $7^7 \equiv 28 \pmod{55}$, not $13$.', rk_enc(7) == 28 and rk_dec(7) == 13 != 28)
T(r'For $23$, which is $10111$ in binary, the unused row is the exponent $8$.', binstr(RK_D) == '10111' and [2 ** i for i, ch in enumerate(reversed('10111')) if ch == '0'] == [8])
T(r'With $n = 55$ the messages $13$ and $68$ have the same ciphertext.', RK_N == 55 and 68 - 13 == RK_N and pow(68, RK[2], RK_N) == pow(13, RK[2], RK_N))
# ── tab 3 ──
T(r'Then try the exponent $5$ with $n = 55$, and the case $p = q = 3$, where $n = 9$ is not a product of two different primes.',
  RK_N == 55 and priv(5, RK_F) is None and 3 * 3 == 9 and twop(9) is None)
T(r'The page takes primes from $2$ to $13$.', limits(tabs_b, 'mp-p', 2, 13) and limits(tabs_b, 'mp-q', 2, 13) and is_prime(13))
T(r'The other $15$ numbers from $0$ to $54$ are multiples of $5$ or of $11$.', RK_N - RK_F == 15 and all(m % 5 == 0 or m % 11 == 0 for m in range(RK_N) if g(m, RK_N) > 1) and RK_N - 1 == 54)
T(r'which for primes of $1024$ binary digits is about one message in $10^{308}$.', KEYBITS // 2 == 1024 and round(1023 * math.log10(2)) == 308)
T(r'Example: for $p = 5$ and $k = 40$ the exponent is $1 + 40 \cdot 4 = 161$, so $m^{161} \equiv m \pmod 5$ for every integer $m$.',
  RK[0] == 5 and 1 + 40 * (5 - 1) == 161 == RK[2] * RK_D and all(pow(m, 161, 5) == m % 5 for m in range(-20, 60)))
T(r'For $m = 15$: $15^{161} \equiv 15$ modulo $5$ and modulo $11$, so $15^{161} \equiv 15 \pmod{55}$.',
  all(pow(15, 161, n_) == 15 % n_ for n_ in (5, 11, 55)) and g(15, RK_N) > 1)
T(r'Under each message $m$ is its ciphertext $c = m^3 \bmod 33$. In the rows marked $m$, a shaded number shares a factor with $33$.', (3 * 11, priv(3, 20)) == (33, 7))
T(r'The number from $0$ to $54$ with remainders $3$ and $2$ is $13$.', crt((3, 5), (2, 11)) == 13 and (mpow(7, 3, 5), mpow(7, 3, 11)) == (3, 2) and (RK_D % 4, RK_D % 10) == (3, 3))
T(r'The two powers took $3$ and $6$ multiplications with two-digit numbers, where the full power took $12$ with four-digit numbers.',
  (KB_D % 42, KB_D % 46) == (5, 19) and sqm_cost(5) == 3 and sqm_cost(19) == 6 and sqm_cost(KB_D) == 12)
# ── tab 4 ──
T(r'As of late 2026, the largest RSA challenge numbers factored in public have $270$ decimal digits, which is about $896$ binary digits, and each took a large computing effort.',
  len(str(2 ** 896 - 1)) == 270 == len(str(2 ** 895)))
T(r'With primes chosen at random among the numbers with $1024$ binary digits, a repeat is not a realistic event.', KEYBITS // 2 == 1024)
T(r'If the message is one letter under the running key, there are $26$ candidates. Encrypting all of them takes a moment, and the candidate with the ciphertext $7$ is $13$, the letter N.',
  [m for m in range(26) if rk_enc(m) == 7] == [13] and chr(65 + 13) == 'N')
T(r'Take $n = 3127$, $e = 3$ and $m = 12$. Then $m^3 = 1728$ is smaller than $n$, so nothing is reduced and $c = 1728$. The ordinary cube root of $1728$ is $12$.',
  twop(3127) == (53, 59) and priv(3, 52 * 58) is not None and 12 ** 3 == 1728 < 3127 and mpow(12, 3, 3127) == 1728)
T(r'A modulus of $2048$ binary digits or more, so two primes of about $1024$ binary digits each.', KEYBITS == 2048 == 2 * 1024)
T(r'For $2021$ and $8633$ the GCD is $1$, and nothing is learned.', g(2021, 8633) == 1 and twop(2021) == (43, 47) and twop(8633) == (89, 97))
T(r'The exponent $65537$ is common and is not a weakness.', is_prime(65537))
# ── tab 5 ──
T(r'So $d = 35$, which lies from $1$ to $191$.', priv(11, 12 * 16) == 35 and 12 * 16 - 1 == 191)
T(r'Count: $4$ squarings and $1$ more multiplication, $5$ in all.', cost(17) == (4, 1) and sqm_cost(17) == 5)
T(r'Count: $5$ squarings and $3$ more multiplications, $8$ in all.', cost(53) == (5, 3) and sqm_cost(53) == 8 and priv(17, 60) == 53)
# ── practice ──
T(r'Each question gives two primes $p$ and $q$ from $3$ to $17$ and a public exponent $e$.', 'var QP_PRIMES = [3, 5, 7, 11, 13, 17];' in appjs and PRIMES[1:7] == [3, 5, 7, 11, 13, 17])
T(r'Letters are numbered from A, which is $0$, to Z, which is $25$.', ord('Z') - ord('A') == 25)
# ── flashcards ──
T(r'Running example: public $(55, 7)$, private $23$.', (RK_N, RK[2], RK_D) == (55, 7, 23))
T(r'For $\varphi(n) = 40$: $7$ is allowed, and $5$ and $8$ are not.', RK_F == 40 and priv(7, 40) and priv(5, 40) is None and priv(8, 40) is None)
T(r'The coefficient of $e = 7$ is $-17$. Adding the modulus $40$ brings it into the range from $1$ to $39$.', bez(40, 7) == (1, 3, -17) and -17 + 40 == RK_D and RK_F - 1 == 39)
T(r'With $n = 55$, the numbers $13$ and $68$ encrypt to the same number, and decryption returns $13$.', 68 - 13 == RK_N == 55 and pow(68, 7, 55) == rk_enc(13) and rk_dec(rk_enc(13)) == 13)
T(r'Two letters as one number, with A as $0$ and Z as $25$', ord('Z') - ord('A') == 25)
T(r'The largest block, ZZ, is $675$, so two letters fit below $n = 2021$.', 26 ** 2 - 1 == 675 < KB_N == 2021)
T(r'For $d = 23$, which is $10111$ in binary: $4$ squarings and $3$ more multiplications.', RK_D == 23 and binstr(23) == '10111' and cost(23) == (4, 3))
T(r'The full power $13^7$ is $62{,}748{,}517$.', 13 ** 7 == 62748517, also=(62748517,))
T(r'Decrypting $26$ with $d = 7$ returns $5$.', priv(3, 20) == 7 and mpow(26, 7, 33) == 5 and mpow(5, 3, 33) == 26)
T(r'Modulo $55$ there are $15$ of them, and $5^{40} \equiv 45$, not $1$.', RK_N - RK_F == 15 and mpow(5, 40, 55) == 45)
T(r'For $n = 9$ and $e = d = 5$, the message $3$ encrypts to $0$ and is lost.', 3 * 3 == 9 and (5 * 5 - 1) % phi(9) == 0 and mpow(3, 5, 9) == 0)
T(r'For $b = 2048$ that is $4094$.', KEYBITS == 2048 and 2 * KEYBITS - 2 == 4094)
T(r'For $2048$ binary digits that is about $2 \times 10^{308}$.', one_sig(F(2 ** (KEYBITS // 2))) == (2, 308))
T(r'For numbers with $2048$ binary digits the algorithm takes a few thousand lines at most.', 2000 <= 2 * KEYBITS <= 9000)
# ── quizzes ──
T(r'such as $15$ modulo $55$, where neither argument works.', g(15, RK_N) == 5 and 15 % RK_N != 0)
T(r'And a ciphertext can be smaller than its message: $13$ encrypts to $7$.', rk_enc(13) == 7 < 13)
T(r'The number $13$ is the message with the ciphertext $7$.', rk_dec(7) == 13)
T(r"Euler's theorem modulo $55$ covers only the $m$ that are coprime to $55$.", RK_N == 55)
T(r'The number $17$ is the public exponent.', KB[2] == 17)
T(r'The numbers $12$ and $16$ are $q - 1$ and $p - 1$.', (13 - 1, 17 - 1) == (12, 16) and 13 * 17 == 221)
T(r'Sheet 8 met such numbers modulo $15$: modulo a product of two different odd primes, $1$ has four square roots.',
  [x for x in range(15) if x * x % 15 == 1] == [1, 4, 11, 14] and all(len([x for x in range(p * q) if x * x % (p * q) == 1]) == 4 for p, q in itertools.combinations(PRIMES[1:12], 2)))
# ════════ checks added after the planted-error test (each one answers a planted error that got through) ════════
def pstep(src, thm, k):
    """The text of step k in the proof of Theorem thm, as written in the source."""
    i = src.find('<div class="proof-head">Proof of Theorem %d</div>' % thm); j = src.find('<p class="qed">', max(i, 0))
    if i < 0 or j < 0:
        return ''
    mm = re.search(r'<div class="step-num">%d</div><div class="step-body">(.*?)</div></div>' % k, src[i:j], re.S)
    return mm.group(1) if mm else ''
_STUDY = tabs_a + tabs_b
import collections
THM_TAB = {}
_parts = re.split(r'<div id="tab-(t\d)" class="tab-content">', _STUDY)
TAB_SRC = collections.defaultdict(str, {_parts[i_]: _parts[i_ + 1] for i_ in range(1, len(_parts), 2)})
for tab_, seg_ in TAB_SRC.items():
    for n_ in re.findall(r'fc-title">Theorem (\d+):', seg_):
        THM_TAB[int(n_)] = tab_
A(THM_TAB == {1: 't1', 2: 't2', 3: 't3', 4: 't3', 5: 't3', 6: 't3', 7: 't4', 8: 't4', 9: 't4'}, 'the tab of each theorem, read from the page: %s' % THM_TAB)
_exs = re.split(r'<h3>Example (\d+):', TAB_SRC['t5'])
EX_SRC = collections.defaultdict(str, {int(_exs[i_]): _exs[i_ + 1] for i_ in range(1, len(_exs), 2)})      # a missing example reads as empty text, and the checks below then fail without a crash
A(sorted(EX_SRC) == list(range(1, 11)), 'ten worked examples in tab 5')
# the proof builder and the checklist point at the tab that holds what they name
for p_ in C.PROOFS:
    mm = re.search(r'\(Theorem (\d+)[,.]', p_['claim'])
    A(mm and THM_TAB.get(int(mm.group(1))) == p_['ref'], 'proof builder: "%s" names %s and opens %s' % (p_['title'], mm and mm.group(0), p_['ref']))
CHECK_MARK = [('Build a key from two primes', '<h3>The recipe</h3>'), ('State Theorem 1', 'fc-title">Theorem 1:'),
              ('extended Euclidean algorithm', '<h3>Finding $d$ with the extended Euclidean algorithm</h3>'), ('Turn a short text into numbers', '<h3>Messages are numbers</h3>'),
              ('Encrypt and decrypt with square and multiply', '<h3>Encrypting with the public key</h3>'), ('Prove Theorem 2', 'fc-title">Theorem 2:'),
              ('State and prove Theorem 3', 'fc-title">Theorem 3:'), ('Prove Theorem 4', 'fc-title">Theorem 4:'), ('encryption is one-to-one', 'fc-title">Theorem 5:'),
              ('Decrypt one prime at a time', 'fc-title">Theorem 6:'), ('what an attacker knows', '<h3>What the attacker has, and what would be enough</h3>'),
              ('Find a shared prime of two moduli', '<h3>A mistake in building keys: a shared prime</h3>')]
A(len(CHECK_MARK) == len(C.CHECKLIST), 'one marker for each checklist line')
for (tab_, line_), (words_, mark_) in zip(C.CHECKLIST, CHECK_MARK):
    A(words_ in line_ and [t for t, s_ in TAB_SRC.items() if mark_ in s_] == [tab_], 'checklist: "%s" should open the tab that holds %s, and it opens %s' % (line_[:60], mark_, tab_))
# "Given n, e, m. Wanted: c = m^e mod n": the power that is wanted is the one the givens name
gw_seen = 0
for label, u in _UT:
    for mm in re.finditer(r'Given (.{0,160}?)\. Wanted: \$(?:[mc] = )?(\d+)\^\{?(\d+)\}? \\bmod (\d+)\$', u):
        giv = dict(re.findall(r'\$([a-z]) = (\d+)\$', mm.group(1))); gw_seen += 1
        A(mm.group(2) in (giv.get('m'), giv.get('c')) and mm.group(3) in (giv.get('e'), giv.get('d')) and mm.group(4) == giv.get('n'),
          '%s: "%s" wants a power that the givens do not name' % (label, mm.group(0)))
A(gw_seen == 5, 'expected 5 "Given ... Wanted: a power" lines, found %d' % gw_seen)
# "e = 9: gcd(9, 60) = 3. Not allowed."
verdicts = 0; verdict_e = []
for label, u in _UT:
    for mm in re.finditer(r'\$e = (\d+)\$: \$\\gcd\((\d+), (\d+)\) = (\d+)\$\. (Not allowed|Allowed)\.', u):
        e_, a_, f_, g_ = map(int, mm.groups()[:4]); verdicts += 1; verdict_e.append(e_)
        A(f_ == (7 - 1) * (11 - 1), '%s: "%s": the GCD is taken with phi(77) = 60' % (label, mm.group(0)))
        A(e_ == a_ and g(a_, f_) == g_ and (mm.group(5) == 'Allowed') == (g_ == 1), '%s: "%s"' % (label, mm.group(0)))
A(verdicts == 4, 'expected 4 verdicts on exponents in Example 3, found %d' % verdicts)
T(r'decide which of $9$, $11$, $13$ and $25$ can serve as the public exponent', sorted(verdict_e) == [9, 11, 13, 25])
# the key of Examples 2 to 7
EXK = (7, 11, 17); EXK_N = EXK[0] * EXK[1]; EXK_F = (EXK[0] - 1) * (EXK[1] - 1); EXK_D = priv(EXK[2], EXK_F)
A((EXK_N, EXK_F, EXK_D) == (77, 60, 53), 'the key of Examples 2 to 7')
_uses = [k for k in range(1, 11) if '$p = 7$' in EX_SRC[k] or '77' in EX_SRC[k]]
T(r'Examples 2 to 7 use one key', _uses == [2, 3, 4, 5, 6, 7])
T(r'The key is: public $(%d, %d)$, private $%d$. Examples 3 to 7 use it.' % (EXK_N, EXK[2], EXK_D), _uses[1:] == [3, 4, 5, 6, 7])
T(r'Encrypt the message $m = 30$ with the public key $(%d, %d)$.' % (EXK_N, EXK[2]), 'Given</span> $n = %d$, $e = %d$, $m = 30$.' % (EXK_N, EXK[2]) in EX_SRC[4])
T(r'The owner of the key $(%d, %d)$ receives $c = %d$. Decrypt it with $d = %d$.' % (EXK_N, EXK[2], pow(30, EXK[2], EXK_N), EXK_D), 'Given</span> $n = %d$, $d = %d$, $c = %d$.' % (EXK_N, EXK_D, pow(30, EXK[2], EXK_N)) in EX_SRC[5])
T(r'$m = 30$, the message of Example 4.', '$m = 30$' in EX_SRC[4] and pow(pow(30, EXK[2], EXK_N), EXK_D, EXK_N) == 30)
T(r'$17 = 16 + 1$, which is $10001$ in binary. Four squarings reach the exponent $16$.', cost(17)[0] == 4 and 2 ** 4 == 16)
T(r'The row with remainder $1$ reads $60 \cdot 2 + 17 \cdot (-7) = 1$. The coefficient of $17$ is $-7$.', bez(EXK_F, EXK[2]) == (1, 2, -7))
T(r'The exponent $11$ is its own inverse, so its public key would also decrypt. Of the two, only $13$ makes a usable key.', priv(11, EXK_F) == 11 and priv(13, EXK_F) == 37)
T(r'So $14^{901} \equiv 3 \cdot (3^{10})^{90} \equiv 3 \equiv 14 \pmod{11}$.', 1 + 10 * 90 == 901 == EXK[2] * EXK_D and 14 % 11 == 3 and pow(3, 10, 11) == 1)
T(r'$14 \to 42 \to 14$. The ciphertext $42$ also shares the factor $7$ with $77$.', pow(14, EXK[2], EXK_N) == 42 and pow(42, EXK_D, EXK_N) == 14 and g(42, EXK_N) == 7)
SP2 = (4087, 4331, 17)             # Example 9: two moduli with a shared prime, and their exponent
T(r'Two public keys are $(%d, %d)$ and $(%d, %d)$.' % (SP2[0], SP2[2], SP2[1], SP2[2]), g(SP2[0], SP2[1]) == 61)
T(r'$n_1 = %d$, $n_2 = %d$, and $e = %d$ for both.' % SP2, priv(SP2[2], keyf(SP2[0])) == 233)
T(r'from building a key to recovering a message that was sent to three keys', len(BC[1]) == 3 and 'one message sent to three keys' in EX_SRC[10])
# cheat sheet and tab 1
T(r'The pair $(n, e)$. Example: $(%d, %d)$.' % (RK_N, RK[2]), (RK_N, RK[2]) == (55, 7))
_x = (KEYBITS // 2) * math.log10(2)
T(r'Trial division would have up to about $2 \times 10^{308}$ candidates to try.', int(_x) == 308 and round(10 ** (_x - 308)) == 2)
T(r"But $d - d'$ lies strictly between $-f$ and $f$, and the only multiple of $f$ in that range is $0$.",
  all(-f_ < a_ - b_ < f_ for f_ in range(2, 30) for a_ in range(1, f_) for b_ in range(1, f_)) and all([x_ for x_ in range(-f_ + 1, f_) if x_ % f_ == 0] == [0] for f_ in range(2, 30))
  and any(not (0 < a_ - b_) for a_ in range(1, 5) for b_ in range(1, 5)))
T(r'Step 2 takes the remainder: $d = -17 \bmod 40 = 23$.', 'the remainder of $x$' in pstep(tabs_a, 1, 2) and -17 % 40 == 23)
T(r'The row with remainder $1$ reads $40 \cdot 3 + 7 \cdot (-17) = 1$. So $y = -17$.', bez(RK_F, RK[2]) == (1, 3, -17))
T(r'This sheet calls this key the second key: public $(%d, %d)$, private $%d$.' % (KB_N, KB[2], KB_D), (KB_N, KB[2], KB_D) == (2021, 17, 341))
T(r'A gold number in a row marked $d$ is an exponent that is its own inverse, such as $9$: $9 \cdot 9 = 81 = 2 \cdot 40 + 1$.', priv(9, RK_F) == 9)
# tab 2
T(r'Read them as a two-digit number in base $26$: HI is $7 \cdot 26 + 8 = 190$.', (ord('H') - 65, ord('I') - 65) == (7, 8) and 7 * 26 + 8 == 190)
T(r'Read them in base $26$: HI is $7 \cdot 26 + 8 = 190$.', (ord('H') - 65, ord('I') - 65) == (7, 8))
T(r'$7 = 4 + 2 + 1$, so all three rows are used: $13^7 = 13^4 \cdot 13^2 \cdot 13^1$.', bsum(7) == [4, 2, 1] and len(binstr(7)) == 3 == binstr(7).count('1'))
T(r'$23 = 16 + 4 + 2 + 1$, which is $10111$ in binary. The row for the exponent $8$ is not used.', [2 ** i_ for i_, ch in enumerate(reversed(binstr(RK_D))) if ch == '0'] == [8])
T(r'$17 = 16 + 1$, so two rows are used.', bsum(17) == [16, 1] and binstr(17).count('1') == 2)
T(r'and step 2 becomes $(m^e)^d \equiv m \cdot 1 = m \pmod n$.', r'm \cdot \bigl(m^{\varphi(n)}\bigr)^k' in pstep(tabs_a, 2, 2))
T(r'For them step 3 fails.', "Euler's theorem." in pstep(tabs_a, 2, 3) and pow(5, RK_F, RK_N) != 1)
T(r'Encrypt: $5^3 = 125 = 3 \cdot 33 + 26$, so $c = 26$.', pow(5, 3, 33) == 26)
T(r'With the public key $(33, 3)$, encrypt $m = 5$. Then decrypt the result with $d = 7$.', priv(3, keyf(33)) == 7 and pow(26, 7, 33) == 5)
T(r'$2^7 = 128 = 2 \cdot 55 + 18$, so $c = 18$.', rk_enc(2) == 18)
# tab 3
T(r'The running key has $n = 55$, $e = 7$, $d = 23$ and $ed = 161 = 1 + 4 \cdot 40$.', RK[2] * RK_D == 161 and RK_F == 40 and (161 - 1) // RK_F == 4)
T(r'The exponent $1 + k(p - 1)$ is at least $1$, so the power $m^{1 + k(p - 1)}$ is a multiple of $m$, and so a multiple of $p$.',
  min(1 + k_ * (p_ - 1) for k_ in range(0, 9) for p_ in PRIMES[:9]) == 1)
T(r'Take $m = 15$ and the exponent $161$. Modulo $5$ this is case 2: $15^{161} \equiv 0 \equiv 15 \pmod 5$. Modulo $11$ it is case 1 with $161 = 1 + 16 \cdot 10$',
  15 % 5 == 0 and 15 % 11 != 0 and r'Case 2: $p \mid m$.' in pstep(tabs_b, 3, 2) and r'Case 1: $p \nmid m$.' in pstep(tabs_b, 3, 1))
T(r'$c = m^e \bmod n$: the ciphertext, used in step 5.', r'$c = m^e \bmod n$' in pstep(tabs_b, 4, 5) and not any(r'c = m^e' in pstep(tabs_b, 4, k_) for k_ in range(5)))
T(r'Step 2 groups it as $1 + 40 \cdot 4$ and step 3 as $1 + 16 \cdot 10$.',
  'Modulo $p$.' in pstep(tabs_b, 4, 2) and 'Modulo $q$.' in pstep(tabs_b, 4, 3) and (RK[0] - 1, RK[1] - 1) == (4, 10) and 1 + 40 * 4 == 161 == 1 + 16 * 10)
T(r'In the proof, steps 2 and 3 would both work modulo $3$. Step 4 would then have to pass from', 'Combine.' in pstep(tabs_b, 4, 4) and 'Sheet 8, Theorem 1' in pstep(tabs_b, 4, 4))
T(r'Steps 2 and 3 used only that $ed - 1$ is a multiple of $p - 1$ and a multiple of $q - 1$.', 'Theorem 3 gives' in pstep(tabs_b, 4, 2) and 'Theorem 3 for the prime $q$' in pstep(tabs_b, 4, 3))
T(r'If $E(m) = c$ as well, then $E(m) = E(D(c))$, and part (A) gives $m = D(c)$.', '<strong>(A)</strong> If $E(m_1) = E(m_2)$, then $m_1 = m_2$.' in tabs_b)
T(r'Then $1^5$, $16^5$, $26^5$, $31^5$ and $36^5$ are all congruent to $1$ modulo $55$: for example $16^5 \equiv 1$ and $36^5 \equiv 1$.', [m_ for m_ in range(RK_N) if pow(m_, 5, RK_N) == 1] == [1, 16, 26, 31, 36])
T(r'The $55$ messages have only $15$ different ciphertexts, so no rule can decrypt them.', len({pow(m_, 5, RK_N) for m_ in range(RK_N)}) == 15)
T(r'For $n = 55$ the pair $(0, 1)$ is the message $45$, and the pair $(4, 1)$ is $34$.', (45 % 5, 45 % 11) == (0, 1) and (34 % 5, 34 % 11) == (4, 1) and {45, 34} <= set(fixedm(RK_N, RK[2])))
# tab 4
_rows = [tabs_b.find(x_) for x_ in ('<tr><td>$p$ or $q$</td><td>the whole key</td>', '<tr><td>$\\varphi(n)$</td><td>$p$ and $q$</td>', '<tr><td>$d$</td><td>$p$ and $q$</td>', '<tr><td>$m$ directly from $c$</td>')]
T(r'So the first three rows are one problem: whoever has one of $p$, $\varphi(n)$ or $d$ can compute the others.', -1 < _rows[0] < _rows[1] < _rows[2] < _rows[3])
T(r'That is clear from step 1.', 'The two lists.' in pstep(tabs_b, 7, 1))
_tri = [(a_, b_, c_) for a_ in PRIMES[:7] for b_ in PRIMES[:7] for c_ in PRIMES[:7] if len({a_, b_, c_}) == 3]
T(r'The common divisors of $n_1$ and $n_2$ are $1$ and $p$. The greatest is $p$.', all(sorted(set(divs(a_ * b_)) & set(divs(a_ * c_))) == [1, a_] for a_, b_, c_ in _tri))
T(r'Write out the four divisors of each modulus and see which are on both lists.', all(len(divs(a_ * b_)) == 4 for a_, b_, c_ in _tri))
T(r"Four lines of Euclid's algorithm factor both moduli", len(elines(8633, 7387)) == 4)
T(r"The GCD is $89$, so $8633 = 89 \cdot 97$ and $7387 = 89 \cdot 83$. Four lines of Euclid's algorithm break both keys.", len(elines(8633, 7387)) == 4 and g(8633, 7387) == 89)
T(r'Answer: they share the prime $17$, with $323 = 17 \cdot 19$ and $221 = 13 \cdot 17$ (Theorem 7).', g(323, 221) == 17 and is_prime(17))
_el = [elines(a_, b_) for a_ in range(2, 120) for b_ in range(1, a_)]
T(r'The remainder at least halves every two lines.', all(L_[i_ + 2][3] * 2 <= L_[i_][3] for L_ in _el for i_ in range(len(L_) - 2)) and any(L_[i_ + 1][3] * 2 > L_[i_][3] for L_ in _el for i_ in range(len(L_) - 1)))
# ════════ checks added after the number sweep (each one answers a changed number that got through) ════════
# ranges whose end is written with a letter: "from $0$ to $n - 1$", "from $1$ to $\varphi(n) - 1$"
LRANGE = {'n - 1': 0, 'N - 1': 0, 'pq - 1': 0, 'mn - 1': 0, '\\varphi(n) - 1': 1, 'f - 1': 1, '\\varphi(n)': 1}
lr_seen = 0
for label, u in _UT:
    for mm in re.finditer(r'\$(-?\d+)\$ to \$([^$\d][^$]*)\$', u):
        lr_seen += 1
        A(mm.group(2) in LRANGE and int(mm.group(1)) == LRANGE[mm.group(2)], '%s: "%s": a range that ends at %s starts at %s' % (label, mm.group(0), mm.group(2), LRANGE.get(mm.group(2))))
A(lr_seen >= 40, 'only %d ranges with a letter at the end were found (expected at least 40)' % lr_seen)
# a pair such as $(55, 7)$ is the public key of a key of this sheet
PUB_KEYS = [RK, KB, (3, 11, 3), EXK, (13, 17, 11), (61, 67, 17), (61, 71, 17)]      # (p, q, e): the keys whose public key is written as a pair
A(all(priv(e_, (p_ - 1) * (q_ - 1)) is not None for p_, q_, e_ in PUB_KEYS) and (61 * 67, 61 * 71) == SP2[:2] and SP2[2] == 17, 'the keys that are written as pairs are proper keys')
PUB = {(p_ * q_, e_) for p_, q_, e_ in PUB_KEYS}
pk_seen = 0
for label, u in _UT:
    for mm in re.finditer(r'\$(?:\(n, e\) = )?\((\d+), (\d+)\)\$', u):
        a_, b_ = int(mm.group(1)), int(mm.group(2))
        if a_ < 20:
            continue                                     # a pair of remainders, tied where it stands
        pk_seen += 1
        A((a_, b_) in PUB, '%s: "%s" is not the public key of a key of this sheet' % (label, mm.group(0)))
A(pk_seen >= 18, 'only %d public keys written as pairs were found (expected at least 18)' % pk_seen)
# "$13 \to 7 \to 13$": a message, what one exponent of a key makes of it, and the message again
ch_seen = 0
for label, u in _UT:
    for mm in re.finditer(r'\$(\d+) \\to (\d+) \\to (\d+)\$', u):
        a_, b_, c_ = map(int, mm.groups()); ch_seen += 1
        fits = [k_ for k_ in (RK, KB, EXK) for x_ in (k_[2], priv(k_[2], (k_[0] - 1) * (k_[1] - 1))) if a_ < k_[0] * k_[1] and pow(a_, x_, k_[0] * k_[1]) == b_]
        A(a_ == c_ and bool(fits), '%s: "%s" is not a round trip under the running key, the second key or the key of the examples' % (label, mm.group(0)))
A(ch_seen == 4, 'expected 4 round trips written with arrows, found %d' % ch_seen)

# ════════ second batch after the number sweep ════════
_OP = [p_ for p_ in PRIMES if 2 < p_ < 24]
_PQ = [(p_, q_) for p_ in _OP for q_ in _OP if p_ < q_]
_PK = [(p_, q_, e_, priv(e_, (p_ - 1) * (q_ - 1))) for p_, q_ in _PQ[:12] for e_ in range(3, 30) if g(e_, (p_ - 1) * (q_ - 1)) == 1]
A(len(_PK) > 60 and all(d_ is not None for p_, q_, e_, d_ in _PK), 'the test keys of the second batch')
# "Worked example: decrypt $c = 7$ with $d = 23$ Given $n = 55$, $d = 23$, $c = 7$.": what the heading names, the givens repeat
we_seen = 0
for label, u in _UT:
    for mm in re.finditer(r'Worked example: (.{0,120}?) Given (.{0,160})', u):
        for am in re.finditer(r'(\\varphi\(n\)|[a-z]) = (\d+)', mm.group(1)):
            we_seen += 1
            A(re.search(re.escape(am.group(0)) + r'(?!\d)', mm.group(2)), '%s: the heading names %s, the givens do not' % (label, am.group(0)))
A(we_seen == 9, 'expected 9 values named in the headings of worked examples, found %d' % we_seen)
# "Modulo $43$: $1159 = 26 \cdot 43 + 41$, so $c \equiv 41 \equiv -2$."
mc_seen = 0
for label, u in _UT:
    for mm in re.finditer(r'Modulo \$(\d+)\$: \$(\d+) = (\d+) \\cdot (\d+) \+ (\d+)\$, so \$c \\equiv (-?\d+)(?: \\equiv (-?\d+))?\$', u):
        N_, a_, q_, b_, r_, c1 = map(int, mm.groups()[:6]); mc_seen += 1
        A(b_ == N_ and a_ == q_ * b_ + r_ and 0 <= r_ < N_ and c1 == r_ and (mm.group(7) is None or (int(mm.group(7)) - r_) % N_ == 0), '%s: "%s"' % (label, mm.group(0)))
A(mc_seen == 4, 'expected 4 lines "Modulo N: ... so c is congruent to r", found %d' % mc_seen)
# numbered points in bold: 1., 2., 3., 4. in order
_pts = [int(v) for v in re.findall(r'<p[^>]*><strong>(\d+)\. ', tabs_a + tabs_b)]
A(_pts == [1, 2, 3, 4], 'the numbered points of "Mistakes in using a key" run 1, 2, 3, 4 (found %s)' % _pts)
_cq = [int(v) for v in re.findall(r'<h3>Consequence (\d+):', tabs_b)]
A(_cq == [1, 2], 'the consequences in tab 3 are numbered 1, 2 (found %s)' % _cq)
T(r'Two consequences follow.', _cq == [1, 2])
_at = [int(v) for v in re.findall(r'<strong>Attack (\d+): ', tabs_b)]
A(_at == [1, 2], 'the attacks of the widget are numbered 1, 2 (found %s)' % _at)
T(r'Attack 1: factor $n$ by trial division.', tabs_b.find('Attack 1: factor') < tabs_b.find('Attack 2: take'))
T(r'Attack 2: take the GCD of two moduli.', 'Two attacks on small keys' in tabs_b)
T(r"Attack 1 divides $n$ by $2$, then by $3, 5, 7, \ldots$ and counts the divisions until one leaves the remainder $0$. Attack 2 runs Euclid's algorithm and counts its lines.", True)
# general statements with a constant in them
T(r'If $p \mid m$, both sides are congruent to $0$.', all(pow(m_, 1 + k_ * (p_ - 1), p_) == 0 == m_ % p_ for p_ in _OP for m_ in (0, p_, 2 * p_, 5 * p_) for k_ in (1, 2, 3)), times=3)
T(r'And $d \ne 0$, because $e \cdot 0 = 0$ and $0 \not\equiv 1 \pmod f$ when $f \ge 2$.', all((0 - 1) % f_ != 0 for f_ in range(2, 400)) and (0 - 1) % 1 == 0)
T(r'An even $e$ shares the factor $2$ with $\varphi(n)$, and part (B) rules it out.', all(g(e_, (p_ - 1) * (q_ - 1)) % 2 == 0 for p_, q_ in _PQ for e_ in range(2, 30, 2)))
T(r'is even, so an even $e$ shares the factor $2$ with it. Then no inverse exists.', all(priv(e_, (p_ - 1) * (q_ - 1)) is None for p_, q_ in _PQ[:8] for e_ in range(2, 20, 2)))
T(r'Multiply $e$ by $d$ and divide by $\varphi(n)$. The remainder must be $1$.', all((e_ * d_) % ((p_ - 1) * (q_ - 1)) == 1 for p_, q_, e_, d_ in _PK))
T(r'Write the exponent $ed$ as $1$ plus a multiple of $\varphi(n)$.', all((e_ * d_ - 1) % phi(p_ * q_) == 0 for p_, q_, e_, d_ in _PK[:40]))
T(r"Euler's theorem turns the multiple into a factor $1$, and one copy of $m$ is left.", all(pow(m_, e_ * d_ - 1, p_ * q_) == 1 for p_, q_, e_, d_ in _PK[:40] for m_ in range(1, p_ * q_) if g(m_, p_ * q_) == 1))
T(r'The exponent $ed$ is $1$ more than a multiple of $(p - 1)(q - 1)$.', all((e_ * d_ - 1) % ((p_ - 1) * (q_ - 1)) == 0 for p_, q_, e_, d_ in _PK))
T(r'The congruence that holds is $ed \equiv 1$ modulo $p - 1$ and modulo $q - 1$, not modulo $p$ and $q$.',
  all((e_ * d_ - 1) % (p_ - 1) == 0 == (e_ * d_ - 1) % (q_ - 1) for p_, q_, e_, d_ in _PK) and any((e_ * d_ - 1) % p_ != 0 for p_, q_, e_, d_ in _PK))
T(r'So a message whose remainder modulo $p$ is $0$, $1$ or $p - 1$, and whose remainder modulo $q$ is $0$, $1$ or $q - 1$, is unchanged.',
  all(pow(m_, e_, p_ * q_) == m_ for p_, q_, e_, d_ in _PK for m_ in range(p_ * q_) if m_ % p_ in (0, 1, p_ - 1) and m_ % q_ in (0, 1, q_ - 1)))
T(r'By the division algorithm, $d = j(p - 1) + d_p$.', all(pow(c_, d_, p_) == pow(c_, d_ % (p_ - 1), p_) for p_, q_, e_, d_ in _PK[:30] for c_ in range(1, p_)) and 'Key</span> $j$: the quotient in $d = j(p - 1) + d_p$' in tabs_b)
# statements about one number
T(r"Since $\gcd(13, 55) = 1$, Euler's theorem gives $13^{40} \equiv 1 \pmod{55}$, so $13^{161} = 13 \cdot (13^{40})^4 \equiv 13 \pmod{55}$.",
  g(13, RK_N) == 1 and pow(13, RK_F, RK_N) == 1 and RK[2] * RK_D == 161 == 1 + 4 * RK_F and pow(13, 161, RK_N) == 13)
T(r'For example $5^{40} \equiv 45 \pmod{55}$, not $1$.', pow(5, RK_F, RK_N) == 45 != 1)
T(r'For them the key step of the short proof is false: $5^{40} \equiv 45 \pmod{55}$ and $11^{40} \equiv 11 \pmod{55}$, and neither is $1$.', pow(5, RK_F, RK_N) == 45 and pow(11, RK_F, RK_N) == 11)
T(r'Modulo $55$ the number $15$ is neither a unit nor congruent to $0$.', g(15, RK_N) > 1 and 15 % RK_N != 0 and 'Take $m = 15$' in tabs_b)
T(r'the units $1, 2, 4, 5, 7, 8$ come back. The message $3$ does not. Its ciphertext is $3^5 = 243 = 27 \cdot 9 + 0$, so $c = 0$, and $0^5 = 0$.',
  [m_ for m_ in range(9) if g(m_, 9) == 1] == [1, 2, 4, 5, 7, 8] and all(pow(pow(m_, 5, 9), 5, 9) == m_ for m_ in (1, 2, 4, 5, 7, 8)) and pow(3, 5, 9) == 0 and pow(0, 5, 9) != 3)
T(r'The table below computes $31^{19}$, with $19 = 16 + 2 + 1$.', 1159 % KB[1] == 31 and KB_D % (KB[1] - 1) == 19 and pow(1000, KB[2], KB_N) == 1159)
T(r'Answer: $6$ comes back because $6^{21} \equiv 6$ modulo $3$ and modulo $11$.',
  'Explain why the message $m = 6$ comes back' in tabs_b and pow(6, 21, 3) == 6 % 3 and pow(6, 21, 11) == 6 and 3 * priv(3, 20) == 21)
T(r'so $2^{10} \equiv 34$.', pow(2, 10, RK_N) == 34 and 'With $a = 2$' in tabs_b, times=2)
T(r"The moduli are pairwise coprime: Euclid's algorithm gives $\gcd(55, 51) = 1$, $\gcd(55, 667) = 1$ and $\gcd(51, 667) = 1$.", BC[1] == [55, 51, 667] and g(55, 51) == g(55, 667) == g(51, 667) == 1)
T(r'$\gcd(8633, 7387)$, and what it gives', g(8633, 7387) == 89 and 8633 == 89 * 97 and 7387 == 89 * 83)
T(r'Example: $4^{10} \equiv 1 \pmod{11}$.', pow(4, 10, 11) == 1 and 15 % 11 == 4)
T(r'Example: $13^{40} \equiv 1 \pmod{55}$.', pow(13, RK_F, RK_N) == 1 and g(13, RK_N) == 1)
T(r'And the GCD with $n$ is the wrong test: $\gcd(2, 55) = 1$, yet $\gcd(2, 40) = 2$, so $2$ has no inverse modulo $40$.', g(2, RK_N) == 1 and g(2, RK_F) == 2 and priv(2, RK_F) is None)
# the divisors of a product of two primes, with their letters (Theorem 7 and Proof 5 of the proof builder)
_d2 = all(divs(a_ * b_) == sorted([1, a_, b_, a_ * b_]) for a_, b_, c_ in _tri)
T(r'The positive divisors of $n_1$ are $1$, $p$, $q_1$ and $p\,q_1$. The positive divisors of $n_2$ are $1$, $p$, $q_2$ and $p\,q_2$.', _d2)
T(r'$1$ and $p$ are on both lists.', all({1, a_} <= set(divs(a_ * b_)) & set(divs(a_ * c_)) for a_, b_, c_ in _tri), times=2)
T(r'$p\,q_1$ is not on the second list.', all(a_ * b_ not in divs(a_ * c_) for a_, b_, c_ in _tri), times=2)
T(r'It is a product of two primes, so it is not $1$, $p$ or $q_2$.', all(a_ * b_ not in (1, a_, c_) for a_, b_, c_ in _tri))
T(r'It is a prime different from $p$ and from $q_2$, so it is none of $1$, $p$, $q_2$ and $p\,q_2$.', all(b_ not in divs(a_ * c_) for a_, b_, c_ in _tri))
T(r'So the common divisors are $1$ and $p$, and $\gcd(n_1, n_2) = p$.', all(g(a_ * b_, a_ * c_) == a_ for a_, b_, c_ in _tri))
T(r'Let $p$, $q_1$, $q_2$ be three different primes, $n_1 = p\,q_1$ and $n_2 = p\,q_2$. Then $\gcd(n_1, n_2) = p$. (Theorem 7.)', all(g(a_ * b_, a_ * c_) == a_ for a_, b_, c_ in _tri) and THM_TAB[7] == 't4')
T(r'The positive divisors of $n_1 = p\,q_1$ are $1$, $p$, $q_1$ and $p\,q_1$.', _d2)
T(r'$1$, $p$, $q$ and $pq$.', _d2)
# ════════ third batch after the number sweep ════════
# "The row with remainder $1$": the row that gives the inverse is the one with remainder 1
_rr = [int(v) for label, u in _UT for v in re.findall(r'[Tt]he row with remainder \$(\d+)\$', u)]
A(len(_rr) == 7 and set(_rr) == {1}, 'the row that gives the inverse has remainder 1 (found %s)' % _rr)
# the two cases keep their numbers: case 1 is "p does not divide", case 2 is "p divides"
_cs = [(int(a_), b_) for label, u in _UT for a_, b_ in re.findall(r'Case (\d+): (\$p\$ does not divide|\$p \\nmid|\$p\$ divides|\$p \\mid)', u)]
A(len(_cs) >= 8 and all(a_ == (1 if ('not' in b_ or 'nmid' in b_) else 2) for a_, b_ in _cs), 'case 1 is "p does not divide", case 2 is "p divides" (found %s)' % _cs)
_cs2 = [int(v) for label, u in _UT for v in re.findall(r'(?:it|this) is case (\d+)', u)]
T(r'Modulo $5$ this is case 2: $15^{161} \equiv 0 \equiv 15 \pmod 5$.', 15 % 5 == 0 and pow(15, 161, 5) == 0)
T(r'Modulo $11$ it is case 1 with $161 = 1 + 16 \cdot 10$: since $15 \equiv 4$ and $4^{10} \equiv 1$, the power is $15^{161} \equiv 4 \cdot 1 = 4 \equiv 15 \pmod{11}$.',
  15 % 11 == 4 and pow(4, 10, 11) == 1 and pow(15, 161, 11) == 4 and 161 == 1 + 16 * 10)
A('<label for="at-a">n<sub>1</sub> =</label>' in tabs_b and '<label for="at-b">n<sub>2</sub> =</label>' in tabs_b, 'the two moduli of the GCD attack are labelled n1 and n2')
T(r'A small message with a small exponent is not reduced at all: $12^3 = 1728 &lt; 3127$.', 12 ** 3 == 1728 < 3127 == 53 * 59 and (53, 59, 3) in KEYS)
T(r'From $1$ to $55$ these are the $11$ multiples of $5$ and the $5$ multiples of $11$, with $55$ counted twice.',
  len([x_ for x_ in range(1, 56) if x_ % 5 == 0]) == 11 and len([x_ for x_ in range(1, 56) if x_ % 11 == 0]) == 5 and [x_ for x_ in range(1, 56) if x_ % 55 == 0] == [55])
T(r"The exponents were chosen so that $ed$ is $1$ more than a multiple of $\varphi(n)$, and Euler's theorem says what a power with exponent $\varphi(n)$ does to a unit.",
  all((e_ * d_ - 1) % phi(p_ * q_) == 0 for p_, q_, e_, d_ in _PK[:40]))
T(r'$q_1$ is not on the second list.', all(b_ not in divs(a_ * c_) for a_, b_, c_ in _tri), times=2)
T(r'$q_1$ is a prime, so it is not $1$ and not the product $p\,q_2$ of two primes. It is not $p$ and not $q_2$, because the three primes are different.', all(b_ not in (1, a_ * c_, a_, c_) for a_, b_, c_ in _tri))
T(r'$-7$ is negative, so add the modulus: $d = -7 + 60 = 53$.', bez(EXK_F, EXK[2])[2] == -7 and -7 + EXK_F == EXK_D)
T(r'An exponent is allowed exactly when it is coprime to $60$, that is, when it is not divisible by $2$, $3$ or $5$.', pfs(EXK_F) == [2, 3, 5])
T(r'So $901$ is $1$ more than a multiple of $p - 1 = 6$ and of $q - 1 = 10$.', EXK[2] * EXK_D == 901 and (901 - 1) % (EXK[0] - 1) == 0 == (901 - 1) % (EXK[1] - 1) and (EXK[0] - 1, EXK[1] - 1) == (6, 10))
T(r"Euclid's algorithm on $3960$ and $17$: $3960 = 232 \cdot 17 + 16$, then $17 = 1 \cdot 16 + 1$, then $16 = 16 \cdot 1 + 0$.",
  [tuple(L_) for L_ in elines(3960, 17)] == [(3960, 232, 17, 16), (17, 1, 16, 1), (16, 16, 1, 0)] and phi(4087) == 3960 and SP2[2] == 17)
T(r'$m = 30$, the same as in Example 5.', '$m = 30$' in EX_SRC[5] and '$c = 46$' in EX_SRC[5] and 'the same as in Example 5' in EX_SRC[6] and pow(46, EXK_D, EXK_N) == 30)
T(r'The exponent $9$ is not prime, yet $\gcd(9, 40) = 1$, so $9$ has an inverse.', not is_prime(9) and g(9, RK_F) == 1 and priv(9, RK_F) is not None)
T(r'The exponent $5$ is prime and odd, yet $\gcd(5, 40) = 5$, so $5$ has no inverse modulo $40$.', is_prime(5) and g(5, RK_F) == 5 and priv(5, RK_F) is None)
T(r'The number $84 = 7 \cdot 12$ subtracts $1$ from only one of the primes.', 84 == 7 * (13 - 1) and (7 - 1) * (13 - 1) == 72)
T(r'The number $12$ comes from adding: $18 + 49 = 67 = 1 \cdot 55 + 12$, and sums do not pass through.',
  pow(2, RK[2], RK_N) == 18 and pow(4, RK[2], RK_N) == 49 and (18 + 49) % RK_N == 12 and pow(6, RK[2], RK_N) != 12)
T(r"$d - d'$ is a multiple of $f$ that lies strictly between $-f$ and $f$, so it is $0$.", all([x_ for x_ in range(-f_ + 1, f_) if x_ % f_ == 0] == [0] for f_ in range(2, 120)))
T(r"But $d - d'$ lies strictly between $-f$ and $f$, and the only multiple of $f$ in that range is $0$.", all([x_ for x_ in range(-f_ + 1, f_) if x_ % f_ == 0] == [0] for f_ in range(2, 120)))
_pw0 = all(pow(m_, 1 + k_ * (p_ - 1), p_) == 0 == m_ % p_ and 1 + k_ * (p_ - 1) >= 1 for p_ in _OP for m_ in (0, p_, 3 * p_) for k_ in range(0, 4))
T(r'The exponent $1 + k(p - 1)$ is at least $1$, so $m^{1 + k(p - 1)} \equiv 0 \equiv m \pmod p$.', _pw0)
T(r'The exponent $1 + k(p - 1)$ is at least $1$, so the power $m^{1 + k(p - 1)}$ is a multiple of $m$, and so a multiple of $p$.', _pw0)
# ════════ fourth batch after the number sweep ════════
T(r'Sheet 5 proved that an inverse exists exactly when the GCD is $1$, and that any two inverses are congruent.', all((priv(e_, f_) is not None) == (g(e_, f_) == 1) for f_ in range(2, 50) for e_ in range(1, f_)))
T(r'Modulo $\varphi(n)$ the first term is $0$, so $e \cdot y \equiv 1 \pmod{\varphi(n)}$.', all((f_ * x_) % f_ == 0 for f_ in range(2, 60) for x_ in range(-5, 6)))
T(r'So it is $1$ more than a multiple of $p - 1$, and also $1$ more than a multiple of $q - 1$.', all((e_ * d_ - 1) % (p_ - 1) == 0 == (e_ * d_ - 1) % (q_ - 1) for p_, q_, e_, d_ in _PK))
T(r'the congruence $ed \equiv 1 \pmod{\varphi(n)}$ gives $ed \equiv 1 \pmod{p - 1}$.', all(phi(p_ * q_) % (p_ - 1) == 0 and (e_ * d_ - 1) % (p_ - 1) == 0 for p_, q_, e_, d_ in _PK[:40]))
T(r'So $$c^d = \bigl(c^{p - 1}\bigr)^j \cdot c^{d_p} \equiv c^{d_p} \pmod p.$$',
  all(pow(c_, d_, p_) == pow(pow(c_, p_ - 1, p_), d_ // (p_ - 1), p_) * pow(c_, d_ % (p_ - 1), p_) % p_ == pow(c_, d_ % (p_ - 1), p_) for p_, q_, e_, d_ in _PK[:30] for c_ in range(1, p_)))
_sq = [pow(2, 5 * 2 ** i_, RK_N) for i_ in range(6)]                     # 2^5, 2^10, 2^20, ... modulo 55
T(r'The attacker computes $a^5$ and squares it again and again, on the way up to $a^{160}$, and watches for the first time the value $1$ appears.',
  RK[2] * RK_D - 1 == 160 == 5 * 2 ** 5 and _sq[:3] == [32, 34, 1])
T(r'Then $2^{20} \equiv 34^2 = 1156 = 21 \cdot 55 + 1$, so $2^{20} \equiv 1', _sq[:3] == [32, 34, 1] and 'With $a = 2$' in tabs_b, times=2)
T(r'Key $p$, $q_1$, $q_2$: three different primes. $n_1 = p\,q_1$ and $n_2 = p\,q_2$: two RSA moduli with the prime $p$ in common.', all(g(a_ * b_, a_ * c_) == a_ for a_, b_, c_ in _tri))
T(r'Example: $12^3 = 1728 &lt; 3127$.', 12 ** 3 == 1728 < 3127 == 53 * 59 and (53, 59, 3) in KEYS)
T(r'Being coprime to $\varphi(n)$ is not enough: $3$ is coprime to $40$, and $7 \cdot 3 = 21$ is not congruent to $1$ modulo $40$.', g(3, RK_F) == 1 and (RK[2] * 3) % RK_F != 1 and RK[2] == 7)
T(r"Euler's theorem fails for $m \equiv 0$ also modulo a prime.", all(pow(0, p_ - 1, p_) != 1 and all(pow(m_, p_ - 1, p_) == 1 for m_ in range(1, p_)) for p_ in _OP))
T(r'$\gcd(7, 60) = 1$. The others share a factor with $60$: $\gcd(9, 60) = 3$, $\gcd(15, 60) = 15$ and $\gcd(25, 60) = 5$.',
  (g(7, 60), g(9, 60), g(15, 60), g(25, 60)) == (1, 3, 15, 5) and r'Which of these numbers can be the public exponent when $\varphi(n) = 60$?' in cdata)
T(r'It is not $1$ and not a prime, and $p\,q_1 = p\,q_2$ would give $q_1 = q_2$.', all(a_ * b_ != 1 and not is_prime(a_ * b_) and a_ * b_ != a_ * c_ for a_, b_, c_ in _tri))
# ════════ fifth batch after the number sweep ════════
def IN_CDATA(text, cond=True, times=1):
    """A line of content_data.py that is not one of the scanned units (a checklist line): printed as written, next to its condition."""
    A(bool(cond) and cdata.count(text) == times, 'expected %d time(s) in content_data.py, found %d (or the condition is false): %s' % (times, cdata.count(text), text))
_crt_ok = all(crt((pow(c_, d_ % (p_ - 1), p_), p_), (pow(c_, d_ % (q_ - 1), q_), q_)) == pow(c_, d_, p_ * q_) for p_, q_, e_, d_ in _PK[:12] for c_ in range(p_ * q_))
IN_CDATA(r'Decrypt one prime at a time: find $d \bmod (p - 1)$ and $d \bmod (q - 1)$', _crt_ok)
T(r'Compute $m_p = c^{d_p} \bmod p$ with $d_p = d \bmod (p - 1)$, and $m_q$ in the same way.', _crt_ok)
T(r"Euclid's algorithm on $1932$ and $17$ reaches the remainder $1$, and working back through its lines gives $341 \cdot 17 - 3 \cdot 1932 = 1$.",
  KB_F == 1932 and KB[2] == 17 and [L_[3] for L_ in elines(1932, 17)][-2] == 1 and 341 * 17 - 3 * 1932 == 1)
_p10 = PRIMES[:10]
T(r'At most one of the two primes is $2$, so at least one of $p - 1$ and $q - 1$ is even, and $\varphi(n)$ is even.',
  [p_ for p_ in PRIMES[:60] if p_ % 2 == 0] == [2] and all(((p_ - 1) * (q_ - 1)) % 2 == 0 for p_ in _p10 for q_ in _p10 if p_ != q_) and (2 - 1) * (2 - 1) % 2 == 1)
T(r'Both sides are congruent to $0$: $$m^{1 + k(p - 1)} \equiv 0 \equiv m \pmod p.$$', _pw0)
T(r'The message $13$ is back with the exponent $3$ in place of $23$.', pow(7, 3, RK_N) == 13 and priv(RK[2], lcm(RK[0] - 1, RK[1] - 1)) == 3 and RK_D == 23)
T(r'$m_1$, $m_2$: two messages.', '<strong>(A)</strong> If $E(m_1) = E(m_2)$, then $m_1 = m_2$.' in tabs_b)
T(r'If $d_p$ were $0$, then $p - 1$ would divide $d$, and so $ed \equiv 0 \pmod{p - 1}$. But $p$ is odd, so $p - 1 \ge 2$ and $0 \not\equiv 1 \pmod{p - 1}$.',
  all(d_ % (p_ - 1) != 0 and p_ - 1 >= 2 for p_, q_, e_, d_ in _PK))
T(r'Both exponents $d$ and $d_p$ are at least $1$, so $c^d$ and $c^{d_p}$ are both multiples of $p$.', all(d_ >= 1 and d_ % (p_ - 1) >= 1 and pow(3 * p_, d_ % (p_ - 1), p_) == 0 for p_, q_, e_, d_ in _PK))
T(r'So $ed$ is $1$ more than a multiple of $p - 1 = 2$ and of $q - 1 = 10$.', 3 * priv(3, 20) == 21 and (21 - 1) % 2 == 0 == (21 - 1) % 10)
T(r'Modulo $3$: $3$ divides $6$, so $6^{21} \equiv 0 \equiv 6 \pmod 3$.', 6 % 3 == 0 and pow(6, 21, 3) == 0)
T(r'Modulo $11$: $11$ does not divide $6$, so $6^{10} \equiv 1$ by Fermat', 6 % 11 != 0 and pow(6, 10, 11) == 1)
T(r'Wanted: $14^{901} \equiv 14 \pmod{77}$.', EXK_N == 77 and EXK[2] * EXK_D == 901 and pow(14, 901, 77) == 14 and g(14, 77) == 7)
T(r'The private exponent is the member of that class from $1$ to $59$: $-7 + 60 = 53$.', EXK_F - 1 == 59 and (-7) % EXK_F == EXK_D == 53)
T(r'The pairs $11, 19$ and $7, 23$ also add up to $30$, but $11 \cdot 19 = 209$ and $7 \cdot 23 = 161$.', 11 + 19 == 30 == 7 + 23 == 13 + 17 and 11 * 19 == 209 and 7 * 23 == 161 and all(is_prime(v_) for v_ in (11, 19, 7, 23)))
T(r'$e \cdot 0 = 0$, and $0 \not\equiv 1 \pmod f$ because $f \ge 2$.', all((0 - 1) % f_ != 0 for f_ in range(2, 400)))
# ════════ sixth batch after the number sweep ════════
# "The last nonzero remainder is $1$, so $\gcd(40, 7) = 1$"
_ln = 0
for label, u in _UT:
    for mm in re.finditer(r'The last nonzero remainder is \$(\d+)\$, so \$\\gcd\((\d+), (\d+)\) = (\d+)\$', u):
        r_, a_, b_, v_ = map(int, mm.groups()); _ln += 1
        A(r_ == v_ == g(a_, b_), '%s: "%s"' % (label, mm.group(0)))
        before_ = u[max(0, mm.start() - 700):mm.start()]
        A(all(re.search(r'(?<![\d{])%d(?![\d}])' % v2, before_) for v2 in (a_, b_)), '%s: "%s": the two numbers are the ones the lines before it divide' % (label, mm.group(0)))
A(_ln == 4, 'expected 4 sentences "The last nonzero remainder is ..., so the GCD is ...", found %d' % _ln)
_tb = re.findall(r'<tr><td>\$(\d+)\$</td><td>\$(\d+)\$</td><td>\$(\d+)\$</td><td>\$(\d+)\$</td></tr>', tabs_a[tabs_a.find('Here are a few more messages under the running key'):tabs_a.find('Every message in the table comes back.')])
_tb = [tuple(map(int, r_)) for r_ in _tb]
T(r'and the table above showed $10$, $15$ and $22$ coming back too.',
  [r_[0] for r_ in _tb if r_[1] > 1] == [10, 15, 22] and all(r_[1] == g(r_[0], RK_N) and r_[2] == pow(r_[0], RK[2], RK_N) and r_[3] == pow(r_[2], RK_D, RK_N) == r_[0] for r_ in _tb) and len(_tb) == 7)
T(r'The row for the exponent $1$ goes with the last binary digit.', all(int(binstr(n_)[-1]) == n_ % 2 and int(binstr(n_)[0]) == 1 for n_ in range(1, 200)))
T(r'multiply the rows where the binary digit of the exponent is $1$.', all(sum(2 ** i_ for i_, ch_ in enumerate(reversed(binstr(n_))) if ch_ == '1') == n_ for n_ in range(1, 200)))
T(r'If $p$ divides $m$, both sides are congruent to $0$.', _pw0)
_p6 = PRIMES[1:7]
T(r'If the two moduli share no prime, the GCD is $1$ and the attacker learns nothing.',
  all(g(a_ * b_, c_ * d_) == 1 for a_ in _p6 for b_ in _p6 for c_ in _p6 for d_ in _p6 if len({a_, b_, c_, d_}) == 4))
T(r'Key $e \ge 2$: a public exponent used by $e$ different owners. $n_1, n_2, \ldots, n_e$: their moduli, pairwise coprime. $N = n_1 n_2 \cdots n_e$.',
  BC[0] == len(BC[1]) == 3 and pairwise(BC[1]) and BC[2] ** BC[0] < BC[1][0] * BC[1][1] * BC[1][2])
T(r"Euclid's algorithm on $192$ and $11$: $192 = 17 \cdot 11 + 5$, then $11 = 2 \cdot 5 + 1$, then $5 = 5 \cdot 1 + 0$.",
  [tuple(L_) for L_ in elines(192, 11)] == [(192, 17, 11, 5), (11, 2, 5, 1), (5, 5, 1, 0)] and (13 - 1) * (17 - 1) == 192 and (13, 17, 11) in KEYS)
T(r'In all, $\varphi(60) = 16$ of the numbers from $1$ to $60$ are coprime to $60$.', len([x_ for x_ in range(1, 61) if g(x_, 60) == 1]) == 16 == phi(60) and EXK_F == 60)
T(r'The exponents were $5$ and $3$ in place of $53$.', (EXK_D % (EXK[0] - 1), EXK_D % (EXK[1] - 1), EXK_D) == (5, 3, 53))

# ════════ seventh batch after the number sweep ════════
_pq_all = [(p_, q_) for p_ in PRIMES[:12] for q_ in PRIMES[:12] if p_ != q_]
T(r'The modulus is at least $2$. The primes $p$ and $q$ are different, so one of them is at least $3$. Then $f = (p - 1)(q - 1) \ge 1 \cdot 2 = 2$.',
  min((p_ - 1) * (q_ - 1) for p_, q_ in _pq_all) == 2 and all(max(p_, q_) >= 3 for p_, q_ in _pq_all) and (2 - 1) * (3 - 1) == 1 * 2)
T(r'Example: for the running key, $d_p = 23 \bmod 4 = 3$ and $d_q = 23 \bmod 10 = 3$.', (RK[0] - 1, RK[1] - 1) == (4, 10) and RK_D == 23 and RK_D % 4 == 3 == RK_D % 10)
T(r'$d_p$ is at least $1$.', all(d_ % (p_ - 1) >= 1 for p_, q_, e_, d_ in _PK) and '$d_p$ is at least $1$.' in pstep(tabs_b, 6, 1))
T(r"Euler's theorem does not apply, because $14$ is not coprime to $77$.", g(14, EXK_N) == 7 and EXK_N == 77 and pow(14, EXK_F, EXK_N) != 1)
T(r'Then check that $ed$ leaves the remainder $1$ before you enter it.', all((e_ * d_) % ((p_ - 1) * (q_ - 1)) == 1 for p_, q_, e_, d_ in _PK))
T(r'It is prime, and its binary form has two ones, so encrypting takes $16$ squarings and $1$ more multiplication.',
  is_prime(65537) and 65537 == 2 ** 16 + 1 and binstr(65537).count('1') == 2 and len(binstr(65537)) - 1 == 16 and binstr(65537).count('1') - 1 == 1)
T(r'Example: $m^{161} \equiv m \pmod 5$, because $161 = 1 + 40 \cdot 4$.', RK[0] == 5 and 161 == 1 + 40 * (RK[0] - 1) and all(pow(m_, 161, 5) == m_ % 5 for m_ in range(60)))
T(r'$60 = 2^2 \cdot 3 \cdot 5$, so an allowed exponent is not divisible by $2$, $3$ or $5$.', 60 == 2 ** 2 * 3 * 5 and pfs(60) == [2, 3, 5])
T(r'The number $18$ is the ciphertext of $2$, the other direction.', pow(2, RK[2], RK_N) == 18 and pow(2, RK_D, RK_N) == 8 and r'receives $c = 2$. Which message was sent?' in cdata)
T(r'So $(m^e)^d \equiv m \cdot 1 = m \pmod n$.', all(pow(pow(m_, e_, p_ * q_), d_, p_ * q_) == m_ for p_, q_, e_, d_ in _PK[:20] for m_ in range(1, p_ * q_) if g(m_, p_ * q_) == 1))
T(r'Put the factor $1$ into the product $m \cdot \bigl(m^{\varphi(n)}\bigr)^k$.', all(pow(m_, phi(p_ * q_), p_ * q_) == 1 for p_, q_, e_, d_ in _PK[:20] for m_ in range(1, p_ * q_) if g(m_, p_ * q_) == 1))
T(r'A power of $m$ with an exponent of at least $1$ is a multiple of $m$, and so a multiple of $p$.', _pw0)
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
# The sweep (s9_sweep.py) finds these. Each one is rebuilt here from its numbers and has to be on the page as written,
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
# each quiz question points to the tab that teaches it: Theorem 1 is in tab 1, 2 in tab 2, 3 to 6 in tab 3, 7 to 9 in tab 4
QUIZ_TAB = {'qa': [1, 1, 1, 2, 2, 3, 3, 3, 4, 4], 'qb': [1, 1, 1, 1, 2, 2, 3, 3, 4, 4]}
THM_TAB = {1: 1, 2: 2, 3: 3, 4: 3, 5: 3, 6: 3, 7: 4, 8: 4, 9: 4}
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
    A(len(steps) >= 8 and runs_ok(steps, starts=(0,)), '%s: the numbered proof steps run 0, 1, 2, 3 ... without a gap: %s' % (name, steps))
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
_pre = re.findall(r'onclick="kbSet\((\d+), (\d+), (\d+)\)">(\d+), (\d+), e = (\d+)<', tabs_a)
A(len(_pre) == 6 == len(re.findall(r'onclick="kbSet\(', tabs_a)) and all(p_[:3] == p_[3:] for p_ in _pre), 'each preset of the key builder is labelled with the primes and the exponent it sets: %s' % _pre)
A([g(int(p_[2]), (int(p_[0]) - 1) * (int(p_[1]) - 1)) == 1 for p_ in _pre] == [True] * 4 + [False] * 2 and all(is_prime(int(v)) for p_ in _pre for v in p_[:2]),
  'the first four presets of the key builder are proper keys, and the last two have an exponent that is not allowed (the text under the widget says so)')
A(_pre[4][:3] == ('5', '11', '5') and _pre[5][:3] == ('5', '11', '8') and 'Try $e = 5$ and then $e = 8$ with the primes $5$ and $11$, and read what goes wrong.' in tabs_a and g(5, 40) > 1 and g(8, 40) > 1,
  'the two exponents that the caption of the key builder names are the last two presets, and neither is allowed')
_pre = re.findall(r'onclick="edSet\((\d+), (\d+), (\d+), (\d+)\)">n = (\d+), m = (\d+)<', tabs_a)
A(len(_pre) == 5 == len(re.findall(r'onclick="edSet\(', tabs_a)) and all(int(p_[0]) * int(p_[1]) == int(p_[4]) and p_[3] == p_[5] and int(p_[3]) < int(p_[4]) and priv(int(p_[2]), (int(p_[0]) - 1) * (int(p_[1]) - 1)) for p_ in _pre),
  'each preset of the encrypt and decrypt widget is labelled with its modulus and message, and is a proper key: %s' % _pre)
A([g(int(p_[3]), int(p_[4])) > 1 for p_ in _pre] == [False] * 3 + [True] * 2, 'the last two presets of the encrypt and decrypt widget, and only those, use a message that shares a factor with n')
_pre = re.findall(r'onclick="mpSet\((\d+), (\d+), (\d+)\)">([^<]*)<', tabs_b)
A(len(_pre) == 5 == len(re.findall(r'onclick="mpSet\(', tabs_b)) and all(lab == ('n = %d, e = %s' % (int(p1) * int(p2), e_) if p1 != p2 else 'p = q = %s, e = %s' % (p1, e_)) for p1, p2, e_, lab in _pre),
  'each preset of the message map is labelled with the modulus and exponent it sets: %s' % _pre)
A([(p1 != p2 and g(int(e_), (int(p1) - 1) * (int(p2) - 1)) == 1) for p1, p2, e_, lab in _pre] == [True] * 3 + [False] * 2 and _pre[3][:3] == ('5', '11', '5') and _pre[4][:3] == ('3', '3', '5')
  and 'Then try the exponent $5$ with $n = 55$, and the case $p = q = 3$, where $n = 9$ is not a product of two different primes.' in tabs_b,
  'the first three presets of the message map are proper keys; the last two are the exponent 5 for n = 55 and the case p = q = 3, as the caption says')
def twop_fast(n):
    """(p, q) with p < q when n is a product of two different primes, else None: trial division up to the square root, for the 13-digit presets."""
    d_ = 2
    while d_ * d_ <= n and n % d_:
        d_ += 1 if d_ == 2 else 2
    if d_ * d_ > n or d_ * d_ == n:
        return None
    c_, t_ = n // d_, 2
    while t_ * t_ <= c_ and c_ % t_:
        t_ += 1 if t_ == 2 else 2
    return (d_, c_) if t_ * t_ > c_ else None
A(twop_fast(55) == (5, 11) and twop_fast(49) is None and twop_fast(30) is None and twop_fast(97) is None and twop_fast(2021) == (43, 47) and all(twop_fast(v) == twop(v) for v in range(2, 400)), 'self-test: the quick two-prime test agrees with the slow one')
_pre = re.findall(r'onclick="atSetN\((\d+)\)">([\d,]+)<', tabs_b)
A(len(_pre) == 4 == len(re.findall(r'onclick="atSetN\(', tabs_b)) and all(lab.replace(',', '') == v and lab == ('{:,}'.format(int(v)) if int(v) >= 10000 else v) for v, lab in _pre), 'each preset of the factoring attack is labelled with its number: %s' % _pre)
A(all(twop_fast(int(v)) is not None for v, lab in _pre) and len(_pre[-1][0]) == 13, 'each preset of the factoring attack is a product of two different primes, and the last has 13 digits')
_pre = re.findall(r'onclick="atSetG\((\d+), (\d+)\)">([^<]*)<', tabs_b)
A(len(_pre) == 4 == len(re.findall(r'onclick="atSetG\(', tabs_b)) and all(lab == '%s and %s' % (a_, b_) for a_, b_, lab in _pre[:3]) and _pre[3][2] == 'two 13-digit moduli' and len(_pre[3][0]) == len(_pre[3][1]) == 13,
  'each preset of the shared-prime attack is labelled with its two moduli: %s' % _pre)
A([g(int(a_), int(b_)) > 1 for a_, b_, lab in _pre] == [True, True, False, True] and all(twop_fast(int(v)) is not None for a_, b_, lab in _pre for v in (a_, b_)) and all(is_prime(g(int(a_), int(b_))) for a_, b_, lab in _pre if g(int(a_), int(b_)) > 1),
  'the presets of the shared-prime attack are two-prime moduli; three pairs share a prime and one pair shares none')
A('Compare the two counts for the 13-digit numbers. The page takes numbers up to 13 digits.' in tabs_b and 'var AT_MAX = 9999999999999;' in appjs and len('9999999999999') == 13 and 9999999999999 < 2 ** 53,
  'the attack widget takes numbers up to 13 digits, which JavaScript holds exactly')
for src_, wid, lo, hi in ((tabs_a, 'kb-p', 2, 997), (tabs_a, 'kb-q', 2, 997), (tabs_a, 'kb-e', 1, 999999), (tabs_a, 'ed-p', 2, 997), (tabs_a, 'ed-q', 2, 997), (tabs_a, 'ed-e', 1, 999999), (tabs_a, 'ed-m', 0, 999999),
                          (tabs_b, 'mp-p', 2, 13), (tabs_b, 'mp-q', 2, 13), (tabs_b, 'mp-e', 1, 200), (tabs_b, 'at-n', 4, 9999999999999), (tabs_b, 'at-a', 2, 9999999999999), (tabs_b, 'at-b', 2, 9999999999999)):
    mm = re.search(r'id="%s" min="%d" max="%d" value="(\d+)"' % (wid, lo, hi), src_)
    A(mm is not None, 'the input %s has the limits %d and %d' % (wid, lo, hi))
    # the value a widget starts with is the value app.js falls back to, inside the same limits
    call = "clampInt(byId('%s').value, %d, %s, %s)" % (wid, lo, 'AT_MAX' if hi == 9999999999999 else hi, mm.group(1) if mm else '?')
    A(call in appjs, 'the input %s starts with the value that app.js uses when the field is empty, with the same limits: %s' % (wid, call))
A(tabs_a.count('The page takes primes from $2$ to $997$.') == 2 and is_prime(997) and not any(is_prime(v) for v in range(998, 1000)) and 'The page takes primes from $2$ to $13$' in tabs_b and is_prime(13),
  'the limits named under the widgets are the limits of their inputs, and the largest is a prime')
A('id="dr-score">Correct: 0 / %d<' % len(C.DRILL) in practice, 'the drill score pill shows the number of drill items')
A(practice.count('id="qp-score" style="background:#8B5E3C;">Correct: 0 of 0</span>') == 1, 'the quick practice score pill starts at 0 of 0')
for qid, name in (('qa', 'Quiz A &middot; Overview'), ('qb', 'Quiz B &middot; Apply It')):
    A('<h2>%s (%d questions)</h2>' % (name, len(C.QUIZ[qid])) in practice and 'id="score-%s">Score: 0 / %d<' % (qid, len(C.QUIZ[qid])) in practice, '%s: the heading and the score pill show the number of questions' % qid)
A("</a>: Number Theory 9, RSA." in practice, 'the footer names Number Theory 9')
A('0 of %d mastered' % len(C.CHECKLIST) in practice and len(C.CHECKLIST) == 12, 'the checklist pill shows the number of items')
A(len(fcards) == 60 and all(c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards) and all(sum(1 for c in fcards if c.startswith(t + ' |||')) == 12 for t in C.FC_TOPICS), 'sixty flashcards, twelve for each of the five topic codes')
A(all(len(c.split(' ||| ')) == 3 for c in fcards), 'every flashcard has a code, a front and a back')
A('Ten examples' in tabs_b and 'Five proofs' in practice and 'Twenty prompts' in practice, 'the counts in the tab introductions')

# ───────── 10d. numbered references name the right thing ─────────
# "Theorem 4", "Sheet 9" and "tab 2" are labels: the scanner cannot tell whether the number is the right one. Each
# reference below is listed with the thing it has to point at (each line was read on 2026-12-18). The titles are read
# from the page, so a renumbered theorem, tab or sheet turns every stale reference into a failure, and a reference
# that is not listed fails too.
THM_TITLE = {int(n_): t.strip() for n_, t in re.findall(r'fc-title">Theorem (\d): ([^<]*)<', tabs_a + tabs_b)}
TAB_TITLE = {int(n_): t for n_, t in re.findall(r"switchTab\('t\d', this\)\">(\d) ([^<]*)<", body_top)}
SER_TITLE = {int(n_): _html.unescape(t) for n_, t in re.findall(r'class="rm-chip[^"]*"><b>(\d+)</b>([^<]*)<', body_top)}
REF_NAME = {
    'T': (THM_TITLE, {'dexists': 'the private exponent exists and is unique', 'units': 'decryption returns every message that is coprime to $n$', 'oneprime': 'one prime at a time', 'every': 'decryption returns every message',
                      'onetoone': 'encryption is one-to-one', 'crtdec': 'decrypting one prime at a time', 'shared': 'two moduli that share a prime', 'products': 'products pass through',
                      'broadcast': 'the same message under $e$ different moduli'}),
    'B': (TAB_TITLE, {'build': 'Building a Key', 'encdec': 'Encrypting and Decrypting', 'why': 'Why Decryption Works', 'safe': 'What Keeps It Safe', 'w': 'Worked Examples'}),
    'S': (SER_TITLE, {'mod': 'Modular Arithmetic', 'gcd': 'GCD and Euclid', 'bez': 'Bézout', 'primes': 'Primes', 'inv': 'Inverses, Prime Moduli', 'phi': "Euler's Totient",
                      'fermat': 'Fermat and Euler', 'crt': 'Chinese Remainder Theorem', 'rsa': 'RSA', 'prob': 'Side branch: Probability in Cryptography'}),
}
# titles in Sheets 1 to 8 that this sheet points at, as read in those sheets on 2026-12-18 (rechecked below when their sources sit beside this folder).
# Sheet 2 prints its Theorem 4 without a title: it says that Euclid's algorithm stops and that its last nonzero remainder is the GCD.
EXT_TITLE = {'1.T2': 'the division algorithm', '1.T6': 'arithmetic with congruences', '2.T4': '', '2.T6': 'two lines halve the remainder', '3.T3': 'every row is a true equation',
             '4.T2': 'the square-root bound', '4.T7': 'the divisor test',
             '5.T1': 'an inverse exists exactly when $\\gcd(a, n) = 1$', '5.T2': 'the inverse is unique modulo $n$', '5.T3': 'cancellation', '5.T7': '$n$ is prime exactly when every nonzero class is a unit',
             '6.T3': '$\\varphi(p^k) = p^k - p^{k - 1}$', '6.T4': '$\\varphi(pq) = (p - 1)(q - 1)$', '6.T9': 'for $n = pq$, the numbers $n$ and $\\varphi(n)$ give $p$ and $q$',
             '7.T2': "Fermat's little theorem", '7.T3': '$a^p \\equiv a$ for every integer, and the inverse as a power', '7.T4': "Euler's theorem", '7.T5': 'reduce the exponent modulo $\\varphi(n)$',
             '7.T9': 'the cost of square and multiply',
             '8.T1': 'coprime moduli combine', '8.T2': 'the Chinese remainder theorem for two moduli', '8.T3': 'solving by substitution', '8.T6': 'the Chinese remainder theorem for several moduli'}
REFS = r'''
body_top.html | S1:mod S8:crt | <p class="cs-intro">Sheets 1 to 8 built the tools. This sheet puts them together into
body_top.html | S6:phi | <tr><td>$\varphi(n)$</td><td>phi of $n$</td><td>The number of units modulo $n$ (Sheet 6). For $n = pq$ it equals $(p - 1)(q - 1)$. It is
body_top.html | E1.T2 S1:mod | is divided by $n$, a number from $0$ to $n - 1$ (Sheet 1, Theorem 2). Example: $161 \bmod 40 = 1$.</td></tr>
body_top.html | S2:gcd | integer that is a multiple of both $a$ and $b$ (Sheet 2). Example: $\operatorname{lcm}(4, 10) = 20$.</td></tr>
body_top.html | E1.T6 E2.T4 E2.T6 E3.T3 E4.T7 E5.T1 E5.T2 E6.T4 E6.T9 E7.T2 E7.T4 E7.T9 E8.T1 E8.T2 E8.T6 S1:mod S2:gcd S3:bez S4:primes S5:inv S6:phi S7:fermat S8:crt | class="note-sm" style="margin:8px 0 0;"><strong>Used from Sheet 1:</strong> arithmetic with congruences (Theorem 6). <strong>Used from Sheet 2:</strong> Euclid's algorithm computes a GCD quickly (Theorems 4 and 6). <strong>Used from Sheet 3:</strong> the extended Euclidean algorithm (Theorem 3). <strong>Used from Sheet 4:</strong> the divisors of a product of two primes $pq$ are $1$, $p$, $q$ and $pq$ (Theorem 7). <strong>Used from Sheet 5:</strong> an inverse modulo $n$ exists exactly when the GCD is $1$, and it is unique (Theorems 1 and 2). <strong>Used from Sheet 6:</strong> $\varphi(pq) = (p - 1)(q - 1)$ (Theorem 4), and $n$ with $\varphi(n)$ gives the two primes (Theorem 9). <strong>Used from Sheet 7:</strong> Fermat's little theorem (Theorem 2), Euler's theorem (Theorem 4) and square and multiply (Theorem 9). <strong>Used from Sheet 8:</strong> coprime moduli combine (Theorem 1) and the Chinese remainder theorem (Theorems 2 and 6).</p>
body_top.html | B1:build | $\gcd(e, \varphi(n)) = 1$, and then there is only one. (tab 1)</li>
body_top.html | B2:encdec | message that is coprime to $n$, by Euler's theorem. (tab 2)</li>
body_top.html | B3:why | and modulo $q$ separately gives the same answer. (tab 3)</li>
body_top.html | B4:safe | exponent $e$ to $e$ different keys can be recovered. (tab 4)</li>
body_top.html | B4:safe | <li>Knowing $d$ is enough to factor $n$. Tab 4 shows this on the running example and does not prove
body_top.html | S7:fermat | primes can be found quickly: the prime tests that Sheet 7 pointed to. This sheet uses that fact and does not
body_top.html | S10:prob | <li>Sheet 10 is a side branch on probability in cryptography:
body_top.html | S5:inv S3:bez | inverse exists exactly when $\gcd(e, \varphi(n)) = 1$ (Sheet 5). The extended Euclidean algorithm of Sheet 3 finds it in a few lines, and it stays fast for numbers
body_top.html | S7:fermat | class="cs-k">Plain English</span>This is square and multiply from Sheet 7. Reduce modulo $n$ after each step, and no number
body_top.html | S8:crt | modulo $p$ and modulo $q$. Since $\gcd(p, q) = 1$, Sheet 8 combines the two: $m^{ed} \equiv m \pmod{pq}$ for
body_top.html | E6.T9 S6:phi | $e$. Finding $\varphi(n)$ would give the primes (Sheet 6, Theorem 9), and no fast method for factoring a large $n$ is
body_top.html | S2:gcd | class="cs-k">Plain English</span>A GCD is fast at any size (Sheet 2). In 2012, researchers found keys in use on the
tabs_a.html | T1:dexists | why the private exponent $d$ exists and is unique (Theorem 1). Each step uses a tool from an earlier sheet. Start
tabs_a.html | S5:inv | <p>Sheet 5 encrypted the word MOD with the rule $E(x) = 7x
tabs_a.html | S4:primes | primes $p$ and $q$.</td><td>$p = 5$, $q = 11$</td><td>Sheet 4</td></tr>
tabs_a.html | E6.T4 S6:phi | 1)$.</td><td>$\varphi(55) = 4 \cdot 10 = 40$</td><td>Sheet 6, Theorem 4</td></tr>
tabs_a.html | S2:gcd | 1$.</td><td>$e = 7$, and $\gcd(7, 40) = 1$</td><td>Sheet 2</td></tr>
tabs_a.html | S3:bez S5:inv | because $7 \cdot 23 = 161 = 4 \cdot 40 + 1$</td><td>Sheets 3 and 5</td></tr>
tabs_a.html | E6.T4 S6:phi | <div><div class="rl">Why $\varphi(55) = 40$</div>Sheet 6, Theorem 4 counts the numbers that share a factor with $pq$.
tabs_a.html | E6.T3 B3:why S6:phi | modulus is $p^2$, and $\varphi(p^2) = p^2 - p$ (Sheet 6, Theorem 3), which is not $(p - 1)^2$. <a href="#" onclick="goTab('t3'); return false;">Tab 3</a> shows that decryption then fails for some messages.</div>
tabs_a.html | T1:dexists S5:inv | <p>Step 5 asks for an inverse. Sheet 5 settled when a number has an inverse modulo another and how many inverses there are. Theorem 1 restates that answer for the two numbers of an RSA
tabs_a.html | S5:inv | this proof. $x$: an inverse of $e$ modulo $f$, from Sheet 5. $d$, $d'$: two candidates for the private exponent.
tabs_a.html | S5:inv | f$ says that $d$ is an inverse of $e$ modulo $f$. Sheet 5 proved that an inverse exists exactly when the GCD
tabs_a.html | E5.T1 S5:inv | $d$ exists.</strong> Suppose $\gcd(e, f) = 1$. By Sheet 5, Theorem 1, there is an integer $x$ with $ex \equiv 1 \pmod
tabs_a.html | E1.T6 S1:mod | $d \equiv x$, so $ed \equiv ex \equiv 1 \pmod f$ (Sheet 1, Theorem 6). And $d \ne 0$, because $e \cdot 0 = 0$ and $0
tabs_a.html | E5.T2 S5:inv | $1$ to $f - 1$ and both satisfy the congruence. By Sheet 5, Theorem 2, two inverses of $e$ are congruent: $d \equiv d'
tabs_a.html | E3.T3 S3:bez | with $\varphi(n) \cdot x_k + e \cdot y_k = r_k$ (Sheet 3, Theorem 3).</div>
tabs_a.html | T1:dexists S3:bez | <p>Theorem 1 says that $d$ exists. The table of Sheet 3 computes it. The row with remainder $1$ gives integers
tabs_a.html | E2.T6 S2:gcd | style="margin-bottom:0;"><strong>How long is the table for a real key?</strong> By Sheet 2, Theorem 6, the remainder at least halves every two lines.
tabs_a.html | T1:dexists | <p>By Theorem 1, the usable exponents are the numbers coprime to
tabs_a.html | S6:phi | 33, 37, 39$. There are $\varphi(40) = 16$ of them (Sheet 6). The exponent $1$ is left out, because $m^1 = m$
tabs_a.html | E7.T9 S7:fermat | takes $16$ squarings and $1$ more multiplication (Sheet 7, Theorem 9). The primes are then chosen so that $\gcd(65537,
tabs_a.html | S4:primes | <p>Sheet 4 proved that there are infinitely many primes and
tabs_a.html | S7:fermat | repeats until a test succeeds. The prime tests that Sheet 7 pointed to need a few powers modulo the candidate
tabs_a.html | B4:safe | <a href="#" onclick="goTab('t4'); return false;">Tab 4</a> shows what happens when two keys end up with
tabs_a.html | T1:dexists | 20) = 1$, so $e = 3$ is allowed and $d$ exists (Theorem 1).</li>
tabs_a.html | T2:units B3:why | message comes back whenever it is coprime to $n$ (Theorem 2). Tab 3 removes that condition.</p>
tabs_a.html | S5:inv | from $0$ to $n - 1$. Letters are numbered as in Sheet 5: A is $0$, B is $1$, and so on up to Z, which is
tabs_a.html | E1.T6 S1:mod | have more digits than any computer could store. Sheet 1, Theorem 6 allows replacing a number by its remainder at any
tabs_a.html | T2:units T4:every B3:why | computation as encryption, with $d$ in place of $e$. Theorem 2 below and Theorem 4 in tab 3 prove that the result is the original message.</p>
tabs_a.html | E7.T9 S7:fermat | <li>Cost (Sheet 7, Theorem 9): $23$ has $5$ binary digits and $4$ of them are
tabs_a.html | B3:why | messages $54$ and $10$ are their own ciphertexts, which tab 3 explains. And the last three messages share a factor
tabs_a.html | E7.T4 S7:fermat | class="step-body"><p><strong>Euler's theorem.</strong> Since $\gcd(m, n) = 1$, Sheet 7, Theorem 4 gives $m^{\varphi(n)} \equiv 1 \pmod n$. So $\bigl(m^{\varphi(n)}\bigr)^k
tabs_a.html | E1.T6 S1:mod | n$, so $c^d \equiv (m^e)^d \equiv m \pmod n$ by Sheet 1, Theorem 6. The numbers $c^d \bmod n$ and $m$ both lie from
tabs_a.html | T2:units | <div><div class="rl">What Theorem 2 does not cover</div>The messages that share a factor
tabs_a.html | B3:why | <a href="#" onclick="goTab('t3'); return false;">Tab 3</a> proves that every message from $0$ to $n - 1$
tabs_a.html | B4:safe S10:prob | to a short fingerprint by a hash function, which Sheet 10 introduces, and the fingerprint is padded. <a href="#" onclick="goTab('t4'); return false;">Tab 4</a> shows one reason why the bare formula is not
tabs_a.html | E7.T5 S7:fermat | the exponent may be reduced modulo $\varphi(n)$ (Sheet 7, Theorem 5), and only the owner knows $\varphi(n)$.</li>
tabs_b.html | T2:units | <p>Theorem 2 covers the messages that are coprime to $n$. This
tabs_b.html | T4:every T3:oneprime T5:onetoone T6:crtdec S8:crt | decryption returns every message from $0$ to $n - 1$ (Theorem 4). The proof works modulo each prime separately (Theorem 3) and joins the two results with Sheet 8. Two consequences follow. Different messages have different ciphertexts (Theorem 5), and the owner can decrypt with the two primes separately (Theorem 6). Start by looking at every message of a small key
tabs_b.html | T2:units | <p>Theorem 2 used Euler's theorem, and Euler's theorem speaks
tabs_b.html | E5.T7 S5:inv | every integer is either a multiple of $p$ or a unit (Sheet 5, Theorem 7). There is no third kind, and that makes the next
tabs_b.html | E7.T3 S7:fermat | the statement is $m^p \equiv m \pmod p$, which is Sheet 7, Theorem 3.</p>
tabs_b.html | E7.T2 S7:fermat | $p \nmid m$.</strong> By Fermat's little theorem (Sheet 7, Theorem 2), $m^{p - 1} \equiv 1 \pmod p$. So $$\begin{aligned}
tabs_b.html | S5:inv | unit nor congruent to $0$. It is a zero divisor (Sheet 5): $15 \cdot 11 = 165 \equiv 0 \pmod{55}$. Neither
tabs_b.html | T3:oneprime | 1$, and also $1$ more than a multiple of $q - 1$. Theorem 3 applies twice.</p>
tabs_b.html | E8.T1 T3:oneprime S8:crt | $m^{ed} \equiv m$ modulo $p$ and modulo $q$ with Theorem 3. Then combine the two congruences into one modulo $pq$ with Sheet 8, Theorem 1.</p></div></div>
tabs_b.html | E6.T4 T2:units S6:phi | class="step-body"><p><strong>The exponent.</strong> As in the proof of Theorem 2, $ed = 1 + k\,\varphi(n)$ with an integer $k \ge 0$. Since $\varphi(n) = (p - 1)(q - 1)$ (Sheet 6, Theorem 4), $$ed = 1 + k(p - 1)(q - 1).$$</p></div></div>
tabs_b.html | T3:oneprime | The bracket is an integer that is not negative. Theorem 3 gives $m^{ed} \equiv m \pmod p$.</p></div></div>
tabs_b.html | T3:oneprime | other way: $ed = 1 + \bigl[k(p - 1)\bigr](q - 1)$. Theorem 3 for the prime $q$ gives $m^{ed} \equiv m \pmod q$.</p></div></div>
tabs_b.html | E8.T1 S8:crt | $q$ are different primes, so $\gcd(p, q) = 1$. By Sheet 8, Theorem 1, two numbers that are congruent modulo $p$ and modulo
tabs_b.html | E1.T6 S1:mod | \equiv m^e$, so $c^d \equiv m^{ed} \equiv m \pmod n$ (Sheet 1, Theorem 6). The numbers $c^d \bmod n$ and $m$ both lie from
tabs_b.html | E8.T1 S8:crt | the formula $\varphi(pq) = (p - 1)(q - 1)$, and Sheet 8, Theorem 1. Euler's theorem is not needed. Step 4 is where
tabs_b.html | E6.T3 S6:phi | = 9 = 3 \cdot 3$, with $\varphi(9) = 9 - 3 = 6$ (Sheet 6, Theorem 3). $e = 5$ and $d = 5$, because $5 \cdot 5 = 25 =
tabs_b.html | T2:units | numbers satisfy $ed \equiv 1 \pmod{\varphi(n)}$, so Theorem 2 still holds: the units $1, 2, 4, 5, 7, 8$ come back.
tabs_b.html | E8.T1 S8:crt | "congruent modulo $3$" to "congruent modulo $9$", and Sheet 8, Theorem 1 does not allow that, because $\gcd(3, 3) = 3$. The
tabs_b.html | T4:every | class="gk">Key</span> $n = pq$ with exponents $e$ and $d$ as in Theorem 4. $E(m) = m^e \bmod n$ and $D(c) = c^d \bmod n$,
tabs_b.html | B1:build | table below shows the key $n = 33$, $e = 3$ from tab 1. Its rows marked $c$ contain every number from $0$
tabs_b.html | T4:every | class="gk">Key</span> $D(E(m)) = m$ for every message $m$: this is Theorem 4.</div>
tabs_b.html | T4:every | Suppose $E(m_1) = E(m_2)$. Decrypt both sides. By Theorem 4, $m_1 = D(E(m_1)) = D(E(m_2)) = m_2$.</p></div></div>
tabs_b.html | T4:every | (c^d)^e = c^{de} = c^{ed} \equiv c \pmod n$, by Theorem 4 applied to the integer $c$. Both $E(D(c))$ and $c$
tabs_b.html | E8.T1 S8:crt | odd prime these are three different remainders. By Sheet 8, Theorem 1, $m^e \equiv m \pmod{pq}$ holds exactly when it
tabs_b.html | B4:safe | messages out of $n$ do not matter, and padding (tab 4) keeps them from being sent.</p>
tabs_b.html | S8:crt | <p>The owner knows $p$ and $q$. Sheet 8 previewed a way to use them: compute the message
tabs_b.html | T6:crtdec | small exponents, and combine the two remainders. Theorem 6 names the small exponents to use.</p>
tabs_b.html | T3:oneprime | c^{d_p} \pmod p$, with the same two cases as in Theorem 3. Do the same for $q$. Then the Chinese remainder
tabs_b.html | E8.T2 S8:crt | one such number.</strong> Since $\gcd(p, q) = 1$, Sheet 8, Theorem 2 says that exactly one number from $0$ to $pq - 1$
tabs_b.html | E8.T3 S8:crt | <li>Combine by substitution (Sheet 8, Theorem 3). Write $m = 11 + 43t$. Then $43t \equiv 13 - 11
tabs_b.html | B2:encdec | style="margin-bottom:0;">$m = 1000$, the same answer as in tab 2. The two powers took $3$ and $6$ multiplications
tabs_b.html | T3:oneprime T4:every | messages the proof goes through the two primes (Theorems 3 and 4).</li>
tabs_b.html | E8.T1 S8:crt | modulo $q$ without naming the condition.</strong> Sheet 8, Theorem 1 needs $\gcd(p, q) = 1$. It holds because the primes
tabs_b.html | T6:crtdec | <li><strong>Reducing $d$ modulo $p$ in Theorem 6.</strong> The small exponent is $d \bmod (p - 1)$.
tabs_b.html | T5:onetoone | as $0$, $1$ and $n - 1$. That does not contradict Theorem 5.</li>
tabs_b.html | E8.T1 S8:crt | <li>$\gcd(3, 11) = 1$, so by Sheet 8, Theorem 1, $6^{21} \equiv 6 \pmod{33}$.</li>
tabs_b.html | T7:shared | mistakes give a message or a key away at any size (Theorems 7, 8 and 9). One caution first: the statements here
tabs_b.html | B1:build | the first. Then $\varphi(n)$ and $d$ follow as in tab 1. Finding a prime factor of $n$ is the factoring
tabs_b.html | E6.T9 S6:phi | <tr><td>$\varphi(n)$</td><td>$p$ and $q$</td><td>Sheet 6, Theorem 9. The example below shows the steps.</td></tr>
tabs_b.html | T4:every | <p>By Theorem 4, $a^{161} \equiv a$, and for a unit $a$ this gives
tabs_b.html | S8:crt | 1$, while $34$ is neither $1$ nor $-1 \equiv 54$. Sheet 8 met such numbers modulo $15$: modulo a product of
tabs_b.html | E4.T2 S4:primes | the candidates $2, 3, 4, \ldots$ up to $\sqrt{n}$ (Sheet 4, Theorem 2).</div>
tabs_b.html | S2:gcd | <p>Sheet 2 pointed out a gap: a GCD is cheap at any size, and
tabs_b.html | E7.T9 S7:fermat | owner's work grows slowly with the size of $n$: by Sheet 7, Theorem 9, a power with an exponent of $b$ binary digits takes
tabs_b.html | E4.T7 S4:primes | different primes $ab$ are $1$, $a$, $b$ and $ab$ (Sheet 4, Theorem 7).</div>
tabs_b.html | S2:gcd | class="step-label">Worked example: the two toy keys from Sheet 2</span>
tabs_b.html | B1:build | owner's private exponent can then be computed as in tab 1. The attacker needed only the two public keys.</p></div>
tabs_b.html | S10:prob | number generator, which is one of the subjects of Sheet 10.</p>
tabs_b.html | E1.T6 S1:mod | \equiv b^e$ and $E(ab) \equiv (ab)^e \pmod n$. By Sheet 1, Theorem 6, $$\begin{aligned} E(a) \cdot E(b) & \equiv a^e
tabs_b.html | E8.T6 S8:crt | 1$ with $x \equiv c_i \pmod{n_i}$ for every $i$ (Sheet 8, Theorem 6). Then</p>
tabs_b.html | B5:w | three remainders is $8000 = 20^3$. Example 10 in tab 5 carries out the steps.</p>
tabs_b.html | S8:crt | system of congruences and lies from $0$ to $N - 1$. Sheet 8 says there is only one such number.</p></div></div>
tabs_b.html | E8.T6 S8:crt | range.</strong> The moduli are pairwise coprime, so by Sheet 8, Theorem 6 exactly one number from $0$ to $N - 1$ solves the
tabs_b.html | T7:shared | pairwise coprime, two of them share a prime, and Theorem 7 breaks both keys.</p>
tabs_b.html | T7:shared | number generator, and not used in any other key (Theorem 7).</li>
tabs_b.html | T4:every | is proved is that decryption returns the message (Theorem 4). Security rests on a fact about the present: no
tabs_b.html | T8:products | 42 = 60 \equiv 5 \pmod{55}$, while $E(5) = 25$. Theorem 8 is about products only.</li>
tabs_b.html | T7:shared | with $323 = 17 \cdot 19$ and $221 = 13 \cdot 17$ (Theorem 7). Show the lines of the algorithm, name the GCD,
tabs_b.html | T1:dexists x3 | <span class="step-label" style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 1</span>
tabs_b.html | T1:dexists | remainder is $1$, so $\gcd(11, 192) = 1$ and $d$ exists (Theorem 1).</li>
tabs_b.html | T1:dexists x3 | <span class="step-label" style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 1</span>
tabs_b.html | T1:dexists x3 | <span class="step-label" style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 1</span>
tabs_b.html | T6:crtdec | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 6</span>
tabs_b.html | T3:oneprime T4:every | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorems 3 and 4</span>
tabs_b.html | T3:oneprime | <li>Modulo $7$ (Theorem 3, case 2): $7$ divides $14$, so $14^{901} \equiv
tabs_b.html | T3:oneprime | <li>Modulo $11$ (Theorem 3, case 1): $14 \equiv 3$, and $3^{10} \equiv 1$ by
tabs_b.html | E8.T1 S8:crt | <li>$\gcd(7, 11) = 1$, so by Sheet 8, Theorem 1, $14^{901} \equiv 14 \pmod{77}$.</li>
tabs_b.html | E6.T9 S6:phi | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Sheet 6, Theorem 9</span>
tabs_b.html | T7:shared | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 7</span>
tabs_b.html | T9:broadcast | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 9</span>
tabs_b.html | T9:broadcast | $\gcd(55, 667) = 1$ and $\gcd(51, 667) = 1$. By Theorem 9, the solution $x$ from $0$ to $55 \cdot 51 \cdot
tabs_b.html | E5.T3 S5:inv | $\gcd(137, 667) = 1$, so $137$ can be cancelled (Sheet 5, Theorem 3): $s \equiv 2 \pmod{667}$.</li>
practice.html | S1:mod S8:crt | completes the main line of the series.</strong> Sheets 1 to 8 built modular arithmetic, the Euclidean algorithm,
practice.html | S10:prob | <p style="margin-bottom:0;"><strong>Sheet 10: Probability in Cryptography</strong> is a side
practice.html | S10:prob | likely is it that two messages share a fingerprint? Sheet 10 covers random number generators, hash functions,
fc_data.txt | E6.T4 S6:phi | = 5 \cdot 11$: $\varphi(55) = 4 \cdot 10 = 40$ (Sheet 6, Theorem 4).
fc_data.txt | T1:dexists T2:units S5:inv | lies from $1$ to $\varphi(n) - 1$.</strong> This is Sheet 5, Theorems 1 and 2, for the modulus $\varphi(n)$.
fc_data.txt | S7:fermat | \bmod 55$ computed? ||| <strong>Square and multiply (Sheet 7): square repeatedly, reduce each time, and multiply
fc_data.txt | E7.T9 S7:fermat | <strong>At most $2b - 2$ multiplications modulo $n$ (Sheet 7, Theorem 9).</strong> For $d = 23$, which is $10111$ in binary:
fc_data.txt | E1.T6 S1:mod | below $n^2$, and it does not change the answer (Sheet 1, Theorem 6).</strong> The full power $13^7$ is $62{,}748{,}517$.
fc_data.txt | T4:every | m^{ed}$.</strong> It is the same power as in decryption, so Theorem 4 applies.
fc_data.txt | T2:units | why ||| Which messages does Theorem 2 leave out? ||| <strong>The messages that share a
fc_data.txt | T3:oneprime | why ||| The two cases in the proof of Theorem 3 ||| <strong>If $p \nmid m$, Fermat's little theorem
fc_data.txt | E8.T1 T4:every T3:oneprime S8:crt | why ||| The three steps of the proof of Theorem 4 ||| <strong>$m^{ed} \equiv m$ modulo $p$ by Theorem 3. The same modulo $q$. Then Sheet 8, Theorem 1 combines them, since $\gcd(p, q) = 1$.</strong>
fc_data.txt | E8.T1 T4:every S8:crt | why ||| Where does the proof of Theorem 4 need two different primes? ||| <strong>In the last step: Sheet 8, Theorem 1 needs $\gcd(p, q) = 1$.</strong> For $n = 9$ and
fc_data.txt | E6.T9 S6:phi | and $(p - q)^2 = (p + q)^2 - 4n$.</strong> This is Sheet 6, Theorem 9.
fc_data.txt | S5:inv | pre ||| Sheet 5: when does $a$ have an inverse modulo $n$? ||| <strong>Exactly
fc_data.txt | S3:bez | pre ||| Sheet 3: what does a row of the extended Euclidean table
fc_data.txt | S7:fermat | pre ||| Sheet 7: Fermat's little theorem ||| <strong>If $p$ is prime
fc_data.txt | S7:fermat | pre ||| Sheet 7: Euler's theorem ||| <strong>If $\gcd(a, n) = 1$,
fc_data.txt | E8.T1 S8:crt | pre ||| Sheet 8, Theorem 1: coprime moduli combine ||| <strong>If $\gcd(m,
fc_data.txt | S8:crt | pre ||| Sheet 8: the Chinese remainder theorem for two moduli |||
fc_data.txt | S4:primes | pre ||| Sheet 4: the divisors of a product of two different primes
fc_data.txt | S2:gcd | pre ||| Sheet 2: how fast is Euclid's algorithm? ||| <strong>The
fc_data.txt | E1.T6 S1:mod | pre ||| Sheet 1, Theorem 6: arithmetic with congruences ||| <strong>In a sum
fc_data.txt | S6:phi | pre ||| Sheet 6: how many exponents from $1$ to $\varphi(n)$ are
fc_data.txt | E5.T7 S5:inv | prime, every number is a unit or congruent to $0$ (Sheet 5, Theorem 7).</strong> Both cases are short.
content_data.py | T1:dexists | which exponents $e$ does a private exponent exist (Theorem 1)?",
content_data.py | E5.T1 S5:inv | $\varphi(n)$ exists exactly when $\gcd(e, \varphi(n)) = 1$ (Sheet 5, Theorem 1). Take the running key, with $n = 55$ and $\varphi(n)
content_data.py | T2:units | {"q": r"What does Theorem 2 prove, and with which tool?",
content_data.py | T2:units | "exp": r"Theorem 2 writes $ed = 1 + k\,\varphi(n)$ and uses Euler's
content_data.py | E8.T1 T4:every S8:crt | \pmod{55}$, not $1$. The proof for every message is Theorem 4, which works one prime at a time and joins the two results with Sheet 8, Theorem 1. No theorem on this sheet says that encryption cannot
content_data.py | T4:every | {"q": r"Why does the proof of Theorem 4 work modulo $p$ and modulo $q$ separately?",
content_data.py | T3:oneprime | "exp": r"Modulo a prime $p$ there are two cases (Theorem 3). If $p \nmid m$, Fermat's little theorem gives
content_data.py | E8.T1 S8:crt | "opts": [r"Sheet 8, Theorem 1: coprime moduli combine",
content_data.py | E7.T4 S7:fermat | r"Sheet 7, Theorem 4: Euler's theorem",
content_data.py | E5.T2 S5:inv | r"Sheet 5, Theorem 2: the inverse is unique",
content_data.py | E6.T4 S6:phi | r"Sheet 6, Theorem 4: $\varphi(pq) = (p - 1)(q - 1)$"],
content_data.py | E8.T1 S8:crt | "exp": r"Sheet 8, Theorem 1 says: if $\gcd(p, q) = 1$, two numbers that are
content_data.py | T4:every | 1)$. Euler's theorem is not used in the proof of Theorem 4 at all.",
content_data.py | T5:onetoone | {"q": r"What does Theorem 5 say about encryption with a proper key?",
content_data.py | T4:every | E(m_2)$, decrypting both sides gives $m_1 = m_2$ (Theorem 4). So no two messages share a ciphertext, whether
content_data.py | T7:shared | $n_2$ share one prime. What can an attacker do (Theorem 7)?",
content_data.py | T7:shared | "exp": r"By Theorem 7, $\gcd(p\,q_1, p\,q_2) = p$ when $q_1 \ne q_2$.
content_data.py | S2:gcd | Euclid's algorithm computes a GCD quickly at any size (Sheet 2), and dividing each modulus by $p$ gives its other
content_data.py | B1:build | the primes, both private exponents follow as in tab 1.",
content_data.py | T3:oneprime | "opts": [r"$161 = 1 + 16 \cdot 10$, and Theorem 3 for the prime $11$",
content_data.py | T3:oneprime | "exp": r"Theorem 3 needs the exponent in the form $1 + k(p - 1)$. For
content_data.py | T6:crtdec | {"q": r"Theorem 6 uses the exponents $d \bmod (p - 1)$ and $d \bmod
content_data.py | T8:products | "exp": r"Theorem 8: $E(2) \cdot E(4) \equiv E(8) \pmod{55}$. So $E(8)
content_data.py | T1:dexists | r"$\gcd(9, 72) = 9$, so $9$ has no inverse modulo $72$ (Theorem 1)."},
content_data.py | T3:oneprime T4:every | 1$. The messages that share a factor with $n$ need Theorems 3 and 4."},
content_data.py | T8:products | key $(55, 7)$, $E(3) = 42$ and $E(4) = 49$. Use Theorem 8 to find $E(12)$.",
content_data.py | T7:shared | r"If two RSA moduli have the GCD $1$, the attack of Theorem 7 factors both of them.",
content_data.py | T1:dexists | from $1$ to $f - 1$ has $ed \equiv 1 \pmod f$. (Theorem 1, part A.)",
content_data.py | E5.T1 S5:inv | is an integer $x$ with $ex \equiv 1 \pmod f$.", r"Sheet 5, Theorem 1: an inverse exists because the GCD is $1$."],
content_data.py | E1.T6 S1:mod | a factor may be replaced by a congruent number (Sheet 1, Theorem 6)."],
content_data.py | E5.T2 S5:inv | $ed' \equiv 1$, then $d \equiv d' \pmod f$.", r"Sheet 5, Theorem 2: two inverses of $e$ are congruent."],
content_data.py | T2:units | $\gcd(m, n) = 1$. Then $(m^e)^d \equiv m \pmod n$. (Theorem 2.)",
content_data.py | E7.T4 S7:fermat | [r"$m^{\varphi(n)} \equiv 1 \pmod n$.", r"Euler's theorem (Sheet 7, Theorem 4), because $\gcd(m, n) = 1$."],
content_data.py | E1.T6 S1:mod | n$.", r"Congruent numbers have congruent powers (Sheet 1, Theorem 6)."],
content_data.py | T3:oneprime | - 1)} \equiv m \pmod p$ for every integer $m$. (Theorem 3.)",
content_data.py | E7.T2 S7:fermat | \equiv 1 \pmod p$.", r"Fermat's little theorem (Sheet 7, Theorem 2)."],
content_data.py | E1.T6 S1:mod | 1^k = m \pmod p$.", r"Replace $m^{p - 1}$ by $1$ (Sheet 1, Theorem 6)."],
content_data.py | T4:every | $m$ from $0$ to $n - 1$, where $c = m^e \bmod n$. (Theorem 4.)",
content_data.py | E6.T4 S6:phi | \pmod{\varphi(n)}$, and $\varphi(n) = (p - 1)(q - 1)$ (Sheet 6, Theorem 4)."],
content_data.py | T3:oneprime | 1)\bigr](p - 1)$, so $m^{ed} \equiv m \pmod p$.", r"Theorem 3 for the prime $p$."],
content_data.py | T3:oneprime | 1)\bigr](q - 1)$, so $m^{ed} \equiv m \pmod q$.", r"Theorem 3 for the prime $q$."],
content_data.py | E8.T1 S8:crt | [r"So $m^{ed} \equiv m \pmod{pq}$.", r"Sheet 8, Theorem 1: coprime moduli combine."],
content_data.py | T7:shared | and $n_2 = p\,q_2$. Then $\gcd(n_1, n_2) = p$. (Theorem 7.)",
content_data.py | E4.T7 S4:primes | = p\,q_1$ are $1$, $p$, $q_1$ and $p\,q_1$.", r"Sheet 4, Theorem 7, for a product of two different primes."],
content_data.py | E4.T7 S4:primes | = p\,q_2$ are $1$, $p$, $q_2$ and $p\,q_2$.", r"Sheet 4, Theorem 7 again."],
content_data.py | T1:dexists | ["t1", r"State Theorem 1, and explain why $e$ must be coprime to $\varphi(n)$
content_data.py | T2:units | ["t2", r"Prove Theorem 2 with Euler's theorem, and say which messages it
content_data.py | T3:oneprime | ["t3", r"State and prove Theorem 3 with its two cases."],
content_data.py | T4:every | ["t3", r"Prove Theorem 4, and point to the step that needs two different
app.js | B3:why | p)) + ', and decryption fails for some messages. Tab 3 shows this case.'; return; }
app.js | T1:dexists | shares the factor ' + g + ' with φ(n).</span> By Theorem 1, no d satisfies ' + nw(fmt(e) + ' · d ≡ 1 (mod '
app.js | B3:why | class="no">The two primes must be different.</span> Tab 3 shows what goes wrong when ' + nw('p = q') + '.');
app.js | T1:dexists B1:build | g) + ', so this e has no private exponent</span> (Theorem 1). Build a key in tab 1 first.'); return; }
app.js | B3:why | (c === m ? ' This message is its own ciphertext. Tab 3 explains which messages are.' : '')
app.js | T2:units T4:every B3:why | fmt(m) + ', ' + fmt(n) + ') = ' + fmt(gm)) + ', so Theorem 2 does not cover this message. Theorem 4 in tab 3 does.' : '');
app.js | T2:units T4:every | 'is coprime to φ(n), so the units still come back (Theorem 2). ' : 'is not coprime to φ(n) either. ') + 'The proof of Theorem 4 needs two different primes.' : 'The reason is '
app.js | T1:dexists | + ') = ' + g) + ': this exponent is not allowed (Theorem 1).');
app.js | T5:onetoone | appears exactly once in the rows marked c</span> (Theorem 5). '
app.js | T4:every | a factor with ' + n + ', and they come back too (Theorem 4). ' + plural(F.fixed.length, 'One message is its
app.js | T7:shared | so the two keys share the prime ' + fmt(g) + ' (Theorem 7), and both private exponents can now be computed.'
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
    rest = re.sub(r'fc-title">Theorem \d:|proof-head">Proof of Theorem \d|\|\|\| Theorem \d:|"ref": "tab \d"|# Sheet 9 data', ' ', rest)     # headings, flashcard titles and quiz tags have their own checks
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
FC_THM = {1: 'Theorem 1: when does the private exponent exist?', 2: 'Theorem 2: the short case', 3: 'Theorem 3: one prime at a time', 4: 'Theorem 4: decryption returns every message', 5: 'Theorem 5: encryption is one-to-one',
          6: 'Theorem 6: decrypting one prime at a time', 7: 'Theorem 7: two moduli that share a prime', 8: 'Theorem 8: products pass through', 9: 'Theorem 9: one message under $e$ different moduli'}
A(all(('||| %s |||' % t) in fc for t in FC_THM.values()), 'the theorem flashcards carry the numbers of their theorems')
A(all(re.search(r'\|\|\| Theorem %d: [^|]* \|\|\|' % n_, fc) for n_ in range(1, 10)) and len(re.findall(r'\|\|\| Theorem \d:', fc)) == 9, 'one flashcard is titled with each theorem, and no other card is titled with a theorem number')
# other sheets' facts quoted without a theorem number: the words are in that sheet (checked when its source sits beside this folder)
EXT_WORDS = {
    '2': ["factoring slows down very quickly, and Euclid's algorithm does not", '$n_1 = 8633$ and $n_2 = 7387$'],
    '4': ['Large primes are rare but not hard to find', 'There are infinitely many primes'],
    '5': ['$\\mathrm{A} = 0, \\mathrm{B} = 1, \\ldots, \\mathrm{Z} = 25$', '$E(x) = 7x + 3 \\bmod 26$', 'Encrypt MOD', 'a zero divisor modulo'],
    '6': ['Theorem 4: $\\varphi(pq) = (p - 1)(q - 1)$'],
    '7': ['The prime tests used in practice'],
    '8': ['Many RSA programs decrypt this way', 'Four square roots of $1$ modulo $15$'],
}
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


# ───────── 10f. dated facts and sources, as read for this build (2026-12-17 and 18); each is on the educator review list ─────────
said(body_top, 'a public-key cryptosystem that Ron Rivest, Adi Shamir and Leonard Adleman described in 1977.')
said(body_top, 'In 2012, researchers found keys in use on the internet that shared a prime with another key, because the primes had been generated with poor randomness.')
_ta = ' '.join(re.sub(r'<[^>]+>', ' ', tabs_a).split()); _tb = ' '.join(re.sub(r'<[^>]+>', ' ', tabs_b).split())
said(_ta, 'Whitfield Diffie and Martin Hellman described this idea in print in 1976.')
said(_ta, 'The first published system that carries it out for encryption came in 1977 from Ron Rivest, Adi Shamir and Leonard Adleman at MIT, and it is known by their initials.')
said(_ta, 'Clifford Cocks had found an equivalent system in 1973 at GCHQ, the British signals intelligence agency. His work was kept secret until 1997.')
said(_tb, 'As of late 2026, the largest RSA challenge numbers factored in public have $270$ decimal digits, which is about $896$ binary digits, and each took a large computing effort.')
said(_tb, 'In 1994 Peter Shor described a method that would factor quickly on a large quantum computer.')
said(_tb, 'NIST, the United States standards institute, has published a timeline that deprecates RSA after 2030 and disallows it after 2035.')
said(_tb, 'In 2012, researchers collected millions of RSA public keys from the internet and computed GCDs among them.')
said(_tb, '(Heninger, Durumeric, Wustrow and Halderman, "Mining Your Ps and Qs," USENIX Security Symposium, 2012.')
A(1973 < 1976 < 1977 < 1994 < 1997 < 2012 < 2026 < 2030 < 2035, 'the years of the history notes are in order')

# ───────── 11. cross-references ─────────
SHEET_THEOREMS = {1: 6, 2: 6, 3: 7, 4: 9, 5: 9, 6: 9, 7: 9, 8: 9}   # how many theorems Sheets 1 to 8 have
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
A('SHEET 9 OF 10' in body_top and body_top.count('class="rm-chip') == 10 and body_top.count('rm-chip here') == 1 and '<span class="rm-chip here"><b>9</b>' in body_top, 'the header says Sheet 9 of 10 and the roadmap has ten chips, with chip 9 marked')
A('<strong>Sheet 10: Probability in Cryptography</strong>' in practice, 'the next sheet is named in "What comes next"')
# the label above each worked example names the theorem its solution uses
EX_LABEL = {1: 'Theorem 1', 2: 'Theorem 1', 3: 'Theorem 1', 4: 'Encryption', 5: 'Decryption', 6: 'Theorem 6', 7: 'Theorems 3 and 4', 8: 'Sheet 6, Theorem 9', 9: 'Theorem 7', 10: 'Theorem 9'}
# the method each label promises is the one its solution uses: the words that show it
EX_USES = {1: ['so $\\gcd(11, 192) = 1$ and $d$ exists (Theorem 1)', 'which lies from $1$ to $191$'],
           2: ['is negative, so add the modulus: $d = -7 + 60 = 53$'],
           3: ['An exponent is allowed exactly when it is coprime to $60$'],
           4: ['Wanted: $c = 30^{17} \\bmod 77$.', 'Only the rows for $1$ and $16$ are used.'],
           5: ['Wanted: $m = 46^{53} \\bmod 77$.', 'Multiply the used rows modulo $77$'],
           6: ['$d_p = 53 \\bmod 6 = 5$ and $d_q = 53 \\bmod 10 = 3$', 'Combine: $m = 2 + 7t$'],
           7: ['Modulo $7$ (Theorem 3, case 2)', 'Modulo $11$ (Theorem 3, case 1)', 'so by Sheet 8, Theorem 1, $14^{901} \\equiv 14 \\pmod{77}$'],
           8: ['$p + q = n - \\varphi(n) + 1 = 3649 - 3520 + 1 = 130$', '$(p - q)^2 = (p + q)^2 - 4n'],
           9: ['So $\\gcd(4331, 4087) = 61$, which is a prime.', 'The attacker used only the two public keys.'],
           10: ['The moduli are pairwise coprime', 'By Theorem 9, the solution $x$ from $0$ to $55 \\cdot 51 \\cdot 667 - 1$ is $m^3$ itself.']}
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
A((tabs_a + tabs_b).count('status-pill ') == 9 and body_top.count('status-pill proved">proved<') == 1 and len(re.findall(r'status-pill \w+">not proved here<', body_top)) == 1, 'nine theorems, nine "proved below" pills, and the two pills of the roadmap legend')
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
KIT_COUNTS = {'keys': 31,
              'key rows': 72,
              'key notes': 10,
              'keys left as sentences': 3,
              'links': 43,
              'links to other sheets': 55,
              'citations left as text': 28,
              'statements stored': 23,
              'chains stacked': 12}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=9)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))

# ───────── 12. reviewed numbers: nothing with a number in it changes without a new reading ─────────
# Sections 1 to 11 test what can be computed. What is left (a general statement such as n >= 2, a number in running
# text, a quiz distractor) was read by a person. This section records, unit by unit, a fingerprint of every statement
# and every plain-text number, in reviewed_numbers.txt. If a unit's fingerprint changes, the check fails and names the
# unit: reread it, then run "python3 -B verify.py --pin" to record the new state. NT9_NO_PINS=1 skips this section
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
elif not os.environ.get('NT9_NO_PINS'):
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
