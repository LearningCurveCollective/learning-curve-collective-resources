#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math sheet Radical and Rational Equations (needs sympy).
Run: python3 verify_radical_rational.py   -> prints the number of checks; exits non-zero on any failure.

Three layers, so that a number cannot change in build_radical_rational.py without this script noticing:

1. ANSWERS. Every answer is recomputed here from the question as the page prints it (the equation is read
   from the page text, solved again, and each result is substituted into the original equation), and
   compared with what the builder stores: the accepted typed forms, the index of the correct choice and
   the choice strings. Each multiple-choice item is checked to have one correct choice.
2. EQUATIONS. Every equation printed in a rule, a solution, an explanation or a common mistake is read
   from the page text itself, turned into sympy, and tested: it has to be an identity, or true for the
   values that the question leads to (the CTX table). The few lines that cannot be tested this way
   (an equation named as having no solution, a formula in words) are listed word for word in GENERAL.
3. FINGERPRINTS. A short fingerprint of every piece of text, taken when it was last read and checked.
   If you edit a sentence, re-check its numbers, then print a new table with
   `python3 verify_radical_rational.py --fingerprints` and paste it over FINGERPRINTS below.
   (VERIFY_NO_FINGERPRINTS=1 skips this layer; the planted-error test uses that to measure layers 1 and 2.)"""
import hashlib, itertools, os, re, sys
from fractions import Fraction as F
from sympy import symbols, Symbol, Rational as R, simplify, expand, factor_list, solve, Eq, Poly, div, Integer, divisors, sqrt, limit, oo, together, fraction, cancel, S as SS


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_radical_rational as B

n_checks = 0
def ok(cond, what):
    global n_checks
    n_checks += 1
    if os.environ.get('VERIFY_DEBUG') and not cond:
        print('FAILED: ' + what); return
    assert bool(cond), 'FAILED: ' + what

x, y, n, u, a, b, c, d, k, m, p, q, r = symbols('x y n u a b c d k m p q r', real=True)
SYM = {s.name: s for s in (x, y, n, u, a, b, c, d, k, m, p, q, r)}
def same(e1, e2):
    try:
        dif = simplify(e1 - e2)
    except Exception:
        return False
    return dif == 0

def val(s):
    """A typed answer as an exact fraction: '4/3', '-.5', '1.333'."""
    s = s.strip()
    neg = s.startswith('-')
    s = s.lstrip('-')
    if '/' in s:
        t, w = s.split('/'); v = F(t) / F(w)
    else:
        v = F('0' + s if s.startswith('.') else s)
    return -v if neg else v

def grid(item, true, what):
    """The accept list is exactly: the true value first, then any decimal forms (exact, or cut or rounded at 3 or more places)."""
    acc = item['accept']; true = F(str(true)) if not isinstance(true, F) else true
    ok(val(acc[0]) == true, what + ': first accepted form ' + acc[0])
    for s in acc[1:]:
        ok(abs(val(s) - true) < F(1, 1000) and ('.' in s) and (val(s) == true or len(s.split('.')[1]) >= 3), what + ': accepted form ' + s)

def grid2(item, values, what):
    """Two correct answers: the accept list is exactly those two values."""
    ok(sorted(val(s) for s in item['accept']) == sorted(F(v) for v in values) and len(item['accept']) == len(values), what + ': accepted forms ' + ', '.join(item['accept']))

def mc(item, values, true, strings, what, key='opts'):
    """`values` are the four choices as sympy objects; exactly one equals `true`."""
    ok(item[key] == strings, what + ': choice strings match the builder')
    hits = [i for i, v in enumerate(values) if same(v, true)]
    ok(len(hits) == 1, what + ': one correct choice (found %d)' % len(hits))
    ok(item['correct'] == hits[0], what + ': the builder marks choice %d' % hits[0])

def mc_test(item, flags, strings, what, key='opts'):
    """For choices that are statements: `flags` says which choices are true; one should be."""
    ok(item[key] == strings, what + ': choice strings match the builder')
    ok(flags.count(True) == 1, what + ': one correct choice')
    ok(item['correct'] == flags.index(True), what + ': the builder marks choice %d' % flags.index(True))

def says(text, piece, what):
    ok(text.count(piece) == 1, what + ': the text says ' + piece)

# =====================================================================================================
# The page text, cut into units: one unit per formula row, example, note, mistake and question field.
# =====================================================================================================
UNITS = {}
def unit(uid, text):
    assert uid not in UNITS, uid
    UNITS[uid] = text

_rules = B.RULES
unit('intro', re.search(r'<p class="ref-intro">(.*?)</p>', _rules, re.S).group(1))
_starts = [mt.start() for mt in re.finditer(r'<div class="ref-rule(?: ess)?">', _rules)] + [_rules.index('<hr class="ref-divider">')]
_cards = [_rules[_starts[i]:_starts[i + 1]] for i in range(len(_starts) - 1)]
ok(len(_cards) == 5, 'rules tab: five rule cards')
for i, card in enumerate(_cards, 1):
    tag = re.search(r'<span class="rtag">(.*?)</span><span class="rname">(.*?)</span>', card)
    ok(tag.group(1).endswith('Rule %d' % i), 'rule card %d is numbered %d' % (i, i))
    unit('R%d.name' % i, tag.group(2))
    unit('R%d.lead' % i, re.search(r'<p class="ref-lead">(.*?)</p>', card, re.S).group(1))
    for j, row in enumerate(re.findall(r'<div class="frow"><div class="flabel">(.*?)</div><div class="fmath">(.*?)</div></div>', card, re.S), 1):
        unit('R%d.row%d' % (i, j), row[0] + ' | ' + row[1])
    for letter, text in re.findall(r'<div class="ref-ex"><span class="exlab">Example (\w)</span>(.*?)</div>\n', card, re.S):
        unit('R%d.%s' % (i, letter), text)
    unit('R%d.note' % i, re.search(r'<div class="ref-note">(.*?)</div>\n</div>\s*$', card, re.S).group(1))
_cases = re.findall(r'<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake (\d+)</span><span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', _rules, re.S)
ok([int(c_[0]) for c_ in _cases] == list(range(1, 10)), 'rules tab: common mistakes 1 to 9')
for num, name, text in _cases:
    unit('M%s' % num, name + ' | ' + text)

S, G, Cq, X = B.STEPS, B.GAUNTLET, B.CHALLENGE, B.EXIT
for i, s in enumerate(S, 1):
    for key in ('name', 'rule', 'say', 'prob', 'sol', 'trap'):
        unit('S%d.%s' % (i, key), s[key])
    unit('S%d.micro.q' % i, s['micro']['q']); unit('S%d.micro.exp' % i, s['micro']['exp'])
SEC = {}
for sec in B.FLUENCY:
    L = sec['sec'][0]
    SEC[L] = sec['items']
    unit('K%s.sec' % L, sec['sec'])
    for j, it in enumerate(sec['items'], 1):
        unit('K%s%d.q' % (L, j), it['q']); unit('K%s%d.exp' % (L, j), it['exp'])
        for o, opt in enumerate(it.get('opts', [])):
            unit('K%s%d.opt%d' % (L, j, o), opt)
def _question(uid, it):
    unit(uid + '.stem', it['stem']); unit(uid + '.sol', it['sol']); unit(uid + '.trap', it['trap'])
    if 'label' in it: unit(uid + '.label', it['label'])
    for o, opt in enumerate(it.get('options', [])):
        unit('%s.opt%d' % (uid, o), opt)
for i, it in enumerate(G, 1):
    _question('P%d' % i, it)
for i, it in enumerate(Cq, 1):
    _question('H%d' % i, it)
    if 'extras' in it:
        unit('H%d.xintro' % i, it['extrasIntro'])
        for j, e in enumerate(it['extras'], 1):
            unit('H%d.x%d.q' % (i, j), e['q']); unit('H%d.x%d.exp' % (i, j), e['exp'])
for i, it in enumerate(X, 1):
    unit('X%d.q' % i, it['q']); unit('X%d.exp' % i, it['exp'])
    for o, opt in enumerate(it['opts']):
        unit('X%d.opt%d' % (i, o), opt)
for name in ('TAB2_INTRO', 'TAB3_TOOLBAR', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
    unit(name, getattr(B, name))

# =====================================================================================================
# Layer 2: a small reader for the math on the page (LaTeX to sympy), and the equation audit.
# =====================================================================================================
class Unreadable(Exception):
    pass

def _prep(s):
    for old, new in (('\\left', ''), ('\\right', ''), ('{,}', ''), ('\\,', ' '), ('&nbsp;', ' '), ('\\cdot', '*'), ('\\div', '/')):
        s = s.replace(old, new)
    while True:
        s2 = re.sub(r'\^\{([^{}]*)\}', r'^(\1)', s)
        s2 = re.sub(r'\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}', r'((\1)/(\2))', s2)
        s2 = re.sub(r'\\sqrt\s*\{([^{}]*)\}', r'((\1)^(1/2))', s2)
        if s2 == s:
            break
        s = s2
    if '\\' in s or '{' in s or '}' in s:
        raise Unreadable(s)
    return s

_TOK = re.compile(r'\s*(?:(\d+\.\d+|\d+)|([A-Za-z])|(\^|[-+*/()]))')
def _tokens(s):
    out, pos = [], 0
    s = s.rstrip()
    while pos < len(s):
        mt = _TOK.match(s, pos)
        if not mt:
            raise Unreadable(s[pos:])
        out.append(('num', mt.group(1)) if mt.group(1) else ('let', mt.group(2)) if mt.group(2) else ('op', mt.group(3)))
        pos = mt.end()
    return out

class _Reader:
    """expr := term (+|- term)* ; term := unary ((*|/) unary | unary-without-sign)* ; unary := -unary | power ; power := atom (^ unary)?"""
    def __init__(self, toks, funcs):
        self.t, self.i, self.funcs = toks, 0, funcs
    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)
    def take(self):
        tok = self.peek(); self.i += 1; return tok
    def expr(self):
        v = self.term()
        while self.peek() in (('op', '+'), ('op', '-')):
            v = v + self.term() if self.take()[1] == '+' else v - self.term()
        return v
    def term(self):
        v = self.unary()
        while True:
            kind, tx = self.peek()
            if (kind, tx) == ('op', '*'):
                self.take(); v = v * self.unary()
            elif (kind, tx) == ('op', '/'):
                self.take(); v = v / self.unary()
            elif kind in ('num', 'let') or (kind, tx) == ('op', '('):
                v = v * self.power()                                   # implicit multiplication
            else:
                return v
    def unary(self):
        if self.peek() == ('op', '-'):
            self.take(); return -self.unary()
        if self.peek() == ('op', '+'):
            self.take(); return self.unary()
        return self.power()
    def power(self):
        base = self.atom()
        if self.peek() == ('op', '^'):
            self.take(); return base ** self.unary()
        return base
    def atom(self):
        kind, tx = self.take()
        if kind == 'num':
            return R(tx)
        if kind == 'let':
            if tx in self.funcs and self.peek() == ('op', '('):
                self.take(); arg = self.expr()
                if self.take() != ('op', ')'):
                    raise Unreadable('missing )')
                f = self.funcs[tx]
                if f is None:
                    raise Unreadable('a general function ' + tx)
                return f.subs(x, arg)
            if tx not in SYM:
                raise Unreadable('letter ' + tx)
            return SYM[tx]
        if (kind, tx) == ('op', '('):
            v = self.expr()
            if self.take() != ('op', ')'):
                raise Unreadable('missing )')
            return v
        raise Unreadable('unexpected %r' % (tx,))

def read(tex, funcs=None):
    """One expression from the page, as sympy."""
    rd = _Reader(_tokens(_prep(tex)), funcs or {})
    v = rd.expr()
    if rd.i != len(rd.t):
        raise Unreadable('left over: %r' % (rd.t[rd.i:],))
    return v

MATH = re.compile(r'\$\$(.*?)\$\$|\$((?:\\.|[^$\\])+?)\$', re.S)
# Words that join two formulas into one statement of equality: "$A$ becomes $B$, which is $C$".
JOINS = (' becomes ', ', which is ', ' factors as ')
def equations(text):
    """The statements of equality in a text: a list of (piece, [sides]). A formula with an equals sign is one;
    two formulas joined by one of the JOINS phrases are one (the last side of the first, the first side of the second)."""
    out, prev = [], None
    for mt in MATH.finditer(text):
        piece = mt.group(1) or mt.group(2)
        if prev is not None and text[prev.end():mt.start()] in JOINS:
            before = (prev.group(1) or prev.group(2)).split('=')[-1].strip()
            after = piece.split('=')[0].strip()
            out.append((before + text[prev.end():mt.start()] + after, [before, after]))
        prev = mt
        if '=' not in piece:
            continue
        sides = [sd.strip() for sd in piece.split('=')]
        if sides[-1] == '':
            sides = sides[:-1]                       # a prompt such as "$c =$" states nothing yet
        if len(sides) >= 2:
            out.append((piece, sides))
    return out



# The values each question leads to: CTX[unit or question] = one case, or a list of cases (the two results of a
# squared equation, two points on a graph). An equation passes if it is an identity, or if it holds in one of the
# cases. A string key names a function as the unit uses it ('f': f as sympy in x).
# Whether a result is a solution or an extraneous value is decided in layer 1, not here.
GEN = {}
CTX = {
    'R1.row2': [{x: -3}, {x: 3}],
    'R1.row5': {x: 6},
    'R1.A': {x: 8},
    'R1.B': [{x: 6}, {x: -1}],
    'R1.C': [{x: 6, y: 4}, {x: -1, y: -3}],
    'R1.D': {x: 0},
    'R2.note': [{x: 4}, {x: 0}],
    'R3.row5': {x: 4},
    'R3.A': {x: 11},
    'R3.B': [{x: 3}, {x: -2}],
    'R3.C': {x: 4},
    'R3.D': [{x: -5}, {x: 5}],
    'R3.note': [{x: -2}, {x: 3}],
    'R4.row3': {x: 1},
    'R4.A': {x: 3, y: 2, 'f': (2*x + 5) / (x - 3)},
    'R4.B': [{x: -5, y: 1, 'g': (x**2 + 3*x - 10) / (x**2 - 25)}, {x: 5, y: 1}],
    'R4.C': {y: 0, 'h': 7 / (x**2 + 1)},
    'R5.D': {n: 24},
    'M1': [{x: 5}, {x: -4}],
    'M2': {x: 16},
    'M3': [{x: 7}, {x: -7}],
    'M6': [{x: -6}, {x: 6}],
    'S1': [{x: 7}, {x: 1}], 'S1.micro': {x: 41},
    'S2': {a: 2, b: 14, x: 0}, 'S2.micro': {c: 7},
    'S3': [{x: -3}, {x: 2}], 'S3.micro': {x: 2},
    'S4': {x: -3, y: 2, a: -3, b: 2, 'f': (4*x - 1) / (2*x + 6)}, 'S4.trap': [{x: -3}], 'S4.micro': {x: 9, 'g': (x + 2) / (x - 9)},
    'KA1': {x: 45}, 'KA2': {x: 14}, 'KA3': {x: 49}, 'KA4': {x: 17}, 'KA5': {x: 4}, 'KA6': [{x: 4}, {x: -3}],
    'KB1': {c: 3}, 'KB2': {c: 2}, 'KB3': {c: 6}, 'KB4': {c: 8}, 'KB6': {c: 3},
    'KC1': {x: 4}, 'KC2': {x: 2}, 'KC3': {x: 7}, 'KC4': {x: 10}, 'KC5': [{x: 8}, {x: -5}], 'KC6': {x: 6},
    'KD1': {x: 6}, 'KD3': {x: 1}, 'KD4': {x: 2},
    'P1': [{x: 7}, {x: 0}], 'P2': {x: 13}, 'P3': {x: 3}, 'P5': [{x: 4}, {x: -2}],
    'P6': [{x: 2, y: -1}, {x: 6, y: 0}], 'P6.trap': [{x: 6}, {x: -2}], 'P6.opt0': {}, 'P6.opt1': {}, 'P6.opt2': {}, 'P6.opt3': {},
    'P7': [{x: 2}, {x: -3}], 'P8': [{x: -2}, {x: 3}], 'P9': {x: 5, k: 6},
    'H1': [{x: 5}, {x: 0}], 'H2': [{x: -5}, {x: 3}],
    'H3': {x: 4, y: 3, a: 3, b: 4, 'f': (a*x + 5) / (x - b)},
    'H5': [{x: (k + 18) / 2}, {k: -6}],
    'X1': [{x: 3}, {x: -2}], 'X2': {x: -5},
}
MIN_TESTED = 330

def context(uid):
    """The cases and functions for a unit: its own entry, or its question's. A quick check or an extra rep never borrows the main question's values."""
    parts = uid.split('.')
    keys = ['.'.join(parts[:i]) for i in range(len(parts), 0, -1)]
    if len(parts) >= 2 and (parts[1] == 'micro' or re.fullmatch(r'x\d', parts[1])):
        keys = [kk for kk in keys if kk != parts[0]]
    for kk in keys:
        if kk in CTX:
            entry = CTX[kk]
            cases = entry if isinstance(entry, list) else [entry]
            funcs = dict(GEN)
            funcs.update({name: f for name, f in cases[0].items() if isinstance(name, str)})
            return [{s_: v for s_, v in cs.items() if not isinstance(s_, str)} for cs in cases], funcs
    return [{}], dict(GEN)

def holds(sides, cases, funcs):
    """True if the chain of sides is an identity, or holds in one of the cases."""
    if all(same(sides[0], sd) for sd in sides[1:]):
        return True
    # An equation without roots or fractions, of degree 2 or more in x, is the squared or cleared equation:
    # every result listed for the question has to satisfy it, not only one of them.
    need_all = False
    if len(cases) > 1 and all(set(cs) == {x} for cs in cases) and len(sides) == 2:
        dif = expand(sides[0] - sides[1])
        need_all = dif.is_polynomial(x) and dif.free_symbols == {x} and Poly(dif, x).degree() >= 2
    passed = 0
    for cs in cases:
        vals = []
        for sd in sides:
            v = sd
            for _ in range(3):                      # a value can itself contain a letter (u = x^2, a = n)
                v = v.subs(cs, simultaneous=True) if hasattr(v, 'subs') else v
            vals.append(v)
        if all(same(vals[0], v) for v in vals[1:]):
            if not need_all:
                return True
            passed += 1
    return need_all and passed == len(cases)


# Lines that cannot be tested as an equation: an equation the page names as having no solution, a value named
# as a mistake, a formula in words or with general letters, the name of a graph. Word for word. Layer 1 checks
# each of these claims another way (for example, that the equation named here has no solution).
GENERAL = {
    'R1.row3': [r'\sqrt{x + 1} = -4'],
    'R1.row4': [r'\sqrt{A} = B'],
    'R1.D': [r'\sqrt{2x + 9} + 5 = 2', r'\sqrt{2x + 9} = -3'],
    'R3.row1': [r'\dfrac{a}{b} = \dfrac{c}{d}', 'ad = bc'],
    'R3.C': [r'\dfrac{x}{x - 4} = \dfrac{4}{x - 4} + 2'],
    'R4.row4': ['y = 3'], 'R4.row5': ['y = 0'],
    'R5.row2': [r'\text{mean} = \text{median}'],
    'R5.row3': [r'\text{sum} = \text{mean} \times \text{count}'],
    'S4.prob': ['y = f(x)'],
    'S4.trap': ['x = 3'],
    'KA4.q': [r'\sqrt{x - 1} = -4'],
    'KC5.q': [r'\dfrac{1}{x - 8} + \dfrac{1}{x + 5} = 2'],
    'H3.stem': ['y = f(x)'],
    'H3.trap': ['b = -4'],
}

def audit(report=False):
    counts = {'tested': 0, 'general': 0}
    problems = []
    for uid, text in UNITS.items():
        cases, funcs = context(uid)
        listed = list(GENERAL.get(uid, []))
        for piece, sides in equations(text):
            if piece in listed:
                listed.remove(piece); counts['general'] += 1
                continue
            if sides[0] == 'y' and len(sides) == 2 and 'x' in sides[1] and not any(yy in cs for cs in cases for yy in (y,)):
                counts['general'] += 1                  # the equation of a graph, such as y = (x + 1)/(x - 6): it defines y and states nothing to test
                continue
            try:
                vals = [read(sd, funcs) for sd in sides]
            except Unreadable as e:
                problems.append((uid, piece, 'cannot be read: %s' % e)); continue
            if holds(vals, cases, funcs):
                counts['tested'] += 1
            else:
                problems.append((uid, piece, 'is not true for the values this question leads to'))
        for piece in listed:
            problems.append((uid, piece, 'is listed in GENERAL but is not on the page'))
    if report:
        for uid, piece, why in problems:
            print('%-14s %s   <-- %s' % (uid, piece, why))
        print(counts, len(problems), 'problem(s)')
    return counts, problems

if '--audit' in sys.argv:
    audit(report=True); sys.exit(0)

_counts, _problems = audit()
for _uid, _piece, _why in _problems:
    ok(False, 'equation in %s: %s %s' % (_uid, _piece, _why))
ok(_counts['tested'] >= MIN_TESTED, 'equation audit: %d equations read from the page and tested' % _counts['tested'])
n_checks += _counts['tested'] + _counts['general'] - 1

# =====================================================================================================
# Layer 1: every answer, recomputed from the question as the page prints it.
# =====================================================================================================
U = UNITS
def P_(uid, i=0):
    """The i-th math piece of a unit, as text."""
    return [mt.group(1) or mt.group(2) for mt in MATH.finditer(UNITS[uid])][i]
def PS_(uid):
    return [mt.group(1) or mt.group(2) for mt in MATH.finditer(UNITS[uid])]
def E_(uid, i=0, funcs=None):
    """The i-th math piece of a unit, as sympy."""
    return read(P_(uid, i), funcs)
def EQ_(uid, i=0):
    """The i-th math piece of a unit, an equation, as (left, right)."""
    left, right = P_(uid, i).split('=')
    return read(left), read(right)
def DEF_(uid, i=0):
    """The right side of a definition such as f(x) = ... or y = ... ."""
    return read(P_(uid, i).split('=', 1)[1])
def point(tex):
    u_, v_ = tex.strip('$()').split(',')
    return read(u_), read(v_)
def case_is(uid, *want):
    """The CTX entry for this unit lists exactly these values of x, in any order (so the equation audit used the values recomputed here)."""
    entry = CTX[uid]
    entry = entry if isinstance(entry, list) else [entry]
    ok(sorted(cs[x] for cs in entry) == sorted(want), uid + ': the audit used x = ' + ', '.join(str(v) for v in want))

def satisfies(L, Rr, v, var=x):
    """v, substituted into the original equation, gives two finite real numbers that are equal."""
    try:
        l_, r_ = L.subs(var, v), Rr.subs(var, v)
    except Exception:
        return False
    for w in (l_, r_):
        if not (w.is_finite and w.is_real):
            return False
    dif = l_ - r_
    if dif.is_number and abs(dif.evalf(30)) > R(1, 10**12):
        return False                                   # clearly different; the exact test below is for values that agree
    return simplify(dif) == 0
GRID = [R(i, 2) for i in range(-160, 161)]            # every whole number and half from -80 to 80
def solutions(L, Rr, var=x, grid_=None):
    """The real solutions of L = R, found two ways that have to agree on the grid: by sympy, and by substituting every grid value into the original equation."""
    found = sorted(v for v in set(solve(L - Rr, var)) if satisfies(L, Rr, v, var))
    grid_ = GRID if grid_ is None else grid_
    brute = [v for v in grid_ if satisfies(L, Rr, v, var)]
    assert brute == [v for v in found if v in grid_], (L, Rr, found, brute)
    return found
def squared_results(L, Rr):
    """The results of the equation after squaring both sides (the radical is alone on the left)."""
    return sorted(set(solve(expand(L**2 - Rr**2), x)))
def cleared_results(L, Rr):
    """The results of a rational equation after the denominators are cleared."""
    num_, den_ = fraction(together(L - Rr))
    return sorted(set(solve(expand(num_), x)))
def frac_parts(tex):
    """Top and bottom of a fraction as the page writes it, before anything cancels."""
    mt = re.fullmatch(r'\\dfrac\{(.*)\}\{(.*)\}', tex.strip())
    assert mt, tex
    return read(mt.group(1)), read(mt.group(2))
def gaps(top, bot):
    """(vertical asymptotes, holes) of top/bottom, read before anything cancels."""
    zeros = sorted(v for v in set(solve(bot, x)) if v.is_real)
    simple = cancel(top / bot)
    vert = [v for v in zeros if top.subs(x, v) != 0]
    holes = [v for v in zeros if top.subs(x, v) == 0 and limit(simple, x, v).is_finite]
    assert len(vert) + len(holes) == len(zeros)
    return vert, holes
def asymptotes(top, bot):
    """(vertical asymptotes, holes, horizontal asymptote) of top/bottom, read before anything cancels."""
    vert, holes = gaps(top, bot)
    hl, hr = limit(top / bot, x, oo), limit(top / bot, x, -oo)
    assert hl == hr and hl.is_finite
    return vert, holes, hl
def run(first, count, step=1):
    return [first + step * i for i in range(count)]
def med(lst):
    lst = sorted(lst); h = len(lst) // 2
    return R(lst[h]) if len(lst) % 2 else R(lst[h - 1] + lst[h], 2)
def the_list(count, step, median=None, total=None, parity=None):
    """The one list of `count` evenly spaced integers with this median or this sum, found by trying every first number."""
    hits = [run(f_, count, step) for f_ in range(-300, 301)
            if (median is None or med(run(f_, count, step)) == median) and (total is None or sum(run(f_, count, step)) == total) and (parity is None or f_ % 2 == parity)]
    assert len(hits) == 1, (count, step, median, total, hits)
    return hits[0]
def const(uid, letter, i=0):
    """The constant that makes the i-th equation of a unit true for every x."""
    L, Rr = EQ_(uid, i)
    sols = solve(Poly(expand(fraction(together(L - Rr))[0]), x).all_coeffs(), letter, dict=True)
    ok(len(sols) == 1, uid + ': one value of the constant makes the two sides equal for every x')
    return sols[0][letter]
def choices(item, key='options'):
    return [read(o.strip('$')) for o in item[key]]
def one_choice(item, truth, what, key='options'):
    hits = [i for i, v in enumerate(choices(item, key)) if same(v, truth)]
    ok(len(hits) == 1, what + ': one correct choice (found %d)' % len(hits))
    ok(item['correct'] == hits[0], what + ': the builder marks choice %d' % hits[0])
    ok(len(item[key]) == 4 and len(set(item[key])) == 4, what + ': four different choices')
def set_choice(item, sols, what, key='options'):
    """Choices that name a solution set: '$7$', '$-2$ and $3$', '$\\{0, 7\\}$', '$-2$ only', or a sentence saying there is none."""
    def as_set(o):
        if o.startswith('There'):
            return []
        return sorted(R(v.replace(' ', '')) for v in re.findall(r'-?\d+', o))
    sets = [as_set(o) for o in item[key]]
    hits = [i for i, st in enumerate(sets) if st == sorted(sols)]
    ok(len(hits) == 1 and len(item[key]) == 4 and len(set(map(tuple, sets))) == 4, what + ': one correct choice among four different ones')
    ok(item['correct'] == hits[0], what + ': the builder marks choice %d' % hits[0])
def desmos_is(item, uid, i, what):
    """The expressions loaded into Desmos are the two sides of the question's equation."""
    L, Rr = EQ_(uid, i)
    typed = [read(e.split('=', 1)[1]) for e in item['desmos']]
    ok(all(e.startswith('y=') for e in item['desmos']) and len(typed) == 2 and same(typed[0], L) and same(typed[1], Rr), what + ': Load into Desmos graphs the two sides of the equation')

