#!/usr/bin/env python3
"""Check the mathematics in Number Theory 7: Fermat's Little Theorem and Euler's Theorem.

0. The generated parts (body_top.html, tabs_a.html, tabs_b.html) match what build_parts.py makes from the templates.
1. Structured data: every drill answer is recomputed from its numbers (powers by repeated multiplication, orders by
   listing powers); proof-builder orders are exactly the orders the dependency tables below allow.
2. Scanner: every statement inside $...$ anywhere in the sheet is read. Each side of a chain that is purely numeric is
   evaluated, and the numeric sides must agree: 2^{10} = 1024 = 53 \\cdot 19 + 17, 3^8 = 81^2 = 6561 \\equiv 61 \\pmod{100},
   13 = 8 + 4 + 1 = 1101_2, \\operatorname{ord}_{17}(2) = 8, \\varphi(100) = 100 - 50 - 20 + 10 = 40, 5^{-1} \\equiv 5^{11} \\pmod{13}.
   A congruence with no \\pmod takes its modulus from the nearest "modulo $n$" in the same unit of text (inside a
   squaring table, from the table's heading). A purely numeric statement the scanner cannot read is reported.
3. Division lines X = q \\cdot n + r: the remainder is smaller than the divisor.
4. Tables: every table is rebuilt cell by cell (products a \\cdot u, powers, orders, primitive roots, binary forms,
   multiplication counts, squaring tables, Fermat tests).
5. Lists: every list of three or more numbers is recognised (units, divisors, powers of a modulo n, the products a \\cdot u
   and their remainders, orders, repeated squares, equally spaced numbers, a list named in the reviewed set) or reported.
6. Sentences that call a number prime or composite, a unit, a primitive root, that state an order, a number of digits
   or the last digits of a power; quiz keys; theorems and stated facts by brute force; cheat-sheet figure labels;
   sentences tied to computed values; label numbering; numbered references; cross-references; fingerprints of every unit.
Usage: python3 -B verify.py            (exit code 1 on any failure)
       python3 -B verify.py --leftover  (also list the statements with numbers that no check evaluates)
       python3 -B verify.py --pin       (record the fingerprints after a full reading)
Set NT7_SKIP_SYNC=1 to skip step 0 (used by the planted-error tests, which change the generated parts on purpose).
NT7_FAST=1 skips the brute-force theorem checks, NT7_NO_PINS=1 skips the fingerprints."""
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
A(all(mpow(a, e, n) == pow(a, e, n) for a in (2, 3, 7, 10, 123) for e in (0, 1, 13, 90, 5001, 1000000) for n in (1, 7, 55, 100, 9999)), 'self-test: the two ways of computing a power agree with each other')
A(binstr(13) == '1101' and bsum(23) == [16, 4, 2, 1] and sqm_cost(13) == 5 and order(3, 7) == 6 and order(2, 10) is None and proots(7) == [3, 5], 'self-test: binary forms, orders and primitive roots')

