#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Number Properties.

Usage:
    python3 verify_act_number_properties.py        (add -v to list every equality that was recomputed)

It imports build_act_number_properties.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy; a repeating decimal such as 0.27 with a bar is read as
     the fraction it equals, and a line that uses a defined operation is worked from the definition;
  2. every list and count that the sheet states (factors, factor pairs, primes, multiples, prime factorizations, GCF and
     LCM, sums of consecutive integers, remainders, places in a cycle), against a value that this script finds on its
     own by listing and counting, starting from the numbers printed in the question;
  3. every statement that a number is prime or composite, even or odd, rational or irrational;
  4. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  5. every typed answer, through a Python copy of the sheet's grader;
  6. the table of divisibility tests (each test is tried on every integer up to 5,000), the two factor trees and the
     diagram of the kinds of real numbers;
  7. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_number_properties as B


def _repeating(m_):
    """0.2 with a bar over 27, written 0.\\overline{27}, as the fraction it equals."""
    whole, fixed, rep = m_.groups()
    v = Fraction(int(whole)) + (Fraction(int(fixed), 10 ** len(fixed)) if fixed else 0) + Fraction(int(rep), (10 ** len(rep) - 1) * 10 ** len(fixed))
    return ' ((%d)/(%d)) ' % (v.numerator, v.denominator)


LETTER_NAMES = 'nkabxydqrm'                                 # letters that stand for numbers on this sheet
NAME_SIDES = []
NOTATION = []
PRE = [(r'(\d+)\.(\d*)\\overline\{(\d+)\}', _repeating)] \
    + [(r'(?<![A-Za-z\\])%s(?![A-Za-z])' % two, '%s*%s' % tuple(two)) for two in ('ab', 'mn', 'xy')]   # two letters side by side are a product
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
# ───────────────────────── 2. number tools: every one works by listing or by trial division ─────────────────────────
def plain(text):
    return re.sub(r'</?span[^>]*>', '', text)


def says(label, text, *phrases):
    """The text prints each phrase. A long line that the sheet prints in two or three pieces for a phone is read as one."""
    raw = plain(text); one = joined(raw)
    for p in phrases:
        ok('%s: prints %s' % (label, p), p in raw or p in one, p)


def ints(text):
    """The whole numbers printed in a piece of text, in order."""
    return [int(v) for v in nums(text) if v.denominator == 1]


def run_of(label, text, values, what):
    """The numbers printed in the text hold this list, in order and side by side."""
    got, values = ints(text), list(values)
    ok('%s: lists %s: %s' % (label, what, values), any(got[k:k + len(values)] == values for k in range(len(got) - len(values) + 1)), got)


def factors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


