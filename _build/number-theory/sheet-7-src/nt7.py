"""Number helpers and generated blocks for Number Theory 7 (used by build_parts.py).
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

# ── powers and orders ──
def order(a, n):
    """The smallest k >= 1 with a^k = 1 modulo n. Only a unit has one."""
    assert n >= 2 and gcd(a, n) == 1, (a, n)
    k, v = 1, a % n
    while v != 1:
        v = v * a % n; k += 1
    return k

def powers(a, n, k):
    """a^1, a^2, ..., a^k reduced modulo n."""
    out, v = [], 1
    for _ in range(k):
        v = v * a % n
        out.append(v)
    return out

def cycle(a, n):
    """The powers of the unit a modulo n, up to the first 1."""
    return powers(a, n, order(a, n))

def row(a, n):
    """a times each unit, reduced modulo n: one row of the times table, over the units."""
    return [a * u % n for u in coprimes(n)]

def prods(a, n):
    """a times each unit, before reducing."""
    return [a * u for u in coprimes(n)]

def orders(n):
    return [order(u, n) for u in coprimes(n)]

def with_order(d, n):
    return [u for u in coprimes(n) if order(u, n) == d]

def proots(n):
    """The units whose order is phi(n)."""
    return with_order(phi(n), n)

def qr(x, n):
    """x = q * n + r as it is printed inside math."""
    q, r = divmod(x, n)
    return '%s \\cdot %s + %s' % (big(q), big(n), big(r))

# ── binary forms and square and multiply ──
def binary(e):
    return bin(e)[2:]

def bin_tex(e):
    """The binary form of e as it is printed inside math, with the subscript 2: 1101_2."""
    return binary(e) + '_2'

def binsum(e):
    """e as a sum of different powers of 2, largest first: 8 + 4 + 1."""
    return ' + '.join(str(1 << i) for i in range(e.bit_length() - 1, -1, -1) if e >> i & 1)

def nbits(e):
    return e.bit_length()

def ones(e):
    return binary(e).count('1')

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
    $3 \\cdot 81 = 243 \\equiv 43$, then $43 \\cdot 61 = 2623 \\equiv 23$."""
    used = sq_used(a, e, n)
    assert len(used) >= 2, (a, e, n)
    cur, pieces = used[0], []
    for v in used[1:]:
        p = cur * v
        pieces.append('$%d \\cdot %d = %s%s$' % (cur, v, big(p), '' if p < n else ' \\equiv %d' % (p % n)))
        cur = p % n
    assert cur == pow(a, e, n)
    return ', then '.join(pieces)

def cost_rows(es, indent='            '):
    """One row per exponent e: its binary form, the digits b, the ones s, the direct count e - 1 and the square-and-multiply count."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>$e$</th><th>Binary form</th><th>Digits $b$</th><th>Ones $s$</th><th>Direct: $e - 1$</th><th>Square and multiply: $(b - 1) + (s - 1)$</th></tr>']
    for e in es:
        b, s = nbits(e), ones(e)
        out.append(indent + '    <tr><td>$%s$</td><td>$%s$</td><td>$%d$</td><td>$%d$</td><td>$%s$</td><td>$%d + %d = %d$</td></tr>'
                   % (big(e), bin_tex(e), b, s, big(e - 1), b - 1, s - 1, b + s - 2))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

# ── tables for tabs 1 to 3 ──
def mul_row(a, n, indent='            '):
    """One row per unit u modulo n: the product a * u and its remainder modulo n."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>Unit $u$</th><th>$%d \\cdot u$</th><th>Remainder modulo $%d$</th></tr>' % (a, n)]
    for u in coprimes(n):
        out.append(indent + '    <tr><td>$%d$</td><td>$%d \\cdot %d = %d$</td><td>$%d$</td></tr>' % (u, a, u, a * u, a * u % n))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def pow_rows(n, indent='            '):
    """The powers of every unit modulo n, for the exponents 1 to 2 * phi(n). A cell that holds 1 is marked (class one)."""
    ks = range(1, 2 * phi(n) + 1)
    out = [indent + '<div class="tbl-wrap"><table class="op-table row pv" aria-label="powers of the units modulo %d">' % n,
           indent + '    <tr><th class="corner">$k$</th>' + ''.join('<th>%d</th>' % k for k in ks) + '</tr>']
    for a in coprimes(n):
        out.append(indent + '    <tr><th class="corner">$%d^k$</th>' % a + ''.join('<td%s>%d</td>' % (' class="one"' if v == 1 else '', v) for v in powers(a, n, len(ks))) + '</tr>')
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def ord_table(n, indent='            '):
    """One row per unit a modulo n: its powers up to the first 1, and its order."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>Unit $a$</th><th>$a^1, a^2, a^3, \\ldots$ modulo $%d$, up to the first $1$</th><th>Order of $a$</th></tr>' % n]
    for a in coprimes(n):
        out.append(indent + '    <tr><td>$%d$</td><td>$%s$</td><td>$%d$</td></tr>' % (a, J(cycle(a, n)), order(a, n)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

if __name__ == '__main__':
    print(orders(7), orders(10), {a: order(a, 13) for a in coprimes(13)}, proots(7), proots(13), with_order(4, 13))
    print(row(3, 7), prods(7, 10), row(7, 10), row(2, 10), cycle(3, 10), powers(2, 10, 8))
    print(bin_tex(13), binsum(13), nbits(1000000), ones(1000000), qr(2187, 55))
    for a, e, n in ((3, 13, 100), (2, 90, 91), (18, 23, 55), (2, 45, 77), (11, 28, 37), (2, 220, 221), (42, 23, 55)):
        print(sq_table(a, e, n, '')); print(sq_prod(a, e, n), pow(a, e, n))
    print(cost_rows([13, 23, 90, 1000, 1000000], '')); print(mul_row(3, 7, '')); print(pow_rows(10, '')); print(ord_table(7, ''))
