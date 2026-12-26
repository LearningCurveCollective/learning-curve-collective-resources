# -*- coding: utf-8 -*-
"""Checker for an Algebra Foundations sheet of expressions (the model in shell/expr.js).

verify.py hands a sheet whose SHEET['kinds'] starts with 'expr' to this file, so the commands are the same:

    python3 verify.py sheet-03             every check
    python3 verify.py sheet-03 --quick     fewer fresh problems
    python3 verify.py sheet-03 --pin       record the sheet's text as read (after reading what changed)
    python3 verify.py sheet-03 --page FILE check this built page

Nothing here trusts the page's model.  This file has its own reader of the short text form, its own reader
of every printed line (each line is turned into an expression and compared with the problem it came from,
exactly, with sympy), and a second model that works each problem out one move per line and makes each named
mistake: ETwin for an expression to simplify, PTwin for a part to name, and, for a value to find, its own
substitution followed by the second model of the signed-number sheet (verify_signed.Twin).  The page's
model has to agree with all of them: every line, every term a move produced, every sentence, every wrong
answer, every blank.
"""
import copy, hashlib, json, os, re, subprocess, sys
from fractions import Fraction as Fr

import sympy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import series
import verify as V
import verify_signed as VS

fail, note = V.fail, V.note
Bad = VS.Bad
Num, Pow, Grp, Opp, Frac, Lv = VS.Num, VS.Pow, VS.Grp, VS.Opp, VS.Frac, VS.Lv

# The bounds of the sheet, held here and not read from the page: the largest value a letter is given, and the
# largest number a line of a new problem may show (a pattern of formulas may go higher, as listed).
MOST_VALUE = 250
MOST = 150
PATTERN_MOST = {'sf1': 400, 'sf2': 1000}
EXPR_KEYS = ['negDist', 'firstOnly', 'prodSign', 'signLost', 'coefOne', 'unlike']
SUB_KEYS = ['jux', 'swap', 'oppNeg']
PART_KEYS = ['signLost', 'coefOne', 'otherTerm']
GRADE_KEYS = ['notDone', 'opposite', 'unclassified']
GOAL = {
    'put': 'Substitute. Write each value in parentheses.', 'mul': 'Multiply the numbers.', 'dist': 'Distribute.', 'drop': 'Drop the parentheses.',
    'group': 'Put like terms next to each other.', 'combine': 'Combine like terms.', 'terms': 'Write each term with its sign.',
    'coef': 'Name the coefficient.', 'konst': 'Name the constant term.',
}


def m(t):
    return '$%s$' % t


def list_words(parts):
    return ''.join(parts) if len(parts) < 2 else ', '.join(parts[:-1]) + ' and ' + parts[-1]


# =========================================================================================================
# 1. monomials and polynomials
# =========================================================================================================
def mono_powers(mono):
    pw = {}
    for l, e in re.findall(r'([A-Za-z])(?:\^(\d+))?', mono):
        pw[l] = pw.get(l, 0) + (int(e) if e else 1)
    return pw


def mono_key(pw):
    return ''.join(l if pw[l] == 1 else '%s^%d' % (l, pw[l]) for l in sorted(pw))


def mono_tex(mono):
    return re.sub(r'\^(\d+)', r'^{\1}', mono)


def degree(mono):
    return sum(mono_powers(mono).values())


def mono_times(a, b):
    pw = mono_powers(a)
    for l, e in mono_powers(b).items():
        pw[l] = pw.get(l, 0) + e
    return mono_key(pw)


def kind_sort(monos):
    """Higher power first, then by letter; plain numbers last."""
    return sorted(monos, key=lambda k: (-degree(k), k))


def term_mag(c, mono):
    a = abs(c)
    return str(a) if mono == '' else ('' if a == 1 else str(a)) + mono_tex(mono)


def term_tex(c, mono):
    return ('-' if c < 0 else '') + term_mag(c, mono)


def poly_of(terms):
    p = {}
    for c, mono in terms:
        p[mono] = p.get(mono, 0) + c
    return {k: v for k, v in p.items() if v != 0}


def poly_tex(p):
    ks = kind_sort(p)
    if not ks:
        return '0'
    return ''.join((('-' if p[k] < 0 else '') if i == 0 else (' - ' if p[k] < 0 else ' + ')) + term_mag(p[k], k) for i, k in enumerate(ks))


def plain(tex):
    return tex.replace('{', '').replace('}', '')


SYMS = {}


def sym(l):
    if l not in SYMS:
        SYMS[l] = sympy.Symbol(l)
    return SYMS[l]


def mono_sym(mono):
    out = sympy.Integer(1)
    for l, e in mono_powers(mono).items():
        out *= sym(l) ** e
    return out


def poly_sym(p):
    return sum((sympy.Integer(c) * mono_sym(k) for k, c in p.items()), sympy.Integer(0))


def sym_poly(e):
    """A sympy expression as the table from kind of term to coefficient."""
    e = sympy.expand(e)
    out = {}
    for term in sympy.Add.make_args(e):
        c, rest = term.as_coeff_Mul()
        if c == 0:
            continue
        pw = {}
        for base, ex in ([] if rest == 1 else rest.as_powers_dict().items()):
            if not base.is_Symbol or not ex.is_Integer or ex < 1:
                raise Bad('not a polynomial: %s' % e)
            pw[str(base)] = int(ex)
        if c.q != 1:
            raise Bad('a coefficient that is not a whole number: %s' % e)
        out[mono_key(pw)] = out.get(mono_key(pw), 0) + int(c)
    return {k: v for k, v in out.items() if v != 0}


# =========================================================================================================
# 2. a printed line, read here on its own: LaTeX in, a sympy expression out
# =========================================================================================================
TEX_TOKEN = re.compile(r'\s*(?:(\d+)|([A-Za-z])|(\\cdot|\\div|\\dfrac|[-+^(){}\[\]]))')


def tex_expr(tex):
    """The value of a printed line: a sympy expression in its letters (a number when it has none)."""
    tk, pos = [], 0
    tex = tex.replace('\\left', '').replace('\\right', '')
    while pos < len(tex):
        if tex[pos:].strip() == '':
            break
        mm = TEX_TOKEN.match(tex, pos)
        if not mm:
            raise Bad('cannot read "%s" at "%s"' % (tex, tex[pos:pos + 10]))
        tk.append(('n', int(mm.group(1))) if mm.group(1) else ('v', mm.group(2)) if mm.group(2) else (mm.group(3), None))
        pos = mm.end()
    p = [0]

    def peek():
        return tk[p[0]][0] if p[0] < len(tk) else None

    def take(t):
        if peek() != t:
            raise Bad('expected %s in "%s"' % (t, tex))
        p[0] += 1

    def atom():
        t = peek()
        if t == 'n':
            p[0] += 1
            return sympy.Integer(tk[p[0] - 1][1])
        if t == 'v':
            p[0] += 1
            return sym(tk[p[0] - 1][1])
        if t in ('(', '['):
            p[0] += 1
            e = expr()
            take(')' if t == '(' else ']')
            return e
        if t == '\\dfrac':
            p[0] += 1
            take('{')
            a = expr()
            take('}')
            take('{')
            b = expr()
            take('}')
            if b == 0:
                raise Bad('a division by zero in "%s"' % tex)
            return a / b
        raise Bad('cannot read "%s"' % tex)

    def factor():
        base = atom()
        if peek() == '^':
            p[0] += 1
            if peek() == '{':
                p[0] += 1
                e = tk[p[0]][1]
                p[0] += 1
                take('}')
            else:
                e = tk[p[0]][1]
                p[0] += 1
            if not isinstance(e, int):
                raise Bad('an exponent that is not a number in "%s"' % tex)
            return base ** e
        return base

    def term():
        v, last = factor(), 'f'
        while True:
            t = peek()
            if t in ('\\cdot', '\\div'):
                p[0] += 1
                f = factor()
                if t == '\\div' and f == 0:
                    raise Bad('a division by zero in "%s"' % tex)
                v = v * f if t == '\\cdot' else v / f
            elif t in ('v', '(', '[', '\\dfrac'):
                v = v * factor()
            elif t == 'n':
                raise Bad('a number written right after another factor in "%s"' % tex)
            else:
                return v

    def expr():
        sign = 1
        if peek() == '-':
            sign = -1
            p[0] += 1
        v = sign * term()
        while peek() in ('+', '-'):
            s = 1 if peek() == '+' else -1
            p[0] += 1
            v = v + s * term()
        return v
    out = expr()
    if p[0] != len(tk):
        raise Bad('cannot read the end of "%s"' % tex)
    return sympy.expand(out)


def tex_number(tex):
    e = tex_expr(tex)
    if e.free_symbols or not e.is_Rational:
        raise Bad('"%s" is not a number' % tex)
    return Fr(int(e.p), int(e.q))


def same_expr(a, b):
    return sympy.expand(a - b) == 0


def squash(tex):
    return re.sub(r'\s+', '', tex).replace('\\left', '').replace('\\right', '')


def tex_ints(tex):
    """The whole numbers a line shows, without its exponents."""
    return [int(x) for x in re.findall(r'\d+', re.sub(r'\^\{?\d+\}?', '', tex))]


# =========================================================================================================
# 3. the short text form, read here on its own
# =========================================================================================================
class Term(object):
    def __init__(self, c, mono, uid=None):
        self.c, self.mono, self.uid = c, mono, uid


class Par(object):
    """A number in front of parentheses: k times the sum of the terms inside (bare: a sign alone in front; dot: written with a multiplication sign)."""
    def __init__(self, k, bare, dot, inner):
        self.k, self.bare, self.dot, self.inner = k, bare, dot, inner


class Var(object):
    def __init__(self, name):
        self.name = name


SRC_TOKEN = re.compile(r'\s*(frac|\d+|[A-Za-z]|[-+*/^(),=])')


def src_tokens(src):
    tk, pos = [], 0
    while pos < len(src):
        if src[pos:].strip() == '':
            break
        mm = SRC_TOKEN.match(src, pos)
        if not mm:
            raise Bad('cannot read "%s"' % src)
        tk.append(mm.group(1))
        pos = mm.end()
    return tk


def is_int(t):
    return t is not None and t.isdigit()


def is_letter(t):
    return t is not None and len(t) == 1 and t.isalpha()


def read_expr(src):
    """An expression to simplify: a list of Term and Par."""
    tk = src_tokens(src)
    if any(t in ('frac', '/', ',', '=') for t in tk):
        raise Bad('an expression to simplify has no fraction, division or equals sign: "%s"' % src)
    p = [0]

    def peek(k=0):
        return tk[p[0] + k] if p[0] + k < len(tk) else None

    def term(s):
        c, has, pw = 1, False, {}
        if is_int(peek()):
            c, has = int(peek()), True
            p[0] += 1
            if c == 0:
                raise Bad('a zero term in "%s"' % src)
        while is_letter(peek()):
            l, e = peek(), 1
            p[0] += 1
            if peek() == '^':
                p[0] += 1
                if not is_int(peek()) or not 2 <= int(peek()) <= 3:
                    raise Bad('exponents here are 2 or 3: "%s"' % src)
                e = int(peek())
                p[0] += 1
            pw[l] = pw.get(l, 0) + e
            has = True
        if not has:
            raise Bad('a term is missing in "%s"' % src)
        return Term(s * c, mono_key(pw))

    def inner():
        ts, seen = [], set()
        while True:
            s = 1
            if peek() == '-':
                s = -1
                p[0] += 1
            elif peek() == '+':
                if not ts:
                    raise Bad('a plus sign at the start of parentheses: "%s"' % src)
                p[0] += 1
            elif ts:
                break
            t = term(s)
            if t.mono in seen:
                raise Bad('like terms inside parentheses: "%s"' % src)
            seen.add(t.mono)
            ts.append(t)
            if peek() in (')', None):
                break
        return ts

    def close():
        if peek() != ')':
            raise Bad('a parenthesis is not closed in "%s"' % src)
        p[0] += 1

    def chunk(s, first):
        if peek() == '(':
            p[0] += 1
            ts = inner()
            close()
            if s > 0 and first:
                raise Bad('parentheses with nothing in front start the line: "%s"' % src)
            if s > 0 and len(ts) == 1:
                raise Bad('one term in parentheses after a plus sign: "%s"' % src)
            return Par(s, True, False, ts)
        if is_int(peek()) and peek(1) == '(':
            k = int(peek())
            p[0] += 2
            ts = inner()
            close()
            if k < 2:
                raise Bad('the number in front of parentheses is 2 or more: "%s"' % src)
            return Par(s * k, False, False, ts)
        if is_int(peek()) and peek(1) == '*':
            k = int(peek())
            p[0] += 2
            if k < 2:
                raise Bad('the number in front of a multiplication sign is 2 or more: "%s"' % src)
            if peek() == '(':
                p[0] += 1
                ts = inner()
                close()
                if len(ts) != 1 or ts[0].c > 0:
                    raise Bad('after a multiplication sign, parentheses hold one negative term: "%s"' % src)
            else:
                if peek() == '-':
                    raise Bad('a negative term after a multiplication sign goes in parentheses: "%s"' % src)
                ts = [term(1)]
            if ts[0].mono == '':
                raise Bad('a product of two plain numbers belongs to arithmetic: "%s"' % src)
            return Par(s * k, False, True, ts)
        return term(s)
    items = []
    while p[0] < len(tk):
        sign = 1
        if peek() == '-':
            sign = -1
            p[0] += 1
        elif peek() == '+':
            if not items:
                raise Bad('a plus sign at the start: "%s"' % src)
            p[0] += 1
        elif items:
            raise Bad('a sign is missing in "%s"' % src)
        items.append(chunk(sign, not items))
    if not items:
        raise Bad('nothing to read in "%s"' % src)
    return items


def read_eval(src):
    """A value to find: (name or None, the tree with Var for each letter, the values, the order they are given in)."""
    halves = src.split(';')
    if len(halves) != 2:
        raise Bad('one semicolon goes between the expression and its values: "%s"' % src)
    tk = src_tokens(halves[0])
    p, used = [0], []

    def peek():
        return tk[p[0]] if p[0] < len(tk) else None

    def take(t):
        if peek() != t:
            raise Bad('expected %s in "%s"' % (t, src))
        p[0] += 1

    def power(base, neg):
        t = peek()
        if not is_int(t) or not 2 <= int(t) <= 3:
            raise Bad('exponents here are 2 or 3: "%s"' % src)
        p[0] += 1
        return Pow(base, int(t), neg)

    def level():
        lv = Lv([operand(True)], [])
        while True:
            t = peek()
            if t in ('+', '-', '*', '/'):
                p[0] += 1
                lv.ops.append([t, False])
                lv.xs.append(operand(False))
            elif t == '(' or is_letter(t):
                if lv.ops and lv.ops[-1][0] == '/':
                    raise Bad('write the multiplication sign after a division: "%s"' % src)
                lv.ops.append(['*', True])
                lv.xs.append(operand(False))
            else:
                return lv

    def operand(first):
        neg, t = False, peek()
        if t == '-':
            if not first:
                raise Bad('a negative number after an operation goes in parentheses: "%s"' % src)
            neg = True
            p[0] += 1
            t = peek()
        if is_int(t):
            p[0] += 1
            if peek() == '^':
                p[0] += 1
                return power(Num(int(t)), neg)
            return Num(-int(t) if neg else int(t))
        if is_letter(t):
            p[0] += 1
            v = Var(t)
            if t not in used:
                used.append(t)
            if peek() == '^':
                p[0] += 1
                return power(v, neg)
            return Opp(v) if neg else v
        if t == '(':
            p[0] += 1
            lv = level()
            take(')')
            inner = Num(lv.xs[0].v, True) if VS.is_single(lv) else Grp(lv)
            if isinstance(inner, Num) and inner.v >= 0:
                raise Bad('parentheses around a number that is not negative: "%s"' % src)
            if peek() == '^':
                p[0] += 1
                return power(inner, neg)
            if neg:
                raise Bad('a minus sign in front of parentheses is not read in a value to find: "%s"' % src)
            return inner
        if t == 'frac':
            if neg:
                raise Bad('a minus sign in front of a fraction bar is not read: "%s"' % src)
            p[0] += 1
            take('(')
            top = level()
            take(',')
            bot = level()
            take(')')
            return Frac(top, bot)
        raise Bad('cannot read "%s"' % src)
    name = None
    if len(tk) > 1 and is_letter(tk[0]) and tk[1] == '=':
        name, p[0] = tk[0], 2
    tree = level()
    if p[0] != len(tk):
        raise Bad('cannot read the end of "%s"' % halves[0])
    vals, order = {}, []
    for part in halves[1].split(','):
        mm = re.match(r'^\s*([A-Za-z])\s*=\s*(-?\d+)\s*$', part)
        if not mm:
            raise Bad('a value is written as x = -2: "%s"' % src)
        if mm.group(1) in vals:
            raise Bad('two values for one letter: "%s"' % src)
        if abs(int(mm.group(2))) > MOST_VALUE:
            raise Bad('a value is from -%d to %d: "%s"' % (MOST_VALUE, MOST_VALUE, src))
        vals[mm.group(1)] = int(mm.group(2))
        order.append(mm.group(1))
    for l in used:
        if l not in vals:
            raise Bad('no value for %s in "%s"' % (l, src))
    for l in order:
        if l not in used:
            raise Bad('a value for %s, which is not in "%s"' % (l, src))
        if l == name:
            raise Bad('a value for the letter the formula gives: "%s"' % src)
    return name, tree, vals, order


