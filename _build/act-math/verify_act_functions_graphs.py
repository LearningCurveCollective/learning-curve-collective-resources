#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Functions and Graphs, and reads every graph back from its drawing.

Usage:
    python3 verify_act_functions_graphs.py        (add -v to list every equality that was recomputed)

It imports build_act_functions_graphs.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy;
  2. every formula against what this script works out on its own from the function that the question prints or draws:
     a value is found from the formula, from the piece of a piecewise function whose condition the input meets, or
     from the corner points of a graph; an equation f(x) = k is solved on every piece; a domain and a range are found
     as sets of numbers; a shift, a flip or a stretch is applied to a point and to a formula; an inverse is found by
     solving and is tested by composing it with the function; the ends of a polynomial are read from its values far
     out; and an asymptote is found as a limit;
  3. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  4. every typed answer, through a Python copy of the sheet's grader;
  5. the 13 graphs, read back from the coordinates that are drawn: the grid lines and the numbers along the axes,
     each straight piece between its corner points, each curve on its formula, each filled or open circle where the
     text puts it, and each dashed line where the asymptote or the mirror line is;
  6. the key words of every sentence (left, right, up, down, inside, outside, increasing, included and so on) against
     a table that was read and reviewed by hand, so that a changed word is noticed;
  7. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_functions_graphs as B

LETTER_NAMES = 'xyabcdhkntz'                                # letters that stand for numbers on this sheet
NAME_SIDES = []
NOTATION = [r'(?<![A-Za-z\\])[fg]\s*\(', r'[fg]\^\{-1\}', r'\\begin\{cases\}']     # f(x), f^{-1} and a piecewise definition: read by this script's own tools
PRE = []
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
# ───────────────────────── 2. functions: the tools ─────────────────────────
from sympy.core.function import AppliedUndef
from sympy.calculus.util import continuous_domain, function_range


def plain(text):
    return re.sub(r'</?span[^>]*>', '', text)


def says(label, text, *phrases):
    """The text prints each phrase. A long line that the sheet prints in two or three pieces for a phone is read as one."""
    raw = plain(text); one = joined(raw)
    for p in phrases:
        ok('%s: prints %s' % (label, p), p in raw or p in one, p)


# The formula reader of the core gives every letter a positive value, which suits lengths. Here a letter can be any real
# number, and f and g are functions, so the tools below read formulas with letters that have no sign and with f(...) as
# a function applied to what is inside its parentheses.
U = {c: sp.Symbol('u_' + c, real=True) for c in LETTER_NAMES}
TO_LETTERS = {U[c]: LETTERS[c] for c in LETTER_NAMES}
X_, Y_, A_, H_, K_, T_ = (U[c] for c in 'xyahkt')
OO = sp.oo
R = sp.Rational
FF, GG, FINV, GINV = sp.Function('f'), sp.Function('g'), sp.Function('finv'), sp.Function('ginv')
GENERIC = dict(f=FF, g=GG, finv=FINV, ginv=GINV)
NAMES = {'f': 'f', 'g': 'g', 'f^{-1}': 'finv', 'g^{-1}': 'ginv'}             # how a function is named on the page, and in a formula that this script reads


def obj(tex, where=None):
    """One side of a formula as an expression. Letters have no sign; f and g are functions, either the ones given in
    `where` or functions about which nothing is known; `where` can also give values to letters."""
    t = re.sub(r'([fg])\^\{-1\}', r'\1inv', tex)
    env = dict(U); env.update(GENERIC); env.update(where or {})
    saved = NOTATION[:]
    del NOTATION[:]
    try:
        return read_obj(t, env)
    finally:
        NOTATION[:] = saved


def eqv(a, b):
    """Equal: as numbers, as expressions in letters, as points, or as expressions in a function about which nothing is known."""
    a, b = sp.sympify(a), sp.sympify(b)
    if isinstance(a, sp.Tuple) or isinstance(b, sp.Tuple):
        return isinstance(a, sp.Tuple) and isinstance(b, sp.Tuple) and len(a) == len(b) and all(eqv(p_, q_) for p_, q_ in zip(a, b))
    if a.has(sp.nan) or b.has(sp.nan):
        return False
    if a.atoms(AppliedUndef) or b.atoms(AppliedUndef):
        return sp.simplify(a - b) == 0
    d_ = a - b
    fs_ = sorted(d_.free_symbols, key=str)
    if not fs_:
        return same(a, b)
    rnd_ = random.Random(11); good_ = 0                       # letters are tried at negative and at positive values: |x + 1| + 3 and |x + 3| + 1 agree for every positive x
    for _ in range(80):
        pick_ = {s_: R(rnd_.randint(-97, 97), rnd_.randint(7, 13)) for s_ in fs_}
        v_ = sp.N(d_.subs(pick_), 50)
        if v_.has(sp.nan, sp.zoo, sp.oo, -sp.oo):
            continue
        if not abs(v_) < sp.Float('1e-30'):
            return False
        good_ += 1
        if good_ == 12:
            return True
    return False


def is_plain(f):
    return re.fullmatch(r'-?\d+(?:\.\d+)?', f.replace('{,}', '').replace(r'\$', '')) is not None


def forms(text):
    """The formulas of a piece of text that say something: every formula that is not a plain number, a single letter or the bare name of a function, in order."""
    return [f_ for f_ in formulas(joined(plain(text))) if not is_plain(f_) and not re.fullmatch(r'[a-z]', f_.strip()) and f_.strip() not in NAMES]


def sides_of(f):
    return [s_.strip() for s_ in split_top(f)]


def rsolve(expr, letter='x'):
    """The real values of a letter that make an expression zero. A value that makes a denominator zero is not a solution."""
    return sorted(sp.nsimplify(v) for v in sp.solve(sp.together(expr), U[letter]))


def set_same(got, want):
    got, want = list(got), list(want)
    return len(got) == len(want) and all(sum(1 for g_ in got if eqv(g_, w_)) == 1 for w_ in want)


def core_skips(f):
    """Does the first part of this script leave this formula unread (function notation, a piecewise definition)?"""
    ss = split_top(f)
    if len(ss) < 2 or any(not s_.strip() for s_ in ss):
        return True
    try:
        [to_obj(s_) for s_ in ss if not is_name(s_)]
    except Skip:
        return True
    return False


FOUND = {}                                                    # the values this script finds for the letters of each piece, as one list of cases per piece
NAMED_VALUES = {}
EXPECTED_LEFT = []                                            # equations that the sheet shows as mistakes
EXPECTED_SKIPPED = []                                         # formulas in function notation, which this script reads with its own tools: filled in by piece()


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
def tx(v):
    """A number the way the sheet prints it in a formula."""
    v = sp.nsimplify(v)
    return str(v) if v.is_Integer else ('%g' % float(v))


def par(v):
    """A number as it is printed after an operation sign: a negative number goes in parentheses."""
    return '(%s)' % tx(v) if v < 0 else tx(v)


def fn(e, letter='x'):
    """An expression in x as a function: what it gives with a number, or another expression, in place of x."""
    return lambda v: sp.sympify(e).subs(U[letter], v)


class Is(object):
    """An expression, a point, or a chain of equal expressions: every side is the value that this script worked out.
    `where` names the functions that f and g stand for in this formula."""
    def __init__(self, value, sides=None, where=None):
        self.value, self.sides, self.where = value, sides, where

    def check(self, label, f):
        objs = [obj(s_, self.where) for s_ in sides_of(f)]
        ok('%s: %s is %s' % (label, f, self.value), all(eqv(o, self.value) for o in objs), [str(o) for o in objs])
        if self.sides is not None:
            ok('%s: %s has %d sides' % (label, f, self.sides), len(objs) == self.sides, len(objs))


def pt(a, b):
    """A point, written as a pair of coordinates."""
    return Is(sp.Tuple(a, b), sides=1)


class Lit(object):
    """Notation in a general statement, with nothing in it to compute: the formula is written exactly this way."""
    def __init__(self, text):
        self.text = text

    def check(self, label, f):
        ok('%s: the formula %s is written %s' % (label, f, self.text), f == self.text, f)


class Val(object):
    """The value of a function at a number: the first side names it, as in f(-2), and every side is the value that this
    script found with its own copy of the function."""
    def __init__(self, name, fun, arg, sides=1):
        self.name, self.fun, self.arg, self.sides = name, fun, arg, sides

    def check(self, label, f):
        ss = sides_of(f); v = self.fun(self.arg)
        ok('%s: %s starts with %s(%s)' % (label, f, self.name, tx(self.arg)), ss[0] == '%s(%s)' % (self.name, tx(self.arg)), ss[0])
        objs = [obj(s_, {NAMES[self.name]: self.fun}) for s_ in ss]
        ok('%s: every side of %s is %s' % (label, f, v), not sp.sympify(v).has(sp.nan) and all(eqv(o, v) for o in objs), [str(o) for o in objs])
        ok('%s: %s has %d side(s)' % (label, f, self.sides), len(ss) == self.sides, len(ss))


class Def(object):
    """A function given by a formula, as in f(x) = 2x - 3: the first side names the function and every other side is this expression."""
    def __init__(self, name, expr, sides=2, letter='x'):
        self.name, self.expr, self.sides, self.letter = name, expr, sides, letter

    def check(self, label, f):
        ss = sides_of(f)
        ok('%s: %s starts with %s(%s)' % (label, f, self.name, self.letter), ss[0] == '%s(%s)' % (self.name, self.letter), ss[0])
        ok('%s: %s gives %s' % (label, f, self.expr), len(ss) == self.sides and all(eqv(obj(s_), self.expr) for s_ in ss[1:]), ss)


class FnEq(object):
    """An equation that asks where a function has a given value, as in f(x) = 2."""
    def __init__(self, name, k):
        self.name, self.k = name, k

    def check(self, label, f):
        ss = sides_of(f)
        ok('%s: %s asks where %s has the value %s' % (label, f, self.name, self.k), len(ss) == 2 and ss[0] == '%s(x)' % self.name and eqv(obj(ss[1]), self.k), ss)


class Eq(object):
    """An equation in one letter: its real solutions are exactly these. `where` gives the values of the other letters."""
    def __init__(self, letter, sols, where=None, left=False):
        self.letter, self.sols, self.where, self.left = letter, [sp.sympify(v) for v in sols], dict(where or {}), left

    def check(self, label, f):
        ss = sides_of(f); sym = U[self.letter]; n_eq = 0
        ok('%s: %s is an equation' % (label, f), len(ss) >= 2 and all(ss), ss)
        objs = [obj(s_, self.where) for s_ in ss]
        ok('%s: %s is not written with f or g' % (label, f), not any(o.atoms(AppliedUndef) for o in objs), objs)
        for a_, b_ in zip(objs, objs[1:]):
            d_ = sp.simplify(sp.together(a_ - b_))
            if sym not in d_.free_symbols:
                ok('%s: the sides of %s without %s agree' % (label, f, self.letter), eqv(a_, b_) and not (a_ - b_).free_symbols - {sym}, (a_, b_))
                continue
            n_eq += 1
            got = rsolve(a_ - b_, self.letter)
            ok('%s: the solutions of %s for %s are %s' % (label, f, self.letter, self.sols), set_same(got, self.sols), got)
        ok('%s: %s has the letter %s in it' % (label, f, self.letter), n_eq >= 1, objs)
        if self.left:
            EXPECTED_LEFT.append((core(label), f))
        else:
            for v in self.sols:
                found(core(label), **dict(self.where, **{self.letter: v}))


REL = {r'\leq': sp.Le, r'\geq': sp.Ge, r'\lt': sp.Lt, r'\gt': sp.Gt}


def rel_parts(f):
    parts_ = re.split(r'(\\leq|\\geq|\\lt|\\gt)', f)
    if len(parts_) < 3:
        raise Skip('not an inequality: ' + f)
    return parts_[0::2], parts_[1::2]


def ineq_set(f, letter='x', where=None):
    """The set of real numbers that an inequality describes: x < 3, or -3 < x <= 7 (both parts must hold)."""
    sides_, ops_ = rel_parts(f)
    objs = [obj(p_, where) for p_ in sides_]
    out = sp.S.Reals
    for k_, op_ in enumerate(ops_):
        rel = REL[op_](objs[k_], objs[k_ + 1])
        out = out.intersect(sp.S.Reals if rel == sp.true else sp.S.EmptySet if rel == sp.false else sp.solveset(rel, U[letter], sp.S.Reals))
    return out


def below(v, closed=False):
    return sp.Interval(-OO, v, True, not closed)


def above(v, closed=False):
    return sp.Interval(v, OO, not closed, True)


class Ineq(object):
    """An inequality in one letter: the numbers that satisfy it are exactly this set."""
    def __init__(self, letter, sols, where=None):
        self.letter, self.sols, self.where = letter, sols, where

    def check(self, label, f):
        got = ineq_set(f, self.letter, self.where)
        ok('%s: the numbers that satisfy %s are %s' % (label, f, self.sols), got == self.sols, got)
        ok('%s: %s is written with the letter %s' % (label, f, self.letter), any(U[self.letter] in obj(s_, self.where).free_symbols for s_ in rel_parts(f)[0]), f)


class Fact(object):
    """A comparison of two numbers, which is true: -2 < 1. With row=, it is also that line's condition with the input in place of x,
    so its sign is the sign of the condition (-2 <= 1 is true too, but it is not the condition x < 1)."""
    def __init__(self, a, b, row=None):
        self.a, self.b, self.row = a, b, row

    def check(self, label, f):
        sides_, ops_ = rel_parts(f)
        objs = [obj(p_) for p_ in sides_]
        ok('%s: %s compares %s with %s, and it is true' % (label, f, self.a, self.b), len(objs) == 2 and eqv(objs[0], self.a) and eqv(objs[1], self.b) and REL[ops_[0]](objs[0], objs[1]) == sp.true, objs)
        if self.row is not None:
            made = {r'\lt': below(self.b), r'\leq': below(self.b, True), r'\gt': above(self.b), r'\geq': above(self.b, True)}.get(ops_[0])
            ok('%s: %s is the condition of that line with the input in place of x' % (label, f), len(ops_) == 1 and made == self.row, made)


class Holds(object):
    """A formula that is true once these letters have these values, whatever the other letters are:
    y = |x - 4| - 2 with y set to the expression that this script built."""
    def __init__(self, **env):
        self.env = env

    def check(self, label, f):
        ss = sides_of(f)
        objs = [obj(s_, self.env) for s_ in ss]; bare = [obj(s_) for s_ in ss]
        ok('%s: %s holds with %s' % (label, f, self.env), len(objs) >= 2 and all(eqv(a_, b_) for a_, b_ in zip(objs, objs[1:])), [str(o) for o in objs])
        ok('%s: %s uses the letters %s' % (label, f, sorted(self.env)), all(any(U[c_] in o.free_symbols for o in bare) for c_ in self.env), bare)
        if not core_skips(f):
            found(core(label), **self.env)


CASES = re.compile(r'^([fg])\(x\) = \\begin\{cases\} (.*) \\end\{cases\}$')


def cases_of(f):
    """A piecewise definition as the name of the function and its lines: (formula, the set of inputs that use it, the formula as printed, the condition as printed)."""
    m_ = CASES.match(f)
    if not m_:
        raise Skip('not a piecewise definition: ' + f)
    rows = []
    for row in m_.group(2).split(r' \\ '):
        expr, cond = row.split(r' &amp; \text{if } ')
        rows.append((obj(expr), ineq_set(cond), expr, cond))
    return m_.group(1), rows


class PW(object):
    """A piecewise function: for an input, the one line whose condition the input satisfies gives the output."""
    def __init__(self, rows):
        self.rows = rows

    def line(self, v):
        hit = [k for k, r_ in enumerate(self.rows) if r_[1].contains(sp.nsimplify(v, rational=True)) == sp.true]
        return hit[0] if len(hit) == 1 else None

    def __call__(self, v):
        k = self.line(v)
        return sp.nan if k is None else self.rows[k][0].subs(X_, sp.nsimplify(v, rational=True))

    def solve(self, k):
        """Every input whose output is k: each line is solved, and a solution counts only if it satisfies that line's condition."""
        return sorted(v for r_ in self.rows for v in rsolve(r_[0] - k) if r_[1].contains(v) == sp.true)


class Cases(object):
    """A piecewise definition: the lines are these formulas with these sets of inputs, and every number belongs to exactly one line."""
    def __init__(self, name, rows):
        self.name, self.rows = name, rows

    def check(self, label, f):
        name, got = cases_of(f)
        ok('%s: the piecewise function %s has the lines %s' % (label, self.name, self.rows), name == self.name and len(got) == len(self.rows)
           and all(eqv(g_[0], r_[0]) and g_[1] == r_[1] for g_, r_ in zip(got, self.rows)), [(g_[2], g_[3]) for g_ in got])
        ok('%s: every number satisfies exactly one of the conditions' % label, sp.Union(*[g_[1] for g_ in got]) == sp.S.Reals
           and all(got[i][1].intersect(got[j][1]) == sp.S.EmptySet for i in range(len(got)) for j in range(i + 1, len(got))), [g_[3] for g_ in got])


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
        if '=' in f_ and core_skips(f_):                       # the first part of this script left this formula to the check just made
            EXPECTED_SKIPPED.append((core(label), f_))
    PINNED[label] = len(meanings)
    return [sp.nsimplify(v, rational=True) for v in numbers]


def first(label, k=0, where=None):
    """The k-th formula of a piece, as an expression."""
    return obj(forms(PIECES[label])[k], where)


def lhs(label, k=0, side=0, where=None):
    """One side of the k-th formula of a piece."""
    return obj(sides_of(forms(PIECES[label])[k])[side], where)


def rhs(label, k=0):
    """The last side of the k-th formula of a piece: the expression that a formula such as y = ... or f(x) = ... gives."""
    return lhs(label, k, -1)


def side_text(label, k=0, side=0):
    return sides_of(forms(PIECES[label])[k])[side]


def pw_of(label, k=0):
    """The piecewise function that a piece of text defines, as this script reads it."""
    return PW(cases_of(forms(PIECES[label])[k])[1])


def about(label, value, shown, places):
    """A decimal that the text gives for an exact value: it is that value, rounded, and it is printed."""
    approx(label, value, shown, places, plain(PIECES[label]).replace('{,}', ''))


def given(q):
    """The first sentence of a solution, which lists what is given."""
    return q['sol'][:q['sol'].index('<br>')]


def item(sec, k):
    return FL['ABCDE'.index(sec)]['items'][k - 1]


# ───────────────────────── graphs and formulas: what this script works out on its own ─────────────────────────
def parts(s):
    """The separate stretches of a set of numbers, from left to right."""
    return sorted(s.args, key=lambda a_: a_.inf) if isinstance(s, sp.Union) else [s]


class PL(object):
    """The function whose graph is made of straight pieces through these corner points, with both ends included."""
    def __init__(self, pts):
        self.pts = [(sp.Integer(a_), sp.Integer(b_)) for a_, b_ in pts]
        assert all(p_[0] < q_[0] and p_[1] != q_[1] for p_, q_ in zip(self.pts, self.pts[1:])), pts

    def pieces(self):
        return [(p_[0], q_[0], p_[1] + (q_[1] - p_[1]) * (X_ - p_[0]) / (q_[0] - p_[0])) for p_, q_ in zip(self.pts, self.pts[1:])]

    def __call__(self, v):
        v = sp.nsimplify(v, rational=True)
        for x0, x1, e_ in self.pieces():
            if x0 <= v <= x1:
                return e_.subs(X_, v)
        return sp.nan

    def solve(self, k):
        return sorted({v for x0, x1, e_ in self.pieces() for v in sp.solve(e_ - k, X_) if x0 <= v <= x1})

    def zeros(self):
        return self.solve(0)

    def domain(self):
        return sp.Interval(self.pts[0][0], self.pts[-1][0])

    def range(self):
        return sp.Interval(min(p_[1] for p_ in self.pts), max(p_[1] for p_ in self.pts))

    def where(self, sign):
        """The inputs whose outputs are positive (sign 1) or negative (sign -1)."""
        out = sp.S.EmptySet
        for x0, x1, e_ in self.pieces():
            out = out.union(sp.solveset(sign * e_ > 0, X_, sp.Interval(x0, x1)))
        return out

    def rising(self):
        return [sp.Interval.open(p_[0], q_[0]) for p_, q_ in zip(self.pts, self.pts[1:]) if q_[1] > p_[1]]

    def falling(self):
        return [sp.Interval.open(p_[0], q_[0]) for p_, q_ in zip(self.pts, self.pts[1:]) if q_[1] < p_[1]]

    def top(self):
        (p_,) = [p_ for p_ in self.pts if p_[1] == max(q_[1] for q_ in self.pts)]
        return p_

    def bottom(self):
        (p_,) = [p_ for p_ in self.pts if p_[1] == min(q_[1] for q_ in self.pts)]
        return p_


def domain_of(e):
    """The real numbers at which an expression in x has a real value."""
    return continuous_domain(e, X_, sp.S.Reals)


def range_of(e, dom=sp.S.Reals):
    return function_range(e, X_, dom)


def left_out(e):
    """The real numbers that are not in the domain of an expression, when there are only a few of them."""
    return sorted(sp.Complement(sp.S.Reals, domain_of(e)))


def vertex(p, letter='x'):
    """Where a quadratic turns, found as the point where its slope is zero, and its value there. Also whether it opens upward."""
    sym = U[letter]
    v_ = sp.solve(sp.diff(p, sym), sym)
    assert len(v_) == 1 and sp.degree(sp.expand(p), sym) == 2, p
    return v_[0], sp.expand(p).subs(sym, v_[0]), bool(sp.diff(p, sym, 2) > 0)


def zeros(p, letter='x'):
    return rsolve(p, letter)


def shift(e, h, k):
    """The expression whose graph is the graph of e moved right h and up k."""
    return e.subs(X_, X_ - h) + k


def image(p, new):
    """Where the point p of the graph y = f(x) goes on the graph y = new, where `new` is written with f: the input that
    puts the old input inside f, and the output that `new` makes from the old output."""
    (app_,) = new.atoms(AppliedUndef)
    (xn_,) = sp.solve(app_.args[0] - p[0], X_)
    return sp.Tuple(xn_, new.subs(app_, p[1]))


def lead(p):
    """The leading term of a polynomial in x."""
    return sp.LT(sp.expand(p), X_)


def degree(p):
    return sp.degree(sp.expand(p), X_)


def ends(p):
    """Which way each end of the graph of a polynomial points, from its values far out: (left, right)."""
    word = {sp.oo: 'rises', -sp.oo: 'falls'}
    return word[sp.limit(p, X_, -sp.oo)], word[sp.limit(p, X_, sp.oo)]


def turns(p):
    """How many turning points the graph of a polynomial has: the places where its slope changes sign."""
    d_ = sp.diff(sp.expand(p), X_)
    return sum(1 for v, m_ in sp.roots(d_, X_).items() if v.is_real and m_ % 2 == 1)


def asym(r):
    """A fraction of two polynomials: its vertical asymptotes (where its values grow without bound), its horizontal
    asymptote (the value it approaches far out on both sides; None when there is none) and its holes (where the
    denominator is zero and the values stay bounded)."""
    den_ = sp.fraction(sp.together(r))[1]
    bad_ = sorted(sp.solveset(den_, X_, sp.S.Reals))
    va_ = [v for v in bad_ if sp.limit(r, X_, v, '+') in (sp.oo, -sp.oo)]
    lim_ = (sp.limit(r, X_, sp.oo), sp.limit(r, X_, -sp.oo))
    return va_, (lim_[0] if lim_[0] == lim_[1] and lim_[0].is_finite else None), [v for v in bad_ if v not in va_]


def inverse_of(e):
    """The inverse of the function y = e, found by solving for x: an expression in x."""
    s_ = sp.solve(sp.Eq(Y_, e), X_)
    assert len(s_) == 1, s_
    return sp.simplify(s_[0].subs(Y_, X_))


def inv_at(e):
    """The inverse of the function y = e at a number: the one real input whose output is that number."""
    def at(v):
        s_ = rsolve(e - v)
        return s_[0] if len(s_) == 1 else sp.nan
    return at


def table_fn(pairs):
    d_ = {sp.Integer(a_): sp.Integer(b_) for a_, b_ in pairs}
    return lambda v: d_.get(sp.nsimplify(v), sp.nan)


# the tools, tried on functions whose answers are known
t3_ = X_ ** 3 - 2 * X_
ok('tool check: moving a graph right 3 and up 1 moves each of its points right 3 and up 1', all(shift(t3_, 3, 1).subs(X_, a_ + 3) == t3_.subs(X_, a_) + 1 for a_ in (-2, 0, 5)))
for new_ in (FF(X_ - 3) + 1, -FF(X_), FF(-X_), 3 * FF(X_), -2 * FF(X_ + 4) - 5):
    for a_ in (-2, 1, 4):
        im_ = image((a_, t3_.subs(X_, a_)), new_)
        ok('tool check: the image of a point under %s is on the new graph' % new_, new_.replace(FF, lambda z_: t3_.subs(X_, z_)).subs(X_, im_[0]) == im_[1], im_)
ok('tool check: asymptotes, a hole and end behavior of known functions', asym((2 * X_ + 1) / (X_ - 4)) == ([4], 2, []) and asym((X_ ** 2 - 4) / (X_ - 2)) == ([], None, [2])
   and asym(5 / (X_ ** 2 - 9)) == ([-3, 3], 0, []) and ends(X_ ** 3) == ('falls', 'rises') and ends(-X_ ** 4) == ('falls', 'falls') and turns(X_ ** 3 - 3 * X_) == 2 and turns(X_ ** 3) == 0)
