#!/usr/bin/env python3
"""Recomputes every answer in ACT Math: Probability and Counting.

Usage:
    python3 verify_act_probability_counting.py        (add -v to list every equality that was recomputed)

It imports build_act_probability_counting.py (same folder) and checks:
  1. every formula on the sheet that states an equality between numbers or expressions (rules, worked steps,
     explanations, solutions, common mistakes), with sympy;
  2. every probability, count and expected value that the sheet states, against a value that this script finds on its
     own by listing the outcomes (marbles in a bag, pairs of draws, rolls, seatings, committees) and counting;
  3. every answer key, and every answer choice (four different choices, only one equal to the recomputed answer,
     and each distractor against the mistake the sheet names for it);
  4. every typed answer, through a Python copy of the sheet's grader, as a fraction, a decimal and a percent;
  5. the two-way tables, the probability distributions and the figures (tree diagrams, the Venn diagram, the table of
     sums, the spinner, the board and the inscribed circle) against the numbers in the text;
  6. counts, repeated question data, and wording that must not appear.
Exit status is 1 if any check fails.
"""
import itertools, math, os, random, re, sys
from fractions import Fraction
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, rationalize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_act_probability_counting as B

LETTER_NAMES = 'nprx'                                       # letters that stand for numbers on this sheet
NAME_SIDES = [r'P\(.*\)', r'E', r'P']                       # sides that name a probability or an expected value
NOTATION = [r'P\s*\(']                                      # P(A) inside a formula is notation, not a product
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


# ───────────────────────── 2. counting by listing: the tools ─────────────────────────
def bag(**k):
    return [c for c, n in k.items() for _ in range(n)]


def P_(outcomes, pred):
    """The probability of an event when the listed outcomes are equally likely."""
    outcomes = list(outcomes)
    return F(sum(1 for o in outcomes if pred(o)), len(outcomes))


def draws(items, replace=False):
    """Every ordered pair of draws: with replacement any pair of positions, without replacement two different positions."""
    return [(items[i], items[j]) for i in range(len(items)) for j in range(len(items)) if replace or i != j]


def weighted(*trials):
    """Independent trials, each a list of (value, probability): every combined outcome with its probability."""
    out = [((), F(1))]
    for t in trials:
        out = [(o + (v,), p * F(str(q))) for o, p in out for v, q in t]
    return out


def PW(space, pred):
    return sum(p for o, p in space if pred(o))


def expected(values, probs):
    return sum(F(str(v)) * F(str(p)) for v, p in zip(values, probs))


def parse_table(html):
    rows = re.findall(r'<tr>(.*?)</tr>', html, flags=re.S)
    return [[re.sub(r'<[^>]+>|\$', '', c).strip() for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, flags=re.S)] for r in rows]


def check_two_way(label, html, data, grand):
    """The printed table holds the data, and every total printed with it is the sum of its row or column."""
    t = parse_table(html[html.index('<table'):html.index('</table>') + 8])
    ok('%s table: header row' % label, t[0] == [''] + data['cols'] + ['Total'], t[0])
    ok('%s table: row labels' % label, [r[0] for r in t[1:]] == data['rows'] + ['Total'], [r[0] for r in t[1:]])
    cells = [[int(v) for v in r[1:]] for r in t[1:]]
    ok('%s table: the cells are the data' % label, [r[:2] for r in cells[:2]] == data['cells'], cells)
    ok('%s table: each row total is the sum of its row' % label, all(r[2] == r[0] + r[1] for r in cells), cells)
    ok('%s table: each column total is the sum of its column' % label, all(cells[2][k] == cells[0][k] + cells[1][k] for k in range(3)), cells)
    ok('%s table: the grand total is %d' % (label, grand), cells[2][2] == grand == sum(sum(r) for r in data['cells']), cells[2][2])
    return cells


def check_dist(label, html, data):
    t = parse_table(html[html.index('<table'):html.index('</table>') + 8])
    ok('%s table: values row' % label, t[0] == [data['name']] + [str(v) for v in data['values']], t[0])
    ok('%s table: probability row' % label, t[1] == ['Probability'] + data['probs'], t[1])
    ok('%s table: the probabilities add to 1' % label, sum(F(p) for p in data['probs']) == 1)


DIE = range(1, 7)
DICE2 = list(itertools.product(DIE, repeat=2))
COIN3 = list(itertools.product('HT', repeat=3))
RED5_BLUE3 = bag(red=5, blue=3)
NAMED_VALUES = {}


def named(label, name, *values):
    NAMED_VALUES[(label, name)] = list(values)


def listed_pairs(s):
    """Pairs such as (3, 6) printed in a piece of text."""
    return {(int(a), int(b)) for a, b in re.findall(r'\$\((\d+), (\d+)\)\$', re.sub(r'</?span[^>]*>', '', s))}


def P(name):
    return r'P(\text{%s})' % name


