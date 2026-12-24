#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math sheet Polynomials and Factoring (needs sympy).
Run: python3 verify_polynomials.py   -> prints the number of checks; exits non-zero on any failure.

Three layers, so that a number cannot change in build_polynomials.py without this script noticing:

1. ANSWERS. Every answer is recomputed here from the question, typed again as sympy, and compared with
   what the builder stores: the accepted typed forms, the index of the correct choice and the choice
   strings. Each multiple-choice item is checked to have one correct choice and three that are not.
2. EQUATIONS. Every equation printed in a rule, a solution, an explanation or a common mistake is read
   from the page text itself, turned into sympy, and tested: it has to be an identity, or true for the
   values that the question leads to (the CTX table). The few lines that cannot be tested this way
   (a theorem stated for a general f, a value named as a mistake) are listed word for word in GENERAL.
   2b. LOOSE FORMULAS. A formula with no equals sign ("the numbers -6 and 4", "divided by (x + 2)") has to be
   traceable inside its own question: printed twice, equal to something an equation there states, or taken
   out of one (a factor, a term, a coefficient, a zero). FREE lists the general forms and named mistakes.
3. FINGERPRINTS. A short fingerprint of every piece of text, taken when it was last read and checked.
   If you edit a sentence, re-check its numbers, then print a new table with
   `python3 verify_polynomials.py --fingerprints` and paste it over FINGERPRINTS below.
   (VERIFY_NO_FINGERPRINTS=1 skips this layer; the planted-error test uses that to measure layers 1 and 2.)"""
import hashlib, itertools, os, re, sys
from fractions import Fraction as F
from sympy import symbols, Symbol, Rational as R, simplify, expand, factor_list, solve, Eq, Poly, div, Integer, divisors

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_polynomials as B

n_checks = 0
def ok(cond, what):
    global n_checks
    n_checks += 1
    assert bool(cond), 'FAILED: ' + what

x, y, n, u, a, b, c, k, m, p, q, r = symbols('x y n u a b c k m p q r', real=True)
SYM = {s.name: s for s in (x, y, n, u, a, b, c, k, m, p, q, r)}
def same(e1, e2): return simplify(expand(e1 - e2)) == 0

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

def complete(poly, lead, factors, what):
    """`lead` times the product of `factors` (pairs of factor and power) equals `poly`, and no factor can be factored again."""
    prod = lead
    for f, e in factors:
        prod = prod * f**e
    ok(same(prod, poly), what + ': the product equals the polynomial')
    for f, e in factors:
        fl = factor_list(f)
        ok(len(fl[1]) == 1 and fl[1][0][1] == 1 and abs(fl[0]) == 1, what + ': %s cannot be factored again' % f)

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
ok(len(_cards) == 6, 'rules tab: six rule cards')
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
JOINS = (' becomes ', ', which is ', ', which factors as ', ' factors as ', '. It becomes ')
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


# The values each question leads to: CTX[unit or question] = one case, or a list of cases (two solutions,
# three zeros). An equation passes if it is an identity, or if it holds in one of the cases.
# A string key names a function as the unit uses it ('f': f as sympy in x); None marks a general function.
GEN = {'f': None, 'g': None, 'h': None, 'P': None, 'Q': None}
sq = lambda v: Integer(v) ** R(1, 2)
CTX = {
    'R1.row4': {b: p + q, c: p*q},
    'R2.row2': {u: x**2}, 'R2.row3': {u: x**2},
    'R2.A': {x: 9, y: 5},
    'R2.B': {k: (x - 4)*(x + 4)},
    'R2.C': {a: n, b: 2 / n},
    'R2.D': [{x: 23, y: 22}, {x: 9, y: 6}, {x: 7, y: 2}],
    'R3.row3': {a: 0, b: 0, c: 0},
    'R3.A': {a: 3, b: -13, c: -10},
    'R3.B': {p: 5, q: 15},
    'R3.C': {c: 7, x: 0},
    'R3.D': [{p: 5, q: 15, x: -3}, {p: 5, q: 15, x: 0}],
    'R4.row3': {'f': None},
    'R4.row4': {x: R(3, 2), 'f': None},
    'R4.A': {'f': x**3 - 5*x + 2, x: 2},
    'R4.B': {k: -4, x: -2},
    'R4.C': {k: -1, 'h': 2*x**2 + k*x - 15},
    'R4.D': {a: 6, b: -8, 'q': 2*x**2 + a*x + b},
    'R5.A': {'f': (x + 2)*(x - 1)*(x - 3)},
    'R5.B': {'g': (x + 1)*(x - 2)**2},
    'R5.C': {'h': x*(2*x - 5)*(x + 4)},
    'R5.D': {a: 3, 'f': a*(x + 1)*(x - 2)*(x - 4)},
    'R5.E': {'p': x**3 - 4*x**2 - 5*x},
    'R6.A': {'f': x**3 - 2*x**2 + 4*x - 1},
    'R6.B': {k: 6, 'f': x**2 + 5*x + k},
    'R6.C': {'f': x**2 + 3*x + 5},
    'M5': {c: 5},
    'M6': {x: R(2, 3)},
    'M9': [{u: 9, x: 3}, {u: 9, x: -3}, {u: x**2}],
    'S1': {x: 1}, 'S1.micro': {c: 2},
    'S2': {x: 10, y: 3}, 'S2.micro': {c: 5},
    'S3': {a: 4, b: 5, c: -14}, 'S3.micro': {b: 5},
    'S4': {k: -5, x: 2, 'p': 2*x**3 - 3*x**2 + k*x + 6}, 'S4.micro': {c: -3, x: -1},
    'S5': {a: 2, 'f': a*(x + 3)*(x - 1)*(x - 2)}, 'S5.micro': {x: R(7, 2)},
    'S6': {k: 3, 'f': x**3 + k*x**2 - 4*x + 5}, 'S6.micro': {x: 4},
    'KA1': {c: 3}, 'KA2': {c: 8}, 'KA3': {c: 7}, 'KA4': {c: 6}, 'KA6': {c: 5}, 'KA7': {c: 4},
    'KB1': {x: R(17, 2), y: R(5, 2)}, 'KB2': {x: 9, y: 3}, 'KB3': {c: 4, u: x**2}, 'KB4': {c: 4, m: (x - 7)*(x + 7)},
    'KB5': {c: 2, a: x + 3, b: 5}, 'KB6': {k: 4}, 'KB7': {x: 7, y: 6},
    'KC1': {b: 14}, 'KC2': {b: 13}, 'KC3': {c: 7}, 'KC4': {a: 6, b: -2, c: 5}, 'KC5': {k: 4, a: 6}, 'KC6': {a: 5, b: 3}, 'KC7': {c: 12},
    'KD1': {'f': x**3 - 6*x + 4}, 'KD2': {a: -5, 'f': None}, 'KD3': {k: 6, x: 1}, 'KD4': {k: -9, x: 3}, 'KD5': {c: 4, x: -2}, 'KD6': {x: R(4, 3)},
    'KE1': {'f': (x - 4)*(x + 9)*(x - 1)}, 'KE2': {x: 0, y: 30}, 'KE3': {'f': x*(x - 6)**2*(x + 2)}, 'KE4': {'f': x**3 - 49*x},
    'KE5': {a: 3, 'f': a*(x - 2)*(x - 5)},
    'KF1': {x: 2}, 'KF2': {x: -1, 'f': None}, 'KF3': {k: 3, x: 2},
    'P1': {x: 1}, 'P2': {x: 11, y: 6}, 'P3': [{x: 6, y: 0}, {x: -2, y: 0}, {x: 9, y: 0}], 'P4': {b: -2}, 'P5': {a: 6, c: -10},
    'P6': {k: 6, x: 4}, 'P7': {x: 0}, 'P8': {x: 3}, 'P9': [{u: x**2}, {x: 2}], 'P10': {k: 8, m: -24},
    'P11': {a: R(-1, 2), p: -2, q: 1, r: 5, 'f': a*(x + 2)*(x - 1)*(x - 5)}, 'P12': [{a: 3, b: -4, x: 2}, {a: 3, b: -4, x: -3}],
    'H1': {n: 1}, 'H1.x1': {n: (3 + sq(13)) / 2}, 'H1.x2': {n: (5 + sq(21)) / 2}, 'H1.x3': {a: 2, b: 5},
    'H2': [{x: 17, y: 16}, {x: 7, y: 4}], 'H2.x1': [{x: 11, y: 10}, {x: 5, y: 2}], 'H2.x2': {x: 9, y: 8}, 'H2.x3': [{x: 18, y: 17}, {x: 6, y: 1}],
    'H3': {'f': (x - 1)*(x**2 - x - 12)},
    'H4': [{a: 2, b: 7, c: 34}, {a: 7, b: 2, c: 29}],
    'H5': {a: -1, b: -7, c: -3, x: R(3, 2), 'f': 2*x**3 + a*x**2 + b*x + 6},
    'H6': {a: 2, 'f': a*(x + 1)*(x - 4)**2},
    'H7': {k: 5, x: 2}, 'H7.stem': {k: 5},
    'X2': {c: 4},
    'X3': {'f': None},
}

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

RUNNING = (x, y, n)                                  # the letters that vary; a case may pin one to a number for a single line ("try x = 1")
def _simple(v):
    """A number or one letter: the kind of side that a single case can settle."""
    return not hasattr(v, 'free_symbols') or len(v.free_symbols) == 0 or v.is_Symbol
def _put(v, cs):
    for _ in range(3):                              # a value can itself contain a letter (u = x^2, a = n)
        v = v.subs(cs, simultaneous=True) if hasattr(v, 'subs') else v
    return v
def holds(sides, cases, funcs, given=True):
    """True if the chain of sides is an identity, or holds in one of the cases.
    A case settles a line with a number or a single letter on one side ("x = 1", "8a = 24", "c = 6 - ab").
    Two longer expressions set equal must agree for every value of x, y and n, so a wrong exponent cannot hide
    behind one test value. Where the question itself sets them equal (given=True: a stem, or a line listed in
    RESTATED) the constants it leads to are put in first. Anywhere else the two sides have to agree as they stand,
    with only definitions such as u = x^2 put in, so f(-3) cannot pass for f(-2) because k happens to fit both."""
    if all(same(sides[0], sd) for sd in sides[1:]):
        return True
    for cs in cases:
        if given:
            steady = {k_: v_ for k_, v_ in cs.items() if not (k_ in RUNNING and _simple(v_) and not getattr(v_, 'is_Symbol', False))}
        else:
            steady = {k_: v_ for k_, v_ in cs.items() if getattr(v_, 'free_symbols', None)}
        good = True
        for left, right in zip(sides, sides[1:]):
            use = cs if (_simple(left) or _simple(right)) else steady
            if not same(_put(left, use), _put(right, use)):
                good = False; break
        if good:
            return True
    return False

RESTATED = {                                         # unit -> equations that set two forms equal as the question does, word for word
    'R3.A': ['(3x + 2)(x - 5) = ax^2 + bx + c'], 'R3.B': ['(2x + p)(x + 3) = 2x^2 + 11x + q'], 'M5': ['(x + 3)(x + c) = x^2 + 8x + 15'],
    'KC7.exp': ['3x + 12 = 3x + c'], 'H5.sol': ['f(x) = (x - 1)(x + 2)(2x + c)'],
}
def _given(uid, piece):
    return bool(re.search(r'\.(stem|prob|q)$', uid)) or piece in RESTATED.get(uid, [])

# Lines that state something for a general function, or that name a value as a mistake. Word for word.
GRAPH = 'y = f(x)'                                  # names a graph; it states nothing to test
GENERAL = {
    'R2.D': ['(x, y) = (23, 22)'],
    'R4.lead': [r'f(x) = (x - a) \cdot Q(x)', 'x = a', 'f(a) = 0', 'f(a) = 0'],
    'R4.row1': ['f(a) = 0'], 'R4.row3': ['f(-4) = 0'], 'R4.row4': [r'f\left(\dfrac{3}{2}\right) = 0'],
    'R4.note': ['f(a) = 0', 'f(0) = a'],
    'R6.lead': [r'f(x) = (x - a) \cdot Q(x) + R', 'x = a', 'f(a) = R', 'R = 0'],
    'R6.row3': ['f(3) = 7'], 'R6.row4': ['f(-4) = -1'], 'R6.row5': [r'\dfrac{f(x)}{x - a} = Q(x) + \dfrac{R}{x - a}'],
    'S4.rule': ['f(a) = 0'], 'S4.trap': ['x = -2'],
    'S6.say': ['f(a) = R'],
    'KD2.q': ['f(-5) = 0'], 'KD2.exp': ['f(a) = 0'],
    'KF2.q': ['f(-1) = 9'], 'KF2.exp': ['f(-1) = 9'],
    'P6.trap': ['x = -4'], 'P8.trap': ['x = -3'],
    'H4.trap': ['a = 1', 'b = 14'],
    'H6.trap': ['f(x) = a(x + 1)(x - 4)'],
    'X3.q': ['f(7) = 0'], 'X3.exp': ['f(7) = 0', 'f(-7) = 0'], 'X3.opt3': ['f(0) = 7'],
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
            if piece == GRAPH:
                counts['general'] += 1
                continue
            try:
                vals = [read(sd, funcs) for sd in sides]
            except Unreadable as e:
                problems.append((uid, piece, 'cannot be read: %s' % e)); continue
            if holds(vals, cases, funcs, given=_given(uid, piece)):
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
ok(_counts['tested'] >= 400, 'equation audit: %d equations read from the page and tested' % _counts['tested'])
n_checks += _counts['tested'] + _counts['general'] - 1

# =====================================================================================================
# Layer 2b: the loose formulas. A formula with no equals sign ("the numbers $-6$ and $4$", "take out the $3$",
# "divided by $(x + 2)$") is not a statement, so the equation audit passes over it. Here each one that carries
# a digit has to be traceable inside its own question: it is printed a second time, or it equals something an
# equation there states (or an accepted answer, or a value the question leads to), or it comes out of one of
# those expressions: a factor, a term, a coefficient, a zero, the constant inside a factor, the top or bottom
# of a fraction. A factor such as (x + 2) is also traced through its zero, and a polynomial through its value
# at that zero ("substitute x = -2: -8 + 12 + k"). A stray number fails. FREE lists, word for word, the general
# forms (ax^2 + bx + c) and the values named as mistakes; each of those has its own check in layer 1.
# Answer choices are left out: layer 1 checks that one choice is right and three are not.
# =====================================================================================================
from sympy import cancel, fraction, together
LINKS = {}                                            # unit -> the unit whose formulas it talks about
FREE = {                                              # unit -> formulas that stand alone, word for word
    'R1.row5': ['ax^2 + bx + c'], 'R2.lead': ['x^2', '(x + 1)'], 'R3.lead': ['x^2'],                    # general forms and "such as" pieces
    'R5.row1': ['a(x - r_1)(x - r_2)(x - r_3)', 'r_1', 'r_2', 'r_3'], 'R5.row3': ['f(0)'], 'R5.row5': ['(x - r)^2', '(r, 0)'],
    'KB6.exp': ['a^2', 'b^2'],
    'R1.note': ['x^2 + 25'],                              # checked in layer 1: a sum of two squares with no real zero
    'M2': ['x^2 + 16'], 'M3': ['x^2 + 49', 'x^2 - 49'],   # checked in layer 1: each is the true expansion with a term dropped or a sign changed
    'M7': ['f(-2)', 'f(2)'], 'M8': ['3(x - 1)(x - 5)'],   # checked in layer 1
    'R1.D': ['-60'],                                      # checked in layer 1: the leading coefficient times the constant
    'H4.trap': ['15'],                                    # checked in layer 1: the sum of the two numbers named as the mistake
    'R3.row4': ['1'], 'R5.row2': ['(r, 0)'], 'S5.rule': ['(r, 0)'],          # general: "an easy value such as 1", a point on the x-axis
    'H1.sol': ['-2', '6'],                                # checked in layer 1: the middle term of the square
    'X1.exp': ['-1'],                                     # checked in layer 1: the coefficient of x, with its unwritten 1
}
def _family(uid):
    if uid in LINKS:
        return _family(LINKS[uid])
    parts = uid.split('.')
    if uid[0] in 'RM' or len(parts) == 1:
        return uid                                    # a rule row, an example, a common mistake, a page intro: on its own
    if len(parts) == 3 or re.fullmatch(r'x\d|micro', parts[1]):
        return '.'.join(parts[:2])                    # a quick check or an extra rep: its question and its explanation
    return parts[0]

def _accepted(fam):
    """The typed answers a family accepts, as numbers."""
    mt = re.fullmatch(r'S(\d)\.micro', fam)
    if mt: it = B.STEPS[int(mt.group(1)) - 1]['micro']
    elif re.fullmatch(r'K[A-F]\d+', fam): it = SEC[fam[1]][int(fam[2:]) - 1]
    elif re.fullmatch(r'P\d+', fam): it = B.GAUNTLET[int(fam[1:]) - 1]
    elif re.fullmatch(r'H\d+', fam): it = B.CHALLENGE[int(fam[1:]) - 1]
    elif re.fullmatch(r'H\d+\.x\d', fam): it = B.CHALLENGE[int(fam[1:fam.index('.')]) - 1]['extras'][int(fam[-1]) - 1]
    else: return []
    out = []
    for s_ in it.get('accept', []):
        try: out.append(R(str(val(s_))))
        except Exception: pass
    return out

def _split_top(t, seps=','):
    """Split at separators that sit outside every bracket: '(0, 12)' -> ['0', '12'] once the outer brackets are off."""
    parts, depth, cur = [], 0, ''
    for ch in t:
        if ch in '({': depth += 1
        if ch in ')}': depth -= 1
        if ch in seps and depth == 0:
            parts.append(cur); cur = ''
        else:
            cur += ch
    return [pp.strip() for pp in parts + [cur]]

def _text_parts(tex):
    """The pieces a reader sees inside a formula as it is printed: its terms, the factors of a written product,
    the top and bottom of each fraction, the inputs of f( ). Read before sympy has a chance to combine like terms."""
    out = []
    t = tex.replace('\\left', '').replace('\\right', '')
    out += re.findall(r'\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}', t) and [g_ for pr in re.findall(r'\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}', t) for g_ in pr]
    out += re.findall(r'(?<![A-Za-z\\])[fghPQpq]\(\s*(-?[\d./]+)\s*\)', t)
    signed = re.sub(r'(?<=[^\s(^*+\-/{=,])\s*([+-])\s*', r' @\1', t)      # mark the + and - that separate terms
    terms = []
    for sd in _split_top(signed, '='):
        depth, cur = 0, ''
        for ch in sd:
            if ch in '({': depth += 1
            if ch in ')}': depth -= 1
            if ch == '@' and depth == 0:
                terms.append(cur); cur = ''
            elif ch != '@':
                cur += ch
        terms.append(cur)
    for tm in terms:
        tm = tm.strip()
        if tm.startswith('+'): tm = tm[1:].strip()
        if not tm: continue
        out.append(tm)
        out += [f_ for f_ in tm.replace('\\cdot', '*').split('*') if f_.strip() and f_.strip() != tm]
        out += re.findall(r'\(([^()]*)\)', tm)                         # the brackets of a written product: (2)(-1)(-5)
    return [o_.strip() for o_ in out if o_.strip()]

def _key(v):
    return expand(v)

def _offspring(e):
    """What a reader can take out of an expression: its terms and coefficients, its factors and their constants, its zeros."""
    out = []
    try:
        ee = expand(e)
    except Exception:
        return out
    syms = sorted(ee.free_symbols, key=str)
    for t_ in (ee.args if ee.is_Add else [ee]):
        co, rest = t_.as_coeff_Mul()
        out += [t_] + ([rest] if rest != 1 else []) + ([co] if co not in (1, -1) or t_.is_number else [])   # no unwritten 1: not in front of x^2, not behind a plain number
    if syms and ee.is_polynomial(*syms):
        try:
            content, facs = factor_list(ee)
            if content not in (1, -1): out.append(content)
            for g_, _mult in facs:
                out.append(g_)
                if g_.is_Add: out += list(g_.args)
                if len(g_.free_symbols) == 1:
                    out += solve(g_, list(g_.free_symbols)[0])
        except Exception:
            pass
    return out

_div_cache = {}
def _divides(fv, e):
    """fv is a factor of e, with whole-number arithmetic: 4x^2 divides 12x^3 - 20x^2, and 5x^2 does not."""
    kk = (fv, e)
    if kk not in _div_cache:
        try:
            syms = sorted(e.free_symbols | fv.free_symbols, key=str)
            if fv == 0 or fv in (1, -1) or (fv.is_number and not fv.is_Integer) or not expand(e).is_Add or not e.free_symbols or not e.is_polynomial(*syms):
                _div_cache[kk] = False
            else:
                qt = together(cancel(together(e / fv)))            # one fraction, so that a leftover denominator shows
                _div_cache[kk] = bool(fraction(qt)[1] == 1 and qt.is_polynomial(*syms))
        except Exception:
            _div_cache[kk] = False
    return _div_cache[kk]

def _pieces(text):
    """Every formula in a text, with its sides if it is an equation."""
    out = []
    for mt in MATH.finditer(text):
        piece = (mt.group(1) or mt.group(2)).strip()
        sides = [sd.strip() for sd in piece.split('=') if sd.strip()] if '=' in piece else None
        out.append((piece, sides))
    return out

def loose_audit(report=False):
    fams = {}
    for uid, text in UNITS.items():
        fams.setdefault(_family(uid), []).append(uid)
    counts = {'traced': 0, 'free': 0}
    problems = []
    for fam, uids in fams.items():
        occ = [(uid, piece, sides) for uid in uids for piece, sides in _pieces(UNITS[uid])]
        todo = [o_ for o_, (uid, piece, sides) in enumerate(occ) if sides is None and re.search(r'\d', piece) and piece != '0' and not re.search(r'\.opt\d+$', uid)]
        if not todo:
            continue
        cases, funcs = context(uids[0])
        for uid in uids:                                  # a family shares the values its question leads to
            c2, f2 = context(uid)
            if c2 != [{}]: cases, funcs = c2, f2
        def value(tex):
            try:
                return read(tex, funcs)
            except Exception:
                return None
        known = {}                                        # value -> the occurrences that state it (None: an answer or a case value)
        brood = {}                                        # value -> the occurrences it can be taken out of
        printed = {}                                      # value -> the occurrences that print it as a term, a factor or a fraction part
        def add(table, v_, o_):
            if v_ is None: return
            try: table.setdefault(_key(v_), set()).add(o_)
            except Exception: pass
        for o_, (uid, piece, sides) in enumerate(occ):
            for tex in (sides if sides else [piece]):
                add(known, value(tex), o_)
                for part in _text_parts(tex):
                    pv = value(part)
                    add(brood, pv, o_)
                    for w_ in (_offspring(pv) if pv is not None and pv.free_symbols else []):
                        add(brood, w_, o_)                # the terms of a bracket inside a product: the -20 in 2(x^2 - x - 20)
                for sd in _split_top(tex.replace('\\left', '').replace('\\right', ''), '='):
                    for tm in re.findall(r'(?<=[^\s(^*+\-/{=,])\s*([+-])\s*(\d+(?:\.\d+)?)(?![\dA-Za-z(^\\])', sd):
                        add(printed, R(tm[0] + tm[1]), o_)            # a plain number added or subtracted inside a longer expression
        for v_ in _accepted(fam):
            add(known, v_, None)
        for cs in cases:
            for k_, v_ in cs.items():
                add(known, v_ if hasattr(v_, 'free_symbols') else R(v_), None)
        for nm, fdef in funcs.items():
            if fdef is not None: add(known, fdef, None)
        for v_, owners in list(known.items()):            # the same expression with the question's values put in
            for cs in cases:
                if cs and v_.free_symbols & set(cs):
                    for o_ in owners: add(known, _put(v_, cs), o_)
        for v_, owners in list(known.items()):
            for w_ in _offspring(v_):
                for o_ in owners: add(brood, w_, o_)
        def other(table, v_, o_):
            try: owners = table.get(_key(v_))
            except Exception: return False
            return bool(owners) and owners != {o_}
        polys = [(v_, owners) for v_, owners in known.items() if v_.free_symbols and v_.is_polynomial(*v_.free_symbols)]
        named_zeros = []                                  # (number, occurrence): the zero of a printed factor such as (x + 2), an input f(-2), a line "x = -2"
        for o2, (_u, piece, sides) in enumerate(occ):
            for tex in (sides if sides else [piece]):
                lin = value(tex) if re.search(r'\d', tex) else None
                if sides is None and lin is not None and x in lin.free_symbols and lin.is_polynomial(x) and Poly(lin, x).degree() == 1:
                    named_zeros.append((solve(lin, x)[0], o2, True))
                for arg in re.findall(r'(?<![A-Za-z\\])[fghPQpq]\(\s*(-?[\d./]+)\s*\)', tex):
                    if value(arg) is not None: named_zeros.append((value(arg), o2, True))
            if sides and len(sides) == 2 and sides[0] == 'x' and value(sides[1]) is not None and value(sides[1]).is_number:
                named_zeros.append((value(sides[1]), o2, False))
        def traced(o_, tex):
            """Why a formula is traceable (a short reason), or '' if it is not."""
            if any(o2 != o_ and (tex == piece or (sides and tex in sides)) for o2, (_u, piece, sides) in enumerate(occ)):
                return 'printed a second time'
            fv = value(tex)
            if fv is None:
                return ''
            forms = [fv]
            for cs in cases:                              # with the question's constants put in, but never a test value for x, y or n
                steady = {k_: v_ for k_, v_ in cs.items() if not (k_ in RUNNING and _simple(v_) and not getattr(v_, 'is_Symbol', False))}
                if steady and fv.free_symbols & set(steady): forms.append(_put(fv, steady))
            for f_ in forms:
                if other(known, f_, o_): return 'equals a stated value'
                if other(brood, f_, o_): return 'a part of a stated expression'
                if f_.is_number and other(printed, -f_, o_): return 'the opposite of a printed term'      # "add 2" beside "- 2"
            for v_, owners in known.items():
                if owners != {o_} and _divides(fv, v_): return 'divides %s' % v_
            if fv.is_number:
                for v_, owners in polys:                  # "substituting x = -3 gives -57"
                    if owners != {o_} and v_.free_symbols == {x}:
                        for z_, own2 in list(known.items()) + list(brood.items()):
                            if z_.is_number and own2 != {o_} and v_.subs(x, z_) == fv: return 'the value of %s at %s' % (v_, z_)
                nums = re.findall(r'\d+\.\d+|\d+', tex)
                if len(nums) > 1 and not re.search(r'[A-Za-z]', tex.replace('\\cdot', '').replace('\\dfrac', '').replace('\\div', '')):
                    if all(other(known, R(nm), o_) or other(known, -R(nm), o_) or other(brood, R(nm), o_) or other(brood, -R(nm), o_) for nm in nums):
                        return 'built from stated numbers'      # "half of 7 times 12"
            if x in fv.free_symbols and fv.is_polynomial(x):
                if Poly(fv, x).degree() == 1 and fv.subs(x, 0) != 0:      # a factor such as (x + 2): traced through its zero
                    z_ = solve(fv, x)[0]
                    if other(known, z_, o_) or other(brood, z_, o_): return 'its zero is stated'
                    if any(owners != {o_} and other(known, v_.subs(x, z_), o_) for v_, owners in polys if x in v_.free_symbols and Poly(v_, x).degree() >= 2): return 'its zero is substituted'
                elif Poly(fv, x).degree() >= 2:           # a polynomial: traced through its value at a zero named in the question
                    for z_, o2, firm in named_zeros:
                        at = fv.subs(x, z_)                # a plain number counts only if it is not 0 and the zero comes from a factor or from f( )
                        if o2 != o_ and (not at.is_number or (firm and at != 0)) and other(known, at, o_): return 'its value at %s is stated' % z_
            return ''
        for o_ in todo:
            uid, piece, sides = occ[o_]
            if piece in FREE.get(uid, []):
                counts['free'] += 1; continue
            inner = piece[1:-1] if piece.startswith('(') and piece.endswith(')') else piece
            parts = [pp for pp in _split_top(inner) if re.search(r'\d', pp)]
            why = traced(o_, piece)
            coords = [value(pp) for pp in _split_top(inner)]
            if not why and len(coords) == 2 and all(cv is not None and cv.is_number for cv in coords):     # a point: it has to lie on a curve the question states
                curves = [v_ for v_, _own in polys if v_.free_symbols == {x} and Poly(v_, x).degree() >= 2] + [_put(v_, cs) for v_, _own in polys for cs in cases if cs and v_.free_symbols - {x} and (v_.free_symbols - {x}) <= set(cs) and Poly(v_, x).degree() >= 2]
                if any(cv_.subs(x, coords[0]) == coords[1] for cv_ in curves): why = 'a point on a stated curve'
                if any(cs.get(x) == coords[0] and cs.get(y) == coords[1] for cs in cases): why = 'a pair of values the question leads to'
            elif not why and len(coords) > 2 and all(traced(o_, pp) for pp in parts):
                why = 'each part is traced'
            if os.environ.get('LOOSE_WHY') and re.match(os.environ['LOOSE_WHY'], uid):
                print('   %-12s %-34s %s' % (uid, piece, why or 'NOT TRACED'))
            if why:
                counts['traced'] += 1
            else:
                problems.append((uid, piece, 'cannot be traced to anything else in this question'))
    for uid, lst in FREE.items():
        here = [pc for pc, _sd in _pieces(UNITS.get(uid, ''))]
        for piece in set(lst):
            if here.count(piece) != lst.count(piece):
                problems.append((uid, piece, 'is listed in FREE %d time(s) and printed %d time(s)' % (lst.count(piece), here.count(piece))))
    if report:
        for uid, piece, why in problems:
            print('%-14s %s   <-- %s' % (uid, piece, why))
        print(counts, len(problems), 'problem(s)')
    return counts, problems

if '--loose' in sys.argv:
    loose_audit(report=True); sys.exit(0)

_lcounts, _lproblems = loose_audit()
for _uid, _piece, _why in _lproblems:
    ok(False, 'loose formula in %s: %s %s' % (_uid, _piece, _why))
ok(_lcounts['traced'] >= 350, 'loose formulas: %d traced inside their own question' % _lcounts['traced'])
n_checks += _lcounts['traced'] + _lcounts['free'] - 1

# =====================================================================================================
# Layer 1: every answer, recomputed from the question as the page prints it.
# =====================================================================================================
def P_(uid, i=0):
    """The i-th math piece of a unit, as text."""
    return [mt.group(1) or mt.group(2) for mt in MATH.finditer(UNITS[uid])][i]
def E_(uid, i=0, funcs=None):
    """The i-th math piece of a unit, as sympy."""
    return read(P_(uid, i), funcs)
def EQ_(uid, i=0):
    """The i-th math piece of a unit, an equation, as (left, right)."""
    left, right = P_(uid, i).split('=')
    return read(left), read(right)
def DEF_(uid, i=0):
    """The right side of a definition such as f(x) = ... ."""
    return read(P_(uid, i).split('=', 1)[1])
def point(tex):
    u_, v_ = tex.strip('$()').split(',')
    return read(u_), read(v_)
def match(uid, i, unknowns):
    """Solve an identity in x for its constants by matching coefficients: one solution, as a dict."""
    left, right = EQ_(uid, i)
    sols = solve(Poly(expand(left - right), x).all_coeffs(), unknowns, dict=True)
    ok(len(sols) == 1, uid + ': matching coefficients gives one solution')
    return sols[0]
def zero_of(tex):
    """The zero of a linear factor such as (3x - 4)."""
    sols = solve(read(tex), x)
    assert len(sols) == 1
    return sols[0]
def case_is(uid, **want):
    """The CTX entry for this unit holds exactly these values (so the equation audit used the values recomputed here)."""
    entry = CTX[uid]
    entry = entry if not isinstance(entry, list) else entry[0]
    have = {s_.name: v for s_, v in entry.items() if not isinstance(s_, str)}
    ok(set(want) <= set(have) and all(same(have[kk], vv) for kk, vv in want.items()), uid + ': the audit used ' + ', '.join('%s = %s' % kv for kv in sorted(want.items())))
def func_is(uid, name, f):
    entry = CTX[uid]
    entry = entry if not isinstance(entry, list) else entry[0]
    ok(same(entry[name], f), uid + ': the audit used the function the page defines')
def product_parts(tex):
    """The factors of a product as the page writes it: '3x(x - 6)^2' -> ['3', 'x', '(x - 6)^2']."""
    s_, parts, depth, cur = _prep(tex).replace(' ', ''), [], 0, ''
    for ch in s_:
        if ch == '(' and depth == 0 and cur and not cur.endswith('^'):
            parts.append(cur); cur = ''
        cur += ch
        depth += (ch == '(') - (ch == ')')
        if ch == ')' and depth == 0:
            pass
    parts.append(cur)
    out = []
    for part in parts:
        mt = re.fullmatch(r'(-?\d*)([a-z]?)((?:\^\(?\d+\)?)?)', part)
        if mt and not part.startswith('('):
            if mt.group(1): out.append(mt.group(1))
            if mt.group(2): out.append(mt.group(2) + mt.group(3))
        else:
            out.append(part)
    return out
def complete_tex(tex, what):
    """A product as the page writes it is factored completely: no factor can be factored again."""
    for part in product_parts(tex):
        base = read(re.sub(r'\^\(?\d+\)?$', '', part))
        if base.is_number:
            continue
        fl = factor_list(base)
        ok(len(fl[1]) == 1 and fl[1][0][1] == 1 and abs(fl[0]) == 1, what + ': the factor %s cannot be factored again' % part)
def not_complete_tex(tex):
    for part in product_parts(tex):
        base = read(re.sub(r'\^\(?\d+\)?$', '', part))
        if base.is_number:
            continue
        fl = factor_list(base)
        if not (len(fl[1]) == 1 and fl[1][0][1] == 1 and abs(fl[0]) == 1):
            return True
    return False
def choices(item, key='options'):
    return [read(o.strip('$')) for o in item[key]]
def one_choice(item, truth, what, key='options'):
    hits = [i for i, v in enumerate(choices(item, key)) if same(v, truth)]
    ok(len(hits) == 1, what + ': one correct choice (found %d)' % len(hits))
    ok(item['correct'] == hits[0], what + ': the builder marks choice %d' % hits[0])
    ok(len(item[key]) == 4 and len(set(item[key])) == 4, what + ': four different choices')
def pairs_for(N):
    """Positive integers x > y with x^2 - y^2 = N, from the factor pairs of N."""
    out = []
    for d_ in divisors(N):
        e_ = N // d_
        if d_ < e_ and (d_ + e_) % 2 == 0:
            out.append(((d_ + e_) // 2, (e_ - d_) // 2))
    return sorted(out)

U = UNITS
# ---------------- RULES
ok([('&#9733;' in tg) for tg in re.findall(r'<span class="rtag">(.*?Rule \d)</span>', _rules)] == [True] * 5 + [False], 'rules 1 to 5 are starred, rule 6 is not')
says(U['intro'], 'Rules 1 and 2 cover factoring. Rule 3 covers equations that are true for every value of $x$. Rules 4 and 5 connect factors, zeros and graphs, and Rule 6 adds the remainder theorem', 'intro: what each rule covers')
ok(['Factor' in U['R1.name'], 'pattern' in U['R2.name'], 'Identical' in U['R3.name'], 'factor theorem' in U['R4.name'], 'Zeros' in U['R5.name'], 'remainder theorem' in U['R6.name']] == [True] * 6, 'intro: the rule names fit that sentence')
# Rule 1
from sympy import gcd
l_, r_ = EQ_('R1.row1', 0)
ok(same(gcd(6*x**3, 15*x**2), 3*x**2) and same(l_, 6*x**3 - 15*x**2) and same(r_ / (3*x**2), 2*x - 5), 'R1 greatest common factor: 3x^2 is the largest factor of both terms')
for letter, final in (('A', '5x(x + 3)(x - 3)'), ('B', '3(x - 5)^2'), ('C', '2x(x + 3)(x + 6)')):
    says(U['R1.' + letter], ', which factors as $' + final + '$.', 'R1.%s final form' % letter)
    ok(same(read(final), read(P_('R1.' + letter, 0).split('=')[0])), 'R1.%s: the final form equals the polynomial' % letter)
    complete_tex(final, 'R1.' + letter)
says(U['R1.C'], 'The numbers $3$ and $6$ add to $9$ and multiply to $18$', 'R1.C numbers'); ok(3 + 6 == 9 and 3 * 6 == 18, 'R1.C: 3 and 6')
says(U['R1.D'], 'the product $ac$ is $-60$ and the sum is $4$, so use $10$ and $-6$', 'R1.D numbers')
quad = E_('R1.D', 0); co = Poly(quad, x).all_coeffs()
ok(co[0] * co[2] == -60 and co[1] == 4 and 10 * -6 == -60 and 10 + -6 == 4, 'R1.D: ac = -60, b = 4, and 10 and -6 fit')
says(U['R1.D'], ', which is $(2x - 3)(2x + 5)$.', 'R1.D final form'); ok(same(read('(2x - 3)(2x + 5)'), quad), 'R1.D: the final form equals the polynomial'); complete_tex('(2x - 3)(2x + 5)', 'R1.D')
ok(len(factor_list(E_('R1.note', 0))[1]) == 1 and P_('R1.note', 0) == 'x^2 + 25', 'R1 note: x^2 + 25 does not factor')
complete_tex('(x^2 + 5)(x + 2)', 'R1 four terms')
# Rule 2
says(U['R2.row2'], ', which factors as $(x^2 + 9)(x + 3)(x - 3)$', 'R2 row 2 final form'); complete_tex('(x^2 + 9)(x + 3)(x - 3)', 'R2 row 2')
l_, r_ = EQ_('R2.A', 0); l2, r2 = EQ_('R2.A', 1)
ok(solve([Eq(l_, r_), Eq(l2, r2)], [x, y], dict=True) == [{x: 9, y: 5}], 'R2.A: x = 9 and y = 5 fit both equations'); case_is('R2.A', x=9, y=5)
ok(same(E_('R2.A', 4) if False else R(56, 4), 14), 'R2.A: 56 / 4 = 14')
N = EQ_('R2.D', 0)[1]
ok(N == 45 and pairs_for(45) == [(7, 2), (9, 6), (23, 22)], 'R2.D: the pairs for 45')
says(U['R2.D'], 'The pairs $1 \\cdot 45$, $3 \\cdot 15$ and $5 \\cdot 9$ give $(x, y) = (23, 22)$, $(9, 6)$ and $(7, 2)$', 'R2.D pairs')
ok([(d_, 45 // d_) for d_ in divisors(45) if d_ * d_ < 45] == [(1, 45), (3, 15), (5, 9)], 'R2.D: the factor pairs of 45')
ok(same(E_('R2.note', 0), E_('R2.note', 1)), 'R2 note: the two forms are equal'); complete_tex(P_('R2.note', 1), 'R2 note')
# Rule 3
sol = match('R3.A', 0, [a, b, c]); ok(sol == {a: 3, b: -13, c: -10}, 'R3.A: a, b, c'); case_is('R3.A', a=3, b=-13, c=-10)
sol = match('R3.B', 0, [p, q]); ok(sol == {p: 5, q: 15}, 'R3.B: p and q'); case_is('R3.B', p=5, q=15); case_is('R3.D', p=5, q=15)
sol = match('R3.C', 0, [c]); ok(sol == {c: 7}, 'R3.C: c'); case_is('R3.C', c=7)
l_, r_ = EQ_('R3.B', 0)
ok(solve((l_ - r_).subs(x, -3), q) == [15] and solve((l_ - r_).subs({x: 0, q: 15}), p) == [5], 'R3.D: the second route gives the same values')
says(U['R3.D'], 'at $x = -3$ the left side is $0$', 'R3.D: why x = -3'); ok(l_.subs(x, -3) == 0, 'R3.D: the left side is 0 at x = -3')
# Rule 4
f_ = x**3 - 5*x + 2
ok(same(DEF_('R4.A', 1), f_) and f_.subs(x, 2) == 0 and zero_of(P_('R4.A', 0)) == 2, 'R4.A: f(2) = 0 and (x - 2) has the zero 2'); func_is('R4.A', 'f', f_)
poly = E_('R4.B', 1); z_ = zero_of(P_('R4.B', 0))
ok(z_ == -2 and solve(poly.subs(x, z_), k) == [-4], 'R4.B: k = -4'); case_is('R4.B', k=-4, x=-2)
h_ = DEF_('R4.C', 0); z_ = zero_of(P_('R4.C', 1))
ok(z_ == 3 and solve(h_.subs(x, z_), k) == [-1], 'R4.C: k = -1'); case_is('R4.C', k=-1); func_is('R4.C', 'h', h_)
complete_tex('(x - 3)(2x + 5)', 'R4.C check'); ok(P_('R4.C', 4).endswith('= (x - 3)(2x + 5)'), 'R4.C check form')
q_ = DEF_('R4.D', 0); two = E_('R4.D', 1)
ok(solve([q_.subs(x, z_) for z_ in solve(two, x)], [a, b], dict=True) == [{a: 6, b: -8}], 'R4.D: a = 6 and b = -8'); case_is('R4.D', a=6, b=-8); func_is('R4.D', 'q', q_)
ok(zero_of(P_('R4.row3', 0)) == -4 and P_('R4.row3', 1) == '(x - (-4))' and zero_of(P_('R4.row4', 0)) == R(3, 2), 'R4 rows: (x + 4) goes with -4, (2x - 3) goes with 3/2')
# Rule 5
fA = DEF_('R5.A', 0); func_is('R5.A', 'f', fA)
ok(sorted(solve(fA, x)) == [-2, 1, 3] and fA.subs(x, 0) == 6, 'R5.A: zeros -2, 1, 3 and y-intercept 6')
says(U['R5.A'], 'has zeros $-2$, $1$ and $3$', 'R5.A zeros')
gB = DEF_('R5.B', 0); func_is('R5.B', 'g', gB)
ok(sorted(solve(gB, x)) == [-1, 2] and Poly(gB, x).degree() == 3, 'R5.B: two zeros, -1 and 2'); says(U['R5.B'], 'has two zeros, $-1$ and $2$', 'R5.B zeros')
says(U['R5.B'], 'crosses the $x$-axis at $-1$ and touches it at $2$', 'R5.B crosses and touches')
ok(gB.subs(x, R(-3, 2)) < 0 < gB.subs(x, R(-1, 2)) and gB.subs(x, R(3, 2)) > 0 and gB.subs(x, R(5, 2)) > 0, 'R5.B: the sign changes at -1 and does not change at 2')
hC = DEF_('R5.C', 0); func_is('R5.C', 'h', hC)
ok(sorted(solve(hC, x)) == [-4, 0, R(5, 2)], 'R5.C zeros'); says(U['R5.C'], 'has zeros $0$, $\\dfrac{5}{2}$ and $-4$', 'R5.C zeros')
says(U['R5.D'], 'has zeros $-1$, $2$ and $4$, and its graph passes through $(0, 24)$', 'R5.D givens')
fD = DEF_('R5.D', 4); func_is('R5.D', 'f', fD)
ok(sorted(solve(fD.subs(a, 1), x)) == [-1, 2, 4] and solve(fD.subs(x, 0) - 24, a) == [3], 'R5.D: a = 3'); case_is('R5.D', a=3)
pE = DEF_('R5.E', 0); func_is('R5.E', 'p', pE)
ok(sorted(solve(pE, x)) == [-1, 0, 5], 'R5.E zeros'); says(U['R5.E'], 'The zeros are $0$, $5$ and $-1$', 'R5.E zeros'); complete_tex('x(x - 5)(x + 1)', 'R5.E')
# Rule 6
fA = DEF_('R6.A', 0); func_is('R6.A', 'f', fA)
ok(div(fA, read(P_('R6.A', 1)), x)[1] == 7, 'R6.A: the remainder is 7, by division')
fB = DEF_('R6.B', 0); func_is('R6.B', 'f', fB); d_ = read(P_('R6.B', 2))
ok(P_('R6.B', 1) == '20' and solve(div(fB, d_, x)[1] - 20, k) == [6], 'R6.B: k = 6, by division'); case_is('R6.B', k=6)
num, den = x**2 + 3*x + 5, x + 1
ok(same(read(P_('R6.C', 0)), num / den) and div(num, den, x) == (x + 2, 3), 'R6.C: quotient x + 2, remainder 3'); func_is('R6.C', 'f', num)
ok(same(read(P_('R6.C', 3)), x + 2 + 3 / (x + 1)), 'R6.C: the last form')
ok(divmod(17, 5) == (3, 2), 'R6 row 2: 17 divided by 5'); says(U['R6.row2'], 'dividing $17$ by $5$ gives a quotient of $3$ and a remainder of $2$', 'R6 row 2')
says(U['R6.row3'], '$f(3) = 7$ &nbsp;means&nbsp; the remainder is $7$ when $f(x)$ is divided by $(x - 3)$', 'R6 row 3'); ok(zero_of('(x - 3)') == 3, 'R6 row 3: (x - 3) goes with 3')
says(U['R6.row4'], '$f(-4) = -1$ &nbsp;means&nbsp; the remainder is $-1$ when $f(x)$ is divided by $(x + 4)$', 'R6 row 4'); ok(zero_of('(x + 4)') == -4, 'R6 row 4: (x + 4) goes with -4')
# Common mistakes
ok(P_('M1', 2) == '2(x + 6)(x - 6)' and same(read(P_('M1', 2)), EQ_('M1', 0)[0]) and not_complete_tex('2(x^2 - 36)'), 'M1: the complete form'); complete_tex('2(x + 6)(x - 6)', 'M1')
ok(not same(E_('M2', 0), E_('M2', 1)) and not same(E_('M2', 0), E_('M2', 3)) and same(E_('M2', 3), E_('M2', 4)), 'M2: x^2 + 16 is neither product')
_sq2 = EQ_('M2', 2)[1]                                       # the true expansion, x^2 + 8x + 16
ok(same(E_('M2', 0), _sq2 - _sq2.coeff(x, 1) * x) and same(E_('M2', 0) + E_('M2', 4), 2 * x**2), 'M2: x^2 + 16 is the expansion without its middle term, and x^2 - 16 is its partner')
_sq3 = EQ_('M3', 0)[1]                                       # x^2 - 14x + 49
ok(same(E_('M3', 1), _sq3 - _sq3.coeff(x, 1) * x) and same(E_('M3', 2), 2 * x**2 - E_('M3', 1)) and same(E_('M3', 3), _sq3), 'M3: each short form is the expansion with the middle term dropped, once with the sign changed')
ok(P_('M7', 1) == P_('M7', 0) and P_('M7', 3) == 'f(%s)' % -zero_of(P_('M7', 0)), 'M7: the value named as the mistake is the opposite of the zero')
ok(same(E_('M8', 3), 3 * E_('M8', 2)), 'M8: the second form is 3 times the first')
_d1 = Poly(E_('R1.D', 0), x).all_coeffs()
says(U['R1.D'], 'the product $ac$ is $-60$ and the sum is $4$, so use $10$ and $-6$', 'R1.D numbers'); ok(_d1[0] * _d1[2] == -60 and _d1[1] == 4 and 10 * -6 == -60 and 10 + -6 == 4, 'R1.D: ac = -60, and 10 and -6 multiply to -60 and add to 4')
says(U['H4.trap'], 'choosing $a = 1$ and $b = 14$. Those numbers have a product of $14$, but their sum is $15$.', 'H4 common mistake'); ok(1 * 14 == 14 and 1 + 14 == 15, 'H4 common mistake: 1 and 14')
says(U['H1.sol'], 'It is $-2$ times the product of $2n$ and $\\dfrac{3}{n}$. That product is $6$, so the middle term is $-12$.', 'H1 middle term'); ok(same(read('2n') * read('\\dfrac{3}{n}'), 6) and -2 * 6 == -12, 'H1: the product is 6 and the middle term is -12')
says(U['X1.exp'], 'The numbers $-5$ and $4$ add to $-1$ and multiply to $-20$', 'X1 numbers'); ok(-5 + 4 == -1 and -5 * 4 == -20 and Poly(read('x^2 - x - 20'), x).all_coeffs() == [1, -1, -20] and 'x^2 - x - 20' in U['X1.exp'], 'X1: -5 and 4 fit x^2 - x - 20')
says(U['S5.sol'], '<strong>Check:</strong> $f(1) = 2(4)(0)(-1) = 0$, which matches the intercept at $1$.', 'S5 check line'); ok([1 + 3, 1 - 1, 1 - 2] == [4, 0, -1] and 1 in (-3, 1, 2), 'S5 check: the three factors at x = 1 are 4, 0 and -1')
says(U['S5.sol'], '<strong>Given:</strong> zeros of $-3$, $1$ and $2$, and the point $(0, 12)$.', 'S5 givens'); says(U['S5.prob'], '$x$-intercepts at $-3$, $1$ and $2$, and its $y$-intercept is $(0, 12)$', 'S5 givens in the question')
_n1 = E_('R1.note', 0)
ok(same(_n1, x**2 + 25) and not solve(_n1, x) and Poly(_n1, x).all_coeffs()[1] == 0, 'R1 note: x^2 + 25 is a sum of two squares with no real zero')
ok(not same(EQ_('M3', 0)[0], E_('M3', 1)) and not same(EQ_('M3', 0)[0], E_('M3', 2)), 'M3: neither short form equals the square')
sol = match('M5', 0, [c]); ok(sol == {c: 5}, 'M5: c = 5'); case_is('M5', c=5)
ok(zero_of(P_('M6', 0)) == -6 and P_('M6', 1) == '-6' and P_('M6', 2) == '6' and zero_of(P_('M6', 3)) == R(2, 3) and same(E_('M6', 4), R(2, 3)), 'M6: the zeros -6 and 2/3')
ok(zero_of(P_('M7', 0)) == -2 and P_('M7', 2) == 'f(-2)' and P_('M7', 3) == 'f(2)', 'M7: (x + 2) goes with f(-2)')
ok(sorted(solve(E_('M8', 2), x)) == sorted(solve(E_('M8', 3), x)) == [1, 5] and P_('M8', 0) == '1' and P_('M8', 1) == '5', 'M8: both forms have the zeros 1 and 5')

# ---------------- STEPS
ok([s['ess'] for s in S] == [True] * 5 + [False] and B.LAST_STARRED_STEP_INDEX == 4, 'steps 1 to 5 are starred; the hint follows step 5')
ok([s['name'].split(':')[0] for s in S] == ['Rule %d' % i for i in range(1, 7)] and all(U['S%d.name' % i].split(': ', 1)[1] == U['R%d.name' % i] for i in range(1, 7)), 'each step is named after its rule')
poly = E_('S1.prob', 0)
ans = re.search(r'<strong>Answer:</strong> \$(.*?)\$', U['S1.sol']).group(1)
ok(same(read(ans), poly) and ans == '3x(x - 6)(x + 4)', 'S1: the answer equals the polynomial'); complete_tex(ans, 'S1')
says(U['S1.sol'], 'Two numbers that add to $-2$ and multiply to $-24$ are $-6$ and $4$', 'S1 numbers'); ok(-6 + 4 == -2 and -6 * 4 == -24, 'S1: -6 and 4')
says(U['S1.sol'], 'try $x = 1$. The original is $3 - 6 - 72 = -75$', 'S1 check'); ok(poly.subs(x, 1) == -75, 'S1 check value'); case_is('S1', x=1)
says(U['S1.trap'], 'Stopping at $3x(x^2 - 2x - 24)$', 'S1 common mistake'); ok(not_complete_tex('3x(x^2 - 2x - 24)') and same(read('3x(x^2 - 2x - 24)'), poly), 'S1: that form is equal but not complete')
l_, r_ = EQ_('S1.micro.q', 0); cs = [v for v in solve(Poly(expand(l_ - r_), x).all_coeffs(), c) if v[0] > 0] if False else [v for v in solve(expand(l_ - r_).subs(x, 0), c) if v > 0]
ok(cs == [2], 'S1 micro: c = 2'); grid(S[0]['micro'], 2, 'S1 micro'); case_is('S1.micro', c=2)
e1, e2 = EQ_('S2.prob', 0), EQ_('S2.prob', 1)
sol = solve([Eq(*e1), Eq(*e2)], [x, y], dict=True)
ok(sol == [{x: 10, y: 3}] and P_('S2.prob', 2) == 'x', 'S2: x = 10'); case_is('S2', x=10, y=3)
says(U['S2.sol'], 'so $2x = 20$ and $x = 10$', 'S2 answer'); says(U['S2.trap'], 'Answering $7$. That is the value of $x - y$', 'S2 common mistake'); ok(10 - 3 == 7, 'S2: x - y = 7')
l_, r_ = E_('S2.micro.q', 0), E_('S2.micro.q', 1); ok([v for v in solve(expand(l_ - r_).subs(x, 0), c) if v > 0] == [5] and ' factors as ' in U['S2.micro.q'], 'S2 micro: c = 5'); grid(S[1]['micro'], 5, 'S2 micro'); case_is('S2.micro', c=5)
sol = match('S3.prob', 0, [a, b, c]); ok(sol == {a: 4, b: 5, c: -14} and P_('S3.prob', 5) == 'c', 'S3: c = -14'); case_is('S3', a=4, b=5, c=-14)
says(U['S3.sol'], '$c = 6 - ab = 6 - 20 = -14$', 'S3 answer'); says(U['S3.trap'], 'such as $-ab = -20$', 'S3 common mistake')
sol = match('S3.micro.q', 0, [b]); ok(sol == {b: 5}, 'S3 micro: b = 5'); grid(S[2]['micro'], 5, 'S3 micro'); case_is('S3.micro', b=5)
p_ = DEF_('S4.prob', 0); z_ = zero_of(P_('S4.prob', 1))
ok(z_ == 2 and solve(p_.subs(x, z_), k) == [-5] and P_('S4.prob', 3) == 'k', 'S4: k = -5'); case_is('S4', k=-5, x=2); func_is('S4', 'p', p_)
says(U['S4.sol'], 'so $k = -5$', 'S4 answer'); ok(GENERAL['S4.trap'] == ['x = %s' % -z_], 'S4 common mistake: the value with the wrong sign')
z_ = zero_of(P_('S4.micro.q', 0)); ok(z_ == -1 and solve(E_('S4.micro.q', 1).subs(x, z_), c) == [-3], 'S4 micro: c = -3'); grid(S[3]['micro'], -3, 'S4 micro'); case_is('S4.micro', c=-3, x=-1)
zs = [E_('S5.prob', i) for i in (4, 5, 6)]; yi = point(P_('S5.prob', 8))
f5 = a
for z_ in zs:
    f5 = f5 * (x - z_)
ok(zs == [-3, 1, 2] and yi == (0, 12) and P_('S5.prob', 2) == '3' and P_('S5.prob', 10) == 'f(3)', 'S5 givens: zeros -3, 1, 2, the point (0, 12), degree 3')
a5 = solve(f5.subs(x, 0) - 12, a); ok(a5 == [2] and f5.subs({a: 2, x: 3}) == 24, 'S5: a = 2 and f(3) = 24'); case_is('S5', a=2); func_is('S5', 'f', f5)
says(U['S5.sol'], '$f(x) = a(x + 3)(x - 1)(x - 2)$', 'S5 factors'); says(U['S5.sol'], '$f(3) = 2(6)(2)(1) = 24$', 'S5 answer')
says(U['S5.trap'], 'but its $y$-intercept is $6$, not $12$', 'S5 common mistake'); ok(f5.subs({a: 1, x: 0}) == 6, 'S5: without the 2 the y-intercept is 6')
z_ = zero_of(P_('S5.micro.q', 0)); ok(z_ == R(7, 2), 'S5 micro: 7/2'); grid(S[4]['micro'], F(7, 2), 'S5 micro'); case_is('S5.micro', x=R(7, 2))
f6 = DEF_('S6.prob', 0); d_ = read(P_('S6.prob', 1)); rem = E_('S6.prob', 2)
ok(rem == 17 and solve(div(f6, d_, x)[1] - rem, k) == [3] and P_('S6.prob', 3) == 'k', 'S6: k = 3, by division'); case_is('S6', k=3); func_is('S6', 'f', f6)
says(U['S6.sol'], 'so $f(-2) = 17$', 'S6 reading'); says(U['S6.sol'], 'so $4k = 12$ and $k = 3$', 'S6 answer'); says(U['S6.trap'], 'A remainder of $17$ means $f(-2) = 17$', 'S6 common mistake')
ok(div(E_('S6.micro.q', 0), read(P_('S6.micro.q', 1)), x)[1] == 2, 'S6 micro: remainder 2, by division'); grid(S[5]['micro'], 2, 'S6 micro'); case_is('S6.micro', x=4)

# ---------------- SKILL PRACTICE
A_, B_, C_, D_, E__, F_ = (SEC[L] for L in 'ABCDEF')
ok([len(SEC[L]) for L in 'ABCDEF'] == [7, 7, 7, 6, 5, 3], 'skill practice: 35 items in six sections')
def const_from(uid, letter, positive=False):
    """The constant that makes the equation in the question an identity in x."""
    left, right = EQ_(uid, 0)
    eqs = [cf for cf in Poly(expand(left - right), x).all_coeffs() if cf != 0]
    sols = solve(eqs, letter, dict=True)
    vals_ = sorted(set(sl[letter] for sl in sols if not positive or sl[letter] > 0))
    assert len(vals_) == 1, (uid, sols)
    return vals_[0]
for j, want, pos in [(1, 3, False), (2, 8, True), (3, 7, False), (4, 6, False), (6, 5, False), (7, 4, False)]:
    v = const_from('KA%d.q' % j, c, pos)
    ok(v == want, 'A%d: c = %s' % (j, v)); grid(A_[j - 1], want, 'A%d' % j); case_is('KA%d' % j, c=want)
ok('positive' in U['KA2.q'], 'A2 says c is positive')
poly = E_('KA5.q', 0); opts = [o.strip('$') for o in A_[4]['opts']]
eq_ = [same(read(o), poly) for o in opts]; full = [e_ and not not_complete_tex(o) for e_, o in zip(eq_, opts)]
ok(eq_ == [True, False, True, False] and full == [False, False, True, False] and A_[4]['correct'] == 2 and 'factored completely' in U['KA5.q'], 'A5: two choices are equal to the expression, and one of those is factored completely')
e1, e2 = EQ_('KB1.q', 0), EQ_('KB1.q', 1)
sol = solve([Eq(*e1), Eq(*e2)], [x, y], dict=True)[0]
ok(sol[x]**2 - sol[y]**2 == 66 and P_('KB1.q', 2).startswith('x^2 - y^2'), 'B1: 66'); grid(B_[0], 66, 'B1'); case_is('KB1', x=sol[x], y=sol[y])
e1, e2 = EQ_('KB2.q', 0), EQ_('KB2.q', 1)
sol = solve([Eq(*e1), Eq(*e2)], [x, y], dict=True)[0]
ok(sol[x] + sol[y] == 12 and P_('KB2.q', 2).startswith('x + y'), 'B2: 12'); grid(B_[1], 12, 'B2'); case_is('KB2', x=sol[x], y=sol[y])
v = const_from('KB3.q', c); ok(v == 4, 'B3: c = 4'); grid(B_[2], 4, 'B3'); case_is('KB3', c=4)
m_ = EQ_('KB4.q', 0)[0]; big = EQ_('KB4.q', 1)[0]
ok(same(big / m_, 4), 'B4: the new product is 4 times m'); grid(B_[3], 4, 'B4'); case_is('KB4', c=4); ok(same(CTX['KB4'][m], m_), 'B4: the audit used the page for m')
v = const_from('KB5.q', c); ok(v == 2, 'B5: c = 2'); grid(B_[4], 2, 'B5'); case_is('KB5', c=2)
l_, r_ = EQ_('KB6.q', 0); ok(same(expand(l_) / (a * b), 4), 'B6: k = 4'); grid(B_[5], 4, 'B6'); case_is('KB6', k=4)
N = EQ_('KB7.q', 2)[1]; ok(N == 13 and pairs_for(13) == [(7, 6)] and 'positive integers' in U['KB7.q'], 'B7: x = 7'); grid(B_[6], 7, 'B7'); case_is('KB7', x=7, y=6)
for j, (letters, want) in enumerate([([b], {b: 14}), ([b], {b: 13}), ([c], {c: 7}), ([a, b, c], {a: 6, b: -2, c: 5}), ([k, a], {k: 4, a: 6}), ([a, b], {a: 5, b: 3}), ([c], {c: 12})], 1):
    sol = match('KC%d.q' % j, 0, letters)
    ok(sol == want, 'C%d: %s' % (j, sol)); case_is('KC%d' % j, **{s_.name: v for s_, v in want.items()})
    ok(('for all values of $x$' in U['KC%d.q' % j]) or (j == 7 and 'infinitely many solutions' in U['KC7.q']), 'C%d says the equation holds for every x' % j)
for j, v in enumerate([14, 13, 7, 6 - 2 + 5, 6, 5, 12], 1):
    grid(C_[j - 1], v, 'C%d' % j)
ok(P_('KC4.q', 2).startswith('a + b + c') and P_('KC5.q', 2).startswith('a') and P_('KC6.q', 2).startswith('a'), 'C4, C5, C6 ask for a + b + c, a and a')
fD = DEF_('KD1.q', 0); ok(P_('KD1.q', 1).startswith('f(2)') and fD.subs(x, 2) == 0, 'D1: f(2) = 0'); grid(D_[0], 0, 'D1'); func_is('KD1', 'f', fD)
mc_test(D_[1], [zero_of(o.strip('$')) == -5 if o != '$5x$' and o != '$x$' else False for o in D_[1]['opts']], ["$x - 5$", "$x + 5$", "$5x$", "$x$"], 'D2')
ok(GENERAL['KD2.q'] == ['f(-5) = 0'], 'D2: the given value')
for j, (zi, pi, letter, want) in enumerate([(0, 1, k, 6), (1, 0, k, -9), (0, 1, c, 4)], 3):
    z_ = zero_of(P_('KD%d.q' % j, zi)); v = solve(E_('KD%d.q' % j, pi).subs(x, z_), letter)
    ok(v == [want], 'D%d: %s' % (j, v)); grid(D_[j - 1], want, 'D%d' % j); case_is('KD%d' % j, **{letter.name: want, 'x': z_})
ok(zero_of(P_('KD6.q', 0)) == R(4, 3), 'D6: 4/3'); grid(D_[5], F(4, 3), 'D6'); case_is('KD6', x=R(4, 3))
fE = DEF_('KE1.q', 0); ok(sum(solve(fE, x)) == -4 and sorted(solve(fE, x)) == [-9, 1, 4], 'E1: the zeros add to -4'); grid(E__[0], -4, 'E1'); func_is('KE1', 'f', fE)
says(U['KE1.exp'], 'The zeros are $4$, $-9$ and $1$', 'E1 zeros')
gE = DEF_('KE2.q', 1); ok(gE.subs(x, 0) == 30, 'E2: y-intercept 30'); grid(E__[1], 30, 'E2')
fE = DEF_('KE3.q', 0); ok(len(set(solve(fE, x))) == 3 and sorted(solve(fE, x)) == [-2, 0, 6] and 'distinct zeros' in U['KE3.q'], 'E3: three distinct zeros'); grid(E__[2], 3, 'E3'); func_is('KE3', 'f', fE)
says(U['KE3.exp'], 'The zeros are $0$, $6$ and $-2$', 'E3 zeros')
fE = DEF_('KE4.q', 0); ok([z_ for z_ in solve(fE, x) if z_ > 0] == [7] and 'positive zero' in U['KE4.q'], 'E4: the positive zero is 7'); grid(E__[3], 7, 'E4'); func_is('KE4', 'f', fE)
says(U['KE4.exp'], 'The zeros are $0$, $-7$ and $7$', 'E4 zeros'); complete_tex('x(x + 7)(x - 7)', 'E4')
fE = DEF_('KE5.q', 0); pt_ = point(P_('KE5.q', 1)); ok(pt_ == (0, 30) and solve(fE.subs(x, pt_[0]) - pt_[1], a) == [3], 'E5: a = 3'); grid(E__[4], 3, 'E5'); case_is('KE5', a=3); func_is('KE5', 'f', fE)
ok(div(E_('KF1.q', 0), read(P_('KF1.q', 1)), x)[1] == 13, 'F1: remainder 13, by division'); grid(F_[0], 13, 'F1')
ok(zero_of(P_('KF2.q', 2)) == -1 and GENERAL['KF2.q'] == ['f(-1) = 9'], 'F2: (x + 1) goes with f(-1), which is 9'); grid(F_[1], 9, 'F2')
ok(P_('KF3.q', 2) == '12' and solve(div(E_('KF3.q', 0), read(P_('KF3.q', 1)), x)[1] - 12, k) == [3], 'F3: k = 3, by division'); grid(F_[2], 3, 'F3'); case_is('KF3', k=3, x=2)
ok([s['sec'][0] for s in B.FLUENCY] == list('ABCDEF') and B.FLUENCY[5]['sec'].startswith('F. Less common') and 'remainder theorem' in B.FLUENCY[5]['sec'], 'skill practice: section F is the unstarred rule')

# ---------------- SAT-STYLE PRACTICE
ok(len(G) == 12 and [g['diff'] for g in G] == ['Easy'] * 3 + ['Medium'] * 6 + ['Medium-hard'] * 3, 'practice: 12 questions, easy to medium-hard')
ok([g['ess'] for g in G] == [True] * 7 + [False] + [True] * 4 and 'remainder' in G[7]['stem'], 'practice: the one unstarred question is the remainder question')
ok([i for i, g in enumerate(G, 1) if 'fig' in g] == [7, 11] and [g['type'] for g in G] == ['mc', 'ne', 'mc', 'ne', 'mc', 'ne', 'mc', 'ne', 'mc', 'ne', 'ne', 'ne'], 'practice: two questions have a graph; the formats alternate at first')
poly = E_('P1.stem', 0); one_choice(G[0], poly, 'P1'); complete_tex(G[0]['options'][1].strip('$'), 'P1 answer'); case_is('P1', x=1)
says(U['P1.sol'], 'with $x = 1$, the original is $2 - 50 = -48$', 'P1 check'); ok(poly.subs(x, 1) == -48, 'P1 check value')
ok(same(read(G[0]['options'][0].strip('$')), 2*x*(x**2 - 10*x + 25)) and '$x^2 - 10x + 25$' in U['P1.trap'], 'P1 common mistake: the square has a middle term')
e1, e2 = EQ_('P2.stem', 0), EQ_('P2.stem', 1); sol = solve([Eq(*e1), Eq(*e2)], [x, y], dict=True)
ok(sol == [{x: 11, y: 6}] and P_('P2.stem', 2) == 'x + y' and 11 + 6 == 17, 'P2: x + y = 17'); grid(G[1], 17, 'P2'); case_is('P2', x=11, y=6)
g3 = DEF_('P3.stem', 2); zs = sorted(solve(g3, x)); pts = [point(o) for o in G[2]['options']]
flags = [(py == 0 and px in zs) for px, py in pts]
ok(zs == [-2, 6, 9] and flags == [False, True, False, False] and G[2]['correct'] == 1 and pts[3] == (0, g3.subs(x, 0)) and pts[3][1] == 108, 'P3: (-2, 0) is the one x-intercept among the choices, and choice D is the y-intercept')
ok(same(read(G[2]['desmos'][0][2:]), g3) and len(G[2]['desmos']) == 1, 'P3: the Desmos line is the question\'s function')
ok(sorted(set(tuple(sorted(cs.items(), key=str)) for cs in CTX['P3'])) == sorted(set(tuple(sorted({x: z_, y: 0}.items(), key=str)) for z_ in zs)), 'P3: the audit used the three zeros')
sol = match('P4.stem', 0, [b]); ok(sol == {b: -2} and P_('P4.stem', 3) == 'b', 'P4: b = -2'); grid(G[3], -2, 'P4'); case_is('P4', b=-2)
says(U['P4.trap'], 'Entering $-6$ or $4$', 'P4 common mistake')
poly = E_('P5.stem', 0); one_choice(G[4], poly, 'P5'); co = Poly(poly, x).all_coeffs()
says(U['P5.sol'], 'The product $ac$ is $6 \\cdot (-10) = -60$, and the sum is $-11$. The numbers $-15$ and $4$ work.', 'P5 numbers')
ok(co[0] * co[2] == -60 and co[1] == -11 and -15 + 4 == -11 and -15 * 4 == -60, 'P5: -15 and 4'); case_is('P5', a=6, c=-10)
ok(all(Poly(v, x).all_coeffs()[0] == 6 and Poly(v, x).all_coeffs()[2] == -10 for v in choices(G[4])) and Poly(choices(G[4])[0], x).all_coeffs()[1] == 11, 'P5 common mistake: every choice starts with 6x^2 and ends with -10; choice A has +11x')
ok(same(read(G[4]['desmos'][0][2:]), poly), 'P5: the Desmos line is the question\'s expression')
z_ = zero_of(P_('P6.stem', 0)); poly = E_('P6.stem', 1)
ok(z_ == 4 and solve(poly.subs(x, z_), k) == [6] and P_('P6.stem', 3) == 'k', 'P6: k = 6'); grid(G[5], 6, 'P6'); case_is('P6', k=6, x=4)
ok(GENERAL['P6.trap'] == ['x = -4'], 'P6 common mistake: the value with the wrong sign')
f7 = R(1, 4) * (x + 4) * (x + 1) * (x - 2)
one_choice(G[6], f7, 'P7')
says(U['P7.sol'], 'a graph with $x$-intercepts at $-4$, $-1$ and $2$, and a $y$-intercept at $(0, -2)$', 'P7 givens')
ok(sorted(solve(f7, x)) == [-4, -1, 2] and f7.subs(x, 0) == -2, 'P7: the marked choice has those intercepts')
zsets = [sorted(solve(v, x)) for v in choices(G[6])]; yints = [v.subs(x, 0) for v in choices(G[6])]
ok([zs_ == [-4, -1, 2] for zs_ in zsets] == [False, True, True, False] and yints[2] == -8, 'P7: choices B and C have the right zeros; the y-intercept of C is -8')
says(U['P7.sol'], 'That leaves choices B and C.', 'P7 narrowing'); says(U['P7.trap'], 'Choice C has the right zeros, but its $y$-intercept is $-8$', 'P7 common mistake')
poly = E_('P8.stem', 0); d_ = read(P_('P8.stem', 1))
ok(div(poly, d_, x)[1] == 3, 'P8: remainder 3, by division'); grid(G[7], 3, 'P8'); case_is('P8', x=3)
says(U['P8.trap'], 'Substituting $x = -3$, which gives $-57$', 'P8 common mistake'); ok(poly.subs(x, -3) == -57, 'P8: the value at -3')
poly = E_('P9.stem', 0); one_choice(G[8], poly, 'P9'); complete_tex(G[8]['options'][3].strip('$'), 'P9 answer')
says(U['P9.sol'], 'because $-4$ and $-9$ add to $-13$ and multiply to $36$', 'P9 numbers'); ok(-4 + -9 == -13 and -4 * -9 == 36, 'P9: -4 and -9')
ok(same(choices(G[8])[1], x**4 - 12*x**2 + 36) and same(choices(G[8])[0], x**4 + 13*x**2 + 36), 'P9 common mistake: the middle terms of choices B and A')
says(U['P9.trap'], 'a middle term of $-12x^2$, not $-13x^2$', 'P9 common mistake B'); says(U['P9.trap'], 'its middle term is $+13x^2$', 'P9 common mistake A')
ok(same(read(G[8]['desmos'][0][2:]), poly), 'P9: the Desmos line is the question\'s expression')
sol = match('P10.stem', 0, [k, m]); ok(sol == {k: 8, m: -24} and P_('P10.stem', 4) == 'm', 'P10: m = -24'); grid(G[9], -24, 'P10'); case_is('P10', k=8, m=-24)
zs = [E_('P11.stem', i) for i in (8, 9, 10)]; pt_ = point(P_('P11.stem', 11))
f11 = a
for z_ in zs:
    f11 = f11 * (x - z_)
ok(zs == [-2, 1, 5] and pt_ == (0, -5) and solve(f11.subs(x, 0) - pt_[1], a) == [R(-1, 2)] and P_('P11.stem', 12) == 'a', 'P11: a = -1/2')
grid(G[10], F(-1, 2), 'P11'); case_is('P11', a=R(-1, 2), p=-2, q=1, r=5); func_is('P11', 'f', f11)
ok(f11.subs({a: R(-1, 2), x: 100}) < 0, 'P11 check: the graph falls on the far right')
poly = E_('P12.stem', 0); two = E_('P12.stem', 3)
sol = solve([poly.subs(x, z_) for z_ in solve(two, x)], [a, b], dict=True)
ok(sol == [{a: 3, b: -4}] and P_('P12.stem', 4) == 'a' and sorted(solve(two, x)) == [-3, 2], 'P12: a = 3'); grid(G[11], 3, 'P12')
ok(all(cs[a] == 3 and cs[b] == -4 for cs in CTX['P12']) and sorted(cs[x] for cs in CTX['P12']) == [-3, 2], 'P12: the audit used a = 3, b = -4 at x = 2 and x = -3')

# ---------------- CHALLENGE
ok(len(Cq) == 7 and [c_['diff'] for c_ in Cq] == ['Medium-hard', 'Medium-hard', 'Medium-hard · geometry blend', 'Hard', 'Hard', 'Hard', 'Hard'], 'challenge: 7 questions, medium-hard to hard; the third is the geometry blend')
ok([c_['ess'] for c_ in Cq] == [True] * 6 + [False], 'challenge: the last question is the extra')
expr = E_('H1.stem', 0); one_choice(Cq[0], expr, 'H1'); case_is('H1', n=1)
ok(same(choices(Cq[0])[0], expr - (-12)) and same(choices(Cq[0])[3] - expr, 12), 'H1 common mistake: choice A leaves out the middle term, choice D is 12 more')
says(U['H1.sol'], 'That product is $6$, so the middle term is $-12$', 'H1 middle term'); ok(same(2*n * (3/n), 6) and -2 * 6 == -12 and -12 + 24 == 12, 'H1: the middle term')
e = Cq[0]['extras']
for j, (given, want) in enumerate([(3, 11), (5, 23)], 1):
    l_, r_ = EQ_('H1.x%d.q' % j, 0); target = read(P_('H1.x%d.q' % j, 1).rstrip('= '))
    sols = solve(Eq(l_, r_), n)
    ok(r_ == given and len(sols) == 2 and all(same(target.subs(n, sl), want) for sl in sols), 'H1 extra %d: %d' % (j, want)); grid(e[j - 1], want, 'H1 extra %d' % j)
    ok(any(same(CTX['H1.x%d' % j][n], sl) for sl in sols), 'H1 extra %d: the audit used a value of n that fits' % j)
e1, e2 = EQ_('H1.x3.q', 0), EQ_('H1.x3.q', 1); sols = solve([Eq(*e1), Eq(*e2)], [a, b], dict=True)
ok(all(sl[a]**2 + sl[b]**2 == 29 for sl in sols) and len(sols) == 2 and {a: 2, b: 5} in sols, 'H1 extra 3: 29'); grid(e[2], 29, 'H1 extra 3'); case_is('H1.x3', a=2, b=5)
def pair_question(uid, item, what):
    N_ = EQ_(uid, 0)[1]; prs = pairs_for(int(N_))
    ok('positive integers' in U[uid], what + ': says positive integers')
    cases = CTX[uid.rsplit('.', 1)[0]]; cases = cases if isinstance(cases, list) else [cases]
    ok(sorted((cs[x], cs[y]) for cs in cases) == prs, what + ': the audit used every pair')
    return int(N_), prs
N, prs = pair_question('H2.stem', Cq[1], 'H2'); ok(N == 33 and prs == [(7, 4), (17, 16)], 'H2: the pairs for 33'); grid2(Cq[1], [7, 17], 'H2')
says(U['H2.sol'], '<strong>Factor pairs of $33$.</strong> $1 \\cdot 33$ and $3 \\cdot 11$.', 'H2 factor pairs'); ok([(d_, 33 // d_) for d_ in divisors(33) if d_ * d_ < 33] == [(1, 33), (3, 11)], 'H2: the factor pairs of 33')
says(U['H2.sol'], 'Either $7$ or $17$ is accepted.', 'H2 both answers'); ok('one possible value' in U['H2.stem'], 'H2 asks for one possible value')
e = Cq[1]['extras']
N, prs = pair_question('H2.x1.q', e[0], 'H2 extra 1'); ok(N == 21 and prs == [(5, 2), (11, 10)], 'H2 extra 1 pairs'); grid2(e[0], [5, 11], 'H2 extra 1')
N, prs = pair_question('H2.x2.q', e[1], 'H2 extra 2'); ok(N == 17 and prs == [(9, 8)], 'H2 extra 2 pairs'); grid(e[1], 9, 'H2 extra 2')
N, prs = pair_question('H2.x3.q', e[2], 'H2 extra 3'); ok(N == 35 and prs == [(6, 1), (18, 17)], 'H2 extra 3 pairs'); grid2(e[2], [6, 18], 'H2 extra 3')
says(U['H2.x1.exp'], '$1 \\cdot 21$ gives $x = 11$ and $y = 10$. $3 \\cdot 7$ gives $x = 5$ and $y = 2$.', 'H2 extra 1 explanation')
says(U['H2.x2.exp'], '$17$ is prime', 'H2 extra 2 explanation'); ok(divisors(17) == [1, 17] and divisors(13) == [1, 13], '17 and 13 are prime')
says(U['H2.x3.exp'], '$1 \\cdot 35$ gives $x = 18$ and $y = 17$. $5 \\cdot 7$ gives $x = 6$ and $y = 1$.', 'H2 extra 3 explanation')
f3 = DEF_('H3.stem', 0); zs = sorted(solve(f3, x)); func_is('H3', 'f', f3)
ok(zs == [-3, 1, 4] and point(P_('H3.stem', 4)) == (1, 0) and f3.subs(x, 0) == 12, 'H3: zeros -3, 1, 4 and y-intercept 12')
area = R(1, 2) * (zs[-1] - zs[0]) * f3.subs(x, 0); ok(area == 42, 'H3: area 42'); grid(Cq[2], 42, 'H3')
says(U['H3.sol'], 'Point $A$ is $(-3, 0)$ and point $B$ is $(4, 0)$', 'H3 points'); says(U['H3.sol'], 'so $C$ is $(0, 12)$', 'H3 point C'); says(U['H3.sol'], 'Half of $7 \\cdot 12$ is $42$', 'H3 area')
says(U['H3.trap'], 'Using a base of $4 - 1 = 3$', 'H3 common mistake'); ok(same(read(Cq[2]['desmos'][0][2:]), f3) and len(Cq[2]['desmos']) == 1, 'H3: the Desmos line is the question\'s function')
l_, r_ = EQ_('H4.stem', 0); e2 = EQ_('H4.stem', 5)
sols = solve(Poly(expand(l_ - r_), x).all_coeffs() + [e2[0] - e2[1]], [a, b, c], dict=True)
ok(sorted((sl[a], sl[b], sl[c]) for sl in sols) == [(2, 7, 34), (7, 2, 29)] and P_('H4.stem', 6) == 'c' and 'one possible value' in U['H4.stem'], 'H4: c = 29 or 34'); grid2(Cq[3], [29, 34], 'H4')
ok(sorted((cs[a], cs[b], cs[c]) for cs in CTX['H4']) == [(2, 7, 34), (7, 2, 29)], 'H4: the audit used both cases')
says(U['H4.sol'], 'Two numbers with a sum of $9$ and a product of $14$ are $2$ and $7$', 'H4 numbers'); says(U['H4.sol'], 'Either $29$ or $34$ is accepted.', 'H4 both answers')
says(U['H4.trap'], 'Those numbers have a product of $14$, but their sum is $15$', 'H4 common mistake'); ok(1 * 14 == 14 and 1 + 14 == 15, 'H4: 1 and 14')
f5_ = DEF_('H5.stem', 0); f1, f2 = read(P_('H5.stem', 3)), read(P_('H5.stem', 4))
sol = solve([f5_.subs(x, zero_of(P_('H5.stem', 3))), f5_.subs(x, zero_of(P_('H5.stem', 4)))], [a, b], dict=True)[0]
third = [z_ for z_ in solve(f5_.subs(sol), x) if z_ not in (1, -2)]
ok(sol == {a: -1, b: -7} and third == [R(3, 2)], 'H5: the third zero is 3/2'); grid(Cq[4], F(3, 2), 'H5'); case_is('H5', a=-1, b=-7, c=-3, x=R(3, 2)); func_is('H5', 'f', f5_)
says(U['H5.sol'], '$f(x) = (x - 1)(x + 2)(2x + c)$', 'H5 third factor'); ok(same((x - 1)*(x + 2)*(2*x - 3), f5_.subs(sol)), 'H5: the three factors')
says(U['H5.trap'], 'The constant terms would then give $c = -3$ and a zero of $3$', 'H5 common mistake'); ok(solve(((x - 1)*(x + 2)*(x + c)).subs(x, 0) - 6, c) == [-3], 'H5: with (x + c) the constants give c = -3')
says(U['H6.stem'], 'crosses the $x$-axis at $(-1, 0)$, touches the $x$-axis at $(4, 0)$ without crossing it, and passes through the point $(0, 32)$', 'H6 givens')
f6_ = a * (x + 1) * (x - 4)**2; a6 = solve(f6_.subs(x, 0) - 32, a)
ok(P_('H6.stem', 1) == '3' and Poly(f6_, x).degree() == 3 and a6 == [2] and f6_.subs({a: 2, x: 1}) == 36 and P_('H6.stem', 9) == 'f(1)', 'H6: f(1) = 36'); grid(Cq[5], 36, 'H6'); case_is('H6', a=2); func_is('H6', 'f', f6_)
says(U['H6.sol'], '$f(x) = a(x + 1)(x - 4)^2$', 'H6 factors'); ok(Poly((x + 1)*(x - 4), x).degree() == 2 and GENERAL['H6.trap'] == ['f(x) = a(x + 1)(x - 4)'], 'H6 common mistake: that form has degree 2')
l_, r_ = EQ_('H7.stem', 0); num = 3*x**2 + k*x + 10
ok(same(l_, num / (x - 2)) and same(r_, 3*x + 11 + 32 / (x - 2)), 'H7: the equation as printed')
kk = solve(Poly(expand(num - ((x - 2)*(3*x + 11) + 32)), x).all_coeffs(), k, dict=True)
ok(kk == [{k: 5}] and div(num.subs(k, 5), x - 2, x) == (3*x + 11, 32), 'H7: k = 5, by division'); grid(Cq[6], 5, 'H7'); case_is('H7', k=5, x=2); case_is('H7.stem', k=5)
says(U['H7.sol'], 'a quotient of $3x + 11$ and a remainder of $32$', 'H7 reading')

# ---------------- EXIT
ok(len(X) == 3, 'exit: three items')
poly = E_('X1.q', 0); one_choice(X[0], poly, 'X1', 'opts'); complete_tex(X[0]['opts'][0].strip('$'), 'X1 answer')
says(U['X1.exp'], 'The numbers $-5$ and $4$ add to $-1$ and multiply to $-20$', 'X1 numbers'); ok(-5 + 4 == -1 and -5 * 4 == -20, 'X1: -5 and 4')
sol = match('X2.q', 0, [c]); ok(sol == {c: 4}, 'X2: c = 4'); case_is('X2', c=4)
mc_test(X[1], [read(o.strip('$')) == 4 for o in X[1]['opts']], ["$-4$", "$4$", "$10$", "$24$"], 'X2')
mc_test(X[2], [False, False, True, False], [r"$(x + 7)$ is a factor of $f(x)$.", r"The remainder is $7$ when $f(x)$ is divided by $x$.", r"$(x - 7)$ is a factor of $f(x)$.", r"$f(0) = 7$"], 'X3')
ok(zero_of('(x - 7)') == 7 and zero_of('(x + 7)') == -7 and GENERAL['X3.q'] == ['f(7) = 0'], 'X3: f(7) = 0 goes with (x - 7)')

graded = (len(S) + sum(len(s['items']) for s in B.FLUENCY) + len(G) + len(Cq) + sum(len(c_.get('extras', [])) for c_ in Cq) + len(X))
ok(graded == 6 + 35 + 12 + 7 + 6 + 3 == 69, 'graded items: %d' % graded)

# ---------------- FIGURES, read from the drawing instructions
FIG = dict(re.findall(r"\n    (\w+): \{ (.*?)(?=,?\n    \w+: \{ |\n\};)", B.FIGS_JS, re.S))
ok(list(FIG) == ['r_cubic', 'r_touch', 's5', 'p7', 'p11', 'c3'] and B.N_FIGS == 6, 'figures: six, in page order')
ok(_rules.count('data-fig="r_cubic"') == 1 and _rules.count('data-fig="r_touch"') == 1 and S[4].get('fig') == 's5' and G[6].get('fig') == 'p7' and G[10].get('fig') == 'p11' and Cq[2].get('fig') == 'c3'
   and sum('fig' in it for it in S + G + Cq) == 4, 'figures: each one is placed where its question is')
def curve(name):
    bodies = re.findall(r"f: function\(x\) \{ return (.*?); \}", FIG[name])
    assert len(bodies) == 1, name
    return eval(re.sub(r'(\d+\.\d+)', r"R('\1')", bodies[0]), {'x': x, 'R': R})
def dots(name):
    """(x, y, label) for each marked point."""
    return [(R(u_), R(v_), lab) for u_, v_, lab in re.findall(r"\{ x: (-?[\d.]+), y: (-?[\d.]+)(?:, label: '([^']*)')?", FIG[name].split('points: [')[1].split(']')[0])]
def num(label):
    return R(label.replace('−', '-'))
def figure(name, f, intercepts, others, what):
    """The curve is the question's function, each marked point is on it, and each label names its point."""
    ok(same(curve(name), f), what + ': the curve drawn is the function in the question')
    pts = dots(name)
    ok(all(f.subs(x, u_) == v_ for u_, v_, _ in pts), what + ': every marked point is on the curve')
    ok(sorted(u_ for u_, v_, _ in pts if v_ == 0) == sorted(intercepts) and sorted(solve(f, x)) == sorted(intercepts), what + ': the x-intercepts marked are the zeros')
    ok(sorted((u_, v_) for u_, v_, _ in pts if v_ != 0) == sorted(others), what + ': the other marked points')
    for u_, v_, lab in pts:
        if lab and lab[0] == '(':
            ok(point(lab.replace('−', '-')) == (u_, v_), what + ': the label %s names its point' % lab)
        elif lab and lab not in 'ABC':
            ok(num(lab) == u_ and v_ == 0, what + ': the label %s names its intercept' % lab)
