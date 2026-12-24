#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Ratios, Rates and Percents.

Usage:
    python3 verify_act_ratios_rates_percents.py        (add -v to list every equality that was recomputed)

It imports build_act_ratios_rates_percents.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy;
  2. every ratio split, proportion, unit rate, conversion, percent, multiplier, average speed and variation that the
     sheet states, against a value that this script finds on its own from the numbers printed in the question (it reads
     the ratio, the percents and the other numbers out of the text and works the question again);
  3. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  4. every typed answer, through a Python copy of the sheet's grader;
  5. the two tables and the 5 figures: the tape diagram, the blueprint, the price bars, the two variation graphs and the
     trip graph are read back from the drawing and compared with the numbers in the text;
  6. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_ratios_rates_percents as B

LETTER_NAMES = 'abcdknprtxyzP'                              # letters that stand for numbers on this sheet
NAME_SIDES = []                                             # no formula on this sheet names a quantity and gives it a number
NOTATION = []
PRE = [(r'\bab\b', 'a*b'), (r'\bad\b', 'a*d'), (r'\bbc\b', 'b*c'), (r'\brt\b', 'r*t'), (r'\bkx\b', 'k*x'), (r'\bxy\b', 'x*y')]   # two letters side by side are a product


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
# ───────────────────────── 2. ratios, rates and percents: the tools ─────────────────────────
INCH_FT, FT_YD, FT_MI, SEC_MIN, MIN_HR, HR_DAY = 12, 3, 5280, 60, 60, 24


def fmt(v):
    """A number as the sheet prints it: 1{,}600, 8.5, -3."""
    v = v if isinstance(v, F) else F(str(v))
    if v.denominator == 1:
        s_ = str(abs(v.numerator)); s_ = s_ if len(s_) < 4 else s_[:-3] + '{,}' + s_[-3:]
    else:
        s_ = ('%.6f' % float(abs(v))).rstrip('0')
        assert F(s_) == abs(v), v
    return ('-' if v < 0 else '') + s_


def usd(v):
    """A dollar amount with cents, as the sheet prints it: 46.40."""
    s_ = '%.2f' % float(v)
    assert F(s_) == F(v), v
    return s_


def says(label, text, *phrases):
    """The text prints each phrase. A long line that the sheet prints in two or three pieces for a phone is read as one."""
    raw = re.sub(r'</?span[^>]*>', '', text); one = joined(raw)
    for p in phrases:
        ok('%s: prints %s' % (label, p), p in raw or p in one, p)


def parse_table(html):
    rows = re.findall(r'<tr>(.*?)</tr>', html, flags=re.S)
    return [[' '.join(re.sub(r'<[^>]+>|\$|&nbsp;', ' ', c_).split()) for c_ in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r_, flags=re.S)] for r_ in rows]


def first_table(html):
    return parse_table(html[html.index('<table'):html.index('</table>') + 8])


def plain(text):
    return re.sub(r'</?span[^>]*>', '', text)


def ratios_in(text):
    """The ratios written with colons, such as 3 : 5 or 4 : 3 : 1, as lists of whole numbers, in the order printed."""
    return [[F(x_) for x_ in f_.split(' : ')] for f_ in formulas(plain(text)) if re.fullmatch(r'\d+(?: : \d+)+', f_)]


def pcts(text):
    """The percents printed on their own, in order: 37.5\\% is 37.5."""
    return [F(f_[:-2]) for f_ in formulas(plain(text)) if re.fullmatch(r'\d+(?:\.\d+)?\\%', f_)]


def lets(text):
    """The values given to letters, such as y = 18, in order: [('y', 18), ...]."""
    return [(m_.group(1), F(m_.group(2))) for m_ in (re.fullmatch(r'([a-zA-Z]) = (\d+(?:\.\d+)?)', f_) for f_ in formulas(plain(text))) if m_]


def split(total, ratio):
    """A total shared in a ratio: the size of one part, and each share."""
    one = F(total) / sum(ratio)
    return one, [one * r_ for r_ in ratio]


def of(p, whole):
    """p percent of a number."""
    return F(p) / 100 * F(whole)


def change(old, new):
    """The percent change from old to new, as a number of percent (negative for a decrease)."""
    return (F(new) - F(old)) / F(old) * 100


def up(p):
    return 1 + F(p) / 100


def down(p):
    return 1 - F(p) / 100


def avg_speed(*legs):
    """Total distance over total time; each leg is (distance, speed)."""
    return sum(F(d_) for d_, _ in legs) / sum(F(d_) / F(s_) for d_, s_ in legs)


def hm(hours):
    """A number of hours as whole hours and minutes."""
    h_ = int(hours)
    return h_, (F(hours) - h_) * 60


def clock(minutes):
    """Minutes after midnight as the sheet prints a time: 9:15 a.m., 1:00 p.m."""
    h_, m_ = divmod(int(minutes), 60)
    return '%d:%02d %s' % ((h_ - 1) % 12 + 1, m_, 'a.m.' if h_ < 12 else 'p.m.')


def together(*times):
    """The time for a job when workers who need the given times alone all work at once: their rates add."""
    return 1 / sum(F(1) / F(t_) for t_ in times)


def apart(both, one):
    """The time the second worker needs alone, from the time for both and the time for the first: the rates subtract.
    The same subtraction gives the time to fill a tank through a pipe (first number) while a drain (second number) is open."""
    return 1 / (F(1) / F(both) - F(1) / F(one))


def mix(*parts):
    """Mixtures given as (amount, percent): the amount of the ingredient, the total amount, and the percent of the whole mixture."""
    ing = sum(F(a_) * F(p_) / 100 for a_, p_ in parts); tot = sum(F(a_) for a_, _ in parts)
    return ing, tot, ing / tot * 100


def typed_percent(label, accept, value, bad_forms=()):
    """A percent answer: the key is the number of percent, and the same number with a percent sign is listed as well.
    The decimal form of the percent (0.25 for 25 percent) is not an answer to a question that asks for a percent."""
    got = parse_val(accept[0])
    ok('%s: key %s is the recomputed percent' % (label, accept[0]), got is not None and abs(got - float(value)) < 1e-9, (got, value))
    ok('%s: the key with a percent sign is the only other listed form' % label, accept == [accept[0], accept[0] + '%'], accept)
    for g in (accept[0], accept[0] + '%', accept[0] + ' %', accept[0] + '.0'):
        ok('%s: accepts "%s"' % (label, g), answer_matches(g, accept))
    for b in list(bad_forms) + [fmt(F(str(value)) / 100)]:
        ok('%s: does not accept "%s"' % (label, b), not answer_matches(b, accept))


# the tools agree with the definitions they stand for
ok('tools: a total of 40 in the ratio 3 : 5 is 15 and 25', split(40, [3, 5]) == (5, [15, 25]) and split(24, [4, 3, 1]) == (3, [12, 9, 3]))
ok('tools: percent of, percent change and multipliers', of(35, 80) == 28 and change(80, 100) == 25 and change(100, 80) == -20 and up(18) == F('1.18') and down(30) == F('0.7'))
ok('tools: average speed is total distance over total time', avg_speed((120, 60), (120, 40)) == 48 and avg_speed((90, 45), (60, 60)) == 50 and hm(F('3.75')) == (3, 45))
ok('tools: clock times', (clock(555), clock(735), clock(780), clock(0), clock(719), clock(720)) == ('9:15 a.m.', '12:15 p.m.', '1:00 p.m.', '12:00 a.m.', '11:59 a.m.', '12:00 p.m.'))
ok('tools: readers', ratios_in(r'a $3 : 5$ b $a : b$ c $4 : 3 : 1$') == [[3, 5], [4, 3, 1]] and pcts(r'$37.5\%$ and $\dfrac{1}{4} = 25\%$ and $8\%$') == [F('37.5'), 8]
   and lets(r'$y = 18$ when $x = 6$, so $k = \dfrac{18}{6} = 3$') == [('y', 18), ('x', 6)])
ok('tools: rates add for work done together, and amounts add for mixtures', together(6, 3) == 2 and together(20, 30) == 12 and together(10, 10) == 5 and apart(6, 10) == 15 and together(10, 15) == 6
   and mix((10, 20), (30, 40)) == (14, 40, 35) and mix((8, 30), (4, 0)) == (F('2.4'), 12, 20))
a_, b_ = sp.symbols('a b', positive=True)
ok('tools: the shortcut ab/(a + b) is the same as adding the two rates', sp.simplify(1 / (1 / a_ + 1 / b_) - a_ * b_ / (a_ + b_)) == 0)


# ───────────────────────── 3. the figures, read back from the drawings ─────────────────────────
def near(a, b, tol=0.11):
    return abs(a - b) <= tol


def read_tape(name, f):
    """The tape diagram: how many boxes of each color, and the number printed in each box."""
    tiles = f['polys']
    kinds = [p['cls'] for p in tiles]
    a_ = kinds.count('tile'); b_ = kinds.count('tile2')
    ok('%s: the boxes of the first color come first, then the boxes of the second color' % name, kinds == ['tile'] * a_ + ['tile2'] * b_ and a_ and b_, kinds)
    widths = [p['pts'][1][0] - p['pts'][0][0] for p in tiles]
    ok('%s: the boxes are the same size' % name, max(widths) - min(widths) <= 0.21 and len({(p['pts'][0][1], p['pts'][2][1]) for p in tiles}) == 1, widths)
    ok('%s: the boxes sit side by side' % name, all(near(tiles[k]['pts'][1][0], tiles[k + 1]['pts'][0][0]) for k in range(len(tiles) - 1)))
    inside = [t_ for t_ in f['texts'] if t_.get('cls') == 'up']
    ok('%s: one number in each box, in the middle of it' % name, len(inside) == len(tiles) and all(near(t_['at'][0], (p['pts'][0][0] + p['pts'][1][0]) / 2, 0.3)
       and p['pts'][0][1] < t_['at'][1] < p['pts'][2][1] for t_, p in zip(inside, tiles)))
    ok('%s: every box holds the same number' % name, len({t_['t'] for t_ in inside}) == 1, [t_['t'] for t_ in inside])
    labels = [t_ for t_ in f['texts'] if t_.get('cls') == 'note']
    mids = [(tiles[0]['pts'][0][0] + tiles[a_ - 1]['pts'][1][0]) / 2, (tiles[a_]['pts'][0][0] + tiles[-1]['pts'][1][0]) / 2]
    ok('%s: a label over the middle of each group' % name, len(labels) == 2 and all(near(t_['at'][0], m_, 0.3) and t_['at'][1] > tiles[0]['pts'][2][1] for t_, m_ in zip(labels, mids)), [t_['at'] for t_ in labels])
    ok('%s: nothing else is drawn' % name, len(f['texts']) == len(tiles) + 2 and not f['segs'] and not f['dots'])
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return a_, b_, int(inside[0]['t']), [t_['t'] for t_ in labels]


def read_blueprint(name, f):
    """The blueprint: the rectangle's two lengths in the units of the drawing, the labels on its sides, and the scale in the caption."""
    ok('%s: one rectangle' % name, len(f['polys']) == 1 and len(f['polys'][0]['pts']) == 4 and not f.get('segs') and not f.get('texts'))
    p = f['polys'][0]['pts']
    w_, h_ = p[1][0] - p[0][0], p[2][1] - p[1][1]
    ok('%s: the corners are square' % name, p[0][1] == p[1][1] and p[1][0] == p[2][0] and p[2][1] == p[3][1] and p[3][0] == p[0][0])
    ok('%s: the box of the drawing is the rectangle, so both directions use one scale' % name, f['box'] == [p[0][0], p[0][1], p[2][0], p[2][1]], f['box'])
    bottom, left = f['sides']
    ok('%s: the first label is on the bottom side and the second on the left side' % name, (bottom['a'], bottom['b']) == (p[0], p[1]) and (left['a'], left['b']) == (p[0], p[3]) and bottom['off'] < 0 and left['off'] > 0)
    m_ = re.fullmatch(r'Scale: (\d+) inches = (\d+) feet', f['note'])
    ok('%s: the caption gives the scale' % name, m_ is not None, f['note'])
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return w_, h_, bottom['t'], left['t'], F(m_.group(1)), F(m_.group(2))


def read_price_bars(name, f):
    """The two price bars: the lengths of the original bar, the same length in the new bar and the added part, and the labels."""
    top, base, added = f['polys']
    L = lambda p: p['pts'][1][0] - p['pts'][0][0]
    ok('%s: the new bar starts with a copy of the original bar, and the added part follows it in the second color' % name,
       (top['cls'], base['cls'], added['cls']) == ('tile', 'tile', 'tile2') and top['pts'][0][0] == base['pts'][0][0] and L(top) == L(base) and base['pts'][1][0] == added['pts'][0][0])
    ok('%s: the original bar is above the new bar, and the bars are the same height' % name, top['pts'][0][1] > base['pts'][2][1] and len({p['pts'][2][1] - p['pts'][0][1] for p in f['polys']}) == 1
       and (base['pts'][0][1], base['pts'][2][1]) == (added['pts'][0][1], added['pts'][2][1]))
    lab = {}
    for t_ in f['texts']:
        m_ = re.fullmatch(r'(original|new): (\d+)|\+(\d+)', t_['t'])
        ok('%s: label "%s" is read' % (name, t_['t']), m_ is not None)
        lab[m_.group(1) or 'plus'] = (F(m_.group(2) or m_.group(3)), t_)
    ok('%s: three labels' % name, set(lab) == {'original', 'new', 'plus'} and len(f['texts']) == 3)
    ok('%s: each bar is labeled at its right end, and the added part is labeled inside it' % name,
       lab['original'][1]['at'][0] > top['pts'][1][0] and top['pts'][0][1] < lab['original'][1]['at'][1] < top['pts'][2][1]
       and lab['new'][1]['at'][0] > added['pts'][1][0] and added['pts'][0][1] < lab['new'][1]['at'][1] < added['pts'][2][1]
       and added['pts'][0][0] < lab['plus'][1]['at'][0] < added['pts'][1][0] and added['pts'][0][1] < lab['plus'][1]['at'][1] < added['pts'][2][1])
    old, new, plus_ = lab['original'][0], lab['new'][0], lab['plus'][0]
    ok('%s: the lengths are in proportion to the labels' % name, F(str(L(top))) / old == F(str(L(base) + L(added))) / new == F(str(L(added))) / plus_, (L(top), L(added)))
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return old, new, plus_


def read_variation(name, f):
    """The two small graphs: a straight line from the origin, and a curve whose two distances from the axes have a constant product."""
    axes = [g for g in f['segs'] if g['cls'] == 'ax']; lines = [g for g in f['segs'] if g['cls'] == 'ln']
    origins = sorted({tuple(g['a']) for g in axes})
    ok('%s: two pairs of axes, each pair from its own origin' % name, len(axes) == 4 and len(origins) == 2 and len(f['segs']) == len(axes) + len(lines), origins)
    out = []
    for k, (ox, oy) in enumerate(origins):
        mine = [g for g in axes if tuple(g['a']) == (ox, oy)]
        xax = [g for g in mine if g['b'][1] == oy][0]; yax = [g for g in mine if g['b'][0] == ox][0]
        ok('%s panel %d: one axis runs right and one runs up' % (name, k + 1), len(mine) == 2 and xax['b'][0] > ox and yax['b'][1] > oy)
        part = [g for g in lines if ox - 0.01 <= g['a'][0] <= xax['b'][0]]
        pts = [part[0]['a']] + [g['b'] for g in part]
        ok('%s panel %d: the graph is one connected path inside its axes' % (name, k + 1), all(part[i]['b'] == part[i + 1]['a'] for i in range(len(part) - 1))
           and all(ox <= p[0] <= xax['b'][0] and oy <= p[1] <= yax['b'][1] for p in pts), pts[:3])
        out.append((ox, oy, pts, xax, yax))
    ok('%s: every drawn piece belongs to one of the two graphs' % name, sum(len(o[2]) - 1 for o in out) == len(lines))
    ox, oy, pts, xax, yax = out[0]
    ok('%s: the direct variation is a single straight segment that starts at the origin and rises' % name, len(pts) == 2 and tuple(pts[0]) == (ox, oy) and pts[1][0] > ox and pts[1][1] > oy, pts)
    ox, oy, pts, xax, yax = out[1]
    prods = [(p[0] - ox) * (p[1] - oy) for p in pts]
    ok('%s: on the inverse variation, the product of the two distances from the axes stays the same (within the rounding of the drawing)' % name, max(prods) / min(prods) < 1.012 and len(pts) >= 20, (min(prods), max(prods)))
    ok('%s: the inverse variation falls as it moves right and touches neither axis' % name, all(pts[i][0] < pts[i + 1][0] and pts[i][1] > pts[i + 1][1] for i in range(len(pts) - 1))
       and min(p[0] for p in pts) - ox >= 8 and min(p[1] for p in pts) - oy >= 8)
    ok('%s: the curve drops quickly, then levels off' % name, (pts[0][1] - pts[5][1]) > 5 * (pts[-6][1] - pts[-1][1]) > 0)
    titles = [t_ for t_ in f['texts'] if t_.get('cls') == 'note']
    ok('%s: each graph has its title above it' % name, [t_['t'] for t_ in titles] == ['Direct: y = kx', 'Inverse: xy = k']
       and all(o[0] < t_['at'][0] < o[3]['b'][0] and t_['at'][1] > o[4]['b'][1] for t_, o in zip(titles, out)))
    letters = [t_ for t_ in f['texts'] if t_.get('cls') != 'note']
    ok('%s: each axis is named x or y at its end' % name, [t_['t'] for t_ in letters] == ['x', 'y', 'x', 'y']
       and all(letters[2 * k]['at'][0] > o[3]['b'][0] and letters[2 * k]['at'][1] == o[1] and letters[2 * k + 1]['at'][0] == o[0] and letters[2 * k + 1]['at'][1] > o[4]['b'][1] for k, o in enumerate(out)))
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)


