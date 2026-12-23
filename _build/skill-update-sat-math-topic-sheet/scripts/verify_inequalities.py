#!/usr/bin/env python3
"""Answer-key recomputations for the SAT Math sheet Inequalities and Absolute Value (needs sympy).
Run: python3 verify_inequalities.py   -> prints the number of checks; exits non-zero on any failure.

Three layers, so that a number cannot change in build_inequalities.py without this script noticing:

1. ANSWERS. Every answer is recomputed here from the question, typed again as sympy, and compared with
   what the builder stores: the accepted typed forms, the index of the correct choice and the choice
   strings. Each multiple-choice item is checked to have one correct choice and three that are not.
   The sentences that carry a computed number (a test of a point, a rounded quotient, a count) are
   rebuilt here from the computed values and looked up in the text.
2. STATEMENTS. Every equation and inequality printed in a rule, a solution, an explanation or a common
   mistake is read from the page text itself, turned into sympy, and tested:
     - a statement with numbers only has to be true (or false, where the text says "is false");
     - an inequality in one variable has to have the solution set typed here for that question (SETS);
     - an inequality in x and y has to be equivalent to one typed here for that question (RELS);
     - an equation has to be an identity, or true for the values the question leads to (CTX), or one
       of the boundary equations in RELS.
   The few lines that cannot be tested this way (a rule stated with general letters, a value named as
   a mistake) are listed word for word in GENERAL.
3. FINGERPRINTS. A short fingerprint of every piece of text, taken when it was last read and checked.
   If you edit a sentence, re-check its numbers, then print a new table with
   `python3 verify_inequalities.py --fingerprints` and paste it over FINGERPRINTS below.
   (VERIFY_NO_FINGERPRINTS=1 skips this layer; the planted-error test uses that to measure layers 1 and 2.)
The figures are checked too: each drawing is described in the builder by its boundaries and shaded side,
and those descriptions are compared with the question's inequalities typed here. Each Desmos badge is
compared with the move it names."""
import hashlib, math, os, re, sys
from fractions import Fraction as F
from sympy import (Symbol, Rational as R, simplify, expand, solve, Eq, Abs, S, Interval, Union, FiniteSet, EmptySet, oo, solveset,
                   Lt, Le, Gt, Ge, Ne, Integer, floor, ceiling, Poly, sqrt)

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_inequalities as B

n_checks = 0
def ok(cond, what):
    global n_checks
    n_checks += 1
    assert bool(cond), 'FAILED: ' + what

class _Sym(dict):
    def __missing__(self, name):
        self[name] = Symbol(name, real=True)
        return self[name]
SYM = _Sym()
x, y, a, b, c, d, k, m, n, p, q, s, t, w, h, e = (SYM[ch] for ch in 'xyabcdkmnpqstwhe')
A_, B_ = SYM['A'], SYM['B']
def same(e1, e2): return simplify(expand(e1 - e2)) == 0

def val(s_):
    """A typed answer as an exact fraction: '4/3', '-.5', '1.333'."""
    s_ = s_.strip()
    neg = s_.startswith('-')
    s_ = s_.lstrip('-')
    if '/' in s_:
        t_, w_ = s_.split('/'); v = F(t_) / F(w_)
    else:
        v = F('0' + s_ if s_.startswith('.') else s_)
    return -v if neg else v

def grid(item, true, what):
    """The accept list is exactly: the true value first, then any decimal forms (exact, or cut or rounded at 3 or more places)."""
    acc = item['accept']; true = F(str(true)) if not isinstance(true, F) else true
    ok(val(acc[0]) == true, what + ': first accepted form ' + acc[0])
    for s_ in acc[1:]:
        ok(abs(val(s_) - true) < F(1, 1000) and ('.' in s_) and (val(s_) == true or len(s_.split('.')[1]) >= 3), what + ': accepted form ' + s_)

def only(item, true, what):
    """A whole-number answer: the accept list is that one number."""
    ok(item['accept'] == [str(true)], what + ': the accepted answer is %s (builder has %s)' % (true, item['accept']))

def mc_test(item, flags, strings, what, key='opts'):
    """`flags` says which of the four choices are correct; one should be, and the builder should mark it."""
    ok(item[key] == strings, what + ': choice strings match the builder')
    ok(len(flags) == 4 and flags.count(True) == 1, what + ': one correct choice (found %d)' % flags.count(True))
    ok(item['correct'] == flags.index(True), what + ': the builder marks choice %d' % flags.index(True))

def says(text, piece, what, times=1):
    ok(text.count(piece) == times, what + ': the text says ' + piece + (' (%d times, found %d)' % (times, text.count(piece)) if times != 1 or text.count(piece) > 1 else ''))

def tx(v):
    """A number as the page prints it: -3, 2.5, 397.50 is written by hand where needed."""
    v = F(str(v)) if not isinstance(v, F) else v
    if v.denominator == 1:
        return str(v.numerator)
    dec = float(v)
    if F(str(dec)) == v:
        return str(dec)
    return ('-' if v < 0 else '') + '\\dfrac{%d}{%d}' % (abs(v.numerator), v.denominator)

OPS = {'<': '<', '>': '>', '<=': '\\leq', '>=': '\\geq', '=': '='}
TRUE = {'<': lambda u, v: u < v, '>': lambda u, v: u > v, '<=': lambda u, v: u <= v, '>=': lambda u, v: u >= v, '=': lambda u, v: u == v}
def claim(lhs, op, rhs):
    """A tested statement as the page prints it, with its verdict: '$2 \\geq -3$ is true'."""
    return '$%s %s %s$' % (tx(lhs), OPS[op], tx(rhs)), TRUE[op](F(str(lhs)), F(str(rhs)))

# ---------------------------------------------------------------- sets of real numbers, typed in interval notation
def iv(text):
    """'(6,oo)', '(-oo,-6]', '[4,10]', '(-oo,-7)u(2,oo)', 'empty', 'all'."""
    if text == 'empty': return S.EmptySet
    if text == 'all': return S.Reals
    out = S.EmptySet
    for part in text.replace(' ', '').split('u'):
        lo, hi = part[1:-1].split(',')
        end = lambda z: -oo if z == '-oo' else oo if z == 'oo' else R(z)
        out = Union(out, Interval(end(lo), end(hi), left_open=(part[0] == '('), right_open=(part[-1] == ')')))
    return out

def same_set(s1, s2):
    if s1 == s2:
        return True
    try:
        return (s1 - s2).is_empty is True and (s2 - s1).is_empty is True
    except Exception:
        return False

def integers_in(st, lo=-200, hi=200):
    return [i for i in range(lo, hi + 1) if st.contains(Integer(i)) == True]

# =====================================================================================================
# The page text, cut into units: one unit per formula row, example, note, mistake and question field.
# =====================================================================================================
UNITS = {}
def unit(uid, text):
    assert uid not in UNITS, uid
    UNITS[uid] = text

_rules = B.RULES
unit('intro', re.search(r'<p class="ref-intro">(.*?)</p>', _rules, re.S).group(1))
unit('legend', re.search(r'<div class="legend">(.*?)</div>\n', _rules, re.S).group(1))
_starts = [mt.start() for mt in re.finditer(r'<div class="ref-rule(?: ess)?">', _rules)] + [_rules.index('<hr class="ref-divider">')]
_cards = [_rules[_starts[i]:_starts[i + 1]] for i in range(len(_starts) - 1)]
ok(len(_cards) == 8, 'rules tab: eight rule cards')
ok([('ref-rule ess' in card[:30]) for card in _cards] == [True] * 5 + [False] * 3, 'rules tab: Rules 1 to 5 are starred, Rules 6 to 8 are not')
CARD_BADGES, CARD_FIGS = {}, {}
for i, card in enumerate(_cards, 1):
    tag = re.search(r'<span class="rtag">(.*?)</span><span class="rname">(.*?)</span>(.*?)</div>\n', card, re.S)
    ok(tag.group(1).endswith('Rule %d' % i), 'rule card %d is numbered %d' % (i, i))
    CARD_BADGES[i] = tag.group(3)
    CARD_FIGS[i] = re.findall(r'data-fig="(\w+)"', card)
    unit('R%d.name' % i, tag.group(2))
    unit('R%d.lead' % i, re.search(r'<p class="ref-lead">(.*?)</p>', card, re.S).group(1))
    for j, row in enumerate(re.findall(r'<div class="frow"><div class="flabel">(.*?)</div><div class="fmath">(.*?)</div></div>', card, re.S), 1):
        unit('R%d.row%d' % (i, j), row[0] + ' | ' + row[1])
    for letter, text in re.findall(r'<div class="ref-ex"><span class="exlab">Example (\w)</span>(.*?)</div>\n', card, re.S):
        unit('R%d.%s' % (i, letter), text)
    for j, row in enumerate(re.findall(r'<div class="dz-x">(.*?)</div>(?:<div class="dz-see">(.*?)</div>)?', card, re.S), 1):
        unit('R%d.dz%d' % (i, j), row[0] + ' | ' + row[1])
    for j, text in enumerate(re.findall(r'<div class="dz-try">.*?</button><span>(.*?)</span></div>', card, re.S), 1):
        unit('R%d.try%d' % (i, j), text)
    unit('R%d.note' % i, re.search(r'<div class="ref-note">(.*?)</div>\n</div>\s*$', card, re.S).group(1))
unit('mistakes.intro', re.search(r'<div class="ref-h">(.*?)</div>\s*<p>(.*?)</p>', _rules, re.S).group(0))
_cases = re.findall(r'<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake (\d+)</span><span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', _rules, re.S)
ok([int(c_[0]) for c_ in _cases] == list(range(1, 12)), 'rules tab: common mistakes 1 to 11')
for num_, name_, text_ in _cases:
    unit('M%s' % num_, name_ + ' | ' + text_)

St, G, Cq, X = B.STEPS, B.GAUNTLET, B.CHALLENGE, B.EXIT
for i, s_ in enumerate(St, 1):
    for key in ('name', 'rule', 'say', 'prob', 'sol', 'trap'):
        unit('S%d.%s' % (i, key), s_[key])
    unit('S%d.micro.q' % i, s_['micro']['q']); unit('S%d.micro.exp' % i, s_['micro']['exp'])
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
        for j, e_ in enumerate(it['extras'], 1):
            unit('H%d.x%d.q' % (i, j), e_['q']); unit('H%d.x%d.exp' % (i, j), e_['exp'])
for i, it in enumerate(X, 1):
    unit('X%d.q' % i, it['q']); unit('X%d.exp' % i, it['exp'])
    for o, opt in enumerate(it['opts']):
        unit('X%d.opt%d' % (i, o), opt)