def pairs(n):
    return [(d, n // d) for d in factors(n) if d * d <= n]


def prime(n):
    return n > 1 and len(factors(n)) == 2


def pf(n):
    """The prime factorization as a list of (prime, exponent), by trial division."""
    out, p = [], 2
    while n > 1:
        e = 0
        while n % p == 0:
            n //= p; e += 1
        if e:
            out.append((p, e))
        p += 1
    return out


def pf_tex(n):
    return r' \cdot '.join('%d' % p if e == 1 else '%d^%d' % (p, e) for p, e in pf(n))


def gcf(*v):
    return max(d for d in range(1, min(v) + 1) if all(x % d == 0 for x in v))


def lcm(*v):
    k = max(v)
    while any(k % x for x in v):
        k += 1
    return k


def pair_list(n):
    return [r'$%d \cdot %d$' % p for p in pairs(n)]


def word(n):
    return 'even' if n % 2 == 0 else 'odd'


GRID = range(-7, 8)


def parities(tex, **kinds):
    """The parities that an expression takes when each letter runs over the integers of the kind given ('even', 'odd' or 'any')."""
    letters = sorted(kinds)
    out = set()
    for vals in itertools.product(GRID, repeat=len(letters)):
        if any(kinds[c] != 'any' and word(v) != kinds[c] for c, v in zip(letters, vals)):
            continue
        v = to_obj(tex, {c: sp.Integer(v) for c, v in zip(letters, vals)})
        assert v.is_Integer, (tex, vals, v)
        out.add(word(int(v)))
    return out


def which_parity(label, options, correct, want, **kinds):
    """Among the choices, only the keyed one has the wanted parity for every allowed value of the letters."""
    mc(label, options, correct, None)
    for k, o in enumerate(options):
        got = parities(formulas(o)[0], **kinds)
        ok('%s: choice %s %s %s for every allowed value' % (label, 'ABCD'[k], 'is' if k == correct else 'is not', want), (got == {want}) == (k == correct), got)
    return [parities(formulas(o)[0], **kinds) for o in options]


def rational(tex):
    v = to_obj(tex)
    assert v.is_rational is not None, tex
    return bool(v.is_rational)


# ───────────────────────── 3. defined operations: each line is worked from the definition ─────────────────────────
OPS = [    # (labels that start with, the symbol, the definition as this script reads it from the words of the question)
    ('rule 7 ex A', r'\star', lambda a, b: a ** 2 - b), ('rule 7 ex B', r'\star', lambda a, b: a ** 2 - b), ('mistake 8', r'\star', lambda a, b: a ** 2 - b),
    ('rule 7 ex C', r'\oplus', lambda a, b: 2 * a + 3 * b), ('rule 7 ex D', r'\oplus', lambda a, b: 2 * a + 3 * b), ('rule 7 ex E', r'\oplus', lambda a, b: 2 * a + 3 * b),
    ('step 7 quick check', r'\triangle', lambda a, b: 3 * a - b),
    ('step 7', r'\diamond', lambda a, b: a * b - 2 * b),
    ('skill E1', r'\star', lambda a, b: 2 * a + b ** 2),
    ('skill E2', r'\odot', lambda a, b: (a + b) / (a - b)),
    ('practice 9', r'\otimes', lambda a, b: a ** 2 - 3 * b),
    ('challenge 5', r'\nabla', lambda a, b: a ** 2 - a * b),
    ('exit 3', r'\bullet', lambda a, b: 3 * a - 2 * b),
]
OP_KNOWN = {}                                                 # the value of the unknown in a line such as x ⊕ 5 = 21, found below by this script


def op_for(label):
    for start, sym, fn in OPS:
        if label.startswith(start):
            return sym, fn
    return None


def op_value(side, sym, fn, env):
    """One side of a line that may use the defined symbol: parentheses that hold the symbol are worked first."""
    s = side
    while True:
        inner = [g for g in re.finditer(r'\(([^()]*)\)', s) if sym in g.group(1)]
        if not inner:
            break
        g = inner[0]
        s = s[:g.start()] + '(%s)' % op_value(g.group(1), sym, fn, env) + s[g.end():]
    if sym not in s:
        return to_obj(s, env)
    parts = s.split(sym)
    assert len(parts) == 2, side
    return sp.nsimplify(fn(to_obj(parts[0], env), to_obj(parts[1], env)))


def op_line(label, f):
    """A formula with a defined symbol. Without letters, every side has the same value. With letters, it is either true for
    every value of the letters (the definition itself, or the definition written out with an unknown), or it is an equation
    that the value found for the unknown satisfies."""
    sym, fn = op_for(label)
    sides = split_top(f)
    letters = sorted(set(re.findall(r'(?<![\\A-Za-z])[a-z](?![A-Za-z])', re.sub(r'\\[a-zA-Z]+', ' ', f).replace('ab', 'a b'))))
    if not letters:
        vals = [op_value(s_, sym, fn, {}) for s_ in sides]
        ok('%s: %s, worked from the definition' % (label, f), all(same(vals[k], vals[k + 1]) for k in range(len(vals) - 1)), [str(v) for v in vals])
        CHECKED.append((label, f + '   (worked from the definition)'))
        return
    rnd = random.Random(11)
    always = True
    for _ in range(4):
        env = {c: R(rnd.randint(11, 40), rnd.randint(3, 7)) for c in letters}
        vals = [op_value(s_, sym, fn, env) for s_ in sides]
        always = always and all(same(vals[k], vals[k + 1]) for k in range(len(vals) - 1))
    if always:
        ok('%s: %s is the definition, for every value of the letters' % (label, f), True)
        CHECKED.append((label, f + '   (the definition, for every value of the letters)'))
        return
    envs = OP_KNOWN.get(label, [])
    good = bool(envs)
    for env in envs:
        vals = [op_value(s_, sym, fn, env) for s_ in sides]
        good = good and all(same(vals[k], vals[k + 1]) for k in range(len(vals) - 1))
    ok('%s: %s holds for the value found for the unknown' % (label, f), good, envs)
    CHECKED.append((label, f + '   (with the value found for the unknown)'))


def solve_op(sym_fn, second, target, positive=False):
    """The values of x for which x (symbol) second = target."""
    x_ = sp.Symbol('x_', real=True)
    got = sp.solve(sp.Eq(sym_fn(x_, second), target), x_)
    return [v for v in got if not positive or v > 0]


KNOWN = {}

# ───────────────────────── 4. the rules page ─────────────────────────
# Rule 1
t = rule_text(1)
says('rule 1', t, r'$4 \cdot 9 = 36$', 'so $4$ and $9$ are factors of $36$', r'the positive multiples of $6$ are $6$, $12$, $18$, $24$ and so on')
TESTS = {
    2: lambda n: n % 10 in (0, 2, 4, 6, 8),
    3: lambda n: sum(int(c) for c in str(n)) % 3 == 0,
    4: lambda n: (n % 100) % 4 == 0,
    5: lambda n: n % 10 in (0, 5),
    6: lambda n: n % 10 in (0, 2, 4, 6, 8) and sum(int(c) for c in str(n)) % 3 == 0,
    9: lambda n: sum(int(c) for c in str(n)) % 9 == 0,
    10: lambda n: n % 10 == 0,
}
WORDS = {2: 'the last digit is even', 3: 'the sum of the digits is a multiple of $3$', 4: 'the last two digits form a multiple of $4$', 5: 'the last digit is $0$ or $5$',
         6: 'the number passes the tests for $2$ and for $3$', 9: 'the sum of the digits is a multiple of $9$', 10: 'the last digit is $0$'}
rows = re.findall(r'<tr><td class="fname">(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>', plain(t))
ok('rule 1 table: one row for each of the %d tests' % len(B.DIV_TESTS), len(rows) == len(B.DIV_TESTS) == 7 and [d for d, _, _ in B.DIV_TESTS] == sorted(TESTS), len(rows))
for (d, words, e), row in zip(B.DIV_TESTS, rows):
    ok('rule 1 table: the row for %d prints its test and its example' % d, row == ('$%d$' % d, words, '$%d$' % e) and words == WORDS[d], row)
    ok('rule 1 table: the test for %d agrees with division for every integer up to 5,000' % d, all(TESTS[d](n) == (n % d == 0) for n in range(1, 5001)))
    ok('rule 1 table: the example %d is divisible by %d' % (e, d), e % d == 0 and TESTS[d](e))
ok('rule 1 table: no example number is used twice', len({e for _, _, e in B.DIV_TESTS}) == 7)
t = example(1, 'A'); n_ = ints(t)[0]
says('rule 1 ex A', t, 'The factor pairs of $%d$ are %s and %s' % (n_, ', '.join(pair_list(n_)[:-1]), pair_list(n_)[-1]), 'So $%d$ has $%d$ positive factors' % (n_, len(factors(n_))))
run_of('rule 1 ex A', t[t.index('positive factors'):], factors(n_), 'the factors of %d' % n_)
ok('rule 1 ex A: 36 is a perfect square, so one pair gives one factor', pairs(n_)[-1] == (6, 6) and n_ == 36)
t = example(1, 'B'); d_, n_ = 3, 5172
digits = [int(c) for c in str(n_)]
says('rule 1 ex B', t, 'Is $3$ a factor of $5{,}172$?', '$%s = %d$' % (' + '.join(str(c) for c in digits), sum(digits)), 'and $%d$ is a multiple of $3$' % sum(digits), 'the answer is yes',
     r'$5{,}172 = 3 \cdot 1{,}724$')
ok('rule 1 ex B: 5,172 is divisible by 3', n_ % d_ == 0 and sum(digits) % 3 == 0 and n_ // d_ == 1724)
t = example(1, 'C'); n_ = 1348; digits = [int(c) for c in str(n_)]
says('rule 1 ex C', t, 'Is $1{,}348$ divisible by $4$?', r'$48 = 4 \cdot 12$, so yes', 'It is even', '$%s = %d$' % (' + '.join(str(c) for c in digits), sum(digits)), 'which is not a multiple of $3$, so no')
ok('rule 1 ex C: 1,348 is divisible by 4 and not by 6', n_ % 4 == 0 and n_ % 100 == 48 and n_ % 2 == 0 and sum(digits) % 3 != 0 and n_ % 6 != 0)
t = example(1, 'D'); d_, a_, b_ = ints(t)[:3]; k_ = len([v for v in range(a_, b_ + 1) if v % d_ == 0])
says('rule 1 ex D', t, 'How many multiples of $7$ are there from $1$ through $100$?', r'$7 \cdot %d = %d$' % (k_, d_ * k_), r'$7 \cdot %d = %d$' % (k_ + 1, d_ * (k_ + 1)), 'there are $%d$ of them' % k_)
ok('rule 1 ex D: 14 multiples', (d_, a_, b_, k_) == (7, 1, 100, 14))

# Rule 2
t = rule_text(2)
PR30 = [v for v in range(30) if prime(v)]
ok('rule 2: the primes less than 30', B.PRIMES_UNDER_30 == PR30 and ', '.join('$%d$' % p for p in PR30[:-1]) + ' and $%d$' % PR30[-1] in plain(t), PR30)
says('rule 2', t, 'primes less than $30$', '$1$ is not a prime number, and $2$ is the only even prime number', '$60 = %s$' % pf_tex(60))
ok('rule 2: 2 is the only even prime below 5,000, and 1 is not prime', [v for v in range(5000) if prime(v) and v % 2 == 0] == [2] and not prime(1))
ok('rule 2: the count of factors is the product of the exponents plus one, for every integer up to 2,000',
   all(len(factors(n)) == math.prod(e + 1 for _, e in pf(n)) for n in range(2, 2001)))
ok('rule 2: a composite number has a prime factor whose square is no larger than the number, up to 5,000',
   all(prime(n) or pf(n)[0][0] ** 2 <= n for n in range(2, 5001)))
t = example(2, 'A')
says('rule 2 ex A', t, r'splits $84$ into $4 \cdot 21$', '$84 = %s$' % pf_tex(84))
ok('rule 2 ex A: the tree is the tree of 84 and starts with 4 times 21', B.TREE_84[0] == 84 and [B.tree_value(p) for p in B.TREE_84[1:]] == [4, 21])
t = example(2, 'B')
says('rule 2 ex B', t, r'$84 = 7 \cdot 12$', r'$= 7 \cdot 3 \cdot 2 \cdot 2$')
ok('rule 2 ex B: the last product holds only primes, the same ones as the tree', sorted([7, 3, 2, 2]) == sorted(B.tree_leaves(B.TREE_84)) and all(prime(v) for v in (7, 3, 2)))
t = example(2, 'C'); n_ = ints(t)[0]
says('rule 2 ex C', t, 'Is $91$ a prime number?', 'It is not divisible by $2$, $3$ or $5$', r'$91 = %s$' % pf_tex(91), 'So $91$ is composite')
ok('rule 2 ex C: 91 is 7 times 13 and has no smaller prime factor', n_ == 91 and not prime(91) and all(91 % p for p in (2, 3, 5)) and pf(91) == [(7, 1), (13, 1)])
t = example(2, 'D'); n_ = ints(t)[0]
small = [p for p in range(2, n_) if prime(p) and p * p <= n_]; nxt = next(p for p in range(small[-1] + 1, n_) if prime(p))
says('rule 2 ex D', t, 'Is $101$ a prime number?', 'Try %s and $%d$' % (', '.join('$%d$' % p for p in small[:-1]), small[-1]), 'the next prime is $%d$' % nxt, '$%d^2 = %d$' % (nxt, nxt * nxt),
     'which is larger than $101$', 'So $101$ is prime')
ok('rule 2 ex D: 101 is prime, and 2, 3, 5 and 7 are the primes to try', n_ == 101 and prime(101) and small == [2, 3, 5, 7] and nxt == 11 and all(101 % p for p in small))
t = example(2, 'E'); n_ = ints(t)[0]
says('rule 2 ex E', t, 'How many positive factors does $72$ have?', '$72 = %s$' % pf_tex(72), 'from zero to three $2$s and from zero to two $3$s', 'That is $4$ choices and $3$ choices',
     '$(3 + 1)(2 + 1) = %d$ factors' % len(factors(n_)))
ok('rule 2 ex E: 72 has 12 factors', n_ == 72 and pf(72) == [(2, 3), (3, 2)] and len(factors(72)) == 12)

# Rule 3
t = rule_text(3)
says('rule 3', t, r'for $8$ and $15$, the LCM is $8 \cdot 15 = %d$' % lcm(8, 15))
ok('rule 3: 8 and 15 share no prime', gcf(8, 15) == 1 and not set(p for p, _ in pf(8)) & set(p for p, _ in pf(15)))
ok('rule 3: the GCF times the LCM is the product, for every pair up to 60', all(gcf(a, b) * lcm(a, b) == a * b for a in range(1, 61) for b in range(1, 61)))
ok('rule 3: the GCF takes the smaller exponents and the LCM the larger ones, for every pair up to 60',
   all(gcf(a, b) == math.prod(p ** min(dict(pf(a)).get(p, 0), dict(pf(b)).get(p, 0)) for p in range(2, 61)) and
       lcm(a, b) == math.prod(p ** max(dict(pf(a)).get(p, 0), dict(pf(b)).get(p, 0)) for p in range(2, 61)) for a in range(2, 61) for b in range(2, 61)))
t = example(3, 'A'); a_, b_ = 24, 90
says('rule 3 ex A', t, 'For $24 = %s$ and $90 = %s$' % (pf_tex(a_), pf_tex(b_)), r'the GCF is $2 \cdot 3 = %d$' % gcf(a_, b_), r'the LCM is $2^3 \cdot 3^2 \cdot 5 = %d$' % lcm(a_, b_),
     r'$6 \cdot 360 = 2{,}160$', r'$24 \cdot 90 = 2{,}160$')
t = example(3, 'B'); a_, b_ = 42, 70
says('rule 3 ex B', t, r'$\dfrac{42}{70}$', 'their GCF, which is $%d$' % gcf(a_, b_), r'$\dfrac{42}{70} = \dfrac{%d}{%d}$' % (a_ // gcf(a_, b_), b_ // gcf(a_, b_)))
t = example(3, 'C')
says('rule 3 ex C', t, r'$\dfrac{5}{12} + \dfrac{7}{18}$', 'the LCM of $12$ and $18$, which is $%d$' % lcm(12, 18),
     r'$\dfrac{%d}{36} + \dfrac{%d}{36} = \dfrac{%d}{%d}$' % (5 * 3, 7 * 2, (F(5, 12) + F(7, 18)).numerator, (F(5, 12) + F(7, 18)).denominator))
t = example(3, 'D'); a_, b_ = ints(t)[:2]
says('rule 3 ex D', t, 'every $12$ seconds', 'every $20$ seconds', 'the LCM of $12$ and $20$, which is $%d$ seconds' % lcm(a_, b_))
ok('rule 3 ex D: the lights flash together every 60 seconds and not before', (a_, b_) == (12, 20) and [s_ for s_ in range(1, 61) if s_ % 12 == 0 and s_ % 20 == 0] == [60])
t = example(3, 'E'); a_, b_ = ints(t)[:2]; g_ = gcf(a_, b_)
says('rule 3 ex E', t, '$48$ granola bars and $60$ juice boxes', 'the GCF of $48$ and $60$, which is $%d$' % g_, 'Each bag gets $%d$ bars and $%d$ juice boxes' % (a_ // g_, b_ // g_))
ok('rule 3 ex E: 12 bags', (a_, b_, g_) == (48, 60, 12))
x_s = sp.Symbol('x', positive=True)
says('rule 3 note', t, 'The GCF of $12x^3$ and $18x^2$ is $6x^2$, and their LCM is $36x^3$')
ok('rule 3 note: the GCF and the LCM of 12x^3 and 18x^2', sp.gcd(12 * x_s ** 3, 18 * x_s ** 2) == 6 * x_s ** 2 and sp.lcm(12 * x_s ** 3, 18 * x_s ** 2) == 36 * x_s ** 3)

# Rule 4
t = rule_text(4)
says('rule 4', t, 'Zero is even', '$-6$ is even and $-7$ is odd', 'even + even is even', 'odd + odd is even', 'even + odd is odd',
     'a product of integers is even when at least one factor is even', 'a power of an even integer is even and a power of an odd integer is odd')
ok('rule 4: the sum, product and power patterns hold on a grid of integers',
   all(word(a + b) == ('even' if word(a) == word(b) else 'odd') and word(a - b) == word(a + b) and (word(a * b) == 'even') == ('even' in (word(a), word(b))) for a in GRID for b in GRID)
   and all(word(a ** e) == word(a) for a in GRID for e in range(1, 6)) and word(0) == 'even' and word(-6) == 'even' and word(-7) == 'odd')
t = example(4, 'A')
says('rule 4 ex A', t, r'$7 + 9 = 16$ is %s' % word(7 + 9), r'$7 \cdot 9 = 63$ is %s' % word(63), r'$7 \cdot 8 = 56$ is %s' % word(56))
t = example(4, 'B')
says('rule 4 ex B', t, 'If $n$ is odd, is $3n + 1$ even or odd?', 'an odd integer plus $1$ is even', '$3(5) + 1 = 16$')
ok('rule 4 ex B: 3n + 1 is even for every odd n', parities('3n + 1', n='odd') == {'even'} and parities('3n', n='odd') == {'odd'})
t = example(4, 'C'); five = ints(t)[:5]
says('rule 4 ex C', t, 'A sum of five odd integers is odd', '$1 + 3 + 5 + 7 + 9 = 25$')
ok('rule 4 ex C: a sum of five odd integers is odd', all(word(sum(v)) == 'odd' for v in itertools.product((-3, 1, 5, 7), repeat=5)) and word(25) == 'odd')
t = example(4, 'D')
says('rule 4 ex D', t, 'If the product $ab$ of two integers is odd, then $a$ and $b$ are both odd, so the sum $a + b$ is even')
ok('rule 4 ex D: an odd product means two odd integers and an even sum', all(word(a) == word(b) == 'odd' and word(a + b) == 'even' for a in GRID for b in GRID if word(a * b) == 'odd'))
t = example(4, 'E')
says('rule 4 ex E', t, 'the value of $n^2 + n$ is even', '$n^2 + n = n(n + 1)$')
ok('rule 4 ex E: n^2 + n is even for every integer n', parities('n^2 + n', n='any') == {'even'})
says('rule 4 note', t, r'$12 \div 4 = 3$ is %s' % word(3), r'$12 \div 2 = 6$ is %s' % word(6), r'$12 \div 8$ is not an integer')
ok('rule 4 note: 12 divided by 8 is not an integer', 12 % 8 != 0)

# Rule 5
t = rule_text(5)
ok('rule 5: the listed rational numbers are rational and the listed irrational numbers are not',
   all(rational(f_) for f_ in ('-4', r'\dfrac{3}{8}', '0.75', r'0.\overline{3}')) and not any(rational(f_) for f_ in (r'\sqrt{2}', r'\sqrt{5}', r'\pi')))
says('rule 5', t, r'$-4$, &nbsp; $\dfrac{3}{8}$, &nbsp; $0.75$, &nbsp; $0.\overline{3}$', r'$\sqrt{2}$, &nbsp; $\sqrt{5}$, &nbsp; $\pi$',
     r'the number $\sqrt{n}$ is rational only when $n$ is a perfect square')
ok('rule 5: a square root of a positive integer is rational only for a perfect square, up to 400', all(bool(sp.sqrt(n).is_rational) == (math.isqrt(n) ** 2 == n) for n in range(1, 401)))
t = example(5, 'A')
says('rule 5 ex A', t, r'$\sqrt{49} = 7$ is rational', r'$\sqrt{50}$ is irrational', 'because $50$ is between the perfect squares $49$ and $64$', r'$\sqrt{50} = 5\sqrt{2}$')
ok('rule 5 ex A: 49 and 64 are the squares on either side of 50', math.isqrt(50) ** 2 == 49 and (math.isqrt(50) + 1) ** 2 == 64 and not rational(r'\sqrt{50}'))
approx('rule 5 ex A', sp.sqrt(50), '7.07', 2, t)
t = example(5, 'B')
says('rule 5 ex B', t, r'$0.125 = \dfrac{1}{8}$', r'$0.\overline{3} = \dfrac{1}{3}$')
ok('rule 5 ex B: one third is 0.333... to 30 places', str(sp.N(R(1, 3), 30))[:22] == '0.' + '3' * 20)
t = example(5, 'C')
says('rule 5 ex C', t, r'$\sqrt{2} \cdot \sqrt{8} = \sqrt{16} = 4$')
ok('rule 5 ex C: both factors are irrational and the product is rational', not rational(r'\sqrt{2}') and not rational(r'\sqrt{8}') and rational(r'\sqrt{2} \cdot \sqrt{8}'))
t = example(5, 'D')
says('rule 5 ex D', t, r'The number $3 + \sqrt{5}$ is irrational', r'$(3 + \sqrt{5})(3 - \sqrt{5})$ $= 9 - 5 = 4$ is rational')
ok('rule 5 ex D: 3 plus the square root of 5 is irrational', not rational(r'3 + \sqrt{5}') and sp.expand(to_obj(r'(3 + \sqrt{5})(3 - \sqrt{5})')) == 4)
t = example(5, 'E'); x_v = to_obj(r'0.\overline{27}')
says('rule 5 ex E', t, r'let $x = 0.\overline{27}$', r'$100x = 27.\overline{27}$', '$99x = 27$', r'$x = \dfrac{27}{99} = \dfrac{%d}{%d}$' % (x_v.p, x_v.q))
ok('rule 5 ex E: 3/11 is 0.2727... to 30 places', x_v == R(3, 11) and str(sp.N(x_v, 30))[:22] == '0.' + '27' * 10)
KNOWN['rule 5 ex E'] = [{'x': x_v}]
says('rule 5 note', t, r'The fraction $\dfrac{22}{7}$ is close to $\pi$, but the two numbers are not equal')
ok('rule 5 note: 22/7 is rational, pi is not, and they differ', rational(r'\dfrac{22}{7}') and not rational(r'\pi') and abs(float(R(22, 7) - sp.pi)) > 0.001)

# Rule 6
t = rule_text(6)
ok('rule 6: the sum of an odd number of consecutive integers is the middle one times the count', all(sum(range(a, a + c)) == (a + c // 2) * c for a in GRID for c in (1, 3, 5, 7, 9)))
ok('rule 6: the integers from a through b number b - a + 1', all(len(range(a, b + 1)) == b - a + 1 for a in GRID for b in GRID if b >= a))
ok('rule 6: the sum of evenly spaced numbers is (first + last) times the count over 2', all(sum(range(a, a + c * d, d)) * 2 == (a + a + (c - 1) * d) * c for a in GRID for c in range(1, 9) for d in (1, 2, 3)))
says('rule 6', t, r'the integers from $a$ through $b$ number $b - a + 1$', r'$n$, &nbsp; $n + 2$, &nbsp; $n + 4$, and so on')


def consecutive(total, count, gap=1, kind=None):
    """Every run of `count` integers with the given gap and sum (and parity, if one is named)."""
    return [list(range(a, a + count * gap, gap)) for a in range(-500, 500) if sum(range(a, a + count * gap, gap)) == total and (kind is None or word(a) == kind)]


t = example(6, 'A'); (run,) = consecutive(72, 3)
says('rule 6 ex A', t, 'Three consecutive integers have a sum of $72$', '$n + (n + 1) + (n + 2) = 72$', '$3n + 3 = 72$', '$n = %d$' % run[0], 'The integers are $%d$, $%d$ and $%d$' % tuple(run), r'$72 \div 3 = %d$' % run[1])
KNOWN['rule 6 ex A'] = [{'n': run[0]}]
t = example(6, 'B'); (run,) = consecutive(57, 3, 2, 'odd')
says('rule 6 ex B', t, 'Three consecutive odd integers have a sum of $57$', '$n + (n + 2) + (n + 4) = 57$', '$3n + 6 = 57$', '$n = %d$' % run[0], 'The integers are $%d$, $%d$ and $%d$' % tuple(run))
KNOWN['rule 6 ex B'] = [{'n': run[0]}]
t = example(6, 'C'); a_, b_ = ints(t)[:2]
says('rule 6 ex C', t, 'The integers from $15$ through $40$ number $40 - 15 + 1 = %d$' % len(range(a_, b_ + 1)), 'Subtracting alone gives $%d$' % (b_ - a_))
t = example(6, 'D'); a_, b_ = ints(t)[:2]
says('rule 6 ex D', t, 'The sum of the integers from $1$ through $20$ is', r'$\dfrac{(1 + 20) \cdot 20}{2} = %d$' % sum(range(a_, b_ + 1)))
t = example(6, 'E'); n_ = ints(t)[0]; (pr,) = [(a, a + 1) for a in range(1, n_) if a * (a + 1) == n_]
says('rule 6 ex E', t, 'The product of two consecutive positive integers is $156$', 'between $12^2 = 144$ and $13^2 = 169$', 'so try $%d$ and $%d$' % pr, r'$%d \cdot %d = 156$' % pr)
ok('rule 6 ex E: 156 is between the two squares', 12 ** 2 < n_ < 13 ** 2 and pr == (12, 13))

# Rule 7
star, oplus = OPS[0][2], OPS[3][2]
t = rule_text(7)
says('rule 7 ex A', example(7, 'A'), r'Let $a \star b = a^2 - b$', r'$5 \star 3 = 5^2 - 3 = %d$' % star(5, 3))
says('rule 7 ex B', example(7, 'B'), r'$3 \star 5 = 3^2 - 5 = %d$' % star(3, 5), 'Switching the two numbers changed the result')
ok('rule 7 ex B: the two orders give different values', star(5, 3) != star(3, 5))
says('rule 7 ex C', example(7, 'C'), r'Let $a \oplus b = 2a + 3b$', r'$4 \oplus (-2) = 2(4) + 3(-2) = %d$' % oplus(4, -2))
says('rule 7 ex D', example(7, 'D'), r'find $(1 \oplus 2) \oplus 3$', r'$1 \oplus 2 = 2(1) + 3(2) = %d$' % oplus(1, 2), r'$%d \oplus 3 = 2(8) + 3(3) = %d$' % (oplus(1, 2), oplus(oplus(1, 2), 3)))
(x_v,) = solve_op(oplus, 5, 21)
says('rule 7 ex E', example(7, 'E'), r'solve $x \oplus 5 = 21$', '$2x + 15 = 21$', 'so $x = %d$' % x_v)
OP_KNOWN['rule 7 ex E'] = [{'x': x_v}]; KNOWN['rule 7 ex E'] = [{'x': x_v}]

# Rule 8
t = example(8, 'A'); n_, d_ = ints(t)[:2]; q_, r_ = divmod(n_, d_)
says('rule 8 ex A', t, '$47$ divided by $6$ is $%d$ with remainder $%d$' % (q_, r_), r'$47 = 6 \cdot %d + %d$' % (q_, r_))
t = example(8, 'B'); CYC = 'ABCDE'; n_ = ints(t)[0]; q_, r_ = divmod(n_, len(CYC))
says('rule 8 ex B', t, 'The letters A, B, C, D, E repeat in that order', 'position $43$', r'$43 = 5 \cdot %d + %d$' % (q_, r_), 'eight full cycles end at position $%d$' % (len(CYC) * q_),
     'position $43$ holds the third letter, %s' % (CYC * 10)[n_ - 1])
ok('rule 8 ex B: the letter in position 43 is C', (n_, q_, r_) == (43, 8, 3) and (CYC * 10)[42] == 'C' == CYC[r_ - 1])
t = example(8, 'C'); DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']; n_ = ints(t)[0]; q_, r_ = divmod(n_, 7)
says('rule 8 ex C', t, 'Today is Tuesday', '$100$ days from now', r'$100 = 7 \cdot %d + %d$' % (q_, r_), 'fourteen full weeks pass and $%d$ days are left over' % r_,
     'The day is %s' % DAYS[(DAYS.index('Tuesday') + n_) % 7])
ok('rule 8 ex C: 100 days after a Tuesday is a Thursday', (q_, r_) == (14, 2) and DAYS[(1 + 100) % 7] == 'Thursday')
t = example(8, 'D'); cyc = [7 ** e % 10 for e in range(1, 5)]
says('rule 8 ex D', t, 'What is the units digit of $7^{30}$?', '$7^1 = 7$, $7^2 = 49$, $7^3 = 343$ and $7^4 = 2{,}401$', 'end in $%d$, $%d$, $%d$ and $%d$' % tuple(cyc),
     r'$30 = 4 \cdot %d + %d$' % divmod(30, 4), 'the units digit is the second one in the cycle, $%d$' % (7 ** 30 % 10))
ok('rule 8 ex D: the units digits of the powers of 7 repeat every 4, and 7^30 ends in 9', all(7 ** e % 10 == cyc[(e - 1) % 4] for e in range(1, 60)) and 7 ** 30 % 10 == 9 == cyc[30 % 4 - 1])
t = example(8, 'E')
says('rule 8 ex E', t, 'leaves a remainder of $3$ when it is divided by $5$', 'when $2n$ is divided by $5$', 'Test with $n = 8$', r'$2(8) = 16 = 5 \cdot 3 + 1$', 'so the remainder is $1$')
ok('rule 8 ex E: 2n leaves a remainder of 1 for every such n, and 8 is one of them', all(2 * n % 5 == 1 for n in range(3, 500, 5)) and 8 % 5 == 3)
KNOWN['rule 8 ex E'] = [{'n': 8}]
t = rule_text(8)
says('rule 8 note', t, r'$47 \div 6$ shows as about $7.83$', r'$47 - 6 \cdot 7 = 5$')
approx('rule 8 note', R(47, 6), '7.83', 2, t)

# Common mistakes
t = mistake_text(1); p10 = [v for v in range(10) if prime(v)]
says('mistake 1', t, 'The prime numbers less than $10$ are $2$, $3$, $5$ and $7$', 'That is $%d$ primes, not $5$' % len(p10), r'$9 = 3 \cdot 3$ is not prime either')
ok('mistake 1: four primes below 10', p10 == [2, 3, 5, 7])
t = mistake_text(2)
says('mistake 2', t, 'The factor pairs of $48$ are %s and %s' % (', '.join(pair_list(48)[:-1]), pair_list(48)[-1]), 'so $48$ has $%d$ positive factors' % len(factors(48)), r'a pair such as $3 \cdot 16$')
t = mistake_text(3)
says('mistake 3', t, 'For $6$ and $8$, the GCF is $%d$ and the LCM is $%d$' % (gcf(6, 8), lcm(6, 8)))
t = mistake_text(4)
says('mistake 4', t, r'$6 \cdot 8 = 48$ is a common multiple of $6$ and $8$', 'the least common multiple is $%d$' % lcm(6, 8))
ok('mistake 4: the product is the LCM only when no prime is shared, for every pair up to 60', all((a * b == lcm(a, b)) == (gcf(a, b) == 1) for a in range(1, 61) for b in range(1, 61)))
says('mistake 5', mistake_text(5), r'Zero is even, because $0 = 2 \cdot 0$', 'The integer $-3$ is odd, because $-3 = 2(-2) + 1$')
says('mistake 6', mistake_text(6), r'$\sqrt{144} = 12$ and $\sqrt{\dfrac{9}{16}} = \dfrac{3}{4}$ are rational')
ok('mistake 6: both square roots are rational', rational(r'\sqrt{144}') and rational(r'\sqrt{\dfrac{9}{16}}'))
t = mistake_text(7); odd3 = ints(t)[-6:-3]
says('mistake 7', t, 'Three consecutive odd integers are $n$, $n + 2$ and $n + 4$, such as $11$, $13$ and $15$')
ok('mistake 7: 11, 13 and 15 are consecutive odd integers', [11, 13, 15] in consecutive(39, 3, 2, 'odd'))
says('mistake 8', mistake_text(8), r'With $a \star b = a^2 - b$', r'the value of $2 \star 7$ is $2^2 - 7 = %d$' % star(2, 7), r'the value of $7 \star 2$ is $7^2 - 2 = %d$' % star(7, 2))

# ───────────────────────── 5. worked steps and their quick checks ─────────────────────────
s = S[0]; n_ = ints(s['prob'])[0]; fs = factors(n_); six = [v for v in fs if v % 6 == 0]
says('step 1', s['prob'], 'How many positive factors does $90$ have?', 'How many of those factors are multiples of $6$?')
says('step 1', s['sol'], '%s and %s' % (', '.join(pair_list(n_)[:-1]), pair_list(n_)[-1]), 'The numbers $4$, $7$ and $8$ do not divide $90$', 'Six pairs give $%d$ positive factors' % len(fs),
     'those are %s and $%d$, which is $%d$ factors' % (', '.join('$%d$' % v for v in six[:-1]), six[-1], len(six)))
ok('step 1: 90 has six pairs, 4, 7 and 8 are the numbers below 9 that do not divide it', len(pairs(n_)) == 6 and [v for v in range(1, 10) if n_ % v] == [4, 7, 8] and len(fs) == 12 and six == [6, 18, 30, 90])
says('step 1 trap', s['trap'], 'answering $%d$' % len(pairs(n_)), 'six pairs give $%d$ factors' % len(fs), r'such as $6 \cdot 6$ for $36$')
mq = s['micro']; n_ = ints(mq['q'])[0]
typed('step 1 quick check', mq['accept'], len(factors(n_)), ['6.0'], ['3', '5', '7'])
says('step 1 quick check', mq['exp'], 'The factor pairs are %s and %s' % (', '.join(pair_list(n_)[:-1]), pair_list(n_)[-1]), 'which gives $%d$ factors' % len(factors(n_)))

s = S[1]; n_ = ints(s['prob'])[0]; leaves = B.tree_leaves(B.TREE_180); distinct = [p for p, _ in pf(n_)]
ok('step 2: the tree is the tree of the number in the question', n_ == 180 == B.TREE_180[0])
says('step 2', s['sol'], 'the tree ends in the primes %s and $%d$' % (', '.join('$%d$' % p for p in leaves[:-1]), leaves[-1]), 'Two $2$s, two $3$s and one $5$', '$180 = %s$' % pf_tex(n_),
     'The different prime factors are $2$, $3$ and $5$', '$%s = %d$' % (' + '.join(str(p) for p in distinct), sum(distinct)),
     '$(2 + 1)(2 + 1)(1 + 1) = %d$ positive factors' % len(factors(n_)))
ok('step 2: 180 has 18 factors and its different primes add to 10', len(factors(n_)) == 18 and sum(distinct) == 10 and pf(n_) == [(2, 2), (3, 2), (5, 1)])
says('step 2 trap', s['trap'], '$%s = %d$' % (' + '.join(str(p) for p in leaves), sum(leaves)), 'each prime counts once')
mq = s['micro']; n_ = ints(mq['q'])[0]
typed('step 2 quick check', mq['accept'], pf(n_)[-1][0], [], ['3', '9', '63', '2'])
says('step 2 quick check', mq['exp'], r'$126 = 2 \cdot 63 = %s$' % pf_tex(n_), 'the largest prime factor is $%d$' % pf(n_)[-1][0])

s = S[2]; a_, b_ = ints(s['prob'])[:2]; l_, g_ = lcm(a_, b_), gcf(a_, b_)
says('step 3', s['prob'], 'leave a station at 8:00 a.m.', 'every $18$ minutes', 'every $30$ minutes', '$18$ roses and $30$ tulips', 'identical bouquets that use every flower')
says('step 3', s['sol'], '$18 = %s$ and $30 = %s$' % (pf_tex(a_), pf_tex(b_)), r'$2 \cdot 3^2 \cdot 5 = %d$' % l_, 'The buses are together $%d$ minutes after 8:00 a.m., at %d:%02d a.m.' % (l_, 8 + l_ // 60, l_ % 60),
     r'$2 \cdot 3 = %d$' % g_, 'The florist can make $%d$ bouquets, each with $%d$ roses and $%d$ tulips' % (g_, a_ // g_, b_ // g_), r'$6 \cdot 90 = 540$ and $18 \cdot 30 = 540$')
ok('step 3: the buses first meet again after 90 minutes; 6 is the most bouquets', (a_, b_, l_, g_) == (18, 30, 90, 6) and [t_ for t_ in range(1, 91) if t_ % 18 == 0 and t_ % 30 == 0] == [90])
says('step 3 trap', s['trap'], r'Multiplying $18 \cdot 30 = %d$' % (a_ * b_), 'They are also together after $%d$ minutes' % l_)
mq = s['micro']; a_, b_ = ints(mq['q'])[:2]
typed('step 3 quick check', mq['accept'], lcm(a_, b_), [], ['3', '108', '72'])
says('step 3 quick check', mq['exp'], '$9 = %s$ and $12 = %s$' % (pf_tex(9), pf_tex(12)), r'the LCM is $2^2 \cdot 3^2 = %d$' % lcm(a_, b_))

s = S[3]; exprs = formulas(plain(s['prob']))[1:]
ok('step 4: the three expressions', exprs == ['n^2 + 2', '3n + 5', 'n(n + 2)'], exprs)
got = [parities(e_, n='odd') for e_ in exprs]
ok('step 4: for odd n the three expressions are odd, even and odd', got == [{'odd'}, {'even'}, {'odd'}], got)
says('step 4', s['sol'], '<strong>Step 1: $n^2 + 2$.</strong> A power of an odd integer is odd, and odd plus even is odd. This one is odd.',
     '<strong>Step 2: $3n + 5$.</strong> $3n$ is odd times odd, which is odd, and odd plus odd is even. This one is even.',
     '<strong>Step 3: $n(n + 2)$.</strong> $n + 2$ is odd plus even, which is odd, and odd times odd is odd. This one is odd.',
     '$3^2 + 2 = 11$', '$3(3) + 5 = 14$', '$3(3 + 2) = 15$', 'Only $3n + 5$ must be even')
says('step 4 trap', s['trap'], 'Since $n^2$ is odd, $n^2 + 2$ is odd too')
mq = s['micro']; lst = ints(mq['q']); ev = [v for v in lst if v % 2 == 0]
ok('step 4 quick check: five integers', lst == [14, 27, 0, -6, 35], lst)
typed('step 4 quick check', mq['accept'], len(ev), [], ['2', '1', '4'])
says('step 4 quick check', mq['exp'], 'The even ones are %s and $%d$' % (', '.join('$%d$' % v for v in ev[:-1]), ev[-1]))

s = S[4]; five = formulas(plain(s['prob']))
ok('step 5: the five numbers', five == [r'\sqrt{81}', r'\sqrt{18}', r'0.\overline{6}', r'\dfrac{22}{7}', r'\pi'], five)
kinds = [rational(f_) for f_ in five]
ok('step 5: rational, irrational, rational, rational, irrational', kinds == [True, False, True, True, False], kinds)
says('step 5', s['prob'], 'How many of these five numbers are rational')
says('step 5', s['sol'], r'$\sqrt{81} = 9$ is rational', 'The number $18$ is between the perfect squares $16$ and $25$', r'so $\sqrt{18} = 3\sqrt{2}$ is irrational', r'$0.\overline{6}$ repeats, so it is rational',
     r'It equals $\dfrac{2}{3}$', r'$\dfrac{22}{7}$ is a fraction of two integers, so it is rational', r'$\pi$ is irrational',
     r'$\sqrt{81}$, $0.\overline{6}$ and $\dfrac{22}{7}$ are rational, which is $%d$ numbers' % sum(kinds))
ok('step 5: 16 and 25 are the squares on either side of 18, and 0.666... is two thirds', math.isqrt(18) ** 2 == 16 and (math.isqrt(18) + 1) ** 2 == 25 and to_obj(r'0.\overline{6}') == R(2, 3))
approx('step 5 trap', R(22, 7), '3.1429', 4, s['trap']); approx('step 5 trap', sp.pi, '3.1416', 4, s['trap'])
says('step 5 trap', s['trap'], r'$\dfrac{22}{7}$ is rational')
mq = s['micro']; roots = formulas(plain(mq['q']))
ok('step 5 quick check: four square roots', roots == [r'\sqrt{4}', r'\sqrt{8}', r'\sqrt{16}', r'\sqrt{32}'], roots)
typed('step 5 quick check', mq['accept'], sum(rational(f_) for f_ in roots), [], ['1', '3', '4'])
says('step 5 quick check', mq['exp'], r'$\sqrt{4} = 2$ and $\sqrt{16} = 4$ are rational', 'The numbers $8$ and $32$ are not perfect squares')
ok('step 5 quick check: which are rational', [rational(f_) for f_ in roots] == [True, False, True, False])

s = S[5]; tot = ints(s['prob'])[0]; (run,) = consecutive(tot, 4, 2, 'even')
says('step 6', s['prob'], 'The sum of four consecutive even integers is $108$', 'What is the largest of the four integers?')
says('step 6', s['sol'], '$n$, $n + 2$, $n + 4$ and $n + 6$', '$n + (n + 2) + (n + 4) + (n + 6) = 108$', '$4n + 12 = 108$', '$4n = 96$', 'so $n = %d$' % run[0],
     'The integers are $%d$, $%d$, $%d$ and $%d$, and the largest is $%d$' % (tuple(run) + (run[-1],)), '$%s = 108$' % ' + '.join(str(v) for v in run))
says('step 6 trap', s['trap'], 'Stopping at $n = %d$' % run[0], 'the largest, $n + 6 = %d$' % run[-1])
KNOWN['step 6 sol'] = [{'n': run[0]}]; KNOWN['step 6 trap'] = [{'n': run[0]}]
mq = s['micro']; tot = ints(mq['q'])[0]; (run,) = consecutive(tot, 3)
typed('step 6 quick check', mq['accept'], run[0], [], ['32', '33', '30'])
says('step 6 quick check', mq['q'] + mq['exp'], 'The sum of three consecutive integers is $96$. The smallest of the three is', '$n + (n + 1) + (n + 2) = 96$', '$3n + 3 = 96$', 'so $n = %d$' % run[0],
     'The integers are $%d$, $%d$ and $%d$' % tuple(run))
KNOWN['step 6 quick check'] = [{'n': run[0]}]

s = S[6]; dia = op_for('step 7 sol')[1]
says('step 7', s['prob'], r'by $a \diamond b = ab - 2b$', r'What is $6 \diamond 4$?', r'What is $4 \diamond 6$?', r'For what value of $x$ is $x \diamond 5 = 35$?')
(x_v,) = solve_op(dia, 5, 35)
says('step 7', s['sol'], r'$6 \diamond 4 = 6(4) - 2(4) = %d$' % dia(6, 4), r'$4 \diamond 6 = 4(6) - 2(6) = %d$' % dia(4, 6), r'$x \diamond 5 = 5x - 10$', 'Set $5x - 10 = 35$', '$5x = 45$', '$x = %d$' % x_v)
ok('step 7: the two orders give different values', dia(6, 4) != dia(4, 6))
for lab_ in ('step 7 prob', 'step 7 sol'):
    OP_KNOWN[lab_] = [{'x': x_v}]; KNOWN[lab_] = [{'x': x_v}]
mq = s['micro']; tri = op_for('step 7 quick check')[1]
says('step 7 quick check', mq['q'] + mq['exp'], r'If $a \triangle b = 3a - b$, then $7 \triangle 4 =$', r'$7 \triangle 4 = 3(7) - 4 = %d$' % tri(7, 4))
typed('step 7 quick check', mq['accept'], tri(7, 4), [], ['5', '25', '21'])
ok('step 7 quick check: the other order is not accepted', not answer_matches(str(tri(4, 7)), mq['accept']))

s = S[7]; COLORS = ['red', 'green', 'blue', 'yellow']; n_ = ints(s['prob'])[0]; q_, r_ = divmod(n_, 4); lights = [COLORS[k % 4] for k in range(n_)]
says('step 8', s['prob'], 'repeats four colors in this order: red, green, blue, yellow', 'The first light is red', 'What color is light number $150$?', 'How many of the first $150$ lights are red?')
says('step 8', s['sol'], r'$150 = 4 \cdot %d + %d$' % (q_, r_), 'there are $%d$ full cycles and $%d$ more lights' % (q_, r_), 'A remainder of $2$ means the second color, so light number $150$ is %s' % lights[-1],
     'The $2$ extra lights are red and green', '$%d + 1 = %d$ red lights' % (q_, lights.count('red')))
ok('step 8: light 150 is green and 38 lights are red', lights[-1] == 'green' and lights.count('red') == 38 and (q_, r_) == (37, 2))
says('step 8 trap', s['trap'], 'seeing $37.5$', 'half of $4$ lights is $2$ lights', r'$150 - 4 \cdot 37 = 2$')
ok('step 8 trap: 150 divided by 4 is 37.5', R(150, 4) == R(75, 2))
mq = s['micro']; n_, d_ = ints(mq['q'])[:2]
typed('step 8 quick check', mq['accept'], n_ % d_, [], ['8', '3', '0.29'])
says('step 8 quick check', mq['exp'], r'$58 = 7 \cdot %d + %d$' % divmod(n_, d_))

# the rule line on each step card repeats a line of its rule
says('step 2 card', S[1]['rule'], '$1$ is not prime', '$2$ is the only even prime')
says('step 5 card', S[4]['rule'], r'$\sqrt{n}$ is rational only when $n$ is a perfect square')
says('step 6 card', S[5]['rule'], 'consecutive integers: $n$, $n + 1$, $n + 2$', 'consecutive even or odd: $n$, $n + 2$, $n + 4$')
says('step 8 card', S[7]['rule'], r'$n = d \cdot q + r$')

# ───────────────────────── 6. Skill Practice ─────────────────────────
def item(sec, k):
    return FL['ABCDE'.index(sec)]['items'][k - 1]


it = item('A', 1); n_ = ints(it['q'])[0]
typed('skill A1', it['accept'], len(factors(n_)), [], ['4', '7', '9'])
says('skill A1', it['exp'], 'The factor pairs are %s and %s' % (', '.join(pair_list(n_)[:-1]), pair_list(n_)[-1]), 'which gives $%d$ factors' % len(factors(n_)))
it = item('A', 2); d_, a_, b_ = ints(it['q'])[:3]; k_ = len([v for v in range(a_, b_ + 1) if v % d_ == 0])
typed('skill A2', it['accept'], k_, [], ['12.5', '13', '11'])
says('skill A2', it['exp'], r'$8 \cdot %d = %d$' % (k_, d_ * k_), r'$8 \cdot %d = %d$' % (k_ + 1, d_ * (k_ + 1)), 'there are $%d$ multiples' % k_)
it = item('A', 3); opts_ = [int(o.strip('$')) for o in it['opts']]; (pr,) = [v for v in opts_ if prime(v)]
mc('skill A3', it['opts'], it['correct'], pr)
says('skill A3', it['exp'], '$59$ is not divisible by $2$, $3$, $5$ or $7$', '$11^2 = 121$ is larger than $59$', 'so $59$ is prime', *['$%d = %s$' % (v, t_) for v, t_ in ((51, r'3 \cdot 17'), (57, r'3 \cdot 19'), (63, r'7 \cdot 9'))])
ok('skill A3: 2, 3, 5 and 7 are the primes to try for 59', [p for p in range(2, 59) if prime(p) and p * p <= 59] == [2, 3, 5, 7] and all(not prime(v) for v in (51, 57, 63)))
it = item('A', 4); n_ = ints(it['q'])[0]; distinct = [p for p, _ in pf(n_)]
typed('skill A4', it['accept'], sum(distinct), [], ['7', '70', '15'])
says('skill A4', it['exp'], '$70 = %s$' % pf_tex(n_), '$%s = %d$' % (' + '.join(str(p) for p in distinct), sum(distinct)))

it = item('B', 1); a_, b_ = ints(it['q'])[:2]
typed('skill B1', it['accept'], gcf(a_, b_), [], ['108', '9', '6'])
says('skill B1', it['exp'], '$36 = %s$ and $54 = %s$' % (pf_tex(a_), pf_tex(b_)), r'$2 \cdot 3^2 = %d$' % gcf(a_, b_))
it = item('B', 2); a_, b_ = ints(it['q'])[:2]
typed('skill B2', it['accept'], lcm(a_, b_), [], ['5', '150', '60'])
says('skill B2', it['exp'], '$10 = %s$ and $15 = %s$' % (pf_tex(a_), pf_tex(b_)), r'the LCM is $2 \cdot 3 \cdot 5 = %d$' % lcm(a_, b_))
it = item('B', 3); fr = F(45, 75)
says('skill B3', it['q'] + it['exp'], r'When $\dfrac{45}{75}$ is written in lowest terms, its denominator is', 'The GCF of $45$ and $75$ is $%d$' % gcf(45, 75), r'gives $\dfrac{%d}{%d}$' % (fr.numerator, fr.denominator))
typed('skill B3', it['accept'], fr.denominator, [], ['3', '75', '15'])
it = item('B', 4); a_, b_ = ints(it['q'])[:2]
typed('skill B4', it['accept'], lcm(a_, b_), [], ['112', '2', '22'])
says('skill B4', it['q'] + it['exp'], 'A bell rings every $8$ minutes and a light flashes every $14$ minutes', '$8 = %s$ and $14 = %s$' % (pf_tex(a_), pf_tex(b_)), r'the LCM is $2^3 \cdot 7 = %d$' % lcm(a_, b_))

it = item('C', 1)
got = which_parity('skill C1', it['opts'], it['correct'], 'odd', n='any')
says('skill C1', it['q'] + it['exp'], 'which expression is odd for every value of $n$?', '$2n$ is even for every integer $n$, so $2n + 1$ is odd', 'The values of $n + 1$ and $3n$ can be even or odd')
ok('skill C1: 2n is always even, and n + 1 and 3n take both parities', got[0] == {'even'} and got[2] == got[3] == {'even', 'odd'}, got)
it = item('C', 2)
got = which_parity('skill C2', it['opts'], it['correct'], 'odd', a='even', b='odd')
says('skill C2', it['q'] + it['exp'], 'The integer $a$ is even and the integer $b$ is odd. Which of these is odd?', 'so $a + b$ is odd', 'The other three are even')
ok('skill C2: the other three are always even', [g_ for k_, g_ in enumerate(got) if k_ != it['correct']] == [{'even'}] * 3, got)
it = item('C', 3)
mc('skill C3', it['opts'], it['correct'], None)
kinds = [rational(formulas(o)[0]) for o in it['opts']]
ok('skill C3: only the keyed choice is irrational', kinds == [k_ != it['correct'] for k_ in range(4)], kinds)
says('skill C3', it['exp'], r'$\sqrt{27} = 3\sqrt{3}$ is irrational', r'$\sqrt{121} = 11$', r'$\sqrt{0.25} = 0.5$', r'$0.\overline{45}$ is a repeating decimal')
it = item('C', 4)
typed('skill C4', it['accept'], to_obj(r'\sqrt{12} \cdot \sqrt{3}'), [], ['36', '3.46', '15'])
says('skill C4', it['q'] + it['exp'], r'$\sqrt{12} \cdot \sqrt{3} =$', r'$\sqrt{12} \cdot \sqrt{3} = \sqrt{36} = 6$')
ok('skill C4: both factors are irrational', not rational(r'\sqrt{12}') and not rational(r'\sqrt{3}'))

it = item('D', 1); tot = ints(it['q'])[0]; (run,) = consecutive(tot, 3)
typed('skill D1', it['accept'], run[-1], [], ['21', '20', '63'])
says('skill D1', it['q'] + it['exp'], 'The sum of three consecutive integers is $63$. The largest of the three is', r'$63 \div 3 = %d$' % run[1], 'the integers are $%d$, $%d$ and $%d$' % tuple(run))
it = item('D', 2); tot = ints(it['q'])[0]; (run,) = consecutive(tot, 2, 2, 'odd')
typed('skill D2', it['accept'], run[0], [], ['25', '24', '23.5'])
says('skill D2', it['q'] + it['exp'], 'The sum of two consecutive odd integers is $48$. The smaller one is', '$n + (n + 2) = 48$', '$2n = 46$', 'so $n = %d$' % run[0], 'The integers are $%d$ and $%d$' % tuple(run))
KNOWN['skill D2'] = [{'n': run[0]}]
it = item('D', 3); a_, b_ = ints(it['q'])[:2]
typed('skill D3', it['accept'], len(range(a_, b_ + 1)), [], ['55', '54', '57'])
says('skill D3', it['q'] + it['exp'], 'The number of integers from $25$ through $80$, counting both ends, is', '$80 - 25 + 1 = %d$' % len(range(a_, b_ + 1)))
it = item('D', 4); a_, b_ = ints(it['q'])[:2]
typed('skill D4', it['accept'], sum(range(a_, b_ + 1)), [], ['435', '930', '31'])
says('skill D4', it['q'] + it['exp'], 'The sum of the integers from $1$ through $30$ is', r'$\dfrac{(1 + 30) \cdot 30}{2} = %d$' % sum(range(a_, b_ + 1)))

it = item('E', 1); fn = op_for('skill E1')[1]
typed('skill E1', it['accept'], fn(3, 4), [], [str(fn(4, 3)), '14', '10'])
says('skill E1', it['q'] + it['exp'], r'If $a \star b = 2a + b^2$, then $3 \star 4 =$', r'$3 \star 4 = 2(3) + 4^2 = %d$' % fn(3, 4))
it = item('E', 2); fn = op_for('skill E2')[1]; v_ = fn(F(7), F(3))
typed('skill E2', it['accept'], v_, ['10/4', '2.50'], ['2/5', '0.4', '-2.5', '4/10'])
says('skill E2', it['q'] + it['exp'], r'If $x \odot y = \dfrac{x + y}{x - y}$, then $7 \odot 3 =$', r'$7 \odot 3 = \dfrac{7 + 3}{7 - 3} = \dfrac{10}{4} = \dfrac{%d}{%d}$' % (v_.numerator, v_.denominator))
it = item('E', 3); n_, d_ = ints(it['q'])[:2]
typed('skill E3', it['accept'], n_ % d_, [], ['11', '0', '9'])
says('skill E3', it['q'] + it['exp'], 'The remainder when $100$ is divided by $9$ is', r'$100 = 9 \cdot %d + %d$' % divmod(n_, d_))
it = item('E', 4); cyc = [3 ** e % 10 for e in range(1, 5)]
typed('skill E4', it['accept'], 3 ** 10 % 10, [], ['3', '7', '1', '59049'])
says('skill E4', it['q'] + it['exp'], 'The units digit of $3^{10}$ is', '$3^1 = 3$, $3^2 = 9$, $3^3 = 27$ and $3^4 = 81$', 'end in $%d$, $%d$, $%d$ and $%d$' % tuple(cyc), r'$10 = 4 \cdot %d + %d$' % divmod(10, 4),
     'the units digit is the second one in the cycle, $%d$' % (3 ** 10 % 10))
ok('skill E4: the units digits of the powers of 3 repeat every 4', all(3 ** e % 10 == cyc[(e - 1) % 4] for e in range(1, 60)) and cyc[10 % 4 - 1] == 9)

# ───────────────────────── 7. ACT-Style Practice ─────────────────────────
q = G[0]; a_, b_ = ints(q['stem'])[:2]; between = [v for v in range(a_ + 1, b_) if prime(v)]
mc('practice 1', q['options'], q['correct'], len(between))
left1 = [v for v in range(a_ + 1, b_) if v % 2 and v % 5]; out3 = [v for v in left1 if v % 3 == 0]
says('practice 1', q['stem'] + q['sol'], 'How many prime numbers are there between $20$ and $40$?', 'the integers from $%d$ through $%d$' % (a_ + 1, b_ - 1),
     'that leaves %s and $%d$' % (', '.join('$%d$' % v for v in left1[:-1]), left1[-1]), '%s and $%d$' % (', '.join('$%d$' % v for v in out3[:-1]), out3[-1]),
     '%s and $%d$ are not divisible by $2$, $3$ or $5$' % (', '.join('$%d$' % v for v in between[:-1]), between[-1]), '$7^2 = 49$ is larger than each of them', 'There are $%d$ primes' % len(between))
ok('practice 1: the four primes are what is left', [v for v in left1 if v not in out3] == between == [23, 29, 31, 37])
says('practice 1 trap', q['trap'], r'$39 = 3 \cdot 13$', r'$27 = 3 \cdot 9$', 'often $37$ or $23$')

q = G[1]; v3 = ints(q['stem'])[:3]
mc('practice 2', q['options'], q['correct'], lcm(*v3), others={'A': gcf(*v3), 'D': math.prod(v3)})
says('practice 2', q['stem'] + q['sol'], 'What is the least common multiple of $6$, $8$ and $12$?', '$6 = %s$' % pf_tex(6), '$8 = %s$' % pf_tex(8), '$12 = %s$' % pf_tex(12), r'$2^3 \cdot 3 = %d$' % lcm(*v3),
     r'$24 = 6 \cdot 4$', r'$24 = 8 \cdot 3$', r'$24 = 12 \cdot 2$')
says('practice 2 trap', q['trap'], 'Choice B is a multiple of $6$ and of $12$, but not of $8$', r'Choice D is the product $6 \cdot 8 \cdot 12$')
ok('practice 2: choice B is a multiple of 6 and 12 but not 8', 12 % 6 == 0 and 12 % 12 == 0 and 12 % 8 != 0 and to_obj(formulas(q['options'][1])[0]) == 12)

q = G[2]
got = which_parity('practice 3', q['options'], q['correct'], 'odd', x='even', y='odd')
says('practice 3', q['stem'] + q['sol'], 'If $x$ is an even integer and $y$ is an odd integer, which of the following must be an odd integer?', '$x^2$ is even', 'so $x^2 + y$ is odd', '$2^2 + 3 = 7$')
ok('practice 3: choices B, C and D are always even', got[1:] == [{'even'}] * 3, got)
says('practice 3 trap', q['trap'], 'Choice B is a product with an even factor, so it is even', 'Choice C is even plus even', 'Choice D is $2(x + y)$')
ok('practice 3: choice D is 2(x + y)', same(to_obj('2x + 2y'), to_obj('2(x + y)')))

q = G[3]
mc('practice 4', q['options'], q['correct'], None)
kinds = [rational(formulas(o)[0]) for o in q['options']]
ok('practice 4: only the keyed choice is rational', kinds == [k_ == q['correct'] for k_ in range(4)], kinds)
says('practice 4', q['stem'] + q['sol'], 'Which of the following is a rational number?', r'$\sqrt{2} \cdot \sqrt{18} = \sqrt{36}$', r'$\sqrt{36} = 6$')
says('practice 4 trap', q['trap'], r'Choice A is $2\sqrt{2}$', r'choice B is half of $\sqrt{2}$', r'Choice C is $\sqrt{20} = 2\sqrt{5}$')
ok('practice 4: choice A is 2 root 2', same(to_obj(formulas(q['options'][0])[0]), 2 * sp.sqrt(2)) and same(to_obj(formulas(q['options'][1])[0]), sp.sqrt(2) / 2))

q = G[4]; cnt, tot = ints(q['stem'])[:2]; (run,) = consecutive(tot, cnt, 2, 'odd')
mc('practice 5', q['options'], q['correct'], run[-1], others={'A': run[0], 'B': run[1], 'D': run[0] + 6})
says('practice 5', q['stem'] + q['sol'], 'The sum of $3$ consecutive odd integers is $111$. What is the greatest of the $3$ integers?', '$n + (n + 2) + (n + 4) = 111$', '$3n + 6 = 111$', '$3n = 105$', '$n = %d$' % run[0],
     'the integers are $%d$, $%d$ and $%d$, and the greatest is $%d$' % (tuple(run) + (run[-1],)))
says('practice 5 trap', q['trap'], r'the middle one, $111 \div 3$', 'the third odd integer is $n + 4$')
KNOWN['practice 5'] = [{'n': run[0]}]

q = G[5]; a_, b_ = ints(q['stem'])[:2]; g_ = gcf(a_, b_)
mc('practice 6', q['options'], q['correct'], g_, others={'D': lcm(a_, b_)})
says('practice 6', q['stem'] + q['sol'], 'A teacher has $105$ pencils and $75$ pens', 'identical supply kits that use all of the pencils and all of the pens', 'What is the greatest number of kits she can make?',
     '$105 = %s$ and $75 = %s$' % (pf_tex(a_), pf_tex(b_)), r'$3 \cdot 5 = %d$' % g_, '$%d$ kits, each with $%d$ pencils and $%d$ pens' % (g_, a_ // g_, b_ // g_))
oa, oc = int(q['options'][0].strip('$')), int(q['options'][2].strip('$'))
ok('practice 6: choice A is a common factor that is not the greatest; choice C divides 105 and not 75', a_ % oa == 0 and b_ % oa == 0 and oa < g_ and a_ % oc == 0 and b_ % oc != 0)
says('practice 6 trap', q['trap'], 'Choice A is a common factor of $105$ and $75$', 'Choice C is a factor of $105$ that does not divide $75$', 'Choice D is the least common multiple')

q = G[6]; n_ = ints(q['stem'])[0]; exps = [e for _, e in pf(n_)]
mc('practice 7', q['options'], q['correct'], len(factors(n_)), others={'D': 2 * len(pairs(n_)), 'B': math.prod(exps), 'A': sum(exps)})
says('practice 7', q['stem'] + q['sol'], 'How many positive integers are factors of $144$?', r'$144 = 12 \cdot 12 = %s$' % pf_tex(n_), '$(4 + 1)(2 + 1) = %d$' % len(factors(n_)), 'there are eight pairs',
     r'from $1 \cdot 144$ to $12 \cdot 12$', r'$2 \cdot 8 - 1 = %d$' % len(factors(n_)))
ok('practice 7: 144 has eight factor pairs, the last one 12 times 12', len(pairs(n_)) == 8 and pairs(n_)[0] == (1, 144) and pairs(n_)[-1] == (12, 12) and exps == [4, 2])
says('practice 7 trap', q['trap'], r'Choice B multiplies the exponents, $4 \cdot 2$', 'Choice A adds the exponents')

q = G[7]; lo, hi, a_, b_ = ints(q['stem'])[:4]; both = [v for v in range(lo, hi + 1) if v % a_ == 0 and v % b_ == 0]
mc('practice 8', q['options'], q['correct'], len(both), others={'A': len([v for v in range(lo, hi + 1) if v % (a_ * b_) == 0]), 'C': len([v for v in range(lo, hi + 1) if v % b_ == 0]),
                                                                'D': len([v for v in range(lo, hi + 1) if v % a_ == 0])})
says('practice 8', q['stem'] + q['sol'], 'How many of the integers from $1$ through $200$ are multiples of both $6$ and $10$?', '$6 = %s$ and $10 = %s$' % (pf_tex(a_), pf_tex(b_)),
     r'the LCM is $2 \cdot 3 \cdot 5 = %d$' % lcm(a_, b_), r'$30 \cdot %d = %d$' % (len(both), both[-1]), r'$30 \cdot %d = %d$' % (len(both) + 1, both[-1] + 30), 'so there are $%d$' % len(both))
ok('practice 8: the common multiples are the multiples of 30', both == list(range(30, 201, 30)))
says('practice 8 trap', q['trap'], 'Choice A counts the multiples of $%d$' % (a_ * b_), 'Choice C counts the multiples of $10$ alone', 'choice D counts the multiples of $6$ alone')

q = G[8]; fn = op_for('practice 9')[1]
mc('practice 9', q['options'], q['correct'], fn(fn(4, 2), 5), others={'A': fn(4, 2), 'B': fn(4, fn(2, 5)), 'C': fn(fn(4, 2), fn(4, 2))})
says('practice 9', q['stem'] + q['sol'], r'by $a \otimes b = a^2 - 3b$', r'What is the value of $(4 \otimes 2) \otimes 5$?', r'$4 \otimes 2 = 4^2 - 3(2) = %d$' % fn(4, 2), r'$10 \otimes 5 = 10^2 - 3(5) = %d$' % fn(10, 5))
says('practice 9 trap', q['trap'], r'finds $4 \otimes (2 \otimes 5)$', '$10^2 - 3(10)$')

q = G[9]; fr = F(3, 7); digits = []; rem = fr.numerator
for _ in range(60):
    rem *= 10; digits.append(rem // fr.denominator); rem %= fr.denominator
pos = ints(q['stem'])[-1]
ok('practice 10: the 50th digit is asked for', pos == 50 and '$50$th digit' in q['stem'])
mc('practice 10', q['options'], q['correct'], digits[pos - 1], others={'C': digits[pos - 2], 'D': digits[pos], 'A': digits[47]})
cyc6 = ''.join(str(d) for d in digits[:6])
ok('practice 10: 3/7 repeats the six digits 428571', digits == digits[:6] * 10 and cyc6 == '428571')
says('practice 10', q['stem'] + q['sol'], r'The decimal form of $\dfrac{3}{7}$ is $0.\overline{%s}$' % cyc6, 'the six digits $%s$ repeat without end' % cyc6,
     'a cycle of $6$ digits: %s' % ', '.join('$%s$' % c for c in cyc6), r'$50 = 6 \cdot %d + %d$' % divmod(pos, 6), 'eight full cycles end at digit $48$',
     'the remainder of $2$ points to the second digit of the cycle, which is $%d$' % digits[pos - 1])
says('practice 10 trap', q['trap'], 'Choice C is the first digit of the cycle, which is digit $49$', 'Choice D is the third digit, which is digit $51$', 'Choice A is the last digit of the cycle', 'a multiple of $6$, such as $48$')

# ───────────────────────── 8. Challenge ─────────────────────────
q = C[0]; g_, l_, one = ints(q['stem'])[:3]
others_ = [v for v in range(1, 5000) if gcf(v, one) == g_ and lcm(v, one) == l_]
ok('challenge 1: one integer fits', len(others_) == 1, others_)
mc('challenge 1', q['options'], q['correct'], others_[0], others={'D': g_ * l_})
ob, oc = int(q['options'][1].strip('$')), int(q['options'][2].strip('$'))
says('challenge 1', q['stem'] + q['sol'], 'The greatest common factor of two positive integers is $6$, and their least common multiple is $180$. One of the integers is $36$',
     r'$6 \cdot 180 = 36m$', r'$1{,}080 = 36m$', 'so $m = %d$' % others_[0], '$30 = %s$ and $36 = %s$' % (pf_tex(30), pf_tex(36)), r'The GCF is $2 \cdot 3 = 6$', r'the LCM is $2^2 \cdot 3^2 \cdot 5 = 180$')
says('challenge 1 trap', q['trap'], 'Choices B and C each have an LCM of $180$ with $36$', 'the GCF is $%d$ for choice B and $%d$ for choice C' % (gcf(ob, one), gcf(oc, one)), r'Choice D is the product $6 \cdot 180$')
ok('challenge 1: choices B and C have the right LCM and the wrong GCF', lcm(ob, one) == l_ == lcm(oc, one) and gcf(ob, one) != g_ != gcf(oc, one))
KNOWN['challenge 1'] = [{'m': others_[0]}]

q = C[1]
mc('challenge 2', q['options'], q['correct'], None)
allowed = [(m_, n__) for m_ in GRID for n__ in GRID if word(m_ + n__) == 'odd']
got = [{word(int(to_obj(formulas(o)[0], {'m': sp.Integer(m_), 'n': sp.Integer(n__)}))) for m_, n__ in allowed} for o in q['options']]
ok('challenge 2: only the keyed choice is even whenever m + n is odd', [g_ == {'even'} for g_ in got] == [k_ == q['correct'] for k_ in range(4)], got)
ok('challenge 2: choices A and C are always odd, and choice D takes both parities', got[0] == {'odd'} == got[2] and got[3] == {'even', 'odd'}, got)
ok('challenge 2: when m + n is odd, one of the two is even and the other is odd; choice D has the parity of n',
   all(word(m_) != word(n__) for m_, n__ in allowed) and all(word(2 * m_ + n__) == word(n__) for m_, n__ in allowed))
says('challenge 2', q['stem'] + q['sol'], 'The integers $m$ and $n$ have a sum, $m + n$, that is odd. Which of the following must be even?', 'the product $mn$ has an even factor and is even', r'$2 \cdot 5 = 10$')
says('challenge 2 trap', q['trap'], 'Choice A has the same parity as $m + n$, so it is odd', 'Choice C is an even square plus an odd square, which is odd', 'it is odd when $n$ is odd and even when $n$ is even')

q = C[2]; cnt, tot = ints(q['stem'])[:2]; (run,) = consecutive(tot, cnt)
mc('challenge 3', q['options'], q['correct'], run[-1], others={'A': run[0], 'B': run[2], 'C': run[3]})
says('challenge 3', q['stem'] + q['sol'], 'The sum of $6$ consecutive integers is $135$. What is the largest of the $6$ integers?', '$0 + 1 + 2 + 3 + 4 + 5 = 15$', 'the sum is $6n + 15$', '$6n + 15 = 135$', '$6n = 120$',
     '$n = %d$' % run[0], '$n + 5 = %d$' % run[-1], '$%s = 135$' % ' + '.join(str(v) for v in run))
says('challenge 3 trap', q['trap'], r'$135 \div 6 = 22.5$', 'those two integers, $%d$ and $%d$' % (run[2], run[3]))
KNOWN['challenge 3'] = [{'n': run[0]}]; KNOWN['challenge 3 trap'] = [{'n': run[0]}]

q = C[3]; base = 150
ok('challenge 4: the number under the root sign is 150k', r'$\sqrt{150k}$' in q['stem'] and 'smallest positive integer $k$' in q['stem'])
works = [k_ for k_ in range(1, 400) if math.isqrt(base * k_) ** 2 == base * k_]
mc('challenge 4', q['options'], q['correct'], works[0])
oa, ob, od = (int(q['options'][k_].strip('$')) for k_ in (0, 1, 3))
ok('challenge 4: choices A and B do not give a perfect square, and choice D gives one that is not the smallest', oa not in works and ob not in works and od in works and od > works[0] and od == base)
says('challenge 4', q['sol'], '$150 = %s$' % pf_tex(base), r'$k = 2 \cdot 3 = %d$' % works[0], r'$150 \cdot 6 = %d$' % (base * works[0]), r'$\sqrt{900} = %d$' % math.isqrt(base * works[0]))
says('challenge 4 trap', q['trap'], 'Choice A fixes the exponent of $2$ but not of $3$', 'Choice D gives a perfect square, $150^2$')
ok('challenge 4: with k = 2 the exponent of 3 stays odd, with k = 3 the exponent of 2 stays odd', dict(pf(base * 2))[3] % 2 == 1 and dict(pf(base * 2))[2] % 2 == 0 and dict(pf(base * 3))[2] % 2 == 1 and dict(pf(base * 3))[3] % 2 == 0)
KNOWN['challenge 4'] = [{'k': works[0]}]

q = C[4]; fn = op_for('challenge 5')[1]
roots_ = solve_op(fn, 2, 15); pos_ = solve_op(fn, 2, 15, positive=True)
ok('challenge 5: the equation has the solutions 5 and -3, and one is positive', sorted(roots_) == [-3, 5] and pos_ == [5], roots_)
mc('challenge 5', q['options'], q['correct'], pos_[0], others={'A': -min(roots_), 'C': R(15, 2), 'D': 15 + 2})
says('challenge 5', q['stem'] + q['sol'], r'by $a \nabla b = a^2 - ab$', r'If $x \nabla 2 = 15$ and $x$ is positive', r'$x \nabla 2 = x^2 - 2x$', '$x^2 - 2x = 15$', '$x^2 - 2x - 15 = 0$', '$(x - 5)(x + 3) = 0$',
     'so $x = 5$ or $x = -3$', '$x$ is positive, so $x = 5$', '$5^2 - 2(5) = 15$')
says('challenge 5 trap', q['trap'], 'solves $2x = 15$', 'solves $x - 2 = 15$')
for lab_ in ('challenge 5',):
    OP_KNOWN[lab_] = [{'x': 5}, {'x': -3}]; KNOWN[lab_] = [{'x': sp.Integer(5)}, {'x': sp.Integer(-3)}]
KNOWN['challenge 5 trap'] = [{'x': R(15, 2)}, {'x': sp.Integer(17)}]

q = C[5]; r5, d5, r7, d7 = ints(q['stem'])[:4]
fits = [v for v in range(1, 500) if v % d5 == r5 and v % d7 == r7]
mc('challenge 6', q['options'], q['correct'], fits[0])
oa, oc, od = (int(q['options'][k_].strip('$')) for k_ in (0, 2, 3))
ok('challenge 6: choice A fits only the first condition, choice C switches the remainders, choice D leaves 2 both times',
   (oa % 5, oa % 7) == (2, 5) and (oc % 5, oc % 7) == (3, 2) and (od % 5, od % 7) == (2, 2), (oa, oc, od))
lst7 = [v for v in range(1, 30) if v % d7 == r7]
says('challenge 6', q['stem'] + q['sol'], 'leaves a remainder of $2$ when it is divided by $5$ and a remainder of $3$ when it is divided by $7$', '%s and so on' % ', '.join('$%d$' % v for v in lst7),
     '$3$ leaves a remainder of $%d$ and $10$ leaves a remainder of $%d$' % (3 % 5, 10 % 5), r'$17 = 5 \cdot 3 + 2$', r'$17 = 7 \cdot 2 + 3$')
says('challenge 6 trap', q['trap'], r'$12 = 7 \cdot 1 + 5$')
ok('challenge 6: the list for the second condition starts 3, 10, 17, 24', lst7 == [3, 10, 17, 24] and (r5, d5, r7, d7) == (2, 5, 3, 7))

# ───────────────────────── 9. exit ticket ─────────────────────────
q = E[0]; a_, b_ = ints(q['q'])[:2]
mc('exit 1', q['opts'], q['correct'], lcm(a_, b_), others={'A': gcf(a_, b_), 'D': a_ * b_})
says('exit 1', q['q'] + q['exp'], 'What is the least common multiple of $12$ and $16$?', '$12 = %s$ and $16 = %s$' % (pf_tex(a_), pf_tex(b_)), r'the LCM is $2^4 \cdot 3 = %d$' % lcm(a_, b_),
     'The value $%d$ is the greatest common factor, and $%d$ is the product' % (gcf(a_, b_), a_ * b_))
q = E[1]
got = which_parity('exit 2', q['opts'], q['correct'], 'even', n='odd')
ok('exit 2: the other three are odd whenever n is odd', got[:3] == [{'odd'}] * 3, got)
says('exit 2', q['q'] + q['exp'], 'If $n$ is an odd integer, which of the following must be even?', '$5n$ is odd times odd', 'The other three are odd whenever $n$ is odd')
q = E[2]; fn = op_for('exit 3')[1]
mc('exit 3', q['opts'], q['correct'], fn(5, -4), others={'A': 15 - 8})
says('exit 3', q['q'] + q['exp'], r'by $a \bullet b = 3a - 2b$', r'What is the value of $5 \bullet (-4)$?', r'$5 \bullet (-4) = 3(5) - 2(-4) = %d$' % fn(5, -4), '$15 + 8$', 'The value $7$ comes from $15 - 8$')

# ───────────────────────── 10. lines with a defined symbol, equations, formulas left to reading ─────────────────────────
for label, f in list(SKIPPED):
    if op_for(label) and op_for(label)[0] in f:
        op_line(label, f)
        SKIPPED.remove((label, f))
# values that a check picks to test with: each one is of the kind its question allows
PICKED = {'rule 4 ex B': dict(n=5), 'step 4 sol': dict(n=3), 'practice 3': dict(x=2, y=3), 'challenge 2': dict(m=2, n=5)}
ok('the test values are of the kinds their questions allow', word(5) == 'odd' and word(3) == 'odd' and word(2) == 'even' and word(2 + 5) == 'odd')
for lab_, env_ in PICKED.items():
    KNOWN[lab_] = [{k_: sp.Integer(v_) for k_, v_ in env_.items()}]
EXPECTED_LEFT = [('rule 8', r'n = d \cdot q + r'), ('step 8 rule', r'n = d \cdot q + r')]
EXPECTED_SKIPPED = []
NAMED_VALUES = {}
settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES)
ok('the division line is true for every pair of positive integers up to 60', all(n == d * (n // d) + n % d and 0 <= n % d < d for n in range(1, 61) for d in range(1, 61)))

# ───────────────────────── 10b. the numbers of every piece of text are the ones that were reviewed ─────────────────────────
# Most numbers on the sheet are recomputed above. A number in a sentence of plain wording (a definition, the intro, a
# label) has nothing to be recomputed from, so every number of every piece is also listed here, in order. After a reviewed
# change of wording, print the new lists with  python3 verify_act_number_properties.py --pins  and paste them over PINS.
def piece_numbers(text):
    return ' '.join(n_ for f_ in formulas(plain(text)) for n_ in re.findall(r'\d+(?:\{,\}\d{3})*(?:\.\d+)?', f_))


def all_pieces():
    out = list(rule_segments())
    for k, s in enumerate(S, 1):
        out += [('step %d %s' % (k, key), s[key]) for key in ('rule', 'say', 'prob', 'sol', 'trap')]
        out.append(('step %d quick check' % k, s['micro']['q'] + ' ' + s['micro']['exp'] + ' ' + ' '.join(s['micro'].get('opts', []))))
    for si, sec in enumerate(FL):
        for ii, it in enumerate(sec['items']):
            out.append(('skill %s%d' % (SEC[si], ii + 1), it['q'] + ' ' + ' '.join(it.get('opts', [])) + ' ' + it['exp']))
    for name, qs in (('practice', G), ('challenge', C)):
        for k, q in enumerate(qs, 1):
            out.append(('%s %d' % (name, k), q['stem'] + ' ' + ' '.join(q['options']) + ' ' + q['sol'] + ' ' + q['trap']))
    for k, q in enumerate(E, 1):
        out.append(('exit %d' % k, q['q'] + ' ' + ' '.join(q['opts']) + ' ' + q['exp']))
    out += [('page ' + key, B.PAGE[key]) for key in ('main_idea', 'note3', 'ask', 'calc', 'second_ideas', 'shape', 'next_time')]
    return out


if '--pins' in sys.argv:
    print('PINS = {')
    for label, text_ in all_pieces():
        print('    %r: %r,' % (label, piece_numbers(text_)))
    print('}')
    sys.exit(0)
PINS = {
    'rules intro': '10 12',
    'rule 1': '4 9 36 4 9 36 36 4 9 6 6 12 18 24 1 2 518 3 3 471 4 4 716 5 0 5 935 6 2 3 252 9 9 837 10 0 640',
    'rule 1 ex A': '36 1 36 2 18 3 12 4 9 6 6 36 9 1 2 3 4 6 9 12 18 36 6 6',
    'rule 1 ex B': '3 5{,}172 5 1 7 2 15 15 3 5{,}172 3 1{,}724',
    'rule 1 ex C': '1{,}348 4 48 4 12 6 1 3 4 8 16 3',
    'rule 1 ex D': '7 1 100 7 14 98 7 15 105 14 1',
    'rule 2': '1 1 1 30 2 3 5 7 11 13 17 19 23 29 1 2 60 2 2 3 5 1',
    'rule 2 ex A': '84 4 21 84 2 2 3 7',
    'rule 2 ex B': '84 7 12 7 3 4 7 3 2 2',
    'rule 2 ex C': '91 2 3 5 91 7 13 91',
    'rule 2 ex D': '101 2 3 5 7 101 11 11 2 121 101 101',
    'rule 2 ex E': '72 72 2 3 3 2 72 2 3 4 3 3 1 2 1 12 10 0',
    'rule 3': '1 8 15 8 15 120',
    'rule 3 ex A': '24 2 3 3 90 2 3 2 5 2 3 6 2 3 3 2 5 360 6 360 2{,}160 24 90 2{,}160',
    'rule 3 ex B': '42 70 14 42 70 3 5',
    'rule 3 ex C': '5 12 7 18 12 18 36 15 36 14 36 29 36',
    'rule 3 ex D': '12 20 12 20 60',
    'rule 3 ex E': '48 60 48 60 12 4 5 12 3 18 2 6 2 36 3',
    'rule 4': '2 1 2 6 7 2 2 1 2 3',
    'rule 4 ex A': '7 9 16 7 9 63 7 8 56',
    'rule 4 ex B': '3 1 3 1 5 3 5 1 16',
    'rule 4 ex C': '1 3 5 7 9 25',
    'rule 4 ex D': '',
    'rule 4 ex E': '2 2 1 12 4 3 12 2 6 12 8',
    'rule 5': '4 3 8 0.75 0 3 2 5 0 1 2 3',
    'rule 5 ex A': '49 7 50 50 49 64 50 5 2 7.07',
    'rule 5 ex B': '0.125 1 8 0 3 1 3',
    'rule 5 ex C': '2 8 16 4',
    'rule 5 ex D': '3 5 3 5 3 5 9 5 4',
    'rule 5 ex E': '0 27 0 27 100 27 27 99 27 27 99 3 11 22 7 22 7',
    'rule 6': '1 2 1 2 2 4 1 2',
    'rule 6 ex A': '72 1 2 72 3 3 72 23 23 24 25 72 3 24',
    'rule 6 ex B': '57 2 4 57 3 6 57 17 17 19 21',
    'rule 6 ex C': '15 40 40 15 1 26 25',
    'rule 6 ex D': '1 20 1 20 20 2 210',
    'rule 6 ex E': '156 12 2 144 13 2 169 12 13 12 13 156',
    'rule 7': '',
    'rule 7 ex A': '2 5 3 5 2 3 22',
    'rule 7 ex B': '3 5 3 2 5 4',
    'rule 7 ex C': '2 3 4 2 2 4 3 2 2',
    'rule 7 ex D': '1 2 3 1 2 2 1 3 2 8 8 3 2 8 3 3 25',
    'rule 7 ex E': '5 21 2 15 21 3',
    'rule 8': '0 0 0',
    'rule 8 ex A': '47 6 7 5 47 6 7 5',
    'rule 8 ex B': '43 43 5 8 3 40 43',
    'rule 8 ex C': '100 100 7 14 2 2',
    'rule 8 ex D': '7 30 7 1 7 7 2 49 7 3 343 7 4 2{,}401 7 9 3 1 30 4 7 2 9',
    'rule 8 ex E': '3 5 2 5 8 2 8 16 5 3 1 1 47 6 7.83 47 6 7 5',
    'mistake 1': '10 2 3 5 7 4 5 1 9 3 3',
    'mistake 2': '48 1 48 2 24 3 16 4 12 6 8 48 10 1 3 16',
    'mistake 3': '6 8 2 24',
    'mistake 4': '6 8 48 6 8 24',
    'mistake 5': '0 2 0 3 3 2 2 1',
    'mistake 6': '144 12 9 16 3 4',
    'mistake 7': '2 4 11 13 15 1 2',
    'mistake 8': '2 2 7 2 2 7 3 7 2 7 2 2 47',
    'step 1 rule': '6 2 3',
    'step 1 say': '',
    'step 1 prob': '90 6',
    'step 1 sol': '90 1 90 2 45 3 30 5 18 6 15 9 10 4 7 8 90 9 12 6 6 3 6 18 30 90 4',
    'step 1 trap': '6 12 6 6 36',
    'step 1 quick check': '28 1 28 2 14 4 7 6',
    'step 2 rule': '1 2',
    'step 2 say': '',
    'step 2 prob': '180 180 180 180',
    'step 2 sol': '2 3 3 2 5 2 3 5 180 2 2 3 2 5 2 3 5 2 3 5 10 1 2 1 2 1 1 1 18',
    'step 2 trap': '2 3 3 2 5 15',
    'step 2 quick check': '126 126 2 63 2 3 2 7 7',
    'step 3 rule': '',
    'step 3 say': '',
    'step 3 prob': '18 30 18 30',
    'step 3 sol': '18 30 18 2 3 2 30 2 3 5 2 3 2 5 90 90 2 3 6 6 3 5 6 90 540 18 30 540',
    'step 3 trap': '18 30 540 540 90',
    'step 3 quick check': '9 12 9 3 2 12 2 2 3 2 2 3 2 36',
    'step 4 rule': '',
    'step 4 say': '',
    'step 4 prob': '2 2 3 5 2',
    'step 4 sol': '2 2 3 5 3 2 2 3 3 2 2 11 3 3 5 14 3 3 2 15 3 5',
    'step 4 trap': '2 2 2 2 2 2 2',
    'step 4 quick check': '14 27 0 6 35 14 0 6 2',
    'step 5 rule': '',
    'step 5 say': '',
    'step 5 prob': '81 18 0 6 22 7',
    'step 5 sol': '81 9 18 16 25 18 3 2 0 6 2 3 22 7 81 0 6 22 7 3',
    'step 5 trap': '22 7 3.1429 3.1416 22 7',
    'step 5 quick check': '4 8 16 32 4 2 16 4 8 32',
    'step 6 rule': '1 2 2 4',
    'step 6 say': '',
    'step 6 prob': '108',
    'step 6 sol': '108 2 4 6 2 4 6 108 4 12 108 4 96 24 24 26 28 30 30 24 26 28 30 108',
    'step 6 trap': '24 6 30',
    'step 6 quick check': '96 1 2 96 3 3 96 31 31 32 33',
    'step 7 rule': '',
    'step 7 say': '',
    'step 7 prob': '2 6 4 4 6 5 35',
    'step 7 sol': '2 6 4 6 4 6 4 6 4 2 4 16 4 6 4 6 4 6 4 6 2 6 12 5 5 10 5 10 35 5 45 9',
    'step 7 trap': '6 4 4 6 6 4 4 6 2',
    'step 7 quick check': '3 7 4 7 4 3 7 4 17',
    'step 8 rule': '',
    'step 8 say': '',
    'step 8 prob': '150 150',
    'step 8 sol': '4 150 150 4 37 2 37 2 2 150 37 2 37 1 38',
    'step 8 trap': '37.5 5 0.5 4 2 150 4 37 2',
    'step 8 quick check': '58 7 58 7 8 2 2',
    'skill A1': '40 1 40 2 20 4 10 5 8 8',
    'skill A2': '8 1 100 8 12 96 8 13 104 12',
    'skill A3': '51 57 59 63 59 2 3 5 7 11 2 121 59 59 51 3 17 57 3 19 63 7 9',
    'skill A4': '70 70 2 5 7 2 5 7 14',
    'skill B1': '36 54 36 2 2 3 2 54 2 3 3 2 3 2 18',
    'skill B2': '10 15 10 2 5 15 3 5 2 3 5 30',
    'skill B3': '45 75 45 75 15 15 3 5',
    'skill B4': '8 14 8 2 3 14 2 7 2 3 7 56',
    'skill C1': '2 2 1 1 3 2 2 1 1 3',
    'skill C2': '2 2 2 2',
    'skill C3': '121 0 45 0.25 27 27 27 3 3 121 11 0.25 0.5 0 45',
    'skill C4': '12 3 12 3 36 6',
    'skill D1': '63 63 3 21 20 21 22',
    'skill D2': '48 2 48 2 46 23 23 25',
    'skill D3': '25 80 80 25 1 56',
    'skill D4': '1 30 1 30 30 2 465',
    'skill E1': '2 2 3 4 3 4 2 3 4 2 22',
    'skill E2': '7 3 7 3 7 3 7 3 10 4 5 2',
    'skill E3': '100 9 100 9 11 1 1',
    'skill E4': '3 10 3 1 3 3 2 9 3 3 27 3 4 81 3 9 7 1 10 4 2 2 9',
    'practice 1': '20 40 3 4 5 6 21 39 5 21 23 27 29 31 33 37 39 3 21 27 33 39 23 29 31 37 2 3 5 7 2 49 4 39 3 13 27 3 9 37 23',
    'practice 2': '6 8 12 2 12 24 576 6 2 3 8 2 3 12 2 2 3 2 3 3 24 24 6 4 24 8 3 24 12 2 6 12 8 6 8 12',
    'practice 3': '2 2 2 2 2 2 2 3 2 2 3 7 2 2 2',
    'practice 4': '2 2 2 2 20 2 18 2 18 36 36 6 2 2 2 20 2 5 20',
    'practice 5': '3 111 3 35 37 39 41 3 111 2 4 111 3 6 111 3 105 35 35 37 39 39 111 3 6 4',
    'practice 6': '105 75 5 15 35 525 105 75 105 3 5 7 75 3 5 2 3 5 15 15 7 5 105 75 105 75',
    'practice 7': '144 6 8 15 16 144 144 12 12 2 4 3 2 1 4 1 2 1 15 1 144 12 12 12 12 2 8 1 15 12 12 12 4 2 1',
    'practice 8': '1 200 6 10 3 6 20 33 1 200 6 2 3 10 2 5 2 3 5 30 6 10 30 30 30 6 180 30 7 210 6 60 30 10 6',
    'practice 9': '2 3 4 2 5 10 49 70 85 2 3 4 2 4 2 3 2 10 10 5 10 2 3 5 85 4 2 5 10 10 2 3 10',
    'practice 10': '3 7 0 428571 428571 50 1 2 4 8 6 4 2 8 5 7 1 50 6 8 2 48 2 2 49 51 6 48',
    'challenge 1': '6 180 36 30 60 90 1{,}080 6 180 36 6 180 36 1{,}080 36 30 30 2 3 5 36 2 2 3 2 2 3 6 2 2 3 2 5 180 180 36 12 18 6 180 36',
    'challenge 2': '2 2 2 2 5 2 5 10',
    'challenge 3': '6 135 6 20 22 23 25 6 135 5 0 1 2 3 4 5 15 6 15 6 15 135 6 120 20 5 25 20 21 22 23 24 25 135 135 6 22.5 22 23',
    'challenge 4': '150 2 3 6 150 150 150 150 2 3 5 2 5 2 3 2 3 6 150 6 900 900 30 2 3 150 2',
    'challenge 5': '2 2 15 3 5 7.5 17 2 2 2 2 2 15 2 2 15 2 2 15 0 5 3 0 5 3 5 5 2 2 5 15 2 2 15 2 15',
    'challenge 6': '2 5 3 7 12 17 23 37 2 5 3 7 3 7 3 10 17 24 3 3 10 0 17 5 3 2 17 7 2 3 12 7 1 5 2',
    'exit 1': '12 16 4 48 96 192 12 2 2 3 16 2 4 2 4 3 48 4 192',
    'exit 2': '2 2 3 5 1 5 1',
    'exit 3': '3 2 5 4 7 12 23 31 5 4 3 5 2 4 23 15 8 7 15 8',
    'page main_idea': '1 60 2 2 3 5 60 60 60 60',
    'page note3': '',
    'page ask': '',
    'page calc': '',
    'page second_ideas': '',
    'page shape': '',
    'page next_time': '',
}
for label, text_ in all_pieces():
    ok('%s: its numbers are the reviewed ones' % label, PINS.get(label) == piece_numbers(text_), (PINS.get(label), piece_numbers(text_)))
ok('every reviewed piece is still on the page', len(PINS) == len(all_pieces()))

# ───────────────────────── 11. figures ─────────────────────────
def check_tree(name, spec):
    f = FG[name]
    nodes = []                                                   # (value, parts, is a leaf), in the order the builder draws them

    def walk(t_):
        if isinstance(t_, int):
            nodes.append((t_, [], True)); return
        for p_ in t_[1:]:
            walk(p_)
        nodes.append((t_[0], [B.tree_value(p_) for p_ in t_[1:]], False))
    walk(spec)
    ok('%s: every split multiplies back to its number' % name, all(leaf or math.prod(parts) == v for v, parts, leaf in nodes), nodes)
    ok('%s: every split has two parts, and every branch ends in a prime' % name, all(leaf and prime(v) or (not leaf and len(parts) == 2 and not prime(v)) for v, parts, leaf in nodes), nodes)
    leaves = B.tree_leaves(spec)
    ok('%s: the primes at the ends multiply to %d and match its prime factorization' % (name, spec[0]), math.prod(leaves) == spec[0] and sorted(leaves) == sorted(p for p, e in pf(spec[0]) for _ in range(e)), leaves)
    ok('%s: the picture prints every number of the tree once' % name, [t_['t'] for t_ in f['texts']] == [str(v) for v, _, _ in nodes], [t_['t'] for t_ in f['texts']])
    at = {k_: tuple(t_['at']) for k_, t_ in enumerate(f['texts'])}
    leaf_at = sorted(at[k_] for k_, nd in enumerate(nodes) if nd[2])
    ok('%s: a circle around each prime at the end of a branch, and around nothing else' % name, sorted(tuple(c_['c']) for c_ in f['circles']) == leaf_at, f['circles'])
    ok('%s: the primes read %s from left to right' % (name, leaves), [int(f['texts'][k_]['t']) for k_ in sorted((k_ for k_, nd in enumerate(nodes) if nd[2]), key=lambda k_: at[k_][0])] == leaves)
    ok('%s: one branch for each part' % name, len(f['segs']) == sum(len(parts) for _, parts, _ in nodes))
    # each branch lies on the line from a number down to one of its parts
    pos = {}
    stack = []
    for k_, (v, parts, leaf) in enumerate(nodes):
        if leaf:
            stack.append(k_)
        else:
            kids = [stack.pop() for _ in parts][::-1]
            pos[k_] = kids; stack.append(k_)
    edges = [(at[k_], at[c_]) for k_, kids in pos.items() for c_ in kids]

    def on_line(g, e_):
        (x0, y0), (x1, y1) = e_
        return all(abs((px - x0) * (y1 - y0) - (py - y0) * (x1 - x0)) < 0.01 and min(y0, y1) < py < max(y0, y1) for px, py in (g['a'], g['b']))
    ok('%s: every branch joins a number to one of its parts' % name, all(sum(on_line(g, e_) for e_ in edges) == 1 for g in f['segs']) and all(sum(on_line(g, e_) for g in f['segs']) == 1 for e_ in edges))
    ok('%s: each number sits one row above its parts, above the middle of them' % name,
       all(abs(at[k_][0] - sum(at[c_][0] for c_ in kids) / 2) < 0.002 and all(abs(at[k_][1] - at[c_][1] - 1.25) < 1e-9 for c_ in kids) for k_, kids in pos.items()))
    ok('%s: the alt text names every split and the primes' % name, all('%d splits into %d and %d' % (v, parts[0], parts[1]) in f['alt'] for v, parts, leaf in nodes if not leaf)
       and f['alt'].endswith('the circled primes ' + ', '.join(str(p) for p in leaves)), f['alt'])
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)


check_tree('r_tree', B.TREE_84)
check_tree('s2', B.TREE_180)
ok('the tree in Rule 2 is drawn before Example A, and the tree in step 2 belongs to step 2', RU.index('data-fig="r_tree"') < RU.index('The factor tree above splits $84$') and S[1]['fig'] == 's2')

f = FG['r_sets']; ST = B.SETS
VALUE = {'3/8': R(3, 8), '0.75': R(3, 4), '−5/2': -R(5, 2), '1/3': R(1, 3), '−4': sp.Integer(-4), '−19': sp.Integer(-19), '0': sp.Integer(0), '7': sp.Integer(7), '25': sp.Integer(25),
         '√2': sp.sqrt(2), 'π': sp.pi, '−√5': -sp.sqrt(5)}


def kind_of(v):
    if v.is_integer:
        return 'whole' if v >= 0 else 'integers'
    return 'rational' if v.is_rational else 'irrational'


def inside(p, r, margin=0.0):
    return r[0] + margin < p[0] < r[2] - margin and r[1] + margin < p[1] < r[3] - margin


INNER = {'real': ['rational', 'irrational'], 'rational': ['integers'], 'integers': ['whole'], 'whole': [], 'irrational': []}
ok('number diagram: five regions named Real numbers, Rational, Integers, Whole numbers and Irrational',
   [ST[k_]['name'] for k_ in ('real', 'rational', 'integers', 'whole', 'irrational')] == ['Real numbers', 'Rational', 'Integers', 'Whole numbers', 'Irrational'] and len(f['polys']) == 5)
for outer, kids in INNER.items():
    for kid in kids:
        ro, rk = ST[outer]['rect'], ST[kid]['rect']
        ok('number diagram: the %s box is inside the %s box' % (kid, outer), ro[0] < rk[0] and ro[1] < rk[1] and rk[2] < ro[2] and rk[3] < ro[3])
ok('number diagram: the rational box and the irrational box do not overlap', ST['rational']['rect'][2] < ST['irrational']['rect'][0])
for k_, reg in ST.items():
    ok('number diagram: the name %s sits in its own box and in no smaller one' % reg['name'], inside(reg['label'], reg['rect']) and not any(inside(reg['label'], ST[c_]['rect']) for c_ in INNER[k_]))
    for t_, at_ in reg['members']:
        ok('number diagram: %s is a member of the region it is listed in (%s)' % (t_, k_), kind_of(VALUE[t_]) == k_, kind_of(VALUE[t_]))
        ok('number diagram: %s is drawn inside the %s box and in no smaller one' % (t_, k_), inside(at_, reg['rect'], 0.2) and not any(inside(at_, ST[c_]['rect']) for c_ in INNER[k_]))
ok('number diagram: the picture prints the five names and the twelve examples', sorted(t_['t'] for t_ in f['texts']) == sorted([r_['name'] for r_ in ST.values()] + [t_ for r_ in ST.values() for t_, _ in r_['members']])
   and len(f['texts']) == 17 and sorted(VALUE) == sorted(t_ for r_ in ST.values() for t_, _ in r_['members']))
ok('number diagram: every box is drawn from its row of the table', [pl['pts'] for pl in f['polys']] == [B._rect(ST[k_]['rect']) for k_ in ('real', 'rational', 'integers', 'whole', 'irrational')])
ok('number diagram: every kind of number has an example', all(ST[k_]['members'] for k_ in ('rational', 'integers', 'whole', 'irrational')))
ok('number diagram: the alt text names the examples', all(w_ in f['alt'] for w_ in ('0, 7 and 25 are whole numbers', '-4 and -19 are integers', '3/8, 0.75, -5/2 and 1/3 are rational', 'the square root of 2, pi and the opposite of the square root of 5 are irrational')))
check_geo_figure('r_sets', f); check_lines_clear_of_text('r_sets', f)

EXPECT = dict(rules=8, starred=6, mistakes=8, keys=('BCADCBCBDB', 'ABDCBB', 'BDC'), skill_typed=16, skill_mc=4)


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
