#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Complex Numbers, Matrices and Vectors.

Usage:
    python3 verify_act_complex_matrices_vectors.py

It imports build_act_complex_matrices_vectors.py (same folder) and checks, with sympy:
  1. every formula on the sheet that states an equality between numbers, complex numbers, matrices or vectors
     (rules, worked steps, explanations, solutions, common mistakes);
  2. every answer key, recomputed from the question itself, and every answer choice (four different choices,
     only one of them equal to the recomputed answer);
  3. every typed answer, through a Python copy of the sheet's grader, with several ways of typing it;
  4. the figures: plotted points, arrows and labels against the numbers in the questions;
  5. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import math, os, re, sys
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_complex_matrices_vectors as B

I = sp.I
FAIL = []
N = [0]


def ok(label, cond, extra=''):
    N[0] += 1
    if not cond:
        FAIL.append(label)
        print('FAIL', label, extra)


# ───────────────────────── TeX to sympy ─────────────────────────
TR = standard_transformations + (implicit_multiplication_application,)
UI, UJ = sp.Matrix([1, 0]), sp.Matrix([0, 1])
LETTERS = {c: sp.Symbol(c, real=True) for c in 'abcdeghkmnprxyz'}


def inner(tex, cmd):
    """Find \\cmd{...} with balanced braces; returns (start, end, body) or None."""
    k = tex.find(cmd + '{')
    if k < 0:
        return None
    j = k + len(cmd) + 1
    depth = 1
    while depth:
        depth += {'{': 1, '}': -1}.get(tex[j], 0)
        j += 1
    return k, j, tex[k + len(cmd) + 1:j - 1]


class Skip(Exception):
    pass


def to_obj(tex, env=None):
    """One side of a formula as a sympy object (a number, a matrix, or a vector as a column matrix)."""
    given = dict(env or {})
    env = dict(given)
    t = tex.replace('&amp;', '&').replace('{,}', '').replace('\\\\', ' ROWSEP ').replace(r'\ ', ' ').replace(r'\,', ' ').replace('&nbsp;', ' ')
    t = re.sub(r'(?<![\^_a-zA-Z}])\{(-\d+)\}', r'(\1)', t)      # {-4}: braces that only make a minus sign unary
    t = t.replace(r'\left', '').replace(r'\right', '').replace(r'\cdot', '*').replace(r'\times', '*').replace(r'\tfrac', r'\dfrac').replace(r'\frac', r'\dfrac')
    for bad in (r'\pm', r'\cdots', r'\text', r'\approx', r'\overrightarrow', r'\overline', r'\circ', '_'):
        if bad in t:
            raise Skip(bad)

    def stash(obj):
        name = 'OBJ%d' % len(env)
        env[name] = obj
        return ' ' + name + ' '

    # matrices
    for kind in ('bmatrix', 'vmatrix'):
        while True:
            m = re.search(r'\\begin\{%s\}(.*?)\\end\{%s\}' % (kind, kind), t, flags=re.S)
            if not m:
                break
            rows = [[to_obj(c.strip(), given) for c in r.split('&')] for r in m.group(1).split('ROWSEP')]
            mat = sp.Matrix(rows)
            t = t[:m.start()] + stash(mat.det() if kind == 'vmatrix' else mat) + t[m.end():]
    # vectors
    while True:
        m = re.search(r'\\langle(.*?)\\rangle', t)
        if not m:
            break
        parts = [to_obj(c.strip(), given) for c in m.group(1).split(',')]
        t = t[:m.start()] + stash(sp.Matrix(parts)) + t[m.end():]
    t = t.replace(r'\mathbf{i}', stash(UI)).replace(r'\mathbf{j}', stash(UJ))
    t = re.sub(r'\\mathbf\{([uvw])\}', lambda m: ' vec_%s ' % m.group(1), t)
    # fractions and roots, innermost last
    for cmd, fmt in ((r'\dfrac', None), (r'\sqrt', ' sqrt(%s)')):
        while True:
            hit = inner(t, cmd)
            if not hit:
                break
            k, j, body = hit
            if cmd == r'\dfrac':
                assert t[j] == '{', t
                depth, e = 1, j + 1
                while depth:
                    depth += {'{': 1, '}': -1}.get(t[e], 0)
                    e += 1
                t = t[:k] + '((%s)/(%s))' % (body, t[j + 1:e - 1]) + t[e:]
            else:
                t = t[:k] + fmt % body + t[j:]
    t = re.sub(r'\^\{([^{}]*)\}', r'**(\1)', t)
    t = re.sub(r'\^(\w)', r'**\1', t)
    t = re.sub(r'\\det\s*(OBJ\d+)', r'det(\1)', t)
    # absolute value bars (not nested)
    t = re.sub(r'\|([^|]+)\|', r'Abs(\1)', t)
    if '\\' in t or '{' in t or '|' in t:
        raise Skip('unparsed: ' + t)
    local = dict(LETTERS)
    local.update(i=I, sqrt=sp.sqrt, Abs=lambda z: sp.Abs(z) if not isinstance(z, sp.MatrixBase) else z.norm(), det=lambda m_: m_.det(),
                 vec_u=sp.Symbol('vec_u'), vec_v=sp.Symbol('vec_v'), vec_w=sp.Symbol('vec_w'))
    local.update(env)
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
    if isinstance(a, sp.MatrixBase) or isinstance(b, sp.MatrixBase):
        if not (isinstance(a, sp.MatrixBase) and isinstance(b, sp.MatrixBase)):
            # a 1 x 1 matrix equals its entry
            a = a[0] if isinstance(a, sp.MatrixBase) and a.shape == (1, 1) else a
            b = b[0] if isinstance(b, sp.MatrixBase) and b.shape == (1, 1) else b
            if isinstance(a, sp.MatrixBase) or isinstance(b, sp.MatrixBase):
                return False
            return sp.simplify(a - b) == 0
        return a.shape == b.shape and (a - b).applyfunc(sp.simplify) == sp.zeros(*a.shape)
    return sp.simplify(sp.expand(a - b)) == 0


def formulas(s):
    return re.findall(r'(?<!\\)\$([^$]+)\$', s)


def split_top(tex, sep='='):
    """Split on = outside braces and matrix environments."""
    out, depth, cur, k = [], 0, '', 0
    while k < len(tex):
        if tex.startswith(r'\begin', k): depth += 1
        if tex.startswith(r'\end', k): depth -= 1
        ch = tex[k]
        if ch == '{': depth += 1
        if ch == '}': depth -= 1
        if ch == sep and depth == 0:
            out.append(cur); cur = ''
        else:
            cur += ch
        k += 1
    out.append(cur)
    return out


CHECKED, EQUATIONS, SKIPPED = [], [], []


