#!/usr/bin/env python3
"""Check the mathematics in Number Theory 5: Modular Inverses and Prime Moduli.

0. The generated parts (body_top.html, tabs_a.html, tabs_b.html) match what build_parts.py makes from the templates.
1. Structured data: every drill answer is recomputed from its numbers (inverses by brute force); proof-builder
   orders are exactly the orders the dependency tables below allow.
2. Scanner: every statement inside $...$ anywhere in the sheet is read. Each side of a chain that is purely numeric is
   evaluated, and the numeric sides must agree: 3 \\cdot 5 = 15 \\equiv 1 \\pmod 7, 17^{-1} \\equiv -7 \\equiv 53 \\pmod{60},
   2 \\div 3 \\equiv 3 \\pmod 7, 265 \\bmod 60 = 25, \\varphi(12) = 4, 10! = 3628800, \\gcd(17, 60) = 1, 4 \\nmid 6.
   Inside a congruence, a^{-1} is the inverse found by brute force, a \\div b is a times the inverse of b, and a chain
   of "=" inside one side is checked as ordinary arithmetic. A statement with a^{-1} or \\div and no \\pmod takes its
   modulus from the nearest "modulo $n$" in the same unit of text, and fails when there is none.
   A purely numeric statement the scanner cannot read is reported, so nothing numeric is skipped silently.
3. Division lines: every printed line A = q(B) + r has 0 <= r < B, and the lines of one Euclid run chain correctly.
4. Tables: the row tables, multiplication tables, the unit table, the extended Euclidean tables, the cipher tables
   and the table of unit counts are rebuilt cell by cell.
5. Lists: every list of three or more numbers is recognised (the units or zero divisors modulo n, the solutions of
   a congruence, the square roots of 1, the squares in order, equally spaced numbers, a list named in the reviewed
   set) or reported.
6. Sentences that call a class a unit or a zero divisor, or say that an inverse exists or does not; quiz keys;
   theorems and stated facts by brute force; cheat-sheet figure labels; sentences tied to computed values;
   label numbering; numbered references; cross-references; fingerprints of every unit.
Usage: python3 -B verify.py            (exit code 1 on any failure)
       python3 -B verify.py --leftover  (also list the statements with numbers that no check evaluates)
       python3 -B verify.py --pin       (record the fingerprints after a full reading)
Set NT5_SKIP_SYNC=1 to skip step 0 (used by the planted-error tests, which change the generated parts on purpose).
NT5_FAST=1 skips the brute-force theorem checks, NT5_NO_PINS=1 skips the fingerprints."""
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

# ───────── number helpers (written separately from nt5.py and from the page's JavaScript; brute force wherever it is cheap) ─────────
def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))
PRIMES = [n for n in range(2, 2000) if is_prime(n)]
def inv(a, n):
    """The inverse of a modulo n from 0 to n - 1, by trying every class; None when there is none."""
    if n < 1:
        return None
    for x in range(n):
        if (a * x - 1) % n == 0:
            return x
    return None
def units(n):
    return [a for a in range(1, n) if inv(a, n) is not None]
def zdivs(n):
    return [a for a in range(1, n) if any((a * b) % n == 0 for b in range(1, n))]
def partner(a, n):
    return next((b for b in range(1, n) if (a * b) % n == 0), None)
def sols(a, b, n):
    return [x for x in range(n) if (a * x - b) % n == 0]
def sqrt1(n):
    return [x for x in range(n) if (x * x - 1) % n == 0]
def factmod(n):
    return math.factorial(n - 1) % n
