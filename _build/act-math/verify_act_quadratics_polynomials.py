#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Quadratics and Polynomials, and reads every figure back from its drawing.

Usage:
    python3 verify_act_quadratics_polynomials.py        (add -v to list every equality that was recomputed)

It imports build_act_quadratics_polynomials.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy;
  2. every formula against what this script works out on its own from the expression or equation that the question
     prints: a product is multiplied out, a factoring is multiplied back and tested for factors that still factor,
     an equation is solved and its whole solution set compared, a discriminant, a vertex and a greatest or least value
     are found from the coefficients, a rational expression is cancelled, and an inequality is solved as a set of numbers;
  3. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  4. every typed answer, through a Python copy of the sheet's grader;
  5. the 8 figures, read back from the coordinates that are drawn: the grid lines and the numbers along the axes,
     each parabola on its equation, a line that crosses a parabola on its own equation, each labeled point where its label says, and each number line with its marks,
     its end circles and its thick segment where the inequality puts them;
  6. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_quadratics_polynomials as B

LETTER_NAMES = 'xyabckrsthw'                                # letters that stand for numbers on this sheet
NAME_SIDES = []
NOTATION = []
PRE = [(r'(?<![A-Za-z\\])%s(?![A-Za-z])' % two, '%s*%s' % tuple(two)) for two in ('ab', 'ac', 'ax', 'bx', 'kx')]   # two letters side by side are a product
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
# ───────────────────────── 2. algebra: the tools ─────────────────────────
def plain(text):
    return re.sub(r'</?span[^>]*>', '', text)


def says(label, text, *phrases):
    """The text prints each phrase. A long line that the sheet prints in two or three pieces for a phone is read as one."""
    raw = plain(text); one = joined(raw)
    for p in phrases:
        ok('%s: prints %s' % (label, p), p in raw or p in one, p)


# The formula reader of the core gives every letter a positive value, which suits lengths. Here a letter can be any real
# number (|x + 4| is not x + 4), so the tools below read formulas with letters that have no sign.
U = {c: sp.Symbol('u_' + c, real=True) for c in LETTER_NAMES}
TO_LETTERS = {U[c]: LETTERS[c] for c in LETTER_NAMES}
X_, Y_, T_, H_, W_, K_ = (U[c] for c in 'xythwk')
OO = sp.oo


def obj(tex, where=None):
    """One side of a formula as an expression in letters without a sign; `where` gives values to some of the letters."""
    env = dict(U)
    env.update(where or {})
    return to_obj(tex, env)


def is_plain(f):
    return re.fullmatch(r'-?\d+(?:\.\d+)?', f.replace('{,}', '').replace(r'\$', '')) is not None


def forms(text):
    """The formulas of a piece of text that say something: every formula that is not a plain number or a single letter, in order."""
    return [f_ for f_ in formulas(joined(plain(text))) if not is_plain(f_) and not re.fullmatch(r'[a-z]', f_.strip())]


def sides_of(f):
    return [s_.strip() for s_ in split_top(f)]


def rsolve(expr, letter):
    """The real values of a letter that make an expression zero. A value that makes a denominator zero is not a solution."""
    return [sp.nsimplify(v) for v in sp.solve(sp.together(expr), U[letter])]


def set_same(got, want):
    got, want = list(got), list(want)
    return len(got) == len(want) and all(sum(1 for g_ in got if same(g_, w_)) == 1 for w_ in want)


def irreducibles(e):
    """How many factors a polynomial has once it is factored completely, counting a repeated factor each time."""
    return sum(m_ for _, m_ in sp.factor_list(e)[1])


def is_factored(e):
    """A product in which no factor factors any further (a number in front does not count as a factor)."""
    n_ = 0
    for a_ in sp.Mul.make_args(e):
        if a_.is_number:
            continue
        base, power = a_.as_base_exp()
        if not (power.is_Integer and power >= 1) or irreducibles(base) != 1:
            return False
        n_ += power
    return n_ >= 1


FOUND = {}                                                    # the values this script finds for the letters of each piece, as one list of cases per piece
NAMED_VALUES = {}
EXPECTED_LEFT = []                                            # equations that the sheet shows as mistakes, or that have no solution
EXPECTED_SKIPPED = []                                         # formulas with a plus-or-minus sign, which this script reads on its own


def found(label, **env):
    FOUND.setdefault(label, []).append({k_: (sp.sympify(v).subs(TO_LETTERS) if isinstance(v, sp.Basic) else v) for k_, v in env.items()})


# ───────────────────────── the pieces of text on the sheet ─────────────────────────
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


TAGS = {n: re.findall(r'<span class="exlab">Example (\w)</span>', rule_text(n)) for n in range(1, N_RULES + 1)}
PIECES = {'rules intro': RU[:RU.index('Rule 1</span>')]}
CORE = {}                                                     # the label under which the first part of this script filed the formulas of each piece
for n_ in range(1, N_RULES + 1):
    PIECES['rule %d' % n_] = top_of(n_)
    for tag_ in TAGS[n_]:
        PIECES['rule %d ex %s' % (n_, tag_)] = ex_only(n_, tag_)
    PIECES['rule %d note' % n_] = note_of(n_); CORE['rule %d note' % n_] = 'rule %d ex %s' % (n_, TAGS[n_][-1])
k_ = 1
while 'Common mistake %d</span>' % k_ in RU:
    PIECES['mistake %d' % k_] = mistake_text(k_); k_ += 1
N_MISTAKES = k_ - 1
for k_, s_ in enumerate(S, 1):
    for key_ in ('rule', 'say', 'prob', 'sol', 'trap'):
        PIECES['step %d %s' % (k_, key_)] = s_[key_]
    PIECES['step %d quick check q' % k_] = s_['micro']['q']; PIECES['step %d quick check exp' % k_] = s_['micro']['exp']
    CORE['step %d quick check q' % k_] = CORE['step %d quick check exp' % k_] = 'step %d quick check' % k_
for si_, sec_ in enumerate(FL):
    for ii_, it_ in enumerate(sec_['items'], 1):
        lb_ = 'skill %s%d' % (SEC[si_], ii_)
        PIECES[lb_ + ' q'] = it_['q']; PIECES[lb_ + ' exp'] = it_['exp']; CORE[lb_ + ' q'] = CORE[lb_ + ' exp'] = lb_
for nm_, qs_ in (('practice', G), ('challenge', C)):
    for k_, q_ in enumerate(qs_, 1):
        lb_ = '%s %d' % (nm_, k_)
        PIECES[lb_ + ' stem'] = q_['stem']; PIECES[lb_ + ' sol'] = q_['sol']; PIECES[lb_ + ' trap'] = q_['trap']; CORE[lb_ + ' stem'] = CORE[lb_ + ' sol'] = lb_
for k_, q_ in enumerate(E, 1):
    PIECES['exit %d q' % k_] = q_['q']; PIECES['exit %d exp' % k_] = q_['exp']; CORE['exit %d q' % k_] = CORE['exit %d exp' % k_] = 'exit %d' % k_


def core(label):
    return CORE.get(label, label)


# ───────────────────────── what a formula says ─────────────────────────
class Is(object):
    """An expression, or a chain of equal expressions: every side is the value that this script worked out. With
    factored=True the last side must also be a product whose factors do not factor further; with factored=False it must not be."""
    def __init__(self, value, factored=None, sides=None):
        self.value, self.factored, self.sides = value, factored, sides

    def check(self, label, f):
        objs = [obj(s_) for s_ in sides_of(f)]
        ok('%s: %s is %s' % (label, f, self.value), all(same(o, self.value) for o in objs), [str(o) for o in objs])
        if self.sides is not None:
            ok('%s: %s has %d sides' % (label, f, self.sides), len(objs) == self.sides, len(objs))
        if self.factored is not None:
            ok('%s: the last side of %s is %s' % (label, f, 'factored completely' if self.factored else 'not factored completely yet'), is_factored(objs[-1]) == self.factored, objs[-1])


class Eq(object):
    """An equation in one letter: its real solutions are exactly these. `where` gives the values of the other letters.
    left=True marks an equation that the sheet shows as a mistake or as an equation with no solution."""
    def __init__(self, letter, sols, where=None, left=False):
        self.letter, self.sols, self.where, self.left = letter, [sp.sympify(v) for v in sols], dict(where or {}), left

    def check(self, label, f):
        ss = sides_of(f); sym = U[self.letter]; n_eq = 0
        ok('%s: %s is an equation' % (label, f), len(ss) >= 2 and all(ss), ss)
        objs = [obj(s_, self.where) for s_ in ss]
        for a_, b_ in zip(objs, objs[1:]):
            d_ = sp.simplify(sp.together(a_ - b_))
            if sym not in d_.free_symbols:
                ok('%s: the sides of %s without %s agree' % (label, f, self.letter), same(a_, b_) and not (a_ - b_).free_symbols - {sym}, (a_, b_))
                continue
            n_eq += 1
            got = rsolve(a_ - b_, self.letter)
            ok('%s: the solutions of %s for %s are %s' % (label, f, self.letter, self.sols), set_same(got, self.sols), got)
        ok('%s: %s has the letter %s in it' % (label, f, self.letter), n_eq >= 1, objs)
        if self.left:
            EXPECTED_LEFT.append((core(label), f))
        elif self.sols:
            for v in self.sols:
                found(core(label), **dict(self.where, **{self.letter: v}))
        else:                                                  # no real solution: the equation is true for its complex solutions
            z_ = sp.Symbol('z')
            for v in sp.solve((objs[0] - objs[-1]).subs(sym, z_), z_):
                found(core(label), **dict(self.where, **{self.letter: v}))


REL = [(r'\leq', sp.Le), (r'\geq', sp.Ge), (r'\lt', sp.Lt), (r'\gt', sp.Gt)]


def ineq_set(f, letter, where=None):
    """The set of real numbers that an inequality describes: x < 3, or -3 < x < 7 (both parts must hold)."""
    parts = re.split(r'(\\leq|\\geq|\\lt|\\gt)', f)
    if len(parts) < 3:
        raise Skip('not an inequality: ' + f)
    objs = [obj(p_, where) for p_ in parts[0::2]]
    out = sp.S.Reals
    for k_, op_ in enumerate(parts[1::2]):
        rel = dict(REL)[op_](objs[k_], objs[k_ + 1])
        out = out.intersect(sp.S.Reals if rel == sp.true else sp.S.EmptySet if rel == sp.false else sp.solveset(rel, U[letter], sp.S.Reals))
    return out


def below(v, closed=False):
    return sp.Interval(-OO, v, True, not closed)


def above(v, closed=False):
    return sp.Interval(v, OO, not closed, True)


def between(a, b, closed=False):
    return sp.Interval(a, b, not closed, not closed)


class Ineq(object):
    """An inequality in one letter: the numbers that satisfy it are exactly this set."""
    def __init__(self, letter, sols, where=None):
        self.letter, self.sols, self.where = letter, sols, where

    def check(self, label, f):
        got = ineq_set(f, self.letter, self.where)
        ok('%s: the numbers that satisfy %s are %s' % (label, f, self.sols), got == self.sols, got)


class PM(object):
    """An expression with a plus-or-minus sign, or an equation that gives a letter as one: its two values are these."""
    def __init__(self, plus, minus, letter=None, where=None):
        self.plus, self.minus, self.letter, self.where = plus, minus, letter, where

    def check(self, label, f):
        ss = sides_of(f)
        if self.letter:
            ok('%s: %s gives %s' % (label, f, self.letter), len(ss) >= 2 and ss[0] == self.letter, ss)
            ss = ss[1:]
        ok('%s: %s has a plus-or-minus sign on every side' % (label, f), bool(ss) and all(r'\pm' in s_ for s_ in ss), ss)
        for s_ in ss:
            p_, m_ = obj(s_.replace(r'\pm', '+'), self.where), obj(s_.replace(r'\pm', '-'), self.where)
            ok('%s: the two values of %s are %s and %s' % (label, s_, self.plus, self.minus), same(p_, self.plus) and same(m_, self.minus), (p_, m_))
        if '=' in f:
            EXPECTED_SKIPPED.append((core(label), f))


class Holds(object):
    """A formula that is true once these letters have these values, whatever the other letters are:
    y = (x + 2)(x - 3) with y set to the product that this script built."""
    def __init__(self, **env):
        self.env = env

    def check(self, label, f):
        ss = sides_of(f)
        objs = [obj(s_, self.env) for s_ in ss]; bare = [obj(s_) for s_ in ss]
        ok('%s: %s holds with %s' % (label, f, self.env), len(objs) >= 2 and all(same(a_, b_) for a_, b_ in zip(objs, objs[1:])), [str(o) for o in objs])
        ok('%s: %s uses the letters %s' % (label, f, sorted(self.env)), all(any(U[c_] in o.free_symbols for o in bare) for c_ in self.env), bare)
        found(core(label), **self.env)


PINNED = {}


def piece(label, numbers, *meanings):
    """One piece of text: the plain numbers it prints, in order, and what each of its other formulas says, in order."""
    text = PIECES[label]
    n_ = nums(text); fs = forms(text)
    ok('%s: the plain numbers it prints, in order, are %s' % (label, list(numbers)), n_ == [F(str(v)) for v in numbers], n_)
    ok('%s: %d formula(s) besides the plain numbers and single letters' % (label, len(meanings)), len(fs) == len(meanings), fs)
    for f_, m_ in zip(fs, meanings):
        try:
            m_.check(label, f_)
        except Skip as e_:
            ok('%s: %s can be read' % (label, f_), False, e_.args)
    PINNED[label] = len(meanings)
    return [sp.nsimplify(v, rational=True) for v in numbers]


def first(label, k=0, where=None):
    """The k-th formula of a piece, as an expression."""
    return obj(forms(PIECES[label])[k], where)


def lhs(label, k=0, side=0, where=None):
    """One side of the k-th formula of a piece."""
    return obj(sides_of(forms(PIECES[label])[k])[side], where)


def zero_form(label, k=0, where=None):
    """The k-th formula of a piece is an equation: its first side minus its last side."""
    ss = sides_of(forms(PIECES[label])[k])
    return sp.expand(obj(ss[0], where) - obj(ss[-1], where))


def coeffs(p, letter='x', n=2):
    """The coefficients of a polynomial, highest power first."""
    return sp.Poly(sp.expand(p), U[letter]).all_coeffs() if n is None else ([0] * (n + 1) + sp.Poly(sp.expand(p), U[letter]).all_coeffs())[-(n + 1):]


def disc(p, letter='x'):
    a_, b_, c_ = coeffs(p, letter)
    return b_ ** 2 - 4 * a_ * c_


def vertex(p, letter='x'):
    """Where a quadratic turns, found as the point where its slope is zero, and its value there. Also whether it opens upward."""
    sym = U[letter]
    v_ = sp.solve(sp.diff(p, sym), sym)
    assert len(v_) == 1 and sp.degree(sp.expand(p), sym) == 2, p
    return v_[0], sp.expand(p).subs(sym, v_[0]), bool(sp.diff(p, sym, 2) > 0)


def zeros(p, letter='x'):
    return sorted(rsolve(p, letter))


def about(label, value, shown, places):
    """A decimal that the text gives for an exact value: it is that value, rounded, and it is printed."""
    approx(label, value, shown, places, plain(PIECES[label]).replace('{,}', ''))


def given(q):
    """The first sentence of a solution, which lists what is given."""
    return q['sol'][:q['sol'].index('<br>')]


def item(sec, k):
    return FL['ABCDEFG'.index(sec)]['items'][k - 1]


def tx(v):
    """A number the way the sheet prints it in a formula."""
    v = sp.nsimplify(v)
    return str(v) if v.is_Integer else ('%g' % float(v))


def par(v):
    """A number as it is printed after an operation sign: a negative number goes in parentheses."""
    return '(%s)' % tx(v) if v < 0 else tx(v)


# ───────────────────────── polynomials as the sheet prints them ─────────────────────────
def num_tex(v):
    """A whole number as the sheet prints it inside a formula: 1,000 is 1{,}000."""
    return ('{:,}'.format(int(v))).replace(',', '{,}')


def fmt_terms(terms, letter='x'):
    """Terms (coefficient, power), in the order given, as the sheet prints a polynomial: 2x^2 + 10x - 3x - 15."""
    out = ''
    for k, (c, n) in enumerate(terms):
        c = sp.nsimplify(c)
        assert c.is_Integer and c != 0, terms
        body = (num_tex(abs(c)) if (abs(c) != 1 or n == 0) else '') + ('' if n == 0 else letter if n == 1 else '%s^%d' % (letter, n))
        out += (('-' if c < 0 else '') if k == 0 else (' - ' if c < 0 else ' + ')) + body
    return out


def std_text(p, letter='x'):
    """A polynomial in standard form, as the sheet prints it: like terms combined, highest power first."""
    return fmt_terms([(c, m[0]) for m, c in sp.Poly(sp.expand(p), U[letter]).terms()], letter)


def terms_of(text, letter='x'):
    """The terms of a polynomial that is printed without parentheses, in the order printed, as (coefficient, power)."""
    parts = re.split(r' ([+-]) ', text.strip())
    seq = [(1, parts[0])] + [(1 if parts[i] == '+' else -1, parts[i + 1]) for i in range(1, len(parts), 2)]
    out = []
    for sg, t in seq:
        (m,), c = sp.Poly(sg * obj(t), U[letter]).terms()[0]
        out.append((c, m))
    return out


def groups(side):
    """The contents of each pair of parentheses in a side that is a product of sums."""
    return re.findall(r'\(([^()]*)\)', side)


def each_by_each(first, second, letter='x'):
    """Every term of the first polynomial times every term of the second, in the order that the multiplication is written out."""
    return [(c1 * c2, n1 + n2) for c1, n1 in terms_of(first, letter) for c2, n2 in terms_of(second, letter)]


def side_text(label, k=0, side=0):
    return sides_of(forms(PIECES[label])[k])[side]


class Std0(object):
    """An equation "polynomial = 0" whose left side is this polynomial, written in standard form."""
    def __init__(self, p, letter='x'):
        self.p, self.letter = sp.expand(p), letter

    def check(self, label, f):
        ss = sides_of(f)
        ok('%s: %s is %s = 0' % (label, f, std_text(self.p, self.letter)), ss == [std_text(self.p, self.letter), '0'], ss)
        Eq(self.letter, zeros(self.p, self.letter)).check(label, f)


class Fact0(object):
    """An equation "product = 0" whose left side is this polynomial, factored completely."""
    def __init__(self, p, letter='x'):
        self.p, self.letter = sp.expand(p), letter

    def check(self, label, f):
        ss = sides_of(f)
        ok('%s: %s has two sides and ends with 0' % (label, f), len(ss) == 2 and ss[1] == '0', ss)
        left = obj(ss[0])
        ok('%s: the left side of %s is %s, factored completely' % (label, f, self.p), same(left, self.p) and is_factored(left), left)
        Eq(self.letter, zeros(self.p, self.letter)).check(label, f)


def two_numbers(label, p, n4):
    """The four numbers of a factoring sentence: two numbers that multiply to (the product) and add to (the sum) are (m) and (n)."""
    a_, b_, c_ = coeffs(p)
    ok('%s: %s and %s multiply to %s and add to %s, the numbers that the polynomial calls for' % (label, n4[2], n4[3], n4[0], n4[1]),
       n4[2] * n4[3] == n4[0] == a_ * c_ and n4[2] + n4[3] == n4[1] == b_, (a_, b_, c_))
    if a_ == 1:
        ok('%s: the zeros of the polynomial are the opposites of the two numbers' % label, set_same(zeros(p), [-n4[2], -n4[3]]), zeros(p))


def disc_text(p):
    """The discriminant as the sheet writes it out: b^2 - 4 * a * c, with a negative number in parentheses."""
    a_, b_, c_ = coeffs(p)
    return r'%s^2 - 4 \cdot %s \cdot %s' % (par(b_), tx(a_), par(c_))


def pm_roots(p, letter='x'):
    """The two solutions of a quadratic equation, the one with the plus sign first, from sympy's own solver."""
    r_ = sp.solve(sp.expand(p).subs(U[letter], sp.Symbol('z')), sp.Symbol('z'))
    assert len(r_) == 2, r_
    return sorted(r_, key=lambda v: -sp.re(sp.N(v)) if all(sp.N(w).is_real for w in r_) else -sp.im(sp.N(v)))


# ───────────────────────── 3. the rules page ─────────────────────────
a_, b_, c_, k_, r_, s_ = (U[ch] for ch in 'abckrs')
piece('rules intro', [17, 20])
says('rules intro', PIECES['rules intro'], 'ACT lists its Algebra reporting category at $17$ to $20$ percent of the scored math questions', 'names polynomial relationships among the kinds of equations',
     'This sheet covers six skills', 'Four less common skills complete the list: rational expressions, absolute value equations and inequalities, a line that meets a parabola, and the remainder theorem')

# Rule 1: multiplying polynomials
piece('rule 1', [], Is(a_ * (b_ + c_), sides=2), Is((X_ + a_) * (X_ + b_), sides=2), Is((a_ + b_) * (a_ - b_), sides=2), Is((a_ + b_) ** 2, sides=2), Is((a_ - b_) ** 2, sides=2))
ok('rule 1: the rows of the formula box', list(frows(1)) == ['distribute', 'two binomials', 'difference of squares', 'square of a sum', 'square of a difference', 'subtracting'], list(frows(1)))
ok('rule 1: each row multiplies a product out', all(side_text('rule 1', k, 0).count('(') >= 1 and '(' not in side_text('rule 1', k, 1).replace('(a + b)x', '') for k in range(5)))
says('rule 1', PIECES['rule 1'], 'a minus sign in front of parentheses changes the sign of every term inside', 'first, outer, inner, last')


def multiplied(label, k=0):
    """A chain "product = each term by each term = standard form": the middle side is every term of the first factor times
    every term of the second, in order, and the last side is the product in standard form."""
    ss = sides_of(forms(PIECES[label])[k]); g_ = groups(ss[0])
    ok('%s: the first side is a product of two sums' % label, len(g_) == 2 and ss[0] == '(%s)(%s)' % tuple(g_), ss[0])
    p_ = obj(ss[0])
    ok('%s: the middle side is each term times each term, in order' % label, len(ss) == 3 and ss[1] == fmt_terms(each_by_each(*g_)), (ss[1], fmt_terms(each_by_each(*g_))))
    ok('%s: the last side is the product in standard form' % label, ss[-1] == std_text(p_), (ss[-1], std_text(p_)))
    return p_


p_ = lhs('rule 1 ex A'); piece('rule 1 ex A', [], Is(p_, sides=2), Is(3 * X_))
ok('rule 1 ex A: the product in standard form, and 3x is the factor in front', side_text('rule 1 ex A', 0, 1) == std_text(p_) and side_text('rule 1 ex A', 0, 0) == '3x(2x - 5)' and sp.expand(p_ / (3 * X_)) == 2 * X_ - 5)
p_ = multiplied('rule 1 ex B'); piece('rule 1 ex B', [], Is(p_, sides=3))
says('rule 1 ex B', PIECES['rule 1 ex B'], 'The four products are first, outer, inner and last, and the two middle products combine')
p_ = multiplied('rule 1 ex C'); piece('rule 1 ex C', [], Is(p_, sides=3))
p_ = lhs('rule 1 ex D'); n_ = piece('rule 1 ex D', [-6], Is(p_, sides=2))
ok('rule 1 ex D: (x - 6)^2 in standard form; the middle term is twice the product of x and -6', side_text('rule 1 ex D', 0, 0) == '(x - 6)^2' and side_text('rule 1 ex D', 0, 1) == std_text(p_) and coeffs(p_)[1] == 2 * n_[0] and same(p_, (X_ + n_[0]) ** 2))
p_ = lhs('rule 1 ex E'); g_ = groups(side_text('rule 1 ex E', 0, 0)); four_ = each_by_each(*g_)
piece('rule 1 ex E', [], Is(p_, sides=2), Is(four_[1][0] * X_), Is(four_[2][0] * X_))
ok('rule 1 ex E: a sum times a difference; the outer and inner products cancel, and the result is in standard form', len(g_) == 2 and four_[1][0] + four_[2][0] == 0 and four_[1][1] == four_[2][1] == 1 and side_text('rule 1 ex E', 0, 1) == std_text(p_), four_)
says('rule 1 ex E', PIECES['rule 1 ex E'], 'The outer and inner products, $%s$ and $%s$, cancel' % (fmt_terms([four_[1]]), fmt_terms([four_[2]])))
p_ = multiplied('rule 1 ex F'); piece('rule 1 ex F', [], Is(p_, sides=3))
ok('rule 1 ex F: two terms times three terms', [len(terms_of(g_)) for g_ in groups(side_text('rule 1 ex F', 0, 0))] == [2, 3])
says('rule 1 ex F', PIECES['rule 1 ex F'], 'Each of the two terms of the first factor multiplies all three terms of the second')
ss_ = sides_of(forms(PIECES['rule 1 ex G'])[0]); g_ = groups(ss_[0]); p_ = obj(ss_[0]); piece('rule 1 ex G', [], Is(p_, sides=3))
ok('rule 1 ex G: a difference of two polynomials; the middle side changes every sign of the second, and the last side is in standard form',
   ss_[0] == '(%s) - (%s)' % tuple(g_) and ss_[1] == fmt_terms(terms_of(g_[0]) + [(-c, n) for c, n in terms_of(g_[1])]) and ss_[2] == std_text(p_), ss_)
says('rule 1 ex G', PIECES['rule 1 ex G'], 'The minus sign changes all %s signs in the second polynomial' % {3: 'three'}[len(terms_of(g_[1]))])
piece('rule 1 note', [], Is(lhs('rule 1 ex D')), Is(lhs('rule 1 ex D')))
ok('rule 1 note: the square of Example D, written as a product of two equal factors', forms(PIECES['rule 1 note']) == ['(x - 6)^2', '(x - 6)(x - 6)'])
says('rule 1 note', PIECES['rule 1 note'], 'Squaring a binomial gives three terms, not two')
ok('rule 1 note: the square of a binomial has three terms', len(sp.Poly(sp.expand(lhs('rule 1 ex D')), X_).terms()) == 3)

# Rule 2: factoring
piece('rule 2', [], Is(X_ ** 2 + b_ * X_ + c_), Is(a_ ** 2 - b_ ** 2, True, 2), Is(a_ ** 2 + 2 * a_ * b_ + b_ ** 2, True, 2), Is(a_ ** 2 - 2 * a_ * b_ + b_ ** 2, True, 2), Is(a_ * X_ ** 2 + b_ * X_ + c_), Is(a_ * c_))
ok('rule 2: the rows of the formula box', list(frows(2)) == ['common factor first', 'trinomial', 'signs', 'difference of squares', 'perfect square', 'leading coefficient', 'check'], list(frows(2)))
m_, n2_ = sp.symbols('m n', real=True)
ok('rule 2: (x + m)(x + n) has a constant of mn and a middle coefficient of m + n', sp.Poly(sp.expand((X_ + m_) * (X_ + n2_)), X_).all_coeffs() == [1, m_ + n2_, m_ * n2_])
says('rule 2', PIECES['rule 2'], 'find two numbers that multiply to $c$ and add to $b$', 'when $c$ is positive, the two numbers have the same sign as $b$. When $c$ is negative, one is positive and one is negative',
     'find two numbers that multiply to $ac$ and add to $b$, split the middle term with them, and factor by grouping')
ok('rule 2: with a positive product the two numbers have the same sign, and with a negative product they have opposite signs',
   all((m * n > 0) == (m * (m + n) > 0 and n * (m + n) > 0) for m in range(-6, 7) for n in range(-6, 7) if m * n != 0 and (m * n > 0 or True) and (m * n < 0 or m + n != 0) and m * n > 0)
   and all((m > 0) != (n > 0) for m in range(-6, 7) for n in range(-6, 7) if m * n < 0))
p_ = lhs('rule 2 ex A'); piece('rule 2 ex A', [], Is(p_, True, 2), Is(sp.gcd_list(sp.expand(p_).as_ordered_terms())))
ok('rule 2 ex A: 3x is the greatest common factor', sp.gcd_list(sp.expand(p_).as_ordered_terms()) == 3 * X_ and side_text('rule 2 ex A', 0, 0) == std_text(p_))
for tag_, want_ in (('B', [30, 11, 5, 6]), ('C', [-24, -2, 4, -6])):
    lb_ = 'rule 2 ex ' + tag_; p_ = first(lb_); n_ = piece(lb_, want_, Is(p_), Is(p_, True, 2)); two_numbers(lb_, p_, n_)
    ok('%s: the polynomial is printed in standard form, twice' % lb_, forms(PIECES[lb_])[0] == std_text(p_) == side_text(lb_, 1, 0))
    says(lb_, PIECES[lb_], 'two numbers that multiply to $%s$ and add to $%s$ are $%s$ and $%s$' % tuple(n_))
p1_, p2_ = lhs('rule 2 ex D', 0), lhs('rule 2 ex D', 1); piece('rule 2 ex D', [], Is(p1_, True, 2), Is(p2_, True, 2))
ok('rule 2 ex D: each polynomial is a difference of two squares', all(coeffs(q_)[1] == 0 and coeffs(q_)[2] < 0 and sp.sqrt(coeffs(q_)[0]).is_Integer and sp.sqrt(-coeffs(q_)[2]).is_Integer for q_ in (p1_, p2_)) and not same(p1_, p2_))
p_ = lhs('rule 2 ex E'); n_ = piece('rule 2 ex E', [-8], Is(p_, True, 2))
ok('rule 2 ex E: a perfect square; the middle term is twice the product of x and -8', disc(p_) == 0 and same(p_, (X_ + n_[0]) ** 2) and coeffs(p_)[1] == 2 * n_[0] and side_text('rule 2 ex E', 0, 0) == std_text(p_))
p_ = first('rule 2 ex F'); a0_, b0_, c0_ = coeffs(p_)
n_ = piece('rule 2 ex F', [6, 7, 1, 6], Is(p_), Is(a_ * c_), Is(a0_ * c0_, sides=2), Is(p_, True, 3)); two_numbers('rule 2 ex F', p_, n_[0:1] + n_[1:])
ok('rule 2 ex F: the product ac is written out, and the middle term is split with the two numbers', forms(PIECES['rule 2 ex F'])[2] == r'%s \cdot %s = %s' % (a0_, c0_, a0_ * c0_)
   and side_text('rule 2 ex F', 3, 0) == fmt_terms([(a0_, 2), (n_[2], 1), (n_[3], 1), (c0_, 0)]), forms(PIECES['rule 2 ex F']))
ok('rule 2 ex F: the grouping side is a sum of two products with the same factor', side_text('rule 2 ex F', 3, 1) == 'x(2x + 1) + 3(2x + 1)' and same(obj('x(2x + 1)'), obj('2x^2 + x')) and same(obj('3(2x + 1)'), obj('6x + 3')))
p_ = lhs('rule 2 ex G'); n_ = piece('rule 2 ex G', [3], Is(p_, True, 3)); g0_ = sp.gcd_list(coeffs(p_))
ok('rule 2 ex G: the common factor is 3, and the middle side is 3 times the trinomial that is left', g0_ == n_[0] and side_text('rule 2 ex G', 0, 1) == '%s(%s)' % (g0_, std_text(p_ / g0_)) and side_text('rule 2 ex G', 0, 0) == std_text(p_), side_text('rule 2 ex G', 0, 1))
p_ = first('rule 2 note'); piece('rule 2 note', [], Is(p_))
ok('rule 2 note: a sum of two squares, with no real zeros', coeffs(p_)[1] == 0 and coeffs(p_)[2] > 0 and zeros(p_) == [] and irreducibles(p_) == 1, p_)

