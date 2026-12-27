# -*- coding: utf-8 -*-
"""Checks a sheet built on the formula model (shell/formula.js): Algebra Foundations 6.

    python3 verify.py sheet-06            (verify.py hands a sheet of this kind to main() below)
    python3 verify.py sheet-06 --quick    fewer fresh problems
    python3 verify.py sheet-06 --pin      record the text as read, after reading what changed

The page's own model writes out everything it says about every problem (tools/dump_formula.js).  This file does
not trust any of it.  It has

  * its own reader of the formulas as the page prints them, and of the source notation (A = (1/2)bh ; h);
  * its own exact arithmetic for expressions in several letters (a polynomial over a polynomial, compared by
    cross-multiplying), and its own way to solve a formula for a letter, so that every answer is confirmed
    without the page's model.  The printed problems are solved a third time with sympy;
  * a line-by-line check that needs no model at all: each line has to be the line before it with the move
    named in its label done to both sides;
  * a second model of the order of the moves and of each named mistake, written from the lesson: several terms
    on the variable's side, so a term that does not hold the variable is removed; a denominator, so both sides
    are multiplied by it; a negative sign alone in front, so both sides are multiplied by -1; otherwise both
    sides are divided by what multiplies the variable;
  * entries typed the way a student may type them, made from this file's own trees and sent to the page's
    reader and grader: the right answer in several forms, the answer each mistake gives, an entry that still
    holds the variable, an entry without the parentheses a fraction needs, and entries that cannot be read.
"""
import hashlib, html as htmllib, itertools, json, os, re, subprocess, sys
from fractions import Fraction as Fr
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series
import verify as V

fail, note = V.fail, V.note

PI = '\u03c0'
KEYS = ['sameOp', 'order', 'mulDiv', 'negLost', 'negDist', 'otherKind', 'oneSide']        # the order the page tries the named mistakes in
GOAL = {'sub': 'Undo the addition.', 'add': 'Undo the subtraction.', 'div': 'Undo the multiplication.', 'mul': 'Undo the division.',
        'neg': 'Multiply both sides by $-1$.', 'tidy': 'Rewrite without a negative denominator.', 'flip': 'Write the variable on the left.',
        'subPos': 'Remove the positive term.'}
NOTE = {'neg': ' Each term changes its sign.', 'tidy': ' Each term on the top changes its sign.'}
TXT = {'unreadable': 'Enter what the variable equals, such as (y - b)/m or 2A/b. Use / for a fraction, and put parentheses around a top or a bottom that has more than one term.',
       'unreadableNum': 'Enter a number, such as 4, -2.5 or 7/3.',
       'unreadableBlank': 'Fill in each blank with a number or a term, such as 2, -b or 2A.',
       'parens': 'This entry is not graded yet. A top or a bottom with more than one term needs parentheses: type (y - b)/m for $\\dfrac{y - b}{m}$. '
                 'Without them, y - b/m is read as $y - \\dfrac{b}{m}$. Change your entry if you meant the fraction. If you leave it as it is, it is graded as typed the next time.',
       'startEq': 'Start with the formula.',
       'wordOff': 'Compare your work with the steps below, one line at a time. They show one way to solve the formula.',
       'L_printOne': 'Solve each formula for the variable named beside it. Show each step.',
       'L_printWord': 'Write the formula for each problem, then solve it for the variable the problem asks for. Show each step.'}
MOVES = [('sub', r'^Subtract \$(.+)\$ from both sides\.$'), ('add', r'^Add \$(.+)\$ to both sides\.$'),
         ('neg', r'^Multiply both sides by \$-1\$\.$'), ('mul', r'^Multiply both sides by \$(.+)\$\.$'), ('div', r'^Divide both sides by \$(.+)\$\.$'),
         ('tidy', r'^Multiply the top and the bottom of the fraction by \$-1\$\.$'), ('flip', r'^Write the formula with \$(.+)\$ on the left\.$')]
MOST_MOVES = 5                                   # a problem of this sheet takes this many lines at most
WHY_MARKS = {'sub': ('one', 'several'), 'add': ('one', 'several'), 'div': ('one', 'several'), 'mul': ('one', 'frac'),
             'neg': ('several',), 'tidy': ('several',), 'flip': ('one',)}


# =========================================================================================================
# 1. Exact arithmetic: a polynomial in the letters over a polynomial in the letters
# =========================================================================================================
ONE = {(): Fr(1)}


def _mono(a, b):
    if not a:
        return b
    if not b:
        return a
    d = dict(a)
    for l, p in b:
        d[l] = d.get(l, 0) + p
    return tuple(sorted(d.items()))


def _pmul(a, b):
    out = {}
    for m1, c1 in a.items():
        for m2, c2 in b.items():
            m = _mono(m1, m2)
            c = out.get(m, 0) + c1 * c2
            if c:
                out[m] = c
            else:
                out.pop(m, None)
    return out


def _padd(a, b, k=1):
    out = dict(a)
    for m, c in b.items():
        c2 = out.get(m, 0) + k * c
        if c2:
            out[m] = c2
        else:
            out.pop(m, None)
    return out


class Rat(object):
    """n / d, two polynomials.  Two of them are equal when the cross products are the same polynomial."""
    __slots__ = ('n', 'd')
    __hash__ = None

    def __init__(self, n, d=None):
        self.n, self.d = n, (ONE if d is None else d)
        if not self.d:
            raise ZeroDivisionError('a zero denominator')

    @staticmethod
    def num(k):
        k = Fr(k)
        return Rat({(): k} if k else {})

    @staticmethod
    def let(l, p=1):
        return Rat({((l, p),): Fr(1)})

    def __add__(self, o):
        if self.d == o.d:
            return Rat(_padd(self.n, o.n), self.d)
        return Rat(_padd(_pmul(self.n, o.d), _pmul(o.n, self.d)), _pmul(self.d, o.d))

    def __neg__(self):
        return Rat({m: -c for m, c in self.n.items()}, self.d)

    def __sub__(self, o):
        return self + (-o)

    def __mul__(self, o):
        return Rat(_pmul(self.n, o.n), _pmul(self.d, o.d))

    def __truediv__(self, o):
        if not o.n:
            raise ZeroDivisionError('division by zero')
        return Rat(_pmul(self.n, o.d), _pmul(self.d, o.n))

    def __eq__(self, o):
        return _pmul(self.n, o.d) == _pmul(o.n, self.d)

    def __ne__(self, o):
        return not self == o

    def number(self):
        """The value as a plain number, or None when a letter is left in it."""
        if any(m for m in self.d):
            top = {m: c for m, c in self.n.items()}
            # a letter may cancel: n = k * d for one number k
            if not self.n:
                return Fr(0)
            m0 = next(iter(self.d))
            if m0 not in top:
                return None
            k = top[m0] / self.d[m0]
            return k if _padd(self.n, self.d, -k) == {} else None
        if any(m for m in self.n):
            return None
        return self.n.get((), Fr(0)) / self.d[()]


ZERO, UNIT = Rat.num(0), Rat.num(1)


def from_out(o):
    """A value as tools/dump_formula.js writes it: two lists of [letters with powers, numerator, denominator]."""
    def poly(rows):
        p = {}
        for key, n, d in rows:
            mono = tuple(sorted((s[:s.index('^')], int(s[s.index('^') + 1:])) for s in key.split('*'))) if key else ()
            p[mono] = Fr(n, d)
        return p
    return Rat(poly(o['n']), poly(o['d']))


def solve_for(left, right, v):
    """What v equals in  left = right, when v comes in to the first power.  ValueError otherwise."""
    f = left - right
    a, b = {}, {}
    for mono, c in f.n.items():
        pw = dict(mono).get(v, 0)
        if pw == 0:
            b[mono] = -c
        elif pw == 1:
            a[tuple(x for x in mono if x[0] != v)] = c
        else:
            raise ValueError('the variable comes in to a power')
    if not a:
        raise ValueError('the variable is not in the formula')
    return Rat(b, a)


# =========================================================================================================
# 2. Readers.  A tree is one of
#      ('n', number)  ('l', letter)  ('w', tree, power)  ('g', tree) parentheses
#      ('p', [trees]) a product  ('f', top, bottom) a fraction  ('s', [(sign, tree), ...]) a sum
# =========================================================================================================
def uncolor(tex):
    """The formula without the colour around the part a move adds."""
    out, i = '', 0
    while True:
        j = tex.find('\\textcolor{', i)
        if j < 0:
            return out + tex[i:]
        out += tex[i:j]
        k = tex.index('}', j) + 1
        if tex[k:k + 1] != '{':
            raise ValueError('a colour without its text in %r' % tex)
        depth, m = 0, k
        while True:
            if m >= len(tex):
                raise ValueError('a brace is not closed in %r' % tex)
            if tex[m] == '{':
                depth += 1
            elif tex[m] == '}':
                depth -= 1
                if depth == 0:
                    break
            m += 1
        out += ' ' + uncolor(tex[k + 1:m]) + ' '
        i = m + 1


TEX_TOKEN = re.compile(r'\s*(\\dfrac|\\cdot|\\times|\\div|\\pi|\d+(?:\.\d+)?|[A-Za-z]|[-+=(){}^])')
ATOM_START = re.compile(r'^(\\dfrac|\\pi|\d|[A-Za-z]|\(|\{)')


def tex_tokens(tex):
    tex = uncolor(tex).replace('{}', ' ')
    out, pos = [], 0
    while pos < len(tex):
        m = TEX_TOKEN.match(tex, pos)
        if not m:
            if not tex[pos:].strip():
                break
            raise ValueError('cannot read %r at %r' % (tex, tex[pos:pos + 12]))
        out.append(m.group(1))
        pos = m.end()
    return out


class _TexReader(object):
    def __init__(self, tk, what):
        self.tk, self.p, self.what = tk, 0, what

    def peek(self):
        return self.tk[self.p] if self.p < len(self.tk) else None

    def take(self, want=None):
        t = self.peek()
        if t is None or (want is not None and t != want):
            raise ValueError('expected %s in %r' % (want or 'more', self.what))
        self.p += 1
        return t

    def expr(self):
        terms, sign = [], 1
        if self.peek() == '-':
            sign = -1
            self.take()
        elif self.peek() == '+':
            self.take()
        terms.append((sign, self.term()))
        while self.peek() in ('+', '-'):
            sign = -1 if self.take() == '-' else 1
            terms.append((sign, self.term()))
        if len(terms) == 1 and terms[0][0] == 1:
            return terms[0][1]
        return ('s', terms)

    def term(self):
        fs = [self.power()]
        while True:
            t = self.peek()
            if t in ('\\cdot', '\\times'):
                self.take()
                fs.append(self.power())
            elif t == '\\div':
                self.take()
                fs = [('f', fs[0] if len(fs) == 1 else ('p', fs), self.power())]
            elif t is not None and ATOM_START.match(t):
                fs.append(self.power())
            else:
                break
        return fs[0] if len(fs) == 1 else ('p', fs)

    def power(self):
        a = self.atom()
        if self.peek() == '^':
            self.take()
            if self.peek() == '{':
                self.take()
                n = self.take()
                self.take('}')
            else:
                n = self.take()
            if not n.isdigit():
                raise ValueError('a power that is not a whole number in %r' % self.what)
            a = ('w', a, int(n))
        return a

    def atom(self):
        t = self.take()
        if t[0].isdigit():
            return ('n', Fr(t))
        if t == '\\pi':
            return ('l', PI)
        if len(t) == 1 and t.isalpha():
            return ('l', t)
        if t == '(':
            e = self.expr()
            self.take(')')
            return ('g', e)
        if t == '\\dfrac':
            self.take('{')
            a = self.expr()
            self.take('}')
            self.take('{')
            b = self.expr()
            self.take('}')
            return ('f', a, b)
        if t == '{':
            e = self.expr()
            self.take('}')
            return e
        raise ValueError('cannot read %r at %r' % (self.what, t))


def read_tex(tex):
    """A tree, or ('eq', left, right) for a formula with an equals sign."""
    tk = tex_tokens(tex)
    if tk.count('=') > 1:
        raise ValueError('two equals signs in %r' % tex)
    sides = []
    for part in ([tk[:tk.index('=')], tk[tk.index('=') + 1:]] if '=' in tk else [tk]):
        r = _TexReader(part, tex)
        e = r.expr()
        if r.p != len(part):
            raise ValueError('cannot read %r past %r' % (tex, ' '.join(part[:r.p])))
        sides.append(e)
    return ('eq', sides[0], sides[1]) if len(sides) == 2 else sides[0]


def val(t, env=None):
    k = t[0]
    if k == 'n':
        return Rat.num(t[1])
    if k == 'l':
        return env[t[1]] if env and t[1] in env else Rat.let(t[1])
    if k == 'g':
        return val(t[1], env)
    if k == 'w':
        b, out = val(t[1], env), UNIT
        for _ in range(t[2]):
            out = out * b
        return out
    if k == 'p':
        out = UNIT
        for x in t[1]:
            out = out * val(x, env)
        return out
    if k == 'f':
        return val(t[1], env) / val(t[2], env)
    if k == 's':
        out = ZERO
        for sg, x in t[1]:
            out = out + val(x, env) if sg > 0 else out - val(x, env)
        return out
    raise ValueError('not an expression')


def letters_in(t, acc=None):
    """Every letter of a tree, once for each time it is written."""
    acc = [] if acc is None else acc
    k = t[0]
    if k == 'l':
        acc.append(t[1])
    elif k in ('g', 'w'):
        letters_in(t[1], acc)
    elif k == 'p':
        for x in t[1]:
            letters_in(x, acc)
    elif k in ('f', 'eq'):
        letters_in(t[1], acc)
        letters_in(t[2], acc)
    elif k == 's':
        for _, x in t[1]:
            letters_in(x, acc)
    return acc


