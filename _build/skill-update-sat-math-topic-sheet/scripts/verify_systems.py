#!/usr/bin/env python3
"""Answer-key recomputations for SAT Math: Systems of Equations (needs sympy).
Run: python3 verify_systems.py   -> prints the number of checks; exits non-zero on any failure.

Layers, so that a number cannot change in build_systems.py without this script noticing:

1. ANSWERS AND TAGGED WRONG ANSWERS. Every question's system is typed again here (plain text, read by this file's own
   small reader, not the page's), solved with sympy, and compared with what the builder stores: the accepted typed forms,
   the index of the correct choice and the choice strings. Each multiple-choice item has one correct choice and three
   that are not. Every wrong answer that carries a mistake tag is recomputed too, from a short recipe typed here for
   that mistake (the other variable, a sign left off, an equation with one faulty step), so a tag says what its
   answer really comes from.
2. STATEMENTS. Every equation printed in a rule, a solution, an explanation or a common mistake is read from the page
   text itself, turned into sympy, and tested for the unit it stands in:
     - a statement with numbers only has to be true (or false, where the text says "which is false");
     - a statement with letters has to be true for the values that unit leads to (CTX), or be one of the unit's lines
       (the same line as one typed here), or an identity.
   The few lines that cannot be tested this way (a rule stated with general letters, an equation shown as a mistake)
   are listed word for word in GENERAL and WRONG_ON_PURPOSE; the second kind is tested to be false.
   The stacked additions and subtractions are added and subtracted again. The operation words ("Multiply the first
   equation by 3", "Divide by 5") are applied to the equations they name.
3. FIGURES, DESMOS, TAGS, BALANCE. Each graph is compared with its equations typed here, and no line may run through an
   axis number. Each Load into Desmos list is compared with the unit's equations, and a slider never starts on the
   answer. Each Desmos badge is compared with the move it names. Every question has a skill id and every wrong choice a
   mistake id. The correct choice is spread over A to D and is not usually the longest choice.
4. FINGERPRINTS. A short fingerprint of every piece of text, taken when it was last read and checked. If you edit a
   sentence, re-check its numbers, then print a new table with `python3 verify_systems.py --fingerprints` and paste it
   over FINGERPRINTS below. (VERIFY_NO_FINGERPRINTS=1 skips this layer; the planted-error test uses that to measure
   the other layers.)"""
import hashlib, json, math, os, re, sys
from sympy import Symbol, Rational as R, simplify, expand, Eq, linsolve, S, Poly, Matrix, nsimplify

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_systems as B

n_checks = 0
FAILS = []
LIST_ALL = '--list' in sys.argv            # print every failure instead of stopping at the first (for use while editing the sheet)
def ok(cond, what):
    global n_checks
    n_checks += 1
    if LIST_ALL and not bool(cond):
        FAILS.append(what); print('FAILED: ' + what)
        return
    assert bool(cond), 'FAILED: ' + what


class _Sym(dict):
    def __missing__(self, k):
        self[k] = Symbol(k)
        return self[k]
SYM = _Sym()
x, y = SYM['x'], SYM['y']


# =====================================================================================================
# The page, cut into units. Each unit is one place a student reads: a rule's text, one example, one
# common mistake, one worked step, its quick check, one question.
# =====================================================================================================
UNITS = {}          # unit id -> text
ORDER = []
def unit(uid, text):
    assert uid not in UNITS, uid
    UNITS[uid] = text
    ORDER.append(uid)

def _strip(html):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html)).strip()

_rules, _mist = B.RULES.split('<div class="ref-h">Common mistakes and what to check</div>')
_parts = re.split(r'(?=<div class="ref-rule(?: ess)?">)', _rules)
unit('R0', _parts[0])
for _p in _parts[1:]:
    _n = re.search(r'</span>Rule (\d+)</span>|<span class="rtag">Rule (\d+)</span>', _p)
    _n = _n.group(1) or _n.group(2)
    _ex = re.findall(r'<div class="ref-ex"><span class="exlab">Example ([A-Z])</span>(.*?)</div>', _p, flags=re.S)
    _rest = re.sub(r'<div class="ref-ex"><span class="exlab">Example [A-Z]</span>.*?</div>', ' ', _p, flags=re.S)
    unit('R' + _n, _rest)
    for _l, _t in _ex:
        unit('R%s%s' % (_n, _l), _t)
N_RULES = len(_parts) - 1
for _m in re.finditer(r'<div class="ref-case">.*?<span class="rtag">Common mistake (\d+)</span><span class="rname">(.*?)</span></div><div class="ref-ex">(.*?)</div></div>', _mist, flags=re.S):
    unit('M' + _m.group(1), _m.group(2) + ' || ' + _m.group(3))
N_MIST = sum(1 for u in UNITS if u.startswith('M'))
unit('M0', re.sub(r'<div class="ref-case">.*', '', _mist, flags=re.S))

OPTS = {}           # unit id -> the answer choices, as printed
def _q_text(it, keys):
    return ' || '.join(str(it[k]) for k in keys if it.get(k) is not None)

ITEMS = {}          # unit id -> the builder's dict for that question
for _i, _s in enumerate(B.STEPS):
    unit('S%d' % (_i + 1), _q_text(_s, ('name', 'rule', 'say', 'prob', 'sol', 'trap')))
    unit('S%dq' % (_i + 1), _q_text(_s['micro'], ('q', 'label', 'exp')))
    ITEMS['S%d' % (_i + 1)] = _s; ITEMS['S%dq' % (_i + 1)] = _s['micro']
for _sec in B.FLUENCY:
    _L = _sec['sec'][0]
    unit('F' + _L, _q_text(_sec, ('sec', 'note', 'intro')))
    for _j, _it in enumerate(_sec['items']):
        unit('%s%d' % (_L, _j + 1), _q_text(_it, ('q', 'label', 'exp')))
        ITEMS['%s%d' % (_L, _j + 1)] = _it
for _i, _q in enumerate(B.GAUNTLET):
    unit('P%d' % (_i + 1), _q_text(_q, ('stem', 'label', 'sol', 'trap')))
    ITEMS['P%d' % (_i + 1)] = _q
for _i, _q in enumerate(B.CHALLENGE):
    unit('Ch%d' % (_i + 1), _q_text(_q, ('stem', 'label', 'sol', 'trap', 'extrasIntro')))
    ITEMS['Ch%d' % (_i + 1)] = _q
    for _j, _e in enumerate(_q.get('extras', [])):
        unit('Ch%d%s' % (_i + 1, 'abc'[_j]), _q_text(_e, ('q', 'label', 'exp')))
        ITEMS['Ch%d%s' % (_i + 1, 'abc'[_j])] = _e
for _i, _q in enumerate(B.EXIT):
    unit('X%d' % (_i + 1), _q_text(_q, ('q', 'exp')))
    ITEMS['X%d' % (_i + 1)] = _q
for _k in ('TAB2_INTRO', 'TAB3_TOOLBAR', 'TAB4_INTRO', 'TAB5_INTRO', 'TAKEAWAY_PROMPT'):
    unit(_k, getattr(B, _k))
for _u, _it in ITEMS.items():
    _o = _it.get('opts') or _it.get('options')
    if _o:
        OPTS[_u] = list(_o)
QUESTIONS = [u for u in ORDER if u in ITEMS and not (u[0] == 'S' and not u.endswith('q'))]      # everything a student answers


# =====================================================================================================
# A small reader for the math on the page (LaTeX to sympy).
# =====================================================================================================
class Unreadable(Exception):
    pass

def _prep(s_):
    for old, new in (('\\left', ''), ('\\right', ''), ('{,}', ''), ('\\,', ' '), ('&nbsp;', ' '), ('\\cdot', '*'), ('\\div', '/'), ('\\times', '*'),
                     ('\\neq', ' != '), ('\\$', ''), ('−', '-')):
        s_ = s_.replace(old, new)
    while True:
        s2 = re.sub(r'\\[dt]?frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}', r'((\1)/(\2))', s_)
        if s2 == s_:
            break
        s_ = s2
    if '\\' in s_ or '{' in s_ or '}' in s_:
        raise Unreadable(s_)
    return s_

_TOK = re.compile(r'\s*(?:(\d+\.\d+|\d+)|([A-Za-z])|([-+*/()]))')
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
    """expr := term (+|- term)* ; term := unary ((*|/) unary | value-without-sign)* ; unary := -unary | atom"""
    def __init__(self, toks):
        self.t, self.i = toks, 0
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
            elif kind in ('num', 'let') or (kind, tx_) == ('op', '('):
                v = v * self.atom()                                    # implicit multiplication
            else:
                return v
    def unary(self):
        if self.peek() == ('op', '-'):
            self.take(); return -self.unary()
        if self.peek() == ('op', '+'):
            self.take(); return self.unary()
        return self.atom()
    def atom(self):
        kind, tx_ = self.take()
        if kind == 'num':
            return R(tx_)
        if kind == 'let':
            return SYM[tx_]
        if (kind, tx_) == ('op', '('):
            v = self.expr()
            if self.take() != ('op', ')'):
                raise Unreadable('missing )')
            return v
        raise Unreadable('unexpected %r' % (tx_,))

def read(tex):
    """One expression from the page, as sympy."""
    rd = _Reader(_tokens(_prep(tex)))
    v = rd.expr()
    if rd.i != len(rd.t):
        raise Unreadable('left over: %r' % (rd.t[rd.i:],))
    return v

MATH = re.compile(r'\$\$(.*?)\$\$|\$((?:\\.|[^$\\])+?)\$', re.S)
_REL = re.compile(r'(!=|=)')
_FALSE = re.compile(r'(?:, which is false| is false)')

class Statement:
    def __init__(self, piece, sides, ops, false=False):
        self.piece, self.sides, self.ops, self.false = piece, sides, ops, false
        self.unreadable, self.read = None, None
        self.letters = bool(re.search(r'[A-Za-z]', re.sub(r'\\[A-Za-z]+', '', piece)))     # letters can cancel when a side is simplified, so look at the text
        try:
            self.read = [read(sd) for sd in sides]
        except Unreadable as err:
            self.unreadable = str(err)

def _split(piece):
    """A formula as (sides, ops), or None when it states nothing (no relation sign, or a side is missing as in "$x =$")."""
    flat = piece.replace('\\neq', ' != ')
    bits = _REL.split(flat)
    sides, ops = [bt.strip() for bt in bits[0::2]], bits[1::2]
    if not ops or any(sd == '' for sd in sides):
        return None
    return sides, ops

def statements(text):
    """The equations in a text, in reading order. A stacked sum is left to the stack check."""
    out = []
    text = re.sub(r'\$\$\\begin\{array\}.*?\\end\{array\}\$\$', ' ', text, flags=re.S)
    for mt in MATH.finditer(text):
        piece = mt.group(1) or mt.group(2)
        sp = _split(piece)
        if sp is None:
            continue
        out.append(Statement(piece, sp[0], sp[1], bool(_FALSE.match(text[mt.end():mt.end() + 20]))))
    return out



# =====================================================================================================
# Layer 1: every system typed again in plain text, solved here, and compared with the builder.
# =====================================================================================================
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication, split_symbols
_TR = standard_transformations + (split_symbols, implicit_multiplication)
_LOCAL = {ch: SYM[ch] for ch in 'abcdefghijklmnopqrstuvwxyz'}

def pe(text):
    """An expression typed here in plain text ('3x + 2y', '1/2 x', '14(x + y)'), exact."""
    return nsimplify(parse_expr(text, local_dict=_LOCAL, transformations=_TR), rational=True)

def peq(text):
    """An equation typed here, as (left, right)."""
    left, right = text.split('=')
    return pe(left), pe(right)

def lines_of(text):
    return [peq(t) for t in text.split(';')]

def coeffs(eq, vs):
    """a, b, c of a line a*v1 + b*v2 = c."""
    ex = expand(eq[0] - eq[1])
    a, b = ex.coeff(vs[0]), ex.coeff(vs[1])
    c = -simplify(ex - a * vs[0] - b * vs[1])
    ok(not (c.free_symbols & set(vs)), 'a line in %s and %s: %s' % (vs[0], vs[1], eq))
    return a, b, c

def count_solutions(lns, vs):
    (a1, b1, c1), (a2, b2, c2) = coeffs(lns[0], vs), coeffs(lns[1], vs)
    if simplify(a1 * b2 - a2 * b1) != 0:
        return 1
    return 'inf' if simplify(a1 * c2 - a2 * c1) == 0 and simplify(b1 * c2 - b2 * c1) == 0 else 0

def solve_unique(lns, unknowns):
    sol = linsolve([l - r for l, r in lns], list(unknowns))
    ok(len(sol) == 1 and not next(iter(sol)).free_symbols, 'one solution for %s' % (lns,))
    return dict(zip(unknowns, next(iter(sol))))

def proportional(e1, e2):
    """Are two equations the same line (one is a nonzero multiple of the other)?"""
    d1, d2 = expand(e1[0] - e1[1]), expand(e2[0] - e2[1])
    if d1 == 0 or d2 == 0:
        return d1 == d2
    syms = sorted(d1.free_symbols | d2.free_symbols, key=str)
    if not syms:
        return False
    try:
        p1, p2 = Poly(d1, *syms), Poly(d2, *syms)
    except Exception:
        return False
    t1, t2 = dict(p1.terms()), dict(p2.terms())
    if set(t1) != set(t2):
        return False
    ratios = {simplify(t1[k] / t2[k]) for k in t1}
    return len(ratios) == 1 and not next(iter(ratios)).free_symbols

def same_sides(e1, e2):
    """The same equation, side by side (no multiple allowed)."""
    return simplify(expand(e1[0] - e2[0])) == 0 and simplify(expand(e1[1] - e2[1])) == 0


class E:
    """A recipe: one equation with a faulty step, solved for its letter."""
    def __init__(self, text, var): self.text, self.var = text, var
class Sy:
    """A recipe: another system (with the faulty step in it), solved, then the asked expression."""
    def __init__(self, text, ask=None): self.text, self.ask = text, ask
class Sw:
    """A recipe: the asked expression with the two coordinates swapped."""
    def __init__(self, ask=None): self.ask = ask
class Pt:
    """A recipe: the constant found from a point that is not the solution."""
    def __init__(self, text, var, **point): self.text, self.var, self.point = text, var, point
class N:
    """A recipe: a number computed here from the typed coefficients."""
    def __init__(self, value): self.value = nsimplify(value, rational=True)
class Yint:
    """A recipe: the y-intercept of line i, as a point."""
    def __init__(self, i): self.i = i
class OneLine:
    """A property, not a value: the point fits exactly one of the two equations."""


class Spec:
    def __init__(self, uid, system, kind='solve', vars='xy', given=None, ask=None, wrong=None, pts=(), nums=(), also=(), on=(), say=None, stem=None):
        self.uid, self.kind, self.ask, self.wrong = uid, kind, ask, wrong or {}
        self.vars = tuple(SYM[v] for v in vars)
        self.lines = lines_of(system) if system else []
        self.also = [peq(t) for t in also]
        self.given = {SYM[k]: nsimplify(v, rational=True) for k, v in (given or {}).items()}
        self.pts, self.nums, self.on, self.say, self.stem = list(pts), [nsimplify(v, rational=True) for v in nums], list(on), say, stem
        self.vals, self.count = {}, None
        self.system_text = system or ''
        self.compute()

    def compute(self):
        vs, lns = self.vars, self.lines
        consts = sorted(set().union(*[(l - r).free_symbols for l, r in lns]) - set(vs), key=str) if lns else []
        self.consts = consts
        if self.kind == 'solve':
            ok(not consts, self.uid + ': no constants in a system to solve')
            self.count = count_solutions(lns, vs)
            ok(self.count == 1, self.uid + ': the system has exactly one solution')
            self.vals = solve_unique(lns, vs)
        elif self.kind == 'count':
            ok(not consts, self.uid + ': no constants in a system to count')
            self.count = count_solutions(lns, vs)
        elif self.kind in ('none', 'inf'):
            (a1, b1, c1), (a2, b2, c2) = coeffs(lns[0], vs), coeffs(lns[1], vs)
            from sympy import solve
            if self.kind == 'none':
                ok(len(consts) == 1, self.uid + ': one constant to find')
                found = solve(a1 * b2 - a2 * b1, consts[0])
                ok(len(found) == 1, self.uid + ': one value makes the lines parallel')
                self.vals = {consts[0]: found[0]}
            else:
                found = solve([a1 * b2 - a2 * b1, a1 * c2 - a2 * c1, b1 * c2 - b2 * c1], consts, dict=True)
                ok(len(found) == 1 and set(found[0]) == set(consts), self.uid + ': one set of constants makes the lines the same')
                self.vals = dict(found[0])
            self.count = count_solutions([(l.subs(self.vals), r.subs(self.vals)) for l, r in lns], vs)
            ok(self.count == (0 if self.kind == 'none' else 'inf'), self.uid + ': with the constant found, the system has %s' % ('no solution' if self.kind == 'none' else 'infinitely many solutions'))
        elif self.kind == 'point':
            sub = [(l.subs(self.given), r.subs(self.given)) for l, r in lns]
            unknowns = sorted(set().union(*[(l - r).free_symbols for l, r in sub]), key=str)
            from sympy import solve
            found = solve([l - r for l, r in sub], unknowns, dict=True)          # a missing coordinate times a constant is not linear, so the general solver
            ok(len(found) == 1 and set(found[0]) == set(unknowns) and not any(v.free_symbols for v in found[0].values()), self.uid + ': the point fixes every unknown')
            self.vals = dict(self.given); self.vals.update(found[0])
            ok(all(simplify(l.subs(self.vals) - r.subs(self.vals)) == 0 for l, r in lns), self.uid + ': the point makes both equations true')
        elif self.kind == 'lines':
            self.vals = dict(self.given)
        else:
            raise AssertionError('unknown kind ' + self.kind)

    def value(self, text, vals=None):
        v = pe(text).subs(vals if vals is not None else self.vals)
        ok(not v.free_symbols, '%s: %s has a value' % (self.uid, text))
        return nsimplify(v, rational=True)

    def point(self, vals=None):
        vals = vals if vals is not None else self.vals
        return (vals[self.vars[0]], vals[self.vars[1]])

    def recipe(self, rc, as_point=False):
        """What a mistake recipe gives: a number, or a point when the question asks for a point."""
        ask = self.ask
        if isinstance(rc, str):
            if as_point:
                parts = [t.strip() for t in rc.strip('()').split(',')]
                return (self.value(parts[0]), self.value(parts[1]))
            return self.value(rc)
        if isinstance(rc, E):
            l, r = peq(rc.text)
            sol = solve_unique([(l, r)], [SYM[rc.var]])
            return sol[SYM[rc.var]]
        if isinstance(rc, Sy):
            lns = lines_of(rc.text)
            vals = solve_unique(lns, self.vars)
            return self.point(vals) if as_point else self.value(rc.ask or ask, vals)
        if isinstance(rc, Sw):
            v1, v2 = self.vars
            vals = dict(self.vals); vals[v1], vals[v2] = self.vals[v2], self.vals[v1]
            return self.point(vals) if as_point else self.value(rc.ask or ask, vals)
        if isinstance(rc, Pt):
            l, r = peq(rc.text)
            sub = {SYM[k]: nsimplify(v, rational=True) for k, v in rc.point.items()}
            return solve_unique([(l.subs(sub), r.subs(sub))], [SYM[rc.var]])[SYM[rc.var]]
        if isinstance(rc, N):
            return rc.value
        if isinstance(rc, Yint):
            l, r = self.lines[rc.i]
            return (S(0), solve_unique([(l.subs(self.vars[0], 0), r.subs(self.vars[0], 0))], [self.vars[1]])[self.vars[1]])
        raise AssertionError('unknown recipe')


SPEC = {}
def U(uid, system, **kw):
    assert uid in UNITS, uid
    SPEC[uid] = Spec(uid, system, **kw)

OV, VNE, OEX, UNF = 'other-variable', 'variable-not-expression', 'other-expression', 'unfinished'
SWAP, DROP, MOVE, PART = 'swap-coordinates', 'dropped-negative', 'move-term', 'partial-distribute'
INV, ADD, MSIGN = 'multiplier-upside-down', 'add-not-multiply', 'multiplier-sign'
ONE = 'point-one-equation'