# ───────────────────────── 3. rules page ─────────────────────────
t = example(1, 'A'); marbles = bag(red=5, blue=4, green=3)
named('rule 1 ex A', P('blue'), P_(marbles, lambda o: o == 'blue')); has('rule 1 ex A', t, '$5$ red, $4$ blue and $3$ green', '$%d$ marbles' % len(marbles))
t = example(1, 'B'); primes = [v for v in DIE if sp.isprime(v)]
named('rule 1 ex B', P('prime'), P_(DIE, sp.isprime)); has('rule 1 ex B', t, 'Three faces', '$2$, $3$ and $5$'); ok('rule 1 ex B: the primes on a number cube', primes == [2, 3, 5])
t = example(1, 'C')
named('rule 1 ex C', r'P(\text{greater than } 5)', P_(B.SPIN, lambda v: v > 5)); has('rule 1 ex C', t, '$8$ equal sections', 'Three sections')
ok('rule 1 ex C: three sections of the spinner are greater than 5', sum(v > 5 for v in B.SPIN) == 3 and len(B.SPIN) == 8)
t = example(1, 'D'); nine = {o for o in DICE2 if sum(o) == 9}
named('rule 1 ex D', r'P(\text{sum of } 9)', P_(DICE2, lambda o: sum(o) == 9)); ok('rule 1 ex D: the listed rolls are the ones with a sum of 9', listed_pairs(t) == nine, listed_pairs(t))
has('rule 1 ex D', t, 'Four of the $36$ outcomes'); ok('rule 1 ex D: four rolls', len(nine) == 4 and len(DICE2) == 36)
t = example(1, 'E'); named('rule 1 ex E', P('shaded'), F(20, 10 * 8)); has('rule 1 ex E', t, '$10$ by $8$', 'area $20$')
t = example(2, 'B'); named('rule 2 ex B', P('not green'), P_(marbles, lambda o: o != 'green')); has('rule 2 ex B', t, '$5$ red, $4$ blue and $3$ green', 'the $9$ marbles that are not green')
ok('rule 2 ex B: 9 marbles are not green', sum(o != 'green' for o in marbles) == 9)
t = example(2, 'C'); named('rule 2 ex C', P('yellow'), 1 - F(1, 2) - F(1, 3)); has('rule 2 ex C', t, r'red with probability $\dfrac{1}{2}$', r'blue with probability $\dfrac{1}{3}$')
t = example(2, 'D'); named('rule 2 ex D', P('no heads'), P_(COIN3, lambda o: 'H' not in o)); named('rule 2 ex D', P('at least one head'), P_(COIN3, lambda o: 'H' in o))
has('rule 2 ex D', t, 'tossed $3$ times', 'three tails')
t = example(3, 'A'); named('rule 3 ex A', r'P(\text{heads and a } 6)', P_(itertools.product('HT', DIE), lambda o: o == ('H', 6)))
t = example(3, 'B'); named('rule 3 ex B', P('both red'), P_(draws(RED5_BLUE3, True), lambda o: o == ('red', 'red'))); has('rule 3 ex B', t, '$5$ red and $3$ blue', '<strong>with</strong> replacement')
t = example(3, 'C'); named('rule 3 ex C', P('both red'), P_(draws(RED5_BLUE3), lambda o: o == ('red', 'red'))); has('rule 3 ex C', t, '<strong>without</strong> replacement', '$4$ of the $7$ marbles left are red')
t = example(3, 'D'); named('rule 3 ex D', P('red, then blue'), P_(draws(RED5_BLUE3), lambda o: o == ('red', 'blue')))
t = example(3, 'E'); v = P_(draws(RED5_BLUE3), lambda o: o[0] != o[1]); ok('rule 3 ex E: one marble of each color has probability 15/28', v == F(15, 28), v)
has('rule 3 ex E', t, r'$\dfrac{15}{56} + \dfrac{15}{56} = \dfrac{30}{56} = \dfrac{15}{28}$')
t = example(4, 'A'); named('rule 4 ex A', r'P(2 \text{ or } 5)', P_(DIE, lambda v: v in (2, 5)))
t = example(4, 'B'); ints = range(1, 21)
c2, c5, c10 = sum(v % 2 == 0 for v in ints), sum(v % 5 == 0 for v in ints), [v for v in ints if v % 10 == 0]
ok('rule 4 ex B: 10 multiples of 2, 4 multiples of 5, and 10 and 20 on both lists', (c2, c5, c10) == (10, 4, [10, 20]), (c2, c5, c10))
v = P_(ints, lambda v: v % 2 == 0 or v % 5 == 0); ok('rule 4 ex B: the probability is 3/5', v == F(3, 5), v)
has('rule 4 ex B', t, '$1$ through $20$', '$10$ multiples of $2$ and $4$ multiples of $5$', '$10$ and $20$', '$10 + 4 - 2 = 12$', r'$\dfrac{12}{20} = \dfrac{3}{5}$')
V = B.VENN; union = V['a'] + V['b'] - V['both']
t = example(4, 'C'); named('rule 4 ex C', P('sport or instrument'), F(union, V['total']))
has('rule 4 ex C', t, '$%d$ students' % V['total'], '$%d$ play a sport' % V['a'], '$%d$ play an instrument' % V['b'], '$%d$ do both' % V['both'], '$20 + 15 - 8 = %d$' % union)
t = example(4, 'D'); named('rule 4 ex D', P('neither'), F(V['total'] - union, V['total'])); has('rule 4 ex D', t, '$36 - 27 = %d$' % (V['total'] - union))
has('rule 4 note', t, '$20 - 8 = %d$ students play only a sport' % (V['a'] - V['both']), '$15 - 8 = %d$ play only an instrument' % (V['b'] - V['both']))
t = rule_text(5); bus = check_two_way('rule 5', t, B.BUS, 200)
(jb, jc, jt), (sb, sc_, st_), (tb, tc, tt) = bus
named('rule 5 ex A', P('senior'), F(st_, tt)); has('rule 5 ex A', example(5, 'A'), 'all $%d$' % tt, r'\dfrac{%d}{%d}' % (st_, tt))
named('rule 5 ex B', P('junior who takes the bus'), F(jb, tt)); has('rule 5 ex B', example(5, 'B'), r'\dfrac{%d}{%d}' % (jb, tt))
named('rule 5 ex C', P('bus given junior'), F(jb, jt)); has('rule 5 ex C', example(5, 'C'), 'the $%d$ juniors' % jt, r'\dfrac{%d}{%d}' % (jb, jt))
named('rule 5 ex D', P('junior given bus'), F(jb, tb)); has('rule 5 ex D', example(5, 'D'), 'the $%d$ bus riders' % tb, r'\dfrac{%d}{%d}' % (jb, tb))
has('rule 5 notes', t, 'sorts $%d$ students by grade' % tt, 'Examples C and D use the same cell, $%d$' % jb)
t = example(6, 'A'); ok('rule 6 ex A: 24 outfits', len(list(itertools.product(range(4), range(3), range(2)))) == 24); has('rule 6 ex A', t, '$4$ shirts, $3$ pairs of pants and $2$ pairs of shoes', '$4 \\cdot 3 \\cdot 2 = 24$ outfits')
t = example(6, 'B'); ok('rule 6 ex B: 676,000 codes', 26 ** 2 * 10 ** 3 == 676000); has('rule 6 ex B', t, '$2$ letters followed by $3$ digits', 'repeats are allowed', '= 676{,}000$ codes')
t = example(6, 'C'); ok('rule 6 ex C: 120 arrangements of five books', len(list(itertools.permutations(range(5)))) == 120); has('rule 6 ex C', t, 'Five different books', '= 120$ ways')
t = example(6, 'D'); three = list(itertools.permutations(range(1, 8), 3)); ok('rule 6 ex D: 210 numbers', len(three) == 210); has('rule 6 ex D', t, '$3$-digit number', 'digits $1$ through $7$', 'no digit repeated', '$7 \\cdot 6 \\cdot 5 = 210$')
t = example(6, 'E'); ok('rule 6 ex E: 90 of them are even', sum(o[2] % 2 == 0 for o in three) == 90); has('rule 6 ex E', t, '$2$, $4$ or $6$', '$3 \\cdot 6 \\cdot 5 = 90$')
has('rule 6', rule_text(6), '$10 \\cdot 10 \\cdot 10 \\cdot 10 = 10{,}000$', '$4 + 3 = 7$ choices')
t = example(7, 'A'); ok('rule 7 ex A: 504 ordered choices of 3 from 9', len(list(itertools.permutations(range(9), 3))) == 504); has('rule 7 ex A', t, '$3$ of $9$ runners', '$9 \\cdot 8 \\cdot 7 = 504$')
t = example(7, 'B'); ok('rule 7 ex B: 84 committees of 3 from 9', len(list(itertools.combinations(range(9), 3))) == 84); has('rule 7 ex B', t, 'committee of $3$ is chosen from $9$', r'$\dfrac{504}{6} = 84$ committees')
t = example(7, 'C'); ok('rule 7 ex C: 15 pairs of toppings from 6', len(list(itertools.combinations(range(6), 2))) == 15); has('rule 7 ex C', t, '$2$ toppings from $6$', '= 15$ ways')
t = example(7, 'D'); ok('rule 7 ex D: 132 ordered pairs and 66 pairs from 12', (len(list(itertools.permutations(range(12), 2))), len(list(itertools.combinations(range(12), 2)))) == (132, 66))
has('rule 7 ex D', t, 'club of $12$ members', '$12 \\cdot 11 = 132$ ways', r'$\dfrac{132}{2} = 66$ ways')
t = example(7, 'E'); group = bag(junior=4, senior=5); pairs_ = list(itertools.combinations(range(9), 2))
ok('rule 7 ex E: 36 pairs, 10 pairs of seniors', (len(pairs_), sum(group[a] == group[b] == 'senior' for a, b in pairs_)) == (36, 10))
named('rule 7 ex E', P('both seniors'), P_(pairs_, lambda o: group[o[0]] == group[o[1]] == 'senior'))
ok('rule 7 ex E: Rule 3 gives the same value', P_(draws(group), lambda o: o == ('senior', 'senior')) == F(5, 18))
has('rule 7 ex E', t, '$4$ juniors and $5$ seniors', r'$\dfrac{9 \cdot 8}{2} = 36$', r'$\dfrac{5 \cdot 4}{2} = 10$', r'$\dfrac{5}{9} \cdot \dfrac{4}{8} = \dfrac{20}{72} = \dfrac{5}{18}$')
t = rule_text(8); check_dist('rule 8', t, B.POINTS)
named('rule 8 ex A', 'E', expected(B.POINTS['values'], B.POINTS['probs'])); has('rule 8 ex A', example(8, 'A'), '$E = 0(0.4) + 1(0.3)$ ${} + 2(0.2) + 5(0.1)$', '= 1.2$ points')
named('rule 8 ex B', 'E', expected(DIE, [F(1, 6)] * 6))
t = example(8, 'C'); ok('rule 8 ex C: the expected prize is 0.75 and the expected net gain is -1.25', expected([150, 0], [F(1, 200), F(199, 200)]) == F(3, 4) and F(3, 4) - 2 == F(-5, 4))
has('rule 8 ex C', t, '$200$ tickets', r'$\$150$ prize', r'costs $\$2$', '$0.75 - 2 = -1.25$')
t = example(8, 'D'); p_last = 1 - F('0.5') - F('0.3'); named('rule 8 ex D', 'E', expected([10, 20, 30], [F('0.5'), F('0.3'), p_last])); ok('rule 8 ex D: p is 0.2', p_last == F(1, 5))
has('rule 8 ex D', t, '$10$, $20$ and $30$', '$0.5$, $0.3$ and $p$')
# common mistakes
named('mistake 1', P('red'), P_(RED5_BLUE3, lambda o: o == 'red')); has('mistake 1', mistake_text(1), r'not $\dfrac{5}{3}$')
shots = weighted([(1, '0.4'), (0, '0.6')], [(1, '0.4'), (0, '0.6')])
named('mistake 2', P('at least one goes in'), PW(shots, lambda o: sum(o) >= 1)); ok('mistake 2: 0.84 is the probability that at least one shot misses', PW(shots, lambda o: sum(o) <= 1) == F('0.84'))
has('mistake 2', mistake_text(2), '= 1 - (0.6)(0.6) = 0.64$', '$1 - (0.4)(0.4) = 0.84$', 'at least one shot misses')
has('mistake 3', mistake_text(3), r'$\dfrac{5}{8} \cdot \dfrac{4}{7}$, not $\dfrac{5}{8} \cdot \dfrac{5}{8}$', '$5$ red and $3$ blue')
named('mistake 4', r'P(\text{heads and a } 6)', F(1, 12)); has('mistake 4', mistake_text(4), r'not $\dfrac{1}{2} + \dfrac{1}{6} = \dfrac{2}{3}$')
has('mistake 5', mistake_text(5), '$10 + 4 - 2 = 12$, not $14$')
has('mistake 6', mistake_text(6), r'$\dfrac{%d}{%d}$, not $\dfrac{%d}{%d}$' % (jb, jt, jb, tt), 'the $%d$ juniors' % jt)
has('mistake 7', mistake_text(7), '$84$ ways, not $504$', '$3! = 6$')
has('mistake 8', mistake_text(8), 'expected value is $1.2$', r'$\dfrac{0 + 1 + 2 + 5}{4} = 2$', 'value $5$ has probability $0.1$', 'value $0$, which has probability $0.4$')
ok('mistake 8: the plain average of the values is 2', F(sum(B.POINTS['values']), 4) == 2 and B.POINTS['probs'][0] == '0.4' and B.POINTS['probs'][3] == '0.1')
ok('rules intro: the share of the test matches the published range', '$12$ to $15$ percent' in RU)