def read_part(src):
    mm = re.match(r'^\s*(coef|const)\(\s*(?:([A-Za-z](?:\^\d)?)\s*,)?(.*)\)\s*$', src)
    if not mm:
        raise Bad('cannot read "%s"' % src)
    if (mm.group(1) == 'coef') != (mm.group(2) is not None):
        raise Bad('coef names a letter and const does not: "%s"' % src)
    items = read_expr(mm.group(3))
    if any(isinstance(t, Par) for t in items):
        raise Bad('the expression of a part to name has no parentheses: "%s"' % src)
    if len(items) < 2:
        raise Bad('a part is named in an expression of two or more terms: "%s"' % src)
    want = mono_key(mono_powers(mm.group(2))) if mm.group(1) == 'coef' else ''
    if sum(1 for t in items if t.mono == want) != 1:
        raise Bad('one term of that kind, no more and no fewer: "%s"' % src)
    if len({t.mono for t in items}) != len(items):
        raise Bad('like terms in an expression whose parts are named: "%s"' % src)
    return items, want, ('coef' if mm.group(1) == 'coef' else 'konst')


def kind_of(src):
    if re.match(r'^\s*(coef|const)\(', src):
        return 'part'
    if ';' in src:
        return 'eval'
    if not re.search(r'[A-Za-z]', src.replace('frac', '')):
        return 'value'
    return 'expr'


def src_sym(text):
    """The short text of an expression as sympy sees it: its own route to the answer, through none of the readers above."""
    t = re.sub(r'frac\(([^,]*),([^,]*)\)$', r'((\1)/(\2))', text.strip()) if text.strip().startswith('frac(') and text.strip().endswith(')') and text.count('frac') == 1 else text
    while 'frac(' in t:                              # frac(a, b) -> ((a)/(b)), from the innermost
        i = t.rindex('frac(')
        depth, j, comma = 0, i + 5, None
        while True:
            ch = t[j]
            if ch == '(':
                depth += 1
            elif ch == ')':
                if depth == 0:
                    break
                depth -= 1
            elif ch == ',' and depth == 0:
                comma = j
            j += 1
        t = t[:i] + '((' + t[i + 5:comma] + ')/(' + t[comma + 1:j] + '))' + t[j + 1:]
    t = t.replace('^', '**')
    t = re.sub(r'(\d)\s*([A-Za-z(])', r'\1*\2', t)             # 3x, 2(x
    t = re.sub(r'([A-Za-z])\s*(?=[A-Za-z(])', r'\1*', t)       # xy, x(
    t = re.sub(r'\)\s*(?=[A-Za-z(\d])', ')*', t)               # )( and )x
    names = sorted(set(re.findall(r'[A-Za-z]', t)))
    return sympy.sympify(t, locals={l: sym(l) for l in names}, rational=True)


# what a student types: an expression as terms with a sign between them
TYPED_TERM = re.compile(r'([+-]?)(\d{1,6})?((?:[a-z](?:\^\d)?)*)')


def read_typed(raw):
    """(the table from kind of term to coefficient, how many terms were typed), or None when the entry cannot be read."""
    s = re.sub(r'\s+', '', (raw or '').replace('\u2212', '-').replace('\u2013', '-').replace('\u00b2', '^2').replace('\u00b3', '^3')).lower()
    s = re.sub(r'\.$', '', s).replace('+-', '-')
    s = re.sub(r'(\d)[*\u00b7\u22c5]([a-z])', r'\1\2', s)
    if s == '':
        return None
    pos, poly, n = 0, {}, 0
    while pos < len(s):
        mm = TYPED_TERM.match(s, pos)
        if not mm or mm.group(0) == '':
            return None
        if n and not mm.group(1):
            return None
        if mm.group(2) is None and not mm.group(3):
            return None
        pw = mono_powers(mm.group(3))
        if any(e > 9 for e in pw.values()):
            return None
        c = (-1 if mm.group(1) == '-' else 1) * (1 if mm.group(2) is None else int(mm.group(2)))
        k = mono_key(pw)
        poly[k] = poly.get(k, 0) + c
        n += 1
        pos = mm.end()
    return {k: v for k, v in poly.items() if v != 0}, n


# =========================================================================================================
# 4. the second model of an expression to simplify
#    A line is a list of pieces (sign, tex, (coefficient, kind) or None, uid): one piece per term or per set of
#    parentheses, the sign apart, the way the page writes it.
# =========================================================================================================
def tpiece(t):
    return (-1 if t.c < 0 else 1, term_mag(t.c, t.mono), (t.c, t.mono), t.uid)


def chunk_piece(ch):
    if isinstance(ch, Term):
        return tpiece(ch)
    a, inner, s = abs(ch.k), pieces_tex([tpiece(t) for t in ch.inner]), (-1 if ch.k < 0 else 1)
    if ch.dot:
        return (s, '%d \\cdot %s' % (a, '(' + inner + ')' if ch.inner[0].c < 0 else inner), None, None)
    return (s, ('' if ch.bare else str(a)) + '(' + inner + ')', None, None)


def pieces_tex(ps):
    if not ps:
        return '0'
    return ''.join((('-' if p[0] < 0 else '') if i == 0 else (' - ' if p[0] < 0 else ' + ')) + p[1] for i, p in enumerate(ps))


def terms_tex(items):
    return pieces_tex([chunk_piece(x) for x in items])


def sign_note(a, b):
    if a > 0 and b > 0:
        return ''
    return ' The signs differ, so the product is negative.' if (a < 0) != (b < 0) else ' The signs match, so the product is positive.'


def unlike_variants(terms):
    """The wrong ways of combining unlike terms: everything into the first kind of letter term; the letter terms into
    one; the letter terms into a term with every letter.  terms is a list of (coefficient, kind)."""
    kinds = [t for t in terms if t[0] != 0]
    letters = [t for t in kinds if t[1] != '']
    konst = [t for t in kinds if t[1] == ''][:1]
    out = []
    if len(kinds) < 2 or not letters:
        return out
    total, total_l = sum(t[0] for t in kinds), sum(t[0] for t in letters)

    def add(lst):
        if any(t[0] == 0 for t in lst) or any(poly_of(o) == poly_of(lst) for o in out) or poly_of(lst) == poly_of(terms):
            return
        out.append(lst)
    add([(total, letters[0][1])])
    if len(letters) > 1:
        every = ''
        for t in letters:
            every = mono_times(every, t[1])
        add([(total_l, letters[0][1])] + konst)
        add([(total_l, every)] + konst)
    return out


class ETwin(object):
    def __init__(self, items, inj=None):
        self.items = copy.deepcopy(items)
        self.inj = inj
        self.steps, self.sites, self.at, self.uids, self.said = [], {}, None, 0, set()
        self.start = self.row()
        self.parens()
        self.group()
        self.combine()
        self.final = [(t.c, t.mono) for t in self.items]
        self.value = poly_of(self.final)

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

    def uid(self):
        self.uids += 1
        return self.uids

    def row(self):
        return [chunk_piece(x) for x in self.items]

    def push(self, kind, move, plain_, fade, work, made, **facts):
        st = {'type': kind, 'move': move, 'plain': plain_ or move, 'goal': GOAL[kind], 'fade': fade, 'work': work, 'line': self.row(), 'made': made}
        st.update(facts)
        self.steps.append(st)

    def parens(self):
        guard = 0
        while True:
            at = next((i for i, x in enumerate(self.items) if isinstance(x, Par)), None)
            if at is None:
                return
            guard += 1
            if guard > 12:
                raise Bad('too many steps')
            ch = self.items[at]
            k, neg, unit = ch.k, ch.k < 0, abs(ch.k) == 1
            if len(ch.inner) == 1:                    # a number times one term
                t = ch.inner[0]
                c = k * t.c
                if unit:
                    move = 'Take the opposite of %s.' % m(term_tex(t.c, t.mono)) + (' The opposite of a negative term is positive.' if t.c < 0 else '')
                    short, fade = 'Take the opposite.', 'Take the opposite of the term in parentheses.'
                else:
                    move = 'Multiply the numbers: %s is %s. The %s stays.%s' % (
                        m('%d \\cdot %s' % (k, '(%d)' % t.c if t.c < 0 else t.c)), m(c), m(mono_tex(t.mono)), sign_note(k, t.c))
                    short, fade = 'Multiply the numbers. The %s stays.' % m(mono_tex(t.mono)), 'Multiply the numbers. The letter stays.'
                if (neg or t.c < 0) and self.hit('prodSign'):
                    c = -c
                self.items[at:at + 1] = [Term(c, t.mono, self.uid())]
                self.push('mul', move, short, fade, None, [at], k=k, c=t.c, true=k * t.c)
                continue
            if k == 1:                                # parentheses after a plus sign
                self.items[at:at + 1] = [Term(t.c, t.mono, self.uid()) for t in ch.inner]
                self.push('drop', 'The parentheses follow a plus sign, so drop them. Each term inside keeps its sign.', None, None, None, [])
                continue
            do_neg = neg and self.hit('negDist')
            do_first = (not do_neg) and (not unit) and self.hit('firstOnly')
            prods = []
            for n, t in enumerate(ch.inner):
                c2 = k * t.c
                if n > 0 and do_neg:
                    c2 = abs(k) * t.c
                if n > 0 and do_first:
                    c2 = t.c
                if not do_neg and not do_first and not unit and (neg or t.c < 0) and self.hit('prodSign'):
                    c2 = -c2
                prods.append(Term(c2, t.mono, self.uid()))
            ktex = '-1' if unit else str(k)
            front = '(%s)' % ktex if neg else ktex
            work = ([chunk_piece(x) for x in self.items[:at]] + [(1, '%s(%s)' % (front, term_tex(t.c, t.mono)), None, None) for t in ch.inner]
                    + [chunk_piece(x) for x in self.items[at + 1:]])
            if unit:
                move = 'Distribute the negative sign: multiply each term inside the parentheses by %s.' % m('-1')
            else:
                lead = ''
                if neg and at > 0 and 'goes' not in self.said:
                    self.said.add('goes')
                    lead = 'The minus sign in front goes with the %s. ' % m(abs(k))
                move = lead + 'Distribute the %s: multiply each term inside the parentheses by %s.' % (m(ktex), m(ktex))
            self.items[at:at + 1] = prods
            self.push('dist', move, None, None, work, [at + j for j in range(len(prods))], k=k)

    def group(self):
        kinds, split, last = [], False, None
        for t in self.items:
            if t.mono not in kinds:
                kinds.append(t.mono)
            elif last != t.mono:
                split = True
            last = t.mono
        if not split:
            return
        placed = [(t, n) for kd in kind_sort(kinds) for n, t in enumerate(self.items) if t.mono == kd]
        moved = []
        for n, (t, frm) in enumerate(placed):
            if frm == n:
                continue
            moved.append(n)
            if t.c < 0 and frm > 0 and self.hit('signLost'):     # the term goes without the minus sign in front of it
                t.c = -t.c
        self.items = [t for t, _ in placed]
        self.push('group', 'Put like terms next to each other. Each term keeps the sign in front of it.', None, None, None, moved)

    def combine(self):
        count, need = {}, any(t.c == 0 for t in self.items)
        seen = []
        for t in self.items:
            count[t.mono] = count.get(t.mono, 0) + 1
            if count[t.mono] > 1:
                need = True
            if t.mono not in seen:
                seen.append(t.mono)
        if not need:
            return
        parts, wk, out, made, gone, sums = [], [], [], [], [], []
        for kd in seen:
            ts = [t for t in self.items if t.mono == kd]
            if len(ts) == 1:
                wk.append(tpiece(ts[0]))
                if ts[0].c != 0:
                    out.append(ts[0])
                continue
            total = sum(t.c for t in ts)
            coefs = ''.join(str(t.c) if n == 0 else (' - ' if t.c < 0 else ' + ') + str(abs(t.c)) for n, t in enumerate(ts))
            wk.append((1, '(%s)%s' % (coefs, mono_tex(kd)), None, None))
            parts.append('%s is %s' % (m(pieces_tex([tpiece(t) for t in ts])), m('0' if total == 0 else term_tex(total, kd))))
            sums.append(([(t.c, t.mono) for t in ts], total, kd))
            if total == 0 and kd != '':
                gone.append(kd)
            shown = total
            # a letter with no number in front counted as nothing, beside a term that shows its number
            if kd != '' and any(abs(t.c) == 1 for t in ts) and any(abs(t.c) != 1 for t in ts) and self.hit('coefOne'):
                shown = sum(t.c for t in ts if abs(t.c) != 1)
            if shown != 0:
                made.append(len(out))
                out.append(Term(shown, kd, self.uid()))
        for v in unlike_variants([(t.c, t.mono) for t in out]):
            if self.hit('unlike'):
                out = [Term(c, mono, self.uid()) for c, mono in v]
                made = list(range(len(out)))
                break
        if not out:
            out, made = [Term(0, '', self.uid())], [0]
        self.items = out
        left = gone and not (len(out) == 1 and out[0].c == 0)
        move = ('Combine like terms. ' + (', and '.join(parts) if len(parts) == 2 else list_words(parts)) + '.'
                + (' No %s term is left.' % list_words([m(mono_tex(kd)) for kd in gone]) if left else ''))
        self.push('combine', move, 'Combine like terms.', 'Combine like terms: add the coefficients of each kind of term.', wk, made, sums=sums)

    def shape(self):
        return '>'.join(s['type'] for s in self.steps) + '|expr'


class PTwin(object):
    """A part to name: the terms written out, then the coefficient or the constant term."""
    def __init__(self, items, want, what, inj=None):
        self.inj, self.sites, self.at = inj, {}, None
        target = [t for t in items if t.mono == want][0]
        c = target.c
        line, made = [], []
        for i, t in enumerate(items):
            if i:
                line.append((None, ',\\quad', None, None))
            made.append(len(line))
            line.append((None, term_tex(t.c, t.mono), (t.c, t.mono), i + 1))
        shown = c
        if c < 0 and self.hit('signLost'):
            shown = -c
        elif what == 'coef' and abs(c) == 1 and self.hit('coefOne'):
            shown = 0
        else:
            for t in items:
                if t is not target and abs(t.c) != abs(c) and self.hit('otherTerm'):
                    shown = t.c
        if what == 'coef':
            w = m(mono_tex(want))
            move = 'The coefficient of %s is the number in front of %s, with its sign.' % (w, w)
            if abs(c) == 1:
                move += ' No number is written in front, so %s means %s.' % (m(term_tex(c, want)), m(('-' if c < 0 else '') + '1' + mono_tex(want)))
            goal = 'Name the coefficient of %s.' % w
        else:
            move, goal = 'The constant term is the term with no letter, with its sign.', GOAL['konst']
        first = 'Write each term with the sign in front of it.'
        self.start = [(None, pieces_tex([tpiece(t) for t in items]), None, None)]
        self.steps = [{'type': 'terms', 'move': first, 'plain': first, 'goal': GOAL['terms'], 'fade': None, 'work': None, 'line': line, 'made': made},
                      {'type': what, 'move': move, 'plain': move, 'goal': goal, 'fade': None, 'work': None, 'line': [(None, str(shown), shown, 100)], 'made': [0]}]
        self.value, self.truth, self.items, self.want, self.what = shown, c, items, want, what

    def hit(self, key):
        self.sites[key] = self.sites.get(key, 0) + 1
        if not self.inj or self.inj['key'] != key:
            return False
        yes = (self.inj['step'] == 1) if 'step' in self.inj else (self.inj['at'] == 'all' or self.inj['at'] == self.sites[key] - 1)
        if yes and self.at is None:
            self.at = 1
        return yes

    def shape(self):
        return 'terms>%s|one' % self.what


# =========================================================================================================
# 5. the second model of a value to find: the substitution is done here, the arithmetic by the second model of
#    the signed-number sheet
# =========================================================================================================
def each_level(lv, fn):
    fn(lv)
    for x in lv.xs:
        if isinstance(x, Grp):
            each_level(x.lv, fn)
        elif isinstance(x, Pow) and isinstance(x.b, Grp):
            each_level(x.b.lv, fn)
        elif isinstance(x, Frac):
            each_level(x.top, fn)
            each_level(x.bot, fn)


def substitute(tree, vals):
    """The tree with each value in place of its letter.  A number that came from a letter remembers the letter and has a
    uid from 1001 up, so that a blank can stand for it."""
    tree = copy.deepcopy(tree)
    n = [1000]

    def put(v):
        n[0] += 1
        y = Num(vals[v.name], True, None, n[0])
        y.sub = v.name
        return y

    def walk(lv):
        for i, x in enumerate(lv.xs):
            if isinstance(x, Var):
                lv.xs[i] = put(x)
            elif isinstance(x, Opp) and isinstance(x.x, Var):
                x.x = put(x.x)
            elif isinstance(x, Pow) and isinstance(x.b, Var):
                x.b = put(x.b)
    each_level(tree, walk)
    return tree


def is_sub(x):
    return isinstance(x, Num) and getattr(x, 'sub', None) is not None