# ---------------------------------------------------------------- the rules tab
U('R1', 'y = 2x - 5', kind='lines')
U('R1A', 'y = 2x - 5; 3x + 2y = 32')
U('R1B', 'y = 3x - 8; y = -2x + 7')
U('R1C', 'x - 4y = 3; 2x + 3y = 28', nums=[4])                       # "Add 4y to both sides"
U('R2', '', kind='lines', nums=[-1])                                  # "multiply that equation by -1 first"
U('R2A', '2x + 3y = 12; 4x - 3y = 6')
U('R2B', '5x + 2y = 26; 5x - y = 17')
U('R2C', '3x + 2y = 4; 5x + 6y = 28', nums=[3])                      # the multiplier
U('R2D', '2x + 3y = 7; 3x - 4y = 19', nums=[4, 3])
U('R3', '4x + y = 17; x + 4y = 8')
U('R3A', '4x + y = 17; x + 4y = 8', nums=[5])                        # "Divide by 5"
U('R3B', '5x - 2y = 21; 2x + y = 12')
U('R3C', 'y = 4x - 1; 3x + y = 13')
U('R3D', '2x + 5y = 24; 2x - y = 12')
U('R4', '5x - 3y = 19; 2x + 7y = -17', nums=['2.333', R(7, 3), 3], pts=[('x', 'y')])    # the decimal and fraction in the note; "Move 3"
U('R4A', 'y = x + 1; y = -2x + 7')
U('R4B', '5x - 3y = 19; 2x + 7y = -17')
U('R4C', '5x - 3y = 19; 2x + 7y = -17')
U('R4D', 'y = 3x; x + y = 20')
U('R5', 's + l = 46; 3s + 5l = 178; l = 2w + 4', kind='lines', vars='sl', nums=[26, 20, 3], pts=[(26, 20)])      # the cafe's solution, used in the Load line; "Move 3"
U('R5A', 's + l = 46; 3s + 5l = 178', vars='sl', stem=[46, 178, 3, 5])
U('R5B', 'l = 2w + 4; 2l + 2w = 62', vars='wl', stem=[4, 62])
U('R5C', 'x + y = 30; 2.5x + 4y = 96', stem=['2.50', 4, 30, 96])
U('R6', '', kind='lines', nums=[10, 18, 4])                          # "Change the 10 to 18"; "Move 4"
U('R6A', 'y = 2x + 3; y = 2x - 1', kind='count')
U('R6B', 'x + 4y = 6; 3x + 12y = 18', kind='count', nums=[3])
U('R6C', 'x + 4y = 6; 3x + 12y = 10', kind='count', nums=[3])
U('R6D', '5x + 2y = 9; 3x - 2y = 7', kind='count', nums=[R(5, 3), R(2, -2)])
U('R7', '3x + 2y = 8; 12x + ky = 5', kind='none', nums=[5])          # "Move 5"
U('R7A', '3x + 2y = 8; 12x + ky = 5', kind='none')
U('R7B', '8x - 6y = 14; 12x - 9y = c', kind='inf')
U('R7C', '3x - 5y = 4; ax + by = 12', kind='inf')
U('R7D', 'y = 3x - 2; 6x - 2y = c', kind='inf')
U('R8', 'y = mx + 4', kind='point', given={'x': 2, 'y': 10}, also=['x = 4', 'y = 3'], pts=[(4, 3)])
U('R8A', '2x + y = 11; kx - 3y = 7', kind='point', given={'x': 4, 'y': 3})
U('R8B', 'x + 2y = 13; 3x + cy = 7', kind='point', given={'x': 5})
U('R8C', 'ax + 3y = 5; 4x + by = 6', kind='point', given={'x': 2, 'y': -1})
U('M1', '2x + 5y = 24; 2x - y = 12')
U('M2', 'y = 2x - 5', kind='lines')
U('M3', 'x - 4y = 3', kind='lines')
U('M4', '5x + 2y = 26; 5x - y = 17')
U('M5', '3x + 2y = 4', kind='lines', nums=[3])
U('M6', 'x = 2; y = -3', kind='lines', pts=[(2, -3)])
U('M7', 's + l = 46; 3s + 5l = 178', vars='sl', stem=[46, 178])
U('M8', 'x + 4y = 6; 3x + 12y = 18', kind='count')
U('M9', 'x + 4y = 6; 3x + 12y = 18', kind='count', pts=[(0, 0)])
U('M10', '5x - 2y = 7; kx + 6y = 11', kind='none')
U('M11', '8x - 6y = 14; 12x - 9y = c', kind='inf', nums=[R(3, 2), R(2, 3), R(14) * R(2, 3)])

# ---------------------------------------------------------------- worked steps and their quick checks
U('S1', 'y = 3x - 4; 2x + 5y = 31', say='<strong>Answer:</strong> $({x}, {y})$.', nums=[-20])
U('S1q', 'x = 2y + 1; 3x - 4y = 11', ask='y', wrong={OV: ['x'], PART: [E('3*2y + 1 - 4y = 11', 'y')]})
U('S2', '4x + 3y = 30; 4x - 5y = 14', say='<strong>Answer:</strong> $({x}, {y})$.')
U('S2q', '7x + 2y = 26; 3x - 2y = 14', ask='x', wrong={OV: ['y']})
U('S3', '5x + 3y = 5; 3x - 4y = -26', say='<strong>Answer:</strong> $({x}, {y})$.', nums=[12, 4, 3])
U('S3q', '3x + 2y = 11; 5x - 6y = 37', ask='x', nums=[3], wrong={OV: ['y'], 'multiply-one-side': [Sy('9x + 6y = 11; 5x - 6y = 37')]})
U('S4', '5x + 2y = 31; 2x + 5y = 18', ask='x + y', say='<strong>Answer:</strong> ${ask}$.', nums=[7])
U('S4q', '3x - y = 14; x - 3y = 2', ask='x - y', wrong={UNF: ['4x - 4y'], OEX: ['x + y'], VNE: ['x', 'y']})
U('S5', 'y = 3x - 5; x - 3y = -9', say='<strong>Answer:</strong> $({x}, {y})$.', pts=[('y', 'x')])
U('S5q', 'y = 3x - 2; y = -x + 6', ask='(x, y)', wrong={SWAP: [Sw()], 'intercept-for-solution': [Yint(0), Yint(1)]})
U('S6', 't + b = 60; 4t + 7b = 306', vars='tb', ask='b', say='<strong>Answer:</strong> ${ask}$ burritos.', stem=[60, 306, 4, 7])
U('S6q', 'x + y = 75; 9x + 5y = 515', stem=[9, 5, 75, 515],
  wrong={'swap-totals': 'x + y = 515; 9x + 5y = 75', 'swap-rates': 'x + y = 75; 5x + 9y = 515', 'combined-rates': 'x + y = 75; 14(x + y) = 515'})
U('S7', 'y = 3/4 x - 2; 3x - 4y = 12', kind='count', say='<strong>Answer:</strong> the lines are parallel, so the system has no solution.', nums=[R(3, 4), -2, -3])
U('S7q', '2x + 5y = 8; 6x + 15y = 24', kind='count', nums=[3])
U('S8', '5x - 2y = 7; kx + 6y = 11', kind='none', ask='k', say='<strong>Answer:</strong> $k = {ask}$.', nums=[15, R(5, 2), R(15, 6)])
U('S8q', '4x + 10y = 6; 6x + 15y = c', kind='inf', ask='c', wrong={INV: [N(R(6) * R(4, 6))], ADD: [N(6 + (6 - 4)), N(6 + (15 - 10))]})
U('S9', '3x - 2y = 16; ax + 5y = 2', kind='point', given={'x': 4}, ask='a', say='<strong>Answer:</strong> $a = {ask}$.')
U('S9q', 'x + 4y = 11; kx - 5y = 8', kind='point', given={'x': 3, 'y': 2}, ask='k', wrong={SWAP: [Pt('kx - 5y = 8', 'k', x=2, y=3)], MOVE: [E('3k = 8 - 10', 'k')]})

# ---------------------------------------------------------------- skill practice
U('A1', 'y = 4x; x + y = 30', ask='x', wrong={OV: ['y']})
U('A2', 'y = x + 5; 2x + y = 20', ask='x', wrong={OV: ['y'], MOVE: [E('3x = 20 + 5', 'x')]})
U('A3', 'x = 3y - 2; 2x + y = 17', ask='y', wrong={OV: ['x'], PART: [E('2*3y - 2 + y = 17', 'y')]})
U('A4', 'y = 2x - 9; y = -3x + 11', ask='x', wrong={OV: ['y'], MOVE: [E('5x = 11 - 9', 'x')]})
U('A5', 'y = 5 - 2x; 3x - 2y = 11')
U('A6', 'x - 2y = 4; 3x + y = 33', ask='x', wrong={OV: ['y']})
U('B1', 'x + y = 12; x - y = 4', ask='x', wrong={OV: ['y']})
U('B2', '3x + 2y = 18; 5x - 2y = 14', ask='x', wrong={OV: ['y']})
U('B3', '6x + 5y = 28; 6x + y = 20', ask='y', wrong={OV: ['x'], 'subtract-equations': [E('5y + y = 28 - 20', 'y')]})
U('B4', '2x - 3y = 4; 2x + 5y = 36', ask='y', wrong={OV: ['x'], 'subtract-negative-term': [E('5y - 3y = 36 - 4', 'y')]})
U('B5', 'x + 3y = 11; 4x - y = 18', ask='x', nums=[3], wrong={OV: ['y'], 'multiply-one-side': [Sy('x + 3y = 11; 12x - 3y = 18')]})
U('B6', '3x + 4y = 5; 2x + 3y = 2', ask='y', wrong={OV: ['x'], DROP: ['-y']})
U('B7', '4x + 3y = 10; 6x - 5y = 34', nums=[12, 2])
U('C1', '2x + 3y = 13; 3x + 2y = 22', ask='x + y', nums=[5], wrong={UNF: ['5x + 5y'], OEX: ['x - y']})
U('C2', '5x + y = 23; x + 5y = 7', ask='x - y', nums=[4], wrong={UNF: ['4x - 4y'], OEX: ['x + y']})
U('C3', '4x - 3y = 11; x + 3y = 9', ask='5x', wrong={VNE: ['x']})
U('C4', 'x + 2y = 9; 3x + 2y = 19', ask='2x + 2y', nums=[2], wrong={UNF: ['4x + 4y'], OEX: ['x + y']})
U('C5', 'y = 6 - x; 5x + 2y = 24', ask='x*y', wrong={VNE: ['x', 'y'], OEX: ['x + y']})
U('C6', '3x + 2y = 12; 5x - 2y = 4')
U('D1', 'y = x + 3; y = -2x', ask='x', wrong={OV: ['y'], DROP: ['-x']})
U('D2', '2x + y = 11; x - y = 4', ask='3x - y', nums=[15], wrong={SWAP: [Sw()], VNE: ['x', 'y']})
U('D3', 'x + y = 7; 2x - y = 8', ask='(x, y)', pts=[(4, 0), (3, 4)], wrong={SWAP: [Sw()], ONE: [OneLine]})
U('D4', 'y = 1/2 x + 3; y = -x + 9', ask='y', wrong={OV: ['x']})
U('D5', '', kind='lines', given={'x': 2, 'y': -1})
U('E1', '2p + 5n = 40', kind='lines', vars='pn', stem=[2, 5, 40],
  wrong={'swap-rates': '5p + 2n = 40', 'count-for-value': 'p + n = 40', 'combined-rates': '7(p + n) = 40'})
U('E2', 'x + y = 41; x - y = 9', ask='x', stem=[41, 9], wrong={OV: ['y']})
U('E3', 's + l = 30; 6s + 10l = 228', vars='sl', ask='l', stem=[30, 6, 10, 228], wrong={OV: ['s']})
U('E4', '9a + 4c = 510', kind='lines', vars='ac', stem=[9, 4])
U('E5', '2l + 2w = 46; l = w + 5', vars='wl', ask='l', stem=[46, 5], wrong={OV: ['w']})
U('E6', 'x + y = 50; 15x + 40y = 1250', stem=[15, 40])
U('F1', 'y = 3x + 2; y = 3x - 5', kind='count')
U('F2', '2x + y = 7; 6x + 3y = 21', kind='count', nums=[3])
U('F3', '8x - 2y = 10; 4x - y = 3', kind='count', nums=[2, 6])
U('F4', '3x + 2y = 12; 2x + 3y = 12', kind='count', nums=[R(3, 2), R(2, 3)])
U('F5', 'y = 1/2 x + 3; y = 1/2 x - 1', kind='count')
U('F6', '', kind='lines')
U('G1', 'y = -3x + 7; y = mx - 2', kind='none', ask='m', wrong={'perpendicular-for-parallel': [N(R(-1) / R(-3))], DROP: ['-m']})
U('G2', '2x + 3y = 5; 8x + ky = 9', kind='none', ask='k', nums=[4, 20], wrong={INV: [N(R(3) * R(2, 8))], ADD: [N(3 + (8 - 2))], MSIGN: ['-k']})
U('G3', 'x - 4y = 3; 3x + ky = 2', kind='none', ask='k', nums=[9], wrong={MSIGN: ['-k'], INV: [N(R(-4) * R(1, 3))]})
U('G4', '5x + 2y = 4; 15x + 6y = c', kind='inf', ask='c', nums=[3], wrong={INV: [N(R(4) * R(5, 15))], ADD: [N(4 + (15 - 5)), N(4 + (6 - 2))]})
U('G5', '2x - 6y = 8; ax - 9y = 12', kind='inf', ask='a', nums=[R(3, 2)], wrong={INV: [N(R(2) * R(8, 12))], ADD: [N(2 + (12 - 8)), N(2 + (-9 - (-6)))]})
U('G6', '3x + y = 11; 4x + ky = 23', kind='point', given={'x': 2, 'y': 5}, ask='k', wrong={SWAP: [Pt('4x + ky = 23', 'k', x=5, y=2)]})
U('G7', 'x + y = 9; 2x - cy = 3', kind='point', given={'x': 6}, ask='c', wrong={DROP: [E('12 + 3c = 3', 'c')]})

# ---------------------------------------------------------------- SAT-style practice
U('P1', 'y = 2x - 6; x + y = 9', ask='(x, y)', nums=[6, -6],
  wrong={MOVE: [Sy('3x = 9 - 6; y = 2x - 6')], 'dropped-term': [Sy('x + 2x = 9; y = 2x - 6')], SWAP: [Sw()]})
U('P2', '3x + y = 17; x - y = 3', ask='x', wrong={OV: ['y']})
U('P3', 'p + n = 14; 0.5p + 1.25n = 11.5', vars='pn', stem=['0.50', '1.25', 14, '11.50'], nums=['1.75'],
  wrong={'swap-totals': 'p + n = 11.5; 0.5p + 1.25n = 14', 'swap-rates': 'p + n = 14; 1.25p + 0.5n = 11.5', 'combined-rates': 'p + n = 14; 1.75(p + n) = 11.5'})
U('P4', 'y = -2x + 5; 4x + 2y = 10', kind='count', on=[(0, 5), (1, 3)])
U('P5', '4x + 3y = 21; 2x + 3y = 9', ask='x + y', nums=[6], wrong={UNF: ['6x + 6y'], VNE: ['x', 'y'], OEX: ['x - y']})
U('P6', 'y = -x + 1; y = x + 5', ask='x - y', nums=[2], wrong={VNE: ['x'], OEX: ['x + y'], 'reversed-subtraction': ['y - x']})
U('P7', '2x + 5y = 4; 3x - 2y = 25', ask='(x, y)', nums=[2, 5], wrong={SWAP: [Sw()], ONE: [OneLine], DROP: ['(x, -y)']})
U('P8', 'n + s = 85; 3n + 8s = 410', vars='ns', ask='s', stem=[3, 8, 85, 410], wrong={OV: ['n']})
U('P9', '6x + 4y = 9; kx + 6y = 5', kind='none', ask='k', nums=[R(3, 2), '13.5', R(-6, 4), R(-9, 6), R(-3, 2), 2],
  wrong={MSIGN: ['-k'], INV: [N(R(6) * R(4, 6))], ADD: [N(6 + (6 - 4))]})
U('P10', 'x + y = 26; 2x + 5y = 100', stem=[2, 5])
U('P11', 'ax + 4y = 10; 6x + by = 15', kind='inf', ask='a + b', nums=[R(3, 2)], wrong={VNE: ['a', 'b'], INV: [N(R(6) * R(15, 10) + R(4) * R(10, 15))]})
U('P12', 'x - 2y = 11; 2x + ky = 4', kind='point', given={'x': 5}, ask='k', nums=[10],
  wrong={OV: ['y'], DROP: [Pt('2x + ky = 4', 'k', x=5, y=3)], MOVE: [E('-3k = 4 + 10', 'k')]})

# ---------------------------------------------------------------- challenge
U('Ch1', '1/2 x + 1/3 y = 7; 1/6 x - 1/3 y = 1', ask='x', nums=[6, R(1, 3), R(-1, 3)], wrong={OV: ['y'], UNF: ['2/3 x']})
U('Ch1a', 'x/2 + y/5 = 6; x/2 - y/5 = 2', ask='x', wrong={OV: ['y']})
U('Ch1b', '1/3 x + y = 7; x - y = 5', ask='x', wrong={OV: ['y'], UNF: ['4/3 x']})
U('Ch1c', '0.5x + 0.2y = 4.4; x - 0.2y = 1.6', ask='x', wrong={OV: ['y'], UNF: ['1.5x']})
U('Ch2', '2/3 x - 1/2 y = 4; ax - 3y = 5', kind='none', ask='a', nums=[6, -2, 24],
  wrong={MSIGN: ['-a'], INV: [N(R(2, 3) * (R(-1, 2) / R(-3)))], 'fraction-division': [N(R(2, 3) * (R(-3) * R(-1, 2)))]})
U('Ch3', '3s + 2d = 41; 5s + 4d = 73', vars='sd', ask='s + d', stem=[3, 2, 41, 5, 4, 73, 1, 1], nums=[2], wrong={VNE: ['s', 'd'], UNF: ['2s + 2d']})
U('Ch3a', '2p + 3n = 13; 4p + 5n = 23', vars='pn', ask='p + n', stem=[2, 3, 13, 4, 5, 23, 1, 1], wrong={UNF: ['2p + 2n'], VNE: ['p', 'n']})
U('Ch3b', '5a + 2p = 39; 2a + 5p = 45', vars='ap', ask='a + p', stem=[5, 2, 39, 2, 5, 45, 1, 1], wrong={UNF: ['7a + 7p'], VNE: ['a', 'p']})
U('Ch3c', '7x + 3y = 50; 3x + 7y = 30', ask='x - y', wrong={UNF: ['4x - 4y'], OEX: ['x + y']})
U('Ch4', 'y = -2x + 5; y = kx - 3', kind='none', ask='k', pts=[(1, 3), (2, 1)], on=[(1, 3), (2, 1)], nums=[1],
  wrong={'run-over-rise': [N(R(2 - 1, 1 - 3))], 'perpendicular-for-parallel': [N(R(-1) / R(-2))], 'slope-sign': ['-k']})
U('Ch5', '4x - 6y = 9; ax + by = 2', kind='lines', given={'m': 2, 'a': 8, 'b': -12}, nums=[0, R(4, -6)],
  wrong={DROP: [N(R(4, 6))], 'ratio-upside-down': [N(R(-6, 4))]})
U('Ch6', 'ax + by = 11; bx - ay = 13', kind='point', given={'x': 3, 'y': 1}, ask='a + b', wrong={VNE: ['a', 'b']})
U('Ch6a', 'ax + y = 11; x + by = 14', kind='point', given={'x': 2, 'y': 3}, ask='a + b', wrong={VNE: ['a']})
U('Ch6b', 'ax + by = 8; ax - by = 0', kind='point', given={'x': 1, 'y': -2}, ask='a', wrong={OV: ['b']})
U('Ch6c', 'kx - 3y = 9; 2x + my = 13', kind='point', given={'x': 4, 'y': 1}, ask='k*m', wrong={VNE: ['k', 'm'], OEX: ['k + m']})
U('Ch7', '', kind='lines', nums=[3, 5])