def check_formulas(label, s):
    """Every formula in s that is a chain of equalities: all sides must be equal. A side with letters is checked as an
    identity; if it is not an identity it is an equation, which the targeted checks below must cover."""
    # a long chain is printed as two or three formulas so a phone can wrap it: "$A$ $= B$" is checked as "A = B"
    s = re.sub(r'\$(?:\s|<br>|<span class="nw">)*\$(?=\s*=)', ' ', s)
    for f in formulas(s):
        if '=' not in f:
            continue
        sides = split_top(f)
        if len(sides) < 2 or any(not x.strip() for x in sides):
            SKIPPED.append((label, f, 'blank side'))
            continue
        if re.match(r'^[A-Z]$', sides[0].strip()) and len(sides) == 2:          # a definition such as S = [matrix]
            EQUATIONS.append((label, f))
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
        ok('%s: prints %s' % (label, n), n in s or n.rstrip('$') in s, n)


def approx(label, value, shown, places, s):
    """The rounded value is right, and it is printed."""
    ok('%s: %s rounds to %s' % (label, value, shown), round(float(value), places) == float(shown), float(value))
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


def parse_complex(raw):
    s = normalize_ans(raw).lower().replace('*', '')
    if 'i' not in s:
        return None
    terms = re.findall(r'[+-]?[^+-]+', s)
    if not terms or ''.join(terms) != s:
        return None
    re_, im = 0.0, 0.0
    for t in terms:
        sign = 1
        if t[0] == '-': sign, t = -1, t[1:]
        elif t[0] == '+': t = t[1:]
        if 'i' in t:
            c = t.replace('i', '', 1)
            if 'i' in c: return None
            v = 1.0 if c == '' else parse_val('1' + c if c[0] == '/' else c)
            if v is None: return None
            im += sign * v
        else:
            v = parse_val(t)
            if v is None: return None
            re_ += sign * v
    return [re_, im]


def parse_vec(raw):
    s = re.sub(r'\s+', '', re.sub('[−–]', '-', '' if raw is None else str(raw)))
    m = re.match(r'^[<⟨(\[]?([^<>⟨⟩()\[\]]+)[>⟩)\]]?$', s)
    if not m or ',' not in m.group(1):
        return None
    out = []
    for p in m.group(1).split(','):
        v = parse_val(p)
        if v is None: return None
        out.append(v)
    return out


def same_parts(a, b):
    return bool(a) and bool(b) and len(a) == len(b) and all(abs(x - y) <= 1e-9 for x, y in zip(a, b))


def answer_matches(raw, accept):
    val = normalize_ans(raw)
    if val in accept:
        return True
    first = str(accept[0])
    if re.search('[<⟨]', first):
        pv = parse_vec(raw)
        return any(same_parts(pv, parse_vec(a)) for a in accept)
    if 'i' in first:
        rv = parse_val(raw)
        pc = parse_complex(raw) or (None if rv is None else [rv, 0.0])
        return any(same_parts(pc, parse_complex(a)) for a in accept)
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
    first = accept[0]
    if re.search('[<⟨]', first):
        got = parse_vec(first)
        ok('%s: key %s is the recomputed vector' % (label, first), same_parts(got, [float(v) for v in value]), (got, value))
    elif 'i' in first:
        got = parse_complex(first)
        z = sp.sympify(value)
        ok('%s: key %s is the recomputed complex number' % (label, first), same_parts(got, [float(sp.re(z)), float(sp.im(z))]), (got, z))
    else:
        got = parse_val(first)
        ok('%s: key %s is the recomputed value' % (label, first), got is not None and abs(got - float(value)) < 1e-9, (got, value))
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
            ok('%s: choices %s and %s differ' % (label, 'ABCD'[a], 'ABCD'[b]), (not same(objs[a], objs[b])) if both else objs[a] != objs[b])
    if value is not None:
        ok('%s: keyed choice %s equals the recomputed answer' % (label, 'ABCD'[correct]),
           not isinstance(objs[correct], str) and same(objs[correct], value), (objs[correct], value))
        for k, o in enumerate(objs):
            if k != correct and not isinstance(o, str):
                ok('%s: choice %s is not the answer' % (label, 'ABCD'[k]), not same(o, value))
    return objs


def mats(s):
    """All matrices printed in s, in order."""
    return [to_obj(m.group(0)) for m in re.finditer(r'\\begin\{bmatrix\}.*?\\end\{bmatrix\}', s, flags=re.S)]


def Mx(*rows):
    return sp.Matrix([list(r) for r in rows])


def Vc(*parts):
    return sp.Matrix(list(parts))


# ───────────────────────── 1. every equality printed on the sheet ─────────────────────────
check_formulas('rules', B.RULES)
for k, s in enumerate(B.STEPS, 1):
    for key in ('rule', 'say', 'prob', 'sol', 'trap'):
        check_formulas('step %d %s' % (k, key), s[key])
    check_formulas('step %d quick check' % k, s['micro']['q'] + ' ' + s['micro']['exp'])
for si, sec in enumerate(B.FLUENCY):
    for ii, it in enumerate(sec['items']):
        check_formulas('skill %s%d' % ('ABCDE'[si], ii + 1), it['exp'])
for name, qs in (('practice', B.GAUNTLET), ('challenge', B.CHALLENGE)):
    for k, q in enumerate(qs, 1):
        check_formulas('%s %d' % (name, k), q['stem'] + ' ' + q['sol'])
        check_formulas('%s %d trap' % (name, k), q['trap'])
for k, q in enumerate(B.EXIT, 1):
    check_formulas('exit %d' % k, q['q'] + ' ' + q['exp'])

