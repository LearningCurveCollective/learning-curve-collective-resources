#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Algebra Foundations: the checker.

    python3 verify.py sheet-05              check the built sheet in out/
    python3 verify.py sheet-05 --pin        the same, then record the page's text as read and approved
    python3 verify.py sheet-05 --quick      fewer fresh problems (for the planted-error runs)
    python3 verify.py sheet-05 --page FILE  check this built page instead of the one in out/

What it does, without trusting the page's own algebra:
  1. Reads every problem the way a student sees it (the LaTeX), with its own reader, and solves it: with exact
     fractions, and again with sympy for every problem printed on the sheet.
  2. Reads every line of every worked chain and confirms that the line is what its label says: "Subtract 2x
     from both sides" really subtracts 2x from both sides of the line above, and so on.  The check line too.
  3. Works out, with a second model written here, the answer each named mistake produces, for every problem
     and every blank, and compares it with the answer the page tags.  Confirms every question has a skill tag
     that fits the problem.
  4. Runs every problem maker thousands of times and confirms each fresh problem has a clean answer of the
     promised kind.
  5. Checks every formula in the lesson text against what the text claims about it, the See It figure's
     moves, the counts (25 per set, 10 on the Exit Ticket, ...), and that no text changed since it was read.
"""
import hashlib, html as htmllib, importlib.util, json, os, re, shutil, subprocess, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series

FAILS, NOTES = [], []


def fail(msg):
    FAILS.append(msg)


def note(msg):
    NOTES.append(msg)


def lcm(a, b):
    from math import gcd
    return a * b // gcd(a, b)


# =========================================================================================================
# 1. The reader: LaTeX as printed on the page -> a small tree -> exact values
# =========================================================================================================
TOK = re.compile(r'\s*(?:(\d+\.\d+|\d+)|\\(dfrac|frac|cdot|div|ne)(?![A-Za-z])|([A-Za-z])|([-+=()]))')


def strip_marks(tex):
    tex = re.sub(r'\\textcolor\{[^{}]*\}', '', tex)
    return tex.replace('\\left', '').replace('\\right', '')


def brace_arg(tex, i):
    """tex[i] is '{': gives (inside, index after the matching '}')."""
    assert tex[i] == '{', tex
    depth, j = 0, i
    while j < len(tex):
        if tex[j] == '{':
            depth += 1
        elif tex[j] == '}':
            depth -= 1
            if depth == 0:
                return tex[i + 1:j], j + 1
        j += 1
    raise ValueError('unclosed brace in ' + tex)


def tokens(tex):
    out, i = [], 0
    while i < len(tex):
        if tex[i] in '{} ':                      # braces only group; a fraction reads its own two
            i += 1
            continue
        m = TOK.match(tex, i)
        if not m:
            if tex[i:].strip() == '':
                break
            raise ValueError('cannot read %r in %r' % (tex[i:i + 12], tex))
        i = m.end()
        if m.group(1):
            out.append(('num', m.group(1)))
        elif m.group(2) in ('dfrac', 'frac'):
            while tex[i] == ' ':
                i += 1
            a, i = brace_arg(tex, i)
            while tex[i] == ' ':
                i += 1
            b, i = brace_arg(tex, i)
            out.append(('frac', tokens(a), tokens(b)))
        elif m.group(2):
            out.append((m.group(2),))
        elif m.group(3):
            out.append(('var', m.group(3)))
        else:
            out.append((m.group(4),))
    return out


class Parser(object):
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i][0] if self.i < len(self.t) else None

    def expr(self):
        terms, sign = [], 1
        if self.peek() in ('-', '+'):
            sign = -1 if self.peek() == '-' else 1
            self.i += 1
        terms.append((sign, self.term()))
        while self.peek() in ('+', '-'):
            sign = -1 if self.peek() == '-' else 1
            self.i += 1
            terms.append((sign, self.term()))
        return ('sum', terms)

    def term(self):
        fs, ops = [self.factor()], []
        while True:
            p = self.peek()
            if p in ('cdot', 'div'):
                self.i += 1
                ops.append('*' if p == 'cdot' else '/')
                fs.append(self.factor())
            elif p in ('num', 'var', 'frac', '('):
                ops.append('*')
                fs.append(self.factor())
            else:
                break
        return fs[0] if len(fs) == 1 else ('prod', fs, ops)

    def factor(self):
        tok = self.t[self.i]
        self.i += 1
        if tok[0] == 'num':
            dp = len(tok[1].split('.')[1]) if '.' in tok[1] else 0
            return ('num', Fr(tok[1]), dp)
        if tok[0] == 'var':
            return ('var', tok[1])
        if tok[0] == 'frac':
            return ('frac', Parser(tok[1]).whole(), Parser(tok[2]).whole())
        if tok[0] == '(':
            e = self.expr()
            if self.peek() != ')':
                raise ValueError('a parenthesis is not closed')
            self.i += 1
            return ('paren', e)
        raise ValueError('unexpected %r' % (tok,))

    def whole(self):
        e = self.expr()
        if self.i != len(self.t):
            raise ValueError('left over: %r' % (self.t[self.i:],))
        return e


def read(tex):
    """An expression gives its tree; a statement gives ('eq' or 'ne', left, right)."""
    toks = tokens(strip_marks(tex))
    for rel in ('=', 'ne'):
        idx = [i for i, t in enumerate(toks) if t[0] == rel]
        if idx:
            if len(idx) != 1:
                raise ValueError('two relation signs in ' + tex)
            return ('eq' if rel == '=' else 'ne', Parser(toks[:idx[0]]).whole(), Parser(toks[idx[0] + 1:]).whole())
    return Parser(toks).whole()


def ev(node, env):
    k = node[0]
    if k == 'sum':
        return sum((s * ev(t, env) for s, t in node[1]), Fr(0))
    if k == 'num':
        return node[1]
    if k == 'var':
        return env[node[1]]
    if k == 'paren':
        return ev(node[1], env)
    if k == 'frac':
        return ev(node[1], env) / ev(node[2], env)
    val = ev(node[1][0], env)
    for op, f in zip(node[2], node[1][1:]):
        val = val * ev(f, env) if op == '*' else val / ev(f, env)
    return val


def names(node, acc=None):
    acc = set() if acc is None else acc
    if node[0] == 'var':
        acc.add(node[1])
    elif node[0] in ('sum',):
        for _, t in node[1]:
            names(t, acc)
    elif node[0] == 'paren':
        names(node[1], acc)
    elif node[0] == 'frac':
        names(node[1], acc)
        names(node[2], acc)
    elif node[0] == 'prod':
        for f in node[1]:
            names(f, acc)
    return acc


POINTS = [Fr(2), Fr(3), Fr(-5), Fr(7), Fr(11, 3), Fr(-13, 2), Fr(17)]


def same(f, g, v):
    """Two expressions in v agree at every test point where both are defined (at least four)."""
    n = 0
    for x in POINTS:
        try:
            a, b = f({v: x}) if callable(f) else ev(f, {v: x}), g({v: x}) if callable(g) else ev(g, {v: x})
        except ZeroDivisionError:
            continue
        if a != b:
            return False
        n += 1
    return n >= 4


def lin(node, v):
    """(c, k) when the expression is c times v plus k, else None."""
    try:
        f0, f1, f2, f3 = (ev(node, {v: Fr(t)}) for t in (0, 1, 2, 5))
    except ZeroDivisionError:
        return None
    c = f1 - f0
    if f2 != 2 * c + f0 or f3 != 5 * c + f0:
        return None
    return (c, f0)


def frac_parts(side):
    """A side that is one fraction: (numerator tree with the sign, denominator tree), else None."""
    if side[0] != 'sum' or len(side[1]) != 1:
        return None
    s, t = side[1][0]
    if t[0] != 'frac':
        return None
    return (('sum', [(s, ('paren', t[1]))]), t[2])


def solve(stmt, v):
    """('one', x), ('none', None) or ('all', None), by exact arithmetic from the printed equation."""
    _, L, R = stmt
    a, b = lin(L, v), lin(R, v)
    if a is not None and b is not None:
        if a[0] == b[0]:
            return ('all', None) if a[1] == b[1] else ('none', None)
        return ('one', (b[1] - a[1]) / (a[0] - b[0]))
    pl, pr = frac_parts(L), frac_parts(R)
    if pl is None or pr is None:
        raise ValueError('not linear and not a proportion')
    def cross(env):
        return ev(pl[0], env) * ev(pr[1], env) - ev(pr[0], env) * ev(pl[1], env)
    n0, n1, n2 = (cross({v: Fr(t)}) for t in (0, 1, 2))
    if n2 - 2 * n1 + n0 != 0:
        raise ValueError('the cross product is not linear')
    c = n1 - n0
    if c == 0:
        raise ValueError('a proportion with no single solution')
    x = -n0 / c
    if ev(pl[1], {v: x}) == 0 or ev(pr[1], {v: x}) == 0:
        return ('none', None)
    return ('one', x)


def sym(node, syms):
    import sympy
    k = node[0]
    if k == 'sum':
        return sympy.Add(*[s * sym(t, syms) for s, t in node[1]])
    if k == 'num':
        return sympy.Rational(node[1].numerator, node[1].denominator)
    if k == 'var':
        return syms.setdefault(node[1], sympy.Symbol(node[1], real=True))
    if k == 'paren':
        return sym(node[1], syms)
    if k == 'frac':
        return sym(node[1], syms) / sym(node[2], syms)
    val = sym(node[1][0], syms)
    for op, f in zip(node[2], node[1][1:]):
        val = val * sym(f, syms) if op == '*' else val / sym(f, syms)
    return val


def sympy_solve(stmt, v):
    import sympy
    syms = {}
    L, R = sym(stmt[1], syms), sym(stmt[2], syms)
    x = syms.setdefault(v, sympy.Symbol(v, real=True))
    sol = sympy.solveset(sympy.Eq(L, R), x, domain=sympy.S.Reals)
    if sol == sympy.S.Reals:
        return ('all', None)
    if sol == sympy.S.EmptySet:
        return ('none', None)
    if isinstance(sol, sympy.FiniteSet) and len(sol) == 1:
        r = list(sol)[0]
        return ('one', Fr(int(sympy.numer(r)), int(sympy.denom(r))))
    return ('other', str(sol))


# =========================================================================================================
# 2. The second model: the same equation as chunks, solved move by move, with one named mistake if asked.
#    Written from the definition of each mistake, reading the LaTeX stem, not the page's own text form.
# =========================================================================================================
VALUE_KEYS = ['negDist', 'firstOnly', 'skipTerm', 'straight', 'sameOp', 'inverted']


def T(c, v, dec=0):
    return {'t': 'T', 'c': Fr(c), 'v': bool(v), 'dec': dec}


def simple(sign, t):
    """A plain term (a number, or a number times the variable) as a T chunk, else None."""
    if t[0] == 'num':
        return T(sign * t[1], False, t[2])
    if t[0] == 'var':
        return T(sign, True)
    if t[0] == 'prod' and len(t[1]) == 2 and t[2] == ['*'] and t[1][1][0] == 'var':
        f = t[1][0]
        if f[0] == 'num':
            return T(sign * f[1], True, f[2])
        if f[0] == 'frac' and number(f) is not None:
            return T(sign * number(f), True)
    return None


def number(node):
    """The value of a tree with no variable in it, else None."""
    if names(node):
        return None
    try:
        return ev(node, {})
    except ZeroDivisionError:
        return None


def inner_terms(e):
    out = [simple(s, t) for s, t in e[1]]
    if any(x is None for x in out):
        raise ValueError('terms inside parentheses are not plain')
    return out


def chunk(sign, t):
    c = simple(sign, t)
    if c is not None:
        return c
    if t[0] == 'paren':
        return {'t': 'P', 'm': Fr(sign), 'inner': inner_terms(t[1]), 'dec': 0}
    if t[0] == 'prod' and len(t[1]) == 2 and t[2] == ['*'] and t[1][1][0] == 'paren':
        f = t[1][0]
        if f[0] == 'num':
            return {'t': 'P', 'm': sign * f[1], 'inner': inner_terms(t[1][1][1]), 'dec': f[2]}
        if f[0] == 'frac' and number(f) is not None:
            return {'t': 'P', 'm': sign * number(f), 'inner': inner_terms(t[1][1][1]), 'dec': 0}
    if t[0] == 'frac':
        num, den = t[1], t[2]
        d = number(den)
        if d is not None:
            if d.denominator != 1:
                raise ValueError('a denominator that is not whole')
            d = int(d)
            if len(num[1]) == 1:
                s2, t2 = num[1][0]
                one = simple(sign * s2, t2)
                if one is not None:                               # 3/8 or 2x/3: a term whose coefficient is a fraction
                    c = T(one['c'] / d, one['v'])
                    c['fp'] = {'s': 1 if c['c'] > 0 else -1, 'mult': 1, 'terms': [T(abs(c['c'].numerator), c['v'])], 'den': c['c'].denominator}
                    return c
                if t2[0] == 'prod' and len(t2[1]) == 2 and t2[1][0][0] == 'num' and t2[1][1][0] == 'paren':
                    return {'t': 'G', 's': sign * s2, 'm': int(t2[1][0][1]), 'inner': inner_terms(t2[1][1][1]), 'd': d}
                raise ValueError('cannot read the top of a fraction')
            return {'t': 'G', 's': sign, 'm': 1, 'inner': inner_terms(num), 'd': d}
        n = number(num)
        if n is not None and n.denominator == 1:
            return {'t': 'Q', 's': sign * (1 if n > 0 else -1), 'num': abs(int(n)), 'den': inner_terms(den)}
    raise ValueError('cannot read a term')


def chunks(side):
    return [chunk(s, t) for s, t in side[1]]


def fparts(ch):
    if ch['t'] == 'G':
        return {'s': ch['s'], 'mult': ch['m'], 'terms': ch['inner'], 'den': ch['d']}
    if ch['t'] == 'Q':
        return {'s': ch['s'], 'mult': 1, 'terms': [T(ch['num'], False)], 'den': ch['den']}
    return ch['fp']


def is_frac(ch):
    return ch['t'] in ('G', 'Q') or (ch['t'] == 'T' and 'fp' in ch and ch['c'].denominator != 1)


def cval(ch, x):
    if ch['t'] == 'T':
        return ch['c'] * x if ch['v'] else ch['c']
    inner = lambda ts: sum((cval(t, x) for t in ts), Fr(0))
    if ch['t'] == 'P':
        return ch['m'] * inner(ch['inner'])
    if ch['t'] == 'G':
        return Fr(ch['s'] * ch['m'], ch['d']) * inner(ch['inner'])
    return Fr(ch['s'] * ch['num']) / inner(ch['den'])


def side_val(side, x):
    return sum((cval(ch, x) for ch in side), Fr(0))


def merge(side):
    out, vi, ki = [], None, None
    for ch in side:
        if ch['v']:
            if vi is None:
                vi = len(out)
                out.append(T(ch['c'], True))
            else:
                out[vi]['c'] += ch['c']
        else:
            if ki is None:
                ki = len(out)
                out.append(T(ch['c'], False))
            else:
                out[ki]['c'] += ch['c']
    return [ch for ch in out if ch['c'] != 0]


def product(A, B):
    """Numerator A (sign, multiplier, terms) times B: a whole number, or the terms of a denominator."""
    if isinstance(B, int):
        k = A['mult'] * B * A['s']
        if len(A['terms']) == 1:
            return [T(A['terms'][0]['c'] * k, A['terms'][0]['v'])]
        return [T(t['c'], t['v']) for t in A['terms']] if k == 1 else [{'t': 'P', 'm': Fr(k), 'inner': A['terms'], 'dec': 0}]
    if len(A['terms']) != 1 or A['terms'][0]['v']:
        raise ValueError('not linear after cross-multiplying')
    a = A['terms'][0]['c'] * A['mult'] * A['s']
    if len(B) == 1:
        return [T(a * B[0]['c'], B[0]['v'])]
    return [T(t['c'], t['v']) for t in B] if a == 1 else [{'t': 'P', 'm': a, 'inner': B, 'dec': 0}]


class Twin(object):
    def __init__(self, stmt, inj=None):
        self.eq = isinstance(stmt, tuple) and stmt[0] == 'eq'
        self.L = chunks(stmt[1] if self.eq else stmt)
        self.R = chunks(stmt[2]) if self.eq else None
        self.inj, self.sites, self.injected_at, self.rows, self.concl = inj, {}, None, [], None
        self.run()

    def hit(self, key):
        self.sites[key] = self.sites.get(key, 0) + 1
        if not self.inj or self.inj[0] != key:
            return False
        at = self.inj[1]
        yes = (at[1] == len(self.rows)) if isinstance(at, tuple) else (at == 'all' or at == self.sites[key] - 1)
        if yes and self.injected_at is None:
            self.injected_at = len(self.rows)
        return yes

    def push(self, kind):
        self.rows.append((kind, list(self.L), list(self.R) if self.eq else None))

    def sides(self):
        return [self.L, self.R] if self.eq else [self.L]

    def run(self):
        hit, eq = self.hit, self.eq
        if any(ch['t'] == 'Q' for sd in self.sides() for ch in sd) and not (eq and len(self.L) == 1 and len(self.R) == 1 and is_frac(self.L[0]) and is_frac(self.R[0])):
            raise ValueError('a variable under a fraction bar outside a proportion')
        # cross-multiply a proportion
        if eq and len(self.L) == 1 and len(self.R) == 1 and is_frac(self.L[0]) and is_frac(self.R[0]):
            A, B = fparts(self.L[0]), fparts(self.R[0])
            a_num = len(A['terms']) == 1 and not A['terms'][0]['v']
            b_num = len(B['terms']) == 1 and not B['terms'][0]['v']
            straight_ok = (a_num or b_num) and (isinstance(A['den'], int) or isinstance(B['den'], int))
            if straight_ok and hit('straight'):                       # top times top equals bottom times bottom
                if b_num:
                    newL = product(A, int(B['mult'] * B['s'] * B['terms'][0]['c']))
                else:
                    newL = product(B, int(A['mult'] * A['s'] * A['terms'][0]['c']))
                if isinstance(A['den'], int) and isinstance(B['den'], int):
                    newR = [T(A['den'] * B['den'], False)]
                elif isinstance(A['den'], int):
                    newR = product({'s': 1, 'mult': 1, 'terms': [T(A['den'], False)]}, B['den'])
                else:
                    newR = product({'s': 1, 'mult': 1, 'terms': [T(B['den'], False)]}, A['den'])
                self.L, self.R = newL, newR
            else:
                self.L, self.R = product(A, B['den']), product(B, A['den'])
            self.push('cross')
        # clear fractions and decimals
        k = 1
        for sd in self.sides():
            for ch in sd:
                d = ch['c'].denominator if ch['t'] == 'T' else ch['m'].denominator if ch['t'] == 'P' else ch['d'] if ch['t'] == 'G' else 1
                if ch.get('dec'):
                    d = 10 ** ch['dec']
                k = lcm(k, d)
        whole = lambda ch: not ch.get('dec') and ((ch['t'] == 'T' and ch['c'].denominator == 1) or (ch['t'] == 'P' and ch['m'].denominator == 1))
        if k > 1:
            if not eq:
                raise ValueError('an expression cannot be cleared')
            skip = any(whole(ch) for sd in self.sides() for ch in sd) and hit('skipTerm')
            new = []
            for sd in self.sides():
                out = []
                for ch in sd:
                    if skip and whole(ch):
                        out.append(ch)
                    elif ch['t'] == 'T':
                        out.append(T(ch['c'] * k, ch['v']))
                    else:
                        m2 = ch['m'] * k if ch['t'] == 'P' else Fr(ch['s'] * ch['m'] * k, ch['d'])
                        out += [T(t['c'], t['v']) for t in ch['inner']] if m2 == 1 else [{'t': 'P', 'm': m2, 'inner': ch['inner'], 'dec': 0}]
                new.append(out)
            self.L, self.R = new[0], new[1]
            self.k = k
            self.push('clear')
        # distribute, one set of parentheses at a time, left side first
        while True:
            where = [(si, ci) for si, sd in enumerate(self.sides()) for ci, ch in enumerate(sd) if ch['t'] == 'P']
            if not where:
                break
            si, ci = where[0]
            sd = self.sides()[si]
            m, inner = sd[ci]['m'], sd[ci]['inner']
            do_neg = m < 0 and len(inner) > 1 and hit('negDist')
            do_first = (not do_neg) and abs(m) != 1 and len(inner) > 1 and hit('firstOnly')
            prods = []
            for i, t in enumerate(inner):
                c = m * t['c']
                if i > 0 and do_neg:
                    c = abs(m) * t['c']                               # the negative sign is not carried past the first term
                if i > 0 and do_first:
                    c = t['c']                                        # later terms are not multiplied at all
                prods.append(T(c, t['v']))
            new = sd[:ci] + prods + sd[ci + 1:]
            if si == 0:
                self.L = new
            else:
                self.R = new
            self.push('dist')
        # combine like terms
        def needs(sd):
            nv = sum(1 for ch in sd if ch['v'])
            nk = len(sd) - nv
            return nv > 1 or nk > 1 or (any(ch['c'] == 0 for ch in sd) and len(sd) > 1)
        ml, mr = needs(self.L), eq and needs(self.R)
        if ml or mr:
            if ml:
                self.L = merge(self.L) or [T(0, False)]
            if mr:
                self.R = merge(self.R) or [T(0, False)]
            self.push('combine')
        coef = lambda sd: sum((ch['c'] for ch in sd if ch['v']), Fr(0))
        konst = lambda sd: sum((ch['c'] for ch in sd if not ch['v']), Fr(0))
        if not eq:
            self.concl = ('expr', (coef(self.L), konst(self.L)))
            return

        def remove(c, is_v, kind, own, wrong_other):
            op = -c
            if wrong_other:                                           # the other side gets the term itself, not its opposite
                if own == 'L':
                    nl, nr = merge(self.L + [T(op, is_v)]), merge(self.R + [T(c, is_v)])
                else:
                    nr, nl = merge(self.R + [T(op, is_v)]), merge(self.L + [T(c, is_v)])
            else:
                nl, nr = merge(self.L + [T(op, is_v)]), merge(self.R + [T(op, is_v)])
            self.L, self.R = nl or [T(0, False)], nr or [T(0, False)]
            self.push(kind)

        a, c = coef(self.L), coef(self.R)
        if a != 0 and c != 0:
            from_r = c <= a
            remove(c if from_r else a, True, 'var', 'R' if from_r else 'L', hit('sameOp'))
        has_var = lambda sd: any(ch['v'] and ch['c'] != 0 for ch in sd)
        if not has_var(self.L) and not has_var(self.R):
            truth = konst(self.L) == konst(self.R)
            swap = hit('swapTF')
            self.concl = ('all' if truth != swap else 'none', None)
            self.concl_wrong = swap
            return
        vs = 'L' if has_var(self.L) else 'R'
        q = konst(self.L if vs == 'L' else self.R)
        if q != 0:
            remove(q, False, 'const', vs, hit('sameOp'))
        p = coef(self.L if vs == 'L' else self.R)
        r = konst(self.R if vs == 'L' else self.L)
        if p != 1:
            if r == 0 and hit('zeroNone'):
                self.concl, self.concl_wrong = ('none', None), True
            else:
                inv = r != 0 and p / r != r / p and hit('inverted')
                val = p / r if inv else r / p
                if vs == 'L':
                    self.L, self.R = [T(1, True)], [T(val, False)]
                else:
                    self.R, self.L = [T(1, True)], [T(val, False)]
                self.push('div')
        elif r == 0 and hit('zeroNone'):
            self.concl, self.concl_wrong = ('none', None), True
        if self.concl is None:
            if vs == 'R':
                self.L, self.R = self.R, self.L
                self.push('flip')
            self.concl = ('one', konst(self.R))


def twin_mistakes(stmt):
    base, out = Twin(stmt), []

    def add(key, at, concl):
        if concl[0] not in ('one', 'expr') or concl == base.concl or any(o[2] == concl for o in out):
            return
        out.append((key, at, concl))
    for key in VALUE_KEYS:
        n = base.sites.get(key, 0)
        for at in list(range(n)) + (['all'] if n > 1 else []):
            try:
                r = Twin(stmt, (key, at))
            except (ValueError, ZeroDivisionError):
                continue
            if r.injected_at is not None:
                add(key, at, r.concl)
    if base.concl[0] == 'one' and base.concl[1] != 0:
        add('opposite', 0, ('one', -base.concl[1]))
    return base, out


def twin_blank(stmt, step, side, idx):
    base = Twin(stmt)
    row = base.rows[step][1 if side == 'L' else 2]
    piece = lambda ch: (ch['c'], Fr(0)) if ch['v'] else (Fr(0), ch['c'])
    value, wrong = piece(row[idx]), []

    def add(key, val):
        if val != value and all(w[1] != val for w in wrong):
            wrong.append((key, val))
    for key in VALUE_KEYS:
        try:
            r = Twin(stmt, (key, ('step', step)))
        except (ValueError, ZeroDivisionError):
            continue
        if r.injected_at != step or len(r.rows) <= step:
            continue
        rs = r.rows[step][1 if side == 'L' else 2]
        if len(rs) != len(row) or rs[idx]['t'] != 'T':
            continue
        add(key, piece(rs[idx]))
    if value != (0, 0):
        add('opposite', (-value[0], -value[1]))
    return value, wrong


# =========================================================================================================
# 3. Checking one problem as the page shows it
# =========================================================================================================
def fr(pair):
    return None if pair is None else Fr(pair[0], pair[1])


def row_trees(row):
    return read(row['L']['tex']), (read(row['R']['tex']) if row['R'] else None)


def op_of(move, v):
    """The signed term a 'Subtract ... from both sides.' or 'Add ... to both sides.' label names."""
    m = re.match(r'^(Subtract|Add) \$(.+?)\$ (?:from|to) both sides\.$', move)
    if not m:
        return None
    tree = read(m.group(2))
    return tree if m.group(1) == 'Add' else ('sum', [(-1, ('paren', tree))])


def check_chain(pid, p, use_sympy, wrong_line=None):
    """Every line of a chain against its label.  wrong_line: the step that is meant not to follow (Find the Mistake)."""
    v, bad = p['v'], []
    stem = read(p['stem'])
    is_eq = isinstance(stem, tuple) and stem[0] == 'eq'
    sL, sR = row_trees(p['start'])
    if is_eq:
        if not (same(sL, stem[1], v) and same(sR, stem[2], v)):
            bad.append('the first line is not the problem')
    elif not same(sL, stem, v):
        bad.append('the first line is not the problem')
    prev = (sL, sR)
    plus = lambda a, b: ('sum', [(1, ('paren', a)), (1, ('paren', b))])
    times = lambda a, k: (lambda env: ev(a, env) * k)
    for i, st in enumerate(p['steps']):
        rL, rR = row_trees(st['res'])
        ok, kind, why = True, st['type'], ''
        w = row_trees(st['work']) if st['work'] else None
        if not is_eq:
            ok = same(rL, prev[0], v) and (w is None or same(w[0], prev[0], v))
            why = 'the expression changed value'
        elif kind == 'cross':
            pl, pr = frac_parts(prev[0]), frac_parts(prev[1])
            ok = pl is not None and pr is not None \
                and same(rL, lambda e: ev(pl[0], e) * ev(pr[1], e), v) and same(rR, lambda e: ev(pr[0], e) * ev(pl[1], e), v) \
                and (w is None or (same(w[0], rL, v) and same(w[1], rR, v)))
            why = 'not the cross products'
        elif kind == 'clear':
            m = re.search(r'\$(\d+)\$', st['move'])
            k = int(m.group(1)) if m else 0
            ok = k > 1 and same(rL, times(prev[0], k), v) and same(rR, times(prev[1], k), v) \
                and '\\dfrac' not in st['res']['L']['tex'] + st['res']['R']['tex'] and '.' not in st['res']['L']['tex'] + st['res']['R']['tex'] \
                and (w is None or (same(w[0], rL, v) and same(w[1], rR, v)))
            why = 'not every term times %s, or a fraction is left' % k
            if i != wrong_line and k != written_lcd(prev):
                ok, why = False, 'the multiplier %s is not the least one (%s)' % (k, written_lcd(prev))
        elif kind in ('dist', 'combine'):
            ok = same(rL, prev[0], v) and same(rR, prev[1], v) and (w is None or (same(w[0], prev[0], v) and same(w[1], prev[1], v)))
            why = 'a side changed value'
            both = st['res']['L']['tex'] + st['res']['R']['tex']
            before = p['steps'][i - 1]['res'] if i else p['start']
            if kind == 'dist' and both.count('(') != (before['L']['tex'] + before['R']['tex']).count('(') - 1:
                ok, why = False, 'not one set of parentheses removed'
            if kind == 'combine' and max(len(st['res']['L']['pieces']), len(st['res']['R']['pieces'])) > 2:
                ok, why = False, 'like terms are left'
        elif kind in ('var', 'const'):
            op = op_of(st['move'], v)
            if op is None or w is None:
                ok, why = False, 'cannot read the label'
            else:
                ok = same(w[0], plus(prev[0], op), v) and same(w[1], plus(prev[1], op), v) and same(rL, w[0], v) and same(rR, w[1], v)
                why = 'not the same operation on both sides'
                isv = bool(names(op))
                if ok and isv != (kind == 'var'):
                    ok, why = False, 'the label moves the other kind of term'
                a, b = lin(rL, v), lin(rR, v)
                if ok and i != wrong_line and kind == 'var' and a[0] != 0 and b[0] != 0:
                    ok, why = False, 'the variable is still on both sides'
                if ok and i != wrong_line and kind == 'const' and not ((a[1] == 0 and b[0] == 0) or (b[1] == 0 and a[0] == 0)):
                    ok, why = False, 'a number is still with the variable'
        elif kind == 'div':
            m = re.match(r'^Divide both sides by \$(.+?)\$\.$', st['move'])
            pv = number(read(m.group(1))) if m else None
            ok = pv not in (None, 0) and same(rL, times(prev[0], 1 / pv), v) and same(rR, times(prev[1], 1 / pv), v) \
                and (w is None or (same(w[0], rL, v) and same(w[1], rR, v)))
            why = 'not both sides divided by %s' % pv
        elif kind == 'flip':
            ok = same(rL, prev[1], v) and same(rR, prev[0], v) and lin(rL, v) == (1, 0)
            why = 'not the same equation turned around'
        else:
            ok, why = False, 'unknown move'
        if i == wrong_line:
            if ok:
                bad.append('line %d was meant not to follow, but it does' % (i + 1))
        elif not ok:
            bad.append('line %d (%s): %s' % (i + 1, st['move'], why))
        prev = (rL, rR)
    return bad, prev, stem, is_eq


def written_lcd(prev_trees):
    """The least number that clears every denominator and decimal printed in a line."""
    k = 1

    def walk(node):
        nonlocal k
        if node[0] == 'num' and node[2]:
            k = lcm(k, 10 ** node[2])
        elif node[0] == 'sum':
            for _, t in node[1]:
                walk(t)
        elif node[0] == 'paren':
            walk(node[1])
        elif node[0] == 'prod':
            for f in node[1]:
                walk(f)
        elif node[0] == 'frac':
            d = number(node[2])
            n = number(node[1])
            if d is not None and n is not None:
                k = lcm(k, (n / d).denominator)
            elif d is not None:
                k = lcm(k, int(d))
                walk(node[1])
    for t in prev_trees:
        if t is not None:
            walk(t)
    return k


def allowed_skills(stem, v, kind, is_eq):
    if not is_eq:
        return {'minus'}
    if kind in ('none', 'all'):
        return {'count'}
    L, R = stem[1], stem[2]
    if frac_parts(L) and frac_parts(R):
        return {'prop'}
    tex_nodes = []

    def walk(node):
        tex_nodes.append(node[0] if node[0] != 'num' or not node[2] else 'dec')
        if node[0] == 'sum':
            for _, t in node[1]:
                walk(t)
        elif node[0] == 'paren':
            walk(node[1])
        elif node[0] == 'prod':
            for f in node[1]:
                walk(f)
        elif node[0] == 'frac':
            walk(node[1]); walk(node[2])
    walk(L); walk(R)
    if 'frac' in tex_nodes or 'dec' in tex_nodes:
        return {'clear'}
    if 'paren' in tex_nodes:
        return {'dist'}
    one_side = (lin(L, v)[0] == 0) != (lin(R, v)[0] == 0)
    return {'both', 'two'} if one_side else {'both'}


STYLE = [(r'(?<![\d.{])1[a-z]', 'a coefficient of 1 is written'), (r'\+\s*-|-\s*-|\+\s*\+', 'two signs in a row'), (r'(?<![\d.])0[a-z]', 'a zero term is written'),
         (r'\\cdot\s*-', 'a negative number with no parentheses after a times sign'), (r'\.\d*0(?!\d)', 'a decimal ends in zero'), (r'\d{5,}', 'a number is very long')]


def style_lint(p):
    """How the lines are written: no 1x, no + -, no 0x, no closing zeros."""
    bad, texts = [], [p['stem'], p.get('answerTex') or '']
    for row in [p['start']] + [st['res'] for st in p['steps']] + [st['work'] for st in p['steps'] if st['work']]:
        texts += [row['L']['tex'], row['R']['tex'] if row['R'] else '']
    for t in texts:
        plain = re.sub(r'\\textcolor\{[^{}]*\}|\{\}', '', t)
        for pat, what in STYLE:
            if re.search(pat, plain):
                bad.append('%s: %s' % (what, t))
    return bad[:2]


def check_problem(pid, p, use_sympy, count_ok=False):
    """Returns a list of what is wrong with one problem as the page shows it."""
    v, bad = p['v'], []
    bad += style_lint(p)
    try:
        chain_bad, last, stem, is_eq = check_chain(pid, p, use_sympy)
    except (ValueError, ZeroDivisionError, KeyError, TypeError) as e:
        return ['cannot be read: %s' % e]
    bad += chain_bad
    kind = p['concl']['kind']
    if is_eq:
        mine = solve(stem, v)
        if use_sympy:
            theirs = sympy_solve(stem, v)
            if theirs != mine:
                bad.append('sympy says %s, exact arithmetic says %s' % (theirs, mine))
        if kind != mine[0]:
            bad.append('the page says %s, the equation has %s' % (kind, mine[0]))
        elif kind == 'one':
            val = fr(p['concl']['value'])
            if val != mine[1]:
                bad.append('the page answers %s, the solution is %s' % (val, mine[1]))
            if lin(last[0], v) != (1, 0) or lin(last[1], v) != (0, mine[1]):
                bad.append('the last line is not "%s = %s"' % (v, mine[1]))
            ans = read(p['answerTex'])
            if lin(ans[1], v) != (1, 0) or number(ans[2]) != mine[1]:
                bad.append('the answer key line is off: %s' % p['answerTex'])
            ck = p['check']
            if not ck:
                bad.append('no check line')
            else:
                nums = re.findall(r'\$(.+?)\$', ck['line'])
                try:
                    x = number(read(nums[0])[2]); lv = number(read(nums[1])); rv = number(read(nums[2]))
                    if x != mine[1] or lv != ev(stem[1], {v: x}) or rv != ev(stem[2], {v: x}) or lv != rv:
                        bad.append('the check line has the wrong numbers: %s' % ck['line'])
                except (ValueError, IndexError, TypeError):
                    bad.append('the check line cannot be read: %s' % ck['line'])
        else:
            a, b = number(last[0]), number(last[1])
            if a is None or b is None or (a == b) != (kind == 'all'):
                bad.append('the last line does not show a %s statement' % ('true' if kind == 'all' else 'false'))
            line = p['concl']['line'] or ''
            if (' is true.' in line) != (kind == 'all') or (' is false.' in line) != (kind == 'none'):
                bad.append('the closing sentence does not match: %s' % line)
            st = read(p['concl']['stmt'])
            if number(st[1]) != a or number(st[2]) != b:
                bad.append('the closing sentence quotes another statement')
    else:
        want = lin(stem, v)
        got = (fr(p['concl']['value']['c']), fr(p['concl']['value']['k']))
        if kind != 'expr' or got != want or lin(read(p['answerTex']), v) != want:
            bad.append('the simplified expression is %s, the page has %s' % (want, got))
    # the answers that named mistakes produce
    try:
        base, mine_m = twin_mistakes(stem)
        if [r[0] for r in base.rows] != [s['type'] for s in p['steps']]:
            bad.append('the second model takes other moves: %s' % '>'.join(r[0] for r in base.rows))
        else:
            for i, (r, s) in enumerate(zip(base.rows, p['steps'])):
                rl, rr = row_trees(s['res'])
                if not same(rl, lambda e: side_val(r[1], e[v]), v) or (rr is not None and not same(rr, lambda e: side_val(r[2], e[v]), v)):
                    bad.append('the second model has another line %d' % (i + 1))
        theirs = [(m['key'], m['at'], ('one', fr(m['value'])) if not isinstance(m['value'], dict) else ('expr', (fr(m['value']['c']), fr(m['value']['k'])))) for m in p['mistakes']]
        if theirs != mine_m:
            bad.append('tagged wrong answers differ.\n        page:   %s\n        second: %s' % (theirs, mine_m))
        for key, at, concl in mine_m:                                  # a wrong answer must really be wrong
            if concl[0] == 'one' and is_eq and solve(stem, v) == ('one', concl[1]):
                bad.append('the %s answer is the right answer' % key)
    except (ValueError, ZeroDivisionError, KeyError) as e:
        bad.append('the second model cannot read it: %s' % e)
    if 'skill' in p:
        ok = allowed_skills(stem, v, kind, is_eq) | ({'count'} if count_ok else set())
        if p['skill'] not in ok:
            bad.append('skill tag %s does not fit (expected one of %s)' % (p['skill'], sorted(ok)))
    if p.get('accept') is False:
        bad.append('it is not a problem its pattern %s makes (shape %s)' % (p.get('pat'), p['shape']))
    return bad


# =========================================================================================================
# 4. The whole sheet
# =========================================================================================================
def load_content(sheet_dir):
    spec = importlib.util.spec_from_file_location('content', os.path.join(sheet_dir, 'content.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def node_bin():
    return os.environ.get('AF_NODE') or shutil.which('node') or '/usr/local/bin/node'


def page_text(page):
    """Every piece of text a student can meet: the page's own text and the strings in its scripts."""
    body = re.sub(r'<style.*?</style>|<!--.*?-->', ' ', page, flags=re.S)
    scripts = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>(.*?)</script>', body, flags=re.S)
    static = re.sub(r'<script.*?</script>', ' ', body, flags=re.S)
    lines = set()
    for chunk_ in re.split(r'<(?:p|div|li|h\d|button|td|th|label|title|span class="tab-row-label")\b[^>]*>|</(?:p|div|li|h\d|button|td|th|label|title)>', static):
        t = ' '.join(htmllib.unescape(re.sub(r'<[^>]+>', ' ', chunk_)).split())
        if t:
            lines.add('PAGE  ' + t)
    def walk(node, key):
        if isinstance(node, str):
            lines.add('DATA  %s: %s' % (key, node))
        elif isinstance(node, dict):
            for k2, v2 in node.items():
                walk(v2, k2)
        elif isinstance(node, list):
            for v2 in node:
                walk(v2, key)
    for js in scripts:
        if js.lstrip().startswith('window.AF_DATA'):
            walk(json.loads(re.search(r'window\.AF_DATA = (.*);\s*$', js, flags=re.S).group(1).replace('<\\/', '</')), '')
            continue
        js = re.sub(r'/\*.*?\*/', ' ', js, flags=re.S)
        for a, b in re.findall(r"'((?:[^'\\\n]|\\.)*)'|\"((?:[^\"\\\n]|\\.)*)\"", js):
            s = a or b
            if re.search(r'[A-Za-z0-9]', s):                 # every piece of text in the scripts, short ones too
                lines.add('SCRIPT  ' + s)
    # a backslash in front of a quotation mark is left over from the way a line was typed, and the page would show it
    for l in sorted(lines):
        if not l.startswith('SCRIPT') and re.search(r'''\\['"\u2019]''', l):
            fail('a backslash shows in front of a quotation mark: %s' % l[:160])
    return lines