# ---------------------------------------------------------------- exit ticket
U('X1', 'y = x + 2; 3x + 2y = 24', ask='x', wrong={PART: [E('3x + 2x + 2 = 24', 'x')], MOVE: [E('5x = 24 + 4', 'x')], OV: ['y']})
U('X2', '5x + 3y = 34; x + 3y = 14', ask='x + y', nums=[6], wrong={OEX: ['x - y'], VNE: ['x', 'y'], UNF: ['6x + 6y']})
U('X3', '3x - y = 4; 6x + ky = 10', kind='none', ask='k', nums=[2, 8],
  wrong={'matched-constants': [N(R(-1) * R(10, 4))], INV: [N(R(-1) * R(3, 6))], MSIGN: ['-k']})


def tx(v):
    """A number the way the page prints it."""
    v = nsimplify(v, rational=True)
    if v.q == 1:
        return str(v.p)
    return ('-' if v < 0 else '') + '\\dfrac{%d}{%d}' % (abs(v.p), v.q)

def num_of(text):
    """The number in a typed answer ('24/7') or in a numeric choice ('$-\\dfrac{14}{3}$')."""
    text = text.strip()
    if text.startswith('$'):
        v = read(text.strip('$'))
    else:
        v = pe(text)
    ok(not v.free_symbols, 'a number: ' + text)
    return nsimplify(v, rational=True)

_PAIR = re.compile(r'^\$\(\s*(-?[\d./]+)\s*,\s*(-?[\d./]+)\s*\)\$$')
def pair_of(text):
    m = _PAIR.match(text.strip())
    ok(m, 'a point: ' + text)
    return (pe(m.group(1)), pe(m.group(2)))

def stored(it):
    """(correct index or None, choices, tags) for a multiple-choice item."""
    opts = it.get('opts') or it.get('options')
    return it.get('correct'), opts, it.get('mt')

LETTER = 'ABCD'
n_tagged = 0

def check_typed(uid):
    """A typed answer: the accepted value, and each tagged wrong answer, recomputed."""
    global n_tagged
    sp, it = SPEC[uid], ITEMS[uid]
    ans = sp.value(sp.ask)
    ok(num_of(it['accept'][0]) == ans, '%s: the accepted answer %s is %s' % (uid, it['accept'][0], ans))
    ok(all(num_of(a) == ans for a in it['accept']), uid + ': every accepted form is the same number')
    got = {}
    for ms in it.get('miss', []):
        ok(ms['t'] not in got, uid + ': a mistake tag is listed once')
        got[ms['t']] = sorted(num_of(a) for a in ms['a'])
    want = {tag: sorted(sp.recipe(rc) for rc in rcs) for tag, rcs in sp.wrong.items()}
    ok(set(got) == set(want), '%s: the tagged wrong answers are for %s (builder: %s)' % (uid, sorted(want), sorted(got)))
    for tag in want:
        ok(got[tag] == want[tag], '%s: %s gives %s (builder: %s)' % (uid, tag, want[tag], got[tag])); n_tagged += len(want[tag])
    every = [v for vs in want.values() for v in vs]
    ok(len(set(every)) == len(every), uid + ': no two mistakes give the same wrong answer')
    ok(ans not in every, uid + ': no tagged wrong answer is the right answer')

def check_mc_numbers(uid):
    """A multiple-choice item whose choices are numbers."""
    global n_tagged
    sp, it = SPEC[uid], ITEMS[uid]
    correct, opts, mt = stored(it)
    ans = sp.value(sp.ask)
    vals = [num_of(o) for o in opts]
    ok(vals[correct] == ans, '%s: choice %s is %s' % (uid, LETTER[correct], ans))
    ok(vals.count(ans) == 1 and len(set(vals)) == 4, uid + ': four different choices, one correct')
    ok(vals == sorted(vals) or vals == sorted(vals, reverse=True), uid + ': number choices are in order')
    for i, o in enumerate(opts):
        if i == correct:
            ok(mt[i] is None, uid + ': the correct choice has no mistake tag'); continue
        ok(mt[i] in sp.wrong, '%s: choice %s has a recipe for its tag %s' % (uid, LETTER[i], mt[i]))
        ok(vals[i] in [sp.recipe(rc) for rc in sp.wrong[mt[i]]], '%s: choice %s (%s) is what %s gives' % (uid, LETTER[i], o, mt[i])); n_tagged += 1
    ok(set(t for t in mt if t) == set(sp.wrong), uid + ': every recipe typed here is used by a choice')

def check_mc_points(uid):
    """A multiple-choice item whose choices are points."""
    global n_tagged
    sp, it = SPEC[uid], ITEMS[uid]
    correct, opts, mt = stored(it)
    ans = sp.point()
    pts = [pair_of(o) for o in opts]
    ok(pts[correct] == ans, '%s: choice %s is the solution %s' % (uid, LETTER[correct], ans))
    fits = lambda p, ln: simplify(ln[0].subs({sp.vars[0]: p[0], sp.vars[1]: p[1]}) - ln[1].subs({sp.vars[0]: p[0], sp.vars[1]: p[1]})) == 0
    ok(sum(1 for p in pts if all(fits(p, ln) for ln in sp.lines)) == 1 and len(set(pts)) == 4, uid + ': four different points, one makes both equations true')
    for i, o in enumerate(opts):
        if i == correct:
            ok(mt[i] is None, uid + ': the correct choice has no mistake tag'); continue
        ok(mt[i] in sp.wrong, '%s: choice %s has a recipe for its tag %s' % (uid, LETTER[i], mt[i]))
        rcs = sp.wrong[mt[i]]
        if rcs == [OneLine]:
            ok(sum(1 for ln in sp.lines if fits(pts[i], ln)) == 1, '%s: choice %s fits exactly one equation' % (uid, LETTER[i]))
        else:
            ok(pts[i] in [sp.recipe(rc, as_point=True) for rc in rcs], '%s: choice %s (%s) is what %s gives' % (uid, LETTER[i], o, mt[i]))
        n_tagged += 1
    ok(set(t for t in mt if t) == set(sp.wrong), uid + ': every recipe typed here is used by a choice')

def option_eqs(text):
    """The equations in a choice such as '$x + y = 75$ and $9x + 5y = 515$'."""
    out = []
    for mm in MATH.finditer(text):
        sp_ = _split(mm.group(1) or mm.group(2))
        ok(sp_ is not None and len(sp_[0]) == 2, 'an equation in a choice: ' + text)
        out.append((read(sp_[0][0]), read(sp_[0][1])))
    return out

def same_system(e1, e2):
    return len(e1) == len(e2) and all(same_sides(a, b) for a, b in zip(e1, e2))

def check_mc_model(uid):
    """Which system (or equation) models the situation: each choice compared with a system typed here."""
    global n_tagged
    sp, it = SPEC[uid], ITEMS[uid]
    correct, opts, mt = stored(it)
    got = [option_eqs(o) for o in opts]
    ok(same_system(got[correct], sp.lines), '%s: choice %s is the model typed here' % (uid, LETTER[correct]))
    for i, o in enumerate(opts):
        if i == correct:
            ok(mt[i] is None, uid + ': the correct choice has no mistake tag'); continue
        ok(mt[i] in sp.wrong, '%s: choice %s has a recipe for its tag %s' % (uid, LETTER[i], mt[i]))
        ok(same_system(got[i], lines_of(sp.wrong[mt[i]])), '%s: choice %s is what %s gives' % (uid, LETTER[i], mt[i])); n_tagged += 1
        ok(not same_system(got[i], sp.lines), '%s: choice %s is not the model' % (uid, LETTER[i]))
    ok(set(t for t in mt if t) == set(sp.wrong), uid + ': every recipe typed here is used by a choice')

COUNT_WORD = {'Zero': 0, 'None': 0, 'Exactly one': 1, 'Exactly two': 2, 'Infinitely many': 'inf'}
def count_tag(true, picked, graph=False):
    if picked == 2: return 'two-lines-two-points'
    if true == 'inf': return {0: 'infinite-vs-none' if graph else 'same-slope-no-solution', 1: 'one-for-special-case'}[picked]      # on a graph no slopes are compared
    if true == 0: return {'inf': 'infinite-vs-none', 1: 'one-for-special-case'}[picked]
    return 'special-case-for-one'                                        # the lines cross once, and the choice is none or infinitely many

def check_mc_count(uid, true=None, graph=False):
    """How many solutions: the choice words against the count computed here, and each wrong choice against the mistake that picks it."""
    global n_tagged
    it = ITEMS[uid]
    correct, opts, mt = stored(it)
    true = SPEC[uid].count if true is None else true
    ok(true in (0, 1, 'inf'), uid + ': a count was computed')
    counts = [COUNT_WORD[o] for o in opts]
    ok(counts[correct] == true and counts.count(true) == 1 and len(set(opts)) == 4, '%s: choice %s says %s' % (uid, LETTER[correct], true))
    for i in range(4):
        if i == correct:
            ok(mt[i] is None, uid + ': the correct choice has no mistake tag')
        else:
            ok(mt[i] == count_tag(true, counts[i], graph), '%s: choice %s (%s) carries %s' % (uid, LETTER[i], opts[i], count_tag(true, counts[i], graph))); n_tagged += 1

def check_words(uid, table):
    """A choice list in words: the same strings typed here, each with its tag (None for the correct one)."""
    global n_tagged
    it = ITEMS[uid]
    correct, opts, mt = stored(it)
    ok(sorted(opts) == sorted(table), uid + ': the choices are the four typed here')
    for i, o in enumerate(opts):
        ok(mt[i] == table[o], '%s: choice %s carries %s' % (uid, LETTER[i], table[o]))
        ok((table[o] is None) == (i == correct), '%s: choice %s is %s' % (uid, LETTER[i], 'correct' if table[o] is None else 'not correct'))
        n_tagged += table[o] is not None
    ok(list(table.values()).count(None) == 1, uid + ': one correct choice')


for uid in QUESTIONS:
    it = ITEMS[uid]
    ok(uid in SPEC, uid + ': typed again here')
typed_done = mc_done = 0
for uid in QUESTIONS:
    it, sp = ITEMS[uid], SPEC[uid]
    is_mc = bool(it.get('mc') or it.get('type') == 'mc' or (uid[0] == 'X'))
    if not is_mc:
        if uid == 'Ch5':
            continue
        check_typed(uid); typed_done += 1
ok(typed_done == sum(1 for u in QUESTIONS if 'accept' in ITEMS[u]) - 1, 'every typed answer was recomputed')

for uid in ('P6', 'P9', 'P12', 'Ch2', 'Ch4', 'X1', 'X2', 'X3'):
    check_mc_numbers(uid); mc_done += 1
for uid in ('S5q', 'D3', 'P1', 'P7'):
    check_mc_points(uid); mc_done += 1
for uid in ('S6q', 'E1', 'P3'):
    check_mc_model(uid); mc_done += 1
for uid in ('S7q', 'F1', 'F2', 'F3', 'F4', 'F5', 'P4'):
    check_mc_count(uid); mc_done += 1
check_mc_count('F6', true='inf', graph=True); mc_done += 1                          # one line drawn twice

# Ch5: the ratio a/b for parallel lines is the ratio of the first equation's coefficients
_sp = SPEC['Ch5']
(_a1, _b1, _c1) = coeffs(_sp.lines[0], _sp.vars)
ok(num_of(ITEMS['Ch5']['accept'][0]) == _a1 / _b1, 'Ch5: a/b is 4/(-6)')
ok({m['t']: [num_of(a) for a in m['a']] for m in ITEMS['Ch5']['miss']} == {t: [_sp.recipe(r) for r in rs] for t, rs in _sp.wrong.items()}, 'Ch5: the tagged wrong answers')
n_tagged += 2
ok(count_solutions([(l.subs(_sp.vals), r.subs(_sp.vals)) for l, r in _sp.lines], _sp.vars) == 0, 'Ch5: with m = 2 the lines are parallel')
ok(_sp.vals[SYM['a']] == _a1 * _sp.vals[SYM['m']] and _sp.vals[SYM['b']] == _b1 * _sp.vals[SYM['m']], 'Ch5: a = 4m and b = -6m for the m in the check')

# A5: which equation the substitution gives
_sp = SPEC['A5']
_y_expr = pe('5 - 2x')
ok(same_sides((y, _y_expr), _sp.lines[0]), 'A5: the first equation gives y = 5 - 2x')
_l2 = _sp.lines[1]
_A5 = {None: (_l2[0].subs(y, _y_expr), _l2[1]),
       'partial-distribute': peq('3x - 2*5 - 2x = 11'),
       'substitute-other-variable': (_l2[0].subs(x, _y_expr), _l2[1]),
       'distribute-negative': (_l2[0].subs(y, -_y_expr), _l2[1])}
_c, _o, _mt = stored(ITEMS['A5'])
for _i in range(4):
    _e = option_eqs(_o[_i])
    ok(len(_e) == 1 and same_sides(_e[0], _A5[_mt[_i]]), 'A5: choice %s is what %s gives' % (LETTER[_i], _mt[_i] or 'the substitution'))
    ok((_mt[_i] is None) == (_i == _c), 'A5: choice %s' % LETTER[_i])
    n_tagged += _mt[_i] is not None
ok(sorted(str(t) for t in _mt) == sorted(str(t) for t in _A5), 'A5: one choice for each recipe')
ok(sum(1 for _i in range(4) if simplify((option_eqs(_o[_i])[0][0] - option_eqs(_o[_i])[0][1]).subs(_sp.vals)) == 0) == 1, 'A5: only the correct choice is true for the solution')
mc_done += 1

# B7: which multipliers line up the x terms
_sp = SPEC['B7']
(_a1, _b1, _c1), (_a2, _b2, _c2) = coeffs(_sp.lines[0], _sp.vars), coeffs(_sp.lines[1], _sp.vars)
_c, _o, _mt = stored(ITEMS['B7'])
for _i, _t in enumerate(_o):
    _m = re.fullmatch(r'the first equation by \$(\d+)\$ and the second by \$(\d+)\$', _t)
    ok(_m, 'B7: choice %s names two multipliers' % LETTER[_i])
    _m1, _m2 = int(_m.group(1)), int(_m.group(2))
    _xs, _ys = abs(_a1 * _m1) == abs(_a2 * _m2), abs(_b1 * _m1) == abs(_b2 * _m2)
    ok(_mt[_i] == (None if _xs else 'other-variable' if _ys else 'multipliers-no-match'), 'B7: choice %s carries the right tag' % LETTER[_i])
    ok(_xs == (_i == _c), 'B7: choice %s %s the x terms' % (LETTER[_i], 'lines up' if _xs else 'does not line up'))
    n_tagged += _mt[_i] is not None
ok(_a1 * 3 == SPEC['B7'].nums[0] and _a2 * 2 == SPEC['B7'].nums[0], 'B7: both equations start with 12x')
mc_done += 1

# C6: which step removes a variable right away
_sp = SPEC['C6']
(_a1, _b1, _c1), (_a2, _b2, _c2) = coeffs(_sp.lines[0], _sp.vars), coeffs(_sp.lines[1], _sp.vars)
ok(_b1 + _b2 == 0 and _a1 + _a2 != 0, 'C6: adding removes y')
ok(_b1 - _b2 != 0 and _a1 - _a2 != 0, 'C6: subtracting removes nothing')
ok(len({abs(5 * _a1), abs(_a2)}) == 2 and len({abs(5 * _b1), abs(_b2)}) == 2, 'C6: 5 times the first equation matches no coefficient of the second')
ok(simplify((_c1 - _a1 * x) / _b1 - pe('12 - 3x')) != 0 and simplify(_c1 - _a1 * x - pe('12 - 3x')) == 0, 'C6: 12 - 3x is 2y, not y')
check_words('C6', {'Subtract the second equation from the first': 'add-vs-subtract', 'Multiply the first equation by $5$': 'multipliers-no-match',
                   'Add the two equations': None, 'Substitute $12 - 3x$ for $y$': 'isolate-incomplete'})
mc_done += 1

# D5: which system has the solution (2, -1)
_sp = SPEC['D5']
_c, _o, _mt = stored(ITEMS['D5'])
_pt, _flip = {x: _sp.given[x], y: _sp.given[y]}, {x: _sp.given[x], y: -_sp.given[y]}
for _i, _t in enumerate(_o):
    _e = option_eqs(_t)
    _true = [simplify(l.subs(_pt) - r.subs(_pt)) == 0 for l, r in _e]
    _tflip = [simplify(l.subs(_flip) - r.subs(_flip)) == 0 for l, r in _e]
    ok(len(_e) == 2 and count_solutions(_e, (x, y)) == 1, 'D5: choice %s is a system with one solution' % LETTER[_i])
    _want = None if all(_true) else 'dropped-negative' if all(_tflip) else 'point-one-equation' if sum(_true) == 1 else '?'
    ok(_mt[_i] == _want and (_want is None) == (_i == _c), 'D5: choice %s carries %s' % (LETTER[_i], _want))
    n_tagged += _mt[_i] is not None
mc_done += 1

# E4, E6, P10, Ch7: choices in words
check_words('E4', {'The number of child tickets sold': 'term-meaning', 'The dollars from child tickets': None,
                   'The price of one child ticket': 'term-meaning', 'The dollars from all tickets': 'term-meaning'})
_sp = SPEC['E6']; _x, _y = _sp.point()
ok('has the solution $(%s, %s)$' % (_x, _y) in UNITS['E6'], 'E6: the stated solution is the solution')
check_words('E6', {'The gym sold $%s$ week passes and $%s$ day passes.' % (_x, _y): 'swap-coordinates',
                   'The gym earned $\\$%s$ from day passes and $\\$%s$ from week passes.' % (_x, _y): 'solution-meaning',
                   'The gym sold $%s$ day passes and $%s$ week passes.' % (_x, _y): None,
                   'A day pass costs $\\$%s$ and a week pass costs $\\$%s$.' % (_x, _y): 'solution-meaning'})
_sp = SPEC['P10']; _x, _y = _sp.point()
ok('its solution is $(%s, %s)$' % (_x, _y) in UNITS['P10'], 'P10: the stated solution is the solution')
check_words('P10', {'The quiz has $%s$ questions worth $5$ points each and $%s$ questions worth $2$ points each.' % (_x, _y): 'swap-coordinates',
                    'The quiz has $%s$ questions worth $2$ points each and $%s$ questions worth $5$ points each.' % (_x, _y): None,
                    'The $2$-point questions are worth $%s$ points in all, and the $5$-point questions are worth $%s$ points in all.' % (_x, _y): 'solution-meaning',
                    'The quiz has $26$ questions, and together they are worth a total of $100$ points.': 'solution-meaning'})
_m, _c_ = SYM['m'], SYM['c']
_CH7 = {'$m = 3$ and $c = 5$': lambda mv, cv: mv == 3 and cv == 5, '$m = 3$ and $c \\neq 5$': lambda mv, cv: mv == 3 and cv != 5,
        '$m \\neq 3$': lambda mv, cv: mv != 3, '$c \\neq 5$': lambda mv, cv: cv != 5}
_c, _o, _mt = stored(ITEMS['Ch7'])
_grid = [(mv, cv) for mv in (3, 4, -3) for cv in (5, 6, 0)]
_one = {(mv, cv): count_solutions(lines_of('y = 3x + %d; y = %dx + 5' % (cv, mv)), (x, y)) == 1 for mv, cv in _grid}
for _i, _t in enumerate(_o):
    _same = all(_CH7[_t](mv, cv) == _one[(mv, cv)] for mv, cv in _grid)
    ok(_same == (_i == _c), 'Ch7: choice %s %s the condition for exactly one solution' % (LETTER[_i], 'is' if _same else 'is not'))
    ok(_mt[_i] == (None if _i == _c else 'count-conditions-mixed'), 'Ch7: choice %s tag' % LETTER[_i])
    n_tagged += _mt[_i] is not None
ok(count_solutions(lines_of('y = 3x + 5; y = 3x + 5'), (x, y)) == 'inf' and count_solutions(lines_of('y = 3x + 6; y = 3x + 5'), (x, y)) == 0, 'Ch7: the two cases named in the check')
mc_done += 4
ok(mc_done == len(OPTS), 'every multiple-choice question was checked (%d of %d)' % (mc_done, len(OPTS)))

