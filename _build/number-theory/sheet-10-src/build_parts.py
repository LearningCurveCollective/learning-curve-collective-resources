#!/usr/bin/env python3
"""Generated parts of Number Theory 10.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the three templates body_top.tpl.html, tabs_a.tpl.html and tabs_b.tpl.html and writes body_top.html,
  tabs_a.html and tabs_b.html, the parts that assemble.py reads. It fills in
    [[FIG:name]]            one of the twelve cheat-sheet figures (220 x 150), drawn below
    [[PHI:n]] [[GCD:a,b]] [[MUL:a,b]] [[MOD:x,n]] [[INV:a,n]] [[POW:a,e,n]] [[VAL:a,e]]
                            phi(n), a GCD, a product, a remainder, an inverse, a power modulo n, and the integer a^e
    [[QR:x,n]]              the division x = q * n + r, printed as q \\cdot n + r
    [[LIN:a,x,c]]           the integer a * x + c
    [[CEIL:a,b]]            a / b rounded up to a whole number
    [[BINSUM:e]] [[SQPROD:a,e,n]] [[EUCLID:a,b]]
                            e as a sum of powers of 2, the running product of the used rows of a square-and-multiply table, and the
                            lines of Euclid's algorithm (the last two outside math)
    [[FR:a,b]] [[DEC:a,b,d]]
                            the fraction a / b in lowest terms, and a / b to d decimal places
    [[PW:a,b,t,d]] [[DEC1M:a,b,t,d]] [[TMIN:a,b,c,e]]
                            (a/b)^t and 1 - (a/b)^t to d decimal places, and the smallest t with (a/b)^t <= c/e
    [[LN:a,b,d]] [[LNRATIO:a,b,c,e,d]]
                            ln(a/b), and ln(a/b) / ln(c/e), to d decimal places
    [[TH:WORD]] [[THSAME:WORD]] [[THLIST:W1,W2,...]] [[THMAX:len]] [[THMIN:len]]
                            the toy fingerprint of a word, the two-letter words with the same fingerprint (outside math), a list of
                            words with their fingerprints (outside math), and the largest and smallest number of words of one
                            length that share a fingerprint
    [[BD:N,k,d]] [[BR:N,k,d]]
                            the probability that k draws from N values are all different, and that they contain a repeat
    [[PAIRS:k]] [[PAIRSSCI:k]] [[XU:N,k,d]] [[XUSCI:N,k]] [[XL:N,k,d]]
                            the number of pairs k(k - 1)/2 (also to two significant digits), the upper bound pairs / N (also in
                            powers of ten), and the lower bound 1 - e^(-pairs/N)
    [[KH:N]] [[FALL:N,k]] [[EFIRST:N,d]] [[TWONLN2:N,d]] [[R118:N,d]] [[R118SCI:b]]
                            the smallest k with a repeat at least as likely as not, the product N(N - 1)...(N - k + 1), the average
                            number of draws up to the first repeat, 2 N ln 2, 1.18 sqrt(N), and 1.18 * 2^(b/2) to two digits
    [[SCI2:b]]              2^b to two significant digits (3.4 \\times 10^{38})
    [[BINOM:n,k]] [[BINR:n,lo,hi,d]] [[PCT1M:n,lo,hi,d]]
                            a binomial coefficient, the probability that n fair bits hold from lo to hi ones, and 100 times
                            the probability that they do not
    [[LCG:a,c,m,x,i]] [[LCGONES:a,c,m,x,n]] [[LCGCHANGES:a,c,m,x,n]]
                            the state x_i of the rule x -> (a x + c) mod m from the seed x, and the number of ones and of
                            changes among the last binary digits of x_1, ..., x_n
    [[BBSPERIOD:p,q,s]] [[NSQ:n]] [[SQROOT:x,n,i]]
                            the cycle length of the squaring generator, the number of unit squares modulo n, and the i-th
                            square root of x modulo n (counted from 0, in increasing order)
    [[SQTABLE:a,e,n]] [[XTABLE:a,b]] [[THTABLE:WORD]] [[BTABLE:N,k1,k2,...]] [[BOUNDTABLE:N,k1,...]] [[HALFTABLE]] [[SIZETABLE]]
    [[BITTABLE:n]] [[LCGTABLE:a,c,m,x,count]] [[BBSTABLE:p,q,s,count]]
                            (each on its own line) the generated tables
  A number may be written as a power: 2^64, 10^9.
  so those numbers are computed and are never typed by hand.
  Edit text in the .tpl.html files and a figure here, then run assemble.py and verify.py."""
