#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Statistics and Data.

Usage:
    python3 verify_act_statistics_data.py        (add -v to list every equality that was recomputed)

It imports build_act_statistics_data.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy;
  2. every mean, median, mode, range, total, missing value and prediction that the sheet states, against a value that
     this script finds on its own from the data printed in the question (it reads the numbers out of the text, puts
     them in order, adds and counts);
  3. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  4. every typed answer, through a Python copy of the sheet's grader;
  5. the frequency tables, the stem-and-leaf plot and the 13 graphs: each bar, dot, sector and point is read back from
     the drawing against the scale labels a student would use, and compared with the data in the text; each line of
     best fit is refitted by least squares from the plotted points;
  6. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from collections import Counter
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_statistics_data as B

LETTER_NAMES = 'abcknxy'                                    # letters that stand for numbers on this sheet
NAME_SIDES = [r'Q_1', r'Q_3']                               # the two quartiles are named and given a number; each is recomputed below
NOTATION = []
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
# ───────────────────────── 2. statistics from a list: the tools ─────────────────────────
def mean(v):
    v = [F(str(x_)) for x_ in v]
    return sum(v) / len(v)


def median(v):
    s_ = sorted(F(str(x_)) for x_ in v); n_ = len(s_)
    return s_[n_ // 2] if n_ % 2 else (s_[n_ // 2 - 1] + s_[n_ // 2]) / 2


def modes(v):
    c_ = Counter(v); top = max(c_.values())
    return sorted(x_ for x_ in c_ if c_[x_] == top)


def spread(v):
    """The standard deviation of the list (population form), as a decimal. The sheet only compares these."""
    mu = float(mean(v))
    return math.sqrt(sum((float(x_) - mu) ** 2 for x_ in v) / len(v))


def expand(counts):
    """{value: frequency} as the full list of data values, in order."""
    return [F(v) for v, c_ in sorted(counts.items()) for _ in range(c_)]


def combined(*groups):
    """The mean of several groups together; each group is (count, mean)."""
    return sum(F(str(n_)) * F(str(m_)) for n_, m_ in groups) / sum(F(str(n_)) for n_, _ in groups)


def fit(pts):
    """The least-squares line through the points: slope and intercept, as exact fractions."""
    n_ = len(pts); sx = sum(F(p[0]) for p in pts); sy = sum(F(p[1]) for p in pts)
    sxx = sum(F(p[0]) ** 2 for p in pts); sxy = sum(F(p[0]) * F(p[1]) for p in pts)
    m_ = (n_ * sxy - sx * sy) / (n_ * sxx - sx ** 2)
    return m_, (sy - m_ * sx) / n_


def fmt(v):
    """A number as the sheet prints it: 1{,}600, 8.5, -3."""
    v = v if isinstance(v, F) else F(str(v))
    if v.denominator == 1:
        s_ = str(abs(v.numerator)); s_ = s_ if len(s_) < 4 else s_[:-3] + '{,}' + s_[-3:]
    else:
        s_ = ('%.6f' % float(abs(v))).rstrip('0')
        assert F(s_) == abs(v), v
    return ('-' if v < 0 else '') + s_


def listing(v, last=', '):
    """$3$, $7$, $8$ (or "... and $8$" with last=' and ')."""
    parts = ['$%s$' % fmt(x_) for x_ in v]
    return ', '.join(parts[:-1]) + last + parts[-1]


def plus(v):
    return ' + '.join(fmt(x_) for x_ in v)


def mean_line(d):
    return r'$\dfrac{%s}{%d} = \dfrac{%s}{%d} = %s$' % (plus(d), len(d), fmt(sum(d)), len(d), fmt(mean(d)))


def products(values, freqs, split=True):
    """0(3) + 1(6) + ... written out, then the products, then the total, the way the sheet prints a frequency sum."""
    head = ' + '.join('%s(%s)' % (fmt(v), fmt(c_)) for v, c_ in zip(values, freqs))
    prods = [v * c_ for v, c_ in zip(values, freqs)]
    return '$%s$ $= %s = %s$' % (head, plus(prods), fmt(sum(prods))) if split else '$%s = %s$' % (head, fmt(sum(prods)))


def says(label, text, *phrases):
    """The text prints each phrase. A long line that the sheet prints in two or three pieces for a phone is read as one."""
    raw = re.sub(r'</?span[^>]*>', '', text); one = joined(raw)
    for p in phrases:
        ok('%s: prints %s' % (label, p), p in raw or p in one, p)


def sets_in(text):
    """The data sets written with braces, such as \\{8, 9, 11, 12\\}, as lists of numbers."""
    return [[F(x_) for x_ in body.split(',')] for body in re.findall(r'\\\{([\d., ]+)\\\}', text)]


def parse_table(html):
    rows = re.findall(r'<tr>(.*?)</tr>', html, flags=re.S)
    return [[' '.join(re.sub(r'<[^>]+>|\$|&nbsp;', ' ', c_).split()) for c_ in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r_, flags=re.S)] for r_ in rows]


def first_table(html):
    return parse_table(html[html.index('<table'):html.index('</table>') + 8])


def line_of(text):
    """The line of best fit printed in a question, y = mx + b, as (m, b)."""
    m_ = re.search(r'\$y = (-?[\d.]*)x \+ ([\d.]+)\$', re.sub(r'</?span[^>]*>', '', text))
    return F(m_.group(1) if m_.group(1) not in ('', '-') else m_.group(1) + '1'), F(m_.group(2))


def line_tex(m_, b_):
    return 'y = %sx + %s' % (fmt(m_), fmt(b_))


# ───────────────────────── 3. reading a graph back from its drawing ─────────────────────────
def near(a, b, tol=0.11):
    return abs(a - b) <= tol


def read_bar(name, f, data):
    """Each bar is read against the scale labels, the way a student reads it, and compared with the data."""
    scale = sorted((t_['at'][1], int(t_['t'])) for t_ in f['texts'] if t_.get('anc') == 'end')
    cats = [t_ for t_ in f['texts'] if t_.get('anc') != 'end']
    (y0, v0), (y1, v1) = scale[0], scale[-1]
    ok('%s: the scale runs from 0 to %d in steps of %d' % (name, data['top'], data['step']), [v for _, v in scale] == list(range(0, data['top'] + 1, data['step'])) and v0 == 0, scale)
    ok('%s: the scale labels are evenly spaced' % name, all(near(y_, y0 + (y1 - y0) * v / v1) for y_, v in scale), scale)
    grid = [p for p in f['polys'] if p['cls'] == 'grid']; bars = [p for p in f['polys'] if p['cls'] == 'bar']
    ok('%s: one grid line at each scale label above 0, drawn before the bars' % name,
       len(grid) == len(scale) - 1 and all(near((g['pts'][0][1] + g['pts'][2][1]) / 2, y_) for g, (y_, v) in zip(grid, scale[1:])) and f['polys'][:len(grid)] == grid, len(grid))
    ok('%s: the categories are %s' % (name, data['cats']), [t_['t'] for t_ in cats] == data['cats'], [t_['t'] for t_ in cats])
    vals = [(b_['pts'][2][1] - y0) / (y1 - y0) * v1 for b_ in bars]
    ok('%s: the bars stand for %s' % (name, data['vals']), len(bars) == len(data['vals']) and all(abs(a_ - b_) < data['step'] * 0.02 for a_, b_ in zip(vals, data['vals'])), vals)
    ok('%s: each bar starts at 0 and sits over its label' % name, all(near(b_['pts'][0][1], y0) and near(b_['pts'][1][1], y0) and near((b_['pts'][0][0] + b_['pts'][1][0]) / 2, t_['at'][0]) for b_, t_ in zip(bars, cats)))
    ok('%s: the bars have the same width and do not touch' % name, len({round(b_['pts'][1][0] - b_['pts'][0][0], 1) for b_ in bars}) == 1 and all(bars[k]['pts'][1][0] + 6 < bars[k + 1]['pts'][0][0] for k in range(len(bars) - 1)))
    ok('%s: two axes' % name, sum(g['cls'] == 'ax' for g in f['segs']) == 2 and len(f['segs']) == 2)
    ok('%s: the alt text gives each value' % name, all(str(v) in f['alt'] for v in data['vals']), f['alt'])
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return [round(v) if abs(v - round(v)) < data['step'] * 0.02 else v for v in vals]


def read_dots(name, f, rows, lo, hi):
    """Each dot is matched to the number under it; rows is [(label, {value: count})], top row first."""
    labels = [t_ for t_ in f['texts'] if t_.get('cls') == 'up']
    row_y = sorted({t_['at'][1] for t_ in labels}, reverse=True)                 # the height of each row of numbers, top row first
    ok('%s: %d number line(s)' % (name, len(rows)), len(row_y) == len(rows) == sum(g['cls'] == 'ax' for g in f['segs']), row_y)
    names_ = [t_['t'] for t_ in f['texts'] if t_.get('cls') == 'note']
    ok('%s: row labels' % name, names_ == [lab for lab, _ in rows if lab], names_)
    out = []
    for k, ((lab, counts), ry) in enumerate(zip(rows, row_y)):
        nums_ = sorted((t_['at'][0], int(t_['t'])) for t_ in labels if t_['at'][1] == ry)
        ok('%s row %d: the number line is labeled %d to %d' % (name, k + 1, lo, hi), [v for _, v in nums_] == list(range(lo, hi + 1)), nums_)
        ok('%s row %d: the numbers are evenly spaced' % (name, k + 1), all(near(x_, nums_[0][0] + (nums_[-1][0] - nums_[0][0]) * (v - lo) / (hi - lo), 0.16) for x_, v in nums_))
        axis_y = ry + 15
        ok('%s row %d: a tick at every number' % (name, k + 1), all(any(g['cls'] == 'thin' and near(g['a'][0], x_) and g['a'][1] < axis_y < g['b'][1] for g in f['segs']) for x_, _ in nums_))
        top_ = row_y[k - 1] if k else 10 ** 6                                    # the numbers of the row above
        mine = [d_ for d_ in f['dots'] if axis_y < d_[1] < top_]
        got = Counter()
        for d_ in mine:
            match = [v for x_, v in nums_ if near(x_, d_[0])]
            ok('%s row %d: the dot at x = %s sits over a number' % (name, k + 1, d_[0]), len(match) == 1, d_)
            got[match[0] if match else None] += 1
        want = {v: c_ for v, c_ in counts.items() if c_}
        ok('%s row %d: the dots show %s' % (name, k + 1, want), dict(got) == want, dict(got))
        for v, c_ in want.items():
            x_ = [x__ for x__, vv in nums_ if vv == v][0]
            ys = sorted(d_[1] for d_ in mine if near(d_[0], x_))
            ok('%s row %d: the %d dot(s) over %d are stacked from the line up' % (name, k + 1, c_, v), all(near(y_, axis_y + 9 + 10 * i) for i, y_ in enumerate(ys)), ys)
        out.append(expand(want))
    ok('%s: every dot belongs to a row' % name, sum(len(o_) for o_ in out) == len(f['dots']), len(f['dots']))
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return out


def clock(c_, p):
    """The direction from c to p in degrees, clockwise from straight up."""
    return (90 - math.degrees(math.atan2(p[1] - c_[1], p[0] - c_[0]))) % 360


def read_circle(name, f, data):
    """Sectors are read from the spokes; each label must sit inside its own sector."""
    c_ = f['circles'][0]; cen, r_ = c_['c'], c_['r']
    spokes = sorted(clock(cen, g['b']) for g in f['segs'])
    ok('%s: every spoke runs from the center to the rim' % name, all(g['a'] == cen and near(math.dist(g['b'], cen), r_, 0.2) and g['cls'] == 'thin' for g in f['segs']))
    pcts = [p for _, p in data['parts']]; cum = [sum(pcts[:k]) for k in range(len(pcts))]
    ok('%s: the percents add to 100' % name, sum(pcts) == 100, pcts)
    ok('%s: the sectors are %s percent of the circle, clockwise from the top' % (name, pcts), len(spokes) == len(pcts) and all(near(a_, 3.6 * b_, 0.25) for a_, b_ in zip(spokes, cum)), spokes)
    names_ = [t_ for t_ in f['texts'] if t_.get('cls') == 'note']; nums_ = [t_ for t_ in f['texts'] if t_.get('cls') == 'up']
    ok('%s: sector names %s' % (name, [n_ for n_, _ in data['parts']]), [t_['t'] for t_ in names_] == [n_ for n_, _ in data['parts']])
    ok('%s: sector percents' % name, [t_['t'] for t_ in nums_] == ['%d%%' % p for p in pcts], [t_['t'] for t_ in nums_])
    for k, (a_, b_) in enumerate(zip(names_, nums_)):
        ang = clock(cen, a_['at'])
        ok('%s: the label %s %s is inside its own sector' % (name, a_['t'], b_['t']), a_['at'] == b_['at'] and 3.6 * cum[k] + 8 < ang < 3.6 * (cum[k] + pcts[k]) - 8 and math.dist(a_['at'], cen) < r_ - 24, ang)
    ok('%s: the alt text gives each percent' % name, all('%s %d percent' % (n_, p) in f['alt'] for n_, p in data['parts']), f['alt'])
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return dict(data['parts'])


def read_scatter(name, f, data, xname, yname):
    """Each point is read against the tick labels; the drawn line must be the stated line, and the stated line must be
    the least-squares line of the plotted points."""
    xt = sorted((t_['at'][0], F(t_['t'])) for t_ in f['texts'] if t_.get('cls') == 'up' and t_.get('anc') != 'end')
    yt = sorted((t_['at'][1], F(t_['t'])) for t_ in f['texts'] if t_.get('cls') == 'up' and t_.get('anc') == 'end')
    VX = lambda px: float(xt[0][1]) + (px - xt[0][0]) / (xt[-1][0] - xt[0][0]) * float(xt[-1][1] - xt[0][1])
    VY = lambda py: float(yt[0][1]) + (py - yt[0][0]) / (yt[-1][0] - yt[0][0]) * float(yt[-1][1] - yt[0][1])
    ok('%s: tick labels are evenly spaced on both axes' % name, all(abs(VX(px) - float(v)) < 0.02 for px, v in xt) and all(abs(VY(py) - float(v)) < 0.08 for py, v in yt), (xt, yt))
    ok('%s: a tick mark at every label' % name, sum(g['cls'] == 'thin' for g in f['segs']) == len(xt) + len(yt))
    pts = [(VX(d_[0]), VY(d_[1])) for d_ in f['dots']]
    ok('%s: the plotted points are %s' % (name, data['pts']), len(pts) == len(data['pts']) and all(abs(p[0] - q[0]) < 0.02 and abs(p[1] - q[1]) < 0.08 for p, q in zip(pts, data['pts'])), [(round(a_, 2), round(b_, 2)) for a_, b_ in pts])
    ok('%s: every point is inside the labeled part of the axes' % name, all(xt[0][1] <= p[0] <= xt[-1][1] and yt[0][1] <= p[1] <= yt[-1][1] for p in data['pts']))
    ok('%s: no two points share an x-value' % name, len({p[0] for p in data['pts']}) == len(data['pts']))
    line = [g for g in f['segs'] if g['cls'] == 'ln2']
    ends = [(VX(g_[0]), VY(g_[1])) for g_ in (line[0]['a'], line[0]['b'])] if line else []
    ok('%s: the drawn line is y = %sx + %s' % (name, data['m'], data['b']), len(line) == 1 and all(abs(y_ - (data['m'] * x_ + data['b'])) < 0.1 for x_, y_ in ends), ends)
    ok('%s: the line runs past the first and last points and stays inside the picture' % name, bool(ends) and ends[0][0] < data['pts'][0][0] and ends[1][0] > data['pts'][-1][0])
    m_, b_ = fit(data['pts'])
    ok('%s: the stated line is the least-squares line of the plotted points' % name, (m_, b_) == (data['m'], data['b']), (m_, b_))
    names_ = [t_['t'] for t_ in f['texts'] if t_.get('cls') == 'note']
    ok('%s: axis names' % name, names_ == [xname, yname], names_)
    ok('%s: the alt text lists each point' % name, all('(%d, %d)' % p in f['alt'] for p in data['pts']) and ('rises' if data['m'] > 0 else 'falls') in f['alt'], f['alt'])
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return [(round(a_), round(b_)) for a_, b_ in pts]


