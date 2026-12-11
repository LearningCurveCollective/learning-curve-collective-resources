#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Polygons, Circles and Solids, and reads every figure back from its drawing.

Usage:
    python3 verify_act_polygons_circles_solids.py        (add -v to list every equality that was recomputed)

It imports build_act_polygons_circles_solids.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy;
  2. every area, perimeter, angle, circumference, arc length, sector area, volume and surface area that the sheet states,
     against a value that this script finds on its own from the numbers printed in the question or on its figure
     (areas of straight-sided figures come from their corner points, not from the formula on the sheet);
  3. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  4. every typed answer, through a Python copy of the sheet's grader;
  5. the 27 figures, read back from the coordinates that are drawn: each labeled side is drawn at the length its label
     says (one scale for the whole figure), each labeled angle at the size its label says, each right-angle mark sits on
     a right angle, points that the text puts on a circle are on it, and the labels are the numbers that the question uses;
  6. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_polygons_circles_solids as B

LETTER_NAMES = 'APCVBlwsbhdrxnkpq'                          # letters that stand for numbers on this sheet (p and q stand in for b_1 and b_2)
NAME_SIDES = []                                             # no formula on this sheet names a quantity and gives it a number
NOTATION = []
PRE = [(r'b_1', 'p'), (r'b_2', 'q'),                        # the two parallel sides of a trapezoid
       (r'lw', 'l*w'), (r'lh', 'l*h'), (r'wh', 'w*h'), (r'rh', 'r*h'), (r'bh', 'b*h'), (r'Bh', 'B*h')]   # two letters side by side are a product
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


def to_obj(tex, env=None):
    """One side of a formula as a sympy expression."""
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
# ───────────────────────── 2. polygons, circles and solids: the tools ─────────────────────────
def plain(text):
    return re.sub(r'</?span[^>]*>', '', text)


def says(label, text, *phrases):
    """The text prints each phrase. A long line that the sheet prints in two or three pieces for a phone is read as one."""
    raw = plain(text); one = joined(raw)
    for p in phrases:
        ok('%s: prints %s' % (label, p), p in raw or p in one, p)


def degs(text):
    """The angle measures printed on their own, in order: 48^\\circ is 48."""
    return [F(m_.group(1)) for m_ in (re.fullmatch(r'(\d+(?:\.\d+)?)\^\\circ', f_.replace('{,}', '')) for f_ in formulas(plain(text))) if m_]


def values_in(text):
    """Every number or expression without a letter that the text prints: whole formulas, and each side of an equality."""
    out = []
    for f_ in formulas(joined(plain(text))):
        for side_ in split_top(f_):
            try:
                o = to_obj(side_)
            except Skip:
                continue
            if not free(o):
                out.append(o)
    return out


def pis(text):
    """The multiples of pi that the text prints on their own, in order: 18\\pi is 18 pi."""
    return [sp.Integer(int(m_.group(1).replace('{,}', ''))) * PI for m_ in (re.fullmatch(r'(\d+(?:\{,\}\d+)?)\\pi', f_) for f_ in formulas(plain(text))) if m_]


REC = {}                                                      # the values this script recomputed, by question


def base_of(label):
    return re.sub(r' (sol|trap)$', '', label)


def printed(label, text, *values):
    """Each recomputed value is printed somewhere in the text, however it is written."""
    got = values_in(text)
    for v in values:
        ok('%s: prints the recomputed value %s' % (label, v), any(same(o, v) for o in got), v)
        REC.setdefault(base_of(label), []).append(sp.sympify(v))


def about(label, text, value, shown, places):
    """A decimal that the text gives for an exact value: it is that value, rounded, and it is printed."""
    approx(label, value, shown, places, plain(text).replace('{,}', ''))
    REC.setdefault(base_of(label), []).append(sp.Rational(shown))


def lab(t, env=None):
    """The value of a figure label: 9, 6π, x°, 150°."""
    s_ = t.replace('°', '').replace('−', '-').replace('π', '*pi')
    o = parse_expr(s_, local_dict=dict(LETTERS, pi=sp.pi), transformations=TR)
    return o.subs({LETTERS[k_]: v for k_, v in (env or {}).items()})


def side_labels(name):
    return [l_['t'] for l_ in FG[name].get('sides', [])]


def angle_labels(name):
    return [c_['t'] for c_ in FG[name].get('arcs', []) if c_.get('t')]


def fig_values(name):
    """The values of the labels of a figure that are numbers: 9, 6π, 150°."""
    if not name:
        return []
    out = []
    for t_ in side_labels(name) + angle_labels(name):
        v = lab(t_)
        if not free(v):
            out.append(v)
    return out


def accounted(label, text, *allowed_lists):
    """Every number that the text prints is accounted for: it is given in the question or on its figure, it is the value
    of an answer choice, or it is a value that this script recomputed."""
    allowed = [sp.sympify(v) for lst in allowed_lists for v in lst]
    for v in values_in(text):
        ok('%s: the printed value %s is a given, a recomputed value or the value of a choice' % (label, v), any(same(v, a_) for a_ in allowed), v)


def tex_val(tex, env=None):
    return to_obj(tex, env)


def solve_for(expr, letter):
    """The one positive value of the letter that makes the expression zero."""
    sols = sp.solve(expr, LETTERS[letter])
    assert len(sols) == 1, (expr, sols)
    return sols[0]


PI = sp.pi
HALF = R(1, 2)
FOUND = {}                                                    # the values this script finds for the letters of each place, as one list of cases per place


def found(label, **env):
    FOUND.setdefault(label, []).append(env)


def ex_only(n, tag):
    """One example on the rules page, without the note that follows the last example of a rule."""
    t = example(n, tag)
    k = t.find('<div class="ref-note">')
    return t if k == -1 else t[:k]


def note_of(n):
    t = rule_text(n)
    return t[t.index('<div class="ref-note">'):]


def frows(n):
    """The rows of the formula box of a rule: label and text."""
    return dict(re.findall(r'<div class="flabel">(.*?)</div><div class="fmath">(.*?)</div>', plain(rule_text(n))))


def box_formula(n, row, k, env, value):
    """The k-th formula in a row of the formula box, worked out with the numbers of the figure or example, gives the recomputed value."""
    f_ = formulas(frows(n)[row])[k]
    got = to_obj(f_, env)
    ok('rule %d: the formula %s gives %s with the values %s' % (n, f_, value, env), not free(got) and same(got, value), got)


# ───────────────────────── shapes worked out from their corner points and from the definitions ─────────────────────────
def shoelace(p):
    """The area of a polygon from its corner points."""
    return sp.Abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


def edges(p):
    return [sp.sqrt((p[(i + 1) % len(p)][0] - p[i][0]) ** 2 + (p[(i + 1) % len(p)][1] - p[i][1]) ** 2) for i in range(len(p))]


def around(p):
    """The perimeter of a polygon from its corner points."""
    return sum(edges(p))


def rect_pts(l, w):
    l, w = sp.sympify(l), sp.sympify(w)
    return [(0, 0), (l, 0), (l, w), (0, w)]


def para_pts(b, s, h):
    """A parallelogram with base b, slanted side s and height h."""
    b, s, h = sp.sympify(b), sp.sympify(s), sp.sympify(h)
    off = sp.sqrt(s ** 2 - h ** 2)
    return [(0, 0), (b, 0), (b + off, h), (off, h)]


def trap_pts(top, bottom, h):
    """An isosceles trapezoid with the given parallel sides and height."""
    top, bottom, h = sp.sympify(top), sp.sympify(bottom), sp.sympify(h)
    lead = (bottom - top) / 2
    return [(0, 0), (bottom, 0), (bottom - lead, h), (lead, h)]


def l_pts(W, H, cw, ch):
    """A W by H rectangle with a cw by ch corner removed."""
    W, H, cw, ch = [sp.sympify(v) for v in (W, H, cw, ch)]
    return [(0, 0), (W, 0), (W, H - ch), (W - cw, H - ch), (W - cw, H), (0, H)]


def disc(r):
    return PI * sp.sympify(r) ** 2


def rim(r):
    return 2 * PI * sp.sympify(r)


def part(deg):
    return sp.Rational(sp.sympify(deg), 360)


def turn_sum(n):
    """The interior angles of a polygon with n sides: a walk around it turns through 360 degrees in all, and each
    interior angle is 180 degrees minus the turn at its corner."""
    return 180 * n - 360


def box_vol(l, w, h):
    return shoelace(rect_pts(l, w)) * sp.sympify(h)


def cyl_vol(r, h):
    return disc(r) * sp.sympify(h)


def box_faces(l, w, h):
    return [shoelace(rect_pts(a_, b_)) for a_, b_ in ((l, w), (l, h), (w, h))]


def box_surface(l, w, h):
    return 2 * sum(box_faces(l, w, h))


def cyl_surface(r, h):
    return 2 * disc(r) + rim(r) * sp.sympify(h)


def ball(r):
    return R(4, 3) * PI * sp.sympify(r) ** 3


def is_list(got, want):
    return len(got) == len(want) and all(same(g_, w_) for g_, w_ in zip(got, want))


# ───────────────────────── reading a figure back from its drawing ─────────────────────────
def dist(p, q):
    return math.hypot(q[0] - p[0], q[1] - p[1])


def angle_at(at, a, b):
    """The angle, in degrees, between the rays from `at` toward a and toward b, measured on the drawing."""
    a1 = math.atan2(a[1] - at[1], a[0] - at[0]); a2 = math.atan2(b[1] - at[1], b[0] - at[0])
    d = abs(a2 - a1) % (2 * math.pi)
    return math.degrees(min(d, 2 * math.pi - d))


def cross(p, q, r_, s_):
    """Zero when the directions p to q and r_ to s_ are parallel (scaled so that it is the sine of the angle between them)."""
    ux, uy, vx, vy = q[0] - p[0], q[1] - p[1], s_[0] - r_[0], s_[1] - r_[1]
    return (ux * vy - uy * vx) / (math.hypot(ux, uy) * math.hypot(vx, vy))


def parallel(p, q, r_, s_):
    return abs(cross(p, q, r_, s_)) < 2e-3


def letters_of(name):
    return {p_['t']: p_['p'] for p_ in FG[name].get('pts', [])}


ANGLE_TOL = 0.1                                               # degrees; drawn points are rounded to 3 decimal places


def near(a, b, tol=2e-3):
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b)))


def read_figure(name, env=None, groups=None):
    """Reads a figure back from its drawing. Every labeled angle is drawn at the size its label says. Every labeled side is
    drawn at the length its label says, at one scale for the whole figure (or one scale for each listed group of sides).
    Every right-angle mark sits on a right angle. Returns the number of units that one drawn unit stands for."""
    f = FG[name]
    for c_ in f.get('arcs', []):
        if c_.get('t'):
            want = lab(c_['t'], env); got = angle_at(c_['at'], c_['a'], c_['b'])
            ok('figure %s: the angle labeled %s is drawn at %s degrees' % (name, c_['t'], want), not free(want) and abs(got - float(want)) < ANGLE_TOL, got)
    sides_ = f.get('sides', [])
    scales = []
    for grp in (groups or [list(range(len(sides_)))]):
        rs = []
        for i in grp:
            v = lab(sides_[i]['t'], env)
            ok('figure %s: the side label %s has a value' % (name, sides_[i]['t']), not free(v), v)
            rs.append(float(v) / dist(sides_[i]['a'], sides_[i]['b']))
        for i, r_ in zip(grp, rs):
            ok('figure %s: the side labeled %s is drawn at its length, at the scale of the other sides' % (name, sides_[i]['t']), abs(r_ - rs[0]) < 2e-3 * rs[0], (r_, rs[0]))
        scales.append(rs[0] if rs else None)
    for r_ in f.get('rights', []):
        ok('figure %s: the right-angle mark is on a right angle' % name, abs(angle_at(r_['at'], r_['a'], r_['b']) - 90) < ANGLE_TOL, angle_at(r_['at'], r_['a'], r_['b']))
    return scales[0] if len(scales) == 1 else scales


# ───────────────────────── 3. the rules page ─────────────────────────
PINS = {}                                                     # the plain numbers and the plain angle measures that each piece of the rules page prints, in order


def pin(label, text, numbers, angles=(), pi=()):
    """The numbers, the angle measures and the multiples of pi printed on their own in this piece of text are exactly these, in this order."""
    n_ = nums(text); d_ = degs(text); p_ = pis(text)
    ok('%s: prints the numbers %s' % (label, list(numbers)), n_ == [F(str(v)) for v in numbers], n_)
    ok('%s: prints the angle measures %s' % (label, list(angles)), d_ == [F(str(v)) for v in angles], d_)
    ok('%s: prints the multiples of pi %s' % (label, list(pi)), p_ == [v * PI for v in pi], p_)
    PINS[label] = (text, n_ + d_ + p_)
    return n_, d_


# Rule 1: area and perimeter of rectangles, parallelograms and trapezoids
t1 = rule_text(1); Q = B.QUAD
says('rule 1', t1, 'the height is perpendicular to the base', 'a perimeter is in units of length, and an area is in square units')
x_ = ex_only(1, 'A'); n_, _ = pin('rule 1 ex A', x_, [12, 7]); rc_ = rect_pts(*n_)
printed('rule 1 ex A', x_, around(rc_), shoelace(rc_)); ok('rule 1 ex A: 38 feet around and 84 square feet', (around(rc_), shoelace(rc_)) == (38, 84)); says('rule 1 ex A', x_, 'feet long', 'feet wide', '$ feet, and', 'square feet')
found('rule 1', l=n_[0], w=n_[1], A=shoelace(rc_), P=around(rc_))
x_ = ex_only(1, 'B'); n_, _ = pin('rule 1 ex B', x_, [9, 4, 5]); pp_ = para_pts(n_[0], n_[2], n_[1])
ok('rule 1 ex B: the numbers of the figure', n_ == [Q['pb'], Q['ph'], Q['ps']] and side_labels('r_para') == ['9', '5', '4'], side_labels('r_para'))
printed('rule 1 ex B', x_, shoelace(pp_), around(pp_)); ok('rule 1 ex B: area 36 and perimeter 28', (shoelace(pp_), around(pp_)) == (36, 28), (shoelace(pp_), around(pp_)))
says('rule 1 ex B', x_, 'a base of', 'a height of', 'slanted sides of', r'$9 \cdot 4 = 36$'); found('rule 1', b=n_[0], h=n_[1], A=shoelace(pp_))
x_ = ex_only(1, 'C'); n_, _ = pin('rule 1 ex C', x_, [5, 11, 4]); tp_ = trap_pts(*n_)
ok('rule 1 ex C: the numbers of the figure', n_ == [Q['t1'], Q['t2'], Q['th']] and side_labels('r_trap') == ['11', '5', '4'], side_labels('r_trap'))
printed('rule 1 ex C', x_, shoelace(tp_)); ok('rule 1 ex C: area 32', shoelace(tp_) == 32, shoelace(tp_)); says('rule 1 ex C', x_, 'parallel sides of', 'a height of')
found('rule 1', p=n_[0], q=n_[1], h=n_[2], A=shoelace(tp_))
x_ = ex_only(1, 'D'); n_, _ = pin('rule 1 ex D', x_, [36]); sd_ = n_[0] / 4; sq_ = rect_pts(sd_, sd_)
printed('rule 1 ex D', x_, sd_, shoelace(sq_)); ok('rule 1 ex D: side 9 and area 81', (sd_, shoelace(sq_), around(sq_)) == (9, 81, n_[0])); found('rule 1', s=sd_, A=shoelace(sq_), P=around(sq_))
x_ = ex_only(1, 'E'); n_, _ = pin('rule 1 ex E', x_, [96, 12]); wd_ = n_[0] / n_[1]; rc_ = rect_pts(n_[1], wd_)
printed('rule 1 ex E', x_, wd_, around(rc_)); ok('rule 1 ex E: width 8 and perimeter 40', (wd_, around(rc_), shoelace(rc_)) == (8, 40, n_[0])); says('rule 1 ex E', x_, 'an area of', 'a length of')
x_ = ex_only(1, 'F'); n_, _ = pin('rule 1 ex F', x_, [3, 42]); W_ = LETTERS['w']; wv_ = solve_for(2 * W_ + 2 * (2 * W_ + n_[0]) - n_[1], 'w'); ln_ = 2 * wv_ + n_[0]
printed('rule 1 ex F', x_, wv_, ln_, wv_ * ln_); ok('rule 1 ex F: width 6, length 15, area 90', (wv_, ln_, wv_ * ln_, around(rect_pts(ln_, wv_))) == (6, 15, 90, n_[1]))
says('rule 1 ex F', x_, 'more than twice its width', r'$2w + 2(2w + 3) = 42$'); found('rule 1 ex F', w=wv_)
x_ = note_of(1); n_, _ = pin('rule 1 note', x_, [5, 11, 8]); printed('rule 1 note', x_, shoelace(tp_))
ok('rule 1 note: the average of the parallel sides of the figure, times the height', n_[:2] == [Q['t1'], Q['t2']] and n_[2] == F(Q['t1'] + Q['t2'], 2) and n_[2] * Q['th'] == shoelace(tp_))

# Rule 2: composite figures
t2 = rule_text(2); L = B.LSH
says('rule 2', t2, 'add only the edges on the outside', 'An edge where two pieces meet is inside the figure')
lp_ = l_pts(L['w'], L['h'], L['cw'], L['ch'])
x_ = ex_only(2, 'A'); n_, _ = pin('rule 2 ex A', x_, [10, 8, 4, 3]); ok('rule 2 ex A: the numbers of the figure', n_ == [L['w'], L['h'], L['cw'], L['ch']] and side_labels('r_L') == ['10', '8', '4', '3'], side_labels('r_L'))
printed('rule 2 ex A', x_, shoelace(lp_)); ok('rule 2 ex A: area 68', shoelace(lp_) == 68); says('rule 2 ex A', x_, 'By subtraction', 'corner removed')
x_ = ex_only(2, 'B'); n_, _ = pin('rule 2 ex B', x_, [10, 5, 6, 3])
ok('rule 2 ex B: the two rectangles on either side of the dashed line', n_ == [L['w'], L['h'] - L['ch'], L['w'] - L['cw'], L['ch']] and n_[0] * n_[1] + n_[2] * n_[3] == shoelace(lp_))
printed('rule 2 ex B', x_, shoelace(lp_)); says('rule 2 ex B', x_, 'By addition', 'The dashed line splits')
x_ = ex_only(2, 'C'); pin('rule 2 ex C', x_, []); ed_ = edges(lp_)
ok('rule 2 ex C: the six sides, in order around the figure', ed_ == [10, 5, 4, 3, 6, 8], ed_); says('rule 2 ex C', x_, '$' + ' + '.join(str(e_) for e_ in ed_) + ' = %s$' % around(lp_), r'$10 - 4 = 6$', r'$8 - 3 = 5$')
printed('rule 2 ex C', x_, ed_[4], ed_[1], around(lp_)); ok('rule 2 ex C: perimeter 36, the same as the full rectangle', around(lp_) == 36 == around(rect_pts(L['w'], L['h']))); says('rule 2 ex C', x_, 'the same as the perimeter of the full rectangle', 'two unlabeled sides')
x_ = ex_only(2, 'D'); n_, _ = pin('rule 2 ex D', x_, [8, 4, '13.7']); sh_ = shoelace(rect_pts(n_[0], n_[0])) - disc(n_[1])
ok('rule 2 ex D: the square of the figure, and half of its side as the radius', n_[0] == B.INSQ['s'] and n_[1] == n_[0] / 2 and side_labels('r_insq') == ['8'])
printed('rule 2 ex D', x_, sh_); about('rule 2 ex D', x_, sh_, '13.7', 1); says('rule 2 ex D', x_, r'$8^2 - \pi \cdot 4^2 = 64 - 16\pi$', 'touches all four sides')
x_ = ex_only(2, 'E'); n_, _ = pin('rule 2 ex E', x_, [20, 12, 2, 24, 16]); out_ = [n_[0] + 2 * n_[2], n_[1] + 2 * n_[2]]; walk_ = out_[0] * out_[1] - n_[0] * n_[1]
ok('rule 2 ex E: the outer rectangle is 24 by 16', out_ == n_[3:] and walk_ == 144, (out_, walk_)); printed('rule 2 ex E', x_, walk_); says('rule 2 ex E', x_, 'feet wide', 'square feet', 'walkway')
x_ = note_of(2); pin('rule 2 note', x_, []); printed('rule 2 note', x_, out_[0]); says('rule 2 note', x_, r'$20 + 2 \cdot 2 = 24$', 'twice the width', 'In Example E')

