#!/usr/bin/env python3
"""Generated parts of Number Theory 3.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the three templates body_top.tpl.html, tabs_a.tpl.html and tabs_b.tpl.html and writes body_top.html,
  tabs_a.html and tabs_b.html, the parts that assemble.py reads. It fills in
    [[FIG:name]]        one of the twelve cheat-sheet figures (220 x 150), drawn below
    [[EUCLID:a,b]]      the division lines of Euclid's algorithm for a and b
    [[SOLVED:a,b]]      the same lines, each solved for its remainder
    [[BACKSUB:a,b]]     the back-substitution chain that ends in the gcd as a combination of a and b
    [[XTABLE:a,b]]      the extended Euclidean table, one checked row per line
  so those numbers are computed from the two starting numbers and are never typed by hand.
  Edit text in the .tpl.html files and a figure here, then run assemble.py and verify.py."""
import os, re
from nt3 import euclid, xtable, bezout, euclid_tex, solved_tex, backsub_tex, xtable_html

G, GL, GO, GP, GT, BR, BB, BD, CO, TX, LG = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#8B6914', '#8B5E3C', '#F1E6DC', '#42260D', '#BC6C26', '#4A4A4A', '#C9C1B2'
RD, RL, RS = '#B71C1C', '#FFE3E3', '#C62828'
MIN, DOT, NMID, TIMES, CHECK, DIV = '&#8722;', '&#183;', '&#8740;', '&#215;', '&#10003;', '&#247;'
def r(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
def t(x, y, s, size=9, fill=TX, anchor='middle', bold=False):
    return '<text x="%s" y="%s" font-size="%s"%s fill="%s" text-anchor="%s">%s</text>' % (r(x), r(y), size, ' font-weight="700"' if bold else '', fill, anchor, s)
def rect(x, y, w, h, fill, stroke, sw=1.2, rx=0):
    return '<rect x="%s" y="%s" width="%s" height="%s"%s fill="%s" stroke="%s" stroke-width="%s"/>' % (r(x), r(y), r(w), r(h), ' rx="%s"' % rx if rx else '', fill, stroke, sw)
def n(v):
    """A number with a real minus sign."""
    return (MIN + str(-v)) if v < 0 else str(v)
def pair(x, y):
    return '(%s, %s)' % (n(x), n(y))
def comb(a, x, b, y):
    """252(-2) + 105(5)"""
    return '%d(%s) + %d(%s)' % (a, n(x), b, n(y))

A0, B0 = 252, 105                         # the running pair of the series
g0, x0, y0 = bezout(A0, B0)               # 21, -2, 5
F = {}

# 1. a linear combination, as bars: one 15 with two 6s taken away leaves 3
u = 12                                     # pixels per unit
F['combo'] = (t(110, 20, '%s = %d' % (comb(6, -2, 15, 1), 6 * -2 + 15), 12, G, bold=True)
    + rect(20, 34, 15 * u, 24, GL, G) + t(20 + 15 * u / 2, 50, '15', 11, G, bold=True)
    + rect(20, 64, 6 * u, 24, GP, GO) + t(20 + 3 * u, 80, '6', 11, GT, bold=True)
    + rect(20 + 6 * u, 64, 6 * u, 24, GP, GO) + t(20 + 9 * u, 80, '6', 11, GT, bold=True)
    + rect(20 + 12 * u, 64, 3 * u, 24, GO, BR, 1.4) + t(20 + 13.5 * u, 80, '3', 11, BD, bold=True)
    + t(110, 110, 'one 15, take away two 6s:', 8.5, TX) + t(110, 124, '3 is left', 9.5, BD, bold=True)
    + t(110, 140, 'a coefficient can be negative', 8, GT))

# 2. the values of 6x + 15y are multiples of 3
m = t(110, 18, 'values of 6x + 15y', 10.5, G, bold=True)
for i in range(13):
    hit = (i % 3 == 0)
    m += rect(7 + 16 * i, 28, 14, 20, GL if hit else 'white', G if hit else LG, 1.1, 4) + t(14 + 16 * i, 42, i, 8.5, G if hit else TX, bold=hit)
m += (t(110, 66, 'only multiples of 3 = gcd(6, 15)', 9, G, bold=True)
    + rect(30, 78, 160, 40, RL, RS, 1.2, 6) + t(110, 95, '6x + 15y = 4', 10.5, RD, bold=True) + t(110, 110, 'no integer solution', 8.5, RD)
    + t(110, 136, '3 does not divide 4', 8.5, TX))
F['multiples'] = m

# 3. Bezout's identity for the running pair
F['bezout'] = (t(110, 22, 'ax + by = gcd(a, b)', 12, G, bold=True)
    + rect(14, 36, 192, 46, GP, GO, 1.4, 8)
    + t(110, 56, '%s = %d' % (comb(A0, x0, B0, y0), g0), 12.5, BD, bold=True)
    + t(110, 73, '%s + %s = %d' % (n(A0 * x0), n(B0 * y0), g0), 9, GT)
    + t(110, 104, 'gcd(%d, %d) = %d' % (A0, B0, g0), 10, G, bold=True)
    + t(110, 124, 'the GCD is built from a and b', 8.5, TX) + t(110, 138, 'x and y are integers', 8.5, TX))

# 4. the reachable numbers are exactly the multiples of the gcd
e = t(110, 17, '%dx + %dy reaches' % (A0, B0), 9.5, TX)
for i, k in enumerate(range(-1, 5)):
    e += rect(11 + 33 * i, 25, 30, 22, GL, G, 1.1, 5) + t(26 + 33 * i, 40, n(k * g0), 10, G, bold=True)
e += (t(110, 64, 'exactly the multiples of %d' % g0, 10, G, bold=True)
    + rect(14, 76, 92, 44, GL, G, 1.2, 6) + t(60, 93, 'c = 63', 10.5, G, bold=True) + t(60, 109, 'yes: 63 = %d%s%d' % (63 // g0, DOT, g0), 8.5, G)
    + rect(114, 76, 92, 44, RL, RS, 1.2, 6) + t(160, 93, 'c = 50', 10.5, RD, bold=True) + t(160, 109, 'no: %d %s 50' % (g0, NMID), 8.5, RD)
    + t(110, 139, 'the test: does gcd(a, b) divide c?', 8.5, TX))
F['exactly'] = e

# 5. back-substitution for the running pair
L0 = euclid(A0, B0)                         # 252 = 2(105) + 42, 105 = 2(42) + 21, 42 = 2(21) + 0
(_, _, q1, r1), (_, _, q2, r2) = L0[0], L0[1]
F['backsub'] = (t(18, 24, '%d = %d %s %d%s%d' % (r2, B0, MIN, q2, DOT, r1), 11.5, G, 'start', True)
    + t(204, 40, 'replace %d' % r1, 8, GT, 'end')
    + t(30, 56, '= %d %s %d%s(%d %s %d%s%d)' % (B0, MIN, q2, DOT, A0, MIN, q1, DOT, B0), 11.5, TX, 'start', True)
    + t(204, 72, 'collect', 8, GT, 'end')
    + t(30, 88, '= %d%s%d %s %d%s%d' % (y0, DOT, B0, MIN, -x0, DOT, A0), 11.5, G, 'start', True)
    + rect(50, 100, 120, 26, GP, GO, 1.4, 7) + t(110, 117, 'x = %s,  y = %s' % (n(x0), n(y0)), 11.5, BD, bold=True)
    + t(110, 142, 'read the division lines backwards', 8.5, TX))

# 6. the extended Euclidean table for the running pair
tb = ''
cols = [('q', 40), ('r', 85), ('x', 130), ('y', 175)]
tb += rect(17, 5, 180, 18, G, G, 1)
for name, cx in cols:
    tb += t(cx, 18, name, 10, 'white', bold=True)
rows0 = xtable(A0, B0)
for i, (k, rk, qk, xk, yk) in enumerate(rows0):
    y = 23 + 18 * i
    ans, zero = (i == len(rows0) - 2), (rk == 0)
    fill, stroke, col = (GP, GO, BD) if ans else (('#F4F1EA', LG, '#8A8A8A') if zero else ('white', LG, TX))
    tb += rect(17, y, 180, 18, fill, stroke, 1.4 if ans else 0.8)
    for val, (name, cx) in zip((qk, rk, xk, yk), cols):
        if val is not None:
            tb += t(cx, y + 13, n(val), 10, col, bold=ans or name == 'r')
tb += t(110, 128, 'the row above the 0:', 8.5, TX) + t(110, 142, '%s = %d' % (comb(A0, x0, B0, y0), g0), 9.5, BD, bold=True)
F['table'] = tb

# 7. the row rule, on rows 0, 1 and 2 of the same table
(_, ra, _, xa, ya), (_, rb, qb, xb, yb), (_, rc, _, xc, yc) = rows0[0], rows0[1], rows0[2]
rr = t(110, 15, 'new row = row two above', 9.5, G, bold=True) + t(110, 28, '%s q %s (row above)' % (MIN, DOT), 9.5, G, bold=True)
for (vals, y, gold) in (((ra, xa, ya), 36, False), ((rb, xb, yb), 58, False), ((rc, xc, yc), 84, True)):
    for val, x, w in zip(vals, (36, 92, 134), (56, 42, 42)):
        rr += rect(x, y, w, 20, GP if gold else 'white', GO if gold else LG, 1.3 if gold else 0.9) + t(x + w / 2, y + 14, n(val), 10.5, BD if gold else TX, bold=True)
rr += t(182, 72, 'q = %d' % qb, 9, GT, 'start', True)
rr += (t(110, 122, '%d = %d %s %d%s%d' % (rc, ra, MIN, qb, DOT, rb), 8.5, TX)
    + t(110, 136, '%s = %s %s %d%s%s,   %s = %s %s %d%s%s' % (n(xc), n(xa), MIN, qb, DOT, n(xb), n(yc), n(ya), MIN, qb, DOT, n(yb)), 8.5, TX))
F['rowrule'] = rr

# 8. check by substituting, and the cost
F['check'] = (t(110, 19, 'check by substituting', 10, G, bold=True)
    + t(110, 42, comb(A0, x0, B0, y0), 12, BD, bold=True) + t(110, 60, '= %s + %s' % (n(A0 * x0), n(B0 * y0)), 11, TX)
    + rect(72, 68, 76, 24, GL, G, 1.2, 6) + t(110, 85, '= %d %s' % (g0, CHECK), 12, G, bold=True)
    + t(110, 116, 'same division lines as Euclid:', 8.5, TX) + t(110, 131, 'at most 5 lines per digit', 9, GT, bold=True))

# 9. solve for the gcd, then scale
kk = 63 // g0
F['solvable'] = (t(110, 16, 'goal: %dx + %dy = 63' % (A0, B0), 11, G, bold=True)
    + t(110, 32, 'start: %s = %d' % (comb(A0, x0, B0, y0), g0), 8.5, TX)
    + t(110, 45, '63 = %d%s%d, so multiply both sides by %d' % (kk, DOT, g0, kk), 8.5, TX)
    + rect(18, 53, 70, 24, GL, G, 1.2, 6) + t(53, 69, pair(x0, y0), 10.5, G, bold=True)
    + t(110, 69, '%s %d' % (TIMES, kk), 10, GT, bold=True)
    + rect(132, 53, 70, 24, GP, GO, 1.2, 6) + t(167, 69, pair(kk * x0, kk * y0), 10.5, BD, bold=True)
    + rect(14, 86, 192, 26, GP, GO, 1.4, 8) + t(110, 103, '%s = 63' % comb(A0, kk * x0, B0, kk * y0), 11, BD, bold=True)
    + t(110, 127, 'target not a multiple of %d:' % g0, 8.5, TX) + t(110, 140, 'no solution', 9, GT, bold=True))

# 10. the family of solutions
sx, sy = B0 // g0, A0 // g0                 # 5 and 12
fm = t(110, 16, '%dx + %dy = %d' % (A0, B0, g0), 11, G, bold=True)
for i, tt in enumerate((-1, 0, 1, 2)):
    known = (tt == 0)
    fm += rect(8 + 52 * i, 26, 48, 22, GP if known else GL, GO if known else G, 1.3 if known else 1.1, 5) + t(32 + 52 * i, 41, pair(x0 + sx * tt, y0 - sy * tt), 9, BD if known else G, bold=True)
fm += (t(110, 66, 'each step: x + %d,  y %s %d' % (sx, MIN, sy), 9.5, GT, bold=True)
    + t(110, 84, '%d = %d %s %d and %d = %d %s %d' % (sx, B0, DIV, g0, sy, A0, DIV, g0), 8.5, TX)
    + t(110, 108, 'x = %s + %dt' % (n(x0), sx), 10.5, BD, bold=True) + t(110, 124, 'y = %d %s %dt' % (y0, MIN, sy), 10.5, BD, bold=True)
    + t(110, 141, 't is any integer', 8, TX))
F['family'] = fm

# 11. Euclid's lemma, with an example and a non-example
F['lemma'] = (t(110, 17, 'a | bc  and  gcd(a, b) = 1', 10.5, G, bold=True) + t(110, 32, 'then  a | c', 10.5, G, bold=True)
    + rect(14, 42, 192, 40, GL, G, 1.2, 6) + t(110, 58, '5 | 3%s10 and gcd(5, 3) = 1' % DOT, 9.5, G, bold=True) + t(110, 73, 'so 5 | 10', 9.5, G)
    + rect(14, 90, 192, 50, RL, RS, 1.2, 6) + t(110, 106, '6 | 4%s9, but 6 %s 4 and 6 %s 9' % (DOT, NMID, NMID), 9.5, RD, bold=True)
    + t(110, 121, 'gcd(6, 4) = 2, so the lemma', 8.5, RD) + t(110, 133, 'does not apply', 8.5, RD))

# 12. preview of Sheet 5: an inverse from a Bezout pair
gi, yi, xi = bezout(60, 17)                 # 60(2) + 17(-7) = 1
inv = xi % 60
F['inverse'] = (t(110, 18, '%s = %d' % (comb(17, xi, 60, yi), gi), 11.5, G, bold=True)
    + t(110, 38, 'so 17%s(%s) leaves remainder 1' % (DOT, n(xi)), 8.5, TX) + t(110, 50, 'when it is divided by 60', 8.5, TX)
    + t(110, 72, '%s + 60 = %d' % (n(xi), inv), 10.5, GT, bold=True)
    + rect(14, 84, 192, 30, GP, GO, 1.4, 8) + t(110, 103, '17%s%d = %d = %d%s60 + 1' % (DOT, inv, 17 * inv, 17 * inv // 60, DOT), 10.5, BD, bold=True)
    + t(110, 134, '%d undoes multiplying by 17, modulo 60' % inv, 8.5, TX))

HERE = os.path.dirname(os.path.abspath(__file__))
def expand(text, name):
    figs = re.findall(r'\[\[FIG:(\w+)\]\]', text)
    text = re.sub(r'\[\[FIG:(\w+)\]\]', lambda mm: '\n' + ' ' * 16 + F[mm.group(1)] + '\n' + ' ' * 12, text)
    count = [0]
    def block(mm):
        count[0] += 1
        indent, kind, a, b = mm.group(1), mm.group(2), int(mm.group(3)), int(mm.group(4))
        if kind == 'XTABLE':
            return xtable_html(a, b, indent)
        if kind == 'BACKSUB':        # the chain carries bold and color marks: the reader's switch for them sits above it
            return indent + '<!--marks-toggle-->\n' + indent + backsub_tex(a, b)
        return indent + {'EUCLID': euclid_tex, 'SOLVED': solved_tex}[kind](a, b)
    text = re.sub(r'^([ \t]*)\[\[(EUCLID|SOLVED|BACKSUB|XTABLE):(\d+),(\d+)\]\][ \t]*$', block, text, flags=re.M)
    assert '[[' not in text, ('unknown marker in ' + name, re.findall(r'\[\[[^\]]*\]\]', text)[:3])
    return text, figs, count[0]

def main():
    used, blocks = [], 0
    for stem in ('body_top', 'tabs_a', 'tabs_b'):
        src = os.path.join(HERE, stem + '.tpl.html')
        with open(src, encoding='utf-8') as f:
            text, figs, k = expand(f.read(), stem)
        used += figs; blocks += k
        with open(os.path.join(HERE, stem + '.html'), 'w', encoding='utf-8') as f:
            f.write(text)
    assert sorted(used) == sorted(F), (used, list(F))
    return len(used), blocks

if __name__ == '__main__':
    print('wrote body_top.html, tabs_a.html and tabs_b.html: %d figures, %d generated blocks' % main())