import math, os, re
from nt10 import *
from nt10 import Fr, D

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


LE, CEIL_L, CEIL_R, SQRT = '&#8804;', '&#8968;', '&#8969;', '&#8730;'
def bigs(n):
    """A whole number as it is printed in a figure: separators from five digits on."""
    return '{:,}'.format(n) if abs(n) >= 10000 else str(n)
def poly(pts, stroke=G, sw=1.6):
    return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (' '.join('%s,%s' % (r(round(x, 1)), r(round(y, 1))) for x, y in pts), stroke, sw)
def dash(x1, y1, x2, y2, stroke=GO, sw=1.1):
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" stroke-dasharray="4 3"/>' % (r(x1), r(y1), r(x2), r(y2), stroke, sw)

# the running numbers
N = 55
FI = phi(N)
assert FI == 40 and N - FI == 15
MULT5 = [x for x in range(N) if x % 5 == 0]
MULT11 = [x for x in range(N) if x % 11 == 0]
assert (len(MULT5), len(MULT11), len(set(MULT5) | set(MULT11))) == (11, 5, 15)

# 1. count the outcomes in the event
F['count'] = (t(110, 11, 'the %d outcomes: row x mod 5, column x mod 11' % N, 8.6, G, bold=True)
    + grid_fig(5, 11, 20, 25, 17.6, 13.6, 7.6, lambda r_, s_, x: WARN if gcd(x, N) > 1 else UNIT, 7.4)
    + t(110, 107, '%d outcomes are coprime to %d' % (FI, N), 8.6, G, bold=True)
    + t(110, 120, '%d share a factor with %d (row 0, column 0)' % (N - FI, N), 8.6, RD, bold=True)
    + rect(26, 126, 168, 19, GL, G, 1.3, 7) + t(110, 139.5, 'P(coprime) = %d/%d = %s' % (FI, N, Fr(FI, N)), 9.6, G, bold=True))

# 2. three rules
F['rules'] = (t(110, 12, 'three rules', 9.5, G, bold=True)
    + rect(10, 19, 200, 30, GP, GO, 1.2, 7) + t(110, 31, 'complement', 8.2, BD, bold=True) + t(110, 43.5, 'P(not A) = 1 %s P(A)' % MIN, 9.6, BD, bold=True)
    + rect(10, 54, 200, 30, GL, G, 1.2, 7) + t(110, 66, 'addition: A and B share no outcome', 8.2, G, bold=True) + t(110, 78.5, 'P(A or B) = P(A) + P(B)', 9.6, G, bold=True)
    + rect(10, 89, 200, 30, 'white', LG, 1.2, 7) + t(110, 101, 'union bound: in every case', 8.2, TX, bold=True) + t(110, 113.5, 'P(A or B) %s P(A) + P(B)' % LE, 9.6, TX, bold=True)
    + t(110, 133, 'from 0 to %d: %d multiples of 5, %d of 11,' % (N - 1, len(MULT5), len(MULT11)), 8.2, TX)
    + t(110, 145, 'together %d, not %d: they share 0' % (len(set(MULT5) | set(MULT11)), len(MULT5) + len(MULT11)), 8.2, TX, bold=True))