# Rule 3: angles in polygons
t3 = rule_text(3); NV = LETTERS['n']; fr_ = frows(3)
says('rule 3', t3, r'can be cut into $n - 2$ triangles', r'add to $(n - 2) \cdot 180^\circ$', 'all sides are equal and all angles are equal')
for n_sides in (3, 4, 5, 6, 8, 12):
    box_formula(3, 'angle sum', 1, {'n': n_sides}, turn_sum(n_sides)); box_formula(3, 'regular polygon', 0, {'n': n_sides}, F(turn_sum(n_sides), n_sides)); box_formula(3, 'exterior angles', 1, {'n': n_sides}, F(360, n_sides))
    reg_ = [(math.cos(2 * math.pi * i / n_sides), math.sin(2 * math.pi * i / n_sides)) for i in range(n_sides)]
    ok('a regular polygon with %d sides, measured at its corners: each angle is %s degrees' % (n_sides, F(turn_sum(n_sides), n_sides)),
       all(abs(angle_at(reg_[i], reg_[i - 1], reg_[(i + 1) % n_sides]) - turn_sum(n_sides) / n_sides) < 1e-9 for i in range(n_sides)))
d_ = degs(fr_['common sums']); ok('rule 3: the common sums', d_ == [turn_sum(v) for v in (4, 5, 6, 8)] and re.findall(r'(quadrilateral|pentagon|hexagon|octagon)', fr_['common sums']) == ['quadrilateral', 'pentagon', 'hexagon', 'octagon'], d_)
ok('rule 3: the exterior angles add to 360 degrees, and two neighbors in a parallelogram to 180', degs(fr_['exterior angles']) == [360] and degs(fr_['parallelogram']) == [180])
says('rule 3', fr_['exterior angles'], 'one exterior angle at each vertex'); says('rule 3', fr_['parallelogram'], 'opposite angles are equal')
x_ = ex_only(3, 'A'); n_, d_ = pin('rule 3 ex A', x_, [3]); ok('rule 3 ex A: the pentagon of the figure is cut into 3 triangles', n_ == [5 - 2] and [t_['t'] for t_ in FG['r_pent']['texts']] == ['1', '2', '3'] and turn_sum(5) == 540)
printed('rule 3 ex A', x_, turn_sum(5)); says('rule 3 ex A', x_, 'pentagon', r'$3 \cdot 180^\circ = 540^\circ$')
x_ = ex_only(3, 'B'); pin('rule 3 ex B', x_, []); hn_ = B.HEX['n']; printed('rule 3 ex B', x_, turn_sum(hn_), F(turn_sum(hn_), hn_), F(360, hn_))
ok('rule 3 ex B: a hexagon has a sum of 720 and angles of 120 and 60', (hn_, turn_sum(hn_), F(turn_sum(hn_), hn_), F(360, hn_)) == (6, 720, 120, 60) and angle_labels('r_hex') == ['120°', '60°'])
says('rule 3 ex B', x_, 'regular hexagon', r'$(6 - 2) \cdot 180^\circ = 720^\circ$', r'$\dfrac{720^\circ}{6} = 120^\circ$', r'$180^\circ - 120^\circ = 60^\circ$', 'as the figure shows')
x_ = ex_only(3, 'C'); pin('rule 3 ex C', x_, []); printed('rule 3 ex C', x_, F(360, 8), F(turn_sum(8), 8)); ok('rule 3 ex C: an octagon has exterior angles of 45 and interior angles of 135', (F(360, 8), F(turn_sum(8), 8)) == (45, 135))
says('rule 3 ex C', x_, 'regular octagon', r'$\dfrac{360^\circ}{8} = 45^\circ$', r'$180^\circ - 45^\circ = 135^\circ$')
x_ = ex_only(3, 'D'); _, d_ = pin('rule 3 ex D', x_, [], [150]); ext_ = 180 - d_[0]; ns_ = 360 / ext_
printed('rule 3 ex D', x_, ext_, ns_); ok('rule 3 ex D: 12 sides', ns_ == 12 and F(turn_sum(12), 12) == d_[0]); says('rule 3 ex D', x_, r'$\dfrac{360}{30} = 12$ sides', 'Each interior angle')
x_ = ex_only(3, 'E'); _, d_ = pin('rule 3 ex E', x_, [], [80, 95, 110]); printed('rule 3 ex E', x_, turn_sum(4) - sum(d_)); ok('rule 3 ex E: 75 degrees', turn_sum(4) - sum(d_) == 75); says('rule 3 ex E', x_, 'quadrilateral', 'The fourth')
x_ = ex_only(3, 'F'); _, d_ = pin('rule 3 ex F', x_, [], [70, 70]); printed('rule 3 ex F', x_, 180 - d_[0]); ok('rule 3 ex F: 110 degrees, and the four angles add to 360', 180 - d_[0] == 110 and 2 * d_[0] + 2 * (180 - d_[0]) == turn_sum(4))
says('rule 3 ex F', x_, 'parallelogram', 'The angle across from it is also')
x_ = note_of(3); pin('rule 3 note', x_, [], [360]); says('rule 3 note', x_, 'work with the exterior angle')

# Rule 4: circumference and area of a circle
t4 = rule_text(4); fr_ = frows(4); cr_ = B.CIRC['r']
says('rule 4', t4, 'The diameter is twice the radius', 'divide by $2\\pi$ to get the radius', 'divide by $\\pi$ and take the square root', 'The area formula uses the radius')
found('rule 4', r=cr_, d=2 * cr_, C=rim(cr_), A=disc(cr_)); box_formula(4, 'circumference', 1, {'d': 2 * cr_}, rim(cr_))
ok('rule 4: the exact answer in the box is the area of the circle in the figure, and 3.14 is pi to two places', same(tex_val(formulas(fr_['exact or decimal'])[0]), disc(cr_)) and nums(fr_['exact or decimal']) == [F('3.14')] and round(math.pi, 2) == 3.14)
x_ = ex_only(4, 'A'); n_, _ = pin('rule 4 ex A', x_, [5, '31.4', '78.5']); ok('rule 4 ex A: the radius of the figure', n_[0] == cr_ and side_labels('r_circ') == ['5'])
printed('rule 4 ex A', x_, rim(n_[0]), disc(n_[0])); about('rule 4 ex A', x_, rim(n_[0]), '31.4', 1); about('rule 4 ex A', x_, disc(n_[0]), '78.5', 1); says('rule 4 ex A', x_, r'$2\pi \cdot 5 = 10\pi$', r'$\pi \cdot 5^2 = 25\pi$')
x_ = ex_only(4, 'B'); n_, _ = pin('rule 4 ex B', x_, [12, 6], pi=[12]); ok('rule 4 ex B: the radius is half of the diameter', n_[1] == n_[0] / 2); printed('rule 4 ex B', x_, disc(n_[1]), rim(n_[1])); says('rule 4 ex B', x_, 'a diameter of', 'Its radius is', r'its circumference is $12\pi$')
x_ = ex_only(4, 'C'); pin('rule 4 ex C', x_, [], pi=[49]); a_ = pis(x_)[0]; rv_ = sp.sqrt(a_ / PI)
ok('rule 4 ex C: an area of 49 pi gives a radius of 7', a_ == 49 * PI and rv_ == 7 and rim(rv_) == 14 * PI, pis(x_)); printed('rule 4 ex C', x_, a_ / PI, rv_, rim(rv_)); found('rule 4 ex C', r=rv_); says('rule 4 ex C', x_, 'an area of', 'its circumference is')
x_ = ex_only(4, 'D'); pin('rule 4 ex D', x_, [], pi=[20]); c_ = pis(x_)[0]; rv_ = c_ / (2 * PI)
ok('rule 4 ex D: a circumference of 20 pi gives a radius of 10', c_ == 20 * PI and rv_ == 10 and pis(x_) == [c_], pis(x_)); printed('rule 4 ex D', x_, rv_, disc(rv_)); found('rule 4 ex D', r=rv_); says('rule 4 ex D', x_, 'a circumference of', 'its area is')
x_ = ex_only(4, 'E'); n_, _ = pin('rule 4 ex E', x_, [2, 50, 314], pi=[2]); turn_ = rim(n_[0] / 2)
ok('rule 4 ex E: one turn is 2 pi feet', pis(x_) == [turn_] and turn_ == 2 * PI, pis(x_)); printed('rule 4 ex E', x_, turn_, n_[1] * turn_); about('rule 4 ex E', x_, n_[1] * turn_, '314', 0); says('rule 4 ex E', x_, 'a diameter of', 'In one turn', r'$50 \cdot 2\pi = 100\pi$ feet')
x_ = ex_only(4, 'F'); n_, _ = pin('rule 4 ex F', x_, [4, 8]); ok('rule 4 ex F: the straight edge is the diameter', n_[1] == 2 * n_[0]); printed('rule 4 ex F', x_, disc(n_[0]) / 2, rim(n_[0]) / 2, 2 * n_[0])
says('rule 4 ex F', x_, 'semicircle', r'$\dfrac{1}{2} \cdot \pi \cdot 4^2 = 8\pi$', r'$\dfrac{1}{2} \cdot 2\pi \cdot 4 = 4\pi$', 'curved edge', 'straight edge')
pin('rule 4 note', note_of(4), [])

# Rule 5: arcs and sectors
t5 = rule_text(5); sr_, sd_ = B.SECT['r'], B.SECT['deg']
says('rule 5', t5, 'the fraction is the central angle over $360^\\circ$', 'equals its central angle', 'so it depends on the radius', 'Multiply the fraction by $360^\\circ$')
for r_try, d_try in ((sr_, sd_), (8, 90), (12, 150)):
    box_formula(5, 'the fraction', 1, {'x': d_try}, part(d_try)); box_formula(5, 'arc length', 0, {'x': d_try, 'r': r_try}, part(d_try) * rim(r_try)); box_formula(5, 'sector area', 0, {'x': d_try, 'r': r_try}, part(d_try) * disc(r_try))
x_ = ex_only(5, 'A'); n_, d_ = pin('rule 5 ex A', x_, [6], [60]); ok('rule 5 ex A: the sector of the figure', (n_[0], d_[0]) == (sr_, sd_) and side_labels('r_sector') == ['6'] and angle_labels('r_sector') == ['60°'])
printed('rule 5 ex A', x_, part(d_[0]), part(d_[0]) * rim(n_[0]), part(d_[0]) * disc(n_[0])); ok('rule 5 ex A: an arc of 2 pi and a sector of 6 pi', (part(d_[0]) * rim(n_[0]), part(d_[0]) * disc(n_[0])) == (2 * PI, 6 * PI))
says('rule 5 ex A', x_, r'$\dfrac{60}{360} = \dfrac{1}{6}$', r'$\dfrac{1}{6} \cdot 12\pi = 2\pi$', r'$\dfrac{1}{6} \cdot 36\pi = 6\pi$', 'the arc length is', 'the area of the sector is')
ok('rule 5 ex A: 12 pi is the circumference and 36 pi is the area of the circle', (rim(n_[0]), disc(n_[0])) == (12 * PI, 36 * PI))
x_ = ex_only(5, 'B'); n_, d_ = pin('rule 5 ex B', x_, [8], [90]); printed('rule 5 ex B', x_, part(d_[0]), part(d_[0]) * rim(n_[0]), part(d_[0]) * disc(n_[0]))
says('rule 5 ex B', x_, r'$\dfrac{90}{360} = \dfrac{1}{4}$', r'$\dfrac{1}{4} \cdot 16\pi = 4\pi$', r'$\dfrac{1}{4} \cdot 64\pi = 16\pi$'); ok('rule 5 ex B: 16 pi is the circumference and 64 pi is the area of the circle', (rim(n_[0]), disc(n_[0])) == (16 * PI, 64 * PI))
x_ = ex_only(5, 'C'); n_, _ = pin('rule 5 ex C', x_, [10], pi=[5, 20]); arc_ = pis(x_)[0]; fr2_ = arc_ / rim(n_[0])
ok('rule 5 ex C: an arc of 5 pi on a circle with circumference 20 pi is a quarter of the circle', pis(x_) == [arc_, rim(n_[0])] and arc_ == 5 * PI and fr2_ == R(1, 4) and fr2_ * 360 == 90, pis(x_))
printed('rule 5 ex C', x_, rim(n_[0]), fr2_, fr2_ * 360); says('rule 5 ex C', x_, r'$\dfrac{5\pi}{20\pi} = \dfrac{1}{4}$', r'$\dfrac{1}{4} \cdot 360^\circ = 90^\circ$', 'An arc of length')
x_ = ex_only(5, 'D'); n_, _ = pin('rule 5 ex D', x_, [6], pi=[12, 36]); sec_ = pis(x_)[0]; fr2_ = sec_ / disc(n_[0])
ok('rule 5 ex D: a sector of 12 pi in a circle of area 36 pi is a third of the circle', pis(x_) == [sec_, disc(n_[0])] and sec_ == 12 * PI and fr2_ == R(1, 3) and fr2_ * 360 == 120, pis(x_))
printed('rule 5 ex D', x_, disc(n_[0]), fr2_, fr2_ * 360); says('rule 5 ex D', x_, r'$\dfrac{12\pi}{36\pi} = \dfrac{1}{3}$', r'$\dfrac{1}{3} \cdot 360^\circ = 120^\circ$', 'A sector has an area of')
x_ = ex_only(5, 'E'); n_, _ = pin('rule 5 ex E', x_, [16, 8, 8, '25.1']); ok('rule 5 ex E: the radius is half of the diameter', n_[2] == n_[0] / 2)
printed('rule 5 ex E', x_, disc(n_[2]) / n_[1], rim(n_[2]) / n_[1]); about('rule 5 ex E', x_, disc(n_[2]) / n_[1], '25.1', 1)
says('rule 5 ex E', x_, r'$\dfrac{64\pi}{8} = 8\pi$ square inches', r'$\dfrac{16\pi}{8} = 2\pi$ inches', 'equal slices', 'a crust of length'); ok('rule 5 ex E: 64 pi is the area and 16 pi is the circumference of the pizza', (disc(n_[2]), rim(n_[2])) == (64 * PI, 16 * PI))
x_ = ex_only(5, 'F'); _, d_ = pin('rule 5 ex F', x_, [], [100]); printed('rule 5 ex F', x_, 360 - d_[0]); ok('rule 5 ex F: 260 degrees', 360 - d_[0] == 260); says('rule 5 ex F', x_, 'The rest of the circle')
pin('rule 5 note', note_of(5), [])

# Rule 6: volume of prisms and cylinders
t6 = rule_text(6); bx_ = B.BOX; cy_ = B.CYL
says('rule 6', t6, 'the area of its base times its height', 'a volume is in cubic units', 'rectangular prism', 'the radius is squared and the height is not')
x_ = ex_only(6, 'A'); n_, _ = pin('rule 6 ex A', x_, [5, 3, 4]); ok('rule 6 ex A: the box of the figure', n_ == [bx_['l'], bx_['w'], bx_['h']] and side_labels('r_box') == ['5', '4', '3'], side_labels('r_box'))
printed('rule 6 ex A', x_, box_vol(*n_)); ok('rule 6 ex A: 60', box_vol(*n_) == 60); found('rule 6', l=n_[0], w=n_[1], h=n_[2], B=n_[0] * n_[1], V=box_vol(*n_))
x_ = ex_only(6, 'B'); n_, _ = pin('rule 6 ex B', x_, [3, 8, 226]); ok('rule 6 ex B: the cylinder of the figure', n_[:2] == [cy_['r'], cy_['h']] and side_labels('r_cyl') == ['3', '8'], side_labels('r_cyl'))
printed('rule 6 ex B', x_, cyl_vol(*n_[:2])); about('rule 6 ex B', x_, cyl_vol(*n_[:2]), '226', 0); ok('rule 6 ex B: 72 pi', cyl_vol(*n_[:2]) == 72 * PI); found('rule 6', r=n_[0], h=n_[1], B=disc(n_[0]), V=cyl_vol(*n_[:2]))
says('rule 6 ex B', x_, r'$\pi \cdot 3^2 \cdot 8 = 72\pi$', 'a radius of', 'a height of')
x_ = ex_only(6, 'C'); n_, _ = pin('rule 6 ex C', x_, [4, 125, 5]); printed('rule 6 ex C', x_, box_vol(n_[0], n_[0], n_[0])); ok('rule 6 ex C: 4 cubed is 64, and 5 cubed is 125', box_vol(n_[0], n_[0], n_[0]) == 64 and box_vol(n_[2], n_[2], n_[2]) == n_[1])
found('rule 6', s=n_[0], V=box_vol(n_[0], n_[0], n_[0])); says('rule 6 ex C', x_, r'$4^3 = 64$', r'$5^3 = 125$')
x_ = ex_only(6, 'D'); n_, _ = pin('rule 6 ex D', x_, [10, 6, 8]); ba_ = shoelace([(0, 0), (n_[1], 0), (0, n_[2])])
printed('rule 6 ex D', x_, ba_, ba_ * n_[0]); ok('rule 6 ex D: base 24 and volume 240', (ba_, ba_ * n_[0]) == (24, 240)); says('rule 6 ex D', x_, 'right triangle with legs of', 'A prism is')
x_ = ex_only(6, 'E'); n_, _ = pin('rule 6 ex E', x_, [180, 6, 5]); hv_ = n_[0] / shoelace(rect_pts(n_[1], n_[2])); printed('rule 6 ex E', x_, hv_); ok('rule 6 ex E: height 6', hv_ == 6 and box_vol(n_[1], n_[2], hv_) == n_[0])
says('rule 6 ex E', x_, r'$\dfrac{180}{6 \cdot 5} = 6$')
x_ = ex_only(6, 'F'); n_, _ = pin('rule 6 ex F', x_, [10, 4, 5]); ok('rule 6 ex F: the radius is half of the diameter', n_[2] == n_[0] / 2); printed('rule 6 ex F', x_, cyl_vol(n_[2], n_[1])); ok('rule 6 ex F: 100 pi', cyl_vol(n_[2], n_[1]) == 100 * PI)
says('rule 6 ex F', x_, 'a diameter of', 'Its radius is', r'$\pi \cdot 5^2 \cdot 4 = 100\pi$')
x_ = note_of(6); n_, _ = pin('rule 6 note', x_, [4, 2]); rr_, hh_ = LETTERS['r'], LETTERS['h']
ok('rule 6 note: twice the radius gives 4 times the volume, and twice the height gives 2 times', sp.simplify(cyl_vol(2 * rr_, hh_) / cyl_vol(rr_, hh_)) == n_[0] and sp.simplify(cyl_vol(rr_, 2 * hh_) / cyl_vol(rr_, hh_)) == n_[1])
says('rule 6 note', x_, 'Doubling the radius multiplies the volume by', 'doubling the height multiplies it by')

# Rule 7: central and inscribed angles
t7 = rule_text(7)
says('rule 7', t7, 'the inscribed angle is half of the central angle', 'an angle inscribed in a semicircle is a right angle', 'perpendicular to the radius at that point', 'all radii of a circle are equal')


def inscribed(central, where=100.0):
    """The inscribed angle on an arc, measured on a unit circle from the points themselves."""
    pa_, pb_ = [(math.cos(math.radians(270 + s_ * central / 2.0)), math.sin(math.radians(270 + s_ * central / 2.0))) for s_ in (-1, 1)]
    pc_ = (math.cos(math.radians(where)), math.sin(math.radians(where)))
    return angle_at(pc_, pa_, pb_)


x_ = ex_only(7, 'A'); _, d_ = pin('rule 7 ex A', x_, [], [80, 80]); ok('rule 7 ex A: the central angle of the figure', d_[0] == B.INSC['central'] and angle_labels('r_insc') == ['80°', '40°'])
ok('rule 7 ex A: measured on a circle, the inscribed angle is 40 degrees wherever its vertex is', all(abs(inscribed(float(d_[0]), w_) - float(d_[0]) / 2) < 1e-9 for w_ in (100.0, 60.0, 135.0)))
printed('rule 7 ex A', x_, d_[0] / 2); says('rule 7 ex A', x_, r'$\dfrac{80^\circ}{2} = 40^\circ$', 'cuts off the same arc', r'so arc $AB$ measures')
x_ = ex_only(7, 'B'); _, d_ = pin('rule 7 ex B', x_, [], [35]); printed('rule 7 ex B', x_, 2 * d_[0]); ok('rule 7 ex B: an arc of 70 degrees', abs(inscribed(float(2 * d_[0])) - float(d_[0])) < 1e-9 and 2 * d_[0] == 70)
x_ = ex_only(7, 'C'); _, d_ = pin('rule 7 ex C', x_, [], [25]); printed('rule 7 ex C', x_, 90 - d_[0])
pc_ = (math.cos(math.radians(2 * float(d_[0]))), math.sin(math.radians(2 * float(d_[0]))))                                  # the point C that makes angle CAB 25 degrees, with A = (-1, 0) and B = (1, 0)
ok('rule 7 ex C: measured on a circle, the angles are 25, 65 and 90 degrees', abs(angle_at((-1, 0), pc_, (1, 0)) - float(d_[0])) < 1e-9 and abs(angle_at((1, 0), pc_, (-1, 0)) - float(90 - d_[0])) < 1e-9
   and abs(angle_at(pc_, (-1, 0), (1, 0)) - 90) < 1e-9 and 90 - d_[0] == 65)