# equations: each line of algebra must hold for the values the solution reports (the common-mistake boxes are left out,
# because they show the work of a mistake on purpose)
_x, _y, _a, _b = 'x', 'y', 'a', 'b'
KNOWN = {
    'rules': [{'x': 7, 'y': 12}, {'x': 11}, {'x': 3 + 2 * I}, {'x': 3 - 2 * I},
              {'vec_u': 6 * UI - UJ, 'vec_v': -2 * UI + 5 * UJ},
              {'A': sp.Matrix([[4, 1], [-2, 3]]), 'B': sp.Matrix([[3, -6], [5, 2]])}],
    'step 3 prob': [{'A': sp.Matrix([[2, -1], [4, 3]]), 'B': sp.Matrix([[5, 6], [-2, 1]])}],
    'step 3 sol': [{'A': sp.Matrix([[2, -1], [4, 3]]), 'B': sp.Matrix([[5, 6], [-2, 1]])}],
    'step 5 sol': [{'vec_u': sp.Matrix([5, 4]), 'vec_v': sp.Matrix([7, 1])}],
    'step 8 sol': [{'x': 7, 'a': 7, 'b': 6, 'c': 2, 'd': 5}],
    'step 8 quick check': [{'a': 9, 'b': 4, 'c': 5, 'd': 3}],
    'skill D4': [{'a': 7, 'b': 3, 'c': 4, 'd': 2}],
    'practice 3': [{'vec_u': sp.Matrix([4, -1]), 'vec_v': sp.Matrix([-3, 5])}],
    'practice 3 trap': [{'vec_u': sp.Matrix([4, -1]), 'vec_v': sp.Matrix([-3, 5])}],
    'practice 7': [{'S': sp.Matrix([[20, 15, 30], [25, 10, 40]]), 'P': sp.Matrix([3, 4, 2])}],
    'practice 8': [{'a': 4, 'b': -3, 'c': 2, 'd': 5}],
    'practice 8 trap': [{'a': 4, 'b': -3, 'c': 2, 'd': 5}],
    'challenge 1': [{'a': 5, 'b': 3}],
    'challenge 3': [{'a': 2, 'b': 4}],
    'challenge 4': [{'vec_u': sp.Matrix([2, -3]), 'vec_v': sp.Matrix([-4, 7])}],
    'challenge 5': [{'x': 4, 'a': 4, 'b': 5, 'c': 4, 'd': 5}, {'x': -5, 'a': -5, 'b': 5, 'c': 4, 'd': -4}],
}
LEFT = []
for label, f in EQUATIONS:
    verdict = None
    for env in KNOWN.get(label, []):
        try:
            objs = [to_obj(x, env) for x in split_top(f)]
        except Skip:
            continue
        if any(free(o) for o in objs):
            continue
        if all(same(objs[k], objs[k + 1]) for k in range(len(objs) - 1)):
            verdict = True
            break
        verdict = False
    if verdict is None:
        LEFT.append((label, f))
    else:
        CHECKED.append((label, f + '   (with the reported values)'))
        ok('%s: %s holds for the reported values' % (label, f), verdict)

# ───────────────────────── 2. rules page: targeted checks ─────────────────────────
R = B.RULES
# the cycle of powers, read from the table on the page
tbl = re.search(r'<table class="cases">.*?</table>', R, flags=re.S).group(0)
head = [re.sub(r'<[^>]+>|\$', '', c) for c in re.findall(r'<th>(.*?)</th>', tbl)]
row = [re.sub(r'<[^>]+>|\$', '', c) for c in re.findall(r'<td[^>]*>(.*?)</td>', tbl)]
ok('rule 1 table has five columns', len(head) == 5 and len(row) == 5, (head, row))
for rem, val in zip(head[1:], row[1:]):
    ok('rule 1 table: remainder %s gives %s' % (rem, val), same(I ** (int(rem) if int(rem) else 4), to_obj(val)))
for n, val in ((23, -I), (10, -1), (12, 1), (326, -1)):
    ok('rule 1: i^%d' % n, sp.simplify(I ** n - val) == 0)
ok('rule 1: 326 and 26 leave the same remainder', 326 % 4 == 26 % 4 == 2)
ok('rule 1: root of -12', sp.simplify(sp.sqrt(-12) - 2 * I * sp.sqrt(3)) == 0)
has('rules', R, r'$i^{23} = i^3 = -i$', r'$-1 + 1 = 0$', r'$i^{326} = -1$', r'2i\sqrt{3}')
# rule 2
ok('rule 2 C', sp.expand((2 + 3 * I) * (4 - I)) == 11 + 10 * I); has('rules', R, '$11 + 10i$')
ok('rule 2 D', sp.expand((1 + 4 * I) ** 2) == -15 + 8 * I)
# rule 3
A3, B3 = Mx((4, 1), (-2, 3)), Mx((3, -6), (5, 2))
m3 = mats(re.search(r'Example C</span>(.*?)</div>', R[R.index('Adding matrices and multiplying by a number'):], flags=re.S).group(1))
ok('rule 3 C: the four matrices', m3 == [A3, B3, 2 * A3, 2 * A3 - B3], m3)
ok('rule 3 D: x = 7 and y = 12', sp.solve([LETTERS['x'] - 7, LETTERS['y'] - 2 - 10], [LETTERS['x'], LETTERS['y']]) == {LETTERS['x']: 7, LETTERS['y']: 12})
has('rules', R, '$x = 7$', '$y = 12$')
# rule 4
r4 = R[R.index('Multiplying two matrices'):R.index('Vector components, sums and length')]
mB = mats(re.search(r'Example B</span>(.*?)</div>', r4, flags=re.S).group(1))
ok('rule 4 B: product', mB[0] * mB[1] == mB[2] == Mx((3, 4), (11, 8)), mB)
mD = mats(re.search(r'Example D</span>(.*?)</div>', r4, flags=re.S).group(1))
ok('rule 4 D: column times row', mD[0] * mD[1] == mD[2] and mD[2].shape == (2, 2), mD)
ok('rule 4 C: dimensions', sp.zeros(2, 3) * sp.zeros(3, 4) == sp.zeros(2, 4))
try:
    sp.zeros(3, 4) * sp.zeros(2, 3); ok('rule 4 C: BA is not defined', False)
except Exception:
    ok('rule 4 C: BA is not defined', True)
# rule 5
ok('rule 5 D: vector and length', Vc(10, 14) - Vc(1, 2) == Vc(9, 12) and Vc(9, 12).norm() == 15)
ok('rule 5 E', 6 * UI - UJ + (-2 * UI + 5 * UJ) == 4 * UI + 4 * UJ)
ok('rule 5 note: length of <4, 3>', Vc(4, 3).norm() == 5)
# rule 6
x = LETTERS['x']
ok('rule 6 C', sp.simplify((2 + I) / (3 - I) - (sp.Rational(1, 2) + I / 2)) == 0 and sp.expand((2 + I) * (3 + I)) == 5 + 5 * I)
ok('rule 6 D: solutions of x^2 - 6x + 13', set(sp.solve(x ** 2 - 6 * x + 13, sp.Symbol('x'))) == {3 + 2 * I, 3 - 2 * I} or
   set(sp.roots(sp.Poly(sp.Symbol('t') ** 2 - 6 * sp.Symbol('t') + 13)).keys()) == {3 + 2 * I, 3 - 2 * I})
