#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Coordinate Geometry and Conics, and reads every figure back from its drawing.

Usage:
    python3 verify_act_coordinate_geometry_conics.py        (add -v to list every equality that was recomputed)

It imports build_act_coordinate_geometry_conics.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers, points or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy;
  2. every distance, midpoint, center, radius, vertex, intercept and image point that the sheet states, against a value
     that this script finds on its own from the points and equations printed in the question (a reflection is found as
     the mirror image across its line, and a rotation with the rotation matrix, not with the rules on the sheet);
     every area enclosed by lines, against the area inside the corners where the lines meet: each corner is found by
     solving two equations, and the area comes from the corners alone, not from the base and height on the sheet;
  3. every equation of a circle, a parabola, an ellipse or a line: it must be the same curve as the one this script
     builds from the center, radius, vertex or points that the text gives;
  4. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  5. every typed answer, through a Python copy of the sheet's grader;
  6. the 16 figures, read back from the coordinates that are drawn: the grid lines and the numbers along the axes,
     each point at the coordinates its label and its question give, each circle, parabola, ellipse and line on its
     equation, each shaded region with its corners where the lines meet, and each labeled length at the length its
     label says;
  7. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_coordinate_geometry_conics as B

LETTER_NAMES = 'xyhkrabcpqst'                               # letters that stand for numbers on this sheet (p, q, s and t stand in for x_1, y_1, x_2 and y_2)
NAME_SIDES = [r'[A-Z]{2}', r'd', r'M']                      # a side that only names a length or a point: AB, d, M
NOTATION = []
PRE = [(r'x_1', 'p'), (r'y_1', 'q'), (r'x_2', 's'), (r'y_2', 't'),       # the coordinates of two points
       (r'ax', 'a*x'), (r'bx', 'b*x')]                                   # two letters side by side are a product
FAIL = []
N = [0]


def ok(label, cond, extra=''):
    N[0] += 1
    if not cond:
        FAIL.append(label)
        print('FAIL', label, extra)


# ───────────────────────── TeX to sympy ─────────────────────────
TR = standard_transformations + (implicit_multiplication_application, rationalize)
LETTERS = {c: sp.Symbol(c, positive=True) for c in LETTER_NAMES}
R = sp.Rational
F = Fraction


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


_OBJ = {}                                                     # formulas already read, so that a formula read many times is parsed once


def to_obj(tex, env=None):
    """One side of a formula as a sympy expression."""
    if env:
        return read_obj(tex, env)
    if tex not in _OBJ:
        try:
            _OBJ[tex] = (True, read_obj(tex))
        except Skip as e_:
            _OBJ[tex] = (False, e_.args)
    good_, v_ = _OBJ[tex]
    if not good_:
        raise Skip(*v_)
    return v_


def read_obj(tex, env=None):
    t = tex.replace('{,}', '').replace(r'\$', '').replace('&nbsp;', ' ').replace(r'\ ', ' ').replace(r'\,', ' ')
    t = t.replace(r'\left', '').replace(r'\right', '').replace(r'\cdot', '*').replace(r'\times', '*').replace(r'\div', '/')
    t = t.replace(r'\tfrac', r'\dfrac').replace(r'\frac', r'\dfrac').replace(r'\pi', ' (pi) ').replace(r'^\circ', ' ')
    t = t.replace('{}_nP_r', ' (factorial(n)/factorial(n - r)) ').replace('{}_nC_r', ' (factorial(n)/(factorial(r)*factorial(n - r))) ')
    t = re.sub(r'(\d+(?:\.\d+)?)\s*\\%', r'((\1)/100)', t)                      # 25\% is 25/100
    for pat, rep in PRE:
        t = re.sub(pat, rep, t)
    for bad in (r'\pm', r'\ldots', r'\cdots', r'\text', r'\approx', r'\neq', r'\leq', r'\geq', r'\%', r'\{', r'\}', '<', '>'):
        if bad in t:
            raise Skip(bad)
    for word in NOTATION:                                                   # P(A), f(x) and so on: notation, not a product
        if re.search(word, t):
            raise Skip('notation')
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
    t = re.sub(r'\|([^|]*)\|', r' Abs(\1) ', t)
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
    local.update(sqrt=sp.sqrt, root=lambda a, n: sp.root(a, n), LOG=LOG, pi=sp.pi, factorial=sp.factorial, Abs=sp.Abs)
    local.update(env or {})
    t = re.sub(r'\s+', ' ', t).strip()
    if not t:
        raise Skip('empty')
    names = set(re.findall(r'[A-Za-z]+', t)) - set(local)
    if names:
        raise Skip('letters that are not declared: ' + ' '.join(sorted(names)))
    try:
        got = parse_expr(t, local_dict=local, transformations=TR, evaluate=True)
        return sp.Tuple(*got) if isinstance(got, tuple) else got          # a point such as (2, 3) is a pair of values
    except Skip:
        raise
    except Exception as e:                                    # words inside a formula, and so on
        raise Skip('%s: %s' % (type(e).__name__, t))


def free(o):
    return o.free_symbols if hasattr(o, 'free_symbols') else set()


def same(a, b):
    """Equal as numbers; with letters, equal at several sample values (every letter gets a value above 1).
    Two points are equal when their coordinates are equal, and a point is never equal to a number."""
    a, b = sp.sympify(a), sp.sympify(b)
    if isinstance(a, sp.Tuple) or isinstance(b, sp.Tuple):
        return isinstance(a, sp.Tuple) and isinstance(b, sp.Tuple) and len(a) == len(b) and all(same(x_, y_) for x_, y_ in zip(a, b))
    d = a - b
    fs = sorted(d.free_symbols, key=str)
    if not fs:
        if d.is_Rational:
            return d == 0
        try:
            return bool(abs(sp.N(d, 60)) < sp.Float('1e-45'))
        except Exception:
            pass
        try:
            return sp.simplify(d) == 0
        except Exception:
            return False
    rnd = random.Random(7)
    good = 0
    for _ in range(40):
        pick = {s: R(rnd.randint(15, 97), rnd.randint(7, 13)) for s in fs}
        v_ = sp.N(d.subs(pick), 50)
        if v_.has(sp.nan, sp.zoo, sp.oo, -sp.oo):               # a sample value that makes a denominator zero: draw another
            continue
        if not abs(v_) < sp.Float('1e-30'):
            return False
        good += 1
        if good == 6:
            return True
    return False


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


def is_name(side):
    """A side that names a quantity and does not compute it: P(blue), E, the area A."""
    return any(re.fullmatch(p, side.strip()) for p in NAME_SIDES)


CHECKED, EQUATIONS, SKIPPED, PROMPTS, NAMED = [], [], [], [], []


def joined(s):
    """A long chain is printed as two or three formulas so that a phone can wrap it: "$A$ $= B$ ${} - C$" is read as "A = B - C"."""
    s = re.sub(r'\$(?:\s|<br>|<span class="nw">)*\$(?=\s*=)', ' ', s)
    return re.sub(r'\$(?:\s|<br>|<span class="nw">)*\$\{\}(?=\s*[-+] )', '', s)


def check_formulas(label, s):
    """Every formula in s that is a chain of equalities: all sides must be equal. A side with letters is checked as an
    identity; if it is not an identity it is an equation, which the reported values below must satisfy. A side that only
    names a quantity, such as P(blue), is set aside, and the value it is given goes on the NAMED list, where every entry
    must match a value that this script recomputes on its own."""
    s = joined(s)
    for f in formulas(s):
        if '=' not in f:
            continue
        sides = split_top(f)
        if len(sides) >= 2 and not sides[-1].strip() and all(x_.strip() for x_ in sides[:-1]):
            PROMPTS.append((label, f))                               # a question that ends "... =" and waits for the answer
            continue
        if len(sides) < 2 or any(not x_.strip() for x_ in sides):
            SKIPPED.append((label, f))
            continue
        names = [x_.strip() for x_ in sides if is_name(x_)]
        try:
            objs = [to_obj(x_) for x_ in sides if not is_name(x_)]
        except Skip:
            SKIPPED.append((label, f))
            continue
        if names:
            if not objs:
                SKIPPED.append((label, f))
                continue
            NAMED.append((label, names[0], objs[0], f))
            if len(objs) == 1:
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


def form_value(a):
    """The number a listed form stands for: a percent form such as 25% is 0.25."""
    if a.endswith('%'):
        v = parse_val(a[:-1])
        return None if v is None else v / 100
    return parse_val(a)


def typed(label, accept, value, good_forms=(), bad_forms=()):
    """The typed answer equals the recomputed value, the listed ways of typing it are accepted, and near misses are not."""
    got = parse_val(accept[0])
    ok('%s: key %s is the recomputed value' % (label, accept[0]), got is not None and abs(got - float(value)) < 1e-9, (got, value))
    for a in accept[1:]:
        v = form_value(a)
        ok('%s: listed form %s is within rounding of the value' % (label, a), v is not None and abs(v - float(value)) < 0.006, (v, value))
    for g in list(accept) + list(good_forms):
        ok('%s: accepts "%s"' % (label, g), answer_matches(g, accept))
    for b in bad_forms:
        ok('%s: does not accept "%s"' % (label, b), not answer_matches(b, accept))


def mc(label, options, correct, value, n=4, others=None):
    """Four different choices; the keyed one equals the recomputed value and no other choice does. `others` maps a
    choice letter to the value that the sheet says that choice comes from."""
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
    for letter, v in (others or {}).items():
        k = 'ABCD'.index(letter)
        ok('%s: choice %s is the value the sheet describes for it' % (label, letter), k != correct and not isinstance(objs[k], str) and same(objs[k], v), (objs[k], v))
    return objs


def stem_tex(s, k=-1):
    """The k-th formula of a question."""
    return formulas(re.sub(r'</?span[^>]*>', '', s))[k]


def nums(s):
    """The numbers printed in a piece of text, in order (formulas that are plain numbers)."""
    out = []
    for f in formulas(re.sub(r'</?span[^>]*>', '', s)):
        g = f.replace('{,}', '').replace(r'\$', '')
        if re.fullmatch(r'-?\d+(\.\d+)?', g):
            out.append(F(g))
    return out


# ───────────────────────── 1. every equality printed on the sheet ─────────────────────────
RU = B.RULES
S, FL, G, C, E = B.STEPS, B.FLUENCY, B.GAUNTLET, B.CHALLENGE, B.EXIT
FG = B.FIGS
N_RULES = len(re.findall(r'<div class="ref-rule(?: ess)?">', RU))


def rule_text(n):
    a = RU.index('Rule %d</span>' % n)
    b = RU.index('Rule %d</span>' % (n + 1)) if n < N_RULES else RU.index('Common mistakes and what to check')
    return RU[a:b]


def example(n, tag):
    """The text of one example on the rules page, up to the next example."""
    t = rule_text(n)
    a = t.index('Example %s</span>' % tag)
    b = t.find('<span class="exlab">', a)
    return t[a:b if b != -1 else len(t)]


def mistake_text(k):
    a = RU.index('Common mistake %d</span>' % k)
    b = RU.find('Common mistake %d</span>' % (k + 1))
    return RU[a:b if b != -1 else len(RU)]


def rule_segments():
    """The rules page cut into labeled pieces: the intro, each rule's lead and formula box, each example, each common mistake."""
    out = [('rules intro', RU[:RU.index('Rule 1</span>')])]
    for n in range(1, N_RULES + 1):
        t = rule_text(n)
        cuts = [m_.start() for m_ in re.finditer(r'<span class="exlab">Example (\w)</span>', t)]
        tags = re.findall(r'<span class="exlab">Example (\w)</span>', t)
        out.append(('rule %d' % n, t[:cuts[0]] if cuts else t))
        for k, c in enumerate(cuts):
            out.append(('rule %d ex %s' % (n, tags[k]), t[c:cuts[k + 1] if k + 1 < len(cuts) else len(t)]))
    k = 1
    while 'Common mistake %d</span>' % k in RU:
        out.append(('mistake %d' % k, mistake_text(k))); k += 1
    return out


SEC = 'ABCDEFG'
for label, text_ in rule_segments():
    check_formulas(label, text_)
for k, s in enumerate(S, 1):
    for key in ('rule', 'say', 'prob', 'sol', 'trap'):
        check_formulas('step %d %s' % (k, key), s[key])
    check_formulas('step %d quick check' % k, s['micro']['q'] + ' ' + s['micro']['exp'])
for si, sec in enumerate(FL):
    for ii, it in enumerate(sec['items']):
        check_formulas('skill %s%d' % (SEC[si], ii + 1), it['q'] + ' ' + it['exp'])
for name, qs in (('practice', G), ('challenge', C)):
    for k, q in enumerate(qs, 1):
        check_formulas('%s %d' % (name, k), q['stem'] + ' ' + q['sol'])
        check_formulas('%s %d trap' % (name, k), q['trap'])
for k, q in enumerate(E, 1):
    check_formulas('exit %d' % k, q['q'] + ' ' + q['exp'])


def settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES):
    """Equations must hold for the values the sheet reports (KNOWN). Whatever is still not computed must be exactly the
    listed patterns, definitions and mistakes shown on purpose. Every named value must equal the recomputed one."""
    left = []
    for label, f in EQUATIONS:
        verdict = None
        for env in KNOWN.get(label, []):
            try:
                objs = [to_obj(s_, env) for s_ in split_top(f) if not is_name(s_)]
            except Skip:
                continue
            if all(same(objs[k], objs[k + 1]) for k in range(len(objs) - 1)):
                verdict = True
                break
        if verdict:
            CHECKED.append((label, f + '   (with the reported values)'))
            ok('%s: %s holds for the reported values' % (label, f), True)
        else:
            left.append((label, f))
    extra = [x_ for x_ in left if x_ not in EXPECTED_LEFT]
    gone = [x_ for x_ in EXPECTED_LEFT if x_ not in left]
    ok('every line of algebra is computed, apart from the %d listed patterns, definitions and mistakes shown on purpose' % len(EXPECTED_LEFT),
       sorted(left) == sorted(EXPECTED_LEFT), {'not computed and not listed': extra, 'listed but no longer on the page': gone})
    extra = [x_ for x_ in SKIPPED if x_ not in EXPECTED_SKIPPED]
    gone = [x_ for x_ in EXPECTED_SKIPPED if x_ not in SKIPPED]
    ok('every formula with an equals sign is read by this script, apart from the %d listed formulas written in words or symbols' % len(EXPECTED_SKIPPED),
       sorted(SKIPPED) == sorted(EXPECTED_SKIPPED), {'not read and not listed': extra, 'listed but no longer on the page': gone})
    # named values: P(blue) = 4/12 and the like, each against its own recomputation, in the order they are printed
    seen = {}
    for label, name, obj, f in NAMED:
        key = (label, name)
        k = seen.get(key, 0); seen[key] = k + 1
        want = NAMED_VALUES.get(key)
        if want is None or k >= len(want):
            ok('%s: %s = %s has a recomputed value to compare with' % (label, name, obj), False, f)
            continue
        ok('%s: %s is %s' % (label, name, want[k]), same(obj, want[k]), (str(obj), str(want[k])))
    for key, want in NAMED_VALUES.items():
        ok('%s: %s is still on the page %d time(s)' % (key[0], key[1], len(want)), seen.get(key, 0) == len(want), seen.get(key, 0))
    return left


# ───────────────────────── geometry-style figures: where the renderer puts things ─────────────────────────
def geo_frame(f):
    w, h, pad, bx = f.get('w', 300), f.get('h', 200), f.get('pad', 22), f['box']
    note_h = 22 if f.get('note') else 0
    sc = min((w - 2 * pad) / (bx[2] - bx[0]), (h - note_h - 2 * pad) / (bx[3] - bx[1]))
    ox = (w - sc * (bx[2] - bx[0])) / 2; oy = (h - note_h - sc * (bx[3] - bx[1])) / 2
    return (lambda x: ox + (x - bx[0]) * sc), (lambda y: h - note_h - oy - (y - bx[1]) * sc), sc


def text_size(t, cls):
    t = re.sub(r'<[^>]+>', '', t)                             # a label may set its letter in italics with a tspan
    if cls == 'note':
        return 6.3 * len(t), 12
    if cls == 'up':
        return 6.4 * len(t), 13
    return 7.4 * len(t), 15