# Rule 3: solving by factoring
piece('rule 3', [0], Holds(a=0), Holds(a=0), Holds(b=0), Eq('x', [r_, s_]), Eq('x', [r_]), Eq('x', [s_]), Eq('x', [sp.sqrt(LETTERS['k']), -sp.sqrt(LETTERS['k'])], where=dict(k=LETTERS['k'])), Eq('x', [sp.sqrt(k_)]), Eq('x', [-sp.sqrt(k_)]), Eq('x', [0]))
ok('rule 3: the rows of the formula box', list(frows(3)) == ['zero product', 'standard form', 'solutions', 'square roots', 'a factor of x', 'names'], list(frows(3)))
says('rule 3', PIECES['rule 3'], 'if $ab = 0$, then $a = 0$ or $b = 0$', 'has the solutions $x = r$ and $x = s$', r'when $k$ is positive, $x^2 = k$ has two solutions', 'do not divide both sides by $x$, because that loses the solution $x = 0$')
e_ = zero_form('rule 3 ex A'); z_ = zeros(e_)
piece('rule 3 ex A', [], Std0(e_), Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('rule 3 ex A: the solutions are 3 and 4', z_ == [3, 4], z_)
e_ = zero_form('rule 3 ex B'); z_ = zeros(e_); n_ = piece('rule 3 ex B', [40], Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('rule 3 ex B: the solutions are -8 and 5, and the number moved is the right side', z_ == [-8, 5] and lhs('rule 3 ex B', 0, 1) == n_[0], z_)
e_ = zero_form('rule 3 ex C'); z_ = zeros(e_); piece('rule 3 ex C', [], Eq('x', z_), Is(lhs('rule 3 ex C', 0, 1)), Std0(e_), Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('rule 3 ex C: the solutions are 0 and 9', z_ == [0, 9], z_)
e_ = zero_form('rule 3 ex D'); z_ = zeros(e_); piece('rule 3 ex D', [], Std0(e_), Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('rule 3 ex D: the solutions are -1/2 and 3', z_ == [sp.Rational(-1, 2), 3], z_)
e_ = zero_form('rule 3 ex E'); z_ = zeros(e_); rt_ = sp.sqrt(lhs('rule 3 ex E', 0, 1))
piece('rule 3 ex E', [], Eq('x', z_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]))
ok('rule 3 ex E: the solutions are -7 and 11, and the two cases are the square root of 81 and its opposite', z_ == [-7, 11] and rt_ == 9 and lhs('rule 3 ex E', 1, 1) == rt_ and lhs('rule 3 ex E', 2, 1) == -rt_, (z_, rt_))
e_ = zero_form('rule 3 ex F'); z_ = zeros(e_); n_ = piece('rule 3 ex F', [3, 70, 7, 10], Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[1]]))
ok('rule 3 ex F: width x, length x + 3 and an area of 70; the positive solution is 7, and the rectangle is 7 by 10', same(lhs('rule 3 ex F', 0, 0), X_ * (X_ + n_[0])) and lhs('rule 3 ex F', 0, 1) == n_[1]
   and z_[0] < 0 < z_[1] == n_[2] and n_[3] == n_[2] + n_[0] and n_[2] * n_[3] == n_[1], (z_, n_))
says('rule 3 ex F', PIECES['rule 3 ex F'], 'A rectangle is $3$ feet longer than it is wide, and its area is $70$ square feet', 'A width cannot be negative, so $x = 7$, and the rectangle is $7$ feet by $10$ feet')
e_ = zero_form('rule 3 ex A'); z_ = zeros(e_); a0_, b0_, c0_ = coeffs(e_)
piece('rule 3 note', [], Is(0, sides=2), Is(0, sides=2))
ok('rule 3 note: each solution of Example A, substituted into its equation', forms(PIECES['rule 3 note']) == [r'%s^2 - %s \cdot %s + %s = 0' % (v, -b0_, v, c0_) for v in z_] and a0_ == 1, forms(PIECES['rule 3 note']))

# Rule 4: the quadratic formula and the discriminant
gen_ = a_ * X_ ** 2 + b_ * X_ + c_; plus_, minus_ = [v for v in sp.solve(gen_, X_)][::-1]
if sp.N(plus_.subs({a_: 1, b_: 0, c_: -1})) < 0:
    plus_, minus_ = minus_, plus_
piece('rule 4', [0], Eq('x', [plus_, minus_]), PM(plus_, minus_, 'x'), Is(sp.discriminant(gen_, X_)))
ok('rule 4: the rows of the formula box', list(frows(4)) == ['formula', 'discriminant', 'positive', 'zero', 'negative', 'perfect square', 'standard form first'], list(frows(4)))
for sign_, row_, want_ in ((1, 'positive', 'two different real solutions'), (0, 'zero', 'one real solution'), (-1, 'negative', 'no real solutions. The two solutions are complex numbers')):
    counts_ = {len(zeros(X_ ** 2 + bb * X_ + cc)) for bb in range(-5, 6) for cc in range(-5, 6) if sp.sign(bb * bb - 4 * cc) == sign_}
    ok('rule 4: a %s discriminant gives %s' % (row_, want_), frows(4)[row_] == want_ and counts_ == {{1: 2, 0: 1, -1: 0}[sign_]}, (frows(4)[row_], counts_))
ok('rule 4: with integer coefficients and a perfect-square discriminant, the solutions are rational', all(all(v.is_Rational for v in zeros(aa * X_ ** 2 + bb * X_ + cc)) for aa in (1, 2, 3) for bb in range(-6, 7) for cc in range(-6, 7)
   if bb * bb - 4 * aa * cc >= 0 and sp.sqrt(bb * bb - 4 * aa * cc).is_Integer))
says('rule 4', PIECES['rule 4'], 'when $a$, $b$ and $c$ are integers and the discriminant is a perfect square, the solutions are rational and the quadratic factors', 'The expression under its square root, the discriminant')


def formula_piece(label, k, p):
    """The quadratic formula with the numbers of p in it: its two values are the solutions of p = 0."""
    return PM(*pm_roots(p), letter='x')


e_ = zero_form('rule 4 ex A'); a0_, b0_, c0_ = coeffs(e_); d0_ = disc(e_); rp_, rm_ = pm_roots(e_)
piece('rule 4 ex A', [4.65, -0.65], Std0(e_), Eq('a', [a0_]), Eq('b', [b0_]), Eq('c', [c0_]), Is(d0_, sides=2), PM(rp_, rm_, 'x'), Is(sp.sqrt(d0_), sides=2), PM(rp_, rm_, 'x'))
ok('rule 4 ex A: the discriminant is written out with the coefficients, and it is 28', forms(PIECES['rule 4 ex A'])[4] == disc_text(e_) + ' = %s' % d0_ and d0_ == 28, forms(PIECES['rule 4 ex A'])[4])
ok('rule 4 ex A: the formula is written with -b, the discriminant and 2a', forms(PIECES['rule 4 ex A'])[5] == r'x = \dfrac{%s \pm \sqrt{%s}}{%s}' % (-b0_, d0_, 2 * a0_), forms(PIECES['rule 4 ex A'])[5])
about('rule 4 ex A', rp_, '4.65', 2); about('rule 4 ex A', rm_, '-0.65', 2)
e_ = zero_form('rule 4 ex B'); a0_, b0_, c0_ = coeffs(e_); d0_ = disc(e_); rp_, rm_ = pm_roots(e_)
piece('rule 4 ex B', [0.85, -2.35], Std0(e_), Is(d0_, sides=2), PM(rp_, rm_, 'x'))
ok('rule 4 ex B: the discriminant is written out with the coefficients, and it is 41', forms(PIECES['rule 4 ex B'])[1] == disc_text(e_) + ' = %s' % d0_ and d0_ == 41, forms(PIECES['rule 4 ex B'])[1])
ok('rule 4 ex B: the formula is written with -b, the discriminant and 2a', forms(PIECES['rule 4 ex B'])[2] == r'x = \dfrac{%s \pm \sqrt{%s}}{%s}' % (-b0_, d0_, 2 * a0_), forms(PIECES['rule 4 ex B'])[2])
about('rule 4 ex B', rp_, '0.85', 2); about('rule 4 ex B', rm_, '-2.35', 2)


def kind_of(d):
    return 'positive' if d > 0 else 'negative' if d < 0 else 'zero'


e_ = zero_form('rule 4 ex C'); d0_ = disc(e_); piece('rule 4 ex C', [], Std0(e_), Is(d0_, sides=2))
ok('rule 4 ex C: the discriminant is written out, and it is 17: positive and not a perfect square', forms(PIECES['rule 4 ex C'])[1] == disc_text(e_) + ' = %s' % d0_ and d0_ == 17 and len(zeros(e_)) == 2 and not sp.sqrt(d0_).is_Rational
   and irreducibles(e_) == 1, d0_)
says('rule 4 ex C', PIECES['rule 4 ex C'], 'It is %s, so the equation has two different real solutions' % kind_of(d0_), 'It is not a perfect square, so the quadratic does not factor with integers')
e_ = zero_form('rule 4 ex D'); d0_ = disc(e_); z_ = zeros(e_); piece('rule 4 ex D', [], Std0(e_), Is(d0_, sides=2), Fact0(e_), Eq('x', z_))
ok('rule 4 ex D: the discriminant is written out, and it is 0: one solution, 5', forms(PIECES['rule 4 ex D'])[1] == disc_text(e_) + ' = %s' % d0_ and d0_ == 0 and z_ == [5], (d0_, z_))
says('rule 4 ex D', PIECES['rule 4 ex D'], 'so the equation has one real solution', 'The left side is a perfect square')
e_ = zero_form('rule 4 ex E'); d0_ = disc(e_); piece('rule 4 ex E', [], Eq('x', []), Is(d0_, sides=2), Holds(y=e_))
ok('rule 4 ex E: the discriminant is written out, and it is -16: no real solutions', forms(PIECES['rule 4 ex E'])[1] == disc_text(e_) + ' = %s' % d0_ and d0_ == -16 and zeros(e_) == [] and side_text('rule 4 ex E', 0, 0) == std_text(e_), d0_)
says('rule 4 ex E', PIECES['rule 4 ex E'], 'It is %s, so the equation has no real solutions' % kind_of(d0_), 'does not meet the $x$-axis')
e_ = zero_form('rule 4 ex F'); dk_ = sp.discriminant(e_, X_); ks_ = rsolve(dk_, 'k'); kp_ = [v for v in ks_ if v > 0]
ok('rule 4 ex F: the discriminant is zero for k = 8 and k = -8, and 8 is the positive one', sorted(ks_) == [-8, 8] and kp_ == [8], ks_)
ok('rule 4 ex F: the equation is the reviewed one (with -kx every later line would still hold, so the sign is pinned here)', same(e_, X_ ** 2 + K_ * X_ + 16), e_)
piece('rule 4 ex F', [0], Eq('x', zeros(e_.subs(K_, kp_[0])), where=dict(k=kp_[0])), Eq('k', ks_), Eq('k', ks_), Eq('k', kp_))
ok('rule 4 ex F: with k = 8 the equation has exactly one solution', len(zeros(e_.subs(K_, kp_[0]))) == 1 and same(lhs('rule 4 ex F', 1, 0), dk_))
says('rule 4 ex F', PIECES['rule 4 ex F'], 'has exactly one real solution, and $k$ is positive', 'The discriminant must be $0$')
piece('rule 4 note', [])

# Rule 5: zeros, factors and graphs
n_ = piece('rule 5', [0, 0, 1], Is(X_ - r_), Holds(y=a_ * (X_ - r_) * (X_ - s_)), Is(X_ ** 2 + b_ * X_ + c_), Is(-b_), Is(a_ * X_ ** 2 + b_ * X_ + c_), Is(-b_ / a_), Is(c_ / a_), Is((X_ - 3) ** 2))
ok('rule 5: the rows of the formula box', list(frows(5)) == ['zero and factor', 'on the graph', 'from zeros to an equation', 'test', 'sum and product', 'leading coefficient', 'how many', 'a squared factor'], list(frows(5)))
zg_ = sp.solve(a_ * X_ ** 2 + b_ * X_ + c_, X_)
ok('rule 5: the zeros of ax^2 + bx + c add to -b/a and multiply to c/a, and with a = 1 those are -b and c', len(zg_) == 2 and sp.simplify(zg_[0] + zg_[1] + b_ / a_) == 0 and sp.simplify(zg_[0] * zg_[1] - c_ / a_) == 0
   and n_[2] == 1 and (-b_ / a_).subs(a_, n_[2]) == -b_ and (c_ / a_).subs(a_, n_[2]) == c_, zg_)
says('rule 5', PIECES['rule 5'], r'when the first coefficient is not $1$, divide by it: the zeros of $ax^2 + bx + c$ add to $-\dfrac{b}{a}$ and multiply to $\dfrac{c}{a}$')
z2_ = sp.solve(X_ ** 2 + b_ * X_ + c_, X_)
ok('rule 5: the zeros of x^2 + bx + c add to -b and multiply to c', sp.simplify(z2_[0] + z2_[1] + b_) == 0 and sp.simplify(z2_[0] * z2_[1] - c_) == 0, z2_)
ok('rule 5: (x - 3)^2 is zero only at 3, and it is not negative on either side, so its graph touches the axis there', zeros((X_ - 3) ** 2) == [3] and all((v - 3) ** 2 > 0 for v in (sp.Rational(5, 2), sp.Rational(7, 2))))
says('rule 5', PIECES['rule 5'], 'the number $r$ is a zero of a polynomial when $(x - r)$ is a factor of it', 'the real zeros are the $x$-intercepts of the graph', 'the zeros of $x^2 + bx + c$ add to $-b$ and multiply to $c$',
     'a quadratic has at most two real zeros, and a polynomial of degree three has at most three', 'touches the $x$-axis and turns back')
zq_ = sp.Rational(str(B.ZEROS['a'])) * (X_ - B.ZEROS['r']) * (X_ - B.ZEROS['s'])
n_ = piece('rule 5 ex A', [-2, 4], Holds(y=zq_))
ok('rule 5 ex A: the zeros of the parabola in the figure are -2 and 4', zeros(zq_) == n_ == [B.ZEROS['r'], B.ZEROS['s']] and sides_of(forms(PIECES['rule 5 ex A'])[0])[1] == r'\dfrac{1}{2}(x + 2)(x - 4)', zeros(zq_))
says('rule 5 ex A', PIECES['rule 5 ex A'], 'The parabola in the figure above is', 'the graph crosses the $x$-axis at those two values')
p_ = first('rule 5 ex B'); n_ = piece('rule 5 ex B', [-5, 3], Is(p_), Is(p_, True, 2))
ok('rule 5 ex B: the zeros are -5 and 3', zeros(p_) == n_ and forms(PIECES['rule 5 ex B'])[0] == std_text(p_) == side_text('rule 5 ex B', 1, 0), zeros(p_))
n_ = piece('rule 5 ex C', [2, -6], Is(sp.Tuple(0, -24)), Holds(y=a_ * (X_ - 2) * (X_ + 6)), Eq('a', [2]), Eq('a', [2]), Eq('a', [2]), Holds(y=2 * (X_ - 2) * (X_ + 6)))
pt_ = first('rule 5 ex C', 0); a0_ = pt_[1] / ((pt_[0] - n_[0]) * (pt_[0] - n_[1])); fin_ = lhs('rule 5 ex C', 5, 1)
ok('rule 5 ex C: the value of a that puts (0, -24) on the parabola with zeros 2 and -6 is 2', a0_ == 2 and same(fin_, a0_ * (X_ - n_[0]) * (X_ - n_[1])) and zeros(fin_) == sorted(n_) and fin_.subs(X_, pt_[0]) == pt_[1], (a0_, fin_))
ok('rule 5 ex C: the point is substituted for x and y', forms(PIECES['rule 5 ex C'])[2] == '%s = a(%s - 2)(%s + 6)' % (pt_[1], pt_[0], pt_[0]) and lhs('rule 5 ex C', 3, 0) == (pt_[0] - n_[0]) * (pt_[0] - n_[1]) * U['a'], forms(PIECES['rule 5 ex C'])[2:4])
p_ = first('rule 5 ex D'); n_ = piece('rule 5 ex D', [2, 0, 2], Is(p_), Is(p_.subs(X_, 2), sides=2), Is(X_ - 2))
ok('rule 5 ex D: the value at 2 is 0, written out with 2 in place of x, and (x - 2) divides the polynomial', p_.subs(X_, n_[0]) == 0 == n_[1] and sp.rem(p_, X_ - n_[0], X_) == 0 and n_[2] == n_[0]
   and forms(PIECES['rule 5 ex D'])[1] == r'2^3 - 3 \cdot 2^2 + 4 = 0' and forms(PIECES['rule 5 ex D'])[0] == std_text(p_), p_)
p_ = first('rule 5 ex E'); n_ = piece('rule 5 ex E', [0, -4, 1], Is(p_))
ok('rule 5 ex E: degree three, with the three zeros 0, -4 and 1', sp.degree(sp.expand(p_), X_) == 3 and zeros(p_) == sorted(n_) and is_factored(p_), zeros(p_))
says('rule 5 ex E', PIECES['rule 5 ex E'], 'has degree three, and it has three zeros')
p_ = first('rule 5 ex F'); n_ = piece('rule 5 ex F', [2, 7, 9, 14], Is(p_))
ok('rule 5 ex F: the zeros are 2 and 7; their sum is 9, the opposite of the coefficient of x, and their product is 14, the constant term', zeros(p_) == n_[:2] and n_[0] + n_[1] == n_[2] == -coeffs(p_)[1] and n_[0] * n_[1] == n_[3] == coeffs(p_)[2], zeros(p_))
says('rule 5 ex F', PIECES['rule 5 ex F'], 'Their sum is $9$, the opposite of the coefficient of $x$, and their product is $14$, the constant term')
e_ = zero_form('rule 5 ex G'); a0_, b0_, c0_ = coeffs(e_); z_ = zeros(e_); piece('rule 5 ex G', [], Std0(e_), Is(-b0_ / a0_, sides=2), Is(c0_ / a0_))
ok('rule 5 ex G: two real solutions that are not rational; their sum is 6 and their product is 5/2, each written from the coefficients', len(z_) == 2 and not any(v.is_Rational for v in z_) and disc(e_) > 0
   and sp.simplify(z_[0] + z_[1]) == -b0_ / a0_ == 6 and sp.simplify(z_[0] * z_[1]) == c0_ / a0_ == sp.Rational(5, 2) and a0_ != 1
   and forms(PIECES['rule 5 ex G'])[1:] == [r'-\dfrac{%s}{%s} = %s' % (b0_, a0_, -b0_ / a0_), r'\dfrac{%s}{%s}' % (c0_, a0_)], (z_, forms(PIECES['rule 5 ex G'])))
says('rule 5 ex G', PIECES['rule 5 ex G'], 'are not rational, but a question may ask only for their sum or their product', 'The sum is', 'and the product is', 'Neither one requires solving the equation')
n_ = piece('rule 5 note', [-5, 0, -5], Is(X_ + 5), Is(X_ + 5))
ok('rule 5 note: x + 5 is zero at -5, a zero of Example B', zeros(X_ + 5) == [n_[0]] and n_[0] in zeros(first('rule 5 ex B')) and n_[2] == n_[0] and n_[1] == 0)
says('rule 5 note', PIECES['rule 5 note'], 'The sign changes between a zero and its factor')

# Rule 6: maximum and minimum
gen_ = a_ * X_ ** 2 + b_ * X_ + c_; vx_ = sp.solve(sp.diff(gen_, X_), X_)[0]; q_ = lhs('rule 6', 2, 1); v_ = vertex(q_)
n_ = piece('rule 6', [11], Holds(y=gen_), Eq('x', [vx_]), Holds(y=q_), Eq('x', [v_[0]]))
ok('rule 6: the vertex of y = ax^2 + bx + c is where its slope is zero, at x = -b/(2a)', same(vx_, -b_ / (2 * a_)), vx_)
ok('rule 6: y = -2(x - 3)^2 + 11 has its greatest value, 11, at x = 3', same(q_, -2 * (X_ - 3) ** 2 + 11) and v_ == (3, 11, False) and n_[0] == v_[1], (q_, v_))
ok('rule 6: the rows of the formula box', list(frows(6)) == ['where', 'which one', 'the value', 'halfway', 'vertex form', 'two numbers'], list(frows(6)))
ok('rule 6: the vertex of a(x - r)(x - s) is halfway between its zeros', sp.simplify(sp.solve(sp.diff(a_ * (X_ - r_) * (X_ - s_), X_), X_)[0] - (r_ + s_) / 2) == 0)
ok('rule 6: with a negative a the vertex is the highest point, and with a positive a the lowest', all((vertex(aa * X_ ** 2 + 3 * X_ + 1)[2]) == (aa > 0) and all(sp.sign((aa * X_ ** 2 + 3 * X_ + 1).subs(X_, vertex(aa * X_ ** 2 + 3 * X_ + 1)[0] + dd)
   - vertex(aa * X_ ** 2 + 3 * X_ + 1)[1]) == sp.sign(aa) for dd in (-2, 1, 5)) for aa in (-3, -1, 2, 5)))
says('rule 6', PIECES['rule 6'], 'when $a$ is negative, the parabola opens downward and the vertex is a maximum. When $a$ is positive, it opens upward and the vertex is a minimum', 'the vertex is halfway between the two zeros',
     'the greatest value of $y$ is $11$, and it happens at $x = 3$', 'a maximum height, a greatest area, a least cost')


def at_text(p, v, letter='x'):
    """A quadratic in standard form with a number in place of its letter, as the sheet writes it: -16 * 2^2 + 64 * 2 + 5."""
    out = ''
    for k, ((m,), c) in enumerate(sp.Poly(sp.expand(p), U[letter]).terms()):
        mag = num_tex(abs(c)); pw = (tx(v) if v >= 0 else '(%s)' % tx(v)) + ('^%d' % m if m > 1 else '')
        body = mag if m == 0 else pw if abs(c) == 1 else r'%s \cdot %s' % (mag, par(v) if m == 1 else pw)
        out += (('-' if c < 0 else '') if k == 0 else (' - ' if c < 0 else ' + ')) + body
    return out


def vertex_text(p, letter='x', dot=False):
    """-b/(2a) as the sheet writes it: -\\dfrac{64}{2(-16)} or -\\dfrac{-8}{2 \\cdot 1}."""
    a0, b0, _ = coeffs(p, letter)
    return r'-\dfrac{%s}{2 \cdot %s}' % (tx(b0), par(a0)) if dot else r'-\dfrac{%s}{2(%s)}' % (tx(b0), tx(a0))


q_ = lhs('rule 6 ex A', 0, 1); tv_, hv_, up_ = vertex(q_, 't')
n_ = piece('rule 6 ex A', [2], Holds(h=q_), Eq('t', [tv_]), Eq('h', [hv_]))
ok('rule 6 ex A: the vertex is at t = 2, where the height is 69, and it is a maximum', (tv_, hv_, up_) == (2, 69, False) and n_[0] == tv_, (tv_, hv_, up_))
ok('rule 6 ex A: the two computations are written out with the coefficients', forms(PIECES['rule 6 ex A'])[1:] == ['t = %s = %s' % (vertex_text(q_, 't'), tv_), 'h = %s = %s' % (at_text(q_, tv_, 't'), hv_)], forms(PIECES['rule 6 ex A'])[1:])
says('rule 6 ex A', PIECES['rule 6 ex A'], 'The maximum height is', 'feet, and the ball reaches it after $2$ seconds', 'its height in feet after $t$ seconds is')
q_ = B.MINQ['a'] * X_ ** 2 + B.MINQ['b'] * X_ + B.MINQ['c']; xv_, yv_, up_ = vertex(q_)
n_ = piece('rule 6 ex B', [3], Holds(y=q_), Eq('x', [xv_]), Eq('y', [yv_]))
ok('rule 6 ex B: the parabola of the figure has its vertex at (4, 3), a minimum', (xv_, yv_, up_) == (4, 3, True) and n_[0] == yv_ and side_text('rule 6 ex B', 0, 1) == std_text(q_), (xv_, yv_, up_))
ok('rule 6 ex B: the two computations are written out with the coefficients', forms(PIECES['rule 6 ex B'])[1:] == ['x = %s = %s' % (vertex_text(q_, dot=True), xv_), 'y = %s = %s' % (at_text(q_, xv_), yv_)], forms(PIECES['rule 6 ex B'])[1:])
says('rule 6 ex B', PIECES['rule 6 ex B'], 'The parabola opens %s, so $%s$ is the %s value of $y$' % ('upward' if up_ else 'downward', yv_, 'least' if up_ else 'greatest'))
q_ = lhs('rule 6 ex C', 0, 1); xv_, yv_, up_ = vertex(q_); z_ = zeros(q_)
n_ = piece('rule 6 ex C', [1, 9], Holds(y=q_), Eq('x', [xv_]), Eq('y', [yv_]))
ok('rule 6 ex C: zeros at 1 and 9, a vertex halfway between at x = 5, and a greatest value of 16', z_ == n_ and (xv_, yv_, up_) == (5, 16, False) and xv_ == (z_[0] + z_[1]) / 2, (z_, xv_, yv_, up_))
ok('rule 6 ex C: the two computations are written out', forms(PIECES['rule 6 ex C'])[1:] == [r'x = \dfrac{%s + %s}{2} = %s' % (z_[0], z_[1], xv_), 'y = -(%s - %s)(%s - %s) = %s' % (xv_, z_[0], xv_, z_[1], yv_)], forms(PIECES['rule 6 ex C'])[1:])
says('rule 6 ex C', PIECES['rule 6 ex C'], 'The %s value is' % ('least' if up_ else 'greatest'), 'its vertex is halfway between them')
half_ = sp.Integer(40) / 2; q_ = X_ * (half_ - X_); xv_, yv_, up_ = vertex(q_); z_ = zeros(q_)
n_ = piece('rule 6 ex D', [40, 0, 0, 20], Is(half_ - X_), Is(q_), Eq('x', [xv_]), Is(yv_, sides=2))
ok('rule 6 ex D: two sides that add to half of the perimeter; the area is zero at 0 and 20 and greatest halfway between, at 10, where it is 100',
   n_[0] / 2 == half_ and z_ == n_[2:] and n_[1] == 0 and (xv_, yv_, up_) == (10, 100, False) and forms(PIECES['rule 6 ex D'])[3] == r'%s \cdot %s = %s' % (xv_, half_ - xv_, yv_), (z_, xv_, yv_))
says('rule 6 ex D', PIECES['rule 6 ex D'], 'A rectangle has a perimeter of $40$ feet', 'so it is greatest halfway between', 'The greatest area is')
q_ = lhs('rule 6 ex E', 0, 1); xv_, yv_, up_ = vertex(q_)
n_ = piece('rule 6 ex E', [30, 800], Holds(y=q_), Eq('x', [xv_]), Eq('y', [yv_]))
ok('rule 6 ex E: the greatest profit is 800, at a price of 30', (xv_, yv_, up_) == (30, 800, False) and n_ == [xv_, yv_] and side_text('rule 6 ex E', 0, 1) == std_text(q_), (xv_, yv_, up_))
ok('rule 6 ex E: the two computations are written out with the coefficients', forms(PIECES['rule 6 ex E'])[1:] == ['x = %s = %s' % (vertex_text(q_), xv_), 'y = %s = %s' % (at_text(q_, xv_), yv_)], forms(PIECES['rule 6 ex E'])[1:])
says('rule 6 ex E', PIECES['rule 6 ex E'], r'A price of $\$30$ gives the greatest profit, $\$800$', 'The profit is greatest at')
q_ = lhs('rule 6 ex F', 0, 1); xv_, yv_, up_ = vertex(q_)
n_ = piece('rule 6 ex F', [-7], Holds(y=q_), Eq('x', [xv_]))
ok('rule 6 ex F: y = 3(x + 2)^2 - 7 has its least value, -7, at x = -2', same(q_, 3 * (X_ + 2) ** 2 - 7) and (xv_, yv_, up_) == (-2, -7, True) and n_[0] == yv_, (q_, xv_, yv_, up_))
says('rule 6 ex F', PIECES['rule 6 ex F'], 'The squared part is never negative, so the %s value of $y$ is' % ('least' if up_ else 'greatest'))
piece('rule 6 note', [])

# Rule 7: rational expressions
def frac_parts(tex):
    """The numerator and the denominator of a formula that is one fraction, as text."""
    t = tex.strip()
    assert t.startswith(r'\dfrac{'), t
    j = balanced(t, 6); e = balanced(t, j)
    assert e == len(t), t
    return t[7:j - 1], t[j + 1:e - 1]


def common(top, bottom):
    """The greatest common factor of two polynomials."""
    return sp.gcd(sp.expand(top), sp.expand(bottom))


def lowest(tex):
    """A fraction whose top and bottom share no factor."""
    t_, b_ = frac_parts(tex)
    return common(obj(t_), obj(b_)).is_number


g7_ = first('rule 7'); piece('rule 7', [0, 0], Is((X_ + 6) / (X_ + 2)))
ok('rule 7: nothing cancels in (x + 6)/(x + 2)', lowest(forms(PIECES['rule 7'])[0]))
ok('rule 7: the rows of the formula box', list(frows(7)) == ['simplify', 'factors only', 'not allowed', 'multiply and divide', 'add and subtract', 'equations'], list(frows(7)))
says('rule 7', PIECES['rule 7'], 'cancel factors, not terms', 'a value of $x$ that makes the original denominator $0$ is not allowed, even after a factor cancels', 'To divide, multiply by the reciprocal',
     'check that no solution makes a denominator $0$')
ss_ = sides_of(forms(PIECES['rule 7 ex A'])[0]); top_, bot_ = (obj(v) for v in frac_parts(ss_[0])); cf_ = common(top_, bot_); bad_ = zeros(bot_)
piece('rule 7 ex A', [], Is(top_ / bot_, sides=3), Is(cf_), Eq('x', [bad_[0]]), Eq('x', [bad_[1]]))
ok('rule 7 ex A: the common factor is x + 3; the middle side shows it on top and bottom, and the last side is in lowest terms', same(cf_, X_ + 3) and lowest(ss_[2]) and not lowest(ss_[0])
   and all(is_factored(obj(v)) for v in frac_parts(ss_[1])) and same(obj(frac_parts(ss_[1])[0]), top_) and same(obj(frac_parts(ss_[1])[1]), bot_), cf_)
ok('rule 7 ex A: the original denominator is zero at -3 and -2', bad_ == [-3, -2], bad_)
says('rule 7 ex A', PIECES['rule 7 ex A'], 'The original expression is undefined at')
ss_ = sides_of(forms(PIECES['rule 7 ex B'])[0]); top_, bot_ = (obj(v) for v in frac_parts(ss_[0])); cf_ = common(top_, bot_)
n_ = piece('rule 7 ex B', [0], Is(top_ / bot_, sides=2), Is(cf_))
ok('rule 7 ex B: the common factor is 3x, the result is in lowest terms, and the denominator is zero at 0', same(cf_, 3 * X_) and lowest(ss_[1]) and zeros(bot_) == n_, cf_)
f1_, f2_ = first('rule 7 ex C', 0), first('rule 7 ex C', 1); d1_, d2_ = (obj(frac_parts(forms(PIECES['rule 7 ex C'])[k])[1]) for k in (0, 1)); lcd_ = sp.lcm(d1_, d2_); ss_ = sides_of(forms(PIECES['rule 7 ex C'])[3])
piece('rule 7 ex C', [], Is(f1_), Is(f2_), Is(lcd_), Is(f1_ + f2_, sides=3))
ok('rule 7 ex C: the common denominator is x(x + 1); the sum is written over it, and the numerator of the last side is in standard form', same(lcd_, X_ * (X_ + 1)) and all(same(obj(frac_parts(v)[1]), lcd_) for v in ss_[1:])
   and frac_parts(ss_[2])[0] == std_text(sp.expand(sp.cancel((f1_ + f2_) * lcd_))) and ss_[0] == r'\dfrac{2}{x} + \dfrac{3}{x + 1}' and lowest(ss_[2]), ss_)
ss_ = sides_of(forms(PIECES['rule 7 ex D'])[0]); two_ = ss_[0].split(r' \cdot '); tops_ = [obj(frac_parts(v)[0]) for v in two_]; bots_ = [obj(frac_parts(v)[1]) for v in two_]
g_ = tops_[0] * tops_[1] / (bots_[0] * bots_[1]); cf_ = common(tops_[0] * tops_[1], bots_[0] * bots_[1])
piece('rule 7 ex D', [], Is(g_, sides=3), Is(X_ + 5), Is(X_ - 2))
ok('rule 7 ex D: the factors that cancel are (x + 5) and (x - 2), and the result is in standard form', len(two_) == 2 and same(cf_, (X_ + 5) * (X_ - 2)) and ss_[2] == std_text(sp.cancel(g_)), (cf_, ss_))
ss_ = sides_of(forms(PIECES['rule 7 ex E'])[0]); e_ = obj(ss_[0]) - obj(ss_[1]); z_ = zeros(e_); den_ = obj(frac_parts(ss_[0])[1]); p_ = sp.expand(-e_ * den_)
n_ = piece('rule 7 ex E', [0], Eq('x', z_), Eq('x', z_), Std0(p_), Fact0(p_), Eq('x', [z_[1]]), Eq('x', [z_[0]]))
ok('rule 7 ex E: the solutions are -2 and 6, and neither makes the denominator zero', z_ == [-2, 6] and all(den_.subs(X_, v) != 0 for v in z_) and same(lhs('rule 7 ex E', 1, 0), obj(frac_parts(ss_[0])[0]))
   and same(lhs('rule 7 ex E', 1, 1), sp.expand(obj(ss_[1]) * den_)), z_)
says('rule 7 ex E', PIECES['rule 7 ex E'], 'multiply both sides by $x$', 'neither one makes the denominator $0$')
g_ = first('rule 7 ex F'); bot_ = obj(frac_parts(forms(PIECES['rule 7 ex F'])[0])[1]); bad_ = zeros(bot_)
piece('rule 7 ex F', [], Is(g_), Std0(bot_), Eq('x', [bad_[1]]), Eq('x', [bad_[0]]))
ok('rule 7 ex F: the denominator is zero at 4 and -4', bad_ == [-4, 4], bad_)
t7_, b7_ = (obj(v) for v in frac_parts(forms(PIECES['rule 7'])[0])); try_ = sp.Integer(2)
piece('rule 7 note', [], Eq('x', [try_]), Is(g7_), Is(g7_.subs(X_, try_), sides=2), Is(t7_.subs(X_, 0) / b7_.subs(X_, 0), sides=2))
ok('rule 7 note: at x = 2 the fraction is 8/4 = 2, and crossing out the x on top and bottom would give 6/2 = 3, a different value',
   forms(PIECES['rule 7 note'])[2:] == [r'\dfrac{%s}{%s} = %s' % (t7_.subs(X_, try_), b7_.subs(X_, try_), g7_.subs(X_, try_)), r'\dfrac{%s}{%s} = %s' % (t7_.subs(X_, 0), b7_.subs(X_, 0), t7_.subs(X_, 0) / b7_.subs(X_, 0))]
   and g7_.subs(X_, try_) != t7_.subs(X_, 0) / b7_.subs(X_, 0), forms(PIECES['rule 7 note']))

# Rule 8: absolute value
k3_ = dict(k=3); f8_ = forms(PIECES['rule 8']); in_ = ineq_set(f8_[3], 'x', k3_); out_ = ineq_set(f8_[5], 'x', k3_)
piece('rule 8', [], Eq('x', [LETTERS['k'], -LETTERS['k']], where=dict(k=LETTERS['k'])), Eq('x', [K_]), Eq('x', [-K_]), Ineq('x', in_, k3_), Ineq('x', in_, k3_), Ineq('x', out_, k3_), Ineq('x', below(-3), k3_), Ineq('x', above(3), k3_),
      Eq('x', [], left=True), Is(sp.Abs(X_ - c_)))
ok('rule 8: with k = 3, |x| < k is the numbers between -3 and 3, and |x| > k is the numbers below -3 or above 3', in_ == between(-3, 3) and out_ == sp.Union(below(-3), above(3)), (in_, out_))
ok('rule 8: the rows of the formula box', list(frows(8)) == ['equation', 'less than', 'greater than', 'isolate first', 'no solution', 'distance'], list(frows(8)))
says('rule 8', PIECES['rule 8'], r'when $k$ is positive, $|x| = k$ means $x = k$ or $x = -k$', r'$|x| \lt k$ means $-k \lt x \lt k$: the values that are within $k$ of zero',
     r'$|x| \gt k$ means $x \lt -k$ or $x \gt k$: the values that are farther than $k$ from zero', 'an absolute value is never negative, so an equation such as $|x| = -3$ has no solution',
     'is the distance between $x$ and $c$ on a number line')
e_ = zero_form('rule 8 ex A'); z_ = zeros(e_); n_ = piece('rule 8 ex A', [7, 3], Eq('x', z_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]))
ok('rule 8 ex A: the solutions are -4 and 10, both 7 units from 3; the two cases are 7 and -7', z_ == [-4, 10] and all(abs(v - n_[1]) == n_[0] for v in z_) and lhs('rule 8 ex A', 1, 1) == n_[0] == -lhs('rule 8 ex A', 2, 1), z_)
e_ = zero_form('rule 8 ex B'); z_ = zeros(e_); piece('rule 8 ex B', [], Eq('x', z_), Eq('x', z_), Eq('x', z_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]))
ok('rule 8 ex B: the solutions are -7 and 5; the absolute value is alone on the left of the third equation', z_ == [-7, 5] and side_text('rule 8 ex B', 2, 0) == '|x + 1|' and lhs('rule 8 ex B', 3, 1) == lhs('rule 8 ex B', 2, 1) == -lhs('rule 8 ex B', 4, 1), z_)
says('rule 8 ex B', PIECES['rule 8 ex B'], 'isolate the absolute value first')
set_ = ineq_set(forms(PIECES['rule 8 ex C'])[0], 'x'); n_ = piece('rule 8 ex C', [2, 5, 2], Ineq('x', set_), Ineq('x', set_), Ineq('x', set_))
ok('rule 8 ex C: the numbers between -3 and 7, which are the numbers within 5 units of 2, as on the number line', set_ == between(-3, 7) == between(B.ABSV['c'] - B.ABSV['d'], B.ABSV['c'] + B.ABSV['d']) and n_ == [B.ABSV['c'], B.ABSV['d'], B.ABSV['c']]
   and forms(PIECES['rule 8 ex C'])[1:] == [r'-5 \lt x - 2 \lt 5', r'-3 \lt x \lt 7'], set_)