says('rule 7 ex C', x_, 'is a diameter of a circle', 'is a right angle')
x_ = ex_only(7, 'D'); _, d_ = pin('rule 7 ex D', x_, [], [100]); printed('rule 7 ex D', x_, (180 - d_[0]) / 2); ok('rule 7 ex D: 40 degrees', (180 - d_[0]) / 2 == 40); says('rule 7 ex D', x_, 'isosceles', 'Two radii')
x_ = ex_only(7, 'E'); n_, _ = pin('rule 7 ex E', x_, [5, 12]); po_ = sp.sqrt(n_[0] ** 2 + n_[1] ** 2); printed('rule 7 ex E', x_, po_)
ok('rule 7 ex E: 13, measured from the points', po_ == 13 and abs(dist((0, 0), (float(n_[1]), float(n_[0]))) - 13) < 1e-9); says('rule 7 ex E', x_, r'$\sqrt{5^2 + 12^2} = \sqrt{169} = 13$', 'meets the tangent at a right angle', 'the distance from $P$ to the center')
pin('rule 7 note', note_of(7), [])

# Rule 8: surface area, and the volume of cones, pyramids and spheres
t8 = rule_text(8)
says('rule 8', t8, 'the total area of its outside faces', 'one third of the volume', 'three pairs of matching faces', 'two circles and a side that unrolls into a rectangle')
box_formula(8, 'surface of a box', 0, dict(l=bx_['l'], w=bx_['w'], h=bx_['h']), box_surface(bx_['l'], bx_['w'], bx_['h'])); box_formula(8, 'surface of a cube', 0, {'s': 4}, 6 * shoelace(rect_pts(4, 4)))
box_formula(8, 'surface of a cylinder', 0, dict(r=cy_['r'], h=cy_['h']), cyl_surface(cy_['r'], cy_['h']))
ok('rule 8: a length scales by k, a surface by k squared and a volume by k cubed', [str(tex_val(f_)) for f_ in formulas(frows(8)['scale'])] == ['k', 'k**2', 'k**3'], formulas(frows(8)['scale']))
x_ = ex_only(8, 'A'); n_, _ = pin('rule 8 ex A', x_, [5, 3, 4, 15, 20, 12]); ok('rule 8 ex A: the faces of the box of Rule 6', n_[:3] == [bx_['l'], bx_['w'], bx_['h']] and n_[3:] == box_faces(*n_[:3]), box_faces(*n_[:3]))
printed('rule 8 ex A', x_, box_surface(*n_[:3])); ok('rule 8 ex A: 94', box_surface(*n_[:3]) == 94); says('rule 8 ex A', x_, 'there are two of each')
x_ = ex_only(8, 'B'); n_, _ = pin('rule 8 ex B', x_, [4, 16]); ok('rule 8 ex B: each face is 16', n_[1] == shoelace(rect_pts(n_[0], n_[0]))); printed('rule 8 ex B', x_, 6 * n_[1]); ok('rule 8 ex B: 96', 6 * n_[1] == 96 == box_surface(n_[0], n_[0], n_[0]))
x_ = ex_only(8, 'C'); n_, _ = pin('rule 8 ex C', x_, [3, 8, 8], pi=[6, 48]); ok('rule 8 ex C: the cylinder of Rule 6, as the figure lays it flat', n_ == [cy_['r'], cy_['h'], cy_['h']] and side_labels('r_net') == ['8', '6π', '3'], side_labels('r_net'))
printed('rule 8 ex C', x_, 2 * disc(n_[0]), rim(n_[0]), rim(n_[0]) * n_[1], cyl_surface(n_[0], n_[1])); ok('rule 8 ex C: 18 pi, 48 pi and 66 pi', (2 * disc(n_[0]), rim(n_[0]) * n_[1], cyl_surface(n_[0], n_[1])) == (18 * PI, 48 * PI, 66 * PI))
says('rule 8 ex C', x_, r'$2 \cdot \pi \cdot 3^2 = 18\pi$', r'a rectangle that is $6\pi$ by $8$', r'$18\pi + 48\pi = 66\pi$', 'closed cylinder')
x_ = ex_only(8, 'D'); n_, _ = pin('rule 8 ex D', x_, [3, 4]); printed('rule 8 ex D', x_, cyl_vol(*n_) / 3); ok('rule 8 ex D: 12 pi', cyl_vol(*n_) / 3 == 12 * PI); found('rule 8', r=n_[0], h=n_[1], B=disc(n_[0]), V=cyl_vol(*n_) / 3)
says('rule 8 ex D', x_, 'A cone has')
x_ = ex_only(8, 'E'); n_, _ = pin('rule 8 ex E', x_, [6]); printed('rule 8 ex E', x_, ball(n_[0])); ok('rule 8 ex E: 288 pi', ball(n_[0]) == 288 * PI); found('rule 8', r=n_[0], V=ball(n_[0])); says('rule 8 ex E', x_, 'A sphere has')
ok('the volume of a sphere, by adding thin slices: it agrees with four thirds pi r cubed', same(sp.integrate(PI * (36 - LETTERS['x'] ** 2), (LETTERS['x'], -6, 6)), ball(6)))
x_ = ex_only(8, 'F'); n_, _ = pin('rule 8 ex F', x_, [6, 4]); bs_ = shoelace(rect_pts(n_[0], n_[0])); printed('rule 8 ex F', x_, bs_ * n_[1] / 3); ok('rule 8 ex F: 48', bs_ * n_[1] / 3 == 48); found('rule 8', B=bs_, h=n_[1], V=bs_ * n_[1] / 3)
says('rule 8 ex F', x_, 'A pyramid has a square base')
ok('the volume of a cone and of a pyramid, by adding thin slices: one third of the base times the height',
   same(sp.integrate(PI * (3 * LETTERS['x'] / 4) ** 2, (LETTERS['x'], 0, 4)), cyl_vol(3, 4) / 3) and same(sp.integrate((6 * LETTERS['x'] / 4) ** 2, (LETTERS['x'], 0, 4)), 48))
x_ = note_of(8); pin('rule 8 note', x_, []); says('rule 8 note', x_, 'recall of complex formulas is not required', 'often prints the formula that it needs')

# the intro: what the test covers (checked on act.org, 11 December 2026)
intro_ = RU[:RU.index('Rule 1</span>')]
ok('intro: Geometry is 17 to 20 percent', nums(intro_) == [17, 20], nums(intro_))
says('intro', intro_, 'surface area and volume measurements', 'the composition of objects', 'solving for missing values in circles and other figures', 'knowledge of basic formulas is assumed',
     'recall of complex formulas is not required', 'figures are not necessarily drawn to scale', 'This sheet covers six skills', 'Two less common skills')

# common mistakes
x_ = mistake_text(1); n_, _ = pin('mistake 1', x_, [9, 5, 4]); ok('mistake 1: the parallelogram of Rule 1', n_ == [Q['pb'], Q['ps'], Q['ph']]); pp_ = para_pts(n_[0], n_[1], n_[2])
printed('mistake 1', x_, shoelace(pp_), n_[0] * n_[1]); says('mistake 1', x_, r'$9 \cdot 4 = 36$, not $9 \cdot 5 = 45$', 'slanted sides of', 'a height of')
x_ = mistake_text(2); n_, _ = pin('mistake 2', x_, [10, 6, 6], pi=[3]); arc_ = rim(n_[1] / 2) / 2; ok('mistake 2: the curved edge is 3 pi', pis(x_) == [arc_] and arc_ == 3 * PI and n_[2] == n_[1], pis(x_))
printed('mistake 2', x_, arc_, 2 * n_[0] + n_[1] + arc_, 2 * n_[0] + 2 * n_[1] + arc_); says('mistake 2', x_, r'$10 + 10 + 6 + 3\pi$, not $10 + 10 + 6 + 6 + 3\pi$', 'semicircle attached along one side of')
x_ = mistake_text(3); n_, _ = pin('mistake 3', x_, [4, 6]); printed('mistake 3', x_, turn_sum(6), 6 * 180); ok('mistake 3: a hexagon is cut into 4 triangles', n_ == [6 - 2, 6] and turn_sum(6) == 720)
says('mistake 3', x_, r'$(6 - 2) \cdot 180^\circ = 720^\circ$, not $6 \cdot 180^\circ = 1{,}080^\circ$', 'hexagon')
x_ = mistake_text(4); n_, _ = pin('mistake 4', x_, [10, 5]); ok('mistake 4: the radius is half of the diameter', n_[1] == n_[0] / 2); printed('mistake 4', x_, disc(n_[1]), disc(n_[0]))
says('mistake 4', x_, r'$\pi \cdot 5^2 = 25\pi$, not $\pi \cdot 10^2 = 100\pi$', 'a diameter of', 'a radius of')
x_ = mistake_text(5); n_, _ = pin('mistake 5', x_, [6]); printed('mistake 5', x_, rim(n_[0]), disc(n_[0])); says('mistake 5', x_, r'the circumference is $2\pi \cdot 6 = 12\pi$', r'the area is $\pi \cdot 6^2 = 36\pi$')
ok('mistake 5: a length has r and an area has r squared', [str(tex_val(f_)) for f_ in formulas(plain(x_))[-2:]] == ['r', 'r**2'])
x_ = mistake_text(6); n_, d_ = pin('mistake 6', x_, [8], [90, 90]); printed('mistake 6', x_, part(d_[0]) * rim(n_[0])); ok('mistake 6: 4 pi', part(d_[0]) * rim(n_[0]) == 4 * PI and rim(n_[0]) == 16 * PI and part(d_[0]) == R(1, 4))
says('mistake 6', x_, r'its length is $\dfrac{1}{4} \cdot 16\pi = 4\pi$', 'A length depends on the radius')
x_ = mistake_text(7); _, d_ = pin('mistake 7', x_, [], [80, 40, 160]); ok('mistake 7: half of 80 is 40, and twice 80 is 160', d_[1] == d_[0] / 2 and d_[2] == 2 * d_[0] and abs(inscribed(float(d_[0])) - float(d_[1])) < 1e-9)
says('mistake 7', x_, 'The inscribed angle is the smaller of the two')
x_ = mistake_text(8); n_, _ = pin('mistake 8', x_, [2, 3, 4, 24, 4, 6, 8, 192, 8, 2]); v1_ = box_vol(*n_[:3]); v2_ = box_vol(*[2 * v for v in n_[:3]])
ok('mistake 8: 24, then 192, which is 8 times as much', n_[3] == v1_ and n_[4:7] == [2 * v for v in n_[:3]] and n_[7] == v2_ and n_[8] == v2_ / v1_ and n_[9] == 2); printed('mistake 8', x_, v2_ / v1_); says('mistake 8', x_, r'$2^3 = 8$', 'Doubling each side')

# every number on the rules page is one of the pinned numbers above or a value that this script worked out
for lb_, (text_, pinned_) in PINS.items():
    accounted(lb_, text_, pinned_, REC.get(lb_, []), [180] if lb_.startswith('rule 3') or lb_.startswith('rule 7') or lb_ == 'mistake 3' else [], [360] if lb_.startswith(('rule 3', 'rule 5')) else [])
ok('every example, note and common mistake on the rules page was read', len(PINS) == sum(len(re.findall(r'Example \w</span>', rule_text(n))) + 1 for n in range(1, N_RULES + 1)) + 8, len(PINS))

# wording that carries the mathematics: the rows of the formula boxes that are written in words, the notes, and the names of the rules and of the common mistakes
for n_rule, row_, phrase_ in [
        (1, 'parallelogram', 'where the height $h$ is perpendicular to the base $b$'), (1, 'trapezoid', 'where $b_1$ and $b_2$ are the parallel sides'),
        (2, 'add', 'split the figure into rectangles, triangles and parts of circles, then add their areas'),
        (2, 'subtract', 'the area of the whole figure minus the area of the part that is not shaded'),
        (2, 'missing sides', 'find an unlabeled side by adding or subtracting the sides that are parallel to it'),
        (2, 'perimeter', 'add only the edges on the outside. An edge where two pieces meet is inside the figure, so it is not part of the perimeter'),
        (3, 'exterior angles', 'the exterior angles of a polygon add to'), (3, 'parallelogram', 'opposite angles are equal, and two angles next to each other add to'),
        (4, 'circumference', 'which is also'), (4, 'working backward', 'from a circumference, divide by'), (4, 'working backward', 'From an area, divide by'), (4, 'exact or decimal', 'is exact. For a decimal, use the'),
        (5, 'the fraction', 'a central angle of'), (5, 'arc measure', 'the measure of an arc, in degrees, equals its central angle. The length of an arc is a distance, so it depends on the radius'),
        (5, 'working backward', 'divide an arc length by the circumference, or a sector area by the area of the circle, to get the fraction'),
        (6, 'the idea', 'is the area of the base'), (6, 'triangular prism', 'the base is a triangle. Find its area, then multiply by the length of the prism'), (6, 'units', 'a volume is in cubic units'),
        (7, 'central angle', 'a central angle equals the measure of its arc'),
        (7, 'inscribed angle', 'an inscribed angle equals half the measure of its arc, so it is half of the central angle on the same arc'),
        (7, 'semicircle', 'A triangle with a diameter as one side and its third vertex on the circle is a right triangle'),
        (7, 'radii', 'two radii and the chord between their ends make an isosceles triangle'), (7, 'tangent', 'a tangent line touches the circle at one point, and it is perpendicular to the radius at that point'),
        (8, 'cone or pyramid', 'is the area of the base. For a cone'), (8, 'scale', 'when each length of a solid is multiplied by')]:
    ok('rule %d: the row "%s" of the formula box says: %s' % (n_rule, row_, phrase_), phrase_ in frows(n_rule).get(row_, ''), frows(n_rule).get(row_))
ok('the rows of the formula boxes, in order', [list(frows(n)) for n in range(1, N_RULES + 1)] == [
    ['rectangle', 'square', 'parallelogram', 'trapezoid', 'units'], ['add', 'subtract', 'missing sides', 'perimeter'], ['angle sum', 'common sums', 'regular polygon', 'exterior angles', 'parallelogram'],
    ['diameter', 'circumference', 'area', 'working backward', 'exact or decimal'], ['the fraction', 'arc length', 'sector area', 'arc measure', 'working backward'],
    ['the idea', 'box', 'cube', 'cylinder', 'triangular prism', 'units'], ['central angle', 'inscribed angle', 'semicircle', 'radii', 'tangent'],
    ['surface of a box', 'surface of a cube', 'surface of a cylinder', 'cone or pyramid', 'sphere', 'scale']], [list(frows(n)) for n in range(1, N_RULES + 1)])
says('rule 1 note', note_of(1), 'the average of the two parallel sides, times the height'); says('rule 2 note', note_of(2), 'adds its width on both sides, so each dimension grows by twice the width')
says('rule 3 note', note_of(3), 'It divides evenly into'); says('rule 4 note', note_of(4), 'Check whether a question gives the radius or the diameter', 'The area formula uses the radius')
says('rule 5 note', note_of(5), 'Find the fraction first. The same fraction gives the arc length from the circumference and the sector area from the area of the circle')
says('rule 7 note', note_of(7), 'At the center, the angle equals its arc. On the circle, the angle is half of its arc')
says('rule 5', t5, 'An arc is a part of the circumference, and a sector is a slice of the circle between two radii'); says('rule 7', t7, 'A central angle has its vertex at the center of a circle. An inscribed angle has its vertex on the circle')
says('rule 8', t8, 'A cone or a pyramid holds one third of the volume of the cylinder or the prism with the same base and height'); says('rule 6', t6, 'has the same cross-section from bottom to top')
says('rule 4', t4, 'the circumference is the distance around the circle, and the area is the space inside it'); says('rule 1', t1, 'Perimeter is the distance around a figure, and area is the space inside it')
says('rule 2', t2, 'Find its area by adding the pieces, or by subtracting a piece that was removed from a larger figure')
ok('the names of the rules', re.findall(r'Rule \d</span><span class="rname">(.*?)</span>', RU) == ['Area and perimeter of rectangles, parallelograms and trapezoids', 'Composite figures', 'Angles in polygons',
   'Circumference and area of a circle', 'Arcs and sectors', 'Volume of prisms and cylinders', 'Central and inscribed angles', 'Surface area, and the volume of cones, pyramids and spheres'])
ok('the names of the common mistakes', re.findall(r'Common mistake \d</span><span class="rname">(.*?)</span>', RU) == ['using a slanted side as the height', 'counting an inside edge in a perimeter',
   'forgetting to subtract 2 in the angle sum', 'using the diameter as the radius', 'switching the circumference and area formulas', 'giving the arc measure when the question asks for the arc length',
   'doubling an inscribed angle that should be halved', 'doubling the volume when each side is doubled'], re.findall(r'Common mistake \d</span><span class="rname">(.*?)</span>', RU))
says('mistake 1', mistake_text(1), 'The height is perpendicular to the base'); says('mistake 2', mistake_text(2), 'The side where the two pieces meet is inside the figure')
says('mistake 3', mistake_text(3), 'A hexagon is cut into $4$ triangles, not $6$'); says('mistake 5', mistake_text(5), 'A circumference is a length, so its formula has $r$. An area has $r^2$')
says('mistake 6', mistake_text(6), r'measures $90^\circ$, but its length is'); says('mistake 8', mistake_text(8), 'times the volume, not $2$ times')
says('intro', intro_, r'which ACT lists at $17$ to $20$ percent of the scored math questions', 'belong to the Geometry reporting category', 'so work from the numbers and marks in a figure, not from how it looks')

# formulas that no example works out on its own: the angle sum in the lead of Rule 3 and the sphere row of Rule 8
lead3_ = [f_ for f_ in formulas(t3[:t3.index('fbox')]) if 'cdot' in f_]
ok('rule 3 lead: one angle sum formula', len(lead3_) == 1, lead3_)
for sides_ in (5, 8, 12):
    got_ = to_obj(lead3_[0], {'n': sides_}) if lead3_ else None
    ok('rule 3 lead: the angle sum formula gives %d for %d sides' % (turn_sum(sides_), sides_), got_ is not None and not free(got_) and same(got_, turn_sum(sides_)), got_)
sph_ = formulas(frows(8)['sphere'])[0]
for rad_ in (2, 3, 6):
    got_ = to_obj(sph_.split('=')[1], {'r': rad_})
    ok('rule 8: the sphere formula gives %s for a radius of %d' % (ball(rad_), rad_), not free(got_) and same(got_, ball(rad_)), got_)

# ───────────────────────── 4. worked examples and their quick checks ─────────────────────────
def given(q):
    """The first sentence of a solution, which lists what is given."""
    return q['sol'][:q['sol'].index('<br>')]


def drawn(p, q, sc=1.0):
    """The length that the drawn segment from p to q stands for, at the scale of its figure."""
    return dist(p, q) * sc


def on_circle(name, p, k=0):
    """The point p is drawn on the k-th circle of the figure."""
    c_ = FG[name]['circles'][k]
    return near(dist(p, c_['c']), c_['r'])


def shaded(name, k=0):
    """The area of the k-th shaded region of a figure, from its drawn outline. A curved edge is drawn as short straight pieces,
    so the area is a little under the exact one."""
    p = FG[name]['polys'][k]['pts']
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


def close(a, b, tol=1e-2):
    """Equal within the small loss of a curve drawn as straight pieces."""
    return abs(float(a) - float(b)) <= tol * abs(float(b))


def corners(name, n):
    """The corners of a figure whose first n segments go around it."""
    return [g_['a'] for g_ in FG[name]['segs'][:n]]


def has_seg(name, p, q, cls=None):
    return any({tuple(g_['a']), tuple(g_['b'])} == {tuple(p), tuple(q)} and g_.get('cls') == cls for g_ in FG[name]['segs'])


