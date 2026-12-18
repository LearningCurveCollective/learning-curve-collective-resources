#!/usr/bin/env python3
"""Generated parts of Number Theory 9.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the three templates body_top.tpl.html, tabs_a.tpl.html and tabs_b.tpl.html and writes body_top.html,
  tabs_a.html and tabs_b.html, the parts that assemble.py reads. It fills in
    [[FIG:name]]            one of the twelve cheat-sheet figures (220 x 150), drawn below
    [[PHI:n]]               phi(n), the number of units modulo n
    [[PF:n]]                the prime-power form of n, as printed inside math (2^2 \\cdot 3 \\cdot 5)
    [[GCD:a,b]] [[LCM:a,b]] the greatest common divisor and the least common multiple
    [[MUL:a,b]]             the product a * b, with separators from five digits on
    [[MOD:x,n]]             the remainder of x on division by n
    [[QR:x,n]]              the division x = q * n + r, printed as q \\cdot n + r
    [[INV:a,n]]             the inverse of a modulo n, from 1 to n - 1
    [[POW:a,e,n]]           a^e reduced modulo n
    [[VAL:a,e]]             the integer a^e, with separators from five digits on
    [[CRT:a,m,b,n]]         the smallest x >= 0 with x = a (mod m) and x = b (mod n)
    [[CRT3:a,m,b,n,c,k]]    the same for three congruences
    [[KEYN:p,q]] [[KEYPHI:p,q]] [[KEYD:p,q,e]] [[KEYL:p,q]]
                            the modulus pq, the number (p - 1)(q - 1), the private exponent, and lcm(p - 1, q - 1)
    [[BIN:e]] [[BINSUM:e]]  the binary form of e, and e as a sum of powers of 2 (16 + 4 + 2 + 1)
    [[NBITS:e]] [[ONES:e]] [[MULS:e]]
                            the number of binary digits of e, the number of ones, and the multiplications of square and multiply
    [[SQPROD:a,e,n]]        (outside math) the running product of the used rows of the square-and-multiply table
    [[EUCLID:a,b]]          (outside math) the lines of Euclid's algorithm, one formula per line
    [[USABLE:f]]            the exponents from 1 to f that are coprime to f
    [[FIXED:n,e]]           the messages from 0 to n - 1 that m -> m^e mod n leaves unchanged
    [[SQTABLE:a,e,n]]       (on its own line) the square-and-multiply table for a^e modulo n
    [[XTABLE:a,b]]          (on its own line) the extended Euclidean table for the pair (a, b)
    [[PERM:n,e]]            (on its own line) every message from 0 to n - 1 with its encryption
    [[PAIRS:f]]             (on its own line) every exponent coprime to f, from 2 to f - 1, with its inverse modulo f
    [[DIVX:a,b]] [[MUL3:a,b,c]]
                            the exact quotient a / b, and the product of three numbers
    [[IMG:n,e]]             the number of different values of m^e mod n for m from 0 to n - 1
    [[BASE26:a,b]]          the number 26a + b, two letters read in base 26
    [[DIGITS:b]]            the number of decimal digits of a number with b binary digits
    [[COSTMUL:b]] [[COSTTD:b]]
                            for a modulus with b binary digits: the multiplications of square and multiply at most (2b - 2),
                            and the candidates of trial division up to its square root, to one digit (2 \\times 10^{308})
    [[COST]]                (on its own line) the owner's work and the work of trial division, by the size of n
  so those numbers are computed and are never typed by hand.
  Edit text in the .tpl.html files and a figure here, then run assemble.py and verify.py."""
import math, os, re
from nt9 import (gcd, lcm, is_prime, coprimes, phi, factorization, big, pf_tex, qr, inv, crt, crt_many, euclid, bezout, euclid_lines,
                 xtable_html, binary, binsum, nbits, ones, muls, sq_chain, sq_table, sq_used, sq_prod, key, fixed, usable, perm_table,
                 cost_table, cost_rows, sci, pairs_table)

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

