#!/usr/bin/env python3
"""Generated parts of Number Theory 7.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the three templates body_top.tpl.html, tabs_a.tpl.html and tabs_b.tpl.html and writes body_top.html,
  tabs_a.html and tabs_b.html, the parts that assemble.py reads. It fills in
    [[FIG:name]]          one of the twelve cheat-sheet figures (220 x 150), drawn below
    [[PHI:n]]             phi(n), the number of units modulo n
    [[UNITS:n]]           the units modulo n, separated by commas
    [[PF:n]]              the prime-power form of n, as printed inside math (2^2 \\cdot 3 \\cdot 5)
    [[DIVS:n]]            the positive divisors of n, separated by commas
    [[ROW:a,n]]           a times each unit, reduced modulo n
    [[PRODS:a,n]]         a times each unit, before reducing
    [[CYCLE:a,n]]         the powers a^1, a^2, ... modulo n, up to the first 1
    [[POWERSK:a,n,k]]     the powers a^1, ..., a^k modulo n
    [[ORD:a,n]]           the order of the unit a modulo n
    [[ORDERS:n]]          the orders of all the units modulo n, in the order of [[UNITS:n]]
    [[PROOTS:n]]          the units whose order is phi(n)
    [[WITHORD:d,n]]       the units of order d
    [[POW:a,e,n]]         a^e reduced modulo n
    [[VAL:a,e]]           the integer a^e, with separators from five digits on
    [[QR:x,n]]            the division x = q * n + r, printed as q \\cdot n + r
    [[BIN:e]]             the binary form of e with the subscript 2 (1101_2)
    [[BINSUM:e]]          e as a sum of powers of 2 (8 + 4 + 1)
    [[NBITS:e]]           the number of binary digits of e
    [[SQPROD:a,e,n]]      the running product of the rows marked yes in the square-and-multiply table (text with its own formulas)
    [[MULROW:a,n]]        (on its own line) a table: each unit u, the product a * u and its remainder modulo n
    [[POWROWS:n]]         (on its own line) the powers of every unit modulo n for the exponents 1 to 2 * phi(n)
    [[ORDTABLE:n]]        (on its own line) every unit modulo n with its powers up to the first 1 and its order
    [[SQTABLE:a,e,n]]     (on its own line) the square-and-multiply table for a^e modulo n
    [[COSTROWS:e1,e2,..]] (on its own line) the multiplication counts for the exponents e1, e2, ...
  so those numbers are computed and are never typed by hand.
  Edit text in the .tpl.html files and a figure here, then run assemble.py and verify.py."""
import math, os, re
from nt7 import (gcd, is_prime, coprimes, phi, factorization, prime_factors, divisors, big, pf_tex, order, powers, cycle, row, prods,
                 orders, with_order, proots, qr, binary, bin_tex, binsum, nbits, ones, sq_chain, sq_table, sq_used, sq_prod, cost_rows,
                 mul_row, pow_rows, ord_table)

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
WARN = (RL, RS, RD)
GOLD = (GP, GO, GT)
def strip(nums, x0, y0, w, h, size, style):
    """A row of numbered cells; style(i, a) gives (fill, stroke, text colour) for the i-th cell, which holds a."""
    s, cw = '', w / len(nums)
    for i, a in enumerate(nums):
        fill, stroke, col = style(i, a)
        s += rect(x0 + cw * i + 0.8, y0, cw - 1.6, h, fill, stroke, 1.1, 3) + t(x0 + cw * i + cw / 2, y0 + h - (h - size) / 2 - 1.5, a, size, col, bold=fill != 'white')
    return s
def centers(k, x0, w):
    cw = w / k
    return [x0 + cw * i + cw / 2 for i in range(k)]

# 1. multiplying by a unit rearranges the units: n = 7, a = 3
N1, A1 = 7, 3
U1, R1 = coprimes(N1), row(A1, N1)
assert sorted(R1) == U1
c1 = centers(len(U1), 20, 180)
f1 = t(110, 13, 'multiply each unit modulo %d by %d' % (N1, A1), 9.5, G, bold=True)
for i, u in enumerate(U1):
    f1 += line(c1[i], 43, c1[U1.index(R1[i])], 77, G, 1.2)
f1 += strip(U1, 20, 22, 180, 20, 10, lambda i, a: UNIT) + strip(U1, 20, 78, 180, 20, 10, lambda i, a: GOLD)
f1 += (t(110, 113, 'a line joins u to %d %s u, reduced modulo %d' % (A1, DOT, N1), 8.6, TX)
    + rect(18, 121, 184, 22, GL, G, 1.2, 6) + t(110, 136, 'the same units, each one exactly once', 9, G, bold=True))