def read_src(src):
    """A problem in the builder's notation: (left value, right value, letter).  A slash starts the denominator of
    its term, and the denominator runs to the end of the term: nRT/V, (a + b)/2, kP/d^2."""
    body, semi, v = src.partition(';')
    v = v.strip()
    if not semi or not re.match(r'^[A-Za-z' + PI + r']$', v) or body.count('=') != 1:
        raise ValueError('a problem is a formula, a semicolon and the letter to solve for: %r' % src)

    def side(text):
        tk = re.findall(r'\d+|[A-Za-z' + PI + r']|[-+()/^]', text)
        if ''.join(tk) != re.sub(r'\s+', '', text):
            raise ValueError('cannot read %r' % text)
        p = [0]

        def peek():
            return tk[p[0]] if p[0] < len(tk) else None

        def items():
            out, found = UNIT, False
            while True:
                x = peek()
                if x is None:
                    break
                if x.isdigit():
                    p[0] += 1
                    out = out * Rat.num(int(x))
                elif x.isalpha():
                    p[0] += 1
                    pw = 1
                    if peek() == '^':
                        p[0] += 1
                        pw = int(tk[p[0]])
                        p[0] += 1
                    out = out * Rat.let(x, pw)
                elif x == '(':
                    p[0] += 1
                    inner = total()
                    if peek() != ')':
                        raise ValueError('a parenthesis is not closed in %r' % text)
                    p[0] += 1
                    out = out * inner
                else:
                    break
                found = True
            if not found:
                raise ValueError('a term is missing in %r' % text)
            return out

        def term():
            sign = 1
            if peek() == '-':
                sign = -1
                p[0] += 1
            a = items()
            if peek() == '/':
                p[0] += 1
                a = a / items()
            return a if sign > 0 else -a

        def total():
            a = term()
            while peek() in ('+', '-'):
                op = tk[p[0]]
                p[0] += 1
                b = term()
                a = a + b if op == '+' else a - b
            return a
        out = total()
        if p[0] != len(tk):
            raise ValueError('cannot read %r' % text)
        return out
    left, right = body.split('=')
    return side(left), side(right), v


def plain(t, star=False, sp=' ', rev=False):
    """A tree the way a student types it: / for a fraction, parentheses around a top or a bottom of several parts."""
    k = t[0]

    def rec(x):
        return plain(x, star, sp, rev)
    if k == 'n':
        return str(t[1].numerator) if t[1].denominator == 1 else '%d/%d' % (t[1].numerator, t[1].denominator)
    if k == 'l':
        return 'pi' if t[1] == PI else t[1]
    if k == 'w':
        return rec(t[1]) + '^' + str(t[2])
    if k == 'g':
        return '(' + rec(t[1]) + ')'
    if k == 's':
        out = ''
        for i, (sg, x) in enumerate(list(reversed(t[1])) if rev else t[1]):
            out += (('-' if sg < 0 else '') if i == 0 else sp + ('-' if sg < 0 else '+') + sp) + rec(x)
        return out
    if k == 'p':
        parts = ['(' + rec(x) + ')' if x[0] in ('f', 's') else rec(x) for x in t[1]]
        return ('*' if star else '').join(parts)
    if k == 'f':
        a, b = rec(t[1]), rec(t[2])
        if t[1][0] == 's':
            a = '(' + a + ')'
        if t[2][0] in ('s', 'p', 'f'):
            b = '(' + b + ')'
        return a + '/' + b
    raise ValueError('not an expression')


def poly_text(p):
    if not p:
        return '0'
    out = ''
    for mono, c in sorted(p.items()):
        body = '*'.join(('pi' if l == PI else l) + ('^%d' % pw if pw != 1 else '') for l, pw in mono)
        a = abs(c)
        coef = str(a.numerator) if a.denominator == 1 else '(%d/%d)' % (a.numerator, a.denominator)
        piece = body if (a == 1 and body) else coef + ('*' + body if body else '')
        out += (('-' if c < 0 else '') if not out else (' - ' if c < 0 else ' + ')) + piece
    return out


def rat_text(r):
    """A value typed out in full, for an entry that has no printed form."""
    if r.d == ONE:
        return poly_text(r.n)
    return '(%s)/(%s)' % (poly_text(r.n), poly_text(r.d))


# =========================================================================================================
# 3. The second model: the order of the moves, and what each named mistake does.
#    A side is a list of terms.  A term is  s * n/d * top / bot : a sign, two whole numbers and two lists of
#    factors.  A factor is ('l', letter, power) or ('g', terms), a sum in parentheses.  nb: the bottom is negative.
# =========================================================================================================
class Clash(Exception):
    """A move would write a letter on the top and on the bottom of one fraction: the page does not offer that line."""


def mk(s=1, n=1, d=1, top=None, bot=None, nb=False):
    return {'s': s, 'n': n, 'd': d, 'top': list(top or []), 'bot': list(bot or []), 'nb': nb}


def cp(x):
    if isinstance(x, dict):
        return {'s': x['s'], 'n': x['n'], 'd': x['d'], 'top': [cp(f) for f in x['top']], 'bot': [cp(f) for f in x['bot']], 'nb': x['nb']}
    if isinstance(x, list):
        return [cp(y) for y in x]
    return ('g', cp(x[1])) if x[0] == 'g' else x


def to_terms(tree):
    if tree[0] == 's':
        return [to_term(sg, nd) for sg, nd in tree[1]]
    return [to_term(1, tree)]


def to_term(sign, node):
    t = mk(sign)

    def put(nd, where):
        k = nd[0]
        if k == 'n':
            if nd[1].denominator != 1:
                raise ValueError('a decimal in a formula')
            t['n' if where == 'top' else 'd'] *= int(nd[1])
        elif k == 'l':
            t[where].append(('l', nd[1], 1))
        elif k == 'w':
            if nd[1][0] != 'l':
                raise ValueError('a power of something other than a letter')
            t[where].append(('l', nd[1][1], nd[2]))
        elif k == 'p':
            for x in nd[1]:
                put(x, where)
        elif k == 'g':
            put(nd[1], where) if nd[1][0] != 's' else t[where].append(('g', to_terms(nd[1])))
        elif k == 's':
            if len(nd[1]) == 1:                      # one term with a negative sign: the sign of the top or of the bottom
                if where == 'bot':
                    t['nb'] = not t['nb']
                else:
                    t['s'] = -t['s']
                put(nd[1][0][1], where)
            else:
                t[where].append(('g', to_terms(nd)))
        elif k == 'f':
            if where == 'bot':
                raise ValueError('a fraction inside a fraction')
            put(nd[1], 'top')
            put(nd[2], 'bot')
        else:
            raise ValueError('not a term')
    put(node, 'top')
    return t


def fac_val(f):
    return Rat.let(f[1], f[2]) if f[0] == 'l' else side_val(f[1])


def term_val(t):
    out = Rat.num(Fr(t['s'] * t['n'], t['d'] * (-1 if t['nb'] else 1)))
    for f in t['top']:
        out = out * fac_val(f)
    for f in t['bot']:
        out = out / fac_val(f)
    return out


def side_val(sd):
    out = ZERO
    for t in sd:
        out = out + term_val(t)
    return out


def count_v(x, v):
    if isinstance(x, dict):
        return count_v(x['top'], v) + count_v(x['bot'], v)
    if isinstance(x, list):
        return sum(count_v(y, v) for y in x)
    return count_v(x[1], v) if x[0] == 'g' else int(x[1] == v)


def is_alone(sd, v):
    t = sd[0]
    return len(sd) == 1 and t['s'] == 1 and t['n'] == 1 and t['d'] == 1 and not t['bot'] and not t['nb'] and t['top'] == [('l', v, 1)]


def unwrap(sd):
    t = sd[0]
    if len(sd) == 1 and t['s'] == 1 and t['n'] == 1 and t['d'] == 1 and not t['bot'] and len(t['top']) == 1 and t['top'][0][0] == 'g':
        return unwrap(t['top'][0][1])
    return sd


def join(a, b):
    out = cp(a)
    for f in b:
        hit = None if f[0] == 'g' else next((i for i, x in enumerate(out) if x[0] == 'l' and x[1] == f[1]), None)
        if hit is None:
            out.append(cp(f))
        else:
            out[hit] = ('l', f[1], out[hit][2] + f[2])
    return out


def lower(t):
    g = gcd(t['n'], t['d'])
    if g > 1:
        t['n'] //= g
        t['d'] //= g
    if any(f[0] == 'l' and any(x[0] == 'l' and x[1] == f[1] for x in t['bot']) for f in t['top']):
        raise Clash()
    return t


def is_zero(sd):
    return len(sd) == 1 and sd[0]['n'] == 0


def add_term(O, K, sign):
    k = cp(K)
    k['s'] = sign
    return [k] if is_zero(O) else cp(O) + [k]


def mul_by(O, n, facs):
    if len(O) == 1:
        t = cp(O[0])
        t['n'] *= n
        t['top'] = cp(facs) + t['top'] if any(f[0] == 'g' for f in facs) else join(t['top'], facs)
        return [lower(t)]
    return [mk(1, n, 1, cp(facs) + [('g', cp(O))])]


def div_by(O, s, n, facs):
    if len(O) == 1:
        t = cp(O[0])
        t['d'] *= n
        t['bot'] = join(t['bot'], facs) if t['bot'] else cp(facs)
        t['s'] *= s
        return [lower(t)]
    return [mk(1, 1, n, [('g', cp(O))], cp(facs), nb=s < 0)]


def one_term_only(O, j, pl):
    out = cp(O)
    out[j] = (div_by([out[j]], 1, pl['n'], pl['facs']) if pl['type'] == 'div' else mul_by([out[j]], pl['n'], pl['facs']))[0]
    return out


def opposite(O):
    out = cp(O)
    for t in out:
        t['s'] = -t['s']
    if len(out) > 1 and out[0]['s'] < 0:
        for i in range(1, len(out)):
            if out[i]['s'] > 0:
                out.insert(0, out.pop(i))
                break
    return out


def upside_down(O, pl):
    if len(O) == 1:
        o = O[0]
        return [lower(mk(pl['s'] * o['s'], pl['n'] * o['d'], o['n'], join(pl['facs'], o['bot']), cp(o['top'])))]
    return [mk(pl['s'], pl['n'], 1, cp(pl['facs']), [('g', cp(O))])]


def plan(X, O, v):
    """The next move, read off the side that holds the variable: what was done to the variable last is undone first."""
    if len(O) == 1 and O[0]['nb']:
        return {'type': 'tidy'}
    if is_alone(X, v):
        return None
    if len(X) > 1:
        i = next(j for j, t in enumerate(X) if not count_v(t, v))
        return {'type': 'sub' if X[i]['s'] > 0 else 'add', 'K': X[i], 'at': i}
    t = X[0]
    if t['d'] != 1 or t['bot']:
        return {'type': 'mul', 'n': t['d'], 'facs': t['bot'], 'inBot': bool(count_v(t['bot'], v))}
    i = next(j for j, f in enumerate(t['top']) if count_v([f], v))
    rest = [f for j, f in enumerate(t['top']) if j != i]
    if t['s'] < 0 and t['n'] == 1 and not rest:
        return {'type': 'neg', 'f': t['top'][i]}
    return {'type': 'div', 's': t['s'], 'n': t['n'], 'facs': rest, 'f': t['top'][i]}


def after(X, pl):
    if pl['type'] in ('sub', 'add'):
        return unwrap([cp(t) for j, t in enumerate(X) if j != pl['at']])
    if pl['type'] == 'mul':
        t = cp(X[0])
        t['d'], t['bot'] = 1, []
        return unwrap([t])
    return unwrap([mk(1, 1, 1, [cp(pl['f'])])])


def put_back(pl, X3):
    """The side with the variable when a later move was done first: the move that was skipped is still to do."""
    if pl['type'] in ('sub', 'add'):
        out = cp(X3)
        out.insert(0 if pl['at'] == 0 else len(out), cp(pl['K']))
        return out
    one = len(X3) == 1 and X3[0]['d'] == 1 and not X3[0]['bot']
    if pl['type'] == 'mul':
        if one:
            t = cp(X3[0])
            t['d'], t['bot'] = pl['n'], cp(pl['facs'])
            return [t]
        return [mk(1, 1, pl['n'], [('g', cp(X3))], cp(pl['facs']))]
    if one and X3[0]['s'] > 0:
        t = cp(X3[0])
        t['n'] *= pl['n']
        t['s'] = pl['s']
        t['top'] = cp(pl['facs']) + t['top']
        return [t]
    return [mk(pl['s'], pl['n'], 1, cp(pl['facs']) + [('g', cp(X3))])]


def adds(pl):
    return pl['type'] in ('sub', 'add')


def scales(pl):
    return pl['type'] == 'div' or (pl['type'] == 'mul' and not pl['inBot'])


def operand(pl):
    """What the move works with, as a value: the K of "Subtract K from both sides"."""
    if adds(pl):
        return term_val(dict(pl['K'], s=1))
    if pl['type'] in ('mul', 'div'):
        return term_val(mk(pl.get('s', 1), pl['n'], 1, pl['facs']))
    return None