# How the page reads what a student types: (text, variable, (coefficient, constant)) or None when it is not an answer.
# The values are written out here by hand; the page's reader has to agree with every one.
TYPED_READS = [
    ('5', 'x', ('0', '5')), ('-5', 'x', ('0', '-5')), ('\u22125', 'x', ('0', '-5')), (' 12 ', 'x', ('0', '12')),
    ('x = 7', 'x', ('0', '7')), ('X=7', 'x', ('0', '7')), ('x = -7', 'x', ('0', '-7')), ('n = 4', 'n', ('0', '4')),
    ('7/3', 'x', ('0', '7/3')), ('-7/3', 'x', ('0', '-7/3')), ('6/4', 'x', ('0', '3/2')), ('x = 1/2', 'x', ('0', '1/2')),
    ('2 1/3', 'x', ('0', '7/3')), ('-2 1/3', 'x', ('0', '-7/3')), ('1 1/2', 'x', ('0', '3/2')),
    ('0.5', 'x', ('0', '1/2')), ('.25', 'x', ('0', '1/4')), ('2.50', 'x', ('0', '5/2')), ('-1.5', 'x', ('0', '-3/2')),
    ('1,000', 'x', ('0', '1000')), ('(5)', 'x', ('0', '5')), ('+5', 'x', ('0', '5')), ('2 + 3', 'x', ('0', '5')),
    ('3x + 2', 'x', ('3', '2')), ('2 + 3x', 'x', ('3', '2')), ('2x - 5', 'x', ('2', '-5')), ('-4 + 3x', 'x', ('3', '-4')),
    ('x', 'x', ('1', '0')), ('-x', 'x', ('-1', '0')), ('3*x', 'x', ('3', '0')), ('x/3', 'x', ('1/3', '0')),
    ('2x/3', 'x', ('2/3', '0')), ('2/3x', 'x', ('2/3', '0')), ('(2/3)x', 'x', ('2/3', '0')), ('-x/2', 'x', ('-1/2', '0')),
    ('x + x', 'x', ('2', '0')), ('0.5x', 'x', ('1/2', '0')), ('3n', 'n', ('3', '0')), ('3N - 1', 'n', ('3', '-1')),
    ('', 'x', None), ('   ', 'x', None), ('x =', 'x', None), ('abc', 'x', None), ('y', 'x', None), ('3y', 'x', None),
    ('3x', 'n', None), ('2x + y', 'x', None), ('3/0', 'x', None), ('1 1/0', 'x', None), ('--5', 'x', None),
    ('5/', 'x', None), ('1/2/3', 'x', None), ('2x3', 'x', None), ('1.2.3', 'x', None), ('0.1234567', 'x', None),
    ('5 = 5', 'x', None), ('no solution', 'x', None), ('5!', 'x', None), ('-', 'x', None), ('/3', 'x', None),
]
# When a typed number counts as the answer: (text, the exact answer, accepted). An exact match in any form counts; a
# decimal counts only for an answer whose decimal form never ends, and only within 0.001 of it.
TYPED_MATCHES = [
    ('5', '5/1', True), ('5.0', '5/1', True), ('x = 5', '5/1', True), ('10/2', '5/1', True), ('-5', '5/1', False),
    ('5.001', '5/1', False), ('4.9995', '5/1', False), ('5.5', '5/1', False), ('6', '5/1', False), ('4', '5/1', False),
    ('5x', '5/1', False), ('x', '1/1', False), ('', '5/1', False), ('five', '5/1', False),
    ('1/2', '1/2', True), ('0.5', '1/2', True), ('.50', '1/2', True), ('2/4', '1/2', True), ('0.501', '1/2', False),
    ('0.4995', '1/2', False), ('-1/2', '1/2', False), ('2', '1/2', False),
    ('3/2', '3/2', True), ('1.5', '3/2', True), ('1 1/2', '3/2', True), ('2/3', '3/2', False), ('1.4995', '3/2', False),
    ('2/3', '2/3', True), ('4/6', '2/3', True), ('0.667', '2/3', True), ('0.6667', '2/3', True), ('.666', '2/3', True),
    ('0.67', '2/3', False), ('0.66', '2/3', False), ('0.665', '2/3', False), ('0.7', '2/3', False), ('1', '2/3', False),
    ('3/2', '2/3', False), ('-0.667', '2/3', False),
    ('-1/3', '-1/3', True), ('-0.333', '-1/3', True), ('-.3333', '-1/3', True), ('0.333', '-1/3', False), ('-0.33', '-1/3', False),
    ('7/3', '7/3', True), ('2 1/3', '7/3', True), ('2.333', '7/3', True), ('2.33', '7/3', False), ('2.3', '7/3', False),
    ('1/7', '1/7', True), ('0.143', '1/7', True), ('0.14', '1/7', False),
    ('0', '0/1', True), ('0.0', '0/1', True), ('0.001', '0/1', False), ('-0', '0/1', True),
]


