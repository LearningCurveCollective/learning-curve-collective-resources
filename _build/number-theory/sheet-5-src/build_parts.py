#!/usr/bin/env python3
"""Generated parts of Number Theory 5.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the three templates body_top.tpl.html, tabs_a.tpl.html and tabs_b.tpl.html and writes body_top.html,
  tabs_a.html and tabs_b.html, the parts that assemble.py reads. It fills in
    [[FIG:name]]          one of the twelve cheat-sheet figures (220 x 150), drawn below
    [[INV:a,n]]           the inverse of a modulo n, as a number from 0 to n - 1
    [[MOD:x,n]]           x modulo n, as a number from 0 to n - 1 (x may be negative)
    [[POW:a,k,n]]         a^k modulo n
    [[UNITS:n]]           the classes from 1 to n - 1 that have an inverse modulo n, separated by commas
    [[NUNITS:n]]          how many of them there are
    [[ZDIVS:n]]           the classes from 1 to n - 1 that have no inverse modulo n (the zero divisors)
    [[NZDIVS:n]]          how many of them there are
    [[SQRT1:n]]           the solutions of x^2 = 1 modulo n, from 0 to n - 1
    [[NSQRT1:n]]          how many there are
    [[SOLS:a,b,n]]        the solutions of ax = b modulo n, from 0 to n - 1, separated by commas
    [[NSOLS:a,b,n]]       how many there are
    [[FACTMOD:n]]         (n - 1)! modulo n
    [[FACT:n]]            n!, with separators from five digits on
    [[PAIRS:p]]           the inverse pairs modulo the prime p that Wilson's proof multiplies, as inline formulas
    [[ENC:a,b,WORD]]      WORD encrypted with the affine cipher y = ax + b mod 26
    [[ROWTABLE:a,n]]      (on its own line) the row of the times table modulo n for the class a
    [[MULTABLE:n]]        (on its own line) the multiplication table of the nonzero classes modulo n
    [[UNITTABLE:n]]       (on its own line) every class modulo n with its gcd and its inverse or a zero-divisor partner
    [[XTABLE:a,b]]        (on its own line) the extended Euclidean table for a and b (the layout of Sheet 3)
    [[EUCLID:a,b]]        (on its own line) Euclid's algorithm on a and b, one division per row
    [[CIPHER:a,b,WORD]]   (on its own line) the affine cipher y = ax + b mod 26 applied to WORD, letter by letter
    [[DECIPHER:a,b,WORD]] (on its own line) the same cipher undone on WORD
  so those numbers are computed and are never typed by hand.
  Edit text in the .tpl.html files and a figure here, then run assemble.py and verify.py."""
import math, os, re
from nt5 import (gcd, is_prime, inverse, units, zero_divisors, partner, sqrt1, solutions, fact_mod, euclid, xtable, bezout, big,
                 euclid_tex, xtable_html, row_table, mul_table, unit_table, pairs_tex, cipher_table, encrypt)