# the worked steps: the Answer line of each, built from the values computed here
for _i in range(len(B.STEPS)):
    _sp = SPEC['S%d' % (_i + 1)]
    _f = {'x': None, 'y': None, 'ask': None}
    if _sp.vars[0] in _sp.vals and _sp.vars[1] in _sp.vals:
        _f['x'], _f['y'] = tx(_sp.vals[_sp.vars[0]]), tx(_sp.vals[_sp.vars[1]])
    if _sp.ask:
        _f['ask'] = tx(_sp.value(_sp.ask))
    ok(_sp.say and _sp.say.format(**_f) in B.STEPS[_i]['sol'], 'step %d: the answer line reads %s' % (_i + 1, _sp.say.format(**_f)))
ok(SPEC['S7'].count == 0 and SPEC['S7q'].count == 'inf', 'step 7 and its quick check: no solution, infinitely many')



# =====================================================================================================
# Layer 2: every equation on the page, read from the text and tested in its unit.
# =====================================================================================================
# Lines stated with general letters, or as an illustration with no system behind it. Listed word for word.
GENERAL = {
    'R2': ['ax + by = c'],
    'R6': ['x = 3', 'ax + by = c', 'dx + ey = f'],
    'Ch7': ['y = 3x + c', 'y = mx + 5', 'm = 3', 'c = 5'],
}
# Equations the page shows as a mistake. Each one is tested to be false for its unit.
WRONG_ON_PURPOSE = {
    'R6': ['0 = 5'],
    'M4': ['y = 9'], 'M7': ['3s + 5l = 46'], 'M10': ['k = 15'],
    'S1': ['2x + 15x - 4 = 31'], 'S2': ['-2y = 16'], 'S3': ['20x + 12y = 5'],
    'P1': ['3x = 9 - 6'], 'P12': ['y = 3', '-3k = 4 + 10'],
}

def _residuals(sp):
    """For a system with no solution: what is left when one equation is substituted into the other (a nonzero number)."""
    out = []
    lns = [(l.subs(sp.vals), r.subs(sp.vals)) for l, r in sp.lines]
    from sympy import solve
    for i in (0, 1):
        for v in sp.vars:
            got = solve(lns[i][0] - lns[i][1], v)
            if len(got) == 1:
                res = simplify((lns[1 - i][0] - lns[1 - i][1]).subs(v, got[0]))
                if not res.free_symbols:
                    out.append(abs(res))
    return out

def holds_pair(L, Rt, sp, letters=True):
    """Is L = R right for this unit? Returns (True/False, how it was tested) or (None, why not)."""
    d = expand(L - Rt)
    if not letters:
        return simplify(d) == 0, 'numbers'
    if simplify(d) == 0:
        return True, 'identity'
    consts = {k: v for k, v in sp.vals.items() if k not in sp.vars} if sp else {}
    if sp and not d.free_symbols:                 # the letters cancel and a false statement is left: only right where the system has no solution
        return (sp.count == 0 and len(sp.lines) == 2 and abs(d) in _residuals(sp)), 'the contradiction of a system with no solution'
    if sp:
        for ln in sp.lines + sp.also:
            if proportional((L, Rt), ln) or proportional((L.subs(consts), Rt.subs(consts)), (ln[0].subs(consts), ln[1].subs(consts))):
                return True, 'a line of the unit'
        dv = simplify(d.subs(sp.vals))
        if not dv.free_symbols:
            return dv == 0, 'the values of the unit'
        if sp.count == 0 and len(sp.lines) == 2:
            dc = simplify(d.subs(consts))
            if not dc.free_symbols and dc != 0:
                return abs(dc) in _residuals(sp), 'the contradiction of a system with no solution'
    return None, 'cannot be tested'

n_statements = n_general = 0
def audit():
    global n_statements, n_general
    for uid in ORDER:
        sp = SPEC.get(uid)
        general, wrong = list(GENERAL.get(uid, [])), list(WRONG_ON_PURPOSE.get(uid, []))
        for st in statements(UNITS[uid]):
            if '\\ldots' in st.piece or '!=' in st.ops:
                n_general += 1
                continue
            if st.piece in GENERAL.get(uid, []):
                if st.piece in general:
                    general.remove(st.piece)
                n_general += 1
                continue
            ok(st.unreadable is None, '%s: can read $%s$ (%s)' % (uid, st.piece, st.unreadable))
            ok(sp is not None, '%s: a unit with an equation ($%s$) is typed in this file' % (uid, st.piece))
            # a link of a chain with no letter on either side ("$k = -1 \times 2 = -2$": the second link) is plain arithmetic
            _has = lambda t_: bool(re.search(r'[A-Za-z]', re.sub(r'\\[A-Za-z]+', '', t_)))
            results = [holds_pair(st.read[k], st.read[k + 1], sp, st.letters and (len(st.read) == 2 or _has(st.sides[k]) or _has(st.sides[k + 1]))) for k in range(len(st.read) - 1)]
            ok(all(r[0] is not None for r in results), '%s: $%s$ can be tested' % (uid, st.piece))
            truth = all(r[0] for r in results)
            if st.piece in WRONG_ON_PURPOSE.get(uid, []):
                if st.piece in wrong:
                    wrong.remove(st.piece)
                ok(not truth, '%s: $%s$ is shown as a mistake, so it is false here' % (uid, st.piece))
            elif st.false:
                ok(not truth and all(r[1] == 'numbers' for r in results), '%s: $%s$ is called false, and it is' % (uid, st.piece))
            else:
                ok(truth, '%s: $%s$ is true for this unit (%s)' % (uid, st.piece, ', '.join(r[1] for r in results)))
            n_statements += 1
        ok(not general, '%s: every GENERAL line is on the page (left over: %s)' % (uid, general))
        ok(not wrong, '%s: every WRONG_ON_PURPOSE line is on the page (left over: %s)' % (uid, wrong))
    for uid in list(GENERAL) + list(WRONG_ON_PURPOSE):
        ok(uid in UNITS, uid + ' is a unit')
audit()

# every equation typed here for a unit is printed in that unit (so the page and this file describe the same system)
for uid, sp in SPEC.items():
    printed = [(st.read[0], st.read[1]) for st in statements(UNITS[uid] + ' ' + ' '.join(OPTS.get(uid, []))) if st.unreadable is None and len(st.read) == 2 and '!=' not in st.ops]
    if uid in ('D1', 'F5', 'P6', 'S5q', 'Ch4', 'F6', 'E2', 'E5', 'Ch3a', 'Ch3b', 'R4C', 'M6', 'R8'):
        continue                                   # read from a graph, or the system is in words: the figure and stem checks below cover these
    for ln in sp.lines:
        ok(any(same_sides(ln, pr) or same_sides((ln[1], ln[0]), pr) for pr in printed), '%s: the equation %s = %s typed here is printed in the unit' % (uid, ln[0], ln[1]))
for uid, eqs in (('E2', 'x + y = 41; x - y = 9'), ('E5', '2l + 2w = 46; l = w + 5'), ('Ch3a', '2p + 3n = 13; 4p + 5n = 23'), ('Ch3b', '5a + 2p = 39; 2a + 5p = 45')):
    printed = [(st.read[0], st.read[1]) for st in statements(UNITS[uid]) if st.unreadable is None and len(st.read) == 2]
    ok(all(any(same_sides(ln, pr) for pr in printed) for ln in lines_of(eqs)), uid + ': the explanation writes the system typed here')


# ---------------------------------------------------------------- stacked sums and differences
_STACK = re.compile(r'\\begin\{array\}\{rrcr\}(.*?)\\end\{array\}', re.S)
n_stacks = 0
STACK_RESULT = {}                                  # unit -> [(position in the text, result equation)]
for uid in ORDER:
    for mm in _STACK.finditer(UNITS[uid]):
        rows = [r.strip() for r in mm.group(1).split('\\\\')]
        ok(len(rows) == 3 and rows[2].startswith('\\hline'), uid + ': a stack has two rows, a rule and a result')
        cells = [[c.strip() for c in r.replace('\\hline', '').split('&')] for r in rows]
        ok(all(len(c) == 4 and c[2] == '=' for c in cells), uid + ': each row is sign, left side, =, right side')
        op = cells[1][0]
        ok(cells[0][0] == '' and cells[2][0] == '' and op in ('+', '-'), uid + ': the sign sits on the second row')
        (l1, r1), (l2, r2), (l3, r3) = [(read(c[1]), read(c[3])) for c in cells]
        sg = 1 if op == '+' else -1
        ok(simplify(expand(l1 + sg * l2 - l3)) == 0, '%s: the left sides %s to %s' % (uid, 'add' if sg == 1 else 'subtract', cells[2][1]))
        ok(simplify(expand(r1 + sg * r2 - r3)) == 0, '%s: the right sides %s to %s' % (uid, 'add' if sg == 1 else 'subtract', cells[2][3]))
        sp = SPEC[uid]
        ok(proportional((l1, r1), sp.lines[0]) and proportional((l2, r2), sp.lines[1]), uid + ': the stacked rows are the two equations of the unit, in order')
        ok(holds_pair(l3, r3, sp)[0] is True, uid + ': the result row is true for the solution')
        STACK_RESULT.setdefault(uid, []).append((mm.end(), (l3, r3)))
        n_stacks += 1
ok(n_stacks == 5, 'five stacked sums and differences (found %d)' % n_stacks)


# ---------------------------------------------------------------- the operation words: "Multiply the first equation by 3", "Divide by 5", "Add the equations"
def _eq(tex):
    sp_ = _split(tex)
    ok(sp_ is not None and len(sp_[0]) == 2, 'an equation: ' + tex)
    return read(sp_[0][0]), read(sp_[0][1])

def _times(eq, k):
    return expand(eq[0] * k), expand(eq[1] * k)

def _typed(sp, which):
    lns = [(l.subs({k: v for k, v in sp.vals.items() if k not in sp.vars}), r.subs({k: v for k, v in sp.vals.items() if k not in sp.vars})) for l, r in sp.lines]
    return lns[0 if which == 'first' else 1]

def _before(uid, text, pos):
    """The equation just before a position: the last one in the running text, or the result row of a stack."""
    best = None
    clean = re.sub(r'\$\$\\begin\{array\}.*?\\end\{array\}\$\$', lambda mm: ' ' * len(mm.group(0)), text, flags=re.S)
    for mm in MATH.finditer(clean):
        if mm.end() <= pos:
            sp_ = _split(mm.group(1) or mm.group(2))
            if sp_ is not None and len(sp_[0]) == 2:
                best = (mm.end(), _eq(mm.group(1) or mm.group(2)))
    for endpos, eq in STACK_RESULT.get(uid, []):
        if endpos <= pos and (best is None or endpos > best[0]):
            best = (endpos, eq)
    return best[1] if best else None

n_ops = 0
def op_audit():
    global n_ops
    num = lambda t: read(t)
    for uid in ORDER:
        text, sp = UNITS[uid], SPEC.get(uid)
        for mm in re.finditer(r'[Mm]ultiply the (first|second) equation by \$([^$]+)\$( and the second by \$([^$]+)\$)?(?: to get|:) \$([^$]+)\$(?: and \$([^$]+)\$)?', text):
            ok(same_sides(_eq(mm.group(5)), _times(_typed(sp, mm.group(1)), num(mm.group(2)))), '%s: %s times the %s equation is $%s$' % (uid, mm.group(2), mm.group(1), mm.group(5))); n_ops += 1
            if mm.group(3):
                ok(mm.group(6) and same_sides(_eq(mm.group(6)), _times(_typed(sp, 'second'), num(mm.group(4)))), '%s: %s times the second equation is $%s$' % (uid, mm.group(4), mm.group(6))); n_ops += 1
            else:
                ok(mm.group(6) is None, uid + ': one multiplier, one new equation')
            if text[mm.end():].startswith(', which is the second equation'):
                ok(same_sides(_eq(mm.group(5)), _typed(sp, 'second')), uid + ': the multiple is the second equation'); n_ops += 1
        for mm in re.finditer(r'[Mm]ultiply the first equation by \$([^$]+)\$ and you get the second one', text):
            ok(same_sides(_times(_typed(sp, 'first'), num(mm.group(1))), _typed(sp, 'second')), '%s: %s times the first equation is the second' % (uid, mm.group(1))); n_ops += 1
        for mm in re.finditer(r'The (first|second) equation times \$([^$]+)\$ is \$([^$]+)\$', text):
            ok(same_sides(_eq(mm.group(3)), _times(_typed(sp, mm.group(1)), num(mm.group(2)))), '%s: the %s equation times %s is $%s$' % (uid, mm.group(1), mm.group(2), mm.group(3))); n_ops += 1
        for mm in re.finditer(r'\$([^$]+)\$ times the (first|second) equation(?: and \$([^$]+)\$ times the second both start with \$([^$]+)\$| is (the second equation|\$([^$]+)\$))', text):
            if mm.group(3):
                a1 = _times(_typed(sp, 'first'), num(mm.group(1)))[0].coeff(sp.vars[0]); a2 = _times(_typed(sp, 'second'), num(mm.group(3)))[0].coeff(sp.vars[0])
                ok(a1 * sp.vars[0] == read(mm.group(4)) and a2 * sp.vars[0] == read(mm.group(4)), '%s: both multiples start with $%s$' % (uid, mm.group(4))); n_ops += 1
            else:
                want = _typed(sp, 'second') if mm.group(5) == 'the second equation' else _eq(mm.group(6))
                ok(same_sides(_times(_typed(sp, mm.group(2)), num(mm.group(1))), want), '%s: %s times the %s equation' % (uid, mm.group(1), mm.group(2))); n_ops += 1
        for mm in re.finditer(r'Multiply each equation by \$([^$]+)\$: \$([^$]+)\$ and \$([^$]+)\$', text):
            ok(same_sides(_eq(mm.group(2)), _times(_typed(sp, 'first'), num(mm.group(1)))) and same_sides(_eq(mm.group(3)), _times(_typed(sp, 'second'), num(mm.group(1)))),
               '%s: each equation times %s' % (uid, mm.group(1))); n_ops += 2
        for mm in re.finditer(r'\$([^$=]+)\$ times \$([^$]+=[^$]+)\$ is \$([^$]+=[^$]+)\$', text):
            ok(same_sides(_times(_eq(mm.group(2)), num(mm.group(1))), _eq(mm.group(3))), '%s: %s times $%s$ is $%s$' % (uid, mm.group(1), mm.group(2), mm.group(3))); n_ops += 1
        for mm in re.finditer(r'twice the first equation is \$([^$]+)\$', text):
            ok(same_sides(_times(_typed(sp, 'first'), 2), _eq(mm.group(1))), uid + ': twice the first equation'); n_ops += 1
        for mm in re.finditer(r'[Dd]ivide by \$([^$]+)\$[:.](?:</strong>)? \$([^$]+)\$', text):
            prev = _before(uid, text, mm.start())
            ok(prev is not None and same_sides(_times(prev, 1 / num(mm.group(1))), _eq(mm.group(2))), '%s: the line before, divided by %s, is $%s$' % (uid, mm.group(1), mm.group(2))); n_ops += 1
        if sp and len(sp.lines) == 2 and sp.kind == 'solve':
            l1, l2 = sp.lines
            for mm in re.finditer(r'Add the equations: \$([^$]+=[^$]+)\$', text):
                ok(same_sides(_eq(mm.group(1)), (expand(l1[0] + l2[0]), l1[1] + l2[1])), '%s: the two equations add to $%s$' % (uid, mm.group(1))); n_ops += 1
            for mm in re.finditer(r'[Ss]ubtract(?:ing)? the (second|first) equation from the (first|second)(?:: | gives )\$([^$]+=[^$]+)\$', text):
                a, b_ = (l1, l2) if mm.group(1) == 'second' else (l2, l1)
                ok(same_sides(_eq(mm.group(3)), (expand(a[0] - b_[0]), a[1] - b_[1])), '%s: the difference of the two equations is $%s$' % (uid, mm.group(3))); n_ops += 1
op_audit()


# ---------------------------------------------------------------- numbers and points that stand alone in a sentence
_PLAIN = re.compile(r'^(-?)\\?\$?(\d[\d{},]*(?:\.\d+)?)$')
_FRACP = re.compile(r'^(-?)\\dfrac\{(\d+)\}\{(-?\d+)\}$')
_PT = re.compile(r'^\(\s*(-?[\d.]+|-?\\dfrac\{\d+\}\{\d+\})\s*,\s*(-?[\d.]+|-?\\dfrac\{\d+\}\{\d+\})\s*\)$')

def plain_number(piece):
    piece = piece.strip().rstrip('.,')
    if _PLAIN.match(piece) or _FRACP.match(piece):
        return nsimplify(read(piece), rational=True)
    return None

def allowed_numbers(sp):
    out = set(sp.nums)
    for t in re.findall(r'\d+(?:\.\d+)?', sp.system_text):
        out.add(nsimplify(pe(t), rational=True))
    for a, b_ in re.findall(r'(\d+)/(\d+)', sp.system_text):
        out.add(R(int(a), int(b_)))
    for ln in sp.lines:
        ex = expand(ln[0] - ln[1])
        for term in ex.as_ordered_terms():
            cf = term.as_coeff_Mul()[0]
            out.add(nsimplify(cf, rational=True)); out.add(nsimplify(-cf, rational=True))      # a coefficient is named with its sign; the other side of the equal sign flips it
    for v in sp.vals.values():
        out.add(nsimplify(v, rational=True))
    for v in sp.given.values():
        out.add(v)
    if sp.ask and not sp.ask.startswith('('):
        out.add(sp.value(sp.ask))
    for tag, rcs in sp.wrong.items():
        if isinstance(rcs, str):
            continue
        for rc in rcs:
            if rc is OneLine:
                continue
            got = sp.recipe(rc, as_point=bool(sp.ask and sp.ask.startswith('(')))
            for v in (got if isinstance(got, tuple) else (got,)):
                out.add(v)
    for v in (sp.stem or []):
        out.add(nsimplify(v, rational=True))
    return out

def allowed_points(sp):
    out = set()
    if all(v in sp.vals for v in sp.vars):
        out.add(sp.point())
    for pt_ in list(sp.pts) + list(sp.on):
        out.add(tuple(sp.value(c) if isinstance(c, str) else nsimplify(c, rational=True) for c in pt_))
    for tag, rcs in sp.wrong.items():
        if isinstance(rcs, str):
            continue
        for rc in rcs:
            if rc is not OneLine and sp.ask and sp.ask.startswith('('):
                out.add(sp.recipe(rc, as_point=True))
    for ln in sp.lines:                                        # a point named as an intercept of one of the unit's lines
        pass
    return out

n_numbers = n_points = 0
def number_audit():
    global n_numbers, n_points
    for uid in ORDER:
        sp = SPEC.get(uid)
        text = re.sub(r'\$\$\\begin\{array\}.*?\\end\{array\}\$\$', ' ', UNITS[uid], flags=re.S)
        nums = pts = None
        for mm in MATH.finditer(text):
            piece = (mm.group(1) or mm.group(2)).strip()
            v = plain_number(piece)
            if v is not None:
                ok(sp is not None, '%s: a unit with a number ($%s$) is typed in this file' % (uid, piece))
                nums = allowed_numbers(sp) if nums is None else nums
                ok(v in nums, '%s: the number $%s$ is one this file knows for the unit' % (uid, piece)); n_numbers += 1
                continue
            pm = _PT.match(piece)
            if pm:
                ok(sp is not None, '%s: a unit with a point ($%s$) is typed in this file' % (uid, piece))
                pts = allowed_points(sp) if pts is None else pts
                pt_ = (nsimplify(read(pm.group(1)), rational=True), nsimplify(read(pm.group(2)), rational=True))
                ok(pt_ in pts, '%s: the point $%s$ is one this file knows for the unit' % (uid, piece)); n_points += 1
number_audit()

# points said to be on a line
for uid, sp in SPEC.items():
    for pt_ in sp.on:
        sub = {sp.vars[0]: pt_[0], sp.vars[1]: pt_[1]}
        ok(simplify(sp.lines[0][0].subs(sub) - sp.lines[0][1].subs(sub)) == 0, '%s: (%s, %s) is on the first line' % (uid, pt_[0], pt_[1]))

