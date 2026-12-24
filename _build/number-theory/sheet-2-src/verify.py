#!/usr/bin/env python3
"""Check the mathematics in Number Theory 2: GCD and the Euclidean Algorithm.

1. Structured data: every drill answer is recomputed from its numbers; proof-builder orders are valid.
2. Scanner: every purely numeric statement inside $...$ anywhere in the sheet source is evaluated:
   arithmetic chains (21 \\cdot 1260 = 26460 = 252 \\cdot 105), division lines (252 = 2(105) + 42),
   GCD and LCM values (\\gcd(252, 105) = 21), remainders, divisibility and fractions.
   A purely numeric statement the scanner cannot read is reported, so nothing numeric is skipped silently.
   Statements that are false on purpose must be listed in INTENDED_FALSE.
3. Division lines: every printed line A = q(B) + r has 0 <= r < B, and the line that should follow it is printed too.
4. Hand-written assertions for claims the scanner cannot read (lists, counts, tables, the large example, bounds).
Usage: python3 verify.py     (exit code 1 on any failure)"""
import math, os, re, sys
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

def rd(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()

# ───────── number helpers (written independently of the page's JavaScript) ─────────
def euclid(a, b):
    """All lines (A, B, q, r) of the Euclidean algorithm for a and b, b > 0."""
    L = []
    while True:
        q, r = divmod(a, b)
        L.append((a, b, q, r))
        if r == 0:
            return L
        a, b = b, r
def divisors(n):
    return [d for d in range(1, abs(n) + 1) if n % d == 0]
def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))
def trial_division(n):
    """Factor n as the sheet describes: test 2, then the odd numbers, while candidate^2 <= what is left.
    A candidate that divides is divided out and tested again. Returns (factor dict, number of tests)."""
    f, tests, d = {}, 0, 2
    while d * d <= n:
        tests += 1
        if n % d == 0:
            n //= d; f[d] = f.get(d, 0) + 1
        else:
            d = 3 if d == 2 else d + 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f, tests
def prod(fd):
    out = 1
    for p, e in fd.items():
        out *= p ** e
    return out
def lcm(a, b):
    return a * b // math.gcd(a, b)

# ───────── 1. structured data ─────────
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k = d['kind']
    if k == 'gcd':
        check(d['ans'] == math.gcd(d['a'], d['b']), lab)
    elif k == 'qr':
        check((d['q_ans'], d['r_ans']) == divmod(d['a'], d['n']) and 0 <= d['r_ans'] < d['n'], lab)
    elif k == 'coprime':
        check(d['ans'] == (math.gcd(d['a'], d['b']) == 1), lab)
    elif k == 'lcm':
        check(d['ans'] == lcm(d['a'], d['b']), lab)
    elif k == 'lines':
        check(d['ans'] == len(euclid(d['a'], d['b'])), lab)
    elif k in ('factgcd', 'factlcm'):
        a, b = prod(d['fa']), prod(d['fb'])
        check(all(is_prime(p) for p in list(d['fa']) + list(d['fb'])), lab + ' primes')
        check(d['ans'] == (math.gcd(a, b) if k == 'factgcd' else lcm(a, b)), lab)
    else:
        check(False, lab + ' unknown kind')
    check(d['type'] in ('num', 'qr', 'tf'), lab + ' type')
    if d['type'] == 'num':
        check(d['kind'] in C.DRILL_HINT, lab + ' has a hint')
    # the numbers printed in the question are the numbers the answer was computed from
    if k in ('gcd', 'coprime', 'lcm', 'lines'):
        nums = [int(x) for x in re.findall(r'-?\d+', d['q'])]
        check(d['a'] in nums and d['b'] in nums, lab + ' question shows its numbers')
check('qr' in C.DRILL_HINT, 'hint for division lines')
# Quiz options are shuffled on screen, so an explanation must not point at an option by its position.
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        check(not re.search(r'\b(first|second|third|fourth|last) (option|statement|set|choice|one|pair)\b|\bthe (third|fourth) ', q['exp'], flags=re.I),
              '%s q%d explanation refers to an option by position' % (qid, i + 1))
        lens = [len(re.sub(r'\\[a-z]+|[${}]', '', o)) for o in q['opts']]
        check(lens[0] <= max(lens[1:]) + 6, '%s q%d: the correct option is noticeably the longest %s' % (qid, i + 1, lens))
        check(len(set(q['opts'])) == 4, '%s q%d options are distinct' % (qid, i + 1))
        check(re.fullmatch(r'tab [1-5]', q['ref']) is not None, '%s q%d ref' % (qid, i + 1))
# Proof builder: line -> the lines that must already be on the page. Every proof here is a straight chain:
# each line uses a name, a case or a result introduced by the line before it.
import itertools
for pi, p in enumerate(C.PROOFS):
    n = len(p['steps'])
    deps = {i: [i - 1] for i in range(1, n)}
    for alt in p['alt']:
        check(sorted(alt) == list(range(n)) and alt != list(range(n)), p['title'] + ' alt order is a permutation')
    valid = [list(o) for o in itertools.permutations(range(n)) if all(o.index(dd) < o.index(i) for i, ds in deps.items() for dd in ds)]
    accepted = [list(range(n))] + [list(a) for a in p['alt']]
    check(sorted(valid) == sorted(accepted), p['title'] + ': accepted orders match the valid ones')
    check(p['ref'] in ('t1', 't2', 't3', 't4'), p['title'] + ' ref')
    check(4 <= n <= 7, p['title'] + ' length')
practice, tabs_a, tabs_b, body_top, fc = rd('practice.html'), rd('tabs_a.html'), rd('tabs_b.html'), rd('body_top.html'), rd('fc_data.txt')
check(len(C.CHECKLIST) == 12 and '0 of 12 mastered' in practice, 'checklist has 12 items (the tab text says 12)')
check(len(C.DRILL) == 20 and 'Twenty prompts' in practice and 'All 20' in practice, 'drill has 20 items (the tab text says 20)')
check(len(C.PROOFS) == 5 and 'Five proofs' in practice, 'five proofs (the tab text says five)')
check(len(re.findall(r'<h3>Example \d+:', tabs_b)) == 10 and 'ten worked examples' in tabs_b, 'ten worked examples')
check(len(C.QUIZ['qa']) == 10 and len(C.QUIZ['qb']) == 10, 'two quizzes of ten')
check(all(c[0] in ('t1', 't2', 't3', 't4', 't5') for c in C.CHECKLIST), 'checklist tabs')

# ───────── 2. scanner ─────────
FN = {'GCD': lambda x, y: math.gcd(x, y), 'LCM': lambda x, y: lcm(abs(x), abs(y)), 'MIN': min, 'MAX': max}
def protect(m):
    """\\gcd(252, 105) -> GCD[252|105] so that the comma inside is not read as a separator."""
    def one(mm):
        name = {'\\gcd': 'GCD', '\\operatorname{lcm}': 'LCM', '\\min': 'MIN', '\\max': 'MAX'}[mm.group(1)]
        return '%s[%s|%s]' % (name, mm.group(2).strip(), mm.group(3).strip())
    return re.sub(r'(\\gcd|\\operatorname\{lcm\}|\\min|\\max)\(([^(),|]+),\s*(?:\\ )?\s*([^(),|]+)\)', one, m)

def py(expr):
    """LaTeX numeric expression -> Python expression over Fractions, or None if it is not purely numeric."""
    e = expr.strip()
    e = e.replace('{,}', '').replace('\\,', '').replace('\\ ', ' ').replace('\\big', '').replace('\\cdot', '*').replace('\\times', '*')
    e = re.sub(r'\\d?frac\{([^{}]+)\}\{([^{}]+)\}', r'((\1)/(\2))', e)
    e = re.sub(r'\|(-?\d+)\|', lambda m: str(abs(int(m.group(1)))), e)
    def fn(m):
        try:
            return str(FN[m.group(1)](int(m.group(2)), int(m.group(3))))
        except ValueError:
            return m.group(0)
    e = re.sub(r'(GCD|LCM|MIN|MAX)\[(-?\d+)\|(-?\d+)\]', fn, e)
    def log2(m):
        n = int(m.group(1))
        return str(n.bit_length() - 1) if n & (n - 1) == 0 else m.group(0)
    e = re.sub(r'\\log_2\s*(\d+)', log2, e)
    e = re.sub(r'\^\{([^{}]+)\}', r'**(\1)', e)
    e = re.sub(r'\^(\d)', r'**\1', e)
    if not re.fullmatch(r'[0-9+\-*/() ]+', e) or not re.search(r'\d', e):
        return None
    e = re.sub(r'(\d|\))\s*\(', r'\1*(', e)          # 2(105) and (-4)(5) mean multiplication
    return re.sub(r'\d+', lambda m: 'F(%s)' % m.group(0), e)

def val(expr):
    e = py(expr)
    if e is None:
        return None
    try:
        return eval(e, {'__builtins__': {}, 'F': F})
    except Exception:
        return None

INTENDED_FALSE = set()      # no statement in this sheet is printed false on purpose outside the quiz distractors
# Purely numeric statements that are left to reading because they are not equalities the scanner can evaluate.
LEFT_TO_READING = {r'252 = \underbrace{2 \cdot 2 \cdot 3}_{12} \cdot \underbrace{3 \cdot 7}_{21}'}   # checked by the Part 1 worked-numbers check below
scanned, unparsed = 0, []

def scan(text, where):
    global scanned
    for seg in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S):
        m = (seg[0] or seg[1]).replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&').strip()
        m = re.sub(r'\\boxed\{(.*)\}', r'\1', m, flags=re.S)
        m = re.sub(r'\\begin\{aligned\}|\\end\{aligned\}', ' ', m).replace('\\\\', ' ; ').replace('&', ' ')
        m = re.sub(r'\\(?:quad|qquad)\b|\\text\{[^}]*\}', ' ; ', m)
        m = protect(m)
        for part in re.split(r';|,(?!\})', m):
            stmt = re.sub(r'^\s*\\gcd\s*=', '', part).strip().rstrip('.')
            if not stmt or not re.search(r'\d', stmt):
                continue
            ok = None
            if '\\bmod' in stmt:
                mm = re.fullmatch(r'\(?(.+?)\)?\s*\\bmod\s*(\d+)\s*=\s*(-?\d+)', stmt)
                a = val(mm.group(1)) if mm else None
                if a is not None:
                    ok = (a % int(mm.group(2)) == int(mm.group(3)))
            elif re.search(r'\\n?mid', stmt):
                mm = re.fullmatch(r'(\d+)\s*\\(n?)mid\s*(.+)', stmt)
                b = val(mm.group(3)) if mm else None
                if b is not None:
                    ok = (b % int(mm.group(1)) == 0) != (mm.group(2) == 'n')
            elif '=' in stmt and not re.search(r'[<>]|\\l[et]|\\g[et]|\\ne\b|\\approx', stmt):
                sides = [val(s) for s in stmt.split('=')]
                if all(s is not None for s in sides):
                    ok = all(s == sides[0] for s in sides)
            else:
                continue
            if ok is None:
                bare = re.sub(r'\\[a-zA-Z]+|GCD|LCM|MIN|MAX', '', stmt)
                if not re.search(r'[A-Za-z]', bare) and stmt not in LEFT_TO_READING:
                    unparsed.append('%s: numeric statement not evaluated  $%s$' % (where, stmt))
                continue
            scanned += 1
            check(ok or stmt in INTENDED_FALSE, '%s: false statement  $%s$' % (where, stmt))

