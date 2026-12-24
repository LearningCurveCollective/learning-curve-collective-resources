#!/usr/bin/env python3
"""Check the mathematics in Number Theory 6: Euler's Totient Function.

0. The generated parts (body_top.html, tabs_a.html, tabs_b.html) match what build_parts.py makes from the templates.
1. Structured data: every drill answer is recomputed from its numbers (totients by counting, one number at a time);
   proof-builder orders are exactly the orders the dependency tables below allow.
2. Scanner: every statement inside $...$ anywhere in the sheet is read. Each side of a chain that is purely numeric is
   evaluated, and the numeric sides must agree: \\varphi(36) = 36 - 18 - 12 + 6 = 12, \\varphi(4) \\cdot \\varphi(9) = 2 \\cdot 6,
   72 \\cdot \\frac{1}{2} \\cdot \\frac{2}{3} = 24, \\varphi\\left(\\frac{48}{4}\\right) = \\varphi(12) = 4, \\gcd(4, 6) = 2,
   3^4 = 81 \\equiv 1 \\pmod{10}, 221 - \\sqrt{221} \\approx 206.1. \\varphi(n) is found by counting the numbers from 1 to n
   that are coprime to n. A congruence with no \\pmod takes its modulus from the nearest "modulo $n$" in the same unit of
   text. A purely numeric statement the scanner cannot read is reported, so nothing numeric is skipped silently.
3. Division lines (none are expected in this sheet; any that appears is checked).
4. Tables: the table of first values, the rows of phi(n) for n from 1 to 60, the tables of prime powers, the table
   sorted by GCD, the table of fractions, and the hand-written tables are rebuilt cell by cell.
5. Lists: every list of three or more numbers is recognised (the numbers coprime to n, the numbers that share a factor
   with n, the divisors of n, the numbers with a given GCD, the totients of the divisors, primes in a range, equally
   spaced numbers, a list named in the reviewed set) or reported.
6. Sentences that call a number prime, composite, odd, even or coprime to another, that list the divisors, the prime
   factors or the coprime numbers of n; pairs {a, n - a}; quadratic equations and their roots; quiz keys; theorems and
   stated facts by brute force; cheat-sheet figure labels; sentences tied to computed values; label numbering; numbered
   references; cross-references; fingerprints of every unit.
Usage: python3 -B verify.py            (exit code 1 on any failure)
       python3 -B verify.py --leftover  (also list the statements with numbers that no check evaluates)
       python3 -B verify.py --pin       (record the fingerprints after a full reading)
Set NT6_SKIP_SYNC=1 to skip step 0 (used by the planted-error tests, which change the generated parts on purpose).
NT6_FAST=1 skips the brute-force theorem checks, NT6_NO_PINS=1 skips the fingerprints."""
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

# ───────── number helpers (written separately from nt6.py and from the page's JavaScript; brute force wherever it is cheap) ─────────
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
    """The numbers from 1 to n that are coprime to n."""
    return [a for a in range(1, n + 1) if g(a, n) == 1]
def shr(n):
    """The numbers from 1 to n that share a factor with n."""
    return [a for a in range(1, n + 1) if g(a, n) > 1]
def divs(n):
    return [d for d in range(1, n + 1) if n % d == 0]
def pfs(n):
    """The prime factors of n, by testing every prime up to n."""
    return [p for p in range(2, n + 1) if n % p == 0 and is_prime(p)]
def fz(n):
    """[(p, e), ...]: the prime-power form of n."""
    out = []
    for p in pfs(n):
        e = 0
        while n % p ** (e + 1) == 0:
            e += 1
        out.append((p, e))
    return out
def wg(d, n):
    """The numbers a from 1 to n with gcd(a, n) = d."""
    return [a for a in range(1, n + 1) if g(a, n) == d]
def inv(a, n):
    """The inverse of a modulo n from 0 to n - 1, by trying every class; None when there is none."""
    if n < 1:
        return None
    for x in range(n):
        if (a * x - 1) % n == 0:
            return x
    return None
def zdivs(n):
    return [a for a in range(1, n) if any((a * b) % n == 0 for b in range(1, n))]
def sep(n):
    s = '{:,}'.format(abs(n)).replace(',', '{,}') if abs(n) >= 10000 else str(abs(n))
    return ('-' if n < 0 else '') + s
def pft(n):
    """The prime-power form as printed inside math: 2^2 \\cdot 3 \\cdot 5."""
    return ' \\cdot '.join(('%d^%d' % (p, e) if e < 10 else '%d^{%d}' % (p, e)) if e > 1 else str(p) for p, e in fz(n))
J = lambda L: ', '.join(map(str, L))
def AND(L):
    """$2$, $3$ and $5$ as the text prints a short list."""
    L = ['$%s$' % v for v in L]
    return L[0] if len(L) == 1 else ', '.join(L[:-1]) + ' and ' + L[-1]