def cylinder_drawn(name, r, h, sc, label_len):
    """A cylinder figure: an oval rim as wide as the diameter at the top and at the bottom, two straight sides as tall as the height,
    the back of the bottom rim dashed, and a dashed line of the labeled length (the radius or the diameter) across the top."""
    f = FG[name]; rim_ = f['polys'][0]['pts']; top_y = f['sides'][0]['a'][1]; ry = max(p[1] for p in rim_) - top_y; rd = float(r) / sc
    ok('figure %s: the top rim is an oval as wide as the diameter' % name, f['polys'][0]['cls'] == 'ln' and 0 < ry < rd and len(rim_) >= 40
       and all(abs((p[0] / rd) ** 2 + ((p[1] - top_y) / ry) ** 2 - 1) < 0.01 for p in rim_) and near(max(p[0] for p in rim_) - min(p[0] for p in rim_), 2 * rd), ry)
    ok('figure %s: the two straight sides are as tall as the height, one at each end of the diameter' % name, all(near(drawn(g['a'], g['b'], sc), h) and g['a'][0] == g['b'][0] and g.get('cls') is None for g in f['segs'][:2])
       and near(f['segs'][0]['a'][0], -rd) and near(f['segs'][1]['a'][0], rd) and near(top_y - min(f['segs'][0]['a'][1], f['segs'][0]['b'][1]), float(h) / sc))
    low_ = f['segs'][2:-1]; base_y = top_y - float(h) / sc
    ok('figure %s: the bottom rim matches the top rim, solid in front and dashed at the back' % name, len(low_) >= 30 and all(abs((p[0] / rd) ** 2 + ((p[1] - base_y) / ry) ** 2 - 1) < 0.01 for g in low_ for p in (g['a'], g['b']))
       and all((g.get('cls') == 'dash') == ((g['a'][1] + g['b'][1]) / 2 > base_y) for g in low_))
    lab_ = f['segs'][-1]
    ok('figure %s: the labeled dashed line across the top is %s long' % (name, label_len), lab_.get('cls') == 'dash' and lab_['a'][1] == lab_['b'][1] == top_y and near(drawn(lab_['a'], lab_['b'], sc), label_len)
       and (lab_['a'], lab_['b']) == (f['sides'][0]['a'], f['sides'][0]['b']) and near(lab_['b'][0], rd), lab_)
    ok('figure %s: the height label is on a straight side' % name, (f['sides'][1]['a'], f['sides'][1]['b']) in [(g['a'], g['b']) for g in f['segs'][:2]])


XS = LETTERS['x']

# step 1: the height and the area of an isosceles trapezoid
s = S[0]; n_ = nums(s['prob']); sl_ = side_labels('s1')
ok('step 1: parallel sides of 7 and 25 and slanted sides of 15, in the question, on the figure and in the givens', n_ == [7, 25, 15] and sl_ == ['25', '7', '15', '15']
   and (B.S1['top'], B.S1['bottom'], B.S1['leg']) == (7, 25, 15) and nums(given(s)) == n_, (n_, sl_, nums(given(s))))
top_, bot_, leg_ = n_; lead_ = (bot_ - top_) / 2; hv_ = sp.sqrt(leg_ ** 2 - lead_ ** 2); tp_ = trap_pts(top_, bot_, hv_)
ok('step 1: the right triangle has a base of 9, the height is 12 and the area is 192', (bot_ - top_, lead_, hv_, shoelace(tp_)) == (18, 9, 12, 192), (lead_, hv_, shoelace(tp_)))
ok('step 1: the corner points give slanted sides of 15', edges(tp_)[1] == leg_ and edges(tp_)[3] == leg_, edges(tp_))
printed('step 1 sol', s['sol'], bot_ - top_, lead_, hv_, shoelace(tp_)); ok('step 1 sol: 15 squared minus 9 squared is 144', leg_ ** 2 - lead_ ** 2 == 144)
says('step 1 sol', s['sol'], r'$25 - 7 = 18$', r'$\dfrac{18}{2} = 9$', r'$\sqrt{15^2 - 9^2} = \sqrt{144} = 12$', r'$\dfrac{1}{2}(7 + 25) \cdot 12 = 192$', 'split evenly between the two ends')
found('step 1 rule', p=top_, q=bot_, h=hv_, A=shoelace(tp_))
printed('step 1 trap', s['trap'], HALF * (top_ + bot_) * leg_); says('step 1 trap', s['trap'], 'Using the slanted side as the height', 'it is shorter than the slanted side'); ok('step 1 trap: the height is shorter than the slanted side', hv_ < leg_)
sc_ = read_figure('s1'); f_ = FG['s1']; a_, b_, c_, d_ = corners('s1', 4); dash_ = f_['segs'][4]
ok('figure s1: the parallel sides are drawn parallel, and the dashed height runs from the end of the shorter one to the longer one', parallel(a_, b_, d_, c_) and dash_.get('cls') == 'dash' and dash_['a'] == d_
   and near(drawn(dash_['a'], dash_['b'], sc_), hv_) and near(drawn(a_, dash_['b'], sc_), lead_) and f_['rights'][0]['at'] == dash_['b'], (drawn(dash_['a'], dash_['b'], sc_), drawn(a_, dash_['b'], sc_)))
ok('figure s1: each label is on its own side', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(a_, b_), (d_, c_), (a_, d_), (b_, c_)])
says('step 1', s['prob'], 'In the trapezoid above', 'What is the height of the trapezoid?', 'What is its area?')
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 1 quick check: base 12 and height 5', n_ == [12, 5], n_); pp_ = para_pts(n_[0], sp.sqrt(n_[1] ** 2 + 1), n_[1])
typed('step 1 quick check', m_['accept'], shoelace(pp_), ['60', '60.0'], ['17', '34', '30', '120']); printed('step 1 quick check', m_['exp'], shoelace(pp_)); found('step 1 rule', b=n_[0], h=n_[1], A=shoelace(pp_))
says('step 1 quick check', m_['q'], 'A parallelogram has a base of', 'Its area is')

# step 2: a window made of a rectangle and a semicircle
s = S[1]; n_ = nums(s['prob']); sl_ = side_labels('s2')
ok('step 2: a rectangle 6 wide and 4 tall, in the question, on the figure and in the givens', n_ == [6, 4] and sl_ == ['6', '4'] and (B.S2['w'], B.S2['h']) == (6, 4) and nums(given(s)) == n_, (n_, sl_))
wd_, ht_ = n_; rv_ = wd_ / 2; ar_ = shoelace(rect_pts(wd_, ht_)) + disc(rv_) / 2; edge_ = rim(rv_) / 2; pm_ = 2 * ht_ + wd_ + edge_
ok('step 2: radius 3, area 24 + 4.5 pi, curved edge 3 pi, perimeter 14 + 3 pi', (rv_, edge_) == (3, 3 * PI) and same(ar_, 24 + R(9, 2) * PI) and same(pm_, 14 + 3 * PI), (ar_, pm_))
printed('step 2 sol', s['sol'], rv_, ar_, edge_, pm_); about('step 2 sol', s['sol'], ar_, '38.1', 1); about('step 2 sol', s['sol'], pm_, '23.4', 1)
says('step 2 sol', s['sol'], r'$6 \cdot 4 + \dfrac{1}{2} \cdot \pi \cdot 3^2$ $= 24 + 4.5\pi$', r'$\dfrac{1}{2} \cdot 2\pi \cdot 3 = 3\pi$', r'$4 + 6 + 4 + 3\pi = 14 + 3\pi$', 'two sides of $4$, the bottom of $6$', 'square feet', 'half of a circumference')
ok('step 2 sol: the numbers named in the solution', nums(s['sol']) == [wd_, ht_, F('38.1'), ht_, wd_, F('23.4')], nums(s['sol']))
says('step 2 trap', s['trap'], 'Adding the top side of the rectangle to the perimeter', 'it is not part of the outside edge'); ok('step 2 trap: no number in the note', values_in(s['trap']) == [])
sc_ = read_figure('s2'); f_ = FG['s2']; a_, b_ = f_['sides'][0]['a'], f_['sides'][0]['b']; d_ = f_['sides'][1]['b']; c_ = [b_[0], d_[1]]; mid_ = [(c_[0] + d_[0]) / 2, d_[1]]; arc_ = f_['segs'][4:]
ok('figure s2: three solid sides, and the top side of the rectangle is dashed', has_seg('s2', d_, a_) and has_seg('s2', a_, b_) and has_seg('s2', b_, c_) and has_seg('s2', d_, c_, 'dash'))
ok('figure s2: the curve is half of a circle on the top side, with a radius of 3', arc_[0]['a'] == c_ and arc_[-1]['b'] == d_ and all(near(drawn(p_, mid_, sc_), rv_) and p_[1] >= d_[1] for g_ in arc_ for p_ in (g_['a'], g_['b']))
   and all(g_['b'] == h_['a'] for g_, h_ in zip(arc_, arc_[1:])), (arc_[0], arc_[-1]))
ok('figure s2: the shaded region is the whole window', close(shaded('s2') * sc_ ** 2, ar_), (shaded('s2'), float(ar_)))
says('step 2', s['prob'], 'The window above', 'with a semicircle on top', 'What is the area of the window?', 'What is its perimeter?')
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 2 quick check: a square of 10 with a square hole of 4', n_ == [10, 4], n_); left2_ = shoelace(rect_pts(n_[0], n_[0])) - shoelace(rect_pts(n_[1], n_[1]))
typed('step 2 quick check', m_['accept'], left2_, ['84', '84.0'], ['116', '36', '24', '96']); printed('step 2 quick check', m_['exp'], left2_); says('step 2 quick check', m_['exp'], r'$10^2 - 4^2 = 100 - 16 = 84$')

# step 3: the angles of a pentagon
s = S[2]; d_ = degs(s['prob']); al_ = angle_labels('s3')
ok('step 3: an angle of 130 degrees and two angles of x degrees, in the question, on the figure and in the givens', d_ == [130] and al_ == ['130°', 'x°', 'x°'] and B.S3['apex'] == 130 and degs(given(s)) == d_
   and len(FG['s3']['rights']) == 2, (d_, al_))
sum_ = turn_sum(5); xv = solve_for(90 + 90 + d_[0] + 2 * XS - sum_, 'x')
ok('step 3: the angles of a pentagon add to 540, and x = 115', (sum_, xv) == (540, 115), (sum_, xv)); found('step 3 sol', x=xv)
printed('step 3 sol', s['sol'], sum_, 2 * xv, xv); says('step 3 sol', s['sol'], r'$(5 - 2) \cdot 180^\circ = 540^\circ$', r'$90 + 90 + 130 + 2x = 540$', r'$2x = 230$, so $x = 115$', 'two right angles')
ok('step 3 trap: 360 is the sum for four sides, and 540 for five', degs(s['trap']) == [turn_sum(4), turn_sum(5)], degs(s['trap'])); says('step 3 trap', s['trap'], 'a figure with four sides', 'A pentagon has five sides')
read_figure('s3', env={'x': xv}); p_ = corners('s3', 5); in_ = [angle_at(p_[i], p_[i - 1], p_[(i + 1) % 5]) for i in range(5)]
ok('figure s3: a pentagon drawn with angles of 90, 90, 115, 130 and 115 degrees', len(FG['s3']['segs']) == 5 and all(abs(g_ - w_) < ANGLE_TOL for g_, w_ in zip(in_, (90, 90, float(xv), 130, float(xv)))) and abs(sum(in_) - 540) < 5 * ANGLE_TOL, in_)
ok('figure s3: the marks are at the corners they name', [r_['at'] for r_ in FG['s3']['rights']] == [p_[0], p_[1]] and [c_['at'] for c_ in FG['s3']['arcs']] == [p_[3], p_[2], p_[4]])
says('step 3', s['prob'], 'In the pentagon above', 'two angles are right angles', 'What is the value of $x$?')
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 3 quick check: 7 sides', n_ == [7], n_); typed('step 3 quick check', m_['accept'], turn_sum(n_[0]), ['900', '900.0'], ['1260', '1080', '720', '128.57', '900°']); printed('step 3 quick check', m_['exp'], turn_sum(n_[0]))
says('step 3 quick check', m_['q'], 'in degrees'); says('step 3 quick check', m_['exp'], r'$(7 - 2) \cdot 180^\circ = 900^\circ$')

# step 4: from a circumference to a radius and an area
s = S[3]; p_ = pis(s['prob'])
ok('step 4: a circumference of 18 pi, in the question and in the givens', p_ == [18 * PI] and pis(given(s)) == p_ and nums(s['prob']) == [] and s.get('fig') is None, p_)
rv_ = p_[0] / (2 * PI); ok('step 4: radius 9 and area 81 pi', (rv_, disc(rv_), rim(rv_)) == (9, 81 * PI, p_[0]), rv_); found('step 4 rule', r=rv_, C=rim(rv_), A=disc(rv_)); found('step 4 sol', r=rv_)
printed('step 4 sol', s['sol'], rv_, disc(rv_)); about('step 4 sol', s['sol'], disc(rv_), '254', 0); says('step 4 sol', s['sol'], r'$2\pi r = 18\pi$, so $r = 9$ meters', r'$\pi \cdot 9^2 = 81\pi$ square meters')
ok('step 4 trap: 18 is the diameter', nums(s['trap']) == [2 * rv_, 2 * rv_] and p_[0] / PI == 2 * rv_, nums(s['trap'])); says('step 4 trap', s['trap'], 'Dividing the circumference by $\\pi$ gives the diameter', 'the radius is half of that')
says('step 4', s['prob'], 'What is its radius?', 'What is its area?', 'meters')
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 4 quick check: a diameter of 6', n_ == [6], n_); kv_ = disc(n_[0] / 2) / PI; typed('step 4 quick check', m_['accept'], kv_, ['9', '9.0'], ['36', '3', '6', '28.27', '9π'])
printed('step 4 quick check', m_['exp'], n_[0] / 2, disc(n_[0] / 2)); found('step 4 quick check', k=kv_); says('step 4 quick check', m_['q'], 'Its area is $k\\pi$', 'a diameter of')

# step 5: an arc and a sector
s = S[4]; n_ = nums(s['prob']); d_ = degs(s['prob'])
ok('step 5: a radius of 12 and a central angle of 150 degrees, in the question, on the figure and in the givens', n_ == [12] and d_ == [150] and side_labels('s5') == ['12'] and angle_labels('s5') == ['150°']
   and (B.S5['r'], B.S5['deg']) == (12, 150) and nums(given(s)) == n_ and degs(given(s)) == d_, (n_, d_))
rv_, dg_ = n_[0], d_[0]; fr2_ = part(dg_); arc_ = fr2_ * rim(rv_); sec_ = fr2_ * disc(rv_)
ok('step 5: the fraction is 5/12, the arc is 10 pi and the sector is 60 pi', (fr2_, arc_, sec_) == (R(5, 12), 10 * PI, 60 * PI), (fr2_, arc_, sec_))
printed('step 5 sol', s['sol'], fr2_, rim(rv_), arc_, disc(rv_), sec_)
says('step 5 sol', s['sol'], r'$\dfrac{150}{360} = \dfrac{5}{12}$', r'$2\pi \cdot 12 = 24\pi$', r'$\dfrac{5}{12} \cdot 24\pi = 10\pi$', r'$\pi \cdot 12^2 = 144\pi$', r'$\dfrac{5}{12} \cdot 144\pi = 60\pi$')
wrong_ = sp.Rational(dg_, 180) * rim(rv_); printed('step 5 trap', s['trap'], wrong_, fr2_); ok('step 5 trap: dividing by 180 gives 20 pi, twice the arc', wrong_ == 20 * PI == 2 * arc_ and degs(s['trap']) == [180, 360] and nums(s['trap']) == [180], (wrong_, degs(s['trap'])))
says('step 5 trap', s['trap'], 'twice the correct length', r'the fraction is $\dfrac{150}{360}$')
sc_ = read_figure('s5'); L_ = letters_of('s5'); f_ = FG['s5']
ok('figure s5: O is the center, and A and B are on the circle', L_['O'] == f_['circles'][0]['c'] == f_['dots'][0] and on_circle('s5', L_['A']) and on_circle('s5', L_['B']) and near(drawn(L_['O'], L_['B'], sc_), rv_))
ok('figure s5: the radii OA and OB are drawn 150 degrees apart, and the sector between them is shaded', has_seg('s5', L_['O'], L_['A']) and has_seg('s5', L_['O'], L_['B']) and abs(angle_at(L_['O'], L_['A'], L_['B']) - float(dg_)) < ANGLE_TOL
   and close(shaded('s5') * sc_ ** 2, sec_), (angle_at(L_['O'], L_['A'], L_['B']), shaded('s5'), float(sec_)))
says('step 5', s['prob'], 'In the circle above', 'the center is $O$', 'the length of arc $AB$', 'the area of the shaded sector')
m_ = s['micro']; p_ = pis(m_['q']); d_ = degs(m_['q'])
ok('step 5 quick check: a circumference of 40 pi and an angle of 72 degrees', p_ == [40 * PI] and d_ == [72] and nums(m_['q']) == [], (p_, d_)); kv_ = part(d_[0]) * p_[0] / PI
typed('step 5 quick check', m_['accept'], kv_, ['8', '8.0'], ['16', '20', '5', '200', '8π']); printed('step 5 quick check', m_['exp'], part(d_[0]), kv_ * PI); found('step 5 quick check', k=kv_)
says('step 5 quick check', m_['exp'], r'$\dfrac{72}{360} = \dfrac{1}{5}$', r'$\dfrac{1}{5} \cdot 40\pi = 8\pi$')

# step 6: the volume of a cylinder, and a second cylinder with the same volume
s = S[5]; n_ = nums(s['prob']); sl_ = side_labels('s6')
ok('step 6: a diameter of 10 and a height of 6, and a second radius of 10, in the question, on the figure and in the givens', n_ == [10, 6, 10] and sl_ == ['10', '6'] and (B.S6['d'], B.S6['h']) == (10, 6) and nums(given(s)) == n_, (n_, sl_))
rv_ = n_[0] / 2; vol_ = cyl_vol(rv_, n_[1]); h2_ = vol_ / disc(n_[2])
ok('step 6: radius 5, volume 150 pi, and a second height of 1.5', (rv_, vol_, h2_) == (5, 150 * PI, R(3, 2)) and cyl_vol(n_[2], h2_) == vol_, (rv_, vol_, h2_))
found('step 6 rule', r=rv_, h=n_[1], B=disc(rv_), V=vol_); found('step 6 sol', h=h2_)
printed('step 6 sol', s['sol'], rv_, vol_, vol_ / PI, h2_, disc(n_[2]) / disc(rv_), n_[1] / (disc(n_[2]) / disc(rv_)))
says('step 6 sol', s['sol'], r'$\dfrac{10}{2} = 5$', r'$\pi \cdot 5^2 \cdot 6 = 150\pi$', r'$\pi \cdot 10^2 \cdot h = 150\pi$, so $100h = 150$', r'$h = 1.5$', r'the base has $4$ times the area', r'$\dfrac{6}{4} = 1.5$', 'the radius doubled')
ok('step 6 sol: the second radius is twice the first, so the base has 4 times the area', n_[2] == 2 * rv_ and disc(n_[2]) / disc(rv_) == 4 and nums(s['sol']) == n_ + [4], nums(s['sol']))
printed('step 6 trap', s['trap'], cyl_vol(n_[0], n_[1])); ok('step 6 trap: the radius is 5', nums(s['trap']) == [rv_], nums(s['trap'])); says('step 6 trap', s['trap'], r'$\pi \cdot 10^2 \cdot 6 = 600\pi$', 'Using the diameter in the formula')
sc_ = read_figure('s6'); cylinder_drawn('s6', rv_, n_[1], sc_, n_[0])
says('step 6', s['prob'], 'The cylinder above', 'What is its volume?', 'has the same volume and a radius of', 'What is the height of the second cylinder?')
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 6 quick check: a box 6 by 4 by 5', n_ == [6, 4, 5], n_); typed('step 6 quick check', m_['accept'], box_vol(*n_), ['120', '120.0'], ['15', '148', '74', '60']); printed('step 6 quick check', m_['exp'], box_vol(*n_))

# step 7: a central angle, the inscribed angle on its arc, and the isosceles triangle of two radii
s = S[6]; d_ = degs(s['prob']); al_ = angle_labels('s7')
ok('step 7: a central angle of 110 degrees, in the question, on the figure and in the givens', d_ == [110] and al_ == ['110°'] and B.S7['central'] == 110 and degs(given(s)) == d_, (d_, al_))
cen_ = d_[0]; ins_ = cen_ / 2; base_ = (180 - cen_) / 2
ok('step 7: the inscribed angle is 55 degrees and the base angle is 35 degrees', (ins_, base_) == (55, 35) and abs(inscribed(float(cen_), 80.0) - float(ins_)) < 1e-9, (ins_, base_))
printed('step 7 sol', s['sol'], ins_, base_); says('step 7 sol', s['sol'], r'$\angle ACB$ measures $\dfrac{110^\circ}{2} = 55^\circ$', r'$\angle OAB$ measures $\dfrac{180^\circ - 110^\circ}{2} = 35^\circ$', r'$\triangle AOB$ is isosceles')
ok('step 7 trap: 220 is twice 110', degs(s['trap']) == [2 * cen_], degs(s['trap'])); says('step 7 trap', s['trap'], 'Doubling the central angle', 'it is the smaller of the two')
read_figure('s7'); L_ = letters_of('s7'); f_ = FG['s7']
ok('figure s7: O is the center, and A, B and C are on the circle', L_['O'] == f_['circles'][0]['c'] == f_['dots'][0] and all(on_circle('s7', L_[k_]) for k_ in 'ABC'))
ok('figure s7: the segments of the question are drawn: OA, OB, CA, CB and the chord AB', all(has_seg('s7', L_[p_], L_[q_]) for p_, q_ in ('OA', 'OB', 'CA', 'CB', 'AB')) and len(f_['segs']) == 5)
ok('figure s7: the drawn angles are 110 degrees at O, 55 degrees at C and 35 degrees at A', abs(angle_at(L_['O'], L_['A'], L_['B']) - float(cen_)) < ANGLE_TOL and abs(angle_at(L_['C'], L_['A'], L_['B']) - float(ins_)) < ANGLE_TOL
   and abs(angle_at(L_['A'], L_['O'], L_['B']) - float(base_)) < ANGLE_TOL and f_['arcs'][0]['at'] == L_['O'], (angle_at(L_['C'], L_['A'], L_['B']), angle_at(L_['A'], L_['O'], L_['B'])))