def alg_tex(lv):
    out = ''
    for i, x in enumerate(lv.xs):
        prev = lv.ops[i - 1] if i else None
        jux = bool(prev and prev[1])
        if prev and not jux:
            out += ' %s ' % VS.OPTEX[prev[0]]
        if isinstance(x, Num):
            t = '(%d)' % x.v if (jux or (x.v < 0 and i > 0)) else str(x.v)
        elif isinstance(x, Var):
            t = x.name
        elif isinstance(x, Opp):
            t = '-' + x.x.name
        elif isinstance(x, Pow):
            if isinstance(x.b, Var):
                b = x.b.name
            elif isinstance(x.b, Num):
                b = '(%d)' % x.b.v if (x.b.v < 0 or jux) else str(x.b.v)
            else:
                b = '(' + alg_tex(x.b.lv) + ')'
            t = ('-' if x.neg else '') + b + '^{%d}' % x.e
        elif isinstance(x, Grp):
            t = '(' + alg_tex(x.lv) + ')'
        else:
            t = '\\dfrac{' + alg_tex(x.top) + '}{' + alg_tex(x.bot) + '}'
        out += t
    return out


def sub_pieces(lv, out, made):
    """The first line: every value in parentheses, in the place of its letter.  Pieces are (tex, value, uid, soft)."""
    def lit(t):
        out.append((t, None, None, False))

    def num(x, need):
        if need:
            lit('(')
        if is_sub(x):
            made.append(len(out))
        out.append((str(x.v), x.v, x.uid, False))
        if need:
            lit(')')
    for i, x in enumerate(lv.xs):
        prev = lv.ops[i - 1] if i else None
        jux = bool(prev and prev[1])
        if prev and not jux:
            lit(VS.OPTEX[prev[0]])
        if isinstance(x, Num):
            num(x, is_sub(x) or jux or (x.v < 0 and (x.par or i > 0)))
        elif isinstance(x, Pow):
            if x.neg:
                lit('-')
            if isinstance(x.b, Num):
                num(x.b, is_sub(x.b) or jux or x.b.v < 0)
            else:
                lit('(')
                sub_pieces(x.b.lv, out, made)
                lit(')')
            lit('^{%d}' % x.e)
        elif isinstance(x, Grp):
            lit('(')
            sub_pieces(x.lv, out, made)
            lit(')')
        elif isinstance(x, Opp):
            lit('-')
            num(x.x, True)
        else:
            lit('\\dfrac{%s}{%s}' % (sub_tex(x.top), sub_tex(x.bot)))


def sub_tex(lv):
    out = []
    sub_pieces(lv, out, [])
    return ' '.join(p[0] for p in out)


def digits_of(a, v):
    return (-1 if a < 0 else 1) * (abs(a) * 10 ** len(str(v)) + v)


def sub_variants(tree, order, vals):
    """The slips of the first line.  jux: a number next to a letter is not multiplied (read as digits side by side, or
    added); swap: two letters get each other's values; oppNeg: the minus sign in front of a letter is left out when
    the letter's value is negative."""
    out = {'jux': [], 'swap': [], 'oppNeg': []}

    def walk(lv):
        for n, x in enumerate(lv.xs):
            if n < len(lv.ops) and lv.ops[n][1] and isinstance(x, Num) and not is_sub(x) and is_sub(lv.xs[n + 1]):
                if lv.xs[n + 1].v >= 0:
                    out['jux'].append((lv, n, 'digits'))
                out['jux'].append((lv, n, 'add'))
            if isinstance(x, Opp) and is_sub(x.x) and x.x.v < 0:
                out['oppNeg'].append((lv, n, None))
    each_level(tree, walk)
    for i in range(len(order)):
        for j in range(i + 1, len(order)):
            if vals[order[i]] != vals[order[j]]:
                out['swap'].append((order[i], order[j], None))
    return out


def apply_variant(tree, vals, key, v):
    if key == 'jux':
        lv, i, how = v
        if how == 'digits':
            lv.xs[i:i + 2] = [Num(digits_of(lv.xs[i].v, lv.xs[i + 1].v))]
            del lv.ops[i]
        else:
            lv.ops[i] = ['+', False]
    elif key == 'oppNeg':
        lv, i, _ = v
        lv.xs[i] = lv.xs[i].x
    else:
        a, b, _ = v

        def turn(x):
            if is_sub(x):
                if x.sub == a:
                    x.v, x.sub = vals[b], b
                elif x.sub == b:
                    x.v, x.sub = vals[a], a

        def walk(lv):
            for x in lv.xs:
                if isinstance(x, Num):
                    turn(x)
                elif isinstance(x, Opp):
                    turn(x.x)
                elif isinstance(x, Pow) and isinstance(x.b, Num):
                    turn(x.b)
        each_level(tree, walk)


def value_words(vals, order):
    return list_words([m('%s = %d' % (l, vals[l])) for l in order])


class VTwin(object):
    """A value to find.  steps[0] is the substitution; the rest are the steps of verify_signed.Twin on the numbers."""
    def __init__(self, name, tree, vals, order, inj=None):
        self.name, self.vals, self.order = name, vals, order
        t = substitute(tree, vals)
        variants = sub_variants(t, order, vals)
        self.sites = {k: len(variants[k]) for k in SUB_KEYS if variants[k]}
        mine, s_inj = False, None
        if inj and inj['key'] in SUB_KEYS:
            key = inj['key']
            if 'step' not in inj and inj['at'] == 'all':
                guard = 0
                while True:
                    vs = sub_variants(t, order, vals)[key]
                    if not vs:
                        break
                    guard += 1
                    if guard >= 12:
                        break
                    apply_variant(t, vals, key, vs[0])
                    mine = True
                    if key == 'swap':
                        break
            else:
                k = (0 if inj['step'] == 0 else -1) if 'step' in inj else inj['at']
                if 0 <= k < len(variants[key]):
                    apply_variant(t, vals, key, variants[key][k])
                    mine = True
        elif inj:
            s_inj = {'key': inj['key'], 'step': inj['step'] - 1} if 'step' in inj else inj
        self.tree = t
        line, made = [], []
        sub_pieces(t, line, made)
        counts = {}

        def count(lv):
            for x in lv.xs:
                v = x if isinstance(x, Var) else x.x if isinstance(x, Opp) and isinstance(x.x, Var) else x.b if isinstance(x, Pow) and isinstance(x.b, Var) else None
                if v is not None:
                    counts[v.name] = counts.get(v.name, 0) + 1
        each_level(tree, count)
        move = 'Substitute: write ' + list_words(['%s in place of %s%s' % (m('(%d)' % vals[l]), 'each ' if counts.get(l, 0) > 1 else '', m(l)) for l in order]) + '.'
        self.tw = VS.Twin(t, s_inj)
        self.sites.update(self.tw.sites)
        self.put = {'type': 'put', 'move': move, 'plain': move, 'goal': GOAL['put'], 'fade': GOAL['put'], 'work': None, 'line': line, 'made': made}
        self.steps = [self.put] + self.tw.steps
        self.at = 0 if mine else (self.tw.at + 1 if self.tw.at is not None else None)
        self.value = self.tw.value
        stem = alg_tex(tree)
        self.start = ([(name, None, None, False)], [(stem, None, None, False)]) if name else ([(stem, None, None, False)], None)
        self.stem = (name + ' = ' if name else '') + stem

    def shape(self):
        return '>'.join(s['type'] for s in self.steps) + '|one'


# =========================================================================================================
# 6. one problem: everything the page says about it
# =========================================================================================================
def tp(row):
    """A line of terms as the page wrote it, in this file's form."""
    return [(q.get('sg'), q['t'], (q['v']['c'], q['v']['mono']) if isinstance(q.get('v'), dict) else q.get('v'), q.get('u')) for q in row['pieces']]


def claims(move, bad, what):
    """A sentence that says "$A$ is $B$" has to be true as written: both are read here and compared."""
    for a, b in re.findall(r'\$([^$]+)\$ is \$([^$]+)\$', move):
        try:
            if not same_expr(tex_expr(a), tex_expr(b)):
                bad.append('%s: the sentence says $%s$ is $%s$, and it is not' % (what, a, b))
        except Bad as e:
            bad.append('%s: a formula in the sentence cannot be read: %s' % (what, e))
    for word, sign in (('negative', -1), ('positive', 1)):
        mm = re.search(r'Multiply the numbers: \$(-?\d+) \\cdot \(?(-?\d+)\)?\$ is \$(-?\d+)\$\..*so the product is %s\.' % word, move)
        if mm and (int(mm.group(3)) > 0) != (sign > 0):
            bad.append('%s: the sentence calls the product %s, and it is %s' % (what, word, mm.group(3)))


def same_steps(model, tw, what, bad):
    """The page's chain of term lines against the second model's: every line piece by piece, and every sentence."""
    if tp(model['start']) != tw.start:
        bad.append('%s: the first line is written "%s", expected "%s"' % (what, model['start']['tex'], ' | '.join(str(q[1]) for q in tw.start)))
    if [s['type'] for s in model['steps']] != [s['type'] for s in tw.steps]:
        bad.append('%s: the moves are %s, expected %s' % (what, '>'.join(s['type'] for s in model['steps']), '>'.join(s['type'] for s in tw.steps)))
        return False
    for i, (ms, ts) in enumerate(zip(model['steps'], tw.steps)):
        if tp(ms['res']) != ts['line']:
            bad.append('%s: line %d is written "%s", expected %s' % (what, i + 1, ms['res']['tex'], [q[:3] for q in ts['line']]))
        if ms['res']['made'] != ts['made']:
            bad.append('%s: line %d marks places %s as new, expected %s' % (what, i + 1, ms['res']['made'], ts['made']))
        if (ms['work'] is None) != (ts['work'] is None) or (ms['work'] and tp(ms['work']) != ts['work']):
            bad.append('%s: the written-out line over line %d is "%s", expected %s' % (what, i + 1, ms['work'] and ms['work']['tex'], ts['work']))
        for k in ('move', 'plain', 'goal', 'fade'):
            if ms[k] != ts[k]:
                bad.append('%s: line %d: the %s sentence is "%s", expected "%s"' % (what, i + 1, k, ms[k], ts[k]))
        claims(ms['move'], bad, '%s, line %d' % (what, i + 1))
        if bool(ms['res']['noEq']) != (ts['type'] in ('terms', 'coef', 'konst')):
            bad.append('%s: line %d: an equals sign belongs in front of a line that equals the line above, and of no other' % (what, i + 1))
    return True


def row_expr(row):
    return tex_expr(row['tex'])


def expr_runs(items, base):
    out = []
    for key in EXPR_KEYS:
        n = base.sites.get(key, 0)
        for at in list(range(n)) + (['all'] if n > 1 else []):
            try:
                r = ETwin(items, {'key': key, 'at': at})
            except Bad:
                continue
            if r.at is not None:
                out.append((key, at, r))
    return out


def check_expr(pid, p, deep):
    bad, src = [], p['src']
    try:
        items = read_expr(src)
        base = ETwin(items)
        truth_sym = sympy.expand(src_sym(src))
        truth = sym_poly(truth_sym)
    except Bad as e:
        return ['this checker cannot work the problem out: %s' % e], None
    if base.value != truth:
        bad.append('worked one move at a time the answer is %s, and sympy gives %s' % (poly_tex(base.value), poly_tex(truth)))
    if len({k for _, k in base.final}) != len(base.final):
        bad.append('the answer still has like terms')
    if p['value'].get('poly') != truth or [tuple(x) for x in p['value'].get('items', [])] != base.final:
        bad.append('the page gives the answer %s, expected %s' % (p['value'], base.final))
    if p['answerTex'] != pieces_tex([tpiece(Term(c, k)) for c, k in base.final]):
        bad.append('the answer is printed "%s", expected "%s"' % (p['answerTex'], pieces_tex([tpiece(Term(c, k)) for c, k in base.final])))
    if squash(p['stem']) != squash(terms_tex(items)):
        bad.append('the problem is printed "%s", expected "%s"' % (p['stem'], terms_tex(items)))
    if p['shape'] != base.shape():
        bad.append('the page lists the moves %s, expected %s' % (p['shape'], base.shape()))
    if (p['prompt'], p['label'], p['startLabel'], p['stemHtml']) != ('Simplify.', '=', 'Start with the expression.', m(p['stem'])):
        bad.append('the words around the problem are %s' % ((p['prompt'], p['label'], p['startLabel'], p['stemHtml']),))
    # every printed line equals the problem, read from the line itself
    try:
        if not same_expr(tex_expr(p['stem']), truth_sym):
            bad.append('the problem as printed is not the problem')
        for i, st in enumerate(p['steps']):
            for row, name in ((st['work'], 'the written-out line over line'), (st['res'], 'line')):
                if row and not same_expr(row_expr(row), truth_sym):
                    bad.append('%s %d, "%s", does not equal the problem' % (name, i + 1, row['tex']))
        if p['steps'] and squash(p['steps'][-1]['res']['tex']) != squash(p['answerTex']):
            bad.append('the last line is "%s", not the answer' % p['steps'][-1]['res']['tex'])
    except Bad as e:
        bad.append('a printed line cannot be read: %s' % e)
    same_steps(p, base, 'the chain', bad)
    if p['sites'] != base.sites:
        bad.append('the places where a mistake can be made are counted %s, expected %s' % (p['sites'], base.sites))
    runs = expr_runs(items, base)
    mist = []

    def add(key, at, value):
        if value != base.value and all(o[2] != value for o in mist):
            mist.append((key, at, value))
    for key, at, r in runs:
        if key != 'unlike':
            add(key, at, r.value)
    for i, v in enumerate(unlike_variants(base.final)):
        add('unlike', i, poly_of(v))
    if base.value:
        add('opposite', 0, {k: -c for k, c in base.value.items()})
    got = [(x['key'], x['at'], x['value'].get('poly')) for x in p['mistakes']]
    if got != mist:
        bad.append('the mistake answers are %s, expected %s' % (got, mist))
    for x, (key, at, v) in zip(p['mistakes'], mist):
        if x['text'] != plain(poly_tex(v)):
            bad.append('the answer of the mistake %s is typed "%s", expected "%s"' % (key, x['text'], plain(poly_tex(v))))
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
            if c['value'].get('poly') != r.value:
                bad.append('%s: the chain ends at %s, expected %s' % (what, c['value'].get('poly'), r.value))
            if same_steps(c, r, what, bad) and k[1] != 'all':
                try:
                    above = row_expr(c['start'])
                    for i, st in enumerate(c['steps']):
                        if st['work'] and not same_expr(row_expr(st['work']), above):
                            bad.append('%s: the written-out line over line %d does not equal the line above it' % (what, i + 1))
                        here = row_expr(st['res'])
                        if i == r.at and same_expr(here, above):
                            bad.append('%s: the wrong line equals the line above it, so it is not wrong' % what)
                        if i != r.at and not same_expr(here, above):
                            bad.append('%s: line %d does not follow from the line above it' % (what, i + 1))
                        above = here
                except Bad as e:
                    bad.append('%s: a line cannot be read: %s' % (what, e))
    return bad, {'kind': 'expr', 'src': src, 'items': items, 'base': base, 'runs': runs, 'mist': mist, 'truth': truth}


def check_part(pid, p, deep):
    bad, src = [], p['src']
    try:
        items, want, what = read_part(src)
        base = PTwin(items, want, what)
        inner = re.match(r'^\s*(?:coef|const)\(\s*(?:[A-Za-z](?:\^\d)?\s*,)?(.*)\)\s*$', src).group(1)
        truth = sym_poly(src_sym(inner)).get(want, 0)
    except Bad as e:
        return ['this checker cannot work the problem out: %s' % e], None
    w = m(mono_tex(want))
    if base.value != truth or truth == 0:
        bad.append('the part named is %s, and sympy gives %s' % (base.value, truth))
    if p['value'] != [truth, 1] or p['answerTex'] != str(truth):
        bad.append('the page gives the answer %s (printed %s), expected %s' % (p['value'], p['answerTex'], truth))
    stem = pieces_tex([tpiece(t) for t in items])
    if squash(p['stem']) != squash(stem):
        bad.append('the expression is printed "%s", expected "%s"' % (p['stem'], stem))
    want_words = (('Name the coefficient of %s.' % w, '\\text{coefficient} =', 'Start with the expression.', 'The coefficient of %s in %s' % (w, m(p['stem']))) if what == 'coef'
                  else ('Name the constant term.', '\\text{constant} =', 'Start with the expression.', 'The constant term of %s' % m(p['stem'])))
    if (p['prompt'], p['label'], p['startLabel'], p['stemHtml']) != want_words:
        bad.append('the words around the problem are %s, expected %s' % ((p['prompt'], p['label'], p['startLabel'], p['stemHtml']), want_words))
    if p['shape'] != base.shape():
        bad.append('the page lists the moves %s, expected %s' % (p['shape'], base.shape()))
    try:
        listed = [x for x in p['steps'][0]['res']['tex'].split(',\\quad') if x.strip()]
        if not same_expr(sum((tex_expr(x) for x in listed), sympy.Integer(0)), src_sym(inner)) or len(listed) != len(items):
            bad.append('the terms listed, "%s", do not add up to the expression' % p['steps'][0]['res']['tex'])
    except Bad as e:
        bad.append('the list of terms cannot be read: %s' % e)
    same_steps(p, base, 'the chain', bad)
    if p['sites'] != base.sites:
        bad.append('the places where a mistake can be made are counted %s, expected %s' % (p['sites'], base.sites))
    runs = []
    for key in PART_KEYS:
        n = base.sites.get(key, 0)
        for at in list(range(n)) + (['all'] if n > 1 else []):
            r = PTwin(items, want, what, {'key': key, 'at': at})
            if r.at is not None:
                runs.append((key, at, r))
    mist = []

    def add(key, at, value):
        if value != truth and all(o[2] != value for o in mist):
            mist.append((key, at, value))
    for key, at, r in runs:
        add(key, at, r.value)
    if truth != 0:
        add('opposite', 0, -truth)
    got = [(x['key'], x['at'], x['value'][0] if x['value'][1] == 1 else x['value']) for x in p['mistakes']]
    if got != mist:
        bad.append('the mistake answers are %s, expected %s' % (got, mist))
    if deep and 'runs' in p:
        mine = {(k, a): r for k, a, r in runs}
        for run in p['runs']:
            k = (run['key'], run['at'])
            if 'error' in run or k not in mine:
                if 'error' in run or run['chain']['injectedAt'] is not None:
                    bad.append('the page and this checker do not agree that the mistake %s can be made at place %s' % k)
                continue
            r, c = mine[k], run['chain']
            if c['injectedAt'] != r.at or c['value'] != [r.value, 1]:
                bad.append('mistake %s at place %s: line %s, ends at %s; expected line %s, %s' % (k[0], k[1], c['injectedAt'], c['value'], r.at, r.value))
            same_steps(c, r, 'mistake %s at place %s' % k, bad)
    return bad, {'kind': 'part', 'src': src, 'items': items, 'want': want, 'what': what, 'base': base, 'runs': runs, 'mist': mist, 'truth': truth}


