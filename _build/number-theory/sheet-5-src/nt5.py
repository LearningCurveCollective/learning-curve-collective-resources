"""Number helpers and generated blocks for Number Theory 5 (used by build_parts.py).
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

def inverse(a, n):
    """The inverse of a modulo n as a number from 0 to n - 1, or None when there is none."""
    if n < 2 or gcd(a, n) != 1:
        return None
    return pow(a % n, -1, n)

def units(n):
    """The classes from 1 to n - 1 that have an inverse modulo n."""
    return [a for a in range(1, n) if gcd(a, n) == 1]

def zero_divisors(n):
    """The classes from 1 to n - 1 that have no inverse modulo n."""
    return [a for a in range(1, n) if gcd(a, n) > 1]

def partner(a, n):
    """The smallest b from 1 to n - 1 with ab = 0 modulo n, or None when a is a unit."""
    for b in range(1, n):
        if (a * b) % n == 0:
            return b
    return None

def sqrt1(n):
    """The solutions of x^2 = 1 modulo n, from 0 to n - 1."""
    return [x for x in range(n) if (x * x) % n == 1]

def solutions(a, b, n):
    """The solutions of ax = b modulo n, from 0 to n - 1."""
    return [x for x in range(n) if (a * x - b) % n == 0]

def fact_mod(n):
    """(n - 1)! modulo n."""
    return math.factorial(n - 1) % n

def euclid(a, b):
    """The lines of Euclid's algorithm on a > b > 0 as (A, B, q, r): A = q(B) + r, down to r = 0."""
    out = []
    while b:
        q, r = divmod(a, b)
        out.append((a, b, q, r))
        a, b = b, r
    return out

def xtable(a, b):
    """Rows (k, r_k, q_k, x_k, y_k) of the extended Euclidean table (Sheet 3), including the final row with r = 0.
    Row 0 has no quotient (None). q_k is the quotient of line k, which divides r_(k-1) by r_k; the last row has none."""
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

def big(n):
    """A number as it is printed inside math. Five digits or more get separators: 30{,}031. Shorter numbers do not: 9592."""
    s = '{:,}'.format(abs(n)).replace(',', '{,}') if abs(n) >= 10000 else str(abs(n))
    return ('-' if n < 0 else '') + s

def euclid_tex(a, b):
    """Euclid's algorithm as one aligned display: 60 = 3(17) + 9, ..."""
    rows = ['%d &amp;= %d(%d) + %d' % (A, q, B, r) for A, B, q, r in euclid(a, b)]
    return '$$\\begin{aligned} ' + ' \\\\ '.join(rows) + ' \\end{aligned}$$'

def xtable_html(a, b, indent='            '):
    """The extended Euclidean table as HTML (the layout of Sheet 3). Every row is checked in its last column."""
    rows = xtable(a, b)
    out = [indent + '<div class="tbl-wrap"><table class="rep xt">',
           indent + '    <tr><th>$k$</th><th>$q_k$</th><th>$r_k$</th><th>$x_k$</th><th>$y_k$</th><th class="chk">check: $%d\\,x_k + %d\\,y_k$</th></tr>' % (a, b)]
    last = len(rows) - 2
    for (k, r, q, x, y) in rows:
        cls = ' class="ans"' if k == last else (' class="zero"' if r == 0 else '')
        out.append(indent + '    <tr%s><td>$%d$</td><td>%s</td><td>$%d$</td><td>$%d$</td><td>$%d$</td><td class="chk">$%d(%d) + %d(%d) = %d$</td></tr>'
                   % (cls, k, ('$%d$' % q) if q is not None else '', r, x, y, a, x, b, y, r))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def row_table(a, n, indent='            '):
    """The row of the times table modulo n for one class a: x from 0 to n - 1 above, a*x mod n below.
    A product 1 is gold (class one); a product 0 with x > 0 is red (class zero)."""
    out = [indent + '<div class="tbl-wrap"><table class="op-table row" aria-label="the products %d times x modulo %d">' % (a, n),
           indent + '    <tr><th class="corner">$x$</th>' + ''.join('<th>%d</th>' % x for x in range(n)) + '</tr>',
           indent + '    <tr><th class="corner">$%d x \\bmod %d$</th>' % (a, n) + ''.join(
               '<td%s>%d</td>' % (' class="one"' if (a * x) % n == 1 else (' class="zero"' if x and (a * x) % n == 0 else ''), (a * x) % n) for x in range(n)) + '</tr>',
           indent + '</table></div>']
    return '\n'.join(out)