says('rule 8 ex C', PIECES['rule 8 ex C'], 'add $2$ to all three parts', 'The number line above shows these values')
set_ = ineq_set(forms(PIECES['rule 8 ex D'])[0], 'x'); lo_, hi_ = sorted(set_.boundary)
piece('rule 8 ex D', [], Ineq('x', set_), Ineq('x', below(lo_, True)), Ineq('x', above(hi_, True)), Ineq('x', below(lo_, True)), Ineq('x', above(hi_, True)))
ok('rule 8 ex D: the numbers at or below -5, or at or above 4', set_ == sp.Union(below(-5, True), above(4, True)) and forms(PIECES['rule 8 ex D'])[3:] == [r'x \leq -5', r'x \geq 4'], set_)
piece('rule 8 ex E', [], Eq('x', [], left=True))
ok('rule 8 ex E: no number has an absolute value of -2', zeros(zero_form('rule 8 ex E')) == [] and lhs('rule 8 ex E', 0, 1) < 0)
says('rule 8 ex E', PIECES['rule 8 ex E'], 'has no solution, because an absolute value is never negative')
set_ = ineq_set(forms(PIECES['rule 8 ex F'])[0], 'x'); n_ = piece('rule 8 ex F', [3, 50], Ineq('x', set_), Ineq('x', set_))
ok('rule 8 ex F: within 3 of 50 is from 47 to 53, ends included', set_ == between(n_[1] - n_[0], n_[1] + n_[0], True) and forms(PIECES['rule 8 ex F']) == [r'|x - 50| \leq 3', r'47 \leq x \leq 53'], set_)
piece('rule 8 note', [])
says('rule 8 note', PIECES['rule 8 note'], 'A “less than” inequality gives one connected range, between two numbers. A “greater than” inequality gives two separate ranges, one on each side')
ok('rule 8 note: the set for "less than" is one interval, and the set for "greater than" is two', isinstance(in_, sp.Interval) and isinstance(out_, sp.Union) and len(out_.args) == 2)


# Rule 9: a line and a parabola
def meet(line, par):
    """Where the line y = line meets the parabola y = par: the quadratic that is zero there (parabola minus line), its
    real zeros in order, and the points, with each y taken from the line."""
    e = sp.expand(par - line); z = zeros(e)
    return e, z, [sp.Tuple(v, sp.sympify(line).subs(X_, v)) for v in z]


def line_text(line, v):
    """A line mx + b with a number in place of x, as the sheet writes it: 2 \\cdot 4 + 3, and 4 + 3 or -1 + 3 when m is 1."""
    t_ = at_text(line, v)
    return t_.replace('(%s)' % tx(v), tx(v), 1) if coeffs(line, n=1)[0] == 1 and v < 0 else t_


def terms_at(p, v, letter='x'):
    """The value of each term of a polynomial at a number, joined with their signs: 16 - 12 + 8 - 5."""
    vals = [c * v ** m for (m,), c in sp.Poly(sp.expand(p), U[letter]).terms()]
    return ''.join((('-' if t < 0 else '') if k == 0 else (' - ' if t < 0 else ' + ')) + tx(abs(t)) for k, t in enumerate(vals))


def set_equal(par, line):
    """The first line of the work: the two expressions for y, set equal, the parabola first."""
    return '%s = %s' % (std_text(par), std_text(line) if sp.sympify(line).free_symbols else tx(line))


piece('rule 9', [])
ok('rule 9: the rows of the formula box', list(frows(9)) == ['set them equal', 'solve', 'the other coordinate', 'how many points', 'one point', 'with a graph'], list(frows(9)))
fam_ = [meet(X_ + t, X_ ** 2) for t in (-1, sp.Rational(-1, 4), 2)]
ok('rule 9: for the lines y = x + t and the parabola y = x^2, a negative discriminant gives no points, a zero discriminant one point, and a positive discriminant two',
   [(kind_of(disc(e)), len(pts)) for e, _, pts in fam_] == [('negative', 0), ('zero', 1), ('positive', 2)], [(disc(e), pts) for e, _, pts in fam_])
ok('rule 9: at every such point the line and the parabola give the same y', all(pt[1] == pt[0] ** 2 for _, _, pts in fam_ for pt in pts))
says('rule 9', PIECES['rule 9'], 'A line and a parabola can meet at two points, at one point, or not at all', 'Each point where they meet is a solution of the system made of the two equations',
     'when both equations are solved for $y$, set the two expressions equal to each other', 'move every term to one side, and solve the quadratic equation for $x$',
     'substitute each value of $x$ into the equation of the line to find $y$', 'the discriminant of that quadratic equation is positive for two points, zero for one point, and negative for no points',
     'when the discriminant is zero, the line touches the parabola at one point. That line is tangent to the parabola', 'The points where the graphs cross are the solutions')
line_ = B.MEET['m'] * X_ + B.MEET['k']; par_ = B.MEET['a'] * X_ ** 2 + B.MEET['b'] * X_ + B.MEET['c']; e_, z_, pts_ = meet(line_, par_); lb_ = 'rule 9 ex A'
piece(lb_, [], Holds(y=line_), Holds(y=par_), Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('y', [pts_[1][1]]), Eq('y', [pts_[0][1]]), Is(pts_[1]), Is(pts_[0])); f_ = forms(PIECES[lb_])
ok('rule 9 ex A: the line and the parabola of the figure meet at (-1, 2) and (4, 7); both points are on both graphs', z_ == [-1, 4] and pts_ == [sp.Tuple(-1, 2), sp.Tuple(4, 7)] and all(par_.subs(X_, pt[0]) == pt[1] for pt in pts_), pts_)
ok('rule 9 ex A: the two equations, the expressions set equal, and each y written out from the line', f_[:3] == ['y = ' + std_text(line_), 'y = ' + std_text(par_), set_equal(par_, line_)]
   and f_[7:9] == ['y = %s = %s' % (line_text(line_, pt[0]), pt[1]) for pt in (pts_[1], pts_[0])], f_)