def tail_same(model_steps, tw_steps, what, bad, injected):
    """The arithmetic lines of a value to find against verify_signed.Twin: every line, piece by piece, and every sentence."""
    for i, (ms, ts) in enumerate(zip(model_steps, tw_steps)):
        n = i + 2
        if VS.pieces_of(ms['res']) != ts['line']:
            bad.append('%s: line %d is written "%s", expected "%s"' % (what, n, ms['res']['tex'], ' '.join(q[0] for q in ts['line'])))
        if ms['res']['made'] != ts['made']:
            bad.append('%s: line %d marks places %s as new, expected %s' % (what, n, ms['res']['made'], ts['made']))
        if (ms['work'] is None) != ('work' not in ts) or (ms['work'] and VS.pieces_of(ms['work']) != ts['work']):
            bad.append('%s: the written-out power over line %d is "%s", expected "%s"' % (what, n, ms['work'] and ms['work']['tex'], ' '.join(q[0] for q in ts['work']) if 'work' in ts else None))
        for b in VS.move_problems(ms, ts, injected) + VS.label_problems(ms, ts):
            bad.append('%s, line %d: %s' % (what, n, b))


def eval_runs(name, tree, vals, order, base):
    out = []
    for key in VS.VALUE_KEYS + SUB_KEYS:
        n = base.sites.get(key, 0)
        for at in list(range(n)) + (['all'] if n > 1 else []):
            try:
                r = VTwin(name, tree, vals, order, {'key': key, 'at': at})
            except Bad:
                continue
            if r.at is not None:
                out.append((key, at, r))
    return out


def eval_same(c, r, what, bad, injected):
    """A whole chain of a value to find: the first line, the substitution, then the arithmetic."""
    if VS.pieces_of(c['start']) != r.start[0] or ((c['start']['R'] and VS.pieces_of(c['start']['R'])) or None) != r.start[1]:
        bad.append('%s: the first line is written "%s", expected "%s"' % (what, c['start']['tex'], r.stem))
    if [s['type'] for s in c['steps']] != [s['type'] for s in r.steps]:
        bad.append('%s: the moves are %s, expected %s' % (what, '>'.join(s['type'] for s in c['steps']), '>'.join(s['type'] for s in r.steps)))
        return False
    ms = c['steps'][0]
    if VS.pieces_of(ms['res']) != r.put['line']:
        bad.append('%s: the substitution is written "%s", expected "%s"' % (what, ms['res']['tex'], ' '.join(q[0] for q in r.put['line'])))
    if ms['res']['made'] != r.put['made'] or ms['work'] is not None:
        bad.append('%s: the substitution marks places %s as new, expected %s' % (what, ms['res']['made'], r.put['made']))
    for k in ('move', 'plain', 'goal', 'fade'):
        if ms[k] != r.put[k]:
            bad.append('%s: the %s sentence of the substitution is "%s", expected "%s"' % (what, k, ms[k], r.put[k]))
    tail_same(c['steps'][1:], r.tw.steps, what, bad, injected)
    return True


def check_eval(pid, p, deep):
    bad, src = [], p['src']
    try:
        name, tree, vals, order = read_eval(src)
        base = VTwin(name, tree, vals, order)
        text = src.split(';')[0]
        if name:
            text = text.split('=', 1)[1]
        got = src_sym(text).subs({sym(l): v for l, v in vals.items()})
        if got.free_symbols or not got.is_Integer:
            raise Bad('the value, %s, is not a whole number' % got)
        truth = int(got)
        exact = VS.value_of(copy.deepcopy(base.tree))
    except Bad as e:
        return ['this checker cannot work the problem out: %s' % e], None
    if base.value != truth or exact != truth:
        bad.append('worked one operation at a time the value is %s, all at once it is %s, and sympy gives %s' % (base.value, exact, truth))
    if len(base.steps) < 2:
        bad.append('nothing is left to work out after the values are in')
    if p['value'] != [truth, 1] or p['answerTex'] != (name + ' = ' if name else '') + str(truth):
        bad.append('the page gives the answer %s (printed %s), the value is %s' % (p['value'], p['answerTex'], truth))
    if squash(p['stem']) != squash(base.stem):
        bad.append('the problem is printed "%s", expected "%s"' % (p['stem'], base.stem))
    words = value_words(vals, order)
    want_words = (('Find %s when %s.' % (m(name), words)) if name else 'Find the value when %s.' % words, (name + ' =') if name else '=',
                  ('Start with the formula.' if name else 'Start with the expression.') + ' Here %s.' % words, '%s when %s' % (m(p['stem']), words))
    if (p['prompt'], p['label'], p['startLabel'], p['stemHtml']) != want_words:
        bad.append('the words around the problem are %s, expected %s' % ((p['prompt'], p['label'], p['startLabel'], p['stemHtml']), want_words))
    if p['shape'] != base.shape():
        bad.append('the page lists the moves %s, expected %s' % (p['shape'], base.shape()))
    try:
        printed = p['stem'].split('=', 1)[1] if name else p['stem']
        if tex_expr(printed).subs({sym(l): v for l, v in vals.items()}) != truth:
            bad.append('the problem as printed does not have the value %s at these values' % truth)
        for i, st in enumerate(p['steps']):
            for row, what in ((st['work'], 'the written-out power over line'), (st['res'], 'line')):
                if row and tex_number(row['tex']) != truth:
                    bad.append('%s %d, "%s", has the value %s, not %s' % (what, i + 1, row['tex'], tex_number(row['tex']), truth))
        if p['steps'] and squash(p['steps'][-1]['res']['tex']) != str(truth):
            bad.append('the last line is "%s", not the answer' % p['steps'][-1]['res']['tex'])
        subs = [q for q in p['steps'][0]['res']['pieces'] if q.get('u', 0) > 1000]
        shown = sorted(q['v'] for q in subs)
        inside = isinstance(tree.xs[0], Frac) or any(isinstance(x, Frac) for x in tree.xs)
        if not inside and len(subs) != sum(len(re.findall(l, re.sub(r'\\[a-z]+', '', printed))) for l in order):
            bad.append('the substitution line does not show one value for each letter of the problem')
        if any(v not in vals.values() for v in shown):
            bad.append('the substitution line shows a value that was not given')
    except Bad as e:
        bad.append('a printed line cannot be read: %s' % e)
    if eval_same(p, base, 'the chain', bad, False):
        for i, (ms, ts) in enumerate(zip(p['steps'][1:], base.tw.steps)):
            above = p['steps'][i]['res']
            in_bar = any(q['t'].startswith('\\dfrac') for q in above['pieces'])       # a fraction is one piece: its numbers are not listed apart
            if ts['type'] in ('add', 'sub', 'mul', 'quot') and not ts.get('bar') and ts['where'] in ('top', 'paren') and not in_bar:
                have = [q['v'] for q in above['pieces'] if 'v' in q]
                if any(have.count(x) < [ts['a'], ts['b']].count(x) for x in (ts['a'], ts['b'])):
                    bad.append('line %d: the move uses %s and %s, which are not both on the line above' % (i + 2, ts['a'], ts['b']))
    if p['sites'] != base.sites:
        bad.append('the places where a mistake can be made are counted %s, expected %s' % (p['sites'], base.sites))
    runs = eval_runs(name, tree, vals, order, base)
    mist = []

    def add(key, at, value):
        if value != truth and all(o[2] != value for o in mist):
            mist.append((key, at, value))
    for key, at, r in runs:
        add(key, at, r.value)
    if truth != 0:
        add('opposite', 0, -truth)
    got = [(x['key'], x['at'], x['value'][0] if x['value'][1] == 1 else x['value']) for x in p['mistakes']]
    if got != mist:
        bad.append('the mistake answers are %s, expected %s' % (got, mist))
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
            if c['injectedAt'] != r.at or c['value'] != [r.value, 1]:
                bad.append('%s: made on line %s and ends at %s; expected line %s and %s' % (what, c['injectedAt'], c['value'], r.at, r.value))
            if eval_same(c, r, what, bad, True) and k[1] != 'all':
                try:
                    for i, st in enumerate(c['steps']):
                        v = tex_number(st['res']['tex'])
                        ts = r.steps[i]
                        if i < r.at and v != truth:
                            bad.append('%s: line %d comes before the mistake and has the value %s' % (what, i + 1, v))
                        if i >= r.at and v != r.value and 'bar' not in ts and ts.get('where', 'top') not in ('ftop', 'fbot'):
                            bad.append('%s: line %d does not follow from the wrong line (%s, the chain ends at %s)' % (what, i + 1, v, r.value))
                except Bad as e:
                    bad.append('%s: a line cannot be read: %s' % (what, e))
    return bad, {'kind': 'eval', 'src': src, 'name': name, 'tree': tree, 'vals': vals, 'order': order, 'base': base, 'runs': runs, 'mist': mist, 'truth': truth}


def as_signed(p):
    """A problem of plain arithmetic in the form verify_signed.check_problem reads."""
    def chain(c):
        c = dict(c)
        c['value'] = c['value'][0] if c['value'][1] == 1 else c['value']
        return c
    q = chain(p)
    q['mistakes'] = [dict(x, value=x['value'][0] if x['value'][1] == 1 else x['value']) for x in p['mistakes']]
    if 'runs' in p:
        q['runs'] = [dict(r, chain=chain(r['chain'])) if 'chain' in r else r for r in p['runs']]
    return q


def check_value(pid, p, deep):
    bad, w = VS.check_problem(pid, as_signed(p), deep)
    if (p['prompt'], p['label'], p['startLabel']) != ('Find the value.', '=', 'Start with the expression.'):
        bad.append('the words around the problem are %s' % ((p['prompt'], p['label'], p['startLabel']),))
    if not w:
        return bad, None
    tree, base, runs = w
    return bad, {'kind': 'value', 'src': p['src'], 'tree': tree, 'base': base, 'runs': runs, 'mist': VS.mistake_answers(tree, base, runs), 'truth': base.value}


def check_problem(pid, p, deep):
    """Everything the page says about one problem.  Gives (what is off, what this checker worked out)."""
    kind = kind_of(p['src'])
    if p.get('kind') != kind:
        return ['the page reads this as "%s", and it is written as "%s"' % (p.get('kind'), kind)], None
    try:
        return {'expr': check_expr, 'part': check_part, 'eval': check_eval, 'value': check_value}[kind](pid, p, deep)
    except Bad as e:
        return ['this checker stopped on the problem: %s' % e], None


def work_out(src):
    """What this checker makes of a problem, without the page: its kind, its answer and its chain."""
    kind = kind_of(src)
    if kind == 'expr':
        items = read_expr(src)
        base = ETwin(items)
        if sym_poly(src_sym(src)) != base.value:
            raise Bad('two ways of simplifying disagree')
        W = {'kind': kind, 'src': src, 'items': items, 'base': base, 'truth': base.value}
    elif kind == 'part':
        items, want, what = read_part(src)
        base = PTwin(items, want, what)
        W = {'kind': kind, 'src': src, 'items': items, 'want': want, 'what': what, 'base': base, 'truth': base.value}
    elif kind == 'eval':
        name, tree, vals, order = read_eval(src)
        base = VTwin(name, tree, vals, order)
        text = src.split(';')[0]
        if name:
            text = text.split('=', 1)[1]
        if src_sym(text).subs({sym(l): v for l, v in vals.items()}) != base.value:
            raise Bad('two ways of finding the value disagree')
        if len(base.steps) < 2:
            raise Bad('nothing to work out after the values are in')
        W = {'kind': kind, 'src': src, 'name': name, 'tree': tree, 'vals': vals, 'order': order, 'base': base, 'truth': base.value}
    else:
        tree = VS.read_src(src)
        base = VS.Twin(tree)
        if VS.value_of(tree) != base.value:
            raise Bad('two ways of finding the value disagree')
        W = {'kind': kind, 'src': src, 'tree': tree, 'base': base, 'truth': base.value}
    if not base.steps:
        raise Bad('nothing to work out in "%s"' % src)
    return W


def takes(src):
    try:
        work_out(src)
        return True
    except Bad:
        return False


def stem_of(W):
    if W['kind'] == 'eval':
        return W['base'].stem
    if W['kind'] == 'value':
        return W['base'].tex(W['tree'])
    return pieces_tex([chunk_piece(x) for x in W['items']])


# ---------- what a blank expects, and how a typed answer is graded ----------
def same_term(a, b):
    return a[0] == b[0] and (a[1] == b[1] or a[0] == 0)


def blank_expect(W, step, idx):
    """(the value of a blank, the wrong entries it recognizes, numbers only?, did its line produce it?)"""
    kind, base = W['kind'], W['base']
    st = base.steps[step]
    wrong = []
    if kind == 'value':
        piece = st['line'][idx]
        return piece[1], VS.blank_wrongs(W['tree'], base, step, idx, W['runs']), True, idx in st['made']
    if kind == 'eval' and step > 0:
        piece = st['line'][idx]
        tw = base.tw
        return piece[1], VS.blank_wrongs(base.tree, tw, step - 1, idx, VS.injections(base.tree, tw)), True, idx in st['made']
    if kind == 'eval':
        value = st['line'][idx][1]
        for l in W['order']:
            v = W['vals'][l]
            if v != value and all(o[1] != v for o in wrong):
                wrong.append(('swap', v))
        if value != 0 and all(o[1] != -value for o in wrong):
            wrong.append(('opposite', -value))
        return value, wrong, True, idx in st['made']
    piece = st['line'][idx]
    number = not isinstance(piece[2], tuple)
    value = (piece[2], '') if number else piece[2]

    def add(key, val):
        if same_term(val, value) or any(same_term(o[1], val) for o in wrong):
            return
        wrong.append((key, val))
    if kind == 'part':
        if step == 0:
            if value[0] < 0:
                add('signLost', (-value[0], value[1]))
        else:
            for key, at, v in W['mist']:
                if key != 'opposite':
                    add(key, (v, ''))
    else:
        for key in EXPR_KEYS:
            try:
                r = ETwin(W['items'], {'key': key, 'step': step})
            except Bad:
                continue
            if r.at != step or step >= len(r.steps):
                continue
            rs = r.steps[step]['line']
            q = rs[idx] if len(rs) == len(st['line']) else next((x for x in rs if x[2] is not None and x[2][1] == value[1]), None)
            if q is not None and q[2] is not None:
                add(key, q[2])
    if value[0] != 0:
        add('opposite', (-value[0], value[1]))
    if number:
        wrong = [(k, v[0]) for k, v in wrong]
    return (value[0] if number else value), wrong, value[1] == '', idx in st['made']


def term_text(v):
    if not isinstance(v, tuple):
        return str(v)
    return '0' if v[0] == 0 else plain(term_tex(v[0], v[1]))


def answer_text(W, value):
    return plain(poly_tex(value)) if W['kind'] == 'expr' else str(value)


def expected_grade(W, text):
    """How a typed answer should be graded: 'unreadable', or (right?, the mistake it names).  None: not decided here."""
    if W['kind'] == 'expr':
        t = read_typed(text)
        if t is None:
            return 'unreadable'
        poly, n = t
        if poly == W['base'].value:
            return (False, 'notDone') if n > max(1, len(W['base'].value)) else (True, None)
        for key, at, v in W['mist']:
            if poly == v:
                return (False, key)
        return (False, None)
    if not re.fullmatch(r'-?\d+', text):
        return None
    v = int(text)
    if v == W['truth']:
        return (True, None)
    for key, at, mv in W['mist']:
        if v == mv:
            return (False, key)
    return (False, None)