def piece_of(tex, stem):
    """True when the formula is a whole piece of the printed equation: a side, a term, or what stands inside or in front of parentheses."""
    t, st = ' '.join(tex.split()), ' '.join(stem.split())
    i = st.find(t)
    while i != -1:
        before, after = st[:i], st[i + len(t):]
        if (before == '' or before.endswith(('= ', '(', '+ ', '- '))) and (after == '' or after.startswith((' =', ')', ' +', ' -'))):
            return True
        i = st.find(t, i + 1)
    return False


def check_word(C, D, P):
    items, src_items = D['word']['items'], C.WORD['items']
    tab_of = {k: tab for k, _, _, tab, _ in C.SKILLS}
    want_tabs = [ln['tab'] for ln in C.LEARN for _ in range(2)]
    if [tab_of.get(q['skill']) for q in items] != want_tabs:
        fail('Word Problems needs two problems for each skill tab, in the order of the tabs (now: %s)' % [tab_of.get(q['skill']) for q in items])
    kinds = []
    for q, w in zip(items, src_items):
        p, qid = P[q['id']], q['id']
        v = p['v']
        truth = solve(read(p['stem']), v)
        kinds.append(truth[0])
        src_nums = sorted(Fr(x) for x in re.findall(r'\d+(?:\.\d+)?', q['src']))
        number = lambda t: Fr(t) if re.fullmatch(r'-?\d+(?:\.\d+)?', t.strip()) else None
        for part in ('story', 'let', 'setup', 'answer'):
            if re.search(r'\d', re.sub(r'\$[^$]*\$', ' ', q[part])):
                fail('%s %s: a number is written outside the math marks' % (qid, part))
        if not q['label'].strip() or '$' in q['label']:
            fail('%s: the answer box needs a plain name' % qid)
        # the name beside the answer box is the quantity the "Let" line names
        let_words = set(re.findall(r'[a-z]+', q['let'].lower()))
        for word in re.findall(r'[a-z]+', q['label'].lower()):
            if word not in ('in', 'of', 'the', 'a') and word not in let_words:
                fail('%s: the answer box asks for "%s", and the line "%s" does not name it' % (qid, q['label'], q['let']))
                break
        # the story: its numbers are the numbers of the equation, once each
        story_spans = re.findall(r'\$([^$]*)\$', q['story'])
        story_nums = [number(t) for t in story_spans]
        if None in story_nums:
            fail('%s story: only plain numbers belong in the story (found $%s$)' % (qid, story_spans[story_nums.index(None)]))
            continue
        plain = re.sub(r'\$[^$]*\$', ' ', q['story'])
        for words, value in sorted(w.get('words', {}).items()):
            hits = len(re.findall(r'\b%s\b' % re.escape(words), plain))
            if not hits:
                fail('%s story: the words "%s" are not in the story' % (qid, words))
            story_nums += [Fr(value)] * hits
        if sorted(story_nums) != src_nums:
            fail('%s: the story has the numbers %s and the equation has %s' % (qid, [str(x) for x in sorted(story_nums)], [str(x) for x in src_nums]))
        if not q['story'].rstrip().endswith('?'):
            fail('%s story: it should end with the question' % qid)
        # the line that names the letter, and the formulas of the setup line
        if not q['let'].startswith('Let $%s$ be ' % v) or q['let'].count('$') != 2:
            fail('%s: the first line should read "Let $%s$ be ..."' % (qid, v))
        for t in re.findall(r'\$([^$]*)\$', q['setup']):
            if t.strip() == v:
                continue
            if number(t) is not None:
                if number(t) not in src_nums:
                    fail('%s setup: the number $%s$ is not in the equation' % (qid, t))
            elif not piece_of(t, p['stem']):
                fail('%s setup: $%s$ is not a piece of the equation $%s$' % (qid, t, p['stem']))
        # the closing sentence
        env = {v: truth[1]} if truth[0] == 'one' else {}
        try:
            also = [Fr(eval(e, {'__builtins__': {}}, dict(env))) for e in w.get('also', [])]
        except Exception as e:
            fail('%s: a formula in "also" cannot be worked out (%s)' % (qid, e)); continue
        ans_nums = []
        for t in re.findall(r'\$([^$]*)\$', q['answer']):
            if number(t) is not None:
                ans_nums.append(number(t))
            elif not piece_of(t, p['stem']):
                fail('%s answer: $%s$ is not a piece of the equation $%s$' % (qid, t, p['stem']))
        # a special case is said in words: "no ..." when nothing fits the story, "every ..." or "all ..." when everything does
        first = re.split(r'(?<=[.?])\s', re.sub(r'\$[^$]*\$', 'N', q['answer']))[0].lower()
        says_none, says_all = bool(re.search(r'\b(no|never|none)\b', first)), bool(re.search(r'\b(every|all|any|always)\b', first))
        if (truth[0] == 'none') != says_none or (truth[0] == 'all') != says_all:
            fail('%s: the equation has %s, and the closing sentence starts "%s"' % (qid, {'one': 'one solution', 'none': 'no solution', 'all': 'every number as a solution'}[truth[0]], q['answer'].split('. ')[0]))
        if truth[0] == 'one' and (not ans_nums or ans_nums[0] != truth[1]):
            fail('%s: the closing sentence should name the solution, %s, first (it has %s)' % (qid, truth[1], [str(x) for x in ans_nums]))
        allowed = set(src_nums) | set(also) | ({truth[1]} if truth[0] == 'one' else set())
        for x in ans_nums:
            if x not in allowed:
                fail('%s: the closing sentence has the number %s, which is neither the solution, a number of the story, nor a value listed in "also"' % (qid, x))
        for x, e in zip(also, w.get('also', [])):
            if x not in ans_nums:
                fail('%s: "also" lists %s = %s, which the closing sentence does not name' % (qid, e, x))
    if D['word']['mode'] == 'sol' and not ({'none', 'all'} <= set(kinds)):
        fail('Word Problems offers No solution and All real numbers on each card, so it should hold one story of each kind')
    if D['word']['mode'] != 'sol' and ({'none', 'all'} & set(kinds)):
        fail('a word problem has no solution or all real numbers, but the cards do not offer those answers (set mode to "sol")')
    print('word problems: %d stories, each tied to its equation (numbers, setup line, closing sentence); answers %s' % (len(items), ', '.join(kinds)))


