"""Number helpers and generated blocks for Number Theory 8 (used by build_parts.py).
Everything here is computed from the starting numbers, so a generated block cannot carry a typing slip.
verify.py has its own, separately written, helpers and does not import this file."""
import math

def gcd(a, b):
    return math.gcd(a, b)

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

def prime_factors(n):
    return [p for p, e in factorization(n)]

def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]

def big(n):
    """A number as it is printed inside math. Five digits or more get separators: 30{,}031. Shorter numbers do not: 9592."""
    s = '{:,}'.format(abs(n)).replace(',', '{,}') if abs(n) >= 10000 else str(abs(n))
    return ('-' if n < 0 else '') + s

def pf_tex(n):
    """The prime-power form of n as it is printed inside math: 2^2 \\cdot 3 \\cdot 5."""
    return ' \\cdot '.join(('%d^%d' % (p, e) if e < 10 else '%d^{%d}' % (p, e)) if e > 1 else str(p) for p, e in factorization(n))

def J(L):
    return ', '.join(str(v) for v in L)

# ── powers and orders (used by the parts of this sheet that return to Sheet 7) ──
def order(a, n):
    """The smallest k >= 1 with a^k = 1 modulo n. Only a unit has one."""
    assert n >= 2 and gcd(a, n) == 1, (a, n)
    k, v = 1, a % n
    while v != 1:
        v = v * a % n; k += 1
    return k

def qr(x, n):
    """x = q * n + r as it is printed inside math."""
    q, r = divmod(x, n)
    return '%s \\cdot %s + %s' % (big(q), big(n), big(r))

def lcm(a, b):
    return a * b // gcd(a, b)

def inv(a, n):
    """The inverse of a modulo n, as a number from 1 to n - 1 (0 when n = 1)."""
    assert gcd(a, n) == 1, (a, n)
    return next(v for v in range(n) if a * v % n == 1 % n)

# ── two remainders at once ──
def crt(a, m, b, n):
    """The smallest x >= 0 with x = a modulo m and x = b modulo n, found by walking through the class of b modulo n.
    None when there is no such x. A solution, when there is one, is below lcm(m, n)."""
    for x in range(b % n, lcm(m, n), n):
        if x % m == a % m:
            return x
    return None

def crt_many(pairs):
    """The smallest x >= 0 with x = a modulo n for every (a, n) in pairs, and the modulus the solutions repeat with.
    (None, L) when there is no solution."""
    x, L = 0, 1
    for a, n in pairs:
        x = crt(x, L, a, n)
        L = lcm(L, n)
        if x is None:
            return None, L
    return x, L

def cls(a, m, upto):
    """The numbers from 0 to upto - 1 that are congruent to a modulo m."""
    return list(range(a % m, upto, m))

def block_u(m, n):
    """The number n * n' with n' the inverse of n modulo m: it is 1 modulo m and 0 modulo n."""
    v = n * inv(n, m)
    assert v % m == 1 % m and v % n == 0
    return v

def block_v(m, n):
    """The number m * m' with m' the inverse of m modulo n: it is 0 modulo m and 1 modulo n."""
    return block_u(n, m)

def formula_rows(pairs):
    """For the formula with several moduli: one tuple (i, a, n, N_i, N_i mod n, y_i, a * N_i * y_i) per congruence."""
    N = 1
    for a, n in pairs:
        N *= n
    out = []
    for i, (a, n) in enumerate(pairs):
        Ni = N // n
        assert gcd(Ni, n) == 1, pairs
        y = inv(Ni, n)
        out.append((i + 1, a, n, Ni, Ni % n, y, a * Ni * y))
    return N, out

# ── generated tables ──
def walk_table(m, n, indent='            '):
    """The numbers 0, 1, ..., lcm(m, n) - 1 in a row, with their remainders modulo m and modulo n under them."""
    xs = range(lcm(m, n))
    out = [indent + '<div class="tbl-wrap"><table class="op-table row pv" aria-label="the remainders of the numbers from 0 to %d modulo %d and modulo %d">' % (len(xs) - 1, m, n),
           indent + '    <tr><th class="corner">$x$</th>' + ''.join('<th>%d</th>' % x for x in xs) + '</tr>']
    for k in (m, n):
        out.append(indent + '    <tr><th class="corner">$x \\bmod %d$</th>' % k + ''.join('<td>%d</td>' % (x % k) for x in xs) + '</tr>')
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def grid_table(m, n, units=False, indent='            '):
    """The grid of remainders: the row is x mod m, the column is x mod n, and the cell holds the smallest x >= 0 with that
    pair of remainders. A pair that no number has gets an empty, shaded cell (class zero). With units=True the cells that
    hold a unit modulo m * n are marked (class one), and so are the headings of the unit rows and unit columns (class u)."""
    out = [indent + '<div class="tbl-wrap"><table class="op-table crt" aria-label="the grid of remainders modulo %d and modulo %d">' % (m, n),
           indent + '    <tr><th class="corner"><i>r</i> \\ <i>s</i></th>' + ''.join('<th%s>%d</th>' % (' class="u"' if units and gcd(s, n) == 1 else '', s) for s in range(n)) + '</tr>']
    for r in range(m):
        cells = ''
        for s in range(n):
            x = crt(r, m, s, n)
            if x is None:
                cells += '<td class="zero"></td>'
            else:
                cells += '<td%s>%d</td>' % (' class="one"' if units and gcd(x, m * n) == 1 else '', x)
        out.append(indent + '    <tr><th%s>%d</th>' % (' class="u"' if units and gcd(r, m) == 1 else '', r) + cells + '</tr>')
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def formula_table(pairs, indent='            '):
    """The table for the formula with several moduli: N_i, its remainder, its inverse y_i and the term a_i * N_i * y_i."""
    N, rows = formula_rows(pairs)
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>Congruence</th><th>$N_i = N / n_i$</th><th>$N_i$ reduced modulo $n_i$</th><th>Inverse $y_i$ modulo $n_i$</th><th>Term $a_i N_i y_i$</th></tr>']
    for i, a, n, Ni, red, y, term in rows:
        why = '$%d$, since $%d \\equiv 1$' % (y, Ni) if red == 1 else '$%d$, since $%d \\cdot %d = %d = %s$' % (y, red, y, red * y, qr(red * y, n))
        out.append(indent + '    <tr><td>$x \\equiv %d \\pmod{%d}$</td><td>$%d$</td><td>$%s$</td><td>%s</td><td>$%d \\cdot %d \\cdot %d = %s$</td></tr>'
                   % (a, n, Ni, '%d = %s' % (Ni, qr(Ni, n)) if Ni >= n else str(Ni), why, a, Ni, y, big(term)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

if __name__ == '__main__':
    print(crt(2, 3, 3, 5), crt(3, 7, 5, 11), crt(1, 4, 3, 6), crt(1, 4, 2, 6), crt_many([(2, 3), (3, 5), (2, 7)]))
    print(block_u(7, 11), block_v(7, 11), cls(3, 5, 15), inv(7, 11), formula_rows([(2, 3), (3, 5), (2, 7)]))
    print(walk_table(3, 5, '')); print(grid_table(3, 5, False, '')); print(grid_table(4, 6, False, '')); print(grid_table(3, 5, True, ''))
    print(formula_table([(2, 3), (3, 5), (2, 7)], ''))