class Twin(object):
    """A formula solved for v the way the lesson says, with one named mistake when inj = (key, place) is given."""
    def __init__(self, L, R, v, inj=None):
        self.v, self.inj = v, inj
        if count_v(L, v) + count_v(R, v) != 1:
            raise ValueError('the variable has to appear once')
        self.vs0 = 'L' if count_v(L, v) else 'R'
        self.steps, self.sites, self.injected = [], {}, None
        self._run(cp(L if self.vs0 == 'L' else R), cp(R if self.vs0 == 'L' else L))

    def _here(self, key, variant=None):
        lst = self.sites.setdefault(key, [])
        lst.append((len(self.steps), variant))
        if self.inj is None or self.injected is not None or self.inj[0] != key:
            return False
        return self.inj[1] == len(lst) - 1

    def _run(self, X, O):
        v, vs, here = self.v, self.vs0, self._here

        def push(pl, x2, o2, **more):
            st = {'type': pl['type'], 'K': operand(pl), 'before': side_val(O), 'two': len(X) == 2, 'x': x2, 'o': o2,
                  'L': side_val(x2 if vs == 'L' else o2), 'R': side_val(o2 if vs == 'L' else x2), 'vs': vs,
                  'neg_term': pl['type'] == 'sub' and len(X) == 2 and X[1 - pl['at']]['s'] < 0}
            st.update(more)
            self.steps.append(st)

        def do(pl, side):
            if pl['type'] in ('sub', 'add'):
                return add_term(side, pl['K'], -1 if pl['type'] == 'sub' else 1)
            return mul_by(side, pl['n'], pl['facs']) if pl['type'] == 'mul' else div_by(side, pl['s'], pl['n'], pl['facs'])
        for _ in range(12):
            pl = plan(X, O, v)
            if pl is None:
                break
            if pl['type'] == 'tidy':
                t = cp(O[0])
                g = t['top'][0][1]
                if len(g) > 1 and here('negDist'):
                    g[0]['s'] = -g[0]['s']
                    self.injected = len(self.steps)
                else:
                    t['top'][0] = ('g', opposite(g))
                t['nb'] = False
                push(pl, X, [t])
                O = [t]
                continue
            x2 = after(X, pl)
            if adds(pl) or scales(pl):
                hit = here('order')
                try:
                    pl2 = plan(x2, O, v)
                except (StopIteration, Clash):
                    pl2 = None
                if not (pl2 and ((adds(pl) and scales(pl2)) or (scales(pl) and adds(pl2)))):
                    self.sites['order'].pop()                # the place counts only when the next move is of the other kind
                elif hit:
                    x3 = after(x2, pl2)
                    o2 = do(pl2, O)
                    self.injected = len(self.steps)
                    xb = put_back(pl, x3)
                    push(pl2, xb, o2, wrong_order=True)
                    X, O = xb, o2
                    continue
            wrong, ty = None, pl['type']
            if adds(pl):
                K = pl['K']
                if here('sameOp'):
                    wrong = add_term(O, K, K['s'])
                elif here('oneSide'):
                    wrong = cp(O)
                elif K['d'] == 1 and not K['bot'] and not any(f[0] == 'g' for f in K['top']) and here('otherKind'):
                    wrong = div_by(O, 1, K['n'], K['top'])
                o2 = wrong if wrong is not None else do(pl, O)
            elif ty == 'mul':
                if here('mulDiv'):
                    wrong = div_by(O, 1, pl['n'], pl['facs'])
                elif here('oneSide'):
                    wrong = cp(O)
                elif len(O) > 1 and not pl['inBot'] and here('order', 'first'):
                    wrong = one_term_only(O, 0, pl)
                elif len(O) > 1 and not pl['inBot'] and here('order', 'last'):
                    wrong = one_term_only(O, len(O) - 1, pl)
                o2 = wrong if wrong is not None else do(pl, O)
            elif ty == 'div':
                if here('mulDiv', 'times'):
                    wrong = mul_by(O, pl['n'], pl['facs'])
                    for t in wrong:
                        t['s'] *= pl['s']
                elif here('mulDiv', 'flip'):
                    wrong = upside_down(O, pl)
                elif pl['s'] < 0 and here('negLost'):
                    wrong = div_by(O, 1, pl['n'], pl['facs'])
                elif pl['s'] > 0 and not any(f[0] == 'g' for f in pl['facs']) and here('otherKind'):
                    wrong = add_term(O, mk(1, pl['n'], 1, pl['facs']), -1)
                elif len(O) > 1 and pl['s'] > 0 and here('order', 'first'):
                    wrong = one_term_only(O, 0, pl)
                elif len(O) > 1 and pl['s'] > 0 and here('order', 'last'):
                    wrong = one_term_only(O, len(O) - 1, pl)
                o2 = wrong if wrong is not None else do(pl, O)
            else:
                if here('negLost'):
                    wrong = cp(O)
                elif len(O) > 1 and here('negDist'):
                    wrong = cp(O)
                    wrong[0]['s'] = -wrong[0]['s']
                o2 = wrong if wrong is not None else opposite(O)
            if wrong is not None:
                self.injected = len(self.steps)
            push(pl, x2, o2)
            if ty == 'mul' and pl['inBot']:                  # the variable was in the denominator: it is on the other side now
                X, O, vs = o2, x2, ('R' if vs == 'L' else 'L')
            else:
                X, O = x2, o2
        else:
            raise ValueError('the formula takes too many moves')
        if vs == 'R':
            self.steps.append({'type': 'flip', 'K': None, 'L': side_val(X), 'R': side_val(O), 'vs': 'L', 'x': X, 'o': O, 'before': side_val(O), 'neg_term': False})
        self.answer = side_val(O)
        self.answer_terms = O
        self.types = [s['type'] for s in self.steps]


def twin_mistakes(L, R, v, base=None):
    """[(key, place, value, twin)] in the order the page tries them; a value already in the list is not listed again."""
    base = base or Twin(L, R, v)
    out = []
    for key in KEYS:
        for at in range(8):
            try:
                tw = Twin(L, R, v, (key, at))
            except (Clash, StopIteration, ValueError):       # the mistake leaves no formula to go on with: the page skips the place too
                if at >= len(base.sites.get(key, [])):
                    break
                continue
            if tw.injected is None:
                break
            if tw.answer == base.answer or any(tw.answer == o[2] for o in out):
                continue
            out.append((key, at, tw.answer, tw))
    return out


# =========================================================================================================
# 4. One problem as the page shows it
# =========================================================================================================
def nested_fraction(t, inside=False):
    k = t[0]
    if k == 'f':
        return inside or nested_fraction(t[1], True) or nested_fraction(t[2], True)
    if k in ('g', 'w'):
        return nested_fraction(t[1], inside)
    if k == 'p':
        return any(nested_fraction(x, inside) for x in t[1])
    if k == 's':
        return any(nested_fraction(x, inside) for _, x in t[1])
    return False


def negative_bottom(t):
    k = t[0]
    if k == 'f':
        return (t[2][0] == 's' and len(t[2][1]) == 1) or negative_bottom(t[1]) or negative_bottom(t[2])
    if k in ('g', 'w'):
        return negative_bottom(t[1])
    if k == 'p':
        return any(negative_bottom(x) for x in t[1])
    if k == 's':
        return any(negative_bottom(x) for _, x in t[1])
    return False


def style(t, what):
    """Things a printed side should not show."""
    bad = []

    def walk(x):
        k = x[0]
        if k == 'p':
            if x[1][0] == ('n', Fr(1)):
                bad.append('%s: a 1 is written in front of a product' % what)
            if sum(1 for y in x[1] if y[0] == 'n') > 1:
                bad.append('%s: two numbers are written side by side' % what)
            for y in x[1]:
                walk(y)
        elif k == 'f':
            if x[2] == ('n', Fr(1)):
                bad.append('%s: a denominator of 1' % what)
            tt, bb = to_term(1, x[1]) if x[1][0] != 's' or len(x[1][1]) == 1 else None, to_term(1, x[2]) if x[2][0] != 's' or len(x[2][1]) == 1 else None
            if tt and bb:
                if gcd(tt['n'], bb['n']) > 1:
                    bad.append('%s: the fraction is not in lowest terms' % what)
                if {f[1] for f in tt['top'] if f[0] == 'l'} & {f[1] for f in bb['top'] if f[0] == 'l'}:
                    bad.append('%s: a letter is on the top and on the bottom of one fraction' % what)
            walk(x[1])
            walk(x[2])
        elif k in ('g', 'w'):
            if k == 'g' and x[1][0] != 's':
                bad.append('%s: parentheses around one term' % what)
            walk(x[1])
        elif k == 's':
            if sum(1 for _, y in x[1] if y[0] == 'n') > 1:
                bad.append('%s: two plain numbers are left in one sum' % what)
            if any(y == ('n', Fr(0)) for _, y in x[1]):
                bad.append('%s: a zero is written as a term' % what)
            for _, y in x[1]:
                walk(y)
    walk(t)
    if nested_fraction(t):
        bad.append('%s: a fraction inside a fraction' % what)
    return bad


def move_of(step):
    for name, pat in MOVES:
        m = re.match(pat, step['plain'])
        if m:
            return name, (m.group(1) if m.groups() else None)
    return None, None


def follows(kind, k, prev, cur, v):
    """Is the line cur = (L, R) the line prev with the move done to both sides?  All four are values."""
    if kind == 'sub':
        return cur[0] == prev[0] - k and cur[1] == prev[1] - k
    if kind == 'add':
        return cur[0] == prev[0] + k and cur[1] == prev[1] + k
    if kind == 'mul':
        return cur[0] == prev[0] * k and cur[1] == prev[1] * k
    if kind == 'div':
        return cur[0] == prev[0] / k and cur[1] == prev[1] / k
    if kind == 'neg':
        return cur[0] == -prev[0] and cur[1] == -prev[1]
    if kind == 'tidy':
        return cur[0] == prev[0] and cur[1] == prev[1]
    if kind == 'flip':
        return cur[0] == prev[1] and cur[1] == prev[0]
    return False


def check_chain(p, steps, start, v, wrong_line=None):
    """Every line against its label, with exact arithmetic and no model.  Returns (problems, rows of trees, rows of values)."""
    bad = []
    try:
        rows = [(read_tex(start['L']['tex']), read_tex(start['R']['tex']))] + [(read_tex(s['res']['L']['tex']), read_tex(s['res']['R']['tex'])) for s in steps]
        vals = [(val(a), val(b)) for a, b in rows]
    except (ValueError, ZeroDivisionError) as e:
        return ['a line cannot be read: %s' % e], None, None
    if len(steps) > MOST_MOVES:
        bad.append('the solution has %d lines; %d at most' % (len(steps), MOST_MOVES))
    for i, st in enumerate(steps):
        kind, ktex = move_of(st)
        where = 'line %d' % (i + 1)
        if kind != st['type']:
            bad.append('%s: the label "%s" does not name the move "%s"' % (where, st['plain'], st['type']))
            continue
        if st['move'] != st['plain'] + NOTE.get(kind, ''):
            bad.append('%s: the label reads "%s"' % (where, st['move']))
        try:
            k = val(read_tex(ktex)) if kind in ('sub', 'add', 'mul', 'div') else None
        except (ValueError, ZeroDivisionError) as e:
            bad.append('%s: the label cannot be read: %s' % (where, e))
            continue
        if kind in ('sub', 'add', 'mul', 'div'):
            if st['opnd'] != ktex:
                bad.append('%s: the move works with $%s$, and its label names $%s$' % (where, st['opnd'], ktex))
            if kind in ('sub', 'add', 'mul') and re.match(r'^\s*-', ktex):
                bad.append('%s: the label names a negative amount, $%s$' % (where, ktex))
            if k == ZERO or (kind in ('mul', 'div') and k == UNIT):
                bad.append('%s: the move does nothing' % where)
        elif st['opnd'] is not None:
            bad.append('%s: a move without a term names $%s$' % (where, st['opnd']))
        if kind == 'flip' and (ktex != v or rows[i + 1][0] != ('l', v)):
            bad.append('%s: the last line should have $%s$ alone on the left' % (where, v))
        if kind == 'tidy' and not (negative_bottom(rows[i][0]) or negative_bottom(rows[i][1])):
            bad.append('%s: there is no negative denominator to rewrite' % where)
        ok = follows(kind, k, vals[i], vals[i + 1], v)
        if i == wrong_line:
            if ok:
                bad.append('%s is marked as the mistake, and it follows from the line above it' % where)
        elif not ok:
            bad.append('%s does not follow from the line above it by "%s"' % (where, st['plain']))
        goal = GOAL['subPos'] if kind == 'sub' and st['goal'] == GOAL['subPos'] else GOAL.get(kind)
        if st['goal'] != goal or st['fade'] != st['goal']:
            bad.append('%s: the short label reads "%s"' % (where, st['goal']))
        for sd in (0, 1):
            for b in style(rows[i + 1][sd], where):
                bad.append(b)
        if (negative_bottom(rows[i + 1][0]) or negative_bottom(rows[i + 1][1])) and not (i + 1 < len(steps) and steps[i + 1]['type'] == 'tidy'):
            bad.append('%s: a negative denominator is left as it is' % where)
        # the line of work above the result shows the move in colour on both sides
        if i != wrong_line and wrong_line is None or (wrong_line is not None and i != wrong_line and st['work'] is not None):
            if kind in ('tidy', 'flip'):
                if st['work'] is not None:
                    bad.append('%s: a line that only rewrites has no line of work' % where)
            elif st['work'] is None:
                bad.append('%s: the line of work is missing' % where)
            else:
                for sd, name in ((0, 'L'), (1, 'R')):
                    prev_tex = (start if i == 0 else steps[i - 1]['res'])[name]['tex']
                    shown = st['work'][name]['tex']
                    hl = re.findall(r'\\textcolor\{(#[0-9A-Fa-f]{6})\}', shown)
                    col = hl[0] if hl else '#'
                    single = rows[i][sd][0] != 's'
                    want = {'sub': '%s \\textcolor{%s}{{} - %s}' % (prev_tex, col, ktex), 'add': '%s \\textcolor{%s}{{} + %s}' % (prev_tex, col, ktex),
                            'div': '\\dfrac{%s}{\\textcolor{%s}{%s}}' % (prev_tex, col, ktex),
                            'mul': ('\\textcolor{%s}{%s} \\cdot %s' if single else '\\textcolor{%s}{%s}(%s)') % (col, ktex, prev_tex),
                            'neg': '\\textcolor{%s}{-1}(%s)' % (col, prev_tex)}[kind]
                    if vals[i][sd] == ZERO and kind in ('sub', 'add'):
                        want = want[len(prev_tex) + 1:]
                    if shown != want or len(set(hl)) != 1:
                        bad.append('%s: the line of work shows $%s$; expected $%s$' % (where, shown, want))
                    else:
                        try:
                            if val(read_tex(shown)) != vals[i + 1][sd]:
                                bad.append('%s: the line of work and the result under it differ in value' % where)
                        except (ValueError, ZeroDivisionError) as e:
                            bad.append('%s: the line of work cannot be read: %s' % (where, e))
    return bad, rows, vals


def sym_tree(t, syms):
    import sympy
    k = t[0]
    if k == 'n':
        return sympy.Rational(t[1].numerator, t[1].denominator)
    if k == 'l':
        return syms.setdefault(t[1], sympy.Symbol('L_' + ('pi' if t[1] == PI else t[1]), positive=False))
    if k == 'g':
        return sym_tree(t[1], syms)
    if k == 'w':
        return sym_tree(t[1], syms) ** t[2]
    if k == 'p':
        out = sympy.Integer(1)
        for x in t[1]:
            out = out * sym_tree(x, syms)
        return out
    if k == 'f':
        return sym_tree(t[1], syms) / sym_tree(t[2], syms)
    out = sympy.Integer(0)
    for sg, x in t[1]:
        out = out + sg * sym_tree(x, syms)
    return out


def sympy_agrees(stem, v, ans_tree):
    import sympy
    syms = {}
    eq = sympy.Eq(sym_tree(stem[1], syms), sym_tree(stem[2], syms))
    sol = sympy.solve(eq, syms[v])
    return len(sol) == 1 and sympy.simplify(sol[0] - sym_tree(ans_tree, syms)) == 0


# Words that tie a what-to-check line to its mistake: a line moved to another mistake no longer has them.
CHECK_WORDS = {
    'sameOp': ['added is removed by subtracting', 'subtracted is removed by adding'],
    'oneSide': ['both sides', 'left side', 'right side'],
    'mulDiv': ['multiplies the variable is removed by dividing', 'divides it is removed by multiplying'],
    'order': ['order', 'whole side'],
    'negLost': ['sign in front of the variable'],
    'negDist': ['Each term', 'changes its sign'],
    'otherKind': ['how the term is attached', 'undo each other'],
    'notAlone': ['alone on one side'],
    'unclassified': ['one line at a time'],
}