ok('tool check: two formulas that agree only for positive x are not equal', not eqv(sp.Abs(X_ + 1) + 3, sp.Abs(X_ + 3) + 1) and eqv(sp.Abs(X_ - 2), sp.Abs(2 - X_)) and not eqv(sp.sqrt(X_ ** 2), X_) and eqv((X_ ** 2 - 4) / (X_ - 2), X_ + 2))
ok('tool check: an inverse undoes its function', eqv(inverse_of(2 * X_ - 3), (X_ + 3) / 2) and eqv((2 * X_ - 3).subs(X_, inverse_of(2 * X_ - 3)), X_) and inv_at(X_ ** 3 + 1)(28) == 3)
tp_ = PL([(-4, -2), (-1, 4), (3, -4), (6, 2)])
ok('tool check: a graph of straight pieces is read at its corners and between them', tp_(-1) == 4 and tp_(0) == 2 and tp_(7) is sp.nan and tp_.solve(2) == [-2, 0, 6] and tp_.zeros() == [-3, 1, 5]
   and tp_.top() == (-1, 4) and tp_.bottom() == (3, -4) and tp_.where(1) == sp.Union(sp.Interval.open(-3, 1), sp.Interval.Lopen(5, 6)))

# ───────────────────────── 3. the rules page ─────────────────────────
# Every function below is this script's own copy of the function that the page prints. The page is read against it:
# the formula must be that function, and every value, point, set and word about it must be what this script finds.
PX_, PY_ = sp.symbols('px py', real=True)
N_ = U['n']; C_ = U['c']; B_ = U['b']; D_ = U['d']


def moved(new):
    """Where a point (x, y) of the graph y = f(x) goes on the graph y = new, with the letters x and y for its coordinates."""
    return image((PX_, PY_), new).subs({PX_: X_, PY_: Y_}, simultaneous=True)


def inside(label, k=0):
    """The number inside the parentheses of the k-th formula of a piece, as in f(3)."""
    (a_,) = first(label, k).atoms(AppliedUndef)
    return a_.args[0]


def one(xs):
    (x_,) = xs
    return x_


def corner(e):
    """The lowest point of a V shape or of a parabola that opens upward: the place where the inside is zero, and the value there."""
    (app_,) = [a_ for a_ in sp.preorder_traversal(e) if isinstance(a_, (sp.Abs, sp.Pow)) and X_ in a_.free_symbols]
    x0_ = one(sp.solve(app_.args[0], X_))
    return sp.Tuple(x0_, e.subs(X_, x0_))


def turn(p):
    """The turning point of a quadratic that may have letters in it: where its slope is zero, and its value there."""
    x0_ = one(sp.solve(sp.diff(p, X_), X_))
    return sp.Tuple(x0_, sp.simplify(p.subs(X_, x0_)))


RULE_NAMES = re.findall(r'Rule \d+</span><span class="rname">(.*?)</span>', RU)
ok('the eight rules, in order', RULE_NAMES == ['Reading the graph of a function', 'Domain and range', 'Shifting a graph', 'Reflecting and stretching a graph', 'Piecewise functions', 'Inverse functions',
   'End behavior of polynomials', 'Asymptotes of rational functions'], RULE_NAMES)
n_ = piece('rules intro', [17, 20])
says('rules intro', PIECES['rules intro'], 'ACT lists its Functions reporting category at $17$ to $20$ percent of the scored math questions', 'This sheet covers five skills',
     'reading the graph of a function, domain and range, shifting a graph, reflecting and stretching a graph, and piecewise functions',
     'Three less common skills complete the list: inverse functions, the end behavior of a polynomial, and the asymptotes of a rational function')
ok('rules intro: five starred rules and three others, as the intro says', len(re.findall(r'<div class="ref-rule ess">', RU)) == 5 and N_RULES - 5 == 3)

# Rule 1: reading the graph of a function
n_ = piece('rule 1', [3, 2], Lit('y = f(x)'), Lit('f(x)'), Lit('f(3)'), FnEq('f', 2), Lit('f(0)'), FnEq('f', 0), Lit('f(x)'))
ok('rule 1: the box goes to 3 for f(3), and to the height 2 for f(x) = 2', n_ == [inside('rule 1', 2), rhs('rule 1', 3)] and inside('rule 1', 4) == 0, n_)
g_ = PL(B.READ['pts'])
ok('rule 1: the graph of the examples runs through (-4, -2), (-1, 4), (3, -4) and (6, 2)', g_.pts == [(-4, -2), (-1, 4), (3, -4), (6, 2)], g_.pts)
piece('rule 1 ex A', [], Eq('x', [-1]), pt(-1, g_(-1)), Val('f', g_, -1, 2), Val('f', g_, 0, 2), Val('f', g_, 3, 2))
n_ = piece('rule 1 ex B', [2], FnEq('f', 2), *[Eq('x', [v]) for v in g_.solve(2)])
ok('rule 1 ex B: the graph is at the height 2 at three inputs, -2, 0 and 6', g_.solve(n_[0]) == [-2, 0, 6] and 'has three solutions' in PIECES['rule 1 ex B'] and 'at those three values' in PIECES['rule 1 ex B'], g_.solve(2))
n_ = piece('rule 1 ex C', [-3, 1, 5], Val('f', g_, 0, 2))
ok('rule 1 ex C: the zeros of the graph are -3, 1 and 5', n_ == g_.zeros(), g_.zeros())
n_ = piece('rule 1 ex D', [-3, 1, 5], Lit('f(x)'), Ineq('x', sp.Interval.open(-3, 1)), Ineq('x', sp.Interval.Lopen(5, 6)))
ok('rule 1 ex D: the outputs are positive between the zeros -3 and 1 and from the zero 5 to the right end, 6, which is a point of the graph', g_.where(1) == sp.Union(sp.Interval.open(-3, 1), sp.Interval.Lopen(5, 6))
   and n_ == g_.zeros() and g_.domain().sup == 6, g_.where(1))
piece('rule 1 ex E', [], *[Ineq('x', s_) for s_ in g_.rising() + g_.falling()])
ok('rule 1 ex E: the graph rises on two stretches and falls on one', len(g_.rising()) == 2 and len(g_.falling()) == 1 and g_.rising()[0].sup == g_.falling()[0].inf and g_.falling()[0].sup == g_.rising()[1].inf)
says('rule 1 ex E', PIECES['rule 1 ex E'], r'increasing for $-4 \lt x \lt -1$ and for $3 \lt x \lt 6$, and it is decreasing for $-1 \lt x \lt 3$')
n_ = piece('rule 1 ex F', [4, -4], pt(*g_.top()), pt(*g_.bottom()))
ok('rule 1 ex F: the maximum is the height of the highest point and the minimum is the height of the lowest point', n_ == [g_.top()[1], g_.bottom()[1]] == [g_.range().sup, g_.range().inf], n_)
says('rule 1 ex F', PIECES['rule 1 ex F'], 'The highest point of the graph is $(-1, 4)$ and the lowest point is $(3, -4)$', 'The maximum value of $f$ is $4$, and the minimum value is $-4$')
piece('rule 1 note', [], Lit('f(3)'), FnEq('f', 3))
ok('rule 1 note: the same number, 3, as an input and as an output', inside('rule 1 note', 0) == rhs('rule 1 note', 1) == 3)

# Rule 2: domain and range
n_ = piece('rule 2', [0])
q_ = B.DOM['a'] * (X_ - B.DOM['h']) ** 2 + B.DOM['k']; lo_, hi_ = sp.Integer(B.DOM['lo']), sp.Integer(B.DOM['hi']); dom_ = sp.Interval.Ropen(lo_, hi_)
ok('rule 2: the graph of the examples is y = (x - 1)^2 - 3 from -1, which is included, to 4, which is not', sp.expand(q_ - ((X_ - 1) ** 2 - 3)) == 0 and (lo_, hi_) == (-1, 4), (q_, lo_, hi_))
piece('rule 2 ex A', [], Eq('x', [lo_]), Eq('x', [hi_]), pt(lo_, q_.subs(X_, lo_)), pt(hi_, q_.subs(X_, hi_)), Ineq('x', dom_))
says('rule 2 ex A', PIECES['rule 2 ex A'], 'The filled circle at $(-1, 1)$ is a point of the graph and the open circle at $(4, 6)$ is not')
n_ = piece('rule 2 ex B', [6], pt(*vertex(q_)[:2]), Ineq('y', range_of(q_, dom_)))
ok('rule 2 ex B: the lowest point is the vertex, inside the domain; the outputs run from -3 up to 6, which is not reached', range_of(q_, dom_) == sp.Interval.Ropen(-3, 6) and dom_.contains(vertex(q_)[0]) == sp.true
   and n_ == [q_.subs(X_, hi_)] and vertex(q_)[2] and q_.subs(X_, lo_) < q_.subs(X_, hi_), range_of(q_, dom_))
e_ = 5 / (X_ - 3)
n_ = piece('rule 2 ex C', [0, 3], Def('f', e_), Eq('x', left_out(e_)))
ok('rule 2 ex C: 3 is the one number that is not in the domain', left_out(e_) == [3] and n_ == [0, 3])
e_ = sp.sqrt(X_ + 4)
n_ = piece('rule 2 ex D', [0], Def('g', e_), Ineq('x', domain_of(e_)), Ineq('x', domain_of(e_)), Ineq('y', range_of(e_, domain_of(e_))))
ok('rule 2 ex D: the domain starts at -4 and the range starts at 0, both included', domain_of(e_) == above(-4, True) and range_of(e_, domain_of(e_)) == above(0, True) and side_text('rule 2 ex D', 1) == r'x + 4 \geq 0', domain_of(e_))
e_ = X_ ** 2 - 6 * X_ + 11; xv_, yv_, up_ = vertex(e_)
piece('rule 2 ex E', [], Def('f', e_), Eq('x', [xv_]), Val('f', fn(e_), xv_, 3), Ineq('y', range_of(e_)))
ok('rule 2 ex E: the vertex is (3, 2), the parabola opens upward, and the range starts at 2', (xv_, yv_, up_) == (3, 2, True) and range_of(e_) == above(2, True) and domain_of(e_) == sp.S.Reals
   and side_text('rule 2 ex E', 2, 1) == r'3^2 - 6 \cdot 3 + 11' and 'the parabola opens upward' in PIECES['rule 2 ex E'] and 'the domain is every real number' in PIECES['rule 2 ex E'], (xv_, yv_))
e_ = 1 / (X_ ** 2 - 25)
n_ = piece('rule 2 ex F', [0, 5, -5], Def('g', e_), Eq('x', [5]), Eq('x', [-5]))
ok('rule 2 ex F: 5 and -5 are the two numbers that are not in the domain', left_out(e_) == sorted(n_[1:]) == [-5, 5] and n_[0] == 0)
piece('rule 2 note', [])

# Rule 3: shifting a graph
n_ = piece('rule 3', [0], Holds(y=FF(X_) + K_), Lit('y = f(x)'), Holds(y=FF(X_) - K_), Holds(y=FF(X_ - H_)), Holds(y=FF(X_ + H_)), Lit('(x, y)'), Is(moved(FF(X_ - H_) + K_), 1),
           Holds(y=shift(X_ ** 2, H_, K_)), Holds(y=X_ ** 2), Is(turn(shift(X_ ** 2, H_, K_)), 1), Holds(y=shift(sp.Abs(X_), H_, K_)), Is(corner(shift(sp.Abs(X_), H_, K_)), 1))
ok('rule 3: adding k outside moves each point up k, subtracting moves it down; x - h inside moves each point right h, x + h moves it left', moved(FF(X_) + K_) == sp.Tuple(X_, Y_ + K_) and moved(FF(X_) - K_) == sp.Tuple(X_, Y_ - K_)
   and moved(FF(X_ - H_)) == sp.Tuple(X_ + H_, Y_) and moved(FF(X_ + H_)) == sp.Tuple(X_ - H_, Y_) and moved(FF(X_ - H_) + K_) == sp.Tuple(X_ + H_, Y_ + K_))
says('rule 3', PIECES['rule 3'], 'is the graph of $y = f(x)$ moved up $k$ units', 'is the graph moved down $k$ units', 'is the graph moved right $h$ units', 'is the graph moved left $h$ units',
     'a number added to $x$ moves the graph left, and a number subtracted from $x$ moves it right', 'moving a graph right $h$ units and up $k$ units sends each point',
     'is the graph of $y = x^2$ moved right $h$ and up $k$, so its vertex is $(h, k)$', 'is a V shape with its corner at $(h, k)$')
h_, k_ = sp.Integer(B.SHIFT['h']), sp.Integer(B.SHIFT['k']); e_ = shift(sp.Abs(X_), h_, k_)
n_ = piece('rule 3 ex A', [4, 2], Holds(y=sp.Abs(X_)), Holds(y=e_), pt(*corner(e_)))
ok('rule 3 ex A: the V of the figure is moved right 4 and down 2, so its corner is (4, -2)', (h_, k_) == (4, -2) and n_ == [h_, -k_] and corner(e_) == sp.Tuple(4, -2), (h_, k_))
says('rule 3 ex A', PIECES['rule 3 ex A'], 'the dashed graph is $y = |x|$ and the solid graph is $y = |x - 4| - 2$', 'moved right $4$ units and down $2$ units')
e_ = shift(X_ ** 2, 0, 3)
n_ = piece('rule 3 ex B', [3], Holds(y=e_), Holds(y=X_ ** 2), pt(*vertex(e_)[:2]))
ok('rule 3 ex B: up 3', n_ == [3]); says('rule 3 ex B', PIECES['rule 3 ex B'], 'moved up $3$ units')
e_ = shift(X_ ** 2, -5, 0)
n_ = piece('rule 3 ex C', [5, 0, -5], Holds(y=e_), Holds(y=X_ ** 2), Is(X_ + 5, 1), pt(*vertex(e_)[:2]))
ok('rule 3 ex C: left 5, because x + 5 is 0 at -5', n_ == [5, 0, -5] and zeros(X_ + 5) == [-5]); says('rule 3 ex C', PIECES['rule 3 ex C'], 'moved left $5$ units, because $x + 5$ is $0$ when $x$ is $-5$')
new_ = FF(X_ - 3) + 1
n_ = piece('rule 3 ex D', [3, 1], pt(2, 7), Lit('y = f(x)'), Holds(y=new_), Is(image((2, 7), new_), 2))
ok('rule 3 ex D: right 3 and up 1; the sum shows each coordinate moving', n_ == [3, 1] and moved(new_) == sp.Tuple(X_ + 3, Y_ + 1) and side_text('rule 3 ex D', 3, 0) == '(2 + 3, 7 + 1)')
says('rule 3 ex D', PIECES['rule 3 ex D'], 'moved right $3$ units and up $1$ unit')
e_ = shift(sp.sqrt(X_), 2, 6)
n_ = piece('rule 3 ex E', [2, 6], Holds(y=sp.sqrt(X_)), pt(0, 0), Holds(y=e_), pt(domain_of(e_).inf, e_.subs(X_, domain_of(e_).inf)))
ok('rule 3 ex E: right 2 and up 6, so the graph starts at (2, 6)', n_ == [2, 6] and domain_of(sp.sqrt(X_)).inf == 0 and domain_of(e_) == above(2, True)); says('rule 3 ex E', PIECES['rule 3 ex E'], 'moved right $2$ units and up $6$ units')
e_ = shift(X_ ** 2, -1, -9)
n_ = piece('rule 3 ex F', [1, 9], Holds(y=X_ ** 2), Holds(y=e_), pt(*vertex(e_)[:2]))
ok('rule 3 ex F: left 1 and down 9', n_ == [1, 9] and side_text('rule 3 ex F', 1, 1) == '(x + 1)^2 - 9'); says('rule 3 ex F', PIECES['rule 3 ex F'], 'moved left $1$ unit and down $9$ units')
e_ = shift(2 * X_ + 1, 3, 0)
n_ = piece('rule 3 ex G', [3], Holds(y=2 * X_ + 1), Is(X_ - 3, 1), Holds(y=e_))
ok('rule 3 ex G: right 3; the line is written with x - 3 in place of x, and then simplified', n_ == [3] and sides_of(forms(PIECES['rule 3 ex G'])[2]) == ['y', '2(x - 3) + 1', '2x - 5']); says('rule 3 ex G', PIECES['rule 3 ex G'], 'right $3$ units, replace $x$ with $x - 3$')
n_ = piece('rule 3 note', [0], Holds(y=shift(X_ ** 2, -5, 0)), Eq('x', [-5]), Eq('x', [-5]))
ok('rule 3 note: the lowest point of the graph of Example C is at -5, to the left of 0', vertex(shift(X_ ** 2, -5, 0))[0] == -5 < n_[0] == 0 and forms(PIECES['rule 3 note'])[0] == forms(PIECES['rule 3 ex C'])[0])

# Rule 4: reflecting and stretching a graph
n_ = piece('rule 4', [1, 1, 0, 1], Holds(y=-FF(X_)), Lit('(x, y)'), Is(moved(-FF(X_)), 1), Holds(y=FF(-X_)), Lit('(x, y)'), Is(moved(FF(-X_)), 1), Holds(y=A_ * FF(X_)), Is(0, 2),
           Holds(y=A_ * (X_ - H_) ** 2 + K_), Is(turn(A_ * (X_ - H_) ** 2 + K_), 1), Lit('f(-x) = f(x)'), Lit('f(-x) = -f(x)'))
ok('rule 4: a minus sign outside changes the sign of y, a minus sign on x changes the sign of x, and a factor a multiplies y', moved(-FF(X_)) == sp.Tuple(X_, -Y_) and moved(FF(-X_)) == sp.Tuple(-X_, Y_) and moved(A_ * FF(X_)) == sp.Tuple(X_, A_ * Y_)
   and n_ == [1, 1, 0, 1])
ok('rule 4: a parabola a(x - h)^2 + k opens upward for a positive a and downward for a negative a; a function with f(-x) = f(x) is its own mirror image',
   all(vertex(a_ * (X_ - 2) ** 2 + 5)[2] == (a_ > 0) for a_ in (3, R(1, 2), -1, -4)) and moved(FF(-X_)).subs({X_: 3, Y_: 7}) == sp.Tuple(-3, 7))
says('rule 4', PIECES['rule 4'], 'flips the graph over the $x$-axis, so each point $(x, y)$ goes to $(x, -y)$', 'flips the graph over the $y$-axis, so each point $(x, y)$ goes to $(-x, y)$',
     'When $a$ is greater than $1$, the graph is stretched away from the $x$-axis', 'When $a$ is between $0$ and $1$, it is pressed toward the $x$-axis', 'It opens upward when $a$ is positive and downward when $a$ is negative',
     'a function is even when $f(-x) = f(x)$ for every $x$', 'A function is odd when $f(-x) = -f(x)$ for every $x$')
h_, k_ = sp.Integer(B.FLIP['h']), sp.Integer(B.FLIP['k']); e_ = shift(X_ ** 2, h_, k_)
piece('rule 4 ex A', [], Holds(y=e_), Holds(y=-e_), pt(*vertex(e_)[:2]), Is(image(vertex(e_)[:2], -FF(X_)), 1))
ok('rule 4 ex A: the parabola of the figure has its vertex at (2, 2), and its mirror image has its vertex at (2, -2)', (h_, k_) == (2, 2) and vertex(-e_)[:2] == (2, -2) and vertex(e_)[2] and not vertex(-e_)[2])
says('rule 4 ex A', PIECES['rule 4 ex A'], 'the dashed graph is $y = (x - 2)^2 + 2$ and the solid graph is $y = -(x - 2)^2 - 2$', 'flipped over the $x$-axis')
p_ = (3, -5)
piece('rule 4 ex B', [], pt(*p_), Lit('y = f(x)'), Holds(y=-FF(X_)), Is(image(p_, -FF(X_)), 1), Holds(y=FF(-X_)), Is(image(p_, FF(-X_)), 1))
p_ = (4, 6)
piece('rule 4 ex C', [], pt(*p_), Lit('y = f(x)'), Holds(y=3 * FF(X_)), Is(image(p_, 3 * FF(X_)), 1), Holds(y=FF(X_) / 2), Is(image(p_, FF(X_) / 2), 1))
e_ = -2 * (X_ - 3) ** 2 + 5
n_ = piece('rule 4 ex D', [2, 3, 5], Holds(y=e_), Holds(y=X_ ** 2), pt(*vertex(e_)[:2]))
ok('rule 4 ex D: the parabola is x^2 flipped, stretched by 2, and moved right 3 and up 5, and it opens downward', sp.expand(e_ - shift(-n_[0] * X_ ** 2, n_[1], n_[2])) == 0 and not vertex(e_)[2] and 'it opens downward' in PIECES['rule 4 ex D'])
says('rule 4 ex D', PIECES['rule 4 ex D'], 'flipped over the $x$-axis, stretched by a factor of $2$, and then moved right $3$ units and up $5$ units')
e_ = X_ ** 2 - 9
n_ = piece('rule 4 ex E', [3, -3], Def('f', e_), Is(4 * e_, 2, {'f': fn(e_)}))
ok('rule 4 ex E: the function and 4 times the function have the same zeros, 3 and -3', zeros(e_) == zeros(4 * e_) == sorted(n_) and side_text('rule 4 ex E', 1, 0) == '4f(x)')
e_ = X_ ** 4 - 3 * X_ ** 2
piece('rule 4 ex F', [], Def('f', e_), Is(-X_, 1), Is(e_, 3, {'f': fn(e_)}), Lit('f(x)'))
ok('rule 4 ex F: the function is even: -x in place of x gives the same formula', sp.expand(e_.subs(X_, -X_) - e_) == 0 and sides_of(forms(PIECES['rule 4 ex F'])[2])[:2] == ['f(-x)', '(-x)^4 - 3(-x)^2'] and 'The function is even' in PIECES['rule 4 ex F'])
piece('rule 4 note', [])

# Rule 5: piecewise functions
piece('rule 5', [], Lit(r'\leq'), Lit(r'\geq'), Lit(r'\lt'), Lit(r'\gt'), FnEq('f', K_), Is(sp.Abs(X_), 1), Ineq('x', above(0, True)), Is(-X_, 1), Ineq('x', below(0)))
abs_ = PW([(X_, above(0, True)), (-X_, below(0))])
ok('rule 5: |x| is x for x >= 0 and -x for x < 0', all(abs_(v) == abs(v) for v in (-7, R(-1, 2), 0, R(3, 4), 9)))
says('rule 5', PIECES['rule 5'], r'The signs $\leq$ and $\geq$ include it, and the signs $\lt$ and $\gt$ do not', 'A filled circle marks an endpoint that is included, and an open circle marks one that is not',
     r'It is $x$ when $x \geq 0$, and it is $-x$ when $x \lt 0$')
d_ = B.PIECE; rows_ = [(d_['m1'] * X_ + d_['b1'], below(d_['cut'])), (d_['m2'] * X_ + d_['b2'], above(d_['cut'], True))]; f_ = PW(rows_)
ok('rule 5: the function of the figure is x + 4 below 1 and 6 - 2x from 1 on', rows_ == [(X_ + 4, below(1)), (6 - 2 * X_, above(1, True))], rows_)
piece('rule 5 ex A', [], Cases('f', rows_), Fact(-2, 1, rows_[0][1]), Val('f', f_, -2, 3))
ok('rule 5 ex A: -2 uses the first formula, and the sum shows it', f_.line(-2) == 0 and side_text('rule 5 ex A', 2, 1) == '-2 + 4' and 'the first formula gives' in PIECES['rule 5 ex A'])
n_ = piece('rule 5 ex B', [1], Lit('f(1)'), Ineq('x', rows_[1][1]), Val('f', f_, 1, 3), pt(1, f_(1)), pt(1, rows_[0][0].subs(X_, 1)))
ok('rule 5 ex B: 1 uses the second formula; the filled circle is the value there, and the open circle is where the first formula ends', f_.line(1) == 1 and n_ == [d_['cut']] and side_text('rule 5 ex B', 2, 1) == r'6 - 2 \cdot 1'
   and 'uses the second formula' in PIECES['rule 5 ex B'])
says('rule 5 ex B', PIECES['rule 5 ex B'], 'the filled circle is at $(1, 4)$, and the open circle is at $(1, 5)$', r'because the condition $x \geq 1$ includes $1$')
s1_ = rsolve(rows_[0][0] - 2); s2_ = rsolve(rows_[1][0] - 2)
piece('rule 5 ex C', [], FnEq('f', 2), Eq('x', s1_), Eq('x', s1_), Ineq('x', rows_[0][1]), Eq('x', s2_), Eq('x', s2_), Ineq('x', rows_[1][1]))
ok('rule 5 ex C: each formula gives one solution, and each satisfies its own condition', f_.solve(2) == s1_ + s2_ == [-2, 2] and 'Both are solutions' in PIECES['rule 5 ex C']
   and [side_text('rule 5 ex C', k, 0) for k in (1, 4)] == ['x + 4', '6 - 2x'])
rows2_ = [(X_ ** 2, below(0, True)), (3 * X_ - 1, above(0))]; g2_ = PW(rows2_)
n_ = piece('rule 5 ex D', [-3, 0, 2], Cases('g', rows2_), Val('g', g2_, -3, 2), Val('g', g2_, 0, 2), Val('g', g2_, 2, 2))
ok('rule 5 ex D: -3 and 0 use the first formula and 2 uses the second', [g2_.line(v) for v in n_] == [0, 0, 1])
says('rule 5 ex D', PIECES['rule 5 ex D'], 'the inputs $-3$ and $0$ use the first formula and the input $2$ uses the second')
s1_ = rsolve(rows2_[0][0] - 4); s2_ = rsolve(rows2_[1][0] - 4); keep_ = [v for v in s1_ if rows2_[0][1].contains(v) == sp.true]
n_ = piece('rule 5 ex E', [-2, -2], FnEq('g', 4), Eq('x', s1_), Eq('x', [s1_[1]]), Eq('x', [s1_[0]]), Ineq('x', rows2_[0][1]), Eq('x', s2_), Eq('x', s2_), Ineq('x', rows2_[1][1]), Is(s2_[0], 1))
ok('rule 5 ex E: of 2 and -2 only -2 satisfies the first condition; 5/3 satisfies the second; the solutions are -2 and 5/3', keep_ == [-2] and s1_ == [-2, 2] and g2_.solve(4) == [-2, R(5, 3)] == [n_[1], s2_[0]] and n_[0] == -2)
says('rule 5 ex E', PIECES['rule 5 ex E'], r'and only $-2$ satisfies $x \leq 0$', r'The solutions are $-2$ and $\dfrac{5}{3}$')
n_ = piece('rule 5 ex F', [4, 3, 2, 5], Is(16, 2))
ok('rule 5 ex F: 3 hours at 4 dollars and the other 2 hours at 2 dollars cost 16 dollars', n_[0] * n_[1] + n_[2] * (n_[3] - n_[1]) == 16 and side_text('rule 5 ex F', 0, 0) == r'4 \cdot 3 + 2 \cdot 2' and n_[3] - n_[1] == 2)
says('rule 5 ex F', PIECES['rule 5 ex F'], r'charges $\$4$ for each of the first $3$ hours and $\$2$ for each hour after that', 'For $5$ hours', 'dollars: three hours at the first rate and two hours at the second')
piece('rule 5 note', [])

