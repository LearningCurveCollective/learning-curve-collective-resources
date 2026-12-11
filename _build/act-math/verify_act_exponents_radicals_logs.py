#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Exponents, Radicals and Logarithms.

Usage:
    python3 verify_act_exponents_radicals_logs.py        (add -v to list every equality that was recomputed)

It imports build_act_exponents_radicals_logs.py (same folder) and checks, with sympy:
  1. every formula on the sheet that states an equality between numbers or expressions
     (rules, worked steps, explanations, solutions, common mistakes);
  2. every answer key, recomputed from the question itself, and every answer choice (four different choices,
     only one of them equal to the recomputed answer, and each distractor against the mistake the sheet names);
  3. every typed answer, through a Python copy of the sheet's grader, with several ways of typing it;
  4. the figures: plotted points against the curves, labels against the numbers in the questions, and labels
     that would sit on a curve, on an axis or on each other;
  5. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import math, os, random, re, sys
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_exponents_radicals_logs as B

FAIL = []
N = [0]


def ok(label, cond, extra=''):
    N[0] += 1
    if not cond:
        FAIL.append(label)
        print('FAIL', label, extra)


# ───────────────────────── TeX to sympy ─────────────────────────
TR = standard_transformations + (implicit_multiplication_application, rationalize)
LETTERS = {c: sp.Symbol(c, positive=True) for c in 'abcdhkmnpqrtxyNPV'}      # N, P and V are the names of models
XR = sp.Symbol('x', real=True)                 # for equations whose results can be negative
R = sp.Rational


def LOG(arg, base=10):
    return sp.log(arg) / sp.log(base)


def balanced(t, k, open_='{', close='}'):
    """t[k] is an opening bracket; returns the index just past its partner."""
    assert t[k] == open_, (t, k)
    depth, j = 1, k + 1
    while depth:
        depth += {open_: 1, close: -1}.get(t[j], 0)
        j += 1
    return j


class Skip(Exception):
    pass


def to_obj(tex, env=None):
    """One side of a formula as a sympy expression."""
    t = tex.replace('{,}', '').replace(r'\$', '').replace('&nbsp;', ' ').replace(r'\ ', ' ').replace(r'\,', ' ')
    t = t.replace(r'\left', '').replace(r'\right', '').replace(r'\cdot', '*').replace(r'\times', '*').replace(r'\div', '/')
    t = t.replace(r'\tfrac', r'\dfrac').replace(r'\frac', r'\dfrac')
    for bad in (r'\pm', r'\ldots', r'\cdots', r'\text', r'\approx', r'\neq', r'\leq', r'\geq', r'\%', r'\{', r'\}', '<', '>'):
        if bad in t:
            raise Skip(bad)
    # roots with an index, then square roots, then fractions (an inner command is converted on a later pass)
    while r'\sqrt[' in t:
        k = t.index(r'\sqrt[')
        e = t.index(']', k)
        j = balanced(t, e + 1)
        t = t[:k] + ' root((%s),(%s)) ' % (t[e + 2:j - 1], t[k + 6:e]) + t[j:]
    while r'\sqrt{' in t:
        k = t.index(r'\sqrt{')
        j = balanced(t, k + 5)
        t = t[:k] + ' sqrt(%s) ' % t[k + 6:j - 1] + t[j:]
    while r'\dfrac{' in t:
        k = t.index(r'\dfrac{')
        j = balanced(t, k + 6)
        e = balanced(t, j)
        t = t[:k] + '((%s)/(%s))' % (t[k + 7:j - 1], t[j + 1:e - 1]) + t[e:]
    t = t.replace('[', '(').replace(']', ')')
    # exponents
    while True:
        m = re.search(r'\^\{', t)
        if not m:
            break
        j = balanced(t, m.end() - 1)
        t = t[:m.start()] + '**(%s)' % t[m.end():j - 1] + t[j:]
    t = re.sub(r'\^(\w)', r'**\1', t)
    # logarithms, the rightmost first, so that a logarithm inside a logarithm is converted before the outside one
    while True:
        ms = list(re.finditer(r'\\(log|ln)(?:_\{([^{}]*)\}|_(\w))?\s*', t))
        if not ms:
            break
        m = ms[-1]
        base = m.group(2) or m.group(3) or ('E' if m.group(1) == 'ln' else '10')
        k = m.end()
        if k < len(t) and t[k] == '(':
            j = balanced(t, k, '(', ')')
        else:
            a = re.match(r'[0-9.]+|[a-zA-Z]', t[k:])
            if not a:
                raise Skip('logarithm without an argument: ' + t)
            j = k + a.end()
        if t[j:j + 3] == '**(':
            j = balanced(t, j + 2, '(', ')')
        elif t[j:j + 2] == '**':
            j += 2 + re.match(r'\w+', t[j + 2:]).end()
        before = t[:m.start()].rstrip()
        times = '*' if before and (before[-1].isalnum() or before[-1] == ')') else ''
        t = t[:m.start()] + ' %sLOG((%s),(%s)) ' % (times, t[k:j], base) + t[j:]
    # a number or a letter written against a root is a product
    t = re.sub(r'([0-9a-zA-Z)])\s*(sqrt|root)\(', r'\1*\2(', t)
    if '\\' in t or '{' in t or '_' in t:
        raise Skip('unparsed: ' + t)
    local = dict(LETTERS)
    local.update(sqrt=sp.sqrt, root=lambda a, n: sp.root(a, n), LOG=LOG, E=sp.E)
    local.update(env or {})
    t = re.sub(r'\s+', ' ', t).strip()
    if not t:
        raise Skip('empty')
    try:
        return parse_expr(t, local_dict=local, transformations=TR, evaluate=True)
    except Skip:
        raise
    except Exception as e:                                    # words inside a formula, and so on
        raise Skip('%s: %s' % (type(e).__name__, t))


def free(o):
    return o.free_symbols if hasattr(o, 'free_symbols') else set()


def same(a, b):
    """Equal as numbers; with letters, equal at several sample values (every letter gets a value above 1)."""
    d = sp.sympify(a) - sp.sympify(b)
    fs = sorted(d.free_symbols, key=str)
    if not fs:
        try:
            if sp.simplify(d) == 0:
                return True
        except Exception:
            pass
        return bool(abs(sp.N(d, 60)) < sp.Float('1e-45'))
    rnd = random.Random(7)
    for _ in range(6):
        pick = {s: R(rnd.randint(15, 97), rnd.randint(7, 13)) for s in fs}
        if not abs(sp.N(d.subs(pick), 50)) < sp.Float('1e-30'):
            return False
    return True


def formulas(s):
    return re.findall(B.FORMULA, s)


def split_top(tex, sep='='):
    """Split on = outside braces."""
    out, depth, cur = [], 0, ''
    for ch in tex:
        if ch == '{': depth += 1
        if ch == '}': depth -= 1
        if ch == sep and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
    out.append(cur)
    return out


CHECKED, EQUATIONS, SKIPPED, PROMPTS = [], [], [], []


def check_formulas(label, s):
    """Every formula in s that is a chain of equalities: all sides must be equal. A side with letters is checked as an
    identity; if it is not an identity it is an equation, which the reported values below must satisfy."""
    # a long chain is printed as two or three formulas so a phone can wrap it: "$A$ $= B$" is checked as "A = B"
    s = re.sub(r'\$(?:\s|<br>|<span class="nw">)*\$(?=\s*=)', ' ', s)
    for f in formulas(s):
        if '=' not in f:
            continue
        sides = split_top(f)
        if len(sides) >= 2 and not sides[-1].strip() and all(x_.strip() for x_ in sides[:-1]):
            PROMPTS.append((label, f))                               # a question that ends "... =" and waits for the answer
            continue
        if len(sides) < 2 or any(not x_.strip() for x_ in sides):
            SKIPPED.append((label, f, 'blank side'))
            continue
        try:
            objs = [to_obj(x) for x in sides]
        except Skip as e:
            SKIPPED.append((label, f, str(e)))
            continue
        if any(free(o) for o in objs):
            if all(same(objs[k], objs[k + 1]) for k in range(len(objs) - 1)):
                CHECKED.append((label, f)); ok('%s: identity %s' % (label, f), True)
            else:
                EQUATIONS.append((label, f))
                nums = [o for o in objs if not free(o)]              # the sides without letters must still agree
                if len(nums) >= 2:
                    CHECKED.append((label, f + '   (sides without letters)'))
                    ok('%s: %s (sides without letters)' % (label, f), all(same(nums[k], nums[k + 1]) for k in range(len(nums) - 1)), [str(o) for o in nums])
            continue
        good = all(same(objs[k], objs[k + 1]) for k in range(len(objs) - 1))
        CHECKED.append((label, f))
        ok('%s: %s' % (label, f), good, [str(o) for o in objs])