def minus_first(t):
    """Does a sum in this tree start with a negative term although it has a positive one?"""
    k = t[0]
    if k == 's':
        signs = [sg for sg, _ in t[1]]
        return (signs[0] < 0 and any(sg > 0 for sg in signs)) or any(minus_first(x) for _, x in t[1])
    if k == 'f':
        return minus_first(t[1]) or minus_first(t[2])
    if k == 'p':
        return any(minus_first(x) for x in t[1])
    if k in ('g', 'w'):
        return minus_first(t[1])
    return False


def skill_of(p, facts):
    """The skill a problem practices: one move, several moves with the variable in a fraction, several moves without."""
    moves = [s['type'] for s in p['steps'] if s['type'] != 'flip']
    stem = facts['stem']
    side = stem[1] if facts['vs'] == 'L' else stem[2]
    terms = [x for _, x in side[1]] if side[0] == 's' else [side]
    held = [x for x in terms if p['v'] in letters_in(x)][0]
    in_fraction = held[0] == 'f' or (held[0] == 'p' and any(y[0] == 'f' for y in held[1]))
    return 'one' if len(moves) == 1 else 'frac' if in_fraction else 'several'       # one move is Skill 1, also when it undoes a division


def check_problem(pid, p, use_sympy, cache=None):
    """Everything the page says about one problem.  Returns (problems, facts for the later checks)."""
    bad, v = [], p['v']
    try:
        sl, sr, sv = read_src(p['src'])
        stem = read_tex(p['stem'])
        if stem[0] != 'eq':
            raise ValueError('the problem is not a formula')
        tl, tr = val(stem[1]), val(stem[2])
    except (ValueError, ZeroDivisionError, IndexError) as e:
        return ['cannot be read: %s' % e], None
    if sv != v or sl != tl or sr != tr:
        bad.append('the page prints $%s$ for %s' % (p['stem'], p['src']))
    names = letters_in(stem)
    if names.count(v) != 1:
        bad.append('the variable $%s$ appears %d times' % (v, names.count(v)))
        return bad, None
    if sorted(set(names)) != sorted(p['letters']):
        bad.append('the letters of the formula are listed as %s' % p['letters'])
    if PI in names and ({'p', 'i', 'P', 'I'} & set(names)):
        bad.append('pi and the letter p or i in one formula: a typed "pi" could be read two ways')
    if len({l.lower() for l in set(names)}) != len(set(names)) and False:
        pass
    for sd, name in ((stem[1], 'the left side'), (stem[2], 'the right side')):
        bad += style(sd, name)
    if p['start']['L']['tex'] + ' = ' + p['start']['R']['tex'] != p['stem']:
        bad.append('the first line is not the formula')
    vs = 'L' if v in letters_in(stem[1]) else 'R'
    if p['vs'] != vs:
        bad.append('the side of the variable is given as %s' % p['vs'])

    # ---- each line against its label
    more, rows, vals = check_chain(p, p['steps'], p['start'], v)
    bad += more
    if rows is None:
        return bad, None
    # ---- how a line is written: after a move that changes the sign of each term, a sum that has a positive term starts
    # with one (R - P, not -P + R).  A line that only loses a term keeps the order of the terms that are left.
    for i, st in enumerate(p['steps']):
        if st['type'] in ('neg', 'tidy') and (minus_first(rows[i + 1][0]) or minus_first(rows[i + 1][1])):
            bad.append('line %d starts a sum with a negative term, and a positive term of that sum could stand first' % (i + 1))

    # ---- the answer: this file's own solution, the page's value, the last line, and sympy
    try:
        truth = solve_for(tl, tr, v)
        ans_tree = read_tex(p['answer']['tex'])
        ans = val(ans_tree)
    except (ValueError, ZeroDivisionError) as e:
        return bad + ['the answer cannot be worked out: %s' % e], None
    if ans != truth:
        bad.append('the answer $%s$ does not solve the formula' % p['answer']['tex'])
    if from_out(p['answer']['value']) != ans:
        bad.append('the answer the page grades against is not the answer it prints')
    if v in letters_in(ans_tree):
        bad.append('the answer still holds the variable')
    if set(letters_in(ans_tree)) != set(names) - {v}:
        bad.append('the answer does not use the letters of the formula (%s)' % sorted(set(letters_in(ans_tree))))
    last = p['steps'][-1]['res'] if p['steps'] else p['start']
    if last['L']['tex'] != v or last['R']['tex'] != p['answer']['tex'] or p['answerTex'] != v + ' = ' + p['answer']['tex']:
        bad.append('the last line should read $%s = %s$' % (v, p['answer']['tex']))
    if val(stem[1], {v: ans}) != val(stem[2], {v: ans}):
        bad.append('the answer put back into the formula does not give an identity')
    bad += style(ans_tree, 'the answer')
    if use_sympy:
        try:
            if not sympy_agrees(stem, v, ans_tree):
                bad.append('sympy solves the formula differently from $%s$' % p['answerTex'])
        except Exception as e:                                # noqa: any failure of the third opinion is reported
            bad.append('sympy could not solve the formula: %s' % str(e)[:80])

    # ---- the second model: the order of the moves
    try:
        L0, R0 = to_terms(stem[1]), to_terms(stem[2])
        tw = Twin(L0, R0, v)
        mine = twin_mistakes(L0, R0, v, tw)
    except (ValueError, StopIteration, Clash, ZeroDivisionError) as e:
        return bad + ['the second model cannot solve it: %s' % (e or type(e).__name__)], None
    types = [s['type'] for s in p['steps']]
    if tw.types != types:
        bad.append('the moves are %s; the second model has %s' % (types, tw.types))
    else:
        for i, (st, mt) in enumerate(zip(p['steps'], tw.steps)):
            if vals[i + 1][0] != mt['L'] or vals[i + 1][1] != mt['R']:
                bad.append('line %d differs from the second model' % (i + 1))
            if (st['goal'] == GOAL['subPos']) != mt['neg_term']:
                bad.append('line %d: the short label "%s" does not fit the line' % (i + 1, st['goal']))
    if tw.answer != ans:
        bad.append('the second model reaches another answer')
    if p['shape'] != '>'.join(types) + '|' + ('left' if vs == 'L' else 'right'):
        bad.append('the shape is given as %s' % p['shape'])
    if p['injectedAt'] is not None:
        bad.append('the solution is marked as holding a mistake')

    # ---- the named mistakes
    theirs = p['mistakes']
    if [(m['key'], m['at']) for m in theirs] != [(k, at) for k, at, _, _ in mine]:
        bad.append('the named mistakes are %s; the second model has %s' % ([(m['key'], m['at']) for m in theirs], [(k, at) for k, at, _, _ in mine]))
    else:
        for m, (key, at, value, mt) in zip(theirs, mine):
            try:
                shown = val(read_tex(m['tex']))
            except (ValueError, ZeroDivisionError) as e:
                bad.append('the answer of the mistake %s cannot be read: %s' % (key, e))
                continue
            if shown != value or from_out(m['value']) != value:
                bad.append('the mistake %s (place %d) gives $%s$; the second model has another value' % (key, at, m['tex']))
            if value == truth:
                bad.append('the mistake %s still reaches the right answer' % key)
            if 'line' in m:
                if m['line'] != mt.injected or [s['type'] for s in m['steps']] != mt.types:
                    bad.append('the mistake %s (place %d) is made on line %s with the moves %s; the second model has line %s, %s'
                               % (key, at, m['line'], [s['type'] for s in m['steps']], mt.injected, mt.types))
                else:
                    for i, (s, ms) in enumerate(zip(m['steps'], mt.steps)):
                        try:
                            if val(read_tex(s['L'])) != ms['L'] or val(read_tex(s['R'])) != ms['R']:
                                bad.append('the mistake %s (place %d): line %d differs from the second model' % (key, at, i + 1))
                        except (ValueError, ZeroDivisionError) as e:
                            bad.append('the mistake %s: line %d cannot be read: %s' % (key, i + 1, e))

    # ---- a copy of a blank repeats the student's entry wherever the piece it stands for comes again (pieces share a mark, uid):
    #      so two pieces with one mark have to be the same term
    marked = {}
    for i, st in enumerate(p['steps']):
        for sd in ('L', 'R'):
            for pc in st['res'][sd]['pieces']:
                if pc.get('uid') is None or pc.get('val') is None:
                    continue
                value = from_out(pc['val'])
                if pc['uid'] in marked and marked[pc['uid']][0] != value:
                    bad.append('line %d: $%s$ is marked as the same piece as $%s$ on an earlier line, so a copy of a blank would repeat the old entry there' % (i + 1, pc['tex'], marked[pc['uid']][1]))
                marked.setdefault(pc['uid'], (value, pc['tex']))

    # ---- every place a blank can sit
    blanks = {}
    for b in p.get('blanks', []):
        i, sd, idx = b['at']
        st = p['steps'][i]
        where = 'blank at line %d, %s side, piece %d' % (i + 1, sd, idx)
        try:
            piece = read_tex(b['tex'])
            value = val(piece)
        except (ValueError, ZeroDivisionError) as e:
            bad.append('%s cannot be read: %s' % (where, e))
            continue
        if st['res'][sd]['pieces'][idx]['tex'] != b['tex'] or from_out(b['value']) != value:
            bad.append('%s: the blank expects something other than the piece it hides, $%s$' % (where, b['tex']))
        kind, ktex = move_of(st)
        k = val(read_tex(ktex)) if kind in ('sub', 'add', 'mul', 'div') else None
        side_i = 0 if sd == 'L' else 1
        before = vals[i][side_i]
        wrong, fits = [], False
        if kind in ('sub', 'add') and b['role'] == 'term':
            fits = value == (-k if kind == 'sub' else k)
            wrong = [('sameOp', -value)]
        elif kind == 'div' and b['role'] == 'bot':
            fits = value == k
            wrong = [('negLost', -value)] if re.match(r'^\s*-', ktex) else []
        elif kind == 'mul' and b['role'] == 'mult':
            fits = value == k
        elif kind == 'mul' and b['role'] == 'term':
            fits = value == before * k and vals[i + 1][side_i] == value
            wrong = [('mulDiv', before / k), ('oneSide', before)]
        elif kind in ('neg', 'tidy') and b['role'] == 'term':
            prev = rows[i][side_i]
            if kind == 'tidy':
                prev = prev[1] if prev[0] == 'f' else prev
            terms = [val(x) if sg > 0 else -val(x) for sg, x in prev[1]] if prev[0] == 's' else [val(prev)]
            fits = any(value == -tv for tv in terms)
            wrong = [('negDist', -value)]
        if not fits:
            bad.append('%s: the piece $%s$ is not what the move "%s" makes' % (where, b['tex'], st['plain']))
        clean = []
        for key, wv in wrong:
            if wv != value and not any(wv == x for _, x in clean):
                clean.append((key, wv))
        if [w['key'] for w in b['wrong']] != [k2 for k2, _ in clean] or any(from_out(w['value']) != x for w, (_, x) in zip(b['wrong'], clean)):
            bad.append('%s: the tagged wrong entries are %s; expected %s' % (where, [w['key'] for w in b['wrong']], [k2 for k2, _ in clean]))
        if b['type'] != st['type']:
            bad.append('%s: the blank is said to belong to the move "%s"' % (where, b['type']))
        blanks[(i, sd, idx)] = {'tree': piece, 'value': value, 'wrong': clean}

    # ---- the words around the problem
    hint = (' Type pi for $\\pi$.' if PI in letters_in(ans_tree) else '') + (' Type a power with ^, as in r^2.' if '^' in p['answer']['tex'] else '')
    want_prompt = '' if pid.startswith('word-') else 'Solve for $%s$.%s' % (v, hint)
    if p['prompt'] != want_prompt:
        bad.append('the prompt reads "%s"' % p['prompt'])
    if p['stemHtml'] != '$%s$ &nbsp; Solve for $%s$.' % (p['stem'], v) or p['label'] != v + ' =' or p['startLabel'] != TXT['startEq']:
        bad.append('the words around the formula changed: %r / %r / %r' % (p['stemHtml'], p['label'], p['startLabel']))
    facts = {'stem': stem, 'ans_tree': ans_tree, 'ans': ans, 'twin': tw, 'mine': mine, 'blanks': blanks, 'rows': rows, 'vals': vals, 'vs': vs, 'names': names}
    return bad, facts


# =========================================================================================================
# 5. Entries typed the way a student types them
# =========================================================================================================
class _Typed(object):
    """This file's own reading of an entry a student types, by the rules the lesson states: * and / from left to
    right, a number or letters written side by side multiply.  tight=True reads letters and numbers written side by
    side as one piece, so that A/lw is A over lw."""
    def __init__(self, tk, tight):
        self.tk, self.p, self.tight = tk, 0, tight

    def op(self, o):
        return self.p < len(self.tk) and self.tk[self.p] == ('op', o)

    def atom(self):
        if self.p >= len(self.tk):
            raise ValueError('the entry stops early')
        kind, x = self.tk[self.p]
        self.p += 1
        if kind == 'num':
            return Rat.num(Fr(x))
        if kind == 'let':
            return Rat.let(x)
        if (kind, x) == ('op', '('):
            e = self.expr()
            if not self.op(')'):
                raise ValueError('a parenthesis is not closed')
            self.p += 1
            return e
        raise ValueError('an operation where a number or a letter belongs')

    def power(self):
        b = self.atom()
        if self.op('^'):
            self.p += 1
            if self.p >= len(self.tk) or self.tk[self.p][0] != 'num' or not re.match(r'^\d$', self.tk[self.p][1]):
                raise ValueError('a power needs one digit')
            n = int(self.tk[self.p][1])
            self.p += 1
            out = UNIT
            for _ in range(n):
                out = out * b
            return out
        return b

    def unary(self):
        if self.op('-'):
            self.p += 1
            return -self.unary()
        if self.op('+'):
            self.p += 1
            return self.unary()
        return self.power()

    def side_by_side(self):
        """Is the next thing written against the last one, with no operation between them?"""
        if self.p >= len(self.tk):
            return False
        kind, x = self.tk[self.p]
        return kind == 'let' or (kind, x) == ('op', '(') or (kind == 'num' and self.tk[self.p - 1][0] != 'num')

    def piece(self):
        a = self.unary()
        while self.tight and self.side_by_side():
            a = a * self.power()
        return a

    def term(self):
        a = self.piece()
        while True:
            if self.op('*') or self.op('/'):
                o = self.tk[self.p][1]
                self.p += 1
                b = self.piece()
                a = a * b if o == '*' else a / b
            elif not self.tight and self.side_by_side():
                a = a * self.power()
            else:
                return a

    def expr(self):
        a = self.term()
        while self.op('+') or self.op('-'):
            o = self.tk[self.p][1]
            self.p += 1
            b = self.term()
            a = a + b if o == '+' else a - b
        return a

    def all(self):
        e = self.expr()
        if self.p != len(self.tk):
            raise ValueError('something is left over')
        return e