def quartiles(v):
    """(Q1, median, Q3): each quartile is the median of one half of the ordered data, and with an odd number of values
    the middle value belongs to neither half. This is the method Rule 8 states."""
    s_ = sorted(F(str(x_)) for x_ in v); h_ = len(s_) // 2
    return median(s_[:h_]), median(s_), median(s_[len(s_) - h_:])


def read_box(name, f, data):
    """The five numbers of a box plot, read back from the drawing against the numbers printed under the number line."""
    labels = sorted((t_['at'][0], int(t_['t'])) for t_ in f['texts'] if t_.get('cls') == 'up')
    lo, hi = data['lo'], data['hi']
    ok('%s: the number line is labeled %d to %d by %d' % (name, lo, hi, data['label']), [v for _, v in labels] == list(range(lo, hi + 1, data['label'])), labels)
    x_lo, x_hi = labels[0][0], labels[-1][0]
    val = lambda x_: lo + (x_ - x_lo) * (hi - lo) / (x_hi - x_lo)
    ok('%s: the numbers are evenly spaced' % name, all(abs(val(x_) - v) < 0.05 * data['label'] for x_, v in labels))
    axis = [g for g in f['segs'] if g['cls'] == 'ax']
    ok('%s: one number line, under the box' % name, len(axis) == 1 and axis[0]['a'][1] == axis[0]['b'][1])
    ay = axis[0]['a'][1]
    ticks = sorted(g['a'][0] for g in f['segs'] if g['cls'] == 'thin' and g['a'][0] == g['b'][0] and g['a'][1] < ay < g['b'][1])
    want_ticks = list(range(lo, hi + 1, data['tick']))
    ok('%s: a tick every %d' % (name, data['tick']), len(ticks) == len(want_ticks) and all(abs(val(x_) - v) < 0.05 * data['tick'] for x_, v in zip(ticks, want_ticks)), ticks)
    boxes = [g for g in f['polys'] if g['cls'] == 'bar']
    ok('%s: one box' % name, len(boxes) == 1 and len(boxes[0]['pts']) == 4)
    bx = sorted({p_[0] for p_ in boxes[0]['pts']}); by = sorted({p_[1] for p_ in boxes[0]['pts']})
    ok('%s: the box is a rectangle above the number line' % name, len(bx) == 2 and len(by) == 2 and by[0] > ay + 8, (bx, by))
    lines = [g for g in f['segs'] if g['cls'] == 'ln']
    vert = [g for g in lines if g['a'][0] == g['b'][0]]; horiz = [g for g in lines if g['a'][1] == g['b'][1]]
    med = [g for g in vert if sorted([g['a'][1], g['b'][1]]) == by]
    caps = [g for g in vert if g not in med]
    ok('%s: one median line across the box, two whiskers and two end marks' % name, len(med) == 1 and len(horiz) == 2 and len(caps) == 2 and len(lines) == 5, len(lines))
    horiz.sort(key=lambda g: min(g['a'][0], g['b'][0]))
    left, right = [sorted([g['a'][0], g['b'][0]]) for g in horiz]
    ok('%s: each whisker starts at the box, at the middle of its height' % name, abs(left[1] - bx[0]) < 0.11 and abs(right[0] - bx[1]) < 0.11
       and all(abs(g['a'][1] - (by[0] + by[1]) / 2) < 0.11 for g in horiz))
    ok('%s: an end mark at the tip of each whisker' % name, sorted(g['a'][0] for g in caps) == [left[0], right[1]])
    got = [val(left[0]), val(bx[0]), val(med[0]['a'][0]), val(bx[1]), val(right[1])]
    ok('%s: the plot shows least %s, first quartile %s, median %s, third quartile %s, greatest %s' % ((name,) + tuple(data['five'])),
       all(abs(g_ - w_) < 0.02 * (hi - lo) / 10 for g_, w_ in zip(got, data['five'])) and list(data['five']) == sorted(data['five']), got)
    ok('%s: every one of the five numbers is at a tick' % name, all((v - lo) % data['tick'] == 0 for v in data['five']))
    mn_, q1_, md_, q3_, mx_ = data['five']
    ok('%s: the alt text gives the number line and the five numbers' % name, all(p_ in f['alt'] for p_ in ('a number line from %d to %d.' % (lo, hi), 'The left whisker starts at %d,' % mn_,
       'the box runs from %d to %d with a line at %d,' % (q1_, q3_, md_), 'the right whisker ends at %d' % mx_)), f['alt'])
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return tuple(F(v) for v in data['five'])


