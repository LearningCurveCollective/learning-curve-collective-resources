#!/usr/bin/env python3
"""Generated parts of Number Theory 8.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the three templates body_top.tpl.html, tabs_a.tpl.html and tabs_b.tpl.html and writes body_top.html,
  tabs_a.html and tabs_b.html, the parts that assemble.py reads. It fills in
    [[FIG:name]]            one of the twelve cheat-sheet figures (220 x 150), drawn below
    [[PHI:n]]               phi(n), the number of units modulo n
    [[UNITS:n]]             the units modulo n, separated by commas
    [[PF:n]]                the prime-power form of n, as printed inside math (2^2 \\cdot 3 \\cdot 5)
    [[GCD:a,b]] [[LCM:a,b]] the greatest common divisor and the least common multiple
    [[MOD:x,n]]             the remainder of x on division by n
    [[QR:x,n]]              the division x = q * n + r, printed as q \\cdot n + r
    [[INV:a,n]]             the inverse of a modulo n, from 1 to n - 1
    [[POW:a,e,n]]           a^e reduced modulo n
    [[VAL:a,e]]             the integer a^e, with separators from five digits on
    [[CRT:a,m,b,n]]         the smallest x >= 0 with x = a (mod m) and x = b (mod n)
    [[CRT3:a,m,b,n,c,k]]    the same for three congruences
    [[CLASS:a,m,N]]         the numbers from 0 to N - 1 that are congruent to a modulo m
    [[CLREM:a,m,N,k]]       the remainders of those numbers modulo k, in the same order
    [[BLOCKU:m,n]]          the number n * n' (1 modulo m, 0 modulo n), n' the inverse of n modulo m
    [[BLOCKV:m,n]]          the number m * m' (0 modulo m, 1 modulo n), m' the inverse of m modulo n
    [[SOLS:x,N,lo,hi]]      the numbers x + N * k for k = lo, ..., hi
    [[WALK:m,n]]            (on its own line) the numbers 0 to lcm(m, n) - 1 with their remainders modulo m and modulo n
    [[GRID:m,n]]            (on its own line) the grid of remainders: row x mod m, column x mod n
    [[UGRID:m,n]]           (on its own line) the same grid with the units modulo m * n marked
    [[FORMULA:a,m,b,n,..]]  (on its own line) the table for the formula with several moduli
  so those numbers are computed and are never typed by hand.
  Edit text in the .tpl.html files and a figure here, then run assemble.py and verify.py."""
import math, os, re
from nt8 import (gcd, lcm, is_prime, coprimes, phi, factorization, big, pf_tex, qr, inv, crt, crt_many, cls, block_u, block_v,
                 formula_rows, walk_table, grid_table, formula_table)