says('step 7', s['prob'], 'In the circle above', 'the center is $O$', r'the measure of $\angle ACB$', r'the measure of $\angle OAB$')
m_ = s['micro']; d_ = degs(m_['q'])
ok('step 7 quick check: an inscribed angle of 48 degrees', d_ == [48] and nums(m_['q']) == [], d_); typed('step 7 quick check', m_['accept'], 2 * d_[0], ['96', '96.0'], ['24', '48', '312', '96°']); printed('step 7 quick check', m_['exp'], 2 * d_[0])
ok('step 7 quick check: measured on a circle, an arc of 96 degrees gives an inscribed angle of 48 degrees', abs(inscribed(float(2 * d_[0])) - float(d_[0])) < 1e-9); says('step 7 quick check', m_['q'], 'in degrees')

# step 8: the surface of a can, and a cone with the same radius and height
s = S[7]; n_ = nums(s['prob'])
ok('step 8: a radius of 4 and a height of 10, in the question and in the givens', n_ == [4, 10] and nums(given(s)) == n_ and s.get('fig') is None, n_)
rv_, hv_ = n_; ends_ = 2 * disc(rv_); wall_ = rim(rv_) * hv_; surf_ = cyl_surface(rv_, hv_); cone_ = cyl_vol(rv_, hv_) / 3
ok('step 8: circles 32 pi, side 80 pi, surface 112 pi, cone 160 pi / 3', (ends_, rim(rv_), wall_, surf_, cone_) == (32 * PI, 8 * PI, 80 * PI, 112 * PI, R(160, 3) * PI) and surf_ == ends_ + wall_, (ends_, wall_, surf_, cone_))
found('step 8 rule', r=rv_, h=hv_, V=cone_)
printed('step 8 sol', s['sol'], ends_, rim(rv_), wall_, surf_, cone_); about('step 8 sol', s['sol'], surf_, '352', 0); about('step 8 sol', s['sol'], cone_, '168', 0)
says('step 8 sol', s['sol'], r'$2 \cdot \pi \cdot 4^2 = 32\pi$', r'$2\pi \cdot 4 = 8\pi$', r'$8\pi \cdot 10 = 80\pi$', r'$32\pi + 80\pi = 112\pi$ square centimeters', r'$\dfrac{1}{3} \cdot \pi \cdot 4^2 \cdot 10 = \dfrac{160\pi}{3}$ cubic centimeters', 'It unrolls into a rectangle')
ok('step 8 trap: one circle and the side make 96 pi', pis(s['trap']) == [disc(rv_) + wall_] and disc(rv_) + wall_ == 96 * PI, pis(s['trap'])); printed('step 8 trap', s['trap'], disc(rv_) + wall_)
says('step 8 trap', s['trap'], 'Counting only one circle', 'has a top and a bottom'); says('step 8', s['prob'], 'A closed cylindrical can', 'What is its surface area?', 'the same radius and the same height', 'What is the volume of the cone?')
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 8 quick check: a cube with sides of 5', n_ == [5], n_); typed('step 8 quick check', m_['accept'], box_surface(n_[0], n_[0], n_[0]), ['150', '150.0'], ['125', '25', '100', '30'])
printed('step 8 quick check', m_['exp'], shoelace(rect_pts(n_[0], n_[0])), box_surface(n_[0], n_[0], n_[0])); says('step 8 quick check', m_['exp'], r'$5^2 = 25$', r'$6 \cdot 25 = 150$')
ok('worked examples with a figure', [s.get('fig') for s in S] == ['s1', 's2', 's3', None, 's5', 's6', 's7', None])
# the line of advice in each worked example
for k_, phrases_ in enumerate([('Find the base and the height that goes with it', 'look for a right triangle that contains it'), ('Name the pieces before you compute', 'trace the outside edge and list each part once'),
                               ('Count the sides, find the angle sum, then subtract the angles you know',), ('Find the radius first',), ('Write the fraction of the circle first', 'take that fraction of the circumference or of the area'),
                               ('Find the area of the base, then multiply by the height', 'check that you have the radius'), ('At the center, the angle equals its arc. On the circle, it is half of its arc',),
                               ('list the faces and find each area', 'For a cone or a pyramid, keep the one third')], 1):
    says('step %d say' % k_, S[k_ - 1]['say'], *phrases_)
says('step 1 rule', S[0]['rule'], 'parallelogram: $A = bh$', 'trapezoid: $A = \\dfrac{1}{2}(b_1 + b_2)h$'); says('step 2 rule', S[1]['rule'], 'add the pieces, or subtract what was removed', 'a perimeter uses only the outside edges')
says('step 3 rule', S[2]['rule'], r'the angles of a polygon with $n$ sides add to $(n - 2) \cdot 180^\circ$'); ok('step 3 rule: the formula gives 540 for a pentagon', same(to_obj(formulas(S[2]['rule'])[1], {'n': 5}), turn_sum(5)))
says('step 5 rule', S[4]['rule'], r'a central angle of $x^\circ$ cuts off $\dfrac{x}{360}$ of the circle'); ok('step 5 rule: the fraction for 150 degrees', same(to_obj(formulas(S[4]['rule'])[1], {'x': 150}), part(150)))
says('step 7 rule', S[6]['rule'], 'an inscribed angle is half of the central angle on the same arc'); says('step 8 rule', S[7]['rule'], 'a surface area adds the area of each outside face', 'cone: $V = \\dfrac{1}{3}\\pi r^2 h$')
says('step 4 rule', S[3]['rule'], '$C = 2\\pi r$', '$A = \\pi r^2$'); says('step 6 rule', S[5]['rule'], '$V = Bh$', 'cylinder: $V = \\pi r^2 h$')

# ───────────────────────── 5. Skill Practice ─────────────────────────
def item(sec, k):
    return FL['ABCDE'.index(sec)]['items'][k - 1]


def decimal_choices(label, opts, correct, exact, places, value):
    """Each choice is a decimal: the exact value listed for it, rounded. The keyed one is the recomputed answer, rounded."""
    got = [F(o.strip('$').replace('{,}', '')) for o in opts]
    ok('%s: one exact value for each choice' % label, len(got) == len(exact) == 4, (got, exact))
    for k_, (g_, e_) in enumerate(zip(got, exact)):
        ok('%s: choice %s is %s rounded to %d places' % (label, 'ABCD'[k_], sp.N(e_, 8), places), float(g_) == round(float(e_), places), (g_, float(e_)))
    ok('%s: the keyed choice %s is the recomputed answer' % (label, 'ABCD'[correct]), same(exact[correct], value), (exact[correct], value))
    mc(label, opts, correct, None)
    for k_, e_ in enumerate(exact):
        ok('%s: choice %s is the answer only if it is keyed' % (label, 'ABCD'[k_]), same(e_, value) == (k_ == correct), e_)


def increasing(label, opts):
    """Choices that are numbers are listed from least to greatest."""
    try:
        v_ = [float(to_obj(formulas(o)[0])) for o in opts]
    except (Skip, IndexError, TypeError):
        ok('%s: every choice is a number' % label, False, opts)
        return
    ok('%s: the choices are listed from least to greatest' % label, v_ == sorted(v_) and len(set(v_)) == 4, v_)


ok('Skill Practice sections', [sec['sec'] for sec in FL] == ['A. Rectangles, parallelograms and trapezoids', 'B. Composite figures and polygon angles', 'C. Circles', 'D. Arcs, sectors and angles in circles', 'E. Solids'])
# A. rectangles, parallelograms and trapezoids
it = item('A', 1); n_ = nums(it['q']); rc_ = rect_pts(*n_)
ok('skill A1: a rectangle 15 by 8', n_ == [15, 8], n_); typed('skill A1', it['accept'], around(rc_), ['46', '46.0'], ['120', '23', '92', '30']); printed('skill A1', it['exp'], around(rc_)); says('skill A1', it['q'], 'Its perimeter is')
it = item('A', 2); n_ = nums(it['q']); pp_ = para_pts(n_[0], n_[2], n_[1])
ok('skill A2: base 13, height 6 and slanted sides of 8', n_ == [13, 6, 8] and n_[1] < n_[2], n_); typed('skill A2', it['accept'], shoelace(pp_), ['78', '78.0'], ['104', '48', '42', '39']); printed('skill A2', it['exp'], shoelace(pp_))
ok('skill A2: the slanted side would give 104', n_[0] * n_[2] == 104); says('skill A2', it['q'], 'a base of', 'a height of', 'slanted sides of', 'Its area is'); says('skill A2', it['exp'], 'The area uses the height, not the slanted side')
it = item('A', 3); n_ = nums(it['q']); tp_ = trap_pts(*n_)
ok('skill A3: parallel sides 9 and 17 and height 5', n_ == [9, 17, 5], n_); typed('skill A3', it['accept'], shoelace(tp_), ['65', '65.0'], ['130', '31', '765', '85']); printed('skill A3', it['exp'], shoelace(tp_))
says('skill A3', it['q'], 'parallel sides of', 'a height of', 'Its area is')
it = item('A', 4); n_ = nums(it['q']); sd_ = sp.sqrt(n_[0]); sq_ = rect_pts(sd_, sd_)
ok('skill A4: a square with an area of 144', n_ == [144] and sd_ == 12 and shoelace(sq_) == n_[0], n_); typed('skill A4', it['accept'], around(sq_), ['48', '48.0'], ['12', '36', '576', '144']); printed('skill A4', it['exp'], sd_, around(sq_))
says('skill A4', it['q'], 'has an area of', 'Its perimeter is')
# B. composite figures and polygon angles
it = item('B', 1); sl_ = side_labels('f_b1'); b1_ = B.B1
ok('skill B1: the figure is labeled 14, 9, 6 and 4, and the question gives no other number', sl_ == ['14', '9', '6', '4'] and nums(it['q']) == [] and it.get('fig') == 'f_b1' and [b1_[k_] for k_ in ('w', 'h', 'cw', 'ch')] == [14, 9, 6, 4], sl_)
lp_ = l_pts(*[F(v) for v in sl_]); typed('skill B1', it['accept'], shoelace(lp_), ['102', '102.0'], ['126', '24', '150', '46', '78']); printed('skill B1', it['exp'], shoelace(lp_))
says('skill B1', it['exp'], r'$14 \cdot 9 - 6 \cdot 4 = 126 - 24 = 102$', 'Subtract the missing corner from the full rectangle'); says('skill B1', it['q'], 'Each corner of the figure below is a right angle', 'The area of the figure is')
sc_ = read_figure('f_b1'); p_ = corners('f_b1', 6)
ok('figure f_b1: six sides, each corner a right angle, and the shaded region is the figure', len(FG['f_b1']['segs']) == 6 and all(abs(angle_at(p_[i], p_[i - 1], p_[(i + 1) % 6]) - 90) < ANGLE_TOL for i in range(6))
   and near(shaded('f_b1') * sc_ ** 2, shoelace(lp_)) and FG['f_b1']['polys'][0]['pts'] == p_, shaded('f_b1'))
ok('figure f_b1: each label is on its own side', [near(drawn(l_['a'], l_['b'], sc_), F(l_['t'])) for l_ in FG['f_b1']['sides']] == [True] * 4)
it = item('B', 2); n_ = nums(it['q']); out_ = [n_[0] + 2 * n_[2], n_[1] + 2 * n_[2]]; fr_area_ = out_[0] * out_[1] - n_[0] * n_[1]
ok('skill B2: a photo 11 by 14 with a frame 2 wide', n_ == [11, 14, 2] and out_ == [15, 18] and fr_area_ == 116, (n_, out_, fr_area_)); typed('skill B2', it['accept'], fr_area_, ['116', '116.0'], ['154', '270', '54', '104', '58'])
printed('skill B2', it['exp'], out_[0], out_[1], fr_area_); says('skill B2', it['exp'], r'$15 \cdot 18 - 11 \cdot 14 = 270 - 154 = 116$'); ok('skill B2: a frame on one side only would give 54', (n_[0] + n_[2]) * (n_[1] + n_[2]) - n_[0] * n_[1] == 54)
says('skill B2', it['q'], 'inches wide around it', 'The area of the frame, in square inches, is')
it = item('B', 3)
ok('skill B3: an octagon, named in words', nums(it['q']) == [] and degs(it['q']) == [] and 'octagon' in it['q'], it['q']); typed('skill B3', it['accept'], turn_sum(8), ['1080', '1,080', '1080.0'], ['1440', '135', '720', '1260', '1080°'])
printed('skill B3', it['exp'], turn_sum(8)); says('skill B3', it['exp'], r'$(8 - 2) \cdot 180^\circ = 1{,}080^\circ$'); says('skill B3', it['q'], 'The sum of the interior angles', 'in degrees')
it = item('B', 4); d_ = degs(it['q']); ns_ = 360 / d_[0]
ok('skill B4: exterior angles of 24 degrees', d_ == [24] and nums(it['q']) == [] and ns_ == 15 and 180 - F(turn_sum(15), 15) == d_[0], d_); typed('skill B4', it['accept'], ns_, ['15', '15.0'], ['156', '7.5', '24', '8640'])
printed('skill B4', it['exp'], ns_); says('skill B4', it['exp'], r'$\dfrac{360}{24} = 15$ sides', r'The exterior angles add to $360^\circ$'); says('skill B4', it['q'], 'Each exterior angle of a regular polygon', 'The number of sides')
# C. circles
it = item('C', 1); n_ = nums(it['q']); kv_ = disc(n_[0]) / PI
ok('skill C1: a radius of 11', n_ == [11] and pis(it['q']) == [], n_); typed('skill C1', it['accept'], kv_, ['121', '121.0'], ['22', '11', '380.13', '121π']); printed('skill C1', it['exp'], disc(n_[0])); found('skill C1', k=kv_)
says('skill C1', it['q'], 'has a radius of', r'Its area is $k\pi$'); says('skill C1', it['exp'], r'$\pi \cdot 11^2 = 121\pi$, so $k = 121$')
it = item('C', 2); p_ = pis(it['q']); rv_ = p_[0] / (2 * PI)
ok('skill C2: a circumference of 26 pi', p_ == [26 * PI] and nums(it['q']) == [] and rim(rv_) == p_[0], p_); typed('skill C2', it['accept'], rv_, ['13', '13.0'], ['26', '6.5', '169', '52']); printed('skill C2', it['exp'], rv_); found('skill C2', r=rv_)
says('skill C2', it['q'], 'has a circumference of', 'Its radius is'); says('skill C2', it['exp'], r'$2\pi r = 26\pi$, so $r = 13$')
it = item('C', 3); p_ = pis(it['q']); rv_ = sp.sqrt(p_[0] / PI); kv_ = rim(rv_) / PI
ok('skill C3: an area of 225 pi', p_ == [225 * PI] and nums(it['q']) == [] and rv_ == 15 and disc(rv_) == p_[0], p_); typed('skill C3', it['accept'], kv_, ['30', '30.0'], ['15', '450', '112.5', '225', '7.5'])
printed('skill C3', it['exp'], p_[0] / PI, rv_, rim(rv_), kv_); found('skill C3', r=rv_, k=kv_); says('skill C3', it['q'], 'has an area of', r'Its circumference is $k\pi$')
says('skill C3', it['exp'], r'$r^2 = 225$, so $r = 15$', r'$2\pi \cdot 15 = 30\pi$, so $k = 30$')
it = item('C', 4); n_ = nums(it['q']); rv_ = n_[0] / 2
ok('skill C4: a diameter of 40 inches', n_ == [40] and it.get('mc') is True, n_)
decimal_choices('skill C4', it['opts'], it['correct'], [rim(rv_), rim(n_[0]), disc(rv_), disc(n_[0])], 1, disc(rv_)); increasing('skill C4', it['opts'])
printed('skill C4', it['exp'], rv_, disc(rv_), rim(rv_)); about('skill C4', it['exp'], disc(rv_), '1256.6', 1); about('skill C4', it['exp'], rim(rv_), '125.7', 1); about('skill C4', it['exp'], disc(n_[0]), '5026.5', 1)
ok('skill C4: the explanation names the radius and the diameter', nums(it['exp']) == [rv_, F('1256.6'), F('125.7'), F('5026.5'), n_[0]] and pis(it['exp']) == [rim(rv_)], (nums(it['exp']), pis(it['exp'])))
says('skill C4', it['exp'], r'is the circumference, $40\pi$', r'uses $40$ as the radius'); says('skill C4', it['q'], 'has a diameter of', 'Which value is closest to the area of the tabletop, in square inches?')
# D. arcs, sectors and angles in circles
it = item('D', 1); n_ = nums(it['q']); d_ = degs(it['q']); kv_ = part(d_[0]) * rim(n_[0]) / PI
ok('skill D1: a radius of 15 and a central angle of 48 degrees', n_ == [15] and d_ == [48] and part(d_[0]) == R(2, 15), (n_, d_)); typed('skill D1', it['accept'], kv_, ['4', '4.0'], ['8', '30', '2', '60', '4π'])
printed('skill D1', it['exp'], part(d_[0]), rim(n_[0]), kv_ * PI, kv_); found('skill D1', k=kv_); says('skill D1', it['q'], r'has a length of $k\pi$', 'An arc with a central angle of')
says('skill D1', it['exp'], r'$\dfrac{48}{360} = \dfrac{2}{15}$', r'$\dfrac{2}{15} \cdot 30\pi = 4\pi$, so $k = 4$', r'the circumference is $30\pi$')
it = item('D', 2); n_ = nums(it['q']); d_ = degs(it['q']); kv_ = part(d_[0]) * disc(n_[0]) / PI
ok('skill D2: a radius of 9 and a central angle of 80 degrees', n_ == [9] and d_ == [80] and part(d_[0]) == R(2, 9), (n_, d_)); typed('skill D2', it['accept'], kv_, ['18', '18.0'], ['4', '36', '81', '9', '18π'])
printed('skill D2', it['exp'], part(d_[0]), disc(n_[0]), kv_ * PI, kv_); found('skill D2', k=kv_); says('skill D2', it['q'], r'has an area of $k\pi$', 'A sector with a central angle of')
says('skill D2', it['exp'], r'$\dfrac{80}{360} = \dfrac{2}{9}$', r'$\dfrac{2}{9} \cdot 81\pi = 18\pi$, so $k = 18$', r'the area of the circle is $81\pi$'); ok('skill D2: the arc of the same sector would give 4', part(d_[0]) * rim(n_[0]) == 4 * PI)
it = item('D', 3); d_ = degs(it['q'])
ok('skill D3: an arc of 130 degrees', d_ == [130] and nums(it['q']) == [], d_); typed('skill D3', it['accept'], d_[0] / 2, ['65', '65.0'], ['260', '130', '115', '65°']); printed('skill D3', it['exp'], d_[0] / 2)
ok('skill D3: measured on a circle, the inscribed angle on an arc of 130 degrees is 65 degrees', abs(inscribed(float(d_[0])) - float(d_[0] / 2)) < 1e-9); says('skill D3', it['q'], 'An inscribed angle cuts off an arc', 'The measure, in degrees, of the inscribed angle')
it = item('D', 4); n_ = nums(it['q']); p_ = pis(it['q']); fr2_ = p_[0] / rim(n_[0])
ok('skill D4: an arc of 4 pi on a circle with a radius of 18', n_ == [18] and p_ == [4 * PI] and fr2_ == R(1, 9), (n_, p_)); typed('skill D4', it['accept'], fr2_ * 360, ['40', '40.0'], ['20', '80', '9', '4', '40°'])
printed('skill D4', it['exp'], rim(n_[0]), fr2_, fr2_ * 360); says('skill D4', it['exp'], r'$\dfrac{4\pi}{36\pi} = \dfrac{1}{9}$', r'$\dfrac{1}{9} \cdot 360^\circ = 40^\circ$', r'The circumference is $36\pi$')
says('skill D4', it['q'], 'An arc of length', 'The measure, in degrees, of its central angle')
# E. solids
it = item('E', 1); n_ = nums(it['q'])
ok('skill E1: a box 8 by 7 by 3', n_ == [8, 7, 3], n_); typed('skill E1', it['accept'], box_vol(*n_), ['168', '168.0'], ['18', '202', '101', '56']); printed('skill E1', it['exp'], box_vol(*n_)); says('skill E1', it['q'], 'Its volume is')
it = item('E', 2); n_ = nums(it['q']); kv_ = cyl_vol(*n_) / PI
ok('skill E2: a cylinder with a radius of 6 and a height of 5', n_ == [6, 5], n_); typed('skill E2', it['accept'], kv_, ['180', '180.0'], ['60', '150', '30', '900', '180π']); printed('skill E2', it['exp'], cyl_vol(*n_)); found('skill E2', k=kv_)
says('skill E2', it['q'], 'has a radius of', 'a height of', r'Its volume is $k\pi$'); says('skill E2', it['exp'], r'$\pi \cdot 6^2 \cdot 5 = 180\pi$, so $k = 180$')
it = item('E', 3); n_ = nums(it['q']); face_ = n_[0] / 6; sd_ = sp.sqrt(face_)
ok('skill E3: a cube with a surface area of 294', n_ == [294] and (face_, sd_) == (49, 7) and box_surface(sd_, sd_, sd_) == n_[0], (n_, face_, sd_)); typed('skill E3', it['accept'], box_vol(sd_, sd_, sd_), ['343', '343.0'], ['49', '7', '2058', '117649'])
printed('skill E3', it['exp'], face_, sd_, box_vol(sd_, sd_, sd_)); says('skill E3', it['exp'], r'$\dfrac{294}{6} = 49$', r'$7^3 = 343$'); says('skill E3', it['q'], 'has a surface area of', 'Its volume is')
it = item('E', 4); n_ = nums(it['q']); fc_ = box_faces(*n_)
ok('skill E4: a closed box 6 by 5 by 2, with faces of 30, 12 and 10', n_ == [6, 5, 2] and fc_ == [30, 12, 10] and nums(it['exp']) == fc_, (n_, fc_, nums(it['exp']))); typed('skill E4', it['accept'], box_surface(*n_), ['104', '104.0'], ['52', '60', '13', '208'])
printed('skill E4', it['exp'], box_surface(*n_), *fc_); says('skill E4', it['exp'], r'$2 \cdot 30 + 2 \cdot 12 + 2 \cdot 10 = 104$', 'with two of each'); says('skill E4', it['q'], 'A closed box', 'Its surface area is')