def typed_readings(text, v, names):
    """What an entry means: {'loose', 'tight', 'bar', 'has_v'}, or None when it cannot be read.
    loose: read by the usual order.  tight: with pieces written side by side taken as one, when that differs.
    bar: with its one slash outside parentheses taken as a fraction bar under everything, when that differs."""
    s = text.replace('\u2212', '-').replace('\u2013', '-').replace('\u2014', '-').replace('\u00d7', '*').replace('\u00b7', '*').replace('\u22c5', '*')
    s = s.replace('\u00f7', '/').replace('\u00b2', '^2').replace('\u00b3', '^3').strip()
    s = re.sub(r'^%s\s*=\s*' % re.escape(v), '', s, flags=re.I)
    s = re.sub(r'\s*=\s*%s$' % re.escape(v), '', s, flags=re.I)
    if not s:
        return None
    by_low = {}
    for l in names:
        by_low[l.lower()] = '?' if l.lower() in by_low else l
    tk, pos, has_v = [], 0, False

    def letter(ch):
        l = ch if ch in names else by_low.get(ch.lower())
        return None if l in (None, '?') else l
    while pos < len(s):
        m = re.compile(r'\s*(\d+\.\d+|\.\d+|\d+|pi|[A-Za-z%s]|[-+*/^()])' % PI, re.I).match(s, pos)
        if not m:
            if s[pos:].strip():
                return None
            break
        c, pos = m.group(1), m.end()
        if c.lower() == 'pi':
            got = [PI] if PI in names else [letter(c[0]), letter(c[1])]
        elif re.match(r'^[A-Za-z%s]$' % PI, c):
            got = [letter(c)]
        else:
            got = []
            if re.match(r'^[\d.]', c):
                if len(c.replace('.', '')) > 9 or ('.' in c and len(c) - c.index('.') - 1 > 6):
                    return None
                tk.append(('num', c))
            else:
                tk.append(('op', c))
        for l in got:
            if l is None:
                return None
            has_v = has_v or l == v
            tk.append(('let', l))
    try:
        loose = _Typed(tk, False).all()
    except (ValueError, ZeroDivisionError):
        return None
    try:
        tight = _Typed(tk, True).all()
    except ValueError:
        tight = None
    except ZeroDivisionError:
        return None
    if tight is not None and tight == loose:
        tight = None
    depth, bars, bar = 0, [], None
    for i, t in enumerate(tk):
        if t == ('op', '('):
            depth += 1
        elif t == ('op', ')'):
            depth -= 1
        elif t == ('op', '/') and depth == 0:
            bars.append(i)
    if len(bars) == 1:
        try:
            bar = _Typed(tk[:bars[0]], False).all() / _Typed(tk[bars[0] + 1:], False).all()
        except (ValueError, ZeroDivisionError):
            bar = None
        if bar is not None and (bar == loose or (tight is not None and bar == tight)):
            bar = None
    return {'loose': loose, 'tight': tight, 'bar': bar, 'has_v': has_v}


def as_typed(text, p, facts):
    """How an answer is graded as it reads, by this file's reader and this file's list of mistakes:
    ('ok', None), ('wrong', key or None) or ('none', None); and whether the note about parentheses comes first."""
    rd = typed_readings(text, p['v'], facts['names'])
    if rd is None:
        return ('none', None), False
    if rd['has_v']:
        return ('wrong', 'notAlone'), False
    right = facts['ans']
    if rd['loose'] == right or (rd['tight'] is not None and rd['tight'] == right):
        return ('ok', None), False
    how = ('wrong', None)
    for which in ('loose', 'tight'):
        if how[1] is None and rd[which] is not None:
            for key, _at, value, _tw in facts['mine']:
                if rd[which] == value:
                    how = ('wrong', key)
                    break
    return how, rd['bar'] is not None and rd['bar'] == right


def typed_for(p, facts):
    """(entries, expectations) for one problem: every entry is made from this file's own trees."""
    v, tree, names = p['v'], facts['ans_tree'], set(facts['names'])
    a = plain(tree)
    forms = [a, a.replace(' ', ''), '%s = %s' % (v, a), '%s = %s' % (a, v), plain(tree, star=True)]
    if '-' in a:
        forms.append(a.replace('-', '\u2212'))
    if '^2' in a:
        forms.append(a.replace('^2', '\u00b2'))
    star = plain(tree, star=True)
    if '*' in star:                                         # the signs of a phone keyboard: a times sign, a raised dot
        forms.append(star.replace('*', '\u00d7'))
        forms.append(star.replace('*', ' \u00b7 '))
    if '/' in a:
        forms.append(a.replace('/', ' \u00f7 '))
    # a decimal: half of the answer taken twice, and a whole side over 2, 4, 5 or 10 as a decimal times that side
    forms.append('0.5(%s) + 0.5(%s)' % (a, a))
    if tree[0] == 'f' and tree[2][0] == 'n' and tree[2][1] in (2, 4, 5, 10):
        forms.append('%s(%s)' % ({2: '0.5', 4: '0.25', 5: '0.2', 10: '0.1'}[int(tree[2][1])], plain(tree[1])))
    if plain(tree, rev=True) != a:
        forms.append(plain(tree, rev=True))
    if len({l.lower() for l in names}) == len(names) and PI not in names:
        other = a.upper() if a.upper() != a else a.lower()
        if other != a:
            forms.append(other)
    if tree[0] == 'f' and tree[2][0] == 'p' and all(x[0] in ('n', 'l', 'w') for x in tree[2][1]):
        forms.append((('(' + plain(tree[1]) + ')') if tree[1][0] == 's' else plain(tree[1])) + '/' + plain(tree[2]))
    answers = [(t, ('ok', None)) for t in forms]
    for key, at, value, mt in facts['mine']:
        mtree = None
        for m in p['mistakes']:
            if m['key'] == key and m['at'] == at:
                mtree = read_tex(m['tex'])
        text = plain(mtree) if mtree is not None else rat_text(value)
        answers.append((text, ('wrong', key)))
        answers.append((rat_text(value), ('wrong', key)))
    x_side = facts['stem'][1] if facts['vs'] == 'L' else facts['stem'][2]
    answers.append((plain(x_side), ('wrong', 'notAlone')))
    answers.append((a + ' + ' + v, ('wrong', 'notAlone')))
    spare = next(l for l in 'zqjZQJxyw' if l.lower() not in {n.lower() for n in names})
    for text in ('?', '2 +', a + ' = 7', spare + ' + 1', '(' + a, a + ' +', v + ' ='):
        answers.append((text, ('none', None)))
    if tree[0] == 'f' and (tree[1][0] == 's' or tree[2][0] == 's'):
        answers.append((plain(tree[1]) + '/' + plain(tree[2]), ('say', None)))        # the parentheses left out
    plus_one = ('s', [(1, tree), (1, ('n', Fr(1)))])
    if not any(val(plus_one) == value for _, _, value, _ in facts['mine']):
        answers.append((a + ' + 1' if tree[0] != 's' else '(' + a + ') + 1', ('wrong', None)))
    # Each entry was made with a meaning.  This file's reader reads it too: the two have to agree, and an entry
    # that is the right answer once its slash is a fraction bar gets the note first and is graded as it reads after.
    out = []
    for text, want in answers:
        how, note = as_typed(text, p, facts)
        if want[0] == 'say':
            if not note:
                raise ValueError('the entry %r was made to get the note about parentheses, and this file reads it as %s' % (text, how))
            out.append((text, ('say', how)))
        elif how != want:
            raise ValueError('the entry %r was made as %s, and this file reads it as %s' % (text, want, how))
        else:
            out.append((text, ('say', how) if note else want))
    answers = out
    blanks = []
    for at, b in sorted(facts['blanks'].items()):
        t = plain(b['tree'])
        entries = [(t, ('ok', None)), (t.replace(' ', ''), ('ok', None)), (rat_text(b['value']), ('ok', None))]
        for key, wv in b['wrong']:
            entries.append((rat_text(wv), ('wrong', key)))
        extra = b['value'] + Rat.num(1)
        if not any(extra == wv for _, wv in b['wrong']):
            entries.append((rat_text(extra), ('wrong', None)))
        entries += [('?', ('none', None)), (t + ' =', ('none', None))]
        blanks.append({'at': list(at), 'entries': entries})
    return answers, blanks


def check_typed(P, FACTS, label):
    """Sends the entries to the page's reader and grader, and compares what comes back with what was meant."""
    ids, job, meant = [], [], []
    for pid in sorted(P):
        if not FACTS.get(pid):
            continue
        try:
            answers, blanks = typed_for(P[pid], FACTS[pid])
        except ValueError as e:
            fail('%s %s  %s: %s' % (label, pid, P[pid]['src'], e))
            continue
        ids.append(pid)
        job.append({'src': P[pid]['src'], 'answers': [t for t, _ in answers], 'blanks': [{'at': b['at'], 'entries': [t for t, _ in b['entries']]} for b in blanks]})
        meant.append((answers, blanks))
    path = '/tmp/af-verify-typed-%d.json' % os.getpid()
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(job, f)
    ran = subprocess.run([V.node_bin(), os.path.join(HERE, 'tools', 'dump_formula.js'), '--grade', path], capture_output=True, text=True)
    os.remove(path)
    if ran.returncode:
        fail('the page\'s reader stopped on the typed entries: %s' % ran.stderr.strip().splitlines()[-1][:200])
        return 0
    got = json.loads(ran.stdout)
    n, nbad = 0, 0

    def judge(pid, what, text, want, g):
        if g['read'] == 'say':
            if g['say'] != TXT['parens']:
                return 'answers with another note: %s' % g['say'][:60]
            if what == 'blank' or not g.get('then'):
                return 'gets the note about parentheses with no reading behind it, so it could never be graded'
            mine = ('say', ('ok', None) if g['then']['ok'] else ('wrong', g['then']['key']))
        elif g['read'] in ('none', 'error'):
            mine = ('none', None)
        else:
            mine = ('ok', None) if g['result']['ok'] else ('wrong', g['result']['key'])
        if mine != want:
            def words(x):
                if x[0] == 'say':
                    return 'the note about parentheses, then ' + words(x[1])
                return {'ok': 'graded right', 'wrong': 'graded as the mistake %s' % x[1], 'none': 'not read'}[x[0]]
            return 'gets: %s; expected: %s' % (words(mine), words(want))
        return None
    for pid, (answers, blanks), g in zip(ids, meant, got):
        for (text, want), ga in zip(answers, g['answers']):
            n += 1
            why = judge(pid, 'answer', text, want, ga)
            if why:
                nbad += 1
                if nbad <= 15:
                    fail('%s %s  %s: the typed answer %r %s' % (label, pid, P[pid]['src'], text, why))
        for b, gb in zip(blanks, g['blanks']):
            for (text, want), ge in zip(b['entries'], gb):
                n += 1
                why = judge(pid, 'blank', text, want, ge)
                if why:
                    nbad += 1
                    if nbad <= 15:
                        fail('%s %s  %s: in the blank at %s the entry %r %s' % (label, pid, P[pid]['src'], b['at'], text, why))
    if nbad > 15:
        fail('... and %d more typed entries graded differently' % (nbad - 15))
    return n


# =========================================================================================================
# 6. Word problems, opening questions, the figure
# =========================================================================================================
def check_word(C, D, P, FACTS):
    items = D['word']['items']
    if len(items) != len(C.WORD['items']) or D['word']['mode'] != 'one':
        fail('the word problems on the page are not the ones in the source')
        return
    tabs = [k for k, _, _, tab, _ in C.SKILLS if tab]
    if [q['skill'] for q in items] != [k for k in tabs for _ in (0, 1)]:
        fail('word problems: two for each skill tab, in the order of the tabs (now %s)' % [q['skill'] for q in items])
    for q, src in zip(items, C.WORD['items']):
        p, facts = P[q['id']], FACTS.get(q['id'])
        if not facts:
            continue
        v, stem, ans = p['v'], p['stem'], p['answerTex']
        who = '%s  %s' % (q['id'], p['src'])
        if q['kind'] != 'word' or q['label'] != 'What %s equals' % v or q['let'] != '':
            fail('%s: the answer box should be labelled "What %s equals"' % (who, v))
        if '$%s$' % stem not in q['story'] or 'Solve the formula for $%s$' % v not in q['story']:
            fail('%s: the story should show the formula $%s$ and say "Solve the formula for $%s$"' % (who, stem, v))
        if not q['setup'].startswith('In $%s$, ' % stem):
            fail('%s: the first hint should start from the formula, "In $%s$, ..."' % (who, stem))
        if '$%s$' % ans not in q['answer']:
            fail('%s: the solution text should show the solved formula $%s$' % (who, ans))
        # the moves the first hint names are moves of the solution, in its order, and the first one named is the first move
        named = []
        for m in re.finditer(r'(?i)\b(?:(subtract)(?:ing)? \$([^$]+)\$ from both sides|(add)(?:ing)? \$([^$]+)\$ to both sides|'
                             r'(multipl)(?:y|ying) both sides by \$([^$]+)\$|(divid)(?:e|ing) both sides by \$([^$]+)\$)', q['setup']):
            g = m.groups()
            named.append(('sub', g[1]) if g[0] else ('add', g[3]) if g[2] else ('mul', g[5]) if g[4] else ('div', g[7]))
        if re.search(r'(?i)undo the addition first', q['setup']):
            named.insert(0, ('sub', None))
        if re.search(r'(?i)undo the subtraction first', q['setup']):
            named.insert(0, ('add', None))
        chain, at = [move_of(s) for s in p['steps']], 0
        if not named:
            fail('%s: the first hint should name the first move ("... both sides ...", or "Undo the addition first")' % who)
        for j, (kind, k) in enumerate(named):
            hit = None
            for i in range(at, len(chain)):
                try:
                    same_k = k is None or (chain[i][1] is not None and val(read_tex(chain[i][1])) == val(read_tex(k)))
                except ValueError:
                    same_k = False
                if chain[i][0] == kind and same_k:
                    hit = i
                    break
            if hit is None or (j == 0 and hit != 0):
                fail('%s: the first hint names the move "%s%s", which is not %s the solution on the page' % (
                    who, {'sub': 'subtract', 'add': 'add', 'mul': 'multiply by', 'div': 'divide by'}[kind], ' ' + k if k else '',
                    'the first move of' if j == 0 else 'a later move of'))
                break
            at = hit + 1
        for field in ('story', 'setup', 'answer'):
            for tex in re.findall(r'\$([^$]+)\$', q[field]):
                if '=' in tex and tex not in (stem, ans):
                    fail('%s: the %s shows $%s$, which is neither the formula nor its solved form' % (who, field, tex))
                elif '=' not in tex:
                    try:
                        tree = read_tex(tex)
                    except ValueError as e:
                        fail('%s: $%s$ in the %s cannot be read: %s' % (who, tex, field, e))
                        continue
                    extra = set(letters_in(tree)) - set(facts['names'])
                    if extra:
                        fail('%s: the %s uses the letter %s, which is not in the formula' % (who, field, sorted(extra)))
        # numbers in the story are numbers of the formula
        in_formula = {str(int(m)) for m in re.findall(r'\d+', stem)}
        in_story = set(re.findall(r'\$(\d+(?:\.\d+)?)\$', q['story'])) | {str(n) for w, n in src.get('words', {}).items() if re.search(r'\b%s\b' % w, q['story'])}
        for w in src.get('words', {}):
            if not re.search(r'\b%s\b' % w, q['story']):
                fail('%s: the story no longer has the word "%s"' % (who, w))
        if in_story - in_formula:
            fail('%s: the story gives the number %s, which is not in the formula' % (who, sorted(in_story - in_formula)))
        # the example with numbers
        values, result = src['example']
        try:
            env = {l: Rat.num(Fr(x)) for l, x in values.items()}
            got = val(facts['ans_tree'], env).number()
            both = dict(env)
            both[v] = Rat.num(Fr(result))
            holds = val(facts['stem'][1], both) == val(facts['stem'][2], both)
        except (ValueError, ZeroDivisionError) as e:
            fail('%s: the example cannot be worked out: %s' % (who, e))
            continue
        if set(values) != set(facts['names']) - {v}:
            fail('%s: the example should give a value for each letter but $%s$' % (who, v))
        if got is None or got != Fr(result) or not holds:
            fail('%s: with %s the answer is %s, not %s' % (who, values, got, result))
        shown = re.findall(r'\$(\d+(?:\.\d+)?)\$', q['answer'])
        if sorted(shown) != sorted(list(values.values()) + [result]):
            fail('%s: the solution text shows the numbers %s; the example uses %s and gives %s' % (who, shown, sorted(values.values()), result))
    print('word problems: %d stories, each tied to its formula, its solved form and a worked example with numbers' % len(items))