def has(label, s, *needles):
    s = re.sub(r'</?span[^>]*>', '', s)
    for n in needles:
        ok('%s: prints %s' % (label, n), n in s, n)


def approx(label, value, shown, places, s):
    """The rounded value is right, and it is printed."""
    ok('%s: %s rounds to %s' % (label, sp.N(value, 8), shown), round(float(value), places) == float(shown), float(value))
    ok('%s: prints %s' % (label, shown), re.search(r'(?<![\d.])%s(?![\d])' % re.escape(shown), s) is not None)


# ───────────────────────── a Python copy of the sheet's grader ─────────────────────────
def normalize_ans(s):
    s = re.sub(r'\s+', '', (s or '').strip())
    s = re.sub(r'^\+', '', s)
    s = re.sub(r'^\$', '', s).replace(',', '')
    for k, v in {'½': '1/2', '⅓': '1/3', '⅔': '2/3', '¼': '1/4', '¾': '3/4', '⅕': '1/5', '−': '-', '–': '-'}.items():
        s = s.replace(k, v)
    return s


def parse_val(s):
    s = normalize_ans(s)
    if s == '':
        return None
    m = re.match(r'^(-?\d+(?:\.\d+)?|-?\.\d+)/(-?\d+(?:\.\d+)?|-?\.\d+)$', s)
    if m:
        d = float(m.group(2))
        return None if d == 0 else float(m.group(1)) / d
    if not re.match(r'^-?(\d+(\.\d*)?|\.\d+)$', s):
        return None
    return float(s)


def answer_matches(raw, accept):
    val = normalize_ans(raw)
    if val in accept:
        return True
    num = parse_val(raw)
    if num is None:
        return False
    for a in accept:
        target = parse_val(a)
        if target is None:
            continue
        if abs(num - target) < 1e-9:
            return True
        if abs(num - target) < 0.0011 and '.' in val:
            return True
    return False


def typed(label, accept, value, good_forms, bad_forms):
    """The typed answer equals the recomputed value, the listed ways of typing it are accepted, and near misses are not."""
    got = parse_val(accept[0])
    ok('%s: key %s is the recomputed value' % (label, accept[0]), got is not None and abs(got - float(value)) < 1e-9, (got, value))
    for a in accept[1:]:
        v = parse_val(a)
        ok('%s: listed form %s is within rounding of the value' % (label, a), v is not None and abs(v - float(value)) < 0.006, (v, value))
    for g in list(accept) + list(good_forms):
        ok('%s: accepts "%s"' % (label, g), answer_matches(g, accept))
    for b in bad_forms:
        ok('%s: does not accept "%s"' % (label, b), not answer_matches(b, accept))


def mc(label, options, correct, value, n=4):
    """Four different choices; the keyed one equals the recomputed value and no other choice does."""
    ok('%s: %d choices' % (label, n), len(options) == n, len(options))
    objs = []
    for o in options:
        f = formulas(o)
        try:
            objs.append(to_obj(f[0]) if len(f) == 1 and o.strip() == '$' + f[0] + '$' else o)
        except Skip:
            objs.append(o)
    for a in range(len(objs)):
        for b in range(a + 1, len(objs)):
            both = not isinstance(objs[a], str) and not isinstance(objs[b], str)
            ok('%s: choices %s and %s differ' % (label, 'ABCD'[a], 'ABCD'[b]), (not same(objs[a], objs[b])) if both else str(objs[a]) != str(objs[b]))
    if value is not None:
        ok('%s: keyed choice %s equals the recomputed answer' % (label, 'ABCD'[correct]),
           not isinstance(objs[correct], str) and same(objs[correct], value), (objs[correct], value))
        for k, o in enumerate(objs):
            if k != correct and not isinstance(o, str):
                ok('%s: choice %s is not the answer' % (label, 'ABCD'[k]), not same(o, value))
    return objs


def sets(options):
    """Answer choices that are solution sets, as Python sets of numbers."""
    out = []
    for o in options:
        inner = re.search(r'\\\{(.*)\\\}', o.replace(r'\left', '').replace(r'\right', '')).group(1)
        out.append({to_obj(p) for p in inner.split(',')})
    return out


def real_solutions(lhs, rhs, candidates):
    """The candidates that satisfy lhs = rhs in the real numbers (a square root is the principal root, and a logarithm
    needs a positive argument)."""
    good = set()
    for c in candidates:
        try:
            l, r = sp.N(lhs.subs(XR, c), 30), sp.N(rhs.subs(XR, c), 30)
        except Exception:
            continue
        if l.is_real and r.is_real and abs(l - r) < sp.Float('1e-20'):
            good.add(sp.nsimplify(c))
    return good


def stem_tex(s, k=-1):
    """The k-th formula of a question."""
    return formulas(re.sub(r'</?span[^>]*>', '', s))[k]


x = LETTERS['x']
y = LETTERS['y']

# ───────────────────────── 1. every equality printed on the sheet ─────────────────────────
RU = B.RULES
check_formulas('rules', RU)
for k, s in enumerate(B.STEPS, 1):
    for key in ('rule', 'say', 'prob', 'sol', 'trap'):
        check_formulas('step %d %s' % (k, key), s[key])
    check_formulas('step %d quick check' % k, s['micro']['q'] + ' ' + s['micro']['exp'])
for si, sec in enumerate(B.FLUENCY):
    for ii, it in enumerate(sec['items']):
        check_formulas('skill %s%d' % ('ABCDE'[si], ii + 1), it['q'] + ' ' + it['exp'])
for name, qs in (('practice', B.GAUNTLET), ('challenge', B.CHALLENGE)):
    for k, q in enumerate(qs, 1):
        check_formulas('%s %d' % (name, k), q['stem'] + ' ' + q['sol'])
        check_formulas('%s %d trap' % (name, k), q['trap'])
for k, q in enumerate(B.EXIT, 1):
    check_formulas('exit %d' % k, q['q'] + ' ' + q['exp'])

# equations: each line of algebra must hold for the values the sheet reports. The lines that show a mistake on purpose
# (a result that is rejected, a wrong setup) are listed in MISTAKE_LINES and must NOT hold.
lg = lambda a, b: sp.log(a) / sp.log(b)
KNOWN = {
    'rules': [{'x': 4}, {'x': -1}, {'x': 6}, {'x': lg(5, 2)}, {'x': 81}, {'x': 11}, {'x': 25}, {'x': 3}, {'x': -2}, {'x': 9},
              {'x': lg(10, 2)}, {'x': 1}, {'t': 0},
              {'P': 18000 * R(102, 100) ** LETTERS['t']}, {'V': 24000 * R(85, 100) ** LETTERS['t']}, {'N': 500 * 2 ** (LETTERS['t'] / 3)}],
    'step 1 quick check': [{'n': 14}], 'step 3 quick check': [{'k': 4}],
    'step 2 prob': [{'x': 16}], 'step 2 sol': [{'n': R(5, 4)}],
    'step 4 prob': [{'x': 5}], 'step 4 sol': [{'x': 5}], 'step 4 quick check': [{'x': R(5, 2)}],
    'step 5 sol': [{'N': 300 * 2 ** (LETTERS['t'] / 4)}, {'t': 12, 'N': 2400}, {'t': 20, 'N': 9600}],
    'step 6 prob': [{'x': 35}], 'step 6 sol': [{'x': 35}],
    'step 7 prob': [{'p': lg(2, LETTERS['b']), 'q': lg(5, LETTERS['b'])}], 'step 7 sol': [{'p': lg(2, LETTERS['b']), 'q': lg(5, LETTERS['b'])}],
    'step 8 prob': [{'x': 1}], 'step 8 sol': [{'x': 1}, {'x': -3}], 'step 8 quick check': [{'x': 8}],
    'skill A1': [{'n': 9}], 'skill A2': [{'c': 32}], 'skill A4': [{'n': 4}],
    'skill B2': [{'n': R(9, 2)}], 'skill B3': [{'k': 5}], 'skill B4': [{'k': 2}],
    'skill C1': [{'x': R(3, 2)}], 'skill C2': [{'x': 3}], 'skill C3': [{'x': 40}], 'skill C4': [{'x': 4}, {'x': -3}],
    'skill D3': [{'t': 4, 'N': 1350}], 'skill E3': [{'x': 2}],
    'practice 4': [{'x': 3}], 'practice 5': [{'x': 10}], 'practice 6': [{'t': 3, 'V': R(6144, 10)}, {'V': 1200 * R(8, 10) ** LETTERS['t']}],
    'practice 10': [{'x': 6}, {'x': -1}], 'practice 10 trap': [{'x': 6}],
    'challenge 3 trap': [{'a': 2, 'b': 3}, {'x': 4}],
    'challenge 1': [{'x': lg(4, 3)}], 'challenge 2': [{'x': 16}],
    'challenge 3': [{'a': 2, 'b': 3, 'x': 3, 'y': 54}, {'a': 2, 'b': 3, 'x': 0, 'y': 2}],
    'challenge 4': [{'x': 512}], 'challenge 5': [{'x': 4}, {'x': -2}],
    'exit 3': [{'x': R(1, 9)}],
    'rules mistake 8': [{'x': 4}, {'x': 1}],
}
# formulas that state a general pattern, a definition with free letters, or the work of a mistake; they are read, not computed
LEFT = []
for label, f in EQUATIONS:
    verdict = None
    for env in KNOWN.get(label, []):
        try:
            objs = [to_obj(s_, env) for s_ in split_top(f)]
        except Skip:
            continue
        if not all(same(objs[k], objs[k + 1]) for k in range(len(objs) - 1)):
            verdict = verdict or False
            continue
        verdict = True
        break
    if verdict:
        CHECKED.append((label, f + '   (with the reported values)'))
        ok('%s: %s holds for the reported values' % (label, f), True)
    else:
        LEFT.append((label, f))