ok('rule 6 D: discriminant', 36 - 4 * 13 == -16); has('rules', R, r'\sqrt{-16}', '$3 + 2i$ and $3 - 2i$')
ok('rule 6 note: 1/i', sp.simplify(1 / I + I) == 0)
# rule 7
approx('rule 7 A', sp.sqrt(13), '3.6', 1, R)
ok('rule 7 C: distance', sp.Abs((11 + 18 * I) - (-1 + 2 * I)) == 20 and 11 - (-1) == 12 and 18 - 2 == 16)
ok('rule 7 D', sp.Abs(-5 * I) == 5)
# rule 8
ok('rule 8 C: x = 11', sp.solve(Mx((x, 4), (3, 2)).det() - 10, x) == [11]); has('rules', R, '$2x - 12 = 10$', '$x = 11$')
ok('rule 8 D: no inverse', Mx((6, 9), (2, 3)).det() == 0)
# common mistakes
ok('mistake 2', sp.expand((8 + I) - (5 - 6 * I)) == 3 + 7 * I)
ok('mistake 3', sp.simplify(sp.sqrt(-2) * sp.sqrt(-8)) == -4)
mm = mats(R[R.index('multiplying matrices entry by entry'):R.index('reading dimensions as columns by rows')])
ok('mistake 4: product and the entry by entry result', mm[0] * mm[1] == mm[2] and mm[3] == sp.matrix_multiply_elementwise(mm[0], mm[1]) and mm[2] != mm[3], mm)
ok('mistake 6', Mx((7, -2), (3, 1)).det() == 13)
ok('mistake 7', Vc(3, 4) + Vc(-3, 4) == Vc(0, 8) and Vc(3, 4).norm() == 5 == Vc(-3, 4).norm() and Vc(0, 8).norm() == 8)
ok('mistake 8', sp.conjugate(-2 + 5 * I) == -2 - 5 * I)
n_rules = len(re.findall(r'<div class="ref-rule(?: ess)?">', R)); n_ess = len(re.findall(r'<div class="ref-rule ess"', R)); n_cases = len(re.findall(r'<div class="ref-case"', R))
ok('8 rules, 5 starred, 8 common mistakes', (n_rules, n_ess, n_cases) == (8, 5, 8), (n_rules, n_ess, n_cases))
ok('starred rules come first', [m.group(1) for m in re.finditer(r'<div class="ref-rule( ess)?">', R)] == [' ess'] * 5 + [None] * 3)

# ───────────────────────── 3. worked steps ─────────────────────────
S = B.STEPS
ok('8 steps, the first five starred', len(S) == 8 and [s['ess'] for s in S] == [True] * 5 + [False] * 3 and B.LAST_STARRED_STEP_INDEX == 4)
for k, s in enumerate(S, 1):
    ok('step %d is named for rule %d' % (k, k), s['name'].startswith('Rule %d: ' % k))
    name = re.search(r'Rule %d</span><span class="rname">(.*?)</span>' % k, R).group(1)
    ok('step %d name matches the rule name' % k, s['name'] == 'Rule %d: %s' % (k, name), (s['name'], name))
    ok('step %d solution starts with the givens' % k, s['sol'].startswith('<strong>Given:</strong>'))
# step 1
ok('step 1', sp.simplify(I ** 43 + I ** 66 - (-1 - I)) == 0 and 43 % 4 == 3 and 66 % 4 == 2)
has('step 1', S[0]['prob'] + S[0]['sol'], '$i^{43} + i^{66}$', '$i^{43} + i^{66} = -1 - i$')
typed('step 1 quick check', S[0]['micro']['accept'], I ** 31, ['-i', '−i', '-I', '0-i', '- i'], ['i', '-1', '1', '31', ''])
has('step 1 quick check', S[0]['micro']['q'], 'i^{31}')
# step 2
z = sp.expand((3 - 2 * I) * (5 + 4 * I)); ok('step 2', z == 23 + 2 * I); has('step 2', S[1]['sol'], '= 23 + 2i$'); has('step 2', S[1]['prob'], '$(3 - 2i)(5 + 4i)$')
ok('step 2 common mistake value', 15 - 8 == 7); has('step 2', S[1]['trap'], '$7 + 2i$')
zq = to_obj(formulas(S[1]['micro']['q'])[0].rstrip(' ='))
typed('step 2 quick check', S[1]['micro']['accept'], sp.expand(zq), ['15-16i', '15 - 16i', '-16i+15', '15-16I', '15 −16i'], ['15+16i', '16-15i', '9-16i', '15', '-16i', '15-16'])
# step 3
A, Bm = mats(S[2]['prob'])
ok('step 3 givens', A == Mx((2, -1), (4, 3)) and Bm == Mx((5, 6), (-2, 1)))
ms = mats(S[2]['sol'])
ok('step 3 solution matrices', ms == [3 * A, 2 * Bm, 3 * A - 2 * Bm], ms)
ok('step 3 common mistake', (3 * A - 2 * Bm)[1, 0] == 16 and 12 - 4 == 8)
typed('step 3 quick check', S[2]['micro']['accept'], (A + Bm)[0, 1], ['5', '5.0'], ['-5', '7', '6'])
# step 4
P4, Q4 = mats(S[3]['prob'])
m4 = mats(S[3]['sol'])
ok('step 4 product', m4 == [P4 * Q4] and P4 * Q4 == Mx((13, -3), (15, 3)), m4)
ok('step 4 common mistake matrix', mats(S[3]['trap']) == [sp.matrix_multiply_elementwise(P4, Q4)])
mq = S[3]['micro']; shape = (sp.zeros(3, 2) * sp.zeros(2, 4)).shape
ok('step 4 quick check key', mq['opts'][mq['correct']] == r'$%d \times %d$' % shape and len(set(mq['opts'])) == 4, shape)
has('step 4 quick check', mq['q'], r'$3 \times 2$', r'$2 \times 4$')
# step 5
u, v = Vc(5, 4) - Vc(0, 0), Vc(12, 5) - Vc(5, 4)
ok('step 5', v == Vc(7, 1) and u + v == Vc(12, 5) and (u + v).norm() == 13)
approx('step 5 length of u', u.norm(), '6.4', 1, S[4]['trap']); approx('step 5 length of v', v.norm(), '7.1', 1, S[4]['trap'])
approx('step 5 total of the lengths', u.norm() + v.norm(), '13.5', 1, S[4]['trap'])
has('step 5', S[4]['trap'], r'\sqrt{41}', r'\sqrt{50}')
vq = formulas(S[4]['micro']['q'])[0].rstrip(' =')
typed('step 5 quick check', S[4]['micro']['accept'], list(to_obj(vq)), ['<4,-8>', '<4, -8>', '(4,-8)', '4,-8', '⟨4, −8⟩', '[4,-8]'], ['<4,8>', '<-8,4>', '<8,6>', '4-8', '<4-8>', '<4,-8,0>', ''])
# step 6
zt, zb = 2 + 9 * I, 4 + I
ok('step 6', sp.simplify(zt / zb - (1 + 2 * I)) == 0 and sp.expand(zt * sp.conjugate(zb)) == 17 + 34 * I and sp.expand(zb * sp.conjugate(zb)) == 17)
has('step 6', S[5]['prob'] + S[5]['sol'], r'\dfrac{2 + 9i}{4 + i}', r'= 1 + 2i$')
typed('step 6 quick check', S[5]['micro']['accept'], sp.expand((6 + 5 * I) * (6 - 5 * I)), ['61', '61.0'], ['11', '36', '-61', '61i'])
# step 7
z1, z2 = -3 + I, 5 + 7 * I
ok('step 7', sp.Abs(z2 - z1) == 10 and sp.re(z2 - z1) == 8 and sp.im(z2 - z1) == 6)
approx('step 7 common mistake', sp.Abs(z2) - sp.Abs(z1), '5.4', 1, S[6]['trap']); has('step 7', S[6]['trap'], r'\sqrt{74} - \sqrt{10}')
ok('step 7 roots in the common mistake', sp.Abs(z2) == sp.sqrt(74) and sp.Abs(z1) == sp.sqrt(10))
typed('step 7 quick check', S[6]['micro']['accept'], sp.Abs(-9 + 40 * I), ['41'], ['31', '49', '-41', '1681'])
# step 8
sol8 = sp.solve(mats(S[7]['prob'])[1].det() - 23, x)
ok('step 8', sol8 == [7], sol8); has('step 8', S[7]['sol'], '$x = 7$'); has('step 8', S[7]['prob'], '$23$')
ok('step 8 common mistake', sp.solve(5 * x + 12 - 23, x) == [sp.Rational(11, 5)])
typed('step 8 quick check', S[7]['micro']['accept'], mats(S[7]['micro']['q'])[0].det(), ['7'], ['47', '-7', '17'])

