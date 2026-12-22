#!/usr/bin/env python3
"""Generated parts of Growth to Rotation 1.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the templates (start, tab1 to tab5, summary, practice: NAME.tpl.html, and fc_data.tpl.txt) and writes
  NAME.html and fc_data.txt, the parts that assemble.py reads. content_data.py passes its text through fill() too.
  It fills in
    [[D:expr:d]]     the value of a Python expression, rounded half up to d decimals, for use inside a formula
                     (separators from five digits on are written {,}):   [[D:(1+1/4)**4:4]]  ->  2.4414
    [[T:expr:d]]     the same for text outside a formula (plain commas):   [[T:1000*exp(0.3):2]]  ->  1,349.86
    [[X:expr]]       the exact value; the build stops if it is not a terminating decimal:   [[X:1.25**4]]  ->  2.44140625
    [[XT:expr]]      the exact value with plain commas, for text outside a formula
    [[A:expr]]       the value to 12 significant digits, for the data-ans attribute of a question box
    [[$]]            a dollar sign that MathJax leaves alone
    [[FIG:name]]     one of the ten summary figures (220 x 150), drawn below
  Names allowed in an expression: e, ln, exp, sqrt. Decimals are read as exact fractions (gr1.py).
  So the computed numbers on the sheet are never typed by hand.
  Edit text in the templates and a figure here, then run assemble.py and verify.py."""
import math, os, re
import gr1
from gr1 import D, T, X, XT, num

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = ['start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5', 'summary', 'practice']
DOLLAR = '<span class="tex2jax_ignore">&#36;</span>'

G, GL, GO, GP, CO, TX, LG, BR, GREY = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#BC6C26', '#4A4A4A', '#C9C1B2', '#8B5E3C', '#9A9A9A'
MIN, TIMES, APPROX, GT, LT = '&#8722;', '&#215;', '&#8776;', '&gt;', '&lt;'

def r(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')

def up(s):
    """A raised part of a figure label (an exponent)."""
    return ('sup', str(s))

def label(parts, size):
    if isinstance(parts, str):
        return parts
    out, shift = '', False
    for p in parts:
        if isinstance(p, tuple):
            out += '<tspan dy="-%s" font-size="%s">%s</tspan>' % (r(size * 0.38), r(size * 0.78), p[1]); shift = True
        else:
            out += ('<tspan dy="%s">%s</tspan>' % (r(size * 0.38), p)) if shift else p; shift = False
    return out

class Fig:
    """A small graph: data coordinates mapped into a box of the 220 x 150 picture."""
    def __init__(self, xr, yr, box=(28, 12, 210, 124)):
        self.x0, self.x1 = xr; self.y0, self.y1 = yr
        self.bx0, self.by0, self.bx1, self.by1 = box
        self.out = []
    def X(self, x): return self.bx0 + (x - self.x0) / (self.x1 - self.x0) * (self.bx1 - self.bx0)
    def Y(self, y): return self.by1 - (y - self.y0) / (self.y1 - self.y0) * (self.by1 - self.by0)
    def pline(self, xa, ya, xb, yb, stroke=TX, w=1, dash=None):
        self.out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s stroke-linecap="round"/>'
                        % (r(xa), r(ya), r(xb), r(yb), stroke, r(w), ' stroke-dasharray="%s"' % dash if dash else ''))
    def line(self, xa, ya, xb, yb, **kw):
        self.pline(self.X(xa), self.Y(ya), self.X(xb), self.Y(yb), **kw)
    def axes(self, xaxis=None, yaxis=None):
        ya = self.y0 if xaxis is None else xaxis
        xa = self.x0 if yaxis is None else yaxis
        self.pline(self.bx0, self.Y(ya), self.bx1 + 4, self.Y(ya), stroke=GREY)
        self.pline(self.X(xa), self.by1, self.X(xa), self.by0 - 4, stroke=GREY)
    def curve(self, f, a, b, stroke=G, w=2, n=48, dash=None):
        pts = []
        for i in range(n + 1):
            x = a + (b - a) * i / n
            pts.append('%s,%s' % (r(self.X(x)), r(self.Y(f(x)))))
        self.out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s"%s stroke-linejoin="round" stroke-linecap="round"/>'
                        % (' '.join(pts), stroke, r(w), ' stroke-dasharray="%s"' % dash if dash else ''))
    def path(self, pts, stroke=CO, w=2):
        self.out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linejoin="round" stroke-linecap="round"/>'
                        % (' '.join('%s,%s' % (r(self.X(x)), r(self.Y(y))) for x, y in pts), stroke, r(w)))
    def poly(self, pts, fill=GP, stroke='none'):
        self.out.append('<polygon points="%s" fill="%s" stroke="%s"/>' % (' '.join('%s,%s' % (r(self.X(x)), r(self.Y(y))) for x, y in pts), fill, stroke))
    def rect(self, xa, ya, xb, yb, fill=GL, stroke=G):
        x, y = self.X(xa), self.Y(yb)
        self.out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="%s" stroke-width="1"/>' % (r(x), r(y), r(self.X(xb) - x), r(self.Y(ya) - y), fill, stroke))
    def dot(self, x, y, rad=3, fill=CO):
        self.out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="white" stroke-width="1"/>' % (r(self.X(x)), r(self.Y(y)), r(rad), fill))
    def ptext(self, px, py, s, anchor='middle', size=9.5, fill=TX, weight=None):
        self.out.append('<text x="%s" y="%s" text-anchor="%s" font-size="%s" fill="%s"%s>%s</text>'
                        % (r(px), r(py), anchor, r(size), fill, ' font-weight="%s"' % weight if weight else '', label(s, size)))
    def text(self, x, y, s, dx=0, dy=0, **kw):
        self.ptext(self.X(x) + dx, self.Y(y) + dy, s, **kw)
    def svg(self):
        return ''.join(self.out)