# The formulas that are read and not computed are listed here one by one. A line of algebra that stops being true no longer
# counts as an identity or as an equation that the reported values satisfy, so it would land in LEFT: the comparison below
# turns that into a failure. When the content changes on purpose, read the new line and add it here.
EXPECTED_LEFT = [
    ('rules', r'b^x = b^y'), ('rules', r'x = y'), ('rules', r'y = a \cdot b^t'), ('rules', r'y = a \cdot b^t'),
    ('rules', r'y = a(1 + r)^t'), ('rules', r'y = a(1 - r)^t'), ('rules', r'y = a \cdot 2^{t/k}'),
    ('rules', r'y = a\left(\dfrac{1}{2}\right)^{t/h}'), ('rules', r'y = 2^x'), ('rules', r'y = 8\left(\dfrac{1}{2}\right)^x'),
    ('rules', r'y = 360(0.75)^t'), ('rules', r'y = 360(0.75)^t'), ('rules', r'\log_b a = c'), ('rules', r'b^c = a'),
    ('rules', r'y = \log_2 x'), ('rules', r'\sqrt{x} = -3'),
    ('step 4 rule', r'b^x = b^y'), ('step 4 rule', r'x = y'), ('step 5 rule', r'y = a \cdot b^t'),
    ('step 6 rule', r'\log_b a = c'), ('step 6 rule', r'b^c = a'),
    ('step 6 trap', r'5^2 = x - 3'),                 # the mistake: base and exponent switched
    ('step 8 trap', r'x = -3'),                      # the extraneous result
    ('skill D2', r'y = 480(0.92)^t'),
    ('practice 5 trap', r'2x = 25'),                 # the mistake: the +5 left out
    ('challenge 5 trap', r'x + (x - 2) = 8'),        # the mistake: adding the numbers inside the logarithms
    ('challenge 5 trap', r'x + (x - 2) = 3'),        # the mistake: dropping the logarithms
]
extra = [x_ for x_ in LEFT if x_ not in EXPECTED_LEFT]
gone = [x_ for x_ in EXPECTED_LEFT if x_ not in LEFT]
ok('every line of algebra is computed, apart from the %d listed patterns, definitions and mistakes shown on purpose' % len(EXPECTED_LEFT),
   sorted(LEFT) == sorted(EXPECTED_LEFT), {'not computed and not listed': extra, 'listed but no longer on the page': gone})

# ───────────────────────── 2. rules page: targeted checks ─────────────────────────
n_rules = len(re.findall(r'<div class="ref-rule(?: ess)?">', RU)); n_ess = len(re.findall(r'<div class="ref-rule ess"', RU)); n_cases = len(re.findall(r'<div class="ref-case"', RU))
ok('8 rules, 6 starred, 8 common mistakes', (n_rules, n_ess, n_cases) == (8, 6, 8), (n_rules, n_ess, n_cases))
ok('starred rules come first', [m.group(1) for m in re.finditer(r'<div class="ref-rule( ess)?">', RU)] == [' ess'] * 6 + [None] * 2)
names = re.findall(r'Rule (\d)</span><span class="rname">(.*?)</span>', RU)
ok('rules are numbered 1 to 8', [int(n) for n, _ in names] == list(range(1, 9)), names)


def rule_text(n):
    a = RU.index('Rule %d</span>' % n)
    b = RU.index('Rule %d</span>' % (n + 1)) if n < 8 else RU.index('Common mistakes and what to check')
    return RU[a:b]


def example(n, tag):
    return re.search(r'Example %s</span>(.*?)</div>' % tag, rule_text(n), flags=re.S).group(1)


# rule 1
ok('rule 1 E: scientific notation', R(3) * 10 ** 4 * 5 * R(10) ** -7 == R(15, 1000) == R(15, 10) * R(10) ** -2 and 1 <= 1.5 < 10)
ok('rule 1 note', R(3) ** -2 == R(1, 9) and sp.expand((LETTERS['a'] + LETTERS['b']) ** 2) != LETTERS['a'] ** 2 + LETTERS['b'] ** 2)
has('rule 1', rule_text(1), r'$y^8 \cdot y^3 = y^{11}$', r'= 64a^{15}$', r'\dfrac{b^6}{a^5}', r'= 1.5 \times 10^{-2}$')
# rule 2
ok('rule 2 note: 32^3 / 5 is not 32^(3/5)', R(32) ** 3 / 5 != 8 and sp.root(32, 5) ** 3 == 8)
has('rule 2', rule_text(2), '32^(3/5)', r'$32^{\frac{3}{5}}', r'= x^{\frac{5}{6}}$', r'\dfrac{1}{125}$')
# rule 3
squares = [int(v) for v in re.findall(r'\$(\d+)\$', re.search(r'perfect squares</div><div class="fmath">(.*?)</div>', RU, flags=re.S).group(1))]
ok('rule 3: the perfect squares from 4 to 144', squares == [k * k for k in range(2, 13)], squares)
ok('rule 3: 72 = 36 * 2 and 36 is the largest perfect square factor', max(k * k for k in range(1, 9) if 72 % (k * k) == 0) == 36)
ok('rule 3 note: a root does not split over a sum', sp.sqrt(9 + 16) == 5 and sp.sqrt(9) + sp.sqrt(16) == 7)
ok('rule 3 note: conjugate product', sp.expand((5 + sp.sqrt(2)) * (5 - sp.sqrt(2))) == 23)
for body, simplest in ((48, (4, 3)), (72, (6, 2)), (20, (2, 5)), (45, (3, 5)), (18, (3, 2))):
    c, r_ = simplest
    ok('rule 3: sqrt(%d) = %d sqrt(%d) in simplest form' % (body, c, r_), sp.sqrt(body) == c * sp.sqrt(r_) and all(r_ % (k * k) for k in range(2, 6)))
# rule 4
for tex, val in ((r'8^x = 4^6', 4), (r'3^{2x - 1} = \dfrac{1}{27}', -1), (r'5^{x + 4} = 25^{x - 1}', 6)):
    l, r_ = [to_obj(s_, {'x': XR}) for s_ in tex.split('=')]
    sol = sp.solve(sp.expand_log(sp.log(l), force=True) - sp.expand_log(sp.log(r_), force=True), XR)
    ok('rule 4: %s has the one solution %s' % (tex, val), [sp.nsimplify(v) for v in sol] == [val], sol)
    has('rule 4', rule_text(4), '$' + tex + '$', '$x = %s$' % val)
ok('rule 4 D: 2^(x + 3) when 2^x = 5', sp.simplify(2 ** (lg(5, 2) + 3) - 40) == 0)
powers = re.findall(r'\$(\d+) = (\d)\^(\d)\$', rule_text(4))
ok('rule 4: ten powers listed, all true', len(powers) == 10 and all(int(a) == int(b) ** int(c) for a, b, c in powers), powers)
# rule 5
ok('rule 5 B: 0.85^2 = 0.7225 and the value after 2 years', R(85, 100) ** 2 == R(7225, 10000) and 24000 * R(85, 100) ** 2 == 17340)
ok('rule 5 C: 12 hours is 4 doubling periods', R(12, 3) == 4 and 500 * 2 ** 4 == 8000)
ok('rule 5 rows: factors', 1 + R(8, 100) == R(108, 100) and 1 - R(15, 100) == R(85, 100) and 1 - R(75, 100) == R(25, 100))
has('rule 5', rule_text(5), r'$P = 18{,}000(1.02)^t$', r'$V = 24{,}000(0.85)^t$', r'$N = 500 \cdot 2^{t/3}$', r'growth of $8\%$ has the factor $1.08$', r'a decrease of $15\%$ has the factor $0.85$', r'$25\%$')
# rule 6
ok('rule 6 table has four lines', len(B.LOG_TABLE) == 4)
for e_, l_, words in B.LOG_TABLE:
    es, ls = formulas(e_)[0].split('='), formulas(l_)[0].split('=')
    base, expo, result = to_obj(es[0].split('^')[0]), to_obj(es[0].split('^', 1)[1].strip().strip('{}')), to_obj(es[1])
    ok('rule 6 table: %s is true' % e_, same(base ** expo, result))
    ok('rule 6 table: %s says the same thing' % l_, same(to_obj(ls[0]), expo) and same(to_obj(ls[1]), expo) and same(LOG(result, base), expo))
    nums = [to_obj(w) for w in formulas(words)]
    ok('rule 6 table: the sentence names the base, the result and the exponent', len(nums) == 3 and same(nums[0], base) and same(nums[1], result) and same(nums[2], expo), words)
    ok('rule 6 table: the page prints the line', e_ in RU.replace('<span class="nw">', '').replace('</span>', '') or B.nw(e_) in RU)