# ───────────────────────── 4. Skill Practice ─────────────────────────
F = B.FLUENCY
ok('5 sections of 4', len(F) == 5 and all(len(s['items']) == 4 for s in F))


def fq(si, ii):
    return F[si]['items'][ii]


def stem_obj(it):
    return to_obj(formulas(it['q'])[0].rstrip(' ='))


typed('skill A1', fq(0, 0)['accept'], stem_obj(fq(0, 0)), ['-1', '−1', '-1.0'], ['1', 'i', '-i'])
typed('skill A2', fq(0, 1)['accept'], stem_obj(fq(0, 1)), ['i', 'I', '1i', '0+i'], ['-i', '1', '-1', '101i'])
typed('skill A3', fq(0, 2)['accept'], stem_obj(fq(0, 2)), ['9i', '9 i', '0+9i', '9I'], ['9', '-9i', '81i', '-9'])
typed('skill A4', fq(0, 3)['accept'], stem_obj(fq(0, 3)), ['-10'], ['10', '10i', '-10i', '100'])
typed('skill B1', fq(1, 0)['accept'], stem_obj(fq(1, 0)), ['6+6i', '6i+6', '6 + 6 i'], ['6-6i', '10+12i', '6', '6i', '12'])
typed('skill B2', fq(1, 1)['accept'], stem_obj(fq(1, 1)), ['-6+7i', '7i-6', '−6 + 7i'], ['-6+3i', '6+7i', '8+3i', '-6-7i'])
typed('skill B3', fq(1, 2)['accept'], sp.expand(stem_obj(fq(1, 2))), ['1+13i', '13i+1'], ['11+13i', '6+13i', '6+5i', '1-13i'])
typed('skill B4', fq(1, 3)['accept'], sp.expand(stem_obj(fq(1, 3))), ['21-20i', '-20i+21'], ['29-20i', '25-4i', '21+20i', '25+4i'])
typed('skill C1', fq(2, 0)['accept'], sp.expand(stem_obj(fq(2, 0))), ['53'], ['45', '49', '53i', '-53'])
typed('skill C2', fq(2, 1)['accept'], sp.simplify(stem_obj(fq(2, 1))), ['4-6i', '-6i+4', '4 − 6i'], ['4+6i', '13', '13-26/3i', '-52/5-78/5i', '2-3i'])
typed('skill C3', fq(2, 2)['accept'], stem_obj(fq(2, 2)), ['29'], ['41', '1', '-29', '841'])
fig = B.FIGS[fq(2, 3)['fig']]
P = [p for p in fig['points'] if p.get('label') == 'P']
ok('skill C4 figure: one point P on a complex plane', len(P) == 1 and fig.get('plain') is True)
typed('skill C4', fq(2, 3)['accept'], P[0]['x'] + P[0]['y'] * I, ['-4+3i', '3i-4'], ['3-4i', '-4-3i', '4+3i', '-3+4i', '<-4,3>'])
has('skill C4', fq(2, 3)['exp'], '$(-4, 3)$', '$-4 + 3i$')
m = mats(fq(3, 0)['q']); res = 2 * m[0] + m[1]
typed('skill D1', fq(3, 0)['accept'], res[1, 0], ['-6'], ['6', '10', '-7', '14'])
ok('skill D1 full result', mats(fq(3, 0)['exp']) == [res], res); has('skill D1', fq(3, 0)['q'], 'row $2$, column $1$')
it = fq(3, 1)
ok('skill D2 key: only the sum is defined', it['opts'][it['correct']] == 'Only $A + B$' and len(set(it['opts'])) == 4 and sp.zeros(2, 3) + sp.zeros(2, 3) == sp.zeros(2, 3))
try:
    sp.zeros(2, 3) * sp.zeros(2, 3); ok('skill D2: AB is not defined', False)
except Exception:
    ok('skill D2: AB is not defined', True)
has('skill D2', it['q'], r'$A$ is $2 \times 3$', r'$B$ is $2 \times 3$')
m = mats(fq(3, 2)['q']); res = m[0] * m[1]
typed('skill D3', fq(3, 2)['accept'], res[1, 0], ['24'], ['11', '20', '8', '26'])
ok('skill D3 full product', mats(fq(3, 2)['exp']) == [res], res); has('skill D3', fq(3, 2)['q'], 'row $2$')
typed('skill D4', fq(3, 3)['accept'], mats(fq(3, 3)['q'])[0].det(), ['2'], ['26', '-2', '14'])
typed('skill E1', fq(4, 0)['accept'], list(stem_obj(fq(4, 0))), ['<2,6>', '(2, 6)', '2,6'], ['<16,-14>', '<6,2>', '<2,-6>', '26'])
typed('skill E2', fq(4, 1)['accept'], list(stem_obj(fq(4, 1))), ['<10,-21>', '<10, −21>'], ['<10,-19>', '<14,-21>', '<10,21>', '<1,-6>'])
fig = B.FIGS[fq(4, 2)['fig']]
pa = {p['label']: (p['x'], p['y']) for p in fig['points'] if p.get('label')}
ar = fig['arrows'][0]
ok('skill E3 figure: arrow from A to B', (ar['x1'], ar['y1']) == pa['A'] and (ar['x2'], ar['y2']) == pa['B'], (ar, pa))
typed('skill E3', fq(4, 2)['accept'], [pa['B'][0] - pa['A'][0], pa['B'][1] - pa['A'][1]], ['<5,-4>', '(5,-4)'], ['<-5,4>', '<1,2>', '<3,-1>', '<5,4>'])
has('skill E3', fq(4, 2)['exp'], '$(-2, 3)$', '$(3, -1)$')
ok('skill E3 points in the explanation', pa == {'A': (-2, 3), 'B': (3, -1)})
typed('skill E4', fq(4, 3)['accept'], to_obj(formulas(fq(4, 3)['q'])[0]).norm(), ['37'], ['23', '47', '-37', '1369'])