def read_trip(name, f):
    """The distance-time graph: each corner of the path is read against the numbers on the two axes, the way a student reads it."""
    xs = sorted((t_['at'][0], int(t_['t'])) for t_ in f['texts'] if t_.get('cls') == 'up' and t_.get('anc') != 'end')
    ys = sorted((t_['at'][1], int(t_['t'])) for t_ in f['texts'] if t_.get('cls') == 'up' and t_.get('anc') == 'end')
    ok('%s: the time axis is numbered 0, 1, 2, ... and the distance axis 0, 10, 20, ...' % name, [v for _, v in xs] == list(range(len(xs))) and [v for _, v in ys] == list(range(0, 10 * len(ys), 10)), (xs, ys))
    ok('%s: the numbers on each axis are evenly spaced' % name, all(near(x_, xs[0][0] + (xs[-1][0] - xs[0][0]) * v / xs[-1][1]) for x_, v in xs)
       and all(near(y_, ys[0][0] + (ys[-1][0] - ys[0][0]) * v / ys[-1][1]) for y_, v in ys))
    hours = lambda px: (px - xs[0][0]) / (xs[-1][0] - xs[0][0]) * xs[-1][1]
    miles = lambda py: (py - ys[0][0]) / (ys[-1][0] - ys[0][0]) * ys[-1][1]
    axes = [g for g in f['segs'] if g['cls'] == 'ax']
    ok('%s: two axes that start where both scales read 0' % name, len(axes) == 2 and all(near(g['a'][0], xs[0][0]) and near(g['a'][1], ys[0][0]) for g in axes)
       and axes[0]['b'][0] >= xs[-1][0] and axes[1]['b'][1] >= ys[-1][0])
    grid = [p for p in f['polys'] if p['cls'] == 'grid']
    vert = sorted((p['pts'][0][0] + p['pts'][1][0]) / 2 for p in grid if p['pts'][1][0] - p['pts'][0][0] < 2)
    horiz = sorted((p['pts'][0][1] + p['pts'][2][1]) / 2 for p in grid if p['pts'][2][1] - p['pts'][0][1] < 2)
    ok('%s: one grid line at each number above 0 on both axes, and nothing else behind the graph' % name, len(grid) == len(f['polys']) == len(vert) + len(horiz)
       and len(vert) == len(xs) - 1 and len(horiz) == len(ys) - 1 and all(near(a_, b_) for a_, (b_, _) in zip(vert, xs[1:])) and all(near(a_, b_) for a_, (b_, _) in zip(horiz, ys[1:])), (len(vert), len(horiz)))
    path = [g for g in f['segs'] if g['cls'] == 'ln']
    pts = [path[0]['a']] + [g['b'] for g in path]
    ok('%s: the trip is one connected path' % name, all(path[i]['b'] == path[i + 1]['a'] for i in range(len(path) - 1)) and len(f['segs']) == len(path) + 2)
    read = [(hours(p[0]), miles(p[1])) for p in pts]
    ok('%s: every corner of the path sits on a grid crossing' % name, all(abs(h_ - round(h_)) < 0.01 and abs(m_ - round(m_)) < 0.1 and round(m_) % 10 == 0 for h_, m_ in read), read)
    ok('%s: a dot marks each corner' % name, f['dots'] == pts)
    names_ = [t_ for t_ in f['texts'] if t_.get('cls') == 'note']
    ok('%s: the axes are named' % name, [t_['t'] for t_ in names_] == ['Time (hours)', 'Distance from home (miles)'] and names_[0]['at'][1] < min(t_['at'][1] for t_ in f['texts'] if t_ not in names_)
       and names_[1]['at'][1] > axes[1]['b'][1] and len(f['texts']) == len(xs) + len(ys) + 2)
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    return [(round(h_), round(m_)) for h_, m_ in read]


# ───────────────────────── 4. the rules page ─────────────────────────
t = B.PAGE['main_idea']; n = nums(t)
ok('main idea: 6 eggs for 4 people is 12 eggs for 8 people, and adding 4 eggs would give 10', n == [4, 6, 8, 12, 10] and n[1] * n[2] / n[0] == n[3] and n[1] + (n[2] - n[0]) == n[4] and n[2] == 2 * n[0], n)
intro = RU[:RU.index('Rule 1</span>')]
ok('rules intro: the reporting category and its share', 'Integrating Essential Skills' in intro and nums(intro) == [20] and 'rates and percentages and proportional relationships' in intro)

# Rule 1: ratios
t = rule_text(1); box = t[:t.index('Example A</span>')]
ok('rule 1 box: 6 : 10 is the same ratio as 3 : 5', ratios_in(box) == [[3, 5], [6, 10], [3, 5]] and F(6, 10) == F(3, 5), ratios_in(box))
says('rule 1 box', box, r'a ratio of $a : b$ splits the total into $a + b$ equal parts', r'the first quantity is $\dfrac{a}{a + b}$ of the total, and the second is $\dfrac{b}{a + b}$ of the total',
     r'a ratio of $a : b : c$ works the same way, with $a + b + c$ parts')
for a_, b_, tot in ((3, 5, 40), (2, 7, 63), (5, 3, 96)):
    one_, sh = split(tot, [a_, b_])
    ok('rule 1 box: with %d : %d the shares are a/(a + b) and b/(a + b) of %d' % (a_, b_, tot), sh == [F(a_, a_ + b_) * tot, F(b_, a_ + b_) * tot] and sum(sh) == tot)
ga, gb, one, labs = read_tape('r_tape', FG['r_tape'])
t = example(1, 'A'); r_ = ratios_in(t)[0]; total = nums(t)[0]; one_, (g1, g2) = split(total, r_)
ok('rule 1 figure: the tape diagram shows the jar of Example A', [ga, gb] == r_ and one == one_ and (ga + gb) * one == total and labs == ['gold: %d parts' % ga, 'green: %d parts' % gb]
   and FG['r_tape']['note'] == '%d equal parts hold %d beads, so 1 part is %d beads' % (ga + gb, total, one) and B.BEADS == dict(a=3, b=5, total=40, names=('gold', 'green')), (ga, gb, one, labs))
says('rule 1 ex A', t, 'gold beads to green beads in a jar is $%s : %s$, and the jar holds $%s$ beads' % (fmt(r_[0]), fmt(r_[1]), fmt(total)), 'There are $%s + %s = %s$ parts' % (fmt(r_[0]), fmt(r_[1]), fmt(sum(r_))),
     r'one part is $\dfrac{%s}{%s} = %s$ beads' % (fmt(total), fmt(sum(r_)), fmt(one_)), r'$%s \cdot %s = %s$ gold beads and $%s \cdot %s = %s$ green beads' % (fmt(r_[0]), fmt(one_), fmt(g1), fmt(r_[1]), fmt(one_), fmt(g2)))
ok('rule 1 ex A: 15 gold beads and 25 green beads', (g1, g2) == (15, 25) and g1 + g2 == total and F(g1, g2) == F(r_[0], r_[1]))
t = example(1, 'B'); share = F(r_[0], sum(r_))
says('rule 1 ex B', t, r'the gold beads are $\dfrac{%s}{%s}$ of the total, not $\dfrac{%s}{%s}$' % (r_[0], sum(r_), r_[0], r_[1]), r'$\dfrac{3}{8} = %s = %s\%%$ of the beads are gold' % (fmt(share), fmt(share * 100)))
ok('rule 1 ex B: 15 of the 40 beads is 37.5 percent', F(g1, total) == share == F('0.375'))
t = example(1, 'C'); r_c = ratios_in(t)[0]; adults = nums(t)[0]; one_c = adults / r_c[0]; kids = one_c * r_c[1]
says('rule 1 ex C', t, 'adults to children on a field trip is $3 : 11$, and there are $12$ adults', r'One part is $\dfrac{%s}{%s} = %s$ people' % (fmt(adults), fmt(r_c[0]), fmt(one_c)), r'$%s \cdot %s = %s$ children' % (fmt(r_c[1]), fmt(one_c), fmt(kids)))
ok('rule 1 ex C: 12 adults and 44 children are in the ratio 3 : 11', (r_c, adults, kids) == ([3, 11], 12, 44) and F(adults, kids) == F(3, 11))
t = example(1, 'D'); r_d = ratios_in(t)[0]; n = nums(t); one_d, amounts = split(n[0], r_d)
says('rule 1 ex D', t, 'in the ratio $4 : 3 : 1$', 'For $%s$ quarts of the color there are $4 + 3 + 1 = %s$ parts' % (fmt(n[0]), fmt(sum(r_d))), r'one part is $\dfrac{%s}{%s} = %s$ quarts' % (fmt(n[0]), fmt(sum(r_d)), fmt(one_d)),
     'The mix uses $%s$ quarts of blue, $%s$ quarts of yellow and $%s$ quarts of white' % tuple(fmt(a_) for a_ in amounts))
ok('rule 1 ex D: 12, 9 and 3 quarts', r_d == [4, 3, 1] and n == [24, 12, 9, 3] and amounts == [12, 9, 3] and sum(amounts) == 24)
t = example(1, 'E'); r_e = ratios_in(t)[0]; more = nums(t)[0]; one_e = more / (r_e[0] - r_e[1]); won, lost = r_e[0] * one_e, r_e[1] * one_e
says('rule 1 ex E', t, 'wins and losses are in the ratio $7 : 4$, and the team won $12$ more games than it lost', 'The difference is $7 - 4 = %s$ parts' % fmt(r_e[0] - r_e[1]), r'one part is $\dfrac{%s}{%s} = %s$ games' % (fmt(more), fmt(r_e[0] - r_e[1]), fmt(one_e)),
     r'won $7 \cdot %s = %s$ games and lost $4 \cdot %s = %s$' % (fmt(one_e), fmt(won), fmt(one_e), fmt(lost)))
ok('rule 1 ex E: 28 wins and 16 losses differ by 12 and are in the ratio 7 : 4', (won, lost) == (28, 16) and won - lost == more and F(won, lost) == F(7, 4))

# Rule 2: proportions and unit rates
for a_, b_, c_ in ((3, 4, 6), (5, 2, 15), (7, 9, 21)):
    d_ = F(b_ * c_, a_)
    ok('rule 2 box: when %d/%d = %d/d, the cross products are equal' % (a_, b_, c_), F(a_, b_) == F(c_) / d_ and a_ * d_ == b_ * c_)
says('rule 2 box', rule_text(2), r'if $\dfrac{a}{b} = \dfrac{c}{d}$, then $ad = bc$')
t = example(2, 'A'); m_ = re.search(r'\\dfrac\{x\}\{(\d+)\} = \\dfrac\{(\d+)\}\{(\d+)\}', t); a_, b_, c_ = (F(v) for v in m_.groups()); x_ = a_ * b_ / c_
says('rule 2 ex A', t, r'$%sx = %s \cdot %s = %s$, so $x = %s$' % (fmt(c_), fmt(a_), fmt(b_), fmt(a_ * b_), fmt(x_)))
ok('rule 2 ex A: x = 9 solves x/12 = 15/20', (a_, b_, c_) == (12, 15, 20) and x_ == 9 and x_ / a_ == b_ / c_)
t = example(2, 'B'); n = nums(t); unit = n[0] / 8; cost = n[1] * unit
says('rule 2 ex B', t, r'Eight notebooks cost $\$14$', r'One notebook costs $\dfrac{14}{8} = %s$ dollars' % fmt(unit), r'so $%s$ notebooks cost $%s \cdot %s = %s$ dollars' % (fmt(n[1]), fmt(n[1]), fmt(unit), fmt(cost)))
ok('rule 2 ex B: 8 notebooks for 14 dollars is 20 notebooks for 35 dollars', n == [14, 20] and (unit, cost) == (F('1.75'), 35) and F(8, 14) == F(20, 35))
t = example(2, 'C'); n = nums(t); x_ = n[0] * n[2] / n[1]
says('rule 2 ex C', t, 'uses $2.5$ cups of flour to make $30$ cookies', 'For $72$ cookies', r'$\dfrac{2.5}{30} = \dfrac{x}{72}$', r'$30x = 2.5 \cdot 72 = %s$, so $x = %s$ cups' % (fmt(n[0] * n[2]), fmt(x_)))
ok('rule 2 ex C: 6 cups, and both ratios are cups over cookies', n == [F('2.5'), 30, 72] and x_ == 6 and n[0] / n[1] == x_ / n[2])
t = example(2, 'D'); n = nums(t); u1, u2 = n[1] / n[0], n[3] / n[2]
says('rule 2 ex D', t, r'A $12$-ounce box of cereal costs $\$3.00$, and an $18$-ounce box costs $\$4.14$', r'$\dfrac{3.00}{12} = %s$ dollars per ounce and $\dfrac{4.14}{18} = %s$ dollars per ounce' % (fmt(u1), fmt(u2)),
     'The larger box costs less per ounce')
ok('rule 2 ex D: 25 cents and 23 cents per ounce', n == [12, 3, 18, F('4.14')] and (u1, u2) == (F('0.25'), F('0.23')) and u2 < u1 and n[2] > n[0])
t = example(2, 'E'); sc = ratios_in(t)[0]; n = nums(t); model = n[0] / sc[1]
says('rule 2 ex E', t, 'built at a scale of $1 : 24$', r'The real car is $180$ inches long, so the model is $\dfrac{180}{24} = %s$ inches long' % fmt(model))
ok('rule 2 ex E: a 7.5-inch model of a 180-inch car', sc == [1, 24] and n[:1] == [180] and model == F('7.5') and model / n[0] == F(1, 24))
fee = lambda miles_: 3 + 2 * miles_
ok('rule 2 note: with a flat fee, doubling the miles does not double the cost', fee(20) != 2 * fee(10) and 'doubling the miles does not double the cost' in rule_text(2))

# Rule 3: unit conversion
t = rule_text(3)
says('rule 3 box', t, r'$12$ inches in a foot, $3$ feet in a yard, $5{,}280$ feet in a mile, $60$ seconds in a minute, $60$ minutes in an hour',
     r'$1$ square yard is $3 \cdot 3 = %d$ square feet, and $1$ square foot is $12 \cdot 12 = %d$ square inches' % (FT_YD ** 2, INCH_FT ** 2), r'the fraction $\dfrac{12 \text{ inches}}{1 \text{ foot}}$ equals $1$')
t = example(3, 'A'); n = nums(t)
says('rule 3 ex A', t, r'To convert $6.5$ feet to inches, multiply by $12$ inches per foot: $6.5 \cdot 12 = %s$ inches' % fmt(n[0] * INCH_FT))
ok('rule 3 ex A: 78 inches', n == [F('6.5'), 12] and n[0] * INCH_FT == 78)
t = example(3, 'B'); n = nums(t); feet = n[0] / INCH_FT; yards = feet / FT_YD
says('rule 3 ex B', t, 'To convert $54$ inches to yards', r'$\dfrac{54}{12} = %s$ feet, and $\dfrac{%s}{3} = %s$ yards' % (fmt(feet), fmt(feet), fmt(yards)))
ok('rule 3 ex B: 4.5 feet, 1.5 yards', n == [54, 12, 3] and (feet, yards) == (F('4.5'), F('1.5')))
t = example(3, 'C'); n = nums(t); ft = n[0] * FT_MI; sec = SEC_MIN * MIN_HR
says('rule 3 ex C', t, 'A car travels at $60$ miles per hour', r'$60 \cdot 5{,}280 = %s$ feet' % fmt(ft), r'one hour is $60 \cdot 60 = %s$ seconds' % fmt(sec), r'$\dfrac{%s}{%s} = %s$ feet per second' % (fmt(ft), fmt(sec), fmt(F(ft, sec))))
ok('rule 3 ex C: 60 miles per hour is 88 feet per second', n == [60] and F(ft, sec) == 88)
t = example(3, 'D'); n = nums(t); area = n[0] * n[1]
says('rule 3 ex D', t, 'A room is $12$ feet by $15$ feet', r'its area is $12 \cdot 15 = %s$ square feet' % fmt(area), r'the area is $\dfrac{%s}{%d} = %s$ square yards' % (fmt(area), FT_YD ** 2, fmt(area / FT_YD ** 2)))
ok('rule 3 ex D: 20 square yards, which is also 4 yards by 5 yards', n == [12, 15, 9] and area / 9 == 20 == (n[0] / FT_YD) * (n[1] / FT_YD))
t = example(3, 'E'); n = nums(t)
says('rule 3 ex E', t, 'A race is $10$ kilometers long', r'$1$ kilometer is about $0.62$ mile', r'about $10 \cdot 0.62 = %s$ miles long' % fmt(n[0] * n[2]))
ok('rule 3 ex E: 6.2 miles, and 0.62 is the rounded number of miles in a kilometer', n == [10, 1, F('0.62')] and n[0] * n[2] == F('6.2') and round(1 / 1.609344, 2) == 0.62)