ok('rule 6: e is about 2.718', round(float(sp.E), 3) == 2.718); has('rule 6', rule_text(6), '$2.718$')
ok('rule 6 D and E', 3 ** 4 == 81 and 4 ** 3 == 64)
# rule 7
approx('rule 7 E: log base 2 of 10', lg(10, 2), '3.32', 2, rule_text(7))
ok('rule 7 note', same(lg(8, 2) / lg(2, 2), 3) and same(lg(8, 2) - lg(2, 2), 2))
# rule 8
for tex, keep, drop in ((r'\sqrt{x + 5} = 4', {11}, set()), (r'2\sqrt{x} - 3 = 7', {25}, set()), (r'\sqrt{x + 6} = x', {3}, {-2}), (r'\sqrt[3]{x - 1} = 2', {9}, set())):
    l, r_ = [to_obj(s_, {'x': XR}) for s_ in tex.split('=')]
    ok('rule 8: %s' % tex, real_solutions(l, r_, keep | drop) == keep and set(sp.solve(l - r_, XR)) == keep, sp.solve(l - r_, XR))
    has('rule 8', rule_text(8), '$' + tex + '$')
ok('rule 8 C: the quadratic', sp.expand((XR - 3) * (XR + 2)) == XR ** 2 - XR - 6)
# common mistakes
mis = RU[RU.index('Common mistakes and what to check'):]
approx('mistake 4', sp.sqrt(2) + sp.sqrt(3), '3.15', 2, mis); approx('mistake 4', sp.sqrt(5), '2.24', 2, mis)
ok('mistake 5', sp.sqrt(72) == 6 * sp.sqrt(2) and 18 % 9 == 0)
ok('mistake 6', 1 + R(5, 100) == R(105, 100) and 1 - R(5, 100) == R(95, 100)); has('mistake 6', mis, '$1.05$', '$0.95$')
l, r_ = sp.sqrt(XR), XR - 2
ok('mistake 8', set(sp.solve(sp.Eq(XR, (XR - 2) ** 2), XR)) == {1, 4} and real_solutions(l, r_, {1, 4}) == {4})

# ───────────────────────── 3. worked steps ─────────────────────────
S = B.STEPS
ok('8 steps, the first six starred', len(S) == 8 and [s['ess'] for s in S] == [True] * 6 + [False] * 2 and B.LAST_STARRED_STEP_INDEX == 5)
for k, s in enumerate(S, 1):
    ok('step %d name matches the rule name' % k, s['name'] == 'Rule %d: %s' % (k, names[k - 1][1]), (s['name'], names[k - 1]))
    ok('step %d solution starts with the givens' % k, s['sol'].startswith('<strong>Given:</strong>'))
a, b = LETTERS['a'], LETTERS['b']
# step 1
e1 = to_obj(stem_tex(S[0]['prob'], 0))
ok('step 1', same(e1, 2 * b ** 7 / a ** 11) and same(e1, (2 * a ** -3 * b ** 2) ** 3 / (4 * a ** 2 / b)), e1)
has('step 1', S[0]['sol'], r'= \dfrac{2b^7}{a^{11}}$', r'= 8a^{-9}b^6$')
q = stem_tex(S[0]['micro']['q'], 0).split('=')[0]
typed('step 1 quick check', S[0]['micro']['accept'], sp.degree(sp.powsimp(to_obj(q)), x), ['14', '14.0'], ['6', '10', '-14', '3'])
# step 2
e2 = to_obj(stem_tex(S[1]['prob'], 1))
ok('step 2', same(e2, x ** R(5, 4)) and same(e2.subs(x, 16), 32), e2)
has('step 2', S[1]['sol'], r'$n = \dfrac{5}{4}$', '= 2^5 = 32$'); has('step 2', S[1]['prob'], '$x = 16$')
ok('step 2 check line', sp.sqrt(16 ** 3) == 64 and 16 ** 3 == 4096 and sp.root(16, 4) == 2)
ok('step 2 common mistake', R(3, 2) / R(1, 4) == 6)
typed('step 2 quick check', S[1]['micro']['accept'], to_obj(stem_tex(S[1]['micro']['q'], 0).rstrip(' =')), ['25', '25.0'], ['83.3', '5', '250/3', '15625'])
# step 3
e3 = to_obj(stem_tex(S[2]['prob'], 0))
ok('step 3', same(e3, 10 * sp.sqrt(2)), e3); has('step 3', S[2]['sol'], r'= 10\sqrt{2}$')
approx('step 3 calculator check', e3, '14.14', 2, S[2]['sol'])
ok('step 3 common mistake', not same(sp.sqrt(50) + sp.sqrt(8), sp.sqrt(58)))
typed('step 3 quick check', S[2]['micro']['accept'], sp.sqrt(80) / sp.sqrt(5), ['4'], ['16', '8', '2', '40'])
has('step 3 quick check', S[2]['micro']['q'], r'$\sqrt{80} = k\sqrt{5}$')
# step 4
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(S[3]['prob'], 0).split('=')]
sol = sp.solve(sp.expand_log(sp.log(l), force=True) - sp.expand_log(sp.log(r_), force=True), XR)
ok('step 4', sol == [5] and 9 ** 6 == 531441 == 27 ** 4, sol); has('step 4', S[3]['sol'], '$x = 5$', r'$9^6 = 531{,}441$', r'$27^4 = 531{,}441$')
ok('step 4 common mistake leads elsewhere', sp.solve(sp.Eq(2 * XR + 1, 3 * XR - 3), XR) == [4])
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(S[3]['micro']['q'], 0).split('=')]
typed('step 4 quick check', S[3]['micro']['accept'], sp.solve(sp.expand_log(sp.log(l), force=True) - sp.log(r_), XR)[0], ['5/2', '2.5', '2.50', '10/4'], ['8', '5', '2', '3'])
# step 5
t = LETTERS['t']
model = 300 * 2 ** (t / 4)
ok('step 5', model.subs(t, 12) == 2400 and sp.solve(sp.Eq(300 * 2 ** (XR / 4), 9600), XR) == [20] and 9600 / 300 == 32 == 2 ** 5)
ok('step 5 doubling list', [300 * 2 ** k for k in range(6)] == [300, 600, 1200, 2400, 4800, 9600])
has('step 5', S[4]['prob'], '$300$', '$4$ hours', '$12$ hours', r'$9{,}600$'); has('step 5', S[4]['sol'], r'$N = 300 \cdot 2^{t/4}$', r'= 2{,}400$', '$t = 20$')
ok('step 5 common mistake model differs', (300 * 2 ** (4 * t)).subs(t, 1) == 4800)
typed('step 5 quick check', S[4]['micro']['accept'], 1 - R(35, 100), ['0.65', '.65', '13/20', '65/100', '0.650'], ['0.35', '1.35', '65', '1.65', '-0.35'])
has('step 5 quick check', S[4]['micro']['q'], r'$35\%$')
# step 6
ok('step 6', same(to_obj(stem_tex(S[5]['prob'], 0)), 3) and 6 ** 3 == 216)
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(S[5]['prob'], 1).split('=')]
ok('step 6 equation', sp.solve(l - r_, XR) == [35], sp.solve(l - r_, XR)); has('step 6', S[5]['sol'], '$x = 35$', 'the value is $3$')
typed('step 6 quick check', S[5]['micro']['accept'], to_obj(stem_tex(S[5]['micro']['q'], 0).rstrip(' =')), ['5'], ['81', '6', '4', '729'])
ok('step 6 quick check list of powers', [3 ** k for k in range(1, 6)] == [3, 9, 27, 81, 243])
# step 7
p, q_ = lg(2, b), lg(5, b)
ok('step 7', same(lg(50, b), p + 2 * q_) and 50 == 2 * 5 ** 2); has('step 7', S[6]['sol'], r'$\log_b 50 = p + 2q$')
approx('step 7 log 2', sp.log(2, 10), '0.301', 3, S[6]['sol']); approx('step 7 log 5', sp.log(5, 10), '0.699', 3, S[6]['sol']); approx('step 7 log 50', sp.log(50, 10), '1.699', 3, S[6]['sol'])
ok('step 7 check line adds up', abs(0.301 + 2 * 0.699 - 1.699) < 1e-12)
ok('step 7 common mistake', not same(lg(50, b), p * q_ ** 2))
typed('step 7 quick check', S[6]['micro']['accept'], sp.simplify(to_obj(stem_tex(S[6]['micro']['q'], 0).rstrip(' ='))), ['3'], ['254', '1000', '2', '2.4'])
# step 8
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(S[7]['prob'], 0).split('=')]
ok('step 8', set(sp.solve(sp.Eq(l ** 2, r_ ** 2), XR)) == {-3, 1} and real_solutions(l, r_, {-3, 1}) == {1} and sp.solve(l - r_, XR) == [1])
has('step 8', S[7]['sol'], r'$\{1\}$', '$x^2 + 2x - 3 = 0$')
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(S[7]['micro']['q'], 0).split('=')]
typed('step 8 quick check', S[7]['micro']['accept'], sp.solve(l - r_, XR)[0], ['8'], ['2', '4/3', '24', '-8'])

