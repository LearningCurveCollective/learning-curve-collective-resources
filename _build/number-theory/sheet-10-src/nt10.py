"""Number helpers and generated blocks for Number Theory 10 (used by build_parts.py).
Everything here is computed from the starting numbers, so a generated block cannot carry a typing slip.
verify.py has its own, separately written, helpers and does not import this file."""
import math

def gcd(a, b):
    return math.gcd(a, b)

def lcm(a, b):
    return a * b // gcd(a, b)

def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True

def coprimes(n):
    """The numbers from 1 to n that are coprime to n. For n >= 2 these are the units modulo n."""
    return [a for a in range(1, n + 1) if gcd(a, n) == 1]

def phi(n):
    return len(coprimes(n))

def factorization(n):
    """[(p, e), ...] with the primes in increasing order."""
    out, d = [], 2
    while d * d <= n:
        if n % d == 0:
            e = 0
            while n % d == 0:
                n //= d; e += 1
            out.append((d, e))
        d += 1
    if n > 1:
        out.append((n, 1))
    return out

def big(n):
    """A number as it is printed inside math. Five digits or more get separators: 30{,}031. Shorter numbers do not: 9592."""
    s = '{:,}'.format(abs(n)).replace(',', '{,}') if abs(n) >= 10000 else str(abs(n))
    return ('-' if n < 0 else '') + s

def pf_tex(n):
    """The prime-power form of n as it is printed inside math: 2^2 \\cdot 3 \\cdot 5."""
    return ' \\cdot '.join(('%d^%d' % (p, e) if e < 10 else '%d^{%d}' % (p, e)) if e > 1 else str(p) for p, e in factorization(n))

def J(L):
    return ', '.join(str(v) for v in L)

def qr(x, n):
    """x = q * n + r as it is printed inside math."""
    q, r = divmod(x, n)
    return '%s \\cdot %s + %s' % (big(q), big(n), big(r))

def inv(a, n):
    """The inverse of a modulo n, as a number from 1 to n - 1 (0 when n = 1)."""
    assert gcd(a, n) == 1, (a, n)
    return next(v for v in range(n) if a * v % n == 1 % n)

# ── two remainders at once (Sheet 8) ──
def crt(a, m, b, n):
    """The smallest x >= 0 with x = a modulo m and x = b modulo n, found by walking through the class of b modulo n.
    None when there is no such x."""
    for x in range(b % n, lcm(m, n), n):
        if x % m == a % m:
            return x
    return None

def crt_many(pairs):
    """The smallest x >= 0 with x = a modulo n for every (a, n) in pairs, and the modulus the solutions repeat with."""
    x, L = 0, 1
    for a, n in pairs:
        x = crt(x, L, a, n)
        L = lcm(L, n)
        if x is None:
            return None, L
    return x, L

# ── Euclid and the extended table (Sheets 2, 3 and 5) ──
def euclid(a, b):
    """The lines of Euclid's algorithm on a > b > 0 as (A, B, q, r): A = q * B + r, down to r = 0."""
    out = []
    while b:
        q, r = divmod(a, b)
        out.append((a, b, q, r))
        a, b = b, r
    return out

def xtable(a, b):
    """Rows (k, r_k, q_k, x_k, y_k) of the extended Euclidean table (Sheet 3), including the final row with r = 0."""
    rows = [[0, a, None, 1, 0], [1, b, None, 0, 1]]
    while rows[-1][1] != 0:
        p, c = rows[-2], rows[-1]
        q = p[1] // c[1]
        c[2] = q
        rows.append([c[0] + 1, p[1] - q * c[1], None, p[3] - q * c[3], p[4] - q * c[4]])
    return [tuple(r) for r in rows]

def bezout(a, b):
    """(g, x, y) with ax + by = g from the table: the row above the zero row."""
    k, g, q, x, y = xtable(a, b)[-2]
    return g, x, y

def euclid_lines(a, b):
    """Euclid's algorithm as text with one formula per line: $1932 = 113 \\cdot 17 + 11$, then ..."""
    return ', then '.join('$%s = %s \\cdot %s + %s$' % (big(A), big(q), big(B), big(r)) for A, B, q, r in euclid(a, b))