def sci_parts(lg):
    """10^lg to one significant digit as parts for S(): 2 x 10 with the exponent raised."""
    from nt9 import one_digit
    m, k = one_digit(lg)
    return (['%d %s ' % (m, TIMES)] if m != 1 else []) + ['10', up(k)]

F = {}
UNIT = (GL, G, G)                 # fill, stroke, text colour of a highlighted cell
OUT = ('white', LG, GREY)         # a plain cell
PLAIN = ('white', LG, TX)         # a plain cell with dark text
WARN = (RL, RS, RD)
GOLD = (GP, GO, GT)
def strip(nums, x0, y0, w, h, size, style):
    """A row of numbered cells; style(i, a) gives (fill, stroke, text colour) for the i-th cell, which holds a."""
    s, cw = '', w / len(nums)
    for i, a in enumerate(nums):
        fill, stroke, col = style(i, a)
        s += rect(x0 + cw * i + 0.8, y0, cw - 1.6, h, fill, stroke, 1.1, 3) + t(x0 + cw * i + cw / 2, y0 + h - (h - size) / 2 - 1.5, a, size, col, bold=fill != 'white')
    return s
def grid_fig(m, n, x0, y0, cw, ch, size, style, head=8):
    """The grid of remainders as a figure: row r = x mod m, column s = x mod n. style(r, s, x) gives the cell colours."""
    out = ''
    for s_ in range(n):
        out += t(x0 + cw * s_ + cw / 2, y0 - 4, s_, head, BD, bold=True)
    for r_ in range(m):
        out += t(x0 - 7, y0 + ch * r_ + ch / 2 + size / 2 - 1.5, r_, head, BD, bold=True)
        for s_ in range(n):
            x = crt(r_, m, s_, n)
            fill, stroke, col = style(r_, s_, x)
            out += rect(x0 + cw * s_ + 0.8, y0 + ch * r_ + 0.8, cw - 1.6, ch - 1.6, fill, stroke, 1.1, 3)
            out += t(x0 + cw * s_ + cw / 2, y0 + ch * r_ + ch / 2 + size / 2 - 1.5, x, size, col, bold=fill != 'white')
    return out
def arrow(x1, y, x2, label, col=G):
    """A horizontal arrow from x1 to x2 with a label over it."""
    return line(x1, y, x2 - 3, y, col, 1.3) + tri(x2 - 1, y, 0, 4, col) + t((x1 + x2) / 2, y - 4, label, 8, col, bold=True)

# the toy key of Sheets 5 to 8 and the second key of this sheet
K = key(5, 11, 7)
KB = key(43, 47, 17)
P, Q, N, FI, E, D = K['p'], K['q'], K['n'], K['phi'], K['e'], K['d']
assert (N, FI, D) == (55, 40, 23) and (KB['n'], KB['phi'], KB['d']) == (2021, 1932, 341)
M0 = 13                           # the message of the running example
C0 = pow(M0, E, N)
assert C0 == 7 and pow(C0, D, N) == M0

# 1. one key, two parts
F['keys'] = (t(110, 12, 'one key, two parts', 9.5, G, bold=True)
    + rect(10, 19, 96, 56, GP, GO, 1.3, 8) + t(58, 33, 'public', 9.6, BD, bold=True) + t(58, 49, 'n = %d' % N, 11, BD, bold=True) + t(58, 65, 'e = %d' % E, 11, BD, bold=True)
    + rect(114, 19, 96, 56, GL, G, 1.3, 8) + t(162, 33, 'private', 9.6, G, bold=True) + t(162, 49, 'd = %d' % D, 11, G, bold=True) + t(162, 65, 'p = %d, q = %d' % (P, Q), 9, G)
    + t(58, 87, 'anyone may know it', 8.2, TX) + t(162, 87, 'only the owner', 8.2, TX)
    + rect(14, 96, 192, 44, 'white', LG, 1.1, 7)
    + t(110, 111, S('encrypt: c = m', up('e'), ' mod n'), 9.6, BD, bold=True)
    + t(110, 129, S('decrypt: m = c', up('d'), ' mod n'), 9.6, G, bold=True))