# ───────────────────────── 4. Skill Practice ─────────────────────────
F = B.FLUENCY
ok('5 sections of 4', len(F) == 5 and all(len(s['items']) == 4 for s in F))
ok('sections are lettered A to E', [s['sec'][:2] for s in F] == ['A.', 'B.', 'C.', 'D.', 'E.'])


def fq(si, ii):
    return F[si]['items'][ii]


def lhs(it, k=0):
    """The left side of the k-th formula of a Skill Practice question."""
    return stem_tex(it['q'], k).split('=')[0]


typed('skill A1', fq(0, 0)['accept'], sp.degree(sp.powsimp(to_obj(lhs(fq(0, 0)))), x), ['9'], ['19', '5', '4.8', '-9'])
c_ = sp.Poly(sp.expand(to_obj(lhs(fq(0, 1)))), x).LC()
typed('skill A2', fq(0, 1)['accept'], c_, ['32'], ['10', '2', '25', '64']); has('skill A2', fq(0, 1)['q'], 'cx^{15}')
typed('skill A3', fq(0, 2)['accept'], to_obj(stem_tex(fq(0, 2)['q'], 0).rstrip(' =')), ['16/9', '1.778', '1.7778', '1.78', '32/18'], ['9/16', '0.5625', '-16/9', '1.5', '1.7', '1.8'])
prod = to_obj(lhs(fq(0, 3)))
typed('skill A4', fq(0, 3)['accept'], sp.log(prod / R(24, 10), 10), ['4'], ['3', '-10', '7', '5'])
ok('skill A4 work', prod == 24000 and R(24, 10) * 10 ** 4 == 24000); has('skill A4', fq(0, 3)['q'], r'2.4 \times 10^n')
typed('skill B1', fq(1, 0)['accept'], to_obj(stem_tex(fq(1, 0)['q'], 0).rstrip(' =')), ['16'], ['42.7', '128/3', '8', '4', '4096'])
e_ = to_obj(lhs(fq(1, 1), 1))
typed('skill B2', fq(1, 1)['accept'], sp.log(e_.subs(x, 4)) / sp.log(4), ['9/2', '4.5', '4.50'], ['6', '2', '13/2', '4', '5'])
ok('skill B2 identity', same(e_, x ** R(9, 2)))
typed('skill B3', fq(1, 2)['accept'], sp.simplify(to_obj(lhs(fq(1, 2))) / sp.sqrt(7)), ['5'], ['13', '91', '6', '3.6'])
typed('skill B4', fq(1, 3)['accept'], sp.simplify(to_obj(lhs(fq(1, 3))) / sp.sqrt(5)), ['2'], ['10', '5', '50', '0.5'])
for name, it, good, bad in (('skill C1', fq(2, 0), ['3/2', '1.5', '6/4'], ['3', '2/3', '62.5', '5']), ('skill C2', fq(2, 1), ['3'], ['2', '12', '8', '4'])):
    l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(it['q'], 0).split('=')]
    sol = sp.solve(sp.expand_log(sp.log(l), force=True) - sp.expand_log(sp.log(r_), force=True), XR)
    ok(name + ': one solution', len(sol) == 1, sol)
    typed(name, it['accept'], sp.nsimplify(sol[0]), good, bad)
for name, it, keep, drop, bad in (('skill C3', fq(2, 2), {40}, set(), ['32', '10', '36', '2']), ('skill C4', fq(2, 3), {4}, {-3}, ['-3', '3', '12', '-4'])):
    l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(it['q'], 0).split('=')]
    ok(name + ': solution set', real_solutions(l, r_, keep | drop) == keep and set(sp.solve(l - r_, XR)) == keep)
    typed(name, it['accept'], list(keep)[0], [], bad)
it = fq(3, 0)
ok('skill D1 key: the percent change is the exponential one', it['mc'] and len(set(it['opts'])) == 4 and r'3\%' in it['opts'][it['correct']]
   and sum('%' in o for o in it['opts']) == 1 and all('each' in o for o in it['opts']))
m_ = re.search(r'=\s*(\d+)\(([\d.]+)\)\^t', stem_tex(fq(3, 1)['q'], 0))
typed('skill D2', fq(3, 1)['accept'], (1 - R(m_.group(2))) * 100, ['8', '8.0', '8.00'], ['0.08', '92', '0.92', '80'])
typed('skill D3', fq(3, 2)['accept'], (150 * 3 ** (t / 2)).subs(t, 4), ['1350', '1,350', '1350.0'], ['900', '12150', '450', '1800'])
has('skill D3', fq(3, 2)['q'], r'$N = 150 \cdot 3^{t/2}$', '$t = 4$')
typed('skill D4', fq(3, 3)['accept'], 80 * R(1, 2) ** R(18, 6), ['10', '10.0'], ['40', '20', '26.7', '13.3', '5'])
has('skill D4', fq(3, 3)['q'], '$80$ grams', '$6$ days', '$18$ days')
typed('skill E1', fq(4, 0)['accept'], sp.simplify(to_obj(stem_tex(fq(4, 0)['q'], 0).rstrip(' ='))), ['7'], ['64', '6', '8', '256'])
typed('skill E2', fq(4, 1)['accept'], sp.simplify(to_obj(stem_tex(fq(4, 1)['q'], 0).rstrip(' ='))), ['-2', '−2', '-2.0'], ['2', '0.01', '-1', '-100'])
ok('skill E3', 2 ** 5 == 32 and same(LOG(32, 2), 5)); typed('skill E3', fq(4, 2)['accept'], 2, ['2'], ['160', '6.4', '27', '5'])
has('skill E3', fq(4, 2)['q'], r'$\log_x 32 = 5$')
typed('skill E4', fq(4, 3)['accept'], sp.simplify(sp.expand_log(to_obj(stem_tex(fq(4, 3)['q'], 0).rstrip(' =')), force=True)), ['3'], ['27', '52', '1.5', '108'])

# ───────────────────────── 5. practice set ─────────────────────────
G = B.GAUNTLET
ok('10 practice questions, all four-choice', len(G) == 10 and all(q['type'] == 'mc' and len(q['options']) == 4 for q in G))
for k, q in enumerate(G, 1):
    ok('practice %d solution starts with the givens' % k, q['sol'].startswith('<strong>Given:</strong>'))
    ok('practice %d trap names every wrong choice' % k, all(('hoice %s' % 'ABCD'[j] in q['trap']) or ('hoices' in q['trap'] and 'ABCD'[j] in re.findall(r'\b([A-D])\b', q['trap'])) for j in range(4) if j != q['correct']), q['trap'][:60])
    ok('practice %d trap does not call the keyed choice wrong' % k, 'hoice %s' % 'ABCD'[q['correct']] not in q['trap'])
# 1
o = mc('practice 1', G[0]['options'], G[0]['correct'], to_obj(stem_tex(G[0]['stem'])))
ok('practice 1 distractors', same(o[0], 3 * x ** 8 / x ** 5) and same(o[1], 6 * x ** 8 / x ** 5) and same(o[2], 9 * x ** (4 + 2) / x ** 5))
# 2
o = mc('practice 2', G[1]['options'], G[1]['correct'], to_obj(stem_tex(G[1]['stem'])))
ok('practice 2 distractors', same(o[0], sp.sqrt(100) * 3) and same(o[1], 100 * R(3, 2)) and same(o[3], 100 ** 3))
# 3
fs = [to_obj(f_) for f_ in formulas(G[2]['stem'])]
ok('practice 3 givens', fs == [sp.sqrt(75), sp.sqrt(27)], fs)
o = mc('practice 3', G[2]['options'], G[2]['correct'], 2 * (fs[0] + fs[1]))
ok('practice 3 distractors', same(o[0], fs[0] + fs[1]) and same(o[2], 2 * sp.sqrt(75 + 27)) and same(o[3], fs[0] * fs[1]) and 75 * 27 == 2025)
approx('practice 3', 16 * sp.sqrt(3), '27.7', 1, G[2]['sol'])
fig = B.FIGS[G[2]['fig']]
ok('practice 3 figure labels and proportions', [s_['t'] for s_ in fig['sides']] == ['√75', '√27'] and abs(B.L_ / B.W_ - math.sqrt(75 / 27)) < 0.002
   and fig['sides'][0]['b'][0] - fig['sides'][0]['a'][0] == B.L_ and fig['sides'][1]['b'][1] - fig['sides'][1]['a'][1] == B.W_)