def xtable_html(a, b, indent='            '):
    """The extended Euclidean table as HTML (the layout of Sheets 3 and 5). Every row is checked in its last column."""
    rows = xtable(a, b)
    out = [indent + '<div class="tbl-wrap"><table class="rep xt">',
           indent + '    <tr><th>$k$</th><th>$q_k$</th><th>$r_k$</th><th>$x_k$</th><th>$y_k$</th><th class="chk">check: $%d\\,x_k + %d\\,y_k$</th></tr>' % (a, b)]
    last = len(rows) - 2
    for (k, r, q, x, y) in rows:
        c = ' class="ans"' if k == last else (' class="zero"' if r == 0 else '')
        out.append(indent + '    <tr%s><td>$%d$</td><td>%s</td><td>$%d$</td><td>$%d$</td><td>$%d$</td><td class="chk">$%d(%d) + %d(%d) = %d$</td></tr>'
                   % (c, k, ('$%d$' % q) if q is not None else '', r, x, y, a, x, b, y, r))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

# ── binary forms and square and multiply (Sheet 7) ──
def binary(e):
    return bin(e)[2:]

def binsum(e):
    """e as a sum of different powers of 2, largest first: 16 + 4 + 2 + 1."""
    return ' + '.join(str(1 << i) for i in range(e.bit_length() - 1, -1, -1) if e >> i & 1)

def nbits(e):
    return e.bit_length()

def ones(e):
    return binary(e).count('1')

def muls(e):
    """Multiplications that square and multiply uses for the exponent e: (binary digits - 1) + (ones - 1) (Sheet 7, Theorem 9)."""
    return nbits(e) - 1 + ones(e) - 1

def pw(base, k):
    """A power as it is printed inside math: 3^8, 3^{16}."""
    return '%s^%d' % (base, k) if k < 10 else '%s^{%d}' % (base, k)

def sq_chain(a, e, n):
    """The repeated squarings for a^e modulo n. One entry per binary digit of e, from the exponent 1 up:
    (exponent, value reduced modulo n, the value that was squared, its square before reducing, binary digit, exact).
    exact is True while no reduction has happened yet, so the value is the true power."""
    out, v, exact = [], a % n, a < n
    for i in range(e.bit_length()):
        if i == 0:
            out.append((1, v, None, None, e & 1, exact))
        else:
            prev, sq = v, v * v
            v = sq % n
            prev_exact, exact = exact, exact and sq < n
            out.append((1 << i, v, prev, sq, e >> i & 1, prev_exact))
    return out