def fig_steps():
    """Bars 100, 120, 144, 172.8: each is 1.2 times the one before."""
    f = Fig((-0.6, 3.6), (0, 215), box=(14, 14, 210, 122))
    vals = [num('100*1.2**%d' % t) for t in range(4)]
    f.pline(f.bx0, f.by1, f.bx1, f.by1, stroke=GREY)
    for t, v in enumerate(vals):
        f.rect(t - 0.3, 0, t + 0.3, v, fill=GL if t else GP, stroke=G if t else GO)
        f.text(t, v, X('100*1.2**%d' % t), dy=-4, size=10, fill=G, weight=700)
        f.ptext(f.X(t), 135, 't = %d' % t, size=9.5)
    for t in range(3):
        xa, xb = f.X(t + 0.12), f.X(t + 0.88)
        y = f.Y(vals[t + 1]) - 20
        f.out.append('<path d="M %s %s Q %s %s %s %s" fill="none" stroke="%s" stroke-width="1.3"/>' % (r(xa), r(y + 7), r((xa + xb) / 2), r(y - 5), r(xb), r(y + 7), CO))
        f.out.append('<path d="M %s %s l -5 -1.5 l 3.6 -3.6 z" fill="%s"/>' % (r(xb), r(y + 7), CO))
        f.ptext((xa + xb) / 2, y - 3, TIMES + X('1.2'), size=9.5, fill=CO, weight=700)
    f.ptext(110, 147, 'each hour multiplies by ' + X('1.2'), size=8.8)
    return f.svg()

def fig_double():
    """100 * 1.2^t with marks at 100, 200 and 400: equal spacing in time."""
    d = num('ln(2)/ln(1.2)')
    f = Fig((0, 8.6), (0, 470), box=(30, 10, 212, 118))
    f.axes()
    for k in range(3):
        t, v = k * d, 100 * 2 ** k
        f.line(t, 0, t, v, stroke=GO, dash='3 3'); f.line(0, v, t, v, stroke=GO, dash='3 3')
        f.ptext(f.bx0 - 3, f.Y(v) + 3, str(v), anchor='end', size=9)
    f.curve(lambda t: 100 * 1.2 ** t, 0, 8.3)
    for k in range(3):
        f.dot(k * d, 100 * 2 ** k)
    for k in range(2):
        xa, xb = f.X(k * d), f.X((k + 1) * d)
        f.pline(xa + 2, 130, xb - 2, 130, stroke=CO, w=1.3)
        f.pline(xa + 2, 127, xa + 2, 133, stroke=CO, w=1.3); f.pline(xb - 2, 127, xb - 2, 133, stroke=CO, w=1.3)
        f.ptext((xa + xb) / 2, 143, D('ln(2)/ln(1.2)', 1) + ' hours', size=9.5, fill=CO, weight=700)
    return f.svg()

