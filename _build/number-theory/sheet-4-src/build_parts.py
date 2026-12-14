#!/usr/bin/env python3
"""Generated parts of Number Theory 4.

Usage: python3 -B build_parts.py      (assemble.py runs this first)
  Reads the three templates body_top.tpl.html, tabs_a.tpl.html and tabs_b.tpl.html and writes body_top.html,
  tabs_a.html and tabs_b.html, the parts that assemble.py reads. It fills in
    [[FIG:name]]          one of the twelve cheat-sheet figures (220 x 150), drawn below
    [[PF:n]]              the prime-power form of n, as LaTeX without dollar signs:  2^3 \\cdot 3^2 \\cdot 5
    [[FLAT:n]]            the prime factorization written out:  2 \\cdot 2 \\cdot 2 \\cdot 3 \\cdot 3 \\cdot 5
    [[PRIMES:lo,hi]]      the primes from lo to hi, separated by commas
    [[NPRIMES:lo,hi]]     how many primes there are from lo to hi
    [[TAU:n]]             the number of positive divisors of n
    [[DIVS:n]]            the positive divisors of n, separated by commas
    [[DIVLINES:n]]        n divided by each prime p with p^2 <= n, stopping at the first one that divides n
    [[TRIAL:n]]           (on its own line) n factored by trial division, one division per row
    [[EUCLIDTABLE:k]]     (on its own line) the table of N = product + 1 for the first 1, 2, ..., k primes
    [[PITABLE]]           (on its own line) the table of pi(x), x / pi(x) and ln x
  so those numbers are computed and are never typed by hand.
  Edit text in the .tpl.html files and a figure here, then run assemble.py and verify.py."""
import math, os, re
from nt4 import is_prime, primes_between, factor, ppf, pf_tex, flat_tex, divisors, tau, divlines, trial_tex, euclid_table, pi_table, _sieve_count