# Rule 6: inverse functions
n_ = piece('rule 6', [-1], Lit('f(a) = b'), Lit('f^{-1}(b) = a'), Lit('y = f(x)'), Lit('f^{-1}(7)'), FnEq('f', 7), Lit('f(f^{-1}(x)) = x'), Lit('f^{-1}(f(x)) = x'), Holds(y=X_), Lit('(a, b)'), Lit('(b, a)'),
           Lit('f^{-1}(x)'), Lit(r'\dfrac{1}{f(x)}'))
t_ = 4 * X_ - 9
ok('rule 6: for a function with an inverse, f(a) = b gives the inverse at b as a, and the inverse at 7 is the solution of f(x) = 7', all(inv_at(t_)(t_.subs(X_, a_)) == a_ for a_ in (-3, 0, 5)) and inv_at(t_)(7) == one(rsolve(t_ - 7))
   and sp.simplify(t_.subs(X_, inverse_of(t_)) - X_) == 0 and sp.simplify(inverse_of(t_).subs(X_, t_) - X_) == 0 and sp.simplify(inverse_of(t_) - 1 / t_) != 0)
e_ = B.INV['m'] * X_ + B.INV['b']; inv_ = inverse_of(e_)
ok('rule 6: the function of the examples is 2x - 3, and its inverse is (x + 3)/2', sp.expand(e_ - (2 * X_ - 3)) == 0 and sp.simplify(inv_ - (X_ + 3) / 2) == 0)
piece('rule 6 ex A', [], Def('f', e_), Holds(y=e_), Holds(y=inv_), Holds(y=inv_), Holds(y=inv_), Def('f^{-1}', inv_))
ok('rule 6 ex A: the second equation is the first with x and y traded, and the next lines solve it for y',
   [sides_of(f) for f in forms(PIECES['rule 6 ex A'])[1:5]] == [['y', '2x - 3'], ['x', '2y - 3'], ['2y', 'x + 3'], ['y', r'\dfrac{x + 3}{2}']])
p_ = tuple(B.INV['p'])
piece('rule 6 ex B', [], Def('f', e_), pt(p_[0], e_.subs(X_, p_[0])), pt(inv_.subs(X_, p_[1]) * 0 + p_[1], inv_.subs(X_, p_[1])), Holds(y=X_))
ok('rule 6 ex B: (1, -1) is on the graph of the function and (-1, 1) is on the graph of the inverse', p_ == (1, -1) and e_.subs(X_, 1) == -1 and inv_.subs(X_, -1) == 1)
says('rule 6 ex B', PIECES['rule 6 ex B'], 'The point $(1, -1)$ is on the graph of $f$, and the point $(-1, 1)$ is on the graph of $f^{-1}$', 'mirror images across the dashed line $y = x$')
piece('rule 6 ex C', [], Is(X_, 3, {'f': fn(e_), 'finv': fn(inv_)}))
ok('rule 6 ex C: the inverse is put into the function', sides_of(forms(PIECES['rule 6 ex C'])[0]) == ['f(f^{-1}(x))', r'2 \cdot \dfrac{x + 3}{2} - 3', 'x'])
tab_ = [(1, 6), (2, 9), (3, 14)]
n_ = piece('rule 6 ex D', [2, 9], *([Val('f', table_fn(tab_), a_, 2) for a_, _ in tab_] + [Val('f^{-1}', table_fn([(b_, a_) for a_, b_ in tab_]), 9, 2)]))
ok('rule 6 ex D: 2 is the input whose output is 9', n_ == [2, 9] and dict(tab_)[2] == 9)
e3_ = X_ ** 3 + 1; s_ = rsolve(e3_ - 28)
piece('rule 6 ex E', [], Def('g', e3_), Lit('g^{-1}(28)'), Eq('x', s_), Eq('x', s_), Eq('x', s_), Val('g^{-1}', inv_at(e3_), 28, 2))
ok('rule 6 ex E: the equation x^3 + 1 = 28 has the one real solution 3', s_ == [3] and [side_text('rule 6 ex E', k, 0) for k in (2, 3)] == ['x^3 + 1', 'x^3'])
n_ = piece('rule 6 ex F', [3, -3, 9], Def('f', X_ ** 2), Ineq('x', above(0, True)), Def('f^{-1}', sp.sqrt(X_)))
ok('rule 6 ex F: on x >= 0 the square root undoes the square; without the limit, 3 and -3 share the output 9', all(sp.sqrt(v ** 2) == v for v in (0, R(1, 2), 3, 10)) and n_[0] ** 2 == n_[1] ** 2 == n_[2] and n_[0] == -n_[1])
n_ = piece('rule 6 note', [2, 3, 3, 2], Def('f', e_))
ok('rule 6 note: the function multiplies by 2 and then subtracts 3; the inverse adds 3 and then divides by 2', sp.expand(e_ - (X_ * n_[0] - n_[1])) == 0 and sp.simplify(inv_ - (X_ + n_[2]) / n_[3]) == 0)
says('rule 6 note', PIECES['rule 6 note'], 'multiplies by $2$ and then subtracts $3$, so its inverse adds $3$ and then divides by $2$')

# Rule 7: end behavior of polynomials
piece('rule 7', [], Is(N_ - 1, 1))
ok('rule 7: what the box says about degree, tried on polynomials: the ends, the number of real zeros, and the number of turning points',
   ends(X_ ** 4 - X_) == ('rises', 'rises') and ends(-3 * X_ ** 6 + X_) == ('falls', 'falls') and ends(2 * X_ ** 5 - X_ ** 2) == ('falls', 'rises') and ends(-X_ ** 3 + 7) == ('rises', 'falls')
   and all(len(zeros(p_)) <= degree(p_) and turns(p_) <= degree(p_) - 1 for p_ in (X_ ** 4 - 5 * X_ ** 2 + 4, X_ ** 3 - 3 * X_, X_ ** 5 - X_, X_ ** 2 + 1))
   and lead((2 * X_ - 1) * (3 * X_ ** 2 + 5)) == lead(2 * X_ - 1) * lead(3 * X_ ** 2 + 5))
says('rule 7', PIECES['rule 7'], 'both ends point the same way: up when the leading coefficient is positive, and down when it is negative',
     'When the leading coefficient is positive, the graph falls to the left and rises to the right', 'When it is negative, the graph rises to the left and falls to the right',
     'a polynomial of degree $n$ has at most $n$ real zeros, and its graph has at most $n - 1$ turning points')
p_ = sp.Rational(str(B.END['a'])) * sp.Mul(*[(X_ - z_) for z_ in B.END['zeros']])
n_ = piece('rule 7 ex A', [3, 0, -3, 3], Holds(y=p_), Is(lead(p_), 1))
ok('rule 7 ex A: the polynomial of the figure has degree 3, a positive leading coefficient, and the zeros 0, -3 and 3', sp.expand(p_ - R(1, 4) * X_ * (X_ + 3) * (X_ - 3)) == 0 and degree(p_) == n_[0] and sp.LC(sp.expand(p_), X_) > 0
   and zeros(p_) == sorted(n_[1:]) and ends(p_) == ('falls', 'rises'))
says('rule 7 ex A', PIECES['rule 7 ex A'], 'is odd and the leading coefficient is positive', 'so the graph %s to the left and %s to the right' % ends(p_))
p_ = -2 * X_ ** 4 + 5 * X_ ** 3 - 1
piece('rule 7 ex B', [], Holds(y=p_), Is(lead(p_), 1))
ok('rule 7 ex B: even degree and a negative leading coefficient: both ends fall', degree(p_) % 2 == 0 and sp.LC(p_, X_) < 0 and ends(p_) == ('falls', 'falls'))
says('rule 7 ex B', PIECES['rule 7 ex B'], 'The degree is even and the leading coefficient is negative, so both ends of the graph point down')
p_ = 7 * X_ ** 2 - X_ ** 5
piece('rule 7 ex C', [], Holds(y=p_), Is(lead(p_), 1))
ok('rule 7 ex C: odd degree and a negative leading coefficient', degree(p_) % 2 == 1 and sp.LC(p_, X_) < 0 and side_text('rule 7 ex C', 0, 1) == '7x^2 - x^5')
says('rule 7 ex C', PIECES['rule 7 ex C'], 'although it is written last', 'The degree is odd and the leading coefficient is negative, so the graph %s to the left and %s to the right' % ends(p_))
p_ = (X_ - 1) * (X_ + 2) * (3 * X_ - 4)
piece('rule 7 ex D', [], Holds(y=p_), Is(lead(p_), 2))
ok('rule 7 ex D: the leading term is the product of the leading terms of the factors', side_text('rule 7 ex D', 1, 0) == r'x \cdot x \cdot 3x' and lead(p_) == sp.Mul(*[lead(f) for f in p_.args]))
says('rule 7 ex D', PIECES['rule 7 ex D'], 'The graph %s to the left and %s to the right' % ends(p_))
p_ = (X_ + 1) ** 2 * (X_ - 4); r_ = sp.roots(sp.expand(p_), X_)
n_ = piece('rule 7 ex E', [-1, 4, -1, 4], Holds(y=p_))
ok('rule 7 ex E: -1 comes from a squared factor, so the graph touches there and does not change sign; 4 comes from a factor to the first power, so the graph crosses', r_ == {-1: 2, 4: 1} and n_ == [-1, 4, -1, 4]
   and p_.subs(X_, R(-3, 2)) * p_.subs(X_, R(-1, 2)) > 0 and p_.subs(X_, 3) * p_.subs(X_, 5) < 0)
says('rule 7 ex E', PIECES['rule 7 ex E'], 'touches the $x$-axis at $-1$ and turns back, because that factor is squared, and it crosses the $x$-axis at $4$')
n_ = piece('rule 7 ex F', [4], Is(N_ - 1, 1))
ok('rule 7 ex F: three turning points need a degree of at least 4, and both ends up means an even degree', min(d for d in range(1, 9) if d - 1 >= 3) == n_[0] and n_[0] % 2 == 0 and 'both ends pointing up and three turning points' in PIECES['rule 7 ex F']
   and 'The degree is even' in PIECES['rule 7 ex F'])
n_ = piece('rule 7 note', [1000000, 900], Eq('x', [100]), Is(X_ ** 3, 1), Is(9 * X_, 1))
ok('rule 7 note: at 100, x^3 is 1,000,000 and 9x is 900', n_ == [100 ** 3, 9 * 100])

# Rule 8: asymptotes of rational functions
n_ = piece('rule 8', [0], Holds(y=C_), Eq('y', [0]), Holds(y=A_ / (X_ - H_) + K_), Holds(x=H_), Holds(y=K_))
ok('rule 8: the shifted form a/(x - h) + k, tried with numbers, has the asymptotes x = h and y = k', all(asym(a_ / (X_ - h_) + k_) == ([h_], k_, []) for a_, h_, k_ in ((3, 2, 1), (-2, -5, 4), (7, 0, -3))) and n_ == [0])
ok('rule 8: the three cases of the box, tried on fractions: same degree, smaller on top, larger on top; and a factor that cancels leaves a hole',
   asym((6 * X_ ** 2 - 1) / (3 * X_ ** 2 + X_))[1] == 2 and asym((X_ + 9) / (X_ ** 2 + 1))[1] == 0 and asym((X_ ** 3 + 1) / (X_ ** 2 + 4))[1] is None and asym((X_ ** 2 - 4 * X_ - 5) / (X_ - 5)) == ([], None, [5]))
d_ = B.ASYM; r_ = d_['a'] / (X_ - d_['h']) + d_['k']
n_ = piece('rule 8 ex A', [0], Holds(y=r_), Eq('x', asym(r_)[0]), Eq('y', [asym(r_)[1]]))
ok('rule 8 ex A: the curve of the figure is 3/(x - 2) + 1, with the asymptotes x = 2 and y = 1', sp.simplify(r_ - (3 / (X_ - 2) + 1)) == 0 and asym(r_) == ([2], 1, []) and n_ == [0])
rb_ = (2 * X_ + 1) / (X_ - 4)
n_ = piece('rule 8 ex B', [1], Holds(y=rb_), Eq('x', asym(rb_)[0]), Eq('y', [asym(rb_)[1]]))
ok('rule 8 ex B: both degrees are 1, and the horizontal asymptote is the ratio of the leading coefficients, 2/1', asym(rb_) == ([4], 2, []) and n_ == [degree(2 * X_ + 1)] == [degree(X_ - 4)] and sides_of(forms(PIECES['rule 8 ex B'])[2]) == ['y', r'\dfrac{2}{1}', '2'])
r_ = 5 / (X_ ** 2 - 9)
n_ = piece('rule 8 ex C', [0], Holds(y=r_), Eq('x', [3]), Eq('x', [-3]), Eq('y', [asym(r_)[1]]))
ok('rule 8 ex C: two vertical asymptotes, at 3 and -3, and the horizontal asymptote y = 0', asym(r_) == ([-3, 3], 0, []) and 'two vertical asymptotes' in PIECES['rule 8 ex C'] and n_ == [0])
r_ = (X_ ** 2 - 4) / (X_ - 2)
n_ = piece('rule 8 ex D', [2], Is(X_ + 2, 3), Holds(y=r_), Holds(y=X_ + 2), pt(2, sp.limit(r_, X_, 2)))
ok('rule 8 ex D: the factor x - 2 cancels, so there is a hole at 2 and no vertical asymptote', asym(r_) == ([], None, [2]) and n_ == [2] and 'it has no vertical asymptote' in PIECES['rule 8 ex D']
   and sides_of(forms(PIECES['rule 8 ex D'])[0])[1] == r'\dfrac{(x + 2)(x - 2)}{x - 2}')
r_ = (6 * X_ ** 2 + 1) / (2 * X_ ** 2 - 8)
n_ = piece('rule 8 ex E', [0], Holds(y=r_), Eq('y', [asym(r_)[1]]), Eq('x', [2]), Eq('x', [-2]))
ok('rule 8 ex E: the horizontal asymptote is 6/2 = 3, and the vertical asymptotes are at 2 and -2', asym(r_) == ([-2, 2], 3, []) and sides_of(forms(PIECES['rule 8 ex E'])[1]) == ['y', r'\dfrac{6}{2}', '3'] and 'no factor cancels' in PIECES['rule 8 ex E'])
r_ = (X_ ** 2 + 1) / (X_ - 3)
piece('rule 8 ex F', [], Holds(y=r_), Eq('x', asym(r_)[0]))
ok('rule 8 ex F: no horizontal asymptote, and the vertical asymptote x = 3', asym(r_) == ([3], None, []) and 'there is no horizontal asymptote' in PIECES['rule 8 ex F'])
v_ = rb_.subs(X_, 1000)
n_ = piece('rule 8 note', [2.009], Eq('x', [1000]), Eq('y', [v_]))
ok('rule 8 note: the function of Example B at 1,000 is 2,001/996', v_ == R(2001, 996) and 'In Example B' in PIECES['rule 8 note']); about('rule 8 note', v_, '2.009', 3)

# common mistakes
ok('8 common mistakes', N_MISTAKES == 8, N_MISTAKES)
tab_ = [(2, -1), (5, 2)]
n_ = piece('mistake 1', [2, 2], pt(*tab_[0]), pt(*tab_[1]), Lit('y = f(x)'), Val('f', table_fn(tab_), 2, 2), FnEq('f', 2), Eq('x', [table_fn([(b_, a_) for a_, b_ in tab_])(2)]))
ok('mistake 1: 2 is an input of the first point and an output of the second', n_ == [tab_[0][0], tab_[1][1]] == [2, 2])
says('mistake 1', PIECES['mistake 1'], 'because $2$ is the input there', 'because there $2$ is the output')
e_ = sp.sqrt(X_ - 3)
piece('mistake 2', [], Holds(y=e_), Ineq('x', domain_of(e_)), Ineq('y', range_of(e_, domain_of(e_))))
ok('mistake 2: the domain starts at 3 and the range starts at 0', domain_of(e_) == above(3, True) and range_of(e_, domain_of(e_)) == above(0, True))
says('mistake 2', PIECES['mistake 2'], r'the domain is $x \geq 3$ and the range is $y \geq 0$')
e_ = shift(X_ ** 2, -2, 0)
n_ = piece('mistake 3', [2, 0], Holds(y=e_), Holds(y=X_ ** 2), pt(*vertex(e_)[:2]), Is(X_ + 2, 1))
ok('mistake 3: left 2', n_ == [2, 0] and vertex(e_)[0] == -2 == one(zeros(X_ + 2))); says('mistake 3', PIECES['mistake 3'], 'moved left $2$ units, not right')
p_ = (4, 3)
piece('mistake 4', [], pt(*p_), Lit('y = f(x)'), Holds(y=-FF(X_)), Is(image(p_, -FF(X_)), 1), Is(image(p_, FF(-X_)), 1))
says('mistake 4', PIECES['mistake 4'], 'contains $(4, -3)$, not $(-4, 3)$', 'outside the function, so it changes the $y$-coordinate')
rows_ = [(X_ ** 2, below(2)), (X_ + 5, above(2, True))]; f_ = PW(rows_)
n_ = piece('mistake 5', [2], Cases('f', rows_), Lit('f(2)'), Is(f_(2), 2), Is(rows_[0][0].subs(X_, 2), 2), Ineq('x', rows_[1][1]))
ok('mistake 5: at 2 the second formula applies and gives 7; the first formula would give 4', f_.line(2) == 1 and f_(2) == 7 and n_ == [2] and [side_text('mistake 5', k, 0) for k in (2, 3)] == ['2 + 5', '2^2'])
says('mistake 5', PIECES['mistake 5'], 'the value of $f(2)$ is $2 + 5 = 7$, not $2^2 = 4$', r'The condition $x \geq 2$ includes $2$')
e_ = X_ + 6
n_ = piece('mistake 6', [6], Def('f', e_), Def('f^{-1}', inverse_of(e_)), Is(1 / e_, 1))
ok('mistake 6: the inverse subtracts the 6 that the function adds, and it is not the reciprocal', sp.simplify(inverse_of(e_) - (X_ - n_[0])) == 0 and sp.simplify(inverse_of(e_) - 1 / e_) != 0)
says('mistake 6', PIECES['mistake 6'], r'the inverse is $f^{-1}(x) = x - 6$, not $\dfrac{1}{x + 6}$')
p_ = 4 + 3 * X_ - X_ ** 3
n_ = piece('mistake 7', [4], Holds(y=p_), Is(lead(p_), 1))
ok('mistake 7: 4 is the term written first, and the leading term is -x^3', side_text('mistake 7', 0, 1) == '4 + 3x - x^3' and n_ == [p_.subs(X_, 0)])
says('mistake 7', PIECES['mistake 7'], 'the leading term is $-x^3$, not $4$', 'The graph %s to the left and %s to the right' % ends(p_))
r_ = (X_ - 3) / (X_ ** 2 - 9)
n_ = piece('mistake 8', [3], Is(1 / (X_ + 3), 3), Holds(y=r_), Eq('x', asym(r_)[0]), Eq('x', asym(r_)[2]))
ok('mistake 8: one vertical asymptote, at -3, and a hole at 3', asym(r_) == ([-3], 0, [3]) and n_ == [3] and sides_of(forms(PIECES['mistake 8'])[0])[1] == r'\dfrac{x - 3}{(x + 3)(x - 3)}')
says('mistake 8', PIECES['mistake 8'], 'has one vertical asymptote, $x = -3$. At $x = 3$ it has a hole, not an asymptote')

# ───────────────────────── 4. the worked examples ─────────────────────────
def fo(label):
    return forms(PIECES[label])


def quick(k, value, good, bad):
    """The typed key of a quick check is the value that this script worked out; other ways to type it pass, and near misses do not."""
    acc = S[k - 1]['micro']['accept']
    typed('step %d quick check' % k, acc, value, good, bad)
    ok('step %d quick check: one key' % k, len(acc) == 1, acc)


def in_rule(k):
    """The rule line of a worked example is a line of the formula box of its rule, word for word."""
    ok('step %d: its rule line is a line of the box of Rule %d' % (k, k), plain(S[k - 1]['rule']) in plain(top_of(k)), S[k - 1]['rule'])


# step 1: reading a graph
g_ = PL(B.S1['pts']); s = S[0]
ok('step 1: the graph runs through (-4, 5), (-1, -1), (2, 5) and (6, 1), and the step shows its figure', g_.pts == [(-4, 5), (-1, -1), (2, 5), (6, 1)] and s.get('fig') == 's1', g_.pts)
piece('step 1 rule', [], Lit('f(a)'), Holds(x=A_)); piece('step 1 say', [])
piece('step 1 prob', [], Lit('y = g(x)'), Is(g_(0) + g_(4), 1, {'g': g_}), FnEq('g', 3))
sol3_ = g_.solve(3)
n_ = piece('step 1 sol', [1, 3], Lit('y = g(x)'), pt(*g_.pts[0]), pt(*g_.pts[-1]), Lit('g(0)'), Val('g', g_, 0, 2), Lit('g(4)'), Eq('x', [4]), pt(4, g_(4)), Val('g', g_, 4, 2), Is(g_(0) + g_(4), 3, {'g': g_}),
           FnEq('g', 3), *[Eq('x', [v]) for v in sol3_])
ok('step 1: g(0) is 1, g(4) is 3, the sum is 4, and the graph is at the height 3 at -3, 1 and 4', (g_(0), g_(4)) == (1, 3) and sol3_ == [-3, 1, 4] and n_ == [g_(0), 3] and fo('step 1 sol')[9] == 'g(0) + g(4) = 1 + 3 = 4'
   and fo('step 1 prob')[1] == 'g(0) + g(4)', sol3_)
says('step 1', s['sol'], 'The graph crosses the $y$-axis at $1$', 'so the equation has three solutions', 'which runs from $(-4, 5)$ to $(6, 1)$'); says('step 1', s['prob'], 'What is the value of $g(0) + g(4)$?', 'How many solutions does the equation $g(x) = 3$ have?')
piece('step 1 trap', [], FnEq('g', 3), Eq('x', [sol3_[-1]]))
ok('step 1 trap: 4 is one of three solutions', len(sol3_) == 3 and 'Reporting one solution' in s['trap'])
piece('step 1 quick check q', [], Lit('y = g(x)')); n_ = piece('step 1 quick check exp', [-1], pt(*g_.bottom()))
ok('step 1 quick check: the minimum is the height of the lowest point', n_ == [g_.bottom()[1]] == [g_.range().inf]); says('step 1 quick check', s['micro']['q'], 'the minimum value of $g$ is')
quick(1, g_.bottom()[1], ['-1', '-1.0', '−1'], ['1', '5', '-4', '0'])

# step 2: a domain with a root and a denominator
e_ = sp.sqrt(X_ + 3) / (X_ - 2); s = S[1]; dm_ = domain_of(e_)
n_ = piece('step 2 rule', [0]); piece('step 2 say', []); piece('step 2 prob', [], Def('f', e_))
n_ = piece('step 2 sol', [0, 2, 2], Def('f', e_), Ineq('x', above(-3, True)), Ineq('x', above(-3, True)), Is(X_ - 2, 1), Ineq('x', above(-3, True)))
ok('step 2: the domain is every number from -3 on, apart from 2', dm_ == sp.Union(sp.Interval.Ropen(-3, 2), sp.Interval.open(2, OO)) and domain_of(sp.sqrt(X_ + 3)) == above(-3, True) and zeros(X_ - 2) == [2] == n_[1:2]
   and n_ == [0, 2, 2] and fo('step 2 sol')[1] == r'x + 3 \geq 0', dm_)
says('step 2', s['sol'], r'The domain is every number with $x \geq -3$ except $2$', 'cannot be $0$, so $x$ cannot be $2$'); says('step 2', s['prob'], 'What is the domain of')
n_ = piece('step 2 trap', [2, 0], Ineq('x', above(-3, True)))
ok('step 2 trap: 2 satisfies the condition from the root, but it is not in the domain', above(-3, True).contains(n_[0]) == sp.true and dm_.contains(n_[0]) == sp.false and (X_ - 2).subs(X_, n_[0]) == n_[1])
p_ = X_ ** 2 - 4 * X_ + 1; xv_, yv_, up_ = vertex(p_)
piece('step 2 quick check q', [], Holds(y=p_), Lit(r'y \geq k')); piece('step 2 quick check exp', [], Eq('x', [xv_]), Eq('y', [yv_]), Ineq('y', range_of(p_)))
ok('step 2 quick check: the vertex is (2, -3), the parabola opens upward, and the range starts at -3', (xv_, yv_, up_) == (2, -3, True) and range_of(p_) == above(-3, True)
   and [sides_of(f)[1] for f in fo('step 2 quick check exp')[:2]] == [r'-\dfrac{-4}{2 \cdot 1}', r'2^2 - 4 \cdot 2 + 1'] and 'The parabola opens upward' in s['micro']['exp'], (xv_, yv_))
says('step 2 quick check', s['micro']['q'], 'The range of', 'The value of $k$ is'); quick(2, yv_, ['-3', '-3.0', '−3'], ['3', '2', '-2', '1'])

# step 3: a shift, applied to a point
p_ = (-1, 4); new_ = FF(X_ + 3) - 6; s = S[2]
piece('step 3 rule', [], Lit('(x, y)'), Is(moved(FF(X_ - H_) + K_), 1)); in_rule(3); piece('step 3 say', [])
piece('step 3 prob', [], Lit('y = f(x)'), pt(*p_), Holds(y=new_))
n_ = piece('step 3 sol', [3, 3, 6, 6], pt(*p_), Holds(y=new_), Is(image(p_, new_), 2))
ok('step 3: x + 3 inside moves the graph left 3, and - 6 outside moves it down 6, so (-1, 4) goes to (-4, -2)', moved(new_) == sp.Tuple(X_ - 3, Y_ - 6) and n_ == [3, 3, 6, 6] and image(p_, new_) == sp.Tuple(-4, -2)
   and side_text('step 3 sol', 2, 0) == '(-1 - 3, 4 - 6)')