for name in ('body_top.html', 'tabs_a.html', 'tabs_b.html', 'practice.html', 'fc_data.txt'):
    scan(re.sub(r'<svg.*?</svg>', ' ', rd(name), flags=re.S), name)
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        scan(q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'], '%s q%d' % (qid, i + 1))   # distractors are skipped on purpose
for i, d in enumerate(C.DRILL):
    if d['type'] != 'tf':
        scan(d['q'], 'drill %d question' % (i + 1))
    scan(d['sol'], 'drill %d solution' % (i + 1))
for p in C.PROOFS:
    for s in p['steps']:
        scan(s[0] + ' ' + s[1], p['title'])
for k, h in C.DRILL_HINT.items():
    scan(h, 'hint ' + k)
for u in unparsed:
    check(False, u)
check(scanned >= 150, 'the scanner evaluated %d statements (expected at least 150)' % scanned)

# ───────── 3. division lines ─────────
# Every printed line A = q(B) + r must be a division line (0 <= r < B), and when r > 0 the line that follows it
# in the algorithm must be printed as well, unless the line is shown on its own on purpose.
NOT_A_DIVISION_LINE = {(105, 1, 42, 63)}             # tab 3 and one flashcard: shown as a remainder that is too large
SHOWN_ALONE = {(500, 3, 135, 95),                     # drill: write the first line only
               (77, 0, 200, 77),                      # drill: the first line when the smaller number comes first
               (252, 2, 96, 60)}                      # quiz B: "what is the next line", the run is not continued
sources = [body_top, tabs_a, tabs_b, practice, fc]
for qid, qs in C.QUIZ.items():
    sources += [q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'] for q in qs]
sources += [d['q'] + ' ' + d['sol'] for d in C.DRILL]
LINE = re.compile(r'(?<![\d(])(\d+) (?:&amp;)?= (\d+)\((\d+)\) \+ (\d+)')
lines = set()
for s in sources:
    for mm in LINE.finditer(s):
        lines.add(tuple(int(x) for x in mm.groups()))
check(len(lines) >= 80, 'found %d printed division lines (expected at least 80)' % len(lines))
for (A, q, B, r) in sorted(lines):
    lab = 'line %d = %d(%d) + %d' % (A, q, B, r)
    check(A == q * B + r, lab + ' arithmetic')
    if (A, q, B, r) in NOT_A_DIVISION_LINE:
        check(not (0 <= r < B), lab + ' is listed as a non-example but is a valid division line')
        continue
    check(0 <= r < B, lab + ': remainder is not smaller than the divisor')
    if r > 0 and (A, q, B, r) not in SHOWN_ALONE:
        q2, r2 = divmod(B, r)
        check((B, q2, r, r2) in lines, lab + ': the next line %d = %d(%d) + %d is not printed' % (B, q2, r, r2))

# ───────── 4. hand-written assertions ─────────
A = check
g = math.gcd
# every Euclid run the sheet quotes: (a, b, number of lines, gcd)
RUNS = [(252, 105, 3, 21), (8633, 7387, 4, 89), (414, 162, 4, 18), (1001, 357, 4, 7), (391, 943, 5, 23), (91, 60, 5, 1),
        (3003, 1989, 4, 39), (180, 96, 3, 12), (924, 630, 3, 42), (89, 55, 9, 1), (221, 91, 3, 13), (55, 34, 8, 1),
        (99, 98, 2, 1), (60, 34, 4, 2), (55, 5, 1, 5), (34, 21, 7, 1), (120, 45, 3, 15), (48, 18, 3, 6), (84, 60, 3, 12),
        (119, 68, 3, 17), (54, 36, 2, 18), (64, 35, 5, 1), (1239, 735, 5, 21), (323, 238, 4, 17), (70, 42, 3, 14), (462, 210, 2, 42)]
for a, b, n, d in RUNS:
    L = euclid(a, b)
    A(len(L) == n and L[-1][1] == d == g(a, b), 'Euclid run %d, %d: %d lines, gcd %d' % (a, b, len(L), L[-1][1]))
# cheat sheet, symbol key, tab 1
A(divisors(12) == [1, 2, 3, 4, 6, 12] and [d for d in divisors(12) if 18 % d == 0] == [1, 2, 3, 6], 'divisors of 12, common divisors of 12 and 18')
A(divisors(252) == [1, 2, 3, 4, 6, 7, 9, 12, 14, 18, 21, 28, 36, 42, 63, 84, 126, 252] and len(divisors(252)) == 18, 'divisors of 252')
A(divisors(105) == [1, 3, 5, 7, 15, 21, 35, 105] and len(divisors(105)) == 8, 'divisors of 105')
def printed_list(label):
    m_ = re.search(re.escape(label) + r'.*?</p>', tabs_a, flags=re.S)
    return [int(x) for x in re.findall(r'\d+', m_.group(0).split(':', 1)[1])] if m_ else None
A(printed_list('<strong>Divisors of 252</strong>') == divisors(252), 'tab 1 prints the divisors of 252')
A(printed_list('<strong>Divisors of 105</strong>') == divisors(105), 'tab 1 prints the divisors of 105')
A(printed_list('<strong>On both lists:</strong>') == divisors(21), 'tab 1 prints the common divisors')
A('remainder sequence is $252, 105, 42, 21, 0$' in tabs_b and [252, 105] + [l[3] for l in euclid(252, 105)] == [252, 105, 42, 21, 0], 'tab 3 remainder sequence')
A([d for d in divisors(252) if 105 % d == 0] == [1, 3, 7, 21] == divisors(21), 'common divisors of 252 and 105')
A([d for d in divisors(105) if 42 % d == 0] == [1, 3, 7, 21], 'common divisors of 105 and 42')
A(divisors(8) == [1, 2, 4, 8] and divisors(15) == [1, 3, 5, 15], 'divisors of 8 and 15')
A(divisors(30) == [1, 2, 3, 5, 6, 10, 15, 30] and divisors(42) == [1, 2, 3, 6, 7, 14, 21, 42] and divisors(6) == [1, 2, 3, 6], 'example 1 lists')
A(g(9, 28) == 1 and g(9, 15) == 3 and g(1, 999) == 1 and g(4, 6) == 2 and lcm(4, 6) == 12, 'coprime examples, gcd and lcm of 4 and 6')
A(12 == 2 * 5 + 2 and 12 % 5 == 2, '5 does not divide 12')
A(not is_prime(8) and not is_prime(15) and not is_prime(91) and not is_prime(60) and not is_prime(100) and not is_prime(81), 'composite examples')
# Theorem 1, 2, 3, 5 and the product rule, by brute force
bad1 = []
for a in range(-40, 41):
    for b in range(-40, 41):
        if a == 0 and b == 0:
            continue
        cd = [d for d in range(1, 41) if a % d == 0 and b % d == 0]
        if not (max(cd) == g(a, b) == g(b, a) == g(abs(a), abs(b))):
            bad1.append(('Theorem 1', a, b))
        if cd != divisors(g(a, b)):
            bad1.append(('Theorem 5', a, b))
        if b > 0:
            r = a % b
            if cd != [d for d in range(1, 41) if b % d == 0 and r % d == 0]:
                bad1.append(('Theorem 3', a, b))
A(not bad1, 'Theorems 1, 3 and 5 by brute force for -40..40: %s' % bad1[:3])
A(all(g(a, 0) == abs(a) for a in range(-50, 51) if a), 'gcd(a, 0) = |a|')
A(all(g(a, b) == b for b in range(1, 40) for a in range(-200, 200) if a % b == 0), 'gcd(a, b) = b when b divides a')
A(all([d for d in range(1, 60) if a % d == 0 and b % d == 0] == [d for d in range(1, 60) if b % d == 0 and (a - q * b) % d == 0]
      for a in range(1, 40) for b in range(1, 40) for q in (-2, 0, 1, 3, 7)), 'Euclid step for any equation a = qb + r')
bad2 = []
for a in range(1, 150):
    for b in range(1, 150):
        fa, fb = trial_division(a)[0] if a > 1 else {}, trial_division(b)[0] if b > 1 else {}
        ps = set(fa) | set(fb)
        if prod({p: min(fa.get(p, 0), fb.get(p, 0)) for p in ps}) != g(a, b) or prod({p: max(fa.get(p, 0), fb.get(p, 0)) for p in ps}) != lcm(a, b) or g(a, b) * lcm(a, b) != a * b:
            bad2.append((a, b))
A(not bad2, 'Theorem 2 and the product rule by brute force up to 150: %s' % bad2[:3])
# tab 2: factorizations and trial-division counts
A(trial_division(252) == ({2: 2, 3: 2, 7: 1}, 5) and trial_division(105) == ({3: 1, 5: 1, 7: 1}, 4), 'trial division of 252 and 105')
A(trial_division(8633) == ({89: 1, 97: 1}, 45) and trial_division(7387) == ({83: 1, 89: 1}, 42), 'trial division of 8633 and 7387')
A(all(is_prime(p) for p in (83, 89, 97)) and 89 ** 2 == 7921 > 97 and 8633 == 89 * 97 and 7387 == 83 * 89, '8633 and 7387')
A(all(8633 % d for d in (3, 5, 7, 9, 11, 13)) and 8633 % 2 == 1, '8633 has none of the small factors listed')
A(lcm(252, 105) == 1260 and g(252, 105) == 21 and 21 * 1260 == 26460 == 252 * 105, 'gcd and lcm of 252 and 105')
A(trial_division(360)[0] == {2: 3, 3: 2, 5: 1} and trial_division(84)[0] == {2: 2, 3: 1, 7: 1} and g(360, 84) == 12 and g(30, 7) == 1, 'writing-it-up 360 and 84')
A(trial_division(36)[0] == {2: 2, 3: 2} and trial_division(24)[0] == {2: 3, 3: 1} and g(36, 24) == 12, '36 and 24')
A(trial_division(180)[0] == {2: 2, 3: 2, 5: 1} and trial_division(168)[0] == {2: 3, 3: 1, 7: 1} and g(180, 168) == 12 and lcm(180, 168) == 2520, 'example 2')
A(all(any(n % x == 0 and x * x <= n for x in range(2, n)) for n in range(4, 3000) if not is_prime(n)), 'a composite n has a divisor x with x^2 <= n')
# tab 3 and tab 5
A([l[3] for l in euclid(252, 105)] == [42, 21, 0], 'remainder sequence of 252 and 105')
A(euclid(105, 252)[0] == (105, 252, 0, 105), 'smaller number first swaps the pair')
A(414 == 18 * 23 and 162 == 18 * 9 and 1001 == 7 * 143 and 357 == 7 * 51 and 391 == 23 * 17 and 943 == 23 * 41, 'checks after examples')
A(91 == 7 * 13 and 60 == 2 ** 2 * 3 * 5 and 1989 == 39 * 51 and 3003 == 39 * 77 and g(51, 77) == 1 and F(1989, 3003) == F(51, 77), 'examples 5 and 6')
A(lcm(96, 180) == 1440 == 8 * 180 and 96 // 12 == 8 and 1440 == 24 * 60, 'example 7')
A(924 == 22 * 42 and 630 == 15 * 42 and 22 * 15 == 330, 'example 8')
A(all(g(n, n + 1) == 1 and g(2 * n + 1, n) == 1 for n in range(1, 3000)), 'example 9')
fib = [1, 1]
while len(fib) < 11:
    fib.append(fib[-1] + fib[-2])
A(fib == [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89], 'Fibonacci list')
A(all(l[2] == 1 for l in euclid(89, 55)[:-1]) and [l[3] for l in euclid(89, 55)] == [34, 21, 13, 8, 5, 3, 2, 1, 0] and 5 * len('55') == 10, 'example 10')
# tab 4: the comparison table, the large example, the growth table, the bounds
A(trial_division(252)[1] + trial_division(105)[1] == 9 and trial_division(8633)[1] + trial_division(7387)[1] == 87, 'trial-division totals 9 and 87')
P1, P2, P3 = 1000000007, 1000000009, 998244353
big_a, big_b = P1 * P2, P3 * P1
A(big_a == 1000000016000000063 and big_b == 998244359987710471 and len(str(big_a)) == 19 and len(str(big_b)) == 18, 'the large pair')
def is_prime_big(n):      # deterministic Miller-Rabin for n < 3.3e24
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2; s += 1
    for a_ in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a_, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True
A(is_prime_big(P1) and is_prime_big(P2) and is_prime_big(P3), 'the three large factors are prime')
BL = euclid(big_a, big_b)
A(len(BL) == 16 and BL[-1][1] == P1 == g(big_a, big_b) and BL[0][2] == 1 and BL[0][3] == 1755656012289592, 'the large pair: 16 lines, first remainder, gcd')
rem_items = re.findall(r'<li>([\d,]+)', re.search(r'<ol class="rem-list" start="2">(.*?)</ol>', tabs_b, flags=re.S).group(1))
A([int(x.replace(',', '')) for x in rem_items] == [l[3] for l in BL] and len(rem_items) == 16, 'the printed remainder list matches the algorithm')
for shown in ('1{,}000{,}000{,}016{,}000{,}000{,}063', '998{,}244{,}359{,}987{,}710{,}471', '1{,}755{,}656{,}012{,}289{,}592', '1{,}000{,}000{,}007 \\cdot 1{,}000{,}000{,}009', '998{,}244{,}353 \\cdot 1{,}000{,}000{,}007'):
    A(shown in tabs_b, 'tab 4 prints ' + shown)
tests_big = (1 + (P1 - 3) // 2 + 1) + (1 + (P3 - 3) // 2 + 1)      # 2, then the odd numbers up to the smallest prime factor
A(0.9e9 < tests_big < 1.1e9, 'about a billion trial divisions for the large pair (%d)' % tests_big)
A(1850 < 1e9 / (60 * 24 * 365.25) < 1950, 'a billion minutes is about 1,900 years')
YEAR = 365.25 * 24 * 3600
rows = re.findall(r'<tr><td>\$(\d+)\$</td><td>\$(\d+)\$</td><td>\$10\^\{(\d+)\}\$</td><td>(.*?)</td></tr>', tabs_b)
A([int(r[0]) for r in rows] == [4, 10, 20, 30, 40, 60, 617], 'growth table rows')
for dgt, lam, ex, _t in rows:
    A(int(lam) == 5 * int(dgt) and int(ex) == int(dgt) // 2, 'growth table row for %s digits' % dgt)
A(10 ** 5 / 1e9 == 1e-4 and 10 ** 10 / 1e9 == 10, 'growth table times: 10 digits and 20 digits')
A(11.5 < 10 ** 15 / 1e9 / 86400 < 12 and 3100 < 10 ** 20 / 1e9 / YEAR < 3250, 'growth table times: 30 digits and 40 digits')
A(3.0e13 < 10 ** 30 / 1e9 / YEAR < 3.3e13 and 10 ** 30 / 1e9 / YEAR / 1.4e10 > 2000, 'growth table time: 60 digits')
A(len(str(2 ** 2048)) == 617 and len(str(2 ** 2047)) == 617 and len(str(2 ** 829 - 1)) == 250 and len(str(2 ** 828)) == 250 and len(str(2 ** 896 - 1)) == 270 and len(str(2 ** 895)) == 270 and len(str(2 ** 862 - 1)) == 260 and len(str(2 ** 861)) == 260, '2048-bit numbers have 617 digits; 829-bit numbers have 250; 862-bit have 260; 896-bit have 270')
A(10 ** 10 // 10 ** 5 == 100000 and 5 * 20 == 100 and 5 * 10 == 50 and 5 * 40 == 200 and 5 * 617 == 3085, 'common mistakes and quiz figures')
A(8633 // 89 == 97 and 7387 // 89 == 83 and g(8633, 7387) == 89, 'shared prime example')
A(6.7 < math.log2(105) < 6.75 and math.floor(2 * math.log2(105) + 2) == 15 and math.log2(10 ** 20) < 66.5 and math.floor(2 * math.log2(10 ** 20) + 2) == 134, 'log bounds quoted in tab 4')
bad = 0
for a in range(1, 700):
    for b in range(1, a + 1):
        L = euclid(a, b)
        rs = [a, b] + [l[3] for l in L]
        if not (len(L) <= b and len(L) < 2 * math.log2(b) + 2 and len(L) <= 5 * len(str(b))):
            bad += 1
        if any(2 * rs[k + 2] >= rs[k] for k in range(len(rs) - 2) if rs[k + 1] > 0):
            bad += 1
A(bad == 0, 'Theorem 4 (at most b lines), Theorem 6 (halving and the log bound) and the bound of 5 lines per digit, for all pairs up to 700')
import random
rng = random.Random(2)
A(all(len(euclid(a, b)) <= 5 * len(str(b)) and len(euclid(a, b)) < 2 * math.log2(b) + 2
      for a, b in ((max(x, y), min(x, y)) for x, y in ((rng.randrange(1, 10 ** 18), rng.randrange(1, 10 ** 18)) for _ in range(20000)))), 'line bounds on random 18-digit pairs')
# ───────── prose ties: a number written in a sentence is rebuilt from the computation and must appear as printed ─────────
def th(n):
    return '%d%s' % (n, 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th'))
def tex_commas(n):
    return format(n, ',').replace(',', '{,}')
t8633, t7387 = trial_division(8633)[1], trial_division(7387)[1]
TIES = [
    (tabs_a, '(%d of them)' % len(divisors(252))), (tabs_a, '(%d of them)' % len(divisors(105))),
    (tabs_a, 'the first candidate that divides it is $89$, on the %s trial division' % th(t8633)),
    (tabs_a, 'The first candidate that divides it is $83$, on the %s trial division' % th(t7387)),
    (tabs_a, 'That took $%d + %d = %d$ trial divisions' % (t8633, t7387, t8633 + t7387)),
    (tabs_a, 'finds the same GCD in four lines'), (tabs_b, 'Euclid\'s four lines above give $\\gcd(8633, 7387) = 89$'),
    (tabs_b, '$%d + %d = %d$ trial divisions, then match exponents</td><td>$%d$ division lines</td><td>$%d$' % (trial_division(252)[1], trial_division(105)[1], 9, len(euclid(252, 105)), g(252, 105))),
    (tabs_b, '$%d + %d = %d$ trial divisions, then match exponents</td><td>$%d$ division lines</td><td>$%d$' % (t8633, t7387, 87, len(euclid(8633, 7387)), g(8633, 7387))),
    (tabs_b, 'from $9$ trial divisions to $87$. Euclid\'s work went from $%d$ lines to $%d$' % (len(euclid(252, 105)), len(euclid(8633, 7387)))),
    (tabs_b, '$a = %s$ (%d digits) and $b = %s$ (%d digits)' % (tex_commas(big_a), len(str(big_a)), tex_commas(big_b), len(str(big_b)))),
    (tabs_b, 'The algorithm takes $%d$ division lines' % len(BL)),
    (tabs_b, 'The first line is $a = %d \\cdot b + %s$, and the last nonzero remainder is $%s$' % (BL[0][2], tex_commas(BL[0][3]), tex_commas(BL[-1][1]))),
    (tabs_b, '$$\\gcd(a, b) = %s$$ Sixteen long divisions' % tex_commas(g(big_a, big_b))),
    (tabs_b, 'that is about %s years' % format(round(1e9 / (60 * 24 * 365.25), -2), ',.0f')),
    (tabs_b, 'Sixteen lines produce the sixteen remainders $r_2$ to $r_{%d}$' % (len(BL) + 1)),
    (tabs_b, '<td>far less than a second</td>'), (tabs_b, '<td>a ten-thousandth of a second</td>'), (tabs_b, '<td>%d seconds</td>' % (10 ** 10 // 10 ** 9)),
    (tabs_b, '<td>about %d days</td>' % round(10 ** 15 / 1e9 / 86400)),
    (tabs_b, '<td>about %s years</td>' % format(round(10 ** 20 / 1e9 / YEAR, -2), ',.0f')),
    (tabs_b, 'about $%d \\times 10^{13}$ years, over 2,000 times the age of the universe' % round(10 ** 30 / 1e9 / YEAR / 1e13)),
    (tabs_b, 'about $1.4 \\times 10^{10}$ years'), (tabs_b, 'A 617-digit number is the size of a 2048-bit RSA modulus'),
    (tabs_b, 'RSA-250, a 250-digit RSA challenge number, was factored in February 2020'),
    (tabs_b, 'two 617-digit numbers takes at most $%d$ division lines' % (5 * 617)),
    (tabs_b, 'adds at most $10$ lines'), (tabs_b, 'by about $10$'),
    (tabs_b, 'so the bound is $%d$ lines. The actual count for $252$ and $105$ is $%d$' % (math.floor(2 * math.log2(105) + 2), len(euclid(252, 105)))),
    (tabs_b, 'is below $66.5$, so the bound is $%d$ lines' % math.floor(2 * math.log2(10 ** 20) + 2)),
    (tabs_b, 'at $40$ digits, at most $%d$ lines against about $10^{%d}$ candidates' % (5 * 40, 40 // 2)),
    (tabs_b, 'about $10^{10} / 10^{5} = 100{,}000$ times the work'),
    (tabs_b, 'after $%d$ lines. Lam&eacute;\'s bound for a two-digit $b$ is $5 \\cdot 2 = 10$ lines' % len(euclid(89, 55))),
    (tabs_b, 'after $%d$ seconds, which is $%d$ minutes' % (lcm(96, 180), lcm(96, 180) // 60)),
    (tabs_b, 'side $%d$ cm, and the floor takes $22 \\cdot 15 = %d$ tiles' % (g(924, 630), 924 * 630 // g(924, 630) ** 2)),
    (tabs_b, 'So the GCD is $%d$.</li>' % g(1989, 3003)), (tabs_b, 'So the tile side is $%d$ cm' % g(924, 630)),
    (tabs_b, 'Gabriel Lam&eacute; proved this in 1844'),
    (body_top, 'At 40 digits the gap is a moment against thousands of years'),
    (fc, 'The pair $89$ and $55$ takes $%d$ lines, and Lam&eacute;\'s bound is $%d$' % (len(euclid(89, 55)), 5 * 2)),
    (fc, 'For $b = 105$ that allows at most $%d$. The actual count for $252$ and $105$ is $%d$' % (math.floor(2 * math.log2(105) + 2), len(euclid(252, 105)))),
    (fc, 'Factoring: $%d + %d = %d$ trial divisions. Euclid: $%d$ division lines.</strong> Both give a GCD of $%d$' % (t8633, t7387, t8633 + t7387, len(euclid(8633, 7387)), g(8633, 7387))),
    (fc, 'breaks both toy keys in four lines'),
    (fc, 'The floor takes $22 \\cdot 15 = %d$ tiles' % (22 * 15)),
]
for src, s in TIES:
    A(s in src, 'expected text not found: ' + s)
qtxt = ' '.join(q['q'] + ' ' + ' '.join(q['opts']) + ' ' + q['exp'] for qs in C.QUIZ.values() for q in qs)
for s in ('$55$ and $34$ take $%d$ lines' % len(euclid(55, 34)), '$99$ and $98$ take $%d$ lines' % len(euclid(99, 98)), '$60$ and $34$ take $%d$ lines' % len(euclid(60, 34)),
          '$55$ and $5$ take $%d$ line,' % len(euclid(55, 5)), 'the bound doubles, from $50$ lines to $100$', 'So the GCD is $%d$' % g(qa_ := 504, 540),
          'give the LCM, $%d$' % lcm(504, 540), 'The answer is $%d$. A GCD is never negative' % g(-42, 70), 'so the GCD is $%d$. Then $210' % g(210, 462)):
    A(s in qtxt, 'expected quiz text not found: ' + s)
dtxt = ' '.join(d['q'] + ' ' + d['sol'] for d in C.DRILL)
for s in ('That is $%d$ lines. These are consecutive Fibonacci numbers' % len(euclid(34, 21)), 'That is $%d$ lines, and the GCD is $%d$' % (len(euclid(120, 45)), g(120, 45)),
          'The longest piece is $%d$ m' % g(84, 60), '$45 \\cdot 60 / 15 = %d$ minutes, which is $%d$ hours' % (lcm(45, 60), lcm(45, 60) // 60), 'so the GCD is $%d$.' % g(323, 238)):
    A(s in dtxt, 'expected drill text not found: ' + s)
# ───────── lists: every comma list of numbers is rebuilt from a computation, and no list is left untied ─────────
def plain(L):
    return '$' + ', '.join(map(str, L)) + '$'
def andl(L):
    return '$' + ', '.join(map(str, L[:-1])) + '$ and $%d$' % L[-1]
def common(a, b):
    return [d for d in divisors(a) if b % d == 0]
def first_primes(k):
    out, n = [], 2
    while len(out) < k:
        if is_prime(n):
            out.append(n)
        n += 1
    return out
def odds(k, start=3):
    return list(range(start, start + 2 * k, 2))
def fib(k):
    out = [1, 1]
    while len(out) < k:
        out.append(out[-1] + out[-2])
    return out
remseq = [252, 105] + [l[3] for l in euclid(252, 105)]
d252 = divisors(252)
cdata = rd('content_data.py')
A(common(252, 105) == divisors(g(252, 105)) and common(30, 42) == divisors(g(30, 42)) and common(105, 42) == common(252, 105), 'common divisors are the divisors of the GCD (examples)')
A(all(8633 % d for d in odds(6)), '8633 is not divisible by the first odd candidates')
LIST_TIES = [
    (tabs_a, 'The factor lists of $36$ are $' + ', '.join(str(x) for x in (2, 36 // 2)) + '$ and $' + ', '.join(str(x) for x in (6, 36 // 6)) + '$'),
    (tabs_a, 'The unsplittable numbers $' + ', '.join(str(x) for x in range(2, 20, 2) if not any(x == a * b for a in range(2, x, 2) for b in range(2, x, 2))) + ', \\ldots$ play the part of the primes'),
    (tabs_a, 'Keep only the even numbers $' + ', '.join(str(x) for x in range(2, 9, 2)) + ', \\ldots$ and multiply them as usual'),
    (body_top, 'For $12$ and $18$ the common divisors are ' + andl(common(12, 18)) + '.'),
    (body_top, 'For $252$ and $105$ they are ' + andl(common(252, 105)) + '.'),
    (tabs_a, 'The divisors of $12$ are ' + andl(divisors(12)) + '.'),
    (tabs_a, 'For $12$ and $18$ the common divisors are ' + andl(common(12, 18)) + ', so $\\gcd(12, 18) = %d$' % g(12, 18)),
    (tabs_a, '<strong>Divisors of 252</strong> (%d of them): $%s,$ %s.' % (len(d252), ', '.join(map(str, d252[:9])), plain(d252[9:]))),
    (tabs_a, '<strong>Divisors of 105</strong> (%d of them): %s.' % (len(divisors(105)), plain(divisors(105)))),
    (tabs_a, '<strong>On both lists:</strong> ' + plain(common(252, 105)) + '.'),
    (tabs_a, 'Look at the common divisors: ' + plain(common(252, 105)) + '. They are exactly the divisors of $%d$' % g(252, 105)),
    (tabs_a, 'The divisors of $8$: ' + plain(divisors(8)) + '.'),
    (tabs_a, 'The divisors of $15$: ' + plain(divisors(15)) + '.'),
    (tabs_a, 'itself: $' + ', '.join(map(str, first_primes(6))) + ', \\ldots$'),
    (tabs_a, 'Test the candidates $' + ', '.join(map(str, [2] + odds(5))) + ', \\ldots$ in order: first $2$, then the odd numbers'),
    (tabs_a, 'It is not divisible by $' + ', '.join(map(str, odds(6))) + ', \\ldots$'),
    (tabs_b, 'The common divisors of $252$ and $105$ are ' + plain(common(252, 105)) + '.'),
    (tabs_b, 'The common divisors of $105$ and $42$ are also ' + plain(common(105, 42)) + '.'),
    (tabs_b, 'the remainder sequence is ' + plain(remseq) + '.'),
    (tabs_b, 'the common divisors of $252$ and $105$ are ' + plain(common(252, 105)) + ', the divisors of $%d$' % g(252, 105)),
    (tabs_b, 'Divisors of $30$: ' + plain(divisors(30)) + '.'),
    (tabs_b, 'Divisors of $42$: ' + plain(divisors(42)) + '.'),
    (tabs_b, 'On both lists: ' + plain(common(30, 42)) + '.'),
    (tabs_b, 'The common divisors ' + plain(common(30, 42)) + ' are the divisors of $%d$' % g(30, 42)),
    (tabs_b, 'The Fibonacci numbers are $' + ', '.join(map(str, fib(11))) + ', \\ldots$'),
    (fc, 'For $12$ and $18$ the common divisors are ' + andl(common(12, 18)) + '.'),
    (fc, 'The common divisors of $252$ and $105$ ||| <strong>' + andl(common(252, 105)) + '.</strong> So $\\gcd(252, 105) = %d$' % g(252, 105)),
    (fc, 'The first few are ' + plain(first_primes(6)) + '.'),
    (fc, 'then the odd numbers ' + plain(odds(3)) + ' and so on'),
    (fc, 'For $252$ and $105$ it is ' + plain(remseq) + '.'),
    (cdata, 'For $252$ and $105$ they are ' + andl(common(252, 105)) + ', the divisors of $%d$' % g(252, 105)),
]
LIST_RE = re.compile(r'\$-?\d+(?:, ?-?\d+)+(?:,|, ?\\ldots)?\$')
names = {id(body_top): 'body_top.html', id(tabs_a): 'tabs_a.html', id(tabs_b): 'tabs_b.html', id(fc): 'fc_data.txt', id(cdata): 'content_data.py', id(practice): 'practice.html'}
spans = {}
for src, s in LIST_TIES:
    A(s in src, 'expected list not found in %s: %s' % (names[id(src)], s))
    i = src.find(s)
    while i >= 0:
        spans.setdefault(id(src), []).append((i, i + len(s)))
        i = src.find(s, i + 1)
for src in (body_top, tabs_a, tabs_b, practice, fc, cdata):
    for m in LIST_RE.finditer(src):
        A(any(a <= m.start() and m.end() <= b for a, b in spans.get(id(src), [])),
          'a list of numbers in %s is not tied to a computation: %s' % (names[id(src)], m.group(0)))

# ───────── cheat-sheet figures: every label that contains a digit, in order, rebuilt from the numbers ─────────
import html as _html
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')
SUB = str.maketrans('0123456789', '₀₁₂₃₄₅₆₇₈₉')
def dots(n, powers=True):
    f = trial_division(n)[0]
    if powers:
        return '·'.join(str(p) + (str(e).translate(SUP) if e > 1 else '') for p, e in sorted(f.items()))
    return '·'.join('·'.join([str(p)] * e) for p, e in sorted(f.items()))
def S(*xs):
    return [str(x) for x in xs]
E = euclid(252, 105)
fa_, fb_ = trial_division(252)[0], trial_division(105)[0]
PR = sorted(set(fa_) | set(fb_))
shared = g(252, 105)
exp_fig = (
    ['divisors of 12'] + S(*divisors(12)) + ['divisors of 18'] + S(*divisors(18))
    + ['common divisors: ' + ', '.join(S(*common(12, 18))), 'the greatest one is %d' % g(12, 18)]
    + ['gcd(12, 18) = %d' % g(12, 18), '12'] + S(g(12, 18)) * (12 // g(12, 18)) + ['18'] + S(g(12, 18)) * (18 // g(12, 18)) + ['%d is the longest piece that' % g(12, 18)]
    + ['gcd(8, 15) = %d' % g(8, 15), 'divisors of 8'] + S(*divisors(8)) + ['divisors of 15'] + S(*divisors(15)) + ['only 1 is shared, so 8 and 15 are coprime']
    + ['gcd(−48, 18) = gcd(48, 18) = %d' % g(-48, 18), 'gcd(9, 0) = %d' % g(9, 0), 'gcd(0, 0) is not defined']
    + ['252 = ' + dots(252), '105 = ' + dots(105)] + S(*PR) + ['in 252'] + S(*[fa_.get(p, 0) for p in PR]) + ['in 105'] + S(*[fb_.get(p, 0) for p in PR])
    + S(*[min(fa_.get(p, 0), fb_.get(p, 0)) for p in PR]) + ['gcd = ' + dots(shared) + ' = %d' % shared]
    + ['252 = %d·105 + %d' % (E[0][2], E[0][3])] + S(105) * E[0][2] + S(E[0][3]) + ['gcd(252, 105) = gcd(105, %d)' % E[0][3]]
    + [x for (a_, b_, q_, r_) in E for x in S(a_, q_, b_, r_)] + ['gcd(252, 105) = %d' % E[-1][1]]
    + ['a 252 by 105 rectangle'] + [x for (a_, b_, q_, r_) in E for x in S(b_) * q_] + ['last square: side %d = gcd' % E[-1][1]]
    + ['r%s = %d' % (str(k + 1).translate(SUB), remseq[k + 1]) for k in range(len(remseq) - 2)] + ['r%s = 0, stop' % str(len(remseq) - 1).translate(SUB), 'so the list has to reach 0']
    + ['gcd(252, 105)'] + ['= gcd(%d, %d)' % (b_, r_) for (a_, b_, q_, r_) in E] + ['= %d' % E[-1][1]]
    + ['two 20-digit numbers', '%d lines' % (5 * 20), '10' + str(20 // 2).translate(SUP) + ' tests', 'Euclid +%d lines at most,' % (5 * 2), 'trial division about %d times the work' % (10 ** (2 // 2))]
    + ['252', '105', dots(252 // shared, False), dots(shared, False), dots(105 // shared, False),
       'shared part: ' + dots(shared, False) + ' = %d (gcd)' % shared,
       'everything: ' + '·'.join([dots(252 // shared, False), dots(shared, False), dots(105 // shared, False)]) + ' = %d (lcm)' % lcm(252, 105)]
)
got_fig = [_html.unescape(re.sub(r'<[^>]+>', '', t)).strip() for t in re.findall(r'<text[^>]*>(.*?)</text>', body_top, flags=re.S)]
got_fig = [t for t in got_fig if re.search(r'[0-9⁰¹²³⁴⁵⁶⁷⁸⁹₀₁₂₃₄₅₆₇₈₉]', t)]
A(len(got_fig) == len(exp_fig), 'cheat-sheet figures: %d labels with numbers printed, %d expected' % (len(got_fig), len(exp_fig)))
for k, (x, y) in enumerate(zip(got_fig, exp_fig)):
    A(x == y, 'cheat-sheet figure label %d reads "%s", expected "%s"' % (k + 1, x, y))
for f_, s_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b), ('practice.html', practice)):
    A('<text' not in s_, f_ + ' has figure text that this check does not read')

# ───────── quiz keys: the option marked correct (opts[0]) is rebuilt from the computation ─────────
QB = C.QUIZ['qb']
def nums(t):
    return [int(x) for x in re.findall(r'\$(-?\d+)\$', t)]
A(QB[0]['opts'][0].startswith('$%d$,' % g(221, 91)), 'Quiz B 1 key')
l2 = euclid(600, 252)[1]
A(QB[1]['opts'][0] == '$%d = %d(%d) + %d$' % (l2[0], l2[2], l2[1], l2[3]), 'Quiz B 2 key')
A(QB[2]['opts'][0] == '$2^2 \\cdot 3^2 = %d$' % g(prod({2: 3, 3: 2, 7: 1}), prod({2: 2, 3: 3, 5: 1})), 'Quiz B 3 key')
prs = [nums(o) for o in QB[3]['opts']]
A(all(len(p_) == 2 for p_ in prs) and g(*prs[0]) == 1 and all(g(*p_) > 1 for p_ in prs[1:]), 'Quiz B 4 key')
A(QB[4]['opts'][0].startswith('$%d$,' % g(-42, 70)), 'Quiz B 5 key')
A(QB[5]['opts'][0].startswith('$%d$,' % lcm(84, 120)), 'Quiz B 6 key')
A(QB[6]['opts'][0] == 'Trial division: about $10^%d$ times the work. Euclid: the bound doubles, from $%d$ lines to $%d$' % (20 // 2 - 10 // 2, 5 * 10, 5 * 20), 'Quiz B 7 key')
lowest = F(210, 462)
A(QB[7]['opts'][0] == '$\\dfrac{%d}{%d}$, dividing both parts by $%d$' % (lowest.numerator, lowest.denominator, g(210, 462)), 'Quiz B 8 key')
A(QB[8]['opts'][0].startswith('$d$ divides $2$, so') and QB[8]['opts'][0].endswith('is $1$ or $2$'), 'Quiz B 9 key')
prs = [nums(o) for o in QB[9]['opts']]
cnt = [len(euclid(*p_)) for p_ in prs]
A(all(len(p_) == 2 for p_ in prs) and cnt[0] > max(cnt[1:]), 'Quiz B 10 key')
A(C.QUIZ['qa'][9]['opts'][0].startswith('Euclid takes at most $5$ division lines per decimal digit'), 'Quiz A 10 key')

# ───────── prose claims: sentences that state a fact about specific numbers ─────────
NUM = r'\$(-?\d+)\$'
ZERO_LINE = re.compile(r'(?<![\d(])(\d+) (?:&amp;|&)?= (\d+)\((\d+)\) \+ 0(?!\d)')
PAIR = re.compile(r'\\(?:gcd|operatorname\{lcm\})\((-?\d+), (-?\d+)\)')
nclaims = 0
TIED_ELSEWHERE = {('qb q3', 'So the GCD is $36$')}     # checked by the Quiz B 3 key and the scanner
def claim(ok, label, text):
    global nclaims
    nclaims += 1
    A(ok, '%s: false or unsupported claim: %s' % (label, ' '.join(text.split())[:150]))
def support(text, pos, lookback):
    """The GCD that the text before pos has just worked out: the divisor of the last line with remainder 0,
    or failing that the GCD of the last pair written as gcd(A, B) or lcm(A, B)."""
    before = text[max(0, pos - lookback):pos]
    z = list(ZERO_LINE.finditer(before))
    pr = list(PAIR.finditer(before))
    if z:
        return int(z[-1].group(3))
    if pr:
        return g(int(pr[-1].group(1)), int(pr[-1].group(2)))
    asked = re.findall(r'Are ' + NUM + r' and ' + NUM + r' coprime\?', before)
    if asked:
        return g(int(asked[-1][0]), int(asked[-1][1]))
    return None
def claims(label, text, lookback=10 ** 6, coprime_statements=True):
    for m in re.finditer(NUM + r' divides (?:both )?' + NUM + r' and ' + NUM + r'(?:, and so does ' + NUM + r')?', text):
        d, x, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        claim(x % d == 0 and y % d == 0 and (m.group(4) is None or (x % int(m.group(4)) == 0 and y % int(m.group(4)) == 0)), label, m.group(0))
    for m in re.finditer(NUM + r' divides ' + NUM + r'(?! and \$\d)', text):
        claim(int(m.group(2)) % int(m.group(1)) == 0, label, m.group(0))
    for m in re.finditer(NUM + r',? does not divide ' + NUM, text):
        _a, _b = int(m.group(1)), int(m.group(2))
        if 'In this system, "$a$ divides $b$" means $b = a \\cdot k$ with $k$ even' in text[max(0, m.start() - 3000):m.start()]:
            # the even-numbers drop-down: a divides b there only when b = a * (even k)
            claim(_b % _a != 0 or (_b // _a) % 2 != 0, label, m.group(0))
        else:
            claim(_b % _a != 0, label, m.group(0))
    for m in re.finditer(r'Neither ' + NUM + r' nor ' + NUM + r' is a multiple of ' + NUM, text):
        claim(int(m.group(1)) % int(m.group(3)) and int(m.group(2)) % int(m.group(3)), label, m.group(0))
    for m in re.finditer(r'[Bb]oth are (?:multiples of|divisible by) ' + NUM, text):
        pair = re.findall(NUM + r' and ' + NUM, text[max(0, m.start() - 120):m.start()])
        vals = [int(v) for v in pair[-1]] if pair else [int(v) for v in re.findall(r'\$(\d+) = ', text[m.end():m.end() + 120])[:2]]
        claim(len(vals) == 2 and all(v % int(m.group(1)) == 0 for v in vals), label, m.group(0))
    if coprime_statements:
        for m in re.finditer(NUM + r' and ' + NUM + r' are (not )?coprime(, and neither is prime)?', text):
            x, y = int(m.group(1)), int(m.group(2))
            claim((g(x, y) == 1) == (m.group(3) is None) and (m.group(4) is None or not (is_prime(x) or is_prime(y))), label, m.group(0))
    for m in re.finditer(r'Are ' + NUM + r' and ' + NUM + r' coprime\? \|\|\| <strong>(Yes|No)', text):
        claim((g(int(m.group(1)), int(m.group(2))) == 1) == (m.group(3) == 'Yes'), label, m.group(0))
    for m in re.finditer(NUM + r' is (prime|odd|even|composite)\b', text):
        n, w = int(m.group(1)), m.group(2)
        claim({'prime': is_prime(n), 'odd': n % 2 == 1, 'even': n % 2 == 0, 'composite': n > 1 and not is_prime(n)}[w], label, m.group(0))
    for m in re.finditer(r'(?:last nonzero remainder(?: is|,)?|[Ss]o the GCD is|and the GCD is|The GCD is|with GCD|evidence that) ' + NUM, text):
        v, sup = int(m.group(1)), None
        if m.group(0).startswith('with GCD'):
            pair = re.findall(r'the pair is ' + NUM + r' and ' + NUM, text[:m.start()])
            sup = g(int(pair[-1][0]), int(pair[-1][1])) if pair else None
        else:
            sup = support(text, m.start(), lookback)
        if sup is None and (label, m.group(0)) in TIED_ELSEWHERE:
            continue
        claim(sup == v, label, m.group(0) + ' (the work before it gives %s)' % sup)
    for m in re.finditer(r'[Ii]n \$(\d+) = (\d+)\((\d+)\) \+ 0\$ (?:it|that) is ' + NUM, text):
        claim(int(m.group(3)) == int(m.group(4)), label, m.group(0))
    for m in re.finditer(NUM + r' and ' + NUM + r' takes? ' + NUM + r' lines?', text):
        claim(len(euclid(int(m.group(1)), int(m.group(2)))) == int(m.group(3)), label, m.group(0))
    for m in re.finditer(r'That is ' + NUM + r' lines', text):
        z = list(ZERO_LINE.finditer(text[:m.start()]))
        claim(bool(z) and len(euclid(*(lambda L0: (int(L0.group(1)), int(L0.group(3))))(re.search(r'(?<![\d(])(\d+) (?:&amp;|&)?= (\d+)\((\d+)\) \+ (\d+)', text)))) == int(m.group(1)), label, m.group(0))

for name_, src_ in (('body_top.html', body_top), ('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b), ('practice.html', practice)):
    claims(name_, re.sub(r'<svg.*?</svg>', ' ', src_, flags=re.S), lookback=1500)
CARDS = [c.strip() for c in re.split(r'\n---\n', fc) if c.strip()]
A(len(CARDS) == 60 and all(c.count('|||') == 2 for c in CARDS), 'flashcard file: 60 cards, three fields each')
for c in CARDS:
    code_, front, back = [x.strip() for x in c.split('|||')]
    claims('flashcard "%s"' % front[:40], front + ' ||| ' + back)
    m = re.fullmatch(r'\$\\gcd\((-?\d+), (-?\d+)\)\$', front)
    if m:
        claim(back.startswith('<strong>$%d$.</strong>' % g(int(m.group(1)), int(m.group(2)))), 'flashcard "%s"' % front, back[:40])
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        claims('%s q%d' % (qid, i + 1), q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'])
for i, d in enumerate(C.DRILL):
    claims('drill %d' % (i + 1), (d['q'] + ' ' if d['type'] != 'tf' else '') + d['sol'])
    qn = [int(x) for x in re.findall(r'-?\d+', d['q'])]
    if d['kind'] == 'qr':
        A(d['a'] in qn and d['n'] in qn, 'drill %d question shows its numbers' % (i + 1))
    if d['type'] == 'tf':
        m = re.fullmatch(NUM + r' and ' + NUM + r' are coprime\.', d['q'])
        A(bool(m) and (int(m.group(1)), int(m.group(2))) == (d['a'], d['b']), 'drill %d statement matches its numbers' % (i + 1))
    if d['kind'] in ('factgcd', 'factlcm'):
        def tex_fac(fd):
            return ' \\cdot '.join('%d^%d' % (p_, e_) if e_ > 1 else str(p_) for p_, e_ in sorted(fd.items()))
        A('$a = %s$ and $b = %s$' % (tex_fac(d['fa']), tex_fac(d['fb'])) in d['q'], 'drill %d question prints its factorizations' % (i + 1))
    if d['type'] == 'num':
        A(re.search(r'\$%d\$|= %d\$' % (d['ans'], d['ans']), d['sol']) is not None, 'drill %d solution states the answer %d' % (i + 1, d['ans']))
for pr_ in C.PROOFS:
    claims(pr_['title'], ' '.join(s_[0] + ' ' + s_[1] for s_ in pr_['steps']))
A(nclaims >= 45, 'prose claims read: %d (expected at least 45)' % nclaims)

# the exponent table in tab 2
ti_ = tabs_a.find('<th>Exponent in $252$</th><th>Exponent in $105$</th>')
A(ti_ >= 0, 'tab 2 exponent table heading names 252 and 105')
rows = re.findall(r'<tr><td>\$(\d+)\$</td><td>\$(\d+)\$</td><td>\$(\d+)\$</td><td>\$(\d+)\$</td></tr>', tabs_a[max(ti_, 0):][:900])
A([tuple(map(int, r_)) for r_ in rows] == [(p_, fa_.get(p_, 0), fb_.get(p_, 0), min(fa_.get(p_, 0), fb_.get(p_, 0))) for p_ in PR], 'tab 2 exponent table for 252 and 105')

# worked examples and other sentences: the numbers in the question are the numbers the solution works with
E414, E1989, E924 = euclid(414, 162), euclid(3003, 1989), euclid(924, 630)
f252 = trial_division(252)[0]
appjs = rd('app.js')
PINS = [
    (tabs_a, '$5 \\nmid 12$, because $12 = 2 \\cdot 5 + %d$ leaves a remainder of $%d$' % (12 % 5, 12 % 5)),
    (tabs_a, 'Not the GCD</div>$3$ divides both $12$ and $18$, but it is not the greatest common divisor, because $%d$ also divides both' % g(12, 18)),
    (tabs_a, 'Coprime</div>$8$ and $15$. Also $9$ and $28$, and $1$ and any integer.'),
    (tabs_a, 'Not coprime</div>$9$ and $15$: both are divisible by $3$, so $\\gcd(9, 15) = %d$' % g(9, 15)),
    (tabs_a, 'This sheet uses the pair $252$ and $105$ again'),
    (tabs_a, 'Any correct factoring of $252$ into primes ends with two $2$s, two $3$s and one $7$' if f252 == {2: 2, 3: 2, 7: 1} else '\0'),
    (tabs_a, '$21 = 3 \\cdot 7$, and $7$ is prime.<br>So $252 = 2^2 \\cdot 3^2 \\cdot 7$'),
    (tabs_a, '$105$ is odd, so $2$ is not a factor.<br>$105 = 3 \\cdot 35$<br>$35 = 5 \\cdot 7$, and $7$ is prime.<br>So $105 = 3 \\cdot 5 \\cdot 7$'),
    (tabs_a, 'The only number on both lists is $1$, so $\\gcd(8, 15) = 1$'),
    (tabs_a, 'You can enter whole numbers from $1$ to $999$.'), (appjs, "readInt('dg-a', 1, 999, 252), b = readInt('dg-b', 1, 999, 105)"),
    (tabs_a, 'You can enter whole numbers from $2$ to $9999$. Try $8633$ and $7387$'), (appjs, "readInt('fa-a', 2, 9999, 252), b = readInt('fa-b', 2, 9999, 105)"),
    (tabs_b, 'You can enter whole numbers from $1$ to $999$.'), (appjs, "readInt('eu-a', 1, 999, 252); eu.b = readInt('eu-b', 1, 999, 105)"),
    (tabs_b, 'The remainder in the third line is $0$, so the algorithm stops. The last nonzero remainder is $%d$' % E[-1][1]),
    (tabs_b, 'After $252 = 2(105) + 42$, the next line divides $105$ by $42$: the old divisor by the old remainder. The number $252$ is finished'),
    (tabs_b, '$105 = 1(42) + 63$ is true arithmetic, but $63$ is not less than $42$. Take out another copy: $105 = 2(42) + 21$'),
    (tabs_b, 'the last nonzero remainder is $%d$, so $\\gcd(414, 162) = %d$' % (E414[-1][1], g(414, 162))),
    (tabs_b, 'It is the evidence that $%d$ is the last nonzero remainder' % E414[-1][1]),
    (tabs_b, '<tr><td>$252$ and $105$</td><td>$5 + 4 = 9$ trial divisions'), (tabs_b, '<tr><td>$8633$ and $7387$</td><td>$45 + 42 = 87$ trial divisions'),
    (tabs_b, 'the number of division lines in the Euclidean algorithm is at most $5$ times the number of decimal digits of $b$'),
    (tabs_b, 'For $252$ and $105$ both are quick'),
    (tabs_b, 'Decide whether $91$ and $60$ are coprime.'),
    (tabs_b, 'The last nonzero remainder is $1$, so $\\gcd(91, 60) = %d$ and the numbers are coprime' % g(91, 60)),
    (tabs_b, 'Numerator $1989$, denominator $3003$. Wanted: both divided by their GCD.'),
    (tabs_b, 'So the GCD is $%d$.</li>' % E1989[-1][1]),
    (tabs_b, 'Divide both parts by $%d$: $1989 = %d \\cdot %d$ and $3003 = %d \\cdot %d$' % (g(1989, 3003), g(1989, 3003), 1989 // g(1989, 3003), g(1989, 3003), 3003 // g(1989, 3003))),
    (tabs_b, 'so $%d$ and $%d$ are coprime and the fraction cannot be reduced' % (1989 // g(1989, 3003), 3003 // g(1989, 3003))),
    (tabs_b, 'One light flashes every $96$ seconds and another every $180$ seconds.'), (tabs_b, 'Periods $96$ and $180$ seconds.'),
    (tabs_b, 'A rectangular floor measures $924$ cm by $630$ cm.'), (tabs_b, 'Sides $924$ and $630$.'),
    (tabs_b, 'Run the Euclidean algorithm on $89$ and $55$, count the lines'),
    (practice, 'the GCD of two numbers below $400$'), (appjs, 'top = Math.floor(399 / g)'),
    (fc, 'Example: $8$ and $15$.'),
    (fc, 'These are exactly the divisors of $%d$.' % g(252, 105)),
    (fc, 'Prime factorizations of $252$ and $105$ ||| <strong>$252 = 2^2 \\cdot 3^2 \\cdot 7$ and $105 = 3 \\cdot 5 \\cdot 7$'),
    (fc, 'Euclid\'s algorithm on $252$ and $105$ ||| <strong>$252 = 2(105) + 42$, then $105 = 2(42) + 21$, then $42 = 2(21) + 0$.</strong> So $\\gcd(252, 105) = 21$'),
    (fc, 'the remainder $63$ is not less than the divisor $42$. The line is $105 = 2(42) + 21$'),
    (fc, 'takes at most $5$ division lines per decimal digit of $b$'),
    (fc, '$8633$ and $7387$: the two methods compared ||| <strong>Factoring:'),
    (fc, 'Euclid: at most $%d$ more lines. Trial division: about $%d$ times the work.' % (5 * 2, 10 ** (2 // 2))),
    (fc, 'Lights flash every $96$ s and every $180$ s, together now.'),
    (fc, '<strong>After $\\operatorname{lcm}(96, 180) = %d$ seconds.</strong> The GCD is $%d$, and $96 \\cdot 180 / %d = %d$' % (lcm(96, 180), g(96, 180), g(96, 180), lcm(96, 180))),
    (fc, 'Largest square tile for a $924$ by $630$ floor ||| <strong>Side $\\gcd(924, 630) = %d$' % g(924, 630)),
    (fc, '$\\gcd(180, 168)$ and $\\operatorname{lcm}(180, 168)$ ||| <strong>$%d$ and $%d$.</strong>' % (g(180, 168), lcm(180, 168))),
    (fc, 'Euclid\'s algorithm ends with last nonzero remainder $%d$. Neither number is prime: $91 = 7 \\cdot 13$' % g(91, 60)),
]
for src, s_ in PINS:
    A(s_ in src, 'expected text not found: ' + s_)

# quiz and drill text: options and sentences rebuilt from the numbers
QA = C.QUIZ['qa']
L221, L600 = euclid(221, 91), euclid(600, 252)
a3_, b3_ = prod({2: 3, 3: 2, 7: 1}), prod({2: 2, 3: 3, 5: 1})
def line_tex(l):
    return '$%d = %d(%d) + %d$' % (l[0], l[2], l[1], l[3])
OPTS = {
    0: ['$%d$, the last nonzero remainder' % L221[-1][1], '$%d$, the first remainder found' % L221[0][3], '$%d$, the quotient in the last line' % L221[-1][2], '$0$, the remainder in the last line'],
    1: [line_tex(L600[1]), '$600 = %d(96) + %d$' % divmod(600, 96), '$252 = 1(96) + %d$' % (252 - 96), '$96 = 0(252) + 96$'],
    2: ['$2^2 \\cdot 3^2 = %d$' % g(a3_, b3_), '$2^3 \\cdot 3^3 = %d$' % (2 ** 3 * 3 ** 3), '$2 \\cdot 3 = 6$', '$2^3 \\cdot 3^3 \\cdot 5 \\cdot 7 = %d$' % lcm(a3_, b3_)],
    3: ['$35$ and $48$', '$21$ and $91$', '$33$ and $121$', '$39$ and $65$'],
    4: ['$%d$, since $\\gcd(-42, 70) = \\gcd(42, 70)$' % g(-42, 70), '$%d$, since one of the two numbers is negative' % -g(-42, 70),
        '$7$, since $7$ divides both $42$ and $70$', '$%d$, since $70 - 42 = %d$ divides both' % (70 - 42, 70 - 42)],
    5: ['$%d$, from $84 \\cdot 120 / 12$' % (84 * 120 // 12), '$%d$, from $84 \\cdot 120$' % (84 * 120), '$%d$, from $84 \\cdot 12$' % (84 * 12), '$%d$, from $84 \\cdot 120 / 24$' % (84 * 120 // 24)],
    6: ['Trial division: about $10^5$ times the work. Euclid: the bound doubles, from $%d$ lines to $%d$' % (50, 100), 'Trial division: about twice the work. Euclid: the bound doubles, from $50$ lines to $100$',
        'Trial division: about $10^5$ times the work. Euclid: the bound is squared, from $50$ to $%d$' % 50 ** 2, 'Trial division: about twice the work. Euclid: the bound does not change from $50$ lines'],
    7: ['$\\dfrac{%d}{%d}$, dividing both parts by $%d$' % (210 // d_, 462 // d_, d_) for d_ in (42, 14, 6, 21)],
    8: ['$d$ divides $2$, so $\\gcd(3n + 2,\\ n)$ is $1$ or $2$', '$d$ divides $3$, so $\\gcd(3n + 2,\\ n)$ is $1$ or $3$', '$d$ divides $5$, so $\\gcd(3n + 2,\\ n)$ is $1$ or $5$', '$d = 1$, so $3n + 2$ and $n$ are coprime for all $n$'],
    9: ['$55$ and $34$, consecutive Fibonacci numbers', '$99$ and $98$, consecutive whole numbers', '$60$ and $34$, a pair of even numbers', '$55$ and $5$, a number and one of its divisors'],
}
for k_, o_ in OPTS.items():
    A(QB[k_]['opts'] == o_, 'Quiz B %d options are the ones computed here' % (k_ + 1))
A(all(210 % d_ == 0 and 462 % d_ == 0 and d_ < g(210, 462) for d_ in (14, 6, 21)), 'Quiz B 8 distractor divisors')
A(34 in fib(12) and 55 in fib(12) and fib(12).index(55) - fib(12).index(34) == 1 and 60 % 2 == 0 and 34 % 2 == 0 and 55 % 5 == 0, 'Quiz B 10 descriptions')
A(42 % 28 != 0 and 91 % 39 != 0 and 36 % 6 == 0 and 4 % 6 and 9 % 6 and 6 % 3 == 0 and 7 % 3 and 4 % 2 == 0 and 8 % 4 == 0 and 2 % 8, 'quiz explanation facts')
A(is_prime(7) and is_prime(13) and not is_prime(12), 'Quiz A 2 examples')
A(all(l[2] == 1 for l in euclid(89, 55)[:-1]) and all(l[2] == 1 for l in euclid(55, 34)[:-1]) and all(l[2] == 1 for l in euclid(34, 21)[:-1]), 'Fibonacci pairs: every quotient before the last is 1')
A(all(g(n, n + 1) == 1 and g(2 * n + 1, n) == 1 for n in range(1, 3000)), 'gcd(n, n + 1) and gcd(2n + 1, n) are 1')
A(89 ** 2 == 7921 and 7921 > 97 and is_prime(97) and is_prime(89) and is_prime(83) and g(30, 7) == 1 and 105 % 5 == 0 and g(252, 105) % 5 != 0, 'tab 2 side facts')
QTEXT = [
    (QB[0]['q'], 'The Euclidean algorithm for $221$ and $91$ gives %s, then %s, then %s.' % tuple(line_tex(l) for l in L221)),
    (QB[0]['exp'], 'The first remainder, $%d$, does not divide $91$. The quotient $%d$ and the final remainder $0$' % (L221[0][3], L221[-1][2])),
    (QB[1]['q'], 'starts with the line %s.' % line_tex(L600[0])),
    (QB[1]['exp'], 'The next line divides the old divisor, $252$, by the old remainder, $96$, and its remainder must be less than $96$. That gives %s. The line that starts with $600$ is true arithmetic, but $600$ is finished. The line with remainder $%d$' % (line_tex(L600[1]), 252 - 96)),
    (QB[1]['exp'], 'The line that starts with $96$ goes back'),
    (QB[2]['exp'], 'The option $%d$ uses the larger exponents of the shared primes, and the option $6$ counts each shared prime only once' % (2 ** 3 * 3 ** 3)),
    (QB[4]['exp'], '$7$ is a common divisor, but it is not the greatest one. $%d$ is the first remainder, and it does not divide $42$' % (70 % 42)),
    (QB[5]['exp'], 'The product $%d$ is a common multiple' % (84 * 120)),
    (QB[6]['q'], 'grow from $10$ digits to $20$ digits'),
    (QB[6]['exp'], 'That is $10^5$ at $10$ digits and $10^{10}$ at $20$ digits, a factor of $10^5$. Lam&eacute;\'s bound is $5$ lines per digit: $%d$ lines, then $%d$' % (5 * 10, 5 * 20)),
    (QB[7]['exp'], 'because $14$, $6$ and $21$ are common divisors smaller than the GCD'),
    (QB[8]['exp'], 'so $d$ is $1$ or $2$. Both happen. For $n = 1$ the pair is $%d$ and $1$, with GCD $%d$. For $n = 2$ the pair is $%d$ and $2$, with GCD $%d$' % (5, g(5, 1), 8, g(8, 2))),
    (QB[8]['exp'], 'The numbers $3$ and $5$ do not come from'),
    (QB[9]['exp'], 'because every quotient before the last is $1$'),
    (QA[1]['opts'][1], 'such as $7$ and $13$'), (QA[1]['opts'][3], 'such as $7$ and $12$'),
    (QA[4]['exp'], '$6$ divides $4 \\cdot 9$ without dividing $4$ or $9$. The other two are also false: $3$ divides $6$ but not $6 + 1$, and $2 \\mid 4$ and $4 \\mid 8$ do not make $8$ divide $2$'),
    (QA[5]['exp'], 'in $42 = 2(21) + 0$ it is $21$, not the quotient $2$'),
    (QA[9]['opts'][2], 'at most $5$ candidates per decimal digit'), (QA[9]['opts'][3], 'beyond $20$ digits'),
    (QA[9]['exp'], 'At $20$ digits that is up to about $10^{%d}$ candidates, against at most $%d$ lines' % (20 // 2, 5 * 20)),
    (C.DRILL[1]['sol'], 'The piece length has to divide both $84$ and $60$, so the longest is $\\gcd(84, 60)$'),
    (C.DRILL[3]['sol'], 'the common divisors are the divisors of $14$. The largest is $14$.'),
    (C.DRILL[8]['q'], 'for $77$ and $200$, in that order'), (C.DRILL[8]['sol'], 'No whole copy of $200$ fits in $77$'),
    (C.DRILL[7]['q'], 'for $500$ and $135$:'),
    (C.DRILL[9]['q'], 'The algorithm for $323$ and $238$ starts with %s. Write the next line' % line_tex(euclid(323, 238)[0])),
    (C.DRILL[12]['sol'], 'so $13$ divides both numbers'),
    (tabs_a, 'Since $89^2 = 7921$ is more than $97$, the factor $97$ is prime'),
    (tabs_a, '$8633 = 89 \\cdot 97$ and $7387 = 83 \\cdot 89$ share the prime $%d$ once' % g(8633, 7387)),
    (tabs_a, 'The $5$ in $105$ is not part of $\\gcd(252, 105)$'),
    (tabs_a, 'A check: $360 = 12 \\cdot 30$ and $84 = 12 \\cdot 7$, and $30$ and $7$ share no prime'),
    (tabs_a, 'For $252$ and $105$ the factors were small'),
    (tabs_b, 'where every quotient except the last is $1$'), (tabs_b, 'Every quotient before the last is $1$'),
    (fc, 'Every quotient before the last is $1$. The pair $89$ and $55$'),
    (fc, 'Are $91$ and $60$ coprime? ||| <strong>Yes.</strong>'),
    (fc, '$\\gcd(n, n + 1)$ ||| <strong>$1$.</strong>'), (fc, '$\\gcd(2n + 1, n)$ ||| <strong>$1$.</strong>'),
    (fc, 'Keep the full shared power $2^2$, not a single $2$'),
]
for src, s_ in QTEXT:
    A(s_ in src, 'expected text not found: ' + s_)
for i, d in enumerate(C.DRILL):
    if d['kind'] == 'qr':
        A('$%d = q \\cdot %d + r$ with $0 \\le r &lt; %d$' % (d['a'], d['n'], d['n']) in d['q'], 'drill %d question prints the line to fill in' % (i + 1))

# ───────── labels and structure: numbers that are names, kept in step with what they name ─────────
for name_, src_ in (('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b), ('practice.html', practice)):
    for m in re.finditer(r'onclick="(\w+)\((\d+),\s*(\d+)\)">([^<]*)</button>', src_):
        A(m.group(4) == '%s and %s' % (m.group(2), m.group(3)), '%s: button "%s" loads %s and %s' % (name_, m.group(4), m.group(2), m.group(3)))
    steps_ = [int(x) for x in re.findall(r'<div class="step-num">(\d+)</div>', src_)]
    A(all(b_ == a_ + 1 or b_ == 0 for a_, b_ in zip(steps_, steps_[1:])) and (not steps_ or steps_[0] == 0), name_ + ': proof steps are numbered 0, 1, 2, ... in order')
STUDY = ['1 Divisors and the GCD', '2 GCD by Factoring', "3 Euclid's Algorithm", '4 Scaling Up', '5 Worked Examples']
A(re.findall(r'data-group="study" onclick="switchTab\(\'t(\d)\', this\)">([^<]+)</button>', body_top) == [(t_[0], t_) for t_ in STUDY], 'study tab buttons are numbered 1 to 5 in order')
heads = re.findall(r'<div class="section-number">(\d+)</div><h2>([^<]+)</h2>', tabs_a + tabs_b)
A([h_[0] for h_ in heads] == list('12345') and all(h_[1].startswith(t_[2:]) for h_, t_ in zip(heads, STUDY)), 'section numbers 1 to 5 match the tab names')
A([int(x) for x in re.findall(r'<span class="rm-chip[^"]*"><b>(\d+)</b>', body_top)] == list(range(1, 11)) and '<span class="rm-chip here"><b>2</b>GCD and Euclid' in body_top and '<b>4</b>Primes</span>' in body_top, 'roadmap chips 1 to 10, with Sheet 2 marked')
A(re.findall(r'<h3>Method (\d): ([^<]+)</h3>', tabs_a + tabs_b) == [('1', 'list the divisors'), ('2', 'the smaller exponent of each prime'), ('3', 'the Euclidean algorithm')], 'methods 1 to 3 in order')
STRUCT = [
    (practice, 'Correct: 0 of 0</span>'), (practice, 'id="dr-score">Correct: 0 / %d</span>' % len(C.DRILL)),
    (practice, 'id="score-qa">Score: 0 / %d</span>' % len(QA)), (practice, 'id="score-qb">Score: 0 / %d</span>' % len(QB)),
    (practice, '(%d questions)' % len(QA)),
    (tabs_b, 'id="race-d" min="2" max="14" step="1" value="6"'), (tabs_b, 'min-width:24px;">6</span>'), (appjs, "readInt('race-d', 2, 14, 6)"),
    (tabs_b, 'move the slider toward 14 digits'),
    (tabs_b, 'For a 20-digit $b$, $\\log_2 b$ is below $66.5$'),
    (tabs_b, 'Reading "20 digits" as "twice as hard as 10 digits."'),
    (tabs_b, 'Case 1: $r_{k+1} \\le \\tfrac12 r_k$'), (tabs_b, 'Case 2: $r_{k+1} &gt; \\tfrac12 r_k$'),
    (tabs_a, 'Because of facts (1) and (2), the rest of this sheet can work with two'),
    (tabs_a, '<div class="rl">Factoring 252</div>$252 = 2 \\cdot 126$'), (tabs_a, '<div class="rl ex">Factoring 105</div>$105$ is odd'),
    (tabs_a, '<strong>Factor 8633.</strong>'), (tabs_a, '<strong>Factor 7387.</strong> The first candidate that divides it is $83$'),
    # dated facts, listed for educator review in the delivery note
    (tabs_b, 'RSA-250, a 250-digit RSA challenge number, was factored in February 2020 after a large computing effort. In September 2026 two larger challenge numbers were factored in public, each with a large computing effort of its own: RSA-260, which has 260 digits, and RSA-896, which has 270 digits. As of late 2026, about 270 digits is the largest size of RSA challenge number factored in public.'),
    (tabs_b, 'and a 617-digit number is far longer than any of those'),
    (tabs_b, 'In 2012, researchers collected millions of RSA public keys'),
    (tabs_b, '(Heninger, Durumeric, Wustrow and Halderman, "Mining Your Ps and Qs," USENIX Security Symposium, 2012.)'),
    (fc, 'How large are the RSA challenge numbers factored in public? ||| <strong>About 270 digits, as of late 2026.</strong> RSA-250 (250 digits) was factored in February 2020. RSA-260 (260 digits) and RSA-896 (270 digits) were factored in September 2026.'),
    (fc, 'Method 1: find a GCD by listing'),
    (body_top, 'SHEET 2 OF 10</div>'), (body_top, 'log base 2 of $b$'), (body_top, '(at most 5 division lines per digit)'),
    (practice, 'Quiz A &middot; Overview (%d questions)' % len(QA)), (practice, 'Quiz B &middot; Apply It (%d questions)' % len(QB)),
    (practice, 'Number Theory 2, GCD and the Euclidean Algorithm.'),
]
for src, s_ in STRUCT:
    A(s_ in src, 'expected text not found: ' + s_)
A(2 * math.log2(10 ** 20) < 2 * 66.5 and math.log2(10 ** 20 - 1) < 66.5 and math.log2(10 ** 20 - 1) > 66.4, 'log2 of a 20-digit number is below 66.5')

# ───────── the exponent proof of Theorem 2 (math added 2026-12-17) ─────────
A(all(x in tabs_a for x in ['G = p_1^{m_1}\\, p_2^{m_2} \\cdots p_k^{m_k}.', 'a = G \\cdot p_1^{e_1 - m_1} \\cdots p_k^{e_k - m_k}.', 'd = p_1^{x_1}\\, p_2^{x_2} \\cdots p_k^{x_k}, \\quad x_i \\le e_i.', 'G = d \\cdot p_1^{m_1 - x_1} \\cdots p_k^{m_k - x_k}.', 'Step 3 is where unique factorization']), 'the shared-list proof of Theorem 2 shows its math')
A(math.gcd(8, 4) == 4 == 2 * 2 and 8 == 2 ** 3 and 4 == 2 ** 2, 'the 8 and 4 example in the shared-list proof: one shared prime, two shared copies')
# spot check of steps 1 to 4 on every divisor of a few numbers
def _fac(n):
    f, d = {}, 2
    while d * d <= n:
        while n % d == 0: f[d] = f.get(d, 0) + 1; n //= d
        d += 1
    if n > 1: f[n] = f.get(n, 0) + 1
    return f
for _a, _b in ((252, 105), (360, 84), (1001, 357)):
    _ps = sorted(set(_fac(_a)) | set(_fac(_b)))
    _e, _f = [_fac(_a).get(q, 0) for q in _ps], [_fac(_b).get(q, 0) for q in _ps]
    A(all((_a % _d == 0) == (set(_fac(_d)) <= set(_ps) and all(_fac(_d).get(q, 0) <= e for q, e in zip(_ps, _e))) for _d in range(1, _a + 1)), 'steps 1 and 2 of the exponent proof: the divisors of %d are exactly the exponent-bounded numbers' % _a)
    A(math.prod(q ** min(e, f) for q, e, f in zip(_ps, _e, _f)) == math.gcd(_a, _b), 'step 4 of the exponent proof for %d, %d' % (_a, _b))

# ───────── the proof of the fundamental theorem of arithmetic in tab 2 (added 2026-12-15) ─────────
try:
    _ft = tabs_a[tabs_a.index('The fundamental theorem of arithmetic <span class="status-pill proved">proved below</span>'):tabs_a.index('How to factor by trial division')]
    A(_ft.index('</div>\n            <button class="example-toggle"') < _ft.index('Show the proof, step by step'), 'the proof toggle of the fundamental theorem sits right under its statement')
    A(re.findall(r'<div class="step-num">(\d+)</div>', _ft) == [str(i) for i in range(11)], 'the proof of the fundamental theorem has steps 0 to 10 in order')
    A(_ft.index('Part 1: every integer') < _ft.index('step-num">0<') < _ft.index('step-num">3<') < _ft.index('Part 2: there is only one way') < _ft.index('step-num">4<'), 'Part 1 holds steps 0 to 3 and Part 2 starts at step 4')
    def _step(k):
        a_ = _ft.index('step-num">%d<' % k)
        b_ = _ft.index('step-num">%d<' % (k + 1)) if k < 10 else _ft.index('End of proof')
        return _ft[a_:b_]
    A('called the <em>factor lists</em> of $n$' in _step(4) and 'the <em>first list</em> $p_1, \\ldots, p_r$ and the <em>second list</em> $q_1, \\ldots, q_s$' in _step(4) and 'n &amp;= p_1 p_2 \\cdots p_r' in _step(4) and 'n &amp;= q_1 q_2 \\cdots q_s' in _step(4), 'step 4 names the first and second lists before step 5 uses them')
    A('The lists were different to begin with, and the same prime came out of each, so they are still different' in _step(5) and 'still has a prime in it' in _step(5) and 'So $\\frac{n}{t} \\ge 2$, which means $1 &lt; \\frac{n}{t} &lt; n$' in _step(5) and 'removes one prime, once' in _step(5), 'step 5 argues forward from two different lists, once, and bounds n/t')
    A('The two factor lists of $n$ share no prime' in _step(5), 'step 5 is the step that shows the two factor lists share no prime')
    A('n &amp;= p \\cdot \\underbrace{p_2 p_3 \\cdots p_r}_{P} = pP' in _step(6) and 'n &amp;= q \\cdot \\underbrace{q_2 q_3 \\cdots q_s}_{Q} = qQ' in _step(6) and 'Take one prime out of each factor list' in _step(6), 'step 6 takes p and q out and names P and Q')
    A('Let $m = n - pQ$' in _step(7) and 'm &amp;= qQ - pQ = (q - p)\\,Q' in _step(7) and 'm &amp;= pP - pQ = p\\,(P - Q)' in _step(7) and 'So $1 &lt; m &lt; n$' in _step(7), 'step 7 builds m, writes it two ways and bounds it')
    A(_step(6).count('By step 5') == 1 and _step(9).count('by step 5') == 1, 'steps 6 and 9 cite step 5')
    A('Steps 8 and 9 give two factorizations of $m$' in _step(10) and 'm &amp;= p \\cdot w_1 w_2 \\cdots w_j' in _step(10) and 'm &amp;= z_1 z_2 \\cdots z_k \\cdot q_2 q_3 \\cdots q_s' in _step(10) and 'By step 7, $1 &lt; m &lt; n$' in _step(10), 'step 10 cites steps 7, 8 and 9')
    A('built in step 7' in _ft and '<strong>Where it breaks: step 9.</strong> Step 9 says that if $p$ divided $q - p$, then, since $p$ also divides $p$' in _ft and 'Step 7 builds $m = n - pQ = 36 - 12 = 24$' in _ft and 'Step 8, a factorization that uses $p$' in _ft and 'since $p$ also divides $p$' in _step(9) and 'it would divide their sum, which is $q$' in _step(9), 'the references to steps 7 and 9 point at the right steps')
    # the identity in step 7, on every case with pP = qQ and p < q in a small range
    for _n in range(4, 400):
        _d = [d for d in range(2, _n) if _n % d == 0]
        for _p in _d:
            for _q in _d:
                if _p < _q:
                    _P, _Q = _n // _p, _n // _q
                    _m = _n - _p * _Q
                    assert _m == (_q - _p) * _Q == _p * (_P - _Q) and 0 < _m < _n and _m >= _p and _P - _Q >= 1
    A(True, 'step 6: m = (q - p)Q = p(P - Q), 0 < m < n, m >= p and P - Q >= 1 for every n up to 400')
    # the theorem itself, by listing every factorization
    def _facts(n_, lo=2):
        out = [[n_]] if all(n_ % d for d in range(2, int(n_ ** 0.5) + 1)) and n_ >= lo else []
        d = lo
        while d * d <= n_:
            if n_ % d == 0 and all(d % e for e in range(2, int(d ** 0.5) + 1)):
                out += [[d] + r_ for r_ in _facts(n_ // d, d)]
            d += 1
        return out
    A(all(len(_facts(n_)) == 1 for n_ in range(2, 3000)), 'every integer from 2 to 2999 has exactly one prime factorization')
    A('Take $252 = 12 \\cdot 21$, with $12$ and $21$ in the roles of $x$ and $y$. The smaller numbers factor as $12 = 2 \\cdot 2 \\cdot 3$ and $21 = 3 \\cdot 7$. Side by side they give</p>' in _ft and '$$252 = \\underbrace{2 \\cdot 2 \\cdot 3}_{12} \\cdot \\underbrace{3 \\cdot 7}_{21}$$' in _ft and _facts(12) == [[2, 2, 3]] and _facts(21) == [[3, 7]] and _facts(252) == [[2, 2, 3, 3, 7]] and 12 * 21 == 252, 'the worked numbers in Part 1 (252 = 12 x 21)')
    _uns = [x for x in range(2, 19, 2) if not any(x == u * w for u in range(2, x, 2) for w in range(2, x, 2))]
    A(_uns == [2, 6, 10, 14, 18] and 'Then $2$, $6$, $10$, $14$ and $18$ are unsplittable, because a product of two even numbers is a multiple of $4$.' in _ft, 'the unsplittable even numbers up to 18')
    A('$$36 = 6 \\cdot 6 = 2 \\cdot 18,$$' in _ft and 6 * 6 == 36 == 2 * 18 and sorted([6, 6]) != sorted([2, 18]), '36 = 6 x 6 = 2 x 18 in the even numbers')
    A('status-pill later' not in _ft and 'needs a tool from Sheet 3' not in tabs_a + body_top + rd('fc_data.txt') + rd('practice.html'), 'no part still says the proof is missing')
    _m2 = tabs_a[tabs_a.index('Theorem 2: the GCD from prime factorizations <span class="status-pill proved">proved below</span>'):]
    A(_m2.index('Show why the rule works') < _m2.index('Worked example'), "Theorem 2's proof sits right under the theorem, before the worked example")
except ValueError as _e:
    A(False, 'the proof of the fundamental theorem in tab 2: an expected piece of text is missing (%s)' % _e)

# ───────── cross-references: theorem and example numbers run in order, and every reference was read once ─────────
A(re.findall(r'<div class="fc-title">(Theorem \d[^<]*?) ?<', tabs_a + tabs_b) == ['Theorem 1', 'Theorem 2: the GCD from prime factorizations', "Theorem 3: Euclid's step", 'Theorem 4', 'Theorem 5', 'Theorem 6: two lines halve the remainder'], 'theorems 1 to 6 appear in order')
A([int(x) for x in re.findall(r'<h3>Example (\d+): ', tabs_b)] == list(range(1, 11)), 'examples 1 to 10 appear in order')
A(re.findall(r'<strong>(Order|Signs|Zero|When \$b\$ divides \$a\$)\.</strong>', tabs_a) == ['Order', 'Signs', 'Zero', 'When $b$ divides $a$'], 'Theorem 1 facts (1) to (4) are order, signs, zero, b divides a')
A('By Theorem 1, fact (3), $\\gcd(r_m, 0) = r_m$' in tabs_b and 'by Theorem 1, fact (4), $\\gcd(a, b) = b$' in tabs_b, 'the two uses of Theorem 1 name the right fact')
# The counts below were recorded after each reference was read against its target. If one changes,
# read the new reference, then update the count.
XREF = {'body_top.html': {'sheet 1': 3, 'sheet 3': 1, 'sheet 4': 1, 'sheet 5': 1, 'sheet 6': 1, 'sheet 9': 1, 'tab 1': 1, 'tab 2': 1, 'tab 3': 3, 'tab 4': 3},
 'content_data.py': {'fact 3': 1,
                     'fact 4': 1,
                     'sheet 1': 3,
                     'sheet 2': 1,
                     'step 2': 1,
                     'tab 1': 5,
                     'tab 2': 3,
                     'tab 3': 7,
                     'tab 4': 3,
                     'tab 5': 2,
                     'theorem 1': 2,
                     'theorem 3': 3,
                     'theorem 5': 1},
 'fc_data.txt': {'sheet 1': 1, 'sheet 9': 1, 'tab 2': 1, 'tab 4': 1, 'theorem 3': 1, 'theorem 4': 1, 'theorem 5': 1, 'theorem 6': 1},
 'practice.html': {'sheet 3': 2, 'sheet 4': 1, 'sheet 5': 1, 'sheet 6': 1, 'sheet 7': 1, 'sheet 8': 1, 'sheet 9': 1},
 'tabs_a.html': {'sheet 1': 6,
                 'sheet 3': 1,
                 'sheet 4': 1,
                 'sheet 5': 1,
                 'step 3': 1,
                 'step 4': 1,
                 'step 5': 3,
                 'step 7': 3,
                 'step 8': 1,
                 'step 9': 4,
                 'tab 1': 2,
                 'tab 3': 2,
                 'tab 4': 1,
                 'theorem 1': 2,
                 'theorem 2': 2},
 'tabs_b.html': {'example 1': 1,
                 'example 10': 2,
                 'example 2': 1,
                 'example 3': 1,
                 'example 4': 1,
                 'example 5': 1,
                 'example 6': 1,
                 'example 7': 1,
                 'example 8': 1,
                 'example 9': 1,
                 'fact 3': 1,
                 'fact 4': 1,
                 'sheet 1': 1,
                 'sheet 3': 1,
                 'sheet 9': 1,
                 'step 1': 1,
                 'step 2': 3,
                 'step 3': 1,
                 'tab 1': 2,
                 'tab 2': 1,
                 'tab 3': 1,
                 'tab 5': 1,
                 'theorem 1': 4,
                 'theorem 3': 8,
                 'theorem 4': 4,
                 'theorem 5': 4,
                 'theorem 6': 3}}
XREF_RE = re.compile(r'\b(tab|Tab|Sheets?|Theorems?|Examples?|fact|step|Step) \(?(\d+)\)?(?: (?:and|to) (\d+))?')
LIMIT = {'tab': 5, 'sheet': 10, 'theorem': 6, 'example': 10, 'fact': 4, 'step': 9}
for f_, want in XREF.items():
    t_ = re.sub(r'<[^>]*>', ' ', re.sub(r'<svg.*?</svg>', ' ', rd(f_), flags=re.S))
    got = {}
    for m in XREF_RE.finditer(t_):
        k_ = m.group(1).lower().rstrip('s')
        for n_ in (m.group(2), m.group(3)):
            if n_:
                got['%s %s' % (k_, n_)] = got.get('%s %s' % (k_, n_), 0) + 1
                A(1 <= int(n_) <= LIMIT[k_], '%s: reference to %s %s, which does not exist' % (f_, k_, n_))
    A(got == want, '%s: cross-references changed (%s); read the changed reference and update XREF' % (f_, sorted(set(got.items()) ^ set(want.items()))))

# quizzes
A(g(252, 42) == 42 and g(3, 1) == 1 and g(4, 2) == 2 and 252 % 105 == 42, 'qa4 counterexamples')
A(36 % 6 == 0 and 4 % 6 and 9 % 6 and 6 % 3 == 0 and 7 % 3 and 2 % 8, 'qa5 counterexamples')
qa, qb = prod({2: 3, 3: 2, 7: 1}), prod({2: 2, 3: 3, 5: 1})
A(g(qa, qb) == 36 and lcm(qa, qb) == 7560 and 2 ** 3 * 3 ** 3 == 216, 'qb3')
A(g(35, 48) == 1 and g(21, 91) == 7 and g(33, 121) == 11 and g(39, 65) == 13 and not any(is_prime(n) for n in (35, 48, 21, 91, 33, 121, 39, 65)), 'qb4')
A(g(-42, 70) == 14 and 42 % 28 != 0 and 70 - 42 == 28, 'qb5')
A(lcm(84, 120) == 840 and g(84, 120) == 12 and 84 * 120 == 10080 and 1008 % 120 and 420 % 120 and 84 * 12 == 1008 and 84 * 120 // 24 == 420, 'qb6')
A(F(210, 462) == F(5, 11) == F(15, 33) == F(35, 77) == F(10, 22) and (210 // 14, 462 // 14) == (15, 33) and (210 // 6, 462 // 6) == (35, 77) and (210 // 21, 462 // 21) == (10, 22), 'qb8')
A(all(g(3 * n + 2, n) in (1, 2) for n in range(1, 2000)) and g(5, 1) == 1 and g(8, 2) == 2, 'qb9')
A(not re.search(r'[\u2014]', body_top + tabs_a + tabs_b + practice + fc), 'no em dash in the sources')

# The formal induction for part (B) writes out the inductive hypothesis and the goal in full ("That is, assume: ..."),
# so that a reader can match them against the end of the step. The same wording is used in every sheet of the series.
_ind = open(os.path.join(HERE, 'tabs_b.html'), encoding='utf-8').read()
_ind = _ind[_ind.index('Show (B) as a formal induction'):]
_ind = _ind[:_ind.index('End of proof')]
_PM = '<em>"For every pair $(a, b)$ with $b &gt; 0$ on which the algorithm takes exactly %s lines, the output equals $\\gcd(a, b)$."</em>'
_seq = ['Let $P(m)$ be the statement:', _PM % '$m$', 'Assume $P(m)$ is true for some integer $m \\ge 1$. That is, assume:', _PM % '$m$',
        'This is the inductive hypothesis. The goal is to show $P(m + 1)$, that is:', _PM % '$m + 1$',
        '$$r_{m+1} = \\gcd(b, r_2) = \\gcd(a, b).$$', 'That is the statement of $P(m + 1)$, so $P(m + 1)$ is true.']
_pos, _at = [], 0
for _t in _seq:
    _at = _ind.find(_t, _at); _pos.append(_at)
    if _at < 0: break
    _at += len(_t)
check(all(q >= 0 for q in _pos) and len(_pos) == len(_seq), 'formal induction for (B): the statement, the hypothesis and the goal are written out in full, in order: %s' % _pos)
check(_ind.count(_PM % '$m$') == 2 and _ind.count(_PM % '$m + 1$') == 1, 'formal induction for (B): P(m) is quoted twice and P(m + 1) once')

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
KIT_COUNTS = {'keys': 12,
              'key rows': 40,
              'key notes': 1,
              'keys left as sentences': 1,
              'links': 17,
              'links to other sheets': 0,
              'citations left as text': 10,
              'statements stored': 0,
              'chains stacked': 0}
kit_problems, kit_counts = proofkit.verify_page(HERE, SHELL, sheet=2)
check(not kit_problems, 'proof kit: ' + '; '.join(kit_problems[:4]))
for _k in sorted(set(KIT_COUNTS) | set(kit_counts)):
    check(KIT_COUNTS.get(_k) == kit_counts.get(_k), 'proof kit: %s is now %s, and %s was pinned' % (_k, kit_counts.get(_k), KIT_COUNTS.get(_k)))

print('%d checks run (%d statements read by the scanner, %d printed division lines)' % (checks, scanned, len(lines)))
if fails:
    print('%d FAILED:' % len(fails))
    for f in fails:
        print('  -', f)
    sys.exit(1)
print('all checks passed')
