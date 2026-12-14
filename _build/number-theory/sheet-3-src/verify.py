#!/usr/bin/env python3
"""Check the mathematics in Number Theory 3: Bezout's Identity and the Extended Euclidean Algorithm.

0. The generated parts (body_top.html, tabs_a.html, tabs_b.html) match what build_parts.py makes from the templates.
1. Structured data: every drill answer is recomputed from its numbers; quiz keys are rebuilt; proof-builder orders are valid.
2. Scanner: every statement inside $...$ anywhere in the sheet is read. Each side of a chain that is purely numeric is
   evaluated, and the numeric sides must agree: 252(-2) + 105(5) = 21, y = u - qv = 1 - 2(-2) = 5 (the letter sides are
   skipped), 17 \\cdot 53 \\equiv 1 \\pmod{60}, 4 \\nmid 30, \\gcd(6, 4) = 2, \\frac{46}{4} = 11.5. Aligned displays are read
   as one chain, so every row of a back-substitution has to equal the GCD.
   A purely numeric statement the scanner cannot read is reported, so nothing numeric is skipped silently.
3. Division lines: every printed line A = q(B) + r has 0 <= r < B, and the line that should follow it is printed too.
4. Extended tables: every printed table is rebuilt row by row with a separate implementation.
5. Theorems and stated facts by brute force; cheat-sheet figure labels; sentences tied to computed values; cross-references.
Usage: python3 -B verify.py            (exit code 1 on any failure)
       python3 -B verify.py --leftover  (also list the statements with numbers that no check evaluates)
Set NT3_SKIP_SYNC=1 to skip step 0 (used by the planted-error tests, which change the generated parts on purpose)."""
import html as _html, itertools, math, os, re, sys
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

# ───────── number helpers (written separately from nt3.py and from the page's JavaScript) ─────────
def euclid(a, b):
    """All lines (A, B, q, r) of the Euclidean algorithm for a and b, b > 0."""
    L = []
    while True:
        q, r = divmod(a, b)
        L.append((a, b, q, r))
        if r == 0:
            return L
        a, b = b, r
def ext(a, b):
    """Bezout coefficients by the recursion of Proof 1 (not by the table): returns (g, x, y) with a*x + b*y = g, b > 0."""
    q, r = divmod(a, b)
    if r == 0:
        return b, 0, 1
    d, u, v = ext(b, r)
    return d, v, u - q * v
def table(a, b):
    """The extended table by its definition: rows (k, r, x, y); the quotient of row k is r_(k-1) // r_k."""
    rows = [(0, a, 1, 0), (1, b, 0, 1)]
    while rows[-1][1] != 0:
        (_, r0, x0, y0), (k, r1, x1, y1) = rows[-2], rows[-1]
        q = r0 // r1
        rows.append((k + 1, r0 - q * r1, x0 - q * x1, y0 - q * y1))
    return rows
def divisors(n):
    return [d for d in range(1, abs(n) + 1) if n % d == 0]
def is_prime(n):
    return n >= 2 and all(n % d for d in range(2, math.isqrt(n) + 1))
def lcm(a, b):
    return a * b // g(a, b)

# ───────── 0. generated parts are up to date ─────────
if not os.environ.get('NT3_SKIP_SYNC'):
    import build_parts
    for stem in ('body_top', 'tabs_a', 'tabs_b'):
        A(build_parts.expand(rd(stem + '.tpl.html'), stem)[0] == rd(stem + '.html'),
          stem + '.html is not what build_parts.py makes from ' + stem + '.tpl.html (run assemble.py, and edit the template, not the generated file)')

body_top, tabs_a, tabs_b, practice, fc = rd('body_top.html'), rd('tabs_a.html'), rd('tabs_b.html'), rd('practice.html'), rd('fc_data.txt')
cdata = rd('content_data.py')
NAMES = {id(body_top): 'body_top.html', id(tabs_a): 'tabs_a.html', id(tabs_b): 'tabs_b.html', id(practice): 'practice.html', id(fc): 'fc_data.txt', id(cdata): 'content_data.py'}

# ───────── 1. structured data ─────────
def ints(text):
    return [int(x) for x in re.findall(r'(?<![\w.])-?\d+', text)]