def fig_compound():
    """(1 + 1/n)^n for n = 1, 2, 4, 12, 52, 365 rising to the ceiling e."""
    ns = [1, 2, 4, 12, 52, 365]
    f = Fig((-0.5, 5.6), (1.85, 2.86), box=(16, 12, 212, 120))
    f.pline(f.bx0, f.by1, f.bx1, f.by1, stroke=GREY)
    f.line(-0.5, math.e, 5.6, math.e, stroke=CO, w=1.3, dash='5 3')
    f.ptext(f.X(1.2), f.Y(math.e) - 5, 'e ' + APPROX + ' ' + D('e', 3), size=10, fill=CO, weight=700)
    pts = [(i, num('(1+1/%d)**%d' % (n, n))) for i, n in enumerate(ns)]
    f.path(pts, stroke=G, w=1.6)
    for i, n in enumerate(ns):
        f.dot(i, pts[i][1], fill=G)
        f.ptext(f.X(i), 133, str(n), size=9.5)
    f.text(0, pts[0][1], X('(1+1/1)**1'), dx=10, dy=3, size=9.5, anchor='start', fill=G, weight=700)
    f.text(1, pts[1][1], X('(1+1/2)**2'), dx=8, dy=6, size=9.5, anchor='start', fill=G, weight=700)
    f.text(5, pts[5][1], D('(1+1/365)**365', 4), dx=0, dy=14, size=9.5, anchor='middle', fill=G, weight=700)
    f.ptext(110, 146, 'periods per year', size=8.8)
    return f.svg()

def fig_rate():
    """The ceiling e^r as a function of the rate r."""
    f = Fig((0, 2.25), (0, 8.6), box=(24, 12, 210, 122))
    f.axes()
    f.curve(lambda x: math.exp(x), 0, 2.12)
    for rr, lab, dx, dy, anc in (('0.5', 'exp(0.5)', 0, -8, 'middle'), ('1', 'exp(1)', 0, -8, 'middle'), ('2', 'exp(2)', -7, 2, 'end')):
        x, y = float(rr), num(lab)
        f.line(x, 0, x, y, stroke=GO, dash='3 3')
        f.dot(x, y)
        f.text(x, y, D(lab, 2), dx=dx, dy=dy, size=9.5, anchor=anc, fill=CO, weight=700)
        f.ptext(f.X(x), 134, 'r = ' + rr, size=9.5)
    f.ptext(f.X(0), f.Y(1) + 3, '1', anchor='end', size=9)
    f.ptext(60, 28, ['ceiling = e', up('r')], size=10.5, fill=G, weight=700)
    f.ptext(110, 147, 'yearly rate r, as a decimal', size=8.8)
    return f.svg()

def fig_slope():
    """y = 2^x with tangents at x = 1 and x = 2: twice the height, twice the slope."""
    f = Fig((-1.3, 3.1), (0, 7.2), box=(14, 10, 210, 126))
    f.axes(xaxis=0, yaxis=0)
    f.curve(lambda x: 2 ** x, -1.3, 2.82)
    for x0, dx, dy in ((1, -8, -4), (2, -8, -4)):
        y0, m = 2 ** x0, 2 ** x0 * math.log(2)
        f.line(x0 - 0.75, y0 - 0.75 * m, x0 + 0.75, y0 + 0.75 * m, stroke=CO, w=1.5)
        f.dot(x0, y0)
        f.text(x0, y0, 'height %d' % y0, dx=dx, dy=dy - 10, anchor='end', size=9.5, fill=G, weight=700)
        f.text(x0, y0, 'slope ' + D('2**%d*ln(2)' % x0, 2), dx=dx, dy=dy, anchor='end', size=9.5, fill=CO, weight=700)
    f.ptext(f.X(2.82) + 2, f.Y(2 ** 2.82) + 12, ['2', up('x')], size=10.5, fill=G, weight=700, anchor='start')
    f.ptext(110, 146, 'slope = ' + D('ln(2)', 4) + ' ' + TIMES + ' height', size=9)
    return f.svg()

def fig_own():
    """y = e^x: the tangent at x meets the axis one unit to the left, so slope = height."""
    f = Fig((-1.7, 1.75), (0, 4.6), box=(14, 10, 210, 124))
    x0 = 1.0; y0 = math.e
    f.poly([(0, 0), (1, 0), (1, y0)], fill=GP)
    f.axes(xaxis=0, yaxis=-1.7)
    f.curve(lambda x: math.exp(x), -1.7, 1.5)
    f.line(0, 0, 1.45, 1.45 * y0, stroke=CO, w=1.6)
    f.line(1, 0, 1, y0, stroke=GO, w=1.6, dash='4 3')
    f.line(0, 0, 1, 0, stroke=GO, w=2.4)
    f.dot(x0, y0)
    f.ptext(f.X(0.5), f.Y(0) + 11, 'run 1', size=9.5, fill='#8B6914', weight=700)
    f.ptext(f.X(1) + 5, f.Y(y0 / 2) + 3, 'height', size=9.5, fill='#8B6914', weight=700, anchor='start')
    f.ptext(f.X(-1.6), f.Y(3.9), 'slope = height', size=10.5, fill=CO, weight=700, anchor='start')
    f.ptext(f.X(-1.6), f.Y(3.9) + 13, ['on y = e', up('x')], size=10, fill=G, weight=700, anchor='start')
    f.ptext(f.X(0), f.Y(0) + 11, 'x ' + MIN + ' 1', size=9, anchor='end')
    f.ptext(f.X(1), f.Y(0) + 22, 'x', size=9)
    return f.svg()