def geo_text_boxes(f):
    """Pixel boxes (name, x0, y0, x1, y1) of the text in a geometry-style figure: free texts, side labels, point letters, angle labels."""
    X, Y, sc = geo_frame(f)
    out = []

    def add(name, x, y, t, cls, anc='middle'):
        k = cls or ('g it' if re.search(r'[A-Za-zℓ]', t) else 'g')
        wd, ht = text_size(t, k)
        x0 = x - wd / 2 if anc == 'middle' else (x if anc == 'start' else x - wd)
        out.append((name, x0, y + 5 - ht * 0.8, x0 + wd, y + 5 + ht * 0.2))

    def unit(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        return dx / L, dy / L
    for t_ in f.get('texts', []):
        add('text ' + t_['t'], X(t_['at'][0]) + t_.get('dx', 0), Y(t_['at'][1]) + t_.get('dy', 0), t_['t'], t_.get('cls'), t_.get('anc', 'middle'))
    for l_ in f.get('sides', []):
        u = unit(l_['a'], l_['b']); off = l_.get('off', 13); fr = l_.get('f', 0.5)
        add('side ' + l_['t'], X(l_['a'][0] + (l_['b'][0] - l_['a'][0]) * fr) - u[1] * off + l_.get('dx', 0),
            Y(l_['a'][1] + (l_['b'][1] - l_['a'][1]) * fr) - u[0] * off + l_.get('dy', 0), l_['t'], l_.get('cls'))
    for p_ in f.get('pts', []):
        u = unit(p_['away'], p_['p']) if p_.get('away') else (math.cos(math.radians(p_.get('dir', 0))), math.sin(math.radians(p_.get('dir', 0))))
        d = p_.get('d', 13)
        add('point ' + p_['t'], X(p_['p'][0]) + u[0] * d + p_.get('dx', 0), Y(p_['p'][1]) - u[1] * d + p_.get('dy', 0), p_['t'], p_.get('cls'))
    for c_ in f.get('arcs', []):
        if not c_.get('t'):
            continue
        a1 = math.atan2(c_['a'][1] - c_['at'][1], c_['a'][0] - c_['at'][0]); a2 = math.atan2(c_['b'][1] - c_['at'][1], c_['b'][0] - c_['at'][0])
        d = a2 - a1
        while d > math.pi: d -= 2 * math.pi
        while d <= -math.pi: d += 2 * math.pi
        r = c_.get('r', 15); lr = c_.get('lr', r + 14); am = a1 + d / 2
        add('angle ' + c_['t'], X(c_['at'][0]) + lr * math.cos(am) + c_.get('dx', 0), Y(c_['at'][1]) - lr * math.sin(am) + c_.get('dy', 0), c_['t'], c_.get('cls'))
    return out


def geo_points(f):
    """Every drawn coordinate of a geometry-style figure."""
    pts = []
    for pl in f.get('polys', []): pts += pl['pts']
    for g in f.get('segs', []): pts += [g['a'], g['b']]
    for c_ in f.get('circles', []): pts += [[c_['c'][0] - c_['r'], c_['c'][1]], [c_['c'][0] + c_['r'], c_['c'][1]], [c_['c'][0], c_['c'][1] - c_['r']], [c_['c'][0], c_['c'][1] + c_['r']]]
    for m_ in f.get('semis', []): pts += [m_['a'], m_['b']]
    pts += f.get('dots', [])
    return pts


def check_geo_figure(name, f, overlap_ok=()):
    X, Y, sc = geo_frame(f)
    w, h = f.get('w', 300), f.get('h', 200)
    note_h = 22 if f.get('note') else 0
    ok('figure %s: every drawn point is inside the picture' % name, all(-0.5 <= X(p[0]) <= w + 0.5 and -0.5 <= Y(p[1]) <= h - note_h + 0.5 for p in geo_points(f)),
       [p for p in geo_points(f) if not (-0.5 <= X(p[0]) <= w + 0.5 and -0.5 <= Y(p[1]) <= h - note_h + 0.5)][:4])
    bx = geo_text_boxes(f)
    for nm, x0, y0, x1, y1 in bx:
        ok('figure %s: "%s" is inside the picture' % (name, nm), x0 >= 0 and x1 <= w and y0 >= 0 and y1 <= h - note_h, (round(x0), round(y0), round(x1), round(y1), w, h))
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a_, b_ = bx[i], bx[j]
            if (a_[0], b_[0]) in overlap_ok or (b_[0], a_[0]) in overlap_ok:
                continue
            ok('figure %s: "%s" and "%s" do not overlap' % (name, a_[0], b_[0]), a_[3] < b_[1] or b_[3] < a_[1] or a_[4] < b_[2] or b_[4] < a_[2], (a_, b_))
    if f.get('note'):
        ok('figure %s: the caption fits the width' % name, 5.6 * len(f['note']) <= w - 8, (len(f['note']), w))
    return bx


def seg_hits_box(a, b, box, margin=1.5):
    """Does the segment a-b (pixels) pass through the box (x0, y0, x1, y1)?"""
    x0, y0, x1, y1 = box[0] - margin, box[1] - margin, box[2] + margin, box[3] + margin
    for k in range(101):
        px = a[0] + (b[0] - a[0]) * k / 100; py = a[1] + (b[1] - a[1]) * k / 100
        if x0 <= px <= x1 and y0 <= py <= y1:
            return True
    return False


def check_lines_clear_of_text(name, f, skip=()):
    """No drawn segment or circle outline runs through a piece of text."""
    X, Y, sc = geo_frame(f)
    for nm, x0, y0, x1, y1 in geo_text_boxes(f):
        if nm in skip:
            continue
        hit = [g for g in f.get('segs', []) if seg_hits_box((X(g['a'][0]), Y(g['a'][1])), (X(g['b'][0]), Y(g['b'][1])), (x0, y0, x1, y1))]
        for pl in f.get('polys', []):
            if pl.get('cls') in ('tile', 'ln'):
                p = pl['pts']
                hit += [1 for k in range(len(p)) if seg_hits_box((X(p[k][0]), Y(p[k][1])), (X(p[(k + 1) % len(p)][0]), Y(p[(k + 1) % len(p)][1])), (x0, y0, x1, y1))]
        for c_ in f.get('circles', []):
            cx, cy, r = X(c_['c'][0]), Y(c_['c'][1]), c_['r'] * sc
            for k in range(720):
                px, py = cx + r * math.cos(math.radians(k / 2)), cy + r * math.sin(math.radians(k / 2))
                if x0 - 1.5 <= px <= x1 + 1.5 and y0 - 1.5 <= py <= y1 + 1.5:
                    hit.append(1); break
        ok('figure %s: no line runs through "%s"' % (name, nm), not hit, (nm, round(x0), round(y0), round(x1), round(y1)))
# ───────────────────────── 2. coordinate geometry: the tools ─────────────────────────
def plain(text):
    return re.sub(r'</?span[^>]*>', '', text)


def says(label, text, *phrases):
    """The text prints each phrase. A long line that the sheet prints in two or three pieces for a phone is read as one."""
    raw = plain(text); one = joined(raw)
    for p in phrases:
        ok('%s: prints %s' % (label, p), p in raw or p in one, p)


X_, Y_ = LETTERS['x'], LETTERS['y']
POINT = r"\s*(?:[A-Z]'?)?\(\s*(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)\s*\)\s*"     # (2, 3), A(1, 1), A'(4, -1)


def rat(v):
    """A number as an exact value: -3, 5.5 and "12" are -3, 11/2 and 12."""
    return v if isinstance(v, sp.Basic) else sp.Rational(str(v))


def pt_(a, b):
    return sp.Tuple(rat(a), rat(b))


def points_in(text):
    """The points that the text prints on their own, in order."""
    return [pt_(m_.group(1), m_.group(2)) for m_ in (re.fullmatch(POINT, f_) for f_ in formulas(plain(text))) if m_]


def degs(text):
    """The angle measures printed on their own, in order: 90^\\circ is 90."""
    return [F(m_.group(1)) for m_ in (re.fullmatch(r'(\d+)\^\\circ', f_) for f_ in formulas(plain(text))) if m_]


def unnamed(side_):
    """A(1, 1) is the point (1, 1)."""
    return re.sub(r"^\s*[A-Z]'?(?=\()", '', side_) if re.fullmatch(POINT, side_) else side_


def values_in(text):
    """Every number, point or expression that the text prints on its own or in a chain of arithmetic: whole formulas, and
    each side of an equality. An equation with a letter in it is left out here: its numbers are checked where the
    equation is checked, against the curve or the values that this script finds."""
    out = []
    for f_ in formulas(joined(plain(text))):
        sides = []
        for side_ in split_top(f_):
            try:
                sides.append(to_obj(unnamed(side_)))
            except Skip:
                continue
        if not any(free(o) for o in sides):
            out += sides
    return out


def sides_in(text):
    """Every side of every formula that this script can read, the sides of an equation with a letter included: x = 5 prints 5."""
    out = []
    for f_ in formulas(joined(plain(text))):
        for side_ in split_top(f_):
            try:
                out.append(to_obj(unnamed(side_)))
            except Skip:
                continue
    return out


REC = {}                                                      # the values this script recomputed, by piece of text
PINS = {}                                                     # the plain numbers, points and angles that each piece prints, in order


def pin(label, text, numbers=(), points=(), angles=()):
    """The plain numbers, the points and the angle measures that a piece of text prints on their own, in order."""
    n_, p_, a_ = nums(text), points_in(text), degs(text)
    want = [pt_(*q_) for q_ in points]
    ok('%s: the plain numbers it prints, in order, are %s' % (label, list(numbers)), n_ == [F(str(v)) for v in numbers], n_)
    ok('%s: the points it prints, in order, are %s' % (label, list(points)), len(p_) == len(want) and all(same(u_, v_) for u_, v_ in zip(p_, want)), p_)
    ok('%s: the angle measures it prints, in order, are %s' % (label, list(angles)), a_ == [F(v) for v in angles], a_)
    PINS[label] = [sp.nsimplify(v, rational=True) for v in numbers] + want + [c_ for q_ in want for c_ in q_] + [sp.Integer(v) for v in angles]
    return [sp.nsimplify(v, rational=True) for v in numbers], want


def done(label, text, *values, extra=()):
    """Each recomputed value is printed in the text, and every value that the text prints is accounted for: it is one of
    the pinned givens (or a coordinate of a pinned point), a recomputed value, or a listed value with a reason."""
    got = values_in(text); all_ = sides_in(text)
    for v in values:
        ok('%s: prints the recomputed value %s' % (label, v), any(same(o, v) for o in all_), v)
    REC[label] = [sp.sympify(v) for v in values]
    allowed = [v for k_, vs_ in PINS.items() if k_ == label or k_.startswith(label + ' ') for v in vs_] + REC[label] + [sp.sympify(v) for v in extra]
    for o in got:
        ok('%s: the printed value %s is a given, a recomputed value or a listed value' % (label, o), any(same(o, a_) for a_ in allowed), o)


def about(label, text, value, shown, places):
    """A decimal that the text gives for an exact value: it is that value, rounded, and it is printed."""
    approx(label, value, shown, places, plain(text).replace('{,}', ''))


FOUND = {}                                                    # the values this script finds for the letters of each piece, as one list of cases per piece
NAMED_VALUES = {}                                             # the lengths and points that a formula names (AB, d, M), found by this script
EXPECTED_LEFT = []                                            # equations that the sheet shows as mistakes


def found(label, **env):
    FOUND.setdefault(label, []).append(env)


# ───────────────────────── points: distance, midpoint, mirror image, turn ─────────────────────────
def dist(p, q):
    """The hypotenuse of the right triangle whose legs are the change in x and the change in y."""
    return sp.sqrt((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2)


def mid(p, q):
    m_ = sp.Tuple((p[0] + q[0]) / sp.Integer(2), (p[1] + q[1]) / sp.Integer(2))
    if not m_.free_symbols:                                    # halfway, and on the segment
        assert sp.simplify(dist(p, m_) - dist(m_, q)) == 0 and sp.simplify(dist(p, m_) + dist(m_, q) - dist(p, q)) == 0
    return m_


def shift(p, a, b):
    return sp.Tuple(p[0] + a, p[1] + b)


def mirror(p, a, b):
    """The mirror image of p across the line through a and b: drop a perpendicular to the line and go the same distance past it."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    t_ = sp.Rational(1) * ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    foot = (a[0] + t_ * dx, a[1] + t_ * dy)
    return sp.Tuple(sp.expand(2 * foot[0] - p[0]), sp.expand(2 * foot[1] - p[1]))


X_AXIS, Y_AXIS, DIAGONAL = ((0, 0), (1, 0)), ((0, 0), (0, 1)), ((0, 0), (1, 1))


def turn(p, deg):
    """A counterclockwise turn about the origin, with the rotation matrix (a negative angle turns clockwise)."""
    c_, s_ = sp.cos(sp.rad(deg)), sp.sin(sp.rad(deg))
    return sp.Tuple(sp.expand(c_ * p[0] - s_ * p[1]), sp.expand(s_ * p[0] + c_ * p[1]))


def goes(text):
    """The rules written as "(x, y) goes to ..." or "sends (x, y) to ...": where each one sends the point (x, y)."""
    return [to_obj(m_) for m_ in re.findall(r'\$\(x, y\)\$ (?:goes )?to \$(\([^$]*\))\$', plain(text))]


# ───────────────────────── curves: circle, parabola, ellipse, line ─────────────────────────
UN = {LETTERS[c]: sp.Symbol('u_' + c, real=True) for c in LETTER_NAMES}       # the letters without the "positive" that the formula reader gives them
BACK = {v: k_ for k_, v in UN.items()}


def usolve(expr, letter):
    """The values of a letter that make the expression zero, negative values included."""
    return [sp.nsimplify(v.subs(BACK)) for v in sp.solve(sp.sympify(expr).subs(UN), UN[LETTERS[letter]])]


class Curve(object):
    """A curve as the polynomial that is zero on it, with one point of the curve that has no special position."""
    def __init__(self, poly, point):
        self.poly, self.point = sp.expand(poly), point
        assert abs(sp.N(self.poly.subs({X_: point['x'], Y_: point['y']}), 40)) < 1e-30


def circle(c, r2):
    """All points whose distance from c, squared, is r2."""
    return Curve(dist(c, (X_, Y_)) ** 2 - r2, dict(x=c[0] + sp.sqrt(r2) * sp.cos(1), y=c[1] + sp.sqrt(r2) * sp.sin(1)))


def parab(a, h, k):
    return Curve(a * (X_ - h) ** 2 + k - Y_, dict(x=h + sp.cos(1), y=a * sp.cos(1) ** 2 + k))


def quad(a, b, c):
    return Curve(a * X_ ** 2 + b * X_ + c - Y_, dict(x=sp.cos(1), y=a * sp.cos(1) ** 2 + b * sp.cos(1) + c))


def ellipse(c, a, b):
    """A circle of radius 1 around c, stretched by a across and by b up."""
    return Curve(((X_ - c[0]) / a) ** 2 + ((Y_ - c[1]) / b) ** 2 - 1, dict(x=c[0] + a * sp.cos(1), y=c[1] + b * sp.sin(1)))


def line(m, b):
    return Curve(m * X_ + b - Y_, dict(x=sp.cos(1), y=m * sp.cos(1) + b))


def line_through(p, q):
    m_ = sp.Rational(q[1] - p[1], q[0] - p[0])
    return line(m_, p[1] - m_ * p[0])


class wrong(object):
    """An equation that the sheet shows as a mistake: it is read, but nothing has to satisfy it."""
    def __init__(self, curve_):
        self.curve = curve_


def eq_poly(tex, env=None):
    """An equation as (first side) minus (last side)."""
    sides = split_top(tex)
    return sp.expand(to_obj(sides[0], env) - to_obj(sides[-1], env))


def same_curve(p1, p2):
    """Two equations describe the same curve when one is a nonzero multiple of the other."""
    p1, p2 = sp.expand(p1), sp.expand(p2)
    if p1 == 0 or p2 == 0:
        return False
    ratio = sp.cancel(p1 / p2)
    return not ratio.free_symbols and ratio != 0


def is_curve(tex):
    """An equation in both x and y."""
    if '=' not in tex or not split_top(tex)[-1].strip():
        return False
    try:
        return {X_, Y_} <= set(eq_poly(tex).free_symbols)
    except (Skip, TypeError):                                  # words in the formula, or an equality between two points
        return False


def equations(text):
    return [f_ for f_ in formulas(joined(plain(text))) if is_curve(f_)]


def curves(label, text, *expected):
    """The equations in x and y that the text prints, in order, are these curves. An entry is a curve, a curve with the
    values of the other letters in its equation, or wrong(curve) for a mistake that the sheet shows on purpose."""
    got = equations(text)
    ok('%s: prints %d equation(s) in x and y' % (label, len(expected)), len(got) == len(expected), got)
    for f_, e_ in zip(got, expected):
        letters = {}
        bad = isinstance(e_, wrong)
        if bad:
            e_ = e_.curve
        if isinstance(e_, tuple):
            e_, letters = e_
        ok('%s: %s is the curve that this script builds%s' % (label, f_, ' for the mistake' if bad else ''), same_curve(eq_poly(f_, letters), e_.poly), (eq_poly(f_, letters), e_.poly))
        if bad:
            EXPECTED_LEFT.append((label, f_))
        else:
            found(label, **dict(e_.point, **letters))
    return got


def read_conic(tex):
    """The center and the reach of a circle or an ellipse, from its equation alone: the center is where the left side
    minus the right side is smallest, and the reach is the distance from the center to the curve, across and up."""
    p_ = eq_poly(tex)
    cx = usolve(sp.diff(p_, X_), 'x')[0]; cy = usolve(sp.diff(p_, Y_), 'y')[0]
    xs = usolve(p_.subs(Y_, cy), 'x'); ys = usolve(p_.subs(X_, cx), 'y')
    return sp.Tuple(cx, cy), max(xs) - cx, max(ys) - cy


def read_parabola(tex):
    """The vertex of a parabola y = ..., from its equation alone: the point where its slope is zero. Also whether it opens upward."""
    f_ = usolve(eq_poly(tex), 'y')[0]
    vx = usolve(sp.diff(f_, X_), 'x')[0]
    return sp.Tuple(vx, f_.subs(X_, vx)), bool(sp.diff(f_, X_, 2) > 0)


def at(tex, x=None, y=None):
    """The other coordinate(s) of the points of a curve with the given x or y."""
    p_ = eq_poly(tex)
    return sorted(usolve(p_.subs(X_, x), 'y')) if x is not None else sorted(usolve(p_.subs(Y_, y), 'x'))


def on(tex, p):
    """What the left side minus the right side comes to at a point: zero on the curve."""
    return eq_poly(tex).subs({X_: p[0], Y_: p[1]})


WORDS = (r'counterclockwise|clockwise|[xy]-axis|[xy]-coordinates?|[xy]-intercepts?|left|right|up|down|above|below|upward|downward|horizontal(?:ly)?|vertical(?:ly)?|'
         r'major|minor|inside|outside|positive|negative|greatest|least|highest|lowest|longer|shorter|opposite|half|twice|first|second|third|fourth')


def words(text):
    """The direction words of a piece of text, in order."""
    t_ = re.sub(r'\$([xy])\$-', r'\1-', plain(text))
    t_ = re.sub(B.FORMULA, ' ', re.sub(r'<[^>]+>', ' ', t_))
    return ' '.join(re.findall(r'(?<![\w-])(?:%s)(?![\w-])' % WORDS, t_))


def ex_only(n, tag):
    """One example on the rules page, without the note that follows the last example of a rule."""
    t = example(n, tag)
    k = t.find('<div class="ref-note">')
    return t if k == -1 else t[:k]


def note_of(n):
    t = rule_text(n)
    return t[t.index('<div class="ref-note">'):]


def top_of(n):
    """The lead and the formula box of a rule."""
    t = rule_text(n)
    return t[:t.index('<span class="exlab">')]


def frows(n):
    """The rows of the formula box of a rule: label and text."""
    return dict(re.findall(r'<div class="flabel">(.*?)</div><div class="fmath">(.*?)</div>', plain(rule_text(n))))


def is_list(got, want):
    return len(got) == len(want) and all(same(a_, b_) for a_, b_ in zip(got, want))


# ───────────────────────── moves, read from the words of a question ─────────────────────────
def moves(text):
    """The moves that a piece of text describes, in the order it gives them, each as a function of a point: a reflection is
    found as the mirror image across its line, a translation adds to the coordinates, and a rotation about the origin is
    found with the rotation matrix. The rules that the sheet teaches are not used here."""
    t_ = plain(text); out = []
    for m_ in re.finditer(r'(?:reflected|[Rr]eflection|Reflecting \$\([^$]*\)\$) across the (?:\$([xy])\$-axis|line \$y = x\$|(vertical|horizontal) line \$([xy]) = (-?\d+)\$)', t_):
        if m_.group(2):
            c_ = int(m_.group(4))
            ok('a %s line is %s = a number' % (m_.group(2), 'x' if m_.group(2) == 'vertical' else 'y'), (m_.group(2) == 'vertical') == (m_.group(3) == 'x'), m_.group(0))
            ln_ = ((c_, 0), (c_, 1)) if m_.group(3) == 'x' else ((0, c_), (1, c_))
        else:
            ln_ = {'x': X_AXIS, 'y': Y_AXIS, None: DIAGONAL}[m_.group(1)]
        out.append((m_.start(), lambda p, ln_=ln_: mirror(p, *ln_)))
    for m_ in re.finditer(r'(?:translated|translation of|moves each point|moves every point by the same amount, here) \$(\d+)\$ units? (right|left|up|down)(?: and \$(\d+)\$ units? (right|left|up|down))?', t_):
        dx_ = dy_ = 0
        for n_, w_ in ((m_.group(1), m_.group(2)), (m_.group(3), m_.group(4))):
            if w_ in ('right', 'left'):
                dx_ += int(n_) * (1 if w_ == 'right' else -1)
            elif w_:
                dy_ += int(n_) * (1 if w_ == 'up' else -1)
        ok('a move names two different directions: %s' % m_.group(0), not m_.group(4) or (m_.group(2) in ('right', 'left')) != (m_.group(4) in ('right', 'left')), m_.group(0))
        out.append((m_.start(), lambda p, dx_=dx_, dy_=dy_: shift(p, dx_, dy_)))
    for m_ in re.finditer(r'(?:rotated|[Rr]otation of|[Tt]urn of|Rotating \$\([^$]*\)\$ by) \$(\d+)\^\\circ\$(?: (counterclockwise|clockwise))?', t_):
        deg_ = int(m_.group(1))
        ok('a turn that is not a half turn says which way it goes: %s' % m_.group(0), deg_ == 180 or m_.group(2) is not None, m_.group(0))
        out.append((m_.start(), lambda p, d_=(-deg_ if m_.group(2) == 'clockwise' else deg_): turn(p, d_)))
    return [f_ for _, f_ in sorted(out, key=lambda e_: e_[0])]


def moved(p, text, count=None):
    """The image of p after every move that the text describes, in order."""
    mv_ = moves(text)
    if count is not None:
        ok('the text describes %d move(s): %s' % (count, plain(text)[:60]), len(mv_) == count, len(mv_))
    for f_ in mv_:
        p = f_(p)
    return sp.Tuple(*p)


def axis_facts(label, text, count):
    """Statements about what a reflection across an axis does, each checked against the mirror image of a point:
    "changes the sign of the x-coordinate", "moves a point left or right, so it changes x"."""
    t_ = plain(text); n_ = 0
    probe = sp.Tuple(sp.Integer(3), sp.Integer(7))
    for m_ in re.finditer(r'reflection across the \$([xy])\$-axis (?:changes the sign of (?:the \$([xy])\$-coordinate|\$([xy])\$)|moves a point (straight up or down|left or right), so it changes \$([xy])\$)', t_):
        n_ += 1
        im_ = mirror(probe, *(X_AXIS if m_.group(1) == 'x' else Y_AXIS))
        changed = 'x' if im_[0] != probe[0] else 'y'
        said = m_.group(2) or m_.group(3) or m_.group(5)
        ok('%s: %s' % (label, m_.group(0)), said == changed and im_[0 if changed == 'y' else 1] == probe[0 if changed == 'y' else 1]
           and (m_.group(4) is None or (m_.group(4) == 'left or right') == (changed == 'x')), (said, changed))
    ok('%s: %d statement(s) about what a reflection across an axis changes' % (label, count), n_ == count, n_)


QUADRANT = {(1, 1): 'first', (-1, 1): 'second', (-1, -1): 'third', (1, -1): 'fourth'}


def quadrant(p):
    return QUADRANT[(int(sp.sign(p[0])), int(sp.sign(p[1])))]


def bisector(a, b):
    """The perpendicular bisector of a segment: all points that are the same distance from its two ends."""
    m_ = mid(a, b)
    return Curve(dist((X_, Y_), a) ** 2 - dist((X_, Y_), b) ** 2, dict(x=m_[0] - sp.cos(1) * (b[1] - a[1]), y=m_[1] + sp.cos(1) * (b[0] - a[0])))


def all_named(label, correct, others):
    ok('%s: the mistake behind each of the three other choices is worked out here' % label, sorted(others) == sorted(set('ABCD') - {'ABCD'[correct]}), sorted(others))


def point_mc(label, options, correct, value, others):
    """Choices that are points: four different points in order (by x, then by y); the keyed one is the recomputed point, and
    each other choice is the point that the named mistake gives."""
    objs = mc(label, options, correct, value, others=others)
    all_named(label, correct, others)
    ok('%s: every choice is a point' % label, all(isinstance(o, sp.Tuple) and len(o) == 2 for o in objs), objs)
    keys_ = [(float(o[0]), float(o[1])) for o in objs if isinstance(o, sp.Tuple)]
    ok('%s: the choices are in order, by x and then by y' % label, keys_ == sorted(keys_), keys_)
    return objs


def number_mc(label, options, correct, value, others):
    """Choices that are numbers: four different numbers from least to greatest; the keyed one is the recomputed answer, and
    each other choice is the value that the named mistake gives."""
    objs = mc(label, options, correct, value, others=others)
    all_named(label, correct, others)
    try:
        v_ = [float(o) for o in objs]
    except (TypeError, ValueError):
        ok('%s: every choice is a number' % label, False, objs)
        return objs
    ok('%s: the choices are listed from least to greatest' % label, v_ == sorted(v_) and len(set(v_)) == 4, v_)
    return objs


def eq_mc(label, options, correct, curve_, others):
    """Choices that are equations: four different curves; the keyed one is the curve that this script builds, and each
    other choice is the curve that the named mistake gives."""
    ok('%s: 4 choices' % label, len(options) == 4, len(options))
    eqs = []
    for k_, o in enumerate(options):
        f_ = formulas(o)
        ok('%s: choice %s is one equation' % (label, 'ABCD'[k_]), len(f_) == 1 and o.strip() == '$' + f_[0] + '$' and is_curve(f_[0]), o)
        eqs.append(f_[0])
    polys = [eq_poly(e_) for e_ in eqs]
    for a_ in range(4):
        for b_ in range(a_ + 1, 4):
            ok('%s: choices %s and %s are different curves' % (label, 'ABCD'[a_], 'ABCD'[b_]), not same_curve(polys[a_], polys[b_]))
    ok('%s: keyed choice %s is the curve that this script builds' % (label, 'ABCD'[correct]), same_curve(polys[correct], curve_.poly), (polys[correct], curve_.poly))
    for k_ in range(4):
        if k_ != correct:
            ok('%s: choice %s is not that curve' % (label, 'ABCD'[k_]), not same_curve(polys[k_], curve_.poly))
    for letter, c_ in others.items():
        k_ = 'ABCD'.index(letter)
        ok('%s: choice %s is the curve of the mistake that the sheet names for it' % (label, letter), k_ != correct and same_curve(polys[k_], c_.poly), (polys[k_], c_.poly))
    all_named(label, correct, others)
    return eqs


def given(q):
    """The first sentence of a solution, which lists what is given."""
    return q['sol'][:q['sol'].index('<br>')]


def item(sec, k):
    return FL['ABCDEF'.index(sec)]['items'][k - 1]


# ───────────────────────── printing, as the sheet prints it ─────────────────────────
def show(p):
    """A point as the sheet prints it."""
    return '(%s, %s)' % (p[0], p[1])


def chain(*parts):
    """A printed chain of equal values, such as 12 - (-3) = 15."""
    return '$' + ' = '.join(str(v) for v in parts) + '$'


def minus(a, b):
    """a - b as the sheet prints it: a negative number that is subtracted goes in parentheses."""
    return '%s - %s' % (a, b if b >= 0 else '(%s)' % b)


def root_chain(a, b, total, value):
    return r'$\sqrt{%s^2 + %s^2} = \sqrt{%s} = %s$' % (a, b, total, value)


# ───────────────────────── lines, and the figure that they enclose ─────────────────────────
def straight(poly):
    """A line as a curve, from the polynomial that is zero on it."""
    a_, b_, c_ = sp.diff(poly, X_), sp.diff(poly, Y_), poly.subs({X_: 0, Y_: 0})
    assert sp.expand(poly - a_ * X_ - b_ * Y_ - c_) == 0 and not (a_.free_symbols | b_.free_symbols) and (a_ != 0 or b_ != 0), ('not a line', poly)
    return Curve(poly, dict(x=sp.cos(1), y=-(a_ * sp.cos(1) + c_) / b_) if b_ != 0 else dict(x=-c_ / a_, y=sp.cos(1)))


AXIS = dict(x=straight(Y_), y=straight(X_))                  # the x-axis is the line y = 0, and the y-axis is the line x = 0


def vline(c):
    return straight(X_ - c)


def hline(c):
    return straight(Y_ - c)


def meet(l1, l2):
    """The point where two lines cross: the one pair of numbers that makes both equations true. None when there is no such pair."""
    s_ = sp.solve([l1.poly.subs(UN), l2.poly.subs(UN)], [UN[X_], UN[Y_]], dict=True)
    return sp.Tuple(sp.nsimplify(s_[0][UN[X_]]), sp.nsimplify(s_[0][UN[Y_]])) if len(s_) == 1 and len(s_[0]) == 2 else None


def corners(*lines):
    """The corners of the figure that the lines enclose, with the lines listed in order around it: each line meets the next one."""
    return [meet(lines[k], lines[(k + 1) % len(lines)]) for k in range(len(lines))]


def triangle(base, l1, l2):
    """The corners of the triangle between three lines: the two ends of the side on `base`, then the corner across from it."""
    return [meet(base, l1), meet(base, l2), meet(l1, l2)]


def enclosed(pts):
    """The area inside a polygon, from its corners alone (the surveyor's formula). The base and the height that the sheet uses are not needed here."""
    n_ = len(pts)
    return sp.Abs(sum(pts[k][0] * pts[(k + 1) % n_][1] - pts[(k + 1) % n_][0] * pts[k][1] for k in range(n_))) / 2


def away(p, l):
    """The distance from a point to a line, measured at a right angle to the line."""
    return sp.Abs(l.poly.subs({X_: p[0], Y_: p[1]})) / sp.sqrt(sp.diff(l.poly, X_) ** 2 + sp.diff(l.poly, Y_) ** 2)


def square_corners(pts):
    """Every corner of a four-sided figure is a right angle."""
    return all((pts[k][0] - pts[k - 1][0]) * (pts[(k + 1) % 4][0] - pts[k][0]) + (pts[k][1] - pts[k - 1][1]) * (pts[(k + 1) % 4][1] - pts[k][1]) == 0 for k in range(4))


def lines_in(text):
    """The lines that a piece of text names, in the order it names them: each equation that follows the word "line" or
    "lines", the x-axis and the y-axis ("the two axes" and "the axes" are both of them). A line that comes back later in
    the text is listed once."""
    out, seen_ = [], set()
    for m_ in re.finditer(r'\blines? ((?:\$(?:\\.|[^$\\])+\$(?:, | and )?)+)|\$([xy])\$-axis|\bthe (?:two )?axes\b', plain(text)):
        if m_.group(1):
            new_ = [(f_, None) for f_ in formulas(m_.group(1))]
        else:
            new_ = [(c_ + '-axis', AXIS[c_]) for c_ in (m_.group(2) or 'xy')]
        for nm_, l_ in new_:
            if nm_ not in seen_:
                seen_.add(nm_); out.append(l_ or straight(eq_poly(nm_)))
    return out


# ───────────────────────── 3. the rules page ─────────────────────────
intro_ = RU[:RU.index('Rule 1</span>')]
pin('rules intro', intro_, [17, 20])
says('rules intro', intro_, 'are part of the Geometry reporting category, which ACT lists at $17$ to $20$ percent of the scored math questions', 'including with equations of conic sections',
     'This sheet covers five skills', 'Four less common skills complete the list: completing the square for a circle, ellipses, rotations of points, and the area that lines enclose',
     'each square of the grid is one unit')

# Rule 1: distance between two points
p_, q_, s_, tt_ = (LETTERS[c] for c in 'pqst')
NAMED_VALUES[('rule 1', 'd')] = [dist((p_, q_), (s_, tt_))]
pin('rule 1', top_of(1), [], [(0, 0)])
ok('rule 1: the distance from the origin to (x, y)', same(to_obj(formulas(frows(1)['from the origin'])[2]), dist((0, 0), (X_, Y_))), frows(1)['from the origin'])
x_ = ex_only(1, 'A'); _, P_ = pin('rule 1 ex A', x_, [], [(1, 1), (4, 5)])
ok('rule 1 ex A: the points of the figure', (B.DIST['a'], B.DIST['b']) == ((1, 1), (4, 5)))
done('rule 1 ex A', x_, P_[1][0] - P_[0][0], P_[1][1] - P_[0][1], dist(*P_)); NAMED_VALUES[('rule 1 ex A', 'AB')] = [dist(*P_)]
ok('rule 1 ex A: 3, 4 and 5', (P_[1][0] - P_[0][0], P_[1][1] - P_[0][1], dist(*P_)) == (3, 4, 5))
x_ = ex_only(1, 'B'); _, P_ = pin('rule 1 ex B', x_, [], [(-2, 3), (4, -5)])
done('rule 1 ex B', x_, P_[1][0] - P_[0][0], P_[0][1] - P_[1][1], dist(*P_)); ok('rule 1 ex B: a distance of 10', dist(*P_) == 10)
x_ = ex_only(1, 'C'); _, P_ = pin('rule 1 ex C', x_, [], [(2, -1), (2, 6)])
ok('rule 1 ex C: the two points share an x-coordinate', P_[0][0] == P_[1][0]); done('rule 1 ex C', x_, dist(*P_)); ok('rule 1 ex C: a distance of 7', dist(*P_) == 7)
x_ = ex_only(1, 'D'); _, P_ = pin('rule 1 ex D', x_, [], [(5, 12)])
done('rule 1 ex D', x_, dist((0, 0), P_[0])); ok('rule 1 ex D: a distance of 13', dist((0, 0), P_[0]) == 13)
x_ = ex_only(1, 'E'); _, P_ = pin('rule 1 ex E', x_, [4.47], [(-1, 2), (1, 6)])
done('rule 1 ex E', x_, dist(*P_), extra=[sp.Rational('4.47')]); about('rule 1 ex E', x_, dist(*P_), '4.47', 2)
says('rule 1 ex E', x_, r'$\sqrt{2^2 + 4^2} = \sqrt{20}$', r'which simplifies to $2\sqrt{5}$')
x_ = ex_only(1, 'F'); n_, P_ = pin('rule 1 ex F', x_, [10, 2], [(1, 2)])
k_ = [v for v in usolve(dist(P_[0], (7, LETTERS['k'])) ** 2 - n_[0] ** 2, 'k') if v > n_[1]]
ok('rule 1 ex F: one value of k above 2 puts (7, k) at a distance of 10 from (1, 2)', k_ == [10], k_)
done('rule 1 ex F', x_, k_[0], extra=[n_[0] ** 2, n_[0] ** 2 - (7 - P_[0][0]) ** 2, k_[0] - P_[0][1]]); found('rule 1 ex F', k=k_[0])
says('rule 1 ex F', x_, 'The distance between $(1, 2)$ and $(7, k)$ is $10$', '$k$ is greater than $2$')

NAMED_VALUES[('step 1 rule', 'd')] = [dist((p_, q_), (s_, tt_))]

# Rule 2: midpoint of a segment
NAMED_VALUES[('rule 2', 'M')] = [mid((p_, q_), (s_, tt_))]
NAMED_VALUES[('step 2 rule', 'M')] = [mid((p_, q_), (s_, tt_))]
pin('rule 2', top_of(2))
ok('rule 2: halfway between a and b on a number line', same(to_obj(formulas(frows(2)['number line'])[2]), (LETTERS['a'] + LETTERS['b']) / 2), frows(2)['number line'])
x_ = ex_only(2, 'A'); _, P_ = pin('rule 2 ex A', x_, [], [(-2, 1), (6, 5)])
ok('rule 2 ex A: the points of the figure', (B.MID['a'], B.MID['b']) == ((-2, 1), (6, 5)))
done('rule 2 ex A', x_, mid(*P_)); ok('rule 2 ex A: the midpoint is (2, 3)', same(mid(*P_), pt_(2, 3)))
x_ = ex_only(2, 'B'); _, P_ = pin('rule 2 ex B', x_, [], [(3, -4), (8, 2)])
done('rule 2 ex B', x_, mid(*P_)); says('rule 2 ex B', x_, '$ = (5.5, -1)$' if False else '(5.5, -1)')
x_ = ex_only(2, 'C'); n_, P_ = pin('rule 2 ex C', x_, [3, 4], [(4, 1), (1, 5)])
b_ = sp.Tuple(2 * P_[0][0] - P_[1][0], 2 * P_[0][1] - P_[1][1])
ok('rule 2 ex C: (4, 1) is the midpoint of (1, 5) and the point found', same(mid(P_[1], b_), P_[0]) and same(b_, pt_(7, -3)), b_)
ok('rule 2 ex C: the step from A to M is 3 across and 4 down', (P_[0][0] - P_[1][0], P_[1][1] - P_[0][1]) == tuple(n_))
done('rule 2 ex C', x_, b_)
x_ = ex_only(2, 'D'); _, P_ = pin('rule 2 ex D', x_, [], [(-3, 2), (5, 8)])
done('rule 2 ex D', x_, mid(*P_)); ok('rule 2 ex D: the center is (1, 5)', same(mid(*P_), pt_(1, 5)))
x_ = ex_only(2, 'E'); n_, _ = pin('rule 2 ex E', x_, [-7, 3])
done('rule 2 ex E', x_, (n_[0] + n_[1]) / 2); ok('rule 2 ex E: halfway is -2', (n_[0] + n_[1]) / 2 == -2)
x_ = ex_only(2, 'F'); _, P_ = pin('rule 2 ex F', x_, [], [(0, 0), (16, 30), (8, 15)])
ok('rule 2 ex F: (8, 15) is the midpoint', same(mid(P_[0], P_[1]), P_[2]))
done('rule 2 ex F', x_, dist(P_[0], P_[1]), dist(P_[0], P_[2])); ok('rule 2 ex F: 34 and 17, and the midpoint is 17 from each end', (dist(P_[0], P_[1]), dist(P_[0], P_[2]), dist(P_[2], P_[1])) == (34, 17, 17))

# Rule 3: equation of a circle
pin('rule 3', top_of(3), [-3])
curves('rule 3', top_of(3), (circle((2, 1), 9), dict(h=2, k=1, r=3)), (circle((0, 0), 9), dict(r=3)))
ok('rule 3: (x + 3)^2 is zero at x = -3', to_obj(formulas(frows(3)['signs'])[0]).subs(X_, -3) == 0, frows(3)['signs'])
x_ = ex_only(3, 'A'); n_, P_ = pin('rule 3 ex A', x_, [3], [(2, 1)])
ok('rule 3 ex A: the circle of the figure', (B.CIRC['c'], B.CIRC['r']) == ((2, 1), 3))
e_ = curves('rule 3 ex A', x_, circle(P_[0], n_[0] ** 2)); done('rule 3 ex A', x_)
x_ = ex_only(3, 'B'); _, P_ = pin('rule 3 ex B', x_, [], [(-4, 3)])
e_ = equations(x_); c_, a_, b_ = read_conic(e_[0])
ok('rule 3 ex B: the center and the radius, read from the equation', same(c_, P_[0]) and a_ == b_ == 5, (c_, a_, b_))
curves('rule 3 ex B', x_, circle(P_[0], 25)); done('rule 3 ex B', x_, a_)
x_ = ex_only(3, 'C'); n_, P_ = pin('rule 3 ex C', x_, [6], [(0, -2)])
curves('rule 3 ex C', x_, circle(P_[0], n_[0] ** 2)); done('rule 3 ex C', x_)
x_ = ex_only(3, 'D'); _, P_ = pin('rule 3 ex D', x_, [], [(-3, 1), (5, 16)])
curves('rule 3 ex D', x_, circle(P_[0], dist(*P_) ** 2)); done('rule 3 ex D', x_, dist(*P_)); ok('rule 3 ex D: a radius of 17', dist(*P_) == 17)
x_ = ex_only(3, 'E'); n_, P_ = pin('rule 3 ex E', x_, [34], [(5, 3), (4, 4)])
e_ = curves('rule 3 ex E', x_, circle((0, 0), n_[0]))
ok('rule 3 ex E: (5, 3) is on the circle and (4, 4) is inside it', on(e_[0], P_[0]) == 0 and on(e_[0], P_[1]) < 0, (on(e_[0], P_[0]), on(e_[0], P_[1])))
done('rule 3 ex E', x_, dist((0, 0), P_[0]) ** 2, dist((0, 0), P_[1]) ** 2); says('rule 3 ex E', x_, 'is on the circle', 'is inside the circle', 'which is less than $34$')
x_ = ex_only(3, 'F'); n_, P_ = pin('rule 3 ex F', x_, [5], [(-1, 2), (5, 10), (2, 6)])
ok('rule 3 ex F: the center is the midpoint and the radius is half of the diameter', same(mid(P_[0], P_[1]), P_[2]) and dist(P_[0], P_[1]) / 2 == n_[0])
curves('rule 3 ex F', x_, circle(P_[2], (dist(P_[0], P_[1]) / 2) ** 2)); done('rule 3 ex F', x_, dist(P_[0], P_[1]))

# Rule 4: translations and reflections
t_ = top_of(4); pin('rule 4', t_); curves('rule 4', t_, line(1, 0))
g_ = goes(t_)
ok('rule 4: the translation, the two reflections across the axes and the reflection across the line y = x, as rules for (x, y)',
   is_list(g_, [shift((X_, Y_), LETTERS['a'], LETTERS['b']), mirror((X_, Y_), *X_AXIS), mirror((X_, Y_), *Y_AXIS), mirror((X_, Y_), *DIAGONAL)]), g_)
ok('rule 4: the rows of the two axes', 'goes to' in frows(4)['across the x-axis'] and goes(frows(4)['across the x-axis']) == [sp.Tuple(X_, -Y_)] and goes(frows(4)['across the y-axis']) == [sp.Tuple(-X_, Y_)])
x_ = ex_only(4, 'A'); n_, P_ = pin('rule 4 ex A', x_, [4, 7], [(2, -5)])
im_ = moved(P_[0], x_, 1)
done('rule 4 ex A', x_, im_); ok('rule 4 ex A: the image is (-2, 2), 4 to the left and 7 up', same(im_, pt_(-2, 2)) and same(im_, shift(P_[0], -n_[0], n_[1])), im_)
x_ = ex_only(4, 'B'); _, P_ = pin('rule 4 ex B', x_, [], [(3, 2), (3, -2), (-3, 2)])
ok('rule 4 ex B: the point of the figure and its two mirror images', B.REFL['p'] == (3, 2) and same(mirror(P_[0], *X_AXIS), P_[1]) and same(mirror(P_[0], *Y_AXIS), P_[2])); done('rule 4 ex B', x_)
says('rule 4 ex B', x_, 'is reflected across the $x$-axis to $%s$ and across the $y$-axis to $%s$' % (B.coords(mirror(P_[0], *X_AXIS)).replace('−', '-'), B.coords(mirror(P_[0], *Y_AXIS)).replace('−', '-')))
x_ = ex_only(4, 'C'); _, P_ = pin('rule 4 ex C', x_, [], [(4, -1), (-1, 4)])
curves('rule 4 ex C', x_, line(1, 0)); ok('rule 4 ex C: the mirror image across the line y = x', same(moved(P_[0], x_, 1), P_[1]) and same(mirror(P_[0], *DIAGONAL), P_[1])); done('rule 4 ex C', x_)
x_ = ex_only(4, 'D'); n_, P_ = pin('rule 4 ex D', x_, [4], [(5, 2), (-3, 2)])
ok('rule 4 ex D: the mirror image across the line x = 1, 4 units from the line', same(moved(P_[0], x_, 1), P_[1]) and same(mirror(P_[0], (1, 0), (1, 1)), P_[1]) and P_[0][0] - 1 == n_[0] == 1 - P_[1][0])
says('rule 4 ex D', x_, 'units to the %s of the line, so its image is' % ('right' if P_[0][0] > 1 else 'left'), 'units to the %s of the line, at' % ('left' if P_[0][0] > 1 else 'right'))
done('rule 4 ex D', x_, P_[0][0] - 1); found('rule 4 ex D', x=1); says('rule 4 ex D', x_, 'the vertical line $x = 1$')
x_ = ex_only(4, 'E'); n_, P_ = pin('rule 4 ex E', x_, [5, 2], [(1, 4), (6, 2), (-3, 0)])
ok('rule 4 ex E: the move is 5 right and 2 down', (P_[1][0] - P_[0][0], P_[0][1] - P_[1][1]) == tuple(n_))
im_ = moved(P_[2], x_, 1); ok('rule 4 ex E: the move in words is the move from the first point to the second', same(moved(P_[0], x_), P_[1]))
done('rule 4 ex E', x_, im_); ok('rule 4 ex E: the image is (2, -2)', same(im_, pt_(2, -2)) and same(im_, shift(P_[2], n_[0], -n_[1])))
x_ = ex_only(4, 'F'); n_, P_ = pin('rule 4 ex F', x_, [5], [(-2, 6), (-2, -4)])
ok('rule 4 ex F: the mirror image across the line y = 1, 5 units from the line', same(moved(P_[0], x_, 1), P_[1]) and same(mirror(P_[0], (0, 1), (1, 1)), P_[1]) and P_[0][1] - 1 == n_[0] == 1 - P_[1][1])
says('rule 4 ex F', x_, 'units %s the line, so its image is' % ('above' if P_[0][1] > 1 else 'below'), 'units %s the line, at' % ('below' if P_[0][1] > 1 else 'above'))
axis_facts('rule 4 note', note_of(4), 2)
says('rule 4', t_, 'moving $a$ units right and $b$ units up sends $(x, y)$ to $(x + a, y + b)$', 'Moving left or down subtracts')
done('rule 4 ex F', x_, P_[0][1] - 1); found('rule 4 ex F', y=1); says('rule 4 ex F', x_, 'the horizontal line $y = 1$')

# Rule 5: parabolas
A5, B5, C5, H5, K5 = (LETTERS[c] for c in 'abchk')
t_ = top_of(5); pin('rule 5', t_, [0])
curves('rule 5', t_, (parab(1, 2, -1), dict(a=1, h=2, k=-1)), (quad(1, -6, 5), dict(a=1, b=-6, c=5)))
vx_ = usolve(sp.diff(A5 * X_ ** 2 + B5 * X_ + C5, X_), 'x')[0]
ok('rule 5: the vertex of y = ax^2 + bx + c is where the slope is zero, at x = -b/(2a)', same(to_obj(split_top(formulas(frows(5)['standard form'])[1])[1]), vx_), vx_)
ok('rule 5: the vertex of y = a(x - h)^2 + k is (h, k)', usolve(sp.diff(A5 * (X_ - H5) ** 2 + K5, X_), 'x') == [H5] and '$(h, k)$' in frows(5)['vertex form'])
found('rule 5', x=2, h=2); found('rule 5', a=1, b=-6, x=3)
x_ = ex_only(5, 'A'); _, P_ = pin('rule 5 ex A', x_, [], [(2, -1)])
e_ = curves('rule 5 ex A', x_, parab(B.PARAB['a'], B.PARAB['h'], B.PARAB['k'])); v_, up_ = read_parabola(e_[0])
ok('rule 5 ex A: the vertex, read from the equation, and the parabola opens upward', same(v_, P_[0]) and up_ and (B.PARAB['h'], B.PARAB['k']) == (2, -1), v_)
done('rule 5 ex A', x_); found('rule 5 ex A', x=v_[0]); says('rule 5 ex A', x_, 'its axis of symmetry is the line $x = 2$')
x_ = ex_only(5, 'B'); n_, P_ = pin('rule 5 ex B', x_, [8], [(-1, 8)])
e_ = curves('rule 5 ex B', x_, parab(-2, -1, 8)); v_, up_ = read_parabola(e_[0])
ok('rule 5 ex B: the vertex, read from the equation; the parabola opens downward and 8 is the greatest value', same(v_, P_[0]) and not up_ and v_[1] == n_[0], v_); done('rule 5 ex B', x_)
x_ = ex_only(5, 'C'); _, P_ = pin('rule 5 ex C', x_, [], [(3, -4)])
e_ = curves('rule 5 ex C', x_, quad(1, -6, 5)); v_, up_ = read_parabola(e_[0])
ok('rule 5 ex C: the vertex, read from the equation', same(v_, P_[0]), v_); done('rule 5 ex C', x_, v_[0], v_[1]); found('rule 5 ex C', x=v_[0], y=v_[1])
x_ = ex_only(5, 'D'); n_, _ = pin('rule 5 ex D', x_, [1, 7])
v_, _ = read_parabola('y = (x - %s)(x - %s)' % tuple(n_))
done('rule 5 ex D', x_, v_[0]); ok('rule 5 ex D: the axis of a parabola that crosses at 1 and 7 is x = 4', v_[0] == 4); found('rule 5 ex D', x=v_[0])
x_ = ex_only(5, 'E'); n_, P_ = pin('rule 5 ex E', x_, [0], [(0, 11)])
e_ = curves('rule 5 ex E', x_, parab(1, 3, 2))
says('rule 5 ex E', x_, 'There, $y = %s = %s$' % (e_[0].split(' = ')[1].replace('x', '0'), at(e_[0], x=0)[0]))
ok('rule 5 ex E: the parabola crosses the y-axis at (0, 11)', at(e_[0], x=0) == [P_[0][1]] and P_[0][0] == 0); done('rule 5 ex E', x_, at(e_[0], x=0)[0]); found('rule 5 ex E', y=at(e_[0], x=0)[0])
x_ = ex_only(5, 'F'); _, P_ = pin('rule 5 ex F', x_, [], [(1, -4), (3, 0)])
a_ = usolve(A5 * (P_[1][0] - P_[0][0]) ** 2 + P_[0][1] - P_[1][1], 'a')
ok('rule 5 ex F: one value of a puts (3, 0) on the parabola with vertex (1, -4)', a_ == [1], a_)
e_ = curves('rule 5 ex F', x_, (parab(a_[0], P_[0][0], P_[0][1]), dict(a=a_[0])), parab(a_[0], P_[0][0], P_[0][1]))
ok('rule 5 ex F: the final equation has that vertex and passes through the point', same(read_parabola(e_[1])[0], P_[0]) and on(e_[1], P_[1]) == 0)
done('rule 5 ex F', x_, a_[0], extra=[4]); found('rule 5 ex F', a=a_[0])                    # 4 is (3 - 1)^2, the number in front of a

# Rule 6: completing the square for a circle
t_ = top_of(6); pin('rule 6', t_, [1]); curves('rule 6', t_, circle((3, -2), 25))
ok('rule 6: adding the square of half of b to x^2 + bx makes a perfect square', sp.expand((X_ + B5 / 2) ** 2 - (X_ ** 2 + B5 * X_) - (B5 / 2) ** 2) == 0 and '$x^2 + bx$' in frows(6)['complete'])
x_ = ex_only(6, 'A'); n_, _ = pin('rule 6 ex A', x_, [10, 5, 25])
ok('rule 6 ex A: half of 10 is 5, and its square is 25', (n_[0] / 2, (n_[0] / 2) ** 2) == (n_[1], n_[2])); done('rule 6 ex A', x_)
says('rule 6 ex A', x_, '$x^2 + 10x$', '$x^2 + 10x + 25 = (x + 5)^2$')


def square_done(label, text, pins_n, center, r2, steps):
    """A circle whose squares are multiplied out: every equation in the text is the same circle, its center and radius
    are the ones read from the first equation, and the numbers added are the squares of half of the coefficients."""
    n_, P_ = pin(label, text, pins_n, [center])
    e_ = equations(text)
    c_, a_, b_ = read_conic(e_[0])
    ok('%s: the center and the radius, read from the first equation' % label, same(c_, P_[0]) and a_ == b_ and a_ ** 2 == r2, (c_, a_, b_))
    curves(label, text, *[circle(c_, a_ ** 2)] * len(e_))
    lead_ = sp.Poly(eq_poly(e_[0]), X_, Y_)
    halves = [v for v in ((lead_.coeff_monomial(X_) / lead_.coeff_monomial(X_ ** 2) / 2) ** 2, (lead_.coeff_monomial(Y_) / lead_.coeff_monomial(Y_ ** 2) / 2) ** 2) if v]
    ok('%s: the numbers added are the squares of half of the coefficients, %s' % (label, halves), halves == n_[:len(halves)], (halves, n_))
    done(label, text, a_, extra=steps)
    return e_


square_done('rule 6 ex B', ex_only(6, 'B'), [9, 4, 5], (3, -2), 25, [0, 12, 25])              # 0 and 12: the constant, before and after it moves; 25: the radius squared
ok('rule 6 ex B: three equations', len(equations(ex_only(6, 'B'))) == 3)
square_done('rule 6 ex C', ex_only(6, 'C'), [16, 4], (-4, 0), 16, [0])
square_done('rule 6 ex D', ex_only(6, 'D'), [1, 25, 3], (1, 5), 9, [0, 9])
x_ = ex_only(6, 'E'); n_, _ = pin('rule 6 ex E', x_, [2, 5])
e_ = curves('rule 6 ex E', x_, circle((0, 0), 25), circle((0, 0), 25)); c_, a_, b_ = read_conic(e_[0])
ok('rule 6 ex E: the center is the origin and the radius is 5, read from the first equation', same(c_, pt_(0, 0)) and a_ == b_ == n_[1], (c_, a_))
ok('rule 6 ex E: the common factor is 2', sp.Poly(eq_poly(e_[0]), X_, Y_).coeff_monomial(X_ ** 2) == n_[0]); done('rule 6 ex E', x_, extra=[50, 25])
says('rule 6 ex E', x_, 'The center is the origin')

# Rule 7: ellipses
t_ = top_of(7); pin('rule 7', t_, [1])
curves('rule 7', t_, (ellipse((2, -1), 5, 3), dict(h=2, k=-1, a=5, b=3)))    # a center away from the origin, so that the signs in front of h and k matter
ok('rule 7: the lengths of the axes are 2a and 2b', formulas(frows(7)['axes']) == ['2a', '2b'], frows(7)['axes'])
x_ = ex_only(7, 'A'); n_, P_ = pin('rule 7 ex A', x_, [5, 3], [(-5, 0), (5, 0), (0, 3), (0, -3)])
e_ = curves('rule 7 ex A', x_, ellipse(B.ELL['c'], B.ELL['a'], B.ELL['b'])); c_, a_, b_ = read_conic(e_[0])
ok('rule 7 ex A: the center and the reach, read from the equation', same(c_, pt_(0, 0)) and [a_, b_] == n_ and (B.ELL['a'], B.ELL['b']) == (5, 3), (c_, a_, b_))
ok('rule 7 ex A: the four points where the ellipse crosses the axes', is_list(P_, [pt_(-a_, 0), pt_(a_, 0), pt_(0, b_), pt_(0, -b_)]) and all(on(e_[0], q_) == 0 for q_ in P_))
done('rule 7 ex A', x_, extra=[1]); says('rule 7 ex A', x_, 'Its center is the origin')
x_ = ex_only(7, 'B'); pin('rule 7 ex B', x_)
done('rule 7 ex B', x_, 2 * a_, 2 * b_, extra=[a_, b_]); ok('rule 7 ex B: axes of 10 and 6', (2 * a_, 2 * b_) == (10, 6)); says('rule 7 ex B', x_, r'$2 \cdot 5 = 10$', r'$2 \cdot 3 = 6$')
x_ = ex_only(7, 'C'); n_, P_ = pin('rule 7 ex C', x_, [4, 7, 14], [(2, -1)])
e_ = curves('rule 7 ex C', x_, ellipse((2, -1), 4, 7)); c_, a_, b_ = read_conic(e_[0])
ok('rule 7 ex C: the center, the reach and the major axis, read from the equation', same(c_, P_[0]) and [a_, b_, 2 * max(a_, b_)] == n_ and b_ > a_, (c_, a_, b_)); done('rule 7 ex C', x_, extra=[1])
x_ = ex_only(7, 'D'); n_, _ = pin('rule 7 ex D', x_, [6, 2])
curves('rule 7 ex D', x_, ellipse((0, 0), n_[0], n_[1])); done('rule 7 ex D', x_, extra=[1])
x_ = ex_only(7, 'E'); n_, _ = pin('rule 7 ex E', x_, [36, 3, 2])
e_ = curves('rule 7 ex E', x_, ellipse((0, 0), 3, 2), ellipse((0, 0), 3, 2)); c_, a_, b_ = read_conic(e_[0])
ok('rule 7 ex E: the reach, read from the first equation, and the number to divide by', [a_, b_] == n_[1:] and same(c_, pt_(0, 0)) and to_obj(split_top(e_[0])[1]) == n_[0], (c_, a_, b_))
done('rule 7 ex E', x_, extra=[1])

# Rule 8: rotations
t_ = top_of(8); pin('rule 8', t_, [], [], [270])
ok('rule 8: the three turns as rules for (x, y), and a turn of 270 degrees counterclockwise is a turn of 90 degrees clockwise',
   is_list(goes(t_), [turn((X_, Y_), 90), turn((X_, Y_), 180), turn((X_, Y_), -90)]) and turn((X_, Y_), 270) == turn((X_, Y_), -90), goes(t_))
ok('rule 8: the rows, in order', list(frows(8)) == ['90° counterclockwise', '180°', '90° clockwise', 'direction', 'check'], list(frows(8)))
x_ = ex_only(8, 'A'); _, P_ = pin('rule 8 ex A', x_, [], [(4, 1), (-1, 4)], [90])
ok('rule 8 ex A: the point of the figure, turned 90 degrees counterclockwise', B.ROT['p'] == (4, 1) and same(moved(P_[0], x_, 1), P_[1]) and same(turn(P_[0], 90), P_[1])); done('rule 8 ex A', x_)
x_ = ex_only(8, 'B'); _, P_ = pin('rule 8 ex B', x_, [], [(-4, -1)], [180])
ok('rule 8 ex B: the same point, turned 180 degrees', same(moved(pt_(*B.ROT['p']), x_, 1), P_[0]) and same(turn(pt_(*B.ROT['p']), 180), P_[0])); done('rule 8 ex B', x_)
x_ = ex_only(8, 'C'); _, P_ = pin('rule 8 ex C', x_, [], [(-2, 5), (5, 2)], [90])
ok('rule 8 ex C: turned 90 degrees clockwise', same(moved(P_[0], x_, 1), P_[1]) and same(turn(P_[0], -90), P_[1])); done('rule 8 ex C', x_)
x_ = ex_only(8, 'D'); _, P_ = pin('rule 8 ex D', x_, [], [(3, -6), (-6, -3)], [270, 90])
two_ = x_.split('. That is')
ok('rule 8 ex D: turned 270 degrees counterclockwise, the same as 90 degrees clockwise', len(two_) == 2 and same(moved(P_[0], two_[0], 1), P_[1]) and same(moved(P_[0], two_[1], 1), P_[1])
   and same(turn(P_[0], 270), P_[1]) and same(turn(P_[0], -90), P_[1])); done('rule 8 ex D', x_)
x_ = ex_only(8, 'E'); _, P_ = pin('rule 8 ex E', x_, [], [(0, 5), (-5, 0)], [90])
ok('rule 8 ex E: turned 90 degrees counterclockwise', same(moved(P_[0], x_, 1), P_[1]) and same(turn(P_[0], 90), P_[1])); done('rule 8 ex E', x_)
says('rule 8 ex E', x_, 'is on the %s $%s$-axis' % ('positive' if P_[0][1] > 0 else 'negative', 'y' if P_[0][0] == 0 else 'x'), 'moves it to the %s $%s$-axis' % ('positive' if P_[1][0] > 0 else 'negative', 'x' if P_[1][1] == 0 else 'y'))
x_ = ex_only(8, 'F'); _, P_ = pin('rule 8 ex F', x_, [], [(4, 1), (-1, 4)])
says('rule 8 ex F', x_, r'are $\sqrt{%d^2 + %d^2} = \sqrt{%d}$ from the origin' % (abs(P_[0][0]), abs(P_[0][1]), P_[0][0] ** 2 + P_[0][1] ** 2))
ok('rule 8 ex F: the image is the same distance from the origin', same(turn(P_[0], 90), P_[1]) and dist((0, 0), P_[0]) == dist((0, 0), P_[1])); done('rule 8 ex F', x_, dist((0, 0), P_[0]))

# Rule 9: the area that lines enclose. Each corner is found here by solving two equations, and each area from the corners alone.
t_ = top_of(9); pin('rule 9', t_, [0, 0])
ok('rule 9: the rows, in order', list(frows(9)) == ['corners', 'a line and the axes', 'base and height', 'rectangle', 'trapezoid'], list(frows(9)))
says('rule 9', t_, 'a corner is a point where two of the lines cross', 'Set the two expressions for $y$ equal to find it', 'A line crosses the $x$-axis where $y$ is $0$, and the $y$-axis where $x$ is $0$')
ok('rule 9: on the x-axis y is 0, and on the y-axis x is 0', AXIS['x'].poly == Y_ and AXIS['y'].poly == X_ and same(meet(AXIS['x'], AXIS['y']), pt_(0, 0)))
K_ = corners(line_through((7, 0), (0, 3)), AXIS['x'], AXIS['y'])            # each row of the box is tried on a figure that the sheet does not use
ok('rule 9: a slanted line that misses the origin and the two axes form a right triangle with its legs from the origin to the intercepts, and half of the product of the legs is the area inside its corners (tried on the line through (7, 0) and (0, 3)); a line through the origin meets both axes at one point, so it forms no triangle',
   is_list(K_, [pt_(7, 0), pt_(0, 0), pt_(0, 3)]) and enclosed(K_) == sp.Rational(7 * 3, 2) and enclosed(corners(line(2, 0), AXIS['x'], AXIS['y'])) == 0
   and frows(9)['a line and the axes'] == 'a slanted line that does not pass through the origin forms a right triangle with the two axes. Its legs run from the origin to the two intercepts, so its area is half of the product of the legs', (K_, frows(9)['a line and the axes']))
K_ = [pt_(1, 2), pt_(6, 2), pt_(4, 9)]
ok('rule 9: on a horizontal base, half of the base times the vertical distance to the opposite corner is the area inside the corners (tried on (1, 2), (6, 2), (4, 9)); on a vertical base it is the horizontal distance (the same corners with x and y traded)',
   enclosed(K_) == (K_[1][0] - K_[0][0]) * (K_[2][1] - K_[0][1]) / 2 and enclosed([sp.Tuple(q_[1], q_[0]) for q_ in K_]) == enclosed(K_) and K_[0][1] == K_[1][1]
   and 'On a horizontal base, the height is the vertical distance from the base to the opposite corner. On a vertical base, it is the horizontal distance' in frows(9)['base and height'], frows(9)['base and height'])
K_ = corners(vline(-2), hline(1), vline(5), hline(4))
ok('rule 9: two vertical lines and two horizontal lines form a rectangle, and its width times its height is the area inside its corners (tried on x = -2, x = 5, y = 1 and y = 4)',
   square_corners(K_) and enclosed(K_) == (5 - (-2)) * (4 - 1) and 'two vertical lines and two horizontal lines form a rectangle. Subtract to find its width and its height' in frows(9)['rectangle'], (K_, frows(9)['rectangle']))
K_ = [pt_(1, 0), pt_(6, 0), pt_(6, 7), pt_(1, 3)]
ok('rule 9: the area of a trapezoid is the average of its two parallel sides, times the distance between them (tried on (1, 0), (6, 0), (6, 7), (1, 3))',
   enclosed(K_) == sp.Rational(7 + 3, 2) * (6 - 1) and frows(9)['trapezoid'] == 'the area is the average of the two parallel sides, times the distance between them', frows(9)['trapezoid'])
x_ = ex_only(9, 'A'); n_, P_ = pin('rule 9 ex A', x_, [8, 4], [(8, 0), (0, 4)])
curves('rule 9 ex A', x_, line_through((B.LINES['xi'], 0), (0, B.LINES['yi']))); Ls_ = lines_in(x_); K_ = corners(*Ls_); legs_ = [dist(K_[1], K_[0]), dist(K_[1], K_[2])]
ok('rule 9 ex A: the line of the figure and the two axes; the line crosses the axes at (8, 0) and (0, 4), the points that the text gives', len(Ls_) == 3 and is_list([K_[0], K_[2]], P_) and same(K_[1], pt_(0, 0)) and (B.LINES['xi'], B.LINES['yi']) == (8, 4), K_)
ok('rule 9 ex A: legs of 8 and 4, and an area of 16 inside the three corners', legs_ == n_ and enclosed(K_) == 16 == legs_[0] * legs_[1] / 2, (legs_, enclosed(K_)))
done('rule 9 ex A', x_, enclosed(K_)); says('rule 9 ex A', x_, 'It crosses the $x$-axis at $(8, 0)$ and the $y$-axis at $(0, 4)$', r'so its area is $\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (legs_[0], legs_[1], enclosed(K_)))
x_ = ex_only(9, 'B'); n_, P_ = pin('rule 9 ex B', x_, [6, 3], [(3, 3), (0, 0), (6, 0), (3, 3)])
curves('rule 9 ex B', x_, line(1, 0), line(-1, 6)); Ls_ = lines_in(x_); K_ = triangle(Ls_[2], Ls_[0], Ls_[1]); base_, h_ = dist(K_[0], K_[1]), away(K_[2], Ls_[2])
ok('rule 9 ex B: two lines and the x-axis; the corners where they meet are (0, 0), (6, 0) and (3, 3), the points that the text gives', len(Ls_) == 3 and Ls_[2] is AXIS['x'] and is_list(P_, [K_[2]] + K_), K_)
ok('rule 9 ex B: a base of 6 on the x-axis, a height of 3 and an area of 9 inside the three corners', [base_, h_] == n_ and enclosed(K_) == 9 == base_ * h_ / 2, (base_, h_, enclosed(K_)))
found('rule 9 ex B', x=K_[2][0]); done('rule 9 ex B', x_, enclosed(K_))
says('rule 9 ex B', x_, 'cross where $x = -x + 6$, so $x = %s$ and the point is $%s$' % (K_[2][0], show(K_[2])), 'With the $x$-axis, the lines form a triangle with corners at $%s$, $%s$ and $%s$' % tuple(show(q_) for q_ in K_),
     'The base on the $x$-axis is $%s$ and the height is $%s$' % (base_, h_), r'so the area is $\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (base_, h_, enclosed(K_)))
x_ = ex_only(9, 'C'); pin('rule 9 ex C', x_); Ls_ = lines_in(x_); K_ = corners(Ls_[0], Ls_[2], Ls_[1], Ls_[3]); w_, h_ = dist(K_[0], K_[1]), dist(K_[1], K_[2])
ok('rule 9 ex C: two vertical and two horizontal lines; the corners are (2, -1), (5, -1), (5, 4) and (2, 4), a rectangle 3 wide and 5 high with an area of 15 inside its corners',
   len(Ls_) == 4 and is_list(K_, [pt_(2, -1), pt_(5, -1), pt_(5, 4), pt_(2, 4)]) and square_corners(K_) and (w_, h_) == (3, 5) and enclosed(K_) == 15 == w_ * h_, (K_, w_, h_))
found('rule 9 ex C', x=K_[0][0]); found('rule 9 ex C', x=K_[1][0]); found('rule 9 ex C', y=K_[0][1]); found('rule 9 ex C', y=K_[2][1]); done('rule 9 ex C', x_, w_, h_, enclosed(K_))
says('rule 9 ex C', x_, 'The lines $x = %s$, $x = %s$, $y = %s$ and $y = %s$ form a rectangle' % (K_[0][0], K_[1][0], K_[0][1], K_[2][1]),
     'Its width is %s and its height is %s, so its area is $%s \\cdot %s = %s$' % (chain(minus(K_[1][0], K_[0][0]), w_), chain(minus(K_[2][1], K_[1][1]), h_), w_, h_, enclosed(K_)))
x_ = ex_only(9, 'D'); n_, P_ = pin('rule 9 ex D', x_, [2], [(0, 2), (0, 8), (2, 4), (2, 4)])
e_ = curves('rule 9 ex D', x_, line(1, 2), line(-2, 8)); Ls_ = lines_in(x_); K_ = triangle(Ls_[2], Ls_[0], Ls_[1]); base_, h_ = dist(K_[0], K_[1]), away(K_[2], Ls_[2])
ok('rule 9 ex D: two lines and the y-axis; the corners where they meet are (0, 2), (0, 8) and (2, 4), the points that the text gives, and (2, 4) is on both lines', len(Ls_) == 3 and Ls_[2] is AXIS['y'] and is_list(P_, K_ + [K_[2]])
   and on(e_[0], K_[2]) == 0 and on(e_[1], K_[2]) == 0, K_)
ok('rule 9 ex D: a base of 6 on the y-axis, a height of 2 and an area of 6 inside the three corners', (base_, [h_]) == (6, n_) and enclosed(K_) == 6 == base_ * h_ / 2, (base_, h_, enclosed(K_)))
done('rule 9 ex D', x_, base_, enclosed(K_))
says('rule 9 ex D', x_, 'because $%s + 2 = %s$ and $-2 \\cdot %s + 8 = %s$' % (K_[2][0], K_[2][1], K_[2][0], K_[2][1]), 'The base on the $y$-axis is ' + chain(minus(K_[1][1], K_[0][1]), base_),
     'The height is the distance from $%s$ to the $y$-axis, which is $%s$' % (show(K_[2]), h_), r'The area is $\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (base_, h_, enclosed(K_)))
x_ = ex_only(9, 'E'); n_, _ = pin('rule 9 ex E', x_, [2, 6]); curves('rule 9 ex E', x_, line(sp.Rational(1, 2), 2)); Ls_ = lines_in(x_); K_ = corners(Ls_[1], Ls_[3], Ls_[0], Ls_[2])
s1_, s2_, gap_ = dist(K_[2], K_[3]), dist(K_[0], K_[1]), away(K_[0], Ls_[2])
ok('rule 9 ex E: a line, the two axes and a vertical line; the corners are (6, 0), (6, 5), (0, 2) and (0, 0), and the two vertical sides are parallel',
   len(Ls_) == 4 and is_list(K_, [pt_(6, 0), pt_(6, 5), pt_(0, 2), pt_(0, 0)]) and K_[0][0] == K_[1][0] and K_[2][0] == K_[3][0], K_)
ok('rule 9 ex E: parallel sides of 2 and 5 that are 6 apart, and an area of 21 inside the four corners', [s1_, gap_] == n_ and s2_ == 5 and enclosed(K_) == 21 == (s1_ + s2_) / 2 * gap_, (s1_, s2_, gap_, enclosed(K_)))
found('rule 9 ex E', x=K_[0][0]); done('rule 9 ex E', x_, s2_, enclosed(K_))
says('rule 9 ex E', x_, 'enclose a trapezoid', 'Its parallel sides are vertical', r'One is $%s$ long, and the other is $\dfrac{1}{2} \cdot %s + 2 = %s$ long' % (s1_, gap_, s2_),
     r'They are $%s$ apart, so the area is $\dfrac{%s + %s}{2} \cdot %s = %s$' % (gap_, s1_, s2_, gap_, enclosed(K_)))

# common mistakes
x_ = mistake_text(1); n_, P_ = pin('mistake 1', x_, [3, 4, 7], [(1, 2), (4, 6)])
ok('mistake 1: differences of 3 and 4', (P_[1][0] - P_[0][0], P_[1][1] - P_[0][1]) == tuple(n_[:2]))
done('mistake 1', x_, dist(*P_), n_[0] + n_[1]); ok('mistake 1: the distance is 5, and the path along the grid is 7', (dist(*P_), n_[0] + n_[1]) == (5, n_[2]))
x_ = mistake_text(2); _, P_ = pin('mistake 2', x_, [], [(6, 8), (10, 20)])
w_ = sp.Tuple((P_[1][0] - P_[0][0]) / 2, (P_[1][1] - P_[0][1]) / 2)
done('mistake 2', x_, mid(*P_), w_); ok('mistake 2: the midpoint is (8, 14), and half of the differences is (2, 6), left of both points', same(mid(*P_), pt_(8, 14)) and same(w_, pt_(2, 6)) and w_[0] < min(P_[0][0], P_[1][0]))
x_ = mistake_text(3); _, P_ = pin('mistake 3', x_, [], [(-4, 3), (4, -3)])
e_ = curves('mistake 3', x_, circle((-4, 3), 25)); c_, a_, b_ = read_conic(e_[0])
ok('mistake 3: the center, read from the equation, and the point with the signs copied', same(c_, P_[0]) and same(sp.Tuple(-c_[0], -c_[1]), P_[1])); done('mistake 3', x_)
x_ = mistake_text(4); n_, _ = pin('mistake 4', x_, [16])
e_ = curves('mistake 4', x_, circle((0, 0), 16)); c_, a_, b_ = read_conic(e_[0])
done('mistake 4', x_, a_); ok('mistake 4: a radius of 4, not 16', a_ == b_ == 4 and a_ ** 2 == n_[0])
x_ = mistake_text(5); _, P_ = pin('mistake 5', x_, [], [(3, 2), (3, -2), (-3, 2)])
ok('mistake 5: the mirror image across the x-axis, and the mirror image across the y-axis as the mistake', same(moved(P_[0], x_, 1), P_[1]) and same(mirror(P_[0], *X_AXIS), P_[1]) and same(mirror(P_[0], *Y_AXIS), P_[2])); done('mistake 5', x_)
says('mistake 5', x_, 'The point moves straight %s, so its $x$-coordinate stays the same' % ('down' if P_[1][1] < P_[0][1] else 'up'))
x_ = mistake_text(6); _, P_ = pin('mistake 6', x_, [], [(-3, -5), (3, -5)])
e_ = curves('mistake 6', x_, parab(1, -3, -5)); v_, up_ = read_parabola(e_[0])
ok('mistake 6: the vertex, read from the equation, and the point with the sign copied', same(v_, P_[0]) and same(sp.Tuple(-v_[0], v_[1]), P_[1])); done('mistake 6', x_)
x_ = mistake_text(7); n_, _ = pin('mistake 7', x_, [9, 4, 9])
e_ = curves('mistake 7', x_, circle((3, 0), 16), circle((3, 0), 16), wrong(circle((3, 0), 7))); c_, a_, b_ = read_conic(e_[0])
ok('mistake 7: the center and the radius, read from the first equation; the number added is 9', same(c_, pt_(3, 0)) and a_ == b_ == n_[1] and c_[0] ** 2 == n_[0] == n_[2], (c_, a_))
done('mistake 7', x_, a_, extra=[7, 16])                                                     # 7: the right side as given; 16: the radius squared
x_ = mistake_text(8); _, P_ = pin('mistake 8', x_, [], [(4, 1), (-1, 4), (1, -4)], [90])
ok('mistake 8: the counterclockwise turn, and the clockwise turn as the mistake', same(moved(P_[0], x_, 1), P_[1]) and same(turn(P_[0], 90), P_[1]) and same(turn(P_[0], -90), P_[2])); done('mistake 8', x_)
says('mistake 8', x_, 'is the result of a clockwise turn')
x_ = mistake_text(9); n_, P_ = pin('mistake 9', x_, [72], [(6, 0), (0, 12)])
curves('mistake 9', x_, line_through(P_[0], P_[1])); Ls_ = lines_in(x_); K_ = corners(*Ls_); legs_ = [dist(K_[1], K_[0]), dist(K_[1], K_[2])]
ok('mistake 9: the line crosses the axes at (6, 0) and (0, 12); the area inside the three corners is 36, and the product of the legs is 72, twice the area',
   len(Ls_) == 3 and is_list([K_[0], K_[2]], P_) and enclosed(K_) == 36 and [legs_[0] * legs_[1]] == n_ and n_[0] == 2 * enclosed(K_), (K_, legs_))
done('mistake 9', x_, enclosed(K_), legs_[0] * legs_[1])
says('mistake 9', x_, r'has an area of $\dfrac{1}{2} \cdot %s \cdot %s = %s$, not $%s \cdot %s = %s$' % (legs_[0], legs_[1], enclosed(K_), legs_[0], legs_[1], legs_[0] * legs_[1]),
     'The product $%s$ is the area of a rectangle, and the triangle is half of it' % (legs_[0] * legs_[1]))

ok('the names of the rules', re.findall(r'Rule \d</span><span class="rname">(.*?)</span>', RU) == ['Distance between two points', 'Midpoint of a segment', 'Equation of a circle',
   'Translations and reflections of points', 'Parabolas in the plane', 'Completing the square for a circle', 'Ellipses', 'Rotations of points', 'Area enclosed by lines'])
ok('the names of the common mistakes', re.findall(r'Common mistake \d</span><span class="rname">(.*?)</span>', RU) == ['adding the two differences', 'subtracting in the midpoint formula',
   'copying the signs of the center from the equation', 'using the right side as the radius', 'changing the wrong coordinate in a reflection', 'copying the sign of the vertex from the equation',
   'adding to one side only', 'turning the wrong way', 'multiplying the legs without halving'])
ok('the rows of the formula boxes, in order', [list(frows(n)) for n in range(1, 8)] == [
    ['formula', 'the legs', 'on one line', 'from the origin', 'order'], ['formula', 'missing endpoint', 'diameter', 'number line'],
    ['standard form', 'center at the origin', 'signs', 'the right side', 'points'],
    ['translation', 'across the x-axis', 'across the y-axis', 'trading places', 'across another line', 'what stays the same'],
    ['vertex form', 'direction', 'axis of symmetry', 'standard form', 'symmetry', 'y-intercept'],
    ['recognize it', 'group', 'complete', 'both sides', 'a common factor'], ['standard form', 'reach', 'axes', 'the right side', 'which curve']], [list(frows(n)) for n in range(1, 8)])
# ───────────────────────── 4. worked examples and their quick checks ─────────────────────────
# step 1: the distance between two places on a map
s = S[0]; n_, P_ = pin('step 1 prob', s['prob'], [1], [(-3, -2), (12, 6)])
dx_, dy_ = P_[1][0] - P_[0][0], P_[1][1] - P_[0][1]; d_ = dist(*P_)
ok('step 1: changes of 15 and 8, and a distance of 17', (dx_, dy_, d_) == (15, 8, 17), (dx_, dy_, d_))
pin('step 1 sol', s['sol'], n_, P_); done('step 1 sol', s['sol'], dx_, dy_, d_)
says('step 1 sol', s['sol'], chain(minus(P_[1][0], P_[0][0]), dx_), chain(minus(P_[1][1], P_[0][1]), dy_), root_chain(dx_, dy_, dx_ ** 2 + dy_ ** 2, d_) + ' miles', 'with $1$ mile for each unit')
pin('step 1 trap', s['trap']); done('step 1 trap', s['trap'], dx_ + dy_); says('step 1 trap', s['trap'], chain('%s + %s' % (dx_, dy_), dx_ + dy_), 'which is longer than the straight-line distance')
ok('step 1 trap: the path along the grid lines is longer than the straight line', dx_ + dy_ > d_)
says('step 1', s['prob'], 'On the map above, each unit is $1$ mile', 'The library is at $%s$ and the school is at $%s$' % (show(P_[0]), show(P_[1])), 'What is the straight-line distance, in miles, between the library and the school?')
pin('step 1 rule', s['rule']); pin('step 1 say', s['say'])
m_ = s['micro']; _, Q_ = pin('step 1 quick check', m_['q'], [], [(0, 0), (9, 12)]); d_ = dist(*Q_)
typed('step 1 quick check', m_['accept'], d_, ['15', '15.0'], ['21', '225', '3', '10.5'])
pin('step 1 quick check exp', m_['exp']); done('step 1 quick check', m_['q'] + ' ' + m_['exp'], d_)
says('step 1 quick check', m_['exp'], root_chain(Q_[1][0], Q_[1][1], Q_[1][0] ** 2 + Q_[1][1] ** 2, d_)); says('step 1 quick check', m_['q'], 'The distance between', 'is')

# step 2: an endpoint from a midpoint
s = S[1]; _, P_ = pin('step 2 prob', s['prob'], [], [(3, -2), (-1, 4)]); M_, A_ = P_
dx_, dy_ = M_[0] - A_[0], M_[1] - A_[1]; B_ = sp.Tuple(2 * M_[0] - A_[0], 2 * M_[1] - A_[1])
ok('step 2: the step from A to M is 4 across and 6 down, and B is (7, -8)', (dx_, dy_) == (4, -6) and same(B_, pt_(7, -8)) and same(mid(A_, B_), M_), (dx_, dy_, B_))
pin('step 2 sol', s['sol'], [], [M_, A_, B_, A_, B_]); done('step 2 sol', s['sol'], dx_, dy_, B_, mid(A_, B_))
says('step 2 sol', s['sol'], 'the midpoint $M%s$ and the endpoint $A%s$' % (show(M_), show(A_)), 'changes by ' + chain(minus(M_[0], A_[0]), dx_), 'changes by ' + chain(minus(M_[1], A_[1]), dy_),
     '$(%s + %s, %s - %s) = %s$' % (M_[0], dx_, M_[1], -dy_, show(B_)), r'$\left(\dfrac{%s + %s}{2}, \dfrac{%s - %s}{2}\right) = %s$' % (A_[0], B_[0], A_[1], -B_[1], show(M_)))
pin('step 2 trap', s['trap'], [], [mid(A_, M_)]); done('step 2 trap', s['trap'], mid(A_, M_)); ok('step 2 trap: the midpoint of A and M is (1, 1)', same(mid(A_, M_), pt_(1, 1)))
says('step 2 trap', s['trap'], 'Finding the midpoint of $A$ and $M$', 'so the unknown point is an endpoint, on the far side of $M$ from $A$')
says('step 2', s['prob'], r'is the midpoint of $\overline{AB}$', 'point $A$ is at', 'What are the coordinates of $B$?')
pin('step 2 rule', s['rule']); pin('step 2 say', s['say'])
m_ = s['micro']; _, Q_ = pin('step 2 quick check', m_['q'], [], [(-4, 9), (10, 1)]); mm_ = mid(*Q_)
typed('step 2 quick check', m_['accept'], mm_[0], ['3', '3.0'], ['5', '7', '-7', '6'])
pin('step 2 quick check exp', m_['exp'], [], [mm_]); done('step 2 quick check', m_['q'] + ' ' + m_['exp'], mm_[0], mm_)
says('step 2 quick check', m_['exp'], r'$\dfrac{%s + %s}{2} = %s$' % (Q_[0][0], Q_[1][0], mm_[0])); says('step 2 quick check', m_['q'], 'has an $x$-coordinate of')

# step 3: the equation of a circle from its center and one point
s = S[2]; _, P_ = pin('step 3 prob', s['prob'], [], [(3, -1), (8, 11), (-9, 4)]); c_, on_, test_ = P_
r_ = dist(c_, on_); goal_ = circle(c_, r_ ** 2); dx_, dy_ = on_[0] - c_[0], on_[1] - c_[1]
ok('step 3: legs of 5 and 12 and a radius of 13', (dx_, dy_, r_) == (5, 12, 13), (dx_, dy_, r_))
curves('step 3 rule', s['rule'], (goal_, dict(h=c_[0], k=c_[1], r=r_))); pin('step 3 rule', s['rule']); pin('step 3 say', s['say'])
pin('step 3 sol', s['sol'], [], [c_, on_, test_]); e_ = curves('step 3 sol', s['sol'], goal_)
ok('step 3: the point (-9, 4) is on the circle, and the center and the radius read from the equation are the given ones', on(e_[0], test_) == 0 and on(e_[0], on_) == 0 and same(read_conic(e_[0])[0], c_) and read_conic(e_[0])[1] == r_)
done('step 3 sol', s['sol'], r_, r_ ** 2)
says('step 3 sol', s['sol'], root_chain(dx_, dy_, r_ ** 2, r_), '$(%s - %s)^2 + (%s + %s)^2$ $= %s + %s = %s$' % (test_[0], c_[0], test_[1], -c_[1], (test_[0] - c_[0]) ** 2, (test_[1] - c_[1]) ** 2, r_ ** 2),
     'so $%s$ is on the circle' % show(test_), 'the center $%s$ and the point $%s$ on the circle' % (show(c_), show(on_)))
pin('step 3 trap', s['trap']); curves('step 3 trap', s['trap'], wrong(circle((-c_[0], -c_[1]), r_))); done('step 3 trap', s['trap'])
says('step 3 trap', s['trap'], 'The equation subtracts the coordinates of the center, and the right side is the radius squared')
says('step 3', s['prob'], 'A circle has its center at', 'and passes through the point', 'What is the equation of the circle?', 'lie on the circle?')
m_ = s['micro']; t_ = m_['q'] + ' ' + m_['exp']; pin('step 3 quick check', t_)
e_ = equations(m_['q']); cc_, a_, b_ = read_conic(e_[0]); curves('step 3 quick check', t_, circle(cc_, a_ ** 2))
ok('step 3 quick check: a circle of radius 7 around (5, -2), read from the equation', same(cc_, pt_(5, -2)) and a_ == b_ == 7, (cc_, a_, b_))
typed('step 3 quick check', m_['accept'], a_, ['7', '7.0'], ['49', '24.5', '5', '14']); done('step 3 quick check', t_, a_)
says('step 3 quick check', m_['exp'], r'The right side is $r^2$, and $\sqrt{%s} = %s$' % (a_ ** 2, a_)); says('step 3 quick check', m_['q'], 'has a radius of')

# step 4: a reflection and then a translation
s = S[3]; n_, P_ = pin('step 4 prob', s['prob'], [3], [(1, 2), (4, 2), (4, 6)]); C_ = P_[2]
ok('step 4: the triangle of the figure and the move', [tuple(q_) for q_ in P_] == B.S4['tri'] and n_ == [B.S4['down']])
mv_ = moves(s['prob']); ok('step 4: the question describes a reflection and then a translation', len(mv_) == 2)
im1_ = sp.Tuple(*mv_[0](C_)); im2_ = moved(C_, s['prob'], 2)
ok('step 4: C goes to (-4, 6) and then to (-4, 3)', same(im1_, pt_(-4, 6)) and same(im2_, pt_(-4, 3)) and same(im1_, mirror(C_, *Y_AXIS)) and same(im2_, shift(im1_, 0, -n_[0])), (im1_, im2_))
ok('step 4: the solution lists the same two moves', same(moved(C_, given(s), 2), im2_))
pin('step 4 sol', s['sol'], n_, [C_, C_, im1_]); done('step 4 sol', s['sol'], im1_, im2_); axis_facts('step 4 sol', s['sol'], 1)
says('step 4 sol', s['sol'], 'so $%s$ goes to $%s$' % (show(C_), show(im1_)), 'Moving down subtracts from the $y$-coordinate: $(%s, %s - %s) = %s$' % (im1_[0], im1_[1], n_[0], show(im2_)))
w1_ = mirror(C_, *X_AXIS); w2_ = shift(w1_, 0, -n_[0])
pin('step 4 trap', s['trap'], [], [w1_, w2_]); done('step 4 trap', s['trap']); ok('step 4 trap: across the x-axis the point goes to (4, -6) and then to (4, -9)', same(w1_, pt_(4, -6)) and same(w2_, pt_(4, -9)))
says('step 4 trap', s['trap'], 'Reflecting across the $x$-axis by mistake', 'A reflection across the $y$-axis moves a point left or right')
g_ = goes(s['rule']); pin('step 4 rule', s['rule'], n_); pin('step 4 say', s['say'])
ok('step 4 rule: the two moves of the question, as rules for (x, y)', is_list(g_, [mirror((X_, Y_), *Y_AXIS), shift((X_, Y_), 0, -n_[0])]) and s['rule'].startswith('across the $y$-axis:') and 'down $3$:' in s['rule'], g_)
says('step 4', s['prob'], 'Triangle $ABC$ above has vertices', 'The triangle is reflected across the $y$-axis, and then the image is translated $3$ units down', 'What are the final coordinates of the image of $C$?')
m_ = s['micro']; _, Q_ = pin('step 4 quick check', m_['q'], [], [(7, -3)]); im_ = moved(Q_[0], m_['q'], 1)
typed('step 4 quick check', m_['accept'], im_[1], ['3', '3.0'], ['-3', '7', '-7'])
pin('step 4 quick check exp', m_['exp'], [], [im_]); done('step 4 quick check', m_['exp'], im_); axis_facts('step 4 quick check', m_['exp'], 1); says('step 4 quick check', m_['q'], 'The $y$-coordinate of its image is')

# step 5: the vertex and the crossings of a parabola
s = S[4]; pin('step 5 prob', s['prob']); e_ = curves('step 5 prob', s['prob'], parab(-1, 3, 4)); v_, up_ = read_parabola(e_[0]); roots_ = at(e_[0], y=0)
ok('step 5: the vertex is (3, 4), the parabola opens downward, and it crosses the x-axis at 1 and 5', same(v_, pt_(3, 4)) and not up_ and roots_ == [1, 5], (v_, up_, roots_))
curves('step 5 rule', s['rule'], (parab(-1, v_[0], v_[1]), dict(a=-1, h=v_[0], k=v_[1]))); pin('step 5 rule', s['rule']); pin('step 5 say', s['say'], [0])
ok('step 5: the equation in the givens is the equation of the question', equations(given(s)) == e_)
pin('step 5 sol', s['sol'], [0] + roots_, [v_]); curves('step 5 sol', s['sol'], parab(-1, 3, 4)); done('step 5 sol', s['sol'], v_, roots_[0], roots_[1], v_[0])
for x__ in roots_ + [v_[0]]:
    found('step 5 sol', x=x__)
half_ = (roots_[1] - roots_[0]) / 2
says('step 5 sol', s['sol'], 'It is $%s$' % show(v_), 'The coefficient in front is negative, so the parabola opens downward and the vertex is its highest point', '$0 = -(x - 3)^2 + 4$, so $(x - 3)^2 = %s$' % v_[1],
     '$x - %s = %s$ or $x - %s = %s$, so $x = %s$ or $x = %s$' % (v_[0], half_, v_[0], -half_, roots_[1], roots_[0]), 'the two crossings, $%s$ and $%s$, are the same distance from the axis of symmetry, $x = %s$' % (roots_[0], roots_[1], v_[0]))
ok('step 5: the two crossings are the same distance from the axis', v_[0] - roots_[0] == roots_[1] - v_[0] == half_ and half_ ** 2 == v_[1])
pin('step 5 trap', s['trap'], [], [(-v_[0], v_[1])]); done('step 5 trap', s['trap'], v_[0]); found('step 5 trap', x=v_[0])
says('step 5 trap', s['trap'], 'Reading the vertex as $%s$' % show((-v_[0], v_[1])), 'so $(x - %s)$ puts the vertex at $x = %s$' % (v_[0], v_[0]))
says('step 5', s['prob'], 'What is its vertex?', 'At which values of $x$ does it cross the $x$-axis?')
m_ = s['micro']; t_ = m_['q'] + ' ' + m_['exp']; e_ = equations(m_['q']); v_, up_ = read_parabola(e_[0]); curves('step 5 quick check', t_, parab(2, 6, 5))
ok('step 5 quick check: the vertex (6, 5), read from the equation, is the lowest point', same(v_, pt_(6, 5)) and up_, (v_, up_))
pin('step 5 quick check', t_, [v_[1]], [v_]); typed('step 5 quick check', m_['accept'], v_[1], ['5', '5.0'], ['6', '2', '-5', '-6']); done('step 5 quick check', t_, v_, v_[1])
says('step 5 quick check', m_['q'], 'opens upward', 'The least value of $y$ on the parabola is'); says('step 5 quick check', m_['exp'], 'The vertex, $%s$, is the lowest point' % show(v_))

# step 6: completing the square
s = S[5]; pin('step 6 prob', s['prob']); e_ = equations(s['prob']); c_, a_, b_ = read_conic(e_[0]); goal_ = circle(c_, a_ ** 2)
ok('step 6: a circle of radius 7 around (-5, 2), read from the equation of the question', same(c_, pt_(-5, 2)) and a_ == b_ == 7, (c_, a_, b_))
curves('step 6 prob', s['prob'], goal_); ok('step 6: the equation in the givens is the equation of the question', equations(given(s)) == e_)
lead_ = sp.Poly(eq_poly(e_[0]), X_, Y_); bx_, by_, k0_ = lead_.coeff_monomial(X_), lead_.coeff_monomial(Y_), -lead_.coeff_monomial(1)
ok('step 6: the coefficients 10 and -4, and the constant 20 after it moves', (bx_, by_, k0_) == (10, -4, 20) and lead_.coeff_monomial(X_ ** 2) == lead_.coeff_monomial(Y_ ** 2) == 1, (bx_, by_, k0_))
pin('step 6 sol', s['sol'], [bx_, bx_ / 2, by_, by_ / 2], [c_]); curves('step 6 sol', s['sol'], goal_, goal_, goal_)
done('step 6 sol', s['sol'], a_, (bx_ / 2) ** 2, (by_ / 2) ** 2)
says('step 6 sol', s['sol'], '$(x^2 + 10x) + (y^2 - 4y) = %s$' % k0_, 'Half of $%s$ is $%s$, and $%s^2 = %s$' % (bx_, bx_ / 2, bx_ / 2, (bx_ / 2) ** 2), 'Half of $%s$ is $%s$, and $(%s)^2 = %s$' % (by_, by_ / 2, by_ / 2, (by_ / 2) ** 2),
     '$= %s + %s + %s = %s$' % (k0_, (bx_ / 2) ** 2, (by_ / 2) ** 2, a_ ** 2), r'The center is $%s$ and the radius is $\sqrt{%s} = %s$' % (show(c_), a_ ** 2, a_))
pin('step 6 trap', s['trap'], [(bx_ / 2) ** 2, (by_ / 2) ** 2]); curves('step 6 trap', s['trap'], wrong(circle(c_, k0_))); done('step 6 trap', s['trap'], sp.sqrt(k0_))
says('step 6 trap', s['trap'], 'on the left side only', r'and a radius of $\sqrt{%s}$' % k0_, 'The same numbers must be added to both sides')
pin('step 6 rule', s['rule']); pin('step 6 say', s['say']); says('step 6 rule', s['rule'], 'for $x^2 + bx$, add the square of half of $b$ to both sides')
says('step 6', s['prob'], 'What are the center and the radius of the circle')
m_ = s['micro']; n_, _ = pin('step 6 quick check', m_['q']); bq_ = sp.Poly(to_obj(formulas(m_['q'])[0]), X_).coeff_monomial(X_)
ok('step 6 quick check: half of 12 is 6, and its square is 36', (bq_, bq_ / 2, (bq_ / 2) ** 2) == (12, 6, 36) and sp.expand((X_ + bq_ / 2) ** 2 - (X_ ** 2 + bq_ * X_) - (bq_ / 2) ** 2) == 0)
typed('step 6 quick check', m_['accept'], (bq_ / 2) ** 2, ['36', '36.0'], ['6', '12', '144', '24'])
pin('step 6 quick check exp', m_['exp'], [bq_, bq_ / 2]); done('step 6 quick check', m_['exp'], (bq_ / 2) ** 2)
says('step 6 quick check', m_['exp'], 'Half of $%s$ is $%s$, and $%s^2 = %s$' % (bq_, bq_ / 2, bq_ / 2, (bq_ / 2) ** 2), '$x^2 + 12x + 36 = (x + 6)^2$'); says('step 6 quick check', m_['q'], 'To complete the square for $x^2 + 12x$, the number to add is')

# step 7: the center, the major axis and the highest point of an ellipse
s = S[6]; pin('step 7 prob', s['prob']); e_ = equations(s['prob']); c_, a_, b_ = read_conic(e_[0]); goal_ = ellipse(c_, a_, b_); top_ = sp.Tuple(c_[0], max(at(e_[0], x=c_[0])))
ok('step 7: an ellipse around (1, -2) that reaches 3 across and 5 up, read from the equation; its highest point is (1, 3)', same(c_, pt_(1, -2)) and (a_, b_) == (3, 5) and same(top_, pt_(1, 3)), (c_, a_, b_, top_))
curves('step 7 prob', s['prob'], goal_); curves('step 7 rule', s['rule'], (goal_, dict(h=c_[0], k=c_[1], a=a_, b=b_))); pin('step 7 rule', s['rule']); pin('step 7 say', s['say'])
ok('step 7: the equation in the givens is the equation of the question', equations(given(s)) == e_)
pin('step 7 sol', s['sol'], [b_], [c_]); curves('step 7 sol', s['sol'], goal_); done('step 7 sol', s['sol'], c_, a_, b_, 2 * max(a_, b_), top_)
says('step 7 sol', s['sol'], 'It is $%s$' % show(c_), r'$\sqrt{%s} = %s$ units left and right, and $\sqrt{%s} = %s$ units up and down' % (a_ ** 2, a_, b_ ** 2, b_),
     r'The longer reach is %s, so the major axis has a length of $2 \cdot %s = %s$' % ('vertical' if b_ > a_ else 'horizontal', max(a_, b_), 2 * max(a_, b_)),
     'It is $%s$ units above the center, at $(%s, %s + %s) = %s$' % (b_, c_[0], c_[1], b_, show(top_)))
w_ = sp.Tuple(c_[0], c_[1] + b_ ** 2)
pin('step 7 trap', s['trap'], [b_ ** 2], [w_]); done('step 7 trap', s['trap'], b_); ok('step 7 trap: with 25 as the reach, the highest point would be (1, 23)', same(w_, pt_(1, 23)))
says('step 7 trap', s['trap'], 'Using $%s$ as the reach' % b_ ** 2, r'so the ellipse reaches $\sqrt{%s} = %s$ units up and down' % (b_ ** 2, b_))
says('step 7', s['prob'], 'What is its center?', 'What is the length of its major axis?', 'What is its highest point?')
m_ = s['micro']; t_ = m_['q'] + ' ' + m_['exp']; e_ = equations(m_['q']); cc_, a_, b_ = read_conic(e_[0]); curves('step 7 quick check', t_, ellipse(cc_, a_, b_)); xs_ = at(e_[0], y=0)
ok('step 7 quick check: the ellipse crosses the x-axis at -8 and 8', same(cc_, pt_(0, 0)) and (a_, b_) == (8, 6) and xs_ == [-8, 8], (cc_, a_, b_, xs_))
pin('step 7 quick check', t_, [0]); typed('step 7 quick check', m_['accept'], max(xs_), ['8', '8.0'], ['-8', '64', '6', '36']); done('step 7 quick check', t_, max(xs_)); found('step 7 quick check', x=max(xs_))
says('step 7 quick check', m_['q'], 'crosses the positive $x$-axis at $x =$'); says('step 7 quick check', m_['exp'], 'On the $x$-axis, $y$ is $0$, so $x^2 = %s$ and the positive value is $x = %s$' % (a_ ** 2, max(xs_)))

# step 8: a rotation of a segment
s = S[7]; _, P_ = pin('step 8 prob', s['prob'], [], [(2, 1), (5, 3)], [90]); A_, B_ = P_
ok('step 8: the segment of the figure', (tuple(A_), tuple(B_)) == (B.S8['a'], B.S8['b']))
ia_, ib_ = moved(A_, s['prob'], 1), moved(B_, s['prob'], 1)
ok('step 8: A goes to (-1, 2) and B goes to (-3, 5), a quarter turn counterclockwise', same(ia_, pt_(-1, 2)) and same(ib_, pt_(-3, 5)) and same(ia_, turn(A_, 90)) and same(moved(A_, given(s), 1), ia_), (ia_, ib_))
pin('step 8 sol', s['sol'], [], [A_, B_, A_, ia_, B_, ib_], [90]); done('step 8 sol', s['sol'])
ok('step 8 sol: the rule for (x, y) is the quarter turn counterclockwise', is_list(goes(s['sol']), [turn((X_, Y_), 90)]) and is_list(goes(s['rule']), [turn((X_, Y_), 90)]), (goes(s['sol']), goes(s['rule'])))
says('step 8 sol', s['sol'], 'so $%s$ goes to $%s$' % (show(A_), show(ia_)), '$%s$ goes to $%s$' % (show(B_), show(ib_)),
     'the segment starts in the %s quadrant, and a quarter turn counterclockwise moves it to the %s quadrant, where $x$ is %s and $y$ is %s' % (quadrant(A_), quadrant(ia_), 'negative' if ia_[0] < 0 else 'positive', 'negative' if ia_[1] < 0 else 'positive'))
ok('step 8: both ends of the segment are in one quadrant, before and after the turn', quadrant(A_) == quadrant(B_) and quadrant(ia_) == quadrant(ib_))
w1_, w2_ = mirror(A_, *DIAGONAL), mirror(B_, *DIAGONAL)
pin('step 8 trap', s['trap'], [], [w1_, w2_]); curves('step 8 trap', s['trap'], line(1, 0)); done('step 8 trap', s['trap'])
ok('step 8 trap: trading the coordinates gives (1, 2) and (3, 5), the mirror images across the line y = x', same(w1_, pt_(1, 2)) and same(w2_, pt_(3, 5)) and same(moved(A_, s['trap'], 1), w1_))
says('step 8 trap', s['trap'], 'Trading the coordinates without changing a sign', 'That is a reflection across the line $y = x$, not a rotation')
pin('step 8 rule', s['rule'], [], [], [90]); pin('step 8 say', s['say']); says('step 8 rule', s['rule'], r'$90^\circ$ counterclockwise about the origin: $(x, y)$ goes to $(-y, x)$')
says('step 8', s['prob'], 'The segment above has endpoints', r'It is rotated $90^\circ$ counterclockwise about the origin', 'What are the endpoints of its image?')
m_ = s['micro']; _, Q_ = pin('step 8 quick check', m_['q'], [], [(6, -2)], [180]); im_ = moved(Q_[0], m_['q'], 1)
ok('step 8 quick check: a half turn sends (6, -2) to (-6, 2)', same(im_, pt_(-6, 2)) and same(im_, turn(Q_[0], 180)) and same(im_, turn(Q_[0], -180)), im_)
typed('step 8 quick check', m_['accept'], im_[0], ['-6', '−6', '-6.0'], ['6', '2', '-2'])
pin('step 8 quick check exp', m_['exp'], [], [im_], [180]); done('step 8 quick check', m_['exp'], im_)
says('step 8 quick check', m_['exp'], r'A rotation of $180^\circ$ changes both signs'); says('step 8 quick check', m_['q'], 'The $x$-coordinate of its image is')
# step 9: the area of a triangle between two lines and the x-axis
s = S[8]; pin('step 9 prob', s['prob']); e_ = curves('step 9 prob', s['prob'], line(B.S9['m1'], B.S9['b1']), line(B.S9['m2'], B.S9['b2'])); Ls_ = lines_in(s['prob']); K_ = triangle(Ls_[2], Ls_[0], Ls_[1])
ok('step 9: the two lines of the figure and the x-axis; the corners where they meet are (-1, 0), (5, 0) and (3, 4)', len(Ls_) == 3 and Ls_[2] is AXIS['x'] and is_list(K_, [pt_(-1, 0), pt_(5, 0), pt_(3, 4)]) and s.get('fig') == 's9', K_)
base_, h_, area_ = dist(K_[0], K_[1]), away(K_[2], Ls_[2]), enclosed(K_)
ok('step 9: a base of 6, a height of 4 and an area of 12; half of the base times the height is the area inside the three corners', (base_, h_, area_) == (6, 4, 12) and area_ == base_ * h_ / 2, (base_, h_, area_))
ok('step 9: the lines in the givens are the lines of the question', equations(given(s)) == e_ and len(lines_in(given(s))) == 3 and lines_in(given(s))[2] is AXIS['x'], given(s))
pin('step 9 sol', s['sol'], [0, h_], K_); curves('step 9 sol', s['sol'], line(B.S9['m1'], B.S9['b1']), line(B.S9['m2'], B.S9['b2']))
found('step 9 sol', x=K_[0][0]); found('step 9 sol', x=K_[1][0]); found('step 9 sol', x=K_[2][0], y=K_[2][1]); done('step 9 sol', s['sol'], base_, area_)
ok('step 9 sol: each line is zero on the x-axis at its own corner, and the third corner is on both lines', on(e_[0], K_[0]) == 0 and on(e_[1], K_[1]) == 0 and K_[0][1] == K_[1][1] == 0 and on(e_[0], K_[2]) == 0 and on(e_[1], K_[2]) == 0)
says('step 9 sol', s['sol'], 'Set $y$ to $0$. The first line gives $x = %s$, and the second gives $2x = 10$, so $x = %s$' % (K_[0][0], K_[1][0]), 'Two corners are $%s$ and $%s$' % (show(K_[0]), show(K_[1])),
     '$x + 1 = -2x + 10$ gives $3x = 9$, so $x = %s$ and $y = %s + 1 = %s$' % (K_[2][0], K_[2][0], K_[2][1]), 'The third corner is $%s$' % show(K_[2]), 'The base is ' + chain(minus(K_[1][0], K_[0][0]), base_),
     'The height is the $y$-coordinate of the third corner, which is $%s$' % h_, r'$\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (base_, h_, area_))
yi_ = at(e_[1], x=0)[0]; w_ = base_ * yi_ / 2
pin('step 9 trap', s['trap'], [yi_, h_], [K_[2]]); done('step 9 trap', s['trap'], w_)
ok('step 9 trap: the second line crosses the y-axis at 10, which is not the height; with 10 as the height the area would be 30', (yi_, w_) == (10, 30) and yi_ != h_, (yi_, w_))
says('step 9 trap', s['trap'], 'Using $%s$, the $y$-intercept of the second line, as the height' % yi_, r'That gives $\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (base_, yi_, w_),
     'The height is measured from the base to the opposite corner, $%s$, so it is $%s$' % (show(K_[2]), h_))
pin('step 9 rule', s['rule']); pin('step 9 say', s['say']); says('step 9 rule', s['rule'], 'find the corners, then use half of the base times the height')
says('step 9', s['prob'], 'and the $x$-axis enclose the shaded triangle above', 'What is the area of the triangle?')
m_ = s['micro']; pin('step 9 quick check', m_['q']); _, P_ = pin('step 9 quick check exp', m_['exp'], [], [(12, 0), (0, 3)]); Ls_ = lines_in(m_['q']); K_ = corners(*Ls_)
curves('step 9 quick check', m_['q'] + ' ' + m_['exp'], line_through(P_[0], P_[1]))
ok('step 9 quick check: the line crosses the axes at (12, 0) and (0, 3), the points of the explanation, and the area inside the three corners is 18', len(Ls_) == 3 and is_list([K_[0], K_[2]], P_) and same(K_[1], pt_(0, 0)) and enclosed(K_) == 18, K_)
typed('step 9 quick check', m_['accept'], enclosed(K_), ['18', '18.0'], ['36', '15', '9', '12'])
done('step 9 quick check', m_['exp'], enclosed(K_)); says('step 9 quick check', m_['q'], 'and the two axes form a triangle. Its area is')
says('step 9 quick check', m_['exp'], r'so the area is $\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (K_[0][0], K_[2][1], enclosed(K_)))
ok('the cards of the worked examples: what each one asks first', [s['say'][:28] for s in S] == ['Find the change in $x$ and t', 'Decide whether the question ', 'Find the center and the radi', 'Take one move at a time, and', 'Read the vertex and the dire',
   'Group the $x$ terms and the ', 'Find the center, then take t', 'Rotate each endpoint with th', 'Find the three corners first'], [s['say'][:28] for s in S])
# ───────────────────────── 5. Skill Practice ─────────────────────────
def choices(label, options, correct, value, mistakes, kind='number'):
    """The answer choices of one question. `mistakes` gives, for each named mistake, the value that it leads to, worked out
    here; each one must be exactly one of the other three choices. Returns the letter of each mistake, so that the note
    under the question can be checked against it."""
    letters_ = {}
    for name_, v in mistakes.items():
        hits = []
        for k_, o in enumerate(options):
            f_ = formulas(o)
            try:
                if len(f_) == 1 and (same_curve(eq_poly(f_[0]), v.poly) if kind == 'equation' else same(to_obj(f_[0]), v)):
                    hits.append('ABCD'[k_])
            except (Skip, TypeError):
                pass
        ok('%s: one choice is the result of the mistake "%s"' % (label, name_), len(hits) == 1, (name_, hits))
        letters_[name_] = hits[0] if len(hits) == 1 else '?'
    others = {letters_[n_]: mistakes[n_] for n_ in mistakes if letters_[n_] != '?'}
    {'number': number_mc, 'point': point_mc, 'equation': eq_mc}[kind](label, options, correct, value, others)
    return letters_


def coeffs(tex):
    """The polynomial of an equation in x and y, to read its coefficients."""
    return sp.Poly(eq_poly(tex), X_, Y_)


def squares(tex):
    """For a circle with its squares multiplied out: the coefficients of x and y, the numbers that complete the two squares,
    and the constant once it is on the right side."""
    p_ = coeffs(tex)
    ok('%s: x^2 and y^2 have a coefficient of 1' % tex, p_.coeff_monomial(X_ ** 2) == p_.coeff_monomial(Y_ ** 2) == 1)
    bx_, by_ = p_.coeff_monomial(X_), p_.coeff_monomial(Y_)
    return bx_, by_, (bx_ / 2) ** 2, (by_ / 2) ** 2, -p_.coeff_monomial(1)


ok('Skill Practice sections', [sec['sec'] for sec in FL] == ['A. Distance and midpoint', 'B. Circles', 'C. Translations, reflections and rotations', 'D. Parabolas', 'E. Completing the square and ellipses', 'F. Area enclosed by lines'])
# A. distance and midpoint
it = item('A', 1); _, P_ = pin('skill A1', it['q'], [], [(3, 1), (7, 4)]); dx_, dy_, d_ = P_[1][0] - P_[0][0], P_[1][1] - P_[0][1], dist(*P_)
typed('skill A1', it['accept'], d_, ['5', '5.0'], ['7', '25', '1', '3.5']); pin('skill A1 exp', it['exp'], [dx_, dy_]); done('skill A1', it['exp'], d_)
says('skill A1', it['exp'], 'The differences are $%s$ and $%s$, and ' % (dx_, dy_) + root_chain(dx_, dy_, d_ ** 2, d_)); says('skill A1', it['q'], 'The distance between', 'is')
it = item('A', 2); _, P_ = pin('skill A2', it['q'], [], [(-5, 2), (-5, -9)]); d_ = dist(*P_)
ok('skill A2: the two points share an x-coordinate, and they are 11 apart', P_[0][0] == P_[1][0] and d_ == 11 == P_[0][1] - P_[1][1], d_)
typed('skill A2', it['accept'], d_, ['11', '11.0'], ['7', '-7', '-11', '10']); pin('skill A2 exp', it['exp']); done('skill A2', it['exp'], d_)
says('skill A2', it['exp'], 'The points have the same $x$-coordinate, so the distance is ' + chain(minus(P_[0][1], P_[1][1]), d_))
it = item('A', 3); _, P_ = pin('skill A3', it['q'], [], [(-6, 5), (2, -1)]); mm_ = mid(*P_)
typed('skill A3', it['accept'], mm_[0], ['-2', '−2', '-2.0'], ['2', '-4', '4', '-8']); pin('skill A3 exp', it['exp'], [], [mm_]); done('skill A3', it['exp'], mm_[0], mm_)
says('skill A3', it['exp'], r'$\dfrac{%s + %s}{2} = %s$' % (P_[0][0], P_[1][0], mm_[0]), 'The midpoint is $%s$' % show(mm_)); says('skill A3', it['q'], 'has an $x$-coordinate of')
it = item('A', 4); _, P_ = pin('skill A4', it['q'], [], [(5, 4), (2, 9)]); M_, A_ = P_; B_ = sp.Tuple(2 * M_[0] - A_[0], 2 * M_[1] - A_[1]); drop_ = A_[1] - M_[1]
ok('skill A4: (5, 4) is the midpoint of (2, 9) and (8, -1)', same(mid(A_, B_), M_) and same(B_, pt_(8, -1)) and drop_ == 5, (B_, drop_))
typed('skill A4', it['accept'], B_[1], ['-1', '−1', '-1.0'], ['1', '8', '6.5', '14']); pin('skill A4 exp', it['exp'], [drop_, drop_], [A_, M_, B_]); done('skill A4', it['exp'], B_[1], B_); found('skill A4', a=B_[0], b=B_[1])
says('skill A4', it['exp'], 'From $%s$ to $%s$, the $y$-coordinate goes down by $%s$' % (show(A_), show(M_), drop_), 'gives $b = %s - %s = %s$' % (M_[1], drop_, B_[1]), 'The other endpoint is $%s$' % show(B_))
says('skill A4', it['q'], 'is the midpoint of the segment from', 'to $(a, b)$. The value of $b$ is')

# B. circles
it = item('B', 1); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); c_, a_, b_ = read_conic(e_[0]); curves('skill B1', t_, circle(c_, a_ ** 2))
ok('skill B1: a circle of radius 9 around (3, -7), read from the equation', same(c_, pt_(3, -7)) and a_ == b_ == 9, (c_, a_, b_))
pin('skill B1', it['q']); pin('skill B1 exp', it['exp']); typed('skill B1', it['accept'], a_, ['9', '9.0'], ['81', '3', '7', '40.5']); done('skill B1', it['exp'], a_)
says('skill B1', it['exp'], r'The right side is $r^2$, and $\sqrt{%s} = %s$' % (a_ ** 2, a_)); says('skill B1', it['q'], 'has a radius of')
it = item('B', 2); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); c_, a_, b_ = read_conic(e_[0]); curves('skill B2', t_, circle(c_, a_ ** 2))
ok('skill B2: a circle around (-6, 2), read from the equation', same(c_, pt_(-6, 2)) and a_ == b_ and a_ ** 2 == 10, (c_, a_, b_))
pin('skill B2', it['q']); pin('skill B2 exp', it['exp'], [], [c_]); typed('skill B2', it['accept'], c_[0], ['-6', '−6', '-6.0'], ['6', '2', '10', '-2']); done('skill B2', it['exp'], c_)
says('skill B2', it['exp'], 'The equation subtracts the coordinates of the center, so the center is $%s$' % show(c_)); says('skill B2', it['q'], 'The center of the circle', 'has an $x$-coordinate of')
it = item('B', 3); _, P_ = pin('skill B3', it['q'], [], [(-7, 24)]); r_ = dist((0, 0), P_[0])
typed('skill B3', it['accept'], r_, ['25', '25.0'], ['17', '31', '625', '24']); pin('skill B3 exp', it['exp']); done('skill B3', it['exp'], r_)
says('skill B3', it['exp'], r'$\sqrt{(%s)^2 + %s^2} = \sqrt{%s} = %s$' % (P_[0][0], P_[0][1], r_ ** 2, r_)); says('skill B3', it['q'], 'A circle centered at the origin passes through', 'Its radius is')
it = item('B', 4); t_ = it['q'] + ' ' + it['exp']; _, P_ = pin('skill B4', it['q'], [], [(-1, 2)]); fc_ = FG['f_b4']['circles'][0]; c_ = P_[0]; r_ = sp.Integer(fc_['r']); edge_ = sp.Tuple(c_[0] + r_, c_[1])
ok('skill B4: the circle of the figure has its center at (-1, 2) and a radius of 4', tuple(fc_['c']) == tuple(c_) == B.FB4['c'] and r_ == B.FB4['r'] == 4 and it.get('fig') == 'f_b4', fc_)
curves('skill B4', t_, (circle(c_, r_ ** 2), dict(k=r_ ** 2))); typed('skill B4', it['accept'], r_ ** 2, ['16', '16.0'], ['4', '8', '2', '-16'])
pin('skill B4 exp', it['exp'], [r_], [c_, edge_]); done('skill B4', it['exp'], r_ ** 2)
says('skill B4', it['exp'], 'The circle reaches from its center, $%s$, to $%s$, so its radius is $%s$ and $k = %s^2 = %s$' % (show(c_), show(edge_), r_, r_, r_ ** 2))
says('skill B4', it['q'], 'The circle below has its center at', 'and its equation is $(x + 1)^2 + (y - 2)^2 = k$. The value of $k$ is')

# C. translations, reflections and rotations
it = item('C', 1); n_, P_ = pin('skill C1', it['q'], [4, 6], [(-3, 8)]); im_ = moved(P_[0], it['q'], 1)
ok('skill C1: 4 right and 6 down sends (-3, 8) to (1, 2)', same(im_, pt_(1, 2)) and same(im_, shift(P_[0], n_[0], -n_[1])), im_)
typed('skill C1', it['accept'], im_[1], ['2', '2.0'], ['1', '14', '-2', '4']); pin('skill C1 exp', it['exp']); done('skill C1', it['exp'], im_)
says('skill C1', it['exp'], 'The image is $(%s + %s, %s - %s) = %s$' % (P_[0][0], n_[0], P_[0][1], n_[1], show(im_))); says('skill C1', it['q'], 'The $y$-coordinate of its image is')
it = item('C', 2); _, P_ = pin('skill C2', it['q'], [], [(4, -9)]); im_ = moved(P_[0], it['q'], 1)
ok('skill C2: the mirror image of (4, -9) across the y-axis is (-4, -9)', same(im_, pt_(-4, -9)), im_)
typed('skill C2', it['accept'], im_[0], ['-4', '−4', '-4.0'], ['4', '9', '-9']); pin('skill C2 exp', it['exp'], [], [im_]); done('skill C2', it['exp'], im_); axis_facts('skill C2', it['exp'], 1)
says('skill C2', it['q'], 'The $x$-coordinate of its image is')
it = item('C', 3); t_ = it['q'] + ' ' + it['exp']; _, P_ = pin('skill C3', it['q'], [], [(2, 7)]); im_ = moved(P_[0], it['q'], 1); curves('skill C3', t_, line(1, 0))
ok('skill C3: the mirror image of (2, 7) across the line y = x is (7, 2)', same(im_, pt_(7, 2)), im_)
typed('skill C3', it['accept'], im_[0], ['7', '7.0'], ['2', '-7', '-2']); pin('skill C3 exp', it['exp'], [], [im_]); done('skill C3', it['exp'], im_)
says('skill C3', it['exp'], 'The coordinates trade places, so the image is $%s$' % show(im_)); says('skill C3', it['q'], 'The $x$-coordinate of its image is')
it = item('C', 4); _, P_ = pin('skill C4', it['q'], [], [(5, -2)], [90]); p_ = P_[0]; im_ = moved(p_, it['q'], 1)
ok('skill C4: a quarter turn counterclockwise sends (5, -2) to (2, 5)', same(im_, pt_(2, 5)) and it.get('mc') is True, im_)
w_ = dict(clockwise=turn(p_, -90), half=turn(p_, 180), flip=mirror(p_, *X_AXIS)); L_ = choices('skill C4', it['opts'], it['correct'], im_, w_, 'point')
pin('skill C4 exp', it['exp'], [], [p_, im_, w_['clockwise'], w_['half']], [90, 180]); done('skill C4', it['exp'])
ok('skill C4: the rule in the explanation is the quarter turn counterclockwise', is_list(goes(it['exp']), [turn((X_, Y_), 90)]), goes(it['exp']))
says('skill C4', it['exp'], 'so $%s$ goes to $%s$' % (show(p_), show(im_)), 'The point $%s$ is the result of a clockwise turn' % show(w_['clockwise']), r'and $%s$ is the result of a turn of $180^\circ$' % show(w_['half']))
says('skill C4', it['q'], 'Which point is its image?')

# D. parabolas
it = item('D', 1); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); v_, up_ = read_parabola(e_[0]); curves('skill D1', t_, parab(3, 4, -7))
ok('skill D1: the vertex (4, -7), read from the equation', same(v_, pt_(4, -7)), v_)
pin('skill D1', it['q']); pin('skill D1 exp', it['exp'], [], [v_]); typed('skill D1', it['accept'], v_[0], ['4', '4.0'], ['-4', '-7', '3', '7']); done('skill D1', it['exp'], v_)
says('skill D1', it['exp'], 'In vertex form the vertex is $(h, k)$, which here is $%s$' % show(v_)); says('skill D1', it['q'], 'The vertex of the parabola', 'has an $x$-coordinate of')
it = item('D', 2); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); v_, up_ = read_parabola(e_[0]); curves('skill D2', t_, quad(1, 8, 3)); p_ = coeffs(e_[0])
aq_, bq_ = -p_.coeff_monomial(X_ ** 2) / p_.coeff_monomial(Y_), -p_.coeff_monomial(X_) / p_.coeff_monomial(Y_)
ok('skill D2: the vertex is at x = -4, read from the equation, and the coefficients are 1 and 8', v_[0] == -4 and (aq_, bq_) == (1, 8), (v_, aq_, bq_))
pin('skill D2', it['q']); pin('skill D2 exp', it['exp']); typed('skill D2', it['accept'], v_[0], ['-4', '−4', '-4.0'], ['4', '8', '-8', '-13']); done('skill D2', it['exp'], v_[0]); found('skill D2', x=v_[0])
says('skill D2', it['exp'], r'$x = -\dfrac{%s}{2 \cdot %s} = %s$' % (bq_, aq_, v_[0])); says('skill D2', it['q'], 'The vertex of the parabola', 'has an $x$-coordinate of')
it = item('D', 3); n_, _ = pin('skill D3', it['q'], [-2, 10]); v_, _ = read_parabola('y = (x - (%s))(x - (%s))' % tuple(n_))
ok('skill D3: a parabola that crosses at -2 and 10 has its axis at x = 4', v_[0] == 4 == (n_[0] + n_[1]) / 2, v_)
typed('skill D3', it['accept'], v_[0], ['4', '4.0'], ['6', '8', '12', '-4']); pin('skill D3 exp', it['exp']); done('skill D3', it['exp'], v_[0]); found('skill D3', x=v_[0], c=v_[0])
says('skill D3', it['exp'], r'The axis is halfway between the two crossings: $\dfrac{%s + %s}{2} = %s$' % (n_[0], n_[1], v_[0])); says('skill D3', it['q'], 'A parabola crosses the $x$-axis at', 'Its axis of symmetry is the line $x = c$. The value of $c$ is')
it = item('D', 4); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); v_, up_ = read_parabola(e_[0]); curves('skill D4', t_, parab(-1, -1, 12))
ok('skill D4: the vertex (-1, 12), read from the equation, is the highest point', same(v_, pt_(-1, 12)) and not up_, (v_, up_))
pin('skill D4', it['q']); pin('skill D4 exp', it['exp'], [], [v_]); typed('skill D4', it['accept'], v_[1], ['12', '12.0'], ['-1', '1', '11', '-12']); done('skill D4', it['exp'], v_)
says('skill D4', it['exp'], 'The parabola opens downward, and its vertex, $%s$, is its highest point' % show(v_)); says('skill D4', it['q'], 'The greatest value of $y$ on the parabola')

# E. completing the square and ellipses
it = item('E', 1); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); c_, a_, b_ = read_conic(e_[0]); curves('skill E1', t_, circle(c_, a_ ** 2), circle(c_, a_ ** 2)); bx_, by_, sx_, sy_, k0_ = squares(e_[0])
ok('skill E1: a circle of radius 7 around (7, 0), read from the equation; the number to add is 49', same(c_, pt_(7, 0)) and a_ == b_ == 7 and (bx_, by_, sx_, sy_, k0_) == (-14, 0, 49, 0, 0), (c_, a_, bx_, sx_))
pin('skill E1', it['q']); pin('skill E1 exp', it['exp'], [sx_]); typed('skill E1', it['accept'], a_, ['7', '7.0'], ['14', '49', '-7', '3.5']); done('skill E1', it['exp'], a_)
says('skill E1', it['exp'], r'Adding $%s$ to both sides gives $(x - 7)^2 + y^2 = %s$, and $\sqrt{%s} = %s$' % (sx_, k0_ + sx_, a_ ** 2, a_)); says('skill E1', it['q'], 'has a radius of')
it = item('E', 2); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); c_, a_, b_ = read_conic(e_[0]); curves('skill E2', t_, circle(c_, a_ ** 2), circle(c_, a_ ** 2)); bx_, by_, sx_, sy_, k0_ = squares(e_[0])
ok('skill E2: a circle of radius 5 around (-1, 4), read from the equation; the numbers to add are 1 and 16', same(c_, pt_(-1, 4)) and a_ == b_ == 5 and (bx_, by_, sx_, sy_, k0_) == (2, -8, 1, 16, 8), (c_, a_, sx_, sy_, k0_))
pin('skill E2', it['q']); pin('skill E2 exp', it['exp']); typed('skill E2', it['accept'], a_, ['5', '5.0'], ['25', '8', '3', '-5']); done('skill E2', it['exp'], a_)
says('skill E2', it['exp'], r'$(x + 1)^2 + (y - 4)^2$ $= %s + %s + %s = %s$, and $\sqrt{%s} = %s$' % (k0_, sx_, sy_, a_ ** 2, a_ ** 2, a_)); says('skill E2', it['q'], 'has a radius of')
it = item('E', 3); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); c_, a_, b_ = read_conic(e_[0]); curves('skill E3', t_, ellipse(c_, a_, b_))
ok('skill E3: an ellipse around the origin that reaches 7 across and 10 up, read from the equation', same(c_, pt_(0, 0)) and (a_, b_) == (7, 10), (c_, a_, b_))
pin('skill E3', it['q']); pin('skill E3 exp', it['exp']); typed('skill E3', it['accept'], 2 * max(a_, b_), ['20', '20.0'], ['10', '14', '100', '200']); done('skill E3', it['exp'], max(a_, b_), 2 * max(a_, b_))
says('skill E3', it['exp'], r'The longer reach is $\sqrt{%s} = %s$, %s, so the major axis has a length of $2 \cdot %s = %s$' % (max(a_, b_) ** 2, max(a_, b_), 'up and down' if b_ > a_ else 'left and right', max(a_, b_), 2 * max(a_, b_)))
says('skill E3', it['q'], 'The major axis of the ellipse', 'has a length of')
it = item('E', 4); t_ = it['q'] + ' ' + it['exp']; e_ = equations(it['q']); c_, a_, b_ = read_conic(e_[0]); curves('skill E4', t_, ellipse(c_, a_, b_)); low_ = sp.Tuple(c_[0], min(at(e_[0], x=c_[0])))
ok('skill E4: an ellipse around (3, 5) that reaches 2 across and 9 up, read from the equation; its lowest point is (3, -4)', same(c_, pt_(3, 5)) and (a_, b_) == (2, 9) and same(low_, pt_(3, -4)), (c_, a_, b_, low_))
pin('skill E4', it['q']); pin('skill E4 exp', it['exp'], [], [c_]); typed('skill E4', it['accept'], low_[1], ['-4', '−4', '-4.0'], ['14', '4', '-76', '3', '5']); done('skill E4', it['exp'], b_, low_)
says('skill E4', it['exp'], r'The center is $%s$, and the ellipse reaches $\sqrt{%s} = %s$ units down, to $(%s, %s - %s) = %s$' % (show(c_), b_ ** 2, b_, c_[0], c_[1], b_, show(low_)))
says('skill E4', it['q'], 'The lowest point of the ellipse', 'has a $y$-coordinate of')