def skills_that_fit(W):
    """The skill tags a problem may carry, from what it is made of (not from its pattern's name)."""
    kind = W['kind']
    if kind == 'value':
        f = VS.skills_that_fit(W['tree'], any(s['type'] == 'opp' for s in W['base'].steps))
        return {a for a, b in (('subsigned', 'sub'), ('mulsigned', 'muldiv'), ('negbase', 'negbase')) if b in f}
    if kind == 'eval':
        if W['name']:
            return {'formula'}
        if any(v < 0 for v in W['vals'].values()):
            return {'subneg'}
        # reading the shorthand (3x, xy, x/4, x^2, 2(x + 1)) is one product, quotient or power; an expression with more
        # than one operation to work out is a substitution, and a single grouped piece such as 2(x + 1) is both
        fit = set()
        if not any(o[0] in '+-' for o in W['tree'].ops):
            fit.add('notation')
        if len(W['base'].steps) > 2:
            fit.add('subst')
        return fit
    if kind == 'part':
        return {'coefone'} if W['what'] == 'coef' and abs(W['truth']) == 1 else {'parts'}
    items, base = W['items'], W['base']
    pars = [x for x in items if isinstance(x, Par)]
    types = [s['type'] for s in base.steps]
    if not pars:
        fit = set()
        if 'combine' in types:
            fit.add('combine')
            if len({t.mono for t in items}) > 1:
                fit.add('like')
        if base.sites.get('coefOne'):
            fit.add('coefone')
        # a term with a minus sign in front of it moves, and has to take the sign along
        if any(s['type'] == 'group' and any(s['line'][i][2][0] < 0 for i in s['made']) for s in base.steps):
            fit.add('keeps')
        return fit
    if len(items) == 1:
        k = pars[0].k
        if abs(k) == 1 and len(pars[0].inner) > 1:
            return {'minus'}
        if len(pars[0].inner) == 1:                   # the opposite of one term is both a product and a minus sign in front of parentheses
            return {'multerm', 'minus'} if abs(k) == 1 else {'multerm'}
        return {'dist'} if k > 0 else {'distneg'}
    if all(x.k == -1 for x in pars):
        return {'minus'}
    if any(x.k == 1 for x in pars):
        return {'minus', 'distcomb'}
    return {'distcomb'}


# =========================================================================================================
# 7. typed answers: the values are written out here by hand; the page's reader has to agree with every one
# =========================================================================================================
XY = {'x': -2, '': 10}
TYPED_READS = [
    ('-2x + 10', (XY, 2)), ('10-2x', (XY, 2)), ('\u22122x + 10', (XY, 2)), ('10 + -2x', (XY, 2)), ('-2x+10.', (XY, 2)), ('-2*x+10', (XY, 2)),
    ('2x + 6 - 4x + 4', (XY, 4)), ('3x^2 - x', ({'x^2': 3, 'x': -1}, 2)), ('3x\u00b2 \u2212 x', ({'x^2': 3, 'x': -1}, 2)), ('5xy', ({'xy': 5}, 1)),
    ('5yx', ({'xy': 5}, 1)), ('X + 1', ({'x': 1, '': 1}, 2)), ('-x', ({'x': -1}, 1)), ('+7', ({'': 7}, 1)), ('0', ({}, 1)), ('x - x', ({}, 2)),
    ('2 x', ({'x': 2}, 1)), ('12', ({'': 12}, 1)), ('-7', ({'': -7}, 1)), ('xx', ({'x^2': 1}, 1)),
    ('x2', None), ('4x2 - 3x', None), ('-2(x-5)', None), ('2x +', None), ('', None), ('   ', None), ('x = 17', None), ('2x^', None), ('1/2x', None),
    ('2.5x', None), ('1234567x', None), ('x^12', None), ('2x 3', None), ('?', None), ('- - x', None),
]
D1 = '2(x + 3) - 4(x - 1)'
E1 = '3x^2 - 2x + 1 ; x = -2'
TYPED_GRADES = [
    (D1, '-2x + 10', (True, None)), (D1, '10 - 2x', (True, None)), (D1, '2x + 6 - 4x + 4', (False, 'notDone')), (D1, '-2x + 2', (False, 'negDist')),
    (D1, '-2x + 7', (False, 'firstOnly')), (D1, '6x + 10', (False, 'prodSign')), (D1, '8x', (False, 'unlike')), (D1, '2x - 10', (False, 'opposite')),
    (D1, '-2x + 11', (False, None)), (D1, '-2(x - 5)', 'unreadable'), (D1, '', 'unreadable'), (D1, '10', (False, None)),
    ('5x + 2 + x - 6', '6x - 4', (True, None)), ('5x + 2 + x - 6', '5x - 4', (False, 'coefOne')), ('5x + 2 + x - 6', '-4 + 6x', (True, None)),
    ('6 - 2x + 9 + 5x', '3x + 15', (True, None)), ('6 - 2x + 9 + 5x', '7x + 15', (False, 'signLost')), ('6 - 2x + 9 + 5x', '18x', (False, 'unlike')),
    ('2x - 2x', '0', (True, None)), ('3x - 3x + 4', '4', (True, None)), ('3x - 3x + 4', '0x + 4', (False, 'notDone')),
    (E1, '17', (True, None)), (E1, '-7', (False, 'negPow')), (E1, '9', (False, 'subNeg')), (E1, '18', (False, None)), (E1, '17x', 'unreadable'), (E1, 'seventeen', 'unreadable'),
    ('A = frac(b h, 2) ; b = 6, h = 5', 'A = 15', (True, None)), ('A = frac(b h, 2) ; b = 6, h = 5', '15', (True, None)), ('A = frac(b h, 2) ; b = 6, h = 5', 'a=15', (True, None)),
    ('A = frac(b h, 2) ; b = 6, h = 5', 'x', 'unreadable'), ('A = frac(b h, 2) ; b = 6, h = 5', '-15', (False, 'opposite')),
    ('coef(x, 3x^2 - x + 7)', '-1', (True, None)), ('coef(x, 3x^2 - x + 7)', '1', (False, 'signLost')), ('coef(x, 3x^2 - x + 7)', '0', (False, 'coefOne')),
    ('coef(x, 3x^2 - x + 7)', '3', (False, 'otherTerm')), ('coef(x, 3x^2 - x + 7)', '7', (False, 'otherTerm')), ('coef(x, 3x^2 - x + 7)', '-x', 'unreadable'),
    ('const(4x - 9)', '-9', (True, None)), ('const(4x - 9)', '9', (False, 'signLost')), ('const(4x - 9)', '4', (False, 'otherTerm')), ('const(4x - 9)', '5', (False, None)),
    ('x^2 - 4x ; x = -3', '21', (True, None)), ('x^2 - 4x ; x = -3', '3', (False, 'negPow')), ('x^2 - 4x ; x = -3', '-3', (False, 'subNeg')),
    ('-x + 6 ; x = -4', '10', (True, None)), ('-x + 6 ; x = -4', '2', (False, 'oppNeg')),
    ('5x ; x = 7', '35', (True, None)), ('5x ; x = 7', '57', (False, 'jux')), ('5x ; x = 7', '12', (False, 'jux')),
    ('y = m x + b ; m = -3, x = 2, b = 7', '1', (True, None)), ('y = m x + b ; m = -3, x = 2, b = 7', '11', (False, 'swap')),
    ('3 - 8', '-5', (True, None)), ('3 - 8', '5', (False, 'sumSign')), ('3 - 8', '11', (False, 'sumSign')), ('3 - 8', '12', (False, None)),
]
BAD_TEXTS = ['2(x + 3) -', 'x +', '+x', '(x + 3)', '2(x + 3)(x - 1)', '2x + 3 = 7', 'x^4 + 1', '3x + 0', '1(x + 2)', '2(3x + 4x)', 'x + (3x)', '3 * -4x',
             'x + 1', '3x', 'frac(x, 2) + 1', '2((x + 1))', 'coef(x, 3x)', 'coef(x, 2x + 3x + 1)', 'coef(y, 2x + 3)', 'const(2x + 3x)', 'const(x, 2x + 3)',
             'coef(2x + 3)', 'const(2x + 3y)', 'x^2 + 1 ; x = 300', 'x + 1 ; y = 2', 'x + 1 ; x = 2, y = 3', 'x + y ; x = 2', 'x + 1 ; x = 2 ; x = 3',
             'A = b h ; A = 3, b = 2, h = 1', '3 + -x ; x = 2', '-(x + 1) ; x = 2', 'x^4 ; x = 2', 'frac(x + 5, 2) ; x = 4', 'x ; x = 3', 'x + 1 ; x = 2.5']
GOOD_TEXTS = ['3x + 4 + 2x - 5', '2(x + 3) - 4(x - 1)', '-(x - 3)', '3 * 2x', '-(-2x)', '4 * (-3k)', '-5(2x)', 'x + x + x', '3x - 3x + 4', '2x - 2x',
              '5 + (x - 3)', '2ab + 3a - ab', 'x^2 + x^3 - 2x^2', '-(2x - 4) - (x + 1)', '2(3x^2 - x + 4) - 3(x^2 + 2x - 1)', '4 - x - 4 + x', '-x - x',
              'coef(x, 3x^2 - 5x + 7)', 'coef(x^2, x^2 - 5x + 7)', 'const(4x - 9)', 'coef(y, 2x - y)', 'const(-3 + x)',
              '3x^2 - 2x + 1 ; x = -2', 'A = frac(b h, 2) ; b = 6, h = 5', '-x^2 ; x = -3', '(x + 1)^2 ; x = 2', 'frac(x + 5, 3) ; x = 4', 'x / 2 ; x = 8',
              '2(x + 1)(x - 1) ; x = 3', '-x ; x = -5', 'x y ; x = 3, y = -4', '-x - 5 ; x = 3', 'x + 0 ; x = 0', '3 - 8', '-2 * (-5)', '(-3)^2']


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
    walk([C.WHY['paras'], C.WHY['after'], C.WHY['check_title'], C.WHY['check_intro'], [q['prompt'] for q in C.PREREQ],
          [C.SEE[k] for k in ('title', 'intro', 'howto', 'try', 'idea')],
          [[ln[k] for k in ('title', 'intro', 'steps', 'note', 'mistakes')] + [w['label'] for w in ln['worked']] for ln in C.LEARN],
          [[w[k] for k in ('story', 'setup', 'answer', 'label')] for w in C.WORD['items']], [v[1:] for v in C.MISTAKES.values()], getattr(C, 'TEXT', {})])
    return out


# =========================================================================================================
# 8. word problems
# =========================================================================================================
def check_word(C, D, P, worked):
    items = C.WORD['items']
    tabs = [ln['tab'] for ln in C.LEARN]
    tab_of = {k: tab for k, _, _, tab, _ in C.SKILLS}
    got_tabs = [tab_of.get(w['skill']) for w in items]
    if got_tabs != [t for t in tabs for _ in range(2)]:
        fail('Word Problems should hold two stories for each skill tab, in the order of the tabs (now %s)' % got_tabs)
    if C.WORD['mode'] != 'one':
        fail('Word Problems on this sheet have one typed answer: set mode to "one"')
    for i, w in enumerate(items):
        qid = 'word-%d' % (i + 1)
        if qid not in worked:
            fail('%s: the problem could not be worked out, so its story was not checked' % qid)
            continue
        W = worked[qid]
        kind, base = W['kind'], W['base']
        if kind not in ('expr', 'eval'):
            fail('%s: a story leads to a value to find or an expression to simplify' % qid)
            continue
        if w.get('let'):
            fail('%s: a story on this sheet has no "let" line' % qid)
        if not w['label'] or w['label'].rstrip()[-1] in '.:?':
            fail('%s: the label names the answer, without a period or a colon ("%s")' % (qid, w['label']))
        last = re.split(r'(?<=[.?])\s+', w['story'].strip())[-1]
        if kind == 'eval' and not last.endswith('?'):
            fail('%s: a story that asks for a value should end with its question' % qid)
        if kind == 'expr' and not last.startswith('Write a simplified expression'):
            fail('%s: a story that asks for an expression should end with "Write a simplified expression ..."' % qid)
        stem = stem_of(W)
        # the story's numbers are the numbers of the problem (and of the values it gives), each once; when the story
        # prints the expression itself, the expression's numbers are there a second time
        story = []
        for f in formulas(w['story']):
            if re.search(r'[A-Za-z]', re.sub(r'\\[A-Za-z]+', '', f)):
                if len(squash(f)) > 1 and squash(f) not in squash(stem) and squash(f) != squash(stem):
                    fail('%s: the story holds the formula $%s$, which is not a piece of the problem $%s$' % (qid, f, stem))
            story.extend(tex_ints(f))
        for word, n in w.get('words', {}).items():
            if not re.search(r'\b%s\b' % re.escape(word), w['story']):
                fail('%s: "words" lists "%s", which the story does not say' % (qid, word))
            if n != 1 or not any(isinstance(x, Term) and abs(x.c) == 1 and x.mono for x in W.get('items', [])):
                fail('%s: a number written as a word stands for a letter with no number in front' % qid)
        need = tex_ints(stem) + ([abs(v) for v in W['vals'].values()] if kind == 'eval' else [])
        if sorted(story) not in (sorted(need), sorted(need + tex_ints(stem))):
            fail('%s: the story has the numbers %s and the problem has %s' % (qid, sorted(story), sorted(need)))
        # the setup line ends with the problem itself (for a value to find: with the values in place)
        fs = formulas(w['setup'])
        target = ' '.join(q[0] for q in base.put['line']) if kind == 'eval' else stem
        if not fs or squash(fs[-1]) != squash(target):
            fail('%s: the setup line should end with $%s$ (it ends with $%s$)' % (qid, target, fs[-1] if fs else ''))
        if not w['setup'].rstrip().endswith('$.'):
            fail('%s: the setup line should end with the problem and a period' % qid)
        for f in fs[:-1]:
            for n in tex_ints(f):
                if n not in need:
                    fail('%s: the setup line has the number %s, which is not in the problem' % (qid, n))
            if squash(f) not in squash(stem) and squash(f) not in squash(target) and not re.fullmatch(r'-?\d+|[A-Za-z]', squash(f)):
                fail('%s: the setup line holds $%s$, which is not a piece of the problem' % (qid, f))
        # the closing sentence names the answer first; an expression in it equals the answer; a number in it is a number
        # of the story or the value of a formula listed in "also"
        fa = formulas(w['answer'])
        ans = answer_text(W, W['truth'])
        want_first = pieces_tex([tpiece(Term(c, k)) for c, k in base.final]) if kind == 'expr' else str(W['truth'])
        if not fa or squash(fa[0]) != squash(want_first):
            fail('%s: the closing sentence should name the answer, $%s$, first (it has %s)' % (qid, want_first, fa[:1]))
        also = []
        for e in w.get('also', []):
            try:
                also.append(VS.value_of(VS.read_src(e)))
            except Bad as err:
                fail('%s: "also" lists %s, which this checker cannot work out (%s)' % (qid, e, err))
        said = []
        for f in fa[1:]:
            try:
                e = tex_expr(f)
            except Bad as err:
                fail('%s: a formula of the closing sentence cannot be read: %s' % (qid, err))
                continue
            if e.free_symbols:
                if kind != 'expr' or not same_expr(e, poly_sym(W['truth'])):
                    fail('%s: the closing sentence has $%s$, which does not equal the answer' % (qid, f))
                continue
            v = int(e) if e.is_Integer else e
            said.append(v)
            if v not in also and abs(v) not in story and v != W['truth']:
                fail('%s: the closing sentence has $%s$, which is neither the answer, a number of the story, nor the value of a formula in "also"' % (qid, f))
        for v, e in zip(also, w.get('also', [])):
            if v not in said and not (kind == 'expr' and abs(v) in [abs(c) for c in W['truth'].values()]):
                fail('%s: "also" lists %s, which the closing sentence does not use' % (qid, e))
        got = P[qid]['value']
        if (got.get('poly') if kind == 'expr' else got) != (W['truth'] if kind == 'expr' else [W['truth'], 1]):
            fail('%s: the page gives %s, the answer is %s' % (qid, got, ans))
    print('word problems: %d stories, each tied to its problem (numbers, setup line, closing sentence)' % len(items))


# =========================================================================================================
# 9. See It: the algebra tiles, modeled here on their own
# =========================================================================================================
TILES_MOST, TILES_ROOM = 12, {'x': 4, 'u': 7}
TILES_LABEL = {'one': 'Move one tile', 'all': 'Sort all the tiles', 'reset': 'Start over',
               'copy': {'2': 'Make 2 copies', '3': 'Make 3 copies', '-1': 'Take the opposite', '-2': 'Make 2 copies and flip them', '-3': 'Make 3 copies and flip them'}}
TILES_FIXED = {'missed': 'Drop the tile on a tray.', 'over': 'The tiles are sorted. Choose another expression, or press Start over.',
               'sort': ' Drag each tile to the tray for its shape.'}
TILES_BAD = ['x + 1', '2x^2 + x + x', '2y + 3 + y', '4(x + 1)', '5 + (x + 1)', '-4(x - 1)', '5x + 3 + x', '8 + 2 + x + x', '3(x + 3) + x + 2', '2 * 3x', '2x ; x = 3', 'coef(x, 2x + 1)',
             '-(x + 8)', '3(2x + 1)']