says('step 3', s['sol'], 'Adding $3$ to $x$ moves the graph left $3$ units', 'Subtracting $6$ moves the graph down $6$ units'); says('step 3', s['prob'], 'The lowest point of the graph of', 'What is the lowest point of the graph of')
n_ = piece('step 3 trap', [3, 3], Is(image(p_, FF(X_ - 3) - 6), 1))
ok('step 3 trap: moving right 3 in place of left 3', n_ == [3, 3]); says('step 3', s['trap'], 'Moving the point right $3$ units, which gives $(2, -2)$', 'moves the graph to the left')
e_ = shift(X_ ** 2, 7, 3)
piece('step 3 quick check q', [], Holds(y=e_)); n_ = piece('step 3 quick check exp', [7, 3], Holds(y=X_ ** 2), pt(*vertex(e_)[:2]))
ok('step 3 quick check: right 7 and up 3', n_ == [7, 3]); says('step 3 quick check', s['micro']['exp'], 'moved right $7$ units and up $3$ units'); says('step 3 quick check', s['micro']['q'], 'has an $x$-coordinate of')
quick(3, vertex(e_)[0], ['7', '7.0'], ['-7', '3', '-3', '10'])

# step 4: a stretch and a flip, applied to points
pts_ = [(-2, 0), (1, 3), (4, -1)]; new_ = -2 * FF(X_); s = S[3]
piece('step 4 rule', [], Holds(y=A_ * FF(X_))); in_rule(4); piece('step 4 say', [])
piece('step 4 prob', [], *([pt(*p_) for p_ in pts_] + [Lit('y = f(x)'), Holds(y=new_)]))
n_ = piece('step 4 sol', [-2, -2], *([pt(*p_) for p_ in pts_] + [Lit('y = f(x)'), Holds(y=new_)] + [Is(-2 * p_[1], 2) for p_ in pts_] + [Is(image(p_, new_), 1) for p_ in pts_]))
ok('step 4: each y-coordinate is multiplied by -2 and each x-coordinate stays', moved(new_) == sp.Tuple(X_, -2 * Y_) and n_ == [-2, -2]
   and [sides_of(f)[0] for f in fo('step 4 sol')[5:8]] == [r'-2 \cdot 0', r'-2 \cdot 3', r'-2 \cdot (-1)'])
says('step 4', s['sol'], 'is outside the function, so each $y$-coordinate is multiplied by $-2$ and each $x$-coordinate stays the same'); says('step 4', s['prob'], 'Which three points must be on the graph of')
n_ = piece('step 4 trap', [-2], *[Is(sp.Tuple(-2 * p_[0], p_[1]), 1) for p_ in pts_])
ok('step 4 trap: the x-coordinates multiplied by -2', n_ == [-2]); says('step 4', s['trap'], 'Multiplying the $x$-coordinates by $-2$', 'A factor outside the function changes only the outputs')
p_ = (5, -8); new_ = FF(-X_)
piece('step 4 quick check q', [], pt(*p_), Lit('y = f(x)'), Holds(y=new_), Is(sp.Tuple(A_, image(p_, new_)[1]), 1)); piece('step 4 quick check exp', [], Is(-X_, 1), pt(*p_), Is(image(p_, new_), 1))
says('step 4 quick check', s['micro']['q'], 'contains the point $(a, -8)$. The value of $a$ is'); says('step 4 quick check', s['micro']['exp'], 'flips the graph over the $y$-axis')
quick(4, image(p_, new_)[0], ['-5', '-5.0', '−5'], ['5', '8', '-8', '0'])

# step 5: a piecewise function
rows_ = [(X_ ** 2 - 1, below(3)), (2 * X_ + 1, above(3, True))]; f_ = PW(rows_); s = S[4]
piece('step 5 rule', []); in_rule(5); piece('step 5 say', [])
piece('step 5 prob', [], Cases('f', rows_), Is(f_(-2) + f_(3), 1, {'f': f_}), FnEq('f', 15))
s1_ = rsolve(rows_[0][0] - 15); s2_ = rsolve(rows_[1][0] - 15)
n_ = piece('step 5 sol', [3, -4, -4, 7], Def('f', rows_[0][0]), Ineq('x', rows_[0][1]), Def('f', rows_[1][0]), Ineq('x', rows_[1][1]), Lit('f(-2)'), Fact(-2, 3, rows_[0][1]), Val('f', f_, -2, 3), Lit('f(3)'), Ineq('x', rows_[1][1]),
           Val('f', f_, 3, 3), Is(f_(-2) + f_(3), 2), Eq('x', s1_), Eq('x', s1_), Eq('x', [s1_[1]]), Eq('x', [s1_[0]]), Ineq('x', rows_[0][1]), Eq('x', s2_), Eq('x', s2_), Ineq('x', rows_[1][1]))
ok('step 5: f(-2) is 3 from the first formula and f(3) is 7 from the second, so the sum is 10; f(x) = 15 at -4 and 7', (f_.line(-2), f_.line(3)) == (0, 1) and (f_(-2), f_(3)) == (3, 7) and f_.solve(15) == [-4, 7] == [n_[2], n_[3]]
   and s1_ == [-4, 4] and s2_ == [7] and n_[:2] == [3, -4] and [sides_of(f)[1] for f in (fo('step 5 sol')[6], fo('step 5 sol')[9])] == ['(-2)^2 - 1', r'2 \cdot 3 + 1'] and fo('step 5 sol')[10] == '3 + 7 = 10', f_.solve(15))
says('step 5', s['sol'], r'The condition $x \geq 3$ includes $3$', r'Only $-4$ satisfies $x \lt 3$', r'which satisfies $x \geq 3$. The solutions are $-4$ and $7$', 'solve with the first formula', 'solve with the second formula')
says('step 5', s['prob'], 'What is the value of $f(-2) + f(3)$?', 'What are the solutions of $f(x) = 15$?')
n_ = piece('step 5 trap', [8, 3], Is(rows_[0][0], 1), Lit('f(3)'), Ineq('x', rows_[0][1]))
ok('step 5 trap: the first formula at 3 gives 8, but 3 does not satisfy its condition', n_ == [rows_[0][0].subs(X_, 3), 3] and rows_[0][1].contains(3) == sp.false)
says('step 5', s['trap'], r'The condition $x \lt 3$ does not include $3$, so the second formula applies')
rows_ = [(5 - X_, below(1, True)), (3 * X_, above(1))]; g2_ = PW(rows_)
piece('step 5 quick check q', [], Cases('g', rows_), Lit('g(1)')); n_ = piece('step 5 quick check exp', [1], Ineq('x', rows_[0][1]), Val('g', g2_, 1, 3))
ok('step 5 quick check: 1 uses the first formula', g2_.line(1) == 0 and n_ == [1] and side_text('step 5 quick check exp', 1, 1) == '5 - 1'); says('step 5 quick check', s['micro']['exp'], r'The condition $x \leq 1$ includes $1$')
quick(5, g2_(1), ['4', '4.0'], ['3', '-4', '5', '6'])

# step 6: the inverse of a function
e_ = (3 * X_ - 2) / 5; inv_ = inverse_of(e_); s = S[5]
piece('step 6 rule', [], Lit('y = f(x)')); in_rule(6); piece('step 6 say', [])
piece('step 6 prob', [], Def('f', e_), Lit('f^{-1}(x)'), Lit('f^{-1}(2)'))
piece('step 6 sol', [], Def('f', e_), Holds(y=e_), Holds(y=inv_), Holds(y=inv_), Holds(y=inv_), Holds(y=inv_), Def('f^{-1}', inv_), Val('f^{-1}', fn(inv_), 2, 3), Val('f', fn(e_), 4, 3))
ok('step 6: the inverse is (5x + 2)/3; its value at 2 is 4, and the check puts 4 back into the function', sp.simplify(inv_ - (5 * X_ + 2) / 3) == 0 and inv_.subs(X_, 2) == 4 and e_.subs(X_, 4) == 2 and inv_at(e_)(2) == 4
   and [sides_of(f) for f in fo('step 6 sol')[1:6]] == [['y', r'\dfrac{3x - 2}{5}'], ['x', r'\dfrac{3y - 2}{5}'], ['5x', '3y - 2'], ['3y', '5x + 2'], ['y', r'\dfrac{5x + 2}{3}']]
   and sides_of(fo('step 6 sol')[7])[1] == r'\dfrac{5 \cdot 2 + 2}{3}' and sides_of(fo('step 6 sol')[8])[1] == r'\dfrac{3 \cdot 4 - 2}{5}')
says('step 6', s['prob'], 'what is $f^{-1}(x)$? What is the value of $f^{-1}(2)$?')
piece('step 6 trap', [], Is(1 / e_, 1), Lit('f(x)'))
ok('step 6 trap: the reciprocal is not the inverse', sp.simplify(1 / e_ - inv_) != 0 and 'the reciprocal of $f(x)$' in s['trap'])
e_ = 4 * X_ + 7; s_ = rsolve(e_ - 19)
piece('step 6 quick check q', [], Def('f', e_), Lit('f^{-1}(19)')); piece('step 6 quick check exp', [], Eq('x', s_), Eq('x', s_), Eq('x', s_))
ok('step 6 quick check: the inverse at 19 is the solution of 4x + 7 = 19', s_ == [3] and inv_at(e_)(19) == 3 and inside('step 6 quick check q', 1) == 19 and [sides_of(f)[0] for f in fo('step 6 quick check exp')] == ['4x + 7', '4x', 'x'])
quick(6, inv_at(e_)(19), ['3', '3.0'], ['-3', '83', '12', '19'])

# step 7: end behavior
p_ = (2 - X_) * (X_ + 1) * (X_ + 5); s = S[6]
piece('step 7 rule', []); in_rule(7); piece('step 7 say', []); piece('step 7 prob', [], Holds(y=p_))
n_ = piece('step 7 sol', [3, -1, 0, 2, -1, -5], Holds(y=p_), Is(lead(p_), 2))
ok('step 7: the leading term is -x^3, so the degree is 3 and the leading coefficient is -1; the zeros are 2, -1 and -5', degree(p_) == n_[0] and sp.LC(sp.expand(p_), X_) == n_[1] and n_[2] == 0 and zeros(p_) == sorted(n_[3:])
   and side_text('step 7 sol', 1, 0) == r'-x \cdot x \cdot x' and side_text('step 7 sol', 0, 1) == '(2 - x)(x + 1)(x + 5)')
says('step 7', s['sol'], 'is odd, and the leading coefficient, $-1$, is negative', 'The graph %s to the left and %s to the right' % ends(p_)); says('step 7', s['prob'], 'What is the end behavior of the graph of', 'What are its zeros?')
piece('step 7 trap', [], Is(X_ - 2, 1), Is(2 - X_, 1), Is(-X_, 1))
ok('step 7 trap: the first factor read as x - 2 would make the leading coefficient positive', sp.LC(sp.expand((X_ - 2) * (X_ + 1) * (X_ + 5)), X_) > 0 and 'which makes the leading coefficient positive' in s['trap'])
p_ = (X_ ** 2 + 1) * (X_ - 3) * (X_ + 4)
piece('step 7 quick check q', [], Holds(y=p_)); n_ = piece('step 7 quick check exp', [4], Is(lead(p_), 2))
ok('step 7 quick check: the degree is 4', n_ == [degree(p_)] and side_text('step 7 quick check exp', 0, 0) == r'x^2 \cdot x \cdot x'); says('step 7 quick check', s['micro']['q'], 'The degree of the polynomial')
quick(7, degree(p_), ['4', '4.0'], ['3', '2', '-12', '5'])

# step 8: asymptotes and an intercept
r_ = (3 * X_ - 6) / (X_ + 4); s = S[7]; va_, ha_, holes_ = asym(r_)
piece('step 8 rule', []); piece('step 8 say', []); piece('step 8 prob', [], Holds(y=r_))
n_ = piece('step 8 sol', [0, 0, 1, 0, 0], Holds(y=r_), Eq('x', va_), Eq('x', va_), Eq('y', [ha_]), Eq('x', zeros(r_)), Eq('x', zeros(r_)), pt(zeros(r_)[0], 0))
ok('step 8: the vertical asymptote is x = -4, the horizontal asymptote is y = 3, and the graph crosses the x-axis at (2, 0)', (va_, ha_, holes_) == ([-4], 3, []) and zeros(r_) == [2] and n_ == [0, 0, 1, 0, 0]
   and degree(3 * X_ - 6) == degree(X_ + 4) == n_[2] and sides_of(fo('step 8 sol')[3]) == ['y', r'\dfrac{3}{1}', '3'] and side_text('step 8 sol', 4, 0) == '3x - 6' and (3 * X_ - 6).subs(X_, va_[0]) != 0)
says('step 8', s['sol'], 'and the numerator is not $0$ there, so the vertical asymptote is $x = -4$', 'so the horizontal asymptote is', 'The graph crosses the $x$-axis at $(2, 0)$')
says('step 8', s['prob'], 'What are the asymptotes of the graph of', 'Where does the graph cross the $x$-axis?')
piece('step 8 trap', [], Eq('x', [ha_]), Eq('y', va_))
ok('step 8 trap: the two asymptotes with their values traded', 'Writing the asymptotes as $x = 3$ and $y = -4$' in s['trap'])
r_ = (8 * X_ + 1) / (2 * X_ - 5)
piece('step 8 quick check q', [], Holds(y=r_), Holds(y=C_)); piece('step 8 quick check exp', [], Eq('c', [asym(r_)[1]]))
ok('step 8 quick check: the horizontal asymptote is the ratio of the leading coefficients, 8/2', asym(r_)[1] == 4 and sides_of(fo('step 8 quick check exp')[0]) == ['c', r'\dfrac{8}{2}', '4'])
says('step 8 quick check', s['micro']['q'], 'has the horizontal asymptote $y = c$. The value of $c$ is'); quick(8, asym(r_)[1], ['4', '4.0'], ['-4', '2.5', '8', '2'])
ok('worked examples: the figure of step 1 and no other', [s.get('fig') for s in S] == ['s1'] + [None] * 7)

# ───────────────────────── 5. skill practice ─────────────────────────
def sq(sec, k):
    return 'skill %s%d q' % (sec, k)


def sx(sec, k):
    return 'skill %s%d exp' % (sec, k)


def key(sec, k, value, good, bad):
    """The typed key of a skill item is the value that this script worked out; other ways to type it pass, and near misses do not."""
    typed('skill %s%d' % (sec, k), item(sec, k)['accept'], value, good, bad)
    ok('skill %s%d: one key' % (sec, k), len(item(sec, k)['accept']) == 1, item(sec, k)['accept'])


def only(o):
    """The one formula that a choice is made of."""
    f = formulas(o)
    if len(f) != 1 or o.strip() != '$%s$' % f[0]:
        raise Skip('not a single formula: ' + o)
    return f[0]


def r_expr(o):
    """A choice that is a number, an expression or a point."""
    return obj(only(o))


def r_curve(o):
    """A choice that is an equation y = ..."""
    ss = sides_of(only(o))
    if len(ss) != 2 or ss[0] != 'y':
        raise Skip('not an equation y = ...: ' + o)
    return obj(ss[1])


def r_ineq(letter):
    """A choice that is one inequality in this letter: the set of numbers that satisfy it."""
    def read(o):
        f = only(o)
        if U[letter] not in set().union(*[obj(s_).free_symbols for s_ in rel_parts(f)[0]]):
            raise Skip('not an inequality in %s: %s' % (letter, o))
        return ineq_set(f, letter)
    return read


def r_ends(o):
    """A choice that describes the two ends of a graph in words."""
    m_ = re.fullmatch(r'It (rises|falls) to the left and (rises|falls) to the right\.', o)
    if not m_:
        raise Skip('not a description of two ends: ' + o)
    return m_.groups()


def r_xy(o):
    """A choice that gives a vertical line and a horizontal line: "x = 3 and y = 2"."""
    fs = formulas(o)
    if re.sub(B.FORMULA, '#', o).strip() != '# and #' or [sides_of(f)[0] for f in fs] != ['x', 'y'] or any(len(sides_of(f)) != 2 for f in fs):
        raise Skip('not a pair of lines: ' + o)
    return tuple(obj(sides_of(f)[1]) for f in fs)


def r_dom_range(o):
    """A choice that gives a domain in t and a range in h."""
    fs = formulas(o)
    if re.sub(B.FORMULA, '#', o).strip() != 'domain #, range #' or len(fs) != 2:
        raise Skip('not a domain and a range: ' + o)
    for f, c_ in zip(fs, 'th'):
        if set().union(*[obj(s_).free_symbols for s_ in rel_parts(f)[0]]) != {U[c_]}:
            raise Skip('not an inequality in %s: %s' % (c_, f))
    return (ineq_set(fs[0], 't'), ineq_set(fs[1], 'h'))


def r_except(o):
    """A choice that leaves numbers out of the real numbers: "every real number except 8", "... except -1 and 8"."""
    n = nums(o); words_ = re.sub(B.FORMULA, '#', o).strip()
    if words_ != {1: 'every real number except #', 2: 'every real number except # and #'}.get(len(n)) or forms(o):
        raise Skip('not a list of numbers left out: ' + o)
    return sp.FiniteSet(*n)


def eq_plain(a, b):
    return a == b


def eq_pair(a, b):
    return len(a) == len(b) and all(eqv(x_, y_) for x_, y_ in zip(a, b))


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


# A. reading a graph, domain and range
g_ = PL(B.FA['pts']); it_ = item('A', 1)
ok('skill A1: the graph runs through (-5, 4), (2, -3), (4, 1) and (6, -3), and the item shows its figure', g_.pts == [(-5, 4), (2, -3), (4, 1), (6, -3)] and it_.get('fig') == 'f_a', g_.pts)
piece(sq('A', 1), [], Lit('y = f(x)'), Lit('f(-3)')); piece(sx('A', 1), [], Eq('x', [-3]), pt(-3, g_(-3)), Val('f', g_, -3, 2))
ok('skill A1: the point of the graph at -3 is (-3, 2)', g_(-3) == 2 and inside(sq('A', 1), 1) == -3); says('skill A1', PIECES[sq('A', 1)], 'is shown below. The value of $f(-3)$ is')
key('A', 1, g_(-3), ['2', '2.0'], ['-3', '-2', '3', '4'])
sol_ = g_.solve(-1)
n_ = piece(sq('A', 2), [1], FnEq('f', -1)); n2_ = piece(sx('A', 2), [-1], *[Eq('x', [v]) for v in sol_])
ok('skill A2: the graph of question 1 is at the height -1 three times, at 0, at 3 and at 5', sol_ == [0, 3, 5] and n_ == [1] and n2_ == [-1] and 'meets the graph three times' in PIECES[sx('A', 2)] and item('A', 2).get('fig') is None, sol_)
says('skill A2', PIECES[sq('A', 2)], 'For the graph in question $1$, the number of solutions of the equation $f(x) = -1$ is'); key('A', 2, len(sol_), ['3', '3.0'], ['1', '2', '4', '-1'])
e_ = sp.sqrt(X_ - 9)
piece(sq('A', 3), [], Def('f', e_), Lit(r'x \geq k')); piece(sx('A', 3), [], Ineq('x', domain_of(e_)), Ineq('x', domain_of(e_)))
ok('skill A3: the domain starts at 9', domain_of(e_) == above(9, True) and fo(sx('A', 3))[0] == r'x - 9 \geq 0'); says('skill A3', PIECES[sq('A', 3)], 'The domain of', 'The value of $k$ is')
key('A', 3, domain_of(e_).inf, ['9', '9.0'], ['-9', '3', '0', '81'])
e_ = 7 / (2 * X_ + 10); out_ = left_out(e_)
piece(sq('A', 4), [], Def('f', e_)); n_ = piece(sx('A', 4), [0], Eq('x', out_), Eq('x', out_))
ok('skill A4: -5 is the one number that is not in the domain', out_ == [-5] and n_ == [0] and side_text(sx('A', 4), 0, 0) == '2x + 10'); says('skill A4', PIECES[sq('A', 4)], 'One value of $x$ is not in the domain of')
key('A', 4, out_[0], ['-5', '-5.0', '−5'], ['5', '-10', '10', '0'])

# B. shifts, reflections and stretches
e_ = shift(X_ ** 2, -6, -4)
piece(sq('B', 1), [], Holds(y=e_)); n_ = piece(sx('B', 1), [6, 4], Holds(y=X_ ** 2), pt(*vertex(e_)[:2]))
ok('skill B1: left 6 and down 4', n_ == [6, 4] and side_text(sq('B', 1), 0, 1) == '(x + 6)^2 - 4'); says('skill B1', PIECES[sx('B', 1)], 'moved left $6$ units and down $4$ units'); says('skill B1', PIECES[sq('B', 1)], 'has an $x$-coordinate of')
key('B', 1, vertex(e_)[0], ['-6', '-6.0', '−6'], ['6', '-4', '4', '0'])
p_ = (3, 5); new_ = FF(X_ - 4) - 2; im_ = image(p_, new_)
piece(sq('B', 2), [], pt(*p_), Lit('y = f(x)'), Holds(y=new_), Is(sp.Tuple(im_[0], B_), 1)); n_ = piece(sx('B', 2), [4, 2], pt(*p_), Is(im_, 1))
ok('skill B2: right 4 and down 2', n_ == [4, 2] and moved(new_) == sp.Tuple(X_ + 4, Y_ - 2)); says('skill B2', PIECES[sx('B', 2)], 'The graph moves right $4$ units and down $2$ units'); says('skill B2', PIECES[sq('B', 2)], 'The value of $b$ is')
key('B', 2, im_[1], ['3', '3.0'], ['7', '-3', '5', '1'])
p_ = (-2, 6); new_ = -FF(X_); im_ = image(p_, new_)
piece(sq('B', 3), [], pt(*p_), Lit('y = f(x)'), Holds(y=new_), Is(sp.Tuple(im_[0], C_), 1)); piece(sx('B', 3), [], pt(*p_), Is(im_, 1))
says('skill B3', PIECES[sx('B', 3)], 'flipped over the $x$-axis, so the $y$-coordinate changes sign'); says('skill B3', PIECES[sq('B', 3)], 'The value of $c$ is')
key('B', 3, im_[1], ['-6', '-6.0', '−6'], ['6', '2', '-2', '0'])
it_ = item('B', 4); e_ = shift(sp.Abs(X_), -3, 1)
n_ = piece(sq('B', 4), [3, 1], Holds(y=sp.Abs(X_))); n2_ = piece(sx('B', 4), [3, 1, 1, 3], Is(X_ + 3, 1), Holds(y=e_), Holds(y=shift(sp.Abs(X_), 3, 1)))
choices('skill B4', it_, r_curve, eqv, e_, {'A': shift(sp.Abs(X_), 3, 1), 'C': shift(sp.Abs(X_), -1, 3), 'D': shift(sp.Abs(X_), 1, -3)})
ok('skill B4: left 3 and up 1; the explanation ends with the keyed equation and then the equation of the first choice, which moves the graph right 3', n_ == [3, 1] and n2_ == [3, 1, 1, 3] and it_.get('mc') is True
   and fo(sx('B', 4))[1] == only(it_['opts'][it_['correct']]) and fo(sx('B', 4))[2] == only(it_['opts'][0]) and 'accept' not in it_)
says('skill B4', PIECES[sq('B', 4)], 'is moved left $3$ units and up $1$ unit. Which equation describes the new graph?')
says('skill B4', PIECES[sx('B', 4)], 'Moving left $3$ units replaces $x$ with $x + 3$, and moving up $1$ unit adds $1$ outside', 'moves the graph right $3$ units')

# C. piecewise functions
rows_ = [(3 * X_ + 10, below(-2)), (X_ ** 2 - 1, above(-2, True))]; f_ = PW(rows_)
piece(sq('C', 1), [], Cases('f', rows_), Lit('f(-4)')); piece(sx('C', 1), [], Fact(-4, -2, rows_[0][1]), Is(f_(-4), 2))
ok('skill C1: -4 uses the first formula', f_.line(-4) == 0 and side_text(sx('C', 1), 1, 0) == r'3 \cdot (-4) + 10' and 'use the first formula' in PIECES[sx('C', 1)])
key('C', 1, f_(-4), ['-2', '-2.0', '−2'], ['2', '15', '-15', '22'])
rows_ = [(2 * X_ + 7, below(3, True)), (X_ ** 2 - 5, above(3))]; f_ = PW(rows_)
piece(sq('C', 2), [], Cases('g', rows_), Lit('g(3)')); n_ = piece(sx('C', 2), [3], Ineq('x', rows_[0][1]), Is(f_(3), 2))
ok('skill C2: 3 uses the first formula', f_.line(3) == 0 and n_ == [3] and side_text(sx('C', 2), 1, 0) == r'2 \cdot 3 + 7' and 'use the first formula' in PIECES[sx('C', 2)])
says('skill C2', PIECES[sx('C', 2)], r'The condition $x \leq 3$ includes $3$'); key('C', 2, f_(3), ['13', '13.0'], ['4', '-13', '17', '10'])
rows_ = [(X_ + 6, below(2, True)), (14 - X_, above(2))]; f_ = PW(rows_); s1_ = rsolve(rows_[0][0] - 5); s2_ = rsolve(rows_[1][0] - 5)
piece(sq('C', 3), [], Cases('f', rows_), FnEq('f', 5)); n_ = piece(sx('C', 3), [9], Eq('x', s1_), Eq('x', s1_), Ineq('x', rows_[0][1]), Eq('x', s2_), Eq('x', s2_), Ineq('x', rows_[1][1]))
ok('skill C3: the two solutions are -1 and 9, each inside its own condition, and 9 is the greater', f_.solve(5) == s1_ + s2_ == [-1, 9] and n_ == [max(f_.solve(5))] and [side_text(sx('C', 3), k, 0) for k in (0, 3)] == ['x + 6', '14 - x'])
says('skill C3', PIECES[sq('C', 3)], 'has two solutions. The greater solution is'); says('skill C3', PIECES[sx('C', 3)], 'The greater solution is $9$')
key('C', 3, max(f_.solve(5)), ['9', '9.0'], ['-1', '-9', '1', '19'])
n_ = piece(sq('C', 4), [25, 4, 6, 4, 7]); over_ = n_[4] - n_[1]; cost_ = n_[0] + n_[2] * over_
piece(sx('C', 4), [], Is(over_, 2), Is(cost_, 2))
ok('skill C4: 3 gigabytes over the limit, at 6 dollars each, on top of 25 dollars', (over_, cost_) == (3, 43) and n_[1] == n_[3] and fo(sx('C', 4)) == ['7 - 4 = 3', r'25 + 6 \cdot 3 = 43'])
says('skill C4', PIECES[sq('C', 4)], r'costs $\$25$ a month for up to $4$ gigabytes of data, plus $\$6$ for each gigabyte over $4$', 'The cost, in dollars, of a month with $7$ gigabytes of data is')
key('C', 4, cost_, ['43', '43.0', '$43'], ['67', '42', '31', '25'])

