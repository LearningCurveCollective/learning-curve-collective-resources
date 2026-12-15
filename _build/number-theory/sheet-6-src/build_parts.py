#!/usr/bin/env python3
"""Generated parts of Number Theory 6.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the three templates body_top.tpl.html, tabs_a.tpl.html and tabs_b.tpl.html and writes body_top.html,
  tabs_a.html and tabs_b.html, the parts that assemble.py reads. It fills in
    [[FIG:name]]          one of the twelve cheat-sheet figures (220 x 150), drawn below
    [[PHI:n]]             phi(n), the number of integers from 1 to n that are coprime to n
    [[UNITS:n]]           those integers, separated by commas (for n >= 2 they are the units modulo n)
    [[SHARED:n]]          the integers from 1 to n that share a factor with n
    [[NSHARED:n]]         how many of them there are
    [[PF:n]]              the prime-power form of n, as printed inside math (2^2 \\cdot 3 \\cdot 5)
    [[PRIMEFACTORS:n]]    the prime factors of n, separated by commas
    [[DIVS:n]]            the positive divisors of n, separated by commas
    [[NDIVS:n]]           how many there are
    [[MULTS:p,n]]         the multiples of p from 1 to n, separated by commas
    [[NMULT:p,n]]         how many there are
    [[WITHGCD:d,n]]       the integers a from 1 to n with gcd(a, n) = d
    [[PHISUM:n]]          the sum of phi(d) over the divisors d of n, written out: \\varphi(1) + \\varphi(2) + ...
    [[SUMPHI:n]]          the same sum with its values: 1 + 1 + 2 + 2 + 2 + 4
    [[BIG:n]]             n with separators from five digits on
    [[UNITROWS:lo,hi]]    (on its own line) a table: n, the integers from 1 to n coprime to n, and phi(n)
    [[PHIROWS:lo,hi]]     (on its own line) the values of phi in blocks of ten
    [[POWTABLE:p,kmax]]   (on its own line) phi of the powers p, p^2, ..., p^kmax
    [[BYGCD:n]]           (on its own line) the integers 1 to n sorted by their GCD with n
    [[FRACTABLE:n]]       (on its own line) the fractions 1/n to n/n in lowest terms, sorted by denominator
  so those numbers are computed and are never typed by hand.
  Edit text in the .tpl.html files and a figure here, then run assemble.py and verify.py."""
import math, os, re
from nt6 import (gcd, is_prime, coprimes, shared, phi, factorization, prime_factors, divisors, multiples, with_gcd, big, pf_tex,
                 unit_rows, phi_rows, pow_table, bygcd_table, frac_table)