says(lb_, PIECES[lb_], 'The figure above shows the line', 'Set the two expressions equal', 'so the graphs meet at')
lb_ = 'rule 9 ex B'; line_, par_ = lhs(lb_, 0, 1), lhs(lb_, 1, 1); e_, z_, pts_ = meet(line_, par_)
piece(lb_, [], Holds(y=line_), Holds(y=par_), Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', z_), Eq('y', [pts_[0][1]]), Is(pts_[0])); f_ = forms(PIECES[lb_])
ok('rule 9 ex B: the discriminant is zero and the graphs meet only at (2, 0), where the parabola has the slope of the line', disc(e_) == 0 and z_ == [2] and pts_ == [sp.Tuple(2, 0)] and par_.subs(X_, 2) == 0
   and sp.diff(par_, X_).subs(X_, z_[0]) == sp.diff(line_, X_) and sp.degree(line_, X_) == 1, (z_, pts_))
ok('rule 9 ex B: the expressions set equal, the perfect square, and y written out from the line', f_[2] == set_equal(par_, line_) and f_[4] == '(x - 2)^2 = 0' and f_[6] == 'y = %s = %s' % (line_text(line_, z_[0]), pts_[0][1]), f_)
says(lb_, PIECES[lb_], 'The only solution is', 'The line touches the parabola at the one point')
lb_ = 'rule 9 ex C'; line_, par_ = lhs(lb_, 0, 1), lhs(lb_, 1, 1); e_, z_, pts_ = meet(line_, par_); d0_ = disc(e_)
piece(lb_, [], Holds(y=line_), Holds(y=par_), Eq('x', []), Std0(e_), Is(d0_, sides=2)); f_ = forms(PIECES[lb_])
ok('rule 9 ex C: the discriminant is written out with the coefficients; it is -23, and the graphs do not meet', d0_ == -23 and z_ == [] and pts_ == [] and f_[2] == set_equal(par_, line_) and f_[4] == disc_text(e_) + ' = %s' % d0_, (d0_, f_))
ok('rule 9 ex C: the parabola is above the line everywhere, so the graphs stay apart', all((par_ - line_).subs(X_, v) > 0 for v in (-10, -1, 0, sp.Rational(1, 2), 3, 25)) and vertex(e_)[1] > 0 and vertex(e_)[2])
says(lb_, PIECES[lb_], 'It is %s, so the system has no real solutions, and the line does not meet the parabola' % kind_of(d0_))
lb_ = 'rule 9 ex D'; line_, par_ = lhs(lb_, 0, 1), lhs(lb_, 1, 1); e_, z_, pts_ = meet(line_, par_)
piece(lb_, [], Holds(y=line_), Holds(y=par_), Eq('x', z_), Eq('x', z_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Is(pts_[1]), Is(pts_[0])); f_ = forms(PIECES[lb_])
ok('rule 9 ex D: a horizontal line; the graphs meet at (-3, 7) and (3, 7)', sp.sympify(line_).is_number and z_ == [-3, 3] and pts_ == [sp.Tuple(-3, 7), sp.Tuple(3, 7)] and all(par_.subs(X_, pt[0]) == pt[1] for pt in pts_)
   and f_[2] == set_equal(par_, line_) and f_[3] == 'x^2 = %s' % (line_ - par_.subs(X_, 0)), (pts_, f_))
says(lb_, PIECES[lb_], 'A horizontal line works the same way', 'The points are')
lb_ = 'rule 9 ex E'; line_, par_ = lhs(lb_, 0, 1), lhs(lb_, 1, 1); e_ = sp.expand(par_ - line_); dk_ = sp.discriminant(e_, X_); ks_ = rsolve(dk_, 'k'); kw_ = dict(k=ks_[0])
ok('rule 9 ex E: the equations are the reviewed ones, y = 2x + k and y = x^2', same(line_, 2 * X_ + K_) and same(par_, X_ ** 2), (line_, par_))
ok('rule 9 ex E: the discriminant is 4 + 4k, which is zero only for k = -1; then the graphs meet at one point, and for a k on either side at none or at two', same(dk_, 4 + 4 * K_) and ks_ == [-1]
   and [len(zeros(e_.subs(K_, v))) for v in (-2, -1, 0)] == [0, 1, 2], (dk_, ks_))
n_ = piece(lb_, [0], Holds(y=line_), Holds(y=par_), Eq('x', zeros(e_.subs(K_, ks_[0])), where=kw_), Eq('x', zeros(e_.subs(K_, ks_[0])), where=kw_), Is(dk_, sides=2), Eq('k', ks_)); f_ = forms(PIECES[lb_])
ok('rule 9 ex E: the expressions set equal, the equation with zero on one side, and the discriminant written out with the coefficients', f_[2] == 'x^2 = 2x + k' and f_[3] == 'x^2 - 2x - k = 0' and same(zero_form(lb_, 3), e_)
   and side_text(lb_, 4, 0) == r'(-2)^2 - 4 \cdot 1 \cdot (-k)' and [sp.Poly(e_, X_).coeff_monomial(X_ ** j) for j in (2, 1, 0)] == [1, -2, -K_] and n_ == [0], f_)
says(lb_, PIECES[lb_], 'at exactly one point', 'must be $0$')
piece('rule 9 note', [])
says('rule 9 note', PIECES['rule 9 note'], 'the line and the parabola give the same value of $y$', 'The line is usually the quicker one to use, and the parabola makes a good check')

# Rule 10: the remainder theorem
gp_ = b_ * X_ ** 3 + c_ * X_ ** 2 + k_ * X_ + r_
ok('rule 10: for a polynomial of degree three with any coefficients, the remainder after dividing by x - a is its value at a', sp.expand(sp.rem(gp_, X_ - a_, X_) - gp_.subs(X_, a_)) == 0 and sp.degree(gp_, X_) == 3)
n_ = piece('rule 10', [0, -3, 0], Is(X_ - 2), Is(X_ - a_), Eq('x', [LETTERS['a']], where=dict(a=LETTERS['a'])), Is(X_ + 3), Is(X_ - a_))
ok('rule 10: the rows of the formula box', list(frows(10)) == ['remainder', 'the number to substitute', 'a remainder of zero', 'in a division', 'an unknown coefficient'], list(frows(10)))
ok('rule 10: the divisor x + 3 is zero at -3', zeros(first('rule 10', 3)) == [n_[1]] and n_[0] == n_[2] == 0)
says('rule 10', PIECES['rule 10'], 'there may be a remainder', 'finds that remainder by substituting, so no long division is needed',
     'the remainder when a polynomial is divided by $x - a$ is the value of the polynomial at $x = a$', 'use the value of $x$ that makes the divisor $0$. For the divisor $x + 3$, that value is $-3$',
     'when the remainder is $0$, the divisor $x - a$ is a factor of the polynomial, and $a$ is a zero of it', 'the polynomial equals the divisor times the quotient, plus the remainder',
     'when a question gives the remainder, substitute, set the result equal to that remainder, and solve')
lb_ = 'rule 10 ex A'; p_, dv_ = first(lb_, 0), first(lb_, 1); v_ = zeros(dv_)[0]; r0_ = sp.rem(p_, dv_, X_)
piece(lb_, [], Is(p_), Is(dv_), Eq('x', [v_]), Is(r0_, sides=2)); f_ = forms(PIECES[lb_])
ok('rule 10 ex A: dividing by x - 2 leaves 5, which is the value at 2, written out', v_ == 2 and r0_ == 5 == p_.subs(X_, v_) and f_[0] == std_text(p_) and f_[3] == '%s = %s' % (at_text(p_, v_), r0_), (r0_, f_))
says(lb_, PIECES[lb_], 'the remainder is the value at')
lb_ = 'rule 10 ex B'; p_, dv_ = first(lb_, 0), first(lb_, 1); v_ = zeros(dv_)[0]; r0_ = sp.rem(p_, dv_, X_)
n_ = piece(lb_, [-3, 2], Is(p_), Is(dv_), Is(r0_, sides=2)); f_ = forms(PIECES[lb_])
ok('rule 10 ex B: dividing by x + 3 leaves 2, which is the value at -3, written out', n_ == [v_, r0_] == [-3, 2] and r0_ == p_.subs(X_, v_) and f_[0] == std_text(p_) and f_[2] == '%s = %s' % (at_text(p_, v_), r0_), (r0_, f_))
says(lb_, PIECES[lb_], 'the number to substitute is $-3$', 'The remainder is $2$')
lb_ = 'rule 10 ex C'; p_, dv_ = first(lb_, 0), first(lb_, 1); v_ = zeros(dv_)[0]; q0_, r0_ = sp.div(p_, dv_, X_)
n_ = piece(lb_, [15, 15], Is(p_), Is(dv_), Is(q0_), Is(p_, sides=2), Eq('x', [v_]), Is(r0_, sides=2)); f_ = forms(PIECES[lb_])
ok('rule 10 ex C: the division gives x + 7 with a remainder of 15; divisor times quotient plus remainder is the polynomial, and the value at 2 is 15', same(q0_, X_ + 7) and r0_ == 15 == p_.subs(X_, v_) and n_ == [r0_, r0_]
   and same(dv_ * q0_ + r0_, p_) and f_[3] == '(%s)(%s) + %s = %s' % (f_[1], f_[2], r0_, std_text(p_)) and f_[0] == std_text(p_) and f_[5] == '%s = %s' % (at_text(p_, v_), r0_), (q0_, r0_, f_))
says(lb_, PIECES[lb_], 'Division gives the same result', 'with a remainder of $15$', 'is also $15$')
lb_ = 'rule 10 ex D'; p_, dv_ = first(lb_, 0), first(lb_, 1); v_ = zeros(dv_)[0]; rem_ = sp.rem(p_, dv_, X_); want_ = nums(PIECES[lb_])[0]; ks_ = rsolve(rem_ - want_, 'k')
n_ = piece(lb_, [10], Is(p_), Is(dv_), Eq('x', [v_]), Eq('k', ks_), Eq('k', ks_), Eq('k', ks_)); f_ = forms(PIECES[lb_])
ok('rule 10 ex D: the remainder is 2k + 2, which is 10 only for k = 4; the substitution is written out', same(rem_, 2 * K_ + 2) and ks_ == [4] and sp.rem(p_.subs(K_, ks_[0]), dv_, X_) == n_[0] == 10
   and f_[3] == '%s + %sk - 6 = %s' % (v_ ** 3, v_, n_[0]) and same(lhs(lb_, 3, 0), p_.subs(X_, v_)) and same(p_, X_ ** 3 + K_ * X_ - 6), (rem_, ks_, f_))
says(lb_, PIECES[lb_], 'the remainder is $10$', 'Substituting $x = 2$ gives')
lb_ = 'rule 10 ex E'; p_, dv_ = first(lb_, 0), first(lb_, 1); v_ = zeros(dv_)[0]; r0_ = sp.rem(p_, dv_, X_)
n_ = piece(lb_, [0, 2], Is(p_), Is(dv_), Is(r0_, sides=2), Is(dv_)); f_ = forms(PIECES[lb_])
ok('rule 10 ex E: the remainder is 0, so x - 2 divides the polynomial and 2 is one of its zeros', r0_ == 0 == n_[0] and v_ == n_[1] == 2 and v_ in zeros(p_) and same(sp.cancel(p_ / dv_) * dv_, p_) and sp.cancel(p_ / dv_).is_polynomial(X_)
   and f_[2] == '%s = %s' % (at_text(p_, v_), r0_) and f_[0] == std_text(p_), (r0_, f_))
says(lb_, PIECES[lb_], 'A remainder of $0$ means that $x - 2$ is a factor of the polynomial and that $2$ is a zero of it')
n_ = piece('rule 10 note', [0])
ok('rule 10 note: Rule 5 has the zero test that the note points to', 'test' in frows(5) and 'The number is a zero when the result is $0$' in frows(5)['test'] and n_ == [0])
says('rule 10 note', PIECES['rule 10 note'], 'The remainder theorem and the zero test of Rule 5 are the same idea', 'A zero is a value of $x$ that gives a remainder of $0$')

# common mistakes
g_ = first('mistake 1'); inner_ = groups(forms(PIECES['mistake 1'])[0])[0]; wrong_ = sum(c ** 2 * X_ ** (2 * n) for c, n in terms_of(inner_))
piece('mistake 1', [], Is(g_), Is(g_, sides=2), Is(wrong_), Is(coeffs(g_)[1] * X_))
ok('mistake 1: the square in standard form, and the term-by-term square, which is missing the middle term', side_text('mistake 1', 1, 1) == std_text(g_) and forms(PIECES['mistake 1'])[2] == std_text(wrong_) and not same(g_, wrong_)
   and same(g_ - wrong_, coeffs(g_)[1] * X_) and side_text('mistake 1', 1, 0) == '(%s)(%s)' % (inner_, inner_), (g_, wrong_))
p_ = lhs('mistake 2'); n_ = piece('mistake 2', [-7, 2, -14, -5], Is(p_, True, 2), Is((X_ + 7) * (X_ - 2)), Is(sp.expand((X_ + 7) * (X_ - 2))))
two_numbers('mistake 2', p_, [n_[2], n_[3], n_[0], n_[1]]); w_ = (X_ - n_[0]) * (X_ - n_[1])
ok('mistake 2: the factoring with both signs reversed multiplies out to a middle term with the opposite sign', same(first('mistake 2', 1), w_) and forms(PIECES['mistake 2'])[2] == std_text(w_) and coeffs(w_)[1] == -coeffs(p_)[1] and coeffs(w_)[2] == coeffs(p_)[2], w_)
says('mistake 2', PIECES['mistake 2'], 'because $-7$ and $2$ multiply to $-14$ and add to $-5$', 'which has the wrong middle term')
e_ = zero_form('mistake 3'); z_ = zeros(e_); g_ = lhs('mistake 3', 0, 0); bad_ = zeros(lhs('mistake 3', 1, 0) - lhs('mistake 3', 1, 1))
n_ = piece('mistake 3', [0, 6], Eq('x', z_), Eq('x', bad_, left=True), Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('mistake 3: the solutions are 1 and 6; setting the first factor equal to 6 gives 9, which is not a solution', z_ == [1, 6] and bad_ == [9] and bad_[0] not in z_ and lhs('mistake 3', 0, 1) == n_[1] == lhs('mistake 3', 1, 1)
   and side_text('mistake 3', 1, 0) == groups(side_text('mistake 3', 0, 0))[0] and side_text('mistake 3', 2, 0) == std_text(g_), (z_, bad_))
says('mistake 3', PIECES['mistake 3'], 'does not work, because the zero product rule needs a $0$', 'Multiply out and move the $6$ first')
e_ = zero_form('mistake 4'); z_ = zeros(e_); piece('mistake 4', [], Eq('x', z_), Eq('x', [z_[1]]), Std0(e_), Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('mistake 4: the solutions are 0 and 6, and dividing by x keeps only 6', z_ == [0, 6] and zeros(sp.cancel(e_ / X_)) == [z_[1]], z_)
says('mistake 4', PIECES['mistake 4'], 'dividing both sides by $x$ leaves only $x = 6$')
e_ = zero_form('mistake 5'); a0_, b0_, c0_ = coeffs(e_); d0_ = disc(e_); wr_ = b0_ ** 2 - abs(4 * a0_ * c0_)
piece('mistake 5', [], Std0(e_), Is(d0_, sides=3), Is(wr_, sides=2))
ok('mistake 5: the discriminant is 44, written out with the coefficients; subtracting 8 in place of adding it gives 28', d0_ == 44 and wr_ == 28 and c0_ < 0
   and forms(PIECES['mistake 5'])[1:] == [disc_text(e_) + ' = %s + %s = %s' % (b0_ ** 2, -4 * a0_ * c0_, d0_), '%s - %s = %s' % (b0_ ** 2, -4 * a0_ * c0_, wr_)], forms(PIECES['mistake 5'])[1:])
says('mistake 5', PIECES['mistake 5'], 'Subtracting a negative product adds')
n_ = piece('mistake 6', [2, -5, 0], Is(X_ - 2), Is(X_ + 5), Is(X_ + 2), Is(X_ - 5))
ok('mistake 6: each right factor is zero at its own zero, and each wrong factor is not', [zeros(first('mistake 6', k)) for k in range(4)] == [[n_[0]], [n_[1]], [-n_[0]], [-n_[1]]] and n_[2] == 0)
says('mistake 6', PIECES['mistake 6'], 'A quadratic with zeros $2$ and $-5$ has the factors', 'Each factor is $0$ at its own zero')
q_ = lhs('mistake 7', 0, 1); tv_, hv_, up_ = vertex(q_, 't'); n_ = piece('mistake 7', [144, 3], Holds(h=q_), Eq('t', [tv_]), Eq('h', [hv_]))
ok('mistake 7: the maximum height is 144, at t = 3', (tv_, hv_, up_) == (3, 144, False) and n_ == [hv_, tv_] and forms(PIECES['mistake 7'])[2] == 'h = %s = %s' % (at_text(q_, tv_, 't'), hv_), (tv_, hv_, up_))
says('mistake 7', PIECES['mistake 7'], 'When a question asks for the maximum height, the answer is $144$, not $3$')
e_ = zero_form('mistake 8'); z_ = zeros(e_); n_ = piece('mistake 8', [-3], Eq('x', z_), Eq('x', [z_[1]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[0]]))
ok('mistake 8: the solutions are -3 and 5, and the first case alone leaves out -3', z_ == [-3, 5] and n_[0] == z_[0] and lhs('mistake 8', 1, 1) == -lhs('mistake 8', 3, 1) == lhs('mistake 8', 0, 1), z_)
says('mistake 8', PIECES['mistake 8'], 'has two solutions', 'Stopping after the first case leaves out $-3$')
lb_ = 'mistake 9'; par_, line_ = lhs(lb_, 0, 1), lhs(lb_, 1, 1); e_, z_, pts_ = meet(line_, par_)
piece(lb_, [], Holds(y=par_), Holds(y=line_), Std0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Is(pts_[1]), Is(pts_[0]))
ok('mistake 9: the graphs meet at (-2, 4) and (3, 9), and both points are on both graphs', z_ == [-2, 3] and pts_ == [sp.Tuple(-2, 4), sp.Tuple(3, 9)] and all(par_.subs(X_, pt[0]) == pt[1] for pt in pts_)
   and sp.degree(par_, X_) == 2 and sp.degree(line_, X_) == 1, pts_)
says(lb_, PIECES[lb_], 'When a question asks for the points, find $y$ as well')
lb_ = 'mistake 10'; p_, dv_ = first(lb_, 0), first(lb_, 1); v_ = zeros(dv_)[0]; r0_ = sp.rem(p_, dv_, X_); other_ = first(lb_, 5)
n_ = piece(lb_, [2, 13], Is(p_), Is(dv_), Eq('x', [v_]), Eq('x', [-v_], left=True), Is(r0_, sides=2), Is(X_ + v_)); f_ = forms(PIECES[lb_])
ok('mistake 10: dividing by x + 2 leaves -3, the value at -2; substituting 2 gives 13, which is what dividing by x - 2 leaves', v_ == -2 and r0_ == -3 == p_.subs(X_, v_) and n_ == [-v_, p_.subs(X_, -v_)] and n_[1] == 13 == sp.rem(p_, other_, X_)
   and zeros(other_) == [-v_] and f_[4] == '%s = %s' % (at_text(p_, v_), r0_) and f_[0] == std_text(p_), (r0_, n_, f_))
says(lb_, PIECES[lb_], 'substitute $x = -2$, not $x = 2$', 'which is the remainder for the divisor $x - 2$')

ok('the names of the rules', re.findall(r'Rule \d+</span><span class="rname">(.*?)</span>', RU) == ['Multiplying polynomials', 'Factoring', 'Solving quadratic equations by factoring', 'The quadratic formula and the discriminant',
   'Zeros, factors and graphs', 'Maximum and minimum of a quadratic', 'Rational expressions', 'Absolute value equations and inequalities', 'A line and a parabola', 'The remainder theorem'])
ok('the names of the common mistakes', re.findall(r'Common mistake \d+</span><span class="rname">(.*?)</span>', RU) == ['squaring a binomial term by term', 'giving the factors the wrong signs',
   'setting a factor equal to a number other than zero', 'dividing both sides by x', 'dropping a negative sign in the discriminant', 'copying the sign of a zero into its factor',
   'giving the time when the question asks for the height', 'keeping only one case of an absolute value', 'giving one coordinate when a question asks for the points', 'substituting a number with the wrong sign'])
ok('the examples of each rule', [''.join(TAGS[n]) for n in range(1, 11)] == ['ABCDEFG', 'ABCDEFG', 'ABCDEF', 'ABCDEF', 'ABCDEFG', 'ABCDEF', 'ABCDEF', 'ABCDEF', 'ABCDE', 'ABCDE'], TAGS)

# ───────────────────────── 4. the worked examples ─────────────────────────
def fo(label):
    return forms(PIECES[label])


def quick(k):
    return S[k - 1]['micro']


# Step 1: a square minus a product
piece('step 1 rule', [], Is((a_ - b_) ** 2, sides=2), Is((a_ + b_) * (a_ - b_), sides=2))
ok('step 1 rule: two rows of the formula box of Rule 1', all(f_ in fo('rule 1') for f_ in fo('step 1 rule')) and len(set(fo('step 1 rule'))) == 2, fo('step 1 rule'))
piece('step 1 say', [])
e_ = first('step 1 prob'); m_ = re.fullmatch(r'(\((.*?)\)\^2) - (\((.*?)\)\((.*?)\))', fo('step 1 prob')[0])
ok('step 1 prob: a square minus a product', m_ is not None, fo('step 1 prob'))
sq_, pr_ = obj(m_.group(1)), obj(m_.group(3)); pt_ = terms_of(std_text(pr_))
piece('step 1 prob', [], Is(e_))
piece('step 1 sol', [], Is(e_), Is(sq_, sides=2), Is(pr_, sides=2), Is(e_, sides=3))
f_ = fo('step 1 sol')
ok('step 1 sol: the given is the expression of the question, and each product is multiplied out in standard form', f_[0] == fo('step 1 prob')[0] and f_[1] == '%s = %s' % (m_.group(1), std_text(sq_)) and f_[2] == '%s = %s' % (m_.group(3), std_text(pr_)), f_[:3])
ok('step 1 sol: the subtraction is written with parentheses, then with every sign of the second product changed, then in standard form',
   sides_of(f_[3]) == ['%s - (%s)' % (std_text(sq_), std_text(pr_)), fmt_terms(terms_of(std_text(sq_)) + [(-c, n) for c, n in pt_]), std_text(e_)], sides_of(f_[3]))
says('step 1 sol', PIECES['step 1 sol'], 'Step 1: square the binomial.', 'Step 2: multiply the second pair.', 'Step 3: subtract.')
wrong_ = sp.expand(sq_) - pt_[0][0] * X_ ** pt_[0][1] + sum(c * X_ ** n for c, n in pt_[1:])
n_ = piece('step 1 trap', [9, 9], Is(wrong_), Is(pr_))
ok('step 1 trap: the result of changing only the first sign, in standard form; the 9 is the number that the second product subtracts', fo('step 1 trap') == [std_text(wrong_), '(%s)' % std_text(pr_)] and len(pt_) == 2 and pt_[1] == (-n_[0], 0)
   and n_[1] == n_[0] and not same(wrong_, e_) and same(e_ - wrong_, 2 * n_[0]), fo('step 1 trap'))
says('step 1 trap', PIECES['step 1 trap'], 'Subtracting $9$ at the end, which gives', 'changes both signs, so the $9$ is added')
p_ = first('step 1 quick check q'); piece('step 1 quick check q', [], Is(p_)); piece('step 1 quick check exp', [], Is(p_, sides=2), Is(coeffs(p_)[1] * X_, sides=2))
four_ = each_by_each(*groups(fo('step 1 quick check q')[0]))
ok('step 1 quick check: the product in standard form, and the outer and inner products, which add to the middle term',
   fo('step 1 quick check exp') == ['%s = %s' % (fo('step 1 quick check q')[0], std_text(p_)), '%s = %s' % (fmt_terms([four_[1], four_[2]]), fmt_terms([(coeffs(p_)[1], 1)]))], fo('step 1 quick check exp'))
says('step 1 quick check', quick(1)['q'], 'The coefficient of $x$ in the product')
typed('step 1 quick check', quick(1)['accept'], coeffs(p_)[1], ['5', '5.0', '+5'], ['-24', '11', '-5', '1', '5x'])

# Step 2: factoring completely
piece('step 2 rule', []); says('step 2 rule', PIECES['step 2 rule'], 'common factor first, then two numbers that multiply to $c$ and add to $b$')
piece('step 2 say', [])
p_ = first('step 2 prob'); g0_ = sp.gcd_list(coeffs(p_)); t_ = sp.expand(p_ / g0_)
piece('step 2 prob', [], Is(p_)); says('step 2 prob', PIECES['step 2 prob'], 'Factor', 'completely')
n_ = piece('step 2 sol', [-15, -2, 3, -5, 3], Is(p_), Is(p_, False, 2), Is(p_, True), Is(t_, sides=2)); two_numbers('step 2 sol', t_, n_[:4]); f_ = fo('step 2 sol')
ok('step 2 sol: the common factor is 3; it is taken out first, and the check multiplies the two binomials back to the trinomial', g0_ == n_[4] == 3 and f_[0] == fo('step 2 prob')[0] == std_text(p_)
   and f_[1] == '%s = %s(%s)' % (std_text(p_), g0_, std_text(t_)) and f_[2].startswith('%s(' % g0_) and sides_of(f_[3]) == [f_[2][len(str(g0_)):], std_text(t_)], f_)
says('step 2 sol', PIECES['step 2 sol'], 'Two numbers that multiply to $%s$ and add to $%s$ are $%s$ and $%s$' % tuple(n_[:4]), 'and multiplying by $%s$ gives the original polynomial' % g0_,
     'Step 1: take out the common factor.', 'Step 2: find the two numbers.', 'Step 3: write the factors.')
piece('step 2 trap', [], Is(p_, False))
ok('step 2 trap: the trinomial that is left still factors', fo('step 2 trap') == ['%s(%s)' % (g0_, std_text(t_))] and irreducibles(t_) == 2, fo('step 2 trap'))
says('step 2 trap', PIECES['step 2 trap'], 'The trinomial inside the parentheses still factors, so the factoring is not complete')
p_ = lhs('step 2 quick check q', 0, 0); z_ = zeros(p_); known_ = [v for v in z_ if '(x - %s)' % v in side_text('step 2 quick check q', 0, 1)]
ok('step 2 quick check: the factor that is given belongs to one of the two zeros', len(known_) == 1 and len(z_) == 2, (z_, known_))
c0_ = [v for v in z_ if v not in known_][0]
piece('step 2 quick check q', [], Eq('c', [c0_]))
n_ = piece('step 2 quick check exp', [30, -13, -3, -10], Is(p_, True, 2)); two_numbers('step 2 quick check exp', p_, n_)
ok('step 2 quick check: the factoring of the question with the value of c in it', fo('step 2 quick check exp')[0] == fo('step 2 quick check q')[0].replace('c', str(c0_)) and side_text('step 2 quick check q', 0, 0) == std_text(p_), fo('step 2 quick check exp'))
says('step 2 quick check', quick(2)['exp'], 'Two numbers that multiply to $%s$ and add to $%s$ are $%s$ and $%s$' % tuple(n_)); says('step 2 quick check', quick(2)['q'], 'The value of $c$ is')
typed('step 2 quick check', quick(2)['accept'], c0_, ['10', '10.0'], ['-10', '3', '-3', '13', '-13'])

# Step 3: solving by factoring
piece('step 3 rule', [], Holds(a=0), Holds(a=0), Holds(b=0)); says('step 3 rule', PIECES['step 3 rule'], 'if $ab = 0$, then $a = 0$ or $b = 0$')
piece('step 3 say', [])
e_ = zero_form('step 3 prob'); z_ = zeros(e_); left_ = lhs('step 3 prob', 0, 0); rhs_ = lhs('step 3 prob', 0, 1)
piece('step 3 prob', [], Eq('x', z_)); says('step 3 prob', PIECES['step 3 prob'], 'What are the solutions of')
piece('step 3 sol', [], Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Is(rhs_, sides=2), Is(rhs_, sides=2)); f_ = fo('step 3 sol')
ok('step 3 sol: the solutions are -3 and 7, and each one is checked in the original equation', z_ == [-3, 7] and f_[0] == fo('step 3 prob')[0] and f_[7:] == ['%s = %s' % (at_text(left_, v), rhs_) for v in (z_[1], z_[0])], (z_, f_[7:]))
says('step 3 sol', PIECES['step 3 sol'], 'Step 1: get zero on one side.', 'Step 2: factor.', 'Step 3: set each factor equal to zero.', 'so $x = %s$ or $x = %s$' % (z_[1], z_[0]))
n_ = piece('step 3 trap', [21, 0], Eq('x', z_)); bad_ = [rsolve(f - n_[0], 'x')[0] for f in sp.Mul.make_args(sp.factor(left_))]
ok('step 3 trap: the left side is factored with the other side still 21; setting each factor equal to 21 gives two numbers that are not solutions', lhs('step 3 trap', 0, 1) == n_[0] == rhs_ and is_factored(lhs('step 3 trap', 0, 0))
   and same(lhs('step 3 trap', 0, 0), left_) and len(bad_) == 2 and all(e_.subs(X_, v) != 0 for v in bad_) and n_[1] == 0, bad_)
says('step 3 trap', PIECES['step 3 trap'], 'setting each factor equal to $21$', 'The zero product rule works only when the other side is $0$')
e_ = zero_form('step 3 quick check q'); z_ = zeros(e_); piece('step 3 quick check q', [], Std0(e_))
n_ = piece('step 3 quick check exp', [5], Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('step 3 quick check: the solutions are -7 and 5, and 5 is the positive one', z_ == [-7, 5] and [v for v in z_ if v > 0] == n_, z_)
says('step 3 quick check', quick(3)['q'], 'The positive solution of'); says('step 3 quick check', quick(3)['exp'], 'The positive solution is $%s$' % n_[0], 'so $x = %s$ or $x = %s$' % tuple(z_))
typed('step 3 quick check', quick(3)['accept'], n_[0], ['5', '5.0'], ['-7', '7', '-5', '35'])

# Step 4: the quadratic formula and the discriminant
gen_ = a_ * X_ ** 2 + b_ * X_ + c_; plus_, minus_ = sp.solve(gen_, X_)
if sp.N(plus_.subs({a_: 1, b_: 0, c_: -1})) < 0:
    plus_, minus_ = minus_, plus_
piece('step 4 rule', [], Eq('x', [plus_, minus_]), PM(plus_, minus_, 'x'))
ok('step 4 rule: the formula of the formula box of Rule 4', all(f_ in fo('rule 4') for f_ in fo('step 4 rule')), fo('step 4 rule'))
piece('step 4 say', [])
e1_, e2_ = zero_form('step 4 prob', 0), zero_form('step 4 prob', 1); d1_, d2_ = disc(e1_), disc(e2_); rp_, rm_ = pm_roots(e1_); a0_, b0_, c0_ = coeffs(e1_)
piece('step 4 prob', [], Std0(e1_), Std0(e2_)); says('step 4 prob', PIECES['step 4 prob'], 'What are the solutions of', 'How many real solutions does')
n_ = piece('step 4 sol', [2], Std0(e1_), Std0(e2_), Is(d1_, sides=2), PM(rp_, rm_, 'x'), Is(sp.sqrt(d1_), sides=2), PM(rp_, rm_, 'x'), Is(d2_, sides=2)); f_ = fo('step 4 sol')
ok('step 4 sol: the two discriminants are written out with the coefficients: 20 and -4', (d1_, d2_) == (20, -4) and f_[2] == disc_text(e1_) + ' = %s' % d1_ and f_[6] == disc_text(e2_) + ' = %s' % d2_ and f_[:2] == fo('step 4 prob'), (f_[2], f_[6]))
ok('step 4 sol: the formula is written with -b, the discriminant and 2a, and the 2 that divides both terms is 2a', f_[3] == r'x = \dfrac{%s \pm \sqrt{%s}}{%s}' % (-b0_, d1_, 2 * a0_) and n_[0] == 2 * a0_
   and f_[4] == r'\sqrt{%s} = %s\sqrt{%s}' % (d1_, 2, d1_ // 4) and f_[5] == r'x = %s \pm \sqrt{%s}' % (-b0_ / (2 * a0_), d1_ // 4), f_[3:6])
ok('step 4 sol: the first equation has two real solutions and the second has none', len(zeros(e1_)) == 2 and zeros(e2_) == [] and set_same(zeros(e1_), [rp_, rm_]))
says('step 4 sol', PIECES['step 4 sol'], 'It is %s, so the second equation has no real solutions' % kind_of(d2_), 'both terms of the numerator are divided by $2$', 'Step 1: find the discriminant of the first equation.',
     'Step 4: find the discriminant of the second equation.')
wp_, wm_ = -b0_ / (2 * a0_) + sp.sqrt(d1_), -b0_ / (2 * a0_) - sp.sqrt(d1_)
n_ = piece('step 4 trap', [-6, 2, 2], PM(wp_, wm_))
ok('step 4 trap: dividing only -b by 2a gives two numbers that are not the solutions', n_ == [-b0_, 2 * a0_, 2 * a0_] and not same(wp_, rp_) and not same(wm_, rm_) and fo('step 4 trap') == [r'%s \pm \sqrt{%s}' % (-b0_ / (2 * a0_), d1_)], fo('step 4 trap'))
says('step 4 trap', PIECES['step 4 trap'], 'Dividing only the $-6$ by $2$', 'divides both terms of the numerator')
e_ = zero_form('step 4 quick check q'); a0_, b0_, c0_ = coeffs(e_); d0_ = disc(e_)
piece('step 4 quick check q', [], Std0(e_)); piece('step 4 quick check exp', [], Is(d0_, sides=3))
ok('step 4 quick check: the discriminant is written out with the coefficients, and it is 29', d0_ == 29 and fo('step 4 quick check exp') == [disc_text(e_) + ' = %s + %s = %s' % (b0_ ** 2, -4 * a0_ * c0_, d0_)], fo('step 4 quick check exp'))
says('step 4 quick check', quick(4)['q'], 'The discriminant of')
typed('step 4 quick check', quick(4)['accept'], d0_, ['29', '29.0'], ['-11', '11', '9', '-29', '20'])

# Step 5: an equation from the zeros and one more point
piece('step 5 rule', [], Holds(y=a_ * (X_ - r_) * (X_ - s_))); says('step 5 rule', PIECES['step 5 rule'], 'a quadratic with zeros $r$ and $s$ has the form')
piece('step 5 say', [])
q_ = sp.Rational(str(B.S5['a'])) * (X_ - B.S5['r']) * (X_ - B.S5['s']); n_ = piece('step 5 prob', [-4, 2, 4])
ok('step 5 prob: the parabola of the figure crosses the x-axis at -4 and 2 and the y-axis at 4', zeros(q_) == n_[:2] and q_.subs(X_, 0) == n_[2] and n_[:2] == [B.S5['r'], B.S5['s']], (zeros(q_), q_.subs(X_, 0)))
says('step 5 prob', PIECES['step 5 prob'], 'crosses the $x$-axis at $-4$ and at $2$, and it crosses the $y$-axis at $4$', 'What is an equation of the parabola in factored form?')
r0_, s0_ = n_[:2]; y0_ = n_[2]; a0_ = y0_ / ((0 - r0_) * (0 - s0_)); fam_ = a_ * (X_ - r0_) * (X_ - s0_)
n2_ = piece('step 5 sol', [-4, 2], Is(sp.Tuple(0, y0_)), Holds(y=fam_), Eq('a', [a0_]), Eq('a', [a0_]), Eq('a', [a0_]), Holds(y=q_)); f_ = fo('step 5 sol')
ok('step 5 sol: the zeros are the ones of the question; the point is substituted for x and y, and a is -1/2', n2_ == [r0_, s0_] and a0_ == sp.Rational(-1, 2) == sp.Rational(str(B.S5['a'])) and f_[2] == '%s = a(0 + %s)(0 - %s)' % (y0_, -r0_, s0_)
   and same(lhs('step 5 sol', 3, 0), (0 - r0_) * (0 - s0_) * U['a']) and lhs('step 5 sol', 3, 1) == y0_ and f_[5] == r'y = -\dfrac{1}{2}(x + %s)(x - %s)' % (-r0_, s0_), f_)
says('step 5 sol', PIECES['step 5 sol'], 'zeros at $-4$ and $2$, and the point $(0, 4)$', 'the parabola opens %s, which matches a %s value of $a$' % (('downward', 'negative') if a0_ < 0 else ('upward', 'positive')),
     'Step 1: write a factor for each zero.', 'Step 2: use the point.', 'Step 3: write the equation.')
w_ = (X_ - r0_) * (X_ - s0_); n_ = piece('step 5 trap', [-8], Holds(y=w_))
ok('step 5 trap: the parabola with a = 1 has the same zeros and crosses the y-axis at -8', zeros(w_) == zeros(q_) and w_.subs(X_, 0) == n_[0] != y0_ and fo('step 5 trap') == ['y = (x + %s)(x - %s)' % (-r0_, s0_)], w_.subs(X_, 0))
says('step 5 trap', PIECES['step 5 trap'], 'That parabola has the same zeros, but it crosses the $y$-axis at', 'The $y$-intercept gives the value of $a$')
p_ = first('step 5 quick check q'); z_ = zeros(p_); piece('step 5 quick check q', [], Is(p_)); n_ = piece('step 5 quick check exp', [6, -1, -1])
ok('step 5 quick check: the zeros are 6 and -1, and -1 is the lesser', sorted(n_[:2]) == z_ and n_[2] == min(z_) and is_factored(p_), z_)
says('step 5 quick check', quick(5)['q'], 'has two zeros. The lesser zero is'); says('step 5 quick check', quick(5)['exp'], 'The zeros are $6$ and $-1$, and the lesser one is $-1$')
typed('step 5 quick check', quick(5)['accept'], min(z_), ['-1', '-1.0', '−1'], ['1', '6', '-6', '5'])

# Step 6: a greatest area
piece('step 6 rule', []); says('step 6 rule', PIECES['step 6 rule'], 'the vertex is halfway between the two zeros'); piece('step 6 say', [])
q_ = first('step 6 prob'); n_ = piece('step 6 prob', [120], Is(q_)); fence_ = n_[0]; z_ = zeros(q_); xv_, yv_, up_ = vertex(q_)
ok('step 6 prob: two sides of x feet and a third side that uses the rest of the 120 feet of fence', same(q_, X_ * (fence_ - 2 * X_)) and fo('step 6 prob') == ['x(%s - 2x)' % fence_], q_)
says('step 6 prob', PIECES['step 6 prob'], 'fenced on three sides, with a wall as its fourth side', 'each of the two sides that meet the wall is $x$ feet long', 'What is the greatest possible area of the garden?')
n_ = piece('step 6 sol', [120, 0], Is(q_), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[1]]), Eq('x', [xv_]), Is(yv_, sides=3)); f_ = fo('step 6 sol')
ok('step 6 sol: zeros at 0 and 60, a vertex halfway between at 30, and a greatest area of 1,800', z_ == [0, 60] and (xv_, yv_, up_) == (30, 1800, False) and n_ == [fence_, 0] and f_[0] == fo('step 6 prob')[0]
   and f_[4] == r'x = \dfrac{%s + %s}{2} = %s' % (z_[0], z_[1], xv_) and f_[5] == r'%s(%s - 2 \cdot %s) = %s \cdot %s = %s' % (xv_, fence_, xv_, xv_, fence_ - 2 * xv_, num_tex(yv_)), (z_, xv_, yv_, f_[4:]))
says('step 6 sol', PIECES['step 6 sol'], 'It is halfway between the zeros', 'Step 1: find the zeros.', 'Step 2: find the vertex.', 'Step 3: find the area.', 'square feet')
sq_ = rsolve(X_ - (fence_ - 2 * X_), 'x'); n_ = piece('step 6 trap', [30], Eq('x', sq_), Is(q_.subs(X_, sq_[0]), sides=2))
ok('step 6 trap: 30 is the side at the vertex; a square garden has sides of 40 and a smaller area, 1,600', n_[0] == xv_ and sq_ == [40] and q_.subs(X_, sq_[0]) == 1600 < yv_
   and fo('step 6 trap')[1] == r'%s \cdot %s = %s' % (sq_[0], fence_ - 2 * sq_[0], num_tex(q_.subs(X_, sq_[0]))), fo('step 6 trap'))
says('step 6 trap', PIECES['step 6 trap'], 'which is the length of a side and not the area', 'has an area of only')
q_ = lhs('step 6 quick check q', 0, 1); xv_, yv_, up_ = vertex(q_); piece('step 6 quick check q', [], Holds(y=q_)); piece('step 6 quick check exp', [], Eq('x', [xv_]), Eq('y', [yv_]))
ok('step 6 quick check: the vertex is at x = -2, where y is 5, the least value', (xv_, yv_, up_) == (-2, 5, True) and side_text('step 6 quick check q', 0, 1) == std_text(q_)
   and fo('step 6 quick check exp') == ['x = %s = %s' % (vertex_text(q_, dot=True), xv_), 'y = %s = %s' % (at_text(q_, xv_), yv_)], fo('step 6 quick check exp'))
says('step 6 quick check', quick(6)['q'], 'The %s value of' % ('least' if up_ else 'greatest'))
typed('step 6 quick check', quick(6)['accept'], yv_, ['5', '5.0'], ['-2', '9', '21', '-5', '2'])

# Step 7: a rational expression
piece('step 7 rule', []); says('step 7 rule', PIECES['step 7 rule'], 'factor the numerator and the denominator, then cancel common factors'); piece('step 7 say', [])
r0_ = first('step 7 prob'); tt_, bb_ = frac_parts(fo('step 7 prob')[0]); top_, bot_ = obj(tt_), obj(bb_); cf_ = common(top_, bot_)
piece('step 7 prob', [], Is(r0_)); says('step 7 prob', PIECES['step 7 prob'], 'Simplify', 'Which values of $x$ are not allowed?')
n_ = piece('step 7 sol', [0], Is(r0_), Is(top_, True, 2), Is(bot_, True, 2), Is(r0_, sides=2), Eq('x', [zeros(bot_)[1]]), Eq('x', [zeros(bot_)[0]])); f_ = fo('step 7 sol')
ok('step 7 sol: the top and the bottom are factored, the common factor x + 4 is cancelled, and the result is in lowest terms', same(cf_, X_ + 4) and f_[0] == fo('step 7 prob')[0] and side_text('step 7 sol', 1, 0) == tt_ and side_text('step 7 sol', 2, 0) == bb_
   and side_text('step 7 sol', 3, 0) == r'\dfrac{%s}{%s}' % (side_text('step 7 sol', 1, 1), side_text('step 7 sol', 2, 1)) and lowest(side_text('step 7 sol', 3, 1))
   and frac_parts(side_text('step 7 sol', 3, 1)) == (std_text(sp.cancel(top_ / cf_)), std_text(sp.cancel(bot_ / cf_))), f_)
ok('step 7 sol: the original denominator is zero at 4 and at -4', zeros(bot_) == [-4, 4] and n_ == [0], zeros(bot_))
says('step 7 sol', PIECES['step 7 sol'], 'The original denominator is $0$ at', 'so neither value is allowed', 'Step 1: factor the numerator.', 'Step 2: factor the denominator.', 'Step 3: cancel the common factor.')
piece('step 7 trap', [], Is(X_ ** 2), Is(X_ ** 2))
ok('step 7 trap: both the top and the bottom start with x^2, and dropping those terms does not give the same expression', coeffs(top_)[0] == coeffs(bot_)[0] == 1 and not same(sp.cancel((top_ - X_ ** 2) / (bot_ - X_ ** 2)), r0_))
says('step 7 trap', PIECES['step 7 trap'], 'Those are terms, not factors, so they do not cancel')
e_ = first('step 7 quick check q'); k0_ = sp.cancel(e_ / X_ ** 2)
n_ = piece('step 7 quick check q', [0], Is(e_), Is(K_ * X_ ** 2)); piece('step 7 quick check exp', [], Is(e_, sides=2), Eq('k', [k0_]))
ok('step 7 quick check: the fraction is 4 times x squared', k0_ == 4 and fo('step 7 quick check exp') == ['%s = %sx^2' % (fo('step 7 quick check q')[0], k0_), 'k = %s' % k0_] and fo('step 7 quick check q')[1] == 'kx^2', fo('step 7 quick check exp'))
says('step 7 quick check', quick(7)['q'], 'When $x$ is not $0$', 'The value of $k$ is')
typed('step 7 quick check', quick(7)['accept'], k0_, ['4', '4.0'], ['6', '2', '16', '3', '4x^2'])

# Step 8: an absolute value inequality
k3_ = dict(k=3); in_ = ineq_set(fo('step 8 rule')[0], 'x', k3_)
piece('step 8 rule', [], Ineq('x', in_, k3_), Ineq('x', in_, k3_))
ok('step 8 rule: with k = 3 the two inequalities describe the numbers between -3 and 3; both are in the formula box of Rule 8', in_ == between(-3, 3) and all(f_ in fo('rule 8') for f_ in fo('step 8 rule')), in_)
says('step 8 rule', PIECES['step 8 rule'], r'$|x| \lt k$ means $-k \lt x \lt k$'); piece('step 8 say', [])
set_ = ineq_set(fo('step 8 prob')[0], 'x'); lo_, hi_ = sorted(set_.boundary); m_ = re.fullmatch(r'\|(\d+)x - (\d+)\| \\leq (\d+)', fo('step 8 prob')[0])
ok('step 8 prob: an inequality of the form |mx - c| <= d', m_ is not None, fo('step 8 prob'))
mm_, cc_, dd_ = (int(v) for v in m_.groups())
piece('step 8 prob', [], Ineq('x', set_)); says('step 8 prob', PIECES['step 8 prob'], 'Solve', 'The number line above shows the solutions')
ok('step 8 prob: the solutions are the numbers from -2 to 5, ends included, as on the number line of the figure', set_ == between(-2, 5, True) == between(B.S8['lo'], B.S8['hi'], True), set_)
n_ = piece('step 8 sol', [3, 2, 7], Ineq('x', set_), Ineq('x', set_), Ineq('x', set_), Ineq('x', set_), Eq('x', [0]), Is(sp.Abs(mm_ * 0 - cc_), sides=2)); f_ = fo('step 8 sol')
ok('step 8 sol: the three lines are the inequality without bars, then with 3 added, then divided by 2', n_ == [cc_, mm_, dd_] and f_[0] == fo('step 8 prob')[0]
   and f_[1:4] == [r'-%s \leq %sx - %s \leq %s' % (dd_, mm_, cc_, dd_), r'%s \leq %sx \leq %s' % (-dd_ + cc_, mm_, dd_ + cc_), r'%s \leq x \leq %s' % (lo_, hi_)], f_[1:4])
ok('step 8 sol: the check uses 0, which is a solution, and 3 is less than 7', 0 in set_ and f_[5] == r'|%s \cdot 0 - %s| = %s' % (mm_, cc_, abs(-cc_)) and abs(-cc_) < dd_, f_[5])
says('step 8 sol', PIECES['step 8 sol'], 'Step 1: write it without the bars.', 'Step 2: add $3$ to all three parts.', 'Step 3: divide by $2$.', 'which is less than $7$')
one_ = ineq_set(fo('step 8 trap')[0], 'x'); t0_ = sp.Integer(-10)
piece('step 8 trap', [], Ineq('x', below(hi_, True)), Ineq('x', below(hi_, True)), Eq('x', [t0_]), Is(sp.Abs(mm_ * t0_ - cc_), sides=2))
ok('step 8 trap: the right half alone allows -10, which is not a solution: its absolute value is 23', one_ == below(hi_, True) and t0_ in one_ and t0_ not in set_ and sp.Abs(mm_ * t0_ - cc_) == 23 > dd_
   and fo('step 8 trap') == [r'%sx - %s \leq %s' % (mm_, cc_, dd_), r'x \leq %s' % hi_, 'x = %s' % t0_, r'|%s \cdot (%s) - %s| = %s' % (mm_, t0_, cc_, 23)], fo('step 8 trap'))
says('step 8 trap', PIECES['step 8 trap'], 'and leaves out the left end', 'would pass that test, but')
e_ = zero_form('step 8 quick check q'); z_ = zeros(e_); piece('step 8 quick check q', [], Eq('x', z_))
n_ = piece('step 8 quick check exp', [-14], Eq('x', [z_[1]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[0]]))
ok('step 8 quick check: the solutions are -14 and 4; the two cases are 9 and -9', z_ == [-14, 4] and n_[0] == min(z_) and lhs('step 8 quick check exp', 0, 1) == lhs('step 8 quick check q', 0, 1) == -lhs('step 8 quick check exp', 2, 1), z_)
says('step 8 quick check', quick(8)['q'], 'has two solutions. The lesser solution is'); says('step 8 quick check', quick(8)['exp'], 'The lesser solution is $-14$')
typed('step 8 quick check', quick(8)['accept'], min(z_), ['-14', '-14.0', '−14'], ['14', '4', '-4', '9'])

# Step 9: where a line meets a parabola
piece('step 9 rule', []); says('step 9 rule', PIECES['step 9 rule'], 'set the two expressions for $y$ equal, solve for $x$, then find $y$'); piece('step 9 say', [])
line_, par_ = lhs('step 9 prob', 0, 1), lhs('step 9 prob', 1, 1); e_, z_, pts_ = meet(line_, par_)
piece('step 9 prob', [], Holds(y=line_), Holds(y=par_)); says('step 9 prob', PIECES['step 9 prob'], 'meets the parabola', 'at two points. What are the coordinates of the two points?')
piece('step 9 sol', [], Holds(y=line_), Holds(y=par_), Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('y', [pts_[1][1]]), Eq('y', [pts_[0][1]]), Is(pts_[1]), Is(pts_[0]),
      Is(pts_[1][1], sides=2), Is(pts_[0][1], sides=2)); f_ = fo('step 9 sol')
ok('step 9: the graphs meet at (-2, -1) and (4, 11), and both points are on both graphs', z_ == [-2, 4] and pts_ == [sp.Tuple(-2, -1), sp.Tuple(4, 11)] and all(par_.subs(X_, pt[0]) == pt[1] for pt in pts_)
   and sp.degree(par_, X_) == 2 and sp.degree(line_, X_) == 1 and fo('step 9 prob') == ['y = ' + std_text(line_), 'y = ' + std_text(par_)], pts_)
ok('step 9 sol: the given, the expressions set equal, each y written out from the line, and the check written out from the parabola', f_[:2] == fo('step 9 prob') and f_[2] == set_equal(par_, line_)
   and f_[7:9] == ['y = %s = %s' % (line_text(line_, pt[0]), pt[1]) for pt in (pts_[1], pts_[0])] and f_[11:] == ['%s = %s' % (at_text(par_, pt[0]), pt[1]) for pt in (pts_[1], pts_[0])], f_)
says('step 9 sol', PIECES['step 9 sol'], 'Step 1: set the expressions equal.', 'Step 2: get zero on one side.', 'Step 3: factor.', 'Step 4: find $y$ from the line.', 'The points are', 'the parabola gives',
     'so $x = %s$ or $x = %s$' % (z_[1], z_[0]))
piece('step 9 trap', [], Eq('x', [z_[1]]), Eq('x', [z_[0]]))
says('step 9 trap', PIECES['step 9 trap'], 'Those are the $x$-coordinates', 'The question asks for the points, so each one needs its $y$-coordinate')
line_, par_ = lhs('step 9 quick check q', 0, 1), lhs('step 9 quick check q', 1, 1); e_, z_, pts_ = meet(line_, par_)
piece('step 9 quick check q', [], Holds(y=line_), Holds(y=par_)); n_ = piece('step 9 quick check exp', [5], Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]))
ok('step 9 quick check: the graphs meet where x is -2 and where x is 5, and 5 is the greater', z_ == [-2, 5] and n_ == [max(z_)] and len(pts_) == 2 and fo('step 9 quick check exp')[0] == set_equal(par_, line_)
   and fo('step 9 quick check q') == ['y = ' + std_text(line_), 'y = ' + std_text(par_)], z_)
says('step 9 quick check', quick(9)['q'], 'at two points. The greater of the two $x$-coordinates is'); says('step 9 quick check', quick(9)['exp'], 'The greater one is $%s$' % max(z_))
typed('step 9 quick check', quick(9)['accept'], max(z_), ['5', '5.0'], ['-2', '2', '-5', '15', '3', '10'])

# Step 10: two remainders
piece('step 10 rule', [], Is(X_ - a_), Eq('x', [LETTERS['a']], where=dict(a=LETTERS['a'])))
ok('step 10 rule: the first row of the formula box of Rule 10', plain(S[9]['rule']) == frows(10)['remainder'], S[9]['rule'])
piece('step 10 say', [])
p_, d1_, d2_ = (first('step 10 prob', k) for k in range(3)); v1_, v2_ = zeros(d1_)[0], zeros(d2_)[0]; r1_, r2_ = sp.rem(p_, d1_, X_), sp.rem(p_, d2_, X_)
piece('step 10 prob', [], Is(p_), Is(d1_), Is(d2_)); says('step 10 prob', PIECES['step 10 prob'], 'What is the remainder when', 'What is the remainder when the same polynomial is divided by')
n_ = piece('step 10 sol', [0, 0, 7, -14], Is(p_), Is(d1_), Is(d2_), Is(d1_), Eq('x', [v1_]), Is(r1_, sides=3), Is(d2_), Eq('x', [v2_]), Is(r2_, sides=3)); f_ = fo('step 10 sol')
ok('step 10: dividing by x - 2 leaves 7 and dividing by x + 1 leaves -14; each is the value at the zero of its divisor', (v1_, v2_) == (2, -1) and (r1_, r2_) == (7, -14) == (p_.subs(X_, v1_), p_.subs(X_, v2_)) and n_ == [0, 0, r1_, r2_]
   and sp.degree(p_, X_) == 3, (r1_, r2_))
ok('step 10 sol: the given, and each substitution written out term by term, then as numbers', f_[:3] == fo('step 10 prob') and f_[0] == std_text(p_) and f_[5] == '%s = %s = %s' % (at_text(p_, v1_), terms_at(p_, v1_), r1_)
   and f_[8] == '%s = %s = %s' % (at_text(p_, v2_), terms_at(p_, v2_), r2_), f_)
says('step 10 sol', PIECES['step 10 sol'], 'Step 1: find the number for the first divisor.', 'Step 2: substitute.', 'Step 3: find the number for the second divisor.', 'Step 4: substitute.',
     'The remainders are $%s$ and $%s$' % (r1_, r2_))
n_ = piece('step 10 trap', [0, -1], Eq('x', [-v2_], left=True), Is(d2_), Eq('x', [v2_]))
ok('step 10 trap: the divisor x + 1 is zero at -1; substituting 1 gives a different number', n_ == [0, v2_] and p_.subs(X_, -v2_) != r2_ and fo('step 10 trap')[0] == 'x = %s' % (-v2_), p_.subs(X_, -v2_))
says('step 10 trap', PIECES['step 10 trap'], 'so $-1$ is the number to substitute')
p_, dv_ = first('step 10 quick check q', 0), first('step 10 quick check q', 1); v_ = zeros(dv_)[0]; rem_ = sp.rem(p_, dv_, X_)
n_ = piece('step 10 quick check q', [10], Is(p_), Is(dv_)); ks_ = rsolve(rem_ - n_[0], 'k')
piece('step 10 quick check exp', [], Eq('x', [v_]), Eq('k', ks_), Eq('k', ks_))
ok('step 10 quick check: the remainder is k + 4, which is 10 only for k = 6', same(rem_, K_ + 4) and ks_ == [6] and sp.rem(p_.subs(K_, ks_[0]), dv_, X_) == n_[0] and v_ == 1
   and fo('step 10 quick check exp')[1] == '1 + k + 3 = %s' % n_[0] and same(lhs('step 10 quick check exp', 1, 0), p_.subs(X_, v_)), (rem_, ks_))
says('step 10 quick check', quick(10)['q'], 'the remainder is $10$. The value of $k$ is')
typed('step 10 quick check', quick(10)['accept'], ks_[0], ['6', '6.0'], ['-6', '7', '14', '10', '4'])

ok('worked examples: the first six are starred, and each is named for its rule', [s['ess'] for s in S] == [True] * 6 + [False] * 4 and B.LAST_STARRED_STEP_INDEX == 5
   and [s['name'] for s in S] == ['Rule %d: %s' % (k + 1, nm) for k, nm in enumerate(re.findall(r'Rule \d+</span><span class="rname">(.*?)</span>', RU))])
ok('worked examples: the figures', [s.get('fig') for s in S] == [None, None, None, None, 's5', None, None, 's8', None, None])

# ───────────────────────── 5. skill practice ─────────────────────────
def sq(sec, k):
    return 'skill %s%d q' % (sec, k)


def sx(sec, k):
    return 'skill %s%d exp' % (sec, k)


def key(sec, k, value, good, bad):
    """The typed key of a skill item is the value that this script worked out; other ways to type it pass, and near misses do not."""
    typed('skill %s%d' % (sec, k), item(sec, k)['accept'], value, good, bad)
    ok('skill %s%d: one key' % (sec, k), len(item(sec, k)['accept']) == 1, item(sec, k)['accept'])


# A. multiplying and factoring
p_ = lhs(sq('A', 1), 0, 0); b0_ = coeffs(p_)[1]; four_ = each_by_each(*groups(side_text(sq('A', 1), 0, 0)))
piece(sq('A', 1), [], Eq('b', [b0_])); piece(sx('A', 1), [], Is(p_, sides=2), Is(b0_ * X_, sides=2))
ok('skill A1: the four products in order, and the two middle products, which add to 4x', fo(sx('A', 1)) == ['%s = %s' % (side_text(sq('A', 1), 0, 0), fmt_terms(four_)), '%s = %s' % (fmt_terms(four_[1:3]), fmt_terms([(b0_, 1)]))]
   and side_text(sq('A', 1), 0, 1) == 'x^2 + bx - 12' and coeffs(p_)[2] == -12, fo(sx('A', 1)))
says('skill A1', PIECES[sq('A', 1)], 'The value of $b$ is'); key('A', 1, b0_, ['4', '4.0'], ['-4', '8', '-12', '4x'])
p_ = first(sq('A', 2)); g_ = terms_of(groups(fo(sq('A', 2))[0])[0]); piece(sq('A', 2), [], Is(p_)); n_ = piece(sx('A', 2), [-5], Is(p_, sides=2), Is(g_[0][0] * X_))
ok('skill A2: the square in standard form; its middle coefficient is twice the product of 3 and -5', fo(sx('A', 2))[0] == '%s = %s' % (fo(sq('A', 2))[0], std_text(p_)) and g_ == [(3, 1), (n_[0], 0)] and coeffs(p_)[1] == 2 * g_[0][0] * g_[1][0] == -30, g_)
says('skill A2', PIECES[sq('A', 2)], 'The coefficient of $x$ in'); says('skill A2', PIECES[sx('A', 2)], 'The middle term is twice the product of $3x$ and $-5$')
key('A', 2, coeffs(p_)[1], ['-30', '-30.0', '−30'], ['30', '-15', '-25', '15', '9'])
p_ = lhs(sq('A', 3), 0, 0); z_ = zeros(p_); c0_ = [-v for v in z_ if '(x + %s)' % (-v) not in side_text(sq('A', 3), 0, 1)]
ok('skill A3: the factor that is given belongs to one zero, and c belongs to the other', len(c0_) == 1 and len(z_) == 2, (z_, c0_))
piece(sq('A', 3), [], Eq('c', c0_)); n_ = piece(sx('A', 3), [36, 13, 4, 9], Is(p_, True, 2)); two_numbers('skill A3', p_, n_)
ok('skill A3: the factoring of the question with the value of c in it', fo(sx('A', 3))[0] == fo(sq('A', 3))[0].replace('c', str(c0_[0])) and side_text(sq('A', 3), 0, 0) == std_text(p_), fo(sx('A', 3)))
says('skill A3', PIECES[sx('A', 3)], 'Two numbers that multiply to $%s$ and add to $%s$ are $%s$ and $%s$' % tuple(n_)); says('skill A3', PIECES[sq('A', 3)], 'The value of $c$ is')
key('A', 3, c0_[0], ['9', '9.0'], ['-9', '4', '13', '36', '-4'])
it_ = item('A', 4); p_ = first(sq('A', 4)); o_ = [obj(formulas(o)[0]) for o in it_['opts']]; fac_ = [f for f, _ in sp.factor_list(p_)[1]]
piece(sq('A', 4), [], Is(p_)); piece(sx('A', 4), [], Is(p_, True, 2), Is(o_[it_['correct']]), *[Is(v) for v in (X_ + 5, X_ - 5, X_ + 8)])
ok('skill A4: four different choices, each a single formula; only the keyed one divides the polynomial', it_.get('mc') is True and len(o_) == 4 and len(set(o_)) == 4 and all(o.strip() == '$%s$' % formulas(o)[0] for o in it_['opts'])
   and [sp.rem(p_, o, X_) == 0 for o in o_] == [k == it_['correct'] for k in range(4)], o_)
ok('skill A4: the explanation names the keyed factor and the other factor, and two choices that are not factors', set_same(fac_, [first(sx('A', 4), 1), first(sx('A', 4), 2)]) and first(sx('A', 4), 3) in o_ and first(sx('A', 4), 4) in o_
   and first(sx('A', 4), 3) not in fac_ and first(sx('A', 4), 4) not in fac_ and fo(sq('A', 4))[0] == std_text(p_) == side_text(sx('A', 4), 0, 0), fac_)
says('skill A4', PIECES[sq('A', 4)], 'Which of the following is a factor of'); says('skill A4', PIECES[sx('A', 4)], 'so $x - 8$ is a factor. The other factor is $x + 5$, not $x - 5$ or $x + 8$')

# B. solving quadratic equations
e_ = zero_form(sq('B', 1)); z_ = zeros(e_); piece(sq('B', 1), [], Std0(e_)); piece(sx('B', 1), [], Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]))
ok('skill B1: the solutions are -4 and 7', z_ == [-4, 7], z_); says('skill B1', PIECES[sq('B', 1)], 'The positive solution of'); key('B', 1, max(z_), ['7', '7.0'], ['-4', '4', '-7', '28', '3'])
e_ = zero_form(sq('B', 2)); z_ = zeros(e_); piece(sq('B', 2), [], Std0(e_)); n_ = piece(sx('B', 2), [3, 9], Fact0(e_), Is(sum(z_), sides=2))
ok('skill B2: the solutions are 3 and 9, and their sum is 12, the opposite of the coefficient of x', z_ == n_ and sum(z_) == 12 == -coeffs(e_)[1] and fo(sx('B', 2))[1] == '%s + %s = %s' % (z_[0], z_[1], sum(z_)), z_)
says('skill B2', PIECES[sq('B', 2)], 'The sum of the two solutions of'); key('B', 2, sum(z_), ['12', '12.0'], ['-12', '27', '6', '3', '9'])
e_ = zero_form(sq('B', 3)); z_ = zeros(e_); piece(sq('B', 3), [], Eq('x', z_)); piece(sx('B', 3), [], Std0(e_), Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('skill B3: the solutions are 0 and 10', z_ == [0, 10], z_); says('skill B3', PIECES[sq('B', 3)], 'has two solutions. The greater solution is'); key('B', 3, max(z_), ['10', '10.0'], ['0', '-10', '100', '5'])
e_ = zero_form(sq('B', 4)); z_ = zeros(e_); piece(sq('B', 4), [], Std0(e_)); piece(sx('B', 4), [], Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]))
ok('skill B4: the solutions are -4 and 5/2', z_ == [-4, sp.Rational(5, 2)] and fo(sx('B', 4))[1] == r'x = \dfrac{5}{2}', z_); says('skill B4', PIECES[sq('B', 4)], 'The negative solution of')
key('B', 4, min(z_), ['-4', '-4.0', '−4'], ['4', '2.5', '-2.5', '-5', '5/2'])