def mul_table(n, indent='            '):
    """The multiplication table of the nonzero classes modulo n. Products 0 are red, products 1 are gold.
    A row label is green for a unit and red for a zero divisor."""
    out = [indent + '<table class="op-table mt" aria-label="multiplication modulo %d">' % n,
           indent + '    <tr><th class="corner">$\\times$</th>' + ''.join('<th>%d</th>' % x for x in range(1, n)) + '</tr>']
    for a in range(1, n):
        cells = ''.join('<td%s>%d</td>' % (' class="one"' if (a * x) % n == 1 else (' class="zero"' if (a * x) % n == 0 else ''), (a * x) % n) for x in range(1, n))
        out.append(indent + '    <tr><th class="%s">%d</th>%s</tr>' % ('u' if gcd(a, n) == 1 else 'z', a, cells))
    out.append(indent + '</table>')
    return '\n'.join(out)

def unit_table(n, indent='            '):
    """One row per class a from 1 to n - 1: gcd(a, n), then its inverse (a unit) or a partner b with ab = 0 (a zero divisor)."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">',
           indent + '    <tr><th>$a$</th><th>$\\gcd(a, %d)$</th><th>Unit or zero divisor?</th><th>Why</th></tr>' % n]
    for a in range(1, n):
        g = gcd(a, n)
        if g == 1:
            x = inverse(a, n)
            out.append(indent + '    <tr><td>$%d$</td><td>$%d$</td><td>unit</td><td>$%d \\cdot %d = %d \\equiv 1 \\pmod{%d}$</td></tr>' % (a, g, a, x, a * x, n))
        else:
            b = partner(a, n)
            out.append(indent + '    <tr><td>$%d$</td><td>$%d$</td><td>zero divisor</td><td>$%d \\cdot %d = %d \\equiv 0 \\pmod{%d}$</td></tr>' % (a, g, a, b, a * b, n))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def pairs_tex(p):
    """The inverse pairs modulo a prime p that Wilson's proof multiplies: 2 . 6 = 12 = 1, ... (each a from 2 to p - 2 once)."""
    done, out = set(), []
    for a in range(2, p - 1):
        if a in done:
            continue
        b = inverse(a, p)
        done.update([a, b])
        out.append('$%d \\cdot %d = %d \\equiv 1 \\pmod{%d}$' % (a, b, a * b, p))
    return ', '.join(out)

LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def cipher_table(a, b, word, indent='            ', decrypt=False):
    """The affine cipher y = ax + b mod 26 applied to a word, or its decryption x = a^-1 (y - b) mod 26."""
    out = [indent + '<div class="tbl-wrap"><table class="cmp">']
    if not decrypt:
        out.append(indent + '    <tr><th>Letter</th><th>$x$</th><th>$%dx + %d$</th><th>$\\bmod 26$</th><th>Cipher letter</th></tr>' % (a, b))
        for ch in word:
            x = LETTERS.index(ch); y = a * x + b
            out.append(indent + '    <tr><td>%s</td><td>$%d$</td><td>$%d$</td><td>$%d$</td><td>%s</td></tr>' % (ch, x, y, y % 26, LETTERS[y % 26]))
    else:
        ai = inverse(a, 26)
        out.append(indent + '    <tr><th>Cipher letter</th><th>$y$</th><th>$%d(y - %d)$</th><th>$\\bmod 26$</th><th>Letter</th></tr>' % (ai, b))
        for ch in word:
            y = LETTERS.index(ch); x = ai * (y - b)
            out.append(indent + '    <tr><td>%s</td><td>$%d$</td><td>$%d$</td><td>$%d$</td><td>%s</td></tr>' % (ch, y, x, x % 26, LETTERS[x % 26]))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

def encrypt(a, b, word):
    return ''.join(LETTERS[(a * LETTERS.index(ch) + b) % 26] for ch in word)

if __name__ == '__main__':
    print(inverse(17, 60), inverse(7, 26), inverse(3, 7), inverse(4, 8), units(12), zero_divisors(12), sqrt1(15), solutions(6, 9, 15), solutions(6, 7, 15), fact_mod(11), fact_mod(6), fact_mod(4))
    print(euclid(60, 17)); print(xtable(60, 17)); print(bezout(60, 17))
    print(euclid_tex(60, 17)); print(xtable_html(60, 17, '')); print(row_table(3, 7, '')); print(mul_table(6, '')); print(unit_table(12, ''))
    print(pairs_tex(11)); print(cipher_table(7, 3, 'MOD', '')); print(cipher_table(7, 3, 'JXY', '', True)); print(encrypt(7, 3, 'MOD'))