F['perm'] = f1

# 2. Fermat's little theorem: p = 7
P2 = 7
f2 = t(110, 14, 'p = %d: raise a to the power p %s 1 = %d' % (P2, MIN, P2 - 1), 9.3, G, bold=True)
for i, a in enumerate((2, 3)):
    v = a ** (P2 - 1)
    q, rem = divmod(v, P2)
    assert rem == 1
    f2 += rect(22, 22 + 26 * i, 176, 20, GP, GO, 1.1, 6) + t(110, 36 + 26 * i, S(a, up(P2 - 1), ' = %d = %d %s %d + %d' % (v, q, DOT, P2, rem)), 10, BD, bold=True)
f2 += (rect(34, 80, 152, 28, GL, G, 1.4, 8) + t(110, 99, S('a', up('p %s 1' % MIN), ' %s 1 (mod p)' % EQV), 12.5, G, bold=True)
    + t(110, 125, 'p is prime and p does not divide a', 8.8, TX, bold=True)
    + t(110, 140, 'the exponent is one less than the modulus', 8.4, TX))
F['fermat'] = f2

# 3. a^p = a for every integer a, and the inverse a^(p - 2): p = 7, a = 3
P3, A3 = 7, 3
v3 = A3 ** P3
q3, r3 = divmod(v3, P3)
w3 = A3 ** (P3 - 2)
qw, i3 = divmod(w3, P3)
assert r3 == A3 and A3 * i3 % P3 == 1
F['ap'] = (rect(14, 6, 192, 24, GL, G, 1.3, 7) + t(110, 22, S('a', up('p'), ' %s a (mod p), for every integer a' % EQV), 9.8, G, bold=True)
    + t(110, 46, S(A3, up(P3), ' = %d = %d %s %d + %d' % (v3, q3, DOT, P3, r3)), 9.5, TX, bold=True)
    + t(110, 61, S('a multiple of p works too: ', P3, up(P3), ' %s 0 %s %d' % (EQV, EQV, P3)), 8.6, TX)
    + line(20, 70, 200, 70, LG, 1)
    + rect(14, 77, 192, 24, GP, GO, 1.3, 7) + t(110, 93, S('for a unit: a', up('%s1' % MIN), ' %s a' % EQV, up('p %s 2' % MIN), ' (mod p)'), 9.8, BD, bold=True)
    + t(110, 117, S(A3, up(P3 - 2), ' = %d = %d %s %d + %d' % (w3, qw, DOT, P3, i3)), 9.5, TX, bold=True)
    + t(110, 134, S('so ', A3, up('%s1' % MIN), ' %s %d. Check: %d %s %d = %d = %d %s %d + 1' % (EQV, i3, A3, DOT, i3, A3 * i3, A3 * i3 // P3, DOT, P3)), 8.6, TX))

# 4. Euler's theorem: n = 10
N4 = 10
U4, K4 = coprimes(N4), phi(N4)
f4 = t(110, 13, 'units modulo %d: %s, so %s(%d) = %d' % (N4, J(U4), PHI, N4, K4), 9, G, bold=True)
for i, a in enumerate(U4[1:]):
    v = a ** K4
    assert v % N4 == 1
    f4 += rect(14 + 66 * i, 22, 60, 34, GP, GO, 1.1, 6) + t(44 + 66 * i, 36, S(a, up(K4)), 10, BD, bold=True) + t(44 + 66 * i, 50, '= %d' % v, 9.5, BD, bold=True)
f4 += (t(110, 71, 'each one ends in the digit 1', 9, TX)
    + rect(22, 79, 176, 28, GL, G, 1.4, 8) + t(110, 98, S('a', up('%s(n)' % PHI), ' %s 1 (mod n)' % EQV), 12.5, G, bold=True)
    + t(110, 123, 'for every unit a: gcd(a, n) = 1', 8.8, TX, bold=True)
    + t(110, 138, 'n prime: %s(p) = p %s 1, and this is Fermat' % (PHI, MIN), 8.4, TX))
F['euler'] = f4

# 5. reduce the exponent modulo phi(n): the last digit of 7^222
A5, E5, N5 = 7, 222, 10
K5 = phi(N5)
q5, e5 = divmod(E5, K5)
v5 = A5 ** e5
assert gcd(A5, N5) == 1 and pow(A5, E5, N5) == v5 % N5
F['reduce'] = (t(110, 14, S('the last digit of ', A5, up(E5)), 10, G, bold=True)
    + rect(14, 22, 92, 40, GP, GO, 1.2, 6) + t(60, 36, 'the exponent', 8, BD) + t(60, 52, '%d = %d %s %d + %d' % (E5, q5, DOT, K5, e5), 9.5, BD, bold=True)
    + rect(114, 22, 92, 40, GP, GO, 1.2, 6) + t(160, 36, 'is reduced modulo', 8, BD) + t(160, 52, '%s(%d) = %d' % (PHI, N5, K5), 9.5, BD, bold=True)
    + rect(22, 72, 176, 26, GL, G, 1.3, 7) + t(110, 89, S(A5, up(E5), ' %s ' % EQV, A5, up(e5), ' = %d %s %d (mod %d)' % (v5, EQV, v5 % N5, N5)), 10.5, G, bold=True)
    + t(110, 116, 'base: reduce modulo n', 8.8, TX, bold=True)
    + t(110, 130, 'exponent: reduce modulo %s(n)' % PHI, 8.8, TX, bold=True)
    + t(110, 144, 'only when gcd(a, n) = 1', 8.4, TX))

# 6. only for units: the powers of 2 and of 3 modulo 10
N6, B6, U6, K6 = 10, 2, 3, 8
assert gcd(B6, N6) > 1 and 1 not in powers(B6, N6, 4 * N6) and gcd(U6, N6) == 1
F['unitonly'] = (t(110, 13, S('the powers a', up(1), ', a', up(2), ', a', up(3), ', ... modulo %d' % N6), 9.5, G, bold=True)
    + t(110, 28, 'a = %d, with gcd(%d, %d) = %d' % (B6, B6, N6, gcd(B6, N6)), 9, RD, bold=True)
    + strip(powers(B6, N6, K6), 22, 33, 176, 20, 10, lambda i, a: WARN)
    + t(110, 66, 'no 1 in the row, however far it goes', 8.6, RD)
    + t(110, 84, 'a = %d, with gcd(%d, %d) = %d' % (U6, U6, N6, gcd(U6, N6)), 9, G, bold=True)
    + strip(powers(U6, N6, K6), 22, 89, 176, 20, 10, lambda i, a: UNIT if a == 1 else OUT)
    + rect(26, 119, 168, 22, GL, G, 1.2, 6) + t(110, 134, 'check gcd(a, n) = 1 first', 9.5, G, bold=True))

# 7. the order: the first power that is 1 (modulo 7, a = 2 and a = 3)
N7 = 7
f7 = t(110, 13, 'modulo %d: list the powers up to the first 1' % N7, 9.2, G, bold=True)
for i, a in enumerate((2, 3)):
    c = cycle(a, N7)
    y0 = 20 + 46 * i
    f7 += t(14, y0 + 14, 'a = %d' % a, 9, BD, 'start', bold=True) + strip(c, 50, y0, 22 * len(c), 20, 10, lambda j, v: UNIT if v == 1 else OUT)
    f7 += t(110, y0 + 34, S('ord', dn(N7), '(%d) = %d: the first 1 is entry number %d' % (a, len(c), len(c))), 8.8, G, bold=True)
f7 += (rect(18, 114, 184, 30, GL, G, 1.2, 7) + t(110, 126, S('ord', dn('n'), '(a): the smallest k %s 1' % GE), 9, G, bold=True)
    + t(110, 139, S('with a', up('k'), ' %s 1 (mod n)' % EQV), 9, G, bold=True))
F['order'] = f7

# 8. the order divides every exponent that gives 1: modulo 7, a = 2
N8, A8, K8 = 7, 2, 12
D8 = order(A8, N8)
P8 = powers(A8, N8, K8)
hits8 = [k for k in range(1, K8 + 1) if P8[k - 1] == 1]
assert hits8 == list(range(D8, K8 + 1, D8))
F['orddiv'] = (t(110, 13, S('modulo %d: when is ' % N8, A8, up('k'), ' %s 1?' % EQV), 9.5, G, bold=True)
    + t(10, 32, 'k', 8.6, BD, 'start', bold=True) + strip(range(1, K8 + 1), 24, 20, 186, 16, 8.6, lambda i, k: UNIT if P8[i] == 1 else OUT)
    + t(10, 51, S(A8, up('k')), 8.6, BD, 'start', bold=True) + strip(P8, 24, 39, 186, 16, 8.6, lambda i, v: UNIT if v == 1 else OUT)
    + t(110, 72, S(A8, up('k'), ' %s 1 at k = %s: the multiples of %d' % (EQV, J(hits8), D8)), 8.6, G, bold=True)
    + rect(14, 80, 192, 22, GL, G, 1.2, 6) + t(110, 95, S('a', up('k'), ' %s 1 exactly when the order divides k' % EQV), 9, G, bold=True)
    + t(110, 119, 'the orders modulo %d: %s' % (N8, J(orders(N8))), 9, TX, bold=True)
    + t(110, 134, 'each one divides %s(%d) = %d' % (PHI, N8, phi(N8)), 9, TX))

# 9. the powers run through a cycle: modulo 7, a = 3
N9, A9 = 7, 3
C9 = cycle(A9, N9)
D9 = len(C9)
X9, Y9, R9 = 110, 60, 34
f9 = circ(X9, Y9, R9, 'none', LG, 1.3)
for i in range(D9):
    mid = -math.pi / 2 + 2 * math.pi * (i + 0.5) / D9
    f9 += tri(X9 + R9 * math.cos(mid), Y9 + R9 * math.sin(mid), mid + math.pi / 2, 4.2, G)
for i in range(D9):
    ang = -math.pi / 2 + 2 * math.pi * i / D9
    x, y = X9 + R9 * math.cos(ang), Y9 + R9 * math.sin(ang)
    f9 += circ(x, y, 9.5, GL if C9[i] == 1 else 'white', G, 1.2) + t(x, y + 3.6, C9[i], 10, G, bold=True)
    f9 += t(X9 + (R9 + 21) * math.cos(ang), Y9 + (R9 + 15.5) * math.sin(ang) + 3, S(A9, up(i + 1)), 8.4, BD, bold=True)
f9 += (t(X9, Y9 - 2, 'each step:', 7.6, TX) + t(X9, Y9 + 10, '%s %d' % (TIMES, A9), 10.5, G, bold=True)
    + t(110, 128, S('modulo %d: ord' % N9, dn(N9), '(%d) = %d, so the period is %d' % (A9, D9, D9)), 8.6, G, bold=True)
    + t(110, 143, S('a', up('i'), ' %s a' % EQV, up('j'), ' exactly when i %s j (mod d)' % EQV), 8.8, TX, bold=True))
F['cycle'] = f9

# 10. square and multiply: 3^13 modulo 100
A10, E10, N10 = 3, 13, 100
CH10 = sq_chain(A10, E10, N10)
B10, S10 = nbits(E10), ones(E10)
F['sqmul'] = (t(110, 13, S(A10, up(E10), ' modulo %d, with %d = %s' % (N10, E10, binsum(E10))), 9.5, G, bold=True)
    + t(8, 33, 'exponent', 7.8, BD, 'start') + strip([c[0] for c in CH10], 62, 22, 148, 16, 9, lambda i, a: GOLD if CH10[i][4] else OUT)
    + t(8, 53, 'power', 7.8, BD, 'start') + strip([c[1] for c in CH10], 62, 42, 148, 16, 9, lambda i, a: UNIT if CH10[i][4] else OUT)
    + t(8, 73, 'digit of %d' % E10, 7.8, BD, 'start') + strip([c[4] for c in CH10], 62, 62, 148, 16, 9, lambda i, a: UNIT if a else OUT)
    + rect(24, 86, 172, 22, GL, G, 1.3, 7) + t(110, 101, S(A10, up(E10), ' %s %s %s %d' % (EQV, (' %s ' % DOT).join(str(v) for v in sq_used(A10, E10, N10)), EQV, pow(A10, E10, N10))), 10, G, bold=True)
    + t(110, 124, '%d squarings + %d multiplications = %d' % (B10 - 1, S10 - 1, B10 + S10 - 2), 9, TX, bold=True)
    + t(110, 139, 'the direct way takes %d' % (E10 - 1), 8.6, TX))

# 11. the Fermat test: 91 fails for the base 2, and 341 passes although it is composite
N11, A11, M11 = 91, 2, 341
V11, W11 = pow(A11, N11 - 1, N11), pow(A11, M11 - 1, M11)
assert V11 != 1 and W11 == 1 and not is_prime(N11) and not is_prime(M11)
def prod_fig(n):
    return (' %s ' % DOT).join(str(p) for p, e in factorization(n) for _ in range(e))
F['test'] = (t(110, 13, S('test n with the base a: compute a', up('n %s 1' % MIN)), 9.2, G, bold=True)
    + rect(12, 20, 196, 46, GL, G, 1.2, 7)
    + t(110, 35, S(A11, up(N11 - 1), ' %s %d (mod %d), not 1' % (EQV, V11, N11)), 10, G, bold=True)
    + t(110, 48, 'so %d is composite, for certain' % N11, 9, G)
    + t(110, 60, '(%d = %s, but the test did not need it)' % (N11, prod_fig(N11)), 8, G)
    + rect(12, 72, 196, 46, RL, RS, 1.2, 7)
    + t(110, 87, S(A11, up(M11 - 1), ' %s %d (mod %d)' % (EQV, W11, M11)), 10, RD, bold=True)
    + t(110, 100, '%d passes, and yet %d = %s' % (M11, M11, prod_fig(M11)), 9, RD)
    + t(110, 112, 'a pass is evidence, not a proof', 8.4, RD)
    + t(110, 137, 'fail: composite. pass: no conclusion', 9, TX, bold=True))

# 12. why an RSA key undoes itself: the toy key n = 55, e = 7, d = 23
P12, Q12, E12, D12, M12 = 5, 11, 7, 23, 2
N12, T12 = P12 * Q12, (P12 - 1) * (Q12 - 1)
C12 = pow(M12, E12, N12)
K12 = E12 * D12 // T12
assert E12 * D12 == K12 * T12 + 1 and pow(C12, D12, N12) == M12 and gcd(M12, N12) == 1
F['rsa'] = (t(110, 13, 'toy key: n = %d, %s(%d) = %d, e = %d, d = %d' % (N12, PHI, N12, T12, E12, D12), 8.8, G, bold=True)
    + rect(10, 24, 44, 30, GL, G, 1.2, 6) + t(32, 36, 'message', 7.4, G) + t(32, 49, M12, 11, G, bold=True)
    + rect(88, 24, 44, 30, GP, GO, 1.2, 6) + t(110, 36, 'sent', 7.4, BD) + t(110, 49, C12, 11, BD, bold=True)
    + rect(166, 24, 44, 30, GL, G, 1.2, 6) + t(188, 36, 'back', 7.4, G) + t(188, 49, M12, 11, G, bold=True)
    + line(57, 41, 82, 41, G, 1.3) + tri(84, 41, 0, 4.2, G) + t(71, 35, 'power %d' % E12, 7.4, TX)
    + line(135, 41, 160, 41, G, 1.3) + tri(162, 41, 0, 4.2, G) + t(149, 35, 'power %d' % D12, 7.4, TX)
    + t(110, 72, S(M12, up(E12), ' %s %d and ' % (EQV, C12), C12, up(D12), ' %s %d (mod %d)' % (EQV, M12, N12)), 9.5, TX, bold=True)
    + rect(22, 82, 176, 22, GP, GO, 1.2, 6) + t(110, 97, 'e %s d = %d = %d %s %d + 1' % (DOT, E12 * D12, K12, DOT, T12), 10, BD, bold=True)
    + t(110, 121, S('m', up('ed'), ' = m', up('%d %s %s(n) + 1' % (K12, DOT, PHI)), ' %s m (mod n)' % EQV), 9.8, G, bold=True)
    + t(110, 139, 'for gcd(m, n) = 1, by Euler&#8217;s theorem', 8.6, TX))

HERE = os.path.dirname(os.path.abspath(__file__))
INLINE = {
    'PHI': lambda n: big(phi(n)),
    'UNITS': lambda n: J(coprimes(n)),
    'PF': lambda n: pf_tex(n),
    'DIVS': lambda n: J(divisors(n)),
    'ROW': lambda a, n: J(row(a, n)),
    'PRODS': lambda a, n: J(prods(a, n)),
    'CYCLE': lambda a, n: J(cycle(a, n)),
    'POWERSK': lambda a, n, k: J(powers(a, n, k)),
    'ORD': lambda a, n: str(order(a, n)),
    'ORDERS': lambda n: J(orders(n)),
    'PROOTS': lambda n: J(proots(n)),
    'WITHORD': lambda d, n: J(with_order(d, n)),
    'POW': lambda a, e, n: str(pow(a, e, n)),
    'VAL': lambda a, e: big(a ** e),
    'QR': lambda x, n: qr(x, n),
    'BIN': lambda e: bin_tex(e),
    'BINSUM': lambda e: binsum(e),
    'NBITS': lambda e: str(nbits(e)),
    'SQPROD': lambda a, e, n: sq_prod(a, e, n),
}
BLOCK = {
    'MULROW': lambda ind, a, n: mul_row(a, n, ind),
    'POWROWS': lambda ind, n: pow_rows(n, ind),
    'ORDTABLE': lambda ind, n: ord_table(n, ind),
    'SQTABLE': lambda ind, a, e, n: sq_table(a, e, n, ind),
    'COSTROWS': lambda ind, *es: cost_rows(list(es), ind),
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