# the numbers of each word problem, typed again
def stem_numbers(text):
    out = []
    for mm in MATH.finditer(text):
        v = plain_number(mm.group(1) or mm.group(2))
        if v is not None:
            out.append(v)
    return sorted(out)

def stem_text(uid):
    it = ITEMS.get(uid)
    if it is None:
        return None
    return it.get('prob') or it.get('stem') or it.get('q')

n_stems = 0
for uid, sp in SPEC.items():
    if sp.stem is None:
        continue
    want = sorted(nsimplify(v, rational=True) for v in sp.stem)
    st_ = stem_text(uid)
    if st_ is None:                                            # a rule example: its numbers are in the example
        have = stem_numbers(UNITS[uid])
        ok(all(have.count(v) >= want.count(v) for v in want), '%s: the example states %s' % (uid, want))
    else:
        ok(stem_numbers(st_) == want, '%s: the question states exactly %s (found %s)' % (uid, want, stem_numbers(st_)))
    n_stems += 1


# =====================================================================================================
# Layer 3: figures, Desmos, tags, balance.
# =====================================================================================================
FIG_T = {      # the lines of each graph, typed again; the unit that uses it
    'r4': ('y = x + 1; y = -2x + 7', 'R4A'), 'r6a': ('y = 2x - 1; y = -x + 2', None), 'r6b': ('y = x + 2; y = x - 2', None), 'r6c': ('y = 1/2 x + 1; y = 1/2 x + 1', None),
    's5': ('y = 3x - 5; x - 3y = -9', 'S5'), 'f_d1': ('y = x + 3; y = -2x', 'D1'), 'f_f5': ('y = 1/2 x + 3; y = 1/2 x - 1', 'F5'),
    'p6': ('y = -x + 1; y = x + 5', 'P6'), 'c4': ('y = -2x + 5', 'Ch4'),
}
FIG_COUNT = {'r6a': 1, 'r6b': 0, 'r6c': 'inf', 'r4': 1, 's5': 1, 'f_d1': 1, 'f_f5': 0, 'p6': 1}
ok(set(FIG_T) == set(B.FIG_SRC) == set(B.FIGS), 'every figure is typed here')
for name, (eqs, uid) in FIG_T.items():
    src, lns = B.FIG_SRC[name], lines_of(eqs)
    ok(len(src['lines']) == len(lns), name + ': the number of lines')
    for (m_, b_), ln in zip(src['lines'], lns):
        a, bb, c = coeffs(ln, (x, y))
        ok(abs(float(-a / bb) - m_) < 1e-9 and abs(float(c / bb) - b_) < 1e-9, '%s: the drawn line has slope %s and y-intercept %s' % (name, -a / bb, c / bb))
    xmin, xmax, ymin, ymax = src['box']
    if name in FIG_COUNT:
        ok(count_solutions(lns, (x, y)) == FIG_COUNT[name], '%s: the lines %s' % (name, {1: 'cross once', 0: 'are parallel', 'inf': 'are the same line'}[FIG_COUNT[name]]))
        if FIG_COUNT[name] == 1:
            pt_ = solve_unique(lns, (x, y))
            ok(pt_[x].q == 1 and pt_[y].q == 1 and xmin < pt_[x] < xmax and ymin < pt_[y] < ymax, name + ': the crossing point is on grid lines and inside the drawing')
            if src['points']:
                ok(src['points'] == [(pt_[x], pt_[y])], name + ': the marked point is the crossing point')
    else:
        for px, py in src['points']:
            ok(simplify(lns[0][0].subs({x: px, y: py}) - lns[0][1].subs({x: px, y: py})) == 0 and xmin < px < xmax and ymin < py < ymax, '%s: the marked point (%s, %s) is on the line' % (name, px, py))
        ok(len(src['points']) == 2, name + ': two marked points')
    for pm in re.finditer(r'\((-?\d+), (-?\d+)\)', B.FIGS[name].get('alt', '')):
        px, py = int(pm.group(1)), int(pm.group(2))
        ok(any(simplify(l.subs({x: px, y: py}) - r.subs({x: px, y: py})) == 0 for l, r in lns), '%s: the description names (%s, %s), a point on one of the lines' % (name, px, py))
        ok(xmin < px < xmax and ymin < py < ymax, '%s: (%s, %s) is inside the drawing' % (name, px, py))
    if uid:
        sp = SPEC[uid]
        ok(ITEMS[uid].get('fig') == name if uid in ITEMS else ('data-fig="%s"' % name) in B.RULES, '%s: used by %s' % (name, uid))
        typed = [(l.subs({k: v for k, v in sp.vals.items() if k not in sp.vars}), r.subs({k: v for k, v in sp.vals.items() if k not in sp.vars})) for l, r in sp.lines]
        ok(all(any(proportional(ln, t) for t in typed) for ln in lns), '%s: the graph shows the equations of %s' % (name, uid))
for _l in B.FIGS['r4']['lines']:
    ok(any(same_sides(_eq(_l['label'].replace('−', '-')), ln) for ln in lines_of(FIG_T['r4'][0])), 'r4: the label %s is one of its lines' % _l['label'])
ok(B.FIGS['r4']['points'][0]['label'] == '(2, 3)' and SPEC['R4A'].point() == (2, 3), 'r4: the point label is the solution')
ok([B.FIGS[n]['labels'][0]['text'] for n in ('r6a', 'r6b', 'r6c')] == ['one solution', 'no solution', 'infinitely many solutions'], 'the three small graphs are captioned in order')
ok(sorted(it['fig'] for it in ITEMS.values() if it.get('fig')) == sorted(n for n, (e, u) in FIG_T.items() if u and u != 'R4A'), 'each question graph is used once')

# no drawn line runs through an axis number or a letter
def _fig_boxes(o):
    PAD = 22
    w, h = o.get('w', 320), o.get('h', 240)
    xmin, xmax, ymin, ymax = o['xmin'], o['xmax'], o['ymin'], o['ymax']
    X = lambda v: PAD + (v - xmin) / (xmax - xmin) * (w - 2 * PAD)
    Y = lambda v: h - PAD - (v - ymin) / (ymax - ymin) * (h - 2 * PAD)
    out = []
    g = o.get('grid') or {}
    gl, gn, gy = g.get('label', 0), g.get('nudge', {}), g.get('ynudge', {})
    lab = lambda v: ('-' if v < 0 else '') + str(abs(v))
    if gl:
        k = math.ceil(xmin / gl)
        while k * gl <= xmax - 0.5:
            if k != 0:
                v = k * gl; tw = 6.5 * len(lab(v)); cx = X(v) + gn.get(str(v), 0)
                out.append(('x number ' + lab(v), cx - tw / 2, Y(0) + 5, cx + tw / 2, Y(0) + 15))
            k += 1
        k = math.ceil(ymin / gl)
        while k * gl <= ymax - 0.5:
            if k != 0 and k * gl not in g.get('skip', []):
                v = k * gl; tw = 6.5 * len(lab(v)); r = X(0) - 5 + gy.get(str(v), 0)
                out.append(('y number ' + lab(v), r - tw, Y(v) - 5, r, Y(v) + 5))
            k += 1
    ox = X(0) + (o['ox'] if o.get('ox') is not None else -12)
    out.append(('O', ox, Y(0) + 5, ox + 9.5, Y(0) + 15))
    for l in o.get('lines', []):
        if l.get('label'):
            x0, y0 = X(l['lx']) + l.get('dx', 0), Y(l['ly']) + l.get('dy', 0)
            out.append(('line label ' + l['label'], x0, y0 - 10, x0 + 6.2 * len(l['label']), y0 + 3))
    for p_ in o.get('points', []):
        if p_.get('label'):
            x0, y0 = X(p_['x']) + p_.get('dx', 8), Y(p_['y']) + p_.get('dy', -8)
            out.append(('point label ' + p_['label'], x0, y0 - 10, x0 + 6.2 * len(p_['label']), y0 + 3))
    segs = []
    for l in o.get('lines', []):
        m_, b_ = l['m'], l['b']
        c = [(xmin, m_ * xmin + b_), (xmax, m_ * xmax + b_)]
        if m_ != 0:
            c += [((ymin - b_) / m_, ymin), ((ymax - b_) / m_, ymax)]
        c = sorted(q for q in c if xmin - 1e-9 <= q[0] <= xmax + 1e-9 and ymin - 1e-9 <= q[1] <= ymax + 1e-9)
        if len(c) >= 2:
            segs.append((X(c[0][0]), Y(c[0][1]), X(c[-1][0]), Y(c[-1][1])))
    return out, segs, (w, h)

def _gap(seg, box):
    x1, y1, x2, y2 = seg; _, a, b_, c, d = box
    best = 1e9
    for i in range(401):
        t = i / 400; px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
        dx, dy = max(a - px, 0, px - c), max(b_ - py, 0, py - d)
        best = min(best, math.hypot(dx, dy))
    return best

n_labels = 0
for name, o in B.FIGS.items():
    bx, segs, (w, h) = _fig_boxes(o)
    for b_ in bx:
        ok(b_[1] >= 0 and b_[3] <= w + 0.5 and b_[2] >= 0 and b_[4] <= h + 0.5, '%s: "%s" is inside the drawing' % (name, b_[0]))
        ok(all(_gap(sg, b_) >= 1.5 for sg in segs), '%s: no line runs through "%s"' % (name, b_[0])); n_labels += 1

# ---------------------------------------------------------------- Load into Desmos
def desmos_lines(lst):
    """A Load list as equations; a slider line such as k=1 comes back as ('slider', letter, value)."""
    out = []
    for t in lst:
        mm = re.fullmatch(r'([a-wz])=(-?\d+)', t)
        if mm:
            out.append(('slider', mm.group(1), int(mm.group(2))))
        else:
            out.append(_eq(t))
    return out

def check_load(where, lst, sp, rename=None):
    got = desmos_lines(lst)
    eqs = [g for g in got if g[0] != 'slider']
    sliders = [g for g in got if g[0] == 'slider']
    sub = {SYM[a]: SYM[b_] for a, b_ in (rename or {}).items()}
    typed = [(l.subs(sub, simultaneous=True), r.subs(sub, simultaneous=True)) for l, r in sp.lines[:2]]
    ok(len(eqs) == len(typed) and all(same_sides(e, t) for e, t in zip(eqs, typed)), '%s: the lines loaded into Desmos are the equations of the unit' % where)
    consts = [c for c in sp.consts]
    ok(sorted(str(c) for c in consts) == sorted(g[1] for g in sliders), '%s: one slider for each unknown constant' % where)
    for g in sliders:
        ok(g[2] == 1 and sp.vals[SYM[g[1]]] != 1, '%s: the slider for %s starts at 1, which is not the answer' % (where, g[1]))
    ok(all(set((e[0] - e[1]).free_symbols) <= {x, y} | set(consts) for e in eqs), '%s: Desmos lines use x and y' % where)

n_loads = 0
LOAD_RENAME = {'P8': {'n': 'x', 's': 'y'}, 'Ch3': {'s': 'x', 'd': 'y'}}
for uid, it in ITEMS.items():
    if it.get('desmos'):
        check_load(uid, it['desmos'], SPEC[uid], LOAD_RENAME.get(uid)); n_loads += 1
_rule_loads = re.findall(r'onclick="loadDesmos\(\[(.*?)\]\)"', B.RULES)
ok(len(_rule_loads) == 4, 'four Load buttons on the Rules tab')
for _txt, _uid, _ren in zip(_rule_loads, ('R4B', 'R5A', 'R6C', 'R7A'), (None, {'s': 'x', 'l': 'y'}, None, None)):
    check_load('rule button for ' + _uid, [t.strip().strip("'").replace('\\\\', '\\') for t in _txt.split(',')], SPEC[_uid], _ren); n_loads += 1
ok(n_loads == 14, 'fourteen Load into Desmos lists (found %d)' % n_loads)
# the Desmos mock rows show the same lines as the button under them
_dz = re.findall(r'<div class="dz-x">\$(.*?)\$</div>', B.RULES)
ok(len(_dz) == 5 and [same_sides(_eq(t), ln) for t, ln in zip(_dz[:2], SPEC['R4B'].lines)] == [True, True], 'the Rule 4 mock shows the system of Example B')
ok(same_sides(_eq(_dz[2]), SPEC['R7A'].lines[0]) and same_sides(_eq(_dz[3]), SPEC['R7A'].lines[1]) and same_sides(_eq(_dz[4]), (SYM['k'], SPEC['R7A'].vals[SYM['k']])), 'the Rule 7 mock shows the system of Example A and the value of k')

# ---------------------------------------------------------------- Desmos badges and the moves they name
BADGES = {'4': (1, 3, 'Intersections'), '5': (2, 3, 'square brackets'), '6': (1, 4, 'Count the solutions'), '7': (1, 5, 'Slide an unknown constant')}
import series_links as L
_DZ_FILE = {1: 'SAT-Desmos-1-Core-Moves', 2: 'SAT-Desmos-2-Next-Steps'}
_DZ_TITLE = {1: 'SAT Desmos 1: Core Moves', 2: 'SAT Desmos 2: Next Steps'}
_rule_html = {re.search(r'Rule (\d+)</span>', p_).group(1): p_ for p_ in _parts[1:]}
for _n, _p in _rule_html.items():
    _b = re.findall(r'<a class="dz-badge" href="([^"]+)"[^>]*title="([^"]+)"', _p)
    if _n not in BADGES:
        ok(not _b, 'Rule %s has no Desmos badge' % _n); continue
    _sheet, _move, _word = BADGES[_n]
    ok(len(_b) == 1 and _b[0][0].endswith('/test-prep/sat/%s.html#move-%d' % (_DZ_FILE[_sheet], _move)), 'Rule %s: the badge opens Desmos %d, Move %d' % (_n, _sheet, _move))
    _name = L.MOVES['d%d' % _sheet][str(_move)]
    ok(_word in _name and _b[0][1] == '%s, Move %d: %s' % (_DZ_TITLE[_sheet], _move, _name), 'Rule %s: the badge names the move "%s"' % (_n, _name))
    ok(re.search(r'Move %d of <a href="[^"]+/%s\.html"[^>]*>%s</a>' % (_move, _DZ_FILE[_sheet], re.escape(_DZ_TITLE[_sheet])), _p), 'Rule %s: the note names Move %d of %s' % (_n, _move, _DZ_TITLE[_sheet]))
    ok(os.path.exists(os.path.join(B.ROOT, 'test-prep/sat', _DZ_FILE[_sheet] + '.html')), 'the Desmos sheet is in the library')
    _page = open(os.path.join(B.ROOT, 'test-prep/sat', _DZ_FILE[_sheet] + '.html'), encoding='utf-8').read()
    ok('id="move-%d"' % _move in _page, 'Desmos %d has a Move %d to open' % (_sheet, _move))
ok(dict(B.DESMOS_MOVES) == {(s_, m_): L.MOVES['d%d' % s_][str(m_)] for s_, m_, w_ in BADGES.values()}, 'the builder names the same four moves')

# ---------------------------------------------------------------- tags
def skill_of(uid):
    """A quick check takes the skill of its worked step."""
    return ITEMS[uid].get('skill') or ITEMS[uid[:-1]]['skill']
ok(all('skill' in ITEMS[u] or (u[0] == 'S' and u.endswith('q')) for u in ITEMS), 'every question carries a skill id; a quick check without one takes its step\'s')
ok(set(B.SKILLS) >= {skill_of(u) for u in ITEMS}, 'every skill id is in the skill table')
for uid in QUESTIONS:
    it = ITEMS[uid]
    ok(skill_of(uid) in B.SKILLS, uid + ': has a skill id')
    if uid in OPTS:
        c_, o_, mt_ = stored(it)
        ok(mt_ is not None and len(mt_) == len(o_) == 4 and mt_[c_] is None and all(t in B.MISTAKES for i_, t in enumerate(mt_) if i_ != c_), uid + ': every wrong choice has a mistake id from the table')
    else:
        ok(all(m_['t'] in B.MISTAKES for m_ in it.get('miss', [])), uid + ': every tagged wrong answer has a mistake id from the table')
_used = {t for it in ITEMS.values() for t in (it.get('mt') or []) if t} | {m_['t'] for it in ITEMS.values() for m_ in it.get('miss', [])}
ok(_used == set(B.MISTAKES), 'every mistake id in the table is used, and no other')
ok(all(re.fullmatch(r'[a-z]+(-[a-z]+)*', t) for t in B.MISTAKES), 'the mistake keys of the page are short names')
ok(all(lbl and tip and tip.endswith('.') for lbl, tip, lid in B.MISTAKES.values()), 'each mistake has a label and a what-to-check line')
ok(not any(re.search(r'\b(wrong|wrongly|trap|traps|trick|tricks)\b|!|\u2014|\u2013', lbl, re.I) for lbl, tip, lid in B.MISTAKES.values()), 'no label uses a word the tagging guide retires')
# the ids of the shared mistake list (mistakes.json, version 1 of 2026-12-25), typed again: how many keys of this page stand for each
LIST_IDS = {'misread.other-quantity': 5, 'misread.stopped-early': 2, 'misread.missed-condition': 1, 'concept.input-output-swapped': 1,
            'signs.distribute-negative': 2, 'signs.subtract-negative': 1, 'signs.moved-term': 1, 'signs.product-sign': 1, 'signs': 2,
            'procedure.distributed-first-term-only': 1, 'procedure.not-every-term': 1, 'procedure.multiply-divide-reversed': 1, 'procedure.divided-without-flipping': 1, 'procedure': 3,
            'arithmetic': 1, 'setup.added-for-multiplied': 1, 'setup.averaged-rates': 1, 'setup.rates-on-other-unknowns': 1, 'setup.count-and-amount-mixed': 2,
            'data': 2, 'formula': 1, 'concept.same-slope-not-checked': 1, 'concept.no-solution-all-solutions-swapped': 1, 'concept.number-for-special-case': 1,
            'concept.special-case-for-one-solution': 1, 'concept.two-solutions-for-two-lines': 1, 'concept': 4}
PROPOSED = ['concept.two-solutions-for-two-lines', 'setup.count-and-amount-mixed', 'setup.rates-on-other-unknowns']
from collections import Counter as _Counter
ok(dict(_Counter(lid for lbl, tip, lid in B.MISTAKES.values())) == LIST_IDS, 'each key of the page stands for the list id typed here')
ok(all(lid in B.LIST_TYPES or (lid.split('.')[0] in B.LIST_TYPES and re.fullmatch(r'[a-z]+\.[a-z0-9]+(-[a-z0-9]+)*', lid)) for lid in LIST_IDS), 'a list id is a math type, or type.name')
ok([n_['id'] for n_ in B.NEW_MISTAKES] == PROPOSED, 'the mistakes this sheet proposes for the list')
for n_ in B.NEW_MISTAKES:
    ok(set(n_) == {'id', 'label', 'what', 'check'} and all(n_[f_].strip() for f_ in n_) and n_['check'].startswith('Check') and n_['check'].endswith('.') and n_['what'].endswith('.'),
       'proposed mistake %s: a label, what happened, and a line that starts with Check' % n_['id'])
    ok(not re.search(r'\b(wrong|wrongly|trap|traps|trick|tricks)\b|!|\u2014|\u2013', n_['label'] + n_['what'] + n_['check'], re.I), 'proposed mistake %s: no retired word' % n_['id'])
# when the list itself is at hand (the project files, or the path in LCC_MISTAKES), every id is looked up in it
_list_path = os.environ.get('LCC_MISTAKES', '/mnt/project-files/diagnostic-platform/mistakes.json')
LIST_CHECKED = os.path.exists(_list_path)
if LIST_CHECKED:
    _lst = json.load(open(_list_path, encoding='utf-8'))
    _named, _types = {m_['id'] for m_ in _lst['mistakes']}, {t_['id'] for t_ in _lst['types'] if t_['section'] in ('math', 'both')}
    ok(set(B.LIST_TYPES) == _types, 'LIST_TYPES is the list\'s ten math types')
    for lid in LIST_IDS:
        ok((lid in _named) != (lid in PROPOSED) if '.' in lid else lid in _types, 'the mistake list has %s%s' % (lid, ' (or this sheet proposes it)' if '.' in lid else ' as a type'))