class Tiles(object):
    def __init__(self, src):
        if kind_of(src) != 'expr':
            raise Bad('the tiles show an expression to simplify')
        items = read_expr(src)
        if not ETwin(items).steps:
            raise Bad('nothing to work out')
        self.src, self.items, self.chunks, n = src, items, [], 0
        most = {'x': [0, 0], 'u': [0, 0]}

        def term(t, k):
            if t.mono not in ('x', ''):
                raise Bad('the tiles show x and 1 only')
            kind, c = ('x' if t.mono == 'x' else 'u'), t.c * k
            most[kind][1 if c < 0 else 0] += abs(c)
            return (t.c, kind), abs(c)
        for it in items:
            if isinstance(it, Term):
                t, a = term(it, 1)
                self.chunks.append((None, [t]))
                n += a
            else:
                if it.k == 1 or it.dot or abs(it.k) > 3:
                    raise Bad('the tiles show a number from 2 to 3, or a minus sign, in front of parentheses')
                ts = []
                for t0 in it.inner:
                    t, a = term(t0, it.k)
                    ts.append(t)
                    n += a
                self.chunks.append((it.k, ts))
        if n > TILES_MOST:
            raise Bad('more than %d tiles' % TILES_MOST)
        if any(most[kd][s] > TILES_ROOM[kd] for kd in 'xu' for s in (0, 1)):
            raise Bad('a tray has no room for these tiles')
        self.tex = terms_tex(items)
        self.reset()

    def reset(self):
        self.made, self.put = set(), {}
        self.msg = self.prompt()

    # ----- what there is
    def tiles(self):
        out = []
        for ci, (k, terms) in enumerate(self.chunks):
            is_open = k is not None and ci not in self.made
            copies = 1 if (k is None or is_open) else abs(k)
            flip = -1 if (k is not None and not is_open and k < 0) else 1
            for cp in range(copies):
                for ti, (c, kind) in enumerate(terms):
                    for i in range(abs(c)):
                        tid = '%d.%d.%d.%d' % (ci, cp, ti, i)
                        out.append([tid, kind, (-1 if c < 0 else 1) * flip, self.put.get(tid, 'mat'), 1 if is_open else 0])
        return out

    def next_paren(self):
        return next((i for i, (k, _) in enumerate(self.chunks) if k is not None and i not in self.made), -1)

    def trays(self):
        t = {'x': [0, 0], 'u': [0, 0]}
        for tid, kind, sign, where, _ in self.tiles():
            if where != 'mat':
                t[kind][0 if sign > 0 else 1] += 1
        return t

    def net(self, kind):
        t = self.trays()[kind]
        return t[0] - t[1]

    def pairs(self, kind):
        return min(self.trays()[kind])

    def stage(self):
        if self.next_paren() != -1:
            return 'copy'
        return 'sort' if any(t[3] == 'mat' for t in self.tiles()) else 'done'

    def tray_tex(self, kind):
        n = self.net(kind)
        return '0' if n == 0 else term_tex(n, 'x' if kind == 'x' else '')

    def result_tex(self):
        return poly_tex({k: v for k, v in (('x', self.net('x')), ('', self.net('u'))) if v})

    def line_tex(self):
        ps = []
        for ci, (k, terms) in enumerate(self.chunks):
            if k is None:
                ps.append(tpiece(Term(terms[0][0], 'x' if terms[0][1] == 'x' else '')))
            elif ci not in self.made:
                ps.append(chunk_piece(self.items[ci]))
            else:
                ps.extend(tpiece(Term(k * c, 'x' if kind == 'x' else '')) for c, kind in terms)
        return pieces_tex(ps)

    @staticmethod
    def inner_tex(terms):
        return pieces_tex([tpiece(Term(c, 'x' if kind == 'x' else '')) for c, kind in terms])

    def eq_tex(self):
        t, line = self.tex, self.line_tex()
        if line != t:
            t += ' = ' + line
        if self.stage() == 'done' and self.result_tex() != line:
            t += ' = ' + self.result_tex()
        return t

    # ----- what it says
    def prompt(self):
        at = self.next_paren()
        t = 'The mat shows %s. A long tile is %s and a small square is %s. A red tile is negative.' % (m(self.tex), m('x'), m('1'))
        if at == -1:
            return t + TILES_FIXED['sort']
        k, terms = self.chunks[at]
        t += ' The box holds the tiles of %s. ' % m(self.inner_tex(terms))
        if k > 1:
            t += 'The %s in front asks for %s copies of the box.' % (m(k), m(k))
        elif k == -1:
            t += 'The minus sign in front asks for the opposite of every tile in the box.'
        else:
            t += 'The %s in front asks for %s copies of the box, with every tile flipped to its opposite.' % (m(k), m(-k))
        return t + ' Press %s.' % TILES_LABEL['copy'][str(k)]

    def copied(self, at):
        k, terms = self.chunks[at]
        nx = self.next_paren()
        if k > 1:
            t = 'There are now %s copies of %s. Every tile in the box was copied, so ' % (m(k), m(self.inner_tex(terms)))
        elif k == -1:
            t = 'Every tile in the box is flipped to its opposite, so '
        else:
            t = 'There are now %s copies of the box, and every tile is flipped to its opposite. So ' % m(-k)
        t += '%s is %s.' % (m(('-' if k == -1 else str(k)) + '(' + self.inner_tex(terms) + ')'), m(self.inner_tex([(k * c, kind) for c, kind in terms])))
        return t + (TILES_FIXED['sort'] if nx == -1 else ' Now press %s.' % TILES_LABEL['copy'][str(self.chunks[nx][0])])

    def done_msg(self):
        return 'Every tile is sorted. The x tray shows %s and the unit tray shows %s, so %s.' % (
            m(self.tray_tex('x')), m(self.tray_tex('u')), m(self.tex + ' = ' + self.result_tex()))

    def describe(self):
        mat, count = [t for t in self.tiles() if t[3] == 'mat'], {}

        def words(kind, sign, n):
            return '%d %s%s %s' % (n, 'negative ' if sign < 0 else 'positive ', 'x' if kind == 'x' else 'unit', 'tile' if n == 1 else 'tiles')

        def tray(kind):
            n = self.net(kind)
            return 'is empty' if n == 0 else 'holds ' + words(kind, n, abs(n))
        for t in mat:
            key = (t[1], t[2])
            count[key] = count.get(key, 0) + 1
        lst = [words(kd, sg, count[(kd, sg)]) for kd, sg in (('x', 1), ('x', -1), ('u', 1), ('u', -1)) if (kd, sg) in count]
        return ('A mat and two trays. The mat ' + ('holds ' + list_words(lst) if lst else 'is empty')
                + (', some of them in a box' if self.next_paren() != -1 else '')
                + '. The x tray %s. The unit tray %s.' % (tray('x'), tray('u')))

    # ----- what can be done
    def mat_tile(self, tid):
        return next((t for t in self.tiles() if t[0] == tid and t[3] == 'mat'), None)

    def can(self, act):
        mm = re.fullmatch(r'(put|miss|early):([\d.]+)(?::([xu]))?', act)
        sg = self.stage()
        if act == 'reset':
            return bool(self.made or self.put)
        if act == 'copy':
            return sg == 'copy'
        if act in ('one', 'all'):
            return sg == 'sort'
        if not mm:
            return False
        if mm.group(1) == 'early':
            return sg == 'copy' and self.mat_tile(mm.group(2)) is not None
        if mm.group(1) == 'put' and not mm.group(3):
            return False
        return sg == 'sort' and self.mat_tile(mm.group(2)) is not None

    def place(self, tile):
        before = self.pairs(tile[1])
        self.put[tile[0]] = tile[1]
        paired = self.pairs(tile[1]) > before
        pair_words = 'A positive tile and a negative tile of the same shape add to zero, so the pair is taken away. '
        if self.stage() == 'done':
            self.msg = (pair_words if paired else '') + self.done_msg()
        else:
            self.msg = 'Correct. ' + (pair_words if paired else '') + 'The %s tray now shows %s.' % ('x' if tile[1] == 'x' else 'unit', m(self.tray_tex(tile[1])))

    def apply(self, act):
        mm = re.fullmatch(r'(put|miss|early):([\d.]+)(?::([xu]))?', act)
        if not self.can(act):
            if self.stage() == 'done' and act not in ('reset', 'copy'):
                self.msg = TILES_FIXED['over']
            return
        if act == 'reset':
            self.reset()
        elif act == 'copy':
            at = self.next_paren()
            self.made.add(at)
            self.msg = self.copied(at)
        elif act == 'one':
            self.place([t for t in self.tiles() if t[3] == 'mat'][0])
        elif act == 'all':
            for t in self.tiles():
                if t[3] == 'mat':
                    self.put[t[0]] = t[1]
            self.msg = self.done_msg()
        else:
            tile = self.mat_tile(mm.group(2))
            if mm.group(1) == 'early':
                self.msg = 'The parentheses come first. Press %s.' % TILES_LABEL['copy'][str(self.chunks[self.next_paren()][0])]
            elif mm.group(1) == 'miss':
                self.msg = TILES_FIXED['missed']
            elif mm.group(3) != tile[1]:
                self.msg = ('Not quite. That is %s, and this tray is for %s. Only like terms, which are tiles of the same shape, are counted together.'
                            % (('an %s tile' % m('x'), 'unit tiles') if tile[1] == 'x' else ('a unit tile', '%s tiles' % m('x'))))
            else:
                self.place(tile)


def check_figure(C, fig):
    if fig['labels'] != TILES_LABEL:
        fail('the tiles: the buttons read %s, expected %s' % (fig['labels'], TILES_LABEL))
    if fig['fixed'] != TILES_FIXED or fig['most'] != TILES_MOST or fig['room'] != TILES_ROOM:
        fail('the tiles: the fixed messages or the limits are %s, %s, %s' % (fig['fixed'], fig['most'], fig['room']))
    for name in (TILES_LABEL['one'], TILES_LABEL['all']):
        if name not in C.SEE['howto']:
            fail('the tiles: the how-to names its buttons; "%s" is missing' % name)
    if len(fig['presets']) != len(C.SEE['presets']) or len(C.SEE['presets']) < 4:
        fail('the tiles: %d expressions were walked, %d are listed (four or more expected)' % (len(fig['presets']), len(C.SEE['presets'])))
    if fig['refused'] != [True] * len(TILES_BAD):
        fail('the tiles: an expression they cannot show was not refused (%s)' % [s for s, r in zip(TILES_BAD, fig['refused']) if not r])
    for src in TILES_BAD:
        try:
            Tiles(src)
            fail('the tiles: this checker does not refuse %s' % src)
        except Bad:
            pass
    n_snap, kinds_seen, stages = 0, set(), set()
    for pre in fig['presets']:
        src = pre['src']
        try:
            mine = Tiles(src)
            answer = ETwin(read_expr(src)).value
            truth = sympy.expand(src_sym(src))
        except Bad as e:
            fail('the tiles: %s cannot be shown: %s' % (src, e))
            continue
        if squash(pre['tex']) != squash(mine.tex):
            fail('the tiles: %s is printed "%s"' % (src, pre['tex']))
        kinds_seen.update(k for k, _ in mine.chunks)
        for name, trail in sorted(pre['walks'].items()):
            mine.reset()
            for t in trail:
                n_snap += 1
                what = 'the tiles: %s, walk "%s", after "%s"' % (src, name, t['act'])
                if t['act'] != 'start':
                    act = t['act']
                    mine.apply(act)
                stages.add(mine.stage())
                tr = mine.trays()
                want = {'stage': mine.stage(), 'msg': mine.msg, 'eq': mine.eq_tex(), 'line': mine.line_tex(), 'result': mine.result_tex(), 'say': mine.describe(),
                        'trays': {'x': tr['x'], 'u': tr['u']}, 'tiles': mine.tiles()}
                for k, v in want.items():
                    if t[k] != v:
                        fail('%s: %s is %s, expected %s' % (what, k, str(t[k])[:200], str(v)[:200]))
                        break
                first = next((x for x in mine.tiles() if x[3] == 'mat'), None)
                for a, got in t['can'].items():
                    real = a.replace('#', first[0]) if first else a
                    if '#' in a and not first:
                        fail('%s: an action on a tile is listed when the mat is empty' % what)
                    elif mine.can(real) != got:
                        fail('%s: the page %s "%s", expected the other' % (what, 'allows' if got else 'refuses', a))
                # what the picture shows is true: the line under the mat equals the expression, and at the end the trays hold the answer
                try:
                    for part in t['eq'].split('='):
                        if not same_expr(tex_expr(part), truth):
                            fail('%s: "%s" does not equal the expression' % (what, part.strip()))
                    if t['stage'] == 'done':
                        got_poly = {k: v for k, v in (('x', tr['x'][0] - tr['x'][1]), ('', tr['u'][0] - tr['u'][1])) if v}
                        if got_poly != answer or not same_expr(tex_expr(t['result']), truth):
                            fail('%s: the trays hold %s at the end, and the answer is %s' % (what, got_poly, answer))
                    for a, b in re.findall(r'\$([^$=]+)\$ is \$([^$=]+)\$', t['msg']):
                        if not same_expr(tex_expr(a), tex_expr(b)):
                            fail('%s: the message says $%s$ is $%s$' % (what, a, b))
                except Bad as e:
                    fail('%s: a formula cannot be read: %s' % (what, e))
                if any(max(tr[kd]) > TILES_ROOM[kd] for kd in 'xu') or len(t['tiles']) > TILES_MOST:
                    fail('%s: more tiles than the mat or a tray has room for' % what)
        if not any(t['stage'] == 'done' for trail in pre['walks'].values() for t in trail):
            fail('the tiles: no walk of %s reaches the end' % src)
    for need, words in ((None, 'like terms with no parentheses'), (-1, 'a minus sign in front of parentheses')):
        if need not in kinds_seen:
            fail('the tiles: no listed expression shows %s' % words)
    if not any(k is not None and k > 1 for k in kinds_seen) or not any(k is not None and k < -1 for k in kinds_seen):
        fail('the tiles: the listed expressions should show a positive and a negative number in front of parentheses')
    msgs = {t['msg'] for pre in fig['presets'] for trail in pre['walks'].values() for t in trail}
    for words in ('add to zero', 'Not quite. That is', 'The parentheses come first', TILES_FIXED['missed'], TILES_FIXED['over']):
        if not any(words in x for x in msgs):
            fail('the tiles: no walk shows the message with "%s"' % words)
    print('See It: %d expressions on the tiles, %d moves replayed on a second model (buttons, every tile dragged, wrong trays, zero pairs); %d expressions refused'
          % (len(fig['presets']), n_snap, len(TILES_BAD)))


# =========================================================================================================
# 10. the whole sheet
# =========================================================================================================
def val_of(W, v):
    """A value from the page's dump in this file's form."""
    return v.get('poly') if W['kind'] == 'expr' else (v[0] if v[1] == 1 else v)


# The skills that teach each kind of move, by their ids in the skill map: a line of Why It Matters is marked with one of them.
WHY_MARKS = {
    'put': ('substitute-into-expression', 'substitute-negative-value', 'substitute-into-formula'),
    'mul': ('multiply-term-by-number',),
    'dist': ('distribute-over-parentheses', 'distribute-negative-number'),
    'drop': ('minus-before-parentheses',),
    'group': ('term-keeps-its-sign', 'like-terms-identify'),
    'combine': ('combine-like-terms',),
}


def said_pairs(text):
    """What one string of the lesson says about its formulas: (kind, the two formulas, the letters given a value, the words before)."""
    out = []
    spots = [(m.start(), m.end(), m.group(1)) for m in re.finditer(r'\$([^$]+)\$', text)]
    for (a0, a1, fa), (b0, b1, fb) in zip(spots, spots[1:]):
        between, after = text[a1:b0], text[b1:b1 + 12]
        start = max(text.rfind('. ', 0, a0), text.rfind(': ', 0, a0)) + 1
        lead = text[start:a0]
        env = {m.group(1): int(m.group(2)) for m in re.finditer(r'\$([A-Za-z]) = (-?\d+)\$', text[max(text.rfind('. ', 0, a0), 0):a0])}
        if between in (' is ', ', which is ', ' becomes ', ', or ') and not re.match(r' (times|divided|plus|minus|more|less)\b', after) and '=' not in fa + fb:
            out.append(('same', fa, fb, env, lead))
        if between == ' and ' and re.match(r' are like terms', after):
            out.append(('like', fa, fb, env, lead))
        if between == ' and ' and re.match(r' are not\b', after) and 'like terms' in text[start:a0]:
            out.append(('unlike', fa, fb, env, lead))
    for m in re.finditer(r'the terms(?: of \$([^$]+)\$)? are ((?:\$[^$]+\$(?:, | and )?)+)', text):
        start = max(text.rfind('. ', 0, m.start()), 0)
        before = re.findall(r'\$([^$]+)\$', text[start:m.start()])
        whole = m.group(1) or (before[-1] if before else None)
        out.append(('terms', whole, re.findall(r'\$([^$]+)\$', m.group(2)), {}, ''))
    return out


