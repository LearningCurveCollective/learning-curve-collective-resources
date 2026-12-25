#!/usr/bin/env python3
"""Generated parts of Growth to Rotation 3.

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
  Names allowed in an expression: see gr3.py (i, e, pi, re, im, conj, abs2, mod, deg, arg, sqrt, cosd, sind, cos, sin, tan, atan, ln, exp, fact).
  So the computed numbers on the sheet are never typed by hand where a placeholder stands.
  Edit text in the templates and a figure here, then run assemble.py and verify.py."""
import math, os, re
import gr3
from gr3 import D, T, X, XT, C, num

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = ['start', 'tab1', 'tab2', 'tab3', 'tab4', 'tab5', 'summary', 'practice']
DOLLAR = '<span class="tex2jax_ignore">&#36;</span>'

G, GL, GO, GP, CO, TX, LG, BR, GREY = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#BC6C26', '#4A4A4A', '#C9C1B2', '#8B5E3C', '#9A9A9A'
GOLD_TX = '#8B6914'
MIN, TIMES, APPROX, GT, LT, DEG = '&#8722;', '&#215;', '&#8776;', '&gt;', '&lt;', '&#176;'
THETA, PHI, PI, ARROW, DOT, PRIME = '&#952;', '&#966;', '&#960;', '&#8594;', '&#183;', '&#8242;'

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
    def path(self, pts, stroke=G, w=1.5, dash=None):
        """An open path through the points, in units of the plane."""
        self.out.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s"%s stroke-linejoin="round" stroke-linecap="round"/>'
                        % (' '.join('%s,%s' % (r(self.X(x)), r(self.Y(y))) for x, y in pts), stroke, r(w), ' stroke-dasharray="%s"' % dash if dash else ''))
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

def cis(t):
    return (math.cos(t), math.sin(t))

def fig_arc():
    """The arc, the height and the tangent segment of one angle, with the three regions of Theorem 1."""
    f = PFig(34, 122, 72)
    t = 0.8; c, s_, tn = math.cos(t), math.sin(t), math.tan(t)
    f.poly([(0, 0), (1, 0), (1, tn)], fill=GP)
    f.poly([(0, 0)] + [cis(t * k / 12) for k in range(13)], fill=GL)
    f.poly([(0, 0), (1, 0), (c, s_)], fill='#BFD9C4')
    f.axes(-0.12, 1.3, -0.12, 1.3, ticks=False)
    f.arc(72, 0, 92, stroke=LG, w=1)
    f.line(0, 0, 1, tn, stroke=GREY, w=1)
    f.line(c, s_, c, 0, stroke=CO, w=2.2)
    f.line(1, 0, 1, tn, stroke=GO, w=2.2)
    f.arc(72, 0, math.degrees(t), stroke=G, w=2.4)
    f.dot(c, s_, fill=CO); f.dot(1, tn, fill=GO)
    f.text(c, s_ / 2, 'sin ' + THETA, dx=-4, dy=3, anchor='end', size=9, fill=CO, weight=700)
    f.text(1, tn / 2, 'tan ' + THETA, dx=6, dy=3, anchor='start', size=9, fill=GOLD_TX, weight=700)
    f.text(math.cos(t / 2), math.sin(t / 2), THETA, dx=5, dy=1, anchor='start', size=10, fill=G, weight=700)
    f.text(1, 0, '1', dx=0, dy=11, size=9.5)
    f.ptext(176, 30, 'sin ' + THETA + ' ' + LT + ' ' + THETA + ' ' + LT + ' tan ' + THETA, size=9.2, weight=700)
    f.ptext(176, 44, 'for 0 ' + LT + ' ' + THETA + ' ' + LT + ' ' + PI + '/2', size=8.6)
    f.ptext(110, 146, 'three regions, each inside the next', size=8.8)
    return f.svg()