# Rule 4: percent of
t = example(4, 'A'); p = pcts(t)[0]; n = nums(t)
says('rule 4 ex A', t, r'What is $35\%%$ of $80$? Multiply: $0.35 \cdot 80 = %s$' % fmt(of(p, n[0])))
ok('rule 4 ex A: 28', (p, n) == (35, [80]) and of(p, n[0]) == 28)
t = example(4, 'B'); n = nums(t); pc = n[0] / n[1] * 100
says('rule 4 ex B', t, r'$18$ is what percent of $72$?', r'$\dfrac{18}{72} = %s = %s\%%$' % (fmt(pc / 100), fmt(pc)))
ok('rule 4 ex B: 25 percent', n == [18, 72] and pc == 25)
t = example(4, 'C'); n = nums(t); p = pcts(t)[0]; whole = n[0] / (p / 100)
says('rule 4 ex C', t, r'$45$ is $60\%$ of what number?', r'$\dfrac{45}{0.60} = %s$' % fmt(whole))
ok('rule 4 ex C: 75, and 60 percent of 75 is 45', n == [45] and p == 60 and whole == 75 and of(p, whole) == 45)
t = example(4, 'D'); n = nums(t); pc = n[0] / n[1] * 100
says('rule 4 ex D', t, 'A team won $21$ of its $28$ games', r'$\dfrac{21}{28} = %s = %s\%%$ of its games, and it lost the other $%s\%%$' % (fmt(pc / 100), fmt(pc), fmt(100 - pc)))
ok('rule 4 ex D: 75 percent won, 25 percent lost', n == [21, 28] and pc == 75 and pcts(t) == [25])
t = example(4, 'E'); n = nums(t); p = pcts(t)[0]; tax = of(p, n[0])
says('rule 4 ex E', t, r'The sales tax on a $\$45$ purchase is $8\%$', r'The tax is $0.08 \cdot 45 = %s$ dollars, and the total is $45 + %s = %s$ dollars' % (usd(tax), usd(tax), usd(n[0] + tax)))
ok('rule 4 ex E: tax 3.60, total 48.60', (n, p) == ([45], 8) and tax == F('3.6') and n[0] * up(p) == F('48.6'))
t = example(4, 'F'); n = nums(t); p = pcts(t)[0]
says('rule 4 ex F', t, r'To find $150\%%$ of $64$, multiply: $1.5 \cdot 64 = %s$' % fmt(of(p, n[1])))
ok('rule 4 ex F: 96', n[:2] == [100, 64] and p == 150 and of(p, n[1]) == 96)
t = rule_text(4); note_ = t[t.index('<div class="ref-note">'):]; n = nums(note_); p = pcts(note_)
says('rule 4 note', note_, r'The number that is $120\%$ of $50$ is $60$', r'The number that is $120\%$ greater than $50$ is $50 + 60 = 110$')
ok('rule 4 note: 120 percent of 50 is 60, and 120 percent greater than 50 is 110', p == [120, 120] and n == [50, 60, 50] and of(120, 50) == 60 and 50 * up(120) == 110, (p, n))

# Rule 5: percent change and the multiplier
t = rule_text(5); lead = t[:t.index('<div class="fbox">')]
ok('rule 5 lead: raising by 20 percent multiplies by 1.20, and lowering by 20 percent multiplies by 0.80', pcts(lead) == [20, 20] and nums(lead) == [F('1.2'), F('0.8')] and up(20) == F('1.2') and down(20) == F('0.8'), (pcts(lead), nums(lead)))
says('rule 5 box', t, r'to increase by $r\%$, multiply by $1 + \dfrac{r}{100}$', r'to decrease by $r\%$, multiply by $1 - \dfrac{r}{100}$', 'divide the new value by the multiplier to get the original value')
old, new, inc = read_price_bars('r_bars', FG['r_bars'])
t = example(5, 'A'); n = nums(t); pc = change(n[0], n[1])
ok('rule 5 figure: the bars are the prices of Example A', (old, new, inc) == (n[0], n[1], n[1] - n[0]) and FG['r_bars']['note'] == 'The increase is %s percent of the original price' % fmt(pc) and B.PRICE == dict(old=80, new=100), (old, new, inc))
says('rule 5 ex A', t, r'A price rises from $\$80$ to $\$100$', r'The change is $100 - 80 = %s$ dollars, and $\dfrac{%s}{%s} = %s$, so the price rose by $%s\%%$' % (fmt(n[1] - n[0]), fmt(n[1] - n[0]), fmt(n[0]), fmt(pc / 100), fmt(pc)))
ok('rule 5 ex A: 80 to 100 is a rise of 25 percent', n == [80, 100] and pc == 25 and pcts(t) == [25])
t = example(5, 'B'); n = nums(t); pc = change(n[0], n[1])
says('rule 5 ex B', t, r'falls from $\$100$ back to $\$80$', 'The change is still $20$ dollars, but now the original value is $100$', r'$\dfrac{%s}{%s} = 0.20$, a decrease of $%s\%%$' % (fmt(n[0] - n[1]), fmt(n[0]), fmt(-pc)))
ok('rule 5 ex B: 100 to 80 is a fall of 20 percent', n == [100, 80, 20, 100] and pc == -20 and pcts(t) == [20])
t = example(5, 'C'); n = nums(t); p = pcts(t)[0]
says('rule 5 ex C', t, r'A $\$60$ jacket is marked $15\%$ off', r'The multiplier is $1 - 0.15 = %s$, and the sale price is $%s \cdot 60 = %s$ dollars' % (fmt(down(p)), fmt(down(p)), fmt(n[0] * down(p))))
ok('rule 5 ex C: 51 dollars', (n, p) == ([60], 15) and n[0] * down(p) == 51)
t = example(5, 'D'); n = nums(t); p = pcts(t)[0]
says('rule 5 ex D', t, r'A meal costs $\$32$, and the customer adds an $18\%$ tip', r'The multiplier is $%s$, and the total is $%s \cdot 32 = %s$ dollars' % (fmt(up(p)), fmt(up(p)), usd(n[0] * up(p))))
ok('rule 5 ex D: 37.76 dollars', n == [32, F('1.18')] and up(p) == n[1] and n[0] * up(p) == F('37.76'))
t = example(5, 'E'); n = nums(t); p = pcts(t)[0]; before = n[0] / up(p)
says('rule 5 ex E', t, r'After a $25\%$ increase, a club has $450$ members', r'$\dfrac{450}{%s} = %s$' % (fmt(up(p)), fmt(before)))
ok('rule 5 ex E: 360 members before, and 360 raised by 25 percent is 450', n == [450] and before == 360 and before * up(p) == 450)
t = example(5, 'F'); n = nums(t); p = pcts(t)[0]; orig = n[0] / down(p)
says('rule 5 ex F', t, r'A coat costs $\$63$ after a $30\%$ discount', r'The multiplier was $0.70$, so the original price was $\dfrac{63}{0.70} = %s$ dollars' % fmt(orig))
ok('rule 5 ex F: 90 dollars', n[:2] == [63, F('0.7')] and down(p) == n[1] and orig == 90 and orig * down(p) == 63)
says('rule 5 note', rule_text(5), r'Examples A and B describe the same $\$20$ change, and the percents differ because the starting values differ')

# Rule 6: distance, rate and time
t = rule_text(6)
says('rule 6 box', t, r'$d = rt$, so $r = \dfrac{d}{t}$ and $t = \dfrac{d}{r}$', r'a time of $2.5$ hours is $2$ hours $30$ minutes, because $0.5 \cdot 60 = 30$')
ok('rule 6 box: 2.5 hours is 2 hours 30 minutes', hm(F('2.5')) == (2, 30))
for d_, r__, t__ in ((120, 40, 3), (195, 65, 3), (45, 18, F('2.5'))):
    ok('rule 6 box: d = rt, r = d/t and t = d/r agree for %s miles at %s miles per hour' % (d_, r__), d_ == r__ * t__ and r__ == F(d_) / t__ and t__ == F(d_, r__))
t = example(6, 'A'); n = nums(t)
says('rule 6 ex A', t, r'A train travels $195$ miles in $3$ hours. Its average speed is $\dfrac{195}{3} = %s$ miles per hour' % fmt(n[0] / n[1]))
ok('rule 6 ex A: 65 miles per hour', n == [195, 3] and n[0] / n[1] == 65)
t = example(6, 'B'); n = nums(t); hrs = n[1] / n[0]
says('rule 6 ex B', t, r'At $52$ miles per hour, a trip of $182$ miles takes $\dfrac{182}{52} = %s$ hours, which is $%d$ hours $%s$ minutes' % ((fmt(hrs),) + (hm(hrs)[0], fmt(hm(hrs)[1]))))
ok('rule 6 ex B: 3.5 hours is 3 hours 30 minutes', n == [52, 182, 3, 30] and hrs == F('3.5') and hm(hrs) == (3, 30))
t = example(6, 'C'); n = nums(t); sp_ = (n[0] + n[2]) / (n[1] + n[3])
says('rule 6 ex C', t, 'rides $30$ miles in the first $2$ hours and $18$ miles in the next $2$ hours', r'$\dfrac{30 + 18}{2 + 2} = \dfrac{%s}{%s} = %s$ miles per hour' % (fmt(n[0] + n[2]), fmt(n[1] + n[3]), fmt(sp_)))
ok('rule 6 ex C: 12 miles per hour', n == [30, 2, 18, 2] and sp_ == 12)
t = example(6, 'D'); n = nums(t); t1, t2 = n[0] / n[1], n[0] / n[2]; sp_ = avg_speed((n[0], n[1]), (n[0], n[2]))
says('rule 6 ex D', t, 'goes $120$ miles to a city at $60$ miles per hour and returns at $40$ miles per hour', r'$\dfrac{120}{60} = %s$ hours and $\dfrac{120}{40} = %s$ hours' % (fmt(t1), fmt(t2)),
     r'The average speed for the round trip is $\dfrac{%s}{%s} = %s$ miles per hour, not $%s$' % (fmt(2 * n[0]), fmt(t1 + t2), fmt(sp_), fmt((n[1] + n[2]) / 2)))
ok('rule 6 ex D: 48 miles per hour, not the plain average of 50', n == [120, 60, 40, 50] and (t1, t2, sp_) == (2, 3, 48) and (n[1] + n[2]) / 2 == n[3])
t = example(6, 'E'); n = nums(t)
says('rule 6 ex E', t, r'A printer prints $24$ pages per minute. A job of $300$ pages takes $\dfrac{300}{24} = %s$ minutes' % fmt(n[1] / n[0]))
ok('rule 6 ex E: 12.5 minutes', n[:2] == [24, 300] and n[1] / n[0] == F('12.5'))
for fast, slow in ((60, 40), (60, 20), (12, 8), (6, 3), (45, 30)):
    a_ = avg_speed((100, fast), (100, slow))
    ok('rule 6 note: with equal distances at %d and %d, the average speed is closer to the slower speed' % (fast, slow), slow < a_ < F(fast + slow, 2) and a_ - slow < fast - a_)
says('rule 6 note', rule_text(6), 'When the two distances are equal, the average speed is closer to the slower speed')

# Rule 7: percent changes in a row
t = rule_text(7); box = t[:t.index('Example A</span>')]
says('rule 7 box', box, r'up $20\%%$ and then up $10\%%$ is $1.20 \cdot 1.10 = %s$, an increase of $%s\%%$' % (fmt(up(20) * up(10)), fmt((up(20) * up(10) - 1) * 100)),
     r'up $10\%%$ and then down $10\%%$ is $1.10 \cdot 0.90 = %s$, a decrease of $%s\%%$' % (fmt(up(10) * down(10)), fmt((1 - up(10) * down(10)) * 100)), r'$0.80 \cdot 1.05 = 1.05 \cdot 0.80$')
ok('rule 7 box: the percents in the box', pcts(box) == [20, 10, 32, 10, 10, 1], pcts(box))
t = example(7, 'A'); n = nums(t); p = pcts(t); final = n[0] * up(p[0]) * up(p[1])
says('rule 7 ex A', t, r'A $\$200$ price goes up $10\%$, and then the new price goes up $10\%$ again', r'$200 \cdot 1.1 \cdot 1.1 = %s$ dollars, an increase of $%s\%%$, not $%s\%%$' % (fmt(final), fmt(change(n[0], final)), fmt(p[0] + p[1])))
ok('rule 7 ex A: 242 dollars, an increase of 21 percent', n == [200] and final == 242 and p == [10, 10, 21, 20])
t = example(7, 'B'); p = pcts(t); mult = down(p[0]) * up(p[1])
says('rule 7 ex B', t, r'falls $50\%$ and then rises $50\%$', r'$0.5 \cdot 1.5 = %s$, so the price ends $%s\%%$ below where it started' % (fmt(mult), fmt((1 - mult) * 100)))
ok('rule 7 ex B: 25 percent below', mult == F('0.75') and p == [50, 50, 25])
t = example(7, 'C'); p = pcts(t); mult = down(p[0]) * down(p[1])
says('rule 7 ex C', t, r'takes $40\%$ off a price and then an additional $25\%$ off the sale price', r'$0.60 \cdot 0.75 = %s$' % fmt(mult),
     r'pays $%s\%%$ of the first price, which is $%s\%%$ off, not $%s\%%$ off' % (fmt(mult * 100), fmt((1 - mult) * 100), fmt(p[0] + p[1])))
ok('rule 7 ex C: 55 percent off', mult == F('0.45') and p == [40, 25, 45, 55, 65])
t = example(7, 'D'); n = nums(t); p = pcts(t); total = n[0] * down(p[0]) * up(p[1])
says('rule 7 ex D', t, r'A $\$50$ item is $20\%$ off, and a $6\%$ sales tax is added to the sale price', r'$50 \cdot 0.80 \cdot 1.06 = %s$ dollars' % usd(total))
ok('rule 7 ex D: 42.40 dollars in either order', n == [50] and p == [20, 6] and total == F('42.4') == n[0] * up(p[1]) * down(p[0]))
t = example(7, 'E'); n = nums(t); p = pcts(t); mult = up(p[0]) ** 3
says('rule 7 ex E', t, r'grows $5\%$ each year for $3$ years', r'$1.05 \cdot 1.05 \cdot 1.05 = %s$' % fmt(mult), r'an increase of about $15.8\%$, a little more than $15\%$')
approx('rule 7 ex E', (mult - 1) * 100, '15.8', 1, t)
ok('rule 7 ex E: three increases of 5 percent are more than 15 percent', n[:1] == [3] and p == [5, F('15.8'), 15] and mult == F('1.157625') and (mult - 1) * 100 > n[0] * p[0])

# Rule 8: direct and inverse variation
read_variation('r_var', FG['r_var'])
tb = first_table(rule_text(8)); V = B.VAR
ok('rule 8 table: x is 2, 4, 6; the direct variation column is 5, 10, 15 and the inverse variation column is 12, 6, 4',
   tb == [['Value of x', 'y in the direct variation', 'y in the inverse variation'], ['2', '5', '12'], ['4', '10', '6'], ['6', '15', '4']], tb)
xs_ = [F(r_[0]) for r_ in tb[1:]]; dv = [F(r_[1]) for r_ in tb[1:]]; iv = [F(r_[2]) for r_ in tb[1:]]
ok('rule 8 table: y/x is 2.5 in every row for the direct variation, and xy is 24 in every row for the inverse variation', {b_ / a_ for a_, b_ in zip(xs_, dv)} == {F('2.5')} and {a_ * b_ for a_, b_ in zip(xs_, iv)} == {24})
ok('rule 8 table: when x doubles from 2 to 4, y doubles in the direct variation and is cut in half in the inverse variation', xs_[1] == 2 * xs_[0] and dv[1] == 2 * dv[0] and iv[1] == iv[0] / 2)
ok('rule 8 table is written from the data list', (xs_, dv, iv) == (V['x'], V['direct'], V['inverse']))
says('rule 8 note', rule_text(8), r'the quotient $\dfrac{y}{x}$ is $2.5$ in every row for the direct variation, and the product $xy$ is $24$ in every row for the inverse variation')
says('rule 8 box', rule_text(8), r'$y = kx$. When $x$ doubles, $y$ doubles', r'$y = \dfrac{k}{x}$, which is the same as $xy = k$. When $x$ doubles, $y$ is cut in half',
     r'“$y$ varies directly as the square of $x$” means $y = kx^2$', r'“$z$ varies directly as $x$ and inversely as $y$” means $z = \dfrac{kx}{y}$')
t = example(8, 'A'); L = lets(t); k_ = L[0][1] / L[1][1]; y_ = k_ * L[2][1]
says('rule 8 ex A', t, '$y = 18$ when $x = 6$', r'$k = \dfrac{18}{6} = %s$, so $y = %sx$' % (fmt(k_), fmt(k_)), r'When $x = 10$, $y = %s \cdot 10 = %s$' % (fmt(k_), fmt(y_)))
ok('rule 8 ex A: k = 3 and y = 30', L == [('y', 18), ('x', 6), ('x', 10)] and (k_, y_) == (3, 30) and F(18, 6) == y_ / 10)
t = example(8, 'B'); L = lets(t); k_ = L[0][1] * L[1][1]; y_ = k_ / L[2][1]
says('rule 8 ex B', t, '$y = 8$ when $x = 6$', r'$k = 8 \cdot 6 = %s$, so $y = \dfrac{%s}{x}$' % (fmt(k_), fmt(k_)), r'When $x = 16$, $y = \dfrac{%s}{16} = %s$' % (fmt(k_), fmt(y_)))
ok('rule 8 ex B: k = 48 and y = 3', L == [('y', 8), ('x', 6), ('x', 16)] and (k_, y_) == (48, 3) and 8 * 6 == y_ * 16)
t = example(8, 'C'); n = nums(t); k_ = n[0] / n[1] ** 2; fall = k_ * n[2] ** 2
says('rule 8 ex C', t, r'falls $64$ feet in $2$ seconds, so $64 = k \cdot 2^2$ and $k = %s$' % fmt(k_), r'In $5$ seconds it falls $%s \cdot 5^2 = %s$ feet' % (fmt(k_), fmt(fall)))
ok('rule 8 ex C: k = 16 and 400 feet', n == [64, 2, 5] and (k_, fall) == (16, 400) and lets(t) == [('k', 16)])
t = example(8, 'D'); n = nums(t); k_ = n[0] * n[1]
says('rule 8 ex D', t, r'With $4$ pumps the pool fills in $9$ hours, so $k = 4 \cdot 9 = %s$' % fmt(k_), r'With $6$ pumps it fills in $\dfrac{%s}{6} = %s$ hours' % (fmt(k_), fmt(k_ / n[2])))
ok('rule 8 ex D: 6 hours, and more pumps take less time', n == [4, 9, 6] and k_ / n[2] == 6 and n[2] > n[0] and k_ / n[2] < n[1])
t = example(8, 'E'); L = lets(t); k_ = L[0][1] * L[2][1] / L[1][1]; z_ = k_ * L[4][1] / L[5][1]
says('rule 8 ex E', t, '$z = 10$ when $x = 4$ and $y = 2$', r'Then $10 = \dfrac{4k}{2}$, so $k = %s$' % fmt(k_), r'When $x = 9$ and $y = 15$, $z = \dfrac{%s \cdot 9}{15} = %s$' % (fmt(k_), fmt(z_)))
ok('rule 8 ex E: k = 5 and z = 3', L == [('z', 10), ('x', 4), ('y', 2), ('k', 5), ('x', 9), ('y', 15)] and (k_, z_) == (5, 3))