# ───────── 0. generated parts are up to date ─────────
if not os.environ.get('NT6_SKIP_SYNC'):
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
def phi_parts(n):
    """\\varphi(2) \\cdot \\varphi(9) \\cdot \\varphi(5) = 1 \\cdot 6 \\cdot 4 for the prime powers of n, in increasing order of the prime."""
    parts = [p ** e for p, e in fz(n)]
    return ' \\cdot '.join('\\varphi(%d)' % m for m in parts) + ' = ' + ' \\cdot '.join(str(phi(m)) for m in parts)
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k, typ, q, sol = d['kind'], d['type'], d['q'], d['sol']
    A(typ in ('num', 'pair', 'tf') and (typ != 'tf' or isinstance(d['ans'], bool)) and (typ != 'pair' or (len(d['ans']) == 2 and len(d['labels']) == 2)), lab + ': type and answer shape')
    A(typ == 'tf' or k in C.DRILL_HINT, lab + ': a hint exists for this kind')
    ver = VERIFIED_DRILL.setdefault(i + 1, set())
    if k == 'phi':
        n = d['n']; f_ = fz(n); v = phi(n)
        A(typ == 'num' and d['ans'] == v and q == 'What is $\\varphi(%d)$?' % n, lab)
        if len(f_) == 1 and f_[0][1] == 1:
            A('$%d$ is prime, so by Theorem 2, $\\varphi(%d) = %d - 1 = %d$' % (n, n, n, v) in sol, lab + ': the solution uses Theorem 2 for a prime')
        elif len(f_) == 1:
            p, e = f_[0]
            A('$%d = %d^%d$. By Theorem 3, $\\varphi(%d) = %d - %d = %d$' % (n, p, e, n, n, n // p, v) in sol, lab + ': the solution uses Theorem 3 for a prime power')
            ver.update([p, e, n // p])
        elif len(f_) == 2 and f_[0][1] == f_[1][1] == 1:
            p, q_ = f_[0][0], f_[1][0]
            A('$%d = %d \\cdot %d$. By Theorem 4, $\\varphi(%d) = %d \\cdot %d = %d$' % (n, p, q_, n, p - 1, q_ - 1, v) in sol, lab + ': the solution uses Theorem 4 for two primes')
            ver.update([p, q_, p - 1, q_ - 1])
        elif len(f_) == 2:
            p, q_ = f_[0][0], f_[1][0]
            A('$%d = %s$. By Theorem 5, $\\varphi(%d) = %d - %d - %d + %d = %d$' % (n, pft(n), n, n, n // p, n // q_, n // (p * q_), v) in sol, lab + ': the solution uses the count of Theorem 5')
            ver.update([p, q_, n // p, n // q_, n // (p * q_)])
        else:
            A('$%d = %s$. By the formula, $\\varphi(%d) = %s = %d$' % (n, pft(n), n, phi_parts(n), v) in sol, lab + ': the solution multiplies the totients of the prime powers')
            ver.update([p ** e for p, e in f_] + [phi(p ** e) for p, e in f_])
        ver.update([n, v])
    elif k == 'coprime':
        a, n = d['a'], d['n']
        A(typ == 'tf' and d['ans'] == (g(a, n) == 1) and q == 'The number $%d$ is coprime to $%d$.' % (a, n), lab)
        A('$\\gcd(%d, %d) = %d$' % (a, n, g(a, n)) in sol and 'Theorem 1' in sol, lab + ': the solution prints the GCD and names Theorem 1')
        if g(a, n) == 1:
            A('The prime factors of $%d$ are %s' % (n, AND(pfs(n))) in sol and all(a % p for p in pfs(n)), lab + ': the solution names the prime factors of n')
        else:
            sp = [p for p in pfs(n) if a % p == 0]
            A('the prime factor $%d$ of $%d$ divides $%d$' % (sp[0], n, a) in sol and '$%d = %s$' % (n, pft(n)) in sol and '$%d = %s$' % (a, pft(a)) in sol, lab + ': the solution names the shared prime factor')
        ver.update([a, n, g(a, n)] + pfs(n))
    elif k == 'struck':
        n = d['n']; v = n - phi(n)
        A(typ == 'num' and d['ans'] == v == len(shr(n)) and q == 'How many numbers from $1$ to $%d$ are not coprime to $%d$?' % (n, n), lab)
        A('$\\varphi(%d) = ' % n in sol and '= %d$' % phi(n) in sol and 'The other $%d - %d = %d$ numbers share a factor with $%d$' % (n, phi(n), v, n) in sol, lab + ': the solution prints the totient and the subtraction')
        ver.update([n, phi(n), v])
    elif k == 'zdcount':
        n = d['n']; Z = zdivs(n)
        A(typ == 'num' and d['ans'] == len(Z) == n - 1 - phi(n) and q == 'How many zero divisors are there modulo $%d$?' % n, lab)
        A('so $%d$ of the $%d$ nonzero classes are units. The other $%d - %d = %d$ are zero divisors: $%s$' % (phi(n), n - 1, n - 1, phi(n), len(Z), J(Z)) in sol, lab + ': the solution prints the count and the list of zero divisors')
        ver.update([n, n - 1, phi(n), len(Z)] + Z)
    elif k == 'mult':
        m, n = d['m'], d['n']
        A(typ == 'tf' and d['ans'] == (phi(m) * phi(n) == phi(m * n)) and q == '$\\varphi(%d) \\cdot \\varphi(%d) = \\varphi(%d)$.' % (m, n, m * n), lab)
        A('$\\gcd(%d, %d) = %d$' % (m, n, g(m, n)) in sol, lab + ': the solution prints the GCD of the parts')
        if g(m, n) > 1:
            A(d['ans'] is False and '$\\varphi(%d) \\cdot \\varphi(%d) = %d \\cdot %d = %d$, and $\\varphi(%d) = %d$' % (m, n, phi(m), phi(n), phi(m) * phi(n), m * n, phi(m * n)) in sol, lab + ': the solution prints both values')
        else:
            A(d['ans'] is True and len(fz(m * n)) == 2 and 'Theorem 5' in sol and '$%d = %s$' % (m * n, pft(m * n)) in sol, lab + ': Theorem 5 covers a product with two prime factors')
        ver.update([m, n, m * n, g(m, n), phi(m), phi(n), phi(m * n), phi(m) * phi(n)])
    elif k == 'psq':
        A(typ == 'tf' and d['ans'] is False and q == 'For every prime $p$, $\\varphi(p^2) = (p - 1)^2$.' and all(phi(p * p) == p * (p - 1) != (p - 1) ** 2 for p in PRIMES[:12]), lab + ': phi(p^2) = p(p - 1), never (p - 1)^2')
        A('For $p = 3$: $\\varphi(9) = %d$, and $(3 - 1)^2 = %d$' % (phi(9), (3 - 1) ** 2) in sol, lab + ': the solution prints the counterexample')
        ver.update([3, 9, phi(9), 4])
    elif k == 'even':
        A(typ == 'tf' and d['ans'] is True and q == '$\\varphi(n)$ is even for every $n \\ge 3$.' and all(phi(n) % 2 == 0 for n in range(3, 400)) and phi(1) == phi(2) == 1, lab + ': phi(n) is even from 3 to 399, and odd for 1 and 2')
        A('The only odd values are $\\varphi(1) = 1$ and $\\varphi(2) = 1$' in sol and 'Theorem 6' in sol, lab + ': the solution names the exceptions')
    elif k == 'withgcd':
        dd, n = d['d'], d['n']; L = wg(dd, n)
        A(typ == 'num' and n % dd == 0 and d['ans'] == len(L) == phi(n // dd) and q == 'How many numbers $a$ from $1$ to $%d$ have $\\gcd(a, %d) = %d$?' % (n, n, dd), lab)
        A('By Theorem 7 the count is $\\varphi\\left(\\frac{%d}{%d}\\right) = \\varphi(%d) = %d$' % (n, dd, n // dd, len(L)) in sol and (('The numbers are $%d$ and $%d$' % tuple(L)) if len(L) == 2 else ': $%s$' % J(L)) in sol, lab + ': the solution prints the count and the numbers')
        ver.update([dd, n, n // dd, len(L)] + L)
    elif k == 'gausssum':
        n = d['n']; D = divs(n)
        A(typ == 'num' and d['ans'] == n == sum(phi(x) for x in D) and q == 'What is $%s$?' % ' + '.join('\\varphi(%d)' % x for x in D), lab)
        A('The numbers $%s$ are all the divisors of $%d$, so by Theorem 8 the sum is $%d$. Directly: $%s = %d$' % (J(D), n, n, ' + '.join(str(phi(x)) for x in D), n) in sol, lab + ': the solution lists the divisors and the sum')
        ver.update([n] + D + [phi(x) for x in D])
    elif k == 'frac':
        n = d['n']
        A(typ == 'num' and d['ans'] == phi(n) == sum(1 for a in range(1, n + 1) if F(a, n).denominator == n) and q == 'How many of the fractions $\\frac{1}{%d}, \\frac{2}{%d}, \\ldots, \\frac{%d}{%d}$ are in lowest terms?' % (n, n, n, n), lab)
        A('so the count is $\\varphi(%d) = %s = %d$. The numerators are $%s$' % (n, ' \\cdot '.join(str(phi(p ** e)) for p, e in fz(n)), phi(n), J(cop(n))) in sol, lab + ': the solution prints the totient and the numerators')
        ver.update([n, phi(n)] + cop(n))
    elif k == 'pqsum':
        n, t = d['n'], d['phi']; p, q_ = d['ans']
        s_ = n - t + 1; disc = s_ * s_ - 4 * n; rt = math.isqrt(disc)
        A(typ == 'pair' and p < q_ and is_prime(p) and is_prime(q_) and p * q_ == n and (p - 1) * (q_ - 1) == t == phi(n) and p + q_ == s_ and rt * rt == disc and [(s_ - rt) // 2, (s_ + rt) // 2] == [p, q_]
          and q == 'The number $%d$ is a product of two different primes, and $\\varphi(%d) = %d$. Find the two primes.' % (n, n, t) and d['labels'] == ['smaller', 'larger'], lab)
        A('By Theorem 9, $p + q = %d - %d + 1 = %d$. Solve $x^2 - %dx + %d = 0$: $%d^2 - 4 \\cdot %d = %d - %d = %d$, so $x = \\frac{%d \\pm %d}{2}$, that is, $%d$ or $%d$. Check: $%d \\cdot %d = %d$ and $%d \\cdot %d = %d$'
          % (n, t, s_, s_, n, s_, n, s_ * s_, 4 * n, disc, s_, rt, p, q_, p, q_, n, p - 1, q_ - 1, t) in sol, lab + ': the solution prints the sum, the quadratic, its roots and the check')
        ver.update([n, t, s_, disc, rt, p, q_, s_ * s_, 4 * n, p - 1, q_ - 1])
    else:
        A(False, lab + ': unknown drill kind ' + k)
A(len(C.DRILL) == 20 and 'All 20' in practice and 'Twenty prompts' in practice, 'twenty drill items, as the drill tab says')
A(sorted(set(d['kind'] for d in C.DRILL if d['type'] != 'tf')) == sorted(C.DRILL_HINT), 'the hints are for exactly the drill kinds that take a number')
# proof builder: the accepted orders are exactly the orders in which every line comes after the lines it depends on
# A proof with two directions is accepted with either direction first, but not interleaved (the builder's note says
# "finish one direction before starting the other"): its spec is the two blocks and the closing lines.
DEPS = {
    'Proof 1': ([0, 1], [2, 3, 4], [5]),
    'Proof 2': {1: [0], 3: [1, 2], 4: [3]},
    'Proof 3': {3: [2], 4: [0, 1, 3], 5: [4]},
    'Proof 4': {1: [0], 2: [1], 3: [2], 4: [3], 5: [4]},
    'Proof 5': {1: [0], 3: [1, 2], 4: [2], 5: [3, 4]},
}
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

def py(expr):
    """LaTeX numeric expression -> Python expression over Fractions, or None if it is not purely numeric."""
    e = expr.strip()
    e = e.replace('{,}', '').replace('\\,', '').replace('\\;', ' ').replace('\\!', '').replace('\\ ', ' ')
    e = re.sub(r'\\(?:left|right|bigl|bigr|big|Big)(?![a-zA-Z])', '', e)
    e = re.sub(r'\\cdot(?![a-zA-Z])|\\times(?![a-zA-Z])', '*', e)
    e = re.sub(r'\\div(?![a-zA-Z])', '/', e)
    e = re.sub(r'\\bmod(?![a-zA-Z])', '%', e)
    for _ in range(3):
        e = re.sub(r'\\d?frac\{([^{}]+)\}\{([^{}]+)\}', r'((\1)/(\2))', e)
    e = re.sub(r'\|(-?\d+)\|', lambda m: str(abs(int(m.group(1)))), e)
    def fn(m):
        try:
            return str(FN[m.group(1)](int(m.group(2)), int(m.group(3))))
        except ValueError:
            return m.group(0)
    e = re.sub(r'(GCD|LCM|MIN|MAX)\[(-?\d+)\|(-?\d+)\]', fn, e)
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
    if any(int(x) > 4000 for x in re.findall(r'\^\{(\d+)\}', e)):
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
            out += e[i:j] + str(phi(int(v)))
        else:
            out += e[i:k + 1]
        i = k + 1
def _val_plain(s):
    t = s.replace('{,}', '').replace('\\cdot', '*').strip()
    t = re.sub(r'\^\{(\d+)\}', r'**\1', t); t = re.sub(r'\^(\d)', r'**\1', t)
    if not re.fullmatch(r'[0-9+*() ]+', t):
        return None
    try:
        return F(eval(t, {'__builtins__': {}}))
    except Exception:
        return None
def val(expr):
    e = py(expr)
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
    return re.search(r'[A-Za-z]', re.sub(r'\\[a-zA-Z]+|GCD|LCM|MIN|MAX|NOINV', '', stmt)) is not None

# Statements printed false on purpose (outside the quiz distractors and the false drill statements): none in this sheet.
INTENDED_FALSE = set()
MODCTX = re.compile(r'[Mm]odulo \$(\d+)\$|\\pmod\s*\{?(\d+)\}?|\\bmod\s*\{?(\d+)\}?|\(mod (\d+)\)|modulo (\d+)\b')
def nearest_mod(text, start, end, window=320):
    """The modulus named closest to the segment text[start:end], by "modulo $n$", \\pmod{n}, \\bmod n or (mod n), measured
    from the segment's own ends; a phrase right after the segment ("$3^{-1} = 7$ modulo $10$") wins a tie. None when there is none nearby."""
    best = None
    for mm in MODCTX.finditer(text, max(0, start - window), min(len(text), end + window)):
        d = (mm.start() - end, 0) if mm.start() >= end else ((start - mm.end(), 1) if mm.end() <= start else (0, 0))
        if best is None or d < best[0]:
            best = (d, int(next(v for v in mm.groups() if v)))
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
    vals = [val(p) for p in side.split('=')]
    nums = [v for v in vals if v is not None]
    if not nums:
        return None
    if any(v != nums[0] for v in nums):
        return False
    return nums[0]

scanned, unparsed, leftover, modctx_used = 0, [], [], 0
def evaluate(stmt, modctx=None):
    """True / False when the statement could be checked, None when it has nothing numeric to compare.
    modctx: the modulus named near the statement, used when the statement has no \\pmod of its own."""
    global modctx_used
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

# A product written with exponents is read as a prime-power form, so its bases have to be primes (60 = 2^2 * 3 * 5).
# The same holds for a statement of the shape N = b^k, such as 81 = 3^4: this sheet calls such an N a prime power.
POWER_PRODUCT_OK = set()
ONE_POWER = re.compile(r'\d+ = (\d+)(?:\^\d|\^\{\d+\})')
power_products = 0
def power_check(stmt, where):
    global power_products
    if '=' not in stmt or '\\mid' in stmt or '\\nmid' in stmt or '\\equiv' in stmt:
        return
    norm = re.sub(r'\s+', ' ', stmt.replace('\\cdot', '*')).strip()
    one = ONE_POWER.fullmatch(stmt.strip())
    if one:
        power_products += 1
        A(is_prime(int(one.group(1))) or norm in POWER_PRODUCT_OK, '%s: a number is written as a power of a base that is not prime  $%s$' % (where, stmt))
        return
    for side in REL.split(stmt)[0::2]:
        toks = [t.strip() for t in side.split('\\cdot')]
        if len(toks) < 2 or not all(re.fullmatch(r'\d+(?:\^\d|\^\{\d+\})?', t) for t in toks) or not any('^' in t for t in toks):
            continue
        power_products += 1
        bases = [int(re.match(r'\d+', t).group(0)) for t in toks]
        A(all(is_prime(b) for b in bases) or norm in POWER_PRODUCT_OK, '%s: a product with exponents has a base that is not prime  $%s$' % (where, stmt))

def prep(text):
    # a formula that continues in the next one ("$...$ $= ...$", cut by hand or by a line break so that it can wrap) is read as one
    return re.sub(r'\$(?:<br>| )\$(?==)', ' ', text)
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
            if ok is None:
                if not letters(stmt) and (REL.search(stmt) or '\\mid' in stmt or '\\nmid' in stmt or '\\equiv' in stmt):
                    unparsed.append('%s: numeric statement not evaluated  $%s$' % (where, stmt))
                else:
                    leftover.append((where, stmt))
                continue
            scanned += 1
            A(ok or stmt in INTENDED_FALSE, '%s: false statement  $%s$' % (where, stmt))
            if ok:
                power_check(stmt, where)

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
A(power_products >= 40, 'only %d prime-power forms were checked for prime bases (expected at least 40)' % power_products)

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
PHI_OK = set()
def phi_ok(unit, nums, why):
    """A totient that is named without an equation for its value in the same unit: its value is checked by the check
    that calls this (a rebuilt table, a quiz key, a sentence read in section 6d), or the remark needs no value."""
    PHI_OK.update((unit, n_) for n_ in nums)
for i in VERIFIED_DRILL:
    ver('drill %d' % i).update(VERIFIED_DRILL[i])

# ───────── 3. division lines ─────────
# (No such line is expected in this sheet.) Every printed line A = q(B) + r must be a division line (0 <= r < B). Within one unit, consecutive lines that chain
# (the next line divides B by r) are one run of Euclid's algorithm, and a run has to end at remainder 0 or 1 (the
# sheet runs Euclid on coprime pairs, or prints the full run down to 0).
LINE = re.compile(r'(?<![\d(])(\d[\d{},]*) (?:&amp;)?= (\d[\d{},]*)\((\d+)\) \+ (\d+)(?![\d(])')
def num(s):
    return int(s.replace('{,}', ''))
all_lines, runs = 0, 0
for label, text in UNITS:
    lines = []
    for mm in LINE.finditer(text):
        X, q, Y, r = (num(v) for v in mm.groups())
        all_lines += 1
        lab = '%s: line %d = %d(%d) + %d' % (label, X, q, Y, r)
        A(X == q * Y + r, lab + ' arithmetic')
        A(0 <= r < Y, lab + ': the remainder is not smaller than the divisor')
        lines.append((X, Y, r))
        ver(label).update([X, q, Y, r])
    run = []
    for ln in lines + [None]:
        if ln and run and (run[-1][1], run[-1][2]) == (ln[0], ln[1]):
            run.append(ln); continue
        if len(run) >= 2:
            runs += 1
            A(run[-1][2] in (0, 1), '%s: a run of Euclid lines stops at remainder %d: %s' % (label, run[-1][2], run))
        run = [ln] if ln else []
A(all_lines == 0, 'this sheet prints no division lines A = q(B) + r, and %d were found: check them and update this count' % all_lines)


# ───────── 4. tables ─────────
def rows_of(table_html):
    return [re.findall(r'<td[^>]*>(.*?)</td>', r, flags=re.S) for r in re.findall(r'<tr[^>]*>(.*?)</tr>', table_html, flags=re.S)][1:]
def cells(table_html):
    """Every row as a list of (tag, class, text) for th and td."""
    return [re.findall(r'<(th|td)(?: class="([^"]*)")?[^>]*>(.*?)</\1>', r, flags=re.S) for r in re.findall(r'<tr[^>]*>(.*?)</tr>', table_html, flags=re.S)]
def nums_in(rows):
    return [int(v) for r_ in rows for c_ in r_ for v in re.findall(r'\d+', c_.replace('{,}', ''))]
def phi_parts_row(n):
    return '$%s$' % phi_parts(n)
def shares_row(n):
    return '$%d \\cdot %s = %d$' % (n, ' \\cdot '.join('\\frac{%d}{%d}' % (p - 1, p) for p in pfs(n)), phi(n))
tables_rebuilt, pv_seen, pow_seen = 0, [], []
for label, text in UNITS:
    # 4a. the values of phi in blocks of ten (tab 1): a prime n has a shaded value
    for mm in re.finditer(r'<table class="op-table row pv" aria-label="phi of n for n from (\d+) to (\d+)">(.*?)</table>', text, flags=re.S):
        a, b, body = int(mm.group(1)), int(mm.group(2)), mm.group(3)
        want = [[('th', 'corner', '$n$')] + [('th', '', str(n)) for n in range(a, b + 1)],
                [('th', 'corner', '$\\varphi(n)$')] + [('td', 'one' if is_prime(n) else '', str(phi(n))) for n in range(a, b + 1)]]
        A(cells(body) == want and b == a + 9, '%s: the row of phi(n) for n from %d to %d is not the computed row' % (label, a, b))
        tables_rebuilt += 1; pv_seen.append((a, b))
        ver(label).update(list(range(a, b + 1)) + [phi(n) for n in range(a, b + 1)])
    for mm in re.finditer(r'<table class="cmp">(.*?)</table>', text, flags=re.S):
        body = mm.group(1); head = re.findall(r'<th>(.*?)</th>', body); rows = rows_of(body)
        if head == ['$n$', 'Numbers from $1$ to $n$ that are coprime to $n$', '$\\varphi(n)$']:      # 4b. the first values
            want = [['$%d$' % n, '$%s$' % J(cop(n)), '$%d$' % phi(n)] for n in range(1, len(rows) + 1)]
            A(rows == want and len(rows) == 12, '%s: the table of the numbers coprime to n for n from 1 to 12 is not the computed table' % label)
            tables_rebuilt += 1; ver(label).update(nums_in(want))
        elif head[:1] == ['$k$'] and len(head) == 4:                                                   # 4c. powers of a prime
            p = int(re.fullmatch(r'\$(\d+)\^k\$', head[1]).group(1))
            want = [['$%d$' % k, '$%s$' % sep(p ** k), '$%s$' % sep(p ** (k - 1)), '$%s - %s = %s$' % (sep(p ** k), sep(p ** (k - 1)), sep(phi(p ** k)))] for k in range(1, len(rows) + 1)]
            A(is_prime(p) and head == ['$k$', '$%d^k$' % p, 'Multiples of $%d$ from $1$ to $%d^k$' % (p, p), '$\\varphi(%d^k)$' % p] and rows == want
              and all(len([m for m in range(1, p ** k + 1) if m % p == 0]) == p ** (k - 1) for k in range(1, len(rows) + 1)), '%s: the table of the powers of %d is not the computed table' % (label, p))
            tables_rebuilt += 1; pow_seen.append((p, len(rows))); ver(label).update(nums_in(want) + [p])
            A(re.search(r'<strong>Powers of \$%d\$\.</strong></p>\s*<div class="tbl-wrap">\s*$' % p, text[:mm.start()]) is not None, '%s: the caption above the table of the powers of %d names another number' % (label, p))
        elif head[:1] == ['$d$'] and len(head) == 4:                                                   # 4d. sorted by the GCD
            n = int(re.search(r'\\gcd\(a, (\d+)\) = d', head[1]).group(1))
            want = [['$%d$' % d, '$%s$' % J(wg(d, n)), '$%d$' % len(wg(d, n)), '$\\varphi(%d) = %d$' % (n // d, phi(n // d))] for d in divs(n)]
            A(head == ['$d$', 'Numbers $a$ from $1$ to $%d$ with $\\gcd(a, %d) = d$' % (n, n), 'How many', '$\\varphi(%d / d)$' % n] and rows == want
              and all(len(wg(d, n)) == phi(n // d) for d in divs(n)) and sorted(a for d in divs(n) for a in wg(d, n)) == list(range(1, n + 1)), '%s: the table sorted by the GCD with %d is not the computed table' % (label, n))
            tables_rebuilt += 1; ver(label).update(nums_in(want) + [n])
        elif head[:1] == ['Denominator $d$ in lowest terms']:                                          # 4e. fractions in lowest terms
            n = int(re.search(r'\\frac\{a\}\{(\d+)\}', head[1]).group(1)); want = []
            for d in divs(n):
                L = [a for a in range(1, n + 1) if F(a, n).denominator == d]
                fr = ', '.join('$\\frac{%d}{%d}%s$' % (a, n, '' if d == n else ' = \\frac{%d}{%d}' % (F(a, n).numerator, d)) for a in L)
                want.append(['$%d$' % d, fr, '$%d$' % len(L), '$\\varphi(%d) = %d$' % (d, phi(d))])
                A(len(L) == phi(d), 'fractions with denominator %d: %d of them reduce to denominator %d, and phi(%d) = %d' % (n, len(L), d, d, phi(d)))
            A(head == ['Denominator $d$ in lowest terms', 'The fractions $\\frac{a}{%d}$ that reduce to it' % n, 'How many', '$\\varphi(d)$'] and rows == want, '%s: the table of fractions with denominator %d is not the computed table' % (label, n))
            tables_rebuilt += 1; ver(label).update(nums_in(want) + [n])
        elif head[:1] == ['Form']:                                                                     # 4f. three ways to write the formula
            n = int(re.fullmatch(r'Example: \$\\varphi\((\d+)\)\$', head[2]).group(1))
            if len(fz(n)) != 1:
                A(False, '%s: the example %d of the three forms is not a prime power' % (label, n)); continue
            (p, k), = fz(n)
            A([r_[0] for r_ in rows] == ['$p^k - p^{k - 1}$', '$p^{k - 1}(p - 1)$', '$p^k\\left(1 - \\frac{1}{p}\\right)$']
              and [r_[2] for r_ in rows] == ['$%d - %d = %d$' % (n, n // p, phi(n)), '$%d \\cdot %d = %d$' % (n // p, p - 1, phi(n)), '$%d \\cdot \\frac{%d}{%d} = %d$' % (n, p - 1, p, phi(n))]
              and 'The example column uses $%d = %d^%d$, so $p = %d$ and $k = %d$' % (n, p, k, p, k) in text, '%s: the three forms of phi(%d) are not the computed ones' % (label, n))
            tables_rebuilt += 1; ver(label).update([n, n // p, phi(n), p, k, p - 1])
            phi_ok(label, [n], 'the example of the table of three forms, rebuilt above')
        elif head == ['Modulus', 'Units', 'Zero divisors', 'Count']:                                   # 4g. units and zero divisors modulo a prime power
            want = []
            for r_ in rows:
                n = int(re.match(r'\$(\d+) = ', r_[0]).group(1))
                if len(fz(n)) != 1:
                    A(False, '%s: the modulus %d in the table of units and zero divisors is not a prime power' % (label, n)); want.append(None); continue
                (p, k), = fz(n); U, Z = [a for a in range(1, n) if inv(a, n) is not None], zdivs(n)
                units_cell = '$%s$' % J(U) if n < 20 else 'the $%d$ classes not ending in $0$ or $5$' % len(U)
                want.append(['$%d = %d^%d$' % (n, p, k), units_cell, '$%s$' % J(Z), '$%d + %d = %d$ nonzero classes' % (len(U), len(Z), n - 1)])
                A(len(U) == phi(n) and len(Z) == p ** (k - 1) - 1 == n - 1 - phi(n) and Z == [m for m in range(1, n) if m % p == 0] and (n != 25 or U == [a for a in range(1, 25) if a % 10 not in (0, 5)]),
                  'modulo %d: phi(n) units and p^(k-1) - 1 zero divisors, the nonzero multiples of p' % n)
                ver(label).update([n, p, k, len(U), len(Z), n - 1] + U + Z)
            A(rows == want and [int(re.match(r'\$(\d+)', r_[0]).group(1)) for r_ in rows] == [8, 9, 25], '%s: the table of units and zero divisors modulo 8, 9 and 25 is not the computed table' % label)
            tables_rebuilt += 1
        elif head == ['$n$', 'Prime-power form', 'Product of the parts', '$\\varphi(n)$', 'The same by shares']:    # 4h. the formula for every n
            ns = [int(r_[0].strip('$')) for r_ in rows]
            want = [['$%d$' % n, '$%s$' % pft(n), phi_parts_row(n), '$%d$' % phi(n), shares_row(n)] for n in ns]
            A(rows == want and ns == [60, 72, 210, 360, 1001] and all(math.prod(phi(p ** e) for p, e in fz(n)) == phi(n) == n * math.prod(F(p - 1, p) for p in pfs(n)) for n in ns),
              '%s: the table of the formula for 60, 72, 210, 360 and 1001 is not the computed table' % label)
            tables_rebuilt += 1; ver(label).update(nums_in(want))
        elif head[:1] == ['Splitting']:                                                                # 4i. splittings of one number (Example 6)
            n = int(re.fullmatch(r'Equal to \$\\varphi\((\d+)\)\$\?', head[3]).group(1)); want, pairs = [], []
            for r_ in rows:
                a, b = (int(v) for v in re.fullmatch(r'\$(\d+) \\cdot (\d+)\$', r_[0]).groups()); pairs.append((a, b))
                want.append(['$%d \\cdot %d$' % (a, b), '$\\gcd(%d, %d) = %d$' % (a, b, g(a, b)), '$\\varphi(%d) \\cdot \\varphi(%d) = %d \\cdot %d = %d$' % (a, b, phi(a), phi(b), phi(a) * phi(b)), 'yes' if phi(a) * phi(b) == phi(n) else 'no'])
                A(a * b == n and (g(a, b) == 1) == (phi(a) * phi(b) == phi(n)), 'splitting %d = %d * %d: the product of the totients is phi(%d) exactly when the parts are coprime' % (n, a, b, n))
            A(rows == want and pairs == [(4, 9), (6, 6), (2, 18), (3, 12)] and n == 36, '%s: the table of splittings of %d is not the computed table' % (label, n))
            tables_rebuilt += 1; ver(label).update(nums_in(want) + [n])
        elif 'class="cmp key"' not in mm.group(0):
            A(False, '%s: a table that no check rebuilds, with the headings %s' % (label, head))
A(pv_seen == [(a, a + 9) for a in range(1, 60, 10)], 'the rows of phi(n) cover n from 1 to 60 in six blocks of ten: %s' % pv_seen)
A(pow_seen == [(2, 7), (3, 5), (5, 4)], 'the tables of prime powers are for 2 (to 2^7), 3 (to 3^5) and 5 (to 5^4): %s' % pow_seen)
A(tables_rebuilt == 6 + 1 + 3 + 1 + 1 + 1 + 1 + 1 + 1, '%d tables were rebuilt (expected 16: six rows of phi, the first values, three tables of prime powers, the table sorted by GCD, the fractions, the three forms, the units and zero divisors, the formula table, the splittings)' % tables_rebuilt)
A(len(re.findall(r'<table', body_top + tabs_a + tabs_b + practice)) == 16 + 1, 'the sheet has sixteen tables with numbers and the symbol key')

# ───────── 5. lists of numbers ─────────
# A list of three or more plain numbers inside one $...$ is recognised as: the numbers from 1 to n that are coprime to
# n; the numbers that share a factor with n; the zero divisors modulo n; the divisors of n (also without n itself, or
# from the largest down); the numbers with one fixed GCD with n; the totients of the divisors of n in order (also
# without the last, or reversed); every prime in a range; equally spaced numbers; or a list named below with the
# reason it is printed. Anything else fails.
LIST_OK = {}
def LK(prefix, items, why):
    LIST_OK[(prefix, tuple(items))] = why
lists_seen, list_kinds = 0, {}
_TD = {}
def tot_divs(n):
    if n not in _TD:
        _TD[n] = [phi(d) for d in divs(n)]
    return _TD[n]
def classify(L, tail=None):
    s_ = sum(L)
    if tail is None and len(L) >= 4 and min(L) >= 1 and s_ <= 400:
        if L == tot_divs(s_):
            return 'totients of the divisors'
        if L[::-1] == tot_divs(s_):
            return 'totients of the divisors, reversed'
        if L[0] == 1 and any(L == tot_divs(n)[:-1] for n in range(s_ + 1, 3 * s_ + 2)):
            return 'totients of the smaller divisors'
    if tail is None and L == sorted(L, reverse=True) and L[::-1] == divs(L[0]):
        return 'divisors, largest first'
    if len(set(L)) != len(L) or L != sorted(L) or L[0] < 0 or (tail is not None and tail <= L[-1]):
        return None
    m = L[-1] + 1
    if tail is None and L == cop(m):
        return 'coprime to n'
    if tail is None and L == shr(L[-1]):
        return 'share a factor with n'
    if tail is None and L == divs(L[-1]):
        return 'divisors'
    if tail is None and len(L) >= 3 and L[0] == 1 and L == divs(L[-1] * L[1])[:-1]:
        return 'smaller divisors'
    if tail is None and L[0] >= 2 and L == wg(L[0], L[-1] + L[0]):
        return 'one GCD with n'
    if tail is None and any(L == zdivs(m_) for m_ in range(m, m + 30)):
        return 'zero divisors'
    if tail is None and all(is_prime(v) for v in L) and L == [p for p in PRIMES if L[0] <= p <= L[-1]]:
        return 'primes'
    steps = {b - a for a, b in zip(L, L[1:])}
    if len(steps) == 1 and (tail is None or (tail - L[-1]) % min(steps) == 0):
        return 'spaced'
    return None
LK('tabs_b.html [&#9654; Why each column', [3, 1, 4, 2, 5], 'the columns of the multiples of 3 in a grid five wide; rebuilt in section 10')
for label, text in UNITS:
    plain_u = re.sub(r'<[^>]+>', ' ', text)
    for mm in re.finditer(r'(?<!\$)\$([^$]+?)\$(?!\$)', plain_u):
        seg = mm.group(1)
        t = _html.unescape(seg).replace('{,}', '').strip()
        t = re.sub(r'^a = ', '', t)                                       # the numbers with one GCD: a = 4, 8, 12, 16
        t = re.sub(r',\s*\\ldots\s*$', '', t)
        tail = None
        m2 = re.fullmatch(r'(.+?),\s*\\ldots\s*,\s*(\d+)', t)
        if m2:
            t, tail = m2.group(1), int(m2.group(2))
        if not re.fullmatch(r'-?\d+(?:,\s*-?\d+){2,}', t):
            continue
        L = [int(v) for v in re.split(r',\s*', t)]
        lists_seen += 1
        kind = classify(L, tail)
        if kind is None:
            hit = [why for (pre, items), why in LIST_OK.items() if label.startswith(pre) and items == tuple(L)]
            kind = 'reviewed' if hit else None
        list_kinds[kind] = list_kinds.get(kind, 0) + 1
        A(kind is not None, '%s: the list $%s$ is not the numbers coprime to n, the numbers that share a factor, divisors, one GCD class, totients of divisors, zero divisors, primes in a range, or equally spaced' % (label, seg))
        if kind is not None:
            ver(label).update([abs(v) for v in L] + ([tail] if tail else []))
A(lists_seen >= 60, 'only %d lists of numbers were found (expected at least 60)' % lists_seen)

# ───────── 6d. products and sums of totients; runs of multiples ─────────
# "\varphi(3) \cdot \varphi(8) = 2 \cdot 4" stays true when the 3 becomes a 4, because \varphi(3) = \varphi(4). So a product of
# totients is also read as a splitting: the parts multiply to the number whose totient the same statement names, or, when the
# statement names none, to a number whose totient is named in the same unit of text. A sum of three or more totients runs over
# the divisors of its last term (Gauss's sum) or over 1, 2, ..., m.
PHI1 = re.compile(r'\\varphi\((\d+)\)')
PHI_PROD = re.compile(r'\\varphi\(\d+\)(?:\s*(?:\\cdot\s*)?\\varphi\(\d+\))+')
PHI_SUM = re.compile(r'\\varphi\(\d+\)(?:\s*\+\s*\\varphi\(\d+\)){2,}')
SUM_OVER = re.compile(r'\\sum_\{d \\mid (\d+)\}')
MULT_RUN = re.compile(r'multiples of \$(\d+)\$ from \$1\$ to \$(\d+)\$ are \$(\d+) \\cdot 1,(?:\\ )? ?(\d+) \\cdot 2,(?:\\ )? ?\\ldots,(?:\\ )? ?(\d+) \\cdot (\d+)\$(?:(?:, which is|: there are) \$(\d+)\$)?')
phi_prods, phi_sums, mult_runs, phi_words = 0, 0, 0, 0
ID_TEXTS_ = UNITS + [('hint ' + k_, h_) for k_, h_ in C.DRILL_HINT.items()] + [('checklist %d' % (i_ + 1), ' '.join(x_ for x_ in c_ if isinstance(x_, str))) for i_, c_ in enumerate(C.CHECKLIST)]
def listnums_(s_):
    return [int(v) for v in re.findall(r'\d+', s_)]
for label, text in UNITS:
    t_ = prep(text)
    named = {int(v) for v in PHI1.findall(t_)} | {int(v) for v in re.findall(r'\$(\d+)\$', t_)}
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', t_, flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            sides = [s_.strip() for s_ in REL.split(stmt)[0::2]]
            singles = [int(PHI1.fullmatch(s_).group(1)) for s_ in sides if PHI1.fullmatch(s_)]
            over = [int(v) for v in SUM_OVER.findall(stmt)]
            for s_ in sides:
                if PHI_PROD.fullmatch(s_):
                    args = [int(v) for v in PHI1.findall(s_)]; M_ = math.prod(args); phi_prods += 1
                    if singles:
                        A(all(N_ == M_ for N_ in singles), '%s: the parts of $%s$ do not multiply to the number whose totient the statement names' % (label, stmt))
                    else:
                        A(M_ in named, '%s: the parts of $%s$ multiply to %d, and the unit does not name %d' % (label, stmt, M_, M_))
                    ver(label).update(args)
                if PHI_SUM.fullmatch(s_):
                    args = [int(v) for v in PHI1.findall(s_)]; phi_sums += 1
                    A(args == divs(args[-1]) or args == list(range(1, args[-1] + 1)), '%s: the sum $%s$ does not run over the divisors of %d or over 1 to %d' % (label, s_, args[-1], args[-1]))
                    A(all(N_ == args[-1] for N_ in over), '%s: $%s$: the sum is named over the divisors of another number' % (label, stmt))
                    ver(label).update(args)
    plain = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t_))
    for mm in MULT_RUN.finditer(plain):
        p_, N_, a_, b_, c_, last = (int(v) for v in mm.groups()[:6]); mult_runs += 1
        A(p_ == a_ == b_ == c_ and last == N_ // p_ and N_ % p_ == 0 and (mm.group(7) is None or int(mm.group(7)) == last), '%s: "%s": the multiples of %d up to %d are %d * 1 to %d * %d' % (label, mm.group(0), p_, N_, p_, p_, N_ // p_))
        ver(label).update([p_, N_, last])
    # sentences that give a totient in words: "$\\varphi(12)$ is the number $4$", "$\\varphi(10)$ counts $1, 3, 7, 9$", "$16$ is $\\varphi(48)$"
    for mm in re.finditer(r'\$\\varphi\((\d+)\)\$ (?:is the number|is) \$([^$]+)\$', plain):
        N_ = int(mm.group(1)); v_ = val(REL.split(mm.group(2))[-1]); phi_words += 1
        A(v_ is not None and v_ == phi(N_), '%s: "%s", and phi(%d) = %d' % (label, mm.group(0), N_, phi(N_)))
        phi_ok(label, [N_], 'read above')
    for mm in re.finditer(r'\$\\varphi\((\d+)\)\$ counts \$([\d, ]+)\$', plain):
        N_ = int(mm.group(1)); phi_words += 1
        A(listnums_(mm.group(2)) == cop(N_), '%s: "%s"' % (label, mm.group(0)))
        phi_ok(label, [N_], 'read above')
    for mm in re.finditer(r'(?:(?<=\. )|(?<=: )|(?<=The value )|^)\$(\d+)\$ is \$\\varphi\((\d+)\)\$', plain):
        N_ = int(mm.group(2)); phi_words += 1
        A(int(mm.group(1)) == phi(N_), '%s: "%s", and phi(%d) = %d' % (label, mm.group(0), N_, phi(N_)))
        phi_ok(label, [N_], 'read above')
# "\\varphi(15) = 15 - 5 - 3 + 1 = 8" stays true when the first 15 becomes 16, because \\varphi(16) = 8 too: a count that starts
# "\\varphi(N) = M - ..." starts from M = N, and "\\varphi(N) = M \\cdot \\frac{..}{..}" (the shares of the product formula) from M = N as well.
phi_starts = 0
for label, text in ID_TEXTS_:
    for mm in re.finditer(r'\\varphi\((\d+)\) (?:&amp;)?= (\d+) (?:-|\\cdot \\frac)', text.replace('{,}', '')):
        phi_starts += 1
        A(mm.group(1) == mm.group(2), '%s: the count in $%s ...$ does not start from %s' % (label, mm.group(0), mm.group(1)))
A(phi_starts >= 25, 'only %d counts "phi(N) = N - ..." were checked for their starting number (expected at least 25)' % phi_starts)
# "\\varphi(15) = 2 \\cdot 4 = 8" also stays true when 15 becomes 16. A totient that is followed by a product of plain numbers is
# read as the product over the prime powers of N: the factors are the totients of the prime powers, or p^(k-1) and p - 1 for
# a single prime power.
phi_factors = 0
for label, text in ID_TEXTS_:
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', prep(text), flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            parts_ = REL.split(stmt); sides = [s_.strip() for s_ in parts_[0::2]]
            if len(sides) < 2 or not PHI1.fullmatch(sides[0]) or any(op != '=' for op in parts_[1::2]):
                continue
            N_ = int(PHI1.fullmatch(sides[0]).group(1))
            allowed = [sorted(phi(p ** e) for p, e in fz(N_))] + ([sorted([p ** (e - 1), p - 1]) for p, e in fz(N_)] if len(fz(N_)) == 1 else [])
            for s_ in sides[1:]:
                if re.fullmatch(r'\d+(?: \\cdot \d+)+', s_):
                    phi_factors += 1
                    A(sorted(int(v) for v in s_.split(' \\cdot ')) in allowed, '%s: in $%s$ the factors %s are not the totients of the prime powers of %d' % (label, stmt, s_, N_))
# "\\varphi\\left(\\frac{24}{6}\\right) = \\varphi(6) = 2" is numerically true and still wrong: after a totient of a fraction, the next
# totient names the value of that fraction.
phi_fracs = 0
for label, text in ID_TEXTS_:
    for mm in re.finditer(r'\\varphi\\left\(\\frac\{(\d+)\}\{(\d+)\}\\right\) = \\varphi\((\d+)\)', text.replace('{,}', '')):
        a_, b_, c_ = (int(v) for v in mm.groups()); phi_fracs += 1
        A(a_ == b_ * c_, '%s: in $%s$ the fraction is not %d' % (label, mm.group(0), c_))
A(phi_fracs >= 3, 'only %d totients of a fraction were checked (expected at least 3)' % phi_fracs)
A(phi_factors >= 12, 'only %d products "phi(N) = a * b" were checked against the prime powers of N (expected at least 12)' % phi_factors)
A(phi_words >= 5, 'only %d sentences that give a totient in words were read (expected at least 5)' % phi_words)
A(phi_prods >= 40, 'only %d products of totients were read as splittings (expected at least 40)' % phi_prods)
A(phi_sums >= 6, 'only %d sums of totients were checked (expected at least 6)' % phi_sums)
A(mult_runs >= 2, 'only %d runs "p * 1, p * 2, ..., p * m" of multiples were checked (expected at least 2)' % mult_runs)

# ───────── 6e. a flashcard that asks for \varphi(N) answers with its value ─────────
fc_values = 0
for ci, c in enumerate(fcards):
    code_, front_, back_ = c.split(' ||| ')
    mm = re.match(r'\$\\varphi\((\d+)\)\$', front_)
    if not mm:
        continue
    N_ = int(mm.group(1)); bold = re.match(r'<strong>\$([^$]+)\$\.</strong>', back_); fc_values += 1
    v_ = val(REL.split(bold.group(1))[-1]) if bold else None
    phi_ok('flashcard %d' % (ci + 1), [N_], 'the bold answer is checked here')
    A(v_ is not None and v_ == phi(N_), 'flashcard %d: the front asks for phi(%d) = %d, and the bold answer on the back does not end in that value' % (ci + 1, N_, phi(N_)))
A(fc_values >= 10, 'only %d flashcards that ask for a totient were checked (expected at least 10)' % fc_values)

# ───────── 6f. identities written with letters, checked by substitution ─────────
# "\varphi(pq) = (p - 1)(q - 1)" has no number the scanner could compare. Here every "=" chain whose sides use only the letters
# p, q (two different primes), k, j, e (exponents from 1 to 3), x (any integer) and n is evaluated for many choices of the letters,
# and all its sides have to agree every time. n stands for pq, or for p^j q^k when the statement also uses j and k. An equation
# "... = 0" in x has to hold at x = p and at x = q (the quadratic of Theorem 9). A side that is a plain number makes the statement
# an instance ("p = 5"), not an identity, and it is left to the other checks.
ID_OK = set()        # statements with these letters that are not identities (each was read)
def idpy(side):
    e = re.sub(r'\\(?:left|right|bigl|bigr|big|Big)(?![a-zA-Z])', '', side.strip()).replace('\\ ', ' ')
    e = re.sub(r'\\cdot(?![a-zA-Z])|\\times(?![a-zA-Z])', '*', e)
    for _ in range(3):
        e = re.sub(r'\\d?frac\{([^{}]+)\}\{([^{}]+)\}', r'((\1)/(\2))', e)
    e = e.replace('\\varphi(', ' PHI(')
    e = re.sub(r'\^\{([^{}]+)\}', r'**(\1)', e)
    e = re.sub(r'\^(\d|[a-z])', r'**(\1)', e)
    toks = re.findall(r'PHI|\d+|[A-Za-z]|\*\*|[+\-*/()]|\S', e)
    if not toks or any(not re.fullmatch(r'PHI|\d+|[pqkjexn]|\*\*|[+\-*/()]', t) for t in toks):
        return None
    out = []
    for t in toks:
        if out and re.fullmatch(r'\d+|[a-z]|\)', out[-1]) and re.fullmatch(r'\d+|[a-z]|\(|PHI', t):
            out.append('*')
        out.append("F(%s)" % t if t.isdigit() else t)
    return ' '.join(out)
def _PHI_F(v):
    if v.denominator != 1 or v < 1:
        raise ValueError
    return F(phi(int(v)))
ID_P = [(p, q) for p in (2, 3, 5, 7) for q in (2, 3, 5, 7) if p != q]
def identity(stmt):
    """True / False for an identity in the letters above; None when the statement is not one."""
    parts = REL.split(stmt)
    if len(parts) < 3 or any(op != '=' for op in parts[1::2]) or '\\equiv' in stmt or '\\mid' in stmt:
        return None
    raws = [s_.strip() for s_ in parts[0::2]]
    if raws[0] == '':                                   # a continuation "= ..." of the formula before it
        raws = raws[1:]
    sides = [idpy(s_) for s_ in raws]
    if len(sides) < 2 or any(s_ is None for s_ in sides):
        return None
    used = set(re.findall(r'\b[pqkjexn]\b', ' '.join(sides)))
    if not used or all(re.fullmatch(r'[a-z]', s_) for s_ in raws):      # "q = p", "x = p": a conclusion about the letters, not an identity
        return None
    zero = 'x' in used and val(raws[-1]) is not None and bool({'p', 'q', 'n'} & used)     # an equation in x: it holds at x = p and at x = q
    if any(val(s_) is not None for s_ in (raws[:-1] if zero else raws)):
        return None
    if 'n' in used and not ({'j', 'k'} <= used or not ({'j', 'k'} & used)):
        return None
    if 'n' in used and not {'p', 'q'} <= used and not zero:
        return None
    good = 0
    exps = [v_ for v_ in ('k', 'j', 'e') if v_ in used]
    for p, q in (ID_P if ({'p', 'q', 'n'} & used) else ID_P[:1]):
        for ex in itertools.product((1, 2, 3), repeat=len(exps)):
            for x in ((p, q) if zero else (-2, 0, 1, 4, 9) if 'x' in used else (0,)):
                ns = {'p': F(p), 'q': F(q), 'k': F(1), 'j': F(1), 'e': F(1), 'x': F(x), 'F': F, 'PHI': _PHI_F, '__builtins__': {}}
                ns.update((v_, F(w_)) for v_, w_ in zip(exps, ex))
                ns['n'] = F(p ** int(ns['j']) * q ** int(ns['k'])) if {'j', 'k'} <= used else F(p * q)
                try:
                    vs = [eval(s_, ns) for s_ in sides]
                except Exception:
                    continue
                if any(v != vs[0] for v in vs):
                    return False
                good += 1
    return True if good >= 3 else None
_ID_MEMO = {}
def identity_m(stmt):
    if stmt not in _ID_MEMO:
        _ID_MEMO[stmt] = identity(stmt)
    return _ID_MEMO[stmt]
identities, id_seen = 0, set()
ID_TEXTS = list(ID_TEXTS_)
for qid, qs in C.QUIZ.items():
    ID_TEXTS += [('%s q%d option' % (qid, i_ + 1), q_['opts'][0]) for i_, q_ in enumerate(qs)]
for label, text in ID_TEXTS:
    t_ = prep(text)
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', t_, flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            if not letters(stmt) or stmt in ID_OK:
                continue
            ok = identity_m(stmt)
            if ok is None:
                continue
            identities += 1; id_seen.add(stmt)
            A(ok, '%s: $%s$ is not true for every choice of its letters (p, q different primes; k, j, e from 1 to 3)' % (label, stmt))
A(identities >= 60, 'only %d identities with letters were checked by substitution (expected at least 60)' % identities)
if '--identities' in sys.argv:
    for s_ in sorted(id_seen):
        print('IDENTITY  $%s$' % s_)

# ───────── 6g. ranges: this sheet counts "from 1 to n" ─────────
# Every range written "from $A$ to ..." or "between $A$ and ..." with a number A starts at 1; the one exception is the range of the
# quick practice (from 10 to 200), which section 10c ties to the page's code.
ranges_ = 0
for name_, src_ in (('body_top.html', nosvg(body_top)), ('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b), ('practice.html', practice), ('fc_data.txt', fc), ('content_data.py', rd('content_data.py'))):
    for mm in re.finditer(r'(?:[Ff]rom|[Bb]etween) \$(\d+)\$ (?:to|and|through)\b(.{0,12})', src_):
        ranges_ += 1
        A(mm.group(1) == '1' or (mm.group(1) == '10' and mm.group(2).startswith(' $200$') and name_ == 'practice.html'), '%s: a range starts at %s: "%s"' % (name_, mm.group(1), mm.group(0)))
A(ranges_ >= 90, 'only %d ranges "from 1 to ..." were found (expected at least 90)' % ranges_)

# ───────── 6h. counts, shares and sums written with plain numbers ─────────
# "91 - 13 - 7 - 1 = 70" and "100 \cdot \frac{1}{2} \cdot \frac{1}{5} = 10" are true as arithmetic and wrong as counts. A side that starts
# "N - N/p - N/q" is read as the strike-and-add-back count for N: its terms are exactly the terms of that count. A product
# "N \cdot \frac{a}{b} \cdots" is read as the shares of N: one fraction (p - 1)/p for each prime factor p. A sum of four or more
# plain numbers is Gauss's sum for its total (the totients of the divisors, in order) or the sum of the numbers coprime to n.
# Counts that the sheet shows unfinished on purpose: two common mistakes, the first step of the worked count for 30, and a wrong option of Quiz B 3.
COUNT_SHOWN = {'15 - 5 - 3', '30 - 15 - 10 - 6 + 5 + 3 + 2', '30 - 15 - 10 - 6', '91 - 13 - 7'}
SUM_OK = {'1 + 2 + 3 + 6 = 12'}                                      # the divisors of 6 added up (Quiz A 9 explains a wrong option)
assert sum(divs(6)) == 12
def count_terms(n):
    out = []
    for r_ in range(1, len(pfs(n)) + 1):
        for S_ in itertools.combinations(pfs(n), r_):
            out.append((-1) ** r_ * (n // math.prod(S_)))
    return sorted(out)
counts_read, shares_read, sums_read = 0, 0, 0
for label, text in ID_TEXTS_:
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', prep(text), flags=re.S):
        for stmt in statements(mm.group(1) or mm.group(2)):
            parts_ = REL.split(stmt)
            for s_ in (x_.strip() for x_ in parts_[0::2]):
                m1 = re.fullmatch(r'(\d+)((?: [+-] \d+)+)', s_)
                if m1:
                    N_ = int(m1.group(1)); terms = [int(sg + v) for sg, v in re.findall(r' ([+-]) (\d+)', m1.group(2))]
                    quot = {N_ // p for p in pfs(N_)} if N_ > 1 else set()
                    if len(terms) >= 2 and terms[0] < 0 and terms[1] < 0 and -terms[0] in quot and -terms[1] in quot and terms[0] != terms[1]:
                        counts_read += 1
                        A(sorted(terms) == count_terms(N_) or s_ in COUNT_SHOWN, '%s: $%s$: the terms after %d are not the strike-and-add-back count for %d' % (label, stmt, N_, N_))
                m2 = re.fullmatch(r'(\d+)((?: \\cdot \\frac\{\d+\}\{\d+\})+)', s_)
                if m2:
                    N_ = int(m2.group(1)); frs = sorted((int(b_), int(a_)) for a_, b_ in re.findall(r'\\frac\{(\d+)\}\{(\d+)\}', m2.group(2))); shares_read += 1
                    A(frs == [(p, p - 1) for p in pfs(N_)], '%s: $%s$: the fractions are not (p - 1)/p for the prime factors of %d' % (label, stmt, N_))
            if len(parts_) == 3 and parts_[1] == '=' and re.fullmatch(r'\d+(?: \+ \d+){3,}', parts_[0].strip()) and re.fullmatch(r'\d+', parts_[2].strip()):
                adds = [int(v) for v in parts_[0].split('+')]; v_ = int(parts_[2]); sums_read += 1
                n_ = max(adds) + 1
                A(adds == [phi(d) for d in divs(v_)] or (adds == cop(n_) and 2 * v_ == n_ * phi(n_)) or stmt in SUM_OK,
                  '%s: $%s$ is neither the totients of the divisors of %d nor the numbers coprime to %d' % (label, stmt, v_, n_))
A(counts_read >= 15, 'only %d strike-and-add-back counts were read (expected at least 15)' % counts_read)
A(shares_read >= 8, 'only %d products of shares were read (expected at least 8)' % shares_read)
A(sums_read >= 8, 'only %d sums of plain numbers were read (expected at least 8)' % sums_read)

# ───────── 6. sentences that call a number prime, composite, odd, even, coprime or a multiple; lists that a sentence names ─────────
claims = 0
NUMS = r'\$(-?\d+)\$'
LISTS_ = r'((?:\$\d+\$(?:, | and )?)+|\$[\d, ]+\$)'
def listnums(s_):
    return [int(v) for v in re.findall(r'\d+', s_)]
CL_PRIME = re.compile(r'(?<!than )(?<!than the )' + NUMS + r'(?: = [^$]*\$)? (?:is|are) (not )?(prime|composite)\b(?!\?)')
CL_COP2 = re.compile(NUMS + r' is (not )?coprime to ' + NUMS)
CL_COPLIST = re.compile(r'coprime to ' + NUMS + r' are \$([\d, ]+)\$')
CL_DIVS = re.compile(r'[Dd]ivisors of ' + NUMS + r' are \$([\d, ]+)\$')
CL_PF = re.compile(r'prime factors of ' + NUMS + r' are ' + LISTS_)
CL_PAR = re.compile(NUMS + r' is (odd|even)\b')
CL_MULTOF = re.compile(r'\$(\d+)(?: = [^$]*)?\$ is (not )?a multiple of ' + NUMS)
CL_UNITS = re.compile(r'the units(?: modulo ' + NUMS + r')? are \$([\d, ]+)\$')
CL_PRIMESUP = re.compile(r'[Tt]he primes up to ' + NUMS + r' are \$([\d, ]+)\$')
CL_ZDS = re.compile(r'zero divisors: \$([\d, ]+)\$')
pair_sets, quads = 0, 0
SETCTX = re.compile(r'\$n = (\d+)\$|[Mm]odulo \$(\d+)\$')
QUAD = re.compile(r'x\^2 - (\d+)x \+ (\d+) = (0|\(x - (\d+)\)\(x - (\d+)\))')
for label, text in UNITS:
    plain = re.sub(r'<[^>]+>', ' ', text)
    plain = re.sub(r'\s+', ' ', plain)
    for mm in CL_PRIME.finditer(plain):
        n_ = int(mm.group(1)); want = (mm.group(3) == 'prime') != (mm.group(2) is not None)
        claims += 1
        A(is_prime(n_) == want, '%s: "%s"' % (label, mm.group(0)))
        if is_prime(n_) == want:
            ver(label).add(n_)
    for mm in CL_COP2.finditer(plain):
        a_, n_ = int(mm.group(1)), int(mm.group(3)); claims += 1
        A((g(a_, n_) == 1) == (mm.group(2) is None), '%s: "%s", and the GCD is %d' % (label, mm.group(0), g(a_, n_)))
        ver(label).update([a_, n_])
    for mm in CL_COPLIST.finditer(plain):
        n_, L = int(mm.group(1)), listnums(mm.group(2)); claims += 1
        A(L == cop(n_), '%s: "%s"' % (label, mm.group(0)))
        ver(label).update(L + [n_])
    for mm in CL_DIVS.finditer(plain):
        n_, L = int(mm.group(1)), listnums(mm.group(2)); claims += 1
        A(L == divs(n_), '%s: "%s"' % (label, mm.group(0)))
        ver(label).update(L + [n_])
    for mm in CL_PF.finditer(plain):
        n_, L = int(mm.group(1)), listnums(mm.group(2)); claims += 1
        A(L == pfs(n_), '%s: "%s"' % (label, mm.group(0)))
        ver(label).update(L + [n_])
    for mm in CL_PAR.finditer(plain):
        n_ = int(mm.group(1)); claims += 1
        A((n_ % 2 == 1) == (mm.group(2) == 'odd'), '%s: "%s"' % (label, mm.group(0)))
    for mm in CL_MULTOF.finditer(plain):
        a_, b_ = int(mm.group(1)), int(mm.group(3)); claims += 1
        A((a_ % b_ == 0) == (mm.group(2) is None), '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a_, b_])
    for mm in CL_UNITS.finditer(plain):
        n_ = int(mm.group(1)) if mm.group(1) else nearest_mod(plain, mm.start(), mm.end()); L = listnums(mm.group(2)); claims += 1
        A(n_ is not None and L == cop(n_), '%s: "%s" (modulo %s)' % (label, mm.group(0), n_))
    for mm in CL_PRIMESUP.finditer(plain):
        n_, L = int(mm.group(1)), listnums(mm.group(2)); claims += 1
        A(L == [p for p in PRIMES if p <= n_], '%s: "%s"' % (label, mm.group(0)))
        ver(label).update(L + [n_])
    for mm in CL_ZDS.finditer(plain):
        L = listnums(mm.group(1)); n_ = nearest_mod(plain, mm.start(), mm.end()); claims += 1
        A(n_ is not None and L == zdivs(n_), '%s: "%s" (modulo %s)' % (label, mm.group(0), n_))
    # 6b. pairs {a, b}: with the n named before them, a + b = n (Theorem 6) or ab = 1 modulo n (an inverse pair)
    for mm in re.finditer(r'\\\{(\d+),(?:\\ )? ?(\d+)\\\}', plain):
        a_, b_ = int(mm.group(1)), int(mm.group(2))
        ctx = [c for c in SETCTX.finditer(plain, 0, mm.start())]
        if not ctx:
            A(False, '%s: the pair {%d, %d} has no n named before it' % (label, a_, b_)); continue
        n_ = int(ctx[-1].group(1) or ctx[-1].group(2)); pair_sets += 1
        A(a_ < b_ and g(a_, n_) == 1 == g(b_, n_) and (a_ + b_ == n_ or (a_ * b_) % n_ == 1), '%s: the pair {%d, %d} for n = %d is not a pair a, n - a of counted numbers or an inverse pair' % (label, a_, b_, n_))
        ver(label).update([a_, b_, n_])
    # 6c. quadratics x^2 - Sx + N: the factored form multiplies out, and the roots of "= 0" are the numbers the unit prints
    for mm in QUAD.finditer(plain):
        S_, N_ = int(mm.group(1)), int(mm.group(2)); quads += 1
        if mm.group(3) != '0':
            a_, b_ = int(mm.group(4)), int(mm.group(5))
            A(a_ + b_ == S_ and a_ * b_ == N_, '%s: $%s$ does not multiply out' % (label, mm.group(0)))
            ver(label).update([S_, N_, a_, b_]); continue
        disc = S_ * S_ - 4 * N_; rt = math.isqrt(disc) if disc >= 0 else -1
        if rt >= 0 and rt * rt == disc and (S_ - rt) % 2 == 0:
            r1, r2 = (S_ - rt) // 2, (S_ + rt) // 2
            A(all(re.search(r'\$(?:x = )?%d\$' % r_, plain) for r_ in (r1, r2)) and r1 + r2 == S_ and r1 * r2 == N_, '%s: the roots %d and %d of $%s$ are not both printed in this unit' % (label, r1, r2, mm.group(0)))
            ver(label).update([S_, N_, r1, r2])
        else:
            A('no whole-number solutions' in plain, '%s: $%s$ has no whole-number roots, and the unit does not say so' % (label, mm.group(0)))
            ver(label).update([S_, N_])
A(claims >= 30, 'only %d sentences about primes, coprime numbers, divisors, prime factors and parity were found (expected at least 30)' % claims)
A(pair_sets >= 12, 'only %d pairs {a, b} were checked (expected at least 12)' % pair_sets)
A(quads >= 8, 'only %d quadratics were checked (expected at least 8)' % quads)

# ───────── 7. quiz keys: the option marked correct (opts[0]) is right, and every distractor is wrong ─────────
try:
    QA, QB = C.QUIZ['qa'], C.QUIZ['qb']
    def optval(o):
        mm = re.fullmatch(r'\$(-?\d+)\$', o)
        return int(mm.group(1)) if mm else None
    def optlist(o):
        return [int(v) for v in o.strip('$').split(', ')]
    def keyA(i, cond, what=''):
        A(cond, 'Quiz A %d key %s' % (i, what))
    def key(i, cond, what=''):
        A(cond, 'Quiz B %d key %s' % (i, what))
    def distinct(opts):
        return len(set(opts)) == len(opts)
    P12 = [p for p in PRIMES if p <= 12]
    # Quiz A is conceptual. What can be computed about each question and its explanation is computed here.
    keyA(1, QA[0]['opts'][0] == 'The integers $a$ with $1 \\le a \\le n$ and $\\gcd(a, n) = 1$' and cop(12) == [1, 5, 7, 11] and phi(12) == 4 and len(P12) == 5 and len(divs(12)) == 6 and len(shr(12)) == 12 - 4 == 8
         and 'these are $%s$, so $\\varphi(12) = %d$' % (J(cop(12)), phi(12)) in QA[0]['exp'] and 'The primes up to $12$ are $%s$, five numbers' % J(P12) in QA[0]['exp']
         and 'The positive divisors of $12$ are $%s$, six numbers' % J(divs(12)) in QA[0]['exp'] and 'there are $12 - 4 = 8$ of them' in QA[0]['exp'], '(the definition; the three other counts for 12 are 5, 6 and 8)')
    keyA(2, QA[1]['opts'][0] == 'Exactly when no prime factor of $n$ divides $a$' and all((g(a_, n_) == 1) == all(a_ % p for p in pfs(n_)) for n_ in range(2, 61) for a_ in range(0, 2 * n_))
         and g(9, 10) == 1 and not is_prime(9) and is_prime(5) and g(5, 10) > 1 and 6 % 4 != 0 and g(4, 6) == 2 and 3 % 2 == 1 and g(3, 9) == 3
         and '$4$ does not divide $6$, yet $\\gcd(4, 6) = 2$' in QA[1]['exp'] and '$\\gcd(3, 9) = 3$' in QA[1]['exp'], '(the test, with a counterexample for each wrong condition)')
    keyA(3, QA[2]['opts'][0] == 'Exactly for the primes' and all((phi(n_) == n_ - 1) == is_prime(n_) for n_ in range(2, 400)) and all(phi(n_) <= n_ - 2 for n_ in range(4, 400) if not is_prime(n_))
         and phi(8) == 4 != 7 and phi(9) == 6 != 8 and 9 % 2 == 1 and 9 == 3 ** 2, '(phi(n) = n - 1 exactly for primes; 8 and 9 are the counterexamples)')
    keyA(4, QA[3]['opts'][0] == 'The multiples of $p$ from $1$ to $p^k$' and all(len([m for m in range(1, p ** k + 1) if m % p == 0]) == p ** (k - 1) for p in (2, 3, 5, 7) for k in range(1, 5))
         and len([m for m in range(1, 28) if m % 3 == 0]) == 9 and phi(27) == 27 - 9 == 18 and [3 ** i for i in range(4)] == [1, 3, 9, 27] and 3 ** 4 > 27 and len([p for p in PRIMES if p <= 27]) == 9
         and 'the powers are only $1, 3, 9, 27$' in QA[3]['exp'], '(p^(k-1) counts the multiples of p; for 27 there are 9)')
    keyA(5, QA[4]['opts'][0].startswith('The number $pq$ is a multiple of both $p$ and $q$') and all([m for m in range(1, p * q + 1) if m % p == 0 and m % q == 0] == [p * q] for p in PRIMES[:8] for q in PRIMES[:8] if p != q)
         and 15 - 5 - 3 + 1 == 8 == phi(15) and '$15 - 5 - 3 + 1 = 8$' in QA[4]['exp'], '(pq is the one number in both families)')
    keyA(6, QA[5]['opts'][0] == 'When $\\gcd(m, n) = 1$' and all(phi(m_ * n_) == phi(m_) * phi(n_) for m_ in range(1, 41) for n_ in range(1, 41) if g(m_, n_) == 1)
         and phi(4) * phi(6) == 4 != phi(24) == 8 and phi(3) * phi(3) == 4 != phi(9) == 6 and phi(3) * phi(9) == 12 != phi(27) == 18 and is_prime(3) and 3 % 2 == 9 % 2 == 1,
         '(the rule for coprime parts up to 40; 4 and 6, 3 and 3, 3 and 9 are the counterexamples)')
    keyA(7, QA[6]['opts'][0].startswith('$\\varphi(mn) = \\varphi(m)\\,\\varphi(n)$ for every pair of coprime') and 'The multiplicative rule and the product formula <span class="status-pill later">not proved yet: Sheet 8</span>' in tabs_b
         and all(re.search(r'fc-title">Theorem %d: [^<]*<span class="status-pill proved">proved below</span>' % t_, tabs_a + tabs_b) for t_ in (3, 4, 5, 8))
         and 'The prime-power formula is Theorem 3, the two-prime formula is Theorem 4, and Gauss\'s sum is Theorem 8' in QA[6]['exp'], '(the multiplicative rule is the one statement marked not proved yet)')
    keyA(8, QA[7]['opts'][0].startswith('The counted numbers split into pairs') and all(phi(n_) % 2 == 0 for n_ in range(3, 400)) and cop(12) == [1, 5, 7, 11] and 1 + 11 == 12 == 5 + 7
         and all((a_ * a_) % 12 == 1 for a_ in cop(12)) and all(a_ % 2 for a_ in cop(12)) and all((n_ - 1) % 2 == 1 for n_ in range(2, 50, 2))
         and 'For $n = 12$ the pairs are $\\{1, 11\\}$ and $\\{5, 7\\}$' in QA[7]['exp'] and 'modulo $12$ each of $%s$ is its own inverse' % J(cop(12)) in QA[7]['exp'], '(pairs a, n - a; modulo 12 every unit is its own inverse)')
    keyA(9, QA[8]['opts'][0] == 'Adding $\\varphi(d)$ over all positive divisors $d$ of $n$ gives $n$' and all(sum(phi(d) for d in divs(n_)) == n_ for n_ in range(1, 300))
         and divs(6) == [1, 2, 3, 6] and [phi(d) for d in divs(6)] == [1, 1, 2, 2] and sum(phi(k_) for k_ in range(1, 7)) == 12 and sum(divs(6)) == 12 and phi(6) == 2 and math.prod(phi(d) for d in divs(6)) == 4
         and 'Adding $\\varphi(k)$ over all $k$ from $1$ to $6$ gives $12$' in QA[8]['exp'] and 'Multiplying the four totients gives $4$' in QA[8]['exp'], '(Gauss\'s sum; the three other quantities for 6 are 12, 12 and 4)')
    keyA(10, QA[9]['opts'][0].startswith('Because $p + q = n - \\varphi(n) + 1$') and 13 * 17 == 221 and phi(221) == 192 == 12 * 16 and 221 - 192 + 1 == 30 == 13 + 17 and not is_prime(192)
         and all(p + q == p * q - phi(p * q) + 1 for p in PRIMES[:10] for q in PRIMES[:10] if p < q)
         and 'For $n = 221$ and $\\varphi(n) = 192$ the sum is $30$ and the primes are $13$ and $17$' in QA[9]['exp'], '(the sum of the primes; 221, 192, 30, 13 and 17)')
    # Quiz B: the question is the question the key below is computed for
    QB_Q = ['What is $\\varphi(36)$?', 'What is $\\varphi(125)$?', 'What is $\\varphi(91)$?',
            'Which list contains exactly the numbers from $1$ to $18$ that are coprime to $18$?',
            'How many numbers $a$ from $1$ to $48$ have $\\gcd(a, 48) = 4$?',
            'Which computation gives $\\varphi(120)$ correctly?',
            'The divisors of $20$ are $%s$, and %s. What does Gauss\'s sum give for $\\varphi(20)$?' % (J(divs(20)), ', '.join('$\\varphi(%d) = %d$' % (d, phi(d)) for d in divs(20)[:-1])),
            'The number $187$ is a product of two different primes, and $\\varphi(187) = %d$. What is the sum of the two primes?' % phi(187),
            'How many zero divisors are there modulo $16$?',
            'For the toy RSA modulus $n = 55$, the usable exponents are the numbers $e$ from $1$ to $\\varphi(55)$ with $\\gcd(e, \\varphi(55)) = 1$. How many are there?']
    for i_, q_ in enumerate(QB_Q):
        key(i_ + 1, QB[i_]['q'] == q_, '(the question reads: %s)' % q_)
    phi_ok('qb q2', [125], 'the key of Quiz B 2 is phi(125)'); phi_ok('qb q3', [91], 'the key of Quiz B 3 is phi(91)')
    phi_ok('qa q5', [1], 'the explanation says that the value phi(1) plays no part')
    vs = [optval(o) for o in QB[0]['opts']]
    key(1, vs == [phi(36), 36 - 1, 36 - 36 // 2, phi(6) * phi(6)] and distinct(vs) and vs[0] == 12 and 36 - 18 - 12 + 6 == 12 == phi(4) * phi(9) and g(6, 6) > 1 and not is_prime(36))
    vs = [optval(o) for o in QB[1]['opts']]
    key(2, vs == [phi(125), 125 - 1, (5 - 1) ** 3, 125 // 5] and distinct(vs) and vs[0] == 100 and 125 == 5 ** 3 and len([m for m in range(1, 126) if m % 5 == 0]) == 25)
    vs = [optval(o) for o in QB[2]['opts']]
    key(3, vs == [phi(91), 91 - 1, 91 - 13 - 7, 91 - 13] and distinct(vs) and vs[0] == 72 == 6 * 12 and 91 == 7 * 13 and len([m for m in range(1, 92) if m % 7 == 0]) == 13 and len([m for m in range(1, 92) if m % 13 == 0]) == 7)
    ls = [optlist(o) for o in QB[3]['opts']]
    key(4, ls[0] == cop(18) and ls[1] == [p for p in PRIMES if p <= 18] and ls[2] == list(range(1, 18, 2)) and ls[3] == divs(18) and len(ls[2]) == 9 and phi(18) == 6 and fz(18) == [(2, 1), (3, 2)]
        and all(ls[0] != l_ for l_ in ls[1:]) and g(2, 18) > 1 and g(3, 18) > 1, '(the numbers coprime to 18; the other lists are the primes, the odd numbers and the divisors)')
    vs = [optval(o) for o in QB[4]['opts']]
    key(5, vs == [len(wg(4, 48)), phi(4), 48 // 4, phi(48)] and distinct(vs) and vs[0] == phi(12) == 4 and wg(4, 48) == [4, 20, 28, 44] and g(8, 48) > 4 and g(12, 48) > 4
        and 'The numbers are $%s$' % J(wg(4, 48)) in QB[4]['exp'])
    key(6, QB[5]['opts'] == ['$\\varphi(8) \\cdot \\varphi(3) \\cdot \\varphi(5) = 4 \\cdot 2 \\cdot 4 = 32$', '$\\varphi(4) \\cdot \\varphi(30) = 2 \\cdot 8 = 16$', '$\\varphi(10) \\cdot \\varphi(12) = 4 \\cdot 4 = 16$', '$\\varphi(2) \\cdot \\varphi(60) = 1 \\cdot 16 = 16$']
        and phi(120) == 32 == phi(8) * phi(3) * phi(5) and fz(120) == [(2, 3), (3, 1), (5, 1)] and all(a_ * b_ == 120 and g(a_, b_) == 2 and phi(a_) * phi(b_) == 16 for a_, b_ in ((4, 30), (10, 12), (2, 60))) and 16 * 2 == 32
        and (phi(4), phi(30), phi(10), phi(12), phi(2), phi(60)) == (2, 8, 4, 4, 1, 16), '(120 = 8 * 3 * 5; the other splittings share the factor 2 and give 16)')
    vs = [optval(o) for o in QB[6]['opts']]
    key(7, vs == [phi(20), sum(phi(d) for d in divs(20)[:-1]), 20 - 1, len(range(1, 21, 2))] and distinct(vs) and vs[0] == 8 == 20 - 12 and divs(20) == [1, 2, 4, 5, 10, 20] and [phi(d) for d in divs(20)[:-1]] == [1, 1, 2, 4, 4]
        and 'The divisors of $20$ are $%s$' % J(divs(20)) in QB[6]['q'] and all('$\\varphi(%d) = %d$' % (d, phi(d)) in QB[6]['q'] for d in divs(20)[:-1]) and [a_ for a_ in range(1, 21, 2) if g(a_, 20) > 1] == [5, 15])
    vs = [optval(o) for o in QB[7]['opts']]
    key(8, vs == [187 - 160 + 1, 187 - 160, 187 - 160 - 1, 187 + 160] and distinct(vs) and vs[0] == 28 == 11 + 17 and 11 * 17 == 187 and phi(187) == 160 == 10 * 16 and is_prime(11) and is_prime(17))
    vs = [optval(o) for o in QB[8]['opts']]
    key(9, vs == [len(zdivs(16)), phi(16), 16 - 1, 1] and distinct(vs) and vs[0] == 7 == 15 - 8 and phi(16) == 16 - 8 and '$%s$' % J(zdivs(16)) in QB[8]['exp'])
    vs = [optval(o) for o in QB[9]['opts']]
    key(10, vs == [phi(phi(55)), phi(55), phi(55) - 1, phi(55) // 2] and distinct(vs) and vs[0] == 16 == 40 - 20 - 8 + 4 and phi(55) == 4 * 10 == 40 and inv(2, 40) is None and not is_prime(40)
        and len([e_ for e_ in range(1, 41) if inv(e_, 40) is not None]) == 16 and len([e_ for e_ in range(1, 41) if e_ % 2]) == 20)
    for qid, qs in C.QUIZ.items():
        for i, q in enumerate(qs):
            A(len(q['opts']) == 4 and distinct(q['opts']), '%s q%d has four different options' % (qid, i + 1))
except Exception as e_:
    A(False, 'the quiz key checks could not read the quiz (its format changed): %r' % (e_,))

# ───────── 8. theorems and stated facts, by brute force ─────────
# (These do not depend on the text of the sheet. NT6_FAST=1 skips them; the planted-error tests use that.)
def phi_formula(n):
    return math.prod(p ** e - p ** (e - 1) for p, e in fz(n))
if not os.environ.get('NT6_FAST'):
    PP = [(p, k) for p in PRIMES if p < 80 for k in range(1, 12) if p ** k <= 4000]
    # the definition: phi(1) = 1; for n >= 2 counting to n - 1 gives the same number, and it is the number of units
    A(phi(1) == 1 and all(phi(n_) == sum(1 for a_ in range(1, n_) if g(a_, n_) == 1) for n_ in range(2, 300)), 'counting to n - 1 gives phi(n) for n >= 2')
    A(all(phi(n_) == sum(1 for a_ in range(n_) if inv(a_, n_) is not None) for n_ in range(2, 80)), 'phi(n) is the number of units modulo n, up to 80')
    A(all(1 <= phi(n_) <= n_ - 1 for n_ in range(2, 600)), 'the range 1 <= phi(n) <= n - 1')
    # Theorem 1: gcd(a, n) = 1 exactly when no prime factor of n divides a
    A(all((g(a_, n_) == 1) == all(a_ % p for p in pfs(n_)) for n_ in range(2, 121) for a_ in range(-n_, 2 * n_ + 1)), 'Theorem 1 up to 120')
    # Theorem 2: phi(p) = p - 1, and phi(n) = n - 1 exactly when n is prime; a composite n has phi(n) <= n - 2
    A(all(phi(p) == p - 1 for p in PRIMES if p < 1000) and all((phi(n_) == n_ - 1) == is_prime(n_) for n_ in range(2, 700)) and all(phi(n_) <= n_ - 2 for n_ in range(4, 700) if not is_prime(n_)), 'Theorem 2 up to 700')
    # Theorem 3: phi(p^k) = p^k - p^(k-1), its other two forms, the step from k to k + 1, and the zero divisors
    A(all(phi(p ** k) == p ** k - p ** (k - 1) == p ** (k - 1) * (p - 1) == p ** k * F(p - 1, p) for p, k in PP), 'Theorem 3 for the prime powers up to 4000')
    A(all(phi(p ** (k + 1)) == p * phi(p ** k) for p, k in PP if p ** (k + 1) <= 4000) and all(phi(2 ** k) == 2 ** (k - 1) for k in range(1, 12)), 'phi(p^(k+1)) = p phi(p^k), and phi(2^k) = 2^(k-1)')
    A(all(pfs(p ** k) == [p] for p, k in PP) and all(len(zdivs(p ** k)) == p ** (k - 1) - 1 for p, k in PP if p ** k <= 130), 'p is the only prime factor of p^k, and there are p^(k-1) - 1 zero divisors modulo p^k')
    # Theorem 4: phi(pq) = (p - 1)(q - 1) = pq - p - q + 1, and pq is the only common multiple up to pq
    PQ = [(p, q) for p in PRIMES[:16] for q in PRIMES[:16] if p < q]
    A(all(phi(p * q) == (p - 1) * (q - 1) == p * q - p - q + 1 for p, q in PQ), 'Theorem 4 for the primes up to 53')
    A(all([m for m in range(1, p * q + 1) if m % p == 0 and m % q == 0] == [p * q] and len(range(p, p * q + 1, p)) == q for p in PRIMES[:9] for q in PRIMES[:9] if p != q), 'only pq is a multiple of both primes, and there are q multiples of p')
    A(all(sorted((i * q) % p for i in range(1, p + 1)) == list(range(p)) for p in PRIMES[:7] for q in PRIMES[:7] if p != q), 'the p multiples of q lie in p different columns of the grid')
    A([((3 * i - 1) % 5) + 1 for i in range(1, 6)] == [3, 1, 4, 2, 5], 'the multiples 3, 6, 9, 12, 15 sit in columns 3, 1, 4, 2, 5 of a grid with rows of 5')
    # Theorem 5: n = p^j q^k
    PJQK = [(p, j, q, k) for p in PRIMES[:8] for q in PRIMES[:8] if p < q for j in range(1, 8) for k in range(1, 8) if p ** j * q ** k <= 3000]
    A(len(PJQK) > 100 and all(phi(p ** j * q ** k) == (n_ := p ** j * q ** k) - n_ // p - n_ // q + n_ // (p * q) == n_ * F(p - 1, p) * F(q - 1, q) == phi(p ** j) * phi(q ** k) for p, j, q, k in PJQK), 'Theorem 5 for n = p^j q^k up to 3000')
    # the multiplicative rule and the product formula (stated, proved in Sheet 8)
    A(all(phi(m_ * n_) == phi(m_) * phi(n_) for m_ in range(1, 61) for n_ in range(1, 61) if g(m_, n_) == 1), 'phi(mn) = phi(m) phi(n) for coprime m, n up to 60')
    A(all(phi(m_ * n_) != phi(m_) * phi(n_) for m_ in range(2, 41) for n_ in range(2, 41) if g(m_, n_) > 1), 'the rule fails whenever the parts share a factor, up to 40')
    A(all(phi(n_) == phi_formula(n_) == n_ * math.prod(F(p - 1, p) for p in pfs(n_)) for n_ in range(1, 3001)), 'the product formula up to 3000')
    A(phi_formula(30030) == 5760 and phi_formula(999999) == 466560 and fz(999999) == [(3, 3), (7, 1), (11, 1), (13, 1), (37, 1)] and phi_formula(1024) == 512, 'the calculator presets: phi(30030), phi(999999), phi(1024)')
    A(all(F(phi(m_), m_) == F(phi(n_), n_) for m_ in range(2, 200) for n_ in range(2, 200) if pfs(m_) == pfs(n_)), 'the share phi(n)/n depends only on the prime factors')
    # the count for three primes: strike, add back, subtract once more
    A(all(phi(n_) == n_ - n_ // p - n_ // q - n_ // r_ + n_ // (p * q) + n_ // (p * r_) + n_ // (q * r_) - n_ // (p * q * r_) for n_ in range(2, 3001) if len(pfs(n_)) == 3 for p, q, r_ in [pfs(n_)]), 'the three-prime count up to 3000')
    # Theorem 6: gcd(n - a, n) = gcd(a, n); phi(n) is even for n >= 3; the pairs; the sum of the counted numbers
    A(all(g(n_ - a_, n_) == g(a_, n_) for n_ in range(1, 81) for a_ in range(-n_, 2 * n_ + 1)), 'gcd(n - a, n) = gcd(a, n) up to 80')
    A(all(phi(n_) % 2 == 0 for n_ in range(3, 3001)) and phi(1) % 2 == 1 == phi(2) % 2, 'phi(n) is even from 3 to 3000 and odd for 1 and 2')
    A(all(sorted(n_ - a_ for a_ in cop(n_)) == cop(n_) and all(2 * a_ != n_ for a_ in cop(n_)) and 2 * sum(cop(n_)) == n_ * phi(n_) for n_ in range(3, 400)), 'the pairs a, n - a and the sum n phi(n) / 2 up to 400')
    # Theorem 7: exactly phi(n/d) numbers have gcd(a, n) = d, and a = db matches them with the numbers coprime to n/d
    A(all(len(wg(d, n_)) == phi(n_ // d) and wg(d, n_) == [d * b for b in cop(n_ // d)] for n_ in range(1, 301) for d in divs(n_)), 'Theorem 7 up to 300')
    # Theorem 8: Gauss's sum, and the same count with fractions
    A(all(sum(phi(d) for d in divs(n_)) == n_ for n_ in range(1, 1001)), 'Theorem 8 up to 1000')
    A(all(sorted(n_ // d for d in divs(n_)) == divs(n_) for n_ in range(1, 300)), 'n/d runs over the divisors of n when d does')
    A(all(sum(1 for a_ in range(1, n_ + 1) if F(a_, n_).denominator == d) == phi(d) for n_ in range(1, 121) for d in divs(n_)), 'a denominator d appears phi(d) times among a/n, up to 120')
    # Theorem 9: for n = pq, p + q = n - phi(n) + 1, and p, q are the roots of x^2 - (p + q)x + n
    A(all((s_ := p * q - phi(p * q) + 1) == p + q and (rt := math.isqrt(s_ * s_ - 4 * p * q)) ** 2 == s_ * s_ - 4 * p * q and ((s_ - rt) // 2, (s_ + rt) // 2) == (p, q) for p, q in PQ), 'Theorem 9 for the primes up to 53')
    # the bound for a composite n: phi(n) <= n - sqrt(n), with equality at the square of a prime
    A(all((n_ - phi(n_)) ** 2 >= n_ for n_ in range(4, 3001) if not is_prime(n_)) and all(phi(p * p) == p * p - p for p in PRIMES[:15]) and all(min(pfs(n_)) ** 2 <= n_ for n_ in range(4, 3001) if not is_prime(n_)),
      'phi(n) <= n - sqrt(n) for composite n up to 3000')
    A(all(is_prime(n_) for n_ in range(2, 3001) if (n_ - phi(n_)) ** 2 < n_), 'an n >= 2 with phi(n) > n - sqrt(n) is prime, up to 3000')
    # previews: Euler's theorem and Fermat's little theorem
    A(all(pow(a_, phi(n_), n_) == 1 for n_ in range(2, 121) for a_ in cop(n_)) and all(pow(a_, p - 1, p) == 1 for p in PRIMES[:25] for a_ in range(1, p)), "Euler's theorem up to 120 and Fermat's little theorem up to the 25th prime")
    # the RSA toy numbers of Sheet 5, and the count of usable exponents
    A(phi(55) == 40 == (5 - 1) * (11 - 1) and inv(7, 40) == 23 and 7 * 23 == 161 == 4 * 40 + 1 and phi(40) == 16 == len([e_ for e_ in range(1, 41) if inv(e_, 40) is not None]) and g(7, 40) == 1, 'the toy key: phi(55) = 40, 7 and 23 are inverses modulo 40, and phi(40) = 16')
    # zero divisors modulo n: n - 1 - phi(n)
    A(all(len(zdivs(n_)) == n_ - 1 - phi(n_) for n_ in range(2, 80)), 'there are n - 1 - phi(n) zero divisors modulo n, up to 80')

# ───────── 9. cheat-sheet figures: every label that contains a digit, figure by figure and in order, rebuilt from the numbers ─────────
MINUS, DOT, PHI_, GE_ = '−', '·', 'φ', '≥'
SUP_ = {1: '', 2: '²', 3: '³'}
def pf_lab(n):
    return (' %s ' % DOT).join(str(p) + SUP_[e] for p, e in fz(n))
def strs(L):
    return [str(v) for v in L]
P60 = [p ** e for p, e in fz(60)]
_s221 = 221 - 192 + 1; _r221 = math.isqrt(_s221 ** 2 - 4 * 221); _p221, _q221 = (_s221 - _r221) // 2, (_s221 + _r221) // 2
exp_fig = [
    ['the numbers 1 to 10'] + strs(range(1, 11)) + ['coprime to 10: %s' % J(cop(10)), '%s(10) = %d' % (PHI_, phi(10)), '%s(n): how many of 1, 2, ..., n are coprime to n' % PHI_, 'for n %s 2: the number of units modulo n' % GE_],
    ['12 = %s: strike multiples of 2 and of 3' % pf_lab(12)] + strs(range(1, 13)) + ['multiple of 2', 'multiple of 3', 'left over: %s' % J(cop(12)), 'gcd(a, n) = 1 exactly when', '%s(12) = %d' % (PHI_, phi(12))],
    ['p = 7, a prime'] + strs(range(1, 8)) + ['%s(7) = 7 %s 1 = %d' % (PHI_, MINUS, phi(7)), 'n = 8, composite'] + strs(range(1, 9)) + ['%s(8) = %d, fewer than 8 %s 1 = %d' % (PHI_, phi(8), MINUS, 8 - 1), '%s(n) = n %s 1 exactly when n is prime' % (PHI_, MINUS)],
    ['1 to 27 = 3%s, in rows of 9' % SUP_[3]] + strs(range(1, 28)) + ['every third number is a multiple of 3: %d of them' % len([m for m in range(1, 28) if m % 3 == 0]), '%s(27) = 27 %s %d = %d' % (PHI_, MINUS, 27 // 3, phi(27))],
    ['1 to 15 = 3 %s 5, in rows of 5' % DOT] + strs(range(1, 16)) + ['multiples of 5: %d of them' % len(range(5, 16, 5)), 'multiples of 3: %d of them' % len(range(3, 16, 3)), '15 is in both lists',
        '%s(15) = 15 %s %d %s %d + 1 = %d = %d %s %d' % (PHI_, MINUS, 15 // 5, MINUS, 15 // 3, phi(15), 3 - 1, DOT, 5 - 1)],
    ['36 = %s: count what is struck out' % pf_lab(36), '36 numbers, from 1 to 36', '%s %d multiples of 2' % (MINUS, 36 // 2), '%s %d multiples of 3' % (MINUS, 36 // 3), '+ %d multiples of 6, struck twice' % (36 // 6),
        '%s(36) = 36 %s %d %s %d + %d = %d' % (PHI_, MINUS, 18, MINUS, 12, 6, phi(36)), 'the same as 36 %s (1/2) %s (2/3) = %d' % (DOT, DOT, phi(36))],
    ['60 = %s' % pf_lab(60)] + [s_ for m in P60 for s_ in ('part %d' % m, '%s(%d) = %d' % (PHI_, m, phi(m)))] + ['%s(60) = %s = %d' % (PHI_, (' %s ' % DOT).join(str(phi(m)) for m in P60), phi(60)),
        '60 %s %s = %d' % (DOT, (' %s ' % DOT).join('(%d/%d)' % (p - 1, p) for p in pfs(60)), phi(60)), 'stated here, proved in Sheet 8'],
    ['two ways to split 24', '24 = 3 %s 8 and gcd(3, 8) = %d' % (DOT, g(3, 8)), '%s(3) %s %s(8) = %d %s %d = %d = %s(24) ✓' % (PHI_, DOT, PHI_, phi(3), DOT, phi(8), phi(3) * phi(8), PHI_),
        '24 = 4 %s 6 and gcd(4, 6) = %d' % (DOT, g(4, 6)), '%s(4) %s %s(6) = %d %s %d = %d, but %s(24) = %d ✗' % (PHI_, DOT, PHI_, phi(4), DOT, phi(6), phi(4) * phi(6), PHI_, phi(24))],
    ['a and 12 %s a share the same GCD with 12' % MINUS] + strs(range(1, 12)) + [' and '.join('%d + %d = 12' % (a_, 12 - a_) for a_ in cop(12) if 2 * a_ < 12), 'the %d units make %d pairs' % (phi(12), phi(12) // 2), '%s(n) is even for every n %s 3' % (PHI_, GE_)],
    ['sort 1 to 12 by gcd(a, 12)'] + [s_ for d in divs(12) for s_ in ('gcd %d:' % d, J(wg(d, 12)), '%d = %s(%d)' % (len(wg(d, 12)), PHI_, 12 // d))],
    ['the divisors d of 12 and %s(d)' % PHI_] + [s_ for d in divs(12) for s_ in (str(phi(d)), 'd = %d' % d)] + [' + '.join(str(phi(d)) for d in divs(12)) + ' = %d' % sum(phi(d) for d in divs(12)),
        'n = 10: %s = %d' % (' + '.join(str(phi(d)) for d in divs(10)), sum(phi(d) for d in divs(10)))],
    ['n = 221 = p %s q and %s(n) = %d' % (DOT, PHI_, phi(221)), 'p + q = n %s %s(n) + 1' % (MINUS, PHI_), '221 %s %d + 1 = %d' % (MINUS, phi(221), _s221), 'two numbers with sum %d and product 221' % _s221,
        'p = %d, q = %d' % (_p221, _q221), 'check: %d %s %d = %d, %d %s %d = %d' % (_p221, DOT, _q221, _p221 * _q221, _p221 - 1, DOT, _q221 - 1, (_p221 - 1) * (_q221 - 1))],
]
A(phi(221) == 192 and (_p221, _q221) == (13, 17) and phi(3) * phi(8) == phi(24) != phi(4) * phi(6) and 36 * F(1, 2) * F(2, 3) == phi(36) and 60 * F(1, 2) * F(2, 3) * F(4, 5) == phi(60)
  and [m for m in range(1, 16) if m % 3 == 0 and m % 5 == 0] == [15] and [m for m in range(1, 13) if m % 2 and m % 3] == cop(12) and all(g(12 - a_, 12) == g(a_, 12) for a_ in range(1, 12))
  and len([m for m in range(1, 37) if m % 6 == 0]) == 6 and phi(8) < 8 - 1 and is_prime(7) and not is_prime(8), 'facts the figures state in words')
figs = re.findall(r'<svg.*?</svg>', body_top, flags=re.S)
A(len(figs) == 12 and all('<text' not in s_ for s_ in (tabs_a, tabs_b, practice)), 'twelve figures, all in the cheat sheet')
for fi, (fig, want) in enumerate(zip(figs, exp_fig)):
    got = [_html.unescape(re.sub(r'<[^>]+>', '', t_)).strip() for t_ in re.findall(r'<text[^>]*>(.*?)</text>', fig, flags=re.S)]
    got = [t_ for t_ in got if re.search(r'[0-9]', t_)]
    A(len(got) == len(want), 'figure %d: %d labels with numbers printed, %d expected' % (fi + 1, len(got), len(want)))
    for x_, y_ in zip(got, want):
        A(x_ == y_, 'figure %d: a label reads "%s", expected "%s"' % (fi + 1, x_, y_))
# the colours of the cells: in every strip of numbers, the cells drawn as counted are exactly the numbers coprime to the figure's n
FIG_N = {1: [10], 2: [12], 3: [7, 8], 4: [27], 5: [15], 9: [12]}
for fi, ns in FIG_N.items():
    cells_ = re.findall(r'<rect [^>]*fill="(#?\w+)" stroke="(#\w+)"[^>]*/><text [^>]*fill="(#\w+)"[^>]*>(\d+)</text>', figs[fi - 1])
    runs_, cur = [], []
    for c_ in cells_:
        if int(c_[3]) == 1 and cur:
            runs_.append(cur); cur = []
        cur.append(c_)
    runs_.append(cur)
    runs_ = [r_ for r_ in runs_ if [int(c_[3]) for c_ in r_] == list(range(1, len(r_) + 1)) and len(r_) >= 7]
    A(len(runs_) == len(ns), 'figure %d: %d strips of numbered cells found, %d expected' % (fi, len(runs_), len(ns)))
    for r_, n_ in zip(runs_, ns):
        A(len(r_) in (n_, n_ - 1) and [int(c_[3]) for c_ in r_ if c_[0] == '#D9EBDD'] == [a_ for a_ in cop(n_) if a_ <= len(r_)], 'figure %d: the cells drawn as counted are the numbers coprime to %d' % (fi, n_))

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
_odd = lambda n: [a for a in range(1, n + 1) if a % 2]
# ── cheat sheet ──
tie('body_top.html [The test: look at the prime factors', [6, 18], body_top, 'Being coprime to $12$ means being odd and not a multiple of $3$, and that is also what being coprime to $6$ or to $18$ means',
    pfs(12) == pfs(6) == pfs(18) == [2, 3] and cop(12) == [a for a in range(1, 13) if a % 2 and a % 3])
tie('body_top.html [Sorting $1$ to $n$ by the GCD', [12, 10], body_top, 'For $n = 12$ and $d = 2$ they are $%s$, and $\\varphi(6) = %d$' % (J(wg(2, 12)), phi(12 // 2)), len(wg(2, 12)) == phi(6))
tie('body_top.html [Facts to keep straight', [5], body_top, '$9$ is coprime to $10$, and the prime $5$ is not', g(9, 10) == 1 and not is_prime(9) and is_prime(5) and g(5, 10) > 1)
# ── tab 1 ──
tie('tabs_a.html [Which numbers from $1$ to $n$ are coprime', [37, 97, 30, 60], tabs_a, 'Compare a prime such as $37$ or $97$ with a number that has many small prime factors, such as $30$ or $60$',
    is_prime(37) and is_prime(97) and pfs(30) == [2, 3, 5] == pfs(60))
tie('tabs_a.html [Which numbers from $1$ to $n$ are coprime', [120], tabs_a, 'The page takes $n$ from $1$ to $120$', 'id="ug-n" min="1" max="120"' in tabs_a)
tie('tabs_a.html [The same fact in Sheet 5', [8], tabs_a, 'Modulo $7$ the six classes $%s$ are all units, and modulo $8$ only $%s$ are' % (J(cop(7)), J(cop(8))), len(cop(7)) == 6 == 7 - 1 and len(cop(8)) < 8 - 1)
tie('tabs_a.html [Common mistakes and what to check Counting', [10], tabs_a, '$\\varphi(10)$ counts $%s$ and not $10$' % J(cop(10)), g(10, 10) == 10)
tie('tabs_a.html [Common mistakes and what to check Counting', [4], tabs_a, '$\\varphi(12)$ is the number $%d$. The list $%s$ is what it counts' % (phi(12), J(cop(12))))
tie('tabs_a.html [Common mistakes and what to check Counting', [14], tabs_a, '$\\varphi(15) = %d$, not $14$' % phi(15), 15 - 1 == 14 and not is_prime(15))
tie('tabs_a.html [Common mistakes and what to check Counting', [30], tabs_a, 'For $n = 30$ that is the multiples of %s, with no GCD computed' % AND(pfs(30)))
tie('tabs_a.html [Strike the multiples of $p$ from $1$ to $p^k$', [128], tabs_a, 'The page takes prime powers up to $128$',
    max(int(a_) ** int(b_) for a_, b_ in re.findall(r'(\d+): ?(\d+)', re.search(r'PK_MAX = \{([^}]*)\}', appjs).group(1))) == 128)
# ── tab 3 ──
tie('tabs_b.html [Strike the multiples of $p$ and of $q$ from $1$ to $pq$', [13], tabs_b, 'The page takes two different primes up to $13$', 'TP_PRIMES = [2, 3, 5, 7, 11, 13]' in appjs)
tie('tabs_b.html [Reading the proof with numbers', [5, 11], tabs_b, 'Sheet 5 previewed RSA with $p = 5$ and $q = 11$ and used the number $(p - 1)(q - 1) = 40$. That number is $\\varphi(55) = 4 \\cdot 10 = 40$: the number of units modulo $55$',
    (5 - 1) * (11 - 1) == 40 == phi(5 * 11) == len(cop(55)))
tie('tabs_b.html [&#9654; Why each column', [3, 4, 5], tabs_b, 'For $p = 5$ and $q = 3$ the multiples $%s$ sit in columns $%s$' % (J(3 * i for i in range(1, 6)), J((3 * i - 1) % 5 + 1 for i in range(1, 6))),
    sorted((3 * i - 1) % 5 + 1 for i in range(1, 6)) == [1, 2, 3, 4, 5])
tie('tabs_b.html [Worked example: three routes to one answer', [7, 9], tabs_b, 'They are the numbers that end in $1$, $3$, $7$ or $9$', cop(100) == [a for a in range(1, 101) if a % 10 in (1, 3, 7, 9)] and phi(100) == 40)
tie('tabs_b.html [$\\varphi(n)$ from the prime-power form', [999999], tabs_b, 'The page takes $n$ from $1$ to $999{,}999$', 'id="tc-n" min="1" max="999999"' in tabs_b)
tie('tabs_b.html [Writing it up: what a complete answer shows', [3], tabs_b, '$\\varphi(n)$ is even from $n = 3$ on (Theorem 6)', all(phi(n) % 2 == 0 for n in range(3, 400)) and phi(1) % 2 == 1 == phi(2) % 2)
# ── tab 4 ──
tie('tabs_b.html [Sort $1$ to $n$ by the GCD with $n$', [72], tabs_b, 'The page takes $n$ from $1$ to $72$', 'id="sg-n" min="1" max="72"' in tabs_b)
tie('tabs_b.html [The pairs for $n = 30$', [30], tabs_b, 'The eight counted numbers $%s$ form four pairs with sum $30$: %s' % (J(cop(30)), ', '.join('$%d + %d$' % (a, 30 - a) for a in cop(30) if a < 15)[::-1].replace(' ,', ' dna ', 1)[::-1]),
    len(cop(30)) == 8 and len([a for a in cop(30) if a < 15]) == 4)
tie('tabs_b.html [How many numbers have a given GCD with $n$?', [12, 4, 8], tabs_b, 'For $n = 12$ and $d = 4$ the numbers are $%s$, and $\\varphi(3) = %d$' % (J(wg(4, 12)), phi(12 // 4)), len(wg(4, 12)) == phi(3))
tie('tabs_b.html [Worked example Given $n = 221$', [5, 11], tabs_b, 'Sheet 5 previewed it with $p = 5$, $q = 11$ and $\\varphi(55) = 40$', phi(5 * 11) == 40 == (5 - 1) * (11 - 1))
tie('tabs_b.html [&#9654; A bound for composite numbers', [192], tabs_b, 'For $n = 221$ it says $\\varphi(221) \\le 221 - \\sqrt{221} \\approx 206.1$, and the true value is $%d$' % phi(221), phi(221) == 192 and abs(221 - math.sqrt(221) - 206.1) < 0.05)
# ── tab 5 ──
tie('tabs_b.html [&#9654; Show solution Given The four numbers $97$', [10], tabs_b, '$97$ is prime: it is not divisible by %s, and those are all the primes up to $\\sqrt{97}$, which is less than $10$' % AND([p for p in PRIMES if p * p <= 97]).replace(' and ', ' or '),
    is_prime(97) and 97 < 10 * 10 and [p for p in PRIMES if p < 10] == [2, 3, 5, 7])
tie('tabs_b.html [&#9654; Show solution Given $60 = 2^2 \\cdot 3 \\cdot 5$', [6, 10, 15, 30, 20, 12, 4], tabs_b,
    'Strike the multiples of $2$, $3$ and $5$: $%d$, $%d$ and $%d$ numbers. Add back the multiples of $6$, $10$ and $15$: $%d$, $%d$ and $%d$ numbers. Subtract the multiples of $30$: $%d$ numbers.' % tuple(60 // v for v in (2, 3, 5, 6, 10, 15, 30)),
    pfs(60) == [2, 3, 5] and (2 * 3, 2 * 5, 3 * 5, 2 * 3 * 5) == (6, 10, 15, 30))
# ── practice ──
tie('practice.html [Quick practice', [10, 200], practice, 'Each question gives a number $n$ from $10$ to $200$', 'n = randInt(10, 200)' in appjs)
# ── flashcards ──
fc_tie(5, [12, 3], 'For $n = 12$: $a$ must be odd and not a multiple of $3$', pfs(12) == [2, 3])
fc_tie(9, [4, 3], '<strong>$%d$.</strong> The numbers are $%s$: odd and not multiples of $3$' % (phi(12), J(cop(12))), cop(12) == [a for a in range(1, 13) if a % 2 and a % 3])
fc_tie(10, [8, 3, 5], '<strong>$%d$.</strong> Strike the multiples of %s. Left: $%s$' % (phi(30), AND(pfs(30)), J(cop(30))))
fc_tie(12, [12, 3, 6, 18, 24], '<strong>Numbers with the same prime factors, $2$ and $3$.</strong> For example $6$, $18$ and $24$. The test is: odd and not a multiple of $3$', all(pfs(v) == [2, 3] for v in (12, 6, 18, 24)))
fc_tie(23, [4], '<strong>Only the multiples of $3$ are struck: %s.</strong> So $\\varphi(9) = 9 - 3 = 6$, not $4$' % AND(shr(9)), (3 - 1) ** 2 == 4 and phi(9) == 6)
fc_tie(24, [9, 3, 6], 'Modulo $9$: %s' % AND(zdivs(9)), len(zdivs(9)) == 3 ** (2 - 1) - 1)
fc_tie(35, [40], '<strong>$%d$.</strong> $100 = 2^2 \\cdot 5^2$, and $\\varphi(4) \\cdot \\varphi(25) = 2 \\cdot 20$' % phi(100), phi(4) * phi(25) == phi(100))
fc_tie(41, [12, 4, 8], 'For $n = 12$ and $d = 4$: the numbers %s, and $\\varphi(3) = %d$' % (AND(wg(4, 12)), phi(3)), len(wg(4, 12)) == phi(12 // 4))
fc_tie(47, [12], 'For $n = 12$: $%s = %d$' % (' + '.join(map(str, cop(12))), sum(cop(12))), 2 * sum(cop(12)) == 12 * phi(12))
fc_tie(55, [15], 'Modulo $15$: $14 - 8 = 6$', len(zdivs(15)) == 6 == 15 - 1 - phi(15) and phi(15) == 8)
fc_tie(60, [12, 18], 'For $12$ and $18$ it is $\\frac{1}{3}$', F(phi(12), 12) == F(phi(18), 18) == F(1, 3))
# ── quizzes ──
tie('qa q7', [30], QA[6]['exp'], 'For three or more prime factors the sheet checks it by counting, as for $30$', len(pfs(30)) == 3 and phi(30) == phi(2) * phi(3) * phi(5) and 'by counting' in tabs_b)
tie('qa q9', [4], QA[8]['exp'], 'Multiplying the four totients gives $%d$' % math.prod(phi(d) for d in divs(6)), len(divs(6)) == 4)
tie('qb q1', [35], QB[0]['exp'], 'The value $35$ is $n - 1$, which is right only for a prime. $18$ strikes only the even numbers and forgets the multiples of $3$. $4$ is $\\varphi(6) \\cdot \\varphi(6)$, a product over parts that are not coprime',
    36 - 1 == 35 and 36 - 36 // 2 == 18 and phi(6) * phi(6) == 4 and g(6, 6) > 1 and 6 * 6 == 36)
tie('qb q2', [124, 64], QB[1]['exp'], 'The value $124$ is $n - 1$, the formula for a prime. $64$ is $(5 - 1)^3$, which raises $p - 1$ to the power $k$. $25$ is the number of multiples of $5$ from $1$ to $125$',
    125 - 1 == 124 and (5 - 1) ** 3 == 64 and 125 // 5 == 25)
tie('qb q3', [90, 71, 78], QB[2]['exp'], 'The value $90$ treats $91$ as a prime. $71$ is $91 - 13 - 7$, which forgets to add back the number $91$ that was struck twice. $78$ is $91 - 13$, which strikes the multiples of $7$ only',
    91 - 1 == 90 and 91 - 13 - 7 == 71 and 91 - 13 == 78 and 91 // 7 == 13 and 91 // 13 == 7)
tie('qb q5', [8, 16, 20, 28, 44], QB[4]['exp'], 'The numbers are $%s$. The value $2$ is $\\varphi(4)$, the totient of $d$ and not of $\\frac{n}{d}$. $12$ counts every multiple of $4$ up to $48$, including $8$ and $12$, whose GCD with $48$ is larger than $4$. $16$ is $\\varphi(48)$, the count for a GCD of $1$' % J(wg(4, 48)),
    phi(4) == 2 and 48 // 4 == 12 and g(8, 48) > 4 and g(12, 48) > 4 and phi(48) == 16)
tie('qb q6', [16], QB[5]['exp'], 'The rule does not apply to them, and each gives $16$, half of the true value', phi(4) * phi(30) == 16 == phi(10) * phi(12) == phi(2) * phi(60) and phi(120) == 32)
tie('qb q7', [19, 15], QB[6]['exp'], 'The value $12$ is the sum of the other five totients, not what is left. $19$ is $n - 1$, which is right only for a prime. $10$ counts the odd numbers and forgets to strike $5$ and $15$',
    sum(phi(d) for d in divs(20)[:-1]) == 12 and len(divs(20)) == 6 and 20 - 1 == 19 and len(_odd(20)) == 10 and [a for a in _odd(20) if g(a, 20) > 1] == [5, 15])
tie('qb q8', [27, 26, 347], QB[7]['exp'], 'The value $27$ leaves out the $+1$, $26$ subtracts $1$ where it should be added, and $347$ is $187 + 160$', 187 - 160 == 27 and 187 - 160 - 1 == 26 and 187 + 160 == 347)
tie('qb q10', [39, 5], QB[9]['exp'], 'The value $40$ counts every exponent, including even ones such as $2$, which has no inverse modulo $40$. $39$ would be right if $40$ were prime. $20$ strikes the even exponents and forgets the multiples of $5$',
    inv(2, 40) is None and 40 - 1 == 39 and 40 - 40 // 2 == 20 and pfs(40) == [2, 5])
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
            nums = {int(v) for v in re.findall(r'\d+', re.sub(r'_\{[^}]*\}|_\d|\^\{-1\}', '', stmt))}
            if needs_ctx(stmt) and not letters(stmt):
                ctx = ctx or nearest_mod(text, mm.start(), mm.end())
            if PHI1.fullmatch(stmt):
                asked.append(int(PHI1.fullmatch(stmt).group(1)))
            if evaluate(stmt, ctx):
                known |= nums
                stated |= {int(v) for v in PHI1.findall(stmt)}
                if ctx is not None and needs_ctx(stmt):
                    known.add(ctx)                       # the modulus the statement was read with
            elif MENTION.fullmatch(stmt):
                weak.append((stmt, nums))
    return known, weak, stated, asked
READ = [read_unit(label, text) for label, text in UNITS]
# A totient that is only named ("Find $\\varphi(36)$") has its value stated in the same unit, or, for the question of a worked
# example, in the solution that follows; or it is on the reviewed list above.
phi_asked = 0
for ui, (label, text) in enumerate(UNITS):
    known, weak, stated, asked = READ[ui]
    if re.match(r'tabs_b\.html \[Example \d+:', label) and ui + 1 < len(UNITS) and 'Show solution' in UNITS[ui + 1][0]:
        stated = stated | READ[ui + 1][2]
    for n_ in asked:
        phi_asked += 1
        if n_ not in stated and not any(label.startswith(k) and v == n_ for k, v in PHI_OK):
            A(False, '%s: $\\varphi(%d)$ is named, and no checked statement of its unit gives its value' % (label, n_))
A(phi_asked >= 40, 'only %d named totients were looked up (expected at least 40)' % phi_asked)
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
# The sweep (s6_sweep.py) finds these. Each one is rebuilt here from its numbers and has to be on the page as written,
# with the condition that makes it the right sentence.
def said(src, text, cond=True):
    A(cond and text in src, 'expected text not found (or its condition is false): ' + text)
def said_n(src, text, times, cond=True):
    A(cond and src.count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))
# ── sentences the number sweep turned up: each is rebuilt from computed values ──
_W = {}
def sw(src, text, cond=True, times=1):
    """said() on text with its white space normalised; the sentence has to be printed exactly `times` times."""
    if id(src) not in _W:
        _W[id(src)] = ' '.join(src.split())
    A(cond and _W[id(src)].count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))
CD = rd('content_data.py')
_R = range
def _units(n):
    return [a for a in range(n) if inv(a, n) is not None]
_PPK = [(p, k) for p in (2, 3, 5, 7) for k in (1, 2, 3, 4)]
_PQ = [(p, q) for p in (2, 3, 5, 7, 11) for q in (2, 3, 5, 7, 11) if p != q]
_DEF = all(phi(n) == len([a for a in _R(1, n + 1) if g(a, n) == 1]) for n in _R(1, 80))
_UNITS = all(phi(n) == len(_units(n)) for n in _R(2, 80)) and all((inv(a, n) is not None) == (g(a, n) == 1) for n in _R(2, 40) for a in _R(n))
_T1 = all((g(a, n) == 1) == all(a % p for p in pfs(n)) for n in _R(2, 61) for a in _R(0, 2 * n))
_T2 = all((phi(n) == n - 1) == is_prime(n) for n in _R(2, 300)) and all(cop(p) == list(_R(1, p)) for p in PRIMES[:30])
_COMP = all(phi(n) <= n - 2 for n in _R(4, 400) if not is_prime(n)) and all(g(c, n) == c > 1 for n in _R(4, 200) if not is_prime(n) for c in divs(n)[1:-1])
_T3 = all(phi(p ** k) == p ** k - p ** (k - 1) == p ** (k - 1) * (p - 1) == p ** k * (1 - F(1, p)) for p, k in _PPK)
_MULTPK = all([m for m in _R(1, p ** k + 1) if g(m, p ** k) > 1] == [p * i for i in _R(1, p ** (k - 1) + 1)] for p, k in _PPK)
_RUNS = all(len([m for m in _R(s, s + p) if m % p == 0]) == 1 for p in (2, 3, 5, 7) for s in _R(1, 60))
_T4 = all(phi(p * q) == p * q - q - p + 1 == (p - 1) * (q - 1) for p, q in _PQ)
_FAM = all([m for m in _R(1, p * q + 1) if m % p == 0] == [p * i for i in _R(1, q + 1)] and len(set(_R(p, p * q + 1, p)) | set(_R(q, p * q + 1, q))) == q + p - 1
           and [m for m in _R(1, q + 1) if (p * m) % q == 0] == [q] for p, q in _PQ)
_T5 = all(phi(n) == n - n // p - n // q + n // (p * q) == n * (1 - F(1, p)) * (1 - F(1, q)) == phi(p ** j) * phi(q ** k)
          for p in (2, 3, 5) for q in (3, 5, 7) if p < q for j in (1, 2, 3) for k in (1, 2) for n in [p ** j * q ** k])
_PRODF = all(phi(n) == n * math.prod(1 - F(1, p) for p in pfs(n)) == math.prod(p ** e - p ** (e - 1) for p, e in fz(n)) for n in _R(1, 400))
_MULT = all(phi(m * n) == phi(m) * phi(n) for m in _R(1, 31) for n in _R(1, 31) if g(m, n) == 1) and phi(4 * 6) != phi(4) * phi(6)
_EVEN3 = all(phi(n) % 2 == 0 for n in _R(3, 400)) and [n for n in _R(1, 600) if phi(n) % 2] == [1, 2] and phi(1) == phi(2) == 1
_PAIRS = all(1 <= n - a <= n - 1 and g(n - a, n) == 1 and 2 * a != n for n in _R(3, 200) for a in cop(n)) and [(a, n) for n in _R(1, 200) for a in cop(n) if 2 * a == n] == [(1, 2)]
_SUMC = all(2 * sum(cop(n)) == n * phi(n) for n in _R(3, 400))
_T7 = all(wg(d, n) == [d * b for b in cop(n // d)] and len(wg(d, n)) == phi(n // d) for n in _R(1, 200) for d in divs(n)) and all(wg(1, n) == cop(n) for n in _R(1, 100))
_T8 = all(sum(phi(d) for d in divs(n)) == n for n in _R(1, 300))
_FRAC = all(sum(1 for a in _R(1, n + 1) if F(a, n).denominator == d) == phi(d) for n in _R(1, 80) for d in divs(n)) and all((F(a, n).denominator == n) == (g(a, n) == 1) for n in _R(1, 80) for a in _R(1, n + 1))
_ZD = all(len(zdivs(n)) == n - 1 - phi(n) for n in _R(2, 80)) and all(zdivs(p ** k) == [m for m in _R(1, p ** k) if m % p == 0] and len(zdivs(p ** k)) == p ** (k - 1) - 1 for p, k in _PPK if p ** k <= 130)
_EULER = all(pow(a, phi(n), n) == 1 for n in _R(2, 121) for a in cop(n))
_FERMAT = all(pow(a, p - 1, p) == 1 for p in PRIMES[:25] for a in _R(1, p))
_ONE = all(g(1, n) == 1 for n in _R(1, 300)) and [n for n in _R(1, 300) if g(n, n) == 1] == [1] and all(g(n, n) == n > 1 for n in _R(2, 200))
_221 = phi(221) == 192 and 221 - 192 + 1 == 30 and 13 + 17 == 30 and 13 * 17 == 221 and len(fz(221)) == 2
_SPLIT36 = [(4, 9), (6, 6), (2, 18), (3, 12)]
sw(body_top, 'Sheet 5 showed that a class $a$ has an inverse modulo $n$ exactly when $\\gcd(a, n) = 1$, and it called such a class a unit.', _UNITS)
sw(body_top, 'The number of integers $a$ with $1 \\le a \\le n$ and $\\gcd(a, n) = 1$.', _DEF)
sw(body_top, 'These are the classes with $\\gcd(a, n) = 1$, so for $n \\ge 2$ there are $\\varphi(n)$ units modulo $n$.</td>', _UNITS)
sw(body_top, 'Integers greater than $1$ whose only positive divisors are $1$ and themselves (Sheet 4).', all(is_prime(n) == (n > 1 and divs(n) == [1, n]) for n in _R(1, 300)))
sw(body_top, 'Example: from $1$ to $12$ there are $\\frac{12}{3} = 4$ multiples of $3$, namely $3, 6, 9, 12$.</td>', [m for m in _R(1, 13) if m % 3 == 0] == [3, 6, 9, 12] and F(12, 3) == 4)
sw(body_top, '$\\prod_{p \\mid 12}\\left(1 - \\frac{1}{p}\\right) = \\left(1 - \\frac{1}{2}\\right)\\left(1 - \\frac{1}{3}\\right)$.</td>', pfs(12) == [2, 3] and (1 - F(1, 2)) * (1 - F(1, 3)) * 12 == phi(12))
sw(body_top, '$\\gcd(a, n) = 1$ exactly when no prime factor of $n$ divides $a$, and $\\varphi(n) = n - 1$ exactly when $n$ is prime.', _T1 and _T2)
sw(body_top, '$\\varphi(n)$ is even for $n \\ge 3$, exactly $\\varphi\\left(\\frac{n}{d}\\right)$ numbers from $1$ to $n$ have $\\gcd(a, n) = d$, and $\\sum_{d \\mid n} \\varphi(d) = n$.', _EVEN3 and _T7 and _T8)
sw(body_top, '<span class="cs-k">Math</span>$\\varphi(n)$ is the number of integers $a$ with $1 \\le a \\le n$ and $\\gcd(a, n) = 1$.', _DEF)
sw(body_top, '<span class="cs-k">Plain English</span>Write out $1$ to $n$, cross out every number that shares a factor with $n$, and count what is left.</p>', _DEF)
sw(body_top, '<span class="cs-k">Math</span>$\\gcd(a, n) = 1$ exactly when no prime factor of $n$ divides $a$.', _T1)
sw(body_top, 'For $n = 12 = 2^2 \\cdot 3$, strike the multiples of $2$ and the multiples of $3$.', fz(12) == [(2, 2), (3, 1)] and [m for m in _R(1, 13) if m % 2 and m % 3] == cop(12))
sw(body_top, '<span class="cs-k">Math</span>For a prime $p$, every number from $1$ to $p - 1$ is coprime to $p$, so $\\varphi(p) = p - 1$.', _T2)
sw(body_top, 'A composite $n$ loses at least one number more, so $\\varphi(n) = n - 1$ exactly when $n$ is prime.', _T2 and _COMP)
sw(body_top, '$\\varphi(8) = 4$, which is less than $7$.</p>', phi(8) == 4 < 7 == 8 - 1)
sw(body_top, '<span class="cs-k">Math</span>From $1$ to $p^k$, the numbers that are not coprime to $p^k$ are the multiples of $p$, and there are $p^{k - 1}$ of them.', _MULTPK)
sw(body_top, '$\\varphi(n) = n - \\frac{n}{p} - \\frac{n}{q} + \\frac{n}{pq}$, which factors as $n\\left(1 - \\frac{1}{p}\\right)\\left(1 - \\frac{1}{q}\\right)$.', _T5)
sw(body_top, '<span class="cs-k">Math</span>If $n = p_1^{e_1} \\cdots p_r^{e_r}$, then $\\varphi(n) = \\varphi(p_1^{e_1}) \\cdots \\varphi(p_r^{e_r}) = n \\prod_{p \\mid n}\\left(1 - \\frac{1}{p}\\right)$.', _PRODF)
sw(body_top, 'Or start from $n$ and multiply by $\\frac{p - 1}{p}$ once for each prime factor $p$.</p>', _PRODF)
sw(body_top, '<span class="cs-k">Math</span>$\\varphi(mn) = \\varphi(m)\\,\\varphi(n)$ holds when $\\gcd(m, n) = 1$ and can fail otherwise.', _MULT)
sw(body_top, 'For $n \\ge 3$ the two are different numbers, so the numbers counted by $\\varphi(n)$ split into pairs and $\\varphi(n)$ is even.', _EVEN3 and _PAIRS)
sw(body_top, 'The only values of $n$ with an odd $\\varphi(n)$ are $1$ and $2$.</p>', _EVEN3)
sw(body_top, '$n = 221$ and $\\varphi(n) = 192$ give $p + q = 30$, and $x^2 - 30x + 221 = (x - 13)(x - 17)$.</p>', _221)
sw(body_top, 'The number $1$ is always counted.', _ONE)
sw(body_top, 'The number $n$ is counted only when $n = 1$.</li>', _ONE)
sw(body_top, 'It is not $p^k - 1$ and not $(p - 1)^k$:', all(phi(p ** k) != p ** k - 1 and phi(p ** k) != (p - 1) ** k for p in (2, 3, 5, 7) for k in (2, 3, 4)))
sw(body_top, 'In $n \\prod_{p \\mid n}\\left(1 - \\frac{1}{p}\\right)$ each prime factor appears once, whatever its exponent:', _PRODF)
sw(tabs_a, 'Counting for $n = 10$</div>From $1$ to $10$, the numbers coprime to $10$ are $1, 3, 7, 9$. So $\\varphi(10) = 4$. The struck numbers are $2, 4, 5, 6, 8, 10$.', cop(10) == [1, 3, 7, 9] and [a for a in _R(1, 11) if g(a, 10) > 1] == [2, 4, 5, 6, 8, 10])
sw(tabs_a, '$$\\boxed{\\begin{aligned} \\varphi(n) =\\ & \\text{how many } a \\text{ from } 1 \\text{ to } n \\\\ & \\text{have } \\gcd(a, n) = 1 \\end{aligned}}$$', _DEF)
sw(tabs_a, 'Counting for $n = 9$</div>From $1$ to $9$, the numbers coprime to $9$ are $1, 2, 4, 5, 7, 8$.', cop(9) == [1, 2, 4, 5, 7, 8])
sw(tabs_a, 'By Sheet 5, Theorem 1, the class of $a$ is a unit modulo $n$ exactly when $\\gcd(a, n) = 1$.', _UNITS)
sw(tabs_a, 'The classes modulo $n$ can be named $0, 1, \\ldots, n - 1$ or just as well $1, 2, \\ldots, n$, because $n \\equiv 0 \\pmod n$.', all(sorted(a % n for a in _R(1, n + 1)) == list(_R(n)) for n in _R(1, 60)))
sw(tabs_a, 'The number $n$ itself is never counted, because $\\gcd(n, n) = n$, which is greater than $1$.</p>', _ONE)
sw(tabs_a, 'The only number from $1$ to $1$ is $1$, and $\\gcd(1, 1) = 1$, so $\\varphi(1) = 1$.', cop(1) == [1] and g(1, 1) == 1 and phi(1) == 1)
sw(tabs_a, 'Sheet 5 previewed $\\varphi(n)$ by counting from $1$ to $n - 1$.', all(len([a for a in _R(1, n) if g(a, n) == 1]) == phi(n) for n in _R(2, 300)))
sw(tabs_a, 'For every $n \\ge 2$ that gives the same number, because $n$ is not counted.', all(len([a for a in _R(1, n) if g(a, n) == 1]) == phi(n) for n in _R(2, 300)) and len([a for a in _R(1, 1) if g(a, 1) == 1]) != phi(1))
sw(tabs_a, 'Counting up to $n$ also gives $\\varphi(1) = 1$, the value that Gauss\'s sum in <a href="#" onclick="goTab(\'t4\'); return false;">tab 4</a> needs.</p>', phi(1) == 1 and sum(phi(d) for d in divs(1)) == 1)
sw(tabs_a, 'At a prime, $\\varphi(n) = n - 1$.</strong>', _T2)
sw(tabs_a, 'From $n = 3$ on, every value is even.</strong>', _EVEN3)
sw(tabs_a, 'The integers $a$ and $n$ satisfy $\\gcd(a, n) = 1$ if and only if</p>', _T1)
sw(tabs_a, 'For $n = 12 = 2^2 \\cdot 3$ the prime factors are $2$ and $3$, and the numbers from $1$ to $12$ that are neither even nor a multiple of $3$ are $1, 5, 7, 11$.</p>', pfs(12) == [2, 3] and [m for m in _R(1, 13) if m % 2 and m % 3] == [1, 5, 7, 11])
sw(tabs_a, 'By steps 1 and 2, $g &gt; 1$ exactly when some prime factor of $n$ divides $a$.', _T1)
sw(tabs_a, 'A GCD is at least $1$, so $g = 1$ exactly when no prime factor of $n$ divides $a$.</p>', _T1)
sw(tabs_a, 'For $n = 12$ and $a = 10$: $g = \\gcd(10, 12) = 2$. Its prime divisor $2$ divides both $12$ and $10$, so $10$ is struck when the multiples of $2$ are struck.', g(10, 12) == 2 and is_prime(2) and 12 % 2 == 0 == 10 % 2)
sw(tabs_a, '$35$ is odd, and $35 = 11 \\cdot 3 + 2$ is not a multiple of $3$.', 35 % 2 == 1 and 35 == 11 * 3 + 2 and 35 % 3 == 2)
sw(tabs_a, 'So $\\gcd(35, 12) = 1$.</div>', g(35, 12) == 1)
sw(tabs_a, 'By Theorem 1, strike every multiple of $2$, of $3$ and of $5$ from the list $1, 2, \\ldots, 30$.</li>', pfs(30) == [2, 3, 5])
sw(tabs_a, 'Striking the multiples of $2$ leaves the odd numbers $1, 3, 5, \\ldots, 29$.</li>', [m for m in _R(1, 31) if m % 2] == list(_R(1, 30, 2)))
sw(tabs_a, 'Of those, strike the multiples of $3$, which are $3, 9, 15, 21, 27$, and the multiples of $5$, which are $5, 15, 25$.</li>', [m for m in _R(1, 31, 2) if m % 3 == 0] == [3, 9, 15, 21, 27] and [m for m in _R(1, 31, 2) if m % 5 == 0] == [5, 15, 25])
sw(tabs_a, 'The numbers $12 = 2^2 \\cdot 3$ and $18 = 2 \\cdot 3^2$ have the same prime factors, $2$ and $3$.', pfs(12) == pfs(18) == [2, 3] and fz(12) == [(2, 2), (3, 1)] and fz(18) == [(2, 1), (3, 2)])
sw(tabs_a, 'So one test serves both: odd, and not a multiple of $3$.', all(cop(n) == [m for m in _R(1, n + 1) if m % 2 and m % 3] for n in (12, 18)))
sw(tabs_a, 'From $1$ to $12$ that leaves $4$ numbers, and from $1$ to $18$ it leaves $6$.', phi(12) == 4 and phi(18) == 6 and F(4, 12) == F(6, 18) == F(1, 3))
sw(tabs_a, '$\\varphi(n) = n - 1$ if and only if $n$ is prime.</p>', _T2)
sw(tabs_a, 'A composite $n$ has $\\varphi(n) \\le n - 2$: for example $\\varphi(9) = 6$ and $\\varphi(15) = 8$.</p>', _COMP and phi(9) == 6 <= 9 - 2 and phi(15) == 8 <= 15 - 2 and not is_prime(9) and not is_prime(15))
sw(tabs_a, 'For a composite number, a proper factor is struck as well, so the count drops below $n - 1$.</p>', _COMP)
sw(tabs_a, 'So the $p - 1$ numbers $1, 2, \\ldots, p - 1$ are counted and $p$ is not:', _T2)
sw(tabs_a, 'Then $c$ divides $n$, so $\\gcd(c, n) = c$, which is greater than $1$: the number $c$ is not counted.', _COMP)
sw(tabs_a, 'These are two different numbers from $1$ to $n$, so at most $n - 2$ numbers are counted:', _COMP)
sw(tabs_a, '$\\varphi(n) \\le n - 2$.</p>', _COMP)
sw(tabs_a, 'If it is prime, $\\varphi(n) = n - 1$ by step 1.', _T2)
sw(tabs_a, 'If it is composite, $\\varphi(n) \\le n - 2$ by step 2.', _COMP)
sw(tabs_a, 'So $\\varphi(n) = n - 1$ exactly when $n$ is prime.</p>', _T2)
sw(tabs_a, '$1 \\le \\varphi(n) \\le n - 1$.', all(1 <= phi(n) <= n - 1 for n in _R(2, 600)))
sw(tabs_a, 'The number $1$ is always counted and the number $n$ never is.', _ONE)
sw(tabs_a, 'The top value $n - 1$ is reached only by primes.</p>', _T2)
sw(tabs_a, 'For $n \\ge 2$, $\\gcd(n, n) = n$, so $n$ is never counted.', _ONE)
sw(tabs_a, '$\\gcd(1, n) = 1$ for every $n$, so $1$ is always counted.</li>', _ONE)
sw(tabs_a, '$2$ and $3$ are prime but share a factor with $12$, and $1$ is coprime to $12$ but not prime.</li>', is_prime(2) and is_prime(3) and g(2, 12) > 1 and g(3, 12) > 1 and g(1, 12) == 1 and not is_prime(1))
sw(tabs_a, 'Remove the multiples of $3$, which are $3$, $9$ and $15$.', [m for m in _R(1, 19, 2) if m % 3 == 0] == [3, 9, 15])
sw(tabs_a, 'Raise the exponent and watch what stays the same: in every run of $p$ numbers in a row, one is struck and $p - 1$ are left.', _RUNS)
sw(tabs_a, 'The only positive divisors of $p$ are $1$ and $p$, and $q &gt; 1$, so $q = p$.</p>', all(divs(p) == [1, p] for p in PRIMES[:40]))
sw(tabs_a, 'It lies between $1$ and $p^k$ exactly when $1 \\le m \\le p^{k - 1}$.', _MULTPK)
sw(tabs_a, 'So the multiples of $p$ from $1$ to $p^k$ are $p \\cdot 1,\\ p \\cdot 2,\\ \\ldots,\\ p \\cdot p^{k - 1}$, and there are $p^{k - 1}$ of them.</p>', _MULTPK)
sw(tabs_a, 'Of the $p^k$ numbers from $1$ to $p^k$, exactly $p^{k - 1}$ are not counted.', _MULTPK and _T3)
sw(tabs_a, 'A power of $2$</div>For $32 = 2^5$: the struck numbers are the $16$ even numbers. So $\\varphi(32) = 32 - 16 = 16$, the number of odd numbers below $32$.', 32 == 2 ** 5 and len(_R(2, 33, 2)) == 16 == len(_R(1, 32, 2)) == phi(32))
sw(tabs_a, 'The share $\\frac{p - 1}{p}$ of the numbers is left.', _T3)
sw(tabs_a, '$1$ to $p$, then $p + 1$ to $2p$, and so on.', all(len(_R(1, p + 1)) == p == len(_R(p + 1, 2 * p + 1)) for p in (2, 3, 5, 7)))
sw(tabs_a, 'There are $p^{k - 1}$ runs.', all(p ** k // p == p ** (k - 1) for p, k in _PPK))
sw(tabs_a, 'Each run ends in a multiple of $p$ and contains no other, so each run keeps $p - 1$ numbers.', _RUNS)
sw(tabs_a, 'That is $p^{k - 1}(p - 1)$ in all, and it is what the grid above shows.</p>', _T3)
sw(tabs_a, 'For a power of $2$, half of the numbers are left.</strong>', all(F(phi(2 ** k), 2 ** k) == F(1, 2) for k in _R(1, 12)))
sw(tabs_a, 'Down the table for $3$: $2$, $6$, $18$, $54$, $162$.', [phi(3 ** k) for k in _R(1, 6)] == [2, 6, 18, 54, 162])
sw(tabs_a, 'It is $\\frac{p - 1}{p}$: one half for powers of $2$, two thirds for powers of $3$, four fifths for powers of $5$.</li>', F(2 - 1, 2) == F(1, 2) and F(3 - 1, 3) == F(2, 3) and F(5 - 1, 5) == F(4, 5) and _T3)
sw(tabs_a, 'There are $n - 1$ nonzero classes and $\\varphi(n)$ of them are units, so the number of zero divisors is $n - 1 - \\varphi(n)$.</p>', _ZD)
sw(tabs_a, 'For a prime power the zero divisors are the nonzero multiples of $p$ below $p^k$, and there are $p^{k - 1} - 1$ of them.', _ZD)
sw(tabs_a, 'The formula $p - 1$ is for a prime, the case $k = 1$.</li>', all(phi(p) == p - 1 for p in PRIMES[:30]) and all(phi(p ** k) != p - 1 for p in (2, 3, 5, 7) for k in (2, 3)))
sw(tabs_a, 'The numbers $3$ and $6$ are struck, and $9$ itself, and nothing else.</li>', [m for m in _R(1, 10) if g(m, 9) > 1] == [3, 6, 9])
sw(tabs_a, 'Reading $81$ as $9^2$ and computing $81 - 9 = 72$ uses $9$ as if it were a prime.</li>', 81 == 9 ** 2 and not is_prime(9) and 81 - 9 == 72 != phi(81))
sw(tabs_b, 'Before factoring, the count reads $pq - q - p + 1$.</p>', _T4)
sw(tabs_b, 'The multiples of $p$ from $1$ to $pq$ are $p \\cdot 1,\\ p \\cdot 2,\\ \\ldots,\\ p \\cdot q$: there are $q$ of them.', _FAM)
sw(tabs_b, 'The multiples of $q$ are $q \\cdot 1,\\ q \\cdot 2,\\ \\ldots,\\ q \\cdot p$: there are $p$ of them.</p>', _FAM)
sw(tabs_b, 'Write $a = pm$, so $1 \\le m \\le q$.', _FAM)
sw(tabs_b, 'The two families together contain $q + p - 1$ different numbers, because $pq$ is in both and must be counted once.', _FAM)
sw(tabs_b, 'For $15 = 3 \\cdot 5$: the multiples of $3$ are $3, 6, 9, 12, 15$, five of them.', 15 == 3 * 5 and [m for m in _R(1, 16) if m % 3 == 0] == [3, 6, 9, 12, 15])
sw(tabs_b, 'The multiples of $5$ are $5, 10, 15$, three of them.', [m for m in _R(1, 16) if m % 5 == 0] == [5, 10, 15])
sw(tabs_b, 'Since $p \\mid n$, the number $\\frac{n}{p}$ is an integer, and the multiples of $p$ from $1$ to $n$ are $p \\cdot 1,\\ p \\cdot 2,\\ \\ldots,\\ p \\cdot \\frac{n}{p}$: there are $\\frac{n}{p}$ of them.', all([m for m in _R(1, n + 1) if m % p == 0] == [p * i for i in _R(1, n // p + 1)] for n in _R(2, 80) for p in pfs(n)))
sw(tabs_b, 'There are $50$ multiples of $2$, $20$ multiples of $5$ and $10$ multiples of $10$.', (100 // 2, 100 // 5, 100 // 10) == (50, 20, 10))
sw(tabs_b, 'For $12 = 2^2 \\cdot 3$ and $18 = 2 \\cdot 3^2$ the prime factors are $2$ and $3$, so the share that is left is $\\left(1 - \\frac{1}{2}\\right)\\left(1 - \\frac{1}{3}\\right) = \\frac{1}{2} \\cdot \\frac{2}{3} = \\frac{1}{3}$ for both.', pfs(12) == pfs(18) == [2, 3] and (1 - F(1, 2)) * (1 - F(1, 3)) == F(1, 2) * F(2, 3) == F(1, 3) == F(phi(12), 12) == F(phi(18), 18))
sw(tabs_b, 'If $\\gcd(m, n) = 1$, then</p>', _MULT)
sw(tabs_b, '$$\\begin{aligned} \\varphi(n) &= \\varphi(p_1^{e_1})\\,\\varphi(p_2^{e_2}) \\cdots \\varphi(p_r^{e_r}) \\\\ &= n \\prod_{p \\mid n}\\left(1 - \\frac{1}{p}\\right). \\end{aligned}$$', _PRODF)
sw(tabs_b, 'From $1$ to $30$ there are $15$ multiples of $2$, $10$ multiples of $3$ and $6$ multiples of $5$.', (30 // 2, 30 // 3, 30 // 5) == (15, 10, 6))
sw(tabs_b, '$30 - 15 - 10 - 6$.</li>', (30 // 2, 30 // 3, 30 // 5) == (15, 10, 6))
sw(tabs_b, 'A multiple of $6$ was struck as a multiple of $2$ and of $3$.', 6 == 2 * 3)
sw(tabs_b, 'There are $5$ multiples of $6$, $3$ multiples of $10$ and $2$ multiples of $15$.', (30 // 6, 30 // 10, 30 // 15) == (5, 3, 2))
sw(tabs_b, '$+\\,5 + 3 + 2$.</li>', (30 // 6, 30 // 10, 30 // 15) == (5, 3, 2))
sw(tabs_b, 'The number $30$ was subtracted three times in step 1 and added back three times in step 2, so at this point it is not struck at all.', len([d for d in (2, 3, 5) if 30 % d == 0]) == 3 == len([d for d in (6, 10, 15) if 30 % d == 0]))
sw(tabs_b, '$-\\,1$.</li>', 30 - 15 - 10 - 6 + 5 + 3 + 2 - 1 == phi(30))
sw(tabs_b, 'So for $n \\ge 3$ the numbers counted by $\\varphi(n)$ split into pairs $\\{a,\\ n - a\\}$, and $\\varphi(n)$ is even.</p>', _EVEN3 and _PAIRS)
sw(tabs_b, 'So $1 \\le n - a \\le n - 1$, and by step 1, $\\gcd(n - a, n) = 1$: the number $n - a$ is counted.', _PAIRS)
sw(tabs_b, 'If $a = n - a$, then $n = 2a$, so $a \\mid n$ and $\\gcd(a, n) = a$.', all(g(a, 2 * a) == a for a in _R(1, 200)))
sw(tabs_b, 'Since $\\gcd(a, n) = 1$, this forces $a = 1$ and $n = 2$, which $n \\ge 3$ rules out.</p>', _PAIRS)
sw(tabs_b, '$\\varphi(1) = 1$ and $\\varphi(2) = 1$ are odd.', _EVEN3)
sw(tabs_b, 'For $n = 2$ the only counted number is $1$, and it is its own partner:', cop(2) == [1] and 2 - 1 == 1)
sw(tabs_b, 'Each pair $\\{a,\\ n - a\\}$ has sum $n$, and there are $\\frac{\\varphi(n)}{2}$ pairs.', _PAIRS and _SUMC)
sw(tabs_b, 'So the counted numbers add up to $\\frac{n\\,\\varphi(n)}{2}$.</p>', _SUMC)
sw(tabs_b, 'For $n = 10$: $1 + 3 + 7 + 9 = 20$, and $\\frac{10 \\cdot 4}{2} = 20$.', cop(10) == [1, 3, 7, 9] and sum(cop(10)) == 20 == 10 * phi(10) // 2)
sw(tabs_b, 'For $d = 1$ this is the definition of $\\varphi(n)$.', _T7)
sw(tabs_b, 'By steps 1 and 2, the rule $a = db$ matches the numbers $a$ from $1$ to $n$ with $\\gcd(a, n) = d$, one to one, with the numbers $b$ from $1$ to $\\frac{n}{d}$ that are coprime to $\\frac{n}{d}$.', _T7)
sw(tabs_b, 'For a prime $p$ the divisors are $1$ and $p$, and $\\varphi(1) + \\varphi(p) = 1 + (p - 1) = p$.', all(divs(p) == [1, p] and phi(1) + phi(p) == p for p in PRIMES[:40]))
sw(tabs_b, 'Write the twelve fractions $\\frac{1}{12}, \\frac{2}{12}, \\ldots, \\frac{12}{12}$ and reduce each one to lowest terms.', len(_R(1, 13)) == 12)
sw(tabs_b, 'The fraction $\\frac{a}{12}$ loses the factor $\\gcd(a, 12)$ from top and bottom, so its new denominator is a divisor of $12$.', all(F(a, 12).denominator == 12 // g(a, 12) and 12 % F(a, 12).denominator == 0 for a in _R(1, 13)))
sw(tabs_b, '$n = 221$ and $\\varphi(n) = 192$ give $p + q = 221 - 192 + 1 = 30$, and $x^2 - 30x + 221 = 0$ has the solutions $13$ and $17$.</p>', _221)
sw(tabs_b, 'The left side is $0$ exactly when $x = p$ or $x = q$.</p>', all([x for x in _R(-50, 50) if (x - p) * (x - q) == 0] == sorted([p, q]) for p, q in _PQ))
sw(tabs_b, '<span class="gk">Given</span> $n = 221$ is a product of two different primes, and $\\varphi(n) = 192$.', _221)
sw(tabs_b, '$30^2 - 4 \\cdot 221 = 900 - 884 = 16$, so $x = \\frac{30 \\pm 4}{2}$, that is, $x = 17$ or $x = 13$.</li>', 30 ** 2 - 4 * 221 == 16 == 4 ** 2 and (F(30 + 4, 2), F(30 - 4, 2)) == (17, 13))
sw(tabs_b, 'Read the other way, the bound is a test: an $n \\ge 2$ with $\\varphi(n) &gt; n - \\sqrt{n}$ must be prime.</p>', all(is_prime(n) for n in _R(2, 601) if (n - phi(n)) ** 2 < n))
sw(tabs_b, '$a$: a unit modulo $n$, that is, $\\gcd(a, n) = 1$.', _UNITS)
sw(tabs_b, 'Sheet 7 proves that raising a unit to the power $\\varphi(n)$ always gives $1$:', _EULER)
sw(tabs_b, '$a^{\\varphi(n)} \\equiv 1 \\pmod n$.', _EULER)
sw(tabs_b, "For a prime modulus, $\\varphi(p) = p - 1$ and the statement becomes Fermat's little theorem, $a^{p - 1} \\equiv 1 \\pmod p$.", _FERMAT and _T2)
sw(tabs_b, 'Check with $p = 7$ and $a = 3$: $3^6 = 729 = 104 \\cdot 7 + 1$.', is_prime(7) and 3 ** (7 - 1) == 729 == 104 * 7 + 1)
sw(tabs_b, "For $n = 6$ Gauss's sum is $\\varphi(1) + \\varphi(2) + \\varphi(3) + \\varphi(6) = 1 + 1 + 2 + 2 = 6$.", divs(6) == [1, 2, 3, 6] and sum(phi(d) for d in divs(6)) == 6)
sw(tabs_b, 'For $n = 10$: $1 + 1 + 4 + 4 = 10$, and without the first and last terms the sum is only $5$.', [phi(d) for d in divs(10)] == [1, 1, 4, 4] and 1 + 4 == 5)
sw(tabs_b, 'For $n = 12$ and $d = 2$, the numbers with GCD $2$ are $2, 10$.', wg(2, 12) == [2, 10])
sw(tabs_b, '$2 \\cdot 5 = 10 \\equiv 1$ and $4 \\cdot 7 = 28 \\equiv 1$, while $1$ and $8$ are their own inverses, since $8 \\cdot 8 = 64 \\equiv 1$.</li>', [a for a in cop(9) if (a * a) % 9 == 1] == [1, 8] and (2 * 5) % 9 == 1 == (4 * 7) % 9)
sw(tabs_b, 'For $n = 12$ the recipe gives the sum $12 - 4 + 1 = 9$ and the equation $x^2 - 9x + 12 = 0$, which has no whole-number solutions.</li>', 12 - phi(12) + 1 == 9 and all(x * x - 9 * x + 12 != 0 for x in _R(-50, 50)))
sw(tabs_b, '<em>Question.</em> Of the fractions $\\frac{1}{20}, \\frac{2}{20}, \\ldots, \\frac{20}{20}$, how many are already in lowest terms, and how many reduce to a fraction with denominator $5$?</p>', 5 in divs(20))
sw(tabs_b, '$\\frac{a}{20}$ is in lowest terms exactly when $\\gcd(a, 20) = 1$.', all((F(a, 20).denominator == 20) == (g(a, 20) == 1) for a in _R(1, 21)))
sw(tabs_b, '$\\frac{a}{20}$ reduces to denominator $5$ exactly when $\\gcd(a, 20) = 4$.', all((F(a, 20).denominator == 5) == (g(a, 20) == 4) for a in _R(1, 21)))
sw(tabs_b, 'They are $a = 4, 8, 12, 16$, giving $\\frac{1}{5}, \\frac{2}{5}, \\frac{3}{5}, \\frac{4}{5}$.</li>', wg(4, 20) == [4, 8, 12, 16] and [F(a, 20) for a in (4, 8, 12, 16)] == [F(1, 5), F(2, 5), F(3, 5), F(4, 5)])
sw(tabs_b, 'In the count, the three numbers after $n$ are $\\frac{n}{p}$, $\\frac{n}{q}$ and $\\frac{n}{pq}$: for $72$ they are $36$, $24$ and $12$.</p>', (72 // 2, 72 // 3, 72 // 6) == (36, 24, 12) and pfs(72) == [2, 3])
sw(tabs_b, '$36$ can be written as $4 \\cdot 9$, $6 \\cdot 6$, $2 \\cdot 18$ and $3 \\cdot 12$.', all(a * b == 36 for a, b in _SPLIT36))
sw(tabs_b, 'Only $4 \\cdot 9$ works, and it is the only splitting with coprime parts.', [(a, b) for a, b in _SPLIT36 if g(a, b) == 1] == [(4, 9)] and phi(4) * phi(9) == phi(36))
sw(tabs_b, 'The other three give $4$, $6$ and $8$, all too small.</p>', [phi(a) * phi(b) for a, b in _SPLIT36[1:]] == [4, 6, 8] and max(4, 6, 8) < phi(36))
sw(tabs_b, 'The divisors of $30$ are $1, 2, 3, 5, 6, 10, 15, 30$: there are $8$ of them.</li>', divs(30) == [1, 2, 3, 5, 6, 10, 15, 30] and len(divs(30)) == 8)
sw(tabs_b, 'The totients of the smaller ones are $\\varphi(1) = 1$, $\\varphi(3) = 2$, $\\varphi(5) = 4$, $\\varphi(9) = 6$ and $\\varphi(15) = 8$, which add up to $21$.</li>', [(d, phi(d)) for d in divs(45)[:-1]] == [(1, 1), (3, 2), (5, 4), (9, 6), (15, 8)] and 1 + 2 + 4 + 6 + 8 == 21)
sw(tabs_b, 'Among the fractions $\\frac{1}{36}, \\frac{2}{36}, \\ldots, \\frac{36}{36}$: how many are in lowest terms, how many reduce to a fraction with denominator $9$, and how many reduce to one with denominator $12$?</p>', 9 in divs(36) and 12 in divs(36))
sw(tabs_b, '<span class="gk">Given</span> The $36$ fractions $\\frac{a}{36}$ with $1 \\le a \\le 36$.', len(_R(1, 37)) == 36)
sw(tabs_b, 'means $\\gcd(a, 36) = 1$.', all((F(a, 36).denominator == 36) == (g(a, 36) == 1) for a in _R(1, 37)))
sw(tabs_b, '<strong>Denominator $9$</strong> means that the factor $4$ cancels: $\\gcd(a, 36) = 4$. By Theorem 7 there are $\\varphi(9) = 6$ such numbers. They are $4, 8, 16, 20, 28, 32$.', all((F(a, 36).denominator == 9) == (g(a, 36) == 4) for a in _R(1, 37)) and wg(4, 36) == [4, 8, 16, 20, 28, 32] and 36 // 4 == 9)
sw(tabs_b, '$12$ fractions are in lowest terms, $6$ reduce to ninths and $4$ reduce to twelfths.', (phi(36), phi(9), phi(12)) == (12, 6, 4))
sw(tabs_b, '<span class="gk">Given</span> $n = pq = 2021$ and $\\varphi(n) = 1932$.', 43 * 47 == 2021 and phi(2021) == 1932)
sw(tabs_b, '$90^2 - 4 \\cdot 2021 = 8100 - 8084 = 16$, so $x = \\frac{90 \\pm 4}{2}$.</li>', 90 ** 2 - 4 * 2021 == 16 == 4 ** 2 and 2021 - 1932 + 1 == 90)
sw(tabs_b, 'Sheet 5 previewed RSA with the primes $p = 5$ and $q = 11$, the exponent $e = 7$ and the private exponent $d = 23$.', 5 * 11 == 55 and inv(7, phi(55)) == 23)
sw(tabs_b, '<span class="gk">Given</span> $p = 5$, $q = 11$, $e = 7$, $d = 23$.', 5 * 11 == 55 and inv(7, phi(55)) == 23)
sw(tabs_b, '$e = 7$ is on the list.', g(7, 40) == 1)
sw(tabs_b, '$n = 55$, $\\varphi(n) = 40$, and $16$ of the $40$ possible exponents are usable.', phi(55) == 40 and phi(40) == 16)
sw(tabs_b, '$p - 1$ for a prime, $p^k - p^{k - 1}$ for a prime power, $(p - 1)(q - 1)$ for two primes, and a product over the prime powers in general.', _T2 and _T3 and _T4 and _PRODF)
sw(practice, 'Work on paper: write $n$ in prime-power form, take $p^e - p^{e - 1}$ for each prime power, and multiply.</p>', _PRODF)
sw(practice, 'Sheet 7 shows what the count is for: raising any unit to the power $\\varphi(n)$ gives $1$ modulo $n$.', _EULER)
sw(practice, "For a prime modulus that is Fermat's little theorem, $a^{p - 1} \\equiv 1 \\pmod p$, and it gives the third way to find an inverse that Sheet 5 previewed.", _FERMAT)
sw(fc, 'The number of integers $a$ with $1 \\le a \\le n$ and $\\gcd(a, n) = 1$.</strong>', _DEF)
sw(fc, 'The units modulo $n$, for $n \\ge 2$.</strong>', _UNITS)
sw(fc, '$\\varphi(1)$ ||| <strong>$1$.</strong> The only number from $1$ to $1$ is $1$, and $\\gcd(1, 1) = 1$.', cop(1) == [1] and g(1, 1) == 1 and phi(1) == 1)
sw(fc, 'Only for $n = 1$.</strong>', _ONE)
sw(fc, 'For $n \\ge 2$, $\\gcd(n, n) = n$, which is greater than $1$.', _ONE)
sw(fc, '$\\varphi(p)$ for a prime $p$ ||| <strong>$p - 1$.</strong> Every number from $1$ to $p - 1$ is coprime to $p$.', _T2)
sw(fc, 'A composite $n = cd$ also loses the factor $c$, so $\\varphi(n) \\le n - 2$.', _COMP)
sw(fc, 'How many multiples of $p$ are there from $1$ to $p^k$? ||| <strong>$p^{k - 1}$.</strong> They are $p \\cdot 1, p \\cdot 2, \\ldots, p \\cdot p^{k - 1}$.', _MULTPK)
sw(fc, 'The factored form of $\\varphi(p^k)$ ||| <strong>$p^{k - 1}(p - 1)$.</strong>', _T3)
sw(fc, 'The share form of $\\varphi(p^k)$ ||| <strong>$p^k\\left(1 - \\frac{1}{p}\\right)$.</strong> The share $\\frac{p - 1}{p}$ of the numbers is left.', _T3)
sw(fc, '$\\varphi(2^k)$ ||| <strong>$2^{k - 1}$, half of $2^k$.</strong>', all(phi(2 ** k) == 2 ** (k - 1) == 2 ** k // 2 for k in _R(1, 14)))
sw(fc, 'How does $\\varphi(p^{k + 1})$ compare with $\\varphi(p^k)$? ||| <strong>It is $p$ times as large.</strong>', all(phi(p ** (k + 1)) == p * phi(p ** k) for p, k in _PPK))
sw(fc, 'Why is $\\varphi(9)$ not $(3 - 1)^2$? |||', 9 == 3 ** 2 and phi(9) == 6 != (3 - 1) ** 2 == 4)
sw(fc, 'How many zero divisors are there modulo $p^k$? ||| <strong>$p^{k - 1} - 1$.</strong>', _ZD)
sw(fc, 'The count behind $\\varphi(pq)$ ||| <strong>$pq - q - p + 1$.</strong>', _T4)
sw(fc, 'With $1 \\le m \\le q$ that forces $m = q$.', _FAM)
sw(fc, '$n\\left(1 - \\frac{1}{p}\\right)\\left(1 - \\frac{1}{q}\\right)$, which equals $\\varphi(p^j)\\,\\varphi(q^k)$.</strong>', _T5)
sw(fc, '$n \\prod_{p \\mid n}\\left(1 - \\frac{1}{p}\\right)$: one factor for each prime factor of $n$.</strong>', _PRODF)
sw(fc, 'Factor $n$ into prime powers, take $p^e - p^{e - 1}$ for each, and multiply.</strong>', _PRODF)
sw(fc, 'The parts share the factor $2$.', g(4, 6) == 2)
sw(fc, 'Why is $\\varphi(n)$ even for $n \\ge 3$? |||', _EVEN3)
sw(fc, 'Only for $n = 1$ and $n = 2$.</strong>', _EVEN3)
sw(fc, 'Both have $\\varphi(n) = 1$.', _EVEN3)
sw(fc, '$\\varphi(1) + \\varphi(p) = 1 + (p - 1) = p$.</strong>', all(divs(p) == [1, p] and sum(phi(d) for d in divs(p)) == p for p in PRIMES[:40]))
sw(fc, 'The only divisors are $1$ and $p$.', all(divs(p) == [1, p] for p in PRIMES[:40]))
sw(fc, 'Among $\\frac{1}{n}, \\ldots, \\frac{n}{n}$ in lowest terms, the denominator $d$ appears $\\varphi(d)$ times.</strong>', _FRAC)
sw(fc, 'The sum of the numbers counted by $\\varphi(n)$, for $n \\ge 3$ ||| <strong>$\\frac{n\\,\\varphi(n)}{2}$.</strong>', _SUMC)
sw(fc, '$n = 221$ and $\\varphi(n) = 192$ give $x^2 - 30x + 221 = 0$, with solutions $13$ and $17$.', _221)
sw(fc, '$\\frac{a}{n}$ is in lowest terms exactly when $\\gcd(a, n) = 1$.', _FRAC)
sw(fc, 'How many zero divisors are there modulo $n$? ||| <strong>$n - 1 - \\varphi(n)$.</strong>', _ZD)
sw(fc, '$a^{\\varphi(n)} \\equiv 1 \\pmod n$ for every unit $a$.</strong>', _EULER)
sw(fc, '$\\prod_{p \\mid n}\\left(1 - \\frac{1}{p}\\right)$: it depends only on which primes divide $n$.</strong>', _PRODF)
sw(CD, 'r"The integers $a$ with $1 \\le a \\le n$ and $\\gcd(a, n) &gt; 1$"],', len([a for a in _R(1, 13) if g(a, 12) > 1]) == 8)
sw(CD, 'The numbers with a GCD greater than $1$ are the ones that are struck out, and there are $12 - 4 = 8$ of them.",', len([a for a in _R(1, 13) if g(a, 12) > 1]) == 8 == 12 - 4)
sw(CD, '$9$ is coprime to $10$ and is not prime, and the prime $5$ is not coprime to $10$.', g(9, 10) == 1 and not is_prime(9) and is_prime(5) and g(5, 10) > 1)
sw(CD, '{"q": r"For which integers $n \\ge 2$ is $\\varphi(n) = n - 1$?",', _T2)
sw(CD, '"exp": r"Theorem 2: a prime $p$ has $\\varphi(p) = p - 1$, and a composite $n = cd$ loses the factor $c$ as well as $n$ itself, so $\\varphi(n) \\le n - 2$.', _T2 and _COMP)
sw(CD, 'The claim fails for $n = 8$, where $\\varphi(8) = 4$.', phi(8) == 4 != 8 - 1)
sw(CD, 'It also fails for $9$, which is odd and is the prime power $3^2$:', 9 % 2 == 1 and 9 == 3 ** 2 and phi(9) != 9 - 1)
sw(CD, '{"q": r"In the proof that $\\varphi(p^k) = p^k - p^{k - 1}$, what does the number $p^{k - 1}$ count?",', _MULTPK)
sw(CD, '$p \\cdot 1, p \\cdot 2, \\ldots, p \\cdot p^{k - 1}$, which is $p^{k - 1}$ numbers.', _MULTPK)
sw(CD, 'The numbers coprime to $p$ are the ones that are left, and there are $p^k - p^{k - 1}$ of them.",', _T3 and _MULTPK)
sw(CD, 'Why is $1$ added back?",', _T4)
sw(CD, 'r"Because $\\varphi(1) = 1$"],', phi(1) == 1)
sw(CD, 'Adding $1$ corrects that.', _T4)
sw(CD, 'The number $1$ is counted already, since it is in neither family.', all(1 % p and 1 % q for p, q in _PQ))
sw(CD, 'r"$\\varphi(p^k) = p^k - p^{k - 1}$ for a prime power",', _T3)
sw(CD, 'r"$\\varphi(pq) = (p - 1)(q - 1)$ for two different primes",', _T4)
sw(CD, '{"q": r"Why is $\\varphi(n)$ even for every $n \\ge 3$?",', _EVEN3)
sw(CD, 'The number $n - 1$ is odd whenever $n$ is even.', all((n - 1) % 2 for n in _R(2, 100, 2)))
sw(CD, 'r"Adding $\\varphi(k)$ for $k = 1, 2, \\ldots, n$ gives $n$",', sum(phi(k) for k in _R(1, 7)) == 12 != 6)
sw(CD, 'The list that starts with $2$ is the primes up to $18$, and $2$ and $3$ share a factor with $18$.', [p for p in PRIMES if p <= 18][0] == 2 and g(2, 18) > 1 and g(3, 18) > 1)
sw(CD, '"exp": r"$120 = 2^3 \\cdot 3 \\cdot 5$, and the prime powers $8$, $3$ and $5$ are coprime to each other, so $\\varphi(120) = 4 \\cdot 2 \\cdot 4 = 32$.', fz(120) == [(2, 3), (3, 1), (5, 1)] and g(8, 3) == g(8, 5) == g(3, 5) == 1 and phi(8) * phi(3) * phi(5) == 4 * 2 * 4 == 32)
sw(CD, 'In each of the other splittings the two parts share the factor $2$:', all(g(a, b) == 2 for a, b in ((4, 30), (10, 12), (2, 60))))
sw(CD, '"exp": r"$\\varphi(16) = 16 - 8 = 8$, so $8$ of the $15$ nonzero classes are units and the other $15 - 8 = 7$ are zero divisors:', phi(16) == 8 and 16 - 1 == 15 and len(zdivs(16)) == 7)
sw(CD, '$15$ counts every nonzero class.', 16 - 1 == 15)
sw(CD, '"sol": r"$\\frac{a}{30}$ is in lowest terms exactly when $\\gcd(a, 30) = 1$, so the count is $\\varphi(30) = 1 \\cdot 2 \\cdot 4 = 8$.', all((F(a, 30).denominator == 30) == (g(a, 30) == 1) for a in _R(1, 31)) and phi(30) == 8)
sw(CD, 'Then $g = 1$ if and only if no prime factor of $n$ divides $a$.",', _T1)
sw(CD, '[r"So $g &gt; 1$ exactly when a prime factor of $n$ divides $a$, and $g = 1$ exactly when none does.", "', _T1)
sw(CD, '[r"The multiples of $p$ from $1$ to $p^k$ are $p \\cdot 1,\\ p \\cdot 2,\\ \\ldots,\\ p \\cdot p^{k - 1}$.", r"', _MULTPK)
sw(CD, '$pm \\le p^k$ exactly when $m \\le p^{k - 1}$."],', _MULTPK)
sw(CD, '[r"So exactly $p^{k - 1}$ of the numbers from $1$ to $p^k$ are not coprime to $p^k$.", "', _MULTPK)
sw(CD, 'The numbers that are not coprime are the multiples of $p$, and the list has $p^{k - 1}$ entries."],', _MULTPK)
sw(CD, 'They are $p \\cdot 1, \\ldots, p \\cdot q$ and $q \\cdot 1, \\ldots, q \\cdot p$."],', _FAM)
sw(CD, '$q \\mid m$ and $1 \\le m \\le q$ force $m = q$."],', _FAM)
sw(CD, '[r"So $q + p - 1$ numbers are struck, and $\\varphi(pq) = pq - q - p + 1$.", "', _FAM and _T4)
sw(CD, '"claim": r"For every $n \\ge 3$, $\\varphi(n)$ is even.",', _EVEN3)
sw(CD, '[r"Then $n - c$ is also from $1$ to $n - 1$, and $\\gcd(n - c, n) = 1$: the number $n - c$ is counted too.", "', _PAIRS)
sw(CD, '[r"If $c = n - c$, then $n = 2c$ and $\\gcd(c, n) = c$, which forces $c = 1$ and $n = 2$.', _PAIRS)
sw(CD, 'Define $\\varphi(n)$, say why it counts the units modulo $n$ for $n \\ge 2$, and find it for a small $n$ by listing."],', _UNITS)
sw(CD, '$\\gcd(a, n) = 1$ exactly when no prime factor of $n$ divides $a$."],', _T1)
sw(CD, 'Prove that $\\varphi(p) = p - 1$ and that $\\varphi(n) = n - 1$ only when $n$ is prime."],', _T2)
sw(CD, 'Prove that $\\gcd(n - a, n) = \\gcd(a, n)$ and that $\\varphi(n)$ is even for $n \\ge 3$."],', _EVEN3 and all(g(n - a, n) == g(a, n) for n in _R(1, 60) for a in _R(0, n + 1)))
#SAID#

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
for fn, src_ in (('ugSet', tabs_a), ('tcSet', tabs_b), ('sgSet', tabs_b)):
    pre = re.findall(r'onclick="%s\((\d+)\)">([^<]*)<' % fn, src_)
    A(len(pre) >= 6 and all(v == lab for v, lab in pre), 'each preset of %s is labelled with the number it sets: %s' % (fn, pre))
A('id="dr-score">Correct: 0 / %d<' % len(C.DRILL) in practice, 'the drill score pill shows the number of drill items')
for qid, name in (('qa', 'Quiz A &middot; Overview'), ('qb', 'Quiz B &middot; Apply It')):
    A('<h2>%s (%d questions)</h2>' % (name, len(C.QUIZ[qid])) in practice and 'id="score-%s">Score: 0 / %d<' % (qid, len(C.QUIZ[qid])) in practice, '%s: the heading and the score pill show the number of questions' % qid)
A("</a>: Number Theory 6, Euler's Totient Function." in practice, 'the footer names Number Theory 6')
A('0 of %d mastered' % len(C.CHECKLIST) in practice and len(C.CHECKLIST) == 12, 'the checklist pill shows the number of items')
A(len(fcards) == 60 and all(c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards) and all(sum(1 for c in fcards if c.startswith(t + ' |||')) == 12 for t in C.FC_TOPICS), 'sixty flashcards, twelve for each of the five topic codes')
A(all(len(c.split(' ||| ')) == 3 for c in fcards), 'every flashcard has a code, a front and a back')
A('Ten examples' in tabs_b and 'Five proofs' in practice and 'Twenty prompts' in practice, 'the counts in the tab introductions')
# widget limits printed beside a widget are the limits in its code
A('id="ug-n" min="1" max="120"' in tabs_a and "clampInt(byId('ug-n').value, 1, 120, 12)" in appjs and 'The page takes $n$ from $1$ to $120$' in tabs_a, 'the grid of tab 1 takes n from 1 to 120')
A('id="tc-n" min="1" max="999999"' in tabs_b and "clampInt(byId('tc-n').value, 1, 999999, 360)" in appjs and 'The page takes $n$ from $1$ to $999{,}999$' in tabs_b, 'the calculator takes n from 1 to 999,999')
A('id="sg-n" min="1" max="72"' in tabs_b and "clampInt(byId('sg-n').value, 1, 72, 12)" in appjs and 'The page takes $n$ from $1$ to $72$' in tabs_b, 'the sorting widget takes n from 1 to 72')
A('n = randInt(10, 200)' in appjs and 'Each question gives a number $n$ from $10$ to $200$' in practice, 'quick practice draws n from 10 to 200')
_pk = re.search(r'PK_MAX = \{([^}]*)\}', appjs); _pkmax = {int(a_): int(b_) for a_, b_ in re.findall(r'(\d+): ?(\d+)', _pk.group(1))} if _pk else {}
A(_pkmax and all(is_prime(p) for p in _pkmax) and max(p ** k for p, k in _pkmax.items()) == 128 and 'The page takes prime powers up to $128$' in tabs_a, 'the prime-power grid goes up to 128: %s' % _pkmax)
_tp = re.search(r'TP_PRIMES = \[([^\]]*)\]', appjs); _tpl = [int(v) for v in _tp.group(1).split(',')] if _tp else []
A(_tpl == [p for p in PRIMES if p <= 13] and 'The page takes two different primes up to $13$' in tabs_b, 'the two-prime grid takes the primes up to 13: %s' % _tpl)

# ───────── 10d. numbered references name the right thing ─────────
# "Theorem 4", "Sheet 9" and "tab 2" are labels: the scanner cannot tell whether the number is the right one. Each
# reference below is listed with the thing it has to point at. The titles are read from the page, so a renumbered
# theorem, tab or sheet turns every stale reference into a failure, and a reference that is not listed fails too.
THM_TITLE = {int(n_): t.strip() for n_, t in re.findall(r'fc-title">Theorem (\d): ([^<]*)<', tabs_a + tabs_b)}
TAB_TITLE = {int(n_): t for n_, t in re.findall(r"switchTab\('t\d', this\)\">(\d) ([^<]*)<", body_top)}
SER_TITLE = {int(n_): _html.unescape(t) for n_, t in re.findall(r'class="rm-chip[^"]*"><b>(\d+)</b>([^<]*)<', body_top)}
REF_NAME = {
    'T': (THM_TITLE, {'test': 'the coprimality test', 'prime': '$\\varphi(p) = p - 1$, and only a prime reaches $n - 1$', 'power': '$\\varphi(p^k) = p^k - p^{k - 1}$', 'pq': '$\\varphi(pq) = (p - 1)(q - 1)$',
                      'two': 'the count for $n = p^j q^k$', 'pair': '$\\gcd(n - a, n) = \\gcd(a, n)$, so $\\varphi(n)$ is even for $n \\ge 3$',
                      'bygcd': 'exactly $\\varphi\\left(\\frac{n}{d}\\right)$ numbers have $\\gcd(a, n) = d$', 'gauss': 'the totients of the divisors of $n$ add up to $n$',
                      'rsa': 'for $n = pq$, the numbers $n$ and $\\varphi(n)$ give $p$ and $q$'}),
    'B': (TAB_TITLE, {'c': 'Counting Units', 'pp': 'Prime Powers', 'tp': 'Two Primes', 'pu': 'Patterns and Uses', 'w': 'Worked Examples'}),
    'S': (SER_TITLE, {'mod': 'Modular Arithmetic', 'gcd': 'GCD and Euclid', 'bez': 'Bézout', 'primes': 'Primes', 'inv': 'Inverses, Prime Moduli', 'phi': "Euler's Totient",
                      'fermat': 'Fermat and Euler', 'crt': 'Chinese Remainder Theorem', 'rsa': 'RSA', 'prob': 'Side branch: Probability in Cryptography'}),
}
# titles in Sheets 3, 4 and 5 that this sheet points at, as read in those sheets on 2026-12-15 (rechecked below when their sources sit beside this folder)
EXT_TITLE = {'3.T1': 'every combination is a multiple of the GCD', '3.T2': "B&eacute;zout's identity", '3.B4': 'What It Gives You',
             '4.T1': 'a prime divisor exists', '4.T2': 'the square-root bound', '4.T4': "Euclid's lemma", '4.T5': 'a prime that divides a product divides a factor', '4.T6': 'the fundamental theorem of arithmetic',
             '5.T1': 'an inverse exists exactly when $\\gcd(a, n) = 1$', '5.T3': 'cancellation', '5.T6': 'unit or zero divisor, never both', '5.T7': '$n$ is prime exactly when every nonzero class is a unit',
             '5.B3': 'Zero Divisors'}
REFS = r'''
body_top.html | S5:inv | <p class="cs-intro">Sheet 5 showed that a class $a$ has an inverse modulo $n$
body_top.html | S2:gcd | coprime</td><td></td><td>The greatest common divisor (Sheet 2). $a$ and $n$ are coprime when $\gcd(a, n) = 1$.</td></tr>
body_top.html | S5:inv | <tr><td>unit</td><td></td><td>A class that has an inverse modulo $n$ (Sheet 5). These are the classes with $\gcd(a, n) = 1$, so
body_top.html | S4:primes | whose only positive divisors are $1$ and themselves (Sheet 4). When both letters appear, $p \ne q$.</td></tr>
body_top.html | E4.T6 S4:primes | primes $p_1, \ldots, p_r$ and exponents $e_i \ge 1$ (Sheet 4, Theorem 6). Example: $60 = 2^2 \cdot 3 \cdot 5$.</td></tr>
body_top.html | S1:mod | divides $n$</td><td>$n = dk$ for an integer $k$ (Sheet 1). In this sheet $d$ is a positive divisor of $n$.
body_top.html | S2:gcd | <strong>Used from Sheet 2:</strong> the GCD, the word coprime, and common divisors.
body_top.html | S3:bez E3.T2 E3.T1 | <strong>Used from Sheet 3:</strong> B&eacute;zout's identity (Theorem 2), the fact that every combination of $a$ and $b$ is a multiple of $\gcd(a, b)$ (Theorem 1), and the fact that dividing $a$ and $b$ by their GCD leaves a coprime pair.
body_top.html | S4:primes E4.T1 E4.T4 E4.T6 | <strong>Used from Sheet 4:</strong> every integer greater than $1$ has a prime divisor (Theorem 1), Euclid's lemma (Theorem 4), and the prime-power form (Theorem 6).
body_top.html | S5:inv E5.T1 E5.T7 | <strong>Used from Sheet 5:</strong> a class has an inverse exactly when $\gcd(a, n) = 1$ (Theorem 1), and $n$ is prime exactly when every nonzero class is a unit (Theorem 7).
body_top.html | B1:c | $\varphi(n) = n - 1$ exactly when $n$ is prime. (tab 1)</li>
body_top.html | B2:pp | <li>$\varphi(p^k) = p^k - p^{k - 1}$ for a prime power. (tab 2)</li>
body_top.html | B3:tp | different primes, and the same count for $n = p^j q^k$. (tab 3)</li>
body_top.html | B4:pu | n) = d$, and $\sum_{d \mid n} \varphi(d) = n$. (tab 4)</li>
body_top.html | B4:pu | numbers $n$ and $\varphi(n)$ determine $p$ and $q$. (tab 4)</li>
body_top.html | S8:crt | <li>Sheet 8: $\varphi(mn) = \varphi(m)\,\varphi(n)$ for coprime
body_top.html | B3:tp | and $n$, which gives the formula for every $n$. Tab 3 states it, proves it when $n$ has one or two prime
body_top.html | S7:fermat | <li>Sheet 7: Euler's theorem, $a^{\varphi(n)} \equiv 1 \pmod
body_top.html | B4:pu | Fermat's little theorem is the case of a prime modulus. Tab 4 previews it.</li>
body_top.html | S9:rsa | <li>Sheet 9: RSA, whose keys are built from $\varphi(pq) = (p
body_top.html | E5.T1 S5:inv | $n \ge 2$ this is the number of units modulo $n$ (Sheet 5, Theorem 1). Also $\varphi(1) = 1$.</p>
body_top.html | E5.T7 S5:inv | class="cs-plain"><span class="cs-k">Plain English</span>This is Sheet 5's Theorem 7 turned into a count: modulo a prime, every nonzero
body_top.html | S9:rsa | back the one number that was struck twice. RSA (Sheet 9) is built on this count.</p>
body_top.html | S8:crt | every $n$ <span class="status-pill later">proved in Sheet 8</span></h4>
body_top.html | S9:rsa | as good as knowing the factors. That is why RSA (Sheet 9) can publish $n$ and must keep $\varphi(n)$ secret.</p>
tabs_a.html | E5.B3 S5:inv | <p>Sheet 5 proved that a class $a$ has an inverse modulo $n$ exactly when $\gcd(a, n) = 1$, and its tab 3 counted the units for a few moduli. This tab gives
tabs_a.html | T1:test T2:prime | proves a quick test for which numbers are counted (Theorem 1), and settles the first case, a prime (Theorem 2). Start with the grid.</p>
tabs_a.html | E5.T1 S5:inv | the number of units.</strong> Take $n \ge 2$. By Sheet 5, Theorem 1, the class of $a$ is a unit modulo $n$ exactly when
tabs_a.html | S5:inv | $1$, and $\gcd(1, 1) = 1$, so $\varphi(1) = 1$. Sheet 5 previewed $\varphi(n)$ by counting from $1$ to $n
tabs_a.html | B4:pu | <a href="#" onclick="goTab('t4'); return false;">tab 4</a> needs.</p>
tabs_a.html | T2:prime | example $\varphi(13) = 12$ and $\varphi(59) = 58$. Theorem 2 below proves it.</li>
tabs_a.html | T6:pair B4:pu | <a href="#" onclick="goTab('t4'); return false;">Tab 4</a> proves it (Theorem 6).</li>
tabs_a.html | E4.T1 S4:primes | direction, a GCD greater than $1$ has a prime divisor (Sheet 4, Theorem 1), and that prime is shared.</p></div></div>
tabs_a.html | E4.T1 S4:primes | Every integer greater than $1$ has a prime divisor (Sheet 4, Theorem 1), so some prime $p$ divides $g$. Since $p \mid g$
tabs_a.html | T1:test | <li>The prime factors of $30$ are $2, 3, 5$. By Theorem 1, strike every multiple of $2$, of $3$ and of $5$
tabs_a.html | B3:tp | <a href="#" onclick="goTab('t3'); return false;">Tab 3</a> reaches the same number without listing anything.</p></div>
tabs_a.html | B3:tp | survive: $\frac{4}{12} = \frac{6}{18} = \frac{1}{3}$. Tab 3 explains the one third.</p>
tabs_a.html | T1:test | class="step-body"><p><strong>The plan.</strong> For a prime, Theorem 1 strikes only the multiples of $p$, and the only
tabs_a.html | T1:test | prime.</strong> The only prime factor of $p$ is $p$. By Theorem 1, a number $a$ is coprime to $p$ exactly when $p
tabs_a.html | S4:primes | $n$ be composite: $n = cd$ with $1 &lt; c &lt; n$ (Sheet 4). Then $c$ divides $n$, so $\gcd(c, n) = c$, which
tabs_a.html | S5:inv | style="margin-bottom:8px;"><strong>The same fact in Sheet 5's words</strong></p>
tabs_a.html | E5.T7 S5:inv | <p style="margin-bottom:0;">Sheet 5, Theorem 7 says that $n$ is prime exactly when every nonzero
tabs_a.html | T2:prime | $n$ is prime exactly when there are $n - 1$ units. Theorem 2 is the same statement written with $\varphi$. Modulo
tabs_a.html | T2:prime | composite $n$.</strong> $\varphi(15) = 8$, not $14$. Theorem 2 gives $n - 1$ only for a prime.</li>
tabs_a.html | T1:test | <li>By Theorem 1, a number is coprime to $18$ exactly when it is
tabs_a.html | T2:prime | <p>Theorem 2 handled a prime. The next case is a power of one
tabs_a.html | T1:test T3:power | such as $8 = 2^3$, $9 = 3^2$ or $125 = 5^3$. By Theorem 1 only one family of numbers is struck, the multiples of $p$, so the count is a single subtraction (Theorem 3). Try the grid first.</p>
tabs_a.html | T2:prime | <p class="fc-vars">For $k = 1$ this is Theorem 2 again, because $p^0 = 1$. Examples: $\varphi(8)
tabs_a.html | T1:test | class="step-body"><p><strong>The plan.</strong> By Theorem 1, the numbers that are not counted are the multiples
tabs_a.html | E4.T5 S4:primes | that divides a product divides one of the factors (Sheet 4, Theorem 5), so $q \mid p$. The only positive divisors of $p$
tabs_a.html | T1:test | class="step-body"><p><strong>Which numbers are counted.</strong> By Theorem 1 and step 1, a number $a$ is coprime to $p^k$ exactly
tabs_a.html | B3:tp | numbers is left. This form leads to the formula of tab 3.</td><td>$81 \cdot \frac{2}{3} = 54$</td></tr>
tabs_a.html | S5:inv | modulus. Unit and zero divisor are the words of Sheet 5.</div>
tabs_a.html | E5.T6 S5:inv | <p>Sheet 5, Theorem 6 says that every nonzero class modulo $n$ is a unit
tabs_a.html | E5.T7 S5:inv | For a prime, $k = 1$, that number is $0$, which is Sheet 5's Theorem 7 once more.</p>
tabs_a.html | T3:power | <li><strong>Using Theorem 3 for a number with two prime factors.</strong> $12
tabs_a.html | B3:tp | needs the multiples of $2$ and of $3$, and that is tab 3.</li>
tabs_a.html | T3:power | <li>$343 = 7^3$ and $7$ is prime, so Theorem 3 applies with $p = 7$ and $k = 3$.</li>
tabs_b.html | T4:pq T5:two S8:crt | different primes the count is $(p - 1)(q - 1)$ (Theorem 4), the number that RSA is built on. The same counting handles every number with two prime factors (Theorem 5), and it points to a formula for every $n$, which this sheet states and uses and Sheet 8 proves. Start with the grid.</p>
tabs_b.html | T1:test | class="step-body"><p><strong>The plan.</strong> By Theorem 1, strike the multiples of $p$ and the multiples of
tabs_b.html | E4.T4 S4:primes | counted.</strong> A prime that divides $pq$ divides $p$ or $q$ (Sheet 4, Theorem 4), and a prime that divides a prime is equal to it.
tabs_b.html | T1:test | the prime factors of $pq$ are $p$ and $q$, and by Theorem 1 a number $a$ is counted exactly when $p \nmid a$
tabs_b.html | E4.T4 S4:primes | prime $p$, because $q \ne p$. By Euclid's lemma (Sheet 4, Theorem 4), $q \mid m$, so $m \ge q$. Hence $m = q$ and $a
tabs_b.html | S5:inv | <div><div class="rl">Sheet 5's toy key</div>Sheet 5 previewed RSA with $p = 5$ and $q = 11$ and used
tabs_b.html | S8:crt | multiple of $q$ <span class="beyond-badge">preview of Sheet 8</span></span></button>
tabs_b.html | E5.T3 S5:inv | $\gcd(q, p) = 1$, the factor $q$ can be cancelled (Sheet 5, Theorem 3), so $i \equiv j \pmod p$. That is impossible for
tabs_b.html | S8:crt | $3, 6, 9, 12, 15$ sit in columns $3, 1, 4, 2, 5$. Sheet 8, on the Chinese remainder theorem, turns this observation
tabs_b.html | T4:pq | <p>The proof of Theorem 4 used only this: the prime factors are $p$ and $q$,
tabs_b.html | T4:pq | <p class="fc-vars">For $j = k = 1$ this is Theorem 4. Example: $\varphi(36) = 36 - 18 - 12 + 6 = 12$,
tabs_b.html | T4:pq T3:power | class="step-body"><p><strong>The plan.</strong> Repeat the count of Theorem 4 with $n$ in place of $pq$, then factor the result and compare it with Theorem 3.</p></div></div>
tabs_b.html | E4.T5 T1:test S4:primes | q^k$ divides one of the factors of that product (Sheet 4, Theorem 5), so it is $p$ or $q$. By Theorem 1, a number $a$ is counted exactly when $p \nmid a$
tabs_b.html | T4:pq | then $q \mid m$ by Euclid's lemma, as in step 3 of Theorem 4, so $a$ is a multiple of $pq$. And a multiple of
tabs_b.html | T3:power | class="step-num">6</div><div class="step-body"><p><strong>Compare with Theorem 3.</strong> In its third form, Theorem 3 says $\varphi(p^j) = p^j\left(1 - \frac{1}{p}\right)$
tabs_b.html | B1:c | style="margin-bottom:0;"><strong>The one third of tab 1.</strong> For $12 = 2^2 \cdot 3$ and $18 = 2 \cdot
tabs_b.html | T5:two | <p>Theorem 5 ended with $\varphi(p^j q^k) = \varphi(p^j)\,\varphi(q^k)$:
tabs_b.html | S8:crt | <span class="status-pill later">not proved yet: Sheet 8</span></div>
tabs_b.html | T3:power T5:two S8:crt | class="fc-vars"><strong>What is proved so far.</strong> One prime factor is Theorem 3, and two prime factors is Theorem 5. For three or more prime factors this sheet checks the formula by counting, and Sheet 8 proves the rule with the Chinese remainder theorem.</p>
tabs_b.html | S4:primes | <li>Write $n$ in prime-power form (Sheet 4).</li>
tabs_b.html | B1:c | <a href="#" onclick="goTab('t1'); return false;">tab 1</a> has eight numbers. With more prime factors the
tabs_b.html | T3:power | 0;">The page factors $n$ by trial division, applies Theorem 3 to each prime power, and multiplies. When $n$ has
tabs_b.html | S8:crt | prime factors, the multiplying step is the rule that Sheet 8 proves. The page takes $n$ from $1$ to $999{,}999$.</p>
tabs_b.html | T3:power | equal.</strong> $9 = 3 \cdot 3$, and $\varphi(9) = 6$ by Theorem 3. It is not $(3 - 1)(3 - 1) = 4$.</li>
tabs_b.html | T4:pq | <li>By Theorem 4, $\varphi(91) = (7 - 1)(13 - 1) = 6 \cdot 12 = 72$.</li>
tabs_b.html | T6:pair T7:bygcd T8:gauss T9:rsa | its values: $\varphi(n)$ is even from $n = 3$ on (Theorem 6), each possible GCD with $n$ is taken by a totient's worth of numbers (Theorem 7), and the totients of the divisors of $n$ add up to $n$ (Theorem 8). It ends with the fact that makes $\varphi(pq)$ the secret of an RSA key (Theorem 9). Sort some numbers first.</p>
tabs_b.html | E3.B4 S3:bez | $a$ and $n$ by their GCD leaves a coprime pair (Sheet 3, tab 4), so $\gcd\left(b, \frac{n}{d}\right) = 1$.</p></div></div>
tabs_b.html | E3.T2 S3:bez | so $1 \le a \le n$. By B&eacute;zout's identity (Sheet 3, Theorem 2) there are integers $x$ and $y$ with $bx + \frac{n}{d}\,y
tabs_b.html | E3.T1 S3:bez | combination of $a$ and $n$, and $\gcd(a, n)$ divides $d$ (Sheet 3, Theorem 1). Also $d$ is a common divisor of $a = db$ and $n$,
tabs_b.html | T7:bygcd | groups by their GCD with $n$, count each group with Theorem 7, and add.</p></div></div>
tabs_b.html | T7:bygcd | class="step-body"><p><strong>Count the groups.</strong> By Theorem 7 the group for $d$ has $\varphi\left(\frac{n}{d}\right)$
tabs_b.html | T4:pq | <p>Theorem 4 computes $\varphi(pq)$ from $p$ and $q$. The next
tabs_b.html | T4:pq | class="step-body"><p><strong>The sum.</strong> By Theorem 4, $\varphi(n) = (p - 1)(q - 1) = pq - p - q + 1 =
tabs_b.html | S5:inv | an inverse modulo $\varphi(n) = (p - 1)(q - 1)$: Sheet 5 previewed it with $p = 5$, $q = 11$ and $\varphi(55)
tabs_b.html | T4:pq T9:rsa | and $q$ gets $\varphi(n)$ from one multiplication (Theorem 4). Theorem 9 is the reverse: whoever knows $\varphi(n)$ gets
tabs_b.html | S4:primes S9:rsa | large $n$ is slow with the methods known today (Sheet 4). Sheet 9 builds the whole system.</p>
tabs_b.html | E4.T2 S4:primes | $n$ has a prime factor $p$ with $p \le \sqrt{n}$ (Sheet 4, Theorem 2). The $\frac{n}{p}$ multiples of $p$ from $1$ to
tabs_b.html | S7:fermat | Euler's theorem <span class="beyond-badge">preview of Sheet 7</span></h3>
tabs_b.html | S7:fermat | <p>Sheet 7 proves that raising a unit to the power $\varphi(n)$
tabs_b.html | S9:rsa | a tool for computing powers, and RSA decryption (Sheet 9) is one application of it.</p>
tabs_b.html | T7:bygcd | <li><strong>Using $\varphi(d)$ where Theorem 7 says $\varphi\left(\frac{n}{d}\right)$.</strong>
tabs_b.html | T6:pair | even.</strong> $\varphi(1) = 1$ and $\varphi(2) = 1$. Theorem 6 starts at $n = 3$.</li>
tabs_b.html | T6:pair S5:inv | <li><strong>Mixing up two pairings.</strong> Theorem 6 pairs $a$ with $n - a$, its negative. Sheet 5 paired $a$ with its inverse $a^{-1}$. Modulo $9$
tabs_b.html | T9:rsa | <li><strong>Using Theorem 9 for an $n$ that is not a product of two different
tabs_b.html | T5:two | when $\gcd(a, 20) = 1$. Since $20 = 2^2 \cdot 5$, Theorem 5 gives $\varphi(20) = 20 - 10 - 4 + 2 = 8$.</li>
tabs_b.html | T7:bygcd | denominator $5$ exactly when $\gcd(a, 20) = 4$. By Theorem 7 with $d = 4$ there are $\varphi(5) = 4$ such numbers.</li>
tabs_b.html | T1:test | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 1</span>
tabs_b.html | T1:test | <li>By Theorem 1, strike the even numbers and the multiples of $5$.
tabs_b.html | T5:two | <li>Check with Theorem 5: $20 - 10 - 4 + 2 = 8$.</li>
tabs_b.html | S5:inv | classes are the units modulo $20$, the same eight that Sheet 5's drill counted.</p></div>
tabs_b.html | T2:prime T3:power | style="background:rgba(221,162,94,0.18); color:#8B6914;">Theorems 2 and 3</span>
tabs_b.html | E4.T2 T2:prime S4:primes | primes up to $\sqrt{97}$, which is less than $10$ (Sheet 4, Theorem 2). By Theorem 2, $\varphi(97) = 96$.</li>
tabs_b.html | T3:power | <li>$81 = 3^4$. By Theorem 3, $\varphi(81) = 81 - 27 = 54$.</li>
tabs_b.html | T3:power | <li>$128 = 2^7$. By Theorem 3, $\varphi(128) = 128 - 64 = 64$: the odd numbers
tabs_b.html | T3:power | <li>$125 = 5^3$. By Theorem 3, $\varphi(125) = 125 - 25 = 100$.</li>
tabs_b.html | T4:pq | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 4</span>
tabs_b.html | T4:pq | <li>$77 = 7 \cdot 11$, two different primes. By Theorem 4, $\varphi(77) = 6 \cdot 10 = 60$.</li>
tabs_b.html | T4:pq | 3, 5, 7, 11$ fails, and $221 = 13 \cdot 17$. By Theorem 4, $\varphi(221) = 12 \cdot 16 = 192$.</li>
tabs_b.html | T9:rsa B4:pu | <a href="#" onclick="goTab('t4'); return false;">tab 4</a>, Theorem 9.</p></div>
tabs_b.html | T5:two | style="background:rgba(221,162,94,0.18); color:#8B6914;">Theorem 5</span>
tabs_b.html | T5:two | <li>$72 = 2^3 \cdot 3^2$. By the count of Theorem 5: $72 - 36 - 24 + 12 = 24$.</li>
tabs_b.html | S5:inv | style="margin-bottom:0;">$\varphi(60) = 16$ and $\varphi(210) = 48$. Sheet 5 said that sixteen classes modulo $60$ are units;
tabs_b.html | S8:crt | more prime factors the formula is the rule that Sheet 8 proves.</p></div>
tabs_b.html | T5:two | <p><strong>1. The true value.</strong> By Theorem 5, $\varphi(36) = 36 - 18 - 12 + 6 = 12$.</p>
tabs_b.html | T8:gauss | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 8</span>
tabs_b.html | T8:gauss | <li>$1 + 1 + 2 + 4 + 2 + 4 + 8 + 8 = 30$, as Theorem 8 says.</li>
tabs_b.html | T8:gauss | <li>By Theorem 8, $\varphi(45) = 45 - 21 = 24$. Check: $\varphi(9)
tabs_b.html | T7:bygcd | style="background:rgba(221,162,94,0.18); color:#8B6914;">Theorem 7</span>
tabs_b.html | T7:bygcd | that the factor $4$ cancels: $\gcd(a, 36) = 4$. By Theorem 7 there are $\varphi(9) = 6$ such numbers. They are
tabs_b.html | T7:bygcd | <li><strong>Denominator $12$</strong> means $\gcd(a, 36) = 3$. By Theorem 7 there are $\varphi(12) = 4$ such numbers. They are
tabs_b.html | T9:rsa | style="background:rgba(66,38,13,0.10); color:#8B5E3C;">Theorem 9</span>
tabs_b.html | T9:rsa | <li>By Theorem 9, $p + q = 2021 - 1932 + 1 = 90$.</li>
tabs_b.html | S5:inv | <p>Sheet 5 previewed RSA with the primes $p = 5$ and $q = 11$,
tabs_b.html | T4:pq | <li>$n = 5 \cdot 11 = 55$, and by Theorem 4, $\varphi(55) = 4 \cdot 10 = 40$.</li>
tabs_b.html | E5.T1 S5:inv | inverse modulo $40$ exactly when $\gcd(e, 40) = 1$ (Sheet 5, Theorem 1). The number of such $e$ from $1$ to $40$ is $\varphi(40)$.</li>
tabs_b.html | T5:two | <li>$40 = 2^3 \cdot 5$, so by Theorem 5, $\varphi(40) = 40 - 20 - 8 + 4 = 16$. The sixteen
tabs_b.html | S9:rsa | a totient, $\varphi(\varphi(n))$. This is a toy: Sheet 9 explains why $e$ and $d$ undo each other, and real
tabs_b.html | T1:test | factors of $n$ decide which numbers are struck (Theorem 1), and the prime-power form decides the count: $p
practice.html | B4:pu | totients can be multiplied, and the patterns of tab 4. Answer options are shuffled each time the page
practice.html | S7:fermat | <p><strong>Sheet 7: Fermat's Little Theorem and Euler's Theorem.</strong> This sheet counted the units modulo $n$. Sheet 7 shows what the count is for: raising any unit to
practice.html | S5:inv S7:fermat | and it gives the third way to find an inverse that Sheet 5 previewed. Sheet 7 also introduces the order of a unit and a fast way
practice.html | B3:tp S8:crt S9:rsa S10:prob | series continues to the Chinese remainder theorem (Sheet 8), which proves the rule $\varphi(mn) = \varphi(m)\,\varphi(n)$ for coprime $m$ and $n$ that tab 3 used, and to RSA (Sheet 9), whose keys are built from $\varphi(pq) = (p - 1)(q - 1)$. Sheet 10 is a side branch on probability in cryptography.</p>
fc_data.txt | E5.T1 S5:inv | A class is a unit exactly when $\gcd(a, n) = 1$ (Sheet 5, Theorem 1).
fc_data.txt | T1:test | def ||| The coprimality test (Theorem 1) ||| <strong>$\gcd(a, n) = 1$ exactly when no prime
fc_data.txt | E4.T1 S4:primes | factor? ||| <strong>The GCD has a prime divisor (Sheet 4, Theorem 1).</strong> That prime divides the GCD, so it divides
fc_data.txt | T2:prime | $\varphi(n) = n - 1$? ||| <strong>Exactly for the primes (Theorem 2).</strong> A composite $n = cd$ also loses the factor
fc_data.txt | T3:power | pow ||| $\varphi(p^k)$ (Theorem 3) ||| <strong>$p^k - p^{k - 1}$.</strong> All the
fc_data.txt | E4.T5 S4:primes | divides $p \cdot p \cdots p$ divides a factor $p$ (Sheet 4, Theorem 5).</strong> A prime that divides $p$ is $p$.
fc_data.txt | T4:pq | two ||| $\varphi(pq)$ for two different primes (Theorem 4) ||| <strong>$(p - 1)(q - 1)$.</strong> Example:
fc_data.txt | T5:two | two ||| $\varphi(n)$ for $n = p^j q^k$ (Theorem 5) ||| <strong>$n - \frac{n}{p} - \frac{n}{q} + \frac{n}{pq}$.</strong>
fc_data.txt | T5:two | two ||| The factored form of Theorem 5 ||| <strong>$n\left(1 - \frac{1}{p}\right)\left(1
fc_data.txt | S8:crt | = 1$.</strong> Proved here for two prime powers. Sheet 8 proves it in general.
fc_data.txt | T6:pair | $\gcd(n - a, n)$ ||| <strong>Equal to $\gcd(a, n)$ (Theorem 6).</strong> The pairs $(a, n)$ and $(n - a, n)$ have
fc_data.txt | T7:bygcd | <strong>$\varphi\left(\frac{n}{d}\right)$, for a divisor $d$ of $n$ (Theorem 7).</strong> For $n = 12$ and $d = 4$: the numbers
fc_data.txt | T7:bygcd | pat ||| The idea of the proof of Theorem 7 ||| <strong>Divide by $d$.</strong> $a = db$ has
fc_data.txt | T8:gauss | pat ||| Gauss's sum (Theorem 8) ||| <strong>$\sum_{d \mid n} \varphi(d) = n$.</strong>
fc_data.txt | T6:pair S5:inv | pat ||| Two pairings of the units ||| <strong>Theorem 6 pairs $a$ with $n - a$. Sheet 5 paired $a$ with $a^{-1}$.</strong> Modulo $9$ the
fc_data.txt | T9:rsa | $\varphi(n)$? ||| <strong>$n - \varphi(n) + 1$ (Theorem 9).</strong> Because $\varphi(n) = pq - p - q + 1$.
fc_data.txt | S5:inv | <strong>$40$.</strong> $55 = 5 \cdot 11$, and $4 \cdot 10 = 40$. Sheet 5's toy RSA key used this number.
fc_data.txt | E5.T6 S5:inv | Every nonzero class is a unit or a zero divisor (Sheet 5, Theorem 6). Modulo $15$: $14 - 8 = 6$.
fc_data.txt | S7:fermat | use ||| Euler's theorem (Sheet 7, not proved yet) ||| <strong>$a^{\varphi(n)} \equiv
content_data.py | T1:test | "exp": r"Theorem 1: the GCD is $1$ exactly when $a$ and $n$ share no
content_data.py | T2:prime | "exp": r"Theorem 2: a prime $p$ has $\varphi(p) = p - 1$, and a composite
content_data.py | S8:crt | sheet use without a full proof, leaving the proof to Sheet 8?",
content_data.py | T5:two T3:power T4:pq T8:gauss S8:crt | multiplicative rule is proved here only for two prime powers (Theorem 5). For three or more prime factors the sheet checks it by counting, as for $30$, and Sheet 8 proves it with the Chinese remainder theorem. The prime-power formula is Theorem 3, the two-prime formula is Theorem 4, and Gauss's sum is Theorem 8, all proved in this sheet.",
content_data.py | T6:pair | "exp": r"Theorem 6: $\gcd(n - a, n) = \gcd(a, n)$, so $n - a$ is counted
content_data.py | T8:gauss | {"q": r"What does Gauss's sum (Theorem 8) say?",
content_data.py | T9:rsa | "exp": r"Theorem 9: $\varphi(n) = pq - p - q + 1$, so $p + q = n -
content_data.py | T3:power | "exp": r"$125 = 5^3$, and Theorem 3 gives $125 - 25 = 100$. The value $124$ is $n -
content_data.py | T4:pq | "exp": r"$91 = 7 \cdot 13$, so Theorem 4 gives $6 \cdot 12 = 72$. The value $90$ treats $91$
content_data.py | T7:bygcd | "exp": r"By Theorem 7 the count is $\varphi\left(\frac{48}{4}\right) =
content_data.py | T9:rsa | "exp": r"By Theorem 9, $p + q = n - \varphi(n) + 1 = 187 - 160 + 1 = 28$.
content_data.py | T2:prime | "sol": r"$13$ is prime, so by Theorem 2, $\varphi(13) = 13 - 1 = 12$."},
content_data.py | T3:power | "sol": r"$49 = 7^2$. By Theorem 3, $\varphi(49) = 49 - 7 = 42$: the seven multiples
content_data.py | T3:power | "sol": r"$64 = 2^6$. By Theorem 3, $\varphi(64) = 64 - 32 = 32$: the odd numbers below
content_data.py | T4:pq | "sol": r"$35 = 5 \cdot 7$. By Theorem 4, $\varphi(35) = 4 \cdot 6 = 24$. By the count: $35
content_data.py | T4:pq | "sol": r"$143 = 11 \cdot 13$. By Theorem 4, $\varphi(143) = 10 \cdot 12 = 120$."},
content_data.py | T5:two | "sol": r"$48 = 2^4 \cdot 3$. By Theorem 5, $\varphi(48) = 48 - 24 - 16 + 8 = 16$. Check: $\varphi(16)
content_data.py | T1:test | $21$ is odd and does not end in $0$ or $5$, so by Theorem 1, $\gcd(21, 50) = 1$. That $21 = 3 \cdot 7$ is composite
content_data.py | T1:test | so the prime factor $17$ of $85$ divides $51$. By Theorem 1 they are not coprime: $\gcd(51, 85) = 17$."},
content_data.py | T5:two | and $45 = 3^2 \cdot 5$ has two prime factors, so Theorem 5 applies: $\varphi(45) = \varphi(9) \cdot \varphi(5)
content_data.py | T3:power | "sol": r"By Theorem 3, $\varphi(p^2) = p^2 - p = p(p - 1)$. For $p = 3$:
content_data.py | T6:pair | "sol": r"Theorem 6: the counted numbers split into pairs $\{a,\ n -
content_data.py | T7:bygcd | "sol": r"By Theorem 7 the count is $\varphi\left(\frac{24}{6}\right) =
content_data.py | T7:bygcd | "sol": r"By Theorem 7 the count is $\varphi\left(\frac{100}{5}\right)
content_data.py | T8:gauss | 4, 7, 14, 28$ are all the divisors of $28$, so by Theorem 8 the sum is $28$. Directly: $1 + 1 + 2 + 6 + 6 +
content_data.py | T9:rsa | "sol": r"By Theorem 9, $p + q = 323 - 288 + 1 = 36$. Solve $x^2 - 36x
content_data.py | E4.T1 S4:primes | [r"Then some prime $q$ divides $g$.", "Sheet 4, Theorem 1: every integer greater than $1$ has a prime divisor."],
content_data.py | E4.T5 S4:primes | $q$ divides one of the factors $p$, so $q = p$.", "Sheet 4, Theorem 5, and the only positive divisors of a prime are $1$
content_data.py | T1:test | is coprime to $p^k$ exactly when $p \nmid a$.", "Theorem 1, the coprimality test."],
content_data.py | T1:test | $\varphi(pq)$ exactly when it is a multiple of neither.", "Theorem 1, the coprimality test."],
content_data.py | E4.T4 S4:primes | and $q \nmid p$, so $q \mid m$.", "Euclid's lemma (Sheet 4, Theorem 4)."],
content_data.py | T7:bygcd | integer $n$, $\sum_{d \mid n} \varphi(d) = n$. (Theorem 7 may be used.)",
content_data.py | T7:bygcd | has $\varphi\left(\frac{n}{d}\right)$ members.", "Theorem 7."],
content_data.py | S8:crt | which part of the formula for every $n$ waits for Sheet 8."],
app.js | T2:prime | n + ') = ' + n + ' − 1 = ' + (n - 1) + '</span> (Theorem 2).';
app.js | T1:test | 'factors of ' + n + ' are ') + listAnd(P) + '. By Theorem 1, strike every multiple of ' + listAnd(P) + '. That
app.js | T2:prime T3:power | plural(p - 1, 'number is', 'numbers are') + ' left (Theorem 2, which is Theorem 3 with k = 1).';
app.js | T3:power | ' + n + ' − ' + m + ' = ' + (n - m) + '</span> (Theorem 3). In factored form: ' + nw(powHtml(p, k - 1) + '
app.js | T4:pq | ' + (q - 1) + ' = ' + ((p - 1) * (q - 1))) + ' (Theorem 4).';
app.js | T2:prime | ' − 1') + ' ' + nw('= ' + fmt(v)) + ' (Theorem 2).';
app.js | T3:power | [0][0])) + ' ' + nw('= ' + fmt(v)) + ' (Theorem 3).';
app.js | T4:pq | ' · ' + fmt(F[1][0] - 1) + ' = ' + fmt(v)) + ' (Theorem 4).';
app.js | T5:two | φ(' + fmt(n) + ') =') + ' ' + prod + ' (Theorem 5). By the count: ' +
app.js | B3:tp S8:crt | prod + ', by the multiplicative rule (stated in tab 3, proved in Sheet 8).';
app.js | T7:bygcd | d holds ' + nw('φ(' + n + ' / d)') + ' numbers (Theorem 7): the top row has ' + nw('φ(' + n + ') = ' + sizes[0])
app.js | T8:gauss | sizes add up to ' + n + '</span>: Gauss\'s sum (Theorem 8).';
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
    rest = re.sub(r'fc-title">Theorem \d:|proof-head">Proof of Theorem \d|\|\|\| Theorem \d:|"ref": "tab \d"|# Sheet 6 data', ' ', rest)     # headings, flashcard titles and quiz tags have their own checks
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
FC_THM = {1: 'The coprimality test (Theorem 1)', 3: '$\\varphi(p^k)$ (Theorem 3)', 4: '$\\varphi(pq)$ for two different primes (Theorem 4)', 5: '$\\varphi(n)$ for $n = p^j q^k$ (Theorem 5)', 8: "Gauss's sum (Theorem 8)"}
A(all(('||| %s |||' % t) in fc for t in FC_THM.values()), 'the theorem flashcards carry the numbers of their theorems')
ptitles = [p_['title'] for p_ in C.PROOFS]
A([t[:9] for t in ptitles] == ['Proof %d: ' % i for i in range(1, 6)], 'the proof builder numbers its proofs 1 to 5: %s' % ptitles)
A(all(q_['ref'] in ('tab 1', 'tab 2', 'tab 3', 'tab 4', 'tab 5') for qz in C.QUIZ.values() for q_ in qz), 'each quiz question names a study tab to review')
# the same titles in the sheets this one points back to, when their sources are here
for key, title in EXT_TITLE.items():
    sh, kind, num = key[0], key[2], key[3:]
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sheet-%s-src' % sh)
    if os.path.isdir(folder):
        other = ''.join(open(os.path.join(folder, f_), encoding='utf-8').read() for f_ in ('body_top.html', 'tabs_a.html', 'tabs_b.html'))
        pat = 'fc-title">Theorem %s: %s' % (num, title) if kind == 'T' else "switchTab('t%s', this)\">%s %s<" % (num, num, title)
        A(pat in other, 'Sheet %s still has %s %s titled "%s"' % (sh, {'T': 'Theorem', 'B': 'tab'}[kind], num, title))


# ───────── 10f. dated facts and sources, as read for this build (2026-12-15); each is on the educator review list ─────────
said(tabs_a, "The function $\\varphi$ is called <strong>Euler's totient function</strong>, after Leonhard Euler, and $\\varphi(n)$ is also called the <strong>totient</strong> of $n$.")
said(tabs_b, 'Carl Friedrich Gauss proved this identity in his <em>Disquisitiones Arithmeticae</em> of 1801, and this sheet calls it Gauss\'s sum. In later courses the name Gauss sum is used for a different object.')
said(tabs_b, 'factoring a large $n$ is slow with the methods known today (Sheet 4)')
said(tabs_b, 'real keys use primes hundreds of digits long')

# ───────── 11. cross-references ─────────
SHEET_THEOREMS = {1: 6, 2: 6, 3: 7, 4: 9, 5: 9}         # how many theorems Sheets 1 to 5 have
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
A('SHEET 6 OF 10' in body_top and body_top.count('class="rm-chip') == 10 and body_top.count('rm-chip here') == 1 and '<span class="rm-chip here"><b>6</b>' in body_top, 'the header says Sheet 6 of 10 and the roadmap has ten chips, with chip 6 marked')
for n_, title in ((7, "Fermat's Little Theorem and Euler's Theorem"),):
    A('Sheet %d: %s' % (n_, title) in practice, 'the next sheet is named in "What comes next"')
# the label above each worked example names the theorem its solution uses
EX_LABEL = {1: 'Theorem 1', 2: 'Theorems 2 and 3', 3: 'Theorem 4', 4: 'Theorem 5', 5: 'The formula for every $n$', 6: 'Coprime parts', 7: 'Theorem 8', 8: 'Theorem 7', 9: 'Theorem 9', 10: 'Totients in use'}
for blk in re.split(r'(?=<h3>Example \d+:)', tabs_b)[1:]:
    n_ = int(re.match(r'<h3>Example (\d+):', blk).group(1)); lab = re.search(r'<span class="step-label"[^>]*>([^<]*)</span>', blk).group(1)
    body_ = blk[blk.index('solution-body'):]
    A(lab == EX_LABEL.get(n_) and all(('Theorem %s' % t_) in body_ for t_ in re.findall(r'\d', lab if lab.startswith('Theorem') else '')), 'Example %d is labelled "%s" and its solution names that theorem' % (n_, lab))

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
KIT_COUNTS = {'keys': 28,
              'key rows': 54,
              'key notes': 7,
              'keys left as sentences': 1,
              'links': 71,
              'links to other sheets': 26,
              'citations left as text': 26,
              'statements stored': 11,
              'chains stacked': 2}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=6)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))

# ───────── 12. reviewed numbers: nothing with a number in it changes without a new reading ─────────
# Sections 1 to 11 test what can be computed. What is left (a general statement such as n >= 2, a number in running
# text, a quiz distractor) was read by a person. This section records, unit by unit, a fingerprint of every statement
# and every plain-text number, in reviewed_numbers.txt. If a unit's fingerprint changes, the check fails and names the
# unit: reread it, then run "python3 -B verify.py --pin" to record the new state. NT6_NO_PINS=1 skips this section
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
elif not os.environ.get('NT6_NO_PINS'):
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
print('lists: %d %s; claim sentences: %d; division lines: %d in %d runs; tables: %d; products with exponents: %d' % (lists_seen, list_kinds, claims, all_lines, runs, tables_rebuilt, power_products))
if fails:
    print('FAILED: %d' % len(fails))
    for f_ in fails:
        print('  -', f_)
    sys.exit(1)
print('all checks passed')
