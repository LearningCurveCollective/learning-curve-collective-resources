"""Number helpers and generated blocks for Number Theory 3 (used by build_parts.py and verify.py).
Everything here is computed from the two starting numbers, so a generated block cannot carry a typing slip."""

def euclid(a, b):
    """Lines (A, B, q, r) of the Euclidean algorithm for a and b, with b > 0."""
    L = []
    while True:
        q, r = divmod(a, b)
        L.append((a, b, q, r))
        if r == 0:
            return L
        a, b = b, r

def xtable(a, b):
    """Rows (k, r_k, q_k, x_k, y_k) of the extended Euclidean table, including the final row with r = 0.
    Row 0 has no quotient (None). q_k is the quotient of line k, which divides r_(k-1) by r_k; the last row has none."""
    rows = [[0, a, None, 1, 0], [1, b, None, 0, 1]]
    while rows[-1][1] != 0:
        p, c = rows[-2], rows[-1]
        q = p[1] // c[1]
        c[2] = q
        rows.append([c[0] + 1, p[1] - q * c[1], None, p[3] - q * c[3], p[4] - q * c[4]])
    return [tuple(r) for r in rows]

def bezout(a, b):
    """(g, x, y) from the table: the row above the zero row. Needs b > 0."""
    rows = xtable(a, b)
    k, g, q, x, y = rows[-2]
    return g, x, y

def M(n):
    """A number as it is written inside a product: negative numbers get brackets."""
    return '(%d)' % n if n < 0 else str(n)

def term(c, n, first):
    """c(n) with its sign, for a sum of terms: 5(105), - 2(252), + 42, - 105."""
    if c == 0:
        return ''
    mag = '' if abs(c) == 1 else str(abs(c))
    body = ('%s(%d)' % (mag, n)) if mag else str(n)
    if first:
        return ('-' if c < 0 else '') + body
    return (' - ' if c < 0 else ' + ') + body

def combo(u, n1, v, n2):
    """u(n1) + v(n2) written with natural signs, e.g. 5(105) - 2(252)."""
    s = term(u, n1, True)
    return s + term(v, n2, not s) if s else term(v, n2, True)

def euclid_tex(a, b, indent=''):
    """The division lines as one aligned display."""
    rows = ['%d &amp;= %d(%d) + %d' % (A, q, B, r) for (A, B, q, r) in euclid(a, b)]
    return '$$\\begin{aligned} ' + ' \\\\ '.join(rows) + ' \\end{aligned}$$'

LIKE = '#A85A14'       # the color of like terms that the next line of a chain collects
def _bold(t): return '\\mathbf{' + t + '}'
def _like(t): return '\\textcolor{' + LIKE + '}{' + t + '}'
def unmark(tex):
    """The same TeX without the bold and color marks."""
    import re
    prev = None
    while prev != tex:
        prev = tex
        tex = re.sub(r'\\mathbf\{([^{}]*)\}', r'\1', tex)
        tex = re.sub(r'\\textcolor\{[^{}]*\}\{([^{}]*)\}', r'\1', tex)
    return tex