S, G, Cq, X = B.STEPS, B.GAUNTLET, B.CHALLENGE, B.EXIT

# ---------------- RULES
# Rule 1
ok(solutions(*EQ_('R1.row3', 2)) == [] and E_('R1.row3', 1) == -5, 'R1 row 3: the equation has no solution')
says(U['R1.row3'], 'has no solution', 'R1 row 3')
ok(sorted(solve(EQ_('R1.row2', 2)[0] - EQ_('R1.row2', 2)[1], x)) == sorted([EQ_('R1.row2', 0)[1], EQ_('R1.row2', 1)[1]]) == [-3, 3], 'R1 row 2: both values satisfy the squared equation')
L, Rr = EQ_('R1.row5', 0)
ok(solutions(L, Rr) == [6] and same(expand(L**2), EQ_('R1.row5', 1)[0]) and same(expand(Rr**2), EQ_('R1.row5', 1)[1]), 'R1 row 5: the squared equation, and its solution 6')
case_is('R1.row5', 6)
ok(solutions(*EQ_('R1.A', 0)) == [8] and EQ_('R1.A', 2) == (x, 8), 'R1 Example A'); case_is('R1.A', 8)
L, Rr = EQ_('R1.B', 0)
ok(solutions(L, Rr) == [6] and squared_results(L, Rr) == [-1, 6], 'R1 Example B: 6 is the solution and -1 is extraneous'); case_is('R1.B', 6, -1)
ok(PS_('R1.B')[-2:] == ['x = -1', 'x = 6'] and U['R1.B'].endswith('So $x = -1$ is extraneous, and the only solution is $x = 6$.'), 'R1 Example B: the last sentence names the extraneous value and the solution')
ok(PS_('R1.B')[4] == 'x = 6' and PS_('R1.B')[7] == 'x = -1' and same(EQ_('R1.B', 5)[0], sqrt(6 + 10)) and same(EQ_('R1.B', 8)[0], sqrt(-1 + 10)), 'R1 Example B: each check uses its own value')
up, line_, low = DEF_('R1.C', 0), DEF_('R1.C', 1), DEF_('R1.C', 3)
ok(same(up, EQ_('R1.B', 0)[0]) and same(line_, EQ_('R1.B', 0)[1]) and same(low, -up), 'R1 Example C: the three graphs are the two sides of Example B and the lower half')
p1, p2 = point(P_('R1.C', 2)), point(P_('R1.C', 4))
ok(p1 == (6, 4) and up.subs(x, 6) == 4 and line_.subs(x, 6) == 4 and p2 == (-1, -3) and low.subs(x, -1) == -3 and line_.subs(x, -1) == -3, 'R1 Example C: each crossing point is on both of its graphs')
ok(solve(up - line_, x) == [6] and solve(low - line_, x) == [-1], 'R1 Example C: one crossing with each curve')
L, Rr = EQ_('R1.D', 0)
ok(solutions(L, Rr) == [] and solutions(*EQ_('R1.D', 1)) == [] and same(EQ_('R1.D', 1)[1], Rr - 5) and squared_results(*EQ_('R1.D', 1)) == [0], 'R1 Example D: no solution, and squaring would give 0')
ok(L.subs(x, 0) == 8 and P_('R1.D', 5) == '2' and U['R1.D'].count('there is no solution') == 1, 'R1 Example D: at 0 the left side is 8, not 2'); case_is('R1.D', 0)
# Rule 2
ok(not same(E_('R2.row3', 0), E_('R2.row3', 1)) and ' is not ' in U['R2.row3'], 'R2 row 3: the fraction is not 3')
p_ = PS_('R2.A'); ok(same(read(p_[0]), read(p_[-1])) and same(read(p_[1]), fraction(together(read(p_[0])))[1]), 'R2 Example A: the result equals the sum, over the common denominator')
p_ = PS_('R2.B'); ok(same(read(p_[0]), read(p_[-1])) and same(read(p_[2]), x - 4), 'R2 Example B: the result equals the original, and (x - 4) is the shared factor')
p_ = PS_('R2.C'); ok(same(read(p_[0]), read(p_[-1])) and same(read(p_[1]), fraction(together(read(p_[0])))[1]) and same(read(p_[4]), 2 * (x - 3)), 'R2 Example C: the result equals the difference')
p_ = PS_('R2.D'); ok(same(read(p_[0]), read(p_[-1])), 'R2 Example D: the result equals the quotient')
top_, bot_ = frac_parts(P_('R2.B', 0))
ok(sorted(solve(bot_, x)) == [0, 4] and PS_('R2.note')[:2] == ['x = 4', 'x = 0'], 'R2 note: the original fraction is undefined at 4 and at 0'); case_is('R2.note', 4, 0)
# Rule 3
ok(solutions(*EQ_('R3.row5', 1)) == [4], 'R3 row 5'); case_is('R3.row5', 4)
ok(solutions(*EQ_('R3.A', 0)) == [11], 'R3 Example A'); case_is('R3.A', 11)
L, Rr = EQ_('R3.B', 0)
ok(solutions(L, Rr) == [-2, 3] and cleared_results(L, Rr) == [-2, 3] and U['R3.B'].endswith('so both are solutions.'), 'R3 Example B: both results are solutions'); case_is('R3.B', 3, -2)
ok(same(E_('R3.B', 1), fraction(together(L - Rr))[1]) or same(E_('R3.B', 1), -fraction(together(L - Rr))[1]), 'R3 Example B: the common denominator')
L, Rr = P_('R3.C', 0).split('='); L, Rr = read(L), read(Rr)
ok(solutions(L, Rr) == [] and cleared_results(L, Rr) == [4] and U['R3.C'].endswith('so the equation has no solution.'), 'R3 Example C: the one result is excluded, so there is no solution'); case_is('R3.C', 4)
L, Rr = EQ_('R3.D', 0); top_, bot_ = frac_parts(P_('R3.D', 0).split('=')[0])
ok(solutions(L, Rr) == [-5] and sorted(solve(top_, x)) == [-5, 5] and solve(bot_, x) == [5] and PS_('R3.D')[-1] == 'x = -5', 'R3 Example D'); case_is('R3.D', -5, 5)
ok(sorted(EQ_('R3.note', i)[1] for i in (1, 2)) == solutions(*EQ_('R3.B', 0)), 'R3 note: the crossings named are the solutions of Example B'); case_is('R3.note', -2, 3)
# Rule 4
top_, bot_ = frac_parts(P_('R4.row3', 0))
ok(gaps(top_, bot_) == ([], [1]) and same(cancel(top_ / bot_), E_('R4.row3', 1)) and EQ_('R4.row3', 2) == (x, 1), 'R4 row 3: a hole at 1 and no vertical asymptote'); case_is('R4.row3', 1)
ok(asymptotes(*frac_parts(P_('R4.row4', 0).split('=', 1)[1]))[2] == DEF_('R4.row4', 1) == 3, 'R4 row 4: the horizontal asymptote')
ok(asymptotes(*frac_parts(P_('R4.row5', 1).split('=', 1)[1]))[2] == DEF_('R4.row5', 0) == 0, 'R4 row 5: the horizontal asymptote')
fA = DEF_('R4.A', 0); top_, bot_ = frac_parts(P_('R4.A', 0).split('=', 1)[1])
ok(same(fA, CTX['R4.A']['f']) and asymptotes(top_, bot_) == ([3], [], 2) and top_.subs(x, 3) == E_('R4.A', 3) == 11, 'R4 Example A: vertical asymptote 3, top 11 there, horizontal asymptote 2')
ok(PS_('R4.A')[1] == '0' and PS_('R4.A')[2] == 'x = 3' and PS_('R4.A')[4] == 'x = 3' and PS_('R4.A')[-1] == 'y = 2' and [E_('R4.A', 5), E_('R4.A', 6)] == [Poly(top_, x).LC(), Poly(bot_, x).LC()], 'R4 Example A: the sentence names both asymptotes and the leading coefficients')
ok(same(EQ_('R4.row6', 0)[0], fA), 'R4 row 6 rewrites the function of Example A')
top_, bot_ = frac_parts(P_('R4.B', 0).split('=', 1)[1]); t2, b2 = frac_parts(P_('R4.B', 1))
ok(same(top_, t2) and same(bot_, b2) and asymptotes(top_, bot_) == ([5], [-5], 1) and same(CTX['R4.B'][0]['g'], top_ / bot_), 'R4 Example B: a hole at -5, vertical asymptote 5, horizontal asymptote 1')
ok(PS_('R4.B')[2:] == ['(x + 5)', 'x = -5', 'x = 5', 'y = 1'], 'R4 Example B: the sentence names the factor, the hole and both asymptotes')
top_, bot_ = frac_parts(P_('R4.C', 0).split('=', 1)[1])
ok(asymptotes(top_, bot_) == ([], [], 0) and PS_('R4.C')[-1] == 'y = 0' and 'no vertical asymptote' in U['R4.C'], 'R4 Example C: no vertical asymptote, horizontal asymptote 0')
# Rule 5
ok(E_('R5.row4', 0) == a and E_('R5.row4', 1) == b and same(E_('R5.row4', 2), b - a + 1) and len(range(E_('R5.row4', 3), E_('R5.row4', 4) + 1)) == E_('R5.row4', 5) == 13, 'R5 row 4: how many integers')
lst = list(range(E_('R5.A', 0), E_('R5.A', 1) + 1))
ok(R(sum(lst), len(lst)) == EQ_('R5.A', 2)[1] == 18 and len(lst) == EQ_('R5.A', 3)[1] == 9 and sum(lst) == EQ_('R5.A', 4)[1] == 162 and lst == run(14, 9), 'R5 Example A: mean, count and sum of the list')
lst = the_list(E_('R5.B', 0), 1, total=E_('R5.B', 1))
ok(med(lst) == EQ_('R5.B', 2)[1] == 23 and [lst[0], lst[-1]] == [E_('R5.B', 3), E_('R5.B', 4)] == [20, 26] and len(lst) == 7, 'R5 Example B: the list')
lst = the_list(E_('R5.C', 0), 2, median=E_('R5.C', 1), parity=1)
ok(lst[3:5] == [E_('R5.C', 2), E_('R5.C', 3)] == [39, 41] and lst[5:] == [E_('R5.C', 5), E_('R5.C', 6), E_('R5.C', 7)] and lst[-1] == E_('R5.C', 8) == 47 and sum(lst) == EQ_('R5.C', 9)[1] == 320 and E_('R5.C', 4) == 41, 'R5 Example C: the middle integers, the greatest and the sum')
lst = the_list(3, 2, total=E_('R5.D', 0), parity=0)
ok(lst == [E_('R5.D', i) for i in (4, 5, 6)] == [24, 26, 28] and EQ_('R5.D', 3) == (n, 24), 'R5 Example D: the three integers'); ok(CTX['R5.D'] == {n: 24}, 'R5 Example D: the audit used n = 24')
bad = [E_('R5.note', i) for i in (0, 1, 2)]
ok(R(sum(bad), 3) != med(bad) and bad[1] - bad[0] != bad[2] - bad[1], 'R5 note: a list that is not evenly spaced, with a mean different from its median')
# Common mistakes
L, Rr = EQ_('M1', 0)
ok(solutions(L, Rr) == [5] and squared_results(L, Rr) == [-4, 5] and PS_('M1')[2:5] == ['x = 5', 'x = -4', 'x = 5'], 'M1: 5 is the solution, -4 is extraneous'); case_is('M1', 5, -4)
ok(same(expand(E_('M2', 0)), E_('M2', 1)) and not same(expand(E_('M2', 0)), E_('M2', 2)) and solutions(*EQ_('M2', 3)) == [16] and same(EQ_('M2', 5)[1], EQ_('M2', 3)[1] - E_('M2', 4)), 'M2: the square of a sum, and the radical isolated first'); case_is('M2', 16)
ok(E_('M3', 0) == E_('M3', 1) == 7 and sorted(solve(EQ_('M3', 2)[0] - EQ_('M3', 2)[1], x)) == sorted([E_('M3', 3), E_('M3', 4)]) == [-7, 7], 'M3: one root from the symbol, two solutions of the equation'); case_is('M3', 7, -7)
ok(not same(E_('M4', 0), E_('M4', 1)) and ' is not ' in U['M4'], 'M4: the fraction is not 4')
ok(not same(E_('M5', 0), E_('M5', 1)) and same(E_('M5', 0), EQ_('M5', 2)[1]) and ' is not ' in U['M5'], 'M5: the sum, done with a common denominator')
L, Rr = EQ_('M6', 0)
ok(solutions(L, Rr) == [-6] and cleared_results(L, Rr) == [-6, 6] and PS_('M6')[1:] == ['x = 6', 'x = -6', 'x = 6', '0', 'x = -6'], 'M6: 6 is excluded, -6 is the solution'); case_is('M6', -6, 6)
ok(same(E_('M7', 0), E_('M7', 2)) and not same(E_('M7', 0), E_('M7', 3)) and ', not ' in U['M7'], 'M7: the subtraction')
odd = [E_('M8', i) for i in (0, 1, 2)]; uneven = [E_('M8', i) for i in (3, 4, 5)]
ok(same(odd[1] - odd[0], 2) and same(odd[2] - odd[1], 2) and not same(uneven[1] - uneven[0], uneven[2] - uneven[1]), 'M8: the spacing of each list')
ok(med(run(13, E_('M9', 0))) == E_('M9', 1) and E_('M9', 0) // 2 == 5 and '5th and 6th' in U['M9'] and E_('M9', 1).q == 2, 'M9: the median of ten consecutive integers is halfway between the 5th and 6th')

# ---------------- STEPS
L, Rr = EQ_('S1.prob', 0); Li, Ri = EQ_('S1.sol', 1)
ok(solutions(L, Rr) == [7] and same(Li - Ri, L - Rr) and squared_results(Li, Ri) == [1, 7] and U['S1.sol'].endswith('<strong>Answer:</strong> $x = 7$.'), 'S1: the solution is 7, and 1 is extraneous'); case_is('S1', 7, 1)
ok(E_('S1.sol', 0) == 3 and same(Li, L - 3) and L.subs(x, 1) == EQ_('S1.sol', 10)[1] == 5 and L.subs(x, 7) == 7, 'S1: the checks')
ok(sorted(E_('S1.trap', i) for i in (0, 1)) == [1, 7] and E_('S1.trap', 2) == 1, 'S1 common mistake names the extraneous value')
grid(S[0]['micro'], solutions(*EQ_('S1.micro.q', 0))[0], 'S1 quick check'); ok(len(solutions(*EQ_('S1.micro.q', 0))) == 1, 'S1 quick check: one solution'); case_is('S1.micro', 41)
orig = E_('S2.prob', 0); form = E_('S2.prob', 1)
sol2 = solve(Poly(expand(fraction(together(orig - form))[0]), x).all_coeffs(), [a, b], dict=True)
ok(len(sol2) == 1 and sol2[0] == {a: 2, b: 14} and CTX['S2'][a] == 2 and CTX['S2'][b] == 14, 'S2: a = 2 and b = 14')
ok(same(E_('S2.sol', 1), fraction(together(orig))[0]) or same(-E_('S2.sol', 1), fraction(together(orig))[0]), 'S2: the top that the solution builds')
ok(same(E_('S2.sol', 1), E_('S2.sol', 2)) and same(E_('S2.sol', 2), E_('S2.sol', 3)) and orig.subs(x, 0) == E_('S2.sol', 7) == E_('S2.sol', 8) == -R(14, 3) and form.subs({a: 2, b: 14, x: 0}) == E_('S2.sol', 9), 'S2: the expansion and the check at 0')
ok(EQ_('S2.trap', 0)[1] == 10 and EQ_('S2.trap', 2)[1] == 14, 'S2 common mistake: 10 is the slip and 14 the constant')
grid(S[1]['micro'], const('S2.micro.q', c), 'S2 quick check'); ok(CTX['S2.micro'] == {c: 7}, 'S2 quick check: the audit used c = 7')
L, Rr = EQ_('S3.prob', 0)
ok(solutions(L, Rr) == [-3] and cleared_results(L, Rr) == [-3, 2] and U['S3.sol'].count('<strong>Answer:</strong> $x = -3$.') == 1, 'S3: the solution is -3, and 2 is excluded'); case_is('S3', -3, 2)
ok(sorted(v for v in set(solve(fraction(together(L - Rr))[1], x))) == sorted([E_('S3.sol', 4), E_('S3.sol', 5)]) == [0, 2], 'S3: the excluded values')
ok(L.subs(x, -3) == E_('S3.sol', 14) == E_('S3.sol', 15) == R(4, 15) and Rr.subs(x, -3) == E_('S3.sol', 16), 'S3: the check at -3')
grid(S[2]['micro'], solutions(*EQ_('S3.micro.q', 0))[0], 'S3 quick check'); case_is('S3.micro', 2)
f4 = DEF_('S4.prob', 1); top_, bot_ = frac_parts(P_('S4.prob', 1).split('=', 1)[1])
va, holes, ha = asymptotes(top_, bot_)
ok(same(f4, CTX['S4']['f']) and va == [-3] and holes == [] and ha == 2 and top_.subs(x, -3) == E_('S4.sol', 2) == -13, 'S4: vertical asymptote -3, horizontal asymptote 2')
ok(EQ_('S4.sol', 4) == (a, -3) and EQ_('S4.sol', 8) == (b, 2) and same(EQ_('S4.sol', 9)[0], a + b) and EQ_('S4.sol', 9)[1] == va[0] + ha == -1 and U['S4.sol'].endswith('<strong>Answer:</strong> $a + b = -1$.'), 'S4: the answer is a + b = -1')
ok([E_('S4.sol', 5), E_('S4.sol', 6)] == [Poly(top_, x).LC(), Poly(bot_, x).LC()], 'S4: the leading coefficients')
top_, bot_ = frac_parts(P_('S4.micro.q', 0).split('=', 1)[1])
grid(S[3]['micro'], solve(bot_, x)[0], 'S4 quick check'); ok(same(CTX['S4.micro']['g'], top_ / bot_) and CTX['S4.micro'][x] == 9, 'S4 quick check: the audit used the function on the page')
lst = the_list(E_('S5.prob', 0), 1, median=E_('S5.prob', 1))
ok(lst[-1] == EQ_('S5.sol', 6)[1] == 49 and [lst[0], lst[-1]] == [E_('S5.sol', 7), E_('S5.sol', 8)] and len(lst) == EQ_('S5.sol', 9)[1] == 15, 'S5: the greatest integer is 49')
ok(len([v for v in lst if v > 42]) == len([v for v in lst if v < 42]) == E_('S5.sol', 4) == E_('S5.sol', 5) == 7 and E_('S5.sol', 3) == 14, 'S5: seven integers on each side of the middle')
ok(sorted(E_('S5.trap', i) for i in (0, 1)) == [8, 15] and lst[-1] not in (42 + 15, 42 + 8), 'S5 common mistake: the slips give other values')
lo, hi = E_('S5.micro.q', 0), E_('S5.micro.q', 1)
grid(S[4]['micro'], R(sum(range(lo, hi + 1)), hi - lo + 1), 'S5 quick check'); ok(EQ_('S5.micro.exp', 0)[1] == 40, 'S5 quick check: the explanation')

# ---------------- SKILL PRACTICE
A_, B_, C_, D_, E__ = SEC['A'], SEC['B'], SEC['C'], SEC['D'], SEC['E']
ok([len(v) for v in (A_, B_, C_, D_, E__)] == [6, 6, 6, 4, 6] and list(SEC) == ['A', 'B', 'C', 'D', 'E'], 'skill practice: five sections of 6, 6, 6, 4 and 6 items')
for j, want in ((1, 45), (2, 14), (3, 49), (5, 4)):
    sols = solutions(*EQ_('KA%d.q' % j, 0))
    ok(sols == [want], 'KA%d: one solution' % j); grid(A_[j - 1], sols[0], 'KA%d' % j); case_is('KA%d' % j, want)
L, Rr = EQ_('KA4.q', 0)
ok(solutions(L, Rr) == [] and A_[3]['opts'] == ['Zero', 'One', 'Two', 'Infinitely many'] and A_[3]['correct'] == 0, 'KA4: no solution, and the builder marks "Zero"')
ok(squared_results(L, Rr) == [EQ_('KA4.exp', 1)[1]] == [17] and sqrt(17 - 1) == E_('KA4.exp', 3) == 4, 'KA4: squaring would give 17'); case_is('KA4', 17)
L, Rr = EQ_('KA6.q', 0)
ok(solutions(L, Rr) == [4] and squared_results(L, Rr) == sorted([EQ_('KA6.q', 1)[1], EQ_('KA6.q', 2)[1]]) == [-3, 4], 'KA6: 4 solves the original, -3 does not'); grid(A_[5], 4, 'KA6'); case_is('KA6', 4, -3)
for j, want in ((1, 3), (2, 2), (3, 6), (4, 8), (6, 3)):
    v = const('KB%d.q' % j, c)
    ok(v == want and CTX['KB%d' % j] == {c: want}, 'KB%d: the constant' % j); grid(B_[j - 1], v, 'KB%d' % j)
one_choice(B_[4], E_('KB5.q', 0), 'KB5', key='opts')
ok(B_[4]['opts'][1] == r'$1 + \dfrac{8}{x + 2}$', 'KB5: the marked choice is the split form')
for j, want in ((1, 4), (2, 2), (3, 7), (4, 10), (6, 6)):
    sols = solutions(*EQ_('KC%d.q' % j, 0))
    ok(sols == [want], 'KC%d: one solution' % j); grid(C_[j - 1], sols[0], 'KC%d' % j); case_is('KC%d' % j, want)
L, Rr = P_('KC5.q', 1).split('='); bad = sorted(set(solve(fraction(together(read(L) - read(Rr)))[1], x)))
set_choice(C_[4], bad, 'KC5', key='opts'); ok(bad == [-5, 8], 'KC5: the excluded values'); case_is('KC5', 8, -5)
top_, bot_ = frac_parts(P_('KD1.q', 0).split('=', 1)[1]); va, holes, ha = asymptotes(top_, bot_)
ok(len(va) == 1 and holes == [] and top_.subs(x, va[0]) == E_('KD1.exp', 2) == 7, 'KD1: one vertical asymptote'); grid(D_[0], va[0], 'KD1'); case_is('KD1', 6)
top_, bot_ = frac_parts(P_('KD2.q', 0).split('=', 1)[1])
grid(D_[1], asymptotes(top_, bot_)[2], 'KD2'); ok(EQ_('KD2.exp', 0)[1] == 4, 'KD2: the explanation')
top_, bot_ = frac_parts(P_('KD3.q', 1).split('=', 1)[1]); va, holes = gaps(top_, bot_)
ok(va == [] and holes == [1] and same(cancel(top_ / bot_), DEF_('KD3.exp', 2)) and cancel(top_ / bot_).subs(x, 0) != 0 and D_[2]['opts'] == ['a vertical asymptote', 'a hole', 'an $x$-intercept', 'a $y$-intercept'] and D_[2]['correct'] == 1,
   'KD3: the factor cancels, so the graph has a hole at 1 (not an asymptote, and not an intercept there)'); case_is('KD3', 1)
fD4 = DEF_('KD4.q', 0)
ok(limit(fD4, x, oo) == limit(fD4, x, -oo), 'KD4: one horizontal asymptote'); grid(D_[3], limit(fD4, x, oo), 'KD4'); case_is('KD4', 2)
lo, hi = E_('KE1.q', 0), E_('KE1.q', 1)
grid(E__[0], R(sum(range(lo, hi + 1)), hi - lo + 1), 'KE1')
grid(E__[1], sum(the_list(E_('KE2.q', 0), 1, median=E_('KE2.q', 1))), 'KE2')
grid(E__[2], len(range(E_('KE3.q', 0), E_('KE3.q', 1) + 1)), 'KE3')
lst = the_list(E_('KE4.q', 0), 2, total=E_('KE4.q', 1), parity=0)
grid(E__[3], med(lst), 'KE4'); ok(lst[2:4] == [E_('KE4.exp', 1), E_('KE4.exp', 2)] == [16, 18], 'KE4: the middle integers')
lst = the_list(E_('KE5.q', 0), 2, median=E_('KE5.q', 1), parity=1)
grid(E__[4], lst[-1], 'KE5'); ok(lst[3:] == [E_('KE5.exp', 0), E_('KE5.exp', 1)], 'KE5: the two odd integers above the middle')
lst = the_list(3, 1, total=E_('KE6.q', 0))
grid(E__[5], lst[0], 'KE6'); ok(lst == [E_('KE6.exp', i) for i in (1, 2, 3)], 'KE6: the three integers')
for sec_ in B.FLUENCY:
    for it in sec_['items']:
        ok(('accept' in it) != bool(it.get('mc')) and (len(it['accept']) == 1 if 'accept' in it else len(it['opts']) == 4 and len(set(it['opts'])) == 4), 'skill practice: each item is typed with one accepted form, or has four different choices')

# ---------------- SAT-STYLE PRACTICE
ok([q['type'] for q in G] == ['mc', 'ne', 'mc', 'ne', 'ne', 'mc', 'ne', 'mc', 'ne', 'mc'] and [q['ess'] for q in G] == [True, True, True, False, True, False, True, True, True, False], 'practice: formats and starred flags')
ok([q['diff'] for q in G] == ['Easy'] * 3 + ['Medium'] * 5 + ['Medium-hard'] * 2, 'practice: difficulty runs from easy to medium-hard')
L, Rr = EQ_('P1.stem', 0)
set_choice(G[0], solutions(L, Rr), 'P1'); ok(solutions(L, Rr) == [7] and squared_results(L, Rr) == [0, 7], 'P1: 7 is the solution and 0 is extraneous'); case_is('P1', 7, 0); desmos_is(G[0], 'P1.stem', 0, 'P1')
ok(U['P1.sol'].endswith('So $0$ is extraneous.') and E_('P1.trap', 0) == 7, 'P1: the solution text names the extraneous value')
sols = solutions(*EQ_('P2.stem', 0)); ok(len(sols) == 1, 'P2: one solution'); grid(G[1], sols[0], 'P2'); case_is('P2', 13)
ok(EQ_('P2.sol', 4)[0] == EQ_('P2.sol', 4)[1] == E_('P2.sol', 5) == R(1, 3), 'P2: the check')
orig = E_('P3.stem', 0); one_choice(G[2], orig, 'P3')
ok(same(E_('P3.sol', 1), fraction(together(orig))[0]) and orig.subs(x, 3) == E_('P3.sol', 5) == R(26, 8) and read(G[2]['options'][1].strip('$')).subs(x, 3) == E_('P3.sol', 6), 'P3: the top, and the check at 3')
ok(same(read(G[2]['options'][3].strip('$')) - orig, 8 / ((x - 2) * (x + 5))), 'P3: choice D is off by the sign of 4')
lst = the_list(E_('P4.stem', 0), 1, total=E_('P4.stem', 1)); grid(G[3], lst[-1], 'P4')
ok(med(lst) == EQ_('P4.sol', 2)[1] == 27 and [lst[0], lst[-1]] == [E_('P4.sol', 5), E_('P4.sol', 6)] and lst[-1] == EQ_('P4.sol', 4)[1] and len([v for v in lst if v > 27]) == 6 and 'Six integers' in U['P4.sol'] and E_('P4.trap', 0) == 27, 'P4: the middle, the count above it and the greatest')
L, Rr = EQ_('P5.stem', 0); Li, Ri = EQ_('P5.sol', 1)
sols = solutions(L, Rr); ok(sols == [4] and same(Li - Ri, L - Rr) and squared_results(Li, Ri) == [-2, 4], 'P5: 4 is the solution and -2 is extraneous'); grid(G[4], sols[0], 'P5'); case_is('P5', 4, -2); desmos_is(G[4], 'P5.stem', 0, 'P5')
ok(L.subs(x, -2) == EQ_('P5.sol', 10)[1] == E_('P5.trap', 1) == 3 and E_('P5.trap', 0) == -2, 'P5: at -2 the left side is 3')
opts6 = [read(o.strip('$').split('=', 1)[1]) for o in G[5]['options']]
va6, ha6, pt6 = EQ_('P6.stem', 0)[1], EQ_('P6.stem', 1)[1], point(P_('P6.stem', 2))
fits = [i for i, f_ in enumerate(opts6) if [v for v in solve(fraction(together(f_))[1], x)] == [va6] and limit(f_, x, oo) == ha6 and f_.subs(x, pt6[0]) == pt6[1]]
ok(fits == [1] == [G[5]['correct']] and len(set(G[5]['options'])) == 4 and (va6, ha6, pt6) == (2, -1, (6, 0)), 'P6: one choice has both asymptotes and the point')
ok(limit(opts6[0], x, oo) == 1 and solve(fraction(together(opts6[0]))[1], x) == [2] and solve(fraction(together(opts6[2]))[1], x) == [-2] and solve(fraction(together(opts6[3]))[1], x) == [6], 'P6: what the solution and the common mistake say about choices A, C and D')
ok(same(EQ_('P6.sol', 10)[0], opts6[1].subs(x, 6)) and [E_('P6.sol', 5), E_('P6.sol', 6)] == [-1, 1] and E_('P6.sol', 8) == 1, 'P6: the check and the leading coefficients')
L, Rr = EQ_('P7.stem', 0); sols = solutions(L, Rr)
ok(sols == [-3, 2] and cleared_results(L, Rr) == [-3, 2], 'P7: two solutions, neither excluded'); grid(G[6], [v for v in sols if v > 0][0], 'P7'); case_is('P7', 2, -3); desmos_is(G[6], 'P7.stem', 0, 'P7')
ok('positive solution' in U['P7.stem'] and E_('P7.trap', 0) == -3 and sorted(set(solve(fraction(together(L - Rr))[1], x))) == sorted([E_('P7.sol', 3), E_('P7.sol', 4)]), 'P7: the question asks for the positive one, and the excluded values')
L, Rr = EQ_('P8.stem', 0)
set_choice(G[7], solutions(L, Rr), 'P8'); ok(solutions(L, Rr) == [-2] and cleared_results(L, Rr) == [-2, 3], 'P8: -2 is the solution and 3 is excluded'); case_is('P8', -2, 3)
ok(L.subs(x, -2) == E_('P8.sol', 10) == Rr.subs(x, -2) == E_('P8.sol', 11), 'P8: the check at -2')
L, Rr = EQ_('P9.stem', 0); x9 = EQ_('P9.stem', 2)[1]
k9 = solve((L**2 - Rr**2).subs(x, x9), k); ok(len(k9) == 1 and satisfies(L.subs(k, k9[0]), Rr, x9) and x9 == 5, 'P9: one value of k, and 5 then satisfies the original equation'); grid(G[8], k9[0], 'P9')
ok(CTX['P9'] == {x: 5, k: 6} and solutions(L.subs(k, 6), Rr) == [5], 'P9: the audit used x = 5 and k = 6')
lst = the_list(E_('P10.stem', 0), 2, median=E_('P10.stem', 1), parity=0)
hits = [i for i, o in enumerate(G[9]['options']) if R(o.strip('$')) == lst[-1]]
ok(hits == [2] == [G[9]['correct']] and len(set(G[9]['options'])) == 4, 'P10: one correct choice, and the builder marks it')
ok(lst[5:7] == [E_('P10.sol', 2), E_('P10.sol', 3)] == [50, 52] and [lst[0], lst[-1]] == [E_('P10.sol', 7), E_('P10.sol', 8)] and EQ_('P10.sol', 6)[1] == lst[-1] == 62 and len([v for v in lst if v > 51]) == 6, 'P10: the middle integers, the ends and the count above the median')
ok(R(G[9]['options'][0].strip('$')) == 51 + 5 and all(R(G[9]['options'][i].strip('$')) % 2 == 1 for i in (1, 3)), 'P10: what the common mistake says about the other choices')

# ---------------- CHALLENGE
ok([q['type'] for q in Cq] == ['ne'] * 5 and [q['ess'] for q in Cq] == [True, True, False, False, True] and [q['diff'] for q in Cq] == ['Medium-hard'] + ['Hard'] * 4, 'challenge: formats, starred flags and difficulty')
L, Rr = EQ_('H1.stem', 0); sols = solutions(L, Rr)
ok(sols == [5], 'H1: one solution'); grid(Cq[0], sols[0], 'H1'); case_is('H1', 5, 0); desmos_is(Cq[0], 'H1.stem', 0, 'H1')
ok(same(EQ_('H1.sol', 0)[1], expand(Rr**2)) and same(EQ_('H1.sol', 0)[0], L**2) and sorted(solve(EQ_('H1.sol', 4)[0], x)) == [0, 5] and not satisfies(L, Rr, 0) and L.subs(x, 0) == 1 and Rr.subs(x, 0) == EQ_('H1.sol', 12)[1] == 3, 'H1: the first squaring, the two results, and 0 fails the check')
L, Rr = EQ_('H2.stem', 0); sols = solutions(L, Rr)
ok(sols == [-5] and cleared_results(L, Rr) == [-5, 3], 'H2: -5 is the solution and 3 is excluded'); grid(Cq[1], sols[0], 'H2'); case_is('H2', -5, 3); desmos_is(Cq[1], 'H2.stem', 0, 'H2')
ok(sorted(set(solve(fraction(together(L - Rr))[1], x))) == sorted([E_('H2.sol', 2), E_('H2.sol', 3)]) == [-3, 3] and L.subs(x, -5) == E_('H2.sol', 12) == E_('H2.sol', 13) == R(3, 4) and Rr.subs(x, -5) == E_('H2.sol', 14) and E_('H2.trap', 0) == 3, 'H2: the excluded values and the check')
f3 = DEF_('H3.stem', 1); va3, ha3 = EQ_('H3.stem', 6)[1], EQ_('H3.stem', 7)[1]
b3 = solve(fraction(f3)[1].subs(x, va3), b); a3 = solve(limit(f3, x, oo) - ha3, a)
ok(b3 == [4] and a3 == [3] and same(f3, CTX['H3']['f']) and CTX['H3'][a] == 3 and CTX['H3'][b] == 4, 'H3: a = 3 and b = 4')
grid(Cq[2], f3.subs({a: a3[0], b: b3[0]}).subs(x, 5), 'H3'); ok(E_('H3.sol', 10) == 20 and DEF_('H3.sol', 9) == 20 and P_('H3.stem', 8) == 'f(5)', 'H3: f(5) is 20')
lst = the_list(E_('H4.stem', 0), 1, total=E_('H4.stem', 1)); grid(Cq[3], lst[0], 'H4')
ok(med(lst) == EQ_('H4.sol', 2)[1] == R(51, 2) and lst[9:11] == [E_('H4.sol', 3), E_('H4.sol', 4)] and EQ_('H4.sol', 7)[1] == lst[0] == 16 and [lst[0], lst[-1]] == [E_('H4.sol', 8), E_('H4.sol', 9)] and len([v for v in lst if v < med(lst)]) == 10, 'H4: the median, the middle integers and the ends')
L, Rr = EQ_('H5.stem', 0)
none = [kv for kv in range(-40, 41) if solutions(L.subs(k, kv), Rr, grid_=[Integer(i) for i in range(-20, 31)]) == []]
ok(none == [-6], 'H5: among whole numbers from -40 to 40, only k = -6 leaves the equation with no solution'); grid(Cq[4], none[0], 'H5')
ok(same(solve(expand((L - Rr) * (x - 6)), x)[0], EQ_('H5.sol', 5)[1]) and same(cancel(L.subs(k, -6)), 1) and same(E_('H5.sol', 10), L.subs(k, -6)) and E_('H5.sol', 11) == 1 and E_('H5.sol', 12) == 3, 'H5: the result for each k, and the check')

# ---------------- EXIT
L, Rr = EQ_('X1.q', 0)
set_choice(X[0], solutions(L, Rr), 'X1', key='opts'); ok(solutions(L, Rr) == [3] and squared_results(L, Rr) == [-2, 3], 'X1: 3 is the solution and -2 is extraneous'); case_is('X1', 3, -2)
sols = solutions(*EQ_('X2.q', 0)); set_choice(X[1], sols, 'X2', key='opts'); ok(sols == [-5], 'X2: one solution'); case_is('X2', -5)
lst = the_list(E_('X3.q', 0), 1, median=E_('X3.q', 1))
hits = [i for i, o in enumerate(X[2]['opts']) if R(o.strip('$')) == sum(lst)]
ok(hits == [2] == [X[2]['correct']] and len(set(X[2]['opts'])) == 4 and EQ_('X3.exp', 0)[1] == sum(lst) == 294, 'X3: one correct choice, and the builder marks it')

# ---------------- FIGURES, read from the drawing instructions
FIG = dict(re.findall(r"\n    (\w+): \{ (.*?)(?=,?\n    \w+: \{ |\n\};)", B.FIGS_JS, re.S))
ok(list(FIG) == ['r_rad', 'r_asym', 'p6'] and B.N_FIGS == 3, 'figures: three, in page order')
ok(_rules.count('data-fig="r_rad"') == 1 and _rules.count('data-fig="r_asym"') == 1 and G[5].get('fig') == 'p6' and sum('fig' in it for it in S + G + Cq) == 1
   and _cards[0].count('data-fig="r_rad"') == 1 and _cards[3].count('data-fig="r_asym"') == 1, 'figures: each one is placed where its rule or question is')
def curves(name):
    return [eval(re.sub(r'(\d+\.\d+)', r"R('\1')", body.replace('Math.sqrt', 'sqrt')), {'x': x, 'R': R, 'sqrt': sqrt}) for body in re.findall(r"f: function\(x\) \{ return (.*?); \}", FIG[name])]
def dots(name):
    """(x, y, label) for each marked point."""
    return [(R(u_), R(v_), lab) for u_, v_, lab in re.findall(r"\{ x: (-?[\d.]+), y: (-?[\d.]+)(?:, label: '([^']*)')?", FIG[name].split('points: [')[1].split(']')[0])]
def dashed(name, kind):
    return [R(v) for v in re.findall(r"\{ %s: (-?[\d.]+)" % ('x' if kind == 'vlines' else 'y'), re.search(kind + r": \[(.*?)\]", FIG[name]).group(1))]
cv = curves('r_rad')
ok(len(cv) == 3 and same(cv[0], up) and same(cv[1], low) and same(cv[2], line_) and FIG['r_rad'].count("cls: 'dash'") == 1 and "return -Math.sqrt(x + 10); }, from: -10, to: 9, cls: 'dash'" in FIG['r_rad'], 'R1 graph: the curve, its dashed lower half and the line of Example C')
ok([(u_, v_) for u_, v_, _ in dots('r_rad')] == [(6, 4), (-1, -3)] and [point(lab.replace('−', '-')) for _, _, lab in dots('r_rad')] == [(6, 4), (-1, -3)], 'R1 graph: the two marked points and their labels')
ok(all(FIG['r_rad'].count("text: '%s'" % t) == 1 for t in ('y = √(x + 10)', 'y = −√(x + 10)', 'y = x − 2')), 'R1 graph: the three graphs are named')
lab = {t: (R(u_), R(v_)) for u_, v_, t in re.findall(r"\{ x: (-?[\d.]+), y: (-?[\d.]+), text: '([^']*)'", FIG['r_rad'])}
ok(lab['y = √(x + 10)'][1] > 0 and lab['y = −√(x + 10)'][1] < 0 and lab['y = x − 2'][1] > 4, 'R1 graph: each name sits by its own graph')
cv = curves('r_asym')
ok(len(cv) == 1 and same(cv[0], fA) and dashed('r_asym', 'vlines') == [3] and dashed('r_asym', 'hlines') == [2] and "label: 'x = 3'" in FIG['r_asym'] and "label: 'y = 2'" in FIG['r_asym'], 'R4 graph: the function of Example A with its two asymptotes, labelled')
cv = curves('p6')
ok(len(cv) == 1 and same(cv[0], opts6[1]) and dashed('p6', 'vlines') == [va6] and dashed('p6', 'hlines') == [ha6], 'P6 graph: the function of the correct choice, with the asymptotes the question names')
ok(all(cv[0].subs(x, u_) == v_ for u_, v_, _ in dots('p6')) and [(u_, v_) for u_, v_, _ in dots('p6')] == [(6, 0), (3, 3), (1, -5)] and pt6 in [(u_, v_) for u_, v_, _ in dots('p6')], 'P6 graph: every marked point is on the curve, and the point in the question is marked')
ok(all(not all(f_.subs(x, u_) == v_ for u_, v_, _ in dots('p6')) for i, f_ in enumerate(opts6) if i != 1), 'P6 graph: no other choice passes through the marked points')
ok("grid: { step: 1, label: 2, nudge: { '2': -9 } }" in FIG['p6'], 'P6 graph: a unit grid, numbered by twos')
for name, piece in (('r_rad', "cross once, at (6, 4); a dashed lower curve, y = minus the square root of (x + 10), meets the line at (-1, -3)'"), ('r_rad', "the curve y = square root of (x + 10) and the line y = x - 2 "),
                    ('r_asym', "the graph of y = (2x + 5)/(x - 3) with a dashed vertical asymptote at x = 3 and a dashed horizontal asymptote at y = 2'"),
                    ('p6', "with a dashed vertical asymptote at x = 2 and a dashed horizontal asymptote at y = -1; the graph passes through (6, 0), (3, 3) and (1, -5)'")):
    ok(FIG[name].count(piece) == 1, name + ': the description for screen readers says ' + piece)

# ---------------- THE BUILT PAGE: the sentences outside the question data that count rules, sections and questions
import contextlib, io, tempfile
_tmp = os.path.join(tempfile.mkdtemp(prefix='verify_radical_rational_'), 'sheet.html')
with contextlib.redirect_stdout(io.StringIO()):
    B.build(_tmp)
PAGE = B.series_links.strip(open(_tmp, encoding='utf-8').read())          # the page without the links between sheets (verify_series_links.py checks those)
os.remove(_tmp); os.rmdir(os.path.dirname(_tmp))
def page_has(text, what, times=1):
    ok(PAGE.count(text) == times, what + ': the built page prints ' + text)
page_has('<title>SAT Math: Radical and Rational Equations</title>', 'title'); page_has('<h1>SAT Math: Radical and Rational Equations</h1>', 'heading')
page_has('>1. Equation Rules</button>', 'tab 1 name'); page_has('<h2>Radical and rational rules</h2>', 'tab 1 heading')
page_has("var RK_RULE_KEY = 'sat-radical-rational-sheet:rule';", 'saved answers key'); ok('sat-linear-sheet' not in PAGE and 'sat-polynomials-sheet' not in PAGE, 'no other sheet\'s key')
page_has("(i === 2 ? 'That was the last starred step. The next two cover ideas that come up less often.' : '')", 'hint after the last starred step')
ok(B.LAST_STARRED_STEP_INDEX == 2 and [s_['ess'] for s_ in S] == [True, True, True, False, False] and B.RULES.count('<div class="ref-rule ess">') == 3, 'three starred rules, and the first three steps are the starred ones')
page_has('Step 1 of 5', 'step count'); ok(len(S) == 5 and all(s_['name'].startswith('Rule %d: ' % (i + 1)) and s_['name'].split(': ', 1)[1] == U['R%d.name' % (i + 1)] for i, s_ in enumerate(S)), 'five steps, each named after its rule')
says(B.TAB3_TOOLBAR, 'Sections A to C use the starred rules, and sections D and E cover the unstarred ones.', 'skill practice intro: sections')
ok([sec_['sec'] for sec_ in B.FLUENCY] == ['A. ' + U['R1.name'].split(':')[0], 'B. ' + U['R2.name'].split(':')[0], 'C. ' + U['R3.name'].split(':')[0], 'D. ' + U['R4.name'], 'E. ' + U['R5.name']], 'skill practice: each section is named after its rule')
ok(all(len(it['accept']) == 1 and re.fullmatch(r'-?\d+', it['accept'][0]) for sec_ in B.FLUENCY for it in sec_['items'] if 'accept' in it) and 'Type each answer as a number.' in B.TAB3_TOOLBAR, 'skill practice intro: every typed answer is a whole number')
says(B.TAB4_INTRO, 'Ten SAT-style questions', 'practice intro'); ok(len(G) == 10, 'ten practice questions'); says(B.TAB4_INTRO, 'One includes a graph.', 'practice intro: graphs')
says(B.TAB5_INTRO, 'These five questions build on the practice set', 'challenge intro'); ok(len(Cq) == 5 and len(X) == 3, 'five challenge questions and three exit questions')
says(B.TAB5_INTRO, '(two radicals, a denominator that factors, constants found from two asymptotes, a median that is not in the list, an equation with no solution)', 'challenge intro: the second idea of each question, in order')
says(B.TAB5_INTRO, 'the ones marked <em>extra</em> lean on the unstarred rules', 'challenge intro: extras'); ok(sum(1 for c_ in Cq if not c_['ess']) == 2 and not any('extras' in c_ for c_ in Cq), 'challenge: two questions use unstarred rules')
says(U['intro'], 'Rule 1 covers radical equations. Rules 2 and 3 cover rational expressions and rational equations. Rules 4 and 5 add two topics that come up less often: asymptotes and consecutive integers.', 'rules intro: what each rule covers')
for name in ('TAB2_INTRO', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
    ok(B.nw(getattr(B, name)) in PAGE, name + ' is on the page')
page_has(B.TAB3_TOOLBAR, 'skill practice intro is on the page')
# Links to SAT Math sheets are labelled with the topic, never with a number (the file names keep their old numbers).
for url, label in ((B.QUAD_URL, 'Quadratics'), (B.FUNC_URL, 'Functions'), (B.DESMOS1_URL, 'SAT Desmos 1: Core Moves'), (B.DESMOS2_URL, 'SAT Desmos 2: Next Steps'), (B.NEXT_URL, B.NEXT_TITLE)):
    ok(PAGE.count('<a href="' + url + '"') >= 1 and len(re.findall('<a href="' + re.escape(url) + r'"[^>]*>' + re.escape(label) + r'(?: &#8594;)?</a>', PAGE)) == PAGE.count('<a href="' + url + '"') and url.startswith(B.SITE) and url.endswith('.html'), 'link: ' + label)
    target = os.path.join(B.ROOT, url[len(B.SITE):])
    if os.path.exists(os.path.join(B.ROOT, 'test-prep', 'sat', 'SAT-Math-2-Quadratics.html')):      # in the library (not in a bare copy of this folder)
        ok(os.path.exists(target), 'link target exists: ' + url[len(B.SITE):])
ok(not re.search(r'SAT Math \d', PAGE), 'the page names no SAT Math sheet by number')
ok((B.NEXT_URL, B.NEXT_TITLE) == (B.SITE + 'test-prep/sat/SAT-Math-17-Studies-and-Margin-of-Error.html', 'Studies and Margin of Error'), 'the next sheet in the work-through order')
page_has('Ready for the next topic? Continue the series with <a href="' + B.NEXT_URL + '" ' + B.A_STYLE + '>' + B.NEXT_TITLE + ' &#8594;</a></p>\n        </div>', 'exit card: it ends with the link to the next sheet')
ok(PAGE.count('Ready for the next topic?') == 1, 'exit card: one link forward')
# the Desmos badges: which rule carries which move, and the move names as the Desmos sheets print them
BADGES = [re.findall(r'<a class="dz-badge" href="([^"]*)#move-(\d+)"[^>]*title="([^"]*)"', card.split('</div>', 1)[0]) for card in _cards]
ok(BADGES == [[(B.DESMOS1_URL, '3', 'SAT Desmos 1: Core Moves, Move 3: Intersections solve systems, and many single equations')],
              [(B.DESMOS2_URL, '4', 'SAT Desmos 2: Next Steps, Move 4: Match two expressions for every x')],
              [(B.DESMOS1_URL, '3', 'SAT Desmos 1: Core Moves, Move 3: Intersections solve systems, and many single equations')],
              [(B.DESMOS1_URL, '1', 'SAT Desmos 1: Core Moves, Move 1: Type it the way the test prints it')], []], 'Desmos badges: Rules 1 to 4 each carry one, Rule 5 has none')
ok(PAGE.count('class="dz-badge"') == 5 and PAGE.count('.dz-badge { display: inline-flex;') == 1 and B.RULES.count(B.DZ_LEGEND) == 1, 'Desmos badges: four links and the legend sample, with their style rule')
ok(all(('Desmos route:' in U['R%d.note' % i]) for i in (1, 2, 3, 4)) and 'Desmos' not in U['R5.note'], 'each rule with a badge explains its Desmos route in its note')
ok(chr(8212) not in PAGE, 'no em dash on the page')
ok(PAGE.count('data-fig="') == 2 and '"fig": "p6"' in PAGE, 'the page places all three figures')

# ---------------- Sentences that restate a number, a step or a pattern (added after the first planted-error run)
def nums(text):
    """The plain numbers a text prints as their own formula, such as $15$ or $-3$."""
    return [R(p_) for p_ in (mt.group(1) or mt.group(2) for mt in MATH.finditer(text)) if re.fullmatch(r'-?\d+(?:\.\d+)?', p_)]
for uid_, q_ in [('S%d' % (i + 1), s_['prob']) for i, s_ in enumerate(S)] + [('P%d' % (i + 1), q['stem']) for i, q in enumerate(G)] + [('H%d' % (i + 1), q['stem']) for i, q in enumerate(Cq)]:
    sol_ = U[uid_ + '.sol']
    ok(sol_.startswith('<strong>Given:</strong> '), uid_ + ': the solution starts with what is given')
    given = sol_[len('<strong>Given:</strong> '):].split('<br>')[0]
    if uid_ not in ('S3', 'P7', 'P8', 'H2', 'H5', 'S1'):           # these name excluded values or a detail worked out from the question, checked above
        ok(all(v in nums(q_) for v in nums(given)), uid_ + ': each number in the Given line is in the question')
    labels = re.findall(r'<strong>Step (\d+): ', sol_)
    ok(labels == [str(i + 1) for i in range(len(labels))], uid_ + ': the steps are numbered in order')
ok(nums(U['S1.sol'].split('<br>')[0]) == [3] and same(EQ_('S1.prob', 0)[0] - sqrt(2*x + 2), 3), 'S1: the Given line names the number added to the radical')
# the zeros that the text names as "a denominator of 0": each sentence, word for word
for uid_, piece in (('R3.lead', 'A result that makes a denominator of the original equation $0$ is not a solution, because division by $0$ is undefined.'),
                    ('R3.row3', 'set each denominator equal to $0$.'), ('R3.row4', 'a fraction equal to $0$ | the top is $0$ and the bottom is not'),
                    ('R3.B', 'Neither value makes a denominator $0$, so both are solutions.'), ('R3.C', 'That value makes the denominator $0$, so the equation has no solution.'),
                    ('R3.D', 'The top is $0$ when $x = 5$ or $x = -5$. The bottom is $0$ when $x = 5$, so that value is excluded.'),
                    ('R4.lead', 'A rational function is undefined where its denominator is $0$.'), ('R4.row1', 'set the denominator equal to $0$ and solve'),
                    ('R4.row2', 'a value of $x$ where the bottom is $0$ and the top is not'), ('R4.C', 'the denominator is not $0$ for any real number $x$'),
                    ('M6', '$x = 6$ makes it $0$.'), ('S3.rule', 'a value that makes a denominator $0$ is excluded'), ('S3.say', 'write down the values of $x$ that make a denominator $0$.'),
                    ('S3.trap', 'At $x = 2$ the first fraction divides by $0$'), ('S4.rule', 'vertical asymptote: the bottom is $0$ and the top is not'),
                    ('S4.say', 'set the denominator equal to $0$.'), ('S4.sol', 'The top is $-13$ there, not $0$, so $a = -3$.'), ('S4.trap', 'The denominator $2x + 6$ is $0$ at $x = -3$.'),
                    ('S4.micro.exp', 'The denominator $x - 9$ is $0$ at $x = 9$.'), ('KC5.exp', 'Set each denominator equal to $0$:'), ('KD1.exp', 'The denominator is $0$ at $x = 6$, and the top is $7$ there.'),
                    ('KD4.exp', 'the fraction is close to $0$, so $y$ is close to $7$.'), ('P6.sol', 'The denominator has to be $0$ at $x = 2$.'), ('P7.sol', 'so $x$ cannot be $0$ or $-1$.'),
                    ('P8.trap', 'At $x = 3$ both fractions divide by $0$'), ('H2.trap', 'it makes two denominators of the original equation $0$.'), ('H3.sol', 'The denominator $x - b$ is $0$ at $x = 4$, so $b = 4$.'),
                    ('H3.trap', 'The denominator is $0$ when $x = b$')):
    says(U[uid_], piece, uid_)
# Rule 1
ok(same(EQ_('R1.D', 2)[0], EQ_('R1.D', 1)[0]**2) and EQ_('R1.D', 2)[1] == EQ_('R1.D', 1)[1]**2 and P_('R1.row5', 2) == 'x^2', 'R1 Example D and row 5: the squared equation is the square of each side')
ok(same(EQ_('R1.B', 1)[0], EQ_('R1.B', 0)[0]**2) and same(EQ_('R1.B', 1)[1], expand(EQ_('R1.B', 0)[1]**2)) and same(EQ_('R1.B', 2)[0], expand(EQ_('R1.B', 1)[1] - EQ_('R1.B', 1)[0])) and same(expand(EQ_('R1.B', 3)[0]), EQ_('R1.B', 2)[0]), 'R1 Example B: each line follows from the one before')
ok(same(EQ_('R1.A', 1)[0], EQ_('R1.A', 0)[0]**2) and EQ_('R1.A', 1)[1] == EQ_('R1.A', 0)[1]**2 and EQ_('R1.A', 3)[0] == sqrt(3*8 + 1), 'R1 Example A: the squared equation and the check')
# Rule 2 and its mistakes: the mistaken value is the one the slip produces
t_, b_ = frac_parts(P_('R2.row3', 0)); ok(R(t_.subs(x, 0), b_.subs(x, 0)) == E_('R2.row3', 1) and P_('R2.row3', 2) == 'x', 'R2 row 3: 3 is what cancelling the x terms would give')
t_, b_ = frac_parts(P_('M4', 0)); t2_, b2_ = frac_parts(P_('M4', 2).split('=')[0])
ok(R(t_.subs(x, 0), b_.subs(x, 0)) == E_('M4', 1) and same(b2_, b_) and same(cancel(t2_ / b2_), E_('M4', 1)), 'M4: 4 is what cancelling the x terms would give, and the second fraction does equal 4')
ok(same(E_('M5', 1), R(1 + 1) / (x + 3)) and same(E_('M2', 2), x**2 + 3**2) and same(E_('M7', 3), (5 - 2 - x) / x) and same(E_('M7', 1), E_('M7', 0)), 'M2, M5, M7: each mistaken form is the one the slip produces')
ok(E_('M1', 6) == -EQ_('M1', 5)[1] == -4 and EQ_('M1', 5)[0] == sqrt(-4 + 20) and same(EQ_('M1', 1)[0], expand(EQ_('M1', 0)[1]**2 - EQ_('M1', 0)[0]**2)), 'M1: the squared equation, and the check of -4')
ok([same(v, w) for v, w in zip(uneven, (n, n + 1, n + 3))] == [True] * 3, 'M8: the uneven list')
# Rule 3
ok(same(E_('R3.C', 1), fraction(together(read(P_('R3.C', 0).split('=')[0])))[1]) and same(expand(EQ_('R3.C', 2)[0] - EQ_('R3.C', 2)[1]), expand((read(P_('R3.C', 0).split('=')[0]) - read(P_('R3.C', 0).split('=')[1])) * (x - 4)).subs(x, x)) , 'R3 Example C: the multiplier is the denominator, and the cleared equation follows')
L, Rr = EQ_('R3.B', 0); ok(same(cancel((L - Rr) * E_('R3.B', 1)), EQ_('R3.B', 2)[0] - EQ_('R3.B', 2)[1]) and same(expand(EQ_('R3.B', 2)[1] - EQ_('R3.B', 2)[0]), EQ_('R3.B', 3)[0]), 'R3 Example B: the cleared equation and the quadratic follow')
L, Rr = EQ_('R3.A', 0); ok(same(cancel((L - Rr) * (x - 2) * (x + 4)), EQ_('R3.A', 1)[0] - EQ_('R3.A', 1)[1]) and same(expand(EQ_('R3.A', 1)[0]), EQ_('R3.A', 2)[0]) and same(expand(EQ_('R3.A', 1)[1]), EQ_('R3.A', 2)[1]) and EQ_('R3.A', 4) == (R(3, 11 - 2), R(5, 11 + 4)), 'R3 Example A: cross-multiplying, expanding and the check')
ok(same(EQ_('R3.row5', 2)[0] - EQ_('R3.row5', 2)[1], cancel((EQ_('R3.row5', 1)[0] - EQ_('R3.row5', 1)[1]) * x)), 'R3 row 5: the cleared equation')
# Rule 4: the functions in the two horizontal-asymptote rows have the degrees their labels name
t_, b_ = frac_parts(P_('R4.row4', 0).split('=', 1)[1]); ok(Poly(t_, x).degree() == Poly(b_, x).degree() == 1 and 'same degree' in U['R4.row4'], 'R4 row 4: same degree on the top and the bottom')
t_, b_ = frac_parts(P_('R4.row5', 1).split('=', 1)[1]); ok(Poly(t_, x).degree() < Poly(b_, x).degree() and 'larger degree on the bottom' in U['R4.row5'], 'R4 row 5: larger degree on the bottom')
# Rule 5
ok([E_('R5.lead', i) for i in (0, 1, 2)] == run(14, 3) and E_('R5.lead', 3) == 2 and [same(E_('R5.row1', i), n + j) for i, j in enumerate((0, 1, 2, 0, 2, 4))] == [True] * 6, 'R5: the opening list is consecutive, and the algebra row has steps of 1 and of 2')
ok(nums(U['R5.A'])[:2] == [14, 22] and nums(U['R5.B'])[:2] == [7, 161] and nums(U['R5.C'])[:2] == [8, 40] and nums(U['R5.D'])[0] == 78, 'R5 examples: the numbers each one starts from')
# Steps
ok(same(EQ_('S1.sol', 2)[0], EQ_('S1.sol', 1)[0]**2) and same(EQ_('S1.sol', 2)[1], expand(EQ_('S1.sol', 1)[1]**2)) and same(EQ_('S1.sol', 3)[0], expand(EQ_('S1.sol', 2)[1] - EQ_('S1.sol', 2)[0])) and same(expand(EQ_('S1.sol', 4)[0]), EQ_('S1.sol', 3)[0])
   and PS_('S1.sol')[5:8] == ['x = 7', 'x = 1', 'x = 7'] and PS_('S1.sol')[9] == 'x = 1' and EQ_('S1.sol', 8)[0] == sqrt(2*7 + 2) + 3 and EQ_('S1.sol', 10)[0] == sqrt(2*1 + 2) + 3 and E_('S1.sol', 11) == 1, 'S1: each line follows from the one before, and each check uses its own value')
ok(same(E_('S2.sol', 0), fraction(together(orig_ := E_('S2.prob', 0)))[1]) and same(E_('S2.trap', 1), 2 * (x - 1)) and same(EQ_('S2.micro.exp', 0)[0], frac_parts(P_('S2.micro.q', 0).split('=')[0])[0]) and same(E_('S2.micro.exp', 1), x + 7) and same(E_('S2.micro.exp', 2), x - 7), 'S2: the common denominator, and the quick check\'s factors')
L, Rr = EQ_('S3.prob', 0)
ok([same(E_('S3.sol', i), w) for i, w in ((0, x - 2), (1, x), (2, x*(x - 2)), (6, x*(x - 2)))] == [True] * 4 and same(cancel((L - Rr) * x * (x - 2)), EQ_('S3.sol', 7)[0] - EQ_('S3.sol', 7)[1]) and same(expand(EQ_('S3.sol', 7)[0] - 4), EQ_('S3.sol', 8)[0]) and same(expand(EQ_('S3.sol', 9)[0]), EQ_('S3.sol', 8)[0])
   and PS_('S3.sol')[10:14] == ['x = -3', 'x = 2', 'x = 2', 'x = -3'] and PS_('S3.trap')[:2] == ['x = 2', 'x = 2'], 'S3: the denominators, each line of the solution, and which value is excluded')
ok(same(cancel((EQ_('S3.micro.q', 0)[0] - 2) * (x + 1)), EQ_('S3.micro.exp', 1)[0] - EQ_('S3.micro.exp', 1)[1]) and same(E_('S3.micro.exp', 0), x + 1), 'S3 quick check: the cleared equation')
ok(same(EQ_('S4.sol', 0)[0], frac_parts(P_('S4.prob', 1).split('=', 1)[1])[1]) and EQ_('S4.sol', 1) == (x, -3) and EQ_('S4.sol', 7)[1] == 2 and same(E_('S4.trap', 1), EQ_('S4.sol', 0)[0]) and EQ_('S4.trap', 3) == (x, -3) and EQ_('S4.trap', 0) == (x, 3) and same(E_('S4.micro.exp', 0), x - 9), 'S4: the denominator, its zero, and the slip named as the common mistake')
ok(nums(U['S5.sol'])[:6] == [15, 42, 42, 14, 7, 7] and nums(U['S5.trap']) == [15, 8, 14, 7] and EQ_('S5.trap', 2) == (14, 14) and EQ_('S5.sol', 6)[0] == 49, 'S5: the numbers the solution and the common mistake restate')

# =====================================================================================================
# Layer 3: fingerprints of every piece of text, as last read and checked.
# =====================================================================================================
def fingerprint(text):
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:8]
PRINTS = {uid: fingerprint(text) for uid, text in UNITS.items()}
PRINTS.update({'fig.' + name: fingerprint(spec) for name, spec in FIG.items()})
for _i, _it in enumerate(S + [it for sec in B.FLUENCY for it in sec['items']] + G + Cq + [e_ for c_ in Cq for e_ in c_.get('extras', [])] + X):
    PRINTS['key.%d' % _i] = fingerprint(repr((_it.get('accept'), _it.get('correct'), _it.get('desmos'), _it.get('diff'), _it.get('ess'), _it.get('micro', {}).get('accept'))))
if '--fingerprints' in sys.argv:
    print('FINGERPRINTS = {')
    _items = list(PRINTS.items())
    for _i in range(0, len(_items), 6):
        print('    ' + ' '.join('%r: %r,' % kv for kv in _items[_i:_i + 6]))
    print('}')
    sys.exit(0)
FINGERPRINTS = {
    'intro': 'baae63a7', 'R1.name': 'cbb604e5', 'R1.lead': '682b4bab', 'R1.row1': 'a3b01082', 'R1.row2': '50444cbb', 'R1.row3': '59af60f5',
    'R1.row4': '6a13fa0d', 'R1.row5': 'a3f176ae', 'R1.A': '5954c7e7', 'R1.B': '0b5d3653', 'R1.C': '6334d3d1', 'R1.D': '22c63a2c',
    'R1.note': 'f513cab2', 'R2.name': '18c7945f', 'R2.lead': 'a29d117c', 'R2.row1': 'ac26965f', 'R2.row2': '31a0541b', 'R2.row3': 'cede83b3',
    'R2.row4': '073688a3', 'R2.row5': '3c2e2cb7', 'R2.A': '73f38c3c', 'R2.B': 'fc6a0d94', 'R2.C': '6ff11d8a', 'R2.D': 'bd982898',
    'R2.note': '3ff59e7d', 'R3.name': 'cdbbafbc', 'R3.lead': '79a57856', 'R3.row1': '290ed276', 'R3.row2': '372e2f12', 'R3.row3': '6323057e',
    'R3.row4': '7951df9b', 'R3.row5': 'd17e7ce8', 'R3.A': 'c40db4a4', 'R3.B': '4d273fee', 'R3.C': '62034325', 'R3.D': '6b72ca09',
    'R3.note': '9174bb02', 'R4.name': '71b36668', 'R4.lead': '3ec991c3', 'R4.row1': '13f572ac', 'R4.row2': '27abcfc1', 'R4.row3': 'a4322062',
    'R4.row4': '530a64e4', 'R4.row5': 'dce74b0e', 'R4.row6': '29880ae3', 'R4.A': '5d2492a7', 'R4.B': '06442f54', 'R4.C': '5360306f',
    'R4.note': '4699d927', 'R5.name': 'cd5dbe22', 'R5.lead': 'e1179f55', 'R5.row1': '2245b5b5', 'R5.row2': 'bd91d45a', 'R5.row3': '1dfe1467',
    'R5.row4': '2969cecb', 'R5.row5': '175d1bf3', 'R5.A': '8e17ae2d', 'R5.B': '585c4567', 'R5.C': 'fc07c308', 'R5.D': 'cc408582',
    'R5.note': '82d057b8', 'M1': 'cc60b89f', 'M2': '0945952e', 'M3': '017d9df7', 'M4': '82e5ccf6', 'M5': '2dc7cc41',
    'M6': '1ce62a89', 'M7': '0cf5fabb', 'M8': 'd817df5a', 'M9': '5a3e2363', 'S1.name': '728c09cb', 'S1.rule': 'f171417a',
    'S1.say': 'e561f21d', 'S1.prob': '2324b59e', 'S1.sol': '7f2f2127', 'S1.trap': '72d117fb', 'S1.micro.q': '228123ce', 'S1.micro.exp': '24b0974c',
    'S2.name': 'd6342df3', 'S2.rule': '69f7a65d', 'S2.say': '4ea4e4c7', 'S2.prob': 'bf3b90f4', 'S2.sol': '88122973', 'S2.trap': '9635c60e',
    'S2.micro.q': 'a2f84229', 'S2.micro.exp': '74f57c66', 'S3.name': 'd4364d9a', 'S3.rule': 'e4e6a1b9', 'S3.say': '07ae3720', 'S3.prob': '91085a6e',
    'S3.sol': 'fdfba1a4', 'S3.trap': '44d1386b', 'S3.micro.q': '805ad30e', 'S3.micro.exp': '2ab34991', 'S4.name': 'c43a9e0b', 'S4.rule': '90264a6d',
    'S4.say': 'a40cb6fd', 'S4.prob': 'd9e9be1d', 'S4.sol': '6e8573d4', 'S4.trap': '43fdfd10', 'S4.micro.q': '040545b3', 'S4.micro.exp': '34ec4634',
    'S5.name': '875d5609', 'S5.rule': '931f9523', 'S5.say': '2cdccbf2', 'S5.prob': '49f1084c', 'S5.sol': '3b34fe35', 'S5.trap': 'ab7af8b3',
    'S5.micro.q': '68a347c7', 'S5.micro.exp': '3e18ee13', 'KA.sec': '36a95428', 'KA1.q': 'ce529929', 'KA1.exp': 'b0faab8e', 'KA2.q': 'd5b91811',
    'KA2.exp': '9afc8a58', 'KA3.q': '2acb0372', 'KA3.exp': 'a29b12ef', 'KA4.q': 'a2ef537a', 'KA4.exp': '8a1d3574', 'KA4.opt0': 'afc6c457',
    'KA4.opt1': 'b58b5a8c', 'KA4.opt2': '16e018ec', 'KA4.opt3': '86d2c897', 'KA5.q': 'cda621d8', 'KA5.exp': '12c56077', 'KA6.q': '13f1ecd5',
    'KA6.exp': '3fc3fae8', 'KB.sec': '2376b8da', 'KB1.q': '282aa3fb', 'KB1.exp': '7f2c550e', 'KB2.q': '3f8ac333', 'KB2.exp': '7b55966f',
    'KB3.q': '756e5bac', 'KB3.exp': '83c9b058', 'KB4.q': '079db283', 'KB4.exp': '6fccabe8', 'KB5.q': 'f6507c66', 'KB5.exp': '5418f611',
    'KB5.opt0': '79069377', 'KB5.opt1': 'e81709dd', 'KB5.opt2': '2173aeea', 'KB5.opt3': '788f77c1', 'KB6.q': 'd56da1d5', 'KB6.exp': '389ac293',
    'KC.sec': 'ec610594', 'KC1.q': 'a60a7b67', 'KC1.exp': '5f18f955', 'KC2.q': 'b7bd1b08', 'KC2.exp': 'e4459e61', 'KC3.q': '2d6fb0fe',
    'KC3.exp': '097212a7', 'KC4.q': 'fc7772aa', 'KC4.exp': '7b147d54', 'KC5.q': 'cae31dd9', 'KC5.exp': 'e554774c', 'KC5.opt0': 'e63cc693',
    'KC5.opt1': 'ac200362', 'KC5.opt2': '8dc48ee0', 'KC5.opt3': '14395196', 'KC6.q': '6a79f2c7', 'KC6.exp': '9c2f0b0a', 'KD.sec': 'cdb13f58',
    'KD1.q': '6d287a54', 'KD1.exp': 'dfda27aa', 'KD2.q': 'f51e6a7e', 'KD2.exp': 'd1b11a73', 'KD3.q': '56748557', 'KD3.exp': '7e33bc4f',
    'KD3.opt0': 'e20398fb', 'KD3.opt1': 'a8b68345', 'KD3.opt2': '32f16b72', 'KD3.opt3': '990d3a12', 'KD4.q': 'dfcb222b', 'KD4.exp': '1095eae7',
    'KE.sec': 'b6bc59ff', 'KE1.q': '0bc8d58f', 'KE1.exp': 'a3854df4', 'KE2.q': '9eb5bfbc', 'KE2.exp': '15a3efd2', 'KE3.q': 'ab358f41',
    'KE3.exp': '326f6afe', 'KE4.q': '75ece4a1', 'KE4.exp': 'cd405cab', 'KE5.q': '40598c38', 'KE5.exp': 'ba65a47f', 'KE6.q': 'e6c3d2aa',
    'KE6.exp': 'd1ed7289', 'P1.stem': '49c6fede', 'P1.sol': '4a31a0c4', 'P1.trap': 'f61bbfbc', 'P1.opt0': 'b1dd82e3', 'P1.opt1': '61082125',
    'P1.opt2': '9b04bc22', 'P1.opt3': '0e6ffbaf', 'P2.stem': '55e47fd9', 'P2.sol': 'def70f6e', 'P2.trap': 'feda64ea', 'P2.label': '7dc22e8e',
    'P3.stem': '3d0dfbf1', 'P3.sol': '37a87a5f', 'P3.trap': '9e533eeb', 'P3.opt0': '7b5a2567', 'P3.opt1': 'e641fd43', 'P3.opt2': 'f3d93152',
    'P3.opt3': '0a397292', 'P4.stem': '03e25658', 'P4.sol': '36fc5919', 'P4.trap': '99708b56', 'P4.label': '2fd77f02', 'P5.stem': '9bca6de3',
    'P5.sol': 'fd04b6af', 'P5.trap': '27604732', 'P5.label': '7dc22e8e', 'P6.stem': '9d8f540d', 'P6.sol': '53d55a56', 'P6.trap': '3782ac7e',
    'P6.opt0': 'acce491a', 'P6.opt1': '7ea403d8', 'P6.opt2': '4e833022', 'P6.opt3': '92edaf7b', 'P7.stem': '0617c02e', 'P7.sol': 'd54a80f0',
    'P7.trap': 'c02206e8', 'P7.label': '7dc22e8e', 'P8.stem': '257e288b', 'P8.sol': '595c4f52', 'P8.trap': '9bbb6068', 'P8.opt0': 'f469ef04',
    'P8.opt1': '50ff23a7', 'P8.opt2': '2c5148c6', 'P8.opt3': '0e6ffbaf', 'P9.stem': '0faaf5df', 'P9.sol': 'da419e1f', 'P9.trap': '71f471d3',
    'P9.label': '105e6663', 'P10.stem': '62c46e06', 'P10.sol': 'c1016ad2', 'P10.trap': '31d38da5', 'P10.opt0': '6392be3c', 'P10.opt1': '4b14ef56',
    'P10.opt2': '3e67376d', 'P10.opt3': '848ec5b5', 'H1.stem': '5f6d1ed8', 'H1.sol': '60400cc9', 'H1.trap': '13ba3cfc', 'H1.label': '7dc22e8e',
    'H2.stem': '5590dcd1', 'H2.sol': '9fc3be81', 'H2.trap': '637d010a', 'H2.label': '7dc22e8e', 'H3.stem': '5adcb573', 'H3.sol': 'f02be9ce',
    'H3.trap': '607d983e', 'H3.label': '61e59b2d', 'H4.stem': '1dbafb63', 'H4.sol': '7a1a5cbd', 'H4.trap': 'ed980056', 'H4.label': '7da938bb',
    'H5.stem': '34d9178d', 'H5.sol': '26d24a48', 'H5.trap': '54ca3293', 'H5.label': '105e6663', 'X1.q': '8708c9db', 'X1.exp': '52bb9a84',
    'X1.opt0': '62a76677', 'X1.opt1': '7cde695f', 'X1.opt2': '2c5148c6', 'X1.opt3': 'b059ba20', 'X2.q': 'dd122ac3', 'X2.exp': 'fee47a98',
    'X2.opt0': 'a526e44e', 'X2.opt1': '0b31b51d', 'X2.opt2': '7cde695f', 'X2.opt3': '79069377', 'X3.q': 'ee1d965b', 'X3.exp': '2abc2388',
    'X3.opt0': '8c7f6c79', 'X3.opt1': 'b554c3eb', 'X3.opt2': '5ae12657', 'X3.opt3': 'b8611fb1', 'TAB2_INTRO': '22853eeb', 'TAB3_TOOLBAR': '65aa4b3b',
    'TAB4_INTRO': 'caf6f3f6', 'TAB5_INTRO': 'e5d50c6d', 'TAKEAWAY_PROMPT': 'f50e36e6', 'fig.r_rad': 'c7a0c86d', 'fig.r_asym': 'a238d823', 'fig.p6': 'a310038d',
    'key.0': '6c2d2e7b', 'key.1': 'b01fe8d8', 'key.2': 'e832db61', 'key.3': 'f2979c7f', 'key.4': '56e52585', 'key.5': '2f26e0d8',
    'key.6': '4ae11de8', 'key.7': '544a9327', 'key.8': '6bf456d8', 'key.9': '5d0827ec', 'key.10': '5d0827ec', 'key.11': 'ab265a2d',
    'key.12': '7907fa73', 'key.13': '40319953', 'key.14': '142789f5', 'key.15': 'da40ab7a', 'key.16': 'ab265a2d', 'key.17': '5d0827ec',
    'key.18': '7907fa73', 'key.19': '20d02fa5', 'key.20': '519dea01', 'key.21': 'd4ee56fb', 'key.22': '40319953', 'key.23': '40319953',
    'key.24': '5d0827ec', 'key.25': 'da40ab7a', 'key.26': '20d02fa5', 'key.27': '4b2af4b9', 'key.28': 'b40a6a99', 'key.29': '87fff065',
    'key.30': 'a8828c4f', 'key.31': 'f2884c4e', 'key.32': 'e0ef9f15', 'key.33': '6ea3ae07', 'key.34': '6918dc74', 'key.35': '311d2c80',
    'key.36': '2b5dd86e', 'key.37': '82e7e93f', 'key.38': '0efba84f', 'key.39': '48262137', 'key.40': '87379298', 'key.41': '0b9bb31d',
    'key.42': 'd3275d7c', 'key.43': '62f9b31c', 'key.44': '179db78e', 'key.45': '4e65f1d0', 'key.46': '60371c9d', 'key.47': '387f7e23',
    'key.48': 'da40ab7a', 'key.49': '6bf456d8', 'key.50': 'd4ee56fb',
}
if os.environ.get('VERIFY_NO_FINGERPRINTS') != '1':
    ok(sorted(FINGERPRINTS) == sorted(PRINTS), 'fingerprints: the table lists every piece of text on the page, and nothing else')
    for _uid, _fp in PRINTS.items():
        ok(FINGERPRINTS.get(_uid) == _fp, 'the text of %s changed since it was last checked. Re-check its numbers, then update FINGERPRINTS (see the note at the top). It now reads: %s' % (_uid, UNITS.get(_uid, '(figure or answer key)')[:300]))

print('verify_radical_rational: %d checks passed' % n_checks)