def check_next(C):
    """The Exit Ticket sends a student on to the sheet after this one."""
    n = C.SHEET['number']
    if n < max(series.SHEETS) and C.SHEET.get('next') != n + 1:
        fail('the sheet after Sheet %d is Sheet %d, and this sheet names Sheet %s as the next one' % (n, n + 1, C.SHEET.get('next')))


def check_scale(dump, P, min_drags=12, min_pairs=2, min_refused=3):
    """The See It scale: every preset is walked to its end by button and by drag, and every state is weighed here."""
    for pre in dump['figure']['presets']:
        stem = read(P['see-%d' % (dump['figure']['presets'].index(pre) + 1)]['stem'])
        v = sorted(names(stem[1]) | names(stem[2]))[0]
        truth = solve(stem, v)
        if truth != ('one', Fr(pre['val'])) or ev(stem[1], {v: truth[1]}) != pre['total']:
            fail('See It %s: the bag should hold %s' % (pre['src'], truth))
        last, level_before, n_drags, n_pairs, n_refused, n_full = None, None, 0, 0, 0, 0
        for t in pre['trail']:
            eq = read(t['eq'])
            weigh = lambda pan: pan['x'] * pre['val'] + pan['u']
            level = weigh(t['L']) == weigh(t['R'])
            pans = (t['L']['x'], t['L']['u'], t['R']['x'], t['R']['u'])
            if min(pans) < 0:
                fail('See It %s: a pan holds a negative amount after "%s"' % (pre['src'], t['act']))
            for name in ('L', 'R'):             # a pan is 208 units wide; a bag takes 34 and a column of two blocks takes 18
                if t[name]['x'] * 34 + ((t[name]['u'] + 1) // 2) * 18 > 208:
                    fail('See It %s: the %s pan holds more than fits on it after "%s"' % (pre['src'], 'left' if name == 'L' else 'right', t['act']))
            if t['act'].startswith('drop:'):
                # a drag changes one pan; a line can only balance again when both pans got the same change
                _, item, src_pan, dst_pan = t['act'].split(':')
                n_drags += 1
                was = (last['L']['x'], last['L']['u'], last['R']['x'], last['R']['u'])
                grew = len(t.get('log') or []) - len(last.get('log') or [])
                # the pans a drag may change are the ones it names, by one of the thing that was dragged
                idx = 0 if item == 'bag' else 1
                want_change = {'L': [0, 0], 'R': [0, 0]}
                if src_pan in want_change:
                    want_change[src_pan][idx] -= 1
                if dst_pan in want_change:
                    want_change[dst_pan][idx] += 1
                got_change = {'L': [pans[0] - was[0], pans[1] - was[1]], 'R': [pans[2] - was[2], pans[3] - was[3]]}
                if pans != was and got_change != want_change:
                    fail('See It %s: the drag "%s" changed something other than the %s it moved (%s)' % (pre['src'], t['act'], item, got_change))
                if re.fullmatch(r'The (left|right) pan has no room for another (bag|block)\.', t['msg']):
                    n_full += 1
                if pans == was:
                    n_refused += 1
                    why = t['msg'].startswith('The pans do not balance yet. ') or re.search(r' pan has no room for another (bag|block)\.$', t['msg']) or t['msg'].startswith('This equation is solved.')
                    if grew or not why or (t['msg'].startswith('This equation is solved.') != bool(last['solved'])):
                        fail('See It %s: a drag that was turned away should say why and write nothing (%s: "%s")' % (pre['src'], t['act'], t['msg']))
                elif level:
                    dl = (pans[0] - level_before[0], pans[1] - level_before[1])
                    dr = (pans[2] - level_before[2], pans[3] - level_before[3])
                    if dl != dr:
                        fail('See It %s: the pans balance after "%s", but the two pans did not get the same change' % (pre['src'], t['act']))
                    elif dl != (0, 0):
                        n_pairs += 1
                        words = t['log'][-1] if grew == 1 else ''
                        verb = 'Subtract' if sum(dl) < 0 else 'Add'
                        amount = v if dl[0] else '1'
                        if abs(sum(dl)) != 1 or not words.startswith('%s $%s$ %s both sides: $' % (verb, amount, 'from' if verb == 'Subtract' else 'to')):
                            fail('See It %s: the written step for "%s" should start "%s $%s$ ..." (it reads "%s")' % (pre['src'], t['act'], verb, amount, words))
                    elif grew:
                        fail('See It %s: a step was written for a drag that was put back (%s)' % (pre['src'], t['act']))
                elif sum(abs(a - b) for a, b in zip(pans, was)) not in (1, 2):
                    fail('See It %s: one drag moved more than one thing (%s)' % (pre['src'], t['act']))
            if level:
                level_before = pans
            if lin(eq[1], v) != (t['L']['x'], t['L']['u']) or lin(eq[2], v) != (t['R']['x'], t['R']['u']):
                fail('See It %s: the line under the scale is not what is on the pans (%s)' % (pre['src'], t['eq']))
            if (eq[0] == 'eq') != level or (t['tilt'] == 0) != level or (t['tilt'] < 0) != (weigh(t['L']) < weigh(t['R'])):
                fail('See It %s: the scale tips the wrong way after "%s"' % (pre['src'], t['act']))
            if level and solve(('eq', eq[1], eq[2]), v) != truth:
                fail('See It %s: a balanced line has another solution (%s)' % (pre['src'], t['eq']))
            if t.get('log') and (t['act'] in ('bag', 'block', 'split') or (t['act'].startswith('drop:') and level and len(t['log']) > len(last.get('log') or []))):
                logged = read(re.findall(r'\$(.+?)\$', t['log'][-1])[-1])
                if lin(logged[1], v) != lin(eq[1], v) or lin(logged[2], v) != lin(eq[2], v):
                    fail('See It %s: the written step does not match the pans' % pre['src'])
            last = t
        ends = [t for t in pre['trail'] if not t['act'].startswith('drop:')]
        if not ends[-1]['solved'] or ('$%s = %d$' % (v, pre['val'])) not in ends[-1]['msg'] or ('$%d$.' % pre['total']) not in ends[-1]['msg']:
            fail('See It %s: the closing message is off: %s' % (pre['src'], ends[-1]['msg']))
        if not last['solved'] or (last['act'].startswith('drop:') and (last['L'], last['R']) != (ends[-1]['L'], ends[-1]['R'])):
            fail('See It %s: a drag changed the pans after the equation was solved' % pre['src'])
        if n_drags < min_drags or n_pairs < min_pairs or n_refused < min_refused:
            fail('See It %s: the walk should drag at least %d times, with %d finished pairs and %d drags turned away (now %d, %d, %d)' % (pre['src'], min_drags, min_pairs, min_refused, n_drags, n_pairs, n_refused))
        if n_full != 1:
            fail('See It %s: the walk should fill a pan and have the next bag turned away, once (now %d times)' % (pre['src'], n_full))
    # the sentences the figure composes, compared whole, with one block and with several
    want_says = {
        'solved1': 'One bag holds 1 block, so $x = 1$. In the equation you started with, both sides come to $5$.',
        'solved3': 'One bag holds 3 blocks, so $n = 3$. In the equation you started with, both sides come to $11$.',
        'split1': 'The 2 bags balance 2 blocks, so one bag balances 1 block.',
        'split3': 'The 2 bags balance 6 blocks, so one bag balances 3 blocks.',
        'offYes': 'A bag came off the left pan only, so the pans no longer balance. Take a bag off the right pan too, or undo the move.',
        'offNo': 'A block came off the right pan only, so the pans no longer balance. The left pan has no block to take off, so undo the move.',
        'onYes': 'A block went on the right pan only, so the pans no longer balance. Put a block on the left pan too, or undo the move.',
        'onNo': 'A bag went on the left pan only, so the pans no longer balance. The right pan has no room for another bag, so undo the move.',
        'across': 'A block moved from the left pan to the right pan. One pan lost a block and the other gained one, so the pans no longer balance. Undo the move to go on.',
        'bothOff': 'One bag came off each pan, so the pans balance again.',
        'bothOn': 'One block went on each pan, so the pans balance again.',
        'wait': 'The pans do not balance yet. Take a bag off the right pan too, or undo the move.',
        'full': 'The right pan has no room for another bag.',
        'done': 'This equation is solved. Choose Start over or another equation to go on.',
    }
    for key, text in sorted(want_says.items()):
        if dump['figure'].get('says', {}).get(key) != text:
            fail('See It says "%s", expected "%s"' % (dump['figure'].get('says', {}).get(key), text))
    print('See It: %d equations walked to the end by button and by drag (%d drags), tipping and undo included' % (
        len(dump['figure']['presets']), sum(1 for pre in dump['figure']['presets'] for t in pre['trail'] if t['act'].startswith('drop:'))))


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    sheet = args[0]
    sheet_dir = os.path.join(HERE, sheet) if not os.path.isabs(sheet) else sheet
    quick, pin = '--quick' in args, '--pin' in args
    C = load_content(sheet_dir)
    if C.SHEET['kinds'][0] != 'linear':              # a sheet built on another model has its own checker: verify_<model>.py
        import importlib                             # (it keeps its findings in its own copy of this module, so it calls check_next itself)
        return importlib.import_module('verify_' + C.SHEET['kinds'][0]).main(args, C, sheet_dir)
    check_next(C)
    n = C.SHEET['number']
    out_dir = os.path.join(HERE, 'out')
    page_path = args[args.index('--page') + 1] if '--page' in args else os.path.join(out_dir, series.file_name(n))
    data_path = args[args.index('--data') + 1] if '--data' in args else os.path.join(out_dir, os.path.basename(sheet_dir.rstrip('/')) + '-data.json')
    with open(page_path, encoding='utf-8') as f:
        page = f.read()
    m = re.search(r'window\.AF_DATA = (.*?);\n</script>', page, flags=re.S)
    D = json.loads(m.group(1).replace('<\\/', '</'))
    with open(data_path, encoding='utf-8') as f:
        if json.load(f) != D:
            fail('the data file beside the page is not the data inside the page: rebuild')
    cmd = [node_bin(), os.path.join(HERE, 'tools', 'dump.js'), data_path, '12' if quick else '40', '150' if quick else '2000']
    if C.SHEET.get('figure'):
        cmd.append(os.path.join(sheet_dir, C.SHEET['figure']))
    env = dict(os.environ, AF_TYPED=json.dumps({'reads': [[t, v] for t, v, _ in TYPED_READS],
                                                'matches': [[t, list(map(int, tg.split('/')))] for t, tg, _ in TYPED_MATCHES]}))
    dump = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True, env=env).stdout)
    P = dump['problems']

    # ---- every problem printed on the sheet: exact arithmetic, sympy, every chain line, mistake answers, skill tag
    count_tabs = {ln['tab'] for ln in C.LEARN if ln['skill'] == 'count'}
    count_finds = {f['id'] for f in D['find'] if f['inj']['key'] in ('zeroNone', 'swapTF')}   # the mistake is about how many solutions
    n_bad = 0
    for pid, p in sorted(P.items()):
        count_ok = (p.get('pat') or '').startswith('sp') or pid.split('-')[0] in count_tabs or pid in count_finds
        bad = check_problem(pid, p, True, count_ok)
        for b in bad:
            fail('%s  %s: %s' % (pid, p['src'], b))
        n_bad += bool(bad)
    print('problems on the sheet: %d checked with sympy and line by line, %d with a problem' % (len(P), n_bad))

    # ---- blanks
    nb = 0
    for b in dump['blanks']:
        p = P[b['id']]
        try:
            value, wrong = twin_blank(read(p['stem']), b['step'], b['side'], b['idx'])
        except (ValueError, IndexError, KeyError) as e:
            fail('%s blank %d: the second model cannot find it (%s)' % (b['id'], b['k'], e)); continue
        got = (fr(b['value']['c']), fr(b['value']['k']))
        piece = read(p['steps'][b['step']]['res'][b['side']]['pieces'][b['idx']])
        if got != value or lin(piece, p['v']) != value:
            fail('%s blank %d: expects %s, the line shows %s, the second model has %s' % (b['id'], b['k'], got, lin(piece, p['v']), value))
        theirs = [(w['key'], (fr(w['value']['c']), fr(w['value']['k']))) for w in b['wrong']]
        if theirs != wrong:
            fail('%s blank %d: tagged wrong entries differ.\n        page:   %s\n        second: %s' % (b['id'], b['k'], theirs, wrong))
        nb += 1
    print('blanks: %d checked against the line they sit in and against the second model' % nb)

    # ---- Find the Mistake
    for f in dump['find']:
        p = dict(P[f['id']])
        ch = f['chain']
        p.update(steps=ch['steps'], start=ch['start'])
        wl = f['wrongLine']
        try:
            bad, last, stem, _ = check_chain(f['id'], p, False, wrong_line=None if wl == 'concl' else wl)
        except (ValueError, ZeroDivisionError) as e:
            fail('%s: cannot be read: %s' % (f['id'], e)); continue
        for b in bad:
            fail('%s: %s' % (f['id'], b))
        truth = solve(stem, p['v'])
        said = (ch['concl']['kind'], fr(ch['concl']['value']) if ch['concl']['kind'] == 'one' else None)
        if said == truth:
            fail('%s: the solution with the mistake still reaches the right answer' % f['id'])
        if wl == 'concl':
            if not ch['concl']['wrong'] or solve(('eq', last[0], last[1]), p['v']) != truth:
                fail('%s: the lines before the conclusion should all be right' % f['id'])
        else:
            if said[0] != 'one' or solve(('eq', last[0], last[1]), p['v']) != said:
                fail('%s: the last line and the answer do not agree' % f['id'])
        tw = Twin(read(P[f['id']]['stem']), (f['inj']['key'], f['inj']['at']))
        twl = 'concl' if getattr(tw, 'concl_wrong', False) else tw.injected_at
        if twl != wl or tw.concl != said:
            fail('%s: the second model puts the mistake at %s with answer %s' % (f['id'], twl, tw.concl))
        item = [x for x in D['find'] if x['id'] == f['id']][0]
        if item['choices'].count(item['inj']['key']) != 1 or len(set(item['choices'])) != len(item['choices']) or len(item['choices']) != 4:
            fail('%s: the four choices must be different and hold the right one once' % f['id'])
    lines = [f['wrongLine'] for f in dump['find']]
    if len(set(str(x) for x in lines)) < 3:
        fail('Find the Mistake: the wrong line sits in the same place too often: %s' % lines)
    print('Find the Mistake: %d solutions, wrong lines at %s' % (len(dump['find']), lines))

    # ---- fresh problems: a full check of a sample, then the answers of thousands
    ns = nsbad = 0
    for name, items in sorted(dump['samples'].items()):
        skill = C.PATTERN_SKILL[name[:2]]
        for p in items:
            p = dict(p, skill=skill, pat=name)
            bad = check_problem(name, p, False, name.startswith('sp'))
            ns += 1
            if bad:
                nsbad += 1
                if nsbad <= 12:
                    fail('fresh %s  %s: %s' % (name, p['src'], bad[0]))
    if nsbad > 12:
        fail('... and %d more fresh problems with a problem' % (nsbad - 12))
    total = 0
    for name, run in sorted(dump['runs'].items()):
        kinds, distinct = set(), set()
        for stem, v, kind, value in run['lines']:
            total += 1
            distinct.add(stem)
            try:
                mine = solve(read(stem), v)
            except (ValueError, ZeroDivisionError) as e:
                fail('fresh %s  %s: cannot be solved (%s)' % (name, stem, e)); break
            if mine != (kind, fr(value)):
                fail('fresh %s  %s: the page says %s %s, it is %s' % (name, stem, kind, value, mine)); break
            x, want = mine[1], run['ans']
            clean = (want == 'int' and mine[0] == 'one' and x.denominator == 1 and x != 0 and abs(x) <= 40) \
                or (want == 'frac' and mine[0] == 'one' and 1 < x.denominator <= 9 and abs(x.numerator) <= 30) \
                or (want == 'zero' and mine == ('one', 0)) or (want in ('none', 'all') and mine[0] == want)
            if not clean:
                fail('fresh %s  %s: answer %s is not the promised kind (%s)' % (name, stem, mine, want)); break
            if re.search(r'\d{4}|\.\d{3}', stem):
                fail('fresh %s  %s: a number is too long' % (name, stem)); break
        if len(distinct) < (8 if quick else 15):
            fail('fresh %s: only %d different problems in %d runs' % (name, len(distinct), len(run['lines'])))
    print('fresh problems: %d checked in full (%d with a problem), %d more solved from the printed equation; %d patterns' % (ns, nsbad, total, len(dump['runs'])))

    # ---- how a choice of "one solution / no solution / all real numbers" is graded
    for g in dump['kindGrades']:
        truth = P[g['id']]['concl']
        zero = truth['kind'] == 'one' and fr(truth['value']) == 0
        if g['given'] == truth['kind']:
            want = (True, None)
        elif truth['kind'] == 'one':
            want = (False, 'zeroNone' if zero and g['given'] == 'none' else 'missedOne')
        else:
            want = (False, 'gaveNumber' if g['given'] == 'one' else 'swapTF')
        if (g['result']['ok'], g['result']['key']) != want:
            fail('%s answered "%s": graded %s, expected %s' % (g['id'], g['given'], g['result'], want))

    # ---- how a typed answer is read, and when a typed number counts as the answer
    for (text, v, want), got in zip(TYPED_READS, dump['typed']['reads']):
        mine = None if got is None else (str(fr(got['c'])), str(fr(got['k'])))
        if mine != want:
            fail('typed %r (variable %s) is read as %s, expected %s' % (text, v, mine, want))
    for (text, target, want), got in zip(TYPED_MATCHES, dump['typed']['matches']):
        if got != want:
            fail('typed %r for the answer %s: %s, expected %s' % (text, target, 'accepted' if got else 'not accepted', 'accepted' if want else 'not accepted'))
    print('typed answers: %d readings and %d matches agree with the table' % (len(TYPED_READS), len(TYPED_MATCHES)))

    # ---- the questions with a plain number answer
    for q in D['prereq']:
        if q['kind'] != 'num':
            continue
        tree = read(q['tex'])
        t = tree[1][0][1]
        whole, fracn = t[1][0], t[1][1]
        w, top, bot = number(whole), number(fracn[1]), number(fracn[2])
        want = {'answer': w * top / bot, 'fracTopBottom': (w * top) / (w * bot), 'fracFlip': w * bot / top}
        if fr([q['answer']['n'], q['answer']['d']]) != ev(tree, {}) or ev(tree, {}) != want['answer']:
            fail('%s: the answer is %s' % (q['id'], ev(tree, {})))
        for wv in q['wrongs']:
            if wv['key'] not in want or fr([wv['value']['n'], wv['value']['d']]) != want[wv['key']] or want[wv['key']] == want['answer']:
                fail('%s: the wrong answer tagged %s is not what that mistake gives' % (q['id'], wv['key']))

    # ---- tags
    skills = {k: sid for k, sid, _, _, _ in C.SKILLS}
    questions = [(q['id'], q['skill']) for q in D['prereq']] + [(it['id'], it['skill']) for ln in D['learn'] for it in ln['faded'] + ln['quick']] \
        + [(q['id'], q['skill']) for s in D['sets'] for q in s['items']] + [(q['id'], q['skill']) for q in D['find'] + D['exit']] \
        + [(q['id'], q['skill']) for q in (D.get('word') or {'items': []})['items']]
    for qid, sk in questions:
        if sk not in skills:
            fail('%s has no skill tag in the table (%r)' % (qid, sk))
    if len(set(q for q, _ in questions)) != len(questions):
        fail('two questions share an id')
    for ids, what in ((list(skills.values()), 'skill'), ([v[0] for v in C.MISTAKES.values()], 'mistake')):
        if len(set(ids)) != len(ids):
            fail('two %s tags share an id' % what)
        for i in ids:
            if not re.match(r'^[a-z0-9]+(?:[-.][a-z0-9]+)*$', i):
                fail('%s tag id %r is not lower-case words joined by hyphens or dots' % (what, i))
    used = set()
    for p in list(P.values()) + [x for items in dump['samples'].values() for x in items]:
        used |= {mk['key'] for mk in p['mistakes']}
    for b in dump['blanks']:
        used |= {w['key'] for w in b['wrong']}
    used |= {g['result']['key'] for g in dump['kindGrades'] if g['result']['key']}
    used |= {k for f in D['find'] for k in f['choices']} | {w['key'] for q in D['prereq'] if q['kind'] == 'num' for w in q['wrongs']}
    for k in sorted(used - set(C.MISTAKES)):
        fail('the mistake %r has no tag in the table' % k)
    for k in sorted(set(C.MISTAKES) - used - {'unclassified'}):
        fail('the mistake tag %r is in the table but nothing on the sheet can produce it' % k)
    for s in D['sets']:
        tab_skills = {k for k, _, _, tab, _ in C.SKILLS if tab == s['key']}
        if tab_skills and any(q['skill'] not in tab_skills for q in s['items']):
            fail('set %s holds a problem tagged for another tab' % s['key'])
    if not any(f['inj']['key'] == 'negDist' for f in D['find']):
        fail('Find the Mistake has no sign-distribution error')
    print('tags: %d questions, each with a skill tag; %d mistake tags in use' % (len(questions), len(used)))

    # ---- counts and repeats
    for s in D['sets']:
        if len(s['items']) != 25:
            fail('set %s has %d problems, not 25' % (s['key'], len(s['items'])))
    if len(D['exit']) != 10 or len(D['find']) != 5 or len(D['prereq']) != 3:
        fail('expected 10 Exit Ticket problems, 5 Find the Mistake and 3 opening questions')
    for ln in D['learn']:
        if len(ln['faded']) != 2 or len(ln['quick']) != 8:
            fail('%s needs 2 faded examples and 8 Quick Check questions' % ln['tab'])
    exit_kinds = [P[q['id']]['concl']['kind'] for q in D['exit']]
    if 'none' not in exit_kinds or 'all' not in exit_kinds or {q['skill'] for q in D['exit']} != {k for k, _, _, tab, _ in C.SKILLS if tab}:
        fail('the Exit Ticket should touch every skill, with one no-solution and one all-real-numbers problem')
    seen = {}
    for pid, p in P.items():
        if pid.startswith(('p-', 'exit-', 'find-', 'word-')) or re.match(r's\d-[fqw]', pid):
            if p['src'] in seen:
                fail('the same problem appears twice: %s (%s and %s)' % (p['src'], seen[p['src']], pid))
            seen[p['src']] = pid

    # ---- word problems: each story, each setup line and each closing sentence is tied to its equation
    if D.get('word'):
        check_word(C, D, P)

    # ---- formulas in the lesson text
    static = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page, flags=re.S)
    forms = set(re.findall(r'\$([^$]+)\$', static))

    def data_strings(node, key=''):
        if isinstance(node, str):
            if key != 'src':
                forms.update(re.findall(r'\$([^$]+)\$', node))
        elif isinstance(node, dict):
            for k2, v2 in node.items():
                data_strings(v2, k2)
        elif isinstance(node, list):
            for v2 in node:
                data_strings(v2, key)
    data_strings(D)
    for tex in sorted(forms):
        try:
            tree = read(tex)
        except ValueError as e:
            fail('formula $%s$ cannot be read: %s' % (tex, e)); continue
        if not (isinstance(tree, tuple) and tree[0] in ('eq', 'ne')):
            continue
        claim = C.FORMULAS.get(tex)
        if claim is None:
            fail('formula $%s$ is in the lesson text but not in the FORMULAS table' % tex); continue
        vs = sorted(names(tree[1]) | names(tree[2]))
        if claim in ('true', 'false'):
            if vs or (ev(tree[1], {}) == ev(tree[2], {})) != (claim == 'true'):
                fail('formula $%s$ is not %s' % (tex, claim))
        elif claim != 'given':
            base = read(claim[1])
            bv = sorted(names(base[1]) | names(base[2]))[0]
            if claim[0] == 'solves':
                if lin(tree[1], bv) != (1, 0) or solve(base, bv) != ('one', number(tree[2])):
                    fail('formula $%s$ does not solve $%s$' % (tex, claim[1]))
            elif (solve(tree, bv) == solve(base, bv)) != (claim[0] == 'same'):
                fail('formula $%s$ should %s $%s$' % (tex, 'match' if claim[0] == 'same' else 'differ from', claim[1]))
    for tex in C.FORMULAS:
        if tex not in forms:
            fail('FORMULAS lists $%s$, which is not in the lesson text' % tex)
    said = [htmllib.unescape(re.sub(r'<[^>]+>', '', static))]

    def said_strings(node):
        if isinstance(node, str):
            said.append(node)
        elif isinstance(node, dict):
            for v2 in node.values():
                said_strings(v2)
        elif isinstance(node, list):
            for v2 in node:
                said_strings(v2)
    said_strings(D)
    said = '\n'.join(said)
    for a, b, equal, words in C.IDENTITIES:
        ta, tb = read(a), read(b)
        vs = sorted(names(ta) | names(tb)) or ['x']
        if same(ta, tb, vs[0]) != equal:
            fail('the lesson text treats $%s$ and $%s$ as %s' % (a, b, 'equal' if equal else 'different'))
        if words not in said:
            fail('the lesson no longer says "%s" (IDENTITIES checks that sentence: check the new wording and update the table)' % words)
    why = solve(read(P['why']['stem']), P['why']['v'])
    if why[0] != 'one' or ('$%s$' % why[1]) not in C.WHY['after']:
        fail('the Why It Matters paragraph should name the solution, %s' % (why[1],))
    print('lesson text: %d formulas read, %d equations matched to their claims, %d identities' % (len(forms), len(C.FORMULAS), len(C.IDENTITIES)))

    # ---- the See It figure
    if dump['figure']:
        check_scale(dump, P)

    # ---- the text: nothing changed since it was read
    lines = page_text(page)
    templ = set()
    for p in list(P.values()) + [x for items in dump['samples'].values() for x in items] + [f['chain'] for f in dump['find']]:
        for st in p['steps']:
            templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', st['move']))
            templ.add('MODEL  ' + st['goal'])
        for extra in (p['concl'].get('line'), (p.get('check') or {}).get('line')):
            if extra:
                templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', extra))
    if dump['figure']:
        for pre in dump['figure']['presets']:
            for t in pre['trail']:
                templ.add('FIGURE  ' + re.sub(r'\d+', 'N', t['msg']))
                templ.add('FIGURE  ' + re.sub(r'\d+', 'N', t['say']))
                for l in t.get('log', []):
                    templ.add('FIGURE  ' + re.sub(r'\$[^$]+\$', '$M$', l))
    text = sorted(lines | templ)
    if any(chr(8212) in t for t in text):
        fail('an em dash in the text')
    digest = hashlib.sha256('\n'.join(text).encode('utf-8')).hexdigest()
    pinned = os.path.join(sheet_dir, 'reviewed_text.txt')
    if pin:
        with open(pinned, 'w', encoding='utf-8', newline='\n') as f:
            f.write('# The text of this sheet as it was last read in full. verify.py --pin rewrites this file.\n# sha256 %s\n' % digest)
            f.write('\n'.join(text) + '\n')
        print('text: %d lines recorded as read' % len(text))
    elif '--no-text' in args:
        with open(pinned, encoding='utf-8') as f:
            old = [l.rstrip('\n') for l in f if not l.startswith('#')]
        print('text: %s (not counted in this run)' % ('unchanged' if sorted(old) == text else 'CHANGED since it was read'))
    elif not os.path.exists(pinned):
        fail('the text has not been recorded as read: run with --pin after reading it')
    else:
        with open(pinned, encoding='utf-8') as f:
            old = [l.rstrip('\n') for l in f if not l.startswith('#')]
        new_lines, gone = sorted(set(text) - set(old)), sorted(set(old) - set(text))
        if new_lines or gone:
            fail('the text changed since it was read (%d new, %d gone). New:\n        %s\n      Gone:\n        %s'
                 % (len(new_lines), len(gone), '\n        '.join(new_lines[:8]), '\n        '.join(gone[:8])))
        else:
            print('text: %d lines, unchanged since they were read' % len(text))

    for msg in NOTES:
        print('note: ' + msg)
    if FAILS:
        print('\nFAILED: %d problem(s)' % len(FAILS))
        for msg in FAILS[:60]:
            print('  - ' + msg)
        raise SystemExit(1)
    print('\nALL CHECKS PASSED')


if __name__ == '__main__':
    main()