# ───────────────────────── 4. worked steps ─────────────────────────
s = S[0]; eight = {o for o in DICE2 if sum(o) == 8}
named('step 1 sol', r'P(\text{sum of } 8)', P_(DICE2, lambda o: sum(o) == 8)); named('step 1 sol', r'P(\text{sum of at least } 10)', P_(DICE2, lambda o: sum(o) >= 10))
ok('step 1: the listed rolls are the ones with a sum of 8', listed_pairs(s['sol']) == eight and len(eight) == 5, listed_pairs(s['sol']))
ok('step 1: sums of 10, 11 and 12 happen 3, 2 and 1 ways', [sum(sum(o) == v for o in DICE2) for v in (10, 11, 12)] == [3, 2, 1])
has('step 1', s['sol'], 'which is $5$ outcomes', '$3 + 2 + 1 = 6$ outcomes'); has('step 1 note', s['trap'], '$11$ possible sums', r'$\dfrac{1}{11}$', '$5$ ways', 'only $1$ way')
ok('step 1 note: 11 different sums', len({sum(o) for o in DICE2}) == 11)
jar = bag(red=6, blue=9, green=5); typed('step 1 quick check', s['micro']['accept'], P_(jar, lambda o: o == 'green'), ['5/20', '.25', '25 %'], ['5/15', '0.2', '4', '25'])
has('step 1 quick check', s['micro']['q'] + s['micro']['exp'], '$6$ red, $9$ blue and $5$ green', '$6 + 9 + 5 = 20$')
s = S[1]; tries = weighted(*[[(1, '0.4'), (0, '0.6')]] * 3)
named('step 2 sol', P('clear'), F('0.4')); named('step 2 sol', P('at least one clear'), PW(tries, lambda o: sum(o) >= 1))
has('step 2', s['prob'] + s['sol'], 'clears it is $0.4$', 'plays the level $3$ times', '$(0.6)(0.6)(0.6) = 0.216$', '= 1 - 0.216 = 0.784$'); has('step 2 note', s['trap'], '$0.4$ by $3$ to get $1.2$')
typed('step 2 quick check', s['micro']['accept'], 1 - F('0.12'), ['.88', '88 %', '44/50'], ['0.12', '88', '0.8']); has('step 2 quick check', s['micro']['q'], 'late is $0.12$')
s = S[2]; socks = bag(black=6, white=3); d2 = draws(socks)
bb, ww = P_(d2, lambda o: o == ('black', 'black')), P_(d2, lambda o: o == ('white', 'white'))
ok('step 3: both black 5/12, both white 1/12, a match 1/2', (bb, ww, P_(d2, lambda o: o[0] == o[1])) == (F(5, 12), F(1, 12), F(1, 2)), (bb, ww))
has('step 3', s['prob'] + s['sol'], '$6$ black socks and $3$ white socks', 'without replacement', r'$\dfrac{6}{9} \cdot \dfrac{5}{8} = \dfrac{30}{72} = \dfrac{5}{12}$', r'$\dfrac{3}{9} \cdot \dfrac{2}{8} = \dfrac{6}{72} = \dfrac{1}{12}$',
    r'$\dfrac{5}{12} + \dfrac{1}{12} = \dfrac{6}{12} = \dfrac{1}{2}$')