# 3. repeated draws multiply
P1 = Fr(FI, N)
P2 = P1 * P1
assert (P1, P2, 1 - P2) == (Fr(8, 11), Fr(64, 121), Fr(57, 121)) and FI * FI == 1600 and N * N == 3025
f3 = t(110, 12, 'two draws from 0 to %d' % (N - 1), 9.5, G, bold=True)
for x0, v, (fill, stroke, col), lab in ((12, P1, GOLD, 'draw 1'), (84, P1, GOLD, 'draw 2'), (156, P2, UNIT, 'both')):
    f3 += rect(x0, 20, 52, 28, fill, stroke, 1.2, 7) + t(x0 + 26, 39, v, 11.5, col, bold=True) + t(x0 + 26, 60, lab + ' coprime' if lab != 'both' else 'both coprime', 8, TX)
f3 += (t(74, 39, TIMES, 12, BD, bold=True) + t(146, 39, '=', 12, BD, bold=True)
    + t(110, 77, S('%d' % N, up(2), ' = %d sequences, %d' % (N * N, FI), up(2), ' = %d in the event' % (FI * FI)), 8.4, TX)
    + rect(20, 86, 180, 24, RL, RS, 1.2, 7) + t(110, 102, '1 %s %s = %s' % (MIN, P2, 1 - P2), 11, RD, bold=True)
    + t(110, 125, 'the chance that at least one draw', 8.4, TX) + t(110, 137, 'shares a factor with %d' % N, 8.4, TX))
F['product'] = f3

# 4. the toy hash
ST4 = th_steps('NO')
assert [(s_[1], s_[3], s_[4], s_[5]) for s_ in ST4] == [(13, 20, 8000, 21), (14, 35, 42875, 51)]
F['hash'] = (t(110, 12, 'the toy hash T: a word in, a fingerprint out', 8.8, G, bold=True)
    + rect(20, 20, 60, 26, GP, GO, 1.3, 7) + t(50, 38, 'NO', 12, BD, bold=True)
    + arrow(84, 33, 136, 'T')
    + rect(140, 20, 60, 26, GL, G, 1.3, 7) + t(170, 38, th('NO'), 12, G, bold=True)
    + t(110, 64, 'start with h = %d' % TH_START, 8.8, TX, bold=True)
    + t(110, 80, S('N is %d: (%d + %d)' % (ST4[0][1], ST4[0][2], ST4[0][1]), up(3), ' = %s %s %d' % (bigs(ST4[0][4]), EQV, ST4[0][5])), 8.8, TX)
    + t(110, 96, S('O is %d: (%d + %d)' % (ST4[1][1], ST4[1][2], ST4[1][1]), up(3), ' = %s %s %d' % (bigs(ST4[1][4]), EQV, ST4[1][5])), 8.8, TX)
    + t(110, 111, 'both modulo %d' % TH_MOD, 8.2, TX)
    + rect(56, 119, 108, 22, GL, G, 1.4, 7) + t(110, 134.5, 'T(NO) = %d' % th('NO'), 11.5, G, bold=True))

# 5. the pigeonhole principle
f5 = t(110, 12, '5 objects in 4 boxes', 9.5, G, bold=True)
for i, cnt in enumerate((1, 2, 1, 1)):
    x0 = 16 + 48 * i
    fill, stroke, col = WARN if cnt > 1 else PLAIN
    f5 += rect(x0, 24, 40, 44, fill, stroke, 1.3, 6)
    for j in range(cnt):
        f5 += circ(x0 + 20, 46 + (j * 16 - 8 if cnt > 1 else 0), 6, RS if cnt > 1 else G, 'white', 1)
f5 += (t(110, 86, 'some box holds at least two', 9.4, RD, bold=True)
    + t(110, 101, '%s5/4%s = 2' % (CEIL_L, CEIL_R), 9.6, TX, bold=True)
    + rect(20, 110, 180, 34, GP, GO, 1.2, 7) + t(110, 123, 'k objects in N boxes:', 8.6, BD, bold=True)
    + t(110, 137, 'some box holds at least %sk/N%s' % (CEIL_L, CEIL_R), 9.2, BD, bold=True))