def check_said(texts):
    """A sentence that says one formula is another, that two terms are like terms, or what the terms of an expression are, has to be true."""
    n = 0
    for text in texts:
        for kind, fa, fb, env, lead in said_pairs(text):
            n += 1
            try:
                if kind == 'terms':
                    if fa is None:
                        fail('the lesson lists terms (%s) and does not name the expression they come from' % ', '.join(fb))
                        continue
                    parts = [tex_expr(x) for x in fb]
                    if sorted(str(sympy.expand(x)) for x in parts) != sorted(str(x) for x in sympy.Add.make_args(sympy.expand(tex_expr(fa)))):
                        fail('the lesson says the terms of $%s$ are %s, and they are not' % (fa, ', '.join('$%s$' % x for x in fb)))
                    continue
                ea, eb = tex_expr(fa), tex_expr(fb)
                if kind == 'same':
                    sub = {sym(l): v for l, v in env.items()}
                    ea, eb = ea.subs(sub), eb.subs(sub)
                    if re.search(r'opposite of $', lead):
                        ea = -ea
                    if not same_expr(ea, eb):
                        fail('the lesson says that $%s$ is $%s$%s, and it is not' % (fa, fb, (' (with %s)' % ', '.join('%s = %s' % kv for kv in sorted(env.items()))) if env else ''))
                else:
                    ka, kb = list(sym_poly(ea)), list(sym_poly(eb))
                    if len(ka) != 1 or len(kb) != 1 or (ka == kb) != (kind == 'like'):
                        fail('the lesson says that $%s$ and $%s$ are %slike terms, and that is not so' % (fa, fb, '' if kind == 'like' else 'not '))
            except Bad as e:
                fail('the lesson says something about $%s$ and $%s$ that cannot be read here: %s' % (fa, fb, e))
    return n


def blank_val(v):
    return (v['c'], v['mono']) if isinstance(v, dict) else v