has('step 3 note', s['trap'], r'$\dfrac{6}{9} \cdot \dfrac{6}{9}$', '$5$ black socks and $8$ socks in all')
typed('step 3 quick check', s['micro']['accept'], P_(draws(bag(red=3, blue=2)), lambda o: o == ('red', 'red')), ['6/20', '.3', '30 %'], ['9/25', '0.36', '3/5', '30'])
has('step 3 quick check', s['micro']['q'], '$3$ red and $2$ blue', 'without replacement')
s = S[3]; cards = range(1, 41); m4, m6, m12 = [v for v in cards if v % 4 == 0], [v for v in cards if v % 6 == 0], [v for v in cards if v % 12 == 0]
named('step 4 sol', r'P(\text{multiple of } 4 \text{ or } 6)', P_(cards, lambda v: v % 4 == 0 or v % 6 == 0))
ok('step 4: 10 multiples of 4, 6 multiples of 6, 3 on both lists, and neither has probability 27/40', (len(m4), m6, m12) == (10, [6, 12, 18, 24, 30, 36], [12, 24, 36]) and P_(cards, lambda v: v % 4 and v % 6) == F(27, 40))
has('step 4', s['prob'] + s['sol'], '$1$ through $40$', 'which is $10$ numbers', '$6$, $12$, $18$, $24$, $30$ and $36$, which is $6$ numbers', '$12$, $24$ and $36$, which is $3$ numbers', '$10 + 6 - 3 = 13$', r'$1 - \dfrac{13}{40} = \dfrac{27}{40}$')
has('step 4 note', s['trap'], '$10 + 6 = 16$', '$12$, $24$ and $36$')
named('step 4 quick check', 'P(A)', F('0.5')); named('step 4 quick check', 'P(B)', F('0.3')); named('step 4 quick check', r'P(A \text{ and } B)', F('0.1'))
typed('step 4 quick check', s['micro']['accept'], F('0.5') + F('0.3') - F('0.1'), ['.7', '0.70', '70 %', '14/20'], ['0.8', '0.9', '70', '0.15'])
s = S[4]; rd = check_two_way('step 5', s['prob'], B.READERS, 150)
(up, ue, ut), (op, oe, ot), (tp, te, tt5) = rd
ok('step 5: 12/25 of all readers prefer e-books, 3/4 of the readers under 30, and 21/26 of the paper readers are 30 or over', (F(te, tt5), F(ue, ut), F(op, tp)) == (F(12, 25), F(3, 4), F(21, 26)))
has('step 5', s['prob'] + s['sol'], 'survey of $%d$ readers' % tt5, r'$\dfrac{%d}{%d} = \dfrac{12}{25}$' % (te, tt5), r'the $%d$ readers under $30$, and $%d$ of them' % (ut, ue), r'$\dfrac{%d}{%d} = \dfrac{3}{4}$' % (ue, ut),
    r'the $%d$ readers who prefer paper books, and $%d$ of them' % (tp, op), r'$\dfrac{%d}{%d} = \dfrac{21}{26}$' % (op, tp))
typed('step 5 quick check', s['micro']['accept'], F(ue, te), ['45/72', '.625', '62.5 %'], ['45/60', '0.75', '45/150', '0.3', '62.5'])
has('step 5 quick check', s['micro']['exp'], 'the $%d$ readers who prefer e-books, and $%d$ of them' % (te, ue), r'$\dfrac{%d}{%d} = \dfrac{5}{8}$' % (ue, te))
s = S[5]; codes = list(itertools.product('ABCDE', range(10), range(10)))
ok('step 6: 500 codes, 450 with different digits, and 1/10 with the same digit', (len(codes), sum(o[1] != o[2] for o in codes), P_(codes, lambda o: o[1] == o[2])) == (500, 450, F(1, 10)))
has('step 6', s['prob'] + s['sol'], 'letters A through E', 'two digits from $0$ through $9$', '$5 \\cdot 10 \\cdot 10 = 500$', '$5 \\cdot 10 \\cdot 9 = 450$', '$500 - 450 = 50$', r'$\dfrac{50}{500} = \dfrac{1}{10}$')
has('step 6 note', s['trap'], '$5 + 10 + 10 = 25$')
typed('step 6 quick check', s['micro']['accept'], len(list(itertools.product(range(5), range(4), range(3)))), ['60.0'], ['12', '20', '6']); has('step 6 quick check', s['micro']['q'], '$5$ sandwiches, $4$ sides and $3$ drinks')
s = S[6]
ok('step 7: 990 ordered choices and 165 committees from 11 members', (len(list(itertools.permutations(range(11), 3))), len(list(itertools.combinations(range(11), 3)))) == (990, 165))
has('step 7', s['prob'] + s['sol'], '$11$ members', '$11 \\cdot 10 \\cdot 9 = 990$', '$3! = 6$', r'$\dfrac{990}{6} = 165$'); has('step 7 note', s['trap'], '$990$', '$6$ times')
typed('step 7 quick check', s['micro']['accept'], len(list(itertools.combinations(range(7), 2))), ['21.0'], ['42', '14', '49']); has('step 7 quick check', s['micro']['q'], '$2$ books from $7$')
s = S[7]; pay = expected([0, 2, 6], ['0.5', '0.3', '0.2'])
named('step 8 sol', 'E', pay); ok('step 8: expected payout 1.8 and expected net gain -0.2', pay == F('1.8') and pay - 2 == F('-0.2') and F('0.5') + F('0.3') + F('0.2') == 1)
has('step 8', s['prob'] + s['sol'], r'costs $\$2$', r'$\$0$ with probability $0.5$', r'$\$2$ with probability $0.3$', r'$\$6$ with probability $0.2$', '$1.8 - 2 = -0.2$', r'loses $\$0.20$ per game')
approx('step 8 note: the plain average', F(0 + 2 + 6, 3), '2.67', 2, s['trap']); has('step 8 note', s['trap'], r'$\dfrac{0 + 2 + 6}{3}$')
typed('step 8 quick check', s['micro']['accept'], expected([10, 4], ['0.3', '0.7']), ['5.80', '58/10'], ['7', '14', '5.5']); has('step 8 quick check', s['micro']['q'], '$10$ points with probability $0.3$', '$4$ points with probability $0.7$')

# ───────────────────────── 5. Skill Practice ─────────────────────────
def fq(si, ii):
    return FL[si]['items'][ii]