# C. the quadratic formula and the discriminant
e_ = zero_form(sq('C', 1)); a0_, b0_, c0_ = coeffs(e_); d0_ = disc(e_); piece(sq('C', 1), [], Std0(e_)); piece(sx('C', 1), [], Is(d0_, sides=3))
ok('skill C1: the discriminant is written out with the coefficients, and it is 52', d0_ == 52 and fo(sx('C', 1)) == [disc_text(e_) + ' = %s + %s = %s' % (b0_ ** 2, -4 * a0_ * c0_, d0_)], fo(sx('C', 1)))
says('skill C1', PIECES[sq('C', 1)], 'The discriminant of'); key('C', 1, d0_, ['52', '52.0'], ['-44', '44', '4', '-52', '48'])
e_ = zero_form(sq('C', 2)); d0_ = disc(e_); piece(sq('C', 2), [], Std0(e_)); piece(sx('C', 2), [], Is(d0_, sides=2))
ok('skill C2: the discriminant is written out with the coefficients; it is -8, and the equation has no real solutions', d0_ == -8 and zeros(e_) == [] and fo(sx('C', 2)) == [disc_text(e_) + ' = %s' % d0_], fo(sx('C', 2)))
says('skill C2', PIECES[sq('C', 2)], 'The number of real solutions of'); says('skill C2', PIECES[sx('C', 2)], 'It is %s, so there are no real solutions' % kind_of(d0_))
key('C', 2, len(zeros(e_)), ['0', '0.0'], ['1', '2', '-8', '8'])
e_ = zero_form(sq('C', 3)); dk_ = sp.discriminant(e_, X_); cs_ = rsolve(dk_, 'c')
ok('skill C3: the discriminant is zero only for c = 36, and then the equation has exactly one solution', cs_ == [36] and len(zeros(e_.subs(U['c'], cs_[0]))) == 1 and all(len(zeros(e_.subs(U['c'], v))) != 1 for v in (35, 37, 0, -36)), cs_)
piece(sq('C', 3), [], Eq('x', zeros(e_.subs(U['c'], cs_[0])), where=dict(c=cs_[0]))); n_ = piece(sx('C', 3), [0], Eq('c', cs_), Eq('c', cs_), Eq('c', cs_))
ok('skill C3: the first line of the explanation is the discriminant, set to 0', same(lhs(sx('C', 3), 0, 0), dk_) and lhs(sx('C', 3), 0, 1) == 0 and side_text(sq('C', 3), 0, 0) == 'x^2 + 12x + c', fo(sx('C', 3)))
says('skill C3', PIECES[sq('C', 3)], 'has exactly one real solution. The value of $c$ is'); says('skill C3', PIECES[sx('C', 3)], 'The discriminant must be $0$')
key('C', 3, cs_[0], ['36', '36.0'], ['144', '6', '-36', '12', '-6'])
e_ = zero_form(sq('C', 4)); a0_, b0_, c0_ = coeffs(e_); d0_ = disc(e_); rp_, rm_ = pm_roots(e_); mid_ = (rp_ + rm_) / 2; k0_ = sp.expand((rp_ - mid_) ** 2)
ok('skill C4: the solutions are 1 plus or minus the square root of 12', mid_ == 1 and k0_ == 12 and d0_ == 48, (mid_, k0_))
piece(sq('C', 4), [], Std0(e_), PM(rp_, rm_, where=dict(k=k0_))); piece(sx('C', 4), [], Is(d0_, sides=2), PM(rp_, rm_, 'x'), Is(sp.sqrt(d0_), sides=2), PM(rp_, rm_))
ok('skill C4: the discriminant, the formula with -b, the discriminant and 2a, and the simplified form', fo(sx('C', 4)) == [disc_text(e_) + ' = %s' % d0_, r'x = \dfrac{%s \pm \sqrt{%s}}{%s}' % (-b0_, d0_, 2 * a0_),
   r'\sqrt{%s} = 2\sqrt{%s}' % (d0_, d0_ // 4), r'%s \pm \sqrt{%s}' % (mid_, k0_)] and fo(sq('C', 4))[1] == r'%s \pm \sqrt{k}' % mid_, fo(sx('C', 4)))
says('skill C4', PIECES[sq('C', 4)], 'The value of $k$ is'); key('C', 4, k0_, ['12', '12.0'], ['48', '3', '24', '11', '-12'])

# D. zeros, maximum and minimum
p_ = first(sq('D', 1)); z_ = zeros(p_); piece(sq('D', 1), [], Is(p_)); n_ = piece(sx('D', 1), [-9, 4], Is(sum(z_), sides=2))
ok('skill D1: the zeros are -9 and 4, and their sum is -5', z_ == n_ and is_factored(p_) and fo(sx('D', 1)) == ['%s + %s = %s' % (z_[0], z_[1], sum(z_))] and sum(z_) == -5, z_)
says('skill D1', PIECES[sq('D', 1)], 'has two zeros. Their sum is'); key('D', 1, sum(z_), ['-5', '-5.0', '−5'], ['5', '-36', '13', '-13'])
q_ = sp.Rational(str(B.FD2['a'])) * (X_ - B.FD2['r']) * (X_ - B.FD2['s']); z_ = zeros(q_); xv_ = vertex(q_)[0]; n_ = piece(sq('D', 2), [-2, 6]); piece(sx('D', 2), [], Is(xv_, sides=2))
ok('skill D2: the parabola of the figure crosses the x-axis at -2 and 6, and its vertex is halfway between, at x = 2', z_ == n_ and xv_ == 2 and fo(sx('D', 2)) == [r'\dfrac{%s + %s}{2} = %s' % (z_[0], z_[1], xv_)] and item('D', 2).get('fig') == 'f_d2', (z_, xv_))
says('skill D2', PIECES[sq('D', 2)], 'The parabola below crosses the $x$-axis at $-2$ and at $6$', 'The $x$-coordinate of its vertex is'); says('skill D2', PIECES[sx('D', 2)], 'The vertex is halfway between the two crossings')
key('D', 2, xv_, ['2', '2.0'], ['4', '-4', '8', '-2', '6'])
q_ = lhs(sq('D', 3), 0, 1); xv_, yv_, up_ = vertex(q_); piece(sq('D', 3), [], Holds(y=q_)); piece(sx('D', 3), [], Eq('x', [xv_]), Eq('y', [yv_]))
ok('skill D3: the vertex is at x = 7, where y is 19, the greatest value', (xv_, yv_, up_) == (7, 19, False) and side_text(sq('D', 3), 0, 1) == std_text(q_)
   and fo(sx('D', 3)) == ['x = %s = %s' % (vertex_text(q_, dot=True), xv_), 'y = %s = %s' % (at_text(q_, xv_), yv_)], fo(sx('D', 3)))
says('skill D3', PIECES[sq('D', 3)], 'The %s value of' % ('least' if up_ else 'greatest')); key('D', 3, yv_, ['19', '19.0'], ['7', '-30', '117', '-19', '79'])
q_ = lhs(sq('D', 4), 0, 1); tv_, hv_, up_ = vertex(q_, 't'); piece(sq('D', 4), [], Holds(h=q_)); piece(sx('D', 4), [], Eq('t', [tv_]))
ok('skill D4: the maximum height comes at t = 5; the height there is 400, which is not the answer', (tv_, hv_, up_) == (5, 400, False) and fo(sx('D', 4)) == ['t = %s = %s' % (vertex_text(q_, 't', dot=True), tv_)] and side_text(sq('D', 4), 0, 1) == std_text(q_, 't'), (tv_, hv_))
says('skill D4', PIECES[sq('D', 4)], 'The number of seconds that the rocket takes to reach its maximum height is', '$t$ seconds after it is launched'); says('skill D4', PIECES[sx('D', 4)], 'The question asks for the time, not for the height')
key('D', 4, tv_, ['5', '5.0'], ['400', '10', '-5', '160', '0'])

# E. rational expressions and absolute value
e_ = first(sq('E', 1)); tt_, bb_ = frac_parts(fo(sq('E', 1))[0]); c0_ = sp.expand(X_ - sp.cancel(e_)); n_ = piece(sq('E', 1), [-6], Is(e_), Is(X_ - U['c'])); piece(sx('E', 1), [], Is(e_, sides=3))
ok('skill E1: the fraction is x - 6 wherever its denominator is not zero, and the denominator is zero at -6', c0_ == 6 and zeros(obj(bb_)) == n_ and fo(sq('E', 1))[1] == 'x - c'
   and sides_of(fo(sx('E', 1))[0]) == [fo(sq('E', 1))[0], r'\dfrac{(x + 6)(x - 6)}{%s}' % bb_, 'x - %s' % c0_] and same(obj('(x + 6)(x - 6)'), obj(tt_)), fo(sx('E', 1)))
says('skill E1', PIECES[sq('E', 1)], 'When $x$ is not $-6$', 'The value of $c$ is'); key('E', 1, c0_, ['6', '6.0'], ['-6', '36', '0', '12'])
e_ = first(sq('E', 2)); tt_, bb_ = frac_parts(fo(sq('E', 2))[0]); bot_ = obj(bb_); z_ = zeros(bot_); piece(sq('E', 2), [], Is(e_), Eq('x', [z_[0]])); n_ = piece(sx('E', 2), [0], Is(bot_, True, 2), Eq('x', [z_[0]]), Eq('x', [z_[1]]))
ok('skill E2: the denominator is zero at 0 and at 5, and the numerator is not zero at either', z_ == [0, 5] and all(obj(tt_).subs(X_, v) != 0 for v in z_) and side_text(sx('E', 2), 0, 0) == bb_ and n_ == [0], z_)
says('skill E2', PIECES[sq('E', 2)], 'is undefined at $x = 0$ and at one other value of $x$. That value is'); key('E', 2, z_[1], ['5', '5.0'], ['0', '-5', '-2', '2'])
e_ = zero_form(sq('E', 3)); z_ = zeros(e_); piece(sq('E', 3), [], Eq('x', z_)); piece(sx('E', 3), [], Eq('x', [z_[1]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[0]]))
ok('skill E3: the solutions are -4 and 16; the two cases are 10 and -10', z_ == [-4, 16] and lhs(sx('E', 3), 0, 1) == lhs(sq('E', 3), 0, 1) == -lhs(sx('E', 3), 2, 1) and side_text(sx('E', 3), 0, 0) == side_text(sx('E', 3), 2, 0) == 'x - 6', z_)
says('skill E3', PIECES[sq('E', 3)], 'The greater solution of'); key('E', 3, max(z_), ['16', '16.0'], ['-4', '4', '-16', '10'])
set_ = ineq_set(fo(sq('E', 4))[0], 'x'); lo_, hi_ = sorted(set_.boundary); piece(sq('E', 4), [], Ineq('x', set_), Ineq('x', set_, dict(a=lo_))); n_ = piece(sx('E', 4), [1], Ineq('x', set_), Ineq('x', set_))
ok('skill E4: the solutions are the numbers between -9 and 7', set_ == between(-9, 7) and fo(sq('E', 4))[1] == r'a \lt x \lt %s' % hi_ and fo(sx('E', 4)) == [r'-8 \lt x + %s \lt 8' % n_[0], r'%s \lt x \lt %s' % (lo_, hi_)]
   and fo(sq('E', 4))[0] == r'|x + %s| \lt 8' % n_[0], set_)
says('skill E4', PIECES[sq('E', 4)], 'The value of $a$ is'); says('skill E4', PIECES[sx('E', 4)], 'subtracting $1$ from all three parts')
key('E', 4, lo_, ['-9', '-9.0', '−9'], ['9', '-7', '7', '-8'])
# F. a line and a parabola
line_, par_ = lhs(sq('F', 1), 0, 1), lhs(sq('F', 1), 1, 1); e_, z_, pts_ = meet(line_, par_)
piece(sq('F', 1), [], Holds(y=line_), Holds(y=par_)); piece(sx('F', 1), [], Eq('x', z_), Eq('x', z_), Eq('x', [z_[1]]), Eq('x', [z_[0]]))
ok('skill F1: a horizontal line; the graphs meet where x is -4 and where x is 4', sp.sympify(line_).is_number and z_ == [-4, 4] and fo(sx('F', 1))[0] == set_equal(par_, line_) and fo(sx('F', 1))[1] == 'x^2 = %s' % (line_ - par_.subs(X_, 0))
   and fo(sq('F', 1)) == ['y = %s' % line_, 'y = ' + std_text(par_)], z_)
says('skill F1', PIECES[sq('F', 1)], 'at two points. The positive $x$-coordinate is'); key('F', 1, max(z_), ['4', '4.0'], ['-4', '16', '13', '10', '3'])
line_, par_ = lhs(sq('F', 2), 0, 1), lhs(sq('F', 2), 1, 1); e_, z_, pts_ = meet(line_, par_)
piece(sq('F', 2), [], Holds(y=line_), Holds(y=par_)); n_ = piece(sx('F', 2), [1, 4], Eq('x', z_), Std0(e_), Fact0(e_), Is(sum(z_), sides=2))
ok('skill F2: the graphs meet where x is 1 and where x is 4, and the sum is 5', z_ == n_ == [1, 4] and sum(z_) == 5 == -coeffs(e_)[1] and fo(sx('F', 2))[0] == set_equal(par_, line_) and fo(sx('F', 2))[3] == '%s + %s = %s' % (z_[0], z_[1], sum(z_))
   and fo(sq('F', 2)) == ['y = ' + std_text(line_), 'y = ' + std_text(par_)], z_)
says('skill F2', PIECES[sq('F', 2)], 'The sum of the $x$-coordinates of the two points is'); key('F', 2, sum(z_), ['5', '5.0'], ['-5', '4', '3', '-3', '1'])
line_, par_ = lhs(sq('F', 3), 0, 1), lhs(sq('F', 3), 1, 1); e_, z_, pts_ = meet(line_, par_)
piece(sq('F', 3), [], Holds(y=line_), Holds(y=par_)); piece(sx('F', 3), [], Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('y', [pts_[1][1]]))
ok('skill F3: the graphs meet at (-1, 0) and (3, 8); the point with the greater x has y = 8, written out from the line', pts_ == [sp.Tuple(-1, 0), sp.Tuple(3, 8)] and all(par_.subs(X_, pt[0]) == pt[1] for pt in pts_)
   and fo(sx('F', 3))[0] == set_equal(par_, line_) and fo(sx('F', 3))[5:] == ['x = %s' % z_[1], 'y = %s = %s' % (line_text(line_, z_[1]), pts_[1][1])] and fo(sq('F', 3)) == ['y = ' + std_text(line_), 'y = ' + std_text(par_)], pts_)
says('skill F3', PIECES[sq('F', 3)], 'The $y$-coordinate of the point with the greater $x$-coordinate is'); key('F', 3, pts_[1][1], ['8', '8.0'], ['3', '0', '-1', '4', '6'])
line_, par_ = lhs(sq('F', 4), 0, 1), lhs(sq('F', 4), 1, 1); e_, z_, pts_ = meet(line_, par_)
piece(sq('F', 4), [], Holds(y=line_), Holds(y=par_)); piece(sx('F', 4), [], Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', z_))
ok('skill F4: the discriminant is zero and the graphs meet at one point, where x is 3', disc(e_) == 0 and z_ == [3] and len(pts_) == 1 and par_.subs(X_, 3) == pts_[0][1] and fo(sx('F', 4))[0] == set_equal(par_, line_)
   and fo(sx('F', 4))[2] == '(x - 3)^2 = 0' and fo(sq('F', 4)) == ['y = ' + std_text(line_), 'y = ' + std_text(par_)], (z_, pts_))
says('skill F4', PIECES[sq('F', 4)], 'The number of points where the line'); says('skill F4', PIECES[sx('F', 4)], 'The only solution is', 'so the graphs meet at one point')
key('F', 4, len(pts_), ['1', '1.0'], ['0', '2', '3', '9'])

# G. remainders, sums and products
p_, dv_ = first(sq('G', 1), 0), first(sq('G', 1), 1); v_ = zeros(dv_)[0]; r0_ = sp.rem(p_, dv_, X_)
piece(sq('G', 1), [], Is(p_), Is(dv_)); piece(sx('G', 1), [], Eq('x', [v_]), Is(r0_, sides=2))
ok('skill G1: dividing by x - 2 leaves 11, the value at 2, written out', v_ == 2 and r0_ == 11 == p_.subs(X_, v_) and fo(sx('G', 1))[1] == '%s = %s' % (at_text(p_, v_), r0_) and fo(sq('G', 1))[0] == std_text(p_), r0_)
says('skill G1', PIECES[sq('G', 1)], 'The remainder when', 'is divided by'); key('G', 1, r0_, ['11', '11.0'], ['-11', '5', '3', '19', '-5'])
p_, dv_ = first(sq('G', 2), 0), first(sq('G', 2), 1); v_ = zeros(dv_)[0]; r0_ = sp.rem(p_, dv_, X_)
piece(sq('G', 2), [], Is(p_), Is(dv_)); n_ = piece(sx('G', 2), [0], Is(dv_), Eq('x', [v_]), Is(r0_, sides=2))
ok('skill G2: dividing by x + 2 leaves 17, the value at -2, written out; the value at 2 is a different number', v_ == -2 and r0_ == 17 == p_.subs(X_, v_) and p_.subs(X_, -v_) == -3 and fo(sx('G', 2))[2] == '%s = %s' % (at_text(p_, v_), r0_)
   and fo(sq('G', 2))[0] == std_text(p_) and n_ == [0], r0_)
says('skill G2', PIECES[sq('G', 2)], 'The remainder when', 'is divided by'); key('G', 2, r0_, ['17', '17.0'], ['-3', '-17', '3', '9', '-2'])
e_ = zero_form(sq('G', 3)); a0_, b0_, c0_ = coeffs(e_); z_ = zeros(e_); tot_ = sp.simplify(z_[0] + z_[1])
piece(sq('G', 3), [], Std0(e_)); piece(sx('G', 3), [], Eq('x', z_, where=dict(a=a0_, b=b0_, c=c0_)), Is(-b_ / a_), Is(tot_, sides=2))
ok('skill G3: two real solutions, which add to 4; the sum is written from the coefficients', len(z_) == 2 and disc(e_) > 0 and tot_ == -b0_ / a0_ == 4 and a0_ != 1 and fo(sx('G', 3))[2] == r'-\dfrac{%s}{%s} = %s' % (b0_, a0_, tot_), (z_, tot_))
says('skill G3', PIECES[sq('G', 3)], 'The sum of the two solutions of'); says('skill G3', PIECES[sx('G', 3)], 'The sum of the solutions of'); key('G', 3, tot_, ['4', '4.0'], ['-4', '12', '-12', '7/3', '2.333'])
e_ = zero_form(sq('G', 4)); a0_, b0_, c0_ = coeffs(e_); z_ = zeros(e_); prod_ = sp.simplify(z_[0] * z_[1])
piece(sq('G', 4), [], Std0(e_)); piece(sx('G', 4), [], Eq('x', z_, where=dict(a=a0_, b=b0_, c=c0_)), Is(c_ / a_), Is(prod_, sides=2))
ok('skill G4: two real solutions, which multiply to -8; the product is written from the coefficients', len(z_) == 2 and disc(e_) > 0 and prod_ == c0_ / a0_ == -8 and a0_ != 1 and fo(sx('G', 4))[2] == r'\dfrac{%s}{%s} = %s' % (c0_, a0_, prod_), (z_, prod_))
says('skill G4', PIECES[sq('G', 4)], 'The product of the two solutions of'); says('skill G4', PIECES[sx('G', 4)], 'The product of the solutions of'); key('G', 4, prod_, ['-8', '-8.0', '−8'], ['8', '-16', '-4.5', '4.5', '16'])
ok('skill practice: seven sections of four, with one multiple-choice item', [sec['sec'] for sec in FL] == ['A. Multiplying and factoring', 'B. Solving quadratic equations', 'C. The quadratic formula and the discriminant', 'D. Zeros, maximum and minimum',
   'E. Rational expressions and absolute value', 'F. A line and a parabola', 'G. Remainders, sums and products'] and [len(sec['items']) for sec in FL] == [4] * 7
   and [(si, ii) for si, sec in enumerate(FL) for ii, it in enumerate(sec['items']) if it.get('mc')] == [(0, 3)])


# ───────────────────────── 6. practice, challenge and exit questions ─────────────────────────
def only(o):
    """The one formula that a choice is made of."""
    f = formulas(o)
    if len(f) != 1 or o.strip() != '$%s$' % f[0]:
        raise Skip('not a single formula: ' + o)
    return f[0]


def r_expr(o):
    return obj(only(o))


def r_nums(o):
    """A choice that lists numbers: "$-8$ and $3$", or "$-4$ only"."""
    n = sorted(sp.nsimplify(v) for v in nums(o)); words_ = re.sub(B.FORMULA, '#', o).strip()
    if words_ != {1: '# only', 2: '# and #'}.get(len(n)) or forms(o):
        raise Skip('not a list of one or two numbers: ' + o)
    return n


def r_pm(o):
    f = only(o)
    if r'\pm' not in f:
        raise Skip('no plus-or-minus sign: ' + o)
    return (obj(f.replace(r'\pm', '+')), obj(f.replace(r'\pm', '-')))


def r_curve(o):
    ss = sides_of(only(o))
    if len(ss) != 2 or ss[0] != 'y':
        raise Skip('not an equation y = ...: ' + o)
    return obj(ss[1])


def r_set(letter):
    """A choice that describes numbers: one inequality, two joined by "or", or one value."""
    def read(o):
        fs = formulas(o); words_ = re.sub(B.FORMULA, '#', o).strip()
        if words_ != {1: '#', 2: '# or #'}.get(len(fs)):
            raise Skip('not one or two conditions: ' + o)
        out = sp.S.EmptySet
        for f in fs:
            out = out.union(sp.FiniteSet(*rsolve(obj(sides_of(f)[0]) - obj(sides_of(f)[1]), letter)) if '=' in f else ineq_set(f, letter))
        return out
    return read


def eq_same(a, b):
    return same(a, b)


def eq_pair(a, b):
    return same(a[0], b[0]) and same(a[1], b[1])


def eq_plain(a, b):
    return a == b


CHOSEN = {}


def choices(label, q, read, eq, value, others):
    """Four choices that all differ; the keyed one is the answer that this script worked out and no other choice is; and each
    other choice is the result of the mistake that the note under the question describes for it."""
    opts = q.get('options') or q['opts']; k0 = q['correct']
    ok('%s: four choices' % label, len(opts) == 4, opts)
    try:
        got = [read(o) for o in opts]
    except Skip as e_:
        ok('%s: every choice can be read' % label, False, e_.args); return None
    ok('%s: the four choices differ' % label, all(not eq(got[a], got[b]) for a in range(4) for b in range(a + 1, 4)), got)
    ok('%s: the keyed choice %s is the answer that this script worked out' % (label, 'ABCD'[k0]), eq(got[k0], value), (got[k0], value))
    ok('%s: no other choice is the answer' % label, all(not eq(got[k], value) for k in range(4) if k != k0), got)
    ok('%s: the three other choices each come from a described mistake' % label, sorted(others) == sorted('ABCD'[k] for k in range(4) if k != k0), sorted(others))
    for letter, v in others.items():
        ok('%s: choice %s is the result of the mistake described for it' % (label, letter), eq(got['ABCD'.index(letter)], v), (got['ABCD'.index(letter)], v))
    CHOSEN[label] = got
    return got


def named(label, text, q):
    """The note names every choice that is not keyed, and never the keyed one."""
    got = sorted(c for m in re.finditer(r'[Cc]hoices? ([A-D])(?: and ([A-D]))?', text) for c in m.groups() if c)
    ok('%s: the note names each of the three other choices once' % label, got == sorted('ABCD'[k] for k in range(4) if k != q['correct']), got)


def stem(k, challenge=False):
    return '%s %d stem' % ('challenge' if challenge else 'practice', k)


def sol(k, challenge=False):
    return '%s %d sol' % ('challenge' if challenge else 'practice', k)


def trap(k, challenge=False):
    return '%s %d trap' % ('challenge' if challenge else 'practice', k)


# practice 1: a product of two binomials
q = G[0]; p_ = first(stem(1)); g_ = groups(fo(stem(1))[0]); four_ = each_by_each(*g_); piece(stem(1), [], Is(p_)); piece(sol(1), [], Is(p_), Is(p_), Is(p_))
ok('practice 1 sol: the given, the four products in order, and the standard form', fo(sol(1)) == [fo(stem(1))[0], fmt_terms(four_), std_text(p_)] and len(four_) == 4, fo(sol(1)))
says('practice 1', q['stem'], 'Which of the following expressions is equivalent to'); says('practice 1', q['sol'], 'Multiply each pair of terms:', 'Combine like terms:')
n_ = piece(trap(1), [5, -2]); c1_, c2_ = terms_of(g_[0])[1][0], terms_of(g_[1])[1][0]
ok('practice 1 trap: 5 and -2 are the constants of the two binomials', sorted(n_) == sorted([c1_, c2_]), (c1_, c2_))
choices('practice 1', q, r_expr, eq_same, p_, {'A': four_[0][0] * X_ ** 2 + four_[3][0], 'B': four_[0][0] * X_ ** 2 + (c1_ + c2_) * X_ + four_[3][0], 'D': four_[0][0] * X_ ** 2 + coeffs(p_)[1] * X_ - four_[3][0]})
says('practice 1 trap', q['trap'], 'Two binomials give four products', 'Choice A keeps only the first and last products', 'Choice B adds $5$ and $-2$ to get the middle coefficient', 'choice D has the wrong sign on the last product'); named('practice 1', q['trap'], q)

# practice 2: a factored form
q = G[1]; p_ = first(stem(2)); piece(stem(2), [], Is(p_)); n_ = piece(sol(2), [-36, -5, -9, 4], Is(p_), Is(p_, True), Is(p_, sides=2), Is(p_)); two_numbers('practice 2 sol', p_, n_); f_ = fo(sol(2))
ok('practice 2 sol: the given, the factors, and the check, which multiplies the factors back in order', f_[0] == fo(stem(2))[0] == std_text(p_) == f_[3] and f_[2] == '%s = %s' % (f_[1], fmt_terms(each_by_each(*groups(f_[1])))), f_)
says('practice 2', q['stem'], 'Which of the following is a factored form of'); says('practice 2', q['sol'], 'two numbers that multiply to $%s$ and add to $%s$ are $%s$ and $%s$' % tuple(n_), 'Find the two numbers:', 'Write the factors:')
rev_ = (X_ - n_[2]) * (X_ - n_[3]); n2_ = piece(trap(2), [-36, -5, -12, 3, -9], Is(coeffs(rev_)[1] * X_), Is(X_ ** 2 + n_[0]))
got_ = choices('practice 2', q, r_expr, eq_same, p_, {'C': rev_, 'D': (X_ + n2_[2]) * (X_ + n2_[3]), 'B': X_ ** 2 + n_[0]})
ok('practice 2 trap: -12 and 3 multiply to -36 but add to -9; the reversed signs give a middle term of 5x; every choice is a product of two factors', n2_[:2] == n_[:2] and n2_[2] * n2_[3] == n_[0] and n2_[2] + n2_[3] == n2_[4] != n_[1]
   and coeffs(rev_)[1] == -coeffs(p_)[1] == 5 and all(is_factored(o) and irreducibles(o) == 2 for o in got_), n2_)
says('practice 2 trap', q['trap'], 'Choice C has the signs reversed, so its middle term is', 'Choice D uses $-12$ and $3$, which add to $-9$', 'which has no middle term'); named('practice 2', q['trap'], q)

# practice 3: solving by factoring
q = G[2]; e_ = zero_form(stem(3)); z_ = zeros(e_); piece(stem(3), [], Std0(e_))
n_ = piece(sol(3), [24, -11, -3, -8], Std0(e_), Fact0(e_), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('x', [z_[1]])); two_numbers('practice 3 sol', e_, n_)
ok('practice 3: the solutions are 3 and 8', z_ == [3, 8] and fo(sol(3))[0] == fo(stem(3))[0], z_)
says('practice 3', q['stem'], 'What are the solutions of the equation'); says('practice 3', q['sol'], 'two numbers that multiply to $%s$ and add to $%s$ are $%s$ and $%s$' % tuple(n_), 'Set each factor equal to zero:', 'so $x = %s$ or $x = %s$' % tuple(z_))
n2_ = piece(trap(3), [0, 3], Is(X_ - z_[0]))
ok('practice 3 trap: the factor (x - 3) is zero at 3', n2_ == [0, z_[0]] and zeros(first(trap(3))) == [z_[0]])
choices('practice 3', q, r_nums, eq_plain, z_, {'A': sorted(-v for v in z_), 'B': sorted([-z_[1], z_[0]]), 'C': sorted([-z_[0], z_[1]])})
says('practice 3 trap', q['trap'], 'Each factor is $0$ at its own solution', 'Choice A copies the signs from the factors', 'Choices B and C each change the sign of one solution'); named('practice 3', q['trap'], q)

# practice 4: the quadratic formula
q = G[3]; e_ = zero_form(stem(4)); a0_, b0_, c0_ = coeffs(e_); d0_ = disc(e_); rp_, rm_ = pm_roots(e_); piece(stem(4), [], Std0(e_))
piece(sol(4), [], Std0(e_), Eq('a', [a0_]), Eq('b', [b0_]), Eq('c', [c0_]), Is(d0_, sides=2), PM(rp_, rm_, 'x'), Is(sp.sqrt(d0_), sides=2), PM(rp_, rm_, 'x')); f_ = fo(sol(4))
ok('practice 4 sol: the discriminant is 8; the formula is written with -b, the discriminant and 2a, and then simplified', d0_ == 8 and f_[0] == fo(stem(4))[0] and f_[4] == disc_text(e_) + ' = %s' % d0_
   and f_[5] == r'x = \dfrac{%s \pm \sqrt{%s}}{%s}' % (-b0_, d0_, 2 * a0_) and f_[6] == r'\sqrt{%s} = 2\sqrt{%s}' % (d0_, d0_ // 4) and f_[7] == r'x = %s \pm \sqrt{%s}' % (-b0_ / (2 * a0_), d0_ // 4), f_[4:])
says('practice 4', q['stem'], 'What are the solutions of the equation'); says('practice 4', q['sol'], 'Find the discriminant:', 'Use the formula:', 'Simplify:')
n_ = piece(trap(4), [6, -6, 6, 2, 2], Is(-b_), Is(-b_)); rt_ = sp.sqrt(d0_)
ok('practice 4 trap: -b is 6, and the number that divides is 2a', n_ == [-b0_, b0_, -b0_, 2 * a0_, 2 * a0_], n_)
choices('practice 4', q, r_pm, eq_pair, (rp_, rm_), {'A': ((b0_ + rt_) / (2 * a0_), (b0_ - rt_) / (2 * a0_)), 'C': (-b0_ / (2 * a0_) + rt_, -b0_ / (2 * a0_) - rt_), 'D': (-b0_ + rt_, -b0_ - rt_)})
says('practice 4 trap', q['trap'], 'The formula starts with $-b$, which is $6$ here, and the denominator divides both terms of the numerator', 'Choice A uses $-6$ for $-b$', 'Choice C divides only the $6$ by $2$', 'choice D does not divide by $2$ at all')
named('practice 4', q['trap'], q)

# practice 5: a parabola from its graph
q = G[4]; q_ = sp.Rational(str(B.P5['a'])) * (X_ - B.P5['r']) * (X_ - B.P5['s']); n_ = piece(stem(5), [-2, 3, -6]); r0_, s0_, y0_ = n_; fam_ = a_ * (X_ - r0_) * (X_ - s0_); a0_ = y0_ / ((0 - r0_) * (0 - s0_))
ok('practice 5: the parabola of the figure crosses the x-axis at -2 and 3 and the y-axis at -6', zeros(q_) == [r0_, s0_] == [B.P5['r'], B.P5['s']] and q_.subs(X_, 0) == y0_ and q.get('fig') == 'p5', (zeros(q_), q_.subs(X_, 0)))
n2_ = piece(sol(5), [-2, 3], Is(sp.Tuple(0, y0_)), Holds(y=fam_), Eq('a', [a0_]), Eq('a', [a0_]), Eq('a', [a0_]), Holds(y=q_)); f_ = fo(sol(5))
ok('practice 5 sol: the point is substituted for x and y, and a is 1', n2_ == [r0_, s0_] and a0_ == 1 == B.P5['a'] and f_[1] == 'y = a(x + %s)(x - %s)' % (-r0_, s0_) and f_[2] == '%s = a(0 + %s)(0 - %s)' % (y0_, -r0_, s0_)
   and same(lhs(sol(5), 3, 0), (0 - r0_) * (0 - s0_) * U['a']) and lhs(sol(5), 3, 1) == y0_ and f_[5] == 'y = (x + %s)(x - %s)' % (-r0_, s0_), f_)
says('practice 5', q['stem'], 'crosses the $x$-axis at $-2$ and at $3$, and it crosses the $y$-axis at $-6$', 'Which of the following is an equation of the parabola?')
says('practice 5', q['sol'], 'zeros at $-2$ and $3$, and the point $(0, -6)$', 'Write a factor for each zero:', 'Use the point:', 'Write the equation:')
got_ = choices('practice 5', q, r_curve, eq_same, q_, {'B': (X_ + r0_) * (X_ + s0_), 'C': -q_, 'D': 2 * q_}); n3_ = piece(trap(5), [2, -3, 6, -12])
ok('practice 5 trap: choice B has zeros at 2 and -3; choice C opens downward and crosses the y-axis at 6; choice D has the same zeros and crosses the y-axis at -12', sorted(n3_[:2]) == zeros(got_[1]) and vertex(got_[2])[2] is False
   and got_[2].subs(X_, 0) == n3_[2] and zeros(got_[3]) == zeros(q_) and got_[3].subs(X_, 0) == n3_[3] and vertex(q_)[2] is True, n3_)
says('practice 5 trap', q['trap'], 'Each zero gives a factor with the opposite sign, and the $y$-intercept gives the number in front', 'Choice B has zeros at $2$ and $-3$', 'Choice C opens downward and crosses the $y$-axis at $6$',
     'Choice D has the right zeros, but it crosses the $y$-axis at $-12$'); named('practice 5', q['trap'], q)

# practice 6: a maximum height
q = G[5]; q_ = lhs(stem(6), 0, 1); tv_, hv_, up_ = vertex(q_, 't'); cs_ = coeffs(q_, 't'); piece(stem(6), [], Holds(h=q_)); piece(sol(6), [], Holds(h=q_), Eq('t', [tv_]), Eq('h', [hv_])); f_ = fo(sol(6))
ok('practice 6 sol: the vertex is at t = 2.5, where the height is 106, the maximum; each term is worked out', (tv_, hv_, up_) == (sp.Rational(5, 2), 106, False) and f_[0] == fo(stem(6))[0] and f_[1] == 't = %s = %s' % (vertex_text(q_, 't', dot=True), tx(tv_))
   and f_[2] == 'h = %s = %s = %s' % (at_text(q_, tv_, 't'), fmt_terms([(cs_[0] * tv_ ** 2, 0), (cs_[1] * tv_, 0), (cs_[2], 0)]), hv_), f_[1:])
says('practice 6', q['stem'], 'What is the maximum height of the ball, in feet?', '$t$ seconds after it is thrown'); says('practice 6', q['sol'], 'Find the time of the vertex:', 'Find the height at that time:')
n_ = piece(trap(6), [6, 0]); choices('practice 6', q, r_expr, eq_same, hv_, {'A': tv_, 'C': hv_ - cs_[2], 'B': q_.subs(T_, 0)})
ok('practice 6 trap: 6 is the constant term, the height at t = 0', n_ == [cs_[2], 0] and q_.subs(T_, 0) == cs_[2])
says('practice 6 trap', q['trap'], 'The vertex gives the time of the maximum, and substituting that time gives the height', 'Choice A is the time, in seconds', 'Choice C leaves out the $6$ at the end', 'Choice B is the height at the start, when $t$ is $0$')
named('practice 6', q['trap'], q)

# practice 7: a difference of two squares of binomials
q = G[6]; e_ = first(stem(7)); m_ = re.fullmatch(r'(\((.*?)\)\^2) - (\((.*?)\)\^2)', fo(stem(7))[0])
ok('practice 7: a square minus a square', m_ is not None, fo(stem(7)))
s1_, s2_ = obj(m_.group(1)), obj(m_.group(3)); piece(stem(7), [], Is(e_)); piece(sol(7), [], Is(e_), Is(s1_, sides=2), Is(s2_, sides=2), Is(e_, sides=2)); f_ = fo(sol(7))
ok('practice 7 sol: each square in standard form, then the subtraction with every sign of the second square changed', f_[0] == fo(stem(7))[0] and f_[1] == '%s = %s' % (m_.group(1), std_text(s1_)) and f_[2] == '%s = %s' % (m_.group(3), std_text(s2_))
   and f_[3] == '%s = %s' % (fmt_terms(terms_of(std_text(s1_)) + [(-c, n) for c, n in terms_of(std_text(s2_))]), std_text(e_)), f_)
says('practice 7', q['stem'], 'Which of the following expressions is equivalent to'); says('practice 7', q['sol'], 'Square each binomial:', 'Subtract:')
t1_ = sum(c ** 2 * X_ ** (2 * n) for c, n in terms_of(m_.group(2))); t2_ = sp.expand(obj(m_.group(4)) * obj(m_.group(2))) if False else X_ ** 2 - terms_of(m_.group(4))[1][0] ** 2
piece(trap(7), [], Is(t1_ - t2_, sides=2))
ok('practice 7 trap: squaring term by term gives x^2 + 16 and x^2 - 16, and their difference is 32', fo(trap(7)) == ['%s - (%s) = %s' % (std_text(t1_), std_text(t2_), t1_ - t2_)] and t1_ - t2_ == 32, fo(trap(7)))
choices('practice 7', q, r_expr, eq_same, e_, {'C': t1_ - t2_, 'D': s1_ + s2_, 'A': 0})
says('practice 7 trap', q['trap'], 'Each square has a middle term, and the minus sign changes every sign of the second square', 'Choice C squares term by term', 'Choice D adds the two squares in place of subtracting them',
     'Choice A treats the two squares as equal'); named('practice 7', q['trap'], q)

# practice 8: a rectangle
q = G[7]; n_ = piece(stem(8), [5, 84]); more_, area_ = n_; e_ = sp.expand(W_ * (W_ + more_) - area_); z_ = zeros(e_, 'w'); w0_ = [v for v in z_ if v > 0][0]; l0_ = w0_ + more_; per_ = 2 * w0_ + 2 * l0_
n2_ = piece(sol(8), [84], Is(W_ + more_), Eq('w', z_), Std0(e_, 'w'), Fact0(e_, 'w'), Eq('w', [z_[0]]), Eq('w', [z_[1]]), Eq('w', [w0_]), Is(l0_, sides=2), Is(per_, sides=2)); f_ = fo(sol(8))
ok('practice 8 sol: the width is 7, the length is 12 and the perimeter is 38', z_ == [-12, 7] and (w0_, l0_, per_) == (7, 12, 38) and n2_ == [area_] and f_[1] == 'w(w + %s) = %s' % (more_, area_)
   and f_[7] == '%s + %s = %s' % (w0_, more_, l0_) and f_[8] == r'2 \cdot %s + 2 \cdot %s = %s' % (w0_, l0_, per_) and w0_ * l0_ == area_, (z_, f_[7:]))
says('practice 8', q['stem'], 'The length of a rectangle is $5$ inches more than its width, and the area of the rectangle is $84$ square inches', 'What is the perimeter of the rectangle, in inches?')
says('practice 8', q['sol'], 'a width of $w$ inches, a length of $w + 5$ inches, and an area of $84$ square inches', 'A width is positive, so $w = 7$', 'Find the perimeter:')
piece(trap(8), []); choices('practice 8', q, r_expr, eq_same, per_, {'A': w0_, 'B': w0_ + l0_, 'D': area_})
says('practice 8 trap', q['trap'], 'The equation gives the width, and the question asks for the perimeter', 'Choice A is the width', 'Choice B adds the width and the length once, which is half of the perimeter', 'Choice D is the area')
named('practice 8', q['trap'], q)

# practice 9: a rational expression
q = G[8]; r0_ = first(stem(9)); tt_, bb_ = frac_parts(fo(stem(9))[0]); top_, bot_ = obj(tt_), obj(bb_); cf_ = common(top_, bot_); st_, sb_ = sp.cancel(top_ / cf_), sp.cancel(bot_ / cf_)
piece(stem(9), [], Is(r0_)); piece(sol(9), [], Is(r0_), Is(top_, True, 2), Is(bot_, True, 2), Is(r0_, sides=2)); f_ = fo(sol(9))
ok('practice 9 sol: the top and the bottom are factored, the common factor x - 5 is cancelled, and the result is in lowest terms', same(cf_, X_ - 5) and f_[0] == fo(stem(9))[0] and side_text(sol(9), 1, 0) == tt_ and side_text(sol(9), 2, 0) == bb_
   and side_text(sol(9), 3, 0) == r'\dfrac{%s}{%s}' % (side_text(sol(9), 1, 1), side_text(sol(9), 2, 1)) and lowest(side_text(sol(9), 3, 1)) and frac_parts(side_text(sol(9), 3, 1)) == (std_text(st_), std_text(sb_)), f_)
says('practice 9', q['stem'], 'For all values of $x$ for which it is defined', 'is equivalent to which of the following?'); says('practice 9', q['sol'], 'Factor the numerator:', 'Factor the denominator:', 'Cancel the common factor:')
piece(trap(9), [], Is(X_ ** 2))
choices('practice 9', q, r_expr, eq_same, r0_, {'C': sp.cancel((top_ - X_ ** 2) / (bot_ - X_ ** 2)), 'A': sp.cancel((st_ - X_) / (sb_ - X_)), 'B': (X_ - st_.subs(X_, 0)) / (X_ - sb_.subs(X_, 0))})
says('practice 9 trap', q['trap'], 'Only a factor of the whole numerator and the whole denominator cancels', 'Choice C cancels the $x^2$ terms', 'Choice A also cancels the $x$ terms of the simplified fraction', 'Choice B has the wrong signs in both factors')
named('practice 9', q['trap'], q)

# practice 10: an absolute value inequality
q = G[9]; set_ = ineq_set(fo(stem(10))[0], 'x'); m_ = re.fullmatch(r'\|x - (\d+)\| \\gt (\d+)', fo(stem(10))[0])
ok('practice 10: an inequality of the form |x - c| > d', m_ is not None, fo(stem(10)))
cc_, dd_ = int(m_.group(1)), int(m_.group(2)); lo_, hi_ = cc_ - dd_, cc_ + dd_; piece(stem(10), [], Ineq('x', set_))
n_ = piece(sol(10), [4], Ineq('x', set_), Ineq('x', below(lo_)), Ineq('x', above(hi_)), Ineq('x', below(lo_)), Ineq('x', above(hi_))); f_ = fo(sol(10))
ok('practice 10 sol: the numbers below -2 or above 10; the two cases are written first, and then 4 is added in each', set_ == sp.Union(below(-2), above(10)) == sp.Union(below(lo_), above(hi_)) and n_ == [cc_] and f_[0] == fo(stem(10))[0]
   and f_[1:] == [r'x - %s \lt -%s' % (cc_, dd_), r'x - %s \gt %s' % (cc_, dd_), r'x \lt %s' % lo_, r'x \gt %s' % hi_], f_)
says('practice 10', q['stem'], 'Which of the following describes all of the solutions of'); says('practice 10', q['sol'], 'Write the two cases:', 'Add $4$ in each case:')
n2_ = piece(trap(10), [6, 4, 4], Ineq('x', between(lo_, hi_)))
ok('practice 10 trap: the numbers are 6 and 4, and the inequality with "less than" is the one named', n2_ == [dd_, cc_, cc_] and fo(trap(10)) == [r'|x - %s| \lt %s' % (cc_, dd_)], n2_)
choices('practice 10', q, r_set('x'), eq_plain, set_, {'D': above(hi_), 'B': between(lo_, hi_), 'C': sp.Union(below(-dd_ - cc_), above(dd_ - cc_))})
says('practice 10 trap', q['trap'], 'The solutions are the numbers that are more than $6$ units from $4$, on either side', 'Choice D keeps only one case', 'Choice B is the solution of', 'Choice C subtracts $4$ in place of adding it')
named('practice 10', q['trap'], q)

# practice 11: the points where a line meets a parabola
q = G[10]; line_, par_ = lhs(stem(11), 0, 1), lhs(stem(11), 1, 1); e_, z_, pts_ = meet(line_, par_); ysum_ = pts_[0][1] + pts_[1][1]
piece(stem(11), [], Holds(y=line_), Holds(y=par_))
piece(sol(11), [], Holds(y=line_), Holds(y=par_), Eq('x', z_), Std0(e_), Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Eq('y', [pts_[1][1]]), Eq('y', [pts_[0][1]]), Is(ysum_, sides=2)); f_ = fo(sol(11))
ok('practice 11: the graphs meet at (-1, -1) and (5, 11), both points are on both graphs, and the y-coordinates add to 10', pts_ == [sp.Tuple(-1, -1), sp.Tuple(5, 11)] and all(par_.subs(X_, pt[0]) == pt[1] for pt in pts_) and ysum_ == 10
   and sp.degree(par_, X_) == 2 and sp.degree(line_, X_) == 1 and fo(stem(11)) == ['y = ' + std_text(line_), 'y = ' + std_text(par_)], pts_)
ok('practice 11 sol: the given, the expressions set equal, each y written out from the line, and the sum', f_[:2] == fo(stem(11)) and f_[2] == set_equal(par_, line_)
   and f_[7:] == ['y = %s = %s' % (line_text(line_, pt[0]), pt[1]) for pt in (pts_[1], pts_[0])] + ['%s + %s = %s' % (pts_[1][1], par(pts_[0][1]), ysum_)], f_)
says('practice 11', q['stem'], 'intersect at two points. What is the sum of the $y$-coordinates of the two points?')
says('practice 11', q['sol'], 'Set the expressions equal:', 'Factor:', 'Find each $y$ from the line:', 'Add:', 'so $x = %s$ or $x = %s$' % (z_[1], z_[0]))
piece(trap(11), [], Is(sum(z_)))
ok('practice 11 trap: the sum of the x-coordinates is written out', fo(trap(11)) == ['%s + (%s)' % (z_[1], z_[0])] and z_[0] < 0, fo(trap(11)))
got_ = choices('practice 11', q, r_expr, eq_same, ysum_, {'B': sum(z_), 'D': pts_[1][1], 'A': pts_[0][1] * pts_[1][1]})
ok('practice 11: no wrong choice has a second reading: the sum of the x-coordinates is not the y-coordinate of either point', sum(z_) not in (pts_[0][1], pts_[1][1]) and pts_[0][1] not in got_, (sum(z_), pts_))
says('practice 11 trap', q['trap'], 'The equation gives the $x$-coordinates, and the question asks about the $y$-coordinates', 'Choice B is the sum of the $x$-coordinates', 'Choice D is the $y$-coordinate of one point only',
     'Choice A multiplies the two $y$-coordinates in place of adding them'); named('practice 11', q['trap'], q)

# practice 12: a remainder that gives a coefficient
q = G[11]; p_, dv_ = first(stem(12), 0), first(stem(12), 1); v_ = zeros(dv_)[0]; rem_ = sp.rem(p_, dv_, X_)
n_ = piece(stem(12), [2], Is(p_), Is(dv_)); ks_ = rsolve(rem_ - n_[0], 'k')
ok('practice 12: the remainder after dividing by x - 3 is 3k + 14, which is 2 only for k = -4', v_ == 3 and same(rem_, 3 * K_ + 14) and ks_ == [-4] and sp.rem(p_.subs(K_, ks_[0]), dv_, X_) == n_[0]
   and same(p_, X_ ** 3 - 2 * X_ ** 2 + K_ * X_ + 5), (rem_, ks_))
n1_ = piece(sol(12), [2, 0], Is(p_), Is(dv_), Is(dv_), Eq('x', [v_]), Eq('k', ks_), Eq('k', ks_), Eq('k', ks_), Eq('k', ks_)); f_ = fo(sol(12))
ok('practice 12 sol: the given, the substitution written out, and the remainder in the form 3k + 14', f_[:2] == fo(stem(12)) and n1_ == [n_[0], 0] and f_[4] == '%s - %s + %sk + 5 = %s' % (v_ ** 3, 2 * v_ ** 2, v_, n_[0])
   and same(lhs(sol(12), 4, 0), p_.subs(X_, v_)) and same(lhs(sol(12), 5, 0), rem_) and side_text(sol(12), 5, 0) == '3k + 14' and lhs(sol(12), 6, 1) == n_[0] - rem_.subs(K_, 0), f_)
says('practice 12', q['stem'], 'the remainder is $2$. What is the value of $k$?'); says('practice 12', q['sol'], 'Find the number to substitute:', 'Substitute and set the result equal to the remainder:', 'Solve:')
n2_ = piece(trap(12), [2, 3], Eq('x', [v_]), Eq('k', ks_))
ok('practice 12 trap: 2 is the remainder, and 3 is the number that multiplies k', n2_ == [n_[0], rem_.coeff(K_)] and fo(trap(12))[1] == '3k = %s' % (rem_.coeff(K_) * ks_[0]), n2_)
choices('practice 12', q, r_expr, eq_same, ks_[0], {'A': rem_.coeff(K_) * ks_[0], 'C': n_[0], 'D': -ks_[0]})
says('practice 12 trap', q['trap'], 'so that value is set equal to $2$', 'Choice A stops at $3k = -12$ and does not divide by $3$', 'Choice C is the remainder, not $k$', 'Choice D has the wrong sign'); named('practice 12', q['trap'], q)

# practice 13: the sum of the solutions, read from the coefficients
q = G[12]; e_ = zero_form(stem(13)); a0_, b0_, c0_ = coeffs(e_); d0_ = disc(e_); z_ = zeros(e_); rp_, rm_ = pm_roots(e_); tot_ = sp.simplify(z_[0] + z_[1]); prod_ = sp.simplify(z_[0] * z_[1])
piece(stem(13), [], Std0(e_))
piece(sol(13), [], Std0(e_), Eq('a', [a0_]), Eq('b', [b0_]), Eq('c', [c0_]), Is(-U['b'] / U['a']), Is(tot_, sides=2), PM(rp_, rm_, 'x'), Is(tot_, sides=2)); f_ = fo(sol(13))
ok('practice 13: two real solutions that are not rational; they add to -6, which is -b/a, and the first coefficient is not 1', len(z_) == 2 and d0_ > 0 and not any(v.is_Rational for v in z_) and tot_ == -b0_ / a0_ == -6
   and a0_ not in (0, 1) and b0_ > 0 and same(e_, 3 * X_ ** 2 + 18 * X_ + 5), (z_, tot_))
ok('practice 13 sol: the given, the three coefficients, the sum written from the coefficients, and the check with the quadratic formula', f_[0] == fo(stem(13))[0] and f_[1:4] == ['a = %s' % a0_, 'b = %s' % b0_, 'c = %s' % c0_]
   and f_[4] == r'-\dfrac{b}{a}' and f_[5] == r'-\dfrac{%s}{%s} = %s' % (b0_, a0_, tot_) and f_[6] == r'x = \dfrac{%s \pm \sqrt{%s}}{%s}' % (-b0_, d0_, 2 * a0_) and f_[7] == r'\dfrac{%s}{%s} = %s' % (-2 * b0_, 2 * a0_, tot_), f_)
ok('practice 13 sol: when the two solutions are added, the square roots cancel and the sum is -2b over 2a', sp.simplify(rp_ + rm_ - sp.Rational(-2 * b0_, 2 * a0_)) == 0 and sp.simplify(rp_ - rm_ - sp.sqrt(d0_) / a0_) == 0
   and not sp.sqrt(d0_).is_Rational, (rp_, rm_))
says('practice 13', q['stem'], 'has two real solutions. What is the sum of the two solutions?')
says('practice 13', q['sol'], 'Name the coefficients:', 'Find the sum from the coefficients:', 'the two solutions add to', 'Check:', 'the quadratic formula gives', 'When the two solutions are added, the square roots cancel, and the sum is')
piece(trap(13), [], Is(-U['b'] / U['a']), Is(U['c'] / U['a']))
got_ = choices('practice 13', q, r_expr, eq_same, tot_, {'A': -b0_, 'D': b0_ / a0_, 'C': c0_ / a0_})
ok('practice 13: no wrong choice has a second reading: the product is c/a, and it is not the sum with or without its sign or its division', prod_ == c0_ / a0_ and prod_ not in (tot_, -tot_, -b0_, b0_)
   and not any(sp.simplify(v - w) == 0 for v in (rp_, rm_) for w in (got_ or [])), (prod_, got_))
says('practice 13 trap', q['trap'], 'so both the negative sign and the division matter', 'Choice A does not divide by the leading coefficient', 'Choice D leaves out the negative sign', 'Choice C is the product of the two solutions')
named('practice 13', q['trap'], q)

# challenge 1: a known solution gives a coefficient
q = C[0]; e_ = zero_form(stem(1, True)); x0_ = lhs(stem(1, True), 1, 1); ks_ = rsolve(e_.subs(X_, x0_), 'k'); ek_ = e_.subs(K_, ks_[0]); z_ = zeros(ek_); other_ = [v for v in z_ if v != x0_]
ok('challenge 1: with x = 4 as a solution, k is -1 and the other solution is -3', ks_ == [-1] and other_ == [-3] and x0_ == 4, (ks_, z_))
kw_ = dict(k=ks_[0]); piece(stem(1, True), [], Eq('x', z_, where=kw_), Eq('x', [x0_]))
piece(sol(1, True), [], Eq('x', z_, where=kw_), Eq('x', [x0_]), Eq('x', [x0_]), Eq('k', ks_), Eq('k', ks_), Eq('k', ks_), Is(ek_, True, 2), Eq('x', other_), Eq('x', other_)); f_ = fo(sol(1, True))
ok('challenge 1 sol: the solution is substituted, k is found, and the equation with that k is factored', f_[0] == fo(stem(1, True))[0] and same(lhs(sol(1, True), 3, 0), e_.subs(X_, x0_)) and f_[3] == '%s + %sk - 12 = 0' % (x0_ ** 2, x0_)
   and side_text(sol(1, True), 6, 0) == std_text(ek_), f_)
says('challenge 1', q['stem'], 'One solution of the equation', 'What is the other solution?'); says('challenge 1', q['sol'], 'Step 1: find $k$.', 'Substituting $x = 4$ gives', 'Step 2: factor.', 'Step 3: read the other solution.')
n_ = piece(trap(1, True), [-12], Is(x0_ * other_[0]))
ok('challenge 1 trap: the product of the two solutions is the constant term, -12', n_[0] == coeffs(ek_)[2] == x0_ * other_[0] and fo(trap(1, True)) == [r'%s \cdot (%s)' % (x0_, other_[0])], n_)
choices('challenge 1', q, r_expr, eq_same, other_[0], {'B': ks_[0], 'D': -other_[0], 'C': -ks_[0]})
says('challenge 1 trap', q['trap'], 'A known solution gives the missing coefficient, and then the equation can be factored', 'Choice B is the value of $k$', 'Choice D has the wrong sign, and choice C is the opposite of $k$',
     'the product of the two solutions'); named('challenge 1', q['trap'], q)

# challenge 2: a discriminant that must be positive
q = C[1]; e_ = zero_form(stem(2, True)); dk_ = sp.discriminant(e_, X_); set_ = sp.solveset(dk_ > 0, K_, sp.S.Reals); edge_ = rsolve(dk_, 'k'); kw_ = dict(k=5)
ok('challenge 2: the equation has two different real solutions exactly when k is less than 9', set_ == below(9) and edge_ == [9] and all((len(zeros(e_.subs(K_, v))) == 2) == (v < 9) for v in (-20, 0, 5, 8, 9, 10, 36, 40)), set_)
piece(stem(2, True), [], Eq('x', zeros(e_.subs(K_, 5)), where=kw_))
piece(sol(2, True), [], Eq('x', zeros(e_.subs(K_, 5)), where=kw_), Is(dk_, sides=2), Ineq('k', set_), Ineq('k', set_), Ineq('k', set_)); f_ = fo(sol(2, True))
ok('challenge 2 sol: the discriminant is written out with the coefficients, made positive, and solved', f_[0] == fo(stem(2, True))[0] == 'x^2 + 6x + k = 0' and f_[1] == r'6^2 - 4 \cdot 1 \cdot k = 36 - 4k' and f_[2:] == [r'36 - 4k \gt 0', r'4k \lt 36', r'k \lt 9'], f_)
says('challenge 2', q['stem'], 'For which values of $k$ does the equation', 'have two different real solutions?'); says('challenge 2', q['sol'], 'Step 1: write the discriminant.', 'Step 2: make it positive.', 'Step 3: solve.')
n_ = piece(trap(2, True), [0, 4], Ineq('k', set_))
got_ = choices('challenge 2', q, r_set('k'), eq_plain, set_, {'A': sp.FiniteSet(*edge_), 'B': sp.solveset(dk_ < 0, K_, sp.S.Reals), 'C': below(edge_[0] * 4)})
ok('challenge 2 trap: k = 9 gives one solution, and a k above 9 gives none; 4 is the number that the last step divides by', len(zeros(e_.subs(K_, 9))) == 1 and zeros(e_.subs(K_, 12)) == [] and n_ == [0, 4] and fo(trap(2, True)) == [f_[3]], n_)
says('challenge 2 trap', q['trap'], 'Two different real solutions need a positive discriminant', 'Choice A makes the discriminant $0$, which gives one solution', 'Choice B makes it negative', 'and does not divide by $4$'); named('challenge 2', q['trap'], q)

# challenge 3: a height of zero
q = C[2]; q_ = lhs(stem(3, True), 0, 1); cs_ = coeffs(q_, 't'); z_ = zeros(q_, 't'); red_ = sp.expand(q_ / cs_[0]); tv_, hv_, up_ = vertex(q_, 't'); t0_ = [v for v in z_ if v > 0]
piece(stem(3, True), [], Holds(h=q_)); n_ = piece(sol(3, True), [-16], Holds(h=q_), Eq('h', [0]), Std0(q_, 't'), Std0(red_, 't'), Fact0(red_, 't'), Eq('t', [z_[1]]), Eq('t', [z_[0]]), Eq('t', t0_)); f_ = fo(sol(3, True))
ok('challenge 3 sol: the height is zero at t = -1 and t = 3; the equation is divided by -16, the coefficient of the squared term', z_ == [-1, 3] and t0_ == [3] and n_ == [cs_[0]] and f_[0] == fo(stem(3, True))[0], (z_, n_))
says('challenge 3', q['stem'], 'An object is launched upward from a platform', 'After how many seconds does the object reach the ground?')
says('challenge 3', q['sol'], 'On the ground, $h = 0$', 'Step 1: set the height to zero.', 'Step 2: divide by $-16$.', 'Step 3: factor.', 'Time after the launch is positive, so $t = 3$')
n2_ = piece(trap(3, True), [0], Is(hv_, sides=2))
ok('challenge 3 trap: the maximum height is 64, at t = 1, written out', (tv_, hv_, up_) == (1, 64, False) and fo(trap(3, True)) == ['%s = %s' % (fmt_terms([(c, 0) for c in cs_]), hv_)], fo(trap(3, True)))
choices('challenge 3', q, r_expr, eq_same, t0_[0], {'A': tv_, 'D': hv_, 'C': q_.subs(T_, 0)})
says('challenge 3 trap', q['trap'], 'The ground is a height of $0$, so the question asks for a zero and not for the vertex', 'Choice A is the time of the maximum height', 'Choice D is the maximum height', 'Choice C is the height of the platform')
named('challenge 3', q['trap'], q)

# challenge 4: the price that gives the greatest revenue
q = C[3]; n_ = piece(stem(4, True), [200, 10, 1, 10]); tix_, price_, step_, fewer_ = n_; rev_ = (price_ + step_ * X_) * (tix_ - fewer_ * X_); z_ = zeros(rev_); xv_, rv_, up_ = vertex(rev_); best_ = price_ + step_ * xv_
ok('challenge 4: the revenue is greatest after 5 increases, at a price of 15 dollars; no whole-dollar price gives more', z_ == [-10, 20] and (xv_, up_) == (5, False) and best_ == 15
   and max(range(0, 31), key=lambda pr: pr * (tix_ - fewer_ * (pr - price_))) == best_, (z_, xv_, rv_))
n2_ = piece(sol(4, True), [200, 10, 10, 1, 1], Is(price_ + X_), Is(tix_ - fewer_ * X_), Is(rev_), Eq('x', [z_[0]]), Eq('x', [z_[0]]), Eq('x', [z_[1]]), Eq('x', [z_[1]]), Eq('x', [xv_]), Is(best_, sides=2)); f_ = fo(sol(4, True))
ok('challenge 4 sol: the price, the tickets and the revenue are written with x; the vertex is halfway between the zeros', n2_ == [tix_, price_, fewer_, step_, step_] and f_[:3] == ['%s + x' % price_, '%s - %sx' % (tix_, fewer_), '(%s + x)(%s - %sx)' % (price_, tix_, fewer_)]
   and f_[7] == r'x = \dfrac{%s + %s}{2} = %s' % (z_[0], z_[1], xv_) and f_[8] == '%s + %s = %s' % (price_, xv_, best_), f_)
says('challenge 4', q['stem'], r'sells $200$ tickets to a show when the price is $\$10$ a ticket', r'For each $\$1$ added to the price, the theater sells $10$ fewer tickets', 'Which ticket price, in dollars, gives the greatest revenue?')
says('challenge 4', q['sol'], r'After $x$ increases of $\$1$', 'Step 1: write the revenue.', 'Step 2: find the zeros.', 'It is halfway between the zeros', 'Step 4: find the price.')
piece(trap(4, True), []); choices('challenge 4', q, r_expr, eq_same, best_, {'A': xv_, 'B': price_, 'D': z_[1]})
ok('challenge 4 trap: no tickets are sold when x is 20', tix_ - fewer_ * z_[1] == 0)
says('challenge 4 trap', q['trap'], 'The revenue is a price times a number of tickets, and its greatest value is at the vertex', 'Choice A is the increase, not the price', 'Choice B is the price now',
     'Choice D is the value of $x$ at which no tickets are sold'); named('challenge 4', q['trap'], q)

# challenge 5: a rational equation with a value that is not allowed
q = C[4]; ss_ = sides_of(fo(stem(5, True))[0]); full_ = obj(ss_[0]) - obj(ss_[1]); z_ = rsolve(full_, 'x'); den_ = sp.denom(sp.together(obj(ss_[1]))); cleared_ = sp.expand(sp.cancel(full_ * den_)); zc_ = zeros(cleared_)
bad_ = [v for v in zc_ if den_.subs(X_, v) == 0]
ok('challenge 5: clearing the denominators gives -4 and 3, and 3 makes a denominator zero, so -4 is the only solution', z_ == [-4] and zc_ == [-4, 3] and bad_ == [3] and same(den_, X_ * (X_ - 3))
   and sp.simplify(full_.subs(X_, z_[0])) == 0, (z_, zc_, bad_))
piece(stem(5, True), [], Eq('x', z_))
n_ = piece(sol(5, True), [0, 3], Eq('x', z_), Is(den_), Eq('x', zc_), Std0(cleared_), Fact0(cleared_), Eq('x', [zc_[0]]), Eq('x', [zc_[1]]), Eq('x', bad_), Is(X_ - bad_[0]), Eq('x', z_)); f_ = fo(sol(5, True))
ok('challenge 5 sol: the equation is multiplied by x(x - 3), and the value 3 is set aside', f_[0] == fo(stem(5, True))[0] and f_[1] == 'x(x - 3)' and n_ == [0, bad_[0]] and same(lhs(sol(5, True), 2, 0) - lhs(sol(5, True), 2, 1), cleared_), f_)
says('challenge 5', q['stem'], 'What are all of the solutions of the equation')
says('challenge 5', q['sol'], 'Step 1: multiply both sides by', 'Step 2: get zero on one side.', 'Step 3: factor.', 'Step 4: check the denominators.', 'so $3$ is not a solution. The only solution is $x = -4$')
piece(trap(5, True), [0]); choices('challenge 5', q, r_nums, eq_plain, z_, {'C': zc_, 'B': bad_, 'D': sorted(-v for v in zc_)})
says('challenge 5 trap', q['trap'], 'A value that makes a denominator $0$ cannot be a solution of the original equation', 'Choice C keeps both values from the factoring', 'Choice B keeps the value that is not allowed',
     'Choice D has the signs of both values reversed'); named('challenge 5', q['trap'], q)

# challenge 6: a count of integers
q = C[5]; set_ = ineq_set(fo(stem(6, True))[0], 'x'); lo_, hi_ = sorted(set_.boundary); ints_ = [v for v in range(-60, 61) if sp.Integer(v) in set_]; m_ = re.fullmatch(r'\|(\d+)x - (\d+)\| \\lt (\d+)', fo(stem(6, True))[0])
ok('challenge 6: an inequality of the form |mx - c| < d', m_ is not None, fo(stem(6, True)))
mm_, cc_, dd_ = (int(v) for v in m_.groups()); piece(stem(6, True), [], Ineq('x', set_))
n_ = piece(sol(6, True), [cc_, mm_] + ints_ + [len(ints_)], Ineq('x', set_), Ineq('x', set_), Ineq('x', set_), Ineq('x', set_)); f_ = fo(sol(6, True))
ok('challenge 6 sol: the numbers between -3 and 6; the integers among them are -2 to 5, which is 8 integers', set_ == between(-3, 6) and ints_ == list(range(-2, 6)) and len(ints_) == 8 and f_[0] == fo(stem(6, True))[0]
   and f_[1:] == [r'-%s \lt %sx - %s \lt %s' % (dd_, mm_, cc_, dd_), r'%s \lt %sx \lt %s' % (-dd_ + cc_, mm_, dd_ + cc_), r'%s \lt x \lt %s' % (lo_, hi_)], (set_, ints_))
says('challenge 6', q['stem'], 'How many integers satisfy the inequality'); says('challenge 6', q['sol'], 'Step 1: write it without the bars.', 'Step 2: add $3$ to all three parts.', 'Step 3: divide by $2$.', 'Step 4: count the integers.', 'which is $8$ integers')
n2_ = piece(trap(6, True), [lo_, hi_, 0], Is(hi_ - lo_, sides=2))
ok('challenge 6 trap: the ends are -3 and 6, and their difference is written out', fo(trap(6, True)) == ['%s - (%s) = %s' % (hi_, lo_, hi_ - lo_)] and 0 in ints_ and lo_ not in set_ and hi_ not in set_, fo(trap(6, True)))
choices('challenge 6', q, r_expr, eq_same, len(ints_), {'D': len(ints_) + 2, 'C': hi_ - lo_, 'A': len(ints_) - 1})
says('challenge 6 trap', q['trap'], 'are not included, because the inequality is strict', 'Choice D counts both ends', 'which is the length of the interval', 'Choice A leaves out $0$'); named('challenge 6', q['trap'], q)

# exit 1
q = E[0]; p_ = first('exit 1 q'); four_ = each_by_each(*groups(fo('exit 1 q')[0])); piece('exit 1 q', [], Is(p_)); piece('exit 1 exp', [], Is(p_, sides=2), Is(p_))
ok('exit 1: the four products in order, then the standard form', fo('exit 1 exp') == ['%s = %s' % (fo('exit 1 q')[0], fmt_terms(four_)), std_text(p_)], fo('exit 1 exp'))
choices('exit 1', q, r_expr, eq_same, p_, {'A': four_[0][0] * X_ ** 2 + four_[3][0], 'B': four_[0][0] * X_ ** 2 - (abs(four_[1][0]) + abs(four_[2][0])) * X_ + four_[3][0], 'D': four_[0][0] * X_ ** 2 - coeffs(p_)[1] * X_ + four_[3][0]})
says('exit 1', q['q'], 'Which of the following expressions is equivalent to')
says('exit 1', q['exp'], 'The first choice leaves out the two middle products, the second subtracts both of them, and the last has the sign of the middle term reversed')
ok('exit 1: the keyed choice is the third, the one that the explanation does not describe as a mistake', q['correct'] == 2)

# exit 2
q = E[1]; e_ = zero_form('exit 2 q'); z_ = zeros(e_); piece('exit 2 q', [], Std0(e_)); n_ = piece('exit 2 exp', [0, -6], Fact0(e_), Eq('x', [z_[1]]), Eq('x', [z_[0]]), Is(X_ - z_[1]))
ok('exit 2: the solutions are -8 and -6, both negative; the factor (x + 6) is zero at -6', z_ == [-8, -6] and n_ == [0, z_[1]] and all(v < 0 for v in z_), z_)
choices('exit 2', q, r_nums, eq_plain, z_, {'B': sorted([z_[0], -z_[1]]), 'C': sorted([-z_[0], z_[1]]), 'D': sorted(-v for v in z_)})
says('exit 2', q['q'], 'What are the solutions of the equation'); says('exit 2', q['exp'], 'so both solutions are negative. The other choices change the sign of one solution or of both', 'so $x = -6$ or $x = -8$')

# exit 3
q = E[2]; q_ = lhs('exit 3 q', 0, 1); xv_, yv_, up_ = vertex(q_); cs_ = coeffs(q_); piece('exit 3 q', [], Holds(y=q_)); n_ = piece('exit 3 exp', [3, 22, -9, 31, 9], Eq('x', [xv_]), Eq('y', [yv_]))
sq_ = cs_[0] * xv_ ** 2
ok('exit 3: the vertex is at x = 3, where y is 13, the greatest value; the two computations are written out', (xv_, yv_, up_) == (3, 13, False) and side_text('exit 3 q', 0, 1) == std_text(q_)
   and fo('exit 3 exp') == ['x = %s = %s' % (vertex_text(q_, dot=True), xv_), 'y = %s = %s' % (at_text(q_, xv_), yv_)], fo('exit 3 exp'))
ok('exit 3: the numbers of the explanation: 3 is where the maximum happens, 22 leaves out the -9, and 31 adds 9', n_ == [xv_, yv_ - sq_, sq_, yv_ - 2 * sq_, -sq_], n_)
choices('exit 3', q, r_expr, eq_same, yv_, {'A': xv_, 'C': yv_ - sq_, 'D': yv_ - 2 * sq_})
says('exit 3', q['q'], 'What is the %s value of' % ('least' if up_ else 'greatest'))
says('exit 3', q['exp'], 'The value $3$ is where the maximum happens, not the maximum', 'The value $22$ leaves out the $-9$, and $31$ adds $9$ in place of subtracting it')

# ───────────────────────── key words: the wording that carries the mathematics ─────────────────────────
# The checks above recompute numbers and formulas. A sentence such as "a negative discriminant gives no real solutions"
# has little to recompute, so it is also read: for every piece of the sheet, the words that carry the mathematics (signs,
# directions, names of the parts of a formula, operations, "not", "same", "both", "and", "or" and the like) and the
# formulas with a letter and no equals sign are listed in order, and the list must be the one in the table below. The
# table was read line by line against the mathematics when it was written; it is a record of that reading, not a computation.
READ_PIECES = dict(PIECES)
for k_, s_ in enumerate(S, 1):
    READ_PIECES['step %d name' % k_] = s_['name']
for si_, sec_ in enumerate(FL):
    READ_PIECES['skill %s' % SEC[si_]] = sec_['sec']
    for ii_, it_ in enumerate(sec_['items'], 1):
        if it_.get('opts'):
            READ_PIECES['skill %s%d choices' % (SEC[si_], ii_)] = ' | '.join(it_['opts'])
for nm_, qs_ in (('practice', G), ('challenge', C)):
    for k_, q_ in enumerate(qs_, 1):
        READ_PIECES['%s %d choices' % (nm_, k_)] = ' | '.join(q_['options'])
for k_, q_ in enumerate(E, 1):
    READ_PIECES['exit %d choices' % k_] = ' | '.join(q_['opts'])
for name_, f_ in FG.items():
    READ_PIECES['figure %s' % name_] = f_['alt'] + ' | ' + (f_.get('note') or '')
for key_ in ('main_idea', 'note3', 'ask', 'calc', 'second_ideas', 'shape', 'next_time'):
    READ_PIECES['page %s' % key_] = B.PAGE[key_]

KEYWORD = (r'[xy]-ax[ie]s|[xy]-coordinates?|[xy]-intercepts?|square roots?|less than|greater than|more than|at least|at most|standard form|factored form|vertex form|number line|zero product|'
           r'left|right|up|down|above|below|upward|downward|positive|negative|greatest|least|highest|lowest|maximum|minimum|greater|lesser|larger|smaller|longer|fewer|'
           r'opposite|half|halves|halfway|twice|double|first|second|third|fourth|last|middle|outer|inner|'
           r'zeros?|factors?|factored|factoring|solutions?|vertex|discriminant|coefficients?|constant|terms?|numerators?|denominators?|top|bottom|binomials?|trinomial|polynomials?|quadratic|degree|'
           r'sums?|products?|differences?|adds?|added|adding|subtracts?|subtracted|subtracting|multipl(?:y|ies|ied|ying)|divid(?:e|es|ed|ing)|squared?|squares|squaring|cancels?|cancell?(?:ed|ing)|combine|'
           r'same|different|equal|equals|not|no|never|always|both|only|each|every|all|one|two|three|four|other|another|neither|either|whole|none|'
           r'real|complex|rational|integers?|perfect|undefined|allowed|included|strict|'
           r'and|or|before|after|then|signs?|changes?|changed|keeps?|reversed|wrong|loses|'
           r'area|perimeter|width|length|height|time|price|revenue|profit|ground|seconds|feet|inches|dollars|tickets|'
           r'crosses|touches|opens|turns|between|within|from|to|at|parabola|graph|open|filled|circles?|ends?|inside|outside|units?|'
           r'remainders?|divisors?|quotient|tangent|horizontal|rises')


def keywords(text):
    """The key words of a piece of text and its formulas with a letter and no equals sign, in order."""
    t_ = re.sub(r'\$([xy])\$-', r'\1-', joined(plain(text)))            # a formula printed in pieces for a phone is read as one
    t_ = re.sub(r'<[^>]+>', ' ', t_).replace('&nbsp;', ' ')
    out = []
    for m_ in re.finditer(r'%s|(?<![\w-])(?i:%s)(?![\w-])' % (B.FORMULA, KEYWORD), t_):
        if m_.group(1) is None:
            out.append(m_.group(0).lower())
        elif '=' not in m_.group(1) and re.search(r'[A-Za-z]', re.sub(r'\\[A-Za-z]+', '', m_.group(1))):
            out.append('[' + m_.group(1).replace(' ', '') + ']')
    return ' '.join(out)


if '--keywords' in sys.argv:
    print('READ' + ' = {')
    for lb_, tx_ in READ_PIECES.items():
        print('    %r: %r,' % (lb_, keywords(tx_)))
    print('}')

READ = {
    'rules intro': 'at to and polynomial and polynomials multiplying polynomials factoring quadratic factoring quadratic and discriminant between zeros factors and and maximum or minimum quadratic four rational and parabola and remainder then to and up to after',
    'rule 1': 'polynomials to multiply two polynomials multiply each term first each term second then combine terms two binomials four products first outer inner last two binomials difference squares square sum square difference subtracting sign changes sign every term inside',
    'rule 1 ex A': '[3x] multiplies both terms inside',
    'rule 1 ex B': 'four products first outer inner and last and two middle products combine',
    'rule 1 ex C': '',
    'rule 1 ex D': 'middle term twice product [x] and',
    'rule 1 ex E': 'outer and inner products [-12x] and [12x] cancel',
    'rule 1 ex F': 'each two terms first factor multiplies all three terms second',
    'rule 1 ex G': 'sign changes all three signs second polynomial',
    'rule 1 note': 'squaring binomial three terms not two [(x-6)^2] [(x-6)(x-6)]',
    'rule 2': 'factoring polynomial product factoring multiplying factor first greatest factor every term trinomial [x^2+bx+c] two multiply to [c] and add to [b] two factors signs [c] positive two same sign [b] [c] negative one positive and one negative difference squares perfect square and coefficient [ax^2+bx+c] two multiply to [ac] and add to [b] middle term and factor multiply factors product polynomial',
    'rule 2 ex A': 'greatest factor two terms [3x]',
    'rule 2 ex B': '[x^2+11x+30] two multiply to and add to and',
    'rule 2 ex C': '[x^2-2x-24] two multiply to and add to and',
    'rule 2 ex D': 'and each difference two squares',
    'rule 2 ex E': 'first and last terms squares and middle term twice product [x] and',
    'rule 2 ex F': '[2x^2+7x+3] product [ac] and two multiply to and add to and middle term and',
    'rule 2 ex G': 'factor trinomial to factor',
    'rule 2 note': 'sum two squares [x^2+9] not factor real only difference two squares',
    'rule 3': 'quadratic factoring product equals zero at least one factors zero to quadratic zero one factor other and each factor equal to zero zero product then or standard form every term to one first other solutions solutions and square roots [k] positive two solutions and factor not divide both [x] loses solution factor [x] solutions and zeros quadratic',
    'rule 3 ex A': 'factor left then or or',
    'rule 3 ex B': 'first then or',
    'rule 3 ex C': '[9x] to left then or',
    'rule 3 ex D': 'factor left then or or',
    'rule 3 ex E': 'square root both or or',
    'rule 3 ex F': 'feet longer and area square feet width [x] feet and width negative and feet feet',
    'rule 3 note': 'solution and',
    'rule 4': 'quadratic and discriminant quadratic every quadratic not factor square root discriminant real solutions solutions discriminant [b^2-4ac] positive two different real solutions zero one real solution negative no real solutions two solutions complex perfect square [a] [b] and [c] integers and discriminant perfect square solutions rational and quadratic factors standard form first one before [a] [b] and [c]',
    'rule 4 ex A': 'and discriminant solutions and',
    'rule 4 ex B': 'discriminant solutions and',
    'rule 4 ex C': 'discriminant positive two different real solutions not perfect square quadratic not factor integers',
    'rule 4 ex D': 'discriminant one real solution left perfect square and solution',
    'rule 4 ex E': 'discriminant negative no real solutions and graph not x-axis',
    'rule 4 ex F': 'one real solution and [k] positive discriminant and',
    'rule 4 note': '[a] [b] and [c] signs and negative',
    'rule 5': 'factors and zero polynomial [x] polynomial equal each zero factor polynomial and graph x-axis zero and factor [r] zero polynomial [(x-r)] factor graph real zeros x-intercepts graph from zeros to quadratic zeros [r] and [s] one graph [a] polynomial zero sum and product zeros [x^2+bx+c] add to [-b] and multiply to [c] coefficient first coefficient not divide zeros [ax^2+bx+c] add to [-\\dfrac{b}{a}] and multiply to [\\dfrac{c}{a}] quadratic at most two real zeros and polynomial degree three at most three squared factor factor [(x-3)^2] zero graph touches x-axis and turns',
    'rule 5 ex A': 'parabola above zeros and and graph crosses x-axis at two',
    'rule 5 ex B': 'zeros [x^2+2x-15] from factors zeros and',
    'rule 5 ex C': 'quadratic zeros at and and graph and',
    'rule 5 ex D': 'zero [x^3-3x^2+4] zero and [(x-2)] factor',
    'rule 5 ex E': 'polynomial [x(x+4)(x-1)] degree three and three zeros and',
    'rule 5 ex F': 'zeros [x^2-9x+14] and sum opposite coefficient [x] and product constant term',
    'rule 5 ex G': 'solutions not rational only sum or product sum and product neither one',
    'rule 5 note': 'sign changes between zero and factor zero from factor [(x+5)] [x+5] [x]',
    'rule 6': 'and minimum quadratic graph quadratic parabola and vertex vertex greatest or least maximum height greatest area least vertex at one [a] negative parabola opens downward and vertex maximum [a] positive opens upward and vertex minimum [x] quadratic maximum or minimum halfway vertex halfway between two zeros vertex form greatest [y] and at two maximum or one',
    'rule 6 ex A': 'upward and height feet after [t] seconds vertex at maximum height feet and after seconds',
    'rule 6 ex B': 'parabola above vertex at parabola opens upward least [y]',
    'rule 6 ex C': 'parabola zeros at and vertex halfway between at greatest',
    'rule 6 ex D': 'perimeter feet one [x] feet to [20-x] feet and area [x(20-x)] square feet area [x] or greatest halfway between at greatest area square feet',
    'rule 6 ex E': 'profit dollars [x] price one dollars profit greatest at price greatest profit',
    'rule 6 ex F': 'quadratic vertex form squared never negative least [y] and at',
    'rule 6 note': 'maximum or minimum two vertex and or to one',
    'rule 7': 'rational polynomial top and polynomial bottom factor top and bottom then cancel factors factor numerator and denominator then cancel factors factors only cancel factors not terms cancels [\\dfrac{x+6}{x+2}] [x] term and not factor not allowed [x] denominator not allowed after factor cancels multiply and divide multiply to divide multiply add and subtract denominator first multiply both denominator and no solution denominator',
    'rule 7 ex A': 'factor [(x+3)] cancels undefined at and at',
    'rule 7 ex B': '[x] not top and bottom factor [3x]',
    'rule 7 ex C': 'add [\\dfrac{2}{x}] and [\\dfrac{3}{x+1}] denominator [x(x+1)]',
    'rule 7 ex D': 'factors [(x+5)] and [(x-2)] both cancel',
    'rule 7 ex E': 'multiply both [x] and solutions and and neither one denominator',
    'rule 7 ex F': '[\\dfrac{x-1}{x^2-16}] undefined at and at',
    'rule 7 note': 'to terms not cancel at [\\dfrac{x+6}{x+2}] not',
    'rule 8': 'and from zero never negative or two [k] positive or less than [|x|\\ltk] [-k\\ltx\\ltk] within [k] zero greater than [|x|\\gtk] [x\\lt-k] or [x\\gtk] [k] from zero first one before no solution never negative no solution [|x-c|] between [x] and [c] number line',
    'rule 8 ex A': 'two and or both units from',
    'rule 8 ex B': 'first then or or',
    'rule 8 ex C': '[|x-2|\\lt5] [-5\\ltx-2\\lt5] and add to all three [-3\\ltx\\lt7] number line above within units',
    'rule 8 ex D': '[|2x+1|\\geq9] two [2x+1\\leq-9] and [2x+1\\geq9] [x\\leq-5] or [x\\geq4]',
    'rule 8 ex E': 'no solution never negative',
    'rule 8 ex F': 'within [x] [|x-50|\\leq3] [47\\leqx\\leq53]',
    'rule 8 note': 'less than one between two greater than two one each',
    'rule 9': 'and parabola and parabola at two at one or not at all each solution two equal both [y] two equal to each other every term to one and quadratic [x] other each [x] to [y] discriminant quadratic positive two zero one and negative no one discriminant zero touches parabola at one tangent to parabola graph graph both solutions',
    'rule 9 ex A': 'above and parabola two equal and then or and at and',
    'rule 9 ex B': 'and parabola equal only solution touches parabola at one',
    'rule 9 ex C': 'and parabola equal discriminant negative no real solutions and not parabola',
    'rule 9 ex D': 'horizontal same parabola and or and',
    'rule 9 ex E': 'parabola at one equal discriminant',
    'rule 9 note': 'at and parabola same [y] one to and parabola',
    'rule 10': 'remainder polynomial divided [x-2] remainder remainder remainder no remainder remainder polynomial divided [x-a] polynomial at to [x] divisor divisor [x+3] remainder zero remainder divisor [x-a] factor polynomial and [a] zero polynomial equals divisor quotient remainder coefficient remainder equal to remainder and',
    'rule 10 ex A': '[x^3-4x+5] divided [x-2] remainder at',
    'rule 10 ex B': '[2x^2+3x-7] divided [x+3] to remainder',
    'rule 10 ex C': 'same [x^2+5x+1] divided [x-2] [x+7] remainder at',
    'rule 10 ex D': '[x^3+kx-6] divided [x-2] remainder and',
    'rule 10 ex E': '[x^3-7x+6] divided [x-2] remainder remainder [x-2] factor polynomial and zero',
    'rule 10 note': 'remainder and zero same zero [x] remainder',
    'mistake 1': 'binomial term term [(x+5)^2] not [x^2+25] middle term [10x] from outer and inner products',
    'mistake 2': 'factors wrong signs and multiply to and add to product [(x+7)(x-2)] multiplies to [x^2+5x-14] wrong middle term',
    'mistake 3': 'factor equal to other zero not zero product multiply and first and solutions and',
    'mistake 4': 'both dividing both [x] only every term to one and factor and or',
    'mistake 5': 'negative sign discriminant discriminant not subtracting negative product adds',
    'mistake 6': 'sign zero factor quadratic zeros and factors [(x-2)] and [(x+5)] not [(x+2)] and [(x-5)] each factor at zero',
    'mistake 7': 'time height vertex at and maximum height maximum height not',
    'mistake 8': 'only one two solutions and after first',
    'mistake 9': 'one and to or [y] and',
    'mistake 10': 'wrong sign to remainder [x^2+4x+1] divided [x+2] not remainder divisor [x-2]',
    'step 1 rule': '',
    'step 1 say': 'multiply each product first then combine and sign second product',
    'step 1 prob': '[(2x-5)^2-(x+3)(x-3)] polynomial standard form',
    'step 1 sol': '[(2x-5)^2-(x+3)(x-3)] square binomial multiply second subtract',
    'step 1 trap': 'subtracting at end [3x^2-20x+16] sign [(x^2-9)] changes both signs added',
    'step 1 quick check q': 'coefficient [x] product [(x+8)(x-3)]',
    'step 1 quick check exp': '',
    'step 2 rule': 'factor first then two multiply to [c] and add to [b]',
    'step 2 say': 'factor before then factor left and multiply to',
    'step 2 prob': 'factor [3x^2-6x-45]',
    'step 2 sol': '[3x^2-6x-45] factor two two multiply to and add to and factors [3(x+3)(x-5)] and multiplying polynomial',
    'step 2 trap': 'at [3(x^2-2x-15)] trinomial inside factors factoring not',
    'step 2 quick check q': '[c]',
    'step 2 quick check exp': 'two multiply to and add to and',
    'step 3 rule': 'then or',
    'step 3 say': 'zero one before factor then each factor equal to zero',
    'step 3 prob': 'solutions',
    'step 3 sol': 'zero one factor each factor equal to zero or or and',
    'step 3 trap': 'factoring left and each factor equal to zero product only other',
    'step 3 quick check q': 'positive solution',
    'step 3 quick check exp': 'or positive solution',
    'step 4 rule': 'solutions',
    'step 4 say': '[a] [b] and [c] signs discriminant first solutions to',
    'step 4 prob': 'solutions real solutions',
    'step 4 sol': 'and discriminant first and both terms numerator divided discriminant second negative second no real solutions',
    'step 4 trap': 'dividing only denominator divides both terms numerator',
    'step 4 quick check q': 'discriminant',
    'step 4 quick check exp': '',
    'step 5 rule': 'quadratic zeros [r] and [s]',
    'step 5 say': 'factor each zero sign changed then one graph to [a]',
    'step 5 prob': 'parabola above crosses x-axis at and at and crosses y-axis at parabola factored form',
    'step 5 sol': 'zeros at and and factor each zero and parabola opens downward negative [a]',
    'step 5 trap': 'at parabola same zeros crosses y-axis at y-intercept [a]',
    'step 5 quick check q': 'polynomial [(x-6)(x+1)] two zeros lesser zero',
    'step 5 quick check exp': 'zeros and and lesser one',
    'step 6 rule': 'vertex halfway between two zeros',
    'step 6 say': 'vertex first then to greatest or least and two',
    'step 6 prob': 'three fourth feet each two [x] feet area [x(120-2x)] square feet greatest area',
    'step 6 sol': 'feet and area [x(120-2x)] square feet zeros area or vertex halfway between zeros at area square feet',
    'step 6 trap': 'length and not area square area only square feet',
    'step 6 quick check q': 'least',
    'step 6 quick check exp': 'vertex at',
    'step 7 rule': 'factor numerator and denominator then cancel factors',
    'step 7 say': 'factor before cancel then at denominator to not allowed',
    'step 7 prob': '[\\dfrac{x^2+x-12}{x^2-16}] [x] not allowed',
    'step 7 sol': '[\\dfrac{x^2+x-12}{x^2-16}] factor numerator factor denominator cancel factor not allowed denominator at and at neither allowed',
    'step 7 trap': 'cancelling [x^2] top [x^2] bottom terms not factors not cancel',
    'step 7 quick check q': '[x] not [\\dfrac{8x^3}{2x}] to [kx^2] [k]',
    'step 7 quick check exp': '',
    'step 8 rule': '[|x|\\ltk] [-k\\ltx\\ltk]',
    'step 8 say': 'first then same to all three',
    'step 8 prob': '[|2x-3|\\leq7] number line above solutions',
    'step 8 sol': '[|2x-3|\\leq7] [-7\\leq2x-3\\leq7] add to all three [-4\\leq2x\\leq10] divide [-2\\leqx\\leq5] at less than',
    'step 8 trap': 'only [2x-3\\leq7] [x\\leq5] and left end',
    'step 8 quick check q': 'two solutions lesser solution',
    'step 8 quick check exp': 'and lesser solution',
    'step 9 rule': 'two [y] equal [x] then [y]',
    'step 9 say': 'two equal first after [x] [y] and',
    'step 9 prob': 'parabola at two two',
    'step 9 sol': 'and equal zero one factor or [y] from and and parabola and',
    'step 9 trap': 'at and x-coordinates each one y-coordinate',
    'step 9 quick check q': 'parabola at two greater two x-coordinates',
    'step 9 quick check exp': 'and or greater one',
    'step 10 rule': 'remainder polynomial divided [x-a] polynomial at',
    'step 10 say': 'divisor zero and keep each sign',
    'step 10 prob': 'remainder [2x^3-3x^2+4x-5] divided [x-2] remainder same polynomial divided [x+1]',
    'step 10 sol': '[2x^3-3x^2+4x-5] divided [x-2] and [x+1] first divisor [x-2] at second divisor [x+1] at remainders and',
    'step 10 trap': 'divisor [x+1] divisor at to',
    'step 10 quick check q': '[x^2+kx+3] divided [x-1] remainder [k]',
    'step 10 quick check exp': '',
    'skill A1 q': '[b]',
    'skill A1 exp': 'and',
    'skill A2 q': 'coefficient [x] [(3x-5)^2]',
    'skill A2 exp': 'middle term twice product [3x] and',
    'skill A3 q': '[c]',
    'skill A3 exp': 'two multiply to and add to and',
    'skill A4 q': 'factor [x^2-3x-40]',
    'skill A4 exp': '[x-8] factor other factor [x+5] not [x-5] or [x+8]',
    'skill B1 q': 'positive solution',
    'skill B1 exp': 'or',
    'skill B2 q': 'sum two solutions',
    'skill B2 exp': 'solutions and and',
    'skill B3 q': 'two solutions greater solution',
    'skill B3 exp': 'and or',
    'skill B4 q': 'negative solution',
    'skill B4 exp': 'or',
    'skill C1 q': 'discriminant',
    'skill C1 exp': '',
    'skill C2 q': 'real solutions',
    'skill C2 exp': 'discriminant negative no real solutions',
    'skill C3 q': 'one real solution [c]',
    'skill C3 exp': 'discriminant and',
    'skill C4 q': 'solutions [1\\pm\\sqrt{k}] [k]',
    'skill C4 exp': 'discriminant solutions',
    'skill D1 q': 'polynomial [(x+9)(x-4)] two zeros sum',
    'skill D1 exp': 'zeros and and',
    'skill D2 q': 'parabola below crosses x-axis at and at x-coordinate vertex',
    'skill D2 exp': 'vertex halfway between two',
    'skill D3 q': 'greatest',
    'skill D3 exp': 'vertex at',
    'skill D4 q': 'height feet [t] seconds after seconds to maximum height',
    'skill D4 exp': 'vertex at time not height',
    'skill E1 q': '[x] not [\\dfrac{x^2-36}{x+6}] to [x-c] [c]',
    'skill E1 exp': '',
    'skill E2 q': '[\\dfrac{x+2}{x^2-5x}] undefined at and at one other [x]',
    'skill E2 exp': 'denominator at and at',
    'skill E3 q': 'greater solution',
    'skill E3 exp': 'and',
    'skill E4 q': 'solutions [|x+1|\\lt8] [x] [a\\ltx\\lt7] [a]',
    'skill E4 exp': '[-8\\ltx+1\\lt8] and subtracting from all three [-9\\ltx\\lt7]',
    'skill F1 q': 'parabola at two positive x-coordinate',
    'skill F1 exp': 'or',
    'skill F2 q': 'parabola at two sum x-coordinates two',
    'skill F2 exp': 'x-coordinates and and',
    'skill F3 q': 'parabola at two y-coordinate greater x-coordinate',
    'skill F3 exp': 'and or at',
    'skill F4 q': 'parabola',
    'skill F4 exp': 'only solution at one',
    'skill G1 q': 'remainder [x^3+2x^2-5] divided [x-2]',
    'skill G1 exp': '',
    'skill G2 q': 'remainder [x^2-5x+3] divided [x+2]',
    'skill G2 exp': 'divisor [x+2] at',
    'skill G3 q': 'sum two solutions',
    'skill G3 exp': 'sum solutions [-\\dfrac{b}{a}]',
    'skill G4 q': 'product two solutions',
    'skill G4 exp': 'product solutions [\\dfrac{c}{a}]',
    'practice 1 stem': 'to [(3x-2)(x+5)]',
    'practice 1 sol': '[(3x-2)(x+5)] multiply each terms [3x^2+15x-2x-10] combine terms [3x^2+13x-10]',
    'practice 1 trap': 'two binomials four products keeps only first and last products adds and to middle coefficient and wrong sign last product',
    'practice 2 stem': 'factored form [x^2-5x-36]',
    'practice 2 sol': '[x^2-5x-36] two two multiply to and add to and factors [(x-9)(x+4)] [x^2-5x-36]',
    'practice 2 trap': 'two multiply to and add to signs reversed middle term [5x] and add to [x^2-36] no middle term',
    'practice 3 stem': 'solutions',
    'practice 3 sol': 'factor two multiply to and add to and each factor equal to zero or or',
    'practice 3 trap': 'each factor at solution factor [(x-3)] solution signs from factors and each change sign one solution',
    'practice 4 stem': 'solutions',
    'practice 4 sol': 'and discriminant',
    'practice 4 trap': '[-b] and denominator divides both terms numerator [-b] divides only and not divide at all',
    'practice 5 stem': 'parabola crosses x-axis at and at and crosses y-axis at parabola',
    'practice 5 sol': 'zeros at and and factor each zero and',
    'practice 5 trap': 'each zero factor opposite sign and y-intercept zeros at and opens downward and crosses y-axis at right zeros crosses y-axis at',
    'practice 6 stem': 'height feet [t] seconds after maximum height feet',
    'practice 6 sol': 'time vertex height at time',
    'practice 6 trap': 'vertex time maximum and time height time seconds at end height at [t]',
    'practice 7 stem': 'to [(x+4)^2-(x-4)^2]',
    'practice 7 sol': '[(x+4)^2-(x-4)^2] square each binomial and subtract',
    'practice 7 trap': 'each square middle term and sign changes every sign second square squares term term adds two squares subtracting two squares equal',
    'practice 8 stem': 'length inches more than width and area square inches perimeter inches',
    'practice 8 sol': 'width [w] inches length [w+5] inches and area square inches factor or width positive perimeter length and perimeter',
    'practice 8 trap': 'width and perimeter width adds width and length half perimeter area',
    'practice 9 stem': 'all [x] [\\dfrac{x^2-2x-15}{x^2-25}] to',
    'practice 9 sol': '[\\dfrac{x^2-2x-15}{x^2-25}] factor numerator factor denominator cancel factor',
    'practice 9 trap': 'only factor whole numerator and whole denominator cancels cancels [x^2] terms cancels [x] terms wrong signs both factors',
    'practice 10 stem': 'all solutions [|x-4|\\gt6]',
    'practice 10 sol': '[|x-4|\\gt6] two [x-4\\lt-6] or [x-4\\gt6] add each [x\\lt-2] or [x\\gt10]',
    'practice 10 trap': 'solutions more than units from either keeps only one solution [|x-4|\\lt6] subtracts adding',
    'practice 11 stem': 'and parabola at two sum y-coordinates two',
    'practice 11 sol': 'and equal factor or each [y] from and add',
    'practice 11 trap': 'x-coordinates and y-coordinates sum x-coordinates y-coordinate one only multiplies two y-coordinates adding',
    'practice 12 stem': 'polynomial [x^3-2x^2+kx+5] divided [x-3] remainder [k]',
    'practice 12 sol': '[x^3-2x^2+kx+5] divisor [x-3] and remainder to [x-3] at and equal to remainder and',
    'practice 12 trap': 'remainder polynomial at equal to at and not divide remainder not [k] wrong sign',
    'practice 13 stem': 'two real solutions sum two solutions',
    'practice 13 sol': 'coefficients and sum from coefficients two solutions add to [-\\dfrac{b}{a}] quadratic two solutions added square roots cancel and sum',
    'practice 13 trap': 'sum [-\\dfrac{b}{a}] both negative sign and not divide coefficient negative sign product two solutions [\\dfrac{c}{a}]',
    'challenge 1 stem': 'one solution other solution',
    'challenge 1 sol': 'and solution [k] and factor other solution',
    'challenge 1 trap': 'solution coefficient and then factored [k] wrong sign and opposite [k] product two solutions constant term',
    'challenge 2 stem': '[k] two different real solutions',
    'challenge 2 sol': 'two different real solutions discriminant positive [36-4k\\gt0] [4k\\lt36] [k\\lt9]',
    'challenge 2 trap': 'two different real solutions positive discriminant discriminant one solution negative at [4k\\lt36] and not divide',
    'challenge 3 stem': 'upward from height feet [t] seconds after after seconds ground',
    'challenge 3 sol': 'ground height to zero divide factor or time time after positive',
    'challenge 3 trap': 'ground height zero and not vertex time maximum height maximum height height',
    'challenge 4 stem': 'tickets to price each added to price fewer tickets price dollars greatest revenue',
    'challenge 4 sol': 'tickets at and fewer tickets each added revenue after [x] price [10+x] dollars and [200-10x] tickets revenue [(10+x)(200-10x)] dollars zeros and vertex halfway between zeros at price dollars',
    'challenge 4 trap': 'revenue price tickets and greatest at vertex not price price [x] at no tickets',
    'challenge 5 stem': 'all solutions',
    'challenge 5 sol': 'multiply both [x(x-3)] zero one factor or denominators at denominator [x-3] not solution only solution',
    'challenge 5 trap': 'denominator solution keeps both from factoring keeps not allowed signs both reversed',
    'challenge 6 stem': 'integers [|2x-3|\\lt9]',
    'challenge 6 sol': '[|2x-3|\\lt9] [-9\\lt2x-3\\lt9] add to all three [-6\\lt2x\\lt12] divide [-3\\ltx\\lt6] integers and integers',
    'challenge 6 trap': 'ends and not included strict both ends subtracts ends length',
    'exit 1 q': 'to [(x-7)(x+2)]',
    'exit 1 exp': '[x^2-5x-14] first two middle products second subtracts both and last sign middle term reversed',
    'exit 2 q': 'solutions',
    'exit 2 exp': 'or factor [(x+6)] at both solutions negative other change sign one solution or both',
    'exit 3 q': 'greatest',
    'exit 3 exp': 'vertex at maximum not maximum and adds subtracting',
    'step 1 name': 'multiplying polynomials',
    'step 2 name': 'factoring',
    'step 3 name': 'quadratic factoring',
    'step 4 name': 'quadratic and discriminant',
    'step 5 name': 'zeros factors and',
    'step 6 name': 'maximum and minimum quadratic',
    'step 7 name': 'rational',
    'step 8 name': 'and',
    'step 9 name': 'and parabola',
    'step 10 name': 'remainder',
    'skill A': 'multiplying and factoring',
    'skill A4 choices': '[x-8] [x-5] [x+4] [x+8]',
    'skill B': 'quadratic',
    'skill C': 'quadratic and discriminant',
    'skill D': 'zeros maximum and minimum',
    'skill E': 'rational and',
    'skill F': 'and parabola',
    'skill G': 'remainders sums and products',
    'practice 1 choices': '[3x^2-10] [3x^2+3x-10] [3x^2+13x-10] [3x^2+13x+10]',
    'practice 2 choices': '[(x-9)(x+4)] [(x-6)(x+6)] [(x+9)(x-4)] [(x-12)(x+3)]',
    'practice 3 choices': 'and and and and',
    'practice 4 choices': '',
    'practice 5 choices': '',
    'practice 6 choices': '',
    'practice 7 choices': '[16x] [2x^2+32]',
    'practice 8 choices': '',
    'practice 9 choices': '[\\dfrac{x-3}{x-5}] [\\dfrac{2x+15}{25}] [\\dfrac{x+3}{x+5}]',
    'practice 10 choices': '[x\\lt-2] or [x\\gt10] [-2\\ltx\\lt10] [x\\lt-10] or [x\\gt2] [x\\gt10]',
    'practice 11 choices': '',
    'practice 12 choices': '',
    'practice 13 choices': '',
    'challenge 1 choices': '',
    'challenge 2 choices': '[k\\gt9] [k\\lt36] [k\\lt9]',
    'challenge 3 choices': '',
    'challenge 4 choices': '',
    'challenge 5 choices': 'only only and and',
    'challenge 6 choices': '',
    'exit 1 choices': '[x^2-14] [x^2-9x-14] [x^2-5x-14] [x^2+5x-14]',
    'exit 2 choices': 'and and and and',
    'exit 3 choices': '',
    'figure r_zeros': 'parabola opens upward crosses x-axis at and at and lowest at',
    'figure r_min': 'parabola opens upward lowest vertex at',
    'figure r_abs': 'number line from to open circles at and at and between at divides two and each',
    'figure s5': 'parabola opens downward crosses x-axis at and at and crosses y-axis at',
    'figure s8': 'number line from to filled circles at and at and between',
    'figure f_d2': 'parabola opens upward crosses x-axis at and at',
    'figure p5': 'parabola opens upward crosses x-axis at and at and crosses y-axis at',
    'figure r_meet': 'parabola opens upward and rises from left to right crosses parabola at and at',
    'page main_idea': 'quadratic more than one and each different factored form zeros standard form quadratic and vertex greatest or least multiplying and factoring quadratic from one to another each to and signs to',
    'page note3': 'no time each and multiply factoring to one',
    'page ask': 'before quadratic factors zeros solutions not factor vertex greatest or least then each sign',
    'page calc': 'quadratic one to zeros or vertex',
    'page second_ideas': 'solution coefficient discriminant positive height zero price changes denominator integers',
    'page shape': 'before quadratic',
    'page next_time': 'quadratic up',
}

for lb_, tx_ in READ_PIECES.items():
    ok('%s: its key words and its formulas with letters are the ones that were read' % lb_, keywords(tx_) == READ.get(lb_), keywords(tx_))
ok('the table of key words has a line for every piece of the sheet, and no other line', list(READ) == list(READ_PIECES), sorted(set(READ) ^ set(READ_PIECES)))

# ───────────────────────── 7. the figures, read back from what is drawn ─────────────────────────
def unminus(t):
    return t.replace('−', '-')


def P2(p):
    return sp.Tuple(sp.nsimplify(p[0], rational=True), sp.nsimplify(p[1], rational=True))


TICKS_LEFT_OUT = {'r_zeros': ([-2, 4], [-4]), 's5': ([-4, 2], [4]), 'f_d2': ([-2, 6], [-2]), 'p5': ([-2], [-6, -4]), 'r_meet': ([-4, 2], [2])}     # numbers along an axis that the curve or the label of a marked point would cross


def read_plane(name):
    """The coordinate plane of a figure: one pixel scale in both directions, a grid line at every whole number, the two
    axes with their arrowheads and letters, and the numbers along the axes at the places they name. Returns the figure,
    its labeled points (what the label states, the drawn point) and the pieces of its curve."""
    f = FG[name]; g = f['grid']; u = g['u']; (x0, x1), (y0, y1) = g['x'], g['y']
    X, Y, sc = geo_frame(f)
    ok('figure %s: one unit is %d pixels across and up, so the squares of the grid are square' % (name, u), abs(sc - u) < 1e-3 and f['pad'] == 0 and f['w'] == (x1 - x0) * u + 36
       and f['h'] == (y1 - y0) * u + 36 and not f.get('note') and abs((X(1) - X(0)) - u) < 1e-3 and abs((Y(0) - Y(1)) - u) < 1e-3, (sc, u, f['w'], f['h']))
    ok('figure %s: the origin is inside the grid, so both axes are drawn' % name, x0 < 0 < x1 and y0 < 0 < y1, (g['x'], g['y']))
    grid_ = [pl['pts'] for pl in f['polys'] if pl.get('cls') == 'grid']
    wide = lambda q_: max(p[0] for p in q_) - min(p[0] for p in q_)
    tall = lambda q_: max(p[1] for p in q_) - min(p[1] for p in q_)
    vert_ = sorted(round((min(p[0] for p in q_) + max(p[0] for p in q_)) / 2, 6) for q_ in grid_ if tall(q_) == y1 - y0 and wide(q_) < 0.2)
    horiz_ = sorted(round((min(p[1] for p in q_) + max(p[1] for p in q_)) / 2, 6) for q_ in grid_ if wide(q_) == x1 - x0 and tall(q_) < 0.2)
    ok('figure %s: a grid line at every whole number from %d to %d and from %d to %d, each one pixel wide and as long as the grid' % (name, x0, x1, y0, y1), vert_ == [i for i in range(x0, x1 + 1) if i] and horiz_ == [j for j in range(y0, y1 + 1) if j]
       and len(grid_) == len(vert_) + len(horiz_) and all(abs(wide(q_) * tall(q_) * u - ((y1 - y0) if tall(q_) == y1 - y0 else (x1 - x0))) < 0.02 for q_ in grid_), (vert_, horiz_))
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
    ok('figure %s: nothing else is written on the plane' % name, len(f['texts']) == 2 + len(xn_) + len(yn_) and f['sides'] == [] and f['circles'] == [] and f['rights'] == [] and f['ticks'] == [], len(f['texts']))
    out_x, out_y = TICKS_LEFT_OUT.get(name, ([], []))
    ok('figure %s: the numbers along the axes are every 2 units, each at the place it names, apart from %s and %s, which the curve or the label of a marked point would cross' % (name, out_x, out_y),
       xn_ == [i for i in range(x0, x1 + 1) if i and i % 2 == 0 and i not in out_x] and yn_ == [j for j in range(y0, y1 + 1) if j and j % 2 == 0 and j not in out_y]
       and all(i % 2 == 0 and x0 <= i <= x1 for i in out_x) and all(j % 2 == 0 and y0 <= j <= y1 for j in out_y), (xn_, yn_))
    ok('figure %s: each axis keeps at least two numbers, so the scale can be read' % name, len(xn_) >= 2 and len(yn_) >= 2, (xn_, yn_))
    labeled_ = []
    for p_ in f['pts']:
        t_ = unminus(p_['t']); d_ = P2(p_['p']); m_ = re.fullmatch(r'\((-?[\d.]+), (-?[\d.]+)\)', t_)
        if m_:                                                 # a pair of coordinates: the point is drawn there
            says_ = sp.Tuple(sp.nsimplify(m_.group(1), rational=True), sp.nsimplify(m_.group(2), rational=True))
            ok('figure %s: the label %s is on a drawn point at those coordinates' % (name, t_), p_['p'] in f['dots'] and says_ == d_, (p_['p'], says_))
        else:                                                  # a number: the point is on an axis, at that number
            says_ = sp.nsimplify(t_, rational=True) if re.fullmatch(r'-?[\d.]+', t_) else None
            ok('figure %s: the label %s is on a drawn point of an axis, at that number' % (name, t_), says_ is not None and p_['p'] in f['dots'] and ((d_[1] == 0 and d_[0] == says_) or (d_[0] == 0 and d_[1] == says_)), (p_['p'], t_))
        labeled_.append((says_, d_))
    ok('figure %s: every drawn point has a label and is inside the grid' % name, len(f['pts']) == len(f['dots']) and all(x0 <= d_[0] <= x1 and y0 <= d_[1] <= y1 for d_ in f['dots']), f['dots'])
    ok('figure %s: a negative number on the figure is written with a minus sign, not a hyphen' % name, all('-' not in t_['t'] for key_ in ('texts', 'pts', 'sides') for t_ in f[key_]))
    for nm_, bx0, by0, bx1, by1 in geo_text_boxes(f):                       # a number along an axis must not read as the label of a point
        if re.fullmatch(r'text [−-]?\d+', nm_):
            gap_ = min(math.hypot(max(bx0 - X(d_[0]), 0, X(d_[0]) - bx1), max(by0 - Y(d_[1]), 0, Y(d_[1]) - by1)) for d_ in f['dots']) if f['dots'] else 99
            ok('figure %s: the number %s along an axis is at least 12 pixels from every marked point' % (name, nm_[5:]), gap_ >= 12, round(gap_, 1))
    return f, labeled_, [s_ for s_ in f['segs'] if s_.get('cls') != 'ax']


def on_curve(segs, expr, tol=2e-3):
    """Short straight pieces that join end to end, with every end on the curve y = expr."""
    fn = sp.lambdify(X_, expr)
    return len(segs) >= 40 and all(s_.get('cls') is None for s_ in segs) and all(segs[i]['b'] == segs[i + 1]['a'] for i in range(len(segs) - 1)) \
        and all(abs(fn(p[0]) - p[1]) < tol for s_ in segs for p in (s_['a'], s_['b']))


def alt_numbers(name):
    return [sp.nsimplify(v, rational=True) for v in re.findall(r'(?<![\w.])-?\d+(?:\.\d+)?(?![\w])', unminus(FG[name]['alt']))]


def parabola_figure(name, q_, marked, edge, alt_nums, *alt_says):
    """A parabola on a plane: the curve of the equation that this script built from the builder's numbers, drawn from one
    edge of the grid to the same edge on the other side, with these points marked and labeled, and an alt text that says the same."""
    f, lab_, sg_ = read_plane(name); xv_, yv_, up_ = vertex(q_); gy_ = f['grid']['y']; gx_ = f['grid']['x']
    ok('figure %s: the parabola of the text, drawn from the %s edge of the grid on one side to the %s edge on the other' % (name, edge, edge), on_curve(sg_, q_) and sg_[0]['a'][1] == sg_[-1]['b'][1] == (gy_[1] if up_ else gy_[0])
       and edge == ('top' if up_ else 'bottom') and gx_[0] <= sg_[0]['a'][0] < xv_ < sg_[-1]['b'][0] <= gx_[1] and gy_[0] < yv_ < gy_[1], (sg_[0], sg_[-1], xv_, yv_))
    ok('figure %s: the marked points, each with its label' % name, len(lab_) == len(marked) and all(same(d_, P2(m_)) and (says_ == l_ if not isinstance(l_, tuple) else same(says_, P2(l_))) for (says_, d_), (m_, l_) in zip(lab_, marked))
       and all(q_.subs(X_, m_[0]) == m_[1] for m_, _ in marked), lab_)
    ok('figure %s: the alt text gives the same numbers and says which way the parabola opens' % name, alt_numbers(name) == [sp.nsimplify(v, rational=True) for v in alt_nums]
       and ('opens upward' in f['alt']) == up_ and ('opens downward' in f['alt']) == (not up_) and f['alt'].startswith('a coordinate grid with a parabola') and all(p in f['alt'] for p in alt_says), (alt_numbers(name), f['alt']))
    return f


def quad_of(d):
    return sp.Rational(str(d['a'])) * (X_ - d['r']) * (X_ - d['s'])


q_ = quad_of(B.ZEROS); xv_, yv_, _ = vertex(q_)
parabola_figure('r_zeros', q_, [((B.ZEROS['r'], 0), B.ZEROS['r']), ((B.ZEROS['s'], 0), B.ZEROS['s'])], 'top', [-2, 4, 1, sp.Rational(-9, 2)], 'it crosses the x-axis at −2 and at 4', 'its lowest point is at (1, −4.5)')
ok('figure r_zeros: the lowest point of the alt text is the vertex, and the zeros are the ones of Example A', (xv_, yv_) == (1, sp.Rational(-9, 2)) and zeros(q_) == [-2, 4] and same(q_, lhs('rule 5 ex A', 0, 1)), (xv_, yv_))
q_ = B.MINQ['a'] * X_ ** 2 + B.MINQ['b'] * X_ + B.MINQ['c']; xv_, yv_, _ = vertex(q_)
parabola_figure('r_min', q_, [((xv_, yv_), (xv_, yv_))], 'top', [4, 3], 'its lowest point is the vertex, at (4, 3)')
ok('figure r_min: the parabola of Example B, with no real zeros, so it stays above the x-axis', same(q_, lhs('rule 6 ex B', 0, 1)) and zeros(q_) == [] and (xv_, yv_) == (4, 3))
q_ = quad_of(B.S5)
parabola_figure('s5', q_, [((B.S5['r'], 0), B.S5['r']), ((B.S5['s'], 0), B.S5['s']), ((0, q_.subs(X_, 0)), q_.subs(X_, 0))], 'bottom', [-4, 2, 4], 'it crosses the x-axis at −4 and at 2, and it crosses the y-axis at 4')
ok('figure s5: the parabola of the keyed equation of step 5', same(q_, lhs('step 5 sol', 5, 1)))
q_ = quad_of(B.FD2)
f = parabola_figure('f_d2', q_, [((B.FD2['r'], 0), B.FD2['r']), ((B.FD2['s'], 0), B.FD2['s'])], 'top', [-2, 6], 'it crosses the x-axis at −2 and at 6')
ok('figure f_d2: the vertex, which the question asks for, is not marked and not in the alt text', all(d_[0] != vertex(q_)[0] for d_ in f['dots']) and 'vertex' not in f['alt'] and 'lowest' not in f['alt'])
ok('figure f_d2: no text states how wide this parabola is, so the reviewed shape is pinned here', same(q_, sp.Rational(1, 4) * (X_ + 2) * (X_ - 6)), q_)
q_ = quad_of(B.P5)
f = parabola_figure('p5', q_, [((B.P5['r'], 0), B.P5['r']), ((B.P5['s'], 0), B.P5['s']), ((0, q_.subs(X_, 0)), q_.subs(X_, 0))], 'top', [-2, 3, -6], 'it crosses the x-axis at −2 and at 3, and it crosses the y-axis at −6')
ok('figure p5: the parabola of the keyed choice of practice 5', same(q_, CHOSEN['practice 5'][G[4]['correct']]))
# Rule 9, Example A: a line that crosses a parabola at two points
par_ = B.MEET['a'] * X_ ** 2 + B.MEET['b'] * X_ + B.MEET['c']; line_ = B.MEET['m'] * X_ + B.MEET['k']; e_, z_, pts_ = meet(line_, par_)
f, lab_, sg_ = read_plane('r_meet'); curve_ = [s_ for s_ in sg_ if s_.get('cls') is None]; straight_ = [s_ for s_ in sg_ if s_.get('cls') == 'ln2']; gx_, gy_ = f['grid']['x'], f['grid']['y']; xv_, yv_, up_ = vertex(par_)
ok('figure r_meet: the parabola of Example A, drawn from the top edge of the grid on one side to the top edge on the other', on_curve(curve_, par_) and curve_[0]['a'][1] == curve_[-1]['b'][1] == gy_[1] and up_
   and gx_[0] <= curve_[0]['a'][0] < xv_ < curve_[-1]['b'][0] <= gx_[1] and gy_[0] < yv_ < gy_[1], (curve_[0], curve_[-1], xv_, yv_))
ends_ = [P2(straight_[0][k]) for k in ('a', 'b')] if len(straight_) == 1 else []
ok('figure r_meet: one straight line in the second color, the line of Example A, from the left edge of the grid to its top edge', len(straight_) == 1 and len(sg_) == len(curve_) + 1 and all(line_.subs(X_, pt[0]) == pt[1] for pt in ends_)
   and ends_[0][0] == gx_[0] and ends_[1][1] == gy_[1] and gy_[0] <= ends_[0][1] and ends_[1][0] <= gx_[1], straight_)
ok('figure r_meet: the two marked points are the points where the line meets the parabola, each labeled with its coordinates', [d_ for _, d_ in lab_] == pts_ == [sp.Tuple(-1, 2), sp.Tuple(4, 7)] and all(says_ == d_ for says_, d_ in lab_), lab_)
ok('figure r_meet: the alt text names the two points and says how the graphs run', f['alt'] == 'a coordinate grid with a parabola that opens upward and a line that rises from left to right; the line crosses the parabola at (%s, %s) and at (%s, %s)'
   % tuple(B.num(v) for pt in pts_ for v in pt) and sp.diff(line_, X_) > 0 and alt_numbers('r_meet') == [v for pt in pts_ for v in pt], f['alt'])
ok('figure r_meet: the two equations are the ones that Example A prints', same(par_, lhs('rule 9 ex A', 1, 1)) and same(line_, lhs('rule 9 ex A', 0, 1)))


def read_line(name):
    """A number line: one pixel scale, a mark and a number at every whole number, an arrowhead at each end, and the line
    itself drawn from end to end apart from the inside of each open circle. Returns the figure, the marks (number, height
    above the line in pixels), the open circles, the filled circles and the thick segment."""
    f = FG[name]; lo, hi = f['line']['x']; u = f['line']['u']; X, Y, sc = geo_frame(f); e_ = 9.0 / u
    ok('figure %s: one unit is %d pixels, and the picture is as wide as the line needs' % (name, u), abs(sc - u) < 1e-3 and f['pad'] == 0 and f['w'] == (hi - lo) * u + 36 and f['h'] == 60 and not f.get('note'), (sc, f['w'], f['h']))
    opens_ = [(sp.nsimplify(c_['c'][0]), c_['r'] * u) for c_ in f['circles']]
    ok('figure %s: each open circle is on the line, at a whole number, with a radius of 4 pixels' % name, all(c_['c'][1] == 0 and float(c_['c'][0]).is_integer() and abs(c_['r'] * u - 4) < 0.02 for c_ in f['circles']), f['circles'])
    ends_ = []
    for pl in f['polys']:
        if pl.get('cls') == 'end':
            cx_ = sum(p[0] for p in pl['pts']) / len(pl['pts']); cy_ = sum(p[1] for p in pl['pts']) / len(pl['pts'])
            ok('figure %s: each filled circle is on the line, at a whole number, with a radius of 5 pixels' % name, abs(cy_) < 1e-3 and abs(cx_ - round(cx_)) < 1e-3 and len(pl['pts']) == 20
               and all(abs(math.hypot(p[0] - cx_, p[1] - cy_) * u - 5) < 0.02 for p in pl['pts']), (cx_, cy_))
            ends_.append(sp.Integer(int(round(cx_))))
    marks_ = sorted((int(s_['a'][0]), round(s_['b'][1] * u, 3)) for s_ in f['segs'] if s_.get('cls') == 'ax' and s_['a'][0] == s_['b'][0])
    ok('figure %s: a mark at every whole number from %d to %d that has no open circle on it, each reaching 4 pixels below the line' % (name, lo, hi), [m_[0] for m_ in marks_] == [i for i in range(lo, hi + 1) if i not in [o_[0] for o_ in opens_]]
       and all(abs(s_['a'][1] * u + 4) < 0.02 for s_ in f['segs'] if s_.get('cls') == 'ax' and s_['a'][0] == s_['b'][0]), marks_)
    nums_ = [t_ for t_ in f['texts']]
    ok('figure %s: the number of every whole number from %d to %d under the line, at the place it names' % (name, lo, hi), [(t_['at'], unminus(t_['t']), t_.get('cls'), t_.get('dy')) for t_ in nums_] == [([i, 0], str(i), 'note', 17) for i in range(lo, hi + 1)]
       and all('-' not in t_['t'] for t_ in nums_), [t_['t'] for t_ in nums_])
    tips_ = [pl['pts'] for pl in f['polys'] if pl.get('cls') == 'tip']
    ok('figure %s: an arrowhead at each end of the line' % name, len(tips_) == 2 and max(p[0] for p in tips_[0]) > hi + e_ and min(p[0] for p in tips_[1]) < lo - e_ and len(f['polys']) == 2 + len(ends_), tips_)
    flat_ = sorted((s_['a'][0], s_['b'][0]) for s_ in f['segs'] if s_.get('cls') == 'ax' and s_['a'][1] == s_['b'][1] == 0)
    want_ = [lo - e_] + [v for o_, _ in sorted(opens_) for v in (o_ - 4.0 / u, o_ + 4.0 / u)] + [hi + e_]
    ok('figure %s: the line runs from end to end, with a gap only inside each open circle' % name, len(flat_) == len(opens_) + 1 and all(abs(a - want_[2 * k]) < 1e-3 and abs(b - want_[2 * k + 1]) < 1e-3 for k, (a, b) in enumerate(flat_)), flat_)
    thick_ = [s_ for s_ in f['segs'] if s_.get('cls') == 'sol']
    ok('figure %s: one thick segment on the line, and nothing else is drawn' % name, len(thick_) == 1 and thick_[0]['a'][1] == thick_[0]['b'][1] == 0 and len(f['segs']) == len(marks_) + len(flat_) + 1 and f['dots'] == [] and f['pts'] == [], thick_)
    return f, marks_, [o_[0] for o_ in opens_], ends_, thick_[0]


# Rule 8, Example C: the numbers within 5 units of 2
f, marks_, opens_, ends_, th_ = read_line('r_abs'); u_ = f['line']['u']; c0_, d0_ = B.ABSV['c'], B.ABSV['d']; set_ = ineq_set(forms(PIECES['rule 8 ex C'])[0], 'x')
ok('figure r_abs: open circles at -3 and 7, the ends of the solutions of Example C, and no filled circle; the thick segment runs from one circle to the other', sorted(opens_) == [c0_ - d0_, c0_ + d0_] == sorted(set_.boundary) and ends_ == []
   and abs(th_['a'][0] - (c0_ - d0_ + 4.0 / u_)) < 1e-3 and abs(th_['b'][0] - (c0_ + d0_ - 4.0 / u_)) < 1e-3 and set_.left_open and set_.right_open, (opens_, th_))
ok('figure r_abs: a taller mark at 2 and at no other number', [m_[0] for m_ in marks_ if m_[1] > 6] == [c0_] and all(abs(m_[1] - (12 if m_[0] == c0_ else 4)) < 0.02 for m_ in marks_), marks_)
ok('figure r_abs: each half of the segment is labeled with its length, 5', len(f['sides']) == 2 and [(l_['a'], l_['b'], l_['t']) for l_ in f['sides']] == [([c0_ - d0_, 0], [c0_, 0], str(d0_)), ([c0_, 0], [c0_ + d0_, 0], str(d0_))]
   and all(l_['off'] > 0 for l_ in f['sides']), f['sides'])
ok('figure r_abs: the alt text gives the same numbers', alt_numbers('r_abs') == [f['line']['x'][0], f['line']['x'][1], c0_ - d0_, c0_ + d0_, c0_, d0_] and 'open circles at −3 and at 7 and a thick segment between them' in f['alt']
   and f['alt'].startswith('a number line from −4 to 8') and 'a taller mark at 2 divides the segment into two parts, and each part is labeled 5' in f['alt'], f['alt'])
# step 8: the solutions of an inequality, ends included
f, marks_, opens_, ends_, th_ = read_line('s8'); set_ = ineq_set(forms(PIECES['step 8 prob'])[0], 'x')
ok('figure s8: filled circles at -2 and 5, the ends of the solutions of step 8, and no open circle; the thick segment runs from one to the other', sorted(ends_) == [B.S8['lo'], B.S8['hi']] == sorted(set_.boundary) and opens_ == []
   and th_['a'] == [B.S8['lo'], 0] and th_['b'] == [B.S8['hi'], 0] and not set_.left_open and not set_.right_open and f['sides'] == [], (ends_, th_))
ok('figure s8: every mark has the same height', all(abs(m_[1] - 4) < 0.02 for m_ in marks_), marks_)
ok('figure s8: the alt text gives the same numbers', alt_numbers('s8') == [f['line']['x'][0], f['line']['x'][1], B.S8['lo'], B.S8['hi']] and f['alt'] == 'a number line from −4 to 7 with filled circles at −2 and at 5 and a thick segment between them', f['alt'])

OVERLAP_OK = {}
LINES_OK = {}
for name, f in FG.items():
    check_geo_figure(name, f, overlap_ok=OVERLAP_OK.get(name, ()))
    check_lines_clear_of_text(name, f, skip=LINES_OK.get(name, ()))
ok('8 figures', list(FG) == ['r_zeros', 'r_min', 'r_abs', 's5', 's8', 'f_d2', 'p5', 'r_meet'], list(FG))
ok('figures with a question: the figure named in the data is the figure used', [s.get('fig') for s in S] == [None, None, None, None, 's5', None, None, 's8', None, None] and [q.get('fig') for q in G] == [None, None, None, None, 'p5'] + [None] * 8
   and [q.get('fig') for q in C] == [None] * 6 and [(si, ii) for si, sec in enumerate(FL) for ii, it in enumerate(sec['items']) if it.get('fig')] == [(3, 1)])
ok('rules page figures, in order', re.findall(r'data-fig="(\w+)"', RU) == ['r_zeros', 'r_min', 'r_abs', 'r_meet'], re.findall(r'data-fig="(\w+)"', RU))

# ───────────────────────── 8. what each solution is given ─────────────────────────
# A solution starts with "Given:", and what it lists there comes from its question: each number is a number of the
# question, and each formula is a formula of the question or one of the listed restatements.
GIVEN_MORE = {'step 5': ['(0, 4)'], 'practice 4': ['a = 1', 'b = -6', 'c = 7'], 'practice 5': ['(0, -6)'], 'practice 8': ['w + 5'], 'challenge 3': ['h = 0']}
for lb_, ask_, sol_ in [('step %d' % k, s['prob'], s['sol']) for k, s in enumerate(S, 1)] + [('practice %d' % k, q['stem'], q['sol']) for k, q in enumerate(G, 1)] + [('challenge %d' % k, q['stem'], q['sol']) for k, q in enumerate(C, 1)]:
    ok('%s: the solution starts with what is given' % lb_, sol_.startswith('<strong>Given:</strong> ') and '<br>' in sol_, sol_[:40])
    gv_ = sol_[:sol_.index('<br>')]; fa_, na_ = forms(ask_), nums(ask_)
    ok('%s: each formula of the given line is a formula of the question, or a listed restatement of it' % lb_, all(f_ in fa_ or f_ in GIVEN_MORE.get(lb_, []) for f_ in forms(gv_))
       and all(f_ in forms(gv_) for f_ in GIVEN_MORE.get(lb_, [])), forms(gv_))
    ok('%s: each number of the given line is a number of the question' % lb_, all(nums(gv_).count(v) <= na_.count(v) for v in nums(gv_)), (nums(gv_), na_))
ok('the restated givens are what the questions say: the point where each parabola crosses the y-axis, the coefficients of practice 4, a length 5 more than the width, and a height of zero on the ground',
   sp.Tuple(0, 4) == sp.Tuple(0, quad_of(B.S5).subs(X_, 0)) and sp.Tuple(0, -6) == sp.Tuple(0, quad_of(B.P5).subs(X_, 0)) and coeffs(zero_form('practice 4 stem')) == [1, -6, 7]
   and 'is $5$ inches more than its width' in G[7]['stem'] and 'reach the ground' in C[2]['stem'])

# ───────────────────────── 9. equations, formulas left to reading ─────────────────────────
# Every equation with a letter must hold for the values that this script found on its own for that letter (FOUND, filled
# in above): one list of cases for each place, and an equation must hold in one of them.
KNOWN = FOUND
ok('every piece of text on the sheet has its numbers and formulas pinned', [k_ for k_ in PIECES if k_ not in PINNED] == [], [k_ for k_ in PIECES if k_ not in PINNED])
ok('the mistakes that the sheet shows as equations, and the equations with no solution', sorted(EXPECTED_LEFT) == sorted([('rule 8', '|x| = -3'), ('rule 8 ex E', '|x + 4| = -2'), ('mistake 3', 'x - 3 = 6'), ('mistake 10', 'x = 2'), ('step 10 trap', 'x = 1')]), EXPECTED_LEFT)
ok('the formulas with a plus-or-minus sign, which this script reads as two values each', sorted(EXPECTED_SKIPPED) == sorted([('rule 4', r'x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a}'), ('rule 4 ex A', r'x = \dfrac{4 \pm \sqrt{28}}{2}'),
   ('rule 4 ex A', r'x = 2 \pm \sqrt{7}'), ('rule 4 ex B', r'x = \dfrac{-3 \pm \sqrt{41}}{4}'), ('step 4 rule', r'x = \dfrac{-b \pm \sqrt{b^2 - 4ac}}{2a}'), ('step 4 sol', r'x = \dfrac{-6 \pm \sqrt{20}}{2}'), ('step 4 sol', r'x = -3 \pm \sqrt{5}'),
   ('skill C4', r'x = \dfrac{2 \pm \sqrt{48}}{2}'), ('practice 4', r'x = \dfrac{6 \pm \sqrt{8}}{2}'), ('practice 4', r'x = 3 \pm \sqrt{2}'), ('practice 13', r'x = \dfrac{-18 \pm \sqrt{264}}{6}')]), EXPECTED_SKIPPED)
left_ = settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES)
if '--lists' in sys.argv:
    print('LEFT'); [print('   ', x_) for x_ in left_]
    print('SKIPPED'); [print('   ', x_) for x_ in SKIPPED]
    print('NAMED'); [print('   ', x_[:3]) for x_ in NAMED]
    print('FOUND'); print('   ', sorted(FOUND))
    print('PROMPTS'); [print('   ', x_) for x_ in PROMPTS]
ok('no question ends with an equals sign', PROMPTS == [], PROMPTS)
ok('no value is only named', NAMED == [], NAMED)

EXPECT = dict(rules=10, starred=6, mistakes=10, keys=('CADBADBCDACBB', 'ADBCAB', 'CAB'), skill_typed=27, skill_mc=1)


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
ok('13 practice questions, 6 challenge questions, 3 exit questions, 7 Skill Practice sections of 4', (len(G), len(C), len(E)) == (13, 6, 3) and [len(sec['items']) for sec in FL] == [4] * 7)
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
        bare = re.sub(r'\\(?:begin|end)\{[a-z]+\}|&amp;', ' ', bare)           # an environment such as cases, and the mark between its columns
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
ok('%d questions on the sheet' % len(setups), len(setups) == len(S) * 2 + 28 + 13 + 6 + 3, len(setups))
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
