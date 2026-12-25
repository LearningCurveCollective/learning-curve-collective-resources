#!/usr/bin/env python3
"""Generated parts of Growth to Rotation 2.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the templates (start, tab1 to tab5, summary, practice: NAME.tpl.html, and fc_data.tpl.txt) and writes
  NAME.html and fc_data.txt, the parts that assemble.py reads. content_data.py passes its text through fill() too.
  It fills in
    [[D:expr:d]]     the value of a Python expression, rounded half up to d decimals, for use inside a formula
                     (separators from five digits on are written {,}):   [[D:sqrt(13):3]]  ->  3.606
    [[T:expr:d]]     the same for text outside a formula (plain commas)
    [[X:expr]]       the exact value; the build stops if it is not a terminating decimal:   [[X:abs2(3+4*i)]]  ->  25
    [[XT:expr]]      the exact value with plain commas, for text outside a formula
    [[C:expr]]       an exact complex number in the form a + bi:   [[C:(2+3*i)*(1+i)]]  ->  -1 + 5i
    [[A:expr]]       the value to 12 significant digits, for the data-ans attribute of a question box
    [[$]]            a dollar sign that MathJax leaves alone
    [[FIG:name]]     one of the eight summary figures (220 x 150), drawn below
  Names allowed in an expression: see gr2.py (i, e, pi, re, im, conj, abs2, mod, deg, sqrt, cosd, sind, cos, sin, ln, exp).
  So the computed numbers on the sheet are never typed by hand where a placeholder stands.
  Edit text in the templates and a figure here, then run assemble.py and verify.py."""
import math, os, re
import gr2
from gr2 import D, T, X, XT, C, num

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = ['start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5', 'summary', 'practice']
DOLLAR = '<span class="tex2jax_ignore">&#36;</span>'

G, GL, GO, GP, CO, TX, LG, BR, GREY = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#BC6C26', '#4A4A4A', '#C9C1B2', '#8B5E3C', '#9A9A9A'
GOLD_TX = '#8B6914'
MIN, TIMES, APPROX, GT, LT, DEG = '&#8722;', '&#215;', '&#8776;', '&gt;', '&lt;', '&#176;'
THETA, PHI = '&#952;', '&#966;'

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

def cnum(a, b):
    """A complex number with whole parts as a figure label: 3 + 2i, -1 + 3i, -i."""
    def n(v): return (MIN if v < 0 else '') + str(abs(v))
    if b == 0: return n(a)
    bi = ('' if abs(b) == 1 else str(abs(b))) + 'i'
    if a == 0: return (MIN if b < 0 else '') + bi
    return '%s %s %s' % (n(a), MIN if b < 0 else '+', bi)