def fig_small():
    """For a small angle the point T(theta) is close to 1 + i theta."""
    f = PFig(-52, 128, 150)
    t = 0.42; c, s_ = math.cos(t), math.sin(t)
    f.line(0.42, 0, 1.22, 0, stroke=GREY)
    f.arc(150, -4, 40, stroke=LG, w=1.2)
    f.line(1, 0, 1, t, stroke=GO, w=1.6, dash='3 2')
    f.arc(150, 0, math.degrees(t), stroke=G, w=2.2)
    f.dot(1, 0, fill=TX); f.dot(1, t, fill=GO); f.dot(c, s_, fill=CO)
    f.text(1, 0, '1', dx=0, dy=12, size=9.5, weight=700)
    f.text(1, t, '1 + i' + THETA, dx=6, dy=3, anchor='start', size=9.5, fill=GOLD_TX, weight=700)
    f.text(c, s_, 'T(' + THETA + ')', dx=-6, dy=-3, anchor='end', size=9.5, fill=CO, weight=700)
    f.ptext(170, 104, 'sin ' + THETA + ' / ' + THETA + ' ' + ARROW + ' 1', size=9, weight=700)
    f.ptext(170, 118, '(cos ' + THETA + ' ' + MIN + ' 1) / ' + THETA + ' ' + ARROW + ' 0', size=8.4, weight=700)
    f.ptext(110, 146, 'the point leaves 1 straight up', size=8.8)
    return f.svg()

def fig_vel():
    """The velocity of the turning point: the position after a quarter turn."""
    f = PFig(80, 72, 44)
    f.axes(-1.6, 1.6, -1.45, 1.5, ticks=False)
    f.circle(0, 0, 1, stroke=G, w=1.4)
    for k, deg in enumerate((35, 150, 265)):
        x, y = cis(math.radians(deg))
        f.line(0, 0, x, y, stroke=TX, w=1)
        f.arrow(x, y, x - y, y + x, stroke=CO, w=1.6)
        f.dot(x, y, fill=TX)
    x, y = cis(math.radians(35))
    f.text(x, y, 'T(' + THETA + ')', dx=7, dy=10, anchor='start', size=9, weight=700)
    f.text(x - y, y + x, 'i ' + DOT + ' T(' + THETA + ')', dx=7, dy=7, anchor='start', size=9, fill=CO, weight=700)
    f.ptext(180, 78, 'T' + PRIME + '(' + THETA + ')', size=9.2, weight=700)
    f.ptext(180, 92, '= i ' + DOT + ' T(' + THETA + ')', size=9.2, weight=700)
    f.ptext(110, 146, 'the velocity: a quarter turn of the position', size=8.8)
    return f.svg()

def fig_steps():
    """Four steps of the product (1 + i/4)^4 beside the unit circle and the point T(1)."""
    f = PFig(30, 124, 78)
    f.axes(-0.1, 1.3, -0.1, 1.25, ticks=False)
    f.arc(78, 0, 92, stroke=LG, w=1.2)
    z, pts = (1.0, 0.0), [(1.0, 0.0)]
    for _ in range(4):
        z = zmul(z, (1, 0.25)); pts.append(z)
    f.path(pts, stroke=G, w=1.8)
    for q in pts[1:-1]: f.dot(q[0], q[1], rad=2.4, fill=G)
    f.dot(1, 0, fill=TX)
    tx, ty = cis(1.0)
    f.dot(tx, ty, fill=GO); f.dot(pts[-1][0], pts[-1][1], fill=CO)
    f.text(1, 0, '1', dx=0, dy=11, size=9.5, weight=700)
    f.text(tx, ty, 'T(1)', dx=-6, dy=10, anchor='end', size=9, fill=GOLD_TX, weight=700)
    f.text(pts[-1][0], pts[-1][1], 'n = 4', dx=6, dy=-4, anchor='start', size=9, fill=CO, weight=700)
    f.ptext(176, 70, ['(1 + i' + THETA + '/n)', up('n')], size=9.2, weight=700)
    f.ptext(176, 86, ARROW + ' cos ' + THETA + ' + i sin ' + THETA, size=8.4, weight=700)
    f.ptext(110, 146, 'each step is at a right angle to the value', size=8.8)
    return f.svg()