# ───────────────────────── 5. practice set ─────────────────────────
G = B.GAUNTLET
ok('10 practice questions, all four-choice', len(G) == 10 and all(q['type'] == 'mc' and len(q['options']) == 4 for q in G))
for k, q in enumerate(G, 1):
    ok('practice %d solution starts with the givens' % k, q['sol'].startswith('<strong>Given:</strong>'))


def stem_formula(q, k=-1):
    return [f for f in formulas(q['stem'])][k]


mc('practice 1', G[0]['options'], G[0]['correct'], sp.expand(to_obj(stem_formula(G[0]))))
m = mats(G[1]['stem']); mc('practice 2', G[1]['options'], G[1]['correct'], m[0] - m[1])
o = mc('practice 2 distractors', G[1]['options'], G[1]['correct'], None); ok('practice 2: choice C is the sum', same(o[2], m[0] + m[1]))
fs = formulas(G[2]['stem']); uu, vv = to_obj(fs[0].split('=')[1]), to_obj(fs[1].split('=')[1])
ok('practice 3 asks for 2u + v', fs[2] == r'2\mathbf{u} + \mathbf{v}')
o = mc('practice 3', G[2]['options'], G[2]['correct'], 2 * uu + vv)
ok('practice 3 distractors', same(o[0], uu + vv) and same(o[1], 2 * (uu + vv)) and same(o[3], 2 * uu - vv))
o = mc('practice 4', G[3]['options'], G[3]['correct'], sp.expand(to_obj(stem_formula(G[3]))))
ok('practice 4 distractor A treats -5i^2 as -5', same(o[0], (6 - 5) + (2 - 15) * I))
o = mc('practice 5', G[4]['options'], G[4]['correct'], sp.expand(to_obj(stem_formula(G[4]))))
ok('practice 5 distractors', same(o[2], -1 + I + 1) and same(o[3], I ** 14 + I ** 15))
m = mats(G[5]['stem']); o = mc('practice 6', G[5]['options'], G[5]['correct'], m[0] * m[1])
ok('practice 6 distractors', same(o[0], sp.matrix_multiply_elementwise(m[0], m[1])) and same(o[2], m[1] * m[0]) and same(o[3], m[0] + m[1]))
m = mats(G[6]['stem']); o = mc('practice 7', G[6]['options'], G[6]['correct'], m[0] * m[1])
ok('practice 7 dimensions', m[0].shape == (2, 3) and m[1].shape == (3, 1) and (m[0] * m[1]).shape == (2, 1))
ok('practice 7 distractors', same(o[1], m[0] * sp.diag(*m[1])) and same(o[2], sp.Matrix([sum(m[0] * m[1])])))
has('practice 7', G[6]['sol'], '$180$ dollars', '$195$ dollars')
m = mats(G[7]['stem']); o = mc('practice 8', G[7]['options'], G[7]['correct'], m[1].det())
ok('practice 8 prints the formula', m[0] == sp.Matrix([[LETTERS['a'], LETTERS['b']], [LETTERS['c'], LETTERS['d']]]) and '$ad - bc$' in G[7]['stem'])
a_, b_, c_, d_ = list(m[1]); ok('practice 8 distractors', same(o[0], a_ * b_ - c_ * d_) and same(o[1], a_ * d_ - abs(b_ * c_)) and same(o[2], a_ * c_ - b_ * d_))
zq = to_obj(stem_formula(G[8])); o = mc('practice 9', G[8]['options'], G[8]['correct'], sp.simplify(zq))
ok('practice 9 distractors', same(o[2], sp.Rational(20, 3) + 5 * I) and same(o[2], (20 + 15 * I) / 3) and same(o[3], (22 + 2 + 15 * I) / 5))
fig = B.FIGS[G[9]['fig']]; pa = {p['label']: (p['x'], p['y']) for p in fig['points'] if p.get('label')}; ar = fig['arrows'][0]
ok('practice 10 figure matches the stem', pa == {'A': (-3, 2), 'B': (4, -1)} and (ar['x1'], ar['y1'], ar['x2'], ar['y2']) == (-3, 2, 4, -1), pa)
has('practice 10', G[9]['stem'], '$A(-3, 2)$', '$B(4, -1)$')
ab = Vc(pa['B'][0] - pa['A'][0], pa['B'][1] - pa['A'][1]); o = mc('practice 10', G[9]['options'], G[9]['correct'], ab)
ok('practice 10 distractors', same(o[0], -ab) and same(o[1], Vc(-3 + 4, 2 - 1)) and same(o[2], Vc(*pa['B'])))
ok('practice key', ''.join('ABCD'[q['correct']] for q in G) == 'BACCABADBD', ''.join('ABCD'[q['correct']] for q in G))
ok('practice: starred flags', [q['ess'] for q in G] == [True] * 7 + [False, False, True])

# ───────────────────────── 6. challenge set ─────────────────────────
C = B.CHALLENGE
ok('6 challenge questions', len(C) == 6 and all(len(q['options']) == 4 for q in C))
for k, q in enumerate(C, 1):
    ok('challenge %d solution starts with the givens' % k, q['sol'].startswith('<strong>Given:</strong>'))