# common mistakes: each one reuses a worked example from its rule
t = mistake_text(1)
says('mistake 1', t, r'With gold beads and green beads in the ratio $3 : 5$, the gold beads are $\dfrac{3}{8}$ of the jar, not $\dfrac{3}{5}$', 'The denominator is the total number of parts, $3 + 5$')
ok('mistake 1 uses the jar of Rule 1 Example A', ratios_in(t) == [[3, 5]] == ratios_in(example(1, 'A')))
t = mistake_text(2); n = nums(t); good_ = n[0] * n[1] / 8; bad_ = F(8) * n[1] / n[0]
says('mistake 2', t, r'Eight notebooks cost $\$14$', r'$\dfrac{8}{14} = \dfrac{20}{x}$ keeps notebooks on top on both sides and gives $x = %s$' % fmt(good_),
     r'The setup $\dfrac{8}{14} = \dfrac{x}{20}$ mixes the units and gives about $11.43$, less than the cost of $8$ notebooks')
approx('mistake 2', bad_, '11.43', 2, t)
ok('mistake 2: the matching setup gives 35, as in Rule 2 Example B, and the mixed one gives less than 14', n == [14, 20, F('11.43'), 8] and good_ == 35 and bad_ < n[0] and lets(t) == [('x', 35)])
t = mistake_text(3); n = nums(t); per = INCH_FT * FT_YD
says('mistake 3', t, r'$54$ inches is $\dfrac{54}{%d} = %s$ yards, not $54 \cdot %d = %s$ yards' % (per, fmt(n[0] / per), per, fmt(n[0] * per)), 'A yard is longer than an inch, so the number of yards has to be smaller')
ok('mistake 3: 54 inches is 1.5 yards, as in Rule 3 Example B', n == [54] and per == 36 and n[0] / per == F('1.5') == yards)
t = mistake_text(4); n = nums(t)
says('mistake 4', t, r'An area of $180$ square feet is $\dfrac{180}{9} = %s$ square yards, not $\dfrac{180}{3} = %s$' % (fmt(n[0] / FT_YD ** 2), fmt(n[0] / FT_YD)), 'A square yard is $3$ feet on each side, so it holds $9$ square feet')
ok('mistake 4: 180 square feet is 20 square yards, as in Rule 3 Example D', n == [180, 3, 9] and n[0] / 9 == 20)
t = mistake_text(5); n = nums(t)
says('mistake 5', t, r'A price that rises from $\$80$ to $\$100$ rises by $\dfrac{20}{80} = %s\%%$, not by $\dfrac{20}{100} = %s\%%$' % (fmt(change(n[0], n[1])), fmt((n[1] - n[0]) / n[1] * 100)), 'Divide by the value you started from')
ok('mistake 5: 25 percent, as in Rule 5 Example A', n == [80, 100] and change(80, 100) == 25)
t = mistake_text(6); n = nums(t); p = pcts(t)
says('mistake 6', t, r'A club has $450$ members after a $25\%$ increase', r'The earlier number is $\dfrac{450}{1.25} = %s$, not $450 - 0.25 \cdot 450 = %s$' % (fmt(n[0] / up(p[0])), fmt(n[0] * down(p[0]))))
ok('mistake 6: 360, as in Rule 5 Example E; subtracting 25 percent of 450 gives 337.5', n == [450, 450] and p == [25, 25] and n[0] / up(25) == 360 and n[0] * down(25) == F('337.5'), (n, p))
t = mistake_text(7); n = nums(t); sp_ = avg_speed((n[0], n[1]), (n[2], n[3]))
says('mistake 7', t, r'Driving $120$ miles at $60$ miles per hour and $120$ miles at $40$ miles per hour gives an average speed of $\dfrac{240}{5} = %s$ miles per hour, not $%s$' % (fmt(sp_), fmt((n[1] + n[3]) / 2)))
ok('mistake 7: 48, as in Rule 6 Example D', n == [120, 60, 120, 40, 50] and sp_ == 48)
t = mistake_text(8); p = pcts(t); mult = up(p[0]) ** 2
says('mistake 8', t, r'Two increases of $10\%%$ in a row multiply to $1.1 \cdot 1.1 = %s$, an increase of $%s\%%$, not $%s\%%$' % (fmt(mult), fmt((mult - 1) * 100), fmt(2 * p[0])))
ok('mistake 8: 21 percent, as in Rule 7 Example A', p == [10, 21, 20] and mult == F('1.21'))

# Rule 9: working together
t = rule_text(9); box = t[:t.index('Example A</span>')]
says('rule 9', box, 'When two people or machines work on the same job at the same time, their rates add. Their times do not add',
     r'a job that takes $a$ hours is done at a rate of $\dfrac{1}{a}$ of the job per hour', r'$\dfrac{1}{a} + \dfrac{1}{b} = \dfrac{1}{t}$, where $t$ is the time for the job when both work',
     r'$t = \dfrac{ab}{a + b}$', 'a drain works against a pipe, so its rate is subtracted', 'the time together is shorter than the shorter of the two times')
t = example(9, 'A'); n = nums(t); t_ = together(n[0], n[1])
says('rule 9 ex A', t, 'One hose fills a pool in $6$ hours, and a second hose fills it in $3$ hours', r'$\dfrac{1}{6} + \dfrac{1}{3} = \dfrac{1}{%s}$ of the pool' % fmt(t_), 'together they fill the pool in $%s$ hours' % fmt(t_))
ok('rule 9 ex A: 2 hours, less than each time alone', n == [6, 3, 2] and t_ == 2 < min(n[:2]))
t = example(9, 'B'); n = nums(t); t_ = together(n[0], n[1])
says('rule 9 ex B', t, 'One printer finishes a job in $20$ minutes, and another finishes it in $30$ minutes', r'$\dfrac{20 \cdot 30}{20 + 30} = \dfrac{%s}{%s} = %s$ minutes' % (fmt(n[0] * n[1]), fmt(n[0] + n[1]), fmt(t_)))
ok('rule 9 ex B: 12 minutes by the shortcut and by adding the rates', n == [20, 30] and t_ == 12 == n[0] * n[1] / (n[0] + n[1]))
t = example(9, 'C'); n = nums(t); o_ = apart(n[0], n[1])
says('rule 9 ex C', t, 'Two painters working together paint a house in $6$ days. One of them, working alone, takes $10$ days', r'$\dfrac{1}{6} - \dfrac{1}{10} = \dfrac{1}{%s}$ of the house per day, so that painter takes $%s$ days alone' % (fmt(o_), fmt(o_)))
ok('rule 9 ex C: 15 days alone, and painters who need 10 and 15 days need 6 together', n == [6, 10, 15] and o_ == 15 and together(n[1], o_) == n[0])
t = example(9, 'D'); n = nums(t); o_ = apart(n[0], n[1])
says('rule 9 ex D', t, 'A pipe fills a tank in $9$ hours, and an open drain empties the full tank in $18$ hours', r'the tank gains $\dfrac{1}{9} - \dfrac{1}{18} = \dfrac{1}{%s}$ of its volume each hour, so it fills in $%s$ hours' % (fmt(o_), fmt(o_)))
ok('rule 9 ex D: 18 hours, longer than the pipe needs alone', n == [9, 18, 18] and o_ == 18 > n[0])
t = example(9, 'E'); n = nums(t); r_ = n[0] + n[1]
says('rule 9 ex E', t, 'One machine makes $40$ parts per hour, and another makes $60$ parts per hour', 'Together they make $40 + 60 = %s$ parts per hour' % fmt(r_), r'an order of $450$ parts takes $\dfrac{450}{%s} = %s$ hours' % (fmt(r_), fmt(n[2] / r_)))
ok('rule 9 ex E: 4.5 hours', n == [40, 60, 450] and n[2] / r_ == F('4.5'))
says('rule 9 note', rule_text(9), 'Example E gives the rates directly, so they are added as they are', 'When a question gives times, as in Examples A to D, turn each time into a rate first')
ok('rule 9 note: Examples A to D give times and Example E gives rates', all('per hour' not in example(9, x_).split('.')[0] for x_ in 'ABCD') and 'parts per hour' in example(9, 'E').split(',')[0])

# Rule 10: mixtures
t = rule_text(10); box = t[:t.index('Example A</span>')]
says('rule 10', box, 'When two mixtures are combined, the amounts of the ingredient add and the totals add. The percents do not add', 'the percent, written as a decimal, times the total amount of the mixture',
     'add the amounts of the ingredient, add the totals, then divide', 'the amount of the ingredient stays the same, and the total goes up', 'call it $x$, and set the ingredient before mixing equal to the ingredient after mixing',
     'the percent of the mixture is between the two starting percents')
t = example(10, 'A'); n = nums(t); p = pcts(t); ing, tot, pc = mix((n[0], p[0]))
says('rule 10 ex A', t, r'A batch of $40$ kilograms of a $15\%%$ salt solution contains $0.15 \cdot 40 = %s$ kilograms of salt' % fmt(ing))
ok('rule 10 ex A: 6 kilograms', n == [40] and p == [15] and ing == 6)
t = example(10, 'B'); n = nums(t); p = pcts(t); ing, tot, pc = mix((n[0], p[0]), (n[1], p[1]))
says('rule 10 ex B', t, r'A chemist mixes $10$ liters of a $20\%$ acid solution with $30$ liters of a $40\%$ acid solution', r'The acid is $0.20 \cdot 10 + 0.40 \cdot 30 = %s$ liters, and the total is $10 + 30 = %s$ liters' % (fmt(ing), fmt(tot)),
     r'The mixture is $\dfrac{%s}{%s} = %s\%%$ acid' % (fmt(ing), fmt(tot), fmt(pc)))
ok('rule 10 ex B: 35 percent, between the two percents and closer to the percent of the larger amount', n == [10, 30] and p == [20, 40] and pc == 35 and p[0] < pc < p[1] and p[1] - pc < pc - p[0] and n[1] > n[0])
mix_b = (n, p, ing, tot, pc)
t = example(10, 'C'); n = nums(t); p = pcts(t); ing, tot, pc = mix((n[0], p[0]), (n[1], 0))
says('rule 10 ex C', t, r'A pitcher holds $9$ liters of a drink that is $40\%$ juice, and $3$ liters of water are added', r'The juice is still $0.40 \cdot 9 = %s$ liters, and the total is now $9 + 3 = %s$ liters' % (fmt(ing), fmt(tot)),
     r'The drink is $\dfrac{%s}{%s} = %s\%%$ juice' % (fmt(ing), fmt(tot), fmt(pc)))
ok('rule 10 ex C: 30 percent, lower than before the water', n == [9, 3] and p == [40] and pc == 30 < p[0])
t = example(10, 'D'); n = nums(t); p = pcts(t); x10 = n[0] * (p[2] - p[1]) / (p[0] - p[2])
says('rule 10 ex D', t, r'How many liters of a $50\%$ acid solution should be added to $10$ liters of a $20\%$ acid solution to make a $30\%$ acid solution?', r'$0.20 \cdot 10 + 0.50x = 0.30(10 + x)$, which is $2 + 0.5x = 3 + 0.3x$',
     'Then $0.2x = 1$, so $x = %s$ liters' % fmt(x10))
ok('rule 10 ex D: 5 liters, and the mixture is then 30 percent acid', n == [10] and p == [50, 20, 30] and x10 == 5 and mix((n[0], p[1]), (x10, p[0]))[2] == p[2] and lets(t) == [('x', 5)])
t = example(10, 'E'); n = nums(t); cost = n[0] * n[1] + n[2] * n[3]; lb = n[0] + n[2]
says('rule 10 ex E', t, r'A store mixes $6$ pounds of peanuts that cost $\$3$ per pound with $4$ pounds of cashews that cost $\$8$ per pound',
     r'The mixture costs $6 \cdot 3 + 4 \cdot 8 = %s$ dollars for $%s$ pounds, which is $\dfrac{%s}{%s} = %s$ dollars per pound' % (fmt(cost), fmt(lb), fmt(cost), fmt(lb), fmt(cost / lb)))
ok('rule 10 ex E: 5 dollars per pound, between the two prices', n == [6, 3, 4, 8, 10] and lb == n[4] and cost / lb == 5 and n[1] < cost / lb < n[3])
says('rule 10 note', rule_text(10), 'The percent of a mixture is a weighted average of the starting percents', 'It is closer to the percent of the larger amount, as in Example B')

t = mistake_text(9); n = nums(t); t_ = together(n[0], n[1])
says('mistake 9', t, 'Two hoses that fill a pool in $6$ hours and in $3$ hours fill it together in $%s$ hours, not in $6 + 3 = %s$ hours' % (fmt(t_), fmt(n[0] + n[1])), r'Add the rates: $\dfrac{1}{6} + \dfrac{1}{3} = \dfrac{1}{%s}$ of the pool per hour' % fmt(t_),
     'Working together takes less time than either hose takes alone')
ok('mistake 9: 2 hours, as in Rule 9 Example A', n == [6, 3, 2] == nums(example(9, 'A')) and t_ == 2)
t = mistake_text(10); n = nums(t); p = pcts(t); ing, tot, pc = mix((n[0], p[0]), (n[1], p[1]))
says('mistake 10', t, r'Mixing $10$ liters of a $20\%%$ acid solution with $30$ liters of a $40\%%$ acid solution gives a $%s\%%$ solution, not a $%s\%%$ solution' % (fmt(pc), fmt((p[0] + p[1]) / 2)),
     'The acid is $%s + %s = %s$ liters out of $%s$ liters' % (fmt(of(p[0], n[0])), fmt(of(p[1], n[1])), fmt(ing), fmt(tot)), 'The two percents count equally only when the two amounts are equal')
ok('mistake 10: 35 percent, as in Rule 10 Example B', (n[:2], p[:2], ing, tot, pc) == mix_b and n == [10, 30, 40] and p == [20, 40, 35, 30])
says('rules intro', intro, 'Four less common skills complete the list: percent changes in a row, direct and inverse variation, working together, and mixtures')


# ───────────────────────── 5. worked steps and quick checks ─────────────────────────
s = S[0]; r_ = ratios_in(s['prob'])[0]; n = nums(s['prob']); one_, (juice, water) = split(n[0], r_)
says('step 1', s['prob'], 'mixes juice and sparkling water in the ratio $2 : 7$', 'How many ounces of juice are in $63$ ounces of the drink?')
says('step 1', s['sol'], '$2 + 7 = %s$ parts' % fmt(sum(r_)), r'$\dfrac{%s}{%s} = %s$ ounces' % (fmt(n[0]), fmt(sum(r_)), fmt(one_)), r'$2 \cdot %s = %s$ ounces' % (fmt(one_), fmt(juice)),
     r'The sparkling water is $7 \cdot %s = %s$ ounces, which is $%s - %s = %s$ ounces more than the juice' % (fmt(one_), fmt(water), fmt(water), fmt(juice), fmt(water - juice)),
     r'the difference is $7 - 2 = %s$ parts, and $%s \cdot %s = %s$' % (fmt(r_[1] - r_[0]), fmt(r_[1] - r_[0]), fmt(one_), fmt(water - juice)))
ok('step 1: 14 ounces of juice, and 35 more ounces of sparkling water', (r_, n) == ([2, 7], [63]) and (juice, water) == (14, 49) and F(juice, water) == F(2, 7))
says('step 1 trap', s['trap'], r'Taking $\dfrac{2}{7}$ of $63$, which gives $%s$ ounces of juice' % fmt(F(r_[0], r_[1]) * n[0]), r'The juice is $\dfrac{2}{9}$ of the drink')
ok('step 1 trap: 2/7 of 63 is 18, and the juice is 2/9 of the drink', F(2, 7) * 63 == 18 != juice and juice / n[0] == F(2, 9))
m_ = s['micro']; r_ = ratios_in(m_['q'])[0]; n = nums(m_['q']); one_, (cars, trucks) = split(n[0], r_)
typed('step 1 quick check', m_['accept'], trucks, ['36.0', '72/2'], [fmt(cars), fmt(one_), '57.6', '35'])
says('step 1 quick check', m_['q'] + m_['exp'], 'cars to trucks in a parking lot is $5 : 3$, and the lot holds $96$ vehicles', 'There are $5 + 3 = %s$ parts' % fmt(sum(r_)), r'one part is $\dfrac{96}{8} = %s$ vehicles' % fmt(one_),
     r'The trucks are $3 \cdot %s = %s$' % (fmt(one_), fmt(trucks)))
ok('step 1 quick check: 60 cars and 36 trucks', (r_, n) == ([5, 3], [96]) and (cars, trucks) == (60, 36))

w_, h_, lb, ll, sin_, sft = read_blueprint('s2', FG['s2'])
s = S[1]; n = nums(s['prob']); unit = n[1] / n[0]; L_, W_ = w_ * unit, h_ * unit
ok('step 2 figure: a 9 by 6 rectangle labeled in inches, with the scale of the question', (w_, h_, lb, ll) == (9, 6, '9 in', '6 in') and [sin_, sft] == n == [2, 5] and B.PLAN == dict(w=9, h=6, scale_in=2, scale_ft=5), (w_, h_, lb, ll, sin_, sft))
says('step 2', s['prob'], 'The blueprint above shows a rectangular room. On the blueprint, $2$ inches represents $5$ feet')
says('step 2', s['sol'], 'a blueprint that is $%d$ inches by $%d$ inches, and a scale of $2$ inches to $5$ feet' % (w_, h_), r'One inch represents $\dfrac{5}{2} = %s$ feet' % fmt(unit), r'$%d \cdot %s = %s$ feet' % (w_, fmt(unit), fmt(L_)),
     r'$%d \cdot %s = %s$ feet' % (h_, fmt(unit), fmt(W_)), r'$%s \cdot %s = %s$ square feet' % (fmt(L_), fmt(W_), fmt(L_ * W_)))