G, GL, GO, GP, GT, BR, BB, BD, CO, TX, LG = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#8B6914', '#8B5E3C', '#F1E6DC', '#42260D', '#BC6C26', '#4A4A4A', '#C9C1B2'
RD, RL, RS = '#B71C1C', '#FFE3E3', '#C62828'
GREY = '#9A9A9A'
MIN, DOT, TIMES, CHECK, CROSS, PHI, NE, GE, EQV, NEQV, ARROW, NMID = '&#8722;', '&#183;', '&#215;', '&#10003;', '&#10007;', '&#966;', '&#8800;', '&#8805;', '&#8801;', '&#8802;', '&#8594;', '&#8740;'
def r(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
def up(s):
    """A raised part of a figure label (an exponent). Use inside S()."""
    return ('sup', str(s))
def dn(s):
    """A lowered part of a figure label (a subscript). Use inside S()."""
    return ('sub', str(s))
def S(*parts):
    """One figure label from plain parts and raised or lowered parts: S('2', up(6), ' = 64') draws 2 with the exponent 6.
    The whole label must go through one call, so the baseline is back in place for the text that follows."""
    out, shift = '', 0
    for p in parts:
        if isinstance(p, tuple):
            d = -4 if p[0] == 'sup' else 3
            out += '<tspan dy="%s" font-size="72%%">%s</tspan>' % (d - shift, p[1])
            shift = d
        elif shift:
            out += '<tspan dy="%s">%s</tspan>' % (-shift, p)
            shift = 0
        else:
            out += str(p)
    return out
def t(x, y, s, size=9, fill=TX, anchor='middle', bold=False):
    return '<text x="%s" y="%s" font-size="%s"%s fill="%s" text-anchor="%s">%s</text>' % (r(x), r(y), size, ' font-weight="700"' if bold else '', fill, anchor, s)
def rect(x, y, w, h, fill, stroke, sw=1.2, rx=0):
    return '<rect x="%s" y="%s" width="%s" height="%s"%s fill="%s" stroke="%s" stroke-width="%s"/>' % (r(x), r(y), r(w), r(h), ' rx="%s"' % rx if rx else '', fill, stroke, sw)
def line(x1, y1, x2, y2, stroke=LG, sw=1.2):
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>' % (r(x1), r(y1), r(x2), r(y2), stroke, sw)
def circ(x, y, rad, fill, stroke, sw=1.2):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (r(x), r(y), r(rad), fill, stroke, sw)
def tri(x, y, ang, size, fill):
    """A small arrowhead at (x, y) that points in the direction ang (radians, screen coordinates)."""
    pts = [(x + size * math.cos(ang), y + size * math.sin(ang)),
           (x + size * 0.8 * math.cos(ang + 2.5), y + size * 0.8 * math.sin(ang + 2.5)),
           (x + size * 0.8 * math.cos(ang - 2.5), y + size * 0.8 * math.sin(ang - 2.5))]
    return '<polygon points="%s" fill="%s"/>' % (' '.join('%s,%s' % (r(round(px, 1)), r(round(py, 1))) for px, py in pts), fill)
def J(L):
    return ', '.join(str(v) for v in L)

F = {}
UNIT = (GL, G, G)                 # fill, stroke, text colour of a highlighted cell
OUT = ('white', LG, GREY)         # a plain cell
PLAIN = ('white', LG, TX)         # a plain cell with dark text
WARN = (RL, RS, RD)
GOLD = (GP, GO, GT)
EMPTY = ('#EFEAE2', LG, GREY)     # a cell that no number reaches
def strip(nums, x0, y0, w, h, size, style):
    """A row of numbered cells; style(i, a) gives (fill, stroke, text colour) for the i-th cell, which holds a."""
    s, cw = '', w / len(nums)
    for i, a in enumerate(nums):
        fill, stroke, col = style(i, a)
        s += rect(x0 + cw * i + 0.8, y0, cw - 1.6, h, fill, stroke, 1.1, 3) + t(x0 + cw * i + cw / 2, y0 + h - (h - size) / 2 - 1.5, a, size, col, bold=fill != 'white')
    return s
def grid_fig(m, n, x0, y0, cw, ch, size, style, head=8):
    """The grid of remainders as a figure: row r = x mod m, column s = x mod n. style(r, s, x) gives the cell colours;
    x is None for a pair of remainders that no number has."""
    out = ''
    for s_ in range(n):
        out += t(x0 + cw * s_ + cw / 2, y0 - 4, s_, head, BD, bold=True)
    for r_ in range(m):
        out += t(x0 - 7, y0 + ch * r_ + ch / 2 + size / 2 - 1.5, r_, head, BD, bold=True)
        for s_ in range(n):
            x = crt(r_, m, s_, n)
            fill, stroke, col = style(r_, s_, x)
            out += rect(x0 + cw * s_ + 0.8, y0 + ch * r_ + 0.8, cw - 1.6, ch - 1.6, fill, stroke, 1.1, 3)
            if x is not None:
                out += t(x0 + cw * s_ + cw / 2, y0 + ch * r_ + ch / 2 + size / 2 - 1.5, x, size, col, bold=fill != 'white')
    return out

# 1. two remainders name one number: the grid for 3 and 5
M1, N1, A1, B1 = 3, 5, 2, 3
X1 = crt(A1, M1, B1, N1)
assert gcd(M1, N1) == 1 and sorted(crt(r_, M1, s_, N1) for r_ in range(M1) for s_ in range(N1)) == list(range(M1 * N1))
F['grid'] = (t(110, 12, 'row: x mod %d. column: x mod %d' % (M1, N1), 9.2, G, bold=True)
    + grid_fig(M1, N1, 46, 28, 30, 22, 10, lambda r_, s_, x: GOLD if x == X1 else PLAIN)
    + rect(18, 100, 184, 22, GL, G, 1.2, 6) + t(110, 115, '%d numbers, %d cells: one in each' % (M1 * N1, M1 * N1), 9.2, G, bold=True)
    + t(110, 138, 'only %d has the remainders %d and %d' % (X1, A1, B1), 8.8, TX, bold=True))

# 2. coprime moduli combine: 7 and 11, and the failure for 4 and 6
M2, N2, X2, Y2 = 7, 11, 115, 38
MB, NB, XB = 4, 6, 12
assert gcd(M2, N2) == 1 and X2 - Y2 == M2 * N2 and XB % MB == 0 and XB % NB == 0 and XB % (MB * NB) != 0
F['combine'] = (t(110, 12, 'gcd(m, n) = 1', 9.5, G, bold=True)
    + rect(12, 18, 196, 20, GP, GO, 1.2, 6) + t(110, 32, 'x %s y (mod m) and x %s y (mod n)' % (EQV, EQV), 9.2, BD, bold=True)
    + t(110, 50, 'exactly when', 8.4, TX)
    + rect(40, 55, 140, 20, GL, G, 1.3, 6) + t(110, 69, 'x %s y (mod mn)' % EQV, 10, G, bold=True)
    + t(110, 91, '%d %s %d = %d = %d %s %d' % (X2, MIN, Y2, X2 - Y2, M2, DOT, N2), 9.2, TX, bold=True)
    + rect(12, 100, 196, 42, RL, RS, 1.2, 7)
    + t(110, 114, 'not for %d and %d, where the gcd is %d:' % (MB, NB, gcd(MB, NB)), 8.6, RD, bold=True)
    + t(110, 126, '%d is a multiple of %d and of %d,' % (XB, MB, NB), 8.6, RD)
    + t(110, 137, 'but not of %d %s %d = %d' % (MB, DOT, NB, MB * NB), 8.6, RD))

# 3. the Chinese remainder theorem: the two classes meet once below 15
L3a, L3b = cls(A1, M1, M1 * N1), cls(B1, N1, M1 * N1)
assert [v for v in L3a if v in L3b] == [X1]
F['crt'] = (t(8, 14, 'x %s %d (mod %d):' % (EQV, A1, M1), 8.8, BD, 'start', bold=True)
    + strip(L3a, 84, 3, 26 * len(L3a), 17, 9.5, lambda i, a: GOLD if a == X1 else PLAIN)
    + t(8, 38, 'x %s %d (mod %d):' % (EQV, B1, N1), 8.8, BD, 'start', bold=True)
    + strip(L3b, 84, 27, 26 * len(L3b), 17, 9.5, lambda i, a: GOLD if a == X1 else PLAIN)
    + t(110, 60, 'from 0 to %d the two lists share only %d' % (M1 * N1 - 1, X1), 8.8, TX, bold=True)
    + rect(30, 68, 160, 26, GL, G, 1.4, 8) + t(110, 86, 'x %s %d (mod %d)' % (EQV, X1, M1 * N1), 12, G, bold=True)
    + t(110, 111, 'all solutions: %s, ...' % J([X1 + M1 * N1 * k for k in range(4)]), 9, TX, bold=True)
    + t(110, 127, 'coprime moduli m and n: exactly one', 8.6, TX)
    + t(110, 139, 'solution from 0 to mn %s 1' % MIN, 8.6, TX))

# 4. solving by substitution: x = 3 (mod 7), x = 5 (mod 11)
A4, M4, B4, N4 = 3, 7, 5, 11
I4 = inv(M4, N4)
D4 = (B4 - A4) % N4
T4 = I4 * D4 % N4
X4 = A4 + M4 * T4
assert X4 == crt(A4, M4, B4, N4) and B4 > A4
F['subst'] = (t(110, 12, 'x %s %d (mod %d) and x %s %d (mod %d)' % (EQV, A4, M4, EQV, B4, N4), 9.2, G, bold=True)
    + rect(52, 18, 116, 20, GP, GO, 1.2, 6) + t(110, 32, 'write x = %d + %dt' % (A4, M4), 10, BD, bold=True)
    + t(110, 53, '%d + %dt %s %d, so %dt %s %d (mod %d)' % (A4, M4, EQV, B4, M4, EQV, D4, N4), 9, TX, bold=True)
    + t(110, 69, 'inverse of %d: %d %s %d = %d = %d %s %d + 1' % (M4, M4, DOT, I4, M4 * I4, M4 * I4 // N4, DOT, N4), 8.8, TX)
    + t(110, 85, 't %s %d %s %d = %d %s %d (mod %d)' % (EQV, I4, DOT, D4, I4 * D4, EQV, T4, N4), 9, TX, bold=True)
    + rect(34, 94, 152, 24, GL, G, 1.4, 8) + t(110, 110, 'x = %d + %d %s %d = %d' % (A4, M4, DOT, T4, X4), 11, G, bold=True)
    + t(110, 136, 'all solutions: x %s %d (mod %d)' % (EQV, X4, M4 * N4), 9, TX, bold=True))

# 5. the formula with two inverses: the building blocks for 7 and 11
U5, V5 = block_u(M4, N4), block_v(M4, N4)
S5 = A4 * U5 + B4 * V5
assert S5 % (M4 * N4) == X4 and (U5 + V5) % (M4 * N4) == 1
f5 = t(110, 12, 'two building blocks for %d and %d' % (M4, N4), 9.2, G, bold=True)
for i, (val, rm, rn) in enumerate(((U5, 1, 0), (V5, 0, 1))):
    x0 = 14 + 100 * i
    f5 += (rect(x0, 18, 92, 44, GP, GO, 1.2, 7) + t(x0 + 46, 33, val, 12, BD, bold=True)
        + t(x0 + 46, 46, '%s %d (mod %d)' % (EQV, rm, M4), 8.4, BD) + t(x0 + 46, 57, '%s %d (mod %d)' % (EQV, rn, N4), 8.4, BD))
f5 += (t(110, 78, 'x %s %d %s %d + %d %s %d = %d' % (EQV, A4, DOT, U5, B4, DOT, V5, S5), 9.2, TX, bold=True)
    + rect(18, 86, 184, 24, GL, G, 1.3, 7) + t(110, 102, '%d = %d %s %d + %d: x %s %d' % (S5, S5 // (M4 * N4), DOT, M4 * N4, X4, EQV, X4), 10, G, bold=True)
    + t(110, 126, 'each remainder multiplies its own block', 8.6, TX)
    + t(110, 140, 'check: %d + %d = %d %s 1 (mod %d)' % (U5, V5, U5 + V5, EQV, M4 * N4), 8.6, TX))
F['formula'] = f5

# 6. check both congruences, then give the whole class
K6 = [-1, 0, 1, 2]
L6 = [X4 + M4 * N4 * k for k in K6]
f6 = (t(110, 12, 'check the answer in both congruences', 9.2, G, bold=True)
    + rect(14, 18, 192, 20, GL, G, 1.1, 6) + t(110, 32, '%d = %d %s %d + %d %s' % (X4, X4 // M4, DOT, M4, X4 % M4, CHECK), 10, G, bold=True)
    + rect(14, 42, 192, 20, GL, G, 1.1, 6) + t(110, 56, '%d = %d %s %d + %d %s' % (X4, X4 // N4, DOT, N4, X4 % N4, CHECK), 10, G, bold=True)
    + t(110, 78, 'the solutions repeat every %d %s %d = %d' % (M4, DOT, N4, M4 * N4), 8.8, TX, bold=True))
for i, v in enumerate(L6):
    xc = 34 + 51 * i
    f6 += rect(xc - 19, 86, 38, 20, GP if v == X4 else 'white', GO if v == X4 else LG, 1.1, 5) + t(xc, 100, str(v).replace('-', MIN), 10, GT if v == X4 else TX, bold=True)
f6 += (rect(26, 116, 168, 24, GL, G, 1.3, 7) + t(110, 132, 'answer: x %s %d (mod %d)' % (EQV, X4, M4 * N4), 10.5, G, bold=True))
assert X4 % M4 == A4 and X4 % N4 == B4
F['check'] = f6

# 7. three congruences, two at a time: Sunzi's problem
P7 = [(2, 3), (3, 5), (2, 7)]
X7a = crt(P7[0][0], P7[0][1], P7[1][0], P7[1][1])
N7a = P7[0][1] * P7[1][1]
X7, N7 = crt_many(P7)
assert N7 == 105 and all(gcd(P7[i][1], P7[j][1]) == 1 for i in range(3) for j in range(i))
f7 = t(110, 12, 'three congruences: solve two at a time', 9.2, G, bold=True)
for i, (a, n) in enumerate(P7):
    f7 += rect(8, 20 + 26 * i, 84, 20, GP, GO, 1.1, 6) + t(50, 34 + 26 * i, 'x %s %d (mod %d)' % (EQV, a, n), 9, BD, bold=True)
f7 += (line(92, 30, 104, 30, G, 1.2) + line(92, 56, 104, 56, G, 1.2) + line(104, 30, 104, 56, G, 1.2) + line(104, 43, 114, 43, G, 1.2) + tri(116, 43, 0, 4, G)
    + rect(120, 33, 92, 20, GL, G, 1.2, 6) + t(166, 47, 'x %s %d (mod %d)' % (EQV, X7a, N7a), 9, G, bold=True)
    + line(166, 53, 166, 82, G, 1.2) + line(92, 82, 166, 82, G, 1.2) + line(130, 82, 130, 98, G, 1.2) + tri(130, 100, math.pi / 2, 4, G)
    + rect(40, 104, 140, 22, GL, G, 1.4, 7) + t(110, 119, 'x %s %d (mod %d)' % (EQV, X7, N7), 11, G, bold=True)
    + t(110, 142, '%s are pairwise coprime: %s = %d' % (J(n for a, n in P7), (' %s ' % DOT).join(str(n) for a, n in P7), N7), 8.4, TX))
F['three'] = f7

# 8. the formula for several moduli: Sunzi's numbers 70, 21, 15
N8, R8 = formula_rows(P7)
S8 = sum(row[6] for row in R8)
assert S8 % N8 == X7
f8 = t(110, 12, 'one term for each modulus, N = %d' % N8, 9.2, G, bold=True)
for k, (i, a, n, Ni, red, y, term) in enumerate(R8):
    f8 += (rect(10, 19 + 23 * k, 200, 19, GP, GO, 1.1, 6)
        + t(110, 32.5 + 23 * k, '%d %s %d = %d: %s 1 (mod %d), %s 0 (mod %s)' % (Ni, DOT, y, Ni * y, EQV, n, EQV, ' and '.join(str(q) for b_, q in P7 if q != n)), 8.3, BD, bold=True))
    assert Ni * y % n == 1 and all(Ni * y % q == 0 for b_, q in P7 if q != n)
f8 += (t(110, 102, 'x %s %s' % (EQV, ' + '.join('%d %s %d' % (a, DOT, Ni * y) for i, a, n, Ni, red, y, term in R8)), 9.4, TX, bold=True)
    + rect(22, 110, 176, 22, GL, G, 1.3, 7) + t(110, 125, '= %d = %d %s %d + %d' % (S8, S8 // N8, DOT, N8, S8 % N8), 10.5, G, bold=True)
    + t(110, 145, 'so x %s %d (mod %d)' % (EQV, X7, N8), 9, G, bold=True))
F['sum'] = f8

# 9. moduli that share a factor: the grid for 4 and 6
M9, N9, A9, B9, B9x = 4, 6, 1, 3, 2
G9, L9 = gcd(M9, N9), lcm(M9, N9)
X9 = crt(A9, M9, B9, N9)
assert G9 == 2 and X9 is not None and crt(A9, M9, B9x, N9) is None
assert all((crt(r_, M9, s_, N9) is not None) == ((r_ - s_) % G9 == 0) for r_ in range(M9) for s_ in range(N9))
F['shared'] = (t(110, 11, 'moduli %d and %d: gcd %d, lcm %d' % (M9, N9, G9, L9), 9.2, G, bold=True)
    + grid_fig(M9, N9, 44, 24, 26, 15.5, 8.6, lambda r_, s_, x: EMPTY if x is None else (GOLD if x == X9 else PLAIN), 7.6)
    + t(110, 100, 'only %d of the %d cells hold a number' % (L9, M9 * N9), 8.8, TX, bold=True)
    + rect(10, 107, 200, 36, GL, G, 1.2, 7)
    + t(110, 121, 'a solution exists when gcd(m, n) divides b %s a' % MIN, 8.4, G, bold=True)
    + t(110, 135, 'then: one class modulo lcm(m, n)', 8.8, G, bold=True))

# 10. the units in the grid: phi(15) = phi(3) * phi(5)
U10 = coprimes(M1 * N1)
assert len(U10) == phi(M1) * phi(N1) and all((gcd(x, M1 * N1) == 1) == (gcd(x % M1, M1) == 1 and gcd(x % N1, N1) == 1) for x in range(M1 * N1))
F['units'] = (t(110, 12, 'the units modulo %d, in the grid' % (M1 * N1), 9.2, G, bold=True)
    + grid_fig(M1, N1, 46, 28, 30, 22, 10, lambda r_, s_, x: UNIT if gcd(x, M1 * N1) == 1 else OUT)
    + t(110, 108, '%d unit rows %s %d unit columns = %d units' % (phi(M1), TIMES, phi(N1), len(U10)), 8.8, TX, bold=True)
    + rect(22, 116, 176, 24, GL, G, 1.3, 7) + t(110, 132, '%s(%d) = %s(%d) %s %s(%d) = %d %s %d = %d' % (PHI, M1 * N1, PHI, M1, DOT, PHI, N1, phi(M1), DOT, phi(N1), len(U10)), 9.6, G, bold=True))

# 11. the product formula: phi(360)
N11 = 360
FZ11 = factorization(N11)
assert len(FZ11) == 3
PARTS11 = [(p ** e, p ** e - p ** (e - 1)) for p, e in FZ11]
PR11 = 1
for q, v in PARTS11:
    PR11 *= v
assert PR11 == phi(N11)
def pp_label(p, e):
    return [str(p)] + ([up(e)] if e > 1 else [])
lab11 = ['%d = ' % N11]
for i, (p, e) in enumerate(FZ11):
    if i:
        lab11.append(' %s ' % DOT)
    lab11 += pp_label(p, e)
f11 = t(110, 13, S(*lab11), 10.5, G, bold=True) + t(110, 27, 'split into prime powers: they are coprime', 8.4, TX)
for i, ((p, e), (q, v)) in enumerate(zip(FZ11, PARTS11)):
    x0 = 12 + 67 * i
    f11 += (rect(x0, 34, 62, 40, GP, GO, 1.2, 7) + t(x0 + 31, 49, '%s(%d)' % (PHI, q), 9.6, BD, bold=True)
        + t(x0 + 31, 65, '= %d %s %d = %d' % (q, MIN, q // p, v), 8.6, BD, bold=True))
f11 += (rect(18, 84, 184, 24, GL, G, 1.4, 8) + t(110, 100, '%s(%d) = %s = %d' % (PHI, N11, (' %s ' % DOT).join(str(v) for q, v in PARTS11), PR11), 11, G, bold=True)
    + t(110, 125, S('each prime power: p', up('e'), ' %s p' % MIN, up('e %s 1' % MIN)), 8.8, TX, bold=True)
    + t(110, 140, 'this needs %s(mn) = %s(m) %s %s(n) for coprime m, n' % (PHI, PHI, DOT, PHI), 8, TX))
F['product'] = f11

# 12. computing through the parts: 7^2026 modulo 100 = 4 * 25
A12, E12, M12, N12 = 7, 2026, 4, 25
R12a, R12b = pow(A12, E12, M12), pow(A12, E12, N12)
X12 = crt(R12a, M12, R12b, N12)
E12b = E12 % phi(N12)
assert gcd(M12, N12) == 1 and X12 == pow(A12, E12, M12 * N12) and A12 % M12 == M12 - 1 and E12 % 2 == 0 and pow(A12, E12b, N12) == R12b
F['split'] = (t(110, 13, S(A12, up(E12), ' modulo %d = %d %s %d' % (M12 * N12, M12, DOT, N12)), 10, G, bold=True)
    + rect(8, 21, 98, 46, GP, GO, 1.2, 7) + t(57, 34, 'modulo %d' % M12, 8.6, BD, bold=True)
    + t(57, 47, '%d %s %s1' % (A12, EQV, MIN), 8.8, BD) + t(57, 60, S('so ', A12, up(E12), ' %s %d' % (EQV, R12a)), 8.8, BD, bold=True)
    + rect(114, 21, 98, 46, GP, GO, 1.2, 7) + t(163, 34, 'modulo %d' % N12, 8.6, BD, bold=True)
    + t(163, 47, '%d = %d %s %d + %d' % (E12, E12 // phi(N12), DOT, phi(N12), E12b), 8.2, BD)
    + t(163, 60, S(A12, up(E12), ' %s ' % EQV, A12, up(E12b), ' %s %d' % (EQV, R12b)), 8.8, BD, bold=True)
    + line(57, 67, 57, 76, G, 1.2) + line(163, 67, 163, 76, G, 1.2) + line(57, 76, 163, 76, G, 1.2) + line(110, 76, 110, 82, G, 1.2) + tri(110, 84, math.pi / 2, 4, G)
    + rect(14, 88, 192, 34, GL, G, 1.3, 7)
    + t(110, 101, 'x %s %d (mod %d) and x %s %d (mod %d)' % (EQV, R12a, M12, EQV, R12b, N12), 8.8, G, bold=True)
    + t(110, 115, 'give x %s %d (mod %d)' % (EQV, X12, M12 * N12), 10, G, bold=True)
    + t(110, 139, 'compute in each part, then combine', 8.8, TX, bold=True))

HERE = os.path.dirname(os.path.abspath(__file__))
def need(v, what):
    assert v is not None, what
    return v
INLINE = {
    'PHI': lambda n: big(phi(n)),
    'UNITS': lambda n: J(coprimes(n)),
    'PF': lambda n: pf_tex(n),
    'GCD': lambda a, b: str(gcd(a, b)),
    'LCM': lambda a, b: big(lcm(a, b)),
    'MOD': lambda x, n: str(x % n),
    'QR': lambda x, n: qr(x, n),
    'INV': lambda a, n: str(inv(a, n)),
    'POW': lambda a, e, n: str(pow(a, e, n)),
    'VAL': lambda a, e: big(a ** e),
    'CRT': lambda a, m, b, n: big(need(crt(a, m, b, n), (a, m, b, n))),
    'CRT3': lambda a, m, b, n, c, k: big(need(crt_many([(a, m), (b, n), (c, k)])[0], (a, m, b, n, c, k))),
    'CLASS': lambda a, m, N: J(cls(a, m, N)),
    'CLREM': lambda a, m, N, k: J(v % k for v in cls(a, m, N)),
    'BLOCKU': lambda m, n: str(block_u(m, n)),
    'BLOCKV': lambda m, n: str(block_v(m, n)),
    'SOLS': lambda x, N, lo, hi: J(x + N * k for k in range(lo, hi + 1)),
}
def pairs_of(vals):
    assert len(vals) % 2 == 0, vals
    return [(vals[i], vals[i + 1]) for i in range(0, len(vals), 2)]
BLOCK = {
    'WALK': lambda ind, m, n: walk_table(m, n, ind),
    'GRID': lambda ind, m, n: grid_table(m, n, False, ind),
    'UGRID': lambda ind, m, n: grid_table(m, n, True, ind),
    'FORMULA': lambda ind, *vals: formula_table(pairs_of(list(vals)), ind),
}
def args(s):
    return [int(v) if re.fullmatch(r'-?\d+', v) else v for v in s.split(',')]
def expand(text, name):
    figs = re.findall(r'\[\[FIG:(\w+)\]\]', text)
    text = re.sub(r'\[\[FIG:(\w+)\]\]', lambda mm: '\n' + ' ' * 16 + F[mm.group(1)] + '\n' + ' ' * 12, text)
    count = [0]
    def block(mm):
        count[0] += 1
        return BLOCK[mm.group(2)](mm.group(1), *args(mm.group(3)))
    text = re.sub(r'^([ \t]*)\[\[(%s):([\w,-]+)\]\][ \t]*$' % '|'.join(BLOCK), block, text, flags=re.M)
    def inline(mm):
        count[0] += 1
        return INLINE[mm.group(1)](*args(mm.group(2)))
    text = re.sub(r'\[\[(%s):([\w,-]+)\]\]' % '|'.join(INLINE), inline, text)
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