_SKILL_OF = {'R1': 'system-solve-substitution', 'R2': 'system-solve-elimination', 'R3': 'system-solve-for-an-expression', 'R4': 'system-solve-by-graph',
             'R5': 'system-from-words', 'R6': 'system-solution-count-from-equations', 'R7': 'system-find-constant-no-solution', 'R8': 'system-find-constant-from-solution'}
ok([s_['skill'] for s_ in B.STEPS] == ['system-solve-substitution', 'system-solve-elimination', 'system-elimination-multiply-first', 'system-solve-for-an-expression', 'system-solve-by-graph',
                                       'system-from-words', 'system-solution-count-from-equations', 'system-find-constant-no-solution', 'system-find-constant-from-solution'], 'the worked steps carry the skills of their rules')
# kind of question against its skill id: a skill names what the question asks
for uid in QUESTIONS:
    sk, sp = skill_of(uid), SPEC[uid]
    if sk in ('system-find-constant-no-solution',):
        ok(sp.kind == 'none' or uid == 'Ch5', uid + ': a no-solution constant question')
    if sk == 'system-find-constant-infinite-solutions':
        ok(sp.kind == 'inf', uid + ': an infinitely-many constant question')
    if sk == 'system-find-constant-from-solution':
        ok(sp.kind == 'point', uid + ': a constant from a known solution')
    if sk in ('system-solution-count-from-equations', 'system-solution-count-from-graph'):
        ok(sp.kind in ('count', 'lines'), uid + ': a number-of-solutions question')
    if sk == 'system-solve-for-an-expression':
        ok(sp.ask and len(pe(sp.ask).free_symbols) >= 1 and pe(sp.ask) not in sp.vars, uid + ': asks for an expression')
    if sk in ('system-solve-substitution', 'system-solve-elimination', 'system-elimination-multiply-first'):
        ok(sp.kind == 'solve', uid + ': a system to solve')
    if sk == 'system-check-point':        # points to test in one system (D3), or one point to test in four systems (D5)
        _o = stored(ITEMS[uid])[1] if uid in OPTS else []
        ok(uid in OPTS and ((sp.kind == 'solve' and sp.ask == '(x, y)' and all(_PAIR.match(o_.strip()) for o_ in _o)) or
                            (sp.kind == 'lines' and set(sp.given) == set(sp.vars) and all(len(option_eqs(o_)) == 2 for o_ in _o))), uid + ': a point is tested in both equations')

# ---------------------------------------------------------------- the tag file (python3 build_systems.py --tags)
# What the question bank and the skill tree read. Each entry is compared with the question it stands for.
TF = B.tag_export()
ok(TF['guide'] == 1 and TF['source'] == B.SOURCE == 'sat-math-systems-of-equations' and TF['title'] == 'SAT Math: Systems of Equations' and TF['published'] is True and
   TF['tagged_by'] == 'builder' and TF['file'] == 'test-prep/sat/SAT-Math-Systems-of-Equations.html' and TF['new_mistakes'] == B.NEW_MISTAKES, 'tag file: its header')
_TKEY = {}
for _i in range(len(B.STEPS)): _TKEY['S%dq' % (_i + 1)] = 'quick-%02d' % (_i + 1)
_n = 0
for _s, _sec in enumerate(B.FLUENCY):
    for _j in range(len(_sec['items'])):
        _n += 1; _TKEY['%s%d' % ('ABCDEFG'[_s], _j + 1)] = 'skill-%02d' % _n
for _i in range(len(B.GAUNTLET)): _TKEY['P%d' % (_i + 1)] = 'practice-%02d' % (_i + 1)
for _i, _q in enumerate(B.CHALLENGE):
    _TKEY['Ch%d' % (_i + 1)] = 'challenge-%02d' % (_i + 1)
    for _j in range(len(_q.get('extras', []))): _TKEY['Ch%d%s' % (_i + 1, 'abc'[_j])] = 'challenge-%02d%s' % (_i + 1, 'abc'[_j])
for _i in range(len(B.EXIT)): _TKEY['X%d' % (_i + 1)] = 'exit-%02d' % (_i + 1)
ok(set(_TKEY) == set(QUESTIONS) and len(TF['questions']) == len(QUESTIONS), 'tag file: one entry for each question')
_TQ = {q_['id']: q_ for q_ in TF['questions']}
ok(len(_TQ) == len(TF['questions']), 'tag file: no id is used twice')
_STRAT = {'d1.3': 'desmos-intersection', 'd1.4': 'desmos-intersection', 'd1.5': 'desmos-slider', 'match': 'pattern-match', 'point': 'points-currency', 'choices': 'backsolve'}
_DIFF = {'Easy': 'easy', 'Medium': 'medium', 'Medium-hard': 'hard', 'Hard': 'hard'}
n_tf_wrong = 0
for uid in QUESTIONS:
    q_ = _TQ.get('sat-math-systems-of-equations:' + _TKEY[uid])
    ok(q_ is not None, 'tag file: %s is %s' % (uid, _TKEY[uid]))
    if q_ is None:
        continue
    it = ITEMS[uid]
    ok(q_['skill'] == skill_of(uid) and q_['set'] == 'practice' and q_['difficulty'] in ('easy', 'medium', 'hard'), 'tag file: %s has its skill, the practice set and a difficulty' % uid)
    if 'diff' in it:
        ok(q_['difficulty'] == _DIFF[it['diff']], 'tag file: %s is %s, as the page labels it' % (uid, it['diff']))
    if re.fullmatch(r'Ch\d[abc]', uid):
        ok(q_['difficulty'] == 'medium', 'tag file: the extra rep %s is medium' % uid)
    _fam = re.match(r'Ch\d', uid).group(0) if uid.startswith('Ch') and ITEMS[re.match(r'Ch\d', uid).group(0)].get('extras') else None
    ok(q_.get('family') == ('sat-math-systems-of-equations:' + _TKEY[_fam] if _fam else None), 'tag file: %s and the family of a challenge question with extra reps' % uid)
    _codes = (L.QTAGS['SAT-Math-Systems-of-Equations'].get(uid.replace('Ch', 'C'), '') if re.fullmatch(r'(P|Ch)\d+', uid) else '').split()
    ok(q_.get('strategies', []) == list(dict.fromkeys(_STRAT[c_] for c_ in _codes)), 'tag file: %s names the strategies of its question tags' % uid)
    ok(0 < len(q_['preview']) <= 300 and '\\' not in q_['preview'] and '$$' not in q_['preview'] and '<' not in q_['preview'], 'tag file: %s has a short plain preview' % uid)
    if uid in OPTS:
        c_, o_, mt_ = stored(it)
        ok(q_['format'] == 'choice' and q_['answer'] == LETTER[c_] and 'wrong' not in q_, 'tag file: %s is a choice question with the answer %s' % (uid, LETTER[c_]))
        ok(q_['choices'] == {LETTER[i_]: {'mistake': B.MISTAKES[t_][2], 'note': B.MISTAKES[t_][0] + '.'} for i_, t_ in enumerate(mt_) if i_ != c_}, 'tag file: %s names the list id of each wrong choice' % uid)
        n_tf_wrong += len(q_['choices'])
    else:
        ok(q_['format'] == 'typed' and q_['answer'] == str(it['accept'][0]) and 'choices' not in q_, 'tag file: %s is a typed question with its answer' % uid)
        ok([(w_['value'], w_['mistake'], w_['note']) for w_ in q_['wrong']] == [(str(a_), B.MISTAKES[m_['t']][2], B.MISTAKES[m_['t']][0] + '.') for m_ in it.get('miss', []) for a_ in m_['a']],
           'tag file: %s lists each recognized wrong answer with its list id' % uid)
        n_tf_wrong += len(q_['wrong'])
ok(n_tf_wrong == n_tagged, 'tag file: it carries the %d tagged wrong answers the checks recomputed (it has %d)' % (n_tagged, n_tf_wrong))
ok(dict(_Counter(q_['difficulty'] for q_ in TF['questions'])) == {'easy': 34, 'medium': 40, 'hard': 9}, 'tag file: 34 easy, 40 medium and 9 hard questions')

# ---------------------------------------------------------------- balance: where the correct choice sits, and how long it is
def visible(text):
    t = re.sub(r'\\dfrac\{([^{}]*)\}\{([^{}]*)\}', r'\1/\2', text)
    t = t.replace('\\neq', '≠').replace('\\$', '$').replace('\\cdot', '·')
    return re.sub(r'[\\{}$]', '', t)

_pos = [0, 0, 0, 0]; _longest = _wordy = 0
for uid in OPTS:
    c_, o_, mt_ = stored(ITEMS[uid])
    _pos[c_] += 1
    lens = [len(visible(t)) for t in o_]
    if max(lens) >= 12:                                         # choices in words or equations; number choices are all short
        _wordy += 1
        _longest += lens[c_] == max(lens) and lens.count(max(lens)) == 1
ok(sum(_pos) == len(OPTS) == 31, '31 multiple-choice questions')
ok(min(_pos) >= 6 and max(_pos) <= 10, 'the correct choice is spread over A to D (%s)' % _pos)
ok(_longest * 4 <= _wordy, 'the correct choice is the longest one in at most a quarter of the questions with choices in words (%d of %d)' % (_longest, _wordy))
for tab, ids in (('practice', [u for u in OPTS if u[0] == 'P']), ('skill practice', [u for u in OPTS if u[0] in 'ABCDEFG' and not u.startswith('Ch')])):
    cnt = [sum(1 for u in ids if stored(ITEMS[u])[0] == k) for k in range(4)]
    ok(max(cnt) * 2 <= len(ids) and min(cnt) >= 1, 'in %s no letter is the answer more than half the time (%s)' % (tab, cnt))
_seq = [stored(ITEMS[u])[0] for u in OPTS]
ok(all(not (_seq[i] == _seq[i + 1] == _seq[i + 2] == _seq[i + 3]) for i in range(len(_seq) - 3)), 'no letter is the answer four times in a row')

# the "Choice B is ..." sentences name the right choices
CHOICE_SAYS = {
    'P1': {'D': 'swap-coordinates', 'A': 'move-term', 'C': 'dropped-term'},
    'P3': {'A': 'swap-totals', 'B': 'swap-rates', 'D': 'combined-rates'},
    'P6': {'D': 'reversed-subtraction', 'C': 'other-expression', 'B': 'variable-not-expression'},
    'P7': {'C': 'point-one-equation'},
    'P9': {'B': 'multiplier-upside-down', 'C': 'add-not-multiply'},
    'P10': {'D': 'solution-meaning'},
    'P12': {'B': 'other-variable', 'C': 'dropped-negative', 'A': 'move-term'},
}
for uid in ORDER:
    named = re.findall(r'Choice ([A-D])\b', UNITS[uid])
    ok(sorted(named) == sorted(CHOICE_SAYS.get(uid, {})), '%s: the choices named in the text are %s' % (uid, sorted(CHOICE_SAYS.get(uid, {}))))
    for letter, tag in CHOICE_SAYS.get(uid, {}).items():
        ok(stored(ITEMS[uid])[2][LETTER.index(letter)] == tag, '%s: Choice %s is the %s choice' % (uid, letter, tag))

# =====================================================================================================
# Layer 2b: the sentences around the equations.
# The planted-error test of 2026-12-25 showed which numbers the layers above let through: step numbers and
# rule numbers, a stand-alone expression ("the term $5l$"), an "A is B" sentence, and a number that is right
# for the unit but wrong for its sentence ("is $3$ times the left side"). Each kind has a check here.
# =====================================================================================================
from sympy import Add, ilcm

# ---------------------------------------------------------------- step numbers, step names, rule numbers, figure slots
_RULE_NAMES = re.findall(r'<span class="rname">(.*?)</span>', _rules)
_RULE_ESS = ['ref-rule ess' in p_[:40] for p_ in _parts[1:]]
ok(len(_RULE_NAMES) == N_RULES == len(_RULE_ESS), 'one name for each rule')
_step_rule = []
for _i, _s in enumerate(B.STEPS):
    _m = re.fullmatch(r'Rule (\d+)(, continued)?: (.*)', _s['name'])
    ok(_m, 'S%d: the step is named "Rule n: name"' % (_i + 1))
    _n = int(_m.group(1)); _step_rule.append(_n)
    if _m.group(2):
        ok(_i > 0 and _step_rule[_i - 1] == _n, 'S%d: "continued" follows a step of the same rule' % (_i + 1))
    else:
        ok(_RULE_NAMES[_n - 1] == _m.group(3) or _RULE_NAMES[_n - 1].startswith(_m.group(3) + ':'), 'S%d: the step carries the name of Rule %d' % (_i + 1, _n))
    ok(_s['ess'] == _RULE_ESS[_n - 1], 'S%d: starred like its rule' % (_i + 1))
ok(_step_rule == [1, 2, 2, 3, 4, 5, 6, 7, 8], 'the worked steps follow the rules in order')
ok(B.LAST_STARRED_STEP_INDEX == max(i_ for i_, s_ in enumerate(B.STEPS) if s_['ess']), 'the last starred step')
ok(_RULE_ESS == [True] * 7 + [False], 'Rules 1 to 7 are starred and Rule 8 is not')

RULE_MENTIONS = {'R7': [6], 'TAB3_TOOLBAR': [8]}          # a rule named outside its own card or step: "This is Rule 6 used backward", "the unstarred Rule 8"
n_labels2 = 0
for uid in ORDER:
    _t = UNITS[uid]
    _got = [int(v) for a_, b_ in re.findall(r'\bRules? (\d+)((?:,? (?:and|to|or) \d+)*)', _t) for v in [a_] + re.findall(r'\d+', b_)]
    if uid == 'R0':
        _want = list(range(1, N_RULES + 1))
    elif re.fullmatch(r'R\d', uid):
        _want = [int(uid[1])] + RULE_MENTIONS.get(uid, [])
    elif re.fullmatch(r'S\d', uid):
        _want = [_step_rule[int(uid[1]) - 1]]
    else:
        _want = RULE_MENTIONS.get(uid, [])
    ok(_got == _want, '%s: the rules it names are %s (found %s)' % (uid, _want, _got)); n_labels2 += 1
    for _word in ('Step', 'Route'):
        _st = re.findall(_word + r' (\d+):', _t)
        ok(_st == [str(k_) for k_ in range(1, len(_st) + 1)], '%s: its %ss are numbered 1 to %d in order (found %s)' % (uid, _word.lower(), len(_st), _st)); n_labels2 += 1
ok(not _RULE_ESS[8 - 1], 'the skill practice note calls Rule 8 unstarred, and it is')

_slots = re.findall(r'data-fig="([^"]+)"', B.RULES)
_figs_used = _slots + [it_['fig'] for it_ in ITEMS.values() if it_.get('fig')]
ok(sorted(_figs_used) == sorted(B.FIGS), 'every figure is placed once, and every place names a figure (%s)' % sorted(_figs_used))
ok(all(('data-fig="%s"' % nm_) in _rule_html[nm_[1]] for nm_ in _slots), 'a figure named r4 or r6a sits in the card of that rule')

# ---------------------------------------------------------------- stand-alone expressions
# An expression with a letter and no equal sign ("the term $5l$", "both equations have $4x$", "replace $y$ with $(5 - 2x)$")
# has to be a side or a term of an equation of its unit, or the expression the question asks for. Anything else is typed here.
EXPR_OK = {
    'R0': ['x + y'], 'TAKEAWAY_PROMPT': ['x + y'],
    'R1': ['2(2x - 5)', '4x - 10'],
    'R2': ['+3y', '-3y', '5x', '5x'],
    'R6': ['\\dfrac{a}{d}', '\\dfrac{b}{e}', '\\dfrac{c}{f}'],
    'M2': ['2y', '2(2x - 5)', '4x - 10', '2 \\cdot 2x - 5'],
    'S4': ['x - y'], 'S5': ['xy'],
    'B7': ['12x'], 'P6': ['y - x', 'x + y'], 'Ch4': ['-2x - 3'], 'Ch5': ['\\dfrac{a}{b}', '\\dfrac{a}{b}'],
}
NUMEXPR_OK = {'R5': ['\\times'], 'R6C': ['3 \\times 6'], 'M9': ['0 + 4(0)'], 'Ch2': ['-3 \\div \\left(-\\dfrac{1}{2}\\right)', '-3 \\times (-2)']}       # no letter and no equal sign; the sentence checks below read them
_PT_LETTER = re.compile(r'^\(\s*(-?\d+|[a-z])\s*,\s*(-?\d+|[a-z])\s*\)$')
_RELS = re.compile(r'=|<|>|\\neq|\\leq?(?![A-Za-z])|\\geq?(?![A-Za-z])|&lt;|&gt;')

def _sides_and_terms(uid):
    sp = SPEC.get(uid)
    sides = []
    for st in statements(UNITS[uid] + ' ' + ' '.join(OPTS.get(uid, []))):
        if st.unreadable is None:
            sides += list(st.read)
    if sp:
        consts = {k_: v_ for k_, v_ in sp.vals.items() if k_ not in sp.vars}
        for l_, r_ in sp.lines + sp.also:
            sides += [l_, r_, l_.subs(consts), r_.subs(consts)]
    terms = set()
    for s_ in sides:
        for t_ in Add.make_args(expand(s_)):
            terms.add(t_); terms.add(-t_)
    return sides, terms

n_exprs = 0
def expression_audit():
    global n_exprs
    for uid in ORDER:
        sp = SPEC.get(uid)
        text = re.sub(r'\$\$\\begin\{array\}.*?\\end\{array\}\$\$', ' ', UNITS[uid], flags=re.S)
        allowed, allowed_num = list(EXPR_OK.get(uid, [])), list(NUMEXPR_OK.get(uid, []))
        sides = terms = None
        for mm in MATH.finditer(text):
            piece = (mm.group(1) or mm.group(2)).strip()
            bare = piece.rstrip('.,')
            asks = False
            if _RELS.search(bare):
                if not (bare.endswith('=') and not _RELS.search(bare[:-1])):
                    continue                                                  # an equation: the audit above
                bare, asks = bare[:-1].strip(), True                          # "$5x =$" at the end of a question: the thing asked for
                if bare == '':
                    continue                                                  # a bare equal sign in front of an answer box
            if plain_number(bare) is not None or _PT.match(bare):
                continue                                                      # the number audit
            pl = _PT_LETTER.match(bare)
            if pl:
                for pos_, c_ in enumerate(pl.groups()):
                    if re.fullmatch(r'-?\d+', c_):
                        ok(sp is not None and sp.given.get(sp.vars[pos_]) == int(c_), '%s: the point $%s$ gives %s = %s, as typed here' % (uid, bare, sp.vars[pos_] if sp else '?', c_))
                    else:
                        ok(sp is None or uid.startswith('R') and len(uid) == 2 or SYM[c_] == sp.vars[pos_], '%s: the point $%s$ names the variables in order' % (uid, bare))
                n_exprs += 1
                continue
            if not re.search(r'[A-Za-z]', re.sub(r'\\[A-Za-z]+', '', bare)):
                ok(bare in allowed_num, '%s: the arithmetic $%s$ is typed in NUMEXPR_OK (%r)' % (uid, bare, mm.group(0)))
                if bare in allowed_num:
                    allowed_num.remove(bare)
                n_exprs += 1
                continue
            try:
                e_ = read(bare)
            except Unreadable as err:
                ok(False, '%s: can read $%s$ (%s)' % (uid, bare, err)); continue
            if e_.is_Symbol:
                if asks:
                    ok(sp is not None and sp.ask is not None and not sp.ask.startswith('(') and pe(sp.ask) == e_, '%s: the question ends with $%s =$, the variable typed here as asked' % (uid, bare)); n_exprs += 1
                continue
            n_exprs += 1
            if bare in allowed:
                allowed.remove(bare); continue
            if asks:
                ok(sp is not None and sp.ask is not None and simplify(pe(sp.ask) - e_) == 0, '%s: the question ends with $%s =$, the expression typed here as asked' % (uid, bare)); continue
            if sides is None:
                sides, terms = _sides_and_terms(uid)
            good = any(simplify(e_ - s_) == 0 for s_ in sides) or e_ in terms or expand(e_) in terms
            if not good and sp is not None and sp.ask and not sp.ask.startswith('('):
                good = simplify(pe(sp.ask) - e_) == 0
            ok(good, '%s: $%s$ is a side or a term of an equation of the unit, or what the question asks for' % (uid, bare))
        ok(not allowed, '%s: every EXPR_OK line is on the page (left over: %s)' % (uid, allowed))
        ok(not allowed_num, '%s: every NUMEXPR_OK line is on the page (left over: %s)' % (uid, allowed_num))
    for uid in list(EXPR_OK) + list(NUMEXPR_OK):
        ok(uid in UNITS, uid + ' is a unit')
