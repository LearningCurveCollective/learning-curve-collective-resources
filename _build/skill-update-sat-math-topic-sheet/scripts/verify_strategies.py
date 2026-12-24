#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math Strategies sheet (needs sympy).
Run: python3 verify_strategies.py   -> prints the number of checks; exits non-zero on any failure.

Three layers, so that a number cannot change in build_strategies.py without this script noticing:

1. ANSWERS. Every answer is recomputed here from the question as the page prints it (the equation, the
   points and the choices are read from the page text and the question is solved again), and compared
   with what the builder stores: the accepted typed form, the index of the correct choice and the choice
   strings. Each multiple-choice item is checked to have one correct choice. Each question is also
   checked to carry the strategy its solution names.
2. EQUATIONS. Every equation printed in a strategy card, a solution, an explanation or a common mistake
   is read from the page text itself, turned into sympy, and tested: it has to be an identity, or true
   for the values that the question leads to (the CTX table). The few lines that cannot be tested this
   way (a general form, an equation named as having no solution, a value named as a mistake, an answer
   choice that is an equation) are listed word for word in GENERAL.
   FORMULAS (layer 2b). A formula that is not an equation, such as $x + 4$, $5 - 6$ or the point $(0, 6)$,
   states nothing to test on its own. Each one has to be accounted for: layer 1 reads it by name, or it
   agrees with another formula of the same question (it equals one, a part of one, or the value of one
   for the values the question leads to). Answer choices are left to layer 1, which evaluates all four.
3. FINGERPRINTS. A short fingerprint of every piece of text, taken when it was last read and checked.
   If you edit a sentence, re-check its numbers, then print a new table with
   `python3 verify_strategies.py --fingerprints` and paste it over FINGERPRINTS below.
   (VERIFY_NO_FINGERPRINTS=1 skips this layer; the planted-error test uses that to measure layers 1 and 2.)

Other options: --audit lists the equations that fail layer 2, --ground lists the formulas that fail layer 2b,
--show S12.sol P3 prints those pieces of text as the page has them, and VERIFY_DEBUG=1 prints every failed
check instead of stopping at the first.

