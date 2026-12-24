#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Triangles and Similar Figures, and reads every figure back from its drawing.

Usage:
    python3 verify_act_triangles_similar_figures.py        (add -v to list every equality that was recomputed)

It imports build_act_triangles_similar_figures.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy;
  2. every angle, side, area, perimeter, range of a third side and scale factor that the sheet states, against a value
     that this script finds on its own from the numbers printed in the question or on its figure;
  3. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  4. every typed answer, through a Python copy of the sheet's grader;
  5. the 26 figures, read back from the coordinates that are drawn: each labeled angle is drawn at the size its label
     says, each labeled side at the length its label says (one scale for the whole figure), each right-angle mark sits
     on a right angle, lines that the text calls parallel are parallel, sides with the same tick marks are equal, and
     the labels are the numbers that the question and its solution use;
  6. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_triangles_similar_figures as B

LETTER_NAMES = 'abcdefhknsxyA'                              # letters that stand for numbers on this sheet
NAME_SIDES = []                                             # no formula on this sheet names a quantity and gives it a number
NOTATION = []
PRE = [(r'\bbh\b', 'b*h')]                                  # two letters side by side are a product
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
            if pl.get('cls') in ('tile',):
                p = pl['pts']
                hit += [1 for k in range(len(p)) if seg_hits_box((X(p[k][0]), Y(p[k][1])), (X(p[(k + 1) % len(p)][0]), Y(p[(k + 1) % len(p)][1])), (x0, y0, x1, y1))]
        for c_ in f.get('circles', []):
            cx, cy, r = X(c_['c'][0]), Y(c_['c'][1]), c_['r'] * sc
            for k in range(720):
                px, py = cx + r * math.cos(math.radians(k / 2)), cy + r * math.sin(math.radians(k / 2))
                if x0 - 1.5 <= px <= x1 + 1.5 and y0 - 1.5 <= py <= y1 + 1.5:
                    hit.append(1); break
        ok('figure %s: no line runs through "%s"' % (name, nm), not hit, (nm, round(x0), round(y0), round(x1), round(y1)))
# ───────────────────────── 2. triangles: the tools ─────────────────────────
def plain(text):
    return re.sub(r'</?span[^>]*>', '', text)


def says(label, text, *phrases):
    """The text prints each phrase. A long line that the sheet prints in two or three pieces for a phone is read as one."""
    raw = plain(text); one = joined(raw)
    for p in phrases:
        ok('%s: prints %s' % (label, p), p in raw or p in one, p)


def degs(text):
    """The angle measures printed on their own, in order: 48^\\circ is 48."""
    return [F(m_.group(1)) for m_ in (re.fullmatch(r'(\d+(?:\.\d+)?)\^\\circ', f_) for f_ in formulas(plain(text))) if m_]


def angle_exprs(text):
    """Angle measures written with a letter, such as (3x + 10)^\\circ or 2x^\\circ, as expressions, in order."""
    out = []
    for f_ in formulas(plain(text)):
        m_ = re.fullmatch(r'\((.*[a-z].*)\)\^\\circ', f_) or re.fullmatch(r'(\d*[a-z])\^\\circ', f_)
        if m_:
            out.append(to_obj(m_.group(1)))
    return out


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


REC = {}                                                      # the values this script recomputed, by question


def base_of(label):
    return re.sub(r' (sol|trap)$', '', label)


def printed(label, text, *values):
    """Each recomputed value is printed somewhere in the text, however it is written."""
    got = values_in(text)
    for v in values:
        ok('%s: prints the recomputed value %s' % (label, v), any(same(o, v) for o in got), v)
        REC.setdefault(base_of(label), []).append(sp.sympify(v))