# ───────────────────────── 6. ACT-Style Practice ─────────────────────────
q = G[0]; n_ = nums(q['stem']); rc_ = rect_pts(n_[0], n_[1])
ok('practice 1: a garden 24 feet by 15 feet, and fencing at 6 dollars per foot', n_ == [24, 15, 6] and nums(given(q)) == n_ and r'$\$6$ per foot' in q['stem'], n_)
mc('practice 1', q['options'], q['correct'], around(rc_) * n_[2], others={'A': around(rc_), 'B': (n_[0] + n_[1]) * n_[2], 'C': shoelace(rc_)}); increasing('practice 1', q['options']); printed('practice 1', q['sol'], around(rc_), around(rc_) * n_[2])
ok('practice 1: every choice is written in dollars', all(o.startswith(r'$\$') for o in q['options'])); says('practice 1', q['sol'], r'$2 \cdot 24 + 2 \cdot 15 = 78$ feet', r'$78 \cdot 6 = 468$ dollars')
printed('practice 1 trap', q['trap'], n_[0] + n_[1]); ok('practice 1 trap: 39 feet is half of the perimeter', n_[0] + n_[1] == around(rc_) / 2 == 39); says('practice 1 trap', q['trap'], r'Choice B uses $24 + 15 = 39$ feet, half of the perimeter', 'Choice C is the area of the garden', 'Choice A is the perimeter in feet')
says('practice 1', q['stem'], 'a fence that goes around the garden', 'What is the cost')
q = G[1]; p_ = pis(q['stem']); rv_ = p_[0] / (2 * PI)
ok('practice 2: a circumference of 16 pi', p_ == [16 * PI] and nums(q['stem']) == [] and pis(given(q)) == p_ and rv_ == 8, p_); found('practice 2', r=rv_)
mc('practice 2', q['options'], q['correct'], disc(rv_), others={'D': disc(2 * rv_), 'C': p_[0] * rv_, 'A': p_[0]}); increasing('practice 2', q['options']); printed('practice 2', q['sol'], rv_, disc(rv_))
says('practice 2', q['sol'], r'$2\pi r = 16\pi$, so $r = 8$', r'$\pi \cdot 8^2 = 64\pi$'); ok('practice 2 trap: 16 as the radius, and twice the area', nums(q['trap']) == [2 * rv_] and p_[0] * rv_ == 2 * disc(rv_), nums(q['trap']))
says('practice 2 trap', q['trap'], 'Choice C multiplies the circumference by the radius, which is twice the area', 'Choice A repeats the circumference'); says('practice 2', q['stem'], 'What is the area of the circle, in square centimeters?')
q = G[2]; d_ = degs(q['stem']); ext_ = 180 - d_[0]; ns_ = 360 / ext_; td_ = degs(q['trap'])
ok('practice 3: interior angles of 144 degrees give 10 sides', d_ == [144] and degs(given(q)) == d_ and (ext_, ns_) == (36, 10) and F(turn_sum(10), 10) == d_[0], (d_, ext_, ns_))
ok('practice 3 trap: the angles named for the other choices are 120, 135 and 140 degrees', td_ == [360, 120, 135, 140], td_)
mc('practice 3', q['options'], q['correct'], ns_, others={'A': 360 / (180 - td_[1]), 'B': 360 / (180 - td_[2]), 'C': 360 / (180 - td_[3])}); increasing('practice 3', q['options']); printed('practice 3', q['sol'], ext_, ns_)
ok('practice 3 trap: a hexagon has angles of 120 degrees, an octagon 135, and nine sides give 140', [F(turn_sum(v), v) for v in (6, 8, 9)] == td_[1:]); says('practice 3 trap', q['trap'], 'Choice A is a regular hexagon', 'Choice B is a regular octagon', 'choice C has angles of')
says('practice 3', q['sol'], r'$180^\circ - 144^\circ = 36^\circ$', r'$\dfrac{360}{36} = 10$ sides'); says('practice 3', q['stem'], 'Each interior angle of a regular polygon', 'How many sides')
q = G[3]; n_ = nums(q['stem']); sl_ = side_labels('p4')
ok('practice 4: sides of 15 and 13, and a foot 5 from a corner, in the question, on the figure and in the givens', n_ == [15, 13, 5] and sl_ == ['15', '13', '5'] and nums(given(q)) == n_ and (B.P4['base'], B.P4['side'], B.P4['foot']) == (15, 13, 5), (n_, sl_))
hv_ = sp.sqrt(n_[1] ** 2 - n_[2] ** 2); pp_ = para_pts(n_[0], n_[1], hv_)
ok('practice 4: height 12 and area 180', (hv_, shoelace(pp_)) == (12, 180), (hv_, shoelace(pp_)))
mc('practice 4', q['options'], q['correct'], shoelace(pp_), others={'D': n_[0] * n_[1], 'B': n_[0] * n_[1] / 2, 'A': around(pp_)}); increasing('practice 4', q['options']); printed('practice 4', q['sol'], hv_, shoelace(pp_))
says('practice 4', q['sol'], r'$\sqrt{13^2 - 5^2} = \sqrt{144} = 12$', r'$15 \cdot 12 = 180$'); says('practice 4 trap', q['trap'], 'Choice D multiplies the base by the slanted side', 'Choice B takes half of that product', 'Choice A is the perimeter')
sc_ = read_figure('p4'); f_ = FG['p4']; a_, b_, c_, d_ = corners('p4', 4); dash_ = f_['segs'][4]
ok('figure p4: a parallelogram, with a dashed height from the upper left corner to the bottom side', parallel(a_, b_, d_, c_) and parallel(a_, d_, b_, c_) and dash_.get('cls') == 'dash' and dash_['a'] == d_ and f_['rights'][0]['at'] == dash_['b']
   and near(drawn(dash_['a'], dash_['b'], sc_), hv_) and near(drawn(a_, b_, sc_), n_[0]) and near(drawn(b_, c_, sc_), n_[1]), drawn(dash_['a'], dash_['b'], sc_))
ok('figure p4: the labels are on the top side, a slanted side, and the piece of the bottom side from the corner to the height', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(d_, c_), (a_, d_), (a_, dash_['b'])])
says('practice 4', q['stem'], 'In the parallelogram shown', 'The dashed height meets the bottom side', 'What is the area of the parallelogram?')
q = G[4]; n_ = nums(q['stem']); sl_ = side_labels('p5'); rv_ = n_[1] / 2; shade_ = shoelace(rect_pts(*n_)) - 2 * disc(rv_)
ok('practice 5: a rectangle 12 by 6, in the question, on the figure and in the givens', n_ == [12, 6] and sl_ == ['12', '6'] and nums(given(q)) == n_ and (B.P5['w'], B.P5['h']) == (12, 6), (n_, sl_))
ok('practice 5: two circles with a radius of 3 fill the length of the rectangle, and the shaded area is 72 - 18 pi', rv_ == 3 and 2 * (2 * rv_) == n_[0] and same(shade_, 72 - 18 * PI), (rv_, shade_))
mc('practice 5', q['options'], q['correct'], shade_, others={'D': shoelace(rect_pts(*n_)) - disc(rv_), 'C': shoelace(rect_pts(*n_)) - 2 * rim(rv_), 'A': shade_ / 2}); increasing('practice 5', q['options'])
printed('practice 5', q['sol'], rv_, shoelace(rect_pts(*n_)), 2 * disc(rv_), shade_); about('practice 5', q['sol'], shade_, '15.5', 1)
says('practice 5', q['sol'], r'$12 \cdot 6 = 72$', r'$2 \cdot \pi \cdot 3^2 = 18\pi$', r'its diameter is $6$ and its radius is $3$'); printed('practice 5 trap', q['trap'], 2 * rim(rv_))
says('practice 5 trap', q['trap'], 'Choice D subtracts only one circle', r'Choice C subtracts the two circumferences, $2 \cdot 6\pi$', 'Choice A is half of the shaded region')
sc_ = read_figure('p5'); f_ = FG['p5']; a_, b_, c_, d_ = corners('p5', 4); c1_, c2_ = f_['circles']
ok('figure p5: two circles of radius 3, each touching three sides of the rectangle and the other circle', near(c1_['r'] * sc_, rv_) and near(c2_['r'] * sc_, rv_) and near(dist(c1_['c'], c2_['c']), c1_['r'] + c2_['r'])
   and near(c1_['c'][0] - a_[0], c1_['r']) and near(b_[0] - c2_['c'][0], c2_['r']) and all(near(k_['c'][1] - a_[1], k_['r']) and near(d_[1] - k_['c'][1], k_['r']) for k_ in (c1_, c2_)), (c1_, c2_))
ok('figure p5: the shaded region is the rectangle outside the two circles', close(shaded('p5') * sc_ ** 2, shade_), (shaded('p5'), float(shade_)))
says('practice 5', q['stem'], 'In the figure shown', 'two circles of the same size', 'Each circle touches three sides of the rectangle and the other circle', 'the area of the shaded region')
q = G[5]; n_ = nums(q['stem']); d_ = degs(q['stem']); arc_ = part(d_[0]) * rim(n_[0])
ok('practice 6: a radius of 6 inches and a central angle of 30 degrees', n_ == [6] and d_ == [30] and nums(given(q)) == n_ and degs(given(q)) == d_ and arc_ == PI, (n_, d_, arc_))
mc('practice 6', q['options'], q['correct'], arc_, others={'D': rim(n_[0]), 'C': part(d_[0]) * disc(n_[0]), 'B': sp.Rational(d_[0], 180) * rim(n_[0])}); increasing('practice 6', q['options']); printed('practice 6', q['sol'], part(d_[0]), rim(n_[0]), arc_)
says('practice 6', q['sol'], r'$\dfrac{30}{360} = \dfrac{1}{12}$', r'$2\pi \cdot 6 = 12\pi$', r'$\dfrac{1}{12} \cdot 12\pi = \pi$'); printed('practice 6 trap', q['trap'], part(d_[0]) * disc(n_[0]))
ok('practice 6 trap: the area of the sector is written as 1/12 of 36 pi', degs(q['trap']) == [180] and disc(n_[0]) == 36 * PI, degs(q['trap'])); says('practice 6 trap', q['trap'], r'Choice C is the area of the sector, $\dfrac{1}{12} \cdot 36\pi$', 'Choice D is the whole circumference', r'Choice B divides the angle by $180^\circ$')
says('practice 6', q['stem'], 'What is the length, in inches, of an arc of the circle')
q = G[6]; n_ = nums(q['stem']); rv_ = n_[0] / 2; vol_ = cyl_vol(rv_, n_[1])
ok('practice 7: an inside diameter of 6 centimeters and an inside height of 10 centimeters', n_ == [6, 10] and nums(given(q)) == n_ and (rv_, vol_) == (3, 90 * PI), (n_, vol_))
decimal_choices('practice 7', q['options'], q['correct'], [vol_, 2 * vol_, PI * rv_ * n_[1] ** 2, cyl_vol(n_[0], n_[1])], 0, vol_); increasing('practice 7', q['options'])
printed('practice 7', q['sol'], rv_, vol_); about('practice 7', q['sol'], vol_, '283', 0); says('practice 7', q['sol'], r'$\dfrac{6}{2} = 3$', r'$\pi \cdot 3^2 \cdot 10 = 90\pi$')
printed('practice 7 trap', q['trap'], cyl_vol(n_[0], n_[1]), PI * rv_ * n_[1] ** 2); ok('practice 7 trap: the 2 of the circumference formula', nums(q['trap']) == [2], nums(q['trap']))
says('practice 7 trap', q['trap'], r'Choice D uses the diameter as the radius: $\pi \cdot 6^2 \cdot 10 = 360\pi$', r'Choice C squares the height in place of the radius: $\pi \cdot 3 \cdot 10^2 = 300\pi$', 'Choice B doubles the volume')
says('practice 7', q['stem'], 'Which value is closest to the volume of the glass, in cubic centimeters?', 'has an inside diameter of $6$ centimeters')
q = G[7]; d_ = degs(q['stem']); p_ = pis(q['stem']); whole_ = p_[0] / part(d_[0]); rv_ = sp.sqrt(whole_ / PI)
ok('practice 8: a sector with a central angle of 90 degrees and an area of 49 pi', d_ == [90] and p_ == [49 * PI] and nums(q['stem']) == [] and degs(given(q)) == d_ and pis(given(q)) == p_, (d_, p_))
ok('practice 8: the circle has an area of 196 pi and a radius of 14', (part(d_[0]), whole_, rv_) == (R(1, 4), 196 * PI, 14) and part(d_[0]) * disc(rv_) == p_[0], (whole_, rv_)); found('practice 8', r=rv_)
half_ = p_[0] / sp.Rational(d_[0], 180)
mc('practice 8', q['options'], q['correct'], rv_, others={'D': whole_ / PI, 'A': sp.sqrt(p_[0] / PI), 'B': sp.sqrt(half_ / PI)}); increasing('practice 8', q['options']); printed('practice 8', q['sol'], part(d_[0]), whole_, whole_ / PI, rv_)
says('practice 8', q['sol'], r'$\dfrac{90}{360} = \dfrac{1}{4}$', r'$4 \cdot 49\pi = 196\pi$', r'$r^2 = 196$, so $r = 14$')
ok('practice 8 trap: dividing by 180 gives a circle of 98 pi', pis(q['trap']) == [whole_, half_] and half_ == 98 * PI and degs(q['trap']) == [180], (pis(q['trap']), half_))
says('practice 8 trap', q['trap'], r'Choice D is $r^2$, before the square root', 'Choice A treats the sector as the whole circle'); says('practice 8', q['stem'], 'What is the radius of the circle?')
q = G[8]; n_ = nums(q['stem']); rv_ = n_[0] / 2; hv_ = sp.sqrt(n_[1] ** 2 - rv_ ** 2); cone_ = cyl_vol(rv_, hv_) / 3; f_ = formulas(q['stem'])
ok('practice 9: a diameter of 12 inches and a slant height of 10 inches', n_ == [12, 10] and nums(given(q)) == n_ and (rv_, hv_, cone_) == (6, 8, 96 * PI), (n_, rv_, hv_, cone_))
ok('practice 9: the formula printed in the question gives the volume', f_[:3] == ['r', 'h', r'\dfrac{1}{3}\pi r^2 h'] and same(to_obj(f_[2], {'r': rv_, 'h': hv_}), cone_) and same(to_obj(f_[2]), cyl_vol(LETTERS['r'], LETTERS['h']) / 3), f_[:3])
mc('practice 9', q['options'], q['correct'], cone_, others={'B': cyl_vol(rv_, n_[1]) / 3, 'C': cyl_vol(rv_, hv_), 'D': cyl_vol(rv_, n_[1])}); increasing('practice 9', q['options']); printed('practice 9', q['sol'], rv_, hv_, cone_)
says('practice 9', q['sol'], r'$\dfrac{12}{2} = 6$', r'$\sqrt{10^2 - 6^2} = \sqrt{64} = 8$', r'$\dfrac{1}{3} \cdot \pi \cdot 6^2 \cdot 8 = 96\pi$', 'make a right triangle')
ok('practice 9 trap: the slant height is 10', nums(q['trap']) == [n_[1]], nums(q['trap'])); says('practice 9 trap', q['trap'], 'Choice B uses the slant height', 'Choice C leaves out the one third, and choice D does both')
says('practice 9', q['stem'], r'The volume of a cone with radius $r$ and height $h$ is $\dfrac{1}{3}\pi r^2 h$', 'Its slant height, the distance from its tip to the edge of its base', 'What is the volume of the cone, in cubic inches?')
q = G[9]; n_ = nums(q['stem']); sl_ = side_labels('p8'); dm_ = sp.sqrt(n_[0] ** 2 + n_[1] ** 2); rv_ = dm_ / 2
ok('practice 10: AC = 30 and BC = 40, in the question, on the figure and in the givens', n_ == [30, 40] and sl_ == ['30', '40'] and nums(given(q)) == n_ and (B.P8['ac'], B.P8['bc']) == (30, 40), (n_, sl_))
ok('practice 10: the diameter is 50, the radius is 25 and the area is 625 pi', (dm_, rv_, disc(rv_)) == (50, 25, 625 * PI), (dm_, rv_))
mc('practice 10', q['options'], q['correct'], disc(rv_), others={'D': disc(dm_), 'A': rim(rv_), 'B': n_[0] * n_[1] / 2 * PI}); increasing('practice 10', q['options']); printed('practice 10', q['sol'], dm_, rv_, disc(rv_))
says('practice 10', q['sol'], r'$\sqrt{30^2 + 40^2} = \sqrt{2{,}500} = 50$', r'$\pi \cdot 25^2 = 625\pi$', r'$\angle ACB$ is inscribed in a semicircle, so it is a right angle')
ok('practice 10 trap: the diameter 50 and the triangle of area 600', nums(q['trap']) == [dm_, n_[0] * n_[1] / 2], nums(q['trap'])); says('practice 10 trap', q['trap'], 'Choice A is the circumference', r'Choice B is the area of the triangle, $600$, times $\pi$')
sc_ = read_figure('p8'); L_ = letters_of('p8'); f_ = FG['p8']; o_ = f_['circles'][0]['c']
ok('figure p8: A, B and C are on the circle, and AB passes through the center', all(on_circle('p8', L_[k_]) for k_ in 'ABC') and near(dist(L_['A'], L_['B']), 2 * f_['circles'][0]['r'])
   and near((L_['A'][0] + L_['B'][0]) / 2, o_[0], 1e-3) and near((L_['A'][1] + L_['B'][1]) / 2, o_[1], 1e-3))
ok('figure p8: the drawn angle at C is a right angle, and AB is drawn 50 long', abs(angle_at(L_['C'], L_['A'], L_['B']) - 90) < ANGLE_TOL and near(drawn(L_['A'], L_['B'], sc_), dm_), (angle_at(L_['C'], L_['A'], L_['B']), drawn(L_['A'], L_['B'], sc_)))
ok('figure p8: the three sides of the triangle are drawn, and each label is on its own side', all(has_seg('p8', L_[p_], L_[q_]) for p_, q_ in ('AB', 'AC', 'CB')) and [(l_['a'], l_['b']) for l_ in f_['sides']] == [(L_['A'], L_['C']), (L_['C'], L_['B'])])
says('practice 10', q['stem'], 'In the figure shown', r'$\overline{AB}$ is a diameter of the circle', r'$C$ is a point on the circle', 'What is the area of the circle?')

