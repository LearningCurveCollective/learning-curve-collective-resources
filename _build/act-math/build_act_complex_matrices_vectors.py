#!/usr/bin/env python3
"""Builds ACT-Math-Complex-Numbers-Matrices-and-Vectors.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_complex_matrices_vectors.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_trigonometry.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_complex_matrices_vectors.py imports this file and recomputes the answer key and the figures.

What this builder adds to the shell:
  - the typed-answer grader compares a complex number (a + bi) and a vector (<a, b>) part by part;
  - the coordinate-figure renderer draws a unit grid, arrows for vectors, and can leave off the x, y and O labels
    so that a figure can be a complex plane.
"""
import json, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links

TITLE = 'ACT Math: Complex Numbers, Matrices and Vectors'
KEY = 'act-complex-matrices-vectors-sheet:rule'
SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINK = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'
MINUS = '−'


def nw(s):
    """Keep a formula together with the punctuation that follows it, or with the rest of a hyphenated word such as x-axis."""
    def keep(m_):                                              # every formula is matched whole, so a match never starts at a closing dollar sign
        if not m_.group(2) or len(m_.group(1)) > 30:           # long formulas (more than 28 characters between the dollar signs) may wrap on a phone
            return m_.group(0)
        return '<span class="nw">%s%s</span>' % m_.groups()
    return re.sub(r'(?<![\\$])(\$(?:\\.|[^$\\])+\$)(-[a-z]+[.,;:?]?|[.,;:?]|)', keep, s)


def M(*rows):
    """A matrix in square brackets. Entries are numbers or TeX strings; & is written as an HTML entity."""
    return r'\begin{bmatrix} ' + r' \\ '.join(' &amp; '.join(str(x) for x in r) for r in rows) + r' \end{bmatrix}'


def V(a, b):
    """A vector in component form."""
    return r'\langle %s, %s\rangle' % (a, b)


def ex(tag, body):
    return '<div class="ref-ex"><span class="exlab">Example %s</span>%s</div>\n' % (tag, body)


def frow(label, math_):
    return '<div class="frow"><div class="flabel">%s</div><div class="fmath">%s</div></div>\n' % (label, math_)


def note(body):
    return '<div class="ref-note">%s</div>\n' % body


def figslot(name):
    return '<div class="fig-slot" data-fig="%s"></div>\n' % name


def rule(n, name, lead, body, star=True):
    tag = ('<span class="star">&#9733;</span>' if star else '') + 'Rule %d' % n
    return ('<div class="ref-rule%s"><div class="ref-rule-line"><span class="rtag">%s</span><span class="rname">%s</span></div>\n'
            '<p class="ref-lead">%s</p>\n%s</div>\n') % (' ess' if star else '', tag, name, lead, body)


def mistake(n, name, body):
    return ('<div class="ref-case"><div class="ref-rule-line"><span class="rtag">Common mistake %d</span>'
            '<span class="rname">%s</span></div><div class="ref-ex">%s</div></div>\n') % (n, name, body)


def table(head, rows):
    h = ''.join('<th>%s</th>' % c for c in head)
    b = ''.join('<tr><td class="fname">%s</td>%s</tr>\n' % (r[0], ''.join('<td>%s</td>' % c for c in r[1:])) for r in rows)
    return '<div class="tbl-wrap"><table class="cases"><thead><tr>%s</tr></thead><tbody>\n%s</tbody></table></div>\n' % (h, b)


ABCD = M(('a', 'b'), ('c', 'd'))
DET_NOTE = r'The determinant of the matrix $' + ABCD + r'$ equals $ad - bc$.'

# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Complex numbers, matrices and vectors belong to the Number and Quantity category of the ACT Math test, '
    r'which ACT reports as 10 to 12 percent of the test. The questions draw on a short list of skills: powers of $i$, arithmetic '
    r'with complex numbers, adding and multiplying matrices, and working with a vector through its components. Three less common '
    r'skills complete the list: dividing complex numbers with a conjugate, the complex plane, and the determinant of a '
    r'$2 \times 2$ matrix. The ACT Math test does not come with a formula sheet, so the starred rules are worth knowing from memory. '
    r'As you practice, start by identifying the question type. Then decide whether to work part by part or to use a multiplication '
    r'rule, and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Powers of $i$',
           r'The imaginary unit $i$ is the number whose square is $-1$. It lets you write the square root of a negative number. '
           r'The powers of $i$ repeat in a cycle of four, so a large power takes one division to simplify.',
           '<div class="fbox">\n'
           + frow('definition', r'$i^2 = -1$, so $i = \sqrt{-1}$')
           + frow('the cycle', r'$i^1 = i$, &nbsp; $i^2 = -1$, &nbsp; $i^3 = -i$, &nbsp; $i^4 = 1$, and then the pattern starts over')
           + frow('a large power', r'divide the exponent by $4$ and keep the remainder; the table below gives the value')
           + frow('root of a negative', r'$\sqrt{-n} = i\sqrt{n}$ for a positive number $n$')
           + '</div>\n'
           + table(['Remainder', '$1$', '$2$', '$3$', '$0$'], [['Value of the power', '$i$', '$-1$', '$-i$', '$1$']])
           + ex('A', r'$i^{23}$: since $23 = 4(5) + 3$, the remainder is $3$, so $i^{23} = i^3 = -i$.')
           + ex('B', r'$\sqrt{-49} = \sqrt{49} \cdot \sqrt{-1} = 7i$, and $\sqrt{-12} = i\sqrt{12} = 2i\sqrt{3}$.')
           + ex('C', r'$i^{10} + i^{12}$: the remainders are $2$ and $0$, so the sum is $-1 + 1 = 0$.')
           + ex('D', r'$\sqrt{-4} \cdot \sqrt{-9} = (2i)(3i)$ $= 6i^2 = -6$. Write each root with $i$ before you multiply.')
           + note(r'A shortcut for the remainder: only the last two digits of the exponent matter, because $100$ is a multiple of $4$. For $i^{326}$, use $26$. Its remainder is $2$, so $i^{326} = -1$.'))
    + rule(2, 'Adding, subtracting and multiplying complex numbers',
           r'A complex number has the form $a + bi$, where $a$ and $b$ are real numbers: $a$ is the real part and $b$ is the '
           r'imaginary part. Work with $i$ the way you work with a variable. Combine like terms to add or subtract, and use FOIL '
           r'to multiply. One step is new: replace every $i^2$ with $-1$.',
           '<div class="fbox">\n'
           + frow('add', r'$(a + bi) + (c + di)$ $= (a + c) + (b + d)i$')
           + frow('subtract', r'distribute the minus sign first: $(a + bi) - (c + di)$ $= (a - c) + (b - d)i$')
           + frow('multiply', r'FOIL, replace $i^2$ with $-1$, then combine like terms')
           + frow('equal numbers', r'$a + bi = c + di$ only when $a = c$ and $b = d$')
           + '</div>\n'
           + ex('A', r'$(5 + 2i) + (3 - 7i)$ $= (5 + 3) + (2 - 7)i = 8 - 5i$.')
           + ex('B', r'$(4 - 3i) - (6 - 8i)$ $= 4 - 3i - 6 + 8i = -2 + 5i$.')
           + ex('C', r'$(2 + 3i)(4 - i)$ $= 8 - 2i + 12i - 3i^2$. Since $-3i^2 = 3$, the product is $11 + 10i$.')
           + ex('D', r'$(1 + 4i)^2 = (1 + 4i)(1 + 4i)$ $= 1 + 8i + 16i^2 = -15 + 8i$.')
           + note(r'Write an answer with the real part first, in the form $a + bi$. A real number is a complex number too: $7$ is $7 + 0i$, and $-2i$ is $0 - 2i$.'))
    + rule(3, 'Adding matrices and multiplying by a number',
           r'A matrix is a rectangular array of numbers. Its dimensions are rows by columns, so a $2 \times 3$ matrix has $2$ rows '
           r'and $3$ columns. To add or subtract two matrices, combine the entries in matching positions. To multiply a matrix by a '
           r'number, called a scalar, multiply every entry by that number.',
           '<div class="fbox">\n'
           + frow('dimensions', r'rows $\times$ columns: rows run across and columns run down')
           + frow('add or subtract', 'combine matching positions; the two matrices need the same dimensions')
           + frow('scalar multiple', r'$k' + ABCD + ' = ' + M(('ka', 'kb'), ('kc', 'kd')) + '$')
           + frow('equal matrices', 'same dimensions, and equal entries in every position')
           + '</div>\n'
           + ex('A', r'$' + M((3, -1), (0, 4)) + ' + ' + M((5, 2), (-6, 1)) + ' = ' + M((8, 1), (-6, 5)) + '$')
           + ex('B', r'$3' + M((2, -5), (7, 0)) + ' = ' + M((6, -15), (21, 0)) + '$')
           + ex('C', r'If $A = ' + M((4, 1), (-2, 3)) + '$ and $B = ' + M((3, -6), (5, 2)) + '$, then $2A = ' + M((8, 2), (-4, 6)) + '$ and $2A - B = ' + M((5, 8), (-9, 4)) + '$.')
           + ex('D', r'If $' + M(('x', 9), (4, 'y - 2')) + ' = ' + M((7, 9), (4, 10)) + '$, then $x = 7$ and $y - 2 = 10$, so $y = 12$.')
           + note(r'A $2 \times 3$ matrix and a $3 \times 2$ matrix cannot be added, because their positions do not match. Matrices also organize data: a table with one row for each store and one column for each product is a matrix.'))
    + rule(4, 'Multiplying two matrices',
           r'Matrix multiplication does not work entry by entry. Each entry of a product comes from one row of the first matrix and '
           r'one column of the second: multiply the matching numbers and add the results. A product is defined only when the '
           r'number of columns of the first matrix equals the number of rows of the second.',
           '<div class="fbox">\n'
           + frow('dimension check', r'$(m \times n)(n \times p)$ gives an $m \times p$ matrix; the two inside numbers must match')
           + frow('row times column', r'$' + M(('a', 'b')) + M(('e',), ('g',)) + ' = ae + bg$')
           + frow('each entry', r'the entry in row $r$, column $c$ of the product is row $r$ of the first matrix times column $c$ of the second')
           + frow('order matters', r'$AB$ and $BA$ are usually different, and one can be defined when the other is not')
           + '</div>\n'
           + ex('A', r'$' + M((2, 5)) + M((3,), (4,)) + r' = 2(3) + 5(4) = 26$. A $1 \times 2$ matrix times a $2 \times 1$ matrix is a $1 \times 1$ matrix.')
           + ex('B', r'For $' + M((1, 2), (3, 4)) + M((5, 0), (-1, 2)) + '$, row 1 gives $1(5) + 2(-1) = 3$ and $1(0) + 2(2) = 4$. Row 2 gives $3(5) + 4(-1) = 11$ and $3(0) + 4(2) = 8$. The product is $' + M((3, 4), (11, 8)) + '$.')
           + ex('C', r'$A$ is $2 \times 3$ and $B$ is $3 \times 4$. The product $AB$ is defined, because the inside numbers are both $3$, and it is $2 \times 4$. The product $BA$ is not defined: $B$ has $4$ columns and $A$ has $2$ rows.')
           + ex('D', r'Order matters: $' + M((3,), (4,)) + M((2, 5)) + ' = ' + M((6, 15), (8, 20)) + r'$. Here a $2 \times 1$ matrix times a $1 \times 2$ matrix is $2 \times 2$. Compare Example A.')
           + note(r'A row of quantities times a column of prices gives a total cost. That is why a table of sales times a column of prices gives the total sales in each row.'))
    + rule(5, 'Vector components, sums and length',
           r'A vector has a direction and a length, which is called its magnitude. In the coordinate plane, the vector '
           r'$\langle a, b\rangle$ moves $a$ units horizontally and $b$ units vertically. The numbers $a$ and $b$ are its components. '
           r'Add, subtract and scale vectors one component at a time.',
           '<div class="fig-row">' + figslot('r_vec').strip('\n') + figslot('r_sum').strip('\n') + '</div>\n'
           + '<div class="fbox">\n'
           + frow('from two points', r'from $(x_1, y_1)$ to $(x_2, y_2)$ the vector is $\langle x_2 - x_1,\ y_2 - y_1\rangle$: end minus start')
           + frow('add or subtract', r'$\langle a, b\rangle + \langle c, d\rangle = \langle a + c,\ b + d\rangle$')
           + frow('scalar multiple', r'$k\langle a, b\rangle = \langle ka, kb\rangle$')
           + frow('magnitude', r'the length of $\langle a, b\rangle$ is $\sqrt{a^2 + b^2}$')
           + frow('unit vector notation', r'$\langle a, b\rangle = a\mathbf{i} + b\mathbf{j}$, where $\mathbf{i} = \langle 1, 0\rangle$ and $\mathbf{j} = \langle 0, 1\rangle$')
           + '</div>\n'
           + ex('A', r'$\langle 3, 7\rangle + \langle 5, -2\rangle = \langle 8, 5\rangle$, and $\langle 3, 7\rangle - \langle 5, -2\rangle = \langle -2, 9\rangle$.')
           + ex('B', r'$3\langle -2, 4\rangle = \langle -6, 12\rangle$. A negative scalar reverses the direction: $-1\langle -2, 4\rangle = \langle 2, -4\rangle$.')
           + ex('C', r'The magnitude of $\langle -8, 15\rangle$ is $\sqrt{64 + 225} = \sqrt{289} = 17$.')
           + ex('D', r'The vector from $P(1, 2)$ to $Q(10, 14)$ is $\langle 10 - 1,\ 14 - 2\rangle = \langle 9, 12\rangle$. Its magnitude is $\sqrt{81 + 144} = 15$.')
           + ex('E', r'If $\mathbf{u} = 6\mathbf{i} - \mathbf{j}$ and $\mathbf{v} = -2\mathbf{i} + 5\mathbf{j}$, then $\mathbf{u} + \mathbf{v} = 4\mathbf{i} + 4\mathbf{j}$.')
           + note(r'In the first figure, the vector $\langle 4, 3\rangle$ is the hypotenuse of a right triangle with legs $4$ and $3$, so its length is $5$. In the second figure, $\mathbf{v}$ starts where $\mathbf{u}$ ends, and $\mathbf{u} + \mathbf{v}$ runs from the start of $\mathbf{u}$ to the end of $\mathbf{v}$. The bold $\mathbf{i}$ in unit vector notation is a vector. It is not the imaginary unit $i$.'))
    + rule(6, 'Conjugates and dividing complex numbers',
           r'The conjugate of $a + bi$ is $a - bi$: the real part stays the same and the sign of the imaginary part changes. '
           r'A complex number times its conjugate is a real number. To divide by a complex number, multiply the top and the bottom '
           r'of the fraction by the conjugate of the bottom.',
           '<div class="fbox">\n'
           + frow('conjugate', r'the conjugate of $a + bi$ is $a - bi$')
           + frow('product of conjugates', r'$(a + bi)(a - bi) = a^2 + b^2$: a sum of two squares, with no $i$')
           + frow('divide', r'$\dfrac{a + bi}{c + di} = \dfrac{(a + bi)(c - di)}{c^2 + d^2}$')
           + frow('quadratic equations', 'when a quadratic equation with real coefficients has complex solutions, the two solutions are conjugates')
           + '</div>\n'
           + ex('A', r'$(5 + 3i)(5 - 3i)$ $= 25 - 9i^2 = 25 + 9 = 34$.')
           + ex('B', r'$\dfrac{10}{1 + 3i} = \dfrac{10(1 - 3i)}{(1 + 3i)(1 - 3i)}$ $= \dfrac{10(1 - 3i)}{10} = 1 - 3i$.')
           + ex('C', r'For $\dfrac{2 + i}{3 - i}$, multiply the top and the bottom by $3 + i$. The top is $(2 + i)(3 + i) = 5 + 5i$ and the bottom is $9 + 1 = 10$, so the quotient is $\dfrac{1}{2} + \dfrac{1}{2}i$.')
           + ex('D', r'The quadratic formula gives the solutions of $x^2 - 6x + 13 = 0$ as $x = \dfrac{6 \pm \sqrt{-16}}{2} = \dfrac{6 \pm 4i}{2}$. The solutions are $3 + 2i$ and $3 - 2i$.')
           + note(r'A useful special case: $\dfrac{1}{i} = -i$. Multiply the top and the bottom by $i$ to get $\dfrac{i}{i^2} = \dfrac{i}{-1}$.'),
           star=False)
    + rule(7, 'The complex plane and absolute value',
           r'The complex plane gives every complex number a point. The horizontal axis is the real axis and the vertical axis is '
           r'the imaginary axis, so $a + bi$ is the point $(a, b)$. The absolute value of a complex number, also called its '
           r'modulus, is its distance from the origin.',
           figslot('r_plane')
           + '<div class="fbox">\n'
           + frow('plot', r'$a + bi$ is at the point $(a, b)$: the real part goes across and the imaginary part goes up')
           + frow('absolute value', r'$|a + bi| = \sqrt{a^2 + b^2}$')
           + frow('distance', r'the distance between two complex numbers is the distance between their points')
           + frow('conjugates', r'$a + bi$ and $a - bi$ are mirror images across the real axis')
           + '</div>\n'
           + ex('A', r'$3 + 2i$ is at the point $(3, 2)$, and $|3 + 2i| = \sqrt{9 + 4} = \sqrt{13}$, which is about $3.6$.')
           + ex('B', r'$|-7 + 24i| = \sqrt{49 + 576}$ $= \sqrt{625} = 25$.')
           + ex('C', r'The points for $-1 + 2i$ and $11 + 18i$ are $12$ units apart horizontally and $16$ units apart vertically. The distance between them is $\sqrt{144 + 256} = 20$.')
           + ex('D', r'$-5i$ is at the point $(0, -5)$ on the imaginary axis, and $|-5i| = 5$. Real numbers are on the real axis.')
           + note(r'An absolute value is a distance, so it is a real number that is never negative. It uses the same formula as the magnitude of the vector $\langle a, b\rangle$ in Rule 5.'),
           star=False)
    + rule(8, r'The determinant of a $2 \times 2$ matrix',
           r'The determinant is a single number computed from a square matrix. For a $2 \times 2$ matrix, multiply the two entries '
           r'on the diagonal from the upper left to the lower right. Then subtract the product of the other two entries.',
           '<div class="fbox">\n'
           + frow('formula', r'$\det' + ABCD + ' = ad - bc$')
           + frow('another notation', r'vertical bars mean the same thing: $\begin{vmatrix} a &amp; b \\ c &amp; d \end{vmatrix} = ad - bc$')
           + frow('negative entries', r'put each negative entry in parentheses before you multiply')
           + frow('a determinant of 0', 'the matrix has no inverse')
           + '</div>\n'
           + ex('A', r'$\det' + M((5, 2), (3, 4)) + ' = 5(4) - 2(3) = 14$.')
           + ex('B', r'$\det' + M((-3, 6), (2, -1)) + r'$ $= (-3)(-1) - (6)(2)$ $= 3 - 12 = -9$.')
           + ex('C', r'If $\det' + M(('x', 4), (3, 2)) + ' = 10$, then $2x - 12 = 10$, so $x = 11$.')
           + ex('D', r'$\det' + M((6, 9), (2, 3)) + ' = 18 - 18 = 0$, so this matrix has no inverse.')
           + note('A question about a determinant may print the formula. When it does, match the letters of the formula to your matrix by position.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, r'treating $i^2$ as $1$', r'$(3i)^2 = 9i^2 = -9$, not $9$. Each time $i^2$ appears, replace it with $-1$ before you combine terms.')
    + mistake(2, 'losing the minus sign in a subtraction', r'$(8 + i) - (5 - 6i)$ $= 8 + i - 5 + 6i = 3 + 7i$, not $3 - 5i$. The minus sign applies to both parts of the second number.')
    + mistake(3, r'multiplying roots of negatives before writing $i$', r'$\sqrt{-2} \cdot \sqrt{-8}$ is $(i\sqrt{2})(i\sqrt{8}) = i^2\sqrt{16} = -4$. Multiplying under the root first gives $\sqrt{16} = 4$, which has the opposite sign.')
    + mistake(4, 'multiplying matrices entry by entry', r'$' + M((2, 1), (1, 3)) + M((4, 0), (1, 2)) + '$ is $' + M((9, 2), (7, 6)) + '$, not $' + M((8, 0), (1, 6)) + '$. Each entry of a product is a row times a column.')
    + mistake(5, 'reading dimensions as columns by rows', r'A $3 \times 2$ matrix has $3$ rows and $2$ columns. The product of a $3 \times 2$ matrix and another $3 \times 2$ matrix is not defined, because the inside numbers, $2$ and $3$, do not match.')
    + mistake(6, 'losing a negative sign in a determinant', r'$\det' + M((7, -2), (3, 1)) + r' = 7(1) - (-2)(3)$ $= 7 + 6 = 13$, not $7 - 6 = 1$.')
    + mistake(7, 'adding the lengths of two vectors', r'$\langle 3, 4\rangle + \langle -3, 4\rangle = \langle 0, 8\rangle$, which has length $8$. Each of the two vectors has length $5$, and $5 + 5 = 10$ is not the length of the sum. Add the components first, then find the length.')
    + mistake(8, 'changing both signs in a conjugate', r'The conjugate of $-2 + 5i$ is $-2 - 5i$, not $2 - 5i$. Only the sign of the imaginary part changes.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Powers of $i$',
         rule=r'$i^2 = -1$ &nbsp;·&nbsp; the powers repeat every four: $i$, $-1$, $-i$, $1$',
         say=r'For a large power of $i$, you only need the remainder when the exponent is divided by $4$. Find the remainder, then read the value from the cycle.',
         prob=r'What is the value of $i^{43} + i^{66}$?',
         sol=r'<strong>Given:</strong> $i^2 = -1$, so the powers of $i$ repeat in the cycle $i$, $-1$, $-i$, $1$.<br><strong>Step 1: simplify the first power.</strong> $43 = 4(10) + 3$, so the remainder is $3$ and $i^{43} = i^3 = -i$.<br><strong>Step 2: simplify the second power.</strong> $66 = 4(16) + 2$, so the remainder is $2$ and $i^{66} = i^2 = -1$.<br><strong>Step 3: add.</strong> $i^{43} + i^{66} = -1 - i$.',
         trap=r'Reading a remainder of $3$ as $i$. The value $i$ belongs to a remainder of $1$, and a remainder of $3$ gives $-i$. Write the four values $i$, $-1$, $-i$, $1$ at the top of your work, in order, and count along them.',
         micro=dict(q=r'$i^{31} =$', accept=[MINUS + 'i'],
                    exp=r'$31 = 4(7) + 3$, so the remainder is $3$ and $i^{31} = i^3 = -i$.')),
    dict(ess=True, name='Rule 2: Adding, subtracting and multiplying complex numbers',
         rule=r'FOIL &nbsp;·&nbsp; replace $i^2$ with $-1$ &nbsp;·&nbsp; combine like terms',
         say=r'Multiply two complex numbers the way you multiply two binomials. The new step is the last one: every $i^2$ becomes $-1$, which turns that term into a real number.',
         prob=r'Which complex number is equal to $(3 - 2i)(5 + 4i)$?',
         sol=r'<strong>Given:</strong> two complex numbers to multiply, with $i^2 = -1$.<br><strong>Step 1: FOIL.</strong> $(3 - 2i)(5 + 4i)$ $= 15 + 12i - 10i - 8i^2$.<br><strong>Step 2: replace $i^2$.</strong> $-8i^2 = -8(-1) = 8$.<br><strong>Step 3: combine like terms.</strong> $(15 + 8) + (12 - 10)i = 23 + 2i$.',
         trap=r'Writing $-8i^2$ as $-8$, which gives $7 + 2i$. The term with $i^2$ changes sign when $i^2$ becomes $-1$, so $-8i^2$ adds $8$ to the real part.',
         micro=dict(q=r'$(6 + i)(2 - 3i) =$', accept=['15 ' + MINUS + ' 16i'],
                    exp=r'$12 - 18i + 2i - 3i^2$ $= 12 - 16i + 3 = 15 - 16i$.')),
    dict(ess=True, name='Rule 3: Adding matrices and multiplying by a number',
         rule='multiply every entry by the scalar &nbsp;·&nbsp; then combine matching positions',
         say='When an expression mixes scalar multiples with addition or subtraction, find the scalar multiples first. Then work through the positions one at a time.',
         prob=r'Given $A = ' + M((2, -1), (4, 3)) + '$ and $B = ' + M((5, 6), (-2, 1)) + '$, what is $3A - 2B$?',
         sol=r'<strong>Given:</strong> $A$ and $B$ are both $2 \times 2$, so $3A - 2B$ is $2 \times 2$.<br><strong>Step 1: scalar multiples.</strong> $3A = ' + M((6, -3), (12, 9)) + '$ and $2B = ' + M((10, 12), (-4, 2)) + r'$.<br><strong>Step 2: subtract matching entries.</strong> $6 - 10 = -4$, $-3 - 12 = -15$, $12 - (-4) = 16$ and $9 - 2 = 7$.<br><strong>Step 3: write the matrix.</strong> $3A - 2B = ' + M((-4, -15), (16, 7)) + '$',
         trap=r'Computing the lower left entry as $12 - 4 = 8$. The entry of $2B$ in that position is $-4$, and subtracting $-4$ adds $4$.',
         micro=dict(q=r'For the same matrices, the entry in row $1$, column $2$ of $A + B$ is', accept=['5'],
                    exp=r'Row $1$, column $2$ is the upper right position: $-1 + 6 = 5$.')),
    dict(ess=True, name='Rule 4: Multiplying two matrices',
         rule=r'row times column &nbsp;·&nbsp; $(m \times n)(n \times p)$ gives $m \times p$',
         say=r'Check the dimensions first. Then build the product one entry at a time: the entry in row $r$, column $c$ uses row $r$ of the first matrix and column $c$ of the second.',
         prob=r'What is the matrix product $' + M((2, 1), (0, 3)) + M((4, -2), (5, 1)) + '$?',
         sol=r'<strong>Given:</strong> a $2 \times 2$ matrix times a $2 \times 2$ matrix. The inside numbers match, and the product is $2 \times 2$.<br><strong>Row 1, column 1:</strong> $2(4) + 1(5) = 13$.<br><strong>Row 1, column 2:</strong> $2(-2) + 1(1) = -3$.<br><strong>Row 2, column 1:</strong> $0(4) + 3(5) = 15$.<br><strong>Row 2, column 2:</strong> $0(-2) + 3(1) = 3$.<br><strong>Product:</strong> $' + M((13, -3), (15, 3)) + '$',
         trap=r'Multiplying matching entries, which gives $' + M((8, -2), (0, 3)) + '$. Matching positions are for addition. In a product, each entry is a row times a column, so it is a sum of two products here.',
         micro=dict(mc=True, q=r'Matrix $P$ is $3 \times 2$ and matrix $Q$ is $2 \times 4$. What are the dimensions of the product $PQ$?',
                    opts=[r'$2 \times 2$', r'$3 \times 4$', r'$4 \times 3$', 'The product is not defined.'], correct=1,
                    exp=r'Write the dimensions side by side: $(3 \times 2)(2 \times 4)$. The inside numbers match, so the product is defined. The outside numbers give its dimensions: $3 \times 4$.')),
    dict(ess=True, name='Rule 5: Vector components, sums and length',
         rule=r'end minus start &nbsp;·&nbsp; add by components &nbsp;·&nbsp; length $\sqrt{a^2 + b^2}$',
         say='Read each vector as a horizontal change and a vertical change. Once every vector is in component form, the rest is arithmetic.',
         fig='s5',
         prob=r'Vectors $\mathbf{u}$ and $\mathbf{v}$ are shown in the standard $(x, y)$ coordinate plane above, with $\mathbf{v}$ starting where $\mathbf{u}$ ends. What is the component form of $\mathbf{u} + \mathbf{v}$? What is its magnitude?',
         sol=r'<strong>Given:</strong> $\mathbf{u}$ runs from $(0, 0)$ to $(5, 4)$, and $\mathbf{v}$ runs from $(5, 4)$ to $(12, 5)$.<br><strong>Step 1: find the components, end minus start.</strong> $\mathbf{u} = \langle 5, 4\rangle$ and $\mathbf{v} = \langle 12 - 5,\ 5 - 4\rangle = \langle 7, 1\rangle$.<br><strong>Step 2: add by components.</strong> $\mathbf{u} + \mathbf{v} = \langle 5 + 7,\ 4 + 1\rangle = \langle 12, 5\rangle$.<br><strong>Step 3: find the magnitude.</strong> $\sqrt{12^2 + 5^2} = \sqrt{169} = 13$.<br>The dashed arrow in the figure is $\mathbf{u} + \mathbf{v}$: it runs from the start of $\mathbf{u}$ to the end of $\mathbf{v}$.',
         trap=r'Adding the two lengths. The length of $\mathbf{u}$ is $\sqrt{41}$, about $6.4$, and the length of $\mathbf{v}$ is $\sqrt{50}$, about $7.1$. Their total is about $13.5$, which is not the length of $\mathbf{u} + \mathbf{v}$. Add the components first, then find the length.',
         micro=dict(q=r'$\langle 6, -1\rangle - \langle 2, 7\rangle =$', accept=['⟨4, ' + MINUS + '8⟩'],
                    exp=r'Subtract by components: $\langle 6 - 2,\ {-1} - 7\rangle = \langle 4, -8\rangle$.')),
    dict(ess=False, name='Rule 6: Conjugates and dividing complex numbers',
         rule=r'$(a + bi)(a - bi) = a^2 + b^2$ &nbsp;·&nbsp; multiply the top and the bottom by the conjugate of the bottom',
         say=r'To divide by a complex number, remove $i$ from the bottom of the fraction. Multiplying the top and the bottom by the conjugate of the bottom does that without changing the value of the fraction.',
         prob=r'Which complex number is equal to $\dfrac{2 + 9i}{4 + i}$?',
         sol=r'<strong>Given:</strong> the bottom is $4 + i$, and its conjugate is $4 - i$.<br><strong>Step 1: multiply the top and the bottom by $4 - i$.</strong><br><strong>Step 2: the top.</strong> $(2 + 9i)(4 - i)$ $= 8 - 2i + 36i - 9i^2 = 17 + 34i$.<br><strong>Step 3: the bottom.</strong> $(4 + i)(4 - i) = 16 + 1 = 17$.<br><strong>Step 4: divide each part.</strong> $\dfrac{17 + 34i}{17} = 1 + 2i$.<br><strong>Check:</strong> $(1 + 2i)(4 + i)$ $= 4 + i + 8i + 2i^2 = 2 + 9i$. ✓',
         trap=r'Writing the bottom as $16 - 1 = 15$. In $(4 + i)(4 - i)$ the last term is $-i^2 = +1$, so the bottom is $16 + 1 = 17$. A complex number times its conjugate is a sum of two squares.',
         micro=dict(q=r'$(6 + 5i)(6 - 5i) =$', accept=['61'],
                    exp=r'The middle terms cancel, and $-25i^2 = 25$. The product is $36 + 25 = 61$.')),
    dict(ess=False, name='Rule 7: The complex plane and absolute value',
         rule=r'$a + bi$ is the point $(a, b)$ &nbsp;·&nbsp; $|a + bi| = \sqrt{a^2 + b^2}$',
         say='In the complex plane, a distance question is a coordinate geometry question. Turn each complex number into a point, then use the Pythagorean theorem.',
         fig='s7',
         prob=r'The complex numbers $-3 + i$ and $5 + 7i$ are graphed in the complex plane above. What is the distance between the two points?',
         sol=r'<strong>Given:</strong> $-3 + i$ is the point $(-3, 1)$, and $5 + 7i$ is the point $(5, 7)$.<br><strong>Step 1: horizontal change.</strong> $5 - (-3) = 8$.<br><strong>Step 2: vertical change.</strong> $7 - 1 = 6$.<br><strong>Step 3: use the Pythagorean theorem.</strong> The distance is $\sqrt{8^2 + 6^2} = \sqrt{100} = 10$.',
         trap=r'Subtracting the two absolute values. $|5 + 7i| - |{-3} + i|$ is $\sqrt{74} - \sqrt{10}$, about $5.4$, which is not the distance between the points. Subtract the numbers first, part by part, and then find the absolute value: $|8 + 6i| = 10$.',
         micro=dict(q=r'$|-9 + 40i| =$', accept=['41'],
                    exp=r'$\sqrt{(-9)^2 + 40^2} = \sqrt{81 + 1{,}600}$ $= \sqrt{1{,}681} = 41$.')),
    dict(ess=False, name=r'Rule 8: The determinant of a $2 \times 2$ matrix',
         rule=r'$\det' + ABCD + ' = ad - bc$',
         say=r'Match each entry to its letter by position, write $ad - bc$, and compute. When an entry is unknown, the determinant gives you an equation to solve.',
         prob=DET_NOTE + r' If the determinant of $' + M(('x', 6), (2, 5)) + '$ is $23$, what is the value of $x$?',
         sol=r'<strong>Given:</strong> $a = x$, $b = 6$, $c = 2$ and $d = 5$, and the determinant is $23$.<br><strong>Step 1: write the determinant.</strong> $ad - bc = 5x - 6(2) = 5x - 12$.<br><strong>Step 2: set it equal to $23$ and solve.</strong> $5x - 12 = 23$, so $5x = 35$ and $x = 7$.<br><strong>Check:</strong> $7(5) - 6(2) = 35 - 12 = 23$. ✓',
         trap=r'Adding the two products: $5x + 12 = 23$ gives $x = \dfrac{11}{5}$. The determinant subtracts the second product.',
         micro=dict(q=r'The determinant of $' + M((9, 4), (5, 3)) + '$ is', accept=['7'],
                    exp=r'$ad - bc = 9(3) - 4(5) = 27 - 20 = 7$.')),
]
LAST_STARRED_STEP_INDEX = 4

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Powers of $i$', items=[
        dict(q=r'$i^{18} =$', accept=['-1'],
             exp=r'$18 = 4(4) + 2$, so the remainder is $2$ and $i^{18} = i^2 = -1$.'),
        dict(q=r'$i^{101} =$', accept=['i'],
             exp=r'$101 = 4(25) + 1$, so the remainder is $1$ and $i^{101} = i$.'),
        dict(q=r'$\sqrt{-81} =$', accept=['9i'],
             exp=r'$\sqrt{-81} = \sqrt{81} \cdot \sqrt{-1} = 9i$.'),
        dict(q=r'$\sqrt{-5} \cdot \sqrt{-20} =$', accept=['-10'],
             exp=r'Write each root with $i$ first: $(i\sqrt{5})(i\sqrt{20}) = i^2\sqrt{100} = -10$.'),
    ]),
    dict(sec='B. Adding and multiplying complex numbers', items=[
        dict(q=r'$(8 - 3i) + (-2 + 9i) =$', accept=['6 + 6i'],
             exp=r'Real parts: $8 - 2 = 6$. Imaginary parts: $-3i + 9i = 6i$. The sum is $6 + 6i$.'),
        dict(q=r'$(1 + 5i) - (7 - 2i) =$', accept=[MINUS + '6 + 7i'],
             exp=r'Distribute the minus sign: $1 + 5i - 7 + 2i = -6 + 7i$.'),
        dict(q=r'$(2 + i)(3 + 5i) =$', accept=['1 + 13i'],
             exp=r'$6 + 10i + 3i + 5i^2$ $= 6 + 13i - 5 = 1 + 13i$.'),
        dict(q=r'$(5 - 2i)^2 =$', accept=['21 ' + MINUS + ' 20i'],
             exp=r'$(5 - 2i)(5 - 2i)$ $= 25 - 10i - 10i + 4i^2$ $= 25 - 20i - 4 = 21 - 20i$.'),
    ]),
    dict(sec='C. Conjugates, division and absolute value', items=[
        dict(q=r'$(7 + 2i)(7 - 2i) =$', accept=['53'],
             exp=r'A complex number times its conjugate is $a^2 + b^2$: $49 + 4 = 53$.'),
        dict(q=r'$\dfrac{26}{2 + 3i} =$', accept=['4 ' + MINUS + ' 6i'],
             exp=r'Multiply the top and the bottom by $2 - 3i$. The bottom is $4 + 9 = 13$, so the quotient is $\dfrac{26(2 - 3i)}{13} = 2(2 - 3i) = 4 - 6i$.'),
        dict(q=r'$|20 - 21i| =$', accept=['29'],
             exp=r'$\sqrt{20^2 + (-21)^2} = \sqrt{400 + 441}$ $= \sqrt{841} = 29$.'),
        dict(q=r'In the complex plane shown, point $P$ represents the complex number', fig='fc4', accept=[MINUS + '4 + 3i'],
             exp=r'$P$ is $4$ units to the left of the origin and $3$ units up, at the point $(-4, 3)$. The real part is $-4$ and the imaginary part is $3$, so $P$ represents $-4 + 3i$.'),
    ]),
    dict(sec='D. Matrices', items=[
        dict(q=r'In $2' + M((5, -4), (1, 7)) + ' + ' + M((1, 6), (-8, 0)) + r'$, the entry in row $2$, column $1$ of the result is', accept=['-6'],
             exp=r'Row $2$, column $1$ is the lower left position: $2(1) + (-8) = -6$. The full result is $' + M((11, -2), (-6, 14)) + '$.'),
        dict(mc=True, q=r'Matrix $A$ is $2 \times 3$ and matrix $B$ is $2 \times 3$. Which of these is defined?',
             opts=['Only $A + B$', 'Only $AB$', 'Both $A + B$ and $AB$', 'Neither $A + B$ nor $AB$'], correct=0,
             exp=r'The matrices have the same dimensions, so $A + B$ is defined. For $AB$, the number of columns of $A$, which is $3$, would have to equal the number of rows of $B$, which is $2$. They differ, so $AB$ is not defined.'),
        dict(q=r'In the product $' + M((3, 1), (2, 4)) + M((2,), (5,)) + r'$, the entry in row $2$ is', accept=['24'],
             exp=r'Row $2$ of the first matrix times the column: $2(2) + 4(5) = 24$. The full product is $' + M((11,), (24,)) + '$.'),
        dict(q=r'The determinant of $' + M((7, 3), (4, 2)) + '$ is', accept=['2'],
             exp=r'$ad - bc = 7(2) - 3(4) = 14 - 12 = 2$.'),
    ]),
    dict(sec='E. Vectors', items=[
        dict(q=r'$\langle 9, -4\rangle + \langle -7, 10\rangle =$', accept=['⟨2, 6⟩'],
             exp=r'Add by components: $\langle 9 - 7,\ {-4} + 10\rangle = \langle 2, 6\rangle$.'),
        dict(q=r'$4\langle 3, -5\rangle - \langle 2, 1\rangle =$', accept=['⟨10, ' + MINUS + '21⟩'],
             exp=r'$4\langle 3, -5\rangle = \langle 12, -20\rangle$, and $\langle 12 - 2,\ {-20} - 1\rangle = \langle 10, -21\rangle$.'),
        dict(q=r'In the figure, the component form of the vector from $A$ to $B$ is', fig='fe3', accept=['⟨5, ' + MINUS + '4⟩'],
             exp=r'$A$ is the point $(-2, 3)$ and $B$ is the point $(3, -1)$. End minus start: $\langle 3 - (-2),\ {-1} - 3\rangle = \langle 5, -4\rangle$. The arrow moves $5$ units right and $4$ units down.'),
        dict(q=r'The magnitude of $\langle -12, 35\rangle$ is', accept=['37'],
             exp=r'$\sqrt{(-12)^2 + 35^2} = \sqrt{144 + 1{,}225}$ $= \sqrt{1{,}369} = 37$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'In the complex numbers, where $i^2 = -1$, what is $(9 - 4i) - (3 - 7i)$?',
         options=[r'$6 - 11i$', r'$6 + 3i$', r'$12 - 11i$', r'$12 + 3i$'], correct=1,
         sol=r'<strong>Given:</strong> two complex numbers, with the second subtracted from the first.<br><br><strong>Distribute the minus sign:</strong> $9 - 4i - 3 + 7i$.<br><strong>Real parts:</strong> $9 - 3 = 6$.<br><strong>Imaginary parts:</strong> $-4i + 7i = 3i$.<br>The difference is $6 + 3i$.',
         trap=r'Choice A subtracts $7i$, but subtracting $-7i$ adds $7i$. Choice D adds the real parts where the question subtracts.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'What is the matrix difference $' + M((6, -2), (1, 8)) + ' - ' + M((4, 3), (-5, 2)) + '$?',
         options=['$' + M((2, -5), (6, 6)) + '$', '$' + M((2, 1), (-4, 6)) + '$', '$' + M((10, 1), (-4, 10)) + '$', '$' + M((2, -5), (-4, 6)) + '$'], correct=0,
         sol=r'<strong>Given:</strong> two $2 \times 2$ matrices, so the difference is $2 \times 2$.<br><br>Subtract matching entries: $6 - 4 = 2$, $-2 - 3 = -5$, $1 - (-5) = 6$ and $8 - 2 = 6$.<br>The difference is $' + M((2, -5), (6, 6)) + '$.',
         trap=r'Choice D computes the lower left entry as $1 - 5 = -4$. Subtracting $-5$ adds $5$, so that entry is $6$. Choice C adds the two matrices.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'Given the vectors $\mathbf{u} = \langle 4, -1\rangle$ and $\mathbf{v} = \langle -3, 5\rangle$, what is the component form of $2\mathbf{u} + \mathbf{v}$?',
         options=[r'$\langle 1, 4\rangle$', r'$\langle 2, 8\rangle$', r'$\langle 5, 3\rangle$', r'$\langle 11, -7\rangle$'], correct=2,
         sol=r'<strong>Given:</strong> $\mathbf{u} = \langle 4, -1\rangle$ and $\mathbf{v} = \langle -3, 5\rangle$.<br><br><strong>Scalar multiple:</strong> $2\mathbf{u} = \langle 8, -2\rangle$.<br><strong>Add by components:</strong> $\langle 8 + (-3),\ -2 + 5\rangle = \langle 5, 3\rangle$.',
         trap=r'Choice A is $\mathbf{u} + \mathbf{v}$, which leaves out the $2$. Choice B doubles both vectors. Choice D subtracts $\mathbf{v}$ where the question adds it.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'For the imaginary unit $i$, where $i^2 = -1$, which of the following is equal to $(2 - 5i)(3 + i)$?',
         options=[r'$1 - 13i$', r'$6 - 5i$', r'$11 - 13i$', r'$11 + 17i$'], correct=2,
         sol=r'<strong>Given:</strong> two complex numbers to multiply, with $i^2 = -1$.<br><br><strong>FOIL:</strong> $6 + 2i - 15i - 5i^2$.<br><strong>Replace $i^2$:</strong> $-5i^2 = 5$.<br><strong>Combine:</strong> $(6 + 5) + (2 - 15)i = 11 - 13i$.',
         trap=r'Choice A treats $-5i^2$ as $-5$. Since $i^2 = -1$, that term is $+5$. Choice B multiplies only the real parts, $2 \cdot 3$, and the coefficients of $i$, $-5 \cdot 1$. That leaves out the two middle products.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'For the imaginary unit $i$, where $i^2 = -1$, what is the value of $i^{14} + i^{15} + i^{16}$?',
         options=[r'$-i$', r'$0$', r'$i$', r'$-1 - i$'], correct=0,
         sol=r'<strong>Given:</strong> three powers of $i$ in a row. The powers repeat in the cycle $i$, $-1$, $-i$, $1$.<br><br><strong>Remainders:</strong> $14 = 4(3) + 2$, $15 = 4(3) + 3$ and $16 = 4(4) + 0$.<br><strong>Values:</strong> $i^{14} = -1$, $i^{15} = -i$ and $i^{16} = 1$.<br><strong>Add:</strong> $-1 - i + 1 = -i$.',
         trap=r'Choice C uses $i$ for $i^{15}$. A remainder of $3$ gives $-i$. Choice D stops after two terms and leaves out $i^{16} = 1$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'What is the matrix product $' + M((1, 4), (-2, 3)) + M((2, 0), (5, -1)) + '$?',
         options=['$' + M((2, 0), (-10, -3)) + '$', '$' + M((22, -4), (11, -3)) + '$', '$' + M((2, 8), (7, 17)) + '$', '$' + M((3, 4), (3, 2)) + '$'], correct=1,
         sol=r'<strong>Given:</strong> two $2 \times 2$ matrices, so the product is $2 \times 2$.<br><br><strong>Row 1:</strong> $1(2) + 4(5) = 22$ and $1(0) + 4(-1) = -4$.<br><strong>Row 2:</strong> $-2(2) + 3(5) = 11$ and $-2(0) + 3(-1) = -3$.<br>The product is $' + M((22, -4), (11, -3)) + '$.',
         trap=r'Choice A multiplies matching entries. Choice C is the product in the other order, and the order matters in matrix multiplication. Choice D adds the matrices.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A bakery has two locations. Each row of matrix $S$ shows the numbers of muffins, scones and bagels, in that order, sold in one morning: row 1 is the Eastside location and row 2 is the Westside location. Matrix $P$ shows the price of each item, in dollars, in the same order.<br><br>$S = ' + M((20, 15, 30), (25, 10, 40)) + r'$ &nbsp;&nbsp; $P = ' + M((3,), (4,), (2,)) + r'$<br><br>Which of the following is the matrix product $SP$, which gives the total sales, in dollars, at each location?',
         options=['$' + M((180,), (195,)) + '$', '$' + M((60, 60, 60), (75, 40, 80)) + '$', '$' + M((375,)) + '$', 'The product is not defined.'], correct=0,
         sol=r'<strong>Given:</strong> $S$ is $2 \times 3$ and $P$ is $3 \times 1$. The inside numbers match, so $SP$ is defined, and it is $2 \times 1$.<br><br><strong>Row 1:</strong> $20(3) + 15(4) + 30(2)$ $= 60 + 60 + 60 = 180$.<br><strong>Row 2:</strong> $25(3) + 10(4) + 40(2)$ $= 75 + 40 + 80 = 195$.<br>The product is $' + M((180,), (195,)) + r'$: $180$ dollars at the Eastside location and $195$ dollars at the Westside location.',
         trap=r'Choice B multiplies each count by its price and stops before adding across each row. Choice C adds the two locations together, but the product keeps one total for each row of $S$.'),
    dict(ess=False, type='mc', diff='Medium',
         stem=DET_NOTE + r' What is the determinant of the matrix $' + M((4, -3), (2, 5)) + '$?',
         options=['$-22$', '$14$', '$23$', '$26$'], correct=3,
         sol=r'<strong>Given:</strong> $a = 4$, $b = -3$, $c = 2$ and $d = 5$.<br><br>$ad = 4(5) = 20$ and $bc = (-3)(2) = -6$.<br>$ad - bc = 20 - (-6) = 26$.',
         trap=r'Choice B computes $20 - 6$ and loses the negative sign on $bc$. Since $bc = -6$, subtracting it adds $6$. Choice C multiplies down the columns, $ac - bd$, where the formula multiplies along the diagonals.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'For the imaginary unit $i$, where $i^2 = -1$, which of the following is equal to $\dfrac{11 + 2i}{2 - i}$?',
         options=[r'$\dfrac{11}{2} - 2i$', r'$4 + 3i$', r'$\dfrac{20}{3} + 5i$', r'$\dfrac{24}{5} + 3i$'], correct=1,
         sol=r'<strong>Given:</strong> a quotient whose bottom is $2 - i$. The conjugate of the bottom is $2 + i$.<br><br><strong>Step 1: multiply the top and the bottom by $2 + i$.</strong><br><strong>Step 2: the top.</strong> $(11 + 2i)(2 + i)$ $= 22 + 11i + 4i + 2i^2 = 20 + 15i$.<br><strong>Step 3: the bottom.</strong> $(2 - i)(2 + i) = 4 + 1 = 5$.<br><strong>Step 4: divide each part.</strong> $\dfrac{20 + 15i}{5} = 4 + 3i$.',
         trap=r'Choice C uses $4 - 1 = 3$ for the bottom. A complex number times its conjugate is a sum of squares, $4 + 1$. Choice D treats $2i^2$ as $+2$ in the top. Choice A divides the real parts and the imaginary parts separately, which is not how division works.'),
    dict(ess=True, type='mc', diff='Medium-hard', fig='p10',
         stem=r'In the standard $(x, y)$ coordinate plane shown above, vector $\overrightarrow{AB}$ has initial point $A(-3, 2)$ and terminal point $B(4, -1)$. Which of the following is the unit vector notation of $\overrightarrow{AB}$?',
         options=[r'$-7\mathbf{i} + 3\mathbf{j}$', r'$\mathbf{i} + \mathbf{j}$', r'$4\mathbf{i} - \mathbf{j}$', r'$7\mathbf{i} - 3\mathbf{j}$'], correct=3,
         sol=r'<strong>Given:</strong> the vector starts at $A(-3, 2)$ and ends at $B(4, -1)$.<br><br><strong>Horizontal component, end minus start:</strong> $4 - (-3) = 7$.<br><strong>Vertical component, end minus start:</strong> $-1 - 2 = -3$.<br>The vector is $\langle 7, -3\rangle$, which is $7\mathbf{i} - 3\mathbf{j}$. The figure agrees: the arrow moves $7$ units right and $3$ units down.',
         trap=r'Choice A subtracts in the other order, start minus end, which gives the vector from $B$ to $A$. Choice B adds the coordinates. Choice C uses only the coordinates of $B$.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'For real numbers $a$ and $b$, $(a + 4i)(2 - i) = 14 + bi$, where $i^2 = -1$. What is the value of $b$?',
         options=['$3$', '$5$', '$8$', '$13$'], correct=0,
         sol=r'<strong>Given:</strong> a product that equals $14 + bi$, where $a$ and $b$ are real numbers.<br><br><strong>Step 1: FOIL.</strong> $(a + 4i)(2 - i)$ $= 2a - ai + 8i - 4i^2$ $= (2a + 4) + (8 - a)i$.<br><strong>Step 2: match the real parts.</strong> $2a + 4 = 14$, so $a = 5$.<br><strong>Step 3: match the imaginary parts.</strong> $b = 8 - a = 3$.<br><strong>Check:</strong> $(5 + 4i)(2 - i)$ $= 10 - 5i + 8i + 4 = 14 + 3i$. ✓',
         trap=r'Two complex numbers are equal only when their real parts match and their imaginary parts match, so one equation with complex numbers gives two equations with real numbers. Choice B is the value of $a$. Choice C leaves out the $-ai$ term, and choice D adds $a$ where it should subtract.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'For the imaginary unit $i$, where $i^2 = -1$, what is the value of the sum $i + i^2 + i^3 + \cdots + i^{50}$?',
         options=['$0$', '$-1$', '$i$', '$-1 + i$'], correct=3,
         sol=r'<strong>Given:</strong> the first $50$ powers of $i$, added together.<br><br><strong>Step 1: add one full cycle.</strong> $i + i^2 + i^3 + i^4$ $= i - 1 - i + 1 = 0$.<br><strong>Step 2: count the full cycles.</strong> $50 = 4(12) + 2$, so the first $48$ terms make $12$ full cycles and add to $0$.<br><strong>Step 3: add the two terms that are left.</strong> $i^{49} + i^{50} = i + (-1) = -1 + i$.',
         trap=r'Before you compute a long sum, look for a pattern that repeats. Choice A assumes the whole sum cancels, but $50$ is not a multiple of $4$, so two terms are left over. Choice B keeps only the last term, $i^{50}$.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'If $' + M((2, 'a'), ('b', 5)) + M((3,), (-1,)) + ' = ' + M((4,), (7,)) + '$, what is the value of $a + b$?',
         options=['$2$', '$6$', '$8$', '$14$'], correct=1,
         sol=r'<strong>Given:</strong> a $2 \times 2$ matrix times a $2 \times 1$ matrix, with the product $' + M((4,), (7,)) + r'$.<br><br><strong>Row 1:</strong> $2(3) + a(-1) = 4$, so $6 - a = 4$ and $a = 2$.<br><strong>Row 2:</strong> $b(3) + 5(-1) = 7$, so $3b - 5 = 7$ and $b = 4$.<br><strong>Add:</strong> $a + b = 6$.',
         trap=r'A matrix equation gives one equation for each row of the product, so write each row out with its signs. Choice A comes from writing row 1 as $6 + a = 4$, which drops the negative sign on $-1$. Choice C is the product $ab$, and the question asks for $a + b$.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'Given the vectors $\mathbf{u} = \langle 2, -3\rangle$ and $\mathbf{v} = \langle -4, 7\rangle$, what is the magnitude of $3\mathbf{u} + 2\mathbf{v}$?',
         options=['$3$', r'$\sqrt{21}$', r'$\sqrt{29}$', '$7$'], correct=2,
         sol=r'<strong>Given:</strong> $\mathbf{u} = \langle 2, -3\rangle$ and $\mathbf{v} = \langle -4, 7\rangle$.<br><br><strong>Step 1: scalar multiples.</strong> $3\mathbf{u} = \langle 6, -9\rangle$ and $2\mathbf{v} = \langle -8, 14\rangle$.<br><strong>Step 2: add by components.</strong> $\langle 6 - 8,\ {-9} + 14\rangle = \langle -2, 5\rangle$.<br><strong>Step 3: find the magnitude.</strong> $\sqrt{(-2)^2 + 5^2} = \sqrt{4 + 25} = \sqrt{29}$, which is about $5.4$.',
         trap=r'The magnitude is not the sum of the components. Choice A adds $-2$ and $5$, and choice D adds $2$ and $5$. Choice B subtracts the squares, $25 - 4$. Squaring $-2$ gives $+4$, so the squares are added.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=DET_NOTE + r' For what positive value of $x$ is the determinant of $' + M(('x', 5), (4, 'x + 1')) + '$ equal to $0$?',
         options=['$4$', r'$2\sqrt{5}$', '$5$', '$20$'], correct=0,
         sol=r'<strong>Given:</strong> $a = x$, $b = 5$, $c = 4$ and $d = x + 1$, and the determinant is $0$.<br><br><strong>Step 1: write the determinant.</strong> $x(x + 1) - 5(4) = 0$.<br><strong>Step 2: put the equation in standard form.</strong> $x^2 + x - 20 = 0$.<br><strong>Step 3: factor.</strong> $(x + 5)(x - 4) = 0$, so $x = -5$ or $x = 4$.<br><strong>Step 4: answer the question.</strong> The positive value is $4$. Check: $4(5) - 5(4) = 0$. ✓',
         trap=r'A determinant that equals a number gives you an equation to solve. Keep an entry such as $x + 1$ in parentheses when you multiply. Choice B solves $x^2 = 20$, which leaves out the $+ 1$ in the lower right entry. Choice C is the size of the other solution, $-5$, but the question asks for the positive value.'),
    dict(ess=False, type='mc', diff='Hard', fig='c6',
         stem=r'The complex numbers $z_1$ and $z_2$ are graphed in the complex plane shown above. What is the product $z_1 \cdot z_2$?',
         options=[r'$-8 - 15i$', r'$7 + 22i$', r'$-23 + 22i$', r'$2 - 2i$'], correct=1,
         sol=r'<strong>Given:</strong> $z_1$ is at the point $(-2, 3)$ and $z_2$ is at the point $(4, -5)$.<br><br><strong>Step 1: read the numbers.</strong> $z_1 = -2 + 3i$ and $z_2 = 4 - 5i$.<br><strong>Step 2: FOIL.</strong> $(-2 + 3i)(4 - 5i)$ $= -8 + 10i + 12i - 15i^2$.<br><strong>Step 3: replace $i^2$ and combine.</strong> $-15i^2 = 15$, so the product is $7 + 22i$.',
         trap=r'Read each point as a complex number first, then multiply with all four FOIL terms. Choice A multiplies the real parts and the imaginary parts separately, $(-2)(4)$ and $(3)(-5)$. Choice C treats $-15i^2$ as $-15$. Choice D is the sum $z_1 + z_2$.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'For the imaginary unit $i$, where $i^2 = -1$, which of the following is equal to $(1 + 2i)(3 + i)$?',
         opts=[r'$4 + 3i$', r'$5 + 7i$', r'$1 + 7i$', r'$3 + 2i$'], correct=2,
         exp=r'FOIL gives $3 + i + 6i + 2i^2$. Since $2i^2 = -2$, the product is $1 + 7i$. The value $5 + 7i$ comes from treating $2i^2$ as $+2$, and $4 + 3i$ is the sum.'),
    dict(q=r'What is the matrix product $' + M((3, -2), (1, 5)) + M((4,), (3,)) + '$?',
         opts=['$' + M((6,), (19,)) + '$', '$' + M((12,), (15,)) + '$', '$' + M((18,), (19,)) + '$', '$' + M((12, -6), (4, 15)) + '$'], correct=0,
         exp=r'A $2 \times 2$ matrix times a $2 \times 1$ matrix is $2 \times 1$. Row 1 gives $3(4) + (-2)(3) = 6$, and row 2 gives $1(4) + 5(3) = 19$.'),
    dict(q=r'What is the magnitude of the vector $\langle 10, -24\rangle$?',
         opts=['$14$', '$26$', '$34$', r'$\sqrt{476}$'], correct=1,
         exp=r'$\sqrt{10^2 + (-24)^2} = \sqrt{100 + 576}$ $= \sqrt{676} = 26$. Squaring $-24$ gives $+576$, so the squares are added.'),
]


# ───────────────────────── Figures ─────────────────────────
def num(v):
    """A number as figure text, with a true minus sign."""
    return (MINUS if v < 0 else '') + str(abs(v))


def imag(v):
    """A label on the imaginary axis: i, 2i, -3i."""
    return (MINUS if v < 0 else '') + ('' if abs(v) == 1 else str(abs(v))) + 'i'


def plane(x0, x1, y0, y1, unit, **k):
    """A coordinate figure with a unit grid and the same scale on both axes. The renderer pads 22 px on each side."""
    d = dict(xmin=x0, xmax=x1, ymin=y0, ymax=y1, w=round(44 + (x1 - x0) * unit), h=round(44 + (y1 - y0) * unit), grid=1)
    d.update(k)
    return d


def ticks(xs=(), ys=(), complex_plane=False):
    return [dict(x=v, label=num(v)) for v in xs] + [dict(y=v, label=imag(v) if complex_plane else num(v)) for v in ys]


def arrow(p, q, cls='vec'):
    return dict(x1=p[0], y1=p[1], x2=q[0], y2=q[1], cls=cls)


def dash(p, q, cls=None):
    d = dict(x1=p[0], y1=p[1], x2=q[0], y2=q[1])
    if cls: d['cls'] = cls
    return d


def text(p, t, dx=0, dy=0, cls='up'):
    return dict(x=p[0], y=p[1], text=t, cls=cls, dx=dx, dy=dy)


def dot(p, label=None, dx=None, dy=None):
    d = dict(x=p[0], y=p[1])
    if label: d['label'] = label
    if dx is not None: d['dx'] = dx
    if dy is not None: d['dy'] = dy
    return d


def axis_names(fig):
    """Names for the two axes of a complex plane (the renderer's x, y and O labels are switched off with plain)."""
    return [dict(x=fig['xmax'], y=0, text='real axis', cls='note', dx=-46, dy=-7),
            dict(x=0, y=fig['ymax'], text='imaginary axis', cls='note', dx=8, dy=8)]


FIGS = {}

# --- Rule 5: one vector with its components, and a sum drawn tip to tail
f = plane(-0.8, 6.8, -0.8, 5.8, 28,
    alt='a vector drawn on a grid from the point (1, 1) to the point (5, 4); dashed lines show its horizontal component, 4, and its vertical component, 3, and its length is 5',
    arrows=[arrow((1, 1), (5, 4))], segs=[dash((1, 1), (5, 1)), dash((5, 1), (5, 4))],
    squares=[dict(x=5, y=1, u=[-1, 0], v=[0, 1], size=8)],
    points=[dot((1, 1))],
    ticks=ticks(range(1, 7), range(1, 6)),
    labels=[text((3, 1), '4', dx=-4, dy=17, cls='g'), text((5, 2.5), '3', dx=8, dy=5, cls='g'),
            text((3, 2.5), '⟨4, 3⟩', dx=-44, dy=-8, cls='g'), text((3, 2.5), 'length 5', dx=-48, dy=-27, cls='note')])
FIGS['r_vec'] = f
f = plane(-0.8, 9.8, -0.8, 8.8, 22,
    alt='vector u drawn from the origin to the point (3, 7) and vector v drawn from (3, 7) to (8, 5); a dashed arrow from the origin to (8, 5) is the sum u + v',
    arrows=[arrow((0, 0), (8, 5), 'vec3'), arrow((0, 0), (3, 7)), arrow((3, 7), (8, 5), 'vec2')],
    ticks=ticks((2, 4, 6, 8), (2, 4, 6, 8)),
    labels=[text((1.5, 3.5), 'u', dx=-15, dy=-2, cls='b'), text((5.5, 6), 'v', dx=2, dy=-9, cls='b'),
            text((4, 2.5), 'u + v', dx=10, dy=13, cls='b')])
FIGS['r_sum'] = f

# --- Rule 7: 3 + 2i, its conjugate, and -4 + i
f = plane(-4.8, 5.8, -3.8, 3.8, 28, plain=True,
    alt='the complex plane, with a horizontal real axis and a vertical imaginary axis; the number 3 + 2i is the point 3 units right and 2 units up, at distance the square root of 13 from the origin; its conjugate 3 - 2i is 3 units right and 2 units down; the number -4 + i is 4 units left and 1 unit up',
    segs=[dash((0, 0), (3, 2), 'thin'), dash((3, 2), (3, -2))],
    points=[dot((3, 2)), dot((3, -2)), dot((-4, 1))],
    ticks=ticks((-4, -2, 2, 4), (-2, 2), True))
f['labels'] = axis_names(f) + [text((3, 2), '3 + 2i', dx=8, dy=-6), text((3, -2), '3 ' + MINUS + ' 2i', dx=8, dy=15),
                               text((-4, 1), MINUS + '4 + i', dx=-14, dy=-9), text((1.5, 1), '√13', dx=-22, dy=-7)]
FIGS['r_plane'] = f

# --- Step 5: u = <5, 4>, then v = <7, 1>
f = plane(-0.8, 13.8, -0.8, 6.8, 22,
    alt='vector u drawn from the origin to the point (5, 4) and vector v drawn from (5, 4) to (12, 5); a dashed arrow runs from the origin to (12, 5)',
    arrows=[arrow((0, 0), (12, 5), 'vec3'), arrow((0, 0), (5, 4)), arrow((5, 4), (12, 5), 'vec2')],
    points=[dot((5, 4)), dot((12, 5))],
    ticks=ticks((2, 4, 6, 8, 10, 12), (2, 4, 6)),
    labels=[text((2.5, 2), 'u', dx=-15, dy=-3, cls='b'), text((8.5, 4.5), 'v', dx=0, dy=-9, cls='b'),
            text((5, 4), '(5, 4)', dx=-34, dy=-9), text((12, 5), '(12, 5)', dx=-20, dy=-11)])
FIGS['s5'] = f

# --- Step 7: -3 + i and 5 + 7i
f = plane(-4.8, 7.4, -1.8, 8.8, 24, plain=True,
    alt='the complex plane with the points -3 + i and 5 + 7i; a dashed horizontal segment of length 8 and a dashed vertical segment of length 6 form a right triangle with the segment between the two points',
    segs=[dash((-3, 1), (5, 7), 'thin'), dash((-3, 1), (5, 1)), dash((5, 1), (5, 7))],
    squares=[dict(x=5, y=1, u=[-1, 0], v=[0, 1], size=8)],
    points=[dot((-3, 1)), dot((5, 7))],
    ticks=ticks((-4, -2, 2, 4, 6), (2, 4, 6, 8), True))
f['labels'] = axis_names(f) + [text((-3, 1), MINUS + '3 + i', dx=-36, dy=18), text((5, 7), '5 + 7i', dx=8, dy=-5),
                               text((1, 1), '8', dx=-4, dy=16, cls='g'), text((5, 4), '6', dx=8, dy=5, cls='g')]
FIGS['s7'] = f

# --- Skill Practice C: the point P = -4 + 3i
f = plane(-5.8, 3.8, -2.8, 4.8, 30, plain=True,
    alt='the complex plane with point P located 4 units to the left of the origin and 3 units up',
    points=[dot((-4, 3), 'P', -15, -7)],
    ticks=ticks((-5, -4, -3, -2, -1, 1, 2, 3), (-2, -1, 1, 2, 3, 4), True))
f['labels'] = axis_names(f)
FIGS['fc4'] = f

# --- Skill Practice E: the vector from A(-2, 3) to B(3, -1)
f = plane(-3.8, 4.8, -2.8, 4.8, 30,
    alt='an arrow drawn on a grid from point A at (-2, 3) to point B at (3, -1)',
    arrows=[arrow((-2, 3), (3, -1))],
    points=[dot((-2, 3), 'A', -15, -6), dot((3, -1), 'B', 8, 13)],
    ticks=ticks((-3, -2, -1, 1, 3, 4), (-2, -1, 1, 2, 3, 4)))
FIGS['fe3'] = f

# --- Practice 10: the vector from A(-3, 2) to B(4, -1)
f = plane(-4.8, 5.8, -2.8, 3.8, 30,
    alt='an arrow drawn on a grid from point A at (-3, 2) to point B at (4, -1)',
    arrows=[arrow((-3, 2), (4, -1))],
    points=[dot((-3, 2), 'A', -15, -6), dot((4, -1), 'B', 8, 13)],
    ticks=ticks((-4, -3, -2, -1, 1, 3, 4, 5), (-2, -1, 1, 2, 3)))
FIGS['p10'] = f

# --- Challenge 6: z1 = -2 + 3i and z2 = 4 - 5i
f = plane(-3.8, 6.4, -6.8, 4.8, 28, plain=True,
    alt='the complex plane with point z1 located 2 units left of the origin and 3 units up, and point z2 located 4 units right of the origin and 5 units down',
    points=[dot((-2, 3)), dot((4, -5))],
    ticks=ticks((-3, -2, -1, 1, 2, 3, 4, 5), (-6, -5, -4, -3, -2, -1, 1, 2, 3, 4), True))
f['labels'] = axis_names(f) + [text((-2, 3), 'z₁', dx=-19, dy=-7, cls='it g'), text((4, -5), 'z₂', dx=8, dy=15, cls='it g')]
FIGS['c6'] = f

def tick_box(f, t):
    """The pixel box of a tick label, as the shell's renderer places it (pad 22; x labels under the axis, y labels left of it)."""
    sx = (f['w'] - 44) / (f['xmax'] - f['xmin']); sy = (f['h'] - 44) / (f['ymax'] - f['ymin'])
    X = lambda v: 22 + (v - f['xmin']) * sx
    Y = lambda v: 22 + (f['ymax'] - v) * sy
    n = len(str(t['label']))
    if 'x' in t:
        return (X(t['x']) - 4, Y(0) + 6, X(t['x']) - 4 + 6.5 * n, Y(0) + 17)
    x0 = X(0) - 16 - 6 * (n - 1)
    return (x0, Y(t['y']) - 6, x0 + 6.5 * n, Y(t['y']) + 5)


def tick_hit(f, t, margin=3):
    """True when an arrow or a segment of figure f runs through the label of tick t."""
    sx = (f['w'] - 44) / (f['xmax'] - f['xmin']); sy = (f['h'] - 44) / (f['ymax'] - f['ymin'])
    X = lambda v: 22 + (v - f['xmin']) * sx
    Y = lambda v: 22 + (f['ymax'] - v) * sy
    a, b, c, d = tick_box(f, t)
    for g in list(f.get('arrows', [])) + list(f.get('segs', [])):
        for k in range(401):
            px = X(g['x1']) + (X(g['x2']) - X(g['x1'])) * k / 400
            py = Y(g['y1']) + (Y(g['y2']) - Y(g['y1'])) * k / 400
            if a - margin <= px <= c + margin and b - margin <= py <= d + margin:
                return True
    return False


# a tick whose label would sit under an arrow or a segment is left off (the unit grid still shows the scale)
DROPPED_TICKS = {}
for _name, _f in FIGS.items():
    _f['points'] = list(_f.get('points', []))
    _keep = []
    for _t in _f.get('ticks', []):
        if tick_hit(_f, _t):
            DROPPED_TICKS.setdefault(_name, []).append(_t)
        else:
            _keep.append(_t)
    _f['ticks'] = _keep


# additions to the shell's coordinate-figure renderer: a unit grid, and arrows for vectors
GRID_JS = r"""    if (o.grid) {
        for (var gx = Math.ceil(xmin - 1e-9); gx <= xmax + 1e-9; gx += o.grid) s += '<line class="grid" x1="' + X(gx).toFixed(1) + '" y1="' + Y(ymin).toFixed(1) + '" x2="' + X(gx).toFixed(1) + '" y2="' + Y(ymax).toFixed(1) + '"/>';
        for (var gy = Math.ceil(ymin - 1e-9); gy <= ymax + 1e-9; gy += o.grid) s += '<line class="grid" x1="' + X(xmin).toFixed(1) + '" y1="' + Y(gy).toFixed(1) + '" x2="' + X(xmax).toFixed(1) + '" y2="' + Y(gy).toFixed(1) + '"/>';
    }
"""
ARROWS_JS = r"""    (o.arrows || []).forEach(function(a) {
        var x1 = X(a.x1), y1 = Y(a.y1), x2 = X(a.x2), y2 = Y(a.y2), cls = a.cls || 'vec';
        var len = Math.hypot(x2 - x1, y2 - y1) || 1, ux = (x2 - x1) / len, uy = (y2 - y1) / len, hl = 11, hw = 4.6;
        var bx = x2 - ux * hl, by = y2 - uy * hl;
        s += '<line class="' + cls + '" x1="' + x1.toFixed(1) + '" y1="' + y1.toFixed(1) + '" x2="' + (x2 - ux * (hl - 2)).toFixed(1) + '" y2="' + (y2 - uy * (hl - 2)).toFixed(1) + '"/>';
        s += '<polygon class="' + cls + 'h" points="' + x2.toFixed(1) + ',' + y2.toFixed(1) + ' ' + (bx - uy * hw).toFixed(1) + ',' + (by + ux * hw).toFixed(1) + ' ' + (bx + uy * hw).toFixed(1) + ',' + (by - ux * hw).toFixed(1) + '"/>';
    });
"""
# additions to the typed-answer grader: complex numbers and vectors are compared part by part
PARSE_JS = r"""function parseComplex(raw) {
    var s = normalizeAns(raw).toLowerCase().replace(/\*/g, '');
    if (s.indexOf('i') === -1) return null;
    var terms = s.match(/[+-]?[^+-]+/g);
    if (!terms || terms.join('') !== s) return null;
    var re = 0, im = 0;
    for (var k = 0; k < terms.length; k++) {
        var t = terms[k], sign = 1, v;
        if (t.charAt(0) === '-') { sign = -1; t = t.slice(1); } else if (t.charAt(0) === '+') { t = t.slice(1); }
        if (t.indexOf('i') !== -1) {
            var c = t.replace('i', '');
            if (c.indexOf('i') !== -1) return null;
            v = c === '' ? 1 : parseVal(c.charAt(0) === '/' ? '1' + c : c);
            if (v == null) return null;
            im += sign * v;
        } else {
            v = parseVal(t);
            if (v == null) return null;
            re += sign * v;
        }
    }
    return [re, im];
}
function parseVec(raw) {
    var s = String(raw == null ? '' : raw).replace(/[−–]/g, '-').replace(/\s+/g, '');
    var m = s.match(/^[<⟨(\[]?([^<>⟨⟩()\[\]]+)[>⟩)\]]?$/);
    if (!m || m[1].indexOf(',') === -1) return null;
    var parts = m[1].split(','), out = [];
    for (var k = 0; k < parts.length; k++) { var v = parseVal(parts[k]); if (v == null) return null; out.push(v); }
    return out;
}
function sameParts(a, b) {
    if (!a || !b || a.length !== b.length) return false;
    for (var k = 0; k < a.length; k++) if (Math.abs(a[k] - b[k]) > 1e-9) return false;
    return true;
}
"""
MATCH_OLD = """    if (acceptList.indexOf(val) !== -1) return true;
    var num = parseVal(raw);"""
MATCH_NEW = """    if (acceptList.indexOf(val) !== -1) return true;
    var first = String(acceptList[0]);
    if (/[<⟨]/.test(first)) {            /* a vector: <a, b> */
        var pv = parseVec(raw);
        return acceptList.some(function(a) { return sameParts(pv, parseVec(a)); });
    }
    if (/i/.test(first)) {               /* a complex number: a + bi */
        var rv = parseVal(raw), pc = parseComplex(raw) || (rv == null ? null : [rv, 0]);
        return acceptList.some(function(a) { return sameParts(pc, parseComplex(a)); });
    }
    var num = parseVal(raw);"""
FIG_CSS = ('.fig .grid { stroke: #E4DDCA; stroke-width: 1; }\n'
           '.fig .vec { stroke: #21442B; stroke-width: 2.2; fill: none; }\n.fig .vech { fill: #21442B; }\n'
           '.fig .vec2 { stroke: #BC6C26; stroke-width: 2.2; fill: none; }\n.fig .vec2h { fill: #BC6C26; }\n'
           '.fig .vec3 { stroke: #2D2D2D; stroke-width: 1.7; stroke-dasharray: 6 4; fill: none; }\n.fig .vec3h { fill: #2D2D2D; }\n'
           '.fig text.b { font-weight: 700; font-size: 15px; }')


def js_data(obj):
    def walk(o):
        if isinstance(o, str):
            assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', o), 'control character in content (a string is missing its r prefix): ' + repr(o[:80])
            return nw(o)
        if isinstance(o, list):
            return [walk(x) for x in o]
        if isinstance(o, dict):
            return {k: (v if k in ('accept', 'desmos', 'options', 'opts') else walk(v)) for k, v in o.items()}
        return o
    return json.dumps(walk(obj), ensure_ascii=False).replace('</', '<\\/')


def build(shell):
    html = series_links.strip(shell)          # the Triangles page without its links between the SAT sheets

    def sub(pattern, repl, count=1, flags=re.S):
        nonlocal html
        html, n = re.subn(pattern, lambda m: repl, html, flags=flags)
        assert n == count, 'expected %d match(es) for %r, got %d' % (count, pattern[:60], n)

    def swap(old, new, count=1):
        nonlocal html
        n = html.count(old)
        assert n == count, 'expected %d of %r, got %d' % (count, old[:60], n)
        html = html.replace(old, new)

    # data
    for name, data in (('STEPS', STEPS), ('FLUENCY', FLUENCY), ('GAUNTLET', GAUNTLET), ('CHALLENGE', CHALLENGE), ('EXIT', EXIT)):
        sub(r'^var %s = \[.*?\];$' % name, 'var %s = %s;' % (name, js_data(data)), flags=re.M)
    sub(r'^var FIGS = \{\n.*?^\};$', 'var FIGS = ' + json.dumps(FIGS, ensure_ascii=False, indent=1) + ';', flags=re.M | re.S)

    # the coordinate-figure renderer: a grid under the axes, arrows, and an option to leave off the x, y and O labels
    swap('    // axes with arrowheads\n', GRID_JS + '    // axes with arrowheads\n')
    swap("""    if (ymin <= 0 && ymax >= 0) s += '<text class="it" x="' + (X(xmax) - 2)""",
         """    if (!o.plain && ymin <= 0 && ymax >= 0) s += '<text class="it" x="' + (X(xmax) - 2)""")
    swap("""    if (xmin <= 0 && xmax >= 0) s += '<text class="it" x="' + (X(0) + 7)""",
         """    if (!o.plain && xmin <= 0 && xmax >= 0) s += '<text class="it" x="' + (X(0) + 7)""")
    swap("""    if (xmin <= 0 && xmax >= 0 && ymin <= 0 && ymax >= 0) s += '<text class="it" x="' + (X(0) - 12)""",
         """    if (!o.plain && xmin <= 0 && xmax >= 0 && ymin <= 0 && ymax >= 0) s += '<text class="it" x="' + (X(0) - 12)""")
    swap("    (o.segs || []).forEach(function(g) {\n        s += '<line class=\"' + (g.cls || 'dash') + '\" x1=\"' + X(g.x1)",
         ARROWS_JS + "    (o.segs || []).forEach(function(g) {\n        s += '<line class=\"' + (g.cls || 'dash') + '\" x1=\"' + X(g.x1)")
    swap('.fig .ln2 { stroke: #BC6C26; stroke-width: 2; fill: none; }', '.fig .ln2 { stroke: #BC6C26; stroke-width: 2; fill: none; }\n' + FIG_CSS)
    swap('.fig .circ{fill:none;stroke:#21442B;stroke-width:2}',
         '.fig .circ{fill:none;stroke:#21442B;stroke-width:2}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}'
         + re.sub(r'\s*([{};:])\s*', r'\1', FIG_CSS.replace('\n', '')))

    # the typed-answer grader
    swap('function answerMatches(raw, acceptList) {', PARSE_JS + 'function answerMatches(raw, acceptList) {')
    swap(MATCH_OLD, MATCH_NEW)

    # Skill Practice items can carry a figure: it sits between the question and the answer row, and goes into the tutor report
    swap("""html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
         """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")
    swap(": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")

    # tutor report: a multiple-choice answer is the sheet's own option text (it can hold a matrix, written with &amp;), so it is
    # printed as it is, the way the report already prints the correct answer; only an answer the student typed is escaped
    swap("yours: has ? gAnswerText(i) : '', correct: gCorrectText(i),", "mc: p.type === 'mc', yours: has ? gAnswerText(i) : '', correct: gCorrectText(i),")
    swap("checked: !!st.checked, ok: !!(st.checked && st.ok),", "checked: !!st.checked, ok: !!(st.checked && st.ok), mc: p.type === 'mc',")
    swap("f.items.push({ n: n, sec: sec.sec, ok: !!r.ok, yours:", "f.items.push({ n: n, sec: sec.sec, ok: !!r.ok, mc: !!it.mc, yours:")
    swap("x.items.push({ n: i + 1, ok: !!r.ok, yours:", "x.items.push({ n: i + 1, ok: !!r.ok, mc: true, yours:")
    swap("    var mark = function(ok) { return ok ? '<span class=\"ok\">&#10003;</span>'",
         "    var yours = function(i) { return i.mc ? i.yours : esc(i.yours); };\n    var mark = function(ok) { return ok ? '<span class=\"ok\">&#10003;</span>'")
    swap("(r.i.yours ? esc(r.i.yours) : '<em>nothing</em>')", "(r.i.yours ? yours(r.i) : '<em>nothing</em>')")
    swap("i.answered ? esc(i.yours) : '<em>no answer</em>'", "i.answered ? yours(i) : '<em>no answer</em>'")
    swap("esc(i.diff), esc(i.yours), i.correct, mark(i.ok)]", "esc(i.diff), yours(i), i.correct, mark(i.ok)]")
    swap("return row([i.n, esc(i.sec), i.q, esc(i.yours), i.correct, mark(i.ok)]", "return row([i.n, esc(i.sec), i.q, yours(i), i.correct, mark(i.ok)]")
    swap("return row([i.n, i.q, esc(i.yours), i.correct, mark(i.ok)]", "return row([i.n, i.q, yours(i), i.correct, mark(i.ok)]")

    # on a phone, tighter cells let the five-column table of powers fit the screen
    swap('.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }',
         '.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }\n@media (max-width: 480px) { .tbl-wrap table.cases th { padding: 8px 5px; letter-spacing: 0.2px; font-size: 10.5px; } .tbl-wrap table.cases td { padding: 9px 5px; font-size: 14px; } }')

    # keeps two stacked fractions on neighbouring lines from touching, in the page and in the tutor report
    # (a margin below a formula would lift it off the line of text)
    swap('.nw { white-space: nowrap; }', '.nw { white-space: nowrap; }\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }')
    swap('.nw{white-space:nowrap}', '.nw{white-space:nowrap}mjx-container[jax="SVG"] > svg{margin-top:4px}')

    # tab 1
    sub(r'<div class="ref-page">\n.*?\n</div>\n    </div>\n\n    <!-- ============ TAB 2',
        '<div class="ref-page">\n' + RULES + '</div>\n    </div>\n\n    <!-- ============ TAB 2')
    swap('<h2>Triangle rules</h2>', '<h2>Rules for complex numbers, matrices and vectors</h2>')
    swap('>1. Triangle Rules</button>', '>1. The Rules</button>')

    # titles, header, footer, storage key
    swap('SAT Math: Triangles', TITLE, 2)
    swap('CONCEPT + DRILLS &bull; TRIANGLES', 'CONCEPT + DRILLS &bull; COMPLEX NUMBERS, MATRICES, VECTORS')
    swap('SAT MATH SERIES', 'ACT MATH')
    swap('&bull; SAT Math Series: Triangles', '&bull; ' + TITLE)
    swap('sat-triangles-sheet:rule', KEY, 5)
    swap('4. SAT-Style Practice</button>', '4. ACT-Style Practice</button>')

    # tab 2 intro and stepper hint
    sub(r'<p>The main idea behind these rules is simple:.*?</p>',
        nw('<p>The main idea behind these rules is simple: <strong>each of these objects is a set of numbers with an order, and you work with it one part at a time.</strong> '
           'A complex number has a real part and an imaginary part, a matrix has rows and columns, and a vector has components. '
           'Adding and subtracting work part by part in all three. Multiplying is where each one has its own rule: $i^2 = -1$ for complex numbers, and row times column for matrices. '
           'Each question asks you to notice which object you have been given, then choose the rule that fits the operation.</p>'))
    swap("(i === 5 ? 'That was the last starred step. The next three cover rules that come up less often.' : '')",
         "(i === %d ? 'That was the last starred step. The next three cover rules that come up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    swap('Step 1 of 9', 'Step 1 of %d' % len(STEPS))

    # tab 3 note
    swap('There is no time limit here. Sketch a quick figure when a question does not give one. Enter angle measures as numbers, without the degree symbol.',
         'There is no time limit here. Enter a complex number in the form a + bi, such as 3 - 2i. Enter a vector with angle brackets and a comma, such as &lt;3, -2&gt;.')

    # tab 4
    swap('<h2>SAT-Style Practice: Choose Your Approach</h2>', '<h2>ACT-Style Practice: Choose Your Approach</h2>')
    n_figs = sum(1 for q in GAUNTLET if q.get('fig'))
    sub(r'<p>Ten SAT-style questions in the two digital-test formats:.*?</p>',
        nw('<p>Ten ACT-style questions, each with four answer choices. They move from easier questions to medium-hard at the end, '
           'and %s a figure. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
           'Before you compute, note what the question asks for: a complex number, a matrix, a single entry, a vector or a length. '
           'A calculator is permitted on the ACT Math test, so the Desmos button is available here. These questions can be worked by hand, and the calculator can help you check your arithmetic. '
           'Once you feel comfortable, turn on the timer and aim for a steady pace of about one minute per question.</p>'
           % {1: 'one includes', 2: 'two include', 3: 'three include'}[n_figs]))
    swap("var dirs = { mc: 'Select one answer choice.'", "var dirs = { mc: 'Choose the best answer.'")
    swap('/* ================= Gauntlet (digital SAT formats) ================= */', '/* ================= Practice set (ACT format: all multiple choice) ================= */')
    swap('/* SAT-style tolerance: a decimal truncated or rounded to 3 places counts */', '/* tolerance: a decimal truncated or rounded to 3 places counts */')

    # tab 5
    sub(r'<p>These eight questions build on the practice set,.*?</p>',
        '<p>These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter in the later part of the ACT Math test. '
        'Each is a rule you already have, paired with a second idea (an unknown inside a product, a long sum with a pattern, a matrix equation, '
        'a length after two vectors are combined, a determinant that leads to a quadratic equation, two numbers read from the complex plane). Work each one, then check it right away. '
        'Focus on understanding why each approach works, even when your first attempt needs adjusting. Questions marked <strong>&#9733; starred rule</strong> use the essential rules; '
        'the ones marked <em>extra</em> lean on the unstarred rules.</p>')

    # tab 6
    sub(r'\(Shape: “When a right triangle has.*?”\)',
        '(Shape: “When a question asks me to multiply two matrices, I ______ before I compute.”)')
    swap('the next time a triangle shows up', 'the next time a complex number, a matrix or a vector shows up')
    sub(r'<h3 [^>]*>Official extra reps</h3>.*?</div>\n    </div>\n</div>\n\n<div class="footer">',
        '<h3 style="font-family:\'Switzer\',\'Space Grotesk\',sans-serif; color:var(--brown-dark); margin-bottom:6px;">Where to practice next</h3>\n'
        '            <p style="font-size:14px;"><strong>Start with official ACT practice.</strong> ACT publishes free practice tests and sample questions. '
        'This sheet builds the strategies; an official practice test is where you meet the real questions. '
        '<a href="https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html" ' + LINK + '>Open ACT test prep &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For more practice with quadratic equations, which is where complex solutions come from, see '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-2-Quadratics.html" ' + LINK + '>SAT Math: Quadratics &#8594;</a>. '
        'For the Pythagorean theorem behind the length of a vector, see '
        '<a href="' + SITE + 'test-prep/sat/SAT-Math-4-Triangles.html" ' + LINK + '>SAT Math: Triangles &#8594;</a></p>\n'
        '            <p style="font-size:14px; margin-top:10px;">For other ACT Math topics, see '
        '<a href="' + SITE + 'test-prep/act/ACT-Math-Algebra-and-Functions.html" ' + LINK + '>ACT Math: Algebra and Functions &#8594;</a> and '
        '<a href="' + SITE + 'test-prep/act/ACT-Math-Trigonometry.html" ' + LINK + '>ACT Math: Trigonometry &#8594;</a></p>\n'
        '        </div>\n    </div>\n</div>\n\n<div class="footer">')

    # nothing from the triangles sheet should survive
    body = re.sub(r'data:image[^"]*', '', html)
    for word in ('Triangle rules', 'Bluebook', 'College Board', 'Khan', 'transversal', 'triangle inequality', 'SAT-style', 'SAT-Style',
                 'SAT Math Series', 'Similar Figures', 'digital-test', 'Ratios, Rates', 'degree symbol'):
        assert word not in body, 'shell text survived: ' + word
    assert chr(8212) not in body, 'em dash in output'
    return html


if __name__ == '__main__':
    shell_path, out_path = sys.argv[1], sys.argv[2]
    out = build(open(shell_path, encoding='utf-8').read())
    open(out_path, 'w', encoding='utf-8').write(out)
    print('wrote', out_path, len(out), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', len(FIGS), 'figures')