it = fq(0, 0); typed('skill A1', it['accept'], P_(bag(red=8, yellow=7, purple=5), lambda o: o == 'yellow'), ['.35', '35 %', '14/40'], ['7/13', '0.65', '35']); has('skill A1', it['q'], '$8$ red, $7$ yellow and $5$ purple')
it = fq(0, 1); typed('skill A2', it['accept'], P_(DIE, lambda v: v < 3), ['2/6', '0.3333', '33.3 %'], ['1/2', '0.5', '0.3', '3/6']); has('skill A2', it['q'], r'less than } 3')
it = fq(0, 2); typed('skill A3', it['accept'], 1 - F('0.36'), ['.64', '64 %', '32/50'], ['0.36', '64', '0.6']); has('skill A3', it['q'], 'snow tomorrow is $0.36$')
it = fq(0, 3); twelve = range(1, 13); typed('skill A4', it['accept'], P_(twelve, sp.isprime), ['10/24', '0.4167', '41.7 %'], ['6/12', '0.5', '1/2', '0.4', '4/12'])
ok('skill A4: the primes from 1 through 12', [v for v in twelve if sp.isprime(v)] == [2, 3, 5, 7, 11]); has('skill A4', it['q'] + it['exp'], '$12$ equal sections', '$2$, $3$, $5$, $7$ and $11$, which is $5$ sections')
it = fq(1, 0); typed('skill B1', it['accept'], P_(itertools.product('HT', DIE), lambda o: o[0] == 'T' and o[1] > 4), ['2/12', '0.167', '16.7 %'], ['1/3', '1/12', '0.5', '5/6']); has('skill B1', it['q'], r'tails and a number greater than } 4')
tiles = bag(green=4, orange=6)
it = fq(1, 1); typed('skill B2', it['accept'], P_(draws(tiles, True), lambda o: o == ('green', 'green')), ['16/100', '.16', '16 %'], ['12/90', '2/15', '0.4', '0.13']); has('skill B2', it['q'], '$4$ green and $6$ orange', 'with replacement')
it = fq(1, 2); typed('skill B3', it['accept'], P_(draws(tiles), lambda o: o == ('orange', 'orange')), ['30/90', '0.3333', '33 %'], ['36/100', '0.36', '9/25', '0.6']); has('skill B3', it['q'], '$4$ green and $6$ orange', 'without replacement')
it = fq(1, 3); named('skill B4', 'P(A)', F('0.4')); named('skill B4', 'P(B)', F('0.25')); typed('skill B4', it['accept'], F('0.4') + F('0.25'), ['.65', '65 %'], ['0.1', '0.55', '65']); has('skill B4', it['q'], 'cannot happen together')
it = fq(2, 0); typed('skill C1', it['accept'], 14 + 12 - 6, ['20.0'], ['26', '32', '19']); has('skill C1', it['q'], '$25$ students', '$14$ take art', '$12$ take music', '$6$ take both')
it = fq(2, 1); typed('skill C2', it['accept'], F(25 - 20, 25), ['5/25', '.2', '20 %'], ['4/5', '0.8', '20', '5']); has('skill C2', it['q'], '$25$ students', '$20$ of them take art or music')
it = fq(2, 2); typed('skill C3', it['accept'], F(10, 25), ['10/25', '.4', '40 %'], ['10/40', '1/4', '0.25', '25/40']); has('skill C3', it['q'], '$40$ students', 'Of the $25$ seniors', '$10$ play chess', 'A senior from the club')
it = fq(2, 3); typed('skill C4', it['accept'], F(12, 80), ['12/80', '.15', '15 %'], ['12/32', '3/8', '0.375', '32/80']); has('skill C4', it['q'], '$80$ cars', 'Of the $32$ red cars, $12$ are electric', 'from the lot')
it = fq(3, 0); typed('skill D1', it['accept'], len(list(itertools.product(range(7), range(4)))), ['28.0'], ['11', '21', '24']); has('skill D1', it['q'], '$7$ flavors', '$4$ toppings')
it = fq(3, 1); typed('skill D2', it['accept'], F(math.factorial(6), math.factorial(4)), ['30.0'], ['1.5', '2', '720', '24'])
it = fq(3, 2); typed('skill D3', it['accept'], len(list(itertools.permutations('ABCD'))), ['24.0'], ['16', '10', '4', '256']); has('skill D3', it['q'], 'A, B, C and D')
it = fq(3, 3); typed('skill D4', it['accept'], len(list(itertools.permutations('ABCDEF', 3))), ['120.0'], ['216', '20', '18']); has('skill D4', it['q'], '$3$-letter code', 'A through F', 'no letter is repeated')
it = fq(4, 0); ok('skill E1: the keyed situation is the code, the only one where order matters', it['mc'] and it['correct'] == 2 and 'code' in it['opts'][2] and not any('code' in o for k, o in enumerate(it['opts']) if k != 2) and len(set(it['opts'])) == 4)
it = fq(4, 1); typed('skill E2', it['accept'], len(list(itertools.combinations(range(6), 3))), ['20.0'], ['120', '18', '40']); has('skill E2', it['q'], '$3$-person teams', '$6$ players')
it = fq(4, 2); typed('skill E3', it['accept'], len(list(itertools.permutations(range(9), 2))), ['72.0'], ['36', '81', '17']); has('skill E3', it['q'], 'first prize and a second prize', '$9$ contestants')
it = fq(4, 3); typed('skill E4', it['accept'], expected([2, 4, 10], ['0.5', '0.25', '0.25']), ['4.50', '9/2'], ['5.33', '16/3', '5', '16']); has('skill E4', it['q'], '$2$, $4$ and $10$', '$0.5$, $0.25$ and $0.25$')

# ───────────────────────── 6. practice set ─────────────────────────
q = G[0]; bag1 = bag(red=9, white=6, blue=5)
mc('practice 1', q['options'], q['correct'], P_(bag1, lambda o: o != 'white'), others={'A': P_(bag1, lambda o: o == 'white'), 'B': F(6, 14), 'C': P_(bag1, lambda o: o == 'red')})
has('practice 1', q['stem'] + q['sol'], '$9$ red marbles, $6$ white marbles and $5$ blue marbles', 'NOT white', '$9 + 6 + 5 = 20$', '$20 - 6 = 14$')
q = G[1]; bd = B.BOARD
mc('practice 2', q['options'], q['correct'], F(bd['side'] ** 2, bd['w'] * bd['h']), others={'C': F(bd['side'], bd['w']), 'D': F(bd['side'], bd['h']), 'A': F(bd['side'], bd['w'] * bd['h'])})
has('practice 2', q['stem'] + q['sol'], '$%d$ inches long and $%d$ inches wide' % (bd['w'], bd['h']), 'sides of $%d$ inches' % bd['side'], '$12 \\cdot 10 = 120$', '$6 \\cdot 6 = 36$'); has('practice 2 note', q['trap'], r'$\dfrac{6}{12}$ and $\dfrac{6}{10}$')
q = G[2]; parts = weighted([(1, '0.3'), (0, '0.7')], [(1, '0.3'), (0, '0.7')])
mc('practice 3', q['options'], q['correct'], PW(parts, lambda o: sum(o) >= 1), others={'D': F('0.3') + F('0.3'), 'B': PW(parts, lambda o: sum(o) == 0), 'A': PW(parts, lambda o: sum(o) == 2)})
has('practice 3', q['stem'] + q['sol'], 'fails during a test is $0.3$', '$2$ parts are tested', 'at least one', '$(0.7)(0.7) = 0.49$', '$1 - 0.49 = 0.51$')
q = G[3]; names = bag(junior=7, senior=5)
mc('practice 4', q['options'], q['correct'], P_(draws(names), lambda o: o == ('senior', 'senior')),
   others={'B': P_(draws(names, True), lambda o: o == ('senior', 'senior')), 'C': F(5, 12) * F(5, 11), 'D': P_(names, lambda o: o == 'senior')})