# ───────────────────────── 7. Challenge ─────────────────────────
SQ2, SQ3 = sp.sqrt(2), sp.sqrt(3)
q = C[0]; n_ = nums(q['stem']); sl_ = side_labels('c1'); dg_ = sp.sqrt(2 * n_[0] ** 2); rv_ = dg_ / 2; shade_ = disc(rv_) - shoelace(rect_pts(n_[0], n_[0]))
ok('challenge 1: a square with sides of 8, in the question, on the figure and in the givens', n_ == [8] and sl_ == ['8'] and nums(given(q)) == n_ and B.C1['s'] == 8, (n_, sl_))
ok('challenge 1: diagonal 8 root 2, radius 4 root 2, circle 32 pi, shaded 32 pi - 64', same(dg_, 8 * SQ2) and same(rv_, 4 * SQ2) and disc(rv_) == 32 * PI and same(shade_, 32 * PI - 64), (dg_, rv_, shade_))
mc('challenge 1', q['options'], q['correct'], shade_, others={'C': disc(n_[0]) - n_[0] ** 2, 'D': disc(dg_) - n_[0] ** 2, 'A': n_[0] ** 2 - disc(n_[0] / 2)}); increasing('challenge 1', q['options'])
printed('challenge 1', q['sol'], dg_, rv_, disc(rv_), shade_); about('challenge 1', q['sol'], shade_, '36.5', 1)
says('challenge 1', q['sol'], r'$\sqrt{8^2 + 8^2} = \sqrt{128} = 8\sqrt{2}$', r'$\pi \cdot (4\sqrt{2})^2 = 32\pi$', r'$32\pi - 8^2 = 32\pi - 64$', 'passes through the center, so it is a diameter')
ok('challenge 1 trap: the side 8 and a radius of 4', nums(q['trap']) == [n_[0], n_[0] / 2], nums(q['trap'])); says('challenge 1 trap', q['trap'], 'Choice C uses the side', 'choice D uses the diagonal as the radius', 'Choice A fits a circle drawn inside the square')
sc_ = read_figure('c1'); f_ = FG['c1']; p_ = corners('c1', 4)
ok('figure c1: a square with its four corners on the circle', all(on_circle('c1', v) for v in p_) and all(near(drawn(p_[i], p_[(i + 1) % 4], sc_), n_[0]) and abs(angle_at(p_[i], p_[i - 1], p_[(i + 1) % 4]) - 90) < ANGLE_TOL for i in range(4)))
ok('figure c1: the circle is drawn with a radius of 4 root 2, and the shaded region is inside the circle and outside the square', near(f_['circles'][0]['r'] * sc_, rv_) and close(shaded('c1') * sc_ ** 2, shade_), (f_['circles'][0]['r'], shaded('c1'), float(shade_)))
says('challenge 1', q['stem'], 'In the figure shown', 'each corner of the square is on the circle', 'inside the circle and outside the square')
q = C[1]; n_ = nums(q['stem']); sl_ = side_labels('c2'); sd_ = sp.Integer(n_[0])
hx_ = [(sd_ * sp.cos(sp.pi * k_ / 3), sd_ * sp.sin(sp.pi * k_ / 3)) for k_ in range(6)]; hex_area_ = sp.simplify(shoelace(hx_)); tri_h_ = sd_ * SQ3 / 2; one_ = HALF * sd_ * tri_h_
ok('challenge 2: a regular hexagon with sides of 6, in the question, on the figure and in the givens', n_ == [6] and sl_ == ['6'] and nums(given(q)) == n_ and B.C2['s'] == 6, (n_, sl_))
ok('challenge 2: from its corner points, the hexagon has sides of 6 and an area of 54 root 3', all(sp.simplify(e_ - sd_) == 0 for e_ in edges(hx_)) and same(hex_area_, 54 * SQ3) and same(6 * one_, hex_area_) and same(tri_h_, 3 * SQ3) and same(one_, 9 * SQ3), (hex_area_, tri_h_, one_))
mc('challenge 2', q['options'], q['correct'], hex_area_, others={'C': 6 * (HALF * sd_ * (sd_ / 2)), 'B': 3 * one_, 'A': 6 * sd_}); increasing('challenge 2', q['options'])
printed('challenge 2', q['sol'], tri_h_, one_, hex_area_); about('challenge 2', q['sol'], hex_area_, '93.5', 1)
says('challenge 2', q['sol'], r'$\dfrac{360^\circ}{6} = 60^\circ$', r'$\dfrac{1}{2} \cdot 6 \cdot 3\sqrt{3} = 9\sqrt{3}$', r'$6 \cdot 9\sqrt{3} = 54\sqrt{3}$', r'so the height is $3\sqrt{3}$', 'so each triangle is equilateral', r'$30^\circ\text{-}60^\circ\text{-}90^\circ$')
ok('challenge 2: the numbers named in the solution: 6 triangles, sides of 6, a short leg of 3', nums(q['sol']) == [sd_, 6, sd_, sd_ / 2, F('93.5')], nums(q['sol']))
ok('challenge 2 trap: 3 as the height', nums(q['trap']) == [sd_ / 2], nums(q['trap'])); says('challenge 2 trap', q['trap'], 'Choice B counts only three of the six triangles', 'Choice A is the perimeter', r'which drops the $\sqrt{3}$')
sc_ = read_figure('c2'); f_ = FG['c2']; p_ = corners('c2', 6); dash_ = [g_ for g_ in f_['segs'] if g_.get('cls') == 'dash']
ok('figure c2: six equal sides of 6 and six equal angles of 120 degrees', len(p_) == 6 and all(near(drawn(p_[i], p_[(i + 1) % 6], sc_), sd_) and abs(angle_at(p_[i], p_[i - 1], p_[(i + 1) % 6]) - 120) < ANGLE_TOL for i in range(6)))
ok('figure c2: three dashed diagonals join opposite corners and meet at the center', len(dash_) == 3 and len(f_['segs']) == 9 and all(near(drawn(g_['a'], g_['b'], sc_), 2 * sd_) and near((g_['a'][0] + g_['b'][0]) / 2, 0, 2e-3) and near((g_['a'][1] + g_['b'][1]) / 2, 0, 2e-3)
   and g_['a'] in p_ and g_['b'] in p_ for g_ in dash_))
says('challenge 2', q['stem'], 'The regular hexagon shown', 'What is the area of the hexagon?')
q = C[2]; n_ = nums(q['stem']); sl_ = side_labels('c3'); rv_ = n_[0]; sec_ = part(90) * disc(rv_); tri_ = shoelace([(0, 0), (rv_, 0), (0, rv_)]); shade_ = sec_ - tri_
ok('challenge 3: a radius of 6 and a right angle at the center, in the question, on the figure and in the givens', n_ == [6] and sl_ == ['6'] and nums(given(q)) == n_ and degs(given(q)) == [90] and B.C3['r'] == 6 and len(FG['c3']['rights']) == 1, (n_, sl_))
ok('challenge 3: sector 9 pi, triangle 18, shaded 9 pi - 18', (sec_, tri_) == (9 * PI, 18) and same(shade_, 9 * PI - 18), (sec_, tri_))
mc('challenge 3', q['options'], q['correct'], shade_, others={'C': sec_, 'B': tri_, 'D': disc(rv_) - tri_}); increasing('challenge 3', q['options']); printed('challenge 3', q['sol'], part(90), sec_, tri_, shade_); about('challenge 3', q['sol'], shade_, '10.3', 1)
says('challenge 3', q['sol'], r'$\dfrac{90}{360} = \dfrac{1}{4}$', r'$\dfrac{1}{4} \cdot \pi \cdot 6^2 = 9\pi$', r'$\dfrac{1}{2} \cdot 6 \cdot 6 = 18$', r'$\triangle AOB$ is a right triangle with two legs of $6$')
says('challenge 3 trap', q['trap'], 'Choice C is the whole sector', 'choice B is the triangle alone', 'Choice D subtracts the triangle from the whole circle'); ok('challenge 3 trap: no number in the note', values_in(q['trap']) == [])
sc_ = read_figure('c3'); L_ = letters_of('c3'); f_ = FG['c3']
ok('figure c3: O is the center, A and B are on the circle, and the angle AOB is a right angle', L_['O'] == f_['circles'][0]['c'] == f_['dots'][0] == f_['rights'][0]['at'] and on_circle('c3', L_['A']) and on_circle('c3', L_['B'])
   and abs(angle_at(L_['O'], L_['A'], L_['B']) - 90) < ANGLE_TOL and near(drawn(L_['O'], L_['A'], sc_), rv_))
ok('figure c3: the radii and the chord are drawn, and the shaded region lies between the chord and the arc', all(has_seg('c3', L_[p_], L_[q_]) for p_, q_ in ('OA', 'OB', 'AB')) and close(shaded('c3') * sc_ ** 2, shade_), (shaded('c3'), float(shade_)))
says('challenge 3', q['stem'], 'In the circle shown', r'$\angle AOB$ is a right angle', r'between chord $\overline{AB}$ and arc $AB$')
q = C[3]; n_ = nums(q['stem']); rr_, hh_ = LETTERS['r'], LETTERS['h']; ratio_ = sp.simplify(cyl_vol(n_[0] * rr_, hh_ / 2) / cyl_vol(rr_, hh_)); f_ = formulas(q['sol'])
ok('challenge 4: the radius is multiplied by 3 and the height is cut in half', n_ == [3] and 'its height is cut in half' in q['stem'] and ratio_ == R(9, 2) and q.get('fig') is None, (n_, ratio_))
mc('challenge 4', q['options'], q['correct'], ratio_, others={'A': n_[0] * HALF, 'D': n_[0] ** 2, 'B': n_[0]}); increasing('challenge 4', q['options']); printed('challenge 4', q['sol'], ratio_, HALF)
ok('challenge 4: the new volume and the original volume, as the solution writes them', r'\pi (3r)^2 \cdot \dfrac{h}{2}' in f_ and same(to_obj(r'\pi (3r)^2 \cdot \dfrac{h}{2}'), cyl_vol(3 * rr_, hh_ / 2))
   and r'\dfrac{9}{2} \pi r^2 h' in f_ and same(to_obj(r'\dfrac{9}{2} \pi r^2 h'), ratio_ * cyl_vol(rr_, hh_)) and r'\pi r^2 h' in f_ and same(to_obj(r'\pi r^2 h'), cyl_vol(rr_, hh_)), f_)
says('challenge 4', q['sol'], r'$(3r)^2 = 9r^2$', r'$\dfrac{9}{2} = 4.5$ times as large'); ok('challenge 4 trap: the 3 and the one half', nums(q['trap']) == [n_[0], n_[0], n_[0]] and values_in(q['trap']) == [n_[0], HALF, n_[0], n_[0]], values_in(q['trap']))
says('challenge 4 trap', q['trap'], r'Choice A multiplies by $3$ and by $\dfrac{1}{2}$ without squaring the $3$', r'Choice D squares the $3$ and leaves out the change in height', 'Choice B uses only the change in the radius')
says('challenge 4', q['stem'], 'how many times the volume of the original cylinder')
q = C[4]; in_ = F(turn_sum(5), 5); base_ = (180 - in_) / 2
ok('challenge 5: a regular pentagon, with no number in the question', nums(q['stem']) == [] and degs(q['stem']) == [] and (in_, base_) == (108, 36) and values_in(given(q)) == [], (in_, base_))
mc('challenge 5', q['options'], q['correct'], base_, others={'D': in_, 'C': 180 - in_, 'B': in_ / 2}); increasing('challenge 5', q['options']); printed('challenge 5', q['sol'], in_, base_)
says('challenge 5', q['sol'], r'$\dfrac{(5 - 2) \cdot 180^\circ}{5} = 108^\circ$', r'$\angle BAC$ measures $\dfrac{180^\circ - 108^\circ}{2} = 36^\circ$', r'sides $\overline{AB}$ and $\overline{BC}$ are sides of the pentagon')
ok('challenge 5 trap: 180 - 108 and half of 108', degs(q['trap']) == [in_] and values_in(q['trap']) == [180 - in_, in_], values_in(q['trap'])); says('challenge 5 trap', q['trap'], r'Choice D is the interior angle at $B$', 'the sum of the two base angles', r'Choice B takes half of $108^\circ$')
read_figure('c5'); L_ = letters_of('c5'); f_ = FG['c5']; p_ = corners('c5', 5)
ok('figure c5: a regular pentagon named A to E in order around it', p_ == [L_[k_] for k_ in 'ABCDE'] and all(near(dist(p_[i], p_[(i + 1) % 5]), dist(p_[0], p_[1])) and abs(angle_at(p_[i], p_[i - 1], p_[(i + 1) % 5]) - float(in_)) < ANGLE_TOL for i in range(5)))
ok('figure c5: the diagonal AC is drawn, and the drawn angle BAC is 36 degrees', has_seg('c5', L_['A'], L_['C']) and len(f_['segs']) == 6 and abs(angle_at(L_['A'], L_['B'], L_['C']) - float(base_)) < ANGLE_TOL, angle_at(L_['A'], L_['B'], L_['C']))
says('challenge 5', q['stem'], 'In the regular pentagon $ABCDE$ shown', r'diagonal $\overline{AC}$ is drawn', r'the measure of $\angle BAC$')
q = C[5]; n_ = nums(q['stem']); sl_ = side_labels('c6'); op_ = sp.sqrt(n_[0] ** 2 + n_[1] ** 2); gap_ = op_ - n_[0]
ok('challenge 6: a radius of 8 and a tangent segment of 15, in the question, on the figure and in the givens', n_ == [8, 15] and sl_ == ['8', '15'] and nums(given(q)) == n_ and (B.C6['r'], B.C6['pt']) == (8, 15), (n_, sl_))
ok('challenge 6: P is 17 from the center and 9 from the circle', (op_, gap_) == (17, 9), (op_, gap_))
mc('challenge 6', q['options'], q['correct'], gap_, others={'D': op_, 'C': n_[1], 'A': n_[1] - n_[0]}); increasing('challenge 6', q['options']); printed('challenge 6', q['sol'], op_, gap_)
says('challenge 6', q['sol'], r'$\sqrt{8^2 + 15^2} = \sqrt{289} = 17$', r'$17 - 8 = 9$', r'$\triangle OTP$ is a right triangle', r'The nearest point on the circle is on $\overline{OP}$', 'a distance of $8$ from $O$')
says('challenge 6 trap', q['trap'], 'Choice D is the distance to the center', 'choice C is the length of the tangent segment', 'Choice A subtracts the radius from the tangent segment'); ok('challenge 6 trap: no number in the note', values_in(q['trap']) == [])
sc_ = read_figure('c6'); L_ = letters_of('c6'); f_ = FG['c6']; cc_ = f_['circles'][0]
ok('figure c6: O is the center, T is on the circle, and PT meets the radius OT at a right angle', L_['O'] == cc_['c'] and on_circle('c6', L_['T']) and abs(angle_at(L_['T'], L_['O'], L_['P']) - 90) < ANGLE_TOL
   and has_seg('c6', L_['O'], L_['T']) and has_seg('c6', L_['T'], L_['P']) and len(f_['segs']) == 2)
near_pt_ = min(dist(L_['P'], [cc_['c'][0] + cc_['r'] * math.cos(math.radians(k_ / 10.0)), cc_['c'][1] + cc_['r'] * math.sin(math.radians(k_ / 10.0))]) for k_ in range(3600))
ok('figure c6: measured on the drawing, P is 17 from O and 9 from the nearest point of the circle', near(drawn(L_['O'], L_['P'], sc_), op_) and abs(near_pt_ * sc_ - float(gap_)) < 0.01, (drawn(L_['O'], L_['P'], sc_), near_pt_ * sc_))
ok('figure c6: each label is on its own segment', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(L_['O'], L_['T']), (L_['T'], L_['P'])])
says('challenge 6', q['stem'], 'In the figure shown', r'$\overline{PT}$ is tangent to the circle at $T$', r'$O$ is the center of the circle', 'the distance from $P$ to the nearest point on the circle')

# ───────────────────────── 8. Exit ticket ─────────────────────────
q = E[0]; n_ = nums(q['q']); tp_ = trap_pts(*n_)
ok('exit 1: parallel sides of 10 and 16 and a height of 7', n_ == [10, 16, 7], n_)
mc('exit 1', q['opts'], q['correct'], shoelace(tp_), others={'C': (n_[0] + n_[1]) * n_[2], 'A': sum(n_), 'D': n_[0] * n_[1] * n_[2]}); increasing('exit 1', q['opts']); printed('exit 1', q['exp'], shoelace(tp_))
says('exit 1', q['q'], 'A trapezoid has parallel sides of', 'and a height of', 'What is its area?')
ok('exit 1: the explanation names each of the other choices', nums(q['exp']) == [(n_[0] + n_[1]) * n_[2], sum(n_), n_[0] * n_[1] * n_[2]], nums(q['exp']))
says('exit 1', q['exp'], r'$\dfrac{1}{2}(10 + 16) \cdot 7 = 91$', 'leaves out the one half', 'adds the three numbers', 'multiplies them')
q = E[1]; n_ = nums(q['q']); d_ = degs(q['q']); sec_ = part(d_[0]) * disc(n_[0])
ok('exit 2: a radius of 12 and a central angle of 60 degrees', n_ == [12] and d_ == [60] and sec_ == 24 * PI, (n_, d_, sec_))
mc('exit 2', q['opts'], q['correct'], sec_, others={'B': part(d_[0]) * rim(n_[0]), 'D': sp.Rational(d_[0], 180) * disc(n_[0]), 'A': part(d_[0]) * (rim(n_[0]) / 2)}); increasing('exit 2', q['opts']); printed('exit 2', q['exp'], part(d_[0]), sec_)
says('exit 2', q['q'], 'A circle has a radius of', 'What is the area of a sector of the circle with a central angle of')
ok('exit 2: the explanation names each of the other choices, and half of the circumference', pis(q['exp']) == [part(d_[0]) * rim(n_[0]), sp.Rational(d_[0], 180) * disc(n_[0]), part(d_[0]) * (rim(n_[0]) / 2), rim(n_[0]) / 2] and degs(q['exp']) == [180], pis(q['exp']))
says('exit 2', q['exp'], r'$\dfrac{60}{360} = \dfrac{1}{6}$', r'$\dfrac{1}{6} \cdot 144\pi = 24\pi$', 'is the length of the arc', r'is one sixth of $12\pi$, half of the circumference'); ok('exit 2: 144 pi is the area of the circle', disc(n_[0]) == 144 * PI)
q = E[2]; n_ = nums(q['q']); vol_ = cyl_vol(*n_)
ok('exit 3: a radius of 3 and a height of 7', n_ == [3, 7] and vol_ == 63 * PI, (n_, vol_))
mc('exit 3', q['opts'], q['correct'], vol_, others={'D': cyl_vol(2 * n_[0], n_[1]), 'C': PI * n_[0] * n_[1] ** 2, 'B': 2 * vol_}); increasing('exit 3', q['opts']); printed('exit 3', q['exp'], vol_)
says('exit 3', q['q'], 'A cylinder has a radius of', 'and a height of', 'What is its volume?')
ok('exit 3: the explanation names each of the other choices, and the diameter 6', pis(q['exp']) == [cyl_vol(2 * n_[0], n_[1]), PI * n_[0] * n_[1] ** 2, 2 * vol_] and nums(q['exp']) == [2 * n_[0]], (pis(q['exp']), nums(q['exp'])))
says('exit 3', q['exp'], r'$\pi \cdot 3^2 \cdot 7 = 63\pi$', 'uses the diameter', 'squares the height in place of the radius', 'doubles the volume')

# ───────────────────────── 8b. every number in every solution and explanation is accounted for ─────────────────────────
EXTRA = {                                                     # values that an explanation states beside its givens and its results, each worked out here
    'step 3': [turn_sum(4)],                                  # the angle sum for four sides, the mistake in the note
    'step 4': [2 * 9, PI],                                    # the diameter, which is what dividing the circumference by pi gives
    'step 5': [180, 360],                                     # half a turn (the mistake in the note) and the full turn
    'step 7': [2 * 110],                                      # the central angle doubled, the mistake in the note
    'skill B4': [360],                                        # the sum of the exterior angles
    'practice 2': [2 * 8],                                    # the diameter used as the radius (choice D)
    'practice 3': [360] + [F(turn_sum(v), v) for v in (6, 8, 9)],     # the sum of the exterior angles; the angles of the polygons in choices A, B and C
    'practice 6': [180],                                      # half a turn (choice B)
    'practice 7': [2],                                        # the 2 of the circumference formula (choice B)
    'practice 8': [180, 49 * PI / R(90, 180)],                # half a turn, and the circle that it gives (choice B)
    'practice 10': [F(30 * 40, 2), PI],                       # the area of the triangle, times pi (choice B)
    'challenge 1': [F(8, 2)],                                 # the radius of a circle drawn inside the square (choice A)
    'challenge 2': [F(360, 6), F(6, 2), SQ3],                 # the angle at the center; the short leg; the factor that choice C drops
    'challenge 3': [90],                                      # the right angle at the center
    'exit 2': [180, rim(12) / 2],                             # half a turn, and half of the circumference
    'exit 3': [2 * 3],                                        # the diameter used as the radius
}
GIVEN_OK = {                                                  # a given that the question states in words or with a mark on its figure
    'challenge 3': [90],                                      # "is a right angle", and the right-angle mark at O
    'challenge 4': [HALF],                                    # "its height is cut in half"
}
# the sentence that lists the givens of a solution uses only numbers from the question or from its figure
for lb_, q_, text_, fig_ in [('step %d' % k, s['prob'], s['sol'], s.get('fig')) for k, s in enumerate(S, 1)] + [('practice %d' % k, q['stem'], q['sol'], q.get('fig')) for k, q in enumerate(G, 1)] \
        + [('challenge %d' % k, q['stem'], q['sol'], q.get('fig')) for k, q in enumerate(C, 1)]:
    from_q_ = [sp.sympify(v) for v in values_in(q_) + fig_values(fig_) + GIVEN_OK.get(lb_, [])]
    gv_list_ = values_in(text_[:text_.index('<br>')])
    ok('%s: the solution starts with what is given' % lb_, text_.startswith('<strong>Given:</strong>'), text_[:40])
    ok('%s: the solution lists at least one given' % lb_, len(gv_list_) >= 1 or lb_ == 'challenge 5', text_[:80])
    for v in gv_list_:
        ok('%s: the given %s in the solution is a number from the question or its figure' % (lb_, v), any(same(v, a_) for a_ in from_q_), v)
