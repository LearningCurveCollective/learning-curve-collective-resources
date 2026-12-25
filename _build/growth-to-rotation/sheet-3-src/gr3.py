"""Numbers for Growth to Rotation 3.

Every computed number on the sheet is printed by one of these helpers, from a Python expression:
    D('sqrt(13)', 3)          -> '3.606'       rounded to 3 decimals (half up), with {,} separators from 10,000 on (for math)
    T('sqrt(13)', 3)          -> '3.606'       the same with plain commas (for text outside a formula)
    X('re((2+i)**3)')         -> '2'           exact; fails if the value is not a terminating decimal
    C('(2+3*i)*(1+i)')        -> '-1 + 5i'     an exact complex number in the form a + bi
Decimals in an expression are read as exact fractions (1.2 is 6/5), so nothing is lost to binary rounding.
Names allowed in an expression: i (the imaginary unit), e, pi, and the functions
    re, im, conj, abs2 (the square of the modulus)             exact
    sqrt, mod (the modulus)                                   exact when the number under the root is a perfect square
    cosd, sind (degrees), cos, sin, tan, atan (radians), ln, exp (also of a complex number), fact (factorial),
    deg (the angle in degrees, from 0 up to 360), arg (the angle in radians, above -pi and at most pi)

How a value is found: the expression is first evaluated with exact fractions (complex numbers as pairs of fractions).
That works when it uses only + - * /, whole-number powers and the exact functions. Otherwise it is evaluated with
80 significant digits.
"""
import ast, math, re
from decimal import Decimal, ROUND_HALF_UP, getcontext
from fractions import Fraction
import mpmath

getcontext().prec = 120
MP = mpmath.mp.clone(); MP.dps = 80
BIG_POWER = 3000          # a larger whole-number exponent is not multiplied out exactly
_cache = {}

class NotExact(Exception):
    pass

class Q:
    """An exact complex number: a pair of fractions."""
    __slots__ = ('re', 'im')
    def __init__(self, re_, im_=0): self.re, self.im = Fraction(re_), Fraction(im_)
def _q(v): return v if isinstance(v, Q) else Q(v)
def _simp(z): return z.re if isinstance(z, Q) and z.im == 0 else z
def _add(a, b): a, b = _q(a), _q(b); return _simp(Q(a.re + b.re, a.im + b.im))
def _sub(a, b): a, b = _q(a), _q(b); return _simp(Q(a.re - b.re, a.im - b.im))
def _mul(a, b): a, b = _q(a), _q(b); return _simp(Q(a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re))
def _div(a, b):
    a, b = _q(a), _q(b); n = b.re * b.re + b.im * b.im
    return _simp(Q((a.re * b.re + a.im * b.im) / n, (a.im * b.re - a.re * b.im) / n))
def _pow(a, n):
    out = Fraction(1)
    base = a if n >= 0 else _div(1, a)
    for _ in range(abs(n)): out = _mul(out, base)
    return out

def _frac(node, src):
    if isinstance(node, ast.Expression): return _frac(node.body, src)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return Fraction(ast.get_source_segment(src, node))
    if isinstance(node, ast.Name) and node.id == 'i': return Q(0, 1)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _frac(node.operand, src); return _sub(0, v) if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp):
        a = _frac(node.left, src); b = _frac(node.right, src)
        if isinstance(node.op, ast.Add): return _add(a, b)
        if isinstance(node.op, ast.Sub): return _sub(a, b)
        if isinstance(node.op, ast.Mult): return _mul(a, b)
        if isinstance(node.op, ast.Div): return _div(a, b)
        if isinstance(node.op, ast.Pow):
            if isinstance(b, Q) or b.denominator != 1 or abs(b) > BIG_POWER: raise NotExact(src)
            return _pow(a, int(b))
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords:
        f = node.func.id
        if f in ('re', 'im', 'conj', 'abs2'):
            z = _q(_frac(node.args[0], src))
            return {'re': z.re, 'im': z.im, 'conj': _simp(Q(z.re, -z.im)), 'abs2': z.re * z.re + z.im * z.im}[f]
        if f in ('sqrt', 'mod'):                    # exact when the number under the root is the square of a fraction
            z = _frac(node.args[0], src)
            if f == 'sqrt' and isinstance(z, Q): raise NotExact(src)
            v = z if f == 'sqrt' else _q(z).re ** 2 + _q(z).im ** 2
            if v >= 0:
                rn, rd = math.isqrt(v.numerator), math.isqrt(v.denominator)
                if rn * rn == v.numerator and rd * rd == v.denominator: return Fraction(rn, rd)
    raise NotExact(src)