def sq_table(a, e, n, indent='            '):
    """The square-and-multiply table for a^e modulo n: each squaring with its reduction, the binary digit of e, and whether the row is used."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp sq">',
           indent + '    <tr><th>Exponent</th><th>Power of $%d$, reduced modulo $%d$</th><th>Binary digit of $%d$</th><th>Used</th></tr>' % (a, n, e)]
    for ex, v, prev, sq, bit, exact in sq_chain(a, e, n):
        if prev is None:
            work = '%s = %d' % (pw(a, 1), v) if a < n else '%s \\equiv %d' % (pw(a, 1), v)
        else:
            rel = '=' if exact else '\\equiv'
            lhs = pw(a, ex) if ex == 2 and prev == a else '%s %s %d^2' % (pw(a, ex), rel, prev)
            work = '%s = %s' % (lhs, big(sq)) + ('' if sq < n else ' \\equiv %d' % v)
        out.append(indent + '    <tr%s><td>$%d$</td><td>$%s$</td><td>$%d$</td><td>%s</td></tr>' % (' class="used"' if bit else '', ex, work, bit, 'yes' if bit else 'no'))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def sq_used(a, e, n):
    """The reduced powers in the rows marked yes, from the exponent 1 up."""
    return [v for ex, v, prev, sq, bit, exact in sq_chain(a, e, n) if bit]

def sq_prod(a, e, n):
    """The running product of the rows marked yes, as text with its own formulas:
    $7 \\cdot 49 = 343 \\equiv 13$, then $13 \\cdot 36 = 468 \\equiv 28$."""
    used = sq_used(a, e, n)
    assert len(used) >= 2, (a, e, n)
    cur, pieces = used[0], []
    for v in used[1:]:
        p = cur * v
        pieces.append('$%d \\cdot %d = %s%s$' % (cur, v, big(p), '' if p < n else ' \\equiv %d' % (p % n)))
        cur = p % n
    assert cur == pow(a, e, n)
    return ', then '.join(pieces)


def one_digit(lg):
    """10^lg rounded to one significant digit, as (mantissa, exponent): 10^19.27 gives (2, 19)."""
    k = math.floor(lg)
    m = round(10 ** (lg - k))
    return (1, k + 1) if m == 10 else (m, k)

def sci(lg):
    """10^lg to one significant digit as it is printed inside math: 2 \\times 10^{19}, 10^{77}."""
    m, k = one_digit(lg)
    return ('10^{%d}' % k) if m == 1 else '%d \\times 10^{%d}' % (m, k)


# ── probability ──
from fractions import Fraction as Fr

def fr_tex(x):
    """A reduced fraction as it is printed inside math: \\frac{8}{11}; a whole number is printed as it is."""
    x = Fr(x)
    return big(x.numerator) if x.denominator == 1 else '\\frac{%s}{%s}' % (big(x.numerator), big(x.denominator))

def dec(x, d):
    """x rounded to d decimal places, as it is printed: 0.5073. x may be a Fraction (rounded exactly) or a float."""
    if isinstance(x, float):
        y = x * 10 ** d
        assert abs(y - math.floor(y) - 0.5) > 1e-6, ('too close to a rounding boundary', x, d)
        q = int(math.floor(y + 0.5))
    else:
        y = Fr(x) * 10 ** d
        assert y - math.floor(y) != Fr(1, 2), ('exactly on a rounding boundary', x, d)
        q = int(math.floor(y + Fr(1, 2)))
    assert q >= 0, x
    if d == 0:
        return str(q)
    s = str(q).rjust(d + 1, '0')
    return s[:-d] + '.' + s[-d:]

from decimal import Decimal as D, getcontext, ROUND_HALF_EVEN
getcontext().prec = 60
def dec_d(x, d):
    """A real number (Decimal, computed to 60 digits) rounded to d decimal places, as it is printed; a minus sign is kept."""
    x = D(x)
    y = abs(x) * 10 ** d
    fl = int(y)
    assert abs(y - fl - D('0.5')) > D('1e-20'), ('too close to a rounding boundary', x, d)
    q = fl + (1 if y - fl > D('0.5') else 0)
    sgn = '-' if x < 0 and q != 0 else ''
    if d == 0:
        return sgn + str(q)
    t_ = str(q).rjust(d + 1, '0')
    return sgn + t_[:-d] + '.' + t_[-d:]
def Dfr(x):
    x = Fr(x)
    return D(x.numerator) / D(x.denominator)
def xl(N, k, d):
    """The lower bound 1 - e^(-k(k-1)/(2N)) of Theorem 7, to d decimal places."""
    return dec_d(1 - (-D(k * (k - 1)) / D(2 * N)).exp(), d)
def ln_dec(a, b, d):
    """ln(a / b) to d decimal places."""
    return dec_d((D(a) / D(b)).ln(), d)
def ln_ratio(a, b, c, e, d):
    """ln(a / b) / ln(c / e) to d decimal places."""
    return dec_d((D(a) / D(b)).ln() / (D(c) / D(e)).ln(), d)
def two_n_ln2(N, d):
    return dec_d(D(2 * N) * D(2).ln(), d)
def r118(N, d):
    """1.18 sqrt(N) to d decimal places."""
    return dec_d(D('1.18') * D(N).sqrt(), d)
def sci2f(x, sig=2):
    """A positive number below 1 to `sig` significant digits as it is printed inside math: 2.9 \\times 10^{-21}."""
    x = Fr(x)
    assert 0 < x < 1
    k = 0
    while x * 10 ** k < 1:
        k += 1
    m = x * 10 ** k * 10 ** (sig - 1)
    q = int(math.floor(m + Fr(1, 2)))
    assert m - math.floor(m) != Fr(1, 2)
    if q == 10 ** sig:
        q //= 10; k -= 1
    t_ = str(q)
    return '%s \\times 10^{-%d}' % (t_[0] + ('.' + t_[1:] if sig > 1 else ''), k)
def tmin(a, b, c, e):
    """The smallest t >= 1 with (a/b)^t <= c/e."""
    t_, p_, lim = 1, Fr(a, b), Fr(c, e)
    while p_ > lim:
        p_ *= Fr(a, b); t_ += 1
    return t_
def e_first(N):
    """The average number of draws up to and including the first repeat: the sum of P(the first k draws are all different) for k = 0, ..., N."""
    tot, p_ = Fr(0), Fr(1)
    for k in range(0, N + 1):
        tot += p_
        p_ *= Fr(N - k, N)
    return tot
def falling(N, k):
    out = 1
    for i in range(k):
        out *= N - i
    return out
def sq_roots(x, n):
    """The square roots of x modulo n, in increasing order."""
    return [y for y in range(n) if (y * y - x) % n == 0]

def pct(x, d=1):
    """x as a percentage with d decimal places, without the sign: 50.7."""
    return dec(x * 100, d)

def sci2(x, sig=2):
    """A large whole number to `sig` significant digits as it is printed inside math: 3.4 \\times 10^{38}."""
    x = int(x)
    k = len(str(x)) - 1
    m = Fr(x, 10 ** k) * 10 ** (sig - 1)
    q = int(math.floor(m + Fr(1, 2)))
    if q == 10 ** sig:
        q //= 10; k += 1
    s = str(q)
    return '%s \\times 10^{%d}' % (s[0] + ('.' + s[1:] if sig > 1 else ''), k)

def binom(n, k):
    return math.comb(n, k)

def bin_range(n, lo, hi):
    """The probability that n fair bits hold from lo to hi ones."""
    return Fr(sum(binom(n, j) for j in range(lo, hi + 1)), 2 ** n)

def all_diff(N, k):
    """The probability that k independent draws from N equally likely values are all different."""
    p = Fr(1)
    for i in range(k):
        p *= Fr(N - i, N)
    return p

def repeat(N, k):
    return 1 - all_diff(N, k)

def k_half(N):
    """The smallest number of draws for which a repeat has probability at least 1/2."""
    k, p = 1, 1.0
    while True:
        p *= (N - k) / N
        k += 1
        if 1 - p >= 0.5:
            break
    assert repeat(N, k) >= Fr(1, 2) > repeat(N, k - 1) if N <= 5000 else True
    return k

def pairs(k):
    return k * (k - 1) // 2

def exp_low(N, k):
    """The lower bound 1 - e^(-k(k-1)/(2N)) of Theorem 6, as a float."""
    return 1 - math.exp(-k * (k - 1) / (2 * N))

def sqrt_rule(N):
    """The positive solution of k(k - 1) = 2 N ln 2, as a float: the bound of Theorem 6 reaches 1/2 from there on."""
    return (1 + math.sqrt(1 + 8 * N * math.log(2))) / 2

# ── the toy hash: start with h = 7; for each letter, add its number and cube modulo 101 ──
TH_START, TH_MOD = 7, 101
def letter(ch):
    assert 'A' <= ch <= 'Z', ch
    return ord(ch) - 65
def th_steps(word):
    """One entry per letter: (letter, its number a, h before, h + a, the cube, h after)."""
    out, h = [], TH_START
    for ch in word:
        a = letter(ch); s = h + a; c = s ** 3
        out.append((ch, a, h, s, c, c % TH_MOD)); h = c % TH_MOD
    return out
def th(word):
    return th_steps(word)[-1][5]
def words(length):
    if length == 0:
        return ['']
    return [w + chr(65 + i) for w in words(length - 1) for i in range(26)]
def th_same(word, length=2):
    """The words of the given length with the fingerprint of `word`, in alphabetical order."""
    t = th(word)
    return [w for w in words(length) if th(w) == t]
def th_counts(length):
    """How many words of the given length have each fingerprint from 0 to 100."""
    c = [0] * TH_MOD
    for w in words(length):
        c[th(w)] += 1
    return c
def th_table(word, indent='            '):
    """The toy hash of a word, one letter per row."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp th">',
           indent + '    <tr><th>Letter</th><th>Its number $a$</th><th>Add: $h + a$</th><th>Cube</th><th>Reduce modulo $101$: the new $h$</th></tr>']
    for ch, a, h, s, c, h2 in th_steps(word):
        out.append(indent + '    <tr><td>%s</td><td>$%d$</td><td>$%d + %d = %d$</td><td>$%d^3 = %s$</td><td>$%s = %s$, so $h = %d$</td></tr>'
                   % (ch, a, h, a, s, s, big(c), big(c), qr(c, TH_MOD), h2))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