def check_num(q, src):
    """An opening question from an earlier sheet, with a plain number for an answer."""
    kind = src['check'][0]
    who = q['id']
    if q['tex'] != src['check'][1]:
        fail('%s: the card shows $%s$, and the question is about $%s$' % (who, q['tex'], src['check'][1]))
    got = Fr(q['answer']['n'], q['answer']['d'])
    try:
        tree = read_tex(q['tex'])
        if kind == 'solve':
            v = src['check'][2]
            truth = solve_for(val(tree[1]), val(tree[2]), v).number()
            if q['prompt'] != 'Solve for $%s$.' % v:
                fail('%s: the prompt should read "Solve for $%s$."' % (who, v))
            wrongs = {}
            for key, at, value, _ in twin_mistakes(to_terms(tree[1]), to_terms(tree[2]), v):
                wrongs.setdefault(key, []).append(value.number())
            last = re.findall(r'\$([^$]+)\$', q['steps'][-1])
            if not last or last[-1].replace(' ', '') != '%s=%s' % (v, truth):
                fail('%s: the last step should end with $%s = %s$' % (who, v, truth))
        elif kind == 'value':
            env = {l: Rat.num(x) for l, x in src['check'][2].items()}
            truth = val(tree, env).number()
            wrongs = {}
            for l, x in src['check'][2].items():
                if '$%s$ is $%d$' % (l, x) not in q['prompt']:
                    fail('%s: the prompt should give the value of $%s$' % (who, l))
            if set(src['check'][2]) != set(letters_in(tree)):
                fail('%s: the prompt should give a value for each letter' % who)
            last = re.findall(r'\$([^$]+)\$', q['steps'][-1])
            if not last or last[-1] != str(truth):
                fail('%s: the last step should end with the answer, %s' % (who, truth))
        else:
            fail('%s: an unknown kind of opening question' % who)
            return
    except (ValueError, ZeroDivisionError, IndexError) as e:
        fail('%s: cannot be worked out: %s' % (who, e))
        return
    if truth is None or got != truth:
        fail('%s: the answer is %s, and the page has %s' % (who, truth, got))
    for wv in q['wrongs']:
        x = Fr(wv['value']['n'], wv['value']['d'])
        if x == truth or x not in wrongs.get(wv['key'], []):
            fail('%s: the wrong answer %s tagged %s is not what that mistake gives (%s)' % (who, x, wv['key'], wrongs.get(wv['key'])))
    for st in q['steps']:
        for tex in re.findall(r'\$([^$]+)\$', st):
            try:
                read_tex(tex)
            except ValueError as e:
                fail('%s: $%s$ in a step cannot be read: %s' % (who, tex, e))


SIGN_KIND = {'sub': ('+', '-', 'Subtract $%s$ from both sides', 'Subtracting $%s$ from both sides', 'Adding $%s$ to both sides', 'plus'),
             'add': ('-', '+', 'Add $%s$ to both sides', 'Adding $%s$ to both sides', 'Subtracting $%s$ from both sides', 'minus'),
             'div': ('\\times', '\\div', 'Divide both sides by $%s$', 'Dividing both sides by $%s$', 'Multiplying both sides by $%s$', 'times'),
             'mul': ('\\div', '\\times', 'Multiply both sides by $%s$', 'Multiplying both sides by $%s$', 'Dividing both sides by $%s$', 'divided by')}
CHIP_ORDER = ['\\times', '-', '\\div', '+']


def figure_takes(tw):
    """Can the figure show this formula?  One to three layers that add, subtract, multiply or divide, and take turns."""
    moves = [s for s in tw.steps if s['type'] != 'flip']
    if not 1 <= len(moves) <= 3 or any(s['type'] not in SIGN_KIND for s in moves):
        return False
    if any(s['type'] == 'div' and s['K'].n and all(c < 0 for c in s['K'].n.values()) for s in moves):
        return False
    if len({s['vs'] for s in tw.steps if s['type'] != 'flip'}) != 1:
        return False
    kinds = [s['type'] in ('sub', 'add') for s in moves]
    return all(a != b for a, b in zip(kinds, kinds[1:]))


def check_figure(fig, P, FACTS, C):
    n_states = n_tries = 0
    if [w['src'] for w in fig['presets']] != list(C.SEE['presets']) or len(fig['presets']) != 3:
        fail('See It: the formulas of the figure are not the three in the source')
    depths = []
    for pi, walk in enumerate(fig['presets']):
        p, facts = P['see-%d' % (pi + 1)], FACTS.get('see-%d' % (pi + 1))
        who = 'See It, %s' % walk['src']
        if not facts:
            continue
        tw, v = facts['twin'], p['v']
        if not figure_takes(tw):
            fail('%s: the figure cannot show this formula as layers that take turns' % who)
            continue
        moves = [s for s in tw.steps if s['type'] != 'flip']
        psteps = [s for s in p['steps'] if s['type'] != 'flip']
        depths.append(len(moves))
        layers = [(i, SIGN_KIND[s['type']][0], SIGN_KIND[s['type']][1], ps['opnd']) for i, (s, ps) in enumerate(zip(moves, psteps))]
        if len(walk['states']) != len(moves) + 1:
            fail('%s: the figure takes %d moves, the solution %d' % (who, len(walk['states']) - 1, len(moves)))
            continue
        for k, st in enumerate(walk['states']):
            n_states += 1
            where = '%s, after %d move(s)' % (who, k)
            if st['k'] != k or st['solved'] != (k == len(moves)) or st['v'] != v:
                fail('%s: the state is not what the moves so far give' % where)
            if [(l['at'], l['sign'], l['undo'], l['tex']) for l in st['layers']] != layers[k:]:
                fail('%s: the layers are %s; expected %s' % (where, [(l['sign'], l['tex']) for l in st['layers']], [(s, t) for _, s, _, t in layers[k:]]))
            want_chips = sorted([('%du' % i, u, t) for i, s, u, t in layers[k:]] + [('%ds' % i, s, t) for i, s, u, t in layers[k:]],
                                key=lambda c: (CHIP_ORDER.index(c[1]), int(c[0][:-1])))
            if [(c['id'], c['sign'], c['tex']) for c in st['chips']] != want_chips:
                fail('%s: the operations on the shelf are %s; expected %s' % (where, [(c['id'], c['sign'], c['tex']) for c in st['chips']], want_chips))
            # the formula as it stands is the line of the solution
            row = (p['start'] if k == 0 else psteps[k - 1]['res'])
            line = row['L']['tex'] + ' = ' + row['R']['tex']
            if k == len(moves):
                line = p['answerTex']
            if st['line'] != line or st['final'] != p['answerTex']:
                fail('%s: the figure shows $%s$; the solution has $%s$' % (where, st['line'], line))
            other = row['L' if facts['vs'] == 'R' else 'R']['tex']
            if st['other'] != other and not (k == len(moves) and st['other'] == p['answer']['tex']):
                fail('%s: the other side is shown as $%s$; the solution has $%s$' % (where, st['other'], other))
            want_log = ['%s: $%s = %s$' % (ps['plain'][:-1], ps['res']['L']['tex'], ps['res']['R']['tex']) for ps in psteps[:k]]
            if k == len(moves) and p['steps'][-1]['type'] == 'flip':
                want_log.append('%s: $%s$' % (p['steps'][-1]['plain'][:-1], p['answerTex']))
            if st['log'] != want_log:
                fail('%s: the list of moves reads %s; expected %s' % (where, st['log'], want_log))
            if st['canUndo'] != (k > 0) or st['canReset'] is not True:
                fail('%s: Undo and Start over are not offered as they should be' % where)
            if st['undo']['k'] != max(0, k - 1) or st['reset']['k'] != 0 or (k > 0 and st['undo']['msg'] != fig['msg']['undo']):
                fail('%s: Undo or Start over does not go back as it should' % where)
            if k > 0 and (st['undo']['line'] != walk['states'][k - 1]['line'] or st['undo']['log'] != walk['states'][k - 1]['log']):
                fail('%s: Undo does not bring back the line before' % where)
            if st['unknown']['k'] != k or (k == len(moves) and st['unknown']['msg'] != fig['msg']['done']):
                fail('%s: an operation that is not on the shelf changed the figure' % where)
            for word in ('undefined', 'NaN', 'null', '[object'):
                if word in st['html'] or word in st['describe'] or word in st['msg']:
                    fail('%s: the figure shows "%s"' % (where, word))
            if sorted(re.findall(r'data-chip="(\w+)"', st['html'])) != sorted(c[0] for c in want_chips) \
                    or re.findall(r'data-layer="(\d)"', st['html']) != [str(i) for i, _, _, _ in layers[k:]] \
                    or st['html'].count('class="pl-core">$%s$<' % v) != 1 or 'aria-label="%s"' % htmllib.escape(st['describe']) not in st['html']:
                fail('%s: the drawing does not hold the layers, the variable and the operations of this state' % where)
            want_words = [SIGN_KIND[s['type']][5] + ' ' + plain(read_tex(ps['opnd'])) for s, ps in zip(moves, psteps)][k:]
            if any(w not in st['describe'] for w in want_words) or str(len(moves) - k if k < len(moves) else 'no') not in st['describe'].replace('1 layer', '1'):
                fail('%s: the words for a screen reader do not name the layers: %s' % (where, st['describe']))
            for cid, t in st['tries'].items():
                n_tries += 1
                i, right = int(cid[:-1]), cid.endswith('u')
                s, ps = moves[i], psteps[i]
                names = SIGN_KIND[s['type']]
                layer = '$%s %s$' % (names[0], ps['opnd'])
                if right and i == k:
                    nxt = walk['states'][k + 1]
                    said = '%s undoes the %s layer. The other side is now $%s$.' % (names[3] % ps['opnd'], layer, ps['res']['L' if facts['vs'] == 'R' else 'R']['tex'])
                    if k + 1 == len(moves):
                        said += ' All the layers are off, so the formula is solved for $%s$: $%s$.' % (v, p['answerTex'])
                    if t['k'] != k + 1 or t['line'] != nxt['line'] or t['msg'] != said:
                        fail('%s: the operation that undoes the outside layer should take it off and say "%s" (says "%s")' % (where, said, t['msg']))
                    continue
                if t['k'] != k or t['line'] != st['line'] or t['log'] != st['log']:
                    fail('%s: the operation %s changed the formula, and it does not undo the outside layer' % (where, cid))
                if right:
                    outer = '$%s %s$' % (SIGN_KIND[moves[i - 1]['type']][0], psteps[i - 1]['opnd'])
                    reach = 'now does not reach it' if s['type'] in ('sub', 'add') else 'now would change the %s layer too' % outer
                    said = 'The %s layer is inside the %s layer. %s %s. Undo the outside layer first.' % (layer, outer, names[3] % ps['opnd'], reach)
                else:
                    said = '%s does not undo the %s layer. The opposite operation undoes it%s.' % (names[4] % ps['opnd'], layer, ', after the layers outside it are off' if i > k else '')
                if t['msg'] != said:
                    fail('%s: the note for the operation %s reads "%s"; expected "%s"' % (where, cid, t['msg'], said))
    if sorted(depths) != [1, 2, 3] and sorted(depths) != [2, 2, 3]:
        fail('See It: the three formulas should grow from two layers to three (now %s)' % depths)
    # what the lesson says about a formula by its place has to be true of the formula in that place
    said = 0
    for words, pi, test, what in (
            ('In the second one, the division is the outside layer', 1, lambda tw: tw.steps[0]['type'] == 'mul', 'its outside layer is a division'),
            ('In the third one, choose an operation for an inside layer first', 2, lambda tw: len([s for s in tw.steps if s['type'] != 'flip']) >= 3, 'it has an inside layer under two others')):
        if words in C.SEE['try']:
            said += 1
            facts = FACTS.get('see-%d' % (pi + 1))
            if facts and not test(facts['twin']):
                fail('See It: the text says "%s", and that is not so for %s (%s)' % (words, C.SEE['presets'][pi], what))
    if said != 2:
        fail('See It: the sentences of "try" that name a formula by its place have changed; check them again in check_figure')
    for src, why in sorted(fig['refused'].items()):
        try:
            sl = read_tex_src(src)
            takes = figure_takes(Twin(to_terms(sl[0]), to_terms(sl[1]), sl[2]))
        except (ValueError, StopIteration, Clash) as e:
            fail('See It: %s cannot be read: %s' % (src, e))
            continue
        if takes != (why is None):
            fail('See It: the figure %s %s' % ('takes' if why is None else 'turns away', src))
    if not any(w is None for w in fig['refused'].values()) or sum(1 for w in fig['refused'].values() if w) < 4:
        fail('See It: the list of formulas the figure is tried on is too short')
    print('See It: %d states of the figure and %d operations tried on them agree with the solutions; %d formulas it should take or turn away'
          % (n_states, n_tries, len(fig['refused'])))