# 4
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(G[3]['stem'], 0).split('=')]
sol = sp.solve(sp.expand_log(sp.log(l), force=True) - sp.expand_log(sp.log(r_), force=True), XR)
ok('practice 4: one solution', len(sol) == 1, sol)
o = mc('practice 4', G[3]['options'], G[3]['correct'], sp.nsimplify(sol[0]))
ok('practice 4 distractors', same(o[1], sp.solve(sp.Eq(XR + 5, 4 * XR - 1), XR)[0]) and same(o[3], sp.solve(sp.Eq(XR + 5, 3 * (XR - 1)), XR)[0]) and same(o[0], sp.solve(sp.Eq(XR + 5, 8 * (XR - 1)), XR)[0]))
ok('practice 4 check line', 2 ** 8 == 256 == 16 ** 2)
# 5
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(G[4]['stem'], 0).split('=')]
sol = sp.solve(l - r_, XR)
o = mc('practice 5', G[4]['options'], G[4]['correct'], sol[0]); ok('practice 5: one solution', len(sol) == 1, sol)
ok('practice 5 distractors', same(o[3], sp.solve(sp.Eq(2 * XR + 5, 2 ** 5), XR)[0]) and same(o[0], sp.solve(sp.Eq(2 * XR + 5, 5 * 2), XR)[0]) and same(o[2], sp.solve(sp.Eq(2 * XR, 25), XR)[0]))
# 6
price, rate, years = [to_obj(f_.replace(r'\%', '')) for f_ in formulas(G[5]['stem'])]
ok('practice 6 givens', (price, rate, years) == (1200, 20, 3), (price, rate, years))
value = price * (1 - R(rate, 100)) ** years
o = mc('practice 6', G[5]['options'], G[5]['correct'], value)
ok('practice 6 distractors', same(o[0], price - years * price * R(rate, 100)) and same(o[2], price * R(8, 10) ** 2) and same(o[3], price * R(8, 10)) and R(8, 10) ** 3 == R(512, 1000) and price * R(rate, 100) == 240)
has('practice 6', G[5]['sol'], r'$V = 1{,}200(0.8)^t$', r'$\$614.40$')
# 7
fs = [to_obj(f_) for f_ in formulas(G[6]['stem'])]
ok('practice 7 givens', fs == [4 * 10 ** 6, R(35, 10) * R(1, 100)], fs)
o = mc('practice 7', G[6]['options'], G[6]['correct'], fs[0] * fs[1])
ok('practice 7 distractors', same(o[0], 14 * R(10) ** (6 * -2)) and same(o[2], R(14, 10) * 10 ** 4) and same(o[1], R(14, 10) * 10 ** 3) and fs[0] * fs[1] == 140000)
has('practice 7', G[6]['sol'], r'$140{,}000$')
# 8
e8 = to_obj(stem_tex(G[7]['stem']))
o = mc('practice 8', G[7]['options'], G[7]['correct'], e8)
ok('practice 8 distractors', same(o[1], x ** 3 * y ** 2) and same(o[2], (x ** 6 * y ** -4) ** 2) and same(o[3], x ** (6 + R(1, 2)) * y ** (-4 + R(1, 2))))
# 9
e9 = sp.simplify(sp.expand_log(to_obj(stem_tex(G[8]['stem'])), force=True))
o = mc('practice 9', G[8]['options'], G[8]['correct'], e9)
ok('practice 9 distractors', same(o[1], LOG(9 + 4, 6)) and same(o[2], LOG(9 * 2, 6)) and same(o[3], 9 * 2 ** 2))
# 10
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(G[9]['stem'], 0).split('=')]
cands = set(sp.solve(sp.Eq(l ** 2, r_ ** 2), XR))
keep = real_solutions(l, r_, cands)
ss = sets(G[9]['options'])
ok('practice 10', cands == {-1, 6} and keep == {6} and ss[G[9]['correct']] == keep and sum(s_ == keep for s_ in ss) == 1 and len({frozenset(s_) for s_ in ss}) == 4, (cands, keep, ss))
ok('practice 10 distractors', ss[3] == cands and ss[1] == cands - keep and ss[0] == {-6, 1})
ok('practice 10 calculator button graphs both sides', G[9]['desmos'] == [r'y=\sqrt{x+10}', 'y=x-2'] and stem_tex(G[9]['stem'], 0) == r'\sqrt{x + 10} = x - 2')
ok('practice key', ''.join('ABCD'[q['correct']] for q in G) == 'DCBCBBDAAC', ''.join('ABCD'[q['correct']] for q in G))
ok('practice: starred flags', [q['ess'] for q in G] == [True] * 8 + [False, False])
ok('practice: one figure', [q.get('fig') for q in G].count(None) == 9)

# ───────────────────────── 6. challenge set ─────────────────────────
C = B.CHALLENGE
ok('6 challenge questions', len(C) == 6 and all(len(q['options']) == 4 and q['type'] == 'mc' for q in C))
for k, q in enumerate(C, 1):
    ok('challenge %d solution starts with the givens' % k, q['sol'].startswith('<strong>Given:</strong>'))
    ok('challenge %d trap names every wrong choice' % k, all('hoice %s' % 'ABCD'[j] in q['trap'] for j in range(4) if j != q['correct']), q['trap'][:60])
    ok('challenge %d trap does not call the keyed choice wrong' % k, 'hoice %s' % 'ABCD'[q['correct']] not in q['trap'])
    ok('challenge %d trap leads with the move, not with a choice' % k, not q['trap'].startswith('Choice'))
# 1
xv = lg(4, 3)
o = mc('challenge 1', C[0]['options'], C[0]['correct'], sp.simplify(3 ** (2 * xv + 1)))
ok('challenge 1 distractors', same(o[1], 2 * 4 * 3) and same(o[0], 16 + 3) and same(o[3], 16 * 3 ** 2))
has('challenge 1', C[0]['stem'], '$3^x = 4$', '$3^{2x + 1}$')
# 2
o = mc('challenge 2', C[1]['options'], C[1]['correct'], sp.Integer(8) ** R(4, 3))
ok('challenge 2', same(sp.Integer(16) ** R(3, 4), 8) and R(3, 4) * R(4, 3) == 1)
ok('challenge 2 distractors', same(o[0], 8 * R(4, 3)) and same(o[3], 8 ** 4) and same(o[2], 8 ** 3))
has('challenge 2', C[1]['stem'], r'$x^{\frac{3}{4}} = 8$')
# 3
fig = B.FIGS[C[2]['fig']]
pts = [(p_['x'], p_['y']) for p_ in fig['points']]
cv = fig['curves'][0]
ok('challenge 3 figure', pts == [(0, 2), (2, 18)] and (cv['a'], cv['b']) == (2, 3) and {l_['text'] for l_ in fig['labels']} == {'(0, 2)', '(2, 18)'}, pts)
has('challenge 3', C[2]['stem'], '$(0, 2)$', '$(2, 18)$', '$x = 3$')
av = pts[0][1]; bv = sp.sqrt(R(pts[1][1], av))
o = mc('challenge 3', C[2]['options'], C[2]['correct'], av * bv ** 3)
ok('challenge 3 distractors', bv == 3 and same(o[0], 2 + 3 * R(18 - 2, 2)) and same(o[1], bv ** 3) and same(o[3], 18 * bv ** 2) and same(o[3], av * bv ** 4))
# 4
l = to_obj(stem_tex(C[3]['stem'], 0).split('=')[0], {'x': XR})
o = mc('challenge 4', C[3]['options'], C[3]['correct'], sp.Integer(2) ** (3 ** 2))
ok('challenge 4', same(l.subs(XR, 512), 2) and same(LOG(512, 2), 9) and same(LOG(9, 3), 2))
ok('challenge 4 distractors', same(o[2], 2 ** (2 ** 3)) and same(o[1], 9 ** 2) and same(o[0], 2 ** (3 * 2)))
# 5
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(C[4]['stem'], 0).split('=')]
cands = set(sp.solve(sp.Eq(XR * (XR - 2), 2 ** 3), XR))
keep = real_solutions(l, r_, cands)
ss = sets(C[4]['options'])
ok('challenge 5', cands == {-2, 4} and keep == {4} and ss[C[4]['correct']] == keep and sum(s_ == keep for s_ in ss) == 1 and len({frozenset(s_) for s_ in ss}) == 4, (cands, keep, ss))
ok('challenge 5 distractors', ss[3] == cands and ss[2] == set(sp.solve(sp.Eq(XR + (XR - 2), 8), XR)) and ss[0] == set(sp.solve(sp.Eq(XR + (XR - 2), 3), XR)))
# 6
e6 = to_obj(stem_tex(C[5]['stem']))
o = mc('challenge 6', C[5]['options'], C[5]['correct'], sp.radsimp(e6))
ok('challenge 6 distractors', same(o[3], R(6, 3) - 6 / sp.sqrt(3)) and same(o[2], 6 * (3 + sp.sqrt(3)) / (9 + 3)) and same(o[1], 3 - sp.sqrt(3)))
approx('challenge 6', e6, '4.73', 2, C[5]['sol'])
ok('challenge key', ''.join('ABCD'[q['correct']] for q in C) == 'CBCDBA', ''.join('ABCD'[q['correct']] for q in C))
ok('challenge: starred flags', [q['ess'] for q in C] == [True] * 4 + [False, False])