def euclid(a, b):
    out = []
    while b:
        out.append((a, b, a // b, a % b)); a, b = b, a % b
    return out
def xrows(a, b):
    rows = [[0, a, None, 1, 0], [1, b, None, 0, 1]]
    while rows[-1][1] != 0:
        p, c = rows[-2], rows[-1]; q = p[1] // c[1]; c[2] = q
        rows.append([c[0] + 1, p[1] - q * c[1], None, p[3] - q * c[3], p[4] - q * c[4]])
    return [tuple(r) for r in rows]
def sep(n):
    s = '{:,}'.format(abs(n)).replace(',', '{,}') if abs(n) >= 10000 else str(abs(n))
    return ('-' if n < 0 else '') + s
LET = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def enc(a, b, w):
    return ''.join(LET[(a * LET.index(ch) + b) % 26] for ch in w)
J = lambda L: ', '.join(map(str, L))

# ───────── 0. generated parts are up to date ─────────
if not os.environ.get('NT5_SKIP_SYNC'):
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
def prod_line(a, x, n):
    """$a \\cdot x = ax = q \\cdot n + r$ as the solutions print it (the + r is left off when r = 0)."""
    p = a * x; q, r = divmod(p, n)
    return '$%d \\cdot %d = %d = %d \\cdot %d%s$' % (a, x, p, q, n, ' + %d' % r if r else '')
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k, typ, q, sol = d['kind'], d['type'], d['q'], d['sol']
    A(typ in ('num', 'pair', 'tf') and (typ != 'tf' or isinstance(d['ans'], bool)) and (typ != 'pair' or (len(d['ans']) == 2 and len(d['labels']) == 2)), lab + ': type and answer shape')
    A(typ == 'tf' or k in C.DRILL_HINT, lab + ': a hint exists for this kind')
    ver = VERIFIED_DRILL.setdefault(i + 1, set())
    if k == 'inv':
        a, n = d['a'], d['n']; x = inv(a, n)
        A(typ == 'num' and x is not None and d['ans'] == x and q == 'What is $%d^{-1}$ modulo $%d$?' % (a, n), lab)
        A(prod_line(a, x, n) in sol and 'so $%d^{-1} = %d$' % (a, x) in sol, lab + ': the solution prints the product and the inverse')
        ver.update([a, n, x])
    elif k == 'hasinv':
        a, n = d['a'], d['n']
        A(typ == 'tf' and d['ans'] == (inv(a, n) is not None) and q == 'The class $%d$ has an inverse modulo $%d$.' % (a, n), lab)
        A('$\\gcd(%d, %d) = %d$' % (a, n, g(a, n)) in sol, lab + ': the solution prints the GCD')
        if inv(a, n) is not None:
            A(prod_line(a, inv(a, n), n) in sol, lab + ': the solution prints the inverse')
        ver.update([a, n, g(a, n)])
    elif k == 'lincong':
        a, b, n = d['a'], d['b'], d['n']; S = sols(a, b, n)
        A(typ == 'num' and len(S) == 1 and d['ans'] == S[0] and q.startswith('Solve $%dx \\equiv %d \\pmod{%d}$' % (a, b, n)), lab)
        A('$%d^{-1} = %d$' % (a, inv(a, n)) in sol and prod_line(a, S[0], n) in sol, lab + ': the solution prints the inverse and the check')
        ver.update([a, b, n, S[0], inv(a, n)])
    elif k == 'gsol':
        a, b, n = d['a'], d['b'], d['n']; S = sols(a, b, n)
        A(typ == 'pair' and d['ans'] == [g(a, n), len(S)] and 'For $%dx \\equiv %d \\pmod{%d}$' % (a, b, n) in q, lab)
        A('$g = %d$' % g(a, n) in sol and 'exactly $%d$ solutions' % len(S) in sol and 'the solutions are $%d$ and $%d$' % tuple(S) in sol, lab + ': the solution prints g, the count and the solutions')
        ver.update([a, b, n, g(a, n), len(S)] + S)
    elif k == 'nsol':
        a, b, n = d['a'], d['b'], d['n']; S = sols(a, b, n)
        A(typ == 'num' and d['ans'] == len(S) and q == 'How many solutions modulo $%d$ does $%dx \\equiv %d \\pmod{%d}$ have?' % (n, a, b, n), lab)
        A('$g = \\gcd(%d, %d) = %d$' % (a, n, g(a, n)) in sol and (('$%d \\mid %d$' % (g(a, n), b) in sol and 'exactly $%d$ solutions' % len(S) in sol and 'They are $x \\equiv %s$' % J(S) in sol) if S else '$%d \\nmid %d$' % (g(a, n), b) in sol), lab + ': the solution prints the GCD and the solutions')
        ver.update([a, b, n, g(a, n), len(S)] + S)
    elif k == 'units':
        n = d['n']; U = units(n)
        A(typ == 'num' and d['ans'] == len(U) and q == 'How many units are there modulo $%d$?' % n and '$%s$' % J(U) in sol and '$\\varphi(%d) = %d$' % (n, len(U)) in sol, lab)
        ver.update([n, len(U)] + U)
    elif k == 'zd':
        a, n = d['a'], d['n']; b = partner(a, n)
        A(typ == 'tf' and d['ans'] == (b is not None) and q == 'The class $%d$ is a zero divisor modulo $%d$.' % (a, n), lab)
        A('$\\gcd(%d, %d) = %d' % (a, n, g(a, n)) in sol and (b is None or '$%d \\cdot %d = %d \\equiv 0 \\pmod{%d}$' % (a, b, a * b, n) in sol), lab + ': the solution prints the GCD and a witness')
        ver.update([a, n, g(a, n)] + ([b, a * b] if b else []))
    elif k == 'partner':
        a, n = d['a'], d['n']; b = partner(a, n)
        A(typ == 'num' and b is not None and d['ans'] == b and q == 'What is the smallest $b$ from $1$ to $%d$ with $%db \\equiv 0 \\pmod{%d}$?' % (n - 1, a, n), lab)
        A(b == n // g(a, n) and '$b = %d / %d = %d$' % (n, g(a, n), b) in sol and '$%d \\cdot %d = %d = %d \\cdot %d$' % (a, b, a * b, a * b // n, n) in sol, lab + ': the solution prints the partner and the product')
        ver.update([a, n, b, g(a, n), a * b, (a * b) // n])
    elif k == 'nsqrt1':
        n = d['n']; S = sqrt1(n)
        A(typ == 'num' and d['ans'] == len(S) and q == 'How many classes $x$ from $0$ to $%d$ satisfy $x^2 \\equiv 1 \\pmod{%d}$?' % (n - 1, n), lab)
        A('$%s$' % J(S) in sol, lab + ': the solution lists the square roots of 1')
        ver.update([n, len(S)] + S)
    elif k == 'sqrt1p':
        n = d['n']; S = sqrt1(n)
        A(typ == 'pair' and is_prime(n) and S == [1, n - 1] and d['ans'] == S and q == 'Find the two classes $x$ from $0$ to $%d$ with $x^2 \\equiv 1 \\pmod{%d}$.' % (n - 1, n), lab)
        A('$x \\equiv -1 \\equiv %d$' % (n - 1) in sol and '$%d^2 = %d = %d \\cdot %d + 1$' % (n - 1, (n - 1) ** 2, ((n - 1) ** 2) // n, n) in sol, lab + ': the solution prints the check')
        ver.update([n] + S)
    elif k == 'wilson':
        n = d['n']
        A(typ == 'num' and is_prime(n) and d['ans'] == factmod(n) == n - 1 and q == 'What is $%d! \\bmod %d$?' % (n - 1, n), lab)
        A('$%d! \\equiv -1 \\equiv %d \\pmod{%d}$' % (n - 1, n - 1, n) in sol, lab + ': the solution prints the congruence')
        ver.update([n, n - 1])
    elif k == 'factmod':
        n = d['n']
        A(typ == 'num' and not is_prime(n) and n > 4 and d['ans'] == factmod(n) == 0 and q == 'What is $%d! \\bmod %d$?' % (n - 1, n), lab)
        A('$%d! = %d = %d \\cdot %d$' % (n - 1, math.factorial(n - 1), math.factorial(n - 1) // n, n) in sol, lab + ': the solution prints the factorial')
        ver.update([n, n - 1, math.factorial(n - 1), math.factorial(n - 1) // n])
    elif k == 'div':
        a, b, n = d['a'], d['b'], d['n']; bi = inv(b, n); x = (a * bi) % n
        A(typ == 'num' and bi is not None and d['ans'] == x and q.startswith('Modulo $%d$, what is $%d \\div %d$?' % (n, a, b)), lab)
        A('$%d^{-1} = %d$' % (b, bi) in sol and '$%d \\div %d \\equiv %d \\cdot %d = %d \\equiv %d$' % (a, b, a, bi, a * bi, x) in sol and (b * x) % n == a, lab + ': the solution prints the inverse and the product')
        ver.update([a, b, n, bi, x, a * bi])
    elif k == 'cancel':
        c, n = d['c'], d['n']
        A(typ == 'tf' and d['ans'] == (g(c, n) == 1) and q == 'If $%dx \\equiv %dy \\pmod{%d}$, then $x \\equiv y \\pmod{%d}$.' % (c, c, n, n), lab)
        A('$\\gcd(%d, %d) = %d$' % (c, n, g(c, n)) in sol, lab + ': the solution prints the GCD')
        if g(c, n) > 1:
            x_, y_ = next((x_, y_) for x_ in range(n) for y_ in range(n) if (c * x_ - c * y_) % n == 0 and (x_ - y_) % n)
            A('$x = %d$ and $y = %d$' % (x_, y_) in sol and '$x \\equiv y \\pmod %d$' % (n // g(c, n)) in sol, lab + ': the solution prints the counterexample and the modulus that survives')
            ver.update([x_, y_, n // g(c, n)])
        ver.update([c, n, g(c, n)])
    elif k == 'selfinv':
        A(typ == 'tf' and d['ans'] is True and all(sqrt1(p) == [1, p - 1] for p in PRIMES[1:60]), lab + ': brute force for the primes from 3 to 281')
    elif k == 'affine':
        a, b, y, n = d['a'], d['b'], d['y'], d['n']; ai = inv(a, n); x = (ai * (y - b)) % n
        A(typ == 'num' and n == 26 and ai is not None and d['ans'] == x and (a * x + b) % n == y and 'The cipher $y \\equiv %dx + %d \\pmod{%d}$' % (a, b, n) in q and 'the letter %s, that is, $y = %d$' % (LET[y], y) in q, lab)
        A('$%d^{-1} = %d$' % (a, ai) in sol and prod_line(a, ai, n) in sol and '$x \\equiv %d(%d - %d) = %d \\equiv %d + %d = %d$' % (ai, y, b, ai * (y - b), ai * (y - b), -((ai * (y - b)) // n) * n, x) in sol and 'the letter %s' % LET[x] in sol, lab + ': the solution prints the inverse and the reduction')
        A('$%d \\cdot %d + %d = %d = %d \\cdot %d + %d$' % (a, x, b, a * x + b, (a * x + b) // n, n, y) in sol, lab + ': the solution checks the answer')
        ver.update([a, b, y, n, ai, x, a * ai, ai * (y - b), a * x + b])
    else:
        A(False, lab + ': unknown drill kind ' + k)
A(len(C.DRILL) == 20 and 'All 20' in practice and 'Twenty prompts' in practice, 'twenty drill items, as the drill tab says')
# proof builder: the accepted orders are exactly the orders in which every line comes after the lines it depends on
# A proof with two directions is accepted with either direction first, but not interleaved (the builder's note says
# "finish one direction before starting the other"): its spec is the two blocks and the closing lines.
DEPS = {
    'Proof 1': ([0, 1], [2, 3, 4], [5]),
    'Proof 2': {1: [0], 2: [0], 3: [0], 4: [1, 2, 3]},
    'Proof 3': {1: [0], 2: [1], 3: [2], 4: [3]},
    'Proof 4': ([0, 1], [2, 3, 4], [5]),
    'Proof 5': {1: [0], 2: [1], 3: [1], 4: [2, 3], 5: [4], 6: [5]},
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
    def phi_(m):
        v = inner(m.group(1)); return str(len(units(v))) if v and v <= 5000 else m.group(0)
    def sqrt_(m):
        v = inner(m.group(1)); return str(math.isqrt(v)) if v and math.isqrt(v) ** 2 == v else m.group(0)
    e = re.sub(r'\\varphi\(([^()]+)\)', phi_, e)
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
        '\\approx': lambda x, y: abs(x - y) <= abs(y) / 20}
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
    sides, ops = [val(s) for s in parts[0::2]], parts[1::2]
    made, ok, group = 0, True, [sides[0]]
    for op, left, right in zip(ops, sides, sides[1:]):
        if op == '=':
            group.append(right)
            continue
        nums = [s for s in group if s is not None]
        if len(nums) >= 2:
            made += 1; ok = ok and all(s == nums[0] for s in nums)
        if left is not None and right is not None:
            made += 1; ok = ok and RELF[op](left, right)
        group = [right]
    nums = [s for s in group if s is not None]
    if len(nums) >= 2:
        made += 1; ok = ok and all(s == nums[0] for s in nums)
    return ok if made else None

# A product written with exponents is read as a prime-power form, so its bases have to be primes (60 = 2^2 * 3 * 5).
POWER_PRODUCT_OK = set()
power_products = 0
def power_check(stmt, where):
    global power_products
    if '=' not in stmt or '\\mid' in stmt or '\\nmid' in stmt or '\\equiv' in stmt:
        return
    norm = re.sub(r'\s+', ' ', stmt.replace('\\cdot', '*')).strip()
    for side in REL.split(stmt)[0::2]:
        toks = [t.strip() for t in side.split('\\cdot')]
        if len(toks) < 2 or not all(re.fullmatch(r'\d+(?:\^\d|\^\{\d+\})?', t) for t in toks) or not any('^' in t for t in toks):
            continue
        power_products += 1
        bases = [int(re.match(r'\d+', t).group(0)) for t in toks]
        A(all(is_prime(b) for b in bases) or norm in POWER_PRODUCT_OK, '%s: a product with exponents has a base that is not prime  $%s$' % (where, stmt))

def prep(text):
    return re.sub(r'\$<br>\$(?==)', ' ', text)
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
A(scanned >= 300, 'the scanner evaluated %d statements (expected at least 300)' % scanned)
A(modctx_used >= 20, 'only %d congruences took their modulus from the text around them (expected at least 20)' % modctx_used)
A(power_products >= 2, 'only %d products with exponents were checked for prime bases (expected at least 2)' % power_products)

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
# Every printed line A = q(B) + r must be a division line (0 <= r < B). Within one unit, consecutive lines that chain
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
A(all_lines >= 18 and runs >= 5, 'found %d printed division lines in %d Euclid runs (expected at least 18 and 5)' % (all_lines, runs))

# ───────── 4. tables ─────────
def rows_of(table_html):
    return [re.findall(r'<td[^>]*>(.*?)</td>', r, flags=re.S) for r in re.findall(r'<tr[^>]*>(.*?)</tr>', table_html, flags=re.S)][1:]
def cells(table_html):
    """Every row as a list of (tag, class, text) for th and td."""
    return [re.findall(r'<(th|td)(?: class="([^"]*)")?[^>]*>(.*?)</\1>', r, flags=re.S) for r in re.findall(r'<tr[^>]*>(.*?)</tr>', table_html, flags=re.S)]
tables_rebuilt = 0
for label, text in UNITS:
    # 4a. one row of the times table (tab 2)
    for mm in re.finditer(r'<table class="op-table row" aria-label="the products (\d+) times x modulo (\d+)">(.*?)</table>', text, flags=re.S):
        a, n, body = int(mm.group(1)), int(mm.group(2)), mm.group(3)
        rows = cells(body)
        want_head = [('th', 'corner', '$x$')] + [('th', '', str(x)) for x in range(n)]
        want_row = [('th', 'corner', '$%d x \\bmod %d$' % (a, n))] + [('td', 'one' if (a * x) % n == 1 else ('zero' if x and (a * x) % n == 0 else ''), str((a * x) % n)) for x in range(n)]
        A(len(rows) == 2 and rows[0] == want_head and rows[1] == want_row, '%s: the row table for %d modulo %d is not the computed row' % (label, a, n))
        tables_rebuilt += 1
        ver(label).update([a, n] + list(range(n)) + [(a * x) % n for x in range(n)])
    # 4b. multiplication tables (tab 3)
    for mm in re.finditer(r'<table class="op-table mt" aria-label="multiplication modulo (\d+)">(.*?)</table>', text, flags=re.S):
        n, body = int(mm.group(1)), mm.group(2)
        rows = cells(body)
        want = [[('th', 'corner', '$\\times$')] + [('th', '', str(x)) for x in range(1, n)]]
        for a in range(1, n):
            want.append([('th', 'u' if g(a, n) == 1 else 'z', str(a))] + [('td', 'one' if (a * x) % n == 1 else ('zero' if (a * x) % n == 0 else ''), str((a * x) % n)) for x in range(1, n)])
        A(rows == want, '%s: the multiplication table modulo %d is not the computed table' % (label, n))
        tables_rebuilt += 1
        ver(label).update([n] + list(range(n)))
    # 4c. the extended Euclidean tables
    for mm in re.finditer(r'<table class="rep xt">(.*?)</table>', text, flags=re.S):
        body = mm.group(1)
        hm = re.search(r'check: \$(\d+)\\,x_k \+ (\d+)\\,y_k\$', body)
        a, b = int(hm.group(1)), int(hm.group(2))
        rows = cells(body); want = [[('th', '', '$k$'), ('th', '', '$q_k$'), ('th', '', '$r_k$'), ('th', '', '$x_k$'), ('th', '', '$y_k$'), ('th', 'chk', 'check: $%d\\,x_k + %d\\,y_k$' % (a, b))]]
        xr = xrows(a, b); last = len(xr) - 2
        for (k, r, q, x, y) in xr:
            cls = 'ans' if k == last else ('zero' if r == 0 else '')
            want.append([('td', '', '$%d$' % k), ('td', '', '$%d$' % q if q is not None else ''), ('td', '', '$%d$' % r), ('td', '', '$%d$' % x), ('td', '', '$%d$' % y), ('td', 'chk', '$%d(%d) + %d(%d) = %d$' % (a, x, b, y, r))])
            A(a * x + b * y == r, 'extended table (%d, %d): row %d is a true equation' % (a, b, k))
        got_cls = re.findall(r'<tr(?: class="([^"]*)")?>', body)
        want_cls = [''] + ['ans' if k == last else ('zero' if r == 0 else '') for (k, r, q, x, y) in xr]
        A(rows == want and got_cls == want_cls, '%s: the extended Euclidean table for (%d, %d) is not the computed table' % (label, a, b))
        A(xr[last][1] == g(a, b) and xr[-1][1] == 0, 'extended table (%d, %d) ends at the GCD and then 0' % (a, b))
        tables_rebuilt += 1
        ver(label).update([a, b] + [abs(v) for row in xr for v in row if v is not None])
    for mm in re.finditer(r'<table class="cmp">(.*?)</table>', text, flags=re.S):
        body = mm.group(1); head = re.findall(r'<th>(.*?)</th>', body)
        if head[2:3] == ['Unit or zero divisor?']:                 # 4d. the unit table of tab 3
            n = int(re.search(r'\\gcd\(a, (\d+)\)', head[1]).group(1)); rows = rows_of(body); want = []
            for a in range(1, n):
                if g(a, n) == 1:
                    x = inv(a, n); want.append(['$%d$' % a, '$1$', 'unit', '$%d \\cdot %d = %d \\equiv 1 \\pmod{%d}$' % (a, x, a * x, n)])
                else:
                    b = partner(a, n); want.append(['$%d$' % a, '$%d$' % g(a, n), 'zero divisor', '$%d \\cdot %d = %d \\equiv 0 \\pmod{%d}$' % (a, b, a * b, n)])
            A(rows == want, '%s: the unit table modulo %d is not the computed table' % (label, n))
            tables_rebuilt += 1
            ver(label).update([n] + [int(v) for r_ in want for c_ in r_ for v in re.findall(r'\d+', c_)])
        elif head[2:3] == ['$\\varphi(n)$']:                         # 4e. the table of unit counts
            rows = rows_of(body)
            for row in rows:
                n = int(row[0].strip('$')); U = units(n)
                A(row[2] == '$%d$' % len(U) and (row[1] == '$%s$' % J(U) or (n == 60 and row[1] == 'sixteen classes, from $1$ to $59$' and len(U) == 16)), '%s: the unit-count row for %d: %s' % (label, n, row[:3]))
                ver(label).update([n, len(U), n - 1] + U)
            A([int(r_[0].strip('$')) for r_ in rows] == [7, 10, 12, 15, 60], 'the unit-count table lists 7, 10, 12, 15 and 60')
            tables_rebuilt += 1
        elif head[0] == 'Letter' and head[-1] == 'Cipher letter':   # 4f. encryption table
            a, b = (int(v) for v in re.fullmatch(r'\$(\d+)x \+ (\d+)\$', head[2]).groups())
            rows = rows_of(body); word = ''.join(r_[0] for r_ in rows)
            want = [[ch, '$%d$' % LET.index(ch), '$%d$' % (a * LET.index(ch) + b), '$%d$' % ((a * LET.index(ch) + b) % 26), LET[(a * LET.index(ch) + b) % 26]] for ch in word]
            A(rows == want and head[3] == '$\\bmod 26$', '%s: the cipher table for %dx + %d on %s is not the computed table' % (label, a, b, word))
            tables_rebuilt += 1
            ver(label).update([a, b] + [int(v) for r_ in want for c_ in r_ for v in re.findall(r'\d+', c_)])
        elif head[0] == 'Cipher letter' and head[-1] == 'Letter':   # 4g. decryption table
            ai, b = (int(v) for v in re.fullmatch(r'\$(\d+)\(y - (\d+)\)\$', head[2]).groups())
            rows = rows_of(body); word = ''.join(r_[0] for r_ in rows)
            want = [[ch, '$%d$' % LET.index(ch), '$%d$' % (ai * (LET.index(ch) - b)), '$%d$' % ((ai * (LET.index(ch) - b)) % 26), LET[(ai * (LET.index(ch) - b)) % 26]] for ch in word]
            A(rows == want and head[3] == '$\\bmod 26$', '%s: the decryption table for %d(y - %d) on %s is not the computed table' % (label, ai, b, word))
            tables_rebuilt += 1
            ver(label).update([ai, b] + [int(v) for r_ in want for c_ in r_ for v in re.findall(r'-?\d+', c_)])
A(tables_rebuilt == 2 + 2 + 3 + 1 + 1 + 1 + 1, '%d tables were rebuilt (expected 11: two row tables, two multiplication tables, three extended tables, the unit table, the unit counts, two cipher tables)' % tables_rebuilt)
A(enc(7, 3, 'MOD') == 'JXY' and tabs_b.count('MOD becomes JXY') == 1 and 'MOD encrypts to JXY' in tabs_b, 'MOD encrypts to JXY under 7x + 3')
A(all(enc(7, 3, w) != enc(7, 3, w2) for w in LET for w2 in LET if w != w2) and len(set(enc(13, 3, ch) for ch in LET)) == 2, 'the cipher 7x + 3 is one to one on letters and 13x + 3 sends the alphabet to two letters')

# ───────── 5. lists of numbers ─────────
# A list of three or more plain numbers inside one $...$ is recognised as: the units or the zero divisors modulo n;
# the square roots of 1 modulo n; the squares x^2 mod n in order; one row a*x mod n of the times table; every prime
# in a range; equally spaced numbers; or a list named below with the reason it is printed. Anything else fails.
LIST_OK = {}
def LK(prefix, items, why):
    LIST_OK[(prefix, tuple(items))] = why
lists_seen, list_kinds = 0, {}
def classify(L, tail=None):
    n = len(L)
    for a in range(0, n):
        if L == [(a * x) % n for x in range(n)] and a > 0:
            return 'row of the times table'
        if L == [(a * x) % (n + 1) for x in range(1, n + 1)] and a > 0:
            return 'row of the times table'
    if L == [(x * x) % n for x in range(n)] or L == [(x * x) % (n + 1) for x in range(1, n + 1)]:
        return 'squares'
    if len(set(L)) != len(L) or L != sorted(L) or L[0] < 0 or (tail is not None and tail <= L[-1]):
        return None
    m = L[-1] + 1
    if tail is None and L == units(m):
        return 'units'
    if tail is None and L == sqrt1(m):
        return 'square roots of 1'
    if tail is None and any(L == zdivs(m_) for m_ in range(m + 1, m + 30)):
        return 'zero divisors'
    if tail is None and all(is_prime(v) for v in L) and L == [p for p in PRIMES if L[0] <= p <= L[-1]]:
        return 'primes'
    steps = {b - a for a, b in zip(L, L[1:])}
    if len(steps) == 1 and (tail is None or (tail - L[-1]) % min(steps) == 0):
        return 'spaced'
    return None
for label, text in UNITS:
    plain_u = re.sub(r'<[^>]+>', ' ', text)
    for mm in re.finditer(r'(?<!\$)\$([^$]+?)\$(?!\$)', plain_u):
        seg = mm.group(1)
        t = _html.unescape(seg).replace('{,}', '').strip()
        t = re.sub(r'^x \\equiv ', '', t)                                 # the solutions of a congruence: x \equiv 4, 9, 14 \pmod{15}
        t = re.sub(r'\s*\\pmod\s*\{?\d+\}?$', '', t)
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
        A(kind is not None, '%s: the list $%s$ is not the units, zero divisors, square roots of 1, squares, a row of products, primes in a range, or equally spaced' % (label, seg))
        if kind is not None:
            ver(label).update([abs(v) for v in L] + ([tail] if tail else []))
A(lists_seen >= 25, 'only %d lists of numbers were found (expected at least 25)' % lists_seen)

# ───────── 6. sentences that call a class a unit or a zero divisor, say an inverse exists or does not, or call a number prime ─────────
# Each sentence is read with its modulus: the one named in the sentence, or the nearest "modulo $n$" in its unit.
claims = 0
NUMS = r'\$(-?\d+)\$'
def modulus_for(plain, mm, label):
    n_ = nearest_mod(plain, mm.start(), mm.end())
    if n_ is None:
        A(False, '%s: no modulus near "%s"' % (label, mm.group(0)))
    return n_
CL_INV = re.compile(r'(?:[Tt]he class )?' + NUMS + r' has (no|an|the) inverse(?: modulo \$(\d+)\$| \$(\d+)\$)?(?![^.]*\?)')
CL_INV2 = re.compile(r'(?<!except )(?:[Tt]he class(?:es)? )?' + NUMS + r'(?:, ' + NUMS + r')?(?: and ' + NUMS + r')? (?:all )?(has|have|had) (no|an|the) inverses?(?: modulo \$(\d+)\$)?')
CL_ISINV = re.compile(r'(?<!next to )' + NUMS + r' is (an|the|not an|not the) inverse of ' + NUMS + r'(?: modulo \$(\d+)\$)?')
CL_OWN = re.compile(NUMS + r' is its own inverse')
CL_ZD = re.compile(r'(?<!except )(?:[Tt]he class )?' + NUMS + r'(?: and ' + NUMS + r')? (?:is|are) (?:a |both )?(zero divisor|unit)s?(?: modulo \$(\d+)\$)?(?: and not a (unit|zero divisor))?')
CL_PRIME = re.compile(r'(?<!than )(?<!than the )' + NUMS + r'(?: = [^$]*\$)? (?:is|are) (not )?(prime|composite)\b(?!\?)')
CL_INVOF = re.compile(r'the inverse of ' + NUMS + r'(?: modulo \$(\d+)\$)? is ' + NUMS)
# "exactly $3$ solutions", "three solutions", "no solution": tied to the nearest congruence $ax \equiv b \pmod n$ before it
CL_NSOL = re.compile(r'(?<![A-Za-z])(?:exactly \$(\d+)\$|(one|two|three|four|five|six|no)) solutions?(?! when| modulo \$n\$| of \$a| \$x_0\$)')
CONG = re.compile(r'\$(\d+)x \\equiv (-?\d+) \\pmod\{?(\d+)\}?')
WORDS = {'no': 0, 'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6}
CL_COP = re.compile(r'(?:[Tt]he others are |(?<!that )are |is )coprime to \$(\d+)\$')
for label, text in UNITS:
    plain = re.sub(r'<[^>]+>', ' ', text)
    plain = re.sub(r'\s+', ' ', plain)
    for mm in CL_INV2.finditer(plain):
        L = [int(v) for v in mm.groups()[:3] if v is not None]
        no = mm.group(5) == 'no'
        n_ = int(mm.group(6)) if mm.group(6) else modulus_for(plain, mm, label)
        if n_ is None:
            continue
        claims += 1
        ok = all((inv(a_, n_) is None) == no for a_ in L)
        A(ok, '%s: "%s" (modulo %d)' % (label, mm.group(0), n_))
        if ok:
            ver(label).update(L + [n_])
    for mm in CL_ISINV.finditer(plain):
        x_, a_ = int(mm.group(1)), int(mm.group(3))
        n_ = int(mm.group(4)) if mm.group(4) else modulus_for(plain, mm, label)
        if n_ is None:
            continue
        claims += 1
        want = not mm.group(2).startswith('not')
        ok = ((a_ * x_ - 1) % n_ == 0) == want
        A(ok, '%s: "%s" (modulo %d)' % (label, mm.group(0), n_))
        if ok:
            ver(label).update([x_, a_, n_])
    for mm in CL_OWN.finditer(plain):
        a_ = int(mm.group(1)); n_ = modulus_for(plain, mm, label)
        if n_ is None:
            continue
        claims += 1
        A((a_ * a_ - 1) % n_ == 0, '%s: "%s" (modulo %d)' % (label, mm.group(0), n_))
        ver(label).update([a_, n_])
    for mm in CL_ZD.finditer(plain):
        L = [int(v) for v in mm.groups()[:2] if v is not None]
        kind = mm.group(3)
        n_ = int(mm.group(4)) if mm.group(4) else modulus_for(plain, mm, label)
        if n_ is None:
            continue
        claims += 1
        ok = all((a_ % n_ != 0) and ((g(a_, n_) == 1) == (kind == 'unit')) for a_ in L)
        A(ok, '%s: "%s" (modulo %d)' % (label, mm.group(0), n_))
        if ok:
            ver(label).update(L + [n_])
    for mm in CL_PRIME.finditer(plain):
        n_ = int(mm.group(1)); want = (mm.group(3) == 'prime') != (mm.group(2) is not None)
        claims += 1
        A(is_prime(n_) == want, '%s: "%s"' % (label, mm.group(0)))
        if is_prime(n_) == want:
            ver(label).add(n_)
    for mm in CL_INVOF.finditer(plain):
        a_, b_ = int(mm.group(1)), int(mm.group(3))
        n_ = int(mm.group(2)) if mm.group(2) else modulus_for(plain, mm, label)
        if n_ is None:
            continue
        claims += 1
        A(inv(a_, n_) == b_ % n_, '%s: "%s" (modulo %d)' % (label, mm.group(0), n_))
        ver(label).update([a_, b_, n_])
    for mm in (() if label.startswith(('qa ', 'qb ')) else CL_NSOL.finditer(plain)):   # quiz distractors are wrong on purpose (section 7)
        cg = [c for c in CONG.finditer(plain, 0, mm.start()) if mm.start() - c.end() < 400]
        if not cg:
            continue
        c = cg[-1]
        a_, b_, n_ = int(c.group(1)), int(c.group(2)), int(c.group(3))
        want = int(mm.group(1)) if mm.group(1) else WORDS[mm.group(2)]
        claims += 1
        A(len(sols(a_, b_, n_)) == want, '%s: "%s" for $%dx \\equiv %d \\pmod{%d}$, which has %d solution(s)' % (label, mm.group(0), a_, b_, n_, len(sols(a_, b_, n_))))
        ver(label).update([a_, b_, n_, want])
    for mm in CL_COP.finditer(plain):
        n_ = int(mm.group(1))
        before = plain[max(0, mm.start() - 120):mm.start()]
        L = [int(v) for v in re.findall(r'\$(\d+)\$', before.split('.')[-1])]
        if L:
            claims += 1
            A(all(g(a_, n_) == 1 for a_ in L), '%s: "%s" (the classes before it: %s)' % (label, mm.group(0), L))
A(claims >= 40, 'only %d sentences about units, zero divisors, inverses, primes and composites were found (expected at least 40)' % claims)

# ───────── 7. quiz keys: the option marked correct (opts[0]) is right, and every distractor is wrong ─────────
try:
    QA, QB = C.QUIZ['qa'], C.QUIZ['qb']
    def optval(o):
        mm = re.fullmatch(r'\$(?:x \\equiv )?(-?\d+)\$', o)
        return int(mm.group(1)) if mm else None
    def keyA(i, cond, what=''):
        A(cond, 'Quiz A %d key %s' % (i, what))
    def key(i, cond, what=''):
        A(cond, 'Quiz B %d key %s' % (i, what))
    def distinct(opts):
        return len(set(opts)) == len(opts)
    # Quiz A is conceptual. What can be computed about each question and its explanation is computed here.
    keyA(1, 'ax \\equiv 1' in QA[0]['opts'][0] and 'a + x \\equiv 0' in QA[0]['opts'][1] and 'ax \\equiv 0' in QA[0]['opts'][2] and inv(2, 7) == 4 and 2 * 4 == 8 and 8 % 7 == 1
         and 'modulo $7$ the inverse of $2$ is $4$, because $2 \\cdot 4 = 8 \\equiv 1$' in QA[0]['exp'], '(the definition and its example)')
    keyA(2, QA[1]['opts'][0] == 'Exactly when $\\gcd(a, n) = 1$' and inv(5, 12) == 5 and not is_prime(12) and inv(4, 8) is None and 4 % 8 != 0 and inv(3, 9) is None and 3 < 9
         and all((inv(a_, n_) is not None) == (g(a_, n_) == 1) for n_ in range(2, 40) for a_ in range(n_)), '(the three wrong conditions each have a counterexample)')
    keyA(3, QA[2]['opts'][0].startswith('From B&eacute;zout') and divmod(60, 17) == (3, 9) and inv(17, 60) != 9 and '$60 = 3(17) + 9$, and $9$ is not the inverse of $17$ modulo $60$' in QA[2]['exp'],
         '(the division-algorithm distractor fails on 60 and 17)')
    keyA(4, QA[3]['opts'][0] == 'Any two inverses of $a$ modulo $n$ are congruent modulo $n$' and all((3 * v) % 7 == 1 for v in (5, 12, 19, -2)) and inv(3, 7) == 5 and 5 > 3 and inv(3, 10) == 7
         and '$5$, $12$, $19$ and $-2$ are all inverses of $3$ modulo $7$' in QA[3]['exp'] and '$3^{-1} = 5$ modulo $7$ but $3^{-1} = 7$ modulo $10$' in QA[3]['exp'], '(the examples in the explanation)')
    keyA(5, QA[4]['opts'][0] == '$\\gcd(c, n) = 1$' and (2 * 3) % 6 == (2 * 0) % 6 and 2 % 6 != 0 and 3 % 6 != 0 and g(2, 6) == 2
         and all((a_ - b_) % n_ == 0 for n_ in range(2, 30) for c_ in units(n_) for a_ in range(n_) for b_ in range(n_) if (c_ * a_ - c_ * b_) % n_ == 0), '(cancelling needs gcd(c, n) = 1; 2, 3, 0 modulo 6 is the counterexample)')
    keyA(6, QA[5]['opts'][0] == 'Exactly $g$' and all(len(sols(a_, b_, n_)) == (g(a_, n_) if b_ % g(a_, n_) == 0 else 0) for n_ in range(2, 31) for a_ in range(1, n_) for b_ in range(n_))
         and all(sols(a_, b_, n_) == [sols(a_, b_, n_)[0] + k_ * (n_ // g(a_, n_)) for k_ in range(g(a_, n_))] for n_ in range(2, 31) for a_ in range(1, n_) for b_ in range(n_) if b_ % g(a_, n_) == 0),
         '(g solutions, n/g apart, by brute force up to 30)')
    keyA(7, QA[6]['opts'][0].startswith('A class $a \\not\\equiv 0$ such that $ab \\equiv 0') and (3 * 4) % 12 == 0 and 12 % 8 != 0 and (8 * 3) % 12 == 0 and 8 * 3 == 24 and (3 * 3) % 12 != 0 and 3 * 3 == 9
         and '$8$ does not divide $12$, yet $8$ is a zero divisor modulo $12$ because $8 \\cdot 3 = 24 \\equiv 0$' in QA[6]['exp'] and '$3^2 = 9 \\not\\equiv 0 \\pmod{12}$' in QA[6]['exp'], '(8 and 3 modulo 12)')
    keyA(8, QA[7]['opts'][0] == 'Every nonzero class modulo $n$ has an inverse' and all(inv(n_ - 1, n_) == n_ - 1 for n_ in range(2, 200)) and 3 not in {(x_ * x_) % 7 for x_ in range(7)}
         and all(inv(1, n_) == 1 for n_ in range(2, 200)) and all(is_prime(n_) == (len(units(n_)) == n_ - 1) for n_ in range(2, 200)), '(n - 1 is always its own inverse; 3 is not a square modulo 7; 1 is always a unit)')
    keyA(9, QA[8]['opts'][0] == 'Only $x \\equiv 1$ and $x \\equiv -1$' and all(sqrt1(p) == [1, p - 1] for p in PRIMES[1:60]) and len(sqrt1(8)) == 4 and len(sqrt1(15)) == 4 and (2 * 2) % 7 == 4 != 1,
         '(two roots modulo an odd prime; four modulo 8 and 15; 2 squared is 4 modulo 7)')
    keyA(10, QA[9]['opts'][0] == '$(p - 1)! \\equiv -1 \\pmod p$ for every prime $p$' and math.factorial(4) == 24 and 24 % 5 == 4 == (-1) % 5 and math.factorial(5) == 120 and 120 % 6 == 0
         and all(math.factorial(p) % p == 0 for p in PRIMES[:20]) and all(factmod(p) == p - 1 for p in PRIMES[:50]), '(4! modulo 5, 5! modulo 6, p! modulo p)')
    # Quiz B
    vs = [optval(o) for o in QB[0]['opts']]
    key(1, vs[0] == inv(3, 7) == 5 and distinct(vs) and all((3 * v) % 7 != 1 for v in vs[1:]) and (3 + 4) % 7 == 0 and 3 * 2 == 6 and 3 * 6 == 18 and 18 % 7 == 4
        and '$3 \\cdot 5 = 15 = 2 \\cdot 7 + 1$' in QB[0]['exp'] and 'The products $3 \\cdot 2 = 6$ and $3 \\cdot 6 = 18 \\equiv 4$ are not $1$' in QB[0]['exp'])
    vs = [optval(o) for o in QB[1]['opts']]
    key(2, vs == [4, 3, 7, 9] and inv(4, 10) is None and all(inv(v, 10) is not None for v in vs[1:]) and g(4, 10) == 2 and (3 * 7) % 10 == 1 and 3 * 7 == 21 and (9 * 9) % 10 == 1 and 9 * 9 == 81)
    vs = [optval(o) for o in QB[2]['opts']]
    key(3, 60 * 2 + 17 * (-7) == 1 and vs[0] == inv(17, 60) == 53 == (-7) % 60 and distinct(vs) and all((17 * v) % 60 != 1 for v in vs[1:]) and 17 * 53 == 901 == 15 * 60 + 1
        and inv(60, 17) == 2 and 17 * 7 == 119 and 119 % 60 == 59 and 43 == 60 - 17 and (17 + 43) % 60 == 0 and '$17 \\cdot 7 = 119 \\equiv 59 \\pmod{60}$' in QB[2]['exp'])
    vs = [optval(o) for o in QB[3]['opts']]
    key(4, vs[0] == 25 and sols(17, 5, 60) == [25] and distinct(vs) and (53 * 5) % 60 == 25 and 53 * 5 == 265 == 4 * 60 + 25 and 17 * 25 == 425 == 7 * 60 + 5
        and (17 * 35) % 60 == 55 and 17 * 35 == 595 and (7 * 5) % 60 == 35 and 2 * 5 == 10 and 17 * 10 == 170 and 170 % 60 == 50 and 17 * 5 == 85 and 85 % 60 == 25
        and all((17 * v) % 60 != 5 for v in vs[1:]), '(25 is the one solution; the three distractors come from the sign, the wrong coefficient, and no inverse at all)')
    key(5, QB[4]['opts'][0] == '$x \\equiv 4, 9, 14 \\pmod{15}$' and sols(6, 9, 15) == [4, 9, 14] and g(6, 15) == 3 and 9 % 3 == 0 and sols(2, 3, 5) == [4] and sols(6, 9, 15) == [4 + 5 * k_ for k_ in range(3)]
        and all((6 * v) % 15 == 9 for v in (4, 9, 14)) and [6 * v for v in (4, 9, 14)] == [24, 54, 84] and (6 * 1) % 15 != 9 and not any((6 * v) % 15 == 9 for v in (1, 6, 11)))
    key(6, QB[5]['opts'][0].startswith('None, because $\\gcd(8, 20) = 4$ does not divide $6$') and sols(8, 6, 20) == [] and g(8, 20) == 4 and 6 % 4 != 0 and all((8 * x_ - 20 * y_) % 4 == 0 for x_ in range(40) for y_ in range(40))
        and 8 * 2 == 16 and 8 * 12 == 96 and 96 % 20 == 16 and 8 * 7 == 56 and 56 % 20 == 16 and 16 != 6 and not any((8 * v) % 20 == 6 for v in (2, 7, 12, 17)))
    key(7, QB[6]['opts'][0] == 'A zero divisor, because $8 \\cdot 3 = 24 \\equiv 0$' and 8 * 3 == 24 and 24 % 12 == 0 and g(8, 12) == 4 and 12 // 4 == 3 and partner(8, 12) == 3 and inv(8, 12) is None
        and 8 * 8 == 64 and 64 % 12 == 4 and 8 * 5 == 40 and 40 % 12 == 4 and all(g(a_, 12) == 1 or a_ in zdivs(12) for a_ in range(1, 12)))
    key(8, QB[7]['opts'][0] == '$1, 4, 11, 14$' and sqrt1(15) == [1, 4, 11, 14] and 4 * 4 == 16 == 15 + 1 and 11 * 11 == 121 == 8 * 15 + 1 and 14 == 15 - 1 and 15 == 3 * 5 and not is_prime(15)
        and (2 * 2) % 15 == 4 != 1 and inv(2, 15) is not None and len(units(15)) > 4)
    vs = [optval(o) for o in QB[8]['opts']]
    key(9, vs[0] == factmod(11) == 10 and distinct(vs) and is_prime(11) and 10 == (-1) % 11 and all((a_ * b_) % 11 == 1 for a_, b_ in ((2, 6), (3, 4), (5, 9), (7, 8)))
        and sorted(v for pr in ((2, 6), (3, 4), (5, 9), (7, 8)) for v in pr) == list(range(2, 10)) and all(factmod(n_) == 0 for n_ in range(5, 60) if not is_prime(n_)))
    key(10, QB[9]['opts'][0] == '$x \\equiv 15(y - 3) \\pmod{26}$' and inv(7, 26) == 15 and all((15 * ((7 * x_ + 3) % 26 - 3)) % 26 == x_ for x_ in range(26))
        and not all((7 * ((7 * x_ + 3) % 26 - 3)) % 26 == x_ for x_ in range(26)) and not all((15 * ((7 * x_ + 3) % 26) - 3) % 26 == x_ for x_ in range(26))
        and LET.index('J') == 9 and 15 * 6 == 90 == 3 * 26 + 12 and LET[12] == 'M' and enc(7, 3, 'M') == 'J' and 'Check on the letter J, which is $9$: $15 \\cdot 6 = 90 = 3 \\cdot 26 + 12$, and $12$ is M' in QB[9]['exp'])
    for qid, qs in C.QUIZ.items():
        for i, q in enumerate(qs):
            A(len(q['opts']) == 4 and distinct(q['opts']), '%s q%d has four different options' % (qid, i + 1))
except Exception as e_:
    A(False, 'the quiz key checks could not read the quiz (its format changed): %r' % (e_,))

# ───────── 8. theorems and stated facts, by brute force ─────────
# (These do not depend on the text of the sheet. NT5_FAST=1 skips them; the planted-error tests use that.)
if not os.environ.get('NT5_FAST'):
    N8 = 61
    # Theorem 1: an inverse exists exactly when gcd(a, n) = 1
    A(all((inv(a_, n_) is not None) == (g(a_, n_) == 1) for n_ in range(2, N8) for a_ in range(-n_, 2 * n_)), 'Theorem 1 up to %d' % N8)
    # Theorem 2: any two inverses are congruent
    A(all(len({x_ % n_ for x_ in range(-2 * n_, 2 * n_) if (a_ * x_) % n_ == 1}) == 1 for n_ in range(2, 41) for a_ in units(n_)), 'Theorem 2 up to 40')
    # Theorem 3: cancelling c needs gcd(c, n) = 1, and it then works; with gcd(c, n) > 1 it fails for some pair
    A(all((a_ - b_) % n_ == 0 for n_ in range(2, 31) for c_ in units(n_) for a_ in range(n_) for b_ in range(n_) if (c_ * (a_ - b_)) % n_ == 0), 'Theorem 3 (cancelling a unit) up to 30')
    A(all(any((c_ * (a_ - b_)) % n_ == 0 and (a_ - b_) % n_ != 0 for a_ in range(n_) for b_ in range(n_)) for n_ in range(2, 31) for c_ in zdivs(n_)), 'cancelling a zero divisor fails for some pair, up to 30')
    # the general cancellation law: ca = cb (mod n) gives a = b (mod n / gcd(c, n))
    A(all((a_ - b_) % (n_ // g(c_, n_)) == 0 for n_ in range(2, 31) for c_ in range(1, n_) for a_ in range(n_) for b_ in range(n_) if (c_ * (a_ - b_)) % n_ == 0), 'general cancellation modulo n/g up to 30')
    # Theorems 4 and 5: one solution when gcd(a, n) = 1; g solutions n/g apart when g | b, none otherwise
    A(all(len(sols(a_, b_, n_)) == 1 for n_ in range(2, 41) for a_ in units(n_) for b_ in range(n_)), 'Theorem 4 up to 40')
    A(all(len(sols(a_, b_, n_)) == (g(a_, n_) if b_ % g(a_, n_) == 0 else 0) for n_ in range(2, 41) for a_ in range(1, n_) for b_ in range(n_)), 'Theorem 5 (the count) up to 40')
    A(all(sols(a_, b_, n_) == [sols(a_, b_, n_)[0] + k_ * (n_ // g(a_, n_)) for k_ in range(g(a_, n_))] for n_ in range(2, 41) for a_ in range(1, n_) for b_ in range(n_) if b_ % g(a_, n_) == 0), 'Theorem 5 (the spacing) up to 40')
    A(all(sols(a_, b_, n_) == [x_ for x_ in range(n_) if x_ % (n_ // g(a_, n_)) == sols(a_ // g(a_, n_), b_ // g(a_, n_), n_ // g(a_, n_))[0]] for n_ in range(2, 41) for a_ in range(1, n_) for b_ in range(n_) if b_ % g(a_, n_) == 0),
      'Theorem 5 (the reduced congruence gives the solutions) up to 40')
    # Theorem 6: every nonzero class is a unit or a zero divisor, never both
    A(all(sorted(units(n_) + zdivs(n_)) == list(range(1, n_)) and not set(units(n_)) & set(zdivs(n_)) for n_ in range(2, N8)), 'Theorem 6 up to %d' % N8)
    A(all((a_ in zdivs(n_)) == (g(a_, n_) > 1) and (a_ not in zdivs(n_) or (a_ * (n_ // g(a_, n_))) % n_ == 0) for n_ in range(2, N8) for a_ in range(1, n_)), 'the partner n/gcd(a, n) of a zero divisor, up to %d' % N8)
    # Theorem 7: n is prime exactly when every nonzero class is a unit, exactly when there are no zero divisors
    A(all(is_prime(n_) == (len(units(n_)) == n_ - 1) == (zdivs(n_) == []) for n_ in range(2, 300)), 'Theorem 7 up to 300')
    # Theorem 8: modulo a prime, x^2 = 1 only for x = 1 and x = -1; modulo 8, 15, 12, 21 there are four square roots of 1
    A(all(sqrt1(p) == sorted({1, p - 1}) for p in PRIMES if p < 300), 'Theorem 8 up to 300')
    A([len(sqrt1(n_)) for n_ in (8, 15, 12, 21)] == [4, 4, 4, 4] and all(len(sqrt1(n_)) in (1, 2) or not is_prime(n_) for n_ in range(2, 100)), 'four square roots of 1 modulo 8, 15, 12 and 21')
    # Theorem 9 (Wilson) and its converse: (n - 1)! is -1 modulo a prime, 0 modulo a composite n > 4, and 2 modulo 4
    A(all(factmod(p) == p - 1 for p in PRIMES if p < 300) and all(factmod(n_) == 0 for n_ in range(5, 300) if not is_prime(n_)) and factmod(4) == 2, 'Wilson and its converse up to 300')
    # pairing: modulo an odd prime, every class from 2 to p - 2 has an inverse in the same range, different from itself
    A(all(all(2 <= inv(a_, p) <= p - 2 and inv(a_, p) != a_ for a_ in range(2, p - 1)) for p in PRIMES[1:40]), 'the pairing in the proof of Wilson up to the 40th prime')
    # the rules of tab 1
    A(all(inv(inv(a_, n_), n_) == a_ % n_ and inv((-a_) % n_, n_) == (-inv(a_, n_)) % n_ and inv(1, n_) == 1 and inv(n_ - 1, n_) == n_ - 1
           and all(inv((a_ * b_) % n_, n_) == (inv(a_, n_) * inv(b_, n_)) % n_ for b_ in units(n_)) for n_ in range(2, 31) for a_ in units(n_)), 'the inverse rules (inverse of an inverse, of a product, of a negative, of 1 and of n - 1) up to 30')
    # the counts of units in the table of tab 3, and the numbers the sheet quotes
    A([len(units(n_)) for n_ in (7, 10, 12, 15, 60)] == [6, 4, 4, 8, 16], 'the unit counts 6, 4, 4, 8, 16')
    A(all(len(units(p)) == p - 1 for p in PRIMES[:30]), 'phi(p) = p - 1')
    # division modulo a prime: a / b is a times the inverse of b, and b times the quotient gives back a
    A(all(((a_ * inv(b_, p)) * b_) % p == a_ for p in PRIMES[:15] for a_ in range(p) for b_ in range(1, p)), 'division modulo a prime up to the 15th prime')
    # the affine cipher: 7x + 3 is one to one on the 26 letters; 13x + 3 is not; the decryption rule undoes it
    A(len(set(enc(7, 3, ch) for ch in LET)) == 26 and len(set(enc(13, 3, ch) for ch in LET)) == 2 and all(len(set(enc(a_, 0, ch) for ch in LET)) == (26 if g(a_, 26) == 1 else 26 // g(a_, 26)) for a_ in range(1, 26)),
      'an affine cipher ax + b is one to one on letters exactly when gcd(a, 26) = 1')
    A(all((15 * ((7 * x_ + 3) % 26 - 3)) % 26 == x_ for x_ in range(26)) and inv(7, 26) == 15, 'the decryption rule x = 15(y - 3) undoes 7x + 3')
    # previews: 3^5 modulo 7 is the inverse of 3 (Fermat); the RSA toy numbers
    A(pow(3, 5, 7) == inv(3, 7) == 5 and all(pow(a_, p - 2, p) == inv(a_, p) for p in PRIMES[:15] for a_ in range(1, p)), 'a^(p - 2) is the inverse of a modulo a prime')
    A(inv(7, 40) == 23 and (5 - 1) * (11 - 1) == 40 and 7 * 23 == 161 == 4 * 40 + 1, 'the RSA preview: 7 and 23 are inverses modulo 40 = (5 - 1)(11 - 1)')

# ───────── 9. cheat-sheet figures: every label that contains a digit, figure by figure and in order, rebuilt from the numbers ─────────
MINUS, DOT, SUPM1 = '−', '·', '⁻¹'
def sg(v):
    return (MINUS + str(-v)) if v < 0 else str(v)
def xt_fig_rows(a, b):
    out = []
    for (k, r, q, x, y) in xrows(a, b):
        if r == 0:
            break
        out += [str(r), sg(x), sg(y), '%d(%s) + %d(%s) = %d' % (a, sg(x), b, sg(y), r)]
    return out
def mt_fig(n):
    return [s_ for i in range(1, n) for s_ in (str(i), str(i))] + [str((a_ * b_) % n) for a_ in range(1, n) for b_ in range(1, n)]
I37, I1760 = inv(3, 7), inv(17, 60)
S6915 = sols(6, 9, 15)
exp_fig = [
    ['3 %s x modulo 7, for x = 0 to 6' % DOT] + ['x = %d' % x for x in range(7)] + [str((3 * x) % 7) for x in range(7)]
        + ['3 %s %d = %d = %d %s 7 + 1' % (DOT, I37, 3 * I37, 3 * I37 // 7, DOT), '%d is the inverse of 3 modulo 7' % I37, 'an inverse: a %s x %s 1 (mod n)' % (DOT, '≡')],
    ['4 %s x modulo 8' % DOT] + [str((4 * x) % 8) for x in range(8)] + ['gcd(4, 8) = %d: every product is 0 or 4, never 1' % g(4, 8), '3 %s x modulo 8' % DOT] + [str((3 * x) % 8) for x in range(8)]
        + ['gcd(3, 8) = 1: 3 %s %d = %d ≡ 1' % (DOT, inv(3, 8), 3 * inv(3, 8)), 'an inverse exists exactly when gcd(a, n) = 1'],
    ['= x %s 1' % DOT, '= 1 %s x′' % DOT, 'ax′ ≡ 1 and xa ≡ 1 (mod n)', 'modulo 7: the inverse of 3 is %d, and %d is' % (I37, I37 + 7), 'the same class as %d, not a second inverse' % I37, 'write a%s for the one from 0 to n %s 1' % (SUPM1, MINUS)],
    ['extended Euclid on 60 and 17 (Sheet 3)', '60x + 17y'] + xt_fig_rows(60, 17) + ['17 %s (%s) ≡ 1 (mod 60)' % (DOT, sg(-7)), '%s ≡ %d, so 17%s = %d' % (sg(-7), (-7) % 60, SUPM1, I1760)],
    ['5 %s 2 ≡ 5 %s 8 (mod 6), gcd(5, 6) = 1' % (DOT, DOT), '%d and %d both leave %d; and 2 ≡ 8 ✓' % (5 * 2, 5 * 8, (5 * 2) % 6), '2 %s 3 ≡ 2 %s 0 (mod 6), gcd(2, 6) = 2' % (DOT, DOT),
        'but 3 ≢ 0 ✗: the 2 supplied part of the 6'],
    ['17x ≡ 5 (mod 60)', 'multiply both sides by 17%s = %d' % (SUPM1, I1760), 'x ≡ %d %s 5 = %d ≡ %d' % (I1760, DOT, I1760 * 5, (I1760 * 5) % 60), 'x ≡ %d (mod 60)' % ((I1760 * 5) % 60),
        'check: 17 %s %d = %d = %d %s 60 + 5' % (DOT, (I1760 * 5) % 60, 17 * ((I1760 * 5) % 60), 17 * ((I1760 * 5) % 60) // 60, DOT), 'one solution modulo 60, because gcd(17, 60) = 1'],
    ['6 %s x modulo 15, for x = 0 to 14' % DOT] + [str((6 * x) % 15) for x in range(15)] + [str(x) for x in range(15)]
        + ['6x ≡ 9: a 9 at x = %s' % J(S6915), 'gcd(6, 15) = %d divides 9: %d solutions, %d apart' % (g(6, 15), len(S6915), 15 // g(6, 15)), '6x ≡ 7: no 7 in the row', '3 does not divide 7: no solution'],
    ['the classes 1 to 11 modulo 12'] + [str(x) for x in range(1, 12)] + ['units: %s' % J(units(12)), 'gcd(a, 12) = 1', 'gcd(a, 12) > 1', '9 %s 4 = %d ≡ 0: 9 and 4 are zero divisors' % (DOT, 36), '5 %s 5 = %d ≡ 1: 5 is a unit' % (DOT, 25)],
    ['modulo 5, a prime'] + mt_fig(5) + ['modulo 6, composite'] + mt_fig(6) + ['no 0 inside the table', 'every row has a 1', '2 %s 3 ≡ 0 and 3 %s 4 ≡ 0' % (DOT, DOT), 'rows %s have no 1' % J(zdivs(6))],
    ['2 ÷ 3 modulo 7', 'means 2 %s 3%s, and 3%s = %d because 3 %s %d = %d ≡ 1' % (DOT, SUPM1, SUPM1, I37, DOT, I37, 3 * I37), '2 %s 3%s = 2 %s %d = %d ≡ %d' % (DOT, SUPM1, DOT, I37, 2 * I37, (2 * I37) % 7),
        '2 ÷ 3 ≡ %d (mod 7)' % ((2 * I37) % 7), 'check: 3 %s %d = %d ≡ 2 (mod 7)' % (DOT, (2 * I37) % 7, 3 * ((2 * I37) % 7)), 'modulo a prime you can divide by anything except 0'],
    ['x² modulo 7 (prime)'] + [s_ for x in range(1, 7) for s_ in ('x = %d' % x, str((x * x) % 7))] + ['x² ≡ 1 only for x = %d and %d: that is ±1' % tuple(sqrt1(7)), 'x² modulo 8 (composite)']
        + [s_ for x in range(1, 8) for s_ in ('x = %d' % x, str((x * x) % 8))] + ['x² ≡ 1 for x = %s: four solutions' % J(sqrt1(8)), '(x %s 1)(x + 1) ≡ 0 needs a zero divisor' % MINUS],
    ['1 %s 2 %s ⋯ %s 10 modulo 11' % (DOT, DOT, DOT)] + [s_ for a_ in (2, 3, 5, 7) for s_ in ('%d %s %d' % (a_, DOT, inv(a_, 11)), '= %d ≡ 1' % (a_ * inv(a_, 11)))]
        + ['1 %s 1 = 1' % DOT, '10 %s 10 ≡ 1' % DOT, 'only 1 and 10 are their own inverses', '10! ≡ 1 %s 10 ≡ %s1 (mod 11)' % (DOT, MINUS), '(p %s 1)! ≡ %s1 (mod p) for every prime p' % (MINUS, MINUS)],
]
A(zdivs(6) == [2, 3, 4] and sqrt1(7) == [1, 6] and len(sqrt1(8)) == 4 and (9 * 4) % 12 == 0 and (5 * 5) % 12 == 1 and 9 * 4 == 36 and 5 * 5 == 25 and (10 * 10) % 11 == 1 and sqrt1(11) == [1, 10]
  and (5 * 2) % 6 == (5 * 8) % 6 and (2 * 3) % 6 == (2 * 0) % 6 and 3 % 6 != 0 and g(5, 6) == 1 and g(2, 6) == 2 and sols(6, 7, 15) == [] and 7 % 3 != 0 and 7 not in [(6 * x) % 15 for x in range(15)]
  and 1 not in [(a_ * b_) % 6 for a_ in zdivs(6) for b_ in range(1, 6)] and all(1 in [(a_ * b_) % 5 for b_ in range(1, 5)] for a_ in range(1, 5)) and 0 not in [(a_ * b_) % 5 for a_ in range(1, 5) for b_ in range(1, 5)]
  and I37 + 7 == 12 and (3 * 12) % 7 == 1 and factmod(11) == 10, 'facts the figures state in words')
figs = re.findall(r'<svg.*?</svg>', body_top, flags=re.S)
A(len(figs) == 12 and all('<text' not in s_ for s_ in (tabs_a, tabs_b, practice)), 'twelve figures, all in the cheat sheet')
for fi, (fig, want) in enumerate(zip(figs, exp_fig)):
    got = [_html.unescape(re.sub(r'<[^>]+>', '', t_)).strip() for t_ in re.findall(r'<text[^>]*>(.*?)</text>', fig, flags=re.S)]
    got = [t_ for t_ in got if re.search(r'\d', t_)]
    A(len(got) == len(want), 'figure %d: %d labels with numbers printed, %d expected' % (fi + 1, len(got), len(want)))
    for x_, y_ in zip(got, want):
        A(x_ == y_, 'figure %d: a label reads "%s", expected "%s"' % (fi + 1, x_, y_))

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
SQ7 = [(x * x) % 7 for x in range(1, 7)]
# ── cheat sheet ──
tie('body_top.html [Symbol key', [53], body_top, 'modulo $60$, the class of $-7$ is the class of $%d$' % ((-7) % 60))
tie('body_top.html [Solving $ax \\equiv b \\pmod n$ in general', [3], body_top, 'Example: $6x \\equiv 9 \\pmod{15}$ has $g = %d$ and the solutions $x \\equiv %s$' % (g(6, 15), J(sols(6, 9, 15))))
tie('body_top.html [Units and zero divisors', [12], body_top, 'Modulo $12$: the units are $%s$ and the zero divisors are $%s$' % (J(units(12)), J(zdivs(12))))
tie('body_top.html [Square roots of $1$', [8, 15], body_top, 'modulo $8$ the solutions are $%s$, and modulo $15$ they are $%s$' % (J(sqrt1(8)), J(sqrt1(15))))
tie('body_top.html [Facts to keep straight', [12, 9, 8, 4], body_top, 'Modulo $8$, $4$ has no inverse, and modulo $12$, $9$ has none', inv(4, 8) is None and inv(9, 12) is None)
tie('body_top.html [Facts to keep straight', [6], body_top, 'Modulo $6$, cancelling $2$ fails', g(2, 6) > 1 and (2 * 3) % 6 == (2 * 0) % 6 and 3 % 6)
# ── tab 1 ──
tie('tabs_a.html [One row of the times table', [30], tabs_a, 'The page takes $n$ from $2$ to $30$', 'id="rw-n" min="2" max="30"' in tabs_a and 'id="rw-a" min="0" max="29"' in tabs_a)
tie('tabs_a.html [An inverse exists', [6], tabs_a, 'Modulo $7$ there are no fractions, only the classes $0$ to $6$')
tie('tabs_a.html [An inverse exists', [12, 19], tabs_a, 'Modulo $7$, the inverses of $3$ are $5$, $12$, $19$, $-2$, and every other integer congruent to $5$', all((3 * v) % 7 == 1 for v in (5, 12, 19, -2)) and inv(3, 7) == 5)
tie('tabs_a.html [Reading the proof with numbers', [59], tabs_a, 'As a class from $0$ to $59$, $17^{-1} = 53$', inv(17, 60) == 53)
tie('tabs_a.html [Common mistakes and what to check Writing a fraction', [12], tabs_a, 'Modulo $12$, the classes $%s$ all have inverses' % J(units(12)))
tie('tabs_a.html [Common mistakes and what to check Writing a fraction', [59], tabs_a, 'The inverse as a class from $0$ to $59$ is $-7 + 60 = 53$', inv(17, 60) == 53)
tie('tabs_a.html [Writing it up', [19], tabs_a, 'By Theorem 2 there is no other inverse from $0$ to $19$. So $9^{-1} = 9$ modulo $20$', inv(9, 20) == 9)
# ── tab 2 ──
tie('tabs_a.html [Solve $ax \\equiv b \\pmod n$', [999], tabs_a, 'The moduli go up to $999$', 'id="lc-n" min="2" max="999"' in tabs_a)
tie('tabs_b.html [Pair each class with its inverse', [2, 30], tabs_b, 'any n from 2 to 30:', 'id="wp-n" min="2" max="30"' in tabs_b)
tie('tabs_a.html [When the row has no $1$', [60], tabs_a, 'Scanning takes up to $n - 1$ multiplications. For $n = 60$ that is tedious')
tie('tabs_a.html [Allowed $5 \\cdot 2', [10, 40, 4], tabs_a, 'since $10$ and $40$ both leave remainder $4$', 5 * 2 == 10 and 5 * 8 == 40 and 10 % 6 == 4 == 40 % 6)
tie('tabs_a.html [&#9654; A second proof of Theorem 3', [8, 28], tabs_a, 'Example: $4 \\cdot 2 \\equiv 4 \\cdot 7 \\pmod{10}$, since $8$ and $28$ both leave remainder $8$', 4 * 2 == 8 and 4 * 7 == 28 and 8 % 10 == 8 == 28 % 10)
tie('tabs_a.html [Worked example Given $17x', [85, 145, 35], tabs_a, 'the solutions are $25$, $85$, $145$, $-35$, and every other integer congruent to $25$', all((17 * v - 5) % 60 == 0 for v in (25, 85, 145, -35)))
tie('tabs_a.html [Solving $ax \\equiv b \\pmod n$ in general Theorem', [3, 9, 4, 14], tabs_a, 'has $g = 3$, which divides $9$, so there are three solutions: $4$, $9$ and $14$', g(6, 15) == 3 and sols(6, 9, 15) == [4, 9, 14])
tie('tabs_a.html [Common mistakes and what to check Dividing both', [5], tabs_a, '$x = 0$ and $y = 5$ satisfy the first and not the second', (4 * 0 - 4 * 5) % 10 == 0 and (0 - 5) % 10 != 0)
tie('tabs_a.html [Common mistakes and what to check Dividing both', [9, 14], tabs_a, 'is one third of the answer to $6x \\equiv 9 \\pmod{15}$. The others are $9$ and $14$', sols(6, 9, 15) == [4, 9, 14])
# ── tab 3 ──
tie('tabs_b.html [3 Zero Divisors', [6], tabs_b, 'Modulo $6$, the product $2 \\cdot 3$ is $0$ although neither factor is $0$', (2 * 3) % 6 == 0)
tie('tabs_b.html [3 Zero Divisors', [7], tabs_b, 'nothing like it happens modulo $7$', zdivs(7) == [])
tie('tabs_b.html [The multiplication table modulo $n$', [13], tabs_b, 'The page takes $n$ from $2$ to $13$', 'for (var c = 2; c <= 13; c++)' in appjs)
tie('tabs_b.html [Common mistakes and what to check Treating', [8], tabs_b, 'Modulo $12$, the class $8$ is not $0$ and has no inverse', inv(8, 12) is None)
tie('tabs_b.html [Common mistakes and what to check Treating', [6, 8, 12], tabs_b, 'fails modulo $6$, $8$, $12$ and every other composite number', not any(is_prime(v) for v in (6, 8, 12)))
tie('tabs_b.html [Common mistakes and what to check Treating', [4, 7, 11], tabs_b, 'Modulo $12$ there are $%d$ units and $%d$ zero divisors, which is $%d$ classes' % (len(units(12)), len(zdivs(12)), len(units(12)) + len(zdivs(12))), len(units(12)) + len(zdivs(12)) == 11)
# ── tab 4 ──
tie('tabs_b.html [A prime modulus Modulo $7$', [7], tabs_b, 'Modulo $7$, the squares of $%s$ are $%s$' % (J(range(1, 7)), J(SQ7)))
tie('tabs_b.html [A prime modulus Modulo $7$', [8, 15, 11, 14, 12], tabs_b, 'Modulo $8$, $x^2 \\equiv 1$ for $x = %s$: four solutions. Modulo $15$, for $x = %s$. Modulo $12$, for $x = %s$' % (J(sqrt1(8)), J(sqrt1(15)), J(sqrt1(12))),
    len(sqrt1(8)) == 4)
tie('tabs_b.html [Three previews', [5, 11], tabs_b, 'Toy sizes: $p = 5$, $q = 11$, $(p - 1)(q - 1) = 40$, $e = 7$, and $d = 7^{-1} \\equiv 23 \\pmod{40}$', (5 - 1) * (11 - 1) == 40 and inv(7, 40) == 23)
# ── tab 5 ──
tie('tabs_b.html [&#9654; Show solution Given $a = 23$ and $n = 100$', [99], tabs_b, 'Wanted: $23^{-1}$ as a class from $0$ to $99$')
tie('tabs_b.html [&#9654; Show solution Given $E(x) = 7x + 3', [16], tabs_b, '$13x + 3$ is $3$ for every even $x$ and $16$ for every odd $x$', all((13 * x_ + 3) % 26 == (3 if x_ % 2 == 0 else 16) for x_ in range(26)))
# ── practice ──
tie('practice.html [Quick practice', [7, 40], practice, 'Each question gives a modulus $n$ from $7$ to $40$', 'n = randInt(7, 40)' in appjs)
# ── flashcards ──
fc_tie(3, [12], 'Modulo $12$ the units are $%s$' % J(units(12)))
fc_tie(4, [3, 7], 'So $3$ has one modulo $7$ and $4$ has none modulo $8$, because $\\gcd(4, 8) = 4$', inv(3, 7) is not None and inv(4, 8) is None and g(4, 8) == 4)
fc_tie(15, [7], 'Modulo $7$ the row for $3$ is $%s$: the $1$ sits under $x = %d$' % (J((3 * x) % 7 for x in range(7)), inv(3, 7)))
fc_tie(27, [3], '<strong>$x \\equiv %s \\pmod{15}$.</strong> $g = 3$ divides $9$, the reduced congruence $2x \\equiv 3 \\pmod 5$ gives $4$, and the others are $4 + 5$ and $4 + 10$' % J(sols(6, 9, 15)), g(6, 15) == 3 and sols(2, 3, 5) == [4] and 15 // 3 == 5)
fc_tie(32, [12], '<strong>Units: $%s$. Zero divisors: $%s$.</strong> Together with $0$ that is all $12$ classes.' % (J(units(12)), J(zdivs(12))), len(units(12)) + len(zdivs(12)) + 1 == 12)
fc_tie(53, [6, 18, 5], '<strong>Six solutions: $%s$.</strong> $g = 6$ divides $18$; reduce to $2x \\equiv 3 \\pmod 5$, $x_0 = 4$, then add multiples of $5$' % J(sols(12, 18, 30)), g(12, 30) == 6 and 30 // 6 == 5 and sols(2, 3, 5) == [4] and len(sols(12, 18, 30)) == 6)
fc_tie(54, [6], '<strong>No solution.</strong> $g = \\gcd(8, 20) = 4$ does not divide $6$', sols(8, 6, 20) == [] and 6 % 4 != 0)
fc_tie(59, [26, 13], 'For $a = 13$ there is no inverse, and every letter goes to one of two letters', inv(13, 26) is None and len(set(enc(13, 0, ch) for ch in LET)) == 2)
fc_tie(60, [5, 11], 'Toy: $p = 5$, $q = 11$, $e = 7$, $d = 23$, since $7 \\cdot 23 = 161 = 4 \\cdot 40 + 1$', (5 - 1) * (11 - 1) == 40 and inv(7, 40) == 23)
# ── quizzes ──
tie('qa q4', [12, 19], QA[3]['exp'], '$5$, $12$, $19$ and $-2$ are all inverses of $3$ modulo $7$', all((3 * v) % 7 == 1 for v in (5, 12, 19, -2)))
tie('qa q8', [3, 7], QA[7]['exp'], '$3$ is not a square modulo $7$', 3 not in {(x_ * x_) % 7 for x_ in range(7)})
tie('qa q9', [8, 15, 7], QA[8]['exp'], 'Four solutions can happen only for a composite modulus, such as $8$ or $15$. Not every unit squares to $1$: modulo $7$, $2^2 = 4$', len(sqrt1(8)) == 4 and len(sqrt1(15)) == 4 and (2 * 2) % 7 == 4)
tie('qb q5', [5], QB[4]['exp'], 'then add multiples of $5$: $%s$' % J(sols(6, 9, 15)), 15 // g(6, 15) == 5)
tie('qb q10', [9], QB[9]['exp'], 'Check on the letter J, which is $9$', LET.index('J') == 9)
# ── drill ──
tie('drill 5', [10], C.DRILL[4]['q'], 'Enter the solution from $0$ to $10$', C.DRILL[4]['n'] == 11)
tie('drill 11', [19], C.DRILL[10]['q'], 'smallest $b$ from $1$ to $19$ with $15b \\equiv 0 \\pmod{20}$', C.DRILL[10]['n'] == 20)
tie('drill 15', [4], C.DRILL[14]['sol'], '$8$ is composite and greater than $4$, so $(n - 1)! \\equiv 0 \\pmod n$', 8 > 4 and not is_prime(8) and factmod(8) == 0)
tie('drill 16', [10], C.DRILL[15]['q'], 'Enter the class from $0$ to $10$', C.DRILL[15]['n'] == 11)
MENTION = re.compile(r'-?\d+|[A-Za-z](?:_\{?\w+\}?)?(?:\^\{-1\})? = -?\d+')
unsupported, mentions = [], 0
def read_unit(label, text):
    known, weak = set(VERIFIED.get(label, ())), []
    text = prep(text)
    for mm in re.finditer(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S):
        ctx = None
        for stmt in statements(mm.group(1) or mm.group(2)):
            if not re.search(r'\d', stmt):
                continue
            nums = {int(v) for v in re.findall(r'\d+', re.sub(r'_\{[^}]*\}|_\d|\^\{-1\}', '', stmt))}
            if needs_ctx(stmt) and not letters(stmt):
                ctx = ctx or nearest_mod(text, mm.start(), mm.end())
            if evaluate(stmt, ctx):
                known |= nums
                if ctx is not None and needs_ctx(stmt):
                    known.add(ctx)                       # the modulus the statement was read with
            elif MENTION.fullmatch(stmt):
                weak.append((stmt, nums))
    return known, weak
READ = [read_unit(label, text) for label, text in UNITS]
for ui, (label, text) in enumerate(UNITS):
    known, weak = READ[ui]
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
# ── sentences the number sweep of 2026-12-14 turned up: each is rebuilt from computed values ──
def ROW(a, n, lo=1):
    return J([(a * x) % n for x in range(lo, n)])
_x0 = sols(2, 3, 5)[0]
said(tabs_a, 'Modulo $7$, the inverse of $3$ is $%d$' % inv(3, 7))
said(tabs_a, 'Modulo $7$, the inverse of $2$ is $%d$' % inv(2, 7))
said(tabs_b, 'modulo $23$, the inverse of $100$ is $%d$' % inv(100, 23))
said(cdata, 'modulo $12$ the class $5$ has the inverse $%d$' % inv(5, 12))
said(tabs_b, 'Modulo $12$, $a = 5$ has $\\gcd(5, 12) = %d$. Its inverse is $%d$ itself' % (g(5, 12), inv(5, 12)), inv(5, 12) == 5)
said(tabs_a, 'The symbol $3^{-1}$ names the representative $%d$' % inv(3, 7))
said(tabs_a, 'The product $1$ appears under $x = %d$' % inv(3, 7))
said(tabs_a, 'the products $4 \\cdot x$ for $x = 0, 1, \\ldots, 7$ are $%s$' % J([(4 * x) % 8 for x in range(8)]))
said(tabs_a, 'The row for $6$ modulo $15$ above shows only $%s$' % J(sorted(set((6 * x) % 15 for x in range(15)))))
said(tabs_a, 'Divide by $%d$: $%dx \\equiv %d \\pmod %d$' % (g(6, 15), 6 // g(6, 15), 9 // g(6, 15), 15 // g(6, 15)))
said(tabs_a, 'Lift to modulo $15$: $x \\equiv %d,\\ %d + %d,\\ %d + %d$, that is, $x \\equiv %s \\pmod{15}$' % (_x0, _x0, 5, _x0, 10, J(sols(6, 9, 15))))
said(tabs_a, 'so there are three solutions: $4$, $9$ and $14$', sols(6, 9, 15) == [4, 9, 14])
said(tabs_a, 'So there are exactly $%d$ solutions modulo $15$' % len(sols(6, 9, 15)))
said(tabs_a, '$6x \\equiv 9 \\pmod{15}$ has three solutions', len(sols(6, 9, 15)) == 3)
said(tabs_a, 'By Theorem 4 there is exactly one solution modulo $26$', g(7, 26) == 1)
said(tabs_b, 'Divide by $%d$: $%dx \\equiv %d \\pmod %d$' % (g(12, 30), 12 // g(12, 30), 18 // g(12, 30), 30 // g(12, 30)))
said(tabs_b, 'Lift: $x \\equiv %d + 5k$ for $k = 0, 1, \\ldots, %d$, that is, $x \\equiv %s \\pmod{30}$' % (_x0, g(12, 30) - 1, J(sols(12, 18, 30))))
said(tabs_b, 'By Theorem 5 there are exactly $%d$ solutions modulo $30$' % len(sols(12, 18, 30)))
said(tabs_b, '$12x \\equiv 18 \\pmod{30}$ has the six solutions $%s$' % J(sols(12, 18, 30)), len(sols(12, 18, 30)) == 6)
said(tabs_b, 'Modulo $12$ there are $%d$ units and $%d$ zero divisors' % (len(units(12)), len(zdivs(12))))
said(tabs_b, '$%s$. There are $%d$.' % (J(units(12)), len(units(12))))
said(tabs_b, '$%s$. There are $%d$.' % (J(zdivs(12)), len(zdivs(12))))
said(tabs_b, 'for $a = 8$, the partner is $12 / %d = %d$' % (g(8, 12), partner(8, 12)))
said(tabs_b, 'The row of $9$ reads $%s$' % ROW(9, 12))
said(tabs_b, 'the row of $5$ in the table reads $%s$' % ROW(5, 12))
said(tabs_b, 'The rows of $2$, $3$ and $4$ have no $1$', zdivs(6) == [2, 3, 4] and units(6) == [1, 5])
said(tabs_b, 'modulo $7$, only $1$ and $6$ are', sqrt1(7) == [1, 6])
said(tabs_b, 'Only $x = 1$ and $x = 6 \\equiv -1$ square to $1$', sqrt1(7) == [1, 6])
said(tabs_b, 'the squares of $1, 2, 3, 4, 5, 6$ are $%s$' % J([(x * x) % 7 for x in range(1, 7)]))
said(tabs_b, 'the squares of $0$ to $14$ modulo $15$ are $%s$' % J([(x * x) % 15 for x in range(15)]))
said(tabs_b, '$x^2 \\equiv 1 \\pmod{15}$ has four solutions, $%s$' % J(sqrt1(15)), len(sqrt1(15)) == 4)
said(tabs_b, 'The middle classes are $2$ to $%d$' % (11 - 2))
said(tabs_b, 'Pair each class from $2$ to $%d$ with its inverse' % (11 - 2))
said(tabs_b, 'dividing by $11$ leaves $%d$' % factmod(11))
said(tabs_b, 'Then $12! \\equiv 1 \\cdot 1^%d \\cdot 12 \\equiv %d$' % ((13 - 3) // 2, factmod(13)))
said(cdata, 'That is $%d$ units, so $\\varphi(20) = %d$' % (len(units(20)), len(units(20))))
said(cdata, 'Reduce to $2x \\equiv 3 \\pmod 5$: $x_0 = %d$, so the solutions are $%d$ and $%d$' % (_x0, sols(4, 6, 10)[0], sols(4, 6, 10)[1]), len(sols(4, 6, 10)) == 2)
said(cdata, 'which gives $x_0 = %d$, then add multiples of $5$: $%s$' % (_x0, J(sols(6, 9, 15))))
said(cdata, 'Theorem 5 promises three solutions', len(sols(6, 9, 15)) == 3)
said(fc, '$x_0 = %d$, solutions $%s$' % (_x0, J(sols(6, 9, 15))))
said(body_top, 'Solving $3x + 4 \\equiv 2 \\pmod 7$: $3x \\equiv %d \\equiv %d$, so $x \\equiv %d \\cdot %d = %d \\equiv %d \\pmod 7$' % (2 - 4, (2 - 4) % 7, inv(3, 7), (2 - 4) % 7, inv(3, 7) * ((2 - 4) % 7), (inv(3, 7) * ((2 - 4) % 7)) % 7))
A(re.search(r'Given</span> \$3x \+ 4 \\equiv 2 \\pmod 7\$\. Wanted: \$x\$\.</div>\s*<ol>\s*<li>Subtract \$4\$: \$3x \\equiv -2 \\equiv 5 \\pmod 7\$', tabs_b) is not None, 'Example: the given congruence $3x + 4 \\equiv 2 \\pmod 7$ is followed by its reduction $3x \\equiv -2 \\equiv 5$')
said(tabs_b, 'Solve $3x + 4 \\equiv 2 \\pmod 7$ and $5x \\equiv 3 \\pmod{11}$', True)
said(tabs_b, 'Subtract $4$ from both sides: $3x \\equiv %d \\equiv %d \\pmod 7$' % (2 - 4, (2 - 4) % 7))
# ── tabs_a sentences from the second sweep (2026-12-14, tabs_a.html) ──
def xg(a, b):
    """Extended Euclid: (g, x, y) with a x + b y = g, the coefficients the table produces."""
    if b == 0:
        return (a, 1, 0)
    q, r = divmod(a, b)
    g_, x1, y1 = xg(b, r)
    return (g_, y1, x1 - q * y1)
_g60, _x60, _y60 = xg(60, 17)
A((_g60, 60 * _x60 + 17 * _y60) == (1, 1), 'extended Euclid on (60, 17)')
said(tabs_a, 'undoes multiplication by $3$ is $%d$. Multiplying by $%d$ plays the role that dividing by $3$' % (inv(3, 7), inv(3, 7)))
said(tabs_a, 'Only $%s$ appear. Every product $4x$ is a multiple of $\\gcd(4, 8) = %d$' % (' and '.join('$%d$' % v for v in sorted(set((4 * x) % 8 for x in range(8))))[1:-1], g(4, 8)))
said(tabs_a, 'The coefficient of $17$ is $%d$, so $17 \\cdot (%d) \\equiv 1 \\pmod{60}$' % (_y60, _y60), (17 * _y60) % 60 == 1)
said(tabs_a, 'The other coefficient, $%d$, is the inverse of $60$ modulo $17$' % _x60, (60 * _x60) % 17 == 1)
said(tabs_a, 'which is $%d$. The coefficient $%d$ next to $60$ is the inverse of $60$ modulo $17$' % (_y60, _x60))
said(tabs_a, 'The last nonzero remainder is $1$, so $\\gcd(60, 17) = 1$', g(60, 17) == 1)
_s17 = sols(17, 5, 60)
said(tabs_a, '$x \\equiv %d \\pmod{60}$: the solutions are $%d$, $%d$, $%d$, $%d$, and every other integer congruent to $%d$' % (_s17[0], _s17[0], _s17[0] + 60, _s17[0] + 120, _s17[0] - 60, _s17[0]), len(_s17) == 1)
_s69 = sols(6, 9, 15)
said(tabs_a, '$x \\equiv %s \\pmod{15}$. The three solutions are one class modulo $%d$, spread over three classes modulo $15$' % (J(_s69), 15 // g(6, 15)), len(_s69) == 3 and all(x % (15 // g(6, 15)) == _s69[0] for x in _s69))
said(tabs_a, 'The congruence $6x \\equiv 7 \\pmod{15}$ has none, because $%d \\nmid 7$' % g(6, 15), sols(6, 7, 15) == [] and 7 % g(6, 15) != 0)
said(tabs_a, 'From $4x \\equiv 4y \\pmod{10}$ you cannot conclude $x \\equiv y \\pmod{10}$: $x = 0$ and $y = 5$ satisfy the first and not the second', g(4, 10) > 1 and (4 * 0 - 4 * 5) % 10 == 0 and (0 - 5) % 10 != 0)
said(tabs_a, '$x \\equiv %d \\pmod{15}$ is one third of the answer to $6x \\equiv 9 \\pmod{15}$. The others are $%d' % (_s69[0], _s69[1]))
said(tabs_a, 'Modulo $8$, the class $4$ is not $0$, yet it has no inverse: $\\gcd(4, 8) = %d$' % g(4, 8), inv(4, 8) is None)
said(tabs_a, 'Modulo $7$, $-3 \\equiv %d$ undoes <em>adding</em> $3$' % ((-3) % 7), ((-3) % 7 + 3) % 7 == 0)
said(tabs_a, 'The inverse $3^{-1} = %d$ undoes <em>multiplying</em> by $3$' % inv(3, 7))
said(tabs_a, 'product 1: this $x$ is the inverse', "p === 1 ? ' one'" in appjs)
said(tabs_a, 'product 0 with $x \\ne 0$: a zero divisor', "p === 0 && x > 0 ? ' zero'" in appjs)
# ── tabs_b, content_data and body_top sentences from the second sweep (2026-12-14) ──
said_n(tabs_b, 'Modulo $12$ there are $%d$ units and $%d$ zero divisors' % (len(units(12)), len(zdivs(12))), 2)
said(tabs_b, '<div class="rl ex">Modulo $6$, composite</div>', not is_prime(6))
said(tabs_b, 'The rows of $2$, $3$ and $4$ have no $1$, and each contains a $0$: $2 \\cdot 3 \\equiv 0$ and $3 \\cdot 4 \\equiv 0 \\pmod 6$', all(1 not in [(a * x) % 6 for x in range(1, 6)] and 0 in [(a * x) % 6 for x in range(1, 6)] for a in (2, 3, 4)) and (2 * 3) % 6 == 0 and (3 * 4) % 6 == 0)
said(tabs_b, '$10 = 2 \\cdot 5$: leave out the multiples of $2$ and of $5$', sorted(set(a for a in range(1, 10) if a % 2 and a % 5)) == units(10))
said(tabs_b, '$12 = 2^2 \\cdot 3$: leave out the multiples of $2$ and of $3$', sorted(set(a for a in range(1, 12) if a % 2 and a % 3)) == units(12))
said(tabs_b, '$15 = 3 \\cdot 5$: $\\varphi(15) = 2 \\cdot 4 = (3 - 1)(5 - 1)$', len(units(15)) == 2 * 4 == (3 - 1) * (5 - 1))
said(tabs_b, 'From $3x \\equiv 3y \\pmod{12}$ it does not follow that $x \\equiv y \\pmod{12}$: $x = 0$ and $y = 4$ satisfy the first', g(3, 12) > 1 and (3 * 0 - 3 * 4) % 12 == 0 and (0 - 4) % 12 != 0)
said(tabs_b, 'what follows is $x \\equiv y \\pmod %d$' % (12 // g(3, 12)))
said(tabs_b, 'Divide by $3$, that is, multiply by $3^{-1} = %d$: $x \\equiv %d \\cdot 5 = %d \\equiv %d \\pmod 7$' % (inv(3, 7), inv(3, 7), inv(3, 7) * 5, (inv(3, 7) * 5) % 7), sols(3, 5, 7) == [(inv(3, 7) * 5) % 7])
said(tabs_b, 'The one composite number left out, $n = 4$, has $3! = %d \\equiv %d \\pmod 4$' % (math.factorial(3), factmod(4)), all(factmod(n) == 0 for n in range(5, 200) if not is_prime(n) and n != 4))
said(tabs_b, 'Check with $p = 7$ and $a = 3$: $3^5 = %d = %d \\cdot 7 + %d$, so $3^{5} \\equiv %d \\pmod 7$, and indeed $3^{-1} = %d$' % (3 ** 5, 3 ** 5 // 7, 3 ** 5 % 7, 3 ** 5 % 7, inv(3, 7)), pow(3, 5, 7) == inv(3, 7))
said(tabs_b, 'has four solutions, $%s$. Taking only $\\pm 1$ misses %s' % (J(sqrt1(15)), {v: k for k, v in WORDS.items()}[len(sqrt1(15)) - 2]), len(sqrt1(15)) == 4)
said(tabs_b, 'For composite $n &gt; 4$, the product is $0$, and for $n = 4$ it is $%d$' % factmod(4), all(factmod(n) == 0 for n in range(5, 200) if not is_prime(n)))
said(tabs_b, 'The last nonzero remainder is $1$, so $\\gcd(100, 23) = 1$', g(100, 23) == 1)
said(tabs_b, 'exactly one solution, $x \\equiv 3^{-1} \\cdot 5$', len(sols(3, 5, 7)) == 1)
said(tabs_b, 'would make $6 = 8x - 20y$ a multiple of $%d$, and $6$ is not' % g(8, 20), 6 % g(8, 20) != 0)
said(tabs_b, '$8x \\equiv 6 \\pmod{20}$ has none', sols(8, 6, 20) == [])
said(tabs_b, 'Partners, $b = 12 / \\gcd(a, 12)$: ' + ', '.join('$%d \\cdot %d%s$' % (a, 12 // g(a, 12), '' if a * (12 // g(a, 12)) == 12 else ' = %d' % (a * (12 // g(a, 12)))) for a in zdivs(12)), all((a * (12 // g(a, 12))) % 12 == 0 for a in zdivs(12)))
said(tabs_b, 'Four units, seven zero divisors, and the class $0$, which is neither: $4 + 7 + 1 = 12$', (len(units(12)), len(zdivs(12))) == (4, 7))
said(tabs_b, '$x = 4$: $(x - 1)(x + 1) = 3 \\cdot 5 = 15$. $x = 11$: $(x - 1)(x + 1) = 10 \\cdot 12 = 120 = 8 \\cdot 15$', (4 - 1) * (4 + 1) == 15 and (11 - 1) * (11 + 1) == 120 == 8 * 15)
said(tabs_b, 'Together with $x = 1$ and $x = %d \\equiv -1$, a check of all fifteen classes finds no others' % (15 - 1), sqrt1(15) == [1, 4, 11, 14])
said(tabs_b, '$10! \\bmod 11 = %d$ and $5! \\bmod 6 = %d$' % (math.factorial(10) % 11, math.factorial(5) % 6))
said_n(tabs_b, '$x \\equiv %d(y - 3) \\pmod{26}$' % inv(7, 26), 2, (7 * inv(7, 26)) % 26 == 1)
said(tabs_b, 'sv-k rwone">product 1</span><span class="sv-k rwzero">product 0</span><span class="sv-k mtu">unit (row has a 1)</span><span class="sv-k mtz">zero divisor (row has a 0)</span>', "cls = p === 1 ? 'one' : (p === 0 ? 'zero' : '')" in appjs)
said(cdata, 'The class $%d$ is the negative of $3$, since $3 + %d \\equiv 0$' % ((-3) % 7, (-3) % 7))
said(cdata, 'Reduce to $%dx \\equiv %d \\pmod %d$, which gives $x_0 = %d$, then add multiples of $%d$: $%s$' % (6 // 3, 9 // 3, 15 // 3, sols(2, 3, 5)[0], 15 // 3, J(sols(6, 9, 15))), len(sols(2, 3, 5)) == 1)
said(cdata, 'The single class $%d$ is one third of the answer' % sols(6, 9, 15)[0], len(sols(6, 9, 15)) == 3)
said(cdata, 'Here $g = %d$ and $%d \\nmid 6$. Directly: every value of $8x - 20y$ is a multiple of $%d$, and $6$ is not' % ((g(8, 20),) * 3), 6 % g(8, 20) != 0)
said(cdata, 'pairing: $(2 \\cdot 6)(3 \\cdot 4)(5 \\cdot 9)(7 \\cdot 8) \\equiv 1$, leaving $1 \\cdot %d$' % 10, all((a * b) % 11 == 1 for a, b in ((2, 6), (3, 4), (5, 9), (7, 8))) and sorted(sum(((a, b) for a, b in ((2, 6), (3, 4), (5, 9), (7, 8))), ())) == list(range(2, 10)))
said(cdata, 'It is $0$ only for a composite modulus greater than $4$', all(factmod(n) == 0 for n in range(5, 200) if not is_prime(n)) and factmod(4) != 0)
said(cdata, 'multiply by $7^{-1} = %d$: $x \\equiv %d(y - 3)$' % (inv(7, 26), inv(7, 26)))
said(cdata, 'Every product $9x$ is a multiple of $%d$, and so is its remainder modulo $24$' % g(9, 24), inv(9, 24) is None)
said(cdata, 'So $x \\equiv 9 \\cdot 3 = 27 \\equiv %d$. Check: $5 \\cdot %d = 25 = 2 \\cdot 11 + 3$' % ((9 * 3) % 11, (9 * 3) % 11), (5 * 9) % 11 == 1 and sols(5, 3, 11) == [(9 * 3) % 11])
said(cdata, 'every $10x - 25y$ is a multiple of $%d$, and $4$ is not' % g(10, 25), 4 % g(10, 25) != 0)
said(body_top, 'Example: $17x \\equiv 5 \\pmod{60}$ gives $x \\equiv %d \\cdot 5 = %d \\equiv %d \\pmod{60}$' % (inv(17, 60), inv(17, 60) * 5, (inv(17, 60) * 5) % 60), sols(17, 5, 60) == [(inv(17, 60) * 5) % 60])
said(body_top, 'The congruence $6x \\equiv 7 \\pmod{15}$ has none', sols(6, 7, 15) == [])
#SAID#

# ───────── 10c. labels: numbering that has to run in order ─────────
study = re.findall(r"switchTab\('t(\d)', this\)\">(\d) ", body_top)
A(study == [(str(i), str(i)) for i in range(1, 6)], 'the five study tab buttons are numbered 1 to 5 in order: %s' % study)
secs = re.findall(r'id="tab-t(\d)" class="tab-content">\s*<div class="section-header"><div class="section-number">(\d)</div>', tabs_a + tabs_b)
A(secs == [(str(i), str(i)) for i in range(1, 6)], 'each study tab shows its own number in its heading: %s' % secs)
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
    A(len(steps) > 10 and runs_ok(steps), '%s: the numbered proof steps run 0 or 1, 2, 3 ... without a gap: %s' % (name, steps))
    for blk in re.findall(r'<div class="solution-body">.*?(?=<button class="solution-toggle"|<h3>Example|$)', s_, flags=re.S):
        bold = [int(v) for v in re.findall(r'<strong>(\d)\. ', blk)]
        A(runs_ok(bold, starts=(1,)), '%s: the bold numbered steps of a solution run 1, 2, 3: %s' % (name, bold))
    for blk in re.findall(r'<ol[^>]*>.*?</ol>', s_, flags=re.S):
        A('<strong>1. ' not in blk, '%s: a numbered list does not number its items by hand as well' % name)
rw_ = re.findall(r'onclick="rwSet\((\d+), (\d+)\)">([^<]*)<', tabs_a)
A(len(rw_) >= 5 and all(lab == '%s modulo %s' % (a_, n_) for a_, n_, lab in rw_), 'each preset of the row explorer is labelled with the numbers it sets: %s' % rw_)
lc_ = re.findall(r'onclick="lcSet\((\d+), (\d+), (\d+)\)">([^<]*)<', tabs_a)
A(len(lc_) >= 5 and all(lab == '%sx &equiv; %s (mod %s)' % (a_, b_, n_) for a_, b_, n_, lab in lc_), 'each preset of the solver is labelled with the congruence it sets: %s' % lc_)
A('id="dr-score">Correct: 0 / %d<' % len(C.DRILL) in practice, 'the drill score pill shows the number of drill items')
for qid, name in (('qa', 'Quiz A &middot; Overview'), ('qb', 'Quiz B &middot; Apply It')):
    A('<h2>%s (%d questions)</h2>' % (name, len(C.QUIZ[qid])) in practice and 'id="score-%s">Score: 0 / %d<' % (qid, len(C.QUIZ[qid])) in practice, '%s: the heading and the score pill show the number of questions' % qid)
A('</a>: Number Theory 5, Modular Inverses and Prime Moduli.' in practice, 'the footer names Number Theory 5')
A('0 of %d mastered' % len(C.CHECKLIST) in practice and len(C.CHECKLIST) == 12, 'the checklist pill shows the number of items')
A(len(fcards) == 60 and all(c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards) and all(any(c.startswith(t + ' |||') for c in fcards) for t in C.FC_TOPICS), 'sixty flashcards, each with one of the five topic codes')
A(all(len(c.split(' ||| ')) == 3 for c in fcards), 'every flashcard has a code, a front and a back')

# ───────── 10d. numbered references name the right thing ─────────
# "Theorem 4", "Sheet 9" and "tab 2" are labels: the scanner cannot tell whether the number is the right one. Each
# reference below is listed with the thing it has to point at. The titles are read from the page, so a renumbered
# theorem, tab or sheet turns every stale reference into a failure, and a reference that is not listed fails too.
THM_TITLE = {int(n_): t.strip() for n_, t in re.findall(r'fc-title">Theorem (\d): ([^<]*)<', tabs_a + tabs_b)}
TAB_TITLE = {int(n_): t for n_, t in re.findall(r"switchTab\('t\d', this\)\">(\d) ([^<]*)<", body_top)}
SER_TITLE = {int(n_): _html.unescape(t) for n_, t in re.findall(r'class="rm-chip[^"]*"><b>(\d+)</b>([^<]*)<', body_top)}
REF_NAME = {
    'T': (THM_TITLE, {'exists': 'an inverse exists exactly when $\\gcd(a, n) = 1$', 'unique': 'the inverse is unique modulo $n$', 'cancel': 'cancellation', 'one': 'one solution when $\\gcd(a, n) = 1$',
                      'g': '$g$ solutions or none', 'zd': 'unit or zero divisor, never both', 'prime': '$n$ is prime exactly when every nonzero class is a unit',
                      'sqrt': 'modulo a prime, $x^2 \\equiv 1$ only for $x \\equiv \\pm 1$', 'wilson': "Wilson's theorem"}),
    'B': (TAB_TITLE, {'i': 'Inverses', 'f': 'Finding Inverses', 'z': 'Zero Divisors', 'p': 'Prime Moduli', 'w': 'Worked Examples'}),
    'S': (SER_TITLE, {'mod': 'Modular Arithmetic', 'gcd': 'GCD and Euclid', 'bez': 'Bézout', 'primes': 'Primes', 'inv': 'Inverses, Prime Moduli', 'phi': "Euler's Totient",
                      'fermat': 'Fermat and Euler', 'crt': 'Chinese Remainder Theorem', 'rsa': 'RSA', 'prob': 'Side branch: Probability in Cryptography'}),
}
# titles in Sheets 1, 3 and 4 that this sheet points at, as read in those sheets on 2026-12-14 (rechecked below when their sources sit beside this folder)
EXT_TITLE = {'1.T2': 'the division algorithm', '1.T6': 'arithmetic with congruences', '3.T1': 'every combination is a multiple of the GCD', '3.T2': "B&eacute;zout's identity",
             '3.T4': 'the solvability test', '3.T5': "Euclid's lemma", '3.T6': 'one solution gives all of them', '3.B4': 'What It Gives You', '4.T4': "Euclid's lemma", '4.B1': 'Primes'}
REFS = r'''
body_top.html | S1:mod | Sheet 1 could add, subtract and multiply modulo $n$
body_top.html | S3:bez | B&eacute;zout's identity from Sheet 3: exactly the classes with $\gcd(a, n) = 1$
body_top.html | S1:mod | $n \mid (a - b)$ (Sheet 1). Congruences can be added
body_top.html | E1.T6 S1:mod | multiplied (Sheet 1, Theorem 6).
body_top.html | S1:mod | one number from $0$ to $n - 1$ (Sheet 1). Example: $265 \bmod 60 = 25$.
body_top.html | S1:mod | with their arithmetic (Sheet 1). A class is named by any of its members
body_top.html | S2:gcd | The greatest common divisor (Sheet 2). $a$ and $n$ are coprime when
body_top.html | E3.T2 S3:bez | with $ax + ny = 1$ (Sheet 3, Theorem 2). The extended Euclidean algorithm
body_top.html | B2:f | In tab 2, $g = \gcd(a, n)$ for the congruence
body_top.html | S4:primes | whose only positive divisors are $1$ and itself (Sheet 4).
body_top.html | S4:primes | The product $1 \cdot 2 \cdot 3 \cdots (p - 1)$ (Sheet 4). Example: $6! = 720$.
body_top.html | S6:phi | The number of units modulo $n$. Sheet 6 studies it; here it is only previewed.
body_top.html | S1:mod E1.T6 | <strong>Used from Sheet 1:</strong> congruences, residue classes, arithmetic with congruences (Theorem 6), and the warning that cancelling a factor can fail.
body_top.html | S2:gcd | <strong>Used from Sheet 2:</strong> the GCD and the word coprime.
body_top.html | S3:bez E3.T1 E3.T4 | <strong>Used from Sheet 3:</strong> B&eacute;zout's identity, the extended Euclidean algorithm, and three facts about combinations: every combination is a multiple of the GCD (Theorem 1), $ax + by = c$ is solvable exactly when $\gcd(a, b) \mid c$ (Theorem 4), and dividing $a$ and $b$ by their GCD leaves a coprime pair.
body_top.html | S4:primes E4.T4 | <strong>Used from Sheet 4:</strong> primes, and Euclid's lemma (Theorem 4).
body_top.html | B1:i | and the inverse is unique modulo $n$. (tab 1)
body_top.html | B2:f | when $\gcd(c, n) = 1$. (tab 2)
body_top.html | B2:f | solutions when $g \mid b$ and none otherwise. (tab 2)
body_top.html | B3:z | exactly when there are no zero divisors. (tab 3)
body_top.html | B4:p | $(p - 1)! \equiv -1 \pmod p$. (tab 4)
body_top.html | S6:phi B3:z | <li>Sheet 6 counts the units modulo $n$. The count is written $\varphi(n)$, and tab 3 lists it for small $n$.</li>
body_top.html | S7:fermat B4:p | <li>Sheet 7: Fermat's little theorem, which gives a second way to find an inverse modulo a prime. Tab 4 previews it.</li>
body_top.html | S8:crt | <li>Sheet 8: the Chinese remainder theorem, which solves
body_top.html | S9:rsa B4:p | <li>Sheet 9: RSA. Its private key is an inverse, found with the extended Euclidean algorithm. Tab 4 previews it.</li>
body_top.html | S3:bez | Run the extended Euclidean algorithm (Sheet 3) on $n$ and $a$ to get $ax + ny = 1$.
body_top.html | S1:mod | Sheet 1 warned you not to cancel. Now you know when you
body_top.html | S4:primes | which is Euclid's lemma (Sheet 4) in the language of congruences.
tabs_a.html | S1:mod | <p>Sheet 1 showed that you can add, subtract and multiply
tabs_a.html | S1:mod | Division was left out, and Sheet 1 ended with a warning: cancelling a factor from a
tabs_a.html | T2:unique | Once Theorem 2 shows that the inverse is unique modulo $n$, the
tabs_a.html | B4:p | <a href="#" onclick="goTab('t4'); return false;">Tab 4</a> makes "divide" precise.
tabs_a.html | S2:gcd | which Euclid's algorithm (Sheet 2) finds quickly even for large numbers.
tabs_a.html | S3:bez | Sheet 3 said exactly when $1$ is such a combination: B&eacute;zout
tabs_a.html | E3.T2 S3:bez | By B&eacute;zout's identity (Sheet 3, Theorem 2) there are integers $x$ and $y$ with
tabs_a.html | E3.T1 S3:bez | <strong>Use Sheet 3, Theorem 1.</strong> Every linear combination of
tabs_a.html | S3:bez | For $a = 17$ and $n = 60$, Sheet 3 found $60(2) + 17(-7) = 1$. Step 1 says
tabs_a.html | B2:f | and the extended Euclidean algorithm produces that $x$. Tab 2 turns this into a method.
tabs_a.html | S1:mod | Each step is a congruence that Sheet 1 allows.
tabs_a.html | E1.T6 S1:mod | multiplying both sides by $x$ gives $x(ax') \equiv x \cdot 1 = x$ (Sheet 1, Theorem 6).
tabs_a.html | T2:unique | So $a^{-1}b^{-1}$ is an inverse of $ab$, and by Theorem 2 it is the inverse.
tabs_a.html | S6:phi S7:fermat | Sheet 6 counts the units, and Sheet 7 proves a theorem
tabs_a.html | T1:exists | because $20 = 2(9) + 2$ and $9 = 4(2) + 1$. By Theorem 1, an inverse exists.
tabs_a.html | T2:unique | <li>By Theorem 2 there is no other inverse from $0$ to $19$.
tabs_a.html | B2:f | replace step 2 by the extended Euclidean algorithm (<a href="#" onclick="goTab('t2'); return false;">tab 2</a>).
tabs_a.html | T1:exists | <p>Theorem 1 says when an inverse exists. This tab finds it,
tabs_a.html | T3:cancel | to cancel a factor safely (Theorem 3) and to solve a linear congruence
tabs_a.html | T4:one T5:g | first when $\gcd(a, n) = 1$ (Theorem 4) and then in general (Theorem 5). Try the solver first.
tabs_a.html | T2:unique | There is only one $1$ in the row, as Theorem 2 promises.
tabs_a.html | B3:z | <a href="#" onclick="goTab('t3'); return false;">tab 3</a> calls $4$ a zero divisor modulo $8$.
tabs_a.html | T1:exists | <p>The proof of Theorem 1 says that the $x$ in $ax + ny = 1$ is an inverse
tabs_a.html | S3:bez | of $a$. Sheet 3 found $x$ and $y$ with the extended Euclidean
tabs_a.html | S3:bez | <li>Fill in the table of Sheet 3: each row carries $x_k$ and $y_k$ with
tabs_a.html | S7:fermat B4:p | Fermat's little theorem (Sheet 7) gives $a^{-1} \equiv a^{p - 2} \pmod p$. Tab 4 previews it with
tabs_a.html | S1:mod | <p>Sheet 1 showed that $2 \cdot 3 \equiv 2 \cdot 0 \pmod 6$
tabs_a.html | T1:exists | Since $\gcd(c, n) = 1$, Theorem 1 gives an integer $c^{-1}$ with
tabs_a.html | E1.T6 S1:mod | From $ca \equiv cb$ and Sheet 1, Theorem 6: $c^{-1}(ca) \equiv c^{-1}(cb) \pmod n
tabs_a.html | T3:cancel | A second proof of Theorem 3, from Euclid's lemma, and what happens when $\gcd
tabs_a.html | E3.T5 S3:bez | Euclid's lemma in its general form (Sheet 3, Theorem 5) says: if $n$ divides a product and
tabs_a.html | E3.B4 S3:bez | $c' = c / g$ and $n' = n / g$, which are coprime (Sheet 3, tab 4).
tabs_a.html | T3:cancel | Since $\gcd(a, n) = 1$, Theorem 3 cancels the $a$: $x' \equiv a^{-1}b \pmod n$.
tabs_a.html | T4:one | <li>$\gcd(17, 60) = 1$, so by Theorem 4 there is exactly one solution modulo $60$.</li>
tabs_a.html | T4:one | When $g = 1$ this is Theorem 4 again. Example: $6x \equiv 9 \pmod{15}$ has $g =
tabs_a.html | S3:bez | $ax \equiv b \pmod n$ means $ax - ny = b$ for some integer $y$. Sheet 3 said when such an equation has solutions.
tabs_a.html | T4:one | divide everything by $g$ to reach a congruence that Theorem 4 solves, and then count how many classes modulo $n
tabs_a.html | E3.T4 S3:bez | By the solvability test (Sheet 3, Theorem 4), integers $x$ and $y$ with
tabs_a.html | E3.B4 S3:bez T4:one | Dividing $a$ and $n$ by their GCD leaves a coprime pair (Sheet 3, tab 4), so $\gcd(a', n') = 1$. By Theorem 4, $a'
tabs_a.html | E1.T2 S1:mod | $m = qg + k$ with $0 \le k &lt; g$ (Sheet 1, Theorem 2). Then $x = x_0 + k n' + q g n' = x_0
tabs_a.html | S3:bez | <strong>The same thing in Sheet 3's language.</strong>
tabs_a.html | E3.T6 S3:bez | with the $y$ ignored. Sheet 3, Theorem 6 lists all its solutions as
tabs_a.html | T5:g | gives the $g$ classes modulo $n$. Theorem 5 is that result read modulo $n$.
tabs_a.html | T4:one | $5 = 2(2) + 1$. By Theorem 4 there is exactly one solution modulo $26$.</li>
tabs_b.html | T6:zd | proves that every nonzero class is exactly one of them (Theorem 6), and proves that
tabs_b.html | T7:prime | are exactly the primes (Theorem 7). Look at the whole table first.
tabs_b.html | T1:exists | A class with $\gcd(a, 12) = 1$ has an inverse, by Theorem 1. A class with a larger GCD has a partner
tabs_b.html | T1:exists | When it is $1$, Theorem 1 gives an inverse, and an inverse rules out a partner
tabs_b.html | T1:exists | When it is larger, $n / g$ is a partner, and Theorem 1 rules out an inverse.
tabs_b.html | T1:exists | <strong>Case $g = 1$: $a$ is a unit.</strong> By Theorem 1, $a$ has an inverse $a^{-1}$.
tabs_b.html | T1:exists | <strong>Case $g &gt; 1$: $a$ is not a unit.</strong> Theorem 1 says that an inverse exists only when $\gcd(a, n)
tabs_b.html | S4:primes | Statement 3 for a prime $p$ is the rule promised in Sheet 4: modulo a prime, a product is $0$ only when one
tabs_b.html | T6:zd | Statements 2 and 3 are the same by Theorem 6: "every nonzero class is a unit" and "no nonzero
tabs_b.html | T1:exists | So $\gcd(a, p) = 1$, and by Theorem 1, $a$ has an inverse.</p></div></div>
tabs_b.html | E4.B1 S4:primes | $n = cd$ with $1 &lt; c &lt; n$ and $1 &lt; d &lt; n$ (Sheet 4, tab 1).
tabs_b.html | T6:zd | So $c$ is a zero divisor, and by Theorem 6 it is not a unit.
tabs_b.html | T6:zd | So statements 1 and 2 are equivalent, and by Theorem 6 so is statement 3.
tabs_b.html | E4.T4 S4:primes | By Euclid's lemma (Sheet 4, Theorem 4), $p \mid a$ or $p \mid b$
tabs_b.html | S4:primes | and it is the reason Sheet 4 proved the lemma.
tabs_b.html | S1:mod | are written $\mathbb{Z}/n\mathbb{Z}$ (Sheet 1).
tabs_b.html | T7:prime | is called a <strong>field</strong>. Theorem 7 says: $\mathbb{Z}/n\mathbb{Z}$ is a field exactly
tabs_b.html | B4:p | In a field, every rule of fraction arithmetic holds. Tab 4 uses that:
tabs_b.html | S6:phi | <span class="beyond-badge">preview of Sheet 6</span>
tabs_b.html | T1:exists | <p>By Theorem 1, counting the units modulo $n$ means counting the
tabs_b.html | S6:phi | That count is called Euler's totient function, $\varphi(n)$, and Sheet 6 is about it.
tabs_b.html | S6:phi S9:rsa | Sheet 6 proves $\varphi(pq) = (p - 1)(q - 1)$ for distinct primes $p$ and $q$, and Sheet 9 builds the RSA key from exactly that number.
tabs_b.html | B2:f | By the extra-depth rule of <a href="#" onclick="goTab('t2'); return false;">tab 2</a>, what follows is $x \equiv y \pmod 4$.
tabs_b.html | T7:prime | That step is valid modulo a prime (Theorem 7) and fails modulo $6$, $8$, $12$ and every other
tabs_b.html | T6:zd | which is greater than $1$. By Theorem 6, $14$ is a zero divisor and not a unit.
tabs_b.html | T7:prime | every nonzero class has an inverse (Theorem 7), so you can divide by anything except $0$.
tabs_b.html | T8:sqrt T9:wilson | has only the solutions $\pm 1$ (Theorem 8), and $(p - 1)! \equiv -1$, Wilson's theorem (Theorem 9). Pair up the inverses first.
tabs_b.html | T4:one | The result is the one class $x$ with $bx \equiv a$ (Theorem 4).
tabs_b.html | B1:i | because $bd$ is a unit with $(bd)^{-1} = b^{-1} d^{-1}$ (tab 1).
tabs_b.html | T4:one | $x \equiv 4 \pmod 7$, and by Theorem 4 there is no other solution.
tabs_b.html | T7:prime | Then a product is $0$ modulo $p$, and Theorem 7 says a factor must be $0$.
tabs_b.html | T7:prime | <strong>A factor is $0$.</strong> By Theorem 7, statement 3, a product is $0$ modulo a prime
tabs_b.html | T8:sqrt | cannot be paired with a different partner are $1$ and $p - 1$, by Theorem 8. What is left is $1 \cdot (p - 1) \equiv -1$.
tabs_b.html | T7:prime | Let $a$ be a class from $2$ to $p - 2$. By Theorem 7, $a$ has an inverse $a^{-1}$ from $0$ to $p - 1$.
tabs_b.html | T8:sqrt | If $a^{-1} \equiv a$, then $a^2 \equiv 1$, and by Theorem 8, $a \equiv 1$ or $a \equiv p - 1$.
tabs_b.html | B1:i | and the partner of $a^{-1}$ is $a$ (tab 1, rule 1). So the $p - 3$ middle classes split
tabs_b.html | T9:wilson | <strong>Together with Theorem 9</strong> this is a test: for $n &gt; 4$, $n$ is
tabs_b.html | S7:fermat | <p><strong>Sheet 7: Fermat's little theorem</strong> says $a^{p - 1}
tabs_b.html | S6:phi B3:z | <p><strong>Sheet 6: Euler's totient function.</strong> Tab 3 counted the units modulo $n$. Sheet 6 finds a formula
tabs_b.html | S7:fermat | and Sheet 7 extends Fermat's theorem to
tabs_b.html | S9:rsa | <p style="margin-bottom:0;"><strong>Sheet 9: RSA.</strong> A key is built from two primes $p$
tabs_b.html | B2:f | found by the extended Euclidean algorithm of <a href="#" onclick="goTab('t2'); return false;">tab 2</a>. Toy sizes: $p = 5$, $q = 11$
tabs_b.html | T8:sqrt | <li><strong>Using Theorem 8 for a composite modulus.</strong>
tabs_b.html | T9:wilson | In the proof of Theorem 9 these two classes are their own inverses, which
tabs_b.html | T9:wilson | <li>$13$ is prime, so Wilson's theorem (Theorem 9) applies: $12! \equiv -1 \pmod{13}$.</li>
tabs_b.html | T1:exists | color:var(--green-dark);">Theorem 1</span>
tabs_b.html | T4:one | color:var(--green-dark);">Theorem 4</span>
tabs_b.html | T5:g | color:var(--green-dark);">Theorem 5</span>
tabs_b.html | T6:zd | color:#8B6914;">Theorem 6</span>
tabs_b.html | T8:sqrt | color:var(--green-dark);">Theorem 8, and where it stops</span>
tabs_b.html | T9:wilson | color:#8B6914;">Theorem 9</span>
tabs_b.html | T1:exists | <li>$\gcd(3, 14) = 1$. By Theorem 1 an inverse exists. Scan:
tabs_b.html | T1:exists | <li>$\gcd(6, 14) = 2$. By Theorem 1 there is no inverse. Every product $6x$ is even,
tabs_b.html | B1:i | also says that $11$ is the inverse of $19$ (tab 1, rule 1). So $19^{-1} = 11$
tabs_b.html | T4:one | <li>$\gcd(3, 7) = 1$, so Theorem 4 applies: exactly one solution, $x \equiv 3^{-1}
tabs_b.html | S8:crt | $x \equiv 4 \pmod 7$ and $x \equiv 5 \pmod{11}$. Sheet 8 will ask for one $x$ that satisfies both at the
tabs_b.html | T5:g | <li>$g = \gcd(12, 30) = 6$, and $6 \mid 18$. By Theorem 5 there are exactly $6$ solutions modulo $30$.</li>
tabs_b.html | T5:g | <li>$g = \gcd(8, 20) = 4$, and $4 \nmid 6$. By Theorem 5 there is no solution.</li>
tabs_b.html | B1:i | <li>By the rule $(ab)^{-1} \equiv a^{-1} b^{-1}$ (tab 1): $21^{-1} \equiv 9 \cdot 15 = 135$.</li>
tabs_b.html | T8:sqrt | <li>Modulo a prime, this would force $x \equiv \pm 1$ (Theorem 8). Modulo $15$ it does not:
tabs_b.html | B4:p | both appear in $5!$, which is the converse in <a href="#" onclick="goTab('t4'); return false;">tab 4</a> at work.
tabs_b.html | T5:g | the whole alphabet is sent to two letters. By Theorem 5, each congruence $13x \equiv y - 3$ has $13$ solutions
tabs_b.html | T4:one S9:rsa | works exactly when $a$ is a unit modulo $26$, by Theorem 4. This is a toy: RSA (Sheet 9) uses the same idea,
tabs_b.html | T8:sqrt | which is why division, Theorem 8 and Wilson's theorem all work there and fail elsewhere.
practice.html | S6:phi B3:z | <p><strong>Sheet 6: Euler's Totient Function.</strong> Tab 3 counted the units modulo $n$ for a few values of
practice.html | S6:phi | and called the count $\varphi(n)$. Sheet 6 finds the formula:
practice.html | S7:fermat | Fermat's little theorem and Euler's theorem (Sheet 7), which give the third way to find an inverse
practice.html | B4:p S8:crt S9:rsa | that tab 4 previewed, the Chinese remainder theorem (Sheet 8), and RSA (Sheet 9), whose private key is an inverse found with the
practice.html | S10:prob | Sheet 10 is a side branch on probability in cryptography.
fc_data.txt | T2:unique | is well defined because all inverses of $a$ are congruent modulo $n$ (Theorem 2). Modulo $7$, $3^{-1} = 5$.
fc_data.txt | T1:exists | <strong>Exactly when $\gcd(a, n) = 1$ (Theorem 1).</strong> So $3$ has one modulo $7$ and $4$ has
fc_data.txt | E3.T1 S3:bez | is a multiple of $\gcd(a, n)$ (Sheet 3, Theorem 1), so $\gcd(a, n) \mid 1$.
fc_data.txt | T2:unique | <strong>One class: any two inverses are congruent modulo $n$ (Theorem 2).</strong>
fc_data.txt | T3:cancel | find ||| Cancellation (Theorem 3) |||
fc_data.txt | T4:one | <strong>Exactly one solution modulo $n$: $x \equiv a^{-1} b$ (Theorem 4).</strong>
fc_data.txt | T5:g | find ||| $ax \equiv b \pmod n$ in general (Theorem 5) |||
fc_data.txt | S3:bez T4:one | <strong>Dividing $a$ and $n$ by their GCD leaves a coprime pair (Sheet 3).</strong> So Theorem 4 applies to
fc_data.txt | T7:prime | zd ||| Theorem 7 ||| <strong>$n$ is prime exactly when every nonzero
fc_data.txt | T1:exists | so it is $1$.</strong> Then Theorem 1 gives an inverse.
fc_data.txt | T7:prime | is a field exactly when $n$ is prime (Theorem 7). It is also written $\mathbb{F}_p$.
fc_data.txt | S6:phi | $\varphi(15) = 8$. Sheet 6 finds the formula.
fc_data.txt | T8:sqrt | pm ||| Theorem 8 ||| <strong>Modulo a prime $p$, $x^2 \equiv 1$ only
fc_data.txt | T7:prime | and a factor must be $0$ (Theorem 7).
fc_data.txt | T8:sqrt | <strong>$1, 3, 5, 7$: four of them.</strong> Theorem 8 needs a prime.
fc_data.txt | T8:sqrt | $a^{-1} \equiv a$ means $a^2 \equiv 1$, and Theorem 8 gives $a \equiv \pm 1$.
fc_data.txt | T9:wilson | pm ||| Wilson's theorem (Theorem 9) |||
fc_data.txt | T8:sqrt | What is left is $1 \cdot (p - 1) \equiv -1$. Theorem 8 says the pairs never contain a class twice.
fc_data.txt | S7:fermat | pm ||| Fermat's little theorem (preview, Sheet 7) |||
fc_data.txt | T5:g | $g = \gcd(8, 20) = 4$ does not divide $6$ (Theorem 5).
content_data.py | T1:exists | "exp": r"Theorem 1: an inverse exists if and only if $\gcd(a, n) = 1
content_data.py | T1:exists | {"q": r"In the proof of Theorem 1, where does the inverse come from when $\gcd(a, n
content_data.py | S3:bez | "exp": r"B&eacute;zout's identity (Sheet 3) gives integers $x$ and $y$ with $ax + ny = 1$
content_data.py | T2:unique | {"q": r"What does Theorem 2, the uniqueness of the inverse, say?"
content_data.py | T3:cancel | "exp": r"Theorem 3: cancelling $c$ is multiplying by $c^{-1}$, which
content_data.py | T5:g | "exp": r"Theorem 5: when $g \mid b$ there are exactly $g$ solutions
content_data.py | T4:one | One solution is the special case $g = 1$ (Theorem 4).
content_data.py | T7:prime | {"q": r"Theorem 7 says that $n$ is prime exactly when"
content_data.py | T8:sqrt | "exp": r"Theorem 8: $(x - 1)(x + 1) \equiv 0$, and modulo a prime a
content_data.py | T9:wilson | "exp": r"Theorem 9: $(p - 1)! \equiv -1 \pmod p$. The value is $-1$,
content_data.py | T1:exists | "exp": r"$\gcd(4, 10) = 2$, so by Theorem 1 the class $4$ has no inverse.
content_data.py | T5:g | "exp": r"$g = \gcd(6, 15) = 3$ divides $9$, so Theorem 5 promises three solutions.
content_data.py | T5:g | "exp": r"By Theorem 5 a solution exists only when $g = \gcd(a, n)$ divides
content_data.py | T6:zd | "exp": r"$\gcd(8, 12) = 4 &gt; 1$, so by Theorem 6 the class $8$ is a zero divisor, with partner $12
content_data.py | T8:sqrt | besides $1$ and $14 \equiv -1$. Theorem 8 limits the solutions to $\pm 1$ only for a prime
content_data.py | T1:exists | "sol": r"$\gcd(9, 24) = 3$, so by Theorem 1 there is no inverse.
content_data.py | T1:exists | $9 = 2(4) + 1$. So an inverse exists by Theorem 1. It is $11$: $35 \cdot 11 = 385 = 8 \cdot 48 + 1$
content_data.py | T5:g | "sol": r"$g = 2$, and $2 \mid 6$, so by Theorem 5 there are exactly $2$ solutions.
content_data.py | T5:g | and $3 \mid 6$, so there are exactly $3$ solutions (Theorem 5). They are $x \equiv 3, 10, 17$
content_data.py | T5:g | "sol": r"$g = \gcd(10, 25) = 5$, and $5 \nmid 4$. By Theorem 5 there is no solution:
content_data.py | T6:zd | "sol": r"$\gcd(6, 15) = 3 &gt; 1$, so by Theorem 6 it is a zero divisor.
content_data.py | T8:sqrt | $13^2 = 169 = 8 \cdot 21 + 1$. Theorem 8 gives only two for a prime modulus, and $21 = 3
content_data.py | T8:sqrt | "sol": r"$13$ is prime, so by Theorem 8 the only solutions are $x \equiv 1$ and $x \equiv
content_data.py | T3:cancel | "sol": r"$\gcd(4, 10) = 2$, so Theorem 3 does not apply. Counterexample:
content_data.py | T3:cancel | "sol": r"$\gcd(5, 12) = 1$, so by Theorem 3 the factor $5$ can be cancelled:
content_data.py | T8:sqrt | A class is its own inverse exactly when $a^2 \equiv 1$, and by Theorem 8 that happens only for $a \equiv \pm 1$ modulo a
content_data.py | T8:sqrt | "sqrt1p": "Modulo a prime, Theorem 8 says which two classes square to 1."
content_data.py | E3.T2 S3:bez | "Sheet 3, Theorem 2."]
content_data.py | E3.T1 S3:bez | "Sheet 3, Theorem 1, and the only positive divisor of $1$
content_data.py | E1.T6 S1:mod | "Sheet 1, Theorem 6: congruences can be multiplied."]
content_data.py | E1.T6 S1:mod | "Sheet 1, Theorem 6 again."]
content_data.py | T1:exists | [r"By Theorem 1, $c$ has an inverse: an integer $c^{-1}$ with $c^
content_data.py | T1:exists | "The GCD condition is exactly what Theorem 1 needs."]
content_data.py | E1.T6 S1:mod | "Sheet 1, Theorem 6."]
content_data.py | T1:exists | and by Theorem 1, $a$ has an inverse.", "Rule out $p$, then apply Theorem 1."]
content_data.py | S4:primes | "Start the other direction with the definition of composite (Sheet 4)."]
content_data.py | T6:zd | [r"By Theorem 6, a zero divisor is not a unit, so modulo a composite
content_data.py | T7:prime | [r"Let $a$ be a class from $2$ to $p - 2$. By Theorem 7 it has an inverse $a^{-1}$ from $0$ to $p - 1$."
content_data.py | T8:sqrt | because $a^2 \equiv 1$ would force $a \equiv \pm 1$ by Theorem 8."
content_data.py | T1:exists | ["t1", r"State and prove Theorem 1: an inverse exists exactly when $\gcd(a, n) = 1$,
app.js | T1:exists T2:unique | Theorem 1 promised an inverse, and Theorem 2 says there is
app.js | T1:exists | <span class="no">the 1 never appears</span> (Theorem 1). '
app.js | B3:z | ' is a zero divisor modulo ' + n + ' (tab 3).'
app.js | T5:g | By Theorem 5 there is no solution: every value of '
app.js | T4:one | ', so Theorem 4 applies: exactly one solution, '
app.js | T5:g | ', so Theorem 5 gives exactly ' + g + ' solutions. '
app.js | T7:prime | ' all have inverses') + ' (Theorem 7). A product of two nonzero classes is never 0.'
app.js | T6:zd | Each nonzero class is one or the other (Theorem 6), and the zero divisors are the classes that share
app.js | T8:sqrt | ' own inverse (Theorem 8). What is left is '
app.js | B4:p | (the converse of Wilson\'s theorem in tab 4).'
'''
REF_SRC = {'body_top.html': body_top, 'tabs_a.html': tabs_a, 'tabs_b.html': tabs_b, 'practice.html': practice, 'fc_data.txt': fc, 'content_data.py': cdata,
           'app.js': re.sub(r'/\*.*?\*/', ' ', appjs, flags=re.S)}
REF_WORD = {'T': r'Theorems? ', 'B': r'[Tt]abs? ', 'S': r'Sheets? (?:\d+ (?:and|to) )?'}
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
    rest = re.sub(r'fc-title">Theorem \d:|proof-head">Proof of Theorem \d|\|\|\| Theorem \d:|"ref": "tab \d"|# Sheet 5 data', ' ', rest)     # headings, flashcard titles and quiz tags have their own checks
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
A(sorted(int(n_) for n_ in set(re.findall(r'Theorem (\d)\b', fc))) == list(range(1, 10)), 'each of the nine theorems is named on at least one flashcard')
FC_THM = {3: 'Cancellation (Theorem 3)', 5: '$ax \\equiv b \\pmod n$ in general (Theorem 5)', 6: 'Theorem 6: unit or zero divisor', 7: 'Theorem 7', 8: 'Theorem 8', 9: "Wilson's theorem (Theorem 9)"}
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

# ───────── 10f. dated facts and sources, as read for this build (2026-12-14); each is on the educator review list ─────────
said(tabs_b, 'The theorem is named after John Wilson, an English mathematician of the 18th century. Edward Waring published the statement in 1770 without a proof, and Joseph-Louis Lagrange gave the first proof in 1771.')

# ───────── 11. cross-references ─────────
SHEET_THEOREMS = {1: 6, 2: 6, 3: 7, 4: 9}               # how many theorems Sheets 1 to 4 have
allsrc = [('body_top.html', body_top), ('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b), ('practice.html', practice), ('fc_data.txt', fc), ('content_data.py', cdata)]
for name, s_ in allsrc:
    for mm in re.finditer(r"goTab\('t(\d)'\)[^>]*>([^<]*)<", s_):
        A(('tab ' + mm.group(1)) in mm.group(2) or not re.search(r'tab \d', mm.group(2)), '%s: a link to tab %s is labelled "%s"' % (name, mm.group(1), mm.group(2)))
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
A('SHEET 5 OF 10' in body_top and body_top.count('class="rm-chip') == 10 and body_top.count('rm-chip here') == 1, 'the header says Sheet 5 of 10 and the roadmap has ten chips, one of them marked')
for n_, title in ((6, "Euler's Totient Function"),):
    A('Sheet %d: %s' % (n_, title) in practice, 'the next sheet is named in "What comes next"')

# ───────── 12. reviewed numbers: nothing with a number in it changes without a new reading ─────────
# Sections 1 to 11 test what can be computed. What is left (a general statement such as n >= 2, a number in running
# text, a quiz distractor) was read by a person. This section records, unit by unit, a fingerprint of every statement
# and every plain-text number, in reviewed_numbers.txt. If a unit's fingerprint changes, the check fails and names the
# unit: reread it, then run "python3 -B verify.py --pin" to record the new state. NT5_NO_PINS=1 skips this section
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
elif not os.environ.get('NT5_NO_PINS'):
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
KIT_COUNTS = {'keys': 23,
              'key rows': 53,
              'key notes': 3,
              'keys left as sentences': 1,
              'links': 56,
              'links to other sheets': 15,
              'citations left as text': 25,
              'statements stored': 8,
              'chains stacked': 5}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=5)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))

print('%d checks, %d statements evaluated by the scanner, %d statements with numbers left to other checks' % (checks, scanned, len(leftover)))
print('lists: %d %s; claim sentences: %d; division lines: %d in %d runs; tables: %d; products with exponents: %d' % (lists_seen, list_kinds, claims, all_lines, runs, tables_rebuilt, power_products))
if fails:
    print('FAILED: %d' % len(fails))
    for f_ in fails:
        print('  -', f_)
    sys.exit(1)
print('all checks passed')