def fig_rule():
    """The rule f' = i f: at every point of the circle the velocity is tangent to it."""
    f = PFig(80, 72, 44)
    f.axes(-1.55, 1.55, -1.45, 1.5, ticks=False)
    f.circle(0, 0, 1, stroke=G, w=1.4)
    for k in range(8):
        x, y = cis(math.radians(45 * k))
        f.arrow(x, y, x - 0.5 * y, y + 0.5 * x, stroke=CO, w=1.4, head=4)
        f.dot(x, y, rad=2.4, fill=G)
    f.text(1, 0, '1', dx=9, dy=11, size=9.5, weight=700)
    f.ptext(182, 60, 'f' + PRIME + ' = i f', size=9.4, weight=700)
    f.ptext(182, 75, 'f(0) = C', size=9.4, weight=700)
    f.ptext(182, 94, 'only for', size=8.6)
    f.ptext(182, 107, 'f = C ' + DOT + ' T(' + THETA + ')', size=9.2, weight=700, fill=G)
    f.ptext(110, 146, 'the rate i turns the value and keeps its length', size=8.8)
    return f.svg()

def fig_euler():
    """Euler's formula: the point e^(i theta) of the unit circle with its cosine and its sine."""
    f = PFig(76, 72, 46)
    f.axes(-1.4, 1.45, -1.3, 1.35, ticks=False)
    f.circle(0, 0, 1, stroke=G, w=1.4)
    t = math.radians(52); x, y = cis(t)
    f.line(0, 0, x, 0, stroke=GO, w=2.4)
    f.line(x, 0, x, y, stroke=GO, w=1.6, dash='3 2')
    f.line(0, 0, x, y, stroke=CO, w=1.6)
    f.arc(15, 0, 52, stroke=G, w=1.3)
    f.dot(x, y, fill=CO)
    for (px, py, lab, dx, dy, anc) in ((1, 0, '1', 7, 11, 'start'), (0, 1, 'i', -5, -4, 'end'), (-1, 0, MIN + '1', -5, 11, 'end'), (0, -1, MIN + 'i', -5, 11, 'end')):
        f.dot(px, py, rad=2.2, fill=TX); f.text(px, py, lab, dx=dx, dy=dy, anchor=anc, size=9, weight=700)
    f.text(x, y, ['e', up('i' + THETA)], dx=5, dy=-3, anchor='start', size=10.5, fill=CO, weight=700)
    f.text(x / 2, 0, 'cos ' + THETA, dx=0, dy=11, size=8.4, fill=GOLD_TX, weight=700)
    f.text(math.sqrt(1 - (y / 2) ** 2), y / 2, 'sin ' + THETA, dx=5, dy=3, anchor='start', size=8.4, fill=GOLD_TX, weight=700)      # outside the circle, level with the middle of the height
    f.text(0.33 * math.cos(t / 2), 0.33 * math.sin(t / 2), THETA, dx=5, dy=3, size=9, fill=G, weight=700)
    f.ptext(182, 96, ['e', up('i' + THETA), ' ='], size=9.6, weight=700)
    f.ptext(182, 112, 'cos ' + THETA + ' + i sin ' + THETA, size=8.6, weight=700)
    f.ptext(110, 146, ['e', up('i' + PI), ' = ' + MIN + '1: a half turn of the unit circle'], size=8.8)
    return f.svg()