G, GL, GO, GP, GT, BR, BB, BD, CO, TX, LG = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#8B6914', '#8B5E3C', '#F1E6DC', '#42260D', '#BC6C26', '#4A4A4A', '#C9C1B2'
RD, RL, RS = '#B71C1C', '#FFE3E3', '#C62828'
MIN, DOT, EQV, NEQV, TIMES, CHECK, CROSS, DIV, INV, ARR, PRIME = '&#8722;', '&#183;', '&#8801;', '&#8802;', '&#215;', '&#10003;', '&#10007;', '&#247;', '&#8315;&#185;', '&#8594;', '&#8242;'
SUP = {'2': '&#178;', '3': '&#179;', '4': '&#8308;', '5': '&#8309;', '6': '&#8310;'}
def r(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
def t(x, y, s, size=9, fill=TX, anchor='middle', bold=False):
    return '<text x="%s" y="%s" font-size="%s"%s fill="%s" text-anchor="%s">%s</text>' % (r(x), r(y), size, ' font-weight="700"' if bold else '', fill, anchor, s)
def rect(x, y, w, h, fill, stroke, sw=1.2, rx=0):
    return '<rect x="%s" y="%s" width="%s" height="%s"%s fill="%s" stroke="%s" stroke-width="%s"/>' % (r(x), r(y), r(w), r(h), ' rx="%s"' % rx if rx else '', fill, stroke, sw)
def line(x1, y1, x2, y2, stroke=LG, sw=1.2):
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>' % (r(x1), r(y1), r(x2), r(y2), stroke, sw)
def sgn(n):
    """A number with a true minus sign, for a figure label."""
    return (MIN + str(-n)) if n < 0 else str(n)

A0, N0 = 17, 60                            # the running pair of the sheet: 17 has the inverse 53 modulo 60
X0 = inverse(A0, N0)
F = {}

def row_fig(a, n, x0, y0, w, cell_h, size, mark=None, markfill=GP, markstroke=GO):
    """A strip of the products a*0, a*1, ..., a*(n-1) modulo n; the cells listed in mark are highlighted."""
    s, cw = '', w / n
    for x in range(n):
        v = (a * x) % n
        hit = mark is not None and x in mark
        s += rect(x0 + cw * x, y0, cw, cell_h, markfill if hit else 'white', markstroke if hit else LG, 1.3 if hit else 0.8, 2)
        s += t(x0 + cw * x + cw / 2, y0 + cell_h - 4, v, size, BD if hit else TX, bold=hit)
    return s

# 1. the definition: 3 . 5 = 15 = 1 modulo 7
f1 = t(110, 16, '3 %s x modulo 7, for x = 0 to 6' % DOT, 10, G, bold=True)
f1 += ''.join(t(18 + 26 * x + 13, 32, 'x = %d' % x, 7.5, TX) for x in range(7))
f1 += row_fig(3, 7, 18, 37, 182, 26, 11, mark=[inverse(3, 7)])
f1 += (t(110, 84, '3 %s 5 = 15 = 2 %s 7 + 1' % (DOT, DOT), 10, BD, bold=True)
    + rect(30, 94, 160, 26, GL, G, 1.3, 7) + t(110, 111, '5 is the inverse of 3 modulo 7', 10.5, G, bold=True)
    + t(110, 138, 'an inverse: a %s x %s 1 (mod n)' % (DOT, EQV), 9, TX))
F['inv'] = f1

# 2. when an inverse exists: 4 modulo 8 has none, 3 modulo 8 has one
f2 = t(110, 14, '4 %s x modulo 8' % DOT, 9.5, RD, bold=True)
f2 += row_fig(4, 8, 18, 19, 184, 22, 10)
f2 += t(110, 54, 'gcd(4, 8) = 4: every product is 0 or 4, never 1', 8.5, RD, bold=True)
f2 += t(110, 76, '3 %s x modulo 8' % DOT, 9.5, G, bold=True)
f2 += row_fig(3, 8, 18, 81, 184, 22, 10, mark=[inverse(3, 8)])
f2 += t(110, 116, 'gcd(3, 8) = 1: 3 %s 3 = 9 %s 1' % (DOT, EQV), 8.5, G, bold=True)
f2 += rect(26, 124, 168, 20, GL, G, 1.2, 6) + t(110, 138, 'an inverse exists exactly when gcd(a, n) = 1', 8.2, G, bold=True)
F['exists'] = f2

# 3. the inverse is unique modulo n
f3 = t(110, 16, 'two inverses x and x%s of a' % PRIME, 10, G, bold=True)
boxes = ['x', '= x %s 1' % DOT, '= x(ax%s)' % PRIME, '= (xa)x%s' % PRIME, '= 1 %s x%s' % (DOT, PRIME), '= x%s' % PRIME]
for i, s in enumerate(boxes):
    x0 = 8 + 35 * i
    f3 += rect(x0, 26, 32, 24, GP if i in (0, 5) else 'white', GO if i in (0, 5) else LG, 1.2, 5) + t(x0 + 16, 42, s, 8, BD if i in (0, 5) else TX, bold=i in (0, 5))
f3 += (t(110, 66, 'ax%s %s 1 and xa %s 1 (mod n)' % (PRIME, EQV, EQV), 9, TX)
    + rect(22, 78, 176, 26, GL, G, 1.3, 7) + t(110, 95, 'so x %s x%s (mod n)' % (EQV, PRIME), 11, G, bold=True)
    + t(110, 120, 'modulo 7: the inverse of 3 is 5, and 12 is', 8.5, TX) + t(110, 132, 'the same class as 5, not a second inverse', 8.5, TX)
    + t(110, 146, 'write a%s for the one from 0 to n %s 1' % (INV, MIN), 8.5, TX, bold=True))
F['unique'] = f3

# 4. the extended Euclidean table finds the inverse of 17 modulo 60
rows4 = xtable(N0, A0)[:-1]
f4 = t(110, 13, 'extended Euclid on 60 and 17 (Sheet 3)', 9.5, G, bold=True)
f4 += rect(14, 19, 192, 16, G, G, 1)
for i, h in enumerate(('r', 'x', 'y', '60x + 17y')):
    f4 += t([34, 64, 94, 160][i], 31, h, 9, 'white', bold=True)
for ri, (k, rr, q, x, y) in enumerate(rows4):
    y0 = 35 + 15 * ri
    last = ri == len(rows4) - 1
    f4 += rect(14, y0, 192, 15, GP if last else 'white', GO if last else LG, 1.2 if last else 0.8)
    for i, v in enumerate((rr, x, y)):
        f4 += t([34, 64, 94][i], y0 + 11, sgn(v), 9, BD if last else TX, bold=last)
    f4 += t(160, y0 + 11, '%d(%s) + %d(%s) = %d' % (N0, sgn(x), A0, sgn(y), rr), 8, BD if last else TX, bold=last)
g4, x4, y4 = bezout(N0, A0)
f4 += (t(110, 125, '17 %s (%s) %s 1 (mod 60)' % (DOT, sgn(y4), EQV), 9.5, G, bold=True)
    + rect(40, 131, 140, 17, GL, G, 1.2, 6) + t(110, 143, '%s %s %d, so 17%s = %d' % (sgn(y4), EQV, y4 % N0, INV, X0), 9.5, G, bold=True))
F['euclid'] = f4

# 5. cancellation: safe when gcd(c, n) = 1
F['cancel'] = (t(110, 16, 'cancel c from ca %s cb (mod n)?' % EQV, 10, G, bold=True)
    + rect(10, 26, 200, 44, GL, G, 1.2, 6) + t(110, 42, '5 %s 2 %s 5 %s 8 (mod 6), gcd(5, 6) = 1' % (DOT, EQV, DOT), 9.5, G, bold=True)
    + t(110, 58, '10 and 40 both leave 4; and 2 %s 8 %s' % (EQV, CHECK), 9.5, G)
    + rect(10, 78, 200, 44, RL, RS, 1.2, 6) + t(110, 94, '2 %s 3 %s 2 %s 0 (mod 6), gcd(2, 6) = 2' % (DOT, EQV, DOT), 9.5, RD, bold=True)
    + t(110, 110, 'but 3 %s 0 %s: the 2 supplied part of the 6' % (NEQV, CROSS), 9.5, RD)
    + t(110, 140, 'multiply by c%s instead of dividing by c' % INV, 9, TX, bold=True))

# 6. one solution when gcd(a, n) = 1: 17x = 5 modulo 60
S6 = solutions(A0, 5, N0)
F['solve'] = (rect(34, 8, 152, 24, GP, GO, 1.3, 7) + t(110, 24, '17x %s 5 (mod 60)' % EQV, 11.5, BD, bold=True)
    + t(110, 46, 'multiply both sides by 17%s = %d' % (INV, X0), 9.5, TX)
    + rect(18, 54, 184, 24, 'white', LG, 1, 6) + t(110, 70, 'x %s %d %s 5 = %d %s %d' % (EQV, X0, DOT, X0 * 5, EQV, S6[0]), 11, TX, bold=True)
    + rect(34, 88, 152, 24, GL, G, 1.3, 7) + t(110, 104, 'x %s %d (mod 60)' % (EQV, S6[0]), 11.5, G, bold=True)
    + t(110, 126, 'check: 17 %s %d = %d = %d %s 60 + 5' % (DOT, S6[0], 17 * S6[0], (17 * S6[0]) // 60, DOT), 9, TX)
    + t(110, 142, 'one solution modulo 60, because gcd(17, 60) = 1', 8.5, TX, bold=True))

# 7. the general case: 6x = 9 modulo 15 has three solutions, 6x = 7 has none
S7 = solutions(6, 9, 15)
f7 = t(110, 13, '6 %s x modulo 15, for x = 0 to 14' % DOT, 9.5, G, bold=True)
f7 += row_fig(6, 15, 5, 19, 210, 20, 8.5, mark=S7)
f7 += ''.join(t(5 + 14 * x + 7, 50, x, 7, BD if x in S7 else '#9A9A9A', bold=x in S7) for x in range(15))
f7 += (t(110, 70, '6x %s 9: a 9 at x = %s' % (EQV, ', '.join(map(str, S7))), 9.5, G, bold=True)
    + t(110, 84, 'gcd(6, 15) = 3 divides 9: 3 solutions, %d apart' % (15 // 3), 8.5, TX)
    + t(110, 106, '6x %s 7: no 7 in the row' % EQV, 9.5, RD, bold=True)
    + t(110, 120, '3 does not divide 7: no solution', 8.5, TX)
    + rect(22, 128, 176, 18, GL, G, 1.2, 6) + t(110, 141, 'g = gcd(a, n): g solutions if g | b, else none', 8.3, G, bold=True))
F['general'] = f7

# 8. units and zero divisors modulo 12
U12, Z12 = units(12), zero_divisors(12)
f8 = t(110, 14, 'the classes 1 to 11 modulo 12', 10, G, bold=True)
for i, a in enumerate(range(1, 12)):
    x0 = 10 + 18.4 * i
    u = a in U12
    f8 += rect(x0, 22, 16, 22, GL if u else RL, G if u else RS, 1.2, 4) + t(x0 + 8, 37, a, 10, G if u else RD, bold=True)
f8 += (rect(12, 54, 96, 36, GL, G, 1.2, 6) + t(60, 68, 'units: %s' % ', '.join(map(str, U12)), 9, G, bold=True) + t(60, 82, 'gcd(a, 12) = 1', 8.5, G)
    + rect(116, 54, 96, 36, RL, RS, 1.2, 6) + t(164, 68, 'zero divisors', 9, RD, bold=True) + t(164, 82, 'gcd(a, 12) &gt; 1', 8.5, RD)
    + t(110, 108, '9 %s 4 = 36 %s 0: 9 and 4 are zero divisors' % (DOT, EQV), 9, RD, bold=True)
    + t(110, 122, '5 %s 5 = 25 %s 1: 5 is a unit' % (DOT, EQV), 9, G, bold=True)
    + t(110, 142, 'every nonzero class is one or the other', 8.5, TX, bold=True))
F['zd'] = f8

# 9. a prime modulus has no zero divisors: the tables modulo 5 and modulo 6
def tiny_table(n, x0, y0, cw):
    s = rect(x0, y0, cw, cw, G, G, 0.8) + t(x0 + cw / 2, y0 + cw - 4, TIMES, 8, 'white', bold=True)
    for j in range(1, n):
        s += rect(x0 + cw * j, y0, cw, cw, GP, GO, 0.8) + t(x0 + cw * j + cw / 2, y0 + cw - 4, j, 8, BD, bold=True)
        s += rect(x0, y0 + cw * j, cw, cw, GP, GO, 0.8) + t(x0 + cw / 2, y0 + cw * j + cw - 4, j, 8, BD, bold=True)
    for i in range(1, n):
        for j in range(1, n):
            v = (i * j) % n
            fill, col = (RL, RD) if v == 0 else ((GL, G) if v == 1 else ('white', TX))
            s += rect(x0 + cw * j, y0 + cw * i, cw, cw, fill, LG, 0.6) + t(x0 + cw * j + cw / 2, y0 + cw * i + cw - 4, v, 8, col, bold=v in (0, 1))
    return s
f9 = t(60, 13, 'modulo 5, a prime', 9, G, bold=True) + tiny_table(5, 24, 18, 14)
f9 += t(160, 13, 'modulo 6, composite', 9, RD, bold=True) + tiny_table(6, 118, 18, 14)
f9 += (t(60, 118, 'no 0 inside the table', 8.5, G, bold=True) + t(60, 130, 'every row has a 1', 8.5, G)
    + t(160, 118, '2 %s 3 %s 0 and 3 %s 4 %s 0' % (DOT, EQV, DOT, EQV), 8.5, RD, bold=True) + t(160, 130, 'rows 2, 3, 4 have no 1', 8.5, RD)
    + t(110, 146, 'prime modulus: every nonzero class is a unit', 8.5, TX, bold=True))
F['prime'] = f9

# 10. division modulo a prime: 2 / 3 modulo 7
I3 = inverse(3, 7)
F['divide'] = (t(110, 18, '2 %s 3 modulo 7' % DIV, 12, G, bold=True)
    + t(110, 38, 'means 2 %s 3%s, and 3%s = %d because 3 %s %d = %d %s 1' % (DOT, INV, INV, I3, DOT, I3, 3 * I3, EQV), 8.5, TX)
    + rect(30, 48, 160, 26, 'white', LG, 1, 6) + t(110, 65, '2 %s 3%s = 2 %s %d = %d %s %d' % (DOT, INV, DOT, I3, 2 * I3, EQV, (2 * I3) % 7), 11, TX, bold=True)
    + rect(50, 84, 120, 26, GL, G, 1.3, 7) + t(110, 101, '2 %s 3 %s %d (mod 7)' % (DIV, EQV, (2 * I3) % 7), 11.5, G, bold=True)
    + t(110, 124, 'check: 3 %s %d = %d %s 2 (mod 7)' % (DOT, (2 * I3) % 7, 3 * ((2 * I3) % 7), EQV), 9, TX)
    + t(110, 142, 'modulo a prime you can divide by anything except 0', 8.3, TX, bold=True))

# 11. x^2 = 1 modulo 7 and modulo 8
def sq_fig(n, y0, col):
    s = ''
    hits = sqrt1(n)
    cw = 184 / (n - 1)
    for i, x in enumerate(range(1, n)):
        v = (x * x) % n
        hit = v == 1
        s += t(18 + cw * i + cw / 2, y0 - 3, 'x = %d' % x, 7, TX)
        s += rect(18 + cw * i, y0, cw, 20, (GP if col == G else RL) if hit else 'white', (GO if col == G else RS) if hit else LG, 1.2 if hit else 0.8, 2)
        s += t(18 + cw * i + cw / 2, y0 + 15, v, 10, (BD if col == G else RD) if hit else TX, bold=hit)
    return s, hits
s7, h7 = sq_fig(7, 24, G)
s8, h8 = sq_fig(8, 90, RD)
F['sqrt'] = (t(110, 12, 'x%s modulo 7 (prime)' % SUP['2'], 9.5, G, bold=True) + s7
    + t(110, 58, 'x%s %s 1 only for x = %s: that is %s1' % (SUP['2'], EQV, ' and '.join(map(str, h7)), '&#177;'), 8.8, G, bold=True)
    + t(110, 78, 'x%s modulo 8 (composite)' % SUP['2'], 9.5, RD, bold=True) + s8
    + t(110, 124, 'x%s %s 1 for x = %s: four solutions' % (SUP['2'], EQV, ', '.join(map(str, h8))), 8.8, RD, bold=True)
    + t(110, 142, '(x %s 1)(x + 1) %s 0 needs a zero divisor' % (MIN, EQV), 8.8, TX, bold=True))

# 12. Wilson's theorem for p = 11: pair each number with its inverse
P12 = 11
f12 = t(110, 13, '1 %s 2 %s %s %s 10 modulo 11' % (DOT, DOT, '&#8943;', DOT), 10, G, bold=True)
done, pairs = set(), []
for a in range(2, P12 - 1):
    if a not in done:
        b = inverse(a, P12); done.update([a, b]); pairs.append((a, b))
for i, (a, b) in enumerate(pairs):
    x0 = 12 + 50 * i
    f12 += rect(x0, 22, 44, 34, GL, G, 1.2, 6) + t(x0 + 22, 36, '%d %s %d' % (a, DOT, b), 9.5, G, bold=True) + t(x0 + 22, 50, '= %d %s 1' % (a * b, EQV), 8.5, G)
f12 += (rect(40, 66, 60, 22, GP, GO, 1.2, 6) + t(70, 81, '1 %s 1 = 1' % DOT, 9, BD, bold=True)
    + rect(120, 66, 60, 22, GP, GO, 1.2, 6) + t(150, 81, '10 %s 10 %s 1' % (DOT, EQV), 9, BD, bold=True)
    + t(110, 104, 'only 1 and 10 are their own inverses', 8.5, TX)
    + rect(24, 112, 172, 24, GL, G, 1.3, 7) + t(110, 128, '10! %s 1 %s 10 %s %s1 (mod 11)' % (EQV, DOT, EQV, MIN), 10.5, G, bold=True)
    + t(110, 146, '(p %s 1)! %s %s1 (mod p) for every prime p' % (MIN, EQV, MIN), 8.5, TX, bold=True))
F['wilson'] = f12

HERE = os.path.dirname(os.path.abspath(__file__))
def J(L):
    return ', '.join(str(v) for v in L)
INLINE = {
    'INV': lambda a, n: str(inverse(a, n)),
    'MOD': lambda x, n: str(x % n),
    'POW': lambda a, k, n: str(pow(a, k, n)),
    'UNITS': lambda n: J(units(n)),
    'NUNITS': lambda n: str(len(units(n))),
    'ZDIVS': lambda n: J(zero_divisors(n)),
    'NZDIVS': lambda n: str(len(zero_divisors(n))),
    'SQRT1': lambda n: J(sqrt1(n)),
    'NSQRT1': lambda n: str(len(sqrt1(n))),
    'SOLS': lambda a, b, n: J(solutions(a, b, n)),
    'NSOLS': lambda a, b, n: str(len(solutions(a, b, n))),
    'FACTMOD': lambda n: str(fact_mod(n)),
    'FACT': lambda n: big(math.factorial(n)),
    'PAIRS': lambda p: pairs_tex(p),
    'ENC': lambda a, b, w: encrypt(a, b, w),
}
BLOCK = {
    'ROWTABLE': lambda ind, a, n: row_table(a, n, ind),
    'MULTABLE': lambda ind, n: mul_table(n, ind),
    'UNITTABLE': lambda ind, n: unit_table(n, ind),
    'XTABLE': lambda ind, a, b: xtable_html(a, b, ind),
    'EUCLID': lambda ind, a, b: ind + euclid_tex(a, b),
    'CIPHER': lambda ind, a, b, w: cipher_table(a, b, w, ind),
    'DECIPHER': lambda ind, a, b, w: cipher_table(a, b, w, ind, True),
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