F['pigeon'] = f5

# 6. seven words with one fingerprint
SAME6 = th_same('NO')
assert SAME6 == ['CN', 'ER', 'FY', 'HS', 'NO', 'VA', 'XC'] and -(-676 // TH_MOD) == 7 and len(words(2)) == 676
f6 = t(110, 12, 'seven words, one fingerprint', 9.5, G, bold=True)
for i, w in enumerate(SAME6):
    y = 27 + 13.5 * i
    f6 += line(66, y - 3, 138, 67, LG, 1) + rect(26, y - 11.5, 40, 12, GP if w not in ('NO', 'ER') else GL, GO if w not in ('NO', 'ER') else G, 1, 4) + t(46, y - 2, w, 8.6, BD if w not in ('NO', 'ER') else G, bold=True)
f6 += (rect(138, 52, 58, 30, RL, RS, 1.4, 8) + t(167, 72, th('NO'), 14, RD, bold=True)
    + t(110, 131, '%d two-letter words, %d fingerprints:' % (len(words(2)), TH_MOD), 8.4, TX)
    + t(110, 144, 'at least %s676/101%s = 7 share one' % (CEIL_L, CEIL_R), 8.6, TX, bold=True))
F['collide'] = f6

# 7. the birthday curve for N = 365
def bx(k): return 34 + 170 * k / 60
def by(p): return 112 - 86 * p
PR7 = [float(repeat(365, k)) for k in range(0, 61)]
assert k_half(365) == 23 and PR7[22] < 0.5 < PR7[23]
f7 = (t(110, 12, 'P(a repeat) among k draws, N = 365', 9.2, G, bold=True)
    + line(34, 112, 206, 112, TX, 1) + line(34, 26, 34, 112, TX, 1)
    + dash(34, by(0.5), 206, by(0.5))
    + poly([(bx(k), by(PR7[k])) for k in range(0, 61)])
    + line(bx(23), by(PR7[23]), bx(23), 112, GO, 1.1) + circ(bx(23), by(PR7[23]), 3.2, GO, 'white', 1))
for v, lab in ((0, '0'), (0.5, '1/2'), (1, '1')):
    f7 += t(30, by(v) + 3, lab, 7.6, TX, 'end')
for k in (0, 10, 40, 60):
    f7 += line(bx(k), 112, bx(k), 115, TX, 1) + t(bx(k), 124, k, 7.6, TX)
f7 += (t(bx(23), 124, '23', 7.8, GT, bold=True) + t(bx(50), 124, 'k', 8, TX, bold=True)
    + rect(30, 129, 160, 18, GL, G, 1.3, 7) + t(110, 141.5, 'k = 23: about %s' % dec(repeat(365, 23), 4), 9.4, G, bold=True))
F['bday'] = f7

# 8. pairs
assert (pairs(6), pairs(23)) == (15, 253)
PT8 = [(58 + 40 * math.cos(-math.pi / 2 + i * math.pi / 3), 80 + 40 * math.sin(-math.pi / 2 + i * math.pi / 3)) for i in range(6)]
f8 = t(110, 12, 'count pairs, not draws', 9.5, G, bold=True)
for i in range(6):
    for j in range(i + 1, 6):
        f8 += line(PT8[i][0], PT8[i][1], PT8[j][0], PT8[j][1], GO, 1)
for x_, y_ in PT8:
    f8 += circ(x_, y_, 5, G, 'white', 1.2)
f8 += (t(160, 38, '6 draws', 8.8, TX) + t(160, 52, '%d pairs' % pairs(6), 10.5, BD, bold=True)
    + t(160, 76, '23 draws', 8.8, TX) + t(160, 90, '%d pairs' % pairs(23), 10.5, BD, bold=True)
    + t(160, 114, 'k draws', 8.8, TX) + t(160, 128, 'k(k %s 1)/2 pairs' % MIN, 9.4, G, bold=True)
    + t(58, 142, 'every pair can match', 8.2, TX))
F['pairs'] = f8

# 9. the square-root rule
assert k_half(365) == 23 and k_half(10 ** 6) == 1178
f9 = t(110, 12, 'draws for an even chance of a repeat', 9.2, G, bold=True)
for i, (left, right) in enumerate((('N = 365', 'k = %d' % k_half(365)), ('N = 1,000,000', 'k = %d' % k_half(10 ** 6)), (S('N = 2', up(256)), S('k near 2', up(128))))):
    y = 20 + 31 * i
    f9 += rect(10, y, 84, 23, GP, GO, 1.2, 7) + t(52, y + 15.5, left, 9.4, BD, bold=True) + arrow(98, y + 11.5, 124, '') + rect(128, y, 82, 23, GL, G, 1.2, 7) + t(169, y + 15.5, right, 9.4, G, bold=True)
f9 += (t(110, 125, 'about 1.18 %s %sN draws,' % (TIMES, SQRT), 9.6, TX, bold=True) + t(110, 140, 'far fewer than N', 8.8, TX))
F['sqrt'] = f9

# 10. ten fair bits by number of ones
C10 = [binom(10, j) for j in range(11)]
assert sum(C10) == 1024 and max(C10) == 252
f10 = t(110, 12, 'strings of 10 bits, by number of ones', 9, G, bold=True)
for j, c in enumerate(C10):
    h = 78 * c / 252
    x0 = 13 + 18 * j
    f10 += rect(x0, 110 - h, 14, max(h, 0.8), GL if j != 5 else GP, G if j != 5 else GO, 1, 0) + t(x0 + 7, 110 - h - 3, c, 6.8, G if j != 5 else GT, bold=True) + t(x0 + 7, 121, j, 7.6, TX)
f10 += (line(10, 110, 210, 110, TX, 1) + t(110, 134, 'each of the %d strings is equally likely' % sum(C10), 8.4, TX, bold=True)
    + t(110, 146, 'many strings have a count near 5', 8.2, TX))
F['bits'] = f10

# 11. two tests
LB11 = lcg_bits(12, 5, 101, 10, 100)
ALT11 = [i % 2 for i in range(100)]
assert (sum(ALT11), changes(ALT11)) == (50, 99) and 40 <= sum(LB11) <= 60 and 40 <= changes(LB11) <= 59
def cell11(x0, y, v, ok):
    fill, stroke, col = UNIT if ok else WARN
    return rect(x0, y, 44, 19, fill, stroke, 1.1, 5) + t(x0 + 22, y + 13.5, '%s %s' % (v, CHECK if ok else CROSS), 9, col, bold=True)
f11 = (t(110, 12, 'two tests on 100 bits', 9.5, G, bold=True)
    + t(131, 27, 'ones', 8.2, BD, bold=True) + t(183, 27, 'changes', 8.2, BD, bold=True)
    + t(12, 44.5, 'accepted', 8.2, TX, 'start') + rect(109, 31, 44, 19, GP, GO, 1.1, 5) + t(131, 44.5, '40 to 60', 8.4, BD, bold=True) + rect(161, 31, 44, 19, GP, GO, 1.1, 5) + t(183, 44.5, '40 to 59', 8.4, BD, bold=True)
    + t(12, 68.5, 'pattern 0101...', 8.2, TX, 'start') + cell11(109, 55, sum(ALT11), True) + cell11(161, 55, changes(ALT11), False)
    + t(12, 92.5, 'toy generator', 8.2, TX, 'start') + cell11(109, 79, sum(LB11), True) + cell11(161, 79, changes(LB11), True)
    + rect(14, 106, 192, 38, RL, RS, 1.2, 7) + t(110, 121, 'the toy generator passes both tests,', 8.4, RD, bold=True) + t(110, 135, 'and three outputs predict the rest', 8.4, RD, bold=True))
F['test'] = f11

# 12. the toy generator gives itself away
SQ12 = lcg_seq(12, 5, 101, 10, 3)
assert SQ12 == [10, 24, 91, 87] and inv(14, 101) == 65 and 67 * 65 % 101 == 12 and (24 - 12 * 10) % 101 == 5
f12 = t(110, 12, S('x', dn('i+1'), ' = (12 x', dn('i'), ' + 5) mod 101'), 9.5, G, bold=True)
for i, v in enumerate(SQ12):
    x0 = 10 + 53 * i
    fill, stroke, col = (GOLD if i < 3 else UNIT)
    f12 += rect(x0, 22, 40, 22, fill, stroke, 1.2, 6) + t(x0 + 20, 37, v, 11, col, bold=True)
    if i < 3:
        f12 += line(x0 + 42, 33, x0 + 49, 33, G, 1.3) + tri(x0 + 51, 33, 0, 4, G)
f12 += (t(110, 62, 'from %d, %d, %d alone:' % tuple(SQ12[:3]), 8.8, TX, bold=True)
    + t(110, 78, '%d %s %d %s a %s (%d %s %d), so %d %s %da' % (SQ12[2], MIN, SQ12[1], EQV, DOT, SQ12[1], MIN, SQ12[0], SQ12[2] - SQ12[1], EQV, SQ12[1] - SQ12[0]), 8.6, TX)
    + t(110, 93, 'a %s %d %s %d %s 12   (%d is the inverse of %d)' % (EQV, 67, DOT, 65, EQV, 65, 14), 8.6, TX)
    + t(110, 108, 'c %s %d %s 12 %s %d %s 5   (all modulo 101)' % (EQV, SQ12[1], MIN, DOT, SQ12[0], EQV), 8.6, TX)
    + rect(40, 118, 140, 24, GL, G, 1.4, 8) + t(110, 134.5, 'the next output must be %d' % SQ12[3], 10, G, bold=True))
F['lcg'] = f12

HERE = os.path.dirname(os.path.abspath(__file__))
def list_and(L):
    L = [str(v) for v in L]
    return L[0] if len(L) == 1 else ', '.join(L[:-1]) + ' and ' + L[-1]
INLINE = {
    'PHI': lambda n: big(phi(n)),
    'GCD': lambda a, b: str(gcd(a, b)),
    'MUL': lambda a, b: big(a * b),
    'MOD': lambda x, n: str(x % n),
    'QR': lambda x, n: qr(x, n),
    'LIN': lambda a, x, c: big(a * x + c),
    'INV': lambda a, n: str(inv(a, n)),
    'POW': lambda a, e, n: str(pow(a, e, n)),
    'VAL': lambda a, e: big(a ** e),
    'CEIL': lambda a, b: str(-(-a // b)),
    'BINSUM': lambda e: binsum(e),
    'SQPROD': lambda a, e, n: sq_prod(a, e, n),
    'EUCLID': lambda a, b: euclid_lines(a, b),
    'FR': lambda a, b: fr_tex(Fr(a, b)),
    'DEC': lambda a, b, d: dec(Fr(a, b), d),
    'PW': lambda a, b, t_, d: dec(Fr(a, b) ** t_, d),
    'DEC1M': lambda a, b, t_, d: dec(1 - Fr(a, b) ** t_, d),
    'TMIN': lambda a, b, c, e: big(tmin(a, b, c, e)),
    'LN': lambda a, b, d: ln_dec(a, b, d),
    'LNRATIO': lambda a, b, c, e, d: ln_ratio(a, b, c, e, d),
    'TH': lambda w: str(th(w)),
    'THSAME': lambda w: list_and(th_same(w)),
    'THLIST': lambda *ws: th_list(ws),
    'THMAX': lambda n: str(max(th_counts(n))),
    'THMIN': lambda n: str(min(th_counts(n))),
    'BD': lambda n, k, d: dec(all_diff(n, k), d),
    'BR': lambda n, k, d: dec(repeat(n, k), d),
    'PAIRS': lambda k: big(pairs(k)),
    'PAIRSSCI': lambda k: sci2(pairs(k)),
    'XU': lambda n, k, d: dec(Fr(pairs(k), n), d),
    'XUSCI': lambda n, k: sci2f(Fr(pairs(k), n)),
    'XL': lambda n, k, d: xl(n, k, d),
    'KH': lambda n: big(k_half(n)),
    'FALL': lambda n, k: big(falling(n, k)),
    'EFIRST': lambda n, d: dec(e_first(n), d),
    'TWONLN2': lambda n, d: two_n_ln2(n, d),
    'R118': lambda n, d: r118(n, d),
    'R118SCI': lambda b: sci2(int(Fr(118, 100) * 2 ** (b // 2))),
    'SCI2': lambda b: sci2(2 ** b),
    'BINOM': lambda n, k: big(binom(n, k)),
    'BINR': lambda n, lo, hi, d: dec(bin_range(n, lo, hi), d),
    'PCT1M': lambda n, lo, hi, d: dec((1 - bin_range(n, lo, hi)) * 100, d),
    'LCG': lambda a, c, m, x, i: str(lcg_seq(a, c, m, x, i)[i]),
    'LCGONES': lambda a, c, m, x, n: str(sum(lcg_bits(a, c, m, x, n))),
    'LCGCHANGES': lambda a, c, m, x, n: str(changes(lcg_bits(a, c, m, x, n))),
    'BBSPERIOD': lambda p, q, s_: str(bbs_period(p, q, s_)),
    'NSQ': lambda n: str(len(squares(n))),
    'SQROOT': lambda x, n, i: str(sq_roots(x, n)[i]),
}
BLOCK = {
    'SQTABLE': lambda ind, a, e, n: sq_table(a, e, n, ind),
    'XTABLE': lambda ind, a, b: xtable_html(a, b, ind),
    'THTABLE': lambda ind, w: th_table(w, ind),
    'BTABLE': lambda ind, n, *ks: btable(n, ks, ind),
    'BOUNDTABLE': lambda ind, n, *ks: bound_table(n, ks, ind),
    'HALFTABLE': lambda ind: half_table(ind),
    'SIZETABLE': lambda ind: size_table(ind),
    'BITTABLE': lambda ind, n: bit_table(n, ind),
    'LCGTABLE': lambda ind, a, c, m, x, count: lcg_table(a, c, m, x, count, ind),
    'BBSTABLE': lambda ind, p, q, s_, count: bbs_table(p, q, s_, count, ind),
}
def arg(v):
    if re.fullmatch(r'-?\d+', v):
        return int(v)
    m = re.fullmatch(r'(\d+)\^(\d+)', v)
    return int(m.group(1)) ** int(m.group(2)) if m else v
def args(s_):
    return [arg(v) for v in s_.split(',')] if s_ else []
def expand(text, name):
    figs = re.findall(r'\[\[FIG:(\w+)\]\]', text)
    text = re.sub(r'\[\[FIG:(\w+)\]\]', lambda mm: '\n' + ' ' * 16 + F[mm.group(1)] + '\n' + ' ' * 12, text)
    count = [0]
    def block(mm):
        count[0] += 1
        return BLOCK[mm.group(2)](mm.group(1), *args(mm.group(3)))
    text = re.sub(r'^([ \t]*)\[\[(%s)(?::([\w,^-]+))?\]\][ \t]*$' % '|'.join(BLOCK), block, text, flags=re.M)
    def inline(mm):
        count[0] += 1
        return INLINE[mm.group(1)](*args(mm.group(2)))
    text = re.sub(r'\[\[(%s):([\w,^-]+)\]\]' % '|'.join(INLINE), inline, text)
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