# F. area enclosed by lines
it = item('F', 1); pin('skill F1', it['q']); _, P_ = pin('skill F1 exp', it['exp'], [], [(6, 0), (0, 9)]); Ls_ = lines_in(it['q']); K_ = corners(*Ls_)
curves('skill F1', it['q'] + ' ' + it['exp'], line_through(P_[0], P_[1]))
ok('skill F1: the line crosses the axes at (6, 0) and (0, 9), the points of the explanation, and the area inside the three corners is 27', len(Ls_) == 3 and is_list([K_[0], K_[2]], P_) and same(K_[1], pt_(0, 0)) and enclosed(K_) == 27, K_)
typed('skill F1', it['accept'], enclosed(K_), ['27', '27.0'], ['54', '15', '13.5', '18']); done('skill F1', it['exp'], enclosed(K_))
says('skill F1', it['exp'], r'so the area is $\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (K_[0][0], K_[2][1], enclosed(K_))); says('skill F1', it['q'], 'and the two axes form a triangle. Its area is')
it = item('F', 2); pin('skill F2', it['q']); pin('skill F2 exp', it['exp']); Ls_ = lines_in(it['q']); K_ = corners(Ls_[0], Ls_[2], Ls_[1], Ls_[3]); w_, h_ = dist(K_[0], K_[1]), dist(K_[1], K_[2])
ok('skill F2: two vertical and two horizontal lines; the corners are (-3, 2), (4, 2), (4, 7) and (-3, 7), a rectangle 7 wide and 5 high with an area of 35 inside its corners',
   len(Ls_) == 4 and is_list(K_, [pt_(-3, 2), pt_(4, 2), pt_(4, 7), pt_(-3, 7)]) and square_corners(K_) and (w_, h_) == (7, 5) and enclosed(K_) == 35 == w_ * h_, (K_, w_, h_))
found('skill F2', x=K_[0][0]); found('skill F2', x=K_[1][0]); found('skill F2', y=K_[0][1]); found('skill F2', y=K_[2][1])
typed('skill F2', it['accept'], enclosed(K_), ['35', '35.0'], ['24', '5', '12', '7']); done('skill F2', it['exp'], w_, h_, enclosed(K_))
says('skill F2', it['exp'], 'The width is %s and the height is %s, so the area is $%s \\cdot %s = %s$' % (chain(minus(K_[1][0], K_[0][0]), w_), chain(minus(K_[2][1], K_[1][1]), h_), w_, h_, enclosed(K_)))
says('skill F2', it['q'], 'The lines $x = %s$, $x = %s$, $y = %s$ and $y = %s$ form a rectangle. Its area is' % (K_[0][0], K_[1][0], K_[0][1], K_[2][1]))
it = item('F', 3); pin('skill F3', it['q']); n_, P_ = pin('skill F3 exp', it['exp'], [10, 5], [(5, 5), (0, 0), (10, 0)]); curves('skill F3', it['q'] + ' ' + it['exp'], line(1, 0), line(-1, 10))
Ls_ = lines_in(it['q']); K_ = triangle(Ls_[2], Ls_[0], Ls_[1]); base_, h_ = dist(K_[0], K_[1]), away(K_[2], Ls_[2])
ok('skill F3: two lines and the x-axis; the corners where they meet are (0, 0), (10, 0) and (5, 5), the points of the explanation', len(Ls_) == 3 and Ls_[2] is AXIS['x'] and is_list(P_, [K_[2], K_[0], K_[1]]), K_)
ok('skill F3: a base of 10, a height of 5 and an area of 25 inside the three corners', [base_, h_] == n_ and enclosed(K_) == 25 == base_ * h_ / 2, (base_, h_, enclosed(K_)))
typed('skill F3', it['accept'], enclosed(K_), ['25', '25.0'], ['50', '12.5', '100', '10']); done('skill F3', it['exp'], enclosed(K_))
says('skill F3', it['exp'], 'The lines cross at $%s$' % show(K_[2]), 'The corners on the $x$-axis are $%s$ and $%s$, so the base is $%s$ and the height is $%s$' % (show(K_[0]), show(K_[1]), base_, h_),
     r'The area is $\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (base_, h_, enclosed(K_))); says('skill F3', it['q'], 'and the $x$-axis form a triangle. Its area is')
it = item('F', 4); pin('skill F4', it['q']); n_, _ = pin('skill F4 exp', it['exp'], [4, 2]); curves('skill F4', it['q'] + ' ' + it['exp'], line(1, 4)); Ls_ = lines_in(it['q']); K_ = corners(Ls_[1], Ls_[3], Ls_[0], Ls_[2])
s1_, s2_, gap_ = dist(K_[2], K_[3]), dist(K_[0], K_[1]), away(K_[0], Ls_[2])
ok('skill F4: a line, the two axes and a vertical line; the corners are (2, 0), (2, 6), (0, 4) and (0, 0), and the two vertical sides are parallel',
   len(Ls_) == 4 and is_list(K_, [pt_(2, 0), pt_(2, 6), pt_(0, 4), pt_(0, 0)]) and K_[0][0] == K_[1][0] and K_[2][0] == K_[3][0], K_)
ok('skill F4: parallel sides of 4 and 6 that are 2 apart, and an area of 10 inside the four corners', [s1_, gap_] == n_ and s2_ == 6 and enclosed(K_) == 10 == (s1_ + s2_) / 2 * gap_, (s1_, s2_, gap_, enclosed(K_)))
found('skill F4', x=K_[0][0]); typed('skill F4', it['accept'], enclosed(K_), ['10', '10.0'], ['20', '12', '8', '5']); done('skill F4', it['exp'], s2_, enclosed(K_))
says('skill F4', it['exp'], 'The parallel sides are vertical', 'They are $%s$ and $%s + 4 = %s$ long, and they are $%s$ apart' % (s1_, gap_, s2_, gap_), r'The area is $\dfrac{%s + %s}{2} \cdot %s = %s$' % (s1_, s2_, gap_, enclosed(K_)))
says('skill F4', it['q'], 'enclose a trapezoid. Its area is')

# ───────────────────────── 6. ACT-style practice ─────────────────────────
def pair(a, b):
    """Two choice letters in the order of the alphabet."""
    return tuple(sorted([a, b]))


# practice 1: a distance
q = G[0]; _, P_ = pin('practice 1 stem', q['stem'], [], [(-4, 3), (2, -5)]); dx_, dy_, d_ = P_[1][0] - P_[0][0], P_[1][1] - P_[0][1], dist(*P_)
ok('practice 1: differences of 6 and -8 and a distance of 10', (dx_, dy_, d_) == (6, -8, 10), (dx_, dy_, d_))
w_ = dict(add=abs(dx_) + abs(dy_), subtract=sp.sqrt(dy_ ** 2 - dx_ ** 2), plus=sp.sqrt((P_[0][0] + P_[1][0]) ** 2 + (P_[0][1] + P_[1][1]) ** 2)); L_ = choices('practice 1', q['options'], q['correct'], d_, w_)
pin('practice 1 sol', q['sol'], [], P_); done('practice 1 sol', q['sol'], dx_, dy_, d_)
says('practice 1 sol', q['sol'], chain(minus(P_[1][0], P_[0][0]), dx_), chain(minus(P_[1][1], P_[0][1]), dy_), r'$\sqrt{%s^2 + (%s)^2} = \sqrt{%s} = %s$' % (dx_, dy_, d_ ** 2, d_))
pin('practice 1 trap', q['trap'], [abs(dx_), abs(dy_)]); done('practice 1 trap', q['trap'], w_['subtract'], w_['plus'])
says('practice 1 trap', q['trap'], 'Choice %s adds the legs' % L_['add'], r'Choice %s subtracts the squares, which gives $\sqrt{%s - %s} = \sqrt{%s}$' % (L_['subtract'], dy_ ** 2, dx_ ** 2, dy_ ** 2 - dx_ ** 2),
     r'Choice %s adds the coordinates in place of subtracting them, which gives $\sqrt{(%s)^2 + (%s)^2} = \sqrt{%s}$' % (L_['plus'], P_[0][0] + P_[1][0], P_[0][1] + P_[1][1], w_['plus'] ** 2))
says('practice 1', q['stem'], 'What is the distance between the points', 'in the coordinate plane?')

# practice 2: the center of a circle from a diameter
q = G[1]; _, P_ = pin('practice 2 stem', q['stem'], [], [(-3, 7), (9, -1)]); mm_ = mid(*P_)
w_ = dict(add=sp.Tuple(P_[0][0] + P_[1][0], P_[0][1] + P_[1][1]), subtract=sp.Tuple(P_[1][0] - P_[0][0], P_[1][1] - P_[0][1]), half=sp.Tuple((P_[1][0] - P_[0][0]) / 2, (P_[1][1] - P_[0][1]) / 2))
L_ = choices('practice 2', q['options'], q['correct'], mm_, w_, 'point'); ok('practice 2: the center is (3, 3), the same distance from both ends of the diameter', same(mm_, pt_(3, 3)) and dist(mm_, P_[0]) == dist(mm_, P_[1]))
pin('practice 2 sol', q['sol'], [], P_); done('practice 2 sol', q['sol'], mm_)
says('practice 2 sol', q['sol'], 'the center of a circle is the midpoint of a diameter', r'$\left(\dfrac{%s + %s}{2}, \dfrac{%s + (%s)}{2}\right) = %s$' % (P_[0][0], P_[1][0], P_[0][1], P_[1][1], show(mm_)))
pin('practice 2 trap', q['trap'], [2]); done('practice 2 trap', q['trap'])
says('practice 2 trap', q['trap'], 'Choice %s adds the coordinates and does not divide by $2$' % L_['add'], 'Choice %s subtracts them, and choice %s takes half of those differences' % (L_['subtract'], L_['half']))
says('practice 2', q['stem'], 'A diameter of a circle has endpoints', 'What are the coordinates of the center of the circle?')

# practice 3: the equation of a circle
q = G[2]; n_, P_ = pin('practice 3 stem', q['stem'], [3], [(-2, 5)]); c_, r_ = P_[0], n_[0]; goal_ = circle(c_, r_ ** 2); flip_ = (-c_[0], -c_[1])
w_ = dict(both=circle(flip_, r_), signs=circle(flip_, r_ ** 2), unsquared=circle(c_, r_)); L_ = choices('practice 3', q['options'], q['correct'], goal_, w_, 'equation')
e_ = curves('practice 3', q['stem'] + ' ' + q['sol'], (goal_, dict(h=c_[0], k=c_[1], r=r_)), goal_, goal_)
pin('practice 3 sol', q['sol'], [r_], [c_]); done('practice 3 sol', q['sol'])
says('practice 3 sol', q['sol'], '$(x - h)^2 + (y - k)^2 = r^2$', '$(x - (%s))^2 + (y - %s)^2 = %s^2$, which is $(x + 2)^2 + (y - 5)^2 = %s$' % (c_[0], c_[1], r_, r_ ** 2))
pin('practice 3 trap', q['trap']); done('practice 3 trap', q['trap'])
says('practice 3 trap', q['trap'], 'Choices %s and %s copy the signs of the center into the equation' % pair(L_['both'], L_['signs']), 'Choices %s and %s leave the radius unsquared' % pair(L_['both'], L_['unsquared']))
says('practice 3', q['stem'], 'Which of the following is an equation of the circle with its center at', 'and a radius of')

# practice 4: a translation, from one point and its image
q = G[3]; _, P_ = pin('practice 4 stem', q['stem'], [], [(-2, 3), (4, -1), (1, -5)]); A_, A2_, B_ = P_; dx_, dy_ = A2_[0] - A_[0], A2_[1] - A_[1]; im_ = shift(B_, dx_, dy_)
ok('practice 4: the move is 6 right and 4 down, and B goes to (7, -9)', (dx_, dy_) == (6, -4) and same(im_, pt_(7, -9)), (dx_, dy_, im_))
w_ = dict(back=shift(B_, -dx_, -dy_), up=shift(B_, dx_, -dy_), add=sp.Tuple(B_[0] + A2_[0], B_[1] + A2_[1])); L_ = choices('practice 4', q['options'], q['correct'], im_, w_, 'point')
pin('practice 4 sol', q['sol'], [-dy_], P_); done('practice 4 sol', q['sol'], dx_, dy_, im_)
says('practice 4 sol', q['sol'], chain(minus(A2_[0], A_[0]), dx_) + ' units right', chain(minus(A2_[1], A_[1]), dy_) + ', which is $%s$ units down' % -dy_, '$(%s + %s, %s - %s) = %s$' % (B_[0], dx_, B_[1], -dy_, show(im_)))
pin('practice 4 trap', q['trap'], [dx_, -dy_, -dy_, -dy_]); done('practice 4 trap', q['trap'])
ok('practice 4 trap: the move in words is the move from A to its image, and it sends B to the keyed point', same(moved(A_, q['trap'], 1), A2_) and same(moved(B_, q['trap']), im_))
says('practice 4 trap', q['trap'], 'Choice %s moves $B$ the opposite way' % L_['back'], 'Choice %s moves it $%s$ units up in place of $%s$ units down' % (L_['up'], -dy_, -dy_), "Choice %s adds the coordinates of $A'$ to the coordinates of $B$" % L_['add'])
says('practice 4', q['stem'], 'A translation maps the point', 'to the point', 'Where does the same translation map the point')

# practice 5: a parabola and its equation
q = G[4]; _, P_ = pin('practice 5 stem', q['stem'], [], [(-1, -4), (1, 0)]); v_, p_ = P_; a_ = usolve(A5 * (p_[0] - v_[0]) ** 2 + v_[1] - p_[1], 'a')
ok('practice 5: one value of a puts (1, 0) on the parabola with vertex (-1, -4), and it is the parabola of the figure', a_ == [1] and (B.P5['a'], B.P5['h'], B.P5['k']) == (a_[0], v_[0], v_[1]) and q.get('fig') == 'p5', a_)
a_ = a_[0]; goal_ = parab(a_, v_[0], v_[1])
w_ = dict(vertex_x=parab(a_, -v_[0], v_[1]), vertex_y=parab(a_, v_[0], -v_[1]), down=parab(-a_, v_[0], v_[1])); L_ = choices('practice 5', q['options'], q['correct'], goal_, w_, 'equation')
e_ = curves('practice 5', q['stem'] + ' ' + q['sol'], (goal_, dict(a=a_)), goal_)
ok('practice 5: the final equation has the vertex of the question, opens upward and passes through the point', same(read_parabola(e_[1])[0], v_) and read_parabola(e_[1])[1] and on(e_[1], p_) == 0)
pin('practice 5 sol', q['sol'], [], P_); done('practice 5 sol', q['sol'], a_)
says('practice 5 sol', q['sol'], 'a parabola that opens upward', '$y = a(x + 1)^2 - 4$', '$0 = a(%s + 1)^2 - 4$, so $%sa = %s$ and $a = %s$' % (p_[0], (p_[0] - v_[0]) ** 2, -v_[1], a_))
o_ = {k_: read_parabola(formulas(q['options']['ABCD'.index(L_[k_])])[0]) for k_ in w_ if L_[k_] != '?'}
pin('practice 5 trap', q['trap'], [], [o_['vertex_x'][0], o_['vertex_y'][0]]); done('practice 5 trap', q['trap'])
ok('practice 5 trap: the last of the other choices has the vertex of the question and opens downward', same(o_['down'][0], v_) and not o_['down'][1] and o_['vertex_x'][1] and o_['vertex_y'][1], o_)
says('practice 5 trap', q['trap'], 'Choice %s has its vertex at $%s$, and choice %s has its vertex at $%s$' % (L_['vertex_x'], show(o_['vertex_x'][0]), L_['vertex_y'], show(o_['vertex_y'][0])),
     'Choice %s has the right vertex, but it opens downward' % L_['down'], 'the number inside the parentheses has the opposite sign from the $x$-coordinate of the vertex')
says('practice 5', q['stem'], 'The parabola shown has its vertex at', 'and passes through', 'Which of the following is an equation of the parabola?')

# practice 6: two reflections in a row
q = G[5]; _, P_ = pin('practice 6 stem', q['stem'], [], [(3, -5)]); p_ = P_[0]; mv_ = moves(q['stem']); ok('practice 6: the question describes two reflections', len(mv_) == 2)
im1_ = sp.Tuple(*mv_[0](p_)); im2_ = moved(p_, q['stem'], 2)
ok('practice 6: (3, -5) goes to (-5, 3) and then to (5, 3); the solution lists the same two moves', same(im1_, pt_(-5, 3)) and same(im2_, pt_(5, 3)) and same(moved(p_, given(q), 2), im2_), (im1_, im2_))
w_ = dict(stop=im1_, second_only=mirror(p_, *Y_AXIS), swapped=mirror(mirror(p_, *Y_AXIS), *DIAGONAL)); L_ = choices('practice 6', q['options'], q['correct'], im2_, w_, 'point')
curves('practice 6', q['stem'] + ' ' + q['sol'], line(1, 0), line(1, 0))
pin('practice 6 sol', q['sol'], [], [p_, p_, im1_, im1_, im2_]); done('practice 6 sol', q['sol'])
says('practice 6 sol', q['sol'], 'the coordinates trade places, so $%s$ goes to $%s$' % (show(p_), show(im1_)), 'the sign of the $x$-coordinate changes, so $%s$ goes to $%s$' % (show(im1_), show(im2_)))
pin('practice 6 trap', q['trap']); done('practice 6 trap', q['trap'])
says('practice 6 trap', q['trap'], 'Choice %s stops after the first reflection' % L_['stop'], 'Choice %s reflects the original point across the $y$-axis only' % L_['second_only'], 'Choice %s does the two reflections in the opposite order' % L_['swapped'])
says('practice 6', q['stem'], 'is reflected across the line $y = x$. The image is then reflected across the $y$-axis', 'What are the coordinates of the final image?')

# practice 7: which point is on the circle
q = G[6]; pin('practice 7 stem', q['stem']); e_ = equations(q['stem']); c_, a_, b_ = read_conic(e_[0]); goal_ = circle(c_, a_ ** 2); curves('practice 7', q['stem'] + ' ' + q['sol'], goal_, goal_)
ok('practice 7: a circle of radius 10 around (1, -2), read from the equation', same(c_, pt_(1, -2)) and a_ == b_ == 10, (c_, a_, b_))
objs_ = mc('practice 7', q['options'], q['correct'], None); left_ = [((o[0] - c_[0]) ** 2, (o[1] - c_[1]) ** 2) for o in objs_]; sums_ = [u_ + v_ for u_, v_ in left_]
ok('practice 7: the choices are points in order, by x and then by y', all(isinstance(o, sp.Tuple) for o in objs_) and [tuple(o) for o in objs_] == sorted(tuple(o) for o in objs_))
ok('practice 7: only the keyed point makes the left side equal to 100', [v_ == a_ ** 2 for v_ in sums_] == [k_ == q['correct'] for k_ in range(4)] and all(on(e_[0], o) == v_ - a_ ** 2 for o, v_ in zip(objs_, sums_)), sums_)
ctr_ = [k_ for k_ in range(4) if same(objs_[k_], c_)]; in_ = [k_ for k_ in range(4) if 0 < sums_[k_] < a_ ** 2]; out_ = [k_ for k_ in range(4) if sums_[k_] > a_ ** 2]
ok('practice 7: one other choice is the center, one is inside the circle and one is outside it', len(ctr_) == len(in_) == len(out_) == 1, (ctr_, in_, out_))
ky_ = objs_[q['correct']]
pin('practice 7 sol', q['sol'], [a_ ** 2], [ky_]); done('practice 7 sol', q['sol'], a_ ** 2)
says('practice 7 sol', q['sol'], 'a point is on the circle when its coordinates make the left side equal to $%s$' % a_ ** 2,
     'Choice %s:</strong> $(%s - 1)^2 + (%s + 2)^2$ $= %s + %s = %s$, so $%s$ is on the circle' % ('ABCD'[q['correct']], ky_[0], ky_[1], left_[q['correct']][0], left_[q['correct']][1], a_ ** 2, show(ky_)))
pin('practice 7 trap', q['trap'], [a_ ** 2, 0]); done('practice 7 trap', q['trap'], sums_[in_[0]], sums_[out_[0]])
says('practice 7 trap', q['trap'], 'Choice %s is the center, which gives $0$' % 'ABCD'[ctr_[0]], 'Choice %s gives $%s + %s = %s$, so that point is inside the circle' % ('ABCD'[in_[0]], left_[in_[0]][0], left_[in_[0]][1], sums_[in_[0]]),
     'Choice %s gives $%s + %s = %s$, so that point is outside the circle' % ('ABCD'[out_[0]], left_[out_[0]][0], left_[out_[0]][1], sums_[out_[0]]))
says('practice 7', q['stem'], 'Which of the following points lies on the circle?')

# practice 8: the vertex of a parabola in standard form
q = G[7]; pin('practice 8 stem', q['stem']); e_ = equations(q['stem']); v_, up_ = read_parabola(e_[0]); p_ = coeffs(e_[0])
aq_, bq_, cq_ = (-p_.coeff_monomial(m_) / p_.coeff_monomial(Y_) for m_ in (X_ ** 2, X_, 1)); f_ = lambda x__: aq_ * x__ ** 2 + bq_ * x__ + cq_
ok('practice 8: the vertex (5, -4), read from the equation, and the coefficients 1, -10 and 21', same(v_, pt_(5, -4)) and (aq_, bq_, cq_) == (1, -10, 21) and f_(v_[0]) == v_[1], (v_, aq_, bq_, cq_))
w_ = dict(constant=sp.Tuple(v_[0], cq_), negative=sp.Tuple(-v_[0], f_(-v_[0])), whole=sp.Tuple(-bq_ / aq_, f_(-bq_ / aq_))); L_ = choices('practice 8', q['options'], q['correct'], v_, w_, 'point')
curves('practice 8', q['stem'] + ' ' + q['sol'], quad(aq_, bq_, cq_), quad(aq_, bq_, cq_)); found('practice 8', x=v_[0], y=v_[1])
pin('practice 8 sol', q['sol'], [], [v_]); done('practice 8 sol', q['sol'], v_[0], v_[1], v_)
says('practice 8 sol', q['sol'], r'$x = -\dfrac{%s}{2 \cdot %s} = %s$' % (bq_, aq_, v_[0]), r'$y = %s^2 - 10 \cdot %s + 21 = %s$' % (v_[0], v_[0], v_[1]), 'Write the vertex:</strong> $%s$' % show(v_))
pin('practice 8 trap', q['trap'], [cq_, -v_[0], -bq_ / aq_]); done('practice 8 trap', q['trap'])
says('practice 8 trap', q['trap'], 'Choice %s keeps the constant, $%s$, as the $y$-coordinate' % (L_['constant'], cq_), 'Choice %s uses $%s$ for $x$, and choice %s uses $%s$' % (L_['negative'], -v_[0], L_['whole'], -bq_ / aq_))
says('practice 8', q['stem'], 'What are the coordinates of the vertex of the parabola')

# practice 9: a radius by completing the square
q = G[8]; pin('practice 9 stem', q['stem']); e_ = equations(q['stem']); c_, a_, b_ = read_conic(e_[0]); goal_ = circle(c_, a_ ** 2); bx_, by_, sx_, sy_, k0_ = squares(e_[0])
ok('practice 9: a circle of radius 5 around (4, -3), read from the equation; the numbers to add are 16 and 9', same(c_, pt_(4, -3)) and a_ == b_ == 5 and (bx_, by_, sx_, sy_, k0_) == (-8, 6, 16, 9, 0), (c_, a_, sx_, sy_))
w_ = dict(square=a_ ** 2, inside=abs(c_[0]) + abs(c_[1]), diameter=2 * a_); L_ = choices('practice 9', q['options'], q['correct'], a_, w_)
curves('practice 9', q['stem'] + ' ' + q['sol'], goal_, goal_, goal_, goal_); ok('practice 9: the equation in the givens is the equation of the question', equations(given(q)) == e_)
pin('practice 9 sol', q['sol'], [sx_, sy_]); done('practice 9 sol', q['sol'], a_)
says('practice 9 sol', q['sol'], '$(x^2 - 8x) + (y^2 + 6y) = 0$', 'add $%s$ and $%s$ to both sides to get $(x - 4)^2 + (y + 3)^2 = %s$' % (sx_, sy_, k0_ + sx_ + sy_), r'the radius is $\sqrt{%s} = %s$' % (a_ ** 2, a_))
pin('practice 9 trap', q['trap'], [abs(c_[0]), abs(c_[1])]); done('practice 9 trap', q['trap'])
says('practice 9 trap', q['trap'], 'Choice %s gives $r^2$ as the radius' % L_['square'], 'Choice %s adds $%s$ and $%s$, the two numbers inside the parentheses' % (L_['inside'], abs(c_[0]), abs(c_[1])), 'Choice %s is the diameter' % L_['diameter'])
says('practice 9', q['stem'], 'What is the radius of the circle with the equation')

# practice 10: the major axis of an ellipse
q = G[9]; pin('practice 10 stem', q['stem']); e_ = equations(q['stem']); c_, a_, b_ = read_conic(e_[0]); goal_ = ellipse(c_, a_, b_)
ok('practice 10: an ellipse around the origin that reaches 4 across and 9 up, read from the equation', same(c_, pt_(0, 0)) and (a_, b_) == (4, 9), (c_, a_, b_))
w_ = dict(half=max(a_, b_), minor=2 * min(a_, b_), denominator=max(a_, b_) ** 2); L_ = choices('practice 10', q['options'], q['correct'], 2 * max(a_, b_), w_)
curves('practice 10', q['stem'] + ' ' + q['sol'], goal_, goal_); ok('practice 10: the equation in the givens is the equation of the question', equations(given(q)) == e_)
pin('practice 10 sol', q['sol'], [b_]); done('practice 10 sol', q['sol'], a_, b_, 2 * b_)
says('practice 10 sol', q['sol'], r'$\sqrt{%s} = %s$ units left and right, and $\sqrt{%s} = %s$ units up and down' % (a_ ** 2, a_, b_ ** 2, b_), r'the longer reach is $%s$, so the major axis has a length of $2 \cdot %s = %s$' % (b_, b_, 2 * b_))
pin('practice 10 trap', q['trap']); done('practice 10 trap', q['trap'], 2 * a_)
says('practice 10 trap', q['trap'], 'Choice %s is half of it, the distance from the center to the top' % L_['half'], r'Choice %s is the length of the minor axis, $2 \cdot %s = %s$' % (L_['minor'], a_, 2 * a_),
     'Choice %s is the denominator, which is the square of the reach' % L_['denominator'])
says('practice 10', q['stem'], 'An ellipse in the coordinate plane has the equation', 'What is the length of its major axis?')

# practice 11: the area of a triangle between two lines and the x-axis
q = G[10]; pin('practice 11 stem', q['stem']); e_ = equations(q['stem']); Ls_ = lines_in(q['stem']); K_ = triangle(Ls_[2], Ls_[0], Ls_[1]); base_, h_, area_ = dist(K_[0], K_[1]), away(K_[2], Ls_[2]), enclosed(K_)
ok('practice 11: two lines and the x-axis; the corners where they meet are (0, 0), (8, 0) and (2, 6)', len(Ls_) == 3 and Ls_[2] is AXIS['x'] and is_list(K_, [pt_(0, 0), pt_(8, 0), pt_(2, 6)]), K_)
ok('practice 11: a base of 8, a height of 6 and an area of 24; half of the base times the height is the area inside the three corners', (base_, h_, area_) == (8, 6, 24) and area_ == base_ * h_ / 2, (base_, h_, area_))
yi_ = at(e_[1], x=0)[0]; w_ = dict(no_half=base_ * h_, intercept=base_ * yi_ / 2, across=base_ * K_[2][0] / 2); L_ = choices('practice 11', q['options'], q['correct'], area_, w_)
curves('practice 11', q['stem'] + ' ' + q['sol'], line(3, 0), line(-1, 8), line(3, 0), line(-1, 8))
ok('practice 11: the lines in the givens are the lines of the question', equations(given(q)) == e_ and len(lines_in(given(q))) == 3 and lines_in(given(q))[2] is AXIS['x'], given(q))
pin('practice 11 sol', q['sol'], [base_, h_], [K_[0], K_[1]]); found('practice 11', x=K_[2][0], y=K_[2][1]); done('practice 11 sol', q['sol'], area_)
says('practice 11 sol', q['sol'], 'the first line passes through $%s$, and the second line crosses the $x$-axis at $%s$' % (show(K_[0]), show(K_[1])),
     '$3x = -x + 8$ gives $4x = 8$, so $x = %s$ and $y = 3 \\cdot %s = %s$' % (K_[2][0], K_[2][0], K_[2][1]), r'the base is $%s$ and the height is $%s$, so the area is $\dfrac{1}{2} \cdot %s \cdot %s = %s$' % (base_, h_, base_, h_, area_))
pin('practice 11 trap', q['trap'], [yi_, K_[2][0]]); done('practice 11 trap', q['trap'], extra=[sp.Rational(1, 2)])            # the half of the area formula, named as what choice D leaves out
ok('practice 11 trap: the second line crosses the y-axis at 8, and the lines cross where x is 2; neither is the height', (yi_, K_[2][0]) == (8, 2) and h_ not in (yi_, K_[2][0]))
says('practice 11 trap', q['trap'], 'the height is the $y$-coordinate of the corner where the lines cross', r'Choice %s leaves out the $\dfrac{1}{2}$' % L_['no_half'],
     'Choice %s uses $%s$, the $y$-intercept of the second line, as the height' % (L_['intercept'], yi_), 'Choice %s uses $%s$, the $x$-coordinate of the crossing point, as the height' % (L_['across'], K_[2][0]))
says('practice 11', q['stem'], 'and the $x$-axis enclose a triangle', 'What is the area of the triangle?')

# ───────────────────────── 7. Challenge ─────────────────────────
def slope_of(tex):
    """The slope of a line, from its equation alone."""
    return sp.diff(usolve(eq_poly(tex), 'y')[0], X_)


# challenge 1: a perpendicular bisector
q = C[0]; _, P_ = pin('challenge 1 stem', q['stem'], [], [(0, -3), (4, 5)]); A_, B_ = P_; mm_ = mid(A_, B_); m_ = sp.Rational(B_[1] - A_[1], B_[0] - A_[0]); perp_ = -1 / m_; goal_ = bisector(A_, B_)
ok('challenge 1: the midpoint (2, 1), a slope of 2 and a perpendicular slope of -1/2; the line through the midpoint with that slope is the set of points the same distance from A and B',
   same(mm_, pt_(2, 1)) and (m_, perp_) == (2, sp.Rational(-1, 2)) and same_curve(goal_.poly, line(perp_, mm_[1] - perp_ * mm_[0]).poly), (mm_, m_, perp_))
w_ = dict(through=line_through(A_, B_), negative=line(-m_, mm_[1] + m_ * mm_[0]), reciprocal=line(1 / m_, mm_[1] - mm_[0] / m_)); L_ = choices('challenge 1', q['options'], q['correct'], goal_, w_, 'equation')
e_ = curves('challenge 1', q['stem'] + ' ' + q['sol'], goal_, goal_)
pin('challenge 1 sol', q['sol'], [m_], P_); done('challenge 1 sol', q['sol'], mm_, m_, perp_)
says('challenge 1 sol', q['sol'], r'$\left(\dfrac{%s + %s}{2}, \dfrac{%s + %s}{2}\right) = %s$' % (A_[0], B_[0], A_[1], B_[1], show(mm_)), r'$\dfrac{%s}{%s - %s} = %s$' % (minus(B_[1], A_[1]), B_[0], A_[0], m_),
     r'It is the negative reciprocal of $%s$, which is $-\dfrac{1}{2}$' % m_, r'$y - %s = -\dfrac{1}{2}(x - %s)$, which simplifies to $y = -\dfrac{1}{2}x + 2$' % (mm_[1], mm_[0]))
two_ = pair(L_['negative'], L_['reciprocal']); sl_ = [slope_of(formulas(q['options']['ABCD'.index(k_)])[0]) for k_ in two_ if k_ != '?']
pin('challenge 1 trap', q['trap'], [sl_[0], m_]); done('challenge 1 trap', q['trap'], sl_[1])
ok('challenge 1 trap: the two other lines through the midpoint have slopes of -2 and 1/2', sl_ == [-m_, 1 / m_] and all(on(formulas(q['options']['ABCD'.index(k_)])[0], mm_) == 0 for k_ in two_), sl_)
says('challenge 1 trap', q['trap'], 'Choice %s is the line through $A$ and $B$' % L_['through'], r'Choices %s and %s pass through the midpoint, but their slopes are $-2$ and $\dfrac{1}{2}$' % two_, 'neither is the negative reciprocal of $%s$' % m_)
says('challenge 1', q['stem'], r'Which of the following is an equation of the perpendicular bisector of $\overline{AB}$?')

# challenge 2: a circle that touches the x-axis
q = C[1]; _, P_ = pin('challenge 2 stem', q['stem'], [], [(5, -3)]); c_ = P_[0]; touch_ = sp.Tuple(c_[0], 0); r_ = dist(c_, touch_); goal_ = circle(c_, r_ ** 2)
ok('challenge 2: the circle of the figure; with a radius of 3 it meets the x-axis at one point, (5, 0)', tuple(c_) == B.C2['c'] and q.get('fig') == 'c2' and r_ == 3 and usolve(goal_.poly.subs(Y_, 0), 'x') == [touch_[0]], r_)
w_ = dict(other_axis=circle(c_, dist(c_, (0, c_[1])) ** 2), unsquared=circle(c_, r_), signs=circle((-c_[0], -c_[1]), r_ ** 2)); L_ = choices('challenge 2', q['options'], q['correct'], goal_, w_, 'equation')
curves('challenge 2', q['stem'] + ' ' + q['sol'], goal_, goal_)
pin('challenge 2 sol', q['sol'], [r_, r_], [c_, touch_]); done('challenge 2 sol', q['sol'])
says('challenge 2 sol', q['sol'], 'a circle that touches the $x$-axis at one point', 'The circle touches the $x$-axis straight %s its center, at $%s$' % ('above' if c_[1] < 0 else 'below', show(touch_)),
     'That point is $%s$ units from the center, so the radius is $%s$' % (r_, r_), '$(x - 5)^2 + (y + 3)^2 = %s^2$, which is $(x - 5)^2 + (y + 3)^2 = %s$' % (r_, r_ ** 2))
pin('challenge 2 trap', q['trap'], [dist(c_, (0, c_[1]))]); done('challenge 2 trap', q['trap'])
says('challenge 2 trap', q['trap'], 'Choice %s uses $%s$, the distance from the center to the $y$-axis' % (L_['other_axis'], dist(c_, (0, c_[1]))), 'Choice %s leaves the radius unsquared, and choice %s copies the signs of the center' % (L_['unsquared'], L_['signs']))
says('challenge 2', q['stem'], 'The circle shown has its center at', 'and is tangent to the $x$-axis', 'Which of the following is an equation of the circle?')

# challenge 3: the circle through the corners of a rectangle
q = C[2]; _, P_ = pin('challenge 3 stem', q['stem'], [], [(1, 2), (7, 2), (7, 10)]); A_, B_, C_ = P_; D_ = sp.Tuple(A_[0] + C_[0] - B_[0], A_[1] + C_[1] - B_[1])
u_, v_ = sp.symbols('u_ v_', real=True); ctr_ = sp.solve([dist((u_, v_), A_) ** 2 - dist((u_, v_), B_) ** 2, dist((u_, v_), B_) ** 2 - dist((u_, v_), C_) ** 2], [u_, v_]); ctr_ = sp.Tuple(ctr_[u_], ctr_[v_])
r_ = dist(ctr_, A_); diag_ = dist(A_, C_); goal_ = circle(ctr_, r_ ** 2)
ok('challenge 3: the three corners of the figure, with a right angle at the middle one', [tuple(p_) for p_ in P_] == [B.C3['a'], B.C3['b'], B.C3['c']] and q.get('fig') == 'c3' and (A_[0] - B_[0]) * (C_[0] - B_[0]) + (A_[1] - B_[1]) * (C_[1] - B_[1]) == 0)
ok('challenge 3: the point that is the same distance from the three corners is (4, 6), 5 from each; it is the midpoint of the diagonal of length 10, and the fourth corner is on the circle too',
   same(ctr_, pt_(4, 6)) and r_ == 5 and diag_ == 10 and same(mid(A_, C_), ctr_) and dist(ctr_, D_) == r_ and dist(ctr_, B_) == r_, (ctr_, r_, diag_, D_))
hx_, hy_ = (C_[0] - A_[0]) / 2, (C_[1] - A_[1]) / 2
w_ = dict(whole=circle(ctr_, diag_ ** 2), raw=circle(ctr_, diag_), half_differences=circle((hx_, hy_), r_ ** 2)); L_ = choices('challenge 3', q['options'], q['correct'], goal_, w_, 'equation')
curves('challenge 3', q['stem'] + ' ' + q['sol'], goal_)
pin('challenge 3 sol', q['sol'], [r_], [A_, B_, C_, A_, C_]); done('challenge 3 sol', q['sol'], ctr_, diag_, r_)
says('challenge 3 sol', q['sol'], r'$\left(\dfrac{%s + %s}{2}, \dfrac{%s + %s}{2}\right) = %s$' % (A_[0], C_[0], A_[1], C_[1], show(ctr_)), r'$\sqrt{%s^2 + %s^2} = %s$ long, so the radius is $%s$' % (C_[0] - A_[0], C_[1] - A_[1], diag_, r_),
     'The diagonal from $%s$ to $%s$' % (show(A_), show(C_)), 'each diagonal is a diameter')
pin('challenge 3 trap', q['trap'], [diag_, diag_, hx_, hy_]); done('challenge 3 trap', q['trap'])
says('challenge 3 trap', q['trap'], 'Choice %s uses the whole diagonal, $%s$, as the radius' % (L_['whole'], diag_), 'Choice %s writes $%s$ on the right side without halving it or squaring it' % (L_['raw'], diag_),
     'Choice %s takes half of the differences, $%s$ and $%s$, as the center' % (L_['half_differences'], hx_, hy_))
says('challenge 3', q['stem'], 'Three vertices of a rectangle are', 'A circle passes through all four vertices of the rectangle', 'Which of the following is an equation of the circle?')

# challenge 4: a parabola from its vertex and one point
q = C[3]; _, P_ = pin('challenge 4 stem', q['stem'], [], [(3, -8), (5, 0)]); v_, p_ = P_; a_ = usolve(A5 * (p_[0] - v_[0]) ** 2 + v_[1] - p_[1], 'a')
ok('challenge 4: one value of a, 2, puts (5, 0) on the parabola with vertex (3, -8)', a_ == [2], a_)
a_ = a_[0]; goal_ = parab(a_, v_[0], v_[1]); yi_ = usolve(goal_.poly.subs(X_, 0), 'y'); ok('challenge 4: the parabola crosses the y-axis at 10', yi_ == [10], yi_); yi_ = yi_[0]
w_ = dict(a_is_1=(0 - v_[0]) ** 2 + v_[1], no_constant=a_ * (0 - v_[0]) ** 2, vertex=v_[1]); L_ = choices('challenge 4', q['options'], q['correct'], yi_, w_)
curves('challenge 4', q['stem'] + ' ' + q['sol'], (goal_, dict(a=a_))); found('challenge 4', y=yi_)
pin('challenge 4 sol', q['sol'], [0], P_); done('challenge 4 sol', q['sol'], a_, yi_)
says('challenge 4 sol', q['sol'], '$y = a(x - 3)^2 - 8$', '$0 = a(%s - 3)^2 - 8$, so $%sa = %s$ and $a = %s$' % (p_[0], (p_[0] - v_[0]) ** 2, -v_[1], a_),
     '$y = %s(0 - 3)^2 - 8 = %s - 8 = %s$' % (a_, w_['no_constant'], yi_), 'set $x$ to $0$')
pin('challenge 4 trap', q['trap'], [1, v_[1]]); done('challenge 4 trap', q['trap'], w_['a_is_1'])
says('challenge 4 trap', q['trap'], 'Choice %s assumes that $a$ is $1$, which gives $%s - 8 = %s$' % (L_['a_is_1'], (0 - v_[0]) ** 2, w_['a_is_1']), 'Choice %s leaves out the $%s$' % (L_['no_constant'], v_[1]),
     'Choice %s is the $y$-coordinate of the vertex' % L_['vertex'])
says('challenge 4', q['stem'], 'has its vertex at', 'and passes through the point', 'What is the $y$-coordinate of the $y$-intercept of the parabola?')

# challenge 5: a constant that sets the radius
q = C[4]; n_, _ = pin('challenge 5 stem', q['stem'], [5]); r_ = n_[0]; e_ = equations(q['stem']); K_ = LETTERS['k']; p_ = eq_poly(e_[0])
cx_ = usolve(sp.diff(p_, X_), 'x')[0]; cy_ = usolve(sp.diff(p_, Y_), 'y')[0]; rr_ = sp.expand(-p_.subs({X_: cx_, Y_: cy_})); kv_ = usolve(rr_ - r_ ** 2, 'k')
ok('challenge 5: the center is (3, -1), the radius squared is 10 - k, and one value of k gives a radius of 5', (cx_, cy_) == (3, -1) and sp.expand(rr_ - (10 - K_)) == 0 and kv_ == [-15], (cx_, cy_, rr_, kv_))
kv_ = kv_[0]; goal_ = circle((cx_, cy_), r_ ** 2)
w_ = dict(no_squares=usolve(-K_ - r_ ** 2, 'k')[0], unsquared=usolve(rr_ - r_, 'k')[0], sign=-kv_); L_ = choices('challenge 5', q['options'], q['correct'], kv_, w_)
curves('challenge 5', q['stem'] + ' ' + q['sol'], (goal_, dict(k=kv_)), (goal_, dict(k=kv_)), (goal_, dict(k=kv_))); ok('challenge 5: the equation in the givens is the equation of the question', equations(given(q)) == e_)
pin('challenge 5 sol', q['sol'], [r_, cx_ ** 2, cy_ ** 2]); done('challenge 5 sol', q['sol'], kv_, r_ ** 2)
says('challenge 5 sol', q['sol'], 'Add $%s$ and $%s$ to both sides and move $k$ to the right: $(x - 3)^2 + (y + 1)^2 = %s - k$' % (cx_ ** 2, cy_ ** 2, cx_ ** 2 + cy_ ** 2), 'so $%s - k = %s$' % (cx_ ** 2 + cy_ ** 2, r_ ** 2), '$k = %s$' % kv_)
pin('challenge 5 trap', q['trap'], [cx_ ** 2, cy_ ** 2, cx_ ** 2, cy_ ** 2, r_, r_ ** 2]); done('challenge 5 trap', q['trap'])
says('challenge 5 trap', q['trap'], 'Choice %s leaves out the $%s$ and the $%s$' % (L_['no_squares'], cx_ ** 2, cy_ ** 2), 'Choice %s sets $10 - k$ equal to $%s$ in place of $%s$' % (L_['unsquared'], r_, r_ ** 2), 'Choice %s has the sign of $k$ reversed' % L_['sign'])
says('challenge 5', q['stem'], 'is the equation of a circle with a radius of', 'What is the value of $k$?')

# challenge 6: a rotation and then a reflection
q = C[5]; _, P_ = pin('challenge 6 stem', q['stem'], [], [(2, 5)], [90]); p_ = P_[0]; mv_ = moves(q['stem']); ok('challenge 6: the question describes a rotation and then a reflection', len(mv_) == 2)
im1_ = sp.Tuple(*mv_[0](p_)); im2_ = moved(p_, q['stem'], 2)
ok('challenge 6: (2, 5) goes to (5, -2) and then to (-5, -2); the solution lists the same two moves', same(im1_, pt_(5, -2)) and same(im2_, pt_(-5, -2)) and same(moved(p_, given(q), 2), im2_) and same(im1_, turn(p_, -90)), (im1_, im2_))
w_ = dict(stop=im1_, other_way=turn(p_, 90), other_way_then_reflect=mirror(turn(p_, 90), *Y_AXIS)); L_ = choices('challenge 6', q['options'], q['correct'], im2_, w_, 'point')
pin('challenge 6 sol', q['sol'], [], [p_, p_, im1_, im1_, im2_], [90, 90]); done('challenge 6 sol', q['sol']); axis_facts('challenge 6 sol', q['sol'], 1)
ok('challenge 6 sol: the rule for (x, y) is the quarter turn clockwise', is_list(goes(q['sol']), [turn((X_, Y_), -90)]), goes(q['sol']))
says('challenge 6 sol', q['sol'], r'A turn of $90^\circ$ clockwise sends $(x, y)$ to $(y, -x)$, so $%s$ goes to $%s$' % (show(p_), show(im1_)), 'so $%s$ goes to $%s$' % (show(im1_), show(im2_)))
pin('challenge 6 trap', q['trap']); done('challenge 6 trap', q['trap'])
says('challenge 6 trap', q['trap'], 'a clockwise quarter turn moves a point in the %s quadrant to the %s quadrant' % (quadrant(p_), quadrant(im1_)), 'Choice %s stops after the rotation' % L_['stop'],
     'Choice %s is a counterclockwise turn with no reflection, and choice %s is a counterclockwise turn followed by the reflection' % (L_['other_way'], L_['other_way_then_reflect']))
says('challenge 6', q['stem'], r'is rotated $90^\circ$ clockwise about the origin. The image is then reflected across the $y$-axis', 'What are the coordinates of the final image?')

# ───────────────────────── 8. Exit ticket ─────────────────────────
q = E[0]; _, P_ = pin('exit 1', q['q'], [], [(-3, 2), (9, 7)]); dx_, dy_, d_ = P_[1][0] - P_[0][0], P_[1][1] - P_[0][1], dist(*P_)
w_ = dict(add=dx_ + dy_, subtract=dx_ - dy_, square=d_ ** 2); choices('exit 1', q['opts'], q['correct'], d_, w_)
pin('exit 1 exp', q['exp'], [dx_, dy_, w_['add'], w_['subtract'], w_['square']]); done('exit 1', q['exp'], d_)
says('exit 1', q['exp'], 'The differences are $%s$ and $%s$, and ' % (dx_, dy_) + root_chain(dx_, dy_, d_ ** 2, d_), 'The value $%s$ adds the two differences, $%s$ subtracts them, and $%s$ is the distance squared' % (w_['add'], w_['subtract'], w_['square']))
says('exit 1', q['q'], 'What is the distance between the points')
q = E[1]; t_ = q['q'] + ' ' + q['exp']; e_ = equations(q['q']); c_, a_, b_ = read_conic(e_[0]); curves('exit 2', t_, circle(c_, a_ ** 2)); flip_ = sp.Tuple(-c_[0], -c_[1])
ok('exit 2: a circle of radius 8 around (-1, 6), read from the equation', same(c_, pt_(-1, 6)) and a_ == b_ == 8, (c_, a_, b_))
got_ = [(points_in(o), nums(o)) for o in q['opts']]
ok('exit 2: each choice gives a center and a radius', all(re.fullmatch(r'center \$\(-?\d+, -?\d+\)\$, radius \$\d+\$', o) for o in q['opts']) and all(len(p_) == 1 and len(n_) == 1 for p_, n_ in got_), q['opts'])
want_ = [(c_, a_), (c_, a_ ** 2), (flip_, a_), (flip_, a_ ** 2)]
ok('exit 2: the choices are the center with the radius, the center with the right side, and the same two with the signs copied; only the keyed one is the circle',
   all(same(g_[0][0], w__[0]) and g_[1][0] == w__[1] for g_, w__ in zip(got_, want_)) and q['correct'] == 0 and len(set(q['opts'])) == 4, got_)
pin('exit 2', q['q']); pin('exit 2 exp', q['exp'], [a_ ** 2], [c_]); done('exit 2', q['exp'], a_)
says('exit 2', q['exp'], 'so the center is $%s$' % show(c_), r'The right side is $r^2$, so the radius is $\sqrt{%s} = %s$' % (a_ ** 2, a_), 'The other choices copy the signs from the equation, or use $%s$ as the radius' % a_ ** 2)
says('exit 2', q['q'], 'What are the center and the radius of the circle')
q = E[2]; _, P_ = pin('exit 3', q['q'], [], [(-4, 7)]); p_ = P_[0]; im_ = moved(p_, q['q'], 1)
ok('exit 3: the mirror image of (-4, 7) across the y-axis is (4, 7)', same(im_, pt_(4, 7)), im_)
w_ = dict(other_axis=mirror(p_, *X_AXIS), both=turn(p_, 180), trade=mirror(p_, *DIAGONAL)); choices('exit 3', q['opts'], q['correct'], im_, w_, 'point')
pin('exit 3 exp', q['exp'], [], [im_, w_['other_axis'], w_['both'], w_['trade']]); done('exit 3', q['exp']); axis_facts('exit 3', q['exp'], 1)
says('exit 3', q['exp'], 'so the image is $%s$' % show(im_), 'The point $%s$ is the reflection across the $x$-axis, $%s$ changes both signs, and $%s$ trades the coordinates' % (show(w_['other_axis']), show(w_['both']), show(w_['trade'])))
says('exit 3', q['q'], 'What are the coordinates of its image?')

# ───────────────────────── 8b. the givens of each solution, and every piece of text has its numbers pinned ─────────────────────────
for lb_, stem_, sol_ in [('step %d' % k, s['prob'], s['sol']) for k, s in enumerate(S, 1)] + [('practice %d' % k, q['stem'], q['sol']) for k, q in enumerate(G, 1)] + [('challenge %d' % k, q['stem'], q['sol']) for k, q in enumerate(C, 1)]:
    g_ = sol_[:sol_.index('<br>')]
    ok('%s: the solution starts with what is given' % lb_, g_.startswith('<strong>Given:</strong>'), g_[:40])
    ok('%s: every point in the givens is a point of the question' % lb_, all(any(same(p_, o) for o in points_in(stem_)) for p_ in points_in(g_)), points_in(g_))
    ok('%s: every number in the givens is a number of the question' % lb_, all(v in nums(stem_) for v in nums(g_)) and all(v in degs(stem_) for v in degs(g_)), (nums(g_), degs(g_)))
    ok('%s: every equation in the givens is an equation of the question' % lb_, all(f_ in formulas(plain(stem_)) for f_ in formulas(plain(g_)) if '=' in f_), [f_ for f_ in formulas(plain(g_)) if '=' in f_])
    ok('%s: the givens name at least one point, number or equation' % lb_, len(points_in(g_)) + len(nums(g_)) + len([f_ for f_ in formulas(plain(g_)) if '=' in f_]) >= 1, g_)
pinned_ = ['step %d %s' % (k, key) for k in range(1, 10) for key in ('prob', 'sol', 'trap', 'rule', 'say', 'quick check')] + ['skill %s%d' % (sec_, k) for sec_ in 'ABCDEF' for k in range(1, 5)] \
    + ['skill %s%d exp' % (sec_, k) for sec_ in 'ABCDEF' for k in range(1, 5)] + ['%s %d %s' % (nm_, k, key) for nm_, n_ in (('practice', 11), ('challenge', 6)) for k in range(1, n_ + 1) for key in ('stem', 'sol', 'trap')] \
    + ['exit %d' % k for k in (1, 2, 3)] + ['exit %d exp' % k for k in (1, 2, 3)]
ok('every piece of every question has its plain numbers, points and angle measures pinned', [k_ for k_ in pinned_ if k_ not in PINS] == [], [k_ for k_ in pinned_ if k_ not in PINS])
whole_ = ('step 3 quick check', 'step 5 quick check', 'step 7 quick check')                # pinned as one piece: question and explanation together
ok('every quick check has its explanation pinned', all(('step %d quick check exp' % k in PINS) != ('step %d quick check' % k in whole_) for k in range(1, 10)))
# ───────────────────────── key words: the wording that carries the mathematics ─────────────────────────
# The checks above recompute numbers, points and curves. A sentence such as "the major axis is the longer one" has nothing
# to recompute, so it is read instead: for every piece of the sheet, the words that carry the mathematics (directions,
# names of points and curves, operations, "not", "same", "both" and the like) and the formulas with a letter and no
# equals sign are listed in order, and the list must be the one in the table below. The table was read line by line
# against the mathematics when it was written; it is a record of that reading, not a computation.
TAGS = {n: re.findall(r'<span class="exlab">Example (\w)</span>', rule_text(n)) for n in range(1, N_RULES + 1)}
PIECES = {'rules intro': RU[:RU.index('Rule 1</span>')]}
for n_ in range(1, N_RULES + 1):
    PIECES['rule %d' % n_] = top_of(n_)
    for tag_ in TAGS[n_]:
        PIECES['rule %d ex %s' % (n_, tag_)] = ex_only(n_, tag_)
    PIECES['rule %d note' % n_] = note_of(n_)
k_ = 1
while 'Common mistake %d</span>' % k_ in RU:
    PIECES['mistake %d' % k_] = mistake_text(k_); k_ += 1
for k_, s_ in enumerate(S, 1):
    for key_ in ('name', 'rule', 'say', 'prob', 'sol', 'trap'):
        PIECES['step %d %s' % (k_, key_)] = s_[key_]
    PIECES['step %d quick check q' % k_] = s_['micro']['q']; PIECES['step %d quick check exp' % k_] = s_['micro']['exp']
for si_, sec_ in enumerate(FL):
    PIECES['skill %s' % SEC[si_]] = sec_['sec']
    for ii_, it_ in enumerate(sec_['items'], 1):
        lb_ = 'skill %s%d' % (SEC[si_], ii_)
        PIECES[lb_ + ' q'] = it_['q'] + ''.join(' | ' + o for o in it_.get('opts', [])); PIECES[lb_ + ' exp'] = it_['exp']
for nm_, qs_ in (('practice', G), ('challenge', C)):
    for k_, q_ in enumerate(qs_, 1):
        lb_ = '%s %d' % (nm_, k_)
        PIECES[lb_ + ' stem'] = q_['stem'] + ''.join(' | ' + o for o in q_['options']); PIECES[lb_ + ' sol'] = q_['sol']; PIECES[lb_ + ' trap'] = q_['trap']
for k_, q_ in enumerate(E, 1):
    PIECES['exit %d q' % k_] = q_['q'] + ''.join(' | ' + o for o in q_['opts']); PIECES['exit %d exp' % k_] = q_['exp']
for name_, f_ in FG.items():
    PIECES['figure %s' % name_] = f_['alt'] + ' | ' + (f_.get('note') or '')
for key_ in ('main_idea', 'note3', 'ask', 'calc', 'second_ideas', 'shape', 'next_time'):
    PIECES['page %s' % key_] = B.PAGE[key_]

KEYWORD = (r'counterclockwise|clockwise|[xy]-ax[ie]s|[xy]-coordinates?|[xy]-intercepts?|straight-line|square roots?|less than|greater than|more than|at least|at most|'
           r'left|right|up|down|above|below|upward|downward|horizontal(?:ly)?|vertical(?:ly)?|major|minor|inside|outside|positive|negative|greatest|least|highest|lowest|'
           r'longer|shorter|longest|shortest|larger|smaller|opposite|half|halves|halfway|twice|double|first|second|third|fourth|last|'
           r'midpoints?|endpoints?|centers?|centered|radius|radii|diameters?|hypotenuse|legs?|vertex|vertices|origin|corners?|'
           r'averages?|differences?|sums?|products?|adds?|added|adding|subtracts?|subtracted|subtracting|plus|minus|squared?|squares|squaring|multipl(?:y|ies|ied)|divid(?:e|es|ed)|'
           r'same|different|equal|equals|not|no|never|always|both|only|each|every|all|one|two|three|four|other|another|whole|'
           r'circles?|parabolas?|ellipses?|hyperbolas?|lines?|segments?|rectangles?|triangles?|points?|'
           r'keeps?|changes?|changed|trade|stays?|moves?|matters?|'
           r'tangent|perpendicular|parallel|bisector|reciprocal|slope|symmetric|symmetry|axis|axes|coordinates?|'
           r'trapezoids?|bases?|enclose[sd]?|shaded|intercepts?|slanted|halving|'
           r'reflect(?:ed|ion|ions|s|ing)?|translat(?:ed|ion|ions|es|ing)|rotat(?:ed|ion|ions|es|ing)|turns?|image|'
           r'before|after|then|signs?|coefficients?|distances?|lengths?|width|height|area|perimeter|units?|miles?|'
           r'through|on|touches|crosses|reaches|opens|lies|apart|between|across|about|from|to')


def keywords(text):
    """The key words of a piece of text and its formulas with a letter and no equals sign, in order."""
    t_ = re.sub(r'\$([xy])\$-', r'\1-', plain(text))
    t_ = re.sub(r'<[^>]+>', ' ', t_).replace('&nbsp;', ' ')
    out = []
    for m_ in re.finditer(r'%s|(?<![\w-])(?i:%s)(?![\w-])' % (B.FORMULA, KEYWORD), t_):
        if m_.group(1) is None:
            out.append(m_.group(0).lower())
        elif '=' not in m_.group(1) and re.search(r'[A-Za-z]', re.sub(r'\\[A-Za-z]+', '', m_.group(1))):
            out.append('[' + m_.group(1).replace(' ', '') + ']')
    return ' '.join(out)


if '--keywords' in sys.argv:
    print('READ = {')
    for lb_, tx_ in PIECES.items():
        print('    %r: %r,' % (lb_, keywords(tx_)))
    print('}')

READ = {
    'rules intro': 'circles parabolas ellipses coordinate to triangles circles other coordinate distance between two points midpoint segment circle translations reflections points parabolas four square circle ellipses rotations points area lines enclose on each square one unit then to up to after',
    'rule 1': 'between two points segment between two points hypotenuse right triangle one leg change [x] other leg change [y] distance from legs horizontal leg difference x-coordinates vertical leg difference y-coordinates on one line two points x-coordinate y-coordinate distance difference other coordinates from origin distance from to [(x,y)] [\\sqrt{x^2+y^2}] subtract each difference squared sign not matter',
    'rule 1 ex A': 'above [A(1,1)] [B(4,5)] legs right triangle',
    'rule 1 ex B': 'points apart horizontally apart vertically distance between',
    'rule 1 ex C': 'points same x-coordinate distance between',
    'rule 1 ex D': 'distance from origin to',
    'rule 1 ex E': 'distance between to about',
    'rule 1 ex F': 'distance between [(7,k)] [k] greater than then',
    'rule 1 note': 'right triangle legs lines distance hypotenuse',
    'rule 2': 'segment midpoint segment halfway between endpoints x-coordinate average two x-coordinates y-coordinate average two y-coordinates endpoint from one endpoint to midpoint same from midpoint to other endpoint diameter center circle midpoint each diameters line point halfway between [a] [b] on line [\\dfrac{a+b}{2}]',
    'rule 2 ex A': 'above [A(-2,1)] [B(6,5)] midpoint [\\overline{AB}]',
    'rule 2 ex B': 'midpoint coordinate midpoint not to whole',
    'rule 2 ex C': 'point [M(4,1)] midpoint [\\overline{AB}] [A] from [A] to [M] x-coordinate up y-coordinate down same from [M] [B]',
    'rule 2 ex D': 'diameter circle endpoints center circle midpoint',
    'rule 2 ex E': 'line point halfway between',
    'rule 2 ex F': 'segment from to length midpoint from each endpoint half length',
    'rule 2 note': 'midpoint adds coordinates halves sums distance subtracts coordinates squares differences adds keep two apart',
    'rule 3': 'circle circle points one distance radius from center distance distance circle center [(h,k)] radius [r] center origin signs subtracts each coordinate center [(x+3)^2] x-coordinate center right on right [r^2] square root to radius points point on circle coordinates inside circle left less than [r^2]',
    'rule 3 ex A': 'circle above center radius',
    'rule 3 ex B': 'circle center radius',
    'rule 3 ex C': 'circle center radius',
    'rule 3 ex D': 'circle center through radius distance between points',
    'rule 3 ex E': 'point on circle point inside circle less than',
    'rule 3 ex F': 'diameter circle endpoints center midpoint diameter radius',
    'rule 3 note': 'distance both squared every point [(x,y)] on circle distance [r] from [(h,k)]',
    'rule 4': 'reflections points translation point every point moves same distance same reflection point across line to same distance on other line translation [a] units right [b] units up [(x,y)] to [(x+a,y+b)] left down subtracts across x-axis [(x,y)] to [(x,-y)] across y-axis [(x,y)] to [(-x,y)] reflection across line coordinates trade [(x,y)] to [(y,x)] across another line vertical horizontal line distance from point to line then same distance line stays same translation reflection not change lengths keeps',
    'rule 4 ex A': 'point translated units left units up image',
    'rule 4 ex B': 'above [P(3,2)] reflected across x-axis to across y-axis to',
    'rule 4 ex C': 'point reflected across line coordinates trade image',
    'rule 4 ex D': 'point reflected across vertical line point units to right line image units to left line',
    'rule 4 ex E': 'translation to moves each point units right units down to',
    'rule 4 ex F': 'point reflected across horizontal line point units above line image units below line',
    'rule 4 note': 'reflection across x-axis moves point up down changes [y] reflection across y-axis moves point left right changes [x]',
    'rule 5': 'parabola point vertex parabola symmetric about vertical line through vertex vertex vertex [(h,k)] [a] positive parabola opens upward vertex lowest point [a] negative opens downward vertex highest point axis symmetry vertical line through vertex vertex symmetry two points parabola same height same distance from axis symmetry axis halfway between two x-intercepts y-intercept [y] [x]',
    'rule 5 ex A': 'parabola above vertex opens upward axis symmetry line',
    'rule 5 ex B': 'parabola vertex opens downward greatest [y]',
    'rule 5 ex C': 'vertex then vertex',
    'rule 5 ex D': 'parabola crosses x-axis axis symmetry halfway between',
    'rule 5 ex E': 'parabola crosses y-axis [x] y-intercept',
    'rule 5 ex F': 'parabola vertex through point',
    'rule 5 note': 'inside changes sign vertex same center circle added keeps sign',
    'rule 6': 'square circle circle squares multiplied square [x] [y] to center radius [x^2] [y^2] same coefficient no [x] [y] [x] [y] move to other [x^2+bx] add square half [b] half [b] inside both add same to other [x^2] [y^2] coefficient other divide whole first',
    'rule 6 ex A': 'square [x^2+10x] half square to then',
    'rule 6 ex B': 'move add to both [(x-3)^2+(y+2)^2] center radius',
    'rule 6 ex C': 'only [x] square adding to both center radius',
    'rule 6 ex D': 'add to both [(x-1)^2+(y-5)^2] center radius',
    'rule 6 ex E': 'divide first center origin radius',
    'rule 6 note': 'half coefficient [x] inside square added to both',
    'rule 7': 'ellipse circle one center reaches from center each center [(h,k)] ellipse reaches [a] units left right center [b] units above below axes major axis longer one minor axis shorter one lengths [2a] [2b] right right another divide whole circle [x^2] [y^2] same coefficient ellipse two coefficients different both positive hyperbola opposite signs parabola only one squared',
    'rule 7 ex A': 'ellipse above center origin reaches units left right to units up down to',
    'rule 7 ex B': 'same ellipse major axis horizontal length minor axis length',
    'rule 7 ex C': 'ellipse center reaches units left right units up down major axis vertical length',
    'rule 7 ex D': 'ellipse centered origin reaches units left right units up down',
    'rule 7 ex E': 'divide to ellipse reaches units left right units up down',
    'rule 7 note': '[x^2] [y^2] squares square root each to ellipse reaches same [r^2] radius circle',
    'rule 8': 'points rotation turns point center on center origin point stays same distance from origin only changes counterclockwise [(x,y)] to [(-y,x)] [(x,y)] to [(-x,-y)] clockwise counterclockwise same point clockwise [(x,y)] to [(y,-x)] turn counterclockwise same point clockwise counterclockwise two turns different points image same distance from origin point',
    'rule 8 ex A': 'above [P(4,1)] rotated counterclockwise about origin image',
    'rule 8 ex B': 'same point rotated about origin',
    'rule 8 ex C': 'point rotated clockwise about origin image',
    'rule 8 ex D': 'point rotated counterclockwise about origin same turn clockwise image',
    'rule 8 ex E': 'point on positive y-axis rotation counterclockwise about origin moves to negative x-axis',
    'rule 8 ex F': 'image from origin rotation not change distance',
    'rule 8 note': 'turn two coordinates trade one changes sign image sign changes',
    'rule 9': 'enclosed lines two lines axes enclose triangle rectangle trapezoid coordinate to area corners first then base height lines corners corner point two lines two [y] equal to line crosses x-axis [y] y-axis [x] line axes slanted line not through origin right triangle two axes legs from origin to two intercepts area half product legs base height horizontal vertical triangle base on horizontal base height vertical distance from base to opposite corner on vertical base horizontal distance rectangle two vertical lines two horizontal lines rectangle subtract to width height trapezoid area average two parallel distance between',
    'rule 9 ex A': 'above line crosses x-axis y-axis shaded triangle legs area',
    'rule 9 ex B': 'lines point x-axis lines triangle corners base on x-axis height area',
    'rule 9 ex C': 'lines rectangle width height area',
    'rule 9 ex D': 'lines y-axis each other base on y-axis height distance from to y-axis area',
    'rule 9 ex E': 'line x-axis y-axis line enclose trapezoid parallel vertical one other apart area',
    'rule 9 note': 'lines before lies axis line base',
    'mistake 1': 'two differences differences distance not length lines',
    'mistake 2': 'midpoint midpoint subtracting not between two points midpoint average adds',
    'mistake 3': 'signs center from circle center not subtracts each coordinate center',
    'mistake 4': 'right radius circle radius not right [r^2]',
    'mistake 5': 'coordinate reflection reflecting across x-axis not point moves down x-coordinate stays same',
    'mistake 6': 'sign vertex from parabola vertex not inside changes sign added keeps sign',
    'mistake 7': 'to one only adding to both radius on right',
    'mistake 8': 'rotating counterclockwise about origin point clockwise turn',
    'mistake 9': 'legs halving line crosses axes triangle between line axes area not product area rectangle triangle half',
    'step 1 name': 'distance between two points',
    'step 1 rule': '',
    'step 1 say': 'change [x] change [y] first legs right triangle distance hypotenuse',
    'step 1 prob': 'on above each unit mile straight-line distance miles between',
    'step 1 sol': 'points mile each unit change [x] change [y] miles',
    'step 1 trap': 'adding two changes distance lines longer straight-line distance',
    'step 1 quick check q': 'distance between',
    'step 1 quick check exp': '',
    'step 2 name': 'midpoint segment',
    'step 2 rule': '',
    'step 2 say': 'midpoint endpoint endpoint from endpoint to midpoint',
    'step 2 prob': 'point [M(3,-2)] midpoint [\\overline{AB}] point [A] coordinates [B]',
    'step 2 sol': 'midpoint [M(3,-2)] endpoint [A(-1,4)] from [A] to [M] x-coordinate changes y-coordinate changes from [M] [B] midpoint',
    'step 2 trap': 'midpoint [A] [M] midpoint point endpoint on [M] from [A]',
    'step 2 quick check q': 'midpoint x-coordinate',
    'step 2 quick check exp': 'midpoint',
    'step 3 name': 'circle',
    'step 3 rule': 'center [(h,k)] radius [r]',
    'step 3 say': 'center radius then signs square radius',
    'step 3 prob': 'circle center through point circle point on circle',
    'step 3 sol': 'center point on circle radius distance from center to point other point on circle',
    'step 3 trap': 'subtracts coordinates center right radius squared',
    'step 3 quick check q': 'circle radius',
    'step 3 quick check exp': 'right [r^2]',
    'step 4 name': 'translations reflections points',
    'step 4 rule': 'across y-axis [(x,y)] to [(-x,y)] down [(x,y)] to [(x,y-3)]',
    'step 4 say': 'one move image after each move before one',
    'step 4 prob': 'triangle [ABC] above vertices [A(1,2)] [B(4,2)] [C(4,6)] triangle reflected across y-axis then image translated units down coordinates image [C]',
    'step 4 sol': '[C(4,6)] reflection across y-axis then translation units down reflect reflection across y-axis changes sign x-coordinate to down subtracts from y-coordinate',
    'step 4 trap': 'reflecting across x-axis then reflection across y-axis moves point left right',
    'step 4 quick check q': 'point reflected across x-axis y-coordinate image',
    'step 4 quick check exp': 'image reflection across x-axis changes sign [y]',
    'step 5 name': 'parabolas',
    'step 5 rule': 'vertex [(h,k)]',
    'step 5 say': 'vertex from to parabola crosses x-axis [y] to',
    'step 5 prob': 'parabola vertex [x] x-axis',
    'step 5 sol': 'vertex coefficient negative parabola opens downward vertex highest point [y] to two same distance from axis symmetry',
    'step 5 trap': 'vertex subtracts x-coordinate vertex [(x-3)] vertex',
    'step 5 quick check q': 'parabola opens upward least [y] on parabola',
    'step 5 quick check exp': 'vertex lowest point least [y]',
    'step 6 name': 'square circle',
    'step 6 rule': '[x^2+bx] add square half [b] to both',
    'step 6 say': '[x] [y] move then each square add same to both',
    'step 6 prob': 'center radius circle',
    'step 6 sol': 'move each square half half add to both [(x+5)^2+(y-2)^2] circle center radius',
    'step 6 trap': 'adding on left only radius same added to both',
    'step 6 quick check q': 'to square [x^2+12x] to add',
    'step 6 quick check exp': 'half then',
    'step 7 name': 'ellipses',
    'step 7 rule': 'center [(h,k)]',
    'step 7 say': 'center then square root each to ellipse reaches each',
    'step 7 prob': 'ellipse center length major axis highest point',
    'step 7 sol': 'center units left right units up down major axis longer vertical major axis length highest point units above center',
    'step 7 trap': 'highest point squares ellipse reaches units up down',
    'step 7 quick check q': 'ellipse crosses positive x-axis',
    'step 7 quick check exp': 'on x-axis [y] positive',
    'step 8 name': 'rotations points',
    'step 8 rule': 'counterclockwise about origin [(x,y)] to [(-y,x)]',
    'step 8 say': 'each endpoint then',
    'step 8 prob': 'segment above endpoints [A(2,1)] [B(5,3)] rotated counterclockwise about origin endpoints image',
    'step 8 sol': '[A(2,1)] [B(5,3)] rotation counterclockwise about origin [A] [(x,y)] to [(-y,x)] to [B] to segment first turn counterclockwise moves to second [x] negative [y] positive',
    'step 8 trap': 'coordinates sign reflection across line not rotation',
    'step 8 quick check q': 'point rotated about origin x-coordinate image',
    'step 8 quick check exp': 'rotation changes both signs image',
    'step 9 name': 'area enclosed lines',
    'step 9 rule': 'corners then half base height',
    'step 9 say': 'three corners first then on x-axis base height from third corner',
    'step 9 prob': 'lines x-axis enclose shaded triangle above area triangle',
    'step 9 sol': 'lines x-axis each line crosses x-axis [y] to first line second two corners lines each other third corner base height base height y-coordinate third corner area',
    'step 9 trap': 'y-intercept second line height height from base to opposite corner',
    'step 9 quick check q': 'line two axes triangle area',
    'step 9 quick check exp': 'line crosses axes area',
    'skill A': 'distance midpoint',
    'skill A1 q': 'distance between',
    'skill A1 exp': 'differences',
    'skill A2 q': 'distance between',
    'skill A2 exp': 'points same x-coordinate distance',
    'skill A3 q': 'midpoint x-coordinate',
    'skill A3 exp': 'midpoint',
    'skill A4 q': 'point midpoint segment from to [(a,b)] [b]',
    'skill A4 exp': 'from to y-coordinate down down other endpoint',
    'skill B': 'circles',
    'skill B1 q': 'circle radius',
    'skill B1 exp': 'right [r^2]',
    'skill B2 q': 'center circle x-coordinate',
    'skill B2 exp': 'subtracts coordinates center center',
    'skill B3 q': 'circle centered origin through radius',
    'skill B3 exp': '',
    'skill B4 q': 'circle below center [k]',
    'skill B4 exp': 'circle reaches from center to radius',
    'skill C': 'translations reflections rotations',
    'skill C1 q': 'point translated units right units down y-coordinate image',
    'skill C1 exp': 'image',
    'skill C2 q': 'point reflected across y-axis x-coordinate image',
    'skill C2 exp': 'reflection across y-axis changes sign [x] image',
    'skill C3 q': 'point reflected across line x-coordinate image',
    'skill C3 exp': 'coordinates trade image',
    'skill C4 q': 'point rotated counterclockwise about origin point image',
    'skill C4 exp': 'turn counterclockwise [(x,y)] to [(-y,x)] to point clockwise turn turn',
    'skill D': 'parabolas',
    'skill D1 q': 'vertex parabola x-coordinate',
    'skill D1 exp': 'vertex vertex [(h,k)]',
    'skill D2 q': 'vertex parabola x-coordinate',
    'skill D2 exp': '',
    'skill D3 q': 'parabola crosses x-axis axis symmetry line [c]',
    'skill D3 exp': 'axis halfway between two',
    'skill D4 q': 'greatest [y] on parabola',
    'skill D4 exp': 'parabola opens downward vertex highest point',
    'skill E': 'square ellipses',
    'skill E1 q': 'circle radius',
    'skill E1 exp': 'adding to both',
    'skill E2 q': 'circle radius',
    'skill E2 exp': '[(x+1)^2+(y-4)^2]',
    'skill E3 q': 'major axis ellipse length',
    'skill E3 exp': 'longer up down major axis length',
    'skill E4 q': 'lowest point ellipse y-coordinate',
    'skill E4 exp': 'center ellipse reaches units down to',
    'skill F': 'area enclosed lines',
    'skill F1 q': 'line two axes triangle area',
    'skill F1 exp': 'line crosses axes area',
    'skill F2 q': 'lines rectangle area',
    'skill F2 exp': 'width height area',
    'skill F3 q': 'lines x-axis triangle area',
    'skill F3 exp': 'lines corners on x-axis base height area',
    'skill F4 q': 'line x-axis y-axis line enclose trapezoid area',
    'skill F4 exp': 'parallel vertical apart area',
    'practice 1 stem': 'distance between points coordinate',
    'practice 1 sol': 'points two differences',
    'practice 1 trap': 'distance hypotenuse right triangle legs adds legs subtracts squares adds coordinates subtracting',
    'practice 2 stem': 'diameter circle endpoints coordinates center circle',
    'practice 2 sol': 'diameter endpoints midpoint center circle midpoint diameter average coordinates',
    'practice 2 trap': 'midpoint averages coordinates adds coordinates not divide subtracts half differences',
    'practice 3 stem': 'circle center radius',
    'practice 3 sol': 'center radius',
    'practice 3 trap': 'subtracts each coordinate center right radius squared signs center radius',
    'practice 4 stem': "translation point [A(-2,3)] to point [A'(4,-1)] same translation point [B(1,-5)]",
    'practice 4 sol': 'translation to point move units right units down to [B]',
    'practice 4 trap': "translation moves every point same units right units down moves [B] opposite moves units up units down adds coordinates [A'] to coordinates [B]",
    'practice 5 stem': 'parabola vertex through parabola',
    'practice 5 sol': 'parabola opens upward vertex point vertex point',
    'practice 5 trap': 'vertex inside opposite sign from x-coordinate vertex vertex vertex right vertex opens downward',
    'practice 6 stem': 'point reflected across line image then reflected across y-axis coordinates image',
    'practice 6 sol': 'point reflection across line then reflection across y-axis first reflection coordinates trade to second reflection sign x-coordinate changes to',
    'practice 6 trap': 'one reflection after first reflection reflects point across y-axis only two reflections opposite',
    'practice 7 stem': 'circle coordinate points lies on circle',
    'practice 7 sol': 'each point point on circle coordinates left equal to on circle',
    'practice 7 trap': 'coordinates center point inside circle point outside circle',
    'practice 8 stem': 'coordinates vertex parabola',
    'practice 8 sol': 'x-coordinate y-coordinate vertex',
    'practice 8 trap': 'vertex on axis symmetry y-coordinate from [x] keeps y-coordinate [x]',
    'practice 9 stem': 'radius circle',
    'practice 9 sol': 'each square add to both to square root radius',
    'practice 9 trap': 'after square right [r^2] [r^2] radius adds two inside diameter',
    'practice 10 stem': 'ellipse coordinate length major axis',
    'practice 10 sol': 'units left right units up down major axis longer major axis length',
    'practice 10 trap': 'major axis across whole ellipse longer half distance from center to length minor axis square',
    'practice 11 stem': 'coordinate lines x-axis enclose triangle area triangle',
    'practice 11 sol': 'lines x-axis corners on x-axis first line through second line crosses x-axis lines area base height area',
    'practice 11 trap': 'base on x-axis height y-coordinate corner lines y-intercept second line height x-coordinate point height',
    'challenge 1 stem': 'points [A(0,-3)] [B(4,5)] coordinate perpendicular bisector [\\overline{AB}]',
    'challenge 1 sol': '[A(0,-3)] [B(4,5)] midpoint slope [\\overline{AB}] perpendicular slope negative reciprocal line through midpoint to',
    'challenge 1 trap': 'perpendicular bisector through midpoint segment slope negative reciprocal slope segment line through [A] [B] through midpoint negative reciprocal',
    'challenge 2 stem': 'circle center tangent to x-axis circle',
    'challenge 2 sol': 'center circle touches x-axis one point radius circle touches x-axis above center point units from center radius',
    'challenge 2 trap': 'circle tangent to x-axis radius equal to distance from center to axis distance from center to y-axis radius signs center',
    'challenge 3 stem': 'three vertices rectangle circle through all four vertices rectangle circle',
    'challenge 3 sol': 'rectangle vertices circle through all four vertices diameter two rectangle equal each other half point same distance from all four vertices point center circle each diameter center from to midpoint radius radius',
    'challenge 3 trap': 'center circle center rectangle radius half whole radius on right halving squaring half differences center',
    'challenge 4 stem': 'parabola coordinate vertex through point y-coordinate y-intercept parabola',
    'challenge 4 sol': 'vertex point vertex point [x] to',
    'challenge 4 trap': 'vertex second point [a] [a] y-coordinate vertex',
    'challenge 5 stem': 'circle radius [k]',
    'challenge 5 sol': 'radius each square add to both move [k] to right radius right [r^2]',
    'challenge 5 trap': 'square adds to right right equals radius squared [10-k] equal to sign [k]',
    'challenge 6 stem': 'point [P(2,5)] rotated clockwise about origin image then reflected across y-axis coordinates image',
    'challenge 6 sol': '[P(2,5)] rotation clockwise about origin then reflection across y-axis turn clockwise [(x,y)] to [(y,-x)] to reflect reflection across y-axis changes sign x-coordinate to',
    'challenge 6 trap': 'one move turn clockwise turn moves point first to fourth after rotation counterclockwise turn no reflection counterclockwise turn reflection',
    'exit 1 q': 'distance between points',
    'exit 1 exp': 'differences adds two differences subtracts distance squared',
    'exit 2 q': 'center radius circle center radius center radius center radius center radius',
    'exit 2 exp': 'subtracts coordinates center center right [r^2] radius other signs from radius',
    'exit 3 q': 'point reflected across y-axis coordinates image',
    'exit 3 exp': 'reflection across y-axis changes sign x-coordinate image point reflection across x-axis changes both signs coordinates',
    'figure r_dist': 'coordinate points segment legs units across units up right',
    'figure r_mid': 'coordinate segment from to midpoint',
    'figure r_circle': 'coordinate circle center radius from center to right',
    'figure r_refl': 'coordinate point reflection below x-axis reflection on other y-axis',
    'figure r_parab': 'coordinate parabola opens upward lowest point vertex vertical line through vertex',
    'figure r_ellipse': 'coordinate ellipse centered origin crosses x-axis y-axis',
    'figure r_rot': 'coordinate point segments from origin to to to segments to to right',
    'figure r_lines': 'coordinate line crosses y-axis x-axis triangle between line two axes shaded',
    'figure s1': 'coordinate',
    'figure s4': 'coordinate triangle',
    'figure s8': 'coordinate segment from to',
    'figure s9': 'coordinate two lines above x-axis triangle between two lines x-axis shaded',
    'figure f_b4': 'coordinate circle center circle through',
    'figure p5': 'coordinate parabola opens upward vertex crosses x-axis',
    'figure c2': 'coordinate circle below x-axis center circle touches x-axis one point',
    'figure c3': 'coordinate rectangle three corners',
    'page main_idea': 'point about coordinates distance from midpoint average circle parabola ellipse center vertex no each to signs coordinates to',
    'page note3': 'no points not one point',
    'page ask': 'before points to then sign each coordinate',
    'page calc': 'one to center vertex intercept',
    'page second_ideas': 'line through midpoint radius reaches axis diameter vertex one point radius two moves',
    'page shape': 'before center vertex from',
    'page next_time': 'squared',
}

for lb_, tx_ in PIECES.items():
    ok('%s: its key words and its formulas with letters are the ones that were read' % lb_, keywords(tx_) == READ.get(lb_), keywords(tx_))
ok('the table of key words has a line for every piece of the sheet, and no other line', list(READ) == list(PIECES), sorted(set(READ) ^ set(PIECES)))
# ───────────────────────── 9. the figures, read back from what is drawn ─────────────────────────
def unminus(t):
    return t.replace('−', '-')


def label_point(t):
    """What a point label states: its letter, if it has one, and its coordinates, if it gives them. A(1, 1), (3, −2), B."""
    m_ = re.fullmatch(r'(?:<tspan font-style="italic">([A-Z])</tspan>|([A-Z]))?(?:\((-?[\d.]+), (-?[\d.]+)\))?', unminus(t))
    return (m_.group(1) or m_.group(2), pt_(m_.group(3), m_.group(4)) if m_.group(3) else None) if m_ and (m_.group(1) or m_.group(2) or m_.group(3)) else None


def P2(p):
    return sp.Tuple(sp.nsimplify(p[0], rational=True), sp.nsimplify(p[1], rational=True))


TICKS_LEFT_OUT = {'r_mid': ([], [2]), 'r_refl': ([], [2]), 'r_parab': ([2], [4]), 'r_rot': ([-4, -2], [2, 4]), 'f_b4': ([-4, 2], [-2, 2, 6]), 'p5': ([], [-4]), 'c2': ([4, 6], []), 'r_lines': ([8, 10], [4]), 's9': ([-2], [])}     # numbers along an axis that a drawn line or label would cross


def read_plane(name):
    """The coordinate plane of a figure: one pixel scale in both directions, a grid line at every whole number, the two
    axes with their arrowheads and letters, and the numbers along the axes at the places they name. Returns the labeled
    points (letter or None, stated coordinates or None, drawn point) and the other drawn segments."""
    f = FG[name]; g = f['grid']; u = g['u']; (x0, x1), (y0, y1) = g['x'], g['y']
    X, Y, sc = geo_frame(f)
    ok('figure %s: one unit is %d pixels across and up, so the squares of the grid are square' % (name, u), abs(sc - u) < 1e-3 and f['pad'] == 0 and f['w'] == (x1 - x0) * u + 36
       and f['h'] == (y1 - y0) * u + 36 + (22 if f.get('note') else 0) and abs((X(1) - X(0)) - u) < 1e-3 and abs((Y(0) - Y(1)) - u) < 1e-3, (sc, u, f['w'], f['h']))
    ok('figure %s: the origin is inside the grid, so both axes are drawn' % name, x0 < 0 < x1 and y0 < 0 < y1, (g['x'], g['y']))
    grid_ = [pl['pts'] for pl in f['polys'] if pl.get('cls') == 'grid']
    vert_ = sorted(round((min(p[0] for p in q_) + max(p[0] for p in q_)) / 2, 6) for q_ in grid_ if max(p[1] for p in q_) - min(p[1] for p in q_) == y1 - y0 and max(p[0] for p in q_) - min(p[0] for p in q_) < 0.2)
    horiz_ = sorted(round((min(p[1] for p in q_) + max(p[1] for p in q_)) / 2, 6) for q_ in grid_ if max(p[0] for p in q_) - min(p[0] for p in q_) == x1 - x0 and max(p[1] for p in q_) - min(p[1] for p in q_) < 0.2)
    ok('figure %s: a grid line at every whole number from %d to %d and from %d to %d, each one pixel wide and as long as the grid' % (name, x0, x1, y0, y1), vert_ == [i for i in range(x0, x1 + 1) if i] and horiz_ == [j for j in range(y0, y1 + 1) if j]
       and len(grid_) == len(vert_) + len(horiz_) and all(abs((max(p[0] for p in q_) - min(p[0] for p in q_)) * (max(p[1] for p in q_) - min(p[1] for p in q_)) * u - ((y1 - y0) if max(p[1] for p in q_) - min(p[1] for p in q_) == y1 - y0 else (x1 - x0))) < 0.02 for q_ in grid_), (vert_, horiz_))
    ax_ = [s_ for s_ in f['segs'] if s_.get('cls') == 'ax']; e_ = 9.0 / u
    ok('figure %s: the x-axis and the y-axis pass through the origin and run a little past the grid' % name, len(ax_) == 2 and ax_[0]['a'][1] == ax_[0]['b'][1] == 0 and ax_[1]['a'][0] == ax_[1]['b'][0] == 0
       and abs(ax_[0]['a'][0] - (x0 - e_)) < 1e-3 and abs(ax_[0]['b'][0] - (x1 + e_)) < 1e-3 and abs(ax_[1]['a'][1] - (y0 - e_)) < 1e-3 and abs(ax_[1]['b'][1] - (y1 + e_)) < 1e-3, ax_)
    tips_ = [pl['pts'] for pl in f['polys'] if pl.get('cls') == 'tip']
    ok('figure %s: an arrowhead at the positive end of each axis' % name, len(tips_) == 2 and max(tips_[0], key=lambda p: p[0])[1] == 0 and max(tips_[0], key=lambda p: p[0])[0] > ax_[0]['b'][0]
       and max(tips_[1], key=lambda p: p[1])[0] == 0 and max(tips_[1], key=lambda p: p[1])[1] > ax_[1]['b'][1], tips_)
    letters_ = [t_ for t_ in f['texts'] if t_['t'] in ('x', 'y')]
    ok('figure %s: the letter x at the end of the x-axis and the letter y at the top of the y-axis' % name, [t_['t'] for t_ in letters_] == ['x', 'y'] and letters_[0]['at'] == ax_[0]['b'] and letters_[1]['at'] == ax_[1]['b']
       and 'cls' not in letters_[0] and 'cls' not in letters_[1], letters_)
    xn_, yn_ = [], []
    for t_ in f['texts']:
        if t_.get('cls') == 'note' and re.fullmatch(r'[−-]?\d+', t_['t']):
            v = int(unminus(t_['t']))
            if t_['at'] == [v, 0] and t_.get('dy') == 13 and 'anc' not in t_:
                xn_.append(v)
            elif t_['at'] == [0, v] and t_.get('anc') == 'end' and t_.get('dx') == -6:
                yn_.append(v)
            else:
                ok('figure %s: the number %s along an axis is at the place it names' % (name, t_['t']), False, t_)
    step_ = 4 if name == 's1' else 2; out_x, out_y = TICKS_LEFT_OUT.get(name, ([], []))
    ok('figure %s: the numbers along the axes are every %d units, each at the place it names, apart from %s and %s, which a drawn line or a label would cross' % (name, step_, out_x, out_y),
       xn_ == [i for i in range(x0, x1 + 1) if i and i % step_ == 0 and i not in out_x] and yn_ == [j for j in range(y0, y1 + 1) if j and j % step_ == 0 and j not in out_y]
       and all(i % step_ == 0 and x0 <= i <= x1 for i in out_x) and all(j % step_ == 0 and y0 <= j <= y1 for j in out_y), (xn_, yn_))
    ok('figure %s: each axis keeps at least one number, so the scale can be read' % name, len(xn_) >= 1 and len(yn_) >= 1, (xn_, yn_))
    labeled_ = []
    for p_ in f['pts']:
        lp_ = label_point(p_['t'])
        ok('figure %s: the label %s is a letter, a pair of coordinates, or both' % (name, re.sub(r'<[^>]+>', '', p_['t'])), lp_ is not None, p_['t'])
        if lp_:
            ok('figure %s: the label %s is on a drawn point%s' % (name, re.sub(r'<[^>]+>', '', p_['t']), '' if lp_[1] is None else ', at the coordinates it states'),
               p_['p'] in f['dots'] and (lp_[1] is None or same(lp_[1], P2(p_['p']))), (p_['p'], lp_))
            labeled_.append((lp_[0], lp_[1], P2(p_['p'])))
    ok('figure %s: every drawn point is inside the grid' % name, all(x0 <= d_[0] <= x1 and y0 <= d_[1] <= y1 for d_ in f['dots']), f['dots'])
    ok('figure %s: a negative number on the figure is written with a minus sign, not a hyphen' % name, all('-' not in re.sub(r'<[^>]+>', '', t_['t']) for key_ in ('texts', 'pts', 'sides') for t_ in f[key_]))
    for nm_, bx0, by0, bx1, by1 in geo_text_boxes(f):                       # a number along an axis must not read as the label of a point
        if re.fullmatch(r'text [−-]?\d+', nm_):
            gap_ = min(math.hypot(max(bx0 - X(d_[0]), 0, X(d_[0]) - bx1), max(by0 - Y(d_[1]), 0, Y(d_[1]) - by1)) for d_ in f['dots']) if f['dots'] else 99
            ok('figure %s: the number %s along an axis is at least 12 pixels from every marked point' % (name, nm_[5:]), gap_ >= 12, round(gap_, 1))
    return f, labeled_, [s_ for s_ in f['segs'] if s_.get('cls') != 'ax']


def dots(f):
    return [P2(d_) for d_ in f['dots']]


def is_seg(s_, a, b, cls=None):
    return same(P2(s_['a']), a) and same(P2(s_['b']), b) and s_.get('cls') == cls


def side_ok(l_, a, b, value):
    """A length label: it sits beside the segment from a to b, and it states the length of that segment."""
    return same(P2(l_['a']), a) and same(P2(l_['b']), b) and sp.nsimplify(unminus(l_['t'])) == value == dist(a, b)


def on_curve(segs, poly, tol=2e-3):
    """Short straight pieces that join end to end, with every end on the curve."""
    return len(segs) >= 40 and all(segs[i]['b'] == segs[i + 1]['a'] for i in range(len(segs) - 1)) \
        and all(abs(float(poly.subs({X_: p[0], Y_: p[1]}))) < tol for s_ in segs for p in (s_['a'], s_['b']))


def across_grid(l, f):
    """The two points where a line enters and leaves the grid of a figure, from left to right."""
    (x0, x1), (y0, y1) = f['grid']['x'], f['grid']['y']; pts = []
    for edge_ in (vline(x0), vline(x1), hline(y0), hline(y1)):
        p_ = meet(l, edge_)
        if p_ is not None and x0 <= p_[0] <= x1 and y0 <= p_[1] <= y1 and not any(same(p_, q_) for q_ in pts):
            pts.append(p_)
    return sorted(pts, key=lambda p_: (float(p_[0]), float(p_[1])))


def drawn_line(s_, l, f):
    """A solid segment that lies on the line and runs from one edge of the grid to another."""
    return s_.get('cls') is None and is_list([P2(s_['a']), P2(s_['b'])], across_grid(l, f)) and len(across_grid(l, f)) == 2


def shaded(f, pts):
    """One shaded region, with its corners at the given points."""
    sh_ = [pl['pts'] for pl in f['polys'] if pl.get('cls') == 'shade']
    return len(sh_) == 1 and sorted((float(p[0]), float(p[1])) for p in sh_[0]) == sorted((float(p[0]), float(p[1])) for p in pts) and enclosed([P2(p) for p in sh_[0]]) == enclosed(pts) \
        and not any(pl.get('cls') not in ('grid', 'tip', 'shade') for pl in f['polys'])


def alt_points(name):
    return [pt_(a_, b_) for a_, b_ in re.findall(r'\((-?\d+), (-?\d+)\)', unminus(FG[name]['alt']))]


def alt_numbers(name):
    """The numbers of an alt text that are not coordinates of a point."""
    return [int(v) for v in re.findall(r'(?<![\w(])-?\d+(?![\w)])', re.sub(r'\(-?\d+, -?\d+\)', ' ', unminus(FG[name]['alt'])))]


# Rule 1: two points and the right triangle between them
f, lab_, sg_ = read_plane('r_dist'); A_, B_ = pt_(*B.DIST['a']), pt_(*B.DIST['b']); C_ = sp.Tuple(B_[0], A_[1])
ok('figure r_dist: A(1, 1) and B(4, 5), the points of Example A, each with its label', is_list(dots(f), [A_, B_]) and [(l_[0], tuple(l_[1])) for l_ in lab_] == [('A', (1, 1)), ('B', (4, 5))] and is_list(points_in(ex_only(1, 'A')), [A_, B_]), (dots(f), lab_))
ok('figure r_dist: a dashed leg across, a dashed leg up and the solid segment AB, with a right-angle mark where the legs meet', len(sg_) == 3 and is_seg(sg_[0], A_, C_, 'dash') and is_seg(sg_[1], C_, B_, 'dash') and is_seg(sg_[2], A_, B_)
   and len(f['rights']) == 1 and same(P2(f['rights'][0]['at']), C_) and (A_[0] - C_[0]) * (B_[0] - C_[0]) + (A_[1] - C_[1]) * (B_[1] - C_[1]) == 0 and {tuple(f['rights'][0]['a']), tuple(f['rights'][0]['b'])} == {tuple(A_), tuple(B_)}, sg_)
ok('figure r_dist: the legs are labeled 3 and 4 and the segment AB is labeled 5, each label at the length of its segment', len(f['sides']) == 3 and side_ok(f['sides'][0], A_, C_, 3) and side_ok(f['sides'][1], C_, B_, 4) and side_ok(f['sides'][2], A_, B_, 5), f['sides'])
ok('figure r_dist: the alt text gives the two points, the legs and the length', is_list(alt_points('r_dist'), [A_, B_]) and alt_numbers('r_dist') == [dist(A_, B_), dist(A_, C_), dist(C_, B_)] and 'meet at a right angle' in f['alt'], (alt_points('r_dist'), alt_numbers('r_dist')))

# Rule 2: a segment and its midpoint
f, lab_, sg_ = read_plane('r_mid'); A_, B_ = pt_(*B.MID['a']), pt_(*B.MID['b']); M_ = mid(A_, B_)
ok('figure r_mid: A(-2, 1), B(6, 5) and the midpoint M(2, 3), the points of Example A, each with its label', is_list(dots(f), [A_, B_, M_]) and [(l_[0], tuple(l_[1])) for l_ in lab_] == [('A', (-2, 1)), ('B', (6, 5)), ('M', (2, 3))]
   and is_list(points_in(ex_only(2, 'A')), [A_, B_]), (dots(f), lab_))
ok('figure r_mid: the segment AB is drawn, and M is on it, halfway', len(sg_) == 1 and is_seg(sg_[0], A_, B_) and dist(A_, M_) == dist(M_, B_) and dist(A_, M_) + dist(M_, B_) == dist(A_, B_))
ok('figure r_mid: the alt text gives the three points', is_list(alt_points('r_mid'), [A_, B_, M_]) and alt_numbers('r_mid') == [] and 'its midpoint' in f['alt'], alt_points('r_mid'))

# Rule 3: a circle, its center and one radius
f, lab_, sg_ = read_plane('r_circle'); c_ = pt_(*B.CIRC['c']); r_ = sp.Integer(B.CIRC['r']); e_ = equations(ex_only(3, 'A'))[0]; edge_ = sp.Tuple(c_[0] + r_, c_[1])
ok('figure r_circle: the circle of Example A, with its center (2, 1) marked and labeled', len(f['circles']) == 1 and same(P2(f['circles'][0]['c']), c_) and f['circles'][0]['r'] == r_ and same(read_conic(e_)[0], c_) and read_conic(e_)[1] == r_
   and is_list(dots(f), [c_]) and [(l_[0], tuple(l_[1])) for l_ in lab_] == [(None, (2, 1))], (f['circles'], lab_))
ok('figure r_circle: a radius is drawn from the center to the circle and labeled 3', len(sg_) == 1 and is_seg(sg_[0], c_, edge_, 'thin') and on(e_, edge_) == 0 and len(f['sides']) == 1 and side_ok(f['sides'][0], c_, edge_, r_), (sg_, f['sides']))
ok('figure r_circle: the whole circle is inside the grid', f['grid']['x'][0] <= c_[0] - r_ and c_[0] + r_ <= f['grid']['x'][1] and f['grid']['y'][0] <= c_[1] - r_ and c_[1] + r_ <= f['grid']['y'][1])
ok('figure r_circle: the alt text gives the center and the radius', is_list(alt_points('r_circle'), [c_]) and alt_numbers('r_circle') == [r_] and 'a radius of 3 is drawn from the center to the right' in f['alt'], (alt_points('r_circle'), alt_numbers('r_circle')))

# Rule 4: a point and its two reflections
f, lab_, sg_ = read_plane('r_refl'); p_ = pt_(*B.REFL['p']); px_, py_ = mirror(p_, *X_AXIS), mirror(p_, *Y_AXIS)
ok('figure r_refl: P(3, 2), its mirror image across the x-axis and its mirror image across the y-axis, each with its label', is_list(dots(f), [p_, px_, py_]) and [(l_[0], tuple(l_[1])) for l_ in lab_] == [('P', (3, 2)), (None, (3, -2)), (None, (-3, 2))]
   and is_list(points_in(ex_only(4, 'B')), [p_, px_, py_]), (dots(f), lab_))
ok('figure r_refl: a dashed segment joins P to each image, and each axis cuts its segment in half at a right angle', len(sg_) == 2 and is_seg(sg_[0], p_, px_, 'dash') and is_seg(sg_[1], p_, py_, 'dash')
   and mid(p_, px_)[1] == 0 and p_[0] == px_[0] and mid(p_, py_)[0] == 0 and p_[1] == py_[1])
ok('figure r_refl: the alt text gives the three points and says where each image is', is_list(alt_points('r_refl'), [p_, px_, py_]) and alt_numbers('r_refl') == []
   and 'its reflection (3, −2) %s the x-axis' % ('below' if px_[1] < 0 else 'above') in f['alt'] and 'its reflection (−3, 2) on the other side of the y-axis' in f['alt'], f['alt'])

# Rule 5: a parabola, its vertex and its axis of symmetry
f, lab_, sg_ = read_plane('r_parab'); e_ = equations(ex_only(5, 'A'))[0]; v_, up_ = read_parabola(e_); gy_ = f['grid']['y']; crv_ = [s_ for s_ in sg_ if s_.get('cls') is None]; dash_ = [s_ for s_ in sg_ if s_.get('cls') == 'dash']
ok('figure r_parab: the parabola of Example A, drawn from the top edge of the grid on one side to the top edge on the other', on_curve(crv_, eq_poly(e_)) and crv_[0]['a'][1] == crv_[-1]['b'][1] == gy_[1]
   and crv_[0]['a'][0] < v_[0] < crv_[-1]['b'][0] and abs(min(p[1] for s_ in crv_ for p in (s_['a'], s_['b'])) - float(v_[1])) < 1e-9 and (B.PARAB['a'], B.PARAB['h'], B.PARAB['k']) == (1, v_[0], v_[1]) and up_, (crv_[0], crv_[-1]))
ok('figure r_parab: the vertex (2, -1) is marked and labeled, and the dashed line through it is the axis of symmetry, labeled x = 2', is_list(dots(f), [v_]) and [(l_[0], tuple(l_[1])) for l_ in lab_] == [(None, (2, -1))] and len(dash_) == 1
   and dash_[0]['a'] == [v_[0], gy_[0]] and dash_[0]['b'] == [v_[0], gy_[1]] and [re.sub(r'<[^>]+>', '', t_['t']) for t_ in f['texts'] if '=' in t_['t']] == ['x = %s' % v_[0]], (dash_, lab_))
ok('figure r_parab: the alt text gives the vertex, the axis and the direction', is_list(alt_points('r_parab'), [v_]) and alt_numbers('r_parab') == [v_[0]] and 'opens upward' in f['alt'] and 'x = 2' in f['alt'] and 'its lowest point is the vertex' in f['alt'], f['alt'])

# Rule 7: an ellipse
f, lab_, sg_ = read_plane('r_ellipse'); e_ = equations(ex_only(7, 'A'))[0]; c_, a_, b_ = read_conic(e_); ends_ = [pt_(a_, 0), pt_(-a_, 0), pt_(0, b_), pt_(0, -b_)]
ok('figure r_ellipse: the ellipse of Example A, drawn all the way around', on_curve(sg_, eq_poly(e_)) and sg_[0]['a'] == sg_[-1]['b'] and len(sg_) == 72 and (B.ELL['a'], B.ELL['b'], B.ELL['c']) == (a_, b_, (0, 0)), (len(sg_), a_, b_))
ok('figure r_ellipse: the four points where it crosses the axes are marked, and the reach is labeled 5 across and 3 up', is_list(dots(f), ends_) and lab_ == [] and len(f['sides']) == 2 and side_ok(f['sides'][0], c_, ends_[0], a_) and side_ok(f['sides'][1], c_, ends_[2], b_), (dots(f), f['sides']))
ok('figure r_ellipse: the alt text gives the four crossings', alt_points('r_ellipse') == [] and alt_numbers('r_ellipse') == [-a_, a_, -b_, b_] and 'crosses the x-axis at −5 and 5 and the y-axis at −3 and 3' in f['alt'] and 'centered at the origin' in f['alt'], alt_numbers('r_ellipse'))

# Rule 8: a point, a quarter turn and a half turn
f, lab_, sg_ = read_plane('r_rot'); p_ = pt_(*B.ROT['p']); q_, h_ = turn(p_, 90), turn(p_, 180); o_ = pt_(0, 0)
ok('figure r_rot: P(4, 1), its image after a quarter turn counterclockwise and its image after a half turn, each with its label', is_list(dots(f), [p_, q_, h_]) and [(l_[0], tuple(l_[1])) for l_ in lab_] == [('P', (4, 1)), (None, (-1, 4)), (None, (-4, -1))]
   and is_list(points_in(ex_only(8, 'A')), [p_, q_]) and is_list(points_in(ex_only(8, 'B')), [h_]), (dots(f), lab_))
ok('figure r_rot: dashed segments of equal length join the origin to the three points, with a right-angle mark between the first two', len(sg_) == 3 and is_seg(sg_[0], o_, p_, 'dash') and is_seg(sg_[1], o_, q_, 'dash') and is_seg(sg_[2], o_, h_, 'dash')
   and dist(o_, p_) == dist(o_, q_) == dist(o_, h_) and p_[0] * q_[0] + p_[1] * q_[1] == 0 and len(f['rights']) == 1 and f['rights'][0]['at'] == [0, 0] and same(P2(f['rights'][0]['a']), p_) and same(P2(f['rights'][0]['b']), q_))
ok('figure r_rot: the alt text gives the three points and the right angle', is_list(alt_points('r_rot'), [p_, q_, h_, q_]) and alt_numbers('r_rot') == [] and 'the segments to P and to (−1, 4) meet at a right angle' in f['alt'], alt_points('r_rot'))

# Rule 9: a line and the triangle between it and the two axes
f, lab_, sg_ = read_plane('r_lines'); e_ = equations(ex_only(9, 'A'))[0]; ln_ = straight(eq_poly(e_)); K_ = corners(ln_, AXIS['x'], AXIS['y'])
ok('figure r_lines: the line of Example A, drawn from the left edge of the grid to the corner at the lower right', len(sg_) == 1 and drawn_line(sg_[0], ln_, f) and is_list(across_grid(ln_, f), [sp.Tuple(-1, sp.Rational(9, 2)), pt_(10, -1)]), sg_)
ok('figure r_lines: the triangle between the line and the two axes is shaded, with its corners at the origin and at the two intercepts', shaded(f, K_) and same(K_[1], pt_(0, 0)) and enclosed(K_) == 16, [pl for pl in f['polys'] if pl.get('cls') == 'shade'])
ok('figure r_lines: the two intercepts are marked and labeled with their coordinates, the points of Example A', is_list(dots(f), [K_[0], K_[2]]) and [(l_[0], tuple(l_[1])) for l_ in lab_] == [(None, (8, 0)), (None, (0, 4))]
   and is_list(points_in(ex_only(9, 'A')), [K_[0], K_[2]]) and f['sides'] == [] and f['circles'] == [], (dots(f), lab_))
ok('figure r_lines: the alt text gives the equation of the line and its two intercepts, and says what is shaded', is_list(alt_points('r_lines'), [K_[2], K_[0]]) and alt_numbers('r_lines') == [to_obj(split_top(e_)[1])]
   and 'the line %s;' % e_ in f['alt'] and 'it crosses the y-axis at (0, 4) and the x-axis at (8, 0)' in f['alt'] and 'the triangle between the line and the two axes is shaded' in f['alt'], f['alt'])

# step 1: a map
f, lab_, sg_ = read_plane('s1'); A_, B_ = points_in(S[0]['prob']); names_ = [t_ for t_ in f['texts'] if t_['t'] in ('Library', 'School')]
ok('figure s1: the library and the school are marked at the points of the question, each with its name beside it', is_list(dots(f), [A_, B_]) and (tuple(A_), tuple(B_)) == (B.S1['a'], B.S1['b']) and sg_ == [] and lab_ == []
   and [(t_['t'], t_['at']) for t_ in names_] == [('Library', list(B.S1['a'])), ('School', list(B.S1['b']))] and all(t_.get('cls') == 'note' and abs(t_.get('dx', 0)) <= 26 and abs(t_.get('dy', 0)) <= 14 for t_ in names_), (dots(f), names_))
ok('figure s1: the alt text gives the two places', is_list(alt_points('s1'), [A_, B_]) and alt_numbers('s1') == [] and 'the library is at (−3, −2) and the school is at (12, 6)' in f['alt'], f['alt'])
ok('figure s1: the segment between the two places is not drawn, so the figure does not give the answer away', all(s_.get('cls') == 'ax' for s_ in f['segs']) and f['sides'] == [])

# step 4: a triangle
f, lab_, sg_ = read_plane('s4'); T_ = points_in(S[3]['prob']); tile_ = [pl for pl in f['polys'] if pl.get('cls') == 'tile']
ok('figure s4: triangle ABC is drawn at the vertices of the question, with A, B and C at their own corners', len(tile_) == 1 and is_list([P2(p) for p in tile_[0]['pts']], T_) and is_list(dots(f), T_)
   and [(l_[0], l_[1]) for l_ in lab_] == [('A', None), ('B', None), ('C', None)] and is_list([l_[2] for l_ in lab_], T_) and sg_ == [], (tile_, lab_))
ok('figure s4: the alt text gives the three vertices', is_list(alt_points('s4'), T_) and alt_numbers('s4') == [] and 'A is at (1, 2), B is at (4, 2) and C is at (4, 6)' in f['alt'], f['alt'])

# step 8: a segment
f, lab_, sg_ = read_plane('s8'); A_, B_ = points_in(S[7]['prob'])
ok('figure s8: the segment AB is drawn between the points of the question, with A and B at their own ends', len(sg_) == 1 and is_seg(sg_[0], A_, B_) and is_list(dots(f), [A_, B_]) and [(l_[0], l_[1]) for l_ in lab_] == [('A', None), ('B', None)]
   and is_list([l_[2] for l_ in lab_], [A_, B_]), (sg_, lab_))
ok('figure s8: the alt text gives the two ends', is_list(alt_points('s8'), [A_, B_]) and alt_numbers('s8') == [] and 'A at (2, 1) to B at (5, 3)' in f['alt'], f['alt'])
ok('figure s8: the grid has room for the image, which is in the second quadrant', f['grid']['x'][0] <= -3 and f['grid']['y'][1] >= 5)

# step 9: two lines and the triangle between them and the x-axis
f, lab_, sg_ = read_plane('s9'); e_ = equations(S[8]['prob']); l1_, l2_ = straight(eq_poly(e_[0])), straight(eq_poly(e_[1])); K_ = triangle(AXIS['x'], l1_, l2_)
ok('figure s9: the two lines of the question, each drawn from one edge of the grid to another', len(sg_) == 2 and drawn_line(sg_[0], l1_, f) and drawn_line(sg_[1], l2_, f) and (B.S9['m1'], B.S9['b1'], B.S9['m2'], B.S9['b2']) == (1, 1, -2, 10), sg_)
ok('figure s9: the triangle between the two lines and the x-axis is shaded, with its three corners inside the grid', shaded(f, K_) and all(f['grid']['x'][0] <= p_[0] <= f['grid']['x'][1] and f['grid']['y'][0] <= p_[1] <= f['grid']['y'][1] for p_ in K_)
   and is_list(K_, [pt_(-1, 0), pt_(5, 0), pt_(3, 4)]), K_)
ok('figure s9: no corner is marked or labeled and no length is given, so the figure does not give the answer away', f['dots'] == [] and lab_ == [] and f['sides'] == [] and f['circles'] == [])
ok('figure s9: the alt text names the two lines and the shaded triangle, and gives no corner', alt_points('s9') == [] and alt_numbers('s9') == [B.S9['b1'], B.S9['b2']] and all(q_ in unminus(f['alt']) for q_ in e_)
   and 'that cross above the x-axis' in f['alt'] and K_[2][1] > 0 and 'the triangle between the two lines and the x-axis is shaded' in f['alt'], f['alt'])

# skill B4: a circle to read from the grid
f, lab_, sg_ = read_plane('f_b4'); it = item('B', 4); c_ = points_in(it['q'])[0]; r_ = sp.Integer(f['circles'][0]['r']); four_ = [sp.Tuple(c_[0] + r_, c_[1]), sp.Tuple(c_[0] - r_, c_[1]), sp.Tuple(c_[0], c_[1] + r_), sp.Tuple(c_[0], c_[1] - r_)]
ok('figure f_b4: one circle with its center marked at the point of the question; the radius is not labeled', len(f['circles']) == 1 and same(P2(f['circles'][0]['c']), c_) and is_list(dots(f), [c_]) and lab_ == [] and sg_ == [] and f['sides'] == [])
ok('figure f_b4: the circle crosses grid lines at four whole-number points inside the grid, so its radius of 4 can be counted', all(f['grid']['x'][0] <= p_[0] <= f['grid']['x'][1] and f['grid']['y'][0] <= p_[1] <= f['grid']['y'][1] and dist(c_, p_) == r_ == 4 for p_ in four_), four_)
ok('figure f_b4: the alt text gives the center and the four points', is_list(alt_points('f_b4'), [c_] + four_) and alt_numbers('f_b4') == [], alt_points('f_b4'))

# practice 5: a parabola
f, lab_, sg_ = read_plane('p5'); q = G[4]; v_, p_ = points_in(q['stem']); goal_ = parab(B.P5['a'], B.P5['h'], B.P5['k']); gy_ = f['grid']['y']; roots_ = usolve(goal_.poly.subs(Y_, 0), 'x')
ok('figure p5: the parabola of the keyed choice, drawn from the top edge of the grid on one side to the top edge on the other', on_curve(sg_, goal_.poly) and sg_[0]['a'][1] == sg_[-1]['b'][1] == gy_[1] and f['grid']['x'][0] <= sg_[0]['a'][0] < v_[0] < sg_[-1]['b'][0] <= f['grid']['x'][1]
   and same_curve(eq_poly(formulas(q['options'][q['correct']])[0]), goal_.poly) and abs(min(pt[1] for s_ in sg_ for pt in (s_['a'], s_['b'])) - float(v_[1])) < 1e-9, (sg_[0], sg_[-1]))
ok('figure p5: the vertex and the point of the question are marked, without labels', is_list(dots(f), [v_, p_]) and lab_ == [] and f['sides'] == [] and goal_.poly.subs({X_: p_[0], Y_: p_[1]}) == 0)
ok('figure p5: the alt text gives the vertex and the two crossings', is_list(alt_points('p5'), [v_]) and alt_numbers('p5') == sorted(roots_) and 'opens upward' in f['alt'] and 'crosses the x-axis at −3 and at 1' in f['alt'], (alt_points('p5'), alt_numbers('p5'), roots_))

# challenge 2: a circle that touches the x-axis
f, lab_, sg_ = read_plane('c2'); q = C[1]; c_ = points_in(q['stem'])[0]; r_ = sp.Integer(f['circles'][0]['r'])
ok('figure c2: one circle with its center marked and labeled at the point of the question; its top touches the x-axis and the radius is not labeled', len(f['circles']) == 1 and same(P2(f['circles'][0]['c']), c_) and is_list(dots(f), [c_])
   and [(l_[0], tuple(l_[1])) for l_ in lab_] == [(None, (5, -3))] and c_[1] + r_ == 0 and r_ == 3 and sg_ == [] and f['sides'] == [], (f['circles'], lab_))
ok('figure c2: the whole circle is inside the grid', f['grid']['x'][0] <= c_[0] - r_ and c_[0] + r_ <= f['grid']['x'][1] and f['grid']['y'][0] <= c_[1] - r_)
ok('figure c2: the alt text gives the center and says that the circle touches the x-axis', is_list(alt_points('c2'), [c_]) and alt_numbers('c2') == [] and 'a circle below the x-axis' in f['alt'] and 'touches the x-axis at one point' in f['alt'], f['alt'])

# challenge 3: three corners of a rectangle
f, lab_, sg_ = read_plane('c3'); q = C[2]; A_, B_, C_ = points_in(q['stem']); D_ = sp.Tuple(A_[0], C_[1]); tile_ = [pl for pl in f['polys'] if pl.get('cls') == 'tile']
ok('figure c3: a rectangle with three corners marked and labeled at the points of the question; the fourth corner has no label and no circle is drawn', len(tile_) == 1 and is_list([P2(p) for p in tile_[0]['pts']], [A_, B_, C_, D_])
   and is_list(dots(f), [A_, B_, C_]) and [(l_[0], tuple(l_[1])) for l_ in lab_] == [(None, (1, 2)), (None, (7, 2)), (None, (7, 10))] and f['circles'] == [] and sg_ == [], (tile_, lab_))
ok('figure c3: the four corners are right angles', all((p_[0] - q_[0]) * (r_[0] - q_[0]) + (p_[1] - q_[1]) * (r_[1] - q_[1]) == 0 for p_, q_, r_ in ((A_, B_, C_), (B_, C_, D_), (C_, D_, A_), (D_, A_, B_))))
ok('figure c3: the alt text gives the three corners', is_list(alt_points('c3'), [A_, B_, C_]) and alt_numbers('c3') == [], alt_points('c3'))

# ───────────────────────── 10. every figure: layout ─────────────────────────
OVERLAP_OK = {}
LINES_OK = {}
for name, f in FG.items():
    check_geo_figure(name, f, overlap_ok=OVERLAP_OK.get(name, ()))
    check_lines_clear_of_text(name, f, skip=LINES_OK.get(name, ()))
    ok('figure %s: the alt text says that the figure is a coordinate grid' % name, f['alt'].startswith('a coordinate grid'), f['alt'][:40])
    ok('figure %s: the alt text names each kind of curve that is drawn, and no other' % name, ('circle' in f['alt']) == bool(f['circles']) and ('parabola' in f['alt']) == (name in ('r_parab', 'p5')) and ('ellipse' in f['alt']) == (name == 'r_ellipse'), f['alt'])
    ok('figure %s: the alt text says that a region is shaded when one is, and only then' % name, ('shaded' in f['alt']) == any(pl.get('cls') == 'shade' for pl in f['polys']) == (name in ('r_lines', 's9')), f['alt'])
ok('16 figures', len(FG) == 16 and list(FG) == ['r_dist', 'r_mid', 'r_circle', 'r_refl', 'r_parab', 'r_ellipse', 'r_rot', 'r_lines', 's1', 's4', 's8', 's9', 'f_b4', 'p5', 'c2', 'c3'], list(FG))
ok('figures with a question: the figure named in the data is the figure used', [s.get('fig') for s in S] == ['s1', None, None, 's4', None, None, None, 's8', 's9'] and [q.get('fig') for q in G] == [None, None, None, None, 'p5', None, None, None, None, None, None]
   and [q.get('fig') for q in C] == [None, 'c2', 'c3', None, None, None] and [(si, ii) for si, sec in enumerate(FL) for ii, it in enumerate(sec['items']) if it.get('fig')] == [(1, 3)])
ok('rules page figures, in order', re.findall(r'data-fig="(\w+)"', RU) == ['r_dist', 'r_mid', 'r_circle', 'r_refl', 'r_parab', 'r_ellipse', 'r_rot', 'r_lines'])

# ───────────────────────── 11. equations, formulas left to reading ─────────────────────────
# Every equation with a letter must hold for the values that this script found on its own for that letter (FOUND, filled in above):
# one list of cases for each place, and an equation must hold in one of them. An equation in x and y holds at a point of the
# curve that this script built, a point with no special position, so only the same curve passes.
KNOWN = FOUND
FOUND_AT = ['rule 1 ex F', 'rule 3', 'rule 3 ex A', 'rule 3 ex B', 'rule 3 ex C', 'rule 3 ex D', 'rule 3 ex E', 'rule 3 ex F', 'rule 4', 'rule 4 ex C', 'rule 4 ex D', 'rule 4 ex F', 'rule 5', 'rule 5 ex A', 'rule 5 ex B', 'rule 5 ex C',
            'rule 5 ex D', 'rule 5 ex E', 'rule 5 ex F', 'rule 6', 'rule 6 ex B', 'rule 6 ex C', 'rule 6 ex D', 'rule 6 ex E', 'rule 7', 'rule 7 ex A', 'rule 7 ex C', 'rule 7 ex D', 'rule 7 ex E', 'rule 9 ex A', 'rule 9 ex B', 'rule 9 ex C', 'rule 9 ex D', 'rule 9 ex E', 'mistake 3', 'mistake 4', 'mistake 6', 'mistake 7', 'mistake 9',
            'step 3 rule', 'step 3 sol', 'step 3 quick check', 'step 5 prob', 'step 5 rule', 'step 5 sol', 'step 5 trap', 'step 5 quick check', 'step 6 prob', 'step 6 sol', 'step 7 prob', 'step 7 rule', 'step 7 sol', 'step 7 quick check', 'step 8 trap', 'step 9 prob', 'step 9 sol', 'step 9 quick check',
            'skill A4', 'skill B1', 'skill B2', 'skill B4', 'skill C3', 'skill D1', 'skill D2', 'skill D3', 'skill D4', 'skill E1', 'skill E2', 'skill E3', 'skill E4', 'skill F1', 'skill F2', 'skill F3', 'skill F4', 'practice 3', 'practice 5', 'practice 6', 'practice 7', 'practice 8', 'practice 9',
            'practice 10', 'practice 11', 'challenge 1', 'challenge 2', 'challenge 3', 'challenge 4', 'challenge 5', 'exit 2']
ok('each place that prints an equation with a letter has a curve or a value found by this script', sorted(FOUND) == sorted(FOUND_AT), sorted(set(FOUND) ^ set(FOUND_AT)))
ok('the mistakes that the sheet shows as equations: one common mistake and two notes on the worked examples', sorted(lb_ for lb_, _ in EXPECTED_LEFT) == ['mistake 7', 'step 3 trap', 'step 6 trap'], EXPECTED_LEFT)
EXPECTED_SKIPPED = []
left_ = settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES)
if '--lists' in sys.argv:
    print('LEFT'); [print('   ', x_) for x_ in left_]
    print('SKIPPED'); [print('   ', x_) for x_ in SKIPPED]
    print('NAMED'); [print('   ', x_[:3]) for x_ in NAMED]
    print('FOUND'); print('   ', sorted(FOUND))
    print('PROMPTS'); [print('   ', x_) for x_ in PROMPTS]
ok('one question ends with an equals sign and waits for its answer', PROMPTS == [('step 7 quick check', 'x =')], PROMPTS)

EXPECT = dict(rules=9, starred=5, mistakes=9, keys=('CADCBDBBACB', 'BDCCBA', 'BAC'), skill_typed=23, skill_mc=1)


# ───────────────────────── structure, figures in use, repeated data, wording ─────────────────────────
n_ess = len(re.findall(r'<div class="ref-rule ess"', RU)); n_cases = len(re.findall(r'<div class="ref-case"', RU))
ok('%d rules, %d starred, %d common mistakes' % (EXPECT['rules'], EXPECT['starred'], EXPECT['mistakes']), (N_RULES, n_ess, n_cases) == (EXPECT['rules'], EXPECT['starred'], EXPECT['mistakes']), (N_RULES, n_ess, n_cases))
ok('starred rules come first', [m_.group(1) for m_ in re.finditer(r'<div class="ref-rule( ess)?">', RU)] == [' ess'] * n_ess + [None] * (N_RULES - n_ess))
names_ = re.findall(r'Rule (\d+)</span><span class="rname">(.*?)</span>', RU)
ok('rules are numbered in order', [int(n_) for n_, _ in names_] == list(range(1, N_RULES + 1)), names_)
ok('common mistakes are numbered in order', [int(k_) for k_ in re.findall(r'Common mistake (\d+)</span>', RU)] == list(range(1, n_cases + 1)))
ok('one worked step for each rule, named after it, starred the same way', len(S) == N_RULES and all(s['name'] == 'Rule %d: %s' % (k + 1, names_[k][1]) for k, s in enumerate(S))
   and [s['ess'] for s in S] == [True] * n_ess + [False] * (N_RULES - n_ess) and B.LAST_STARRED_STEP_INDEX == n_ess - 1,
   [(s['name'], names_[k][1]) for k, s in enumerate(S) if s['name'] != 'Rule %d: %s' % (k + 1, names_[k][1])])
ok('11 practice questions, 6 challenge questions, 3 exit questions, 6 Skill Practice sections of 4', (len(G), len(C), len(E)) == (11, 6, 3) and [len(sec['items']) for sec in FL] == [4] * 6)
keys_ = (''.join('ABCD'[q['correct']] for q in G), ''.join('ABCD'[q['correct']] for q in C), ''.join('ABCD'[q['correct']] for q in E))
ok('answer keys %s' % (EXPECT['keys'],), keys_ == tuple(EXPECT['keys']), keys_)
for nm_, key_ in zip(('practice', 'challenge'), keys_[:2]):
    ok('%s key uses each letter and no letter more than %d times' % (nm_, 4 if nm_ == 'practice' else 3), set(key_) == set('ABCD') and max(key_.count(c_) for c_ in 'ABCD') <= (4 if nm_ == 'practice' else 3), key_)
    ok('%s key has no run of three equal letters' % nm_, not re.search(r'(.)\1\1', key_), key_)
ok('practice difficulty rises and the starred questions come first', [q['ess'] for q in G] == sorted([q['ess'] for q in G], reverse=True) and [q['ess'] for q in C] == sorted([q['ess'] for q in C], reverse=True))
ok('every practice and challenge question is multiple choice with four choices', all(q['type'] == 'mc' and len(q['options']) == 4 for q in G + C) and all(len(q['opts']) == 4 for q in E))
ok('quick checks: %d typed' % EXPECT.get('micro_typed', len(S)), sum('accept' in s['micro'] for s in S) == EXPECT.get('micro_typed', len(S)))
ok('Skill Practice: %d typed answers and %d multiple choice' % (EXPECT['skill_typed'], EXPECT['skill_mc']),
   sum('accept' in it for sec in FL for it in sec['items']) == EXPECT['skill_typed'] and sum(bool(it.get('mc')) for sec in FL for it in sec['items']) == EXPECT['skill_mc'])

used = set(re.findall(r'data-fig="(\w+)"', RU)) | {s['fig'] for s in S if s.get('fig')} | {it['fig'] for sec in FL for it in sec['items'] if it.get('fig')} \
    | {q['fig'] for q in G + C if q.get('fig')}
ok('every figure is used and every reference exists', used == set(FG), (used ^ set(FG)))
for name, f in FG.items():
    ok('figure %s has alt text' % name, len(f.get('alt', '')) > 30)
    ok('figure %s fits a phone without shrinking below 85 percent' % name, f['w'] <= 392, f['w'])
    ok('figure %s: alt text has no quote mark or angle bracket' % name, not re.search(r'["<>&]', f.get('alt', '')))
for k, s in enumerate(S, 1):
    if s.get('fig'):
        ok('step %d: the problem points to its figure' % k, 'above' in s['prob'])
for name, qs in (('practice', G), ('challenge', C)):
    for k, q in enumerate(qs, 1):
        if q.get('fig'):
            ok('%s %d: the question points to its figure' % (name, k), 'above' in q['stem'] or 'shown' in q['stem'])
        if '<table' in q['stem']:
            ok('%s %d: the question points to its table' % (name, k), 'table' in q['stem'])

every = [RU] + [s[k] for s in S for k in ('name', 'rule', 'say', 'prob', 'sol', 'trap')] + [s['micro']['q'] + ' ' + s['micro']['exp'] for s in S] \
    + [it['q'] + ' ' + it['exp'] for sec in FL for it in sec['items']] + [q['stem'] + ' ' + q['sol'] + ' ' + q['trap'] for q in G + C] + [q['q'] + ' ' + q['exp'] for q in E] \
    + [o for q in G + C for o in q['options']] + [o for q in E for o in q['opts']] + [o for sec in FL for it in sec['items'] for o in it.get('opts', [])] \
    + [o for s in S for o in s['micro'].get('opts', [])] + [B.PAGE[k] for k in ('main_idea', 'note3', 'ask', 'calc', 'second_ideas', 'shape', 'next_time')] + list(B.PAGE['links'])
for k, s in enumerate(every):
    plain_ = s.replace(r'\$', '')
    ok('text %d: dollar signs are paired' % k, plain_.count('$') % 2 == 0, s[:80])
    ok('text %d: braces are balanced' % k, s.count('{') == s.count('}'), s[:80])
    ok('text %d: \\left and \\right are paired' % k, s.count(r'\left') == s.count(r'\right'), s[:80])
    ok('text %d: no em dash, no exclamation point' % k, chr(8212) not in s and '!' not in re.sub(B.FORMULA, '', s), s[:80])
    ok('text %d: no control character (a TeX command written without a raw string)' % k,
       re.search(r'[\x00-\x09\x0b-\x1f]' if k == 0 else r'[\x00-\x1f]', s) is None and not any(re.search(r'[\x00-\x1f]', m_) for m_ in formulas(s)), repr(s[:80]))
    for m_ in formulas(s):
        bare = re.sub(r'\\text\{[^}]*\}', ' ', m_)
        bare = re.sub(r'\\[a-zA-Z]+', ' ', bare)
        bare = re.sub(r'\b[A-Z]{2,5}\b', ' ', bare)                         # AB, ABC, DBCE: the name of a segment, an angle, a triangle or a quadrilateral
        ok('text %d: no TeX command is missing its backslash in %s' % (k, m_[:40]), re.search(r'[a-zA-Z]{3,}', bare) is None, bare)
        ok('text %d: parentheses are balanced in %s' % (k, m_[:40]), m_.count('(') == m_.count(')') and m_.count('[') == m_.count(']'), m_)
    ok('text %d: no bare ampersand in running text' % k, re.search(r'&(?!amp;|nbsp;|#\d+;|lt;|gt;|bull;)', s) is None, s[:80])
    # the nw() wrapper keeps a formula with its punctuation; it must wrap whole formulas only
    s0 = re.sub(r'<span class="nw">(.*?)</span>', r'\1', s)
    wrapped = B.nw(s0)
    ok('text %d: every formula kept with its punctuation is a whole formula' % k,
       all(w_ in formulas(s0) for w_ in re.findall(r'<span class="nw">\$((?:\\.|[^$\\])+)\$[.,;:?]</span>', wrapped)) and re.sub(r'<span class="nw">(.*?)</span>', r'\1', wrapped) == s0, s[:80])
    ok('text %d: no doubled word or doubled space' % k, re.search(r'\b(the|a|an|of|is|to|and|in|that|for)\s+\1\b', re.sub(r'<[^>]+>', ' ', s)) is None and '  ' not in re.sub(r'<[^>]+>', '', s),
       (re.search(r'\b(the|a|an|of|is|to|and|in|that|for)\s+\1\b', re.sub(r'<[^>]+>', ' ', s)) or re.search(r'.{20}  .{20}', re.sub(r'<[^>]+>', '', s)) or [''])[0])

# no question setup is used twice: the whole wording of each question, and the numbers in it
setups = [('step %d' % (k + 1), x_['prob']) for k, x_ in enumerate(S)] + [('step %d quick check' % (k + 1), x_['micro']['q']) for k, x_ in enumerate(S)] \
    + [('skill %s%d' % (SEC[si], ii + 1), it['q']) for si, sec in enumerate(FL) for ii, it in enumerate(sec['items'])] \
    + [('practice %d' % (k + 1), q['stem']) for k, q in enumerate(G)] + [('challenge %d' % (k + 1), q['stem']) for k, q in enumerate(C)] \
    + [('exit %d' % (k + 1), q['q']) for k, q in enumerate(E)]
ok('%d questions on the sheet' % len(setups), len(setups) == len(S) * 2 + 24 + 11 + 6 + 3, len(setups))
seen_q = {}
for label, s in setups:
    key = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s)).strip()
    ok('%s is not a copy of %s' % (label, seen_q.get(key)), key not in seen_q)
    seen_q[key] = label
    sig = tuple(str(v) for v in nums(s))
    if len(sig) >= 3:
        ok('%s does not reuse the numbers of %s' % (label, seen_q.get(sig)), sig not in seen_q or label in EXPECT.get('same_numbers', ()), sig)
        seen_q.setdefault(sig, label)