ok('step 2: 22.5 feet by 15 feet, 337.5 square feet', (unit, L_, W_, L_ * W_) == (F('2.5'), F('22.5'), 15, F('337.5')))
says('step 2 trap', s['trap'], r'Finding the area on the blueprint, $%d \cdot %d = %d$ square inches, and multiplying it by $%s$ to get $%s$' % (w_, h_, w_ * h_, fmt(unit), fmt(w_ * h_ * unit)), 'The scale applies to lengths')
ok('step 2 trap: 54 square inches times 2.5 is 135, and the area scales by 2.5 squared', w_ * h_ * unit == 135 != L_ * W_ and w_ * h_ * unit ** 2 == L_ * W_)
m_ = s['micro']; n = nums(m_['q']); cost = n[0] / 6 * n[1]
typed('step 2 quick check', m_['accept'], cost, ['$145', '145.0'], ['14.50', '14.5', '52.20', '870', '140'])
says('step 2 quick check', m_['q'] + m_['exp'], r'Six concert tickets cost $\$87$', 'the cost, in dollars, of $10$ tickets is',
     r'One ticket costs $\dfrac{87}{6} = %s$ dollars, so $10$ tickets cost $10 \cdot %s = %s$ dollars' % (usd(n[0] / 6), usd(n[0] / 6), fmt(cost)))
ok('step 2 quick check: 145 dollars', n == [87, 10] and cost == 145)

s = S[2]; n = nums(s['prob']); per_hr = n[0] * n[4]; mph = per_hr / n[2]
says('step 3', s['prob'], 'rides at a steady $22$ feet per second', r'$1$ mile is $5{,}280$ feet and $1$ hour is $3{,}600$ seconds')
says('step 3', s['sol'], r'$22 \cdot 3{,}600 = %s$ feet' % fmt(per_hr), r'$\dfrac{%s}{5{,}280} = %s$ miles' % (fmt(per_hr), fmt(mph)), 'The speed is $%s$ miles per hour' % fmt(mph),
     r'$79{,}200$ is close to $80{,}000$, and $5{,}280$ is close to $5{,}000$', r'Since $\dfrac{80{,}000}{5{,}000} = 16$, an answer of $%s$ is reasonable' % fmt(mph))
ok('step 3: 22 feet per second is 15 miles per hour', n == [22, 1, FT_MI, 1, SEC_MIN * MIN_HR] and mph == 15 and abs(F(80000, 5000) - mph) <= 1 and mph / n[0] == F(60, 88))
says('step 3 trap', s['trap'], 'Multiplying by $5{,}280$ where the conversion calls for dividing', 'That gives a number in the hundreds of millions')
ok('step 3 trap: multiplying gives a number in the hundreds of millions', 10 ** 8 <= per_hr * n[2] < 10 ** 9, per_hr * n[2])
m_ = s['micro']; n = nums(m_['q']); sq = n[0] / FT_YD ** 2
typed('step 3 quick check', m_['accept'], sq, ['6.0'], ['18', '486', '4.5', '162'])
says('step 3 quick check', m_['q'] + m_['exp'], 'A rug has an area of $54$ square feet', r'One square yard is $3 \cdot 3 = 9$ square feet, so the area is $\dfrac{54}{9} = %s$ square yards' % fmt(sq))
ok('step 3 quick check: 6 square yards', n == [54] and sq == 6)

s = S[3]; n = nums(s['prob']); p = pcts(s['prob'])[0]; pc = n[1] / n[0] * 100; cats = of(p, n[2])
says('step 4', s['prob'], 'In a class of $32$ students, $24$ have a pet', r'Of the $24$ students with a pet, $37.5\%$ have a cat')
says('step 4', s['sol'], r'The part is $24$ and the whole is $32$: $\dfrac{24}{32} = %s = %s\%%$' % (fmt(pc / 100), fmt(pc)), r'Now the whole is $24$: $0.375 \cdot 24 = %s$ students' % fmt(cats),
     r'$37.5\%%$ is a little more than one third, and one third of $24$ is $%s$' % fmt(n[2] / 3))
ok('step 4: 75 percent have a pet, and 9 have a cat', n == [32, 24, 24] and p == F('37.5') and pc == 75 and cats == 9 and F(1, 3) < p / 100 < F(2, 5) and n[2] / 3 == 8)
says('step 4 trap', s['trap'], r'Dividing the whole by the part: $\dfrac{32}{24}$ is about $1.33$, or $133\%$', 'The whole goes in the denominator')
approx('step 4 trap', n[0] / n[1], '1.33', 2, s['trap'])
ok('step 4 trap: 133 percent', round(float(n[0] / n[1] * 100)) == 133 and pcts(s['trap']) == [133, 100])
m_ = s['micro']; n = nums(m_['q']); p = pcts(m_['q'])[0]; whole = n[0] / (p / 100)
typed('step 4 quick check', m_['accept'], whole, ['150.0'], ['11.76', '1.5', '15', '117.6'])
says('step 4 quick check', m_['q'] + m_['exp'], r'$42$ is $28\%$ of what number?', r'$\dfrac{42}{0.28} = %s$' % fmt(whole))
ok('step 4 quick check: 150, and 28 percent of 150 is 42', n == [42] and p == 28 and whole == 150 and of(p, whole) == n[0])

s = S[4]; n = nums(s['prob']); p = pcts(s['prob'])[0]; pc = change(n[0], n[1]); sale = n[2] * down(p)
says('step 5', s['prob'], r'buys a lamp for $\$40$ and sets its price at $\$58$', r'takes $20\%$ off the $\$58$ price')
says('step 5', s['sol'], '$58 - 40 = %s$ dollars' % fmt(n[1] - n[0]), r'$\dfrac{%s}{40} = %s$, a markup of $%s\%%$' % (fmt(n[1] - n[0]), fmt(pc / 100), fmt(pc)), r'$20\%%$ off leaves $80\%%$: $0.80 \cdot 58 = %s$ dollars' % usd(sale))
ok('step 5: a markup of 45 percent and a sale price of 46.40', n == [40, 58, 58] and p == 20 and pc == 45 and sale == F('46.4'))
says('step 5 trap', s['trap'], r'Dividing the change by the new value: $\dfrac{18}{58}$ is about $0.31$, or $31\%$', r'The markup is measured against the cost, $\$40$')
approx('step 5 trap', (n[1] - n[0]) / n[1], '0.31', 2, s['trap'])
m_ = s['micro']; n = nums(m_['q']); p = pcts(m_['q'])[0]; orig = n[0] / down(p)
typed('step 5 quick check', m_['accept'], orig, ['$280', '280.0'], ['273.70', '273.7', '202.30', '253'])
says('step 5 quick check', m_['q'] + m_['exp'], r'After a $15\%$ discount, a bike costs $\$238$', r'The multiplier for a $15\%$ discount is $0.85$', r'$\dfrac{238}{0.85} = %s$ dollars' % fmt(orig))
ok('step 5 quick check: 280 dollars, and adding 15 percent to 238 gives a different number', n == [238] and p == 15 and orig == 280 and orig * down(p) == n[0] and n[0] * up(p) == F('273.7'))

s = S[5]; n = nums(s['prob']); t1, t2 = n[0] / n[1], n[2] / n[3]; sp_ = avg_speed((n[0], n[1]), (n[2], n[3]))
says('step 6', s['prob'], 'drives $180$ miles on a highway at $60$ miles per hour and then $40$ miles through a city at $20$ miles per hour')
says('step 6', s['sol'], r'Highway: $\dfrac{180}{60} = %s$ hours. City: $\dfrac{40}{20} = %s$ hours' % (fmt(t1), fmt(t2)),
     'The distance is $180 + 40 = %s$ miles, and the time is $%s + %s = %s$ hours' % (fmt(n[0] + n[2]), fmt(t1), fmt(t2), fmt(t1 + t2)), r'$\dfrac{%s}{%s} = %s$ miles per hour' % (fmt(n[0] + n[2]), fmt(t1 + t2), fmt(sp_)))
ok('step 6: 44 miles per hour', n == [180, 60, 40, 20] and (t1, t2, sp_) == (3, 2, 44))
says('step 6 trap', s['trap'], r'Averaging the two speeds: $\dfrac{60 + 20}{2} = %s$' % fmt((n[1] + n[3]) / 2), 'The van spends $%s$ hours at the faster speed and $%s$ hours at the slower one' % (fmt(t1), fmt(t2)))
ok('step 6 trap: the plain average is 40', (n[1] + n[3]) / 2 == 40 != sp_)
m_ = s['micro']; n = nums(m_['q'])
typed('step 6 quick check', m_['accept'], n[0] / n[1], ['18.0'], ['112.5', '0.056', '22.5', '20'])
says('step 6 quick check', m_['q'] + m_['exp'], 'A boat travels $45$ miles in $2.5$ hours', r'$\dfrac{45}{2.5} = %s$ miles per hour' % fmt(n[0] / n[1]))
ok('step 6 quick check: 18 miles per hour', n == [45, F('2.5')])

s = S[6]; n = nums(s['prob']); p = pcts(s['prob']); first = n[0] * down(p[0]); final = first * down(p[1]); mult = down(p[0]) * down(p[1])
says('step 7', s['prob'], r'marks a $\$240$ coat $30\%$ off', r'takes an additional $20\%$ off the sale price')
says('step 7', s['sol'], r'$0.70 \cdot 240 = %s$ dollars' % fmt(first), r'$0.80 \cdot %s = %s$ dollars' % (fmt(first), usd(final)), r'$0.70 \cdot 0.80 = %s$, so the customer pays $%s\%%$ of the first price' % (fmt(mult), fmt(mult * 100)),
     r'$100\%% - %s\%% = %s\%%$ off' % (fmt(mult * 100), fmt((1 - mult) * 100)))
ok('step 7: 134.40 dollars, the same as one discount of 44 percent', n == [240] and p == [30, 20] and (first, final, mult) == (168, F('134.4'), F('0.56')) and n[0] * down(44) == final)
says('step 7 trap', s['trap'], r'Adding the two discounts to get $%s\%%$ off, for a final price of $\$%s$' % (fmt(p[0] + p[1]), fmt(n[0] * down(p[0] + p[1]))), r'The second discount is $20\%%$ of $\$%s$, not $20\%%$ of $\$240$' % fmt(first))
ok('step 7 trap: 50 percent off would be 120 dollars, and 20 percent of 168 is less than 20 percent of 240', n[0] * down(50) == 120 != final and of(p[1], first) < of(p[1], n[0]))
m_ = s['micro']; p = pcts(m_['q']); mult = up(p[0]) * down(p[1])
typed_percent('step 7 quick check', m_['accept'], (mult - 1) * 100, ['30', '70', '1.2', '120'])
says('step 7 quick check', m_['q'] + m_['exp'], r'A value increases by $50\%$ and then decreases by $20\%$', r'$1.5 \cdot 0.8 = %s$, which is an increase of $%s\%%$' % (fmt(mult), fmt((mult - 1) * 100)))
ok('step 7 quick check: an overall increase of 20 percent, not 30', p == [50, 20] and mult == F('1.2'))

s = S[7]; n = nums(s['prob']); k_ = n[1] * n[0]; p18 = k_ / n[2]; v200 = k_ / n[3]
says('step 8', s['prob'], 'varies inversely as its volume', 'When the volume is $12$ liters, the pressure is $150$ kilopascals', 'when the volume is $18$ liters', 'a pressure of $200$ kilopascals')
says('step 8', s['sol'], r'$k = 150 \cdot 12 = %s$' % fmt(k_), r'$\dfrac{%s}{18} = %s$ kilopascals' % (fmt(k_), fmt(p18)), r'$\dfrac{%s}{200} = %s$ liters' % (fmt(k_), fmt(v200)))
ok('step 8: 100 kilopascals at 18 liters, and 9 liters at 200 kilopascals', n == [12, 150, 18, 200] and (k_, p18, v200) == (1800, 100, 9) and p18 * n[2] == v200 * n[3] == n[0] * n[1] and p18 < n[1] and v200 < n[0])
direct_p = n[1] / n[0] * n[2]
says('step 8 trap', s['trap'], r'$\dfrac{150}{12} = \dfrac{P}{18}$, which gives $P = %s$' % fmt(direct_p), 'the product stays the same, not the quotient')
ok('step 8 trap: a direct proportion would give 225, a higher pressure in a larger volume', direct_p == 225 and lets(s['trap']) == [('P', 225)] and direct_p > n[1])
m_ = s['micro']; L = lets(m_['q']); k_ = L[0][1] / L[1][1]; y_ = k_ * L[2][1]
typed('step 8 quick check', m_['accept'], y_, ['55.0'], ['43', '22.27', '8.8', '2.5'])
says('step 8 quick check', m_['q'] + m_['exp'], '$y$ varies directly as $x$, and $y = 35$ when $x = 14$. When $x = 22$, $y =$', r'$k = \dfrac{35}{14} = %s$, so $y = %s \cdot 22 = %s$' % (fmt(k_), fmt(k_), fmt(y_)))
ok('step 8 quick check: k = 2.5 and y = 55', L == [('y', 35), ('x', 14), ('x', 22)] and (k_, y_) == (F('2.5'), 55))

s = S[8]; n = nums(s['prob']); t_ = together(n[0], n[1]); avg_ = (n[0] + n[1]) / 2
says('step 9', s['prob'], 'Maya can stock the shelves of a store in $12$ hours. Leo can stock them in $24$ hours', 'Working together at these rates, how many hours do they need to stock the shelves?')
says('step 9', s['sol'], '$12$ hours for Maya alone and $24$ hours for Leo alone', r'Maya does $\dfrac{1}{12}$ of the job per hour, and Leo does $\dfrac{1}{24}$', r'$\dfrac{1}{12} + \dfrac{1}{24} = \dfrac{3}{24} = \dfrac{1}{%s}$ of the job per hour' % fmt(t_),
     r'At $\dfrac{1}{%s}$ of the job per hour, the job takes $%s$ hours' % (fmt(t_), fmt(t_)), '$%s$ hours is less than the $12$ hours that Maya needs alone' % fmt(t_))
says('step 9 trap', s['trap'], r'Averaging the two times: $\dfrac{12 + 24}{2} = %s$ hours' % fmt(avg_), 'That is longer than Maya needs alone', 'so the answer has to be less than $12$')
says('step 9', s['rule'], r'$\dfrac{1}{a} + \dfrac{1}{b} = \dfrac{1}{t}$')
ok('step 9: 8 hours; the average of the two times, 18, is longer than Maya alone', n == [12, 24] and t_ == 8 < n[0] < avg_ == 18)
m_ = s['micro']; n = nums(m_['q']); t_ = together(n[0], n[1])
typed('step 9 quick check', m_['accept'], t_, ['3.0'], ['16', '8', '4', '12', '0.33'])
says('step 9 quick check', m_['q'] + m_['exp'], 'One pump fills a tank in $4$ hours, and another fills it in $12$ hours. The number of hours they need together is',
     r'$\dfrac{1}{4} + \dfrac{1}{12} = \dfrac{4}{12} = \dfrac{1}{%s}$ of the tank per hour, so the tank fills in $%s$ hours' % (fmt(t_), fmt(t_)))
ok('step 9 quick check: 3 hours', n == [4, 12] and t_ == 3)

s = S[9]; n = nums(s['prob']); p = pcts(s['prob']); acid = of(p[0], n[0]); tot = acid / (p[1] / 100); water = tot - n[0]
says('step 10', s['prob'], r'A lab has $8$ liters of a $30\%$ acid solution. How many liters of water should be added to make a $20\%$ acid solution?')
says('step 10', s['sol'], r'$8$ liters of a $30\%$ acid solution, and a target of $20\%$', r'$0.30 \cdot 8 = %s$ liters. Adding water does not change this amount' % fmt(acid),
     r'The $%s$ liters are $20\%%$ of the new total, so the new total is $\dfrac{%s}{0.20} = %s$ liters' % (fmt(acid), fmt(acid), fmt(tot)), '$%s - 8 = %s$ liters' % (fmt(tot), fmt(water)), r'$\dfrac{%s}{%s} = 20\%%$' % (fmt(acid), fmt(tot)))
says('step 10 trap', s['trap'], 'Stopping at $%s$ liters. That is the total after the water is added' % fmt(tot), 'The question asks for the water, which is $%s - 8 = %s$ liters' % (fmt(tot), fmt(water)))
ok('step 10: 2.4 liters of acid, a new total of 12 liters, 4 liters of water', n == [8] and p == [30, 20] and (acid, tot, water) == (F('2.4'), 12, 4) and mix((n[0], p[0]), (water, 0)) == (acid, tot, p[1]))
m_ = s['micro']; n = nums(m_['q']); p = pcts(m_['q']); ing, tot, pc = mix((n[0], p[0]), (n[1], p[1]))
typed_percent('step 10 quick check', m_['accept'], pc, ['37.5', '75', '4', '35'])
says('step 10 quick check', m_['q'] + m_['exp'], r'A cook mixes $6$ liters of a $50\%$ juice drink with $4$ liters of a $25\%$ juice drink. The percent of juice in the mixture is',
     r'The juice is $0.50 \cdot 6 + 0.25 \cdot 4 = %s$ liters out of $%s$ liters, and $\dfrac{%s}{%s} = %s\%%$' % (fmt(ing), fmt(tot), fmt(ing), fmt(tot), fmt(pc)))
ok('step 10 quick check: 40 percent, not the average of the two percents', n == [6, 4] and p == [50, 25] and pc == 40 != (p[0] + p[1]) / 2)

# the formulas on each step card are the ones in the rule's own formula box or its lead
RULE_FORMULAS = formulas(joined(plain(RU)))
for k, s in enumerate(S, 1):
    for f_ in formulas(joined(s['rule'])):
        ok('step %d: the formula on the card is on the rules page, in Rule %d: %s' % (k, k, f_[:50]), f_ in formulas(joined(plain(rule_text(k)))), f_)

# ───────────────────────── 6. Skill Practice ─────────────────────────
ok('Skill Practice sections', [sec['sec'] for sec in FL] == ['A. Ratios and proportions', 'B. Unit rates and conversions', 'C. Percent of', 'D. Percent change and changes in a row', 'E. Rates and variation', 'F. Working together', 'G. Mixtures'])
item = lambda si, ii: FL[si]['items'][ii]