def find_close(c, W, tw, at, has_like):
    """A wrong choice of Find the Mistake that a student could also defend for the wrong line."""
    st = tw.steps[at]
    if c == 'notDone' and has_like:
        return 'the wrong line still has like terms, so "like terms to combine" is true of it'
    if c in ('prodSign', 'negDist') and st['type'] in ('dist', 'mul') and st.get('k', 1) < 0:
        return 'a negative number is distributed on that line, so a sign slip there can be told either way'
    if c == 'signLost' and st['type'] in ('dist', 'drop'):
        return 'terms come out of parentheses on that line, so a lost sign there can be told either way'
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
    cmd = [V.node_bin(), os.path.join(HERE, 'tools', 'dump_expr.js'), data_path, str(nfull), str(nruns)]
    if C.SHEET.get('figure'):
        cmd.append(os.path.join(sheet_dir, C.SHEET['figure']))
    env = dict(os.environ, AF_TYPED=json.dumps({'reads': [t for t, _ in TYPED_READS], 'grades': [[s, t] for s, t, _ in TYPED_GRADES],
                                                'bad': BAD_TEXTS, 'good': GOOD_TEXTS}), AF_TILES_BAD=json.dumps(TILES_BAD))
    ran = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if ran.returncode:
        why = [x for x in ran.stderr.splitlines() if x.strip() and not x.startswith('    at ')]
        fail('the page\'s own model stopped while working the sheet out: %s' % (' / '.join(why[-3:])[:300] or 'no message'))
        print('\nFAILED: %d problem(s)' % len(V.FAILS))
        for msg in V.FAILS:
            print('  - ' + msg)
        sys.exit(1)
    dump = json.loads(ran.stdout)
    P = dump['problems']
    want_keys = {'expr': EXPR_KEYS, 'sub': SUB_KEYS, 'part': PART_KEYS, 'value': VS.VALUE_KEYS}
    if dump['keys'] != want_keys:
        fail('the page tries the named mistakes in the order %s; expected %s' % (dump['keys'], want_keys))
    if dump['goal'] != GOAL:
        fail('the short names of the moves are %s, expected %s' % (dump['goal'], GOAL))
    if dump['most'] != MOST_VALUE:
        fail('the page lets a letter take a value up to %s (%d expected)' % (dump['most'], MOST_VALUE))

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
        W = worked[g['id']]
        base = W['base']
        want_texts = [answer_text(W, W['truth'])] + [answer_text(W, v) for _, _, v in W['mist']]
        if W['kind'] == 'expr':
            far = dict(W['truth'])
            far[''] = far.get('', 0) + 1000
            want_texts.append(plain(poly_tex(far)))
            if base.steps[-1]['type'] == 'combine':
                before = base.steps[-2]['line'] if len(base.steps) > 1 else base.start
                want_texts.append(plain(pieces_tex(before)))
        else:
            want_texts.append(str(W['truth'] + 1000))
        if [r['typed'] for r in g['results']] != want_texts:
            fail('%s: the answers tried are %s, expected %s' % (g['id'], [r['typed'] for r in g['results']], want_texts))
            continue
        for r in g['results']:
            n_graded += 1
            want = expected_grade(W, r['typed'])
            got = 'unreadable' if r.get('unreadable') else (r['ok'], r['key'])
            if want is not None and got != want:
                fail('%s  %s: the typed answer %s is graded %s, expected %s' % (g['id'], W['src'], r['typed'], got, want))
        if not g['results'][0].get('ok'):
            fail('%s: the right answer, %s, is not accepted' % (g['id'], want_texts[0]))
        for (key, _, v), r in zip(W['mist'], g['results'][1:]):
            if r.get('ok') or r.get('key') != key:
                fail('%s: the answer %s of the mistake "%s" is graded %s' % (g['id'], r['typed'], key, (r.get('ok'), r.get('key'))))
            if key not in C.MISTAKES:
                fail('%s: the mistake "%s" is not in the tag table' % (g['id'], key))
        if W['kind'] == 'expr' and base.steps[-1]['type'] == 'combine' and g['results'][-1].get('key') != 'notDone':
            fail('%s: the line before the like terms were combined, %s, should be named as not finished' % (g['id'], want_texts[-1]))
    print('grading: %d typed answers graded as expected: each right answer, each named mistake\'s answer, an expression left uncombined, another answer' % n_graded)

    # ---- blanks
    by_item, n_blank, n_echo, n_moved = {}, 0, 0, 0
    for b in dump['blanks']:
        by_item.setdefault(b['id'], []).append(b)
    for ln in D['learn']:
        for it in ln['faded'] + ln['quick']:
            pid = it['id']
            if pid not in worked:
                continue
            W = worked[pid]
            base, p = W['base'], P[pid]
            got = by_item.get(pid, [])
            if len(got) != len(it['blanks']):
                fail('%s: %d blanks listed, %d described' % (pid, len(it['blanks']), len(got)))
            if len({(b['step'], b['idx']) for b in got}) != len(got):
                fail('%s: a blank is listed twice' % pid)
            uids, lines_with = {}, set()
            for b in got:
                n_blank += 1
                st = base.steps[b['step']] if b['step'] < len(base.steps) else None
                val_at = 2 if W['kind'] in ('expr', 'part') else 1
                uid_at = 3 if W['kind'] in ('expr', 'part') else 2
                if b['side'] != 'L' or st is None or b['idx'] >= len(st['line']) or st['line'][b['idx']][val_at] is None:
                    fail('%s: blank %d is not on a number or a term' % (pid, b['k'] + 1))
                    continue
                piece = st['line'][b['idx']]
                value, want, num_only, made = blank_expect(W, b['step'], b['idx'])
                if not made or not b['made']:
                    fail('%s: blank %d (line %d) is on a number or a term that its line did not produce' % (pid, b['k'] + 1, b['step'] + 1))
                if blank_val(b['value']) != value or b['numOnly'] != num_only:
                    fail('%s: blank %d expects %s, what stands there is %s' % (pid, b['k'] + 1, b['value'], value))
                if [(w['key'], blank_val(w['value'])) for w in b['wrong']] != want:
                    fail('%s: blank %d recognizes the wrong entries %s, expected %s' % (pid, b['k'] + 1, [(w['key'], blank_val(w['value'])) for w in b['wrong']], want))
                for w in b['wrong']:
                    if w['key'] not in C.MISTAKES:
                        fail('%s: blank %d names the mistake "%s", which is not in the tag table' % (pid, b['k'] + 1, w['key']))
                other = (value[0] + 1000, value[1]) if isinstance(value, tuple) else value + 1000
                # the right value written as a sum of two is work, not a result: a blank takes one number or one term
                split = (term_text((value[0] - 1, value[1])) + ' + ' + term_text((1, value[1]))) if isinstance(value, tuple) else '%d + 1' % (value - 1)
                tries = ([(term_text(value), (True, None))] + [(term_text(v), (False, key)) for key, v in want]
                         + [(term_text(other), (False, None)), (split, (False, None)), ('', (False, None)), ('?', (False, None)), ('2(x', (False, None))])
                if isinstance(value, tuple) and value[0] != 0:
                    # a term is its number and its letter together: the number alone, or the number with another letter, is a different term
                    near = [(value[0], ''), (value[0], 'y' if value[1] == 'x' else 'x')] if value[1] else [(value[0], 'x')]
                    tries += [(term_text(v), (False, next((key for key, w in want if w == v), None))) for v in near]
                if [(r['typed'], (r['ok'], r['key'])) for r in b['graded']] != tries:
                    fail('%s: blank %d grades its entries as %s, expected %s' % (pid, b['k'] + 1, [(r['typed'], r['ok'], r['key']) for r in b['graded']], tries))
                lines_with.add(b['step'])
                if piece[uid_at] is None:
                    # a term that only moved is copied from the line above with its sign: that is what its blank asks for
                    if st['type'] != 'group':
                        fail('%s: blank %d is on a number the page cannot follow down the chain' % (pid, b['k'] + 1))
                    n_moved += 1
                    continue
                uids[piece[uid_at]] = (b['step'], value)
            # a number or a term that sits in a blank is not printed on a later line: the page shows the student's own entry there
            for i, st in enumerate(p['steps']):
                for row in (st['work'], st['res']):
                    for q in (row['pieces'] if row else []):
                        if q.get('u') in uids and (i > uids[q['u']][0] or row is st['work']):
                            n_echo += 1
                label = st['goal'] if it['mode'] == 'quick' else (st['fade'] or st['move'])
                named = [squash(f) for f in formulas(label)]
                for u, (at, v) in uids.items():
                    shown = term_text(v) if isinstance(v, tuple) else str(v)
                    if i >= at and W['kind'] == 'expr' and any(plain(f) == shown and len(shown) > 1 for f in named):
                        fail('%s: the label of line %d ("%s") names %s, the term of a blank on line %d' % (pid, i + 1, label, shown, at + 1))
                    if i >= at and W['kind'] != 'expr' and i > 0 and any(re.fullmatch(r'-?\d+', f) and abs(int(f)) == abs(v) for f in named if not isinstance(v, tuple)) and at > 0:
                        fail('%s: the label of line %d ("%s") names %s, the number of a blank on line %d' % (pid, i + 1, label, v, at + 1))
            need = {i for i, st in enumerate(base.steps) if st['made']}
            if it['mode'] == 'quick' and lines_with != need:
                fail('%s: a Quick Check line has no blank (lines with one: %s; lines that produce something: %s)' % (pid, sorted(x + 1 for x in lines_with), sorted(x + 1 for x in need)))
            if len(base.steps) - 1 not in lines_with:
                fail('%s: the last line should be a blank' % pid)
            if it['skill'] not in skills or skills[it['skill']][2] != ln['tab']:
                fail('%s: its skill tag "%s" does not belong to this tab' % (pid, it['skill']))
            fit = skills_that_fit(W)
            if it['skill'] not in fit:
                fail('%s  %s: tagged "%s", and what it is made of fits %s' % (pid, it['src'], it['skill'], sorted(fit)))
            if it['mode'] != 'faded' and it.get('work'):
                fail('%s: a Quick Check does not show the written-out line above a result' % pid)
        if ln['faded'] and not ln['faded'][0].get('work'):
            fail('%s: the first faded example of a tab shows the written-out line above each result' % ln['faded'][0]['id'])
    print('blanks: %d blanks, each on a number or a term its line produced or moved (%d moved), with the wrong entries it recognizes; %d later places repeat a blank as the student\'s own entry'
          % (n_blank, n_moved, n_echo))

    # ---- Find the Mistake
    lines_at, right_pos, longest = [], [], 0
    for f, src in zip(dump['find'], D['find']):
        pid = f['id']
        if pid not in worked:
            continue
        W = worked[pid]
        base, key = W['base'], f['inj']['key']
        if W['kind'] not in ('expr', 'eval'):
            fail('%s: Find the Mistake takes a value to find or an expression to simplify' % pid)
            continue
        try:
            tw = ETwin(W['items'], f['inj']) if W['kind'] == 'expr' else VTwin(W['name'], W['tree'], W['vals'], W['order'], f['inj'])
        except Bad as e:
            fail('%s: the mistake cannot be made there (%s)' % (pid, e))
            continue
        bad = []
        if tw.at is None:
            fail('%s: the mistake "%s" cannot be made at place %s of this problem' % (pid, key, f['inj']['at']))
            continue
        if f['wrongLine'] != tw.at:
            fail('%s: the wrong line is line %s, expected line %s' % (pid, f['wrongLine'], tw.at + 1))
        if W['kind'] == 'expr':
            same_steps(f['chain'], tw, 'the chain with the mistake', bad)
        else:
            eval_same(f['chain'], tw, 'the chain with the mistake', bad, True)
        vals = []
        try:
            first = tex_expr(f['chain']['start']['tex'] if W['kind'] == 'expr' else f['chain']['steps'][0]['res']['tex'])
            vals = [tex_expr(st['res']['tex']) for st in f['chain']['steps']]
        except Bad as e:
            bad.append('a line of the chain with the mistake cannot be read: %s' % e)
        for b in bad:
            fail('%s: %s' % (pid, b))
        truth_sym = poly_sym(W['truth']) if W['kind'] == 'expr' else sympy.Integer(W['truth'])
        if vals:
            for i, v in enumerate(vals):
                above = vals[i - 1] if i else first
                if i < tw.at and not same_expr(v, truth_sym) and not (W['kind'] == 'eval' and i == 0):
                    fail('%s: line %d comes before the mistake and should be true' % (pid, i + 1))
                if i == tw.at and i > 0 and same_expr(v, above):
                    fail('%s: the wrong line has the same value as the line above it, so it is not wrong' % pid)
                if i > tw.at and not same_expr(v, vals[tw.at]):
                    fail('%s: line %d does not follow from the wrong line' % (pid, i + 1))
            if same_expr(vals[-1], truth_sym):
                fail('%s: the mistake leads back to the right answer' % pid)
        if W['kind'] == 'eval' and tw.at == 0:
            fail('%s: the wrong line is the substitution, which has no line above it to follow from; put the mistake on a later line' % pid)
        choices = src['choices']
        if len(choices) != 4 or len(set(choices)) != 4 or choices.count(key) != 1:
            fail('%s: four different choices are needed, the right one among them once' % pid)
        like_left = False
        if W['kind'] == 'expr':
            monos = [q[2][1] for q in tw.steps[tw.at]['line'] if q[2] is not None]
            like_left = len(set(monos)) != len(monos)
        for c in choices:
            if c not in C.MISTAKES or c in ('unclassified', 'opposite'):
                fail('%s: the choice "%s" is not a named mistake of this sheet' % (pid, c))
                continue
            if c == key:
                continue
            try:                                      # another choice must not explain the wrong line as well
                other = (ETwin(W['items'], {'key': c, 'step': tw.at}) if W['kind'] == 'expr'
                         else VTwin(W['name'], W['tree'], W['vals'], W['order'], {'key': c, 'step': tw.at}))
                if other.at == tw.at and other.steps[tw.at]['line'] == tw.steps[tw.at]['line']:
                    fail('%s: the choice "%s" would produce the same wrong line, so two choices are right' % (pid, c))
            except Bad:
                pass
            if W['kind'] == 'expr':
                close = find_close(c, W, tw, tw.at, like_left)
            else:
                close = VS.too_close(c, base.tree, base.tw, tw.tw) if c in VS.VALUE_KEYS and tw.at > 0 else None
            if close:
                fail('%s: the choice "%s" could also be said of the wrong line: %s' % (pid, c, close))
        lines_at.append(tw.at)
        right_pos.append(choices.index(key) if key in choices else -1)
        lens = sorted((len(C.MISTAKES[c][1]) for c in choices if c in C.MISTAKES), reverse=True)
        if key in C.MISTAKES and len(C.MISTAKES[key][1]) == lens[0]:
            longest += 1
        if src['skill'] not in skills:
            fail('%s: no skill named "%s"' % (pid, src['skill']))
        elif src['skill'] not in skills_that_fit(W):
            fail('%s  %s: tagged "%s", and what it is made of fits %s' % (pid, src['src'], src['skill'], sorted(skills_that_fit(W))))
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
    fresh_mistakes = set()
    for name, items in sorted(dump['samples'].items()):
        skill = C.PATTERN_SKILL.get(name[:2])
        if skill not in skills:
            fail('pattern %s: no skill for its first two letters' % name)
            continue
        info = dump['runs'][name]
        most = PATTERN_MOST.get(name, MOST)
        if info['limit'] > most:
            fail('pattern %s lets numbers up to %s into a new problem (%d at most, so that the arithmetic stays small)' % (name, info['limit'], most))
        shapes = info['shapes']
        ok_shape = (lambda s, shapes=shapes: re.search(shapes['re'], s) is not None) if isinstance(shapes, dict) else (lambda s, shapes=shapes: s in shapes)

        def answer_rules(W, src):
            base, kind = W['base'], W['kind']
            if kind == 'expr':
                if not W['truth'] and not info['zero']:
                    fail('fresh %s  %s: the answer is 0' % (name, src))
                spread = [q[2][1] for q in (base.steps[-1]['line'] if base.steps[-1]['type'] != 'combine' else (base.steps[-2]['line'] if len(base.steps) > 1 else base.start)) if q[2] is not None]
                if base.steps[-1]['type'] == 'combine' and set(spread) != set(W['truth']):
                    fail('fresh %s  %s: a kind of term disappears from the answer' % (name, src))
            elif W['truth'] == 0 and not info['zero']:
                fail('fresh %s  %s: the answer is 0' % (name, src))
            if kind != 'expr' and Fr(W['truth']).denominator != 1:
                fail('fresh %s  %s: the value %s is not a whole number' % (name, src, W['truth']))
        for p in items:
            n_fresh += 1
            bad, W = check_problem(name, p, 'runs' in p)
            for b in bad[:3]:
                fail('fresh %s  %s: %s' % (name, p['src'], b))
            if not W:
                continue
            base = W['base']
            fresh_mistakes.update(x['key'] for x in p['mistakes'])
            if not p['accept'] or not ok_shape(base.shape()):
                fail('fresh %s  %s: its moves (%s) are not ones the pattern allows' % (name, p['src'], base.shape()))
            answer_rules(W, p['src'])
            big = [x for st in p['steps'] for row in (st['work'], st['res']) if row for x in tex_ints(row['tex']) if x > most] + [x for x in tex_ints(p['stem']) if x > most]
            if big:
                fail('fresh %s  %s: the number %s is larger than the pattern allows (%s)' % (name, p['src'], big[0], most))
            fit = skills_that_fit(W)
            if skill not in fit:
                fail('fresh %s  %s: the pattern is tagged "%s", and what the problem is made of fits %s' % (name, p['src'], skill, sorted(fit)))
        seen = set()
        for src, stem, value, types in info['lines']:
            n_ans += 1
            seen.add(src)
            try:
                W = work_out(src)
            except Bad as e:
                fail('fresh %s  %s: %s' % (name, src, e))
                continue
            base = W['base']
            if val_of(W, value) != W['truth']:
                fail('fresh %s  %s: the page gives %s, the answer is %s' % (name, src, value, W['truth']))
            if types != '>'.join(s['type'] for s in base.steps) or not ok_shape(base.shape()):
                fail('fresh %s  %s: its moves (%s) are not the ones expected (%s), or not ones the pattern allows' % (name, src, types, base.shape()))
            if squash(stem) != squash(stem_of(W)):
                fail('fresh %s  %s: printed as "%s"' % (name, src, stem))
            answer_rules(W, src)
            if skill not in skills_that_fit(W):
                fail('fresh %s  %s: the pattern is tagged "%s", and what the problem is made of fits %s' % (name, src, skill, sorted(skills_that_fit(W))))
            if any(x > most for x in tex_ints(stem)) or (W['kind'] != 'expr' and abs(W['truth']) > most) or (W['kind'] == 'expr' and any(abs(c) > most for c in W['truth'].values())):
                fail('fresh %s  %s: a number of the problem or its answer is larger than the pattern allows (%s)' % (name, src, most))
        need = 8 if quick else 15
        if len(seen) < need:
            fail('pattern %s makes only %d different problems in %d tries (at least %d expected)' % (name, len(seen), len(info['lines']), need))
    print('fresh problems: %d patterns; %d problems checked in full and %d more answers worked out here' % (len(dump['samples']), n_fresh, n_ans))

    # ---- typed answers and the reader of the short text form
    for (text, want), got in zip(TYPED_READS, dump['typed']['reads']):
        got = None if got is None else (got['poly'], got['terms'])
        if got != want:
            fail('the typed entry %r is read as %s, expected %s' % (text, got, want))
        if read_typed(text) != want:
            fail('this checker reads the typed entry %r as %s, and the table says %s' % (text, read_typed(text), want))
    for (src, text, want), got in zip(TYPED_GRADES, dump['typed']['grades']):
        got = got if got == 'unreadable' else tuple(got)
        if got != want:
            fail('%s: the typed entry %r is graded %s, expected %s' % (src, text, got, want))
        try:                                          # the same case through this checker's own grading, so the two tables cannot drift apart
            W = work_out(src)
            W['mist'] = mist_of(W)
            mine = expected_grade(W, text)
            if mine is not None and mine != want:
                fail('%s: this checker grades %r as %s, and the table says %s' % (src, text, mine, want))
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
    if len(dump['typed'].get('full', [])) != len(GOOD_TEXTS):
        fail('the page\'s model did not work out the %d forms of the short text' % len(GOOD_TEXTS))
    for text, p in zip(GOOD_TEXTS, dump['typed'].get('full', [])):
        if 'error' in p:
            fail('the form %r: the page\'s model stopped (%s)' % (text, p['error']))
            continue
        bad, _ = check_problem('form', p, True)
        for b_ in bad[:3]:
            fail('the form %r: %s' % (text, b_))
    print('typed answers: %d entries read and %d graded as written out by hand; %d texts refused and %d read by both readers, each worked out in full by both models'
          % (len(TYPED_READS), len(TYPED_GRADES), len(BAD_TEXTS), len(GOOD_TEXTS)))

    # ---- the three opening questions
    if len(D['prereq']) != 3:
        fail('the opening check should have 3 questions')
    for q, src in zip(D['prereq'], C.PREREQ):
        if q['kind'] != 'value' or q['src'] != src['src'] or q['prompt'] != 'Find the value.':
            fail('%s: an opening question is a problem of arithmetic with the prompt "Find the value."' % q['id'])
        if q['id'] not in worked:
            continue
        if q['skill'] not in skills or skills[q['skill']][2] is not None:
            fail('%s: an opening question carries a skill of an earlier sheet' % q['id'])
        elif q['skill'] not in skills_that_fit(worked[q['id']]):
            fail('%s  %s: tagged "%s", and what it is made of fits %s' % (q['id'], q['src'], q['skill'], sorted(skills_that_fit(worked[q['id']]))))
    print('opening check: 3 questions of arithmetic, each worked out by the second model of the signed-number sheet')

    # ---- tags, counts, repeats
    used_skills, used_mistakes = set(), set(fresh_mistakes)
    for q in D['prereq']:
        used_skills.add(q['skill'])
    for pid, p in P.items():
        used_mistakes.update(x['key'] for x in p['mistakes'])
        if 'skill' in p:
            used_skills.add(p['skill'])
            if p['skill'] not in skills:
                fail('%s: no skill named "%s"' % (pid, p['skill']))
    for g in dump['grades']:
        used_mistakes.update(r['key'] for r in g['results'] if r.get('key'))
    for b in dump['blanks']:
        used_mistakes.update(w['key'] for w in b['wrong'])
    all_keys = EXPR_KEYS + SUB_KEYS + PART_KEYS + VS.VALUE_KEYS + GRADE_KEYS
    for key in sorted(set(C.MISTAKES) - used_mistakes - {'unclassified'}):
        fail('the mistake "%s" is in the tag table, and no question on the sheet can produce it' % key)
    for key in sorted(set(skills) - used_skills):
        fail('the skill "%s" is in the tag table, and no question carries it' % key)
    for key in all_keys:
        if key not in C.MISTAKES:
            fail('the page can report the mistake "%s", which is not in the tag table' % key)
    for key in sorted(set(C.MISTAKES) - set(all_keys)):
        fail('the tag table names the mistake "%s", which the page never reports' % key)
    ids = [v[0] for v in skills.values()]
    if len(set(ids)) != len(ids):
        fail('two skills share an id')
    mids = [v[0] for v in C.MISTAKES.values()]
    if len(set(mids)) != len(mids):
        fail('two mistakes share an id (%s)' % sorted(m for m in set(mids) if mids.count(m) > 1))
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
            if C.PATTERN_SKILL.get(q['pat'][:2]) != q['skill']:
                fail('%s: its pattern (%s) practices "%s", and the problem is tagged "%s"' % (q['id'], q['pat'], C.PATTERN_SKILL.get(q['pat'][:2]), q['skill']))
            if q['id'] in worked:
                fit = skills_that_fit(worked[q['id']])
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
        if q['id'] in worked and q['skill'] not in skills_that_fit(worked[q['id']]):
            fail('%s  %s: tagged "%s", and what it is made of fits %s' % (q['id'], q['src'], q['skill'], sorted(skills_that_fit(worked[q['id']]))))
    if D['sheet']['exitBar'] != 9 or D['sheet']['exitMode'] != 'one':
        fail('the Exit Ticket bar should be 9 of 10, and each answer one typed entry')
    if len(D['find']) != 5:
        fail('Find the Mistake has %d items, 5 expected' % len(D['find']))
    for ln in D['learn']:
        if len(ln['faded']) != 2 or len(ln['quick']) != 8:
            fail('tab %s has %d faded examples and %d Quick Check questions (2 and 8 expected)' % (ln['tab'], len(ln['faded']), len(ln['quick'])))
        if not ln['worked']:
            fail('tab %s has no worked example' % ln['tab'])
    for w, q in zip(C.WORD['items'], D['word']['items']):
        if q['id'] in worked and w['skill'] not in skills_that_fit(worked[q['id']]):
            fail('%s  %s: tagged "%s", and what it is made of fits %s' % (q['id'], w['src'], w['skill'], sorted(skills_that_fit(worked[q['id']]))))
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
        for mid, (label, what, gap) in sorted(getattr(C, 'NEW_MISTAKE_TEXT', {}).items()):
            if gap and '"%s"' % gap not in raw_map:
                fail('NEW_MISTAKE_TEXT: "%s" points to the skill "%s", which is not in the skill map' % (mid, gap))
        print('shared lists: every skill id is in the skill map; every mistake id is in the mistake list or proposed in NEW_MISTAKES (%d)' % len(new))

    # ---- word problems, lesson formulas, Why It Matters
    check_word(C, D, P, worked)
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
                    if same_expr(tex_expr(a), tex_expr(b)):
                        fail('the formula $%s$ is listed as false, and it is true' % f)
                continue
            if '=' in f:
                try:
                    parts = [tex_expr(x) for x in f.split('=')]
                except Bad as e:
                    fail('the formula $%s$ cannot be read: %s' % (f, e))
                    continue
                if any(not same_expr(parts[0], x) for x in parts[1:]) or any(x.free_symbols for x in parts):
                    fail('the formula $%s$ has an equals sign; it is not a true statement about numbers and is not listed in FORMULAS' % f)
    for k in listed:
        if '$%s$' % k not in joined:
            fail('FORMULAS lists $%s$, which is not in the text' % k)
    confirmed = set()

    def there(f, what):
        if '$%s$' % f not in joined and '$%s = ' % f not in joined and ' = %s$' % f not in joined:
            fail('%s: $%s$ is not in the text; the sentence changed and has to be checked again' % (what, f))
        confirmed.add(squash(f))
    for left, right, equal in C.IDENTITIES:
        there(left, 'IDENTITIES')
        there(right, 'IDENTITIES')
        try:
            if same_expr(tex_expr(left), tex_expr(right)) != bool(equal):
                fail('IDENTITIES: $%s$ and $%s$ are %s, and the list says they are %s' % (left, right, 'not equal' if equal else 'equal', 'equal' if equal else 'not equal'))
        except Bad as e:
            fail('IDENTITIES: cannot read $%s$ or $%s$: %s' % (left, right, e))
    for f, env, value in C.VALUES:
        there(f, 'VALUES')
        try:
            if tex_expr(f).subs({sym(l): v for l, v in env.items()}) != value:
                fail('VALUES: $%s$ at %s is %s, and the list says %s' % (f, env, tex_expr(f).subs({sym(l): v for l, v in env.items()}), value))
        except Bad as e:
            fail('VALUES: cannot read $%s$: %s' % (f, e))
        if '$%s$' % value not in joined:
            fail('VALUES: the value $%s$ is not in the text' % value)
    for f, terms in C.TERMS:
        there(f, 'TERMS')
        try:
            parts = [tex_expr(x) for x in terms]
            if not same_expr(sum(parts, sympy.Integer(0)), tex_expr(f)) or any(len(sympy.Add.make_args(x)) != 1 for x in parts) or len(parts) != len(sympy.Add.make_args(tex_expr(f))):
                fail('TERMS: the terms of $%s$ are not %s' % (f, terms))
        except Bad as e:
            fail('TERMS: cannot read $%s$ or one of its terms: %s' % (f, e))
        for x in terms:
            there(x, 'TERMS')
    for a, b, like in C.LIKE:
        there(a, 'LIKE')
        there(b, 'LIKE')
        try:
            ka, kb = list(sym_poly(tex_expr(a))), list(sym_poly(tex_expr(b)))
            if len(ka) != 1 or len(kb) != 1 or (ka == kb) != bool(like):
                fail('LIKE: $%s$ and $%s$ are %slike terms, and the list says the other' % (a, b, '' if ka == kb else 'not '))
        except Bad as e:
            fail('LIKE: cannot read $%s$ or $%s$: %s' % (a, b, e))
    for f in C.NAMED:
        there(f, 'NAMED')
    lesson = [[ln[k] for k in ('intro', 'steps', 'note', 'mistakes')] for ln in C.LEARN] + [C.SEE[k] for k in ('intro', 'howto', 'try', 'idea')] + [C.WHY['paras'], C.WHY['after']] + [v[1:] for v in C.MISTAKES.values()]
    loose = []

    def gather(x):
        if isinstance(x, str):
            loose.extend(f for f in formulas(x) if not re.match(r'^(-?\d+|[A-Za-z])$', f) and f not in listed and '=' not in f)
        else:
            for y in x:
                gather(y)
    gather(lesson)
    said = []

    def strings(x):
        if isinstance(x, str):
            said.append(x)
        else:
            for y in (x.values() if isinstance(x, dict) else x):
                strings(y)
    strings(lesson)
    strings([[w[k] for k in ('story', 'let', 'setup', 'answer') if k in w] for w in C.WORD['items']])
    n_said = check_said(said)
    for f in sorted(set(loose)):
        if squash(f) not in confirmed:
            fail('the lesson formula $%s$ is in no line of IDENTITIES, VALUES, TERMS, LIKE or NAMED, so nothing confirms what the text says about it' % f)
    why = P['why']
    if 'why' in worked:
        if '$%s$' % why['answerTex'] not in C.WHY['after']:
            fail('Why It Matters: the closing lines should name the simplified expression, $%s$' % why['answerTex'])
        if squash('$%s$' % why['stem']) not in squash(' '.join(C.WHY['paras']) + C.WHY['after']) and squash(why['stem']) not in squash(' '.join(C.WHY['paras'])):
            fail('Why It Matters: the text should show the expression $%s$' % why['stem'])
    for st in why['steps']:
        key = C.WHY['marks'].get(st['type'])
        if key not in skills or skills[key][2] is None:
            fail('Why It Matters: the move "%s" is not marked with a skill that has a tab' % st['type'])
        elif skills[key][0] not in WHY_MARKS.get(st['type'], ()):
            fail('Why It Matters: the move "%s" is marked with the skill "%s", which does not teach that move' % (st['type'], skills[key][0]))
    print('lesson text: %d formulas read; %d identities, %d values, %d lists of terms and %d pairs of like terms confirmed and found in the text; '
          '%d sentences that say one formula is another, or name like terms or the terms of an expression, are true; Why It Matters names its result'
          % (n_form, len(C.IDENTITIES), len(C.VALUES), len(C.TERMS), len(C.LIKE), n_said))
    n_sent, n_rules = VS.check_sign_rules(C, text)
    print('sign rules: %d sentences say how a sign comes out; each is in SIGN_RULES (%d lines) and was tried on many numbers' % (n_sent, n_rules))

    # ---- See It
    if dump['figure']:
        check_figure(C, dump['figure'])
    else:
        fail('the sheet has no See It figure to check')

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
    for p in everything:
        for k in ('prompt', 'startLabel', 'stemHtml'):
            if p.get(k):
                templ.add('MODEL  ' + re.sub(r'\$[^$]+\$', '$M$', p[k]))
    for k, v in sorted(dump['txt'].items()):
        templ.add('MODEL  %s: %s' % (k, v))
    if dump['figure']:
        for k, v in sorted(dump['figure']['labels'].items()):
            templ.add('FIGURE  label %s: %s' % (k, v if isinstance(v, str) else ', '.join(sorted(v.values()))))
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
        for msg in V.FAILS[:80]:
            print('  - ' + msg)
        raise SystemExit(1)
    print('\nALL CHECKS PASSED')


def mist_of(W):
    """The answers named mistakes produce, for a problem worked out here without the page."""
    kind, base, truth = W['kind'], W['base'], W['truth']
    out = []

    def add(key, at, value):
        if value != truth and all(o[2] != value for o in out):
            out.append((key, at, value))
    if kind == 'expr':
        for key, at, r in expr_runs(W['items'], base):
            if key != 'unlike':
                add(key, at, r.value)
        for i, v in enumerate(unlike_variants(base.final)):
            add('unlike', i, poly_of(v))
        if truth:
            add('opposite', 0, {k: -c for k, c in truth.items()})
        return out
    if kind == 'part':
        for key in PART_KEYS:
            n = base.sites.get(key, 0)
            for at in list(range(n)) + (['all'] if n > 1 else []):
                r = PTwin(W['items'], W['want'], W['what'], {'key': key, 'at': at})
                if r.at is not None:
                    add(key, at, r.value)
    elif kind == 'eval':
        for key, at, r in eval_runs(W['name'], W['tree'], W['vals'], W['order'], base):
            add(key, at, r.value)
    else:
        return VS.mistake_answers(W['tree'], base)
    if truth != 0:
        add('opposite', 0, -truth)
    return out