def backsub_steps(a, b, marked=False):
    """Back-substitution for a > b > 0 whose algorithm takes at least two lines.
    Returns (g, steps): each step is (kind, tex). The first is the gcd line solved for the gcd; then, for each earlier
    line, a 'sub' step (replace the smaller remainder by its own line) and a 'col' step (collect the two numbers left).
    Every expression is written with its positive term first, so a 'sub' step keeps the order of the line above it.
    With marked=True the tex carries marks for the reader: bold for the number about to be replaced and for the
    expression that replaces it, color for the like terms that the next line collects and for the collected term."""
    L = euclid(a, b)
    assert len(L) >= 2, 'one-line run: nothing to substitute'
    g = L[-1][1]
    def show(u, A, v, B, rep=None, bold=None, like=None):
        """u*A + v*B, positive term first. rep = (number, tex): print that number as the bracket (tex)."""
        assert u * v < 0, 'the two coefficients have opposite signs at every stage'
        out = ''
        for i, (c, n) in enumerate(sorted([(u, A), (v, B)], key=lambda t: -t[0])):
            mag = abs(c)
            if rep and rep[0] == n:
                piece = ('' if mag == 1 else str(mag)) + '(' + (_bold(rep[1]) if marked else rep[1]) + ')'
            else:
                num = _bold(str(n)) if (marked and n == bold) else str(n)
                piece = num if mag == 1 else '%d(%s)' % (mag, num)
                if marked and n == like: piece = _like(piece)
            out += piece if i == 0 else ' - ' + piece
        return out
    A, B, q, r = L[-2]                    # r = g:  g = A - q*B
    u, v = 1, -q                          # g = u*A + v*B   (A = r_(i-1), B = r_i)
    todo = list(reversed(L[:-2]))
    steps = [('start', show(u, A, v, B, bold=B if todo else None))]
    for j, (A2, B2, q2, r2) in enumerate(todo):    # A2 = q2*B2 + r2 with B2 = A and r2 = B, so B = A2 - q2*A
        assert r2 == B and B2 == A
        part = ('%d \\cdot %d' % (q2, B2)) if q2 != 1 else str(B2)
        inner = '%d - %s' % (A2, _like(part) if marked else part)
        steps.append(('sub', show(u, A, v, B, rep=(B, inner), like=A)))
        u, v, A, B = v, u - v * q2, A2, B2          # g = v*A2 + (u - v*q2)*A
        steps.append(('col', show(u, A, v, B, like=B, bold=B if j + 1 < len(todo) else None)))
    assert u * a + v * b == g and (A, B) == (a, b)
    return g, steps

def backsub_tex(a, b):
    g, steps = backsub_steps(a, b, marked=True)
    assert [unmark(t) for _, t in steps] == [t for _, t in backsub_steps(a, b)[1]], 'the marks changed the chain'
    rows = ['%d &amp;= %s' % (g, steps[0][1])] + ['&amp;= ' + t for _, t in steps[1:]]
    return '$$\\begin{aligned} ' + ' \\\\ '.join(rows) + ' \\end{aligned}$$'

def solved_tex(a, b):
    """Each division line except the last, solved for its remainder: 42 = 252 - 2(105)."""
    rows = ['%d &amp;= %d - %s' % (r, A, ('%d(%d)' % (q, B)) if q != 1 else str(B)) for (A, B, q, r) in euclid(a, b)[:-1]]
    return '$$\\begin{aligned} ' + ' \\\\ '.join(rows) + ' \\end{aligned}$$'

def xtable_html(a, b, indent='            ', zero_row=True):
    """The table as HTML. Every row is checked in its last column."""
    rows = xtable(a, b)
    if not zero_row:
        rows = rows[:-1]
    out = [indent + '<div class="tbl-wrap"><table class="rep xt">',
           indent + '    <tr><th>$k$</th><th>$q_k$</th><th>$r_k$</th><th>$x_k$</th><th>$y_k$</th><th class="chk">check: $a\\,x_k + b\\,y_k$</th></tr>']
    last = len(xtable(a, b)) - 2
    for (k, r, q, x, y) in rows:
        cls = ' class="ans"' if k == last else (' class="zero"' if r == 0 else '')
        out.append(indent + '    <tr%s><td>$%d$</td><td>%s</td><td>$%d$</td><td>$%d$</td><td>$%d$</td><td class="chk">$%d(%d) + %d(%d) = %d$</td></tr>'
                   % (cls, k, ('$%d$' % q) if q is not None else '', r, x, y, a, x, b, y, r))
    out.append(indent + '</table></div>')
    return '\n'.join(out)

if __name__ == '__main__':
    import sys
    pairs = [(252, 105), (240, 46), (60, 17), (99, 78), (1001, 357), (42, 30), (12, 7), (5, 3), (15, 6), (6, 4), (20, 12), (48, 18), (84, 60), (391, 299), (97, 35), (89, 55), (35, 12), (72, 56), (119, 68), (221, 91), (100, 37), (7, 4), (26, 15)]
    for a, b in pairs:
        g, x, y = bezout(a, b)
        L = euclid(a, b)
        print('%d,%d: g=%d x=%d y=%d  lines=%d  %s  check %d + %d' % (a, b, g, x, y, len(L), '; '.join('%d=%d(%d)+%d' % (A, q, B, r) for A, B, q, r in L), a * x, b * y))
        if len(L) >= 2 and a > b:
            print('     ', ' = '.join(t for _, t in backsub_steps(a, b)[1]))