# D. inverse functions
e_ = 3 * X_ - 5; s_ = rsolve(e_ - 10)
piece(sq('D', 1), [], Def('f', e_), Lit('f^{-1}(10)')); piece(sx('D', 1), [], Eq('x', s_), Eq('x', s_), Eq('x', s_))
ok('skill D1: the inverse at 10 is the solution of 3x - 5 = 10', s_ == [5] and inv_at(e_)(10) == 5 and [sides_of(f)[0] for f in fo(sx('D', 1))] == ['3x - 5', '3x', 'x'])
key('D', 1, inv_at(e_)(10), ['5', '5.0'], ['-5', '25', '15', '10'])
e_ = (X_ + 8) / 2; inv_ = inverse_of(e_); c0_ = one(sp.solve(sp.expand(inv_ - (2 * X_ - C_)), C_))
piece(sq('D', 2), [], Def('f', e_), Def('f^{-1}', 2 * X_ - C_)); piece(sx('D', 2), [], Holds(y=e_), Holds(y=inv_), Holds(y=inv_), Holds(y=inv_), Eq('c', [c0_]))
ok('skill D2: the inverse is 2x - 8, so c is 8', sp.expand(inv_ - (2 * X_ - 8)) == 0 and c0_ == 8
   and [sides_of(f) for f in fo(sx('D', 2))[:4]] == [['y', r'\dfrac{x + 8}{2}'], ['x', r'\dfrac{y + 8}{2}'], ['2x', 'y + 8'], ['y', '2x - 8']])
says('skill D2', PIECES[sq('D', 2)], 'The value of $c$ is'); key('D', 2, c0_, ['8', '8.0'], ['-8', '4', '16', '2'])
tab_ = [(2, 11), (4, 5), (6, 8), (8, 1)]; it_ = item('D', 3)
n_ = piece(sq('D', 3), [2, 4, 6, 8, 11, 5, 8, 1], Lit('f^{-1}(8)'), Lit('f(x)')); n2_ = piece(sx('D', 3), [8, 6], Val('f', table_fn(tab_), 6, 2), Val('f^{-1}', table_fn([(b_, a_) for a_, b_ in tab_]), 8, 2))
ok('skill D3: the table lists the inputs 2, 4, 6, 8 with the outputs 11, 5, 8, 1; no output is listed twice, and the output 8 comes from the input 6', n_ == [a_ for a_, _ in tab_] + [b_ for _, b_ in tab_]
   and B.TABLE_D3 == dict(x=[a_ for a_, _ in tab_], y=[b_ for _, b_ in tab_]) and len({b_ for _, b_ in tab_}) == 4 and n2_ == [8, 6] and it_['q'].count('<table') == 1 and 'The table below' in it_['q'], n_)