# ───────────────────────── 7. exit ticket ─────────────────────────
E = B.EXIT
ok('3 exit questions', len(E) == 3)
o = mc('exit 1', E[0]['opts'], E[0]['correct'], to_obj(stem_tex(E[0]['q'])))
ok('exit 1 distractors', same(o[0], 2 * x ** -6 * x ** 10) and same(o[3], 4 * x ** 6 * x ** 10) and same(o[2], 4 * x ** (-3 + 2) * x ** 10))
e_ = to_obj(stem_tex(E[1]['q'], 0))
o = mc('exit 2', E[1]['opts'], E[1]['correct'], e_)
ok('exit 2 distractors', same(o[0], sp.sqrt(32 + 18)) and same(o[3], sp.sqrt(32) * sp.sqrt(18)) and same(o[2], 4 * 3 * sp.sqrt(2)))
l, r_ = [to_obj(s_, {'x': XR}) for s_ in stem_tex(E[2]['q'], 0).split('=')]
o = mc('exit 3', E[2]['opts'], E[2]['correct'], sp.solve(l - r_, XR)[0])
ok('exit 3 distractors', same(o[3], -(3 ** 2)) and same(o[2], 3 * -2) and same(o[1], R(1, 6)))
ok('exit key', ''.join('ABCD'[q['correct']] for q in E) == 'BBA', ''.join('ABCD'[q['correct']] for q in E))

# ───────────────────────── 8. figures ─────────────────────────
FG = B.FIGS
used = set(re.findall(r'data-fig="(\w+)"', RU)) | {s['fig'] for s in S if s.get('fig')} | {it['fig'] for sec in F for it in sec['items'] if it.get('fig')} \
    | {q['fig'] for q in G + C if q.get('fig')}
ok('every figure is used and every reference exists', used == set(FG), (used ^ set(FG)))


def frame(f):
    sx = (f['w'] - 44) / (f['xmax'] - f['xmin']); sy = (f['h'] - 44) / (f['ymax'] - f['ymin'])
    return (lambda v: 22 + (v - f['xmin']) * sx), (lambda v: 22 + (f['ymax'] - v) * sy)


def boxes(f):
    """Pixel boxes of every piece of text in a coordinate figure: (name, x0, y0, x1, y1)."""
    X, Y = frame(f)
    out = []
    for t_ in f.get('ticks', []):
        n = len(str(t_['label']))
        if 'x' in t_:
            out.append(('tick x=%s' % t_['x'], X(t_['x']) - 4, Y(0) + 6, X(t_['x']) - 4 + 6.5 * n, Y(0) + 17))
        else:
            x0 = X(0) - 16 - 6 * (n - 1)
            out.append(('tick y=%s' % t_['y'], x0, Y(t_['y']) - 6, x0 + 6.5 * n, Y(t_['y']) + 5))
    for l_ in f.get('labels', []):
        x0 = X(l_['x']) + l_.get('dx', 0); y0 = Y(l_['y']) + l_.get('dy', 0)
        out.append(('label ' + l_['text'], x0, y0 - 10, x0 + 6.3 * len(l_['text']), y0 + 3))
    if not f.get('plain'):
        out.append(('axis letter x', X(f['xmax']) - 2, Y(0) + 5, X(f['xmax']) + 6, Y(0) + 17))
        out.append(('axis letter y', X(0) + 7, Y(f['ymax']) - 4, X(0) + 14, Y(f['ymax']) + 8))
        out.append(('letter O', X(0) - 12, Y(0) + 4, X(0) - 3, Y(0) + 16))
    return out


def curve_pixels(f):
    X, Y = frame(f)
    pts = []
    for c in f.get('curves', []):
        for k in range(801):
            xv_ = c['x0'] + (c['x1'] - c['x0']) * k / 800
            yv_ = B.curve_y(c, xv_)
            if f['ymin'] <= yv_ <= f['ymax']:
                pts.append((X(xv_), Y(yv_)))
    return pts


for name, f in FG.items():
    ok('figure %s has alt text' % name, len(f.get('alt', '')) > 30)
    ok('figure %s fits a phone without shrinking below 85 percent' % name, f['w'] <= 392, f['w'])
    if 'box' in f:
        continue
    X, Y = frame(f)
    inside = lambda px, py: f['xmin'] <= px <= f['xmax'] and f['ymin'] <= py <= f['ymax']
    ok('figure %s: every point is inside the frame' % name, all(inside(p_['x'], p_['y']) for p_ in f.get('points', [])))
    for c in f['curves']:
        ok('figure %s: curve runs inside the frame' % name, f['xmin'] <= c['x0'] < c['x1'] <= f['xmax'] and all(inside(v, B.curve_y(c, v)) for v in (c['x0'], c['x1'])), c)
    for p_ in f.get('points', []):
        ok('figure %s: the point (%s, %s) is on a curve' % (name, p_['x'], p_['y']), any(abs(B.curve_y(c, p_['x']) - p_['y']) < 1e-9 for c in f['curves'] if c['x0'] <= p_['x'] <= c['x1']))
    ymul = 100 if name == 's5' else 1
    for t_ in f['ticks']:
        v = t_.get('x', t_.get('y'))
        want = B.num(v * (ymul if 'y' in t_ else 1))
        ok('figure %s: tick at %s is labeled %s' % (name, v, want), t_['label'] == want, t_)
    ok('figure %s: at least two tick labels on each axis' % name, sum('x' in t_ for t_ in f['ticks']) >= 2 and sum('y' in t_ for t_ in f['ticks']) >= 2)
    bx = boxes(f); cp = curve_pixels(f)
    for nm, x0, y0, x1, y1 in bx:
        ok('figure %s: no curve runs through "%s"' % (name, nm), not any(x0 - 2 <= px <= x1 + 2 and y0 - 2 <= py <= y1 + 2 for px, py in cp), nm)
        ok('figure %s: "%s" is inside the picture' % (name, nm), x0 >= 0 and x1 <= f['w'] and y0 >= 0 and y1 <= f['h'], (x0, y0, x1, y1, f['w'], f['h']))
        if nm.startswith('label'):
            ok('figure %s: "%s" does not sit on an axis' % (name, nm), not (x0 - 1 <= X(0) <= x1 + 1 and y0 <= Y(f['ymin']) and y1 >= Y(f['ymax'])) and not (y0 - 1 <= Y(0) <= y1 + 1 and x1 >= X(f['xmin']) and x0 <= X(f['xmax'])), (x0, y0, x1, y1))
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a_, b_ = bx[i], bx[j]
            ok('figure %s: "%s" and "%s" do not overlap' % (name, a_[0], b_[0]), a_[3] < b_[1] or b_[3] < a_[1] or a_[4] < b_[2] or b_[4] < a_[2])
    for p_ in f.get('points', []):
        for nm, x0, y0, x1, y1 in bx:
            ok('figure %s: the dot at (%s, %s) is clear of "%s"' % (name, p_['x'], p_['y'], nm), not (x0 - 3 <= X(p_['x']) <= x1 + 3 and y0 - 3 <= Y(p_['y']) <= y1 + 3))
f = FG['r_graph']; cs = {c.get('cls', 'ln'): c for c in f['curves']}
ok('rule 5 figure: growth y = 2^x and decay y = 8 (1/2)^x', (cs['ln']['a'], cs['ln']['b']) == (1, 2) and (cs['ln2']['a'], cs['ln2']['b']) == (8, 0.5)
   and [(p_['x'], p_['y']) for p_ in f['points']] == [(0, 1), (0, 8)] and [l_['text'] for l_ in f['labels']] == ['growth', 'decay', '(0, 1)', '(0, 8)'])