expression_audit()

# ---------------------------------------------------------------- "A is B", "A becomes B", "A is not B"
_IS = re.compile(r'\$([^$]+)\$(,? which is| is not| is| becomes)(?: the same as)? \$([^$]+)\$(?! divided by| times| more| less| units)')
IS_NOT = {'R6C': [('10', '3 \\times 6')], 'M9': [('0 + 4(0)', '6')], 'F3': [('6', '10')], 'Ch5': [('b', '0')]}     # each has its own sentence check below, or is a condition
n_is = 0
def _is_pairs(text):
    for mm in _IS.finditer(text):
        yield mm.group(1).strip(), mm.group(2).strip(' ,'), mm.group(3).strip().rstrip('.,')

def is_audit():
    global n_is
    for uid in ORDER:
        sp = SPEC.get(uid)
        nots = list(IS_NOT.get(uid, []))
        for a_, word, b_ in _is_pairs(UNITS[uid]):
            ra, rb = _RELS.search(a_), _RELS.search(b_)
            if word == 'is not':
                ok((a_, b_) in nots, '%s: "$%s$ is not $%s$" is typed in IS_NOT' % (uid, a_, b_))
                if (a_, b_) in nots:
                    nots.remove((a_, b_))
                if not re.search(r'[a-z]', re.sub(r'\\[A-Za-z]+', '', a_ + b_)):
                    ok(simplify(read(a_) - read(b_)) != 0, '%s: $%s$ is not $%s$' % (uid, a_, b_))
                n_is += 1
                continue
            if ra and rb:
                if word == 'becomes':                                         # one equation rewritten as another: the same equation, or what is left when the letters cancel
                    (l1, r1), (l2, r2) = _eq(a_), _eq(b_)
                    ok(simplify(expand((l1 - r1) - (l2 - r2))) == 0 or proportional((l1, r1), (l2, r2)), '%s: $%s$ becomes $%s$' % (uid, a_, b_)); n_is += 1
                continue
            if ra and not rb and word == 'which is':                          # "$\dfrac{a}{b} = \dfrac{4m}{-6m}$, which is $-\dfrac{2}{3}$": the last side, simplified
                ok(simplify(read(a_.split('=')[-1]) - read(b_)) == 0, '%s: the last side of $%s$ is $%s$' % (uid, a_, b_)); n_is += 1
                continue
            if ra or rb:
                continue                                                      # "$x + y = 5$ is ..." : a sentence about an equation, read by the equation audit
            if _PT.match(a_) or _PT.match(b_) or _PT_LETTER.match(a_) or _PT_LETTER.match(b_):
                continue
            ea, eb = read(a_), read(b_)
            if ea.is_Symbol and not eb.free_symbols:                          # "the value of $x$ is $7$"
                ok(sp is not None and sp.vals.get(ea) == eb, '%s: %s is %s for this unit' % (uid, a_, b_)); n_is += 1
                continue
            good = simplify(expand(ea - eb)) == 0
            if not good and sp is not None:
                good = holds_pair(ea, eb, sp)[0] is True
            ok(good, '%s: $%s$ %s $%s$' % (uid, a_, word, b_)); n_is += 1
        ok(not nots, '%s: every IS_NOT line is on the page (left over: %s)' % (uid, nots))
    for uid in IS_NOT:
        ok(uid in UNITS, uid + ' is a unit')
    # the what-to-check lines of the mistake table stand alone, so an "A is B" there has to be an identity
    for tag, (lbl, tip, lid) in B.MISTAKES.items():
        for a_, word, b_ in _is_pairs(lbl + ' || ' + tip):
            ok(word != 'is not' and not _RELS.search(a_ + b_) and simplify(expand(read(a_) - read(b_))) == 0, 'mistake %s: $%s$ %s $%s$' % (tag, a_, word, b_)); n_is += 1
        for st in statements(lbl + ' || ' + tip):
            ok(st.unreadable is None and all(simplify(expand(st.read[k_] - st.read[k_ + 1])) == 0 for k_ in range(len(st.read) - 1)), 'mistake %s: $%s$ is an identity' % (tag, st.piece)); n_is += 1
is_audit()
_tip = B.MISTAKES['isolate-incomplete'][1]
_m = re.search(r'If it equals \$(\d+)([a-z])\$, divide by \$(\d+)\$ first', _tip)
ok(_m and _m.group(1) == _m.group(3), 'mistake isolate-incomplete: divide by the number in front of the variable')
ok(sum(1 for lbl, tip, lid in B.MISTAKES.values() if '$' in lbl + tip) == 14 and sum(len(re.findall(r'\d', re.sub(r'\$[^$]*\$', '', lbl + tip))) for lbl, tip, lid in B.MISTAKES.values()) == 0,
   'the mistake table: 14 lines with math, and no digit outside math')
# the two lines that name a subtraction: the first is the y terms of B3, the second the y terms of B4
_t1, _t2 = B.MISTAKES['subtract-equations'][1], B.MISTAKES['subtract-negative-term'][1]
_c3, _c4 = [coeffs(l_, SPEC['B3'].vars)[1] for l_ in SPEC['B3'].lines], [coeffs(l_, SPEC['B4'].vars)[1] for l_ in SPEC['B4'].lines]
_m = re.search(r'\$(\d+)y - y\$ is \$(\d+)y\$', _t1)
ok(_m and [int(_m.group(1)), 1] == _c3 and int(_m.group(2)) == _c3[0] - _c3[1], 'mistake subtract-equations: its example is the y terms of B3')
_m = re.search(r'\$(\d+)y - \((-\d+)y\)\$ is \$(\d+)y\$', _t2)
ok(_m and [int(_m.group(2)), int(_m.group(1))] == _c4 and int(_m.group(3)) == _c4[1] - _c4[0], 'mistake subtract-negative-term: its example is the y terms of B4')

# ---------------------------------------------------------------- sentences that name a coefficient, a slope, an intercept, a multiplier or a ratio
def _typed_lines(sp):
    consts = {k_: v_ for k_, v_ in sp.vals.items() if k_ not in sp.vars}
    return [(l_.subs(consts), r_.subs(consts)) for l_, r_ in sp.lines]

def _slope_int(ln, vs):
    a_, b_, c_ = coeffs(ln, vs)
    return -a_ / b_, c_ / b_

n_sent = 0
def sentence_audit():
    global n_sent
    rn = lambda t_: nsimplify(read(t_), rational=True)
    for uid in ORDER:
        text, sp = UNITS[uid], SPEC.get(uid)
        for mm in re.finditer(r'The \$([a-z])\$ coefficients(?: are)? \$([^$]+)\$ and \$([^$]+)\$(, and both divide \$(\d+)\$)?', text):
            lns = _typed_lines(sp); k_ = sp.vars.index(SYM[mm.group(1)])
            c1, c2 = coeffs(lns[0], sp.vars)[k_], coeffs(lns[1], sp.vars)[k_]
            ok((rn(mm.group(2)), rn(mm.group(3))) == (c1, c2), '%s: the %s coefficients are %s and %s' % (uid, mm.group(1), c1, c2)); n_sent += 1
            if mm.group(4):
                ok(int(mm.group(5)) == ilcm(abs(c1), abs(c2)), '%s: %s is the least number both coefficients divide' % (uid, mm.group(5))); n_sent += 1
        for mm in re.finditer(r'\$(\d+)\$ units? to the (right|left) of the \$y\$-axis and \$(\d+)\$ units? (above|below) the \$x\$-axis', text):
            pt_ = (int(mm.group(1)) * (1 if mm.group(2) == 'right' else -1), int(mm.group(3)) * (1 if mm.group(4) == 'above' else -1))
            ok(sp.point() == pt_, '%s: the crossing point is %s units %s and %s units %s' % (uid, mm.group(1), mm.group(2), mm.group(3), mm.group(4))); n_sent += 1
        for mm in re.finditer(r'compare the slopes\.(?:</strong>)? Both are \$([^$]+)\$', text):
            ok(all(_slope_int(ln_, sp.vars)[0] == rn(mm.group(1)) for ln_ in _typed_lines(sp)), '%s: both slopes are %s' % (uid, mm.group(1))); n_sent += 1
        for mm in re.finditer(r'(?:compare the \$y\$-intercepts\.(?:</strong>)? They are|The \$y\$-intercepts,) \$([^$]+)\$ and \$([^$]+)\$,? (?:which )?are different', text):
            lns = _typed_lines(sp)
            ok((rn(mm.group(1)), rn(mm.group(2))) == (_slope_int(lns[0], sp.vars)[1], _slope_int(lns[1], sp.vars)[1]), '%s: the y-intercepts are %s and %s, in order' % (uid, mm.group(1), mm.group(2))); n_sent += 1
        for mm in re.finditer(r'(?:From the \$([a-z])\$ terms, t|(The constants give t)|T|t)he multiplier(?: from the \$([a-z])\$ terms)?(?: is|:) \$([^$]+)\$', text):
            (a1, b1, c1), (a2, b2, c2) = [coeffs(ln_, sp.vars) for ln_ in sp.lines]
            cand = [(a1, a2), (b1, b2)] + ([(c1, c2)] if sp.kind == 'inf' else [])      # the constants share the multiplier only when the lines are the same line
            named = mm.group(1) or mm.group(3)
            if named:
                cand = [cand[sp.vars.index(SYM[named])]]
            if mm.group(2):
                ok(sp.kind == 'inf', uid + ': the constants give the multiplier only for infinitely many solutions'); cand = [(c1, c2)]
            pairs = [(p_, q_) for p_, q_ in cand if not (p_.free_symbols or q_.free_symbols) and p_ != 0]
            bits = [b_.strip() for b_ in mm.group(4).split('=')]
            ok(pairs and all(q_ / p_ == rn(bits[-1]) for p_, q_ in pairs), '%s: the multiplier from the first equation to the second is %s' % (uid, bits[-1])); n_sent += 1
            if len(bits) == 2:                                                # "$12 \div 8 = \dfrac{3}{2}$": the second equation's number over the first's
                dv = bits[0].split('\\div')
                ok(len(dv) == 2 and (rn(dv[1]), rn(dv[0])) in pairs, '%s: the multiplier is written as a number of the second equation over the matching number of the first ($%s$)' % (uid, bits[0])); n_sent += 1
        for mm in re.finditer(r'\$([^$=]+?) \\times ([^$=]+?) = ([^$=]+)\$, (?:which is )?not \$([^$]+)\$', text):
            (a1, b1, c1), (a2, b2, c2) = [coeffs(ln_, sp.vars) for ln_ in sp.lines]
            mult = [q_ / p_ for p_, q_ in ((a1, a2), (b1, b2)) if not (p_.free_symbols or q_.free_symbols) and p_ != 0][0]
            f1, f2, pr_, other = [rn(g_) for g_ in mm.groups()]
            ok(sorted([f1, f2]) == sorted([c1, mult]) and pr_ == c1 * mult and other == c2 and other != pr_, '%s: the first constant times the multiplier is %s, not the second constant %s' % (uid, pr_, c2)); n_sent += 1
        for mm in re.finditer(r'the slopes are \$([^$]+)\$ and \$([^$]+)\$, and both equal \$([^$]+)\$', text):
            lns = _typed_lines(sp)
            ok(rn(mm.group(1)) == rn(mm.group(2)) == rn(mm.group(3)) == _slope_int(lns[0], sp.vars)[0] == _slope_int(lns[1], sp.vars)[0], '%s: both slopes equal %s' % (uid, mm.group(3))); n_sent += 1
            for k_, g_ in enumerate((mm.group(1), mm.group(2))):
                fr = re.fullmatch(r'-\\dfrac\{(\d+)\}\{(\d+)\}', g_)
                a_, b_, c_ = coeffs(lns[k_], sp.vars)
                ok(fr and (int(fr.group(1)), int(fr.group(2))) == (a_, b_), '%s: the slope of equation %d is written as -%s/%s' % (uid, k_ + 1, a_, b_)); n_sent += 1
        for mm in re.finditer(r'The ratios \$\\dfrac\{(-?\d+)\}\{(-?\d+)\}\$ and \$\\dfrac\{(-?\d+)\}\{(-?\d+)\}\$ are different', text):
            (a1, b1, c1), (a2, b2, c2) = [coeffs(ln_, sp.vars) for ln_ in sp.lines]
            ok([int(g_) for g_ in mm.groups()] == [a1, a2, b1, b2] and a1 * b2 != a2 * b1, '%s: the ratios are %s/%s and %s/%s' % (uid, a1, a2, b1, b2)); n_sent += 1
sentence_audit()

# R2: the two rows that say which terms cancel
_m = re.search(r'add the equations: \$([^$]+)\$ and \$([^$]+)\$ cancel', UNITS['R2'])
ok(_m and simplify(read(_m.group(1)) + read(_m.group(2))) == 0 and read(_m.group(1)) != 0, 'R2: opposite terms add to zero')
_m = re.search(r'subtract the equations: \$([^$]+)\$ and \$([^$]+)\$ cancel', UNITS['R2'])
ok(_m and simplify(read(_m.group(1)) - read(_m.group(2))) == 0 and read(_m.group(1)) != 0, 'R2: equal terms subtract to zero')
# R1 and M2: the substitution written out
for _u in ('R1', 'M2'):
    _ln = SPEC[_u].lines[0]
    ok(simplify(read('2(2x - 5)') - 2 * _ln[1]) == 0 and simplify(read('4x - 10') - 2 * _ln[1]) == 0 and _ln[0] == y, _u + ': 2y is 2(2x - 5), which is 4x - 10, for the line of the unit')
ok(simplify(read('2 \\cdot 2x - 5') - (2 * SPEC['M2'].lines[0][1] + 5)) == 0, 'M2: without parentheses the -5 is not multiplied')
# R5B: the words and the equation
_m = re.search(r'the length is \$(\d+)\$ more than twice the width” is \$([^$]+)\$', UNITS['R5'])
ok(_m and same_sides(_eq(_m.group(2)), (SYM['l'], 2 * SYM['w'] + int(_m.group(1)))) and same_sides(_eq(_m.group(2)), SPEC['R5B'].lines[0]), 'R5: "4 more than twice the width" is l = 2w + 4, the line of Example B')
# R6C: three times the left side, but not three times the right side
_sp = SPEC['R6C']
(_a1, _b1, _c1), (_a2, _b2, _c2) = coeffs(_sp.lines[0], _sp.vars), coeffs(_sp.lines[1], _sp.vars)
_m = re.search(r'is \$(\d+)\$ times the left side of the first, but \$(\d+)\$ is not \$(\d+) \\times (\d+)\$', UNITS['R6C'])
ok(_m and [int(g_) for g_ in _m.groups()] == [_a2 / _a1, _c2, _a2 / _a1, _c1] and _b2 / _b1 == _a2 / _a1, 'R6C: the left side is 3 times the first, and 10 is not 3 times 6')
# R6D: the two ratios printed are a/d and b/e
_sp = SPEC['R6D']
(_a1, _b1, _c1), (_a2, _b2, _c2) = coeffs(_sp.lines[0], _sp.vars), coeffs(_sp.lines[1], _sp.vars)
_m = re.search(r'The ratios \$\\dfrac\{(-?\d+)\}\{(-?\d+)\}\$ and \$\\dfrac\{(-?\d+)\}\{(-?\d+)\}\$ are different', UNITS['R6D'])
ok(_m and [int(g_) for g_ in _m.groups()] == [_a1, _a2, _b1, _b2], 'R6D: the ratios are 5/3 and 2/(-2)')
# M9: a point off the line, tested in the line
_sp = SPEC['M9']
_m = re.search(r'The point \$\((\d+), (\d+)\)\$ is not a solution, because \$(\d+) \+ (\d+)\((\d+)\)\$ is not \$(\d+)\$', UNITS['M9'])
(_a1, _b1, _c1) = coeffs(_sp.lines[0], _sp.vars)
ok(_m and _a1 == 1 and [int(g_) for g_ in _m.groups()] == [0, 0, 0, _b1, 0, _c1] and _c1 != 0, 'M9: (0, 0) in x + 4y = 6 gives 0 + 4(0), which is not 6')
# M11: the multiplier and the multiplier upside down
_sp = SPEC['M11']
(_a1, _b1, _c1), (_a2, _b2, _c2) = coeffs(_sp.lines[0], _sp.vars), coeffs(_sp.lines[1], _sp.vars)
_m = re.search(r'the multiplier from the first equation to the second is \$\\dfrac\{(\d+)\}\{(\d+)\}\$, so \$c = (\d+)\$\. Multiplying by \$\\dfrac\{(\d+)\}\{(\d+)\}\$ would give \$\\dfrac\{(\d+)\}\{(\d+)\}\$', UNITS['M11'])
ok(_m and R(int(_m.group(1)), int(_m.group(2))) == _a2 / _a1 == _b2 / _b1 and int(_m.group(3)) == _c1 * _a2 / _a1 == _sp.vals[SYM['c']]
   and (_m.group(4), _m.group(5)) == (_m.group(2), _m.group(1)) and R(int(_m.group(6)), int(_m.group(7))) == _c1 * _a1 / _a2, 'M11: the multiplier is 3/2, so c = 21; 2/3 would give 28/3')
# P11: the multiplier used the wrong way round
_sp = SPEC['P11']
(_a1, _b1, _c1), (_a2, _b2, _c2) = coeffs(_sp.lines[0], _sp.vars), coeffs(_sp.lines[1], _sp.vars)
_m = re.search(r'so \$a\$ is \$(\d+)\$ divided by \$\\dfrac\{(\d+)\}\{(\d+)\}\$', UNITS['P11'])
ok(_m and int(_m.group(1)) == _a2 and R(int(_m.group(2)), int(_m.group(3))) == _c2 / _c1 and _a2 / (_c2 / _c1) == _sp.vals[SYM['a']], 'P11: a is 6 divided by 3/2')
# P12: the slip behind choice A
_sp = SPEC['P12']
(_a1, _b1, _c1), (_a2, _b2, _c2) = coeffs(_sp.lines[0], _sp.vars), coeffs(_sp.lines[1], _sp.vars)
_m = re.search(r'Choice A comes from \$([^$]+)\$, where the \$(\d+)\$ needs to be subtracted', UNITS['P12'])
_l, _r = _eq(_m.group(1))
ok(_l == _sp.vals[y] * SYM['k'] and _r == _c2 + _a2 * _sp.given[x] and int(_m.group(2)) == _a2 * _sp.given[x], 'P12: the slip is -3k = 4 + 10, with the 10 from 2(5)')
ok(solve_unique([(_l, _r)], [SYM['k']])[SYM['k']] == num_of(ITEMS['P12']['options'][0]), 'P12: that slip gives choice A')
# Ch4: the slope read from the graph, and the check
_sp = SPEC['Ch4']
_m = re.search(r'falls \$(\d+)\$ units for each \$(\d+)\$ unit to the right', UNITS['Ch4'])
ok(_m and -R(int(_m.group(1)), int(_m.group(2))) == B.FIG_SRC['c4']['lines'][0][0] == _slope_int(_sp.lines[0], _sp.vars)[0] and _m.group(2) == '1', 'Ch4: the line in the graph falls 2 units for each 1 unit to the right')
_m = re.search(r'setting \$([^$]+)\$ equal to \$([^$]+)\$ gives \$([^$=]+) = ([^$=]+)\$, which is false', UNITS['Ch4'])
_t1, _t2 = _typed_lines(_sp)
ok(_m and simplify(read(_m.group(1)) - _t1[1]) == 0 and simplify(read(_m.group(2)) - _t2[1]) == 0 and _t1[0] == _t2[0] == y, 'Ch4: the check sets the right sides of the two lines equal')
ok(_m and simplify((read(_m.group(1)) - read(_m.group(2))) - (read(_m.group(3)) - read(_m.group(4)))) == 0 and read(_m.group(3)) == _slope_int(_t1, _sp.vars)[1] and read(_m.group(4)) == _slope_int(_t2, _sp.vars)[1],
   'Ch4: what is left is one y-intercept equal to the other, which is false')