a, b = LETTERS['a'], LETTERS['b']
lhs = sp.expand((a + 4 * I) * (2 - I))
sol = sp.solve([sp.re(lhs) - 14, sp.im(lhs) - b], [a, b], dict=True)
ok('challenge 1: a = 5 and b = 3', sol == [{a: 5, b: 3}], sol); has('challenge 1', C[0]['stem'], '$(a + 4i)(2 - i) = 14 + bi$')
mc('challenge 1', C[0]['options'], C[0]['correct'], sp.Integer(3))
total = sp.expand(sum(I ** k for k in range(1, 51)))
ok('challenge 2: the sum', total == -1 + I and 50 == 4 * 12 + 2 and sp.expand(sum(I ** k for k in range(1, 5))) == 0, total)
has('challenge 2', C[1]['stem'], r'$i + i^2 + i^3 + \cdots + i^{50}$')
o = mc('challenge 2', C[1]['options'], C[1]['correct'], total); ok('challenge 2 distractor B is the last term', same(o[1], I ** 50))
m = mats(C[2]['stem']); eqs = list(m[0] * m[1] - m[2]); sol = sp.solve(eqs, [a, b], dict=True)
ok('challenge 3: a = 2 and b = 4', sol == [{a: 2, b: 4}], sol)
o = mc('challenge 3', C[2]['options'], C[2]['correct'], sp.Integer(6)); ok('challenge 3 distractors', same(o[0], -2 + 4) and same(o[2], 2 * 4))
ok('challenge 3 asks for a + b', '$a + b$' in C[2]['stem'])
fs = formulas(C[3]['stem']); uu, vv = to_obj(fs[0].split('=')[1]), to_obj(fs[1].split('=')[1]); w = 3 * uu + 2 * vv
ok('challenge 4', fs[2] == r'3\mathbf{u} + 2\mathbf{v}' and w == Vc(-2, 5), w)
o = mc('challenge 4', C[3]['options'], C[3]['correct'], w.norm()); approx('challenge 4', w.norm(), '5.4', 1, C[3]['sol'])
ok('challenge 4 distractors', same(o[0], w[0] + w[1]) and same(o[1], sp.sqrt(w[1] ** 2 - w[0] ** 2)) and same(o[3], abs(w[0]) + abs(w[1])))
m = mats(C[4]['stem']); roots = sp.solve(m[1].det(), x)
ok('challenge 5: roots -5 and 4', sorted(roots) == [-5, 4], roots)
o = mc('challenge 5', C[4]['options'], C[4]['correct'], sp.Integer(4)); ok('challenge 5 distractors', same(o[1], sp.sqrt(20)) and same(o[2], 5) and same(o[3], 5 * 4))
has('challenge 5', C[4]['stem'], 'positive value', '$ad - bc$')
fig = B.FIGS[C[5]['fig']]; pts = [(p['x'], p['y']) for p in fig['points']]
labs = {l['text']: (l['x'], l['y']) for l in fig['labels'] if l['text'].startswith('z')}
ok('challenge 6 figure', pts == [(-2, 3), (4, -5)] and labs == {'z₁': (-2, 3), 'z₂': (4, -5)} and fig.get('plain') is True, (pts, labs))
zz1, zz2 = -2 + 3 * I, 4 - 5 * I
o = mc('challenge 6', C[5]['options'], C[5]['correct'], sp.expand(zz1 * zz2))
ok('challenge 6 distractors', same(o[0], (-2) * 4 + 3 * (-5) * I) and same(o[2], -8 - 15 + 22 * I) and same(o[3], zz1 + zz2))
has('challenge 6', C[5]['sol'], '$(-2, 3)$', '$(4, -5)$')
ok('challenge key', ''.join('ABCD'[q['correct']] for q in C) == 'ADBCAB', ''.join('ABCD'[q['correct']] for q in C))

# ───────────────────────── 7. exit ticket ─────────────────────────
E = B.EXIT
ok('3 exit questions', len(E) == 3)
o = mc('exit 1', E[0]['opts'], E[0]['correct'], sp.expand(to_obj(formulas(E[0]['q'])[-1])))
ok('exit 1 distractors', same(o[1], 3 + 2 + 7 * I) and same(o[0], (1 + 2 * I) + (3 + I)))
m = mats(E[1]['q']); o = mc('exit 2', E[1]['opts'], E[1]['correct'], m[0] * m[1])
ok('exit 2 distractors', same(o[2], Vc(12 + 6, 19)) and same(o[3], m[0] * sp.diag(*m[1])))
vv = to_obj(formulas(E[2]['q'])[0]); o = mc('exit 3', E[2]['opts'], E[2]['correct'], vv.norm())
ok('exit 3 distractors', same(o[0], 24 - 10) and same(o[2], 10 + 24) and same(o[3], sp.sqrt(24 ** 2 - 10 ** 2)))
ok('exit key', ''.join('ABCD'[q['correct']] for q in E) == 'CAB')

# ───────────────────────── 8. figures ─────────────────────────
FG = B.FIGS
used = set(re.findall(r'data-fig="(\w+)"', R)) | {s['fig'] for s in S if s.get('fig')} | {it['fig'] for sec in F for it in sec['items'] if it.get('fig')} \
    | {q['fig'] for q in G + C if q.get('fig')}
ok('every figure is used and every reference exists', used == set(FG), (used ^ set(FG)))
for name, f in FG.items():
    ok('figure %s has alt text' % name, len(f.get('alt', '')) > 30)
    ok('figure %s: same scale on both axes' % name, abs((f['w'] - 44) / (f['xmax'] - f['xmin']) - (f['h'] - 44) / (f['ymax'] - f['ymin'])) < 0.6)
    ok('figure %s fits a phone without shrinking below 80 percent' % name, f['w'] <= 392, f['w'])
    box = lambda px, py: f['xmin'] <= px <= f['xmax'] and f['ymin'] <= py <= f['ymax']
    ok('figure %s: everything is inside the frame' % name, all(box(p['x'], p['y']) for p in f.get('points', [])) and
       all(box(a['x1'], a['y1']) and box(a['x2'], a['y2']) for a in f.get('arrows', [])) and all(box(g['x1'], g['y1']) and box(g['x2'], g['y2']) for g in f.get('segs', [])))
    for t in f.get('ticks', []):
        v = t.get('x', t.get('y'))
        want = (B.imag(v) if (f.get('plain') and 'y' in t) else B.num(v))
        ok('figure %s: tick at %s is labeled %s' % (name, v, want), t['label'] == want and float(v).is_integer(), t)
    ok('figure %s: no arrow or segment runs through a tick label' % name, not any(B.tick_hit(f, t) for t in f.get('ticks', [])))
    ok('figure %s: at least two tick labels on each axis' % name, sum('x' in t for t in f['ticks']) >= 2 and sum('y' in t for t in f['ticks']) >= 2, f['ticks'])
    ok('figure %s: complex plane names its axes' % name, (not f.get('plain')) or {'real axis', 'imaginary axis'} <= {l['text'] for l in f['labels']})
