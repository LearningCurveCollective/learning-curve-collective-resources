"""Number helpers and generated blocks for Number Theory 6 (used by build_parts.py).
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

def shared(n):
    """The numbers from 1 to n that share a factor with n."""
    return [a for a in range(1, n + 1) if gcd(a, n) > 1]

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

def multiples(p, n):
    """The multiples of p from 1 to n."""
    return list(range(p, n + 1, p))

def with_gcd(d, n):
    """The numbers a from 1 to n with gcd(a, n) = d."""
    return [a for a in range(1, n + 1) if gcd(a, n) == d]

def big(n):
    """A number as it is printed inside math. Five digits or more get separators: 30{,}031. Shorter numbers do not: 9592."""
    s = '{:,}'.format(abs(n)).replace(',', '{,}') if abs(n) >= 10000 else str(abs(n))
    return ('-' if n < 0 else '') + s

def pf_tex(n):
    """The prime-power form of n as it is printed inside math: 2^2 \\cdot 3 \\cdot 5."""
    return ' \\cdot '.join(('%d^%d' % (p, e) if e < 10 else '%d^{%d}' % (p, e)) if e > 1 else str(p) for p, e in factorization(n))

def J(L):
    return ', '.join(str(v) for v in L)

def unit_rows(lo, hi, indent='            '):
    """One row per n: the numbers from 1 to n that are coprime to n, and how many there are."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>$n$</th><th>Numbers from $1$ to $n$ that are coprime to $n$</th><th>$\\varphi(n)$</th></tr>']
    for n in range(lo, hi + 1):
        out.append(indent + '    <tr><td>$%d$</td><td>$%s$</td><td>$%d$</td></tr>' % (n, J(coprimes(n)), phi(n)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def phi_rows(lo, hi, indent='            '):
    """The values of phi in blocks of ten: n above, phi(n) below. A prime n is marked (class one)."""
    out = []
    for a in range(lo, hi + 1, 10):
        b = min(hi, a + 9)
        out += [indent + '<div class="tbl-wrap"><table class="op-table row pv" aria-label="phi of n for n from %d to %d">' % (a, b),
                indent + '    <tr><th class="corner">$n$</th>' + ''.join('<th>%d</th>' % n for n in range(a, b + 1)) + '</tr>',
                indent + '    <tr><th class="corner">$\\varphi(n)$</th>' + ''.join('<td%s>%d</td>' % (' class="one"' if is_prime(n) else '', phi(n)) for n in range(a, b + 1)) + '</tr>',
                indent + '</table></div>']
    return '\n'.join(out)

def pow_table(p, kmax, indent='            '):
    """One row per power of the prime p: p^k, how many multiples of p there are up to p^k, and phi(p^k)."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>$k$</th><th>$%d^k$</th><th>Multiples of $%d$ from $1$ to $%d^k$</th><th>$\\varphi(%d^k)$</th></tr>' % (p, p, p, p)]
    for k in range(1, kmax + 1):
        n = p ** k
        out.append(indent + '    <tr><td>$%d$</td><td>$%s$</td><td>$%s$</td><td>$%s - %s = %s$</td></tr>' % (k, big(n), big(n // p), big(n), big(n // p), big(n - n // p)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def bygcd_table(n, indent='            '):
    """The numbers 1 to n sorted by their GCD with n: one row per divisor d of n."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>$d$</th><th>Numbers $a$ from $1$ to $%d$ with $\\gcd(a, %d) = d$</th><th>How many</th><th>$\\varphi(%d / d)$</th></tr>' % (n, n, n)]
    for d in divisors(n):
        L = with_gcd(d, n)
        out.append(indent + '    <tr><td>$%d$</td><td>$%s$</td><td>$%d$</td><td>$\\varphi(%d) = %d$</td></tr>' % (d, J(L), len(L), n // d, phi(n // d)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def frac_table(n, indent='            '):
    """The fractions 1/n, ..., n/n in lowest terms, sorted by the denominator they end with."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>Denominator $d$ in lowest terms</th><th>The fractions $\\frac{a}{%d}$ that reduce to it</th><th>How many</th><th>$\\varphi(d)$</th></tr>' % n]
    for d in divisors(n):
        L = with_gcd(n // d, n)
        fr = ', '.join('$\\frac{%d}{%d}%s$' % (a, n, '' if d == n else ' = \\frac{%d}{%d}' % (a // (n // d), d)) for a in L)
        out.append(indent + '    <tr><td>$%d$</td><td>%s</td><td>$%d$</td><td>$\\varphi(%d) = %d$</td></tr>' % (d, fr, len(L), d, phi(d)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

if __name__ == '__main__':
    print([phi(n) for n in range(1, 31)])
    print(coprimes(12), shared(12), factorization(360), pf_tex(360), pf_tex(1024), divisors(12), multiples(3, 15), with_gcd(2, 12))
    print(unit_rows(1, 4, '')); print(phi_rows(1, 20, '')); print(pow_table(3, 4, '')); print(bygcd_table(12, '')); print(frac_table(12, ''))