for name_ in ('TAB2_INTRO', 'TAB3_TOOLBAR', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
    unit(name_, getattr(B, name_))

# =====================================================================================================
# Layer 2: a small reader for the math on the page (LaTeX to sympy), and the statement audit.
# =====================================================================================================
class Unreadable(Exception):
    pass

def _prep(s_):
    for old, new in (('\\left', ''), ('\\right', ''), ('{,}', ''), ('\\,', ' '), ('&nbsp;', ' '), ('\\cdot', '*'), ('\\div', '/'), ('\\times', '*'),
                     ('\\leq', ' <= '), ('\\geq', ' >= '), ('\\neq', ' != ')):
        s_ = s_.replace(old, new)
    while True:
        s2 = re.sub(r'\^\{([^{}]*)\}', r'^(\1)', s_)
        s2 = re.sub(r'\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}', r'((\1)/(\2))', s2)
        if s2 == s_:
            break
        s_ = s2
    if '\\' in s_ or '{' in s_ or '}' in s_:
        raise Unreadable(s_)
    return s_

_TOK = re.compile(r'\s*(?:(\d+\.\d+|\d+)|([A-Za-z])|(\^|[-+*/()|]))')
def _tokens(s_):
    out, pos = [], 0
    s_ = s_.rstrip()
    while pos < len(s_):
        mt = _TOK.match(s_, pos)
        if not mt:
            raise Unreadable(s_[pos:])
        out.append(('num', mt.group(1)) if mt.group(1) else ('let', mt.group(2)) if mt.group(2) else ('op', mt.group(3)))
        pos = mt.end()
    return out

class _Reader:
    """expr := term (+|- term)* ; term := unary ((*|/) unary | unary-without-sign)* ; unary := -unary | power ; power := atom (^ unary)?
    A bar opens an absolute value where a value is expected, and closes one after a value."""
    def __init__(self, toks):
        self.t, self.i, self.depth = toks, 0, 0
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
            kind, tx_ = self.peek()
            if (kind, tx_) == ('op', '*'):
                self.take(); v = v * self.unary()
            elif (kind, tx_) == ('op', '/'):
                self.take(); v = v / self.unary()
            elif kind in ('num', 'let') or (kind, tx_) == ('op', '(') or ((kind, tx_) == ('op', '|') and self.depth == 0):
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
        kind, tx_ = self.take()
        if kind == 'num':
            return R(tx_)
        if kind == 'let':
            return SYM[tx_]
        if (kind, tx_) == ('op', '('):
            saved, self.depth = self.depth, 0
            v = self.expr()
            if self.take() != ('op', ')'):
                raise Unreadable('missing )')
            self.depth = saved
            return v
        if (kind, tx_) == ('op', '|'):
            self.depth += 1
            v = self.expr()
            if self.take() != ('op', '|'):
                raise Unreadable('missing |')
            self.depth -= 1
            return Abs(v)
        raise Unreadable('unexpected %r' % (tx_,))

def read(tex):
    """One expression from the page, as sympy."""
    rd = _Reader(_tokens(_prep(tex)))
    v = rd.expr()
    if rd.i != len(rd.t):
        raise Unreadable('left over: %r' % (rd.t[rd.i:],))
    return v

MATH = re.compile(r'\$\$(.*?)\$\$|\$((?:\\.|[^$\\])+?)\$', re.S)
_REL = re.compile(r'(<=|>=|!=|<|>|=)')
_FALSE = re.compile(r'(?:, which is false| is false)')

class Statement:
    def __init__(self, piece, parts, false=False):
        self.piece, self.parts, self.false = piece, parts, false     # parts: a list of (sides, ops); more than one part is a union joined by "or"
        self.unreadable = None
        self.read = []
        try:
            for sides, ops in parts:
                self.read.append(([read(sd) for sd in sides], ops))
        except Unreadable as err:
            self.unreadable = str(err)
    def is_equation(self):
        return all(op == '=' for sides, ops in self.parts for op in ops)

def _split(piece):
    """A formula as (sides, ops), or None when it states nothing (no relation sign, or a side is missing as in "$x =$")."""
    try:
        flat = _prep(piece) if '\\text' not in piece else piece.replace('\\leq', ' <= ').replace('\\geq', ' >= ')
    except Unreadable:
        flat = piece.replace('\\leq', ' <= ').replace('\\geq', ' >= ').replace('\\neq', ' != ')
    bits = _REL.split(flat)
    sides, ops = [bt.strip() for bt in bits[0::2]], bits[1::2]
    if not ops or any(sd == '' for sd in sides):
        return None
    return sides, ops

def statements(text):
    """The equations and inequalities in a text. Two inequalities joined by " or " are one statement (a union)."""
    out, prev = [], None                       # prev: (match, statement) of the formula just before, when it was an inequality
    for mt in MATH.finditer(text):
        piece = mt.group(1) or mt.group(2)
        sp = _split(piece)
        if sp is None:
            prev = None
            continue
        false = bool(_FALSE.match(text[mt.end():mt.end() + 20]))
        st = Statement(piece, [sp], false)
        if prev is not None and text[prev[0].end():mt.start()] == ' or ' and not st.is_equation() and not prev[1].is_equation():
            joined = Statement(prev[1].piece + ' or ' + piece, prev[1].parts + [sp], false)
            out[-1] = joined
            prev = (mt, joined)
            continue
        out.append(st)
        prev = (mt, st)
    return out


# ---------------------------------------------------------------- what each question leads to, typed again here
# CASES[key]: the values a question leads to (one dict per case: two solutions are two cases).
# SETS[key]:  the solution sets of the one-variable inequalities (and of equations with no solution) in that unit.
# RELS[key]:  the inequalities in x and y, and the boundary equations, as (sign, left, right).
# BOX[key]:   intervals for two quantities; a chain "least <= expression <= greatest" is checked at the four corners.
# A key is a unit ('R1.A', 'S1.trap') or a question ('S1', 'S1.micro', 'KA1', 'P4', 'H1.x1'); a unit sees its own entry and its question's.
CASES, SETS, RELS, BOX = {}, {}, {}, {}
def ctx(keys, cases=None, sets=None, rels=None, box=None):
    for key in keys.split():
        if cases is not None: CASES.setdefault(key, []).extend(cases)
        if sets is not None: SETS.setdefault(key, []).extend(iv(s_) if isinstance(s_, str) else s_ for s_ in sets)
        if rels is not None: RELS.setdefault(key, []).extend(rels)
        if box is not None: BOX.setdefault(key, {}).update(box)

SYS4 = [('<=', y, -x + 5), ('>', y, 2*x - 4)]                       # the system of Rule 4
# --- rules tab
ctx('R1.row2', sets=['(-oo,7)']); ctx('R1.row3', sets=['[5,oo)']); ctx('R1.row4', sets=['(-4,oo)']); ctx('R1.row6', sets=['(-2,4]'])
ctx('R1.A', sets=['(6,oo)']); ctx('R1.B', sets=['(-oo,-6]'], cases=[{x: -7}]); ctx('R1.C', sets=['(5,oo)']); ctx('R1.D', sets=['(5,oo)', '(-oo,-6]'])
ctx('R2.row1', sets=['[12,oo)']); ctx('R2.row2', sets=['(-oo,30]']); ctx('R2.row3', sets=['(50,oo)']); ctx('R2.row4', sets=['(-oo,8)']); ctx('R2.row5', sets=['[3,9]'])
ctx('R2.A', sets=['(-oo,155/12]']); ctx('R2.B', sets=['[92,oo)']); ctx('R2.C', rels=[('<=', 4*x + 7*y, 60), ('>=', x + y, 10)]); ctx('R2.D', sets=['(180/7,oo)'])
ctx('R3.A', rels=[('>=', y, x / 2 - 1)]); ctx('R3.B', rels=[('<', y, -2*x + 4)]); ctx('R3.C', rels=[('>', 4*x - 3*y, 12)]); ctx('R3.D', rels=[('<=', 5*x - 2*y, 10)])
ctx('R4.A R4.B R4.C R4.dz1 R4.dz2 M6', rels=SYS4)
ctx('R4.D', rels=[('<=', x + y, 180), ('>=', 15*x + 9*y, 1800)])
ctx('R5.lead R5.A M7', cases=[{x: 13}, {x: 3}], sets=[FiniteSet(13, 3)])
ctx('R5.B', cases=[{x: 7}, {x: -8}]); ctx('R5.C M8', cases=[{x: 8}, {x: -12}]); ctx('R5.D M9', sets=['empty'])
ctx('R5.note', cases=[{x: 13, y: 5}, {x: 3, y: 5}], rels=[('=', y, Abs(x - 8))])
ctx('R6.row5', sets=['(-7,7)', '(-oo,-7)u(7,oo)']); ctx('R6.row6', sets=['empty', 'all'])
ctx('R6.A', sets=['[4,10]']); ctx('R6.B', sets=['(-oo,-7)u(2,oo)']); ctx('R6.C', sets=['[12,40]']); ctx('R6.D', sets=['(-10,2)']); ctx('R6.E', sets=['[15.5,16.5]'])
ctx('R6.note', sets=['[4,10]'], cases=[{y: 3}], rels=[('=', y, Abs(x - 7))])
ctx('R7.A', rels=[('<=', y, 3*x + 2), ('<=', y, -x + 10)], cases=[{x: 2, y: 8}])
ctx('R7.B', rels=[('>=', y, x**2 - 7), ('<=', y, -2*x + 1)], cases=[{x: -4}, {x: 2}])
ctx('R8.A R8.B M11', sets=['[4,12]', '[2,3]'], box={A_: (4, 12), B_: (2, 3)})
ctx('R8.C', sets=['[-3,5]', '[-2,4]'], box={x: (-3, 5), y: (-2, 4)})
# --- common mistakes (a set named as the mistake is typed here too)
ctx('M1', sets=['(-oo,-5)', '(-5,oo)'], cases=[{x: -6}]); ctx('M2', sets=['(-4,oo)']); ctx('M3', sets=['[15,oo)', '(-oo,15]']); ctx('M4', sets=['(-oo,12.9]'])
ctx('M5', rels=[('<', y, -2*x + 4)]); ctx('M10', sets=['(-oo,-7)u(7,oo)', 'empty'])
# --- worked steps
ctx('S1', sets=['[-5,oo)'], cases=[{x: -5}]); ctx('S1.trap', sets=['(-oo,-5]'], cases=[{x: 0}]); ctx('S1.micro', sets=['(-oo,-7)'], cases=[{c: -7}])
ctx('S2', sets=['(-oo,750/29]']); ctx('S2.micro', sets=['(-oo,12)'])
ctx('S3', rels=[('>', y, 3*x - 2), ('=', y, 3*x - 2)]); ctx('S3.trap', rels=[('>=', y, 3*x - 2)]); ctx('S3.micro', rels=[('<=', y, 3*x - 4)], cases=[{x: 4}], sets=['(-oo,8]'])
ctx('S4', rels=[('>=', y, 2*x - 5), ('<', y, -x + 7)], cases=[{x: 4}]); ctx('S4.micro', rels=[('>', y, x + 1)], sets=['(-oo,6]', '(3,oo)'], cases=[{x: 2}])
ctx('S5', cases=[{x: 12}, {x: -2}]); ctx('S5.micro', cases=[{x: 5}, {x: -9}])
ctx('S6', cases=[{c: 50, d: R('2.5')}], sets=['[47.5,52.5]']); ctx('S6.micro', sets=['(5,13)'], cases=[{c: 13}])
ctx('S7', rels=[('<=', y, -x**2 + 10), ('>=', y, x - 2)], cases=[{x: 3}, {x: -4}]); ctx('S7.micro', rels=[('<=', y, 3*x + 10), ('<=', y, -x + 2)], cases=[{x: -2, y: 4}])
ctx('S8', sets=['[9,21]', '[3,14]'], box={p: (9, 21), q: (3, 14)}); ctx('S8.micro', sets=['[2,7]', '[1,5]'])
# --- skill practice
ctx('KA1', sets=['(-oo,9)'], cases=[{c: 9}]); ctx('KA2', sets=['(-oo,-7]'], cases=[{c: -7}]); ctx('KA3', sets=['(-oo,-4)'], cases=[{c: -4}]); ctx('KA4', sets=['[-6,oo)'])
ctx('KA5', sets=['(7,oo)']); ctx('KA6', sets=['(-oo,7.6]']); ctx('KA7', sets=['[-3,4)'], cases=[{c: 4}])
ctx('KB1', sets=['[24,oo)']); ctx('KB2', sets=['(-oo,60]']); ctx('KB3', sets=['(-oo,50/3]']); ctx('KB4', sets=['(40/3,oo)']); ctx('KB5', sets=['(-oo,10]'])
ctx('KC1', rels=[('>', y, 3*x - 1)]); ctx('KC2', rels=[('<=', y, -4*x + 7)]); ctx('KC3', rels=[('<', y, 2*x + 1)], cases=[{x: 3}], sets=['(-oo,7)'])
ctx('KC4', rels=[('<=', y, x + 4), ('>=', y, -x)]); ctx('KC5', rels=[('<', y, x + 6), ('>', y, 3*x - 2)], cases=[{x: 4, y: 10}])
ctx('KC6', rels=[('<', 3*x - y, 6)]); ctx('KC7', rels=[('>=', y, x - 2)], sets=['(-oo,5)', '[1,oo)'], cases=[{x: 3}])
ctx('KD2', cases=[{x: 14}, {x: -8}]); ctx('KD3', cases=[{x: -7}, {x: -11}]); ctx('KD4', sets=['empty']); ctx('KD5', cases=[{x: 9}, {x: -6}]); ctx('KD6', cases=[{x: 5}, {x: -5}]); ctx('KD7', cases=[{c: 8}])
ctx('KE1', sets=['(-4,8)'], cases=[{c: -4}]); ctx('KE2', sets=['(-oo,-3]u[3,oo)']); ctx('KE3', sets=['[6,20]'], cases=[{d: 7}]); ctx('KE4', sets=['(-9,5)'], cases=[{c: -2}])
ctx('KE5', sets=['[-1,3]']); ctx('KE6', sets=['(-9,9)'], cases=[{c: 9}])
ctx('KF1', rels=[('<=', y, x + 8), ('<=', y, -2*x + 2)], cases=[{x: -2, y: 6}]); ctx('KF2', rels=[('>=', y, x**2 + 3)], sets=['(-oo,12]'], cases=[{y: 12}])
ctx('KF3 KF4', sets=['[3,10]', '[1,4]']); ctx('KF5', sets=['[2,6]', '[4,8]'])
# --- practice
ctx('P1', sets=['[6,oo)'], cases=[{x: 6}]); ctx('P2', sets=['(-oo,96/17]']); ctx('P3', cases=[{x: 21}, {x: -9}])
ctx('P4', rels=[('<', y, 3*x + 1), ('>=', y, -x + 1), ('=', y, -x + 1), ('=', y, 3*x + 1)])
ctx('P5', sets=['(-oo,6)'], cases=[{x: 5}, {x: 6}])
ctx('P6', rels=[('<=', y, x + 2), ('>', y, -2*x - 1), ('=', y, x + 2), ('=', y, -2*x - 1)])
ctx('P7', cases=[{x: 3}, {x: -11}]); ctx('P8', rels=[('>=', x + y, 30), ('<=', 6*x + 10*y, 240)]); ctx('P9', sets=['[93/7,oo)'])
ctx('P10', sets=['[-3,11]']); ctx('P10.trap', sets=['[-11,3]'])
ctx('P11', cases=[{k: 17}], sets=['(-oo,4]']); ctx('P11.trap', cases=[{k: -7}])
ctx('P12', rels=[('<=', y, 2*x + 15), ('<=', y, -3*x + 5)], cases=[{x: -2, y: 11}])
# --- challenge
ctx('H1', sets=['[-3,7/3)'], cases=[{x: -3}, {x: 3}]); ctx('H1.x1', sets=['[-1,3.5)']); ctx('H1.x2 H1.x3', sets=['(1,4]'])
ctx('H2', cases=[{x: 1}, {x: -7}]); ctx('H2.x1', cases=[{x: 3}, {x: -1}]); ctx('H2.x2', cases=[{x: 9}, {x: 3}]); ctx('H2.x3', cases=[{x: -6}, {x: 2}])
ctx('H3', rels=[('<=', y, -x + 8), ('>=', y, x / 3), ('=', y, -x + 8), ('=', y, x / 3)], sets=['[0,oo)'], cases=[{x: 6, y: 2}, {x: 0}])
ctx('H4', sets=['[36,oo)']); ctx('H5', sets=['(-0.5,7.5)'], cases=[{x: 7}, {x: 8}])
ctx('H6', rels=[('>=', y, x**2 - 6*x + 4), ('<=', y, x - 2)], cases=[{x: 1}, {x: 6}, {x: 3, y: -5}, {x: 3, y: 1}])
ctx('H7', sets=['[1,4]', '[6,9]'], box={x: (1, 4), y: (6, 9)}, cases=[{x: 4, y: 6}])
# --- exit
ctx('X1', sets=['(3,oo)']); ctx('X2', rels=[('>', y, x - 3), ('<=', y, -2*x + 6), ('=', y, x - 3)]); ctx('X3', cases=[{x: 7}, {x: -11}])

# Lines that state a rule with general letters, so there is nothing to compute: listed word for word. A line that is
# not on this list and cannot be tested fails the audit, and so does a line on this list that the page no longer has.
GENERAL = {
    'R5.row3': ['|A| = k', 'A = k', 'A = -k'],
    'R5.row5': ['|ax + b| = k', 'a \\neq 0', 'k > 0', 'k = 0', 'k < 0'],
    'R6.lead': ['|x - c| < r', '|x - c| > r'],
    'R6.row1': ['|A| < k', '-k < A < k'],
    'R6.row2': ['|A| > k', 'A < -k or A > k'],
    'R6.row4': ['|x - \\text{midpoint}| \\leq \\text{distance}'],
    'R8.row1': ['a \\leq A \\leq b', 'c \\leq B \\leq d'],
    'R8.row2': ['a + c \\leq A + B \\leq b + d'],
    'R8.row3': ['a - d \\leq A - B \\leq b - c'],
    'R8.row4': ['ac \\leq AB \\leq bd'],
    'R8.row5': ['\\dfrac{a}{d} \\leq \\dfrac{A}{B} \\leq \\dfrac{b}{c}'],
    'S5.rule': ['|A| = k', 'A = k', 'A = -k'],
    'S6.rule': ['|x - \\text{midpoint}| \\leq \\text{distance}'],
}

def keys_for(uid):
    out, parts = [uid], uid.split('.')
    if uid[0] in 'SKPHX' and len(parts) >= 2:
        sub = parts[1] == 'micro' or re.fullmatch(r'x\d+', parts[1]) is not None
        if sub and len(parts) > 2:
            out.append(parts[0] + '.' + parts[1])                       # S1.micro.q -> S1.micro ; H1.x1.exp -> H1.x1
        if not sub:
            out.append(parts[0])                                        # S1.sol -> S1 ; KA1.exp -> KA1
    return out

def _lookup(table, uid, empty):
    out = empty() if callable(empty) else empty
    for key in keys_for(uid):
        if key in table:
            if isinstance(out, dict): out.update(table[key])
            else: out = out + table[key]
    return out

RELF = {'<': Lt, '<=': Le, '>': Gt, '>=': Ge, '=': Eq, '!=': Ne}
_solcache = {}
def solution_set(parts, var):
    """The real numbers that satisfy a chain (each link) or, for several parts, any one of the chains."""
    key = (str(parts), str(var))
    if key not in _solcache:
        total = S.EmptySet
        for sides, ops in parts:
            st = S.Reals
            for i, op in enumerate(ops):
                rel = RELF[op](sides[i], sides[i + 1])
                st = st.intersect(S.Reals if rel == True else S.EmptySet if rel == False else solveset(rel, var, S.Reals))
            total = Union(total, st)
        _solcache[key] = total
    return _solcache[key]

def norm(op, lhs, rhs):
    """An inequality as (g, kind): g < 0 (kind 'lt'), g <= 0 ('le') or g = 0 ('eq')."""
    if op in ('<', '<='): return expand(lhs - rhs), 'lt' if op == '<' else 'le'
    if op in ('>', '>='): return expand(rhs - lhs), 'lt' if op == '>' else 'le'
    return expand(lhs - rhs), 'eq'

def equivalent(r1, r2):
    """Two relations in x and y say the same thing: same kind, and one expression is a positive multiple of the other (any non-zero multiple for an equation)."""
    (g1, k1), (g2, k2) = norm(*r1), norm(*r2)
    if k1 != k2 or g2 == 0:
        return False
    ratio = simplify(g1 / g2)
    return bool(ratio.is_number and ratio.is_real and (ratio != 0 if k1 == 'eq' else ratio > 0))

def _truth(v):
    return v == True

def _holds_once(parts, is_eq, uid):
    """One reading of a statement (after any substitution): is it right for this unit?"""
    free = set()
    for sides, ops in parts:
        for sd in sides:
            free |= sd.free_symbols
    if not free:
        return any(all(_truth(RELF[op](sides[i], sides[i + 1])) for i, op in enumerate(ops)) for sides, ops in parts)
    if is_eq:
        if all(same(sides[i], sides[i + 1]) for sides, ops in parts for i in range(len(ops))):
            return True                                                             # an identity
    if len(free) == 1:
        sol = solution_set(parts, next(iter(free)))
        if any(same_set(sol, st) for st in _lookup(SETS, uid, list)):
            return True
        return False
    rels = _lookup(RELS, uid, list)
    if len(parts) == 1 and len(parts[0][1]) == 1:
        sides, ops = parts[0]
        if any(equivalent((ops[0], sides[0], sides[1]), r_) for r_ in rels):
            return True
    box = _lookup(BOX, uid, dict)
    if box and len(parts) == 1 and len(parts[0][1]) == 2 and parts[0][1] == ['<=', '<='] and free <= set(box):
        lo, mid, hi = parts[0][0]
        if not lo.free_symbols and not hi.free_symbols:
            names = sorted(mid.free_symbols, key=str)
            corners = [mid.subs(dict(zip(names, pick)), simultaneous=True) for pick in
                       ([(u_, v_) for u_ in box[names[0]] for v_ in box[names[1]]] if len(names) == 2 else [(u_,) for u_ in box[names[0]]])]
            return min(corners) == lo and max(corners) == hi
    return False

def holds(st, uid):
    cases = _lookup(CASES, uid, list)
    readings = [st.read] + [[([sd.subs(case, simultaneous=True) for sd in sides], ops) for sides, ops in st.read] for case in cases]
    if st.false:
        free = set().union(*[sd.free_symbols for sides, ops in st.read for sd in sides])
        return not free and not _holds_once(st.read, st.is_equation(), uid)
    if st.is_equation():
        # an equation in one letter, in a question that leads to values of that letter: each of its solutions must be one of those values,
        # so "(x + 5)(x - 2) = 0" does not pass because 2 happens to be one of them
        free = set().union(*[sd.free_symbols for sides, ops in st.read for sd in sides])
        if len(free) == 1 and not all(same(sides[i], sides[i + 1]) for sides, ops in st.read for i in range(len(ops))):
            var = next(iter(free))
            values = [case[var] for case in cases if var in case]
            sol = solution_set(st.read, var)
            if values and sol.is_FiniteSet and not all(any(same(s_, v_) for v_ in values) for s_ in sol):
                return False
    if not st.is_equation():
        # a value from CASES may fill in a constant of an inequality (the c of "x < c"), but it may not replace the variable itself
        readings = [rd for rd in readings if rd is st.read or set().union(*[sd.free_symbols for sides, ops in rd for sd in sides])]
    return any(_holds_once(rd, st.is_equation(), uid) for rd in readings)

def audit():
    """Every statement on the page (outside the answer choices, which layer 1 tests one by one) is right, or is on the GENERAL list."""
    n_statements, used = 0, {key: set() for key in GENERAL}
    for uid, text in UNITS.items():
        if re.search(r'\.opt\d$', uid):
            continue
        for st in statements(text):
            n_statements += 1
            if st.piece in GENERAL.get(uid, ()):
                used[uid].add(st.piece)
                continue
            ok(st.unreadable is None, '%s: cannot read "%s" (%s)' % (uid, st.piece, st.unreadable))
            ok(holds(st, uid), '%s: the statement "%s" %s' % (uid, st.piece, 'should be false, as the text says' if st.false else 'is not right for this question'))
    for key, pieces in GENERAL.items():
        ok(used[key] == set(pieces), 'GENERAL list for %s matches the page (unused: %s)' % (key, sorted(set(pieces) - used[key])))
    for table, label in ((CASES, 'CASES'), (SETS, 'SETS'), (RELS, 'RELS'), (BOX, 'BOX')):
        for key in table:
            ok(any(key in keys_for(uid) for uid in UNITS), '%s has an entry for %s, which is not on the page' % (label, key))
    return n_statements


# =====================================================================================================
# Layer 1: the answers, recomputed from each question as typed here
# =====================================================================================================
T = UNITS
def solve1(*rels):
    """The solution set of one or more conditions on one variable (all have to hold)."""
    st = S.Reals
    for rel in rels:
        (var,) = rel.free_symbols
        st = st.intersect(solveset(rel, var, S.Reals))
    return st

def at(rel, xv, yv):
    """A relation in x and y tested at a point: the statement as the page prints it, and whether it is true."""
    op, lhs, rhs = rel
    L, Rr = (Integer(0) + lhs).subs({x: xv, y: yv}), (Integer(0) + rhs).subs({x: xv, y: yv})
    return '$%s %s %s$' % (tx(L), OPS[op], tx(Rr)), bool(TRUE[op](L, Rr))

def solution(point, rels):
    return all(at(rel, *point)[1] for rel in rels)

def pt(xv, yv):
    return '$(%s, %s)$' % (tx(xv), tx(yv))

def cross(e1, e2):
    """Where y = e1 and y = e2 meet: a list of (x, y)."""
    return sorted((xv, e1.subs(x, xv)) for xv in solve(Eq(e1, e2), x))

def ints(st):
    return integers_in(st)

def mc_sets(item, sets, true, strings, what, key='opts'):
    mc_test(item, [same_set(st, true) for st in sets], strings, what, key)

def mc_points(item, points, rels, strings, what, key='opts'):
    mc_test(item, [solution(pnt, rels) for pnt in points], strings, what, key)
    ok(strings == [pt(*pnt) for pnt in points], what + ': the choices are the points tested here')

# ---------------------------------------------------------------- the rules tab
v = 5 - 2*(-7)
says(T['R1.B'], 'Check with $x = -7$: $5 + %d = %d$, and $%d \\geq 17$' % (-2 * -7, v, v), 'Rule 1 B, the check')
ok(v >= 17 and Integer(-7) in solve1(5 - 2*x >= 17), 'Rule 1 B: -7 is in the answer')
says(T['R1.D'], 'the least integer that satisfies $x > 5$ is $%d$, because $5$ is not included' % ints(iv('(5,oo)'))[0], 'Rule 1 D, least integer')
says(T['R1.D'], 'The greatest integer that satisfies $x \\leq -6$ is $%d$, because the endpoint is included' % ints(iv('(-oo,-6]'))[-1], 'Rule 1 D, greatest integer')
says(T['R1.row5'], '$2 < 5$, but $-2 > -5$', 'Rule 1, why the sign reverses')

fee, each, budget = 45, 12, 200
says(T['R2.A'], 'a $\\$%d$ setup fee plus $\\$%d$ for each shirt. With a budget of $\\$%d$' % (fee, each, budget), 'Rule 2 A, the story')
quo = F(budget - fee, each)
says(T['R2.A'], 'so $%dn \\leq %d$. Since $%d \\div %d$ is about $%.1f$, the greatest whole number of shirts is $%d$' % (each, budget - fee, budget - fee, each, float(quo), math.floor(quo)), 'Rule 2 A, the count')
ok(each * math.floor(quo) + fee <= budget < each * (math.floor(quo) + 1) + fee, 'Rule 2 A: 12 shirts fit the budget and 13 do not')
scores, target = [82, 75, 91], 85
says(T['R2.B'], 'test scores of $%d$, $%d$ and $%d$ and wants a mean of at least $%d$ on four tests' % (scores[0], scores[1], scores[2], target), 'Rule 2 B, the story')
says(T['R2.B'], 'Multiply by $4$: $%d + s \\geq %d$, so $s \\geq %d$' % (sum(scores), 4 * target, 4 * target - sum(scores)), 'Rule 2 B, the steps')
says(T['R2.C'], 'Notebooks cost $\\$4$ and binders cost $\\$7$. Spending no more than $\\$60$', 'Rule 2 C, the prices')
says(T['R2.C'], 'Buying at least $10$ items means $x + y \\geq 10$', 'Rule 2 C, the count')
goal, per = 900, 35
says(T['R2.D'], 'more than $\\$%d$ and earns $\\$%d$ for each car it washes: $%dc > %d$' % (goal, per, per, goal), 'Rule 2 D, the story')
least = math.floor(F(goal, per)) + 1
says(T['R2.D'], 'Since $%d \\div %d$ is about $%.1f$, the least whole number of cars is $%d$' % (goal, per, goal / per, least), 'Rule 2 D, the count')
ok(per * least > goal >= per * (least - 1), 'Rule 2 D: 26 cars pass the goal and 25 do not')
says(T['R2.row1'], '“at least $12$ hours” is $h \\geq 12$', 'Rule 2, at least'); says(T['R2.row2'], '“no more than $30$ pounds” is $w \\leq 30$', 'Rule 2, no more than')
says(T['R2.row3'], '“more than $50$ points” is $p > 50$', 'Rule 2, more than'); says(T['R2.row4'], '“fewer than $8$ errors” is $e < 8$', 'Rule 2, fewer than')
says(T['R2.row5'], '“between $3$ and $9$, inclusive” is $3 \\leq x \\leq 9$', 'Rule 2, between')

r3a = ('>=', y, x / 2 - 1)
says(T['R3.A'], 'a solid line with slope $\\dfrac{1}{2}$ and $y$-intercept $-1$, shaded above', 'Rule 3 A, the line')
c_, tr = at(r3a, 0, 0); ok(tr, 'Rule 3 A: the origin is a solution'); says(T['R3.A'], 'Test $(0, 0)$: %s is true' % c_, 'Rule 3 A, the test')
r3b = ('<', y, -2*x + 4)
ok((-2*x + 4).subs(x, 1) == 2, 'Rule 3 B: (1, 2) is on the boundary')
c_, tr = at(r3b, 1, 2); ok(not tr, 'Rule 3 B: (1, 2) is not a solution'); says(T['R3.B'], 'The point $(1, 2)$ is on the line. It gives %s, which is false' % c_, 'Rule 3 B, the test')
r3c = ('>', 4*x - 3*y, 12)
c_, tr = at(r3c, 3, -1); ok(tr and c_ == '$15 > 12$', 'Rule 3 C: (3, -1) gives 15 > 12'); says(T['R3.C'], 'Is $(3, -1)$ a solution of $4x - 3y > 12$? Substitute: $4(3) - 3(-1) = 15$, and %s is true' % c_, 'Rule 3 C, first point')
c_, tr = at(r3c, 3, 0); ok(not tr, 'Rule 3 C: (3, 0) is not a solution'); says(T['R3.C'], 'The point $(3, 0)$ gives %s, which is false' % c_, 'Rule 3 C, second point')
says(T['R3.D'], 'Divide by $-2$ and reverse the sign: $y \\geq \\dfrac{5}{2}x - 5$. The region is above the line', 'Rule 3 D')

c1, t1 = at(SYS4[0], 1, 2); c2, t2 = at(SYS4[1], 1, 2)
ok(t1 and t2, 'Rule 4 A: (1, 2) is a solution'); says(T['R4.A'], 'For $(1, 2)$: %s is true and %s is true' % (c1, c2), 'Rule 4 A, the test')
c1, t1 = at(SYS4[0], 4, -1); c2, t2 = at(SYS4[1], 4, -1)
ok(t1 and not t2, 'Rule 4 B: (4, -1) fails the second inequality only'); says(T['R4.B'], 'For $(4, -1)$ in the same system: %s is true, but %s is false' % (c1, c2), 'Rule 4 B, the test')
(corner,) = cross(-x + 5, 2*x - 4)
c1, t1 = at(SYS4[0], *corner); c2, t2 = at(SYS4[1], *corner)
ok(t1 and not t2, 'Rule 4 C: the corner fails the dashed inequality'); says(T['R4.C'], 'The boundary lines cross at %s. There, %s is true, but %s is false' % (pt(*corner), c1, c2), 'Rule 4 C, the corner')
says(T['R4.D'], 'A theater has $180$ seats. Adult tickets cost $\\$15$, student tickets cost $\\$9$, and the theater wants at least $\\$1{,}800$ in sales', 'Rule 4 D, the story')
says(T['R4.try1'], 'such as $(1, 2)$', 'Rule 4, the point to type'); ok(solution((1, 2), SYS4), 'Rule 4: the point to type is a solution')

def roots(expr):
    return sorted(solveset(expr, x, S.Reals))
ok(roots(Abs(x - 8) - 5) == [3, 13], 'Rule 5 A: the solutions are 3 and 13')
says(T['R5.lead'], 'The equation $|x - 8| = 5$ says that $x$ is $5$ units from $8$. Two numbers fit, one on each side of $8$', 'Rule 5, the lead')
says(T['R5.A'], 'Then $x = 13$ or $x = 3$. The number line shows both, each $5$ units from $8$', 'Rule 5 A')
r5b = roots(Abs(2*x + 1) - 15); ok(r5b == [-8, 7], 'Rule 5 B: the solutions are -8 and 7')
says(T['R5.B'], 'The sum of the solutions is $%d$' % sum(r5b), 'Rule 5 B, the sum')
ok(roots(3 * Abs(x + 2) - 4 - 26) == [-12, 8], 'Rule 5 C: the solutions are -12 and 8')
says(T['R5.C'], 'add $4$ and divide by $3$ to get $|x + 2| = %d$' % ((26 + 4) // 3), 'Rule 5 C, isolating'); says(T['R5.C'], 'so $x = 8$ or $x = -12$', 'Rule 5 C, the solutions')
ok(solveset(Abs(x + 6) + 10 - 7, x, S.Reals) == S.EmptySet, 'Rule 5 D: no solution')
says(T['R5.D'], 'subtract $10$ to get $|x + 6| = %d$. A distance cannot be negative, so the equation has no solution' % (7 - 10), 'Rule 5 D')
says(T['R5.row2'], 'Read $|x + 3|$ as $|x - (-3)|$, the distance from $x$ to $-3$', 'Rule 5, reading a sum as a distance')
says(T['R5.row5'], 'two solutions when $k > 0$, one when $k = 0$, none when $k < 0$', 'Rule 5, how many solutions')
says(T['R5.note'], 'is a V with its lowest point at $(8, 0)$', 'Rule 5 note, the vertex'); ok(Abs(x - 8).subs(x, 8) == 0, 'Rule 5 note: the V touches the axis at 8')

says(T['R6.A'], 'then add $7$ to all three parts: $4 \\leq x \\leq 10$', 'Rule 6 A')
ok(solve1(Abs(x - 7) <= 3) == iv('[4,10]'), 'Rule 6 A: the interval')
ok(same_set(solve1(Abs(2*x + 5) > 9), iv('(-oo,-7)u(2,oo)')), 'Rule 6 B: the two rays')
for uid, lo, hi, strict in (('R6.C', 12, 40, False), ('R6.D', -10, 2, True)):
    mid, dist = F(lo + hi, 2), F(hi - lo, 2)
    says(T[uid], 'The midpoint is $\\dfrac{%d + %d}{2} = %d$' % (lo, hi, mid), 'Rule 6 %s, the midpoint' % uid[-1])
    ok(same_set(solve1(Abs(x - mid) < dist) if strict else solve1(Abs(x - mid) <= dist), Interval(lo, hi, strict, strict)), 'Rule 6 %s: the absolute value form gives the interval back' % uid[-1])
says(T['R6.C'], 'the distance from the midpoint to each endpoint is $40 - 26 = 14$. So the interval is $|x - 26| \\leq 14$', 'Rule 6 C, the result')
says(T['R6.D'], 'and the distance is $2 - (-4) = 6$. So the interval is $|x - (-4)| < 6$, which is $|x + 4| < 6$', 'Rule 6 D, the result')
says(T['R6.E'], 'to within $0.5$ ounces of $16$ ounces', 'Rule 6 E, the story'); ok(solve1(Abs(w - 16) <= R('0.5')) == iv('[15.5,16.5]'), 'Rule 6 E: the interval')
says(T['R6.row6'], '$|A| < -2$ has no solution, and $|A| > -2$ is true for every value of $A$', 'Rule 6, a negative number on the right')
says(T['R6.note'], 'graph $y = |x - 7|$ and $y = 3$', 'Rule 6 note')

(corner,) = cross(3*x + 2, -x + 10)
ok(corner == (2, 8), 'Rule 7 A: the corner is (2, 8)')
says(T['R7.A'], 'gives $4x = 8$, so $x = %d$ and $y = %d$. The greatest possible value of $b$ is $%d$' % (corner[0], corner[1], corner[1]), 'Rule 7 A')
pts = cross(x**2 - 7, -2*x + 1)
ok(pts == [(-4, 9), (2, -3)], 'Rule 7 B: the crossing points')
says(T['R7.B'], 'The crossing points are %s and %s, so the greatest possible value of $b$ is $%d$' % (pt(*pts[0]), pt(*pts[1]), max(p_[1] for p_ in pts)), 'Rule 7 B')
vx = solve((x**2 - 7).diff(x), x)[0]; vy = (x**2 - 7).subs(x, vx)
ok((vx, vy) == (0, -7) and pts[0][0] <= vx <= pts[1][0] and vy <= -2 * vx + 1, 'Rule 7 C: the vertex (0, -7) is in the region')
says(T['R7.C'], 'The vertex of the parabola is %s, and it is in the region because $-7 \\leq -2(0) + 1$. So the least possible value of $b$ is $%d$' % (pt(vx, vy), vy), 'Rule 7 C')
says(T['R7.note'], 'Moves 2 and 3 of', 'Rule 7 note, Desmos 1 moves'); says(T['R7.note'], 'and Move 6 of', 'Rule 7 note, Desmos 2 move')
says(T['R3.note'], 'Move 7 of', 'Rule 3 note, the move'); says(T['R5.note'], 'Move 3 of', 'Rule 5 note, the move')

A1, A2, B1, B2 = 4, 12, 2, 3
says(T['R8.A'], 'For $%d \\leq A \\leq %d$ and $%d \\leq B \\leq %d$' % (A1, A2, B1, B2), 'Rule 8 A, the intervals')
says(T['R8.A'], 'the sum satisfies $%d \\leq A + B \\leq %d$, and the difference satisfies $%d \\leq A - B \\leq %d$' % (A1 + B1, A2 + B2, A1 - B2, A2 - B1), 'Rule 8 A, the ranges')
says(T['R8.A'], 'The least difference is $%d - %d$, and the greatest is $%d - %d$' % (A1, B2, A2, B1), 'Rule 8 A, the pairs')
says(T['R8.B'], '$%d \\leq AB \\leq %d$ and $%s \\leq \\dfrac{A}{B} \\leq %s$' % (A1 * B1, A2 * B2, tx(F(A1, B2)), tx(F(A2, B1))), 'Rule 8 B, the ranges')
says(T['R8.B'], 'The greatest quotient is $%d \\div %d$, and the least is $%d \\div %d$' % (A2, B1, A1, B2), 'Rule 8 B, the pairs')
prods = [-3 * -2, -3 * 4, 5 * -2, 5 * 4]
says(T['R8.C'], 'the four endpoint products are $%d$, $%d$, $%d$ and $%d$. So $%d \\leq xy \\leq %d$' % (prods[0], prods[1], prods[2], prods[3], min(prods), max(prods)), 'Rule 8 C')

# ---------------------------------------------------------------- common mistakes
says(T['M1'], '$-4x > 20$ gives $x < -5$, not $x > -5$. Test a value: $x = -6$ gives $%d > 20$, which is true, and $-6$ is less than $-5$' % (-4 * -6), 'mistake 1')
ok(solve1(-4*x > 20) == iv('(-oo,-5)'), 'mistake 1: the right answer is x < -5')
says(T['M2'], '$3x > -12$ gives $x > -4$', 'mistake 2'); says(T['M2'], 'Here you divide by $3$', 'mistake 2, the divisor'); ok(solve1(3*x > -12) == iv('(-4,oo)'), 'mistake 2: the answer')
says(T['M3'], '“At least $15$” means $15$ or more: $x \\geq 15$. “At most $15$” means $15$ or less: $x \\leq 15$', 'mistake 3')
says(T['M4'], 'If $n \\leq 12.9$ and $n$ counts whole items, the greatest value is $%d$. Rounding up to $%d$ would go over the limit' % (math.floor(12.9), math.floor(12.9) + 1), 'mistake 4')
c_, tr = at(r3b, 1, 2); says(T['M5'], 'For $y < -2x + 4$, the point $(1, 2)$ gives %s, which is false' % c_, 'mistake 5')
ok(at(SYS4[0], 4, -1)[1] and not at(SYS4[1], 4, -1)[1], 'mistake 6: (4, -1) satisfies the first inequality and not the second')
says(T['M6'], 'the point $(4, -1)$ satisfies the first inequality but not the second', 'mistake 6')
says(T['M7'], '$|x - 8| = 5$ has two solutions, $13$ and $3$', 'mistake 7')
says(T['M8'], 'Add $4$ and divide by $3$ first. The two cases come from $|x + 2| = 10$', 'mistake 8')
says(T['M9'], '$|x + 6| = -3$ has no solution', 'mistake 9')
says(T['M10'], '$|x| > 7$ means $x < -7$ or $x > 7$. No number is both less than $-7$ and greater than $7$', 'mistake 10')
says(T['M11'], 'the least value of $A - B$ is $%d - %d = %d$, not $%d - %d = %d$' % (A1, B2, A1 - B2, A1, B1, A1 - B1), 'mistake 11')

# ---------------------------------------------------------------- worked steps and their quick checks
s1 = solve1(7 - 3*(x + 2) <= 16)
ok(s1 == iv('[-5,oo)'), 'step 1: the solution is x >= -5')
says(St[0]['sol'], '<strong>Answer:</strong> the least value is $%d$. The endpoint is included' % s1.inf, 'step 1, the answer')
says(St[0]['sol'], '$x = -5$ gives $7 - 3(-3) = %d$, and $16 \\leq 16$ is true' % (7 - 3 * (-5 + 2)), 'step 1, the check')
says(St[0]['trap'], '$x = 0$ gives $%d \\leq 16$, which is true, so $0$ has to be part of the answer' % (7 - 3 * (0 + 2)), 'step 1, the common mistake')
ok(Integer(0) in s1, 'step 1: 0 is in the answer')
m1 = solve1(-5*x + 4 > 39); ok(m1 == iv('(-oo,-7)'), 'step 1 quick check: x < -7'); only(St[0]['micro'], m1.sup, 'step 1 quick check')
says(St[0]['micro']['exp'], 'Subtract $4$: $-5x > %d$' % (39 - 4), 'step 1 quick check, the first step')

fee, each, limit = 35, F('14.5'), 410
says(St[1]['prob'], 'a delivery fee of $\\$35$ plus $\\$14.50$ for each meal. A club can spend at most $\\$410$', 'step 2, the story')
meals = math.floor((limit - fee) / each)
says(St[1]['sol'], '$14.5m \\leq %d$. Since $%d \\div 14.5$ is about $%.1f$, $m$ can be at most $%d$' % (limit - fee, limit - fee, float((limit - fee) / each), meals), 'step 2, the solving')
says(St[1]['sol'], '<strong>Answer:</strong> $%d$ meals' % meals, 'step 2, the answer')
says(St[1]['sol'], '$%d$ meals cost $14.5(%d) + 35 = %.2f$ dollars, which is within the limit. $%d$ meals cost $%d$ dollars, which is over it' % (meals, meals, float(each * meals + fee), meals + 1, each * (meals + 1) + fee), 'step 2, the check')
ok(each * meals + fee <= limit < each * (meals + 1) + fee, 'step 2: 25 meals fit and 26 do not')
says(St[1]['trap'], 'Rounding $%.1f$ to $%d$. The club cannot go over $\\$%d$' % (float((limit - fee) / each), meals + 1, limit), 'step 2, the common mistake')
price, cap = 8, 96
says(St[1]['micro']['q'], 'Tickets cost $\\$%d$ each. A group wants to spend less than $\\$%d$' % (price, cap), 'step 2 quick check, the story')
tk = ints(solve1(price * t < cap).intersect(iv('[0,oo)')))[-1]
only(St[1]['micro'], tk, 'step 2 quick check'); ok(tk == 11, 'step 2 quick check: 11 tickets')
says(St[1]['micro']['exp'], '$8t < 96$ gives $t < %d$. Twelve tickets would cost $\\$%d$, which is not less than $\\$96$. So the greatest number is $%d$' % (cap // price, price * 12, tk), 'step 2 quick check, the explanation')

p1_, p2_ = (0, -2), (1, 1)
slope = F(p2_[1] - p1_[1], p2_[0] - p1_[0])
says(St[2]['prob'], 'passes through %s and %s' % (pt(*p1_), pt(*p2_)), 'step 3, the two points')
says(St[2]['sol'], '$\\dfrac{1 - (-2)}{1 - 0} = %d$' % slope, 'step 3, the slope')
says(St[2]['sol'], 'The $y$-intercept is $%d$, so the boundary is $y = %dx - %d$' % (p1_[1], slope, -p1_[1]), 'step 3, the line')
says(St[2]['sol'], 'so the inequality is $y > 3x - 2$', 'step 3, the answer')
c_, tr = at(('>', y, 3*x - 2), 0, 0); ok(tr, 'step 3: the origin is in the region'); says(St[2]['sol'], '$(0, 0)$ is in the shaded region, and %s is true' % c_, 'step 3, the check')
says(St[2]['trap'], 'Writing $y \\geq 3x - 2$', 'step 3, the common mistake')
m3 = solve1(b <= 3 * 4 - 4); only(St[2]['micro'], m3.sup, 'step 3 quick check'); ok(m3.sup == 8, 'step 3 quick check: 8')
says(St[2]['micro']['q'], 'The point $(4, b)$ is a solution of $y \\leq 3x - 4$', 'step 3 quick check, the question')

sys_ = [('>=', y, 2*x - 5), ('<', y, -x + 7)]
says(St[3]['prob'], 'Which of the points $(1, 2)$, $(4, 3)$ and $(3, -2)$ are solutions', 'step 4, the points')
c1, t1 = at(sys_[0], 1, 2); c2, t2 = at(sys_[1], 1, 2); ok(t1 and t2, 'step 4: (1, 2) is a solution')
says(St[3]['sol'], '<strong>The point $(1, 2)$.</strong> %s is true, and %s is true. It is a solution' % (c1, c2), 'step 4, first point')
c1, t1 = at(sys_[0], 4, 3); c2, t2 = at(sys_[1], 4, 3); ok(t1 and not t2, 'step 4: (4, 3) fails the second inequality')
says(St[3]['sol'], '<strong>The point $(4, 3)$.</strong> %s is true, but %s is false. It is not a solution' % (c1, c2), 'step 4, second point')
c1, t1 = at(sys_[0], 3, -2); ok(not t1, 'step 4: (3, -2) fails the first inequality')
says(St[3]['sol'], '<strong>The point $(3, -2)$.</strong> %s is false. It is not a solution' % c1, 'step 4, third point')
says(St[3]['sol'], '<strong>Answer:</strong> only $(1, 2)$', 'step 4, the answer')
(corner,) = cross(2*x - 5, -x + 7)
says(St[3]['sol'], 'the boundary lines cross where $2x - 5 = -x + 7$, at %s. One boundary is dashed, so that corner is left out' % pt(*corner), 'step 4, the check')
says(St[3]['trap'], 'Counting $(4, 3)$', 'step 4, the common mistake'); ok(corner == (4, 3), 'step 4: the corner is (4, 3)')
m4 = ints(solve1(b > 2 + 1, b <= 6))
only(St[3]['micro'], len(m4), 'step 4 quick check'); ok(m4 == [4, 5, 6], 'step 4 quick check: 4, 5 and 6')
says(St[3]['micro']['exp'], 'With $x = 2$: $b > 3$ and $b \\leq 6$. The integers are $4$, $5$ and $6$, so there are $3$ values', 'step 4 quick check, the explanation')
says(St[3]['micro']['q'], 'In the system $y > x + 1$ and $y \\leq 6$, the point $(2, b)$ is a solution', 'step 4 quick check, the question')

s5 = roots(2 * Abs(x - 5) - 3 - 11); ok(s5 == [-2, 12], 'step 5: the solutions are -2 and 12')
says(St[4]['sol'], 'Add $3$: $2|x - 5| = %d$. Divide by $2$: $|x - 5| = %d$' % (11 + 3, (11 + 3) // 2), 'step 5, isolating')
says(St[4]['sol'], '<strong>Answer:</strong> $12 + (-2) = %d$' % sum(s5), 'step 5, the answer')
says(St[4]['trap'], 'Stopping after $x = 12$', 'step 5, the common mistake')
m5 = roots(Abs(3*x + 6) - 21); ok(m5 == [-9, 5], 'step 5 quick check: the solutions'); only(St[4]['micro'], [r_ for r_ in m5 if r_ > 0][0], 'step 5 quick check')
says(St[4]['micro']['exp'], 'gives $x = -9$, which is negative', 'step 5 quick check, the other case')

lo, hi = F('47.5'), F('52.5')
says(St[5]['prob'], 'is from $47.5$ to $52.5$, inclusive', 'step 6, the interval')
mid, dist = (lo + hi) / 2, (hi - lo) / 2
says(St[5]['sol'], '<strong>Answer:</strong> $c = %d$ and $d = %s$, so the inequality is $|x - %d| \\leq %s$' % (mid, tx(dist), mid, tx(dist)), 'step 6, the answer')
ok(solve1(Abs(x - R(mid)) <= R(dist)) == iv('[47.5,52.5]'), 'step 6: the inequality gives the interval back')
says(St[5]['trap'], 'Using the width of the interval, $%d$, as the distance' % (hi - lo), 'step 6, the common mistake')
m6 = solve1(Abs(x - 9) < 4); ok(m6 == iv('(5,13)'), 'step 6 quick check: 5 < x < 13'); only(St[5]['micro'], m6.sup, 'step 6 quick check')
says(St[5]['micro']['q'], 'are $5 < x < c$', 'step 6 quick check, the lower end'); says(St[5]['micro']['exp'], 'Add $9$ to all three parts: $5 < x < 13$', 'step 6 quick check, the explanation')

par, lin = -x**2 + 10, x - 2
pts = cross(par, lin); ok(pts == [(-4, -6), (3, 1)], 'step 7: the crossing points')
says(St[6]['sol'], 'The points are %s and %s' % (pt(*pts[0]), pt(*pts[1])), 'step 7, the crossing points')
vx = solve(par.diff(x), x)[0]; vy = par.subs(x, vx)
ok((vx, vy) == (0, 10) and pts[0][0] <= vx <= pts[1][0], 'step 7: the vertex (0, 10) is between the crossing points')
says(St[6]['sol'], 'The parabola has its highest point at %s. It is in the region because $10 \\geq 0 - 2$' % pt(vx, vy), 'step 7, the vertex')
low = min(lin.subs(x, pts[0][0]), lin.subs(x, pts[1][0]))
says(St[6]['sol'], 'The $y$-values are $%d$, $%d$ and $%d$' % (pts[0][1], pts[1][1], vy), 'step 7, the comparison')
says(St[6]['sol'], '<strong>Answer:</strong> the greatest value of $b$ is $%d$, and the least is $%d$' % (vy, low), 'step 7, the answer')
says(St[6]['sol'], 'at $(-4, -6)$, $-6 \\leq -16 + 10$ and $-6 \\geq -4 - 2$ are both true', 'step 7, the check')
says(St[6]['trap'], 'Answering $1$ for the greatest value. The crossing points are $(3, 1)$ and $(-4, -6)$, but the parabola rises above both. Its vertex, $(0, 10)$', 'step 7, the common mistake')
(corner,) = cross(3*x + 10, -x + 2); only(St[6]['micro'], corner[1], 'step 7 quick check'); ok(corner == (-2, 4), 'step 7 quick check: the corner is (-2, 4)')
says(St[6]['micro']['exp'], 'gives $4x = -8$, so $x = -2$', 'step 7 quick check, the explanation')

P1, P2, Q1, Q2 = 9, 21, 3, 14
says(St[7]['prob'], 'If $%d \\leq p \\leq %d$ and $%d \\leq q \\leq %d$' % (P1, P2, Q1, Q2), 'step 8, the intervals')
says(St[7]['sol'], 'Use the least $p$ and the greatest $q$: $%d - %d = %d$' % (P1, Q2, P1 - Q2), 'step 8, the least difference')
says(St[7]['sol'], 'Use the greatest $p$ and the least $q$: $\\dfrac{%d}{%d} = %d$' % (P2, Q1, F(P2, Q1)), 'step 8, the greatest quotient')
says(St[7]['sol'], '<strong>Answer:</strong> $%d$ and $%d$' % (P1 - Q2, F(P2, Q1)), 'step 8, the answer')
says(St[7]['sol'], 'the full ranges are $%d \\leq p - q \\leq %d$ and $%s \\leq \\dfrac{p}{q} \\leq %d$' % (P1 - Q2, P2 - Q1, tx(F(P1, Q2)), F(P2, Q1)), 'step 8, the check')
says(St[7]['trap'], 'Subtracting the least from the least: $%d - %d = %d$' % (P1, Q1, P1 - Q1), 'step 8, the common mistake')
says(St[7]['micro']['q'], 'If $2 \\leq m \\leq 7$ and $1 \\leq n \\leq 5$', 'step 8 quick check, the intervals'); only(St[7]['micro'], 7 - 1, 'step 8 quick check')
ok(B.LAST_STARRED_STEP_INDEX == 4 and [s_['ess'] for s_ in St] == [True] * 5 + [False] * 3, 'steps 1 to 5 are starred and the hint follows step 5')
for i, s_ in enumerate(St, 1):
    ok(s_['name'].startswith('Rule %d: ' % i) and s_['name'][len('Rule %d: ' % i):] == T['R%d.name' % i], 'step %d is named after Rule %d' % (i, i))

# ---------------------------------------------------------------- skill practice
def K(L, j):
    return SEC[L][j - 1]

def ans(item, computed, expected, what):
    ok(computed == expected, what + ': computed %s, expected %s' % (computed, expected))
    only(item, expected, what)

def one(text):
    """The single statement in a short text (an answer choice), read from the page."""
    (st,) = statements(text)
    ok(st.unreadable is None, 'can read the choice ' + text)
    return st

def choice_set(text):
    st = one(text)
    (var,) = set().union(*[sd.free_symbols for sides, ops in st.read for sd in sides])
    return solution_set(st.read, var)

def mc_read(item, strings, true, what, key='opts'):
    """Choices that are inequalities in one variable: each is read from its string, and one has the true solution set."""
    mc_test(item, [same_set(choice_set(s_), true) for s_ in strings], strings, what, key)

def choice_rels(text):
    return [(ops[0], sides[0], sides[1]) for st in statements(text) for sides, ops in st.read]

def mc_systems(item, strings, rels, what, key='options'):
    """Choices that are pairs of inequalities in x and y: one choice has both of the true ones."""
    flags = []
    for s_ in strings:
        got = choice_rels(s_)
        flags.append(len(got) == len(rels) and all(any(equivalent(g_, r_) for g_ in got) for r_ in rels))
    mc_test(item, flags, strings, what, key)

ok([sec['sec'] for sec in B.FLUENCY] == ['A. Solve a linear inequality', 'B. From words to an inequality', 'C. Points and regions', 'D. Absolute value equations',
                                          'E. Less common: absolute value inequalities', 'F. Less common: greatest and least values'], 'skill practice: the six sections')
ok([len(sec['items']) for sec in B.FLUENCY] == [7, 5, 7, 7, 6, 5], 'skill practice: 37 items in sections of 7, 5, 7, 7, 6 and 5')

ans(K('A', 1), solve1(2*x + 9 < 27).sup, 9, 'skill practice A1'); says(K('A', 1)['exp'], 'Subtract $9$: $2x < %d$' % (27 - 9), 'skill practice A1, the step')
ans(K('A', 2), solve1(-4*x >= 28).sup, -7, 'skill practice A2'); ok(solve1(-4*x >= 28) == iv('(-oo,-7]'), 'skill practice A2: the solution is x <= -7')
ans(K('A', 3), solve1(6 - x > 10).sup, -4, 'skill practice A3'); says(K('A', 3)['exp'], 'Subtract $6$: $-x > %d$' % (10 - 6), 'skill practice A3, the step')
mc_read(K('A', 4), ['$x \\leq -6$', '$x \\geq -6$', '$x \\leq 6$', '$x \\geq 6$'], solve1(-2*x + 3 <= 15), 'skill practice A4')
says(K('A', 4)['exp'], 'Subtract $3$: $-2x \\leq %d$' % (15 - 3), 'skill practice A4, the step')
ans(K('A', 5), ints(solve1(3*x - 4 > 17))[0], 8, 'skill practice A5'); says(K('A', 5)['exp'], 'The endpoint $7$ is not included, so the least integer is $8$', 'skill practice A5, the explanation')
ans(K('A', 6), ints(solve1(5*x + 2 <= 40))[-1], 7, 'skill practice A6'); says(K('A', 6)['exp'], 'so $x \\leq %s$. The greatest integer is $7$' % tx(F(40 - 2, 5)), 'skill practice A6, the explanation')
a7 = solve1(-7 <= 3*x + 2, 3*x + 2 < 14); ok(a7 == iv('[-3,4)'), 'skill practice A7: -3 <= x < 4')
ans(K('A', 7), a7.sup, 4, 'skill practice A7'); says(K('A', 7)['q'], 'is $-3 \\leq x < c$', 'skill practice A7, the lower end')
says(K('A', 7)['exp'], 'Subtract $2$ from all three parts: $%d \\leq 3x < %d$' % (-7 - 2, 14 - 2), 'skill practice A7, the step')

mc_read(K('B', 1), ['$n < 24$', '$n \\leq 24$', '$n > 24$', '$n \\geq 24$'], iv('[24,oo)'), 'skill practice B1'); says(K('B', 1)['q'], 'is at least $24$', 'skill practice B1, the words')
mc_read(K('B', 2), ['$s < 60$', '$s \\leq 60$', '$s > 60$', '$s \\geq 60$'], iv('(-oo,60]'), 'skill practice B2'); says(K('B', 2)['q'], 'No more than $60$ students', 'skill practice B2, the words')
says(K('B', 3)['q'], 'Pens cost $\\$3$ each. With $\\$50$', 'skill practice B3, the story')
pens = math.floor(F(50, 3)); ans(K('B', 3), pens, 16, 'skill practice B3')
says(K('B', 3)['exp'], 'Since $50 \\div 3$ is about $%.1f$, the greatest whole number is $%d$. Sixteen pens cost $\\$%d$' % (50 / 3, pens, 3 * pens), 'skill practice B3, the explanation')
says(K('B', 4)['q'], 'earns $15$ points for each win and needs more than $200$ points', 'skill practice B4, the story')
wins = math.floor(F(200, 15)) + 1; ans(K('B', 4), wins, 14, 'skill practice B4'); ok(15 * wins > 200 >= 15 * (wins - 1), 'skill practice B4: 14 wins pass 200 points and 13 do not')
says(K('B', 4)['exp'], 'Since $200 \\div 15$ is about $%.1f$, the least whole number is $%d$. Fourteen wins give $%d$ points' % (200 / 15, wins, 15 * wins), 'skill practice B4, the explanation')
says(K('B', 5)['q'], 'at most $150$ pounds. It already holds $30$ pounds, and each box weighs $12$ pounds', 'skill practice B5, the story')
mc_read(K('B', 5), ['$12b + 30 \\leq 150$', '$12b + 30 \\geq 150$', '$12(b + 30) \\leq 150$', '$30b + 12 \\leq 150$'], solve1(12*b + 30 <= 150), 'skill practice B5')

kc1 = [('>', y, 3*x - 1)]
mc_points(K('C', 1), [(1, 2), (2, 4), (0, -1), (-1, 0)], kc1, ['$(1, 2)$', '$(2, 4)$', '$(0, -1)$', '$(-1, 0)$'], 'skill practice C1')
c_, tr = at(kc1[0], -1, 0); says(K('C', 1)['exp'], 'For $(-1, 0)$: $0 > 3(-1) - 1$, which is %s. That is true' % c_, 'skill practice C1, the test')
ok((3*x - 1).subs(x, 1) == 2 and (3*x - 1).subs(x, 0) == -1, 'skill practice C1: (1, 2) and (0, -1) are on the boundary')
c_, tr = at(kc1[0], 2, 4); ok(not tr, 'skill practice C1: (2, 4) is not a solution')
says(K('C', 1)['exp'], 'The points $(1, 2)$ and $(0, -1)$ are on the dashed boundary, and $(2, 4)$ gives %s, which is false' % c_, 'skill practice C1, the other points')
c2_strings = ['a solid boundary, shaded below', 'a dashed boundary, shaded below', 'a solid boundary, shaded above', 'a dashed boundary, shaded above']
c2_op = one(K('C', 2)['q']).read[0][1][0]
mc_test(K('C', 2), [(('solid' in s_) == (c2_op in ('<=', '>='))) and (('below' in s_) == (c2_op in ('<', '<='))) for s_ in c2_strings], c2_strings, 'skill practice C2')
ok(c2_op == '<=', 'skill practice C2: the sign is less than or equal to')
ans(K('C', 3), ints(solve1(b < 2 * 3 + 1))[-1], 6, 'skill practice C3'); says(K('C', 3)['q'], 'The point $(3, b)$ is a solution of $y < 2x + 1$', 'skill practice C3, the question')
kc4 = [('<=', y, x + 4), ('>=', y, -x)]
mc_points(K('C', 4), [(-3, 2), (1, 3), (2, -3), (1, 6)], kc4, ['$(-3, 2)$', '$(1, 3)$', '$(2, -3)$', '$(1, 6)$'], 'skill practice C4')
says(K('C', 4)['exp'], 'For $(1, 3)$: %s is true and %s is true' % (at(kc4[0], 1, 3)[0], at(kc4[1], 1, 3)[0]), 'skill practice C4, the test')
(corner,) = cross(x + 6, 3*x - 2); ans(K('C', 5), corner[1], 10, 'skill practice C5'); says(K('C', 5)['q'], 'cross at the point $(%d, c)$' % corner[0], 'skill practice C5, the x-coordinate')
c6_strings = ['$y < 3x - 6$', '$y > 3x - 6$', '$y < -3x + 6$', '$y > -3x + 6$']
mc_test(K('C', 6), [equivalent(choice_rels(s_)[0], ('<', 3*x - y, 6)) for s_ in c6_strings], c6_strings, 'skill practice C6')
c7 = ints(solve1(b >= 3 - 2, b < 5)); ans(K('C', 7), len(c7), 4, 'skill practice C7')
says(K('C', 7)['exp'], 'With $x = 3$: $b \\geq 1$ and $b < 5$. The integers are $1$, $2$, $3$ and $4$', 'skill practice C7, the explanation'); ok(c7 == [1, 2, 3, 4], 'skill practice C7: the integers')

ans(K('D', 1), abs(-12) + abs(5), 17, 'skill practice D1')
d2 = roots(Abs(x - 3) - 11); ok(d2 == [-8, 14], 'skill practice D2: the solutions'); ans(K('D', 2), max(d2), 14, 'skill practice D2')
d3 = roots(Abs(x + 9) - 2); ok(d3 == [-11, -7], 'skill practice D3: the solutions'); ans(K('D', 3), sum(d3), -18, 'skill practice D3')
says(K('D', 3)['exp'], 'The sum is $-18$', 'skill practice D3, the sum')
ans(K('D', 4), len(solveset(Abs(2*x - 1) + 5, x, S.Reals)), 0, 'skill practice D4')
d5 = roots(Abs(4*x - 6) - 30); ok(d5 == [-6, 9], 'skill practice D5: the solutions'); ans(K('D', 5), max(d5), 9, 'skill practice D5')
d6 = roots(4 * Abs(x) - 7 - 13); ok(d6 == [-5, 5], 'skill practice D6: the solutions'); ans(K('D', 6), max(d6), 5, 'skill practice D6')
says(K('D', 6)['exp'], 'Add $7$: $4|x| = %d$. Divide by $4$: $|x| = %d$' % (13 + 7, (13 + 7) // 4), 'skill practice D6, the steps')
d7_strings = ['$-8$', '$0$', '$8$', '$16$']
mc_test(K('D', 7), [solveset(Abs(x - 8), x, S.Reals) == FiniteSet(v_) for v_ in (-8, 0, 8, 16)], d7_strings, 'skill practice D7')

e1 = solve1(Abs(x - 2) < 6); ok(e1 == iv('(-4,8)'), 'skill practice E1: -4 < x < 8'); ans(K('E', 1), e1.inf, -4, 'skill practice E1'); says(K('E', 1)['q'], 'are $c < x < 8$', 'skill practice E1, the upper end')
mc_read(K('E', 2), ['$-3 \\leq x \\leq 3$', '$x \\leq -3$ or $x \\geq 3$', '$x \\geq 3$ only', '$x \\leq -3$ only'], solve1(Abs(x) >= 3), 'skill practice E2')
ans(K('E', 3), F(20 - 6, 2), 7, 'skill practice E3'); ok(F(6 + 20, 2) == 13 and solve1(Abs(x - 13) <= 7) == iv('[6,20]'), 'skill practice E3: the midpoint is 13 and the form gives the interval back')
says(K('E', 3)['q'], '$6 \\leq x \\leq 20$ is the same as $|x - 13| \\leq d$', 'skill practice E3, the question')
ans(K('E', 4), F(-9 + 5, 2), -2, 'skill practice E4'); ok(solve1(Abs(x + 2) < 7) == iv('(-9,5)'), 'skill practice E4: the form gives the interval back')
says(K('E', 4)['q'], '$-9 < x < 5$ is the same as $|x - c| < 7$', 'skill practice E4, the question'); says(K('E', 4)['exp'], 'The midpoint is $\\dfrac{-9 + 5}{2} = %d$. Check the distance: $5 - (-2) = %d$' % ((-9 + 5) // 2, 5 - (-2)), 'skill practice E4, the explanation')
e5 = ints(solve1(Abs(x - 1) <= 2)); ans(K('E', 5), len(e5), 5, 'skill practice E5'); ok(e5 == [-1, 0, 1, 2, 3], 'skill practice E5: the integers')
says(K('E', 5)['exp'], 'The integers are $-1$, $0$, $1$, $2$ and $3$', 'skill practice E5, the list')
ans(K('E', 6), solve1(x**2 < 81).sup, 9, 'skill practice E6')

(corner,) = cross(x + 8, -2*x + 2); ans(K('F', 1), corner[1], 6, 'skill practice F1'); ok(corner == (-2, 6), 'skill practice F1: the corner')
vy = (x**2 + 3).subs(x, solve((x**2 + 3).diff(x), x)[0]); ok(vy <= 12, 'skill practice F2: the vertex is below the line y = 12'); ans(K('F', 2), vy, 3, 'skill practice F2')
says(K('F', 2)['exp'], 'Its lowest point is the vertex of the parabola, $(0, 3)$', 'skill practice F2, the vertex')
ans(K('F', 3), 10 + 4, 14, 'skill practice F3'); ans(K('F', 4), 3 - 4, -1, 'skill practice F4')
for j in (3, 4):
    says(K('F', j)['q'], 'If $3 \\leq x \\leq 10$ and $1 \\leq y \\leq 4$', 'skill practice F%d, the intervals' % j)
says(K('F', 5)['q'], 'If $2 \\leq p \\leq 6$ and $4 \\leq q \\leq 8$', 'skill practice F5, the intervals')
grid(K('F', 5), F(6, 4), 'skill practice F5'); ok(K('F', 5)['accept'] == ['3/2', '1.5'], 'skill practice F5: the accepted forms are 3/2 and 1.5')

# ---------------------------------------------------------------- SAT-style practice
ok([q_['diff'] for q_ in G] == ['Easy'] * 3 + ['Medium'] * 7 + ['Medium-hard'] * 2, 'practice: the difficulty labels rise from Easy to Medium-hard')
ok([q_['ess'] for q_ in G] == [True] * 9 + [False, True, False], 'practice: questions 10 and 12 use unstarred rules')
ok([q_['type'] for q_ in G] == ['mc', 'mc', 'ne', 'mc', 'ne', 'mc', 'ne', 'mc', 'ne', 'mc', 'ne', 'ne'], 'practice: the question formats')
ok([q_.get('fig') for q_ in G] == [None] * 5 + ['p6'] + [None] * 3 + ['p10', None, None], 'practice: questions 6 and 10 have a figure')

mc_read(G[0], ['$x \\geq 6$', '$x \\leq 6$', '$x \\geq \\dfrac{3}{2}$', '$x \\geq 24$'], solve1(4*x - 9 >= 15), 'practice Q1', 'options')
says(G[0]['sol'], 'Add $9$ to both sides: $4x \\geq %d$. Divide by $4$: $x \\geq %d$' % (15 + 9, (15 + 9) // 4), 'practice Q1, the steps')
says(G[0]['sol'], '$x = 6$ gives $24 - 9 = 15$, and $15 \\geq 15$ is true', 'practice Q1, the check')
ok(F(15 - 9, 4) == F(3, 2) and 15 + 9 == 24, 'practice Q1: choice C comes from subtracting 9, and choice D from not dividing')

says(G[1]['stem'], 'charges $\\$85$ for each hour plus a one-time truck fee of $\\$120$. Ana can spend at most $\\$600$', 'practice Q2, the story')
mc_read(G[1], ['$85h + 120 \\geq 600$', '$120h + 85 \\leq 600$', '$85h + 120 \\leq 600$', '$205h \\leq 600$'], solve1(85*h + 120 <= 600), 'practice Q2', 'options')
says(G[1]['sol'], '$5$ hours cost $85(5) + 120 = %d$ dollars, which is within the limit' % (85 * 5 + 120), 'practice Q2, the check'); ok(85 * 5 + 120 <= 600 and 85 + 120 == 205, 'practice Q2: 5 hours fit, and choice D adds the two numbers')

g3 = roots(Abs(x - 6) - 15); ok(g3 == [-9, 21], 'practice Q3: the solutions'); ans(G[2], max(g3), 21, 'practice Q3')
says(G[2]['sol'], 'They give $x = 21$ or $x = -9$. The positive solution is $21$', 'practice Q3, the answer')
says(G[2]['trap'], 'Entering $9$. The second case gives $x = -9$, not $9$, and $|9 - 6|$ is $%d$' % abs(9 - 6), 'practice Q3, the common mistake')

g4 = [('<', y, 3*x + 1), ('>=', y, -x + 1)]
mc_points(G[3], [(0, 1), (1, 0), (-1, 1), (2, -2)], g4, ['$(0, 1)$', '$(1, 0)$', '$(-1, 1)$', '$(2, -2)$'], 'practice Q4', 'options')
says(G[3]['sol'], '<strong>Test $(1, 0)$.</strong> The first inequality gives %s, which is true. The second gives %s, which is true' % (at(g4[0], 1, 0)[0], at(g4[1], 1, 0)[0]), 'practice Q4, the test')
says(G[3]['sol'], '$(0, 1)$ gives %s, which is false. $(-1, 1)$ gives %s, which is false. $(2, -2)$ gives %s, which is false' % (at(g4[0], 0, 1)[0], at(g4[0], -1, 1)[0], at(g4[1], 2, -2)[0]), 'practice Q4, the other points')
ok(not at(g4[0], 0, 1)[1] and not at(g4[0], -1, 1)[1] and not at(g4[1], 2, -2)[1], 'practice Q4: each of the other points fails the inequality named')
ok((-x + 1).subs(x, 1) == 0 and (3*x + 1).subs(x, 0) == 1 and at(g4[0], 2, -2)[1], 'practice Q4: (1, 0) is on the solid boundary, (0, 1) on the dashed one, and (2, -2) satisfies the first inequality')
says(G[3]['sol'], '$(1, 0)$ is on the solid boundary $y = -x + 1$', 'practice Q4, the check'); says(G[3]['trap'], 'Choice A is on the dashed boundary $y = 3x + 1$', 'practice Q4, the common mistake')

g5 = solve1(9 - 4*x > 2*x - 27); ok(g5 == iv('(-oo,6)'), 'practice Q5: x < 6'); ans(G[4], ints(g5)[-1], 5, 'practice Q5')
says(G[4]['sol'], 'Add $4x$ and add $27$: $%d > 6x$' % (9 + 27), 'practice Q5, the first step')
says(G[4]['sol'], '$x = 5$ gives $%d > %d$, which is true. $x = 6$ gives $%d > %d$, which is false' % (9 - 20, 10 - 27, 9 - 24, 12 - 27), 'practice Q5, the check')
says(G[4]['trap'], 'Entering $6$', 'practice Q5, the common mistake')

g6 = [('<=', y, x + 2), ('>', y, -2*x - 1)]
g6_strings = ['$y \\geq x + 2$ and $y < -2x - 1$', '$y < x + 2$ and $y \\geq -2x - 1$', '$y \\leq x + 2$ and $y > -2x - 1$', '$y \\leq x + 2$ and $y < -2x - 1$']
mc_systems(G[5], g6_strings, g6, 'practice Q6')
says(G[5]['sol'], 'It passes through $(0, 2)$ with slope $1$, so it is $y = x + 2$', 'practice Q6, the solid line'); says(G[5]['sol'], 'It passes through $(0, -1)$ with slope $-2$, so it is $y = -2x - 1$', 'practice Q6, the dashed line')
says(G[5]['sol'], 'the point $(2, 0)$ is in the shaded region, and %s and %s are both true' % (at(g6[0], 2, 0)[0], at(g6[1], 2, 0)[0]), 'practice Q6, the check')
ok(solution((2, 0), g6) and not solution((2, 0), choice_rels(g6_strings[0])) and not solution((2, 0), choice_rels(g6_strings[3])) and solution((2, 0), choice_rels(g6_strings[1])),
   'practice Q6: the test point (2, 0) rules out choices A and D, and choice B differs only on the boundaries')
says(G[5]['trap'], 'such as $(2, 0)$, rules out choices A and D', 'practice Q6, the common mistake')

g7 = roots(3 * Abs(x + 4) - 5 - 16); ok(g7 == [-11, 3], 'practice Q7: the solutions'); ans(G[6], sum(g7), -8, 'practice Q7')
says(G[6]['sol'], 'Add $5$: $3|x + 4| = %d$. Divide by $3$: $|x + 4| = %d$' % (16 + 5, (16 + 5) // 3), 'practice Q7, isolating'); says(G[6]['sol'], '$3 + (-11) = -8$', 'practice Q7, the sum')
says(G[6]['trap'], 'Entering $3$, the first solution found', 'practice Q7, the common mistake')

g8 = [('>=', x + y, 30), ('<=', 6*x + 10*y, 240)]
says(G[7]['stem'], 'small bouquets that use $6$ roses each and large bouquets that use $10$ roses each. The florist has $240$ roses and wants to make at least $30$ bouquets', 'practice Q8, the story')
mc_systems(G[7], ['$x + y \\leq 30$ and $6x + 10y \\geq 240$', '$x + y \\geq 240$ and $6x + 10y \\leq 30$', '$6x + 10y \\geq 30$ and $x + y \\leq 240$', '$x + y \\geq 30$ and $6x + 10y \\leq 240$'], g8, 'practice Q8')
ok(solution((30, 0), g8), 'practice Q8: (30, 0) satisfies both inequalities'); says(G[7]['sol'], '$30$ small bouquets and no large ones use $%d$ roses, so the point $(30, 0)$ satisfies both inequalities' % (6 * 30), 'practice Q8, the check')

says(G[8]['stem'], 'has saved $\\$185$ and saves another $\\$35$ each week', 'practice Q9, the story'); says(G[8]['stem'], 'at least $\\$650$', 'practice Q9, the goal')
weeks = ints(solve1(185 + 35*w >= 650))[0]; ans(G[8], weeks, 14, 'practice Q9')
says(G[8]['sol'], '$35w \\geq %d$. Since $%d \\div 35$ is about $%.1f$, $w$ has to be at least $%d$' % (650 - 185, 650 - 185, (650 - 185) / 35, weeks), 'practice Q9, the solving')
says(G[8]['sol'], 'after $%d$ weeks Maya has $%d$ dollars, which is short of the goal. After $%d$ weeks she has $%d$ dollars' % (weeks - 1, 185 + 35 * (weeks - 1), weeks, 185 + 35 * weeks), 'practice Q9, the check')
says(G[8]['trap'], 'Rounding $13.3$ down to $13$', 'practice Q9, the common mistake')

g10_strings = ['$|x + 4| \\leq 7$', '$|x - 4| \\leq 7$', '$|x - 7| \\leq 4$', '$|x - 4| \\geq 7$']
mc_read(G[9], g10_strings, iv('[-3,11]'), 'practice Q10', 'options')
says(G[9]['sol'], 'a number line shaded from $-3$ to $11$, with closed circles at both endpoints', 'practice Q10, the givens')
says(G[9]['sol'], 'From $4$ to $11$ is $%d$ units' % (11 - 4), 'practice Q10, the distance'); ok(F(-3 + 11, 2) == 4, 'practice Q10: the midpoint is 4')
ok(choice_set(g10_strings[0]) == iv('[-11,3]') and choice_set(g10_strings[2]) == iv('[3,11]'), 'practice Q10: choice A gives -11 to 3 and choice C gives 3 to 11')
says(G[9]['trap'], 'Choice A measures from $-4$, which gives $-11 \\leq x \\leq 3$', 'practice Q10, the common mistake')

(kval,) = solve(Eq((k - 5) / 3, 4), k); ok(solve1(kval - 3*x >= 5) == iv('(-oo,4]'), 'practice Q11: with k = 17 the solution is x <= 4'); ans(G[10], kval, 17, 'practice Q11')
says(G[10]['stem'], 'The solution of the inequality $k - 3x \\geq 5$ is $x \\leq 4$', 'practice Q11, the question')
(kbad,) = solve(Eq((5 - k) / 3, 4), k); says(G[10]['trap'], 'Setting $\\dfrac{5 - k}{3}$ equal to $4$, which gives $k = %d$' % kbad, 'practice Q11, the common mistake')

(corner,) = cross(2*x + 15, -3*x + 5); ok(corner == (-2, 11), 'practice Q12: the corner'); ans(G[11], corner[1], 11, 'practice Q12')
says(G[11]['sol'], 'gives $5x = -10$, so $x = -2$', 'practice Q12, the x-coordinate'); says(G[11]['sol'], 'the other line gives $-3(-2) + 5 = %d$ as well. Both boundaries are solid, so the corner is a solution' % (-3 * -2 + 5), 'practice Q12, the check')
says(G[11]['trap'], 'Entering $-2$', 'practice Q12, the common mistake')

# ---------------------------------------------------------------- challenge
ok([q_['diff'] for q_ in Cq] == ['Medium-hard', 'Medium-hard', 'Medium-hard · geometry blend', 'Hard', 'Hard', 'Hard', 'Hard'], 'challenge: the difficulty labels')
ok([q_['ess'] for q_ in Cq] == [True] * 4 + [False] * 3 and all(q_['type'] == 'ne' for q_ in Cq), 'challenge: four starred and three extra questions, all typed')
ok([q_.get('fig') for q_ in Cq] == [None, None, 'c3', None, None, 'c6', None] and [len(q_.get('extras', [])) for q_ in Cq] == [3, 3, 0, 0, 0, 0, 0], 'challenge: figures on 3 and 6, extra reps on 1 and 2')

h1 = solve1(-2 < 5 - 3*x, 5 - 3*x <= 14); ok(h1 == iv('[-3,7/3)'), 'challenge 1: -3 <= x < 7/3'); ans(Cq[0], len(ints(h1)), 6, 'challenge 1')
says(Cq[0]['sol'], '$\\dfrac{7}{3}$ is about $%.1f$, so the integers are $-3$, $-2$, $-1$, $0$, $1$ and $2$. There are $6$' % (7 / 3), 'challenge 1, the count'); ok(ints(h1) == [-3, -2, -1, 0, 1, 2], 'challenge 1: the integers')
says(Cq[0]['sol'], 'Subtract $5$ from all three parts.</strong> $%d < -3x \\leq %d$' % (-2 - 5, 14 - 5), 'challenge 1, the first step')
says(Cq[0]['sol'], '$x = -3$ gives $5 + 9 = %d$, and $14 \\leq 14$ is true. $x = 3$ gives $%d$, and $-2 < %d$ is false' % (5 - 3 * -3, 5 - 3 * 3, 5 - 3 * 3), 'challenge 1, the check')
x1 = ints(solve1(3 <= 2*x + 5, 2*x + 5 < 12)); ans(Cq[0]['extras'][0], len(x1), 5, 'challenge 1 extra 1'); ok(x1 == [-1, 0, 1, 2, 3], 'challenge 1 extra 1: the integers')
says(Cq[0]['extras'][0]['exp'], 'The integers are $-1$, $0$, $1$, $2$ and $3$', 'challenge 1 extra 1, the list')
x2 = solve1(-10 <= 6 - 4*x, 6 - 4*x < 2); ok(x2 == iv('(1,4]'), 'challenge 1 extras 2 and 3: 1 < x <= 4')
ans(Cq[0]['extras'][1], ints(x2)[-1], 4, 'challenge 1 extra 2'); ans(Cq[0]['extras'][2], ints(x2)[0], 2, 'challenge 1 extra 3')
says(Cq[0]['extras'][1]['exp'], 'Subtract $6$: $%d \\leq -4x < %d$' % (-10 - 6, 2 - 6), 'challenge 1 extra 2, the first step')

h2 = roots(Abs(x - 5) - (2*x + 2)); ok(h2 == [1], 'challenge 2: the only solution is 1'); ans(Cq[1], h2[0], 1, 'challenge 2')
(cand,) = solve(Eq(x - 5, 2*x + 2), x); says(Cq[1]['sol'], 'gives $x = %d$. Test it: the right side is $2(%d) + 2 = %d$. An absolute value cannot equal $%d$, so $%d$ is not a solution' % (cand, cand, 2 * cand + 2, 2 * cand + 2, cand), 'challenge 2, the first case')
says(Cq[1]['sol'], '<strong>Answer:</strong> $x = 1$ is the only solution', 'challenge 2, the answer')
e1_ = roots(Abs(x + 3) - 2*x); ok(e1_ == [3], 'challenge 2 extra 1: the only solution is 3'); ans(Cq[1]['extras'][0], e1_[0], 3, 'challenge 2 extra 1')
(cand,) = solve(Eq(x + 3, -2*x), x); says(Cq[1]['extras'][0]['exp'], 'gives $x = %d$, which makes the right side $%d$' % (cand, 2 * cand), 'challenge 2 extra 1, the other case')
e2_ = roots(Abs(2*x - 9) - x); ok(e2_ == [3, 9], 'challenge 2 extra 2: the solutions are 3 and 9'); ans(Cq[1]['extras'][1], sum(e2_), 12, 'challenge 2 extra 2')
e3_ = roots(Abs(x - 6) - 2*x); ok(e3_ == [2], 'challenge 2 extra 3: the only solution is 2'); ans(Cq[1]['extras'][2], e3_[0], 2, 'challenge 2 extra 3')
(cand,) = solve(Eq(x - 6, 2*x), x); says(Cq[1]['extras'][2]['exp'], 'gives $x = %d$, which makes the right side $%d$' % (cand, 2 * cand), 'challenge 2 extra 3, the first case')

h3 = [('<=', y, -x + 8), ('>=', y, x / 3), ('>=', x, 0)]
(third,) = cross(-x + 8, x / 3); verts = [(0, (x / 3).subs(x, 0)), third, (0, (-x + 8).subs(x, 0))]
ok(verts == [(0, 0), (6, 2), (0, 8)], 'challenge 3: the corners are (0, 0), (6, 2) and (0, 8)')
area = abs(sum(verts[i][0] * verts[(i + 1) % 3][1] - verts[(i + 1) % 3][0] * verts[i][1] for i in range(3))) / 2
ans(Cq[2], area, 24, 'challenge 3')
says(Cq[2]['sol'], 'At $x = 0$ the two lines give $(0, 8)$ and $(0, 0)$', 'challenge 3, the corners on the axis'); says(Cq[2]['sol'], 'so $x = %d$ and $y = %d$' % third, 'challenge 3, the third corner')
says(Cq[2]['sol'], 'Its length is $8$. The height is the horizontal distance to $(6, 2)$, which is $6$. Half of $8 \\cdot 6$ is $%d$' % (8 * 6 // 2), 'challenge 3, the area')
says(Cq[2]['trap'], 'Using $%d$ as the height' % third[1], 'challenge 3, the common mistake')

says(Cq[3]['stem'], 'sold $80$ items on Friday. Each item was a taco for $\\$4$ or a bowl for $\\$9$, and the sales came to at least $\\$500$', 'challenge 4, the story')
bowls = ints(solve1(4 * (80 - y) + 9*y >= 500))[0]; ans(Cq[3], bowls, 36, 'challenge 4')
says(Cq[3]['sol'], '$%d + 5y \\geq 500$, so $5y \\geq %d$ and $y \\geq %d$' % (4 * 80, 500 - 4 * 80, bowls), 'challenge 4, the solving')
says(Cq[3]['sol'], '$%d$ bowls and $%d$ tacos bring in $%d + %d = %d$ dollars' % (bowls, 80 - bowls, 9 * bowls, 4 * (80 - bowls), 9 * bowls + 4 * (80 - bowls)), 'challenge 4, the check')

h5 = solve1(Abs(2*x - 7) < 8); ok(h5 == iv('(-0.5,7.5)'), 'challenge 5: -0.5 < x < 7.5'); ans(Cq[4], len(ints(h5)), 8, 'challenge 5')
says(Cq[4]['sol'], 'The integers are $0$, $1$, $2$, $3$, $4$, $5$, $6$ and $7$. There are $8$', 'challenge 5, the count'); ok(ints(h5) == list(range(8)), 'challenge 5: the integers')
says(Cq[4]['sol'], 'Add $7$ to all three parts.</strong> $%d < 2x < %d$' % (-8 + 7, 8 + 7), 'challenge 5, the middle step')
says(Cq[4]['sol'], '$x = 7$ gives $|%d| = %d$, and $7 < 8$ is true. $x = 8$ gives $|%d| = %d$, and $9 < 8$ is false' % (2 * 7 - 7, abs(2 * 7 - 7), 2 * 8 - 7, abs(2 * 8 - 7)), 'challenge 5, the check')
says(Cq[4]['trap'], 'Counting from $1$ to $7$ and getting $7$', 'challenge 5, the common mistake')

par, lin = x**2 - 6*x + 4, x - 2
pts = cross(par, lin); ok(pts == [(1, -1), (6, 4)], 'challenge 6: the crossing points')
vx = solve(par.diff(x), x)[0]; vy = par.subs(x, vx)
ok((vx, vy) == (3, -5) and pts[0][0] <= vx <= pts[1][0] and vy <= lin.subs(x, vx), 'challenge 6: the vertex (3, -5) is in the region'); ans(Cq[5], vy, -5, 'challenge 6')
says(Cq[5]['sol'], 'The points are %s and %s' % (pt(*pts[0]), pt(*pts[1])), 'challenge 6, the crossing points')
says(Cq[5]['sol'], 'at $x = \\dfrac{6}{2} = %d$, where $y = 9 - 18 + 4 = %d$' % (vx, vy), 'challenge 6, the vertex')
says(Cq[5]['sol'], 'At $x = 3$ the line gives $y = %d$, and $-5 \\leq %d$. Yes.<br><strong>Answer:</strong> the least possible value of $b$ is $-5$' % (lin.subs(x, vx), lin.subs(x, vx)), 'challenge 6, the vertex is in the region')
says(Cq[5]['sol'], '$-5$ is below the $y$-values of both crossing points, $%d$ and $%d$' % (pts[0][1], pts[1][1]), 'challenge 6, the check')
says(Cq[5]['trap'], 'Entering $%d$, the lower of the two crossing points' % min(p_[1] for p_ in pts), 'challenge 6, the common mistake')

X1_, X2_, Y1_, Y2_ = 1, 4, 6, 9
says(Cq[6]['stem'], 'If $%d \\leq x \\leq %d$ and $%d \\leq y \\leq %d$' % (X1_, X2_, Y1_, Y2_), 'challenge 7, the intervals')
dlo, dhi = X1_ - Y2_, X2_ - Y1_
least_sq = 0 if dlo <= 0 <= dhi else min(dlo ** 2, dhi ** 2); ans(Cq[6], least_sq, 4, 'challenge 7')
says(Cq[6]['sol'], 'Least minus greatest is $%d - %d = %d$, and greatest minus least is $%d - %d = %d$' % (X1_, Y2_, dlo, X2_, Y1_, dhi), 'challenge 7, the range')
says(Cq[6]['sol'], 'the one closest to $0$ is $%d$. Its square is $%d$' % (dhi, dhi ** 2), 'challenge 7, the square')
says(Cq[6]['trap'], '$(%d)^2 = %d$ is the greatest value, not the least' % (dlo, dlo ** 2), 'challenge 7, the common mistake')

# ---------------------------------------------------------------- exit ticket
mc_read(X[0], ['$x < 3$', '$x > 3$', '$x < -3$', '$x > -3$'], solve1(10 - 2*x < 4), 'exit 1')
says(X[0]['exp'], 'Subtract $10$: $-2x < %d$' % (4 - 10), 'exit 1, the step')
x2r = [('>', y, x - 3), ('<=', y, -2*x + 6)]
mc_points(X[1], [(3, 0), (4, 2), (1, 3), (1, -2)], x2r, ['$(3, 0)$', '$(4, 2)$', '$(1, 3)$', '$(1, -2)$'], 'exit 2')
says(X[1]['exp'], 'For $(1, 3)$: %s is true and %s is true' % (at(x2r[0], 1, 3)[0], at(x2r[1], 1, 3)[0]), 'exit 2, the test')
ok((x - 3).subs(x, 3) == 0 and (x - 3).subs(x, 1) == -2 and at(x2r[0], 4, 2)[1], 'exit 2: (3, 0) and (1, -2) are on the dashed boundary, and (4, 2) satisfies the first inequality')
says(X[1]['exp'], 'The points $(3, 0)$ and $(1, -2)$ are on the dashed boundary $y = x - 3$, and $(4, 2)$ gives %s, which is false' % at(x2r[1], 4, 2)[0], 'exit 2, the other points')
x3_strings = ['$7$ and $-11$', '$-7$ and $11$', '$7$ only', '$11$ and $-11$']
x3_sets = [FiniteSet(7, -11), FiniteSet(-7, 11), FiniteSet(7), FiniteSet(11, -11)]
mc_test(X[2], [st == solveset(Abs(x + 2) - 9, x, S.Reals) for st in x3_sets], x3_strings, 'exit 3')
ok([sorted(int(n_) for n_ in re.findall(r'-?\d+', s_)) for s_ in x3_strings] == [sorted(st) for st in x3_sets], 'exit 3: the choice strings name the sets tested here')
ok(len(X) == 3 and all(len(q_['opts']) == 4 for q_ in X), 'exit ticket: three questions with four choices each')

# =====================================================================================================
# The statement audit (layer 2) runs here, after the answers.
# =====================================================================================================
N_STATEMENTS = audit()

# ---------------------------------------------------------------- the operation words: "add $7$ to get ...", "Divide by $-2$ ..."
# Between two printed statements, the operations named in words must lead from the first to the second, side by side.
_OP = re.compile(r'(?i)\b(add|subtract|divide by|multiply by)\s+\$((?:\\.|[^$\\])+?)\$')
_FLIP = {'<': '>', '>': '<', '<=': '>=', '>=': '<=', '=': '=', '!=': '!='}
OPS_ELSEWHERE = {       # operation words that do not sit between the two statements they connect (checked by a line of their own): unit -> the words
    'M2': ['divide by $3$'],
}

def _apply(sides, ops, verb, k_):
    if verb == 'add':
        return [sd + k_ for sd in sides], ops
    if verb == 'subtract':
        return [sd - k_ for sd in sides], ops
    out = [sd / k_ for sd in sides] if verb == 'divide by' else [sd * k_ for sd in sides]
    return out, ([_FLIP[op] for op in ops] if k_.is_number and k_ < 0 else ops)

def _asked_in(uid):
    """The text an explanation answers: its question, stem or problem."""
    for tail, head in (('.micro.exp', '.micro.q'), ('.exp', '.q'), ('.sol', '.stem'), ('.sol', '.prob')):
        if uid.endswith(tail) and uid[:-len(tail)] + head in UNITS:
            return uid[:-len(tail)] + head
    return ''

def op_audit():
    n_ops, used = 0, {key: set() for key in OPS_ELSEWHERE}
    for uid, text in UNITS.items():
        if re.search(r'\.opt\d$', uid):
            continue
        items = []                                                    # (position, 'st', statement) and (position, 'op', verb, operand, words)
        for mt in MATH.finditer(text):
            sp = _split(mt.group(1) or mt.group(2))
            if sp is not None:
                items.append((mt.start(), 'st', Statement(mt.group(1) or mt.group(2), [sp])))
        op_spans = []
        for mt in _OP.finditer(text):
            items.append((mt.start(), 'op', mt.group(1).lower(), mt.group(2), mt.group(0)))
            op_spans.append((mt.start(2) - 1, mt.end()))
        items = [it for it in items if not (it[1] == 'st' and any(a <= it[0] < b for a, b in op_spans))]      # an operand is not a statement
        items.sort(key=lambda it: it[0])
        i = 0
        while i < len(items):
            if items[i][1] != 'op':
                i += 1
                continue
            j = i
            while j < len(items) and items[j][1] == 'op':
                j += 1
            group, words = items[i:j], ' ... '.join(it[4] for it in items[i:j])
            n_ops += len(group)
            if any(it[4] in OPS_ELSEWHERE.get(uid, ()) for it in group):
                used[uid] |= set(it[4] for it in group)
                i = j
                continue
            # the statement the words start from: the one just before them, or (at the start of an explanation) one in the question itself
            starts = [items[i - 1][2]] if i > 0 else [st for st in statements(UNITS.get(_asked_in(uid), '')) if len(st.read) == 1]
            after = items[j][2] if j < len(items) else None
            readable = bool(starts) and after is not None and after.unreadable is None and all(st.unreadable is None for st in starts)
            ok(readable, '%s: no readable statement on both sides of "%s"' % (uid, words))
            if not readable:
                i = j
                continue
            want_sides, want_ops = after.read[0]
            led = False
            for st in starts:
                sides, ops = st.read[0]
                for it in group:
                    sides, ops = _apply(sides, ops, it[2], read(it[3]))
                led = led or (len(sides) == len(want_sides) and list(ops) == list(want_ops) and all(same(a_, b_) for a_, b_ in zip(sides, want_sides)))
            ok(led, '%s: "%s" does not lead from "%s" to "%s"' % (uid, words, ' / '.join(st.piece for st in starts), after.piece))
            i = j
    for key, pieces in OPS_ELSEWHERE.items():
        ok(used[key] == set(pieces), 'OPS_ELSEWHERE for %s matches the page (unused: %s)' % (key, sorted(set(pieces) - used[key])))
    return n_ops

N_OPS = op_audit()
says(T['M2'], '$3x > -12$ gives $x > -4$. The sign reverses only when you multiply or divide by a negative number. Here you divide by $3$', 'mistake 2')
ok(solve1(3*x > -12) == iv('(-4,oo)'), 'mistake 2: dividing by 3 gives x > -4')

# ---------------------------------------------------------------- references to rules, examples, steps and moves, typed again here
_REF = re.compile(r'\b(?:Rules?|Steps?|Moves?|Questions?|Common mistakes?) \d+(?:(?: and | to |, )\d+)*|\bExamples? [A-E](?: and [A-E])?\b')
REFS = {
    'intro': ['Rules 1 and 2', 'Rules 3 and 4', 'Rule 5', 'Rules 6 to 8'],            # 1 to 5 are the starred rules (checked where the cards are read)
    'R3.note': ['Move 7'], 'R5.note': ['Move 3'], 'R6.note': ['Rule 5'], 'R7.C': ['Example B'], 'R7.note': ['Moves 2 and 3', 'Move 6'],
    'S1.sol': ['Step 1', 'Step 2', 'Step 3'], 'S2.sol': ['Step 1', 'Step 2'], 'S3.sol': ['Step 1', 'Step 2', 'Step 3'], 'S5.sol': ['Step 1', 'Step 2'],
    'S6.sol': ['Step 1', 'Step 2'], 'S7.sol': ['Step 1', 'Step 2', 'Step 3'],
}
for i in range(1, 9):
    REFS['S%d.name' % i] = ['Rule %d' % i]
for uid, text in UNITS.items():
    ok(_REF.findall(text) == REFS.get(uid, []), '%s: the rules, examples, steps and moves it names are %s' % (uid, REFS.get(uid, [])))
says(T['intro'], 'Rules 1 and 2 cover solving an inequality and writing one from words. Rules 3 and 4 move to the $xy$-plane, where the solutions are a shaded region. Rule 5 covers absolute value equations. '
     'Rules 6 to 8 come up less often: absolute value inequalities, the greatest or least value in a region, and the combined range of two intervals', 'the introduction: what each rule covers')
for i, words in ((1, 'Solve a linear inequality'), (2, 'From words to an inequality'), (3, 'One inequality in the'), (4, 'A system of inequalities'), (5, 'Absolute value equations'),
                 (6, 'Absolute value inequalities'), (7, 'The greatest or least value in a region'), (8, 'The combined range of two intervals')):
    says(T['R%d.name' % i], words, 'Rule %d is named as the introduction describes it' % i)

# =====================================================================================================
# Figures: each drawing against the inequalities of its question
# =====================================================================================================
FS, FG = B.FIG_SRC, B.FIGS
ok(sorted(FG) == sorted(['r_nl_a', 'r_nl_b', 'r_half1', 'r_half2', 'r_system', 'r_absnl', 'r_absv', 'r_absin', 'r_absout', 'r_corner', 'r_parab', 's3', 's7', 'p6', 'p10', 'c3', 'c6']) and B.N_FIGS == 17,
   'figures: the 17 figures of the sheet')
ok(CARD_FIGS == {1: ['r_nl_a', 'r_nl_b'], 2: [], 3: ['r_half1', 'r_half2'], 4: ['r_system'], 5: ['r_absnl', 'r_absv'], 6: ['r_absin', 'r_absout'], 7: ['r_corner', 'r_parab'], 8: []},
   'figures: each rule card shows its own figures')
ok([s_.get('fig') for s_ in St] == [None, None, 's3', None, None, None, 's7', None], 'figures: steps 3 and 7 have a figure')
for name_, spec in FG.items():
    ok(len(spec['alt']) > 30 and '<' not in spec['alt'] and '>' not in spec['alt'] and '"' not in spec['alt'], 'figure %s: a text description without markup' % name_)

def fig_rels(name):
    """The inequalities a figure was drawn from, as (sign, left, right)."""
    out = []
    for bd in FS[name]['bounds']:
        if 'vert' in bd:
            out.append(('>=' if bd['side'] == 'right' else '<=', x, R(str(bd['vert']))))
            ok(bd['incl'], 'figure %s: the vertical boundary is included' % name)
            continue
        expr = R(bd['line'][0]).limit_denominator(1000) * x + R(bd['line'][1]) if 'line' in bd else bd['parab'][0] * x**2 + bd['parab'][1] * x + bd['parab'][2]
        op = {('below', True): '<=', ('below', False): '<', ('above', True): '>=', ('above', False): '>'}[(bd['side'], bd['incl'])]
        out.append((op, y, expr))
    return out

def same_system(got, want):
    return len(got) == len(want) and all(any(equivalent(g_, w_) for g_ in got) for w_ in want)

def inside(point, poly):
    """Is a point strictly inside a polygon (ray casting)?"""
    px, py, hit = float(point[0]), float(point[1]), False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > py) != (y2 > py) and px < x1 + (py - y1) * (x2 - x1) / (y2 - y1):
            hit = not hit
    return hit

def label_of(xv, yv):
    f_ = lambda v_: ('−' + str(-v_)) if v_ < 0 else str(v_)
    return '(%s, %s)' % (f_(xv), f_(yv))

def text_rel(text):
    """A caption or label of a figure, read as a statement: 'y ≤ −x + 5', 'x &gt; 6', '|x − 7| ≤ 3: inside'."""
    tex = text.split(':')[0].replace('&gt;', '>').replace('&lt;', '<').replace('≤', '\\leq').replace('≥', '\\geq').replace('−', '-').replace('½', '\\dfrac{1}{2}')
    return one('$' + tex + '$')

PLANES = {            # figure: (the inequalities typed here, a point inside the shading, a point outside it, the marked points as (x, y, open))
    'r_half1': ([r3a], (0, 0), (2, -3), []),
    'r_half2': ([r3b], (0, 0), (3, 3), [(1, 2, True)]),
    'r_system': (SYS4, (-1, 1), (5, 3), [(1, 2, False), (3, 2, True), (4, -1, False)]),
    'r_corner': ([('<=', y, 3*x + 2), ('<=', y, -x + 10)], (2, 0), (2, 9), [(2, 8, False)]),
    'r_parab': ([('>=', y, x**2 - 7), ('<=', y, -2*x + 1)], (-1, 0), (2, 0), [(-4, 9, False), (2, -3, False), (0, -7, False)]),
    's3': ([('>', y, 3*x - 2)], (0, 0), (2, 0), [(0, -2, True), (1, 1, True)]),
    's7': ([('<=', y, -x**2 + 10), ('>=', y, x - 2)], (0, 0), (4, 0), []),
    'p6': (g6, (2, 0), (-3, 0), []),
    'c3': (h3, (1, 3), (5, 5), []),
    'c6': ([('>=', y, x**2 - 6*x + 4), ('<=', y, x - 2)], (3, 0), (0, 0), []),
}
for name_, (want, p_in, p_out, marked) in PLANES.items():
    src, spec = FS[name_], FG[name_]
    got = fig_rels(name_)
    ok(same_system(got, want), 'figure %s: drawn from the inequalities of its question' % name_)
    ok(solution(p_in, want) and not solution(p_out, want), 'figure %s: the test points typed here are inside and outside' % name_)
    # the drawing itself: boundary lines and curves, solid or dashed, and the shaded polygons
    lines = [bd for bd in src['bounds'] if 'line' in bd]; pars = [bd for bd in src['bounds'] if 'parab' in bd]
    ok([(l_['m'], l_['b'], l_['cls']) for l_ in spec.get('lines', [])] == [(bd['line'][0], bd['line'][1], 'ln' if bd['incl'] else 'lnd') for bd in lines], 'figure %s: each boundary line is drawn, solid or dashed' % name_)
    ok([(c_['a'], c_['b'], c_['c'], c_['cls']) for c_ in spec.get('curves', [])] == [bd['parab'] + ('ln' if bd['incl'] else 'lnd',) for bd in pars], 'figure %s: the parabola is drawn' % name_)
    regions = spec['regions']
    if src['shade'] == 'each':
        ok(len(regions) == len(want) and [r_['cls'] for r_ in regions] == ['shade', 'shade2'], 'figure %s: one shaded half-plane for each inequality' % name_)
        for r_, rel in zip(regions, got):
            ok(all(TRUE[rel[0].replace('<', '<=').replace('>', '>=').replace('==', '=')[:2]](float(v_[1]) - 1e-6 if rel[0][0] == '<' else float(v_[1]) + 1e-6, float(rel[2].subs(x, v_[0]))) for v_ in r_['pts']),
               'figure %s: each corner of a shaded half-plane satisfies its inequality' % name_)
        ok(all(inside(p_in, r_['pts']) for r_ in regions) and not all(inside(p_out, r_['pts']) for r_ in regions), 'figure %s: the overlap holds the inside point and not the outside point' % name_)
    else:
        ok(len(regions) == 1 and regions[0]['cls'] == 'shade', 'figure %s: one shaded region' % name_)
        poly = regions[0]['pts']
        for v_ in poly:
            for op, lhs, rhs in want:
                L, Rr = float((Integer(0) + lhs).subs({x: v_[0], y: v_[1]})), float((Integer(0) + rhs).subs({x: v_[0], y: v_[1]}))
                ok((L <= Rr + 0.02) if op[0] == '<' else (L >= Rr - 0.02),          # corners are rounded to three places, and a parabola is steep
                   'figure %s: the corner %s of the shaded region satisfies %s' % (name_, v_, op))
        ok(inside(p_in, poly) and not inside(p_out, poly), 'figure %s: the shading holds the inside point and not the outside point' % name_)
    # marked points
    pts_ = spec.get('points', [])
    ok([(p_['x'], p_['y'], bool(p_.get('open'))) for p_ in pts_] == marked, 'figure %s: the marked points' % name_)
    for p_ in pts_:
        ok(p_.get('label') == label_of(p_['x'], p_['y']), 'figure %s: the point (%s, %s) carries its own coordinates' % (name_, p_['x'], p_['y']))
        if p_.get('open'):
            ok(any(not rel[0].endswith('=') and (Integer(0) + rel[2]).subs(x, p_['x']) == p_['y'] for rel in got), 'figure %s: the open point is on a dashed boundary' % name_)
    for lab in spec.get('labels', []):
        if lab['text'] == 'overlap':
            ok(all(inside((lab['x'] + 1, lab['y']), r_['pts']) for r_ in regions), 'figure %s: the word overlap sits in the overlap' % name_)
            continue
        st_ = text_rel(lab['text']); (sides, ops), = st_.read
        ok(any(equivalent((ops[0], sides[0], sides[1]), w_) for w_ in want), 'figure %s: the label %s names one of its inequalities' % (name_, lab['text']))
ok([l_['text'] for l_ in FG['r_system']['labels']] == ['y ≤ −x + 5', 'y &gt; 2x − 4', 'overlap'] and [l_['text'] for l_ in FG['r_half1']['labels']] == ['y ≥ ½x − 1']
   and [l_['text'] for l_ in FG['r_half2']['labels']] == ['y &lt; −2x + 4'], 'figures: the labels of the rule graphs')
area = abs(sum(FG['c3']['regions'][0]['pts'][i][0] * FG['c3']['regions'][0]['pts'][(i + 1) % 3][1] - FG['c3']['regions'][0]['pts'][(i + 1) % 3][0] * FG['c3']['regions'][0]['pts'][i][1] for i in range(3))) / 2
ok(len(FG['c3']['regions'][0]['pts']) == 3 and abs(area - 24) < 1e-6, 'figure c3: the shaded triangle has area 24')
ok(FS['r_system']['shade'] == 'each' and all(FS[n_]['shade'] == 'overlap' for n_ in PLANES if n_ != 'r_system'), 'figures: only the Rule 4 graph shades each half-plane')
ok(solution((1, 2), SYS4) and (3, 2) == cross(-x + 5, 2*x - 4)[0] and not solution((4, -1), SYS4), 'figure r_system: (1, 2) is a solution, (3, 2) is the corner, (4, -1) is not a solution')
for piece in ('(3, 2)', '(1, 2)', '(4, -1)', 'negative x plus 5', '2 x minus 4'):
    says(FG['r_system']['alt'], piece, 'figure r_system, description')
says(FG['r_half1']['alt'], 'through (0, -1) and (2, 0)', 'figure r_half1, description'); ok((x / 2 - 1).subs(x, 0) == -1 and (x / 2 - 1).subs(x, 2) == 0, 'figure r_half1: the line passes through (0, -1) and (2, 0)')
says(FG['r_half2']['alt'], 'through (0, 4) and (2, 0)', 'figure r_half2, description'); says(FG['r_half2']['alt'], 'the point (1, 2)', 'figure r_half2, the open point')
ok((-2*x + 4).subs(x, 0) == 4 and (-2*x + 4).subs(x, 2) == 0, 'figure r_half2: the line passes through (0, 4) and (2, 0)')
says(FG['r_corner']['alt'], 'cross at (2, 8)', 'figure r_corner, description'); says(FG['r_parab']['alt'], 'vertex (0, -7) and a falling line', 'figure r_parab, the vertex'); says(FG['r_parab']['alt'], 'cross at (-4, 9) and (2, -3)', 'figure r_parab, the crossing points')
says(FG['s3']['alt'], 'through the points (0, -2) and (1, 1)', 'figure s3, description')
says(FG['p6']['alt'], 'a solid line through (0, 2) and (-2, 0) and a dashed line through (0, -1) and (-1, 1)', 'figure p6, description')
ok((x + 2).subs(x, 0) == 2 and (x + 2).subs(x, -2) == 0 and (-2*x - 1).subs(x, 0) == -1 and (-2*x - 1).subs(x, -1) == 1, 'figure p6: the lines pass through the points named in its description')
ok(FG['s7']['ticks'] == [{'y': 10, 'label': '10'}, {'x': -4, 'label': '−4'}, {'x': 3, 'label': '3'}] and (-x**2 + 10).subs(x, 0) == 10 and [p_[0] for p_ in cross(-x**2 + 10, x - 2)] == [-4, 3],
   'figure s7: the marks on the axes are the vertex height and the crossing points')
ok(FG['p6'].get('grid', {}).get('step') == 1 and FG['p6']['grid']['label'] == 2 and FG['s3']['grid']['step'] == 1, 'figures p6 and s3: a unit grid, so the lines can be read')

def nl_set(name):
    """The set a number line shows: its shaded parts, with each end open or closed as its circle says."""
    src = FS[name]; ends = {e_[0]: e_[1] for e_ in src['ends']}
    out = S.EmptySet
    for lo_, hi_ in src['parts']:
        ok((lo_ is None or lo_ in ends) and (hi_ is None or hi_ in ends), 'figure %s: each end of a shaded part has a circle' % name)
        out = Union(out, Interval(-oo if lo_ is None else R(str(lo_)), oo if hi_ is None else R(str(hi_)), left_open=(lo_ is None or ends[lo_]), right_open=(hi_ is None or ends[hi_])))
    ok(all(e_ in src['nums'] for e_ in ends), 'figure %s: each circle sits on a labeled number' % name)
    return out
for name_, want, cap in (('r_nl_a', '(6,oo)', 'x &gt; 6'), ('r_nl_b', '(-oo,-6]', 'x ≤ −6'), ('r_absin', '[4,10]', '|x − 7| ≤ 3: inside'), ('r_absout', '(-oo,4)u(10,oo)', '|x − 7| &gt; 3: outside'), ('p10', '[-3,11]', None)):
    ok(same_set(nl_set(name_), iv(want)), 'figure %s: the number line shows %s' % (name_, want))
    ok(FG[name_].get('cap') == cap, 'figure %s: its caption' % name_)
    if cap:
        st_ = text_rel(cap); (var_,) = set().union(*[sd.free_symbols for sides, ops in st_.read for sd in sides])
        ok(same_set(solution_set(st_.read, var_), iv(want)), 'figure %s: the caption states the set that is drawn' % name_)
ok(solve1(3*x - 7 > 11) == iv('(6,oo)') and solve1(5 - 2*x >= 17) == iv('(-oo,-6]'), 'figures r_nl_a and r_nl_b: the solutions of Examples A and B of Rule 1')
for name_ in ('r_absin', 'r_absout'):
    ok(FS[name_]['spans'] == [[4, 7, '3'], [7, 10, '3']], 'figure %s: both ends are marked 3 units from 7' % name_)
ok(sorted(e_[0] for e_ in FS['r_absnl']['ends']) == roots(Abs(x - 8) - 5) and not any(e_[1] for e_ in FS['r_absnl']['ends']) and FS['r_absnl']['parts'] == [], 'figure r_absnl: closed points at the two solutions')
ok(FS['r_absnl']['spans'] == [[3, 8, '5 units'], [8, 13, '5 units']] and FS['r_absnl']['nums'] == [3, 8, 13], 'figure r_absnl: each solution is marked 5 units from 8')
says(FG['r_absnl']['alt'], 'points at 3 and 13, each 5 units from the point 8', 'figure r_absnl, description')
says(FG['r_nl_a']['alt'], 'an open circle at 6 and shading to the right of 6', 'figure r_nl_a, description'); says(FG['r_nl_b']['alt'], 'a closed circle at negative 6 and shading to the left of it', 'figure r_nl_b, description')
says(FG['r_absin']['alt'], 'shaded from 4 to 10 with closed circles at both ends; each end is 3 units from 7', 'figure r_absin, description')
says(FG['r_absout']['alt'], 'shaded to the left of 4 and to the right of 10, with open circles at 4 and 10; each is 3 units from 7', 'figure r_absout, description')
says(FG['p10']['alt'], 'shaded from negative 3 to 11, with closed circles at negative 3 and at 11', 'figure p10, description')
v_ = FG['r_absv']
ok(FS['r_absv']['bounds'] == [] and v_['regions'] == [] and all(Abs(R(str(p_[0])) - 8) == p_[1] for p_ in v_['polylines'][0]['pts']) and [8, 0] in v_['polylines'][0]['pts'], 'figure r_absv: the V is the graph of y = |x - 8|')
ok(v_['hlines'][0]['y'] == 5 and [(p_['x'], p_['y']) for p_ in v_['points']] == [(3, 5), (13, 5), (8, 0)], 'figure r_absv: the line y = 5 and the points where it meets the V')
ok(v_['segs'] == [{'x1': 3, 'y1': 5, 'x2': 3, 'y2': 0}, {'x1': 13, 'y1': 5, 'x2': 13, 'y2': 0}] and v_['ticks'] == [{'x': 3, 'label': '3'}, {'x': 8, 'label': '8'}, {'x': 13, 'label': '13'}],
   'figure r_absv: the solutions are marked on the x-axis')
ok(v_['polylines'][0]['label'] == 'y = |x − 8|' and v_['hlines'][0]['label'] == 'y = 5', 'figure r_absv: the labels')
says(v_['alt'], 'absolute value of x minus 8, with its lowest point at (8, 0)', 'figure r_absv, the vertex'); says(v_['alt'], 'the horizontal line y = 5', 'figure r_absv, the line'); says(v_['alt'], 'above 3 and above 13', 'figure r_absv, the solutions')

# =====================================================================================================
# Desmos: the badges, the moves they name, and the lines the Load buttons place in the calculator
# =====================================================================================================
BADGES = {1: [], 2: [], 3: [(1, 7)], 4: [(1, 7)], 5: [(1, 3)], 6: [(1, 3)], 7: [(1, 3), (2, 6)], 8: []}
for i, html_ in CARD_BADGES.items():
    found = [(int(sh), int(mv)) for sh, mv in re.findall(r'>Desmos (\d) &middot; Move (\d+)</a>', html_)]
    ok(found == BADGES[i], 'Rule %d: its Desmos badges are %s' % (i, BADGES[i]))
    for sh, mv in found:
        ok(B.dbadge(sh, mv) in html_ and ('href="' + B.DESMOS_SHEETS[sh][1] + '#move-%d"' % mv) in html_ and ('Move %d: %s"' % (mv, B.DESMOS_MOVES[(sh, mv)])) in html_,
           'Rule %d: the badge for Desmos %d, Move %d links to that sheet and names the move' % (i, sh, mv))
ok(set(B.DESMOS_MOVES) == {(1, 2), (1, 3), (1, 7), (2, 6)}, 'Desmos: the four moves this sheet points to')
for sh, fname in ((1, 'SAT-Desmos-1-Core-Moves.html'), (2, 'SAT-Desmos-2-Next-Steps.html')):
    ok(B.DESMOS_SHEETS[sh][1].endswith('/test-prep/sat/' + fname), 'Desmos %d: the badge links to %s' % (sh, fname))
    path = os.path.join(B.ROOT, 'test-prep', 'sat', fname)
    if os.path.exists(path):                                     # the Desmos sheets sit beside this sheet in the library
        page = open(path, encoding='utf-8').read()
        moves = dict(re.findall(r'Move (\d+)</span><span class="rname">([^<]*)', page))
        ok(re.search(r'<title>(.*?)</title>', page).group(1) == B.DESMOS_SHEETS[sh][0], 'Desmos %d: the sheet title is the one the badge shows' % sh)
        for (sh2, mv), name_ in B.DESMOS_MOVES.items():
            if sh2 == sh:
                ok(moves.get(str(mv)) == name_, 'Desmos %d, Move %d is named "%s" on that sheet' % (sh, mv, name_))
says(T['R3.note'], 'Move 7 of ' + B.D1_LINK, 'Rule 3 note: the link to Desmos 1'); says(T['R5.note'], 'Move 3 of ' + B.D1_LINK, 'Rule 5 note: the link to Desmos 1')
says(T['R7.note'], 'Moves 2 and 3 of ' + B.D1_LINK + ' and Move 6 of ' + B.D2_LINK, 'Rule 7 note: the links to Desmos 1 and 2')
ok('Desmos route:' in T['legend'] and B.DZ_LEGEND in B.RULES, 'legend: the Desmos badge is explained')

def desmos_rels(lines):
    """Lines of Desmos LaTeX as (sign, left, right)."""
    out = []
    for line in lines:
        tex = line.replace('\\left|', '|').replace('\\right|', '|').replace('\\le ', '\\leq ').replace('\\ge ', '\\geq ')
        (sides, ops), = one('$' + tex + '$').read
        out.append((ops[0], sides[0], sides[1]))
    return out
def same_lines(got, want):
    return len(got) == len(want) and all(equivalent(g_, w_) for g_, w_ in zip(got, want))
LOADS = [(G[2], [('=', y, Abs(x - 6)), ('=', y, 15)], 'practice Q3'), (G[3], g4, 'practice Q4'), (G[6], [('=', y, 3 * Abs(x + 4) - 5), ('=', y, 16)], 'practice Q7'),
         (G[11], [('=', y, 2*x + 15), ('=', y, -3*x + 5)], 'practice Q12'), (Cq[1], [('=', y, Abs(x - 5)), ('=', y, 2*x + 2)], 'challenge 2'), (Cq[2], h3, 'challenge 3'),
         (Cq[4], [('=', y, Abs(2*x - 7)), ('=', y, 8)], 'challenge 5'), (Cq[5], [('>=', y, x**2 - 6*x + 4), ('<=', y, x - 2)], 'challenge 6')]
for item, want, what in LOADS:
    ok(same_lines(desmos_rels(item['desmos']), want), what + ': the Load into Desmos lines are the question\'s own')
ok([q_ for q_ in G + Cq if 'desmos' in q_] == [it_[0] for it_ in LOADS], 'Load into Desmos: on the eight questions listed here and no others')
rule4_load = re.search(r'onclick="loadDesmos\(\[(.*?)\]\)"', _cards[3]).group(1)
rule4_lines = [l_.replace('\\\\', '\\').replace('&lt;', '<').replace('&gt;', '>') for l_ in re.findall(r"'(.*?)'", rule4_load)]
ok(same_lines(desmos_rels(rule4_lines), SYS4), 'Rule 4: the Load into Desmos lines are the system of the rule')
ok(len(re.findall(r'loadDesmos\(', B.RULES)) == 1, 'rules tab: one Load into Desmos button')

# =====================================================================================================
# Layer 3: fingerprints of every piece of text (figure descriptions and labels included)
# =====================================================================================================
def _fig_text(spec):
    bits = [spec['alt'], spec.get('cap', '')]
    for key in ('points', 'labels', 'lines', 'curves', 'polylines', 'hlines', 'ticks'):
        bits += [str(e_.get('label', '')) + str(e_.get('text', '')) if isinstance(e_, dict) else str(e_) for e_ in spec.get(key, [])]
    bits += [str(s_[2]) for s_ in spec.get('spans', [])] + [str(n_) for n_ in spec.get('nums', [])]
    return ' | '.join(bits)
for name_, spec in FG.items():
    unit('FIG.' + name_, _fig_text(spec))
for item, what in [(q_, 'P%d' % (i + 1)) for i, q_ in enumerate(G)] + [(q_, 'H%d' % (i + 1)) for i, q_ in enumerate(Cq)]:
    if 'desmos' in item:
        unit(what + '.desmos', ' | '.join(item['desmos']))
unit('R4.load', ' | '.join(rule4_lines))

# ---------------------------------------------------------------- "Given:" lines restate the question: each number in one is printed in the question or in its figure
_PRINTED = re.compile(r'\d+(?:\.\d+)?')
def _printed(text):
    return _PRINTED.findall(re.sub(r'<[^>]+>', ' ', text))
FIG_OF = dict([('S%d' % (i + 1), s_.get('fig')) for i, s_ in enumerate(St)] + [('P%d' % (i + 1), q_.get('fig')) for i, q_ in enumerate(G)] + [('H%d' % (i + 1), q_.get('fig')) for i, q_ in enumerate(Cq)])
N_GIVEN = 0
for uid, text in list(UNITS.items()):
    if uid.endswith('.sol'):
        given = re.match(r'<strong>Given:</strong>(.*?)<br>', text)
        ok(given is not None, '%s opens with a Given line' % uid)
        asked = UNITS[_asked_in(uid)] + ' ' + (UNITS['FIG.' + FIG_OF[uid[:-4]]] if FIG_OF.get(uid[:-4]) else '')
        ok(set(_printed(given.group(1))) <= set(_printed(asked)), '%s: every number in the Given line is printed in the question or its figure' % uid)
        N_GIVEN += 1
ok(N_GIVEN == len(St) + len(G) + len(Cq), 'every worked step, practice question and challenge question has a Given line')

# ---------------------------------------------------------------- numbers inside sentences and figure details that the layers above did not reach
# (each was found by altering it and seeing the checker still pass; the values are computed from the givens typed above where there is something to compute)
says(T['R3.row3'], 'substitute a point that is not on the line, often $(0, 0)$', 'Rule 3, the usual test point')
ok(r3a[2].subs(x, 0) != 0 and r3b[2].subs(x, 0) != 0, 'Rule 3: (0, 0) is on neither boundary line, so it can be the test point')
says(T['R3.A'], 'shaded above. Test $(0, 0)$: $0 \\geq %d$ is true, and $(0, 0)$ is on the shaded side' % r3a[2].subs(x, 0), 'Rule 3 A, the test point')
says(T['R5.lead'], 'its distance from $0$ on the number line', 'Rule 5, a distance from zero')
says(T['R5.row1'], '$|7| = %d$ and $|-7| = %d$: both numbers are $7$ units from $0$' % (abs(7), abs(-7)), 'Rule 5, the meaning')
says(T['M10'], 'No number is both less than $-7$ and greater than $7$, so a chain such as $-7 > x > 7$ describes no numbers', 'mistake 10, the chain')
ok(solve1(x < -7, x > 7) == S.EmptySet, 'mistake 10: no number is less than -7 and greater than 7')
says(St[2]['sol'], 'a dashed line through $(0, -2)$ and $(1, 1)$, with the region above it shaded', 'step 3, the givens')
ok((3*x - 2).subs(x, 0) == -2 and (3*x - 2).subs(x, 1) == 1, 'step 3: (0, -2) and (1, 1) are on y = 3x - 2')
says(St[2]['micro']['exp'], 'so $b \\leq %d$. The boundary is included, so the greatest value is $%d$' % (m3.sup, m3.sup), 'step 3 quick check, the explanation')
says(K('B', 1)['exp'], 'At least $24$ means $24$ or more, so $n \\geq 24$', 'skill practice B1, the explanation')
says(K('B', 2)['exp'], 'No more than $60$ means $60$ or fewer, so $s \\leq 60$', 'skill practice B2, the explanation')
says(K('B', 5)['exp'], 'The boxes weigh $12b$ pounds, and the cart already holds $30$ pounds. The total can be at most $150$, so $12b + 30 \\leq 150$', 'skill practice B5, the explanation')
c3_ = solve1(b < 2 * 3 + 1); says(K('C', 3)['q'], 'The point $(3, b)$ is a solution of $y < 2x + 1$', 'skill practice C3, the question')
says(K('C', 3)['exp'], 'Substitute $x = 3$: $b < %d$. The endpoint is not included, so the greatest integer is $%d$' % (c3_.sup, c3_.sup - 1), 'skill practice C3, the explanation')
says(K('C', 7)['q'], 'In the system $y \\geq x - 2$ and $y < 5$, the point $(3, b)$ is a solution', 'skill practice C7, the question')
says(K('D', 1)['q'], '$|-12| + |5| =$', 'skill practice D1, the question'); says(K('D', 1)['exp'], '$|-12| = %d$ and $|5| = %d$, and $12 + 5 = %d$' % (abs(-12), abs(5), abs(-12) + abs(5)), 'skill practice D1, the explanation')
says(K('D', 2)['q'], 'The positive solution of $|x - 3| = 11$ is', 'skill practice D2, the question'); says(K('D', 3)['q'], 'The sum of the solutions of $|x + 9| = 2$ is', 'skill practice D3, the question')
says(K('D', 4)['q'], 'The number of solutions of $|2x - 1| = -5$ is', 'skill practice D4, the question')
says(K('D', 7)['q'], '$|x - 8|$ is the distance on the number line between', 'skill practice D7, the question')
says(K('E', 2)['exp'], '$x$ is at least $3$ units from $0$, on either side', 'skill practice E2, the explanation')
says(K('E', 3)['exp'], 'The midpoint is $%d$, and the distance from $%d$ to each endpoint is $20 - 13 = %d$' % (F(6 + 20, 2), F(6 + 20, 2), 20 - F(6 + 20, 2)), 'skill practice E3, the explanation')
says(G[0]['trap'], 'Choice C subtracts $9$ where the inequality needs it added. Choice D stops at $4x \\geq %d$ without dividing' % (15 + 9), 'practice Q1, the common mistake')
ok(F(15 - 9, 4) == F(3, 2), 'practice Q1: subtracting 9 gives choice C')
says(G[1]['sol'], 'The hourly charges total $85h$, and the truck fee adds $120$. At most $\\$600$ means that the total is less than or equal to $600$, so $85h + 120 \\leq 600$', 'practice Q2, the reasoning')
says(G[1]['stem'], '$\\$85$', 'practice Q2, the hourly rate in the story'); says(G[1]['stem'], '$\\$120$', 'practice Q2, the fee in the story'); says(G[1]['stem'], '$\\$600$', 'practice Q2, the limit in the story')
says(G[1]['trap'], 'which would mean spending at least $\\$600$', 'practice Q2, the common mistake')
says(G[4]['sol'], '<strong>The greatest integer.</strong> $%d$ is not included, so the answer is $%d$' % (g5.sup, ints(g5)[-1]), 'practice Q5, the greatest integer')
says(G[4]['trap'], 'Entering $%d$. The sign is $<$, so $%d$ itself does not satisfy the inequality' % (g5.sup, g5.sup), 'practice Q5, the common mistake in full')
says(G[6]['sol'], 'an absolute value with a $3$ in front and a $5$ subtracted', 'practice Q7, the givens'); says(G[6]['stem'], '$3|x + 4| - 5 = 16$', 'practice Q7, the equation')
says(G[7]['sol'], 'There are $x + y$ bouquets, and at least $30$ means $x + y \\geq 30$', 'practice Q8, the bouquets')
says(G[7]['sol'], 'The bouquets use $6x + 10y$ roses, and only $240$ are available, so $6x + 10y \\leq 240$', 'practice Q8, the roses')
says(G[7]['trap'], '$30$ is a number of bouquets, and $240$ is a number of roses', 'practice Q8, the common mistake')
says(G[8]['trap'], 'Rounding $%.1f$ down to $%d$. After $%d$ weeks the total is still below $\\$650$' % ((650 - 185) / 35, weeks - 1, weeks - 1), 'practice Q9, the common mistake in full')
ok(185 + 35 * (weeks - 1) < 650, 'practice Q9: one week fewer is short of the goal')
says(G[9]['sol'], 'The solutions are within $%d$ units of $%d$, so $|x - 4| \\leq 7$' % (11 - 4, F(-3 + 11, 2)), 'practice Q10, the inequality')
says(G[10]['trap'], 'Dividing $5 - k$ by $-3$ changes it to $\\dfrac{k - 5}{3}$', 'practice Q11, the sign of the fraction'); ok(same((5 - k) / -3, (k - 5) / 3), 'practice Q11: (5 - k) / (-3) is (k - 5) / 3')
says(Cq[0]['trap'], 'or leaving $-3$ out of the count. The sign next to $-3$ is $\\leq$, so $-3$ is included', 'challenge 1, the common mistake'); ok(ints(h1)[0] == -3, 'challenge 1: -3 is the least of the integers')
says(Cq[0]['extras'][1]['exp'], 'The greatest integer is $%d$' % ints(x2)[-1], 'challenge 1 extra 2, the answer in words')
says(Cq[0]['extras'][2]['exp'], 'The solution is $1 < x \\leq 4$. The endpoint $1$ is not included, so the least integer is $%d$' % ints(x2)[0], 'challenge 1 extra 3, the explanation')
says(Cq[1]['sol'], '<strong>Case 1.</strong> $x - 5 = 2x + 2$', 'challenge 2, the first case'); says(Cq[1]['sol'], '<strong>Case 2.</strong> $x - 5 = -(2x + 2)$ gives $3x = 3$, so $x = %d$' % h2[0], 'challenge 2, the second case')
says(Cq[1]['extras'][0]['exp'], 'So $%d$ is the only solution' % e1_[0], 'challenge 2 extra 1, the answer in words'); says(Cq[1]['extras'][2]['exp'], 'So $%d$ is the only solution' % e3_[0], 'challenge 2 extra 3, the answer in words')
says(Cq[2]['sol'], '$(6, 2)$ is on both lines: $-6 + 8 = 2$ and $\\dfrac{1}{3}(6) = 2$', 'challenge 3, the check')
says(Cq[3]['sol'], 'a total of $80$ items, and sales of at least $\\$500$', 'challenge 4, the givens'); says(Cq[3]['sol'], 'With $y$ bowls, there are $80 - y$ tacos', 'challenge 4, one variable')
says(Cq[3]['trap'], 'The total of $80$ items is an equation', 'challenge 4, the common mistake')
says(Cq[4]['trap'], 'Zero is an integer, and it is inside the interval, so the count starts at $%d$' % ints(h5)[0], 'challenge 5, where the count starts')
says(Cq[6]['stem'], 'what is the least possible value of $(x - y)^2$', 'challenge 7, the question'); says(Cq[6]['trap'], 'A square is smallest when the number being squared is closest to $0$', 'challenge 7, the reason')
says(T['TAB3_TOOLBAR'], 'You can enter fractions as 3/2 or 1.5; both are accepted', 'skill practice toolbar, the example of a fraction'); ok(F(3, 2) == F('1.5'), 'skill practice toolbar: 3/2 is 1.5')
says(T['TAB4_INTRO'], 'uses one of the starred rules from tab 1', 'practice intro, the tab of the rules')
# figures
says(FG['r_nl_a']['alt'], 'an open circle at 6 and shading to the right of 6: the solutions of x greater than 6', 'figure r_nl_a, description')
says(FG['r_nl_b']['alt'], 'a closed circle at negative 6 and shading to the left of it: the solutions of x less than or equal to negative 6', 'figure r_nl_b, description')
ok(FS['r_nl_a']['nums'] == [2, 4, 6, 8, 10] and FS['r_nl_b']['nums'] == [-10, -8, -6, -4, -2] and FS['r_absin']['nums'] == [4, 7, 10] == FS['r_absout']['nums'] and FS['p10']['nums'] == list(range(-5, 14, 2)),
   'number lines: the printed numbers')
for name_, spec in FG.items():
    if spec.get('nl'):
        ok(set(spec['nums']) <= set(spec['ticks']) and all(e_[0] in spec['ticks'] for e_ in spec['ends']), 'figure %s: every printed number and every endpoint sits on a tick mark' % name_)
    ok(all(p_.get('open', 1) == 1 for p_ in spec.get('points', [])), 'figure %s: an open point is marked with 1' % name_)
    for key, lo_, hi_ in (('nudge', 'xmin', 'xmax'), ('ynudge', 'ymin', 'ymax')):
        for num_ in (spec.get('grid') or {}).get(key, {}):
            ok(int(num_) != 0 and int(num_) % spec['grid']['label'] == 0 and spec[lo_] < int(num_) < spec[hi_], 'figure %s: the moved axis number %s is one the grid prints' % (name_, num_))
says(FG['r_half1']['alt'], 'a solid line through (0, %d) and (%d, 0), with the region above the line shaded' % (r3a[2].subs(x, 0), solve(r3a[2], x)[0]), 'figure r_half1, the intercepts')
says(FG['r_half2']['alt'], 'a dashed line through (0, %d) and (%d, 0), with the region below the line shaded and an open circle at the point (1, 2) on the line' % (r3b[2].subs(x, 0), solve(r3b[2], x)[0]), 'figure r_half2, the intercepts')
ok(r3b[2].subs(x, 1) == 2, 'figure r_half2: (1, 2) is on the boundary line')
says(FG['r_corner']['alt'], 'two solid lines that cross at (2, 8); the region below both lines is shaded, and (2, 8) is its highest point', 'figure r_corner, the description in full')
says(FG['r_half1']['alt'], 'the graph of y greater than or equal to one half x minus 1: a solid line', 'figure r_half1, the inequality in words'); ok(r3a == ('>=', y, x / 2 - 1), 'figure r_half1 shows y >= x/2 - 1')
says(FG['r_half2']['alt'], 'the graph of y less than negative 2 x plus 4: a dashed line', 'figure r_half2, the inequality in words'); ok(r3b == ('<', y, -2*x + 4), 'figure r_half2 shows y < -2x + 4')
ok(FG['r_absv']['hlines'][0]['cls'] == 'ln2' and FG['r_absnl']['ticks'] == [3, 8, 13], 'figures r_absv and r_absnl: the line style and the tick marks')

def fingerprint(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()[:8]

FINGERPRINTS = {
    'intro': '9e54e590', 'legend': '19423887', 'R1.name': '1829bd6c', 'R1.lead': 'e55e953f', 'R1.row1': '386c8870', 'R1.row2': '834fc6a7',
    'R1.row3': '8bd5b1ba', 'R1.row4': '3e5d4b18', 'R1.row5': '062e1946', 'R1.row6': '89bc15d1', 'R1.row7': '55b4555f', 'R1.A': '50458787',
    'R1.B': 'fa5d25a1', 'R1.C': '4a68e997', 'R1.D': '846cfa56', 'R1.note': '04f30cc6', 'R2.name': 'de1ff1e8', 'R2.lead': '37c2efa5',
    'R2.row1': '5499da0b', 'R2.row2': 'c6d51c0e', 'R2.row3': 'a1d38c3e', 'R2.row4': '124c5434', 'R2.row5': '707debb0', 'R2.row6': '9d0a3cb7',
    'R2.row7': 'd2086f70', 'R2.A': 'cc413e67', 'R2.B': '7fcc0c34', 'R2.C': '93e7f4d4', 'R2.D': 'd170fb20', 'R2.note': '8eb333e2',
    'R3.name': '2df72df3', 'R3.lead': '89359dff', 'R3.row1': '2af3b5ca', 'R3.row2': 'c326e54c', 'R3.row3': '6bbc71ba', 'R3.row4': '3c3d9f24',
    'R3.row5': '9709b6c1', 'R3.A': '3e58401f', 'R3.B': 'd8f097b9', 'R3.C': 'cb31ebfb', 'R3.D': '6b21a877', 'R3.note': '69a7f879',
    'R4.name': '6504d066', 'R4.lead': '44fd5ff7', 'R4.row1': '18d477a5', 'R4.row2': '282349b5', 'R4.row3': '842ff354', 'R4.row4': '2cd4e37e',
    'R4.row5': '8f19409a', 'R4.row6': '24c4e6a6', 'R4.A': 'e407fe5b', 'R4.B': 'a5a50337', 'R4.C': 'e66f97c9', 'R4.D': 'a9ce5cc5',
    'R4.dz1': '62d56413', 'R4.dz2': 'd542069d', 'R4.try1': '5473477c', 'R4.note': '0c81b13a', 'R5.name': '297501d8', 'R5.lead': '24a5dd7c',
    'R5.row1': '23d38367', 'R5.row2': '750b66e0', 'R5.row3': 'f86aeb45', 'R5.row4': '9fefaba5', 'R5.row5': '36a8748d', 'R5.row6': 'd2d8ec0c',
    'R5.A': '0a3a67a2', 'R5.B': '02b77223', 'R5.C': '31d08751', 'R5.D': '5351dbb9', 'R5.note': '99df3057', 'R6.name': '1d55d4ff',
    'R6.lead': '7e347aca', 'R6.row1': 'bf015e19', 'R6.row2': '7437d332', 'R6.row3': '5b227c14', 'R6.row4': 'f8b84578', 'R6.row5': '99b5e089',
    'R6.row6': 'ae31275c', 'R6.A': '93f34d63', 'R6.B': '2a592b2e', 'R6.C': '3ec22593', 'R6.D': 'fbb03d1f', 'R6.E': 'edfb011d',
    'R6.note': 'bb5a9f53', 'R7.name': '1029ac5b', 'R7.lead': '219d847b', 'R7.row1': '60007c55', 'R7.row2': '148142a3', 'R7.row3': '94dc7da6',
    'R7.row4': 'fc5bb674', 'R7.row5': 'c21ae077', 'R7.A': '092f0344', 'R7.B': 'c4e73290', 'R7.C': 'cfe5cf10', 'R7.note': 'a1a702b7',
    'R8.name': '06b2c26d', 'R8.lead': '94af19a9', 'R8.row1': '6671b914', 'R8.row2': '8300e5b1', 'R8.row3': '1c4c0699', 'R8.row4': 'd5e4daac',
    'R8.row5': 'a8b55489', 'R8.row6': '46343b91', 'R8.A': '6f72312b', 'R8.B': '4ccec829', 'R8.C': '5c8563f6', 'R8.note': '372514fe',
    'mistakes.intro': 'df21038d', 'M1': 'b67e27cf', 'M2': '85536f52', 'M3': '49861f79', 'M4': 'adfbf749', 'M5': '406ecc78',
    'M6': '5c451cbc', 'M7': '54908541', 'M8': 'f1653169', 'M9': '6800a584', 'M10': 'c548fd10', 'M11': 'caf4d547',
    'S1.name': 'a3b5404f', 'S1.rule': '768da488', 'S1.say': 'd1dc9fdf', 'S1.prob': 'e112dfa7', 'S1.sol': '58153b88', 'S1.trap': '54ebd60a',
    'S1.micro.q': '5a4fadb2', 'S1.micro.exp': 'cde8f1dd', 'S2.name': 'b78cf87e', 'S2.rule': '6e2a21e1', 'S2.say': '5752c50a', 'S2.prob': 'f0ae6f8b',
    'S2.sol': 'ce0a9cf9', 'S2.trap': '1e5e60ce', 'S2.micro.q': '0456b514', 'S2.micro.exp': '26f980ff', 'S3.name': '749c99b1', 'S3.rule': '30a4c9dc',
    'S3.say': 'c73ec172', 'S3.prob': '37f1a216', 'S3.sol': '6e188a59', 'S3.trap': '66a0f57d', 'S3.micro.q': 'b781b23a', 'S3.micro.exp': 'd127753e',
    'S4.name': 'bde9a973', 'S4.rule': '0d969ec1', 'S4.say': 'cc9988b9', 'S4.prob': '6e887a6a', 'S4.sol': 'a638261c', 'S4.trap': '5cc95363',
    'S4.micro.q': 'e570cd11', 'S4.micro.exp': '23fa3bd9', 'S5.name': '5cf43114', 'S5.rule': '3c55c0ee', 'S5.say': '9fe0bb79', 'S5.prob': '73578a9c',
    'S5.sol': '6bc72e8a', 'S5.trap': '989c7f0e', 'S5.micro.q': 'f9faac09', 'S5.micro.exp': '51805563', 'S6.name': 'f5fb30be', 'S6.rule': 'f43e8188',
    'S6.say': 'ef063617', 'S6.prob': 'bc9ce6f1', 'S6.sol': '20543333', 'S6.trap': 'd2516b18', 'S6.micro.q': '1d632f76', 'S6.micro.exp': 'b3143e3c',
    'S7.name': 'afc15936', 'S7.rule': '9e983af7', 'S7.say': 'f22294c8', 'S7.prob': 'a925412a', 'S7.sol': 'd19ee3dc', 'S7.trap': '31216394',
    'S7.micro.q': '33e4409e', 'S7.micro.exp': 'e188f645', 'S8.name': '4d65b0bb', 'S8.rule': 'c78733e2', 'S8.say': 'a8df15fa', 'S8.prob': 'd2e6a1ce',
    'S8.sol': '3ae8ca31', 'S8.trap': '9ffea936', 'S8.micro.q': '6c93bc37', 'S8.micro.exp': '9208ef87', 'KA.sec': '0a757bce', 'KA1.q': '629b00da',
    'KA1.exp': '00afb09f', 'KA2.q': 'f8b83add', 'KA2.exp': 'a4ef5f9e', 'KA3.q': '8dfc8f26', 'KA3.exp': 'cc9ff14a', 'KA4.q': '158829cb',
    'KA4.exp': 'e84a2e38', 'KA4.opt0': 'd1fa0e2b', 'KA4.opt1': 'ebbbb299', 'KA4.opt2': 'f540456e', 'KA4.opt3': 'b99ba102', 'KA5.q': 'ac152d53',
    'KA5.exp': '17d6f31e', 'KA6.q': '03db34a1', 'KA6.exp': 'c07cab3d', 'KA7.q': '7debc1b9', 'KA7.exp': '9cd53bdd', 'KB.sec': 'b9f728c3',
    'KB1.q': 'bdd03ab1', 'KB1.exp': '5aa9e9a1', 'KB1.opt0': 'be701da4', 'KB1.opt1': 'eb8b6b09', 'KB1.opt2': 'a3499b5b', 'KB1.opt3': 'f421f5ef',
    'KB2.q': '3794b755', 'KB2.exp': '26e2475b', 'KB2.opt0': 'a241e12f', 'KB2.opt1': '40c49444', 'KB2.opt2': '77d1f931', 'KB2.opt3': 'a0b94e76',
    'KB3.q': '01e7bf68', 'KB3.exp': 'c792101b', 'KB4.q': 'e727a180', 'KB4.exp': '0a260b54', 'KB5.q': '42014e12', 'KB5.exp': 'ed1dafc7',
    'KB5.opt0': 'b17c1c86', 'KB5.opt1': '29699d1c', 'KB5.opt2': '7d452c7c', 'KB5.opt3': 'dd59f3e8', 'KC.sec': 'bf48c4a7', 'KC1.q': 'b9e37411',
    'KC1.exp': '059f459c', 'KC1.opt0': '30528e97', 'KC1.opt1': 'bea1bc78', 'KC1.opt2': '57b0ddb9', 'KC1.opt3': '2e667c6f', 'KC2.q': '442ee0e9',
    'KC2.exp': '38d697e9', 'KC2.opt0': '951889f0', 'KC2.opt1': 'a699722c', 'KC2.opt2': '62c9872d', 'KC2.opt3': 'fae57534', 'KC3.q': 'a7f37591',
    'KC3.exp': '395b11eb', 'KC4.q': '9bfb14dd', 'KC4.exp': '04426f44', 'KC4.opt0': '49100d57', 'KC4.opt1': 'af3afbbf', 'KC4.opt2': '385f9d29',
    'KC4.opt3': 'd1a8d355', 'KC5.q': 'c4e60d67', 'KC5.exp': '11dc7d1d', 'KC6.q': 'a89b904a', 'KC6.exp': '1acf585e', 'KC6.opt0': '120a4e49',
    'KC6.opt1': 'd1f76b92', 'KC6.opt2': 'd52b1743', 'KC6.opt3': 'b8c79560', 'KC7.q': '86ec0233', 'KC7.exp': '71d120dc', 'KD.sec': 'a2696c2b',
    'KD1.q': '81706c95', 'KD1.exp': '88c1b5c8', 'KD2.q': 'a5a37d3c', 'KD2.exp': '887259e9', 'KD3.q': '75fe318a', 'KD3.exp': '7cf00c62',
    'KD4.q': 'dfd4d443', 'KD4.exp': 'bef2dcb9', 'KD5.q': 'ad66b3f0', 'KD5.exp': '2847c655', 'KD6.q': '6f11e6bc', 'KD6.exp': '689e8871',
    'KD7.q': 'd993d9fa', 'KD7.exp': '44b991f7', 'KD7.opt0': '862e7cb8', 'KD7.opt1': '04059783', 'KD7.opt2': '8ea9fe88', 'KD7.opt3': '5a90938e',
    'KE.sec': '71642e76', 'KE1.q': '85b1abcf', 'KE1.exp': 'fb78c956', 'KE2.q': '20d9e1ef', 'KE2.exp': 'd24d6a6e', 'KE2.opt0': '863c816b',
    'KE2.opt1': '1c375a52', 'KE2.opt2': 'a0677bfe', 'KE2.opt3': 'ce007a9b', 'KE3.q': '7855a6de', 'KE3.exp': '477d4f8e', 'KE4.q': '19fb6959',
    'KE4.exp': 'cfd8678d', 'KE5.q': 'd3b3758b', 'KE5.exp': 'aad0ab55', 'KE6.q': '26d31786', 'KE6.exp': '4e3ea7b0', 'KF.sec': '49c6e1d4',
    'KF1.q': '64dc6948', 'KF1.exp': '0ca91af0', 'KF2.q': '864647ea', 'KF2.exp': '322ecc1f', 'KF3.q': '9c3b8f8a', 'KF3.exp': 'a3d70690',
    'KF4.q': '756ecc5e', 'KF4.exp': '7e5a1ae7', 'KF5.q': '427fa8d6', 'KF5.exp': '8c10a64d', 'P1.stem': '14e174b1', 'P1.sol': 'e195e2cd',
    'P1.trap': '63a15556', 'P1.opt0': 'b99ba102', 'P1.opt1': 'f540456e', 'P1.opt2': 'f0b6d850', 'P1.opt3': '5cbcc1d0', 'P2.stem': '01613129',
    'P2.sol': '680fd06f', 'P2.trap': 'a7b6e130', 'P2.opt0': '7b7b0016', 'P2.opt1': '3d576cd9', 'P2.opt2': 'ade2743a', 'P2.opt3': '26011131',
    'P3.stem': '15457352', 'P3.sol': '2b4be957', 'P3.trap': 'c88a8d80', 'P3.label': '71986b06', 'P4.stem': 'ef13b73d', 'P4.sol': '70b8ea19',
    'P4.trap': 'aab06577', 'P4.opt0': '2679df87', 'P4.opt1': '77a509a3', 'P4.opt2': '18668fe4', 'P4.opt3': 'cf6ffa97', 'P5.stem': '15b0d130',
    'P5.sol': '7b859c09', 'P5.trap': '8048ee81', 'P5.label': '71986b06', 'P6.stem': 'ed1a6138', 'P6.sol': '56857f1c', 'P6.trap': 'ac94111f',
    'P6.opt0': 'd5581719', 'P6.opt1': '20f3e7f3', 'P6.opt2': 'f604b796', 'P6.opt3': '8c3508ad', 'P7.stem': 'ce7c58e3', 'P7.sol': '4cb3917b',
    'P7.trap': '6bfccf99', 'P7.label': '86234af8', 'P8.stem': 'd47530ef', 'P8.sol': '983a13b2', 'P8.trap': 'bcd38ca1', 'P8.opt0': 'b9f7b9a7',
    'P8.opt1': '46cd7acb', 'P8.opt2': '67946c31', 'P8.opt3': 'e0aa7940', 'P9.stem': 'a57c85f1', 'P9.sol': '0815fd79', 'P9.trap': '3135339c',
    'P9.label': '1e491db5', 'P10.stem': '36aad7f8', 'P10.sol': '07f13fc8', 'P10.trap': '15f0f77e', 'P10.opt0': '166bc646', 'P10.opt1': '11d2dd07',
    'P10.opt2': 'e2d65a5c', 'P10.opt3': '8c9dbc82', 'P11.stem': '98ef578d', 'P11.sol': '72c7a2f1', 'P11.trap': '889718f8', 'P11.label': '71dec622',
    'P12.stem': 'ca5c00cd', 'P12.sol': '4e65ae63', 'P12.trap': '78d23436', 'P12.label': '0120af06', 'H1.stem': '41c14fe5', 'H1.sol': '6e75fb26',
    'H1.trap': 'a5a80f25', 'H1.label': '900f4d5b', 'H1.xintro': '1cdf49b0', 'H1.x1.q': '03b15ee9', 'H1.x1.exp': '4250bc33', 'H1.x2.q': 'dca3d934',
    'H1.x2.exp': '6935d1a1', 'H1.x3.q': 'dd4ab997', 'H1.x3.exp': 'ae374387', 'H2.stem': 'e2e67cea', 'H2.sol': '4ccd9975', 'H2.trap': '1d8f238b',
    'H2.label': '71986b06', 'H2.xintro': 'b8edb270', 'H2.x1.q': 'eb42b582', 'H2.x1.exp': '3e4ea57e', 'H2.x2.q': '81f2959b', 'H2.x2.exp': '8cd7eb57',
    'H2.x3.q': 'd6b6a655', 'H2.x3.exp': '8828d84c', 'H3.stem': '2041878f', 'H3.sol': '76886c9d', 'H3.trap': 'f8b6b7f9', 'H3.label': '66bbc081',
    'H4.stem': '248c25ae', 'H4.sol': '4689275d', 'H4.trap': 'e247b892', 'H4.label': '1d7e2f96', 'H5.stem': '1a9df234', 'H5.sol': '6a880591',
    'H5.trap': '60ed574e', 'H5.label': '900f4d5b', 'H6.stem': '8480a3a7', 'H6.sol': 'fc01d76e', 'H6.trap': 'e6d4cd3d', 'H6.label': '0120af06',
    'H7.stem': '1139897c', 'H7.sol': '46c0d722', 'H7.trap': 'f1fb53d5', 'H7.label': '67c1196f', 'X1.q': 'ca55edbf', 'X1.exp': 'c83088d8',
    'X1.opt0': 'c544096b', 'X1.opt1': '8d59425d', 'X1.opt2': '4ae8fd28', 'X1.opt3': 'c192d5b6', 'X2.q': '08584ce3', 'X2.exp': '13ecaccc',
    'X2.opt0': '86bfad8f', 'X2.opt1': '44bc4832', 'X2.opt2': 'af3afbbf', 'X2.opt3': '6b8dbe18', 'X3.q': 'b9a70615', 'X3.exp': '8d114c38',
    'X3.opt0': '9736c745', 'X3.opt1': '1d2a6432', 'X3.opt2': '70a22eab', 'X3.opt3': '18965a1c', 'TAB2_INTRO': '5fd3ba17', 'TAB3_TOOLBAR': '5d19e704',
    'TAB4_INTRO': 'cfae54a7', 'TAB5_INTRO': 'b55c0fa7', 'TAKEAWAY_PROMPT': '4fd251a2', 'FIG.r_nl_a': '90d2fd3a', 'FIG.r_nl_b': '720482be', 'FIG.r_half1': '0f24bbed',
    'FIG.r_half2': 'c2fc0912', 'FIG.r_system': '18416cae', 'FIG.r_absnl': '16dc3c17', 'FIG.r_absv': '5f873204', 'FIG.r_absin': '4bf6233c', 'FIG.r_absout': 'd30ac0c3',
    'FIG.r_corner': '1022a604', 'FIG.r_parab': '413196c4', 'FIG.s3': '4e15aa07', 'FIG.s7': '71ed4dda', 'FIG.p6': '59008dc5', 'FIG.p10': 'f91fc7d3',
    'FIG.c3': '7e4ac2ce', 'FIG.c6': 'cc28f808', 'P3.desmos': '3c2c58d8', 'P4.desmos': '4baf8aec', 'P7.desmos': '1218d765', 'P12.desmos': '727a2ffd',
    'H2.desmos': 'cd9dc205', 'H3.desmos': '6988843a', 'H5.desmos': 'e32a2f3f', 'H6.desmos': '6619f8f2', 'R4.load': 'ffbc8349',
}

if '--fingerprints' in sys.argv:
    print('FINGERPRINTS = {')
    row = []
    for uid, text in UNITS.items():
        row.append("'%s': '%s'" % (uid, fingerprint(text)))
        if len(row) == 6:
            print('    ' + ', '.join(row) + ','); row = []
    if row:
        print('    ' + ', '.join(row) + ',')
    print('}')
    sys.exit(0)

if not os.environ.get('VERIFY_NO_FINGERPRINTS'):
    ok(sorted(FINGERPRINTS) == sorted(UNITS), 'fingerprints: one for every piece of text (missing: %s; extra: %s)' % (sorted(set(UNITS) - set(FINGERPRINTS))[:6], sorted(set(FINGERPRINTS) - set(UNITS))[:6]))
    for uid, text in UNITS.items():
        ok(FINGERPRINTS.get(uid) == fingerprint(text), 'the text of %s changed since it was last checked: re-check its numbers, then run with --fingerprints and paste the new table' % uid)

print('verify_inequalities.py: all %d checks passed (%d statements read from the page, %d operation words followed, %d pieces of text)' % (n_checks, N_STATEMENTS, N_OPS, len(UNITS)))