G, GL, GO, GP, GT, BR, BB, BD, CO, TX, LG = '#21442B', '#D9EBDD', '#DDA25E', '#FCEFD8', '#8B6914', '#8B5E3C', '#F1E6DC', '#42260D', '#BC6C26', '#4A4A4A', '#C9C1B2'
RD, RL, RS = '#B71C1C', '#FFE3E3', '#C62828'
MIN, DOT, NMID, TIMES, CHECK, CROSS, DIV = '&#8722;', '&#183;', '&#8740;', '&#215;', '&#10003;', '&#10007;', '&#247;'
SUP = {'2': '&#178;', '3': '&#179;', '4': '&#8308;', '5': '&#8309;', '6': '&#8310;'}
def r(v):
    return ('%.1f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
def t(x, y, s, size=9, fill=TX, anchor='middle', bold=False):
    return '<text x="%s" y="%s" font-size="%s"%s fill="%s" text-anchor="%s">%s</text>' % (r(x), r(y), size, ' font-weight="700"' if bold else '', fill, anchor, s)
def rect(x, y, w, h, fill, stroke, sw=1.2, rx=0):
    return '<rect x="%s" y="%s" width="%s" height="%s"%s fill="%s" stroke="%s" stroke-width="%s"/>' % (r(x), r(y), r(w), r(h), ' rx="%s"' % rx if rx else '', fill, stroke, sw)
def line(x1, y1, x2, y2, stroke=LG, sw=1.2):
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"/>' % (r(x1), r(y1), r(x2), r(y2), stroke, sw)
def pw(p, e):
    """A prime power for a figure label: 2 with a raised 3."""
    return str(p) if e == 1 else str(p) + SUP[str(e)]
def ppf_label(n):
    return (' ' + DOT + ' ').join(pw(p, e) for p, e in ppf(n))

N0 = 360                                   # the running number of the sheet: 2^3 . 3^2 . 5
F = {}

# 1. primes, composites and the number 1
f1 = t(110, 16, 'prime: only 1 and itself divide it', 9.5, G, bold=True)
for i, p in enumerate(primes_between(2, 13)):
    f1 += rect(14 + 33 * i, 24, 28, 22, GL, G, 1.2, 5) + t(28 + 33 * i, 39, p, 10.5, G, bold=True)
f1 += t(110, 64, 'composite: splits into smaller factors', 9.5, GT, bold=True)
for i, c in enumerate((4, 6, 9)):
    a = factor(c)
    f1 += rect(14 + 66 * i, 72, 60, 22, GP, GO, 1.2, 5) + t(44 + 66 * i, 87, '%d = %d%s%d' % (c, a[0], DOT, a[1]), 10.5, BD, bold=True)
f1 += rect(50, 108, 120, 24, '#F4F1EA', LG, 1.1, 6) + t(110, 124, '1 is neither', 10, TX, bold=True) + t(110, 145, 'the primes start at 2', 8, TX)
F['prime'] = f1

# 2. the smallest divisor above 1 is prime
D91 = divisors(91)
f2 = t(110, 17, 'the divisors of 91', 10, G, bold=True)
for i, d in enumerate(D91):
    hit = (i == 1)
    f2 += rect(17 + 48 * i, 27, 42, 26, GP if hit else 'white', GO if hit else LG, 1.5 if hit else 1.1, 6) + t(38 + 48 * i, 44, d, 11.5, BD if hit else TX, bold=True)
f2 += (t(86, 70, 'the smallest one above 1', 8.5, GT, bold=True) + t(86, 82, 'is prime', 8.5, GT, bold=True)
    + rect(22, 96, 176, 26, GL, G, 1.2, 6) + t(110, 113, '91 = %d %s %d' % (D91[1], DOT, D91[2]), 11.5, G, bold=True)
    + t(110, 140, 'every n above 1 has a prime divisor', 8.5, TX))
F['pdiv'] = f2

# 3. the square-root test on 97
P97 = primes_between(2, math.isqrt(97))
nxt = primes_between(math.isqrt(97) + 1, 50)[0]
f3 = t(110, 17, 'is 97 prime?', 11, G, bold=True)
for i, p in enumerate(P97):
    f3 += rect(11 + 50 * i, 27, 46, 34, 'white', LG, 1.1, 6) + t(34 + 50 * i, 41, '%s %d' % (DIV, p), 10, TX, bold=True) + t(34 + 50 * i, 55, 'rem. %d' % (97 % p), 8.5, GT)
f3 += (t(110, 80, '%d%s = %d is more than 97: stop' % (nxt, SUP['2'], nxt * nxt), 9, BD, bold=True)
    + rect(50, 92, 120, 26, GL, G, 1.3, 6) + t(110, 109, '97 is prime', 11.5, G, bold=True)
    + t(110, 138, 'only primes up to the square root', 8.5, TX))
F['sqrt'] = f3

# 4. the sieve up to 30
f4 = t(110, 14, 'cross out multiples of 2, 3 and 5', 9.5, G, bold=True)
for n in range(1, 31):
    row, col = divmod(n - 1, 10)
    x, y = 10 + 20 * col, 22 + 24 * row
    if n == 1:
        f4 += rect(x, y, 18, 20, '#F4F1EA', LG, 0.9, 4) + t(x + 9, y + 14, n, 8.5, '#9A9A9A')
    elif is_prime(n):
        f4 += rect(x, y, 18, 20, GL, G, 1.3, 4) + t(x + 9, y + 14, n, 9, G, bold=True)
    else:
        f4 += rect(x, y, 18, 20, 'white', LG, 0.9, 4) + t(x + 9, y + 14, n, 8.5, '#B0A99A') + line(x + 3, y + 17, x + 15, y + 3, '#C9A98A', 1.1)
f4 += (t(110, 110, '%d primes are left' % len(primes_between(2, 30)), 9.5, BD, bold=True)
    + t(110, 126, '7%s = 49 is more than 30,' % SUP['2'], 8.5, TX) + t(110, 138, 'so the sieve stops after 5', 8.5, TX))
F['sieve'] = f4

# 5. Euclid's construction on the list 2, 3, 5
L5 = [2, 3, 5]
N5 = math.prod(L5) + 1
f5 = t(110, 19, '%s + 1 = %d' % ((' ' + DOT + ' ').join(map(str, L5)), N5), 12.5, G, bold=True)
for i, p in enumerate(L5):
    f5 += rect(14 + 66 * i, 32, 60, 36, 'white', LG, 1.1, 6) + t(44 + 66 * i, 47, '%d %s %d' % (N5, DIV, p), 10, TX, bold=True) + t(44 + 66 * i, 61, 'rem. %d' % (N5 % p), 9, GT, bold=True)
f5 += (t(110, 86, 'no prime on the list divides %d' % N5, 9, TX)
    + rect(30, 96, 160, 26, GP, GO, 1.4, 7) + t(110, 113, '%d is a new prime' % N5, 11, BD, bold=True)
    + t(110, 140, 'any list of primes misses one', 8.5, TX))
F['euclid'] = f5

# 6. Euclid's number for the first six primes is composite
L6 = primes_between(2, 13)
N6 = math.prod(L6) + 1
a6, b6 = factor(N6)
f6 = (t(110, 17, (DOT).join(map(str, L6)) + ' + 1', 11.5, G, bold=True)
    + t(110, 36, '= ' + '{:,}'.format(N6), 12, TX, bold=True)
    + rect(40, 46, 140, 28, RL, RS, 1.3, 7) + t(110, 64, '= %d %s %d' % (a6, DOT, b6), 12.5, RD, bold=True)
    + t(110, 91, 'N is not prime here', 9.5, RD, bold=True)
    + rect(22, 100, 176, 24, GL, G, 1.2, 6) + t(110, 116, '%d and %d are new primes' % (a6, b6), 10, G, bold=True)
    + t(110, 141, 'the new prime can be a factor of N', 8.5, TX))
F['notprime'] = f6

# 7. the share of the numbers up to x that are prime
XS = [10 ** k for k in range(2, 7)]
f7 = t(110, 14, 'share of the numbers up to x that are prime', 8.5, G, bold=True)
base, top = 118, 26
for i, x in enumerate(XS):
    share = 100.0 * _sieve_count(x) / x
    h = share * 3.2
    cx = 30 + 40 * i
    f7 += rect(cx - 13, base - h, 26, h, GL, G, 1.1) + t(cx, base - h - 4, ('%.1f' % share).rstrip('0').rstrip('.') + '%', 8.5, G, bold=True) + t(cx, base + 13, '10' + SUP[str(len(str(x)) - 1)], 9.5, TX, bold=True)
f7 += line(8, base, 212, base, TX, 1) + t(110, 145, 'fewer and fewer, but they never stop', 8.5, BD, bold=True)
F['thin'] = f7

# 8. Euclid's lemma, with an example and a non-example
F['lemma'] = (t(110, 16, 'p prime and p | ab', 10.5, G, bold=True) + t(110, 30, 'then p | a or p | b', 10.5, G, bold=True)
    + rect(14, 40, 192, 40, GL, G, 1.2, 6) + t(110, 56, '5 | 12%s35 and 5 %s 12' % (DOT, NMID), 9.5, G, bold=True) + t(110, 71, 'so 5 | 35', 9.5, G)
    + rect(14, 88, 192, 52, RL, RS, 1.2, 6) + t(110, 104, '6 | 4%s9, but 6 %s 4 and 6 %s 9' % (DOT, NMID, NMID), 9.5, RD, bold=True)
    + t(110, 119, '6 = 2%s3 is not prime, so the' % DOT, 8.5, RD) + t(110, 131, 'lemma does not apply', 8.5, RD))

# 9. a factor tree for 360
def node(x, y, s, prime):
    w = 12 + 6 * len(str(s))
    return rect(x - w / 2, y - 11, w, 17, GL if prime else 'white', G if prime else LG, 1.2 if prime else 1, 5) + t(x, y + 2, s, 10, G if prime else TX, bold=True)
f9 = ''
for (x1, y1, x2, y2) in ((110, 22, 62, 40), (110, 22, 158, 40), (62, 52, 34, 70), (62, 52, 90, 70), (158, 52, 138, 70), (158, 52, 182, 70),
                         (34, 82, 20, 100), (34, 82, 48, 100), (90, 82, 76, 100), (90, 82, 104, 100)):
    f9 += line(x1, y1, x2, y2, LG, 1.2)
f9 += node(110, 16, N0, False) + node(62, 46, 36, False) + node(158, 46, 10, False)
f9 += node(34, 76, 4, False) + node(90, 76, 9, False) + node(138, 76, 2, True) + node(182, 76, 5, True)
f9 += node(20, 106, 2, True) + node(48, 106, 2, True) + node(76, 106, 3, True) + node(104, 106, 3, True)
f9 += t(110, 131, '%d = %s' % (N0, ppf_label(N0)), 11.5, BD, bold=True) + t(110, 145, 'every route ends with the same primes', 8, TX)
F['fta'] = f9

# 10. the divisor test, as a table of exponents
P0 = [p for p, _ in ppf(N0)]                # 2, 3, 5
def expo(n, p):
    e = 0
    while n % p == 0:
        n //= p; e += 1
    return e
f10 = t(110, 14, 'compare exponents, prime by prime', 9.5, G, bold=True)
f10 += rect(12, 22, 196, 20, G, G, 1)
f10 += t(48, 36, 'prime', 9.5, 'white', bold=True)
for i, p in enumerate(P0):
    f10 += t(108 + 36 * i, 36, p, 10, 'white', bold=True)
rows10 = [(N0, None), (45, True), (48, False)]
for ri, (num, ok) in enumerate(rows10):
    y = 42 + 22 * ri
    f10 += rect(12, y, 196, 22, GP if ok is None else 'white', GO if ok is None else LG, 1.2 if ok is None else 0.9)
    f10 += t(48, y + 15, num, 10.5, BD if ok is None else TX, bold=True)
    for i, p in enumerate(P0):
        e = expo(num, p)
        over = ok is not None and e > expo(N0, p)
        f10 += t(108 + 36 * i, y + 15, e, 10.5, RD if over else (BD if ok is None else TX), bold=True)
    if ok is not None:
        f10 += t(196, y + 15, CHECK if ok else CROSS, 11, G if ok else RD, bold=True)
f10 += (t(110, 124, '45 | 360: no exponent is too large', 8.5, G, bold=True)
    + t(110, 138, '48 %s 360: it needs four 2s, 360 has three' % NMID, 8.5, RD, bold=True))
F['divtest'] = f10

# 11. counting the divisors of 360
f11 = t(110, 16, '%d = %s' % (N0, ppf_label(N0)), 11.5, G, bold=True)
cnt = 1
for i, (p, e) in enumerate(ppf(N0)):
    cnt *= e + 1
    f11 += rect(10 + 68 * i, 26, 64, 50, 'white', LG, 1.1, 6)
    f11 += t(42 + 68 * i, 40, 'copies of %d' % p, 8.5, TX)
    f11 += t(42 + 68 * i, 55, ', '.join(str(k) for k in range(e + 1)), 10, BD, bold=True)
    f11 += t(42 + 68 * i, 70, '%d choices' % (e + 1), 8.5, GT, bold=True)
f11 += (rect(34, 88, 152, 28, GP, GO, 1.4, 7) + t(110, 106, (' %s ' % TIMES).join(str(e + 1) for _, e in ppf(N0)) + ' = %d divisors' % cnt, 11.5, BD, bold=True)
    + t(110, 136, 'one choice for each prime', 8.5, TX))
F['tau'] = f11

# 12. the square root of 2 is not a fraction
F['sqrt2'] = (t(110, 18, 'suppose a%s = 2b%s' % (SUP['2'], SUP['2']), 12, G, bold=True)
    + rect(10, 30, 96, 46, GL, G, 1.2, 6) + t(58, 46, '2s in a%s' % SUP['2'], 9.5, G, bold=True) + t(58, 60, 'twice a count:', 8.5, G) + t(58, 71, 'even', 9.5, G, bold=True)
    + rect(114, 30, 96, 46, GP, GO, 1.2, 6) + t(162, 46, '2s in 2b%s' % SUP['2'], 9.5, BD, bold=True) + t(162, 60, 'one more than that:', 8.5, BD) + t(162, 71, 'odd', 9.5, BD, bold=True)
    + rect(22, 88, 176, 26, RL, RS, 1.2, 6) + t(110, 105, 'one number, two counts', 10, RD, bold=True)
    + t(110, 132, 'so no fraction squares to 2', 9, TX, bold=True))

HERE = os.path.dirname(os.path.abspath(__file__))
INLINE = {
    'PF': lambda n: pf_tex(n),
    'FLAT': lambda n: flat_tex(n),
    'TAU': lambda n: str(tau(n)),
    'DIVS': lambda n: ', '.join(str(d) for d in divisors(n)),
    'DIVLINES': lambda n: divlines(n),
    'PRIMES': lambda lo, hi: ', '.join(str(p) for p in primes_between(lo, hi)),
    'NPRIMES': lambda lo, hi: str(len(primes_between(lo, hi))),
}
def expand(text, name):
    figs = re.findall(r'\[\[FIG:(\w+)\]\]', text)
    text = re.sub(r'\[\[FIG:(\w+)\]\]', lambda mm: '\n' + ' ' * 16 + F[mm.group(1)] + '\n' + ' ' * 12, text)
    count = [0]
    def block(mm):
        count[0] += 1
        indent, kind, arg = mm.group(1), mm.group(2), mm.group(3)
        if kind == 'EUCLIDTABLE':
            return euclid_table(int(arg), indent)
        if kind == 'PITABLE':
            return pi_table(indent)
        return indent + trial_tex(int(arg))
    text = re.sub(r'^([ \t]*)\[\[(TRIAL|EUCLIDTABLE|PITABLE)(?::(\d+))?\]\][ \t]*$', block, text, flags=re.M)
    def inline(mm):
        count[0] += 1
        return INLINE[mm.group(1)](*[int(v) for v in mm.group(2).split(',')])
    text = re.sub(r'\[\[(PF|FLAT|TAU|DIVS|DIVLINES|PRIMES|NPRIMES):([\d,]+)\]\]', inline, text)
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