# 2. building the toy key
ED = E * D
assert ED == 161 and ED == (ED // FI) * FI + 1
f2 = t(110, 12, 'building a key', 9.5, G, bold=True)
rows2 = [('two primes: p = %d, q = %d' % (P, Q), GP, GO, BD),
         ('n = %d %s %d = %d' % (P, DOT, Q, N), GP, GO, BD),
         ('%s(n) = %d %s %d = %d' % (PHI, P - 1, DOT, Q - 1, FI), GP, GO, BD),
         ('e = %d, with gcd(%d, %d) = 1' % (E, E, FI), GP, GO, BD),
         ('d = %d: %d %s %d = %d = %d %s %d + 1' % (D, E, DOT, D, ED, ED // FI, DOT, FI), GL, G, G)]
for i, (txt, fill, stroke, col) in enumerate(rows2):
    f2 += rect(14, 18 + 23 * i, 192, 19, fill, stroke, 1.1, 6) + t(110, 31.5 + 23 * i, txt, 9, col, bold=True)
f2 += t(110, 144, 'public: (%d, %d). private: %d' % (N, E, D), 8.8, TX, bold=True)
F['build'] = f2

# 3. the private exponent of the second key, by Euclid
EU3 = euclid(KB['phi'], KB['e'])
G3, X3, Y3 = bezout(KB['phi'], KB['e'])
assert G3 == 1 and Y3 == KB['d'] and X3 < 0 and len(EU3) == 5 and EU3[-1][3] == 0
f3 = t(110, 12, 'd for n = %d, e = %d: %s(n) = %d' % (KB['n'], KB['e'], PHI, KB['phi']), 9, G, bold=True)
for i, (A_, B_, q_, r_) in enumerate(EU3[:-1]):
    f3 += t(110, 28 + 13 * i, '%d = %d %s %d + %d' % (A_, q_, DOT, B_, r_), 9, TX, bold=True)
f3 += (t(110, 84, 'work back through the lines:', 8.2, TX)
    + rect(22, 89, 176, 20, GP, GO, 1.2, 6) + t(110, 103, '%d %s %d %s %d %s %d = 1' % (Y3, DOT, KB['e'], MIN, -X3, DOT, KB['phi']), 9.4, BD, bold=True)
    + rect(60, 114, 100, 21, GL, G, 1.4, 7) + t(110, 129, 'd = %d' % KB['d'], 11.5, G, bold=True)
    + t(110, 146, 'check: %d %s %d = %d = %d %s %d + 1' % (KB['e'], DOT, KB['d'], KB['e'] * KB['d'], KB['e'] * KB['d'] // KB['phi'], DOT, KB['phi']), 8.2, TX))
F['priv'] = f3

# 4. encrypting 13 with the toy key
CH4 = sq_chain(M0, E, N)
assert [c[1] for c in CH4] == [13, 4, 16] and all(c[4] for c in CH4)
PR4 = CH4[2][1] * CH4[1][1] * CH4[0][1]
assert PR4 == 832 and PR4 % N == C0
F['enc'] = (t(110, 12, 'encrypt m = %d with the public key (%d, %d)' % (M0, N, E), 8.8, G, bold=True)
    + t(110, 30, S(M0, up(2), ' = %d = %d %s %d + %d, so ' % (M0 * M0, M0 * M0 // N, DOT, N, CH4[1][1]), M0, up(2), ' %s %d' % (EQV, CH4[1][1])), 8.8, TX, bold=True)
    + t(110, 46, S(M0, up(4), ' %s %d' % (EQV, CH4[1][1]), up(2), ' = %d' % CH4[2][1]), 9.2, TX, bold=True)
    + rect(52, 54, 116, 19, GP, GO, 1.2, 6) + t(110, 67.5, '%d = %s' % (E, binsum(E)), 9.6, BD, bold=True)
    + t(110, 89, S(M0, up(E), ' %s %d %s %d %s %d = %d' % (EQV, CH4[2][1], DOT, CH4[1][1], DOT, CH4[0][1], PR4)), 9.2, TX, bold=True)
    + t(110, 103, '%d = %d %s %d + %d' % (PR4, PR4 // N, DOT, N, PR4 % N), 9, TX)
    + rect(66, 110, 88, 21, GL, G, 1.4, 7) + t(110, 125, 'c = %d' % C0, 11.5, G, bold=True)
    + t(110, 145, '%d squarings and %d more multiplications' % (nbits(E) - 1, ones(E) - 1), 8.4, TX))

# 5. decrypting 7 with the private exponent 23
CH5 = sq_chain(C0, D, N)
V5 = [c[1] for c in CH5]
U5 = sq_used(C0, D, N)
assert V5 == [7, 49, 36, 31, 26] and U5 == [7, 49, 36, 26] and muls(D) == 7
f5 = (t(110, 12, 'decrypt c = %d with the private exponent %d' % (C0, D), 8.8, G, bold=True)
    + t(24, 30, 'exponent', 7.6, BD, 'start', bold=True) + t(24, 51, 'power of %d' % C0, 7.6, BD, 'start', bold=True))
for i, c in enumerate(CH5):
    x0 = 72 + 27 * i
    f5 += t(x0 + 12, 30, c[0], 8.6, BD, bold=True)
    fill, stroke, col = GOLD if c[4] else OUT
    f5 += rect(x0, 39, 24, 18, fill, stroke, 1.1, 4) + t(x0 + 12, 52, c[1], 9.4, col, bold=True)
f5 += (t(110, 73, '%d = %s: use the gold columns' % (D, binsum(D)), 8.8, TX, bold=True)
    + t(110, 91, '%s %s %d (mod %d)' % ((' %s ' % DOT).join(str(v) for v in U5), EQV, M0, N), 9.4, TX, bold=True)
    + rect(66, 99, 88, 21, GL, G, 1.4, 7) + t(110, 114, 'm = %d' % M0, 11.5, G, bold=True)
    + t(110, 135, '%d squarings and %d more multiplications,' % (nbits(D) - 1, ones(D) - 1), 8.2, TX)
    + t(110, 146, 'not the %d of the direct way' % (D - 1), 8.2, TX))
F['dec'] = f5

# 6. both orders return the message: encrypt then decrypt, sign then check
S6 = pow(M0, D, N)
assert S6 == 52 and pow(S6, E, N) == M0
def chain6(y, a, lab1, b, lab2, c, col1, col2):
    out = ''
    for x0, v, (fill, stroke, col) in ((16, a, PLAIN), (92, b, GOLD), (168, c, UNIT)):
        out += rect(x0, y, 36, 22, fill, stroke, 1.2, 6) + t(x0 + 18, y + 15, v, 11, col, bold=True)
    return out + arrow(54, y + 11, 90, lab1, col1) + arrow(130, y + 11, 166, lab2, col2)
F['round'] = (t(110, 12, 'both orders give the message back', 9.2, G, bold=True)
    + t(110, 28, 'encrypt, then decrypt', 8.6, TX, bold=True)
    + chain6(36, M0, 'e = %d' % E, C0, 'd = %d' % D, M0, GT, G)
    + t(110, 78, 'sign, then check', 8.6, TX, bold=True)
    + chain6(86, M0, 'd = %d' % D, S6, 'e = %d' % E, M0, G, GT)
    + t(110, 127, S('(m', up('e'), ')', up('d'), ' = m', up('ed'), ' = (m', up('d'), ')', up('e')), 10, BD, bold=True)
    + t(110, 143, 'all modulo n = %d' % N, 8.4, TX))

# 7. a message coprime to n: Euler's theorem
assert phi(N) == FI
F['euler'] = (t(110, 12, 'a message m with gcd(m, %d) = 1' % N, 9.2, G, bold=True)
    + rect(20, 19, 180, 20, GP, GO, 1.2, 6) + t(110, 33, 'ed = %d %s %d = %d = %d %s %d + 1' % (E, DOT, D, ED, ED // FI, DOT, FI), 9.2, BD, bold=True)
    + t(110, 55, S('m', up(ED), ' = (m', up(FI), ')', up(ED // FI), ' %s m' % DOT), 10.5, TX, bold=True)
    + t(110, 73, S('Euler: m', up(FI), ' %s 1 (mod %d)' % (EQV, N)), 9.4, TX, bold=True)
    + rect(34, 82, 152, 24, GL, G, 1.4, 8) + t(110, 98.5, S('m', up(ED), ' %s m (mod %d)' % (EQV, N)), 11.5, G, bold=True)
    + t(110, 124, 'this covers the %d units modulo %d' % (FI, N), 8.8, TX, bold=True)
    + t(110, 138, 'and says nothing about the other %d' % (N - FI), 8.8, RD, bold=True))

# 8. one prime at a time: every m modulo 5
KP8 = (ED - 1) // (P - 1)
KQ8 = (ED - 1) // (Q - 1)
assert ED == 1 + KP8 * (P - 1) == 1 + KQ8 * (Q - 1) and all(pow(m, ED, P) == m % P for m in range(2 * P))
F['prime'] = (t(110, 12, 'modulo the prime %d: %d = %d %s %d + 1' % (P, ED, KP8, DOT, P - 1), 9.2, G, bold=True)
    + rect(8, 19, 100, 56, GP, GO, 1.2, 7) + t(58, 32, '%d does not divide m' % P, 8.6, BD, bold=True)
    + t(58, 47, S('Fermat: m', up(P - 1), ' %s 1' % EQV), 8.8, BD)
    + t(58, 62, S('m', up(ED), ' = (m', up(P - 1), ')', up(KP8), ' m %s m' % EQV), 8.8, BD, bold=True)
    + rect(112, 19, 100, 56, RL, RS, 1.2, 7) + t(162, 32, '%d divides m' % P, 8.6, RD, bold=True)
    + t(162, 47, 'm %s 0' % EQV, 8.8, RD)
    + t(162, 62, S('m', up(ED), ' %s 0 %s m' % (EQV, EQV)), 8.8, RD, bold=True)
    + rect(26, 84, 168, 24, GL, G, 1.4, 8) + t(110, 100.5, S('m', up(ED), ' %s m (mod %d) for every m' % (EQV, P)), 10, G, bold=True)
    + t(110, 126, 'the same modulo %d: %d = %d %s %d + 1' % (Q, ED, KQ8, DOT, Q - 1), 8.8, TX, bold=True)
    + t(110, 140, 'then Sheet 8 combines the two primes', 8.4, TX))

# 9. all 55 messages in the grid of remainders
NU9 = [m for m in range(N) if gcd(m, N) > 1]
assert len(NU9) == N - FI == 15 and all(pow(pow(m, E, N), D, N) == m for m in range(N))
F['all'] = (t(110, 11, 'the %d messages: row m mod %d, column m mod %d' % (N, P, Q), 8.6, G, bold=True)
    + grid_fig(P, Q, 20, 25, 17.6, 13.6, 7.6, lambda r_, s_, x: WARN if gcd(x, N) > 1 else UNIT, 7.4)
    + t(110, 107, '%d units: Euler\'s theorem is enough' % FI, 8.6, G, bold=True)
    + t(110, 120, '%d share a factor with %d (row 0, column 0)' % (N - FI, N), 8.6, RD, bold=True)
    + rect(26, 126, 168, 19, GL, G, 1.3, 7) + t(110, 139.5, 'decryption returns all %d' % N, 9.6, G, bold=True))

# 10. the same key from two sides
CR10 = cost_rows()[-1]
assert CR10[0] == 2048 and CR10[2] == 4094
F['gap'] = (t(110, 12, 'the same key, seen from two sides', 9.2, G, bold=True)
    + rect(8, 19, 100, 62, GL, G, 1.2, 7) + t(58, 32, 'the owner', 9, G, bold=True)
    + t(58, 46, 'knows p and q', 8.4, G) + t(58, 59, '%s(n) = (p %s 1)(q %s 1)' % (PHI, MIN, MIN), 8, G, bold=True) + t(58, 72, 'd by Euclid: fast', 8.4, G)
    + rect(112, 19, 100, 62, RL, RS, 1.2, 7) + t(162, 32, 'everyone else', 9, RD, bold=True)
    + t(162, 46, 'knows n and e', 8.4, RD) + t(162, 59, 'must factor n first', 8.4, RD, bold=True) + t(162, 72, 'no fast method known', 8.4, RD)
    + t(110, 98, 'for n with %d binary digits:' % CR10[0], 8.8, TX, bold=True)
    + t(110, 113, 'decrypt: at most %d multiplications' % CR10[2], 8.8, G, bold=True)
    + t(110, 128, S('trial division: about ', *sci_parts(CR10[3]), ' candidates'), 8.8, RD, bold=True)
    + t(110, 143, 'better methods exist, and are still far too slow', 7.8, TX))

# 11. two keys that share a prime
N11a, N11b = 8633, 7387
EU11 = euclid(N11a, N11b)
G11 = gcd(N11a, N11b)
assert G11 == 89 and len(EU11) == 4 and is_prime(G11) and is_prime(N11a // G11) and is_prime(N11b // G11)
f11 = t(110, 12, 'two moduli with a shared prime', 9.2, G, bold=True) + t(110, 26, S('n', dn(1), ' = %d and n' % N11a, dn(2), ' = %d' % N11b), 9, TX, bold=True)
for i, (A_, B_, q_, r_) in enumerate(EU11):
    f11 += t(110, 42 + 13 * i, '%d = %d %s %d + %d' % (A_, q_, DOT, B_, r_), 9, TX)
f11 += (rect(14, 90, 192, 38, RL, RS, 1.2, 7) + t(110, 104, 'gcd = %d, found in %d lines' % (G11, len(EU11)), 9.6, RD, bold=True)
    + t(110, 119, '%d = %d %s %d,  %d = %d %s %d' % (N11a, G11, DOT, N11a // G11, N11b, G11, DOT, N11b // G11), 8.6, RD, bold=True)
    + t(110, 143, 'both keys are broken, with no factoring', 8.6, TX, bold=True))
F['shared'] = f11

# 12. what plain RSA leaks, and the fix
N12, E12, M12 = 3127, 3, 12
assert factorization(N12) == [(53, 1), (59, 1)] and gcd(E12, 52 * 58) == 1 and M12 ** E12 < N12
A12, B12 = 2, 3
EA, EB, EAB = pow(A12, E, N), pow(B12, E, N), pow(A12 * B12, E, N)
assert EA * EB % N == EAB and (EA, EB, EAB) == (18, 42, 41)
F['pad'] = (t(110, 12, 'what plain RSA gives away', 9.2, G, bold=True)
    + rect(10, 19, 200, 26, RL, RS, 1.1, 6) + t(110, 30, 'the same message gives the same ciphertext,', 8.2, RD, bold=True) + t(110, 41, 'so a guess can be checked', 8.2, RD)
    + rect(10, 49, 200, 26, RL, RS, 1.1, 6) + t(110, 60, S('a small message: %d' % M12, up(E12), ' = %d < %d' % (M12 ** E12, N12)), 8.4, RD, bold=True) + t(110, 71, 'nothing was reduced, so take the cube root', 8.2, RD)
    + rect(10, 79, 200, 26, RL, RS, 1.1, 6) + t(110, 90, 'products pass through: modulo %d,' % N, 8.2, RD, bold=True)
    + t(110, 101, 'E(%d) %s E(%d) = %d %s %d %s %d = E(%d)' % (A12, DOT, B12, EA, DOT, EB, EQV, EAB, A12 * B12), 8.4, RD, bold=True)
    + rect(18, 113, 184, 30, GL, G, 1.3, 7) + t(110, 126, 'the fix: add random padding to m', 9, G, bold=True) + t(110, 138, 'before encrypting', 9, G, bold=True))

HERE = os.path.dirname(os.path.abspath(__file__))
def need(v, what):
    assert v is not None, what
    return v
INLINE = {
    'PHI': lambda n: big(phi(n)),
    'PF': lambda n: pf_tex(n),
    'GCD': lambda a, b: str(gcd(a, b)),
    'LCM': lambda a, b: big(lcm(a, b)),
    'MUL': lambda a, b: big(a * b),
    'MOD': lambda x, n: str(x % n),
    'QR': lambda x, n: qr(x, n),
    'INV': lambda a, n: str(inv(a, n)),
    'POW': lambda a, e, n: str(pow(a, e, n)),
    'VAL': lambda a, e: big(a ** e),
    'CRT': lambda a, m, b, n: big(need(crt(a, m, b, n), (a, m, b, n))),
    'CRT3': lambda a, m, b, n, c, k: big(need(crt_many([(a, m), (b, n), (c, k)])[0], (a, m, b, n, c, k))),
    'KEYN': lambda p, q: big(key_pq(p, q)[0]),
    'KEYPHI': lambda p, q: big(key_pq(p, q)[1]),
    'KEYL': lambda p, q: big(lcm(p - 1, q - 1)),
    'KEYD': lambda p, q, e: big(key(p, q, e)['d']),
    'BIN': lambda e: binary(e),
    'BINSUM': lambda e: binsum(e),
    'NBITS': lambda e: str(nbits(e)),
    'ONES': lambda e: str(ones(e)),
    'MULS': lambda e: str(muls(e)),
    'SQPROD': lambda a, e, n: sq_prod(a, e, n),
    'EUCLID': lambda a, b: euclid_lines(a, b),
    'USABLE': lambda f: J(usable(f)),
    'FIXED': lambda n, e: J(fixed(n, e)),
    'DIGITS': lambda b: str(digits_of(b)),
    'BASE26': lambda a, b: str(base26(a, b)),
    'DIVX': lambda a, b: big(divx(a, b)),
    'MUL3': lambda a, b, c: big(a * b * c),
    'IMG': lambda n, e: str(len(set(pow(m, e, n) for m in range(n)))),
    'COSTMUL': lambda b: str(2 * b - 2),
    'COSTTD': lambda b: sci(b / 2 * math.log10(2)),
}
def divx(a, b):
    """The quotient a / b, for a division that comes out with remainder 0."""
    assert a % b == 0, (a, b)
    return a // b
def base26(a, b):
    """Two letters, numbered from 0 to 25, read as a two-digit number in base 26."""
    assert 0 <= a < 26 and 0 <= b < 26, (a, b)
    return 26 * a + b
def digits_of(b):
    """The number of decimal digits of a number with b binary digits, when every such number has the same count."""
    lo, hi = len(str(2 ** (b - 1))), len(str(2 ** b - 1))
    assert lo == hi, (b, lo, hi)
    return hi
def key_pq(p, q):
    assert is_prime(p) and is_prime(q) and p != q, (p, q)
    return p * q, (p - 1) * (q - 1)
BLOCK = {
    'SQTABLE': lambda ind, a, e, n: sq_table(a, e, n, ind),
    'XTABLE': lambda ind, a, b: xtable_html(a, b, ind),
    'PERM': lambda ind, n, e: perm_table(n, e, ind),
    'PAIRS': lambda ind, f: pairs_table(f, ind),
    'COST': lambda ind: cost_table(ind),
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
    text = re.sub(r'^([ \t]*)\[\[(COST)\]\][ \t]*$', lambda mm: (count.__setitem__(0, count[0] + 1), BLOCK['COST'](mm.group(1)))[1], text, flags=re.M)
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