seen_f = {}
for label, s in setups:
    for f_ in set(f_ for f_ in formulas(s) if re.search(r'\d', f_) and len(f_) > 6 and '=' in f_ or len(f_) > 14 and re.search(r'\d', f_)):
        if f_ in EXPECT.get('shared_formulas', ()):                      # the name of a kind of figure, such as a 30-60-90 triangle
            continue
        ok('question data used twice: %s in %s and %s' % (f_, seen_f.get(f_), label), f_ not in seen_f or seen_f[f_] == label)
        seen_f.setdefault(f_, label)
# worked examples on the rules page are not reused as questions
rule_formulas = {f_ for f_ in formulas(re.sub(r'</?span[^>]*>', '', RU)) if re.search(r'\d', f_) and len(f_) > 8 and '=' in f_}
for label, s in setups:
    for f_ in formulas(s):
        if re.search(r'\d', f_) and len(f_) > 8 and '=' in f_:
            ok('%s does not repeat a line from the rules page: %s' % (label, f_), f_ not in rule_formulas)
# typed answers print a readable key in the tutor report
for label, acc in [('step %d' % (k + 1), s['micro'].get('accept')) for k, s in enumerate(S)] + [('skill', it.get('accept')) for sec in FL for it in sec['items']]:
    if acc:
        ok('%s: the key %s is a plain number' % (label, acc[0]), re.match(r'^-?\d+(\.\d+)?(/\d+)?$', acc[0]) is not None)
        ok('%s: no listed form is given twice' % label, len(set(acc)) == len(acc), acc)