has('practice 4', q['stem'] + q['sol'], '$12$ name cards', '$7$ for juniors and $5$ for seniors', 'without replacement', r'$\dfrac{5}{12} \cdot \dfrac{4}{11} = \dfrac{20}{132} = \dfrac{5}{33}$')
q = G[4]
mc('practice 5', q['options'], q['correct'], F(36 + 27 - 15, 60), others={'A': F(60 - (36 + 27 - 15), 60), 'B': F(15, 60), 'C': F(36, 60)})
has('practice 5', q['stem'] + q['sol'], '$60$ members', '$36$ own a tent', '$27$ own a kayak', '$15$ own both', '$36 + 27 - 15 = 48$', r'$\dfrac{48}{60} = \dfrac{4}{5}$'); has('practice 5 note', q['trap'], '$36 + 27$ gives $63$')
q = G[5]; jobs = check_two_way('practice 6', q['stem'], B.JOBS, 80)
(g11j, g11n, g11t), (g12j, g12n, g12t), (tj, tn, tt6) = jobs
mc('practice 6', q['options'], q['correct'], F(g11j, g11t), others={'A': F(g11j, tt6), 'D': F(g11j, tj), 'C': F(tj, tt6)})
has('practice 6', q['stem'] + q['sol'], 'sorts $%d$ students' % tt6, 'student in grade 11 is chosen', 'the $%d$ students in that row' % g11t, r'$\dfrac{%d}{%d} = \dfrac{4}{15}$' % (g11j, g11t))
has('practice 6 note', q['trap'], r'$\dfrac{%d}{%d}$' % (g11j, tt6), 'the $%d$ students with a job' % tj, r'$\dfrac{%d}{%d}$' % (tj, tt6))
q = G[6]; four = list(itertools.permutations(range(1, 7), 4))
mc('practice 7', q['options'], q['correct'], sum(o[0] % 2 == 0 for o in four), others={'D': len(four), 'A': 5 * 4 * 3, 'B': 3 * 6 * 5})
has('practice 7', q['stem'] + q['sol'], '$4$-digit code', 'digits $1$ through $6$', 'No digit is used more than once', 'first digit must be even', '$3 \\cdot 5 \\cdot 4 \\cdot 3 = 180$')
q = G[7]; xs = [v for v in range(0, 200) if F(8 + v, 20 + v) == F(3, 5)]
ok('practice 8: adding 10 red marbles is the only count that gives 3/5', xs == [10], xs)
mc('practice 8', q['options'], q['correct'], xs[0], others={'A': F(3, 5) * 20 - 8, 'D': 8 + xs[0], 'C': 12})
has('practice 8', q['stem'] + q['sol'], '$8$ red marbles and $12$ blue marbles', r'is $\dfrac{3}{5}$', r'$\dfrac{18}{30} = \dfrac{3}{5}$')
q = G[8]
mc('practice 9', q['options'], q['correct'], len(list(itertools.combinations(range(7), 4))), others={'C': len(list(itertools.permutations(range(7), 4))), 'B': F(840, 4), 'D': 7 ** 4})
has('practice 9', q['stem'] + q['sol'], '$4$ of the $7$ players', 'same role', '$7 \\cdot 6 \\cdot 5 \\cdot 4 = 840$', r'$\dfrac{840}{24} = 35$', r'$\dfrac{7 \cdot 6 \cdot 5}{3!} = 35$')
q = G[9]; check_dist('practice 10', q['stem'], B.GOALS); gl = B.GOALS
mc('practice 10', q['options'], q['correct'], expected(gl['values'], gl['probs']), others={'D': F(sum(gl['values']), 4), 'B': gl['values'][gl['probs'].index(max(gl['probs']))], 'A': F(max(gl['probs']))})
has('practice 10', q['sol'], '$0$, $1$, $2$ and $3$ with probabilities $0.2$, $0.4$, $0.3$ and $0.1$', '$0 + 0.4 + 0.6 + 0.3 = 1.3$')

# ───────────────────────── 7. challenge set ─────────────────────────
q = C[0]; chips = bag(red=5, blue=4)
mc('challenge 1', q['options'], q['correct'], P_(draws(chips), lambda o: o[0] != o[1]),
   others={'B': P_(draws(chips), lambda o: o == ('red', 'blue')), 'A': P_(draws(chips, True), lambda o: o == ('red', 'blue')), 'C': P_(draws(chips, True), lambda o: o[0] != o[1])})
ok('challenge 1: the same color has probability 32/72', P_(draws(chips), lambda o: o[0] == o[1]) == F(32, 72))
has('challenge 1', q['stem'] + q['sol'], '$5$ red chips and $4$ blue chips', 'without replacement', 'different colors', r'$\dfrac{20}{72} + \dfrac{20}{72} = \dfrac{40}{72} = \dfrac{5}{9}$', r'$1 - \dfrac{32}{72} = \dfrac{40}{72}$')
q = C[1]; school = [('9', k < 30) for k in range(100)] + [('10', k < 60) for k in range(100)]
lockers = [o for o in school if o[1]]
mc('challenge 2', q['options'], q['correct'], P_(lockers, lambda o: o[0] == '9'), others={'B': F(30, 100), 'A': P_(school, lambda o: o == ('9', True)), 'D': P_(school, lambda o: o[1])})
has('challenge 2', q['stem'] + q['sol'], 'survey of $200$ students', 'half are in grade 9 and half are in grade 10', r'grade 9 students, $30\%$ have a locker', r'grade 10 students, $60\%$ have a locker',
    '$30 + 60 = 90$', r'$\dfrac{30}{90} = \dfrac{1}{3}$'); has('challenge 2 note', q['trap'], r'$\dfrac{90}{200}$')