G, GL, GO, GP, GT, BR, BB, BD, CO, TX, LG = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#8B6914', '#8B5E3C', '#F1E6DC', '#42260D', '#BC6C26', '#4A4A4A', '#C9C1B2'
RD, RL, RS = '#B71C1C', '#FFE3E3', '#C62828'
GREY = '#9A9A9A'
MIN, DOT, TIMES, CHECK, CROSS, PHI, NE, GE = '&#8722;', '&#183;', '&#215;', '&#10003;', '&#10007;', '&#966;', '&#8800;', '&#8805;'
SUP = {'2': '&#178;', '3': '&#179;'}
def r(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
def t(x, y, s, size=9, fill=TX, anchor='middle', bold=False):
    return '<text x="%s" y="%s" font-size="%s"%s fill="%s" text-anchor="%s">%s</text>' % (r(x), r(y), size, ' font-weight="700"' if bold else '', fill, anchor, s)
def rect(x, y, w, h, fill, stroke, sw=1.2, rx=0):
    return '<rect x="%s" y="%s" width="%s" height="%s"%s fill="%s" stroke="%s" stroke-width="%s"/>' % (r(x), r(y), r(w), r(h), ' rx="%s"' % rx if rx else '', fill, stroke, sw)
def line(x1, y1, x2, y2, stroke=LG, sw=1.2):
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>' % (r(x1), r(y1), r(x2), r(y2), stroke, sw)
def arc(x1, x2, y, h, stroke=G, sw=1.3):
    """An arch from (x1, y) to (x2, y) that rises h above the line."""
    return '<path d="M %s %s Q %s %s %s %s" fill="none" stroke="%s" stroke-width="%s"/>' % (r(x1), r(y), r((x1 + x2) / 2), r(y - 2 * h), r(x2), r(y), stroke, sw)
def J(L):
    return ', '.join(str(v) for v in L)
def pf_fig(n):
    """The prime-power form of n for a figure label: 2² · 3 · 5."""
    return (' %s ' % DOT).join(str(p) + (SUP[str(e)] if e > 1 else '') for p, e in factorization(n))

F = {}
UNIT = (GL, G, G)                 # fill, stroke, text colour of a number that is coprime to n
OUT = ('white', LG, GREY)         # a number that shares a factor with n
def strip(nums, x0, y0, w, h, size, style):
    """A row of numbered cells; style(a) gives (fill, stroke, text colour) for the number a."""
    s, cw = '', w / len(nums)
    for i, a in enumerate(nums):
        fill, stroke, col = style(a)
        s += rect(x0 + cw * i + 0.8, y0, cw - 1.6, h, fill, stroke, 1.1, 3) + t(x0 + cw * i + cw / 2, y0 + h - (h - size) / 2 - 1.5, a, size, col, bold=fill != 'white')
    return s

# 1. the definition: phi(10) = 4
N1 = 10
F['def'] = (t(110, 15, 'the numbers 1 to %d' % N1, 10, G, bold=True)
    + strip(range(1, N1 + 1), 10, 24, 200, 24, 10.5, lambda a: UNIT if gcd(a, N1) == 1 else OUT)
    + t(110, 68, 'coprime to %d: %s' % (N1, J(coprimes(N1))), 10, G, bold=True)
    + rect(60, 78, 100, 26, GL, G, 1.3, 7) + t(110, 96, '%s(%d) = %d' % (PHI, N1, phi(N1)), 12.5, G, bold=True)
    + t(110, 124, '%s(n): how many of 1, 2, ..., n are coprime to n' % PHI, 8.6, TX)
    + t(110, 140, 'for n %s 2: the number of units modulo n' % GE, 8.6, TX, bold=True))

# 2. the test: no prime factor of n divides a (n = 12)
N2 = 12
def st2(a):
    if a % 6 == 0: return (BB, BR, BD)
    if a % 2 == 0: return (RL, RS, RD)
    if a % 3 == 0: return (GP, GO, GT)
    return UNIT
F['test'] = (t(110, 14, '%d = %s: strike multiples of 2 and of 3' % (N2, pf_fig(N2)), 9.3, G, bold=True)
    + strip(range(1, N2 + 1), 8, 22, 204, 22, 9.5, st2)
    + rect(14, 54, 12, 10, RL, RS, 1) + t(30, 63, 'multiple of 2', 8.3, RD, 'start') + rect(88, 54, 12, 10, GP, GO, 1) + t(104, 63, 'multiple of 3', 8.3, GT, 'start') + rect(160, 54, 12, 10, BB, BR, 1) + t(176, 63, 'both', 8.3, BD, 'start')
    + t(110, 84, 'left over: %s' % J(coprimes(N2)), 10, G, bold=True)
    + rect(16, 94, 188, 34, GL, G, 1.2, 7) + t(110, 108, 'gcd(a, n) = 1 exactly when', 9, G, bold=True) + t(110, 121, 'no prime factor of n divides a', 9, G, bold=True)
    + t(110, 143, '%s(%d) = %d' % (PHI, N2, phi(N2)), 10, TX, bold=True))

# 3. a prime: phi(p) = p - 1; a composite number has fewer
P3, C3 = 7, 8
F['prime'] = (t(110, 13, 'p = %d, a prime' % P3, 9.5, G, bold=True)
    + strip(range(1, P3 + 1), 24, 19, 172, 20, 10, lambda a: UNIT if gcd(a, P3) == 1 else (RL, RS, RD))
    + t(110, 53, '%s(%d) = %d %s 1 = %d' % (PHI, P3, P3, MIN, phi(P3)), 10, G, bold=True)
    + t(110, 73, 'n = %d, composite' % C3, 9.5, RD, bold=True)
    + strip(range(1, C3 + 1), 24, 79, 172, 20, 10, lambda a: UNIT if gcd(a, C3) == 1 else (RL, RS, RD))
    + t(110, 113, '%s(%d) = %d, fewer than %d %s 1 = %d' % (PHI, C3, phi(C3), C3, MIN, C3 - 1), 10, RD, bold=True)
    + rect(22, 122, 176, 20, GL, G, 1.2, 6) + t(110, 136, '%s(n) = n %s 1 exactly when n is prime' % (PHI, MIN), 8.8, G, bold=True))

# 4. a prime power: phi(27) = 27 - 9 = 18
P4, K4 = 3, 3
N4 = P4 ** K4
f4 = t(110, 13, '1 to %d = %d%s, in rows of 9' % (N4, P4, SUP[str(K4)]), 9.5, G, bold=True)
for row in range(3):
    f4 += strip(range(9 * row + 1, 9 * row + 10), 11, 19 + 19 * row, 198, 17, 9, lambda a: (RL, RS, RD) if a % P4 == 0 else UNIT)
f4 += (t(110, 90, 'every third number is a multiple of %d: %d of them' % (P4, N4 // P4), 8.6, RD, bold=True)
    + rect(44, 98, 132, 24, GL, G, 1.3, 7) + t(110, 115, '%s(%d) = %d %s %d = %d' % (PHI, N4, N4, MIN, N4 // P4, phi(N4)), 11.5, G, bold=True)
    + t(110, 140, 'a prime power: strike the multiples of p, nothing else', 8.3, TX, bold=True))
F['power'] = f4

# 5. two primes: phi(15) = 15 - 3 - 5 + 1 = 8
P5, Q5 = 5, 3                         # rows of 5, three rows
N5 = P5 * Q5
def st5(a):
    if a % N5 == 0: return (BB, BR, BD)
    if a % P5 == 0: return (RL, RS, RD)
    if a % Q5 == 0: return (GP, GO, GT)
    return UNIT
f5 = t(110, 13, '1 to %d = %d %s %d, in rows of %d' % (N5, Q5, DOT, P5, P5), 9.5, G, bold=True)
for row in range(Q5):
    f5 += strip(range(P5 * row + 1, P5 * row + P5 + 1), 40, 19 + 19 * row, 140, 17, 9.5, st5)
f5 += (t(110, 88, 'multiples of %d: %d of them' % (P5, N5 // P5), 8.8, RD, bold=True)
    + t(110, 100, 'multiples of %d: %d of them' % (Q5, N5 // Q5), 8.8, GT, bold=True)
    + t(110, 112, '%d is in both lists' % N5, 8.8, BD, bold=True)
    + rect(16, 120, 188, 24, GL, G, 1.3, 7) + t(110, 136, '%s(%d) = %d %s %d %s %d + 1 = %d = %d %s %d' % (PHI, N5, N5, MIN, N5 // P5, MIN, N5 // Q5, phi(N5), Q5 - 1, DOT, P5 - 1), 9.6, G, bold=True))
F['pq'] = f5

# 6. two prime factors with powers: phi(36) = 36 - 18 - 12 + 6 = 12
N6 = 36
(P6, _e), (Q6, _f) = factorization(N6)
F['two'] = (t(110, 13, '%d = %s: count what is struck out' % (N6, pf_fig(N6)), 9.5, G, bold=True)
    + rect(30, 20, 160, 17, 'white', LG, 1, 5) + t(110, 32, '%d numbers, from 1 to %d' % (N6, N6), 9, TX, bold=True)
    + rect(30, 40, 160, 17, RL, RS, 1, 5) + t(110, 52, '%s %d multiples of %d' % (MIN, N6 // P6, P6), 9, RD, bold=True)
    + rect(30, 60, 160, 17, GP, GO, 1, 5) + t(110, 72, '%s %d multiples of %d' % (MIN, N6 // Q6, Q6), 9, GT, bold=True)
    + rect(30, 80, 160, 17, BB, BR, 1, 5) + t(110, 92, '+ %d multiples of %d, struck twice' % (N6 // (P6 * Q6), P6 * Q6), 9, BD, bold=True)
    + rect(22, 103, 176, 22, GL, G, 1.3, 7) + t(110, 118, '%s(%d) = %d %s %d %s %d + %d = %d' % (PHI, N6, N6, MIN, N6 // P6, MIN, N6 // Q6, N6 // (P6 * Q6), phi(N6)), 10, G, bold=True)
    + t(110, 141, 'the same as %d %s (1/%d) %s (%d/%d) = %d' % (N6, DOT, P6, DOT, Q6 - 1, Q6, phi(N6)), 8.8, TX, bold=True))

# 7. the general formula: phi(60) = phi(4) phi(3) phi(5) = 16
N7 = 60
parts7 = [p ** e for p, e in factorization(N7)]
f7 = t(110, 14, '%d = %s' % (N7, pf_fig(N7)), 10.5, G, bold=True)
for i, m in enumerate(parts7):
    x0 = 16 + 68 * i
    f7 += rect(x0, 22, 52, 28, GP, GO, 1.2, 6) + t(x0 + 26, 34, 'part %d' % m, 8, BD) + t(x0 + 26, 46, '%s(%d) = %d' % (PHI, m, phi(m)), 9.5, BD, bold=True)
    if i < len(parts7) - 1:
        f7 += t(x0 + 60, 41, TIMES, 11, TX, bold=True)
f7 += (rect(30, 60, 160, 24, GL, G, 1.3, 7) + t(110, 76, '%s(%d) = %s = %d' % (PHI, N7, (' %s ' % DOT).join(str(phi(m)) for m in parts7), phi(N7)), 11, G, bold=True)
    + t(110, 102, '%d %s %s = %d' % (N7, DOT, (' %s ' % DOT).join('(%d/%d)' % (p - 1, p) for p in prime_factors(N7)), phi(N7)), 9.3, TX, bold=True)
    + t(110, 122, 'for coprime parts, %s multiplies' % PHI, 8.8, TX) + t(110, 136, 'stated here, proved in Sheet 8', 8.8, TX, bold=True))
F['gen'] = f7

# 8. the rule needs coprime parts: 24 = 3 * 8 works, 24 = 4 * 6 does not
N8 = 24
F['notmult'] = (t(110, 13, 'two ways to split %d' % N8, 10, G, bold=True)
    + rect(10, 20, 200, 44, GL, G, 1.2, 6) + t(110, 36, '%d = 3 %s 8 and gcd(3, 8) = %d' % (N8, DOT, gcd(3, 8)), 9.5, G, bold=True)
    + t(110, 53, '%s(3) %s %s(8) = %d %s %d = %d = %s(%d) %s' % (PHI, DOT, PHI, phi(3), DOT, phi(8), phi(3) * phi(8), PHI, N8, CHECK), 9.5, G)
    + rect(10, 72, 200, 44, RL, RS, 1.2, 6) + t(110, 88, '%d = 4 %s 6 and gcd(4, 6) = %d' % (N8, DOT, gcd(4, 6)), 9.5, RD, bold=True)
    + t(110, 105, '%s(4) %s %s(6) = %d %s %d = %d, but %s(%d) = %d %s' % (PHI, DOT, PHI, phi(4), DOT, phi(6), phi(4) * phi(6), PHI, N8, phi(N8), CROSS), 9.5, RD)
    + t(110, 137, 'split n into coprime parts before you multiply', 8.8, TX, bold=True))

# 9. a and n - a: the units modulo 12 pair up
N9 = 12
U9 = coprimes(N9)
cw9 = 196 / (N9 - 1)
f9 = t(110, 13, 'a and %d %s a share the same GCD with %d' % (N9, MIN, N9), 9, G, bold=True)
for a in U9:
    if a < N9 - a:
        f9 += arc(12 + cw9 * (a - 1) + cw9 / 2, 12 + cw9 * (N9 - a - 1) + cw9 / 2, 52, 9 + 2.2 * (N9 - 2 * a))
f9 += strip(range(1, N9), 12, 52, 196, 20, 9.5, lambda a: UNIT if gcd(a, N9) == 1 else OUT)
f9 += (t(110, 90, ' and '.join('%d + %d = %d' % (a, N9 - a, N9) for a in U9 if a < N9 - a), 9.5, G, bold=True)
    + t(110, 106, 'the %d units make %d pairs' % (phi(N9), phi(N9) // 2), 9, TX)
    + rect(26, 116, 168, 22, GL, G, 1.2, 6) + t(110, 131, '%s(n) is even for every n %s 3' % (PHI, GE), 9.5, G, bold=True))
F['pair'] = f9

# 10. sort 1 to 12 by the GCD with 12
N10 = 12
f10 = t(110, 12, 'sort 1 to %d by gcd(a, %d)' % (N10, N10), 9.5, G, bold=True)
for i, d in enumerate(divisors(N10)):
    y0 = 17 + 18 * i
    L = with_gcd(d, N10)
    top = d == 1
    f10 += rect(10, y0, 200, 16, GL if top else 'white', G if top else LG, 1.1 if top else 0.8, 4)
    f10 += t(16, y0 + 11.5, 'gcd %d:' % d, 8.8, G if top else BD, 'start', bold=True) + t(62, y0 + 11.5, J(L), 8.8, G if top else TX, 'start', bold=top)
    f10 += t(204, y0 + 11.5, '%d = %s(%d)' % (len(L), PHI, N10 // d), 8.8, G if top else TX, 'end', bold=True)
f10 += t(110, 141, 'gcd(a, n) = d for exactly %s(n/d) numbers a' % PHI, 8.6, TX, bold=True)
F['bygcd'] = f10

# 11. Gauss: the sum of phi(d) over the divisors d of n is n
N11, M11 = 12, 10
D11 = divisors(N11)
f11 = t(110, 13, 'the divisors d of %d and %s(d)' % (N11, PHI), 9.5, G, bold=True)
x = 14
for d in D11:
    w = 16 * phi(d)
    f11 += rect(x, 21, w - 2, 22, GP if d < N11 else GL, GO if d < N11 else G, 1.2, 4) + t(x + w / 2 - 1, 36, phi(d), 10, BD if d < N11 else G, bold=True)
    f11 += t(x + w / 2 - 1, 55, 'd = %d' % d, 7.8, TX)
    x += w
f11 += (t(110, 76, ' + '.join(str(phi(d)) for d in D11) + ' = %d' % sum(phi(d) for d in D11), 11, G, bold=True)
    + t(110, 94, 'n = %d: %s = %d' % (M11, ' + '.join(str(phi(d)) for d in divisors(M11)), sum(phi(d) for d in divisors(M11))), 9.3, TX)
    + rect(18, 104, 184, 34, GL, G, 1.2, 7) + t(110, 118, 'add %s(d) over all divisors d of n:' % PHI, 9, G, bold=True) + t(110, 131, 'the total is n', 9.5, G, bold=True))
F['gauss'] = f11

# 12. n and phi(n) give p and q
P12, Q12 = 13, 17
N12, T12 = P12 * Q12, (P12 - 1) * (Q12 - 1)
F['rsa'] = (rect(24, 6, 172, 22, GP, GO, 1.3, 7) + t(110, 21, 'n = %d = p %s q and %s(n) = %d' % (N12, DOT, PHI, T12), 9.8, BD, bold=True)
    + t(110, 43, 'p + q = n %s %s(n) + 1' % (MIN, PHI), 9.3, TX)
    + rect(30, 49, 160, 20, 'white', LG, 1, 6) + t(110, 63, '%d %s %d + 1 = %d' % (N12, MIN, T12, N12 - T12 + 1), 10.5, TX, bold=True)
    + t(110, 84, 'two numbers with sum %d and product %d' % (P12 + Q12, N12), 9, TX)
    + rect(50, 90, 120, 22, GL, G, 1.3, 7) + t(110, 105, 'p = %d, q = %d' % (P12, Q12), 11.5, G, bold=True)
    + t(110, 126, 'check: %d %s %d = %d, %d %s %d = %d' % (P12, DOT, Q12, N12, P12 - 1, DOT, Q12 - 1, T12), 8.6, TX)
    + t(110, 142, 'knowing %s(n) is as good as knowing the factors' % PHI, 8.3, TX, bold=True))

HERE = os.path.dirname(os.path.abspath(__file__))
INLINE = {
    'PHI': lambda n: big(phi(n)),
    'UNITS': lambda n: J(coprimes(n)),
    'SHARED': lambda n: J(shared(n)),
    'NSHARED': lambda n: str(len(shared(n))),
    'PF': lambda n: pf_tex(n),
    'PRIMEFACTORS': lambda n: J(prime_factors(n)),
    'DIVS': lambda n: J(divisors(n)),
    'NDIVS': lambda n: str(len(divisors(n))),
    'MULTS': lambda p, n: J(multiples(p, n)),
    'NMULT': lambda p, n: big(n // p),
    'WITHGCD': lambda d, n: J(with_gcd(d, n)),
    'PHISUM': lambda n: ' + '.join('\\varphi(%d)' % d for d in divisors(n)),
    'SUMPHI': lambda n: ' + '.join(str(phi(d)) for d in divisors(n)),
    'BIG': lambda n: big(n),
}
BLOCK = {
    'UNITROWS': lambda ind, lo, hi: unit_rows(lo, hi, ind),
    'PHIROWS': lambda ind, lo, hi: phi_rows(lo, hi, ind),
    'POWTABLE': lambda ind, p, k: pow_table(p, k, ind),
    'BYGCD': lambda ind, n: bygcd_table(n, ind),
    'FRACTABLE': lambda ind, n: frac_table(n, ind),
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