# every question has a full solution and a takeaway
for label, q in [('practice %d' % (k + 1), q) for k, q in enumerate(G)] + [('challenge %d' % (k + 1), q) for k, q in enumerate(C)]:
    ok('%s: the solution starts with the givens' % label, q['sol'].startswith('<strong>Given:</strong>'), q['sol'][:60])
    ok('%s: the note names the other choices' % label, len(re.findall(r'[Cc]hoices? [A-D]', q['trap'])) >= 2 or 'gives' in q['trap'], q['trap'][:80])
    letters_ = set(re.findall(r'[Cc]hoices? ([A-D])(?: and ([A-D]))?', q['trap']))
    named_ = {x_ for pair in letters_ for x_ in pair if x_}
    ok('%s: the note does not call the keyed choice a mistake' % label, 'ABCD'[q['correct']] not in named_, (named_, 'ABCD'[q['correct']]))
for k, s in enumerate(S, 1):
    ok('step %d: the solution starts with the givens' % k, s['sol'].startswith('<strong>Given:</strong>'), s['sol'][:60])

# ───────────────────────── report ─────────────────────────
if '-v' in sys.argv:
    print('\nEqualities checked (%d):' % len(CHECKED))
    for label, f_ in CHECKED: print('  ', label, '|', f_)
    print('\nNamed values checked (%d):' % len(NAMED))
    for label, nm_, obj_, f_ in NAMED: print('  ', label, '|', nm_, '=', obj_)
print('\nQuestion prompts that end with an equals sign (%d): checked through their answer keys.' % len(PROMPTS))
print('Formulas left to reading (%d listed patterns and mistakes shown on purpose, %d written in words or symbols).' % (len(EXPECTED_LEFT), len(EXPECTED_SKIPPED)))
print('Answer keys: practice', keys_[0], '| challenge', keys_[1], '| exit', keys_[2])
print('%d checks, %d equalities recomputed from the page text, %d named values, %d failed' % (N[0], len(CHECKED), len(NAMED), len(FAIL)))
if FAIL:
    for f_ in FAIL: print('  FAILED:', f_)
    sys.exit(1)
print('%d checks passed' % N[0])