q = C[2]; side = B.SQUARE; inside = sp.pi * R(side, 2) ** 2 / side ** 2
mc('challenge 3', q['options'], q['correct'], 1 - inside, others={'D': inside, 'B': sp.pi * side / side ** 2, 'C': 1 - sp.pi * side / side ** 2})
has('challenge 3', q['stem'] + q['sol'], 'sides of length $%d$' % side, 'NOT inside the circle', 'diameter $8$ and radius $4$', '$8^2 = 64$', r'$\pi(4)^2 = 16\pi$'); has('challenge 3 note', q['trap'], r'circumference, $8\pi$', r'area, $16\pi$')
approx('challenge 3: inside the circle', inside, '0.785', 3, q['sol']); approx('challenge 3: not inside the circle', 1 - inside, '0.215', 3, q['sol'])
q = C[3]; rows = list(itertools.permutations('ABxyz')); apart = sum(abs(o.index('A') - o.index('B')) != 1 for o in rows)
mc('challenge 4', q['options'], q['correct'], apart, others={'A': len(rows) - apart, 'D': 120 - 24, 'B': F(120, 2)})
has('challenge 4', q['stem'] + q['sol'], 'three other friends', 'row of $5$ seats', 'NOT next to each other', '$5! = 120$', '$4! = 24$', '$24 \\cdot 2 = 48$', '$120 - 48 = 72$')
q = C[4]; people = bag(teacher=4, student=6); comms = list(itertools.combinations(range(10), 3))
two_t = sum(sum(people[k] == 'teacher' for k in o) == 2 for o in comms)
mc('challenge 5', q['options'], q['correct'], F(two_t, len(comms)), others={'A': F(6, len(comms)), 'C': F(4, 10), 'D': F(6, 10)})
ok('challenge 5: 120 committees, 36 with exactly two teachers', (len(comms), two_t) == (120, 36))
has('challenge 5', q['stem'] + q['sol'], 'committee of $3$', '$4$ teachers and $6$ students', 'exactly $2$ teachers', r'$\dfrac{10 \cdot 9 \cdot 8}{3!} = \dfrac{720}{6} = 120$', r'$\dfrac{4 \cdot 3}{2} = 6$', '$6 \\cdot 6 = 36$', r'$\dfrac{36}{120} = \dfrac{3}{10}$')
q = C[5]; X_ = LETTERS['x']; gain = sum(R(1, 6) * (12 if v == 6 else 3 if v in (4, 5) else -X_) for v in DIE)
sol_x = sp.solve(gain, X_)
ok('challenge 6: the expected value is 3 - x/2, which is 0 only for x = 6', sp.simplify(gain - (3 - X_ / 2)) == 0 and sol_x == [6], (gain, sol_x))
named('challenge 6', 'E', gain, gain)
mc('challenge 6', q['options'], q['correct'], sol_x[0], others={'A': 3, 'D': 12 + 3, 'C': 12})
has('challenge 6', q['stem'] + q['sol'], r'wins $\$12$ for a $6$', r'wins $\$3$ for a $4$ or a $5$', 'loses $x$ dollars for any other roll', r'$E = 12 \cdot \dfrac{1}{6} + 3 \cdot \dfrac{2}{6} - x \cdot \dfrac{3}{6}$')

# ───────────────────────── 8. exit ticket ─────────────────────────
q = E[0]; pens = bag(blue=7, black=8, red=5)
mc('exit 1', q['opts'], q['correct'], P_(pens, lambda o: o != 'black'), others={'A': P_(pens, lambda o: o == 'black')}); has('exit 1', q['q'] + q['exp'], '$7$ blue pens, $8$ black pens and $5$ red pens', 'NOT black', '$20 - 8 = 12$')
q = E[1]; tl = bag(red=3, green=7)
mc('exit 2', q['opts'], q['correct'], P_(draws(tl), lambda o: o == ('green', 'green')), others={'B': P_(draws(tl, True), lambda o: o == ('green', 'green')), 'D': P_(tl, lambda o: o == 'green')})
has('exit 2', q['q'] + q['exp'], '$3$ red tiles and $7$ green tiles', 'without replacement', r'$\dfrac{7}{10} \cdot \dfrac{6}{9} = \dfrac{42}{90} = \dfrac{7}{15}$')
q = E[2]
mc('exit 3', q['opts'], q['correct'], len(list(itertools.product(*[range(2)] * 3 + [range(4)] * 2))), others={'A': 2 + 2 + 2 + 4 + 4})
has('exit 3', q['q'] + q['exp'], '$3$ true-false questions', '$2$ multiple-choice questions with $4$ choices each', '$2 \\cdot 2 \\cdot 2 \\cdot 4 \\cdot 4 = 128$', '$2 + 2 + 2 + 4 + 4$')

# ───────────────────────── 9. equations, formulas left to reading, named values ─────────────────────────
KNOWN = {
    'rule 8 ex D': [{'p': R(1, 5)}],
    'practice 8': [{'x': 10}],
    'challenge 6': [{'x': 6}],
}
EXPECTED_LEFT = []
W_ = r'P(\text{event}) = \dfrac{\text{outcomes you want}}{\text{possible outcomes}}'
EXPECTED_SKIPPED = [
    ('rule 1', W_), ('rule 1', r'P = \dfrac{\text{area you want}}{\text{total area}}'),
    ('rule 2', r'P(\text{not } A) = 1 - P(A)'), ('rule 2', r'P(\text{at least one}) = 1 - P(\text{none})'),
    ('rule 3', r'P(A \text{ and } B) = P(A) \cdot P(B)'), ('rule 3', r'P(A \text{ and } B) = P(A) \cdot P(B \text{ given } A)'),
    ('rule 4', r'P(A \text{ or } B) = P(A) + P(B)'), ('rule 4', r'P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)'), ('rule 4', r'P(\text{neither}) = 1 - P(A \text{ or } B)'),
    ('rule 5', r'P(A \text{ given } B) = \dfrac{\text{number in both}}{\text{number in } B}'),
    ('rule 6', r'n! = n(n - 1)(n - 2) \cdots 1'), ('rule 8', r'E = x_1p_1 + x_2p_2 + \cdots + x_np_n'),
    ('step 1 rule', r'P = \dfrac{\text{outcomes you want}}{\text{possible outcomes}}'),
    ('step 2 rule', r'P(\text{not } A) = 1 - P(A)'), ('step 2 rule', r'P(\text{at least one}) = 1 - P(\text{none})'),
    ('step 3 rule', r'P(A \text{ and } B) = P(A) \cdot P(B \text{ given } A)'),
    ('step 4 rule', r'P(A \text{ or } B) = P(A) + P(B) - P(A \text{ and } B)'),
    ('step 5 rule', r'P(A \text{ given } B) = \dfrac{\text{number in both}}{\text{number in } B}'),
    ('step 8 rule', r'E = x_1p_1 + x_2p_2 + \cdots + x_np_n'),
]
settle_equations(KNOWN, EXPECTED_LEFT, EXPECTED_SKIPPED, NAMED_VALUES)
# the formulas on each step card are the ones in the rule's own formula box
RULE_FORMULAS = formulas(joined(re.sub(r'</?span[^>]*>', '', RU)))
for k, s in enumerate(S, 1):
    for f_ in formulas(joined(s['rule'])):
        if '=' in f_ and (('step %d rule' % k, f_) in EXPECTED_SKIPPED):
            ok('step %d: the formula on the card is on the rules page: %s' % (k, f_[:50]), f_ in RULE_FORMULAS or f_.replace('P = ', r'P(\text{event}) = ') in RULE_FORMULAS)