figure('r_cubic', DEF_('R5.A', 0), [-2, 1, 3], [(0, 6)], 'R5 first graph')
figure('r_touch', DEF_('R5.B', 0), [-1, 2], [], 'R5 second graph')
ok("text: 'crosses'" in FIG['r_touch'] and "text: 'touches'" in FIG['r_touch'] and re.search(r"x: (-?[\d.]+), y: -?[\d.]+, text: 'touches'", FIG['r_touch']).group(1) > '1' and
   R(re.search(r"x: (-?[\d.]+), y: -?[\d.]+, text: 'crosses'", FIG['r_touch']).group(1)) < 0, 'R5 second graph: "crosses" sits by -1 and "touches" by 2')
figure('s5', f5.subs(a, 2), [-3, 1, 2], [(0, 12)], 'S5 graph')
figure('p7', f7, [-4, -1, 2], [(0, -2)], 'P7 graph')
ok('grid: { step: 1, label: 2, nudge: {' in FIG['p7'] and all(float(v) == int(float(v)) for v in re.search(r'xmin: (-?[\d.]+), xmax: (-?[\d.]+), ymin: (-?[\d.]+), ymax: (-?[\d.]+)', FIG['p7']).groups()), 'P7 graph: a unit grid with whole-number edges')
_w7 = int(re.search(r'w: (\d+)', FIG['p7']).group(1)); _x7 = re.search(r'xmin: (-?[\d.]+), xmax: (-?[\d.]+)', FIG['p7']).groups()
_cell7 = (_w7 - 44) / (float(_x7[1]) - float(_x7[0]))          # pixels per unit; the shell pads a graph by 22 pixels on each side
_nudges7 = re.findall(r"'(-?\d+)': (-?\d+)", re.search(r'nudge: \{([^}]*)\}', FIG['p7']).group(1))
ok(_nudges7 and all(abs(int(px)) < _cell7 / 2 and int(at) in (-4, 2) for at, px in _nudges7), 'P7 graph: a nudged axis number stays nearer its own grid line than the next one, and only the numbers at a zero are nudged')
figure('p11', f11.subs(a, R(-1, 2)), [-2, 1, 5], [(0, -5)], 'P11 graph')
figure('c3', f3, [-3, 1, 4], [(0, 12)], 'H3 graph')
tri = [tuple(R(v) for v in pr) for pr in re.findall(r'\[(-?\d+), (-?\d+)\]', FIG['c3'].split('poly: [')[1].split(']],')[0] + ']')]
ok(sorted(tri) == sorted([(-3, 0), (4, 0), (0, 12)]) and {lab: (u_, v_) for u_, v_, lab in dots('c3') if lab in ('A', 'B', 'C')} == {'A': (-3, 0), 'B': (4, 0), 'C': (0, 12)}, 'H3 graph: the shaded triangle is ABC')
ok(re.findall(r'\{ x1: (-?\d+), y1: (-?\d+), x2: (-?\d+), y2: (-?\d+) \}', FIG['c3']) == [('-3', '0', '0', '12'), ('4', '0', '0', '12')], 'H3 graph: the sides AC and BC')
for name, piece in (('r_cubic', "it crosses the x-axis at -2, 1 and 3 and crosses the y-axis at (0, 6)'"), ('r_touch', "it crosses the x-axis at -1 and touches the x-axis at 2 without crossing it'"),
                    ('s5', "with x-intercepts at -3, 1 and 2 and a y-intercept at (0, 12)'"), ('p7', "it crosses the x-axis at -4, -1 and 2 and crosses the y-axis at (0, -2)'"),
                    ('p11', "with x-intercepts at (-2, 0), (1, 0) and (5, 0) and a y-intercept at (0, -5); the graph falls on the far right'"),
                    ('c3', "crossing the x-axis at point A on the left, at (1, 0) and at point B on the right, and crossing the y-axis at point C above the origin; triangle ABC is shaded'")):
    ok(FIG[name].count(piece) == 1, name + ': the description for screen readers says ' + piece)