def fig_bases():
    """2^x, e^x and 3^x near x = 0 with their slopes there."""
    f = Fig((-1.25, 1.55), (0, 4.3), box=(14, 10, 196, 124))
    f.axes(xaxis=0, yaxis=0)
    for a, col, name in ((2, GO, '2'), (math.e, G, 'e'), (3, CO, '3')):
        xe = min(1.3, math.log(4.15) / math.log(a))
        f.curve(lambda x, a=a: a ** x, -1.25, xe, stroke=col, w=2 if name == 'e' else 1.6)
        f.ptext(f.X(xe) + 3, f.Y(a ** xe) + (9 if name == '2' else 4), [name, up('x')], size=10.5, fill='#8B6914' if name == '2' else col, weight=700, anchor='start')
    f.dot(0, 1, fill=TX)
    f.ptext(f.X(0) - 5, f.Y(1) - 5, '(0, 1)', size=9, anchor='end')
    f.ptext(16, 20, 'slope at x = 0', size=9.5, anchor='start', weight=700)
    f.ptext(16, 32, ['2', up('x'), ':  ' + D('ln(2)', 4)], size=9.5, anchor='start', fill='#8B6914', weight=700)
    f.ptext(16, 44, ['e', up('x'), ':  1'], size=9.5, anchor='start', fill=G, weight=700)
    f.ptext(16, 56, ['3', up('x'), ':  ' + D('ln(3)', 4)], size=9.5, anchor='start', fill=CO, weight=700)
    f.ptext(110, 146, ['slope of a', up('x'), ' at 0 is ln a'], size=9)
    return f.svg()

def field(f, k, xs, ys, half=0.09, stroke=LG):
    """Short dashes with slope k * y at each grid point, the same length on the page."""
    sx = (f.bx1 - f.bx0) / (f.x1 - f.x0); sy = (f.by1 - f.by0) / (f.y1 - f.y0)
    L = half * sx
    for x in xs:
        for y in ys:
            m = k * y
            ux, uy = sx, m * sy
            n = math.hypot(ux, uy)
            ax, ay = L * ux / n, L * uy / n
            f.pline(f.X(x) - ax, f.Y(y) + ay, f.X(x) + ax, f.Y(y) - ay, stroke=stroke, w=1.1)

def fig_field():
    """The slope field of f' = f and the solution through (0, 1)."""
    f = Fig((-1.6, 1.6), (0, 3.4), box=(14, 10, 210, 126))
    field(f, 1, [-1.4 + 0.4 * i for i in range(8)], [0.2 + 0.4 * j for j in range(8)])
    f.axes(xaxis=0, yaxis=0)
    f.curve(lambda x: math.exp(x), -1.6, math.log(3.3))
    f.dot(0, 1)
    f.ptext(f.X(0) + 6, f.Y(1) + 11, 'start: (0, 1)', size=9.5, anchor='start', fill=CO, weight=700)
    f.ptext(f.X(-1.55), f.Y(3.05), "rule: f' = f", size=10, anchor='start', fill=TX, weight=700)
    f.ptext(110, 146, ['one curve fits both: e', up('x')], size=9, fill=G, weight=700)
    return f.svg()

def fig_family():
    """C e^{kx} for k > 0, k = 0 and k < 0 from the same starting value."""
    f = Fig((0, 2.3), (0, 4.4), box=(24, 10, 206, 124))
    f.axes()
    f.curve(lambda x: 1.5 * math.exp(0.5 * x), 0, 2.05, stroke=G)
    f.curve(lambda x: 1.5, 0, 2.05, stroke=GO, w=1.6)
    f.curve(lambda x: 1.5 * math.exp(-0.9 * x), 0, 2.05, stroke=CO)
    f.dot(0, 1.5, fill=TX)
    f.ptext(f.X(0) - 4, f.Y(1.5) + 3, 'C', anchor='end', size=10, weight=700)
    f.ptext(f.X(1.52), f.Y(1.5 * math.exp(0.5 * 1.52)) - 7, 'k ' + GT + ' 0: growth', size=9.5, fill=G, weight=700, anchor='end')
    f.ptext(f.X(2.05), f.Y(1.5) - 5, 'k = 0', size=9.5, fill='#8B6914', weight=700, anchor='end')
    f.ptext(f.X(2.05), f.Y(1.5 * math.exp(-0.9 * 2.05)) - 6, 'k ' + LT + ' 0: decay', size=9.5, fill=CO, weight=700, anchor='end')
    f.ptext(115, 146, ["f' = k f  gives  f = C e", up('kx')], size=9)
    return f.svg()