def _mp(node, src):
    if isinstance(node, ast.Expression): return _mp(node.body, src)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return MP.mpf(ast.get_source_segment(src, node))
    if isinstance(node, ast.Name) and node.id == 'e': return MP.e
    if isinstance(node, ast.Name) and node.id == 'pi': return MP.pi
    if isinstance(node, ast.Name) and node.id == 'i': return MP.mpc(0, 1)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _mp(node.operand, src); return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp):
        a = _mp(node.left, src); b = _mp(node.right, src)
        if isinstance(node.op, ast.Add): return a + b
        if isinstance(node.op, ast.Sub): return a - b
        if isinstance(node.op, ast.Mult): return a * b
        if isinstance(node.op, ast.Div): return a / b
        if isinstance(node.op, ast.Pow): return MP.power(a, b)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords:
        deg = MP.pi / 180
        def angle(z):
            a = MP.arg(z) / deg
            return a + 360 if a < 0 else a
        f = {'ln': MP.log, 'exp': MP.exp, 'sqrt': MP.sqrt, 'cos': MP.cos, 'sin': MP.sin, 'tan': MP.tan, 'atan': MP.atan, 'arg': MP.arg, 'fact': MP.factorial,
             'cosd': lambda x: MP.cos(x * deg), 'sind': lambda x: MP.sin(x * deg),
             're': MP.re, 'im': MP.im, 'conj': MP.conj, 'mod': lambda z: abs(z), 'abs2': lambda z: abs(z) ** 2, 'deg': angle}.get(node.func.id)
        if f: return f(_mp(node.args[0], src))
    raise ValueError('not allowed in an expression: ' + src)

def cval(expr):
    """('frac', Fraction or Q) when the expression can be evaluated exactly, else ('mp', value with 80 digits)."""
    if expr not in _cache:
        tree = ast.parse(expr.strip(), mode='eval')
        try:
            _cache[expr] = ('frac', _frac(tree, expr.strip()))
        except NotExact:
            _cache[expr] = ('mp', _mp(tree, expr.strip()))
    return _cache[expr]

def val(expr):
    """The same for an expression whose value is a real number."""
    kind, v = cval(expr)
    if kind == 'frac':
        assert not isinstance(v, Q), ('not a real number', expr)
        return kind, v
    if isinstance(v, MP.mpc):
        assert abs(MP.im(v)) <= MP.mpf(10) ** -60 * max(1, abs(v)), ('not a real number', expr)
        v = MP.re(v)
    return kind, v

def dec(expr):
    """The value as a Decimal: exact division for a fraction, 70 digits otherwise."""
    kind, v = val(expr)
    if kind == 'frac':
        return Decimal(v.numerator) / Decimal(v.denominator)
    return Decimal(MP.nstr(v, 70, strip_zeros=False, min_fixed=-10**6, max_fixed=10**6))

def _sep(s, sep):
    """Thousands separators in the whole part, from five digits on."""
    neg = s.startswith('-')
    if neg: s = s[1:]
    whole, dot, frac = s.partition('.')
    if len(whole) >= 5:
        whole = re.sub(r'\B(?=(\d{3})+(?!\d))', lambda m: sep, whole)
    return ('-' if neg else '') + whole + dot + frac

def fixed(expr, d):
    kind, v = val(expr)
    if kind == 'frac':                      # exact rounding, half up (away from zero)
        scaled = abs(v) * 10 ** d
        n = (2 * scaled.numerator + scaled.denominator) // (2 * scaled.denominator)
        s = str(n).rjust(d + 1, '0')
        out = (s[:-d] + '.' + s[-d:]) if d else s
        return ('-' if v < 0 and n else '') + out
    q = Decimal(1).scaleb(-d)
    x = dec(expr)
    # a value this close to a rounding boundary would need more digits than were computed
    assert abs((x / q) % 1 - Decimal('0.5')) > Decimal('1e-40'), ('too close to a rounding boundary', expr, d)
    out = format(x.quantize(q, rounding=ROUND_HALF_UP), 'f')
    return out[1:] if out.startswith('-') and float(out) == 0 else out

def D(expr, d=0):
    return _sep(fixed(expr, d), '{,}')

def T(expr, d=0):
    return _sep(fixed(expr, d), ',')

def _exact_frac(v, what):
    q = v.denominator
    while q % 2 == 0: q //= 2
    while q % 5 == 0: q //= 5
    assert q == 1, ('not a terminating decimal', what)
    return format((Decimal(v.numerator) / Decimal(v.denominator)).normalize(), 'f')

def exact(expr):
    kind, v = val(expr)
    assert kind == 'frac', ('not an exact fraction', expr)
    return _exact_frac(v, expr)

def X(expr):
    return _sep(exact(expr), '{,}')

def XT(expr):
    return _sep(exact(expr), ',')

def C(expr):
    """An exact complex number in the form a + bi, for use inside a formula: '3 - 2i', '-i', '4i', '7', '0'."""
    kind, v = cval(expr)
    assert kind == 'frac', ('not an exact number', expr)
    z = _q(v)
    a = _sep(_exact_frac(z.re, expr), '{,}')
    if z.im == 0: return a
    b = _sep(_exact_frac(abs(z.im), expr), '{,}')
    bi = ('' if b == '1' else b) + 'i'
    if z.re == 0: return ('-' if z.im < 0 else '') + bi
    return '%s %s %s' % (a, '-' if z.im < 0 else '+', bi)

def num(expr):
    """A float, for figures and for the answers the page compares against."""
    return float(dec(expr))
