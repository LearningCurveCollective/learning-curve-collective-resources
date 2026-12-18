"""Number helpers and generated blocks for Number Theory 9 (used by build_parts.py).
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

# ── RSA ──
def key(p, q, e):
    """The numbers of an RSA key built from the primes p and q and the public exponent e."""
    assert is_prime(p) and is_prime(q) and p != q, (p, q)
    n, f = p * q, (p - 1) * (q - 1)
    assert gcd(e, f) == 1 and 1 < e < f, (p, q, e)
    return {'p': p, 'q': q, 'n': n, 'phi': f, 'e': e, 'd': inv(e, f), 'L': lcm(p - 1, q - 1)}

def fixed(n, e):
    """The messages from 0 to n - 1 that encryption leaves unchanged."""
    return [m for m in range(n) if pow(m, e, n) == m]

def usable(f):
    """The exponents e from 1 to f that are coprime to f."""
    return [e for e in range(1, f + 1) if gcd(e, f) == 1]

def map_width(p, q):
    """How many messages go in one line of the table of m -> m^e mod pq (the same rule as mpWidth in app.js)."""
    n, M = p * q, max(p, q)
    return n if n <= 11 else (M if M >= 7 else 2 * M)

def chunk_table(label, top, bottom, heads, cells, width, indent):
    """A two-row table cut into pieces of `width` columns, with an empty row between the pieces.
    heads and cells are lists of (class, text)."""
    out = [indent + '<div class="tbl-wrap"><table class="op-table row pv" aria-label="%s">' % label]
    for k in range(0, len(heads), width):
        if k:
            out.append(indent + '    <tr class="gap"><td colspan="%d"></td></tr>' % (width + 1))
        out.append(indent + '    <tr><th class="corner">%s</th>' % top + ''.join('<th%s>%s</th>' % (' class="%s"' % c if c else '', t) for c, t in heads[k:k + width]) + '</tr>')
        out.append(indent + '    <tr><th class="corner">%s</th>' % bottom + ''.join('<td%s>%s</td>' % (' class="%s"' % c if c else '', t) for c, t in cells[k:k + width]) + '</tr>')
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def perm_table(n, e, indent='            '):
    """Every message m from 0 to n - 1 with c = m^e mod n under it, in lines of map_width messages.
    A message that shares a factor with n is marked in its m row (class nu), and a message that encryption
    leaves unchanged is marked in its c row (class one)."""
    (p, _), (q, _) = factorization(n)
    heads = [('nu' if gcd(m, n) > 1 else '', str(m)) for m in range(n)]
    cells = [('one' if pow(m, e, n) == m else '', str(pow(m, e, n))) for m in range(n)]
    return chunk_table('every message m from 0 to %d and its ciphertext c with the exponent %d modulo %d' % (n - 1, e, n),
                       '$m$', '$c$', heads, cells, map_width(p, q), indent)

PAIRS_WIDTH = 8

def pairs_table(f, indent='            '):
    """Every exponent e from 2 to f - 1 that is coprime to f, with its inverse d modulo f under it.
    An exponent that is its own inverse is marked (class one)."""
    es = [e for e in usable(f) if e > 1]
    heads = [('', str(e)) for e in es]
    cells = [('one' if inv(e, f) == e else '', str(inv(e, f))) for e in es]
    return chunk_table('every exponent e that is coprime to %d and its inverse d modulo %d' % (f, f), '$e$', '$d$', heads, cells, PAIRS_WIDTH, indent)

def one_digit(lg):
    """10^lg rounded to one significant digit, as (mantissa, exponent): 10^19.27 gives (2, 19)."""
    k = math.floor(lg)
    m = round(10 ** (lg - k))
    return (1, k + 1) if m == 10 else (m, k)

def sci(lg):
    """10^lg to one significant digit as it is printed inside math: 2 \\times 10^{19}, 10^{77}."""
    m, k = one_digit(lg)
    return ('10^{%d}' % k) if m == 1 else '%d \\times 10^{%d}' % (m, k)

COST_BITS = [11, 64, 128, 512, 1024, 2048]
YEAR = 31557600          # seconds in a year of 365.25 days
def cost_rows():
    """(binary digits b, decimal digits, owner's multiplications 2b - 2, log10 of the candidates sqrt(2^b), log10 of the years at 10^9 per second)."""
    out = []
    for b in COST_BITS:
        lg = b / 2 * math.log10(2)
        out.append((b, len(str(2 ** b - 1)), 2 * b - 2, lg, lg - 9 - math.log10(YEAR)))
    return out

def cost_table(indent='            '):
    """The work of the key's owner and the work of trial division, by the size of the modulus."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>Binary digits of $n$</th><th>Decimal digits of $n$, at most</th><th>Owner: multiplications to decrypt, at most</th><th>Trial division: candidates, up to about</th><th>Time for the trial divisions at one billion per second</th></tr>']
    for b, D, mul, lg, lgy in cost_rows():
        if lg < 3:
            cand, time = '$%d$' % round(10 ** lg), 'far less than a second'
        else:
            cand = '$%s$' % sci(lg)
            if lgy < 0:
                m, k = one_digit(lg - 9)
                assert k == 0, (b, m, k)
                time = 'about %d seconds' % m
            elif lgy < 4:
                m, k = one_digit(lgy)
                time = 'about %s years' % '{:,}'.format(m * 10 ** k)
            else:
                time = 'about $%s$ years' % sci(lgy)
        out.append(indent + '    <tr><td>$%d$</td><td>$%d$</td><td>$%d$</td><td>%s</td><td>%s</td></tr>' % (b, D, mul, cand, time))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

if __name__ == '__main__':
    print(key(5, 11, 7), key(43, 47, 17), fixed(55, 7), usable(40))
    print(sq_table(7, 23, 55, '')); print(sq_prod(7, 23, 55)); print(xtable_html(1932, 17, '')); print(euclid_lines(1932, 17))
    print(perm_table(33, 3, '')); print(cost_table(''))
