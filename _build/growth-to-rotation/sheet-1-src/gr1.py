"""Numbers for Growth to Rotation 1.

Every computed number on the sheet is printed by one of these helpers, from a Python expression:
    D('(1 + 1/4)**4', 4)   -> '2.4414'        rounded to 4 decimals (half up), with {,} separators from 10,000 on (for math)
    T('1000*exp(0.3)', 2)  -> '1349.86'       the same with plain commas (for text outside a formula)
    X('1.25**4')           -> '2.44140625'    exact; fails if the value is not a terminating decimal
Decimals in an expression are read as exact fractions (1.2 is 6/5), so nothing is lost to binary rounding.
Names allowed in an expression: e, ln, exp, sqrt.

How a value is found: the expression is first evaluated with exact fractions. That works when it uses only
+ - * / and whole-number powers of a moderate size, and then rounding is exact. Otherwise (e, ln, exp, sqrt, a
fractional power, or a very large power such as (1 + 1/n)**n for n in the millions) it is evaluated with
80 significant digits.
"""
import ast, re
from decimal import Decimal, ROUND_HALF_UP, getcontext
from fractions import Fraction
import mpmath

getcontext().prec = 120
MP = mpmath.mp.clone(); MP.dps = 80
BIG_POWER = 3000          # a larger whole-number exponent is not multiplied out exactly
_cache = {}

class NotExact(Exception):
    pass

def _frac(node, src):
    if isinstance(node, ast.Expression): return _frac(node.body, src)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return Fraction(ast.get_source_segment(src, node))
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        v = _frac(node.operand, src); return -v if isinstance(node.op, ast.USub) else v
    if isinstance(node, ast.BinOp):
        a = _frac(node.left, src); b = _frac(node.right, src)
        if isinstance(node.op, ast.Add): return a + b
        if isinstance(node.op, ast.Sub): return a - b
        if isinstance(node.op, ast.Mult): return a * b
        if isinstance(node.op, ast.Div): return a / b
        if isinstance(node.op, ast.Pow):
            if b.denominator != 1 or abs(b) > BIG_POWER: raise NotExact(src)
            return a ** int(b)
    raise NotExact(src)

def _mp(node, src):
    if isinstance(node, ast.Expression): return _mp(node.body, src)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return MP.mpf(ast.get_source_segment(src, node))
    if isinstance(node, ast.Name) and node.id == 'e': return MP.e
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
        f = {'ln': MP.log, 'exp': MP.exp, 'sqrt': MP.sqrt}.get(node.func.id)
        if f: return f(_mp(node.args[0], src))
    raise ValueError('not allowed in an expression: ' + src)

def val(expr):
    """('frac', Fraction) when the expression can be evaluated exactly, else ('mp', value with 80 digits)."""
    if expr not in _cache:
        tree = ast.parse(expr.strip(), mode='eval')
        try:
            _cache[expr] = ('frac', _frac(tree, expr.strip()))
        except NotExact:
            _cache[expr] = ('mp', _mp(tree, expr.strip()))
    return _cache[expr]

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
    return format(x.quantize(q, rounding=ROUND_HALF_UP), 'f')

def D(expr, d=0):
    return _sep(fixed(expr, d), '{,}')

def T(expr, d=0):
    return _sep(fixed(expr, d), ',')

def exact(expr):
    kind, v = val(expr)
    assert kind == 'frac', ('not an exact fraction', expr)
    q = v.denominator
    while q % 2 == 0: q //= 2
    while q % 5 == 0: q //= 5
    assert q == 1, ('not a terminating decimal', expr)
    s = format((Decimal(v.numerator) / Decimal(v.denominator)).normalize(), 'f')
    return s

def X(expr):
    return _sep(exact(expr), '{,}')

def XT(expr):
    return _sep(exact(expr), ',')

def num(expr):
    """A float, for figures and for the answers the page compares against."""
    return float(dec(expr))