for i, d in enumerate(C.DRILL):
    lab = 'drill %d (%s)' % (i + 1, d['q'][:40])
    k, typ = d['kind'], d['type']
    qn, sn = ints(d['q']), ints(d['sol'])
    if k == 'bez':
        a, b, c = d['a'], d['b'], d['c']
        A(typ == 'xy' and c % g(a, b) == 0, lab + ': the target is a multiple of the GCD')
        A(a * d['ex'][0] + b * d['ex'][1] == c, lab + ': the pair shown solves the equation')
        A('$%dx + %dy = %d$' % (a, b, c) in d['q'], lab + ': the question prints its equation')
        A('$x = %d$, $y = %d$' % tuple(d['ex']) in d['sol'], lab + ': the solution prints its pair')
        if c == g(a, b) and a > b:
            A(ext(a, b) == (c, d['ex'][0], d['ex'][1]), lab + ': the pair shown is the one the algorithm gives')
            L = euclid(a, b)
            A(', '.join('$%d = %d(%d) + %d$' % (X, q, Y, r) for (X, Y, q, r) in L) in d['sol'], lab + ': the solution prints every division line')
    elif k == 'solvable':
        A(typ == 'tf' and d['ans'] == (d['c'] % g(d['a'], d['b']) == 0), lab)
        A('$%dx + %dy = %d$' % (d['a'], d['b'], d['c']) in d['q'], lab + ': the question prints its equation')
        A('$\\gcd(%d, %d) = %d$' % (d['a'], d['b'], g(d['a'], d['b'])) in d['sol'], lab + ': the solution prints the GCD')
    elif k == 'lemma':
        a, b = d['a'], d['b']
        A(typ == 'tf' and d['ans'] == (g(a, b) == 1), lab)
        A('$%d \\mid %dc$' % (a, b) in d['q'] and '$%d \\mid c$' % a in d['q'], lab + ': the question prints its numbers')
        A(all((b * c) % a != 0 or c % a == 0 for c in range(-300, 301)) == d['ans'], lab + ': brute force over c')
        if not d['ans']:
            A((b * d['cx']) % a == 0 and d['cx'] % a != 0 and '$c = %d$' % d['cx'] in d['sol'], lab + ': the counterexample works and is printed')
    elif k == 'smallest':
        vals = {d['a'] * x + d['b'] * y for x in range(-60, 61) for y in range(-60, 61)}
        A(typ == 'num' and d['ans'] == min(v for v in vals if v > 0) == g(d['a'], d['b']), lab)
        A('$%dx + %dy$' % (d['a'], d['b']) in d['q'], lab + ': the question prints its numbers')
    elif k == 'rowy':
        T = table(d['a'], d['b'])
        q1 = d['a'] // d['b']
        A(typ == 'num' and d['ans'] == T[2][3], lab)
        A('$a = %d$ and $b = %d$' % (d['a'], d['b']) in d['q'] and 'The first quotient is $%d$' % q1 in d['q'], lab + ': the question prints its numbers')
        A('$(%d, %d, %d)$' % T[2][1:] in d['sol'], lab + ': the solution prints the whole row')
    elif k == 'row':
        p, c, q = d['p'], d['c'], d['qt']
        A(typ == 'pair' and d['ans'] == [p[1] - q * c[1], p[2] - q * c[2]], lab)
        A(q == p[0] // c[0] and 0 <= p[0] - q * c[0] < c[0], lab + ': the quotient given is the quotient of the two remainders')
        T = [list(r[1:]) for r in table(d['a'], d['b'])]
        A(p in T and T.index(p) + 1 < len(T) and T[T.index(p) + 1] == c, lab + ': the two rows are consecutive rows of the table for %d and %d' % (d['a'], d['b']))
        A('(%d, %d, %d)$ and $(%d, %d, %d)$' % tuple(p + c) in d['q'] and 'next row is $%d$' % q in d['q'], lab + ': the question prints its rows')
        A('$(%d, %d, %d)$' % (p[0] - q * c[0], d['ans'][0], d['ans'][1]) in d['sol'], lab + ': the solution prints the whole row')
    elif k == 'steps':
        a, b = d['a'], d['b']
        A(typ == 'pair' and d['ans'] == [b // g(a, b), a // g(a, b)], lab)
        A('$%dx + %dy = ' % (a, b) in d['q'], lab + ': the question prints its numbers')
    elif k == 'scale':
        a, b, u, v, kk = d['a'], d['b'], d['u'], d['v'], d['k']
        A(typ == 'num' and a * u + b * v == 1 and d['ans'] == u * kk, lab)
        A('$%d(%d) + %d(%d) = 1$' % (a, u, b, v) in d['q'] and '$%dx + %dy = %d$' % (a, b, kk) in d['q'], lab + ': the question prints its numbers')
        A('$x = %d$ and $y = %d$' % (u * kk, v * kk) in d['sol'], lab + ': the solution prints the scaled pair')
    elif k == 'converse':
        a, b, x, y, dd = d['a'], d['b'], d['x'], d['y'], d['d']
        A(typ == 'tf' and d['ans'] is False and a * x + b * y == dd and g(a, b) != dd, lab)
        A('$%d(%d) + %d(%d) = %d$' % (a, x, b, y, dd) in d['sol'] and '$\\gcd(%d, %d) = %d$' % (a, b, g(a, b)) in d['sol'], lab + ': the solution prints its counterexample')
    elif k == 'inv':
        a, n, u, v = d['a'], d['n'], d['u'], d['v']
        A(typ == 'num' and a * u + n * v == 1 and d['ans'] == u % n and (a * d['ans']) % n == 1 and 0 <= d['ans'] < n, lab)
        A('$%d(%d) + %d(%d) = 1$' % (a, u, n, v) in d['q'] and '\\pmod{%d}' % n in d['q'] and 'between $0$ and $%d$' % (n - 1) in d['q'], lab + ': the question prints its numbers')
    elif k == 'count':
        a, b, c = d['a'], d['b'], d['c']
        sols = [(x, y) for y in range(0, c // b + 1) for x in range(0, c // a + 1) if a * x + b * y == c]
        A(typ == 'num' and d['ans'] == len(sols), lab)
        A('$%dx + %dy = %d$' % (a, b, c) in d['q'], lab + ': the question prints its equation')
        A(all('$(%d, %d)$' % s in d['sol'] for s in sols), lab + ': the solution lists every pair')
        A(sorted(y for _, y in sols) == sorted(set(ints(re.search(r'so \$y\$ is (.*?)\.', d['sol']).group(1)))), lab + ': the y values listed')
    elif k == 'collect':
        a, b = d['a'], d['b']
        gg, x, y = ext(a, b)
        A(typ == 'num' and d['ans'] == y and '$%d = n(%d) - %d(%d)$' % (gg, b, -x, a) in d['q'], lab)
    else:
        A(False, lab + ' unknown kind')
    A(typ in ('num', 'tf', 'xy', 'pair'), lab + ' type')
    if typ != 'tf':
        A(k in C.DRILL_HINT, lab + ' has a hint')
    if typ == 'pair':
        A(len(d['ans']) == 2 and len(d['labels']) == 2, lab + ' has two answers and two labels')
A(set(C.DRILL_HINT) == {d['kind'] for d in C.DRILL if d['type'] != 'tf'}, 'every hint belongs to a drill kind')
# Quiz options are shuffled on screen, so an explanation must not point at an option by its position.
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        A(not re.search(r'\b(first|second|third|fourth|last) (option|statement|set|choice|one|pair)\b|\bthe (third|fourth) ', q['exp'], flags=re.I),
          '%s q%d explanation refers to an option by position' % (qid, i + 1))
        lens = [len(re.sub(r'\\[a-z]+|[${}]', '', o)) for o in q['opts']]
        A(lens[0] <= max(lens[1:]) + 6, '%s q%d: the correct option is noticeably the longest %s' % (qid, i + 1, lens))
        A(len(set(q['opts'])) == 4, '%s q%d options are distinct' % (qid, i + 1))
        A(re.fullmatch(r'tab [1-5]', q['ref']) is not None, '%s q%d ref' % (qid, i + 1))
# Proof builder: every proof here is a straight chain (each line uses a name, a case or a result from the line before it).
for pi, p in enumerate(C.PROOFS):
    n = len(p['steps'])
    deps = {i: [i - 1] for i in range(1, n)}
    for alt in p['alt']:
        A(sorted(alt) == list(range(n)) and alt != list(range(n)), p['title'] + ' alt order is a permutation')
    valid = [list(o) for o in itertools.permutations(range(n)) if all(o.index(dd) < o.index(i) for i, ds in deps.items() for dd in ds)]
    accepted = [list(range(n))] + [list(a) for a in p['alt']]
    A(sorted(valid) == sorted(accepted), p['title'] + ': accepted orders match the valid ones')
    A(p['ref'] in ('t1', 't2', 't3', 't4'), p['title'] + ' ref')
    A(4 <= n <= 7, p['title'] + ' length')
A(len(C.CHECKLIST) == 12 and '0 of 12 mastered' in practice, 'checklist has 12 items (the tab text says 12)')
A(len(C.DRILL) == 20 and 'Twenty prompts' in practice and 'All 20' in practice, 'drill has 20 items (the tab text says 20)')
A(len(C.PROOFS) == 5 and 'Five proofs' in practice, 'five proofs (the tab text says five)')
A(len(re.findall(r'<h3>Example \d+:', tabs_b)) == 10, 'ten worked examples')
A(len(C.QUIZ['qa']) == 10 and len(C.QUIZ['qb']) == 10, 'two quizzes of ten')
A(all(c[0] in ('t1', 't2', 't3', 't4', 't5') for c in C.CHECKLIST), 'checklist tabs')
cards = [c.split('|||') for c in fc.strip().split('\n---\n')]
A(all(len(c) == 3 and c[0].strip() in C.FC_TOPICS for c in cards) and {c[0].strip() for c in cards} == set(C.FC_TOPICS), 'flashcards: three fields and a declared topic each')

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
    e = re.sub(r'\^\{([^{}]+)\}', r'**(\1)', e)
    e = re.sub(r'\^(\d)', r'**\1', e)
    if not re.fullmatch(r'[0-9.+\-*/() ]+', e) or not re.search(r'\d', e):
        return None
    e = re.sub(r'(\d|\))\s*\(', r'\1*(', e)          # 2(105) and (-4)(5) mean multiplication
    e = re.sub(r'\)\s*(\d)', r')*\1', e)             # (252 - 210)2 would also be a product
    return re.sub(r'\d+(?:\.\d+)?', lambda m: "F('%s')" % m.group(0), e)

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
    """Split at commas and semicolons that are not inside brackets (so a pair such as (-6, 15) stays whole)."""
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
    m = _html.unescape(seg).strip().replace('\\,', ' ').replace('\\;', ' ').replace('\\!', '')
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
        r = re.sub(r'\\(?:quad|qquad)(?![a-zA-Z])|\\text\{[^}]*\}|\\iff(?![a-zA-Z])|\\Longrightarrow|\\Rightarrow|\\implies', ' ; ', r)
        stmts += [p.strip().rstrip('.').strip() for p in split_top(protect(r))]
    return [s for s in stmts if s]
def letters(stmt):
    return re.search(r'[A-Za-z]', re.sub(r'\\[a-zA-Z]+|GCD|LCM|MIN|MAX', '', stmt)) is not None

# Statements printed false on purpose (outside the quiz distractors and the false drill statements).
INTENDED_FALSE = {'GCD[3|5] = 2'}      # tab 4 and one flashcard: "you cannot conclude gcd(3, 5) = 2"; gcd(3, 5) = 1 is printed beside each
scanned, unparsed, leftover = 0, [], []
def evaluate(stmt):
    """True / False when the statement could be checked, None when it has nothing numeric to compare."""
    if '\\equiv' in stmt:
        mm = re.search(r'\\pmod\s*\{?(\d+)\}?|\(\\bmod\s*(\d+)\)', stmt)
        if not mm:
            return None
        n = int(mm.group(1) or mm.group(2))
        sides = [val(s) for s in (stmt[:mm.start()] + stmt[mm.end():]).split('\\equiv')]
        nums = [s for s in sides if s is not None]
        if len(nums) < 2 or any(s.denominator != 1 for s in nums):
            return None
        return all((s - nums[0]) % n == 0 for s in nums)
    if re.search(r'\\n?mid(?![a-zA-Z])', stmt):
        mm = re.fullmatch(r'(.+?)\\(n?)mid(?![a-zA-Z])(.+)', stmt)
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

def scan(text, where):
    global scanned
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

def nosvg(t):
    return re.sub(r'<svg.*?</svg>', ' ', t, flags=re.S)
for src in (body_top, tabs_a, tabs_b, practice, fc):
    scan(nosvg(src), NAMES[id(src)])
for qid, qs in C.QUIZ.items():
    for i, q in enumerate(qs):
        scan(q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'], '%s q%d' % (qid, i + 1))   # distractors are checked in section 6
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

# ───────── 3. division lines ─────────
# Every printed line A = q(B) + r must be a division line (0 <= r < B), and when r > 0 the line that follows it
# in the algorithm must be printed as well, unless the line is shown on its own on purpose.
SHOWN_ALONE = {(50, 2, 21, 8),       # tab 4: 21 does not divide 50
               (30, 7, 4, 2),        # example 1: 4 does not divide 30
               (40, 3, 12, 4),       # example 6: 12 does not divide 40
               (901, 15, 60, 1)}     # 17 * 53 leaves remainder 1 when divided by 60
quiz_text = {qid: [q['q'] + ' ' + q['opts'][0] + ' ' + q['exp'] for q in qs] for qid, qs in C.QUIZ.items()}
# a drill statement that is false on purpose is left out; its solution is read
drill_text = [('' if (d['type'] == 'tf' and d['ans'] is False) else d['q'] + ' ') + d['sol'] for d in C.DRILL]
sources = [body_top, tabs_a, tabs_b, practice, fc] + quiz_text['qa'] + quiz_text['qb'] + drill_text
LINE = re.compile(r'(?<![\d(])(\d+) (?:&amp;)?= (\d+)\((\d+)\) \+ (\d+)(?![\d(])')
lines = set()
for s in sources:
    for mm in LINE.finditer(nosvg(s)):
        lines.add(tuple(int(x) for x in mm.groups()))
A(len(lines) >= 45, 'found %d printed division lines (expected at least 45)' % len(lines))
for (X, q, Y, r) in sorted(lines):
    lab = 'line %d = %d(%d) + %d' % (X, q, Y, r)
    A(X == q * Y + r, lab + ' arithmetic')
    A(0 <= r < Y, lab + ': remainder is not smaller than the divisor')
    if r > 0 and (X, q, Y, r) not in SHOWN_ALONE:
        q2, r2 = divmod(Y, r)
        A((Y, q2, r, r2) in lines, lab + ': the next line %d = %d(%d) + %d is not printed' % (Y, q2, r, r2))
for (X, q, Y, r) in SHOWN_ALONE:
    A((X, q, Y, r) in lines, 'a line listed as shown alone is no longer printed: %d = %d(%d) + %d' % (X, q, Y, r))

# ───────── 4. extended tables ─────────
tables = re.findall(r'<table class="rep xt">(.*?)</table>', tabs_b, flags=re.S)
A(len(tables) == 2, 'two printed extended tables (found %d)' % len(tables))
TABLE_PAIRS = []
for ti, tb in enumerate(tables):
    rows = re.findall(r'<tr([^>]*)>(.*?)</tr>', tb, flags=re.S)
    cells = [(attr, re.findall(r'<td[^>]*>(.*?)</td>', body, flags=re.S)) for attr, body in rows[1:]]
    num = lambda s: int(s.strip('$')) if s.strip('$') else None
    a, b = num(cells[0][1][2]), num(cells[1][1][2])
    TABLE_PAIRS.append((a, b))
    T = table(a, b)
    A(len(cells) == len(T), 'table %d (%d, %d): %d rows printed, %d expected' % (ti + 1, a, b, len(cells), len(T)))
    for (attr, c), (k, r, x, y) in zip(cells, T):
        lab = 'table %d (%d, %d) row %d' % (ti + 1, a, b, k)
        A([num(c[0]), num(c[2]), num(c[3]), num(c[4])] == [k, r, x, y], lab + ': k, r, x, y')
        want_q = T[k - 1][1] // r if (k >= 1 and r != 0) else None
        A(num(c[1]) == want_q, lab + ': quotient')
        A(c[5] == '$%d(%d) + %d(%d) = %d$' % (a, x, b, y, r) and a * x + b * y == r, lab + ': check column')
        A(('class="ans"' in attr) == (k == len(T) - 2) and ('class="zero"' in attr) == (r == 0), lab + ': highlighted row')
    gg, x, y = ext(a, b)
    A(T[-2][1:] == (gg, x, y) == (g(a, b), x, y), 'table %d: the row above the zero row holds the GCD and the coefficients of the recursion' % (ti + 1))
A(TABLE_PAIRS == [(240, 46), (1001, 357)], 'the two printed tables are for 240, 46 and 1001, 357')

# ───────── 5. equations a x + b y = c and their solutions ─────────
# Inside one unit of text (a card, an example, a flashcard, a quiz or drill item) the most recent equation Ax + By = C
# sets the context; a phrase "$A$ and $B$" sets it when the unit has no equation yet. After that:
#   "x = p, y = q", "(X, Y) = (p, q)" and a general solution must solve Ax + By = C for a target C printed in the unit;
#   a bare pair (p, q) must do the same, or be a Bezout pair (Ap + Bq = gcd(A, B));
#   "the pair (p, q) gives v" must have Ap + Bq = v.
# A pair that is printed for another reason is listed in NOT_A_SOLUTION, and the check then requires that it is not one.
EQN = re.compile(r'(?<![\w.])(-?\d+)x \+ (\d+)y(?:\$? (?:&amp;)?= \$?(-?\d+(?![\d(])|\\gcd\((\d+), (\d+)\)))?')
WEAK = re.compile(r'\$(\d+)\$ and \$(\d+)\$|\$a = (\d+)\$(?:,| and) \$b = (\d+)\$')
COMB = re.compile(r'(?<![\w(])(\d+)\((-?\d+)\) \+ (\d+)\((-?\d+)\) = (-?\d+)(?![\d(])')
XYA = re.compile(r'(?<![\w\\])x = (?:[a-z] = )?(-?\d+)(?:,\\ |\$ and \$|\$, \$|, )y = ([^$]*?)\$')
XYS = re.compile(r'\(X, Y\) = \((-?\d+), (-?\d+)\)')
GENX = re.compile(r'(?<![\w\\])x (?:&amp;)?= (-?\d+) ([+-]) (\d*)t')
GENY = re.compile(r'(?<![\w\\])y (?:&amp;)?= (-?\d+) ([+-]) (\d*)t')
PAIR = re.compile(r'(?<![\w)\]}])\((-?\d+), (-?\d+)\)')
TRIPLE = re.compile(r'(?<![\w)\]}])\((-?\d+), (-?\d+), (-?\d+)\)')
SOLV = re.compile(r'(?<![\w.])(-?\d+)x \+ (\d+)y = (-?\d+)\$,? (?:still )?(?:has|have) (no |none|a |an |integer |solutions)')
GIVES = re.compile(r'\((-?\d+), (-?\d+)\)\$[^.]*?gives? \$(-?\d+)\$')
NOT_A_SOLUTION = {
    ('qb q1', (2, -5)), ('qb q1', (5, -2)), ('qb q1', (-2, 7)),      # the three distractors, each printed with the value it gives
    ('tabs_a.html [Follow the inductive step', (105, 42)),            # the smaller pair of the algorithm, not a pair of coefficients
}
# "x = , y = " printed with letters around it (no numbers to test against)
ACCEPT_UNCHECKED = {
    ('tabs_a.html [The theorem', (0, 1)), ('flashcard 17', (0, 1)),   # base case of Proof 1: a(0) + b(1) = b, for any a and b
}
eq_checks, eq_unchecked, VERIFIED = 0, [], {}
def unit_checks(label, text, ab=None):
    global eq_checks
    ev = []
    for name, rx in (('eq', EQN), ('weak', WEAK), ('xy', XYA), ('sol', XYS), ('gx', GENX), ('gy', GENY), ('pair', PAIR), ('gives', GIVES), ('triple', TRIPLE), ('solv', SOLV)):
        ev += [(m.start(), name, m) for m in rx.finditer(text)]
    ev.sort(key=lambda e: (e[0], e[1] not in ('eq', 'weak')))
    ctx_now, strong, pend = None, False, None                # ctx_now = [A, B, set of targets]
    ver = VERIFIED.setdefault(label, set())                  # numbers that took part in a check that passed (used in section 9)
    # When a pair is printed before any equation or pair of numbers, the first one printed later in the unit is used,
    # and failing that the first combination A(p) + B(q) = C printed in the unit (the scanner has checked its arithmetic).
    later = [e for e in ev if e[1] in ('eq', 'weak')]
    fallback = None
    later = [e for e in later if e[1] == 'eq' or e[2].group(3) or min(int(e[2].group(1)), int(e[2].group(2))) >= 3]
    if later:
        mm = later[0][2]
        fallback = [int(mm.group(1)), int(mm.group(2)), set()] if later[0][1] == 'eq' else [int(mm.group(1) or mm.group(3)), int(mm.group(2) or mm.group(4)), set()]
    else:
        cm = COMB.search(text)
        if cm:
            fallback = [int(cm.group(1)), int(cm.group(3)), set()]
    combos = [(int(c[0]), int(c[2]), int(c[4])) for c in COMB.findall(text)]
    def listed(S, p, q):   # (uses the label)
        return any(label.startswith(k) and pq == (p, q) for k, pq in S)
    def solves(p, q, what, bezout_ok):
        global eq_checks
        ctx = ctx_now or fallback
        if listed(NOT_A_SOLUTION, p, q):
            eq_checks += 1
            A(ctx is not None and ctx[0] * p + ctx[1] * q not in ctx[2] | {g(ctx[0], ctx[1])}, '%s: (%d, %d) is listed as not a solution, but it is one' % (label, p, q)); return
        if listed(ACCEPT_UNCHECKED, p, q):
            return
        if ctx is None:
            eq_unchecked.append('%s: %s (%d, %d) has no equation or pair of numbers in its unit' % (label, what, p, q))
            return
        targets = set(ctx[2]) | {c for (a_, b_, c) in combos if [a_, b_] == ctx[:2]}
        if bezout_ok or not targets:
            targets.add(g(ctx[0], ctx[1]))
        eq_checks += 1
        A(ctx[0] * p + ctx[1] * q in targets, '%s: %s (%d, %d) gives %d, not a target of %dx + %dy (%s)' % (label, what, p, q, ctx[0] * p + ctx[1] * q, ctx[0], ctx[1], sorted(targets)))
        if ctx[0] * p + ctx[1] * q in targets:
            ver.update(abs(v) for v in (ctx[0], ctx[1], p, q, ctx[0] * p + ctx[1] * q))
    for pos, name, m in ev:
        if name == 'eq':
            a, b = int(m.group(1)), int(m.group(2))
            c = None if m.group(3) is None else (g(int(m.group(4)), int(m.group(5))) if m.group(4) else int(m.group(3)))
            if ctx_now is None or not strong or ctx_now[:2] != [a, b]:
                ctx_now = [a, b, set()]
            strong = True
            if c is not None:
                ctx_now[2].add(c)
        elif name == 'weak':
            wa, wb = int(m.group(1) or m.group(3)), int(m.group(2) or m.group(4))
            if not strong and (m.group(3) or min(wa, wb) >= 3):      # "rows $1$ and $2$" is not a pair of inputs
                ctx_now = [wa, wb, set()]
        elif name == 'xy':
            yv = val(m.group(2).split('=')[-1])
            if yv is None or yv.denominator != 1:
                continue                                   # y is given by a formula with letters
            solves(int(m.group(1)), int(yv), 'x = , y =', False)
        elif name == 'sol':
            solves(int(m.group(1)), int(m.group(2)), '(X, Y) =', False)
        elif name == 'gx':
            pend = m
        elif name == 'gy' and pend is not None:
            x0, sx = int(pend.group(1)), int(pend.group(2) + (pend.group(3) or '1'))
            y0, sy = int(m.group(1)), int(m.group(2) + (m.group(3) or '1'))
            pend = None
            solves(x0, y0, 'the general solution starts at', False)
            ctx = ctx_now or fallback
            if ctx:
                gg = g(ctx[0], ctx[1])
                eq_checks += 1
                if ctx[0] * sx + ctx[1] * sy == 0 and abs(sx) == ctx[1] // gg and abs(sy) == abs(ctx[0]) // gg:
                    ver.update((abs(sx), abs(sy)))
                A(ctx[0] * sx + ctx[1] * sy == 0 and abs(sx) == ctx[1] // gg and abs(sy) == abs(ctx[0]) // gg,
                  '%s: the steps %d and %d are not b/g and a/g in opposite directions for %dx + %dy' % (label, sx, sy, ctx[0], ctx[1]))
        elif name == 'gives':
            ctx = ctx_now or fallback
            eq_checks += 1
            if ctx is not None and ctx[0] * int(m.group(1)) + ctx[1] * int(m.group(2)) == int(m.group(3)):
                ver.update(abs(int(v)) for v in m.groups())
            A(ctx is not None and ctx[0] * int(m.group(1)) + ctx[1] * int(m.group(2)) == int(m.group(3)),
              '%s: the pair (%s, %s) does not give %s' % (label, m.group(1), m.group(2), m.group(3)))
        elif name == 'solv':
            a_, b_, c_ = int(m.group(1)), int(m.group(2)), int(m.group(3))
            want = m.group(4) not in ('no ', 'none')
            eq_checks += 1
            A((c_ % g(a_, b_) == 0) == want, '%s: %dx + %dy = %d is said to have %s' % (label, a_, b_, c_, 'a solution' if want else 'no solution'))
            if (c_ % g(a_, b_) == 0) == want:
                ver.update((abs(a_), b_, abs(c_)))
        elif name == 'triple':
            named = re.findall(r'\$a = (\d+)\$(?:,| and) \$b = (\d+)\$', text[:pos])
            ctx = ab or ([int(v) for v in named[-1]] if named else None) or ctx_now or fallback
            r_, x_, y_ = (int(v) for v in m.groups())
            if ctx is None:
                eq_unchecked.append('%s: the table row (%d, %d, %d) has no pair of numbers in its unit' % (label, r_, x_, y_)); continue
            eq_checks += 1
            if ctx[0] * x_ + ctx[1] * y_ == r_:
                ver.update(abs(v) for v in (r_, x_, y_, ctx[0], ctx[1]))
            A(ctx[0] * x_ + ctx[1] * y_ == r_, '%s: the table row (%d, %d, %d) is not a true equation for a = %d, b = %d' % (label, r_, x_, y_, ctx[0], ctx[1]))
        elif name == 'pair':
            before = text[max(0, pos - 12):pos]
            if re.search(r'\\gcd$|\(X, Y\) = $', before):
                continue
            solves(int(m.group(1)), int(m.group(2)), 'the pair', True)
UNIT_SPLIT = r'(?=<h3|<h4|<div class="(?:rule-ex|idea-box|warning-box|cs-row|card|technique-section|step-example)|<button class="example-toggle")'
def unit_label(src, u):
    return '%s [%s]' % (NAMES[id(src)], re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', u)).strip()[:60])
for src in (body_top, tabs_a, tabs_b):
    for u in re.split(UNIT_SPLIT, nosvg(src)):
        unit_checks(unit_label(src, u), u)
for ci, c in enumerate(fc.strip().split('\n---\n')):
    unit_checks('flashcard %d' % (ci + 1), c)
for qid, qs in quiz_text.items():
    for i, s in enumerate(qs):
        unit_checks('%s q%d' % (qid, i + 1), s)
for i, s in enumerate(drill_text):
    unit_checks('drill %d' % (i + 1), s, ab=[C.DRILL[i]['a'], C.DRILL[i]['b']] if C.DRILL[i]['kind'] == 'row' else None)
for u in eq_unchecked:
    A(False, u)
A(eq_checks >= 60, 'only %d pairs and solutions were tested against their equations (expected at least 60)' % eq_checks)

# ───────── 6. quiz keys: the option marked correct (opts[0]) is right, and every distractor is wrong ─────────
try:
    QA, QB = C.QUIZ['qa'], C.QUIZ['qb']
    def opt_xy(o):
        mm = re.fullmatch(r'\$x = (-?\d+)\$, \$y = (-?\d+)\$', o)
        return (int(mm.group(1)), int(mm.group(2))) if mm else None
    def opt_true(o):
        """An option that is one numeric statement: True or False."""
        st = [evaluate(s) for seg in re.findall(r'\$([^$]+)\$', o) for s in statements(seg)]
        return st[0] if len(st) == 1 else None
    def key(i, cond, what=''):
        A(cond, 'Quiz B %d key %s' % (i, what))
    prs = [opt_xy(o) for o in QB[0]['opts']]
    key(1, all(prs) and [252 * x + 105 * y == 21 for x, y in prs] == [True, False, False, False] and g(252, 105) == 21)
    key(1, [252 * x + 105 * y for x, y in prs[1:]] == [-21, 1050, 231] and (prs[2][1], prs[2][0]) == ext(252, 105)[1:], '(the values the explanation quotes)')
    cs = [int(re.fullmatch(r'\$6x \+ 15y = (\d+)\$', o).group(1)) for o in QB[1]['opts']]
    key(2, [c % g(6, 15) == 0 for c in cs] == [True, False, False, False] and 'only $%d$ is a multiple of $3$' % cs[0] in QB[1]['exp'])
    key(3, [opt_true(o) for o in QB[2]['opts']] == [True, False, False, False] and QB[2]['opts'][0] == '$21 = %d(105) - %d(252)$' % (ext(252, 105)[2], -ext(252, 105)[1]))
    T = table(240, 46)
    trs = [tuple(ints(o)) for o in QB[3]['opts']]
    key(4, trs[0] == T[3][1:] and all(t_ != T[3][1:] for t_ in trs[1:]) and len(set(trs)) == 4)
    key(4, '$(r, x, y) = (%d, %d, %d)$ and $(%d, %d, %d)$' % (T[1][1:] + T[2][1:]) in QB[3]['q'] and 'quotient in row $2$ is $%d$' % (T[1][1] // T[2][1]) in QB[3]['q']
        and '$a = 240$ and $b = 46$' in QB[3]['q'], '(the rows in the question)')
    r1, r2 = T[1][1:], T[2][1:]
    key(4, trs[1:] == [(r1[0] - 4 * r2[0], r1[1] - 4 * r2[1], r1[2] - 4 * abs(r2[2])), (r1[0] + 4 * r2[0], r1[1] + 4 * r2[1], r1[2] + 4 * r2[2]),
                       (T[0][1] - 4 * r2[0], T[0][2] - 4 * r2[1], T[0][3] - 4 * r2[2])], '(the three slips the explanation names)')
    T = table(60, 17)
    key(5, [opt_true(o) for o in QB[4]['opts']] == [True, False, False, False] and QB[4]['opts'][0] == '$60(%d) + 17(%d) = 1$' % T[-2][2:])
    key(5, '$(r, x, y) = (%d, %d, %d)$ and $(%d, %d, %d)$' % (T[-2][1:] + T[-1][1:]) in QB[4]['q'] and '$a = 60$ and $b = 17$' in QB[4]['q'], '(the rows in the question)')
    key(5, 'Swapping the coefficients gives $%d$, and dropping the minus sign gives $%d$' % (60 * T[-2][3] + 17 * T[-2][2], 60 * T[-2][2] + 17 * abs(T[-2][3])) in QB[4]['exp'], '(the values the explanation quotes)')
    prs = [opt_xy(o) for o in QB[5]['opts']]
    key(6, all(prs) and [252 * x + 105 * y == 84 for x, y in prs] == [True, False, False, False] and prs[0] == (4 * ext(252, 105)[1], 4 * ext(252, 105)[2]))
    def gen(o):
        mm = re.fullmatch(r'\$x = (-?\d+) ([+-]) (\d+)t\$, \$y = (-?\d+) ([+-]) (\d+)t\$', o)
        return int(mm.group(1)), int(mm.group(2) + mm.group(3)), int(mm.group(4)), int(mm.group(5) + mm.group(6))
    def all_solutions(a, b, c, x0, sx, y0, sy, box=40):
        """Does x = x0 + sx*t, y = y0 + sy*t give exactly the integer solutions of ax + by = c (compared inside a box)?"""
        want = {(x, y) for x in range(-box, box + 1) for y in range(-box, box + 1) if a * x + b * y == c}
        got = {(x0 + sx * t_, y0 + sy * t_) for t_ in range(-3 * box, 3 * box + 1)}
        return want == {s for s in got if abs(s[0]) <= box and abs(s[1]) <= box}
    gs = [gen(o) for o in QB[6]['opts']]
    key(7, [all_solutions(6, 15, 9, *g_) for g_ in gs] == [True, False, False, False])
    key(7, all(6 * (gs[1][0] + gs[1][1] * t_) + 15 * (gs[1][2] + gs[1][3] * t_) == 9 for t_ in range(-5, 6)) and all((gs[1][0] + gs[1][1] * t_, gs[1][2] + gs[1][3] * t_) != (-1, 1) for t_ in range(-50, 51)),
        '(steps of 15 and 6 give solutions but skip (-1, 1))')
    key(7, all(6 * (g_[0] + g_[1]) + 15 * (g_[2] + g_[3]) != 9 for g_ in gs[2:]), '(the other two formulas leave the line)')
    key(8, g(9, 4) == 1 and all((4 * c) % 9 != 0 or c % 9 == 0 for c in range(-200, 201)) and QB[7]['opts'][0].startswith('$9 \\mid c$')
        and (4 * 9) % 9 == 0 and 9 % 4 != 0 and 9 % 36 != 0 and not is_prime(9), '(Euclid\'s lemma with 9 and 4, and the value c = 9)')
    ns = [int(re.fullmatch(r'\$n = (\d+)\$', o).group(1)) for o in QB[8]['opts']]
    key(9, [(12 * n) % 35 == 1 for n in ns] == [True, False, False, False] and all(0 <= n <= 34 for n in ns) and 35 * (-1) + 12 * 3 == 1 and ns[1] == -1 % 35)
    ns = [int(o.strip('$')) for o in QB[9]['opts']]
    def buyable(n, a=6, b=15):
        return any((n - a * x) % b == 0 for x in range(0, n // a + 1))
    key(10, [buyable(n) for n in ns] == [True, False, False, False] and [n % 3 == 0 for n in ns] == [True, False, False, False])
    # Quiz A is conceptual; the numbers in its explanations are read by the scanner. Two facts it quotes are rebuilt here.
    A(min(252 * x + 105 * y for x in range(1, 30) for y in range(1, 30)) == 357 and 'would be at least $357$' in QA[2]['exp'], 'Quiz A 3: two positive coefficients give at least 357')
    A(QA[4]['opts'][0] == '$x = v$ and $y = u - qv$' and all(a * v + b * (u - (a // b) * v) == b * u + (a % b) * v for a in range(1, 30) for b in range(1, 30) for u in range(-3, 4) for v in range(-3, 4)),
      'Quiz A 5: the inductive step x = v, y = u - qv')
    A(all(any(a * (u if w == 0 else v if w == 1 else u - (a // b) * v) + b * (v - (a // b) * u if w == 0 else u + (a // b) * v if w == 1 else v) != b * u + (a % b) * v
              for a in range(2, 30) for b in range(2, 30) for u in range(-3, 4) for v in range(-3, 4)) for w in (0, 1, 2)), 'Quiz A 5: each distractor fails for some numbers')
except Exception as e_:
    A(False, 'the quiz key checks could not read the quiz (its format changed): %r' % (e_,))

# ───────── 7. theorems and stated facts, by brute force ─────────
# (These do not depend on the text of the sheet. NT3_FAST=1 skips them; the planted-error tests use that.)
if not os.environ.get('NT3_FAST'):
    bad = []
    for a in range(-30, 31):
        for b in range(-30, 31):
            if a == 0 and b == 0:
                continue
            gg = g(a, b)
            if any((a * x + b * y) % gg for x in range(-6, 7) for y in range(-6, 7)):
                bad.append(('Theorem 1', a, b))
    A(not bad, 'Theorem 1 by brute force: %s' % bad[:3])
    bad = []
    for a in range(-80, 81):
        for b in range(1, 81):
            gg, x, y = ext(a, b)
            if not (gg == g(a, b) and a * x + b * y == gg):
                bad.append(('Bezout, b > 0', a, b))
            if a * x + (-b) * (-y) != gg:                       # the case b < 0 of Proof 1: change the sign of y
                bad.append(('Bezout, b < 0', a, b))
    A(not bad, 'Theorem 2 (the construction of Proof 1) by brute force: %s' % bad[:3])
    A(all(a * (1 if a > 0 else -1) + 0 * 0 == abs(a) == g(a, 0) for a in range(-50, 51) if a), 'Theorem 2, the case b = 0')
    bad = []
    for a in range(1, 26):
        for b in range(1, 26):
            pos = [a * x + b * y for x in range(-30, 31) for y in range(-30, 31) if a * x + b * y > 0]
            if min(pos) != g(a, b) or {v for v in pos if v <= 60} != {v for v in range(1, 61) if v % g(a, b) == 0}:
                bad.append((a, b))
    A(not bad, 'the smallest positive combination is the GCD, and the combinations are exactly its multiples: %s' % bad[:3])
    bad, lame = [], 0
    for a in range(1, 400):
        for b in range(1, 400):
            T = table(a, b)
            gg = g(a, b)
            if any(a * x + b * y != r for (_, r, x, y) in T):
                bad.append(('row equation', a, b))
            if T[-2][1] != gg or (abs(T[-1][2]), abs(T[-1][3])) != (b // gg, a // gg) or T[-1][2] * T[-1][3] > 0:
                bad.append(('last two rows', a, b))
            if T[-2][1:] != ext(a, b):
                bad.append(('table and recursion agree', a, b))
            if a > b and not (2 * gg * abs(T[-2][2]) <= b and 2 * gg * abs(T[-2][3]) <= a):
                bad.append(('coefficient bound', a, b))
            if a >= b and len(euclid(a, b)) > 5 * len(str(b)):
                lame += 1
    A(not bad, 'Theorem 3, the zero row and the coefficient bound, for all pairs below 400: %s' % bad[:3])
    A(lame == 0, 'at most 5 lines per decimal digit of the smaller number, for all pairs below 400')
    bad = []
    for a in range(1, 13):
        for b in range(1, 13):
            gg = g(a, b)
            for c in range(-24, 25):
                sols = {(x, (c - a * x) // b) for x in range(-45, 46) if (c - a * x) % b == 0 and abs((c - a * x) // b) <= 45}
                if bool(sols) != (c % gg == 0):
                    bad.append(('Theorem 4', a, b, c))
                if sols:
                    x0, y0 = min(sols, key=lambda s: (abs(s[0]) + abs(s[1]), s))
                    fam = {(x0 + (b // gg) * t_, y0 - (a // gg) * t_) for t_ in range(-100, 101)}
                    if sols != {s for s in fam if abs(s[0]) <= 45 and abs(s[1]) <= 45}:
                        bad.append(('Theorem 6', a, b, c))
    A(not bad, 'Theorems 4 and 6 by brute force: %s' % bad[:3])
    bad = []
    for a in range(1, 41):
        for b in range(-40, 41):
            for c in range(-40, 41):
                if (b * c) % a == 0 and g(a, b) == 1 and c % a != 0:
                    bad.append(('Theorem 5', a, b, c))
                if is_prime(a) and (b * c) % a == 0 and b % a != 0 and c % a != 0:
                    bad.append(('prime version', a, b, c))
                if a > 0 and b > 0 and c % a == 0 and c % b == 0 and g(a, b) == 1 and c % (a * b) != 0:
                    bad.append(('example 10', a, b, c))
    A(not bad, 'Euclid\'s lemma, its prime version and example 10 by brute force: %s' % bad[:3])
    def prime_factorizations(n, least=2):
        """How many ways n can be written as a product of primes in nondecreasing order."""
        if n == 1:
            return 1
        return sum(prime_factorizations(n // p, p) for p in range(least, n + 1) if n % p == 0 and is_prime(p))
    A(all(prime_factorizations(n) == 1 for n in range(2, 1500)), 'Theorem 7: one prime factorization for every n below 1500')
    A(all(g(a // g(a, b), b // g(a, b)) == 1 for a in range(1, 120) for b in range(1, 120)), 'gcd(a/g, b/g) = 1')
    A(all(g(a, b) % d == 0 for a in range(1, 80) for b in range(1, 80) for d in divisors(a) if b % d == 0), 'a common divisor divides the GCD')
    A(all(g(n, n + 1) == 1 and g(2 * n + 1, 3 * n + 1) == 1 and n * (-1) + (n + 1) * 1 == 1 and 3 * (2 * n + 1) - 2 * (3 * n + 1) == 1 for n in range(1, 3000)), 'example 9')
    A(all((a * ext(a, n)[1]) % n == 1 % n and (a * (ext(a, n)[1] % n)) % n == 1 % n for n in range(2, 120) for a in range(1, n) if g(a, n) == 1), 'a Bezout coefficient of a is an inverse of a modulo n')
    A(12 % 4 == 0 and 12 % 6 == 0 and 12 % 24 != 0 and g(4, 6) == 2, 'non-example for example 10: 4 and 6 divide 12, 24 does not')

# ───────── 8. cheat-sheet figures: every label that contains a digit, figure by figure and in order, rebuilt from the numbers ─────────
def mn(v):
    return '−%d' % -v if v < 0 else str(v)          # figures print a real minus sign
def pr(x, y):
    return '(%s, %s)' % (mn(x), mn(y))
g6, x6, y6 = ext(6, 15)
gm, xm, ym = ext(252, 105)
TM, EM = table(252, 105), euclid(252, 105)
(_, ra, xa, ya), (_, rb, xb, yb), (_, rc, xc, yc) = TM[0], TM[1], TM[2]
q1m = ra // rb
g17, y17, x17 = ext(60, 17)                           # 60(y17) + 17(x17) = 1
inv17 = x17 % 60
A((g6, x6, y6) == (3, -2, 1) and (gm, xm, ym) == (21, -2, 5) and (g17, x17, y17) == (1, -7, 2) and inv17 == 53, 'the running examples: 6 and 15, 252 and 105, 17 and 60')
A(15 - 2 * 6 == g6 and 4 % g6 != 0 and 63 % gm == 0 and 50 % gm != 0 and (3 * 10) % 5 == 0 and g(5, 3) == 1 and 10 % 5 == 0
  and (4 * 9) % 6 == 0 and 4 % 6 != 0 and 9 % 6 != 0 and g(6, 4) == 2 and 17 * inv17 == 901 == 15 * 60 + 1 and (17 * x17) % 60 == 1, 'facts the figures state in words')
exp_fig = [
    ['6(%s) + 15(%s) = %d' % (mn(x6), mn(y6), g6), '15'] + ['6'] * (-x6) + [str(g6), 'one 15, take away two 6s:', '%d is left' % g6],
    ['values of 6x + 15y'] + [str(n_) for n_ in range(13)] + ['only multiples of %d = gcd(6, 15)' % g6, '6x + 15y = 4', '%d does not divide 4' % g6],
    ['252(%s) + 105(%s) = %d' % (mn(xm), mn(ym), gm), '%s + %s = %d' % (mn(252 * xm), mn(105 * ym), gm), 'gcd(252, 105) = %d' % gm],
    ['252x + 105y reaches'] + [mn(gm * k_) for k_ in range(-1, 5)] + ['exactly the multiples of %d' % gm, 'c = 63', 'yes: 63 = %d·%d' % (63 // gm, gm), 'c = 50', 'no: %d ∤ 50' % gm],
    ['%d = %d − %d·%d' % (EM[1][3], EM[1][0], EM[1][2], EM[1][1]), 'replace %d' % EM[0][3],
     '= %d − %d·(%d − %d·%d)' % (EM[1][0], EM[1][2], EM[0][0], EM[0][2], EM[0][1]), '= %d·105 − %d·252' % (ym, -xm), 'x = %s,  y = %s' % (mn(xm), mn(ym))],
    [s_ for (k_, r_, x_, y_) in TM for s_ in ([str(TM[k_ - 1][1] // r_)] if k_ >= 1 and r_ else []) + [str(r_), mn(x_), mn(y_)]]
        + ['the row above the 0:', '252(%s) + 105(%s) = %d' % (mn(xm), mn(ym), gm)],
    [s_ for (k_, r_, x_, y_) in TM[:3] for s_ in (str(r_), mn(x_), mn(y_))] + ['q = %d' % q1m, '%d = %d − %d·%d' % (rc, ra, q1m, rb),
     '%s = %s − %d·%s,   %s = %s − %d·%s' % (mn(xc), mn(xa), q1m, mn(xb), mn(yc), mn(ya), q1m, mn(yb))],
    ['252(%s) + 105(%s)' % (mn(xm), mn(ym)), '= %s + %s' % (mn(252 * xm), mn(105 * ym)), '= %d ✓' % gm, 'at most 5 lines per digit'],
    ['252x + 105y = 63', '63 = %d·%d and %d = gcd(252, 105)' % (63 // gm, gm, gm), pr(xm, ym), '× %d' % (63 // gm), pr(3 * xm, 3 * ym), '252(%s) + 105(%s) = 63' % (mn(3 * xm), mn(3 * ym))],
    ['252x + 105y = %d' % gm] + [pr(xm + (105 // gm) * t_, ym - (252 // gm) * t_) for t_ in (-1, 0, 1, 2)]
        + ['each step: x + %d,  y − %d' % (105 // gm, 252 // gm), '%d = 105 ÷ %d and %d = 252 ÷ %d' % (105 // gm, gm, 252 // gm, gm), 'x = %s + %dt' % (mn(xm), 105 // gm), 'y = %d − %dt' % (ym, 252 // gm)],
    ['a | bc  and  gcd(a, b) = 1', '5 | 3·10 and gcd(5, 3) = 1', 'so 5 | 10', '6 | 4·9, but 6 ∤ 4 and 6 ∤ 9', 'gcd(6, 4) = 2, so the lemma'],
    ['17(%s) + 60(%s) = 1' % (mn(x17), mn(y17)), 'so 17·(%s) leaves remainder 1' % mn(x17), 'when it is divided by 60', '%s + 60 = %d' % (mn(x17), inv17),
     '17·%d = %d = %d·60 + 1' % (inv17, 17 * inv17, 17 * inv17 // 60), '%d undoes multiplying by 17, modulo 60' % inv17],
]
figs = re.findall(r'<svg.*?</svg>', body_top, flags=re.S)
A(len(figs) == 12 and all('<text' not in s_ for s_ in (tabs_a, tabs_b, practice)), 'twelve figures, all in the cheat sheet')
for fi, (fig, want) in enumerate(zip(figs, exp_fig)):
    got = [_html.unescape(re.sub(r'<[^>]+>', '', t_)).strip() for t_ in re.findall(r'<text[^>]*>(.*?)</text>', fig, flags=re.S)]
    got = [t_ for t_ in got if re.search(r'\d', t_)]
    A(len(got) == len(want), 'figure %d: %d labels with numbers printed, %d expected' % (fi + 1, len(got), len(want)))
    for x_, y_ in zip(got, want):
        A(x_ == y_, 'figure %d: a label reads "%s", expected "%s"' % (fi + 1, x_, y_))
# figure 2 colours the multiples of 3, and figure 10 the known pair
boxes = re.findall(r'<rect[^>]*fill="([^"]+)"[^>]*/><text[^>]*>(\d+)</text>', figs[1])
A(len(boxes) == 13 and len({f_ for f_, n_ in boxes if int(n_) % g6 == 0}) == 1 and {f_ for f_, n_ in boxes if int(n_) % g6 == 0}.isdisjoint({f_ for f_, n_ in boxes if int(n_) % g6}),
  'figure 2: the multiples of 3, and only they, share the highlight colour')

# ───────── 9. every number that is only mentioned is supported by a statement that was checked ─────────
# A bare number ($21$), a named value ($q = 2$), an equation with letters ($252x + 105y = 63$) and a pair or row of
# numbers cannot be true or false on their own. Inside one unit of text, each number of 2 or more in such a mention has
# to appear in a statement of the same unit that the scanner evaluated, or in a printed table of that unit. A number
# that fails this is a slip, or belongs on the reviewed list below with the unit it is in.
SUPPORT_OK = set()
appjs = rd('app.js')
def tie(unit, nums, src, text, cond=True):
    """A sentence rebuilt from computed values has to be printed as written; its numbers then count as supported in that unit."""
    A(cond and text in src, 'expected text not found (or its condition is false): ' + text)
    SUPPORT_OK.update((unit, n_) for n_ in nums)
def rng(i, lo, hi):
    return re.search(r'id="%s" min="%d" max="%d"' % (i, lo, hi), tabs_a + tabs_b) is not None
T240, E240 = table(240, 46), euclid(240, 46)
tie('body_top.html [Every combination', [3], body_top, 'So $6x + 15y$ is always a multiple of $%d$, and $6x + 15y = 4$ has no integer solution' % g(6, 15), 4 % g(6, 15) != 0)
# the ranges the widget notes quote are the ranges of the inputs
tie('tabs_a.html [Combination explorer', [40], tabs_a, 'Whole numbers from $1$ to $40$ work for $a$ and $b$', rng('cb-a', 1, 40) and rng('cb-b', 1, 40) and "readInt('cb-a', 1, 40" in appjs and "readInt('cb-b', 1, 40" in appjs)
tie('tabs_a.html [Down the algorithm', [999], tabs_a, 'Whole numbers from $1$ to $999$ work here', rng('lad-a', 1, 999) and rng('lad-b', 1, 999) and "readInt('lad-a', 1, 999" in appjs and "readInt('lad-b', 1, 999" in appjs)
tie('tabs_b.html [The extended Euclidean table', [9999], tabs_b, 'Whole numbers from $1$ to $9999$ work here', rng('xt-a', 1, 9999) and rng('xt-b', 1, 9999) and "readInt('xt-a', 1, 9999" in appjs and "readInt('xt-b', 1, 9999" in appjs)
tie('tabs_b.html [Solution explorer', [300, 999], tabs_b, 'Whole numbers from $1$ to $300$ work for $a$ and $b$, and from $-999$ to $999$ for $c$',
    rng('se-a', 1, 300) and rng('se-b', 1, 300) and rng('se-c', -999, 999) and "readInt('se-a', 1, 300" in appjs and "readInt('se-c', -999, 999" in appjs)
tie('practice.html [Quick practice', [100], practice, 'Each question gives two numbers below $100$ and their GCD as the target', 'top = Math.floor(99 / g)' in appjs and 'qp.a = g * Math.max(m, n)' in appjs)
# tab 4, common mistakes: the pair that steps of b and a skip has to be a solution, and one those steps do not reach
_m = re.search(r'For \$252x \+ 105y = 21\$ they skip \$\((-?\d+), (-?\d+)\)\$', tabs_b)
A(_m is not None and 252 * int(_m.group(1)) + 105 * int(_m.group(2)) == 21 and (int(_m.group(1)) - ext(252, 105)[1]) % 105 != 0
  and (int(_m.group(1)) - ext(252, 105)[1]) % (105 // 21) == 0, 'tab 4: the pair that steps of b and a skip is a solution those steps do not reach')
# tab 1
tie('tabs_a.html [Example $\\gcd(6, 15) = 3$', [7], tabs_a, '$\\gcd(4, 6) = 2$, so $4x + 6y$ is always even. It never equals $7$', g(4, 6) == 2 and 7 % 2 == 1)
m5, m3 = [5 * k_ for k_ in range(1, 5)], [3 * k_ for k_ in range(1, 5)]
tie('tabs_a.html [Worked example Given $a = 5$ and $b = 3$', m5 + m3 + [252, 105], tabs_a,
    '<strong>Multiples of 5:</strong> $%s$. <strong>Multiples of 3:</strong> $%s$.' % (', '.join(map(str, m5)), ', '.join(map(str, m3))),
    6 in m3 and 5 in m5 and 10 in m5 and 9 in m3 and 'For $252$ and $105$ the search is already slow' in tabs_a)
# tab 2
tie('tabs_a.html [&#9654; Show Proof 2', [5], tabs_a, 'the smallest element of $\\{12, 5, 40, 9\\}$ is $%d$' % min(12, 5, 40, 9))
pos6 = sorted({6 * x + 15 * y for x in range(-20, 21) for y in range(-20, 21) if 6 * x + 15 * y > 0})[:4]
tie('tabs_a.html [Two facts that come with the theorem', pos6 + [6, 15], tabs_a, 'the positive values of $6x + 15y$ are $%s, \\ldots$, and the smallest is $%d$' % (', '.join(map(str, pos6)), pos6[0]), pos6[0] == g(6, 15))
# tab 3
tie('tabs_b.html [A longer run', [92], tabs_b, 'writing $2(46)$ as $%d$' % (2 * 46))
tie('tabs_b.html [A negative input', [10], tabs_b, 'For $240$ and $46$ that allows up to $%d$ lines, and the run took $%d$' % (5 * len('46'), len(E240)))
tie('tabs_b.html [Common mistakes and what to check Multiplying', [84, 42, 2], tabs_b, 'Keep $2(42)$ as it is. Writing $%d$ hides the $42$ that the next step replaces' % (2 * 42),
    'In $105 - 2(252 - 2 \\cdot 105)$ the $-2$ multiplies both terms of the bracket, which gives $-2(252) + 4(105)$' in tabs_b and -2 * 252 + 4 * 105 == -2 * (252 - 2 * 105))
# tab 4
tie('tabs_b.html [Worked example Given $a = 252$, $b = 105$', [5], tabs_b, '$a = 252$, $b = 105$, so $g = %d$, and the pair $u = %d$, $v = %d$ from tab 3' % ext(252, 105))
rows_t = re.findall(r'<tr><td>\$(-?\d+)\$</td><td>\$(-?\d+)\$</td><td>\$(-?\d+)\$</td><td>\$(-?\d+) ([+-]) (\d+) = 21\$</td></tr>', tabs_b)
A([int(r_[0]) for r_ in rows_t] == [-1, 0, 1, 2] and '<th>$t$</th><th>$x = -2 + 5t$</th><th>$y = 5 - 12t$</th><th>Check: $252x + 105y$</th>' in tabs_b, 'tab 4: the table of solutions has rows t = -1, 0, 1, 2')
for t_, x_, y_, p1, sg, p2 in rows_t:
    A(int(x_) == -2 + 5 * int(t_) and int(y_) == 5 - 12 * int(t_) and int(p1) == 252 * int(x_) and int(sg + p2) == 105 * int(y_), 'tab 4: the table of solutions, row t = ' + t_)
SUPPORT_OK.update(('tabs_b.html [Worked example Given $252x + 105y = 21$', abs(int(v))) for r_ in rows_t for v in r_[:3])
tie('tabs_b.html [Example 5', [59], tabs_b, 'find a whole number $n$ between $0$ and $%d$ with $17n \\equiv 1 \\pmod{60}$' % (60 - 1))
tie('tabs_b.html [Example 8', [10, 6], tabs_b, 'Two fills of the $5$-litre jug bring in $%d$ litres, two emptyings of the $3$-litre jug remove $%d$, and $%d$ litres are left' % (5 * 2, 3 * 2, 5 * 2 - 3 * 2))
tie('tabs_b.html [Example 9', [3, 2, 4], tabs_b, 'choose coefficients that cancel the $n$ terms. Take $3$ and $-2$.', 3 * 2 - 2 * 3 == 0 and '<li>$3(2n + 1) - 2(3n + 1) = 6n + 3 - 6n - 2 = 1$.</li>' in tabs_b and 'With $n = 4$ it is $\\frac{%d}{%d}$' % (2 * 4 + 1, 3 * 4 + 1) in tabs_b and g(9, 13) == 1)
# flashcards (numbered as in fc_data.txt)
fcards = fc.strip().split('\n---\n')
def fc_tie(n_, nums, text, cond=True):
    A(cond and text in fcards[n_ - 1], 'flashcard %d: expected text not found (or its condition is false): %s' % (n_, text))
    SUPPORT_OK.update(('flashcard %d' % n_, v) for v in nums)
fc_tie(7, [7], 'the multiples of $\\gcd(4, 6) = 2$. It never equals $7$', 7 % g(4, 6) != 0)
fc_tie(28, [84, 42], 'If $2(42)$ becomes $%d$, the $42$ that the next step replaces is gone' % (2 * 42))
fc_tie(34, [2], 'For $240$ and $46$, rows $0$ and $1$ give row $2$. What is it? ||| <strong>$(r, x, y) = (%d, %d, %d)$.</strong> The quotient is $%d$' % (T240[2][1:] + (240 // 46,)))
fc_tie(37, [5], 'at most $5$ for each decimal digit of the smaller number')            # Lame's bound, stated in Sheet 2 (checked by brute force in section 7)
ts = [t_ for t_ in range(-200, 201) if 300 + 7 * t_ >= 0 and -500 - 12 * t_ >= 0]
fc_tie(59, [42], '<strong>$x = %d$, $y = %d$.</strong> All solutions are $x = 300 + 7t$ and $y = -500 - 12t$, and only $t = %d$ keeps both from going negative' % (300 + 7 * ts[0], -500 - 12 * ts[0], ts[0]), len(ts) == 1)
# quizzes and drill
tie('qa q2', [3], QA[1]['exp'], 'The other statements fail for $6$ and $15$, where $g = %d$' % g(6, 15), 3 % 21 != 0 and -6 < 3)
tie('qa q9', [3], QA[8]['exp'], 'For $6$ and $15$ the GCD is $%d$' % g(6, 15), 16 > 15 and 3 % 1 == 0)
SUPPORT_OK.update({('qb q4', 2), ('qb q4', 3), ('qb q5', 386), ('qb q5', 239), ('drill 16', 59)})      # tied by the Quiz B 4 and 5 keys and by the drill check
MENTION = re.compile(r'-?\d+|[A-Za-z](?:_\{?\w+\}?)? = -?\d+|-?\d+x \+ \d+y(?: = (?:-?\d+|GCD\[\d+\|\d+\]))?')      # tuples are tested in section 5
unsupported, mentions = [], 0
def support(label, text):
    global mentions
    known, weak = set(VERIFIED.get(label, ())), []
    for tb in re.findall(r'<table class="rep xt">.*?</table>', text, flags=re.S):
        known |= {abs(v) for v in ints(tb)}
    text = re.sub(r'<table class="rep xt">.*?</table>', ' ', text, flags=re.S)
    for seg in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S):
        for stmt in statements(seg[0] or seg[1]):
            if not re.search(r'\d', stmt):
                continue
            nums = {int(v) for v in re.findall(r'\d+', re.sub(r'_\{[^}]*\}|_\d', '', stmt))}
            if evaluate(stmt):
                known |= nums
            elif MENTION.fullmatch(stmt):
                weak.append((stmt, nums))
    for stmt, nums in weak:
        for n_ in sorted(nums):
            if n_ < 2:
                continue
            mentions += 1
            if n_ not in known and not any(label.startswith(k) and v == n_ for k, v in SUPPORT_OK):
                unsupported.append((label, n_, stmt))
for src in (body_top, tabs_a, tabs_b, practice):
    for u in re.split(UNIT_SPLIT, nosvg(src)):
        support(unit_label(src, u), u)
for ci, c in enumerate(fc.strip().split('\n---\n')):
    support('flashcard %d' % (ci + 1), c)
for qid, qs in quiz_text.items():
    for i, s in enumerate(qs):
        support('%s q%d' % (qid, i + 1), s)
for i, s in enumerate(drill_text):
    support('drill %d' % (i + 1), s)
for label, n_, stmt in unsupported:
    A(False, '%s: the number %d in $%s$ appears in no checked statement of its unit' % (label, n_, stmt))
if '--leftover' in sys.argv:
    for label, n_, stmt in unsupported:
        print('UNSUP %s | %d | %s' % (label[:58], n_, stmt))

# ───────── 10. cross-references ─────────
allsrc = [('body_top.html', body_top), ('tabs_a.html', tabs_a), ('tabs_b.html', tabs_b), ('practice.html', practice), ('fc_data.txt', fc), ('content_data.py', cdata)]
for name, s in allsrc:
    for mm in re.finditer(r"goTab\('t(\d)'\)[^>]*>([^<]*)<", s):
        A(('tab ' + mm.group(1)) in mm.group(2) or not re.search(r'tab \d', mm.group(2)), '%s: a link to tab %s is labelled "%s"' % (name, mm.group(1), mm.group(2)))
    plain_ = re.sub(r'<[^>]+>', ' ', nosvg(s))
    for mm in re.finditer(r'\b[Tt]abs? (\d+)', plain_):
        A(1 <= int(mm.group(1)) <= 5, '%s: reference to tab %s' % (name, mm.group(1)))
    for mm in re.finditer(r'\bSheets? (\d+)', plain_):
        A(1 <= int(mm.group(1)) <= 10, '%s: reference to Sheet %s' % (name, mm.group(1)))
    for mm in re.finditer(r'(Sheet 2, )?Theorems? (\d+)', plain_):
        A(1 <= int(mm.group(2)) <= (6 if mm.group(1) else 7), '%s: reference to %sTheorem %s' % (name, mm.group(1) or '', mm.group(2)))
    for mm in re.finditer(r'\bfact (\d+)', plain_):
        A(1 <= int(mm.group(1)) <= 4, '%s: reference to fact %s' % (name, mm.group(1)))
    for mm in re.finditer(r'\bExamples? (\d+)', plain_):
        A(1 <= int(mm.group(1)) <= 10, '%s: reference to Example %s' % (name, mm.group(1)))
A('SHEET 3 OF 10</div>' in body_top and [int(x) for x in re.findall(r'<span class="rm-chip[^"]*"><b>(\d+)</b>', body_top)] == list(range(1, 11))
  and '<span class="rm-chip here"><b>3</b>B&eacute;zout' in body_top and '<b>4</b>Primes</span>' in body_top, 'the header says Sheet 3 of 10 and the roadmap has chips 1 to 10, with Sheet 3 marked')
A('<strong>Sheet 4: Primes and Unique Factorization.</strong>' in practice and '<strong>Sheet 5: Modular Inverses and Prime Moduli.</strong>' in practice, 'the next two sheets are named in "What comes next"')
thm = [(int(n_), title.strip()) for n_, title in re.findall(r'Theorem (\d): ([^<(]+)', tabs_a + tabs_b) ]
A([n_ for n_, _ in thm if True][:0] == [] and sorted(set(n_ for n_, _ in thm)) == list(range(1, 8)), 'Theorems 1 to 7 each have a heading: %s' % thm)

# ───────── 11. reviewed numbers: nothing with a number in it changes without a new reading ─────────
# Sections 1 to 10 test what can be computed. What is left (a general statement such as m >= 1, a number in running text,
# a quiz distractor) was read by a person. This section records, unit by unit, a fingerprint of every statement and
# every plain-text number, in reviewed_numbers.txt. If a unit's fingerprint changes, the check fails and names the unit:
# reread it, then run "python3 -B verify.py --pin" to record the new state. NT3_NO_PINS=1 skips this section
# (the planted-error tests use that to measure what sections 1 to 10 catch on their own).
import hashlib
def unit_tokens(text):
    text = nosvg(text)
    toks = [s for seg in re.findall(r'\$\$(.+?)\$\$|\$([^$]+?)\$', text, flags=re.S) for s in statements(seg[0] or seg[1]) if re.search(r'\d', s)]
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
    pin('proof builder: ' + p_['title'], p_['claim'] + ' ' + ' '.join(s[0] + ' ' + s[1] for s in p_['steps']))
pin('drill hints', ' '.join('%s: %s' % kv for kv in sorted(C.DRILL_HINT.items())))
pin('checklist', ' '.join(' '.join(x for x in c if isinstance(x, str)) for c in C.CHECKLIST))
now = {label: hashlib.sha1('\n'.join(toks).encode('utf-8')).hexdigest()[:12] for label, toks in pin_units.items() if toks}
PIN_FILE = os.path.join(HERE, 'reviewed_numbers.txt')
if '--pin' in sys.argv:
    with open(PIN_FILE, 'w', encoding='utf-8') as f:
        f.write(''.join('%s\t%s\n' % (h, label) for label, h in now.items()))
    print('recorded %d units in reviewed_numbers.txt' % len(now))
elif not os.environ.get('NT3_NO_PINS'):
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
if fails:
    print('FAILED: %d' % len(fails))
    for f_ in fails:
        print('  -', f_)
    sys.exit(1)
print('all checks passed')
