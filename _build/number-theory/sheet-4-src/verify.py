#!/usr/bin/env python3
"""Check the mathematics in Number Theory 4: Primes and Unique Factorization.

0. The generated parts (body_top.html, tabs_a.html, tabs_b.html) match what build_parts.py makes from the templates.
1. Structured data: every drill answer is recomputed from its numbers; proof-builder orders are valid.
2. Scanner: every statement inside $...$ anywhere in the sheet is read. Each side of a chain that is purely numeric is
   evaluated, and the numeric sides must agree: 360 = 2^3 \\cdot 3^2 \\cdot 5, \\tau(360) = (3 + 1)(2 + 1)(1 + 1) = 24,
   v_2(360) = 3, \\pi(100) = 25, 7^2 = 49 \\le 97, 6 \\nmid 4, 2 \\cdot 3 \\equiv 0 \\pmod 6, 5! = 120. \\tau, v_p and \\pi are
   computed by counting, not by the formulas the sheet teaches. Aligned displays are read as one chain.
   A purely numeric statement the scanner cannot read is reported, so nothing numeric is skipped silently.
   A product that is written with exponents has to have prime bases, unless it is on the short reviewed list.
3. Division lines: every printed line A = q(B) + r has 0 <= r < B, and the lines printed for one number form a complete
   trial division (the primes in order, up to the first that divides or up to the square root) or Euclid's remainders.
4. Tables: the Euclid table, the table of pi(x), the divisor-test table and the exponent tables are rebuilt.
5. Lists: every list of three or more numbers is recognised (all the primes in a range, all the divisors of a number,
   equally spaced numbers, a list named in the reviewed set) or reported.
6. Sentences that call a number prime or composite; quiz keys; theorems and stated facts by brute force;
   cheat-sheet figure labels; sentences tied to computed values; cross-references; fingerprints of every unit.
Usage: python3 -B verify.py            (exit code 1 on any failure)
       python3 -B verify.py --leftover  (also list the statements with numbers that no check evaluates)
       python3 -B verify.py --pin       (record the fingerprints after a full reading)
Set NT4_SKIP_SYNC=1 to skip step 0 (used by the planted-error tests, which change the generated parts on purpose).
NT4_FAST=1 skips the brute-force theorem checks, NT4_NO_PINS=1 skips the fingerprints."""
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

# ───────── number helpers (written separately from nt4.py and from the page's JavaScript) ─────────
LIMIT = 1_100_000
_s = bytearray([1]) * (LIMIT + 1)
_s[0] = _s[1] = 0
for _i in range(2, math.isqrt(LIMIT) + 1):
    if _s[_i]:
        _s[_i * _i::_i] = bytearray(len(range(_i * _i, LIMIT + 1, _i)))
PRIMES = [i for i in range(LIMIT + 1) if _s[i]]            # by the sieve of Eratosthenes
PCOUNT = list(itertools.accumulate(_s))                    # PCOUNT[x] = number of primes up to x
def is_prime(n):
    if n <= LIMIT:
        return n >= 2 and bool(_s[n])
    assert n <= LIMIT * LIMIT
    return all(n % p for p in itertools.takewhile(lambda p: p * p <= n, PRIMES))
def fac(n):
    """{prime: exponent} for n >= 1, dividing by the sieve's primes."""
    out, m = {}, n
    for p in PRIMES:
        if p * p > m:
            break
        while m % p == 0:
            out[p] = out.get(p, 0) + 1
            m //= p
    if m > 1:
        out[m] = out.get(m, 0) + 1
    return out
def flat(n):
    return [p for p, e in sorted(fac(n).items()) for _ in range(e)]
def vp(p, n):
    k = 0
    while n % p == 0:
        n //= p; k += 1
    return k
def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]
def ndiv(n):
    """The number of positive divisors, by counting (not by the formula of Theorem 8)."""
    return sum(2 if d * d < n else 1 for d in range(1, math.isqrt(n) + 1) if n % d == 0)
def lcm(a, b):
    return a * b // g(a, b)
def pf(n):
    """The prime-power form as it is typed in the sheet."""
    return ' \\cdot '.join('%d^%d' % (p, e) if e > 1 else str(p) for p, e in sorted(fac(n).items()))
def sep(n):
    """A number as the sheet prints it inside math: separators from five digits on."""
    return '{:,}'.format(n).replace(',', '{,}') if n >= 10000 else str(n)
def primes_in(lo, hi):
    return [p for p in range(max(lo, 2), hi + 1) if is_prime(p)]
def is_square(n):
    return n >= 0 and math.isqrt(n) ** 2 == n

# ───────── 0. generated parts are up to date ─────────
if not os.environ.get('NT4_SKIP_SYNC'):
    import build_parts
    for stem in ('body_top', 'tabs_a', 'tabs_b'):
        A(build_parts.expand(rd(stem + '.tpl.html'), stem)[0] == rd(stem + '.html'),
          stem + '.html is not what build_parts.py makes from ' + stem + '.tpl.html (run assemble.py, and edit the template, not the generated file)')

body_top, tabs_a, tabs_b, practice, fc = rd('body_top.html'), rd('tabs_a.html'), rd('tabs_b.html'), rd('practice.html'), rd('fc_data.txt')
cdata, appjs = rd('content_data.py'), rd('app.js')
NAMES = {id(body_top): 'body_top.html', id(tabs_a): 'tabs_a.html', id(tabs_b): 'tabs_b.html', id(practice): 'practice.html', id(fc): 'fc_data.txt', id(cdata): 'content_data.py'}
fcards = fc.strip().split('\n---\n')