def read_tex_src(src):
    """A problem in the builder's notation, as trees: the notation is turned into the page's own way of writing first."""
    body, _, v = src.partition(';')

    def tex(text):
        text = re.sub(r'\(([^()]+)\)/(\w+)', r'\\dfrac{\1}{\2}', text.strip())
        text = re.sub(r'\((\d+)/(\d+)\)', r'\\dfrac{\1}{\2}', text)
        text = re.sub(r'(?<![\w}])(\w+)/(\w+)', r'\\dfrac{\1}{\2}', text)
        return text
    left, right = body.split('=')
    return read_tex(tex(left)), read_tex(tex(right)), v.strip()


# =========================================================================================================
# 7. The whole sheet
# =========================================================================================================
def main(args, C, sheet_dir):
    quick, pin = '--quick' in args, '--pin' in args
    n = C.SHEET['number']
    V.check_next(C)
    out_dir = os.path.join(HERE, 'out')
    page_path = args[args.index('--page') + 1] if '--page' in args else os.path.join(out_dir, series.file_name(n))
    data_path = args[args.index('--data') + 1] if '--data' in args else os.path.join(out_dir, os.path.basename(sheet_dir.rstrip('/')) + '-data.json')
    with open(page_path, encoding='utf-8') as f:
        page = f.read()
    D = json.loads(re.search(r'window\.AF_DATA = (.*?);\n</script>', page, flags=re.S).group(1).replace('<\\/', '</'))
    if '--page' in args and '--data' not in args:     # a page checked on its own carries its data inside
        data_path = '/tmp/af-verify-data-%d.json' % os.getpid()
        with open(data_path, 'w', encoding='utf-8') as f:
            json.dump(D, f)
    else:
        with open(data_path, encoding='utf-8') as f:
            if json.load(f) != D:
                fail('the data file beside the page is not the data inside the page: rebuild')
    cmd = [V.node_bin(), os.path.join(HERE, 'tools', 'dump_formula.js'), data_path, '12' if quick else '40', '150' if quick else '1500']
    if C.SHEET.get('figure'):
        cmd.append(os.path.join(sheet_dir, C.SHEET['figure']))
    ran = subprocess.run(cmd, capture_output=True, text=True)
    if ran.returncode:
        why = [x for x in ran.stderr.splitlines() if x.strip() and not x.startswith('    at ')]
        fail('the page\'s own model stopped while working the sheet out: %s' % (' / '.join(why[-3:])[:300] or 'no message'))
        print('\nFAILED: %d problem(s)' % len(V.FAILS))
        for msg in V.FAILS:
            print('  - ' + msg)
        sys.exit(1)
    dump = json.loads(ran.stdout)
    P = dump['problems']
    if dump['keys'] != KEYS:
        fail('the page tries the named mistakes in the order %s' % dump['keys'])
    if dump['goals'] != GOAL or dump['txt'] != TXT:
        fail('the short labels of the moves or the model\'s own wording changed: %s / %s' % (dump['goals'], dump['txt']))

    # ---- every problem printed on the sheet
    FACTS, n_bad, n_lines, n_mist, n_blank = {}, 0, 0, 0, 0
    for pid, p in sorted(P.items()):
        bad, facts = check_problem(pid, p, True)
        FACTS[pid] = facts
        for b in bad[:6]:
            fail('%s  %s: %s' % (pid, p['src'], b))
        n_bad += bool(bad)
        n_lines += len(p['steps'])
        n_mist += len(p['mistakes'])
        n_blank += len(p.get('blanks', []))
    print('problems on the sheet: %d checked line by line (%d lines), solved again here, with sympy and by the second model; %d wrong answers of named mistakes; %d with a problem'
          % (len(P), n_lines, n_mist, n_bad))

    # ---- blanks of the faded examples and the Quick Checks
    items = {it['id']: it for ln in D['learn'] for it in ln['faded'] + ln['quick']}
    n_item_blanks, item_words = 0, set()
    for it in items.values():
        p, facts = P[it['id']], FACTS.get(it['id'])
        if not facts:
            continue
        places = [tuple(b) for b in it['blanks']]
        n_item_blanks += len(places)
        if not places or len(set(places)) != len(places):
            fail('%s: an item needs at least one blank, each in its own place' % it['id'])
        for b in places:
            if b not in facts['blanks']:
                fail('%s: no blank can sit at line %d, %s side, piece %d' % (it['id'], b[0] + 1, b[1], b[2]))
        lines = {i for i, s in enumerate(p['steps']) if s['type'] != 'flip'}
        if it['mode'] == 'faded' and {b[0] for b in places} != lines:
            fail('%s: each line of a faded example has a blank (blanks on lines %s of %s)' % (it['id'], sorted({b[0] + 1 for b in places}), sorted(x + 1 for x in lines)))
        # a blank on a line that adds, subtracts or changes signs is a whole term: the words above the item ask for its sign
        signed = any(p['steps'][b[0]]['type'] in ('sub', 'add', 'neg', 'tidy') for b in places if b[0] < len(p['steps']))
        want_words = 'Solve for $%s$. Fill in each blank.%s' % (p['v'], ' Type a term with its sign, such as -b or +d.' if signed else '')
        if dump['items'][it['id']]['prompt'] != want_words:
            fail('%s: the words above the item read %r; expected %r' % (it['id'], dump['items'][it['id']]['prompt'], want_words))
        item_words.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', want_words))
    print('blanks: %d places a blank can sit checked against the line and the move; %d used in faded examples and Quick Checks' % (n_blank, n_item_blanks))

    # ---- Find the Mistake
    lines_at, right_pos, longest = [], [], 0
    for item in D['find']:
        f, p, facts = dump['find'][item['id']], P[item['id']], FACTS.get(item['id'])
        if not facts:
            continue
        ch, v = f['chain'], p['v']
        wl = ch['injectedAt']
        who = '%s  %s' % (item['id'], p['src'])
        if wl is None:
            fail('%s: the solution holds no mistake' % who)
            continue
        bad, rows, vals = check_chain(p, ch['steps'], ch['start'], v, wrong_line=wl)
        for b in bad:
            fail('%s: %s' % (who, b))
        if rows is None:
            continue
        shown = val(read_tex(ch['answer']['tex']))
        if shown == facts['ans']:
            fail('%s: the solution with the mistake still reaches the right answer' % who)
        if ch['steps'][-1]['res']['L']['tex'] != v or ch['steps'][-1]['res']['R']['tex'] != ch['answer']['tex']:
            fail('%s: the last line and the answer do not agree' % who)
        try:
            tw = Twin(to_terms(facts['stem'][1]), to_terms(facts['stem'][2]), v, (item['inj']['key'], item['inj']['at']))
        except (ValueError, Clash, StopIteration) as e:
            fail('%s: the second model cannot make this mistake: %s' % (who, e))
            continue
        if tw.injected != wl or tw.answer != shown or tw.types != [s['type'] for s in ch['steps']] \
                or any(vals[i + 1][0] != s['L'] or vals[i + 1][1] != s['R'] for i, s in enumerate(tw.steps)):
            fail('%s: the second model puts the mistake on line %s and reaches another solution' % (who, tw.injected))
        if item['choices'].count(item['inj']['key']) != 1 or len(set(item['choices'])) != 4 or len(item['choices']) != 4:
            fail('%s: the four choices must be different and hold the right one once' % who)
            continue
        for key in item['choices']:
            if key not in C.MISTAKES:
                fail('%s: the choice "%s" has no text' % (who, key))
        # a wrong choice must not describe the wrong line too: that mistake, made on this line, gives another line
        for key in item['choices']:
            if key == item['inj']['key']:
                continue
            for at in range(8):
                try:
                    other = Twin(to_terms(facts['stem'][1]), to_terms(facts['stem'][2]), v, (key, at))
                except (Clash, ValueError, StopIteration):
                    continue
                if other.injected is None:
                    break
                if other.injected == wl and other.steps[wl]['L'] == vals[wl + 1][0] and other.steps[wl]['R'] == vals[wl + 1][1]:
                    fail('%s: the choice "%s" describes the wrong line as well as "%s" does' % (who, key, item['inj']['key']))
        lines_at.append(wl)
        right_pos.append(item['choices'].index(item['inj']['key']))
        texts = [C.MISTAKES[k][1] for k in item['choices'] if k in C.MISTAKES]
        if len(texts) == 4 and len(texts[right_pos[-1]]) == max(len(t) for t in texts):
            longest += 1
    if len(set(lines_at)) < 3:
        fail('Find the Mistake: the wrong line sits in the same place too often: %s' % lines_at)
    if any(right_pos.count(x) > 2 for x in set(right_pos)):
        fail('Find the Mistake: the right choice sits in the same place more than twice: %s' % right_pos)
    if longest > 1:
        fail('Find the Mistake: the right choice is the longest of its four in %d items; once at most' % longest)
    if not any(it['inj']['key'] == 'negDist' for it in D['find']):
        fail('Find the Mistake: one solution should hold a negative sign that does not reach every term (rule 3 of the series plan)')
    print('Find the Mistake: %d solutions; wrong line on lines %s; right choice in places %s, the longest of its four %d time(s)'
          % (len(D['find']), [x + 1 for x in lines_at], [x + 1 for x in right_pos], longest))

    # ---- fresh problems: a full check of a sample, then the answers of many more
    ns = nsbad = 0
    FRESH, FFACTS = {}, {}
    for name, run in sorted(dump['fresh'].items()):
        if name[:2] not in C.PATTERN_SKILL:
            fail('the pattern %s has no skill in PATTERN_SKILL' % name)
            continue
        for src, ok in zip(run['real'], run['accepts']):
            if not ok:
                fail('fresh %s: the real formula %s is not one this pattern makes' % (name, src))
        for i, p in enumerate(run['full']):
            bad, facts = check_problem('fresh', p, False)
            ns += 1
            if p['shape'] not in run['shapes']:
                bad.append('the shape %s is not one of the pattern (%s)' % (p['shape'], run['shapes']))
            if facts and skill_of(p, facts) != C.PATTERN_SKILL[name[:2]]:       # a new problem counts toward the skill of its pattern
                bad.append('the pattern counts toward "%s", and this problem is one for "%s"' % (C.PATTERN_SKILL[name[:2]], skill_of(p, facts)))
            if bad:
                nsbad += 1
                if nsbad <= 12:
                    fail('fresh %s  %s: %s' % (name, p['src'], bad[0]))
            elif i < (3 if quick else 8):
                FRESH['%s-%d' % (name, i)] = p
                FFACTS['%s-%d' % (name, i)] = facts
    if nsbad > 12:
        fail('... and %d more fresh problems with a problem' % (nsbad - 12))
    total, seen_src = 0, {}
    for name, run in sorted(dump['fresh'].items()):
        distinct = set()
        for src, stem, ans, shape, mist in run['lines']:
            total += 1
            distinct.add(src)
            if src in seen_src:
                if seen_src[src] != (stem, ans, shape, mist):
                    fail('fresh %s  %s: the same problem is answered in two ways' % (name, src))
                continue
            seen_src[src] = (stem, ans, shape, mist)
            try:
                sl, sr, v = read_src(src)
                st = read_tex(stem)
                at = read_tex(ans)
                if at[0] != 'eq' or at[1] != ('l', v):
                    raise ValueError('the answer is not the variable alone on the left')
                tw = Twin(to_terms(st[1]), to_terms(st[2]), v)
                mine = twin_mistakes(to_terms(st[1]), to_terms(st[2]), v, tw)
                right = solve_for(sl, sr, v)
                ok = val(st[1]) == sl and val(st[2]) == sr and val(at[2]) == right and tw.answer == right \
                    and shape == '>'.join(tw.types) + '|' + ('left' if tw.vs0 == 'L' else 'right') and shape in run['shapes'] \
                    and [(k, a) for k, a, _ in mist] == [(k, a) for k, a, _, _ in mine] \
                    and all(val(read_tex(t)) == value for (_, _, t), (_, _, value, _) in zip(mist, mine)) \
                    and not style(at[2], 'the answer') and v not in letters_in(at[2]) and len(tw.steps) <= MOST_MOVES
            except (ValueError, ZeroDivisionError, StopIteration, Clash) as e:
                fail('fresh %s  %s: cannot be worked out (%s)' % (name, src, e or type(e).__name__))
                break
            if not ok:
                fail('fresh %s  %s: the answer %s, the shape %s or the named mistakes are not what this file works out' % (name, src, ans, shape))
                break
            if re.search(r'\d{4}|\.\d', stem):
                fail('fresh %s  %s: a number is too long, or a decimal' % (name, src))
                break
        if len(distinct) < (8 if quick else 15):
            fail('fresh %s: only %d different problems in %d runs' % (name, len(distinct), len(run['lines'])))
    print('fresh problems: %d checked in full (%d with a problem), %d more answered (%d different) and compared with this file\'s own answer, shape and named mistakes; %d patterns'
          % (ns, nsbad, total, len(seen_src), len(dump['fresh'])))
    for qid, ok in sorted(dump['accept'].items()):
        if not ok:
            fail('%s: the problem is not one its pattern makes, so More Practice would not give its like' % qid)

    # ---- entries as a student types them
    n_typed = check_typed(P, FACTS, 'typed') + check_typed(FRESH, FFACTS, 'typed, fresh')
    print('typed entries: %d sent to the page\'s reader and grader (right answers in several forms, the answer of each named mistake, '
          'entries that hold the variable, missing parentheses, unreadable entries, blanks)' % n_typed)

    # ---- the opening questions
    for q, src in zip(D['prereq'], C.PREREQ):
        if q['kind'] == 'num':
            check_num(q, src)
        else:
            fail('%s: an opening question of this sheet has a number for an answer' % q['id'])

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
    for ids, what in ((list(skills.values()), 'skill'), ([m[0] for m in C.MISTAKES.values()], 'mistake')):
        if len(set(ids)) != len(ids):
            fail('two %s tags share an id' % what)
        for i in ids:
            if not re.match(r'^[a-z0-9]+(?:[-.][a-z0-9]+)*$', i):
                fail('%s tag id %r is not lower-case words joined by hyphens or dots' % (what, i))
    used = {'notAlone'}
    for p in list(P.values()) + [x for run in dump['fresh'].values() for x in run['full']]:
        used |= {mk_['key'] for mk_ in p['mistakes']} | {w['key'] for b in p.get('blanks', []) for w in b['wrong']}
    used |= {k for f in D['find'] for k in f['choices']} | {w['key'] for q in D['prereq'] if q['kind'] == 'num' for w in q['wrongs']}
    lines = [m[2] for m in C.MISTAKES.values()]
    if len(set(lines)) != len(lines):
        fail('two mistakes of the table share a what-to-check line')
    for k, need in sorted(CHECK_WORDS.items()):
        if k in C.MISTAKES and not all(w in C.MISTAKES[k][2] for w in need):
            fail('the what-to-check line of %r should speak of its mistake (%s): %r' % (k, ', '.join(need), C.MISTAKES[k][2]))
    for k in sorted(set(C.MISTAKES) - set(CHECK_WORDS)):
        fail('the mistake %r has no words in CHECK_WORDS to hold its what-to-check line to' % k)
    # an earlier skill is taught on the sheet the table names (read from that sheet's own table, when it is in this builder)
    for k, sid, name, tab, sh in C.SKILLS:
        other = os.path.join(os.path.dirname(os.path.abspath(sheet_dir)), 'sheet-%02d' % sh, 'content.py') if sh else None
        if other and os.path.exists(other):
            src = open(other, encoding='utf-8').read()
            m = re.search(r"\(\s*'[^']*',\s*'%s',[^\n]*?,\s*('s\d+'|None),\s*(None|\d+)\s*\)" % re.escape(sid), src)
            if not m or m.group(2) != 'None' or m.group(1) == 'None':
                fail('the skill %s is listed as taught on Sheet %d, and that sheet does not teach it on one of its tabs' % (sid, sh))
    for k in sorted(used - set(C.MISTAKES)):
        fail('the mistake %r has no tag in the table' % k)
    for k in sorted(set(C.MISTAKES) - used - {'unclassified'}):
        fail('the mistake tag %r is in the table but nothing on the sheet can produce it' % k)
    tab_of = {k: tab for k, _, _, tab, _ in C.SKILLS}
    pat_skill = {q['id']: C.PATTERN_SKILL.get(q['pat'][:2]) for s in D['sets'] for q in s['items']}
    pat_skill.update({q['id']: C.PATTERN_SKILL.get(q['pat'][:2]) for q in D['exit']})
    for qid, sk in questions:
        if qid in pat_skill and pat_skill[qid] != sk:
            fail('%s is tagged "%s", and its pattern belongs to "%s"' % (qid, sk, pat_skill[qid]))
    # a skill tag has to fit the problem: one move, several moves with the variable in a fraction, several moves without
    for qid, sk in questions:
        facts = FACTS.get(qid)
        if not facts or sk not in ('one', 'several', 'frac'):
            continue
        want = skill_of(P[qid], facts)
        if sk != want:
            fail('%s  %s is tagged "%s"; the problem is one for "%s"' % (qid, P[qid]['src'], sk, want))
    for s in D['sets']:
        tab_skills = {k for k, tab in tab_of.items() if tab == s['key']}
        if tab_skills and any(q['skill'] not in tab_skills for q in s['items']):
            fail('set %s holds a problem tagged for another tab' % s['key'])
        if not tab_skills and {q['skill'] for q in s['items']} != {k for k, tab in tab_of.items() if tab}:
            fail('the mixed set %s should practice every skill of the sheet' % s['key'])
    for ln in D['learn']:
        tab_skills = {k for k, tab in tab_of.items() if tab == ln['tab']}
        if any(it['skill'] not in tab_skills for it in ln['faded'] + ln['quick']):
            fail('%s: a faded example or Quick Check question is tagged for another tab' % ln['tab'])
    shared = os.environ.get('AF_SHARED', '/mnt/project-files/diagnostic-platform')
    if os.path.exists(os.path.join(shared, 'skill-map.json')) and os.path.exists(os.path.join(shared, 'mistakes.json')):
        with open(os.path.join(shared, 'skill-map.json'), encoding='utf-8') as f:
            text = f.read()
        known_skills = set(re.findall(r'"id":\s*"([a-z0-9-]+)"', text))
        with open(os.path.join(shared, 'mistakes.json'), encoding='utf-8') as f:
            ml = json.load(f)
        known = {m['id'] for m in ml['mistakes']} | {t['id'] if isinstance(t, dict) else t for t in ml['types']} | {'unclassified'}
        for k, sid in skills.items():
            if sid not in known_skills:
                fail('skill id "%s" is not in the skill map' % sid)
        new = set(getattr(C, 'NEW_MISTAKES', []))
        for mid in sorted(m[0] for m in C.MISTAKES.values()):
            if mid in known:
                if mid in new:
                    note('the mistake id "%s" is now in the shared list: take it out of NEW_MISTAKES' % mid)
            elif mid not in new:
                fail('mistake id "%s" is not in the shared list and is not listed in NEW_MISTAKES' % mid)
        for mid in sorted(new - {m[0] for m in C.MISTAKES.values()}):
            fail('NEW_MISTAKES lists "%s", which the tag table does not use' % mid)
        for mid in sorted(new ^ set(getattr(C, 'NEW_MISTAKE_TEXT', {}))):
            fail('NEW_MISTAKES and NEW_MISTAKE_TEXT do not name the same ids ("%s")' % mid)
        for mid, (label, what, gap) in sorted(getattr(C, 'NEW_MISTAKE_TEXT', {}).items()):
            if gap not in known_skills:
                fail('NEW_MISTAKE_TEXT: "%s" points to the skill "%s", which is not in the skill map' % (mid, gap))
        print('shared lists: every skill id is in the skill map; every mistake id is in the mistake list or proposed in NEW_MISTAKES (%d)' % len(new))
    else:
        note('the shared skill map and mistake list are not on this machine: the ids were not compared with them')
    print('tags: %d questions, each with a skill tag that fits its problem; %d mistake tags in use' % (len(questions), len(used)))

    # ---- counts and repeats
    for s in D['sets']:
        if len(s['items']) != 25:
            fail('set %s has %d problems, not 25' % (s['key'], len(s['items'])))
    if len(D['exit']) != 10 or len(D['find']) != 5 or len(D['prereq']) != 3:
        fail('expected 10 Exit Ticket problems, 5 Find the Mistake and 3 opening questions')
    for ln in D['learn']:
        if len(ln['faded']) != 2 or len(ln['quick']) != 8:
            fail('%s needs 2 faded examples and 8 Quick Check questions' % ln['tab'])
        if ln['faded'] and not ln['faded'][0].get('work'):
            fail('%s: the first faded example of a tab shows the line of arithmetic above each result' % ln['faded'][0]['id'])
        for it in ln['quick']:
            if it.get('work'):
                fail('%s: a Quick Check does not show the line of arithmetic above a result' % it['id'])
        if not 2 <= len(ln['worked']) <= 3:
            fail('%s: two or three worked examples' % ln['tab'])
    if {q['skill'] for q in D['exit']} != {k for k, tab in tab_of.items() if tab}:
        fail('the Exit Ticket should touch every skill of the sheet')
    seen = {}
    for pid, p in sorted(P.items()):
        if pid.startswith(('p-', 'exit-', 'find-', 'word-')) or re.match(r's\d-[fq]', pid):
            if p['src'] in seen:
                fail('the same problem appears twice: %s (%s and %s)' % (p['src'], seen[p['src']], pid))
            seen[p['src']] = pid
    # the sign-distribution mistake of the series plan, and clearing fractions as its own move
    static = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', page, flags=re.S)
    if 'A negative sign reaches only the first term.' not in static:
        fail('the list of common mistakes should keep the one about a negative sign that reaches only the first term (rule 3 of the series plan)')
    if not any(any(s['type'] == 'mul' for s in P[q['id']]['steps']) for q in D['exit']):
        fail('the Exit Ticket should hold a formula where a fraction is cleared first (rule 2 of the series plan)')

    # ---- word problems
    if D.get('word'):
        check_word(C, D, P, FACTS)

    # ---- formulas in the lesson text
    forms = set(re.findall(r'\$([^$]+)\$', static))

    def data_strings(node, key=''):
        if isinstance(node, str):
            if key != 'src':
                forms.update(re.findall(r'\$([^$]+)\$', node))
        elif isinstance(node, dict):
            for k2, v2 in node.items():
                if k2 != 'word':
                    data_strings(v2, k2)
        elif isinstance(node, list):
            for v2 in node:
                data_strings(v2, key)
    data_strings(D)
    forms.update(q['tex'] for q in D.get('prereq', []) if q.get('tex'))     # an opening question shows its formula without dollar signs
    n_eq = 0
    for tex in sorted(forms):
        try:
            tree = read_tex(tex)
        except ValueError as e:
            fail('formula $%s$ cannot be read: %s' % (tex, e))
            continue
        if tree[0] != 'eq':
            continue
        n_eq += 1
        claim = C.FORMULAS.get(tex)
        if claim is None:
            fail('formula $%s$ is in the lesson text but not in the FORMULAS table' % tex)
            continue
        try:
            if claim == 'true':
                if letters_in(tree) or val(tree[1]) != val(tree[2]):
                    fail('formula $%s$ is not true' % tex)
            elif claim != 'given':
                base = read_tex(claim[1])
                a, b = solve_for(val(tree[1]), val(tree[2]), claim[2]), solve_for(val(base[1]), val(base[2]), claim[2])
                if (a == b) != (claim[0] == 'same'):
                    fail('formula $%s$ should %s $%s$ when it is solved for $%s$' % (tex, 'match' if claim[0] == 'same' else 'differ from', claim[1], claim[2]))
                if claim[1] not in C.FORMULAS or C.FORMULAS[claim[1]] != 'given':
                    fail('formula $%s$ is compared with $%s$, which is not listed as given' % (tex, claim[1]))
        except (ValueError, ZeroDivisionError) as e:
            fail('formula $%s$: the claim cannot be confirmed: %s' % (tex, e))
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
        try:
            if (val(read_tex(a)) == val(read_tex(b))) != equal:
                fail('the lesson text treats $%s$ and $%s$ as %s' % (a, b, 'equal' if equal else 'different'))
        except (ValueError, ZeroDivisionError) as e:
            fail('IDENTITIES: $%s$ or $%s$ cannot be read: %s' % (a, b, e))
        if words not in said:
            fail('the lesson no longer says "%s" (IDENTITIES checks that sentence: check the new wording and update the table)' % words)
    # a sentence of the form "$A$ is $B$" or "$A$ gives $B$" about plain numbers has to be true
    for m in re.finditer(r'\$([^$=]*\d[^$=]*)\$(?:, which)? (?:is|gives) \$([^$=]+)\$', said):
        try:
            ta, tb = read_tex(m.group(1)), read_tex(m.group(2))
        except ValueError:
            continue
        if letters_in(ta) or letters_in(tb) or not re.search(r'[-+(]|\\div|\\cdot|\\dfrac', m.group(1)):
            continue
        if val(ta) != val(tb):
            fail('the lesson says "%s", and that is not so' % m.group(0))
    # Why It Matters: the marks name the moves of its solution, and the example with numbers is the answer with numbers put in
    why, wf = P['why'], FACTS.get('why')
    for kind in {s['type'] for s in why['steps']} ^ set(C.WHY['marks']):
        fail('Why It Matters: the marks should name the moves of its solution, no more and no fewer ("%s")' % kind)
    for kind, sk in C.WHY['marks'].items():
        if sk not in WHY_MARKS.get(kind, ()):
            fail('Why It Matters: the move "%s" is marked with the skill "%s", which does not teach that move' % (kind, sk))
    if wf:
        nums = sorted(set(re.findall(r'\$(\d+)\$', C.WHY['after'])) | set(re.findall(r'\d+', ' '.join(re.findall(r'\$([^$]*=[^$]*)\$', C.WHY['after'])))))
        names = sorted(set(letters_in(wf['ans_tree'])))
        found = False
        for pick in itertools.permutations(nums, len(names)):
            tex = re.sub(r'[A-Za-z]', lambda m: dict(zip(names, pick)).get(m.group(0), m.group(0)), re.sub(r'\\dfrac', '\\\\DFRAC', why['answer']['tex'])).replace('\\DFRAC', '\\dfrac')
            for shown in re.findall(r'\$([^$]*=[^$]*)\$', C.WHY['after']):
                if shown.split('=')[0].strip() == tex:
                    env = {l: Rat.num(int(x)) for l, x in zip(names, pick)}
                    if val(wf['ans_tree'], env) == val(read_tex(shown.split('=')[1])):
                        found = True
        if not found:
            fail('Why It Matters: the example with numbers should be the solved formula with numbers in place of its letters')
    print('lesson text: %d formulas read, %d with an equals sign matched to their claims, %d identities' % (len(forms), n_eq, len(C.IDENTITIES)))

    # ---- the See It figure
    if dump.get('figure'):
        check_figure(dump['figure'], P, FACTS, C)
    elif C.SHEET.get('figure'):
        fail('the figure was not worked out')

    # ---- the text: nothing changed since it was read
    lines = V.page_text(page)
    templ = set(item_words)

    def blur(s):
        return re.sub(r'\$[^$]+\$', '$M$', s)
    for p in list(P.values()) + [x for run in dump['fresh'].values() for x in run['full']] + [f['chain'] for f in dump['find'].values()]:
        for st in p['steps']:
            templ.add('MODEL  ' + blur(st['move']))
            templ.add('MODEL  ' + blur(st['goal']))
        for extra in (p.get('prompt'), p.get('startLabel'), p.get('stemHtml')):
            if extra:
                templ.add('MODEL  ' + blur(extra))
        if p.get('label'):
            templ.add('MODEL  ' + re.sub(r'^\S+', 'V', p['label']))
    for k, t in sorted(dump['txt'].items()):
        templ.add('MODEL  ' + t)
    if dump.get('figure'):
        fig = dump['figure']
        for k, t in sorted(fig['msg'].items()) + sorted(fig['label'].items()):
            templ.add('FIGURE  ' + t)
        for walk in fig['presets']:
            for st in walk['states']:
                templ.add('FIGURE  ' + st['msg'])
                templ.add('FIGURE  ' + st['describe'])
                for l in st['log']:
                    templ.add('FIGURE  ' + blur(l))
                for t in st['tries'].values():
                    templ.add('FIGURE  ' + blur(t['msg']))
                for lab in re.findall(r'aria-label="([^"]+)"', st['html']):
                    templ.add('FIGURE  ' + htmllib.unescape(lab))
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
        old = []
        if os.path.exists(pinned):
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

    for msg in V.NOTES:
        print('note: ' + msg)
    if V.FAILS:
        print('\nFAILED: %d problem(s)' % len(V.FAILS))
        for msg in V.FAILS[:60]:
            print('  - ' + msg)
        raise SystemExit(1)
    print('\nALL CHECKS PASSED')