it = item(0, 0); r_ = ratios_in(it['q'])[0]; n = nums(it['q']); one_, (red, white) = split(n[0], r_)
typed('skill A1', it['accept'], red, ['20.0'], [fmt(white), fmt(one_), '28.9', '13'])
says('skill A1', it['q'] + it['exp'], 'Red tiles and white tiles are in the ratio $4 : 9$, and there are $65$ tiles in all', 'There are $4 + 9 = %s$ parts' % fmt(sum(r_)), r'one part is $\dfrac{65}{13} = %s$ tiles' % fmt(one_), r'The red tiles are $4 \cdot %s = %s$' % (fmt(one_), fmt(red)))
ok('skill A1: 20 red tiles and 45 white tiles', (r_, n) == ([4, 9], [65]) and (red, white) == (20, 45))
it = item(0, 1); r_ = ratios_in(it['q'])[0]; n = nums(it['q']); one_, sh = split(n[0], r_)
typed('skill A2', it['accept'], max(sh), ['$300', '300.0'], [fmt(sh[1]), fmt(sh[2]), '240', '160'])
says('skill A2', it['q'] + it['exp'], r'Three partners share $\$480$ in the ratio $5 : 2 : 1$', 'There are $5 + 2 + 1 = %s$ parts' % fmt(sum(r_)), r'one part is $\dfrac{480}{8} = %s$ dollars' % fmt(one_), r'The largest share is $5 \cdot %s = %s$ dollars' % (fmt(one_), fmt(max(sh))))
ok('skill A2: shares of 300, 120 and 60 dollars', (r_, n) == ([5, 2, 1], [480]) and sh == [300, 120, 60] and sum(sh) == n[0])
it = item(0, 2); m_ = re.search(r'\\dfrac\{(\d+)\}\{x\} = \\dfrac\{(\d+)\}\{(\d+)\}', it['q']); a_, b_, c_ = (F(v) for v in m_.groups()); x_ = a_ * c_ / b_
typed('skill A3', it['accept'], x_, ['21.0', '42/2'], ['3.857', '6', '84', '9.33'])
says('skill A3', it['q'] + it['exp'], r'If $\dfrac{9}{x} = \dfrac{6}{14}$, then $x =$', r'Cross-multiply: $%sx = %s \cdot %s = %s$, so $x = %s$' % (fmt(b_), fmt(a_), fmt(c_), fmt(a_ * c_), fmt(x_)))
ok('skill A3: x = 21 solves 9/x = 6/14', (a_, b_, c_) == (9, 6, 14) and a_ / x_ == b_ / c_ and x_ == 21)
it = item(0, 3); n = nums(it['q']); per = n[0] / n[1]; gal = per * n[2]
typed('skill A4', it['accept'], gal, ['10.50', '21/2', '42/4'], ['4.67', '14/3', '10', '11', '4.667'])
says('skill A4', it['q'] + it['exp'], 'uses $3$ gallons of fuel for every $2$ hours that it runs. In $7$ hours', r'$\dfrac{3}{2} = %s$ gallons per hour, so $7$ hours use $7 \cdot %s = %s$ gallons' % (fmt(per), fmt(per), fmt(gal)))
ok('skill A4: 10.5 gallons', n == [3, 2, 7] and gal == F('10.5'))

it = item(1, 0); n = nums(it['q']); unit = n[1] / n[0]
typed('skill B1', it['accept'], unit, ['.18', '0.180', '$0.18', '18/100'], ['18', '5.56', '5.556', '0.2', '40.5'])
says('skill B1', it['q'] + it['exp'], r'A $15$-ounce can of soup costs $\$2.70$', r'$\dfrac{2.70}{15} = %s$ dollars per ounce, which is $%s$ cents' % (fmt(unit), fmt(unit * 100)))
ok('skill B1: 18 cents per ounce', n == [15, F('2.7')] and unit == F('0.18'))
it = item(1, 1); n = nums(it['q']); inches = n[0] * FT_YD * INCH_FT
typed('skill B2', it['accept'], inches, ['90.0'], ['30', '7.5', '0.069', '0.07'])
says('skill B2', it['q'] + it['exp'], 'The number of inches in $2.5$ yards is', r'One yard is $3 \cdot 12 = %d$ inches, so $2.5$ yards is $2.5 \cdot %d = %s$ inches' % (FT_YD * INCH_FT, FT_YD * INCH_FT, fmt(inches)))
ok('skill B2: 90 inches', n == [F('2.5')] and inches == 90)
it = item(1, 2); n = nums(it['q']); ft = n[0] * FT_MI; fps = ft / (SEC_MIN * MIN_HR)
typed('skill B3', it['accept'], fps, ['66.0'], ['30.68', '30.7', '2700', '3960'])
says('skill B3', it['q'] + it['exp'], 'A speed of $45$ miles per hour is how many feet per second?', r'$45 \cdot 5{,}280 = %s$ feet' % fmt(ft), r'one hour is $3{,}600$ seconds: $\dfrac{%s}{3{,}600} = %s$ feet per second' % (fmt(ft), fmt(fps)))
ok('skill B3: 66 feet per second, in the same ratio as 60 miles per hour and 88 feet per second', n == [45] and fps == 66 and fps / n[0] == F(88, 60))
it = item(1, 3); n = nums(it['q']); sqin = n[0] * INCH_FT ** 2
typed('skill B4', it['accept'], sqin, ['432.0'], ['36', '0.0208', '144', '48'])
says('skill B4', it['q'] + it['exp'], 'An area of $3$ square feet is how many square inches?', r'One square foot is $12 \cdot 12 = %d$ square inches, so $3$ square feet is $3 \cdot %d = %s$ square inches' % (INCH_FT ** 2, INCH_FT ** 2, fmt(sqin)))
ok('skill B4: 432 square inches', n == [3] and sqin == 432)

it = item(2, 0); p = pcts(it['q'])[0]; n = nums(it['q'])
typed('skill C1', it['accept'], of(p, n[0]), ['36.0'], ['1600', '3600', '204', '3.6'])
says('skill C1', it['q'] + it['exp'], r'$15\%$ of $240$ is', r'$0.15 \cdot 240 = %s$' % fmt(of(p, n[0])))
ok('skill C1: 36', (p, n) == (15, [240]))
it = item(2, 1); n = nums(it['q']); pc = n[0] / n[1] * 100
typed_percent('skill C2', it['accept'], pc, ['222', '2.22', '33'])
says('skill C2', it['q'] + it['exp'], r'$27$ is what percent of $60$?', r'$\dfrac{27}{60} = %s = %s\%%$' % (fmt(pc / 100), fmt(pc)))
ok('skill C2: 45 percent', n == [27, 60] and pc == 45)
it = item(2, 2); n = nums(it['q']); p = pcts(it['q'])[0]; whole = n[0] / (p / 100)
typed('skill C3', it['accept'], whole, ['80.0'], ['39.2', '125', '0.8', '8'])
says('skill C3', it['q'] + it['exp'], r'$56$ is $70\%$ of what number?', r'$\dfrac{56}{0.70} = %s$' % fmt(whole))
ok('skill C3: 80, and 70 percent of 80 is 56', n == [56] and p == 70 and whole == 80 and of(p, whole) == n[0])
it = item(2, 3); n = nums(it['q']); p = pcts(it['q'])[0]; tax = of(p, n[0]); total = n[0] + tax
typed('skill C4', it['accept'], total, ['$25.80', '25.800'], [usd(tax), '24', '42', '31.5', '25.08'])
says('skill C4', it['q'] + it['exp'], r'A shirt costs $\$24$, and the sales tax is $7.5\%$', r'The tax is $0.075 \cdot 24 = %s$ dollars, so the total is $24 + %s = %s$ dollars' % (usd(tax), usd(tax), usd(total)),
     r'In one step, $1.075 \cdot 24 = %s$' % usd(total))
ok('skill C4: tax 1.80, total 25.80', n == [24] and p == F('7.5') and tax == F('1.8') and total == F('25.8') == n[0] * up(p))

it = item(3, 0); n = nums(it['q']); pc = change(n[0], n[1])
typed_percent('skill D1', it['accept'], pc, ['20', '16', '125'])
says('skill D1', it['q'] + it['exp'], 'A value goes from $64$ to $80$. The percent increase is', r'The change is $80 - 64 = %s$, and $\dfrac{%s}{64} = %s = %s\%%$' % (fmt(n[1] - n[0]), fmt(n[1] - n[0]), fmt(pc / 100), fmt(pc)))
ok('skill D1: 25 percent; dividing by the new value would give 20', n == [64, 80] and pc == 25 and (n[1] - n[0]) / n[1] * 100 == 20)
it = item(3, 1); n = nums(it['q']); pc = -change(n[0], n[1])
typed_percent('skill D2', it['accept'], pc, ['19', '40', '19.05', '84'])
says('skill D2', it['q'] + it['exp'], 'A value goes from $250$ to $210$. The percent decrease is', r'The change is $250 - 210 = %s$, and $\dfrac{%s}{250} = %s = %s\%%$' % (fmt(n[0] - n[1]), fmt(n[0] - n[1]), fmt(pc / 100), fmt(pc)))
ok('skill D2: 16 percent', n == [250, 210] and pc == 16)
it = item(3, 2); p = pcts(it['q'])[0]; n = nums(it['q']); orig = n[0] / up(p)
typed('skill D3', it['accept'], orig, ['65.0'], ['54.6', '127.4', '36.4', '51'])
says('skill D3', it['q'] + it['exp'], r'After a $40\%$ increase, a value is $91$', r'The multiplier for a $40\%$ increase is $1.40$', r'$\dfrac{91}{1.40} = %s$' % fmt(orig))
ok('skill D3: 65, and 65 raised by 40 percent is 91', n == [91] and p == 40 and orig == 65 and orig * up(p) == n[0])
it = item(3, 3); p = pcts(it['q']); mult = up(p[0]) * down(p[1]); lower = (1 - mult) * 100
mc('skill D4', it['opts'], it['correct'], None)
ok('skill D4: up 20 percent and then down 20 percent is 4 percent lower, which is the keyed choice', p == [20, 20] and mult == F('0.96') and lower == 4 and it['opts'][it['correct']] == r'$%s\%%$ lower.' % fmt(lower)
   and it['opts'] == [r'$4\%$ lower.', 'the same.', r'$4\%$ higher.', r'$20\%$ lower.'], it['opts'])
says('skill D4', it['q'] + it['exp'], r'A price is increased by $20\%$, and then the new price is decreased by $20\%$',
     r'$1.20 \cdot 0.80 = %s$, so the final price is $%s\%%$ of the original, which is $%s\%%$ lower' % (fmt(mult), fmt(mult * 100), fmt(lower)))

it = item(4, 0); n = nums(it['q'])
typed('skill E1', it['accept'], n[0] / n[1], ['580.0'], ['3625', '0.0017', '58'])
says('skill E1', it['q'] + it['exp'], r'A plane flies $1{,}450$ miles in $2.5$ hours', r'$\dfrac{1{,}450}{2.5} = %s$ miles per hour' % fmt(n[0] / n[1]))
ok('skill E1: 580 miles per hour', n == [1450, F('2.5')])
it = item(4, 1); n = nums(it['q']); t1, t2 = n[0] / n[1], n[2] / n[3]; sp_ = avg_speed((n[0], n[1]), (n[2], n[3]))
typed('skill E2', it['accept'], sp_, ['50.0'], ['52.5', '105', '51'])
says('skill E2', it['q'] + it['exp'], 'travels $90$ miles at $45$ miles per hour and then $60$ miles at $60$ miles per hour', 'for the $150$ miles',
     r'The times are $\dfrac{90}{45} = %s$ hours and $\dfrac{60}{60} = %s$ hour' % (fmt(t1), fmt(t2)), r'$\dfrac{150}{%s} = %s$ miles per hour' % (fmt(t1 + t2), fmt(sp_)))
ok('skill E2: 50 miles per hour, not the plain average of 52.5', n == [90, 45, 60, 60, 150] and n[0] + n[2] == n[4] and sp_ == 50 and (n[1] + n[3]) / 2 == F('52.5'))
it = item(4, 2); L = lets(it['q']); k_ = L[0][1] * L[1][1]; y_ = k_ / L[2][1]
typed('skill E3', it['accept'], y_, ['3.0'], ['48', '8.33', '60'])
says('skill E3', it['q'] + it['exp'], '$y$ varies inversely as $x$, and $y = 12$ when $x = 5$. When $x = 20$, $y =$', r'$k = 12 \cdot 5 = %s$, so $y = \dfrac{%s}{20} = %s$' % (fmt(k_), fmt(k_), fmt(y_)))
ok('skill E3: k = 60 and y = 3', L == [('y', 12), ('x', 5), ('x', 20)] and (k_, y_) == (60, 3))
it = item(4, 3); L = lets(it['q']); k_ = L[0][1] / L[1][1] ** 2; y_ = k_ * L[2][1] ** 2
typed('skill E4', it['accept'], y_, ['180.0'], ['60', '360', '6.67', '2.22'])
says('skill E4', it['q'] + it['exp'], '$y$ varies directly as the square of $x$, and $y = 20$ when $x = 2$. When $x = 6$, $y =$', r'$20 = k \cdot 2^2$, so $k = %s$. Then $y = %s \cdot 6^2 = %s$' % (fmt(k_), fmt(k_), fmt(y_)))
ok('skill E4: k = 5 and y = 180', L == [('y', 20), ('x', 2), ('x', 6)] and (k_, y_) == (5, 180))

it = item(5, 0); n = nums(it['q']); t_ = together(n[0], n[1])
typed('skill F1', it['accept'], t_, ['4.0'], ['18', '9', '6', '2', '0.25'])
says('skill F1', it['q'] + it['exp'], 'One worker can finish a job in $6$ hours, and another can finish it in $12$ hours. The number of hours they need together is',
     r'$\dfrac{1}{6} + \dfrac{1}{12} = \dfrac{3}{12} = \dfrac{1}{%s}$ of the job per hour, so the job takes $%s$ hours' % (fmt(t_), fmt(t_)))
ok('skill F1: 4 hours', n == [6, 12] and t_ == 4)
it = item(5, 1); n = nums(it['q']); o_ = apart(n[0], n[1])
typed('skill F2', it['accept'], o_, ['20.0'], ['9', '1', '4.5', '2.22', '0.05'])
says('skill F2', it['q'] + it['exp'], 'Two machines working together finish a job in $4$ hours. One of them, working alone, takes $5$ hours. The number of hours the other needs alone is',
     r'$\dfrac{1}{4} - \dfrac{1}{5} = \dfrac{1}{%s}$ of the job per hour, so the other machine takes $%s$ hours' % (fmt(o_), fmt(o_)))
ok('skill F2: 20 hours, and machines that need 5 and 20 hours need 4 together', n == [4, 5] and o_ == 20 and together(n[1], o_) == n[0])
it = item(5, 2); n = nums(it['q']); r_ = n[0] + n[1]
typed('skill F3', it['accept'], n[2] / r_, ['8.0'], ['75', '20', '13.33', '16', '40'])
says('skill F3', it['q'] + it['exp'], 'One machine labels $30$ bottles per minute, and another labels $45$ bottles per minute. The number of minutes they need together to label $600$ bottles is',
     r'Together they label $30 + 45 = %s$ bottles per minute, and $\dfrac{600}{%s} = %s$ minutes' % (fmt(r_), fmt(r_), fmt(n[2] / r_)))
ok('skill F3: 8 minutes', n == [30, 45, 600] and n[2] / r_ == 8)
it = item(5, 3); n = nums(it['q']); o_ = apart(n[0], n[1])
typed('skill F4', it['accept'], o_, ['24.0'], [fmt(together(n[0], n[1])), '20', '4', '10'])
says('skill F4', it['q'] + it['exp'], 'A pipe fills a tank in $8$ hours, and an open drain empties the full tank in $12$ hours. With both open, the number of hours needed to fill the tank is',
     r'$\dfrac{1}{8} - \dfrac{1}{12} = \dfrac{1}{%s}$ of the tank per hour, so the tank fills in $%s$ hours' % (fmt(o_), fmt(o_)))
ok('skill F4: 24 hours; adding the two rates would give 4.8', n == [8, 12] and o_ == 24 and together(n[0], n[1]) == F('4.8'))
it = item(6, 0); n = nums(it['q']); p = pcts(it['q']); ing = of(p[0], n[0])
typed('skill G1', it['accept'], ing, ['3.0'], ['300', '0.3', '12', '2.08'])
says('skill G1', it['q'] + it['exp'], r'The number of liters of acid in $25$ liters of a $12\%$ acid solution is', r'$0.12 \cdot 25 = %s$ liters' % fmt(ing))
ok('skill G1: 3 liters', n == [25] and p == [12] and ing == 3)
it = item(6, 1); n = nums(it['q']); p = pcts(it['q']); ing, tot, pc = mix((n[0], p[0]), (n[1], p[1]))
typed_percent('skill G2', it['accept'], pc, [fmt((p[0] + p[1]) / 2), '45', '2.5'])
says('skill G2', it['q'] + it['exp'], r'A chemist mixes $4$ liters of a $10\%$ acid solution with $6$ liters of a $35\%$ acid solution. The percent of acid in the mixture is',
     r'The acid is $0.10 \cdot 4 + 0.35 \cdot 6 = %s$ liters out of $%s$ liters, and $\dfrac{%s}{%s} = %s\%%$' % (fmt(ing), fmt(tot), fmt(ing), fmt(tot), fmt(pc)))