# ───────────────────────── 10. figures ─────────────────────────
f = FG['r_spin']; labs = [t_['t'] for t_ in f['texts']]
ok('spinner: 8 sections numbered 1 through 8, with 8 spokes and one needle', labs == [str(v) for v in B.SPIN] and B.SPIN == list(range(1, 9)) and sum(g['cls'] == 'thin' for g in f['segs']) == 8 and sum(g['cls'] == 'ln2' for g in f['segs']) == 1)
ang = [math.degrees(math.atan2(g['b'][1], g['b'][0])) % 360 for g in f['segs'] if g['cls'] == 'thin']
ok('spinner: the spokes are 45 degrees apart, so the sections are equal', sorted(round(a) for a in ang) == [0, 45, 90, 135, 180, 225, 270, 315], sorted(ang))
ok('spinner: each number sits in the middle of its own section, clockwise from the top', all(min(d_ % 360, -d_ % 360) < 0.6 for d_ in [math.degrees(math.atan2(t_['at'][1], t_['at'][0])) - (90 - 45 * (k + 0.5)) for k, t_ in enumerate(f['texts'])]))
check_geo_figure('r_spin', f); check_lines_clear_of_text('r_spin', f)
for name, kinds, counts in (('r_tree', ('R', 'B'), (5, 3)), ('s3', ('B', 'W'), (6, 3))):
    f = FG[name]; items = [kinds[0]] * counts[0] + [kinds[1]] * counts[1]; n_ = len(items); d2 = draws(items)
    texts_ = [t_['t'] for t_ in f['texts']]
    want_first = ['%d/%d' % (counts[k], n_) for k in (0, 1)]
    ok('%s: first branches are %s' % (name, want_first), texts_[0] == want_first[0] and texts_[2] == want_first[1] and texts_[1] == kinds[0] and texts_[3] == kinds[1], texts_[:4])
    path_texts = [t_ for t_ in texts_ if '=' in t_]
    ok('%s: four paths' % name, len(path_texts) == 4 and len(B.TREES[name]) == 4)
    total = F(0)
    for (first, second, num_, den_), line in zip(B.TREES[name], path_texts):
        a, b, c, d, e, g = [int(v) for v in re.fullmatch(r'(\d+)/(\d+) · (\d+)/(\d+) = (\d+)/(\d+)', line).groups()]
        real = P_(d2, lambda o: o == (first, second))
        left_ = counts[kinds.index(first)]; rest_ = counts[kinds.index(second)] - (1 if first == second else 0)
        ok('%s: path %s then %s reads %s' % (name, first, second, line), (a, b, c, d) == (left_, n_, rest_, n_ - 1) and (e, g) == (a * c, b * d) == (num_, den_) and F(e, g) == real, (line, real))
        total += F(e, g)
    ok('%s: the four paths add to 1' % name, total == 1)
    second_level = [t_ for t_ in texts_ if re.fullmatch(r'\d+/\d+', t_)][2:]
    ok('%s: second branches' % name, second_level == ['%d/%d' % (counts[0] - 1, n_ - 1), '%d/%d' % (counts[1], n_ - 1), '%d/%d' % (counts[0], n_ - 1), '%d/%d' % (counts[1] - 1, n_ - 1)], second_level)
    check_geo_figure(name, f); check_lines_clear_of_text(name, f)
    ok('%s: the alt text gives the four path values' % name, all('%d/%d' % (p_[2], p_[3]) in f['alt'] for p_ in B.TREES[name]))
has('rule 3 tree note', rule_text(3), r'$\dfrac{20}{56} + \dfrac{15}{56} + \dfrac{15}{56} + \dfrac{6}{56} = \dfrac{56}{56}$', 'with R for red and B for blue')
has('step 3 tree', S[2]['prob'], 'with B for black and W for white')
f = FG['r_venn']; labs = [t_['t'] for t_ in f['texts']]
ok('Venn diagram: 12 only a sport, 8 both, 7 only an instrument, 9 neither', labs == [str(V['a'] - V['both']), str(V['both']), str(V['b'] - V['both']), str(V['total'] - union), 'Sport', 'Instrument'] and labs[:4] == ['12', '8', '7', '9'], labs)
c1, c2_ = f['circles']
ok('Venn diagram: the two circles overlap, and each number sits in its own region',
   abs(c1['c'][0] - c2_['c'][0]) < c1['r'] + c2_['r']
   and math.dist(f['texts'][0]['at'], c1['c']) < c1['r'] < math.dist(f['texts'][0]['at'], c2_['c'])
   and math.dist(f['texts'][1]['at'], c1['c']) < c1['r'] and math.dist(f['texts'][1]['at'], c2_['c']) < c2_['r']
   and math.dist(f['texts'][2]['at'], c2_['c']) < c2_['r'] < math.dist(f['texts'][2]['at'], c1['c'])
   and math.dist(f['texts'][3]['at'], c1['c']) > c1['r'] and math.dist(f['texts'][3]['at'], c2_['c']) > c2_['r'])
check_geo_figure('r_venn', f); check_lines_clear_of_text('r_venn', f)
f = FG['s1']; cell = {(round(t_['at'][0] - 0.5), round(6.5 - t_['at'][1])): t_['t'] for t_ in f['texts']}
ok('table of sums: headers 1 through 6 across the top and down the side', all(cell[(i, 0)] == str(i) and cell[(0, i)] == str(i) for i in DIE) and cell[(0, 0)] == '+')
ok('table of sums: each of the 36 cells is the sum of its row and column', all(cell[(i, j)] == str(i + j) for i, j in DICE2) and len(cell) == 49)
ok('table of sums: grid lines on every unit', len(f['segs']) == 16)
check_geo_figure('s1', f); check_lines_clear_of_text('s1', f)
has('step 1 figure', S[0]['prob'], 'The table above shows the sum for each of the $36$ equally likely outcomes')
f = FG['p2']; outer, sq = f['polys'][0]['pts'], f['polys'][1]['pts']
ok('board: a 12 by 10 rectangle with a 6 by 6 square inside it', outer == [[0, 0], [12, 0], [12, 10], [0, 10]] and sq[1][0] - sq[0][0] == 6 == sq[2][1] - sq[1][1]
   and all(0 < p[0] < 12 and 0 < p[1] < 10 for p in sq) and (bd['w'], bd['h'], bd['side']) == (12, 10, 6))
ok('board: labels 12 in, 10 in and 6 in on two sides of the square', sorted(l_['t'] for l_ in f['sides']) == ['10 in', '12 in', '6 in', '6 in'])
check_geo_figure('p2', f); check_lines_clear_of_text('p2', f)
f = FG['c3']
ok('inscribed circle: square of side 8, circle of radius 4 at its center, side labeled 8', f['polys'][0]['pts'] == [[0, 0], [8, 0], [8, 8], [0, 8]] and f['circles'][0] == dict(c=[4, 4], r=4) and [l_['t'] for l_ in f['sides']] == ['8'] and side == 8)
check_geo_figure('c3', f); check_lines_clear_of_text('c3', f)

EXPECT = dict(rules=8, starred=6, mistakes=8, keys=('DBCADBCBAC', 'DCACBB', 'BAC'), skill_typed=19, skill_mc=1)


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
