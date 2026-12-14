"""Number helpers and generated blocks for Number Theory 4 (used by build_parts.py).
Everything here is computed from the starting numbers, so a generated block cannot carry a typing slip.
verify.py has its own, separately written, helpers and does not import this file."""
import math

def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True

def primes_between(lo, hi):
    return [p for p in range(max(lo, 2), hi + 1) if is_prime(p)]

def factor(n):
    """The prime factors of n in nondecreasing order, by trial division."""
    out, d = [], 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out

def ppf(n):
    """Prime-power form as a list of (prime, exponent)."""
    out = []
    for p in factor(n):
        if out and out[-1][0] == p:
            out[-1][1] += 1
        else:
            out.append([p, 1])
    return [tuple(x) for x in out]

def pf_tex(n):
    """2^3 \\cdot 3^2 \\cdot 5"""
    return ' \\cdot '.join(('%d^%d' % (p, e)) if e > 1 else str(p) for p, e in ppf(n))

def flat_tex(n):
    """2 \\cdot 2 \\cdot 2 \\cdot 3 \\cdot 3 \\cdot 5"""
    return ' \\cdot '.join(str(p) for p in factor(n))

def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]

def tau(n):
    t = 1
    for _, e in ppf(n):
        t *= e + 1
    return t

def isqrt_bound(n):
    """The largest s with s*s <= n."""
    return math.isqrt(n)

def trial_tex(n):
    """Trial division as one aligned display: 360 = 2 . 180, 180 = 2 . 90, ..."""
    rows, m = [], n
    for p in factor(n)[:-1]:
        rows.append('%d &amp;= %d \\cdot %d' % (m, p, m // p))
        m //= p
    return '$$\\begin{aligned} ' + ' \\\\ '.join(rows) + ' \\end{aligned}$$'

def divlines(n):
    """n divided by each prime p with p*p <= n, as inline formulas: $97 = 48(2) + 1$, ... Stops after the first prime that divides n."""
    out = []
    for p in primes_between(2, math.isqrt(n)):
        out.append('$%d = %d(%d) + %d$' % (n, n // p, p, n % p))
        if n % p == 0:
            break
    return ', '.join(out)

def euclid_table(k, indent):
    """The first k primes, taken as a list: N = product + 1 and its factorization."""
    P = primes_between(2, 60)[:k]
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>The list</th><th>$N$ = product $+\\ 1$</th><th>$N$ in primes</th><th>A prime not on the list</th></tr>']
    prod = 1
    for i, p in enumerate(P):
        prod *= p
        N = prod + 1
        f = factor(N)
        lst = ', '.join(str(x) for x in P[:i + 1]) if i < 4 else '2, 3, 5, \\ldots, %d' % p
        how = '$%s$ is prime' % big(N) if len(f) == 1 else '$%s = %s$' % (big(N), ' \\cdot '.join(big(x) for x in f))
        out.append(indent + '    <tr><td>$%s$</td><td>$%s$</td><td>%s</td><td>$%s$</td></tr>' % (lst, big(N), how, big(f[0])))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def pi_count(x):
    return len(primes_between(2, x))

PI_X = (10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6)
def _sieve_count(x):
    s = bytearray([1]) * (x + 1)
    s[0:2] = b'\x00\x00'
    for p in range(2, math.isqrt(x) + 1):
        if s[p]:
            s[p * p::p] = bytearray(len(s[p * p::p]))
    return sum(s)

def big(n):
    """A number as it is printed inside math. Five digits or more get separators: 30{,}031. Shorter numbers do not: 9592."""
    return '{:,}'.format(n).replace(',', '{,}') if n >= 10000 else str(n)

def pi_table(indent):
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>$x$</th><th>$\\pi(x)$, the primes up to $x$</th><th>$x \\div \\pi(x)$: one number in &hellip; is prime</th><th>$\\ln x$</th></tr>']
    for x in PI_X:
        c = _sieve_count(x)
        out.append(indent + '    <tr><td>$%s$</td><td>$%s$</td><td>$%.1f$</td><td>$%.1f$</td></tr>' % (big(x), big(c), x / c, math.log(x)))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

if __name__ == '__main__':
    for n in (360, 252, 3960, 1400, 2940, 30031, 221, 223, 97, 91):
        print(n, factor(n), pf_tex(n), tau(n))
    print(divlines(97)); print(divlines(221)); print(trial_tex(360))
    print(euclid_table(8, '')); print(pi_table(''))