Planted-error test, 2026-12-23: one number or sign at a time was changed in the question data of the builder
and the checker was run with the fingerprints off (1,178 changes). The first 501 showed which formulas nothing
read, which is why layer 2b exists. What layers 1 and 2 leave to the fingerprints by design: a wrong choice that
is changed to another wrong value, and the drawing windows and pixel sizes of the two figures."""
import contextlib, hashlib, io, os, re, sys, tempfile
from fractions import Fraction as F
from sympy import symbols, Rational as R, simplify, expand, solve, Eq, Poly, sqrt, pi

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_strategies as B

n_checks = 0
def ok(cond, what):
    global n_checks
    n_checks += 1
    if os.environ.get('VERIFY_DEBUG') and not cond:
        print('FAILED: ' + what); return
    assert bool(cond), 'FAILED: ' + what

x, y, a, b, c, d, h, k, m, n, p, r, s, t, w, L_, V, P = symbols('x y a b c d h k m n p r s t w L V P', real=True)
SYM = {v.name: v for v in (x, y, a, b, c, d, h, k, m, n, p, r, s, t, w, L_, V, P)}
SYM['Q'] = pi                                             # \pi is read as the letter Q (see _prep)
def same(e1, e2):
    try:
        dif = simplify(e1 - e2)
    except Exception:
        return False
    return dif == 0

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
unit('legend', re.search(r'<div class="legend">(.*?)</div>\n<div class="ref-h">', _rules, re.S).group(1))
unit('fit.lead', re.search(r'<div class="ref-h">Which strategy fits\?</div>\n<p>(.*?)</p>', _rules, re.S).group(1))
_fit_rows = re.findall(r'<tr><td>(.*?)</td><td class="fname">(.*?)</td></tr>', B.CHOOSER)
for j, row in enumerate(_fit_rows, 1):
    unit('fit.row%d' % j, row[0] + ' | ' + row[1])
_starts = [mt.start() for mt in re.finditer(r'<div class="ref-rule ess" id="', _rules)] + [_rules.index('<hr class="ref-divider">')]
_cards = [_rules[_starts[i]:_starts[i + 1]] for i in range(len(_starts) - 1)]
ok(len(_cards) == 4 and len(B.STRATEGIES) == 4, 'tab 1: four strategy cards')
KINDS = {}
for i, card in enumerate(_cards, 1):
    tag = re.search(r'<div class="ref-rule ess" id="([^"]*)"><div class="ref-rule-line"><span class="rtag">(.*?)</span><span class="rname">(.*?)</span>', card)
    key_, num_, name_, short_, anchor_ = B.STRATEGIES[i - 1]
    ok(tag.group(2) == 'Strategy %d' % i and num_ == i, 'card %d is numbered Strategy %d' % (i, i))
    ok(tag.group(1) == anchor_ and tag.group(3) == name_, 'card %d carries the anchor %s and the name %s' % (i, anchor_, name_))
    unit('R%d.name' % i, tag.group(3))
    unit('R%d.lead' % i, re.search(r'<p class="ref-lead">(.*?)</p>', card, re.S).group(1))
    for j, row in enumerate(re.findall(r'<div class="frow"><div class="flabel">(.*?)</div><div class="fmath">(.*?)</div></div>', card, re.S), 1):
        unit('R%d.row%d' % (i, j), row[0] + ' | ' + row[1])
    for letter, kind, text in re.findall(r'<div class="ref-ex"><span class="exlab">Example (\w)</span><strong>(.*?)</strong> (.*?)</div>\n', card, re.S):
        unit('R%d.%s' % (i, letter), kind + ' | ' + text)
        KINDS[(i, letter)] = kind
    unit('R%d.note' % i, re.search(r'<div class="ref-note">(.*?)</div>\n</div>\s*$', card, re.S).group(1))
ok(sorted(KINDS) == [(i, L) for i in (1, 2, 3, 4) for L in 'ABC'], 'tab 1: each strategy has Examples A, B and C')
unit('mistakes.lead', re.search(r'Common mistakes and what to check</div>\n<p>(.*?)</p>', _rules, re.S).group(1))
_cases = re.findall(r'<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake (\d+)</span><span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', _rules, re.S)
ok([int(c_[0]) for c_ in _cases] == list(range(1, 9)), 'tab 1: common mistakes 1 to 8')
for num, name, text in _cases:
    unit('M%s' % num, name + ' | ' + text)

S, G, Cq, X = B.STEPS, B.GAUNTLET, B.CHALLENGE, B.EXIT
for i, st in enumerate(S, 1):
    for key in ('name', 'rule', 'say', 'prob', 'sol', 'trap'):
        unit('S%d.%s' % (i, key), st[key])
    unit('S%d.micro.q' % i, st['micro']['q']); unit('S%d.micro.exp' % i, st['micro']['exp'])
    for o, opt in enumerate(st['micro'].get('opts', [])):
        unit('S%d.micro.opt%d' % (i, o), opt)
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
for i, it in enumerate(X, 1):
    unit('X%d.q' % i, it['q']); unit('X%d.exp' % i, it['exp'])
    for o, opt in enumerate(it['opts']):
        unit('X%d.opt%d' % (i, o), opt)
for name in ('TAB2_INTRO', 'TAB2_HOW', 'TAB3_TOOLBAR', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
    unit(name, getattr(B, name))
if '--show' in sys.argv:                                 # python3 verify_strategies.py --show S12.sol P3 : print those units as the page has them
    for _want in sys.argv[sys.argv.index('--show') + 1:]:
        for _uid, _text in UNITS.items():
            if _uid == _want or _uid.startswith(_want + '.'):
                print('%s: %s\n' % (_uid, _text))
    sys.exit(0)

# =====================================================================================================
# Layer 2: a small reader for the math on the page (LaTeX to sympy), and the equation audit.
# =====================================================================================================
class Unreadable(Exception):
    pass

def _prep(s):
    for old, new in (('\\left', ''), ('\\right', ''), ('{,}', ''), ('\\,', ' '), ('&nbsp;', ' '), ('\\cdot', '*'), ('\\times', '*'), ('\\div', '/'), ('\\%', '/100'), ('\\pi', ' Q ')):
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
                return self.funcs[tx].subs(x, arg)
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
JOINS = (' becomes ', ', which is ', ', which factors as ')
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

# The values each question leads to: CTX[unit or question] = one case, or a list of cases (the values a solution
# tests one after another, two points on a graph). An equation passes if it is an identity, or if it holds in one
# of the cases. A string key names a function as the unit uses it ('f': f as sympy in x).
# Which value is the answer is decided in layer 1, not here.
CTX = {
    'R1.row6': {x: 5}, 'R1.A': {t: 3, d: 12}, 'R1.C': {x: 5},
    'R2.row5': {a: 3, h: -2, k: -7}, 'R2.row6': [{x: 0}, {x: 1}], 'R2.A': {a: 4, b: 2}, 'R2.B': {k: 9, c: -12},
    'R2.C': {x: 10, y: 1, h: 6, k: -1, r: sqrt(20)},                    # (10, 1) is a point on the circle
    'R3.row6': {x: 0}, 'R3.A': {x: 2, y: 5, k: 2}, 'R3.B': [{x: 1, y: 5, a: 3, b: 2}, {x: 2, y: 16, a: 3, b: 2}], 'R3.C': {x: 3, k: -1},
    'R4.A': [{x: 12}, {x: 9}], 'R4.C': [{x: 1}, {x: 3}],
    'M1': [{x: 1}, {x: 0}], 'M2': {x: 2}, 'M3': {t: 3}, 'M5': {a: 3, b: 12}, 'M7': {x: 2, y: 9, a: 2},
    'S1': {s: 5, c: 20, n: 10}, 'S1.micro': {p: 2, d: 3},
    'S3': {x: 3}, 'S3.trap': {x: 2}, 'S3.micro': {x: 2},
    'S4': {a: 4, b: -6}, 'S4.micro': {b: 3},
    'S5': {a: 4, c: -10}, 'S5.micro': {a: 7},
    'S6': {h: -4, k: 17, 'g': -3 * (x + 4)**2 + 17}, 'S6.micro': {x: 13, y: -2, k: -2},      # (13, -2) is a point on the circle
    'S7': {x: 4, y: 35, k: 3}, 'S7.micro': {x: 4, y: 17, b: -3},
    'S8': [{x: 0, a: 3, b: -2, c: -5, 'f': a * x**2 + b * x + c}, {x: 1, a: 3, b: -2, c: -5}, {x: 2, a: 3, b: -2, c: -5}], 'S8.micro': {a: 7, 'f': a * 2**x},
    'S9': {x: 4, y: -2, a: 5, b: 3}, 'S9.micro': {x: 4, y: 0, m: 2},
    'S10': [{x: 11}, {x: 2}, {x: 5}], 'S10.trap': [{x: 11}, {x: 2}], 'S10.micro': [{x: 5}, {x: 2}],
    'S11': [{w: 6}, {w: R(15, 2)}],
    'S12.trap': {x: 3, y: 5}, 'S12.micro': {x: 2},
    'KA2': {a: 5, b: 13}, 'KA3': {x: 2, y: 45, c: 5}, 'KA4': {x: 9}, 'KA8': {a: 3, b: 4, 'f': a * x + b},
    'KB3': {y: 100, x: 125}, 'KB4': {x: 3}, 'KB5': {m: 3, h: 2}, 'KB6': {x: 3},
    'KC1': {k: 11}, 'KC2': {b: 9}, 'KC3': {c: 7}, 'KC4': {a: 4}, 'KC6': {x: 11, y: 10, r: 8}, 'KC7': {x: 1, y: 1, c: 5},     # points on the circle and on the line
    'KD1': {x: 3, y: 19, m: 5}, 'KD2': {x: 2, y: 11, c: 7}, 'KD3': {k: 4, 'f': k * 3**x}, 'KD4': {x: 4, y: 18, a: 2}, 'KD5': {x: 2, k: 8},
    'KD6': [{x: 0, y: 6, a: 3, b: 6}, {x: 2, y: 12, a: 3, b: 6}],
    'KE1': [{x: 6}, {x: -7}], 'KE2': [{x: 5}, {x: -3}], 'KE3': [{x: 4}, {x: 1}], 'KE5': {x: 3},
    'P1': {p: 4, s: 10, m: 2}, 'P2': {x: 3, c: -8, 'f': 2 * x**2 + c}, 'P3': [{x: -5}, {x: 7}], 'P4': {a: 7, b: 3}, 'P6': {k: 6},
    'P7': [{x: 0, y: 6, a: -2, c: 6}, {x: 2, y: -2, a: -2, c: 6}], 'P8': {L_: 10}, 'P9': {x: 2},
    'P10': {t: 6, P: 52, c: 13, 'P': c * 2**(x / 3)}, 'P10.trap': [{t: 0}, {t: 6}], 'P11': {a: 4, b: 24}, 'P12': [{t: 0}, {t: 2}, {t: 4}],
    'H1': {y: 100, p: 25, x: 125}, 'H2': {x: 3, y: -4, a: 4, c: 24},                        # (3, -4) is a point on the line, with no zero to hide a term
    'H3': {x: 1, y: -1}, 'H3.sol': [{x: 1, y: -1}, {x: 5, y: 3}, {x: 0}, {x: 3}, {x: 4}],
    'H5': [{x: 1, y: 11, a: 5, k: -9}, {x: 4, y: -4, a: 5, k: -9}], 'H6': {a: 2, b: 9},
    'X1': {d: 1, h: 2}, 'X2': {a: 9, b: 6}, 'X3': {x: 3, y: 20, a: 2}, 'X4': {x: 6},
}
MIN_TESTED = 405

def context(uid):
    """The cases and functions for a unit: its own entry, or its question's. A quick check never borrows the main question's values."""
    parts = uid.split('.')
    keys = ['.'.join(parts[:i]) for i in range(len(parts), 0, -1)]
    if len(parts) >= 2 and parts[1] == 'micro':
        keys = [kk for kk in keys if kk != parts[0]]
    for kk in keys:
        if kk in CTX:
            entry = CTX[kk]
            cases = entry if isinstance(entry, list) else [entry]
            funcs = {name: f for name, f in cases[0].items() if isinstance(name, str)}
            return [{s_: v for s_, v in cs.items() if not isinstance(s_, str)} for cs in cases], funcs
    return [{}], {}

def holds(sides, cases, funcs):
    """True if the chain of sides is an identity, or holds in one of the cases."""
    if all(same(sides[0], sd) for sd in sides[1:]):
        return True
    # An equation in x alone, of degree 2 or more, is the question's equation (or its squared form):
    # every value listed for the question has to satisfy it, not only one of them.
    need_all = False
    if len(cases) > 1 and all(set(cs) == {x} for cs in cases) and len(sides) == 2:
        dif = expand(sides[0] - sides[1])
        need_all = dif.is_polynomial(x) and dif.free_symbols == {x} and max(Poly(expand(sd), x).degree() for sd in sides) >= 2
    passed = 0
    for cs in cases:
        vals = []
        for sd in sides:
            v = sd
            for _ in range(3):
                v = v.subs(cs, simultaneous=True) if hasattr(v, 'subs') else v
            vals.append(v)
        if all(same(vals[0], v) for v in vals[1:]):
            if not need_all:
                return True
            passed += 1
    return need_all and passed == len(cases)

# Lines that cannot be tested as an equation: a general form, an equation the page names as having no solution,
# a value named as a mistake or as a choice that fails, an answer choice that is an equation. Word for word.
# Layer 1 checks each of these claims another way.
GENERAL = {
    'R2.row3': ['ax + b = cx + d', 'a = c', 'b = d'],
    'R2.row4': ['a = c'],
    'R3.row5': ['f(3) = 7'],
    'R3.A': ['k = 1', 'k = 3'],
    'S5.micro.q': ['7x - 3 = ax + 9'],
    'S6.rule': ['(x - h)^2 + (y - k)^2 = r^2'],
    'S6.trap': ['h = 4'],
    'KC4.q': ['ax - 6 = 4x + 2'],
    'P3.sol': ['x = -35', 'x = -7', 'x = 5'],
    'P6.stem': ['3(4x - 5) = k(2x + 1) - 7'],
    'P12.opt0': [r'V = 12{,}000 - 2{,}160t'], 'P12.opt1': [r'V = 12{,}000(0.64)^t'], 'P12.opt2': [r'V = 7{,}680(0.8)^t'], 'P12.opt3': [r'V = 12{,}000(0.8)^t'],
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
            if sides[0] == 'y' and len(sides) == 2 and 'x' in sides[1] and not any(y in cs for cs in cases):
                counts['general'] += 1                  # the equation of a graph, such as y = 2x^2 + 5: it defines y and states nothing to test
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
def pcs(uid):
    """The math pieces of a unit, as text."""
    return [mt.group(1) or mt.group(2) for mt in MATH.finditer(UNITS[uid])]
USED = set()                                             # (unit, formula) pairs that layer 1 reads by name
SEQ_USED = set()                                         # units whose plain numbers layer 1 lists in order
def has(uid, tex):
    ok(tex in pcs(uid), '%s prints %s' % (uid, tex)); USED.add((uid, tex)); return tex
def E(uid, tex, funcs=None):
    """A formula the unit prints, as sympy."""
    return read(has(uid, tex), funcs)
def EQ(uid, tex, funcs=None):
    """An equation the unit prints, as (left, right)."""
    left, right = has(uid, tex).split('=')
    return read(left, funcs), read(right, funcs)
def RHS(uid, tex):
    """The right side of a definition the unit prints, such as y = ... or f(x) = ... ."""
    return read(has(uid, tex).split('=', 1)[1])
def numval(cell):
    """A table cell or an answer choice, such as '$36$ ✓' or '$\\dfrac{9d}{t}$', as sympy."""
    return read(cell.replace('✓', '').strip().strip('$'))
_NUM = re.compile(r'-?\d[\d{},]*(?:\.\d+)?(?:\\%)?')
def nums(text):
    """The plain numbers and percents a text prints as their own formula, such as $15$, $-3$, $12{,}000$ or $20\\%$, in order."""
    return [R(p_.replace('{,}', '').replace('\\%', '')) for p_ in (mt.group(1) or mt.group(2) for mt in MATH.finditer(text)) if _NUM.fullmatch(p_)]
def pts(text):
    """The points a text prints, such as $(2, -3)$, in order."""
    return [(R(u_), R(v_)) for u_, v_ in re.findall(r'\$\((-?[\d.]+), (-?[\d.]+)\)\$', text)]
PTS_USED = set()                                         # units whose points layer 1 lists in order
def numsall(uid):
    """Every plain number of a unit, in order, for a check that compares the whole list."""
    SEQ_USED.add(uid); return nums(U[uid])
def ptsall(uid):
    """Every point of a unit, in order, for a check that compares the whole list."""
    PTS_USED.add(uid); return pts(U[uid])
def lettered(text):
    """The choices a worked example prints as A. to D., as text."""
    found = re.findall(r'<br>([A-D])\. \$(.*?)\$(?=<br>|$)', text)
    ok([f_[0] for f_ in found] == list('ABCD'), 'a worked example prints choices A to D')
    return [f_[1] for f_ in found]
def table(uid, i=0):
    """A match table in a unit: its heading cells, its rows of cells, and which cells are tinted."""
    tb = re.findall(r'<table class="match">(.*?)</table>', UNITS[uid], re.S)[i]
    head = re.findall(r'<th>(.*?)</th>', tb)
    rows, hits = [], []
    for tr in re.findall(r'<tr>(.*?)</tr>', tb.split('<tbody>')[1]):
        cells = re.findall(r'<td( class="hit")?>(.*?)</td>', tr)
        rows.append([c_[1] for c_ in cells]); hits.append([bool(c_[0]) for c_ in cells])
    for cell in head + [c_ for r_ in rows for c_ in r_]:          # the cells of a table are read here, by the check that calls this
        for mt in MATH.finditer(cell):
            USED.add((uid, mt.group(1) or mt.group(2)))
    return head, rows, hits
def fit(left, right, unknowns, var=x):
    """The constants that make left = right for every value of var: each coefficient of left - right is 0."""
    return solve(Poly(expand(left - right), var).all_coeffs(), unknowns, dict=True)
def through(curve, points, unknowns):
    """The constants that make y = curve pass through each point."""
    return solve([Eq(curve.subs(x, u_), v_) for u_, v_ in points], unknowns, dict=True)
def typed(item, true, what):
    """A typed answer: the accept list is the one whole number."""
    ok(item['accept'] == [str(int(true))] and true == int(true), what + ': the accepted answer is %s' % true)
def one(item, flags, what, key='opts'):
    """A multiple-choice item: one of its four choices is correct, and it is the one the builder marks."""
    ok(len(flags) == len(item[key]) == 4 and flags.count(True) == 1, what + ': one correct choice among four')
    ok(item['correct'] == flags.index(True), what + ': the builder marks choice ' + 'ABCD'[flags.index(True)])
def values(item, key='opts'):
    return [numval(o) for o in item[key]]
def seq(uid, *want):
    SEQ_USED.add(uid)
    got = nums(U[uid])
    ok(got == [R(str(v)) if not hasattr(v, 'is_number') else v for v in want], '%s prints the numbers %s (it prints %s)' % (uid, list(want), got))
def vtab(text):
    """A two-row table of values: the top row and the bottom row."""
    cells = [R(v.replace('{,}', '')) for v in re.findall(r'<td>\$(-?[\d{},.]+)\$</td>', text)]
    return cells[:len(cells) // 2], cells[len(cells) // 2:]
def circle(left, right):
    """Center and radius of a circle printed as (x - h)^2 + (y - k)^2 = r^2."""
    e = Poly(expand(left - right), x, y)
    ok(e.coeff_monomial(x**2) == 1 and e.coeff_monomial(y**2) == 1 and e.coeff_monomial(x * y) == 0, 'a circle: the squared terms have coefficient 1')
    hh, kk = -e.coeff_monomial(x) / 2, -e.coeff_monomial(y) / 2
    return hh, kk, sqrt(hh**2 + kk**2 - e.coeff_monomial(1))
SHORT = [st_[3] for st_ in B.STRATEGIES]
KEYS = [st_[0] for st_ in B.STRATEGIES]

# ---------------- Tab 1, Strategy 1: pick a number
tv, dv = EQ('R1.A', 't = 3')[1], EQ('R1.A', 'd = 12')[1]
each = dv / tv
seq('R1.A', 9, each, 9, 9 * each, 9 * each, R(9 * tv, dv), 9 * dv * tv, R(dv * tv, 9), 9 * each)
head, rows, hits = table('R1.A')
exprs, shown = [numval(r_[0]) for r_ in rows], [numval(r_[1]) for r_ in rows]
ok(head == ['choice', 'with $t = 3$, $d = 12$'] and all(e_.subs({t: tv, d: dv}) == s_ for e_, s_ in zip(exprs, shown)), 'R1 Example A: each choice is evaluated with the numbers chosen')
ok([same(e_, 9 * d / t) for e_ in exprs] == [True, False, False, False] and [s_ == 9 * each for s_ in shown] == [True, False, False, False]
   and hits == [[True, True]] + [[False, False]] * 3 and [('✓' in r_[1]) for r_ in rows] == [True, False, False, False], 'R1 Example A: only the first choice is the cost of 9 tickets, and only it gives 36 and is marked')
start = 100; up = start * (1 + R(40, 100)); off = up * R(25, 100)
seq('R1.B', 40, 25, start, up, 25, off, up - off, up - off)
ok(up - off == 105 and 'The final price is what percent of the original price?' in U['R1.B'], 'R1 Example B: 100 goes to 140 and then to 105')
g1, c1, c2 = E('R1.C', '2(x - 4)^2 - 5(x - 4)'), E('R1.C', '(x - 4)(2x - 13)'), E('R1.C', '(x - 4)(2x - 5)')
xv = EQ('R1.C', 'x = 5')[1]
ok(same(g1, c1) and not same(g1, c2) and g1.subs(x, xv) == c1.subs(x, xv) == E('R1.C', '(1)(-3)') == -3 and c2.subs(x, xv) == E('R1.C', '(1)(5)') == 5, 'R1 Example C: the first choice is equivalent and gives -3 at x = 5, and the second gives 5')
seq('R1.C', -3, -3, 5)
seq('R1.row3', 2, 3, 5, 0, 1); seq('R1.row4', 100, 100)
ok(solve(Eq(*EQ('R1.row6', '3x + 5 = 20')), x) == [5], 'R1 row 6: the one-step equation has one solution')
# ---------------- Strategy 2: match the pattern
vform, shown_ = RHS('R2.row5', 'y = a(x - h)^2 + k'), RHS('R2.row5', 'y = 3(x + 2)^2 - 7')
ok(same(vform.subs({a: EQ('R2.row5', 'a = 3')[1], h: EQ('R2.row5', 'h = -2')[1], k: EQ('R2.row5', 'k = -7')[1]}), shown_), 'R2 row 5: the vertex form with a = 3, h = -2 and k = -7 is the equation shown')
left, right = EQ('R2.A', '(2x + 3)(ax - 5) = 8x^2 + bx - 15')
ok(fit(left, right, [a, b]) == [{a: 4, b: 2}] and same(expand(left), E('R2.A', '2ax^2 + (3a - 10)x - 15')), 'R2 Example A: a = 4 and b = 2, and the left side is expanded as shown')
head, rows, hits = table('R2.A')
PL, PR = Poly(expand(left), x), Poly(right, x)
ok(head == ['part', 'left', 'right', 'so'] and [r_[0] for r_ in rows] == ['$x^2$', '$x$', 'constant']
   and [same(numval(r_[1]), PL.coeff_monomial(mo)) and same(numval(r_[2]), PR.coeff_monomial(mo)) for r_, mo in zip(rows, (x**2, x, 1))] == [True] * 3
   and [r_[3] for r_ in rows] == ['$a = 4$', '$b = 2$', '✓'] and hits == [[False, False, False, True], [False, False, False, True], [False] * 4], 'R2 Example A: the table lines up the three parts of each side')
left, right = EQ('R2.B', '4(x - 3) + 5x = kx + c')
ok(fit(left, right, [k, c]) == [{k: 9, c: -12}] and same(expand(left), E('R2.B', '9x - 12')) and expand(left - right.subs(k, 9)).free_symbols == {c}, 'R2 Example B: k = 9 and c = -12; with k = 9 and another c the x terms cancel and no solution is left')
cl, cr = EQ('R2.C', '(x - 6)^2 + (y + 1)^2 = 20'); sl, sr = EQ('R2.C', '(x - h)^2 + (y - k)^2 = r^2')
head, rows, hits = table('R2.C')
hh, kk, rr = circle(cl, cr)
ok((hh, kk) == (6, -1) and rr == sqrt(20) and ptsall('R2.C') == [(hh, kk)] and same((sl - sr).subs({h: hh, k: kk, r: rr}), cl - cr), 'R2 Example C: the center is (6, -1) and the radius is the square root of 20')
ok(head == ['standard form', 'this circle', 'so'] and rows == [['$x - h$', '$x - 6$', '$h = 6$'], ['$y - k$', '$y + 1$', '$k = -1$'], ['$r^2$', '$20$', r'$r = \sqrt{20}$']]
   and same(numval(rows[0][1]), x - hh) and same(numval(rows[1][1]), y - kk) and numval(rows[2][1]) == rr**2 and hits == [[False, False, True]] * 3, 'R2 Example C: the table lines up each part with the standard form')
# ---------------- Strategy 3: run a point through
ok(re.search(r'\$f\((\d+)\) = (\d+)\$ is the point \$\(\1, \2\)\$', U['R3.row5']) and re.search(r'an \$x\$-intercept of \$(\d+)\$ is \$\(\1, 0\)\$', U['R3.row5'])
   and re.search(r'a \$y\$-intercept of \$(-?\d+)\$ is \$\(0, \1\)\$', U['R3.row5']), 'R3 row 5: each fact is restated as the same point')
line_ = RHS('R3.A', 'y = kx + 1')
ok(ptsall('R3.A') == [(2, 5)] and solve(Eq(line_.subs(x, 2), 5), k) == [2] and same(EQ('R3.A', '5 = 2k + 1')[1], line_.subs(x, 2)) and [EQ('R3.A', 'k = %d' % v)[1] for v in (1, 2, 3)] == [1, 2, 3], 'R3 Example A: the line through (2, 5) has k = 2')
curve = RHS('R3.B', 'y = ax^2 + bx')
ok(ptsall('R3.B') == [(1, 5), (2, 16)] and through(curve, pts(U['R3.B']), [a, b]) == [{a: 3, b: 2}]
   and same(EQ('R3.B', 'a + b = 5')[0], curve.subs(x, 1)) and same(EQ('R3.B', '4a + 2b = 16')[0], curve.subs(x, 2)), 'R3 Example B: a = 3 and b = 2')
left, right = EQ('R3.C', 'x^2 + kx - 6 = 0')
ok(solve(Eq(left.subs(x, EQ('R3.C', 'x = 3')[1]), right), k) == [-1] and same(EQ('R3.C', '9 + 3k - 6 = 0')[0], left.subs(x, 3)), 'R3 Example C: k = -1')
seq('R3.note', 6, 52)
# ---------------- Strategy 4: use the answer choices
left, right = EQ('R4.A', r'\dfrac{x + 20}{x - 4} = 4')
ch = nums(U['R4.A'])[:4]
ok(ch == [6, 9, 12, 16] and [left.subs(x, v) == right for v in ch] == [False, False, True, False] and left.subs(x, 9) == E('R4.A', r'\dfrac{29}{5}') and left.subs(x, 12) == E('R4.A', r'\dfrac{32}{8}') == right
   and EQ('R4.A', 'x = 9')[1] == 9 and EQ('R4.A', 'x = 12')[1] == 12, 'R4 Example A: of the four choices only 12 works, and the two tests shown are right')
seq('R4.A', 6, 9, 12, 16, 4, 4)
coins, cents = nums(U['R4.B'])[:2]
dimes = solve(Eq(10 * n + 5 * (coins - n), cents), n)
seq('R4.B', coins, cents, 10, 15, 20, 25, 20, coins - 20, 15, coins - 15)
ok((coins, cents) == (40, 275) and dimes == [15] and EQ('R4.B', '200 + 100 = 300') == (10 * 20 + 5 * (coins - 20), 300) and EQ('R4.B', '150 + 125 = 275') == (10 * 15 + 5 * (coins - 15), cents) and 300 > cents, 'R4 Example B: 15 dimes, and 20 dimes is too much')
head, rows, hits = table('R4.C')
pairs = pts(U['R4.C'])[:3]
eqs = [read(r_[0].strip('$').split('=')[1]) for r_ in rows]
ok(pairs == [(1, 7), (2, 13), (3, 23)] and head == ['choice', 'at $x = 1$', 'at $x = 3$'] and [[numval(r_[1]), numval(r_[2])] for r_ in rows] == [[e_.subs(x, 1), e_.subs(x, 3)] for e_ in eqs], 'R4 Example C: the table shows each choice at x = 1 and at x = 3')
fits = [[e_.subs(x, u_) == v_ for u_, v_ in pairs] for e_ in eqs]
ok([all(f_) for f_ in fits] == [False, True, False, False] and all(f_[0] for f_ in fits) and [f_[2] for f_ in fits] == [False, True, False, False] and hits == [[False] * 3, [True] * 3, [False] * 3, [False] * 3]
   and [('✓' in r_[2]) for r_ in rows] == [False, True, False, False] and pts(U['R4.C'])[3:] == [(1, 7), (3, 23)] and has('R4.C', 'y = 2x^2 + 5') == rows[1][0].strip('$'),
   'R4 Example C: the pair (1, 7) fits all four choices, and only y = 2x^2 + 5 fits all three pairs')
# ---------------- Common mistakes
ok([e_.subs(x, 1) for e_ in (E('M1', 'x'), E('M1', 'x^2'), E('M1', 'x^3'))] == [1, 1, 1] and numsall('M1') == [0, 1, 1, 0, 2, 3, 5], 'M1: at x = 1 the three expressions all equal 1')
ok(E('M2', '2x').subs(x, 2) == E('M2', 'x^2').subs(x, 2) == 4 and not same(E('M2', '2x'), E('M2', 'x^2')) and numsall('M2') == [4], 'M2: 2x and x^2 agree at x = 2 and are not equivalent')
twice = 100 * (1 + R(10, 100))**2
seq('M4', 100, 10, twice, twice - 100, twice, 20)
ok(twice == 121, 'M4: 100 increased by 10 percent twice is 121, an increase of 21 percent')
left, right = EQ('M5', '3(x + 4) = ax + b')
ok(fit(left, right, [a, b]) == [{a: 3, b: 12}] and numsall('M5') == [4] and same(EQ('M5', '3x + 12 = ax + b')[0], expand(left)), 'M5: a = 3 and b = 12, not 4')
ok(ptsall('M7') == [(2, 9)] and through(RHS('M7', 'y = ax^2 + 1'), [(2, 9)], [a]) == [{a: 2}] and numsall('M7') == [9], 'M7: the point (2, 9) gives a = 2')

# ---------------- Steps 1 to 3: pick a number
ctx = {s: EQ('S1.sol', 's = 5')[1], c: EQ('S1.sol', 'c = 20')[1], n: EQ('S1.sol', 'n = 10')[1]}
cost = s + c * n / 100                                   # the entry fee in dollars, plus the minutes in cents turned into dollars
ch = [read(o) for o in lettered(U['S1.prob'])]
ok([same(v, cost) for v in ch] == [False, False, True, False] and 'choice C.' in U['S1.sol'] and same(ch[3], 100 * cost) and 'Choice D is the total in cents.' in U['S1.trap'], 'S1: choice C is the cost in dollars, and choice D is the cost in cents')
ok([v.subs(ctx) for v in ch] == [EQ('S1.sol', '5 + 200 = 205')[1], EQ('S1.sol', r'\dfrac{205}{100} = 2.05')[1], EQ('S1.sol', r'5 + \dfrac{200}{100} = 7')[1], EQ('S1.sol', '500 + 200 = 700')[1]] and cost.subs(ctx) == 7, 'S1: each choice is evaluated with s = 5, c = 20 and n = 10')
seq('S1.sol', ctx[c], ctx[c] * ctx[n], ctx[c] * ctx[n] / 100, cost.subs(ctx))
it = S[0]['micro']; mctx = {p: EQ('S1.micro.q', 'p = 2')[1], d: EQ('S1.micro.q', 'd = 3')[1]}
one(it, [same(v, 12 * p * d) for v in values(it)], 'S1 quick check')
vals = [v.subs(mctx) for v in values(it)]
seq('S1.micro.exp', mctx[d], mctx[p] * mctx[d], vals[2], vals[2], vals[0], vals[1], vals[3])
ok(vals[2] == 72, 'S1 quick check: the club collects 72 dollars a year')
p1, p2 = nums(U['S2.prob'])
feb = 100 * (1 + p1 / 100); mar = feb * (1 - p2 / 100)
seq('S2.sol', 100, p1, 100, feb - 100, feb, p2, feb, feb - mar, mar, mar, 100, mar)
ok((p1, p2) == (20, 15) and mar == 102 and EQ('S2.sol', r'1.20 \times 0.85 = 1.02') == (mar / 100, mar / 100) and '(Enter the number without the percent sign.)' in U['S2.prob'], 'S2: 100 goes to 120 and then to 102')
seq('S2.trap', 100 + p1 - p2, p2, feb); ok(EQ('S2.trap', '20 - 15 = 5')[1] == p1 - p2, 'S2: the common mistake adds the percents')
it = S[1]['micro']; typed(it, 100 * R(3, 2) * R(1, 2), 'S2 quick check'); seq('S2.micro.q', 100, 50, 50); seq('S2.micro.exp', 150, 150, 75, 75, 100)
g3 = E('S3.prob', r'\dfrac{1}{x + 2} + \dfrac{1}{x - 2}')
ch = [read(o) for o in lettered(U['S3.prob'])]
x3 = EQ('S3.sol', 'x = 3')[1]
ok([same(v, g3) for v in ch] == [False, False, False, True] and 'choice D.' in U['S3.sol'] and x3 > 2, 'S3: choice D is equivalent, and the number chosen fits x > 2')
ok([read(p_) for p_ in pcs('S3.sol') if re.fullmatch(r'\\dfrac\{\d+\}\{\d+\}', p_)] == [g3.subs(x, x3)] + [v.subs(x, x3) for v in ch] and E('S3.sol', r'\dfrac{1}{5} + \dfrac{1}{1}') == g3.subs(x, x3)
   and E('S3.sol', 'x^2 - 4').subs(x, x3) == 5 and same(E('S3.sol', '(x + 2)(x - 2)'), E('S3.sol', 'x^2 - 4')) and same(E('S3.sol', '(x - 2) + (x + 2)'), E('S3.sol', '2x')), 'S3: the expression and each choice at x = 3, and the check with algebra')
seq('S3.sol', 5); seq('S3.trap', 2, 0)
it = S[2]['micro']; typed(it, E('S3.micro.q', 'x^2 + 1').subs(x, 2), 'S3 quick check')
ok(E('S3.micro.q', '(x + 1)^2').subs(x, 2) == 9 and numsall('S3.micro.q') == [9] and not same(E('S3.micro.q', '(x + 1)^2'), E('S3.micro.q', 'x^2 + 1')), 'S3 quick check: the first expression equals 9 at x = 2, and the two are not equivalent')
# ---------------- Steps 4 to 6: match the pattern
left, right = EQ('S4.prob', '(5x + a)(x - 2) = 5x^2 + bx - 8')
sol = fit(left, right, [a, b])
ok(sol == [{a: 4, b: -6}] and 'What is the value of $b$?' in U['S4.prob'] and EQ('S4.sol', 'b = -6')[1] == sol[0][b] and numsall('S4.trap') == [sol[0][a]] and same(expand(left), E('S4.sol', '5x^2 + (a - 10)x - 2a'))
   and same(EQ('S4.sol', '(5x + 4)(x - 2) = 5x^2 - 6x - 8')[0], left.subs(sol[0])), 'S4: b = -6, and 4 is the value of a')
it = S[3]['micro']; typed(it, fit(*EQ('S4.micro.q', '(x + 7)(x - 4) = x^2 + bx - 28'), [b])[0][b], 'S4 quick check')
left, right = EQ('S5.prob', '6x + 2(ax - 5) = 14x + c')
sol = fit(left, right, [a, c])
ok(sol == [{a: 4, c: -10}] and 'What is the value of $a + c$?' in U['S5.prob'] and U['S5.sol'].endswith('which is $%d$.' % (sol[0][a] + sol[0][c])) and sol[0][a] + sol[0][c] == -6, 'S5: a = 4, c = -10 and a + c = -6')
seq('S5.trap', 14); ok(has('S5.trap', '2a') and has('S5.trap', '6x'), 'S5: the common mistake matches 2a with 14')
it = S[4]['micro']; left, right = EQ('S5.micro.q', '7x - 3 = ax + 9')
av = solve(Eq(Poly(left, x).coeff_monomial(x), Poly(right, x).coeff_monomial(x)), a)
ok(av == [7] and Poly(left, x).coeff_monomial(1) != Poly(right, x).coeff_monomial(1) and numsall('S5.micro.exp') == [-3, 9], 'S5 quick check: with a = 7 the x terms match and the constants differ'); typed(it, av[0], 'S5 quick check')
g6 = RHS('S6.prob', 'g(x) = -3(x + 4)^2 + 17')
pg = Poly(expand(g6), x); hv = -pg.coeff_monomial(x) / (2 * pg.coeff_monomial(x**2)); kv = g6.subs(x, hv)
ok((hv, kv) == (-4, 17) and EQ('S6.sol', 'h = -4')[1] == hv and EQ('S6.sol', 'k = 17')[1] == kv and U['S6.sol'].count('which is $%d$.' % (hv + kv)) == 1 and 'What is the value of $h + k$?' in U['S6.prob'], 'S6: the vertex is (-4, 17), so h + k = 13')
seq('S6.sol', kv, hv + kv, kv); seq('S6.trap', -hv + kv)
it = S[5]['micro']; hh, kk, rr = circle(*EQ('S6.micro.q', '(x - 7)^2 + (y + 2)^2 = 36'))
typed(it, kk, 'S6 quick check'); ok(ptsall('S6.micro.exp') == [(hh, kk)] and numsall('S6.micro.exp') == [rr] and (hh, kk, rr) == (7, -2, 6), 'S6 quick check: the center is (7, -2) and the radius is 6')
# ---------------- Steps 7 to 9: run a point through
curve = RHS('S7.prob', 'y = kx^2 - 13'); pt = pts(U['S7.prob'])
ok(pt == [(4, 35)] and through(curve, pt, [k]) == [{k: 3}] and EQ('S7.sol', 'k = 3')[1] == 3 and ptsall('S7.trap') == pt and numsall('S7.trap') == [4, 35], 'S7: k = 3')
it = S[6]['micro']; typed(it, through(RHS('S7.micro.q', 'y = 5x + b'), pts(U['S7.micro.q']), [b])[0][b], 'S7 quick check'); ok(ptsall('S7.micro.q') == [(4, 17)], 'S7 quick check: the point is (4, 17)')
f8 = RHS('S8.prob', 'f(x) = ax^2 + bx + c'); xs, ys = vtab(U['S8.prob'])
sol = through(f8, list(zip(xs, ys)), [a, b, c])
ok(xs == [0, 1, 2] and ys == [-5, -4, 3] and sol == [{a: 3, b: -2, c: -5}] and 'What is the value of $a$?' in U['S8.prob'] and EQ('S8.sol', 'a = 3')[1] == 3 and EQ('S8.sol', 'b = -2')[1] == -2 and EQ('S8.sol', 'c = -5')[1] == -5, 'S8: a = 3, b = -2 and c = -5')
it = S[7]['micro']; f_ = RHS('S8.micro.q', r'f(x) = a \cdot 2^x')
typed(it, solve(Eq(f_.subs(x, 3), 56), a)[0], 'S8 quick check'); ok(has('S8.micro.q', 'f(3) = 56') and ptsall('S8.micro.exp') == [(3, 56)], 'S8 quick check: f(3) = 56 is the point (3, 56)')
e1, e2 = EQ('S9.prob', 'ax + 3y = 14'), EQ('S9.prob', '5x - by = 26'); pt = pts(U['S9.prob'])
sol = solve([Eq(e1[0].subs({x: pt[0][0], y: pt[0][1]}), e1[1]), Eq(e2[0].subs({x: pt[0][0], y: pt[0][1]}), e2[1])], [a, b], dict=True)
ok(pt == [(4, -2)] and sol == [{a: 5, b: 3}] and 'What is the value of $a + b$?' in U['S9.prob'] and EQ('S9.sol', 'a + b = 8')[1] == sol[0][a] + sol[0][b] and ptsall('S9.say') == pt, 'S9: a = 5, b = 3 and a + b = 8')
it = S[8]['micro']; icpt = nums(U['S9.micro.q'])
typed(it, through(RHS('S9.micro.q', 'y = mx - 8'), [(icpt[0], 0)], [m])[0][m], 'S9 quick check'); ok(icpt == [4] and ptsall('S9.micro.exp') == [(4, 0)] and numsall('S9.micro.exp') == [4], 'S9 quick check: an x-intercept of 4 is the point (4, 0)')
# ---------------- Steps 10 to 12: use the answer choices
left, right = EQ('S10.prob', r'\sqrt{x + 14} = x - 6')
ch = [read(o) for o in lettered(U['S10.prob'])]
ok(ch == [2, 5, 11, 18] and [left.subs(x, v) == right.subs(x, v) for v in ch] == [False, False, True, False] and 'choice C.' in U['S10.sol'], 'S10: of the four choices only 11 works')
sq = EQ('S10.trap', 'x + 14 = x^2 - 12x + 36')
ok(same(sq[0], left**2) and same(sq[1], expand(right**2)) and sorted(solve(Eq(*sq), x)) == [2, 11] and (left.subs(x, 2), right.subs(x, 2)) == (4, -4) and right.subs(x, 5) < 0 and (left.subs(x, 11), right.subs(x, 11)) == (5, 5), 'S10: the squared equation has the results 2 and 11, and 2 fails in the original')
seq('S10.sol', ch[1], left.subs(x, 11), right.subs(x, 11), left.subs(x, 2), right.subs(x, 2), 2, 11, 11); seq('S10.trap', 2)
it = S[9]['micro']; left, right = EQ('S10.micro.q', 'x^2 - 7x + 10 = 0')
one(it, [left.subs(x, v) == right for v in values(it)], 'S10 quick check'); ok(numsall('S10.micro.exp') == [left.subs(x, v) for i_, v in enumerate(values(it)) if i_ != it['correct']] and values(it)[it['correct']] == 5, 'S10 quick check: 5 works, and the other choices give 4, -2 and 10')
more, area = nums(U['S11.prob'])[:2]
length = 2 * w + more
ch = [read(o) for o in lettered(U['S11.prob'])]
ok((more, area) == (3, 90) and [v * length.subs(w, v) == area for v in ch] == [True, False, False, False] and 'choice A.' in U['S11.sol'] and same(E('S11.sol', '2w + 3'), length) and ch[3] == length.subs(w, ch[0]) and 'Choice D is the length, $15$ feet.' in U['S11.trap'], 'S11: the width is 6, and choice D is the length')
seq('S11.sol', length.subs(w, ch[1]), length.subs(w, ch[0]))
ok(EQ('S11.sol', r'7.5 \times 18 = 135') == (ch[1] * length.subs(w, ch[1]), 135) and EQ('S11.sol', r'6 \times 15 = 90') == (ch[0] * length.subs(w, ch[0]), area) and 135 > area and sorted(solve(Eq(w * length, area), w)) == [-R(15, 2), 6], 'S11: the two tests, and the check with algebra')
it = S[10]['micro']; total, prod = numsall('S11.micro.q')
two = sorted(solve(Eq(n * (total - n), prod), n))
one(it, [v == two[0] for v in values(it)], 'S11 quick check')
seq('S11.micro.exp', two[0], two[1], 6, 6 * (total - 6), 10, 10 * (total - 10), two[1])
ok((total, prod) == (20, 96) and two == [8, 12] and EQ('S11.micro.exp', r'8 \times 12 = 96') == (two[0] * two[1], prod) and values(it) == [6, two[0], 10, two[1]], 'S11 quick check: the numbers are 8 and 12, and the last choice is the larger one')
ineq = pcs('S12.prob')[:2]
ok(ineq == [r'y \geq 3x - 4', r'y &lt; -x + 8'], 'S12: the two inequalities')
lo, hi = read(ineq[0].split(r'\geq')[1]), read(ineq[1].split('&lt;')[1])
P12pts = pts(U['S12.prob'])
ok(len(P12pts) == 4 and [bool(v_ >= lo.subs(x, u_) and v_ < hi.subs(x, u_)) for u_, v_ in P12pts] == [False, True, False, False] and 'choice B.' in U['S12.sol'], 'S12: only (2, 2) makes both inequalities true')
tests = []
for u_, v_ in P12pts:
    tests.append((str(v_), r'\geq', str(lo.subs(x, u_)), 'Yes' if v_ >= lo.subs(x, u_) else 'No'))
    if v_ >= lo.subs(x, u_):
        tests.append((str(v_), '&lt;', str(hi.subs(x, u_)), 'Yes' if v_ < hi.subs(x, u_) else 'No'))
ok(re.findall(r'Is \$(-?\d+) (\\geq|&lt;) (-?\d+)\$\? (Yes|No)\.', U['S12.sol']) == tests and ptsall('S12.sol') == P12pts, 'S12: each test in the solution has the right numbers and the right answer')
ok(P12pts[2][1] == hi.subs(x, P12pts[2][0]) and same(RHS('S12.trap', 'y = -x + 8'), hi) and 'Choice C lies on the line' in U['S12.trap'], 'S12: choice C lies on the second line')
it = S[11]['micro']; pt = pts(U['S12.micro.q'])
rhs = [read(o.strip('$').split('=')[1]) for o in it['opts']]
one(it, [e_.subs(x, pt[0][0]) == pt[0][1] for e_ in rhs], 'S12 quick check'); seq('S12.micro.exp', *([e_.subs(x, pt[0][0]) for e_ in rhs] + [pt[0][1]])); ok(pt == [(2, 11)], 'S12 quick check: the point is (2, 11)')

# ---------------- Skill Practice, section A: which strategy fits
A = SEC['A']
ok(B.FIT == SHORT and all(it['opts'] == B.FIT and it.get('mc') for it in A) and [it['correct'] for it in A] == [0, 1, 2, 3, 0, 1, 3, 2] and len(A) == 8, 'section A: the choices are the four strategies in order, and each strategy is the answer twice')
ok('each answer choice is an expression' in A[0]['q'] and 'true for every value of $x$' in A[1]['q'] and 'passes through the point' in A[2]['q'] and 'the choices are' in A[3]['q'] and 'No starting price is given' in A[4]['q']
   and 'has no solution' in A[5]['q'] and 'each answer choice is an equation' in A[6]['q'] and 'The question asks for $a$' in A[7]['q'], 'section A: each question names the signal for its strategy')
left, right = EQ('KA2.q', 'a(x + 2) + 3 = 5x + b')
ok(fit(left, right, [a, b]) == [{a: 5, b: 13}] and same(expand(left), E('KA2.exp', 'ax + 2a + 3')), 'A2: a = 5 and b = 13')
ok(through(RHS('KA3.q', r'y = c \cdot 3^x'), pts(U['KA3.q']), [c]) == [{c: 5}] and ptsall('KA3.q') == [(2, 45)], 'A3: c = 5')
left, right = EQ('KA4.q', r'\sqrt{x + 7} = x - 5'); ch = numsall('KA4.q')
ok(ch == [2, 5, 9, 14] and [left.subs(x, v) == right.subs(x, v) for v in ch] == [False, False, True, False] and numsall('KA4.exp') == [4, 4], 'A4: of the four choices only 9 works')
seq('KA5.q', 10, 10); seq('KA5.exp', 100, 110, 110 * R(9, 10), 100 - 110 * R(9, 10))
fA = RHS('KA8.q', 'f(x) = ax + b')
ok(solve([Eq(fA.subs(x, 0), 4), Eq(fA.subs(x, 2), 10)], [a, b], dict=True) == [{a: 3, b: 4}] and has('KA8.q', 'f(0) = 4') and has('KA8.q', 'f(2) = 10'), 'A8: a = 3 and b = 4')
# ---------------- section B: pick a number
Bq = SEC['B']
typed(Bq[0], 100 * R(130, 100), 'B1'); seq('KB1.q', 100, 30); seq('KB1.exp', 30, 100, 30)
typed(Bq[1], 130 * R(90, 100), 'B2'); seq('KB2.q', 100, 30, 10); seq('KB2.exp', 130, 10, 130, 13)
yv = EQ('KB3.q', 'y = 100')[1]; xv = yv * R(125, 100)
typed(Bq[2], 100 * yv / xv, 'B3'); seq('KB3.q', 25); seq('KB3.exp', 100 * yv / xv); ok(EQ('KB3.exp', 'x = 125')[1] == xv and '(Enter the number without the percent sign.)' in U['KB3.q'], 'B3: x = 125')
eB4 = E('KB4.q', r'\dfrac{x^2 + x}{x}')
typed(Bq[3], eB4.subs(x, 3), 'B4'); ok(same(eB4, E('KB4.exp', 'x + 1')) and numsall('KB4.exp') == [4], 'B4: the expression is equivalent to x + 1')
cv, dz = EQ('KB5.q', 'm = 3')[1], EQ('KB5.q', 'h = 2')[1]            # miles and hours
typed(Bq[4], 6 * cv / dz, 'B5'); seq('KB5.q', 6); seq('KB5.exp', cv, dz, cv / dz); ok(EQ('KB5.exp', r'6 \times 1.5 = 9')[1] == 6 * cv / dz, 'B5: 6 hours at 1.5 miles each hour')
eB6 = E('KB6.q', '(x + 2)^2 - 4')
one(Bq[5], [same(v, eB6) for v in values(Bq[5])], 'B6'); seq('KB6.q', eB6.subs(x, 3), eB6.subs(x, 3)); seq('KB6.exp', *[v.subs(x, 3) for v in values(Bq[5])]); ok(has('KB6.exp', 'x^2 + 4x') == Bq[5]['opts'][3].strip('$'), 'B6: the choice named is the last one')
# ---------------- section C: match the pattern
Cs = SEC['C']
typed(Cs[0], fit(*EQ('KC1.q', '3x + k = 3x + 11'), [k])[0][k], 'C1')
typed(Cs[1], fit(*EQ('KC2.q', '(x + 4)(x + 5) = x^2 + bx + 20'), [b])[0][b], 'C2')
typed(Cs[2], fit(*EQ('KC3.q', '2(x + c) = 2x + 14'), [c])[0][c], 'C3')
left, right = EQ('KC4.q', 'ax - 6 = 4x + 2')
av = solve(Eq(Poly(left, x).coeff_monomial(x), Poly(right, x).coeff_monomial(x)), a)
typed(Cs[3], av[0], 'C4'); ok(Poly(left, x).coeff_monomial(1) != Poly(right, x).coeff_monomial(1) and numsall('KC4.exp') == [-6, 2], 'C4: the constants differ, so there is no solution')
vC5 = RHS('KC5.q', 'y = (x + 6)^2 - 1'); pC5 = Poly(expand(vC5), x)
typed(Cs[4], -pC5.coeff_monomial(x) / (2 * pC5.coeff_monomial(x**2)), 'C5')
hh, kk, rr = circle(*EQ('KC6.q', '(x - 3)^2 + (y - 10)^2 = 64')); typed(Cs[5], rr, 'C6')
l1, r1 = EQ('KC7.q', '4x + 6y = 10'); l2, r2 = EQ('KC7.q', '2x + 3y = c')
ratio = Poly(l2, x, y).coeff_monomial(x) / Poly(l1, x, y).coeff_monomial(x)
ok(ratio == Poly(l2, x, y).coeff_monomial(y) / Poly(l1, x, y).coeff_monomial(y) == R(1, 2) and numsall('KC7.exp') == [1 / ratio], 'C7: the second equation is half of the first')
typed(Cs[6], r1 * ratio, 'C7')
# ---------------- section D: run a point through
D = SEC['D']
typed(D[0], through(RHS('KD1.q', 'y = mx + 4'), pts(U['KD1.q']), [m])[0][m], 'D1'); ok(ptsall('KD1.q') == [(3, 19)], 'D1: the point')
typed(D[1], through(RHS('KD2.q', 'y = x^2 + c'), pts(U['KD2.q']), [c])[0][c], 'D2'); ok(ptsall('KD2.q') == [(2, 11)], 'D2: the point')
fD3 = RHS('KD3.q', r'f(x) = k \cdot 3^x'); typed(D[2], solve(Eq(fD3.subs(x, 2), 36), k)[0], 'D3'); ok(has('KD3.q', 'f(2) = 36') and ptsall('KD3.exp') == [(2, 36)], 'D3: f(2) = 36 is the point (2, 36)')
typed(D[3], through(RHS('KD4.q', 'y = a(x - 1)^2'), pts(U['KD4.q']), [a])[0][a], 'D4'); ok(ptsall('KD4.q') == [(4, 18)], 'D4: the point')
left, right = EQ('KD5.q', 'x^2 - kx + 12 = 0'); typed(D[4], solve(Eq(left.subs(x, EQ('KD5.q', 'x = 2')[1]), right), k)[0], 'D5')
sol = through(RHS('KD6.q', 'y = ax + b'), pts(U['KD6.q']), [a, b]); typed(D[5], sol[0][a], 'D6'); ok(ptsall('KD6.q') == [(0, 6), (2, 12)] and sol == [{a: 3, b: 6}] and ptsall('KD6.exp') == [(0, 6)], 'D6: a = 3 and b = 6')
ok(len({it_['accept'][0] for it_ in D}) == len(D) and len({it_['accept'][0] for it_ in Cs}) == len(Cs), 'sections C and D: no answer repeats inside a section')
# ---------------- section E: use the answer choices
Eq_ = SEC['E']
left, right = EQ('KE1.q', 'x^2 + x = 42')
one(Eq_[0], [left.subs(x, v) == right for v in values(Eq_[0])], 'E1'); seq('KE1.exp', *[left.subs(x, v) for i_, v in enumerate(values(Eq_[0])) if i_ != Eq_[0]['correct']])
left, right = EQ('KE2.q', r'\sqrt{2x + 15} = x')
one(Eq_[1], [left.subs(x, v) == right.subs(x, v) for v in values(Eq_[1])], 'E2'); seq('KE2.exp', left.subs(x, -3), -3); ok(values(Eq_[1])[0] == -3 and left.subs(x, -3) == 3, 'E2: at x = -3 the left side is 3')
curve = RHS('KE3.q', 'y = x^2 - 3x'); cp = [pts(o)[0] for o in Eq_[2]['opts']]
one(Eq_[2], [curve.subs(x, u_) == v_ for u_, v_ in cp], 'E3'); seq('KE3.exp', 2, 3, *[curve.subs(x, u_) for u_, _ in cp[:3]]); ok([u_ for u_, _ in cp] == [1, 2, 3, 4], 'E3: the choices have x = 1, 2, 3 and 4')
numE4 = numsall('KE4.q')
soln = solve(Eq(2 * n + numE4[0], numE4[1] * n - numE4[2]), n)
one(Eq_[3], [v == soln[0] for v in values(Eq_[3])], 'E4'); ok(numE4 == [9, 5, 12] and soln == [7] and EQ('KE4.exp', '2(7) + 9 = 23')[1] == EQ('KE4.exp', '5(7) - 12 = 23')[1] == 2 * 7 + 9, 'E4: the number is 7')
pE5 = pts(U['KE5.q']); rhs = [read(o.strip('$').split('=')[1]) for o in Eq_[4]['opts']]
one(Eq_[4], [all(e_.subs(x, u_) == v_ for u_, v_ in pE5) for e_ in rhs], 'E5')
ok(pE5 == [(1, 4), (3, 10)] and all(e_.subs(x, 1) == 4 for e_ in rhs) and numsall('KE5.exp') == [e_.subs(x, 3) for e_ in rhs] and ptsall('KE5.exp') == pE5, 'E5: all four choices pass through (1, 4), and the values at x = 3 are as shown')

# ---------------- SAT-Style Practice
it = G[0]; ctx = {p: EQ('P1.sol', 'p = 4')[1], s: EQ('P1.sol', 's = 10')[1], m: EQ('P1.sol', 'm = 2')[1]}
rate = p / s; pages = rate * 60 * m                      # turns each second, times the seconds in m minutes
one(it, [same(v, pages) for v in values(it, 'options')], 'P1', 'options')
vals = [v.subs(ctx) for v in values(it, 'options')]
ok(vals == [E('P1.sol', r'\dfrac{8}{600}'), EQ('P1.sol', r'\dfrac{1200}{4} = 300')[1], E('P1.sol', r'\dfrac{80}{60}'), EQ('P1.sol', r'\dfrac{480}{10} = 48')[1]] and pages.subs(ctx) == 48, 'P1: each choice is evaluated with p = 4, s = 10 and m = 2')
seq('P1.sol', ctx[p], ctx[s], 60 * ctx[m], 60 * ctx[m] / ctx[s], pages.subs(ctx)); seq('P1.trap', 60, 60, 60)
it = G[1]; fP2 = RHS('P2.stem', 'f(x) = 2x^2 + c')
typed(it, solve(Eq(fP2.subs(x, 3), 10), c)[0], 'P2'); ok(has('P2.stem', 'f(3) = 10') and ptsall('P2.sol') == [(3, 10)] and numsall('P2.trap') == [8, fP2.subs({x: 3, c: 0}), 10], 'P2: f(3) = 10 is the point (3, 10)')
it = G[2]; left, right = EQ('P3.stem', 'x^2 - 2x - 35 = 0')
one(it, [left.subs(x, v) == right for v in values(it, 'options')], 'P3', 'options')
ok(sorted(solve(Eq(left, right), x)) == [-5, 7] and it['desmos'] == ['y=x^2-2x-35'] and numsall('P3.sol') == [0] + [left.subs(x, v) for v in (-35, -7, 5)] + [7, -5] and [values(it, 'options')[i_] for i_ in (1, 3)] == [-7, 5], 'P3: the solutions are 7 and -5, and choices B and D are those with the signs changed')
it = G[3]; sol = fit(*EQ('P4.stem', '5(x + a) - 2x = bx + 35'), [a, b])
typed(it, sol[0][a] + sol[0][b], 'P4'); ok(sol == [{a: 7, b: 3}] and it['label'] == '$a + b =$' and 'what is the value of $a + b$?' in it['stem'] and numsall('P4.trap') == [35], 'P4: a = 7 and b = 3')
it = G[4]; upP, offP = nums(U['P5.stem'])
marked = 100 * (1 + upP / 100); sale = marked * (1 - offP / 100)
one(it, [v == (sale - 100) / 100 for v in values(it, 'options')], 'P5', 'options')          # a choice such as 20% is read as 20/100
seq('P5.sol', 100, upP, 100, marked - 100, marked, offP, marked, marked - sale, sale, sale, sale - 100, 100, sale - 100)
ok((upP, offP) == (60, 25) and values(it, 'options')[2] == (upP - offP) / 100 and values(it, 'options')[3] == sale / 100 and numsall('P5.trap') == [], 'P5: 100 goes to 160 and then to 120; choice C subtracts the percents and choice D is the sale price')
it = G[5]; left, right = EQ('P6.stem', '3(4x - 5) = k(2x + 1) - 7')
kv = solve(Eq(Poly(expand(left), x).coeff_monomial(x), Poly(expand(right), x).coeff_monomial(x)), k)
typed(it, kv[0], 'P6')
ok(same(expand(left), E('P6.sol', '12x - 15')) and same(expand(right), E('P6.sol', '2kx + k - 7')) and same(expand(right).subs(k, kv[0]), E('P6.sol', '12x - 1')) and numsall('P6.sol') == [-15, -1], 'P6: with k = 6 the x terms match and the constants -15 and -1 differ')
it = G[6]; curve = RHS('P7.stem', 'y = ax^2 + c'); pt = pts(U['P7.stem'])
sol = through(curve, pt, [a, c])
one(it, [v == sol[0][a] for v in values(it, 'options')], 'P7', 'options')
ok(pt == [(0, 6), (2, -2)] and sol == [{a: -2, c: 6}] and values(it, 'options')[3] == sol[0][c] and values(it, 'options')[1] == R(4, -8) and it['fig'] == 'p7' and 'is shown above' in it['stem'] and numsall('P7.trap') == [4, -8], 'P7: a = -2 and c = 6; choice D is c, and choice B divides the wrong way')
it = G[7]; older, later, total = numsall('P8.stem')
leo = solve(Eq((L_ + later) + (2 * L_ + older + later), total), L_)
one(it, [v == leo[0] for v in values(it, 'options')], 'P8', 'options')
nora = lambda v: 2 * v + older
ok((older, later, total) == (4, 6, 46) and leo == [10] and values(it, 'options')[3] == nora(leo[0]) and "Choice D is Nora's age now." in U['P8.trap'], 'P8: Leo is 10, and choice D is the age of Nora')
seq('P8.sol', 12, later, 12 + later, nora(12) + later, 12 + later + nora(12) + later, 10, later, 10 + later, nora(10) + later, total)
it = G[8]; eP9 = E('P9.stem', '(x + 3)^2 - (x - 3)^2')
one(it, [same(v, eP9) for v in values(it, 'options')], 'P9', 'options')
x9 = EQ('P9.sol', 'x = 2')[1]; vals = [v.subs(x, x9) if hasattr(v, 'subs') else v for v in values(it, 'options')]
seq('P9.sol', eP9.subs(x, x9), vals[0], vals[1]); ok(EQ('P9.sol', '12(2) = 24')[1] == vals[2] == eP9.subs(x, x9) and EQ('P9.sol', '2(4) + 18 = 26')[1] == vals[3] and same(E('P9.sol', '12x'), eP9), 'P9: the expression is 24 at x = 2, and so is 12x')
it = G[9]; fP10 = RHS('P10.stem', 'P(t) = c(2)^{t/3}'); thousand, hours = nums(U['P10.stem'])
typed(it, solve(Eq(fP10.subs(t, hours), thousand), c)[0], 'P10'); ok((thousand, hours) == (52, 6) and ptsall('P10.sol') == [(hours, thousand)] and nums(U['P10.sol'])[:2] == [hours, 2] and numsall('P10.trap') == [thousand, thousand], 'P10: the point is (6, 52)')
it = G[10]; left, right = EQ('P11.stem', '(ax + 3)^2 = 16x^2 + bx + 9')
sol = [s_ for s_ in fit(left, right, [a, b]) if s_[a] > 0]
typed(it, sol[0][b], 'P11'); ok(sol == [{a: 4, b: 24}] and has('P11.stem', 'a > 0') and it['label'] == '$b =$' and same(expand(left), EQ('P11.sol', '(ax + 3)^2 = a^2x^2 + 6ax + 9')[1]) and has('P11.trap', '6ax'), 'P11: a = 4 and b = 24')
it = G[11]; ts, Vs = vtab(U['P12.stem'])
rhs = [read(o.strip('$').split('=')[1]) for o in it['options']]
fitsP = [[e_.subs(t, u_) == v_ for u_, v_ in zip(ts, Vs)] for e_ in rhs]
one(it, [all(f_) for f_ in fitsP], 'P12', 'options')
ok(ts == [0, 2, 4] and Vs == [12000, 7680, R('4915.20')] and fitsP == [[True, True, False], [True, False, False], [False, False, False], [True, True, True]], 'P12: choice A fits two columns, and only choice D fits all three')
seq('P12.sol', Vs[0], rhs[2].subs(t, 0)); ok(EQ('P12.sol', r'12{,}000 - 4{,}320 = 7{,}680')[1] == rhs[0].subs(t, 2) and EQ('P12.sol', r'12{,}000(0.64) = 7{,}680')[1] == rhs[3].subs(t, 2) and EQ('P12.sol', r'12{,}000 - 8{,}640 = 3{,}360')[1] == rhs[0].subs(t, 4)
   and [EQ('P12.sol', r'12{,}000(0.4096) = 4{,}915.20')[1]] * 2 == [rhs[1].subs(t, 2), rhs[3].subs(t, 4)] and pcs('P12.sol').count(r'12{,}000(0.4096) = 4{,}915.20') == 2, 'P12: each value in the solution is the value of that choice')

# ---------------- Challenge
it = Cq[0]; yH1 = 100 * x / (100 + p)                    # x = y(1 + p/100), solved for y
one(it, [same(v, yH1) for v in values(it, 'options')], 'H1', 'options')
ctx = {y: EQ('H1.sol', 'y = 100')[1], p: EQ('H1.sol', 'p = 25')[1]}; ctx[x] = ctx[y] * (1 + ctx[p] / 100)
vals = [v.subs(ctx) for v in values(it, 'options')]
ok(ctx[x] == EQ('H1.sol', 'x = 125')[1] and vals == [EQ('H1.sol', r'\dfrac{12{,}500}{125} = 100')[1], EQ('H1.sol', r'\dfrac{125(75)}{100} = 93.75')[1], EQ('H1.sol', r'\dfrac{12{,}500}{25} = 500')[1], EQ('H1.sol', '125 - 0.25 = 124.75')[1]]
   and vals[0] == ctx[y] and same(solve(Eq(x, y * (1 + p / 100)), y)[0], yH1), 'H1: each choice is evaluated with y = 100, p = 25 and x = 125')
seq('H1.sol', ctx[p], ctx[y], ctx[y]); seq('H1.trap', 25, 25)
it = Cq[1]; l1, r1 = EQ('H2.stem', r'\dfrac{2}{3}x - \dfrac{1}{2}y = 4'); l2, r2 = EQ('H2.stem', 'ax - 3y = c')
mult = Poly(l2, x, y).coeff_monomial(y) / Poly(l1, x, y).coeff_monomial(y)
typed(it, Poly(l1, x, y).coeff_monomial(x) * mult + r1 * mult, 'H2')
ok(mult == 6 and numsall('H2.sol') == [mult] and same(EQ('H2.sol', '4x - 3y = 24')[0], expand(l1 * mult)) and EQ('H2.sol', '4x - 3y = 24')[1] == r1 * mult and it['label'] == '$a + c =$', 'H2: the first equation times 6 is 4x - 3y = 24')
it = Cq[2]; par, lin = RHS('H3.stem', 'y = x^2 - 5x + 3'), RHS('H3.stem', 'y = x - 2'); cp = [pts(o)[0] for o in it['options']]
one(it, [par.subs(x, u_) == v_ and lin.subs(x, u_) == v_ for u_, v_ in cp], 'H3', 'options')
ok(all(lin.subs(x, u_) == v_ for u_, v_ in cp) and it['desmos'] == ['y=x^2-5x+3', 'y=x-2'] and sorted(solve(Eq(par, lin), x)) == [1, 5] and ptsall('H3.sol') == [cp[1]] and [u_ for u_, _ in cp] == [0, 1, 3, 4]
   and numsall('H3.sol') == [par.subs(x, cp[0][0]), cp[0][1], par.subs(x, cp[1][0]), par.subs(x, cp[2][0]), cp[2][1], par.subs(x, cp[3][0]), cp[3][1]]
   and same(EQ('H3.sol', 'x^2 - 6x + 5 = 0')[0], par - lin) and 'so the parabola decides' in U['H3.trap'], 'H3: all four points are on the line, and the parabola values are as shown')
it = Cq[3]; pct = numsall('H4.stem')[0]; ok(len(numsall('H4.stem')) == 1, 'H4: the question gives one number')
typed(it, 100 * ((1 + pct / 100)**2 - 1), 'H4'); r0 = 10
seq('H4.sol', r0, r0 * (1 + pct / 100), 100 * ((1 + pct / 100)**2 - 1), 1 + pct / 100); ok(pct == 20 and E('H4.sol', r'100\pi') == pi * r0**2 and E('H4.sol', r'144\pi') == pi * (r0 * R(12, 10))**2 and '(Enter the number without the percent sign.)' in it['stem'] and numsall('H4.trap') == [20, 40, R('1.2')], 'H4: the area goes from 100 pi to 144 pi')
it = Cq[4]; curve = RHS('H5.stem', 'y = a(x - 3)^2 + k'); pt = pts(U['H5.stem'])
sol = through(curve, pt, [a, k])
typed(it, sol[0][k], 'H5'); ok(pt == [(1, 11), (4, -4)] and sol == [{a: 5, k: -9}] and it['label'] == '$k =$' and 'What is the value of $k$?' in it['stem'] and has('H5.trap', '(3, k)'), 'H5: a = 5 and k = -9')
it = Cq[5]; top = EQ('H6.sol', '8x^2 + 14x - 9 = (ax - 1)(4x + b)')[0]; left, right = EQ('H6.stem', r'\dfrac{8x^2 + 14x - 9}{ax - 1} = 4x + b')
sol = fit(top, (a * x - 1) * right, [a, b])
typed(it, sol[0][a] + sol[0][b], 'H6'); ok(sol == [{a: 2, b: 9}] and same(left * (a * x - 1), top) and same(expand((a * x - 1) * right), E('H6.sol', '4ax^2 + (ab - 4)x - b')) and it['label'] == '$a + b =$' and has('H6.stem', r'\dfrac{1}{a}'), 'H6: a = 2 and b = 9')

# ---------------- Exit ticket
it = X[0]; minutes = 60 * (24 * d + h)
one(it, [same(v, minutes) for v in values(it)], 'X1')
ctx = {d: EQ('X1.exp', 'd = 1')[1], h: EQ('X1.exp', 'h = 2')[1]}; vals = [v.subs(ctx) for v in values(it)]
seq('X1.exp', 24 * ctx[d] + ctx[h], vals[3], vals[3], vals[0], vals[1], vals[2])
it = X[1]; sol = fit(*EQ('X2.q', '6(x + a) = bx + 54'), [a, b])
one(it, [v == sol[0][a] for v in values(it)], 'X2'); ok(sol == [{a: 9, b: 6}] and 'What is the value of $a$?' in it['q'], 'X2: a = 9 and b = 6')
it = X[2]; sol = through(RHS('X3.q', 'y = ax^2 + 2'), pts(U['X3.q']), [a])
one(it, [v == sol[0][a] for v in values(it)], 'X3'); ok(ptsall('X3.q') == [(3, 20)] and sol == [{a: 2}], 'X3: a = 2')
it = X[3]; left, right = EQ('X4.q', r'\dfrac{x + 9}{x - 1} = 3')
one(it, [left.subs(x, v) == right for v in values(it)], 'X4')
others = [left.subs(x, v) for i_, v in enumerate(values(it)) if i_ != it['correct']]
ok(others == [nums(U['X4.exp'])[1], E('X4.exp', r'\dfrac{14}{4}'), E('X4.exp', r'\dfrac{21}{11}')] and E('X4.exp', r'\dfrac{15}{5}') == left.subs(x, 6) == 3, 'X4: 6 works, and the other choices give 6, 14/4 and 21/11')

# ---------------- Formulas that state no equation, read by name so that the formula audit (layer 2b) can account for each
ok(has('R2.row4', r'b \neq d') and has('R2.row4', 'a = c'), 'R2 row 4: no solution means the x terms match and the constants do not')
fam = RHS('R3.lead', 'y = kx + 1')
ok(fam.subs(x, 0) == 1 and fam.coeff(x) == k and [fam.subs(k, v_) for v_ in (1, 2, 3)] == [x + 1, 2 * x + 1, 3 * x + 1], 'R3 lead: the lines y = kx + 1 all pass through (0, 1)')
ok(ptsall('R3.row5') == [(3, 7), (4, 0), (0, -2)] and numsall('R3.row5') == [4, -2] and has('R3.row5', 'f(3) = 7'), 'R3 row 5: the three points')
c4 = RHS('R4.C', 'y = 2x^2 + 5')
ok(ptsall('R4.C') == [(1, 7), (2, 13), (3, 23), (1, 7), (3, 23)] and all(c4.subs(x, u_) == v_ for u_, v_ in pts(U['R4.C'])), 'R4 Example C: all three pairs of the table fit the choice that is marked')
ok(has('M8', 'a + b') and has('M8', 'a'), 'M8: the sum and the single value')
ok(has('S3.say', 'x > 2') == has('S3.prob', 'x > 2') and EQ('S3.say', 'x = 3')[1] > 2, 'S3: the value chosen fits the condition x > 2')
_tests = re.findall(r'Is \$(-?\d+ (?:\\geq|&lt;) -?\d+)\$\?', U['S12.sol'])
for _t in _tests:
    has('S12.sol', _t)
ok(len(_tests) == 6 and has('S12.prob', r'y \geq 3x - 4') and has('S12.prob', 'y &lt; -x + 8'), 'S12: six tests in the solution (their numbers are checked above), and the two inequalities')
ok(has('KC5.exp', '(x - h)^2') and same(E('KC5.exp', 'x + 6'), E('KC5.exp', 'x - (-6)')) and same(E('KC5.exp', 'x + 6')**2 - 1, RHS('KC5.q', 'y = (x + 6)^2 - 1')), 'C5: x + 6 is x - (-6), so h = -6')
ok(has('P11.sol', 'a > 0') and has('H1.stem', 'p > 0'), 'P11 and H1: the conditions on the constants')
# formulas that the planted-error test of 2026-12-23 found unread
ok(same(RHS('S6.sol', 'y = a(x - h)^2 + k'), a * (x - h)**2 + k) and same(E('S6.sol', 'x - h').subs(h, -4), E('S6.sol', 'x + 4')) and same(E('S6.say', 'x + 4'), E('S6.say', 'x - (-4)'))
   and has('S6.trap', '(x + 4)') and same(E('S6.trap', 'x + 4'), E('S6.sol', 'x + 4')), 'S6: the pattern, and x + 4 read as x - (-4)')
ok(has('S6.micro.exp', '(y - k)^2') and same(E('S6.micro.exp', 'y + 2'), E('S6.micro.exp', 'y - (-2)')), 'S6 quick check: y + 2 is y - (-2)')
_l1, _r1 = EQ('H2.stem', r'\dfrac{2}{3}x - \dfrac{1}{2}y = 4'); _l2, _r2 = EQ('H2.stem', 'ax - 3y = c')
ok(same(EQ('H2.sol', 'ax - 3y = c')[0], _l2) and EQ('H2.sol', 'ax - 3y = c')[1] == _r2 and E('H2.sol', r'-\dfrac{1}{2}y') == Poly(_l1, x, y).coeff_monomial(y) * y
   and E('H2.sol', '-3y') == Poly(_l2, x, y).coeff_monomial(y) * y and pcs('H2.sol').count('4x - 3y = 24') == 2, 'H2: the solution quotes the second equation and the two y terms as the question prints them')
ok(has('P3.sol', '(-5)^2 - 2(-5) - 35') and same(*EQ('P3.sol', 'x^2 - 2x - 35 = (x - 7)(x + 5)')), 'P3: the substitution as printed, and the factored form')
ok(ptsall('P7.sol') == pts(U['P7.stem']), 'P7: the solution uses the two points of the question')
# and the ones the second planted-error batch found
ok(same(E('S9.trap', '20 - 2b'), 5 * 4 - 2 * b) and same(E('S9.trap', 'b(-2)'), -2 * b) and same(E('S9.trap', '2b'), 2 * b) and same(EQ('S9.sol', '20 + 2b = 26')[0], 5 * 4 - b * (-2)), 'S9: the mistake writes 20 - 2b where the substitution gives 20 + 2b')
ok(E('P1.trap', '60m') == 60 * m, 'P1: m minutes is 60m seconds')
_par, _lin = RHS('H3.stem', 'y = x^2 - 5x + 3'), RHS('H3.stem', 'y = x - 2')
ok(same(EQ('H3.sol', 'x^2 - 5x + 3 = x - 2')[0], _par) and same(EQ('H3.sol', 'x^2 - 5x + 3 = x - 2')[1], _lin) and same(E('H3.sol', 'x^2 - 5x + 3'), _par) and E('H3.sol', '1 - 5 + 3') == _par.subs(x, 1)
   and re.findall(r'At \$x = (-?\d+)\$', U['H3.sol']) == [str(u_) for u_, _ in cp], 'H3: the solution quotes the two equations of the question and tests the x of each choice in order')
_f8 = a * x**2 + b * x + c
ok(re.findall(r'use \$x = (\d+)\$', U['S8.sol']) == ['0', '1', '2'] and has('S8.sol', 'f(0) = c') and same(EQ('S8.sol', 'a + b - 5 = -4')[0], _f8.subs({x: 1, c: -5})) and same(EQ('S8.sol', '4a + 2b - 5 = 3')[0], _f8.subs({x: 2, c: -5}))
   and same(EQ('S8.sol', '3(2)^2 - 2(2) - 5 = 3')[0], _f8.subs({a: 3, b: -2, c: -5, x: 2})), 'S8: each step uses the x it names')
_q11 = EQ('S11.sol', '2w^2 + 3w - 90 = 0')[0]
ok(same(_q11, expand(EQ('S11.sol', 'w(2w + 3) = 90')[0] - EQ('S11.sol', 'w(2w + 3) = 90')[1])) and same(EQ('S11.sol', '(2w + 15)(w - 6) = 0')[0], _q11), 'S11: the quadratic and its factored form')
ok(has('R1.C', '2(1)^2 - 5(1)') and has('S6.sol', 'g(-4) = -3(0)^2 + 17'), 'R1 Example C and S6: the substitutions as printed')
_it3 = G[2]
ok([v_ for i_, v_ in enumerate(values(_it3, 'options')) if i_ != _it3['correct']] == [EQ('P3.sol', 'x = -35')[1], EQ('P3.sol', 'x = -7')[1], EQ('P3.sol', 'x = 5')[1]], 'P3: the three other values the solution tests are the three other choices')

# ---------------- The strategy each question carries
for i, st in enumerate(S):
    key_ = KEYS[i // 3]
    ok(st['strat'] == key_ and st['ess'] is False and st['name'].startswith('Strategy %d, %s: ' % (i // 3 + 1, SHORT[i // 3])), 'step %d belongs to Strategy %d and is named after it' % (i + 1, i // 3 + 1))
    ok(st['sol'].startswith('<strong>Given:</strong> '), 'step %d: the solution starts with what is given' % (i + 1))
    labels = re.findall(r'<strong>Step (\d+): ', st['sol'])
    ok(labels == [str(j + 1) for j in range(len(labels))], 'step %d: the steps are numbered in order' % (i + 1))
ok([s_.split(': ', 1)[1] for s_ in (st['name'] for st in S[:3])] == ['letters in the answer choices', 'a percent change with no starting amount', 'which expression is equivalent'], 'steps 1 to 3 take the three kinds of question of Strategy 1')
ok([sec_['sec'] for sec_ in B.FLUENCY] == ['A. Which strategy fits?'] + ['%s. %s' % (L, nm) for L, nm in zip('BCDE', SHORT)] and [len(sec_['items']) for sec_ in B.FLUENCY] == [8, 6, 7, 6, 5], 'skill practice: section A, then one section for each strategy')
ok(all(it.get('mc') for it in SEC['E']) and all(it.get('mc') for it in SEC['A']), 'skill practice: sections A and E are multiple choice')
for uid_, it in [('P%d' % (i + 1), q) for i, q in enumerate(G)] + [('H%d' % (i + 1), q) for i, q in enumerate(Cq)]:
    ok(it['strat'] in KEYS and it['sol'].startswith(B.FITS + SHORT[KEYS.index(it['strat'])].lower()) and it['ess'] is False, uid_ + ': the solution opens with the strategy the question carries')
    ok(it['type'] == 'mc' or it['strat'] != 'choices', uid_ + ': a typed answer never carries the strategy of testing the choices')
    ok((it['type'] == 'mc') == ('options' in it) == ('accept' not in it) and (it['type'] == 'ne') == ('label' in it), uid_ + ': the fields fit the question type')
ok([q['strat'] for q in G] == ['pick', 'point', 'choices', 'match', 'pick', 'match', 'point', 'choices', 'pick', 'point', 'match', 'choices'] and all([q['strat'] for q in G].count(k_) == 3 for k_ in KEYS), 'practice: three questions for each strategy, mixed')
ok([q['diff'] for q in G] == ['Easy'] * 4 + ['Medium'] * 6 + ['Medium-hard'] * 2 and [q['diff'] for q in Cq] == ['Medium-hard'] * 3 + ['Hard'] * 3, 'practice and challenge: the difficulty rises')
ok([q['strat'] for q in Cq] == ['pick', 'match', 'choices', 'pick', 'point', 'match'], 'challenge: the strategy of each question')
ok(len(X) == 4 and [e_['exp'].split(':')[0] for e_ in X] == ['Pick numbers', 'Match the pattern', 'Run the point through', 'Use the answer choices'], 'exit ticket: one question for each strategy, in order')
ok([re.search(r'href="#([^"]*)">(.*?)</a>', r_[1]).groups() for r_ in _fit_rows] == [(st_[4], st_[3]) for st_ in B.STRATEGIES], 'the chooser table links each row to its strategy card')

# ---------------- FIGURES, read from the drawing instructions
FIG = dict(re.findall(r"\n    (\w+): \{ (.*?)(?=,?\n    \w+: \{ |\n\};)", B.FIGS_JS, re.S))
ok(list(FIG) == ['r_param', 'p7'] and B.N_FIGS == 2, 'figures: two, in page order')
ok(_rules.count('data-fig="') == 1 and _cards[2].count('data-fig="r_param"') == 1 and [i for i, q in enumerate(G) if 'fig' in q] == [6] and not any('fig' in q for q in S + Cq), 'figures: one on the card of Strategy 3 and one in practice question 7')
lines = [(R(m_), R(b_), cls) for m_, b_, cls in re.findall(r"\{ m: (-?[\d.]+), b: (-?[\d.]+)(?:, cls: '(\w+)')? \}", FIG['r_param'])]
dots = [(R(u_), R(v_), lab) for u_, v_, lab in re.findall(r"\{ x: (-?[\d.]+), y: (-?[\d.]+), label: '([^']*)'", FIG['r_param'])]
ok([(m_, b_) for m_, b_, _ in lines] == [(v, line_.subs({x: 0})) for v in (1, 2, 3)] and [cls for _, _, cls in lines] == ['dash', '', 'dash'] and dots == [(2, 5, '(2, 5)')]
   and [m_ * 2 + b_ == 5 for m_, b_, _ in lines] == [False, True, False], 'R3 graph: the three lines y = kx + 1, with only k = 2 solid and through (2, 5)')
labs = re.findall(r"\{ x: (-?[\d.]+), y: (-?[\d.]+), text: 'k = (\d)'", FIG['r_param'])
ok(sorted(int(kq) for _, _, kq in labs) == [1, 2, 3] and all(R(v_) == int(kq) * R(u_) + 1 for u_, v_, kq in labs), 'R3 graph: each label is anchored on its own line')
ok(FIG['r_param'].count("alt: 'three lines through (0, 1): y = x + 1, y = 2x + 1 and y = 3x + 1; only the middle line, with k = 2, passes through the marked point (2, 5)'") == 1, 'R3 graph: the description for screen readers')
cv = [eval(body, {'x': x}) for body in re.findall(r"f: function\(x\) \{ return (.*?); \}", FIG['p7'])]
dots7 = [(R(u_), R(v_)) for u_, v_ in re.findall(r"\{ x: (-?[\d.]+), y: (-?[\d.]+) \}", FIG['p7'].split('points: [')[1])]
solP7 = through(RHS('P7.stem', 'y = ax^2 + c'), pts(U['P7.stem']), [a, c])[0]
ok(len(cv) == 1 and same(cv[0], RHS('P7.stem', 'y = ax^2 + c').subs(solP7)) and dots7 == pts(U['P7.stem']) and "grid: { step: 1, label: 2, nudge: { '2': 6, '-2': -6 } }" in FIG['p7'], 'P7 graph: the parabola of the answer, with the two points of the question marked on a unit grid')
ok(re.findall(r'xmin: (-?\d+), xmax: (-?\d+)', FIG['p7']) == re.findall(r'from: (-?\d+), to: (-?\d+)', FIG['p7']) == [('-4', '4')], 'P7 graph: the curve is drawn across the whole window')
ok(FIG['p7'].count("alt: 'a parabola on a grid that opens downward, with its highest point at (0, 6); it passes through the marked points (0, 6) and (2, -2)'") == 1 and cv[0].subs(x, 0) == 6, 'P7 graph: the description for screen readers')

# ---------------- THE BUILT PAGE: the sentences outside the question data that count strategies, sections and questions
_tmp = os.path.join(tempfile.mkdtemp(prefix='verify_strategies_'), 'sheet.html')
with contextlib.redirect_stdout(io.StringIO()):
    B.build(_tmp)
PAGE = B.series_links.strip(open(_tmp, encoding='utf-8').read())          # the page without the links between sheets (verify_series_links.py checks those)
os.remove(_tmp); os.rmdir(os.path.dirname(_tmp))
def page_has(text, what, times=1):
    ok(PAGE.count(text) == times, what + ': the built page prints ' + text)
page_has('<title>SAT Math Strategies</title>', 'title'); page_has('<h1>SAT Math Strategies</h1>', 'heading')
page_has('>1. Strategies</button>', 'tab 1 name'); page_has('<h2>Four strategies</h2>', 'tab 1 heading'); page_has('CONCEPT + DRILLS &bull; FOUR STRATEGIES', 'subtitle')
page_has("var RK_RULE_KEY = 'sat-strategies-sheet:rule';", 'saved answers key'); ok('sat-linear-sheet' not in PAGE and 'sat-radical-rational-sheet' not in PAGE, 'no other sheet\'s key')
page_has('Step 1 of 12', 'step count'); ok(len(S) == 12, 'twelve steps')
ok(all(q['ess'] is False for q in S + G + Cq) and 'starred' not in ''.join(UNITS.values()).lower() and '&#9733;' not in U['legend'] and 'last starred step' not in PAGE and 'unstarred' not in PAGE.lower(),
   'no strategy is starred: no question can show a star (the star chips in the scripts need "ess"), and the legend, the hints and the intros do not mention starred rules')
says(U['intro'], 'This sheet covers four strategies that work across topics. Strategy 1 replaces letters with numbers you choose. Strategy 2 lines up two sides that are written in the same form. Strategy 3 finds a constant by substituting a point you know. Strategy 4 tests the answer choices in place of solving.', 'intro: what each strategy does')
says(U['intro'], 'Then decide whether a strategy, Desmos or algebra makes more sense, and check that your answer addresses what the question asks.', 'intro: the closing sentence')
says(U['legend'], 'Examples A to C show three of them.', 'legend')
says(B.TAB2_INTRO, 'with three kinds of question for each one', 'worked examples intro')
says(B.TAB3_TOOLBAR, 'Section A asks which strategy fits a question.', 'skill practice intro'); says(B.TAB3_TOOLBAR, 'In sections B to E, type each answer as a number or select a choice.', 'skill practice intro: sections')
ok(all(len(it['accept']) == 1 and re.fullmatch(r'-?\d+', it['accept'][0]) for sec_ in B.FLUENCY for it in sec_['items'] if 'accept' in it) and any(it['accept'][0].startswith('-') for sec_ in B.FLUENCY for it in sec_['items'] if 'accept' in it)
   and 'Negative answers need the minus sign.' in B.TAB3_TOOLBAR, 'skill practice intro: every typed answer is a whole number, and one is negative')
says(B.TAB4_INTRO, 'Twelve SAT-style questions', 'practice intro'); ok(len(G) == 12, 'twelve practice questions'); says(B.TAB4_INTRO, 'One includes a graph.', 'practice intro: graphs')
says(B.TAB4_INTRO, 'They move from easier questions through medium to medium-hard at the end.', 'practice intro: difficulty')
ok(sum(1 for q in G + Cq if 'desmos' in q) == 2, 'two questions can load their equations into Desmos')
says(B.TAB5_INTRO, 'These six questions build on the practice set', 'challenge intro'); ok(len(Cq) == 6, 'six challenge questions')
says(B.TAB5_INTRO, '(a letter that depends on the others, fractions to clear before you match, a system where one equation rules nothing out, an area that depends on the square of a length, two parameters with two points, a rational expression)', 'challenge intro: the second idea of each question, in order')
says(B.TAB5_INTRO, 'After you check, a chip names a strategy that fits.', 'challenge intro: the chip')
for name in ('TAB2_INTRO', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
    ok(B.nw(getattr(B, name)) in PAGE, name + ' is on the page')
page_has(B.TAB3_TOOLBAR, 'skill practice intro is on the page'); page_has(B.TAB2_HOW, 'how the walkthrough works is on the page')
# The anchors that other sheets link to, and the script that opens a card from a link
for key_, num_, name_, short_, anchor_ in B.STRATEGIES:
    page_has('id="%s"' % anchor_, 'anchor of Strategy %d' % num_); page_has('<a class="jump" href="#%s">%s</a>' % (anchor_, short_), 'chooser link to Strategy %d' % num_)
ok([st_[4] for st_ in B.STRATEGIES] == ['pick-a-number', 'match-the-pattern', 'parameters-and-variables', 'use-the-answer-choices'], 'the four anchors keep their names (other sheets link to them)')
page_has('function goToHash()', 'the script that opens a card from a link'); page_has("window.addEventListener('hashchange', goToHash);", 'it follows the address'); page_has(B.STRAT_JS, 'the strategy names for chips and the report')
page_has("'<span class=\"diff-chip dark\" title=\"A strategy that fits this question\">' + stratName(p.strat) + '</span>'", 'challenge chip')
page_has("table(['Step', 'Strategy', '']", 'tutor report: the step table names the strategy')
# Links to SAT Math sheets are labelled with the topic, never with a number (the file names keep their old numbers).
LINKS = ((B.FUNC_URL, 'Functions'), (B.POLY_URL, 'Polynomials and Factoring'), (B.LINEAR_URL, 'Linear Equations'), (B.QUAD_URL, 'Quadratics'), (B.CIRC_URL, 'Circle Equations'), (B.PCT_URL, 'Percentages'),
         (B.MODEL_URL, 'Modeling and Scatterplots'), (B.EXP_URL, 'Exponents and Exponential Models'), (B.DESMOS1_URL, 'SAT Desmos 1: Core Moves'), (B.DESMOS2_URL, 'SAT Desmos 2: Next Steps'))
IN_LIBRARY = os.path.exists(os.path.join(B.ROOT, 'test-prep', 'sat', 'SAT-Math-2-Quadratics.html'))      # in the library (not in a bare copy of this folder)
for url, label in LINKS:
    ok(PAGE.count('<a href="' + url + '"') >= 1 and len(re.findall('<a href="' + re.escape(url) + r'"[^>]*>' + re.escape(label) + r'(?: &#8594;)?</a>', PAGE)) == PAGE.count('<a href="' + url + '"') and url.startswith(B.SITE) and url.endswith('.html'), 'link: ' + label)
    if IN_LIBRARY:
        ok(os.path.exists(os.path.join(B.ROOT, url[len(B.SITE):])), 'link target exists: ' + url[len(B.SITE):])
ok(set(re.findall(r'href="(' + re.escape(B.SITE) + r'test-prep/sat/[^"#]*)', PAGE)) == {u_ for u_, _ in LINKS}, 'the page links to these SAT sheets and no others')
ok(not re.search(r'SAT Math \d|\bMath \d+[A-C]?\b|\bsheet \d+[A-C]?\b|companion', PAGE), 'the page names no SAT Math sheet by number')
ok((B.FIRST_URL, B.FIRST_TITLE) == (B.LINEAR_URL, 'Linear Equations'), 'the first topic in the work-through order')
page_has('Ready for the first topic? Start the series with <a href="' + B.FIRST_URL + '" ' + B.A_STYLE + '>' + B.FIRST_TITLE + ' &#8594;</a></p>\n        </div>', 'exit card: it ends with the link to the first topic')
ok('Ready for the next topic?' not in PAGE and 'Khan Academy' not in PAGE and 'The previous sheet in the series' not in PAGE, 'exit card: no next-topic line, no previous-sheet line and no Khan Academy line')
page_has('https://satsuite.collegeboard.org/digital/digital-practice-preparation', 'exit card: the Bluebook link')
# The rules that the notes point to, by number, as the topic sheets print them
RULE_NAMES = (('R1.note', 'Rule 4 of <a href="' + B.PCT_URL + '"', 'SAT-Math-6-Percentages.html', 4, 'Changes in a row multiply'),
              ('R1.note', 'and Rule 6 covers percent sentences with letters', 'SAT-Math-6-Percentages.html', 6, 'Percent sentences with letters'),
              ('R2.note', 'Rule 4 of <a href="' + B.FUNC_URL + '"', 'SAT-Math-3-Functions.html', 4, 'Equations that are true for every $x$'),
              ('R2.note', 'Rule 3 of <a href="' + B.POLY_URL + '"', 'SAT-Math-9-Polynomials-and-Factoring.html', 3, 'Identical equations: true for every $x$'),
              ('R2.note', 'Rule 5 of <a href="' + B.LINEAR_URL + '"', 'SAT-Math-1-Linear-Equations.html', 5, 'How many solutions does a system have?'),
              ('R2.note', 'Rule 1 of <a href="' + B.QUAD_URL + '"', 'SAT-Math-2-Quadratics.html', 1, 'Three forms of a parabola'),
              ('R2.note', 'Rule 1 of <a href="' + B.CIRC_URL + '"', 'SAT-Math-8-Circle-Equations.html', 1, 'Standard form: read the center and the radius'),
              ('R3.note', 'Rule 7 of <a href="' + B.MODEL_URL + '"', 'SAT-Math-10-Modeling-and-Scatterplots.html', 7, 'A constant in a model, and average rate of change'),
              ('R3.note', 'Rule 8 of <a href="' + B.EXP_URL + '"', 'SAT-Math-7-Exponents-and-Exponential-Models.html', 8, 'A constant to find, and average rate of change'))
for uid_, piece, fname, num_, name_ in RULE_NAMES:
    says(U[uid_], piece, uid_)
    if IN_LIBRARY:
        ok(re.search(r'Rule %d</span><span class="rname">%s</span>' % (num_, re.escape(name_)), open(os.path.join(B.ROOT, 'test-prep', 'sat', fname), encoding='utf-8').read()), '%s: Rule %d is "%s"' % (fname, num_, name_))
ok(sum(len(re.findall(r'Rule \d', U['R%d.note' % i])) for i in (1, 2, 3, 4)) == len(RULE_NAMES) and 'Strategy 3 in reverse' in U['R4.note'] and 'as in Strategy 3' in U['R2.row6'], 'every rule that a note names is in the list above')
# The Desmos badges: which strategy carries which move, and the move names as the Desmos sheets print them
BADGES = [re.findall(r'<a class="dz-badge" href="([^"]*)#move-(\d+)"[^>]*title="([^"]*)"', card.split('</div>', 1)[0]) for card in _cards]
ok(BADGES == [[(B.DESMOS1_URL, '6', 'SAT Desmos 1: Core Moves, Move 6: Name the function, then reuse it and test the choices')],
              [(B.DESMOS2_URL, '4', 'SAT Desmos 2: Next Steps, Move 4: Match two expressions for every x')],
              [(B.DESMOS1_URL, '5', 'SAT Desmos 1: Core Moves, Move 5: Slide an unknown constant'), (B.DESMOS2_URL, '1', 'SAT Desmos 2: Next Steps, Move 1: Use a tilde to find the constants: a function through given points')],
              [(B.DESMOS1_URL, '6', 'SAT Desmos 1: Core Moves, Move 6: Name the function, then reuse it and test the choices')]], 'Desmos badges: the move each strategy points to')
if IN_LIBRARY:
    for url, mv, title in {bd for card_ in BADGES for bd in card_}:
        ok(re.search(r'Move %s</span><span class="rname">%s</span>' % (mv, re.escape(title.split(', Move %s: ' % mv, 1)[1].replace('for every x', 'for every $x$'))), open(os.path.join(B.ROOT, url[len(B.SITE):]), encoding='utf-8').read()), 'the Desmos sheet names Move %s as the badge does: %s' % (mv, title))
ok(PAGE.count('class="dz-badge"') == 6 and PAGE.count('.dz-badge { display: inline-flex;') == 1 and B.RULES.count(B.DZ_LEGEND) == 1, 'Desmos badges: five links and the legend sample, with their style rule')
ok(all(('Desmos route:' in U['R%d.note' % i]) for i in (1, 2, 3, 4)), 'each strategy explains its Desmos route in its note')
ok(chr(8212) not in PAGE, 'no em dash on the page')
ok(PAGE.count('data-fig="') == 1 and '"fig": "p7"' in PAGE, 'the page places both figures')

# =====================================================================================================
# Layer 2b: every formula that is not an equation. A formula such as $x + 4$, $5 - 6$ or $(0, 6)$ states
# nothing that can be tested on its own, so it has to be accounted for: layer 1 reads it by name, or it
# agrees with another formula of the same question (it is equal to one, to a part of one, or to the value
# of one for the values the question leads to). A formula that agrees with nothing is a number or a sign
# that nothing checks, and the audit names it.
# =====================================================================================================
from sympy import preorder_traversal, Number, Symbol
import random as _random
_rng = _random.Random(20261223)
_POINTS = [{sym: R(_rng.randint(2, 97), _rng.randint(2, 97)) for sym in SYM.values() if isinstance(sym, Symbol)} for _ in range(2)]
def _sig(e):
    """The values of a formula at two fixed points, rounded: equal formulas have equal signatures."""
    out = []
    for pt in _POINTS:
        v = e.xreplace(pt) if hasattr(e, 'xreplace') else e
        z = complex(v.evalf(18)) if hasattr(v, 'evalf') else complex(v)
        out.append(('%.9g' % z.real, '%.9g' % z.imag))
    return tuple(out)
def _put(e, case):
    return e.xreplace({s_: (v_ if hasattr(v_, 'xreplace') else R(v_)) for s_, v_ in case.items()}) if case and hasattr(e, 'xreplace') else e
def _free(e):
    return bool(getattr(e, 'free_symbols', None))
def group_of(uid):
    """The question a unit belongs to: S4, S4.micro, KB5, P3, H2, X1. A unit of tab 1 or of the page copy is its own group."""
    parts = uid.split('.')
    if re.fullmatch(r'(?:[SPHX]|K[A-E])\d+', parts[0]):
        return parts[0] + ('.micro' if len(parts) > 1 and parts[1] == 'micro' else '')
    return uid
GROUPS = {}
for _uid in UNITS:
    GROUPS.setdefault(group_of(_uid), []).append(_uid)
_REL = re.compile(r'<|>|&lt;|&gt;|\\leq|\\geq|\\neq|\\approx')
_POINT = re.compile(r'\((-?\d[\d.]*), (-?\d[\d.]*)\)')
_LETTERED = re.compile(r'<br>[A-D]\. \$(.*?)\$(?=<br>|$)')
def _kind(uid, piece):
    """How a formula is accounted for: 'eq' (layer 2 tests it), 'graph' (a graph's equation, y = ...: its right side is a formula),
    'rel' (an inequality), 'num', 'point', 'expr', or None (a single letter, a name, plain words)."""
    if '=' in piece:
        sides = [sd.strip() for sd in piece.split('=')]
        cases, _ = context(uid)
        if piece not in GENERAL.get(uid, []) and sides[0] == 'y' and len(sides) == 2 and 'x' in sides[1] and not any(y in cs for cs in cases):
            return 'graph'
        return 'eq'
    if piece in ('xy', r'\geq', r'\leq', '&lt;', '&gt;') or re.fullmatch(r'\([A-Za-z], [A-Za-z]\)', piece):
        return None                                      # the xy-plane, a symbol on its own, a point named by letters
    if _REL.search(piece):
        return 'rel'
    if _NUM.fullmatch(piece):
        return 'num'
    if _POINT.fullmatch(piece):
        return 'point'
    if not re.search(r'\d|[-+*/^]|\\d?frac|\\sqrt|\(', piece) and len(re.sub(r'[^A-Za-z]', '', piece)) <= 1:
        return None
    return 'expr'
def _reads(uid, piece):
    """The formulas a piece of math holds, as sympy: both sides of an equation, the formula itself, a point's coordinates."""
    _, funcs = context(uid)
    texts = [sd.strip() for sd in re.split(r'=|<|>|&lt;|&gt;|\\leq|\\geq|\\neq|\\approx', piece)] if ('=' in piece or _REL.search(piece)) else [piece]
    mt = _POINT.fullmatch(piece)
    if mt:
        texts = [mt.group(1), mt.group(2)]
    out = []
    for tx in texts:
        if not tx:
            continue
        try:
            out.append(read(tx, funcs))
        except Unreadable:
            pass
    return out
def _parts(e):
    """A formula and each part of it."""
    return list(preorder_traversal(e)) if hasattr(e, 'args') else [e]
# Formulas that agree with nothing else in their question and that layer 1 does not read by name, word for word, with the reason.
EXPR_OK = {
}
_SIGS = {}
def _sig_in(e, cs_key, cs):
    """The signature of a formula after a case's values are put in, and whether letters are left. Remembered, since formulas repeat."""
    key = (e, cs_key)
    if key not in _SIGS:
        te = _put(e, cs)
        _SIGS[key] = (_free(te), _sig(te))
    return _SIGS[key]
def ground(report=False):
    counts = {'by name': 0, 'agrees': 0, 'listed': 0}
    problems = []
    for gname, uids in GROUPS.items():
        occ = []                                         # every formula of the question: (unit, position, text)
        for uid in uids:
            for j, piece in enumerate(pcs(uid)):
                occ.append((uid, j, piece))
        lettered_ = {(uid, tx) for uid in uids for tx in _LETTERED.findall(UNITS[uid])}
        cases = []
        for uid in uids:
            for cs in context(uid)[0]:
                if cs not in cases:
                    cases.append(cs)
        if {} not in cases:
            cases.append({})
        keyed = [(gname, i) for i in range(len(cases))]
        vals = {_sig(v_) for cs in cases for v_ in cs.values() if not _free(v_)}
        todo = []
        for uid, j, piece in occ:
            kind = _kind(uid, piece)
            if kind in (None, 'eq') or re.search(r'\.opt\d$', uid) or (uid, piece) in lettered_:
                continue                                 # an answer choice is read by layer 1 with the others
            if (uid, piece) in USED or (kind == 'num' and uid in SEQ_USED) or (kind == 'point' and uid in PTS_USED):
                counts['by name'] += 1; continue
            if piece in EXPR_OK.get(uid, []):
                counts['listed'] += 1; continue
            if kind == 'rel':
                problems.append((uid, piece, 'is an inequality that layer 1 does not read')); continue
            target = _reads(uid, piece.split('=', 1)[1] if kind == 'graph' else piece)
            if not target:
                problems.append((uid, piece, 'cannot be read')); continue
            todo.append((uid, j, piece, target))
        if not todo:
            continue
        marks = {}                                       # for each formula of the question: the signatures of its parts, case by case
        for uid2, j2, piece2 in occ:
            parts = {pt_ for e in _reads(uid2, piece2) for pt_ in _parts(e)}
            per = []
            for ck, cs in zip(keyed, cases):
                got = [_sig_in(pt_, ck, cs) for pt_ in parts]
                per.append(({sg for fr, sg in got if fr}, {sg for fr, sg in got if not fr}))
            marks[(uid2, j2)] = per
        for uid, j, piece, target in todo:
            good = True
            for e in target:
                found = False
                letters = _free(e)
                for ci, (ck, cs) in enumerate(zip(keyed, cases)):
                    fr, ts = _sig_in(e, ck, cs)
                    others = [per[ci] for key, per in marks.items() if key != (uid, j)]
                    if fr:                               # still a formula: it has to be the same formula as another one, or as a part of one
                        found = any(ts in free_ for free_, _ in others)
                    elif not letters:                    # a number as printed: it is a value the question leads to
                        found = any(ts in num_ for _, num_ in others) or ts in vals
                    # a formula with letters is never accepted by its value alone: 4x + 5 is not 3x + 5 because both are 13 somewhere
                    if found:
                        break
                good = good and found
            if good:
                counts['agrees'] += 1
            else:
                problems.append((uid, piece, 'agrees with no other formula of its question, and layer 1 does not read it'))
    for uid, listed in EXPR_OK.items():
        for piece in listed:
            if piece not in pcs(uid):
                problems.append((uid, piece, 'is listed in EXPR_OK but is not on the page'))
    if report:
        for uid, piece, why in problems:
            print('%-14s %s   <-- %s' % (uid, piece, why))
        print(counts, len(problems), 'problem(s)')
    return counts, problems
if '--ground' in sys.argv:
    ground(report=True); sys.exit(0)
_gcounts, _gproblems = ground()
for _uid, _piece, _why in _gproblems:
    ok(False, 'formula in %s: %s %s' % (_uid, _piece, _why))
n_checks += sum(_gcounts.values())

# =====================================================================================================
# Layer 3: fingerprints of every piece of text, as last read and checked.
# =====================================================================================================
def fingerprint(text):
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:8]
PRINTS = {uid: fingerprint(text) for uid, text in UNITS.items()}
PRINTS.update({'fig.' + name: fingerprint(spec) for name, spec in FIG.items()})
for _i, _it in enumerate(S + [it for sec in B.FLUENCY for it in sec['items']] + G + Cq + X):
    PRINTS['key.%d' % _i] = fingerprint(repr((_it.get('accept'), _it.get('correct'), _it.get('desmos'), _it.get('diff'), _it.get('ess'), _it.get('strat'), _it.get('micro', {}).get('accept'), _it.get('micro', {}).get('correct'))))