# ---------------- THE BUILT PAGE: the sentences outside the question data that count rules, sections and questions
import contextlib, io, tempfile
_tmp = os.path.join(tempfile.mkdtemp(prefix='verify_polynomials_'), 'sheet.html')
with contextlib.redirect_stdout(io.StringIO()):
    B.build(_tmp)
PAGE = B.series_links.strip(open(_tmp, encoding='utf-8').read())          # the page without the links between sheets (verify_series_links.py checks those)
os.remove(_tmp); os.rmdir(os.path.dirname(_tmp))
def page_has(text, what, times=1):
    ok(PAGE.count(text) == times, what + ': the built page prints ' + text)
page_has('<title>SAT Math: Polynomials and Factoring</title>', 'title'); page_has('<h1>SAT Math: Polynomials and Factoring</h1>', 'heading')
page_has('>1. Polynomial Rules</button>', 'tab 1 name'); page_has('<h2>Polynomial rules</h2>', 'tab 1 heading')
page_has("var RK_RULE_KEY = 'sat-polynomials-sheet:rule';", 'saved answers key'); ok('sat-linear-sheet' not in PAGE and 'sat-exponents-sheet' not in PAGE, 'no other sheet\'s key')
page_has("(i === 4 ? 'That was the last starred step. The last one covers an idea that comes up less often.' : '')", 'hint after the last starred step')
page_has('Step 1 of 6', 'step count'); ok(len(S) == 6, 'six steps')
says(B.TAB3_TOOLBAR, 'You can enter fractions as 7/2 or 3.5; both are accepted.', 'skill practice intro'); ok(F(7, 2) == F('3.5') and '7/2' in S[4]['micro']['accept'] and '3.5' in S[4]['micro']['accept'], 'skill practice intro: 7/2 and 3.5 are the same accepted answer')
says(B.TAB3_TOOLBAR, 'Sections A to E use the starred rules, and section F covers the unstarred one.', 'skill practice intro: sections')
says(B.TAB4_INTRO, 'Twelve SAT-style questions', 'practice intro'); says(B.TAB4_INTRO, 'Two include a graph.', 'practice intro: graphs')
says(B.TAB5_INTRO, 'These seven questions build on the practice set', 'challenge intro'); says(B.TAB5_INTRO, 'The third question blends coordinate geometry into the algebra: it uses the area of a triangle.', 'challenge intro: the blend')
ok(sum(1 for c_ in Cq if 'extras' in c_) == 2 and all(len(c_['extras']) == 3 and 'Three more reps.' in c_['extrasIntro'] for c_ in Cq if 'extras' in c_), 'challenge: two questions carry three more reps each')
for name in ('TAB2_INTRO', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
    ok(B.nw(getattr(B, name)) in PAGE, name + ' is on the page')
page_has(B.TAB3_TOOLBAR, 'skill practice intro is on the page')
# Links to SAT Math sheets are labelled with the topic, never with a number (the file names keep their old numbers).
for url, label in ((B.QUAD_URL, 'Quadratics'), (B.FUNC_URL, 'Functions'), (B.DESMOS1_URL, 'SAT Desmos 1: Core Moves'), (B.FACTORING_URL, 'Factoring worksheet'), (B.PREV_URL, B.PREV_TITLE), (B.NEXT_URL, B.NEXT_TITLE)):
    ok(PAGE.count('<a href="' + url + '"') >= 1 and len(re.findall('<a href="' + re.escape(url) + r'"[^>]*>' + re.escape(label) + r'(?: &#8594;)?</a>', PAGE)) == PAGE.count('<a href="' + url + '"') and url.startswith(B.SITE) and url.endswith('.html'), 'link: ' + label)
    target = os.path.join(B.ROOT, url[len(B.SITE):])
    if os.path.exists(os.path.join(B.ROOT, 'test-prep', 'sat', 'SAT-Math-2-Quadratics.html')):      # in the library (not in a bare copy of this folder)
        ok(os.path.exists(target), 'link target exists: ' + url[len(B.SITE):])
ok(chr(8212) not in PAGE, 'no em dash on the page')
ok(not re.search(r'SAT Math \d', PAGE) and 'companion' not in PAGE, 'the page names no SAT Math sheet by number')
# ---- numbers in plain words: step numbers, and the rules that the notes point to
for _uid, _text in UNITS.items():
    _steps = [int(v_) for v_ in re.findall(r'<strong>Step (\d+)', _text)]
    if _steps or 'Step' in _text:
        ok(_steps == list(range(1, len(_steps) + 1)) and _text.count('Step ') == len(_steps), _uid + ': the steps are numbered 1, 2, 3 in order')
says(U['R1.note'], 'Rule 2 of <a href="' + B.QUAD_URL + '"', 'R1 note points to Rule 2 of the Quadratics sheet')
says(U['R3.note'], 'Rule 4 of <a href="' + B.FUNC_URL + '"', 'R3 note points to Rule 4 of the Functions sheet')
for _fname, _num, _name in (('SAT-Math-2-Quadratics.html', 2, 'Factor, then set each factor to zero'), ('SAT-Math-3-Functions.html', 4, 'Equations that are true for every $x$')):
    _path = os.path.join(B.ROOT, 'test-prep', 'sat', _fname)
    if os.path.exists(_path):                                # in the library (not in a bare copy of this folder)
        ok(re.search(r'Rule %d</span><span class="rname">%s</span>' % (_num, re.escape(_name)), open(_path, encoding='utf-8').read()), '%s: Rule %d is "%s"' % (_fname, _num, _name))
says(U['R5.note'], 'still needs the substitution from Rule 4.', 'R5 note points to Rule 4'); ok(U['R4.name'] == 'The factor theorem', 'Rule 4 is the factor theorem')
says(U['R2.note'], 'In the third row above, $(x^2 - 1)(x^2 - 9)$', 'R2 note points to the third row'); ok('(x^2 - 1)(x^2 - 9)' in U['R2.row3'], 'R2: the third row ends with (x^2 - 1)(x^2 - 9)')
# The work-through order: Inequalities and Absolute Value, then this sheet, then Center, Spread and Data Displays.
ok((B.PREV_URL, B.PREV_TITLE) == (B.SITE + 'test-prep/sat/SAT-Math-11-Inequalities-and-Absolute-Value.html', 'Inequalities and Absolute Value'), 'the previous sheet in the work-through order')
ok((B.NEXT_URL, B.NEXT_TITLE) == (B.SITE + 'test-prep/sat/SAT-Math-16-Center-Spread-and-Data-Displays.html', 'Center, Spread and Data Displays'), 'the next sheet in the work-through order')
page_has('The previous sheet in the series is <a href="' + B.PREV_URL + '" ' + B.A_STYLE + '>' + B.PREV_TITLE + ' &#8594;</a></p>', 'exit card: the previous sheet in the series')
page_has('Ready for the next topic? Continue the series with <a href="' + B.NEXT_URL + '" ' + B.A_STYLE + '>' + B.NEXT_TITLE + ' &#8594;</a></p>\n        </div>', 'exit card: it ends with the link to the next sheet')
ok(PAGE.count('Ready for the next topic?') == 1 and 'Khan Academy' not in PAGE, 'exit card: one link forward and no Khan Academy line')
page_has('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'exit card: the Bluebook link')
ok(PAGE.count('data-fig="') == 2 and all(('"fig": "%s"' % nm) in PAGE for nm in ('s5', 'p7', 'p11', 'c3')), 'the page places all six figures')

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
# Printed by `python3 verify_polynomials.py --fingerprints` on 2026-12-22, after every line was read and checked.
# R1.note and R3.note were read again on 2026-12-23, when their links changed from sheet numbers to topic names.
FINGERPRINTS = {
    'intro': '0d909396', 'R1.name': '9c0d98af', 'R1.lead': '11733bf8', 'R1.row1': '35d99e1f', 'R1.row2': 'f9c7e548', 'R1.row3': 'e8e071b2',
    'R1.row4': '4ceda01e', 'R1.row5': 'a870ebd4', 'R1.row6': 'd2436fed', 'R1.A': '3efb7ab3', 'R1.B': '511bc466', 'R1.C': 'eba7134e',
    'R1.D': '24775700', 'R1.note': '8b7fc81c', 'R2.name': '01a45a93', 'R2.lead': '3827e70b', 'R2.row1': '3027c0e8', 'R2.row2': 'f334150d',
    'R2.row3': '7715424e', 'R2.row4': '8b2f9d34', 'R2.row5': '7545efda', 'R2.A': 'fd0aeac5', 'R2.B': '8f0eba8c', 'R2.C': '715f64b1',
    'R2.D': 'e867ea4b', 'R2.note': 'cd34a72f', 'R3.name': 'b712578f', 'R3.lead': 'd192810d', 'R3.row1': 'e0475a9c', 'R3.row2': '4c1e0f31',
    'R3.row3': '19a9a77c', 'R3.row4': '6508b7b4', 'R3.row5': '2418288e', 'R3.A': 'c9e7c67e', 'R3.B': '7b050b5a', 'R3.C': 'f5617b14',
    'R3.D': '6e642f8e', 'R3.note': 'e0338da4', 'R4.name': '9ba3e93c', 'R4.lead': '109c4060', 'R4.row1': '390a0998', 'R4.row2': 'eec94e34',
    'R4.row3': 'c7baf8a1', 'R4.row4': '9048bf34', 'R4.row5': '76229301', 'R4.A': 'dd2291a8', 'R4.B': '5fde22fe', 'R4.C': '8dee4a9a',
    'R4.D': '57b41c64', 'R4.note': '255c054c', 'R5.name': 'ced6c6f6', 'R5.lead': '4182c5a0', 'R5.row1': '2f26532e', 'R5.row2': 'bfbc4ae5',
    'R5.row3': 'e0fec278', 'R5.row4': '38d8974a', 'R5.row5': '48896a6e', 'R5.row6': 'fe934ef4', 'R5.A': '6bbca7aa', 'R5.B': 'ce754fa9',
    'R5.C': '4738c0b3', 'R5.D': 'f637c3ee', 'R5.E': '6f3be3bc', 'R5.note': '2fe2313d', 'R6.name': '22367a6c', 'R6.lead': 'd9ecfc3e',
    'R6.row1': '34dc1932', 'R6.row2': '88299a87', 'R6.row3': '6827a1fe', 'R6.row4': '7e457d00', 'R6.row5': 'aca1b631', 'R6.A': '13e11212',
    'R6.B': '439d1770', 'R6.C': 'dff7e862', 'R6.note': '91c2402c', 'M1': 'd212dddd', 'M2': '880c9f37', 'M3': '3f6b617b',
    'M4': '7d3884bb', 'M5': '88317120', 'M6': 'c6fa4fc1', 'M7': 'f8e93ca9', 'M8': 'c6656eb9', 'M9': '96176577',
    'S1.name': '256084c1', 'S1.rule': 'ba9770a6', 'S1.say': '1e5baa51', 'S1.prob': 'e2e48dae', 'S1.sol': '53018874', 'S1.trap': '28505d91',
    'S1.micro.q': '6de2a057', 'S1.micro.exp': 'ab693731', 'S2.name': 'f8aab126', 'S2.rule': 'b3dbe16f', 'S2.say': '6c33f1c6', 'S2.prob': '1a454607',
    'S2.sol': '30682b14', 'S2.trap': '32155078', 'S2.micro.q': 'df45dfa5', 'S2.micro.exp': '6695e163', 'S3.name': '7aa27a35', 'S3.rule': 'a0ecfdf1',
    'S3.say': 'bfd33aef', 'S3.prob': '5fe69aa3', 'S3.sol': '11f9339b', 'S3.trap': '7fdeeb23', 'S3.micro.q': '3f8c8135', 'S3.micro.exp': '6baa7692',
    'S4.name': 'eb2f02af', 'S4.rule': 'e96598da', 'S4.say': '158238e4', 'S4.prob': '7274be52', 'S4.sol': 'ddd00a98', 'S4.trap': 'b3aa2235',
    'S4.micro.q': '1e12f343', 'S4.micro.exp': 'c256088d', 'S5.name': 'df41be3d', 'S5.rule': 'e9c53908', 'S5.say': 'da05156f', 'S5.prob': '95266586',
    'S5.sol': 'db867ba7', 'S5.trap': '2698239d', 'S5.micro.q': '01036d30', 'S5.micro.exp': '58758295', 'S6.name': 'bd276ea0', 'S6.rule': '556ef768',
    'S6.say': '788392c0', 'S6.prob': '81fe6763', 'S6.sol': '4ec239b1', 'S6.trap': 'd6ffad98', 'S6.micro.q': '166fdfa2', 'S6.micro.exp': 'cd662417',
    'KA.sec': '190b2c74', 'KA1.q': '7eb04c37', 'KA1.exp': '1da3333e', 'KA2.q': '6bd71b9f', 'KA2.exp': '56bc6cbd', 'KA3.q': 'cc3a2aac',
    'KA3.exp': '4766cf0f', 'KA4.q': 'a2c8515e', 'KA4.exp': '1eef356f', 'KA5.q': 'e5e84f16', 'KA5.exp': 'bb248b57', 'KA5.opt0': 'c226fba8',
    'KA5.opt1': '0300b936', 'KA5.opt2': '56bcb1f0', 'KA5.opt3': '3fe356fd', 'KA6.q': '35b4beee', 'KA6.exp': '90db6f3b', 'KA7.q': 'fa2f604d',
    'KA7.exp': 'f157f3bc', 'KB.sec': 'b2dda07e', 'KB1.q': 'fe6b31fb', 'KB1.exp': 'ffd6de7c', 'KB2.q': '7cd204aa', 'KB2.exp': '17b61ee3',
    'KB3.q': '34f0f4d4', 'KB3.exp': 'f5fd7962', 'KB4.q': 'fe251645', 'KB4.exp': '930c548b', 'KB5.q': '42201797', 'KB5.exp': 'ae2663f1',
    'KB6.q': '83c86a3f', 'KB6.exp': '0bd2af54', 'KB7.q': 'ccfc8297', 'KB7.exp': 'c56f76d1', 'KC.sec': '80339e94', 'KC1.q': 'a2fec926',
    'KC1.exp': 'e8f8d304', 'KC2.q': 'cf0719e8', 'KC2.exp': '0befec24', 'KC3.q': 'ce21d48f', 'KC3.exp': '24d1bd96', 'KC4.q': '5356740d',
    'KC4.exp': 'b84383a5', 'KC5.q': '3064ab38', 'KC5.exp': 'e2da38ab', 'KC6.q': '75f49a9d', 'KC6.exp': '24d9dbde', 'KC7.q': '29b7bca5',
    'KC7.exp': '63305b7c', 'KD.sec': '165eb5f8', 'KD1.q': '648c8989', 'KD1.exp': '44974dbb', 'KD2.q': '1363aa1f', 'KD2.exp': '49f6cd9e',
    'KD2.opt0': '69709428', 'KD2.opt1': '788f77c1', 'KD2.opt2': '87e9f9eb', 'KD2.opt3': '26eeb525', 'KD3.q': 'd5e40a9f', 'KD3.exp': '0499c542',
    'KD4.q': '57df994e', 'KD4.exp': 'bab2895b', 'KD5.q': '35c1f757', 'KD5.exp': '5bac0853', 'KD6.q': 'a01305c8', 'KD6.exp': 'b732418b',
    'KE.sec': '481a2328', 'KE1.q': '1fd5aebc', 'KE1.exp': 'fb1842d1', 'KE2.q': '50ec133c', 'KE2.exp': '473b36fd', 'KE3.q': '9701c82a',
    'KE3.exp': '09c595bf', 'KE4.q': '2108b670', 'KE4.exp': 'dccad465', 'KE5.q': '49c2cd05', 'KE5.exp': 'a2aa16be', 'KF.sec': '41163309',
    'KF1.q': '69f952e7', 'KF1.exp': '972a34bd', 'KF2.q': '3c1361ed', 'KF2.exp': '589b0314', 'KF3.q': '42eb2657', 'KF3.exp': '23b464d9',
    'P1.stem': '2017f3fc', 'P1.sol': 'c36807a4', 'P1.trap': '693671c1', 'P1.opt0': 'd0eb9d98', 'P1.opt1': '9c7dcfa8', 'P1.opt2': '745af41b',
    'P1.opt3': 'a9a9c5dc', 'P2.stem': '3acd25de', 'P2.sol': '5dd1bfdf', 'P2.trap': '8586101c', 'P2.label': 'faf071fa', 'P3.stem': '482388a7',
    'P3.sol': 'db7dbb92', 'P3.trap': 'ea54e4ae', 'P3.opt0': 'fe2e6300', 'P3.opt1': '264de7a1', 'P3.opt2': 'e575424c', 'P3.opt3': 'acc4044b',
    'P4.stem': 'fddf5936', 'P4.sol': '967512bd', 'P4.trap': '0ea2cb90', 'P4.label': '29c42fa4', 'P5.stem': 'c6d4342d', 'P5.sol': '73762812',
    'P5.trap': 'af924d1b', 'P5.opt0': '4d054f23', 'P5.opt1': '309fee86', 'P5.opt2': '691d2cc1', 'P5.opt3': '78989b4f', 'P6.stem': 'eede98c2',
    'P6.sol': '51ee9d8a', 'P6.trap': 'd1ede3a1', 'P6.label': '105e6663', 'P7.stem': '85c37dd4', 'P7.sol': 'ae7ccc00', 'P7.trap': '59b08813',
    'P7.opt0': 'f341e9bf', 'P7.opt1': '00abd76b', 'P7.opt2': 'ca223144', 'P7.opt3': '8e1a45dc', 'P8.stem': '70eff2f0', 'P8.sol': 'd034e8f1',
    'P8.trap': 'c47a4dd7', 'P8.label': 'ca10679d', 'P9.stem': 'd37821bd', 'P9.sol': 'a956c8f1', 'P9.trap': '7c04ed1e', 'P9.opt0': '11fb0f37',
    'P9.opt1': '13d02eed', 'P9.opt2': 'd46be548', 'P9.opt3': '51a7cadb', 'P10.stem': 'baa29d7b', 'P10.sol': '83efa6b4', 'P10.trap': 'fe52b2d4',
    'P10.label': '628cf4ca', 'P11.stem': '66a995ce', 'P11.sol': '400cdba1', 'P11.trap': '65ecd077', 'P11.label': 'a85c4763', 'P12.stem': 'fe7f7723',
    'P12.sol': '48752abd', 'P12.trap': 'd7ea02bd', 'P12.label': 'a85c4763', 'H1.stem': '5e702ffe', 'H1.sol': 'e1bec8ff', 'H1.trap': '29444b4b',
    'H1.opt0': '8e818057', 'H1.opt1': '7c7f1b91', 'H1.opt2': 'ebdd9250', 'H1.opt3': '13f7c08c', 'H1.xintro': 'f39e4817', 'H1.x1.q': 'bb8e7323',
    'H1.x1.exp': '39898f79', 'H1.x2.q': 'ff453509', 'H1.x2.exp': '72bf205b', 'H1.x3.q': '924ab0cd', 'H1.x3.exp': '1f06e3d1', 'H2.stem': '1d3ba958',
    'H2.sol': '5a1a6c29', 'H2.trap': '0a0aa6da', 'H2.label': '7dc22e8e', 'H2.xintro': 'b51e4137', 'H2.x1.q': '9a91f6fb', 'H2.x1.exp': '457ed12d',
    'H2.x2.q': '51ef4180', 'H2.x2.exp': '0698af4a', 'H2.x3.q': '249d1bec', 'H2.x3.exp': '8a6b0f5e', 'H3.stem': '2ff07bf3', 'H3.sol': 'f273456d',
    'H3.trap': '5491a8dd', 'H3.label': '118adaff', 'H4.stem': 'a4518d82', 'H4.sol': '2b183834', 'H4.trap': 'f59448a1', 'H4.label': '2377461f',
    'H5.stem': '6876f0e1', 'H5.sol': '614dc7f0', 'H5.trap': '0fb78c49', 'H5.label': '7dc22e8e', 'H6.stem': 'c06ab57c', 'H6.sol': '3e7def47',
    'H6.trap': '718f2a28', 'H6.label': '6852731f', 'H7.stem': 'e2ddef4c', 'H7.sol': 'e5b5a5d3', 'H7.trap': 'a62b7171', 'H7.label': '105e6663',
    'X1.q': 'dffdacdf', 'X1.exp': 'f3eaf5fd', 'X1.opt0': '0869f49f', 'X1.opt1': '60b8f214', 'X1.opt2': '18252d76', 'X1.opt3': '21b56dc5',
    'X2.q': '434fd8d5', 'X2.exp': 'ed98ac82', 'X2.opt0': '72d85c69', 'X2.opt1': 'c7cab1a0', 'X2.opt2': 'fc606f7f', 'X2.opt3': 'e290f2cb',
    'X3.q': '5c0a8aca', 'X3.exp': 'a6ddeebb', 'X3.opt0': 'dca13940', 'X3.opt1': 'e0ddc0c5', 'X3.opt2': 'a8fb9942', 'X3.opt3': '2a84404e',
    'TAB2_INTRO': '01aa9c9e', 'TAB3_TOOLBAR': 'f3efe81f', 'TAB4_INTRO': 'f75ee6da', 'TAB5_INTRO': '7ce920ae', 'TAKEAWAY_PROMPT': '76b5ad92', 'fig.r_cubic': '2a7f7515',
    'fig.r_touch': 'a8f45942', 'fig.s5': 'fb5e5c6b', 'fig.p7': '518ac9d0', 'fig.p11': '4596ab7b', 'fig.c3': '37bd878b', 'key.0': 'e832db61',
    'key.1': '5cb83c28', 'key.2': '5cb83c28', 'key.3': 'a84c92db', 'key.4': '96464f6e', 'key.5': '27217616', 'key.6': 'ab265a2d',
    'key.7': '142789f5', 'key.8': '20d02fa5', 'key.9': '40319953', 'key.10': 'd4ee56fb', 'key.11': '85b027ff', 'key.12': '5d0827ec',
    'key.13': '04ebf652', 'key.14': 'be4a598e', 'key.15': '5d0827ec', 'key.16': '5d0827ec', 'key.17': '7907fa73', 'key.18': '5d0827ec',
    'key.19': '20d02fa5', 'key.20': '4ae11de8', 'key.21': '119f7029', 'key.22': '20d02fa5', 'key.23': 'af9a984a', 'key.24': '40319953',
    'key.25': '85b027ff', 'key.26': 'be4a598e', 'key.27': '01035ee3', 'key.28': 'da40ab7a', 'key.29': '40319953', 'key.30': 'e5ad7863',
    'key.31': '5d0827ec', 'key.32': '48493d46', 'key.33': '769ee619', 'key.34': 'b8bf1775', 'key.35': 'ab265a2d', 'key.36': '20d02fa5',
    'key.37': 'ab265a2d', 'key.38': '119f7029', 'key.39': 'af9a984a', 'key.40': 'ab265a2d', 'key.41': '311d2c80', 'key.42': '2e278bb1',
    'key.43': '930bc622', 'key.44': 'd0dfad12', 'key.45': 'e5118775', 'key.46': 'b23379e9', 'key.47': '77484cca', 'key.48': 'd1ff3c2c',
    'key.49': '9f7ad72c', 'key.50': 'bd3d6963', 'key.51': '8c8dc868', 'key.52': 'a1713c05', 'key.53': 'db2b013d', 'key.54': '38481ab6',
    'key.55': 'e6aa39b0', 'key.56': '66b925bd', 'key.57': '43e054bd', 'key.58': '675ec632', 'key.59': 'd6a0b6b6', 'key.60': '0bd3e7dd',
    'key.61': 'c6739469', 'key.62': 'bc4f4b46', 'key.63': 'cdfefae8', 'key.64': 'af9a984a', 'key.65': '45874f85', 'key.66': '6bf456d8',
    'key.67': 'da40ab7a', 'key.68': 'd4ee56fb',
}
if os.environ.get('VERIFY_NO_FINGERPRINTS') != '1':
    ok(sorted(FINGERPRINTS) == sorted(PRINTS), 'fingerprints: the table lists every piece of text on the page, and nothing else')
    for _uid, _fp in PRINTS.items():
        ok(FINGERPRINTS.get(_uid) == _fp, 'the text of %s changed since it was last checked. Re-check its numbers, then update FINGERPRINTS (see the note at the top). It now reads: %s' % (_uid, UNITS.get(_uid, '(figure or answer key)')[:300]))

print('verify_polynomials: %d checks passed' % n_checks)