ok('skill D3: the table has a row of inputs headed x and a row of outputs headed f(x)', re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', it_['q']) == ['$x$', '$2$', '$4$', '$6$', '$8$', '$f(x)$', '$11$', '$5$', '$8$', '$1$'],
   re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', it_['q']))
says('skill D3', PIECES[sx('D', 3)], 'The output $8$ comes from the input $6$'); key('D', 3, table_fn([(b_, a_) for a_, b_ in tab_])(8), ['6', '6.0'], ['8', '1', '4', '5'])
p_ = (-3, 8)
piece(sq('D', 4), [], pt(*p_), Is(sp.Tuple(p_[1], D_), 1)); piece(sx('D', 4), [], pt(*p_), pt(p_[1], p_[0]))
says('skill D4', PIECES[sq('D', 4)], 'The graph of $f^{-1}$ contains the point $(8, d)$. The value of $d$ is'); says('skill D4', PIECES[sx('D', 4)], 'The inverse swaps the coordinates of each point')
key('D', 4, p_[0], ['-3', '-3.0', '−3'], ['3', '8', '-8', '0'])

# E. end behavior and asymptotes
p_ = 4 * X_ ** 3 - X_ ** 5 + 2
piece(sq('E', 1), [], Holds(y=p_)); n_ = piece(sx('E', 1), [5], Is(lead(p_), 1))
ok('skill E1: the degree is 5, from the term -x^5, which is not written first', n_ == [degree(p_)] and side_text(sq('E', 1), 0, 1) == '4x^3 - x^5 + 2'); says('skill E1', PIECES[sq('E', 1)], 'The degree of the polynomial')
key('E', 1, degree(p_), ['5', '5.0'], ['3', '4', '-1', '8'])
p_ = (2 * X_ - 1) * (3 * X_ + 5) * (X_ - 4)
piece(sq('E', 2), [], Holds(y=p_)); n_ = piece(sx('E', 2), [6], Is(lead(p_), 2))
ok('skill E2: the leading coefficient is 6', n_ == [sp.LC(sp.expand(p_), X_)] and side_text(sx('E', 2), 0, 0) == r'2x \cdot 3x \cdot x'); says('skill E2', PIECES[sq('E', 2)], 'is multiplied out, its leading coefficient is')
key('E', 2, sp.LC(sp.expand(p_), X_), ['6', '6.0'], ['20', '-20', '3', '5'])
r_ = (X_ + 2) / (X_ - 7); va_, ha_, holes_ = asym(r_)
piece(sq('E', 3), [], Holds(y=r_), Holds(x=K_)); n_ = piece(sx('E', 3), [0, 0], Eq('x', va_))
ok('skill E3: the vertical asymptote is x = 7', (va_, holes_) == ([7], []) and n_ == [0, 0] and (X_ + 2).subs(X_, 7) != 0); says('skill E3', PIECES[sq('E', 3)], 'has the vertical asymptote $x = k$. The value of $k$ is')
key('E', 3, va_[0], ['7', '7.0'], ['-7', '-2', '1', '2'])
r_ = (10 * X_ - 3) / (5 * X_ + 1); va_, ha_, holes_ = asym(r_)
piece(sq('E', 4), [], Holds(y=r_), Holds(y=K_)); piece(sx('E', 4), [], Eq('k', [ha_]))
ok('skill E4: the horizontal asymptote is the ratio of the leading coefficients, 10/5', ha_ == 2 and sides_of(fo(sx('E', 4))[0]) == ['k', r'\dfrac{10}{5}', '2']); says('skill E4', PIECES[sq('E', 4)], 'has the horizontal asymptote $y = k$. The value of $k$ is')
key('E', 4, ha_, ['2', '2.0'], ['-3', '5', '-0.2', '0.5'])
ok('skill practice: five sections of four, with one multiple-choice item and one figure', [sec['sec'] for sec in FL] == ['A. Reading a graph, domain and range', 'B. Shifts, reflections and stretches', 'C. Piecewise functions', 'D. Inverse functions',
   'E. End behavior and asymptotes'] and [len(sec['items']) for sec in FL] == [4] * 5 and [(si, ii) for si, sec in enumerate(FL) for ii, it in enumerate(sec['items']) if it.get('mc')] == [(1, 3)]
   and [(si, ii) for si, sec in enumerate(FL) for ii, it in enumerate(sec['items']) if it.get('fig')] == [(0, 0)])


# ───────────────────────── 6. practice, challenge and exit questions ─────────────────────────
def stem(k, challenge=False):
    return '%s %d stem' % ('challenge' if challenge else 'practice', k)


def sol(k, challenge=False):
    return '%s %d sol' % ('challenge' if challenge else 'practice', k)


def trap(k, challenge=False):
    return '%s %d trap' % ('challenge' if challenge else 'practice', k)


# practice 1: a value from a graph
q = G[0]; g_ = PL(B.P1['pts'])
ok('practice 1: the graph runs through (-5, 0), (-3, 4), (1, -4) and (4, 2), and the question shows its figure', g_.pts == [(-5, 0), (-3, 4), (1, -4), (4, 2)] and q.get('fig') == 'p1', g_.pts)
piece(stem(1), [], Lit('y = f(x)'), Lit('f(2)')); n_ = piece(sol(1), [2], Lit('y = f(x)'), pt(2, g_(2)), Val('f', g_, 2, 2)); n2_ = piece(trap(1), [2], Lit('f(2)'), Eq('x', [2]))
ok('practice 1: f(2) is -2', g_(2) == -2 and n_ == [2] == n2_ and inside(stem(1), 1) == 2)
choices('practice 1', q, r_expr, eqv, g_(2), {'D': max(g_.solve(2)), 'A': g_.bottom()[1], 'C': max(g_.zeros())})
ok('practice 1 trap: 4 is an input where the graph is at the height 2, -4 is the height of the lowest point, and 3 is a zero', g_.solve(2) == [-4, -2, 4] and g_.bottom() == (1, -4) and g_.zeros() == [-5, -1, 3])
says('practice 1', q['stem'], 'is shown above. What is the value of $f(2)$?'); says('practice 1', q['sol'], 'go to $2$ on the $x$-axis')
says('practice 1 trap', q['trap'], 'Choice D is a value of $x$ where the graph is at the height $2$', 'Choice A is the minimum value of the function', 'choice C is where the graph crosses the $x$-axis'); named('practice 1', q['trap'], q)

# practice 2: the domain of a square root
q = G[1]; e_ = sp.sqrt(2 * X_ - 8); dm_ = domain_of(e_)
piece(stem(2), [], Def('f', e_)); piece(sol(2), [], Def('f', e_), Ineq('x', dm_), Ineq('x', dm_), Ineq('x', dm_)); n_ = piece(trap(2), [0, 2], Ineq('x', dm_), Is(sp.sqrt(X_), 1))
ok('practice 2: the domain starts at 4', dm_ == above(4, True) and fo(sol(2))[1:] == [r'2x - 8 \geq 0', r'2x \geq 8', r'x \geq 4'] and n_ == [0, 2] and fo(trap(2))[0] == r'2x \geq 8')
choices('practice 2', q, r_ineq('x'), eq_plain, dm_, {'C': above(8, True), 'A': above(-4, True), 'B': domain_of(sp.sqrt(X_))})
says('practice 2', q['stem'], 'What is the domain of the function'); says('practice 2 trap', q['trap'], r'Choice C stops at $2x \geq 8$ and does not divide by $2$', 'Choice A has the wrong sign', r'choice B is the domain of $\sqrt{x}$ alone')
named('practice 2', q['trap'], q)

# practice 3: a shifted parabola
q = G[2]; n_ = piece(stem(3), [4, 7], Holds(y=X_ ** 2)); e_ = shift(X_ ** 2, n_[0], -n_[1])
n2_ = piece(sol(3), [4, 7, 7, 4, 7], Holds(y=X_ ** 2), Is(X_ - 4, 1), Holds(y=shift(X_ ** 2, 4, 0)), Holds(y=e_), pt(*vertex(e_)[:2])); piece(trap(3), [])
ok('practice 3: right 4 and down 7 gives (x - 4)^2 - 7, with its vertex at (4, -7)', n_ == [4, 7] and vertex(e_)[:2] == (4, -7) and n2_ == [4, 7, 7, 4, 7] and fo(sol(3))[2:4] == ['y = (x - 4)^2', 'y = (x - 4)^2 - 7'])
choices('practice 3', q, r_curve, eqv, e_, {'B': shift(X_ ** 2, -4, -7), 'D': shift(X_ ** 2, 4, 7), 'C': shift(X_ ** 2, 7, 4)})
says('practice 3', q['stem'], 'is moved right $4$ units and down $7$ units. Which of the following is an equation of the new graph?')
says('practice 3', q['sol'], 'moved right $4$ units and down $7$ units', 'replace $x$ with $x - 4$', 'subtract $7$ outside', 'which is $4$ units right of the origin and $7$ units below it')
says('practice 3 trap', q['trap'], 'Choice B moves the graph left', 'Choice D moves it up', 'choice C trades the two numbers'); named('practice 3', q['trap'], q)

# practice 4: two values of a piecewise function
q = G[3]; rows_ = [(X_ + 5, below(0)), (X_ ** 2 - 2, above(0, True))]; f_ = PW(rows_); v_ = f_(-3) + f_(3); r0_, r1_ = fn(rows_[0][0]), fn(rows_[1][0])
piece(stem(4), [], Cases('f', rows_), Is(v_, 1, {'f': f_}))
piece(sol(4), [], Def('f', rows_[0][0]), Ineq('x', rows_[0][1]), Def('f', rows_[1][0]), Ineq('x', rows_[1][1]), Lit('f(-3)'), Fact(-3, 0, rows_[0][1]), Val('f', f_, -3, 3), Lit('f(3)'), Fact(3, 0, rows_[1][1]), Val('f', f_, 3, 3), Is(v_, 2))
piece(trap(4), [], Is(r0_(-3) + r0_(3), 1), Is(r1_(-3) + r1_(3), 1), Lit('f(3)'))
ok('practice 4: f(-3) is 2 from the first formula and f(3) is 7 from the second, so the sum is 9', (f_.line(-3), f_.line(3)) == (0, 1) and (f_(-3), f_(3)) == (2, 7) and v_ == 9 and fo(stem(4))[1] == 'f(-3) + f(3)'
   and [sides_of(f)[1] for f in (fo(sol(4))[6], fo(sol(4))[9])] == ['-3 + 5', '3^2 - 2'] and fo(sol(4))[10] == '2 + 7 = 9')
ok('practice 4 trap: the sums the note shows are the first formula at both inputs and the second formula at both inputs', fo(trap(4))[:2] == ['%s + %s' % (r0_(-3), r0_(3)), '%s + %s' % (r1_(-3), r1_(3))], fo(trap(4)))
choices('practice 4', q, r_expr, eqv, v_, {'C': r0_(-3) + r0_(3), 'D': r1_(-3) + r1_(3), 'A': f_(3)})
says('practice 4', q['stem'], 'What is the value of $f(-3) + f(3)$?')
says('practice 4 trap', q['trap'], 'Choice C uses the first formula for both inputs, which gives $2 + 8$', 'Choice D uses the second formula for both inputs, which gives $7 + 7$', 'Choice A is $f(3)$ alone'); named('practice 4', q['trap'], q)

# practice 5: a flip and a shift, applied to a point
q = G[4]; p_ = (-4, 6); new_ = -FF(X_) + 2; im_ = image(p_, new_)
piece(stem(5), [], pt(*p_), Lit('y = f(x)'), Holds(y=new_)); n_ = piece(sol(5), [6, -6, 2, 2], pt(*p_), Lit('y = f(x)'), Holds(y=new_), Is(im_[1], 2), Is(im_, 1)); n2_ = piece(trap(5), [2], Lit('f(-x)'))
ok('practice 5: the y-coordinate goes from 6 to -6 and then up 2, to -4; the x-coordinate stays', moved(new_) == sp.Tuple(X_, -Y_ + 2) and n_ == [p_[1], -p_[1], 2, 2] and im_ == sp.Tuple(-4, -4) and fo(sol(5))[3] == '-6 + 2 = -4' and n2_ == [2])
choices('practice 5', q, r_expr, eqv, im_, {'A': sp.Tuple(p_[0], -p_[1] - 2), 'B': image(p_, FF(-X_) + 2), 'D': sp.Tuple(-p_[0], im_[1])})
says('practice 5', q['stem'], 'Which of the following points must be on the graph of'); says('practice 5', q['sol'], 'the negative sign outside the function changes the $y$-coordinate from $6$ to $-6$', 'adding $2$ outside moves the point up $2$ units')
says('practice 5 trap', q['trap'], 'Choice A subtracts $2$ in place of adding it', 'Choices B and D change the sign of the $x$-coordinate, which is what $f(-x)$ does'); named('practice 5', q['trap'], q)

# practice 6: where a function is negative
q = G[5]; g_ = PL(B.P6['pts']); neg_ = g_.where(-1)
ok('practice 6: the graph runs through (-6, 4), (-3, -2), (1, 6) and (4, 0), and the question shows its figure', g_.pts == [(-6, 4), (-3, -2), (1, 6), (4, 0)] and q.get('fig') == 'p6', g_.pts)
piece(stem(6), [], Lit('y = f(x)'), Lit('f(x)')); n_ = piece(sol(6), [-4, -2, 4, -4, -2], Lit('y = f(x)'), Ineq('x', neg_)); piece(trap(6), [], Lit('f(x)'), Lit('f(x)'))
ok('practice 6: the graph meets the x-axis at -4, -2 and 4, and it is below the axis only between -4 and -2', g_.zeros() == n_[:3] and neg_ == sp.Interval.open(n_[3], n_[4]) == sp.Interval.open(-4, -2), (g_.zeros(), neg_))
choices('practice 6', q, r_ineq('x'), eq_plain, neg_, {'B': one(g_.falling()[:1]), 'C': one(g_.rising()), 'D': parts(g_.where(1))[1]})
ok('practice 6 trap: the function falls from -6 to -3 and from 1 to 4, rises from -3 to 1, and is positive from -6 to -4 and from -2 to 4', g_.falling() == [sp.Interval.open(-6, -3), sp.Interval.open(1, 4)]
   and g_.rising() == [sp.Interval.open(-3, 1)] and g_.where(1) == sp.Union(sp.Interval.Ropen(-6, -4), sp.Interval.open(-2, 4)))
says('practice 6', q['stem'], 'For which values of $x$ is $f(x)$ negative?'); says('practice 6', q['sol'], 'which meets the $x$-axis at $-4$, $-2$ and $4$', 'it is below the axis only between the crossings at $-4$ and $-2$')
says('practice 6 trap', q['trap'], 'Choice B is an interval where the function is decreasing', 'Choice C is an interval where it is increasing', 'choice D is an interval where $f(x)$ is positive'); named('practice 6', q['trap'], q)

# practice 7: the range of a quadratic
q = G[6]; e_ = -2 * X_ ** 2 + 8 * X_ - 3; xv_, yv_, up_ = vertex(e_); rg_ = range_of(e_)
piece(stem(7), [], Def('f', e_)); n_ = piece(sol(7), [5], Def('f', e_), Eq('x', [xv_]), Val('f', fn(e_), xv_, 3), Is(X_ ** 2, 1), Ineq('y', rg_)); piece(trap(7), [], Lit('f(0)'))
ok('practice 7: the vertex is (2, 5), the parabola opens downward, and the range ends at 5', (xv_, yv_, up_) == (2, 5, False) and rg_ == below(5, True) and n_ == [yv_]
   and sides_of(fo(sol(7))[1])[1] == r'-\dfrac{8}{2 \cdot (-2)}' and sides_of(fo(sol(7))[2])[1] == r'-2 \cdot 2^2 + 8 \cdot 2 - 3', (xv_, yv_, up_))
choices('practice 7', q, r_ineq('y'), eq_plain, rg_, {'B': below(xv_, True), 'C': above(yv_, True), 'A': below(e_.subs(X_, 0), True)})
says('practice 7', q['stem'], 'What is the range of the function'); says('practice 7', q['sol'], 'is negative, so the parabola opens downward and $5$ is the greatest output')
says('practice 7 trap', q['trap'], 'Choice B uses the $x$-coordinate of the vertex', 'Choice C has the direction for a parabola that opens upward', 'choice A uses the constant term, which is $f(0)$'); named('practice 7', q['trap'], q)

# practice 8: the inverse of a function
q = G[7]; e_ = (2 * X_ + 7) / 3; inv_ = inverse_of(e_)
piece(stem(8), [], Def('f', e_), Lit('f^{-1}(x)')); piece(sol(8), [], Def('f', e_), Holds(y=e_), Holds(y=inv_), Holds(y=inv_), Holds(y=inv_), Holds(y=inv_), Def('f^{-1}', inv_)); n_ = piece(trap(8), [3, 7, 2, 7], Lit('f(x)'), Lit('f(x)'))
ok('practice 8: the inverse is (3x - 7)/2: multiply by 3, subtract 7, divide by 2', sp.simplify(inv_ - (X_ * n_[0] - n_[1]) / n_[2]) == 0 and n_[3] == n_[1]
   and [sides_of(f) for f in fo(sol(8))[1:6]] == [['y', r'\dfrac{2x + 7}{3}'], ['x', r'\dfrac{2y + 7}{3}'], ['3x', '2y + 7'], ['2y', '3x - 7'], ['y', r'\dfrac{3x - 7}{2}']])
choices('practice 8', q, r_expr, eqv, inv_, {'A': (3 * X_ + 7) / 2, 'D': 1 / e_, 'B': (2 * X_ - 7) / 3})
says('practice 8', q['stem'], 'which of the following is $f^{-1}(x)$?')
says('practice 8 trap', q['trap'], 'multiply by $3$, subtract $7$, divide by $2$', 'Choice A adds the $7$ in place of subtracting it', 'Choice D is the reciprocal of $f(x)$', 'choice B only changes one sign in $f(x)$'); named('practice 8', q['trap'], q)

# practice 9: end behavior
q = G[8]; p_ = -2 * X_ ** 3 + 5 * X_ ** 2 - 4
piece(stem(9), [], Holds(y=p_)); n_ = piece(sol(9), [3, -2], Holds(y=p_), Is(lead(p_), 1)); piece(trap(9), [])
ok('practice 9: the degree is 3 and the leading coefficient is -2', n_ == [degree(p_), sp.LC(p_, X_)] and side_text(stem(9), 0, 1) == '-2x^3 + 5x^2 - 4')
choices('practice 9', q, r_ends, eq_plain, ends(p_), {'C': ends(-p_), 'A': ends(X_ ** 2), 'D': ends(-X_ ** 2)})
says('practice 9', q['stem'], 'Which of the following describes the end behavior of the graph of')
says('practice 9', q['sol'], 'is odd, so the two ends point opposite ways', 'is negative, so the graph %s to the right and %s to the left' % (ends(p_)[1], ends(p_)[0]))
says('practice 9 trap', q['trap'], 'Choice C is the end behavior for a positive leading coefficient', 'Choices A and D describe polynomials of even degree'); named('practice 9', q['trap'], q)

# practice 10: the asymptotes of a rational function
q = G[9]; r_ = (4 * X_ + 3) / (2 * X_ - 6); va_, ha_, holes_ = asym(r_)
piece(stem(10), [], Holds(y=r_)); n_ = piece(sol(10), [0, 1], Holds(y=r_), Eq('x', va_), Eq('x', va_), Eq('x', va_), Eq('y', [ha_])); n2_ = piece(trap(10), [4, 2])
ok('practice 10: the vertical asymptote is x = 3 and the horizontal asymptote is y = 4/2 = 2', (va_, ha_, holes_) == ([3], 2, []) and n_ == [0, degree(4 * X_ + 3)] and degree(2 * X_ - 6) == 1 and (4 * X_ + 3).subs(X_, 3) != 0
   and side_text(sol(10), 1, 0) == '2x - 6' and sides_of(fo(sol(10))[4]) == ['y', r'\dfrac{4}{2}', '2'] and n2_ == [4, 2])
choices('practice 10', q, r_xy, eq_pair, (va_[0], ha_), {'B': (-va_[0], ha_), 'D': (va_[0], n2_[0]), 'C': (ha_, va_[0])})
says('practice 10', q['stem'], 'Which of the following are the asymptotes of the graph of'); says('practice 10', q['sol'], 'and the numerator is not $0$ there, so the vertical asymptote is $x = 3$', 'both degrees are $1$')
says('practice 10 trap', q['trap'], 'Choice B has the wrong sign for the zero of the denominator', 'Choice D uses $4$ without dividing by $2$', 'choice C trades the two asymptotes'); named('practice 10', q['trap'], q)

# challenge 1: a shifted parabola in standard form
q = C[0]; e_ = X_ ** 2 - 6 * X_ + 5; n_ = piece(stem(1, True), [2, 3], Holds(y=e_)); new_ = shift(e_, -n_[0], n_[1]); xv_, yv_, up_ = vertex(e_)
n2_ = piece(sol(1, True), [2, 3], Holds(y=e_), Eq('x', [xv_]), Eq('y', [yv_]), pt(xv_, yv_), Is(sp.Tuple(*vertex(new_)[:2]), 2), Holds(y=new_)); n3_ = piece(trap(1, True), [1, 2, 3], Is(X_ ** 2, 1))
ok('challenge 1: the vertex (3, -4) moves left 2 and up 3 to (1, -1), and the new equation is x^2 - 2x', (xv_, yv_) == (3, -4) and vertex(new_)[:2] == (1, -1) and sp.expand(new_ - (X_ ** 2 - 2 * X_)) == 0 and n_ == n2_ == [2, 3]
   and sides_of(fo(sol(1, True))[1])[1] == r'-\dfrac{-6}{2 \cdot 1}' and sides_of(fo(sol(1, True))[2])[1] == r'3^2 - 6 \cdot 3 + 5' and sides_of(fo(sol(1, True))[4])[0] == '(3 - 2, -4 + 3)'
   and sides_of(fo(sol(1, True))[5]) == ['y', '(x - 1)^2 - 1', 'x^2 - 2x + 1 - 1', 'x^2 - 2x'] and n3_ == [sp.LC(sp.expand(new_), X_), 2, 3])
choices('challenge 1', q, r_curve, eqv, new_, {'A': shift(e_, n_[0], n_[1]), 'D': shift(e_, -n_[0], -n_[1]), 'B': shift(e_, 0, n_[1])})
says('challenge 1', q['stem'], 'is moved left $2$ units and up $3$ units. Which of the following is an equation of the new graph?'); says('challenge 1', q['sol'], 'moved left $2$ units and up $3$ units', 'The vertex is $(3, -4)$')
says('challenge 1 trap', q['trap'], 'so the coefficient of $x^2$ stays $1$', 'Choice A moves the graph right $2$ units', 'Choice D moves it down $3$ units', 'choice B leaves out the move to the left'); named('challenge 1', q['trap'], q)

# challenge 2: a piecewise function whose pieces meet
q = C[1]; rows_ = [(2 * X_ + K_, below(3)), (X_ ** 2 - 4, above(3, True))]; h3_ = rows_[1][0].subs(X_, 3); k0_ = one(sp.solve(rows_[0][0].subs(X_, 3) - h3_, K_))
piece(stem(2, True), [], Cases('f', rows_), Eq('x', [3]))
n_ = piece(sol(2, True), [3, 3], Def('f', rows_[0][0]), Ineq('x', rows_[0][1]), Def('f', rows_[1][0]), Ineq('x', rows_[1][1]), Is(h3_, 2), Eq('k', [k0_]), Eq('k', [k0_]), Eq('k', [k0_]))
n2_ = piece(trap(2, True), [-4, 5], Is(6 + K_, 1))
ok('challenge 2: the second piece is at the height 5 at 3, so 6 + k = 5 and k is -1', h3_ == 5 and k0_ == -1 and n_ == [3, 3] and fo(sol(2, True))[4:] == ['3^2 - 4 = 5', r'2 \cdot 3 + k = 5', '6 + k = 5', 'k = -1'] and n2_ == [-4, h3_]
   and rows_[0][0].subs({X_: 3, K_: k0_}) == h3_)
choices('challenge 2', q, r_expr, eqv, k0_, {'D': h3_, 'C': -k0_, 'A': one(sp.solve(6 + K_ - n2_[0], K_))})
says('challenge 2', q['stem'], 'where $k$ is a constant. For what value of $k$ do the two pieces of the graph meet at $x = 3$?')
says('challenge 2 trap', q['trap'], 'Choice D is that shared value, not $k$', 'Choice C has the wrong sign', 'choice A sets $6 + k$ equal to $-4$ in place of $5$'); named('challenge 2', q['trap'], q)

# challenge 3: the domain and the range of a flight
q = C[2]; ht_ = -16 * T_ ** 2 + 48 * T_; land_ = sorted(sp.solve(ht_, T_)); tv_ = one(sp.solve(sp.diff(ht_, T_), T_)); top_ = ht_.subs(T_, tv_)
piece(stem(3, True), [], Holds(h=ht_))
piece(sol(3, True), [], Holds(h=ht_), Eq('t', land_), Eq('t', land_), Eq('t', land_[:1]), Eq('t', land_[1:]), Eq('t', land_[:1]), Eq('t', land_[1:]), Eq('t', [tv_]), Eq('h', [top_]), Ineq('t', sp.Interval(*land_)), Ineq('h', sp.Interval(0, top_)))
n_ = piece(trap(3, True), [48])
ok('challenge 3: the ball is in the air from 0 to 3 seconds, and its greatest height, at 1.5 seconds, is 36 feet', land_ == [0, 3] and tv_ == R(3, 2) == sum(land_) / 2 and top_ == 36 and n_ == [sp.expand(ht_).coeff(T_, 1)]
   and fo(sol(3, True))[1:3] == ['-16t^2 + 48t = 0', '-16t(t - 3) = 0'] and sides_of(fo(sol(3, True))[8])[1] == r'-16 \cdot 1.5^2 + 48 \cdot 1.5' and sp.diff(ht_, T_, 2) < 0, (land_, tv_, top_))
choices('challenge 3', q, r_dom_range, eq_plain, (sp.Interval(*land_), sp.Interval(0, top_)), {'B': (sp.Interval(0, tv_), sp.Interval(0, top_)), 'C': (sp.Interval(*land_), sp.Interval(0, n_[0])),
        'D': (sp.Interval(0, top_), sp.Interval(*land_))})
says('challenge 3', q['stem'], 'A ball is thrown upward from the ground. Until it lands, its height in feet after $t$ seconds is', 'gives the domain and the range of this function for the flight of the ball')
says('challenge 3', q['sol'], 'the vertex is halfway between the zeros, at $t = 1.5$', r'the times are $0 \leq t \leq 3$, and the heights are $0 \leq h \leq 36$')
says('challenge 3 trap', q['trap'], 'Choice B stops the domain at the time of the greatest height', 'Choice C uses the coefficient $48$ as the greatest height', 'choice D trades the domain and the range'); named('challenge 3', q['trap'], q)

# challenge 4: a function applied twice, from a graph
q = C[3]; g_ = PL(B.C4['pts']); in_ = g_(1); v_ = g_(in_)
ok('challenge 4: the graph runs through (-4, -3), (0, 5), (4, -3) and (6, -2), and the question shows its figure', g_.pts == [(-4, -3), (0, 5), (4, -3), (6, -2)] and q.get('fig') == 'c4', g_.pts)
piece(stem(4, True), [], Lit('y = f(x)'), Is(v_, 1, {'f': g_}))
piece(sol(4, True), [], Lit('y = f(x)'), Eq('x', [1]), pt(1, in_), Val('f', g_, 1, 2), Is(v_, 2, {'f': g_}), Eq('x', [in_]), pt(in_, v_), Val('f', g_, in_, 2)); piece(trap(4, True), [], Lit('f(1)'), Lit('f(1)'))
ok('challenge 4: f(1) is 3 and f(3) is -1', (in_, v_) == (3, -1) and fo(stem(4, True))[1] == 'f(f(1))' and fo(sol(4, True))[4] == 'f(f(1)) = f(%s)' % in_)
choices('challenge 4', q, r_expr, eqv, v_, {'C': in_, 'D': in_ * in_, 'B': -v_})
says('challenge 4', q['stem'], 'is shown above. What is the value of $f(f(1))$?')
says('challenge 4 trap', q['trap'], 'Choice C stops at $f(1)$', 'Choice D multiplies $f(1)$ by itself', 'choice B has the wrong sign'); named('challenge 4', q['trap'], q)

# challenge 5: one value of an inverse
q = C[4]; e_ = (2 * X_ + 6) / (X_ - 1); s_ = rsolve(e_ - 4); bad_ = rsolve((2 * X_ + 6) - (4 * X_ - 1))
piece(stem(5, True), [], Def('f', e_), Lit('f^{-1}(4)'))
n_ = piece(sol(5, True), [4], Def('f', e_), Eq('x', s_), Is(X_ - 1, 1), Eq('x', s_), Eq('x', s_), Eq('x', s_), Eq('x', s_), Val('f^{-1}', inv_at(e_), 4, 2), Val('f', fn(e_), s_[0], 3))
n2_ = piece(trap(5, True), [4, 4], Lit('f^{-1}(4)'), FnEq('f', 4), Lit('f(4)'), Eq('x', bad_))
ok('challenge 5: the input whose output is 4 is 5', s_ == [5] and n_ == [4] and n2_ == [4, 4] and fo(sol(5, True))[1] == r'\dfrac{2x + 6}{x - 1} = 4' and fo(sol(5, True))[3:6] == ['2x + 6 = 4(x - 1)', '2x + 6 = 4x - 4', '10 = 2x']
   and sides_of(fo(sol(5, True))[8])[1] == r'\dfrac{2 \cdot 5 + 6}{5 - 1}' and fo(trap(5, True))[3] == '2x + 6 = 4x - 1')
choices('challenge 5', q, r_expr, eqv, s_[0], {'C': e_.subs(X_, 4), 'A': 1 / e_.subs(X_, 4), 'B': bad_[0]})
says('challenge 5', q['stem'], 'what is the value of $f^{-1}(4)$?'); says('challenge 5', q['sol'], 'Multiply both sides by $x - 1$')
says('challenge 5 trap', q['trap'], 'Choice C is $f(4)$, and choice A is its reciprocal', 'Choice B multiplies only the $x$ by $4$, which gives $2x + 6 = 4x - 1$'); named('challenge 5', q['trap'], q)

# challenge 6: a rational function from its features
q = C[5]; n_ = piece(stem(6, True), [-1], Eq('x', [2]), Eq('y', [3])); r_ = (3 * X_ + 3) / (X_ - 2)
n2_ = piece(sol(6, True), [-1, 0, 2, 0, -1, 3], Eq('x', [2]), Eq('y', [3]), Is(X_ - 2, 1), Is(X_ + 1, 1), Is(3 * X_ + 3, 2), Holds(y=r_)); n3_ = piece(trap(6, True), [-2, 1], Eq('y', [R(1, 3)]))
got_ = choices('challenge 6', q, r_curve, eqv, r_, {'A': (3 * X_ + 3) / (X_ + 2), 'B': (3 * X_ - 3) / (X_ - 2), 'D': (X_ + 1) / (3 * X_ - 6)})
feats_ = [(asym(o), zeros(o)) for o in got_]
ok('challenge 6: only the keyed choice has the vertical asymptote x = 2, the horizontal asymptote y = 3 and the x-intercept -1', [f == (([2], 3, []), [-1]) for f in feats_] == [k == q['correct'] for k in range(4)] and n_ == [-1]
   and n2_ == [-1, 0, 2, 0, -1, 3] and fo(sol(6, True))[4] == '3(x + 1) = 3x + 3', feats_)
ok('challenge 6 trap: choice A has its vertical asymptote at -2, choice B crosses the x-axis at 1, and choice D has the horizontal asymptote y = 1/3', feats_[0][0][0] == [n3_[0]] and feats_[1][1] == [n3_[1]] and feats_[3][0][1] == R(1, 3), feats_)
says('challenge 6', q['stem'], 'has the vertical asymptote $x = 2$ and the horizontal asymptote $y = 3$, and it crosses the $x$-axis at $-1$', 'Which of the following could be an equation of the graph?')
says('challenge 6', q['sol'], 'the denominator is $0$ at $2$, so it can be $x - 2$', 'the numerator is $0$ at $-1$, so it has the factor $x + 1$', 'the ratio of the leading coefficients is $3$')
says('challenge 6 trap', q['trap'], 'Choice A has its vertical asymptote at $-2$', 'Choice B crosses the $x$-axis at $1$', r'choice D has the horizontal asymptote $y = \dfrac{1}{3}$'); named('challenge 6', q['trap'], q)
ok('practice and challenge: the figures of practice 1, practice 6 and challenge 4, and no other', [q.get('fig') for q in G] == ['p1', None, None, None, None, 'p6', None, None, None, None] and [q.get('fig') for q in C] == [None, None, None, 'c4', None, None])

# exit 1: the boundary of a piecewise function
q = E[0]; rows_ = [(X_ - 4, below(6, True)), (2 * X_, above(6))]; f_ = PW(rows_); other_ = rows_[1][0].subs(X_, 6)
piece('exit 1 q', [], Cases('f', rows_), Lit('f(6)')); n_ = piece('exit 1 exp', [6, 12, 14, -2], Ineq('x', rows_[0][1]), Val('f', f_, 6, 3), Ineq('x', rows_[1][1]))
ok('exit 1: 6 uses the first formula, which gives 2; the second formula would give 12, both together 14, and 4 - 6 is -2', f_.line(6) == 0 and f_(6) == 2 and n_ == [6, other_, f_(6) + other_, 4 - 6] and side_text('exit 1 exp', 1, 1) == '6 - 4')
choices('exit 1', q, r_expr, eqv, f_(6), {'C': n_[1], 'D': n_[2], 'A': n_[3]})
says('exit 1', q['q'], 'what is the value of $f(6)$?')
says('exit 1', q['exp'], r'The condition $x \leq 6$ includes $6$', r'The value $12$ comes from the second formula, which applies only when $x \gt 6$', 'The value $14$ adds the results of both formulas, and $-2$ subtracts in the wrong order')

# exit 2: a shift, applied to a point
q = E[1]; p_ = (2, -5); new_ = FF(X_ + 3) + 4; im_ = image(p_, new_)
piece('exit 2 q', [], pt(*p_), Lit('y = f(x)'), Holds(y=new_)); n_ = piece('exit 2 exp', [3, 3, 4, 4], Is(im_, 2))
ok('exit 2: left 3 and up 4, so (2, -5) goes to (-1, -1)', moved(new_) == sp.Tuple(X_ - 3, Y_ + 4) and n_ == [3, 3, 4, 4] and im_ == sp.Tuple(-1, -1) and side_text('exit 2 exp', 0, 0) == '(2 - 3, -5 + 4)')
choices('exit 2', q, r_expr, eqv, im_, {'A': image(p_, FF(X_ - 3) + 4), 'B': image(p_, FF(X_ + 3) - 4), 'D': image(p_, FF(X_ - 3) - 4)})
says('exit 2', q['q'], 'Which point must be on the graph of')
says('exit 2', q['exp'], 'Adding $3$ to $x$ inside the function moves the graph left $3$ units, and adding $4$ outside moves it up $4$ units', 'The first choice moves the point right, the second moves it down, and the last does both')

# exit 3: the domain of a rational function
q = E[2]; e_ = (X_ + 1) / (X_ - 8); out_ = left_out(e_); z_ = zeros(X_ + 1)
piece('exit 3 q', [], Def('f', e_)); n_ = piece('exit 3 exp', [0, 8, -1, 0, -8], Eq('x', out_))
ok('exit 3: 8 is the one number that is not in the domain; -1 is the zero of the numerator', out_ == [8] and z_ == [-1] and n_ == [0, out_[0], z_[0], 0, -out_[0]])
choices('exit 3', q, r_except, eq_plain, sp.FiniteSet(*out_), {'B': sp.FiniteSet(*z_), 'C': sp.FiniteSet(-out_[0]), 'D': sp.FiniteSet(z_[0], out_[0])})
says('exit 3', q['q'], 'What is the domain of'); says('exit 3', q['exp'], 'so $8$ is the one number that is not in the domain', 'The value $-1$ makes the numerator $0$, which is allowed, and $-8$ has the wrong sign')

# ───────────────────────── key words: the wording that carries the mathematics ─────────────────────────
# The checks above recompute numbers and formulas. A sentence such as "a number added to x moves the graph left" has
# little to recompute, so it is also read: for every piece of the sheet, the words that carry the mathematics
# (directions, names of the parts of a graph or a formula, operations, "not", "same", "both", "and", "or" and the like)
# and the formulas with a letter and no equals sign are listed in order, and the list must be the one in the table below.
# The table was read line by line against the mathematics when it was written; it is a record of that reading, not a computation.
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
for n_, nm_ in enumerate(RULE_NAMES, 1):
    READ_PIECES['rule %d name' % n_] = nm_
for k_, nm_ in enumerate(re.findall(r'Common mistake \d+</span><span class="ctitle">(.*?)</span>', RU), 1):
    READ_PIECES['mistake %d name' % k_] = nm_

KEYWORD = (r'[xy]-ax[ie]s|[xy]-coordinates?|[xy]-intercepts?|square roots?|less than|greater than|more than|at least|at most|vertex form|real numbers?|mirror images?|'
           r'left|right|up|down|above|below|upward|downward|over|across|toward|away|inside|outside|opposite|horizontal|vertical|higher|lower|highest|lowest|maximum|minimum|greatest|least|greater|'
           r'rises?|falls?|rising|falling|increasing|decreasing|positive|negative|far|large|steeper|closer|'
           r'inputs?|outputs?|domain|range|inverse|reciprocal|zeros?|vertex|corner|intercepts?|asymptotes?|holes?|degrees?|numerators?|denominators?|coefficients?|leading|terms?|factors?|exponent|powers?|'
           r'polynomials?|quadratic|rational|piecewise|parabolas?|lines?|formulas?|conditions?|boundary|endpoints?|ends?|branch(?:es)?|pieces?|turning|shape|'
           r'adds?|added|adding|subtracts?|subtracted|subtracting|multipl(?:y|ies|ied|ying)|divid(?:e|es|ed|ing)|squared?|swaps?|trades?|replac(?:e|es|ed|ing)|flips?|flipped|flipping|stretch(?:es|ed)?|pressed|'
           r'moved?|moves|moving|shifts?|reflected|simplif(?:y|ied)|cancels?|undoes|undo|reverses|crosses|crossings?|touches|meets?|opens|starts?|stops|reach(?:es)?|contains?|'
           r'same|different|equal|not|no|never|cannot|both|only|each|every|all|one|two|three|four|once|twice|other|another|neither|either|none|except|first|second|third|last|even|odd|'
           r'open|filled|included|includes?|circles?|dashed|solid|straight|sign|signs|changes?|stays?|keeps?|leaves?|wrong|alone|itself|top|bottom|ratios?|products?|sums?|differences?|quotients?|'
           r'and|or|before|after|then|between|from|to|at|'
           r'time|times|seconds|feet|height|heights|hours?|dollars|cost|gigabytes?|month|ground|ball|lands|thrown|rate|price')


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

# The key words of every piece of text, as they were read against the mathematics on 2026-12-11.
# This table is a record of that reading, not a computation: print a fresh one with --keywords, reread it, and paste it here.
READ = {
    'rules intro': 'at to and and and and domain and range and and piecewise three inverse end polynomial and asymptotes rational start then to and start up to after',
    'rule 1': 'every input output at each x-coordinate input and y-coordinate output [f(x)] to [f(3)] to x-axis move straight up or down to and y-coordinate to every at height and x-coordinates more than one intercepts y-intercept [f(0)] x-intercepts zeros positive and negative [f(x)] positive above x-axis and negative below increasing and decreasing increasing rises from left to right and decreasing falls maximum and minimum maximum y-coordinate highest and minimum y-coordinate lowest vertical line no vertical line meets more than once',
    'rule 1 ex A': 'above at same and',
    'rule 1 ex B': 'same three and at height at three [x]',
    'rule 1 ex C': 'crosses x-axis at and zeros [f] y-intercept',
    'rule 1 ex D': 'above x-axis between and and to right [f(x)] positive [-3\\ltx\\lt1] and [5\\ltx\\leq6]',
    'rule 1 ex E': 'increasing [-4\\ltx\\lt-1] and [3\\ltx\\lt6] and decreasing [-1\\ltx\\lt3]',
    'rule 1 ex F': 'highest and lowest maximum [f] and minimum',
    'rule 1 note': '[f(3)] input and output output and inputs one',
    'rule 2': 'and range domain inputs and range outputs domain far reaches left and right and range far reaches down and up from domain x-axis and range y-axis endpoints filled circle and open circle not denominator [x] denominator not domain square root square root cannot negative and square root itself never negative quadratic range quadratic starts or ends at y-coordinate vertex domain to inputs time not negative',
    'rule 2 ex A': 'above reaches from to filled circle at and open circle at not domain [-1\\leqx\\lt4]',
    'rule 2 ex B': 'same lowest and rises toward open circle at height range [-3\\leqy\\lt6]',
    'rule 2 ex C': 'denominator domain every real number except',
    'rule 2 ex D': 'at least [x+4\\geq0] domain [x\\geq-4] square root never negative range [y\\geq0]',
    'rule 2 ex E': 'domain every real number vertex at and parabola opens upward range [y\\geq2]',
    'rule 2 ex F': 'denominator or domain every real number except and',
    'rule 2 note': 'domain [x] and range [y] from left to right domain and from bottom to top range',
    'rule 3': 'adding to moves shape added outside moves up or down and added to [x] inside moves left or right up and down positive [k] moved up [k] and moved down [k] right and left positive [h] moved right [h] and moved left [h] inside opposite added to [x] moves left and subtracted from [x] moves right inside to moving right [h] and up [k] each [(x,y)] to [(x+h,y+k)] vertex form moved right [h] and up [k] vertex [(h,k)] shape corner at [(h,k)]',
    'rule 3 ex A': 'above dashed and solid solid dashed moved right and down corner at',
    'rule 3 ex B': 'moved up vertex',
    'rule 3 ex C': 'moved left [x+5] [x] vertex',
    'rule 3 ex D': 'moved right and up contains',
    'rule 3 ex E': 'starts at moved right and up starts at',
    'rule 3 ex F': 'moved left and down and vertex',
    'rule 3 ex G': 'move line right replace [x] [x-3]',
    'rule 3 note': 'to shift lowest at to left',
    'rule 4': 'and multiplying changes shape negative sign flips over and factor other stretches or over x-axis flips over x-axis each [(x,y)] to [(x,-y)] over y-axis flips over y-axis each [(x,y)] to [(-x,y)] vertical stretch multiplies each y-coordinate [a] [a] greater than stretched away from x-axis [a] between and pressed toward x-axis stays vertical stretch and flip over x-axis leave x-intercepts vertex form vertex at [(h,k)] opens upward [a] positive and downward [a] negative even and odd even every [x] and mirror image y-axis odd every [x]',
    'rule 4 ex A': 'above dashed and solid each dashed flipped over x-axis vertex to',
    'rule 4 ex B': 'contains and contains',
    'rule 4 ex C': 'contains and contains',
    'rule 4 ex D': 'flipped over x-axis stretched factor and then moved right and up vertex and opens downward',
    'rule 4 ex E': 'zeros and same zeros crosses x-axis at same two',
    'rule 4 ex F': 'replacing [x] [-x] [f(x)] even and mirror image y-axis',
    'rule 4 note': 'negative sign outside changes outputs flips over x-axis negative sign [x] inside changes inputs flips over y-axis',
    'rule 5': 'piecewise different formulas different domain to first condition input and then only formula line condition input and formula line boundary line includes boundary signs and include and signs and not each formula only over domain filled circle endpoint included and open circle one not to each formula and keep only condition same line rate price or rate changes after piecewise [|x|] piecewise [x] [x\\geq0] and [-x] [x\\lt0]',
    'rule 5 ex A': 'above first formula',
    'rule 5 ex B': 'same [f(1)] second formula condition [x\\geq1] includes filled circle at and open circle at',
    'rule 5 ex C': 'same each formula first [x\\lt1] second [x\\geq1] both',
    'rule 5 ex D': 'inputs and first formula and input second and',
    'rule 5 ex E': 'each formula first or and only [x\\leq0] second [x\\gt0] and',
    'rule 5 ex F': 'each first hours and each hour after hours cost dollars three hours at first rate and two hours at second',
    'rule 5 note': 'only one formula to each input not both formulas and add',
    'rule 6': 'inverse undoes [f] [a] to [b] then inverse [f] [f^{-1}] [b] to [a] then to swap [x] and [y] and [y] one to [f^{-1}(7)] formula inverse not and [f^{-1}] [f] reflected across line each [(a,b)] to [(b,a)] domain and range domain [f^{-1}] range [f] and range [f^{-1}] domain [f] [f^{-1}(x)] not [\\dfrac{1}{f(x)}] not exponent',
    'rule 6 ex A': 'and swap then inverse',
    'rule 6 ex B': 'above and inverse [f] and [f^{-1}] two mirror images across dashed line',
    'rule 6 ex C': 'inverse [f]',
    'rule 6 ex D': 'and then input output',
    'rule 6 ex E': '[g^{-1}(28)] then and',
    'rule 6 ex F': 'domain [x\\geq0] inverse domain inputs and output and no inverse',
    'rule 6 note': 'inverse reverses opposite multiplies and then subtracts inverse adds and then divides',
    'rule 7': 'polynomials end to [y] [x] moves far to right or far to left polynomial term highest power [x] leading term term highest power [x] exponent degree and coefficient leading coefficient even degree both ends same up leading coefficient positive and down negative odd degree ends opposite leading coefficient positive falls to left and rises to right negative rises to left and falls to right product to leading term product multiply leading terms factors zeros and polynomial degree [n] at most [n] zeros and at most [n-1] turning crossing and crosses x-axis at zero from factor to first power at zero from squared factor touches and',
    'rule 7 ex A': 'above leading term [\\dfrac{1}{4}x^3] degree odd and leading coefficient positive falls to left and rises to right zeros and',
    'rule 7 ex B': 'leading term [-2x^4] degree even and leading coefficient negative both ends down',
    'rule 7 ex C': 'leading term [-x^5] last degree odd and leading coefficient negative rises to left and falls to right',
    'rule 7 ex D': 'leading term falls to left and rises to right',
    'rule 7 ex E': 'polynomial zeros and touches x-axis at and factor squared and crosses x-axis at',
    'rule 7 ex F': 'polynomial both ends up and three turning degree even and at least polynomial degree [n] at most [n-1] turning',
    'rule 7 note': 'large [x] leading term every other term at term [x^3] and term [9x] only',
    'rule 8': 'rational asymptote line closer and closer to rational polynomial top and polynomial bottom vertical and horizontal asymptotes vertical simplify first vertical asymptote at each [x] simplified denominator hole factor cancels leaves hole at [x] not asymptote same degree numerator and denominator same degree horizontal asymptote line [c] ratio two leading coefficients top degree numerator less than degree denominator horizontal asymptote top degree numerator greater than degree denominator no horizontal asymptote vertical asymptote and horizontal asymptote',
    'rule 8 ex A': 'above vertical asymptote dashed line denominator and horizontal asymptote dashed line',
    'rule 8 ex B': 'vertical asymptote numerator and denominator both degree horizontal asymptote',
    'rule 8 ex C': 'denominator at and at two vertical asymptotes degree numerator less than degree denominator horizontal asymptote',
    'rule 8 ex D': '[x] not line hole at and no vertical asymptote',
    'rule 8 ex E': 'horizontal asymptote denominator at and at and no factor cancels vertical asymptotes',
    'rule 8 ex F': 'degree numerator greater than degree denominator no horizontal asymptote vertical asymptote',
    'rule 8 note': 'to horizontal asymptote large [x]',
    'mistake 1': 'output input and then input output',
    'mistake 2': 'range domain domain [x\\geq3] and range [y\\geq0] domain from and range from outputs',
    'mistake 3': 'wrong moved left not right vertex [x+2]',
    'mistake 4': 'over wrong contains not negative sign outside changes y-coordinate',
    'mistake 5': 'wrong formula at boundary [f(2)] not condition [x\\geq2] includes',
    'mistake 6': 'inverse reciprocal inverse not [\\dfrac{1}{x+6}] inverse undoes subtracts [f] adds',
    'mistake 7': 'first term leading term leading term [-x^3] not rises to left and falls to right',
    'mistake 8': 'hole asymptote [x] not one vertical asymptote at hole not asymptote',
    'step 1 rule': 'output [f(a)] y-coordinate at',
    'step 1 say': 'one at time horizontal line at height and every meets',
    'step 1 prob': 'above [g(0)+g(4)]',
    'step 1 sol': 'from to [g(0)] crosses y-axis at [g(4)] at add horizontal line at height meets at at and at three',
    'step 1 trap': 'one after only horizontal line meet more than once',
    'step 1 quick check q': 'minimum [g]',
    'step 1 quick check exp': 'lowest minimum',
    'step 2 rule': 'denominator cannot and square root cannot negative',
    'step 2 say': 'two domain denominator and square root condition each one and then',
    'step 2 prob': 'domain',
    'step 2 sol': 'square root [x+3\\geq0] [x\\geq-3] denominator [x-2] cannot [x] cannot domain every [x\\geq-3] except',
    'step 2 trap': 'at [x\\geq-3] condition denominator not domain',
    'step 2 quick check q': 'range [y\\geqk] [k]',
    'step 2 quick check exp': 'vertex at parabola opens upward range [y\\geq-3]',
    'step 3 rule': 'moving right [h] and up [k] each [(x,y)] to [(x+h,y+k)]',
    'step 3 say': 'change inside and change outside inside change moves left or right opposite to sign',
    'step 3 prob': 'lowest lowest',
    'step 3 sol': 'lowest and inside adding to [x] moves left outside subtracting moves down move',
    'step 3 trap': 'moving right adding to [x] inside moves to left',
    'step 3 quick check q': 'vertex parabola x-coordinate',
    'step 3 quick check exp': 'parabola moved right and up vertex',
    'step 4 rule': 'multiplies each y-coordinate [a]',
    'step 4 say': 'change outside or inside change outside y-coordinates and change inside x-coordinates',
    'step 4 prob': 'and three',
    'step 4 sol': 'and and changes outside each y-coordinate multiplied and each x-coordinate stays same multiply and and',
    'step 4 trap': 'multiplying x-coordinates and factor outside changes only outputs',
    'step 4 quick check q': 'contains [(a,-8)] [a]',
    'step 4 quick check exp': 'replacing [x] [-x] flips over y-axis to',
    'step 5 rule': 'condition input and formula line',
    'step 5 say': 'condition before at boundary line sign includes',
    'step 5 prob': '[f(-2)+f(3)]',
    'step 5 sol': '[x\\lt3] and [x\\geq3] [f(-2)] [f(3)] condition [x\\geq3] includes add first formula or only [x\\lt3] second formula [x\\geq3] and',
    'step 5 trap': '[x^2-1] [f(3)] condition [x\\lt3] not include second formula',
    'step 5 quick check q': '[g(1)]',
    'step 5 quick check exp': 'condition [x\\leq1] includes',
    'step 6 rule': 'swap [x] and [y] and [y]',
    'step 6 say': 'swap two first then undo each one at time [y] alone',
    'step 6 prob': '[f^{-1}(x)] [f^{-1}(2)]',
    'step 6 sol': '[y] and swap [y] and inverse',
    'step 6 trap': '[\\dfrac{5}{3x-2}] reciprocal [f(x)] inverse undoes and reciprocal not',
    'step 6 quick check q': '[f^{-1}(19)]',
    'step 6 quick check exp': '',
    'step 7 rule': 'to leading term product multiply leading terms factors',
    'step 7 say': 'leading term first degree two ends same and sign right end',
    'step 7 prob': 'end zeros',
    'step 7 sol': 'leading term degree and sign degree odd and leading coefficient negative ends rises to left and falls to right zeros each factor at one [x] zeros and',
    'step 7 trap': 'first factor [(x-2)] leading coefficient positive [(2-x)] term [x] [-x]',
    'step 7 quick check q': 'degree polynomial',
    'step 7 quick check exp': 'leading term degree',
    'step 8 rule': 'vertical asymptote from denominator and horizontal asymptote from leading coefficients',
    'step 8 say': 'denominator equal to zero vertical asymptote degrees horizontal asymptote numerator equal to zero x-intercept',
    'step 8 prob': 'asymptotes x-axis',
    'step 8 sol': 'vertical asymptote denominator at and numerator not vertical asymptote horizontal asymptote both degrees horizontal asymptote x-intercept numerator crosses x-axis at',
    'step 8 trap': 'asymptotes and vertical asymptote from denominator [x] horizontal asymptote from leading coefficients [y]',
    'step 8 quick check q': 'horizontal asymptote [c]',
    'step 8 quick check exp': 'degrees same',
    'skill A1 q': 'below [f(-3)]',
    'skill A1 exp': 'at',
    'skill A2 q': '',
    'skill A2 exp': 'horizontal line at height meets three times at at and at',
    'skill A3 q': 'domain [x\\geqk] [k]',
    'skill A3 exp': 'cannot negative [x-9\\geq0] [x\\geq9]',
    'skill A4 q': 'one [x] not domain',
    'skill A4 exp': 'denominator at',
    'skill B1 q': 'vertex parabola x-coordinate',
    'skill B1 exp': 'parabola moved left and down vertex',
    'skill B2 q': 'contains [(7,b)] [b]',
    'skill B2 exp': 'moves right and down to',
    'skill B3 q': 'contains [(-2,c)] [c]',
    'skill B3 exp': 'flipped over x-axis y-coordinate changes sign to',
    'skill B4 q': 'moved left and up',
    'skill B4 exp': 'moving left replaces [x] [x+3] and moving up adds outside moves right',
    'skill C1 q': '[f(-4)]',
    'skill C1 exp': 'first formula',
    'skill C2 q': '[g(3)]',
    'skill C2 exp': 'condition [x\\leq3] includes first formula',
    'skill C3 q': 'two greater',
    'skill C3 exp': 'first formula [x\\leq2] second [x\\gt2] greater',
    'skill C4 q': 'month up to gigabytes each gigabyte over cost dollars month gigabytes',
    'skill C4 exp': 'gigabytes over cost dollars',
    'skill D1 q': '[f^{-1}(10)]',
    'skill D1 exp': '',
    'skill D2 q': 'inverse [c]',
    'skill D2 exp': 'swap to then and',
    'skill D3 q': 'below [f] [f^{-1}(8)] [x] [f(x)]',
    'skill D3 exp': 'output from input',
    'skill D4 q': '[f] [f^{-1}] contains [(8,d)] [d]',
    'skill D4 exp': 'inverse swaps each to',
    'skill E1 q': 'degree polynomial',
    'skill E1 exp': 'highest power [x] term [-x^5] degree',
    'skill E2 q': 'multiplied leading coefficient',
    'skill E2 exp': 'leading term leading coefficient',
    'skill E3 q': 'vertical asymptote [k]',
    'skill E3 exp': 'denominator at and numerator not',
    'skill E4 q': 'horizontal asymptote [k]',
    'skill E4 exp': 'degrees same',
    'practice 1 stem': 'above [f(2)]',
    'practice 1 sol': 'input to x-axis output',
    'practice 1 trap': '[f(2)] y-coordinate at [x] at height minimum and crosses x-axis',
    'practice 2 stem': 'domain',
    'practice 2 sol': 'condition cannot negative [2x-8\\geq0] [2x\\geq8] [x\\geq4]',
    'practice 2 trap': 'at least stops at [2x\\geq8] and not divide wrong sign and domain [\\sqrt{x}] alone',
    'practice 3 stem': 'moved right and down',
    'practice 3 sol': 'moved right and down move right replace [x] [x-4] move down subtract outside vertex right and below',
    'practice 3 trap': 'move to right subtracts from [x] inside and move down subtracts outside moves left moves up and trades two',
    'practice 4 stem': '[f(-3)+f(3)]',
    'practice 4 sol': '[x\\lt0] and [x\\geq0] [f(-3)] [f(3)] add',
    'practice 4 trap': 'each input formula condition first formula both inputs second formula both inputs [f(3)] alone',
    'practice 5 stem': '',
    'practice 5 sol': 'and flip negative sign outside changes y-coordinate from to shift adding outside moves up and',
    'practice 5 trap': 'both changes outside only y-coordinate changes subtracts adding and change sign x-coordinate [f(-x)]',
    'practice 6 stem': 'above [x] [f(x)] negative',
    'practice 6 sol': 'meets x-axis at and below x-axis below only between crossings at and [-4\\ltx\\lt-2]',
    'practice 6 trap': '[f(x)] negative below x-axis falling or rising decreasing increasing and [f(x)] positive',
    'practice 7 stem': 'range',
    'practice 7 sol': 'vertex coefficient [x^2] negative parabola opens downward and greatest output range [y\\leq5]',
    'practice 7 trap': 'range quadratic ends at y-coordinate vertex x-coordinate vertex parabola opens upward and term [f(0)]',
    'practice 8 stem': '[f^{-1}(x)]',
    'practice 8 sol': '[y] and swap [y] and inverse',
    'practice 8 trap': 'inverse undoes each opposite multiply subtract divide adds subtracting reciprocal [f(x)] and only changes one sign [f(x)]',
    'practice 9 stem': 'end',
    'practice 9 sol': 'leading term [-2x^3] degree odd two ends opposite sign leading coefficient negative falls to right and rises to left',
    'practice 9 trap': 'odd degree two ends opposite and sign leading coefficient right end end positive leading coefficient and polynomials even degree',
    'practice 10 stem': 'asymptotes',
    'practice 10 sol': 'vertical asymptote at and numerator not vertical asymptote horizontal asymptote both degrees horizontal asymptote',
    'practice 10 trap': 'vertical asymptote from denominator and horizontal asymptote ratio leading coefficients wrong sign zero denominator dividing and trades two asymptotes',
    'challenge 1 stem': 'moved left and up',
    'challenge 1 sol': 'moved left and up vertex vertex move vertex',
    'challenge 1 trap': 'shift moves vertex and keeps shape coefficient [x^2] stays moves right moves down and leaves move to left',
    'challenge 2 stem': '[k] [k] two pieces meet at',
    'challenge 2 sol': '[x\\lt3] and [x\\geq3] height second piece at first formula equal to height at',
    'challenge 2 trap': 'pieces meet both formulas same at boundary not [k] wrong sign and [6+k] equal to',
    'challenge 3 stem': 'ball thrown upward from ground lands height feet after [t] seconds domain and range ball',
    'challenge 3 sol': 'from ball lands ball lands or from to greatest height vertex between zeros at domain and range times [0\\leqt\\leq3] and heights [0\\leqh\\leq36]',
    'challenge 3 trap': 'domain times and range heights stops domain at time greatest height coefficient greatest height and trades domain and range',
    'challenge 4 stem': 'above [f(f(1))]',
    'challenge 4 sol': 'inside at input output at',
    'challenge 4 trap': 'from inside output first input second stops at [f(1)] multiplies [f(1)] itself and wrong sign',
    'challenge 5 stem': '[f^{-1}(4)]',
    'challenge 5 sol': 'output equal to multiply both [x-1] and',
    'challenge 5 trap': '[f^{-1}(4)] input output [f(4)] and reciprocal multiplies only [x]',
    'challenge 6 stem': 'rational vertical asymptote and horizontal asymptote and crosses x-axis at',
    'challenge 6 sol': 'vertical asymptote horizontal asymptote and x-intercept at vertical asymptote denominator at [x-2] x-intercept numerator at factor [x+1] horizontal asymptote ratio leading coefficients numerator',
    'challenge 6 trap': 'each one vertical asymptote at crosses x-axis at and horizontal asymptote',
    'exit 1 q': '[f(6)]',
    'exit 1 exp': 'condition [x\\leq6] includes from second formula only [x\\gt6] adds both formulas and subtracts wrong',
    'exit 2 q': '',
    'exit 2 exp': 'adding to [x] inside moves left and adding outside moves up first moves right second moves down and last both',
    'exit 3 q': 'domain',
    'exit 3 exp': 'denominator only one not domain numerator and wrong sign',
    'step 1 name': '',
    'step 2 name': 'domain and range',
    'step 3 name': '',
    'step 4 name': 'and',
    'step 5 name': 'piecewise',
    'step 6 name': 'inverse',
    'step 7 name': 'end polynomials',
    'step 8 name': 'asymptotes rational',
    'skill A': 'domain and range',
    'skill B': 'shifts and stretches',
    'skill B4 choices': '',
    'skill C': 'piecewise',
    'skill D': 'inverse',
    'skill E': 'end and asymptotes',
    'practice 1 choices': '',
    'practice 2 choices': '[x\\geq-4] [x\\geq0] [x\\geq8] [x\\geq4]',
    'practice 3 choices': '',
    'practice 4 choices': '',
    'practice 5 choices': '',
    'practice 6 choices': '[-4\\ltx\\lt-2] [-6\\ltx\\lt-3] [-3\\ltx\\lt1] [-2\\ltx\\lt4]',
    'practice 7 choices': '[y\\leq-3] [y\\leq2] [y\\geq5] [y\\leq5]',
    'practice 8 choices': '[\\dfrac{3x+7}{2}] [\\dfrac{2x-7}{3}] [\\dfrac{3x-7}{2}] [\\dfrac{3}{2x+7}]',
    'practice 9 choices': 'rises to left and rises to right rises to left and falls to right falls to left and rises to right falls to left and falls to right',
    'practice 10 choices': 'and and and and',
    'challenge 1 choices': '',
    'challenge 2 choices': '',
    'challenge 3 choices': 'domain [0\\leqt\\leq3] range [0\\leqh\\leq36] domain [0\\leqt\\leq1.5] range [0\\leqh\\leq36] domain [0\\leqt\\leq3] range [0\\leqh\\leq48] domain [0\\leqt\\leq36] range [0\\leqh\\leq3]',
    'challenge 4 choices': '',
    'challenge 5 choices': '',
    'challenge 6 choices': '',
    'exit 1 choices': '',
    'exit 2 choices': '',
    'exit 3 choices': 'every real number except every real number except every real number except every real number except and',
    'figure r_read': 'three straight pieces from up to down to and up to',
    'figure r_dom': 'parabola opens upward starts at filled circle at reaches lowest at and rises to open circle at',
    'figure r_shift': 'two dashed one corner at and solid one same shape corner at',
    'figure r_flip': 'two parabolas dashed one opens upward from vertex at and solid one opens downward from vertex at',
    'figure r_piece': 'two straight pieces left piece rises to open circle at and right piece starts at filled circle at and falls to right',
    'figure r_inv': 'two solid lines mirror images across dashed line steeper line and other line inverse',
    'figure r_end': 'falls to left and rises to right crosses x-axis at at and at',
    'figure r_asym': 'two branches and two dashed lines vertical line and horizontal line each branch closer and closer to both dashed lines',
    'figure s1': 'three straight pieces from down to up to and down to',
    'figure f_a': 'three straight pieces from down to up to and down to',
    'figure p1': 'three straight pieces from up to down to and up to',
    'figure p6': 'three straight pieces from down to up to and down to',
    'figure c4': 'three straight pieces from up to down to and up to',
    'page main_idea': 'each input one output and at each x-coordinate input and y-coordinate output change inside inputs moves or flips left and right change outside outputs moves flips or stretches up and down each to inputs or outputs',
    'page note3': 'no time one',
    'page ask': 'before input or output and change inside or outside then each move',
    'page calc': 'one to domain shift or asymptote',
    'page second_ideas': 'shift parabola not vertex form two pieces meet domain twice inverse inverse formula rational from asymptotes',
    'page shape': 'before from',
    'page next_time': 'or up',
    'rule 1 name': '',
    'rule 2 name': 'domain and range',
    'rule 3 name': '',
    'rule 4 name': 'and',
    'rule 5 name': 'piecewise',
    'rule 6 name': 'inverse',
    'rule 7 name': 'end polynomials',
    'rule 8 name': 'asymptotes rational',
}

for lb_, tx_ in READ_PIECES.items():
    ok('%s: its key words and its formulas with letters are the ones that were read' % lb_, keywords(tx_) == READ.get(lb_), keywords(tx_))
ok('the table of key words has a line for every piece of the sheet, and no other line', list(READ) == list(READ_PIECES), sorted(set(READ) ^ set(READ_PIECES)))

# ───────────────────────── 7. the figures, read back from what is drawn ─────────────────────────
def unminus(t):
    return re.sub(r'<[^>]+>', '', t).replace('−', '-')


def P2(p):
    return sp.Tuple(sp.nsimplify(p[0], rational=True), sp.nsimplify(p[1], rational=True))


# numbers along an axis that are left out because the graph, a dashed line or the label of a marked point would cross them
TICKS_LEFT_OUT = {'r_dom': ([], [-2]), 'r_shift': ([2, 6], [2]), 'r_flip': ([2], [-6, 6]), 'r_piece': ([-4], [4]), 'r_inv': ([-4], [-4]), 'r_asym': ([2], []),
                  'p1': ([], [-2]), 'p6': ([], [4]), 'c4': ([], [4])}
# numbers under a place where the graph crosses the x-axis, moved a few pixels to the side so that the graph does not run through them
TICKS_MOVED = {'p6': {-4: -9, -2: 9}}


def read_plane(name):
    """The coordinate plane of a figure: one pixel scale in both directions, a grid line at every whole number, the two
    axes with their arrowheads and letters, and the numbers along the axes at the places they name. Returns the figure,
    its other labels (text, place), and its drawn lines that are not axes."""
    f = FG[name]; g = f['grid']; u = g['u']; (x0, x1), (y0, y1) = g['x'], g['y']
    X, Y, sc = geo_frame(f)
    ok('figure %s: one unit is %d pixels across and up, so the squares of the grid are square' % (name, u), abs(sc - u) < 1e-3 and f['pad'] == 0 and f['w'] == (x1 - x0) * u + 36
       and f['h'] == (y1 - y0) * u + 36 and not f.get('note') and abs((X(1) - X(0)) - u) < 1e-3 and abs((Y(0) - Y(1)) - u) < 1e-3 and u == 22, (sc, u, f['w'], f['h']))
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
    ok('figure %s: an arrowhead at the positive end of each axis, and no other shape' % name, len(tips_) == 2 and max(tips_[0], key=lambda p: p[0])[1] == 0 and max(tips_[0], key=lambda p: p[0])[0] > ax_[0]['b'][0]
       and max(tips_[1], key=lambda p: p[1])[0] == 0 and max(tips_[1], key=lambda p: p[1])[1] > ax_[1]['b'][1] and len(f['polys']) == len(grid_) + 2, tips_)
    letters_ = [t_ for t_ in f['texts'] if t_['t'] in ('x', 'y') and 'cls' not in t_]
    ok('figure %s: the letter x at the end of the x-axis and the letter y at the top of the y-axis' % name, [t_['t'] for t_ in letters_] == ['x', 'y'] and letters_[0]['at'] == ax_[0]['b'] and letters_[1]['at'] == ax_[1]['b'], letters_)
    xn_, yn_, labels_ = [], [], []
    moved_ = TICKS_MOVED.get(name, {})
    for t_ in f['texts']:
        if t_ in letters_:
            continue
        if t_.get('cls') == 'note':
            v = int(unminus(t_['t'])) if re.fullmatch(r'[−-]?\d+', t_['t']) else None
            if v is not None and t_['at'] == [v, 0] and t_.get('dy') == 13 and 'anc' not in t_ and t_.get('dx', 0) == moved_.get(v, 0):
                xn_.append(v)
            elif v is not None and t_['at'] == [0, v] and t_.get('anc') == 'end' and t_.get('dx') == -6 and 'dy' not in t_:
                yn_.append(v)
            else:
                ok('figure %s: the number %s along an axis is at the place it names' % (name, t_['t']), False, t_)
        else:
            labels_.append(t_)
    out_x, out_y = TICKS_LEFT_OUT.get(name, ([], []))
    ok('figure %s: the numbers along the axes are every 2 units, each at the place it names, apart from %s and %s, which the graph or a label would cross' % (name, out_x, out_y),
       xn_ == [i for i in range(x0, x1 + 1) if i and i % 2 == 0 and i not in out_x] and yn_ == [j for j in range(y0, y1 + 1) if j and j % 2 == 0 and j not in out_y]
       and all(i % 2 == 0 and x0 <= i <= x1 for i in out_x) and all(j % 2 == 0 and y0 <= j <= y1 for j in out_y), (xn_, yn_))
    ok('figure %s: each axis keeps at least two numbers, on both sides of the origin or two on one side, so the scale can be read' % name, len(xn_) >= 2 and len(yn_) >= 2 and all(abs(d_) <= 9 for d_ in moved_.values())
       and all(i in xn_ for i in moved_), (xn_, yn_))
    ok('figure %s: nothing is drawn with the tools of other figures' % name, f['sides'] == [] and f['rights'] == [] and f['ticks'] == [] and not f.get('arcs') and not f.get('semis'))
    ok('figure %s: every filled circle and every open circle is inside the grid' % name, all(x0 <= d_[0] <= x1 and y0 <= d_[1] <= y1 for d_ in f['dots'] + [c_['c'] for c_ in f['circles']]), f['dots'])
    ok('figure %s: every open circle has a radius of 4 pixels' % name, all(abs(c_['r'] * u - 4) < 0.02 for c_ in f['circles']), f['circles'])
    ok('figure %s: a negative number on the figure is written with a minus sign, not a hyphen' % name, all('-' not in re.sub(r'<[^>]+>', '', t_['t']) for key_ in ('texts', 'pts') for t_ in f[key_]))
    marked_ = [P2(d_) for d_ in f['dots']] + [P2(c_['c']) for c_ in f['circles']]
    for nm_, bx0, by0, bx1, by1 in geo_text_boxes(f):                       # a number along an axis must not read as the label of a marked point that is somewhere else
        m_ = re.fullmatch(r'text ([−-]?\d+)', nm_)
        if m_ and any(t_['t'] == m_.group(1) and t_.get('cls') == 'note' for t_ in f['texts']):
            v = int(unminus(m_.group(1)))
            far_ = [d_ for d_ in marked_ if d_ not in (sp.Tuple(v, 0), sp.Tuple(0, v))]
            gap_ = min([math.hypot(max(bx0 - X(d_[0]), 0, X(d_[0]) - bx1), max(by0 - Y(d_[1]), 0, Y(d_[1]) - by1)) for d_ in far_] or [99])
            ok('figure %s: the number %s along an axis is at least 10 pixels from every marked point that it does not name' % (name, nm_[5:]), gap_ >= 10, round(gap_, 1))
    return f, labels_, [s_ for s_ in f['segs'] if s_.get('cls') != 'ax']


def lam(expr):
    return sp.lambdify(X_, expr)


def joined_up(segs):
    return all(segs[i]['b'] == segs[i + 1]['a'] for i in range(len(segs) - 1))


def on_curve(segs, expr, tol=2e-3, least=40):
    """Short straight pieces that join end to end, with every end on the curve y = expr."""
    fn_ = lam(expr)
    return len(segs) >= least and joined_up(segs) and all(abs(fn_(p[0]) - p[1]) < tol for s_ in segs for p in (s_['a'], s_['b']))


def step_px(segs, u):
    """The longest piece of a curve, in pixels: short pieces make a smooth curve."""
    return max(math.hypot((s_['b'][0] - s_['a'][0]) * u, (s_['b'][1] - s_['a'][1]) * u) for s_ in segs)


def alt_numbers(name):
    return [sp.nsimplify(v, rational=True) for v in re.findall(r'(?<![\w.])-?\d+(?:\.\d+)?(?![\w])', unminus(FG[name]['alt']))]


def pair_text(p):
    """A point as a figure prints it, with a minus sign."""
    return '(%s, %s)' % tuple(str(sp.nsimplify(v)).replace('-', '−') for v in p)


def labeled(name, labels, wanted, reach=30):
    """The labels of a figure that give coordinates: each is the pair of a marked point, set within `reach` pixels of it and nearer to it than to any other marked point."""
    f = FG[name]; X, Y, sc = geo_frame(f)
    got_ = [(t_['t'], t_['at']) for t_ in labels if re.fullmatch(r'\([−\d.]+, [−\d.]+\)', t_['t'])]
    ok('figure %s: the coordinate labels are %s' % (name, [pair_text(p) for p in wanted]), [t for t, _ in got_] == [pair_text(p) for p in wanted], [t for t, _ in got_])
    boxes_ = {nm_: (bx0, by0, bx1, by1) for nm_, bx0, by0, bx1, by1 in geo_text_boxes(f)}
    for (t, at), p in zip(got_, wanted):
        bx0, by0, bx1, by1 = boxes_['text ' + t]
        dist = lambda q_: math.hypot(max(bx0 - X(q_[0]), 0, X(q_[0]) - bx1), max(by0 - Y(q_[1]), 0, Y(q_[1]) - by1))
        others_ = [q_ for q_ in wanted if tuple(q_) != tuple(p)]
        ok('figure %s: the label %s is beside its own point' % (name, t), dist(p) <= reach and all(dist(p) < dist(q_) for q_ in others_) and dist(p) >= 3, (round(dist(p), 1), [round(dist(q_), 1) for q_ in others_]))


def same_pts(a, b):
    return len(a) == len(b) and all(P2(p) == P2(q_) for p, q_ in zip(a, b))


def pieces_figure(name, pts):
    """A graph made of straight pieces through corner points: each piece runs from one corner to the next, a filled circle
    marks each end, and the alt text gives the same corners and says which way each piece goes."""
    f, labels_, sg_ = read_plane(name); g = f['grid']
    ok('figure %s: one straight piece from each corner point to the next, and nothing else' % name, len(sg_) == len(pts) - 1 and all(s_.get('cls') is None and P2(s_['a']) == P2(pts[i]) and P2(s_['b']) == P2(pts[i + 1]) for i, s_ in enumerate(sg_))
       and labels_ == [] and f['pts'] == [] and f['circles'] == [], sg_)
    ok('figure %s: a filled circle at each end of the graph, and no other' % name, same_pts(f['dots'], [pts[0], pts[-1]]), f['dots'])
    ok('figure %s: every corner is at whole numbers inside the grid' % name, all(float(a_).is_integer() and float(b_).is_integer() and g['x'][0] <= a_ <= g['x'][1] and g['y'][0] <= b_ <= g['y'][1] for a_, b_ in pts), pts)
    verbs_ = ['up' if q_[1] > p[1] else 'down' for p, q_ in zip(pts, pts[1:])]
    want_ = 'a coordinate grid with a graph made of three straight pieces; it runs from %s %s to %s, %s to %s and %s to %s' % (pair_text(pts[0]), verbs_[0], pair_text(pts[1]), verbs_[1], pair_text(pts[2]), verbs_[2], pair_text(pts[3]))
    ok('figure %s: the alt text names the corners in order and says whether each piece goes up or down' % name, len(pts) == 4 and f['alt'] == want_ and alt_numbers(name) == [v for p in pts for v in p], f['alt'])
    return f


pieces_figure('r_read', PL(B.READ['pts']).pts)
pieces_figure('s1', PL(B.S1['pts']).pts)
pieces_figure('f_a', PL(B.FA['pts']).pts)
pieces_figure('p1', PL(B.P1['pts']).pts)
f = pieces_figure('p6', PL(B.P6['pts']).pts)
ok('figure p6: the two numbers that are moved aside are the places where the graph crosses the x-axis between its ends', sorted(TICKS_MOVED['p6']) == PL(B.P6['pts']).zeros()[:2] == [-4, -2])
pieces_figure('c4', PL(B.C4['pts']).pts)
ok('the graphs that are read for a value pass through grid crossings or half squares at the places the questions use', all(float(2 * v).is_integer() for v in
   [PL(B.READ['pts'])(a_) for a_ in (-1, 0, 3)] + PL(B.READ['pts']).solve(2) + PL(B.READ['pts']).zeros() + [PL(B.S1['pts'])(a_) for a_ in (0, 4)] + PL(B.S1['pts']).solve(3)
   + [PL(B.FA['pts'])(-3)] + PL(B.FA['pts']).solve(-1) + [PL(B.P1['pts'])(2)] + PL(B.P6['pts']).zeros() + [PL(B.C4['pts'])(1), PL(B.C4['pts'])(3)]))

# Rule 2: part of a parabola, with a filled circle at one end and an open circle at the other
f, labels_, sg_ = read_plane('r_dom'); u_ = f['grid']['u']; q_ = B.DOM['a'] * (X_ - B.DOM['h']) ** 2 + B.DOM['k']; lo_, hi_ = B.DOM['lo'], B.DOM['hi']; a_ = (lo_, q_.subs(X_, lo_)); b_ = (hi_, q_.subs(X_, hi_)); v_ = vertex(q_)[:2]
gap_ = math.hypot(sg_[-1]['b'][0] - float(b_[0]), sg_[-1]['b'][1] - float(b_[1])) * u_
ok('figure r_dom: the parabola of Example A, drawn from x = -1 to the edge of the open circle at x = 4', on_curve(sg_[:-1], q_) and joined_up(sg_) and all(s_.get('cls') is None for s_ in sg_) and P2(sg_[0]['a']) == P2(a_)
   and abs(gap_ - 4) < 0.05 and abs(lam(q_)(sg_[-1]['b'][0]) - sg_[-1]['b'][1]) < 0.02 and step_px(sg_, u_) < 6, (sg_[0], sg_[-1], gap_))
ok('figure r_dom: a filled circle at (-1, 1), where the graph starts, and at the lowest point (1, -3); an open circle at (4, 6), where it stops', same_pts(f['dots'], [a_, v_]) and same_pts([c_['c'] for c_ in f['circles']], [b_])
   and (a_, v_, b_) == ((-1, 1), (1, -3), (4, 6)) and f['pts'] == [], (f['dots'], f['circles']))
labeled('r_dom', labels_, [a_, b_, v_]); ok('figure r_dom: three labels', len(labels_) == 3, labels_)
ok('figure r_dom: the alt text gives the same points and says which circle is filled and which is open', f['alt'] == 'a coordinate grid with part of a parabola that opens upward; it starts at a filled circle at %s, reaches its lowest point at %s and rises to an open circle at %s'
   % (pair_text(a_), pair_text(v_), pair_text(b_)) and vertex(q_)[2] and alt_numbers('r_dom') == list(a_) + list(v_) + list(b_), f['alt'])

# Rule 3: a V shape, dashed, and the same shape moved, solid
f, labels_, sg_ = read_plane('r_shift'); g = f['grid']; h_, k_ = B.SHIFT['h'], B.SHIFT['k']; v0_ = sp.Abs(X_); v1_ = shift(v0_, h_, k_)
dash_ = [s_ for s_ in sg_ if s_.get('cls') == 'dash']; solid_ = [s_ for s_ in sg_ if s_.get('cls') is None]


def v_shape(segs, expr, corner_, g):
    """Two straight pieces that meet at the corner of a V, each with both ends on the graph, drawn out to the edge of the grid."""
    ends_ok = all(abs(lam(expr)(p[0]) - p[1]) < 1e-9 for s_ in segs for p in (s_['a'], s_['b']))
    at_edge = lambda p: p[0] in g['x'] or p[1] in g['y']
    return len(segs) == 2 and ends_ok and P2(segs[0]['b']) == P2(corner_) == P2(segs[1]['a']) and at_edge(segs[0]['a']) and at_edge(segs[1]['b']) and segs[0]['a'][0] < corner_[0] < segs[1]['b'][0]


ok('figure r_shift: the dashed V is y = |x|, with its corner at the origin, and the solid V is y = |x - 4| - 2, with its corner at (4, -2); both run to the edge of the grid', v_shape(dash_, v0_, (0, 0), g) and v_shape(solid_, v1_, (h_, k_), g)
   and len(sg_) == 4 and (h_, k_) == (4, -2), sg_)
ok('figure r_shift: a filled circle at the corner of the solid V, with its coordinates', same_pts(f['dots'], [(h_, k_)]) and f['circles'] == [] and f['pts'] == [] and len(labels_) == 1, f['dots'])
labeled('r_shift', labels_, [(h_, k_)])
ok('figure r_shift: the alt text', f['alt'] == 'a coordinate grid with two V-shaped graphs; the dashed one has its corner at the origin, and the solid one has the same shape with its corner at %s' % pair_text((h_, k_))
   and alt_numbers('r_shift') == [h_, k_], f['alt'])

# Rule 4: a parabola, dashed, and its mirror image in the x-axis, solid
f, labels_, sg_ = read_plane('r_flip'); g = f['grid']; u_ = g['u']; h_, k_ = B.FLIP['h'], B.FLIP['k']; up_ = shift(X_ ** 2, h_, k_); dn_ = -up_
dash_ = [s_ for s_ in sg_ if s_.get('cls') == 'dash']; solid_ = [s_ for s_ in sg_ if s_.get('cls') is None]
dl_ = [math.hypot((s_['b'][0] - s_['a'][0]) * u_, (s_['b'][1] - s_['a'][1]) * u_) for s_ in dash_]
gp_ = [math.hypot((dash_[i + 1]['a'][0] - dash_[i]['b'][0]) * u_, (dash_[i + 1]['a'][1] - dash_[i]['b'][1]) * u_) for i in range(len(dash_) - 1)]
ok('figure r_flip: the dashed parabola is y = (x - 2)^2 + 2: every dash has both ends on it, the dashes are about 5 pixels long with gaps of about 4 pixels, and they run from the top edge of the grid on one side to the top edge on the other',
   len(dash_) >= 20 and all(abs(lam(up_)(p[0]) - p[1]) < 2e-3 for s_ in dash_ for p in (s_['a'], s_['b'])) and all(3.5 <= d_ <= 5.2 for d_ in dl_[:-1]) and 0 < dl_[-1] <= 5.2 and all(3.5 <= d_ <= 4.5 for d_ in gp_)
   and abs(dash_[0]['a'][1] - g['y'][1]) < 1e-3 and abs(dash_[-1]['b'][1] - g['y'][1]) < 0.3 and dash_[0]['a'][0] < h_ < dash_[-1]['b'][0] and all(dash_[i]['b'][0] < dash_[i + 1]['a'][0] for i in range(len(dash_) - 1)), (dl_[:3], gp_[:3], dash_[0], dash_[-1]))
ok('figure r_flip: the solid parabola is y = -(x - 2)^2 - 2, drawn from the bottom edge of the grid on one side to the bottom edge on the other', on_curve(solid_, dn_) and abs(solid_[0]['a'][1] - g['y'][0]) < 1e-3 and abs(solid_[-1]['b'][1] - g['y'][0]) < 1e-3
   and solid_[0]['a'][0] < h_ < solid_[-1]['b'][0] and step_px(solid_, u_) < 6 and len(sg_) == len(dash_) + len(solid_), (solid_[0], solid_[-1]))
ok('figure r_flip: a filled circle at each vertex, (2, 2) and (2, -2), with its coordinates', same_pts(f['dots'], [(h_, k_), (h_, -k_)]) and vertex(up_)[:2] == (2, 2) and vertex(dn_)[:2] == (2, -2) and f['circles'] == [] and f['pts'] == [] and len(labels_) == 2, f['dots'])
labeled('r_flip', labels_, [(h_, k_), (h_, -k_)])
ok('figure r_flip: the alt text', f['alt'] == 'a coordinate grid with two parabolas; the dashed one opens upward from its vertex at %s, and the solid one opens downward from its vertex at %s' % (pair_text((h_, k_)), pair_text((h_, -k_)))
   and vertex(up_)[2] and not vertex(dn_)[2] and alt_numbers('r_flip') == [h_, k_, h_, -k_], f['alt'])

# Rule 5: a graph in two pieces
f, labels_, sg_ = read_plane('r_piece'); g = f['grid']; u_ = g['u']; d_ = B.PIECE; l1_ = d_['m1'] * X_ + d_['b1']; l2_ = d_['m2'] * X_ + d_['b2']; cut_ = d_['cut']; open_ = (cut_, l1_.subs(X_, cut_)); fill_ = (cut_, l2_.subs(X_, cut_))
gap_ = math.hypot(sg_[0]['b'][0] - float(open_[0]), sg_[0]['b'][1] - float(open_[1])) * u_
ok('figure r_piece: the left piece is y = x + 4, from the left edge of the grid to the edge of the open circle at (1, 5)', len(sg_) == 2 and all(s_.get('cls') is None for s_ in sg_) and sg_[0]['a'][0] == g['x'][0]
   and all(abs(lam(l1_)(p[0]) - p[1]) < 1e-3 for p in (sg_[0]['a'], sg_[0]['b'])) and abs(gap_ - 4) < 0.05 and sg_[0]['b'][0] < cut_, (sg_[0], gap_))
ok('figure r_piece: the right piece is y = 6 - 2x, from the filled circle at (1, 4) to the right edge of the grid', P2(sg_[1]['a']) == P2(fill_) and sg_[1]['b'][0] == g['x'][1] and abs(lam(l2_)(sg_[1]['b'][0]) - sg_[1]['b'][1]) < 1e-9
   and g['y'][0] <= sg_[1]['b'][1] <= g['y'][1] and g['y'][0] <= sg_[0]['a'][1] <= g['y'][1], sg_[1])
ok('figure r_piece: the open circle is at the end of the piece whose condition leaves 1 out, and the filled circle is at the end of the piece whose condition includes it', same_pts([c_['c'] for c_ in f['circles']], [open_]) and same_pts(f['dots'], [fill_])
   and (open_, fill_) == ((1, 5), (1, 4)) and below(cut_).contains(cut_) == sp.false and above(cut_, True).contains(cut_) == sp.true and f['pts'] == [] and len(labels_) == 2, (f['circles'], f['dots']))
labeled('r_piece', labels_, [open_, fill_])
ok('figure r_piece: the alt text', f['alt'] == 'a coordinate grid with a graph in two straight pieces; the left piece rises to an open circle at %s, and the right piece starts at a filled circle at %s and falls to the right' % (pair_text(open_), pair_text(fill_))
   and d_['m1'] > 0 > d_['m2'] and alt_numbers('r_piece') == list(open_) + list(fill_), f['alt'])

# Rule 6: a line, its inverse, and the mirror line y = x
f, labels_, sg_ = read_plane('r_inv'); g = f['grid']; e_ = B.INV['m'] * X_ + B.INV['b']; inv_ = inverse_of(e_); p_ = tuple(B.INV['p']); pm_ = (p_[1], p_[0])


def whole_line(s_, expr, g):
    """A straight piece with both ends on the line y = expr, drawn from one edge of the grid to another."""
    at_edge = lambda p: p[0] in g['x'] or p[1] in g['y']
    return all(abs(lam(expr)(p[0]) - p[1]) < 1e-9 for p in (s_['a'], s_['b'])) and at_edge(s_['a']) and at_edge(s_['b']) and s_['a'] != s_['b']


ok('figure r_inv: the dashed line is y = x, and the two solid lines are y = 2x - 3 and its inverse, y = (x + 3)/2, each drawn across the whole grid', len(sg_) == 3 and sg_[0].get('cls') == 'dash' and whole_line(sg_[0], X_, g)
   and sg_[1].get('cls') is None and whole_line(sg_[1], e_, g) and sg_[2].get('cls') is None and whole_line(sg_[2], inv_, g), sg_)
ok('figure r_inv: a filled circle at (1, -1) on the function and at (-1, 1) on the inverse; the two points are mirror images in the dashed line', same_pts(f['dots'], [p_, pm_]) and e_.subs(X_, p_[0]) == p_[1] and inv_.subs(X_, pm_[0]) == pm_[1]
   and p_ == (1, -1) and f['circles'] == [] and f['pts'] == [], f['dots'])
labeled('r_inv', labels_, [p_, pm_])
names_ = [(unminus(t_['t']), t_['at'], t_.get('cls')) for t_ in labels_ if not re.fullmatch(r'\([−\d.]+, [−\d.]+\)', t_['t'])]
dist_ = lambda at, expr: abs(float(expr.subs(X_, at[0])) - at[1])              # how far a label is from a line, measured straight up or down
ok('figure r_inv: the three other labels are f, the name of the inverse, and y = x, each in italics and each nearest to its own line', [n_[0] for n_ in names_] == ['f', 'f-1', 'y = x'] and all(n_[2] == 'g it' for n_ in names_)
   and len(labels_) == 5 and 'f<tspan dx="3" dy="-5" font-size="10" font-style="normal">−1</tspan>' in [t_['t'] for t_ in labels_]
   and dist_(names_[0][1], e_) < min(dist_(names_[0][1], inv_), dist_(names_[0][1], X_)) and dist_(names_[1][1], inv_) < min(dist_(names_[1][1], e_), dist_(names_[1][1], X_))
   and dist_(names_[2][1], X_) < min(dist_(names_[2][1], e_), dist_(names_[2][1], inv_)), names_)
ok('figure r_inv: the alt text', f['alt'] == 'a coordinate grid with two solid lines that are mirror images across the dashed line y = x; the point %s is on the steeper line, which is labeled f, and the point %s is on the other line, which is labeled as the inverse of f'
   % (pair_text(p_), pair_text(pm_)) and sp.diff(e_, X_) > sp.diff(inv_, X_) > 0 and alt_numbers('r_inv') == list(p_) + list(pm_), f['alt'])

# Rule 7: a polynomial of degree three
f, labels_, sg_ = read_plane('r_end'); g = f['grid']; u_ = g['u']; p_ = sp.Rational(str(B.END['a'])) * sp.Mul(*[(X_ - z_) for z_ in B.END['zeros']]); zs_ = zeros(p_)
ok('figure r_end: the curve is the polynomial of Example A, drawn from the bottom edge of the grid on the left to the top edge on the right', on_curve(sg_, p_) and all(s_.get('cls') is None for s_ in sg_) and abs(sg_[0]['a'][1] - g['y'][0]) < 1e-3
   and abs(sg_[-1]['b'][1] - g['y'][1]) < 1e-3 and sg_[0]['a'][0] < zs_[0] and sg_[-1]['b'][0] > zs_[-1] and step_px(sg_, u_) < 8 and ends(p_) == ('falls', 'rises'), (sg_[0], sg_[-1]))
ok('figure r_end: a filled circle at each zero, -3, 0 and 3; the two that are not at the origin are labeled with their numbers', same_pts(f['dots'], [(z_, 0) for z_ in B.END['zeros']]) and zs_ == [-3, 0, 3] == sorted(B.END['zeros'])
   and [(unminus(q_['t']), P2(q_['p'])) for q_ in f['pts']] == [(str(z_), sp.Tuple(z_, 0)) for z_ in B.END['zeros'] if z_ != 0] and labels_ == [] and f['circles'] == [], (f['dots'], f['pts']))
ok('figure r_end: the alt text', f['alt'] == 'a coordinate grid with a curve that %s to the left and %s to the right; it crosses the x-axis at −3, at 0 and at 3' % ends(p_) and alt_numbers('r_end') == zs_, f['alt'])

# Rule 8: a rational function and its two asymptotes
f, labels_, sg_ = read_plane('r_asym'); g = f['grid']; u_ = g['u']; d_ = B.ASYM; r_ = d_['a'] / (X_ - d_['h']) + d_['k']; va_, ha_, holes_ = asym(r_)
dash_ = [s_ for s_ in sg_ if s_.get('cls') == 'dash']; solid_ = [s_ for s_ in sg_ if s_.get('cls') is None]
cutk_ = one([i for i in range(len(solid_) - 1) if solid_[i]['b'] != solid_[i + 1]['a']]); left_, right_ = solid_[:cutk_ + 1], solid_[cutk_ + 1:]
ok('figure r_asym: the two dashed lines are the asymptotes x = 2 and y = 1, each drawn across the whole grid', len(dash_) == 2 and dash_[0]['a'] == [va_[0], g['y'][0]] and dash_[0]['b'] == [va_[0], g['y'][1]] and dash_[1]['a'] == [g['x'][0], ha_]
   and dash_[1]['b'] == [g['x'][1], ha_] and (va_, ha_, holes_) == ([2], 1, []), dash_)
ok('figure r_asym: the curve of Example A in two branches: the left one from the left edge of the grid down to the bottom edge, and the right one from the top edge to the right edge', on_curve(left_, r_) and on_curve(right_, r_)
   and left_[0]['a'][0] == g['x'][0] and abs(left_[-1]['b'][1] - g['y'][0]) < 1e-3 and left_[-1]['b'][0] < va_[0] and abs(right_[0]['a'][1] - g['y'][1]) < 1e-3 and right_[0]['a'][0] > va_[0] and right_[-1]['b'][0] == g['x'][1]
   and step_px(solid_, u_) < 8 and len(sg_) == len(dash_) + len(solid_), (left_[0], left_[-1], right_[0], right_[-1]))
names_ = [(unminus(t_['t']), t_['at'], t_['t']) for t_ in labels_]
ok('figure r_asym: each dashed line is labeled with its equation, the letter in italics and the number upright, beside its own line', [n_[0] for n_ in names_] == ['x = %s' % va_[0], 'y = %s' % ha_]
   and names_[0][2] == '<tspan font-style="italic">x</tspan> = 2' and names_[1][2] == '<tspan font-style="italic">y</tspan> = 1' and all(t_.get('cls') == 'g' for t_ in labels_)
   and 0 < abs(names_[0][1][0] - va_[0]) <= 1.5 and 0 < abs(names_[1][1][1] - ha_) <= 1 and f['dots'] == [] and f['circles'] == [] and f['pts'] == [], names_)
ok('figure r_asym: the alt text', f['alt'] == 'a coordinate grid with a curve in two branches and two dashed lines, the vertical line x = %s and the horizontal line y = %s; each branch gets closer and closer to both dashed lines' % (va_[0], ha_)
   and alt_numbers('r_asym') == [va_[0], ha_], f['alt'])

OVERLAP_OK = {}
LINES_OK = {}
for name, f in FG.items():
    check_geo_figure(name, f, overlap_ok=OVERLAP_OK.get(name, ()))
    check_lines_clear_of_text(name, f, skip=LINES_OK.get(name, ()))
ok('13 figures', list(FG) == ['r_read', 'r_dom', 'r_shift', 'r_flip', 'r_piece', 'r_inv', 'r_end', 'r_asym', 's1', 'f_a', 'p1', 'p6', 'c4'], list(FG))
ok('rules page figures, in order: one for each rule', re.findall(r'data-fig="(\w+)"', RU) == ['r_read', 'r_dom', 'r_shift', 'r_flip', 'r_piece', 'r_inv', 'r_end', 'r_asym']
   and all(RU.index('data-fig="%s"' % nm_) > RU.index('Rule %d</span>' % (k + 1)) and (k == 7 or RU.index('data-fig="%s"' % nm_) < RU.index('Rule %d</span>' % (k + 2)))
           for k, nm_ in enumerate(['r_read', 'r_dom', 'r_shift', 'r_flip', 'r_piece', 'r_inv', 'r_end', 'r_asym'])), re.findall(r'data-fig="(\w+)"', RU))
for n_, tag_ in ((1, 'A'), (2, 'A'), (3, 'A'), (4, 'A'), (5, 'A'), (6, 'B'), (7, 'A'), (8, 'A')):
    t_ = rule_text(n_)
    ok('rule %d: its figure comes just before Example %s, which says "the figure above"' % (n_, tag_), 'figure above' in ex_only(n_, tag_) and t_.index('data-fig=') < t_.index('Example %s</span>' % tag_)
       and (tag_ == 'A' or t_.index('data-fig=') > t_.index('Example A</span>')), tag_)

# ───────────────────────── 8. what each solution is given ─────────────────────────
# A solution starts with "Given:", and what it lists there comes from its question: each number is a number of the
# question, and each formula is a formula of the question or one of the listed restatements (the two lines of a
# piecewise definition written as sentences, and what is read from a figure).
GIVEN_MORE = {'step 1': ['(-4, 5)', '(6, 1)'], 'step 5': ['f(x) = x^2 - 1', r'x \lt 3', 'f(x) = 2x + 1', r'x \geq 3'], 'practice 4': ['f(x) = x + 5', r'x \lt 0', 'f(x) = x^2 - 2', r'x \geq 0'],
              'challenge 2': ['f(x) = 2x + k', r'x \lt 3', 'f(x) = x^2 - 4', r'x \geq 3']}
GIVEN_NUMBERS = {'practice 6': [-4, -2, 4]}
for lb_, ask_, sol_ in [('step %d' % k, s['prob'], s['sol']) for k, s in enumerate(S, 1)] + [('practice %d' % k, q['stem'], q['sol']) for k, q in enumerate(G, 1)] + [('challenge %d' % k, q['stem'], q['sol']) for k, q in enumerate(C, 1)]:
    ok('%s: the solution starts with what is given' % lb_, sol_.startswith('<strong>Given:</strong> ') and '<br>' in sol_, sol_[:40])
    gv_ = sol_[:sol_.index('<br>')]; fa_, na_ = forms(ask_), nums(ask_) + [F(v) for v in GIVEN_NUMBERS.get(lb_, [])]
    ok('%s: each formula of the given line is a formula of the question, or a listed restatement of it' % lb_, all(f_ in fa_ or f_ in GIVEN_MORE.get(lb_, []) for f_ in forms(gv_))
       and all(f_ in forms(gv_) for f_ in GIVEN_MORE.get(lb_, [])), forms(gv_))
    ok('%s: each number of the given line is a number of the question' % lb_, all(nums(gv_).count(v) <= na_.count(v) for v in nums(gv_)) and all(F(v) in nums(gv_) for v in GIVEN_NUMBERS.get(lb_, [])), (nums(gv_), na_))
ok('the restated givens are what the questions show: the two ends of the graph of step 1, the zeros of the graph of practice 6, and each line of a piecewise definition with its condition',
   [PL(B.S1['pts']).pts[0], PL(B.S1['pts']).pts[-1]] == [(-4, 5), (6, 1)] and PL(B.P6['pts']).zeros() == GIVEN_NUMBERS['practice 6']
   and all(GIVEN_MORE[lb_] == [x_ for row_ in cases_of(forms(ask_)[0])[1] for x_ in ('f(x) = ' + row_[2], row_[3])] for lb_, ask_ in (('step 5', S[4]['prob']), ('practice 4', G[3]['stem']), ('challenge 2', C[1]['stem']))))

# ───────────────────────── 9. equations, formulas left to reading ─────────────────────────
# Every equation with a letter must hold for the values that this script found on its own for that letter (FOUND, filled
# in above): one list of cases for each place, and an equation must hold in one of them. A formula written with f(x),
# with the name of an inverse or as a piecewise definition is not read by the first part of this script; each of those
# was read by piece() above, which also put it on the list of formulas that the first part leaves alone.
KNOWN = FOUND
ok('every piece of text on the sheet has its numbers and formulas pinned', [k_ for k_ in PIECES if k_ not in PINNED] == [], [k_ for k_ in PIECES if k_ not in PINNED])
ok('no equation on the sheet is left as it stands: each one holds for the values that this script found', EXPECTED_LEFT == [], EXPECTED_LEFT)
ok('every formula that the first part of this script does not read is written with f(x), g(x), the name of an inverse or a piecewise definition',
   all(re.search(r'(?<![A-Za-z\\])[fg]\s*\(|[fg]\^\{-1\}|\\begin\{cases\}', f_) for _, f_ in EXPECTED_SKIPPED), [x_ for x_ in EXPECTED_SKIPPED if not re.search(r'(?<![A-Za-z\\])[fg]\s*\(|[fg]\^\{-1\}|\\begin\{cases\}', x_[1])])
left_ = settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES)
if '--lists' in sys.argv:
    print('LEFT'); [print('   ', x_) for x_ in left_]
    print('SKIPPED'); [print('   ', x_) for x_ in SKIPPED]
    print('NAMED'); [print('   ', x_[:3]) for x_ in NAMED]
    print('FOUND'); print('   ', sorted(FOUND))
    print('PROMPTS'); [print('   ', x_) for x_ in PROMPTS]
ok('no question ends with an equals sign', PROMPTS == [], PROMPTS)
ok('no value is only named', NAMED == [], NAMED)

EXPECT = dict(rules=8, starred=5, mistakes=8, keys=('BDABCADCBA', 'CBAADC', 'BCA'), skill_typed=19, skill_mc=1)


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
ok('10 practice questions, 6 challenge questions, 3 exit questions, 5 Skill Practice sections of 4', (len(G), len(C), len(E)) == (10, 6, 3) and [len(sec['items']) for sec in FL] == [4] * 5)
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
ok('%d questions on the sheet' % len(setups), len(setups) == len(S) * 2 + 20 + 10 + 6 + 3, len(setups))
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