# ───────── 0. generated parts are up to date ─────────
if not os.environ.get('NT7_SKIP_SYNC'):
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
TF = {
    '$2^4 \\equiv 1 \\pmod{10}$, because $\\varphi(10) = 4$.': mpow(2, 4, 10) == 1,
    'For every integer $a$, $a^{13} \\equiv a \\pmod{13}$.': all((mpow(a % 13, 13, 13) - a) % 13 == 0 for a in range(-40, 80)),
    'If $\\gcd(a, 9) = 1$, then $a^8 \\equiv 1 \\pmod 9$.': all(mpow(a, 8, 9) == 1 for a in range(1, 40) if g(a, 9) == 1),
    'Some unit modulo $13$ has order $5$.': any(order(a, 13) == 5 for a in cop(13)),
    '$3^{90} \\equiv 1 \\pmod{91}$ proves that $91$ is prime.': is_prime(91),
}
TF_SOL = {
    '$2^4 \\equiv 1 \\pmod{10}$, because $\\varphi(10) = 4$.': ('$\\gcd(2, 10) = %d$. In fact $2^4 = %d \\equiv %d \\pmod{10}$' % (g(2, 10), 2 ** 4, mpow(2, 4, 10)), g(2, 10) > 1 and phi(10) == 4),
    'For every integer $a$, $a^{13} \\equiv a \\pmod{13}$.': ('$13$ is prime, so this is Theorem 3', is_prime(13)),
    'If $\\gcd(a, 9) = 1$, then $a^8 \\equiv 1 \\pmod 9$.': ('For $9$ the exponent is $\\varphi(9) = %d$. A counterexample: $2^8 = %d = %d \\cdot 9 + %d$, so $2^8 \\equiv %d \\pmod 9$' % (phi(9), 2 ** 8, 2 ** 8 // 9, 2 ** 8 % 9, mpow(2, 8, 9)), g(2, 9) == 1 and mpow(2, 8, 9) != 1),
    'Some unit modulo $13$ has order $5$.': ('every order modulo $13$ divides $\\varphi(13) = %d$, and $5$ does not divide $%d$. The orders that occur are $%s$' % (phi(13), phi(13), J(sorted(set(order(a, 13) for a in cop(13))))), phi(13) % 5 != 0 and sorted(set(order(a, 13) for a in cop(13))) == divs(12)),
    '$3^{90} \\equiv 1 \\pmod{91}$ proves that $91$ is prime.': ('$91 = 7 \\cdot 13$ is composite, and it passes for the base $3$. It fails for the base $2$: $2^{90} \\equiv %d \\pmod{91}$' % mpow(2, 90, 91), mpow(3, 90, 91) == 1 and 7 * 13 == 91 and mpow(2, 90, 91) != 1),
}
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k, typ, q, sol = d['kind'], d['type'], d['q'], d['sol']
    A(typ in ('num', 'pair', 'tf') and (typ != 'tf' or isinstance(d['ans'], bool)) and (typ != 'pair' or (len(d['ans']) == 2 and len(d['labels']) == 2)), lab + ': type and answer shape')
    A(typ == 'tf' or k in C.DRILL_HINT, lab + ': a hint exists for this kind')
    ver = VERIFIED_DRILL.setdefault(i + 1, set())
    if k == 'powp':
        a, e, n = d['a'], d['e'], d['n']; r = e % (n - 1); v = mpow(a, e, n)
        A(typ == 'num' and is_prime(n) and a % n != 0 and d['ans'] == v and q == 'What is $%s \\bmod %d$?' % (ex(a, e), n), lab)
        A('$%s \\equiv 1 %s$' % (ex(a, n - 1), pm(n)) in sol and 'Theorem 2' in sol and '$%s' % divline(e, n - 1) in sol, lab + ': the solution states Fermat for this prime and divides the exponent by p - 1')
        A(('$%s = (%s)^%d \\equiv 1$' % (ex(a, e), ex(a, n - 1), e // (n - 1)) in sol) if r == 0 else ('$%s \\equiv %s = %d' % (ex(a, e), ex(a, r), a ** r) in sol and mpow(a, r, n) == v), lab + ': the solution reduces to the small power')
        ver.update([a, e, n, n - 1, r, e // (n - 1), v, a ** r if r else 1])
    elif k == 'invp':
        a, n = d['a'], d['n']; v = inv(a, n)
        A(typ == 'num' and is_prime(n) and d['ans'] == v == mpow(a, n - 2, n) and q == 'Theorem 3 gives $%d^{-1} \\equiv %s %s$. Enter this inverse as a number from $1$ to $%d$.' % (a, ex(a, n - 2), pm(n), n - 1), lab)
        A('So $%d^{-1} \\equiv %d$. Check: $%d \\cdot %d = %d = %d \\cdot %d + 1$' % (a, v, a, v, a * v, a * v // n, n) in sol, lab + ': the solution states the inverse and checks it')
        ver.update([a, n, n - 2, n - 1, v, a * v])
    elif k == 'powe':
        a, e, n = d['a'], d['e'], d['n']; t = phi(n); r = e % t; v = mpow(a, e, n)
        A(typ == 'num' and g(a, n) == 1 and not is_prime(n) and d['ans'] == v and r > 0
          and q == ('What is the last digit of $%s$?' % ex(a, e) if n == 10 else 'What is $%s \\bmod %d$?' % (ex(a, e), n)), lab)
        A('$\\gcd(%d, %d) = 1$ and $\\varphi(%d) = %d$. Since $%s$, $%s \\equiv %s = %d' % (a, n, n, t, divline(e, t), ex(a, e), ex(a, r), a ** r) in sol and mpow(a, r, n) == v and pm(n) in sol, lab + ': the solution checks the unit, names the totient and reduces the exponent')
        A((a ** r == v) or ('= %d \\equiv %d %s$' % (a ** r, v, pm(n)) in sol), lab + ': the solution ends at the remainder')
        ver.update([a, e, n, t, r, e // t, v, a ** r])
    elif k == 'ord':
        a, n = d['a'], d['n']; o = order(a, n); t = phi(n)
        A(typ == 'num' and o is not None and d['ans'] == o and q == 'What is $\\operatorname{ord}_{%d}(%d)$?' % (n, a), lab)
        A('The order divides $\\varphi(%d) = %d$, so test $%s$.' % (n, t, J(divs(t))) in sol and ('The order is $%d$' % o in sol or 'The first exponent that gives $1$ is $%d$' % o in sol), lab + ': the solution lists the divisors of the totient and names the order')
        A(('primitive root' in sol) == (o == t) and (o != t or 'and $%d$ is a primitive root modulo $%d$' % (a, n) in sol), lab + ': "primitive root" is said exactly when the order is the totient')
        ver.update([a, n, t, o] + divs(t))
    elif k == 'ordexp':
        a, e, n, o = d['a'], d['e'], d['n'], d['d']; r = e % o; v = mpow(a, e, n)
        A(typ == 'num' and order(a, n) == o and d['ans'] == v == mpow(a, r, n) and q == '$\\operatorname{ord}_{%d}(%d) = %d$. What is $%s \\bmod %d$?' % (n, a, o, ex(a, e), n), lab)
        A('By Theorem 8' in sol and '$%s$, so $%s \\equiv %s = %d %s$' % (divline(e, o), ex(a, e), ex(a, r), a ** r, pm(n)) in sol and a ** r == v, lab + ': the solution reduces the exponent modulo the order')
        A('The order is $%d$ because $%s = %d = %d \\cdot %d + 1$, and none of $%s$, which are $%s$, is $1$' % (o, ex(a, o), a ** o, a ** o // n, n, ', '.join(ex(a, j) for j in range(1, o)), J(plist(a, n, o - 1))) in sol and 1 not in plist(a, n, o - 1), lab + ': the solution shows why the order is what the question says')
        ver.update([a, e, n, o, r, e // o, v, a ** o] + plist(a, n, o - 1))
    elif k == 'bits':
        e = d['e']; b = len(binstr(e))
        A(typ == 'num' and d['ans'] == b and 2 ** (b - 1) <= e < 2 ** b and q == 'How many binary digits does $%d$ have?' % e, lab)
        A('$%s = %d$ and $%s = %d$, and $%d$ lies between them, so it has $%d$ binary digits: $%d = %s = %s_2$' % (ex(2, b - 1), 2 ** (b - 1), ex(2, b), 2 ** b, e, b, e, ' + '.join(map(str, bsum(e))), binstr(e)) in sol, lab + ': the solution brackets the number between two powers of 2 and prints the binary form')
        ver.update([e, b, b - 1, 2 ** (b - 1), 2 ** b] + bsum(e))
    elif k == 'cost':
        e = d['e']; b = len(binstr(e)); s_ = binstr(e).count('1')
        A(typ == 'num' and d['ans'] == sqm_cost(e) == (b - 1) + (s_ - 1) and q == 'How many multiplications does square and multiply use for the exponent $e = %d$?' % e, lab)
        A('$%d = %s = %s_2$, so $b = %d$ and $s = %d$. By Theorem 9 the count is $(%d - 1) + (%d - 1) = %d$. The direct way takes $%d$.' % (e, ' + '.join(map(str, bsum(e))), binstr(e), b, s_, b, s_, sqm_cost(e), e - 1) in sol, lab + ': the solution prints the binary form, the two counts and the direct count')
        ver.update([e, b, s_, sqm_cost(e), e - 1] + bsum(e))
    elif k == 'sqm':
        a, e, n = d['a'], d['e'], d['n']; h = mpow(a, e // 2, n); v = mpow(a, e, n)
        A(typ == 'num' and e % 2 == 0 and d['ans'] == v == (h * h) % n and q == 'The worked example in tab 4 found $%s \\equiv %d %s$. What is $%s \\bmod %d$?' % (ex(a, e // 2), h, pm(n), ex(a, e), n), lab)
        A('Square the previous power: $%s = (%s)^2 \\equiv %d^2 = %d \\equiv %d %s$' % (ex(a, e), ex(a, e // 2), h, h * h, v, pm(n)) in sol, lab + ': the solution squares the previous power')
        A('$%s = %d^2 = %d \\equiv %d$' % (ex(a, e // 2), mpow(a, e // 4, n), mpow(a, e // 4, n) ** 2, h) in tabs_b, lab + ': the worked example in tab 4 has the power the question quotes')
        ver.update([a, e, e // 2, n, h, h * h, v])
    elif k == 'rsa':
        m, n, e, dd = d['m'], d['n'], d['pub'], d['priv']; c = mpow(m, e, n); t = phi(n)
        A(typ == 'pair' and g(m, n) == 1 and (e * dd) % t == 1 and d['ans'] == [c, m] and mpow(c, dd, n) == m and d['labels'] == ['c', 'decrypted']
          and q == 'Toy key: $n = %d$, $e = %d$, $d = %d$. Encrypt the message $m = %d$ to get $c \\equiv %s %s$. Then give $c^{%d} \\bmod %d$.' % (n, e, dd, m, ex(m, e), pm(n), dd, n), lab)
        A('So $c = %d$. Since $\\gcd(%d, %d) = 1$ and $%d \\cdot %d = %d \\equiv 1 %s$, Theorem 5 gives $%s \\equiv %s \\equiv %d %s$' % (c, m, n, e, dd, e * dd, pm(t), ex(c, dd), ex(m, e * dd), m, pm(n)) in sol, lab + ': the solution states c and why decrypting returns the message')
        ver.update([m, n, e, dd, c, t, e * dd])
    elif k == 'tf':
        A(typ == 'tf' and q in TF and d['ans'] is TF[q], lab + ': the statement is on the list of true-or-false items, with the truth value computed there')
        if q in TF_SOL:
            A(TF_SOL[q][1] and TF_SOL[q][0] in sol and ('The statement is ' + ('true' if d['ans'] else 'false')) not in sol, lab + ': the solution gives the reason with the computed numbers')
    else:
        A(False, lab + ': unknown drill kind ' + k)
A(len(C.DRILL) == 20 and 'All 20' in practice and 'Twenty prompts' in practice, 'twenty drill items, as the drill tab says')
A(sorted(set(d['kind'] for d in C.DRILL if d['type'] != 'tf')) == sorted(C.DRILL_HINT), 'the hints are for exactly the drill kinds that take a number')
A(sum(1 for d in C.DRILL if d['type'] == 'tf') == len(TF) == 5, 'five true-or-false items, each on the list above')
# proof builder: the accepted orders are exactly the orders in which every line comes after the lines it depends on
DEPS = {
    'Proof 1': {1: [0], 3: [2], 4: [3], 5: [1, 4]},
    'Proof 2': {1: [0], 2: [1], 3: [2], 4: [2], 5: [3, 4]},
    'Proof 3': {1: [0], 3: [0, 2], 4: [1, 3]},
    'Proof 4': {1: [0], 2: [0], 3: [2], 4: [3], 5: [4]},
    'Proof 5': {1: [0], 2: [1], 3: [0], 4: [3], 5: [2, 4]},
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

# Statements printed false on purpose (outside the quiz distractors and the false drill statements).
INTENDED_FALSE = {'6 \\mid 20'}     # Quiz B 6: "The power $a^0 = 1$ would need $6 \mid 20$" (a condition that fails; tied in section 10b)
# Statements with their own check: the two repeating decimals of tab 3 (section 6).
OWN_CHECK = {'\\frac{1}{7} = 0.142857 142857', '\\frac{1}{37} = 0.027 027'}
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

SQ_TABLE = re.compile(r'<table class="cmp sq">.*?</table>', flags=re.S)
def sq_mod(mm):
    t = mm.group(0)
    hd = re.search(r'reduced modulo \$(\d+)\$', t)
    if not hd:
        return t
    return re.sub(r'\$([^$]*\\equiv[^$]*)\$', lambda m: m.group(0) if '\\pmod' in m.group(1) else '$%s \\pmod{%s}$' % (m.group(1), hd.group(1)), t)
def prep(text):
    # a formula that continues in the next one ("$...$ $= ...$", cut by hand or by a line break so that it can wrap) is read as one;
    # inside a squaring table every congruence is read modulo the n named in the table's heading
    return SQ_TABLE.sub(sq_mod, re.sub(r'\$(?:<br>| )\$(?==)', ' ', text))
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
DIVLINE = re.compile(r'(?<![\d^{(_])(\d[\d{},]*) = (\d[\d{},]*) \\cdot (\d[\d{},]*) \+ (\d+)(?![\d^_({]| \\cdot| \+)')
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
A(all_lines >= 60, 'only %d division lines X = q * n + r were found (expected at least 60)' % all_lines)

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
def sq_rows(a, e, n):
    """The rows of a squaring table for a^e modulo n: exponent, working, binary digit, used."""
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
for label, attrs, tbl, rows in TABLES:
    hd = rows[0]
    if 'class="cmp key"' in attrs:                                         # the symbol key: its formulas are read by the scanner and by the sentence ties
        table_ok(label, len(rows) >= 8 and all(len(r) == 3 for r in rows[1:]), 'symbols', [])
    elif 'class="cmp sq"' in attrs:
        h = re.fullmatch(r'Power of \$(\d+)\$, reduced modulo \$(\d+)\$', hd[1]); he = re.fullmatch(r'Binary digit of \$(\d+)\$', hd[2])
        ok = bool(h and he) and hd[0] == 'Exponent' and hd[3] == 'Used'
        if ok:
            a, n, e = int(h.group(1)), int(h.group(2)), int(he.group(1))
            ok = rows[1:] == sq_rows(a, e, n)
            used = re.findall(r'<tr( class="used")?>\s*<td>', tbl)
            A([bool(u_) for u_ in used] == [b_ == '1' for b_ in binstr(e)[::-1]], '%s: the shaded rows of the squaring table are the rows whose binary digit is 1' % label)
            # the sentence before the table writes e as a sum of powers of 2 and in binary
        table_ok(label, ok, 'repeated squares (%s)' % hd[1], rows)
    elif hd == ['Unit $u$', '$3 \\cdot u$', 'Remainder modulo $7$']:
        table_ok(label, rows[1:] == [['$%d$' % u, '$3 \\cdot %d = %d$' % (u, 3 * u), '$%d$' % ((3 * u) % 7)] for u in cop(7)] and cop(7) == list(range(1, 7)), 'the products 3u modulo 7', rows)
    elif hd[0] == 'Way to find $3^{-1}$ modulo $7$':
        scan_row = ', '.join('$3 \\cdot %d = %d%s$' % (x, 3 * x, '' if 3 * x < 7 else ' \\equiv %d' % ((3 * x) % 7)) for x in range(1, inv(3, 7) + 1)) + '. The inverse is $%d$.' % inv(3, 7)
        euclid = '$7 = 2 \\cdot 3 + 1$, so $1 = 7 - 2 \\cdot 3$ and $3^{-1} \\equiv -2 \\equiv %d$.' % ((-2) % 7)
        power = '$3^{7 - 2} = 3^5 = %d = %d \\cdot 7 + %d$. The inverse is $%d$.' % (3 ** 5, 3 ** 5 // 7, 3 ** 5 % 7, mpow(3, 5, 7))
        table_ok(label, [r[1] for r in rows[1:]] == [scan_row, euclid, power] and inv(3, 7) == 5 == mpow(3, 5, 7) == (-2) % 7 and 7 - 2 * 3 == 1
                 and [r[0] for r in rows[1:]] == ['Scan the row (Sheet 5, method 1)', 'Extended Euclidean algorithm (Sheet 5, method 2)', 'A power (Theorem 3)']
                 and [r[2] for r in rows[1:]] == ['A small modulus.', 'Any modulus.', 'A prime modulus. Tab 2 gives the version for any modulus.'], 'three ways to find the inverse of 3 modulo 7', rows)
    elif hd == ['Modulus $n$', '$\\varphi(n)$', 'Unit $a$', '$a^{\\varphi(n)}$', 'Check']:
        ok = len(rows) == 7
        for r in rows[1:]:
            n, t, a = (int(re.fullmatch(r'\$(\d+)\$', c).group(1)) for c in r[:3])
            v = a ** phi(n)
            ok = ok and t == phi(n) and g(a, n) == 1 and 1 < a < n and r[3] == '$%s = %d$' % (ex(a, t), v) and r[4] == '$%d = %d \\cdot %d + 1$' % (v, v // n, n) and v % n == 1
        table_ok(label, ok, "Euler's theorem checked for six moduli", rows)
    elif 'op-table row pv' in attrs:
        n = int(re.search(r'powers of the units modulo (\d+)', attrs).group(1)); K = len(hd) - 1
        want = [['$k$'] + [str(k) for k in range(1, K + 1)]] + [['$%d^k$' % a] + [str(v) for v in plist(a, n, K)] for a in cop(n)]
        ones = [bool(c) for c in re.findall(r'<td( class="one")?>', tbl)]
        flat = [v == 1 for a in cop(n) for v in plist(a, n, K)]
        table_ok(label, rows == want and K == 2 * phi(n) and ones == flat, 'powers of the units modulo %d' % n, rows)
    elif hd == ['Modulus and base', 'The powers $a^1, a^2, a^3, \\ldots$ reduced', 'What goes wrong']:
        ok = len(rows) == 4
        for r in rows[1:]:
            m_ = re.fullmatch(r'\$n = (\d+)\$, \$a = (\d+)\$', r[0]); L = re.fullmatch(r'\$([\d, ]+), \\ldots\$', r[1])
            ok = ok and bool(m_ and L)
            if ok:
                n, a = int(m_.group(1)), int(m_.group(2)); P = [int(v) for v in L.group(1).split(', ')]
                ok = g(a, n) > 1 and P == plist(a, n, len(P)) and len(P) >= 6 and 1 not in plist(a, n, 3 * n)
        ok = ok and rows[1][2] == 'Never $1$. And $2^4 \\equiv %d$, while $2^0 = 1$: the exponents $4$ and $0$ are congruent modulo $\\varphi(10) = %d$, but the powers are not congruent.' % (mpow(2, 4, 10), phi(10)) and (4 - 0) % phi(10) == 0 and mpow(2, 4, 10) != 1
        ok = ok and rows[2][2] == 'Every power is $5$.' and set(plist(5, 10, 40)) == {5} and rows[3][2] == 'From the second power on, every power is $0$.' and plist(6, 12, 40)[0] == 6 and set(plist(6, 12, 40)[1:]) == {0}
        table_ok(label, ok, 'powers of three classes that are not units', rows)
    elif hd[0] == 'Unit $a$' and hd[2] == 'Order of $a$':
        h = re.fullmatch(r'\$a\^1, a\^2, a\^3, \\ldots\$ modulo \$(\d+)\$, up to the first \$1\$', hd[1])
        n = int(h.group(1)) if h else 0
        table_ok(label, bool(h) and rows[1:] == [['$%d$' % a, '$%s$' % J(plist(a, n, order(a, n))), '$%d$' % order(a, n)] for a in cop(n)], 'the orders of the units modulo %d' % n, rows)
    elif hd == ['Modulus', '$\\varphi(n)$', 'Primitive roots', 'The powers of one of them']:
        ok = len(rows) == 5
        for r in rows[1:]:
            n = int(re.fullmatch(r'\$(\d+)\$', r[0]).group(1)); R = proots(n)
            ok = ok and r[1] == '$%d$' % phi(n)
            if R:
                ok = ok and r[2] == '$%s$' % J(R) and r[3] == 'Powers of $%d$: $%s$' % (R[0], J(plist(R[0], n, phi(n)))) and sorted(plist(R[0], n, phi(n))) == cop(n)
            else:
                U = [a for a in cop(n) if a != 1]
                ok = ok and r[2] == 'none' and n == 8 and r[3] == '$3^2 = 9$, $5^2 = 25$ and $7^2 = 49$ are all congruent to $1$, so every order is $1$ or $2$.' and U == [3, 5, 7] and all((a * a) % n == 1 for a in U) and max(order(a, n) for a in cop(n)) == 2 < phi(n)
        table_ok(label, ok, 'primitive roots for four moduli', rows)
    elif hd == ['$e$', 'As a sum of powers of $2$', 'Binary form', 'Binary digits $b$']:
        table_ok(label, len(rows) == 6 and rows[1:] == [['$%s$' % sep(e), '$%s$' % ' + '.join(map(str, bsum(e))), '$%s_2$' % binstr(e), '$%d$' % len(binstr(e))] for e in (13, 23, 90, 100, 1000)] and all(sum(bsum(e)) == e for e in (13, 23, 90, 100, 1000)), 'binary forms', rows)
    elif hd == ['$e$', 'Binary form', 'Digits $b$', 'Ones $s$', 'Direct: $e - 1$', 'Square and multiply: $(b - 1) + (s - 1)$']:
        want = []
        for e in (13, 23, 90, 1000, 1000000):
            b_ = binstr(e); nb, ns = len(b_), b_.count('1')
            want.append(['$%s$' % '{:,}'.format(e).replace(',', '{,}') if e >= 10000 else '$%d$' % e, '$%s_2$' % b_, '$%d$' % nb, '$%d$' % ns, '$%s$' % ('{:,}'.format(e - 1).replace(',', '{,}') if e - 1 >= 10000 else str(e - 1)), '$%d + %d = %d$' % (nb - 1, ns - 1, nb + ns - 2)])
        table_ok(label, rows[1:] == want and all(sqm_cost(e) == len(binstr(e)) + binstr(e).count('1') - 2 for e in (13, 23, 90, 1000, 1000000)), 'multiplication counts', rows)
    elif hd == ['$n$', 'Base $a$', '$a^{n - 1}$ modulo $n$', 'What the test says', 'The truth']:
        ok = len(rows) == 6
        for r in rows[1:]:
            n, a, v = (int(re.fullmatch(r'\$(\d+)\$', c).group(1)) for c in r[:3])
            f_ = fz(n)
            ok = ok and v == mpow(a, n - 1, n) and r[3] == ('nothing for certain' if v == 1 else 'composite') and g(a, n) == 1
            if is_prime(n):
                ok = ok and r[4] == '$%d$ is prime' % n and v == 1
            else:
                prod = '$%d = %s$' % (n, ' \\cdot '.join(str(p) for p, e_ in f_ for _ in range(e_)))
                ok = ok and r[4] in (prod, prod + ' is composite', '$%d$ is composite, and it passes for the base $%d$' % (n, a)) and (('passes' in r[4]) <= (v == 1))
        table_ok(label, ok, 'Fermat tests', rows)
    else:
        A(False, '%s: a table that no rule rebuilds, with the heading %s' % (label, hd))
A(tables_rebuilt == len(TABLES) == 18, '%d tables were rebuilt out of %d (expected 18)' % (tables_rebuilt, len(TABLES)))
A(sum(1 for t in TABLES if 'cmp sq' in t[1]) == 6, 'six squaring tables')

# ───────── 5. lists of numbers ─────────
# Every list of three or more numbers printed outside the rebuilt tables is one of these, or it is named in LIST_OK
# with the reason it is printed. A list that depends on a modulus (units, powers, products reduced, orders, repeated
# squares) has to fit the modulus named nearest to it in the text, when one is named in the same sentence after it or within 260 characters before it.
LIST_OK = {}
def LK(prefix, items, why):
    LIST_OK[(prefix, tuple(items))] = why
lists_seen, list_kinds = 0, {}
MODS = range(2, 260)
def classify(L, tail, nm):
    """nm: the modulus named nearest to the list (None when there is none)."""
    def fits(cands):
        cands = list(cands)
        return bool(cands) and (nm is None or nm in cands)
    if tail is None and L == divs(L[-1]) and len(L) >= 3:
        return 'divisors'
    if tail is None and L[0] == 1 and fits(n for n in MODS if L == cop(n)):
        return 'units'
    a = L[0]
    if fits(n for n in MODS if n > max(L) and L == plist(a, n, len(L))) and tail is None:
        return 'powers'
    if tail is None and fits(n for n in range(2, 80) if len(L) == phi(n) and n > max(L) and L == [(a * u) % n for u in cop(n)]):
        return 'products a*u reduced'
    if tail is None and any(L == [a * u for u in cop(n)] for n in ([nm] if nm else range(2, 80))):
        return 'products a*u'
    if tail is None and fits(n for n in range(2, 80) if L == [order(u, n) for u in cop(n)]):
        return 'orders of the units'
    if tail is None and fits(n for n in range(2, 80) if any(L == [u for u in cop(n) if order(u, n) == d_] for d_ in divs(phi(n)))):
        return 'units of one order'
    if tail is None and fits(n for n in MODS if n > max(L) and all((x * x) % n == y for x, y in zip(L, L[1:]))):
        return 'repeated squares'
    if all(y == 2 * x for x, y in zip(L, L[1:])) and L[0] in (1, 2) and tail is None:
        return 'powers of 2'
    steps = {b - a_ for a_, b in zip(L, L[1:])}
    if len(steps) == 1 and min(steps) > 0 and (tail is None or (tail - L[-1]) % min(steps) == 0):
        return 'spaced'
    return None
MOD_KINDS = ('units', 'powers', 'products a*u reduced', 'products a*u', 'orders of the units', 'units of one order', 'repeated squares')
LK('tabs_b.html [Common mistakes and what to check Not reducing', [1, 0, 1, 1], 'the binary digits of 13 read from the right; tied in section 10b')
for label, text in UNITS:
    plain_u = re.sub(r'<[^>]+>', ' ', re.sub(r'<table class="(?:cmp|cmp sq|op-table row pv)".*?</table>', ' ', text, flags=re.S))      # those tables are rebuilt in section 4; the symbol key is read here
    for mm in re.finditer(r'(?<!\$)\$([^$]+?)\$(?!\$)', plain_u):
        seg = mm.group(1)
        t = _html.unescape(seg).replace('{,}', '').strip()
        t = re.sub(r'^[a-z] = ', '', t)                                    # k = 0, 3, 6, 9, ...
        t = re.sub(r',\s*\\l?dots\s*$', '', t)
        tail = None
        m2 = re.fullmatch(r'(.+?),\s*\\l?dots\s*,\s*(\d+)', t)
        if m2:
            t, tail = m2.group(1), int(m2.group(2))
        if not re.fullmatch(r'-?\d+(?:,\s*-?\d+){2,}', t):
            continue
        L = [int(v) for v in re.split(r',\s*', t)]
        lists_seen += 1
        nm = nearest_mod(plain_u, mm.start(), mm.end(), window=260)
        kind = classify(L, tail, nm)
        if kind is None:
            hit = [why for (pre, items), why in LIST_OK.items() if label.startswith(pre) and items == tuple(L)]
            kind = 'reviewed' if hit else None
        list_kinds[kind] = list_kinds.get(kind, 0) + 1
        A(kind is not None, '%s: the list $%s$ (nearest modulus: %s) is not units, divisors, powers, products, orders, repeated squares or equally spaced' % (label, seg, nm))
        if kind is not None:
            ver(label).update([abs(v) for v in L] + ([tail] if tail else []) + ([nm] if nm and kind in MOD_KINDS else []))
A(lists_seen >= 50, 'only %d lists of numbers were found (expected at least 50)' % lists_seen)

# ───────── 6. sentences that call a number prime or composite, state an order, a primitive root, a digit count or the last digits of a power ─────────
claims = 0
NUMS = r'\$(-?\d[\d{},]*)\$'
def n_(s):
    return int(s.replace('{,}', ''))
CL_PRIME = re.compile(r'(?<!than )(?<!than the )' + NUMS + r'(?: = [^$]*\$)? (?:is|are) (not )?(prime|composite)\b(?!\?)')
CL_PRIME2 = re.compile(r'\$(\d+) = [^$]*\$ is (prime|composite)\b')
CL_ORDER = re.compile(r'(?<!does not say that )the order of ' + NUMS + r'(?: modulo ' + NUMS + r')? is ' + NUMS)
CL_HASORD = re.compile(r'\$a = (\d+)\$, which has order ' + NUMS)
CL_PROOT = re.compile(NUMS + r' is (not )?a primitive root modulo ' + NUMS + r'(?:, and ' + NUMS + r' is not)?')
CL_DIGITS = re.compile(r'\$(\d+)\^\{(\d+)\}\$ has ' + NUMS + r' digits')
CL_LAST1 = re.compile(r'[Tt]he last digit of \$(\d+)\^\{(\d+)\}\$ is ' + NUMS)
CL_LAST2 = re.compile(r'[Tt]he last two digits of \$(\d+)\^\{(\d+)\}\$ are ' + NUMS)
CL_NOTUNIT = re.compile(NUMS + r' is not a unit(?: modulo ' + NUMS + r')?')
CL_ISUNIT = re.compile(r'\$a = (\d+)\$ is (not )?a unit, since \$\\gcd\((\d+), (\d+)\) = (\d+)\$')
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
    for mm in CL_ORDER.finditer(pl):
        a = n_(mm.group(1)); n = n_(mm.group(2)) if mm.group(2) else nearest_mod(pl, mm.start(), mm.end(), window=400); k = n_(mm.group(3)); claims += 1
        A(n is not None and order(a, n) == k, '%s: "%s" (modulus read as %s)' % (label, mm.group(0), n))
        ver(label).update([a, k] + ([n] if n else []))
    for mm in CL_HASORD.finditer(pl):
        a, k = int(mm.group(1)), n_(mm.group(2)); n = nearest_mod(pl, mm.start(), mm.end(), window=400); claims += 1
        A(n is not None and order(a, n) == k, '%s: "%s" (modulus read as %s)' % (label, mm.group(0), n))
        ver(label).update([a, k])
    for mm in CL_PROOT.finditer(pl):
        a, n = n_(mm.group(1)), n_(mm.group(3)); claims += 1
        A((order(a, n) == phi(n)) != bool(mm.group(2)) and (not mm.group(4) or (order(n_(mm.group(4)), n) not in (None, phi(n)))), '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a, n] + ([n_(mm.group(4))] if mm.group(4) else []))
    for mm in CL_DIGITS.finditer(pl):
        a, e, dgt = int(mm.group(1)), int(mm.group(2)), n_(mm.group(3)); claims += 1
        A(len(str(a ** e)) == dgt, '%s: "%s" (it has %d)' % (label, mm.group(0), len(str(a ** e))))
        ver(label).update([a, e, dgt])
    for mm in CL_LAST1.finditer(pl):
        a, e, v = int(mm.group(1)), int(mm.group(2)), n_(mm.group(3)); claims += 1
        A(mpow(a, e, 10) == v, '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a, e, v])
    for mm in CL_LAST2.finditer(pl):
        a, e, v = int(mm.group(1)), int(mm.group(2)), n_(mm.group(3)); claims += 1
        A(mpow(a, e, 100) == v and v >= 10, '%s: "%s"' % (label, mm.group(0)))
        ver(label).update([a, e, v])
    for mm in CL_NOTUNIT.finditer(pl):
        a = n_(mm.group(1)); n = n_(mm.group(2)) if mm.group(2) else nearest_mod(pl, mm.start(), mm.end(), window=400); claims += 1
        A(n is not None and g(a, n) > 1, '%s: "%s" (modulus read as %s)' % (label, mm.group(0), n))
        ver(label).update([a] + ([n] if n else []))
    for mm in CL_ISUNIT.finditer(pl):
        a, a2, n, d_ = int(mm.group(1)), int(mm.group(3)), int(mm.group(4)), int(mm.group(5)); claims += 1
        A(a == a2 and g(a, n) == d_ and (d_ == 1) != bool(mm.group(2)), '%s: "%s"' % (label, mm.group(0)))
A(claims >= 30, 'only %d claim sentences were found (expected at least 30)' % claims)

# ── the two repeating decimals of tab 3: the digits by long division, and the period is the order of 10 ──
def decimals(d_, k):
    out, r = '', 1
    for _ in range(k):
        r *= 10; out += str(r // d_); r %= d_
    return out
A('$\\frac{1}{7} = 0.%s\\,%s\\ldots$' % (decimals(7, 6), decimals(7, 12)[6:]) in tabs_b and order(10, 7) == 6 and decimals(7, 12)[:6] == decimals(7, 12)[6:], 'the decimal of 1/7 repeats with period 6, the order of 10 modulo 7')
A('$\\frac{1}{37} = 0.%s\\,%s\\ldots$' % (decimals(37, 3), decimals(37, 6)[3:]) in tabs_b and order(10, 37) == 3 and decimals(37, 6)[:3] == decimals(37, 6)[3:], 'the decimal of 1/37 repeats with period 3, the order of 10 modulo 37')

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
_U = lambda n: cop(n)
_T1ok = all(sorted((a * u) % n for u in _U(n)) == _U(n) for n in range(2, 40) for a in _U(n))
key(QA, 1, 'Let $\\gcd(a, n) = 1$. Every unit modulo $n$ is multiplied by $a$ and reduced modulo $n$. What does the list of results look like?',
    'The same units, each exactly once, possibly in a new order', ['Every result is $1$', 'Some units appear twice and others are missing', 'The same units in the same order, whatever $a$ is'],
    _T1ok and [(3 * u) % 7 for u in _U(7)] != _U(7) and [(3 * u) % 7 for u in _U(7)] != [1] * 6)
_FLT = all(mpow(a, p - 1, p) == 1 for p in PRIMES[:25] for a in range(1, p))
key(QA, 2, "Which statement is Fermat's little theorem?", 'If $p$ is prime and $p \\nmid a$, then $a^{p - 1} \\equiv 1 \\pmod p$',
    ['If $p$ is prime, then $a^{p} \\equiv 1 \\pmod p$ for every integer $a$', 'If $\\gcd(a, n) = 1$, then $a^{n - 1} \\equiv 1 \\pmod n$ for every $n \\ge 2$', 'If $p$ is prime and $p \\nmid a$, then $a^{p - 1} \\equiv a \\pmod p$'],
    _FLT and mpow(2, 7, 7) != 1 and g(2, 9) == 1 and mpow(2, 8, 9) != 1 and mpow(2, 6, 7) != 2)
key(QA, 3, "The proof of Fermat's little theorem reaches $a^{p - 1} \\cdot P \\equiv P \\pmod p$, with $P = 1 \\cdot 2 \\cdots (p - 1)$. Why can $P$ be cancelled?",
    '$P$ is a product of units, so it is a unit modulo $p$', ['$P$ is smaller than $p$', '$P$ is congruent to $1$ modulo $p$', 'Any nonzero factor can be cancelled from any congruence'],
    all(g(math.factorial(p - 1), p) == 1 for p in PRIMES[:15]) and math.factorial(6) > 7 and math.factorial(6) % 7 != 1 and (2 * 1 - 2 * 4) % 6 == 0 and (1 - 4) % 6 != 0)
key(QA, 4, 'Which statement holds for every prime $p$ and every integer $a$, with no further condition?', '$a^p \\equiv a \\pmod p$',
    ['$a^{p - 1} \\equiv 1 \\pmod p$', '$a \\cdot a^{p - 2} \\equiv 1 \\pmod p$', '$a^p \\equiv 1 \\pmod p$'],
    all((mpow(a % p, p, p) - a) % p == 0 for p in PRIMES[:15] for a in range(-5, 3 * p)) and mpow(7, 6, 7) != 1 and (7 * mpow(7, 5, 7)) % 7 != 1 and mpow(7, 7, 7) != 1)
_EUL = all(mpow(a, phi(n), n) == 1 for n in range(2, 80) for a in _U(n))
key(QA, 5, "Euler's theorem says $a^{\\varphi(n)} \\equiv 1 \\pmod n$. For which integers $a$?", 'For every $a$ with $\\gcd(a, n) = 1$',
    ['For every integer $a$', 'Only for prime numbers $a$', 'Only for $a$ smaller than $\\varphi(n)$'],
    _EUL and mpow(2, 4, 10) != 1 and not is_prime(9) and mpow(9, 4, 10) == 1 and 7 > phi(10) and mpow(7, 4, 10) == 1)
_T5 = all(mpow(a, e, n) == mpow(a, e % phi(n), n) for n in range(2, 40) for a in _U(n) for e in range(0, 3 * n))
key(QA, 6, 'Let $a$ be a unit modulo $n$. In $a^e \\bmod n$, the exponent $e$ may be replaced by its remainder modulo which number?', '$\\varphi(n)$', ['$n$', '$n - 1$', '$a$'],
    _T5 and mpow(2, 5, 3) != mpow(2, 5 % 3, 3) and mpow(3, 10, 10) != mpow(3, 10 % 9, 10) and mpow(3, 4, 10) != mpow(3, 4 % 3, 10))
key(QA, 7, 'What is the order of a unit $a$ modulo $n$?', 'The smallest integer $k \\ge 1$ with $a^k \\equiv 1 \\pmod n$',
    ['The number of units modulo $n$', 'The smallest integer $k \\ge 1$ with $k \\cdot a \\equiv 1 \\pmod n$', 'The largest integer $k$ with $a^k \\equiv 1 \\pmod n$'],
    order(2, 7) == 3 != phi(7) and inv(2, 7) == 4 != order(2, 7) and all(mpow(2, 3 * j, 7) == 1 for j in range(1, 30)))
_T6 = all((mpow(a, k, n) == 1) == (k % order(a, n) == 0) for n in range(2, 40) for a in _U(n) for k in range(0, 3 * n))
key(QA, 8, 'Let $d = \\operatorname{ord}_n(a)$. Which exponents $k \\ge 0$ satisfy $a^k \\equiv 1 \\pmod n$?', 'Exactly the multiples of $d$',
    ['Exactly the divisors of $d$', 'Only $k = d$', 'Exactly the multiples of $\\varphi(n)$'],
    _T6 and order(2, 7) == 3 and mpow(2, 1, 7) != 1 and mpow(2, 6, 7) == 1 and mpow(2, 3, 7) == 1 and 3 % phi(7) != 0)
key(QA, 9, 'What does square and multiply use to compute $a^e \\bmod n$?', 'The binary form of $e$: repeated squarings, then a product of the squares that the binary digits pick',
    ['The prime factorization of $n$', 'The full list of powers $a^1, a^2, \\ldots, a^e$', 'The inverse of $a$ modulo $n$'], bsum(13) == [8, 4, 1] and sqm_cost(13) == 5 and 13 - 1 == 12)
key(QA, 10, 'A number $n$ passes the Fermat test for the base $2$: $2^{n - 1} \\equiv 1 \\pmod n$. What follows?', 'Nothing for certain: $n$ may be prime, or a composite number that passes for this base',
    ['$n$ is prime', '$n$ is composite', '$n$ is even'], is_prime(97) and mpow(2, 96, 97) == 1 and mpow(2, 340, 341) == 1 and 341 == 11 * 31 and 97 % 2 == 1 == 341 % 2 and 2 ** 10 == 3 * 341 + 1)
num_key(QB, 1, 'What is $5^{100} \\bmod 7$?', mpow(5, 100, 7), [mpow(5, 100 % 7, 7), mpow(5, 0, 7), mpow(5, 1, 7)], mpow(5, 100 % 7, 7) == 4 and 100 % 6 == 4)
key(QB, 2, 'Theorem 3 gives the inverse of $2$ modulo $11$ as a power of $2$. Which line is correct?', '$2^{-1} \\equiv 2^9 \\equiv %d \\pmod{11}$' % inv(2, 11),
    ['$2^{-1} \\equiv 2^{10} \\equiv 1 \\pmod{11}$', '$2^{-1} \\equiv 2^{11} \\equiv 2 \\pmod{11}$', '$2^{-1} \\equiv 2^9 \\equiv 5 \\pmod{11}$'],
    inv(2, 11) == mpow(2, 9, 11) == 6 and mpow(2, 10, 11) == 1 and mpow(2, 11, 11) == 2 and (2 * 5) % 11 != 1)
num_key(QB, 3, 'What is the last digit of $3^{1234}$?', mpow(3, 1234, 10), [mpow(3, 1234 % 10, 10), mpow(3, 1, 10), mpow(3, 3, 10)], mpow(3, 1234 % 10, 10) == 1 and mpow(3, 1, 10) == 3 and mpow(3, 3, 10) == 7 and 1234 % 4 == 2)
num_key(QB, 4, 'What is $7^{50} \\bmod 15$?', mpow(7, 50, 15), [mpow(7, 50 % 14, 15), mpow(7, 50 % 15, 15), mpow(7, 3, 15)], mpow(7, 50 % 14, 15) == 1 and mpow(7, 50 % 15, 15) == 7 and mpow(7, 3, 15) == 13)
num_key(QB, 5, 'What is $\\operatorname{ord}_{13}(3)$?', order(3, 13), [phi(13), 6, inv(3, 13)], mpow(3, 6, 13) == 1 == mpow(3, 12, 13) and inv(3, 13) == 9 and phi(13) % 9 != 0)
key(QB, 6, 'Let $\\operatorname{ord}_n(a) = 6$. Which power is congruent to $a^{20}$ modulo $n$?', '$a^2$', ['$a^0 = 1$', '$a^3$', '$a^4$'],
    20 % 6 == 2 and all(mpow(a, 20, n) == mpow(a, 2, n) and len({mpow(a, j, n) for j in (0, 2, 3, 4)}) == 4 for n in range(2, 60) for a in _U(n) if order(a, n) == 6) and order(3, 7) == 6)
key(QB, 7, 'What is the binary form of $37$?', '$%s_2$' % binstr(37), ['$101001_2$', '$110101_2$', '$100111_2$'], [int(x, 2) for x in ('101001', '110101', '100111')] == [41, 53, 39] and int(binstr(37), 2) == 37)
num_key(QB, 8, 'How many multiplications does square and multiply use for the exponent $e = 100$?', sqm_cost(100), [100 - 1, len(binstr(100)), 2 * len(binstr(100)) - 2], len(binstr(100)) == 7 and 100 - 1 == 99 and 2 * 7 - 2 == 12)
key(QB, 9, 'A Fermat test on $n = 15$ with the base $2$ gives $2^{14} \\equiv %d \\pmod{15}$. What does this show?' % mpow(2, 14, 15), '$15$ is composite', ['$15$ is prime', 'Nothing, because the result is not $0$', '$2$ is a factor of $15$'],
    mpow(2, 14, 15) != 1 and g(2, 15) == 1 and not is_prime(15) and 15 % 2 != 0)
num_key(QB, 10, 'With the toy key $n = 55$, $e = 7$, $d = 23$, the message $m = 4$ is encrypted. What is $c \\equiv 4^7 \\pmod{55}$?', mpow(4, 7, 55), [4 * 7, mpow(4, 23, 55), 4], (7 * 23) % phi(55) == 1 and mpow(4, 23, 55) == 9 and 4 * 7 == 28 and mpow(mpow(4, 7, 55), 23, 55) == 4)
# explanations never name an option by its position (the options are shuffled)
for qid, qs in C.QUIZ.items():
    for i, q_ in enumerate(qs):
        A(not re.search(r'\b(first|second|third|fourth|last) (option|choice|answer)|\boption [A-D]\b|\b[Cc]hoice [A-D]\b', q_['exp']), '%s q%d: the explanation names an option by its position, and the options are shuffled' % (qid, i + 1))

# ───────── 8. theorems and stated facts, by brute force ─────────
if not os.environ.get('NT7_FAST'):
    R_ = range
    A(_T1ok, 'Theorem 1: for a unit a the products a*u, reduced, are the units again, each once (n up to 39)')
    A(all(sorted((a * u) % n for u in _U(n)) != _U(n) for n in R_(2, 40) for a in R_(0, n) if g(a, n) > 1), 'the rearrangement fails for every class that is not a unit (n up to 39)')
    A(_FLT and all(mpow(a, p - 1, p) == 1 for p in PRIMES[:40] for a in (p + 1, 2 * p + 1, 5 * p - 1)), "Theorem 2: Fermat's little theorem for the first primes")
    A(all((mpow(a % p, p, p) - a) % p == 0 for p in PRIMES[:25] for a in R_(-p, 2 * p + 1)) and all(mpow(a, p - 2, p) == inv(a, p) for p in PRIMES[1:25] for a in R_(1, p)) and inv(1, 2) == 1, 'Theorem 3: a^p = a for every integer, and a^(p-2) is the inverse')
    A(all(mpow(a, phi(n), n) == 1 for n in R_(2, 150) for a in _U(n)), "Theorem 4: Euler's theorem for n up to 149")
    A(all(phi(p) == p - 1 for p in PRIMES[:60]), "Euler's theorem with a prime modulus is Fermat's little theorem: phi(p) = p - 1")
    A(_T5 and all(mpow(a, e, n) == mpow(a, f, n) for n in R_(2, 30) for a in _U(n) for e in R_(0, 40) for f in R_(0, e + 1) if (e - f) % phi(n) == 0), 'Theorem 5: exponents congruent modulo phi(n) give congruent powers of a unit')
    A(all(order(a, n) is not None and 1 <= order(a, n) <= phi(n) for n in R_(2, 150) for a in _U(n)) and all(1 not in plist(a, n, 3 * n) for n in R_(2, 60) for a in R_(0, n) if g(a, n) > 1), 'every unit has an order, at most phi(n), and no power of a class that is not a unit is 1')
    A(_T6, 'Theorem 6: a^k = 1 exactly when the order divides k')
    A(all(phi(n) % order(a, n) == 0 for n in R_(2, 200) for a in _U(n)) and all((p - 1) % order(a, p) == 0 for p in PRIMES[:40] for a in R_(1, p)), 'Theorem 7: the order divides phi(n)')
    A(all((mpow(a, i_, n) == mpow(a, j_, n)) == ((i_ - j_) % order(a, n) == 0) for n in R_(2, 30) for a in _U(n) for i_ in R_(0, 40) for j_ in R_(0, i_ + 1))
      and all(len(set(plist(a, n, order(a, n)))) == order(a, n) for n in R_(2, 100) for a in _U(n)), 'Theorem 8: a^i = a^j exactly when i = j modulo the order, and the first d powers are different')
    def sqm_count(a, e, n):
        """Run square and multiply and count the multiplications."""
        bits = binstr(e)[::-1]; sq = a % n; count = 0; acc = None
        for i_, bit in enumerate(bits):
            if i_ > 0:
                sq = (sq * sq) % n; count += 1
            if bit == '1':
                if acc is None:
                    acc = sq
                else:
                    acc = (acc * sq) % n; count += 1
        return acc, count
    A(all(sqm_count(a, e, n) == (mpow(a, e, n), sqm_cost(e)) and sqm_cost(e) <= 2 * len(binstr(e)) - 2 for a in (2, 3, 7, 18) for n in (55, 91, 100, 221) for e in R_(1, 300)), 'Theorem 9: square and multiply gives a^e with (b - 1) + (s - 1) multiplications, at most 2b - 2')
    A(all((sqm_cost(e) == 2 * len(binstr(e)) - 2) == (set(binstr(e)) == {'1'}) for e in R_(1, 2000)), 'the bound 2b - 2 is reached exactly when every binary digit is 1')
    A(all(len(binstr(e)) == next(k for k in R_(1, 40) if 2 ** (k - 1) <= e < 2 ** k) for e in R_(1, 3000)), 'b binary digits means 2^(b-1) <= e < 2^b')
    # facts stated without proof
    A(all(len(proots(p)) == phi(p - 1) >= 1 for p in PRIMES[:40]), 'every prime up to 173 has a primitive root, phi(p - 1) of them')
    A(all(sum(1 for a in R_(1, p) if order(a, p) == d_) == phi(d_) for p in PRIMES[:30] for d_ in divs(p - 1)), 'modulo a prime p, each divisor d of p - 1 is the order of exactly phi(d) units')
    A(proots(8) == [] and proots(12) == [] and proots(15) == [] and proots(10) == [3, 7], 'no primitive root modulo 8, 12 or 15, and 3, 7 modulo 10')
    def carmichael(n):
        return not is_prime(n) and n > 1 and all(mpow(a, n - 1, n) == 1 for a in R_(1, n) if g(a, n) == 1)
    A([n for n in R_(2, 1200) if carmichael(n)] == [561, 1105], '561 is the smallest Carmichael number (and 1105 the next)')
    A(561 == 3 * 11 * 17 and [n for n in R_(3, 400, 2) if not is_prime(n) and mpow(2, n - 1, n) == 1] == [341], '341 is the smallest composite number that passes the Fermat test for the base 2')
    A(all(mpow(a, phi(n) + 1, n) == a for n in (6, 10, 15, 21, 30, 55, 77) for a in R_(0, n)) and mpow(2, phi(12) + 1, 12) != 2, 'a^(phi(n)+1) = a for every a when n is a product of different primes, and not modulo 12')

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
FIG_WANT = [
    ['multiply each unit modulo 7 by 3'] + S_(cop(7)) + S_(cop(7)) + ['a line joins u to 3 · u, reduced modulo 7', 'the same units, each one exactly once'],
    ['p = 7: raise a to the power p − 1 = 6', '2^{6} = ' + dl(2 ** 6, 7), '3^{6} = ' + dl(3 ** 6, 7), 'a^{p − 1} ≡ 1 (mod p)', 'p is prime and p does not divide a', 'the exponent is one less than the modulus'],
    ['a^{p} ≡ a (mod p), for every integer a', '3^{7} = ' + dl(3 ** 7, 7), 'a multiple of p works too: 7^{7} ≡ 0 ≡ 7', 'for a unit: a^{−1} ≡ a^{p − 2} (mod p)', '3^{5} = ' + dl(3 ** 5, 7),
     'so 3^{−1} ≡ %d. Check: 3 · %d = %s' % (inv(3, 7), inv(3, 7), dl(3 * inv(3, 7), 7))],
    ['units modulo 10: %s, so φ(10) = %d' % (J(cop(10)), phi(10)), '3^{4}', '= %d' % 3 ** 4, '7^{4}', '= %d' % 7 ** 4, '9^{4}', '= %d' % 9 ** 4, 'each one ends in the digit 1', 'a^{φ(n)} ≡ 1 (mod n)',
     'for every unit a: gcd(a, n) = 1', 'n prime: φ(p) = p − 1, and this is Fermat'],
    ['the last digit of 7^{222}', 'the exponent', '222 = %d · %d + %d' % (222 // phi(10), phi(10), 222 % phi(10)), 'is reduced modulo', 'φ(10) = %d' % phi(10),
     '7^{222} ≡ 7^{%d} = %d ≡ %d (mod 10)' % (222 % phi(10), 7 ** (222 % phi(10)), mpow(7, 222, 10)), 'base: reduce modulo n', 'exponent: reduce modulo φ(n)', 'only when gcd(a, n) = 1'],
    ['the powers a^{1}, a^{2}, a^{3}, ... modulo 10', 'a = 2, with gcd(2, 10) = %d' % g(2, 10)] + S_(plist(2, 10, 8)) + ['no 1 in the row, however far it goes', 'a = 3, with gcd(3, 10) = %d' % g(3, 10)] + S_(plist(3, 10, 8)) + ['check gcd(a, n) = 1 first'],
    ['modulo 7: list the powers up to the first 1', 'a = 2'] + S_(plist(2, 7, order(2, 7))) + ['ord_{7}(2) = %d: the first 1 is entry number %d' % (order(2, 7), order(2, 7)), 'a = 3'] + S_(plist(3, 7, order(3, 7)))
    + ['ord_{7}(3) = %d: the first 1 is entry number %d' % (order(3, 7), order(3, 7)), 'ord_{n}(a): the smallest k ≥ 1', 'with a^{k} ≡ 1 (mod n)'],
    ['modulo 7: when is 2^{k} ≡ 1?', 'k'] + S_(range(1, 13)) + ['2^{k}'] + S_(plist(2, 7, 12)) + ['2^{k} ≡ 1 at k = %s: the multiples of %d' % (J([k for k in range(1, 13) if mpow(2, k, 7) == 1]), order(2, 7)),
     'a^{k} ≡ 1 exactly when the order divides k', 'the orders modulo 7: %s' % J([order(a, 7) for a in cop(7)]), 'each one divides φ(7) = %d' % phi(7)],
    [x for k, v in enumerate(plist(3, 7, 6)) for x in (str(v), '3^{%d}' % (k + 1))] + ['each step:', '× 3', 'modulo 7: ord_{7}(3) = %d, so the period is %d' % (order(3, 7), order(3, 7)), 'a^{i} ≡ a^{j} exactly when i ≡ j (mod d)'],
    ['3^{13} modulo 100, with 13 = %s' % ' + '.join(S_(bsum(13))), 'exponent', '1', '2', '4', '8', 'power'] + S_([mpow(3, 2 ** i_, 100) for i_ in range(4)]) + ['digit of 13'] + list(binstr(13)[::-1])
    + ['3^{13} ≡ %s ≡ %d' % (' · '.join(S_([mpow(3, 2 ** i_, 100) for i_ in range(4) if binstr(13)[::-1][i_] == '1'])), mpow(3, 13, 100)),
       '%d squarings + %d multiplications = %d' % (len(binstr(13)) - 1, binstr(13).count('1') - 1, sqm_cost(13)), 'the direct way takes %d' % (13 - 1)],
    ['test n with the base a: compute a^{n − 1}', '2^{90} ≡ %d (mod 91), not 1' % mpow(2, 90, 91), 'so 91 is composite, for certain', '(91 = 7 · 13, but the test did not need it)', '2^{340} ≡ %d (mod 341)' % mpow(2, 340, 341),
     '341 passes, and yet 341 = 11 · 31', 'a pass is evidence, not a proof', 'fail: composite. pass: no conclusion'],
    ['toy key: n = 55, φ(55) = %d, e = 7, d = 23' % phi(55), 'message', '2', 'sent', str(mpow(2, 7, 55)), 'back', str(mpow(mpow(2, 7, 55), 23, 55)), 'power 7', 'power 23',
     '2^{7} ≡ %d and %d^{23} ≡ %d (mod 55)' % (mpow(2, 7, 55), mpow(2, 7, 55), mpow(mpow(2, 7, 55), 23, 55)), 'e · d = %d = %d · %d + %d' % (7 * 23, 7 * 23 // phi(55), phi(55), 7 * 23 % phi(55)),
     'm^{ed} = m^{4 · φ(n) + 1} ≡ m (mod n)', 'for gcd(m, n) = 1, by Euler’s theorem'],
]
A(len(FIGS) == len(FIG_WANT) == 12, 'twelve cheat-sheet figures')
for i_, (got, want) in enumerate(zip(FIGS, FIG_WANT)):
    A(got == want, 'cheat-sheet figure %d: its labels are not what the numbers give: %s' % (i_ + 1, [(a_, b_) for a_, b_ in zip(got, want) if a_ != b_][:3] or (len(got), len(want))))
A(7 * 13 == 91 and 11 * 31 == 341 and 7 * 23 // phi(55) == 4 and (7 * 23) % phi(55) == 1 and mpow(7, 7, 7) == 0, 'the fixed numbers in the figure labels')


# ───────── 7c. congruences written with letters ─────────
# A statement such as $a^{p - 1} \equiv 1 \pmod p$ has no numbers for the scanner to test. Each congruence written with the
# letters a, p and n alone is tested here by substitution: p runs over primes, n over composite moduli, a over the units
# from 2 up. A statement of the sheet has to hold in every case. A condition, a case of a proof or a wrong quiz option has to
# fail in some case. The table says which is which and how often each form is printed, so a changed exponent is caught
# even when it turns one form into another.
LET_ALLOWED = re.compile(r'^(?:[apn0-9\s\+\-\(\)\{\}\^=\.,]|\\cdot|\\equiv|\\not\\equiv|\\pmod|\\varphi|\\boxed|\\left|\\right)+$')
def let_forms(s):
    s = re.sub(r'<svg.*?</svg>', '', s, flags=re.S)
    D = re.findall(r'\$\$(.+?)\$\$', s, flags=re.S)
    s2 = re.sub(r'\$\$.+?\$\$', ' ', s, flags=re.S)
    return [' '.join(x.split()) for x in D + re.findall(r'\$([^$]+)\$', s2)]
LET_P = (3, 5, 7, 11, 13)
LET_N = (4, 6, 8, 9, 10, 12, 15, 16, 21, 25)
def let_holds(x, hint=None):
    """True when the congruence holds for every unit a >= 2 of every modulus tried, False when it fails for one, None when it
    cannot be read. hint: a number to use as the modulus when the formula names none, or 'ord6' for a unit of order 6."""
    mm = re.match(r'^\\boxed\{(.*)\}$', x)
    if mm:
        x = mm.group(1)
    pm_ = re.search(r'\\pmod\s*(?:\{(\w+)\}|(\w))', x)
    x = re.sub(r'\\pmod\s*(?:\{\w+\}|\w)', '', x)
    bare = re.sub(r'\\[a-zA-Z]+', '', x)                           # the letters that are left once the command names are gone
    x = x.replace('\\not\\equiv', ' !~ ').replace('\\equiv', ' ~ ').replace('\\cdot', '*').replace('\\left', '').replace('\\right', '')
    x = x.replace('\\varphi(n)', 'F_N').replace('\\varphi(p)', 'F_P').replace('a^{-1}', 'I_A')
    x = re.sub(r'\^\{([^{}]*)\}', r'**(\1)', x)
    x = re.sub(r'\^(\w)', r'**\1', x)
    if '\\' in x or '{' in x:
        return None
    tok = (pm_.group(1) or pm_.group(2)) if pm_ else None
    if tok is None:
        tok = str(hint) if hint is not None else ('p' if 'p' in bare else ('n' if 'n' in bare else None))
    if hint == 'ord6':
        cases = [(a, n) for n in range(7, 40) for a in cop(n) if order(a, n) == 6]
    elif tok == 'p':
        cases = [(a, p) for p in LET_P for a in range(2, p)]
    elif tok == 'n':
        cases = [(a, n) for n in LET_N for a in cop(n) if a >= 2]
    elif tok and tok.isdigit():
        cases = [(a, int(tok)) for a in cop(int(tok)) if a >= 2][:80]
    else:
        return None
    parts = re.split(r'(!~|~|=)', x)
    if len(parts) < 3 or not cases:
        return None
    for a, m in cases:
        env = {'a': a, 'p': m, 'n': m, 'F_N': phi(m), 'F_P': phi(m), 'I_A': inv(a, m)}
        try:
            vals = [eval(s_, {'__builtins__': {}}, env) for s_ in parts[0::2]]
        except Exception:
            return None
        for i, rel in enumerate(parts[1::2]):
            L, R = vals[i], vals[i + 1]
            ok_ = (L == R) if rel == '=' else ((L - R) % m == 0) if rel == '~' else ((L - R) % m != 0)
            if not ok_:
                return False
    return True
# form: (it is a statement of the sheet, modulus to use when the form names none, how many times it is printed)
LET = {
 'a \\cdot a^{-1} \\equiv 1 \\pmod n': (True, None, 1),
 'a^p \\equiv a \\pmod p': (True, None, 6),
 'a^p \\equiv a': (True, None, 5),
 '\\boxed{a^p \\equiv a \\pmod p}': (True, None, 1),
 'a^{p - 1} \\equiv 1 \\pmod p': (True, None, 7),
 'a^{p - 1} \\equiv 1': (True, None, 4),
 '\\boxed{a^{p - 1} \\equiv 1 \\pmod p}': (True, None, 1),
 'a^{-1} \\equiv a^{p - 2}': (True, None, 2),
 'a^{-1} \\equiv a^{p - 2} \\pmod p': (True, None, 1),
 '\\boxed{a^{-1} \\equiv a^{p - 2} \\pmod p}': (True, None, 1),
 'a \\cdot a^{p - 2} \\equiv 1': (True, None, 1),
 'a \\cdot a^{p - 2} \\equiv 1 \\pmod p': (True, None, 1),
 'a \\cdot a^{p - 2} = a^{p - 1} \\equiv 1 \\pmod p': (True, None, 1),
 'a \\cdot a^{p - 2} = a^{p - 1} \\equiv 1': (True, None, 1),
 'a^p = a \\cdot a^{p - 1} \\equiv a \\cdot 1 = a \\pmod p': (True, None, 1),
 'a^{\\varphi(p)} \\equiv 1': (True, None, 1),
 'a^{\\varphi(n)} \\equiv 1 \\pmod n': (True, None, 7),
 '\\boxed{a^{\\varphi(n)} \\equiv 1 \\pmod n}': (True, None, 1),
 'a \\cdot a^{\\varphi(n) - 1} = a^{\\varphi(n)} \\equiv 1': (True, None, 2),
 'a^{-1} \\equiv a^{\\varphi(n) - 1} \\pmod n': (True, None, 2),
 'a^5 = a^4 \\cdot a \\equiv a': (True, 10, 1),                  # the table of powers of the units modulo 10
 'a^6 \\equiv a^2': (True, 10, 1),
 'a^5 \\equiv a \\pmod{10}': (True, None, 1),
 'a^2 \\equiv 1 \\pmod 3': (True, None, 1),                       # the three prime factors of 561
 'a^{10} \\equiv 1 \\pmod{11}': (True, None, 1),
 'a^{16} \\equiv 1 \\pmod{17}': (True, None, 1),
 'a^{560} \\equiv 1': (True, 561, 1),
 'a^{560} \\equiv 1 \\pmod{561}': (True, None, 1),
 'a^{13} \\equiv a \\pmod{13}': (True, None, 1),                  # a drill statement keyed true
 'a^{20} \\equiv a^2': (True, 'ord6', 1),                         # Quiz B: for a unit of order 6
 # conditions, cases and wrong options: each has to fail for some unit
 'a^{n - 1} \\equiv 1 \\pmod n': (False, None, 2),                # the Fermat test's condition, and a wrong option
 'a^{n - 1} \\equiv 1': (False, None, 1),
 'a^{n - 1} \\not\\equiv 1 \\pmod n': (False, None, 1),
 'a^{n - 1} \\not\\equiv 1': (False, None, 1),
 'a \\equiv 0 \\pmod p': (False, None, 1),                        # the case p | a in the proof of Theorem 3
 'a^p \\equiv 0^p = 0': (False, None, 1),
 'a^{p} \\equiv 1 \\pmod p': (False, None, 1),                    # wrong options of Quiz A and their explanations
 'a^p \\equiv 1 \\pmod p': (False, None, 1),
 'a^p \\equiv 1': (False, None, 1),
 'a^{p - 1} \\equiv a \\pmod p': (False, None, 1),
 'a^8 \\equiv 1 \\pmod 9': (False, None, 1),                      # a drill statement keyed false
}
let_seen = {}
for src_ in (body_top, tabs_a, tabs_b, practice, fc, cdata):
    for x_ in let_forms(src_):
        if 'a' in x_ and '\\equiv' in x_ and LET_ALLOWED.match(x_):
            let_seen[x_] = let_seen.get(x_, 0) + 1
for x_, k_ in sorted(let_seen.items()):
    A(x_ in LET, 'a congruence written with letters is not in the table of section 7c, so nothing tests it: $%s$' % x_)
    if x_ in LET:
        want_, hint_, times_ = LET[x_]
        got_ = let_holds(x_, hint_)
        A(got_ is not None, 'section 7c cannot read $%s$' % x_)
        A(got_ == want_, ('$%s$ fails for some unit, and the sheet states it' if want_ else '$%s$ holds for every unit tried, and the sheet shows it as a condition or a wrong option') % x_)
        A(k_ == times_, '$%s$ is printed %d time(s); the table of section 7c expects %d' % (x_, k_, times_))
for x_ in LET:
    A(x_ in let_seen, 'the table of section 7c lists $%s$, which the sheet no longer prints' % x_)
# the table's own test fails on wrong forms of the four theorems
A(let_holds('a^{p} \\equiv 1 \\pmod p') is False and let_holds('a^{-1} \\equiv a^{p - 1} \\pmod p') is False and let_holds('a^{\\varphi(n) - 1} \\equiv 1 \\pmod n') is False
  and let_holds('a^{-1} \\equiv a^{\\varphi(n) + 1} \\pmod n') is False and let_holds('a^{n - 1} \\equiv 1 \\pmod n') is False and let_holds('a^{p - 1} \\equiv 1 \\pmod p') is True,
  'the substitution test of section 7c tells the theorems from their wrong forms')
A([d['ans'] for d in C.DRILL if d['type'] == 'tf' and 'a^{13} \\equiv a \\pmod{13}' in d['q']] == [True] and [d['ans'] for d in C.DRILL if d['type'] == 'tf' and 'a^8 \\equiv 1 \\pmod 9' in d['q']] == [False],
  'the two drill statements written with letters are keyed as the substitution test finds them')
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
CD = cdata
def _wo(n, d):
    return [a for a in cop(n) if order(a, n) == d]
_ORDS = lambda n: sorted(set(order(a, n) for a in cop(n)))
# ── tab 1 and tab 2 ──
tie('tabs_a.html [Common mistakes and what to check Using $n - 1$', [99, 50], tabs_a, '$\\varphi(100) = %d$, not $99$ and not $50$' % phi(100), phi(100) == 40 and 100 - 1 == 99 and 100 // 2 == 50)
tie('tabs_a.html [Multiply every unit modulo $n$ by $a$', [60], tabs_a, 'The page takes $n$ from $2$ to $60$ and $a$ from $1$ to $n - 1$.',
    "mu.n = clampInt(byId('mu-n').value, 2, 60, 7); mu.a = clampInt(byId('mu-a').value, 1, Math.max(1, mu.n - 1), 1)" in appjs and 'id="mu-n" min="2" max="60"' in tabs_a and 'id="mu-a" min="1" max="59"' in tabs_a)
tie('tabs_a.html [The powers of $a$ modulo $n$', [100, 6], tabs_a, 'The page takes $n$ from $2$ to $100$ and $a$ from $1$ to $n - 1$. It shows the exponents up to $\\varphi(n)$, and twice as far when $\\varphi(n)$ is at most $6$.',
    "pw.n = clampInt(byId('pw-n').value, 2, 100, 10); pw.a = clampInt(byId('pw-a').value, 1, Math.max(1, pw.n - 1), 1)" in appjs and 'function pwCount(n){ var f = phi(n); return f <= 6 ? 2 * f : f; }' in appjs
    and 'id="pw-n" min="2" max="100"' in tabs_a and 'id="pw-a" min="1" max="99"' in tabs_a)
# ── tab 3 ──
tie('tabs_b.html [The order of every unit modulo $n$', [60], tabs_b, 'A highlighted row has order $\\varphi(n)$. The page takes $n$ from $2$ to $60$.', "od.n = clampInt(byId('od-n').value, 2, 60, 7)" in appjs and 'id="od-n" min="2" max="60"' in tabs_b)
tie('tabs_b.html [The order divides $\\varphi(n)$ Theorem 7', [13, 10, 12], tabs_b, 'Modulo $13$ every order is one of the divisors of $12$: $%s$. Modulo $10$ every order is $1$, $2$ or $4$.' % J(divs(12)),
    _ORDS(13) == divs(12) and phi(13) == 12 and _ORDS(10) == [1, 2, 4])
tie('tabs_b.html [Worked example: the order of $5$ modulo $13$', [5, 7, 8, 9, 10, 11, 12], tabs_b, '$\\operatorname{ord}_{13}(5) = %d$. The exponents $5$, $7$, $8$, $9$, $10$ and $11$ never had to be tested, because they do not divide $12$.' % order(5, 13),
    [k for k in range(order(5, 13) + 1, 12) if 12 % k] == [5, 7, 8, 9, 10, 11] and phi(13) == 12)
tie('tabs_b.html [Units of the largest possible order', [10, 8, 12, 15], tabs_b, 'Composite moduli may or may not have one: $10$ does, and $8$, $12$ and $15$ do not.',
    proots(10) != [] and proots(8) == proots(12) == proots(15) == [] and not any(is_prime(n) for n in (10, 8, 12, 15)))
_c13 = [(d, _wo(13, d)) for d in divs(12)]
_s13 = ['order $%d$ has $%d$%s%s' % (d, len(W), ' unit' if d == 1 else '', ', namely $%s$' % J(W) if len(W) > 1 else '') for d, W in _c13]
tie('tabs_b.html [&#9654; How many units have each order?', [3, 9, 5, 8, 4, 10, 2, 6, 7, 11, 12, 13], tabs_b, 'Modulo $13$: ' + ', '.join(_s13[:-1]) + ', and ' + _s13[-1] + '.',
    all(len(W) == phi(d) for d, W in _c13) and sum(len(W) for d, W in _c13) == 12 and _c13[0][1] == [1] and _c13[1][1] == [12])
tie('tabs_b.html [&#9654; Where orders show up', [5, 10], tabs_b, '$p$: a prime other than $2$ and $5$, so that $10$ is a unit modulo $p$.', pfs(10) == [2, 5] and all(g(10, p) == 1 for p in PRIMES[:60] if p not in (2, 5)))
tie('tabs_b.html [Common mistakes and what to check Giving', [13, 12, 5, 7], tabs_b, 'Modulo $13$ an order is a divisor of $12$. Testing $5^5$ or $5^7$ is wasted work.', phi(13) == 12 and 12 % 5 != 0 and 12 % 7 != 0)
# ── tab 4 ──
tie('tabs_b.html [Square and multiply, step by step', [1000000, 9999], tabs_b, 'The page takes $e$ up to $1{,}000{,}000$ and $n$ up to $9999$.',
    "sm.e = clampInt(byId('sm-e').value, 1, 1000000, 13); sm.n = clampInt(byId('sm-n').value, 2, 9999, 100)" in appjs and 'id="sm-e" min="1" max="1000000"' in tabs_b and 'id="sm-n" min="2" max="9999"' in tabs_b)
tie('tabs_b.html [Step 1: write the exponent in binary', [300, 1000, 10], tabs_b, 'So $b$ grows slowly: $1000$ has only $%d$ binary digits, and a number with $300$ decimal digits has about $1000$.' % len(binstr(1000)),
    990 <= len(binstr(10 ** 299)) <= len(binstr(10 ** 300 - 1)) <= 1000)
tie('tabs_b.html [Proof of Theorem 9', [2048, 4096], tabs_b, 'For an exponent with $2048$ binary digits, a common size for an RSA modulus today, the direct way is out of reach, and square and multiply needs fewer than $4096$ multiplications.',
    2 * 2048 - 2 < 4096 == 2 * 2048)
tie('tabs_b.html [Run the Fermat test', [3, 9999], tabs_b, 'The page takes $n$ from $3$ to $9999$ and the base $a$ from $2$ to $n - 1$.',
    "ft.n = clampInt(byId('ft-n').value, 3, 9999, 91); ft.a = clampInt(byId('ft-a').value, 2, ft.n - 1, 2)" in appjs and 'id="ft-n" min="3" max="9999"' in tabs_b and 'id="ft-a" min="2" max="9998"' in tabs_b)
tie('tabs_b.html [Use 2: why a toy RSA key undoes itself', [54], tabs_b, '$m$: a message, a number from $1$ to $54$ with $\\gcd(m, 55) = 1$.', 55 - 1 == 54)
tie('tabs_b.html [Common mistakes and what to check Not reducing', [341, 11, 31], tabs_b, '$341$ passes the Fermat test for the base $2$ and is $11 \\cdot 31$.', mpow(2, 340, 341) == 1 and 11 * 31 == 341)
tie('tabs_b.html [Common mistakes and what to check Not reducing', [13, 4, 8], tabs_b, 'In $13 = %s_2$ the digit on the right belongs to the exponent $1$. From right to left the digits $%s$ belong to the exponents $%s$.' % (binstr(13), ', '.join(binstr(13)[::-1]), J([2 ** i_ for i_ in range(len(binstr(13)))])),
    binstr(13)[::-1] == '1011')
# ── tab 5 ──
tie('tabs_b.html [&#9654; Show solution Given $a = 2$ and $n = 10$', [224], tabs_b, 'An exponent that is a multiple of $4$, such as $224$, lands on $2^4 \\equiv %d$, not on $2^0 = 1$.' % mpow(2, 4, 10), 224 % 4 == 0 and mpow(2, 224, 10) == mpow(2, 4, 10) != 1)
tie('tabs_b.html [&#9654; Show solution Given $\\operatorname{ord}_{17}(2) = 8$', [17, 16], tabs_b, 'The exponents are compared modulo the order, $%d$. They are not compared modulo $17$, and $16$ would give only some of the answers.' % order(2, 17),
    phi(17) == 16 and 16 % order(2, 17) == 0 and 16 > order(2, 17))
tie('tabs_b.html [&#9654; Show solution Given $a = 11$, $e = 1000$', [28, 5, 3, 4], tabs_b, 'After the reduction the exponent $28$ has $%d$ binary digits and $%d$ ones, so the work was $%d$ squarings and $%d$ more multiplications' % (len(binstr(28)), binstr(28).count('1'), len(binstr(28)) - 1, binstr(28).count('1') - 1),
    1000 % phi(37) == 28 and sqm_cost(28) == 6)
# ── practice ──
_qp = [int(v) for v in re.search(r'var QP_MODULI = \[([^\]]*)\];', appjs).group(1).split(',')]
tie('practice.html [Quick practice with new numbers', [7, 20], practice, 'Each question gives a power $a^e$ and a modulus $n$ from $%d$ to $%d$, with $a$ a unit modulo $n$.' % (min(_qp), max(_qp)),
    _qp == sorted(_qp) and 'e = randInt(50, 999)' in appjs and all(len(cop(n)) >= 3 for n in _qp))
# ── flashcards ──
fc_tie(22, [10], 'Every such power is even, and a number congruent to $1$ modulo $10$ is odd.', all(v % 2 == 0 for v in plist(2, 10, 40)) and all((10 * k + 1) % 2 == 1 for k in range(40)))
fc_tie(27, [4, 10], '$\\operatorname{ord}_{10}(3)$ ||| <strong>$%d$.</strong> The powers of $3$ modulo $10$ are $%s$.' % (order(3, 10), J(plist(3, 10, order(3, 10)))))
fc_tie(29, [7], 'Modulo $7$: $2^k \\equiv 1$ for $k = %s, \\ldots$' % J([k for k in range(0, 12) if mpow(2, k, 7) == 1]), order(2, 7) == 3)
fc_tie(32, [17], 'Modulo $17$: test $%s$.' % J(divs(phi(17))))
fc_tie(35, [7, 3, 5], 'Modulo $7$: %s.' % AND(proots(7)), len(proots(7)) == 2)
fc_tie(39, [23], '$23$ as a sum of powers of $2$ ||| <strong>$%s$.</strong> In binary: $%s_2$.' % (' + '.join(map(str, bsum(23))), binstr(23)))
fc_tie(40, [1000, 512, 1024], 'How many binary digits does $1000$ have? ||| <strong>$%d$.</strong> $2^9 = %d$ and $2^{10} = %d$, and $1000$ lies between them.' % (len(binstr(1000)), 2 ** 9, 2 ** 10), 2 ** 9 <= 1000 < 2 ** 10)
fc_tie(42, [12, 4, 5, 3], '<strong>$%d$ and $%d$.</strong> $13 = %s_2$ has $b = %d$ and $s = %d$, so $%d + %d = %d$. The direct way takes $e - 1 = %d$.' % (sqm_cost(13), 13 - 1, binstr(13), len(binstr(13)), binstr(13).count('1'), len(binstr(13)) - 1, binstr(13).count('1') - 1, sqm_cost(13), 13 - 1))
fc_tie(47, [4096, 2048, 4094], 'Multiplications for an exponent with $2048$ binary digits ||| <strong>Fewer than $4096$.</strong> At most $2 \\cdot 2048 - 2 = 4094$.', 2 * 2048 - 2 == 4094 < 4096)
fc_tie(48, [10, 6, 999, 14], 'Multiplications for $e = 1000 = %s_2$ ||| <strong>$%d$.</strong> $b = %d$ and $s = %d$, so $%d + %d = %d$. The direct way takes $%d$.' % (binstr(1000), sqm_cost(1000), len(binstr(1000)), binstr(1000).count('1'), len(binstr(1000)) - 1, binstr(1000).count('1') - 1, sqm_cost(1000), 1000 - 1))
fc_tie(52, [341], 'Example: $341$ for the base $2$.', not is_prime(341) and mpow(2, 340, 341) == 1)
# ── quiz explanations and drill solutions ──
tie('qa q8', [3], CD, 'Modulo $7$ with $a = 2$ and $d = 3$: $2^6 = 64 \\equiv 1$, and $6$ is a multiple of $3$.', order(2, 7) == 3 and 6 % 3 == 0)
tie('qa q8', [3, 6], CD, 'these are not all: $k = 3$ works and is not a multiple of $6$', mpow(2, 3, 7) == 1 and 3 % phi(7) != 0)
tie('qa q9', [12], CD, 'which takes $12$ multiplications for $e = 13$', 13 - 1 == 12)
tie('qa q10', [97], CD, 'The prime $97$ passes for the base $2$, and so does the composite number $341 = 11 \\cdot 31$', is_prime(97) and mpow(2, 96, 97) == 1 and mpow(2, 340, 341) == 1)
tie('qb q3', [7, 3], CD, 'The digits $3$ and $7$ are the last digits of $3^1$ and $3^3$. They would need the exponent to leave the remainder $1$ or $3$ on division by $4$, and $1234$ leaves $%d$.' % (1234 % 4),
    3 ** 1 % 10 == 3 and 3 ** 3 % 10 == 7 and order(3, 10) == 4)
tie('qb q6', [4, 3, 20], CD, 'The powers $a^3$ and $a^4$ would need $20$ to leave the remainder $3$ or $4$ on division by $6$.', 20 % 6 == 2)
tie('qb q8', [99], CD, 'The number $99$ is the direct count $e - 1$.', 100 - 1 == 99)
tie('qb q10', [9], CD, 'The number $%d$ is $4^{23} \\bmod 55$' % mpow(4, 23, 55))
tie('drill 15', [5], CD, 'and $5$ does not divide $12$', 12 % 5 != 0)
tie('drill 20', [3], CD, 'and it passes for the base $3$. It fails for the base $2$', mpow(3, 90, 91) == 1 != mpow(2, 90, 91))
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
# The sweep (s7_sweep.py) finds these. Each one is rebuilt here from its numbers and has to be on the page as written,
# with the condition that makes it the right sentence.
def said(src, text, cond=True):
    A(cond and text in src, 'expected text not found (or its condition is false): ' + text)
def said_n(src, text, times, cond=True):
    A(cond and src.count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))
# ── sentences the number sweep turned up: each is rebuilt from computed values ──
# Sheet 1's example, read with the modulus that belongs to the exponent (the scanner takes the nearest modulus, which is 2 here)
said(tabs_a, 'Modulo $3$: $5 \\equiv 2 \\pmod 3$, yet $2^5 = 32 \\equiv %d$ and $2^2 = 4 \\equiv %d$. The exponent must be reduced modulo $\\varphi(3) = %d$, not modulo $3$: $5 \\equiv %d \\pmod 2$, and $2^5 \\equiv 2^%d = %d$.'
     % (mpow(2, 5, 3), mpow(2, 2, 3), phi(3), 5 % phi(3), 5 % phi(3), 2 ** (5 % phi(3))), mpow(2, 5, 3) == mpow(2, 5 % phi(3), 3) == 2 and mpow(2, 5 % 3, 3) != mpow(2, 5, 3) and 5 % 3 == 2)
# Theorem 9: the count for e = 13 and the bound, which is reached when every binary digit is 1
_b13, _o13 = len(binstr(13)), binstr(13).count('1')
said(tabs_b, 'For $e = 13 = %s_2$: $b = %d$ and $s = %d$, so $%d + %d = %d$ multiplications. The direct way, multiplying by $a$ again and again, takes $e - 1 = %d$.'
     % (binstr(13), _b13, _o13, _b13 - 1, _o13 - 1, sqm_cost(13), 13 - 1), sqm_cost(13) == 5 and (_b13, _o13) == (4, 3))
said(tabs_b, '$$\\boxed{(b - 1) + (s - 1) \\le 2b - 2}$$',
     all(sqm_cost(e) <= 2 * len(binstr(e)) - 2 for e in range(1, 5000)) and all(sqm_cost(2 ** b_ - 1) == 2 * b_ - 2 for b_ in range(1, 13)))
# Example 7: the exponents are compared modulo the order of 2 modulo 17
_k1 = [k for k in range(64) if mpow(2, k, 17) == 1]
_k8 = [k for k in range(64) if mpow(2, k, 17) == 8]
said(tabs_b, '(a) By Theorem 6, $2^k \\equiv 1$ exactly when $%d \\mid k$. So $k = %s, \\dots$' % (order(2, 17), J(_k1[:4])), _k1 == list(range(0, 64, order(2, 17))))
said(tabs_b, '(b) $8 = 2^3$. By Theorem 8, $2^k \\equiv 2^3$ exactly when $k \\equiv 3 \\pmod %d$. So $k = %s, \\dots$' % (order(2, 17), J(_k8[:4])), _k8 == [k for k in range(64) if k % order(2, 17) == 3] and 2 ** 3 == 8)
said(tabs_b, '(a) $k \\equiv 0 \\pmod %d$. (b) $k \\equiv 3 \\pmod %d$. (c) No exponent works. The exponents are compared modulo the order, $%d$. They are not compared modulo $17$, and $16$ would give only some of the answers.'
     % (order(2, 17), order(2, 17), order(2, 17)), order(2, 17) == 8 and 3 not in plist(2, 17, 16) and [k for k in _k8 if k % 16 == 3] != _k8 and phi(17) == 16)
# Example 10: the round trip of the message 3 through the toy key
said(tabs_b, '$3 \\to %d \\to %d$: the message is back.' % (mpow(3, 7, 55), mpow(mpow(3, 7, 55), 23, 55)), mpow(mpow(3, 7, 55), 23, 55) == 3 and (7 * 23) % phi(55) == 1)
# Quiz B 6: "would need 6 | 20" is a condition that fails
said(cdata, 'The power $a^0 = 1$ would need $6 \\mid 20$.', 20 % 6 != 0)
# two flashcards whose answers the scanner reads as bare numbers
_fi = lambda front: [i + 1 for i, c in enumerate(fcards) if c.split(' ||| ')[1] == front]
A(len(_fi('$\\operatorname{ord}_{10}(9)$')) == 1 and len(_fi('The last digit of $2^{222}$')) == 1, 'the flashcards on the order of 9 modulo 10 and on the last digit of 2^222 are there once each')
if _fi('$\\operatorname{ord}_{10}(9)$'): fc_tie(_fi('$\\operatorname{ord}_{10}(9)$')[0], [], '$\\operatorname{ord}_{10}(9)$ ||| <strong>$%d$.</strong> $9^2 = 81 \\equiv 1$. The order is smaller than $\\varphi(10) = %d$.' % (order(9, 10), phi(10)), order(9, 10) < phi(10))
if _fi('The last digit of $2^{222}$'): fc_tie(_fi('The last digit of $2^{222}$')[0], [], '<strong>$%d$.</strong> $2$ is not a unit modulo $10$. Its powers leave $%s$ and then repeat, and $222 = 55 \\cdot 4 + 2$.' % (mpow(2, 222, 10), J(plist(2, 10, 4))),
       plist(2, 10, 8) == plist(2, 10, 4) * 2 and g(2, 10) > 1 and 222 % 4 == 2 and mpow(2, 222, 10) == plist(2, 10, 4)[1])
#SAID#
# ── sentences the number sweep turned up (second batch): each has to be printed as written, next to a computed condition ──
_W = {}
def sw(src, text, cond=True, times=1):
    """said() on text with its white space normalised; the sentence has to be printed exactly `times` times."""
    if id(src) not in _W:
        _W[id(src)] = ' '.join(src.split())
    A(cond and _W[id(src)].count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))
CD = rd('content_data.py')
_R = range
_P = PRIMES[:12]
_P3 = PRIMES[1:12]
_N = range(2, 26)
def _sqm(a, e, n):
    """Square and multiply as the sheet describes it: (a^e modulo n, number of squarings, number of further multiplications)."""
    b = binstr(e)
    chain = [a % n]
    for _ in range(len(b) - 1):
        chain.append(chain[-1] * chain[-1] % n)
    picks = [chain[i] for i, ch in enumerate(reversed(b)) if ch == '1']
    v = picks[0]
    for x in picks[1:]:
        v = v * x % n
    return v, len(b) - 1, len(picks) - 1
_UP = all(_U(p) == list(_R(1, p)) for p in _P)
_UR = all(1 <= u <= n - 1 for n in _N for u in _U(n))
_UNITG = all((inv(a, n) is not None) == (g(a, n) == 1) for n in _N for a in _R(n))
_PND = all((a % p != 0) == (g(a, p) == 1) for p in _P for a in _R(0, 3 * p))
_INVAU = all((a * u * inv(a, n) * inv(u, n)) % n == 1 for n in _N for a in _U(n) for u in _U(n))
_AU = all(1 <= (a * u) % n <= n - 1 and g((a * u) % n, n) == 1 for n in _N for a in _U(n) for u in _U(n))
_DIFF = all(len({(a * u) % n for u in _U(n)}) == phi(n) for n in _N for a in _U(n))
_T1P = all(sorted((a * u) % p for u in _R(1, p)) == list(_R(1, p)) for p in _P for a in _R(1, p))
_PUNIT = all(math.prod(_U(p)) == math.factorial(p - 1) and g(math.factorial(p - 1), p) == 1 for p in _P)
_FLTP = all(math.prod(a * u for u in _R(1, p)) == a ** (p - 1) * math.factorial(p - 1) and (math.prod(a * u for u in _R(1, p)) - math.factorial(p - 1)) % p == 0 for p in _P[:8] for a in _R(1, p))
_FLTa = all(mpow(a, p, p) == a % p for p in _P for a in _R(0, 2 * p))
_INVp = all((a * mpow(a, p - 2, p)) % p == 1 and inv(a, p) == mpow(a, p - 2, p) for p in _P3 for a in _R(1, p))
_RED = all(mpow(a, e, p) == mpow(a, e % (p - 1), p) for p in _P[:8] for a in _R(1, p) for e in _R(0, 3 * p))
_EULP = all((math.prod(a * u for u in _U(n)) - math.prod(_U(n))) % n == 0 and math.prod(a * u for u in _U(n)) == a ** phi(n) * math.prod(_U(n)) for n in _N for a in _U(n))
_T5g = all(mpow(a, e, n) == mpow(a, f, n) for n in (7, 9, 10, 15) for a in _U(n) for e in _R(0, 26) for f in _R(0, 26) if (e - f) % phi(n) == 0)
_NOTU = all(1 not in plist(a, n, 2 * n) for n in _R(2, 41) for a in _R(0, n) if g(a, n) > 1)
_ORDDEF = all(order(a, n) == plist(a, n, phi(n)).index(1) + 1 for n in _R(2, 41) for a in _U(n))
_ORDDIV = all(order(a, n) == next(d for d in divs(phi(n)) if mpow(a, d, n) == 1) for n in _R(2, 61) for a in _U(n))
_T7 = all(phi(n) % order(a, n) == 0 for n in _R(2, 80) for a in _U(n))
_T7P = all((p - 1) % order(a, p) == 0 for p in _P for a in _R(1, p))
_T8 = all((x == y) == ((i - j) % order(a, n) == 0) for n in _R(2, 22) for a in _U(n) for L in [[1 % n] + plist(a, n, 2 * n)] for i, x in enumerate(L) for j, y in enumerate(L[:i + 1]))
_T8b = all(len(set(plist(a, n, order(a, n)))) == order(a, n) and plist(a, n, 2 * order(a, n))[order(a, n):] == plist(a, n, order(a, n)) for n in _R(2, 41) for a in _U(n))
_T9 = all(_sqm(a, e, n) == (mpow(a, e, n), len(binstr(e)) - 1, binstr(e).count('1') - 1) and sqm_cost(e) == sum(_sqm(a, e, n)[1:]) <= 2 * len(binstr(e)) - 2 < 2 * len(binstr(e))
          for n in (13, 100) for a in (2, 3, 7) for e in _R(1, 300))
_BIN = all(2 ** (len(binstr(e)) - 1) <= e <= 2 ** len(binstr(e)) - 1 and sum(bsum(e)) == e and int(binstr(e), 2) == e and len(set(bsum(e))) == len(bsum(e)) for e in _R(1, 2000))
_SQ = all(mpow(a, 2 ** (i + 1), n) == mpow(a, 2 ** i, n) ** 2 % n for n in (7, 10, 100) for a in _R(2, 7) for i in _R(6))
_SM = all(math.prod(mpow(a, t, n) for t in bsum(e)) % n == mpow(a, e, n) for n in (13, 100) for a in (2, 3, 7) for e in _R(1, 120))
_FT = all(not is_prime(n) for n in _R(3, 300) for a in _R(2, n) if pow(a, n - 1, n) != 1) and all(pow(a, p - 1, p) == 1 for p in PRIMES[1:60] for a in _R(2, p))
_ED = all(mpow(m, e * inv(e, phi(n)), n) == m for n in (10, 15, 21, 55) for e in cop(phi(n)) for m in _U(n))
_PHID = all(sum(1 for a in _R(1, p) if order(a, p) == d) == phi(d) for p in _P for d in divs(p - 1))
_DEC = all(decimals(p, 2 * order(10, p))[:order(10, p)] == decimals(p, 2 * order(10, p))[order(10, p):] and all(decimals(p, 2 * k)[:k] != decimals(p, 2 * k)[k:] for k in _R(1, order(10, p))) for p in (7, 11, 13, 17, 37))
_M7 = [(3 * u) % 7 for u in _U(7)] == [3, 6, 2, 5, 1, 4] and _U(7) == [1, 2, 3, 4, 5, 6]
_O27 = plist(2, 7, 3) == [2, 4, 1] and order(2, 7) == 3
_EX37 = math.factorial(6) == 720 and math.prod(3 * u for u in _R(1, 7)) == 3 ** 6 * 720 and (3 ** 6 * 720 - 720) % 7 == 0 and g(720, 7) == 1 and 3 ** 6 % 7 == 1
_EX213 = mpow(2, 100, 13) == 3 and 100 == 8 * 12 + 4 and 2 ** 4 == 16 and 16 % 13 == 3 and is_prime(13) and 13 - 1 == 12 and 2 % 13 != 0 and mpow(2, 12, 13) == 1
_EX37b = mpow(3, 100, 7) == 4 and 100 == 16 * 6 + 4 and 3 ** 4 == 81 and 81 % 7 == 4 and is_prime(7) and 3 % 7 != 0 and mpow(3, 6, 7) == 1
_EX310 = math.prod(_U(10)) == 189 and math.prod(3 * u for u in _U(10)) == 3 ** 4 * 189 and (3 ** 4 * 189 - 189) % 10 == 0 and g(189, 10) == 1 and 3 ** 4 == 81
_EX7222 = mpow(7, 222, 10) == 9 and 222 == 55 * 4 + 2 and 7 ** 2 == 49 and g(7, 10) == 1 and phi(10) == 4
_EX1150 = mpow(11, 50, 18) == 13 and phi(18) == 6 and 50 % 6 == 2 and g(11, 18) == 1
_EX513 = order(5, 13) == 4 and phi(13) == 12 and divs(12) == [1, 2, 3, 4, 6, 12] and plist(5, 13, 4) == [5, 12, 8, 1] and is_prime(13)
_EX3_2026 = (order(3, 100) == 20 and g(3, 100) == 1 and phi(100) == 40 and mpow(3, 2026, 100) == 29 and 2026 % 20 == 6 and 3 ** 6 == 729 and all(mpow(3, k, 100) != 1 for k in (1, 2, 4, 5, 8, 10))
             and divs(40) == [1, 2, 4, 5, 8, 10, 20, 40] and 2026 == 50 * 40 + 26 and mpow(3, 26, 100) == 29)
_EX313 = mpow(3, 13, 100) == 23 and bsum(13) == [8, 4, 1] and binstr(13) == '1101' and [mpow(3, 2 ** i, 100) for i in _R(4)] == [3, 9, 81, 61] and (61 * 81 * 3) % 100 == 23 and sqm_cost(13) == 5 and 13 - 1 == 12
_EX71000 = mpow(7, 1000, 13) == 9 == mpow(7, 4, 13) and 1000 == 83 * 12 + 4 and is_prime(13) and 7 % 13 != 0 and phi(13) == 12
_EX91 = mpow(2, 90, 91) == 64 and 91 == 7 * 13 and not is_prime(91)
_EX341 = 2 ** 10 == 1024 == 3 * 341 + 1 and 340 % 10 == 0 and mpow(2, 340, 341) == 1 and 341 == 11 * 31 and mpow(3, 340, 341) != 1
_EX561 = 561 == 3 * 11 * 17 and all(560 % (p - 1) == 0 for p in (3, 11, 17)) and all(pow(a, 560, 561) == 1 for a in _R(1, 561) if g(a, 561) == 1) and not is_prime(561)
_EXRSA2 = g(2, 55) == 1 and mpow(2, 7, 55) == 18 and mpow(18, 23, 55) == 2 and bsum(23) == [16, 4, 2, 1] and binstr(23) == '10111'
_EX245 = bsum(45) == [32, 8, 4, 1] and binstr(45) == '101101' and mpow(2, 45, 77) == math.prod(mpow(2, t, 77) for t in bsum(45)) % 77
_EX2_2026 = is_prime(19) and 2 % 19 != 0 and 2026 == 112 * 18 + 10 and mpow(2, 2026, 19) == mpow(2, 10, 19) == 1024 % 19
_EX15 = (phi(15) == 8 and mpow(7, 8, 15) == 1 == mpow(2, 8, 15) and g(7, 15) == 1 == g(2, 15) and g(3, 15) == 3 and mpow(3, 8, 15) == 6 and 7 ** 2 == 49 == 3 * 15 + 4 and mpow(7, 4, 15) == 1
         and 1 not in plist(3, 15, 60) and all((1 + 15 * t) % 3 != 0 for t in _R(50)))
_EX7_2026 = g(7, 100) == 1 and order(7, 100) == 4 and 40 % 4 == 0 and phi(100) == 40 and 2026 % 4 == 2 and mpow(7, 2026, 100) == 49
_EX2222 = (g(2, 10) == 2 and plist(2, 10, 8) == [2, 4, 8, 6, 2, 4, 8, 6] and plist(2, 10, 304)[4:] == plist(2, 10, 300) and mpow(2, 4, 10) != mpow(2, 0, 10) and 222 == 55 * 4 + 2 and mpow(2, 222, 10) == 4
           and 2 ** 5 == 32 and all(v % 2 == 0 for v in plist(2, 10, 100)))
_EX17 = (order(2, 17) == 8 and order(3, 17) == 16 and phi(17) == 16 and divs(16) == [1, 2, 4, 8, 16] and all(mpow(2, k, 17) != 1 for k in (1, 2, 4)) and all(mpow(3, k, 17) != 1 for k in (1, 2, 4, 8))
         and mpow(3, 8, 17) == 16 and 16 ** 2 == 256 and 256 % 17 == 1 and 3 in proots(17) and 2 not in proots(17) and sorted(plist(3, 17, 16)) == list(_R(1, 17)))
_EX17K = order(2, 17) == 8 and plist(2, 17, 8) == [2, 4, 8, 16, 15, 13, 9, 1] and 3 not in plist(2, 17, 8) and 8 in plist(2, 17, 8) and '<h3>Example 6: an order by testing divisors</h3>' in tabs_b
_EX11 = is_prime(37) and 11 % 37 != 0 and mpow(11, 1000, 37) == mpow(11, 1000 % 36, 37) and phi(37) == 36
_EX221 = mpow(2, 220, 221) == 16 != 1 and not is_prime(221) and 221 == 13 * 17
_EXRSA3 = (phi(55) == 40 and 55 == 5 * 11 and (7 * 23) % 40 == 1 and mpow(3, 7, 55) == 42 and mpow(42, 23, 55) == 3 and binstr(23) == '10111' and bsum(23) == [16, 4, 2, 1] and g(3, 55) == 1
           and 7 * 23 == 161 == 4 * 40 + 1)
sw(body_top, 'This sheet shows what the count does: raise any unit to the power $\\varphi(n)$ and the result is $1$ modulo $n$.', _EUL)
sw(body_top, 'The second half asks for the smallest exponent that gives $1$, called the order of a unit, and shows how to compute a large power with a short chain of squarings.', _ORDDEF)
sw(body_top, 'An integer with $n \\ge 2$.</td>', _EUL and phi(2) == 1)
sw(body_top, '$\\varphi(10) = 4$, and $\\varphi(p) = p - 1$ for a prime $p$.</td>', phi(10) == 4 and all(phi(p) == p - 1 for p in _P))
sw(body_top, 'An integer greater than $1$ whose only positive divisors are $1$ and itself (Sheet 4).</td>', all(is_prime(n) == (n > 1 and divs(n) == [1, n]) for n in _R(1, 200)))
sw(body_top, 'For a prime $p$ this is the same as $\\gcd(a, p) = 1$.</td>', _PND)
sw(body_top, 'The product of $k$ factors $a$, for an integer $k \\ge 1$, and $a^0 = 1$.', all(a ** 0 == 1 and a ** 3 == a * a * a for a in _R(0, 20)))
sw(body_top, '$a^{-1}$</td>', all((a * inv(a, n)) % n == 1 for n in _N for a in _U(n)))
sw(body_top, 'For a unit $a$: the smallest integer $k \\ge 1$ with $a^k \\equiv 1 \\pmod n$.', _ORDDEF)
sw(body_top, 'Example: modulo $7$ the powers of $2$ are $2, 4, 1$, so $\\operatorname{ord}_7(2) = 3$.</td>', _O27)
sw(body_top, '$e$ written as a sum of different powers of $2$.', _BIN)
sw(body_top, '$13 = 8 + 4 + 1$, written $1101_2$ in binary digits.</td>', bsum(13) == [8, 4, 1] and binstr(13) == '1101')
sw(body_top, '$a^k \\equiv 1$ exactly when the order of $a$ divides $k$, the order divides $\\varphi(n)$, and the powers of $a$ repeat with period equal to the order.', _T6 and _T7 and _T8 and _T8b)
sw(body_top, 'Square and multiply: a power $a^e$ modulo $n$ from fewer than $2b$ multiplications, where $b$ is the number of binary digits of $e$.', _T9)
sw(body_top, '<span class="cs-k">Math</span>Let $\\gcd(a, n) = 1$.', _T1ok)
sw(body_top, 'Modulo $7$ with $a = 3$: the units $1, 2, 3, 4, 5, 6$ become $3, 6, 2, 5, 1, 4$.</p>', _M7)
sw(body_top, '$2^6 = 64 = 9 \\cdot 7 + 1$ and $3^6 = 729 = 104 \\cdot 7 + 1$, so both are congruent to $1$ modulo $7$.</p>', 2 ** 6 == 64 == 9 * 7 + 1 and 3 ** 6 == 729 == 104 * 7 + 1)
sw(body_top, '<span class="cs-k">Plain English</span>Modulo a prime $p$, every power $a^{p - 1}$ of a number that is not a multiple of $p$ lands on $1$.</p>', _FLT)
sw(body_top, 'If $p \\nmid a$, then $a \\cdot a^{p - 2} \\equiv 1$, so $a^{p - 2}$ is the inverse of $a$.', _INVp)
sw(body_top, '<span class="cs-k">Math</span>If $\\gcd(a, n) = 1$, then $a^{\\varphi(n)} \\equiv 1 \\pmod n$.', _EUL)
sw(body_top, '$3^4 = 81$, $7^4 = 2401$ and $9^4 = 6561$ all end in the digit $1$.</p>', 3 ** 4 == 81 and 7 ** 4 == 2401 and 9 ** 4 == 6561 and all(u ** 4 % 10 == 1 for u in (3, 7, 9)))
sw(body_top, "For a prime, $\\varphi(p) = p - 1$ and this is Fermat's little theorem.</p>", all(phi(p) == p - 1 for p in _P) and _FLT)
sw(body_top, '<span class="cs-k">Math</span>If $\\gcd(a, n) = 1$ and $e \\equiv f \\pmod{\\varphi(n)}$ with $e, f \\ge 0$, then $a^e \\equiv a^f \\pmod n$.', _T5g)
sw(body_top, '<span class="cs-k">Math</span>If $\\gcd(a, n) &gt; 1$, no power $a^k$ with $k \\ge 1$ is congruent to $1$ modulo $n$.', _NOTU)
sw(body_top, '<span class="cs-k">Plain English</span>Check $\\gcd(a, n) = 1$ before you use Euler\'s theorem or reduce an exponent.</p>', _NOTU and _EUL)
sw(body_top, '<h4>The order: the first power that is $1$</h4>', _ORDDEF)
sw(body_top, '<span class="cs-k">Math</span>$\\operatorname{ord}_n(a)$ is the smallest $k \\ge 1$ with $a^k \\equiv 1 \\pmod n$.', _ORDDEF)
sw(body_top, 'Modulo $7$: the powers of $2$ are $2, 4, 1$, so $\\operatorname{ord}_7(2) = 3$.', _O27)
sw(body_top, 'The powers of $3$ are $3, 2, 6, 4, 5, 1$, so $\\operatorname{ord}_7(3) = 6$.</p>', plist(3, 7, 6) == [3, 2, 6, 4, 5, 1] and order(3, 7) == 6)
sw(body_top, '<h4>The order divides every exponent that gives $1$</h4>', _T6)
sw(body_top, '<span class="cs-k">Math</span>$a^k \\equiv 1 \\pmod n$ exactly when $\\operatorname{ord}_n(a) \\mid k$.', _T6)
sw(body_top, 'Modulo $7$ the orders of $1, 2, 3, 4, 5, 6$ are $1, 3, 6, 3, 6, 2$, and each divides $6$.</p>', [order(a, 7) for a in _R(1, 7)] == [1, 3, 6, 3, 6, 2] and all(6 % order(a, 7) == 0 for a in _R(1, 7)) and phi(7) == 6)
sw(body_top, 'Modulo a prime $p$, test the divisors of $p - 1$.</p>', _T7P)
sw(body_top, 'Then $a^i \\equiv a^j \\pmod n$ exactly when $i \\equiv j \\pmod d$, and $a^1, a^2, \\ldots, a^d$ are $d$ different classes.', _T8 and _T8b)
sw(body_top, '$\\operatorname{ord}_{100}(3) = 20$, so $3^{2026} \\equiv 3^6 = 729 \\equiv 29 \\pmod{100}$.</p>', order(3, 100) == 20 and 2026 % 20 == 6 and mpow(3, 2026, 100) == 29 == 3 ** 6 % 100 and 3 ** 6 == 729)
sw(body_top, 'For $3^{13}$ modulo $100$: $13 = 8 + 4 + 1$, the squares are $3^2 = 9$, $3^4 = 81$, $3^8 \\equiv 61$, and $3^{13} = 3^8 \\cdot 3^4 \\cdot 3^1 \\equiv 61 \\cdot 81 \\cdot 3 \\equiv 23$.', _EX313)
sw(body_top, 'For an exponent with $b$ binary digits the method takes fewer than $2b$ multiplications.</p>', _T9)
sw(body_top, '<span class="cs-k">Math</span>If $\\gcd(a, n) = 1$ and $a^{n - 1} \\not\\equiv 1 \\pmod n$, then $n$ is composite.', _FT)
sw(body_top, '$2^{90} \\equiv 64 \\pmod{91}$, so $91$ is composite.', _EX91)
sw(body_top, '<span class="cs-k">Math</span>If $ed \\equiv 1 \\pmod{\\varphi(n)}$ and $\\gcd(m, n) = 1$, then $(m^e)^d = m^{ed} \\equiv m^1 \\pmod n$.', _ED)
sw(body_top, '<span class="cs-k">Plain English</span>Raising to the power $e$ and then to the power $d$ multiplies the exponents, and the product $ed$ reduces to $1$ modulo $\\varphi(n)$.</p>', _ED)
sw(body_top, "Fermat's exponent is $p - 1$, not $p$:", _FLT and _FLTa)
sw(body_top, "Euler's exponent is $\\varphi(n)$, not $n - 1$: modulo $10$, $3^4 \\equiv 1$, while $3^9 = 19{,}683 \\equiv 3$.</li>", mpow(3, 4, 10) == 1 and 3 ** 9 == 19683 and 19683 % 10 == 3 and phi(10) == 4 and 10 - 1 == 9)
sw(body_top, 'Both theorems need $\\gcd(a, n) = 1$.', _NOTU)
sw(body_top, 'No power of $2$ is congruent to $1$ modulo $10$.</li>', 1 not in plist(2, 10, 200) and g(2, 10) > 1)
sw(body_top, 'The order is the smallest exponent that gives $1$.', _ORDDEF)
sw(body_top, '$\\operatorname{ord}_{10}(9) = 2$.</li>', order(9, 10) == 2)
sw(body_top, '$a^k \\equiv 1$ does not make $k$ the order.', mpow(9, 4, 10) == 1 and order(9, 10) == 2 != 4)
sw(body_top, 'In square and multiply, reduce modulo $n$ after every multiplication, so no number grows past $n^2$.</li>', all(max(_sqm(a, e, n)) < n * n for n in (13, 100) for a in (7, 99) for e in _R(1, 60)))
sw(tabs_a, '$3^6 = 729 = 104 \\cdot 7 + 1$, so $3^6 \\equiv 1 \\pmod 7$.', 3 ** 6 == 729 == 104 * 7 + 1)
sw(tabs_a, '$u$: a unit modulo $n$, written as a number from $1$ to $n - 1$.', _UR)
sw(tabs_a, 'Multiply each one by $a = 3$ and reduce modulo $7$.</p>', _M7)
sw(tabs_a, 'With $a = 7$ the products are $7, 21, 49, 63$, and their remainders are $7, 1, 9, 3$.</p>', [7 * u for u in _U(10)] == [7, 21, 49, 63] and [(7 * u) % 10 for u in _U(10)] == [7, 1, 9, 3])
sw(tabs_a, 'Modulo $10$ with $a = 2$ the remainders are $2, 6, 4, 8$, and none of them is a unit.', [(2 * u) % 10 for u in _U(10)] == [2, 6, 4, 8] and all(g(r, 10) > 1 for r in (2, 6, 4, 8)))
sw(tabs_a, 'With $a = 5$ they are $5, 5, 5, 5$.</p>', [(5 * u) % 10 for u in _U(10)] == [5, 5, 5, 5])
sw(tabs_a, '<span class="gk">Key</span> $n$: an integer with $n \\ge 2$.', _T1ok and _EUL, times=3)
sw(tabs_a, '$a$: an integer with $\\gcd(a, n) = 1$.', _T1ok and _EUL, times=3)
sw(tabs_a, '$u_1, u_2, \\ldots, u_{\\varphi(n)}$: the units modulo $n$, written as numbers from $1$ to $n - 1$.</div>', _UR)
sw(tabs_a, 'Modulo $7$ with $a = 3$: $1, 2, 3, 4, 5, 6$ becomes $3, 6, 2, 5, 1, 4$.', _M7)
sw(tabs_a, 'Modulo $10$ with $a = 3$: $1, 3, 7, 9$ becomes $3, 9, 1, 7$.', [(3 * u) % 10 for u in _U(10)] == [3, 9, 1, 7] and _U(10) == [1, 3, 7, 9])
sw(tabs_a, '$a^{-1} u^{-1}$ is an inverse of $au$, since $au \\cdot a^{-1} u^{-1} \\equiv 1 \\pmod n$.', _INVAU)
sw(tabs_a, 'A unit is not congruent to $0$, so the remainder of $au$ is a number from $1$ to $n - 1$ that is a unit: it is one of $u_1, \\ldots, u_{\\varphi(n)}$.</p>', _AU)
sw(tabs_a, 'Both are numbers from $1$ to $n - 1$, so $u_i = u_j$.</p>', _DIFF)
sw(tabs_a, 'By step 2 the $\\varphi(n)$ products give $\\varphi(n)$ different remainders.', _DIFF)
sw(tabs_a, 'By step 1 each of them is one of the $\\varphi(n)$ units.', _AU)
sw(tabs_a, 'Each is a unit (step 1), and no two are equal (step 2).</div>', _AU and _DIFF)
sw(tabs_a, 'Step 1 fails, because $3$ has no inverse, and step 2 fails, because $3$ cannot be cancelled.</div>', inv(3, 12) is None and [(3 * u) % 12 for u in _U(12)] == [3, 3, 9, 9] and g(3, 12) > 1 and _U(12) == [1, 5, 7, 11])
sw(tabs_a, 'The units are $1, 2, \\ldots, p - 1$.', _UP)
sw(tabs_a, '<span class="gk">Key</span> $P = 1 \\cdot 2 \\cdot 3 \\cdots (p - 1)$: the product of all the units modulo $p$.</div>', _PUNIT)
sw(tabs_a, 'Multiply all the numbers $a \\cdot 1, a \\cdot 2, \\ldots, a \\cdot (p - 1)$ together.', _FLTP)
sw(tabs_a, 'Since $p \\nmid a$, the class of $a$ is one of them, so $\\gcd(a, p) = 1$.</p>', _PND)
sw(tabs_a, 'By Theorem 1, the numbers $a \\cdot 1,\\ a \\cdot 2,\\ \\ldots,\\ a \\cdot (p - 1)$ are congruent to $1, 2, \\ldots, p - 1$ in some order.', _T1P)
sw(tabs_a, 'Congruent numbers can replace each other in a product (Sheet 1, Theorem 6), and the order of the factors does not matter, so $$\\begin{aligned} & (a \\cdot 1)(a \\cdot 2) \\cdots (a \\cdot (p - 1)) \\\\ & \\qquad \\equiv P \\pmod p. \\end{aligned}$$</p>', _FLTP)
sw(tabs_a, 'The left side has $p - 1$ factors $a$, and its other factors multiply to $P$.', _FLTP)
sw(tabs_a, 'So $a^{p - 1} \\cdot P \\equiv P \\pmod p$.</p>', _FLTP)
sw(tabs_a, 'Cancelling $P$ from $a^{p - 1} \\cdot P \\equiv 1 \\cdot P$ leaves $a^{p - 1} \\equiv 1 \\pmod p$.</p>', _FLT and _PUNIT)
sw(tabs_a, '<span class="gk">Given</span> $p = 7$ and $a = 3$.', _EX37)
sw(tabs_a, 'Multiplied together they give $3^6 \\cdot 720$.</li>', _EX37)
sw(tabs_a, 'So $3^6 \\cdot 720 \\equiv 720 \\pmod 7$.</li>', _EX37)
sw(tabs_a, '$3^6 \\equiv 1 \\pmod 7$.</li>', _EX37, times=2)
sw(tabs_a, 'The proof never computed $3^6$.', _EX37)
sw(tabs_a, 'If $p \\mid a$, both sides are congruent to $0$.', all(mpow(a, p, p) == 0 == a % p for p in _P for a in (0, p, 2 * p)))
sw(tabs_a, 'For the inverse, split one factor $a$ off $a^{p - 1}$.</p>', _INVp)
sw(tabs_a, 'For $p \\ge 3$, split off one factor:', _INVp)
sw(tabs_a, 'So $a^{p - 2}$ is an inverse of $a$, and the inverse is unique modulo $p$ (Sheet 5, Theorem 2).', _INVp)
sw(tabs_a, 'For $p = 2$ the only unit is $1$, and $a^{0} = 1$ is its inverse.</p>', _U(2) == [1] and inv(1, 2) == 1 == 1 ** 0)
sw(tabs_a, 'The power $a^{p - 2}$ becomes practical with the fast method of <a href="#" onclick="goTab(\'t4\'); return false;">tab 4</a>, and it is a formula, which is useful in proofs.</p>', _INVp)
sw(tabs_a, '$e$: the exponent, split as $e = q(p - 1) + r$ by the division algorithm.</div>', _RED)
sw(tabs_a, 'Since $a^{p - 1} \\equiv 1$, every block of $p - 1$ factors $a$ contributes a factor $1$.', _RED)
sw(tabs_a, '$a^e = (a^{p - 1})^q \\cdot a^r \\equiv a^r \\pmod p$.</p>', _RED)
sw(tabs_a, '$2^{100}$ modulo $13$</span>', _EX213)
sw(tabs_a, '<span class="gk">Given</span> $p = 13$, a prime, and $a = 2$, which is not a multiple of $13$.', _EX213)
sw(tabs_a, 'Wanted: the remainder of $2^{100}$ on division by $13$.</div>', _EX213)
sw(tabs_a, 'Divide the exponent by $12$:', _EX213)
sw(tabs_a, '$2^{100} = (2^{12})^{8} \\cdot 2^4 \\equiv 1^8 \\cdot 2^4 = 16 \\pmod{13}$.</li>', _EX213 and 2 ** 100 == (2 ** 12) ** 8 * 2 ** 4)
sw(tabs_a, '$2^{100} \\equiv 3 \\pmod{13}$.', _EX213)
sw(tabs_a, 'The number $2^{100}$ has $31$ digits, and the whole computation used one division and one small power.', len(str(2 ** 100)) == 31)
sw(tabs_a, 'Using the exponent $p$ where $p - 1$ is meant.</strong>', _FLT and _FLTa and mpow(2, 7, 7) != 1)
sw(tabs_a, 'The power $a^{p - 1}$ gives $1$, and the power $a^p$ gives $a$ back.</li>', _FLT and _FLTa)
sw(tabs_a, '$14^6$ is a multiple of $7$, so $14^6 \\equiv 0 \\pmod 7$, not $1$.', 14 % 7 == 0 and mpow(14, 6, 7) == 0)
sw(tabs_a, 'Using the exponent $n - 1$ for a composite modulus.</strong>', mpow(2, 8, 9) == 4 != 1 and not is_prime(9))
sw(tabs_a, 'The exponent is reduced modulo $p - 1$:', _RED)
sw(tabs_a, 'Reading $p - 1$ as the smallest exponent that gives $1$.</strong>', order(2, 7) == 3 < 7 - 1)
sw(tabs_a, '<em>Question.</em> Find the remainder when $3^{100}$ is divided by $7$.</p>', _EX37b)
sw(tabs_a, "$7$ is prime and $7 \\nmid 3$, so by Fermat's little theorem $3^6 \\equiv 1 \\pmod 7$.</li>", _EX37b)
sw(tabs_a, '$3^{100} = (3^6)^{16} \\cdot 3^4 \\equiv 3^4 = 81 \\pmod 7$.</li>', _EX37b and 3 ** 100 == (3 ** 6) ** 16 * 3 ** 4)
sw(tabs_a, 'Name the theorem and check its condition, divide the exponent by $p - 1$, split the power, and reduce what is left.</p>', _RED)
sw(tabs_a, 'For a composite modulus the exponent $n - 1$ can fail:', mpow(2, 8, 9) == 4 != 1 and not is_prime(9))
sw(tabs_a, 'But the proof of Theorem 2 used only one fact about a prime: its units are $1, 2, \\ldots, p - 1$.', _UP)
sw(tabs_a, '$a^k$ reduced modulo $n$</span><span class="sv-k rwone">a power equal to $1$</span><span class="sv-k">outlined:', _EUL)
sw(tabs_a, 'For a unit $a$, find the cell with $k = \\varphi(n)$: it holds $1$.', _EUL)
sw(tabs_a, 'Then try a base that shares a factor with $n$ and look for a $1$.', _NOTU)
sw(tabs_a, 'If $\\gcd(a, n) = 1$, then</p>', _EUL)
sw(tabs_a, '<span class="gk">Key</span> $u_1, u_2, \\ldots, u_{\\varphi(n)}$: the units modulo $n$, written as numbers from $1$ to $n - 1$.', _UR)
sw(tabs_a, 'Repeat the proof of Theorem 2 with the units modulo $n$ in place of the numbers $1$ to $p - 1$, and with $U$ in place of $P$.</p>', _EULP)
sw(tabs_a, '<span class="gk">Given</span> $n = 10$ and $a = 3$.', _EX310)
sw(tabs_a, 'Multiplied together they give $3^4 \\cdot 189$.</li>', _EX310)
sw(tabs_a, '$3^4 = 81$, which ends in the digit $1$.', 3 ** 4 == 81 and 81 % 10 == 1)
sw(tabs_a, 'The exponent $4$ is not special to the base $3$.', phi(10) == 4 and all(mpow(u, 4, 10) == 1 for u in _U(10)))
sw(tabs_a, 'It is the number of units modulo $10$, so it works for $7$ and $9$ as well:', len(_U(10)) == 4 and mpow(7, 4, 10) == 1 == mpow(9, 4, 10))
sw(tabs_a, '$e$, $f$: integers with $e \\ge 0$ and $f \\ge 0$, used as exponents.</div>', _T5g)
sw(tabs_a, 'If $\\gcd(a, n) = 1$ and $e \\equiv f \\pmod{\\varphi(n)}$, then</p>', _T5g)
sw(tabs_a, 'The names are chosen so that $e \\ge f$, which makes $t \\ge 0$.</div>', _T5g)
sw(tabs_a, "Split that multiple off as a power of $a^{\\varphi(n)}$, which Euler's theorem turns into $1$.</p>", _EUL)
sw(tabs_a, 'Since $e \\equiv f \\pmod{\\varphi(n)}$, the number $\\varphi(n)$ divides $e - f$: there is an integer $t \\ge 1$ with $e = f + t\\,\\varphi(n)$.</p>', _T5g)
sw(tabs_a, '$a^e = a^f \\cdot (a^{\\varphi(n)})^t \\equiv a^f \\cdot 1 = a^f \\pmod n$.</p>', _T5g)
sw(tabs_a, 'For $23^{222}$ modulo $10$: reduce the base modulo $10$, $23 \\equiv 3$, and the exponent modulo $\\varphi(10) = 4$, $222 \\equiv 2$.', 23 % 10 == 3 and 222 % 4 == 2 and phi(10) == 4 and mpow(23, 222, 10) == 9 == 3 ** 2)
sw(tabs_a, '<span class="step-label">Worked example: the last digit of $7^{222}$</span>', _EX7222)
sw(tabs_a, '$\\gcd(7, 10) = 1$.</li>', _EX7222)
sw(tabs_a, '<span class="gk">Key</span> The row labeled $3^k$ holds the remainders of $3^1, 3^2, \\ldots, 3^8$ on division by $10$, which are the last digits of those powers.', plist(3, 10, 8) == [3, 9, 7, 1, 3, 9, 7, 1])
sw(tabs_a, 'The other rows do the same for $1$, $7$ and $9$.', _U(10) == [1, 3, 7, 9])
sw(tabs_a, 'A shaded cell holds $1$.</div>', all(mpow(u, 4, 10) == 1 for u in _U(10)))
sw(tabs_a, 'The column $k = 4$ holds only $1$.</strong>', all(mpow(u, 4, 10) == 1 for u in _U(10)) and phi(10) == 4)
sw(tabs_a, 'After column $4$ each row starts over.</strong>', all(plist(u, 10, 8)[4:] == plist(u, 10, 4) for u in _U(10)))
sw(tabs_a, 'Some rows reach $1$ earlier.</strong>', order(9, 10) == 2 and order(1, 10) == 1)
sw(tabs_a, '<span class="gk">Key</span> $n \\ge 2$: the modulus.', _NOTU)
sw(tabs_a, '$a$: an integer with $\\gcd(a, n) &gt; 1$, so $a$ is not a unit.', _NOTU and _UNITG)
sw(tabs_a, '$k$: an integer with $k \\ge 1$.</div>', _NOTU and all(a ** 0 == 1 for a in _R(2, 9)))
sw(tabs_a, 'If $a$ is not a unit, then no power $a^k$ with $k \\ge 1$ is congruent to $1$ modulo $n$.', _NOTU)
sw(tabs_a, '$a^k \\equiv 1$ would say $a \\cdot a^{k - 1} \\equiv 1$, so $a^{k - 1}$ would be an inverse of $a$, and a class with $\\gcd(a, n) &gt; 1$ has no inverse (Sheet 5, Theorem 1).</p>', _NOTU and _UNITG)
sw(tabs_a, '$3^9 = 19{,}683 \\equiv 3$, not $1$.', 3 ** 9 == 19683 and 19683 % 10 == 3)
sw(tabs_a, 'Skipping the check $\\gcd(a, n) = 1$.</strong>', _NOTU)
sw(tabs_a, "Euler's theorem says nothing about $2$ modulo $10$.</li>", g(2, 10) > 1 and mpow(2, 4, 10) == 6)
sw(tabs_a, 'For $7^{12}$ modulo $10$: the exponent is reduced modulo $\\varphi(10) = 4$, and $12 = 3 \\cdot 4 + 0$, so $7^{12} \\equiv 7^0 = 1$.', mpow(7, 12, 10) == 1 and 12 == 3 * 4 + 0 and phi(10) == 4)
sw(tabs_a, 'Reducing $12$ modulo $10$ would give $7^2 = 49 \\equiv 9$, which is not the last digit of $7^{12}$.</li>', 12 % 10 == 2 and 7 ** 2 == 49 and 49 % 10 == 9 != mpow(7, 12, 10))
sw(tabs_a, 'For $13^{5}$ modulo $10$: $13 \\equiv 3$, so $13^5 \\equiv 3^5 = 243 \\equiv 3$.', mpow(13, 5, 10) == 3 and 3 ** 5 == 243 and 13 % 10 == 3)
sw(tabs_a, '<em>Question.</em> Find the remainder when $11^{50}$ is divided by $18$.</p>', _EX1150)
sw(tabs_a, '$18 = 2 \\cdot 3^2$ and $11$ is odd and not a multiple of $3$, so $\\gcd(11, 18) = 1$.</li>', 18 == 2 * 3 ** 2 and 11 % 2 == 1 and 11 % 3 != 0 and g(11, 18) == 1)
sw(tabs_b, "Euler's theorem gives one exponent, $\\varphi(n)$, that sends every unit to $1$.", _EUL)
sw(tabs_b, 'It lists $a^1, a^2, a^3, \\ldots$ reduced modulo $n$, and stops at the first $1$.', _ORDDEF)
sw(tabs_b, '<h3>The first power that is $1$</h3>', _ORDDEF)
sw(tabs_b, '<span class="gk">Key</span> $n$: an integer with $n \\ge 2$.', _ORDDEF and _T6 and _T7 and _T8, times=4)
sw(tabs_b, '$a$: a unit modulo $n$, that is, $\\gcd(a, n) = 1$.', _UNITG)
sw(tabs_b, '$$\\boxed{\\begin{aligned} \\operatorname{ord}_n(a) =\\ & \\text{the smallest } k \\ge 1 \\\\ & \\text{with } a^k \\equiv 1 \\pmod n \\end{aligned}}$$', _ORDDEF)
sw(tabs_b, 'Example: modulo $7$ the powers of $2$ are $2^1 = 2$, $2^2 = 4$, $2^3 = 8 \\equiv 1$, so $\\operatorname{ord}_7(2) = 3$.</p>', _O27 and 2 ** 3 == 8)
sw(tabs_b, "By Euler's theorem the exponent $k = \\varphi(n)$ gives $a^k \\equiv 1$.", _EUL)
sw(tabs_b, 'So the set of positive exponents that give $1$ is not empty, and it has a smallest member.', _ORDDEF)
sw(tabs_b, 'If $\\gcd(a, n) &gt; 1$, no power $a^k$ with $k \\ge 1$ is congruent to $1$ (<a href="#" onclick="goTab(\'t2\'); return false;">tab 2</a>), so there is nothing to take the smallest of.</p>', _NOTU)
sw(tabs_b, 'Modulo $10$ the powers of $3$ are $3, 9, 7, 1$.', plist(3, 10, 4) == [3, 9, 7, 1])
sw(tabs_b, 'The first $1$ is the fourth entry, so $\\operatorname{ord}_{10}(3) = 4$.</div>', plist(3, 10, 4).index(1) == 3 and order(3, 10) == 4)
sw(tabs_b, 'Modulo $10$ the powers of $9$ are $9, 1$.', plist(9, 10, 2) == [9, 1])
sw(tabs_b, 'So $\\operatorname{ord}_{10}(9) = 2$, although $\\varphi(10) = 4$.</div>', order(9, 10) == 2 and phi(10) == 4)
sw(tabs_b, '<h3>Which exponents give $1$?</h3>', _T6)
sw(tabs_b, '$k$: an integer with $k \\ge 0$.</div>', _T6)
sw(tabs_b, 'The congruence $a^k \\equiv 1 \\pmod n$ holds if and only if</p>', _T6)
sw(tabs_b, '$\\operatorname{ord}_7(2) = 3$, so $2^k \\equiv 1 \\pmod 7$ exactly for $k = 0, 3, 6, 9, \\ldots$ For instance $2^6 = 64 = 9 \\cdot 7 + 1$ and $2^9 = 512 = 73 \\cdot 7 + 1$, while $2^4 = 16 \\equiv 2$.</p>', [k for k in _R(12) if mpow(2, k, 7) == 1] == [0, 3, 6, 9] and order(2, 7) == 3)
sw(tabs_b, 'For the other, divide $k$ by $d$ and show that the remainder is $0$: a positive remainder would be an exponent smaller than $d$ that gives $1$.</p>', _T6)
sw(tabs_b, 'If $d \\mid k$, then $a^k \\equiv 1$.</strong>', _T6)
sw(tabs_b, 'Then $a^k = (a^d)^m \\equiv 1^m = 1 \\pmod n$, because $a^d \\equiv 1$ by the definition of the order.</p>', _T6)
sw(tabs_b, 'The remainder gives $1$ too.</strong>', _T6)
sw(tabs_b, '$a^k = (a^d)^q \\cdot a^r \\equiv 1^q \\cdot a^r = a^r \\pmod n$.', _T6)
sw(tabs_b, 'Since $a^k \\equiv 1$, also $a^r \\equiv 1$.</p>', _T6)
sw(tabs_b, 'The remainder is $0$.</strong>', _T6)
sw(tabs_b, 'If $r \\ge 1$, then $r$ would be a positive exponent with $a^r \\equiv 1$ and $r &lt; d$.', _T6)
sw(tabs_b, 'So $r = 0$, and $k = qd$:', _T6)
sw(tabs_b, 'Modulo $7$ with $a = 2$, $d = 3$ and $k = 100$:', order(2, 7) == 3 and 100 % 3 == 1 and mpow(2, 100, 7) == 2)
sw(tabs_b, 'The remainder is not $0$, and $2^{100} \\not\\equiv 1 \\pmod 7$.</div>', 100 % 3 != 0 and mpow(2, 100, 7) != 1)
sw(tabs_b, '$2^6 \\equiv 1 \\pmod 7$ does not say that the order of $2$ is $6$.', mpow(2, 6, 7) == 1 and order(2, 7) == 3 != 6)
sw(tabs_b, 'It says that the order divides $6$.', 6 % order(2, 7) == 0)
sw(tabs_b, 'In particular, for a prime $p$ and $p \\nmid a$, the order of $a$ modulo $p$ divides $p - 1$.</p>', _T7P)
sw(tabs_b, 'To find $\\operatorname{ord}_n(a)$, test only the divisors of $\\varphi(n)$, from the smallest up, and stop at the first one that gives $1$.</p>', _ORDDIV)
sw(tabs_b, '<span class="gk">Given</span> $n = 13$, a prime, and $a = 5$.', _EX513)
sw(tabs_b, '$\\operatorname{ord}_{13}(5)$.</div>', _EX513)
sw(tabs_b, '$\\varphi(13) = 12$, and the divisors of $12$ are $1, 2, 3, 4, 6, 12$.', _EX513)
sw(tabs_b, '$5^1 = 5$, which is not $1$.</li>', _EX513)
sw(tabs_b, '$5^3 \\equiv 12 \\cdot 5 = 60 = 4 \\cdot 13 + 8$, so $5^3 \\equiv 8$.</li>', _EX513 and 12 * 5 == 60 == 4 * 13 + 8)
sw(tabs_b, '$i$, $j$: integers with $i \\ge 0$ and $j \\ge 0$.</div>', _T8)
sw(tabs_b, 'So the $d$ powers $a^1, a^2, \\ldots, a^d$ are $d$ different classes, and after them the list starts over.</p>', _T8b)
sw(tabs_b, '$\\operatorname{ord}_7(3) = 6$, and the powers of $3$ modulo $7$ are $3, 2, 6, 4, 5, 1$, then $3, 2, 6, \\ldots$ again.</p>', order(3, 7) == 6 and plist(3, 7, 9) == [3, 2, 6, 4, 5, 1, 3, 2, 6])
sw(tabs_b, 'Then $i - j \\ge 0$ is an exponent.</div>', _T8)
sw(tabs_b, 'In the other direction, if $a^{i - j} \\equiv 1$, then $a^i = a^j \\cdot a^{i - j} \\equiv a^j$.', _T8)
sw(tabs_b, 'So $a^i \\equiv a^j$ exactly when $a^{i - j} \\equiv 1$.</p>', _T8)
sw(tabs_b, 'Two different exponents from $1$ to $d$ differ by less than $d$, so their difference is not a multiple of $d$.', _T8b)
sw(tabs_b, '<span class="step-label">Worked example: the last two digits of $3^{2026}$</span>', _EX3_2026)
sw(tabs_b, '<span class="gk">Given</span> $a = 3$ and $n = 100$, with $\\gcd(3, 100) = 1$.', _EX3_2026)
sw(tabs_b, '$3^{2026}$ modulo $100$.</div>', _EX3_2026)
sw(tabs_b, 'None of $3^1$, $3^2$, $3^4$, $3^5$, $3^8$, $3^{10}$ is $1$, so $\\operatorname{ord}_{100}(3) = 20$.</li>', _EX3_2026)
sw(tabs_b, '$2026 = 50 \\cdot 40 + 26$, leaving $3^{26}$.', _EX3_2026)
sw(tabs_b, '<span class="gk">Key</span> $n \\ge 2$: the modulus.', _T7 and _T8b)
sw(tabs_b, 'Modulo a prime $p$, for each divisor $d$ of $p - 1$ there are exactly $\\varphi(d)$ units of order $d$.', _PHID)
sw(tabs_b, 'The counts are $\\varphi(1), \\varphi(2), \\varphi(3), \\varphi(4), \\varphi(6), \\varphi(12)$, and they add up to $1 + 1 + 2 + 2 + 2 + 4 = 12$: every unit has exactly one order.', [phi(d) for d in divs(12)] == [1, 1, 2, 2, 2, 4] and sum(phi(d) for d in divs(12)) == 12 and [sum(1 for a in _R(1, 13) if order(a, 13) == d) for d in divs(12)] == [1, 1, 2, 2, 2, 4])
sw(tabs_b, '$d = \\operatorname{ord}_p(10)$.</div>', _DEC)
sw(tabs_b, 'The decimal expansion of $\\frac{1}{p}$ repeats, and the length of its repeating block is $\\operatorname{ord}_p(10)$.', _DEC)
sw(tabs_b, '$10^d \\equiv 1 \\pmod p$ says that $10^d - 1$, a row of $d$ nines, is a multiple of $p$.</p>', all((10 ** order(10, p) - 1) % p == 0 and str(10 ** order(10, p) - 1) == '9' * order(10, p) for p in (7, 11, 13, 17, 37)))
sw(tabs_b, '$\\varphi(7) = 6$, but $\\operatorname{ord}_7(2) = 3$.', phi(7) == 6 and order(2, 7) == 3)
sw(tabs_b, '$9^4 = 6561 \\equiv 1 \\pmod{10}$ shows that the order of $9$ divides $4$.', 9 ** 4 == 6561 and 6561 % 10 == 1 and 4 % order(9, 10) == 0)
sw(tabs_b, 'The order is $2$, because $9^2 = 81 \\equiv 1$ already.</li>', order(9, 10) == 2 and 9 ** 2 == 81)
sw(tabs_b, 'Modulo $10$ the powers of $2$ are $2, 4, 8, 6, 2, \\ldots$ and never reach $1$.', plist(2, 10, 5) == [2, 4, 8, 6, 2] and 1 not in plist(2, 10, 200))
sw(tabs_b, 'The class $2$ has no order.</li>', order(2, 10) is None and g(2, 10) > 1)
sw(tabs_b, 'Modulo $7$, $\\operatorname{ord}_7(2) = 3$ and $\\operatorname{ord}_7(4) = 3$, but $2 \\cdot 4 = 8 \\equiv 1$ has order $1$, not $9$.</li>', order(2, 7) == 3 == order(4, 7) and 2 * 4 == 8 and 8 % 7 == 1 and order(1, 7) == 1 and 3 * 3 == 9)
sw(tabs_b, 'For powers of $3$ the exponent is reduced modulo $6$.</li>', order(3, 7) == 6 and order(2, 7) == 3)
sw(tabs_b, 'The divisors of $10$ are $1, 2, 5, 10$.</li>', divs(10) == [1, 2, 5, 10] and phi(11) == 10)
sw(tabs_b, 'Neither is $1$.</li>', mpow(3, 1, 11) != 1 != mpow(3, 2, 11))
sw(tabs_b, '$3^5 = 243 = 22 \\cdot 11 + 1$, so $3^5 \\equiv 1 \\pmod{11}$.</li>', 3 ** 5 == 243 == 22 * 11 + 1)
sw(tabs_b, 'The order is $5$, the smallest divisor of $10$ that gives $1$.</li>', order(3, 11) == 5 and phi(11) == 10 and next(d for d in divs(10) if mpow(3, d, 11) == 1) == 5)
sw(tabs_b, 'Say why the base is a unit, list the divisors of $\\varphi(n)$, test them from the smallest up, and stop at the first $1$.</p>', _ORDDIV)
sw(tabs_b, 'Compare the number of multiplications with $e - 1$, the number the direct way needs.', _T9)
sw(tabs_b, 'The binary form records which powers were used: the digit on the right stands for $2^0 = 1$, the next for $2^1 = 2$, then $2^2 = 4$, and so on.</p>', _BIN and [2 ** i for i in _R(3)] == [1, 2, 4])
sw(tabs_b, 'A number with $b$ binary digits lies between $2^{b - 1}$ and $2^b - 1$.', _BIN)
sw(tabs_b, 'Starting from $a^1 = a$, square again and again to get $a^2$, $a^4$, $a^8$, and so on, up to the largest power of $2$ in the sum.', _SQ)
sw(tabs_b, 'Multiply together the powers $a^{1}, a^{2}, a^{4}, \\ldots$ whose exponents appear in the sum.', _SM)
sw(tabs_b, '$a^{8 + 4 + 1} = a^8 \\cdot a^4 \\cdot a^1$.', 8 + 4 + 1 == 13 and all(a ** 13 == a ** 8 * a ** 4 * a for a in _R(2, 6)))
sw(tabs_b, '$3^{13}$ modulo $100$</span>', _EX313)
sw(tabs_b, '<span class="gk">Given</span> $a = 3$, $e = 13$ and $n = 100$.', _EX313)
sw(tabs_b, 'Wanted: the last two digits of $3^{13}$.</div>', _EX313)
sw(tabs_b, '$13 = 8 + 4 + 1 = 1101_2$.', _EX313)
sw(tabs_b, 'Multiplying by $3$ twelve times would reach the same answer.</p>', _EX313)
sw(tabs_b, '<span class="gk">Key</span> $e$: an integer with $e \\ge 1$.', _T9)
sw(tabs_b, '$s$: the number of those digits that are $1$.', _T9)
sw(tabs_b, 'The remainder of $a^e$ modulo $n$ can be computed with $b - 1$ squarings and $s - 1$ further multiplications modulo $n$.', _T9)
sw(tabs_b, '<span class="gk">Key</span> $i_1 &lt; i_2 &lt; \\cdots &lt; i_s$: the positions of the binary digits of $e$ that are $1$, counted from $0$ on the right.', _BIN)
sw(tabs_b, 'So $e = 2^{i_1} + 2^{i_2} + \\cdots + 2^{i_s}$, and $i_s = b - 1$.</div>', _BIN)
sw(tabs_b, 'Count the squarings needed to reach the largest power of $2$ in the binary form, then count the multiplications that combine the chosen powers.</p>', _T9)
sw(tabs_b, 'Squaring $a^{2^i}$ gives $(a^{2^i})^2 = a^{2 \\cdot 2^i} = a^{2^{i + 1}}$.', _SQ)
sw(tabs_b, 'Starting from $a = a^{2^0}$, a chain of $b - 1$ squarings produces $a^{2^1}, a^{2^2}, \\ldots, a^{2^{b - 1}}$.</p>', _SQ and _T9)
sw(tabs_b, 'By the law of exponents, $a^e = a^{2^{i_1}} \\cdot a^{2^{i_2}} \\cdots a^{2^{i_s}}$.', _SM)
sw(tabs_b, 'All of these factors are in the chain of step 1, and multiplying $s$ numbers together takes $s - 1$ multiplications.</p>', _T9)
sw(tabs_b, 'The total is $(b - 1) + (s - 1)$ multiplications modulo $n$.', _T9)
sw(tabs_b, 'Since $s \\le b$, this is at most $2b - 2$.</p>', _T9)
sw(tabs_b, '$7^{1000}$ modulo $13$</span>', _EX71000)
sw(tabs_b, '<span class="gk">Given</span> $a = 7$, $e = 1000$ and $n = 13$, a prime with $13 \\nmid 7$.</div>', _EX71000)
sw(tabs_b, '<span class="gk">Key</span> $n$: an integer with $n \\ge 3$, the number being tested.', _FT)
sw(tabs_b, '$a$: an integer with $1 &lt; a &lt; n$, called the base of the test.</div>', _FT)
sw(tabs_b, 'Compute $a^{n - 1}$ modulo $n$.</p>', _FT)
sw(tabs_b, '$$\\boxed{\\begin{aligned} & a^{n - 1} \\not\\equiv 1 \\pmod n \\\\ & \\text{means that } n \\text{ is composite} \\end{aligned}}$$', _FT)
sw(tabs_b, 'If the result is $1$, the test says nothing for certain:', mpow(2, 340, 341) == 1 and not is_prime(341) and mpow(2, 96, 97) == 1 and is_prime(97))
sw(tabs_b, '<span class="step-label">Worked example: testing $91$ with the base $2$</span>', _EX91)
sw(tabs_b, '<span class="gk">Given</span> $n = 91$ and $a = 2$.', _EX91)
sw(tabs_b, '$2^{90}$ modulo $91$.</div>', _EX91)
sw(tabs_b, '$2^{90} \\equiv 64 \\pmod{91}$, which is not $1$.', _EX91)
sw(tabs_b, 'So $91$ is composite.', _EX91)
sw(tabs_b, 'Why $341$ passes for the base $2$.</strong>', _EX341)
sw(tabs_b, 'Trying a second base often exposes it, as the base $3$ does for $341$.</p>', _EX341)
sw(tabs_b, '<span class="gk">Key</span> $a$: any integer with $\\gcd(a, 561) = 1$.', _EX561)
sw(tabs_b, 'The number $560$ is a multiple of $2$, of $10$ and of $16$:', _EX561 and 3 - 1 == 2 and 11 - 1 == 10 and 17 - 1 == 16)
sw(tabs_b, 'Hence $a^{560} \\equiv 1 \\pmod{561}$ for every base coprime to $561$, although $561$ is composite.', _EX561)
sw(tabs_b, 'The page computes $a^{n - 1}$ modulo $n$ by square and multiply and reports what the test proves.', _FT)
sw(tabs_b, 'The exponent $ed = 161$ is congruent to $1$ modulo $\\varphi(55) = 40$.', 7 * 23 == 161 and 161 % 40 == 1 and phi(55) == 40)
sw(tabs_b, '<span class="gk">Given</span> $m = 2$, with $\\gcd(2, 55) = 1$.', _EXRSA2)
sw(tabs_b, '$c \\equiv 2^7$ and then $c^{23}$, both modulo $55$.</div>', _EXRSA2)
sw(tabs_b, 'Compute $18^{23}$ modulo $55$ by square and multiply, with $23 = 16 + 4 + 2 + 1 = 10111_2$.</p>', _EXRSA2)
sw(tabs_b, 'Only the rows whose binary digit is $1$ are used.', _SM)
sw(tabs_b, 'Multiplying all four rows of the first example gives $3^{1 + 2 + 4 + 8} = 3^{15}$, not $3^{13}$.</li>', 1 + 2 + 4 + 8 == 15 != 13)
sw(tabs_b, 'Squaring $a^4$ gives $a^8$, not $a^{16}$: squaring a power doubles its exponent.</li>', all((a ** 4) ** 2 == a ** 8 != a ** 16 for a in _R(2, 6)))
sw(tabs_b, 'If $a^{n - 1} \\not\\equiv 1$ for a base with $1 &lt; a &lt; n$, then $n$ is composite, even though no factor has been found.</li>', _FT)
sw(tabs_b, '<em>Question.</em> Compute $2^{45}$ modulo $77$.</p>', _EX245)
sw(tabs_b, '$45 = 32 + 8 + 4 + 1 = 101101_2$.</li>', _EX245)
sw(tabs_b, 'Find the remainder of $2^{2026}$ on division by $19$.</p>', _EX2_2026)
sw(tabs_b, '<span class="gk">Given</span> $p = 19$, a prime, and $a = 2$, which $19$ does not divide.', _EX2_2026)
sw(tabs_b, '$2^{2026} \\bmod 19$.</div>', _EX2_2026)
sw(tabs_b, 'Divide the exponent by $18$:', _EX2_2026 and 19 - 1 == 18)
sw(tabs_b, 'So $2^{2026} = (2^{18})^{112} \\cdot 2^{10} \\equiv 2^{10} \\pmod{19}$.</li>', _EX2_2026 and 2 ** 2026 == (2 ** 18) ** 112 * 2 ** 10)
sw(tabs_b, 'Wanted: the class $5^{-1}$ modulo $13$.</div>', inv(5, 13) == mpow(5, 11, 13) == 8)
sw(tabs_b, "Check Euler's theorem modulo $15$ for $a = 7$ and for $a = 2$.", _EX15)
sw(tabs_b, 'Then compute the same power of $a = 3$.</p>', _EX15)
sw(tabs_b, '$a = 7$ is a unit, since $\\gcd(7, 15) = 1$.', _EX15)
sw(tabs_b, '$7^2 = 49 = 3 \\cdot 15 + 4$, so $7^2 \\equiv 4$.', _EX15)
sw(tabs_b, 'Then $7^4 \\equiv 4^2 = 16 \\equiv 1$, and $7^8 \\equiv 1$.</li>', _EX15)
sw(tabs_b, 'Every power of $3$ is a multiple of $3$, and $1$ plus a multiple of $15$ is not, so no power of $3$ is congruent to $1$.</p>', _EX15)
sw(tabs_b, 'Find the last two digits of $7^{2026}$.</p>', _EX7_2026)
sw(tabs_b, '$7^{2026} \\bmod 100$.</div>', _EX7_2026)
sw(tabs_b, '$\\gcd(7, 100) = 1$, so $7$ is a unit.', _EX7_2026)
sw(tabs_b, 'The order of $7$ modulo $100$ is $4$, a divisor of $40$, so the exponent can be reduced modulo $4$ directly:', _EX7_2026)
sw(tabs_b, '$2^{222} \\bmod 10$.</div>', _EX2222)
sw(tabs_b, 'Every power of $2$ is even, so no power of $2$ is congruent to $1$ modulo $10$.</li>', _EX2222)
sw(tabs_b, '$2^1, 2^2, \\dots, 2^8$ leave the remainders $2, 4, 8, 6, 2, 4, 8, 6$.</li>', _EX2222)
sw(tabs_b, '$2^5 = 32 \\equiv 2^1$, so the list repeats with period $4$ from the exponent $1$ on:', _EX2222)
sw(tabs_b, '$2^{k + 4} \\equiv 2^k$ for every $k \\ge 1$.</li>', _EX2222)
sw(tabs_b, '$222 = 55 \\cdot 4 + 2$, so $2^{222} \\equiv 2^2 = 4 \\pmod{10}$.</li>', _EX2222)
sw(tabs_b, 'One caution: the cycle starts at the exponent $1$, not at $0$.', _EX2222)
sw(tabs_b, 'Find $\\operatorname{ord}_{17}(2)$ and $\\operatorname{ord}_{17}(3)$.</p>', _EX17)
sw(tabs_b, 'Wanted: the order of $2$ and the order of $3$ modulo $17$.</div>', _EX17)
sw(tabs_b, 'For $a = 2$:', _EX17)
sw(tabs_b, 'The exponents $1$, $2$ and $4$ do not give $1$, so the order is $8$.</li>', _EX17)
sw(tabs_b, 'For $a = 3$:', _EX17)
sw(tabs_b, 'None of the exponents $1$, $2$, $4$, $8$ gives $1$ for $a = 3$, so its order is the one divisor left, $16$.', _EX17)
sw(tabs_b, '$3^{16} \\equiv 16^2 = 256 \\equiv 1$.</li>', _EX17)
sw(tabs_b, '$\\operatorname{ord}_{17}(2) = 8$ and $\\operatorname{ord}_{17}(3) = 16$.', _EX17)
sw(tabs_b, 'The powers of $3$ run through all sixteen units modulo $17$, so $3$ is a primitive root modulo $17$, and $2$ is not.', _EX17)
sw(tabs_b, 'Find every exponent $k \\ge 0$ with (a) $2^k \\equiv 1 \\pmod{17}$, (b) $2^k \\equiv 8 \\pmod{17}$, (c) $2^k \\equiv 3 \\pmod{17}$.</p>', _EX17K)
sw(tabs_b, '<span class="gk">Given</span> $\\operatorname{ord}_{17}(2) = 8$, from Example 6.', _EX17K)
sw(tabs_b, 'Wanted: all exponents $k \\ge 0$ in each part.</div>', _EX17K)
sw(tabs_b, '(c) By Theorem 8, the powers of $2$ take only the eight values $2^1, \\dots, 2^8$, which are $2, 4, 8, 16, 15, 13, 9, 1$ modulo $17$.', _EX17K)
sw(tabs_b, 'The class $3$ is not among them.</li>', _EX17K)
sw(tabs_b, 'Find $11^{1000} \\bmod 37$.</p>', _EX11)
sw(tabs_b, '$11^{1000} \\bmod 37$.</div>', _EX11)
sw(tabs_b, '$2^{220} \\bmod 221$, and what it says about $221$.</div>', _EX221)
sw(tabs_b, 'So $2^{220} \\equiv 16 \\pmod{221}$, which is not $1$.</li>', _EX221)
sw(tabs_b, 'Encrypt the message $m = 3$, then decrypt the result.</p>', _EXRSA3)
sw(tabs_b, '<span class="gk">Given</span> $n = 55 = 5 \\cdot 11$, $\\varphi(55) = 40$, $e = 7$, $d = 23$ and $m = 3$.', _EXRSA3)
sw(tabs_b, 'Decrypt: compute $42^{23}$ modulo $55$, with $23 = 16 + 4 + 2 + 1 = 10111_2$.</li>', _EXRSA3)
sw(tabs_b, '$\\gcd(3, 55) = 1$ and $7 \\cdot 23 = 161 = 4 \\cdot 40 + 1$, so $161 \\equiv 1 \\pmod{40}$.', _EXRSA3)
sw(tabs_b, 'By step 3 their powers are not congruent.</p>', _T8b)
sw(tabs_b, '<h3>Steps 2 and 3: square, then multiply</h3>', _SQ and _SM)
sw(tabs_b, 'Step 3 is the law of exponents:', _SM)
sw(tabs_b, '<h3>Use 1: a test that proves a number composite</h3>', _FT)
sw(tabs_b, 'Step 3 also shows that the order of $5$ modulo $13$ is $4$, as <a href="#" onclick="goTab(\'t3\'); return false;">tab 3</a> found.</p>', order(5, 13) == 4 and mpow(5, 4, 13) == 1)
sw(tabs_b, 'When the base is not a unit, as in Example 5, the theorems make no claim, and a short list of powers shows the pattern.</p>', g(2, 10) > 1 and '<h3>Example 5: a base that is not a unit</h3>' in tabs_b)
sw(CD, 'Modulo $7$ with $a = 3$ the units $1, 2, 3, 4, 5, 6$ become $3, 6, 2, 5, 1, 4$.', _M7)
sw(CD, 'The results are not all $1$, and the order did change.', [(3 * u) % 7 for u in _U(7)] != [1] * 6 and [(3 * u) % 7 for u in _U(7)] != _U(7))
sw(CD, '"exp": r"The modulus is a prime $p$, the base is not a multiple of $p$, the exponent is $p - 1$, and the result is $1$.', _FLT)
sw(CD, 'With the exponent $p$ the result is $a$, not $1$:', _FLTa and mpow(2, 7, 7) == 2)
sw(CD, 'For a composite modulus the exponent $n - 1$ can fail:', mpow(2, 8, 9) != 1 and g(2, 9) == 1)
sw(CD, 'And $a^{p - 1}$ is congruent to $1$, not to $a$:', mpow(2, 6, 7) == 1 != 2)
sw(CD, '$2^6 \\equiv 1 \\pmod 7$.",', mpow(2, 6, 7) == 1)
sw(CD, '"exp": r"Each of $1, 2, \\ldots, p - 1$ is a unit modulo the prime $p$, a product of units is a unit, and a unit can be cancelled (Sheet 5, Theorem 3).', _PUNIT and _UP)
sw(CD, 'It is not congruent to $1$ either:', math.factorial(6) % 7 != 1)
sw(CD, '$2 \\cdot 1 \\equiv 2 \\cdot 4 \\pmod 6$, yet $1 \\not\\equiv 4 \\pmod 6$.",', (2 * 1 - 2 * 4) % 6 == 0 and (1 - 4) % 6 != 0)
sw(CD, 'Take $p = 7$ and $a = 7$: every power of $7$ with a positive exponent is congruent to $0$, so $7^6$ is not congruent to $1$, the product $7 \\cdot 7^5$ is not congruent to $1$, and $7^7$ is not congruent to $1$.', mpow(7, 6, 7) == 0 and (7 * mpow(7, 5, 7)) % 7 == 0 and mpow(7, 7, 7) == 0)
sw(CD, '$9$ is not prime and $9^4 = 6561 \\equiv 1$, while the prime $5$ gives $5^4 = 625 \\equiv 5$.', not is_prime(9) and 9 ** 4 == 6561 and 6561 % 10 == 1 and is_prime(5) and 5 ** 4 == 625 and 625 % 10 == 5)
sw(CD, '$7$ is larger than $4$ and $7^4 = 2401 \\equiv 1$.",', 7 > phi(10) == 4 and 7 ** 4 == 2401 and 2401 % 10 == 1)
sw(CD, 'Modulo $3$, where $\\varphi(3) = 2$:', phi(3) == 2 and mpow(2, 5, 3) != mpow(2, 5 % 3, 3))
sw(CD, 'For a composite modulus $n - 1$ fails too: modulo $10$, $3^{10} \\equiv 9$, while $10 \\equiv 1 \\pmod 9$ and $3^1 = 3$.', mpow(3, 10, 10) == 9 and 10 % 9 == 1 and 3 ** 1 == 3 != 9)
sw(CD, '"exp": r"The order is the first positive exponent that gives $1$.', _ORDDEF)
sw(CD, 'Modulo $7$ the powers of $2$ are $2, 4, 1$, so $\\operatorname{ord}_7(2) = 3$.', _O27)
sw(CD, 'The $k$ with $k \\cdot 2 \\equiv 1 \\pmod 7$ is the inverse of $2$, which is $4$.', inv(2, 7) == 4)
sw(CD, 'There is no largest exponent that gives $1$:', all(mpow(2, 3 * j, 7) == 1 for j in _R(1, 30)))
sw(CD, '$2^3$, $2^6$, $2^9$ and so on are all congruent to $1$.",', all(mpow(2, 3 * j, 7) == 1 for j in _R(1, 30)))
sw(CD, '$k = 6$ and $k = 0$ work too.', mpow(2, 6, 7) == 1 == mpow(2, 0, 7) and order(2, 7) == 3)
sw(CD, '"exp": r"For $e = 13 = 8 + 4 + 1$ the method squares three times to reach $a^8$ and then multiplies $a^8 \\cdot a^4 \\cdot a^1$: five multiplications.', bsum(13) == [8, 4, 1] and sqm_cost(13) == 5 and len(binstr(13)) - 1 == 3)
sw(CD, '"exp": r"By Fermat\'s little theorem $5^6 \\equiv 1 \\pmod 7$, and $100 = 16 \\cdot 6 + 4$, so $5^{100} \\equiv 5^4$.', mpow(5, 6, 7) == 1 and 100 == 16 * 6 + 4 and mpow(5, 100, 7) == mpow(5, 4, 7) == 2)
sw(CD, 'The answer $4$ comes from reducing the exponent modulo $7$:', mpow(5, 100 % 7, 7) == 4)
sw(CD, 'The answer $1$ would need the exponent to be a multiple of $6$, and the answer $5$ would need it to leave the remainder $1$ on division by $6$.",', order(5, 7) == 6 and 100 % 6 == 4 and mpow(5, 1, 7) == 5 and mpow(5, 0, 7) == 1)
sw(CD, '"exp": r"The inverse is $a^{p - 2} = 2^9 = 512 = 46 \\cdot 11 + 6$.', 2 ** 9 == 512 == 46 * 11 + 6 and inv(2, 11) == 6 and 11 - 2 == 9)
sw(CD, "The power $2^{10} \\equiv 1$ is Fermat's little theorem itself, and $1$ is not the inverse of $2$.", mpow(2, 10, 11) == 1 != inv(2, 11))
sw(CD, '$2 \\cdot 5 = 10$, which is not congruent to $1$ modulo $11$.",', 2 * 5 == 10 and 10 % 11 != 1)
sw(CD, '"exp": r"$\\gcd(3, 10) = 1$ and $\\varphi(10) = 4$.', g(3, 10) == 1 and phi(10) == 4 and mpow(3, 1234, 10) == 9)
sw(CD, 'The answer $1$ comes from reducing the exponent modulo $10$: that leaves $4$, and $3^4 = 81$ ends in $1$.', 1234 % 10 == 4 and 3 ** 4 == 81 and 81 % 10 == 1)
sw(CD, '"exp": r"$\\gcd(7, 15) = 1$ and $\\varphi(15) = 2 \\cdot 4 = 8$.', g(7, 15) == 1 and phi(15) == 2 * 4 == 8)
sw(CD, 'Since $50 = 6 \\cdot 8 + 2$, $7^{50} \\equiv 7^2 = 49 = 3 \\cdot 15 + 4$.', 50 == 6 * 8 + 2 and mpow(7, 50, 15) == 4 and 7 ** 2 == 49 == 3 * 15 + 4)
sw(CD, 'The answer $1$ comes from reducing the exponent modulo $n - 1 = 14$:', 15 - 1 == 14 and mpow(7, 50 % 14, 15) == 1)
sw(CD, '$50 = 3 \\cdot 14 + 8$, and $7^8 \\equiv 1$.', 50 == 3 * 14 + 8 and mpow(7, 8, 15) == 1)
sw(CD, 'The exponent $n - 1$ belongs to a prime modulus, and $15$ is not prime.', not is_prime(15))
sw(CD, 'The answer $7$ comes from reducing the exponent modulo $15$:', mpow(7, 50 % 15, 15) == 7)
sw(CD, 'The answer $13$ is $7^3 = 343 = 22 \\cdot 15 + 13$.",', 7 ** 3 == 343 == 22 * 15 + 13)
sw(CD, 'The first exponent that gives $1$ is $3$.', order(3, 13) == 3)
sw(CD, 'The exponents $6$ and $12$ also give $1$, because they are multiples of $3$, but they are not the smallest.', mpow(3, 6, 13) == 1 == mpow(3, 12, 13) and 6 % 3 == 0 == 12 % 3)
sw(CD, 'The number $9$ is the inverse of $3$ modulo $13$, since $3 \\cdot 9 = 27 \\equiv 1$.', inv(3, 13) == 9 and 3 * 9 == 27 and 27 % 13 == 1)
sw(CD, 'It cannot be an order, because $9$ does not divide $12$.",', 12 % 9 != 0 and phi(13) == 12)
sw(CD, '$a^i \\equiv a^j$ exactly when $i \\equiv j \\pmod 6$.', _T8 and 20 % 6 == 2)
sw(CD, '$3^{18} \\equiv 1$, so $3^{20} \\equiv 3^2 = 9 \\equiv 2$.",', order(3, 7) == 6 and mpow(3, 18, 7) == 1 and mpow(3, 20, 7) == 2 == 9 % 7)
sw(CD, 'The digit on the right stands for $1$, then come $2$, $4$, $8$, $16$ and $32$.', [2 ** i for i in _R(6)] == [1, 2, 4, 8, 16, 32])
sw(CD, 'So the digits for $32$, $4$ and $1$ are $1$ and the others are $0$:', bsum(37) == [32, 4, 1] and binstr(37) == '100101')
sw(CD, '$100101_2$.', binstr(37) == '100101')
sw(CD, 'The form $101001_2$ is $32 + 8 + 1 = 41$.', int('101001', 2) == 41 == 32 + 8 + 1)
sw(CD, 'The form $110101_2$ is $32 + 16 + 4 + 1 = 53$.', int('110101', 2) == 53 == 32 + 16 + 4 + 1)
sw(CD, 'The form $100111_2$ is $32 + 4 + 2 + 1 = 39$.",', int('100111', 2) == 39 == 32 + 4 + 2 + 1)
sw(CD, 'By Theorem 9 the count is $(7 - 1) + (3 - 1) = 8$: six squarings to reach $a^{64}$, then two more multiplications.', sqm_cost(100) == 8 == (7 - 1) + (3 - 1) and 2 ** 6 == 64 and bsum(100)[0] == 64 and len(binstr(100)) == 7 and binstr(100).count('1') == 3)
sw(CD, 'The number $7$ is the number of binary digits.', len(binstr(100)) == 7)
sw(CD, 'The number $12 = 2 \\cdot 7 - 2$ is the upper bound in Theorem 9, which is reached only when every binary digit is $1$.",', 2 * 7 - 2 == 12 and all((sqm_cost(e) == 2 * len(binstr(e)) - 2) == ('0' not in binstr(e)) for e in _R(1, 3000)))
sw(CD, '"exp": r"$\\gcd(2, 15) = 1$, and $2^{14} = 16{,}384 = 1092 \\cdot 15 + 4$ is not congruent to $1$.', g(2, 15) == 1 and 2 ** 14 == 16384 == 1092 * 15 + 4)
sw(CD, "If $15$ were prime, Fermat's little theorem would give $1$.", mpow(2, 14, 15) != 1 and _FLT)
sw(CD, 'So $15$ is composite, and indeed $15 = 3 \\cdot 5$.', not is_prime(15) and 15 == 3 * 5)
sw(CD, 'The test does not wait for the result $0$: any result other than $1$ is a proof.', _FT)
sw(CD, 'And $2$ is not a factor of $15$.', 15 % 2 != 0)
sw(CD, 'So $5^{123} \\equiv 5^3 = 125 = 9 \\cdot 13 + 8$, and the remainder is $8$."},', mpow(5, 123, 13) == 8 and 5 ** 3 == 125 == 9 * 13 + 8)
sw(CD, '"sol": r"Euler\'s theorem needs $\\gcd(a, 10) = 1$, and $\\gcd(2, 10) = 2$.', g(2, 10) == 2)
sw(CD, 'It needs no condition on $a$: for a multiple of $13$ both sides are congruent to $0$."},', all(mpow(a, 13, 13) == a % 13 for a in _R(0, 40)) and mpow(26, 13, 13) == 0)
sw(CD, '"sol": r"The exponent $n - 1$ belongs to a prime modulus.', phi(9) == 6 and mpow(2, 8, 9) != 1 and not is_prime(9))
sw(CD, '$2^1 = 2$, $2^2 = 4$ and $2^5 = 32 = 2 \\cdot 11 + 10$, so none of $1$, $2$, $5$ works.', order(2, 11) == 10 and 2 ** 5 == 32 == 2 * 11 + 10 and divs(10) == [1, 2, 5, 10])
sw(CD, '"claim": r"Let $\\gcd(a, n) = 1$.', _T1ok)
sw(CD, '$a^{-1} u^{-1}$ is an inverse of $au$."],', _INVAU)
sw(CD, '[r"So the remainder of $au$ is one of the units from $1$ to $n - 1$.", "', _AU)
sw(CD, 'A unit is not congruent to $0$, and its remainder is in the same class."],', _AU)
sw(CD, '[r"The units modulo $p$ are $1, 2, \\ldots, p - 1$, and $a$ is a unit.", "', _UP)
sw(CD, '[r"The numbers $a \\cdot 1, a \\cdot 2, \\ldots, a \\cdot (p - 1)$ are congruent to $1, 2, \\ldots, p - 1$ in some order.", "', _T1P)
sw(CD, '[r"So their product is congruent to $P$, where $P = 1 \\cdot 2 \\cdots (p - 1)$.", "', _FLTP)
sw(CD, '[r"Their product is also $a^{p - 1} \\cdot P$, so $a^{p - 1} \\cdot P \\equiv P \\pmod p$.", "', _FLTP)
sw(CD, 'Collect the $p - 1$ factors $a$."],', _FLTP)
sw(CD, '"claim": r"If $\\gcd(a, n) = 1$ and $e \\equiv f \\pmod{\\varphi(n)}$, with $e \\ge f \\ge 0$, then $a^e \\equiv a^f \\pmod n$.",', _T5g)
sw(CD, '[r"There is an integer $t \\ge 0$ with $e = f + t\\,\\varphi(n)$.", "', _T5g)
sw(CD, '[r"So $(a^{\\varphi(n)})^t \\equiv 1^t = 1 \\pmod n$.", "', _T5g and _EUL)
sw(CD, '[r"Therefore $a^e \\equiv a^f \\cdot 1 = a^f \\pmod n$.", "', _T5g)
sw(CD, '"claim": r"Let $a$ be a unit modulo $n$ and $k \\ge 0$.', _T6)
sw(CD, 'Then $a^k \\equiv 1 \\pmod n$ if and only if $\\operatorname{ord}_n(a) \\mid k$.",', _T6)
sw(CD, '[r"Let $d = \\operatorname{ord}_n(a)$, so $a^d \\equiv 1 \\pmod n$.", "', _T6)
sw(CD, '[r"If $d \\mid k$, say $k = dm$, then $a^k = (a^d)^m \\equiv 1^m = 1$.", "', _T6)
sw(CD, 'One direction: a computation with $a^d \\\\equiv 1$."],', _T6)
sw(CD, '[r"For the other direction suppose $a^k \\equiv 1$, and write $k = qd + r$ with $0 \\le r &lt; d$.", "', _T6)
sw(CD, '[r"Then $a^k = (a^d)^q \\cdot a^r \\equiv a^r$, so $a^r \\equiv 1 \\pmod n$.", "', _T6)
sw(CD, '$a^d \\\\equiv 1$, and $a^k \\\\equiv 1$ was assumed."],', _T6)
sw(CD, '[r"If $r \\ge 1$, then $r$ is a positive exponent smaller than $d$ that gives $1$.', _T6)
sw(CD, '$d$ is the smallest positive exponent that gives $1$."],', _T6)
sw(CD, '[r"So $r = 0$ and $k = qd$: the order $d$ divides $k$.", "', _T6)
sw(CD, 'The only remainder left is $0$."],', _T6)
sw(CD, '"claim": r"Let $a$ be a unit modulo $n$ with order $d$, and let $i \\ge j \\ge 0$.', _T8)
sw(CD, 'The laws of exponents, with the exponent $i - j \\\\ge 0$."],', _T8)
sw(CD, '[r"So $a^i \\equiv a^j$ exactly when $a^{i - j} \\equiv 1 \\pmod n$.", "', _T8)
sw(CD, 'Use $a^p \\equiv a$ and $a^{-1} \\equiv a^{p - 2}$, and find a large power modulo a prime by reducing the exponent modulo $p - 1$."],', _FLTa and _INVp and _RED)
sw(CD, 'Check $\\gcd(a, n) = 1$ before using these theorems, and handle a base that is not a unit by listing its powers."],', _NOTU)
sw(CD, 'Prove that $a^k \\equiv 1$ exactly when the order divides $k$, and that the order divides $\\varphi(n)$."],', _T6 and _T7)
sw(practice, 'Twenty prompts: large powers modulo a prime and modulo a composite number, inverses as powers, last digits, orders, exponents that give $1$, binary forms and multiplication counts, a toy RSA round trip, and true-or-false questions about when the theorems apply and what the Fermat test proves.', len(C.DRILL) == 20)
sw(practice, 'Enter the remainder of $a^e$ on division by $n$, a number from $0$ to $n - 1$.', all(0 <= mpow(a, e, n) <= n - 1 for n in _R(2, 12) for a in _R(n) for e in _R(1, 6)))
sw(practice, '<span class="gk">Key</span> Throughout the drill, "$x \\bmod n$" is the remainder of $x$ on division by $n$, a number from $0$ to $n - 1$.', all(0 <= x % n <= n - 1 for n in _R(1, 30) for x in _R(-40, 90)))
sw(practice, 'An inverse is entered as a number from $1$ to $n - 1$.</div>', all(1 <= inv(a, n) <= n - 1 for n in _N for a in _U(n)))
sw(practice, 'Several options come from a common slip, such as reducing the exponent modulo $n$ where $\\varphi(n)$ is needed, using $n - 1$ as the exponent for a composite modulus, or applying a theorem to a base that is not a unit, so check the setup before you choose.</p>', mpow(2, 8, 9) != 1 and not is_prime(9))
sw(practice, 'Sheet 8 splits a modulus into coprime parts: a number modulo $mn$ is described by its remainders modulo $m$ and modulo $n$, when $\\gcd(m, n) = 1$.', all(len({(x % m, x % n) for x in _R(m * n)}) == m * n for m in _R(2, 8) for n in _R(2, 8) if g(m, n) == 1))
sw(practice, "Its keys are built from $\\varphi(pq) = (p - 1)(q - 1)$, encryption and decryption are each one use of square and multiply, and the reason decryption works is Euler's theorem, as tab 4 previewed.", all(phi(p * q) == (p - 1) * (q - 1) for p in (3, 5, 7, 11) for q in (13, 17)))
sw(fc, 'Modulo $7$ with $a = 3$: $1, 2, 3, 4, 5, 6$ becomes $3, 6, 2, 5, 1, 4$.', _M7)
sw(fc, 'For a multiple of $p$, every power with exponent $1$ or more is congruent to $0$.', all(mpow(p * t, k, p) == 0 for p in _P for t in _R(3) for k in _R(1, 6)))
sw(fc, 'Multiply $a \\cdot 1, a \\cdot 2, \\ldots, a \\cdot (p - 1)$ together, in two ways.</strong>', _FLTP)
sw(fc, 'Why can $P = 1 \\cdot 2 \\cdots (p - 1)$ be cancelled modulo a prime $p$? |||', _PUNIT)
sw(fc, 'There is no condition on $a$: if $p \\mid a$, both sides are congruent to $0$.', _FLTa)
sw(fc, "$3^{-1}$ modulo $7$, from Fermat's little theorem |||", inv(3, 7) == mpow(3, 5, 7) == 5)
sw(fc, '$2^{100} \\bmod 13$ |||', _EX213)
sw(fc, '$2^{100} \\bmod 13$ ||| <strong>$3$.</strong>', _EX213)
sw(fc, '$2^{12} \\equiv 1$ and $100 = 8 \\cdot 12 + 4$, so $2^{100} \\equiv 2^4 = 16 \\equiv 3$.', _EX213)
sw(fc, '$3^{100} \\bmod 7$ |||', _EX37b)
sw(fc, '$3^6 \\equiv 1$ and $100 = 16 \\cdot 6 + 4$, so $3^{100} \\equiv 3^4 = 81 \\equiv 4$.', _EX37b)
sw(fc, 'For a prime $p$, $\\varphi(p) = p - 1$.</strong>', all(phi(p) == p - 1 for p in _P))
sw(fc, '$\\varphi(15) = 8$.</strong>', phi(15) == 8)
sw(fc, '$15 = 3 \\cdot 5$, so $\\varphi(15) = 2 \\cdot 4$.', 15 == 3 * 5 and phi(15) == 2 * 4)
sw(fc, 'The second reduction needs $\\gcd(a, n) = 1$.', _NOTU and _T5g)
sw(fc, 'The last digit of $7^{222}$ |||', _EX7222)
sw(fc, '$11^{50} \\bmod 18$ |||', _EX1150)
sw(fc, 'Can a power $2^k$ with $k \\ge 1$ be congruent to $1$ modulo $10$? |||', 1 not in plist(2, 10, 200))
sw(fc, '$5 \\equiv 2$, yet $2^5 \\not\\equiv 2^2$.', 5 % 3 == 2 and mpow(2, 5, 3) != mpow(2, 2, 3))
sw(fc, 'It must be reduced modulo $\\varphi(3) = 2$.</strong>', phi(3) == 2 and mpow(2, 5, 3) == mpow(2, 5 % 2, 3))
sw(fc, 'The last two digits of $7^{2026}$ |||', _EX7_2026)
sw(fc, 'The smallest integer $k \\ge 1$ with $a^k \\equiv 1 \\pmod n$.</strong>', _ORDDEF)
sw(fc, '$\\operatorname{ord}_7(2) = 3$, since the powers of $2$ are $2, 4, 1$.', _O27)
sw(fc, 'Then $a^r \\equiv 1$ with $r &lt; d$, so $r = 0$, because $d$ is the smallest positive exponent that gives $1$.', _T6)
sw(fc, 'Modulo a prime $p$ it divides $p - 1$.', _T7P)
sw(fc, '$\\operatorname{ord}_{13}(5)$ |||', _EX513)
sw(fc, '$\\operatorname{ord}_{13}(5)$ ||| <strong>$4$.</strong>', _EX513)
sw(fc, 'The exponents $1$ and $2$ do not give $1$.', mpow(5, 1, 13) != 1 != mpow(5, 2, 13))
sw(fc, 'The last two digits of $3^{2026}$ |||', _EX3_2026)
sw(fc, '$\\operatorname{ord}_{100}(3) = 20$ and $2026 = 101 \\cdot 20 + 6$, so $3^{2026} \\equiv 3^6 = 729 \\equiv 29$.', _EX3_2026 and 2026 == 101 * 20 + 6)
sw(fc, '$13$ in binary ||| <strong>$1101_2$.</strong>', binstr(13) == '1101')
sw(fc, ', for an exponent with $b$ binary digits of which $s$ are $1$.', _T9)
sw(fc, 'That is at most $2b - 2$.', _T9)
sw(fc, '$3^{13} \\bmod 100$ |||', _EX313)
sw(fc, 'which exponent does the digit on the right belong to? ||| <strong>$1 = 2^0$.</strong>', 2 ** 0 == 1 and bsum(13)[-1] == 1)
sw(fc, '$7^{1000} \\bmod 13$: what comes before the squaring? |||', _EX71000)
sw(fc, 'Pick a base $a$ with $\\gcd(a, n) = 1$ and compute $a^{n - 1} \\bmod n$.</strong>', _FT)
sw(fc, 'If the result is not $1$, then $n$ is composite.', _FT)
sw(fc, 'Why does $341$ pass the Fermat test for the base $2$? |||', _EX341)
sw(fc, 'Why does $d$ undo $e$ for a message $m$ with $\\gcd(m, n) = 1$? |||', _ED)
sw(fc, '$ed \\equiv 1 \\pmod{\\varphi(n)}$, so $m^{ed} \\equiv m^1 \\pmod n$ (Theorem 5).</strong>', _ED)
sw(fc, '$\\gcd(a, n) = 1$.</strong>', _NOTU and _EUL)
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
_pre = re.findall(r'onclick="(mu|pw)Set\((\d+), (\d+)\)">n = (\d+), a = (\d+)<', tabs_a)
A(len(_pre) == 12 and all((n1, a1) == (n2, a2) for _f, n1, a1, n2, a2 in _pre) and len(re.findall(r'onclick="(?:mu|pw)Set\(', tabs_a)) == 12, 'each preset of the two widgets of tabs 1 and 2 is labelled with the n and a it sets: %s' % _pre)
_pre = re.findall(r'onclick="odSet\((\d+)\)">(\d+)<', tabs_b)
A(len(_pre) == 7 == len(re.findall(r'onclick="odSet\(', tabs_b)) and all(v == lab for v, lab in _pre), 'each preset of the order widget is labelled with the modulus it sets: %s' % _pre)
_pre = re.findall(r'onclick="smSet\((\d+), (\d+), (\d+)\)">(\d+)<sup>(\d+)</sup> mod (\d+)<', tabs_b)
A(len(_pre) == 5 == len(re.findall(r'onclick="smSet\(', tabs_b)) and all(p_[:3] == p_[3:] for p_ in _pre), 'each preset of the square-and-multiply widget is labelled with the power it sets: %s' % _pre)
_pre = re.findall(r'onclick="ftSet\((\d+), (\d+)\)">(\d+), base (\d+)<', tabs_b)
A(len(_pre) == 7 == len(re.findall(r'onclick="ftSet\(', tabs_b)) and all(p_[:2] == p_[2:] for p_ in _pre), 'each preset of the Fermat test widget is labelled with the n and base it sets: %s' % _pre)
A('id="dr-score">Correct: 0 / %d<' % len(C.DRILL) in practice, 'the drill score pill shows the number of drill items')
A(practice.count('id="qp-score" style="background:#8B5E3C;">Correct: 0 of 0</span>') == 1, 'the quick practice score pill starts at 0 of 0')
for qid, name in (('qa', 'Quiz A &middot; Overview'), ('qb', 'Quiz B &middot; Apply It')):
    A('<h2>%s (%d questions)</h2>' % (name, len(C.QUIZ[qid])) in practice and 'id="score-%s">Score: 0 / %d<' % (qid, len(C.QUIZ[qid])) in practice, '%s: the heading and the score pill show the number of questions' % qid)
A("</a>: Number Theory 7, Fermat's Little Theorem and Euler's Theorem." in practice, 'the footer names Number Theory 7')
A('0 of %d mastered' % len(C.CHECKLIST) in practice and len(C.CHECKLIST) == 12, 'the checklist pill shows the number of items')
A(len(fcards) == 60 and all(c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards) and all(sum(1 for c in fcards if c.startswith(t + ' |||')) == 12 for t in C.FC_TOPICS), 'sixty flashcards, twelve for each of the five topic codes')
A(all(len(c.split(' ||| ')) == 3 for c in fcards), 'every flashcard has a code, a front and a back')
A('Ten examples' in tabs_b and 'Five proofs' in practice and 'Twenty prompts' in practice, 'the counts in the tab introductions')

# ───────── 10d. numbered references name the right thing ─────────
# "Theorem 4", "Sheet 9" and "tab 2" are labels: the scanner cannot tell whether the number is the right one. Each
# reference below is listed with the thing it has to point at (each line was read on 2026-12-15). The titles are read
# from the page, so a renumbered theorem, tab or sheet turns every stale reference into a failure, and a reference
# that is not listed fails too.
THM_TITLE = {int(n_): t.strip() for n_, t in re.findall(r'fc-title">Theorem (\d): ([^<]*)<', tabs_a + tabs_b)}
TAB_TITLE = {int(n_): t for n_, t in re.findall(r"switchTab\('t\d', this\)\">(\d) ([^<]*)<", body_top)}
SER_TITLE = {int(n_): _html.unescape(t) for n_, t in re.findall(r'class="rm-chip[^"]*"><b>(\d+)</b>([^<]*)<', body_top)}
REF_NAME = {
    'T': (THM_TITLE, {'rearr': 'the rearrangement', 'fermat': "Fermat's little theorem", 'ap': '$a^p \\equiv a$ for every integer, and the inverse as a power', 'euler': "Euler's theorem",
                      'reduce': 'reduce the exponent modulo $\\varphi(n)$', 'orddiv': '$a^k \\equiv 1$ exactly when the order divides $k$', 'ordphi': 'the order of a unit divides $\\varphi(n)$',
                      'period': 'the powers repeat with period equal to the order', 'cost': 'the cost of square and multiply'}),
    'B': (TAB_TITLE, {'f': "Fermat's Little Theorem", 'e': "Euler's Theorem", 'o': 'The Order of a Unit', 'p': 'Fast Powers and Uses', 'w': 'Worked Examples'}),
    'S': (SER_TITLE, {'mod': 'Modular Arithmetic', 'gcd': 'GCD and Euclid', 'bez': 'Bézout', 'primes': 'Primes', 'inv': 'Inverses, Prime Moduli', 'phi': "Euler's Totient",
                      'fermat': 'Fermat and Euler', 'crt': 'Chinese Remainder Theorem', 'rsa': 'RSA', 'prob': 'Side branch: Probability in Cryptography'}),
}
# titles in Sheets 1, 4, 5 and 6 that this sheet points at, as read in those sheets on 2026-12-15 (rechecked below when their sources sit beside this folder)
EXT_TITLE = {'1.T2': 'the division algorithm', '1.T6': 'arithmetic with congruences', '4.T7': 'the divisor test',
             '5.T1': 'an inverse exists exactly when $\\gcd(a, n) = 1$', '5.T2': 'the inverse is unique modulo $n$', '5.T3': 'cancellation',
             '5.T7': '$n$ is prime exactly when every nonzero class is a unit', '5.T9': "Wilson's theorem",
             '6.T2': '$\\varphi(p) = p - 1$, and only a prime reaches $n - 1$', '6.T4': '$\\varphi(pq) = (p - 1)(q - 1)$', '6.T5': 'the count for $n = p^j q^k$', '6.T8': 'the totients of the divisors of $n$ add up to $n$'}
REFS = r'''
body_top.html | S6:phi | <p class="cs-intro">Sheet 6 counted the units modulo $n$ and called the count
body_top.html | S1:mod | congruent to $b$ modulo $n$</td><td>$n$ divides $a - b$ (Sheet 1). Example: $81 \equiv 1 \pmod{10}$.</td></tr>
body_top.html | E5.T1 S5:inv | $n$. These are the classes with $\gcd(a, n) = 1$ (Sheet 5, Theorem 1). The units modulo $10$ are $1, 3, 7, 9$.</td></tr>
body_top.html | S6:phi | <tr><td>$\varphi(n)$</td><td>phi of $n$</td><td>The number of units modulo $n$ (Sheet 6). Examples: $\varphi(10) = 4$, and $\varphi(p) =
body_top.html | S4:primes | whose only positive divisors are $1$ and itself (Sheet 4).</td></tr>
body_top.html | S5:inv | $a$</td><td>The class with $a \cdot a^{-1} \equiv 1 \pmod n$ (Sheet 5). Only a unit has one.</td></tr>
body_top.html | S1:mod | divides $k$</td><td>$k = dm$ for an integer $m$ (Sheet 1).</td></tr>
body_top.html | E1.T2 S1:mod | $m$</td><td>The remainder when $k$ is divided by $m$ (Sheet 1, Theorem 2). Example: $222 \bmod 4 = 2$, because $222 = 55
body_top.html | E1.T2 E1.T6 E5.T1 E5.T3 E5.T7 E6.T2 S1:mod S5:inv S6:phi | class="note-sm" style="margin:8px 0 0;"><strong>Used from Sheet 1:</strong> the division algorithm (Theorem 2) and arithmetic with congruences (Theorem 6): congruent numbers can replace each other in sums, products and powers. <strong>Used from Sheet 5:</strong> a class has an inverse exactly when $\gcd(a, n) = 1$ (Theorem 1), a unit can be cancelled from both sides of a congruence (Theorem 3), and modulo a prime every nonzero class is a unit (Theorem 7). <strong>Used from Sheet 6:</strong> the count $\varphi(n)$ of the units, with $\varphi(p) = p - 1$ (Theorem 2) and the formulas for computing it.</p>
body_top.html | B1:f | and $a^p \equiv a \pmod p$ for every integer $a$. (tab 1)</li>
body_top.html | B2:e | rule for reducing an exponent modulo $\varphi(n)$. (tab 2)</li>
body_top.html | B3:o | powers of $a$ repeat with period equal to the order. (tab 3)</li>
body_top.html | B4:p | where $b$ is the number of binary digits of $e$. (tab 4)</li>
body_top.html | B3:o | unit of order $p - 1$, called a primitive root. Tab 3 states this and shows examples. The proof is beyond
body_top.html | S8:crt | <li>Sheet 8: the Chinese remainder theorem, which also proves
body_top.html | S6:phi | rule $\varphi(mn) = \varphi(m)\,\varphi(n)$ that Sheet 6 used.</li>
body_top.html | B4:p S9:rsa | <li>Sheet 9: RSA. Decryption works because of Euler's theorem. Tab 4 previews the reason for a toy key.</li>
body_top.html | S5:inv | second is the third way to find an inverse that Sheet 5 previewed, after scanning a row of the times table
body_top.html | S1:mod | reduced modulo $\varphi(n)$. This is the rule that Sheet 1 promised.</p>
body_top.html | S4:primes | evidence. This is where the faster prime tests that Sheet 4 mentioned start.</p>
body_top.html | S9:rsa | undoes itself <span class="beyond-badge">preview of Sheet 9</span></h4>
tabs_a.html | S6:phi | <p>Sheet 6 ended with a preview: $3^6 = 729 = 104 \cdot 7 +
tabs_a.html | T2:fermat T1:rearr B2:e | the same thing happens for every prime modulus (Theorem 2). The proof rests on one observation about multiplying units (Theorem 1), and tab 2 uses that observation again for every modulus. Start
tabs_a.html | E5.T7 S5:inv | <p>Modulo $7$ every nonzero class is a unit (Sheet 5, Theorem 7), so the units are $1, 2, 3, 4, 5, 6$. Multiply
tabs_a.html | E5.T3 S5:inv | $\gcd(a, n) = 1$, the factor $a$ can be cancelled (Sheet 5, Theorem 3): $u_i \equiv u_j \pmod n$. Both are numbers from
tabs_a.html | T1:rearr | they are and once after multiplying each by $a$. Theorem 1 says the two products contain the same factors modulo
tabs_a.html | T1:rearr | product is $a^{p - 1} \cdot P$. On the other hand, by Theorem 1, it is congruent to $P$. Then cancel $P$.</p></div></div>
tabs_a.html | E5.T7 S5:inv | the units modulo $p$ are $1, 2, \ldots, p - 1$ (Sheet 5, Theorem 7), and there are $\varphi(p) = p - 1$ of them. Since
tabs_a.html | T1:rearr | class="step-body"><p><strong>The same factors in another order.</strong> By Theorem 1, the numbers $a \cdot 1,\ a \cdot 2,\ \ldots,\ a
tabs_a.html | E1.T6 S1:mod | Congruent numbers can replace each other in a product (Sheet 1, Theorem 6), and the order of the factors does not matter,
tabs_a.html | E5.T3 S5:inv | units, so it is a unit, and a unit can be cancelled (Sheet 5, Theorem 3). Cancelling $P$ from $a^{p - 1} \cdot P \equiv
tabs_a.html | E5.T9 S5:inv | class="note-sm" style="margin-bottom:0;"><strong>A link to Sheet 5.</strong> Wilson's theorem (Sheet 5, Theorem 9) says that $P = (p - 1)! \equiv -1 \pmod p$, and
tabs_a.html | S5:inv | 7 + 5$, so $3^{-1} \equiv 5 \pmod 7$, the value Sheet 5 found.</p>
tabs_a.html | T2:fermat | plan.</strong> If $p \nmid a$, multiply both sides of Theorem 2 by $a$. If $p \mid a$, both sides are congruent
tabs_a.html | T2:fermat | class="step-body"><p><strong>The case $p \nmid a$.</strong> By Theorem 2, $a^{p - 1} \equiv 1$. Multiply both sides by $a$:
tabs_a.html | E1.T6 S1:mod | Then $a \equiv 0 \pmod p$, so $a^p \equiv 0^p = 0$ (Sheet 1, Theorem 6). Both $a^p$ and $a$ are congruent to $0$, so $a^p
tabs_a.html | E5.T2 S5:inv | inverse of $a$, and the inverse is unique modulo $p$ (Sheet 5, Theorem 2). For $p = 2$ the only unit is $1$, and $a^{0} =
tabs_a.html | S5:inv | <tr><td>Scan the row (Sheet 5, method 1)</td><td>$3 \cdot 1 = 3$, $3 \cdot 2 =
tabs_a.html | S5:inv | <tr><td>Extended Euclidean algorithm (Sheet 5, method 2)</td><td>$7 = 2 \cdot 3 + 1$, so $1 =
tabs_a.html | T3:ap B2:e | <tr><td>A power (Theorem 3)</td><td>$3^{7 - 2} = 3^5 = 243 = 34 \cdot 7 + 5$. The inverse is $5$.</td><td>A prime modulus. Tab 2 gives the version for any modulus.</td></tr>
tabs_a.html | B4:p | <a href="#" onclick="goTab('t4'); return false;">tab 4</a>, and it is a formula, which is useful in proofs.</p>
tabs_a.html | T2:fermat | <li>By Theorem 2, $2^{12} \equiv 1 \pmod{13}$.</li>
tabs_a.html | T5:reduce B2:e | <a href="#" onclick="goTab('t2'); return false;">Tab 2</a> states this step as a rule for every modulus (Theorem 5).</p></div>
tabs_a.html | T2:fermat | <li><strong>Using Theorem 2 when $p$ divides $a$.</strong> $14^6$ is a multiple
tabs_a.html | B2:e | \cdot 9 + 4$, so $2^8 \equiv 4 \pmod 9$, not $1$. Tab 2 gives the exponent that works for $9$.</li>
tabs_a.html | T2:fermat B3:o | $1$.</strong> Modulo $7$, already $2^3 = 8 \equiv 1$. Theorem 2 says that $p - 1$ works, not that it is the first. Tab 3 studies the first.</li>
tabs_a.html | T2:fermat | can fail: $2^8 \equiv 4 \pmod 9$. But the proof of Theorem 2 used only one fact about a prime: its units are
tabs_a.html | T4:euler T5:reduce | of units, $\varphi(n)$. That is Euler's theorem (Theorem 4). It leads to a rule for shrinking exponents (Theorem 5). Look at some powers first.</p>
tabs_a.html | S6:phi | 1$. $\varphi(n)$: the number of units modulo $n$ (Sheet 6).</div>
tabs_a.html | T2:fermat | class="fc-vars">For a prime $p$, $\varphi(p) = p - 1$ and this is Theorem 2. Examples: $\varphi(10) = 4$ and $3^4 = 81 = 8 \cdot
tabs_a.html | T2:fermat | class="step-body"><p><strong>The plan.</strong> Repeat the proof of Theorem 2 with the units modulo $n$ in place of the numbers
tabs_a.html | T1:rearr | class="step-body"><p><strong>The same factors in another order.</strong> By Theorem 1, the products $a u_1,\ a u_2,\ \ldots,\ a u_{\varphi(n)}$
tabs_a.html | E5.T3 S5:inv | units, so it is a unit, and it can be cancelled (Sheet 5, Theorem 3). That leaves $a^{\varphi(n)} \equiv 1 \pmod n$.</p></div></div>
tabs_a.html | S1:mod | <p>Sheet 1 warned that an exponent cannot be reduced modulo
tabs_a.html | E1.T6 T4:euler S1:mod | class="step-body"><p><strong>Use Euler's theorem.</strong> By Theorem 4, $a^{\varphi(n)} \equiv 1 \pmod n$. Raising both sides to the power $t$ (Sheet 1, Theorem 6) gives $(a^{\varphi(n)})^t \equiv 1^t = 1$.</p></div></div>
tabs_a.html | S1:mod | <div><div class="rl">Sheet 1's example, settled</div>Modulo $3$: $5 \equiv 2
tabs_a.html | T5:reduce | <li>By Theorem 5, $7^{222} \equiv 7^2 = 49 \pmod{10}$.</li>
tabs_a.html | T5:reduce | \equiv a$, then $a^6 \equiv a^2$, and so on. That is Theorem 5.</li>
tabs_a.html | B3:o | The row of $9$ already has a $1$ in column $2$. Tab 3 is about the first $1$ in a row.</li>
tabs_a.html | T4:euler T5:reduce | <p>Theorems 4 and 5 both ask for $\gcd(a, n) = 1$. The condition cannot
tabs_a.html | E5.T1 S5:inv | a class with $\gcd(a, n) &gt; 1$ has no inverse (Sheet 5, Theorem 1).</p>
tabs_a.html | T3:ap | style="margin-bottom:0;">This is the composite version of $a^p \equiv a$ in Theorem 3. It holds whenever the modulus is a product of different
tabs_a.html | S9:rsa | $\varphi(12) + 1 = 5$ and $2^5 = 32 \equiv 8$, not $2$. Sheet 9 proves the case $n = pq$, which is the reason RSA
tabs_a.html | S6:phi | $50$. Find $\varphi(n)$ from the prime-power form (Sheet 6) before anything else.</li>
tabs_a.html | S6:phi | = \varphi(2) \cdot \varphi(9) = 1 \cdot 6 = 6$ (Sheet 6).</li>
tabs_a.html | T5:reduce | <li>$50 = 8 \cdot 6 + 2$, so by Theorem 5, $11^{50} \equiv 11^2 = 121 \pmod{18}$.</li>
tabs_b.html | T6:orddiv T7:ordphi T8:period | the order divides every exponent that gives $1$ (Theorem 6), so it divides $\varphi(n)$ (Theorem 7), and that the powers of a unit run through a cycle whose length is the order (Theorem 8). Look at all the units of one modulus first.</p>
tabs_b.html | B2:e | (<a href="#" onclick="goTab('t2'); return false;">tab 2</a>), so there is nothing to take the smallest of.</p>
tabs_b.html | T6:orddiv T7:ordphi | \varphi(10)$. No unit modulo $7$ has order $4$ or $5$. Theorems 6 and 7 explain why.</p>
tabs_b.html | E1.T2 S1:mod | suppose $a^k \equiv 1$. By the division algorithm (Sheet 1, Theorem 2), $k = qd + r$ with $0 \le r &lt; d$.</p></div></div>
tabs_b.html | T6:orddiv | Euler's theorem supplies one exponent that gives $1$. Theorem 6 says the order divides every such exponent.</p></div></div>
tabs_b.html | T4:euler | class="step-body"><p><strong>One exponent that works.</strong> By Theorem 4, $a^{\varphi(n)} \equiv 1 \pmod n$.</p></div></div>
tabs_b.html | T6:orddiv | class="step-num">2</div><div class="step-body"><p><strong>Apply Theorem 6.</strong> Take $k = \varphi(n)$ in Theorem 6: since $a^k \equiv 1$, the order $d$ divides $k
tabs_b.html | E6.T2 S6:phi | modulus.</strong> For a prime $p$, $\varphi(p) = p - 1$ (Sheet 6, Theorem 2), so the order divides $p - 1$.</p></div></div>
tabs_b.html | T6:orddiv | left is a statement of the form $a^k \equiv 1$, and Theorem 6 decides it.</p></div></div>
tabs_b.html | E5.T3 S5:inv | - j} \equiv a^j \cdot 1$, and cancelling $a^j$ (Sheet 5, Theorem 3) gives $a^{i - j} \equiv 1$. In the other direction,
tabs_b.html | T6:orddiv | class="step-num">3</div><div class="step-body"><p><strong>Apply Theorem 6.</strong> $a^{i - j} \equiv 1$ exactly when $d \mid
tabs_b.html | T7:ordphi S6:phi | <li>$\varphi(100) = 40$ (Sheet 6). By Theorem 7 the order of $3$ is a divisor of $40$: one of $1,
tabs_b.html | T8:period | <li>$2026 = 101 \cdot 20 + 6$, so by Theorem 8, $3^{2026} \equiv 3^6 \pmod{100}$.</li>
tabs_b.html | T5:reduce | style="margin-bottom:0;">$3^{2026}$ ends in the digits $29$. Theorem 5 alone would reduce the exponent only modulo $40$:
tabs_b.html | T5:reduce T8:period | class="note-sm" style="margin-bottom:0;"><strong>Theorem 5 and Theorem 8 side by side.</strong> Theorem 5 says: if two exponents are congruent modulo $\varphi(n)$, the powers are congruent. Theorem 8 says: the powers are congruent exactly when the
tabs_b.html | T8:period | a <strong>primitive root</strong> modulo $n$. By Theorem 8 its powers $a^1, a^2, \ldots, a^{\varphi(n)}$ are
tabs_b.html | S6:phi | of $p - 1$. $\varphi$: Euler's totient function (Sheet 6).</div>
tabs_b.html | E6.T8 S6:phi | one order. That total is Gauss's sum for $n = 12$ (Sheet 6, Theorem 8).</p>
tabs_b.html | T7:ordphi | prime and $11 \nmid 3$, so $3$ is a unit, and by Theorem 7 its order divides $\varphi(11) = 10$.</li>
tabs_b.html | T5:reduce T8:period S9:rsa | <p>Theorems 5 and 8 shrink an exponent, but what is left can still be large, and RSA (Sheet 9) works with exponents that have hundreds of digits.
tabs_b.html | T9:cost | the number of digits of $e$, not with $e$ itself (Theorem 9). It then uses fast powers twice: for a test that
tabs_b.html | E1.T6 S1:mod | congruent numbers can replace each other in a product (Sheet 1, Theorem 6).</p>
tabs_b.html | E1.T6 S1:mod | does not change the class of any later product (Sheet 1, Theorem 6). So every number in the computation can be kept
tabs_b.html | T5:reduce | $\varphi(n)$ is known, shrink the exponent with Theorem 5 before any squaring.</p>
tabs_b.html | S4:primes | <p>Sheet 4 tested a number for primality by trial division
tabs_b.html | T2:fermat | Fermat's little theorem. Here is the starting point. Theorem 2 says what every prime does. A number that does not
tabs_b.html | T2:fermat | test <span class="status-pill proved">follows from Theorem 2</span></div>
tabs_b.html | T2:fermat | then $n \nmid a$ because $1 &lt; a &lt; n$, and Theorem 2 would give $a^{n - 1} \equiv 1$. If the result is
tabs_b.html | T2:fermat | $560 = 2 \cdot 280 = 10 \cdot 56 = 16 \cdot 35$. By Theorem 2, $a^2 \equiv 1 \pmod 3$, $a^{10} \equiv 1 \pmod{11}$
tabs_b.html | E4.T7 S4:primes | $a^{560} - 1$, and then their product $561$ divides it (Sheet 4, Theorem 7). Hence $a^{560} \equiv 1 \pmod{561}$ for every
tabs_b.html | S9:rsa | undoes itself <span class="beyond-badge">preview of Sheet 9</span></h3>
tabs_b.html | S5:inv S6:phi | 55 = 5 \cdot 11$: the modulus of the toy key from Sheets 5 and 6. $\varphi(55) = 40$. $e = 7$: the public exponent.
tabs_b.html | S5:inv | <p>Sheet 5 found $d = 23$ as the inverse of $e = 7$ modulo
tabs_b.html | T5:reduce | is congruent to $1$ modulo $\varphi(55) = 40$. By Theorem 5, $m^{161} \equiv m^1 = m \pmod{55}$. Decryption
tabs_b.html | T5:reduce S9:rsa | style="margin-bottom:0;">$18^{23} \equiv 2 \pmod{55}$: the message is back. Theorem 5 predicted it without any of the arithmetic. Sheet 9 builds the whole system: how the key is chosen,
tabs_b.html | T2:fermat | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 2</span>
tabs_b.html | T2:fermat | <li>By Theorem 2, $2^{18} \equiv 1 \pmod{19}$.</li>
tabs_b.html | T3:ap | style="background:rgba(221,162,94,0.18); color:#8B6914;">Theorem 3</span>
tabs_b.html | T3:ap | <li>By Theorem 3, $5^{-1} \equiv 5^{11} \pmod{13}$.</li>
tabs_b.html | S5:inv | style="margin-bottom:0;">$5^{-1} \equiv 8 \pmod{13}$. Sheet 5's extended Euclidean algorithm gives the same class:
tabs_b.html | B3:o | <a href="#" onclick="goTab('t3'); return false;">tab 3</a> found.</p></div>
tabs_b.html | T4:euler | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 4</span>
tabs_b.html | E6.T4 S6:phi | = 3 \cdot 5$, so $\varphi(15) = 2 \cdot 4 = 8$ (Sheet 6, Theorem 4). Wanted: $7^8$, $2^8$ and $3^8$ modulo $15$.</div>
tabs_b.html | T4:euler T7:ordphi | style="margin-bottom:0;">$7^8 \equiv 1$ and $2^8 \equiv 1 \pmod{15}$, as Theorem 4 says. Both units already reach $1$ at the exponent $4$: each has order $4$, a divisor of $8$ (Theorem 7). For $a = 3$ the theorem makes no claim, and $3^8
tabs_b.html | T5:reduce | style="background:rgba(221,162,94,0.18); color:#8B6914;">Theorem 5</span>
tabs_b.html | E6.T5 S6:phi | 5^2$, so $\varphi(100) = 100 - 50 - 20 + 10 = 40$ (Sheet 6, Theorem 5).</li>
tabs_b.html | T5:reduce | <li>$2026 = 50 \cdot 40 + 26$, so by Theorem 5, $7^{2026} \equiv 7^{26} \pmod{100}$.</li>
tabs_b.html | T5:reduce | <p>Find the last digit of $2^{222}$, and explain why Theorem 5 cannot be used.</p>
tabs_b.html | T4:euler T5:reduce | <li>$2$ is not a unit modulo $10$, so Theorems 4 and 5 make no claim about it. Every power of $2$ is even,
tabs_b.html | T7:ordphi | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 7</span>
tabs_b.html | T7:ordphi | <li>By Theorem 7, each order divides $16$. The divisors of $16$ are
tabs_b.html | T6:orddiv T8:period | style="background:rgba(221,162,94,0.18); color:#8B6914;">Theorems 6 and 8</span>
tabs_b.html | T6:orddiv | <li>(a) By Theorem 6, $2^k \equiv 1$ exactly when $8 \mid k$. So $k =
tabs_b.html | T8:period | <li>(b) $8 = 2^3$. By Theorem 8, $2^k \equiv 2^3$ exactly when $k \equiv 3 \pmod
tabs_b.html | T8:period | <li>(c) By Theorem 8, the powers of $2$ take only the eight values $2^1,
tabs_b.html | T5:reduce T9:cost | style="background:rgba(66,38,13,0.10); color:#8B5E3C;">Theorems 5 and 9</span>
tabs_b.html | T5:reduce | <li>$\varphi(37) = 36$ and $1000 = 27 \cdot 36 + 28$, so by Theorem 5, $11^{1000} \equiv 11^{28} \pmod{37}$.</li>
tabs_b.html | T9:cost | was $4$ squarings and $2$ more multiplications, as Theorem 9 counts.</p></div>
tabs_b.html | T2:fermat | style="background:rgba(33,68,43,0.12); color:var(--green-dark);">Theorem 2 as a test</span>
tabs_b.html | T2:fermat | style="margin-bottom:0;">$2^{220} \equiv 16 \pmod{221}$. If $221$ were prime, Theorem 2 would give $1$. So $221$ is composite. The test
tabs_b.html | T5:reduce | style="background:rgba(221,162,94,0.18); color:#8B6914;">Theorem 5 in use</span>
tabs_b.html | B4:p | <a href="#" onclick="goTab('t4'); return false;">tab 4</a>: $n = 55$, $e = 7$, $d = 23$. Encrypt the message
tabs_b.html | T5:reduce | 4 \cdot 40 + 1$, so $161 \equiv 1 \pmod{40}$. By Theorem 5, $(3^7)^{23} = 3^{161} \equiv 3^1 \pmod{55}$.</li>
tabs_b.html | T5:reduce S9:rsa | decryption are each one use of square and multiply, and Theorem 5 is the reason the second undoes the first. This is a toy with a two-digit modulus. Sheet 9 builds the full system.</p></div>
tabs_b.html | T2:fermat T4:euler T6:orddiv | exponent that returns $1$: $p - 1$ for a prime (Theorem 2), $\varphi(n)$ in general (Theorem 4), or the order itself when you know it (Theorem 6). Reduce the exponent by that number, and compute
practice.html | S8:crt | <p><strong>Sheet 8: the Chinese Remainder Theorem.</strong> This sheet worked with one modulus at a time. Sheet 8 splits a modulus into coprime parts: a number modulo
practice.html | S6:phi | rule $\varphi(mn) = \varphi(m)\,\varphi(n)$ that Sheet 6 used, and it often shortens a computation with large
practice.html | S9:rsa | <p style="margin-bottom:0;">Then comes RSA (Sheet 9). Its keys are built from $\varphi(pq) = (p - 1)(q
practice.html | B4:p S9:rsa S10:prob | the reason decryption works is Euler's theorem, as tab 4 previewed. Sheet 9 also covers the messages that share a factor with $n$, which this sheet left out. Sheet 10 is a side branch on probability in cryptography.</p>
fc_data.txt | T1:rearr | fer ||| The rearrangement (Theorem 1) ||| <strong>Multiplying every unit modulo $n$ by
fc_data.txt | E5.T3 S5:inv | u_j$ and $\gcd(a, n) = 1$, then $u_i \equiv u_j$ (Sheet 5, Theorem 3).
fc_data.txt | T2:fermat | fer ||| Fermat's little theorem (Theorem 2) ||| <strong>If $p$ is prime and $p \nmid a$, then
fc_data.txt | T1:rearr | ways.</strong> The product is $a^{p - 1} P$, and by Theorem 1 it is congruent to $P = 1 \cdot 2 \cdots (p - 1)$.
fc_data.txt | E5.T3 S5:inv | it is a unit.</strong> A unit can be cancelled (Sheet 5, Theorem 3).
fc_data.txt | T3:ap | $a^p$ modulo a prime $p$, for every integer $a$ (Theorem 3) ||| <strong>$a^p \equiv a \pmod p$.</strong> There
fc_data.txt | S5:inv | compute $a^{p - 2}$.</strong> The first two are from Sheet 5 and work for every modulus. The third needs a prime
fc_data.txt | T4:euler | eul ||| Euler's theorem (Theorem 4) ||| <strong>If $\gcd(a, n) = 1$, then $a^{\varphi(n)}
fc_data.txt | T5:reduce | eul ||| The rule for exponents (Theorem 5) ||| <strong>If $\gcd(a, n) = 1$ and $e \equiv f
fc_data.txt | T6:orddiv | For which exponents $k$ is $a^k \equiv 1 \pmod n$ (Theorem 6)? ||| <strong>Exactly when $\operatorname{ord}_n(a)$
fc_data.txt | T6:orddiv | ord ||| The main idea in the proof of Theorem 6 ||| <strong>Divide $k$ by the order $d$: $k = qd
fc_data.txt | T7:ordphi | ord ||| The order and $\varphi(n)$ (Theorem 7) ||| <strong>The order of every unit divides $\varphi(n)$.</strong>
fc_data.txt | T8:period | ord ||| When is $a^i \equiv a^j \pmod n$ (Theorem 8)? ||| <strong>Exactly when $i \equiv j \pmod d$,
fc_data.txt | T9:cost | pow ||| The cost of square and multiply (Theorem 9) ||| <strong>$(b - 1) + (s - 1)$ multiplications</strong>,
fc_data.txt | E1.T6 S1:mod | <strong>Congruent numbers can replace each other in a product (Sheet 1, Theorem 6).</strong> So every number stays below $n$.
fc_data.txt | T2:fermat | <strong>$91$ is composite.</strong> A prime would give $1$ (Theorem 2). Indeed $91 = 7 \cdot 13$.
fc_data.txt | T5:reduce | \pmod{\varphi(n)}$, so $m^{ed} \equiv m^1 \pmod n$ (Theorem 5).</strong> Toy key: $2 \to 18 \to 2$.
content_data.py | T1:rearr | "exp": r"Theorem 1: the results are the units again, each exactly once.
content_data.py | E5.T3 S5:inv | of units is a unit, and a unit can be cancelled (Sheet 5, Theorem 3). $P$ is not smaller than $p$ in general: for $p
content_data.py | E5.T9 S5:inv | $720 = 102 \cdot 7 + 6$, as Wilson's theorem says (Sheet 5, Theorem 9). And cancelling is not allowed for every nonzero
content_data.py | T3:ap | "exp": r"Theorem 3: $a^p \equiv a \pmod p$ for every integer $a$. The
content_data.py | T4:euler | "exp": r"Theorem 4 is a statement about units. Modulo $10$, where $\varphi(10)
content_data.py | T5:reduce | "exp": r"Theorem 5: for a unit, exponents that are congruent modulo
content_data.py | T6:orddiv | "exp": r"Theorem 6: $a^k \equiv 1$ exactly when $d \mid k$. Modulo
content_data.py | T3:ap | {"q": r"Theorem 3 gives the inverse of $2$ modulo $11$ as a power
content_data.py | T3:ap | power $2^{11} \equiv 2$ is the first statement of Theorem 3. The value $5$ fails the check: $2 \cdot 5 = 10$,
content_data.py | T5:reduce | $\varphi(10) = 4$. Since $1234 = 308 \cdot 4 + 2$, Theorem 5 gives $3^{1234} \equiv 3^2 = 9 \pmod{10}$. The answer
content_data.py | T8:period | "exp": r"Theorem 8: $a^i \equiv a^j$ exactly when $i \equiv j \pmod
content_data.py | T9:cost | 7$ binary digits and $s = 3$ of them are $1$. By Theorem 9 the count is $(7 - 1) + (3 - 1) = 8$: six squarings
content_data.py | T9:cost | number $12 = 2 \cdot 7 - 2$ is the upper bound in Theorem 9, which is reached only when every binary digit is
content_data.py | T2:fermat | r"$11$ is prime, so $2^{10} \equiv 1 \pmod{11}$ (Theorem 2). Since $50 = 5 \cdot 10$, $2^{50} = (2^{10})^5
content_data.py | T2:fermat | "sol": r"$3^6 \equiv 1 \pmod 7$ (Theorem 2), and $32 = 5 \cdot 6 + 2$. So $3^{32} \equiv 3^2
content_data.py | T2:fermat | "sol": r"$5^{12} \equiv 1 \pmod{13}$ (Theorem 2), and $123 = 10 \cdot 12 + 3$. So $5^{123} \equiv
content_data.py | T3:ap | "q": r"Theorem 3 gives $4^{-1} \equiv 4^9 \pmod{11}$. Enter this
content_data.py | T5:reduce | \cdot 4 + 2$, $3^{42} \equiv 3^2 = 9 \pmod{10}$ (Theorem 5)."},
content_data.py | T3:ap | "sol": r"$13$ is prime, so this is Theorem 3. It needs no condition on $a$: for a multiple of
content_data.py | T8:period | "sol": r"By Theorem 8 the exponent can be reduced modulo the order: $102
content_data.py | T7:ordphi | "sol": r"By Theorem 7 every order modulo $13$ divides $\varphi(13) = 12$,
content_data.py | T9:cost | 4 + 2 + 1 = 10111_2$, so $b = 5$ and $s = 4$. By Theorem 9 the count is $(5 - 1) + (4 - 1) = 7$. The direct
content_data.py | B4:p | "q": r"The worked example in tab 4 found $3^8 \equiv 61 \pmod{100}$. What is $3^{16}
content_data.py | T5:reduce | = 1$ and $7 \cdot 23 = 161 \equiv 1 \pmod{40}$, Theorem 5 gives $41^{23} \equiv 6^{161} \equiv 6 \pmod{55}$."},
content_data.py | E5.T3 S5:inv | n$, and so $u_i = u_j$.", "Cancel the unit $a$ (Sheet 5, Theorem 3). Both numbers lie from $1$ to $n - 1$."],
content_data.py | E5.T7 S5:inv | $a$ is a unit.", "$p$ is prime and $p \\nmid a$ (Sheet 5, Theorem 7)."],
content_data.py | T1:rearr | congruent to $1, 2, \ldots, p - 1$ in some order.", "Theorem 1, the rearrangement."],
content_data.py | E5.T3 S5:inv | 1} \equiv 1 \pmod p$.", "A unit can be cancelled (Sheet 5, Theorem 3)."],
content_data.py | T4:euler | [r"$a^{\varphi(n)} \equiv 1 \pmod n$.", "Euler's theorem (Theorem 4), since $\\gcd(a, n) = 1$."],
content_data.py | E1.T6 S1:mod | \pmod n$.", "Raise both sides to the power $t$ (Sheet 1, Theorem 6)."],
content_data.py | E1.T2 S1:mod | with $0 \le r &lt; d$.", "The division algorithm (Sheet 1, Theorem 2)."],
content_data.py | E5.T3 S5:inv | units, so it is a unit, and a unit can be cancelled (Sheet 5, Theorem 3)."],
content_data.py | T6:orddiv | [r"By Theorem 6, $a^{i - j} \equiv 1$ exactly when $d \mid (i - j)$.", "Theorem 6 with the exponent $k = i - j$."],
content_data.py | S1:mod | \equiv j \pmod d$.", "The definition of congruence (Sheet 1)."],
content_data.py | T1:rearr | ["t1", r"State Theorem 1 and explain why multiplying the units by a unit
content_data.py | T5:reduce S1:mod | ["t2", r"Reduce an exponent modulo $\varphi(n)$ (Theorem 5), and explain why Sheet 1's example modulo $3$ does not contradict it."],
app.js | T1:rearr | class="ok">Each unit appears exactly once</span> (Theorem 1), so the product of the bottom row is congruent
app.js | T1:rearr | different ' + plural(distinct, 'value', 'values') + '. Theorem 1 needs ' + nw('gcd(a, n) = 1') + '.';
app.js | T4:euler | nw('φ(' + n + ') = ' + f) + '. Euler\'s theorem (Theorem 4) says that the cell ' + nw('k = ' + f) + ', outlined
app.js | B3:o | nw('k = ' + d) + ', and ' + d + ' divides ' + f + '. Tab 3 explains why.')
app.js | T5:reduce | After ' + nw('k = ' + f) + ' the row starts over (Theorem 5).' : '');
app.js | T7:ordphi | one divides ') + nw('φ(' + n + ') = ' + f) + ' (Theorem 7). ';
app.js | T2:fermat | ')</span><br>The result is not 1. If ' + fmt(n) + ' were prime, Theorem 2 would give 1, so <span class="ok">' + fmt(n) + '
app.js | T2:fermat | ' divides it, so ' + fmt(n) + ' is prime, and by Theorem 2 it passes for every base from 1 to ' + fmt(n - 1)
app.js | T5:reduce | f) + ', so reduce the exponent modulo ' + f + ' (Theorem 5): ' + nw(e + ' = ' + q + ' · ' + f + ' + ' + r)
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
    rest = re.sub(r'fc-title">Theorem \d:|proof-head">Proof of Theorem \d|\|\|\| Theorem \d:|"ref": "tab \d"|# Sheet 7 data', ' ', rest)     # headings, flashcard titles and quiz tags have their own checks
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
FC_THM = {1: 'The rearrangement (Theorem 1)', 2: "Fermat's little theorem (Theorem 2)", 3: '$a^p$ modulo a prime $p$, for every integer $a$ (Theorem 3)', 4: "Euler's theorem (Theorem 4)", 5: 'The rule for exponents (Theorem 5)',
          7: 'The order and $\\varphi(n)$ (Theorem 7)', 9: 'The cost of square and multiply (Theorem 9)'}
A(all(('||| %s |||' % t) in fc for t in FC_THM.values()), 'the theorem flashcards carry the numbers of their theorems')
# other sheets' facts quoted without a theorem number: the words are in that sheet (checked when its source sits beside this folder)
EXT_WORDS = {'1': ["The correct rule for shrinking exponents is Euler's theorem, in Sheet 7."], '5': ['Method 1: scan the row', 'Method 2: the extended Euclidean algorithm', 'Method 3, later.']}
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
        pat = 'fc-title">Theorem %s: %s' % (num, title) if kind == 'T' else "switchTab('t%s', this)\">%s %s<" % (num, num, title)
        A(pat in other, 'Sheet %s still has %s %s titled "%s"' % (sh, {'T': 'Theorem', 'B': 'tab'}[kind], num, title))


# ───────── 10f. dated facts and sources, as read for this build (2026-12-15); each is on the educator review list ─────────
said(tabs_a, 'The theorem is named after Pierre de Fermat, who stated it in a letter in 1640.')
said(tabs_a, 'The theorem is named after Leonhard Euler, who published it in 1763.')
said(tabs_b, 'Such numbers are called Carmichael numbers, and $561$ is the smallest.')
said(tabs_b, 'The prime tests used in practice add one more check to each round, and no composite number passes that stronger test for every base.')
said(tabs_b, 'RSA (Sheet 9) works with exponents that have hundreds of digits')
said(tabs_b, 'a common size for an RSA modulus today')
said(tabs_b, '<strong>Every prime has one.</strong> For every prime $p$ there is a unit of order $p - 1$. <span class="status-pill later">stated, not proved here</span> The proof needs tools beyond this series.')

# ───────── 11. cross-references ─────────
SHEET_THEOREMS = {1: 6, 2: 6, 3: 7, 4: 9, 5: 9, 6: 9}         # how many theorems Sheets 1 to 6 have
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
A('SHEET 7 OF 10' in body_top and body_top.count('class="rm-chip') == 10 and body_top.count('rm-chip here') == 1 and '<span class="rm-chip here"><b>7</b>' in body_top, 'the header says Sheet 7 of 10 and the roadmap has ten chips, with chip 7 marked')
A('<strong>Sheet 8: the Chinese Remainder Theorem.</strong>' in practice, 'the next sheet is named in "What comes next"')
# the label above each worked example names the theorem its solution uses
EX_LABEL = {1: 'Theorem 2', 2: 'Theorem 3', 3: 'Theorem 4', 4: 'Theorem 5', 5: 'When the theorems do not apply', 6: 'Theorem 7', 7: 'Theorems 6 and 8', 8: 'Theorems 5 and 9', 9: 'Theorem 2 as a test', 10: 'Theorem 5 in use'}
for blk in re.split(r'(?=<h3>Example \d+:)', tabs_b)[1:]:
    n_ = int(re.match(r'<h3>Example (\d+):', blk).group(1)); lab = re.search(r'<span class="step-label"[^>]*>([^<]*)</span>', blk).group(1)
    body_ = blk[blk.index('solution-body'):]
    A(lab == EX_LABEL.get(n_) and all(('Theorem %s' % t_) in body_ for t_ in re.findall(r'\d', lab if lab.startswith('Theorem') else '')), 'Example %d is labelled "%s" and its solution names that theorem' % (n_, lab))
# a status pill next to each theorem: "proved below" sits right above its proof; the two stated facts are marked as not proved
for name, s_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b)):
    for blk in re.split(r'(?=<div class="fc-title">Theorem \d:)', s_)[1:]:
        n_ = int(re.match(r'<div class="fc-title">Theorem (\d):', blk).group(1))
        pill = re.search(r'status-pill \w+">([^<]*)<', blk[:400])
        nxt = re.search(r'proof-head">Proof of Theorem (\d)', blk)
        A(pill and pill.group(1) == 'proved below' and nxt and int(nxt.group(1)) == n_, '%s: Theorem %d is marked "proved below" and its proof is the next proof on the page' % (name, n_))
A(tabs_b.count('status-pill later">stated, not proved here<') == 2 and tabs_b.count('status-pill proved">follows from Theorem 2<') == 1, 'the two facts stated without proof and the Fermat test are marked as such')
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
KIT_COUNTS = {'keys': 30,
              'key rows': 77,
              'key notes': 7,
              'keys left as sentences': 4,
              'links': 74,
              'links to other sheets': 28,
              'citations left as text': 30,
              'statements stored': 12,
              'chains stacked': 5}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=7)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))

# ───────── 12. reviewed numbers: nothing with a number in it changes without a new reading ─────────
# Sections 1 to 11 test what can be computed. What is left (a general statement such as n >= 2, a number in running
# text, a quiz distractor) was read by a person. This section records, unit by unit, a fingerprint of every statement
# and every plain-text number, in reviewed_numbers.txt. If a unit's fingerprint changes, the check fails and names the
# unit: reread it, then run "python3 -B verify.py --pin" to record the new state. NT7_NO_PINS=1 skips this section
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
elif not os.environ.get('NT7_NO_PINS'):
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