def position(n_):
    """Where the median sits in an ordered list of n values: one position, or two."""
    return [(n_ + 1) // 2] if n_ % 2 else [n_ // 2, n_ // 2 + 1]


# what happens to center and spread when every value is shifted or scaled (Rules 4 and 6), on several lists
for d in ([3, 5, 6, 8, 9, 10, 15], [10, 12, 14, 16, 18], [2, 6, 14, 18], [1, 1, 4, 9, 20, 31]):
    for k_ in (5, 12):
        up = [v + k_ for v in d]; times = [v * k_ for v in d]
        ok('adding %d to %s moves the mean and the median by %d and leaves the range and the standard deviation alone' % (k_, d, k_),
           mean(up) == mean(d) + k_ and median(up) == median(d) + k_ and max(up) - min(up) == max(d) - min(d) and abs(spread(up) - spread(d)) < 1e-9)
        ok('multiplying %s by %d multiplies the mean, the median, the range and the standard deviation by %d' % (d, k_, k_),
           mean(times) == k_ * mean(d) and median(times) == k_ * median(d) and max(times) - min(times) == k_ * (max(d) - min(d)) and abs(spread(times) - k_ * spread(d)) < 1e-9)
    mu = mean(d)
    ok('for %s a new value above the mean raises it, a value below lowers it, and a value equal to the mean leaves it' % d,
       mean(d + [mu + 7]) > mu and mean(d + [mu - 7]) < mu and mean(d + [mu]) == mu)
    ok('for %s the distances above and below the mean balance' % d, sum(v - mu for v in d if v > mu) == sum(mu - v for v in d if v < mu))

# ───────────────────────── 4. the rules page ─────────────────────────
t = example(1, 'A'); d = nums(t)[:5]
says('rule 1 ex A', t, 'The data are %s.' % listing(d, ' and '), 'The sum is $%s = %s$' % (plus(d), fmt(sum(d))), r'the mean is $\dfrac{%s}{%d} = %s$' % (fmt(sum(d)), len(d), fmt(mean(d))))
t = example(1, 'B'); d = nums(t)[:5]
says('rule 1 ex B', t, 'The data are %s.' % listing(d, ' and '), 'In order they are %s.' % listing(sorted(d)), 'The middle value is the third one, so the median is $%s$' % fmt(median(d)),
     r'The mean is $\dfrac{%s}{%d} = %s$, which is a different number' % (fmt(sum(d)), len(d), fmt(mean(d))))
ok('rule 1 ex B: the mean and the median differ', mean(d) != median(d) and len(d) == 5)
t = example(1, 'C'); d = nums(t)[:6]; s_ = sorted(d)
says('rule 1 ex C', t, 'The data are %s.' % listing(d, ' and '), 'In order they are %s.' % listing(s_), 'There are six values',
     r'the mean of the third and fourth: $\dfrac{%s + %s}{2} = %s$' % (fmt(s_[2]), fmt(s_[3]), fmt(median(d))))
ok('rule 1 ex C: the median is not one of the data values (the note says so)', median(d) not in d and 'does not have to be one of the data values, as Example C shows' in rule_text(1))
t = example(1, 'D'); n = nums(t); d = n[:8]; d2 = n[10:15]
ok('rule 1 ex D: the mode of the first list is 10, which appears three times', modes(d) == [10] and d.count(10) == 3 and len(n) == 17, (d, modes(d)))
ok('rule 1 ex D: the second list has two modes, 3 and 8', modes(d2) == [3, 8], (d2, modes(d2)))
says('rule 1 ex D', t, 'In the list %s, the value $10$ appears three times, more than any other value, so the mode is $10$' % listing(d), 'The list %s has two modes, $3$ and $8$' % listing(d2))
t = example(1, 'E'); d = nums(t)[:4]
says('rule 1 ex E', t, 'for four races are %s seconds' % listing(d, ' and '), 'The mean time is ' + mean_line(d))
says('rule 1 box', rule_text(1), r'the median is at position $\dfrac{n + 1}{2}$', 'A position such as $4.5$ means halfway between the $4$th and $5$th values')
ok('rule 1 box: the middle of n ordered values is at position (n + 1)/2', all(F(sum(position(n_)), len(position(n_))) == F(n_ + 1, 2) for n_ in range(1, 40)) and position(8) == [4, 5])

t = example(2, 'A'); n = nums(t)
says('rule 2 ex A', t, 'The mean of $%s$ numbers is $%s$' % (fmt(n[0]), fmt(n[1])), r'$%s \cdot %s = %s$' % (fmt(n[0]), fmt(n[1]), fmt(n[0] * n[1])))
t = example(2, 'B'); n = nums(t); d = n[:4]; mu = n[4]; fifth = 5 * mu - sum(d)
says('rule 2 ex B', t, 'five test scores are %s, and the mean of all five is $%s$' % (listing(d, ' and '), fmt(mu)), r'$5 \cdot %s = %s$' % (fmt(mu), fmt(5 * mu)),
     'The four known scores add to $%s$' % fmt(sum(d)), 'the fifth score is $%s - %s = %s$' % (fmt(5 * mu), fmt(sum(d)), fmt(fifth)))
ok('rule 2 ex B: with a fifth score of 89 the mean is 85', mean(d + [fifth]) == mu == 85 and fifth == 89)
t = example(2, 'C'); n = nums(t); need = n[3] * n[2] - n[0] * n[1]
says('rule 2 ex C', t, 'After $3$ quizzes, a student’s mean is $84$', r'$3 \cdot 84 = %s$' % fmt(n[0] * n[1]), 'For a mean of $86$ after $4$ quizzes', r'$4 \cdot 86 = %s$' % fmt(n[3] * n[2]),
     'The fourth quiz needs $%s - %s = %s$' % (fmt(n[3] * n[2]), fmt(n[0] * n[1]), fmt(need)))
ok('rule 2 ex C: three quizzes at a mean of 84 and a fourth of 92 give a mean of 86', n[:4] == [3, 84, 86, 4] and combined((3, 84), (1, need)) == 86 and need == 92)
t = example(2, 'D'); n = nums(t); total = n[0] * n[1]
says('rule 2 ex D', t, 'The mean of $6$ numbers is $15$, so their sum is $%s$' % fmt(total), 'One of the numbers, $25$, is removed', 'The other five add to $%s - %s = %s$' % (fmt(total), fmt(n[3]), fmt(total - n[3])),
     r'their mean is $\dfrac{%s}{5} = %s$' % (fmt(total - n[3]), fmt((total - n[3]) / 5)))
ok('rule 2 ex D: numbers read', n[:4] == [6, 15, 90, 25], n)
t = example(2, 'E'); n = nums(t); a_, b_, mu = n[0], n[1], n[2]; x_ = 3 * mu - a_ - b_
says('rule 2 ex E', t, 'The scores $%s$, $%s$ and $x$ have a mean of $%s$' % (fmt(a_), fmt(b_), fmt(mu)), 'The score $%s$ is $%s$ below the mean and $%s$ is $%s$ above it' % (fmt(a_), fmt(mu - a_), fmt(b_), fmt(b_ - mu)),
     'so $x$ must be $%s$ above the mean: $x = %s$' % (fmt(x_ - mu), fmt(x_)), 'Check: ' + mean_line([a_, b_, x_]))
ok('rule 2 ex E: the distances balance', (mu - a_) == (b_ - mu) + (x_ - mu) and mean([a_, b_, x_]) == mu)
says('rule 2 note', rule_text(2), 'A mean of $85$ on five tests does not say that any one score was $85$', 'the five scores add to $%s$' % fmt(5 * 85))

t = example(3, 'A'); n = nums(t); both = combined((n[0], n[1]), (n[2], n[3]))
says('rule 3 ex A', t, 'One class has $20$ students with a mean score of $80$', 'Another class has $30$ students with a mean score of $90$', r'$20 \cdot 80 = %s$' % fmt(n[0] * n[1]), r'$30 \cdot 90 = %s$' % fmt(n[2] * n[3]),
     r'the mean for all $%s$ students is $\dfrac{%s}{%s} = %s$' % (fmt(n[0] + n[2]), fmt(n[0] * n[1] + n[2] * n[3]), fmt(n[0] + n[2]), fmt(both)), 'It is closer to $90$ because more students are in that class')
ok('rule 3 ex A: the combined mean is closer to the mean of the larger class', n[2] > n[0] and abs(both - n[3]) < abs(both - n[1]) and both == 86)
tb = first_table(rule_text(3)); RT = B.RATINGS
ok('rule 3 table: ratings 1 to 5 with frequencies 2, 3, 5, 6, 4', tb == [['Rating', '1', '2', '3', '4', '5'], ['Frequency', '2', '3', '5', '6', '4']] and tb[0][1:] == [str(v) for v in RT['values']] and tb[1][1:] == [str(v) for v in RT['freqs']], tb)
ratings = expand(dict(zip(RT['values'], RT['freqs'])))
t = example(3, 'B')
says('rule 3 table note', rule_text(3), 'The table shows $%d$ ratings of a movie, from $1$ star to $5$ stars' % len(ratings))
says('rule 3 ex B', t, 'The sum of the $%d$ ratings is %s' % (len(ratings), products(RT['values'], RT['freqs'])), r'The mean rating is $\dfrac{%s}{%d} = %s$' % (fmt(sum(ratings)), len(ratings), fmt(mean(ratings))))
ok('rule 3 ex B: 20 ratings, sum 67, mean 3.35', (len(ratings), sum(ratings), mean(ratings)) == (20, 67, F('3.35')))
t = example(3, 'C'); w = [F(v) for v in re.findall(r'\$(\d+)\\%\$', t)]; sc = nums(t)[:3]; grade = sum(a_ * b_ for a_, b_ in zip(w, sc)) / 100
ok('rule 3 ex C: the weights 20, 30 and 50 percent add to 100 percent', w == [20, 30, 50] and sum(w) == 100, w)
says('rule 3 ex C', t, 'A student has $90$ on homework, $80$ on quizzes and $86$ on the final exam',
     'The grade is $0.2(%s) + 0.3(%s) + 0.5(%s)$ $= %s = %s$' % (fmt(sc[0]), fmt(sc[1]), fmt(sc[2]), plus([a_ * b_ / 100 for a_, b_ in zip(w, sc)]), fmt(grade)))
ok('rule 3 ex C: the grade is 85', grade == 85)
t = example(3, 'D'); n = nums(t); cost = n[0] * n[1] + n[2] * n[3]
says('rule 3 ex D', t, r'$3$ pounds of nuts that cost $\$4$ per pound and $2$ pounds of dried fruit that costs $\$9$ per pound', 'The mix costs $3(4) + 2(9) = %s$ dollars for $%s$ pounds' % (fmt(cost), fmt(n[0] + n[2])),
     r'which is $\dfrac{%s}{%s} = %s$ dollars per pound' % (fmt(cost), fmt(n[0] + n[2]), fmt(combined((n[0], n[1]), (n[2], n[3])))))
ok('rule 3 ex D: numbers read', n[:5] == [3, 4, 2, 9, 5] and combined((3, 4), (2, 9)) == 6, n)
t = example(3, 'E'); n = nums(t); rest = (n[0] * n[1] - n[2] * n[3]) / (n[0] - n[2])
says('rule 3 ex E', t, 'A class of $20$ students has a mean score of $74$, and the $12$ students in the morning group have a mean of $70$', r'$20 \cdot 74 = %s$' % fmt(n[0] * n[1]), r'$12 \cdot 70 = %s$' % fmt(n[2] * n[3]),
     'The other $%s$ students have a total of $%s - %s = %s$' % (fmt(n[0] - n[2]), fmt(n[0] * n[1]), fmt(n[2] * n[3]), fmt(n[0] * n[1] - n[2] * n[3])), r'so their mean is $\dfrac{%s}{%s} = %s$' % (fmt(n[0] * n[1] - n[2] * n[3]), fmt(n[0] - n[2]), fmt(rest)))
ok('rule 3 ex E: the two groups together give the class mean', combined((n[2], n[3]), (n[0] - n[2], rest)) == n[1] and rest == 80 and n[4] == n[0] - n[2])

t = example(4, 'A'); n = nums(t); d = n[:5]; new = n[7]; d2 = d + [new]; s_ = sorted(d2)
says('rule 4 ex A', t, 'The data %s have a mean of $%s$ and a median of $%s$' % (listing(d), fmt(mean(d)), fmt(median(d))), 'Add the value $%s$' % fmt(new),
     r'The new mean is $\dfrac{%s + %s}{%d} = %s$' % (fmt(sum(d)), fmt(new), len(d2), fmt(mean(d2))), r'the new median is $\dfrac{%s + %s}{2} = %s$' % (fmt(s_[2]), fmt(s_[3]), fmt(median(d2))),
     'The mean rose by $%s$, and the median rose by $%s$' % (fmt(mean(d2) - mean(d)), fmt(median(d2) - median(d))))
ok('rule 4 ex A: mean 14 to 19, median 14 to 15', (mean(d), mean(d2), median(d), median(d2)) == (14, 19, 14, 15) and new == 44)
t = example(4, 'B'); n = nums(t)
says('rule 4 ex B', t, 'Five scores have a mean of $80$, so their total is $%s$' % fmt(5 * n[0]), 'A sixth score of $92$ makes the total $%s$' % fmt(5 * n[0] + n[2]), r'the new mean is $\dfrac{%s}{6} = %s$' % (fmt(5 * n[0] + n[2]), fmt((5 * n[0] + n[2]) / 6)))
ok('rule 4 ex B: numbers read', n[:4] == [80, 400, 92, 492] and combined((5, 80), (1, 92)) == 82, n)
t = example(4, 'C'); n = nums(t)
says('rule 4 ex C', t, 'Seven values have a mean of $30$', 'If the value $30$ is added, the total becomes $%s + %s = %s$' % (fmt(7 * n[0]), fmt(n[1]), fmt(7 * n[0] + n[1])), r'the mean is $\dfrac{%s}{8} = %s$' % (fmt(7 * n[0] + n[1]), fmt((7 * n[0] + n[1]) / 8)))
ok('rule 4 ex C: a new value equal to the mean leaves the mean at 30', n[:2] == [30, 30] and combined((7, 30), (1, 30)) == 30)
t = example(4, 'D'); n = nums(t); total = 8 * n[0]; drop = n[2] - n[3]
says('rule 4 ex D', t, 'Eight numbers have a mean of $25$, so their total is $%s$' % fmt(total), 'One number, $41$, is replaced by $17$', 'The total drops by $%s$ to $%s$' % (fmt(drop), fmt(total - drop)),
     r'the new mean is $\dfrac{%s}{8} = %s$' % (fmt(total - drop), fmt((total - drop) / 8)), r'the mean drops by $\dfrac{%s}{8} = %s$' % (fmt(drop), fmt(drop / 8)))
ok('rule 4 ex D: numbers read, and the shortcut agrees', n[:4] == [25, 200, 41, 17] and n[0] - drop / 8 == (total - drop) / 8 == 22)
says('rule 4 ex E', example(4, 'E'), r'gets a raise of $\$500$ a year', r'each go up by $\$500$')

# Rule 5: the graphs
f = FG['r_bar']; cars = read_bar('r_bar', f, B.CARS); CA = dict(zip(B.CARS['cats'], cars))
t = example(5, 'A')
says('rule 5 ex A', t, 'The scale goes up by $%d$' % B.CARS['step'], 'the bar for Thursday ends halfway between $10$ and $12$, so it stands for $%d$' % CA['Thu'],
     'The total for the week is $%s = %s$ cars' % (plus(cars), fmt(sum(cars))), r'the mean is $\dfrac{%s}{%d} = %s$ cars per day' % (fmt(sum(cars)), len(cars), fmt(mean(cars))))
ok('rule 5 ex A: Thursday is 11, halfway between the grid lines for 10 and 12', CA['Thu'] == 11 and B.CARS['step'] == 2 and f['note'] == 'Cars sold each day')
t = example(5, 'B')
says('rule 5 ex B', t, 'Thursday’s sales were $%d - %d = %d$ more than Wednesday’s' % (CA['Thu'], CA['Wed'], CA['Thu'] - CA['Wed']), r'Friday’s sales were $\dfrac{%d}{%d} = \dfrac{1}{4}$ of the week’s total, which is $25\%%$' % (CA['Fri'], sum(cars)))
ok('rule 5 ex B: Friday is one fourth of the total', F(CA['Fri'], sum(cars)) == F(1, 4) == F(25, 100))
f = FG['r_dot']; pets = read_dots('r_dot', f, [(None, B.PETS)], 0, 5)[0]; PC = Counter(pets)
t = example(5, 'C')
says('rule 5 ex C', t, 'the number of pets in each of $%d$ households: $%s = %d$ dots' % (len(pets), plus([c_ for _, c_ in sorted(PC.items())]), len(pets)), 'The median is the $%d$th value' % position(len(pets))[0],
     'the first $%d$ values are $0$ and the next $%d$ values are $1$, so the median is $%s$' % (PC[0], PC[1], fmt(median(pets))), 'The mode is also $%s$, the tallest column' % fmt(modes(pets)[0]))
ok('rule 5 ex C: 15 households, median 1, mode 1', (len(pets), median(pets), modes(pets)) == (15, 1, [1]) and PC[0] < 8 <= PC[0] + PC[1] and f['note'] == 'Number of pets')
t = example(5, 'D'); vals_ = [v for v, _ in sorted(PC.items())]
says('rule 5 ex D', t, products(vals_, [PC[v] for v in vals_], split=False) + ' pets', r'The mean is $\dfrac{%s}{%d} = %s$ pets' % (fmt(sum(pets)), len(pets), fmt(mean(pets))))
ok('rule 5 ex D: 24 pets, mean 1.6', (sum(pets), mean(pets)) == (24, F('1.6')))
f = FG['r_circle']; school = read_circle('r_circle', f, B.SCHOOL); tot = B.SCHOOL['total']
t = example(5, 'E')
says('rule 5 ex E', t, 'how the $%d$ students at a school get there' % tot, r'The number who walk is $0.20 \cdot %d = %s$' % (tot, fmt(F(school['Walk'], 100) * tot)),
     'The bus sector is $%d - %d = %d$ percentage points larger than the car sector' % (school['Bus'], school['Car'], school['Bus'] - school['Car']), r'$0.15 \cdot %d = %s$ more students' % (tot, fmt(F(school['Bus'] - school['Car'], 100) * tot)))
ok('rule 5 ex E: 48 walk, 36 more take the bus than a car', F(school['Walk'], 100) * tot == 48 and F(school['Bus'], 100) * tot - F(school['Car'], 100) * tot == 36 and school['Walk'] == 20)
r5 = rule_text(5); tb = parse_table(r5[r5.index('<div class="tbl-wrap stem">'):r5.index('</table>') + 8])
tb = [tb[0]] + [[r_[0], r_[1].split()] for r_ in tb[1:]]
ok('stem-and-leaf plot: header Stem and Leaf, one row for each stem', tb[0] == ['Stem', 'Leaf'] and [int(r_[0]) for r_ in tb[1:]] == [s__ for s__, _ in B.STEMS] and [[int(v) for v in r_[1]] for r_ in tb[1:]] == [lv for _, lv in B.STEMS], tb)
ok('stem-and-leaf plot: the leaves of each stem are in order, and each is one digit', all(lv == sorted(lv) and all(0 <= v <= 9 for v in lv) for _, lv in B.STEMS) and [s__ for s__, _ in B.STEMS] == sorted(s__ for s__, _ in B.STEMS))
scores = [F(10 * int(r_[0]) + int(v)) for r_ in tb[1:] for v in r_[1]]; s_ = sorted(scores)
says('rule 5 stem note', r5, 'The stem-and-leaf plot shows $%d$ test scores, from $%s$ to $%s$' % (len(scores), fmt(min(scores)), fmt(max(scores))), 'so stem $6$ with leaf $4$ is the value $64$')
t = example(5, 'F')
says('rule 5 ex F', t, 'the median of the $%d$ scores is the mean of the $5$th and $6$th: $\\dfrac{%s + %s}{2} = %s$' % (len(scores), fmt(s_[4]), fmt(s_[5]), fmt(median(scores))), 'The mode is $%s$' % fmt(modes(scores)[0]),
     'the range is $%s - %s = %s$' % (fmt(max(scores)), fmt(min(scores)), fmt(max(scores) - min(scores))))
ok('rule 5 ex F: 10 scores in order, median 77, mode 75, range 29', scores == s_ and (len(scores), median(scores), modes(scores), max(scores) - min(scores)) == (10, 77, [75], 29) and position(10) == [5, 6] and scores[0] == 64)

t = example(6, 'A'); d = nums(t)[:5]
says('rule 6 ex A', t, 'The range of %s is $%s - %s = %s$' % (listing(d, ' and '), fmt(max(d)), fmt(min(d)), fmt(max(d) - min(d))))
f = FG['r_sd']; setA, setB = read_dots('r_sd', f, [('Set A', dict(Counter(B.SET_A))), ('Set B', dict(Counter(B.SET_B)))], 0, 12)
t = example(6, 'B')
says('rule 6 ex B', t, 'Set A and Set B above each have $%d$ values and a mean of $%s$' % (len(setA), fmt(mean(setA))), 'The range of Set A is $%s - %s = %s$' % (fmt(max(setA)), fmt(min(setA)), fmt(max(setA) - min(setA))),
     'the range of Set B is $%s - %s = %s$' % (fmt(max(setB)), fmt(min(setB)), fmt(max(setB) - min(setB))), 'so Set B has the greater standard deviation')
ok('rule 6 ex B: both sets have 7 values and a mean of 6, and Set B is more spread out', len(setA) == len(setB) == 7 and mean(setA) == mean(setB) == 6 and spread(setB) > spread(setA) and setA == sorted(F(v) for v in B.SET_A))
t = example(6, 'C'); ss = sets_in(t)
ok('rule 6 ex C: three sets, each with a mean of 10; the first has no spread and the third has the most', len(ss) == 3 and all(mean(x_) == 10 for x_ in ss) and spread(ss[0]) == 0 and spread(ss[2]) > spread(ss[1]) > 0, ss)
says('rule 6 ex C', t, 'Each of these data sets has a mean of $10$', 'The first has a standard deviation of $0$', 'The third has the greatest standard deviation, because its values are farthest from $10$')
t = example(6, 'D'); ss = sets_in(t)
ok('rule 6 ex D: adding 5 moves the mean from 10 to 15 and leaves the range at 16 and the standard deviation alone', len(ss) == 2 and ss[1] == [v + 5 for v in ss[0]] and (mean(ss[0]), mean(ss[1])) == (10, 15)
   and max(ss[0]) - min(ss[0]) == max(ss[1]) - min(ss[1]) == 16 and abs(spread(ss[0]) - spread(ss[1])) < 1e-9 and ss[0] == sets_in(example(6, 'C'))[2], ss)
says('rule 6 ex D', t, 'Add $5$ to every value', 'The mean goes from $10$ to $15$', 'The range is still $%s - %s = 16$' % (fmt(max(ss[1])), fmt(min(ss[1]))), 'the standard deviation does not change')
t = example(6, 'E'); ss = sets_in(t)
ok('rule 6 ex E: multiplying by 3 takes the range from 4 to 12 and triples the standard deviation', len(ss) == 2 and ss[1] == [v * 3 for v in ss[0]] and max(ss[0]) - min(ss[0]) == 4 and max(ss[1]) - min(ss[1]) == 12
   and abs(spread(ss[1]) - 3 * spread(ss[0])) < 1e-9 and ss[0] == sets_in(example(6, 'C'))[1], ss)
says('rule 6 ex E', t, 'Multiply every value in', 'by $3$ to get', 'The range goes from $4$ to $%s - %s = 12$, three times as large, and so does the standard deviation' % (fmt(max(ss[1])), fmt(min(ss[1]))))

f = FG['r_scatter']; ST = B.STUDY; study = read_scatter('r_scatter', f, ST, 'Hours of study', 'Test score'); line = lambda x__: ST['m'] * x__ + ST['b']
t = example(7, 'A')
says('rule 7 ex A', t, 'hours of study and test scores for $%d$ students, with the line of best fit $%s$' % (len(study), line_tex(ST['m'], ST['b'])), 'The points rise from left to right, so the association is positive')
ok('rule 7 ex A: the slope is positive', ST['m'] > 0 and line_of(t) == (ST['m'], ST['b']))
says('rule 7 ex B', example(7, 'B'), 'For a student who studies $6$ hours, the line predicts a score of $%s(6) + %s = %s$' % (fmt(ST['m']), fmt(ST['b']), fmt(line(6))))
says('rule 7 ex C', example(7, 'C'), 'The slope is $%s$' % fmt(ST['m']), 'a predicted score that is $%s$ points higher' % fmt(ST['m']), 'The $y$-intercept is $%s$' % fmt(ST['b']))
t = example(7, 'D')
says('rule 7 ex D', t, 'One student studied $5$ hours and scored $79$', 'The line predicts $%s(5) + %s = %s$' % (fmt(ST['m']), fmt(ST['b']), fmt(line(5))), 'the actual score is $79 - %s = %s$ points above the prediction' % (fmt(line(5)), fmt(79 - line(5))), 'That point is above the line')
ok('rule 7 ex D: (5, 79) is one of the plotted points, 3 above the line', (5, 79) in study and 79 - line(5) == 3)
t = example(7, 'E')
says('rule 7 ex E', t, 'For $x = 12$ hours the line gives $%s(12) + %s = %s$' % (fmt(ST['m']), fmt(ST['b']), fmt(line(12))), 'which is more than a perfect score of $100$', 'The data stop at $%d$ hours' % max(p[0] for p in study))
ok('rule 7 ex E: 104 is more than 100, and 12 hours is outside the data', line(12) == 104 > 100 and max(p[0] for p in study) == 8 < 12)

t = mistake_text(1); d = nums(t)[:5]
says('mistake 1', t, 'The median of %s is $%s$, not $%s$' % (listing(d), fmt(median(d)), fmt(d[2])), 'the ordered list is %s' % listing(sorted(d)))
ok('mistake 1: 15 is the middle of the list as written and 8 is the median', d[2] == 15 and median(d) == 8 and d == nums(example(1, 'B'))[:5])
t = mistake_text(2)
says('mistake 2', t, 'A class of $20$ with a mean of $80$ and a class of $30$ with a mean of $90$ have a combined mean of $%s$, not $%s$' % (fmt(combined((20, 80), (30, 90))), fmt(mean([80, 90]))), 'Add the totals, $%s + %s$, and divide by $50$' % (fmt(20 * 80), fmt(30 * 90)))
t = mistake_text(3)
says('mistake 3', t, r'the mean is $\dfrac{%s}{%d} = %s$, not $\dfrac{%s}{%d} = %s$' % (fmt(sum(ratings)), len(ratings), fmt(mean(ratings)), fmt(sum(ratings)), len(RT['values']), fmt(sum(ratings) / len(RT['values']))),
     'The table lists $%d$ different ratings, but it stands for $%d$ ratings in all' % (len(RT['values']), len(ratings)))
t = mistake_text(4)
says('mistake 4', t, 'Five scores total $400$, and a sixth score of $92$ is added', r'The new mean is $\dfrac{492}{6} = %s$, not $\dfrac{492}{5} = %s$' % (fmt(F(492, 6)), fmt(F(492, 5))))
t = mistake_text(5)
says('mistake 5', t, 'the grid lines are $%d$ cars apart' % B.CARS['step'], 'The bar for Tuesday ends halfway between $8$ and $10$, so it stands for $%d$ cars, not $8.5$' % CA['Tue'])
ok('mistake 5: Tuesday is 9', CA['Tue'] == 9 == (8 + 10) // 2)
t = mistake_text(6)
says('mistake 6', t, 'the Walk sector is $%d\\%%$' % school['Walk'], r'That is $0.20 \cdot %d = %s$ students, not $%d$ students' % (tot, fmt(F(school['Walk'], 100) * tot), school['Walk']))
t = mistake_text(7)
says('mistake 7', t, 'the line gives $%s$ for $5$ hours of study' % fmt(line(5)), 'The student who studied $5$ hours scored $79$')

# Rule 8: quartiles and box plots
ok('quartiles: the method of Rule 8 on small lists', quartiles([1, 2, 3, 4, 5, 6, 7]) == (2, 4, 6) and quartiles([1, 2, 3, 4, 5, 6, 7, 8]) == (F(5, 2), F(9, 2), F(13, 2))
   and quartiles([1, 2, 3, 4, 5, 6]) == (2, F(7, 2), 5) and quartiles([7, 1, 5, 3, 9]) == (2, 5, 8))
t = rule_text(8)
says('rule 8', t, r'$Q_1$ is the median of the lower half of the ordered data', r'$Q_3$ is the median of the upper half of the ordered data', 'the middle value is the median, and it is left out of both halves',
     r'$\text{IQR} = Q_3 - Q_1$, the spread of the middle half of the data', r'the box runs from $Q_1$ to $Q_3$, with a line inside it at the median', 'The two whiskers reach out to the least value and the greatest value',
     'each whisker and each part of the box holds about a quarter of the values')
t = example(8, 'A'); n = nums(t); d = n[1:12]; q1, md, q3 = quartiles(d)
ok('rule 8 ex A: 11 values in order, median 10 at the 6th place, quartiles 5 and 15', n[0] == len(d) == 11 and d == sorted(d) and len(set(d)) == 11 and (q1, md, q3) == (5, 10, 15) and d[5] == md, (q1, md, q3))
says('rule 8 ex A', t, 'The $11$ values %s are in order' % listing(d), 'The median is the $6$th value, $%s$' % fmt(md), 'The lower half is %s, so $Q_1 = %s$' % (listing(d[:5]), fmt(q1)),
     'The upper half is %s, so $Q_3 = %s$' % (listing(d[6:]), fmt(q3)), 'The interquartile range is $%s - %s = %s$' % (fmt(q3), fmt(q1), fmt(q3 - q1)))
t = example(8, 'B'); n = nums(t); d = n[1:9]; q1, md, q3 = quartiles(d)
ok('rule 8 ex B: 8 values in order, median 21, quartiles 15.5 and 27', n[0] == len(d) == 8 and d == sorted(d) and len(set(d)) == 8 and (q1, md, q3) == (F(31, 2), 21, 27), (q1, md, q3))
says('rule 8 ex B', t, 'The $8$ values %s are in order' % listing(d), r'The median is $\dfrac{%s + %s}{2} = %s$' % (fmt(d[3]), fmt(d[4]), fmt(md)),
     r'The lower half is %s, so $Q_1 = \dfrac{%s + %s}{2} = %s$' % (listing(d[:4]), fmt(d[1]), fmt(d[2]), fmt(q1)), r'The upper half is %s, so $Q_3 = \dfrac{%s + %s}{2} = %s$' % (listing(d[4:]), fmt(d[5]), fmt(d[6]), fmt(q3)),
     'The interquartile range is $%s - %s = %s$' % (fmt(q3), fmt(q1), fmt(q3 - q1)))
f = FG['r_box']; BS = read_box('r_box', f, B.BOX_SCORES); mn, q1, md, q3, mx = BS
ok('r_box: caption Test score', f['note'] == 'Test score')
t = example(8, 'C')
says('rule 8 ex C', t, 'In the box plot above, the least score is $%s$, the first quartile is $%s$, the median is $%s$, the third quartile is $%s$ and the greatest score is $%s$' % tuple(fmt(v) for v in BS),
     'The interquartile range is $%s - %s = %s$, and the range is $%s - %s = %s$' % (fmt(q3), fmt(q1), fmt(q3 - q1), fmt(mx), fmt(mn), fmt(mx - mn)))
says('rule 8 ex D', example(8, 'D'), 'about half of the scores are between $%s$ and $%s$' % (fmt(q1), fmt(q3)), 'about a quarter of the scores are $%s$ or greater' % fmt(q3))
says('rule 8 ex D', example(8, 'D'), 'A box plot shows five numbers, not the individual values', 'It does not show the mean or how many values there are')
t = mistake_text(8)
says('mistake 8', t, 'In the box plot in Rule 8, the left whisker runs from $%s$ to $%s$, and the left part of the box runs from $%s$ to $%s$' % (fmt(mn), fmt(q1), fmt(q1), fmt(md)),
     'The whisker is longer, but each part holds about a quarter of the scores', 'A longer part means that those scores are more spread out')
ok('mistake 8: in the Rule 8 box plot the left whisker is longer than the left part of the box', q1 - mn > md - q1 > 0)

# Rule 9: samples and surveys
t = rule_text(9)
says('rule 9', t, 'A survey usually measures a sample, which is a part of the whole group', 'The whole group is called the population', 'every member of the population has the same chance of being chosen',
     'Results from a random sample can be applied to the population it was drawn from', 'some members are more likely to be chosen than others', 'multiply the fraction found in a random sample by the size of the population')
t = example(9, 'A'); n = nums(t); pop, size, hit = n[0], n[1], n[2]
ok('rule 9 ex A: 90 of 250 is 0.36, and 0.36 of 15,000 is 5,400', (pop, size, hit) == (15000, 250, 90) and F(hit, size) == F(36, 100) and F(hit, size) * pop == 5400 and size < pop)
says('rule 9 ex A', t, 'A county has $%s$ households. In a random sample of $%s$ households, $%s$ have a vegetable garden' % (fmt(pop), fmt(size), fmt(hit)),
     r'The fraction in the sample is $\dfrac{%s}{%s} = %s$' % (fmt(hit), fmt(size), fmt(F(hit, size))), r'about $%s \cdot %s = %s$ households' % (fmt(F(hit, size)), fmt(pop), fmt(F(hit, size) * pop)))
t = example(9, 'B')
says('rule 9 ex B', t, 'a reporter asks only the members of the soccer team', 'That sample is likely to favor soccer', 'Students chosen at random from a list of all the students',
     'A larger random sample usually gives a closer estimate', 'A larger sample does not repair a method that favors one part of the population')
ok('rule 9 ex B has no numbers', nums(t) == [])
says('rules intro', RU[:RU.index('Rule 1</span>')], 'it also names data collection methods and relationships in bivariate data',
     'Four less common skills complete the list: range and standard deviation, scatterplots with a line of best fit, quartiles and box plots, and samples and surveys')

# ───────────────────────── 5. worked steps and quick checks ─────────────────────────
s = S[0]; n = nums(s['prob']); d = n[1:]; so = sorted(d)
says('step 1', s['prob'], 'of $%d$ packages are %s' % (len(d), listing(d, ' and ')))
says('step 1', s['sol'], listing(so) + '.', 'The sum is $%s = %s$, so the mean is $\\dfrac{%s}{%d} = %s$ pounds' % (plus(so), fmt(sum(d)), fmt(sum(d)), len(d), fmt(mean(d))),
     'the median is the $%d$th value in order, which is $%s$ pounds' % (position(len(d))[0], fmt(median(d))), 'so the mode is $%s$ pounds' % fmt(modes(d)[0]))
ok('step 1: 7 weights, mean 15, median 14, mode 9 (twice)', (n[0], len(d), mean(d), median(d), modes(d), d.count(9)) == (7, 7, 15, 14, [9], 2))
says('step 1 trap', s['trap'], 'Taking the $4$th number in the list as written, which is $%s$, as the median' % fmt(d[3]), 'After ordering, the $4$th value is $%s$' % fmt(so[3]))
ok('step 1 trap: the 4th number as written is not the median', d[3] != median(d))
m_ = s['micro']; d = nums(m_['q']); so = sorted(d)
typed('step 1 quick check', m_['accept'], median(d), ['7.0', '14/2'], ['7.5', '8', '6', '9'])
says('step 1 quick check', m_['exp'], 'In order the values are %s.' % listing(so), r'$\dfrac{%s + %s}{2} = %s$' % (fmt(so[2]), fmt(so[3]), fmt(median(d))))
ok('step 1 quick check: six values', len(d) == 6)

s = S[1]; n = nums(s['prob']); need = 5 * n[2] - n[0] * n[1]
says('step 2', s['prob'], 'After $4$ games, a bowler’s mean score is $132$', 'in her fifth game to raise her mean score to $136$')
says('step 2', s['sol'], r'$4 \cdot 132 = %s$' % fmt(n[0] * n[1]), r'$5 \cdot 136 = %s$' % fmt(5 * n[2]), '$%s - %s = %s$' % (fmt(5 * n[2]), fmt(n[0] * n[1]), fmt(need)),
     'each of the first $4$ games is $%s$ points below the target, which is $%s$ points in all' % (fmt(n[2] - n[1]), fmt(4 * (n[2] - n[1]))), '$%s + %s = %s$' % (fmt(n[2]), fmt(4 * (n[2] - n[1])), fmt(need)))
ok('step 2: a fifth game of 152 gives a mean of 136', n == [4, 132, 136] and combined((4, 132), (1, need)) == 136 and need == 152)
says('step 2 trap', s['trap'], 'Answering $%s$' % fmt(n[2] + (n[2] - n[1])), 'make up $4$ points for each of the $4$ earlier games')
ok('step 2 trap: 140 would give a mean below 136', combined((4, 132), (1, 140)) < 136)
m_ = s['micro']; n = nums(m_['q']); d = n[2:]; sixth = n[0] * n[1] - sum(d)
typed('step 2 quick check', m_['accept'], sixth, ['8.0'], ['9', '46', '54', '7'])
says('step 2 quick check', m_['q'] + m_['exp'], 'The mean of $6$ numbers is $9$. Five of the numbers are %s' % listing(d, ' and '), r'$6 \cdot 9 = %s$' % fmt(n[0] * n[1]), 'The five known numbers add to $%s$' % fmt(sum(d)), '$%s - %s = %s$' % (fmt(n[0] * n[1]), fmt(sum(d)), fmt(sixth)))
ok('step 2 quick check: with the sixth number the mean is 9', len(d) == 5 and mean(d + [sixth]) == n[1] == 9)

s = S[2]; n = nums(s['prob']); price = combined((n[0], n[1]), (n[2], n[3]))
says('step 3', s['prob'], r'sold $40$ shirts at a mean price of $\$18$ and $10$ jackets at a mean price of $\$48$', 'the mean price of the $%s$ items' % fmt(n[0] + n[2]))
says('step 3', s['sol'], r'Shirts: $40 \cdot 18 = %s$ dollars' % fmt(n[0] * n[1]), r'Jackets: $10 \cdot 48 = %s$ dollars' % fmt(n[2] * n[3]), '$%s + %s = %s$ dollars' % (fmt(n[0] * n[1]), fmt(n[2] * n[3]), fmt(n[0] * n[1] + n[2] * n[3])),
     r'$\dfrac{%s}{%s} = %s$ dollars' % (fmt(n[0] * n[1] + n[2] * n[3]), fmt(n[0] + n[2]), fmt(price)), '$%s$ is between $18$ and $48$, and closer to $18$, the mean of the larger group' % fmt(price))
ok('step 3: mean price 24, closer to 18', n == [40, 18, 10, 48, 50] and price == 24 and abs(price - 18) < abs(price - 48) and n[0] > n[2])
says('step 3 trap', s['trap'], r'$\dfrac{18 + 48}{2} = %s$' % fmt(mean([18, 48])), 'there are four times as many shirts')
ok('step 3 trap: four times as many shirts as jackets', n[0] == 4 * n[2] and mean([18, 48]) != price)
m_ = s['micro']; n = nums(m_['q']); both = combined((n[0], n[1]), (n[2], n[3]))
typed('step 3 quick check', m_['accept'], both, ['81.0'], ['80', '82', '79'])
says('step 3 quick check', m_['q'] + m_['exp'], 'A class of $12$ students has a mean score of $75$. A class of $18$ students has a mean score of $85$', 'all $%s$ students' % fmt(n[0] + n[2]),
     r'$12 \cdot 75 = %s$' % fmt(n[0] * n[1]), r'$18 \cdot 85 = %s$' % fmt(n[2] * n[3]), r'$\dfrac{%s}{%s} = %s$' % (fmt(n[0] * n[1] + n[2] * n[3]), fmt(n[0] + n[2]), fmt(both)))
ok('step 3 quick check: 80, the plain average, is not accepted as the answer', mean([n[1], n[3]]) == 80 != both and n[4] == n[0] + n[2])

s = S[3]; n = nums(s['prob']); d = n[1:8]; new = n[10]; d2 = sorted(d + [new])
says('step 4', s['prob'], 'The $%d$ values %s have a mean of $%s$ and a median of $%s$' % (len(d), listing(d, ' and '), fmt(mean(d)), fmt(median(d))), 'The value $%s$ is added' % fmt(new))
says('step 4', s['sol'], r'with a total of $7 \cdot 8 = %s$' % fmt(sum(d)), 'The new total is $%s + %s = %s$' % (fmt(sum(d)), fmt(new), fmt(sum(d2))), r'there are now $8$ values: $\dfrac{%s}{8} = %s$' % (fmt(sum(d2)), fmt(mean(d2))),
     'The ordered list is now %s.' % listing(d2), r'the mean of the $4$th and $5$th: $\dfrac{%s + %s}{2} = %s$' % (fmt(d2[3]), fmt(d2[4]), fmt(median(d2))),
     'The mean rose by $%s$, and the median rose by $%s$' % (fmt(mean(d2) - mean(d)), fmt(median(d2) - median(d))))
ok('step 4: mean 8 to 12, median 8 to 8.5', (n[0], mean(d), median(d), mean(d2), median(d2)) == (7, 8, 8, 12, F('8.5')) and d == sorted(d) and position(8) == [4, 5])
says('step 4 trap', s['trap'], r'$\dfrac{8 + 40}{2} = %s$' % fmt(mean([mean(d), new])), 'The old mean stands for $7$ values')
m_ = s['micro']; n = nums(m_['q']); new_mean = combined((6, n[0]), (1, n[1]))
typed('step 4 quick check', m_['accept'], new_mean, ['17.0', '119/7'], ['22', '16', '18', '44'])
says('step 4 quick check', m_['q'] + m_['exp'], 'Six numbers have a mean of $15$. A seventh number, $29$, is added', r'$6 \cdot 15 = %s$' % fmt(6 * n[0]), r'$\dfrac{%s + %s}{7} = \dfrac{%s}{7} = %s$' % (fmt(6 * n[0]), fmt(n[1]), fmt(6 * n[0] + n[1]), fmt(new_mean)))

s = S[4]; f = FG['s5']; BK = B.BOOKS; counts = read_bar('s5', f, BK); vals_ = [int(c_) for c_ in BK['cats']]; books = expand(dict(zip(vals_, counts)))
says('step 5', s['prob'], 'the number of books read last month by each of the $%d$ members of a club' % len(books))
says('step 5', s['sol'], '$%d$ members read $0$ books, $%d$ read $1$, $%d$ read $2$, $%d$ read $3$ and $%d$ read $4$' % tuple(counts), '$%s = %d$ members' % (plus(counts), len(books)), products(vals_, counts),
     r'$\dfrac{%s}{%d} = %s$ books' % (fmt(sum(books)), len(books), fmt(mean(books))), 'the median is the mean of the $%d$th and $%d$th' % tuple(position(len(books))),
     'The first $%d$ values are $0$ and the next $%d$ are $1$, which covers $%d$ values' % (counts[0], counts[1], counts[0] + counts[1]),
     'The $%d$th through $%d$th values are $2$, so the median is $%s$ books' % (counts[0] + counts[1] + 1, counts[0] + counts[1] + counts[2], fmt(median(books))))
ok('step 5: 20 members, 36 books, mean 1.8, median 2', (len(books), sum(books), mean(books), median(books)) == (20, 36, F('1.8'), 2) and books[9] == books[10] == 2 and vals_ == [0, 1, 2, 3, 4])
ok('step 5: the caption says what the bars count', f['note'] == 'Books read (bar height: number of members)')
says('step 5 trap', s['trap'], r'$\dfrac{%s}{%d} = %s$' % (plus(counts), len(counts), fmt(mean(counts))), 'The heights are frequencies')
m_ = s['micro']
typed('step 5 quick check', m_['accept'], sum(1 for v in books if v >= 3), ['6.0'], ['4', '2', '11', '7'])
says('step 5 quick check', m_['q'] + m_['exp'], 'Use the bar graph above', 'who read at least $3$ books', '$%d + %d = %d$ members' % (counts[3], counts[4], counts[3] + counts[4]))

s = S[5]; n = nums(s['prob']); Pd, Qd, k_ = n[:5], n[5:10], n[10]; Q2 = [v + k_ for v in Qd]
says('step 6', s['prob'], 'Data set P is %s.' % listing(Pd), 'Data set Q is %s.' % listing(Qd), 'every value in set Q is increased by $%s$' % fmt(k_))
says('step 6', s['sol'], 'Each set is evenly spaced around its middle value, $%s$, so both means are $%s$' % (fmt(Pd[2]), fmt(mean(Pd))), 'For P, $%s - %s = %s$' % (fmt(max(Pd)), fmt(min(Pd)), fmt(max(Pd) - min(Pd))),
     'For Q, $%s - %s = %s$' % (fmt(max(Qd)), fmt(min(Qd)), fmt(max(Qd) - min(Qd))), 'The values of P are $0$, $2$ or $4$ away from the mean', 'The values of Q are $0$, $10$ or $20$ away', 'Set Q has the greater standard deviation',
     'The new set is %s.' % listing(Q2), 'The mean goes up by $%s$ to $%s$' % (fmt(k_), fmt(mean(Q2))), 'The range is still $%s - %s = %s$' % (fmt(max(Q2)), fmt(min(Q2)), fmt(max(Q2) - min(Q2))), 'the standard deviation does not change')
ok('step 6: same mean and median, different spread, and a shift changes only the center', mean(Pd) == mean(Qd) == median(Pd) == median(Qd) == 24 and spread(Qd) > spread(Pd)
   and sorted({abs(v - 24) for v in Pd}) == [0, 2, 4] and sorted({abs(v - 24) for v in Qd}) == [0, 10, 20] and abs(spread(Q2) - spread(Qd)) < 1e-9 and mean(Q2) == 34)
says('step 6 trap', s['trap'], 'because they have the same mean and the same median')
m_ = s['micro']; ss = [sets_in(o)[0] for o in m_['opts']]; sd_ = [spread(x_) for x_ in ss]
ok('step 6 quick check: four different sets, each with a mean of 5; the keyed one has the greatest standard deviation', len(ss) == 4 and all(mean(x_) == 5 for x_ in ss) and sd_.index(max(sd_)) == m_['correct'] == 2
   and sorted(sd_)[-1] > sorted(sd_)[-2] + 0.5 and len({tuple(x_) for x_ in ss}) == 4, sd_)
ok('step 6 quick check: the set of equal values has a standard deviation of 0', sd_[0] == 0)
says('step 6 quick check', m_['exp'], 'Each set has a mean of $5$', 'The values $1$, $3$, $7$ and $9$ are the farthest from $5$', r'The set $\{5, 5, 5, 5\}$ has a standard deviation of $0$')

s = S[6]; f = FG['s7']; CO = B.COURSE; course = read_scatter('s7', f, CO, 'Hours of practice per week', 'Time (seconds)'); line = lambda x__: CO['m'] * x__ + CO['b']
says('step 7', s['prob'], 'for $%d$ runners, the hours of practice per week, $x$, and the time in seconds to finish an obstacle course, $y$' % len(course), 'The line of best fit is $%s$' % line_tex(CO['m'], CO['b']),
     'a runner who practices $7$ hours per week', 'The runner in the data who practiced $7$ hours finished in $52$ seconds')
says('step 7', s['sol'], 'the line $%s$, and the data point $(7, 52)$' % line_tex(CO['m'], CO['b']), '$-3(7) + 75 = %s$ seconds' % fmt(line(7)), 'The slope is $%s$' % fmt(CO['m']), 'a predicted time that is $%s$ seconds shorter' % fmt(-CO['m']),
     '$%s - 52 = %s$' % (fmt(line(7)), fmt(line(7) - 52)), 'The runner finished $%s$ seconds faster than the line predicts, so the point $(7, 52)$ is below the line' % fmt(line(7) - 52))
ok('step 7: (7, 52) is a plotted point, 2 below the prediction of 54', (7, 52) in course and line(7) == 54 and line_of(s['prob']) == (CO['m'], CO['b']) == (-3, 75))
says('step 7 trap', s['trap'], '$3(7) + 75 = %s$' % fmt(3 * 7 + 75), 'A prediction of $%s$ seconds would be far above every point on the graph' % fmt(3 * 7 + 75))
ok('step 7 trap: 96 is above every plotted time', 3 * 7 + 75 > max(p[1] for p in course) + 20)
m_ = s['micro']; lm, lb = line_of(m_['q']); xq = F(re.search(r'\$x = (\d+)\$', m_['q']).group(1))
typed('step 7 quick check', m_['accept'], lm * xq + lb, ['38.0'], ['32', '18', '380', '33.5'])
says('step 7 quick check', m_['exp'], '$1.5(12) + 20 = %s + 20 = %s$' % (fmt(lm * xq), fmt(lm * xq + lb)))

s = S[7]; n = nums(s['prob']); d = n[1:]; so = sorted(d); q1, md, q3 = quartiles(d)
ok('step 8: 10 different values, not in order; median 28, quartiles 24 and 33', n[0] == len(d) == 10 and len(set(d)) == 10 and d != so and (q1, md, q3) == (24, 28, 33), (q1, md, q3))
says('step 8', s['prob'], 'The numbers of points that a team scored in its $10$ games are %s' % listing(d, ' and '), 'Find the median, the first quartile, the third quartile and the interquartile range')
says('step 8', s['sol'], '$%d$ values, not in order' % len(d), 'With $%d$ values, it is the mean of the $5$th and $6$th' % len(d), '%s.' % listing(so), r'it is the mean of the $5$th and $6$th: $\dfrac{%s + %s}{2} = %s$' % (fmt(so[4]), fmt(so[5]), fmt(md)), 'The lower half is %s, so $Q_1 = %s$' % (listing(so[:5]), fmt(q1)),
     'The upper half is %s, so $Q_3 = %s$' % (listing(so[5:]), fmt(q3)), 'The interquartile range is $%s - %s = %s$' % (fmt(q3), fmt(q1), fmt(q3 - q1)),
     'The box runs from $%s$ to $%s$, with a line at $%s$' % (fmt(q1), fmt(q3), fmt(md)), 'The whiskers run from $%s$ to $%s$ and from $%s$ to $%s$' % (fmt(so[0]), fmt(q1), fmt(q3), fmt(so[-1])))
says('step 8 trap', s['trap'], 'The range is $%s - %s = %s$, the spread of all the values' % (fmt(so[-1]), fmt(so[0]), fmt(so[-1] - so[0])), 'The interquartile range, $%s$, is the spread of the middle half' % fmt(q3 - q1))
ok('step 8 trap: the range and the interquartile range are different numbers', so[-1] - so[0] == 22 != q3 - q1 == 9)
says('step 8', s['rule'], r'$\text{IQR} = Q_3 - Q_1$')
m_ = s['micro']; d = nums(m_['q']); q1, md, q3 = quartiles(d)
typed('step 8 quick check', m_['accept'], q1, ['8.0'], ['10', '15', '9', '23', '6.5'])
ok('step 8 quick check: 7 values in order, median 15 at the 4th place', len(d) == 7 and d == sorted(d) and md == 15 == d[3] and len(set(d)) == 7)
says('step 8 quick check', m_['q'] + m_['exp'], 'The first quartile of %s is' % listing(d, ' and '), 'The median is the $4$th value, $%s$' % fmt(md), 'The lower half is %s, and its middle value is $%s$' % (listing(d[:3]), fmt(q1)))

s = S[8]; n = nums(s['prob']); pop, size, hit = n[0], n[1], n[2]; est = F(hit, size) * pop
ok('step 9: 9 of 120 is 0.075, and 0.075 of 6,000 is 450; the second sample has the same size', (pop, size, hit) == (6000, 120, 9) and F(hit, size) == F(75, 1000) and est == 450 and n[3] == size and size < pop)
says('step 9', s['prob'], 'A factory makes $%s$ batteries in a day' % fmt(pop), 'tests a random sample of $%s$ of them and finds that $%s$ are defective' % (fmt(size), fmt(hit)), 'A second inspector tests only the last $%s$ batteries made that day' % fmt(size))
says('step 9', s['sol'], 'a population of $%s$ batteries, and a random sample of $%s$ with $%s$ defective' % (fmt(pop), fmt(size), fmt(hit)), r'$\dfrac{%s}{%s} = %s$' % (fmt(hit), fmt(size), fmt(F(hit, size))),
     r'$%s \cdot %s = %s$ batteries' % (fmt(F(hit, size)), fmt(pop), fmt(est)), 'The last $%s$ batteries come from one part of the day' % fmt(size), 'That sample is not random, so its result may not describe all $%s$ batteries' % fmt(pop))
says('step 9 trap', s['trap'], 'Reporting the $%s$ as the answer' % fmt(hit), 'The $%s$ describes the sample of $%s$' % (fmt(hit), fmt(size)), r'The estimate for all $%s$ batteries uses the fraction $\dfrac{%s}{%s}$' % (fmt(pop), fmt(hit), fmt(size)))
m_ = s['micro']; n = nums(m_['q']); size, pop, hit = n[0], n[1], n[2]; est = F(hit, size) * pop
typed('step 9 quick check', m_['accept'], est, ['350.0'], ['14', '35', '560', '0.35', '400'])
ok('step 9 quick check: 14 of 40 is 0.35, and the population is named twice', (size, pop, hit) == (40, 1000, 14) and n[3] == pop)
says('step 9 quick check', m_['q'] + m_['exp'], 'In a random sample of $%s$ of the $%s$ customers of a store, $%s$ paid with cash' % (fmt(size), fmt(pop), fmt(hit)),
     r'The fraction in the sample is $\dfrac{%s}{%s} = %s$, and $%s \cdot %s = %s$' % (fmt(hit), fmt(size), fmt(F(hit, size)), fmt(F(hit, size)), fmt(pop), fmt(est)))

# ───────────────────────── 6. Skill Practice ─────────────────────────
def item(a, b):
    return FL[a]['items'][b]


it = item(0, 0); d = nums(it['q'])
typed('skill A1', it['accept'], mean(d), ['20.0', '80/4'], ['20.5', '18', '22', '80']); says('skill A1', it['q'] + it['exp'], 'The mean of %s is' % listing(d, ' and '), mean_line(d))
it = item(0, 1); d = nums(it['q'])
typed('skill A2', it['accept'], median(d), ['25.0'], ['25.2', '18', '31', '26']); says('skill A2', it['q'] + it['exp'], 'The median of %s is' % listing(d, ' and '), 'In order the values are %s.' % listing(sorted(d)), 'The middle value is $%s$' % fmt(median(d)))
ok('skill A2: the median is not the mean and not the middle number as written', median(d) != mean(d) and len(d) == 5)
it = item(0, 2); d = nums(it['q'])
typed('skill A3', it['accept'], modes(d)[0], ['9.0'], ['6', '3', '11']); says('skill A3', it['q'] + it['exp'], 'The mode of %s is' % listing(d, ' and '), 'The value $9$ appears three times')
ok('skill A3: one mode, 9, three times', modes(d) == [9] and d.count(9) == 3 and len(d) == 7)
it = item(0, 3); d = nums(it['q']); so = sorted(d)
typed('skill A4', it['accept'], median(d), ['3.50', '14/4', '7/2'], ['3', '4', '3.6', '3.67']); says('skill A4', it['q'] + it['exp'], 'The median of %s is' % listing(d, ' and '), 'In order the values are %s.' % listing(so), r'$\dfrac{%s + %s}{2} = %s$' % (fmt(so[2]), fmt(so[3]), fmt(median(d))))
ok('skill A4: six values', len(d) == 6)
it = item(1, 0); n = nums(it['q'])
typed('skill B1', it['accept'], n[0] * n[1], ['100.0'], ['1.5625', '20.5', '96', '104']); says('skill B1', it['q'] + it['exp'], 'The mean of $8$ numbers is $12.5$', r'$8 \cdot 12.5 = %s$' % fmt(n[0] * n[1]))
it = item(1, 1); n = nums(it['q']); d = n[1:]; x_ = 4 * n[0] - sum(d)
typed('skill B2', it['accept'], x_, ['33.0'], ['29', '30', '87', '31']); says('skill B2', it['q'] + it['exp'], 'Four numbers have a mean of $30$. Three of them are %s' % listing(d, ' and '), r'$4 \cdot 30 = %s$' % fmt(4 * n[0]), 'add to $%s$' % fmt(sum(d)), '$%s - %s = %s$' % (fmt(4 * n[0]), fmt(sum(d)), fmt(x_)))
ok('skill B2: with the fourth number the mean is 30', len(d) == 3 and mean(d + [x_]) == 30)
it = item(1, 2); n = nums(it['q']); d = n[:3]; x_ = 4 * n[3] - sum(d)
typed('skill B3', it['accept'], x_, ['94.0'], ['85', '82', '93', '95']); says('skill B3', it['q'] + it['exp'], 'A student scores %s on three tests. For a mean of $%s$ on four tests' % (listing(d, ' and '), fmt(n[3])), r'$4 \cdot 85 = %s$' % fmt(4 * n[3]), 'add to $%s$' % fmt(sum(d)), '$%s - %s = %s$' % (fmt(4 * n[3]), fmt(sum(d)), fmt(x_)))
ok('skill B3: with the fourth score the mean is 85, and the score is possible on a 100-point test', mean(d + [x_]) == 85 and x_ <= 100)
it = item(1, 3); n = nums(it['q']); x_ = n[0] * n[1] - 4 * n[2]
typed('skill B4', it['accept'], x_, ['24.0'], ['2', '16', '15', '30']); says('skill B4', it['q'] + it['exp'], 'The mean of $5$ numbers is $16$', 'the mean of the other four is $14$', r'$5 \cdot 16 = %s$' % fmt(n[0] * n[1]), r'$4 \cdot 14 = %s$' % fmt(4 * n[2]), '$%s - %s = %s$' % (fmt(n[0] * n[1]), fmt(4 * n[2]), fmt(x_)))
it = item(2, 0); n = nums(it['q']); both = combined((n[0], n[1]), (n[2], n[3]))
typed('skill C1', it['accept'], both, ['75.0'], ['70', '65', '72']); says('skill C1', it['q'] + it['exp'], 'A group of $10$ students has a mean of $60$ points, and a group of $30$ students has a mean of $80$ points', 'all $%s$ students' % fmt(n[0] + n[2]),
     r'$\dfrac{10 \cdot 60 + 30 \cdot 80}{%s} = \dfrac{%s}{%s} = %s$' % (fmt(n[0] + n[2]), fmt(n[0] * n[1] + n[2] * n[3]), fmt(n[0] + n[2]), fmt(both)))
ok('skill C1: the plain average, 70, is a different number', mean([n[1], n[3]]) == 70 != both and n[4] == n[0] + n[2])
it = item(2, 1); n = nums(it['q']); d = [n[1]] * int(n[2]) + [n[3]] * int(n[4]) + [n[5]] * int(n[6])
typed('skill C2', it['accept'], mean(d), ['3.60', '36/10', '18/5'], ['4.33', '36', '3.5', '4']); says('skill C2', it['q'] + it['exp'], 'the value $2$ appears $5$ times, the value $4$ appears $3$ times and the value $7$ appears $2$ times',
     r'$\dfrac{2(5) + 4(3) + 7(2)}{%d} = \dfrac{%s}{%d} = %s$' % (len(d), fmt(sum(d)), len(d), fmt(mean(d))))
ok('skill C2: the three frequencies add to the 10 values in the question', len(d) == n[0] == n[7] == 10 and sum(d) == 36)
it = item(2, 2); n = nums(it['q']); new_mean = combined((9, n[0]), (1, n[1]))
typed('skill C3', it['accept'], new_mean, ['42.0'], ['50', '46.67', '41', '44']); says('skill C3', it['q'] + it['exp'], 'Nine numbers have a mean of $40$. A tenth number, $60$, is added', r'$9 \cdot 40 = %s$' % fmt(9 * n[0]), r'$\dfrac{%s + %s}{10} = %s$' % (fmt(9 * n[0]), fmt(n[1]), fmt(new_mean)))
it = item(2, 3); n = nums(it['q']); d = n[:5]; d2 = [v for v in d if v != n[6]] + [n[7]]
mc('skill C4', it['opts'], it['correct'], None)
truth = ('The mean %s, and the median %s.' % ('increases' if mean(d2) > mean(d) else 'stays the same', 'increases' if median(d2) > median(d) else 'stays the same'))
ok('skill C4: the mean rises from 9 to 13 and the median stays at 9, which is the keyed statement', (mean(d), mean(d2), median(d), median(d2)) == (9, 13, 9, 9) and it['opts'][it['correct']] == truth == 'The mean increases, and the median stays the same.' and n[5] == 9 and len(d2) == 5, (truth, d, d2))
says('skill C4', it['q'] + it['exp'], 'The values %s have a mean of $%s$' % (listing(d, ' and '), fmt(mean(d))), 'If the value $13$ is replaced by $33$', 'The total rises by $%s$' % fmt(n[7] - n[6]), r'the mean rises to $\dfrac{%s}{5} = %s$' % (fmt(sum(d2)), fmt(mean(d2))), 'The middle value in order is still $%s$' % fmt(median(d2)))
it = item(3, 0); f = FG['f_dot']; quiz = read_dots('f_dot', f, [(None, B.QUIZ)], 5, 10)[0]; QC = Counter(quiz)
typed('skill D1', it['accept'], sum(1 for v in quiz if v >= 8), ['7.0'], ['4', '3', '8', '5']); says('skill D1', it['q'] + it['exp'], 'The dot plot shows the quiz scores of $%d$ students' % len(quiz), 'who scored $8$ or higher', '$%d + %d + %d = %d$' % (QC[8], QC[9], QC[10], QC[8] + QC[9] + QC[10]))
ok('skill D1: figure attached, 12 dots, caption Quiz score', it['fig'] == 'f_dot' and len(quiz) == 12 and f['note'] == 'Quiz score')
it = item(3, 1)
typed('skill D2', it['accept'], median(quiz), ['8.0'], ['7.5', '7', '8.5', '4']); says('skill D2', it['q'] + it['exp'], 'Use the dot plot in question 13', 'With $%d$ scores, the median is the mean of the $%d$th and $%d$th' % ((len(quiz),) + tuple(position(len(quiz)))),
     'The first $%d$ scores are $6$ and the next $%d$ are $7$, which covers $%d$ scores' % (QC[6], QC[7], QC[6] + QC[7]), 'The $%d$th through $%d$th scores are $8$, so the median is $%s$' % (QC[6] + QC[7] + 1, QC[6] + QC[7] + QC[8], fmt(median(quiz))))
ok('skill D2: question 13 is the dot plot question', sum(len(sec['items']) for sec in FL[:3]) + 1 == 13 and FL[3]['items'][0].get('fig') == 'f_dot' and quiz[5] == quiz[6] == 8)
it = item(3, 2); f = FG['f_circle']; budget = read_circle('f_circle', f, B.BUDGET); tot = B.BUDGET['total']
typed('skill D3', it['accept'], F(budget['Travel'], 100) * tot, ['120.0', '$120'], ['20', '12', '180', '210']); says('skill D3', it['q'] + it['exp'], r'how a club spent its budget of $\$%d$' % tot, 'The amount spent on travel, in dollars, is', r'Travel is $%d\%%$ of the budget: $0.20 \cdot %d = %s$ dollars' % (budget['Travel'], tot, fmt(F(budget['Travel'], 100) * tot)))
ok('skill D3: figure attached', it['fig'] == 'f_circle' and budget['Travel'] == 20)
it = item(3, 3); more = F(budget['Food'] - budget['Supplies'], 100) * tot
typed('skill D4', it['accept'], more, ['30.0'], ['5', '210', '180', '35']); says('skill D4', it['q'] + it['exp'], 'Use the circle graph in question 15', 'Food is $%d - %d = %d$ percentage points more than supplies' % (budget['Food'], budget['Supplies'], budget['Food'] - budget['Supplies']), r'$0.05 \cdot %d = %s$ dollars' % (tot, fmt(more)))
ok('skill D4: question 15 is the circle graph question, and the difference is the difference of the two amounts', FL[3]['items'][2].get('fig') == 'f_circle' and more == F(budget['Food'], 100) * tot - F(budget['Supplies'], 100) * tot == 30)
it = item(4, 0); d = nums(it['q'])
typed('skill E1', it['accept'], max(d) - min(d), ['21.0'], ['3', '18.4', '17', '39']); says('skill E1', it['q'] + it['exp'], 'The range of %s is' % listing(d, ' and '), 'The greatest value is $%s$ and the least is $%s$: $%s - %s = %s$' % (fmt(max(d)), fmt(min(d)), fmt(max(d)), fmt(min(d)), fmt(max(d) - min(d))))
ok('skill E1: the range is not last minus first as written', d[-1] - d[0] != max(d) - min(d) and len(d) == 5)
it = item(4, 1); ss = [sets_in(o)[0] for o in it['opts']]; sd_ = [spread(x_) for x_ in ss]
mc('skill E2', it['opts'], it['correct'], None)
ok('skill E2: each set has a mean of 10, and the keyed set has the smallest standard deviation', all(mean(x_) == 10 for x_ in ss) and sd_.index(min(sd_)) == it['correct'] == 1 and sorted(sd_)[1] > sorted(sd_)[0] + 0.5 and len(ss) == 4, sd_)
says('skill E2', it['q'] + it['exp'], 'Each of these data sets has a mean of $10$', 'The values $9$, $10$ and $11$ are the closest to the mean, $10$')
it = item(4, 2); lm, lb = line_of(it['q']); xq = F(re.search(r'\$x = (\d+)\$', it['q']).group(1))
typed('skill E3', it['accept'], lm * xq + lb, ['30.0'], ['20', '28', '45', '20.5']); says('skill E3', it['exp'], '$2.5(8) + 10 = %s + 10 = %s$' % (fmt(lm * xq), fmt(lm * xq + lb)))
it = item(4, 3); lm, lb = line_of(it['q']); px, py = [F(v) for v in re.search(r'\$\((\d+), (\d+)\)\$', it['q']).groups()]
typed('skill E4', it['accept'], py - (lm * px + lb), ['3.0'], ['8', '11', '-3', '6']); says('skill E4', it['q'] + it['exp'], 'A line of best fit is $y = 0.5x + 3$, and one of the data points is $(10, 11)$', 'The predicted value is $0.5(10) + 3 = %s$' % fmt(lm * px + lb), 'The actual value, $11$, is $11 - %s = %s$ greater' % (fmt(lm * px + lb), fmt(py - (lm * px + lb))))
it = item(5, 0); d = nums(it['q']); q1, md, q3 = quartiles(d)
typed('skill F1', it['accept'], q1, ['7.0'], ['9', '12', '8', '5.5', '17'])
ok('skill F1: 7 values in order, median 12 at the 4th place', len(d) == 7 and d == sorted(d) and len(set(d)) == 7 and md == 12 == d[3])
says('skill F1', it['q'] + it['exp'], 'The first quartile of %s is' % listing(d, ' and '), 'The median is the $4$th value, $%s$' % fmt(md), 'The lower half is %s, and its middle value is $%s$' % (listing(d[:3]), fmt(q1)))
it = item(5, 1); d = nums(it['q']); q1, md, q3 = quartiles(d)
typed('skill F2', it['accept'], q3 - q1, ['19.50', '39/2', '78/4'], ['19', '20', '32', '15', '8.5', '28'])
ok('skill F2: 9 values in order, median 19 at the 5th place, quartiles 8.5 and 28', len(d) == 9 and d == sorted(d) and len(set(d)) == 9 and md == 19 == d[4] and (q1, q3) == (F(17, 2), 28))
says('skill F2', it['q'] + it['exp'], 'The interquartile range of %s is' % listing(d, ' and '), 'The median is the $5$th value, $%s$' % fmt(md), r'The lower half is %s, so $Q_1 = \dfrac{%s + %s}{2} = %s$' % (listing(d[:4]), fmt(d[1]), fmt(d[2]), fmt(q1)),
     r'The upper half is %s, so $Q_3 = \dfrac{%s + %s}{2} = %s$' % (listing(d[5:]), fmt(d[6]), fmt(d[7]), fmt(q3)), 'Then $%s - %s = %s$' % (fmt(q3), fmt(q1), fmt(q3 - q1)))
it = item(5, 2); f = FG['f_box']; BH = read_box('f_box', f, B.BOX_HOURS); mn, q1, md, q3, mx = BH
typed('skill F3', it['accept'], q3 - q1, ['8.0'], ['16', '6', '14', '12', '2'])
says('skill F3', it['q'] + it['exp'], 'The box plot shows the numbers of hours that the members of a club volunteered last month', 'The interquartile range, in hours, is', 'The box runs from $Q_1 = %s$ to $Q_3 = %s$, and $%s - %s = %s$' % (fmt(q1), fmt(q3), fmt(q3), fmt(q1), fmt(q3 - q1)))
ok('skill F3: figure attached, caption Hours volunteered; the range, 16, is a different number', it['fig'] == 'f_box' and f['note'] == 'Hours volunteered' and mx - mn == 16 != q3 - q1)
it = item(5, 3); n = nums(it['q'])
typed('skill F4', it['accept'][:1], 25, ['25.0'], ['75', '50', '14', '0.25', '20'])
ok('skill F4: the answer typed with a percent sign, 25%, is accepted too, and 75% is not', it['accept'] == ['25', '25%'] and answer_matches('25%', it['accept']) and not answer_matches('75%', it['accept']))
says('skill F4', it['q'] + it['exp'], 'Use the box plot in question 23', 'volunteered $%s$ hours or more' % fmt(q3), 'The third quartile is $%s$' % fmt(q3), 'About a quarter of the values are at or above the third quartile, and a quarter is $25$ percent')
ok('skill F4: question 23 is the box plot question, and 14 is its third quartile', sum(len(sec['items']) for sec in FL[:5]) + 3 == 23 and FL[5]['items'][2].get('fig') == 'f_box' and n == [q3] and F(1, 4) * 100 == 25)
it = item(6, 0); n = nums(it['q'] + ' '.join(it['opts']))
mc('skill G1', it['opts'], it['correct'], None)
ok('skill G1: the keyed sample is the random one, and the four samples have the same size', it['correct'] == 1 and 'chosen at random from a list of all the students' in it['opts'][1] and n == [900, 45, 45, 45, 45]
   and sum('random' in o for o in it['opts']) == 1)
says('skill G1', it['q'] + it['exp'], 'estimate the fraction of the $900$ students in a school who eat breakfast', 'Which sample is most likely to represent the school?', 'each of the $900$ students has the same chance of being chosen',
     'Each of the other samples comes from one part of the school')
it = item(6, 1); n = nums(it['q']); size, pop, hit = n[0], n[1], n[2]; est = F(hit, size) * pop
typed('skill G2', it['accept'], est, ['120.0'], ['3', '6', '150', '0.06', '1200'])
ok('skill G2: 3 of 50 is 0.06', (size, pop, hit) == (50, 2000, 3) and F(hit, size) == F(6, 100))
says('skill G2', it['q'] + it['exp'], 'In a random sample of $%s$ of the $%s$ trees in an orchard, $%s$ have a leaf disease' % (fmt(size), fmt(pop), fmt(hit)),
     r'The fraction in the sample is $\dfrac{%s}{%s} = %s$, and $%s \cdot %s = %s$' % (fmt(hit), fmt(size), fmt(F(hit, size)), fmt(F(hit, size)), fmt(pop), fmt(est)))

# ───────────────────────── 7. practice ─────────────────────────
q = G[0]; n = nums(q['stem']); d = n[1:]
mc('practice 1', q['options'], q['correct'], mean(d), others={'D': F(sum(d), len(d) - 1), 'C': d[1], 'A': F(100, 5)})
says('practice 1', q['stem'] + q['sol'], 'scored in $%d$ games were %s' % (len(d), listing(d, ' and ')), '$%s = %s$' % (plus(d), fmt(sum(d))), r'$\dfrac{%s}{%d} = %s$' % (fmt(sum(d)), len(d), fmt(mean(d))))
says('practice 1 trap', q['trap'], 'Choice D divides the total by $4$', 'Choice C is the second number in the list', 'Choice A comes from a sum of $100$')
ok('practice 1: five scores', n[0] == len(d) == 5)
q = G[1]; n = nums(q['stem']); d = n[1:]; so = sorted(d)
mc('practice 2', q['options'], q['correct'], median(d), others={'D': (d[3] + d[4]) / 2, 'B': mean(d), 'A': so[4]})
says('practice 2', q['stem'] + q['sol'], 'The ages of the $%d$ members of a chess team are %s' % (len(d), listing(d, ' and ')), 'Put the ages in order:</strong> %s.' % listing(so), 'the mean of the $4$th and $5$th values, $%s$ and $%s$' % (fmt(so[3]), fmt(so[4])),
     r'$\dfrac{%s + %s}{2} = %s$' % (fmt(so[3]), fmt(so[4]), fmt(median(d))))
says('practice 2 trap', q['trap'], 'Choice D averages the $4$th and $5$th ages in the list as written, $%s$ and $%s$' % (fmt(d[3]), fmt(d[4])), r'Choice B is the mean, $\dfrac{%s}{%d}$' % (fmt(sum(d)), len(d)), 'Choice A is the $5$th value alone')
ok('practice 2: eight ages', n[0] == len(d) == 8)
q = G[2]; n = nums(q['stem']); d = n[2:]; x_ = n[0] * n[1] - sum(d)
mc('practice 3', q['options'], q['correct'], x_, others={'D': mean(d), 'B': F(sum(d), 5), 'C': n[1]})
says('practice 3', q['stem'] + q['sol'], 'The mean of $5$ numbers is $22$. Four of the numbers are %s' % listing(d, ' and '), r'$5 \cdot 22 = %s$' % fmt(n[0] * n[1]), '$%s = %s$' % (plus(d), fmt(sum(d))), '$%s - %s = %s$' % (fmt(n[0] * n[1]), fmt(sum(d)), fmt(x_)))
says('practice 3 trap', q['trap'], r'Choice D is the mean of the four known numbers, $\dfrac{%s}{4}$' % fmt(sum(d)), 'Choice B divides the known sum by $5$', 'Choice C is the mean itself', 'pull the mean down from $%s$ to $%s$' % (fmt(mean(d)), fmt(n[1])))
ok('practice 3: with the fifth number the mean is 22', mean(d + [x_]) == 22 and len(d) == 4)
q = G[3]; n = nums(q['stem']); x_ = n[3] * n[2] - n[1] * n[0]
mc('practice 4', q['options'], q['correct'], x_, others={'B': n[2] + (n[2] - n[0]), 'A': n[2], 'C': n[2] + 6})
says('practice 4', q['stem'] + q['sol'], 'a mean score of $78$ on his first $4$ exams', 'a mean of $80$ for all $5$ exams', r'$4 \cdot 78 = %s$' % fmt(n[1] * n[0]), r'$5 \cdot 80 = %s$' % fmt(n[3] * n[2]), '$%s - %s = %s$' % (fmt(n[3] * n[2]), fmt(n[1] * n[0]), fmt(x_)))
says('practice 4 trap', q['trap'], 'Choice B adds only $2$ points to the target', 'make up $2$ points for each of the $4$ earlier exams: $80 + 8 = %s$' % fmt(x_), 'Choice A is the target mean', 'Choice C makes up only $6$ of the $8$ points')
ok('practice 4: numbers read, and 88 gives a mean of 80', n == [78, 4, 80, 5] and combined((4, 78), (1, x_)) == 80 and x_ <= 100)
q = G[4]; n = nums(q['stem']); wage = combined((n[0], n[1]), (n[2], n[3]))
mc('practice 5', q['options'], q['correct'], wage, others={'C': mean([n[1], n[3]]), 'D': combined((n[2], n[1]), (n[0], n[3]))})
says('practice 5', q['stem'] + q['sol'], r'$30$ part-time workers with a mean hourly wage of $\$14$ and $20$ full-time workers with a mean hourly wage of $\$24$', 'all $%s$ workers' % fmt(n[0] + n[2]),
     r'$30 \cdot 14 = %s$ and $20 \cdot 24 = %s$' % (fmt(n[0] * n[1]), fmt(n[2] * n[3])), '$%s + %s = %s$' % (fmt(n[0] * n[1]), fmt(n[2] * n[3]), fmt(n[0] * n[1] + n[2] * n[3])), r'$\dfrac{%s}{%s} = %s$ dollars' % (fmt(n[0] * n[1] + n[2] * n[3]), fmt(n[0] + n[2]), fmt(wage)))
says('practice 5 trap', q['trap'], 'Choice C is the plain average of $14$ and $24$', r'Choice D switches the group sizes: $\dfrac{20 \cdot 14 + 30 \cdot 24}{50}$', 'closer to $14$ because more workers are part-time', 'Choice A leans too far toward $14$: the totals give $%s$' % fmt(wage))
ok('practice 5: the mean is closer to 14, the mean of the larger group', n[0] > n[2] and abs(wage - n[1]) < abs(wage - n[3]) and n[4] == n[0] + n[2] and wage == 18)
q = G[5]; f = FG['p6']; cust = read_bar('p6', f, B.CUSTOMERS); CU = dict(zip(B.CUSTOMERS['cats'], cust)); above = [c_ for c_ in B.CUSTOMERS['cats'] if CU[c_] > mean(cust)]
mc('practice 6', q['options'], q['correct'], len(above), others={'B': sum(1 for v in cust if v > median(cust)), 'A': 1, 'D': len(cust) - 1})
says('practice 6', q['stem'] + q['sol'], 'The bar graph above shows the number of customers at a bakery on each of $5$ days', 'the bars show %s customers' % listing(cust, ' and '), mean_line(cust), 'Tuesday ($%d$), Thursday ($%d$) and Friday ($%d$) are greater' % (CU['Tue'], CU['Thu'], CU['Fri']), '$%d$ days' % len(above))
says('practice 6 trap', q['trap'], 'The grid lines are $%d$ customers apart' % B.CUSTOMERS['step'], 'Choice B compares each day with the median, $%s$, in place of the mean: only Thursday and Friday are greater than $%s$' % (fmt(median(cust)), fmt(median(cust))),
     'Choice A counts only the tallest bar', 'choice D counts every day except the lowest')
ok('practice 6: mean 50, and Tuesday, Thursday and Friday are above it', mean(cust) == 50 and above == ['Tue', 'Thu', 'Fri'] and [c_ for c_ in B.CUSTOMERS['cats'] if CU[c_] > median(cust)] == ['Thu', 'Fri'] and f['note'] == 'Customers each day')
ok('practice 6: two bars end halfway between grid lines, on a number that ends in 5', sorted(v for v in cust if v % 10 == 5) == [55, 65] and B.CUSTOMERS['step'] == 10)
q = G[6]; n = nums(q['stem']); x_ = n[2] * n[3] - n[0] * n[1]
mc('practice 7', q['options'], q['correct'], x_, others={'B': n[3] + (n[3] - n[1]), 'A': n[3], 'D': n[1] + n[3]})
says('practice 7', q['stem'] + q['sol'], 'The mean of $6$ numbers is $14$', 'the mean of the $7$ numbers is $16$', r'$6 \cdot 14 = %s$' % fmt(n[0] * n[1]), r'$7 \cdot 16 = %s$' % fmt(n[2] * n[3]), '$%s - %s = %s$' % (fmt(n[2] * n[3]), fmt(n[0] * n[1]), fmt(x_)))
says('practice 7 trap', q['trap'], 'Choice B adds $2$ to the new mean', 'above the new mean by $2$ for each of the other $6$ numbers: $16 + 12 = %s$' % fmt(x_), 'Choice A is the new mean', 'Choice D adds the two means')
ok('practice 7: numbers read; 28 gives a mean of 16, and 16 would raise the mean only a little', n == [6, 14, 7, 16] and combined((6, 14), (1, x_)) == 16 and 14 < combined((6, 14), (1, 16)) < F(29, 2))
q = G[7]; f = FG['p8']; sib = read_dots('p8', f, [(None, B.SIBLINGS)], 0, 4)[0]; SC = Counter(sib)
mc('practice 8', q['options'], q['correct'], median(sib), others={'A': F(0 + 4, 2), 'C': modes(sib)[0], 'D': max(SC.values())})
says('practice 8', q['stem'] + q['sol'], 'The dot plot above shows the number of siblings of each of the $%d$ students in a class' % len(sib), '$%d$ dots: $%d$ at $0$, $%d$ at $1$, $%d$ at $2$, $%d$ at $3$ and $%d$ at $4$' % ((len(sib),) + tuple(SC[v] for v in range(5))),
     'the median is the $%d$th value' % position(len(sib))[0], '$%d + %d + %d = %d$ values are $2$ or less' % (SC[0], SC[1], SC[2], SC[0] + SC[1] + SC[2]), 'the median is $%s$' % fmt(median(sib)))
says('practice 8 trap', q['trap'], 'Choice A is the middle of the number line', 'Choice C is the mode, the tallest column', 'Choice D is the height of the tallest column')
ok('practice 8: 15 students, and the 8th value is in the column for 3', len(sib) == 15 and sib[7] == 3 and SC[0] + SC[1] + SC[2] == 7 and modes(sib) == [4] and f['note'] == 'Number of siblings')
q = G[8]; ss = [sets_in(o)[0] for o in q['options']]; sd_ = [spread(x_) for x_ in ss]
mc('practice 9', q['options'], q['correct'], None)
ok('practice 9: each set has a mean of 50, and the keyed set has the greatest standard deviation', all(mean(x_) == 50 and len(x_) == 5 for x_ in ss) and sd_.index(max(sd_)) == q['correct'] == 3 and sorted(sd_)[-1] > sorted(sd_)[-2] + 5, sd_)
ok('practice 9: the distances from 50 are the ones the solution lists', [abs(v - 50) for v in ss[3]] == [30, 15, 0, 15, 30] and max(abs(v - 50) for v in ss[2]) == 2 and max(abs(v - 50) for v in ss[1]) == 10 and sd_[0] == 0)
says('practice 9', q['stem'] + q['sol'], 'Each of the following data sets has a mean of $50$', 'in choice A every distance is $0$', 'In choice C the distances are at most $2$', 'In choice B they are at most $10$', 'In choice D they are $30$, $15$, $0$, $15$ and $30$')
says('practice 9 trap', q['trap'], 'Choice A has no spread at all: its standard deviation is $0$', 'Choices B and C are spread out, but their values stay closer to $50$')
q = G[9]; f = FG['p10']; VA = B.VALUE; cars_ = read_scatter('p10', f, VA, 'Age (years)', 'Value (thousands of dollars)'); line = lambda x__: VA['m'] * x__ + VA['b']; act = dict(cars_)[5]
mc('practice 10', q['options'], q['correct'], 1000 * (act - line(5)), others={'C': 1000 * line(5), 'D': 1000 * act, 'A': 1000})
says('practice 10', q['stem'] + q['sol'], 'the age, $x$ years, and the value, $y$ thousand dollars, of each of $%d$ used cars' % len(cars_), 'the line of best fit, $%s$' % line_tex(VA['m'], VA['b']), 'the point $(5, %d)$ for the car that is $5$ years old' % act,
     r'$-2(5) + 24 = %s$, which is $\$14{,}000$' % fmt(line(5)), r'the point is at $y = %d$, which is $\$16{,}000$' % act, '$%d - %s = %s$ thousand dollars' % (act, fmt(line(5)), fmt(act - line(5))))
says('practice 10 trap', q['trap'], 'Choice C is the predicted value and choice D is the actual value', 'Choice A is the gap for a different car')
ok('practice 10: one car is 5 years old, at 16; the line predicts 14; another car is 1 above its prediction', [p for p in cars_ if p[0] == 5] == [(5, 16)] and line(5) == 14 and any(p[1] - line(p[0]) == 1 for p in cars_ if p[0] != 5) and line_of(q['stem']) == (-2, 24))
q = G[10]; f = FG['p11']; BE = read_box('p11', f, B.BOX_EXAM); mn, q1, md, q3, mx = BE; n = nums(q['stem'])
mc('practice 11', q['options'], q['correct'], F(1, 4) * n[0], others={'B': 25, 'C': F(1, 2) * n[0], 'D': F(3, 4) * n[0]})
ok('practice 11: 80 students, the question asks about the third quartile, 85, and the right whisker is the shortest part', n == [80, q3] and q3 == 85 and f['note'] == 'Exam score'
   and mx - q3 < min(q1 - mn, md - q1, q3 - md))
says('practice 11', q['stem'] + q['sol'], 'The box plot above summarizes the exam scores of the $80$ students in a course', 'About how many of the students scored $%s$ or higher?' % fmt(q3),
     'a box plot of $%s$ scores' % fmt(n[0]), 'The right end of the box is at $%s$, so the third quartile is $%s$' % (fmt(q3), fmt(q3)), 'about a quarter of the values are at or above the third quartile', r'$\dfrac{1}{4} \cdot 80 = %s$ students' % fmt(F(1, 4) * n[0]))
says('practice 11 trap', q['trap'], 'Choice B reads $25$ percent as $25$ students', 'A quarter of $80$ students is $20$', 'Choice C is half of the students, the number at or above the median', 'Choice D is the number of students below $%s$' % fmt(q3),
     'The right whisker is the shortest part of this plot, and it still holds about a quarter of the scores')
q = G[11]; n = nums(q['stem']); pop, size, no = n[0], n[1], n[2]; yes = size - no; est = F(yes, size) * pop; est_no = F(no, size) * pop
mc('practice 12', q['options'], q['correct'], est, others={'B': est_no, 'A': est - est_no, 'C': F(yes, size) * (pop - size)})
ok('practice 12: 96 of 150 is 0.64 and 54 of 150 is 0.36', (pop, size, no, yes) == (8400, 150, 54, 96) and F(yes, size) == F(64, 100) and F(no, size) == F(36, 100) and est == 5376 and est + est_no == pop)
says('practice 12', q['stem'] + q['sol'], 'A town has $%s$ registered voters. In a random sample of $%s$ of them, $%s$ said that they do not support a plan for a new park' % (fmt(pop), fmt(size), fmt(no)),
     'a random sample of $%s$ voters, with $%s$ who do not support the plan, from a population of $%s$' % (fmt(size), fmt(no), fmt(pop)),
     '$%s - %s = %s$' % (fmt(size), fmt(no), fmt(yes)), r'$\dfrac{%s}{%s} = %s$' % (fmt(yes), fmt(size), fmt(F(yes, size))), r'$%s \cdot %s = %s$ voters' % (fmt(F(yes, size)), fmt(pop), fmt(est)))
says('practice 12 trap', q['trap'], 'Choice B uses the $%s$ voters who do not support the plan' % fmt(no), r'$\dfrac{%s}{%s} = %s$ and $%s \cdot %s = %s$' % (fmt(no), fmt(size), fmt(F(no, size)), fmt(F(no, size)), fmt(pop), fmt(est_no)), '$%s - %s = %s$' % (fmt(est), fmt(est_no), fmt(est - est_no)),
     r'$%s \cdot %s = %s$' % (fmt(F(yes, size)), fmt(pop - size), fmt(F(yes, size) * (pop - size))), 'The fraction applies to all $%s$ voters' % fmt(pop))

# ───────────────────────── 8. challenge ─────────────────────────
q = C[0]; n = nums(q['stem']); c_val = 3 * n[1] - 2 * n[0]
mc('challenge 1', q['options'], q['correct'], c_val, others={'B': 2 * n[1] - n[0], 'D': n[0] + n[1], 'A': n[1]})
says('challenge 1', q['stem'] + q['sol'], 'The mean of the numbers $a$ and $b$ is $12$. The mean of the numbers $a$, $b$ and $c$ is $15$', r'$a + b = 2 \cdot 12 = %s$' % fmt(2 * n[0]), r'$a + b + c = 3 \cdot 15 = %s$' % fmt(3 * n[1]), '$c = %s - %s = %s$' % (fmt(3 * n[1]), fmt(2 * n[0]), fmt(c_val)))
says('challenge 1 trap', q['trap'], r'Choice B is $2 \cdot 15 - 12$', 'Choice D adds the two means', 'Choice A is the second mean itself')
ok('challenge 1: any a and b with a mean of 12, together with c = 21, have a mean of 15', all(mean([a_, 24 - a_, c_val]) == 15 for a_ in (0, 5, 10, 12, 30)) and n == [12, 15])
q = C[1]; tb = first_table(q['stem']); AB = B.ABSENCES; absn = expand(dict(zip(AB['values'], AB['freqs'])))
ok('challenge 2 table: absences 0 to 4 with 9, 6, 4, 4 and 2 students', tb == [['Absences', '0', '1', '2', '3', '4'], ['Students', '9', '6', '4', '4', '2']] and tb[0][1:] == [str(v) for v in AB['values']] and tb[1][1:] == [str(v) for v in AB['freqs']], tb)
mc('challenge 2', q['options'], q['correct'], mean(absn) - median(absn), others={'D': mean(absn), 'C': median(absn), 'B': 2 - mean(absn)})
says('challenge 2', q['stem'] + q['sol'], 'each of the $%d$ students in a class was absent last month' % len(absn), products(AB['values'], AB['freqs']), r'$\dfrac{%s}{%d} = %s$' % (fmt(sum(absn)), len(absn), fmt(mean(absn))),
     'With $%d$ values, the median is the $%d$th' % (len(absn), position(len(absn))[0]), 'The first $%d$ values are $0$ and the next $%d$ are $1$, so the $13$th value is $%s$' % (AB['freqs'][0], AB['freqs'][1], fmt(median(absn))),
     '$%s - %s = %s$' % (fmt(mean(absn)), fmt(median(absn)), fmt(mean(absn) - median(absn))))
says('challenge 2 trap', q['trap'], 'Choice D is the mean, and choice C is the median', 'Choice B uses $2$, the middle of the top row, as the median: $2 - %s$' % fmt(mean(absn)))
ok('challenge 2: 25 students, 34 absences, mean 1.36, median 1', (len(absn), sum(absn), mean(absn), median(absn)) == (25, 34, F('1.36'), 1) and AB['values'][2] == 2 and AB['freqs'][0] < 13 <= AB['freqs'][0] + AB['freqs'][1])
q = C[2]; n = nums(q['stem']); later = (n[3] * n[4] - n[0] * n[1]) / n[2]
mc('challenge 3', q['options'], q['correct'], later, others={'B': n[1] + 2, 'A': n[4], 'D': later + 1})
says('challenge 3', q['stem'] + q['sol'], 'The $24$ students in a class have a mean test score of $75$', 'After $6$ more students take the test, the mean score for all $30$ students is $76$', r'$24 \cdot 75 = %s$' % fmt(n[0] * n[1]), r'$30 \cdot 76 = %s$' % fmt(n[3] * n[4]),
     '$%s - %s = %s$' % (fmt(n[3] * n[4]), fmt(n[0] * n[1]), fmt(n[3] * n[4] - n[0] * n[1])), r'$\dfrac{%s}{6} = %s$' % (fmt(n[3] * n[4] - n[0] * n[1]), fmt(later)))
says('challenge 3 trap', q['trap'], 'Choice B places the $6$ students only $2$ points above the old mean', 'Choice A is the new mean itself', 'Choice D is one point too high')
ok('challenge 3: numbers read; 24 students at 75 and 6 at 80 give 30 at 76, and 6 at 77 would not', n[:6] == [24, 75, 6, 30, 76, 6] and combined((24, 75), (6, later)) == 76 and combined((24, 75), (6, 77)) < 76 and n[0] + n[2] == n[3] and later == 80)
q = C[3]; f = FG['c4']; ten = read_dots('c4', f, [(None, B.TEN)], 2, 12)[0]
mc('challenge 4', q['options'], q['correct'], mean(ten), others={'A': median(ten), 'D': F(2 + 12, 2), 'C': 6})
says('challenge 4', q['stem'] + q['sol'], 'The dot plot above shows $%d$ data values' % len(ten), 'the dots show %s' % listing(ten, ' and '), '$%s = %s$' % (plus(ten), fmt(sum(ten))), r'$\dfrac{%s}{%d} = %s$' % (fmt(sum(ten)), len(ten), fmt(mean(ten))),
     'so the eleventh value is $%s$' % fmt(mean(ten)), r'$\dfrac{%s + %s}{11} = %s$' % (fmt(sum(ten)), fmt(mean(ten)), fmt(mean(ten))))
says('challenge 4 trap', q['trap'], 'Choice A is the median and the mode of the data, not the mean', 'The value $12$ pulls the mean above the median', 'Choice D is the middle of the number line')
ok('challenge 4: 10 values, mean 5, median 4, mode 4; adding 5 leaves the mean at 5 and no other choice does', (len(ten), mean(ten), median(ten), modes(ten)) == (10, 5, 4, [4]) and mean(ten + [mean(ten)]) == 5
   and all(mean(ten + [F(v)]) != 5 for v in (4, 6, 7)) and max(ten) == 12 and mean(ten) > median(ten) and 'note' not in f)
q = C[4]; n = nums(q['stem']); base = [n[0] - n[1], n[0] + n[1]]; newd = [v * n[2] + n[3] for v in base]
mc('challenge 5', q['options'], q['correct'], None)
ok('challenge 5: a data set with mean 20 and standard deviation 4 becomes one with mean 65 and standard deviation 12', n == [20, 4, 3, 5] and mean(base) == 20 and abs(spread(base) - 4) < 1e-9 and mean(newd) == 65 and abs(spread(newd) - 12) < 1e-9)
ok('challenge 5: the keyed choice says so, and the other three differ from it', q['options'][q['correct']] == 'Mean $%s$, standard deviation $%s$' % (fmt(mean(newd)), fmt(F(round(spread(newd)))))
   and [nums(o) for o in q['options']] == [[60, 12], [65, 4], [65, 17], [65, 12]], [nums(o) for o in q['options']])
says('challenge 5', q['stem'] + q['sol'], 'A data set has a mean of $20$ and a standard deviation of $4$', 'Each value in the data set is multiplied by $3$, and then $5$ is added to each result', '$3(20) + 5 = %s$' % fmt(mean(newd)), r'the standard deviation is $3 \cdot 4 = 12$', 'The standard deviation is still $12$')
says('challenge 5 trap', q['trap'], 'Choice C adds $5$ to the standard deviation', 'choice B leaves the standard deviation at $4$', 'Choice A leaves the $5$ out of the mean')
ok('challenge 5 trap: the three other choices are the mistakes named', (3 * 20, 12) == (60, 12) and (65, 4) == (3 * 20 + 5, 4) and (65, 17) == (65, 12 + 5))
q = C[5]; pp = [(F(a_), F(b_)) for a_, b_ in re.findall(r'\$\((\d+), (\d+)\)\$', q['stem'])]; xq = F(re.search(r'\$x = (\d+)\$', q['stem']).group(1))
slope = (pp[1][1] - pp[0][1]) / (pp[1][0] - pp[0][0]); icpt = pp[0][1] - slope * pp[0][0]
mc('challenge 6', q['options'], q['correct'], slope * xq + icpt, others={'A': slope * xq, 'C': pp[1][1] + xq, 'D': pp[1][1] / pp[1][0] * xq})
says('challenge 6', q['stem'] + q['sol'], 'passes through the points $(2, 30)$ and $(10, 54)$', r'$\dfrac{54 - 30}{10 - 2} = \dfrac{24}{8} = %s$' % fmt(slope), '$30 - 3(2) = %s$' % fmt(icpt), 'The line is $%s$' % line_tex(slope, icpt), '$3(14) + 24 = %s$' % fmt(slope * xq + icpt),
     r'$y$ rises by $3 \cdot 4 = 12$: $54 + 12 = %s$' % fmt(slope * xq + icpt))
says('challenge 6 trap', q['trap'], r'Choice A uses the slope without the intercept: $3 \cdot 14$', 'Choice C adds $14$ to $54$', r'Choice D uses $\dfrac{54}{10}$ as the slope')
ok('challenge 6: the line y = 3x + 24 passes through both points and gives 66 at x = 14', pp == [(2, 30), (10, 54)] and all(slope * a_ + icpt == b_ for a_, b_ in pp) and (slope, icpt, xq) == (3, 24, 14) and slope * xq + icpt == 66)

# ───────────────────────── 9. exit ticket ─────────────────────────
q = E[0]; d = nums(q['q'])
mc('exit 1', q['opts'], q['correct'], median(d), others={'C': mean(d), 'A': modes(d)[0]})
says('exit 1', q['q'] + q['exp'], 'the median of the data %s' % listing(d, ' and '), 'In order the values are %s, and the middle value is $%s$' % (listing(sorted(d)), fmt(median(d))), 'The value $%s$ is the mean, and $%s$ is the mode' % (fmt(mean(d)), fmt(modes(d)[0])))
ok('exit 1: five values with one mode', len(d) == 5 and modes(d) == [4])
q = E[1]; n = nums(q['q']); d = n[2:]; x_ = n[0] * n[1] - sum(d)
mc('exit 2', q['opts'], q['correct'], x_, others={'B': n[1]})
says('exit 2', q['q'] + q['exp'], 'The mean of $4$ numbers is $18$. Three of the numbers are %s' % listing(d, ' and '), r'$4 \cdot 18 = %s$' % fmt(n[0] * n[1]), 'add to $%s$' % fmt(sum(d)), '$%s - %s = %s$' % (fmt(n[0] * n[1]), fmt(sum(d)), fmt(x_)))
ok('exit 2: with the fourth number the mean is 18', mean(d + [x_]) == 18 and len(d) == 3)
q = E[2]; n = nums(q['q']); goals = combined((n[1], n[0]), (n[3], n[2]))
mc('exit 3', q['opts'], q['correct'], goals, others={'B': mean([n[0], n[2]]), 'D': n[0]})
says('exit 3', q['q'] + q['exp'], 'a mean of $3$ goals per game in its first $4$ games and a mean of $6$ goals per game in its next $2$ games', 'for all $%s$ games' % fmt(n[1] + n[3]), r'$4 \cdot 3 = %s$ and $2 \cdot 6 = %s$' % (fmt(n[1] * n[0]), fmt(n[3] * n[2])),
     r'$\dfrac{%s}{%s} = %s$' % (fmt(n[1] * n[0] + n[3] * n[2]), fmt(n[1] + n[3]), fmt(goals)), 'The value $%s$ is the plain average of $3$ and $6$' % fmt(mean([n[0], n[2]])), 'the first group has twice as many games')
ok('exit 3: numbers read, and the first group has twice as many games', n == [3, 4, 6, 2, 6] and n[1] == 2 * n[3] and goals == 4)

# ───────────────────────── 10. equations, formulas left to reading ─────────────────────────
KNOWN = {
    'rule 2 ex E': [{'x': 87}],
    'rule 7': [{'x': 0}],
    'rule 7 ex A': [{'x': 6, 'y': 80}],                       # a point on the line y = 4x + 56; the line itself is refitted above
    'rule 7 ex E': [{'x': 12}],
    'step 7 prob': [{'x': 7, 'y': 54}], 'step 7 sol': [{'x': 7, 'y': 54}],
    'step 7 quick check': [{'x': 12, 'y': 38}],
    'skill E3': [{'x': 8, 'y': 30}],
    'skill E4': [{'x': 10, 'y': 8}],
    'practice 10': [{'x': 5, 'y': 14}, {'y': 16}],            # the predicted value, then the actual value read from the point
    'challenge 1': [{'a': 10, 'b': 14, 'c': 21}],             # any a and b that add to 24
    'challenge 6': [{'x': 14, 'y': 66}, {'x': 10, 'y': 54}],
}
EXPECTED_LEFT = []
EXPECTED_SKIPPED = [
    ('rule 1', r'\text{mean} = \dfrac{\text{sum of the values}}{\text{number of values}}'),
    ('rule 2', r'\text{sum} = \text{mean} \cdot \text{number of values}'),
    ('rule 3', r'\text{mean} = \dfrac{\text{sum of the group totals}}{\text{total number of values}}'),
    ('rule 4', r'\text{new mean} = \dfrac{\text{old total} + \text{new value}}{\text{old count} + 1}'),
    ('rule 6', r'\text{range} = \text{greatest value} - \text{least value}'),
    ('step 2 rule', r'\text{sum} = \text{mean} \cdot \text{number of values}'),
    ('step 3 rule', r'\text{mean} = \dfrac{\text{sum of the group totals}}{\text{total number of values}}'),
    ('step 4 rule', r'\text{new mean} = \dfrac{\text{old total} + \text{new value}}{\text{old count} + 1}'),
    ('step 6 rule', r'\text{range} = \text{greatest value} - \text{least value}'),
    ('rule 8', r'\text{IQR} = Q_3 - Q_1'),
    ('step 8 rule', r'\text{IQR} = Q_3 - Q_1'),
]
# the quartiles that the sheet names, each worked out again here from the data of its own example or question
def q13(text, a, b):
    q_ = quartiles(nums(text)[a:b]); return q_[0], q_[2]
NAMED_VALUES = {}
for label_, text_, a_, b_ in (('rule 8 ex A', example(8, 'A'), 1, 12), ('rule 8 ex B', example(8, 'B'), 1, 9), ('step 8 sol', S[7]['prob'], 1, 11), ('skill F2', FL[5]['items'][1]['q'], 0, 9)):
    NAMED_VALUES[(label_, 'Q_1')], NAMED_VALUES[(label_, 'Q_3')] = [[v_] for v_ in q13(text_, a_, b_)]
NAMED_VALUES[('skill F3', 'Q_1')], NAMED_VALUES[('skill F3', 'Q_3')] = [B.BOX_HOURS['five'][1]], [B.BOX_HOURS['five'][3]]
settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES)
# the formulas on each step card are the ones in the rule's own formula box
RULE_FORMULAS = formulas(joined(re.sub(r'</?span[^>]*>', '', RU)))
for k, s in enumerate(S, 1):
    for f_ in formulas(joined(s['rule'])):
        if '=' in f_:
            ok('step %d: the formula on the card is on the rules page: %s' % (k, f_[:50]), f_ in RULE_FORMULAS and ('step %d rule' % k, f_) in EXPECTED_SKIPPED)

EXPECT = dict(rules=9, starred=5, mistakes=8, keys=('BCADBCCBDBAD', 'CACBDB', 'BAC'), skill_typed=23, skill_mc=3, micro_typed=8)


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
ok('12 practice questions, 6 challenge questions, 3 exit questions, 6 Skill Practice sections of 4 and one of 2', (len(G), len(C), len(E)) == (12, 6, 3) and [len(sec['items']) for sec in FL] == [4] * 6 + [2])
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
ok('%d questions on the sheet' % len(setups), len(setups) == len(S) * 2 + 26 + 12 + 6 + 3, len(setups))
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