# ── tables of the birthday problem ──
def btable(N, ks, indent='            '):
    out = [indent + '<div class="tbl-wrap"><table class="cmp bd">',
           indent + '    <tr><th>Draws $k$</th><th>Pairs $\\frac{k(k - 1)}{2}$</th><th>All different</th><th>At least one repeat</th></tr>']
    for k in ks:
        out.append(indent + '    <tr><td>$%d$</td><td>$%d$</td><td>$%s$</td><td>$%s$</td></tr>' % (k, pairs(k), dec(all_diff(N, k), 4), dec(repeat(N, k), 4)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

HALF_N = [101, 365, 1000, 65536, 1000000]
def k_rule(N):
    """The smallest k with k(k - 1) >= 2 N ln 2: from there on, Theorem 7 (B) gives a repeat probability of at least 1/2."""
    k = int(math.ceil(sqrt_rule(N)))
    lim = D(2 * N) * D(2).ln()
    assert k * (k - 1) >= lim > (k - 1) * (k - 2), (N, k)
    return k
def half_table(indent='            '):
    """For several N: the smallest k with a repeat at least as likely as not, the smallest k that Theorem 7 (B) accepts, and 1.18 sqrt(N)."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp bd">',
           indent + '    <tr><th>Values $N$</th><th>Smallest $k$ with $P(\\text{a repeat}) \\ge \\frac{1}{2}$</th><th>Smallest $k$ with $k(k - 1) \\ge 2N \\ln 2$</th><th>Estimate $1.18\\sqrt{N}$</th></tr>']
    for N in HALF_N:
        out.append(indent + '    <tr><td>$%s$</td><td>$%s$</td><td>$%s$</td><td>$%s$</td></tr>' % (big(N), big(k_half(N)), big(k_rule(N)), r118(N, 1)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def bound_table(N, ks, indent='            '):
    """For N values and several k: x = pairs / N, the lower bound of Theorem 7, the exact probability of a repeat, and the upper bound of Theorem 6."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp bd">',
           indent + '    <tr><th>Draws $k$</th><th>$x = \\frac{k(k - 1)}{2N}$</th><th>Lower bound $1 - e^{-x}$</th><th>Exact $P(\\text{a repeat})$</th><th>Upper bound $x$</th></tr>']
    for k in ks:
        x = dec(Fr(pairs(k), N), 4)
        assert Fr(pairs(k), N) < 1, (N, k)
        out.append(indent + '    <tr><td>$%d$</td><td>$\\frac{%d}{%s} \\approx %s$</td><td>$%s$</td><td>$%s$</td><td>$%s$</td></tr>' % (k, pairs(k), big(N), x, xl(N, k, 4), dec(repeat(N, k), 4), x))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

SIZES = [(16, 'a toy size'), (32, 'a toy size'), (64, 'too short for a fingerprint'), (128, 'MD5'), (160, 'SHA-1'), (256, 'SHA-256')]
def size_table(indent='            '):
    """Fingerprints of b binary digits: how many there are, and the number of draws at which a repeat becomes likely."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp bd">',
           indent + '    <tr><th>Binary digits $b$</th><th>Fingerprints $N = 2^b$</th><th>A repeat is likely after about $2^{b/2}$ draws</th><th>Example</th></tr>']
    for b, name in SIZES:
        n = ('$2^{%d} = %s$' % (b, big(2 ** b))) if b <= 32 else ('$2^{%d} \\approx %s$' % (b, sci2(2 ** b)))
        h = ('$2^{%d} = %s$' % (b // 2, big(2 ** (b // 2)))) if b <= 64 else ('$2^{%d} \\approx %s$' % (b // 2, sci2(2 ** (b // 2))))
        out.append(indent + '    <tr><td>$%d$</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (b, n, h, name))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def bit_table(n, indent='            '):
    """The number of strings of n bits with j ones, and the probability, for j from 0 to n."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp bd">',
           indent + '    <tr><th>Ones $j$</th><th>Strings $\\binom{%d}{j}$</th><th>Probability</th></tr>' % n]
    for j in range(n + 1):
        c = binom(n, j)
        out.append(indent + '    <tr><td>$%d$</td><td>$%d$</td><td>$\\frac{%d}{%s} \\approx %s$</td></tr>' % (j, c, c, big(2 ** n), dec(Fr(c, 2 ** n), 4)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

# ── generators ──
def lcg_seq(a, c, m, x, count):
    """x_0, x_1, ..., x_count of the rule x -> (a x + c) mod m."""
    out = [x]
    for _ in range(count):
        x = (a * x + c) % m; out.append(x)
    return out
def lcg_table(a, c, m, x, count, indent='            '):
    out = [indent + '<div class="tbl-wrap"><table class="cmp bd">',
           indent + '    <tr><th>Step $i$</th><th>Work modulo $%d$</th><th>$x_i$</th><th>Bit: $x_i \\bmod 2$</th></tr>' % m]
    seq = lcg_seq(a, c, m, x, count)
    out.append(indent + '    <tr><td>$0$</td><td>the seed</td><td>$%d$</td><td>$%d$</td></tr>' % (x, x % 2))
    for i in range(1, count + 1):
        v = a * seq[i - 1] + c
        work = '$%d \\cdot %d + %d = %s$' % (a, seq[i - 1], c, big(v)) + (', and $%s = %s$' % (big(v), qr(v, m)) if v >= m else '')
        out.append(indent + '    <tr><td>$%d$</td><td>%s</td><td>$%d$</td><td>$%d$</td></tr>' % (i, work, seq[i], seq[i] % 2))
    out.append(indent + '</table></div>')
    return '\n'.join(out)
def lcg_period(a, c, m, x):
    """The number of steps until the state x comes back (the rule is one-to-one when gcd(a, m) = 1)."""
    assert gcd(a, m) == 1
    y, k = (a * x + c) % m, 1
    while y != x:
        y = (a * y + c) % m; k += 1
    return k
def bbs_seq(p, q, s, count):
    """x_0 = s^2 mod n, then x_(i+1) = x_i^2 mod n, for n = pq: the states x_0, ..., x_count."""
    n = p * q
    assert is_prime(p) and is_prime(q) and p != q and p % 4 == 3 and q % 4 == 3 and gcd(s, n) == 1, (p, q, s)
    x = s * s % n; out = [x]
    for _ in range(count):
        x = x * x % n; out.append(x)
    return out
def bbs_table(p, q, s, count, indent='            '):
    n = p * q
    seq = bbs_seq(p, q, s, count)
    out = [indent + '<div class="tbl-wrap"><table class="cmp bd">',
           indent + '    <tr><th>Step $i$</th><th>Work modulo $%d$</th><th>$x_i$</th><th>Bit: $x_i \\bmod 2$</th></tr>' % n]
    prev = s
    for i, x in enumerate(seq):
        sq = prev * prev
        work = '$%d^2 = %s$' % (prev, big(sq)) + (', and $%s = %s$' % (big(sq), qr(sq, n)) if sq >= n else '')
        out.append(indent + '    <tr><td>$%d$</td><td>%s</td><td>$%d$</td><td>$%d$</td></tr>' % (i, work, x, x % 2))
        prev = x
    out.append(indent + '</table></div>')
    return '\n'.join(out)
def bbs_period(p, q, s):
    seq = bbs_seq(p, q, s, 0)
    x0 = seq[0]; x, k = x0 * x0 % (p * q), 1
    while x != x0:
        x = x * x % (p * q); k += 1
    return k
def squares(n):
    """The squares modulo n that are units: the different values of x^2 mod n for x coprime to n."""
    return sorted(set(x * x % n for x in range(1, n) if gcd(x, n) == 1))

def lcg_bits(a, c, m, x, count):
    """The last binary digits of the outputs x_1, ..., x_count (the seed x_0 is not an output)."""
    return [v % 2 for v in lcg_seq(a, c, m, x, count)[1:]]
def changes(bits):
    """The number of places where a bit differs from the bit before it."""
    return sum(1 for i in range(1, len(bits)) if bits[i] != bits[i - 1])
def th_list(ws):
    """Words with their toy fingerprints, as text: ONE $33$, TWO $1$."""
    return ', '.join('%s $%d$' % (w, th(w)) for w in ws)

if __name__ == '__main__':
    print(th('NO'), th_same('NO'), max(th_counts(2)), min(th_counts(2)))
    print(dec(repeat(365, 23), 4), k_half(101), k_half(365), sci2(2 ** 128), sci2(2 ** 256), dec(bin_range(100, 40, 60), 4))
    print(lcg_seq(12, 5, 101, 10, 6), lcg_period(12, 5, 101, 10), bbs_seq(11, 23, 3, 8), bbs_period(11, 23, 3), len(squares(253)))
    print(th_table('NO', '')); print(btable(365, [10, 23], '')); print(size_table('')); print(half_table(''))
