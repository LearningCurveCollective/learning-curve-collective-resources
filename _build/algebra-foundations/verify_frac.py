# -*- coding: utf-8 -*-
"""Checker for an Algebra Foundations sheet of fraction operations (the model in shell/frac.js).

verify.py hands a sheet whose SHEET['kinds'] starts with 'frac' to this file, so the commands are the same:

    python3 verify.py sheet-02             every check
    python3 verify.py sheet-02 --quick     fewer fresh problems
    python3 verify.py sheet-02 --pin       record the sheet's text as read (after reading what changed)
    python3 verify.py sheet-02 --page FILE check this built page

Nothing here trusts the page's model.  This file has its own reader of the short text form, its own exact
arithmetic (fractions.Fraction), a sympy cross-check, its own reader of every printed line, and a second
model (Twin) that works each problem out one move per line and makes each named mistake.  The page's model
has to agree with all of them: every line, every number a move produced, every sentence, every wrong answer,
every blank.
"""
import copy, hashlib, json, math, os, re, subprocess, sys
from fractions import Fraction as Fr

import sympy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series
import verify as V

fail, note = V.fail, V.note


class Bad(Exception):
    pass


def lcm(a, b):
    return abs(a * b) // math.gcd(a, b)


# =========================================================================================================
# 1. the short text form, read here on its own
# =========================================================================================================
class Wh(object):
    """A whole number of a problem."""
    def __init__(self, v, par=False):
        self.v, self.par = v, par
        self.uid = self.born = None
        self.fresh = False

    @property
    def value(self):
        return Fr(self.v)


class Fq(object):
    """A fraction of a problem.  sf is the sign in front (1 or -1); n and d are the numbers as they are
    written, so a sign on the numerator or the denominator is the sign of n or d."""
    def __init__(self, sf, n, d, par=False):
        self.sf, self.n, self.d, self.par = sf, n, d, par
        self.nu = self.du = self.born = None
        self.nf = self.df = self.reduce = False
        self.work = None

    @property
    def top(self):
        return self.sf * self.n

    @property
    def value(self):
        return Fr(self.sf * self.n, self.d)


OPERAND = re.compile(
    r'\(-(?P<a>\d+)\)/\(-(?P<b>\d+)\)'             # (-3)/(-4)
    r'|\(-(?P<c>\d+)\)/(?P<d>\d+)'                 # (-3)/4
    r'|(?P<s1>-?)(?P<e>\d+)/\(-(?P<f>\d+)\)'       # 3/(-4)
    r'|\(-(?P<g>\d+)/(?P<h>\d+)\)'                 # (-3/4)
    r'|\(-(?P<i>\d+)\)'                            # (-3)
    r'|(?P<s2>-?)(?P<j>\d+)/(?P<k>\d+)'            # 3/4 and -3/4
    r'|(?P<s3>-?)(?P<l>\d+)')                      # 3 and -3


def read_operand(s, pos, first):
    m = OPERAND.match(s, pos)
    if not m:
        raise Bad('no number at place %d of "%s"' % (pos, s))
    g = m.groupdict()

    def den(t):
        if int(t) < 2:
            raise Bad('a denominator is 2 or more')
        return int(t)

    def num(t):
        if int(t) < 1:
            raise Bad('a numerator is 1 or more')
        return int(t)
    if g['a'] is not None:
        x = Fq(1, -num(g['a']), -den(g['b']))
    elif g['c'] is not None:
        x = Fq(1, -num(g['c']), den(g['d']))
    elif g['e'] is not None:
        if g['s1']:
            raise Bad('two negative signs on one fraction are written (-a)/(-b)')
        x = Fq(1, num(g['e']), -den(g['f']))
    elif g['g'] is not None:
        if first:
            raise Bad('a negative fraction at the start is written without parentheses')
        x = Fq(-1, num(g['g']), den(g['h']), True)
    elif g['i'] is not None:
        if first or int(g['i']) == 0:
            raise Bad('a negative number at the start is written without parentheses, and zero is not negative')
        x = Wh(-int(g['i']), True)
    elif g['j'] is not None:
        if g['s2'] and not first:
            raise Bad('a negative number after an operation goes in parentheses')
        x = Fq(-1 if g['s2'] else 1, num(g['j']), den(g['k']))
    else:
        if g['s3'] and (not first or int(g['l']) == 0):
            raise Bad('a negative number after an operation goes in parentheses, and zero is not negative')
        x = Wh(-int(g['l']) if g['s3'] else int(g['l']))
    return x, m.end()