ok('skill G2: 25 percent; the average of the two percents is 22.5', n == [4, 6] and p == [10, 35] and pc == 25 and (p[0] + p[1]) / 2 == F('22.5'))
it = item(6, 2); n = nums(it['q']); p = pcts(it['q']); ing, tot, pc = mix((n[0], p[0]), (n[1], 0))
typed_percent('skill G3', it['accept'], pc, ['25', '21', '5', '4'])
says('skill G3', it['q'] + it['exp'], r'A drink of $16$ ounces is $25\%$ juice. After $4$ ounces of water are added, the percent of juice in the drink is',
     r'The juice is $0.25 \cdot 16 = %s$ ounces, and the new total is $16 + 4 = %s$ ounces. The drink is $\dfrac{%s}{%s} = %s\%%$ juice' % (fmt(ing), fmt(tot), fmt(ing), fmt(tot), fmt(pc)))
ok('skill G3: 20 percent', n == [16, 4] and p == [25] and (ing, tot, pc) == (4, 20, 20))
it = item(6, 3); n = nums(it['q']); cost = n[0] * n[1] + n[2] * n[3]; lb = n[0] + n[2]
typed('skill G4', it['accept'], cost / lb, ['$4', '4.00', '4.0'], [fmt((n[1] + n[3]) / 2), '12', '32', '8'])
says('skill G4', it['q'] + it['exp'], r'A store mixes $6$ pounds of raisins that cost $\$2$ per pound with $2$ pounds of almonds that cost $\$10$ per pound. The cost of the mixture, in dollars per pound, is',
     r'The cost is $6 \cdot 2 + 2 \cdot 10 = %s$ dollars for $%s$ pounds, and $\dfrac{%s}{%s} = %s$ dollars per pound' % (fmt(cost), fmt(lb), fmt(cost), fmt(lb), fmt(cost / lb)))
ok('skill G4: 4 dollars per pound; the average of the two prices is 6', n == [6, 2, 2, 10] and cost / lb == 4 and (n[1] + n[3]) / 2 == 6)


# ───────────────────────── 7. practice ─────────────────────────
q = G[0]; r_ = ratios_in(q['stem'])[0]; n = nums(q['stem']); one_ = n[0] / r_[0]; sugar = one_ * r_[1]
mc('practice 1', q['options'], q['correct'], sugar, others={'B': F(r_[1], sum(r_)) * n[0], 'A': one_, 'D': n[0] * r_[0] / r_[1]})
says('practice 1', q['stem'] + q['sol'], 'flour and sugar in the ratio $3 : 2$ by weight', 'uses $30$ ounces of flour', r'one part is $\dfrac{30}{3} = %s$ ounces' % fmt(one_), r'$2 \cdot %s = %s$ ounces' % (fmt(one_), fmt(sugar)))
says('practice 1 trap', q['trap'], r'Choice B treats $30$ as the whole mix and takes $\dfrac{2}{5}$ of it', 'Choice A stops at the size of one part', r'Choice D turns the ratio upside down: $30 \cdot \dfrac{3}{2}$')
ok('practice 1: 30 ounces of flour and 20 ounces of sugar are in the ratio 3 : 2', (r_, n) == ([3, 2], [30]) and sugar == 20 and n[0] / sugar == F(3, 2))

q = G[1]; n = nums(q['stem']); p = pcts(q['stem'])[0]; bus = of(p, n[0])
mc('practice 2', q['options'], q['correct'], bus, others={'B': n[0] - bus, 'C': n[0] - p, 'D': n[0] / (p / 100)})
says('practice 2', q['stem'] + q['sol'], r'A school has $850$ students, and $34\%$ of them ride a bus to school', r'$34\% = 0.34$', r'$0.34 \cdot 850 = %s$ students' % fmt(bus))
says('practice 2 trap', q['trap'], 'Choice B is the number of students who do not ride a bus, $850 - %s$' % fmt(bus), 'Choice C subtracts $34$ from $850$, which treats the percent as a number of students',
     r'Choice D divides by the percent: $\dfrac{850}{0.34}$', 'A part of the school cannot be larger than the school')
ok('practice 2: 289 students', n == [850] and p == 34 and bus == 289 and n[0] / (p / 100) > n[0])

q = G[2]; n = nums(q['stem']); rate = n[0] / n[1]; mins = n[2] / rate
mc('practice 3', q['options'], q['correct'], mins, others={'A': rate, 'B': n[2] / n[0], 'C': n[0] * n[1]})
says('practice 3', q['stem'] + q['sol'], 'A hose fills a $15$-gallon bucket in $2.5$ minutes', 'a $240$-gallon tank', r'$\dfrac{15}{2.5} = %s$ gallons per minute' % fmt(rate), r'$\dfrac{240}{%s} = %s$ minutes' % (fmt(rate), fmt(mins)))
says('practice 3 trap', q['trap'], 'Choice A is the rate, in gallons per minute, not a time', r'Choice B is the number of buckets that fit in the tank, $\dfrac{240}{15}$',
     r'Each bucket takes $2.5$ minutes, and $%s \cdot 2.5 = %s$' % (fmt(n[2] / n[0]), fmt(mins)), r'Choice C multiplies the two given numbers, $15 \cdot 2.5$')
ok('practice 3: 40 minutes, which is 16 buckets at 2.5 minutes each', n == [15, F('2.5'), 240] and mins == 40 == n[2] / n[0] * n[1])

q = G[3]; n = nums(q['stem']); hours_ = n[1] * HR_DAY; inches = n[0] * hours_; feet = inches / INCH_FT
mc('practice 4', q['options'], q['correct'], feet, others={'D': inches, 'A': feet / n[1], 'C': inches / n[1]})
says('practice 4', q['stem'] + q['sol'], 'grows $1.5$ inches per hour', 'how many feet does it grow in $2$ days', r'$2$ days is $2 \cdot 24 = %s$ hours' % fmt(hours_), r'$1.5 \cdot %s = %s$ inches' % (fmt(hours_), fmt(inches)),
     r'$\dfrac{%s}{12} = %s$ feet' % (fmt(inches), fmt(feet)))
says('practice 4 trap', q['trap'], 'The question asks for feet, and the rate is in inches', 'Choice D is the growth in inches', 'Choice A is the growth in feet for one day', 'Choice C is the growth in inches for one day')
ok('practice 4: 6 feet', n == [F('1.5'), 2] and feet == 6)

q = G[4]; tb = first_table(q['stem']); EN = B.ENROLL
ok('practice 5 table: enrollment of 450, 480, 552 and 540 students in 2021 to 2024', tb == [['Year', '2021', '2022', '2023', '2024'], ['Students', '450', '480', '552', '540']] and tb[0][1:] == EN['years'] and [int(v) for v in tb[1][1:]] == EN['students'], tb)
yr = re.search(r'from (\d{4}) to (\d{4})\?', q['stem']).groups(); enr = dict(zip(tb[0][1:], (F(v) for v in tb[1][1:]))); a_, b_ = enr[yr[0]], enr[yr[1]]; pc = change(a_, b_)
objs = mc('practice 5', q['options'], q['correct'], pc / 100, others={'C': (b_ - a_) / 100, 'D': b_ / a_})
ok('practice 5: choice A is the change divided by the new value, rounded to a whole percent', round(float((b_ - a_) / b_ * 100)) == 13 and same(objs[0], F(13, 100)), objs[0])
says('practice 5', q['stem'] + q['sol'], 'The table below shows the number of students enrolled at a school in each of $4$ years', 'What was the percent increase in enrollment from 2022 to 2023?',
     '$%s$ students in 2022 and $%s$ students in 2023' % (fmt(a_), fmt(b_)), '$%s - %s = %s$ students' % (fmt(b_), fmt(a_), fmt(b_ - a_)), r'$\dfrac{%s}{%s} = %s$' % (fmt(b_ - a_), fmt(a_), fmt(pc / 100)), r'$%s\%%$' % fmt(pc))
says('practice 5 trap', q['trap'], r'Choice A divides the change by the new value, $\dfrac{%s}{%s}$, which is about $13\%%$' % (fmt(b_ - a_), fmt(b_)), 'Choice C is the change in students, not a percent',
     r'Choice D is the new enrollment as a percent of the old one: $\dfrac{%s}{%s} = %s$' % (fmt(b_), fmt(a_), fmt(b_ / a_)))
ok('practice 5: 15 percent from 2022 to 2023; the year before rose by less, and the year after is a decrease', yr == ('2022', '2023') and pc == 15 and 0 < change(enr['2021'], enr['2022']) < 10 and change(enr['2023'], enr['2024']) < 0
   and nums(q['stem'])[0] == len(EN['years']))

q = G[5]; n = nums(q['stem']); p = pcts(q['stem'])[0]; food = n[0] / up(p)
mc('practice 6', q['options'], q['correct'], food, others={'B': n[0] * down(p), 'D': n[0] * up(p), 'A': n[0] - p})
says('practice 6', q['stem'] + q['sol'], r'A restaurant bill is $\$54.00$ after a $20\%$ tip is added to the cost of the food', r'adding $20\%$ multiplies the cost by $1.20$', r'$\dfrac{54}{1.20} = %s$ dollars' % fmt(food),
     r'$1.20 \cdot %s = 54$' % fmt(food))
says('practice 6 trap', q['trap'], r'Choice B takes $20\%$ off the total: $0.80 \cdot 54$', r'The tip was $20\%$ of the food cost, not $20\%$ of $\$54$', r'Choice D adds another $20\%$ to the total', 'Choice A subtracts $20$ dollars')
ok('practice 6: the food cost 45 dollars, and a 20 percent tip on it brings the bill to 54', n == [54] and p == 20 and food == 45 and food + of(p, food) == n[0])

q = G[6]; n = nums(q['stem']); m_ = re.search(r'leaves a station at (\d+):(\d\d) a\.m\.', q['stem']); start = int(m_.group(1)) * 60 + int(m_.group(2)); hrs = n[0] / n[1]; arrive = start + hrs * 60
mc('practice 7', q['options'], q['correct'], None)
ok('practice 7: the keyed time is 3 hours 45 minutes after 9:15 a.m.', q['options'][q['correct']] == clock(arrive) == '1:00 p.m.' and hm(hrs) == (3, 45) and start == 555, (clock(arrive), hrs))
ok('practice 7: the other three times are the ones the note describes: 3.5 hours, 4 hours, and 3 hours 75 minutes', q['options'] == [clock(start + F('3.5') * 60), clock(arrive), clock(start + 4 * 60), clock(start + 3 * 60 + 75)], q['options'])
says('practice 7', q['stem'] + q['sol'], 'leaves a station at 9:15 a.m. and travels $210$ miles at an average speed of $56$ miles per hour', r'$\dfrac{210}{56} = %s$ hours' % fmt(hrs),
     r'$0.75 \cdot 60 = %s$, so the trip takes $%d$ hours $%s$ minutes' % (fmt(hm(hrs)[1]), hm(hrs)[0], fmt(hm(hrs)[1])), '9:15 a.m. plus $3$ hours is %s, and $45$ more minutes is %s' % (clock(start + 180), clock(arrive)))
says('practice 7 trap', q['trap'], 'A time of $3.75$ hours is not $3$ hours $75$ minutes. Reading it that way gives choice D', 'Choice A uses $3.5$ hours, and choice C uses $4$ hours')
ok('practice 7: numbers read', n == [210, 56] and hrs == F('3.75'))

q = G[7]; n = nums(q['stem']); t1, t2 = n[0] / n[1], n[2] / n[3]; sp_ = avg_speed((n[0], n[1]), (n[2], n[3]))
mc('practice 8', q['options'], q['correct'], sp_, others={'B': (n[1] + n[3]) / 2, 'D': n[1] + n[3], 'C': (2 * n[1] + n[3]) / 3})
says('practice 8', q['stem'] + q['sol'], 'jogs $3$ miles at $6$ miles per hour and then walks $3$ miles at $3$ miles per hour', 'for the $6$ miles', r'$\dfrac{3}{6} = %s$ hour and $\dfrac{3}{3} = %s$ hour' % (fmt(t1), fmt(t2)),
     '$%s + %s = %s$ hours' % (fmt(t1), fmt(t2), fmt(t1 + t2)), r'$\dfrac{6}{%s} = %s$ miles per hour' % (fmt(t1 + t2), fmt(sp_)))
says('practice 8 trap', q['trap'], r'Choice B averages the two speeds, $\dfrac{6 + 3}{2}$', r'Carlos spends twice as long walking as jogging, so the walking speed counts twice: $\dfrac{6 + 3 + 3}{3} = %s$' % fmt(sp_),
     r'Choice C counts the jogging speed twice in its place, $\dfrac{6 + 6 + 3}{3}$', 'Choice D adds the speeds')
ok('practice 8: 4 miles per hour, and the walk takes twice as long as the jog', n == [3, 6, 3, 3, 6] and t2 == 2 * t1 and sp_ == 4 == (n[1] + 2 * n[3]) / 3 and n[0] + n[2] == n[4])

q = G[8]; n = nums(q['stem']); p = pcts(q['stem']); raised = n[0] * up(p[0]); sale = raised * down(p[1]); mult = up(p[0]) * down(p[1])
mc('practice 9', q['options'], q['correct'], sale, others={'C': n[0], 'D': raised, 'A': n[0] * down(p[1])})
says('practice 9', q['stem'] + q['sol'], r'raises the price of a $\$160$ pair of boots by $25\%$', r'reduces the new price by $25\%$', r'$1.25 \cdot 160 = %s$ dollars' % fmt(raised), r'$0.75 \cdot %s = %s$ dollars' % (fmt(raised), fmt(sale)),
     r'$1.25 \cdot 0.75 = %s$, and $%s \cdot 160 = %s$' % (fmt(mult), fmt(mult), fmt(sale)))
says('practice 9 trap', q['trap'], 'Choice C assumes that the two changes cancel', r'The decrease is $25\%%$ of $\$%s$, which is $\$%s$, and the increase was $25\%%$ of $\$160$, which is $\$%s$' % (fmt(raised), fmt(of(p[1], raised)), fmt(of(p[0], n[0]))),
     'Choice D stops after the increase', 'Choice A applies only the decrease')
ok('practice 9: 150 dollars, which is 6.25 percent below the first price', n == [160] and p == [25, 25] and sale == 150 and mult == F('0.9375'))

q = G[9]; n = nums(q['stem']); k_ = n[1] * n[0]; freq = k_ / n[2]
mc('practice 10', q['options'], q['correct'], freq, others={'A': n[1] * n[2] / n[0], 'B': n[1] - (n[0] - n[2]), 'C': n[1] + (n[0] - n[2])})
says('practice 10', q['stem'] + q['sol'], 'varies inversely as its length', 'A string that is $60$ centimeters long vibrates at $240$ hertz', 'shortened to $45$ centimeters', r'$k = 240 \cdot 60 = %s$' % fmt(k_),
     r'$\dfrac{%s}{45} = %s$ hertz' % (fmt(k_), fmt(freq)))
says('practice 10 trap', q['trap'], r'Choice A uses a direct proportion, $240 \cdot \dfrac{45}{60}$', 'Choice B subtracts $15$ from the frequency, and choice C adds $15$')
ok('practice 10: 320 hertz, and the product of frequency and length is the same for both lengths', n == [60, 240, 45] and freq == 320 and freq * n[2] == n[1] * n[0] and freq > n[1] and n[0] - n[2] == 15)

q = G[10]; n = nums(q['stem']); a_, b_, h_ = n; left = 1 - h_ / a_; rate = 1 / a_ + 1 / b_; more = left / rate
mc('practice 11', q['options'], q['correct'], more, others={'B': together(a_, b_), 'C': left * b_, 'D': a_ - h_})
says('practice 11', q['stem'] + q['sol'], 'Pump A can fill a tank in $12$ hours, and pump B can fill the same tank in $6$ hours. Pump A runs alone for $3$ hours, and then pump B is turned on as well',
     'How many more hours do the two pumps need to finish filling the tank?', 'pump A fills the tank in $12$ hours, pump B fills it in $6$ hours, and pump A runs alone for the first $3$ hours',
     r'$3 \cdot \dfrac{1}{12} = \dfrac{1}{4}$ of the tank, so $\dfrac{3}{4}$ of the tank is left', r'$\dfrac{1}{12} + \dfrac{1}{6} = \dfrac{3}{12} = \dfrac{1}{4}$ of the tank per hour', r'$\dfrac{3}{4} \div \dfrac{1}{4} = %s$ hours' % fmt(more))
says('practice 11 trap', q['trap'], 'Choice B is the time the two pumps would need for the whole tank, $%s$ hours' % fmt(together(a_, b_)), 'A quarter of the tank is already full when pump B starts',
     r'Choice C has pump B fill the rest alone: $\dfrac{3}{4} \cdot 6 = %s$' % fmt(left * b_), 'Choice D is the time pump A would still need alone, $12 - 3 = %s$' % fmt(a_ - h_))
ok('practice 11: a quarter is full, three quarters are left, the pumps fill a quarter per hour, 3 more hours', n == [12, 6, 3] and (h_ / a_, left, rate, more) == (F(1, 4), F(3, 4), F(1, 4), 3)
   and h_ / a_ + more * rate == 1)

q = G[11]; n = nums(q['stem']); p = pcts(q['stem']); x12 = n[0] * (p[2] - p[1]) / (p[0] - p[2]); ing, tot, pc = mix((n[0], p[1]), (x12, p[0])); x12_trap = (of(p[2], n[0]) - of(p[1], n[0])) / (p[0] / 100)
mc('practice 12', q['options'], q['correct'], x12, others={'A': x12_trap, 'B': of(p[0], x12), 'D': n[0] + x12})
says('practice 12', q['stem'] + q['sol'], r'How many liters of a $60\%$ acid solution should be added to $20$ liters of a $15\%$ acid solution to make a solution that is $30\%$ acid?',
     r'$20$ liters of a $15\%$ acid solution, a $60\%$ acid solution to add, and a target of $30\%$', r'$x$ liters of the $60\%$ solution are added', r'$0.15 \cdot 20 + 0.60x = 0.30(20 + x)$',
     '$3 + 0.6x = 6 + 0.3x$, so $0.3x = 3$ and $x = %s$ liters' % fmt(x12), r'the acid is $%s + %s = %s$ liters out of $%s$ liters, and $\dfrac{%s}{%s} = 30\%%$' % (fmt(of(p[1], n[0])), fmt(of(p[0], x12)), fmt(ing), fmt(tot), fmt(ing), fmt(tot)))