# Ch7: the condition names the slope of the first line
_st7 = [st for st in statements(UNITS['Ch7']) if st.piece in ('y = 3x + c', 'y = mx + 5')]
ok(len(_st7) == 2, 'Ch7: the two lines of the stem')
_m7, _c7 = _st7[0].read[1].coeff(x), _st7[1].read[1].subs(x, 0)
ok(re.findall(r'\$m \\neq (\d+)\$', UNITS['Ch7']) == [str(_m7)] and re.findall(r'\$c \\neq (\d+)\$', UNITS['Ch7']) == [str(_c7)], 'Ch7: the conditions are m not equal to the first slope and c not equal to the second intercept')
ok(re.search(r'with slopes \$(\d+)\$ and \$m\$ and \$y\$-intercepts \$c\$ and \$(\d+)\$', UNITS['Ch7']).groups() == (str(_m7), str(_c7)), 'Ch7: the slopes and intercepts named in the solution')
# "$N$, the value of $E$": N is what E equals at the solution
n_valueof = 0
for uid in ORDER:
    for _m in re.finditer(r'\$([^$]+)\$, the value of \$([^$]+)\$', UNITS[uid]):
        _sp = SPEC.get(uid)
        ok(_sp is not None and bool(_sp.vals) and read(_m.group(1)) == nsimplify(read(_m.group(2)).subs(_sp.vals), rational=True), '%s: $%s$ is the value of $%s$' % (uid, _m.group(1), _m.group(2)))
        n_valueof += 1
ok(n_valueof == 3, 'three "the value of" notes name a number (%d)' % n_valueof)
# a point run through an equation, "$4(0) + 2(5) = 10$": the coefficients and the total are those of one of the unit's equations, and the point is one the unit names
n_plug = 0
_PLUG = re.compile(r'\$(-?\d*)\((-?[\d/.]+)\) ([-+]) (\d*)\((-?[\d/.]+)\) = ([^$=]+)\$')
for uid in ORDER:
    for _m in _PLUG.finditer(UNITS[uid]):
        _sp = SPEC.get(uid)
        if _sp is None:
            ok(False, '%s: $%s$ has no system to compare with' % (uid, _m.group(0))); continue
        _a = R(-1 if _m.group(1) == '-' else int(_m.group(1) or 1))
        _b = R(int(_m.group(4) or 1)) * (1 if _m.group(3) == '+' else -1)
        _c = read(_m.group(6))
        _p, _q = nsimplify(_m.group(2), rational=True), nsimplify(_m.group(5), rational=True)
        _k = {k_: v_ for k_, v_ in _sp.vals.items() if k_ not in _sp.vars}
        _own = option_eqs(stored(ITEMS['D5'])[1][stored(ITEMS['D5'])[0]]) if uid == 'D5' else []      # D5's system is its correct choice
        _all = [coeffs((l_.subs(_k), r_.subs(_k)), _sp.vars) for l_, r_ in list(_sp.lines) + list(_sp.also) + _own]
        ok((_a, _b, _c) in [tuple(t_) for t_ in _all], '%s: %s uses the coefficients and the total of one of the equations' % (uid, _m.group(0)))
        _known = {pair_of('$' + t_.strip() + '$') for t_ in re.findall(r'\$([^$]+)\$', UNITS[uid]) if _PAIR.match('$' + t_.strip() + '$')} | {tuple(nsimplify(v_, rational=True) for v_ in t_) for t_ in list(_sp.pts) + list(_sp.on)}
        if all(v_ in _sp.vals for v_ in _sp.vars):
            _known.add(_sp.point())
        ok((_p, _q) in _known, '%s: %s uses a point the unit names' % (uid, _m.group(0)))
        n_plug += 1
ok(n_plug == 21, '21 lines run a point through an equation (%d)' % n_plug)
# the page copy: a fraction and its decimal, and the tab a note points to
_m = re.search(r'fractions as (\d+)/(\d+) or ([\d.]+);', UNITS['TAB3_TOOLBAR'])
ok(_m and R(int(_m.group(1)), int(_m.group(2))) == nsimplify(_m.group(3), rational=True), 'the skill practice note: 3/2 and 1.5 are the same number')
TAB_MENTIONS = {'TAB4_INTRO': ['1']}
for uid in ORDER:
    ok(re.findall(r'\btab (\d)', UNITS[uid]) == TAB_MENTIONS.get(uid, []), '%s: the tabs it names are %s' % (uid, TAB_MENTIONS.get(uid, [])))
# figures: a line's class is one the page styles, and the description of the Rule 4 graph names its lines and its point
ok(all(l_.get('cls', 'ln') in ('ln', 'ln2', 'ln2d') for o_ in B.FIGS.values() for l_ in o_['lines']), 'every line of a figure has a class the page styles (ln, ln2, ln2d)')
_alt = B.FIGS['r4']['alt']
_alt_eqs = [peq(t_) for t_ in re.findall(r'y = [^;,()]*?(?= and | on )', _alt)]
ok(len(_alt_eqs) == 2 and all(same_sides(e_, ln_) for e_, ln_ in zip(_alt_eqs, lines_of(FIG_T['r4'][0]))), 'r4: the description names its two lines')
_m = re.search(r'marked point \((-?\d+), (-?\d+)\)', _alt)
ok(_m and (int(_m.group(1)), int(_m.group(2))) == SPEC['R4A'].point(), 'r4: the description names the crossing point')
# B7: the other pair of multipliers lines up the y terms
_sp = SPEC['B7']
(_a1, _b1, _c1), (_a2, _b2, _c2) = coeffs(_sp.lines[0], _sp.vars), coeffs(_sp.lines[1], _sp.vars)
_m = re.search(r'Multiplying by \$(\d+)\$ and by \$(\d+)\$ would line up the \$y\$ terms instead', UNITS['B7'])
ok(_m and abs(int(_m.group(1)) * _b1) == abs(int(_m.group(2)) * _b2) and ITEMS['B7']['opts'][0] == 'the first equation by $%s$ and the second by $%s$' % (_m.group(1), _m.group(2)), 'B7: 5 and 3 line up the y terms, and that pair is choice A')

# counts the page prints
_n_fl = sum(len(sec['items']) for sec in B.FLUENCY)
ok((len(B.STEPS), _n_fl, len(B.GAUNTLET), len(B.CHALLENGE), len(B.EXIT), len(B.FIGS)) == (9, 43, 12, 7, 3, 9), 'the size of the sheet')
ok(N_RULES == 8 and N_MIST == 11, 'eight rules and eleven common mistakes')
ok(len(QUESTIONS) == 9 + 43 + 12 + 7 + 9 + 3 == 83, '83 questions a student answers')


if __name__ == '__main__' and '--dump' in sys.argv:
    for uid in ORDER:
        sts = statements(UNITS[uid])
        if sts:
            print(uid.ljust(6), ' ;  '.join(('!!' + st.piece + ' [' + st.unreadable + ']') if st.unreadable else st.piece + (' (FALSE)' if st.false else '') for st in sts))
    sys.exit(0)


# =====================================================================================================
# Layer 4: fingerprints.
# =====================================================================================================
def fingerprint(text):
    return hashlib.sha1(text.encode('utf-8')).hexdigest()[:10]

def all_prints():
    out = {}
    for uid in ORDER:
        out[uid] = fingerprint(UNITS[uid] + ' ## ' + ' ;; '.join(OPTS.get(uid, [])))
    for name in sorted(B.FIGS):
        out['fig:' + name] = fingerprint(repr(sorted(B.FIGS[name].items(), key=str)))
    for uid, it in ITEMS.items():
        extra = repr([it.get(k) for k in ('accept', 'correct', 'mt', 'miss', 'desmos', 'skill', 'diff', 'ess', 'type', 'fig', 'label')])
        out['key:' + uid] = fingerprint(extra)
    out['skills'] = fingerprint(repr(sorted(B.SKILLS.items())))
    out['mistakes'] = fingerprint(repr(sorted(B.MISTAKES.items())))
    out['tagfile'] = fingerprint(json.dumps(B.tag_export(), sort_keys=True, ensure_ascii=False))
    return out

#@@FINGERPRINTS@@
FINGERPRINTS = {
    'R0': '4c39ddbf45', 'R1': 'e4634a6cc9', 'R1A': '53eb48c5f3', 'R1B': 'ff0f6c51c5', 'R1C': 'eb56811f46',
    'R2': '59ca4e7c23', 'R2A': '228c57769c', 'R2B': '52bf828833', 'R2C': '90255f2138', 'R2D': '722ee99ebd',
    'R3': '218e28ad85', 'R3A': '93b981f70a', 'R3B': 'e2833a8fe3', 'R3C': '24eec0a564', 'R3D': 'ee10304eed',
    'R4': '72a8329122', 'R4A': 'e86b1f35ba', 'R4B': 'e874ba41e5', 'R4C': '4c7ea13396', 'R4D': '827a9992c1',
    'R5': '527a19a4a4', 'R5A': '3bd2b0ef90', 'R5B': 'b485661b4d', 'R5C': 'd0b8d1df5e', 'R6': '651b59f977',
    'R6A': '8362186b4e', 'R6B': 'fa167d6be8', 'R6C': 'c9c8f8c023', 'R6D': '4132747694', 'R7': '576d2acf45',
    'R7A': '2491bcc266', 'R7B': '7329cac6a6', 'R7C': '2bed091012', 'R7D': '28ee72fc83', 'R8': '3293b2717f',
    'R8A': 'f13282f0c2', 'R8B': 'c26ff20efc', 'R8C': '42b4529385', 'M1': '24c550a6c3', 'M2': '0650af9979',
    'M3': '63b49874da', 'M4': '95951daf2d', 'M5': '9fb585e638', 'M6': 'df5fde149d', 'M7': '1e5b99b34e',
    'M8': 'd59ea41171', 'M9': 'e0beea487a', 'M10': '4d01c3973e', 'M11': '4de1c6a9d5', 'M0': '8ff56b43c5',
    'S1': '3b97657502', 'S1q': 'ad3b06e51d', 'S2': '5f2ff12813', 'S2q': 'f0f0c8e66b', 'S3': '1d5a2cb467',
    'S3q': 'b5d4657877', 'S4': 'b8c6041f64', 'S4q': 'be77c03170', 'S5': '84936e93ab', 'S5q': '7479ca2a5f',
    'S6': 'aa30e33f79', 'S6q': 'e72a60ab82', 'S7': '3f11ee84fb', 'S7q': '8a5e614542', 'S8': 'e07570ba48',
    'S8q': '5aa05515e3', 'S9': 'deef657fb9', 'S9q': '51fc7b19b8', 'FA': '1b946bb822', 'A1': '69a37847f9',
    'A2': '57d376a0e9', 'A3': 'd9a1368c9e', 'A4': '799bec46b7', 'A5': '25d03a19a7', 'A6': 'd8508c0498',
    'FB': 'a02b3d943b', 'B1': '740f928d47', 'B2': 'e5fe4b48b5', 'B3': '297f04c71a', 'B4': '872157cdb1',
    'B5': 'aba40f6f37', 'B6': '770c2f4e9c', 'B7': 'bb4b9a4680', 'FC': '773e0bccef', 'C1': '478372def0',
    'C2': 'ad191ad0b9', 'C3': 'dd11f56dda', 'C4': 'f2d8e0ea25', 'C5': 'fc237dca8e', 'C6': '9667217da2',
    'FD': '44506f2d22', 'D1': '05b44c35bd', 'D2': 'b1b21200df', 'D3': '526137dac0', 'D4': '31b9326f7e',
    'D5': '5a132cb5bf', 'FE': 'be4ec8afd0', 'E1': '59a00d2873', 'E2': '4c56db18f7', 'E3': '2925c21627',
    'E4': 'aa6f0c6cfa', 'E5': '2e7ba4a9ae', 'E6': '6e7522a3fb', 'FF': '3a1e57f052', 'F1': '25df73a8d7',
    'F2': '0ca629fc64', 'F3': '805ac190c3', 'F4': 'bbd6d1a792', 'F5': 'a7630877bb', 'F6': '05be194750',
    'FG': 'f43f60cf72', 'G1': 'f0c8b23aff', 'G2': 'a3e343a66a', 'G3': 'fa5f45752e', 'G4': 'c282ca4d65',
    'G5': 'e50a21e3ec', 'G6': 'aca407ccb0', 'G7': '92a078bcb5', 'P1': 'a5b4c45b36', 'P2': '3a060e09d5',
    'P3': '09dca6ee0a', 'P4': '6f23ae5869', 'P5': '89f13d88a1', 'P6': '0b3c194dc3', 'P7': '2d259619e6',
    'P8': '5dceb9e6a4', 'P9': '393d922329', 'P10': 'f568414ed3', 'P11': '5819fffd3a', 'P12': '1c0022a594',
    'Ch1': '7d730431f7', 'Ch1a': '1042928101', 'Ch1b': 'c9fc296326', 'Ch1c': 'ba0a59f450', 'Ch2': '30a73726e5',
    'Ch3': '761ee50a5b', 'Ch3a': '12049cae6c', 'Ch3b': '378511402b', 'Ch3c': '5cf9755e54', 'Ch4': 'bf7a927d0d',
    'Ch5': 'fe3e445c2c', 'Ch6': 'dcd352a229', 'Ch6a': '786e3a20b5', 'Ch6b': '9ea36b6bf0', 'Ch6c': '525c60abe7',
    'Ch7': '114bd1f48d', 'X1': '571f033017', 'X2': '91d302274f', 'X3': 'd5f80c6c65', 'TAB2_INTRO': 'c7ad9deb32',
    'TAB3_TOOLBAR': '6ec03be91d', 'TAB4_INTRO': 'd31eba02d9', 'TAB5_INTRO': '3a9a831e88', 'TAKEAWAY_PROMPT': 'bc08400be0', 'fig:c4': '8d75e4b0da',
    'fig:f_d1': '87d9407fc7', 'fig:f_f5': '9772617733', 'fig:p6': '644e4ab291', 'fig:r4': '22fab67c58', 'fig:r6a': '34a7f946ed',
    'fig:r6b': '4dc5fedb78', 'fig:r6c': '32aec98cac', 'fig:s5': '927d08b109', 'key:S1': 'ef76a1a8c9', 'key:S1q': 'cbddb66a50',
    'key:S2': '66052d9422', 'key:S2q': 'd097da32dc', 'key:S3': 'ec3c1ca73c', 'key:S3q': '8bee330d65', 'key:S4': '2629e7ef4c',
    'key:S4q': 'fb48e80374', 'key:S5': '0dd276ed46', 'key:S5q': 'c391db01c6', 'key:S6': 'e63a9e3b33', 'key:S6q': 'c3efbd7ee2',
    'key:S7': 'bf383b7ebf', 'key:S7q': 'a077ca6c18', 'key:S8': '6c7f31805d', 'key:S8q': '47692c6062', 'key:S9': 'be3825f8cb',
    'key:S9q': 'cb23de7b9b', 'key:A1': 'b753d98dbc', 'key:A2': '8e141efce2', 'key:A3': 'a24fed7f8c', 'key:A4': '3455dba805',
    'key:A5': 'a7317289c4', 'key:A6': '7d50c81cba', 'key:B1': '17ded01f21', 'key:B2': '8d02b91f2e', 'key:B3': '5838ebdf6a',
    'key:B4': '81468d3b41', 'key:B5': '31eb24dc27', 'key:B6': 'e575c4479f', 'key:B7': '5c812ea243', 'key:C1': '91686fdd80',
    'key:C2': 'ca26345aac', 'key:C3': 'e105bd2dd6', 'key:C4': '41bbcc9dd3', 'key:C5': '97e313e035', 'key:C6': '967ca2e54e',
    'key:D1': 'abf6564f4e', 'key:D2': '0086af4271', 'key:D3': '5e8e324242', 'key:D4': '2528e46e90', 'key:D5': 'dc7adc15e0',
    'key:E1': '247db8c6b6', 'key:E2': '275c607a69', 'key:E3': '0ea018a00c', 'key:E4': 'e1009ef5c2', 'key:E5': 'fc8b8a06a2',
    'key:E6': '5fd9eeda18', 'key:F1': '52c9cc6664', 'key:F2': 'f42f7ae816', 'key:F3': '5184fa6ca5', 'key:F4': '979f3a8515',
    'key:F5': 'd927a2eaf9', 'key:F6': '9b8e1911a5', 'key:G1': 'b8ba6f4f3d', 'key:G2': '294d5de51a', 'key:G3': '91d142d291',
    'key:G4': 'ffef092a81', 'key:G5': '5c8f20e577', 'key:G6': '425d0f462e', 'key:G7': 'cb45bcd7f8', 'key:P1': 'a1f0f7694a',
    'key:P2': '157439d818', 'key:P3': '92844b5da1', 'key:P4': '3f6a631327', 'key:P5': '23e771e22a', 'key:P6': 'f5312b3b22',
    'key:P7': '9ddb902966', 'key:P8': '34521c4caa', 'key:P9': 'b2d1bc7e83', 'key:P10': 'eaa06af3be', 'key:P11': '6980ac294a',
    'key:P12': 'a5da4f8ddd', 'key:Ch1': '158c5e6496', 'key:Ch1a': 'b01085c1dc', 'key:Ch1b': '1f050da5ef', 'key:Ch1c': 'd8d4fdd29d',
    'key:Ch2': 'f030191587', 'key:Ch3': '68d6ac3d08', 'key:Ch3a': '877f0b5a16', 'key:Ch3b': 'bbf32fe1e3', 'key:Ch3c': '4d8076e838',
    'key:Ch4': '727d53b101', 'key:Ch5': 'f39fc0288e', 'key:Ch6': '96e23d84cb', 'key:Ch6a': '00cf06f438', 'key:Ch6b': '319c7413f2',
    'key:Ch6c': '68fdbc3757', 'key:Ch7': '8e6395a77c', 'key:X1': '23796ef0c3', 'key:X2': '68c458c224', 'key:X3': 'e089e3ac0e',
    'skills': '960194cec1', 'mistakes': '8594351d4e', 'tagfile': 'cc2397d94e',
}
#@@END@@

if __name__ == '__main__' and '--fingerprints' in sys.argv:
    pr = all_prints()
    print('FINGERPRINTS = {')
    keys = list(pr)
    for k in range(0, len(keys), 5):
        print('    ' + ' '.join("'%s': '%s'," % (kk, pr[kk]) for kk in keys[k:k + 5]))
    print('}')
    sys.exit(0)

if os.environ.get('VERIFY_NO_FINGERPRINTS') != '1':
    pr = all_prints()
    ok(set(pr) == set(FINGERPRINTS), 'the fingerprint table lists every piece of the sheet (new: %s; gone: %s)' % (sorted(set(pr) - set(FINGERPRINTS))[:6], sorted(set(FINGERPRINTS) - set(pr))[:6]))
    for k in pr:
        ok(FINGERPRINTS.get(k) == pr[k], 'the text of %s is as it was when last read and checked (re-check its numbers, then run --fingerprints)' % k)

if __name__ == '__main__':
    if FAILS:
        print('%d of %d checks FAILED' % (len(FAILS), n_checks)); sys.exit(1)
    print('%d checks passed: %d questions typed again (%d tagged wrong answers recomputed), %d equations tested, %d general lines listed, %d stacks, %d operation words, '
          '%d numbers and %d points in sentences, %d stand-alone expressions, %d "is" sentences, %d sentences about coefficients, slopes and multipliers, '
          '%d word-problem stems, %d figure labels, %d Desmos lists' % (
              n_checks, len(QUESTIONS), n_tagged, n_statements, n_general, n_stacks, n_ops, n_numbers, n_points, n_exprs, n_is, n_sent, n_stems, n_labels, n_loads))