def read_src(src):
    """The problem a short text names: a dict with its kind and its numbers."""
    if re.search(r'\d\s+\d', src):
        raise Bad('two numbers with only a space between them')
    s = re.sub(r'\s+', '', src)
    m = re.fullmatch(r'(gcf|lcm)\((\d+),(\d+)\)', s)
    if m:
        a, b = int(m.group(2)), int(m.group(3))
        if a < 2 or b < 2 or a == b:
            raise Bad('two different numbers, each 2 or more')
        return {'kind': m.group(1), 'a': a, 'b': b, 'src': src}
    if s.startswith(('gcf', 'lcm')):
        raise Bad('cannot read "%s"' % src)
    if s.startswith('rec('):
        if not s.endswith(')'):
            raise Bad('cannot read the end of "%s"' % src)
        x, pos = read_operand(s[4:-1], 0, True)
        if pos != len(s) - 5:
            raise Bad('cannot read the end of "%s"' % src)
        if (x.v == 0 or abs(x.v) == 1) if isinstance(x, Wh) else (x.n < 0 or x.d < 0 or x.n == x.d):
            raise Bad('a reciprocal is asked of a fraction with its sign in front, or of a whole number other than 0, 1 and -1')
        return {'kind': 'rec', 'xs': [x], 'ops': [], 'src': src}
    x, pos = read_operand(s, 0, True)
    xs, ops = [x], []
    while pos < len(s) and s[pos] in '+-*:':
        ops.append(s[pos])
        x, pos = read_operand(s, pos + 1, False)
        xs.append(x)
    if pos < len(s) and s[pos] == '=':
        m = re.fullmatch(r'=\?/(\d+)', s[pos:])
        x = xs[0]
        if not m or len(xs) != 1 or not isinstance(x, Fq) or x.sf < 0 or x.n < 0 or x.d < 0:
            raise Bad('a missing number follows one plain fraction')
        to = int(m.group(1))
        if to < 2 or to == x.d or (to % x.d and x.d % to):
            raise Bad('the new denominator is a multiple or a factor of the old one')
        if to < x.d and x.n % (x.d // to):
            raise Bad('the numerator cannot be divided evenly')
        return {'kind': 'fill', 'n': x.n, 'd': x.d, 'to': to, 'src': src}
    if pos != len(s):
        raise Bad('cannot read the end of "%s"' % src)
    if len(xs) > 3:
        raise Bad('an expression has at most three numbers')
    if not any(isinstance(x, Fq) for x in xs):
        raise Bad('no fraction in "%s"' % src)
    return {'kind': 'value', 'xs': xs, 'ops': ops, 'src': src}


# =========================================================================================================
# 2. the answer, worked out all at once with exact fractions, and again by sympy
# =========================================================================================================
def combine(vals, ops):
    """Products and quotients first, from the left; then sums and differences, from the left."""
    vals, ops = list(vals), list(ops)
    i = 0
    while i < len(ops):
        if ops[i] in '*:':
            if ops[i] == ':' and vals[i + 1] == 0:
                raise Bad('a division by zero')
            vals[i:i + 2] = [vals[i] * vals[i + 1] if ops[i] == '*' else vals[i] / vals[i + 1]]
            del ops[i]
        else:
            i += 1
    total = vals[0]
    for o, v in zip(ops, vals[1:]):
        total = total + v if o == '+' else total - v
    return total


def value_of(prob):
    k = prob['kind']
    if k == 'gcf':
        return Fr(math.gcd(prob['a'], prob['b']))
    if k == 'lcm':
        return Fr(lcm(prob['a'], prob['b']))
    if k == 'fill':
        v = Fr(prob['n'], prob['d']) * prob['to']
        if v.denominator != 1:
            raise Bad('the missing number is not a whole number')
        return v
    vals = [x.value for x in prob['xs']]
    if k == 'rec':
        if vals[0] == 0:
            raise Bad('zero has no reciprocal')
        return 1 / vals[0]
    return combine(vals, prob['ops'])


def sympy_value(prob):
    k = prob['kind']
    if k == 'gcf':
        return Fr(int(sympy.gcd(prob['a'], prob['b'])))
    if k == 'lcm':
        return Fr(int(sympy.ilcm(prob['a'], prob['b'])))
    if k == 'fill':
        e = sympy.Rational(prob['n'], prob['d']) * prob['to']
    else:
        parts = []
        for i, x in enumerate(prob['xs']):
            if i:
                parts.append({'+': '+', '-': '-', '*': '*', ':': '/'}[prob['ops'][i - 1]])
            parts.append('(Rational(%d, %d))' % (x.value.numerator, x.value.denominator))
        e = sympy.sympify(' '.join(parts))
        if k == 'rec':
            e = 1 / e
    e = sympy.Rational(e)
    return Fr(int(e.p), int(e.q))


def tex_of(v):
    """A value as the sheet prints it: a whole number, or a fraction with its sign in front."""
    v = Fr(v)
    return str(v.numerator) if v.denominator == 1 else ('-' if v < 0 else '') + '\\dfrac{%d}{%d}' % (abs(v.numerator), v.denominator)


def text_of(v):
    """A value as a student types it."""
    v = Fr(v)
    return str(v.numerator) if v.denominator == 1 else '%d/%d' % (v.numerator, v.denominator)


# =========================================================================================================
# 3. a printed line, read back from its TeX
# =========================================================================================================
TEX_TOKEN = re.compile(r'\s*(?:(\d+)|(\\dfrac|\\cdot|\\div|\\biggl\(|\\biggr\)|\\left\(|\\right\)|[-+(){}]))')


def tex_value(tex):
    """The value of a line: whole numbers, fractions, the four operations and parentheses."""
    toks, pos = [], 0
    tex = tex.strip()
    while pos < len(tex):
        m = TEX_TOKEN.match(tex, pos)
        if not m:
            raise Bad('cannot read "%s" at place %d' % (tex, pos))
        t = m.group(1) or m.group(2)
        toks.append({'\\biggl(': '(', '\\biggr)': ')', '\\left(': '(', '\\right)': ')'}.get(t, t))
        pos = m.end()
    state = {'i': 0}

    def peek():
        return toks[state['i']] if state['i'] < len(toks) else None

    def take(t):
        if peek() != t:
            raise Bad('expected %s in "%s"' % (t, tex))
        state['i'] += 1

    def atom():
        t = peek()
        if t is None:
            raise Bad('"%s" stops early' % tex)
        if t.isdigit():
            state['i'] += 1
            return Fr(int(t))
        if t == '(':
            state['i'] += 1
            v = expr()
            take(')')
            return v
        if t == '\\dfrac':
            state['i'] += 1
            take('{')
            a = expr()
            take('}')
            take('{')
            b = expr()
            take('}')
            if b == 0:
                raise Bad('a denominator of zero in "%s"' % tex)
            return a / b
        raise Bad('cannot read "%s" at "%s"' % (tex, t))

    def unary():
        if peek() == '-':
            state['i'] += 1
            return -unary()
        return atom()

    def term():
        v = unary()
        while peek() in ('\\cdot', '\\div', '('):
            t = peek()
            if t == '(':                              # (-4)(-6): two factors side by side
                v = v * atom()
                continue
            state['i'] += 1
            w = unary()
            if t == '\\div' and w == 0:
                raise Bad('a division by zero in "%s"' % tex)
            v = v * w if t == '\\cdot' else v / w
        return v

    def expr():
        v = term()
        while peek() in ('+', '-'):
            t = peek()
            state['i'] += 1
            w = term()
            v = v + w if t == '+' else v - w
        return v
    out = expr()
    if state['i'] != len(toks):
        raise Bad('cannot read the end of "%s"' % tex)
    return out


def squash(tex):
    """A line without its spaces, with every kind of parenthesis written the plain way."""
    t = re.sub(r'\s+', '', tex)
    for a, b in (('\\biggl(', '('), ('\\biggr)', ')'), ('\\left(', '('), ('\\right)', ')')):
        t = t.replace(a, b)
    return t


def list_numbers(tex):
    """A printed list such as 1,\\ 2,\\ 3 or 6,\\ 12,\\ \\ldots: its numbers, and whether it goes on."""
    more = tex.rstrip().endswith('\\ldots')
    body = re.sub(r',\\ \\ldots\s*$', '', tex.strip())
    parts = [x.strip() for x in body.split(',\\ ')]
    if not all(re.fullmatch(r'\d+', x) for x in parts):
        raise Bad('cannot read the list "%s"' % tex)
    return [int(x) for x in parts], more


# =========================================================================================================
# 4. the second model: one move per line, the way the sheet teaches it
# =========================================================================================================
VALUE_KEYS = ['wholeBoth', 'wholeTop', 'noFlip', 'flipFirst', 'flipMul', 'keepDen', 'addAcross', 'denOnly', 'subNeg', 'twoNeg', 'sumSign', 'prodSign']
FILL_KEYS = ['denOnly', 'addSame']
REC_KEYS = ['recOpp']
GRADE_KEYS = ['notSimplest', 'notGreatest', 'notLeast', 'facMul', 'opposite', 'unclassified']
LIMIT = 2000
OPTEX = {'+': '+', '-': '-', '*': '\\cdot', ':': '\\div'}
OPNAME = {'+': 'addition', '-': 'subtraction', '*': 'multiplication', ':': 'division'}
PARL, PARR = '\\biggl(', '\\biggr)'
GOAL = {
    'sign': 'Rewrite without a negative denominator.', 'simp': 'Simplify.', 'over1': 'Write the whole number as a fraction.',
    'flip': 'Multiply by the reciprocal.', 'mul': 'Multiply the numerators and the denominators.',
    'lcd': 'Rewrite with a common denominator.', 'add': 'Add the numerators.', 'sub': 'Subtract the numerators.',
    'opp': 'Rewrite the subtraction as adding the opposite.', 'scale': 'Change the numerator the same way as the denominator.',
}
WHOLE = {'simp': ' The denominator becomes $1$, so the result is a whole number.',
         'mul': ' The denominator is $1$, so the product is a whole number.',
         'rec': ' The denominator is $1$, so the reciprocal is a whole number.'}


def keys_of(kind):
    return FILL_KEYS if kind == 'fill' else VALUE_KEYS if kind == 'value' else REC_KEYS if kind == 'rec' else []


def P(tex, val=None, uid=None, soft=False, op=False, fr=None, part=None, own=None):
    """One piece of a line: what is printed, the number it is, the name it keeps down the chain, whether it is
    left out beside a blank, whether it is an operation sign, its place in a drawn fraction, the part of a
    number it is (numerator, denominator, whole number), and how far away the number it belongs to is."""
    return (tex, val, uid, soft, op, fr, part, own)


def frac_tex(x):
    return ('-' if x.sf < 0 else '') + '\\dfrac{%d}{%d}' % (x.n, x.d)


def is_neg(x):
    return x.v < 0 if isinstance(x, Wh) else (x.top < 0) != (x.d < 0)


class Twin(object):
    def __init__(self, prob, inj=None):
        self.kind, self.inj = prob['kind'], inj
        self.sites, self.at, self.steps, self.uids, self.said = {}, None, [], 0, set()
        self.startR = None
        if self.kind == 'fill':
            self.fill(prob)
        elif self.kind in ('gcf', 'lcm'):
            self.lists(prob)
        else:
            self.work(prob)
        if not self.steps:
            raise Bad('nothing to work out')

    # ---- a named mistake is made at one of the places where it can happen
    def hit(self, key):
        self.sites[key] = self.sites.get(key, 0) + 1
        inj = self.inj
        if not inj or inj['key'] != key:
            return False
        if inj.get('step') is not None:
            yes = inj['step'] == len(self.steps)
        else:
            yes = inj['at'] == 'all' or inj['at'] == self.sites[key] - 1
        if yes and self.at is None:
            self.at = len(self.steps)
        return yes

    # ---- numbers a move produces
    def big(self, v):
        if abs(v) > LIMIT:
            raise Bad('a number in the chain is too large')
        return v

    def new_frac(self, n, d, reduce=False):
        if d == 0:
            raise Bad('a denominator of zero')
        q = Fq(-1 if n != 0 and (n < 0) != (d < 0) else 1, self.big(abs(n)), self.big(abs(d)))
        self.uids += 2
        q.nu, q.du = self.uids - 1, self.uids
        q.nf = q.df = True
        q.born, q.reduce = len(self.steps), reduce
        return q

    def new_whole(self, v):
        w = Wh(self.big(v))
        self.uids += 1
        w.uid, w.fresh, w.born = self.uids, True, len(self.steps)
        return w

    def new(self, n, d, reduce=False):
        """A fraction over 1 is written as a whole number."""
        return self.new_whole(n * d) if abs(d) == 1 else self.new_frac(n, d, reduce)

    def put(self, i, x):
        self.xs[i:i + 2] = [x]
        del self.ops[i]

    # ---- writing a line
    @staticmethod
    def items(items, out):
        for k, it in enumerate(items):
            if isinstance(it, str):
                out.append(P(it, op=True))
                continue
            v, uid = it
            par = v < 0 and k > 0
            if par:
                out.append(P('(', soft=True))
            out.append(P(str(v), v, uid))
            if par:
                out.append(P(')', soft=True))

    def write(self, x, out, made, first):
        if isinstance(x, Wh):
            par = x.v < 0 and (x.par or not first)
            if par:
                out.append(P('(', soft=True))
            if x.fresh:
                made.append(len(out))
            out.append(P(str(x.v), x.v, x.uid, part='w'))
            if par:
                out.append(P(')', soft=True))
            return
        if x.work:
            out.append(P('\\dfrac{', fr='open'))
            self.items(x.work[0], out)
            out.append(P('}{', fr='mid'))
            self.items(x.work[1], out)
            out.append(P('}', fr='close'))
            return
        neg = x.sf < 0
        par = neg and (x.par or not first)
        soft = x.nu is not None                    # the sign of a fraction a move produced is not shown beside a blank
        marks = []
        if par:
            marks.append(len(out))
            out.append(P(PARL, soft=soft))
        if neg:
            marks.append(len(out))
            out.append(P('-', soft=soft))
        out.append(P('\\dfrac{', fr='open'))
        ti = len(out)
        if x.nf:
            made.append(ti)
        out.append(P(str(x.n), x.sf * x.n, x.nu, part='n'))
        out.append(P('}{', fr='mid'))
        if x.df:
            made.append(len(out))
        out.append(P(str(x.d), x.d, x.du, part='d'))
        out.append(P('}', fr='close'))
        if par:
            marks.append(len(out))
            out.append(P(PARR, soft=soft))
        if soft:
            for k in marks:
                out[k] = out[k][:7] + (ti - k,)

    def row(self):
        out, made = [], []
        for i, x in enumerate(self.xs):
            if i:
                out.append(P(OPTEX[self.ops[i - 1]], op=True))
            self.write(x, out, made, i == 0)
        return out, made

    def row_value(self):
        return combine([x.value for x in self.xs], self.ops)

    # ---- an expression or a reciprocal
    def work(self, prob):
        self.xs, self.ops = copy.deepcopy(prob['xs']), list(prob['ops'])
        self.pending = prob['kind'] == 'rec'
        line, _ = self.row()
        self.start = ([P('\\text{reciprocal of }')] if self.pending else []) + line
        self.start_val = self.row_value()
        guard = 0
        while not self.done():
            guard += 1
            if guard > 30:
                raise Bad('too many steps')
            info = self.step()
            line, made = self.row()
            for x in self.xs:
                if isinstance(x, Wh):
                    x.fresh = False
                else:
                    x.nf = x.df = False
            self.steps.append({'type': info['type'], 'move': info['move'], 'plain': info.get('plain') or info['move'],
                               'goal': info.get('goal') or GOAL[info['type']], 'fade': info.get('fade'), 'work': info.get('work'),
                               'line': line, 'made': made, 'noEq': bool(info.get('noEq')), 'simp': info.get('simp'), 'val': self.row_value()})
        self.value = self.xs[0].value

    def done(self):
        x = self.xs[0]
        return not self.pending and len(self.xs) == 1 and (isinstance(x, Wh) or (x.d > 0 and math.gcd(x.n, x.d) == 1))

    def step(self):
        xs, ops = self.xs, self.ops
        if any(isinstance(x, Fq) and x.d < 0 for x in xs):
            return self.do_sign()
        if self.pending:
            return self.do_over1(0) if isinstance(xs[0], Wh) else self.do_rec()
        for i, x in enumerate(xs):                 # a fraction a move just produced is simplified before anything else
            if isinstance(x, Fq) and x.reduce:
                x.reduce = False
                if math.gcd(x.n, x.d) > 1:
                    return self.do_simp(i)
        if len(xs) == 1:
            return self.do_simp(0)
        i = next((k for k, o in enumerate(ops) if o in '*:'), 0)       # multiply and divide first, from the left
        o, a, b = ops[i], xs[i], xs[i + 1]
        why = ''
        if o in '*:' and i > 0:
            text = '%s comes before %s. ' % (OPNAME[o].capitalize(), OPNAME[ops[i - 1]])
            if text not in self.said:
                self.said.add(text)
                why = text
        aw, bw = isinstance(a, Wh), isinstance(b, Wh)
        if o == ':':
            info = self.do_over1(i) if (aw or bw) else self.do_flip(i)
        elif o == '*':
            info = self.do_int(i) if (aw and bw) else self.do_over1(i) if (aw or bw) else self.do_mul(i)
        elif o == '-' and is_neg(b):
            info = self.do_opp(i)
        elif aw and bw:
            info = self.do_int(i)
        elif aw or bw:
            info = self.do_over1(i)
        elif a.d != b.d:
            info = self.do_lcd(i)
        else:
            info = self.do_add(i)
        if why:
            info['plain'] = why + (info.get('plain') or info['move'])
            info['move'] = why + info['move']
            if info.get('fade'):
                info['fade'] = why + info['fade']
        return info

    def do_sign(self):
        idx = [i for i, x in enumerate(self.xs) if isinstance(x, Fq) and x.d < 0]
        both = False
        for i in idx:
            x = self.xs[i]
            top = x.top
            neg = top > 0                          # the denominator is negative, so a positive numerator makes a negative fraction
            if top < 0:
                both = True
            if self.hit('prodSign'):
                neg = not neg
            self.xs[i] = self.new_frac(-abs(top) if neg else abs(top), -x.d)
        one = len(idx) == 1
        if not one:
            move = 'Rewrite each fraction so that no denominator is negative. Count the negative signs of each fraction to find its sign.'
        elif both:
            move = 'A negative number divided by a negative number is positive, so both negative signs can be dropped.'
        else:
            move = 'A negative sign in the denominator makes the whole fraction negative. Write the sign in front of the fraction.'
        plain = 'Rewrite the fraction so that its denominator is not negative.' if one else 'Rewrite each fraction so that no denominator is negative.'
        return {'type': 'sign', 'move': move, 'plain': plain, 'fade': plain + ' Count the negative signs to find the sign.'}

    def do_simp(self, i):
        x = self.xs[i]
        top, g, found = x.top, math.gcd(x.top, x.d), x.born is not None
        x.work = ([(top, x.nu), '\\div', (g, None)], [(x.d, x.du), '\\div', (g, None)])
        work, _ = self.row()
        r = self.new(top // g, x.d // g)
        self.xs[i] = r
        whole = WHOLE['simp'] if isinstance(r, Wh) else ''
        return {'type': 'simp', 'work': work, 'simp': {'n': top, 'd': x.d, 'g': g},
                'move': 'The greatest common factor of $%d$ and $%d$ is $%d$. Divide the numerator and the denominator by $%d$.' % (abs(top), x.d, g, g) + whole,
                'plain': 'Simplify the fraction.',
                'fade': 'Divide the numerator and the denominator by their greatest common factor.' + whole if found else None}

    def do_over1(self, i):
        xs, ops = self.xs, self.ops
        a = xs[i]
        b = xs[i + 1] if i + 1 < len(xs) else None
        o = ops[i] if i < len(ops) else None
        if b is not None and isinstance(a, Wh) != isinstance(b, Wh):
            w_first = isinstance(a, Wh)
            w, q = (a, b) if w_first else (b, a)
            if o == '*' and w.v > 1 and q.d > 0 and self.hit('wholeBoth'):          # the whole number multiplied into the top and the bottom
                self.put(i, self.new(w.v * q.top, w.v * q.d, True))
                return {'type': 'mul', 'move': 'Multiply the whole number and the fraction.'}
            if o in ('+', '-') and w.v > 0 and q.top > 0 and q.d > 0:               # the whole number added to the top
                n = w.v + q.top if o == '+' else (w.v - q.top if w_first else q.top - w.v)
                if n > 0 and self.hit('wholeTop'):
                    self.put(i, self.new(n, q.d, True))
                    return {'type': 'add' if o == '+' else 'sub',
                            'move': 'Add the whole number and the fraction.' if o == '+' else
                                    'Subtract the fraction from the whole number.' if w_first else 'Subtract the whole number from the fraction.'}
        count, found, last = 0, False, None
        for j in (i, i + 1):
            x = xs[j] if j < len(xs) else None
            if not isinstance(x, Wh):
                continue
            count += 1
            last = x.v
            if x.born is not None:
                found = True
            f = self.new_frac(x.v, 1)
            f.nu, f.nf = x.uid, False              # the numerator is the whole number itself, so it is not a new number
            xs[j] = f
        return {'type': 'over1',
                'move': 'Write each whole number as a fraction with the denominator $1$.' if count > 1 else 'Write $%d$ as a fraction with the denominator $1$.' % last,
                'plain': 'Write each whole number as a fraction.' if count > 1 else 'Write the whole number as a fraction.',
                'fade': 'Write the whole number as a fraction with the denominator $1$.' if found and count == 1 else None}

    def do_flip(self, i):
        xs = self.xs
        a, b = xs[i], xs[i + 1]
        at, bt, was = a.top, b.top, frac_tex(b)
        lead = 'Dividing by a fraction is the same as multiplying by its reciprocal. '
        out = {'type': 'flip', 'plain': 'Rewrite the division as a multiplication.',
               'fade': lead + 'Flip the fraction that follows the division sign, and change the division to a multiplication.'}
        if bt == 0:
            raise Bad('a division by zero')
        self.ops[i] = '*'
        if abs(bt) != b.d and self.hit('noFlip'):                                   # the second fraction is kept as it is
            xs[i + 1] = self.new_frac(bt, b.d)
            out['move'] = out['plain']
            return out
        if at != 0 and abs(at) != a.d and self.hit('flipFirst'):                    # the first fraction is flipped
            xs[i] = self.new_frac(-a.d if at < 0 else a.d, abs(at))
            xs[i + 1] = self.new_frac(bt, b.d)
            out['move'] = out['plain']
            return out
        r = self.new_frac(-b.d if bt < 0 else b.d, abs(bt))
        xs[i + 1] = r
        out['move'] = lead + 'Flip $%s$ to get $%s$, and change the division to a multiplication.' % (was, frac_tex(r))
        return out

    def do_rec(self):
        x = self.xs[0]
        t = x.top
        self.pending = False
        if self.hit('recOpp'):                     # the opposite, not the reciprocal
            r = self.new(-t, x.d)
        else:
            r = self.new(-x.d if t < 0 else x.d, abs(t), True)
        self.xs[0] = r
        whole = WHOLE['rec'] if isinstance(r, Wh) else ''
        base = 'Flip the fraction: the numerator and the denominator trade places.'
        return {'type': 'flip', 'noEq': True, 'goal': 'Flip the fraction.', 'plain': 'Flip the fraction.',
                'move': base + (' The reciprocal of a negative number is negative, so the sign stays in front.' if t < 0 else '') + whole,
                'fade': base + ' Then decide the sign of the reciprocal.' + whole if t < 0 else None}

    def do_mul(self, i):
        xs = self.xs
        a, b = xs[i], xs[i + 1]
        ta, tb = a.top, b.top
        n, d, negs = ta * tb, a.d * b.d, (ta < 0) + (tb < 0)
        w = Fq(1, 0, 1)
        w.work = ([(ta, a.nu), '\\cdot', (tb, b.nu)], [(a.d, a.du), '\\cdot', (b.d, b.du)])
        self.put(i, w)
        work, _ = self.row()
        if abs(tb) != b.d and self.hit('flipMul'):                                  # the second fraction is flipped first
            n, d = ta * (-b.d if tb < 0 else b.d), a.d * abs(tb)
        elif a.d == b.d and a.d != 1 and self.hit('keepDen'):                       # the common denominator is kept
            d = a.d
        elif negs and n != 0 and self.hit('prodSign'):
            n = -n
        r = self.new(n, d, True)
        xs[i] = r
        whole = WHOLE['mul'] if isinstance(r, Wh) else ''
        base = 'Multiply the numerators, and multiply the denominators.'
        return {'type': 'mul', 'work': work,
                'move': base + (' Both fractions are negative, so the product is positive.' if negs == 2 else
                                ' One fraction is negative, so the product is negative.' if negs == 1 else '') + whole,
                'plain': 'Multiply the fractions.',
                'fade': base + ' Count the negative signs to find the sign of the product.' + whole if negs else None}

    def do_opp(self, i):
        b = self.xs[i + 1]
        self.xs[i + 1] = self.new_whole(-b.v) if isinstance(b, Wh) else self.new_frac(abs(b.top), abs(b.d))
        if not self.hit('subNeg'):                 # a - (-b) left as a - b
            self.ops[i] = '+'
        return {'type': 'opp', 'move': 'Subtracting a negative number is the same as adding its opposite. Rewrite the subtraction as an addition.',
                'plain': 'Rewrite the subtraction.'}

    def do_int(self, i):
        a, b, o = self.xs[i].v, self.xs[i + 1].v, self.ops[i]
        self.put(i, self.new_whole(a + b if o == '+' else a - b if o == '-' else a * b))
        move = 'Add $%d$ and $%d$.' % (a, b) if o == '+' else 'Subtract $%d$ from $%d$.' % (b, a) if o == '-' else 'Multiply $%d$ and $%d$.' % (a, b)
        return {'type': 'int', 'move': move, 'goal': 'Add.' if o == '+' else 'Subtract.' if o == '-' else 'Multiply.'}

    def do_lcd(self, i):
        xs = self.xs
        a, b, o = xs[i], xs[i + 1], self.ops[i]
        ta, tb, D = a.top, b.top, lcm(a.d, b.d)
        if (ta + tb != 0) if o == '+' else (tb > 0 and ta > tb and a.d > b.d):
            if self.hit('addAcross'):              # the tops are added and the bottoms are added
                self.put(i, self.new(ta + tb if o == '+' else ta - tb, a.d + b.d if o == '+' else a.d - b.d, True))
                return {'type': 'add' if o == '+' else 'sub', 'move': 'Add the fractions.' if o == '+' else 'Subtract the fractions.'}
        den = self.hit('denOnly')                  # the new denominator is written and the numerator is kept
        moved = []
        for j, x in ((i, a), (i + 1, b)):
            k = D // x.d
            if k == 1:
                continue
            moved.append((j, x, k))
            x.work = ([(x.top, x.nu), '\\cdot', (k, None)], [(x.d, x.du), '\\cdot', (k, None)])
        work, _ = self.row()
        for j, x, k in moved:
            xs[j] = self.new_frac(x.top if den else x.top * k, D)
        lead = 'The least common multiple of $%d$ and $%d$ is $%d$. ' % (a.d, b.d, D)
        if len(moved) == 2:
            move = lead + 'Rewrite each fraction with the denominator $%d$: multiply its numerator and its denominator by the same number.' % D
        else:
            move = lead + 'Rewrite $%s$ with the denominator $%d$: multiply its numerator and its denominator by $%d$.' % (frac_tex(moved[0][1]), D, moved[0][2])
        return {'type': 'lcd', 'work': work, 'move': move, 'plain': 'Rewrite the fractions so that they have a common denominator.',
                'fade': 'Find the least common multiple of the two denominators. Rewrite the fractions with that denominator: '
                        'multiply a numerator and its denominator by the same number.'}

    def do_add(self, i):
        xs = self.xs
        a, b, o = xs[i], xs[i + 1], self.ops[i]
        ta, tb, D = a.top, b.top, a.d
        n, d = (ta + tb if o == '+' else ta - tb), D
        w = Fq(1, 0, 1)
        w.work = ([(ta, a.nu), o, (tb, b.nu)], [(D, a.du)])
        self.put(i, w)
        work, _ = self.row()
        if o == '+':
            if ta < 0 and tb < 0:
                if self.hit('twoNeg'):
                    n = -n
            elif ta * tb < 0 and abs(ta) != abs(tb):
                s = abs(ta) + abs(tb)
                if self.hit('sumSign'):
                    n = s
                elif self.hit('sumSign'):
                    n = -s
                elif self.hit('sumSign'):
                    n = -n
            if self.hit('addAcross'):              # the bottoms are added too
                d = 2 * D
        elif ta < 0 and tb > 0:
            if self.hit('twoNeg'):                 # -2 - 3 worked as 5
                n = -n
        elif ta > 0 and tb > ta:
            if self.hit('sumSign'):                # 3 - 8 worked as 5
                n = -n
        xs[i] = self.new_whole(0) if n == 0 else self.new(n, d, True)
        return {'type': 'add' if o == '+' else 'sub', 'work': work,
                'move': 'The denominators are the same. %s the numerators, and keep the denominator.' % ('Add' if o == '+' else 'Subtract'),
                'plain': 'Add the fractions.' if o == '+' else 'Subtract the fractions.'}

    # ---- a missing number: 2/3 = ?/12
    def fill(self, prob):
        n, d, to = prob['n'], prob['d'], prob['to']
        up = to > d
        k = to // d if up else d // to
        ans = n * k if up else n // k
        o = '\\cdot' if up else '\\div'

        def fr(top, bot):
            return [P('\\dfrac{', fr='open')] + top + [P('}{', fr='mid')] + bot + [P('}', fr='close')]

        def num(v, **kw):
            return P(str(v), v, **kw)
        self.start, self.startR = fr([num(n)], [num(d)]), fr([P('?')], [num(to)])
        self.start_val = Fr(n, d)
        work = fr([num(n), P(o, op=True), num(k)], [num(d), P(o, op=True), num(k)])
        shift = to - d
        if self.hit('denOnly'):                    # the numerator is kept
            ans = n
        elif n + shift > 0 and n + shift != ans and self.hit('addSame'):           # the same number is added to the top and the bottom
            ans = n + shift
        move = 'The denominator changes from $%d$ to $%d$: it is %s by $%d$. %s the numerator by $%d$ too.' % (
            d, to, 'multiplied' if up else 'divided', k, 'Multiply' if up else 'Divide', k)
        self.steps.append({'type': 'scale', 'move': move, 'plain': GOAL['scale'], 'goal': GOAL['scale'], 'fade': None, 'work': work,
                           'line': fr([num(ans, uid=1, part='n')], [num(to, part='d')]), 'made': [1], 'noEq': False, 'simp': None, 'val': Fr(ans, to)})
        self.value = Fr(ans)

    # ---- the greatest common factor and the least common multiple of two numbers
    def lists(self, prob):
        a, b = prob['a'], prob['b']
        g, l, big, small = math.gcd(a, b), lcm(a, b), max(a, b), min(a, b)

        def listed(nums, more=False):
            return [P(',\\ '.join(str(x) for x in nums) + (',\\ \\ldots' if more else ''))]

        def step(kind, move, goal, line, made):
            self.steps.append({'type': kind, 'move': move, 'plain': move, 'goal': goal, 'fade': None, 'work': None, 'line': line, 'made': made,
                               'noEq': True, 'simp': None, 'val': None})

        def pick(v):
            return [P(str(v), v, 1, part='w')]
        if prob['kind'] == 'gcf':
            step('list', 'List the factors of $%d$.' % a, 'List the factors of the first number.', listed([x for x in range(1, a + 1) if a % x == 0]), [])
            step('list', 'List the factors of $%d$.' % b, 'List the factors of the second number.', listed([x for x in range(1, b + 1) if b % x == 0]), [])
            step('pick', 'Choose the largest number that is in both lists.', 'Choose the largest number in both lists.', pick(g), [0])
        else:
            step('list', 'List the multiples of the larger number, $%d$, until one of them can be divided evenly by $%d$.' % (big, small),
                 'List multiples of the larger number.', listed(list(range(big, l + 1, big)), True), [])
            step('pick', 'Choose the first multiple in the list that $%d$ divides evenly.' % small, 'Choose the first one the smaller number divides.', pick(l), [0])
        self.start = [P('\\text{GCF of }' if prob['kind'] == 'gcf' else '\\text{LCM of }'), P(str(a), a), P('\\text{ and }'), P(str(b), b)]
        self.start_val = None
        self.value = Fr(g if prob['kind'] == 'gcf' else l)

    def shape(self):
        return '>'.join(s['type'] for s in self.steps) + '|one'

    def start_tex(self):
        return ' '.join(p[0] for p in self.start) + (' = ' + ' '.join(p[0] for p in self.startR) if self.startR else '')


def work_out(src):
    """A problem and its chain, or Bad when the text is not a problem of this sheet."""
    prob = read_src(src)
    return prob, Twin(prob)


def injections(prob, base):
    """Every way one named mistake can be made in a problem: (key, place, the chain with the mistake)."""
    out = []
    for key in keys_of(prob['kind']):
        n = base.sites.get(key, 0)
        for at in list(range(n)) + (['all'] if n > 1 else []):
            try:
                tw = Twin(prob, {'key': key, 'at': at})
            except Bad:
                continue
            if tw.at is not None:
                out.append((key, at, tw))
    return out


def mistake_answers(prob, base, runs):
    """The wrong answers that named mistakes produce, in the order the page tries them."""
    out = []

    def add(key, at, value):
        if value == base.value or any(v == value for _, _, v in out):
            return
        out.append((key, at, value))
    k = prob['kind']
    if k == 'gcf':
        g = int(base.value)
        for i in range(g - 1, 0, -1):              # a common factor, but not the greatest
            if g % i == 0:
                add('notGreatest', 0, Fr(i))
        add('facMul', 0, Fr(lcm(prob['a'], prob['b'])))
        return out
    if k == 'lcm':
        add('notLeast', 0, Fr(prob['a'] * prob['b']))                               # a common multiple, but not the least
        if math.gcd(prob['a'], prob['b']) > 1:
            add('facMul', 0, Fr(math.gcd(prob['a'], prob['b'])))
        return out
    for key, at, tw in runs:
        add(key, at, tw.value)
    if k in ('value', 'rec') and base.value != 0:
        add('opposite', 0, -base.value)
    return out


def unsimplified(prob, base):
    """The answer a student gives who stops before the last simplifying step, as they would type it."""
    if prob['kind'] not in ('value', 'rec') or base.steps[-1]['type'] != 'simp':
        return None
    s = base.steps[-1]['simp']
    return {'key': 'notSimplest', 'text': '%d/%d' % (s['n'], s['d'])}


def skeleton(line):
    return ' '.join('#' if p[1] is not None else p[0] for p in line if not p[3])


def blank_wrongs(prob, base, step, idx, runs, mist):
    """The wrong numbers a blank recognizes: (mistake, number)."""
    st = base.steps[step]
    piece = st['line'][idx]
    value, shape = piece[1], skeleton(st['line'])
    nth = [k for k, p in enumerate(st['line']) if p[1] is not None].index(idx)
    out = []

    def add(key, val):
        if val == value or any(v == val for _, v in out):
            return
        out.append((key, val))
    for key, at, tw in runs:
        if at == 'all' or tw.at > step or step >= len(tw.steps) or skeleton(tw.steps[step]['line']) != shape:
            continue
        if any(tw.steps[k]['type'] != base.steps[k]['type'] for k in range(step + 1)):
            continue                               # other moves, so the line is another line
        add(key, [p[1] for p in tw.steps[step]['line'] if p[1] is not None][nth])
    if st['type'] == 'simp' and st['simp']:        # divided by a common factor that is not the greatest one, or not divided
        t, g = (st['simp']['d'] if piece[6] == 'd' else st['simp']['n']), st['simp']['g']
        for f in range(g - 1, 0, -1):
            if g % f == 0:
                add('notSimplest', t // f)
    if prob['kind'] in ('gcf', 'lcm'):
        for key, _, v in mist:
            add(key, int(v))
    if prob['kind'] in ('value', 'rec') and value != 0 and piece[6] != 'd':
        add('opposite', -value)
    return out


def expected_grade(prob, base, mist, text):
    """How a typed answer should be graded: (right or not, the named mistake or None)."""
    m = re.fullmatch(r'(-?\d+)(?:/(\d+))?', text)
    if not m or (m.group(2) is not None and int(m.group(2)) == 0):
        return (False, None)
    tn, whole = int(m.group(1)), m.group(2) is None
    td = 1 if whole else int(m.group(2))
    k, right = prob['kind'], base.value
    if k == 'fill':                                # the missing number, typed alone or over its denominator
        v = tn if whole or td == prob['to'] else None
        if v is not None and v == right:
            return (True, None)
        for key, _, val in mist:
            if v is not None and v == val:
                return (False, key)
        return (False, None)
    val = Fr(tn, td)
    if k in ('gcf', 'lcm'):
        r = int(right)
        if whole and tn == r:
            return (True, None)
        if whole and k == 'gcf' and 1 <= tn < r and r % tn == 0:
            return (False, 'notGreatest')
        if whole and k == 'lcm' and tn > r and tn % r == 0:
            return (False, 'notLeast')
        if not whole:
            return (False, None)
    elif val == right:
        return (True, None) if whole or (td > 1 and math.gcd(tn, td) == 1) else (False, 'notSimplest')
    for key, _, v in mist:
        if val == v:
            return (False, key)
    return (False, None)


def skills_that_fit(prob, base):
    """The skill tags that what a problem is made of allows."""
    k = prob['kind']
    if k == 'fill':
        return {'equiv', 'common'} if prob['to'] > prob['d'] else {'equiv'}
    if k in ('gcf', 'lcm', 'rec'):
        return {k}
    xs, ops = prob['xs'], prob['ops']
    neg = any(p[1] is not None and p[1] < 0 for line in [base.start] + [s['line'] for s in base.steps] for p in line)
    if len(xs) == 1:
        return {'negsign'} if neg else {'simp'}
    if neg:
        return {'neg'}
    wholes = [isinstance(x, Wh) for x in xs]
    if all(o in '*:' for o in ops):
        if len(xs) == 3:
            return {'muldiv'}
        if ops[0] == '*':
            return {'fracof', 'muldiv'} if any(wholes) else {'mul', 'muldiv'}
        return {'muldiv'} if wholes[1] else {'div', 'muldiv'}
    if all(o in '+-' for o in ops) and len(xs) == 2:
        if any(wholes):
            return {'whole'}
        return {'same'} if xs[0].d == xs[1].d else {'addsub'}
    return {'addsub', 'muldiv'}


# =========================================================================================================
# 5. one problem: the page's chain against everything above
# =========================================================================================================
def pieces_of(side):
    return [(p['t'], p.get('v'), p.get('u'), bool(p.get('s')), bool(p.get('o')), p.get('f'), p.get('p'), p.get('w')) for p in side['pieces']]


def shown(pieces):
    return ' '.join(p[0] for p in pieces)


def same_chain(model, tw, what, bad):
    """The page's chain against the second model's: every line piece by piece, and every sentence."""
    if pieces_of(model['start']) != tw.start:
        bad.append('%s: the first line is written "%s", expected "%s"' % (what, model['start']['tex'], shown(tw.start)))
    got_r = pieces_of(model['start']['R']) if model['start'].get('R') else None
    if got_r != tw.startR:
        bad.append('%s: the right side of the first line is %s, expected %s' % (what, got_r and shown(got_r), tw.startR and shown(tw.startR)))
    if [s['type'] for s in model['steps']] != [s['type'] for s in tw.steps]:
        bad.append('%s: the moves are %s, expected %s' % (what, '>'.join(s['type'] for s in model['steps']), '>'.join(s['type'] for s in tw.steps)))
        return False
    for i, (ms, ts) in enumerate(zip(model['steps'], tw.steps)):
        if pieces_of(ms['res']) != ts['line']:
            bad.append('%s: line %d is written "%s", expected "%s" (or a piece is marked another way)' % (what, i + 1, ms['res']['tex'], shown(ts['line'])))
        if ms['res']['made'] != ts['made']:
            bad.append('%s: line %d marks places %s as new, expected %s' % (what, i + 1, ms['res']['made'], ts['made']))
        if ms['res'].get('R') is not None:
            bad.append('%s: line %d has a right side' % (what, i + 1))
        if bool(ms['res'].get('noEq')) != ts['noEq']:
            bad.append('%s: line %d %s start with an equals sign' % (what, i + 1, 'should not' if ts['noEq'] else 'should'))
        if (ms['work'] is None) != (ts['work'] is None) or (ms['work'] and pieces_of(ms['work']) != ts['work']):
            bad.append('%s: the arithmetic over line %d is "%s", expected "%s"' % (what, i + 1, ms['work'] and ms['work']['tex'], ts['work'] and shown(ts['work'])))
        for k in ('move', 'plain', 'goal', 'fade'):
            if ms[k] != ts[k]:
                bad.append('%s: line %d, the %s sentence is "%s", expected "%s"' % (what, i + 1, k, ms[k], ts[k]))
        if ms.get('simp') != ts['simp']:
            bad.append('%s: line %d records the simplifying as %s, expected %s' % (what, i + 1, ms.get('simp'), ts['simp']))
    if Fr(*model['value']) != tw.value:
        bad.append('%s: the chain ends at %s, expected %s' % (what, Fr(*model['value']), tw.value))
    return True


def said_numbers(move, bad, what):
    """What a sentence says about its numbers, checked with plain arithmetic."""
    m = re.search(r'The greatest common factor of \$(\d+)\$ and \$(\d+)\$ is \$(\d+)\$', move)
    if m and math.gcd(int(m.group(1)), int(m.group(2))) != int(m.group(3)):
        bad.append('%s: "%s" names the wrong greatest common factor' % (what, move))
    m = re.search(r'The least common multiple of \$(\d+)\$ and \$(\d+)\$ is \$(\d+)\$', move)
    if m and lcm(int(m.group(1)), int(m.group(2))) != int(m.group(3)):
        bad.append('%s: "%s" names the wrong least common multiple' % (what, move))
    m = re.search(r'Flip \$(.+?)\$ to get \$(.+?)\$', move)
    if m and tex_value(m.group(1)) * tex_value(m.group(2)) != 1:
        bad.append('%s: "%s" names a fraction that is not the reciprocal' % (what, move))
    m = re.search(r'changes from \$(\d+)\$ to \$(\d+)\$: it is (multiplied|divided) by \$(\d+)\$', move)
    if m:
        d, to, k = int(m.group(1)), int(m.group(2)), int(m.group(4))
        if (d * k != to) if m.group(3) == 'multiplied' else (to * k != d):
            bad.append('%s: "%s" names the wrong factor' % (what, move))
    m = re.search(r'Rewrite \$(.+?)\$ with the denominator \$(\d+)\$: multiply its numerator and its denominator by \$(\d+)\$', move)
    if m:
        d = int(re.search(r'\{(\d+)\}$', m.group(1)).group(1))
        if d * int(m.group(3)) != int(m.group(2)):
            bad.append('%s: "%s" names the wrong factor' % (what, move))


def line_values(chain, kind, bad, what):
    """The value of every printed line, read from the line itself: (first line, [(arithmetic line, line)])."""
    if kind in ('gcf', 'lcm'):
        return None, []
    try:
        first = tex_value(chain['start']['tex'].replace('\\text{reciprocal of }', ''))
        vals = [(tex_value(st['work']['tex']) if st['work'] else None, tex_value(st['res']['tex'])) for st in chain['steps']]
    except Bad as e:
        bad.append('%s: a printed line cannot be read: %s' % (what, e))
        return None, None
    return first, vals


def check_problem(pid, p, deep):
    """Everything the page says about one problem.  Gives a list of what is off."""
    bad, src = [], p['src']
    try:
        prob = read_src(src)
        truth = value_of(prob)
        base = Twin(prob)
    except Bad as e:
        return ['this checker cannot work the problem out: %s' % e], None
    kind = prob['kind']
    if p.get('kind') != kind:
        bad.append('the page reads the problem as "%s", expected "%s"' % (p.get('kind'), kind))
    try:
        if sympy_value(prob) != truth:
            bad.append('sympy gives %s, exact arithmetic gives %s' % (sympy_value(prob), truth))
    except Exception as e:
        bad.append('sympy could not confirm the answer: %s' % e)
    if base.value != truth:
        bad.append('worked one move at a time the answer is %s, all at once it is %s' % (base.value, truth))
    if Fr(*p['value']) != truth or p['answerTex'] != tex_of(truth):
        bad.append('the page gives the answer %s (printed %s), the answer is %s' % (Fr(*p['value']), p['answerTex'], truth))
    if squash(p['stem']) != squash(base.start_tex()):
        bad.append('the problem is printed "%s", expected "%s"' % (p['stem'], base.start_tex()))
    if p['shape'] != base.shape():
        bad.append('the page lists the moves %s, expected %s' % (p['shape'], base.shape()))
    if p['label'] != ('? =' if kind == 'fill' else '='):
        bad.append('the answer box is labeled "%s"' % p['label'])
    if p['prompt'] != ('Simplify.' if kind == 'value' and len(prob['xs']) == 1 else ''):
        bad.append('the card says "%s" above the problem' % p['prompt'])
    if p['unsimplified'] != unsimplified(prob, base):
        bad.append('the answer before the last simplifying step is given as %s, expected %s' % (p['unsimplified'], unsimplified(prob, base)))
    # every printed line, read from the line itself
    first, vals = line_values(p, kind, bad, 'the chain')
    if kind in ('gcf', 'lcm'):
        a, b = prob['a'], prob['b']
        try:
            rows = [list_numbers(st['res']['tex']) for st in p['steps'][:-1]]
            if kind == 'gcf':
                for n, (nums, more) in zip((a, b), rows):
                    if more or nums != [x for x in range(1, n + 1) if n % x == 0]:
                        bad.append('the factors of %d are listed as %s' % (n, nums))
                both = set(rows[0][0]) & set(rows[1][0])
                if max(both) != truth:
                    bad.append('the largest number in both lists is %s, and the answer is given as %s' % (max(both), truth))
            else:
                nums, more = rows[0]
                big, small = max(a, b), min(a, b)
                if not more or nums != [big * (k + 1) for k in range(len(nums))] or [x for x in nums if x % small == 0] != [nums[-1]] or nums[-1] != truth:
                    bad.append('the multiples of %d are listed as %s, which should stop at the first one that %d divides' % (big, nums, small))
        except (Bad, IndexError, ValueError) as e:
            bad.append('a list cannot be read: %s' % e)
        if squash(p['steps'][-1]['res']['tex']) != str(truth):
            bad.append('the last line is "%s", not the answer' % p['steps'][-1]['res']['tex'])
    elif vals is not None:
        given = prob['xs'][0].value if kind == 'rec' else Fr(prob['n'], prob['d']) if kind == 'fill' else truth
        if first != given:
            bad.append('the problem as printed has the value %s, not %s' % (first, given))
        above = first
        for i, ((wv, rv), st) in enumerate(zip(vals, p['steps'])):
            if wv is not None and wv != above:
                bad.append('the arithmetic over line %d, "%s", has the value %s, and the line above has %s' % (i + 1, st['work']['tex'], wv, above))
            want = given if kind == 'fill' or (kind == 'rec' and not any(s['type'] == 'flip' for s in p['steps'][:i + 1])) else truth
            if rv != want:
                bad.append('line %d, "%s", has the value %s, not %s' % (i + 1, st['res']['tex'], rv, want))
            above = rv
        last = p['steps'][-1]['res']['tex']
        if squash(last) != (squash('\\dfrac{%d}{%d}' % (truth, prob['to'])) if kind == 'fill' else tex_of(truth)):
            bad.append('the last line is "%s", not the answer in simplest form' % last)
    if same_chain(p, base, 'the chain', bad):
        for i, st in enumerate(p['steps']):
            try:
                said_numbers(st['move'], bad, 'line %d' % (i + 1))
            except Bad as e:
                bad.append('line %d: a formula in its sentence cannot be read: %s' % (i + 1, e))
    if p['sites'] != base.sites:
        bad.append('the places where a mistake can be made are counted %s, expected %s' % (p['sites'], base.sites))
    # the answers that named mistakes produce
    runs = injections(prob, base)
    want = mistake_answers(prob, base, runs)
    got = [(m['key'], m['at'], Fr(*m['value'])) for m in p['mistakes']]
    if got != want:
        bad.append('the mistake answers are %s, expected %s' % ([(k, a, str(v)) for k, a, v in got], [(k, a, str(v)) for k, a, v in want]))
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
            what = 'mistake %s at place %s' % k
            if c['injectedAt'] != r.at:
                bad.append('%s: made on line %s, expected line %s' % (what, c['injectedAt'], r.at))
            if same_chain(c, r, what, bad) and k[1] != 'all' and kind in ('value', 'rec', 'fill'):
                _, rvals = line_values(c, kind, bad, what)
                above = first
                for i, (wv, rv) in enumerate(rvals or []):
                    if wv is not None and wv != above:
                        bad.append('%s: the arithmetic over line %d does not have the value of the line above it' % (what, i + 1))
                    if i < r.at and rv != vals[i][1]:
                        bad.append('%s: line %d comes before the mistake and has the value %s' % (what, i + 1, rv))
                    if i >= r.at and rv != (Fr(r.value, prob['to']) if kind == 'fill' else r.value):
                        bad.append('%s: line %d does not follow from the wrong line (%s, the chain ends at %s)' % (what, i + 1, rv, r.value))
                    above = rv
    return bad, (prob, base, runs, want)


# =========================================================================================================
# 6. typed answers: the expected results are written out here by hand; the page has to agree with every one
# =========================================================================================================
TYPED_READS = [
    # what is typed, and how it is read: (numerator, denominator, typed as a whole number)
    ('5', (5, 1, True)), ('-5', (-5, 1, True)), ('\u22125', (-5, 1, True)), (' 12 ', (12, 1, True)), ('+5', (5, 1, True)), ('(5)', (5, 1, True)),
    ('(-8)', (-8, 1, True)), ('0', (0, 1, True)), ('3/4', (3, 4, False)), ('-3/4', (-3, 4, False)), ('\u22123/4', (-3, 4, False)),
    ('6/8', (6, 8, False)), ('5/2', (5, 2, False)), (' 3 / 4 ', (3, 4, False)), ('- 3/4', (-3, 4, False)), ('(-5)/2', (-5, 2, False)),
    ('-(5/2)', (-5, 2, False)), ('(-5/2)', (-5, 2, False)), ('+3/4', (3, 4, False)), ('3/1', (3, 1, False)), ('0/5', (0, 5, False)),
    # not read: a mixed number, a decimal, a negative denominator, more than one bar, words
    ('1 1/2', None), ('2 3/4', None), ('1 2', None), ('0.75', None), ('.5', None), ('1.5/2', None), ('3/-4', None), ('3/(-4)', None),
    ('3/0', None), ('3/', None), ('/4', None), ('3/4/5', None), ('--3/4', None), ('3 4/', None), ('', None), ('  ', None), ('x', None),
    ('three fourths', None), ('3/4 + 1', None), ('= 3/4', None), ('75%', None), ('1,000', None), ('12345678', None), ('(3/4', None), ('3/4)', None),
]
TYPED_GRADES = [
    # the problem, what is typed, whether it counts as right, and the mistake it is taken for
    ('12/18', '2/3', True, None), ('12/18', '6/9', False, 'notSimplest'), ('12/18', '4/6', False, 'notSimplest'), ('12/18', '12/18', False, 'notSimplest'),
    ('12/18', '-2/3', False, 'opposite'), ('12/18', '3/2', False, None), ('12/18', '0.667', False, None), ('12/18', '', False, None),
    ('42/14', '3', True, None), ('42/14', '6/2', False, 'notSimplest'), ('42/14', '3/1', False, 'notSimplest'), ('42/14', '1/3', False, None),
    ('2/3 = ?/12', '8', True, None), ('2/3 = ?/12', '8/12', True, None), ('2/3 = ?/12', '2', False, 'denOnly'), ('2/3 = ?/12', '11', False, 'addSame'),
    ('2/3 = ?/12', '11/12', False, 'addSame'), ('2/3 = ?/12', '2/3', False, None), ('2/3 = ?/12', '9', False, None),
    ('9/12 = ?/4', '3', True, None), ('9/12 = ?/4', '9', False, 'denOnly'), ('9/12 = ?/4', '1', False, 'addSame'),
    ('gcf(12, 18)', '6', True, None), ('gcf(12, 18)', '3', False, 'notGreatest'), ('gcf(12, 18)', '2', False, 'notGreatest'),
    ('gcf(12, 18)', '1', False, 'notGreatest'), ('gcf(12, 18)', '36', False, 'facMul'), ('gcf(12, 18)', '4', False, None), ('gcf(12, 18)', '6/1', False, None),
    ('lcm(4, 6)', '12', True, None), ('lcm(4, 6)', '24', False, 'notLeast'), ('lcm(4, 6)', '36', False, 'notLeast'), ('lcm(4, 6)', '2', False, 'facMul'),
    ('lcm(4, 6)', '8', False, None),
    ('rec(3/4)', '4/3', True, None), ('rec(3/4)', '-3/4', False, 'recOpp'), ('rec(3/4)', '-4/3', False, 'opposite'), ('rec(3/4)', '3/4', False, None),
    ('rec(3/4)', '8/6', False, 'notSimplest'), ('rec(5)', '1/5', True, None), ('rec(5)', '-5', False, 'recOpp'), ('rec(-1/6)', '-6', True, None),
    ('3/8 : 3/4', '1/2', True, None), ('3/8 : 3/4', '9/32', False, 'noFlip'), ('3/8 : 3/4', '2', False, 'flipFirst'), ('3/8 : 3/4', '12/24', False, 'notSimplest'),
    ('3/4 * 2/9', '1/6', True, None), ('3/4 * 2/9', '27/8', False, 'flipMul'), ('3/4 * 2/9', '6/36', False, 'notSimplest'),
    ('2/5 * 4/5', '8/25', True, None), ('2/5 * 4/5', '8/5', False, 'keepDen'),
    ('6 * 2/3', '4', True, None), ('6 * 2/3', '2/3', False, 'wholeBoth'), ('6 * 2/3', '12/3', False, 'notSimplest'),
    ('1/2 + 1/3', '5/6', True, None), ('1/2 + 1/3', '2/5', False, 'addAcross'), ('1/2 + 1/3', '1/3', False, 'denOnly'), ('1/2 + 1/3', '2/6', False, 'denOnly'),
    ('3/4 + 2', '11/4', True, None), ('3/4 + 2', '5/4', False, 'wholeTop'), ('2 - 3/5', '7/5', True, None),
    ('-1/4 + (-2/4)', '-3/4', True, None), ('-1/4 + (-2/4)', '3/4', False, 'twoNeg'),
    ('-5/9 + 2/9', '-1/3', True, None), ('-5/9 + 2/9', '7/9', False, 'sumSign'), ('-5/9 + 2/9', '-7/9', False, 'sumSign'), ('-5/9 + 2/9', '1/3', False, 'sumSign'),
    ('-5/9 + 2/9', '-3/9', False, 'notSimplest'),
    ('1/2 - (-2/5)', '9/10', True, None), ('1/2 - (-2/5)', '1/10', False, 'subNeg'),
    ('(-6)/(-8)', '3/4', True, None), ('(-6)/(-8)', '-3/4', False, 'prodSign'), ('(-6)/(-8)', '6/8', False, 'notSimplest'),
    ('-2/3 * 4/5', '-8/15', True, None), ('-2/3 * 4/5', '8/15', False, 'prodSign'),
]
# texts outside the short form (the page's reader has to refuse each one) and texts inside it
BAD_TEXTS = ['3/4', '(-3)/4', '5', '-5', '2 + 3', '1/2 + 1/3 + 1/4 + 1/5', '3/1 + 1/2', '0/4 + 1/2', '1/2 + -1/3', '1/2 * -3', '-(1/2) + 1/3', '(1/2) + 1/3',
             '-1/(-2) + 1/3', '(-1/2) + 1/3', '(-3) + 1/2', '1/2 +', '+ 1/2', '1/2 x 1/3', '1/2 / 1/3', '1.5 + 1/2', 'a/2 + 1/3', '', '1/2 : 0', '1 1/2 + 1/3',
             '2/3 = ?/7', '2/3 = ?/3', '3/6 = ?/3', '2/3 + 1/2 = ?/6', '-2/3 = ?/6', '2/3 = 4/6', 'gcf(12, 12)', 'gcf(1, 5)', 'gcf(12)', 'lcm(4, 6) + 1',
             'rec(1)', 'rec(0)', 'rec(5/5)', 'rec((-3)/4)', 'rec(3/(-4))', 'rec(3/4', 'rec(1/2 + 1/3)', '1/2 - (-0)']
GOOD_TEXTS = ['12/18', '-12/18', '(-12)/18', '12/(-18)', '(-12)/(-18)', '2/3 * 5/7', '3/4 : 2/5', '1/4 + 2/3', '6 * 2/3', '2/3 * 6', '-2/3 * 3/4 + 5/6',
              '1/2 - (-3/4)', '1/2 * (-6)', '-6 * 1/2', '2/3 = ?/12', '9/12 = ?/4', 'gcf(12, 18)', 'lcm(4, 6)', 'lcm(6, 4)', 'rec(3/4)', 'rec(5)',
              'rec(-1/6)', 'rec(-5)', '2 + 3 * 1/2', '1/2 + 1/3 - 1/4', '3/(-4) + (-1)/2', '1/2 - (-3)', '4 : 2/3', '2/3 : 4']


MOST = 150          # the largest number a line of a new problem may show (frac_gen.js keeps to it, and a pattern may set less)


def takes(src):
    try:
        work_out(src)
        return True
    except Bad:
        return False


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


PLAIN = re.compile(r'^(-?)\\dfrac\{(\d+)\}\{(\d+)\}$')


def plain_number(f):
    """The value of a formula that is one whole number or one fraction with its sign in front, or None."""
    f = f.strip()
    if re.fullmatch(r'-?\d+', f):
        return Fr(int(f))
    m = PLAIN.match(f)
    return Fr(-int(m.group(2)) if m.group(1) else int(m.group(2)), int(m.group(3))) if m else None


def has_words(f):
    return re.search(r'[A-Za-z?]', re.sub(r'\\(dfrac|cdot|div|left|right|biggl|biggr)(?![A-Za-z])', '', f)) is not None


# ---- sentences that say how a sign comes out ----------------------------------------------------------------
def sign_set(case):
    """The signs a case can come out with, worked out here over many numbers."""
    def sg(v):
        return 'positive' if v > 0 else 'negative' if v < 0 else 'zero'
    pos = list(range(1, 10))
    neg = [-k for k in pos]
    fracs = [Fr(a, b) for a in pos for b in pos]
    if case == 'frac --':                           # a negative numerator over a negative denominator
        return {sg(Fr(a, 1) / b) for a in neg for b in neg}
    if case == 'frac one':                          # one negative number in a division
        return {sg(Fr(a, 1) / b) for a in neg for b in pos} | {sg(Fr(a, 1) / b) for a in pos for b in neg}
    if case in ('muldiv even', 'muldiv odd'):       # products and quotients of two or three fractions, by the count of negative ones
        import itertools
        out, some = set(), [Fr(1, 2), Fr(-1, 2), Fr(3, 4), Fr(-3, 4), Fr(5, 3), Fr(-5, 3)]
        for k in (2, 3):
            for xs in itertools.product(some, repeat=k):
                if sum(x < 0 for x in xs) % 2 == (case == 'muldiv odd'):
                    for ops in itertools.product('*:', repeat=k - 1):
                        out.add(sg(combine(xs, ops)))
        return out
    if case == 'add --':                            # two negative fractions added
        return {sg(-a + -b) for a in fracs[:30] for b in fracs[:30]}
    if case == 'mul --':                            # two negative whole numbers multiplied
        return {sg(a * b) for a in neg for b in neg}
    if case == 'muldiv --':                         # two negative fractions multiplied or divided
        return {sg(-a * -b) for a in fracs[:30] for b in fracs[:30]} | {sg(-a / -b) for a in fracs[:30] for b in fracs[:30]}
    if case == 'rec -':                             # the reciprocal of a negative number
        return {sg(1 / -a) for a in fracs}
    if case.startswith('value '):
        src = case[6:].strip()
        m = re.fullmatch(r'(-?\d+)(?:/(\d+))?', src)
        return {sg(Fr(int(m.group(1)), int(m.group(2) or 1)) if m else value_of(read_src(src)))}
    raise Bad('no case named "%s"' % case)


SIGN_WORD = re.compile(r'\b(never\s+|not\s+)?(?:a\s+)?(positive|negative)\b')
SIGN_SPOT = re.compile(r'\b(?:is|are|gives?|makes?|make|comes? out|came out|made|given)\s+(?:the\s+(?:whole\s+)?fraction\s+)?(?:never\s+|not\s+)?(?:a\s+)?(positive|negative)\b'
                       r'|\b(positive|negative)\s+(?:result|product|quotient|sum)\b')


def check_sign_rules(C, text):
    """Every sentence of the lesson that says how a sign comes out is listed in SIGN_RULES with its case, and is true
    of it (or, for a mistake the text shows, false of it)."""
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


# ---- word problems ------------------------------------------------------------------------------------------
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
        try:
            prob, base = work_out(w['src'])
            truth = value_of(prob)
        except Bad as e:
            fail('%s: %s' % (qid, e))
            continue
        if w.get('let'):
            fail('%s: a story on this sheet has no "let" line (there is no unknown to name)' % qid)
        if not w['label'] or w['label'].rstrip()[-1] in '.:?':
            fail('%s: the label names the answer, without a period or a colon ("%s")' % (qid, w['label']))
        if not w['story'].rstrip().endswith('?'):
            fail('%s: the story should end with its question' % qid)
        # the story's numbers are the numbers of the problem, each once
        story = []
        for f in formulas(w['story']):
            v = plain_number(f)
            if v is None:
                fail('%s: the story holds the formula $%s$; a story has plain numbers and fractions only' % (qid, f))
            else:
                story.append(v)
        for word, n in w.get('words', {}).items():
            if not re.search(r'\b%s\b' % re.escape(word), w['story']):
                fail('%s: "words" lists "%s", which the story does not say' % (qid, word))
            story.append(Fr(n))
        if prob['kind'] == 'fill':
            want = [Fr(prob['n'], prob['d']), Fr(prob['to'])]
        elif prob['kind'] == 'value' and len(prob['xs']) == 1:
            want = [Fr(abs(prob['xs'][0].n)), Fr(abs(prob['xs'][0].d))]            # a count over a count
        elif prob['kind'] in ('gcf', 'lcm'):
            want = [Fr(prob['a']), Fr(prob['b'])]
        else:
            want = [x.value for x in prob['xs']]
        if sorted(story) != sorted(want):
            fail('%s: the story has the numbers %s and the problem has %s' % (qid, sorted(str(x) for x in story), sorted(str(x) for x in want)))
        # the setup line ends with the problem itself, and its other formulas are numbers of the problem or readable pieces of it
        fs = formulas(w['setup'])
        if not fs or squash(fs[-1]) != squash(base.start_tex()):
            fail('%s: the setup line should end with the problem $%s$ (it ends with $%s$)' % (qid, base.start_tex(), fs[-1] if fs else ''))
        if not w['setup'].rstrip().endswith('$.'):
            fail('%s: the setup line should end with the problem and a period' % qid)
        allowed = set()
        for x in want:
            allowed.update((abs(x.numerator), x.denominator))
        for f in fs[:-1]:
            for n in re.findall(r'\d+', f):
                if int(n) not in allowed:
                    fail('%s: the setup line has the number %s, which is not in the problem' % (qid, n))
            try:
                tex_value(f)
            except Bad as e:
                fail('%s: a formula of the setup line cannot be read: %s' % (qid, e))
        # the closing sentence names the answer first; any other formula is a story number or is listed in "also"
        fa = [squash(f) for f in formulas(w['answer'])]
        if not fa or fa[0] != tex_of(truth):
            fail('%s: the closing sentence should name the answer, $%s$, first (it has %s)' % (qid, tex_of(truth), fa[:1]))
        also = []
        for e in w.get('also', []):
            m = re.fullmatch(r'F\(v, (\d+)\)', e)
            if e == 'v':
                also.append(tex_of(truth))
            elif e == '-v':
                also.append(tex_of(-truth))
            elif m and truth.denominator == 1:
                also.append('\\dfrac{%d}{%s}' % (truth, m.group(1)))
            else:
                fail('%s: "also" lists %s, which this checker cannot work out' % (qid, e))
        ok = set([tex_of(truth)] + [squash(f) for f in formulas(w['story'])] + also)
        for f in fa:
            if f not in ok:
                fail('%s: the closing sentence has $%s$, which is neither the answer, a number of the story, nor listed in "also"' % (qid, f))
        for t, e in zip(also, w.get('also', [])):
            if t not in fa:
                fail('%s: "also" lists %s, which the closing sentence does not name' % (qid, e))
        if qid in P and Fr(*P[qid]['value']) != truth:
            fail('%s: the page gives %s, the answer is %s' % (qid, Fr(*P[qid]['value']), truth))
    print('word problems: %d stories, each tied to its problem (numbers, setup line, closing sentence)' % len(items))


# ---- See It: the fraction bars ------------------------------------------------------------------------------
BARS_CUTS, BARS_MOST = [1, 2, 3, 4, 5, 6], 24
BARS_LABEL = {'add': 'Add the pieces', 'show': 'Show a common denominator', 'reset': 'Start over'}
BARS_FIXED = {'missed': 'Drop the pieces on the top bar to add them.', 'over': 'The pieces are added. Choose another pair of fractions, or press Start over.'}
BARS_BAD = ['1/2 + 1/2', '2/3 + 1/2', '1/7 + 1/5', '3/2 + 1/4', '1/2 - 1/4', '1/2 + 1/9', '1/2 * 1/3', '1/2', '0/2 + 1/3', '1/2 + 1/3 + 1/6']


def bfr(n, d):
    return '\\dfrac{%d}{%d}' % (n, d)


def bm(t):
    return '$%s$' % t


def bars_read(src):
    m = re.fullmatch(r'\s*(\d+)/(\d+)\s*\+\s*(\d+)/(\d+)\s*', src)
    if not m:
        raise Bad('the bars show a sum of two fractions')
    a, b = (int(m.group(1)), int(m.group(2))), (int(m.group(3)), int(m.group(4)))
    if not (Fr(0) < Fr(*a) < 1 and Fr(0) < Fr(*b) < 1) or a[1] == b[1] or Fr(*a) + Fr(*b) > 1:
        raise Bad('two fractions between 0 and 1 with different denominators, whose sum fits on one bar')
    l = lcm(a[1], b[1])
    if l > BARS_MOST or l // a[1] not in BARS_CUTS or l // b[1] not in BARS_CUTS:
        raise Bad('the common denominator is out of reach of the cuts')
    return a, b


class Bars(object):
    """The figure's state, kept here on its own: how each bar is cut, whether the pieces are added, and what it says."""
    def __init__(self, a, b):
        self.a, self.b = a, b
        self.reset()

    def reset(self):
        self.k1 = self.k2 = 1
        self.done = False
        self.msg = ('Each bar is one whole. The top bar shows %s and the bottom bar shows %s. Cut the bars until every piece is the same size. '
                    'Then drag the shaded pieces of the bottom bar onto the top bar.' % (bm(bfr(*self.a)), bm(bfr(*self.b))))

    def look(self):
        return self.a[1] * self.k1, self.a[0] * self.k1, self.b[1] * self.k2, self.b[0] * self.k2

    def can(self, act):
        m = re.fullmatch(r'cut([12]):(\d)', act)
        if act == 'reset':
            return self.done or self.k1 != 1 or self.k2 != 1
        if self.done:
            return False
        if m:
            k, top = int(m.group(2)), m.group(1) == '1'
            return k in BARS_CUTS and (self.a if top else self.b)[1] * k <= BARS_MOST and k != (self.k1 if top else self.k2)
        if act == 'show':
            l = lcm(self.a[1], self.b[1])
            return self.a[1] * self.k1 != l or self.b[1] * self.k2 != l
        return act in ('add', 'miss')

    def apply(self, act):
        a, b = self.a, self.b
        if not self.can(act):
            if self.done and act in ('add', 'miss'):
                self.msg = BARS_FIXED['over']
            return
        if act == 'reset':
            self.reset()
            return
        m = re.fullmatch(r'cut([12]):(\d)', act)
        if m:
            k, top = int(m.group(2)), m.group(1) == '1'
            if top:
                self.k1 = k
            else:
                self.k2 = k
            p1, s1, p2, s2 = self.look()
            q, name, other = (a, 'top', 'bottom') if top else (b, 'bottom', 'top')
            if k == 1:
                first = 'The %s bar is back to %s pieces, so it shows %s again.' % (name, bm(q[1]), bm(bfr(*q)))
            else:
                first = ('Each piece of the %s bar is cut into %s, so the bar has %s pieces and %s is written %s. The shaded amount has not changed.'
                         % (name, bm(k), bm(q[1] * k), bm(bfr(*q)), bm(bfr(q[0] * k, q[1] * k))))
            if p1 == p2:
                self.msg = first + (' Both bars now have %s pieces, so every piece is the same size. Drag the shaded pieces of the bottom bar onto the top bar, '
                                    'or press Add the pieces.' % bm(p1))
            else:
                self.msg = first + ' The %s bar has %s pieces, so the pieces of the two bars are still different sizes.' % (other, bm(p2 if top else p1))
            return
        if act == 'show':
            l = lcm(a[1], b[1])
            self.k1, self.k2 = l // a[1], l // b[1]
            p1, s1, p2, s2 = self.look()
            self.msg = ('The least common multiple of %s and %s is %s, so both bars are cut into %s pieces: %s and %s. '
                        'Now drag the shaded pieces of the bottom bar onto the top bar, or press Add the pieces.'
                        % (bm(a[1]), bm(b[1]), bm(p1), bm(p1), bm(bfr(*a) + ' = ' + bfr(s1, p1)), bm(bfr(*b) + ' = ' + bfr(s2, p2))))
            return
        if act == 'miss':
            self.msg = BARS_FIXED['missed']
            return
        p1, s1, p2, s2 = self.look()
        if p1 != p2:
            self.msg = ('Not yet. A piece of the top bar is %s of the whole and a piece of the bottom bar is %s, so the pieces cannot be counted together. '
                        'Cut the bars until every piece is the same size.' % (bm(bfr(1, p1)), bm(bfr(1, p2))))
            return
        n, l = s1 + s2, lcm(a[1], b[1])
        g = math.gcd(n, p1)
        t = 'Correct. %s pieces and %s pieces of the same size make %s pieces: %s.' % (bm(s1), bm(s2), bm(n), bm(bfr(s1, p1) + ' + ' + bfr(s2, p2) + ' = ' + bfr(n, p1)))
        if g > 1:
            t += ' The sum can be simplified: %s.' % bm(bfr(n, p1) + ' = ' + ('1' if p1 // g == 1 else bfr(n // g, p1 // g)))
        if p1 > l:
            t += ' The least common denominator, %s, would also work, with fewer pieces.' % bm(l)
        self.done, self.msg = True, t

    def eq(self):
        p1, s1, p2, s2 = self.look()
        t = bfr(*self.a) + ' + ' + bfr(*self.b)
        n = s1 + s2
        g = math.gcd(n, p1)
        if self.k1 != 1 or self.k2 != 1:
            t += ' = ' + bfr(s1, p1) + ' + ' + bfr(s2, p2)
        if self.done:
            t += ' = ' + bfr(n, p1)
            if g > 1:
                t += ' = ' + ('1' if p1 // g == 1 else bfr(n // g, p1 // g))
        return t

    def say(self):
        p1, s1, p2, s2 = self.look()
        if self.done:
            return 'One bar cut into %d equal pieces. %d pieces are shaded green and %d pieces are shaded gold, %d in all. The bottom bar is empty.' % (p1, s1, s2, s1 + s2)
        return ('Two bars of the same length. The top bar is cut into %d equal pieces and %d are shaded. The bottom bar is cut into %d equal pieces and %d are shaded.'
                % (p1, s1, p2, s2))


def check_figure(C, fig):
    if fig['labels'] != BARS_LABEL:
        fail('See It: the buttons read %s' % fig['labels'])
    if fig['cuts'] != BARS_CUTS or fig['most'] != BARS_MOST:
        fail('See It: a piece can be cut into %s pieces and a bar holds %s at most; expected %s and %s' % (fig['cuts'], fig['most'], BARS_CUTS, BARS_MOST))
    if fig['fixed'] != BARS_FIXED:
        fail('See It: a fixed message changed: %s' % fig['fixed'])
    for name in ('Add the pieces', 'Show a common denominator'):
        if name not in C.SEE['howto']:
            fail('See It: the how-to should name the button "%s"' % name)
    if not all(fig['refused']) or len(fig['refused']) != len(BARS_BAD):
        fail('See It: a sum the bars cannot show was taken: %s' % [s for s, r in zip(BARS_BAD, fig['refused']) if not r])
    for src in BARS_BAD:
        try:
            bars_read(src)
            fail('See It: this checker takes %s, which the bars cannot show' % src)
        except Bad:
            pass
    acts = ['add', 'show', 'reset', 'miss'] + ['cut%d:%d' % (bar, k) for k in BARS_CUTS for bar in (1, 2)]
    n_steps = n_added = 0
    kinds, larger = set(), False
    for pre in fig['presets']:
        src = pre['src']
        try:
            a, b = bars_read(src)
        except Bad as e:
            fail('See It  %s: %s' % (src, e))
            continue
        if [list(a), list(b)] != [pre['a'], pre['b']]:
            fail('See It  %s: the figure reads the fractions as %s and %s' % (src, pre['a'], pre['b']))
        total, l = Fr(*a) + Fr(*b), lcm(a[1], b[1])
        kinds.add('multiple' if l in (a[1], b[1]) else 'coprime' if l == a[1] * b[1] else 'shared')
        for name, trail in sorted(pre['walks'].items()):
            st = Bars(a, b)
            for t in trail:
                what = 'See It  %s, walk "%s", after %s' % (src, name, t['act'])
                if t['act'] == 'start':
                    st = Bars(a, b)                 # a walk may start over from the first picture
                else:
                    st.apply(t['act'])
                n_steps += 1
                if (t['k1'], t['k2'], t['done']) != (st.k1, st.k2, st.done):
                    fail('%s: the bars are cut %s and %s, added: %s; expected %s and %s, added: %s' % (what, t['k1'], t['k2'], t['done'], st.k1, st.k2, st.done))
                    break
                if t['msg'] != st.msg:
                    fail('%s: the figure says "%s", expected "%s"' % (what, t['msg'], st.msg))
                if t['eq'] != st.eq():
                    fail('%s: the line under the bars is "%s", expected "%s"' % (what, t['eq'], st.eq()))
                if t['say'] != st.say():
                    fail('%s: the picture is described as "%s", expected "%s"' % (what, t['say'], st.say()))
                want_can = {x: st.can(x) for x in acts}
                if t['can'] != want_can:
                    fail('%s: the buttons that can be pressed are %s, expected %s' % (what, sorted(k for k, v in t['can'].items() if v), sorted(k for k, v in want_can.items() if v)))
                lk = t['look']
                if (lk['p1'], lk['s1'], lk['p2'], lk['s2'], lk['match']) != st.look() + (st.look()[0] == st.look()[2],):
                    fail('%s: the pieces are counted %s' % (what, lk))
                # what the figure shows is true: the shaded amounts never change, and every equation holds
                if Fr(lk['s1'], lk['p1']) != Fr(*a) or Fr(lk['s2'], lk['p2']) != Fr(*b):
                    fail('%s: the shaded amounts changed' % what)
                try:
                    parts = [tex_value(x) for x in t['eq'].split('=')]
                    if len(set(parts)) != 1 or parts[0] != total:
                        fail('%s: the line under the bars, "%s", is not true' % (what, t['eq']))
                    if t['done'] and squash(t['eq'].split('=')[-1]) != tex_of(total) and math.gcd((lk['s1'] + lk['s2']), lk['p1']) > 1:
                        fail('%s: the sum is not given in simplest form' % what)
                    for f in formulas(t['msg']):
                        if '=' in f and len({tex_value(x) for x in f.split('=')}) != 1:
                            fail('%s: the figure says $%s$, which is not true' % (what, f))
                except Bad as e:
                    fail('%s: a formula cannot be read: %s' % (what, e))
                if t['done']:
                    if lk['p1'] != lk['p2']:
                        fail('%s: the pieces were added while they were different sizes' % what)
                    if t['act'] == 'add' and t['msg'].startswith('Correct.'):
                        n_added += 1
                        if lk['p1'] > l:
                            larger = True
        ends = [t for trail in pre['walks'].values() for t in trail if t['done']]
        if not ends:
            fail('See It  %s: no walk reaches the sum' % src)
    for k in ('multiple', 'coprime', 'shared'):
        if k not in kinds:
            fail('See It: no pair of fractions whose denominators are %s' % {'multiple': 'a number and one of its multiples', 'coprime': 'without a common factor',
                                                                           'shared': 'neither of these: they share a factor, so the least common denominator is smaller than their product'}[k])
    if not larger:
        fail('See It: no walk adds the pieces with a common denominator larger than the least one')
    # the "try this" line names a pair and a number of pieces: both have to be within reach
    m = re.search(r'choose \$(\\dfrac\{\d+\}\{\d+\} \+ \\dfrac\{\d+\}\{\d+\})\$ again and cut both bars into \$(\d+)\$ pieces', C.SEE['try'])
    if not m:
        fail('See It: the "try this" line should name a pair of fractions and a number of pieces to cut both bars into')
    else:
        want = [x for x in C.SEE['presets'] if squash(x.replace('/', '}{')) in squash(m.group(1)).replace('\\dfrac{', '')]
        nums = [int(x) for x in re.findall(r'\d+', m.group(1))]
        src = '%d/%d + %d/%d' % tuple(nums)
        pieces = int(m.group(2))
        if src not in C.SEE['presets']:
            fail('See It: the "try this" line names %s, which is not one of the pairs' % src)
        elif pieces % nums[1] or pieces % nums[3] or pieces // nums[1] not in BARS_CUTS or pieces // nums[3] not in BARS_CUTS or pieces > BARS_MOST \
                or pieces == lcm(nums[1], nums[3]):
            fail('See It: the "try this" line asks for %d pieces, which the cuts of %s cannot make, or which is the least common denominator' % (pieces, src))
    print('See It: %d pairs of fractions, %d button presses and drags followed with a second model of the bars; %d sums added, each equation read back and true'
          % (len(fig['presets']), n_steps, n_added))


# ---- Find the Mistake: could another choice be said of the wrong line? ---------------------------------------
def too_close(c, prob, base, tw):
    """Why a choice that is not the item's mistake could still be said of its wrong line, or None."""
    at = tw.at
    right, wrong = base.steps[at]['line'], tw.steps[at]['line']
    kind = base.steps[at]['type']
    if c == 'prodSign' and kind in ('mul', 'sign', 'flip') and len(right) == len(wrong):
        diff = [(a[1], b[1]) for a, b in zip(right, wrong) if a[:2] != b[:2]]
        if diff and all(a is not None and b is not None and a == -b for a, b in diff):
            return 'that line turns around the sign of a product or a quotient'
    if c in ('sumSign', 'twoNeg') and kind in ('add', 'sub') and tw.steps[at]['type'] == kind:
        try:
            if Twin(prob, {'key': c, 'step': at}).at == at:
                return 'that line is a wrong sum, and the sentence fits any wrong sum of those signs'
        except Bad:
            pass
    return None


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
    cmd = [V.node_bin(), os.path.join(HERE, 'tools', 'dump_frac.js'), data_path, str(nfull), str(nruns)]
    if C.SHEET.get('figure'):
        cmd.append(os.path.join(sheet_dir, C.SHEET['figure']))
    env = dict(os.environ, AF_TYPED=json.dumps({'reads': [t for t, _ in TYPED_READS], 'grades': [[s, t] for s, t, _, _ in TYPED_GRADES],
                                                'bad': BAD_TEXTS, 'good': GOOD_TEXTS}), AF_BARS_BAD=json.dumps(BARS_BAD))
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
    if (dump['valueKeys'], dump['fillKeys'], dump['recKeys']) != (VALUE_KEYS, FILL_KEYS, REC_KEYS):
        fail('the page tries the named mistakes in the order %s, %s, %s; expected %s, %s, %s'
             % (dump['valueKeys'], dump['fillKeys'], dump['recKeys'], VALUE_KEYS, FILL_KEYS, REC_KEYS))
    if dump['goal'] != GOAL:
        fail('the short names of the moves are %s, expected %s' % (dump['goal'], GOAL))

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
    n_graded = 0
    for g in dump['grades']:
        if g['id'] not in worked:
            continue
        prob, base, runs, mist = worked[g['id']]
        want_texts = [text_of(base.value)] + [text_of(v) for _, _, v in mist] + [text_of(base.value + 1000)]
        if unsimplified(prob, base):
            want_texts.append(unsimplified(prob, base)['text'])
        if prob['kind'] == 'fill':
            want_texts.append('%d/%d' % (base.value, prob['to']))
        if [r['typed'] for r in g['results']] != want_texts:
            fail('%s: the answers tried are %s, expected %s' % (g['id'], [r['typed'] for r in g['results']], want_texts))
            continue
        for r in g['results']:
            n_graded += 1
            want = expected_grade(prob, base, mist, r['typed'])
            if (r['ok'], r['key']) != want:
                fail('%s  %s: the typed answer %s is graded %s, expected %s' % (g['id'], prob['src'], r['typed'], (r['ok'], r['key']), want))
        if not g['results'][0]['ok']:
            fail('%s: the right answer, %s, is not accepted' % (g['id'], want_texts[0]))
        for (key, _, v), r in zip(mist, g['results'][1:]):
            if r['ok'] or r['key'] != key:
                fail('%s: the answer %s of the mistake "%s" is graded %s' % (g['id'], r['typed'], key, (r['ok'], r['key'])))
            if key not in C.MISTAKES:
                fail('%s: the mistake "%s" is not in the tag table' % (g['id'], key))
    print('grading: %d typed answers graded as expected: each right answer, each named mistake\'s answer, an answer left unsimplified, another number' % n_graded)

    # ---- blanks
    by_item, n_blank, n_echo = {}, 0, 0
    for b in dump['blanks']:
        by_item.setdefault(b['id'], []).append(b)
    for ln in D['learn']:
        for it in ln['faded'] + ln['quick']:
            pid = it['id']
            if pid not in worked:
                continue
            prob, base, runs, mist = worked[pid]
            p = P[pid]
            got = by_item.get(pid, [])
            if len(got) != len(it['blanks']):
                fail('%s: %d blanks listed, %d described' % (pid, len(it['blanks']), len(got)))
            if len({(b['step'], b['idx']) for b in got}) != len(got):
                fail('%s: a blank is listed twice' % pid)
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
                if b['value'] != piece[1] or not b['numOnly']:
                    fail('%s: blank %d expects %s, the number there is %s' % (pid, b['k'] + 1, b['value'], piece[1]))
                want = blank_wrongs(prob, base, b['step'], b['idx'], runs, mist)
                if [(w['key'], w['value']) for w in b['wrong']] != want:
                    fail('%s: blank %d recognizes the wrong numbers %s, expected %s' % (pid, b['k'] + 1, [(w['key'], w['value']) for w in b['wrong']], want))
                for w in b['wrong']:
                    if w['key'] not in C.MISTAKES:
                        fail('%s: blank %d names the mistake "%s", which is not in the tag table' % (pid, b['k'] + 1, w['key']))
                tries = {str(piece[1]): (True, None), str(piece[1] + 1000): (False, None), '1/2': (False, None), '': (False, None), 'x': (False, None)}
                for key, v in want:
                    tries[str(v)] = (False, key)
                for r in b['graded']:
                    if (r['ok'], r['key']) != tries.get(r['typed'], (False, None)):
                        fail('%s: blank %d grades the entry "%s" as %s, expected %s' % (pid, b['k'] + 1, r['typed'], (r['ok'], r['key']), tries.get(r['typed'])))
                if [r['typed'] for r in b['graded'][:len(want) + 1]] != [str(piece[1])] + [str(v) for _, v in want]:
                    fail('%s: blank %d was not tried with its own number and each wrong number' % (pid, b['k'] + 1))
                if piece[2] is None:
                    fail('%s: blank %d is on a number the page cannot follow down the chain' % (pid, b['k'] + 1))
                    continue
                uids[piece[2]] = (b['step'], piece[1])
                lines_with.add(b['step'])
            # a number that sits in a blank is not printed on a later line: the page shows the student's own entry there
            for i, st in enumerate(p['steps']):
                for row in (st['work'], st['res']):
                    for q in (row['pieces'] if row else []):
                        if q.get('u') in uids and (i > uids[q['u']][0] or row is st['work']):
                            n_echo += 1
                label = st['goal'] if it['mode'] == 'quick' else (st['fade'] or st['move'])
                named = {int(x) for f in formulas(label) for x in re.findall(r'\d+', f)}
                for u, (at, v) in uids.items():
                    if i >= at and abs(v) in named:
                        fail('%s: the label of line %d ("%s") names %s, the number of a blank on line %d' % (pid, i + 1, label, abs(v), at + 1))
            need = {i for i, st in enumerate(base.steps) if st['made']}
            if it['mode'] == 'quick' and lines_with != need:
                fail('%s: a Quick Check line has no blank (lines with one: %s; lines that produce a number: %s)' % (pid, sorted(x + 1 for x in lines_with), sorted(x + 1 for x in need)))
            if len(base.steps) - 1 not in lines_with:
                fail('%s: the last line should be a blank' % pid)
            if it['skill'] not in skills or skills[it['skill']][2] != ln['tab']:
                fail('%s: its skill tag "%s" does not belong to this tab' % (pid, it['skill']))
            fit = skills_that_fit(prob, base)
            if it['skill'] not in fit:
                fail('%s  %s: tagged "%s", and what it is made of fits %s' % (pid, it['src'], it['skill'], sorted(fit)))
            if it['mode'] == 'faded' and not it.get('work'):
                fail('%s: a faded example shows the line of arithmetic above each result' % pid)
    print('blanks: %d blanks, each on a number its line produced, with the wrong numbers it recognizes; %d later places repeat a blank as the student\'s own entry'
          % (n_blank, n_echo))

    # ---- Find the Mistake
    lines_at, right_pos, longest = [], [], 0
    for f, src in zip(dump['find'], D['find']):
        pid = f['id']
        if pid not in worked:
            continue
        prob, base, runs, mist = worked[pid]
        key = f['inj']['key']
        if prob['kind'] != 'value':
            fail('%s: Find the Mistake takes an expression; the lines of this kind of problem are not joined by equals signs' % pid)
            continue
        try:
            tw = Twin(prob, f['inj'])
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
        first, vals = line_values(f['chain'], 'value', bad, 'the chain with the mistake')
        for b in bad:
            fail('%s: %s' % (pid, b))
        if vals:
            above = first
            for i, (wv, rv) in enumerate(vals):
                if i < tw.at and rv != base.value:
                    fail('%s: line %d comes before the mistake and should be true' % (pid, i + 1))
                if i == tw.at and rv == above:
                    fail('%s: the wrong line has the same value as the line above it, so it is not wrong' % pid)
                if i > tw.at and rv != vals[tw.at][1]:
                    fail('%s: line %d does not follow from the wrong line' % (pid, i + 1))
                above = rv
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
                other = Twin(prob, {'key': c, 'step': tw.at})
                if other.at == tw.at and other.steps[tw.at]['line'] == tw.steps[tw.at]['line']:
                    fail('%s: the choice "%s" would produce the same wrong line, so two choices are right' % (pid, c))
            except Bad:
                pass
            close = too_close(c, prob, base, tw)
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
        elif src['skill'] not in skills_that_fit(prob, base):
            fail('%s  %s: tagged "%s", and what it is made of fits %s' % (pid, src['src'], src['skill'], sorted(skills_that_fit(prob, base))))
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
        if info['limit'] > MOST:
            fail('pattern %s lets numbers up to %s into a new problem (%d at most, so that the arithmetic stays small)' % (name, info['limit'], MOST))
        shapes = info['shapes']
        ok_shape = (lambda s, shapes=shapes: re.search(shapes['re'], s) is not None) if isinstance(shapes, dict) else (lambda s, shapes=shapes: s in shapes)
        for p in items:
            n_fresh += 1
            bad, w = check_problem(name, p, 'runs' in p)
            for b in bad[:3]:
                fail('fresh %s  %s: %s' % (name, p['src'], b))
            if not w:
                continue
            prob, base, runs, mist = w
            if not p['accept'] or not ok_shape(base.shape()):
                fail('fresh %s  %s: its moves (%s) are not ones the pattern allows' % (name, p['src'], base.shape()))
            if base.value == 0:
                fail('fresh %s  %s: the answer is 0' % (name, p['src']))
            rows = [base.start] + [s['line'] for s in base.steps] + [s['work'] for s in base.steps if s['work']]
            big = [q[1] for row in rows for q in row if q[1] is not None and abs(q[1]) > min(info['limit'], MOST)]
            if big:
                fail('fresh %s  %s: the number %s is larger than the pattern allows (%s)' % (name, p['src'], big[0], min(info['limit'], MOST)))
            fit = skills_that_fit(prob, base)
            if skill not in fit:
                fail('fresh %s  %s: the pattern is tagged "%s", and what the problem is made of fits %s' % (name, p['src'], skill, sorted(fit)))
        seen = set()
        for src, stem, value, types in info['lines']:
            n_ans += 1
            seen.add(src)
            try:
                prob, base = work_out(src)
                truth = value_of(prob)
            except Bad as e:
                fail('fresh %s  %s: %s' % (name, src, e))
                continue
            if truth != Fr(*value) or truth == 0 or base.value != truth:
                fail('fresh %s  %s: the page gives %s, the answer is %s' % (name, src, Fr(*value), truth))
            if types != '>'.join(s['type'] for s in base.steps) or not ok_shape(types + '|one'):
                fail('fresh %s  %s: its moves (%s) are not the ones expected (%s), or not ones the pattern allows' % (name, src, types, base.shape()))
            if squash(stem) != squash(base.start_tex()):
                fail('fresh %s  %s: printed as "%s"' % (name, src, stem))
            if skill not in skills_that_fit(prob, base):
                fail('fresh %s  %s: the pattern is tagged "%s", and what the problem is made of fits %s' % (name, src, skill, sorted(skills_that_fit(prob, base))))
        need = 8 if quick else 15
        if len(seen) < need:
            fail('pattern %s makes only %d different problems in %d tries (at least %d expected)' % (name, len(seen), len(info['lines']), need))
    print('fresh problems: %d patterns; %d problems checked in full and %d more answers worked out here' % (len(dump['samples']), n_fresh, n_ans))

    # ---- typed answers and the reader of the short text form
    for (text, want), got in zip(TYPED_READS, dump['typed']['reads']):
        if got != (None if want is None else list(want)):
            fail('the typed entry %r is read as %s, expected %s' % (text, got, want))
    for (src, text, ok, key), got in zip(TYPED_GRADES, dump['typed']['grades']):
        if got != [ok, key]:
            fail('%s: the typed entry %r is graded %s, expected %s' % (src, text, got, [ok, key]))
        try:                                          # the same case through this checker's own grading, so the two tables cannot drift apart
            prob, base = work_out(src)
            mist = mistake_answers(prob, base, injections(prob, base))
            if re.fullmatch(r'-?\d+(/\d+)?', text) and expected_grade(prob, base, mist, text) != (ok, key):
                fail('%s: this checker grades %r as %s, and the table says %s' % (src, text, expected_grade(prob, base, mist, text), (ok, key)))
        except Bad as e:
            fail('%s: %s' % (src, e))
    for text, got in zip(BAD_TEXTS, dump['typed']['reject']):
        mine = not takes(text)
        if not got or not mine:
            fail('the text %r is outside the short form and should be refused (page: %s, checker: %s)' % (text, 'refused' if got else 'read', 'refused' if mine else 'read'))
    for text, got in zip(GOOD_TEXTS, dump['typed']['take']):
        mine = takes(text)
        if not got or not mine:
            fail('the text %r is in the short form and should be read (page: %s, checker: %s)' % (text, 'read' if got else 'refused', 'read' if mine else 'refused'))
    # every form the reader takes is worked out in full by both models, the forms no printed problem uses included
    # (the reciprocal of a negative number, a whole number divided by a fraction): a later sheet or a tutor's own
    # problem can use them, and their lines and sentences have to be right too
    if len(dump['typed'].get('full', [])) != len(GOOD_TEXTS):
        fail('the page\'s model did not work out the %d forms of the short text' % len(GOOD_TEXTS))
    for text, p in zip(GOOD_TEXTS, dump['typed'].get('full', [])):
        if 'error' in p:
            fail('the form %r: the page\'s model stopped (%s)' % (text, p['error']))
            continue
        bad, _ = check_problem('form', p, True)
        for b_ in bad[:3]:
            fail('the form %r: %s' % (text, b_))
    print('typed answers: %d entries read and %d graded as written out by hand; %d texts refused and %d read by both readers'
          % (len(TYPED_READS), len(TYPED_GRADES), len(BAD_TEXTS), len(GOOD_TEXTS)))

    # ---- the three opening questions
    if len(D['prereq']) != 3:
        fail('the opening check should have 3 questions')
    for q, src in zip(D['prereq'], C.PREREQ):
        kind = src['check'][0]
        if kind == 'sum':
            truth = src['check'][1] + src['check'][2]
        elif kind == 'product':
            truth = src['check'][1] * src['check'][2]
        elif kind == 'factor':
            truth = max(x for x in range(1, src['check'][1]) if src['check'][1] % x == 0)
        else:
            fail('%s: no way to work out a question of the kind "%s"' % (q['id'], kind))
            continue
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
        if p['unsimplified']:
            used_mistakes.add('notSimplest')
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
    for key in VALUE_KEYS + FILL_KEYS + REC_KEYS + GRADE_KEYS:
        if key not in C.MISTAKES:
            fail('the page can report the mistake "%s", which is not in the tag table' % key)
    for key in sorted(set(C.MISTAKES) - set(VALUE_KEYS + FILL_KEYS + REC_KEYS + GRADE_KEYS)):
        fail('the tag table names the mistake "%s", which the page never reports' % key)
    ids = [v[0] for v in skills.values()]
    if len(set(ids)) != len(ids):
        fail('two skills share an id')
    for key, (mid, what, check) in C.MISTAKES.items():
        if not what.endswith('.') or not check.endswith('.') or (key != 'unclassified' and not check.startswith(('Check ', 'Compare '))):
            fail('mistake %s: its two sentences should end with a period, and the second should start with "Check"' % key)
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
                prob, base, runs, mist = worked[q['id']]
                fit = skills_that_fit(prob, base)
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
        if q['id'] in worked and q['skill'] not in skills_that_fit(*worked[q['id']][:2]):
            fail('%s  %s: tagged "%s", and what it is made of fits %s' % (q['id'], q['src'], q['skill'], sorted(skills_that_fit(*worked[q['id']][:2]))))
    if D['sheet']['exitBar'] != 9 or D['sheet']['exitMode'] != 'one':
        fail('the Exit Ticket bar should be 9 of 10, and its answers numbers')
    if len(D['find']) != 5:
        fail('Find the Mistake has %d items, 5 expected' % len(D['find']))
    for ln in D['learn']:
        if len(ln['faded']) != 2 or len(ln['quick']) != 8:
            fail('tab %s has %d faded examples and %d Quick Check questions (2 and 8 expected)' % (ln['tab'], len(ln['faded']), len(ln['quick'])))
        if not ln['worked']:
            fail('tab %s has no worked example' % ln['tab'])
    for w, q in zip(C.WORD['items'], D['word']['items']):
        if q['id'] in worked and w['skill'] not in skills_that_fit(*worked[q['id']][:2]):
            fail('%s  %s: tagged "%s", and what it is made of fits %s' % (q['id'], w['src'], w['skill'], sorted(skills_that_fit(*worked[q['id']][:2]))))
    srcs = {}
    for pid, p in P.items():
        srcs.setdefault(re.sub(r'\s+', '', p['src']), []).append(pid)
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
        for mid in sorted(new - {v[0] for v in C.MISTAKES.values()}):
            fail('NEW_MISTAKES lists "%s", which the tag table does not use' % mid)
        for mid in sorted(new ^ set(getattr(C, 'NEW_MISTAKE_TEXT', {}))):
            fail('NEW_MISTAKES and NEW_MISTAKE_TEXT do not name the same ids ("%s")' % mid)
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
            if has_words(f):
                fail('the formula $%s$ has a letter, a word or a question mark and is not listed in FORMULAS' % f)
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
            a, b = tex_value(left), tex_value(right)
            if equal in ('<', '>'):
                if not (a < b if equal == '<' else a > b):
                    fail('IDENTITIES: $%s$ is not %s than $%s$' % (left, 'less' if equal == '<' else 'greater', right))
            elif (a == b) != equal:
                fail('IDENTITIES: $%s$ and $%s$ are %s, and the list says they are %s' % (left, right, 'not equal' if equal else 'equal', 'equal' if equal else 'not equal'))
        except Bad as e:
            fail('IDENTITIES: cannot read $%s$ or $%s$: %s' % (left, right, e))
        sides.update((squash(left), squash(right)))
    lesson = [ln[k] for ln in C.LEARN for k in ('intro', 'steps', 'note', 'mistakes')] + [C.SEE['try'], C.SEE['idea'], C.SEE['intro']]
    loose = []

    def gather(x):
        if isinstance(x, str):
            loose.extend(f for f in formulas(x) if not re.match(r'^-?\d+$', f) and f not in listed)
        else:
            for y in x:
                gather(y)
    gather(lesson)
    for f in sorted(set(loose)):
        if squash(f) not in sides and '=' not in f:
            fail('the lesson formula $%s$ is in no line of IDENTITIES, so nothing confirms what the text says about it' % f)
    why = P['why']
    if '$%s$' % tex_of(Fr(*why['value'])) not in C.WHY['after']:
        fail('Why It Matters: the closing lines should name the value, %s' % tex_of(Fr(*why['value'])))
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
    everything = list(P.values()) + [x for items in dump['samples'].values() for x in items]
    chains = everything + [f['chain'] for f in dump['find']] + [r['chain'] for p in everything for r in p.get('runs', []) if 'chain' in r]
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
                    templ.add('FIGURE  ' + re.sub(r'\d+', 'N', re.sub(r'\$[^$]+\$', '$M$', t['msg'])))
                    templ.add('FIGURE  ' + re.sub(r'\d+', 'N', t['say']))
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