says('practice 12 trap', q['trap'], r'Choice A leaves $x$ out of the new total: $3 + 0.6x = 0.30 \cdot 20$ gives $x = %s$' % fmt(x12_trap), 'The total grows when the solution is added',
     r'Choice B is the acid that is added, $0.60 \cdot 10 = %s$ liters, not the solution' % fmt(of(p[0], x12)), 'Choice D is the total after mixing, $20 + 10 = %s$ liters' % fmt(n[0] + x12))
ok('practice 12: 10 liters, and the mixture is then 30 percent acid', n == [20] and p == [60, 15, 30] and x12 == 10 and pc == p[2] and (ing, tot) == (9, 30) and x12_trap == 5)

# ───────────────────────── 8. challenge ─────────────────────────
q = C[0]; rr = ratios_in(q['stem']); n = nums(q['stem'])
sols = [(b_, g_) for b_ in range(1, 200) for g_ in range(1, 200) if F(b_, g_) == F(rr[0][0], rr[0][1]) and F(b_, g_ + int(n[0])) == F(rr[1][0], rr[1][1])]
ok('challenge 1: one club fits both ratios: 18 boys and 24 girls', sols == [(18, 24)] and rr == [[3, 4], [3, 5]] and n == [6], sols)
boys, girls = sols[0]
mc('challenge 1', q['options'], q['correct'], boys, others={'C': girls, 'D': girls + n[0]})
says('challenge 1', q['stem'] + q['sol'], 'The ratio of boys to girls in a chess club is $3 : 4$. After $6$ more girls join the club, the ratio of boys to girls is $3 : 5$', 'The girls go from $4$ parts to $5$ parts, so one part is $6$ students',
     r'$3 \cdot 6 = %d$ boys' % boys, r'there were $4 \cdot 6 = %d$ girls, then $%s$, and $%d : %s$ is $3 : 5$' % (girls, fmt(girls + n[0]), boys, fmt(girls + n[0])))
says('challenge 1 trap', q['trap'], 'Choice C is the number of girls at the start, and choice D is the number of girls at the end', 'Choice A would give $16$ girls at the start and $22$ at the end, and $12 : 22$ is not $3 : 5$')
ok('challenge 1 trap: 12 boys would mean 16 girls, then 22, which is not 3 : 5', F(12, 16) == F(3, 4) and 16 + n[0] == 22 and F(12, 22) != F(3, 5))

q = C[1]; p = pcts(q['stem'])[0]; n = nums(q['stem']); sale = n[1] + n[0]; orig = sale / down(p)
mc('challenge 2', q['options'], q['correct'], orig, others={'A': n[1] / down(p), 'C': n[1] / down(p) + n[0], 'B': sale * up(p)})
says('challenge 2', q['stem'] + q['sol'], r'reduces the price of a jacket by $40\%$ for a sale', r'a coupon for $\$15$ off the sale price and pays $\$57$', 'The sale price was $57 + 15 = %s$ dollars' % fmt(sale),
     r'A $40\%$ discount multiplies the price by $0.60$', r'$\dfrac{%s}{0.60} = %s$ dollars' % (fmt(sale), fmt(orig)), r'$0.60 \cdot %s = %s$, and $%s - 15 = 57$' % (fmt(orig), fmt(sale), fmt(sale)))
says('challenge 2 trap', q['trap'], r'Choice A divides $\$57$ by $0.60$ and leaves out the coupon', 'Choice C adds the coupon after dividing', r'Choice B adds $40\%%$ to the sale price, $1.40 \cdot %s$' % fmt(sale))
ok('challenge 2: 120 dollars; 40 percent off and 15 dollars off leaves 57', n == [15, 57] and p == 40 and orig == 120 and orig * down(p) - n[0] == n[1])

q = C[2]; trip = read_trip('c_trip', FG['c_trip']); TR_ = B.TRIP
ok('challenge 3 figure: the path goes through (0, 0), (2, 30), (3, 30) and (5, 70), as in the data list and the alt text', trip == [(0, 0), (2, 30), (3, 30), (5, 70)] == [tuple(p_) for p_ in TR_['pts']]
   and all('(%d, %d)' % p_ in FG['c_trip']['alt'] for p_ in trip), trip)
(x0_, y0_), (x1_, y1_) = trip[0], trip[-1]
ok('challenge 3: Dana never turns back, and she rests for one hour', all(trip[i][1] <= trip[i + 1][1] and trip[i][0] < trip[i + 1][0] for i in range(len(trip) - 1)) and [b_[0] - a_[0] for a_, b_ in zip(trip, trip[1:]) if a_[1] == b_[1]] == [1])
sp_ = F(y1_ - y0_, x1_ - x0_); n = nums(q['stem'])
mc('challenge 3', q['options'], q['correct'], sp_, others={'C': F(y1_, x1_ - 1), 'B': F(trip[1][1], trip[1][0]), 'D': F(trip[3][1] - trip[2][1], trip[3][0] - trip[2][0])})
says('challenge 3', q['stem'] + q['sol'], 'The graph above shows Dana’s distance from home during a $5$-hour bike trip, including a rest stop',
     'the graph starts at $(0, 0)$ and ends at $(%d, %d)$, with a flat part from $%d$ hours to $%d$ hours' % (x1_, y1_, trip[1][0], trip[2][0]), 'Dana ends $%d$ miles from home, and she never turns back' % y1_,
     'The trip takes $%d$ hours, including the rest stop' % x1_, r'$\dfrac{%d}{%d} = %s$ miles per hour' % (y1_, x1_, fmt(sp_)))
says('challenge 3 trap', q['trap'], r'Choice C leaves out the rest stop: $\dfrac{%d}{%d}$' % (y1_, x1_ - 1), r'Choice B is her speed for the first $2$ hours, $\dfrac{%d}{%d}$, and choice D is her speed for the last $2$ hours, $\dfrac{%d}{%d}$'
     % (trip[1][1], trip[1][0], trip[3][1] - trip[2][1], trip[3][0] - trip[2][0]))
ok('challenge 3: 14 miles per hour over the 5 hours', n == [5] == [x1_] and sp_ == 14)

q = C[3]; n = nums(q['stem']); secs = n[2] * SEC_MIN; length = n[1] * secs; width = n[0] / INCH_FT; area = length * width
mc('challenge 4', q['options'], q['correct'], area, others={'D': n[0] * length, 'A': width * n[1] * n[2], 'B': n[0] * n[1] * n[2]})
says('challenge 4', q['stem'] + q['sol'], 'paints a stripe that is $4$ inches wide', 'moves forward at $3$ feet per second', 'in $2$ minutes', '$2$ minutes is $%s$ seconds' % fmt(secs), r'$3 \cdot %s = %s$ feet' % (fmt(secs), fmt(length)),
     r'$4$ inches is $\dfrac{4}{12} = \dfrac{1}{3}$ foot', r'$%s \cdot \dfrac{1}{3} = %s$ square feet' % (fmt(length), fmt(area)))
says('challenge 4 trap', q['trap'], r'Choice D leaves the width in inches: $4 \cdot %s$' % fmt(length), r'Choice A leaves the time in minutes: $\dfrac{1}{3} \cdot 3 \cdot 2$', r'Choice B converts nothing: $4 \cdot 3 \cdot 2$')
ok('challenge 4: 120 square feet', n == [4, 3, 2] and width == F(1, 3) and (secs, length, area) == (120, 360, 120))

q = C[4]; p = pcts(q['stem'])[0]; back = (1 - 1 / up(p)) * 100
mc('challenge 5', q['options'], q['correct'], back, others={'B': p, 'D': 100 / up(p), 'C': 100 - p})
says('challenge 5', q['stem'] + q['sol'], r'was increased by $25\%$', r'decreased by $p\%$, which brought the price back to its original value', r'Use $\$100$. After the increase the price is $\$%s$' % fmt(100 * up(p)),
     'The price must fall by $%s - 100 = %s$ dollars' % (fmt(100 * up(p)), fmt(100 * up(p) - 100)), r'$\dfrac{%s}{%s} = 0.20$, so $p = %s$' % (fmt(100 * up(p) - 100), fmt(100 * up(p)), fmt(back)), r'$1.25 \cdot 0.80 = 1$')
says('challenge 5 trap', q['trap'], 'Choice B assumes that the same percent undoes the change', r'Choice D is the multiplier, $0.80$, written as a percent', r'Choice C is $100 - 25$, the percent that is left after a $25\%$ decrease')
ok('challenge 5: p = 20, for any starting price', p == 25 and back == 20 and all(v * up(p) * down(back) == v for v in (100, 80, 37)) and up(p) * down(p) != 1)

q = C[5]; n = nums(q['stem']); k_ = n[1] * n[0] ** 2; bright = k_ / n[2] ** 2; times = n[2] / n[0]
mc('challenge 6', q['options'], q['correct'], bright, others={'B': n[1] / times, 'C': n[1] * times, 'D': n[1] * times ** 2})
says('challenge 6', q['stem'] + q['sol'], 'varies inversely as the square of the distance', 'When the lamp is $2$ meters from the screen, the brightness is $90$ units', 'when the lamp is $6$ meters from the screen',
     r'$k = 90 \cdot 2^2 = %s$' % fmt(k_), r'$\dfrac{%s}{6^2} = \dfrac{%s}{36} = %s$ units' % (fmt(k_), fmt(k_), fmt(bright)),
     r'the distance is $%s$ times as great, so the brightness is divided by $3^2 = %s$: $\dfrac{90}{%s} = %s$' % (fmt(times), fmt(times ** 2), fmt(times ** 2), fmt(bright)))
says('challenge 6 trap', q['trap'], r'Choice B varies inversely without the square: $\dfrac{90}{3}$', r'Choice C varies directly: $90 \cdot 3$', r'Choice D varies directly as the square: $90 \cdot 9$')
ok('challenge 6: 10 units, and brightness times distance squared is the same at both distances', n == [2, 90, 6] and bright == 10 and bright * n[2] ** 2 == n[1] * n[0] ** 2)

# ───────────────────────── 9. exit ticket ─────────────────────────
q = E[0]; r_ = ratios_in(q['q'])[0]; n = nums(q['q']); one_, (sop, alt) = split(n[0], r_)
mc('exit 1', q['opts'], q['correct'], alt, others={'D': sop, 'A': one_, 'B': sum(r_)})
says('exit 1', q['q'] + q['exp'], 'The sopranos and altos in a choir are in the ratio $7 : 5$, and the choir has $48$ singers in these two groups', 'There are $7 + 5 = %s$ parts' % fmt(sum(r_)), r'one part is $\dfrac{48}{12} = %s$ singers' % fmt(one_),
     r'The altos are $5 \cdot %s = %s$' % (fmt(one_), fmt(alt)), 'The value $%s$ is the number of sopranos, $%s$ is the number of parts, and $%s$ is one part' % (fmt(sop), fmt(sum(r_)), fmt(one_)))
ok('exit 1: 28 sopranos and 20 altos', (r_, n) == ([7, 5], [48]) and (sop, alt) == (28, 20))
q = E[1]; n = nums(q['q']); p = pcts(q['q'])[0]; sale = n[0] * down(p)
mc('exit 2', q['opts'], q['correct'], sale, others={'B': n[0] - p, 'D': n[0] * up(p), 'C': n[0] * down(p / 10)})
says('exit 2', q['q'] + q['exp'], r'A tablet priced at $\$260$ is on sale for $35\%$ off', r'The multiplier is $%s$, and $%s \cdot 260 = %s$ dollars' % (fmt(down(p)), fmt(down(p)), fmt(sale)),
     r'The value $\$%s$ subtracts $35$ dollars, $\$%s$ takes off $3.5\%%$, and $\$%s$ adds $35\%%$ to the price' % (fmt(n[0] - p), usd(n[0] * down(p / 10)), fmt(n[0] * up(p))))
ok('exit 2: 169 dollars', n == [260] and p == 35 and sale == 169)
q = E[2]; n = nums(q['q']); t1, t2 = n[0] / n[1], n[2] / n[3]; sp_ = avg_speed((n[0], n[1]), (n[2], n[3]))
mc('exit 3', q['opts'], q['correct'], sp_, others={'C': (n[1] + n[3]) / 2, 'A': t1 + t2, 'D': n[1] + n[3]})
says('exit 3', q['q'] + q['exp'], 'rides $24$ miles at $12$ miles per hour and then $24$ miles at $8$ miles per hour', 'for the $48$ miles',
     r'The times are $\dfrac{24}{12} = %s$ hours and $\dfrac{24}{8} = %s$ hours, so the average speed is $\dfrac{48}{%s} = %s$ miles per hour' % (fmt(t1), fmt(t2), fmt(t1 + t2), fmt(sp_)),
     'The value $%s$ is the plain average of the two speeds' % fmt((n[1] + n[3]) / 2))
ok('exit 3: 9.6 miles per hour', n == [24, 12, 24, 8, 48] and n[0] + n[2] == n[4] and sp_ == F('9.6'))

# ───────────────────────── 10. equations, formulas left to reading ─────────────────────────
half = R(5, 2)
KNOWN = {
    'rule 2': [{'a': 3, 'b': 4, 'c': 6, 'd': 8}],                                     # one proportion; the cross products are checked on three more above
    'rule 2 ex A': [{'x': 9}],
    'rule 2 ex C': [{'x': 6}],
    'rule 6': [{'d': 120, 'r': 40, 't': 3}],
    # the formula box of Rule 8 must hold for the worked examples below it: A (direct), B (inverse), C (square) and E (two variables)
    'rule 8': [{'x': 6, 'y': 18, 'k': 3}, {'x': 6, 'y': 8, 'k': 48}, {'x': 2, 'y': 64, 'k': 16}, {'x': 4, 'y': 2, 'z': 10, 'k': 5}],
    'rule 8 ex A': [{'x': 6, 'y': 18, 'k': 3}, {'x': 10, 'y': 30, 'k': 3}],
    'rule 8 ex B': [{'x': 6, 'y': 8, 'k': 48}, {'x': 16, 'y': 3, 'k': 48}],
    'rule 8 ex C': [{'k': 16}],
    'rule 8 ex D': [{'k': 36}],
    'rule 8 ex E': [{'x': 4, 'y': 2, 'z': 10, 'k': 5}, {'x': 9, 'y': 15, 'z': 3, 'k': 5}],
    'rule 9': [{'a': 6, 'b': 3, 't': 2}, {'a': 20, 'b': 30, 't': 12}],                 # the formula box of Rule 9 must hold for Examples A and B below it
    'rule 10 ex D': [{'x': 5}],
    'mistake 2': [{'x': 35}, {'x': R(80, 7)}],                                        # the matching setup, then the mixed setup shown on purpose (about 11.43)
    'step 2 rule': [{'a': 3, 'b': 4, 'c': 6, 'd': 8}],
    'step 6 rule': [{'d': 120, 'r': 40, 't': 3}],
    'step 8 rule': [{'x': 6, 'y': 18, 'k': 3}, {'x': 6, 'y': 8, 'k': 48}],
    'step 8 sol': [{'k': 1800}],
    'step 8 trap': [{'P': 225}],                                                     # the direct proportion shown on purpose
    'step 8 quick check': [{'x': 14, 'y': 35, 'k': half}, {'x': 22, 'y': 55, 'k': half}],
    'step 9 rule': [{'a': 12, 'b': 24, 't': 8}],
    'skill A3': [{'x': 21}],
    'skill E3': [{'x': 5, 'y': 12, 'k': 60}, {'x': 20, 'y': 3, 'k': 60}],
    'skill E4': [{'x': 2, 'y': 20, 'k': 5}, {'x': 6, 'y': 180, 'k': 5}],
    'practice 10': [{'k': 14400}],
    'practice 12': [{'x': 10}],
    'practice 12 trap': [{'x': 5}],                                                  # the equation with x left out of the total, shown on purpose
    'challenge 5': [{'p': 20}],
    'challenge 6': [{'k': 360}],
}
EXPECTED_LEFT = []
EXPECTED_SKIPPED = [
    ('rule 1', r'\text{one part} = \dfrac{\text{total}}{\text{number of parts}}'),
    ('rule 4', r'\text{part} = \text{percent} \cdot \text{whole}'),
    ('rule 5', r'\text{percent change} = \dfrac{\text{new} - \text{original}}{\text{original}}'),
    ('rule 6', r'\text{average speed} = \dfrac{\text{total distance}}{\text{total time}}'),
    ('step 1 rule', r'\text{one part} = \dfrac{\text{total}}{\text{number of parts}}'),
    ('step 4 rule', r'\text{part} = \text{percent} \cdot \text{whole}'),
    ('step 5 rule', r'\text{percent change} = \dfrac{\text{new} - \text{original}}{\text{original}}'),
    ('step 6 rule', r'\text{average speed} = \dfrac{\text{total distance}}{\text{total time}}'),
]
settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, {})
# the values used above for the letters are the ones this script worked out on its own
ok('the reported values for the letters match the recomputation', KNOWN['rule 8 ex A'][1]['y'] == 30 and KNOWN['step 8 trap'][0]['P'] == direct_p and KNOWN['practice 10'][0]['k'] == 240 * 60 and KNOWN['challenge 6'][0]['k'] == 90 * 2 ** 2
   and KNOWN['mistake 2'][1]['x'] == R(8 * 20, 14) and KNOWN['rule 10 ex D'][0]['x'] == x10 and KNOWN['practice 12'][0]['x'] == x12 and KNOWN['practice 12 trap'][0]['x'] == x12_trap
   and all(together(e_['a'], e_['b']) == e_['t'] for e_ in KNOWN['rule 9'] + KNOWN['step 9 rule']) and (KNOWN['step 9 rule'][0]['a'], KNOWN['step 9 rule'][0]['b']) == tuple(nums(S[8]['prob'])))

EXPECT = dict(rules=10, starred=6, mistakes=10, keys=('CADBBCBABDAC', 'BDACAA', 'CAB'), skill_typed=27, skill_mc=1)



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