ok('rule 5 figure: each starting point is labeled with its own coordinates',
   [(l_['x'], l_['y']) for l_ in f['labels'][2:]] == [(0, 1), (0, 8)] and all(l_['text'] == '(%d, %d)' % (l_['x'], l_['y']) for l_ in f['labels'][2:])
   and B.curve_y(cs['ln'], 0) == 1 and B.curve_y(cs['ln2'], 0) == 8)
has('rule 5 figure note', rule_text(5), r'$y = 2^x$', r'$y = 8\left(\dfrac{1}{2}\right)^x$', '$1$ and $8$')
for l_ in f['labels'][:2]:
    c = cs['ln'] if l_['text'] == 'growth' else cs['ln2']
    ok('rule 5 figure: the word %s is anchored on its own curve' % l_['text'], abs(B.curve_y(c, l_['x']) - l_['y']) < 0.01, l_)
f = FG['r_log']
ok('rule 6 figure: y = log base 2 of x through four points', f['curves'][0]['log'] == 2 and [(p_['x'], p_['y']) for p_ in f['points']] == [(1, 0), (2, 1), (4, 2), (8, 3)]
   and [l_['text'] for l_ in f['labels']] == ['(1, 0)', '(2, 1)', '(4, 2)', '(8, 3)'] and all((l_['x'], l_['y']) == (p_['x'], p_['y']) for l_, p_ in zip(f['labels'], f['points'])))
has('rule 6 figure note', rule_text(6), r'$y = \log_2 x$', '$(1, 0)$, $(2, 1)$, $(4, 2)$ and $(8, 3)$')
ok('rule 6 figure: same scale on both axes', abs((f['w'] - 44) / (f['xmax'] - f['xmin']) - (f['h'] - 44) / (f['ymax'] - f['ymin'])) < 0.6)
f = FG['s5']; c = f['curves'][0]
ok('step 5 figure: 300 * 2^(t/4) in hundreds', (c['a'], c['b'], c['k']) == (3, 2, 4) and [(p_['x'], p_['y']) for p_ in f['points']] == [(0, 3), (4, 6), (8, 12)] and f.get('plain') is True)
labs = {l_['text']: (l_['x'], l_['y']) for l_ in f['labels']}
ok('step 5 figure labels', labs['(0, 300)'] == (0, 3) and labs['(4, 600)'] == (4, 6) and labs['(8, 1,200)'] == (8, 12) and 't (hours)' in labs and 'N (bacteria)' in labs, labs)
ok('step 5 figure stops before the answers', c['x1'] < 12 and all(p_['x'] < 12 for p_ in f['points']))

# ───────────────────────── 9. structure, repeated data, wording ─────────────────────────
every = [RU] + [s[k] for s in S for k in ('name', 'rule', 'say', 'prob', 'sol', 'trap')] + [s['micro']['q'] + ' ' + s['micro']['exp'] for s in S] \
    + [it['q'] + ' ' + it['exp'] for sec in F for it in sec['items']] + [q['stem'] + ' ' + q['sol'] + ' ' + q['trap'] for q in G + C] + [q['q'] + ' ' + q['exp'] for q in E] \
    + [o for q in G + C for o in q['options']] + [o for q in E for o in q['opts']] + [o for sec in F for it in sec['items'] for o in it.get('opts', [])]
for k, s in enumerate(every):
    plain = s.replace(r'\$', '')
    ok('text %d: dollar signs are paired' % k, plain.count('$') % 2 == 0, s[:80])
    ok('text %d: braces are balanced' % k, s.count('{') == s.count('}'), s[:80])
    ok('text %d: \\left and \\right are paired' % k, s.count(r'\left') == s.count(r'\right'), s[:80])
    ok('text %d: no em dash, no exclamation point' % k, chr(8212) not in s and '!' not in re.sub(B.FORMULA, '', s), s[:80])
    ok('text %d: no control character (a TeX command written without a raw string)' % k,
       re.search(r'[\x00-\x09\x0b-\x1f]' if k == 0 else r'[\x00-\x1f]', s) is None and not any(re.search(r'[\x00-\x1f]', m) for m in formulas(s)), repr(s[:80]))
    for m in formulas(s):
        bare = re.sub(r'\\text\{[^}]*\}', ' ', m)
        bare = re.sub(r'\\[a-zA-Z]+', ' ', bare)
        ok('text %d: no TeX command is missing its backslash in %s' % (k, m[:40]), re.search(r'[a-zA-Z]{3,}', bare) is None, bare)
        ok('text %d: parentheses are balanced in %s' % (k, m[:40]), m.count('(') == m.count(')') and m.count('[') == m.count(']'), m)
    ok('text %d: no bare ampersand or angle bracket in running text' % k, re.search(r'&(?!amp;|nbsp;|#\d+;|lt;|gt;|bull;)', s) is None, s[:80])
    # the nw() wrapper keeps a formula with its punctuation; it must wrap whole formulas only
    s0 = re.sub(r'<span class="nw">(.*?)</span>', r'\1', s)
    wrapped = B.nw(s0)
    ok('text %d: every formula kept with its punctuation is a whole formula' % k,
       all(w in formulas(s0) for w in re.findall(r'<span class="nw">\$((?:\\.|[^$\\])+)\$[.,;:?]</span>', wrapped)) and re.sub(r'<span class="nw">(.*?)</span>', r'\1', wrapped) == s0, s[:80])
# no question setup is used twice
setups = []
for label, s in [('step %d' % (k + 1), x_['prob']) for k, x_ in enumerate(S)] + [('step %d quick check' % (k + 1), x_['micro']['q']) for k, x_ in enumerate(S)] \
        + [('skill %s%d' % ('ABCDE'[si], ii + 1), it['q']) for si, sec in enumerate(F) for ii, it in enumerate(sec['items'])] \
        + [('practice %d' % (k + 1), q['stem']) for k, q in enumerate(G)] + [('challenge %d' % (k + 1), q['stem']) for k, q in enumerate(C)] \
        + [('exit %d' % (k + 1), q['q']) for k, q in enumerate(E)]:
    key = tuple(f_ for f_ in formulas(s) if re.search(r'\d', f_) and len(f_) > 6)
    setups.append((label, key))
seen = {}
for label, key in setups:
    for f_ in set(key):
        if f_ in seen and seen[f_] != label:
            ok('question data used twice: %s in %s and %s' % (f_, seen[f_], label), False)
        seen.setdefault(f_, label)
ok('question data: %d distinct formulas with numbers across %d questions' % (len(seen), len(setups)), len(seen) >= 40 and len(setups) == 55, (len(seen), len(setups)))
# worked examples on the rules page are not reused as questions
rule_formulas = {f_ for f_ in formulas(re.sub(r'</?span[^>]*>', '', RU)) if re.search(r'\d', f_) and len(f_) > 8 and '=' in f_}
for label, key in setups:
    for f_ in key:
        ok('%s does not repeat a line from the rules page: %s' % (label, f_), f_ not in rule_formulas)
# typed answers print a readable key in the tutor report
for label, acc in [('step %d' % (k + 1), s['micro'].get('accept')) for k, s in enumerate(S)] + [('skill', it.get('accept')) for sec in F for it in sec['items']]:
    if acc:
        ok('%s: the key %s is a plain number' % (label, acc[0]), re.match(r'^-?\d+(\.\d+)?(/\d+)?$', acc[0]) is not None)
ok('quick checks: all typed', all('accept' in s['micro'] for s in S))
ok('Skill Practice: 19 typed answers and 1 multiple choice', sum('accept' in it for sec in F for it in sec['items']) == 19 and sum(bool(it.get('mc')) for sec in F for it in sec['items']) == 1)

# ───────────────────────── report ─────────────────────────
if '-v' in sys.argv:
    print('\nEqualities checked (%d):' % len(CHECKED))
    for label, f_ in CHECKED: print('  ', label, '|', f_)
print('\nFormulas with letters left to the targeted checks and to reading (%d): general patterns, definitions, and work shown on purpose:' % len(LEFT))
for label, f_ in LEFT: print('  ', label, '|', f_)
print('\nQuestion prompts that end with an equals sign (%d): checked through their answer keys.' % len(PROMPTS))
print('\nFormulas with = that were not parsed (%d):' % len(SKIPPED))
for label, f_, why in SKIPPED: print('  ', label, '|', f_, '|', why[:50])
print('\nAnswer keys: practice', ''.join('ABCD'[q['correct']] for q in G), '| challenge', ''.join('ABCD'[q['correct']] for q in C), '| exit', ''.join('ABCD'[q['correct']] for q in E))
print('%d checks, %d equalities recomputed from the page text, %d failed' % (N[0], len(CHECKED), len(FAIL)))
if FAIL:
    for f_ in FAIL: print('  FAILED:', f_)
    sys.exit(1)
print('%d checks passed' % N[0])