def fig_powers():
    """The powers z, z^2, ..., z^6 of a number of length 1.08 at the angle pi/6."""
    f = PFig(80, 76, 34)
    f.axes(-1.9, 2.0, -1.5, 1.9, ticks=False)
    f.circle(0, 0, 1, stroke=LG, w=1.2)
    rr, th = 1.08, math.pi / 6
    pts = [(rr ** k * math.cos(k * th), rr ** k * math.sin(k * th)) for k in range(7)]
    f.path(pts, stroke=G, w=1.2, dash='3 2')
    f.line(0, 0, pts[6][0], pts[6][1], stroke=CO, w=1.4)
    for k in range(1, 6): f.dot(pts[k][0], pts[k][1], rad=2.4, fill=G)
    f.dot(1, 0, rad=2.4, fill=TX); f.dot(pts[6][0], pts[6][1], fill=CO)
    f.text(pts[1][0], pts[1][1], 'z', dx=6, dy=3, anchor='start', size=9.5, fill=G, weight=700)
    f.text(pts[3][0], pts[3][1], ['z', up('3')], dx=0, dy=-6, size=9.5, fill=G, weight=700)
    f.text(pts[6][0], pts[6][1], ['z', up('6')], dx=-6, dy=-2, anchor='end', size=9.5, fill=CO, weight=700)
    f.text(1, 0, '1', dx=0, dy=11, size=9)
    f.ptext(182, 66, ['(r e', up('i' + THETA), ')', up('n')], size=9.4, weight=700)
    f.ptext(182, 84, ['= r', up('n'), ' e', up('in' + THETA)], size=9.4, weight=700)
    f.ptext(110, 146, 'a power multiplies the angle by n', size=8.8)
    return f.svg()

def fig_spiral():
    """The path of e^(kt) for k = 0.12 + i: a spiral that winds outward."""
    f = PFig(80, 74, 23)
    f.axes(-2.9, 3.0, -2.75, 2.85, ticks=False)
    f.circle(0, 0, 1, stroke=LG, w=1.2, dash='3 2')
    a, b, tmax = 0.12, 1.0, 7.6
    def pos(t): return (math.exp(a * t) * math.cos(b * t), math.exp(a * t) * math.sin(b * t))
    f.path([pos(tmax * k / 90) for k in range(91)], stroke=G, w=1.8)
    x, y = pos(tmax); vx, vy = a * x - b * y, a * y + b * x
    f.arrow(x, y, x + 0.45 * vx, y + 0.45 * vy, stroke=GO, w=1.6)
    f.dot(1, 0, rad=2.4, fill=TX); f.dot(x, y, fill=CO)
    f.text(1, 0, '1', dx=0, dy=11, size=9)
    f.text(x, y, ['e', up('kt')], dx=8, dy=-4, anchor='start', size=10, fill=CO, weight=700)
    f.ptext(184, 54, 'k = a + bi', size=9.4, weight=700)
    f.ptext(184, 72, ['length e', up('at')], size=9, weight=700)
    f.ptext(184, 88, 'angle bt', size=9, weight=700)
    f.ptext(110, 146, 'a complex rate grows and turns at once', size=8.8)
    return f.svg()

FIGS = {'arc': fig_arc, 'small': fig_small, 'vel': fig_vel, 'steps': fig_steps, 'rule': fig_rule,
        'euler': fig_euler, 'powers': fig_powers, 'spiral': fig_spiral}

USED = []          # every number placeholder that was filled: (kind, expression, decimals, printed text)
PH = re.compile(r'\[\[(D|T|X|XT|C|A):([^\[\]:]+?)(?::(\d+))?\]\]')

def _one(m):
    kind, expr, d = m.group(1), m.group(2).strip(), m.group(3)
    if kind in ('D', 'T'):
        assert d is not None, ('decimals missing', m.group(0))
        out = (D if kind == 'D' else T)(expr, int(d))
    else:
        assert d is None, ('no decimals for this kind', m.group(0))
        out = X(expr) if kind == 'X' else XT(expr) if kind == 'XT' else C(expr) if kind == 'C' else '%.12g' % (lambda v: 0.0 if abs(v) < 1e-15 else v)(num(expr))     # rounding noise in a value that is exactly 0 is not stored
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