for k, s in enumerate(S, 1):
    lb_ = 'step %d' % k
    accounted(lb_, ' '.join(s[key] for key in ('rule', 'sol', 'trap')), values_in(s['prob']), fig_values(s.get('fig')), REC.get(lb_, []), EXTRA.get(lb_, []))
    lb_ += ' quick check'; m_ = s['micro']
    accounted(lb_, m_['exp'], values_in(m_['q']), [parse_val(m_['accept'][0])], REC.get(lb_, []), EXTRA.get(lb_, []))
for si, sec in enumerate(FL):
    for ii, it in enumerate(sec['items']):
        lb_ = 'skill %s%d' % (SEC[si], ii + 1)
        key_ = [parse_val(it['accept'][0])] if 'accept' in it else values_in(' '.join(it['opts']))
        accounted(lb_, it['exp'], values_in(it['q']), fig_values(it.get('fig')), key_, REC.get(lb_, []), EXTRA.get(lb_, []))
for name, qs in (('practice', G), ('challenge', C)):
    for k, q in enumerate(qs, 1):
        lb_ = '%s %d' % (name, k)
        accounted(lb_, q['sol'] + ' ' + q['trap'], values_in(q['stem']), fig_values(q.get('fig')), values_in(' '.join(q['options'])), REC.get(lb_, []), EXTRA.get(lb_, []))
for k, q in enumerate(E, 1):
    lb_ = 'exit %d' % k
    accounted(lb_, q['exp'], values_in(q['q']), values_in(' '.join(q['opts'])), REC.get(lb_, []), EXTRA.get(lb_, []))

# ───────────────────────── 9. the figures on the rules page ─────────────────────────
def right_corners(p):
    return all(abs(angle_at(p[i], p[i - 1], p[(i + 1) % len(p)]) - 90) < ANGLE_TOL for i in range(len(p)))


# Rule 1: a parallelogram and a trapezoid, each with a dashed height
sc_ = read_figure('r_para'); f_ = FG['r_para']; a_, b_, c_, d_ = corners('r_para', 4); dash_ = f_['segs'][4]
ok('figure r_para: opposite sides are drawn parallel, and the dashed height runs from the upper left corner to the base', parallel(a_, b_, d_, c_) and parallel(a_, d_, b_, c_) and dash_.get('cls') == 'dash' and dash_['a'] == d_
   and f_['rights'][0]['at'] == dash_['b'] and len(f_['segs']) == 5 and near(drawn(a_, b_, sc_), Q['pb']) and near(drawn(a_, d_, sc_), Q['ps']) and near(drawn(dash_['a'], dash_['b'], sc_), Q['ph']))
ok('figure r_para: each label is on its own segment', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(a_, b_), (a_, d_), (dash_['b'], d_)])
ok('figure r_para: the slanted side is longer than the height, as common mistake 1 says', Q['ps'] > Q['ph'])
sc_ = read_figure('r_trap'); f_ = FG['r_trap']; a_, b_, c_, d_ = corners('r_trap', 4); dash_ = f_['segs'][4]
ok('figure r_trap: the two labeled sides are drawn parallel and the other two are not, and the dashed height runs from the shorter side to the longer one', parallel(a_, b_, d_, c_) and not parallel(a_, d_, b_, c_)
   and dash_.get('cls') == 'dash' and dash_['a'] == d_ and f_['rights'][0]['at'] == dash_['b'] and len(f_['segs']) == 5 and near(drawn(a_, b_, sc_), Q['t2']) and near(drawn(d_, c_, sc_), Q['t1'])
   and near(drawn(dash_['a'], dash_['b'], sc_), Q['th']))
ok('figure r_trap: each label is on its own segment', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(a_, b_), (d_, c_), (dash_['b'], d_)])
# Rule 2: a rectangle with a corner removed, and a circle in a square
sc_ = read_figure('r_L'); f_ = FG['r_L']; p_ = corners('r_L', 6); dash_ = f_['segs'][6]
ok('figure r_L: six sides, each corner a right angle, and the shaded region is the figure, with an area of 68', len(f_['segs']) == 7 and right_corners(p_) and near(shaded('r_L') * sc_ ** 2, shoelace(lp_r2 := l_pts(L['w'], L['h'], L['cw'], L['ch'])))
   and f_['polys'][0]['pts'] == p_ and shoelace(lp_r2) == 68, shaded('r_L'))
ok('figure r_L: the drawn sides are 10, 5, 4, 3, 6 and 8, in order', all(near(drawn(p_[i], p_[(i + 1) % 6], sc_), w_) for i, w_ in enumerate((10, 5, 4, 3, 6, 8))), [drawn(p_[i], p_[(i + 1) % 6], sc_) for i in range(6)])
ok('figure r_L: the dashed line runs from the left side to the inside corner, and splits the figure into a 10 by 5 rectangle and a 6 by 3 rectangle', dash_.get('cls') == 'dash' and dash_['b'] == p_[3] and dash_['a'][0] == p_[0][0]
   and dash_['a'][1] == p_[3][1] and near(drawn(p_[0], dash_['a'], sc_), L['h'] - L['ch']) and near(drawn(dash_['a'], dash_['b'], sc_), L['w'] - L['cw']) and near(drawn(dash_['a'], p_[5], sc_), L['ch']))
ok('figure r_L: each label is on its own side', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(p_[0], p_[1]), (p_[0], p_[5]), (p_[2], p_[3]), (p_[3], p_[4])])
sc_ = read_figure('r_insq'); f_ = FG['r_insq']; p_ = corners('r_insq', 4); cc_ = f_['circles'][0]; s8_ = B.INSQ['s']
ok('figure r_insq: a square with sides of 8, and a circle of radius 4 at its middle that touches all four sides', right_corners(p_) and all(near(drawn(p_[i], p_[(i + 1) % 4], sc_), s8_) for i in range(4)) and near(cc_['r'] * sc_, s8_ / 2.0)
   and near(cc_['c'][0] - p_[0][0], cc_['r']) and near(p_[2][0] - cc_['c'][0], cc_['r']) and near(cc_['c'][1] - p_[0][1], cc_['r']) and near(p_[2][1] - cc_['c'][1], cc_['r']), cc_)
ok('figure r_insq: the shaded region is inside the square and outside the circle', close(shaded('r_insq') * sc_ ** 2, s8_ ** 2 - disc(F(s8_, 2))), (shaded('r_insq'), float(s8_ ** 2 - disc(F(s8_, 2)))))
# Rule 3: a pentagon cut into three triangles, and a regular hexagon with one side extended
f_ = FG['r_pent']; p_ = corners('r_pent', 5); in_ = [angle_at(p_[i], p_[i - 1], p_[(i + 1) % 5]) for i in range(5)]; dash_ = f_['segs'][5:]
ok('figure r_pent: a pentagon whose drawn angles add to 540 degrees', len(p_) == 5 and abs(sum(in_) - turn_sum(5)) < 5 * ANGLE_TOL and all(v < 180 for v in in_), in_)
ok('figure r_pent: two dashed diagonals from one corner cut it into three triangles', len(dash_) == 2 and all(g_.get('cls') == 'dash' and g_['a'] == p_[0] for g_ in dash_) and [g_['b'] for g_ in dash_] == [p_[2], p_[3]])
for t_, tri_ in zip(f_['texts'], ([p_[0], p_[1], p_[2]], [p_[0], p_[2], p_[3]], [p_[0], p_[3], p_[4]])):
    ok('figure r_pent: the number %s is in the middle of its own triangle' % t_['t'], near(t_['at'][0], sum(v[0] for v in tri_) / 3, 0.01) and near(t_['at'][1], sum(v[1] for v in tri_) / 3, 0.01), t_)
ok('figure r_pent: the three triangles make up the whole pentagon', near(sum(float(shoelace(tri_)) for tri_ in ([p_[0], p_[1], p_[2]], [p_[0], p_[2], p_[3]], [p_[0], p_[3], p_[4]])), float(shoelace(p_))))
read_figure('r_hex'); f_ = FG['r_hex']; p_ = corners('r_hex', 6); ext_ = f_['segs'][6]
ok('figure r_hex: a regular hexagon: six equal sides and six angles of 120 degrees', len(f_['segs']) == 7 and all(near(dist(p_[i], p_[(i + 1) % 6]), dist(p_[0], p_[1])) and abs(angle_at(p_[i], p_[i - 1], p_[(i + 1) % 6]) - 120) < ANGLE_TOL for i in range(6)))
k_ = p_.index(ext_['a'])
ok('figure r_hex: the dashed line continues one side past its corner, and the two marked angles are at that corner', ext_.get('cls') == 'dash' and abs(angle_at(ext_['a'], p_[k_ - 1], ext_['b']) - 180) < ANGLE_TOL
   and all(c_['at'] == ext_['a'] for c_ in f_['arcs']) and {tuple(f_['arcs'][0]['a']), tuple(f_['arcs'][0]['b'])} == {tuple(p_[k_ - 1]), tuple(p_[(k_ + 1) % 6])}
   and {tuple(f_['arcs'][1]['a']), tuple(f_['arcs'][1]['b'])} == {tuple(ext_['b']), tuple(p_[(k_ + 1) % 6])})
ok('figure r_hex: the interior and the exterior angle are labeled 120 and 60 degrees, and add to 180', angle_labels('r_hex') == ['120°', '60°'] and F(turn_sum(6), 6) == 120 and F(360, 6) == 60)
# Rule 4: a circle and one radius
sc_ = read_figure('r_circ'); f_ = FG['r_circ']; L_ = letters_of('r_circ'); g_ = f_['segs'][0]
ok('figure r_circ: O is the center, and the labeled segment is a radius of 5', L_['O'] == f_['circles'][0]['c'] == f_['dots'][0] == g_['a'] and on_circle('r_circ', g_['b']) and near(drawn(g_['a'], g_['b'], sc_), cr_)
   and len(f_['segs']) == 1 and (f_['sides'][0]['a'], f_['sides'][0]['b']) == (g_['a'], g_['b']))
# Rule 5: a shaded sector
sc_ = read_figure('r_sector'); f_ = FG['r_sector']; o_ = f_['circles'][0]['c']; e1_, e2_ = f_['segs'][0]['b'], f_['segs'][1]['b']
ok('figure r_sector: two radii of 6 drawn 60 degrees apart from the center', f_['segs'][0]['a'] == o_ == f_['segs'][1]['a'] == f_['dots'][0] and on_circle('r_sector', e1_) and on_circle('r_sector', e2_)
   and abs(angle_at(o_, e1_, e2_) - sd_r5) < ANGLE_TOL and near(drawn(o_, e1_, sc_), sr_) and f_['arcs'][0]['at'] == o_ if (sd_r5 := float(B.SECT['deg'])) else False)
ok('figure r_sector: the shaded region is the sector, with an area of 6 pi', close(shaded('r_sector') * sc_ ** 2, part(B.SECT['deg']) * disc(sr_)), (shaded('r_sector'), float(part(B.SECT['deg']) * disc(sr_))))
# Rule 6: a box and a cylinder
scs_ = read_figure('r_box', groups=[[0, 1], [2]]); f_ = FG['r_box']; fr_ = corners('r_box', 4); g_ = f_['segs']
ok('figure r_box: the front face is a rectangle 5 long and 4 tall', right_corners(fr_) and near(drawn(fr_[0], fr_[1], scs_[0]), bx_['l']) and near(drawn(fr_[0], fr_[3], scs_[0]), bx_['h']))
deep_ = [g_[4], g_[5], g_[6], g_[9]]; shift_ = (deep_[0]['b'][0] - deep_[0]['a'][0], deep_[0]['b'][1] - deep_[0]['a'][1])
ok('figure r_box: the four edges that go back are equal and parallel, drawn at 45 degrees and at half length', all(near(e_['b'][0] - e_['a'][0], shift_[0], 5e-3) and near(e_['b'][1] - e_['a'][1], shift_[1], 5e-3) for e_ in deep_)
   and near(shift_[0], shift_[1], 5e-3) and near(scs_[1], 2 * scs_[0], 5e-3) and sorted(tuple(e_['a']) for e_ in deep_) == sorted(tuple(v) for v in fr_), (shift_, scs_))
ok('figure r_box: twelve edges, and the three hidden ones are dashed and meet at the back corner', len(g_) == 12 and [e_.get('cls') for e_ in g_] == [None] * 9 + ['dash'] * 3 and len({tuple(e_['a']) for e_ in g_[10:]} | {tuple(g_[9]['b'])}) == 1)
ok('figure r_box: each label is on its own edge', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(fr_[0], fr_[1]), (fr_[0], fr_[3]), (g_[4]['a'], g_[4]['b'])] and side_labels('r_box') == [str(bx_['l']), str(bx_['h']), str(bx_['w'])])
sc_ = read_figure('r_cyl'); cylinder_drawn('r_cyl', cy_['r'], cy_['h'], sc_, cy_['r'])
ok('figure r_cyl: the dashed radius starts at the center of the top, which is marked with a dot', FG['r_cyl']['dots'] == [FG['r_cyl']['segs'][-1]['a']] and FG['r_cyl']['segs'][-1]['a'][0] == 0)
# Rule 7: a central angle and an inscribed angle on the same arc
read_figure('r_insc'); f_ = FG['r_insc']; L_ = letters_of('r_insc'); cen_r7 = B.INSC['central']
ok('figure r_insc: O is the center, and A, B and C are on the circle', L_['O'] == f_['circles'][0]['c'] == f_['dots'][0] and all(on_circle('r_insc', L_[k_]) for k_ in 'ABC'))
ok('figure r_insc: the segments OA, OB, CA and CB are drawn', all(has_seg('r_insc', L_[p_], L_[q_]) for p_, q_ in ('OA', 'OB', 'CA', 'CB')) and len(f_['segs']) == 4)
ok('figure r_insc: the drawn angle at O is 80 degrees and the drawn angle at C is 40 degrees, and each mark is at its own vertex', abs(angle_at(L_['O'], L_['A'], L_['B']) - cen_r7) < ANGLE_TOL
   and abs(angle_at(L_['C'], L_['A'], L_['B']) - cen_r7 / 2.0) < ANGLE_TOL and [c_['at'] for c_ in f_['arcs']] == [L_['O'], L_['C']] and angle_labels('r_insc') == ['%d°' % cen_r7, '%d°' % (cen_r7 // 2)])
# Rule 8: the surface of a cylinder laid flat
sc_ = read_figure('r_net'); f_ = FG['r_net']; p_ = corners('r_net', 4); c1_, c2_ = f_['circles']; rad_ = f_['segs'][4]
ok('figure r_net: the rectangle is as long as the circumference of the circles, 6 pi, and as tall as the height, 8', right_corners(p_) and near(drawn(p_[0], p_[1], sc_), float(rim(cy_['r']))) and near(drawn(p_[0], p_[3], sc_), cy_['h'])
   and close(shaded('r_net') * sc_ ** 2, rim(cy_['r']) * cy_['h'], 2e-3) and f_['polys'][0]['pts'] == p_, (drawn(p_[0], p_[1], sc_), shaded('r_net')))
ok('figure r_net: two circles of radius 3, one touching the top edge of the rectangle and one touching the bottom edge', near(c1_['r'] * sc_, cy_['r']) and near(c2_['r'] * sc_, cy_['r']) and near(c1_['c'][1] - c1_['r'], p_[3][1])
   and near(c2_['c'][1] + c2_['r'], p_[0][1]) and p_[0][0] < c1_['c'][0] < p_[1][0] and p_[0][0] < c2_['c'][0] < p_[1][0], (c1_, c2_))
ok('figure r_net: the labeled radius runs from the center of a circle to the circle', rad_['a'] == c1_['c'] == f_['dots'][0] and on_circle('r_net', rad_['b']) and len(f_['segs']) == 5)
ok('figure r_net: each label is on its own segment', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(p_[0], p_[3]), (p_[3], p_[2]), (rad_['a'], rad_['b'])] and same(lab(side_labels('r_net')[1]), rim(cy_['r'])))

# ───────────────────────── 10. every figure: layout, and alt text that matches the labels ─────────────────────────
OVERLAP_OK = {}
LINES_OK = {}
for name, f in FG.items():
    check_geo_figure(name, f, overlap_ok=OVERLAP_OK.get(name, ()))
    check_lines_clear_of_text(name, f, skip=LINES_OK.get(name, ()))
    labels_ = [l_['t'] for l_ in f.get('sides', [])] + [c_['t'] for c_ in f.get('arcs', []) if c_.get('t')] + [t_['t'] for t_ in f.get('texts', [])]
    in_labels = set(re.findall(r'\d+(?:\.\d+)?', ' '.join(labels_))); in_alt = set(re.findall(r'\d+(?:\.\d+)?', f['alt']))
    ok('figure %s: every number on the figure is in its alt text' % name, in_labels <= in_alt, in_labels - in_alt)
    ok('figure %s: every number in the alt text is on the figure' % name, in_alt <= in_labels, in_alt - in_labels)
    for p_ in f.get('pts', []):
        ok('figure %s: the alt text names the point %s' % (name, p_['t']), re.search(r'\b[A-Z]*%s[A-Z]*\b' % p_['t'], f['alt']) is not None)
    for c_ in f.get('circles', []):
        ok('figure %s: the alt text says that the figure has a circle or a cylinder' % name, 'circle' in f['alt'] or 'cylinder' in f['alt'])
    ok('figure %s: a shaded figure says so in its alt text, and the others do not' % name, ('shaded' in f['alt']) == (name in ('r_insq', 'r_sector', 's5', 'p5', 'c1', 'c3')), f['alt'])
ok('27 figures', len(FG) == 27, len(FG))
ok('figures with a question: the figure named in the data is the figure used', [q.get('fig') for q in G] == [None, None, None, 'p4', 'p5', None, None, None, None, 'p8']
   and [q.get('fig') for q in C] == ['c1', 'c2', 'c3', None, 'c5', 'c6'] and [(si, ii) for si, sec in enumerate(FL) for ii, it in enumerate(sec['items']) if it.get('fig')] == [(1, 0)])
ok('rules page figures, in order', re.findall(r'data-fig="(\w+)"', RU) == ['r_para', 'r_trap', 'r_L', 'r_insq', 'r_pent', 'r_hex', 'r_circ', 'r_sector', 'r_box', 'r_cyl', 'r_insc', 'r_net'])

# ───────────────────────── 11. equations, formulas left to reading ─────────────────────────
# Every equation with a letter must hold for the values that this script found on its own for that letter (FOUND, filled in above):
# one list of cases for each place, and an equation must hold in one of them.
KNOWN = FOUND
ok('each place that uses a letter has a recomputed value', sorted(FOUND) == sorted(['rule 1', 'rule 1 ex F', 'rule 4', 'rule 4 ex C', 'rule 4 ex D', 'rule 6', 'rule 8', 'step 1 rule', 'step 3 sol', 'step 4 rule', 'step 4 sol',
   'step 4 quick check', 'step 5 quick check', 'step 6 rule', 'step 6 sol', 'step 8 rule', 'skill C1', 'skill C2', 'skill C3', 'skill D1', 'skill D2', 'skill E2', 'practice 2', 'practice 8']), sorted(FOUND))
ok('the formula boxes are checked with the shapes of the examples: four shapes in Rule 1, three solids in Rule 6 and three in Rule 8', [len(FOUND[k_]) for k_ in ('rule 1', 'rule 4', 'rule 6', 'rule 8', 'step 1 rule')] == [4, 1, 3, 3, 2],
   [len(FOUND[k_]) for k_ in ('rule 1', 'rule 4', 'rule 6', 'rule 8', 'step 1 rule')])
EXPECTED_LEFT = []
EXPECTED_SKIPPED = []
left_ = settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, {})
if '--lists' in sys.argv:
    print('LEFT'); [print('   ', x_) for x_ in left_]
    print('SKIPPED'); [print('   ', x_) for x_ in SKIPPED]

EXPECT = dict(rules=8, starred=6, mistakes=8, keys=('DBDCBAACAC', 'BDACAB', 'BCA'), skill_typed=19, skill_mc=1)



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