# ───────── 1. structured data ─────────
def div_line(n, p):
    return '$%d = %d(%d) + %d$' % (n, n // p, p, n % p)
def trial_primes(n):
    """The primes a trial division of n uses: up to the first that divides n, or all with p*p <= n."""
    out = []
    for p in PRIMES:
        if p * p > n:
            break
        out.append(p)
        if n % p == 0:
            break
    return out
VERIFIED_DRILL = {}
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k, typ, q, sol = d['kind'], d['type'], d['q'], d['sol']
    A(typ in ('num', 'pair', 'tf') and (typ != 'tf' or isinstance(d['ans'], bool)) and (typ != 'pair' or (len(d['ans']) == 2 and len(d['labels']) == 2)), lab + ': type and answer shape')
    A(typ == 'tf' or k in C.DRILL_HINT, lab + ': a hint exists for this kind')
    ver = VERIFIED_DRILL.setdefault(i + 1, set())
    if k == 'isprime':
        n = d['n']
        A(typ == 'tf' and d['ans'] == is_prime(n) and q == '$%d$ is prime.' % n, lab)
        if is_prime(n):
            A(', '.join(div_line(n, p) for p in trial_primes(n)) in sol, lab + ': the solution prints every division line')
            top = trial_primes(n)[-1]; nxt = PRIMES[PRIMES.index(top) + 1]
            A('$%d^2 = %d \\le %d$ and $%d^2 = %d &gt; %d$' % (top, top * top, n, nxt, nxt * nxt, n) in sol, lab + ': the solution prints the bound')
        else:
            p = min(fac(n))
            A('$%d = %d \\cdot %d$' % (n, p, n // p) in sol and is_prime(n // p), lab + ': the solution prints the factorization')
        ver.update([n])
    elif k == 'spf':
        n = d['n']; p = min(fac(n))
        A(typ == 'num' and d['ans'] == p and not is_prime(n) and '$%d$' % n in q, lab)
        A(', '.join(div_line(n, r) for r in trial_primes(n)).replace(', $%d = %d(%d) + 0$' % (n, n // p, p), ', and $%d = %d(%d) + 0$' % (n, n // p, p)) in sol, lab + ': the solution prints every division line')
        A('$%d = %d \\cdot %d$' % (n, p, n // p) in sol and 'the answer is $%d$' % p in sol, lab + ': the solution prints the factorization and the answer')
        ver.update([n, p])
    elif k == 'bound':
        n = d['n']; top = max(p for p in PRIMES[:200] if p * p <= n); nxt = PRIMES[PRIMES.index(top) + 1]
        A(typ == 'num' and d['ans'] == top and '$%d$' % n in q, lab)
        A('$%d^2 = %d \\le %d$ and $%d^2 = %d &gt; %d$' % (top, top * top, n, nxt, nxt * nxt, n) in sol and 'primes up to $%d$' % top in sol, lab + ': the solution prints the bound')
        ver.update([n, top])
    elif k == 'vp':
        n, p = d['n'], d['p']
        A(typ == 'num' and d['ans'] == vp(p, n) and '$v_%d(%d)$' % (p, n) in q and is_prime(p), lab)
        A('$%d = %s$' % (n, pf(n)) in sol, lab + ': the solution prints the prime-power form')
    elif k == 'lemma_sq':
        A(typ == 'tf' and d['ans'] is True and all(a % p == 0 for p in PRIMES[:25] for a in range(1, 400) if (a * a) % p == 0), lab + ': brute force')
    elif k == 'tau':
        n = d['n']
        A(typ == 'num' and d['ans'] == ndiv(n) and ('$%d$' % n in q or '$%s$' % pf(n) in q), lab)
        A('$' + ''.join('(%d + 1)' % e for _, e in sorted(fac(n).items())) + ' = %d$' % ndiv(n) in sol, lab + ': the solution prints the count')
        ver.update([n, ndiv(n)])
    elif k == 'euclid':
        L = d['list']; N = math.prod(L) + 1; f = flat(N)
        A(typ == 'pair' and all(is_prime(p) for p in L) and len(f) == 2 and d['ans'] == f, lab)
        A('the list $%s$' % ', '.join(map(str, L)) in q and '$N = %s + 1 = %d$' % (' \\cdot '.join(map(str, L)), N) in q, lab + ': the question prints the list and N')
        A('$%d = %d \\cdot %d$' % (N, f[0], f[1]) in sol and 'Neither $%d$ nor $%d$ is on the list' % tuple(f) in sol and not set(f) & set(L), lab + ': the solution prints the factorization')
        ver.update(L + [N] + f)
    elif k == 'divides':
        dd, n = d['d'], d['n']
        A(typ == 'tf' and d['ans'] == (n % dd == 0) and q == '$%s$ divides $%s$.' % (pf(dd), pf(n)), lab)
        if n % dd == 0:
            A('The other factor is $%s = %d$' % (' \\cdot '.join(map(str, flat(n // dd))), n // dd) in sol, lab + ': the solution prints the other factor')
        else:
            A('$%d = %d(%d) + %d$' % (n, n // dd, dd, n % dd) in sol, lab + ': the solution prints the division')
            bad = [p for p in fac(dd) if vp(p, dd) > vp(p, n)]
            A(len(bad) == 1 and 'The exponent of $%d$ on the left is $%d$, larger than the $%d$ on the right' % (bad[0], vp(bad[0], dd), vp(bad[0], n)) in sol, lab + ': the solution names the exponent that is too large')
        ver.update([dd, n])
    elif k == 'count':
        P = primes_in(d['lo'], d['hi'])
        A(typ == 'num' and d['ans'] == len(P) and 'from $%d$ to $%d$' % (d['lo'], d['hi']) in q and '$%s$' % ', '.join(map(str, P)) in sol, lab)
        odd_comp = [n for n in range(d['lo'], d['hi'] + 1) if n % 2 and not is_prime(n)]
        A(all(re.search(r'\$%d = \d+ \\cdot \d+\$' % n, sol) for n in odd_comp), lab + ': every odd composite in the range is factored in the solution')
        ver.update(P + [d['lo'], d['hi']])
    elif k == 'gcdlcm':
        a, b = d['a'], d['b']
        A(typ == 'pair' and d['ans'] == [g(a, b), lcm(a, b)] and '$a = %s$ and $b = %s$' % (pf(a), pf(b)) in q, lab)
        A('$\\gcd(a, b) = %s = %d$' % (pf(g(a, b)), g(a, b)) in sol and '$\\operatorname{lcm}(a, b) = %s = %d$' % (pf(lcm(a, b)), lcm(a, b)) in sol, lab + ': the solution prints both')
    elif k == 'lemma_comp':
        dd, a, b = d['d'], d['a'], d['b']
        A(typ == 'tf' and d['ans'] is False and not is_prime(dd) and (a * b) % dd == 0 and a % dd and b % dd, lab)
        A(q == 'If $%d \\mid ab$, then $%d \\mid a$ or $%d \\mid b$.' % (dd, dd, dd) and '$%d \\mid %d \\cdot %d$, but $%d \\nmid %d$ and $%d \\nmid %d$' % (dd, a, b, dd, a, dd, b) in sol, lab + ': text')
    elif k == 'semi':
        n = d['n']; f = flat(n)
        A(typ == 'pair' and len(f) == 2 and d['ans'] == f and '$%d$' % n in q and '$%d = %d \\cdot %d$' % (n, f[0], f[1]) in sol, lab)
        top = max(p for p in PRIMES[:200] if p * p <= n)
        A('reaches it at $%d$, the last prime with $p^2 \\le %d$' % (top, n) in sol and top == f[0], lab + ': the last prime to test')
        ver.update([n] + f)
    elif k == 'euclid_notprime':
        L = d['list']; N = math.prod(L) + 1
        A(typ == 'tf' and d['ans'] is False and all(is_prime(p) for p in L) and not is_prime(N), lab)
        A('The list $%s$ gives $N = %d = %s$' % (', '.join(map(str, L)), N, pf(N)) in sol, lab + ': the solution prints the counterexample')
        ver.update(L + [N])
    elif k == 'sqmult':
        n = d['n']; kk = next(k_ for k_ in range(1, n + 1) if is_square(n * k_))
        A(typ == 'num' and d['ans'] == kk and '$%dk$' % n in q, lab)
        A('$%d = %s$' % (n, pf(n)) in sol and '$k = %d$' % kk in sol and '$%d = %d^2$' % (n * kk, math.isqrt(n * kk)) in sol, lab + ': the solution prints the form, k and the square')
        ver.update([n, kk])
    elif k == 'pi':
        x = d['x']; P = primes_in(2, x)
        A(typ == 'num' and d['ans'] == len(P) == PCOUNT[x] and '$\\pi(%d)$' % x in q and '$%s$' % ', '.join(map(str, P)) in sol, lab)
        ver.update(P + [x])
    elif k == 'twobig':
        A(typ == 'tf' and d['ans'] is False and all(sum(1 for p in fac(n) if p * p > n) <= 1 for n in range(2, 20000)), lab + ': brute force below 20000')
    elif k == 'odddiv':
        n = d['n']; cnt = sum(1 for x in divisors(n) if x % 2)
        A(typ == 'num' and d['ans'] == cnt and '$%s$' % pf(n) in q, lab)
        A('$' + ''.join('(%d + 1)' % e for p, e in sorted(fac(n).items()) if p != 2) + ' = %d$' % cnt in sol, lab + ': the solution prints the count')
    else:
        A(False, lab + ': unknown drill kind ' + k)
A(len(C.DRILL) == 20 and 'All 20' in practice and 'Twenty prompts' in practice, 'twenty drill items, as the drill tab says')
for p in C.PROOFS:
    n_ = len(p['steps'])
    A(p['ref'] in ('t1', 't2', 't3', 't4', 't5') and 5 <= n_ <= 7 and all(len(s) == 2 and s[0] and s[1] for s in p['steps']), p['title'] + ': shape')
    A(all(sorted(alt) == list(range(n_)) and alt != list(range(n_)) for alt in p['alt']), p['title'] + ': each alternative order is a different arrangement of the same lines')
A(len(C.PROOFS) == 5 and 'Five proofs' in practice, 'five proofs, as the proof builder tab says')
A(len(C.CHECKLIST) == 12 and '0 of 12 mastered' in practice and all(c[0] in ('t1', 't2', 't3', 't4', 't5') for c in C.CHECKLIST), 'twelve checklist lines')
A(len(fcards) == 60 and all(len(c.split(' ||| ')) == 3 and c.split(' ||| ')[0] in C.FC_TOPICS for c in fcards), 'sixty flashcards with known topic codes')
for qid in ('qa', 'qb'):
    A(len(C.QUIZ[qid]) == 10 and all(len(q['opts']) == 4 and len(set(q['opts'])) == 4 and re.fullmatch(r'tab [1-5]', q['ref']) for q in C.QUIZ[qid]), qid + ': ten questions with four different options')

# ───────── 2. scanner ─────────
FN = {'GCD': lambda x, y: g(x, y), 'LCM': lambda x, y: lcm(abs(x), abs(y)), 'MIN': min, 'MAX': max}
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
    for _ in range(3):
        e = re.sub(r'\\d?frac\{([^{}]+)\}\{([^{}]+)\}', r'((\1)/(\2))', e)
    e = re.sub(r'\|(-?\d+)\|', lambda m: str(abs(int(m.group(1)))), e)
    def fn(m):
        try:
            return str(FN[m.group(1)](int(m.group(2)), int(m.group(3))))
        except ValueError:
            return m.group(0)
    e = re.sub(r'(GCD|LCM|MIN|MAX)\[(-?\d+)\|(-?\d+)\]', fn, e)
    # counting functions with a number inside: the value is found by counting
    def inner(s):
        v = _val_plain(s)
        return int(v) if v is not None and v.denominator == 1 and v >= 1 else None
    def tau_(m):
        v = inner(m.group(1)); return str(ndiv(v)) if v and v <= 10 ** 7 else m.group(0)
    def vp_(m):
        v = inner(m.group(2)); p = int(m.group(1)); return str(vp(p, v)) if v and is_prime(p) else m.group(0)
    def pi_(m):
        v = inner(m.group(1)); return str(PCOUNT[v]) if v and v <= LIMIT else m.group(0)
    def sqrt_(m):
        v = inner(m.group(1)); return str(math.isqrt(v)) if v and is_square(v) else m.group(0)
    e = re.sub(r'\\tau\(([^()]+)\)', tau_, e)
    e = re.sub(r'v_\{?(\d+)\}?\(([^()]+)\)', vp_, e)
    e = re.sub(r'\\pi\(([^()]+)\)', pi_, e)
    e = re.sub(r'\\sqrt\{([^{}]+)\}', sqrt_, e)
    e = re.sub(r'(?<![\d.])(\d{1,2})!', lambda m: str(math.factorial(int(m.group(1)))), e)
    if any(int(x) > 4000 for x in re.findall(r'\^\{(\d+)\}', e)):
        return None                                        # 2^{136279841} is a number to name, not one to compute
    e = re.sub(r'\^\{([^{}]+)\}', r'**(\1)', e)
    e = re.sub(r'\^(\d)', r'**\1', e)
    if not re.fullmatch(r'[0-9.+\-*/() ]+', e) or not re.search(r'\d', e):
        return None
    e = re.sub(r'(\d|\))\s*\(', r'\1*(', e)          # 2(105) and (3 + 1)(2 + 1) mean multiplication
    e = re.sub(r'\)\s*(\d)', r')*\1', e)
    return re.sub(r'\d+(?:\.\d+)?', lambda m: "F('%s')" % m.group(0), e)
def _val_plain(s):
    """A plain arithmetic expression inside \\tau( ), v_p( ) or \\pi( ): digits, +, the dot of multiplication, powers."""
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
    """Split at commas and semicolons that are not inside brackets."""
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
            out[-1] += ' ' + r[1:].strip()            # an aligned row that starts with "&=" continues the chain above it
        else:
            out.append(r.replace('&', ' '))
    stmts = []
    for r in out:
        r = re.sub(r'\\(?:quad|qquad)(?![a-zA-Z])|\\text\{[^}]*\}|\\iff(?![a-zA-Z])|\\Longrightarrow|\\Rightarrow|\\implies|\\l?dots(?![a-zA-Z])', ' ; ', r)
        stmts += [p.strip().rstrip('.').strip() for p in split_top(protect(r))]
    return [s for s in stmts if s]
def letters(stmt):
    return re.search(r'[A-Za-z]', re.sub(r'\\[a-zA-Z]+|GCD|LCM|MIN|MAX', '', stmt)) is not None

# Statements printed false on purpose (outside the quiz distractors and the false drill statements): none in this sheet.
INTENDED_FALSE = set()
# \ln appears in one numeric statement; it is checked with floating point.
def ln_statement(stmt):
    if '\\ln' not in stmt or letters(stmt):
        return None
    sides = []
    for s in stmt.split('='):
        t = re.sub(r'\\left|\\right', '', s.replace('{,}', ''))
        t = re.sub(r'\^\{(\d+)\}', r'**\1', t)
        t = re.sub(r'\\ln\s*\(([^()]+)\)', r'LN(\1)', t)
        t = re.sub(r'\\ln\s*(\d+)', r'LN(\1)', t)
        t = re.sub(r'(\d)\s*LN', r'\1*LN', t)
        if not re.fullmatch(r'[0-9.+\-*/() LN]+', t):
            return None
        sides.append(eval(t, {'__builtins__': {}, 'LN': math.log}))
    if len(sides) < 2:
        return None
    return all(math.isclose(s, sides[0], rel_tol=1e-12) for s in sides)

scanned, unparsed, leftover = 0, [], []
def evaluate(stmt):
    """True / False when the statement could be checked, None when it has nothing numeric to compare."""
    if '\\ln' in stmt:
        return ln_statement(stmt)
    if '\\equiv' in stmt:
        mm = re.search(r'\\pmod\s*\{?(\d+)\}?|\(\\bmod\s*(\d+)\)', stmt)
        if not mm:
            return None
        n = int(mm.group(1) or mm.group(2))
        body = stmt[:mm.start()] + stmt[mm.end():]
        if '\\not\\equiv' in body:                         # a \not\equiv b (mod n): exactly two sides
            two = [val(s) for s in body.split('\\not\\equiv')]
            if len(two) != 2 or any(s is None or s.denominator != 1 for s in two):
                return None
            return (two[0] - two[1]) % n != 0
        sides = [val(s) for s in body.split('\\equiv')]
        nums = [s for s in sides if s is not None]
        if len(nums) < 2 or any(s.denominator != 1 for s in nums):
            return None
        return all((s - nums[0]) % n == 0 for s in nums)
    if re.search(r'\\n?mid(?![a-zA-Z])', stmt):
        mm = re.fullmatch(r'(.+?)\\(n?)mid(?![a-zA-Z])(.+)', stmt)
        if mm and '=' in mm.group(3):                      # 12 \mid 6^2 = 36: the chain after the bar is checked, and the bar uses its value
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

# A product written with exponents is read as a prime-power form, so its bases have to be primes.
# The products below are steps on the way to one, or use a power for another reason; each was read.
POWER_PRODUCT_OK = {
    '1400 = 2 * 700 = 2^2 * 350 = 2^3 * 175',          # tab 4, writing it up: the factoring in progress
    '240 = 2^4 * 15',                                  # drill: the 2s are divided out first
    '2 * 2^2 = 8',                                     # quiz B 8: 2b^2 with b = 2
}
power_products = 0
def power_check(stmt, where):
    """Every side that is a product with at least one exponent has prime bases."""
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
        A(bases == sorted(set(bases)) or norm in POWER_PRODUCT_OK, '%s: the primes of a prime-power form are not in increasing order  $%s$' % (where, stmt))

def prep(text):
    """A chain that is broken over lines with <br>, each line its own formula, is read as one chain."""
    return re.sub(r'\$<br>\$(?==)', ' ', text)
# "$7 \mid 60$ or $7 \mid 21$": Euclid's lemma gives an either-or. At least one side has to be true, and the pair is
# then left out of the plain scan, which would report the false side.
OR_RE = re.compile(r'\$([^$]+)\$ or \$([^$]+)\$')
either_or = 0
def scan(text, where):
    global scanned, either_or
    text = prep(text)
    def either(mm):
        global either_or
        a, b = [statements(x) for x in (mm.group(1), mm.group(2))]
        if len(a) != 1 or len(b) != 1 or not ('\\mid' in a[0] and '\\mid' in b[0]):
            return mm.group(0)
        va, vb = evaluate(a[0]), evaluate(b[0])
        if va is None and vb is None:
            return mm.group(0)
        either_or += 1
        if va is not None and vb is not None:                 # with a letter on one side ("7 | 15 or 7 | n") the pair is only set aside
            A(va or vb, '%s: neither side is true  $%s$ or $%s$' % (where, a[0], b[0]))
        return ' '
    text = OR_RE.sub(either, text)
    for seg in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S):
        for stmt in statements(seg[0] or seg[1]):
            if not re.search(r'\d', stmt):
                continue
            ok = evaluate(stmt)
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
    scan(d['sol'], 'drill %d solution' % (i + 1))
for p in C.PROOFS:
    scan(p['claim'] + ' ' + ' '.join(s[0] + ' ' + s[1] for s in p['steps']), p['title'])
for k, h in C.DRILL_HINT.items():
    scan(h, 'hint ' + k)
for c in C.CHECKLIST:
    scan(' '.join(x for x in c if isinstance(x, str)), 'checklist')
for u in unparsed:
    A(False, u)
A(scanned >= 300, 'the scanner evaluated %d statements (expected at least 300)' % scanned)
A(power_products >= 40, 'only %d products with exponents were checked for prime bases (expected at least 40)' % power_products)

# ───────── units of text (a card, an example, a flashcard, a quiz or drill item) ─────────
UNIT_SPLIT = r'(?=<h3|<h4|<div class="(?:rule-ex|idea-box|warning-box|cs-row|card|technique-section|step-example|proof)|<button class="(?:example|solution)-toggle")'
def unit_label(src, u):
    return '%s [%s]' % (NAMES[id(src)], re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', u)).strip()[:60])
quiz_text = {qid: [q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'] for q in qs] for qid, qs in C.QUIZ.items()}
# a drill statement that is false on purpose is left out; its solution is read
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
VERIFIED = {}                                               # unit label -> numbers that took part in a check that passed
def ver(label):
    return VERIFIED.setdefault(label, set())
for i in VERIFIED_DRILL:
    ver('drill %d' % i).update(VERIFIED_DRILL[i])

# ───────── 3. division lines ─────────
# Every printed line A = q(B) + r must be a division line (0 <= r < B). Within one unit, the lines printed for one
# number A must be one of: a trial division (consecutive primes, ending at the first prime that divides A or covering
# every prime with p*p <= A; primes skipped at the start must not divide A), Euclid's remainders (every remainder 1,
# and the product of the divisors plus 1 is A), or a line listed below as shown on its own.
SHOWN_ALONE = {(60, 8, 7, 4),          # tab 3: 7 does not divide 60
               (15, 2, 7, 1),          # quiz: 7 does not divide 15
               (300, 7, 40, 20),       # drill: 40 does not divide 300
               (83, 20, 4, 3), (13, 3, 4, 1), (71, 17, 4, 3)}      # example 10: remainders on division by 4
LINE = re.compile(r'(?<![\d(])(\d[\d{},]*) (?:&amp;)?= (\d[\d{},]*)\((\d+)\) \+ (\d+)(?![\d(])')
def num(s):
    return int(s.replace('{,}', ''))
all_lines, alone_seen = 0, set()
for label, text in UNITS:
    groups = {}
    for mm in LINE.finditer(text):
        X, q, Y, r = (num(v) for v in mm.groups())
        all_lines += 1
        lab = '%s: line %d = %d(%d) + %d' % (label, X, q, Y, r)
        A(X == q * Y + r, lab + ' arithmetic')
        A(0 <= r < Y, lab + ': the remainder is not smaller than the divisor')
        groups.setdefault(X, [])
        if (Y, r) not in groups[X]:
            groups[X].append((Y, r))
    for X, L in groups.items():
        D = [y for y, _ in L]
        if all((X, X // y, y, r) in SHOWN_ALONE for y, r in L):
            alone_seen.update((X, X // y, y, r) for y, r in L)
            continue
        lab = '%s: the division lines for %d (divisors %s)' % (label, X, D)
        if all(r == 1 for _, r in L) and math.prod(D) + 1 == X and all(is_prime(y) for y in D):
            ver(label).update(D + [X]); continue                                   # Euclid's remainders
        i0 = PRIMES.index(D[0]) if is_prime(D[0]) else None
        consecutive = i0 is not None and D == PRIMES[i0:i0 + len(D)]
        skipped_ok = consecutive and all(X % p for p in PRIMES[:i0])
        zero = [y for y, r in L if r == 0]
        ends_ok = consecutive and ((zero == [D[-1]]) or (not zero and PRIMES[i0 + len(D)] ** 2 > X))
        A(consecutive and skipped_ok and ends_ok, lab + ' are not a complete trial division')
        if consecutive and skipped_ok and ends_ok:
            ver(label).update(D + [X])
A(all_lines >= 40, 'found %d printed division lines (expected at least 40)' % all_lines)
for t in SHOWN_ALONE:
    A(t in alone_seen, 'a line listed as shown alone is no longer printed: %d = %d(%d) + %d' % t)

# ───────── 4. tables ─────────
def rows_of(table_html):
    return [re.findall(r'<td[^>]*>(.*?)</td>', r, flags=re.S) for r in re.findall(r'<tr[^>]*>(.*?)</tr>', table_html, flags=re.S)][1:]
ta_tables = re.findall(r'<table class="cmp">(.*?)</table>', tabs_a, flags=re.S)
tb_tables = re.findall(r'<table class="cmp">(.*?)</table>', tabs_b, flags=re.S)
A(len(ta_tables) == 2 and len(tb_tables) == 3, 'two tables in tabs 1 and 2 and three in tabs 3 to 5 (found %d and %d)' % (len(ta_tables), len(tb_tables)))
# 4a. Euclid's number for the first k primes, k = 1 to 8
ER = rows_of(ta_tables[0])
A(len(ER) == 8, 'the Euclid table has 8 rows')
for k_, row in enumerate(ER, start=1):
    P = PRIMES[:k_]; N = math.prod(P) + 1; f = flat(N)
    lst = ', '.join(map(str, P)) if k_ <= 4 else '2, 3, 5, \\ldots, %d' % P[-1]
    how = '$%s$ is prime' % sep(N) if len(f) == 1 else '$%s = %s$' % (sep(N), ' \\cdot '.join(map(sep, f)))
    A(row == ['$%s$' % lst, '$%s$' % sep(N), how, '$%s$' % sep(f[0])], 'Euclid table row %d: %s' % (k_, row))
    A(all(N % p == 1 for p in P) and f[0] not in P, 'Euclid table row %d: remainders and the new prime' % k_)
E6 = math.prod(PRIMES[:6]) + 1
A(E6 == 30031 and flat(E6) == [59, 509] and all(is_prime(math.prod(PRIMES[:k_]) + 1) for k_ in range(1, 6)), 'the first five Euclid numbers are prime and the sixth is 59 * 509')
# 4b. pi(x)
PR = rows_of(ta_tables[1])
A(len(PR) == 6, 'the table of pi(x) has 6 rows')
for e_, row in enumerate(PR, start=1):
    x = 10 ** e_; c = PCOUNT[x]
    A(row == ['$%s$' % sep(x), '$%s$' % sep(c), '$%.1f$' % (x / c), '$%.1f$' % math.log(x)], 'pi table row for 10^%d: %s' % (e_, row))
A([PCOUNT[10 ** e_] for e_ in range(1, 7)] == [4, 25, 168, 1229, 9592, 78498], 'pi(10^k) for k = 1 to 6 (the known values)')
# 4c. tab 3: a composite n divides a product without dividing either factor
for row in rows_of(tb_tables[0]):
    m1 = re.fullmatch(r'\$(\d+)\$', row[0]); m2 = re.fullmatch(r'\$(\d+) \\mid (\d+) \\cdot (\d+)\$', row[1])
    ok = bool(m1 and m2)
    if ok:
        n_, a_, b_ = int(m1.group(1)), int(m2.group(2)), int(m2.group(3))
        want = '$%d \\nmid %d$' % (n_, a_) if a_ == b_ else '$%d \\nmid %d$ and $%d \\nmid %d$' % (n_, a_, n_, b_)
        ok = int(m2.group(1)) == n_ and not is_prime(n_) and (a_ * b_) % n_ == 0 and a_ % n_ and b_ % n_ and row[2] == want
    A(ok, 'tab 3 table of composites: %s' % row)
A([re.sub(r'\D', '', r[0]) for r in rows_of(tb_tables[0])] == ['4', '6', '9', '10'], 'tab 3 table rows are 4, 6, 9, 10')
# 4d. tab 4: the divisor test for 360
for row in rows_of(tb_tables[1]):
    d_ = int(row[0].strip('$'))
    cmp_ = re.findall(r'\$v_(\d+)\$: \$(\d+) (\\le|&gt;) (\d+)\$', row[2])
    ok = row[1] == '$%s$' % pf(d_) and bool(cmp_)
    for p_, x_, rel, y_ in cmp_:
        ok = ok and int(x_) == vp(int(p_), d_) and int(y_) == vp(int(p_), 360) and ((rel == '\\le') == (int(x_) <= int(y_)))
    if 360 % d_ == 0:
        ok = ok and row[3] == 'Yes: $360 = %d \\cdot %d$' % (360 // d_, d_) and [int(c[0]) for c in cmp_] == sorted(fac(d_)) and all(c[2] == '\\le' for c in cmp_)
    else:
        ok = ok and row[3] == 'No' and any(c[2] == '&gt;' for c in cmp_)
    A(ok, 'tab 4 divisor-test table: %s' % row)
    ver('tabs_b.html [Worked example Given $360 = 2^3 \\cdot 3^2 \\cdot 5$. Wanted: which of $45').update([d_] + [int(v) for c in cmp_ for v in (c[1], c[3])])
A([r[0] for r in rows_of(tb_tables[1])] == ['$45$', '$48$', '$14$'], 'tab 4 divisor-test table rows are 45, 48, 14')
# 4e. example 6: exponents of 1400 and 2940
X6 = rows_of(tb_tables[2])
P6 = sorted(set(fac(1400)) | set(fac(2940)))
A([r[0] for r in X6] == ['$%d$' % p for p in P6], 'example 6 table lists the primes %s' % P6)
for row, p in zip(X6, P6):
    e1, e2 = vp(p, 1400), vp(p, 2940)
    A(row[1:] == ['$%d$' % e1, '$%d$' % e2, '$%d$' % min(e1, e2), '$%d$' % max(e1, e2)], 'example 6 table row for the prime %d: %s' % (p, row))

# every table above is rebuilt cell by cell, so the whole numbers in its cells count as checked in the unit that holds the table
for label, text in UNITS:
    for tb in re.findall(r'<table class="cmp">(.*?)</table>', text, flags=re.S):
        for cell in re.findall(r'<td[^>]*>(.*?)</td>', tb, flags=re.S):
            ver(label).update(int(v) for v in re.findall(r'(?<![\d.])\d+(?![\d.])', cell.replace('{,}', '')))

# ───────── 5. lists of numbers ─────────
# A list of three or more plain numbers inside one $...$ is recognised as: every prime in a range; every divisor of
# its largest element; equally spaced numbers; or a list named below with the reason it is printed. Anything else fails.
LIST_OK = {}       # (unit label prefix, the list as typed) -> reason; filled in after reading each one
def LK(prefix, items, why):
    LIST_OK[(prefix, tuple(items))] = why
lists_seen, list_kinds = 0, {}
def classify(L, tail=None, before=''):
    """L: the numbers printed; tail: the number after an ellipsis in the middle (4, 6, 8, ..., 30), or None."""
    if len(set(L)) != len(L) or L != sorted(L) or (tail is not None and tail <= L[-1]):
        return None
    if all(is_prime(v) for v in L):
        if L == primes_in(L[0], L[-1]) and (tail is None or is_prime(tail)):
            return 'primes'
        if tail is None and len({v % 4 for v in L}) == 1 and L == [p for p in primes_in(L[0], L[-1]) if p % 4 == L[0] % 4]:
            return 'primes in one class modulo 4'
        if tail is None and before:
            return 'a chosen list of primes'
    if tail is None and L == divisors(L[-1]):
        return 'divisors'
    steps = {b - a for a, b in zip(L, L[1:])}
    if len(steps) == 1 and (tail is None or (tail - L[-1]) % min(steps) == 0):
        return 'spaced'
    return None
for label, text in UNITS:
    plain_u = re.sub(r'<[^>]+>', ' ', text)
    for mm in re.finditer(r'(?<!\$)\$([^$]+?)\$(?!\$)', plain_u):
        seg = mm.group(1)
        t = _html.unescape(seg).replace('{,}', '').strip()
        t = re.sub(r',\s*\\ldots\s*$', '', t)                      # an ellipsis at the end: the list goes on
        tail = None
        m2 = re.fullmatch(r'(.+?),\s*\\ldots\s*,\s*(\d+)', t)       # an ellipsis in the middle: the list runs up to a last number
        if m2:
            t, tail = m2.group(1), int(m2.group(2))
        if not re.fullmatch(r'\d+(?:,\s*\d+){2,}', t):
            continue
        L = [int(v) for v in re.split(r',\s*', t)]
        lists_seen += 1
        kind = classify(L, tail, 'list' if re.search(r'\blists?\b', plain_u) else '')      # a unit about a list of primes may print one that skips primes
        if kind is None:
            hit = [why for (pre, items), why in LIST_OK.items() if label.startswith(pre) and items == tuple(L)]
            kind = 'reviewed' if hit else None
        list_kinds[kind] = list_kinds.get(kind, 0) + 1
        A(kind is not None, '%s: the list $%s$ is not all the primes in a range, all the divisors of a number, or equally spaced' % (label, seg))
        if kind is not None:
            ver(label).update(L + ([tail] if tail else []))
A(lists_seen >= 40, 'only %d lists of numbers were found (expected at least 40)' % lists_seen)

# ───────── 6. sentences that call a number prime or composite ─────────
CLAIM = re.compile(r'(?<!than )(?<!above )(?<!in )(?<!about )\$(\d[\d{},]*)(?: = [^$]*)?\$,? (?:is|are|was) (not |itself |a |again |also )?(prime|composite)\b(?!\?)')
CLAIM2 = re.compile(r'(?:the prime|the primes|The prime|a prime) \$(\d+)\$')
claims = 0
for label, text in UNITS:
    plain = re.sub(r'<[^>]+>', ' ', text)
    for mm in CLAIM.finditer(plain):
        n = num(mm.group(1)); neg = (mm.group(2) or '').strip() == 'not'
        want = (mm.group(3) == 'prime') != neg
        claims += 1
        A(is_prime(n) == want, '%s: "%s"' % (label, mm.group(0)))
        if is_prime(n) == want:
            ver(label).add(n)
    for mm in CLAIM2.finditer(plain):
        claims += 1
        A(is_prime(int(mm.group(1))), '%s: "%s"' % (label, mm.group(0)))
        if is_prime(int(mm.group(1))):
            ver(label).add(int(mm.group(1)))
SEVERAL = r'((?:\$\d+\$(?:, | and |, and | or )?){2,})'
CLAIM3 = re.compile(r'(?:[Tt]he|[Tt]wo|as the) (?:odd )?primes ' + SEVERAL)                      # the primes $2$, $3$ and $5$
CLAIM4 = re.compile(SEVERAL + r' (?:are|were) (not primes|not prime|all composite|composite|all prime|prime|primes)\b')
for label, text in UNITS:
    plain = re.sub(r'<[^>]+>', ' ', text)
    for mm in CLAIM3.finditer(plain):
        L = [int(v) for v in re.findall(r'\d+', mm.group(1))]
        claims += 1
        A(all(is_prime(v) for v in L), '%s: "%s"' % (label, mm.group(0)))
        if all(is_prime(v) for v in L):
            ver(label).update(L)
    for mm in CLAIM4.finditer(plain):
        if plain[:mm.start()].endswith('whether '):          # a question, not a claim
            continue
        L = [int(v) for v in re.findall(r'\d+', mm.group(1))]
        want = mm.group(2) in ('all prime', 'prime', 'primes')
        claims += 1
        A(all(is_prime(v) == want for v in L), '%s: "%s"' % (label, mm.group(0)))
        if all(is_prime(v) == want for v in L):
            ver(label).update(L)
A(claims >= 40, 'only %d sentences that call a number prime or composite were found (expected at least 40)' % claims)

# ───────── 7. quiz keys: the option marked correct (opts[0]) is right, and every distractor is wrong ─────────
try:
    QA, QB = C.QUIZ['qa'], C.QUIZ['qb']
    def optval(o):
        """An option that is one number or one product: its value."""
        mm = re.fullmatch(r'\$([^$]+)\$', o)
        return val(mm.group(1)) if mm else None
    def keyA(i, cond, what=''):
        A(cond, 'Quiz A %d key %s' % (i, what))
    def key(i, cond, what=''):
        A(cond, 'Quiz B %d key %s' % (i, what))
    # Quiz A is conceptual. What can be computed about each question is computed here.
    odd357 = lambda n: n > 1 and n % 2 == 1 and n % 3 and n % 5 and n % 7
    not23 = lambda n: n > 1 and n % 2 and n % 3
    keyA(1, is_prime(2) and not odd357(2) and odd357(121) and not is_prime(121) and not23(25) and not is_prime(25) and not not23(2), '(the examples that defeat the two wrong descriptions)')
    keyA(3, all(any(p * p <= n for p in fac(n)) for n in range(4, 5000) if not is_prime(n)) and not all(p * p <= 14 for p in fac(14))
         and not any(p * p == 14 for p in fac(14)) and any(p * p <= 14 for p in fac(14)) and '$14 = 2 \\cdot 7$' in QA[2]['exp'], '(14 defeats the three wrong versions)')
    N6 = math.prod(PRIMES[:6]) + 1
    keyA(4, not is_prime(N6) and all(N6 % p == 1 for p in PRIMES[:6]) and not set(fac(N6)) & set(PRIMES[:6]), '(the first six primes)')
    keyA(5, PCOUNT[1000] == 168 and round(1000 / 168) == 6 and '%.1f' % math.log(1000) == '6.9' and abs(1000 / math.log(1000) - 168) < min(abs(500 - 168), abs(math.sqrt(1000) - 168), abs(math.log(1000) - 168))
         and 'about $6$ is prime, and $\\ln 1000$ is about $6.9$' in QA[4]['exp'], '(the numbers for x = 1000)')
    R = range(-12, 13)
    keyA(6, all(a % p == 0 or b % p == 0 for p in PRIMES[:8] for a in R for b in R if (a * b) % p == 0)
         and (6 * 5) % 3 == 0 and 5 % 3 != 0 and all((a * b) % d == 0 for d in range(1, 13) for a in R for b in R if a % d == 0 or b % d == 0)
         and (2 + 3) % 5 == 0 and 2 % 5 and 3 % 5, '(the lemma, the "and" version, the converse and the sum version)')
    lines7 = []
    for o in QA[6]['opts']:
        mm = re.fullmatch(r'\$6 \\mid (\d+) \\cdot (\d+)\$, yet \$6 \\nmid (\d+)\$ and \$6 \\nmid (\d+)\$', o)
        a_, b_, c_, d_ = (int(v) for v in mm.groups())
        lines7.append([(a_ * b_) % 6 == 0, c_ % 6 != 0, d_ % 6 != 0, (a_, b_) == (c_, d_)])
    keyA(7, lines7[0] == [True, True, True, True] and all(l.count(False) == 1 and l[3] for l in lines7[1:]), '(each wrong line has exactly one false claim)')
    e12 = [e for _, e in sorted(fac(12).items())]
    keyA(10, ndiv(12) == math.prod(e + 1 for e in e12) == 6 and [sum(e + 1 for e in e12), math.prod(e12), sum(e12)] == [5, 2, 3]
         and 'The other three formulas give $5$, $2$ and $3$ for $12$' in QA[9]['exp'] and '$%s$' % ', '.join(map(str, divisors(12))) in QA[9]['exp'], '(the four formulas on 12)')
    # Quiz B
    ns = [int(o.strip('$')) for o in QB[0]['opts']]
    key(1, [is_prime(n) for n in ns] == [True, False, False, False] and all('$%d = %d \\cdot %d$' % (n, min(fac(n)), n // min(fac(n))) in QB[0]['exp'] for n in ns[1:]))
    ns = [int(o.strip('$')) for o in QB[1]['opts']]
    key(2, ns[0] == min(fac(323)) and len(set(ns)) == 4 and '$323 = %d \\cdot %d$' % tuple(flat(323)) in QB[1]['exp'] and sum(int(c) for c in '323') == 8)
    N57 = 5 * 7 + 1
    key(3, QB[2]['opts'][0] == '$N = %d$, whose prime factors $%d$ and $%d$ are new' % ((N57,) + tuple(sorted(fac(N57)))) and not is_prime(N57)
        and [int(re.search(r'N = (\d+)', o).group(1)) == N57 for o in QB[2]['opts']] == [True, True, False, False] and 'new prime' in QB[2]['opts'][1])
    vs = [optval(o) for o in QB[3]['opts']]
    def bases(o):
        return [int(re.match(r'\d+', t.strip()).group(0)) for t in o.strip('$').split('\\cdot')]
    key(4, QB[3]['opts'][0] == '$%s$' % pf(504) and all(v == 504 for v in vs) and all(not all(is_prime(b) for b in bases(o)) for o in QB[3]['opts'][1:]))
    key(4, sorted(b for o in QB[3]['opts'][1:] for b in bases(o) if not is_prime(b)) == [8, 9, 14, 21] and '$14$, $21$, $8$ and $9$ are not primes' in QB[3]['exp'], '(the non-primes the explanation names)')
    e200 = [e for _, e in sorted(fac(200).items())]
    ns = [int(o.strip('$')) for o in QB[4]['opts']]
    key(5, ns == [ndiv(200), math.prod(e200), sum(e200), sum(e + 1 for e in e200)] and len(set(ns)) == 4 and '$%s$' % ', '.join(map(str, divisors(200))) in QB[4]['exp'])
    big6 = 2 ** 4 * 3 ** 2 * 7
    vs = [optval(o) for o in QB[5]['opts']]
    key(6, '$%s$' % pf(big6) in QB[5]['q'] and [big6 % v == 0 for v in vs] == [True, False, False, False] and big6 // vs[0] == 6)
    a7, b7 = 2 ** 3 * 3 * 5 ** 2, 2 ** 2 * 3 ** 3 * 7
    vs = [optval(o) for o in QB[6]['opts']]
    key(7, '$a = %s$ and $b = %s$' % (pf(a7), pf(b7)) in QB[6]['q'] and [v == lcm(a7, b7) for v in vs] == [True, False, False, False] and QB[6]['opts'][0] == '$%s$' % pf(lcm(a7, b7)))
    key(7, g(a7, b7) == 12 and '$%s = 12$' % pf(12) in QB[6]['exp'] and vs[2] == a7 * b7 and '$ab = %s$' % pf(a7 * b7) in QB[6]['exp'] and vs[3] % a7 != 0 and vs[1] % b7 != 0, '(the GCD, the product, and why the other two fail)')
    key(8, all(vp(2, a * a) % 2 == 0 and vp(2, 2 * b * b) % 2 == 1 for a in range(1, 300) for b in range(1, 300)) and 6 ** 2 % 2 == 0 and 3 ** 2 > 2 * 2 ** 2)
    key(9, all(((15 * n) % 7 == 0) == (n % 7 == 0) for n in range(-200, 201)) and is_prime(7) and 15 % 7 != 0 and (15 * 14) % 7 == 0 and 14 != 7)
    key(10, math.factorial(6) == 720 and all(not is_prime(720 + k) and (720 + k) % k == 0 for k in range(2, 7))
        and all('$%d = %d \\cdot %d$' % (720 + k, k, (720 + k) // k) in QB[9]['exp'] for k in range(2, 7)) and '$722, 723, 724, 725, 726$' in QB[9]['q'])
except Exception as e_:
    A(False, 'the quiz key checks could not read the quiz (its format changed): %r' % (e_,))

# ───────── 8. theorems and stated facts, by brute force ─────────
# (These do not depend on the text of the sheet. NT4_FAST=1 skips them; the planted-error tests use that.)
def eprime_ways(n, least=2):
    """Every nondecreasing list of E-primes (even numbers that are not multiples of 4) with product n. Written without
    the shortcut the page uses: it simply tries every E-prime that divides what is left."""
    if n == 1:
        return [[]]
    out = []
    for e in range(least, n + 1, 4):                     # 2, 6, 10, ... when least is 2 mod 4
        if n % e == 0:
            out += [[e] + rest for rest in eprime_ways(n // e, e)]
    return out
def sieve_as_taught(M):
    """The sheet's method: mark the smallest standing number, cross out its multiples from p*p on, while p*p <= M."""
    standing, marked, first_new = set(range(2, M + 1)), [], {}
    while True:
        p = min(v for v in standing if v not in marked)
        if p * p > M:
            break
        marked.append(p)
        gone = [m for m in range(p * p, M + 1, p) if m in standing]
        first_new[p] = gone
        standing -= set(gone)
    return sorted(standing), marked, first_new
if not os.environ.get('NT4_FAST'):
    A(all(is_prime(min(d for d in range(2, n + 1) if n % d == 0)) for n in range(2, 6000)), 'Theorem 1: the smallest divisor above 1 is prime, for n below 6000')
    A(all(min(fac(n)) ** 2 <= n for n in range(4, 60000) if not is_prime(n)), 'Theorem 2: a composite n below 60000 has a prime divisor p with p*p <= n')
    A(all(is_prime(n) == all(n % p for p in itertools.takewhile(lambda p: p * p <= n, PRIMES)) for n in range(2, 60000)), 'the square-root test agrees with the sieve below 60000')
    for M, cnt in ((30, 10), (50, 15), (100, 25), (200, 46)):
        left, marked, first_new = sieve_as_taught(M)
        A(left == primes_in(2, M) and len(left) == cnt == PCOUNT[M], 'the sieve as taught leaves exactly the %d primes up to %d' % (cnt, M))
        A(all(gone[0] == p * p for p, gone in first_new.items()), 'the sieve up to %d: the first number each prime removes is its square' % M)
    left, marked, first_new = sieve_as_taught(30)
    A(marked == [2, 3, 5] and first_new[3] == [9, 15, 21, 27] and first_new[5] == [25], 'the worked sieve up to 30: 3 removes 9, 15, 21, 27 and 5 removes only 25')
    A(sieve_as_taught(100)[1] == [2, 3, 5, 7] and sieve_as_taught(200)[1] == [2, 3, 5, 7, 11, 13] and sieve_as_taught(50)[1] == [2, 3, 5, 7], 'the primes the sieve uses for 50, 100 and 200')
    bad = []
    for r_ in range(1, 8):
        for L in itertools.combinations(PRIMES[:10], r_):
            N = math.prod(L) + 1
            if any(N % p != 1 for p in L) or set(fac(N)) & set(L) or N < 2:
                bad.append(L)
    A(not bad, 'Theorem 3: for every list of up to 7 of the first 10 primes, no prime on the list divides N: %s' % bad[:3])
    chain = [2]
    while True:
        q_ = min(fac(math.prod(chain) + 1))
        if math.prod(chain) * q_ > 10 ** 12:
            break
        chain.append(q_)
    A(chain == [2, 3, 7, 43, 13, 53, 5] and is_prime(math.prod(chain) + 1) and math.prod(chain) + 1 == 6221671, 'adding the smallest new prime from 2 alone gives 2, 3, 7, 43, 13, 53, 5 and then stops at the limit')
    A('EU_MAX = 1e12' in appjs and 'products up to $10^{12}$' in tabs_a, 'the limit of the Euclid widget is the one its note quotes')
    R = range(1, 90)
    A(all(a % p == 0 or b % p == 0 for p in PRIMES[:15] for a in R for b in R if (a * b) % p == 0), 'Theorem 4 by brute force')
    A(all(any((a * b) % d == 0 and a % d and b % d for a in range(2, d) for b in range(2, d)) for d in range(4, 200) if not is_prime(d)), 'every composite below 200 divides a product without dividing either factor')
    A(all(a % p == 0 or b % p == 0 or c % p == 0 for p in PRIMES[:8] for a in range(1, 30) for b in range(1, 30) for c in range(1, 30) if (a * b * c) % p == 0), 'Theorem 5 with three factors')
    def prime_factorizations(n, least=2):
        if n == 1:
            return 1
        return sum(prime_factorizations(n // p, p) for p in range(least, n + 1) if n % p == 0 and is_prime(p))
    A(all(prime_factorizations(n) == 1 for n in range(2, 2500)), 'Theorem 6: one prime factorization for every n below 2500')
    A(all(vp(p, a * b) == vp(p, a) + vp(p, b) for p in PRIMES[:6] for a in range(1, 150) for b in range(1, 150)), 'multiplying adds exponents')
    A(vp(2, 6 * 10) == 2 and vp(2, 6 + 10) == 4, 'the sum example: v_2(6 * 10) = 2 and v_2(6 + 10) = 4')
    A(all((n % d == 0) == all(vp(p, d) <= vp(p, n) for p in fac(d)) for d in range(1, 250) for n in range(1, 250)), 'Theorem 7 by brute force')
    A(all(ndiv(n) == math.prod(e + 1 for e in fac(n).values()) for n in range(1, 30000)), 'Theorem 8 below 30000')
    A(all(is_square(n) == all(e % 2 == 0 for e in fac(n).values()) == (ndiv(n) % 2 == 1) for n in range(1, 30000)), 'perfect squares: even exponents, and an odd number of divisors')
    A(all(g(a, b) == math.prod(p ** min(vp(p, a), vp(p, b)) for p in set(fac(a)) | set(fac(b))) and lcm(a, b) == math.prod(p ** max(vp(p, a), vp(p, b)) for p in set(fac(a)) | set(fac(b)))
          for a in range(1, 200) for b in range(1, 200)), 'the GCD takes the smaller exponents and the LCM the larger ones')
    A(all(not is_square(2 * b * b) for b in range(1, 200000)), 'Theorem 9: 2b^2 is never a perfect square, for b below 200000')
    A(all(is_square(n) or not is_square(n * b * b) for n in range(1, 150) for b in range(1, 400)), 'the square root of n is a fraction only when n is a perfect square')
    A(all((math.factorial(n) + k) % k == 0 and not is_prime(math.factorial(n) + k) for n in range(2, 13) for k in range(2, n + 1)), 'n! + k is a multiple of k')
    P3 = [p for p in PRIMES[:20] if p % 4 == 3]
    bad = []
    for r_ in range(1, 6):
        for L in itertools.combinations(P3, r_):
            N = 4 * math.prod(L) - 1
            f = fac(N)
            if N % 4 != 3 or set(f) & set(L) or not any(q % 4 == 3 for q in f):
                bad.append(L)
    A(not bad, 'example 10: 4 times a list of primes minus 1 has a new prime factor that leaves remainder 3: %s' % bad[:3])
    A(all((a * b) % 4 == 1 for a in range(1, 200, 4) for b in range(1, 200, 4)), 'a product of numbers that leave remainder 1 modulo 4 leaves remainder 1')
    A(all((n % 4 == 2) == (not any(n % d == 0 and (n // d) % 2 == 0 for d in range(2, n, 2))) for n in range(2, 2001, 2)), 'an even number is an E-prime exactly when it is not a multiple of 4')
    ways = {n: eprime_ways(n) for n in range(2, 2001, 2)}
    A(all(len(w) >= 1 and all(len(L) == vp(2, n) for L in w) for n, w in ways.items()), 'every E-prime factorization of n uses as many E-primes as n has factors of 2')
    A([len(ways[n]) for n in (36, 60, 100, 180, 64, 420)] == [2, 2, 2, 3, 1, 4] and ways[36] == [[2, 18], [6, 6]] and max(len(w) for w in ways.values()) == 8, 'the even-world presets: 2, 2, 2, 3, 1 and 4 ways, and never more than 8')
    A('EW_SHOW = 12' in appjs, 'the even-world widget shows up to 12 ways, more than any number in its range has')
    A(min(n for n in range(1, 3000) if ndiv(n) == 12) == 60 and all(ndiv(n) == 12 for n in (2048, 96, 72, 60)), 'example 7: 60 is the smallest number with 12 divisors')
    A(all(is_square(a) and is_square(b) for a in range(1, 400) for b in range(1, 400) if g(a, b) == 1 and is_square(a * b)), 'example 8: coprime factors of a square are squares')
    A(len(str(2 ** 1024)) == 309 and round(1024 * math.log(2)) == 710 and 710 // 2 == 355, 'the RSA note: 2^1024 has 309 digits and 1024 ln 2 is about 710')
    A(int(136279841 * math.log10(2)) + 1 == 41024320, 'the record prime 2^136,279,841 - 1 has 41,024,320 digits')
    A(divisors(8633) == [1, 89, 97, 8633] and is_prime(89) and is_prime(97), 'the toy modulus 8633 = 89 * 97')

# ───────── 9. cheat-sheet figures: every label that contains a digit, figure by figure and in order, rebuilt from the numbers ─────────
SUP = {'2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶'}
def pf_label(n):
    return ' · '.join('%d%s' % (p, SUP[str(e)] if e > 1 else '') for p, e in sorted(fac(n).items()))
T97 = trial_primes(97)
P360 = sorted(fac(360))
def share(k_):
    return ('%.1f' % (100.0 * PCOUNT[10 ** k_] / 10 ** k_)).rstrip('0').rstrip('.') + '%'
exp_fig = [
    ['prime: only 1 and itself divide it'] + [str(p) for p in PRIMES[:6]] + ['%d = %s' % (n, '·'.join(map(str, flat(n)))) for n in (4, 6, 9)] + ['1 is neither', 'the primes start at 2'],
    ['the divisors of 91'] + [str(d) for d in divisors(91)] + ['the smallest one above 1', '91 = %d · %d' % tuple(flat(91)), 'every n above 1 has a prime divisor'],
    ['is 97 prime?'] + [s_ for p in T97 for s_ in ('÷ %d' % p, 'rem. %d' % (97 % p))] + ['11² = %d is more than 97: stop' % 11 ** 2, '97 is prime'],
    ['cross out multiples of 2, 3 and 5'] + [str(n) for n in range(1, 31)] + ['%d primes are left' % PCOUNT[30], '7² = %d is more than 30,' % 7 ** 2, 'so the sieve stops after 5'],
    ['2 · 3 · 5 + 1 = %d' % (2 * 3 * 5 + 1)] + [s_ for p in (2, 3, 5) for s_ in ('31 ÷ %d' % p, 'rem. %d' % (31 % p))] + ['no prime on the list divides 31', '31 is a new prime'],
    ['2·3·5·7·11·13 + 1', '= {:,}'.format(math.prod(PRIMES[:6]) + 1), '= %d · %d' % tuple(flat(30031)), '%d and %d are new primes' % tuple(flat(30031))],
    [s_ for k_ in range(2, 7) for s_ in (share(k_), '10' + SUP[str(k_)])],
    ['5 | 12·35 and 5 ∤ 12', 'so 5 | 35', '6 | 4·9, but 6 ∤ 4 and 6 ∤ 9', '6 = 2·3 is not prime, so the'],
    ['360', '36', '10', '4', '9', '2', '5', '2', '2', '3', '3', '360 = ' + pf_label(360)],
    [str(p) for p in P360] + [s_ for n in (360, 45, 48) for s_ in [str(n)] + [str(vp(p, n)) for p in P360]] + ['45 | 360: no exponent is too large', '48 ∤ 360: it needs four 2s, 360 has three'],
    ['360 = ' + pf_label(360)] + [s_ for p in P360 for s_ in ('copies of %d' % p, ', '.join(map(str, range(vp(p, 360) + 1))), '%d choices' % (vp(p, 360) + 1))]
        + [' × '.join(str(vp(p, 360) + 1) for p in P360) + ' = %d divisors' % ndiv(360)],
    ['suppose a² = 2b²', '2s in a²', '2s in 2b²', 'so no fraction squares to 2'],
]
A(T97 == [2, 3, 5, 7] and 11 ** 2 > 97 and is_prime(97) and is_prime(31) and (12 * 35) % 5 == 0 and 12 % 5 and 35 % 5 == 0 and 36 % 6 == 0 and 4 % 6 and 9 % 6 and not is_prime(6)
  and 36 * 10 == 360 and 4 * 9 == 36 and 2 * 5 == 10 and sorted([2, 2, 3, 3, 2, 5]) == flat(360) and 360 % 45 == 0 and 360 % 48 != 0 and vp(2, 48) == 4 and vp(2, 360) == 3
  and [p for p in PRIMES if p * p <= 30] == [2, 3, 5], 'facts the figures state in words')
figs = re.findall(r'<svg.*?</svg>', body_top, flags=re.S)
A(len(figs) == 12 and all('<text' not in s_ for s_ in (tabs_a, tabs_b, practice)), 'twelve figures, all in the cheat sheet')
for fi, (fig, want) in enumerate(zip(figs, exp_fig)):
    got = [_html.unescape(re.sub(r'<[^>]+>', '', t_)).strip() for t_ in re.findall(r'<text[^>]*>(.*?)</text>', fig, flags=re.S)]
    got = [t_ for t_ in got if re.search(r'\d', t_)]
    A(len(got) == len(want), 'figure %d: %d labels with numbers printed, %d expected' % (fi + 1, len(got), len(want)))
    for x_, y_ in zip(got, want):
        A(x_ == y_, 'figure %d: a label reads "%s", expected "%s"' % (fi + 1, x_, y_))
# figure 4 highlights the primes up to 30, and strikes through the composites
if len(figs) == 12:
    cells = re.findall(r'<rect[^>]*fill="([^"]+)"[^>]*/><text[^>]*>(\d+)</text>(<line)?', figs[3])
    pfill = {f_ for f_, n_, _ in cells if is_prime(int(n_))}
    A(len(cells) == 30 and len(pfill) == 1 and pfill.isdisjoint({f_ for f_, n_, _ in cells if not is_prime(int(n_))})
      and all(bool(ln_) == (int(n_) > 1 and not is_prime(int(n_))) for _, n_, ln_ in cells), 'figure 4: the primes up to 30, and only they, are highlighted, and each composite is struck through')
    bars = [float(h_) for h_ in re.findall(r'<rect[^>]*height="([\d.]+)"[^>]*/>', figs[6])]
    A(len(bars) >= 5 and sorted(bars[-5:], reverse=True) == bars[-5:] or sorted(bars[:5], reverse=True) == bars[:5], 'figure 7: the bars get shorter from left to right')

# ───────── 10. every number that is only mentioned is supported by a statement that was checked ─────────
# A bare number ($97$) or a named value ($n = 97$) cannot be true or false on its own. Inside one unit of text, each
# number of 2 or more in such a mention has to appear in a statement of the same unit that the scanner evaluated, in a
# list, table, division line or prime/composite sentence that was checked, or in a sentence tied to computed values
# below. A number that fails this is a slip, or belongs on the reviewed list with the unit it is in.
SUPPORT_OK = set()
def tie(unit, nums, src, text, cond=True):
    """A sentence rebuilt from computed values has to be printed as written; its numbers then count as supported in that unit."""
    A(cond and text in src, 'expected text not found (or its condition is false): ' + text)
    SUPPORT_OK.update((unit, n_) for n_ in nums)
def fc_tie(n_, nums, text, cond=True):
    A(cond and text in fcards[n_ - 1], 'flashcard %d: expected text not found (or its condition is false): %s' % (n_, text))
    SUPPORT_OK.update(('flashcard %d' % n_, v) for v in nums)
def reviewed(unit, nums, why):
    """Numbers that are part of a general statement or a label (an exponent in a formula, a step number); each was read."""
    SUPPORT_OK.update((unit, n_) for n_ in nums)
J = lambda L: ', '.join(map(str, L))
NEXT97 = PRIMES[PRIMES.index(T97[-1]) + 1]
# ── cheat sheet ──
tie('body_top.html [The square-root test', [97], body_top, 'For $97$, test $%s$ and stop, because $%d^2 = %d$' % (J(T97), NEXT97, NEXT97 ** 2), is_prime(97) and NEXT97 ** 2 > 97)
tie('body_top.html [The sieve of Eratosthenes', [100, 25], body_top,
    'Up to $100$ the primes $%s$ do all the crossing out, and $%d$ primes are left' % (J(p for p in PRIMES if p * p <= 100), PCOUNT[100]))
tie('body_top.html [Counting divisors', [360], body_top, 'For $360$: $%s = %d$' % (''.join('(%d + 1)' % e for _, e in sorted(fac(360).items())), ndiv(360)))
# the three decimals of the symbol key (decimals are not read by the scanner)
tie('body_top.html [Symbol key', [], body_top, 'It grows very slowly: $\\ln 1000$ is about $%.1f$' % math.log(1000))
tie('body_top.html [Symbol key', [], body_top, 'The power of $e = %s\\ldots$ that gives $x$' % ('%.6f' % math.e)[:5])
tie('body_top.html [Symbol key', [], body_top, 'not the number $%s\\ldots$' % ('%.6f' % math.pi)[:4])
# ── tab 1 ──
tie('tabs_a.html [Primes $2, 3, 5, 7', [30], tabs_a, '$%s$ are the primes up to $30$' % J(primes_in(2, 30)))
tie('tabs_a.html [A composite number $n = 221$', [97], tabs_a, 'A prime number</div>$n = 97$ has the divisors $%d$ and $%d$. The smallest one above $1$ is $%d$ itself' % (tuple(divisors(97)) + (divisors(97)[1],)), len(divisors(97)) == 2)
tie('tabs_a.html [Worked example Given $M = 30$', [30, 10], tabs_a, 'The numbers left are $%s$: the $%d$ primes up to $30$' % (J(primes_in(2, 30)), PCOUNT[30]),
    'Given</span> $M = 30$. Wanted: the primes up to $30$' in tabs_a)
tie('tabs_a.html [Common mistakes and what to check Counting', [97], tabs_a, 'For $97$, dividing by $11$ or $13$ adds nothing: $11^2 = %d$ is already more than $97$' % 11 ** 2, 11 ** 2 > 97 and T97[-1] < 11 < 13)
comp10 = [c for c in range(4, 10) if not is_prime(c)]
tie('tabs_a.html [Common mistakes and what to check Counting', comp10, tabs_a, 'If $2$ and $3$ do not divide $n$, then $%s$ and $%d$ do not either' % ('$, $'.join(map(str, comp10[:-1])), comp10[-1]),
    all(c % 2 == 0 or c % 3 == 0 for c in comp10))
# ── tab 2 ──
E3 = 2 * 3 * 5 + 1
tie('tabs_a.html [Common mistakes and what to check Saying', [31, 7, 11], tabs_a, 'For the list $2, 3, 5$ the new prime is $%d$, and $%d$, $%d$ and many others were skipped' % ((flat(E3)[0],) + tuple(primes_in(6, 12))),
    flat(E3) == [E3] and len(primes_in(6, 30)) > 2)
L1024 = 1024 * math.log(2)
tie('tabs_a.html [Why cryptography cares', [309, 710], tabs_a, 'which are numbers near $2^{1024}$ with $%d$ digits. Now $\\ln\\left(2^{1024}\\right) = 1024 \\ln 2$, which is about $%d$' % (len(str(2 ** 1024)), round(L1024)),
    abs(L1024 - round(L1024)) < 0.5)
tie('tabs_a.html [Why cryptography cares', [710, 355], tabs_a, 'So about one number in $%d$ of that size is prime, and about one odd number in $%d$' % (round(L1024), round(L1024) // 2), round(L1024) % 2 == 0)
TW = [(3, 5), (11, 13), (17, 19), (29, 31)]
tie('tabs_a.html [With $n = 5$', [v for t in TW for v in t], tabs_a, 'Twin primes are pairs of primes that differ by $2$, such as ' + ', '.join('$%d$ and $%d$' % t for t in TW),
    all(is_prime(a_) and is_prime(b_) and b_ - a_ == 2 for a_, b_ in TW))
# ── tab 3 ──
tie('tabs_b.html [Which products does', [12], tabs_b, 'for $a$ and $b$ from $1$ to $12$', 'var LG_N = 12,' in appjs)
tie('tabs_b.html [Example $5 \\mid 12', [3], tabs_b, 'The factor $4$ supplies the $2$ and the factor $9$ supplies the $3$', flat(6) == [2, 3] and 4 % 2 == 0 and 9 % 3 == 0 and 4 % 3 and 9 % 2)
tie('tabs_b.html [Writing it up', [49], tabs_b, 'The prime $7$ divides $a^2$. Show that $%d$ divides $a^2$' % 7 ** 2, 'Then $a^2 = %dk^2$, so $%d \\mid a^2$' % (7 ** 2, 7 ** 2) in tabs_b)
# ── tab 4 ──
EP = [n for n in range(2, 15, 2) if n % 4]                 # an even number is an E-prime exactly when it is not a multiple of 4 (checked by brute force in section 8)
NE = [n for n in range(2, 13, 2) if n % 4 == 0]
tie('tabs_b.html [A world where', EP + NE, tabs_b, 'Then $%s$ and $%d$ are E-primes, and %s and %s are not' % ('$, $'.join(map(str, EP[:-1])), EP[-1], ', '.join('$%d = 2 \\cdot %d$' % (n, n // 2) for n in NE[:-1]), '$%d = 2 \\cdot %d$' % (NE[-1], NE[-1] // 2)))
tie('tabs_b.html [A world where', [2000], tabs_b, 'Even numbers from $2$ to $2000$ work here', 'id="ew-n" min="2" max="2000" step="2"' in tabs_b and 'n < 2 || n > 2000' in appjs)
tie('tabs_b.html [Why "only one way"', [360], tabs_b, 'Split $360$ in two different ways and keep splitting', 'Route 1</div>$360 = 36 \\cdot 10$' in tabs_b and 'Route 2</div>$360 = ' in tabs_b)
tie('tabs_b.html [Follow the inductive step', [359], tabs_b, 'the step for $360$ needs the cases $36$ and $10$. It does not use the case $%d$' % (360 - 1), 36 * 10 == 360)
tie('tabs_b.html [Divisor builder', [9999], tabs_b, 'Whole numbers from $2$ to $9999$ work here', 'id="db-n" min="2" max="9999"' in tabs_b and 'n < 2 || n > 9999' in appjs)
# ── tab 5 ──
W = primes_in(100, 120)
tie('tabs_b.html [&#9654; Show solution Given The integers from', [100, 120], tabs_b, 'The primes from $100$ to $120$ are $%s$. There are $%d$ of them' % (J(W), len(W)),
    'Find all the primes from $100$ to $120$' in tabs_b and 'The integers from $100$ to $120$' in tabs_b and 11 ** 2 > 120)
tie('tabs_b.html [&#9654; Show solution Given The fact from tab 2', [100], tabs_b, 'A run below $100$: the numbers after the prime $89$ are $90 = ', is_prime(89) and not any(is_prime(n) for n in range(90, 96)) and 95 < 100)
M4 = [p for p in primes_in(3, 23) if p % 4 == 3]
tie('tabs_b.html [Example 10', [4], tabs_b, 'infinitely many primes that leave remainder $3$ when divided by $4$, such as $%s$' % J(M4))
tie('tabs_b.html [&#9654; Show solution Given $p_1, \\ldots, p_k$', [3, 4], tabs_b, 'Every one of them is odd, so each is congruent to $1$ or to $3$ modulo $4$', {p % 4 for p in PRIMES[1:200]} == {1, 3})
tie('tabs_b.html [&#9654; Show solution Given $p_1, \\ldots, p_k$', [4], tabs_b, '$N$ is one less than a multiple of $4$, so $N \\equiv 3 \\pmod 4$', all((4 * k_ - 1) % 4 == 3 for k_ in range(1, 50)))
# ── practice ──
tie('practice.html [Quick practice', [49, 399], practice, 'Each question gives a number $n$ from $49$ to $399$', appjs.count('randInt(49, 399)') == 2)
# ── flashcards ──
fc_tie(22, [100, 4], 'Up to $100$, one number in $%d$ is prime. Up to $10^6$, about one in $%.1f$' % (100 // PCOUNT[100], 10 ** 6 / PCOUNT[10 ** 6]), 100 % PCOUNT[100] == 0)
fc_tie(24, [11, 13, 29, 31], 'such as $11$ and $13$, or $29$ and $31$', all(is_prime(v) for v in (11, 13, 29, 31)) and 13 - 11 == 2 and 31 - 29 == 2)
fc_tie(28, [3], 'The factors $%d$ and $%d$ of $6$ can be split between the two numbers' % tuple(flat(6)), 4 % 2 == 0 and 9 % 3 == 0)
fc_tie(42, [4], 'These are the even numbers that are not multiples of $4$: $%s$ and so on' % J(n for n in range(2, 19, 2) if n % 4))
fc_tie(46, [180, 90, 45, 15], 'Divide out $2$ three times ($%d$, $%d$, $%d$), then $3$ twice ($%d$, $%d$). What is left, $5$, is prime' % (360 // 2, 360 // 4, 360 // 8, 360 // 24, 360 // 72), vp(2, 360) == 3 and vp(3, 360) == 2)
ODD360 = [d for d in divisors(360) if d % 2]
fc_tie(59, [360, 3, 5], 'How many divisors of $360$ are odd? ||| <strong>$%d$.</strong> An odd divisor uses no $2$s. That leaves $(%d + 1)(%d + 1) = %d$ choices for the exponents of $3$ and $5$' % (len(ODD360), vp(3, 360), vp(5, 360), len(ODD360)))
# ── quizzes ──
tie('qa q1', [3, 5, 7], QA[0]['exp'], '$121 = 11 \\cdot 11$ is odd and is not a multiple of $3$, $5$ or $7$, and $25 = 5 \\cdot 5$ is not divisible by $2$ or by $3$', 121 % 2 and all(121 % p for p in (3, 5, 7)) and 25 % 2 and 25 % 3)
tie('qa q5', [6], QA[4]['exp'], 'Check against the count $\\pi(1000) = %d$: one number in about $%d$ is prime, and $\\ln 1000$ is about $%.1f$' % (PCOUNT[1000], round(1000 / PCOUNT[1000]), math.log(1000)))
tie('qa q7', [3, 12], QA[6]['exp'], 'The factor $2$ of $6$ went into $4$, and the factor $3$ went into $9$. Each of the other lines contains a false claim: $6$ does divide $12$, $6$ does not divide $5 \\cdot 7 = 35$, and $6$ does divide $6$',
    12 % 6 == 0 and 35 % 6 != 0 and 4 % 2 == 0 and 9 % 3 == 0)
e12 = [e for _, e in sorted(fac(12).items())]
tie('qa q10', [5, 3], QA[9]['exp'], 'The other three formulas give $%d$, $%d$ and $%d$ for $12$' % (sum(e + 1 for e in e12), math.prod(e12), sum(e12)))
tie('qb q2', [8, 3, 5], QB[1]['exp'], '$323$ is odd, its digits add to $%d$, and it does not end in $0$ or $5$, so $2$, $3$ and $5$ are out' % sum(map(int, '323')), 323 % 2 and 323 % 3 and 323 % 5)
tie('qb q3', [35, 13], QB[2]['exp'], 'It does not stop at the product $%d$, and it does not add the list to get $%d$' % (5 * 7, 5 + 7 + 1))
tie('qb q5', [6, 7], QB[4]['exp'], 'Multiplying the exponents gives $%d$, adding them gives $%d$, and adding $3 + 1$ to $2 + 1$ gives $%d$' % (3 * 2, 3 + 2, 3 + 1 + 2 + 1), fac(200) == {2: 3, 5: 2})
tie('qb q6', [5], QB[5]['exp'], 'and $5$ does not appear at all', 5 not in fac(2 ** 4 * 3 ** 2 * 7))
# ── drill ──
tie('drill 8', [3], C.DRILL[7]['sol'], 'The exponent of $2$ on the left is $%d$, larger than the $%d$ on the right' % (vp(2, 40), vp(2, 300)), vp(2, 40) > vp(2, 300))
tie('drill 20', [5], C.DRILL[19]['sol'], 'so only the exponents of $3$ and $5$ are chosen: $(%d + 1)(%d + 1) = %d$' % (vp(3, 2160), vp(5, 2160), len([d for d in divisors(2160) if d % 2])))
MENTION = re.compile(r'-?\d+|[A-Za-z](?:_\{?\w+\}?)? = -?\d+')
unsupported, mentions = [], 0
def read_unit(label, text):
    known, weak = set(VERIFIED.get(label, ())), []
    text = prep(text)
    for seg in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S):
        for stmt in statements(seg[0] or seg[1]):
            if not re.search(r'\d', stmt):
                continue
            nums = {int(v) for v in re.findall(r'\d+', re.sub(r'_\{[^}]*\}|_\d', '', stmt))}
            if evaluate(stmt):
                known |= nums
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
            if n_ < 3:                                   # 0, 1 and 2 appear in general statements (n >= 2, the only even prime); the fingerprints hold them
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
# A statement such as "$6 \nmid 4$" stays true when the 6 becomes a 7, a restated given has no "=" to test, and a label
# is not a statement. The sweep (s4_sweep.py) found these. Each one is rebuilt here from its numbers and has to be on the
# page as written, with the condition that makes it the right sentence.
def said(src, text, cond=True):
    A(cond and text in src, 'expected text not found (or its condition is false): ' + text)
def said_n(src, text, times, cond=True):
    A(cond and src.count(text) == times, 'expected %d time(s) (or the condition is false): %s' % (times, text))
R221, R43 = math.isqrt(221), math.isqrt(43)
# tab 1
said(tabs_a, 'For $221$ the bound is $%d$, because $%d^2 = %d$ and $%d^2 = %d$. Stopping at $11$ misses $221 = 13 \\cdot 17$' % (R221, R221, R221 ** 2, R221 + 1, (R221 + 1) ** 2),
     trial_primes(221)[-1] == 13 and PRIMES[PRIMES.index(13) - 1] == 11 and 221 == 13 * 17)
said(tabs_a, 'The bound: $%d^2 = %d$ and $%d^2 = %d$, so only primes up to $%d$ need testing' % (R221, R221 ** 2, R221 + 1, (R221 + 1) ** 2, R221))
S30, M30, G30 = sieve_as_taught(30)
said(tabs_a, '<strong>$p = 2$.</strong> Cross out $4, 6, 8, \\ldots, 30$, the even numbers from $2^2 = 4$ on.</p>', M30 == [2, 3, 5] and G30[2] == list(range(4, 31, 2)))
said(tabs_a, '<strong>$p = 3$.</strong> Start at $3^2 = 9$. The multiples of $3$ still standing are $%s$. Cross them out.' % J(G30[3]))
said(tabs_a, '<strong>$p = 5$.</strong> Start at $5^2 = 25$. Only $%s$ is still standing, because $30$ is already crossed out.' % J(G30[5]), len(G30[5]) == 1 and 30 in G30[2])
said(tabs_a, '<strong>Stop.</strong> The next prime is $7$, and $7^2 = 49$ is more than $30$.', min(v for v in S30 if v not in M30) == 7)
said(tabs_a, 'The numbers left are $%s$: the $%d$ primes up to $30$' % (J(S30), len(S30)), S30 == primes_in(2, 30))
said(tabs_a, 'If a composite candidate such as $6$ divided $n$, then $2$ and $3$ would divide $n$ too', sorted(fac(6)) == [2, 3])
# tab 2
said(tabs_a, '<strong>The list $2, 3, 5$.</strong> $N = %d$. The remainders: %s, %s, %s. The prime divisor of $%d$ is $%d$ itself, and it is new.' % (E3, div_line(E3, 2), div_line(E3, 3), div_line(E3, 5), E3, E3), is_prime(E3))
said(tabs_a, '<strong>The list $3, 5$.</strong> $N = 3 \\cdot 5 + 1 = %d = %s$. The new prime is $%d$. It is smaller than the primes on the list.' % (3 * 5 + 1, pf(16), sorted(fac(16))[0]), list(fac(16)) == [2])
said(tabs_a, '<strong>The list $2, 7$.</strong> $N = 2 \\cdot 7 + 1 = %d = %s$. This time there are two new primes, $%d$ and $%d$.' % ((15, pf(15)) + tuple(sorted(fac(15)))), len(fac(15)) == 2)
said(tabs_a, 'If $q$ were $2$, $3$, $5$ or $7$, then $q$ would divide $%d$ and $%d$, so it would divide $%d - %d = 1$' % (210, 211, 211, 210), 2 * 3 * 5 * 7 == 210)
said(tabs_a, 'The page works with products up to $10^{12}$', '1e12' in appjs)
# tab 3
said(tabs_b, '$5 \\mid 12 \\cdot 35$, because $%d = %d \\cdot 5$. Since $5 \\nmid 12$, the lemma says $5 \\mid 35$' % (12 * 35, 12 * 35 // 5), 12 % 5 and 35 % 5 == 0)
said(tabs_b, '$6 \\mid 4 \\cdot 9$, because $%d = 6 \\cdot %d$. But $6 \\nmid 4$ and $6 \\nmid 9$. The factor $4$ supplies the $2$ and the factor $9$ supplies the $3$' % (36, 6), 4 * 9 == 36 and 4 % 6 and 9 % 6 and 4 % 2 == 0 and 9 % 3 == 0)
said(tabs_b, '<strong>The prime $7$.</strong> By Theorem 4, $7 \\mid 60$ or $7 \\mid 21$. Since %s, it is the second: $7 \\mid 21$, the last factor.' % div_line(60, 7), 60 % 7 and 21 % 7 == 0)
said(tabs_b, '<strong>The prime $3$.</strong> Here $3 \\mid 60$. The hypothesis, used on the shorter product $4 \\cdot 15$, says $3 \\mid 4$ or $3 \\mid 15$. It is $3 \\mid 15$. In this case $3$ divides $21$ as well',
     4 * 15 == 60 and 60 % 3 == 0 and 4 % 3 and 15 % 3 == 0 and 21 % 3 == 0 and 'The product $4 \\cdot 15 \\cdot 21 = %d$, and the primes $7$ and $3$, which both divide $%d$' % (4 * 15 * 21, 4 * 15 * 21) in tabs_b and (4 * 15 * 21) % 21 == 0)
said(tabs_b, '$4 \\mid 2^2$, but $4 \\nmid 2$', 2 % 4 != 0)
said(tabs_b, 'Example: $7 \\nmid 10$ and $7 \\nmid 12$, so $7 \\nmid %d$' % (10 * 12), 10 % 7 and 12 % 7 and 120 % 7)
said(tabs_b, 'Modulo the prime $7$, a product of two nonzero remainders is never $0$. Modulo the composite $6$ it can be: $2 \\cdot 3 \\equiv 0 \\pmod 6$, although $2 \\not\\equiv 0 \\pmod 6$ and $3 \\not\\equiv 0 \\pmod 6$',
     is_prime(7) and all(a_ * b_ % 7 for a_ in range(1, 7) for b_ in range(1, 7)) and 2 * 3 % 6 == 0)
said(tabs_b, '$6 \\mid 4 \\cdot 9$, yet $6$ divides neither $4$ nor $9$')
said(tabs_b, '$3 \\mid 6 \\cdot 9$, and $3$ divides both factors', 6 % 3 == 0 and 9 % 3 == 0)
said(tabs_b, '$5 \\mid 2 + 3$, but $5 \\nmid 2$ and $5 \\nmid 3$', (2 + 3) % 5 == 0)
said(tabs_b, '$a^2 = a \\cdot a$, and $7$ is prime. By Euclid\'s lemma (Theorem 4), $7 \\mid a$.</li>')
said(tabs_b, 'Write $a = 7k$ for an integer $k$.</li>')
said(tabs_b, 'Then $a^2 = %dk^2$, so $%d \\mid a^2$' % (49, 49), 7 * 7 == 49)
said(tabs_b, '$12 \\mid 6^2$, but $%d \\nmid %d$' % (12 ** 2, 6 ** 2), 36 % 12 == 0 and 36 % 144 != 0)
# tab 4
said(tabs_b, 'Euclid\'s lemma fails there as well: $6$ divides $2 \\cdot 18$, because $36 = 6 \\cdot 6$, yet $6$ divides neither $2$ nor $18$ inside the even world, where $18 = 6 \\cdot 3$ does not count because $3$ is not available',
     2 * 18 == 36 and all(v % 4 == 2 for v in (2, 6, 18)) and 18 == 6 * 3 and 3 % 2 == 1)
F360 = flat(360)
said(tabs_b, 'Both routes end with three $2$s, two $3$s and one $5$', F360 == [2, 2, 2, 3, 3, 5])
said(tabs_b, '$v_7(360) = 0$, because $7 \\nmid 360$', 360 % 7 != 0)
said(tabs_b, 'The numbers $\\sqrt{3}$, $\\sqrt{5}$, $\\sqrt{6}$ and $\\sqrt{12}$ are all irrational. For $12 = %s$, the exponent of $3$ is odd' % pf(12), not any(is_square(v) for v in (3, 5, 6, 12)) and vp(3, 12) % 2 == 1)
said(tabs_b, 'Test: $56 = %s$. The exponents fit: $%d \\le %d$ for the prime $2$, and $%d \\le %d$ for the prime $7$. So $56 \\mid 1400$' % (pf(56), vp(2, 56), vp(2, 1400), vp(7, 56), vp(7, 1400)), 1400 % 56 == 0 and sorted(fac(56)) == [2, 7])
# tab 5
T221 = [p for p in PRIMES if p * p <= 223]
said(tabs_b, 'For both numbers, the primes to test are those up to $%d$: $%s$' % (R221, J(T221)), math.isqrt(223) == R221 and T221 == primes_in(2, R221))
said(tabs_b, 'The factor $13$ was the last prime on the list', T221[-1] == 13 and 221 % 13 == 0 and trial_primes(221)[-1] == 13)
said(tabs_b, 'The bound: $11^2 = 121$ is more than $120$. By Theorem 2, a composite number in this range has a prime divisor among $%s$' % J(p for p in PRIMES if p * p <= 120), PRIMES[4] == 11)
said(tabs_b, 'Write $3960$ in prime-power form, and give $v_2(3960)$, $v_3(3960)$ and $v_7(3960)$.</p>')
said(tabs_b, 'So $v_2(3960) = %d$, $v_3(3960) = %d$ and $v_7(3960) = %d$' % (vp(2, 3960), vp(3, 3960), vp(7, 3960)))
said(tabs_b, 'Is $43$ prime? $%d^2 = %d$ and $%d^2 = %d$, so test the primes up to $%d$: ' % (R43, R43 ** 2, R43 + 1, (R43 + 1) ** 2, R43) + ', '.join(div_line(43, p) for p in primes_in(2, R43)))
said(tabs_b, 'Given</span> $360 = %s$, so $v_2 = %d$, $v_3 = %d$ and $v_5 = %d$' % (pf(360), vp(2, 360), vp(3, 360), vp(5, 360)))
said(tabs_b, '$48 = %s$. It needs four $2$s and $360$ has three. So $48 \\nmid 360$' % pf(48), vp(2, 48) == 4 and vp(2, 360) == 3 and 360 % 48)
said(tabs_b, '$50 = %s$. It needs two $5$s and $360$ has one. So $50 \\nmid 360$' % pf(50), vp(5, 50) == 2 and vp(5, 360) == 1 and 360 % 50)
said(tabs_b, 'Use $360 = %s$. Which of $45$, $48$ and $50$ divide $360$?' % pf(360), 360 % 45 == 0)
said(tabs_b, 'Find $\\gcd(1400, 2940)$ and $\\operatorname{lcm}(1400, 2940)$ from the prime-power forms.</p>', 'Given</span> $a = 1400$ and $b = 2940$' in tabs_b)
def mult_parts(n, least=2):
    """The ways to write n as a product of whole numbers >= least, largest factor first."""
    out = [[n]] if n >= least else []
    for d in range(least, math.isqrt(n) + 1):
        if n % d == 0:
            out += [sorted(rest + [d], reverse=True) for rest in mult_parts(n // d, d)]
    return out
MP12 = sorted(mult_parts(12), key=lambda L: (len(L), [-v for v in L]))
said(tabs_b, 'Given</span> $\\tau(n) = 12$. Wanted: the smallest such $n$', min(n for n in range(1, 3000) if ndiv(n) == 12) == 60)
said(tabs_b, 'By Theorem 8, $12 = (e_1 + 1)(e_2 + 1) \\cdots$ So list the ways to write $12$ as a product of whole numbers that are at least $2$: ' +
     ', '.join('$%s$' % ' \\cdot '.join(map(str, L)) for L in MP12[:-1]) + ' and $%s$' % ' \\cdot '.join(map(str, MP12[-1])), len(MP12) == 4)
said(tabs_b, 'Subtract $1$ from each factor to get the exponents: ' + ', '.join('$(%s)$' % J(v - 1 for v in L) for L in MP12[:-1]) + ' and $(%s)$' % J(v - 1 for v in MP12[-1]))
CAND12 = [math.prod(p ** (v - 1) for p, v in zip(PRIMES, L)) for L in MP12]
said(tabs_b, 'The candidates: $2^{11} = %d$, $2^5 \\cdot 3 = %d$, $2^3 \\cdot 3^2 = %d$ and $2^2 \\cdot 3 \\cdot 5 = %d$' % tuple(CAND12), min(CAND12) == 60)
said(tabs_b, '$4 \\cdot 9 = 36 = 6^2$ and $\\gcd(4, 9) = 1$. Both $4 = 2^2$ and $9 = 3^2$ are squares', g(4, 9) == 1)
said(tabs_b, '$2 \\cdot 8 = 16 = 4^2$, but neither $2$ nor $8$ is a perfect square. Here $\\gcd(2, 8) = %d$' % g(2, 8), not is_square(2) and not is_square(8) and g(2, 8) != 1)
F7 = math.factorial(7)
said(tabs_b, '$7! = %d$. The six numbers are $%s$' % (F7, J(range(F7 + 2, F7 + 8))))
said(tabs_b, 'Each $7! + k$ is divisible by $k$: ' + ', '.join('$%d = %d \\cdot %d$' % (F7 + k, k, (F7 + k) // k) for k in range(2, 6)), all((F7 + k) % k == 0 for k in range(2, 8)))
said(tabs_b, '$%d$ to $%d$ are six composites in a row, and so are $90$ to $95$' % (F7 + 2, F7 + 7), not any(is_prime(v) for v in range(90, 96)) and is_prime(89) and not any(is_prime(v) for v in range(F7 + 2, F7 + 8)))
said(tabs_b, 'The list $3, 7$</div>$N = 4 \\cdot 3 \\cdot 7 - 1 = %d$, a prime, and %s' % (83, div_line(83, 4)), is_prime(83) and 4 * 3 * 7 - 1 == 83)
said(tabs_b, 'The list $3, 7, 11$</div>$N = 4 \\cdot 3 \\cdot 7 \\cdot 11 - 1 = %d = 13 \\cdot 71$. Here %s and %s. The new prime of the right kind is $71$' % (923, div_line(13, 4), div_line(71, 4)), 4 * 3 * 7 * 11 - 1 == 923 and 71 % 4 == 3 and 13 % 4 == 1)
# cheat sheet
said(body_top, 'It fails for composites: $6 \\mid 4 \\cdot 9$, but $6 \\nmid 4$ and $6 \\nmid 9$')
said(body_top, '$\\pi(100) = %d$, $\\pi(1000) = %d$ and $\\pi(1{,}000{,}000) = %s$' % (PCOUNT[100], PCOUNT[1000], sep(PCOUNT[10 ** 6])))
# flashcards
said(fc, 'Which primes do you test to decide whether $97$ is prime? ||| <strong>$2, 3, 5$ and $7$.</strong> $7^2 = 49 \\le 97$ and $11^2 = 121 &gt; 97$. None of the four divides $97$, so $97$ is prime', T97 == [2, 3, 5, 7] and is_prime(97))
said(fc, 'Euclid\'s construction on the list $3, 5$ ||| <strong>$N = 3 \\cdot 5 + 1 = 16 = 2^4$, so the new prime is $2$.</strong>')
said(fc, 'Examples: $\\pi(10) = %d$, $\\pi(100) = %d$ and $\\pi(1000) = %d$' % (PCOUNT[10], PCOUNT[100], PCOUNT[1000]))
said(fc, '$6 \\mid 4 \\cdot 9$, but $6 \\nmid 4$ and $6 \\nmid 9$. The factors $2$ and $3$ of $6$ can be split between the two numbers')
said(fc, 'True or false: if $12 \\mid a^2$, then $12 \\mid a$. ||| <strong>False.</strong> $12 \\mid 6^2$, since $36 = %d \\cdot 12$, but $12 \\nmid 6$' % (36 // 12), 36 % 12 == 0 and 6 % 12)
said(fc, 'Example: $v_2(360) = %d$ and $v_7(360) = %d$' % (vp(2, 360), vp(7, 360)))
said(fc, 'Is $360 = 8 \\cdot 45$ a prime factorization? ||| <strong>No.</strong> It is a factorization, but $8$ and $45$ are not primes', 8 * 45 == 360 and not is_prime(8) and not is_prime(45))
said(fc, 'Does $48$ divide $360$? ||| <strong>No.</strong> $48 = %s$ and $360 = %s$. The exponent of $2$ in $48$ is $%d$, which is larger than $%d$' % (pf(48), pf(360), vp(2, 48), vp(2, 360)), 360 % 48)
said(fc, 'Find $\\gcd(360, 252)$ and $\\operatorname{lcm}(360, 252)$ from the exponents. ||| <strong>$%d$ and $%d$.</strong> $360 = %s$ and $252 = %s$' % (g(360, 252), lcm(360, 252), pf(360), pf(252)))
# quizzes and drill
said(QA[2]['exp'], 'Only one such prime is promised: $14 = 2 \\cdot 7$ has $2^2 \\le 14$, but $7^2 = 49$ is greater than $14$')
said(QA[5]['exp'], 'It need not divide both: $3 \\mid 6 \\cdot 5$ and $3 \\nmid 5$', 6 % 3 == 0)
said(QA[5]['exp'], 'The statement about a sum is false: $5 \\mid 2 + 3$, and $5$ divides neither $2$ nor $3$')
said(QA[6]['q'], 'Euclid\'s lemma fails for the composite number $6$', QA[6]['opts'][0].startswith('$6 \\mid 4 \\cdot 9$'))
said(QA[6]['exp'], '$4 \\cdot 9 = 36 = 6 \\cdot 6$, and neither $4$ nor $9$ is a multiple of $6$. The factor $2$ of $6$ went into $4$, and the factor $3$ went into $9$')
said(QA[7]['exp'], '$12 = 2 \\cdot 2 \\cdot 3$ needs three primes, not two, and $2 \\cdot 3 \\cdot 2$ is the same factorization in another order', flat(12) == [2, 2, 3])
said(QB[0]['exp'], 'For $103$, test the primes with $p^2 \\le 103$, which are $2$, $3$, $5$ and $7$', [p for p in PRIMES if p * p <= 103] == [2, 3, 5, 7])
NB6, DB6 = 2 ** 4 * 3 ** 2 * 7, 2 ** 3 * 3 * 7
said(QB[5]['exp'], 'no exponent may be larger than the one in $2^4 \\cdot 3^2 \\cdot 7$. In $2^3 \\cdot 3 \\cdot 7$ the exponents are $%d \\le %d$, $%d \\le %d$ and $%d \\le %d$, and the other factor is $2 \\cdot 3 = %d$' %
     (vp(2, DB6), vp(2, NB6), vp(3, DB6), vp(3, NB6), vp(7, DB6), vp(7, NB6), NB6 // DB6), QB[5]['q'] == 'Which of these numbers divides $2^4 \\cdot 3^2 \\cdot 7$?' and NB6 % DB6 == 0)
said(QB[5]['exp'], 'The others fail: $3^3$ has too many $3$s, $2^5$ has too many $2$s, and $5$ does not appear at all',
     QB[5]['opts'][1:] == ['$2^2 \\cdot 3^3 \\cdot 7$', '$2^5 \\cdot 3 \\cdot 7$', '$2 \\cdot 3 \\cdot 5$'] and all(NB6 % v for v in (4 * 27 * 7, 32 * 3 * 7, 30)))
said(QB[6]['exp'], 'Lowering $5^2$ to $5$ leaves a number that $a$ does not divide', (2 ** 3 * 3 ** 3 * 5 * 7) % (2 ** 3 * 3 * 5 ** 2) != 0 and QB[6]['opts'][3] == '$2^3 \\cdot 3^3 \\cdot 5 \\cdot 7$')
said(QB[8]['q'], 'You know that $7 \\mid 15n$ for some integer $n$', QB[8]['opts'] == ['$7 \\mid n$, because $7$ is prime and $7 \\nmid 15$', '$7 \\mid 15$, because $7$ divides the first factor',
     'Nothing follows, because $15$ is not a prime', '$n = 7$, because no other value of $n$ works'])
said(QB[8]['exp'], 'Euclid\'s lemma says $7 \\mid 15$ or $7 \\mid n$. Since %s, the first is false, so $7 \\mid n$' % div_line(15, 7), is_prime(7))
said(QB[8]['exp'], 'for $n = 14$, $15 \\cdot 14 = %d = 7 \\cdot %d$' % (210, 30), 14 % 7 == 0 and 14 != 7)
F6 = math.factorial(6)
said(QB[9]['q'], 'Note that $6! = %d$. Which statement about the five numbers $%s$ is correct?' % (F6, J(range(F6 + 2, F6 + 7))))
said(QB[9]['opts'][0], 'All five are composite: $%d + k$ is a multiple of $k$ for $k = 2$ to $6$' % F6, not any(is_prime(F6 + k) for k in range(2, 7)))
said(QB[9]['opts'][2], 'Two are prime: $%d$ and $%d$ are odd' % (F6 + 3, F6 + 5), not is_prime(F6 + 3) and not is_prime(F6 + 5))
said(QB[9]['opts'][3], 'All five are prime: $%d + k$ leaves remainder $k$ on division by $%d$' % (F6, F6))
said(QB[9]['exp'], '$k$ divides $%d$ and $k$ divides $k$, so $k$ divides $%d + k$' % (F6, F6), all(F6 % k == 0 for k in range(2, 7)))
D17 = C.DRILL[16]
said(D17['sol'], 'Each exponent on the left is at most the one on the right: $%d \\le %d$ for the prime $3$, and $%d \\le %d$ for the prime $7$' % (vp(3, 63), vp(3, 2646), vp(7, 63), vp(7, 2646)), D17['d'] == 63 and D17['n'] == 2646)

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
cards3 = [int(v) for v in re.findall(r'<div class="fc-title">(\d)\. ', tabs_b)]
A(runs_ok(cards3, starts=(1,)), 'numbered cards run 1, 2, 3: %s' % cards3)
for fn, pat in (('euSet', r'onclick="euSet\(\[([\d,]+)\]\)">([^<]*)<'), ('ewSet', r'onclick="ewSet\((\d+)\)">([^<]*)<'), ('dbSet', r'onclick="dbSet\((\d+)\)">([^<]*)<')):
    found = re.findall(pat, tabs_a + tabs_b)
    A(len(found) >= 4, 'the preset buttons of %s were found: %d' % (fn, len(found)))
    for arg, lab in found:
        want = arg.replace(',', ', ')
        A(lab == want or (fn == 'euSet' and (lab == want + ' alone' or not re.search(r'\d', lab))), 'a preset button of %s is labelled "%s" but sets %s' % (fn, lab, arg))
opts_ = re.findall(r'<option value="(\d+)"(?: selected)?>(\d+)</option>', tabs_a)
A(len(opts_) == 3 and all(v == lab for v, lab in opts_), 'the sieve size menu shows the sizes it sets: %s' % opts_)
A('id="dr-score">Correct: 0 / %d<' % len(C.DRILL) in practice, 'the drill score pill shows the number of drill items')
for qid, name in (('qa', 'Quiz A &middot; Overview'), ('qb', 'Quiz B &middot; Apply It')):
    A('<h2>%s (%d questions)</h2>' % (name, len(C.QUIZ[qid])) in practice and 'id="score-%s">Score: 0 / %d<' % (qid, len(C.QUIZ[qid])) in practice, '%s: the heading and the score pill show the number of questions' % qid)
A('</a>: Number Theory 4, Primes and Unique Factorization.' in practice, 'the footer names Number Theory 4')

# ───────── 10d. numbered references name the right thing ─────────
# "Theorem 4", "Sheet 9" and "tab 2" are labels: the scanner cannot tell whether the number is the right one. Each
# reference below is listed with the thing it has to point at. The titles are read from the page, so a renumbered
# theorem, tab or sheet turns every stale reference into a failure, and a reference that is not listed fails too.
THM_TITLE = {int(n_): t.strip() for n_, t in re.findall(r'fc-title">Theorem (\d): ([^<]*)<', tabs_a + tabs_b)}
TAB_TITLE = {int(n_): t for n_, t in re.findall(r"switchTab\('t\d', this\)\">(\d) ([^<]*)<", body_top)}
SER_TITLE = {int(n_): _html.unescape(t) for n_, t in re.findall(r'class="rm-chip[^"]*"><b>(\d+)</b>([^<]*)<', body_top)}
REF_NAME = {
    'T': (THM_TITLE, {'pd': 'a prime divisor exists', 'sqrt': 'the square-root bound', 'inf': 'there are infinitely many primes', 'lemma': "Euclid's lemma",
                      'prod': 'a prime that divides a product divides a factor', 'fta': 'the fundamental theorem of arithmetic', 'test': 'the divisor test',
                      'tau': 'the number of divisors', 'irr': '$\\sqrt{2}$ is irrational'}),
    'B': (TAB_TITLE, {'p': 'Primes', 'i': 'Infinitely Many Primes', 'l': "Euclid's Lemma", 'u': 'Unique Factorization', 'w': 'Worked Examples'}),
    'S': (SER_TITLE, {'mod': 'Modular Arithmetic', 'gcd': 'GCD and Euclid', 'bez': 'Bézout', 'primes': 'Primes', 'inv': 'Inverses, Prime Moduli', 'phi': "Euler's Totient",
                      'fermat': 'Fermat and Euler', 'crt': 'Chinese Remainder Theorem', 'rsa': 'RSA', 'prob': 'Side branch: Probability in Cryptography'}),
}
# titles in Sheets 1, 2 and 3 that this sheet points at, as read in those sheets on 2026-12-14 (rechecked below when their sources sit beside this folder)
EXT_TITLE = {'1.T6': 'arithmetic with congruences', '2.T2': 'the GCD from prime factorizations', '2.B4': 'Scaling Up', '3.T2': "B&eacute;zout's identity", '3.T5': "Euclid's lemma"}
REFS = r'''
body_top.html | S2:gcd S3:bez | Sheets 2 and 3 used primes as a tool
body_top.html | S3:bez | <strong>Euclid's lemma</strong> from Sheet 3
body_top.html | S1:mod | where $d$ is a positive integer (Sheet 1)
body_top.html | S2:gcd | the least common multiple (Sheet 2)
body_top.html | S1:mod S5:inv | $n \mid (a - b)$ (Sheet 1). Used in the preview of Sheet 5 and in Example 10
body_top.html | S1:mod | <strong>Used from Sheet 1:</strong> the definition of "divides,"
body_top.html | S2:gcd | <strong>Used from Sheet 2:</strong> the words prime and composite
body_top.html | S2:gcd | Sheet 2 also proved unique factorization once
body_top.html | S3:bez | <strong>Used from Sheet 3:</strong> B&eacute;zout's identity. Sheet 3 also proved Euclid's lemma
body_top.html | B1:p | a composite $n$ has one with $p^2 \le n$. (tab 1)
body_top.html | B2:i | there are infinitely many primes. (tab 2)
body_top.html | B3:l | for two factors and for any number of factors. (tab 3)
body_top.html | B4:u | a prime factorization exists, and it is unique. (tab 4)
body_top.html | B4:u | and that $\sqrt{2}$ is irrational. (tab 4)
body_top.html | B2:i | Tab 2 states the prime number theorem without proof
body_top.html | S5:inv B3:l | Sheet 5: modulo a prime, a product is $0$ only when one of its factors is $0$. Tab 3 previews it.
body_top.html | S6:phi S8:crt | Sheets 6 to 8: Euler's totient, the theorems of Fermat and Euler, and the Chinese remainder theorem.
body_top.html | S9:rsa B4:u | Sheet 9: RSA, which is built from two large primes. Tab 4 says which facts from this sheet it rests on
body_top.html | S9:rsa | which RSA needs in Sheet 9.
body_top.html | S2:gcd | and the LCM takes the larger (Sheet 2).
tabs_a.html | S1:mod | By the well-ordering principle (Sheet 1), it has a smallest element. Call it $d$.
tabs_a.html | T1:pd | which is prime by Theorem 1. $m$: the other factor
tabs_a.html | T1:pd | greater than $1$. By Theorem 1 it is prime. Write $n = pm$.
tabs_a.html | T2:sqrt | If none divides $n$, then $n$ is prime, by Theorem 2.
tabs_a.html | T2:sqrt | none of the four primes divides $97$. By Theorem 2, $97$ is prime.
tabs_a.html | T1:pd | (step 2 of Theorem 1), and you would have found them first
tabs_a.html | S2:gcd E2.B4 | Sheet 2 (tab 4) counted that cost
tabs_a.html | S7:fermat | Fermat's little theorem, which is the subject of Sheet 7.
tabs_a.html | T2:sqrt | By Theorem 2 it has a prime divisor $p$ with $p^2 \le c$
tabs_a.html | T1:pd | is $pk$ with $1 &lt; k &lt; p$. By Theorem 1, $k$ has a prime divisor
tabs_a.html | T2:sqrt | No remainder is $0$. By Theorem 2, $223$ is prime.
tabs_a.html | T1:pd | divided by each prime on the list. By Theorem 1, $N$ has a prime divisor.
tabs_a.html | T1:pd | so $N &gt; 1$. By Theorem 1, some prime $q$ divides $N$.
tabs_a.html | S9:rsa | RSA (Sheet 9) needs two large primes.
tabs_a.html | T3:inf | Primes of any size exist by Theorem 3, and they are common enough
tabs_a.html | T3:inf | found in October 2024. Theorem 3 says it is not the largest prime
tabs_a.html | T1:pd | $N &gt; 1$, so by Theorem 1 some prime $q$ divides $211$.
tabs_b.html | S3:bez | <p>Sheet 3 proved Euclid's lemma from B&eacute;zout's identity
tabs_b.html | B4:u | onclick="goTab('t4'); return false;">tab 4</a> rests on it.
tabs_b.html | S3:bez E3.T5 | Sheet 3 (Theorem 5) proved a more general form
tabs_b.html | S3:bez E3.T2 | <strong>Use B&eacute;zout's identity</strong> (Sheet 3, Theorem 2).
tabs_b.html | T4:lemma | If $n$ is prime, statement 2 is Theorem 4.
tabs_b.html | T4:lemma | <strong>The plan.</strong> Theorem 4 handles two factors.
tabs_b.html | T4:lemma | That leaves a product of two numbers, and Theorem 4 applies.
tabs_b.html | T4:lemma | <strong>Use Theorem 4.</strong> Since $p \mid A \cdot a_{n+1}$
tabs_b.html | T4:lemma | <strong>The prime $7$.</strong> By Theorem 4, $7 \mid 60$ or $7 \mid 21$.
tabs_b.html | B4:u | <h3>Three uses, before tab 4</h3>
tabs_b.html | T4:lemma | $a^2 = a \cdot a$, so Theorem 4 gives $p \mid a$ or $p \mid a$.
tabs_b.html | T4:lemma | If $p$ divided $ab$, Theorem 4 would make it divide $a$ or $b$.
tabs_b.html | S5:inv | 3. Preview of Sheet 5: products that are $0$ modulo a prime
tabs_b.html | S1:mod T4:lemma | In the language of Sheet 1, $p \mid ab$ reads $ab \equiv 0 \pmod p$. So Theorem 4 says: if $ab \equiv 0 \pmod p$
tabs_b.html | S5:inv | Sheet 5 starts from this difference between prime and composite moduli
tabs_b.html | T4:lemma | By Euclid's lemma (Theorem 4), $7 \mid a$.
tabs_b.html | S3:bez | Sheet 3 gave a compact proof of both as extra depth.
tabs_b.html | S1:mod | By the well-ordering principle (Sheet 1) it has a smallest element. Call it $n$.
tabs_b.html | S3:bez | Sheet 3 used that form for the same theorem.
tabs_b.html | T5:prod | By Theorem 5, in its form for prime factors, $p_1$ is equal to one of the $q$'s
tabs_b.html | T5:prod x2 | divides the right side, so by Theorem 5 it equals one of the $q$'s. Renumber so that
tabs_b.html | T7:test | <strong>The plan.</strong> By Theorem 7, a divisor is the same thing as a choice of
tabs_b.html | T7:test | <strong>Describe the divisors.</strong> By Theorem 7, the positive divisors of $n$ are exactly
tabs_b.html | T6:fta | By the uniqueness part of Theorem 6 they are different numbers.
tabs_b.html | S2:gcd E2.T2 | <p>Sheet 2 (Theorem 2) read the GCD from prime factorizations
tabs_b.html | T7:test | which is Theorem 7 above.
tabs_b.html | S2:gcd | which Sheet 2 proved by a different route
tabs_b.html | T7:test | <strong>Why, for the GCD.</strong> By Theorem 7, $d$ divides both $a$ and $b$ exactly when
tabs_b.html | S9:rsa | <p>RSA (Sheet 9) starts with two large primes $p$ and $q$
tabs_b.html | T3:inf | Primes of any size exist (Theorem 3), and they are common enough to find by test
tabs_b.html | B2:i | onclick="goTab('t2'); return false;">tab 2</a>).</li>
tabs_b.html | T8:tau | <strong>The product has one factorization.</strong> By Theorem 8, $n = pq$ has $(1 + 1)(1 + 1) = 4$ positive
tabs_b.html | S2:gcd E2.B4 | and Sheet 2 (tab 4) showed how fast that cost grows
tabs_b.html | S2:gcd | A toy version from Sheet 2: $8633 = 89 \cdot 97$.
tabs_b.html | T2:sqrt | <li>By Theorem 2, $223$ is prime.</li>
tabs_b.html | T2:sqrt | is more than $120$. By Theorem 2, a composite number in this range has a prime divisor
tabs_b.html | S2:gcd | Check with the product rule from Sheet 2: $140 \cdot 29{,}400
tabs_b.html | T8:tau | <li>By Theorem 8, $12 = (e_1 + 1)(e_2 + 1) \cdots$
tabs_b.html | B4:u | every exponent in its prime-power form is even (tab 4).
tabs_b.html | B2:i | The fact from <a href="#" onclick="goTab('t2'); return false;">tab 2</a>: for $n \ge 2$
tabs_b.html | T6:fta | Write $N$ as a product of primes (Theorem 6).
tabs_b.html | S1:mod E1.T6 | because congruences can be multiplied (Sheet 1, Theorem 6).
practice.html | S5:inv | <strong>Sheet 5: Modular Inverses and Prime Moduli.</strong>
practice.html | S5:inv | which says $ax \equiv 1 \pmod n$. Sheet 5 starts there.
practice.html | S6:phi | Euler's totient function (Sheet 6)
practice.html | S7:fermat | Fermat's little theorem and Euler's theorem (Sheet 7)
practice.html | S8:crt | the Chinese remainder theorem (Sheet 8)
practice.html | S9:rsa | RSA (Sheet 9), which is built on two large primes
practice.html | S10:prob | Sheet 10 is a side branch on probability in cryptography
fc_data.txt | T1:pd | The first comes from Theorem 1, the second from the remainder $1$.
fc_data.txt | T4:lemma | The proof is an induction on $n$ that uses Theorem 4.
fc_data.txt | T5:prod | By Theorem 5, $p$ divides some $q_i$
fc_data.txt | S5:inv | Preview of Sheet 5: a product that is $0$ modulo a prime
content_data.py | T2:sqrt | What does the square-root bound (Theorem 2) say about a composite number $n$?
content_data.py | T1:pd | By Theorem 1 some prime does divide $N$
content_data.py | T5:prod | so by Theorem 5 it equals one of the $q$'s. Cancel and repeat
content_data.py | S1:mod | The well-ordering principle (Sheet 1).
content_data.py | T1:pd | Since $N &gt; 1$, Theorem 1 gives a prime $q$ that divides $N$.
content_data.py | T4:lemma | By Theorem 4, $p \mid A$ or $p \mid a_{n+1}$.
content_data.py | T6:fta | Unique factorization (Theorem 6).
app.js | T2:sqrt | has a prime factor whose square is at most ' + M + ' (Theorem 2), so it has been crossed out already.
app.js | T4:lemma | That is Euclid\'s lemma (Theorem 4).
app.js | T6:fta | By Theorem 6 there is no other way.
app.js | T8:tau | positive divisors (Theorem 8)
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
    rest = re.sub(r'fc-title">Theorem \d:|proof-head">Proof of Theorem \d|\|\|\| Theorem \d:|"ref": "tab \d"|# Sheet 4 data', ' ', rest)     # headings, flashcard titles and quiz tags have their own checks
    stray = re.findall(r'.{0,40}(?:Theorems? \d|\bSheets? \d|\b[Tt]abs? \d).{0,20}', rest)
    A(not stray, '%s: a numbered reference that is not on the reference list: %s' % (name, stray[:3]))
# a proof sits under the theorem it proves, and a flashcard that states a theorem carries its number
for name, s_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b)):
    heads = re.findall(r'fc-title">Theorem (\d):|proof-head">Proof of Theorem (\d)', s_)
    last, under = None, []
    for th, pr in heads:
        if th:
            last = th
        else:
            under.append(pr == last)
    A(under and all(under), '%s: each "Proof of Theorem N" follows the statement of Theorem N' % name)
FC_THM = {1: 'a prime divisor exists', 2: 'the square-root bound', 3: "Euclid's theorem", 4: "Euclid's lemma", 5: 'more than two factors', 6: 'the fundamental theorem of arithmetic',
          7: 'the divisor test', 8: 'the number of divisors', 9: 'why is $\\sqrt{2}$ irrational?'}
A({int(n_): t for n_, t in re.findall(r'\|\|\| Theorem (\d): (.*?) \|\|\|', fc)} == FC_THM, 'the nine theorem flashcards carry the numbers of their theorems')
A(all(FC_THM[n_] == THM_TITLE.get(n_) for n_ in (1, 2, 4, 6, 7, 8)) and 'infinitely many primes' in THM_TITLE.get(3, '') and 'divides a product' in THM_TITLE.get(5, '') and 'irrational' in THM_TITLE.get(9, ''),
  'the theorem flashcards use the titles of the theorems')
ptitles = [p_['title'] for p_ in C.PROOFS]
A([t[:9] for t in ptitles] == ['Proof %d: ' % i for i in range(1, 6)], 'the proof builder numbers its proofs 1 to 5: %s' % ptitles)
A(all(q_['ref'] in ('tab 1', 'tab 2', 'tab 3', 'tab 4') for qz in C.QUIZ.values() for q_ in qz), 'each quiz question names a study tab to review')
# the same titles in the sheets this one points back to, when their sources are here
for key, title in EXT_TITLE.items():
    sh, kind, num = key[0], key[2], key[3:]
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sheet-%s-src' % sh)
    if os.path.isdir(folder):
        other = ''.join(open(os.path.join(folder, f_), encoding='utf-8').read() for f_ in ('body_top.html', 'tabs_a.html', 'tabs_b.html'))
        pat = 'fc-title">Theorem %s: %s' % (num, title) if kind == 'T' else "switchTab('t%s', this)\">%s %s<" % (num, num, title)
        A(pat in other, 'Sheet %s still has %s %s titled "%s"' % (sh, {'T': 'Theorem', 'B': 'tab'}[kind], num, title))

# ───────── 10e. more sentences the sweep found: general statements with a number in them, and the colour key ─────────
said(tabs_a, 'If $1$ counted as a prime, then $6 = 2 \\cdot 3 = 1 \\cdot 2 \\cdot 3 = 1 \\cdot 1 \\cdot 2 \\cdot 3$ would be different prime factorizations of $6$', flat(6) == [2, 3])
said(body_top, 'The product $1 \\cdot 2 \\cdot 3 \\cdots n$. Example: $5! = %d$.' % math.factorial(5))
said(tabs_a, '$n!$: the product $1 \\cdot 2 \\cdot 3 \\cdots n$.')
GAPS = all(not is_prime(math.factorial(n_) + k_) for n_ in range(2, 9) for k_ in range(2, n_ + 1)) and all(len(range(2, n_ + 1)) == n_ - 1 for n_ in range(2, 9))
said(tabs_a, 'The $n - 1$ consecutive numbers $n! + 2,\\ n! + 3,\\ \\ldots,\\ n! + n$ are all composite.', GAPS)
said(fc, 'How do you build $n - 1$ composite numbers in a row? ||| <strong>Take $n! + 2,\\ n! + 3,\\ \\ldots,\\ n! + n$.</strong>', GAPS)
said(QA[4]['exp'], 'Half of $1000$, the square root of $1000$ and $\\ln 1000$ are all far from $%d$.' % PCOUNT[1000], all(abs(v - PCOUNT[1000]) > 100 for v in (1000 / 2, math.sqrt(1000), math.log(1000))))
# Example 10: every step, tried on lists of primes of the form 4k + 3
P43 = [p for p in PRIMES if p % 4 == 3][:7]
ok43 = True
for r_ in range(1, 5):
    for lst in itertools.combinations(P43, r_):
        N_ = 4 * math.prod(lst) - 1
        qs = [q_ for q_ in sorted(fac(N_)) if q_ % 4 == 3]
        ok43 = ok43 and N_ % 4 == 3 and N_ > 1 and N_ % 2 == 1 and all(q_ % 4 in (1, 3) for q_ in fac(N_)) and qs and not set(fac(N_)) & set(lst) and g(N_, 4 * math.prod(lst)) == 1
said(tabs_b, '<h3>Example 10: primes that leave remainder $3$ <span', ok43)
said(tabs_b, 'Given</span> $p_1, \\ldots, p_k$: any finite list of primes with $p_i \\equiv 3 \\pmod 4$. $N = 4\\,p_1 p_2 \\cdots p_k - 1$. $q$: a prime divisor of $N$. Wanted: a prime $q \\equiv 3 \\pmod 4$ that is not on the list.', ok43)
said(tabs_b, '$N$ is one less than a multiple of $4$, so $N \\equiv 3 \\pmod 4$. Also $N &gt; 1$, and $N$ is odd.', ok43)
said(tabs_b, 'If all of them were congruent to $1$, their product $N$ would be congruent to $1$ as well, because congruences can be multiplied (Sheet 1, Theorem 6). But $N \\equiv 3 \\pmod 4$.',
     all(a_ * b_ % 4 == 1 for a_ in range(1, 60, 4) for b_ in range(1, 60, 4)))
said(tabs_b, 'So some prime divisor $q$ of $N$ has $q \\equiv 3 \\pmod 4$.', ok43)
said(tabs_b, 'If it were, $q$ would divide $4\\,p_1 p_2 \\cdots p_k$ and $N$, so it would divide their difference, which is $1$.', ok43)
# the sieve: the steps the text refers to by number, and the colour key
sv_ol = re.findall(r'<li>(.*?)</li>', tabs_a[tabs_a.index('<h3>Listing primes: the sieve of Eratosthenes</h3>'):tabs_a.index('Show why the sieve works')], flags=re.S)[:5]
A(len(sv_ol) == 5 and 'is prime. Call it $p$' in sv_ol[1] and sv_ol[2].startswith('Cross out the multiples of $p$, starting at $p^2$') and sv_ol[3] == 'Repeat steps 2 and 3 for as long as $p^2 \\le M$.',
  'the sieve has five steps: step 2 picks the prime, step 3 crosses out from p squared, step 4 repeats steps 2 and 3')
said(tabs_a, 'Since $c$ is a multiple of $p$ and $c \\ge p^2$, step 3 crosses it out.')
said(tabs_a, 'Step 3 only removes numbers $pk$ with $k \\ge p \\ge 2$.')
sv_cls = {int(p_): c_ for p_, c_ in re.findall(r"(\d+): '(c\d+)'", re.search(r'var SV_CLS = \{([^}]*)\}', appjs).group(1))}
sv_max = max(int(v) for v, _ in opts_)
A(sorted(sv_cls) == [p for p in PRIMES if p * p <= sv_max], 'the sieve colours cover the primes it crosses out with, up to the largest size on its menu: %s' % sorted(sv_cls))
for cls, lab in re.findall(r'<span class="sv-k (c\d+)">([^<]*)</span>', tabs_a):
    A([int(v) for v in re.findall(r'\d+', lab)] == sorted(p_ for p_, c_ in sv_cls.items() if c_ == cls), 'the colour key entry "%s" names the primes drawn in that colour' % lab)
A(len(re.findall(r'<span class="sv-k c\d+">', tabs_a)) == len(set(sv_cls.values())), 'the colour key has one entry per colour')

# ───────── 10f. dated facts and sources, as read for this build (2026-12-14); each is on the educator review list ─────────
MEXP = 136279841                                         # exponent of the largest known prime, 2^p - 1, found in October 2024
MDIG = math.floor(MEXP * math.log10(2)) + 1              # number of digits of 2^p - 1
said(tabs_a, 'As of late 2026, the largest known prime is $2^{%s} - 1$, a number with more than $%d$ million digits, found in October 2024.' % (sep(MEXP), MDIG // 10 ** 6),
     is_prime(MEXP) and MDIG % 10 ** 6 > 0 and '{,}' in sep(MEXP))
said(tabs_a, 'Whether there are infinitely many twin primes is not known (as of late 2026).')
said(tabs_a, 'The method is named after Eratosthenes of Cyrene, a Greek scholar of the third century BC.')
said(tabs_a, 'The argument is Proposition 20 in Book IX of Euclid\'s <em>Elements</em>, written around 300 BC.')
said(tabs_a, 'Jacques Hadamard and Charles Jean de la Vall&eacute;e Poussin proved it in 1896, independently.')
said(tabs_b, 'The lemma is Proposition 30 in Book VII of Euclid\'s <em>Elements</em>.')
said(tabs_b, 'The key steps are in Euclid\'s <em>Elements</em> (Book VII, Propositions 30 to 32). An early complete proof of the uniqueness part is in Gauss\'s <em>Disquisitiones Arithmeticae</em> of 1801.')

# ───────── 11. cross-references ─────────
SHEET_THEOREMS = {1: 6, 2: 6, 3: 7}                     # how many theorems Sheets 1, 2 and 3 have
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
A('SHEET 4 OF 10' in body_top and body_top.count('class="rm-chip') == 10 and body_top.count('rm-chip here') == 1, 'the header says Sheet 4 of 10 and the roadmap has ten chips, one of them marked')
for n_, title in ((5, 'Modular Inverses and Prime Moduli'),):
    A('Sheet %d: %s' % (n_, title) in practice, 'the next sheet is named in "What comes next"')

# ───────── 12. reviewed numbers: nothing with a number in it changes without a new reading ─────────
# Sections 1 to 11 test what can be computed. What is left (a general statement such as n >= 2, a number in running
# text, a quiz distractor) was read by a person. This section records, unit by unit, a fingerprint of every statement
# and every plain-text number, in reviewed_numbers.txt. If a unit's fingerprint changes, the check fails and names the
# unit: reread it, then run "python3 -B verify.py --pin" to record the new state. NT4_NO_PINS=1 skips this section
# (the planted-error tests use that to measure what sections 1 to 11 catch on their own).
def unit_tokens(text):
    text = nosvg(text)
    toks = [s_ for seg in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S) for s_ in statements(seg[0] or seg[1]) if re.search(r'\d', s_)]
    masked = re.sub(r'&#?\w+;', ' ', re.sub(r'\$\$.*?\$\$|\$[^$\n]*\$', ' ', re.sub(r'<[^>]*>', ' ', text), flags=re.S))
    return toks + ['T' + m.group(0) for m in re.finditer(r'(?<![\w.])\d[\d,]*', masked)]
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
elif not os.environ.get('NT4_NO_PINS'):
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
# Each induction writes out its hypothesis and its goal in full ("That is, assume: ..."), so that a reader can match
# them against the end of the step. The same wording is used in every sheet of the series.
_indb = open(os.path.join(HERE, 'tabs_b.html'), encoding='utf-8').read()
_EM = '<em>"%s"</em>'
def _ind_check(name, start, stop, seq):
    a = _indb.find(start)
    b = _indb.find(stop, a) if a >= 0 else -1
    part, pos, at = _indb[a:b] if a >= 0 and b >= 0 else '', [], 0
    for t in seq:
        at = part.find(t, at); pos.append(at)
        if at < 0: break
        at += len(t)
    check(bool(part) and len(pos) == len(seq) and all(q >= 0 for q in pos),
          '%s: the statement, the hypothesis and the goal are written out in full, in order: %s' % (name, pos))
_T5 = 'If $p$ divides a product of %s integers, then $p$ divides at least one of them.'
_ind_check('induction for Theorem 5', 'Proof of Theorem 5: induction on the number of factors', 'End of proof', [
    'Let $P(n)$ be the statement:', _EM % (_T5 % '$n$'),
    'Assume $P(n)$ is true for some integer $n \\ge 1$. That is, assume:', _EM % (_T5 % '$n$'),
    'This is the inductive hypothesis. The goal is to show $P(n + 1)$, that is:', _EM % (_T5 % '$n + 1$'),
    'In both cases $p$ divides one of the $n + 1$ factors. That is the statement of $P(n + 1)$, so $P(n + 1)$ is true.'])
_ind_check('strong induction for Theorem 6, part 1', 'Proof of Theorem 6, part 1: a factorization exists (strong induction)', 'End of part 1', [
    'let $P(n)$ be the statement:', _EM % '$n$ can be written as a product of primes.',
    'assume $P(m)$ is true for every integer $m$ with $2 \\le m &lt; n$. That is, assume:',
    _EM % 'Every integer $m$ with $2 \\le m &lt; n$ can be written as a product of primes.',
    'This is the strong inductive hypothesis. The goal is to show $P(n)$, that is:', _EM % '$n$ can be written as a product of primes.',
    'In both cases $n$ can be written as a product of primes. That is the statement of $P(n)$, so $P(n)$ is true.'])
_T6 = 'If a product of %s primes equals a product of $k$ primes, then $k = %s$, and the second list is the first list in some order.'
_ind_check('induction for Theorem 6, part 2', 'Show part 2 as a formal induction', 'So two prime factorizations of the same number are the same list.', [
    'Let $P(j)$ be the statement:', _EM % (_T6 % ('$j$', 'j')),
    'Assume $P(j)$ is true for some integer $j \\ge 1$. That is, assume:', _EM % (_T6 % ('$j$', 'j')),
    'This is the inductive hypothesis. The goal is to show $P(j + 1)$, that is:', _EM % (_T6 % ('$j + 1$', 'j + 1')),
    'Apply the inductive hypothesis with $k - 1$ in the place of $k$: it gives $k - 1 = j$',
    '$k = j + 1$, and the full lists agree. That is the statement of $P(j + 1)$, so $P(j + 1)$ is true.'])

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
              'key rows': 59,
              'key notes': 4,
              'keys left as sentences': 0,
              'links': 36,
              'links to other sheets': 4,
              'citations left as text': 19,
              'statements stored': 4,
              'chains stacked': 1}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=4)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))

print('%d checks, %d statements evaluated by the scanner, %d statements with numbers left to other checks' % (checks, scanned, len(leftover)))
print('lists: %d %s; prime/composite sentences: %d; division lines: %d; products with exponents: %d' % (lists_seen, list_kinds, claims, all_lines, power_products))
if fails:
    print('FAILED: %d' % len(fails))
    for f_ in fails:
        print('  -', f_)
    sys.exit(1)
print('all checks passed')
