# -*- coding: utf-8 -*-
"""Checker for an Algebra Foundations sheet of whole-number expressions (the model in shell/signed.js).

verify.py hands a sheet whose SHEET['kinds'] starts with 'signed' to this file, so the commands are the same:

    python3 verify.py sheet-01             every check
    python3 verify.py sheet-01 --quick     fewer fresh problems
    python3 verify.py sheet-01 --pin       record the sheet's text as read (after reading what changed)
    python3 verify.py sheet-01 --page FILE check this built page

Nothing here trusts the page's model.  This file has its own reader of the short text form, its own exact
arithmetic, a sympy cross-check, its own reader of every printed line, and a second model (Twin) that works
each expression out one operation per line and makes each named mistake.  The page's model has to agree with
all of them: every line, every number a move produced, every wrong answer, every blank.
"""
import copy, hashlib, json, os, re, subprocess, sys
from fractions import Fraction as Fr

import sympy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series
import verify as V

fail, note = V.fail, V.note


class Bad(Exception):
    pass


# =========================================================================================================
# 1. the short text form, read here on its own
# =========================================================================================================
class Num(object):
    def __init__(self, v, par=False, born=None, uid=None):
        self.v, self.par, self.born, self.uid, self.fresh = v, par, born, uid, False


class Pow(object):
    def __init__(self, b, e, neg):
        self.b, self.e, self.neg = b, e, neg


class Grp(object):
    def __init__(self, lv):
        self.lv = lv


class Opp(object):
    def __init__(self, x):
        self.x = x


class Frac(object):
    def __init__(self, top, bot):
        self.top, self.bot = top, bot


class Lv(object):
    """A row of operands with an operation between each pair.  An operation is [sign, written side by side?]."""
    def __init__(self, xs, ops):
        self.xs, self.ops = xs, ops


def is_single(lv):
    return len(lv.xs) == 1 and isinstance(lv.xs[0], Num)


def read_src(src):
    tk = re.findall(r'frac|\d+|[-+*/^(),]|\S', src)
    pos = [0]

    def peek():
        return tk[pos[0]] if pos[0] < len(tk) else None

    def take(t):
        if peek() != t:
            raise Bad('expected %s in %s' % (t, src))
        pos[0] += 1

    def power(base, neg):
        t = peek()
        if t is None or not t.isdigit():
            raise Bad('a power needs a whole-number exponent: ' + src)
        pos[0] += 1
        if not 2 <= int(t) <= 6:
            raise Bad('exponents run from 2 to 6: ' + src)
        if isinstance(base, Num) and base.par and base.v >= 0:
            raise Bad('parentheses around a base that is not negative: ' + src)
        return Pow(base, int(t), neg)

    def operand(first, jux):
        neg, t = False, peek()
        if t == '-':
            if not first:
                raise Bad('a negative number after an operation goes in parentheses: ' + src)
            neg = True
            pos[0] += 1
            t = peek()
        if t is not None and t.isdigit():
            pos[0] += 1
            if peek() == '^':
                pos[0] += 1
                return power(Num(int(t)), neg)
            return Num(-int(t) if neg else int(t))
        if t == '(':
            pos[0] += 1
            lv = level()
            take(')')
            inner = Num(lv.xs[0].v, True) if is_single(lv) else Grp(lv)
            if peek() == '^':
                pos[0] += 1
                return power(inner, neg)
            if neg:
                if isinstance(inner, Num) and inner.v < 0:
                    return Opp(inner)
                raise Bad('a minus sign in front of parentheses belongs to a later sheet: ' + src)
            if isinstance(inner, Num) and inner.v >= 0 and not jux:
                raise Bad('parentheses around a number that is not negative: ' + src)
            return inner
        if t == 'frac':
            if neg:
                raise Bad('a minus sign in front of a fraction bar: ' + src)
            pos[0] += 1
            take('(')
            top = level()
            take(',')
            bot = level()
            take(')')
            return Frac(top, bot)
        raise Bad('cannot read ' + src)

    def level():
        xs, ops = [operand(True, False)], []
        while True:
            t = peek()
            if t in ('+', '-', '*', '/'):
                pos[0] += 1
                ops.append([t, False])
                xs.append(operand(False, False))
            elif t == '(':
                if ops and ops[-1][0] == '/':
                    raise Bad('write the multiplication sign after a division: ' + src)
                ops.append(['*', True])
                xs.append(operand(False, True))
            else:
                break
        return Lv(xs, ops)

    out = level()
    if pos[0] != len(tk):
        raise Bad('cannot read the end of ' + src)
    if is_single(out):
        raise Bad('nothing to work out in ' + src)
    return out


def exact_div(a, b):
    if b == 0 or a % b:
        raise Bad('a division that does not come out even')
    return a // b


def value_of(lv):
    """Exact arithmetic with the usual order: multiplication and division from the left, then addition and subtraction."""
    def one(x):
        if isinstance(x, Num):
            return x.v
        if isinstance(x, Pow):
            b = one(x.b)
            return (-1 if x.neg else 1) * b ** x.e
        if isinstance(x, Grp):
            return value_of(x.lv)
        if isinstance(x, Opp):
            return -x.x.v
        return exact_div(value_of(x.top), value_of(x.bot))
    terms, signs = [one(lv.xs[0])], []
    for (o, _), x in zip(lv.ops, lv.xs[1:]):
        v = one(x)
        if o == '*':
            terms[-1] *= v
        elif o == '/':
            terms[-1] = exact_div(terms[-1], v)
        else:
            signs.append(o)
            terms.append(v)
    total = terms[0]
    for o, v in zip(signs, terms[1:]):
        total = total + v if o == '+' else total - v
    return total


def sympy_value(src):
    """The same text handed to sympy, without going through the reader above."""
    s = src.replace(' ', '')
    while 'frac(' in s:
        i = s.rindex('frac(')                       # the last one to start holds no other fraction
        depth, j, comma = 0, i + 5, None
        while True:
            c = s[j]
            if c == '(':
                depth += 1
            elif c == ')':
                if depth == 0:
                    break
                depth -= 1
            elif c == ',' and depth == 0:
                comma = j
            j += 1
        s = s[:i] + '((' + s[i + 5:comma] + ')/(' + s[comma + 1:j] + '))' + s[j + 1:]
    s = re.sub(r'(?<=[\d)])\(', '*(', s.replace('^', '**'))
    val = sympy.sympify(s, rational=True)
    if not val.is_Integer:
        raise Bad('sympy: %s is %s, not a whole number' % (src, val))
    return int(val)


def numbers_in(lv, out=None):
    """Every number of an expression with its sign as written; a power's exponent is not one of them."""
    out = [] if out is None else out
    for x in lv.xs:
        if isinstance(x, Num):
            out.append(x.v)
        elif isinstance(x, Pow):
            if isinstance(x.b, Num):
                out.append(x.b.v)
            else:
                numbers_in(x.b.lv, out)
        elif isinstance(x, Grp):
            numbers_in(x.lv, out)
        elif isinstance(x, Opp):
            out.append(x.x.v)
        else:
            numbers_in(x.top, out)
            numbers_in(x.bot, out)
    return out


def features(lv, f=None):
    """What an expression is made of, for the skill-tag rule."""
    f = f or {'G': 0, 'F': 0, 'P': 0, 'Pneg': 0, 'O': 0, 'add': 0, 'sub': 0, 'subneg': 0, 'mul': 0, 'div': 0, 'neg': 0}
    for i, x in enumerate(lv.xs):
        if i:
            o = lv.ops[i - 1][0]
            f[{'+': 'add', '-': 'sub', '*': 'mul', '/': 'div'}[o]] += 1
            if o == '-' and isinstance(x, Num) and x.v < 0:
                f['subneg'] += 1
        if isinstance(x, Num):
            f['neg'] += x.v < 0
        elif isinstance(x, Pow):
            f['P'] += 1
            negish = x.neg or (isinstance(x.b, Num) and x.b.v < 0)
            f['Pneg'] += negish
            f['neg'] += negish
            if isinstance(x.b, Grp):
                f['G'] += 1
                features(x.b.lv, f)
        elif isinstance(x, Grp):
            f['G'] += 1
            features(x.lv, f)
        elif isinstance(x, Opp):
            f['O'] += 1
        else:
            if is_single(x.top) and is_single(x.bot):
                f['div'] += 1                         # a fraction of two numbers is one division
                f['neg'] += (x.top.xs[0].v < 0) + (x.bot.xs[0].v < 0)
            else:
                f['F'] += 1
                f['div'] += 1
                features(x.top, f)
                features(x.bot, f)
    return f


def skills_that_fit(lv, needs_opp):
    """The skill tags an expression may carry, from what it is made of (not from its pattern's name)."""
    f = features(lv)
    AS, MD, grouped = f['add'] + f['sub'], f['mul'] + f['div'], f['G'] + f['F']
    if f['O']:
        return {'opp'}
    if not f['P'] and not grouped:
        if AS and not MD:
            if AS == 1:                               # one sum or difference of whole numbers that stays positive is not a skill of this sheet
                if f['add']:
                    return {'add'} if f['neg'] else set()
                return {'subneg'} if f['subneg'] else ({'sub'} if (f['neg'] or needs_opp) else set())
            return {'chain'} if (f['neg'] or needs_opp) else {'ltr'}
        if MD and not AS:
            if MD == 1:
                return {'muldiv'} if f['neg'] else set()
            return {'several'} if f['neg'] else {'ltr'}
        return {'ltr'}
    if f['P'] and not grouped and not AS and not MD:
        return {'negbase'} if f['Pneg'] else {'power'}
    if grouped:
        return {'group', 'order'}
    return {'negbase', 'order'} if f['Pneg'] else {'powfirst', 'order'}


# =========================================================================================================
# 2. a printed line, read here on its own
# =========================================================================================================
def tex_value(tex):
    """The value of a line as it is printed.  A line outside the sheet's way of writing is refused:
    a negative number after an operation without parentheses, two numbers side by side, a product
    written next to a division."""
    tk = re.findall(r'\\dfrac|\\cdot|\\div|\d+|[-+^{}()\[\]]|\S+', tex)
    pos = [0]

    def peek():
        return tk[pos[0]] if pos[0] < len(tk) else None

    def adv():
        t = peek()
        if t is None:
            raise Bad('the line ends too soon: ' + tex)
        pos[0] += 1
        return t

    def take(t):
        if adv() != t:
            raise Bad('expected %s in %s' % (t, tex))

    def atom():
        t = adv()
        if t.isdigit():
            return int(t)
        if t == '(':
            v = expr()
            take(')')
            return v
        if t == '[':
            v = expr()
            take(']')
            return v
        if t == '\\dfrac':
            take('{')
            a = expr()
            take('}')
            take('{')
            b = expr()
            take('}')
            return exact_div(a, b)
        raise Bad('cannot read %s in %s' % (t, tex))

    def power():
        b = atom()
        if peek() == '^':
            adv()
            if peek() == '{':
                adv()
                e = int(adv())
                take('}')
            else:
                e = int(adv())                         # a one-digit exponent may be written without braces
                if e > 9:
                    raise Bad('an exponent of two digits needs braces: ' + tex)
            return b ** e
        return b

    def term():
        v, after_div = power(), False
        while True:
            t = peek()
            if t == '\\cdot':
                adv()
                v, after_div = v * power(), False
            elif t == '\\div':
                adv()
                v, after_div = exact_div(v, power()), True
            elif t in ('(', '['):
                if after_div:
                    raise Bad('a product written next to a division: ' + tex)
                v *= power()
            elif t is not None and t.isdigit():
                raise Bad('two numbers side by side: ' + tex)
            else:
                return v

    def expr():
        neg = False
        if peek() == '-':
            adv()
            neg = True
        v = term()
        if neg:
            v = -v
        while peek() in ('+', '-'):
            o = adv()
            w = term()                                  # a term cannot start with a minus sign: it would need parentheses
            v = v + w if o == '+' else v - w
        return v

    out = expr()
    if pos[0] != len(tk):
        raise Bad('cannot read the end of ' + tex)
    return out


def squash(tex):
    return re.sub(r'\^\{(\d)\}', r'^\1', re.sub(r'\s+', '', tex))