if '--fingerprints' in sys.argv:
    print('FINGERPRINTS = {')
    _items = list(PRINTS.items())
    for _i in range(0, len(_items), 6):
        print('    ' + ' '.join('%r: %r,' % kv for kv in _items[_i:_i + 6]))
    print('}')
    sys.exit(0)
FINGERPRINTS = {
    'intro': 'd00aa482', 'legend': '23aceaa3', 'fit.lead': '276aee46', 'fit.row1': 'f846c20a', 'fit.row2': '0eedc913', 'fit.row3': '511232e4',
    'fit.row4': 'd3de3092', 'R1.name': 'a4f28ba3', 'R1.lead': '3f6744de', 'R1.row1': 'bfd42ee9', 'R1.row2': '9ef9cc8b', 'R1.row3': '011651cc',
    'R1.row4': '05de5bad', 'R1.row5': '084cc3e0', 'R1.row6': '9d5a7b22', 'R1.A': '8c920b8e', 'R1.B': '90ff5bbc', 'R1.C': '5440b73a',
    'R1.note': '69711a59', 'R2.name': 'c7f72568', 'R2.lead': 'be755b2f', 'R2.row1': '1718f723', 'R2.row2': '986fc567', 'R2.row3': 'e0d36804',
    'R2.row4': 'c1ef3520', 'R2.row5': '81385421', 'R2.row6': 'd51ed230', 'R2.A': '13bfdecd', 'R2.B': '56030172', 'R2.C': 'e92bdee3',
    'R2.note': '78951214', 'R3.name': 'ad1c00e8', 'R3.lead': '1cbf8bd6', 'R3.row1': 'dccaa3a6', 'R3.row2': 'b6fe3eb3', 'R3.row3': 'fe62f24f',
    'R3.row4': '9d57ae4d', 'R3.row5': '45286437', 'R3.row6': 'd619d90f', 'R3.A': '518cea0e', 'R3.B': '2450138c', 'R3.C': '4b28f668',
    'R3.note': '3d635633', 'R4.name': '52212223', 'R4.lead': '14bd71da', 'R4.row1': 'f975893a', 'R4.row2': 'f982b39c', 'R4.row3': '5f4dc7a1',
    'R4.row4': '759c701c', 'R4.row5': '4fe6339b', 'R4.row6': 'e7cc1a4d', 'R4.A': '13d272c6', 'R4.B': '51348a7c', 'R4.C': 'ac411f7a',
    'R4.note': '7fa6b061', 'mistakes.lead': '0619523b', 'M1': '0f252b7f', 'M2': 'b584349c', 'M3': 'cc4501f8', 'M4': 'ce34c7fe',
    'M5': '1611aca0', 'M6': '709f3331', 'M7': 'c18e8161', 'M8': 'bec000ad', 'S1.name': 'a3968d94', 'S1.rule': '3c465f5e',
    'S1.say': '90301b89', 'S1.prob': '670b1487', 'S1.sol': 'af28af3c', 'S1.trap': '55730d88', 'S1.micro.q': 'c251529d', 'S1.micro.exp': '498a47ef',
    'S1.micro.opt0': '402ec114', 'S1.micro.opt1': '8b1324fc', 'S1.micro.opt2': '19e2bee3', 'S1.micro.opt3': 'd482af5a', 'S2.name': 'ab3ee546', 'S2.rule': '40706e5f',
    'S2.say': '403e51fa', 'S2.prob': 'f3da98d2', 'S2.sol': 'b519ef9c', 'S2.trap': '1b65e3e5', 'S2.micro.q': '60d50efd', 'S2.micro.exp': '6635312f',
    'S3.name': 'e265acc3', 'S3.rule': '428bc935', 'S3.say': '166bc6e4', 'S3.prob': 'fc525e38', 'S3.sol': '7b3bd452', 'S3.trap': '563c6ea7',
    'S3.micro.q': 'a5152ff5', 'S3.micro.exp': '270e6c1e', 'S4.name': '5a727651', 'S4.rule': '7aaa2309', 'S4.say': '961ef9fa', 'S4.prob': 'a06235fc',
    'S4.sol': '86f156c7', 'S4.trap': '54e8ec3c', 'S4.micro.q': '9d3ddc55', 'S4.micro.exp': '9ab5e50a', 'S5.name': 'ef8a3ef3', 'S5.rule': 'a2850ffb',
    'S5.say': '229a3569', 'S5.prob': '1d27f62c', 'S5.sol': '2fc82b72', 'S5.trap': '4aa4490d', 'S5.micro.q': '368386d2', 'S5.micro.exp': 'ff275040',
    'S6.name': 'd71704d1', 'S6.rule': 'f9a47c1c', 'S6.say': '750253f8', 'S6.prob': '2229c6c4', 'S6.sol': '61ab2e53', 'S6.trap': 'ba89c79f',
    'S6.micro.q': '0458b4b2', 'S6.micro.exp': 'dce51de9', 'S7.name': 'b90cb10e', 'S7.rule': 'bb0f4791', 'S7.say': '3dd40ebd', 'S7.prob': '9a8b1cb0',
    'S7.sol': 'd004637e', 'S7.trap': 'd64c5ee1', 'S7.micro.q': '07884147', 'S7.micro.exp': '8ad6a9dc', 'S8.name': '0a6d2393', 'S8.rule': '5087d401',
    'S8.say': 'd5729b95', 'S8.prob': 'c53b3df1', 'S8.sol': 'c81556a2', 'S8.trap': '5b9678d3', 'S8.micro.q': 'f569e067', 'S8.micro.exp': '73cbd805',
    'S9.name': 'fa7a256a', 'S9.rule': '7b215204', 'S9.say': '05ae8233', 'S9.prob': 'd94689da', 'S9.sol': 'cf3f56e5', 'S9.trap': 'a34cd9f2',
    'S9.micro.q': 'e7aa5e66', 'S9.micro.exp': 'd395a3d6', 'S10.name': '466c24fe', 'S10.rule': 'f1f857a4', 'S10.say': '054a8c59', 'S10.prob': '6423be40',
    'S10.sol': '8be44429', 'S10.trap': '2e4fd64e', 'S10.micro.q': 'b89cb710', 'S10.micro.exp': 'c29da60d', 'S10.micro.opt0': 'dce34f4d', 'S10.micro.opt1': '7cde695f',
    'S10.micro.opt2': '79069377', 'S10.micro.opt3': 'e0a0db32', 'S11.name': 'ab0c1cd8', 'S11.rule': '46d4f5a7', 'S11.say': '6afa192b', 'S11.prob': '521f51f5',
    'S11.sol': 'fad74aa8', 'S11.trap': 'c4c8db60', 'S11.micro.q': '5b85cd9b', 'S11.micro.exp': 'c5ae0ecb', 'S11.micro.opt0': '601a7806', 'S11.micro.opt1': '8455f3b5',
    'S11.micro.opt2': 'fc606f7f', 'S11.micro.opt3': 'edf07483', 'S12.name': '2a163a42', 'S12.rule': '26d77835', 'S12.say': 'd431ba75', 'S12.prob': '63ecfbb5',
    'S12.sol': 'f066a983', 'S12.trap': '9d556bec', 'S12.micro.q': '8628b242', 'S12.micro.exp': 'f0ca8a01', 'S12.micro.opt0': '04d740be', 'S12.micro.opt1': 'd56d473e',
    'S12.micro.opt2': '946c1767', 'S12.micro.opt3': '4a6f083b', 'KA.sec': '59ac697a', 'KA1.q': '223b08fc', 'KA1.exp': '53d487ca', 'KA1.opt0': 'a4f28ba3',
    'KA1.opt1': 'c7f72568', 'KA1.opt2': 'bad0799c', 'KA1.opt3': '52212223', 'KA2.q': '01cdf3a3', 'KA2.exp': '4e8bddf6', 'KA2.opt0': 'a4f28ba3',
    'KA2.opt1': 'c7f72568', 'KA2.opt2': 'bad0799c', 'KA2.opt3': '52212223', 'KA3.q': '8c8f0d2c', 'KA3.exp': 'c14cb31d', 'KA3.opt0': 'a4f28ba3',
    'KA3.opt1': 'c7f72568', 'KA3.opt2': 'bad0799c', 'KA3.opt3': '52212223', 'KA4.q': '11e5d8a3', 'KA4.exp': '0a8b597b', 'KA4.opt0': 'a4f28ba3',
    'KA4.opt1': 'c7f72568', 'KA4.opt2': 'bad0799c', 'KA4.opt3': '52212223', 'KA5.q': '81eb7078', 'KA5.exp': '1fbe9d14', 'KA5.opt0': 'a4f28ba3',
    'KA5.opt1': 'c7f72568', 'KA5.opt2': 'bad0799c', 'KA5.opt3': '52212223', 'KA6.q': '4a8000d5', 'KA6.exp': '08b4e888', 'KA6.opt0': 'a4f28ba3',
    'KA6.opt1': 'c7f72568', 'KA6.opt2': 'bad0799c', 'KA6.opt3': '52212223', 'KA7.q': '06d1e9ca', 'KA7.exp': 'b9adcd52', 'KA7.opt0': 'a4f28ba3',
    'KA7.opt1': 'c7f72568', 'KA7.opt2': 'bad0799c', 'KA7.opt3': '52212223', 'KA8.q': 'd7598517', 'KA8.exp': '49616da6', 'KA8.opt0': 'a4f28ba3',
    'KA8.opt1': 'c7f72568', 'KA8.opt2': 'bad0799c', 'KA8.opt3': '52212223', 'KB.sec': '9769e0c1', 'KB1.q': '51b6769d', 'KB1.exp': 'b33a4cad',
    'KB2.q': '52e099b3', 'KB2.exp': '3285de8f', 'KB3.q': '194ccdcc', 'KB3.exp': '0a62cbea', 'KB4.q': 'e703de3e', 'KB4.exp': '498fd5a3',
    'KB5.q': '8f6e2861', 'KB5.exp': '305000fd', 'KB6.q': 'f3aa4c76', 'KB6.exp': '685f68d9', 'KB6.opt0': '76b28785', 'KB6.opt1': '69049662',
    'KB6.opt2': '3c7f6a17', 'KB6.opt3': '1264f91c', 'KC.sec': '3f7cbb01', 'KC1.q': '284c91c4', 'KC1.exp': 'aabd56a4', 'KC2.q': '2606f838',
    'KC2.exp': '9c1547a3', 'KC3.q': 'fba663b2', 'KC3.exp': 'f6deb7b4', 'KC4.q': '8722d90c', 'KC4.exp': 'dcc5164b', 'KC5.q': 'f1439e9c',
    'KC5.exp': 'dca3ec1a', 'KC6.q': '9c5b3710', 'KC6.exp': '5a9668c6', 'KC7.q': 'd7169c68', 'KC7.exp': '097259bb', 'KD.sec': '2ca03122',
    'KD1.q': '3c14baa5', 'KD1.exp': '6e75b48f', 'KD2.q': 'deb98734', 'KD2.exp': '072bbf28', 'KD3.q': '70c4527b', 'KD3.exp': '9ad6178e',
    'KD4.q': '68422560', 'KD4.exp': '3ca654bc', 'KD5.q': '2a651b23', 'KD5.exp': '5b1d844a', 'KD6.q': '8e146239', 'KD6.exp': '92c0ae09',
    'KE.sec': '9c104c07', 'KE1.q': '9682e390', 'KE1.exp': '7c39dbce', 'KE1.opt0': '79069377', 'KE1.opt1': '601a7806', 'KE1.opt2': 'e0a0db32',
    'KE1.opt3': '8455f3b5', 'KE2.q': '6f63151e', 'KE2.exp': '2107e873', 'KE2.opt0': '0b31b51d', 'KE2.opt1': '7cde695f', 'KE2.opt2': '79069377',
    'KE2.opt3': 'f1965fae', 'KE3.q': 'd44ce465', 'KE3.exp': 'e879a3c5', 'KE3.opt0': '69273482', 'KE3.opt1': '5506b583', 'KE3.opt2': 'c04fa1d7',
    'KE3.opt3': '79ad99fd', 'KE4.q': 'a1a991de', 'KE4.exp': 'bcbadb6f', 'KE4.opt0': 'e0a0db32', 'KE4.opt1': 'bf2c9074', 'KE4.opt2': 'c6878713',
    'KE4.opt3': '030e19e4', 'KE5.q': '7c339130', 'KE5.exp': 'af86e487', 'KE5.opt0': '9fa6514b', 'KE5.opt1': '6fa06b6e', 'KE5.opt2': '0bfa74ec',
    'KE5.opt3': 'a3420461', 'P1.stem': '3a3e9b2b', 'P1.sol': 'ab713e96', 'P1.trap': 'dd773a23', 'P1.opt0': 'c2658d32', 'P1.opt1': '33cc4c18',
    'P1.opt2': 'c6fd8803', 'P1.opt3': '3952f375', 'P2.stem': '2c4ed08c', 'P2.sol': '788a5c7e', 'P2.trap': 'c6e0fe3f', 'P2.label': '2377461f',
    'P3.stem': 'f8918769', 'P3.sol': '1b1a9c2b', 'P3.trap': 'f4388a07', 'P3.opt0': '486231ce', 'P3.opt1': 'ea223a5d', 'P3.opt2': 'a526e44e',
    'P3.opt3': '79069377', 'P4.stem': '8e09fccc', 'P4.sol': '9e999789', 'P4.trap': '6c45549c', 'P4.label': 'c17b21a3', 'P5.stem': 'fb5b76c2',
    'P5.sol': 'ee7174a1', 'P5.trap': 'babb75dd', 'P5.opt0': '87a8787c', 'P5.opt1': '1183a120', 'P5.opt2': 'af59f5a8', 'P5.opt3': 'd0a61d34',
    'P6.stem': '8997ce88', 'P6.sol': '13e50110', 'P6.trap': 'd6b3569e', 'P6.label': '105e6663', 'P7.stem': 'c8bdd8af', 'P7.sol': 'cb0be4c0',
    'P7.trap': 'ed54c2b3', 'P7.opt0': '62a76677', 'P7.opt1': '1f34e107', 'P7.opt2': '41c54426', 'P7.opt3': '601a7806', 'P8.stem': '5807fc4d',
    'P8.sol': 'b30004e5', 'P8.trap': '049db532', 'P8.opt0': '8455f3b5', 'P8.opt1': 'fc606f7f', 'P8.opt2': 'edf07483', 'P8.opt3': 'e290f2cb',
    'P9.stem': '0ef65a69', 'P9.sol': 'f039d360', 'P9.trap': '0b0c808d', 'P9.opt0': 'bc1f9d9b', 'P9.opt1': '5e7a1b60', 'P9.opt2': '38588faf',
    'P9.opt3': 'd39c8474', 'P10.stem': 'e9b3a17d', 'P10.sol': 'b9bcf4a9', 'P10.trap': '9b85519a', 'P10.label': '2377461f', 'P11.stem': '1bed9e60',
    'P11.sol': '9ef8eb27', 'P11.trap': 'd2ab92c9', 'P11.label': '29c42fa4', 'P12.stem': '0a7a16d8', 'P12.sol': '512687b8', 'P12.trap': 'e6a739fb',
    'P12.opt0': '11a71c1a', 'P12.opt1': '11c8e333', 'P12.opt2': 'ade493d5', 'P12.opt3': '22d1808c', 'H1.stem': '2e45a119', 'H1.sol': 'dca0ca66',
    'H1.trap': '0284821d', 'H1.opt0': '21945217', 'H1.opt1': '41cce55a', 'H1.opt2': 'e0f029b7', 'H1.opt3': 'e1d7feb6', 'H2.stem': '49131070',
    'H2.sol': '710b193e', 'H2.trap': '0028d399', 'H2.label': '01833ae2', 'H3.stem': 'ab6c72fb', 'H3.sol': '895c02e2', 'H3.trap': 'acf14691',
    'H3.opt0': 'cdb1e50d', 'H3.opt1': 'e6f3bf59', 'H3.opt2': 'd261236e', 'H3.opt3': 'b1924ac4', 'H4.stem': 'e2f87e24', 'H4.sol': '07f95eec',
    'H4.trap': '72df51ba', 'H4.label': 'b5b93091', 'H5.stem': '49690167', 'H5.sol': '0bba221b', 'H5.trap': '4c9f606c', 'H5.label': '105e6663',
    'H6.stem': 'cb81b93b', 'H6.sol': 'f56b91ab', 'H6.trap': '340bc4c7', 'H6.label': 'c17b21a3', 'X1.q': 'e8f66b0d', 'X1.exp': '0cc87510',
    'X1.opt0': '8aeb7156', 'X1.opt1': '11956fa5', 'X1.opt2': '6ab83e55', 'X1.opt3': '711dff4f', 'X2.q': '5325acab', 'X2.exp': 'b284af04',
    'X2.opt0': '601a7806', 'X2.opt1': 'bf2c9074', 'X2.opt2': '5afbad0b', 'X2.opt3': 'b1cb5bdc', 'X3.q': '31512692', 'X3.exp': 'b391eb3c',
    'X3.opt0': '41c54426', 'X3.opt1': '7cde695f', 'X3.opt2': '601a7806', 'X3.opt3': '5e7a1b60', 'X4.q': '98639ff2', 'X4.exp': '22a275c5',
    'X4.opt0': '7cde695f', 'X4.opt1': '79069377', 'X4.opt2': '601a7806', 'X4.opt3': 'edf07483', 'TAB2_INTRO': '7583071b', 'TAB2_HOW': '4f01832b',
    'TAB3_TOOLBAR': 'ec379318', 'TAB4_INTRO': '876f7faf', 'TAB5_INTRO': 'bd066e5c', 'TAKEAWAY_PROMPT': 'fd48a057', 'fig.r_param': 'c6a54e00', 'fig.p7': 'b7cfae89',
    'key.0': '6cc5e8cd', 'key.1': '35f94a4b', 'key.2': '8cad6221', 'key.3': 'ac318eb5', 'key.4': 'ad565d58', 'key.5': '6a364209',
    'key.6': '7debb6b9', 'key.7': '6788b873', 'key.8': '0587bd53', 'key.9': '7af7accc', 'key.10': 'b7203666', 'key.11': '393a026f',
    'key.12': '039ae805', 'key.13': '1b5e3963', 'key.14': 'db0c0376', 'key.15': '0f2fc3ee', 'key.16': '039ae805', 'key.17': '1b5e3963',
    'key.18': '0f2fc3ee', 'key.19': 'db0c0376', 'key.20': '60ed5a37', 'key.21': '95a861b8', 'key.22': '73f29f8a', 'key.23': '66ff8e75',
    'key.24': 'fb81f953', 'key.25': '0f2fc3ee', 'key.26': '19cf117d', 'key.27': 'fb81f953', 'key.28': '377a418b', 'key.29': '66ff8e75',
    'key.30': 'fe6985fd', 'key.31': '1a542c5e', 'key.32': 'af503f8b', 'key.33': 'af503f8b', 'key.34': '377a418b', 'key.35': '66ff8e75',
    'key.36': '0a7aa4e0', 'key.37': '1a542c5e', 'key.38': '919e5e2f', 'key.39': '1b5e3963', 'key.40': 'db0c0376', 'key.41': '0f2fc3ee',
    'key.42': '039ae805', 'key.43': 'db0c0376', 'key.44': 'f03c7a97', 'key.45': '03eb3131', 'key.46': '020c3957', 'key.47': '2cb375f0',
    'key.48': '27e04f54', 'key.49': 'adab076c', 'key.50': 'bb97ad24', 'key.51': '41b3837b', 'key.52': '74c9d90d', 'key.53': '9fc5c73f',
    'key.54': 'f0e686f4', 'key.55': 'fe0f8d29', 'key.56': 'f7968bf4', 'key.57': '3afe72f2', 'key.58': '64e68ade', 'key.59': '275598c3',
    'key.60': '48f766b0', 'key.61': '25ecfa1f', 'key.62': '0f2fc3ee', 'key.63': '1b5e3963', 'key.64': '039ae805', 'key.65': 'db0c0376',
}
if os.environ.get('VERIFY_NO_FINGERPRINTS') != '1':
    ok(sorted(FINGERPRINTS) == sorted(PRINTS), 'fingerprints: the table lists every piece of text on the page, and nothing else')
    for _uid, _fp in PRINTS.items():
        ok(FINGERPRINTS.get(_uid) == _fp, 'the text of %s changed since it was last checked. Re-check its numbers, then update FINGERPRINTS (see the note at the top). It now reads: %s' % (_uid, UNITS.get(_uid, '(figure or answer key)')[:300]))

print('verify_strategies: %d checks passed' % n_checks)