f = FG['r_vec']; a = f['arrows'][0]
ok('rule 5 first figure: the vector <4, 3>', (a['x2'] - a['x1'], a['y2'] - a['y1']) == (4, 3) and {l['text'] for l in f['labels']} >= {'4', '3', '⟨4, 3⟩', 'length 5'})
f = FG['r_sum']; a = {x['cls']: x for x in f['arrows']}
ok('rule 5 second figure: tip to tail', (a['vec']['x2'], a['vec']['y2']) == (a['vec2']['x1'], a['vec2']['y1']) == (3, 7) and (a['vec3']['x1'], a['vec3']['y1'], a['vec3']['x2'], a['vec3']['y2']) == (0, 0, 8, 5)
   and (a['vec2']['x2'], a['vec2']['y2']) == (8, 5))
ok('rule 5 second figure matches example A', Vc(3, 7) + Vc(5, -2) == Vc(8, 5))
f = FG['r_plane']; pts = {(p['x'], p['y']) for p in f['points']}; labs = {l['text']: (l['x'], l['y']) for l in f['labels']}
ok('rule 7 figure', pts == {(3, 2), (3, -2), (-4, 1)} and labs['3 + 2i'] == (3, 2) and labs['3 − 2i'] == (3, -2) and labs['−4 + i'] == (-4, 1) and '√13' in labs, labs)
f = FG['s5']; a = {x['cls']: x for x in f['arrows']}
ok('step 5 figure', (a['vec']['x1'], a['vec']['y1'], a['vec']['x2'], a['vec']['y2']) == (0, 0, 5, 4) and (a['vec2']['x1'], a['vec2']['y1'], a['vec2']['x2'], a['vec2']['y2']) == (5, 4, 12, 5)
   and (a['vec3']['x2'], a['vec3']['y2']) == (12, 5) and {l['text'] for l in f['labels']} >= {'(5, 4)', '(12, 5)', 'u', 'v'})
f = FG['s7']; pts = [(p['x'], p['y']) for p in f['points']]; labs = {l['text']: (l['x'], l['y']) for l in f['labels']}
ok('step 7 figure', pts == [(-3, 1), (5, 7)] and labs['−3 + i'] == (-3, 1) and labs['5 + 7i'] == (5, 7) and '8' in labs and '6' in labs, labs)

# ───────────────────────── 9. structure, repeated data, wording ─────────────────────────
every = [R] + [s[k] for s in S for k in ('name', 'rule', 'say', 'prob', 'sol', 'trap')] + [s['micro']['q'] + s['micro']['exp'] for s in S] \
    + [it['q'] + it['exp'] for sec in F for it in sec['items']] + [q['stem'] + q['sol'] + q['trap'] for q in G + C] + [q['q'] + q['exp'] for q in E] \
    + [o for q in G + C for o in q['options']] + [o for q in E for o in q['opts']]
for k, s in enumerate(every):
    ok('text %d: dollar signs are paired' % k, len(re.findall(r'(?<!\\)\$', s)) % 2 == 0, s[:80])
    ok('text %d: braces are balanced' % k, s.count('{') == s.count('}'), s[:80])
    ok('text %d: matrix environments are closed' % k, s.count(r'\begin{') == s.count(r'\end{'), s[:80])
    ok('text %d: no em dash, no exclamation point' % k, chr(8212) not in s and '!' not in re.sub(r'\$[^$]*\$', '', s), s[:80])
    ok('text %d: no control character (a TeX command written without a raw string)' % k,
       re.search(r'[\x00-\x09\x0b-\x1f]' if k == 0 else r'[\x00-\x1f]', s) is None and not any(re.search(r'[\x00-\x1f]', m) for m in formulas(s)), repr(s[:80]))
    for m in formulas(s):
        bare = re.sub(r'\\text\{[^}]*\}', ' ', m)
        bare = re.sub(r'\\(?:begin|end)\{[a-z]+\}', ' ', bare)
        bare = re.sub(r'\\[a-zA-Z]+', ' ', bare).replace('&amp;', ' ')
        ok('text %d: no TeX command is missing its backslash in %s' % (k, m[:40]), re.search(r'[a-zA-Z]{3,}', bare) is None, bare)
    ok('text %d: no bare ampersand inside a matrix' % k, re.search(r'&(?!amp;|nbsp;|#\d+;|lt;|gt;|bull;)', s) is None, s[:80])
# no question setup is used twice
setups = []
for label, s in [('step %d' % (k + 1), x['prob']) for k, x in enumerate(S)] + [('step %d quick check' % (k + 1), x['micro']['q']) for k, x in enumerate(S)] \
        + [('skill %d.%d' % (si, ii), it['q']) for si, sec in enumerate(F) for ii, it in enumerate(sec['items'])] \
        + [('practice %d' % (k + 1), q['stem']) for k, q in enumerate(G)] + [('challenge %d' % (k + 1), q['stem']) for k, q in enumerate(C)] \
        + [('exit %d' % (k + 1), q['q']) for k, q in enumerate(E)]:
    key = tuple(f for f in formulas(s.replace(B.DET_NOTE, '')) if re.search(r'\d', f) and len(f) > 6 and f != 'i^2 = -1')
    setups.append((label, key))
flat = [(label, f) for label, key in setups for f in set(key)]
seen = {}
for label, f in flat:
    if f in seen and seen[f] != label and not (seen[f].startswith('step 3') and label.startswith('step 3')):
        ok('question data used twice: %s in %s and %s' % (f, seen[f], label), False)
    seen.setdefault(f, label)
ok('question data: %d distinct formulas with numbers across %d questions' % (len(seen), len(setups)), len(seen) >= 40, len(seen))
# typed answers that are complex numbers or vectors show a readable key
for label, acc in [('step %d' % (k + 1), s['micro'].get('accept')) for k, s in enumerate(S)] + [('skill', it.get('accept')) for sec in F for it in sec['items']]:
    if acc:
        ok('%s: the key %s has no markup characters' % (label, acc[0]), not re.search(r'[<>&$\\]', acc[0]))

# ───────────────────────── report ─────────────────────────
if '-v' in sys.argv:
    print('\nEqualities checked (%d):' % len(CHECKED))
    for label, f in CHECKED: print('  ', label, '|', f)
print('\nFormulas with letters left to the targeted checks and to reading (%d): general patterns, and the work shown in common-mistake boxes:' % len(LEFT))
for label, f in LEFT: print('  ', label, '|', f)
print('\nFormulas with = that were not parsed (%d):' % len(SKIPPED))
for label, f, why in SKIPPED: print('  ', label, '|', f, '|', why[:50])
print('\nAnswer keys: practice', ''.join('ABCD'[q['correct']] for q in G), '| challenge', ''.join('ABCD'[q['correct']] for q in C), '| exit', ''.join('ABCD'[q['correct']] for q in E))
print('%d checks, %d equalities recomputed from the page text, %d failed' % (N[0], len(CHECKED), len(FAIL)))
if FAIL:
    for f in FAIL: print('  FAILED:', f)
    sys.exit(1)
print('%d checks passed' % N[0])