class PFig:
    """A small picture of the plane: one unit is `unit` pixels in both directions, with 0 at (ox, oy)."""
    def __init__(self, ox, oy, unit):
        self.ox, self.oy, self.u = ox, oy, unit
        self.out = []
    def X(self, x): return self.ox + x * self.u
    def Y(self, y): return self.oy - y * self.u
    def pline(self, xa, ya, xb, yb, stroke=TX, w=1, dash=None):
        self.out.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s stroke-linecap="round"/>'
                        % (r(xa), r(ya), r(xb), r(yb), stroke, r(w), ' stroke-dasharray="%s"' % dash if dash else ''))
    def line(self, xa, ya, xb, yb, **kw):
        self.pline(self.X(xa), self.Y(ya), self.X(xb), self.Y(yb), **kw)
    def axes(self, xa, xb, ya, yb, ticks=True):
        self.line(xa, 0, xb, 0, stroke=GREY); self.line(0, ya, 0, yb, stroke=GREY)
        if ticks:
            for k in range(math.ceil(xa), math.floor(xb) + 1):
                if k: self.pline(self.X(k), self.oy - 2, self.X(k), self.oy + 2, stroke=GREY)
            for k in range(math.ceil(ya), math.floor(yb) + 1):
                if k: self.pline(self.ox - 2, self.Y(k), self.ox + 2, self.Y(k), stroke=GREY)
    def arrow(self, xa, ya, xb, yb, stroke=CO, w=1.5, dash=None, head=5):
        """A segment with an arrowhead at its end."""
        pa, pb = (self.X(xa), self.Y(ya)), (self.X(xb), self.Y(yb))
        ang = math.atan2(pb[1] - pa[1], pb[0] - pa[0])
        self.pline(pa[0], pa[1], pb[0] - 0.6 * head * math.cos(ang), pb[1] - 0.6 * head * math.sin(ang), stroke=stroke, w=w, dash=dash)
        pts = [(pb[0], pb[1])] + [(pb[0] - head * math.cos(ang + s * 0.45), pb[1] - head * math.sin(ang + s * 0.45)) for s in (1, -1)]
        self.out.append('<polygon points="%s" fill="%s"/>' % (' '.join('%s,%s' % (r(x), r(y)) for x, y in pts), stroke))
    def poly(self, pts, fill=GP, stroke='none', w=1, dash=None):
        self.out.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"%s stroke-linejoin="round"/>'
                        % (' '.join('%s,%s' % (r(self.X(x)), r(self.Y(y))) for x, y in pts), fill, stroke, r(w), ' stroke-dasharray="%s"' % dash if dash else ''))
    def circle(self, x, y, rad, stroke=LG, w=1, dash=None):
        self.out.append('<circle cx="%s" cy="%s" r="%s" fill="none" stroke="%s" stroke-width="%s"%s/>'
                        % (r(self.X(x)), r(self.Y(y)), r(rad * self.u), stroke, r(w), ' stroke-dasharray="%s"' % dash if dash else ''))
    def arc(self, rad, a0, a1, stroke=GO, w=1.4, head=0):
        """An arc about 0 from angle a0 to angle a1 (degrees, counterclockwise); rad is in pixels."""
        n = max(6, int(abs(a1 - a0) / 6))
        pts = [(self.ox + rad * math.cos(math.radians(a0 + (a1 - a0) * k / n)), self.oy - rad * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
        self.out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (' '.join('%s,%s' % (r(x), r(y)) for x, y in pts), stroke, r(w)))
        if head:
            (xa, ya), (xb, yb) = pts[-2], pts[-1]
            ang = math.atan2(yb - ya, xb - xa)
            hp = [(xb, yb)] + [(xb - head * math.cos(ang + s * 0.5), yb - head * math.sin(ang + s * 0.5)) for s in (1, -1)]
            self.out.append('<polygon points="%s" fill="%s"/>' % (' '.join('%s,%s' % (r(x), r(y)) for x, y in hp), stroke))
    def square(self, a0, size=7, stroke=TX):
        """The mark of a right angle at 0, between the directions a0 and a0 + 90 degrees."""
        c, s = math.cos(math.radians(a0)), math.sin(math.radians(a0))
        p = [(size * c, size * s), (size * (c - s), size * (s + c)), (-size * s, size * c)]
        self.out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="1"/>' % (' '.join('%s,%s' % (r(self.ox + x), r(self.oy - y)) for x, y in p), stroke))
    def dot(self, x, y, rad=3, fill=CO):
        self.out.append('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="white" stroke-width="1"/>' % (r(self.X(x)), r(self.Y(y)), r(rad), fill))
    def ptext(self, px, py, s, anchor='middle', size=9.5, fill=TX, weight=None):
        self.out.append('<text x="%s" y="%s" text-anchor="%s" font-size="%s" fill="%s"%s>%s</text>'
                        % (r(px), r(py), anchor, r(size), fill, ' font-weight="%s"' % weight if weight else '', label(s, size)))
    def text(self, x, y, s, dx=0, dy=0, **kw):
        self.ptext(self.X(x) + dx, self.Y(y) + dy, s, **kw)
    def svg(self):
        return ''.join(self.out)

def zmul(z, w):
    return (z[0] * w[0] - z[1] * w[1], z[0] * w[1] + z[1] * w[0])

def fig_foil():
    """The four products in (a + bi)(c + di), as a 2 by 2 table."""
    f = PFig(0, 0, 1)
    x0, y0, cw, ch = 62, 34, 68, 40
    for k, (lab, col) in enumerate((('c', TX), ('di', TX))):
        f.ptext(x0 + cw * (k + 0.5), y0 - 8, lab, size=11, weight=700, fill=col)
    for k, lab in enumerate(('a', 'bi')):
        f.ptext(x0 - 10, y0 + ch * (k + 0.5) + 4, lab, size=11, weight=700, anchor='end')
    cells = [[('ac', GL, G), ('ad i', GP, GOLD_TX)], [('bc i', GP, GOLD_TX), (['bd i', up('2'), ' = ' + MIN + 'bd'], GL, G)]]
    for i in range(2):
        for j in range(2):
            lab, fill, col = cells[i][j]
            f.out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="%s" stroke-width="1"/>' % (r(x0 + cw * j), r(y0 + ch * i), cw, ch, fill, GREY))
            f.ptext(x0 + cw * (j + 0.5), y0 + ch * (i + 0.5) + 4, lab, size=10.5, weight=700, fill=col)
    f.ptext(110, 132, 'real part: ac ' + MIN + ' bd', size=9.5, fill=G, weight=700)
    f.ptext(110, 145, 'imaginary part: ad + bc', size=9.5, fill=GOLD_TX, weight=700)
    return f.svg()

def fig_ring():
    """1, i, -1, -i in a ring: each step multiplies by i."""
    f = PFig(110, 70, 44)
    f.circle(0, 0, 1, stroke=LG, dash='3 3')
    names = ['1', 'i', MIN + '1', MIN + 'i']
    for k in range(4):
        f.arc(44, 90 * k + 17, 90 * k + 73, stroke=CO, w=1.4, head=5)
        a = math.radians(90 * k + 45)
        f.ptext(110 + 60 * math.cos(a), 70 - 60 * math.sin(a) + 3, TIMES + ' i', size=9, fill=CO, weight=700)
    for k, nm in enumerate(names):
        x, y = math.cos(math.radians(90 * k)), math.sin(math.radians(90 * k))
        f.out.append('<circle cx="%s" cy="%s" r="11" fill="%s" stroke="%s" stroke-width="1.2"/>' % (r(f.X(x)), r(f.Y(y)), GL if k % 2 == 0 else GP, G if k % 2 == 0 else GO))
        f.ptext(f.X(x), f.Y(y) + 3.5, nm, size=10.5, weight=700, fill=G if k % 2 == 0 else GOLD_TX)
    f.ptext(110, 146, ['i', up('n'), ' depends on the remainder of n ', '&#247;', ' 4'], size=8.8)
    return f.svg()

def fig_point():
    """3 + 2i as the point (3, 2), its distance from 0 and its conjugate."""
    f = PFig(48, 74, 30)
    f.axes(-1.1, 5, -2.2, 2.3)
    f.poly([(0, 0), (3, 0), (3, 2)], fill=GP)
    f.line(3, 0, 3, 2, stroke=GO, w=1.4, dash='3 3'); f.line(0, 0, 3, 0, stroke=GO, w=2)
    f.line(3, 0, 3, -2, stroke=LG, w=1.2, dash='3 3')
    f.line(0, 0, 3, 2, stroke=G, w=1.8)
    f.dot(3, 2); f.dot(3, -2, fill=GO)
    f.text(3, 2, cnum(3, 2), dx=6, dy=-3, anchor='start', size=10, fill=CO, weight=700)
    f.text(3, -2, cnum(3, -2), dx=6, dy=8, anchor='start', size=10, fill=GOLD_TX, weight=700)
    f.text(1.5, 0, 'a = 3', dy=11, size=9, fill=GOLD_TX, weight=700)
    f.text(3, 1, 'b = 2', dx=5, dy=3, anchor='start', size=9, fill=GOLD_TX, weight=700)
    f.text(1.2, 1.25, '|z| = ' + D('mod(3+2*i)', 3), dx=-4, dy=-4, anchor='end', size=9.5, fill=G, weight=700)
    f.text(5, 0, 'real', dx=0, dy=-5, anchor='end', size=8.5)
    f.text(0, 2.3, 'imaginary', dx=4, dy=4, anchor='start', size=8.5)
    return f.svg()

def fig_shift():
    """A triangle and its image under z -> z + w with w = 3 + i."""
    f = PFig(40, 104, 26)
    tri = [(0, 0), (2, 0), (0, 1.5)]
    w = (3, 1)
    f.axes(-0.8, 6.4, -0.6, 3.4, ticks=False)
    f.poly(tri, fill=GP, stroke=GO, w=1.2)
    f.poly([(x + w[0], y + w[1]) for x, y in tri], fill=GL, stroke=G, w=1.4)
    for x, y in tri:
        f.arrow(x, y, x + w[0], y + w[1], stroke=CO, w=1.2)
    f.text(1.5, 0.5, '+ w', dx=4, dy=-12, size=10, fill=CO, weight=700)
    f.ptext(110, 132, 'every point moves by the same arrow', size=9)
    f.ptext(110, 145, 'w = ' + cnum(3, 1) + ': 3 right, 1 up', size=9, fill=CO, weight=700)
    return f.svg()

def fig_quarter():
    """z = 3 + i and iz = -1 + 3i: the same distance from 0, at a right angle."""
    f = PFig(96, 104, 26)
    f.axes(-3.4, 4.2, -0.5, 3.6)
    z, iz = (3, 1), zmul((0, 1), (3, 1))
    a0 = math.degrees(math.atan2(z[1], z[0]))
    f.square(a0, size=8)
    f.line(0, 0, z[0], z[1], stroke=G, w=1.8); f.line(0, 0, iz[0], iz[1], stroke=CO, w=1.8)
    f.arc(30, a0 + 12, a0 + 78, stroke=GO, w=1.3, head=5)
    f.dot(*z, fill=G); f.dot(*iz)
    f.text(z[0], z[1], 'z = ' + cnum(*z), dx=4, dy=-6, anchor='middle', size=9.5, fill=G, weight=700)
    f.text(iz[0], iz[1], 'iz = ' + cnum(*iz), dx=-2, dy=-7, anchor='middle', size=9.5, fill=CO, weight=700)
    f.ptext(110, 132, 'multiplying by i: a quarter turn', size=9)
    f.ptext(110, 145, '(a, b) goes to (' + MIN + 'b, a)', size=9, fill=CO, weight=700)
    return f.svg()

def fig_polar():
    """A point described by its length r and its angle."""
    f = PFig(52, 112, 46)
    f.axes(-0.5, 3.3, -0.4, 2.2, ticks=False)
    ang = 40.0; rr = 2.6
    x, y = rr * math.cos(math.radians(ang)), rr * math.sin(math.radians(ang))
    f.line(x, 0, x, y, stroke=GO, w=1.3, dash='3 3')
    f.line(0, 0, x, 0, stroke=GO, w=2)
    f.line(0, 0, x, y, stroke=G, w=1.8)
    f.arc(24, 0, ang, stroke=CO, w=1.4)
    f.dot(x, y)
    f.ptext(f.ox + 31, f.oy - 8, THETA, size=10.5, fill=CO, weight=700)
    f.text(x / 2, y / 2, 'r', dx=-7, dy=-5, size=11, fill=G, weight=700)
    f.text(x / 2, 0, 'r cos ' + THETA, dy=12, size=9, fill=GOLD_TX, weight=700)
    f.text(x, y / 2, 'r sin ' + THETA, dx=5, dy=3, anchor='start', size=9, fill=GOLD_TX, weight=700)
    f.text(x, y, 'z', dx=5, dy=-5, anchor='start', size=10.5, fill=CO, weight=700)
    f.ptext(110, 146, 'z = r(cos ' + THETA + ' + i sin ' + THETA + ')', size=9.5, weight=700)
    return f.svg()

def fig_product():
    """Lengths multiply and angles add: z at 25 degrees, w at 50 degrees, zw at 75 degrees."""
    f = PFig(70, 124, 30)
    f.axes(-1.2, 4.6, -0.3, 3.9, ticks=False)
    pts = {}
    for name, rr, ang in (('z', 2.0, 25), ('w', 1.5, 50), ('zw', 3.0, 75)):
        pts[name] = (rr * math.cos(math.radians(ang)), rr * math.sin(math.radians(ang)))
    f.arc(22, 0, 25, stroke=G, w=1.3); f.arc(32, 0, 50, stroke=GO, w=1.3); f.arc(44, 0, 75, stroke=CO, w=1.3)
    f.line(0, 0, *pts['z'], stroke=G, w=1.6); f.line(0, 0, *pts['w'], stroke=GO, w=1.6); f.line(0, 0, *pts['zw'], stroke=CO, w=2)
    f.dot(*pts['z'], fill=G); f.dot(*pts['w'], fill=GO); f.dot(*pts['zw'])
    f.text(*pts['z'], 'z: length 2, 25' + DEG, dx=6, dy=4, anchor='start', size=9, fill=G, weight=700)
    f.text(*pts['w'], 'w: length 1.5, 50' + DEG, dx=6, dy=2, anchor='start', size=9, fill=GOLD_TX, weight=700)
    f.text(*pts['zw'], 'zw: length 3, 75' + DEG, dx=6, dy=0, anchor='start', size=9, fill=CO, weight=700)
    f.ptext(110, 146, '2 ' + TIMES + ' 1.5 = 3   and   25' + DEG + ' + 50' + DEG + ' = 75' + DEG, size=9)
    return f.svg()

def fig_turn():
    """The turn numbers: points of the unit circle, and a turn by 60 degrees applied twice."""
    f = PFig(84, 70, 46)
    f.axes(-1.35, 1.45, -1.3, 1.3, ticks=False)
    f.circle(0, 0, 1, stroke=G, w=1.4)
    for ang, col in ((0, TX), (60, CO), (120, CO)):
        x, y = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        f.line(0, 0, x, y, stroke=col, w=1.3 if ang else 1)
        f.dot(x, y, fill=col if ang else TX)
    f.arc(18, 0, 60, stroke=GO, w=1.3, head=4); f.arc(26, 60, 120, stroke=GO, w=1.3, head=4)
    f.text(1, 0, '1', dx=6, dy=11, size=9.5, weight=700)
    f.text(math.cos(math.radians(60)), math.sin(math.radians(60)), 'T(60' + DEG + ')', dx=6, dy=-3, anchor='start', size=9.5, fill=CO, weight=700)
    f.text(math.cos(math.radians(120)), math.sin(math.radians(120)), 'T(120' + DEG + ')', dx=-5, dy=-4, anchor='end', size=9.5, fill=CO, weight=700)
    f.ptext(180, 62, 'T(60' + DEG + ') ' + TIMES + ' T(60' + DEG + ')', size=8.8, weight=700)
    f.ptext(180, 75, '= T(120' + DEG + ')', size=8.8, weight=700)
    f.ptext(110, 146, 'T(' + THETA + ') = cos ' + THETA + ' + i sin ' + THETA + ', a point of the unit circle', size=8.8)
    return f.svg()

FIGS = {'foil': fig_foil, 'ring': fig_ring, 'point': fig_point, 'shift': fig_shift, 'quarter': fig_quarter,
        'polar': fig_polar, 'product': fig_product, 'turn': fig_turn}

USED = []          # every number placeholder that was filled: (kind, expression, decimals, printed text)
PH = re.compile(r'\[\[(D|T|X|XT|C|A):([^\[\]:]+?)(?::(\d+))?\]\]')

def _one(m):
    kind, expr, d = m.group(1), m.group(2).strip(), m.group(3)
    if kind in ('D', 'T'):
        assert d is not None, ('decimals missing', m.group(0))
        out = (D if kind == 'D' else T)(expr, int(d))
    else:
        assert d is None, ('no decimals for this kind', m.group(0))
        out = X(expr) if kind == 'X' else XT(expr) if kind == 'XT' else C(expr) if kind == 'C' else '%.12g' % num(expr)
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
