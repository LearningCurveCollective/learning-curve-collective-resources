#!/usr/bin/env python3
"""The twelve cheat-sheet figures of Sheet 2 (220 x 150 each).

Usage: python3 -B cheat_figures.py
  Reads body_top.tpl.html (the cheat sheet with a [[FIG:name]] marker in each figure box) and writes
  body_top.html, the part that assemble.py reads. Edit cheat-sheet text in body_top.tpl.html and a
  figure here, then run this, assemble.py and verify.py (verify.py reads every figure label)."""
G, GL, GO, GP, GT, BR, BB, BD, CO, TX, LG = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#8B6914', '#8B5E3C', '#F1E6DC', '#42260D', '#BC6C26', '#4A4A4A', '#C9C1B2'
def t(x, y, s, size=9, fill=TX, anchor='middle', bold=False):
    return '<text x="%s" y="%s" font-size="%s"%s fill="%s" text-anchor="%s">%s</text>' % (r(x), r(y), size, ' font-weight="700"' if bold else '', fill, anchor, s)
def r(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
def rect(x, y, w, h, fill, stroke, sw=1.2, rx=0):
    return '<rect x="%s" y="%s" width="%s" height="%s"%s fill="%s" stroke="%s" stroke-width="%s"/>' % (r(x), r(y), r(w), r(h), ' rx="%s"' % rx if rx else '', fill, stroke, sw)
def chips(vals, y, common, g, x0=16, w=28, step=32, h=22):
    out = []
    for i, v in enumerate(vals):
        x = x0 + i * step
        if v == g: f, s, c, b = GO, BR, BD, True
        elif v in common: f, s, c, b = GL, G, G, True
        else: f, s, c, b = 'white', LG, TX, False
        out.append(rect(x, y, w, h, f, s, 1.2, 5) + t(x + w / 2, y + 15, v, 10.5, c, bold=b))
    return ''.join(out)
F = {}
F['divisors'] = (t(16, 24, 'divisors of 12', 9, TX, 'start') + chips([1, 2, 3, 4, 6, 12], 30, {1, 2, 3, 6}, 6)
    + t(16, 74, 'divisors of 18', 9, TX, 'start') + chips([1, 2, 3, 6, 9, 18], 80, {1, 2, 3, 6}, 6)
    + t(110, 124, 'common divisors: 1, 2, 3, 6', 9.5, G, bold=True) + t(110, 139, 'the greatest one is 6', 8.5, GT))
bars = t(110, 22, 'gcd(12, 18) = 6', 12, G, bold=True)
for n, y, lab in ((2, 38, '12'), (3, 76, '18')):
    bars += t(28, y + 16, lab, 10.5, BD, 'end', True)
    for i in range(n):
        bars += rect(34 + 54 * i, y, 54, 24, GL, G) + t(34 + 54 * i + 27, y + 16, '6', 11, G, bold=True)
bars += t(110, 122, '6 is the longest piece that', 8.5, TX) + t(110, 135, 'measures both exactly', 8.5, TX)
F['gcdbars'] = bars
F['coprime'] = (t(110, 20, 'gcd(8, 15) = 1', 12, G, bold=True) + t(16, 38, 'divisors of 8', 9, TX, 'start') + chips([1, 2, 4, 8], 43, {1}, 1)
    + t(16, 84, 'divisors of 15', 9, TX, 'start') + chips([1, 3, 5, 15], 89, {1}, 1) + t(110, 131, 'only 1 is shared, so 8 and 15 are coprime', 8.5, TX)
    + t(110, 143, '(neither number is prime)', 8, GT))
rows = [('gcd(a, b) = gcd(b, a)', GL, G, G), ('gcd(&#8722;48, 18) = gcd(48, 18) = 6', GP, GO, GT), ('gcd(9, 0) = 9', BB, BR, BD), ('gcd(0, 0) is not defined', '#F4F1EA', LG, TX)]
F['special'] = ''.join(rect(14, 10 + 34 * i, 192, 26, f, s, 1.2, 6) + t(110, 27 + 34 * i, txt, 10.5, c, bold=True) for i, (txt, f, s, c) in enumerate(rows))
tb = t(110, 16, '252 = 2&#178;&#183;3&#178;&#183;7', 10.5, G, bold=True) + t(110, 31, '105 = 3&#183;5&#183;7', 10.5, CO, bold=True)
labels = ['prime', 'in 252', 'in 105', 'smaller']; data = [[2, 3, 5, 7], [2, 2, 0, 1], [0, 1, 1, 1], [0, 1, 0, 1]]
for ri in range(4):
    y = 40 + 20 * ri
    fill = GL if ri == 0 else (GP if ri == 3 else 'white'); stroke = G if ri == 0 else (GO if ri == 3 else LG)
    tb += rect(14, y, 60, 20, fill, stroke, 1) + t(44, y + 14, labels[ri], 9, G if ri == 0 else (GT if ri == 3 else TX), bold=(ri in (0, 3)))
    for ci in range(4):
        x = 74 + 33 * ci
        tb += rect(x, y, 33, 20, fill, stroke, 1) + t(x + 16.5, y + 14, data[ri][ci], 10.5, G if ri == 0 else (GT if ri == 3 else TX), bold=(ri in (0, 3)))
tb += t(110, 140, 'gcd = 3&#183;7 = 21', 11.5, BD, bold=True)
F['factor'] = tb
s = 196 / 252.0; x0 = 12
st = t(110, 22, '252 = 2&#183;105 + 42', 12, G, bold=True)
xs = [x0, x0 + 105 * s, x0 + 210 * s, x0 + 252 * s]
for i, lab in enumerate(['105', '105', '42']):
    f, sk, c = (GL, G, G) if i < 2 else (GP, GO, GT)
    st += rect(xs[i], 36, xs[i + 1] - xs[i], 30, f, sk, 1.2 if i < 2 else 1.4) + t((xs[i] + xs[i + 1]) / 2, 55, lab, 11, c, bold=True)
st += t(110, 92, 'gcd(252, 105) = gcd(105, 42)', 10.5, G, bold=True) + t(110, 116, 'replace the pair (a, b) by (b, r)', 8.5, TX) + t(110, 130, 'the common divisors stay the same', 8.5, TX)
F['step'] = st
al = ''
lines = [(252, 2, 105, 42), (105, 2, 42, 21), (42, 2, 21, 0)]
for i, (a, q, b, rr) in enumerate(lines):
    y = 34 + 26 * i
    if rr == 21: al += '<circle cx="158" cy="%d" r="12" fill="%s" stroke="%s" stroke-width="1.2"/>' % (y - 4, GP, GO)
    al += (t(58, y, a, 12.5, G, 'end', True) + t(68, y, '=', 12.5, TX) + t(80, y, q, 12.5, TX) + t(90, y, '&#183;', 12.5, TX) + t(122, y, b, 12.5, G, 'end', True)
           + t(134, y, '+', 12.5, TX) + t(158, y, rr, 12.5, CO if rr else TX, bold=True))
al += t(110, 118, 'the last nonzero remainder is the GCD', 8.5, TX) + t(110, 136, 'gcd(252, 105) = 21', 11.5, BD, bold=True)
F['algo'] = al
s = 200 / 252.0; X, Y = 10, 28; B, M, S = 105 * s, 42 * s, 21 * s
rc = t(110, 18, 'a 252 by 105 rectangle', 9.5, TX)
for i in range(2): rc += rect(X + B * i, Y, B, B, GL, G) + t(X + B * i + B / 2, Y + B / 2 + 4, '105', 12, G, bold=True)
for i in range(2): rc += rect(X + 2 * B, Y + M * i, M, M, GP, GO) + t(X + 2 * B + M / 2, Y + M * i + M / 2 + 3, '42', 9, GT, bold=True)
for i in range(2): rc += rect(X + 2 * B + S * i, Y + 2 * M, S, S, BB, BR) + t(X + 2 * B + S * i + S / 2, Y + 2 * M + S / 2 + 2.5, '21', 7, BD, bold=True)
rc += t(110, 128, 'cut off the largest square, then repeat', 8.5, TX) + t(110, 142, 'last square: side 21 = gcd', 9.5, BD, bold=True)
F['rect'] = rc
sp = ''
for i, (v, lab) in enumerate([(105, 'r&#8321; = 105'), (42, 'r&#8322; = 42'), (21, 'r&#8323; = 21'), (0, 'r&#8324; = 0, stop')]):
    y = 14 + 26 * i; L = v * 120 / 105.0
    if v: sp += rect(12, y, L, 16, GL if i == 0 else (GP if i < 3 else 'white'), G if i == 0 else GO)
    else: sp += '<line x1="12" y1="%d" x2="12" y2="%d" stroke="%s" stroke-width="3"/>' % (y, y + 16, '#C62828')
    sp += t(12 + L + 8, y + 12, lab, 10, G if i == 0 else (GT if v else '#C62828'), 'start', True)
sp += t(110, 128, 'each remainder is smaller than the last,', 8.5, TX) + t(110, 141, 'so the list has to reach 0', 8.5, TX)
F['stops'] = sp
ch = ''
for i, txt in enumerate(['gcd(252, 105)', '= gcd(105, 42)', '= gcd(42, 21)', '= gcd(21, 0)']):
    ch += t(110, 24 + 24 * i, txt, 11.5, G if i == 0 else TX, bold=(i == 0))
ch += rect(74, 108, 72, 28, GP, GO, 1.4, 6) + t(110, 127, '= 21', 13, GT, bold=True)
F['chain'] = ch
spd = t(110, 18, 'two 20-digit numbers', 10, BD, bold=True)
spd += rect(10, 28, 96, 62, GL, G, 1.2, 6) + t(58, 46, 'Euclid', 10.5, G, bold=True) + t(58, 62, 'at most', 9, G) + t(58, 80, '100 lines', 12, G, bold=True)
spd += rect(114, 28, 96, 62, '#FFE3E3', '#C62828', 1.2, 6) + t(162, 46, 'Trial division', 10.5, '#B71C1C', bold=True) + t(162, 62, 'up to about', 9, '#B71C1C') + t(162, 80, '10&#185;&#8304; tests', 12, '#B71C1C', bold=True)
spd += t(110, 112, 'two more digits in each number:', 8.5, TX) + t(110, 126, 'Euclid +10 lines at most,', 8.5, G, bold=True) + t(110, 139, 'trial division about 10 times the work', 8.5, '#B71C1C', bold=True)
F['speed'] = spd
vn = ('<circle cx="82" cy="72" r="46" fill="%s" fill-opacity="0.75" stroke="%s" stroke-width="1.3"/><circle cx="138" cy="72" r="46" fill="%s" fill-opacity="0.75" stroke="%s" stroke-width="1.3"/>' % (GL, G, GP, GO))
vn += t(62, 16, '252', 11, G, bold=True) + t(158, 16, '105', 11, GT, bold=True)
vn += t(60, 76, '2&#183;2&#183;3', 11, G, bold=True) + t(110, 76, '3&#183;7', 12, BD, bold=True) + t(162, 76, '5', 11, GT, bold=True)
vn += t(110, 133, 'shared part: 3&#183;7 = 21 (gcd)', 8.5, BD, bold=True) + t(110, 146, 'everything: 2&#183;2&#183;3&#183;3&#183;7&#183;5 = 1260 (lcm)', 8.5, TX)
F['venn'] = vn

import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
tpl = open(os.path.join(HERE, 'body_top.tpl.html'), encoding='utf-8').read()
names = re.findall(r'\[\[FIG:(\w+)\]\]', tpl)
assert sorted(names) == sorted(F), (names, list(F))
out = re.sub(r'\[\[FIG:(\w+)\]\]', lambda m: '\n' + ' ' * 16 + F[m.group(1)] + '\n' + ' ' * 12, tpl)
with open(os.path.join(HERE, 'body_top.html'), 'w', encoding='utf-8') as f:
    f.write(out)
print('wrote body_top.html with %d figures' % len(names))