def fig_euler():
    """Four Euler steps from (0, 1) and the curve e^x."""
    f = Fig((0, 1.3), (0.85, 2.95), box=(24, 10, 206, 124))
    f.axes(xaxis=0.85)
    f.curve(lambda x: math.exp(x), 0, 1.0, stroke=G, w=1.8)
    pts = [(k / 4, 1.25 ** k) for k in range(5)]
    f.path(pts, stroke=CO, w=1.8)
    for p in pts:
        f.dot(p[0], p[1], rad=2.4)
    f.dot(1, math.e, rad=2.6, fill=G)
    f.text(1, math.e, 'e ' + APPROX + ' ' + D('e', 4), dx=6, dy=3, size=9.5, anchor='start', fill=G, weight=700)
    f.text(1, 1.25 ** 4, D('1.25**4', 4), dx=6, dy=5, size=9.5, anchor='start', fill=CO, weight=700)
    f.ptext(f.X(0) - 4, f.Y(1) + 3, '1', anchor='end', size=9)
    for k in (0, 1, 2, 3, 4):
        f.pline(f.X(k / 4), f.by1, f.X(k / 4), f.by1 + 3, stroke=GREY)
    f.ptext(f.X(0), 136, '0', size=9); f.ptext(f.X(1), 136, '1', size=9)
    f.ptext(f.X(0.03), f.Y(2.7), '4 steps: slope = height', size=9.5, anchor='start', fill=CO, weight=700)
    f.ptext(f.X(0.5), 147, 'x', size=9)
    return f.svg()

FIGS = {'steps': fig_steps, 'double': fig_double, 'compound': fig_compound, 'rate': fig_rate, 'slope': fig_slope,
        'own': fig_own, 'bases': fig_bases, 'field': fig_field, 'family': fig_family, 'euler': fig_euler}

USED = []          # every number placeholder that was filled: (kind, expression, decimals, printed text)
PH = re.compile(r'\[\[(D|T|X|XT|A):([^\[\]:]+?)(?::(\d+))?\]\]')

def _one(m):
    kind, expr, d = m.group(1), m.group(2).strip(), m.group(3)
    if kind in ('D', 'T'):
        assert d is not None, ('decimals missing', m.group(0))
        out = (D if kind == 'D' else T)(expr, int(d))
    else:
        assert d is None, ('no decimals for this kind', m.group(0))
        out = X(expr) if kind == 'X' else XT(expr) if kind == 'XT' else '%.12g' % num(expr)
    USED.append((kind, expr, d, out))
    return out

def fill(text):
    """Fill every number placeholder and dollar sign in a piece of text."""
    text = PH.sub(_one, text)
    return text.replace('[[$]]', DOLLAR)

def fill_deep(obj):
    if isinstance(obj, str): return fill(obj)
    if isinstance(obj, list): return [fill_deep(x) for x in obj]
    if isinstance(obj, tuple): return tuple(fill_deep(x) for x in obj)
    if isinstance(obj, dict): return {k: fill_deep(v) for k, v in obj.items()}
    return obj

def main(quiet=False):
    for name in TEMPLATES:
        with open(os.path.join(HERE, name + '.tpl.html'), encoding='utf-8') as fh:
            text = fh.read()
        text = re.sub(r'\[\[FIG:(\w+)\]\]', lambda m: FIGS[m.group(1)](), text)
        text = fill(text)
        left = re.findall(r'\[\[[^\]]{0,40}', text)
        assert not left, ('unfilled placeholder in ' + name, left[:3])
        with open(os.path.join(HERE, name + '.html'), 'w', encoding='utf-8') as fh:
            fh.write(text)
    with open(os.path.join(HERE, 'fc_data.tpl.txt'), encoding='utf-8') as fh:
        fc = fill(fh.read())
    assert '[[' not in fc, 'unfilled placeholder in fc_data'
    with open(os.path.join(HERE, 'fc_data.txt'), 'w', encoding='utf-8') as fh:
        fh.write(fc)
    if not quiet:
        print('build_parts: %d templates filled, %d computed numbers, %d figures' % (len(TEMPLATES) + 1, len(USED), len(FIGS)))

if __name__ == '__main__':
    main()