# =========================================================================================================
# 3. the second model: one operation per line, in the order the sheet teaches, with one named mistake
# =========================================================================================================
VALUE_KEYS = ['subNeg', 'negPow', 'powMul', 'prodSign', 'twoNeg', 'sumSign', 'order']
LIMIT = 100000
OPTEX = {'+': '+', '-': '-', '*': '\\cdot', '/': '\\div'}


class Twin(object):
    def __init__(self, tree, inj=None):
        self.top = copy.deepcopy(tree)
        self.inj = inj                               # {'key', 'at'} or {'key', 'step'}
        self.steps, self.sites, self.at, self.said, self.uids = [], {}, None, set(), 0
        self.start = self.row()
        guard = 0
        while not is_single(self.top):
            guard += 1
            if guard > 40:
                raise Bad('too many steps')
            info = self.step(self.top, 'top')
            info['line'], info['made'] = self.row()
            self.clear(self.top)
            self.steps.append(info)
        self.value = self.top.xs[0].v
        self.start = self.start[0]

    # ----- bookkeeping
    def hit(self, key):
        self.sites[key] = self.sites.get(key, 0) + 1
        if not self.inj or self.inj['key'] != key:
            return False
        if 'step' in self.inj:
            yes = self.inj['step'] == len(self.steps)
        else:
            yes = self.inj['at'] == 'all' or self.inj['at'] == self.sites[key] - 1
        if yes and self.at is None:
            self.at = len(self.steps)
        return yes

    def once(self, key):
        if key in self.said:
            return None
        self.said.add(key)
        return key

    def fresh(self, v, par=False):
        if abs(v) > LIMIT:
            raise Bad('a number in the chain is too large')
        self.uids += 1
        n = Num(v, bool(par), len(self.steps), self.uids)
        n.fresh = True
        return n

    def clear(self, lv):
        for x in lv.xs:
            if isinstance(x, Num):
                x.fresh = False
            elif isinstance(x, Pow):
                if isinstance(x.b, Num):
                    x.b.fresh = False
                else:
                    self.clear(x.b.lv)
            elif isinstance(x, Grp):
                self.clear(x.lv)
            elif isinstance(x, Frac):
                self.clear(x.top)
                self.clear(x.bot)

    @staticmethod
    def next_jux(lv, i):
        return i < len(lv.ops) and lv.ops[i][1]

    def facts(self, lv, i, j):
        """What a sentence may say about the two numbers of an operation: which were found on the way, and when."""
        def one(x):
            same = [y for y in lv.xs if isinstance(y, Num) and y.born == x.born]
            return {'v': x.v, 'born': x.born, 'nth': same.index(x) if x.born is not None and len(same) > 1 else None}
        return {'A': one(lv.xs[i]), 'B': one(lv.xs[j]), 'whole': lv is self.top and len(lv.xs) == 2, 'now': len(self.steps)}

    # ----- writing a line: a list of pieces (tex, value, uid, soft?)
    def row(self, expand=None):
        out, made = [], []
        self.pieces(self.top, out, made, expand)
        return out, made

    def tex(self, lv, expand=None):
        out = []
        self.pieces(lv, out, [], expand)
        return ' '.join(p[0] for p in out)

    def pieces(self, lv, out, made, expand):
        for i, x in enumerate(lv.xs):
            prev = lv.ops[i - 1] if i else None
            if prev and not prev[1]:
                out.append((OPTEX[prev[0]], None, None, False))
            self.operand(x, out, made, i == 0, prev, expand)

    @staticmethod
    def number(x, out, made):
        if x.fresh:
            made.append(len(out))
        out.append((str(x.v), x.v, x.uid, False))

    def operand(self, x, out, made, first, prev, expand):
        jux = bool(prev and prev[1])
        lit = lambda t, soft=False: out.append((t, None, None, soft))
        if isinstance(x, Num):
            par = jux or (x.v < 0 and (x.par or not first))
            if par:
                lit('(', not jux)
            self.number(x, out, made)
            if par:
                lit(')', not jux)
        elif isinstance(x, Pow):
            if x is expand:
                b, wrap = x.b.v, x.neg or bool(prev and prev[0] == '/')
                if x.b.uid is None:                   # a base the problem gave: the usual way of writing the copies
                    t = ''.join('(%d)' % b for _ in range(x.e)) if b < 0 else ' \\cdot '.join([str(b)] * x.e)
                    if wrap:
                        t = '[' + t + ']' if b < 0 else '(' + t + ')'
                    lit(('-' if x.neg else '') + t)
                else:                                 # a base found on the way: each copy can stand for a blank
                    if x.neg:
                        lit('-')
                    if wrap:
                        lit('[')
                    for _ in range(x.e):
                        lit('(')
                        out.append((str(b), b, x.b.uid, False))
                        lit(')')
                    if wrap:
                        lit(']')
                return
            if x.neg:
                lit('-')
            if isinstance(x.b, Num):
                found = x.b.uid is not None           # a base worked out on an earlier line keeps its parentheses beside a blank
                par = jux or x.b.v < 0 or found
                hard = (jux and not x.neg) or found
                if par:
                    lit('(', not hard)
                self.number(x.b, out, made)
                if par:
                    lit(')', not hard)
            else:
                lit('(')
                self.pieces(x.b.lv, out, made, expand)
                lit(')')
            lit('^{%d}' % x.e)
        elif isinstance(x, Grp):
            lit('(')
            self.pieces(x.lv, out, made, expand)
            lit(')')
        elif isinstance(x, Opp):
            lit('-')
            lit('(')
            self.number(x.x, out, made)
            lit(')')
        else:
            lit('\\dfrac{' + self.tex(x.top, expand) + '}{' + self.tex(x.bot, expand) + '}')

    # ----- one step
    def step(self, lv, where):
        r = self.order_site(lv, where)
        if r:
            return r
        xs = lv.xs
        for i, x in enumerate(xs):                    # grouping first, from the left
            if isinstance(x, Grp):
                r = self.step(x.lv, 'paren')
                if is_single(x.lv):
                    v = x.lv.xs[0]
                    n = Num(v.v, v.v < 0 and self.next_jux(lv, i), v.born, v.uid)
                    n.fresh = v.fresh
                    xs[i] = n
                return r
            if isinstance(x, Pow) and isinstance(x.b, Grp):
                r = self.step(x.b.lv, 'paren')
                if is_single(x.b.lv):
                    v = x.b.lv.xs[0]
                    n = Num(v.v, v.v < 0, v.born, v.uid)
                    n.fresh = v.fresh
                    x.b = n
                return r
            if isinstance(x, Frac):
                if not is_single(x.top):
                    return self.step(x.top, 'ftop')
                if not is_single(x.bot):
                    return self.step(x.bot, 'fbot')
            if isinstance(x, Opp):
                v = x.x.v
                xs[i] = self.fresh(-v)
                return {'type': 'neg', 'where': where, 'a': v, 'res': [-v]}
        for i, x in enumerate(xs):                    # then powers
            if isinstance(x, Pow):
                return self.do_pow(lv, i, where)
        for i, x in enumerate(xs):                    # then multiplication and division, from the left
            if isinstance(x, Frac):
                return self.do_frac(lv, i, where)
            if i < len(lv.ops) and lv.ops[i][0] in '*/':
                return self.do_frac(lv, i + 1, where) if isinstance(xs[i + 1], Frac) else self.do_muldiv(lv, i, where)
        return self.do_addsub(lv, where)              # then addition and subtraction

    def order_site(self, lv, where):
        xs, ops = lv.xs, lv.ops
        num = lambda x: isinstance(x, Num)
        if len(ops) >= 2 and ops[0][0] in '+-' and ops[1][0] in '*/' and num(xs[0]) and num(xs[1]):
            a, b, o = xs[0].v, xs[1].v, ops[0][0]
            if self.hit('order'):
                v = a + b if o == '+' else a - b
                xs[0:2] = [self.fresh(v)]
                del ops[0]
                return {'type': 'order', 'where': where, 'o': o, 'a': a, 'b': b, 'res': [v]}
        if len(ops) >= 1 and num(xs[0]) and isinstance(xs[1], Pow) and num(xs[1].b) and not xs[1].neg and not ops[0][1]:
            a, b, o = xs[0].v, xs[1].b.v, ops[0][0]
            v = a + b if o == '+' else a - b if o == '-' else a * b if o == '*' else (a // b if b != 0 and a % b == 0 else None)
            if v is not None and self.hit('order'):
                xs[1].b = self.fresh(v, v < 0)
                del xs[0]
                del ops[0]
                return {'type': 'order', 'where': where, 'o': o, 'a': a, 'b': b, 'res': [v]}
        if all(num(x) for x in xs):
            i = 0
            while i < len(ops) and ops[i][0] not in '*/':
                i += 1
            if i < len(ops) and ops[i][0] == '/' and i + 1 < len(ops) and ops[i + 1][0] == '*':
                a, b = xs[i + 1].v, xs[i + 2].v
                v = a * b
                if v != 0 and xs[i].v % v == 0 and self.hit('order'):
                    xs[i + 1:i + 3] = [self.fresh(v)]
                    del ops[i + 1]
                    return {'type': 'order', 'where': where, 'o': '*', 'a': a, 'b': b, 'res': [v]}
            if len(ops) >= 2 and all(o[0] in '+-' for o in ops) and ops[0][0] == '-' and ops[1][0] == '+':
                a, b = xs[1].v, xs[2].v
                if self.hit('order'):
                    xs[1:3] = [self.fresh(a + b)]
                    del ops[1]
                    return {'type': 'order', 'where': where, 'o': '+', 'a': a, 'b': b, 'res': [a + b]}
        return None

    def do_pow(self, lv, i, where):
        x = lv.xs[i]
        b, e = x.b.v, x.e
        val = (-1 if x.neg else 1) * b ** e
        reason = self.once(('pow', lv.ops[i - 1][0])) if i > 0 else None
        info = {'type': 'pow', 'where': where, 'b': b, 'e': e, 'neg': x.neg, 'reason': reason, 'work': self.row(x)[0],
                'base_born': x.b.born, 'now': len(self.steps)}
        if e % 2 == 0 and (x.neg or b < 0) and self.hit('negPow'):
            val = -val
        elif e % 2 == 1 and b < 0 and not x.neg and self.hit('prodSign'):
            val = -val
        elif b * e != b ** e and self.hit('powMul'):
            val = (-1 if x.neg else 1) * b * e
        lv.xs[i] = self.fresh(val)
        info['res'] = [val]
        return info

    def do_muldiv(self, lv, i, where):
        A, B, o = lv.xs[i], lv.xs[i + 1], lv.ops[i][0]
        a, b = A.v, B.v
        val = a * b if o == '*' else exact_div(a, b)
        nxt = lv.ops[i + 1] if i + 1 < len(lv.ops) else None
        reason = None
        if i > 0 and lv.ops[i - 1][0] in '+-':
            reason = self.once(('md', o, lv.ops[i - 1][0]))
        elif nxt and nxt[0] in '*/' and nxt[0] != o:
            reason = self.once(('mdltr',))
        info = {'type': 'mul' if o == '*' else 'quot', 'where': where, 'o': o, 'a': a, 'b': b, 'reason': reason}
        info.update(self.facts(lv, i, i + 1))
        if val != 0 and (a < 0 or b < 0) and self.hit('prodSign'):
            val = -val
        lv.xs[i:i + 2] = [self.fresh(val, val < 0 and A.par and self.next_jux(lv, i + 1))]
        del lv.ops[i]
        info['res'] = [val]
        return info

    def do_frac(self, lv, i, where):
        x = lv.xs[i]
        a, b = x.top.xs[0].v, x.bot.xs[0].v
        val = exact_div(a, b)
        info = {'type': 'quot', 'where': where, 'o': '/', 'a': a, 'b': b, 'reason': ('bar',), 'bar': True}
        if val != 0 and (a < 0 or b < 0) and self.hit('prodSign'):
            val = -val
        lv.xs[i] = self.fresh(val)
        info['res'] = [val]
        return info

    @staticmethod
    def needs_opp(lv):
        acc = lv.xs[0].v
        for (o, _), x in zip(lv.ops, lv.xs[1:]):
            if o == '+':
                acc += x.v
            else:
                if acc < 0 or x.v < 0 or acc - x.v < 0:
                    return True
                acc -= x.v
        return False

    def do_addsub(self, lv, where):
        xs, ops = lv.xs, lv.ops
        a, b = xs[0].v, xs[1].v
        if not self.needs_opp(lv):
            if ops[0][0] == '-':
                reason = self.once(('asltr',)) if len(ops) > 1 and ops[1][0] == '+' else None
                info = {'type': 'sub', 'where': where, 'o': '-', 'a': a, 'b': b, 'reason': reason, 'res': [a - b]}
                info.update(self.facts(lv, 0, 1))
                xs[0:2] = [self.fresh(a - b)]
                del ops[0]
                return info
            val = a + b
            info = {'type': 'add', 'where': where, 'o': '+', 'a': a, 'b': b, 'reason': None}
            info.update(self.facts(lv, 0, 1))
            if a < 0 and b < 0:
                if self.hit('twoNeg'):
                    val = -val
            elif a * b < 0 and abs(a) != abs(b):
                size = abs(a) + abs(b)
                if self.hit('sumSign'):
                    val = size
                elif self.hit('sumSign'):
                    val = -size
                elif self.hit('sumSign'):
                    val = -val
            xs[0:2] = [self.fresh(val)]
            del ops[0]
            info['res'] = [val]
            return info
        n, res = sum(1 for o in ops if o[0] == '-'), []
        for j, o in enumerate(ops):
            if o[0] != '-':
                continue
            b = xs[j + 1].v
            res.append(-b)
            if b < 0 and self.hit('subNeg'):          # a - (-b) left as a - b
                xs[j + 1] = self.fresh(-b)
                continue
            ops[j] = ['+', False]
            xs[j + 1] = self.fresh(-b)
        return {'type': 'opp', 'where': where, 'n': n, 'res': res}

    def shape(self):
        return '>'.join(s['type'] for s in self.steps) + '|one'


WRITER = Twin.__new__(Twin)                      # writes a line without working anything out


def injections(tree, base):
    """Every way one named mistake can be made in a problem: (key, at, the chain it leads to)."""
    out = []
    for key in VALUE_KEYS:
        n = base.sites.get(key, 0)
        for at in list(range(n)) + (['all'] if n > 1 else []):
            try:
                r = Twin(tree, {'key': key, 'at': at})
            except Bad:
                continue
            if r.at is not None:
                out.append((key, at, r))
    return out


def mistake_answers(tree, base, runs=None):
    out = []

    def add(key, at, value):
        if value != base.value and all(o[2] != value for o in out):
            out.append((key, at, value))
    for key, at, r in (runs if runs is not None else injections(tree, base)):
        add(key, at, r.value)
    if base.value != 0:
        add('opposite', 0, -base.value)
    return out


def skeleton(line):
    return ' '.join('#' if p[1] is not None else p[0] for p in line if not p[3])


def blank_wrongs(tree, base, step, idx, runs):
    st = base.steps[step]
    piece = st['line'][idx]
    value = piece[1]
    nums = [p for p in st['line'] if p[1] is not None]
    nth, shape, out = nums.index(piece), skeleton(st['line']), []

    def add(key, val):
        if val != value and all(o[1] != val for o in out):
            out.append((key, val))
    for key, at, r in runs:
        if at == 'all' or r.at > step or step >= len(r.steps) or skeleton(r.steps[step]['line']) != shape:
            continue
        add(key, [p for p in r.steps[step]['line'] if p[1] is not None][nth][1])
    if st['type'] == 'opp' and value > 0:
        add('subNeg', -value)
    if value != 0:
        add('opposite', -value)
    return out


# =========================================================================================================
# 4. the sentence over each line, read back into what it claims
# =========================================================================================================
WHERE = {'top': '', 'paren': 'Inside the parentheses, ', 'ftop': 'On top of the fraction bar, ', 'fbot': 'Under the fraction bar, '}
OPNAME = {'+': 'addition', '-': 'subtraction', '*': 'multiplication', '/': 'division'}
OPSIGN = {v: k for k, v in OPNAME.items()}
COUNT_WORD = {2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six'}
NTH = ['first', 'second', 'third', 'fourth']
GOALS = {'pow': 'Work out the power.', 'mul': 'Multiply.', 'quot': 'Divide.', 'add': 'Add.', 'sub': 'Subtract.', 'neg': 'Take the opposite.'}
INT = r'\$(-?\d+)\$'
SIGNS_TAIL = ' Look at the two signs, then use the rule for adding that fits them.'
COUNT_TAIL = ' Count the negatives to find the sign.'


def split_lead(text):
    """Takes the place and the reason for the order off the front of a sentence."""
    where = 'top'
    for k, pre in WHERE.items():
        if pre and text.startswith(pre):
            where, text = k, text[len(pre):]
            text = text[0].upper() + text[1:]
    reason = None
    m = re.match(r'Powers come before (addition|subtraction|multiplication|division)\. ', text)
    if m:
        reason = ('pow', OPSIGN[m.group(1)])
    else:
        m = re.match(r'(Multiplication|Division) comes before (addition|subtraction)\. ', text)
        if m:
            reason = ('md', OPSIGN[m.group(1).lower()], OPSIGN[m.group(2)])
        else:
            m = re.match(r'Multiplication and division go from left to right\. ', text)
            if m:
                reason = ('mdltr',)
            else:
                m = re.match(r'Addition and subtraction go from left to right\. ', text)
                if m:
                    reason = ('asltr',)
                else:
                    m = re.match(r'The fraction bar means division\. ', text)
                    if m:
                        reason = ('bar',)
    if m:
        text = text[m.end():]
        text = text[0].upper() + text[1:]
    return where, reason, text


def read_move(move):
    """A full sentence over a line, as a record of what it says.  A sentence in another form is refused."""
    where, reason, t = split_lead(move)
    out = {'where': where, 'reason': reason}
    m = re.match(r'Add %s and %s\.(.*)$' % (INT, INT), t)
    if m:
        tail = {'': None, ' Both are negative, so add the sizes and keep the negative sign.': 'both',
                ' The signs differ, so subtract the sizes and keep the sign of the number with the larger size.': 'differ',
                ' The two numbers are opposites, so their sum is $0$.': 'opposites'}
        if m.group(3) not in tail:
            raise Bad('an addition sentence in another form: ' + move)
        out.update(kind='add', a=int(m.group(1)), b=int(m.group(2)), rule=tail[m.group(3)])
        return out
    m = re.match(r'Subtract %s from %s\.$' % (INT, INT), t)
    if m:
        out.update(kind='sub', a=int(m.group(2)), b=int(m.group(1)))
        return out
    m = re.match(r'(Multiply) %s and %s\.(.*)$' % (INT, INT), t) or re.match(r'(Divide) %s by %s\.(.*)$' % (INT, INT), t)
    if m:
        word = 'product' if m.group(1) == 'Multiply' else 'quotient'
        tail = {'': None, ' The signs differ, so the %s is negative.' % word: 'differ', ' The signs match, so the %s is positive.' % word: 'match'}
        if m.group(4) not in tail:
            raise Bad('a sign sentence in another form: ' + move)
        out.update(kind='mul' if word == 'product' else 'quot', a=int(m.group(2)), b=int(m.group(3)), rule=tail[m.group(4)])
        return out
    m = re.match(r'Work out the power: \$(\d+)\^\{(\d)\}\$ means (\w+) copies of \$(\d+)\$ multiplied together\.$', t)
    if m:
        out.update(kind='pow', form='plain', b=int(m.group(1)), e=int(m.group(2)), copies=m.group(3), b2=int(m.group(4)))
        return out
    m = re.match(r'Work out the power\. The exponent applies to \$(\d+)\$ only, so \$(\d+)\^\{(\d)\}\$ means (\w+) copies of \$(\d+)\$ multiplied together, and the negative sign stays in front\.$', t)
    if m:
        if len({m.group(1), m.group(2), m.group(5)}) != 1:
            raise Bad('the base is named three ways: ' + move)
        out.update(kind='pow', form='front', b=int(m.group(1)), e=int(m.group(3)), copies=m.group(4), b2=int(m.group(5)))
        return out
    m = re.match(r'Work out the power\. The parentheses make \$(-\d+)\$ the base, so \$\((-\d+)\)\^\{(\d)\}\$ means (\w+) copies of \$(-\d+)\$ multiplied together\. '
                 r'(\w+) negatives multiply to a (negative|positive)\.( The negative sign in front stays in front\.)?$', t)
    if m:
        if len({m.group(1), m.group(2), m.group(5)}) != 1:
            raise Bad('the base is named three ways: ' + move)
        out.update(kind='pow', form='paren', b=int(m.group(1)), e=int(m.group(3)), copies=m.group(4), b2=int(m.group(5)),
                   count=m.group(6), sign=m.group(7), front=bool(m.group(8)))
        return out
    m = re.match(r'Rewrite (the|each) subtraction as adding the opposite\.$', t)
    if m:
        out.update(kind='opp', each=m.group(1) == 'each')
        return out
    m = re.match(r'Take the opposite of %s\.$' % INT, t)
    if m:
        out.update(kind='neg', a=int(m.group(1)))
        return out
    raise Bad('a sentence in a form this checker does not know: ' + move)


def move_problems(st, tw, injected):
    """Compares the sentence over a line with what the second model did on that line."""
    bad = []
    try:
        r = read_move(st['move'])
    except Bad as e:
        return [str(e)]
    if r['where'] != tw['where']:
        bad.append('the sentence places the move %r, the move is %r' % (r['where'], tw['where']))
    kind = tw['type']
    if kind == 'order':                               # a wrong order: the sentence is the plain move the student made
        want = {'+': 'add', '-': 'sub', '*': 'mul', '/': 'quot'}[tw['o']]
        if r['kind'] != want or (r['a'], r['b']) != (tw['a'], tw['b']) or r['reason'] or r.get('rule'):
            bad.append('the sentence of a wrong-order line should be the plain move')
        return bad
    if r['kind'] != kind:
        return bad + ['the sentence is about %s, the move is %s' % (r['kind'], kind)]
    if r['reason'] != tw.get('reason'):
        bad.append('the reason for the order reads %r, expected %r' % (r['reason'], tw.get('reason')))
    if kind in ('add', 'sub', 'mul', 'quot'):
        a, b = tw['a'], tw['b']
        if (r['a'], r['b']) != (a, b):
            bad.append('the sentence names %s and %s, the move uses %s and %s' % (r['a'], r['b'], a, b))
        if kind == 'add':
            rule = 'both' if a < 0 and b < 0 else ('opposites' if abs(a) == abs(b) else 'differ') if a * b < 0 else None
            if r['rule'] != rule:
                bad.append('the rule for the sum of %s and %s reads %r, expected %r' % (a, b, r['rule'], rule))
        if kind in ('mul', 'quot'):
            rule = None if a == 0 or b == 0 or (a > 0 and b > 0) else 'differ' if (a < 0) != (b < 0) else 'match'
            if r['rule'] != rule:
                bad.append('the sign rule for %s and %s reads %r, expected %r' % (a, b, r['rule'], rule))
    elif kind == 'pow':
        b, e = tw['b'], tw['e']
        form = 'paren' if b < 0 else 'front' if tw['neg'] else 'plain'
        if r['form'] != form or r['b'] != b or r['b2'] != b or r['e'] != e or r['copies'] != COUNT_WORD[e]:
            bad.append('the power sentence does not match the power (%s, exponent %s)' % (b, e))
        if form == 'paren':
            if r.get('count') != COUNT_WORD[e].capitalize() or r.get('sign') != ('negative' if e % 2 else 'positive') or r.get('front') != tw['neg']:
                bad.append('the sign of the power is described the wrong way')
            if (b ** e < 0) != (r.get('sign') == 'negative'):
                bad.append('the sentence gives the power the wrong sign')
    elif kind == 'opp':
        if r['each'] != (tw['n'] > 1):
            bad.append('"the subtraction" or "each subtraction" does not match the number of subtractions (%d)' % tw['n'])
    elif kind == 'neg':
        if r['a'] != tw['a']:
            bad.append('the sentence takes the opposite of %s, the line has %s' % (r['a'], tw['a']))
    return bad


def lead(where, text):
    pre = WHERE[where]
    return pre + text[0].lower() + text[1:] if pre else text


def reason_text(reason):
    if reason is None:
        return ''
    if reason[0] == 'pow':
        return 'Powers come before %s. ' % OPNAME[reason[1]]
    if reason[0] == 'md':
        return '%s comes before %s. ' % (OPNAME[reason[1]].capitalize(), OPNAME[reason[2]])
    return {'mdltr': 'Multiplication and division go from left to right. ', 'asltr': 'Addition and subtraction go from left to right. ',
            'bar': 'The fraction bar means division. '}[reason[0]]


def plain_move(o, a, b):
    return {'+': 'Add $%d$ and $%d$.' % (a, b), '-': 'Subtract $%d$ from $%d$.' % (b, a),
            '*': 'Multiply $%d$ and $%d$.' % (a, b), '/': 'Divide $%d$ by $%d$.' % (a, b)}[o]


def label_problems(st, tw):
    """The three shorter labels of a line: the one Find the Mistake prints, the Quick Check one and the faded one."""
    bad, kind, where = [], tw['type'], tw['where']
    # Find the Mistake: the move without the rule for the sign, which would give a wrong line away
    if kind in ('add', 'mul', 'quot'):
        want = lead(where, reason_text(tw.get('reason')) + plain_move(tw['o'], tw['a'], tw['b']))
    elif kind == 'pow':
        want = lead(where, reason_text(tw['reason']) + 'Work out the power.')
    elif kind == 'opp':
        want = lead(where, 'Rewrite each subtraction.' if tw['n'] > 1 else 'Rewrite the subtraction.')
    else:
        want = st['move']
    if st['plain'] != want:
        bad.append('the Find the Mistake label reads "%s", expected "%s"' % (st['plain'], want))
    if re.search(r'negative|positive|signs|sizes', st['plain']) and kind != 'pow':
        bad.append('the Find the Mistake label says how the sign comes out: "%s"' % st['plain'])
    # Quick Check: the name of the move only
    want = st['move'] if kind in ('order', 'opp') else lead(where, GOALS[kind])
    if st['goal'] != want:
        bad.append('the Quick Check label reads "%s", expected "%s"' % (st['goal'], want))
    # a faded example: a number found on the way is not named, and neither is its sign
    fade = st['fade']
    found = [tw[k] for k in ('A', 'B') if k in tw and tw[k]['born'] is not None] if kind in ('add', 'sub', 'mul', 'quot') else []
    base_found = kind == 'pow' and tw['base_born'] is not None
    expect = (bool(found) or base_found) and where in ('top', 'paren') and not tw.get('bar')
    if bool(fade) != expect:
        bad.append('the faded label is %s, and the line %s a number found on the way' % ('given' if fade else 'missing', 'uses' if expect else 'does not use'))
    if fade and expect:
        w2, r2, t = split_lead(fade)
        if w2 != where or r2 != tw.get('reason'):
            bad.append('the faded label starts another way than the full sentence: "%s"' % fade)
        now = tw['now']

        def who(x):
            if x['born'] is None:
                return '$%d$' % x['v']
            return 'the %snumber you %s' % ('' if x['nth'] is None else NTH[x['nth']] + ' ', 'just found' if x['born'] == now - 1 else 'found earlier')
        if kind == 'pow':
            want = 'Work out the power. Its base is %s, so multiply %s copies of that number together.%s' % (
                'the number you just found' if tw['base_born'] == now - 1 else 'the number you found earlier', COUNT_WORD[tw['e']],
                ' The negative sign in front stays in front.' if tw['neg'] else '')
        else:
            A, B, both = tw['A'], tw['B'], len(found) == 2
            two = 'the two numbers on the line above' if tw['whole'] else 'the two numbers you found'
            if kind == 'add':
                want = ('Add %s.' % two if both else 'Add %s and %s.' % (who(A), who(B))) + SIGNS_TAIL
            elif kind == 'sub':
                want = (('Subtract the second number on the line above from the first.' if tw['whole'] else 'Subtract the second number you found from the first.')
                        if both else 'Subtract %s from %s.' % (who(B), who(A)))
            elif kind == 'mul':
                want = ('Multiply %s.' % two if both else 'Multiply %s and %s.' % (who(A), who(B))) + COUNT_TAIL
            else:
                want = (('Divide the first number on the line above by the second.' if tw['whole'] else 'Divide the first number you found by the second.')
                        if both else 'Divide %s by %s.' % (who(A), who(B))) + COUNT_TAIL
        if t != want:
            bad.append('the faded label reads "%s", expected "%s"' % (t, want))
        for x in found:
            if '$%d$' % x['v'] in t and not any(y['born'] is None and y['v'] == x['v'] for y in (tw['A'], tw['B'])):
                bad.append('the faded label names %s, a number the student was asked to find' % x['v'])
    return bad


# =========================================================================================================
# 5. one problem, checked every way
# =========================================================================================================
def pieces_of(row):
    return [(p['t'], p.get('v'), p.get('u'), bool(p.get('s'))) for p in row['pieces']]


def same_chain(model, tw, what, bad):
    """The page's chain against the second model's: every line, piece by piece."""
    if pieces_of(model['start']) != tw.start:
        bad.append('%s: the first line is written "%s", expected "%s"' % (what, model['start']['tex'], ' '.join(p[0] for p in tw.start)))
    if [s['type'] for s in model['steps']] != [s['type'] for s in tw.steps]:
        bad.append('%s: the moves are %s, expected %s' % (what, '>'.join(s['type'] for s in model['steps']), '>'.join(s['type'] for s in tw.steps)))
        return False
    for i, (ms, ts) in enumerate(zip(model['steps'], tw.steps)):
        if pieces_of(ms['res']) != ts['line']:
            bad.append('%s: line %d is written "%s", expected "%s"' % (what, i + 1, ms['res']['tex'], ' '.join(p[0] for p in ts['line'])))
        if ms['res']['made'] != ts['made']:
            bad.append('%s: line %d marks places %s as new, expected %s' % (what, i + 1, ms['res']['made'], ts['made']))
        if (ms['work'] is None) != ('work' not in ts) or (ms['work'] and pieces_of(ms['work']) != ts['work']):
            bad.append('%s: the written-out power over line %d is "%s", expected "%s"' % (
                what, i + 1, ms['work'] and ms['work']['tex'], ' '.join(p[0] for p in ts['work']) if 'work' in ts else None))
        if sorted(ts['line'][k][1] for k in ts['made']) != sorted(ts['res']) and ts['type'] != 'opp' and ts['where'] in ('top', 'paren'):
            bad.append('%s: line %d should show the number its move produced (%s)' % (what, i + 1, ts['res']))
    if model['value'] != tw.value:
        bad.append('%s: the chain ends at %s, expected %s' % (what, model['value'], tw.value))
    return True


def check_problem(pid, p, deep):
    """Everything the page says about one problem.  Gives a list of what is off."""
    bad, src = [], p['src']
    try:
        tree = read_src(src)
        truth = value_of(tree)
        base = Twin(tree)
    except Bad as e:
        return ['this checker cannot work the problem out: %s' % e], None
    try:
        if sympy_value(src) != truth:
            bad.append('sympy gives %s, exact arithmetic gives %s' % (sympy_value(src), truth))
    except Exception as e:
        bad.append('sympy could not confirm the answer: %s' % e)
    if base.value != truth:
        bad.append('worked one operation at a time the value is %s, all at once it is %s' % (base.value, truth))
    if p['value'] != truth or p['answerTex'] != str(truth):
        bad.append('the page gives the answer %s (printed %s), the value is %s' % (p['value'], p['answerTex'], truth))
    if squash(p['stem']) != squash(base.tex(tree)):
        bad.append('the problem is printed "%s", expected "%s"' % (p['stem'], base.tex(tree)))
    if p['shape'] != base.shape():
        bad.append('the page lists the moves %s, expected %s' % (p['shape'], base.shape()))
    # every printed line has the value of the answer, read from the line itself
    try:
        if tex_value(p['stem']) != truth:
            bad.append('the problem as printed has the value %s, not %s' % (tex_value(p['stem']), truth))
        for i, st in enumerate(p['steps']):
            for row, name in ((st['work'], 'the written-out power over line'), (st['res'], 'line')):
                if row and tex_value(row['tex']) != truth:
                    bad.append('%s %d, "%s", has the value %s, not %s' % (name, i + 1, row['tex'], tex_value(row['tex']), truth))
        if p['steps'] and squash(p['steps'][-1]['res']['tex']) != str(truth):
            bad.append('the last line is "%s", not the answer' % p['steps'][-1]['res']['tex'])
    except Bad as e:
        bad.append('a printed line cannot be read: %s' % e)
    if same_chain(p, base, 'the chain', bad):
        for i, (ms, ts) in enumerate(zip(p['steps'], base.steps)):
            for b in move_problems(ms, ts, False) + label_problems(ms, ts):
                bad.append('line %d: %s' % (i + 1, b))
            # one operation per line: the numbers the move names are on the line above it
            above = p['steps'][i - 1]['res'] if i else p['start']
            if ts['type'] in ('add', 'sub', 'mul', 'quot') and not ts.get('bar') and ts['where'] in ('top', 'paren'):
                have = [q['v'] for q in above['pieces'] if 'v' in q]
                if any(have.count(x) < [ts['a'], ts['b']].count(x) for x in (ts['a'], ts['b'])):
                    bad.append('line %d: the move uses %s and %s, which are not both on the line above' % (i + 1, ts['a'], ts['b']))
    if p['sites'] != base.sites:
        bad.append('the places where a mistake can be made are counted %s, expected %s' % (p['sites'], base.sites))
    # the answers that named mistakes produce
    runs = injections(tree, base)
    want = mistake_answers(tree, base, runs)
    got = [(m['key'], m['at'], m['value']) for m in p['mistakes']]
    if got != want:
        bad.append('the mistake answers are %s, expected %s' % (got, want))
    for key, at, v in got:
        if v == truth:
            bad.append('the mistake %s gives the right answer' % key)
    if deep and 'runs' in p:
        mine = {(k, a): r for k, a, r in runs}
        for run in p['runs']:
            k = (run['key'], run['at'])
            if 'error' in run:
                if k in mine:
                    bad.append('the page could not make the mistake %s at place %s (%s)' % (k[0], k[1], run['error']))
                continue
            if k not in mine:
                if run['chain']['injectedAt'] is not None:
                    bad.append('the page makes the mistake %s at place %s, which this checker does not find' % k)
                continue
            r, c = mine[k], run['chain']
            if c['injectedAt'] != r.at:
                bad.append('mistake %s at place %s: made on line %s, expected line %s' % (k[0], k[1], c['injectedAt'], r.at))
            if same_chain(c, r, 'mistake %s at place %s' % k, bad) and k[1] != 'all':
                try:
                    for i, st in enumerate(c['steps']):
                        v = tex_value(st['res']['tex'])
                        if i < r.at and v != truth:
                            bad.append('mistake %s at place %s: line %d comes before the mistake and has the value %s' % (k[0], k[1], i + 1, v))
                        if i >= r.at and v != r.value and 'bar' not in r.steps[i] and r.steps[i]['where'] not in ('ftop', 'fbot'):
                            bad.append('mistake %s at place %s: line %d does not follow from the wrong line (%s, the chain ends at %s)' % (k[0], k[1], i + 1, v, r.value))
                except Bad as e:
                    bad.append('mistake %s at place %s: a line cannot be read: %s' % (k[0], k[1], e))
                for i, (ms, ts) in enumerate(zip(c['steps'], r.steps)):
                    for b in move_problems(ms, ts, True) + label_problems(ms, ts):
                        bad.append('mistake %s at place %s, line %d: %s' % (k[0], k[1], i + 1, b))
    return bad, (tree, base, runs)


# =========================================================================================================
# 6. typed answers: the values are written out here by hand; the page's reader has to agree with every one
# =========================================================================================================
TYPED_READS = [
    ('5', 5), ('-5', -5), ('\u22125', -5), (' 12 ', 12), ('+5', 5), ('(5)', 5), ('(-8)', -8), ('( -8 )', -8), ('- 8', -8),
    ('1,000', 1000), ('12,345', 12345), ('5.0', 5), ('0', 0), ('-0', 0), ('5.5', (11, 2)), ('.5', (1, 2)),
    # not one number: working it out is the exercise, so none of these is read
    ('-4 + 9', None), ('2 + 3', None), ('8/2', None), ('-12/3', None), ('(-3)(-3)', None), ('3^2', None), ('3*4', None),
    ('x = 5', None), ('= 5', None), ('five', None), ('', None), ('  ', None), ('(5', None), ('5)', None), ('--5', None),
    ('5-', None), ('2 1/2', None), ('1e3', None), ('1,00', None), ('-(8)', None), ('1 2', None), ('5 -', None), ('-', None),
]
TYPED_MATCHES = [
    ('5', 5, True), ('5.0', 5, True), ('(5)', 5, True), ('+5', 5, True), ('-5', 5, False), ('5.5', 5, False), ('4.9995', 5, False),
    ('5.0004', 5, False), ('6', 5, False), ('', 5, False), ('2 + 3', 5, False), ('10/2', 5, False),
    ('-7', -7, True), ('\u22127', -7, True), ('(-7)', -7, True), ('7', -7, False), ('-7.0', -7, True), ('- 7', -7, True),
    ('0', 0, True), ('-0', 0, True), ('1,000', 1000, True), ('1000', 1000, True), ('100', 1000, False),
]
# texts outside the short form (the page's reader has to refuse each one) and texts inside it
BAD_TEXTS = ['3 + -8', '3 * -4', '2 - -5', '-(3)', '-(2 + 3)', '(3)', '(3) + 4', '4 + (3)', '2^7', '2^1', '(3)^2', '8 / 2(3)', '3 +', '+ 3',
             '4', '-4', '(-4)', '2 ^ 2 ^ 2', '2(3', 'frac(6, 3', 'frac(6)', '-frac(6, 3)', '3 x 4', '3,4', '2^', '()', '5 5', '2^-2', '3 - (4', 'a + 1']
GOOD_TEXTS = ['3 + (-8)', '-(-3)', '-(-3) + 5', '2(3)', '(-2)(3)', '2(3)(-4)', '-3^2', '(-3)^2', '-(-3)^2', '8 / 2 * 3', 'frac(6, 3)', 'frac(6 + 3 * 4, 2 - 5)',
              '20 - 3(2 - 4)^2', '(2 + 3)(4 - 6)', '2(3 - 5)^2', '3 * (-4)', '12 / (-3)', '(-2)^3 + 4^2', '5 - (-5)', '2 * 3^2', '3(4^2)', '4 + 2^6']


# =========================================================================================================
# 7. the sheet
# =========================================================================================================
def formulas(text):
    return re.findall(r'\$([^$]+)\$', text)


def all_text(C):
    """Every sentence the content file holds, for the formula and wording checks."""
    out = []

    def walk(x):
        if isinstance(x, str):
            out.append(x)
        elif isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                walk(v)
    walk([C.WHY, [(q['prompt'], q['steps']) for q in C.PREREQ], C.SEE,
          [[ln[k] for k in ('intro', 'steps', 'note', 'mistakes')] for ln in C.LEARN],
          [[w[k] for k in ('story', 'setup', 'answer')] for w in C.WORD['items']], [v[1:] for v in C.MISTAKES.values()], getattr(C, 'TEXT', {})])
    return out


PRODUCT_STEPS = {'mul': 'product', 'quot': 'quotient', 'pow': 'power, and a power is a product'}


def too_close(c, tree, base, tw):
    """Why a choice that is not the item's mistake could still be said of its wrong line, or None.

    Two of the sentences a student chooses from are wider than the one number the model makes for them.
    "The sign of a product or a quotient was reversed" fits any product, quotient or power whose sign is turned
    around, and "the sign or the size of the sum is off" fits any wrong sum of a positive and a negative."""
    at = tw.at
    right, wrong = base.steps[at]['line'], tw.steps[at]['line']
    above = base.steps[at - 1]['line'] if at else base.start
    if c == 'prodSign':
        kind = base.steps[at]['type']
        if kind in PRODUCT_STEPS and len(right) == len(wrong):
            diff = [(a[1], b[1]) for a, b in zip(right, wrong) if a[:2] != b[:2]]
            if diff and all(a is not None and b is not None and a == -b for a, b in diff):
                return 'that line turns around the sign of a %s' % PRODUCT_STEPS[kind]
        made = {st['line'][m][2] for st in base.steps[:at] if st['type'] in PRODUCT_STEPS for m in st['made']}
        shown = [q[1] for q in wrong if q[1] is not None]
        for q in above:
            if q[2] in made and q[1] and -q[1] in shown and q[1] not in shown:
                return 'the line above has the product $%d$, and the wrong line shows $%d$' % (q[1], -q[1])
    if c == 'sumSign' and base.steps[at]['type'] == 'add' and tw.steps[at]['type'] == 'add':
        try:
            if Twin(tree, {'key': 'sumSign', 'step': at}).at == at:
                return 'that line is a wrong sum of a positive and a negative'
        except Bad:
            pass
    return None


# ---- sentences that say how a sign comes out ----------------------------------------------------------------
def sign_set(case):
    """The signs a case can come out with, worked out here over many numbers."""
    def sg(v):
        return 'positive' if v > 0 else 'negative' if v < 0 else 'zero'
    pos = list(range(1, 13))
    neg = [-k for k in pos]
    both = neg + pos
    if case == 'add --':
        return {sg(a + b) for a in neg for b in neg}
    if case in ('mul --', 'div --', 'muldiv --', 'muldiv same', 'muldiv diff'):
        pairs = [(a, b) for a in both for b in both]
        if case.endswith('--'):
            pairs = [(a, b) for a, b in pairs if a < 0 and b < 0]
        elif case.endswith('same'):
            pairs = [(a, b) for a, b in pairs if (a < 0) == (b < 0)]
        else:
            pairs = [(a, b) for a, b in pairs if (a < 0) != (b < 0)]
        out = set()
        if not case.startswith('div'):
            out |= {sg(a * b) for a, b in pairs}
        if not case.startswith('mul '):
            out |= {sg(Fr(a, b)) for a, b in pairs}
        return out
    if case in ('count even', 'count odd'):
        import itertools
        out = set()
        for k in (2, 3, 4):
            for xs in itertools.product([-3, -2, -1, 1, 2, 3], repeat=k):
                if sum(x < 0 for x in xs) % 2 == (case == 'count odd'):
                    v = 1
                    for x in xs:
                        v *= x
                    out.add(sg(v))
        return out
    if case in ('pow even', 'pow odd'):
        return {sg(b ** e) for b in neg for e in range(2, 7) if e % 2 == (case == 'pow odd')}
    if case == 'opp -':
        return {sg(-a) for a in neg}
    if case == 'dist':
        return {sg(abs(a)) for a in range(-12, 13)}
    if case.startswith('value '):
        src = case[6:].strip()
        return {sg(int(src) if re.fullmatch(r'-?\d+', src) else value_of(read_src(src)))}
    raise Bad('no case named "%s"' % case)


SIGN_WORD = re.compile(r'\b(never\s+|not\s+)?(?:a\s+)?(positive|negative)\b')
SIGN_SPOT = re.compile(r'\b(?:is|are|gives?|makes?|comes? out|came out|made|given)\s+(?:never\s+|not\s+)?(?:a\s+)?(positive|negative)\b'
                       r'|\b(positive|negative)\s+(?:result|product|quotient|sum)\b')


def check_sign_rules(C, text):
    """Every sentence of the lesson that says how a sign comes out is listed in SIGN_RULES with its case, and is true of it
    (or, for a mistake the text shows, false of it)."""
    rules = getattr(C, 'SIGN_RULES', [])
    low = '\n'.join(text).lower()
    for words, case, true in rules:
        if words.lower() not in low:
            fail('SIGN_RULES: the words "%s" are not in the lesson; the sentence changed and has to be checked again' % words)
            continue
        if case == 'none':
            continue
        found = SIGN_WORD.findall(re.sub(r'\$[^$]*\$', ' ', words))
        if not found:
            fail('SIGN_RULES: the words "%s" do not say positive or negative' % words)
            continue
        never, word = bool(found[-1][0]), found[-1][1]
        try:
            signs = sign_set(case)
        except Bad as e:
            fail('SIGN_RULES: "%s": %s' % (words, e))
            continue
        holds = (word not in signs) if never else (signs == {word})
        if holds != bool(true):
            fail('SIGN_RULES: "%s" is listed as %s, and the case "%s" comes out %s' % (words, 'a rule' if true else 'a mistake', case, ' or '.join(sorted(signs))))
    n = 0
    for t in text:
        for sent in re.split(r'(?<=[.?:])\s+', t):
            spots = {m.start(1) if m.group(1) else m.start(2) for m in SIGN_SPOT.finditer(re.sub(r'\$[^$]*\$', lambda m: ' ' * len(m.group(0)), sent))}
            if not spots:
                continue
            n += 1
            have = {w.lower() for w, _, _ in rules if w.lower() in sent.lower()}
            if len(have) < len(spots):
                fail('the sentence "%s" says how a sign comes out %d time(s), and SIGN_RULES lists %d of them' % (sent[:160], len(spots), len(have)))
    return n, len(rules)


def check_word(C, D, P):
    items = C.WORD['items']
    tabs = [ln['tab'] for ln in C.LEARN]
    tab_of = {k: tab for k, _, _, tab, _ in C.SKILLS}
    got_tabs = [tab_of[w['skill']] for w in items]
    if got_tabs != [t for t in tabs for _ in range(2)]:
        fail('Word Problems should hold two stories for each skill tab, in the order of the tabs (now %s)' % got_tabs)
    if C.WORD['mode'] != 'one':
        fail('Word Problems on this sheet have a number as the answer: set mode to "one"')
    for i, w in enumerate(items):
        qid = 'word-%d' % (i + 1)
        tree = read_src(w['src'])
        truth, base = value_of(tree), Twin(tree)
        if w.get('let'):
            fail('%s: a story on this sheet has no "let" line (there is no unknown to name)' % qid)
        if not w['label'] or w['label'].rstrip()[-1] in '.:?':
            fail('%s: the label names the answer, without a period or a colon ("%s")' % (qid, w['label']))
        if not w['story'].rstrip().endswith('?'):
            fail('%s: the story should end with its question' % qid)
        # the story's numbers are the numbers of the expression, each once
        story = []
        for f in formulas(w['story']):
            if not re.match(r'^-?\d+$', f):
                fail('%s: the story holds the formula $%s$; a story has plain numbers only' % (qid, f))
            else:
                story.append(int(f))
        for word, n in w.get('words', {}).items():
            if not re.search(r'\b%s\b' % re.escape(word), w['story']):
                fail('%s: "words" lists "%s", which the story does not say' % (qid, word))
            story.append(n)
        want = numbers_in(tree)
        if sorted(story) != sorted(want):
            fail('%s: the story has the numbers %s and the expression has %s' % (qid, sorted(story), sorted(want)))
        # the setup line ends with the expression itself, and its other formulas are pieces of it
        fs = formulas(w['setup'])
        if not fs or squash(fs[-1]) != squash(base.tex(tree)):
            fail('%s: the setup line should end with the expression $%s$ (it ends with $%s$)' % (qid, base.tex(tree), fs[-1] if fs else ''))
        if not w['setup'].rstrip().endswith('$.'):
            fail('%s: the setup line should end with the expression and a period' % qid)
        allowed = set(abs(x) for x in want) | {2}
        for f in fs:
            for n in re.findall(r'\d+', f):
                if int(n) not in allowed:
                    fail('%s: the setup line has the number %s, which is not in the expression' % (qid, n))
            if squash(f) != squash(fs[-1]):
                try:
                    tex_value(f)
                except Bad as e:
                    fail('%s: a formula of the setup line cannot be read: %s' % (qid, e))
        # the closing sentence names the value first; any other number is a story number or is listed in "also"
        nums = [int(f) for f in formulas(w['answer']) if re.match(r'^-?\d+$', f)]
        if len(nums) != len(formulas(w['answer'])):
            fail('%s: the closing sentence holds a formula; it should name numbers only' % qid)
        if not nums or nums[0] != truth:
            fail('%s: the closing sentence should name the value, %s, first (it has %s)' % (qid, truth, nums))
        also = []
        for e in w.get('also', []):
            try:
                also.append(truth if e == 'v' else -truth if e == '-v' else value_of(read_src(e)))
            except Bad as err:
                fail('%s: "also" lists %s, which cannot be worked out (%s)' % (qid, e, err))
        ok = {truth} | set(abs(x) for x in want) | set(want) | set(also)
        for x in nums:
            if x not in ok:
                fail('%s: the closing sentence has the number %s, which is neither the value, a number of the story, nor listed in "also"' % (qid, x))
        for x, e in zip(also, w.get('also', [])):
            if x not in nums:
                fail('%s: "also" lists %s = %s, which the closing sentence does not name' % (qid, e, x))
        if P[qid]['value'] != truth:
            fail('%s: the page gives %s, the value is %s' % (qid, P[qid]['value'], truth))
    print('word problems: %d stories, each tied to its expression (numbers, setup line, closing sentence)' % len(items))


def check_figure(C, fig):
    lo, hi = fig['min'], fig['max']
    if (lo, hi) != (-10, 10):
        fail('See It: the number line should run from -10 to 10')
    want_labels = {'left': 'Move 1 left', 'right': 'Move 1 right', 'land': 'Land here', 'show': 'Show this jump', 'reset': 'Start over'}
    if fig['labels'] != want_labels:
        fail('See It: the buttons read %s' % fig['labels'])
    for name in ('Land here', 'Show this jump'):
        if name not in C.SEE['howto']:
            fail('See It: the how-to should name the button "%s"' % name)
    want_fixed = {'still': 'Move the dot first. Then land the jump.',
                  'over': 'Every jump is done. Choose another line of numbers, or press Start over.'}
    if fig['fixed'] != want_fixed:
        fail('See It: a fixed message changed: %s' % fig['fixed'])
    side = lambda d: 'right' if d > 0 else 'left'
    pn = lambda n: '(%d)' % n if n < 0 else str(n)
    n_lands = n_wrong = 0
    for pre in fig['presets']:
        src = pre['src']
        tree = read_src(src)
        if not all(isinstance(x, Num) for x in tree.xs) or not all(o[0] in '+-' and not o[1] for o in tree.ops):
            fail('See It %s: the number line shows additions and subtractions of whole numbers' % src)
            continue
        first, jumps, at = tree.xs[0].v, [], tree.xs[0].v
        for (o, _), x in zip(tree.ops, tree.xs[1:]):
            d = x.v if o == '+' else -x.v
            jumps.append({'o': o, 'n': x.v, 'd': d, 'from': at, 'to': at + d})
            at += d
            if x.v == 0 or not lo <= at <= hi:
                fail('See It %s: a jump of zero, or a jump that leaves the line' % src)
        truth = value_of(tree)
        if at != truth or pre['first'] != first or [(j['o'], j['n'], j['d']) for j in pre['jumps']] != [(j['o'], j['n'], j['d']) for j in jumps]:
            fail('See It %s: the figure reads the jumps as %s' % (src, pre['jumps']))
        if squash(pre['tex']) != squash(Twin(tree).tex(tree)):
            fail('See It %s: the line of numbers is printed "%s"' % (src, pre['tex']))

        def prompt(j):
            return 'The dot is at $%d$. Show $%s %s$: move the dot to where this jump lands.' % (j['from'], j['o'], pn(j['n']))

        def why(j):
            if j['o'] == '+':
                return 'Adding $%d$ moves $%d$ to the %s, from $%d$ to $%d$.' % (j['n'], abs(j['d']), side(j['d']), j['from'], j['to'])
            return 'Subtracting $%d$ is the same as adding $%d$, so the dot moves $%d$ to the %s, from $%d$ to $%d$.' % (
                j['n'], -j['n'], abs(j['d']), side(j['d']), j['from'], j['to'])

        def rule(j):
            if j['o'] == '+':
                return 'Adding a positive number moves to the right.' if j['n'] > 0 else 'Adding a negative number moves to the left.'
            return 'Subtracting $%d$ is the same as adding $%d$, so the dot moves to the %s.' % (j['n'], -j['n'], side(j['d']))

        def after(i, leadin):
            if i + 1 == len(jumps):
                return '%s The dot ends at $%d$, so $%s = %d$.' % (leadin, truth, pre['tex'], truth)
            return leadin + ' ' + prompt(jumps[i + 1])

        def logline(j):
            if j['o'] == '+':
                return '$%d + %s = %d$' % (j['from'], pn(j['n']), j['to'])
            return '$%d - %s = %d + %s = %d$' % (j['from'], pn(j['n']), j['from'], pn(-j['n']), j['to'])
        for j in jumps:                               # each written line is true, read from the line itself
            parts = logline(j).strip('$').split('=')
            vals = [tex_value(x) for x in parts]
            if len(set(vals)) != 1 or vals[0] != j['to']:
                fail('See It %s: the written line "%s" is not true' % (src, logline(j)))
        if tex_value(pre['tex']) != truth:
            fail('See It %s: the closing line names %s, the value is %s' % (src, truth, tex_value(pre['tex'])))
        for name, trail in sorted(pre['walks'].items()):
            st = {'i': 0, 'from': first, 'pos': first, 'done': False, 'log': [], 'arcs': [], 'msg': prompt(jumps[0])}
            for k, t in enumerate(trail):
                act = t['act']
                if act == 'start' or (act == 'reset' and (st['i'] > 0 or st['pos'] != st['from'])):
                    st = {'i': 0, 'from': first, 'pos': first, 'done': False, 'log': [], 'arcs': [], 'msg': prompt(jumps[0])}
                elif act in ('left', 'right') or act.startswith('pos:'):
                    if not st['done']:
                        if act == 'left':
                            p = st['pos'] - 1
                        elif act == 'right':
                            p = st['pos'] + 1
                        else:
                            x = float(act[4:])
                            p = int(x + 0.5) if x >= 0 else -int(-x + 0.5) if (-x) % 1 != 0.5 else int(x + 0.5)   # to the nearest number, a half goes up
                        if act in ('left', 'right') and not lo <= p <= hi:
                            p = st['pos']             # the button is off at the end of the line: nothing moves
                        else:
                            p = max(lo, min(hi, p))
                            st['pos'] = p
                            st['msg'] = prompt(jumps[st['i']]) if p == st['from'] else (
                                'The dot is $%d$ to the %s of $%d$. Press Land here when the jump is the length you want.' % (abs(p - st['from']), side(p - st['from']), st['from']))
                elif act == 'land':
                    direct = name != 'buttons' or k == len(trail) - 2      # the walk lands by hand, or presses the button (which is off when nothing can land)
                    j = None if st['done'] else jumps[st['i']]
                    if st['done']:
                        if direct:
                            st['msg'] = want_fixed['over']
                    elif st['pos'] == st['from']:
                        if direct:
                            st['msg'] = want_fixed['still']
                    elif st['pos'] == j['to']:
                        n_lands += 1
                        st['log'].append(logline(j))
                        st['arcs'].append([j['from'], j['to']])
                        st['msg'] = after(st['i'], 'Correct. ' + why(j))
                        st['i'] += 1
                        st['from'] = st['pos'] = j['to']
                        st['done'] = st['i'] == len(jumps)
                    else:
                        n_wrong += 1
                        got = st['pos'] - st['from']
                        st['pos'] = st['from']
                        if (got > 0) != (j['d'] > 0):
                            st['msg'] = 'Not quite. %s Try the jump again from $%d$.' % (rule(j), j['from'])
                        else:
                            st['msg'] = ('Not quite. The dot moved the correct way, but this jump is $%d$ long and yours was $%d$ long. Try the jump again from $%d$.'
                                         % (abs(j['d']), abs(got), j['from']))
                elif act == 'show':
                    if not st['done']:
                        j = jumps[st['i']]
                        st['log'].append(logline(j))
                        st['arcs'].append([j['from'], j['to']])
                        st['msg'] = after(st['i'], 'Here is the jump. ' + why(j))
                        st['i'] += 1
                        st['from'] = st['pos'] = j['to']
                        st['done'] = st['i'] == len(jumps)
                for key in ('i', 'from', 'pos', 'done', 'log', 'arcs', 'msg'):
                    if t[key] != st[key]:
                        fail('See It %s, %s walk, step %d (%s): %s is %r, expected %r' % (src, name, k, act, key, t[key], st[key]))
                        break
                can = {'reset': st['i'] > 0 or st['pos'] != st['from'], 'left': not st['done'] and st['pos'] > lo, 'right': not st['done'] and st['pos'] < hi,
                       'land': not st['done'] and st['pos'] != st['from'], 'show': not st['done']}
                if t['can'] != can:
                    fail('See It %s, %s walk, step %d (%s): the buttons that work are %s, expected %s' % (src, name, k, act, t['can'], can))
                say = 'Number line from %d to %d. The dot is at %d.' % (lo, hi, st['pos'])
                if st['arcs']:
                    say += ' Jumps so far: ' + ', '.join('from %d to %d' % (a, b) for a, b in st['arcs']) + '.'
                if not st['done'] and st['pos'] != st['from']:
                    say += ' The jump being made starts at %d.' % st['from']
                if t['say'] != say:
                    fail('See It %s, %s walk, step %d: the figure is described as "%s", expected "%s"' % (src, name, k, t['say'], say))
            if name in ('buttons', 'drag') and (st['i'] != len(jumps) if name == 'drag' else trail[-1]['i'] != 0):
                fail('See It %s: the %s walk did not finish' % (src, name))
            if name in ('buttons', 'drag') and not any(t['done'] and t['pos'] == truth for t in trail):
                fail('See It %s: the %s walk never ends at the value %s' % (src, name, truth))
    for f in formulas(C.SEE['try']):
        if not re.match(r'^-?\d+$', f) and squash(f) not in [squash(p['tex']) for p in fig['presets']]:
            fail('See It: the text under the figure names $%s$, which is not one of the lines of numbers' % f)
    if n_wrong < 3 * len(fig['presets']):
        fail('See It: the walks should land wrong at least three times for each line of numbers')
    print('See It: %d lines of numbers walked by button, by putting the dot down, with wrong landings (%d) and at the ends of the line; %d correct landings'
          % (len(fig['presets']), n_wrong, n_lands))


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
    nfull, nruns = (12, 150) if quick else (40, 2000)
    cmd = [V.node_bin(), os.path.join(HERE, 'tools', 'dump_signed.js'), data_path, str(nfull), str(nruns)]
    if C.SHEET.get('figure'):
        cmd.append(os.path.join(sheet_dir, C.SHEET['figure']))
    env = dict(os.environ, AF_TYPED=json.dumps({'reads': [t for t, _ in TYPED_READS], 'matches': [[t, v] for t, v, _ in TYPED_MATCHES],
                                                'bad': BAD_TEXTS, 'good': GOOD_TEXTS}))
    ran = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if ran.returncode:
        why = [x for x in ran.stderr.splitlines() if x.strip() and not x.startswith('    at ')]
        fail('the page\'s own model stopped while working the sheet out: %s' % (' / '.join(why[-3:])[:300] or 'no message'))
        print('\nFAILED: %d problem(s)' % len(V.FAILS))
        for m in V.FAILS:
            print('  - ' + m)
        sys.exit(1)
    dump = json.loads(ran.stdout)
    P = dump['problems']
    if dump['valueKeys'] != VALUE_KEYS:
        fail('the page tries the named mistakes in the order %s, expected %s' % (dump['valueKeys'], VALUE_KEYS))

    skills = {k: (sid, name, tab) for k, sid, name, tab, _ in C.SKILLS}
    tab_keys = [ln['tab'] for ln in C.LEARN]

    # ---- every problem printed on the sheet
    worked, n_lines, n_runs = {}, 0, 0
    for pid, p in sorted(P.items()):
        bad, w = check_problem(pid, p, True)
        for b in bad:
            fail('%s  %s: %s' % (pid, p['src'], b))
        if w:
            worked[pid] = w
            n_lines += len(p['steps'])
            n_runs += len(p.get('runs', []))
    print('problems: %d printed problems, %d lines, each line read back and compared with a second model; %d chains with one named mistake'
          % (len(P), n_lines, n_runs))

    # ---- how a typed answer is graded on each printed problem
    for g in dump['grades']:
        p = P[g['id']]
        want = [(p['value'], True, None)] + [(m['value'], False, m['key']) for m in p['mistakes']] + [(p['value'] + 1000, False, None)]
        got = [(r['typed'], r['ok'], r['key']) for r in g['results']]
        if got != want:
            fail('%s: typed answers are graded %s, expected %s' % (g['id'], got, want))
        for m in p['mistakes']:
            if m['key'] not in C.MISTAKES:
                fail('%s: the mistake "%s" is not in the tag table' % (g['id'], m['key']))

    # ---- blanks
    by_item, n_blank, n_echo = {}, 0, 0
    for b in dump['blanks']:
        by_item.setdefault(b['id'], []).append(b)
    for ln in D['learn']:
        for it in ln['faded'] + ln['quick']:
            pid = it['id']
            if pid not in worked:
                continue
            tree, base, runs = worked[pid]
            p = P[pid]
            got = by_item.get(pid, [])
            if len(got) != len(it['blanks']):
                fail('%s: %d blanks listed, %d described' % (pid, len(it['blanks']), len(got)))
            uids, lines_with = {}, set()
            for b in got:
                n_blank += 1
                st = base.steps[b['step']] if b['step'] < len(base.steps) else None
                if b['side'] != 'L' or st is None or b['idx'] >= len(st['line']) or st['line'][b['idx']][1] is None:
                    fail('%s: blank %d is not on a number' % (pid, b['k'] + 1))
                    continue
                piece = st['line'][b['idx']]
                if b['idx'] not in st['made'] or not b['made']:
                    fail('%s: blank %d (line %d) is on a number that its line did not produce' % (pid, b['k'] + 1, b['step'] + 1))
                if b['value'] != piece[1]:
                    fail('%s: blank %d expects %s, the number there is %s' % (pid, b['k'] + 1, b['value'], piece[1]))
                want = blank_wrongs(tree, base, b['step'], b['idx'], runs)
                if [(w['key'], w['value']) for w in b['wrong']] != want:
                    fail('%s: blank %d recognizes the wrong numbers %s, expected %s' % (pid, b['k'] + 1, [(w['key'], w['value']) for w in b['wrong']], want))
                for w in b['wrong']:
                    if w['key'] not in C.MISTAKES:
                        fail('%s: blank %d names the mistake "%s", which is not in the tag table' % (pid, b['k'] + 1, w['key']))
                if piece[2] is None:
                    fail('%s: blank %d is on a number the page cannot follow down the chain' % (pid, b['k'] + 1))
                    continue
                uids[piece[2]] = b['step']
                lines_with.add(b['step'])
            # a number that sits in a blank is not printed on a later line: the page shows the student's own entry there
            for i, st in enumerate(p['steps']):
                for row in (st['work'], st['res']):
                    for q in (row['pieces'] if row else []):
                        if q.get('u') in uids and (i > uids[q['u']] or row is st['work']):
                            n_echo += 1
                label = st['goal'] if it['mode'] == 'quick' else (st['fade'] or st['move'])
                for u, at in uids.items():
                    v = next(q[1] for q in base.steps[at]['line'] if q[2] == u)
                    tw = base.steps[i]
                    named = '$%d$' % v in label
                    given = [tw.get(k) for k in ('A', 'B') if tw.get(k) and tw[k]['born'] is None and tw[k]['v'] == v]
                    if i > at and named and not given and not (tw['type'] == 'pow' and tw['base_born'] is None and tw['b'] == v):
                        fail('%s: the label of line %d names %s, the number of an earlier blank' % (pid, i + 1, v))
            if it['mode'] == 'quick' and lines_with != set(range(len(base.steps))):
                fail('%s: a Quick Check line has no blank (lines with one: %s of %d)' % (pid, sorted(x + 1 for x in lines_with), len(base.steps)))
            if len(base.steps) - 1 not in lines_with:
                fail('%s: the last line should be a blank' % pid)
            if it['skill'] not in skills or skills[it['skill']][2] != ln['tab']:
                fail('%s: its skill tag "%s" does not belong to this tab' % (pid, it['skill']))
            fit = skills_that_fit(tree, any(s['type'] == 'opp' for s in base.steps))
            if it['skill'] not in fit:
                fail('%s  %s: tagged "%s", and what it is made of fits %s' % (pid, it['src'], it['skill'], sorted(fit)))
    print('blanks: %d blanks, each on a number its line produced, with the wrong numbers it recognizes; %d later places repeat a blank as the student\'s own entry'
          % (n_blank, n_echo))

    # ---- Find the Mistake
    lines_at, right_pos, longest = [], [], 0
    for f, src in zip(dump['find'], D['find']):
        pid = f['id']
        if pid not in worked:
            continue
        tree, base, runs = worked[pid]
        key = f['inj']['key']
        try:
            tw = Twin(tree, f['inj'])
        except Bad as e:
            fail('%s: the mistake cannot be made there (%s)' % (pid, e))
            continue
        bad = []
        if tw.at is None:
            fail('%s: the mistake "%s" cannot be made at place %s of this problem' % (pid, key, f['inj']['at']))
            continue
        if f['wrongLine'] != tw.at:
            fail('%s: the wrong line is line %s, expected line %s' % (pid, f['wrongLine'], tw.at + 1))
        same_chain(f['chain'], tw, 'the chain with the mistake', bad)
        for b in bad:
            fail('%s: %s' % (pid, b))
        try:
            vals = [tex_value(st['res']['tex']) for st in f['chain']['steps']]
            above = base.value
            for i, v in enumerate(vals):
                if i < tw.at and v != base.value:
                    fail('%s: line %d comes before the mistake and should be true' % (pid, i + 1))
                if i == tw.at and v == above:
                    fail('%s: the wrong line has the same value as the line above it, so it is not wrong' % pid)
                if i > tw.at and v != vals[tw.at]:
                    fail('%s: line %d does not follow from the wrong line' % (pid, i + 1))
        except Bad as e:
            fail('%s: a line cannot be read: %s' % (pid, e))
        for i, (ms, ts) in enumerate(zip(f['chain']['steps'], tw.steps)):
            for b in move_problems(ms, ts, True) + label_problems(ms, ts):
                fail('%s, line %d: %s' % (pid, i + 1, b))
        choices = src['choices']
        if len(choices) != 4 or len(set(choices)) != 4 or choices.count(key) != 1:
            fail('%s: four different choices are needed, the right one among them once' % pid)
        for c in choices:
            if c not in C.MISTAKES or c in ('unclassified', 'opposite'):
                fail('%s: the choice "%s" is not a named mistake of this sheet' % (pid, c))
                continue
            if c == key:
                continue
            try:                                      # another choice must not explain the wrong line as well
                other = Twin(tree, {'key': c, 'step': tw.at})
                if other.at == tw.at and other.steps[tw.at]['line'] == tw.steps[tw.at]['line']:
                    fail('%s: the choice "%s" would produce the same wrong line, so two choices are right' % (pid, c))
            except Bad:
                pass
            close = too_close(c, tree, base, tw)
            if close:
                fail('%s: the choice "%s" could also be said of the wrong line: %s' % (pid, c, close))
        if tw.value == base.value:
            fail('%s: the mistake leads back to the right answer' % pid)
        lines_at.append(tw.at)
        right_pos.append(choices.index(key) if key in choices else -1)
        lens = sorted((len(C.MISTAKES[c][1]) for c in choices if c in C.MISTAKES), reverse=True)
        if key in C.MISTAKES and len(C.MISTAKES[key][1]) == lens[0]:
            longest += 1
        if src['skill'] not in skills:
            fail('%s: no skill named "%s"' % (pid, src['skill']))
    if len(set(lines_at)) < 3:
        fail('Find the Mistake: the wrong lines sit in only %d different places; use at least three' % len(set(lines_at)))
    if longest > 1:
        fail('Find the Mistake: the right choice is the longest of its four in %d items; once at most' % longest)
    if right_pos and max(right_pos.count(x) for x in set(right_pos)) > 2:
        fail('Find the Mistake: the right choice sits in the same place more than twice (%s)' % [x + 1 for x in right_pos])
    print('Find the Mistake: %d items; wrong line on lines %s; right choice in places %s, the longest of its four %d time(s)'
          % (len(dump['find']), [x + 1 for x in lines_at], [x + 1 for x in right_pos], longest))

    # ---- fresh problems from every pattern
    n_fresh = n_ans = 0
    for name, items in sorted(dump['samples'].items()):
        skill = C.PATTERN_SKILL.get(name[:2])
        if skill not in skills:
            fail('pattern %s: no skill for its first two letters' % name)
            continue
        info = dump['runs'][name]
        shapes = info['shapes']
        ok_shape = (lambda s: re.search(shapes['re'], s) is not None) if isinstance(shapes, dict) else (lambda s: s in shapes)
        for p in items:
            n_fresh += 1
            bad, w = check_problem(name, p, 'runs' in p)
            for b in bad[:3]:
                fail('fresh %s  %s: %s' % (name, p['src'], b))
            if not w:
                continue
            tree, base, runs = w
            if not p['accept'] or not ok_shape(base.shape()):
                fail('fresh %s  %s: its moves (%s) are not ones the pattern allows' % (name, p['src'], base.shape()))
            if base.value == 0:
                fail('fresh %s  %s: the answer is 0' % (name, p['src']))
            big = [q[1] for st in [base.start] + [s['line'] for s in base.steps] for q in st if q[1] is not None and abs(q[1]) > info['limit']]
            if big:
                fail('fresh %s  %s: the number %s is larger than the pattern allows (%s)' % (name, p['src'], big[0], info['limit']))
            fit = skills_that_fit(tree, any(s['type'] == 'opp' for s in base.steps))
            if skill not in fit:
                fail('fresh %s  %s: the pattern is tagged "%s", and what the problem is made of fits %s' % (name, p['src'], skill, sorted(fit)))
        seen = set()
        for src, stem, value, types in info['lines']:
            n_ans += 1
            seen.add(src)
            try:
                tree = read_src(src)
                truth = value_of(tree)
            except Bad as e:
                fail('fresh %s  %s: %s' % (name, src, e))
                continue
            if truth != value or truth == 0:
                fail('fresh %s  %s: the page gives %s, the value is %s' % (name, src, value, truth))
            if not ok_shape(types + '|one'):
                fail('fresh %s  %s: its moves (%s) are not ones the pattern allows' % (name, src, types))
            if squash(stem) != squash(WRITER.tex(tree)):
                fail('fresh %s  %s: printed as "%s"' % (name, src, stem))
        need = min(info['pool'] or 15, 15) if not quick else min(info['pool'] or 8, 8)
        if len(seen) < need:
            fail('pattern %s makes only %d different problems in %d tries (at least %d expected)' % (name, len(seen), len(info['lines']), need))
    print('fresh problems: %d patterns; %d problems checked in full and %d more answers worked out here' % (len(dump['samples']), n_fresh, n_ans))

    # ---- typed answers and the reader of the short text form
    for (text, want), got in zip(TYPED_READS, dump['typed']['reads']):
        w = None if want is None else ([0, 1, want[0], want[1]] if isinstance(want, tuple) else [0, 1, want, 1])
        if got != w:
            fail('the typed entry %r is read as %s, expected %s' % (text, got, w))
    for (text, target, want), got in zip(TYPED_MATCHES, dump['typed']['matches']):
        if got != want:
            fail('the typed entry %r %s the answer %s' % (text, 'should match' if want else 'should not match', target))
    for text, got in zip(BAD_TEXTS, dump['typed']['reject']):
        mine = False
        try:
            read_src(text)
        except Bad:
            mine = True
        if not got or not mine:
            fail('the text %r is outside the short form and should be refused (page: %s, checker: %s)' % (text, 'refused' if got else 'read', 'refused' if mine else 'read'))
    for text, got in zip(GOOD_TEXTS, dump['typed']['take']):
        try:
            read_src(text)
            mine = True
        except Bad:
            mine = False
        if not got or not mine:
            fail('the text %r is in the short form and should be read (page: %s, checker: %s)' % (text, 'read' if got else 'refused', 'read' if mine else 'refused'))
    print('typed answers: %d entries read and %d matched as expected; %d texts refused and %d read by both readers'
          % (len(TYPED_READS), len(TYPED_MATCHES), len(BAD_TEXTS), len(GOOD_TEXTS)))

    # ---- the three opening questions
    if len(D['prereq']) != 3:
        fail('the opening check should have 3 questions')
    for q, src in zip(D['prereq'], C.PREREQ):
        kind = src['check'][0]
        truth = src['check'][1] + src['check'][2] if kind == 'move' else abs(src['check'][1]) if kind == 'distance' else max(src['check'][1:])
        ans = q['answer']
        if ans['d'] != 1 or ans['n'] != truth:
            fail('%s: the answer is given as %s, and the question asks for %s' % (q['id'], ans, truth))
        nums = [int(x) for x in re.findall(r'-?\d+', src['tex'])]
        for x in src['check'][1:]:
            if abs(x) not in [abs(y) for y in nums]:
                fail('%s: the number %s of the question is not on its card' % (q['id'], x))
        seen = set()
        for w in q['wrongs']:
            v = w['value']
            if v['d'] != 1 or v['n'] == truth or v['n'] in seen or w['key'] not in C.MISTAKES:
                fail('%s: the wrong answer %s (%s) is the right answer, a repeat, or has no tag' % (q['id'], v, w['key']))
            seen.add(v['n'])
        closing = [int(f) for f in formulas(src['steps'][-1]) if re.match(r'^-?\d+$', f)]
        if truth not in closing:
            fail('%s: the steps should end by naming the answer, %s' % (q['id'], truth))
        if q['skill'] not in skills:
            fail('%s: no skill named "%s"' % (q['id'], q['skill']))
    print('opening check: 3 questions, each answer worked out from what the question asks')

    # ---- tags, counts, repeats
    used_skills, used_mistakes = set(), set()
    for q in D['prereq']:
        used_skills.add(q['skill'])
        used_mistakes.update(w['key'] for w in q['wrongs'])
    for pid, p in P.items():
        used_mistakes.update(m['key'] for m in p['mistakes'])
        if 'skill' in p:
            used_skills.add(p['skill'])
            if p['skill'] not in skills:
                fail('%s: no skill named "%s"' % (pid, p['skill']))
    for b in dump['blanks']:
        used_mistakes.update(w['key'] for w in b['wrong'])
    for key in sorted(set(C.MISTAKES) - used_mistakes - {'unclassified'}):
        fail('the mistake "%s" is in the tag table, and no question on the sheet can produce it' % key)
    for key in sorted(set(skills) - used_skills):
        fail('the skill "%s" is in the tag table, and no question carries it' % key)
    for key in VALUE_KEYS + ['opposite', 'unclassified']:
        if key not in C.MISTAKES:
            fail('the page can report the mistake "%s", which is not in the tag table' % key)
    ids = [v[0] for v in skills.values()]
    if len(set(ids)) != len(ids):
        fail('two skills share an id')
    for key, (mid, what, check) in C.MISTAKES.items():
        if not what.endswith('.') or not check.endswith('.') or (key != 'unclassified' and not check.startswith(('Check ', 'Compare '))):
            fail('mistake %s: its two sentences should end with a period, and the second should start with "Check"' % key)
        if 'wrong' in what.lower().replace('wrong sign', '').replace('wrong base', ''):
            pass
    for st in D['sets']:
        if len(st['items']) != 25:
            fail('set %s has %d problems, 25 expected' % (st['key'], len(st['items'])))
        tabs_in = [skills[q['skill']][2] for q in st['items'] if q['skill'] in skills]
        if st['key'] != 'mix':
            if set(tabs_in) != {st['key']}:
                fail('set %s holds a problem tagged for another tab' % st['key'])
            for k, (sid, name, tab) in skills.items():
                if tab == st['key'] and sum(1 for q in st['items'] if q['skill'] == k) < 2:
                    fail('set %s practices "%s" fewer than twice' % (st['key'], k))
        else:
            for t in tab_keys:
                if tabs_in.count(t) < 5:
                    fail('the mixed set has only %d problems from tab %s' % (tabs_in.count(t), t))
        for q in st['items']:
            if not P[q['id']]['accept']:
                fail('%s  %s is not a problem its pattern (%s) makes, so "Try a similar one" would give another kind' % (q['id'], q['src'], q['pat']))
            if q['id'] in worked:
                tree, base, runs = worked[q['id']]
                fit = skills_that_fit(tree, any(s['type'] == 'opp' for s in base.steps))
                if q['skill'] not in fit:
                    fail('%s  %s: tagged "%s", and what it is made of fits %s' % (q['id'], q['src'], q['skill'], sorted(fit)))
    if len(D['exit']) != 10:
        fail('the Exit Ticket has %d problems, 10 expected' % len(D['exit']))
    exit_tabs = [skills[q['skill']][2] for q in D['exit']]
    for t in tab_keys:
        if exit_tabs.count(t) < 2:
            fail('the Exit Ticket has fewer than two problems from tab %s' % t)
    for q in D['exit']:
        if not P[q['id']]['accept']:
            fail('%s  %s is not a problem its pattern (%s) makes' % (q['id'], q['src'], q['pat']))
    if D['sheet']['exitBar'] != 9 or D['sheet']['exitMode'] != 'one':
        fail('the Exit Ticket bar should be 9 of 10, and its answers numbers')
    if len(D['find']) != 5:
        fail('Find the Mistake has %d items, 5 expected' % len(D['find']))
    for ln in D['learn']:
        if len(ln['faded']) != 2 or len(ln['quick']) != 8:
            fail('tab %s has %d faded examples and %d Quick Check questions (2 and 8 expected)' % (ln['tab'], len(ln['faded']), len(ln['quick'])))
        if not ln['worked']:
            fail('tab %s has no worked example' % ln['tab'])
    srcs = {}
    for pid, p in P.items():
        srcs.setdefault(squash(p['src']), []).append(pid)
    for s, pids in sorted(srcs.items()):
        if len(pids) > 1:
            fail('the problem %s is printed more than once (%s)' % (s, ', '.join(sorted(pids))))
    n_q = len(D['prereq']) + sum(len(ln['faded']) + len(ln['quick']) for ln in D['learn']) + sum(len(st['items']) for st in D['sets']) + len(D['find']) + len(D['exit']) + len(D['word']['items'])
    print('tags and counts: %d questions with a skill tag, %d skills and %d mistakes in the tag table, no problem printed twice' % (n_q, len(skills), len(C.MISTAKES)))

    # ---- the shared lists, when they can be reached from here
    base_dir = os.environ.get('AF_DIAGNOSTIC', '/mnt/project-files/diagnostic-platform/')
    try:
        with open(os.path.join(base_dir, 'skill-map.json'), encoding='utf-8') as f:
            raw_map = f.read()
        with open(os.path.join(base_dir, 'mistakes.json'), encoding='utf-8') as f:
            raw_mis = f.read()
    except (IOError, OSError):
        note('the shared skill map and mistake list are not reachable from here, so the ids were not looked up in them')
    else:
        for k, (sid, name, tab) in sorted(skills.items()):
            if '"%s"' % sid not in raw_map:
                fail('skill id "%s" is not in the skill map' % sid)
        new = set(getattr(C, 'NEW_MISTAKES', []))
        for key, (mid, what, check) in sorted(C.MISTAKES.items()):
            there = '"%s"' % mid in raw_mis
            if mid in new and there:
                note('the mistake id "%s" is now in the shared list: take it out of NEW_MISTAKES' % mid)
            elif mid not in new and not there:
                fail('mistake id "%s" is not in the shared list and is not listed in NEW_MISTAKES' % mid)
        print('shared lists: every skill id is in the skill map; every mistake id is in the mistake list or proposed in NEW_MISTAKES (%d)' % len(new))

    # ---- word problems, lesson formulas, Why It Matters
    check_word(C, D, P)
    text = all_text(C)
    joined = '\n'.join(text)
    listed = getattr(C, 'FORMULAS', {})
    n_form = 0
    for t in text:
        for f in formulas(t):
            n_form += 1
            if f in listed:
                if listed[f] == 'false':
                    a, b = f.split('=')
                    if tex_value(a) == tex_value(b):
                        fail('the formula $%s$ is listed as false, and it is true' % f)
                continue
            if re.search(r'[a-zA-Z]', re.sub(r'\\(dfrac|cdot|div)', '', f)):
                fail('the formula $%s$ has a letter or a word and is not listed in FORMULAS' % f)
                continue
            try:
                parts = [tex_value(x) for x in f.split('=')]
            except Bad as e:
                fail('the formula $%s$ cannot be read: %s' % (f, e))
                continue
            if len(set(parts)) != 1:
                fail('the formula $%s$ is not true' % f)
    for k in listed:
        if '$%s$' % k not in joined:
            fail('FORMULAS lists $%s$, which is not in the text' % k)
    sides = set()
    for left, right, equal, words in C.IDENTITIES:
        if words not in joined:
            fail('IDENTITIES: the words "%s" are not in the lesson; the sentence changed and has to be checked again' % words)
        try:
            if (tex_value(left) == tex_value(right)) != equal:
                fail('IDENTITIES: $%s$ and $%s$ are %s, and the list says they are %s' % (left, right, 'not equal' if equal else 'equal', 'equal' if equal else 'not equal'))
        except Bad as e:
            fail('IDENTITIES: cannot read $%s$ or $%s$: %s' % (left, right, e))
        sides.update((squash(left), squash(right)))
    lesson = [ln[k] for ln in C.LEARN for k in ('intro', 'steps', 'note', 'mistakes')]
    loose = []

    def gather(x):
        if isinstance(x, str):
            loose.extend(f for f in formulas(x) if not re.match(r'^-?\d+$', f))
        else:
            for y in x:
                gather(y)
    gather(lesson)
    for f in sorted(set(loose)):
        if squash(f) not in sides and '=' not in f:
            fail('the lesson formula $%s$ is in no line of IDENTITIES, so nothing confirms what the text says about it' % f)
    why = P['why']
    if '$%d$' % why['value'] not in C.WHY['after']:
        fail('Why It Matters: the closing lines should name the value, %s' % why['value'])
    if '$%s$' % squash(why['stem']) not in squash(' '.join(C.WHY['paras'])):
        fail('Why It Matters: the text should show the expression $%s$' % why['stem'])
    for st in why['steps']:
        key = C.WHY['marks'].get(st['type'])
        if key not in skills or skills[key][2] is None:
            fail('Why It Matters: the move "%s" is not marked with a skill that has a tab' % st['type'])
    print('lesson text: %d formulas read, %d statements of IDENTITIES confirmed and found in the text; Why It Matters names its value' % (n_form, len(C.IDENTITIES)))
    n_sent, n_rules = check_sign_rules(C, text)
    print('sign rules: %d sentences say how a sign comes out; each is in SIGN_RULES (%d lines) and was tried on many numbers' % (n_sent, n_rules))

    # ---- See It
    if dump['figure']:
        check_figure(C, dump['figure'])

    # ---- the text: nothing changed since it was read
    lines = V.page_text(page)
    templ = set()
    chains = list(P.values()) + [x for items in dump['samples'].values() for x in items] + [f['chain'] for f in dump['find']]
    chains += [r['chain'] for p in list(P.values()) + [x for items in dump['samples'].values() for x in items] for r in p.get('runs', []) if 'chain' in r]
    for p in chains:
        for st in p['steps']:
            for k in ('move', 'plain', 'goal', 'fade'):
                if st[k]:
                    templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', st[k]))
    for k, v in sorted(dump['txt'].items()):
        templ.add('MODEL  %s: %s' % (k, v))
    if dump['figure']:
        for pre in dump['figure']['presets']:
            for trail in pre['walks'].values():
                for t in trail:
                    templ.add('FIGURE  ' + re.sub(r'-?\d+', 'N', t['msg']))
                    templ.add('FIGURE  ' + re.sub(r'-?\d+', 'N', t['say']))
                    for l in t['log']:
                        templ.add('FIGURE  ' + re.sub(r'-?\d+', 'N', l))
    text = sorted(lines | templ)
    if any(chr(8212) in t for t in text):
        fail('an em dash in the text')
    for t in text:
        if t.startswith(('PAGE', 'DATA', 'MODEL', 'FIGURE')) and re.search(r'[A-Za-z]!', t):
            fail('an exclamation point in the text: ' + t[:120])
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