def fig_values(name):
    """The values of the labels of a figure that are numbers: 9, 150 ft, 6√2, 41°."""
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
    of an answer choice, or it is a value that this script recomputed. A straight angle of 180 degrees is always allowed."""
    allowed = [sp.Integer(180)] + [sp.sympify(v) for lst in allowed_lists for v in lst]
    for v in values_in(text):
        ok('%s: the printed value %s is a given, a recomputed value or the value of a choice' % (label, v), any(same(v, a_) for a_ in allowed), v)


def not_printed(label, text, *values):
    got = values_in(text)
    for v in values:
        ok('%s: does not print %s' % (label, v), not any(same(o, v) for o in got), v)


def tex_val(tex):
    return to_obj(tex)


def solve_x(expr, letter='x'):
    """The one value of the letter that makes the expression zero."""
    sols = sp.solve(expr, LETTERS[letter])
    assert len(sols) == 1, (expr, sols)
    return sols[0]


def triples(text):
    """Side lengths written as a triple, such as 3-4-5, in order. A triple is one formula, so that it cannot wrap in the middle."""
    return [tuple(int(v) for v in m_) for m_ in re.findall(r'\$(\d+)\\text\{-\}(\d+)\\text\{-\}(\d+)\$', plain(text))]


def tri_names(text):
    """Triangles named by their angles, such as 30-60-90, in order (each name is one formula)."""
    return [tuple(int(v) for v in m_) for m_ in re.findall(r'\$(\d+)\^\\circ\\text\{-\}(\d+)\^\\circ\\text\{-\}(\d+)\^\\circ(?:\\text\{:\})?\$', plain(text))]


def is_triple(t):
    a, b, c = sorted(t)
    return a * a + b * b == c * c


def hyp(a, b):
    return sp.sqrt(sp.sympify(a) ** 2 + sp.sympify(b) ** 2)


def leg(c, a):
    return sp.sqrt(sp.sympify(c) ** 2 - sp.sympify(a) ** 2)


def tri_area(b, h):
    return R(1, 2) * sp.sympify(b) * sp.sympify(h)


def forms_triangle(a, b, c):
    s_ = sorted([a, b, c])
    return s_[0] + s_[1] > s_[2]


def whole_thirds(a, b):
    """The whole-number lengths that a third side can have, by trying every length up to the sum of the two sides."""
    return [c for c in range(1, int(a + b) + 2) if forms_triangle(a, b, c)]


SQ2, SQ3 = sp.sqrt(2), sp.sqrt(3)
FOUND = {}                                                    # the value this script finds for each letter, by the place where the sheet uses it


def ex_only(n, tag):
    """One example on the rules page, without the note that follows the last example of a rule."""
    t = example(n, tag)
    k = t.find('<div class="ref-note">')
    return t if k == -1 else t[:k]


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


def on_line(p, q, r_):
    """r_ is on the line through p and q."""
    return dist(p, r_) < 1e-6 or dist(q, r_) < 1e-6 or abs(cross(p, q, p, r_)) < 2e-3


def between(p, q, r_):
    """r_ is on the segment from p to q, strictly between the ends."""
    return on_line(p, q, r_) and abs(dist(p, r_) + dist(r_, q) - dist(p, q)) < 2e-3 * dist(p, q) and min(dist(p, r_), dist(r_, q)) > 0.01


def letters_of(name):
    return {p_['t']: p_['p'] for p_ in FG[name].get('pts', [])}


def lab(t, env=None):
    """The value of a figure label: 9, 150 ft, 6√2, x, x√3, 2x, 41°, (3x + 12)°."""
    s_ = t.replace(' ft', '').replace('°', '').replace('−', '-')
    s_ = re.sub(r'(?<=[0-9a-z])√(\d+)', r'*sqrt(\1)', s_)
    o = parse_expr(s_, local_dict=dict(LETTERS, sqrt=sp.sqrt), transformations=TR)
    return o.subs({LETTERS[k_]: v for k_, v in (env or {}).items()})


def side_labels(name):
    return [l_['t'] for l_ in FG[name].get('sides', [])]


def angle_labels(name):
    return [c_['t'] for c_ in FG[name].get('arcs', []) if c_.get('t')]


ANGLE_TOL = 0.1                                               # degrees; drawn points are rounded to 3 decimal places


def read_figure(name, env=None, groups=None):
    """Reads a figure back from its drawing. Every labeled angle is drawn at the size its label says. Every labeled side is
    drawn at the length its label says, at one scale for the whole figure (or one scale for each listed group of sides).
    Every right-angle mark sits on a right angle, and sides with the same tick marks have the same length.
    Returns the number of units that one drawn unit stands for (a list when there are groups)."""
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
    ticks_ = f.get('ticks', [])
    for t_ in ticks_[1:]:
        ok('figure %s: sides with the same tick marks have the same length' % name,
           t_['n'] != ticks_[0]['n'] or abs(dist(t_['a'], t_['b']) - dist(ticks_[0]['a'], ticks_[0]['b'])) < 2e-3 * dist(t_['a'], t_['b']))
    return scales[0] if len(scales) == 1 else scales


def drawn(name, p, q, scale):
    """The length that the drawing gives the segment p-q, in the units of the labels, rounded to remove drawing error."""
    return dist(p, q) * scale


def near(a, b, tol=2e-3):
    return abs(float(a) - float(b)) <= tol * max(1.0, abs(float(b)))


# ───────────────────────── 3. the rules page ─────────────────────────
# Rule 1: angles on lines and parallel lines
r1 = rule_text(1)
has('rule 1', r1, r'Angles on a straight line add to $180^\circ$.', r'an acute angle plus an obtuse angle is $180^\circ$', r'angles that together make a straight line add to $180^\circ$', r'the angles around a point add to $360^\circ$', r'Same-side interior angles add to $180^\circ$',
    'corresponding angles are equal, and alternate interior angles are equal', 'the angles across from each other are equal')
x_ = ex_only(1, 'A'); d_ = degs(x_)
ok('rule 1 ex A: one given angle', d_ == [48], d_); printed('rule 1 ex A', x_, 180 - d_[0])
x_ = ex_only(1, 'B'); d_ = degs(x_)
ok('rule 1 ex B: the vertical angle equals the given angle', d_ == [70, 70], d_); printed('rule 1 ex B', x_, 180 - d_[0]); has('rule 1 ex B', x_, 'each of the other two')
x_ = ex_only(1, 'C'); d_ = degs(x_)
ok('rule 1 ex C: the angle in the text is the angle of the figure', d_ == [B.PAR['deg'], B.PAR['deg']] and 0 < d_[0] < 90, d_); printed('rule 1 ex C', x_, 180 - d_[0])
has('rule 1 ex C', x_, r'Each acute angle in the figure is $65^\circ$', 'each obtuse angle is')
x_ = ex_only(1, 'D'); e_ = angle_exprs(x_); xv = solve_x(sum(e_) - 180)
ok('rule 1 ex D: two angles on a line give x = 30', len(e_) == 2 and xv == 30, (e_, xv)); FOUND['rule 1 ex D'] = {'x': xv}
ok('rule 1 ex D: the two angles', degs(x_) == [e.subs(LETTERS['x'], xv) for e in e_] == [100, 80], degs(x_)); printed('rule 1 ex D', x_, xv, 5 * xv)
x_ = ex_only(1, 'E'); e_ = angle_exprs(x_); xv = solve_x(sum(e_) - 180)
ok('rule 1 ex E: same-side interior angles give x = 40', len(e_) == 2 and xv == 40, (e_, xv)); FOUND['rule 1 ex E'] = {'x': xv}
ok('rule 1 ex E: the two angles', degs(x_) == [180] + [e.subs(LETTERS['x'], xv) for e in e_] == [180, 120, 60], degs(x_)); printed('rule 1 ex E', x_, xv, 4 * xv)
has('rule 1 ex E', x_, 'same-side interior angles', r'They add to $180^\circ$')

# Rule 2: angles in a triangle
r2 = rule_text(2)
has('rule 2', r2, r'The three angles of a triangle add to $180^\circ$.', r'before you divide by $2$', r'the three interior angles add to $180^\circ$', 'an exterior angle equals the sum of the two interior angles that are not next to it',
    r'three sides are equal, and every angle is $60^\circ$', r'the two acute angles add to $90^\circ$', 'the angles across from the equal sides are equal')
ok('rule 2: an equilateral triangle has three angles of 60 degrees', 3 * 60 == 180)
x_ = ex_only(2, 'A'); d_ = degs(x_)
ok('rule 2 ex A: two given angles, the ones in the figure', d_ == [B.TRI['A'], B.TRI['B']], d_); printed('rule 2 ex A', x_, 180 - d_[0] - d_[1])
ok('rule 2 ex A: the third angle is the third angle of the figure', 180 - d_[0] - d_[1] == B.TRI['C'])
x_ = ex_only(2, 'B'); d_ = degs(x_)
ok('rule 2 ex B: the side is extended past the 60 degree angle', d_ == [B.TRI['C']], d_); printed('rule 2 ex B', x_, 180 - d_[0])
has('rule 2 ex B', x_, r'which is also $50^\circ + 70^\circ$'); ok('rule 2 ex B: the exterior angle is the sum of the two far angles', B.TRI['A'] + B.TRI['B'] == 180 - B.TRI['C'])
x_ = ex_only(2, 'C'); d_ = degs(x_)
ok('rule 2 ex C: one vertex angle', d_ == [44], d_); printed('rule 2 ex C', x_, F(180 - d_[0], 2)); has('rule 2 ex C', x_, 'vertex angle', 'two base angles are equal')
x_ = ex_only(2, 'D'); d_ = degs(x_)
ok('rule 2 ex D: the other base angle equals the given one', d_ == [35, 35], d_); printed('rule 2 ex D', x_, 180 - 2 * d_[0]); has('rule 2 ex D', x_, 'base angle', 'the vertex angle is')
x_ = ex_only(2, 'E'); ratio_ = [int(v) for v in re.search(r'\$(\d+) : (\d+) : (\d+)\$', x_).groups()]; xv = F(180, sum(ratio_)); FOUND['rule 2 ex E'] = {'x': xv}
ok('rule 2 ex E: angles in the ratio 2 : 3 : 4', ratio_ == [2, 3, 4] and degs(x_) == [r_ * xv for r_ in ratio_] == [40, 60, 80], degs(x_)); printed('rule 2 ex E', x_, xv, sum(ratio_) * xv)
x_ = ex_only(2, 'F'); d_ = degs(x_)
ok('rule 2 ex F: one acute angle of a right triangle', d_ == [27], d_); printed('rule 2 ex F', x_, 90 - d_[0])

# Rule 3: the Pythagorean theorem
r3 = rule_text(3)
has('rule 3', r3, r'$a^2 + b^2 = c^2$, where $c$ is the hypotenuse', r'$c = \sqrt{a^2 + b^2}$', r'$a = \sqrt{c^2 - b^2}$', 'the side across from the right angle')
tr_ = triples(r3); tr_all = tr_
ok('rule 3: the triples listed', tr_ == [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (10, 24, 26), (3, 4, 5)], tr_)
for t_ in tr_:
    ok('rule 3: %d-%d-%d is a Pythagorean triple' % t_, is_triple(t_), t_)
for t_ in tr_[:4]:
    ok('rule 3: %d-%d-%d has no common factor' % t_, math.gcd(math.gcd(*t_[:2]), t_[2]) == 1, t_)
for t_, base_, k_ in zip(tr_[4:7], ((3, 4, 5), (3, 4, 5), (5, 12, 13)), (2, 3, 2)):
    ok('rule 3: %d-%d-%d is a multiple of a listed triple' % t_, t_ == tuple(k_ * v for v in base_) and base_ in tr_[:4], t_)
x_ = ex_only(3, 'A'); n_ = nums(x_)
ok('rule 3 ex A: legs 6 and 8', n_ == [6, 8], n_); printed('rule 3 ex A', x_, hyp(*n_)); has('rule 3 ex A', x_, 'triple, doubled')
ok('rule 3 ex A: the triple, doubled', sorted(n_ + [hyp(*n_)]) == [2 * v for v in (3, 4, 5)] and triples(x_) == [(3, 4, 5)])
x_ = ex_only(3, 'B'); n_ = nums(x_)
ok('rule 3 ex B: hypotenuse 13 and leg 5', n_ == [13, 5], n_); printed('rule 3 ex B', x_, leg(*n_))
x_ = ex_only(3, 'C'); n_ = nums(x_)
ok('rule 3 ex C: legs 4 and 7', n_[:2] == [4, 7], n_); printed('rule 3 ex C', x_, hyp(4, 7)); approx('rule 3 ex C', hyp(4, 7), '8.06', 2, x_)
ok('rule 3 ex C: the hypotenuse is not a whole number', hyp(4, 7) == sp.sqrt(65) and not hyp(4, 7).is_integer)
x_ = ex_only(3, 'D'); n_ = nums(x_)
ok('rule 3 ex D: a 17-foot ladder, 8 feet from the wall', n_ == [17, 8], n_); printed('rule 3 ex D', x_, leg(*n_)); ok('rule 3 ex D: 15 feet', leg(*n_) == 15)
x_ = ex_only(3, 'E'); n_ = nums(x_)
ok('rule 3 ex E: a 7 by 24 rectangle', n_ == [7, 24], n_); printed('rule 3 ex E', x_, hyp(*n_)); ok('rule 3 ex E: 25 inches', hyp(*n_) == 25)
x_ = ex_only(3, 'F'); n_ = nums(x_)
ok('rule 3 ex F: sides 9, 40 and 41 make a right triangle', n_ == [9, 40, 41, 41] and is_triple(n_[:3]) and max(n_) == 41, n_); has('rule 3 ex F', x_, 'it is a right triangle', 'across from the side of')

# Rule 4: special right triangles
r4 = rule_text(4)
xs_ = LETTERS['x']; ss_ = LETTERS['s']
has('rule 4', r4, r'the sides are $x$, $x$ and $x\sqrt{2}$', r'the sides are $x$, $x\sqrt{3}$ and $2x$', r'the diagonal of a square with side $s$ is $s\sqrt{2}$',
    r'the height of an equilateral triangle with side $s$ is $\dfrac{s\sqrt{3}}{2}$', r'the short leg is across from the $30^\circ$ angle',
    r'The hypotenuse is a leg times $\sqrt{2}$', r'The hypotenuse is twice the short leg, and the long leg is the short leg times $\sqrt{3}$',
    r'$1^2 + (\sqrt{3})^2 = 1 + 3 = 4$, which is $2^2$')
ok('rule 4: x, x, x root 2 satisfies the Pythagorean theorem', same(xs_ ** 2 + xs_ ** 2, tex_val(r'x\sqrt{2}') ** 2))
ok('rule 4: x, x root 3, 2x satisfies the Pythagorean theorem', same(xs_ ** 2 + tex_val(r'x\sqrt{3}') ** 2, tex_val('2x') ** 2))
ok('rule 4: the diagonal of a square', same(hyp(ss_, ss_), tex_val(r's\sqrt{2}')))
ok('rule 4: the height of an equilateral triangle', same(leg(ss_, ss_ / 2), tex_val(r'\dfrac{s\sqrt{3}}{2}')))
x_ = ex_only(4, 'A'); n_ = nums(x_)
ok('rule 4 ex A: legs of 7', n_ == [7, F('9.9')], n_); printed('rule 4 ex A', x_, 7 * SQ2); approx('rule 4 ex A', 7 * SQ2, '9.9', 1, x_)
x_ = ex_only(4, 'B'); n_ = nums(x_)
ok('rule 4 ex B: hypotenuse of 10', n_ == [10, F('7.07')], n_); printed('rule 4 ex B', x_, 10 / SQ2); approx('rule 4 ex B', 10 / SQ2, '7.07', 2, x_)
has('rule 4 ex B', x_, r'$\dfrac{10}{\sqrt{2}} = 5\sqrt{2}$')
x_ = ex_only(4, 'C'); n_ = nums(x_)
ok('rule 4 ex C: short leg of 4', n_ == [4, F('6.93')], n_); printed('rule 4 ex C', x_, 2 * 4, 4 * SQ3); approx('rule 4 ex C', 4 * SQ3, '6.93', 2, x_)
has('rule 4 ex C', x_, r'its long leg is $4\sqrt{3}$')
x_ = ex_only(4, 'D'); n_ = nums(x_)
ok('rule 4 ex D: hypotenuse of 18', n_ == [18], n_); printed('rule 4 ex D', x_, 9, 9 * SQ3); has('rule 4 ex D', x_, r'its long leg is $9\sqrt{3}$', 'Its short leg is')
x_ = ex_only(4, 'E'); n_ = nums(x_)
ok('rule 4 ex E: long leg of 6', n_ == [6], n_); printed('rule 4 ex E', x_, 6 / SQ3, 2 * 6 / SQ3)
has('rule 4 ex E', x_, r'Its short leg is $\dfrac{6}{\sqrt{3}} = 2\sqrt{3}$', r'its hypotenuse is $2 \cdot 2\sqrt{3} = 4\sqrt{3}$')
x_ = ex_only(4, 'F'); n_ = nums(x_)
ok('rule 4 ex F: equilateral triangle with sides of 12', n_ == [12, 6] and n_[1] == n_[0] / 2, n_); printed('rule 4 ex F', x_, leg(12, 6)); has('rule 4 ex F', x_, r'so the height is $6\sqrt{3}$')
ok('rule 4 ex F: the height by the formula in the box', same(leg(12, 6), tex_val(r'\dfrac{s\sqrt{3}}{2}').subs(ss_, 12)))

# Rule 5: similar triangles
r5 = rule_text(5)
has('rule 5', r5, 'two pairs of equal angles make two triangles similar', r'$\dfrac{a}{d} = \dfrac{b}{e} = \dfrac{c}{f}$, where $a$, $b$ and $c$ are the sides of one triangle and $d$, $e$ and $f$ are the sides that match them', r'$A$ with $D$, $B$ with $E$ and $C$ with $F$',
    'cuts off a smaller triangle that is similar to the whole triangle', 'objects and their shadows make similar right triangles')
x_ = ex_only(5, 'A'); sm_ = [F(v) for v in side_labels('r_sim')[:3]]; lg_ = [F(v) for v in side_labels('r_sim')[3:]]
k_ = lg_[0] / sm_[0]
ok('rule 5 ex A: the figure has sides 4, 6, 8 and 6, 9, 12', sm_ == [4, 6, 8] and lg_ == [6, 9, 12] and all(l_ == k_ * s_ for l_, s_ in zip(lg_, sm_)), (sm_, lg_))
FOUND['rule 5'] = dict(zip('abcdef', sm_ + lg_))               # the proportion in the box, with the sides of the two triangles in the figure
printed('rule 5 ex A', x_, k_, lg_[1], lg_[2]); has('rule 5 ex A', x_, r'each side of the larger triangle is $1.5$ times its match', r'$\dfrac{6}{4} = 1.5$', r'$1.5 \cdot 6 = 9$ and $1.5 \cdot 8 = 12$', r'$\triangle ABC \sim \triangle DEF$')
x_ = ex_only(5, 'B'); n_ = nums(x_); k_ = n_[3] / n_[0]
ok('rule 5 ex B: sides 5, 7, 10 and a shortest side of 15', n_ == [5, 7, 10, 15] and n_[0] == min(n_[:3]), n_); printed('rule 5 ex B', x_, k_, k_ * n_[1], k_ * n_[2])
ok('rule 5 ex B: 21 and 30', (k_, k_ * n_[1], k_ * n_[2]) == (3, 21, 30))
x_ = ex_only(5, 'C'); n_ = nums(x_); cut_ = side_labels('r_cut')
ok('rule 5 ex C: the labels of the figure', cut_ == ['6', '3', 'x', '12'], cut_)
top_, low_, base_ = F(cut_[0]), F(cut_[1]), F(cut_[3]); xv = base_ * top_ / (top_ + low_)
ok('rule 5 ex C: x = 8', xv == 8 and n_ == [base_, top_] and B.CUT['x'] == xv, (xv, n_)); FOUND['rule 5 ex C'] = {'x': xv}; printed('rule 5 ex C', x_, xv, top_ + low_)
has('rule 5 ex C', x_, r'$6 + 3 = 9$', r'$\dfrac{x}{12} = \dfrac{6}{9}$', 'In the second figure', 'parallel to the base')
x_ = ex_only(5, 'D'); n_ = nums(x_)
ok('rule 5 ex D: a 6-foot post, a 4-foot shadow and a 30-foot shadow', n_ == [6, 4, 30], n_); printed('rule 5 ex D', x_, n_[2] * n_[0] / n_[1]); ok('rule 5 ex D: 45 feet', n_[2] * n_[0] / n_[1] == 45); FOUND['rule 5 ex D'] = {'h': n_[2] * n_[0] / n_[1]}
has('rule 5 ex D', x_, r'$\dfrac{h}{30} = \dfrac{6}{4}$')
x_ = ex_only(5, 'E'); d_ = degs(x_)
ok('rule 5 ex E: right triangles with a 35 degree angle', d_ == [35, 90], d_); printed('rule 5 ex E', x_, 180 - 90 - 35)
ok('rule 5 note: the matching sides are 6 and 9, not 6 and 3', nums(r5[r5.rindex('When a parallel line'):]) == [top_, top_ + low_, top_, low_], nums(r5[r5.rindex('When a parallel line'):]))

# Rule 6: area and perimeter
r6 = rule_text(6)
has('rule 6', r6, r'$A = \dfrac{1}{2}bh$', r'$h = \dfrac{2A}{b}$', 'the two legs are a base and a height', 'the height can fall outside the triangle',
    r'with side $s$, the height is $\dfrac{s\sqrt{3}}{2}$ and the area is $\dfrac{s^2\sqrt{3}}{4}$')
ok('rule 6: the area of an equilateral triangle', same(tri_area(ss_, leg(ss_, ss_ / 2)), tex_val(r'\dfrac{s^2\sqrt{3}}{4}')))
x_ = ex_only(6, 'A'); n_ = nums(x_); ar_ = side_labels('r_area')
ok('rule 6 ex A: base 10 and height 6, as labeled in the figure', ar_ == ['10', '6'] and n_ == [10, 6], (ar_, n_)); printed('rule 6 ex A', x_, tri_area(10, 6)); ok('rule 6 ex A: 30', tri_area(10, 6) == 30); FOUND['rule 6'] = {'A': tri_area(10, 6), 'b': 10, 'h': 6}   # the two formulas in the box, with the triangle in the figure
has('rule 6 ex A', x_, 'The height is drawn outside the triangle')
x_ = ex_only(6, 'B'); n_ = nums(x_)
ok('rule 6 ex B: legs 9 and 12', n_ == [9, 12, 15] and hyp(9, 12) == 15, n_); printed('rule 6 ex B', x_, tri_area(9, 12), hyp(9, 12), 9 + 12 + hyp(9, 12))
ok('rule 6 ex B: area 54 and perimeter 36', (tri_area(9, 12), 9 + 12 + hyp(9, 12)) == (54, 36))
x_ = ex_only(6, 'C'); n_ = nums(x_)
ok('rule 6 ex C: area 35 and base 10', n_ == [35, 10], n_); printed('rule 6 ex C', x_, 2 * n_[0] / n_[1]); ok('rule 6 ex C: 7', 2 * n_[0] / n_[1] == 7)
x_ = ex_only(6, 'D'); n_ = nums(x_)
ok('rule 6 ex D: sides 10, 10 and base 12', n_ == [10, 12, 6] and n_[2] == n_[1] / 2, n_); printed('rule 6 ex D', x_, leg(10, 6), tri_area(12, leg(10, 6)))
ok('rule 6 ex D: height 8 and area 48', (leg(10, 6), tri_area(12, leg(10, 6))) == (8, 48))
x_ = ex_only(6, 'E'); n_ = nums(x_)
ok('rule 6 ex E: sides of 8', n_ == [8, F('27.7')], n_); printed('rule 6 ex E', x_, leg(8, 4), tri_area(8, leg(8, 4))); approx('rule 6 ex E', tri_area(8, leg(8, 4)), '27.7', 1, x_)
has('rule 6 ex E', x_, r'Its height is $4\sqrt{3}$', r'= 16\sqrt{3}$')
ok('rule 6 ex E: the box formulas give the same height and area', same(leg(8, 4), tex_val(r'\dfrac{s\sqrt{3}}{2}').subs(ss_, 8)) and same(tri_area(8, leg(8, 4)), tex_val(r'\dfrac{s^2\sqrt{3}}{4}').subs(ss_, 8)))

# Rule 7: the triangle inequality
r7 = rule_text(7)
has('rule 7', r7, 'the sum of any two sides is greater than the third side', r'the third side $c$ satisfies $a - b < c < a + b$',
    'the longest side is across from the largest angle, and the shortest side is across from the smallest angle')
x_ = ex_only(7, 'A'); n_ = nums(x_)
ok('rule 7 ex A: 4, 7 and 12 do not form a triangle', n_ == [4, 7, 12, 12] and not forms_triangle(4, 7, 12), n_); printed('rule 7 ex A', x_, 4 + 7); has('rule 7 ex A', x_, 'which is less than', 'so they cannot.')
x_ = ex_only(7, 'B'); n_ = nums(x_)
ok('rule 7 ex B: 5, 9 and 13 form a triangle', n_ == [5, 9, 13, 13] and forms_triangle(5, 9, 13), n_); printed('rule 7 ex B', x_, 5 + 9); has('rule 7 ex B', x_, 'which is greater than', 'so they can.')
x_ = ex_only(7, 'C'); n_ = nums(x_); w_ = whole_thirds(8, 5)
ok('rule 7 ex C: sides 8 and 5 give 9 whole-number lengths, from 4 to 12', n_ == [8, 5, len(w_), w_[0], w_[-1]] == [8, 5, 9, 4, 12] and w_ == list(range(4, 13)), (n_, w_))
printed('rule 7 ex C', x_, 8 - 5, 8 + 5); has('rule 7 ex C', x_, r'greater than $8 - 5 = 3$ and less than $8 + 5 = 13$')
x_ = ex_only(7, 'D'); n_ = nums(x_)
ok('rule 7 ex D: 6, 6 and 12 do not form a triangle', n_ == [6, 6, 12] and not forms_triangle(6, 6, 12) and 6 + 6 == 12, n_); has('rule 7 ex D', x_, 'do not form a triangle')
x_ = ex_only(7, 'E'); d_ = degs(x_)
ok('rule 7 ex E: angles 35, 65 and 80', d_ == [35, 65, 80, 80, 35] and sum(d_[:3]) == 180 and d_[3] == max(d_[:3]) and d_[4] == min(d_[:3]), d_)
has('rule 7 ex E', x_, r'Its longest side is across from the $80^\circ$ angle', r'its shortest side is across from the $35^\circ$ angle')

# Rule 8: scale factor, perimeter and area
r8 = rule_text(8)
has('rule 8', r8, r'An area is multiplied by $k^2$, because it has two dimensions', r'every length in one is $k$ times its match', r'sides, heights and perimeters are multiplied by $k$', r'areas are multiplied by $k^2$', r'if the area is multiplied by $n$, each length is multiplied by $\sqrt{n}$')
x_ = ex_only(8, 'A'); n_ = nums(x_)
ok('rule 8 ex A: scale factor 3, perimeter 14, area 8', n_ == [3, 14, 8], n_); printed('rule 8 ex A', x_, 3 * 14, 3 ** 2 * 8); ok('rule 8 ex A: 42 and 72', (3 * 14, 9 * 8) == (42, 72))
ok('rule 8 ex A: a triangle with this perimeter can have this area', 8 <= float(tri_area(F(14, 3), leg(F(14, 3), F(7, 3)))))
x_ = ex_only(8, 'B'); printed('rule 8 ex B', x_, 2 ** 2); has('rule 8 ex B', x_, 'each side of the large triangle is twice the matching side of the small triangle', r'holds $2^2 = 4$ copies')
x_ = ex_only(8, 'C'); n_ = nums(x_); k_ = sp.sqrt(R(50, 18))
ok('rule 8 ex C: areas 18 and 50, and a side of 6', n_ == [18, 50, 6], n_); printed('rule 8 ex C', x_, R(50, 18), k_, k_ * 6); ok('rule 8 ex C: scale factor 5/3, side 10', (k_, k_ * 6) == (R(5, 3), 10))
x_ = ex_only(8, 'D'); n_ = nums(x_)
ok('rule 8 ex D: an 8 by 10 photo, each side half as long', n_ == [8, 10, 1], n_); printed('rule 8 ex D', x_, 8 * 10, F(1, 2) ** 2 * 80); ok('rule 8 ex D: 20', F(1, 2) ** 2 * 80 == 20)
has('rule 8 ex D', x_, 'reduced so that each side is half as long', r'$\left(\dfrac{1}{2}\right)^2 \cdot 80 = 20$', r'A scale factor less than $1$ makes a figure smaller')
ok('rule 8 note: doubling the sides multiplies the area by 4', nums(r8[r8.rindex('Doubling the sides'):]) == [4] and 2 ** 2 == 4)

# Rules 9 and 10: tools
def area3(p, q, r_):
    """The area of the drawn triangle with these corners, in drawing units."""
    return abs((q[0] - p[0]) * (r_[1] - p[1]) - (q[1] - p[1]) * (r_[0] - p[0])) / 2


def hyp_height(d, e):
    """A right triangle from the two pieces that its height makes on the hypotenuse. The height is found from the right angle
    at the top vertex: the directions from that vertex to the two ends of the hypotenuse, (d, t) and (-e, t), are perpendicular.
    The legs then come from the Pythagorean theorem. Returns the height, the leg next to d, the leg next to e, and the hypotenuse."""
    t = sp.Symbol('t', positive=True)
    sols = sp.solve(sp.Eq(sp.sympify(d) * (-sp.sympify(e)) + t * t, 0), t)
    assert len(sols) == 1, sols
    return sols[0], hyp(d, sols[0]), hyp(e, sols[0]), sp.sympify(d) + sp.sympify(e)


def other_piece(h, d):
    """The second piece of the hypotenuse, from the same right angle at the top vertex."""
    t = sp.Symbol('t', positive=True)
    sols = sp.solve(sp.Eq(sp.sympify(d) * (-t) + sp.sympify(h) ** 2, 0), t)
    assert len(sols) == 1, sols
    return sols[0]


def height_from_legs(a, b):
    """The distance from the right-angle vertex to the hypotenuse, measured with coordinates (the legs lie along the axes)."""
    return sp.Point(0, 0).distance(sp.Line(sp.Point(a, 0), sp.Point(0, b)))


def split_figure(name):
    """A triangle ABC with the point D on the base BC and the segment AD. Returns the points A, B, C and D."""
    f = FG[name]; L_ = letters_of(name)
    ok('figure %s: the letters A, B, C and D' % name, sorted(L_) == list('ABCD'), sorted(L_))
    a, b, c, d = (L_[k_] for k_ in 'ABCD')
    ok('figure %s: the three sides and the segment from A to D, drawn as solid lines' % name, [(g_['a'], g_['b'], g_.get('cls')) for g_ in f['segs'][:4]] == [(a, b, None), (a, c, None), (b, c, None), (a, d, None)])
    ok('figure %s: D is on side BC, between B and C, and A is off that line' % name, between(b, c, d) and not on_line(b, c, a))
    ok('figure %s: the first two labels are on BD and on DC' % name, [(l_['a'], l_['b']) for l_ in f['sides'][:2]] == [(b, d), (d, c)])
    return a, b, c, d


def height_figure(name):
    """A right triangle ABC with its right angle at C, and the dashed height CD to the hypotenuse AB. Returns A, B, C and D."""
    f = FG[name]; L_ = letters_of(name)
    ok('figure %s: the letters A, B, C and D' % name, sorted(L_) == list('ABCD'), sorted(L_))
    a, b, c, d = (L_[k_] for k_ in 'ABCD')
    ok('figure %s: the two legs, the hypotenuse and the dashed height' % name, [(g_['a'], g_['b'], g_.get('cls')) for g_ in f['segs']] == [(a, c, None), (c, b, None), (a, b, None), (c, d, 'dash')])
    ok('figure %s: the angle at C is a right angle, and it is marked' % name, abs(angle_at(c, a, b) - 90) < ANGLE_TOL and f['rights'][0]['at'] == c and len(f['rights']) == 2)
    ok('figure %s: D is on the hypotenuse, and the height meets it at a right angle, which is marked' % name, between(a, b, d) and abs(angle_at(d, c, b) - 90) < ANGLE_TOL and f['rights'][1]['at'] == d)
    ok('figure %s: the first two labels are on AD and on DB' % name, [(l_['a'], l_['b']) for l_ in f['sides'][:2]] == [(a, d), (d, b)])
    return a, b, c, d


def check_rule_9():
    r9 = rule_text(9)
    has('rule 9', r9, 'their areas are in the same ratio as their bases', 'the ratio of the areas equals the ratio of the bases',
        'makes two triangles with the same height. Their bases are the two pieces of that side', 'to the midpoint of the opposite side makes two triangles with equal areas',
        'a triangle whose base is a fraction of the whole side has the same fraction of the whole area', 'each with its third vertex on one line parallel to that base, have equal areas')
    x_ = ex_only(9, 'A'); n_ = nums(x_); sl_ = side_labels('r_same')
    ok('rule 9 ex A: the height of 5 and the pieces 4 and 6 of the figure', sl_ == ['4', '6', '5'] and n_ == [5] and (B.SAME['bd'], B.SAME['dc'], B.SAME['h']) == (4, 6, 5), (sl_, n_))
    bd, dc, h = (F(v) for v in sl_)
    printed('rule 9 ex A', x_, tri_area(bd, h), tri_area(dc, h), tri_area(bd, h) / tri_area(dc, h), bd / dc)
    ok('rule 9 ex A: areas 10 and 15, in the ratio of the bases', (tri_area(bd, h), tri_area(dc, h)) == (10, 15) and tri_area(bd, h) / tri_area(dc, h) == bd / dc == F(2, 3))
    has('rule 9 ex A', x_, r'$\dfrac{1}{2} \cdot 4 \cdot 5 = 10$ and $\dfrac{1}{2} \cdot 6 \cdot 5 = 15$', r'The ratio of the areas, $\dfrac{10}{15}$, equals the ratio of the bases, $\dfrac{4}{6}$. Both are $\dfrac{2}{3}$.',
        r'It is the height of $\triangle ABD$ and of $\triangle ADC$')
    sc = read_figure('r_same'); a, b, c, d = split_figure('r_same'); f = FG['r_same']
    ft = f['segs'][4]['b']
    ok('figure r_same: the dashed height runs from A to the base, and the label 5 is on it', len(f['segs']) == 5 and f['segs'][4].get('cls') == 'dash' and f['segs'][4]['a'] == a
       and (f['sides'][2]['a'], f['sides'][2]['b']) == (ft, a) and len(f['sides']) == 3)
    ok('figure r_same: the height meets the base at a right angle, between D and C, and the right angle is marked', between(d, c, ft) and abs(angle_at(ft, a, c) - 90) < ANGLE_TOL and f['rights'][0]['at'] == ft)
    ok('figure r_same: the drawn pieces are 4 and 6 and the drawn height is 5', near(drawn('r_same', b, d, sc), 4) and near(drawn('r_same', d, c, sc), 6) and near(drawn('r_same', a, ft, sc), 5))
    ok('figure r_same: the drawn triangles ABD and ADC have areas 10 and 15', near(sc ** 2 * area3(a, b, d), 10) and near(sc ** 2 * area3(a, d, c), 15), (sc ** 2 * area3(a, b, d), sc ** 2 * area3(a, d, c)))
    x_ = ex_only(9, 'B'); n_ = nums(x_)
    ok('rule 9 ex B: pieces 3 and 9, and an area of 8 on the piece of 3', n_ == [3, 9, 3, 8], n_); k = n_[1] / n_[0]
    printed('rule 9 ex B', x_, k, k * n_[3], n_[3] + k * n_[3]); ok('rule 9 ex B: 3 times as long, areas 24 and 32', (k, k * n_[3], n_[3] + k * n_[3]) == (3, 24, 32))
    ok('rule 9 ex B: the whole area is also the small area times the whole side over its piece', n_[3] * (n_[0] + n_[1]) / n_[0] == 32)
    has('rule 9 ex B', x_, r'The other base is $\dfrac{9}{3} = 3$ times as long', r'$3 \cdot 8 = 24$', r'$8 + 24 = 32$')
    x_ = ex_only(9, 'C'); n_ = nums(x_)
    ok('rule 9 ex C: an area of 46', n_ == [46], n_); printed('rule 9 ex C', x_, n_[0] / 2); ok('rule 9 ex C: 23', n_[0] / 2 == 23); has('rule 9 ex C', x_, 'to the midpoint of the opposite side', r'$\dfrac{46}{2} = 23$')
    x_ = ex_only(9, 'D'); n_ = nums(x_); fr = [v for v in values_in(x_) if v == R(1, 4)]
    ok('rule 9 ex D: an area of 60, and a point one fourth of the way along a side', n_ == [60] and len(fr) >= 2, (n_, fr)); printed('rule 9 ex D', x_, R(1, 4) * 60, 60 - R(1, 4) * 60)
    ok('rule 9 ex D: 15 and 45', (R(1, 4) * 60, 60 - R(1, 4) * 60) == (15, 45))
    has('rule 9 ex D', x_, r'a point on one side is $\dfrac{1}{4}$ of the way along that side', r'cuts off a triangle with $\dfrac{1}{4}$ of the area: $\dfrac{1}{4} \cdot 60 = 15$', r'$60 - 15 = 45$')
    x_ = ex_only(9, 'E'); n_ = nums(x_)
    ok('rule 9 ex E: lines 5 units apart and a base of 8', n_ == [5, 8], n_); printed('rule 9 ex E', x_, tri_area(8, 5)); ok('rule 9 ex E: 20', tri_area(8, 5) == 20)
    has('rule 9 ex E', x_, r'Lines $\ell$ and $m$ are parallel and $5$ units apart', r'A segment of length $8$ on line $m$ is the base', r'wherever that vertex is on line $\ell$')
    has('rule 9 note', r9, 'This rule is different from Rule 8', r'Similar triangles have areas in the ratio $k^2$', 'their areas follow their bases directly')
    ok('rule 9 note: Rule 8 is the rule about areas and the scale factor', 'Rule 8</span><span class="rname">Scale factor: perimeter and area' in RU)


def check_rule_10():
    r10 = rule_text(10)
    has('rule 10', r10, r'the legs are $a$ and $b$, the hypotenuse is $c$, and the height to the hypotenuse is $h$', r'a piece $d$ next to leg $a$ and a piece $e$ next to leg $b$',
        r'$h^2 = d \cdot e$', r'$a^2 = d \cdot c$ and $b^2 = e \cdot c$', r'$h = \dfrac{a \cdot b}{c}$, because the area is both $\dfrac{1}{2} \cdot a \cdot b$ and $\dfrac{1}{2} \cdot c \cdot h$', r'$c = d + e$',
        'so the two small triangles and the whole triangle are similar', 'The height from the right angle of a right triangle to its hypotenuse')
    sl_ = side_labels('r_alt')
    ok('rule 10: the figure is labeled 4, 9 and h', sl_ == ['4', '9', 'h'] and (B.ALT['d'], B.ALT['e'], B.ALT['h']) == (4, 9, 6), sl_)
    d, e = F(sl_[0]), F(sl_[1]); hh = hyp_height(d, e)
    ok('rule 10: with pieces 4 and 9, the height is 6, the hypotenuse is 13 and the legs are root 52 and root 117', hh[0] == 6 and hh[3] == 13 and same(hh[1], sp.sqrt(52)) and same(hh[2], sp.sqrt(117)), hh)
    env = dict(h=hh[0], a=hh[1], b=hh[2], c=hh[3], d=d, e=e)
    FOUND['rule 10'] = env                                        # the five formulas in the box, with the triangle of the figure
    sub_ = {LETTERS[k_]: v for k_, v in env.items()}
    ok('rule 10: the two ways of writing the area agree for the triangle of the figure', same(tex_val(r'\dfrac{1}{2} \cdot a \cdot b').subs(sub_), tex_val(r'\dfrac{1}{2} \cdot c \cdot h').subs(sub_)))
    ok('rule 10: the height of the figure is also the distance from the right angle to the hypotenuse', same(height_from_legs(hh[1], hh[2]), hh[0]))
    x_ = ex_only(10, 'A'); n_ = nums(x_)
    ok('rule 10 ex A: pieces 4 and 9', n_ == [d, e], n_); FOUND['rule 10 ex A'] = {'h': hh[0]}; printed('rule 10 ex A', x_, d * e); has('rule 10 ex A', x_, r'Then $h^2 = 4 \cdot 9 = 36$, so $h = 6$.')
    sc = read_figure('r_alt', env={'h': hh[0]}); a, b, c, dd = height_figure('r_alt'); f = FG['r_alt']
    ok('figure r_alt: the label h is on the height', (f['sides'][2]['a'], f['sides'][2]['b']) == (dd, c) and len(f['sides']) == 3)
    ok('figure r_alt: the drawn height is 6, and the drawn legs are root 52 and root 117', near(drawn('r_alt', c, dd, sc), 6) and near(drawn('r_alt', a, c, sc), math.sqrt(52)) and near(drawn('r_alt', c, b, sc), math.sqrt(117)))
    x_ = ex_only(10, 'B'); n_ = nums(x_)
    ok('rule 10 ex B: the piece of 4, and the leg to two decimal places', n_ == [d, F('7.21')], n_); printed('rule 10 ex B', x_, hh[3], d * hh[3], hh[1]); approx('rule 10 ex B', hh[1], '7.21', 2, x_)
    ok('rule 10 ex B: the small right triangle on the left has legs 4 and 6', d ** 2 + hh[0] ** 2 == d * hh[3] == 52)
    has('rule 10 ex B', x_, r'the hypotenuse is $4 + 9 = 13$', r'has a square of $4 \cdot 13 = 52$', r'$\sqrt{52} = 2\sqrt{13}$', r'$4^2 + 6^2 = 52$')
    x_ = ex_only(10, 'C'); n_ = nums(x_); hv = height_from_legs(30, 40)
    ok('rule 10 ex C: legs 30 and 40, hypotenuse 50, the triple times 10', n_ == [30, 40, 50, 10] and hyp(30, 40) == 50 and triples(x_) == [(3, 4, 5)] and [10 * v for v in (3, 4, 5)] == n_[:3], n_)
    ok('rule 10 ex C: the height is 24', hv == 24, hv); printed('rule 10 ex C', x_, hv, tri_area(30, 40), tri_area(50, hv)); ok('rule 10 ex C: both areas are 600', tri_area(30, 40) == tri_area(50, hv) == 600)
    has('rule 10 ex C', x_, r'$\dfrac{30 \cdot 40}{50} = 24$', r'$\dfrac{1}{2} \cdot 30 \cdot 40 = 600$ and $\dfrac{1}{2} \cdot 50 \cdot 24 = 600$')
    x_ = ex_only(10, 'D'); n_ = nums(x_); o = other_piece(n_[0], n_[1])
    ok('rule 10 ex D: a height of 8 and a piece of 4', n_ == [8, 4] and o == 16 and hyp_height(4, o)[0] == 8, (n_, o)); printed('rule 10 ex D', x_, o, 4 + o)
    has('rule 10 ex D', x_, r'The other piece is $\dfrac{8^2}{4} = 16$', r'the hypotenuse is $4 + 16 = 20$')
    x_ = ex_only(10, 'E'); n_ = nums(x_); h5 = hyp_height(9, 16)
    ok('rule 10 ex E: pieces 9 and 16', n_ == [9, 16] and tuple(h5) == (12, 15, 20, 25), (n_, h5)); printed('rule 10 ex E', x_, h5[3], h5[1], h5[2], h5[0])
    has('rule 10 ex E', x_, r'the hypotenuse is $9 + 16 = 25$', r'The legs are $\sqrt{9 \cdot 25} = 15$ and $\sqrt{16 \cdot 25} = 20$', r'the height is $\sqrt{9 \cdot 16} = 12$')
    has('rule 10 note', r10, 'These formulas apply only when the height runs from the right angle to the hypotenuse', 'Each one is a proportion between two of the three similar triangles')


check_rule_9()
check_rule_10()

# the intro: what the test covers (checked on act.org, 11 December 2026)
intro_ = RU[:RU.index('Rule 1</span>')]
has('rules intro', intro_, r'$17$ to $20$ percent of the scored math questions', 'names congruence and similarity, and solving for missing values in triangles',
    'knowledge of basic formulas is assumed', 'figures are not necessarily drawn to scale', 'six skills that these questions often use',
    'Four less common skills complete the list: the triangle inequality, how perimeters and areas change with the scale factor, triangles that share a height, and the height to the hypotenuse of a right triangle')

# common mistakes
m_ = mistake_text(1); n_ = nums(m_)
ok('mistake 1: hypotenuse 13 and leg 5', n_ == [13, 5, F('13.9')], n_); printed('mistake 1', m_, leg(13, 5)); approx('mistake 1', hyp(13, 5), '13.9', 1, m_)
has('mistake 1', m_, r'$\sqrt{13^2 - 5^2} = 12$, not $\sqrt{13^2 + 5^2}$')
m_ = mistake_text(2); n_ = nums(m_)
ok('mistake 2: long leg 6', n_ == [6, F('6.93'), 12], n_); printed('mistake 2', m_, 2 * 6 / SQ3); approx('mistake 2', 2 * 6 / SQ3, '6.93', 2, m_); ok('mistake 2: twice the long leg is 12', 2 * 6 == 12)
has('mistake 2', m_, r'the hypotenuse is $4\sqrt{3}$')
m_ = mistake_text(3); n_ = nums(m_)
ok('mistake 3: hypotenuse 10', n_ == [10], n_); printed('mistake 3', m_, 10 / SQ2, 10 * SQ2); has('mistake 3', m_, r'$\dfrac{10}{\sqrt{2}} = 5\sqrt{2}$, not $10\sqrt{2}$')
m_ = mistake_text(4); n_ = nums(m_)
ok('mistake 4: a side of 6 on a side of 9', n_ == [6, 9], n_); has('mistake 4', m_, r'the ratio of the triangles is $\dfrac{6}{9}$, not $\dfrac{6}{3}$'); ok('mistake 4: the lower piece is 3', 9 - 6 == 3)
m_ = mistake_text(5); n_ = nums(m_)
ok('mistake 5: sides 10, 10 and 12', n_ == [10, 10, 12], n_); printed('mistake 5', m_, tri_area(12, leg(10, 6)), tri_area(12, 10))
has('mistake 5', m_, r'$\dfrac{1}{2} \cdot 12 \cdot 8 = 48$, not $\dfrac{1}{2} \cdot 12 \cdot 10 = 60$')
m_ = mistake_text(6); d_ = degs(m_)
ok('mistake 6: base angle 35', d_ == [35, 35, F('72.5')] and F(180 - 35, 2) == F('72.5'), d_); printed('mistake 6', m_, 180 - 2 * 35)
m_ = mistake_text(7); n_ = nums(m_); w_ = whole_thirds(8, 5)
ok('mistake 7: sides 8 and 5', n_ == [8, 5, w_[0], w_[-1], w_[0] - 1, w_[-1] + 1, w_[0] - 1] == [8, 5, 4, 12, 3, 13, 3], n_); has('mistake 7', m_, r'$3 + 5 = 8$')
m_ = mistake_text(8); n_ = nums(m_)
ok('mistake 8: sides times 3', n_ == [3, 3, 8, 72, 24] and (9 * 8, 3 * 8) == (72, 24), n_); printed('mistake 8', m_, 3 ** 2)
m_ = mistake_text(9); n_ = nums(m_)
ok('mistake 9: pieces 2 and 6, and a whole area of 48', n_ == [2, 6, 2, 48, 12, 16] and (48 * F(2, 2 + 6), 48 * F(2, 6)) == (12, 16), n_); printed('mistake 9', m_, R(2, 8), R(2, 6))
has('mistake 9', m_, r'has $\dfrac{2}{2 + 6} = \dfrac{1}{4}$ of the whole area, not $\dfrac{2}{6} = \dfrac{1}{3}$', r'its area is $12$, not $16$')
m_ = mistake_text(10); n_ = nums(m_); hh_ = hyp_height(2, 8)
ok('mistake 10: pieces 2 and 8', n_ == [2, 8, F('4.47'), 4] and hh_[0] == 4 and same(hh_[1], sp.sqrt(20)) and hh_[3] == 10 and hh_[1] < hh_[2], (n_, hh_)); printed('mistake 10', m_, hh_[0], hh_[1]); approx('mistake 10', hh_[1], '4.47', 2, m_)
has('mistake 10', m_, r'the height is $\sqrt{2 \cdot 8} = 4$', r'the shorter leg is $\sqrt{2 \cdot 10} = \sqrt{20}$', 'A leg uses one piece and the whole hypotenuse')

# ───────────────────────── 4. worked examples and their quick checks ─────────────────────────
def arc_mid(c_):
    """The direction, as a unit vector, of the middle of a marked angle."""
    a1 = math.atan2(c_['a'][1] - c_['at'][1], c_['a'][0] - c_['at'][0]); a2 = math.atan2(c_['b'][1] - c_['at'][1], c_['b'][0] - c_['at'][0])
    d = a2 - a1
    while d > math.pi: d -= 2 * math.pi
    while d <= -math.pi: d += 2 * math.pi
    return math.cos(a1 + d / 2), math.sin(a1 + d / 2)


def lines_figure(name):
    """A figure with lines l and m: the two lines are parallel, and both are labeled. Returns (y of l, y of m)."""
    f = FG[name]
    l_, m_ = f['segs'][0], f['segs'][1]
    ok('figure %s: lines l and m are drawn parallel' % name, parallel(l_['a'], l_['b'], m_['a'], m_['b']) and l_['a'][1] != m_['a'][1])
    ok('figure %s: the lines are labeled l and m, with l on top' % name, [t_['t'] for t_ in f['texts']][:2] == ['ℓ', 'm'] and l_['a'][1] > m_['a'][1]
       and f['texts'][0]['at'][1] == l_['a'][1] and f['texts'][1]['at'][1] == m_['a'][1])
    return l_['a'][1], m_['a'][1]


def marked_angles(name):
    """For each marked angle of a parallel-lines figure: is it between the lines, and on which side of the transversal is it?"""
    f = FG[name]; yl, ym = lines_figure(name); tr = f['segs'][2]
    out = []
    for c_ in f['arcs']:
        ok('figure %s: the angle %s has its vertex where the transversal meets a line' % (name, c_.get('t')), c_['at'][1] in (yl, ym) and on_line(tr['a'], tr['b'], c_['at']))
        ux, uy = arc_mid(c_)
        inside = (uy < 0) if c_['at'][1] == yl else (uy > 0)
        side_ = (tr['b'][0] - tr['a'][0]) * uy - (tr['b'][1] - tr['a'][1]) * ux      # positive on the left of the transversal, seen from its lower end
        out.append((c_.get('t'), 'l' if c_['at'][1] == yl else 'm', inside, 'left' if side_ > 0 else 'right'))
    return out


XS = LETTERS['x']

# step 1: alternate interior angles
s = S[0]; al_ = angle_labels('s1'); e1_, e2_ = lab(al_[0]), lab(al_[1]); xv = solve_x(e1_ - e2_); ang_ = e1_.subs(XS, xv)
ok('step 1: the figure carries the two angle labels of the solution', angle_exprs(s['sol']) == [e1_, e2_] and [str(e1_), str(e2_)] == ['3*x + 12', '5*x - 28'], (al_, angle_exprs(s['sol'])))
ok('step 1: x = 20, marked angles of 72 degrees, obtuse angles of 108 degrees', (xv, ang_, 180 - ang_) == (20, 72, 108), (xv, ang_)); FOUND['step 1 sol'] = {'x': xv}
printed('step 1 sol', s['sol'], xv, ang_, 180 - ang_, 2 * xv); has('step 1 sol', s['sol'], r'$3x + 12 = 5x - 28$', r'$40 = 2x$, so $x = 20$', r'so each one measures $72^\circ$', r'$180^\circ - 72^\circ = 108^\circ$',
                                                                   'They are alternate interior angles, so they are equal')
read_figure('s1', env={'x': xv})
ma_ = marked_angles('s1')
ok('step 1: the marked angles are between the lines, at different lines and on opposite sides of the transversal (alternate interior angles)',
   len(ma_) == 2 and all(m_[2] for m_ in ma_) and {m_[1] for m_ in ma_} == {'l', 'm'} and {m_[3] for m_ in ma_} == {'left', 'right'}, ma_)
ok('step 1: the figure is drawn with the angle that the solution finds', B.S1['deg'] == ang_)
has('step 1 trap', s['trap'], r'Setting the two angles to add to $180^\circ$', 'same-side interior angles')
ok('step 1 trap: the two angles would not add to 180 degrees', e1_.subs(XS, solve_x(e1_ + e2_ - 180)) != ang_)
m_ = s['micro']; d_ = degs(m_['q'])
ok('step 1 quick check: one obtuse angle', d_ == [124] and d_[0] > 90, d_); typed('step 1 quick check', m_['accept'], 180 - d_[0], ['56', '56.0'], ['124', '66', '34', '56°']); printed('step 1 quick check', m_['exp'], 180 - d_[0])

# step 2: an isosceles triangle and an exterior angle
s = S[1]; al_ = angle_labels('s2')
ok('step 2: the figure is labeled 52 degrees and x degrees', al_ == ['52°', 'x°'], al_)
vert_ = lab(al_[0]); base_ = (180 - vert_) / 2; xv = 180 - base_
ok('step 2: base angles of 64 degrees and x = 116', (base_, xv, 180 - vert_) == (64, 116, 128), (base_, xv)); FOUND['step 2 sol'] = {'x': xv}
printed('step 2 sol', s['sol'], 180 - vert_, base_, xv); ok('step 2 sol: the angles named', degs(s['sol']) == [vert_, base_], degs(s['sol']))
has('step 2 sol', s['sol'], r'$180^\circ - 52^\circ = 128^\circ$', r'$\dfrac{128^\circ}{2} = 64^\circ$', r'$x = 180 - 64 = 116$', r'$52^\circ + 64^\circ = 116^\circ$', r'The measure of $\angle ACB$ is $64^\circ$')
read_figure('s2', env={'x': xv})
L_ = letters_of('s2'); f_ = FG['s2']
ok('step 2: the figure has the tick marks on AB and AC', len(f_['ticks']) == 2 and {tuple(t_['b']) for t_ in f_['ticks']} == {tuple(L_['B']), tuple(L_['C'])} and all(t_['a'] == L_['A'] for t_ in f_['ticks']))
ok('step 2: AB and AC are drawn equal, and D is on the line through B and C, past C', near(dist(L_['A'], L_['B']), dist(L_['A'], L_['C'])) and between(L_['B'], L_['D'], L_['C']))
ok('step 2: the drawn angle ACB is the 64 degrees of the solution', abs(angle_at(L_['C'], L_['A'], L_['B']) - float(base_)) < ANGLE_TOL and f_['arcs'][1]['at'] == L_['C'])
ok('step 2: the question names the marked sides, D and the two things asked', all(w_ in s['prob'] for w_ in ('two marked sides', r'$\angle ACB$', 'value of $x$', 'line through $B$ and $C$')))
ok('step 2 trap: 128 is 180 - 52, the mistake described', degs(s['trap']) == [vert_] and 180 - vert_ == 128, degs(s['trap'])); has('step 2 trap', s['trap'], r'Taking $x = 180 - 52 = 128$')
m_ = s['micro']; d_ = degs(m_['q'])
ok('step 2 quick check: two angles', d_ == [47, 68], d_); typed('step 2 quick check', m_['accept'], 180 - sum(d_), ['65', '65.0'], ['115', '75', '55']); printed('step 2 quick check', m_['exp'], 180 - sum(d_))

# step 3: the diagonal of a rectangular lot
s = S[2]; n_ = nums(s['prob']); sl_ = side_labels('s3')
ok('step 3: the lot is 150 feet by 80 feet, in the text and on the figure', n_ == [150, 80] and sl_ == ['150 ft', '80 ft'] and [lab(v) for v in sl_] == n_, (n_, sl_))
dg_ = hyp(*n_)
ok('step 3: a diagonal of 170 feet, 60 feet shorter than two sides', (dg_, sum(n_), sum(n_) - dg_) == (170, 230, 60), dg_); FOUND['step 3 rule'] = {'a': n_[1], 'b': n_[0], 'c': dg_}
printed('step 3 sol', s['sol'], dg_, sum(n_), sum(n_) - dg_)
has('step 3 sol', s['sol'], r'$\sqrt{80^2 + 150^2}$ $= \sqrt{6{,}400 + 22{,}500}$ $= \sqrt{28{,}900} = 170$ feet', r'$80 + 150 = 230$ feet, and $230 - 170 = 60$ feet')
ok('step 3 sol: the triple behind the numbers', triples(s['sol']) == [(8, 15, 17)] and sorted(n_ + [dg_]) == [10 * v for v in (8, 15, 17)] and is_triple((8, 15, 17)))
cut_ = values_in(s['sol'][s['sol'].index('A shortcut:'):])
ok('step 3 sol: the shortcut writes 80 and 150 as 10 times 8 and 10 times 15', cut_ == [80, 150, 10 * 8, 10 * 15, 10] and nums(s['sol'][s['sol'].index('A shortcut:'):]) == [80, 150, 10], cut_)
has('step 3 sol', s['sol'], r'$80$ and $150$ are $10 \cdot 8$ and $10 \cdot 15$')
sc_ = read_figure('s3'); f_ = FG['s3']; rc_ = f_['polys'][0]['pts']
ok('step 3: the figure is a rectangle with its diagonal', len(rc_) == 4 and all(abs(angle_at(rc_[i], rc_[i - 1], rc_[(i + 1) % 4]) - 90) < ANGLE_TOL for i in range(4))
   and f_['segs'][0]['a'] == rc_[0] and f_['segs'][0]['b'] == rc_[2] and f_['segs'][0].get('cls') == 'dash')
ok('step 3: the drawn diagonal is 170 feet at the scale of the sides', near(drawn('s3', rc_[0], rc_[2], sc_), dg_), drawn('s3', rc_[0], rc_[2], sc_))
ok('step 3 trap: 28,900 is the sum of the squares', nums(s['trap']) == [n_[0] ** 2 + n_[1] ** 2], nums(s['trap']))
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 3 quick check: legs 20 and 21', n_ == [20, 21], n_); typed('step 3 quick check', m_['accept'], hyp(*n_), ['29', '29.0'], ['41', '841', '6.4']); printed('step 3 quick check', m_['exp'], hyp(*n_)); has('step 3 quick check', m_['exp'], r'$\sqrt{20^2 + 21^2} = \sqrt{400 + 441}$ $= \sqrt{841} = 29$')

# step 4: a 30-60-90 triangle
s = S[3]; n_ = nums(s['prob']); d_ = degs(s['prob'])
ok('step 4: hypotenuse 14 and an angle of 30 degrees, in the text and on the figure', n_ == [14] and d_ == [30] and side_labels('s4') == ['14'] and angle_labels('s4') == ['30°'], (n_, d_))
xv = F(14, 2)
ok('step 4: legs of 7 and 7 root 3', xv == 7 and same(leg(14, 7), 7 * SQ3)); FOUND['step 4 sol'] = {'x': xv}
printed('step 4 sol', s['sol'], xv, 7 * SQ3, xv ** 2 + (7 * SQ3) ** 2); approx('step 4 sol', 7 * SQ3, '12.1', 1, s['sol'])
has('step 4 rule', s['rule'], r'$45^\circ\text{-}45^\circ\text{-}90^\circ\text{:}$ $x$, $x$, $x\sqrt{2}$', r'$30^\circ\text{-}60^\circ\text{-}90^\circ\text{:}$ $x$, $x\sqrt{3}$, $2x$')
has('step 4 sol', s['sol'], r'The hypotenuse is $2x$, so $2x = 14$ and $x = 7$', r'It is $x = 7$, across from the $30^\circ$ angle', r'It is $x\sqrt{3} = 7\sqrt{3}$', r'$7^2 + (7\sqrt{3})^2 = 49 + 147 = 196$, which is $14^2$')
ok('step 4 sol: 196 is 14 squared', 14 ** 2 == 196)
sc_ = read_figure('s4'); f_ = FG['s4']
c_ = f_['rights'][0]['at']; a30_ = f_['arcs'][0]['at']; other_ = [p_ for p_ in (f_['segs'][0]['a'], f_['segs'][0]['b']) if p_ != a30_][0]
ok('step 4: the drawn triangle has the legs of the solution, with the short leg across from the 30 degree angle',
   near(drawn('s4', c_, other_, sc_), 7) and near(drawn('s4', c_, a30_, sc_), 7 * SQ3) and near(drawn('s4', a30_, other_, sc_), 14), (drawn('s4', c_, other_, sc_), drawn('s4', c_, a30_, sc_)))
ok('step 4: the 14 is on the hypotenuse', {tuple(f_['sides'][0]['a']), tuple(f_['sides'][0]['b'])} == {tuple(a30_), tuple(other_)})
has('step 4 trap', s['trap'], r'Placing $7\sqrt{3}$ across from the $30^\circ$ angle', r'the side across from $30^\circ$ is $7$')
m_ = s['micro']; dv_ = tex_val(stem_tex(m_['q']))
ok('step 4 quick check: a diagonal of 9 root 2', same(dv_, 9 * SQ2)); typed('step 4 quick check', m_['accept'], dv_ / SQ2, ['9', '9.0'], ['18', '12.7', '4.5', '9√2']); printed('step 4 quick check', m_['exp'], dv_ / SQ2)

# step 5: a segment parallel to the base
s = S[4]; sl_ = side_labels('s5')
ok('step 5: the labels of the figure', sl_ == ['9', '3', '12', 'x', '6', 'y'], sl_)
ad_, db_, de_, ae_ = F(sl_[0]), F(sl_[1]), F(sl_[2]), F(sl_[4]); k_ = (ad_ + db_) / ad_; xv = k_ * de_; ac_ = k_ * ae_; yv = ac_ - ae_
ok('step 5: scale factor 4/3, x = 16, y = 2', (k_, xv, ac_, yv) == (F(4, 3), 16, 8, 2) and (B.S5['x'], B.S5['y']) == (xv, yv), (k_, xv, yv)); FOUND['step 5 sol'] = {'x': xv, 'y': yv}
printed('step 5 sol', s['sol'], ad_ + db_, k_, xv, ac_, yv)
has('step 5 sol', s['sol'], r'$9 + 3 = 12$', r'$\dfrac{12}{9} = \dfrac{4}{3}$', r'$x = \dfrac{4}{3} \cdot 12 = 16$', r'$\dfrac{4}{3} \cdot 6 = 8$, so $y = 8 - 6 = 2$', r'$\triangle ADE \sim \triangle ABC$')
read_figure('s5', env={'x': xv, 'y': yv})


def cut_figure(name, pts=None):
    """A triangle with a segment across it: the ends of the segment are on two sides, and the segment is parallel to the third side."""
    f = FG[name]
    a, b = f['segs'][0]['a'], f['segs'][0]['b']; c = f['segs'][1]['b']; d, e = f['segs'][3]['a'], f['segs'][3]['b']
    ok('figure %s: the three sides and the segment' % name, f['segs'][1]['a'] == a and f['segs'][2]['a'] == b and f['segs'][2]['b'] == c and len(f['segs']) == 4)
    ok('figure %s: the ends of the segment are on the two sides' % name, between(a, b, d) and between(a, c, e))
    ok('figure %s: the segment is drawn parallel to the base' % name, parallel(d, e, b, c))
    return a, b, c, d, e


a_, b_, c_, d_, e_ = cut_figure('s5'); L_ = letters_of('s5')
ok('step 5: the letters are on the right points', [L_[k_] for k_ in 'ABCDE'] == [a_, b_, c_, d_, e_])
sd_ = FG['s5']['sides']
ok('step 5: each label is on its own segment', [(l_['a'], l_['b']) for l_ in sd_] == [(d_, a_), (b_, d_), (d_, e_), (b_, c_), (a_, e_), (e_, c_)])
has('step 5 prob', s['prob'], r'$\overline{DE}$ is parallel to $\overline{BC}$')
ok('step 5 trap: the pieces 9 and 3, and the whole side 12', nums(s['trap']) == [db_, ad_, ad_ + db_], nums(s['trap'])); has('step 5 trap', s['trap'], r'Using $\dfrac{9}{3}$ as the ratio of the triangles')
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 5 quick check: a 5-foot post, a 3-foot shadow and a 21-foot shadow', n_ == [5, 3, 21], n_); typed('step 5 quick check', m_['accept'], n_[2] / n_[1] * n_[0], ['35', '35.0'], ['7', '12.6', '23', '105'])
printed('step 5 quick check', m_['exp'], n_[2] / n_[1], n_[2] / n_[1] * n_[0])

# step 6: a height outside the triangle
s = S[5]; n_ = nums(s['prob']); sl_ = side_labels('s6')
ok('step 6: base 14, height 9 and a side of 15, in the text and on the figure', n_ == [14, 9, 15] and [F(v) for v in sl_] == n_, (n_, sl_))
ar_ = tri_area(n_[0], n_[1])
ok('step 6: area 63', ar_ == 63, ar_); FOUND['step 6 rule'] = {'A': ar_, 'b': n_[0], 'h': n_[1]}; printed('step 6 sol', s['sol'], ar_); has('step 6 sol', s['sol'], r'$\dfrac{1}{2} \cdot 14 \cdot 9 = 63$', r'The side of $15$ is not needed', r'The height of $9$ is perpendicular to the line through the base of $14$')
ok('step 6 sol: the givens', nums(s['sol'])[:3] == n_, nums(s['sol']))


def outside_figure(name):
    """A triangle whose height is drawn outside it. Returns the ends of the base, the apex and the foot of the height."""
    f = FG[name]
    b0, b1 = f['segs'][0]['a'], f['segs'][0]['b']; t = f['segs'][1]['b']; ft = f['segs'][4]['b']
    ok('figure %s: the triangle, and its dashed height and extension' % name, f['segs'][2]['a'] == b0 and f['segs'][2]['b'] == t and f['segs'][4]['a'] == t
       and f['segs'][3].get('cls') == f['segs'][4].get('cls') == 'dash' and f['segs'][3]['b'] == ft and f['segs'][3]['a'] in (b0, b1))
    ok('figure %s: the foot of the height is on the line through the base, outside the base' % name, on_line(b0, b1, ft) and not between(b0, b1, ft) and ft not in (b0, b1))
    ok('figure %s: the height is perpendicular to the base' % name, abs(angle_at(ft, t, b0 if ft != b0 else b1) - 90) < ANGLE_TOL and f['rights'][0]['at'] == ft)
    return b0, b1, t, ft


sc_ = read_figure('s6'); b0_, b1_, t_, ft_ = outside_figure('s6')
ok('step 6: the drawn base, height and slanted side', near(drawn('s6', b0_, b1_, sc_), 14) and near(drawn('s6', t_, ft_, sc_), 9) and near(drawn('s6', b0_, t_, sc_), 15), drawn('s6', b0_, t_, sc_))
ok('step 6: the area of the drawn triangle is 63', near(sc_ ** 2 * abs((b1_[0] - b0_[0]) * (t_[1] - b0_[1]) - (b1_[1] - b0_[1]) * (t_[0] - b0_[0])) / 2, 63))
ok('step 6 trap: the slanted side used as the height gives 105', tri_area(14, 15) == 105); printed('step 6 trap', s['trap'], tri_area(14, 15)); has('step 6 trap', s['trap'], r'$\dfrac{1}{2} \cdot 14 \cdot 15 = 105$')
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 6 quick check: legs 11 and 8', n_ == [11, 8], n_); typed('step 6 quick check', m_['accept'], tri_area(*n_), ['44', '44.0'], ['88', '19', '13.6']); printed('step 6 quick check', m_['exp'], tri_area(*n_))

# step 7: the third side
s = S[6]; n_ = nums(s['prob']); w_ = whole_thirds(*n_)
ok('step 7: sides 7 and 11 give whole-number third sides from 5 to 17, 13 in all', n_ == [7, 11] and w_ == list(range(5, 18)) and len(w_) == 13, w_)
printed('step 7 sol', s['sol'], 11 - 7, 11 + 7, w_[0], w_[-1], len(w_))
has('step 7 sol', s['sol'], r'$11 - 7 = 4$, so the third side is greater than $4$', r'$11 + 7 = 18$, so the third side is less than $18$', r'any whole number from $5$ to $17$', r'$17 - 5 + 1 = 13$ lengths')
ok('step 7 trap: counting the ends gives 15', nums(s['trap']) == [4, 18, len(w_) + 2, 4, 18] and not forms_triangle(7, 11, 4) and not forms_triangle(7, 11, 18), nums(s['trap']))
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 7 quick check: sides 9 and 4', n_ == [9, 4], n_); typed('step 7 quick check', m_['accept'], whole_thirds(*n_)[-1], ['12', '12.0'], ['13', '5', '6']); printed('step 7 quick check', m_['exp'], 9 + 4, whole_thirds(*n_)[-1])

# step 8: perimeter and area under a scale factor
s = S[7]; n_ = nums(s['prob'])
ok('step 8: perimeter 30, area 36, scale factor 2.5', n_ == [30, 36, F('2.5')], n_)
per_, ar_ = n_[2] * n_[0], n_[2] ** 2 * n_[1]
ok('step 8: perimeter 75 and area 225', (per_, ar_, n_[2] ** 2) == (75, 225, F('6.25')), (per_, ar_)); printed('step 8 sol', s['sol'], per_, n_[2] ** 2, ar_)
has('step 8 rule', s['rule'], r'lengths and perimeters are multiplied by $k$', r'areas are multiplied by $k^2$')
has('step 8 sol', s['sol'], r'$2.5 \cdot 30 = 75$', r'$2.5^2 = 6.25$', r'$6.25 \cdot 36 = 225$')
ok('step 8: a triangle with a perimeter of 30 can have an area of 36', 36 <= float(tri_area(10, leg(10, 5))))
ok('step 8 trap: the area times 2.5 is 90', nums(s['trap']) == [n_[2], n_[2] * n_[1], n_[2], n_[2]] and n_[2] * n_[1] == 90, nums(s['trap']))
m_ = s['micro']; n_ = nums(m_['q'])
ok('step 8 quick check: sides times 4', n_ == [4], n_); typed('step 8 quick check', m_['accept'], n_[0] ** 2, ['16', '16.0'], ['4', '8', '64']); printed('step 8 quick check', m_['exp'], n_[0] ** 2)

def check_step_9():
    s = S[8]; n_ = nums(s['prob']); sl_ = side_labels('s9')
    ok('step 9: the pieces 6 and 9 on the figure, and an area of 24', sl_ == ['6', '9'] and n_ == [24] and s.get('fig') == 's9' and (B.S9['bd'], B.S9['dc'], B.S9['area']) == (6, 9, 24), (sl_, n_))
    bd, dc = F(sl_[0]), F(sl_[1]); ar = n_[0]; h = 2 * ar / bd; other = tri_area(dc, h); whole = tri_area(bd + dc, h)
    ok('step 9: the shared height is 8, the other triangle is 36 and the whole triangle is 60', (h, other, whole) == (8, 36, 60) and B.S9['h'] == h, (h, other, whole))
    printed('step 9 sol', s['sol'], dc / bd, other, whole, h, bd + dc)
    has('step 9 sol', s['sol'], r'$\dfrac{9}{6} = 1.5$', r'The area of $\triangle ADC$ is $1.5 \cdot 24 = 36$', r'The area of $\triangle ABC$ is $24 + 36 = 60$', r'the shared height is $\dfrac{2 \cdot 24}{6} = 8$',
        r'The whole base is $6 + 9 = 15$, and $\dfrac{1}{2} \cdot 15 \cdot 8 = 60$', r'Both triangles have the vertex $A$, and both bases are on the line through $B$ and $C$')
    ok('step 9 sol: the givens', nums(s['sol'])[:4] == [bd, dc, ar, bd], nums(s['sol']))
    has('step 9 prob', s['prob'], r'$D$ is on side $\overline{BC}$ of $\triangle ABC$', r'the area of $\triangle ABD$ is $24$', r'What is the area of $\triangle ADC$?', r'What is the area of $\triangle ABC$?')
    sc = read_figure('s9'); a, b, c, d = split_figure('s9')
    ok('step 9: the figure has the triangle, the segment and two labels', len(FG['s9']['segs']) == 4 and len(FG['s9']['sides']) == 2 and not FG['s9'].get('rights'))
    ok('step 9: the drawn triangles ABD, ADC and ABC have areas 24, 36 and 60', near(sc ** 2 * area3(a, b, d), ar) and near(sc ** 2 * area3(a, d, c), other) and near(sc ** 2 * area3(a, b, c), whole),
       (sc ** 2 * area3(a, b, d), sc ** 2 * area3(a, d, c)))
    ok('step 9 trap: the ratio squared gives 54', (dc / bd) ** 2 * ar == 54); printed('step 9 trap', s['trap'], (dc / bd) ** 2 * ar)
    has('step 9 trap', s['trap'], r'Squaring the ratio of the bases, which gives $1.5^2 \cdot 24 = 54$', 'These two triangles are not similar', 'so their areas follow their bases')
    has('step 9 rule', s['rule'], 'same height: the areas are in the ratio of the bases')
    m_ = s['micro']; n_ = nums(m_['q'])
    ok('step 9 quick check: a whole area of 34', n_ == [34], n_); typed('step 9 quick check', m_['accept'], n_[0] / 2, ['17', '17.0'], ['34', '68', '8.5']); printed('step 9 quick check', m_['exp'], n_[0] / 2)
    has('step 9 quick check', m_['q'], 'to the midpoint of the opposite side', 'The area of the whole triangle is', 'each of the two triangles')


def check_step_10():
    s = S[9]; sl_ = side_labels('s10')
    ok('step 10: the pieces 5 and 20 on the figure', sl_ == ['5', '20'] and nums(s['prob']) == [] and s.get('fig') == 's10' and (B.S10['d'], B.S10['e'], B.S10['h']) == (5, 20, 10), sl_)
    d, e = F(sl_[0]), F(sl_[1]); hh = hyp_height(d, e)
    ok('step 10: the height is 10, the hypotenuse is 25 and the leg next to the piece of 5 is 5 root 5', hh[0] == 10 and hh[3] == 25 and same(hh[1], 5 * sp.sqrt(5)), hh)
    FOUND['step 10 rule'] = dict(h=hh[0], a=hh[1], c=hh[3], d=d, e=e)
    printed('step 10 sol', s['sol'], d * e, hh[0], hh[3], d * hh[3], hh[1]); approx('step 10 sol', hh[1], '11.2', 1, s['sol'])
    has('step 10 sol', s['sol'], r'$5 \cdot 20 = 100$, so the length of $\overline{CD}$ is $\sqrt{100} = 10$', r'$5 + 20 = 25$', r'The piece next to $\overline{AC}$ is $5$, so the square of $\overline{AC}$ is $5 \cdot 25 = 125$',
        r'The length of $\overline{AC}$ is $\sqrt{125} = 5\sqrt{5}$', r'has legs of $5$ and $10$, and $5^2 + 10^2 = 125$')
    ok('step 10 sol: the givens', nums(s['sol'])[:2] == [d, e], nums(s['sol']))
    has('step 10 prob', s['prob'], r'$\angle ACB$ is a right angle', r'$\overline{CD}$ is perpendicular to $\overline{AB}$', r'What is the length of $\overline{CD}$?', r'What is the length of $\overline{AC}$?')
    has('step 10 rule', s['rule'], r'$h^2 = d \cdot e$', r'$a^2 = d \cdot c$, where $d$ is the piece next to leg $a$')
    sc = read_figure('s10'); a, b, c, dd = height_figure('s10')
    ok('step 10: the figure has two labels', len(FG['s10']['sides']) == 2)
    ok('step 10: the drawn height CD is 10, and the drawn leg AC, next to the piece of 5, is 5 root 5', near(drawn('s10', c, dd, sc), 10) and near(drawn('s10', a, c, sc), 5 * math.sqrt(5)) and near(drawn('s10', a, dd, sc), 5))
    ok('step 10 trap: the average of the pieces is 12.5', (d + e) / 2 == F('12.5')); printed('step 10 trap', s['trap'], (d + e) / 2, hh[0])
    has('step 10 trap', s['trap'], r'Taking the height as the average of the two pieces, $\dfrac{5 + 20}{2} = 12.5$', r'so the height is $10$')
    m_ = s['micro']; n_ = nums(m_['q']); h3 = hyp_height(*n_)
    ok('step 10 quick check: pieces 3 and 12', n_ == [3, 12] and h3[0] == 6, (n_, h3)); typed('step 10 quick check', m_['accept'], h3[0], ['6', '6.0'], ['36', '7.5', '15']); printed('step 10 quick check', m_['exp'], n_[0] * n_[1], h3[0])
    has('step 10 quick check', m_['q'], 'The height to the hypotenuse of a right triangle splits the hypotenuse into pieces of', 'The length of that height is')


check_step_9()
check_step_10()

# ───────────────────────── 5. Skill Practice ─────────────────────────
def item(sec, k):
    return FL['ABCDEFG'.index(sec)]['items'][k - 1]


ok('Skill Practice sections', [sec['sec'] for sec in FL] == ['A. Angles', 'B. The Pythagorean theorem', 'C. Special right triangles', 'D. Similar triangles', 'E. Area, the triangle inequality and scale',
                                                         'F. Triangles with the same height', 'G. The height to the hypotenuse'])
# A. angles
it = item('A', 1); d_ = degs(it['q'])
ok('skill A1: a straight line', d_ == [37], d_); typed('skill A1', it['accept'], 180 - d_[0], ['143', '143.0'], ['37', '53', '323', '143°']); printed('skill A1', it['exp'], 180 - d_[0])
it = item('A', 2); e_ = angle_exprs(it['q']); d_ = degs(it['q']); xv = solve_x(e_[0] - d_[0])
ok('skill A2: vertical angles give x = 39', len(e_) == 1 and d_ == [84] and xv == 39, (e_, d_, xv)); FOUND['skill A2'] = {'x': xv}; typed('skill A2', it['accept'], xv, ['39', '39.0'], ['45', '84', '48', '42']); printed('skill A2', it['exp'], xv, 2 * xv)
has('skill A2', it['q'], 'the angle across from it'); has('skill A2', it['exp'], 'Vertical angles are equal')
it = item('A', 3); e_ = angle_exprs(it['q']); xv = solve_x(sum(e_) - 180); big_ = max(e.subs(XS, xv) for e in e_)
ok('skill A3: angles x, 2x and 3x', [str(e) for e in e_] == ['x', '2*x', '3*x'] and xv == 30 and big_ == 90, (e_, xv)); FOUND['skill A3'] = {'x': xv}; typed('skill A3', it['accept'], big_, ['90', '90.0'], ['30', '60', '180'])
printed('skill A3', it['exp'], xv, big_, 6 * xv); has('skill A3', it['q'], 'the largest angle')
it = item('A', 4); d_ = degs(it['q'])
ok('skill A4: a vertex angle of 96 degrees', d_ == [96], d_); typed('skill A4', it['accept'], F(180 - d_[0], 2), ['42', '42.0'], ['84', '48', '96']); printed('skill A4', it['exp'], F(180 - d_[0], 2))
has('skill A4', it['q'], 'vertex angle', 'each base angle')
# B. the Pythagorean theorem
it = item('B', 1); n_ = nums(it['q'])
ok('skill B1: legs 12 and 16', n_ == [12, 16], n_); typed('skill B1', it['accept'], hyp(*n_), ['20', '20.0'], ['28', '400', '10.6', '10.58']); printed('skill B1', it['exp'], hyp(*n_)); has('skill B1', it['exp'], r'$\sqrt{12^2 + 16^2} = \sqrt{400} = 20$')
ok('skill B1: the triple times 4', triples(it['exp']) == [(3, 4, 5)] and nums(it['exp'])[-1] == 4 and sorted(n_ + [hyp(*n_)]) == [4 * v for v in (3, 4, 5)])
it = item('B', 2); n_ = nums(it['q'])
ok('skill B2: hypotenuse 39 and leg 15', n_ == [39, 15], n_); typed('skill B2', it['accept'], leg(*n_), ['36', '36.0'], ['24', '41.8', '41.79', '1296']); printed('skill B2', it['exp'], leg(*n_)); has('skill B2', it['exp'], r'$\sqrt{39^2 - 15^2} = \sqrt{1{,}296} = 36$')
ok('skill B2: the triple times 3', triples(it['exp']) == [(5, 12, 13)] and nums(it['exp'])[-1] == 3 and sorted(n_ + [leg(*n_)]) == [3 * v for v in (5, 12, 13)])
it = item('B', 3); n_ = nums(it['q'])
ok('skill B3: 12 miles east and 35 miles north', n_ == [12, 35], n_); typed('skill B3', it['accept'], hyp(*n_), ['37', '37.0'], ['47', '23', '1369']); printed('skill B3', it['exp'], hyp(*n_)); has('skill B3', it['exp'], r'$\sqrt{12^2 + 35^2} = \sqrt{1{,}369} = 37$')
has('skill B3', it['q'], 'east', 'north')
it = item('B', 4); n_ = nums(it['q']); o_ = leg(*n_)
ok('skill B4: diagonal 15 and side 9', n_ == [15, 9] and o_ == 12, n_); typed('skill B4', it['accept'], n_[1] * o_, ['108', '108.0'], ['135', '54', '12', '42']); printed('skill B4', it['exp'], o_, n_[1] * o_); has('skill B4', it['exp'], r'$\sqrt{15^2 - 9^2} = \sqrt{144} = 12$')
# C. special right triangles
it = item('C', 1); lv_ = tex_val(stem_tex(it['q']))
ok('skill C1: legs of 6 root 2 in a 45-45-90 triangle', same(lv_, 6 * SQ2) and tri_names(it['q']) == [(45, 45, 90)]); typed('skill C1', it['accept'], lv_ * SQ2, ['12', '12.0'], ['6', '8.5', '8.49', '16.97', '6√2'])
printed('skill C1', it['exp'], lv_ * SQ2); has('skill C1', it['exp'], r'$6\sqrt{2} \cdot \sqrt{2} = 6 \cdot 2 = 12$')
it = item('C', 2); n_ = nums(it['q'])
ok('skill C2: hypotenuse 22 in a 30-60-90 triangle', n_ == [22] and tri_names(it['q']) == [(30, 60, 90)], n_); typed('skill C2', it['accept'], n_[0] / 2, ['11', '11.0'], ['44', '19.05', '19.1', '22'])
printed('skill C2', it['exp'], n_[0] / 2); has('skill C2', it['q'], 'shortest side')
it = item('C', 3); lv_ = tex_val(stem_tex(it['q']))
ok('skill C3: a long leg of 5 root 3', same(lv_, 5 * SQ3) and tri_names(it['q']) == [(30, 60, 90)]); FOUND['skill C3'] = {'x': lv_ / SQ3}; typed('skill C3', it['accept'], 2 * lv_ / SQ3, ['10', '10.0'], ['5', '17.32', '17.3', '8.66'])
printed('skill C3', it['exp'], lv_ / SQ3, 2 * lv_ / SQ3); has('skill C3', it['q'], 'long leg'); has('skill C3', it['exp'], r'The long leg is $x\sqrt{3}$, so $x = 5$', r'$2 \cdot 5 = 10$')
it = item('C', 4); n_ = nums(it['q'])
ok('skill C4: a square with sides of 8', n_ == [8], n_)
mc('skill C4', it['opts'], it['correct'], hyp(8, 8), others={'B': 8 * SQ3, 'C': 2 * 8, 'D': 8 * SQ2 / 2})
printed('skill C4', it['exp'], 8 * SQ2); approx('skill C4', 8 * SQ2, '11.3', 1, it['exp'])
# D. similar triangles
it = item('D', 1); n_ = nums(it['q']); k_ = n_[1] / n_[0]
ok('skill D1: sides 4 and 14 match, and BC is 6', n_ == [4, 14, 6] and k_ == F('3.5'), n_); typed('skill D1', it['accept'], k_ * n_[2], ['21', '21.0'], ['16', '24', '1.71', '9.33'])
printed('skill D1', it['exp'], k_, k_ * n_[2]); has('skill D1', it['q'], r'$\triangle ABC$ is similar to $\triangle DEF$', r'the matching side $\overline{DE}$', r'the length of $\overline{EF}$')
it = item('D', 2); n_ = nums(it['q']); k_ = n_[3] / max(n_[:3])
ok('skill D2: sides 9, 12 and 18, and a longest side of 24', n_ == [9, 12, 18, 24] and forms_triangle(*n_[:3]) and k_ == F(4, 3), n_)
typed('skill D2', it['accept'], k_ * min(n_[:3]), ['12', '12.0'], ['15', '16', '6.75', '18']); printed('skill D2', it['exp'], k_, k_ * min(n_[:3])); has('skill D2', it['q'], 'longest side', 'shortest side')
it = item('D', 3); n_ = nums(it['q']); sl_ = side_labels('f_d3')
ok('skill D3: the labels of the figure', sl_ == ['9', '6', 'x', '20'] and n_ == [20] and it.get('fig') == 'f_d3', (sl_, n_))
top_, low_, base_ = F(sl_[0]), F(sl_[1]), F(sl_[3]); xv = base_ * top_ / (top_ + low_)
ok('skill D3: x = 12', xv == 12 and B.D3['x'] == xv, xv); FOUND['skill D3'] = {'x': xv}; typed('skill D3', it['accept'], xv, ['12', '12.0'], ['30', '13.3', '13.33', '8', '14']); printed('skill D3', it['exp'], top_ + low_, xv)
has('skill D3', it['q'], 'In the figure below', 'parallel to the side of length'); has('skill D3', it['exp'], r'$9 + 6 = 15$', r'$x = \dfrac{9}{15} \cdot 20 = 12$')
read_figure('f_d3', env={'x': xv}); cut_figure('f_d3')
it = item('D', 4); n_ = nums(it['q']); k_ = n_[1] / n_[0]
ok('skill D4: perimeters 24 and 60, and a side of 7', n_ == [24, 60, 7] and k_ == F('2.5'), n_); typed('skill D4', it['accept'], k_ * n_[2], ['17.5', '35/2', '17.50'], ['2.8', '43', '17', '18']); ok('skill D4: the key lists the decimal and the fraction', it['accept'] == ['17.5', '35/2'], it['accept'])
printed('skill D4', it['exp'], k_, k_ * n_[2]); ok('skill D4: a side of 7 fits in a triangle with a perimeter of 24', n_[2] < n_[0] / 2)
# E. area, the triangle inequality and scale
it = item('E', 1); n_ = nums(it['q'])
ok('skill E1: base 15 and height 8', n_ == [15, 8], n_); typed('skill E1', it['accept'], tri_area(*n_), ['60', '60.0'], ['120', '23', '17']); printed('skill E1', it['exp'], tri_area(*n_))
it = item('E', 2); n_ = nums(it['q'])
ok('skill E2: area 52 and base 13', n_ == [52, 13], n_); typed('skill E2', it['accept'], 2 * n_[0] / n_[1], ['8', '8.0'], ['4', '2', '338']); printed('skill E2', it['exp'], 2 * n_[0] / n_[1])
it = item('E', 3); n_ = nums(it['q']); w_ = whole_thirds(*n_)
ok('skill E3: sides 6 and 14', n_ == [6, 14] and w_[0] == 9, (n_, w_[:2])); typed('skill E3', it['accept'], w_[0], ['9', '9.0'], ['8', '19', '20', '7']); printed('skill E3', it['exp'], 14 - 6, w_[0])
has('skill E3', it['q'], 'smallest whole-number length')
it = item('E', 4); n_ = nums(it['q'])
ok('skill E4: scale factor 5 and area 7', n_ == [5, 7], n_); typed('skill E4', it['accept'], n_[0] ** 2 * n_[1], ['175', '175.0'], ['35', '245', '25']); printed('skill E4', it['exp'], n_[0] ** 2 * n_[1]); has('skill E4', it['exp'], r'$5^2 \cdot 7 = 25 \cdot 7 = 175$')
has('skill E4', it['q'], 'the smaller triangle has an area of')


def check_skill_fg():
    # F. triangles with the same height
    it = item('F', 1); n_ = nums(it['q']); k = n_[1] / n_[0]
    ok('skill F1: pieces 5 and 15, and an area of 14 on the piece of 5', n_ == [5, 15, 5, 14] and k == 3, n_); typed('skill F1', it['accept'], k * n_[3], ['42', '42.0'], ['14', '56', '126', '4.67']); printed('skill F1', it['exp'], k, k * n_[3])
    ok('skill F1: the same answer from the shared height', tri_area(n_[1], 2 * n_[3] / n_[0]) == k * n_[3]); has('skill F1', it['q'], 'A segment from the opposite vertex to that point makes two triangles', 'The area of the other triangle is')
    it = item('F', 2); n_ = nums(it['q']); fr = n_[0] / (n_[0] + n_[1])
    ok('skill F2: pieces 8 and 12, and a whole area of 90', n_ == [8, 12, 90, 8] and fr == F(2, 5), n_); typed('skill F2', it['accept'], fr * n_[2], ['36', '36.0'], ['60', '54', '45']); printed('skill F2', it['exp'], fr, fr * n_[2])
    has('skill F2', it['exp'], r'$\dfrac{8}{8 + 12} = \dfrac{2}{5}$', r'$\dfrac{2}{5} \cdot 90 = 36$'); has('skill F2', it['q'], 'the area of the whole triangle is', 'The area of the one on the piece of')
    it = item('F', 3); n_ = nums(it['q'])
    ok('skill F3: one of two equal triangles has an area of 19.5', n_ == [F('19.5')], n_); typed('skill F3', it['accept'], 2 * n_[0], ['39', '39.0'], ['19.5', '9.75', '78']); printed('skill F3', it['exp'], 2 * n_[0])
    has('skill F3', it['q'], 'to the midpoint of the opposite side', 'The area of the whole triangle is')
    it = item('F', 4); n_ = nums(it['q']); k = n_[1] / n_[0]
    ok('skill F4: bases 9 and 36, and an area of 11 on the shorter base', n_ == [9, 36, 11] and k == 4, n_); typed('skill F4', it['accept'], k * n_[2], ['44', '44.0'], ['176', '2.75', '11']); printed('skill F4', it['exp'], k, k * n_[2])
    has('skill F4', it['q'], 'Two triangles have the same height', 'the triangle with the shorter base has an area of', 'The area of the other triangle is')
    # G. the height to the hypotenuse
    it = item('G', 1); n_ = nums(it['q']); hh = hyp_height(*n_)
    ok('skill G1: pieces 2 and 32', n_ == [2, 32] and hh[0] == 8, (n_, hh)); typed('skill G1', it['accept'], hh[0], ['8', '8.0'], ['64', '17', '34']); printed('skill G1', it['exp'], n_[0] * n_[1], hh[0])
    has('skill G1', it['q'], 'splits the hypotenuse into pieces of', 'The length of the height is')
    it = item('G', 2); n_ = nums(it['q']); hv = height_from_legs(*n_)
    ok('skill G2: legs 45 and 60', n_ == [45, 60] and hyp(*n_) == 75 and hv == 36, (n_, hv)); typed('skill G2', it['accept'], hv, ['36', '36.0'], ['75', '52.5', '2700']); printed('skill G2', it['exp'], hyp(*n_), hv)
    ok('skill G2: the triple times 15', triples(it['exp']) == [(3, 4, 5)] and sorted(n_ + [hyp(*n_)]) == [15 * v for v in (3, 4, 5)] and nums(it['exp']) == [75, 15], nums(it['exp']))
    has('skill G2', it['q'], 'A right triangle has legs of', 'the height to its hypotenuse'); has('skill G2', it['exp'], r'$\dfrac{45 \cdot 60}{75} = 36$')
    it = item('G', 3); n_ = nums(it['q']); o = other_piece(n_[0], n_[1])
    ok('skill G3: a height of 12 and a piece of 6', n_ == [12, 6] and o == 24 and hyp_height(6, o)[0] == 12, (n_, o)); typed('skill G3', it['accept'], o, ['24', '24.0'], ['72', '2', '144', '18']); printed('skill G3', it['exp'], n_[0] ** 2, o)
    has('skill G3', it['q'], 'The height to the hypotenuse of a right triangle is', 'one piece is', 'The length of the other piece is')
    it = item('G', 4); n_ = nums(it['q']); hh = hyp_height(*n_)
    ok('skill G4: pieces 7 and 21', n_ == [7, 21] and hh[3] == 28 and hh[1] == 14 and hh[1] < hh[2], (n_, hh)); typed('skill G4', it['accept'], hh[1], ['14', '14.0'], ['12.12', '12.1', '24.25', '196', '28']); printed('skill G4', it['exp'], hh[3], n_[0] * hh[3], hh[1])
    has('skill G4', it['q'], 'The length of the shorter leg is'); has('skill G4', it['exp'], 'The shorter leg is next to the shorter piece', r'$7 \cdot 28 = 196$', r'$\sqrt{196} = 14$')


check_skill_fg()

# ───────────────────────── 6. ACT-Style Practice ─────────────────────────
def given(q):
    """The first sentence of a solution, which lists what is given."""
    return q['sol'][:q['sol'].index('<br>')]


q = G[0]; d_ = degs(q['stem'])
ok('practice 1: angles 62 and 73', d_ == [62, 73] and degs(given(q)) == d_, d_)
mc('practice 1', q['options'], q['correct'], 180 - sum(d_), others={'D': sum(d_), 'C': 180 - d_[1], 'A': 90 - d_[0]}); printed('practice 1', q['sol'], sum(d_), 180 - sum(d_))
q = G[1]; n_ = nums(q['stem'])
ok('practice 2: legs 15 and 20', n_ == [15, 20] and nums(given(q)) == n_, n_)
mc('practice 2', q['options'], q['correct'], hyp(*n_), others={'B': leg(n_[1], n_[0]), 'A': n_[1] - n_[0], 'C': F(sum(n_), 2)}); printed('practice 2', q['sol'], hyp(*n_)); says('practice 2', q['sol'], r'$\sqrt{15^2 + 20^2} = \sqrt{225 + 400} = \sqrt{625} = 25$')
ok('practice 2: the triple times 5', triples(q['sol']) == [(3, 4, 5)] and sorted(n_ + [hyp(*n_)]) == [5 * v for v in (3, 4, 5)])
cut_ = values_in(q['sol'][q['sol'].index('A shortcut:'):])
ok('practice 2: the shortcut writes 15 and 20 as 5 times 3 and 5 times 4', cut_ == [15, 20, 5 * 3, 5 * 4, 5] and nums(q['sol'][q['sol'].index('A shortcut:'):]) == [15, 20, 5], cut_)
has('practice 2', q['sol'], r'$15$ and $20$ are $5 \cdot 3$ and $5 \cdot 4$'); printed('practice 2 trap', q['trap'], leg(20, 15)); has('practice 2 trap', q['trap'], r'$\sqrt{20^2 - 15^2} = \sqrt{175}$')
q = G[2]; al_ = angle_labels('p3')
ok('practice 3: the figure is labeled 118 degrees and x degrees', al_ == ['118°', 'x°'] and degs(given(q)) == [118], al_)
gv_ = lab(al_[0]); xv = 180 - gv_; FOUND['practice 3'] = {'x': xv}
mc('practice 3', q['options'], q['correct'], xv, others={'B': gv_, 'D': 360 - gv_, 'C': gv_ + 90}); printed('practice 3', q['sol'], xv); has('practice 3', q['sol'], r'$x = 180 - 118 = 62$', 'same-side interior angles, so they add to')
read_figure('p3', env={'x': xv}); ma_ = marked_angles('p3')
ok('practice 3: the marked angles are between the lines, at different lines and on the same side of the transversal (same-side interior angles)',
   len(ma_) == 2 and all(m_[2] for m_ in ma_) and {m_[1] for m_ in ma_} == {'l', 'm'} and len({m_[3] for m_ in ma_}) == 1, ma_)
has('practice 3 trap', q['trap'], r'Choice D subtracts from $360^\circ$', r'choice C adds $90^\circ$ to $118^\circ$')
q = G[3]; n_ = nums(q['stem'])
ok('practice 4: a hypotenuse of 12 in a 45-45-90 triangle', n_ == [12] and tri_names(q['stem']) == [(45, 45, 90)], n_)
mc('practice 4', q['options'], q['correct'], n_[0] / SQ2, others={'D': n_[0] * SQ2, 'A': n_[0] / 2, 'B': n_[0] / SQ3}); printed('practice 4', q['sol'], n_[0] / SQ2); approx('practice 4', n_[0] / SQ2, '8.5', 1, q['sol'])
has('practice 4', q['sol'], r'$\dfrac{12}{\sqrt{2}} = \dfrac{12\sqrt{2}}{2} = 6\sqrt{2}$', r'the hypotenuse is a leg times $\sqrt{2}$, so each leg is the hypotenuse divided by $\sqrt{2}$')
has('practice 4 trap', q['trap'], r'so divide by $\sqrt{2}$. Choice D multiplies by $\sqrt{2}$', r'Choice B divides by $\sqrt{3}$')
q = G[4]; sl_ = side_labels('p5')
ok('practice 5: the labels of the figure', sl_ == ['6', '9', '10', 'x'], sl_)
sL_, sB_, lL_ = F(sl_[0]), F(sl_[1]), F(sl_[2]); k_ = lL_ / sL_; xv = k_ * sB_
ok('practice 5: scale factor 5/3 and x = 15', (k_, xv) == (F(5, 3), 15) and nums(given(q)) == [sL_, lL_, sB_] and B.P5['x'] == xv, (k_, xv, nums(given(q)))); FOUND['practice 5'] = {'x': xv}
mc('practice 5', q['options'], q['correct'], xv, others={'A': sB_ + (lL_ - sL_), 'C': sB_ + lL_, 'D': sB_ * lL_}); printed('practice 5', q['sol'], k_, xv)
ok('practice 5 trap: 10 is 4 more than 6', nums(q['trap']) == [lL_ - sL_, sB_, lL_, lL_ - sL_, sL_, sB_, lL_], nums(q['trap']))
read_figure('p5', env={'x': xv}); f_ = FG['p5']
marks_ = {}
for a_ in f_['arcs']:
    marks_.setdefault(tuple(a_['at']), []).append(angle_at(a_['at'], a_['a'], a_['b']))
one_ = [v[0] for v in marks_.values() if len(v) == 1]; two_ = [v[0] for v in marks_.values() if len(v) == 2]
ok('practice 5: angles with one arc are equal, angles with two arcs are equal, and the two kinds differ', len(one_) == len(two_) == 2 and abs(one_[0] - one_[1]) < ANGLE_TOL and abs(two_[0] - two_[1]) < ANGLE_TOL
   and abs(one_[0] - two_[0]) > 5, (one_, two_))
sd_ = f_['sides']
for l_, want_ in zip(sd_, ('two', 'between', 'two', 'between')):
    ends_ = [tuple(l_['a']), tuple(l_['b'])]
    kind_ = 'between' if all(e in marks_ for e in ends_) else ('two' if any(len(marks_.get(e, [])) == 1 for e in ends_) else 'one')
    ok('practice 5: the side labeled %s is %s' % (l_['t'], 'between the marked angles' if want_ == 'between' else 'across from the angle with two arcs'), kind_ == want_, kind_)
has('practice 5', q['sol'], 'each is across from the angle with two arcs', 'each lies between the two marked angles')
q = G[5]; n_ = nums(q['stem']); h_ = leg(n_[0], n_[1] / 2)
ok('practice 6: sides 13, 13 and base 24', n_ == [13, 24] and h_ == 5 and forms_triangle(13, 13, 24), n_)
mc('practice 6', q['options'], q['correct'], tri_area(n_[1], h_), others={'D': tri_area(n_[1], n_[0]), 'C': n_[1] * h_, 'B': tri_area(n_[1] / 2, n_[0])}); printed('practice 6', q['sol'], n_[1] / 2, h_, tri_area(n_[1], h_))
has('practice 6 trap', q['trap'], r'$\dfrac{1}{2} \cdot 24 \cdot 13$', r'$\dfrac{1}{2} \cdot 12 \cdot 13$')
q = G[6]; n_ = nums(q['stem']); sd1_ = n_[0] / 3
ok('practice 7: an equilateral triangle with a perimeter of 30', n_ == [30] and sd1_ == 10, n_)
mc('practice 7', q['options'], q['correct'], leg(sd1_, sd1_ / 2), others={'A': sd1_ / 2, 'B': sd1_ / 2 * SQ2, 'D': sd1_}); printed('practice 7', q['sol'], sd1_, sd1_ / 2, leg(sd1_, sd1_ / 2)); approx('practice 7', leg(sd1_, sd1_ / 2), '8.7', 1, q['sol'])
q = G[7]; sl_ = side_labels('p8')
ok('practice 8: the labels of the figure are the givens of the solution', sl_ == ['12', '15', '6'] and nums(given(q)) == [F(v) for v in sl_], (sl_, nums(given(q))))
ab_, cd_, ae_ = (F(v) for v in sl_); k_ = cd_ / ab_; ed_ = k_ * ae_
ok('practice 8: scale factor 1.25, ED = 7.5 and AD = 13.5', (k_, ed_, ae_ + ed_) == (F('1.25'), F('7.5'), F('13.5')) and B.P8['ed'] == ed_, (k_, ed_))
mc('practice 8', q['options'], q['correct'], ae_ + ed_, others={'A': ed_, 'B': ae_ + (cd_ - ab_), 'C': ae_ + ae_ / k_}); printed('practice 8', q['sol'], k_, ed_, ae_ + ed_)
printed('practice 8 trap', q['trap'], cd_ - ab_, ae_ + ae_ / k_); has('practice 8 trap', q['trap'], r'$15 - 12 = 3$', r'$6 + 0.8 \cdot 6$'); ok('practice 8 trap: 0.8 is the scale factor upside down', 1 / k_ == F('0.8'))
sc_ = read_figure('p8'); L_ = letters_of('p8'); f_ = FG['p8']
ok('practice 8: AB is drawn parallel to CD, and E is where AD and BC cross', parallel(L_['A'], L_['B'], L_['C'], L_['D']) and between(L_['A'], L_['D'], L_['E']) and between(L_['B'], L_['C'], L_['E']))
ok('practice 8: the drawn lengths of ED and AD are 7.5 and 13.5', near(drawn('p8', L_['E'], L_['D'], sc_), ed_) and near(drawn('p8', L_['A'], L_['D'], sc_), ae_ + ed_), drawn('p8', L_['A'], L_['D'], sc_))
ok('practice 8: each label is on its own segment', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(L_['A'], L_['B']), (L_['C'], L_['D']), (L_['E'], L_['A'])])
has('practice 8', q['stem'], r'$\overline{AB}$ is parallel to $\overline{CD}$', r'$\overline{AD}$ and $\overline{BC}$ cross at $E$', r'the length of $\overline{AD}$'); has('practice 8', q['sol'], r'$\triangle ABE \sim \triangle DCE$')
q = G[8]; n_ = nums(q['stem']); ov_ = [F(o.strip('$')) for o in q['options']]
ok('practice 9: sides 5 and 12', n_ == [5, 12] and nums(given(q)) == n_, n_)
ok('practice 9: only the keyed choice can be the third side', [forms_triangle(5, 12, v) for v in ov_] == [k == q['correct'] for k in range(4)], ov_)
mc('practice 9', q['options'], q['correct'], 13, others={'B': 12 - 5, 'D': 12 + 5}); ok('practice 9: choice A repeats the shorter given side, which is less than the difference', ov_[0] == n_[0] < 12 - 5); printed('practice 9', q['sol'], 12 - 5, 12 + 5)
has('practice 9', q['sol'], r'only $13$ is between $7$ and $17$')
q = G[9]; n_ = nums(q['stem']); k_ = sp.sqrt(sp.Rational(n_[1], n_[0]))
ok('practice 10: areas 32 and 72, and a side of 12', n_ == [32, 72, 12] and k_ == R(3, 2) and nums(given(q)) == n_, (n_, k_))
mc('practice 10', q['options'], q['correct'], k_ * n_[2], others={'C': n_[2] * n_[1] / n_[0], 'A': n_[2] / k_, 'D': n_[2] + (n_[1] - n_[0])}); printed('practice 10', q['sol'], n_[1] / n_[0], k_, k_ * n_[2])
ok('practice 10 trap: the ratio 2.25 and the difference 40', nums(q['trap']) == [n_[1] / n_[0], n_[1] - n_[0]], nums(q['trap']))


def check_practice_11_12():
    q = G[10]; n_ = nums(q['stem']); k = n_[1] / n_[0]; h = 2 * n_[2] / n_[0]
    ok('practice 11: pieces 4 and 10, and an area of 18', n_ == [4, 10, 18] and nums(given(q)) == n_ + [n_[0]] and k == F('2.5'), (n_, nums(given(q))))
    other = tri_area(n_[1], h); whole = tri_area(n_[0] + n_[1], h)
    ok('practice 11: from the shared height, the other triangle has an area of 45 and the whole triangle 63', (other, whole) == (45, 63), (other, whole))
    mc('practice 11', q['options'], q['correct'], whole, others={'B': other, 'D': k ** 2 * n_[2], 'A': n_[2] + n_[2] / k}); printed('practice 11', q['sol'], k, k * n_[2], whole)
    has('practice 11', q['stem'], r'point $D$ is on side $\overline{BC}$', r'The length of $\overline{BD}$ is $4$ inches, the length of $\overline{DC}$ is $10$ inches', r'the area of $\triangle ABD$ is $18$ square inches', r'of $\triangle ABC$?')
    has('practice 11', q['sol'], r'$\dfrac{10}{4} = 2.5$', r'the area of $\triangle ADC$ is $2.5 \cdot 18 = 45$', r'$18 + 45 = 63$')
    has('practice 11 trap', q['trap'], r'Choice B stops at the area of $\triangle ADC$', r'Choice D squares the ratio of the bases, $2.5^2 \cdot 18$', r'Choice A turns the ratio upside down: $18 + 0.4 \cdot 18$')
    ok('practice 11 trap: 0.4 is the ratio upside down', 1 / k == F('0.4'))
    q = G[11]; sl_ = side_labels('p12')
    ok('practice 12: the pieces 4 and 12 on the figure are the givens of the solution', sl_ == ['4', '12'] and nums(given(q)) == [4, 12] and nums(q['stem']) == [] and q.get('fig') == 'p12' and (B.P12['d'], B.P12['e']) == (4, 12), (sl_, nums(given(q))))
    d, e = F(sl_[0]), F(sl_[1]); hh = hyp_height(d, e)
    ok('practice 12: the height is 4 root 3, the legs are 8 and 8 root 3, and the hypotenuse is 16', same(hh[0], 4 * SQ3) and hh[1] == 8 and same(hh[2], 8 * SQ3) and hh[3] == 16, hh)
    mc('practice 12', q['options'], q['correct'], hh[0], others={'D': d * e, 'B': hh[1], 'C': hh[2]}); printed('practice 12', q['sol'], d * e, hh[0]); approx('practice 12', hh[0], '6.9', 1, q['sol'])
    has('practice 12', q['stem'], r'$\angle ACB$ is a right angle', r'$\overline{CD}$ is perpendicular to $\overline{AB}$', r'What is the length of $\overline{CD}$?')
    has('practice 12', q['sol'], r'the square of the height is the product of the two pieces, $4 \cdot 12 = 48$', r'$\sqrt{48} = 4\sqrt{3}$')
    has('practice 12 trap', q['trap'], r'Choice D stops at $48$', r'Choices B and C are the two legs: $\sqrt{4 \cdot 16} = 8$ and $\sqrt{12 \cdot 16} = 8\sqrt{3}$')
    sc = read_figure('p12'); a, b, c, dd = height_figure('p12')
    ok('practice 12: the figure has two labels', len(FG['p12']['sides']) == 2)
    ok('practice 12: the drawn height CD is 4 root 3, and the drawn legs are 8 and 8 root 3', near(drawn('p12', c, dd, sc), 4 * math.sqrt(3)) and near(drawn('p12', a, c, sc), 8) and near(drawn('p12', c, b, sc), 8 * math.sqrt(3)))


check_practice_11_12()

# ───────────────────────── 7. Challenge ─────────────────────────
q = C[0]; al_ = angle_labels('c1')
ok('challenge 1: the figure is labeled 41 degrees, x degrees and 104 degrees', al_ == ['41°', 'x°', '104°'] and degs(given(q)) == [41, 104], al_)
tp_, bd_ = lab(al_[0]), lab(al_[2]); xv = bd_ - tp_; FOUND['challenge 1'] = {'x': xv}
ok('challenge 1: the data list holds the same x', B.C1['x'] == xv)
mc('challenge 1', q['options'], q['correct'], xv, others={'A': tp_, 'C': 180 - bd_, 'D': tp_ + bd_}); printed('challenge 1', q['sol'], xv); has('challenge 1', q['sol'], r'$104^\circ - 41^\circ = 63^\circ$', r'so $x = 63$', 'alternate interior angles')
read_figure('c1', env={'x': xv}); yl_, ym_ = lines_figure('c1'); f_ = FG['c1']
p_, q_, r3_ = f_['segs'][2]['a'], f_['segs'][2]['b'], f_['segs'][3]['b']
ok('challenge 1: the bend is between the lines, and each segment starts on a line', p_[1] == yl_ and r3_[1] == ym_ and ym_ < q_[1] < yl_ and f_['segs'][3]['a'] == q_)
ok('challenge 1: the angle at the bend is the sum of the angles at the lines', abs(angle_at(q_, p_, r3_) - (angle_at(p_, [p_[0] + 1, p_[1]], q_) + angle_at(r3_, [r3_[0] + 1, r3_[1]], q_))) < ANGLE_TOL)
ok('challenge 1: the two marked angles at the lines open the same way, so the bend angle is their sum',
   f_['arcs'][0]['a'][0] > p_[0] and f_['arcs'][1]['a'][0] > r3_[0] and q_[0] > p_[0] and q_[0] > r3_[0])
has('challenge 1 trap', q['trap'], r'Choice C subtracts the bend angle from $180^\circ$', r'choice D adds $41^\circ$ to $104^\circ$')
q = C[1]; d_ = degs(q['stem']); ab_ = tex_val(stem_tex(q['stem'], -2))
ok('challenge 2: angles 45 and 30, and AB = 6 root 2, in the text and on the figure', d_ == [45, 30] and same(ab_, 6 * SQ2) and angle_labels('c2') == ['45°', '30°'] and side_labels('c2') == ['6√2']
   and same(lab(side_labels('c2')[0]), ab_), (d_, ab_))
bdv_ = ab_ / SQ2; ac_ = bdv_ + bdv_ * SQ3
ok('challenge 2: BD = AD = 6 and DC = 6 root 3', bdv_ == 6 and same(ac_, 6 + 6 * SQ3))
mc('challenge 2', q['options'], q['correct'], ac_, others={'B': bdv_ + bdv_ * SQ2, 'D': bdv_ + 2 * bdv_, 'A': 2 * bdv_}); printed('challenge 2', q['sol'], bdv_, bdv_ * SQ3, ac_)
has('challenge 2', q['sol'], r'a hypotenuse of $6\sqrt{2}$ on the left', r'Its hypotenuse is a leg times $\sqrt{2}$, so each leg is $6$', r'The long leg, along the base, is $6\sqrt{3}$', r'is across from the $30^\circ$ angle, so it is the short leg'); approx('challenge 2', ac_, '16.4', 1, q['sol'])
sc_ = read_figure('c2'); L_ = letters_of('c2'); f_ = FG['c2']
ok('challenge 2: BD is drawn perpendicular to AC, with D on AC', between(L_['A'], L_['C'], L_['D']) and abs(angle_at(L_['D'], L_['B'], L_['C']) - 90) < ANGLE_TOL and f_['rights'][0]['at'] == L_['D'])
ok('challenge 2: the marked angles are at A and C, and the label is on AB', f_['arcs'][0]['at'] == L_['A'] and f_['arcs'][1]['at'] == L_['C'] and (f_['sides'][0]['a'], f_['sides'][0]['b']) == (L_['A'], L_['B']))
ok('challenge 2: the drawn lengths of BD, DC and AC', near(drawn('c2', L_['B'], L_['D'], sc_), 6) and near(drawn('c2', L_['D'], L_['C'], sc_), 6 * SQ3) and near(drawn('c2', L_['A'], L_['C'], sc_), ac_), drawn('c2', L_['A'], L_['C'], sc_))
has('challenge 2', q['stem'], r'$\overline{BD}$ is perpendicular to $\overline{AC}$', r'the length of $\overline{AC}$'); has('challenge 2 trap', q['trap'], r'the hypotenuse of the right triangle, $12$')
q = C[2]; n_ = nums(q['stem']); sols_ = [v for v in sp.solve(XS ** 2 + (XS + n_[0]) ** 2 - n_[1] ** 2, XS)]
ok('challenge 3: legs that differ by 7 and a hypotenuse of 13 give legs 5 and 12', n_ == [7, 13] and sols_ == [5], (n_, sols_))
lo_ = sols_[0]; hi_ = lo_ + n_[0]; FOUND['challenge 3'] = {'x': lo_}
mc('challenge 3', q['options'], q['correct'], tri_area(lo_, hi_), others={'C': lo_ * hi_, 'B': tri_area(lo_, n_[1]), 'D': tri_area(hi_, n_[1])}); printed('challenge 3', q['sol'], lo_, hi_, tri_area(lo_, hi_), n_[1] ** 2)
ok('challenge 3: the triple', triples(q['sol']) == [(5, 12, 13)] and (lo_, hi_, n_[1]) == (5, 12, 13)); has('challenge 3', q['sol'], r'legs of $x$ and $x + 7$, and a hypotenuse of $13$', r'The legs are $5$ and $12$'); has('challenge 3', q['sol'], r'$x^2 + (x + 7)^2 = 169$ holds for $x = 5$, because $25 + 144 = 169$', r'$12 - 5 = 7$')
has('challenge 3 trap', q['trap'], r'$\dfrac{1}{2} \cdot 5 \cdot 13$ and $\dfrac{1}{2} \cdot 12 \cdot 13$')
q = C[3]; sl_ = side_labels('c4')
ok('challenge 4: the labels of the figure are the givens of the solution', sl_ == ['12', '6', '5'] and nums(given(q)) == [F(v) for v in sl_], (sl_, nums(given(q))))
ae_, ec_, de_ = (F(v) for v in sl_); adv_ = hyp(ae_, de_); k_ = (ae_ + ec_) / ae_; abv_ = k_ * adv_
ok('challenge 4: AD = 13, scale factor 1.5, AB = 19.5', (adv_, k_, abv_) == (13, F('1.5'), F('19.5')), (adv_, k_, abv_))
mc('challenge 4', q['options'], q['correct'], abv_, others={'C': adv_, 'B': k_ * de_, 'A': abv_ - adv_}); printed('challenge 4', q['sol'], adv_, ae_ + ec_, k_, abv_); has('challenge 4', q['sol'], r'Its legs are $12$ and $5$'); printed('challenge 4 trap', q['trap'], k_ * de_, abv_ - adv_)
has('challenge 4 trap', q['trap'], r'$1.5 \cdot 5$', r'$19.5 - 13$')
sc_ = read_figure('c4'); L_ = letters_of('c4'); f_ = FG['c4']
ok('challenge 4: D is on AB and E is on AC, and DE and BC are drawn perpendicular to AC', between(L_['A'], L_['B'], L_['D']) and between(L_['A'], L_['C'], L_['E'])
   and abs(angle_at(L_['E'], L_['A'], L_['D']) - 90) < ANGLE_TOL and abs(angle_at(L_['C'], L_['A'], L_['B']) - 90) < ANGLE_TOL and {tuple(r_['at']) for r_ in f_['rights']} == {tuple(L_['E']), tuple(L_['C'])})
ok('challenge 4: each label is on its own segment', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(L_['A'], L_['E']), (L_['E'], L_['C']), (L_['E'], L_['D'])])
ok('challenge 4: the drawn lengths of AD, BC and AB', near(drawn('c4', L_['A'], L_['D'], sc_), adv_) and near(drawn('c4', L_['B'], L_['C'], sc_), k_ * de_) and near(drawn('c4', L_['A'], L_['B'], sc_), abv_), drawn('c4', L_['A'], L_['B'], sc_))
has('challenge 4', q['stem'], r'$\overline{DE}$ and $\overline{BC}$ are each perpendicular to $\overline{AC}$', r'the length of $\overline{AB}$'); has('challenge 4', q['sol'], r'$\triangle ADE \sim \triangle ABC$')
q = C[4]; n_ = nums(q['stem']); k_ = (n_[0] + n_[1]) / n_[0]; whole_ = k_ ** 2 * n_[2]
ok('challenge 5: AD = 8, DB = 2 and a small area of 32', n_ == [8, 2, 32] and (k_, whole_) == (F(5, 4), 50) and nums(given(q)) == n_, (n_, k_, whole_))
mc('challenge 5', q['options'], q['correct'], whole_ - n_[2], others={'D': whole_, 'C': k_ * n_[2], 'A': n_[1] / n_[0] * n_[2]}); printed('challenge 5', q['sol'], n_[0] + n_[1], k_, k_ ** 2, whole_, whole_ - n_[2])
has('challenge 5', q['stem'], r'$\overline{DE}$ is parallel to $\overline{BC}$', r'quadrilateral $DBCE$'); has('challenge 5 trap', q['trap'], r'Choice A takes $\dfrac{2}{8}$ of the small area')
q = C[5]; n_ = nums(q['stem']); w_ = whole_thirds(*n_)
ok('challenge 6: sides 9 and 14', n_ == [9, 14] and (w_[0], w_[-1]) == (6, 22), (n_, w_[0], w_[-1]))
mc('challenge 6', q['options'], q['correct'], sum(n_) + w_[-1], others={'D': sum(n_) + w_[-1] + 1, 'A': w_[-1], 'B': sum(n_) + w_[0]}); printed('challenge 6', q['sol'], sum(n_), w_[-1], sum(n_) + w_[-1])
ok('challenge 6 trap: a third side of 23, and a least third side of 6', nums(q['trap']) == [sum(n_), w_[0]] and not forms_triangle(9, 14, 23), nums(q['trap'])); has('challenge 6', q['stem'], 'greatest possible perimeter')

# ───────────────────────── 8. Exit ticket ─────────────────────────
q = E[0]; d_ = degs(q['q'])
ok('exit 1: angles 39 and 87', d_ == [39, 87], d_)
mc('exit 1', q['opts'], q['correct'], 180 - sum(d_), others={'C': sum(d_), 'B': 180 - d_[1], 'D': 180 - d_[0]}); printed('exit 1', q['exp'], sum(d_), 180 - sum(d_))
ok('exit 1: the explanation names each of the other choices', degs(q['exp'])[-3:] == [sum(d_), 180 - d_[1], 180 - d_[0]], degs(q['exp']))
q = E[1]; n_ = nums(q['q'])
ok('exit 2: hypotenuse 30 and leg 24', n_ == [30, 24], n_)
mc('exit 2', q['opts'], q['correct'], leg(*n_), others={'C': hyp(*n_), 'A': n_[0] - n_[1], 'D': n_[0] + n_[1]}); printed('exit 2', q['exp'], leg(*n_), hyp(*n_)); has('exit 2', q['exp'], r'$\sqrt{30^2 - 24^2} = \sqrt{324} = 18$')
ok('exit 2: the triple times 6', triples(q['exp']) == [(3, 4, 5)] and sorted(n_ + [leg(*n_)]) == [6 * v for v in (3, 4, 5)]); has('exit 2', q['exp'], r'The value $6\sqrt{41}$ adds the squares', r'$6$ and $54$ subtract and add the sides')
q = E[2]; n_ = nums(q['q']); k_ = n_[0] / n_[2]
ok('exit 3: a 24-foot shadow, and a 5-foot post with an 8-foot shadow', n_ == [24, 5, 8] and k_ == 3, n_)
mc('exit 3', q['opts'], q['correct'], k_ * n_[1], others={'A': k_, 'B': n_[1] + n_[2], 'D': n_[0] * n_[2] / n_[1]}); printed('exit 3', q['exp'], k_, k_ * n_[1])
ok('exit 3: the explanation names each of the other choices', nums(q['exp']) == [k_, n_[1] + n_[2], n_[0] * n_[2] / n_[1]], nums(q['exp']))


# ───────────────────────── 8b. every number in every solution and explanation is accounted for ─────────────────────────
HALF = R(1, 2)
EXTRA = {                                                     # values that an explanation states beside its givens and its results, each worked out here
    'step 3': [F(80, 8), 80 ** 2 + 150 ** 2],                 # the multiple of the triple; the sum of the squares that the note warns about
    'step 4': [F('12.1'), 90 - 30],                           # 7 root 3 to one decimal place (checked above); the other acute angle
    'step 4 quick check': [SQ2],
    'step 7': [13 + 2],                                       # the count when both ends are included by mistake
    'step 8': [F('2.5') * 36],                                # the area times the scale factor, the mistake in the note
    'step 10': [F('11.2')],                                   # 5 root 5 to one decimal place (checked above)
    'skill G2': [F(45, 3)],                                   # the multiple of the triple
    'practice 12': [F('6.9')],                                # 4 root 3 to one decimal place (checked above)
    'skill B1': [F(12, 3)], 'skill B2': [F(15, 5)],           # the multiple of the triple
    'skill C1': [SQ2], 'skill C4': [SQ2, F('11.3')],
    'practice 1': [90], 'practice 3': [360, 90],              # the totals that the notes name for choices A, D and C
    'practice 4': [SQ2, SQ3, F('8.5')],
    'practice 5': [10 - 6], 'practice 6': [HALF], 'practice 7': [F('8.7')], 'practice 10': [72 - 32],
    'challenge 2': [SQ2, F('16.4')], 'challenge 3': [HALF], 'challenge 5': [F(2, 8)], 'challenge 6': [14 - 9 + 1],
}
# the sentence that lists the givens of a solution uses only numbers from the question or from its figure
for lb_, q_, text_, fig_ in [('step %d' % k, s['prob'], s['sol'], s.get('fig')) for k, s in enumerate(S, 1)] + [('practice %d' % k, q['stem'], q['sol'], q.get('fig')) for k, q in enumerate(G, 1)] \
        + [('challenge %d' % k, q['stem'], q['sol'], q.get('fig')) for k, q in enumerate(C, 1)]:
    from_q_ = [sp.sympify(v) for v in values_in(q_) + fig_values(fig_)]
    gv_list_ = values_in(text_[:text_.index('<br>')])
    ok('%s: the solution lists at least one given' % lb_, len(gv_list_) >= 1 or lb_ in ('step 1', 'step 5'), text_[:80])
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
# Rule 1: the eight angles made by a transversal
read_figure('r_par'); f_ = FG['r_par']; ma_ = marked_angles('r_par')
ok('figure r_par: four angles of 65 degrees and four of 115 degrees', sorted(angle_labels('r_par')) == ['115°'] * 4 + ['65°'] * 4 and B.PAR['deg'] == 65, angle_labels('r_par'))
ok('figure r_par: four labeled angles at each crossing, and each set fills the full turn', [m_[1] for m_ in ma_] == ['l'] * 4 + ['m'] * 4
   and all(abs(sum(angle_at(c_['at'], c_['a'], c_['b']) for c_ in f_['arcs'][k:k + 4]) - 360) < 4 * ANGLE_TOL for k in (0, 4)))
ok('figure r_par: the same angle sits in the same position at both crossings', [c_['t'] for c_ in f_['arcs'][:4]] == [c_['t'] for c_ in f_['arcs'][4:]])
ok('figure r_par: the transversal is named t', f_['texts'][2]['t'] == 't' and f_['texts'][2]['at'] == f_['segs'][2]['b'])
# Rule 2: a triangle with one side extended
read_figure('r_tri'); f_ = FG['r_tri']
a_, b_ = f_['segs'][0]['a'], f_['segs'][0]['b']; c_ = f_['segs'][1]['b']; d_ = f_['segs'][2]['b']
ok('figure r_tri: the labels are 50, 70, 60 and 120 degrees', angle_labels('r_tri') == ['50°', '70°', '60°', '120°'] and [B.TRI[k] for k in 'ABC'] == [50, 70, 60], angle_labels('r_tri'))
ok('figure r_tri: the base is extended past the 60 degree angle', between(b_, d_, c_) and f_['segs'][1]['a'] == a_ and f_['segs'][2]['a'] == b_)
ok('figure r_tri: the interior angles are at the three vertices, and the exterior angle is between the extension and the far side',
   [c2_['at'] for c2_ in f_['arcs']] == [a_, b_, c_, c_] and (f_['arcs'][3]['a'], f_['arcs'][3]['b']) == (d_, a_))
ok('figure r_tri: the drawn interior angles add to 180 degrees', abs(angle_at(a_, b_, c_) + angle_at(b_, a_, c_) + angle_at(c_, a_, b_) - 180) < 3 * ANGLE_TOL)
# Rule 3: a square on each side of a 3-4-5 triangle
read_figure('r_pyth'); f_ = FG['r_pyth']
tiles_ = [p_['pts'] for p_ in f_['polys'] if p_['cls'] == 'tile']; tri_ = [p_['pts'] for p_ in f_['polys'] if p_['cls'] == 'shade'][0]


def is_square(p):
    return len(p) == 4 and all(near(dist(p[i], p[(i + 1) % 4]), dist(p[0], p[1])) and abs(angle_at(p[i], p[i - 1], p[(i + 1) % 4]) - 90) < ANGLE_TOL for i in range(4))


ok('figure r_pyth: three squares with sides 3, 4 and 5', len(tiles_) == 3 and all(is_square(p_) for p_ in tiles_) and [round(dist(p_[0], p_[1]), 3) for p_ in tiles_] == [3, 4, 5], [dist(p_[0], p_[1]) for p_ in tiles_])
ok('figure r_pyth: each square stands on a side of the triangle', all(p_[0] in tri_ and p_[1] in tri_ for p_ in tiles_) and len(tri_) == 3)
ok('figure r_pyth: the triangle has a right angle between the sides of 3 and 4', abs(angle_at(tri_[0], tri_[1], tri_[2]) - 90) < ANGLE_TOL and f_['rights'][0]['at'] == tri_[0])
tx_ = [re.fullmatch(r'(\d+)² = (\d+)', t_['t']) for t_ in f_['texts']]
ok('figure r_pyth: each square is labeled with its side squared and its area', all(tx_) and [(int(m_.group(1)), int(m_.group(2))) for m_ in tx_] == [(3, 9), (4, 16), (5, 25)]
   and all(int(m_.group(1)) ** 2 == int(m_.group(2)) for m_ in tx_))
for t_, p_ in zip(f_['texts'], tiles_):
    ok('figure r_pyth: the label %s is at the middle of its square' % t_['t'], near(t_['at'][0], sum(v[0] for v in p_) / 4, 0.01) and near(t_['at'][1], sum(v[1] for v in p_) / 4, 0.01))
ok('figure r_pyth: the caption adds the two small areas', f_['note'] == '9 + 16 = 25' and 9 + 16 == 25 and (B.PYTH['a'], B.PYTH['b'], B.PYTH['c']) == (3, 4, 5))
# Rule 4: the two special right triangles
read_figure('r_special', env={'x': 1}, groups=[[0, 1, 2], [3, 4, 5]]); f_ = FG['r_special']
ok('figure r_special: the labels', side_labels('r_special') == ['x', 'x', 'x√2', 'x', 'x√3', '2x'] and angle_labels('r_special') == ['45°', '45°', '30°', '60°'], (side_labels('r_special'), angle_labels('r_special')))
sd_ = f_['sides']; ar_ = f_['arcs']
ok('figure r_special: in the 30-60-90 triangle, x is across from the 30 degree angle and x root 3 is across from the 60 degree angle',
   ar_[2]['at'] not in (sd_[3]['a'], sd_[3]['b']) and ar_[3]['at'] not in (sd_[4]['a'], sd_[4]['b']) and ar_[2]['at'] in (sd_[4]['a'], sd_[4]['b']) and ar_[3]['at'] in (sd_[3]['a'], sd_[3]['b']))
ok('figure r_special: each hypotenuse is across from its right angle', f_['rights'][0]['at'] not in (sd_[2]['a'], sd_[2]['b']) and f_['rights'][1]['at'] not in (sd_[5]['a'], sd_[5]['b']))
dash_ = [g_ for g_ in f_['segs'] if g_.get('cls') == 'dash']
ok('figure r_special: the dashed lines complete a square and an equilateral triangle', len(dash_) == 4 and near(dist(dash_[0]['a'], dash_[0]['b']), dist(dash_[1]['a'], dash_[1]['b']))
   and near(dist(dash_[0]['a'], dash_[0]['b']), dist(sd_[0]['a'], sd_[0]['b'])) and near(dist(dash_[3]['a'], dash_[3]['b']), 2 * dist(dash_[2]['a'], dash_[2]['b']))
   and near(dist(dash_[3]['a'], dash_[3]['b']), dist(sd_[5]['a'], sd_[5]['b'])))
# Rule 5: two similar triangles, and a triangle cut by a parallel segment
read_figure('r_sim'); L_ = letters_of('r_sim'); f_ = FG['r_sim']
ok('figure r_sim: each label is on its own side', [(l_['a'], l_['b']) for l_ in f_['sides']] == [(L_[p_], L_[q_]) for p_, q_ in ('AB', 'BC', 'AC', 'DE', 'EF', 'DF')])
ok('figure r_sim: matching angles are drawn equal', all(abs(angle_at(L_[p_[0]], L_[p_[1]], L_[p_[2]]) - angle_at(L_[q_[0]], L_[q_[1]], L_[q_[2]])) < ANGLE_TOL for p_, q_ in (('ABC', 'DEF'), ('BAC', 'EDF'), ('CAB', 'FDE'))))
ok('figure r_sim: the numbers of the figure', B.SIM['small'] == (4, 6, 8) and B.SIM['k'] == 1.5)
read_figure('r_cut', env={'x': 8}); cut_figure('r_cut')
# Rule 6: a height outside the triangle
sc_ = read_figure('r_area'); b0_, b1_, t_, ft_ = outside_figure('r_area')
ok('figure r_area: both slanted sides are longer than the height of 6, as the note says', drawn('r_area', b0_, t_, sc_) > 6.5 and drawn('r_area', b1_, t_, sc_) > 6.5 and near(drawn('r_area', t_, ft_, sc_), 6),
   (drawn('r_area', b0_, t_, sc_), drawn('r_area', b1_, t_, sc_)))
has('rule 6 note', r6, r'both slanted sides are longer than the height of $6$')
# Rule 8: a triangle with sides twice as long, cut into four copies
f_ = FG['r_scale']; sm_, bg_ = f_['polys'][0]['pts'], f_['polys'][1]['pts']


def poly_area(p):
    return abs(sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p)))) / 2


ok('figure r_scale: each side of the large triangle is twice the matching side of the small one', all(near(dist(bg_[i], bg_[(i + 1) % 3]), 2 * dist(sm_[i], sm_[(i + 1) % 3])) for i in range(3)))
ok('figure r_scale: the large triangle has four times the area', near(poly_area(bg_), 4 * poly_area(sm_)))
mids_ = [[(bg_[i][0] + bg_[(i + 1) % 3][0]) / 2, (bg_[i][1] + bg_[(i + 1) % 3][1]) / 2] for i in range(3)]
thin_ = [g_ for g_ in f_['segs'] if g_.get('cls') == 'thin']
ok('figure r_scale: the thin lines join the midpoints of the sides, which cuts the large triangle into four copies of the small one',
   len(thin_) == 3 and all(any(dist(e_, m_) < 0.002 for m_ in mids_) for g_ in thin_ for e_ in (g_['a'], g_['b'])) and len({(tuple(g_['a']), tuple(g_['b'])) for g_ in thin_}) == 3)
ok('figure r_scale: the pieces are numbered 1 to 4', [t_['t'] for t_ in f_['texts']] == ['1', '1', '2', '3', '4'])
ok('figure r_scale: the caption', f_['note'] == 'Twice the side lengths, four times the area')

# ───────────────────────── 10. every figure: layout, and alt text that matches the labels ─────────────────────────
FIG_ENV = {'r_special': None, 's1': None}
OVERLAP_OK = {}
LINES_OK = {}
for name, f in FG.items():
    check_geo_figure(name, f, overlap_ok=OVERLAP_OK.get(name, ()))
    check_lines_clear_of_text(name, f, skip=LINES_OK.get(name, ()))
    labels_ = [l_['t'] for l_ in f.get('sides', [])] + [c_['t'] for c_ in f.get('arcs', []) if c_.get('t')] + ([t_['t'] for t_ in f.get('texts', [])] + [f.get('note', '')] if name == 'r_pyth' else [])
    in_labels = set(re.findall(r'\d+(?:\.\d+)?', ' '.join(labels_))); in_alt = set(re.findall(r'\d+(?:\.\d+)?', f['alt']))
    if name != 'r_scale':
        ok('figure %s: every number on the figure is in its alt text' % name, in_labels <= in_alt, in_labels - in_alt)
    ok('figure %s: every number in the alt text is on the figure' % name, in_alt <= (in_labels | ({'4'} if name == 'r_scale' else set())), in_alt - in_labels)
    for p_ in f.get('pts', []):
        ok('figure %s: the alt text names the point %s' % (name, p_['t']), re.search(r'\b[A-Z]*%s[A-Z]*\b' % p_['t'], f['alt']) is not None)
ok('26 figures', len(FG) == 26, len(FG))
ok('figures with a question: the figure named in the data is the figure used', [s.get('fig') for s in S] == ['s1', 's2', 's3', 's4', 's5', 's6', None, None, 's9', 's10']
   and [q.get('fig') for q in G] == [None, None, 'p3', None, 'p5', None, None, 'p8', None, None, None, 'p12'] and [q.get('fig') for q in C] == ['c1', 'c2', None, 'c4', None, None]
   and [(si, ii) for si, sec in enumerate(FL) for ii, it in enumerate(sec['items']) if it.get('fig')] == [(3, 2)])
ok('rules page figures, in order', re.findall(r'data-fig="(\w+)"', RU) == ['r_par', 'r_tri', 'r_pyth', 'r_special', 'r_sim', 'r_cut', 'r_area', 'r_scale', 'r_same', 'r_alt'])

# every triple that the sheet names is a Pythagorean triple
n_triples_ = 0
for label, text_ in [('rules', RU)] + [('step %d' % (k + 1), ' '.join(s[key] for key in ('rule', 'say', 'prob', 'sol', 'trap')) + s['micro']['q'] + s['micro']['exp']) for k, s in enumerate(S)] \
        + [('skill', ' '.join(it['q'] + ' ' + it['exp'] for sec in FL for it in sec['items']))] + [('practice and challenge', ' '.join(q['stem'] + q['sol'] + q['trap'] for q in G + C))] \
        + [('exit', ' '.join(q['q'] + q['exp'] for q in E))]:
    for t_ in triples(text_):
        ok('%s: %d-%d-%d is a Pythagorean triple' % ((label,) + t_), is_triple(t_), t_)
        n_triples_ += 1

# every special right triangle is named by its angles, 45-45-90 or 30-60-90
everything_ = RU + ' '.join(' '.join(s[key] for key in ('rule', 'say', 'prob', 'sol', 'trap')) + s['micro']['q'] + s['micro']['exp'] for s in S) \
    + ' '.join(it['q'] + ' ' + it['exp'] for sec in FL for it in sec['items']) + ' '.join(q['stem'] + q['sol'] + q['trap'] for q in G + C) + ' '.join(q['q'] + q['exp'] for q in E)
named_ = tri_names(everything_)
ok('special right triangles are named 45-45-90 or 30-60-90 (%d times)' % len(named_), len(named_) >= 20 and set(named_) == {(45, 45, 90), (30, 60, 90)}, set(named_))
ok('each name and each triple is one formula, so no hyphen sits between two formulas', '$-$' not in everything_ and len(re.findall(r'\\text\{-\}', everything_)) == 2 * (len(named_) + n_triples_))

# ───────────────────────── 11. equations, formulas left to reading ─────────────────────────
# Every equation with a letter must hold for the value that this script found on its own for that letter (FOUND, filled in above).
KNOWN = {label: [env] for label, env in FOUND.items()}
KNOWN['rule 3'] = [dict(zip('abc', t_)) for t_ in tr_all[:1]]            # the theorem and its two rearrangements, with the 3-4-5 triangle of the figure
ok('the theorem in the formula box is checked with the triangle of the figure', KNOWN['rule 3'] == [{'a': B.PYTH['a'], 'b': B.PYTH['b'], 'c': B.PYTH['c']}] and is_triple(tr_all[0]))
ok('each place that uses a letter has a recomputed value', sorted(FOUND) == sorted(['rule 1 ex D', 'rule 1 ex E', 'rule 2 ex E', 'rule 5', 'rule 5 ex C', 'rule 5 ex D', 'rule 6', 'rule 10', 'rule 10 ex A', 'step 10 rule', 'step 1 sol', 'step 2 sol', 'step 3 rule',
   'step 4 sol', 'step 5 sol', 'step 6 rule', 'skill A2', 'skill A3', 'skill C3', 'skill D3', 'practice 3', 'practice 5', 'challenge 1', 'challenge 3']), sorted(FOUND))
EXPECTED_LEFT = [
    ('step 2 trap', 'x = 180 - 52 = 128'),                                  # the mistake shown on purpose: its arithmetic is checked, and x is 116
]
EXPECTED_SKIPPED = []
left_ = settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, {})
if '--lists' in sys.argv:
    print('LEFT'); [print('   ', x_) for x_ in left_]
    print('SKIPPED'); [print('   ', x_) for x_ in SKIPPED]

EXPECT = dict(rules=10, starred=6, mistakes=10, keys=('BDACBACDCBCA', 'BCADBC', 'ABC'), skill_typed=27, skill_mc=1,
              shared_formulas=(r'45^\circ\text{-}45^\circ\text{-}90^\circ', r'30^\circ\text{-}60^\circ\text{-}90^\circ'))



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
ok('12 practice questions, 6 challenge questions, 3 exit questions, 7 Skill Practice sections of 4', (len(G), len(C), len(E)) == (12, 6, 3) and [len(sec['items']) for sec in FL] == [4] * 7)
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
        bare = re.sub(r'\b[A-Z]{2,4}\b', ' ', bare)                         # AB, ABC, DBCE: the name of a segment, an angle, a triangle or a quadrilateral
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
ok('%d questions on the sheet' % len(setups), len(setups) == len(S) * 2 + 28 + 12 + 6 + 3, len(setups))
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
