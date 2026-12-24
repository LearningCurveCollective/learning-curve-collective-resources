#!/usr/bin/env python3
"""Builds ACT-Math-Number-Properties.html on the SAT Math topic-sheet shell.

Usage:
    python3 build_act_number_properties.py <shell.html> <out.html>

<shell.html> is the built SAT-Math-4-Triangles.html from the library (test-prep/sat/). This builder keeps
that file's CSS, tabs, graders, calculator panel and results kit, and swaps in ACT content, the same way
build_act_functions_graphs.py does. Every swap asserts that it matched, so a drifted shell fails loudly.
Fix content here and rebuild; do not hand-edit the HTML.
All questions are original to Learning Curve Collective.
verify_act_number_properties.py imports this file and recomputes the answer key, the lists and the figures.

What this builder adds to the shell:
  - Skill Practice items can carry a figure, and the tutor report prints a multiple-choice answer as the sheet wrote it;
  - a factor tree is drawn from its splits (TREE_84, TREE_180), so the numbers in a tree and its question cannot drift apart;
  - the diagram of the kinds of real numbers is drawn from the SETS table, which names the region each example belongs in;
  - the table of divisibility tests is written from the DIV_TESTS list.
"""
import json, math, re, sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'skill-update-sat-math-topic-sheet', 'scripts'))
import series_links
from fractions import Fraction

TITLE = 'ACT Math: Number Properties'
KEY = 'act-number-properties-sheet:rule'


SITE = 'https://learningcurvecollective.github.io/learning-curve-collective-resources/'
LINK = 'target="_blank" rel="noopener" style="color:var(--copper); font-weight:700;"'
MINUS = '−'
FORMULA = r'(?<![\\$])\$((?:\\.|[^$\\])+)\$'          # one formula; \$ inside it is a dollar sign, not the end


def link(path, text):
    return '<a href="%s%s" %s>%s &#8594;</a>' % (SITE, path, LINK, text)


def nw(s):
    """Keep a formula together with the punctuation that follows it, or with the rest of a hyphenated word such as x-axis,
    unless the formula is long (a long one may need the whole line on a phone)."""
    def seen(tex):                                             # about the number of characters that the formula shows
        return len(re.sub(r'\s+|[{}^_]', '', re.sub(r'\\[a-zA-Z]+', 'x', tex)))

    def keep(m_):                                              # every formula is matched whole, so a match never starts at a closing dollar sign
        if not m_.group(2) or seen(m_.group(1)) > 28:
            return m_.group(0)
        return '<span class="nw">%s%s</span>' % m_.groups()
    return re.sub(r'(?<![\\$])(\$(?:\\.|[^$\\])+\$)(-[a-z]+[.,;:?]?|[.,;:?]|)', keep, s)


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




def vtab(head, rows):
    """A small bordered table inside a question. The shell styles .vtab on the page and in the tutor report."""
    h = ''.join('<th>%s</th>' % c for c in head)
    b = ''.join('<tr><th>%s</th>%s</tr>' % (r[0], ''.join('<td>%s</td>' % c for c in r[1:])) for r in rows)
    return '<table class="vtab"><tr>%s</tr>%s</table>' % (h, b)


def m(v):
    """A number as math text."""
    return '$%s$' % v


# the divisibility tests in Rule 1: the divisor, the test in words, and an example number that passes it
DIV_TESTS = [
    (2, 'the last digit is even', 518),
    (3, 'the sum of the digits is a multiple of $3$', 471),
    (4, 'the last two digits form a multiple of $4$', 716),
    (5, 'the last digit is $0$ or $5$', 935),
    (6, 'the number passes the tests for $2$ and for $3$', 252),
    (9, 'the sum of the digits is a multiple of $9$', 837),
    (10, 'the last digit is $0$', 640),
]
# the primes listed in Rule 2
PRIMES_UNDER_30 = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
# the factor trees: a number, then the two parts it is split into; a part that is prime stands alone
TREE_84 = (84, (4, 2, 2), (21, 3, 7))
TREE_180 = (180, (18, 2, (9, 3, 3)), (10, 2, 5))


def num(v):
    """A whole number as math text, with a comma in the thousands."""
    s = '%d' % v
    return '$%s$' % (s if len(s) < 4 else s[:-3] + '{,}' + s[-3:])


# ───────────────────────── Tab 1: rules ─────────────────────────
RULES = (
    r'<p class="ref-intro">Factors, multiples, primes and the kinds of numbers support questions across the ACT Math test, and most directly the '
    r'Number and Quantity reporting category, which ACT lists at $10$ to $12$ percent of the scored math questions. The description that ACT '
    r'publishes for that category begins with knowledge of the real and complex number systems. This sheet covers six skills that these '
    r'questions use most: factors and multiples, prime factorization, the greatest common factor and the least common multiple, even and odd '
    r'integers, rational and irrational numbers, and consecutive integers. Two less common skills complete the list: operations defined by a '
    r'new symbol, and remainders in repeating patterns. ACT states that knowledge of basic formulas is assumed, so the starred rules are worth '
    r'knowing from memory. As you practice, start by identifying the question type. Then decide whether to list, factor or test small '
    r'numbers, and check that your answer addresses what the question asks.</p>' '\n'
    '<div class="legend"><span><span class="star">&#9733;</span> <strong>Essential:</strong> the rules you will use most often. '
    'Start here.</span><span><strong>Unstarred:</strong> comes up less often. Come back to these after you feel comfortable '
    'with the starred rules.</span></div>\n'
    + rule(1, 'Factors and multiples',
           r'A factor of an integer divides it with no remainder. A multiple of an integer is the result of multiplying it by an integer. '
           r'The two words describe one fact from two sides: $4 \cdot 9 = 36$, so $4$ and $9$ are factors of $36$, and $36$ is a multiple of $4$ and of $9$.',
           '<div class="fbox">\n'
           + frow('factor', r'$a$ is a factor of $n$ when $n \div a$ is an integer. “Divisor” means the same thing, and “$n$ is divisible by $a$” says the same fact')
           + frow('multiple', r'the positive multiples of $6$ are $6$, $12$, $18$, $24$ and so on')
           + frow('factor pairs', r'list the factors in pairs that multiply to the number, starting from $1$. Stop when the two numbers in a pair meet')
           + frow('size check', 'a positive factor is no larger than the number, and a positive multiple is no smaller than the number')
           + '</div>\n'
           + note(r'These tests tell whether a number is divisible by a small number without dividing.')
           + table(['Divisible by', 'Test', 'Example'], [[m(d), t, num(e)] for d, t, e in DIV_TESTS])
           + ex('A', r'The factor pairs of $36$ are $1 \cdot 36$, $2 \cdot 18$, $3 \cdot 12$, $4 \cdot 9$ and $6 \cdot 6$. So $36$ has $9$ positive factors: $1$, $2$, $3$, $4$, $6$, $9$, $12$, $18$ and $36$. The pair $6 \cdot 6$ adds only one factor.')
           + ex('B', r'Is $3$ a factor of $5{,}172$? The digits add to $5 + 1 + 7 + 2 = 15$, and $15$ is a multiple of $3$, so the answer is yes: $5{,}172 = 3 \cdot 1{,}724$.')
           + ex('C', r'Is $1{,}348$ divisible by $4$? The last two digits form $48 = 4 \cdot 12$, so yes. Is it divisible by $6$? It is even, but its digits add to $1 + 3 + 4 + 8 = 16$, which is not a multiple of $3$, so no.')
           + ex('D', r'How many multiples of $7$ are there from $1$ through $100$? Since $7 \cdot 14 = 98$ and $7 \cdot 15 = 105$, there are $14$ of them.')
           + note(r'The number $1$ is a factor of every integer, and every positive integer is both a factor and a multiple of itself.'))
    + rule(2, 'Prime numbers and prime factorization',
           r'A prime number is an integer greater than $1$ whose only positive factors are $1$ and itself. An integer greater than $1$ that is not '
           r'prime is called composite, and it can be written as a product of primes. That product is its prime factorization, and it is the same '
           r'no matter how you find it.',
           '<div class="fbox">\n'
           + frow('primes less than $30$', ', '.join(m(p) for p in PRIMES_UNDER_30[:-1]) + ' and ' + m(PRIMES_UNDER_30[-1]))
           + frow('two facts to know', r'$1$ is not a prime number, and $2$ is the only even prime number')
           + frow('prime factorization', r'$60 = 2^2 \cdot 3 \cdot 5$')
           + frow('testing for a prime', r'try the primes in order, and stop when the square of the next prime is larger than the number')
           + frow('counting factors', r'add $1$ to each exponent in the prime factorization, then multiply the results')
           + '</div>\n'
           + figslot('r_tree')
           + ex('A', r'The factor tree above splits $84$ into $4 \cdot 21$, then splits each part until every branch ends in a prime number. Collect the circled primes: $84 = 2^2 \cdot 3 \cdot 7$.')
           + ex('B', r'A different first split gives the same primes: $84 = 7 \cdot 12$ $= 7 \cdot 3 \cdot 4$ $= 7 \cdot 3 \cdot 2 \cdot 2$.')
           + ex('C', r'Is $91$ a prime number? It is not divisible by $2$, $3$ or $5$, but $91 = 7 \cdot 13$. So $91$ is composite.')
           + ex('D', r'Is $101$ a prime number? Try $2$, $3$, $5$ and $7$. None of them divides $101$, and the next prime is $11$, with $11^2 = 121$, which is larger than $101$. So $101$ is prime.')
           + ex('E', r'How many positive factors does $72$ have? Since $72 = 2^3 \cdot 3^2$, a factor of $72$ uses from zero to three $2$s and from zero to two $3$s. That is $4$ choices and $3$ choices: $(3 + 1)(2 + 1) = 12$ factors.')
           + note(r'A factor tree can start with any factor pair. Choose a pair that you see quickly, such as $10$ times something for a number that ends in $0$.'))
    + rule(3, 'Greatest common factor and least common multiple',
           r'The greatest common factor (GCF) of two positive integers is the largest integer that is a factor of both. The least common multiple '
           r'(LCM) is the smallest positive integer that is a multiple of both. The prime factorizations give both of them.',
           '<div class="fbox">\n'
           + frow('GCF', 'use only the primes that the two numbers share, each with the smaller of its two exponents')
           + frow('LCM', 'use every prime that appears in either number, each with the larger of its two exponents')
           + frow('a check', r'for two positive integers $a$ and $b$, the GCF times the LCM equals $a \cdot b$')
           + frow('no shared prime', r'the GCF is $1$ and the LCM is the product: for $8$ and $15$, the LCM is $8 \cdot 15 = 120$')
           + frow('which one', 'splitting two amounts into equal groups points to the GCF. Events that repeat and line up again point to the LCM')
           + '</div>\n'
           + ex('A', r'For $24 = 2^3 \cdot 3$ and $90 = 2 \cdot 3^2 \cdot 5$, the GCF is $2 \cdot 3 = 6$ and the LCM is $2^3 \cdot 3^2 \cdot 5 = 360$. Check: $6 \cdot 360 = 2{,}160$ and $24 \cdot 90 = 2{,}160$. ✓')
           + ex('B', r'To write $\dfrac{42}{70}$ in lowest terms, divide the top and the bottom by their GCF, which is $14$: $\dfrac{42}{70} = \dfrac{3}{5}$.')
           + ex('C', r'To add $\dfrac{5}{12} + \dfrac{7}{18}$, use the LCM of $12$ and $18$, which is $36$, as the common denominator: $\dfrac{15}{36} + \dfrac{14}{36} = \dfrac{29}{36}$.')
           + ex('D', r'One light flashes every $12$ seconds and another flashes every $20$ seconds. They flash together now. They next flash together after the LCM of $12$ and $20$, which is $60$ seconds.')
           + ex('E', r'A coach has $48$ granola bars and $60$ juice boxes and wants to pack identical snack bags with nothing left over. The greatest number of bags is the GCF of $48$ and $60$, which is $12$. Each bag gets $4$ bars and $5$ juice boxes.')
           + note(r'The same method works with variables. The GCF of $12x^3$ and $18x^2$ is $6x^2$, and their LCM is $36x^3$.'))
    + rule(4, 'Even and odd integers',
           r'An even integer is a multiple of $2$, and an odd integer is $1$ more than a multiple of $2$. Zero is even, and negative integers are '
           r'even or odd in the same way: $-6$ is even and $-7$ is odd. Whether a sum or a product is even or odd depends only on whether each part is even or odd.',
           '<div class="fbox">\n'
           + frow('forms', r'an even integer is $2k$ and an odd integer is $2k + 1$, where $k$ is an integer')
           + frow('sums', 'even + even is even, &nbsp; odd + odd is even, &nbsp; even + odd is odd. Differences follow the same pattern')
           + frow('products', 'a product of integers is even when at least one factor is even. It is odd only when every factor is odd')
           + frow('powers', r'for a positive integer exponent, a power of an even integer is even and a power of an odd integer is odd')
           + frow('quick test', r'try small numbers, such as $2$ for an even integer and $3$ for an odd one')
           + '</div>\n'
           + ex('A', r'$7 + 9 = 16$ is even, $7 \cdot 9 = 63$ is odd, and $7 \cdot 8 = 56$ is even.')
           + ex('B', r'If $n$ is odd, is $3n + 1$ even or odd? The product $3n$ is odd times odd, which is odd, and an odd integer plus $1$ is even. Test with $n = 5$: $3(5) + 1 = 16$.')
           + ex('C', r'A sum of five odd integers is odd. Four of them pair up into two even sums, and one odd integer is left: $1 + 3 + 5 + 7 + 9 = 25$.')
           + ex('D', r'If the product $ab$ of two integers is odd, then $a$ and $b$ are both odd, so the sum $a + b$ is even.')
           + ex('E', r'For every integer $n$, the value of $n^2 + n$ is even, because $n^2 + n = n(n + 1)$ is a product of two integers in a row, and one of them is even.')
           + note(r'There is no such pattern for division. $12 \div 4 = 3$ is odd, $12 \div 2 = 6$ is even, and $12 \div 8$ is not an integer.'))
    + rule(5, 'Rational and irrational numbers',
           r'A rational number can be written as a fraction of two integers, with a denominator that is not zero. An irrational number cannot be '
           r'written that way. Every real number is one or the other.',
           '<div class="fbox">\n'
           + frow('rational', r'integers, fractions, decimals that end and decimals that repeat: $-4$, &nbsp; $\dfrac{3}{8}$, &nbsp; $0.75$, &nbsp; $0.\overline{3}$')
           + frow('irrational', r'the decimal goes on without ending and without repeating: $\sqrt{2}$, &nbsp; $\sqrt{5}$, &nbsp; $\pi$')
           + frow('square roots', r'for a positive integer $n$, the number $\sqrt{n}$ is rational only when $n$ is a perfect square')
           + frow('inside the rationals', r'the whole numbers are $0$, $1$, $2$, $3$ and so on. The integers are the whole numbers and their opposites')
           + frow('combining', 'rational plus rational is rational, and rational times rational is rational. Rational plus irrational is irrational')
           + '</div>\n'
           + figslot('r_sets')
           + ex('A', r'$\sqrt{49} = 7$ is rational. $\sqrt{50}$ is irrational, because $50$ is between the perfect squares $49$ and $64$. In simplest form, $\sqrt{50} = 5\sqrt{2}$, which is about $7.07$.')
           + ex('B', r'A decimal that ends or repeats is rational: $0.125 = \dfrac{1}{8}$ and $0.\overline{3} = \dfrac{1}{3}$.')
           + ex('C', r'A product of two irrational numbers can be rational: $\sqrt{2} \cdot \sqrt{8} = \sqrt{16} = 4$.')
           + ex('D', r'The number $3 + \sqrt{5}$ is irrational, because it is a rational number plus an irrational one. The product $(3 + \sqrt{5})(3 - \sqrt{5})$ $= 9 - 5 = 4$ is rational.')
           + ex('E', r'To write $0.\overline{27}$ as a fraction, let $x = 0.\overline{27}$. Then $100x = 27.\overline{27}$. Subtract the first equation from the second: $99x = 27$, so $x = \dfrac{27}{99} = \dfrac{3}{11}$.')
           + note(r'A calculator shows only the first digits of a decimal, so it cannot show that a number is irrational. Use the perfect-square test. The fraction $\dfrac{22}{7}$ is close to $\pi$, but the two numbers are not equal: $\dfrac{22}{7}$ is rational and $\pi$ is irrational.'))
    + rule(6, 'Consecutive integers',
           r'Consecutive integers follow one another with a gap of $1$. Consecutive even integers have a gap of $2$, and so do consecutive odd '
           r'integers. Name the first one with a letter, and every other one is that letter plus a known number.',
           '<div class="fbox">\n'
           + frow('consecutive integers', r'$n$, &nbsp; $n + 1$, &nbsp; $n + 2$, and so on')
           + frow('consecutive even or odd', r'$n$, &nbsp; $n + 2$, &nbsp; $n + 4$, and so on. The first value decides whether they are even or odd')
           + frow('the middle', 'for an odd number of consecutive integers, the sum is the middle integer times how many there are')
           + frow('how many', r'the integers from $a$ through $b$ number $b - a + 1$')
           + frow('adding a long list', r'the sum of evenly spaced numbers is the first plus the last, times how many there are, divided by $2$')
           + '</div>\n'
           + ex('A', r'Three consecutive integers have a sum of $72$. Write $n + (n + 1) + (n + 2) = 72$, so $3n + 3 = 72$ and $n = 23$. The integers are $23$, $24$ and $25$. The middle shortcut agrees: $72 \div 3 = 24$.')
           + ex('B', r'Three consecutive odd integers have a sum of $57$. Write $n + (n + 2) + (n + 4) = 57$, so $3n + 6 = 57$ and $n = 17$. The integers are $17$, $19$ and $21$.')
           + ex('C', r'The integers from $15$ through $40$ number $40 - 15 + 1 = 26$. Subtracting alone gives $25$, which leaves out one end of the list.')
           + ex('D', r'The sum of the integers from $1$ through $20$ is $\dfrac{(1 + 20) \cdot 20}{2} = 210$.')
           + ex('E', r'The product of two consecutive positive integers is $156$. The product is between $12^2 = 144$ and $13^2 = 169$, so try $12$ and $13$: $12 \cdot 13 = 156$. ✓')
           + note(r'Read the last line of the question again before you answer. It may ask for the smallest integer, the largest, the middle one, or a sum.'))
    + rule(7, 'Defined operations',
           r'Some questions introduce a symbol that you have not seen and tell you what it means. The definition is a set of instructions. '
           r'Put the given numbers in place of the letters, in the same positions, and then compute.',
           '<div class="fbox">\n'
           + frow('read the positions', r'in $a \star b$, the letter $a$ stands for the first number and $b$ for the second')
           + frow('substitute', 'replace each letter with its number, and put parentheses around a negative number')
           + frow('order', r'the order usually matters: $a \star b$ and $b \star a$ can have different values')
           + frow('two steps', 'when the symbol appears twice, work inside the parentheses first, then use that result')
           + frow('an unknown', 'write out the definition with the unknown in its position, then solve the equation')
           + '</div>\n'
           + ex('A', r'Let $a \star b = a^2 - b$. Then $5 \star 3 = 5^2 - 3 = 22$.')
           + ex('B', r'With the same definition, $3 \star 5 = 3^2 - 5 = 4$. Switching the two numbers changed the result.')
           + ex('C', r'Let $a \oplus b = 2a + 3b$. Then $4 \oplus (-2) = 2(4) + 3(-2) = 2$.')
           + ex('D', r'With the same definition, find $(1 \oplus 2) \oplus 3$. Inside the parentheses, $1 \oplus 2 = 2(1) + 3(2) = 8$. Then $8 \oplus 3 = 2(8) + 3(3) = 25$.')
           + ex('E', r'With the same definition, solve $x \oplus 5 = 21$. The definition gives $2x + 15 = 21$, so $x = 3$.')
           + note(r'A defined symbol keeps its meaning only inside its own question. The next question that uses a star may define it another way.'),
           star=False)
    + rule(8, 'Remainders and repeating patterns',
           r'When a positive integer is divided by another, the result is a quotient and a remainder that is smaller than the divisor. '
           r'A remainder tells you where you are inside a cycle, so it answers questions about repeating patterns, days of the week and the last digit of a power.',
           '<div class="fbox">\n'
           + frow('division', r'$n = d \cdot q + r$, where $q$ is the quotient and the remainder $r$ is at least $0$ and less than $d$')
           + frow('remainder $0$', r'$d$ is a factor of $n$')
           + frow('repeating pattern', r'for a cycle of $c$ items, divide the position by $c$. The remainder gives the place in the cycle, and a remainder of $0$ means the last item')
           + frow('units digit', r'the units digit of a product depends only on the units digits of its factors, so the units digits of the powers of a number repeat in a cycle')
           + '</div>\n'
           + ex('A', r'$47$ divided by $6$ is $7$ with remainder $5$, because $47 = 6 \cdot 7 + 5$.')
           + ex('B', r'The letters A, B, C, D, E repeat in that order. Which letter is in position $43$? Since $43 = 5 \cdot 8 + 3$, eight full cycles end at position $40$, and position $43$ holds the third letter, C.')
           + ex('C', r'Today is Tuesday. Which day is it $100$ days from now? Since $100 = 7 \cdot 14 + 2$, fourteen full weeks pass and $2$ days are left over. The day is Thursday.')
           + ex('D', r'What is the units digit of $7^{30}$? The powers $7^1 = 7$, $7^2 = 49$, $7^3 = 343$ and $7^4 = 2{,}401$ end in $7$, $9$, $3$ and $1$, and then the cycle repeats. Since $30 = 4 \cdot 7 + 2$, the units digit is the second one in the cycle, $9$.')
           + ex('E', r'An integer $n$ leaves a remainder of $3$ when it is divided by $5$. What is the remainder when $2n$ is divided by $5$? Test with $n = 8$: $2(8) = 16 = 5 \cdot 3 + 1$, so the remainder is $1$.')
           + note(r'On a calculator, the decimal part of a quotient is not the remainder. $47 \div 6$ shows as about $7.83$. The remainder is what is left after the whole groups: $47 - 6 \cdot 7 = 5$.'),
           star=False)
    + '\n<hr class="ref-divider"><div class="ref-h">Common mistakes and what to check</div>\n'
      '<p>These are common setup and interpretation mistakes. Review them so you know what to check when an answer seems off.</p>\n'
    + mistake(1, 'counting 1 as a prime number', r'The prime numbers less than $10$ are $2$, $3$, $5$ and $7$. That is $4$ primes, not $5$. The number $1$ has only one positive factor, so it is not prime, and $9 = 3 \cdot 3$ is not prime either.')
    + mistake(2, 'stopping a list of factors early', r'The factor pairs of $48$ are $1 \cdot 48$, $2 \cdot 24$, $3 \cdot 16$, $4 \cdot 12$ and $6 \cdot 8$, so $48$ has $10$ positive factors. Work up from $1$ in order and test each number, so that a pair such as $3 \cdot 16$ is not skipped.')
    + mistake(3, 'switching the GCF and the LCM', r'For $6$ and $8$, the GCF is $2$ and the LCM is $24$. A common factor cannot be larger than the smaller number, and a common multiple cannot be smaller than the larger number.')
    + mistake(4, 'multiplying the two numbers to get the LCM', r'$6 \cdot 8 = 48$ is a common multiple of $6$ and $8$, but the least common multiple is $24$. The product is the LCM only when the two numbers share no prime factor.')
    + mistake(5, 'leaving zero and negative integers out of even and odd', r'Zero is even, because $0 = 2 \cdot 0$. The integer $-3$ is odd, because $-3 = 2(-2) + 1$. A question about “an even integer” includes these.')
    + mistake(6, 'treating every square root as irrational', r'$\sqrt{144} = 12$ and $\sqrt{\dfrac{9}{16}} = \dfrac{3}{4}$ are rational. Check for a perfect square under the root sign before you decide.')
    + mistake(7, 'using a gap of 1 for consecutive odd integers', r'Three consecutive odd integers are $n$, $n + 2$ and $n + 4$, such as $11$, $13$ and $15$. The expressions $n$, $n + 1$ and $n + 2$ would mix odd and even integers.')
    + mistake(8, 'switching the order in a defined operation', r'With $a \star b = a^2 - b$, the value of $2 \star 7$ is $2^2 - 7 = -3$, and the value of $7 \star 2$ is $7^2 - 2 = 47$. Match each number to its position in the definition.')
)
RULES = nw(RULES)
assert not re.search(r'[\x00-\x08\x0b-\x1f]|\t', RULES), 'control character in the rules (a string is missing its r prefix)'

# ───────────────────────── Tab 2: worked examples ─────────────────────────
STEPS = [
    dict(ess=True, name='Rule 1: Factors and multiples',
         rule=r'factors come in pairs that multiply to the number &nbsp;·&nbsp; a multiple of $6$ passes the tests for $2$ and for $3$',
         say='List the factor pairs in order, starting from 1, and stop when the two numbers in a pair meet. Then answer the question from the full list.',
         prob=r'How many positive factors does $90$ have? How many of those factors are multiples of $6$?',
         sol=r'<strong>Given:</strong> the number $90$.<br><strong>Step 1: list the factor pairs in order.</strong> $1 \cdot 90$, $2 \cdot 45$, $3 \cdot 30$, $5 \cdot 18$, $6 \cdot 15$ and $9 \cdot 10$. The numbers $4$, $7$ and $8$ do not divide $90$, and after $9$ the pairs repeat.<br><strong>Step 2: count.</strong> Six pairs give $12$ positive factors.<br><strong>Step 3: pick out the multiples of $6$.</strong> A multiple of $6$ is even and divisible by $3$. From the list, those are $6$, $18$, $30$ and $90$, which is $4$ factors.',
         trap=r'Counting the pairs and answering $6$. Each pair holds two different factors here, so six pairs give $12$ factors. Only a perfect square has a pair that counts once, such as $6 \cdot 6$ for $36$.',
         micro=dict(q=r'The number of positive factors of $28$ is', accept=['6'],
                    exp=r'The factor pairs are $1 \cdot 28$, $2 \cdot 14$ and $4 \cdot 7$, which gives $6$ factors.')),
    dict(ess=True, name='Rule 2: Prime numbers and prime factorization',
         rule=r'split until every branch ends in a prime &nbsp;·&nbsp; $1$ is not prime &nbsp;·&nbsp; $2$ is the only even prime',
         say='Start the tree with any factor pair you can see. Keep splitting each part that is not prime. Then write the primes in order with exponents.',
         fig='s2',
         prob=r'The factor tree above splits $180$ until every branch ends in a prime number. What is the prime factorization of $180$? What is the sum of the different prime factors of $180$? How many positive factors does $180$ have?',
         sol=r'<strong>Given:</strong> the tree ends in the primes $2$, $3$, $3$, $2$ and $5$.<br><strong>Step 1: write the prime factorization.</strong> Two $2$s, two $3$s and one $5$: $180 = 2^2 \cdot 3^2 \cdot 5$.<br><strong>Step 2: add the different primes.</strong> The different prime factors are $2$, $3$ and $5$, and $2 + 3 + 5 = 10$.<br><strong>Step 3: count the factors.</strong> Add $1$ to each exponent and multiply: $(2 + 1)(2 + 1)(1 + 1) = 18$ positive factors.',
         trap=r'Adding every prime at the ends of the tree: $2 + 3 + 3 + 2 + 5 = 15$. The question asks for the different prime factors, so each prime counts once.',
         micro=dict(q=r'The largest prime factor of $126$ is', accept=['7'],
                    exp=r'$126 = 2 \cdot 63 = 2 \cdot 3^2 \cdot 7$, so the largest prime factor is $7$.')),
    dict(ess=True, name='Rule 3: Greatest common factor and least common multiple',
         rule=r'GCF: shared primes, smaller exponents &nbsp;·&nbsp; LCM: every prime, larger exponents',
         say='Decide first which one the question needs. Equal groups with nothing left over call for the GCF. Events that happen together again call for the LCM.',
         prob=r'Two buses leave a station at 8:00 a.m. One bus returns to the station every $18$ minutes, and the other returns every $30$ minutes. At what time are both buses next at the station together? Separately, a florist has $18$ roses and $30$ tulips and wants to make identical bouquets that use every flower. What is the greatest number of bouquets?',
         sol=r'<strong>Given:</strong> the numbers $18$ and $30$ in both questions.<br><strong>Step 1: factor both numbers.</strong> $18 = 2 \cdot 3^2$ and $30 = 2 \cdot 3 \cdot 5$.<br><strong>Step 2: the buses line up again, so find the LCM.</strong> Use every prime with its larger exponent: $2 \cdot 3^2 \cdot 5 = 90$. The buses are together $90$ minutes after 8:00 a.m., at 9:30 a.m.<br><strong>Step 3: the bouquets are equal groups, so find the GCF.</strong> Use the shared primes with their smaller exponents: $2 \cdot 3 = 6$. The florist can make $6$ bouquets, each with $3$ roses and $5$ tulips.<br><strong>Check:</strong> $6 \cdot 90 = 540$ and $18 \cdot 30 = 540$. ✓',
         trap=r'Multiplying $18 \cdot 30 = 540$ for the buses. Both buses are at the station after $540$ minutes, but that is not the next time. They are also together after $90$ minutes.',
         micro=dict(q=r'The least common multiple of $9$ and $12$ is', accept=['36'],
                    exp=r'$9 = 3^2$ and $12 = 2^2 \cdot 3$, so the LCM is $2^2 \cdot 3^2 = 36$.')),
    dict(ess=True, name='Rule 4: Even and odd integers',
         rule='a sum is odd when it has an odd number of odd terms &nbsp;·&nbsp; a product is odd only when every factor is odd',
         say='Label each part as even or odd, then combine the labels. Testing a small number is a good check, and it can rule an expression out.',
         prob=r'If $n$ is an odd integer, which of these three expressions must be even: $n^2 + 2$, &nbsp; $3n + 5$, &nbsp; $n(n + 2)$?',
         sol=r'<strong>Given:</strong> $n$ is odd.<br><strong>Step 1: $n^2 + 2$.</strong> A power of an odd integer is odd, and odd plus even is odd. This one is odd.<br><strong>Step 2: $3n + 5$.</strong> $3n$ is odd times odd, which is odd, and odd plus odd is even. This one is even.<br><strong>Step 3: $n(n + 2)$.</strong> $n + 2$ is odd plus even, which is odd, and odd times odd is odd. This one is odd.<br><strong>Check with $n = 3$:</strong> the three values are $3^2 + 2 = 11$, &nbsp; $3(3) + 5 = 14$ &nbsp; and &nbsp; $3(3 + 2) = 15$. Only $3n + 5$ must be even. ✓',
         trap=r'Reading $n^2 + 2$ as even because it ends with “plus $2$”. Adding $2$ keeps an integer even or keeps it odd. Since $n^2$ is odd, $n^2 + 2$ is odd too.',
         micro=dict(q=r'How many of the integers $14$, $27$, $0$, $-6$ and $35$ are even?', accept=['3'],
                    exp=r'The even ones are $14$, $0$ and $-6$. Zero is even, and so is a negative multiple of $2$.')),
    dict(ess=True, name='Rule 5: Rational and irrational numbers',
         rule=r'rational: a fraction of two integers &nbsp;·&nbsp; $\sqrt{n}$ is rational only when $n$ is a perfect square',
         say='Check each number against the definition. Simplify a square root first, and ask whether a decimal ends or repeats.',
         prob=r'How many of these five numbers are rational: $\sqrt{81}$, &nbsp; $\sqrt{18}$, &nbsp; $0.\overline{6}$, &nbsp; $\dfrac{22}{7}$ &nbsp; and &nbsp; $\pi$?',
         sol=r'<strong>Given:</strong> five numbers to sort.<br><strong>Step 1: the square roots.</strong> $\sqrt{81} = 9$ is rational. The number $18$ is between the perfect squares $16$ and $25$, so $\sqrt{18} = 3\sqrt{2}$ is irrational.<br><strong>Step 2: the decimal.</strong> $0.\overline{6}$ repeats, so it is rational. It equals $\dfrac{2}{3}$.<br><strong>Step 3: the fraction and $\pi$.</strong> $\dfrac{22}{7}$ is a fraction of two integers, so it is rational. $\pi$ is irrational.<br><strong>Step 4: count.</strong> $\sqrt{81}$, $0.\overline{6}$ and $\dfrac{22}{7}$ are rational, which is $3$ numbers.',
         trap=r'Treating $\dfrac{22}{7}$ as irrational because it is often used in place of $\pi$. The fraction is about $3.1429$ and $\pi$ is about $3.1416$, so they are different numbers. $\dfrac{22}{7}$ is rational.',
         micro=dict(q=r'How many of the numbers $\sqrt{4}$, $\sqrt{8}$, $\sqrt{16}$ and $\sqrt{32}$ are rational?', accept=['2'],
                    exp=r'$\sqrt{4} = 2$ and $\sqrt{16} = 4$ are rational. The numbers $8$ and $32$ are not perfect squares, so the other two are irrational.')),
    dict(ess=True, name='Rule 6: Consecutive integers',
         rule=r'consecutive integers: $n$, $n + 1$, $n + 2$ &nbsp;·&nbsp; consecutive even or odd: $n$, $n + 2$, $n + 4$',
         say='Name the smallest integer with a letter and write the others from it. After you solve, go back to the question to see which integer it asks for.',
         prob=r'The sum of four consecutive even integers is $108$. What is the largest of the four integers?',
         sol=r'<strong>Given:</strong> four consecutive even integers with a sum of $108$. Let $n$ be the smallest.<br><strong>Step 1: write the four integers.</strong> $n$, $n + 2$, $n + 4$ and $n + 6$.<br><strong>Step 2: write the sum.</strong> $n + (n + 2) + (n + 4)$ ${} + (n + 6) = 108$, so $4n + 12 = 108$.<br><strong>Step 3: solve.</strong> $4n = 96$, so $n = 24$.<br><strong>Step 4: answer the question.</strong> The integers are $24$, $26$, $28$ and $30$, and the largest is $30$.<br><strong>Check:</strong> $24 + 26 + 28 + 30 = 108$. ✓',
         trap=r'Stopping at $n = 24$. That is the smallest of the four integers, and the question asks for the largest, $n + 6 = 30$.',
         micro=dict(q=r'The sum of three consecutive integers is $96$. The smallest of the three is', accept=['31'],
                    exp=r'$n + (n + 1) + (n + 2) = 96$ gives $3n + 3 = 96$, so $n = 31$. The integers are $31$, $32$ and $33$.')),
    dict(ess=False, name='Rule 7: Defined operations',
         rule='the definition is a set of instructions &nbsp;·&nbsp; match each number to its position',
         say='Copy the definition, then write the same line with the numbers in place of the letters. Keep the first number first.',
         prob=r'The operation $\diamond$ is defined for all real numbers $a$ and $b$ by $a \diamond b = ab - 2b$. What is $6 \diamond 4$? What is $4 \diamond 6$? For what value of $x$ is $x \diamond 5 = 35$?',
         sol=r'<strong>Given:</strong> $a \diamond b = ab - 2b$, with $a$ first and $b$ second.<br><strong>Step 1: $6 \diamond 4$.</strong> Here $a$ is $6$ and $b$ is $4$: $6 \diamond 4 = 6(4) - 2(4) = 16$.<br><strong>Step 2: $4 \diamond 6$.</strong> Now $a$ is $4$ and $b$ is $6$: $4 \diamond 6 = 4(6) - 2(6) = 12$.<br><strong>Step 3: the unknown.</strong> $x \diamond 5 = 5x - 10$. Set $5x - 10 = 35$, so $5x = 45$ and $x = 9$.',
         trap=r'Expecting $6 \diamond 4$ and $4 \diamond 6$ to be equal because $6 \cdot 4$ and $4 \cdot 6$ are. The second part of the definition, $2b$, uses only the second number, so the order matters.',
         micro=dict(q=r'If $a \triangle b = 3a - b$, then $7 \triangle 4 =$', accept=['17'],
                    exp=r'$7 \triangle 4 = 3(7) - 4 = 17$.')),
    dict(ess=False, name='Rule 8: Remainders and repeating patterns',
         rule=r'$n = d \cdot q + r$ &nbsp;·&nbsp; the remainder gives the place in the cycle',
         say='Find the length of the cycle. Divide the position by that length, and use the remainder to count into the cycle.',
         prob=r'A string of lights repeats four colors in this order: red, green, blue, yellow. The first light is red. What color is light number $150$? How many of the first $150$ lights are red?',
         sol=r'<strong>Given:</strong> a cycle of $4$ colors that starts with red, and $150$ lights.<br><strong>Step 1: divide by the length of the cycle.</strong> $150 = 4 \cdot 37 + 2$, so there are $37$ full cycles and $2$ more lights.<br><strong>Step 2: count into the cycle.</strong> A remainder of $2$ means the second color, so light number $150$ is green.<br><strong>Step 3: count the red lights.</strong> Each full cycle has one red light, which gives $37$. The $2$ extra lights are red and green, which adds one more: $37 + 1 = 38$ red lights.',
         trap=r'Dividing on a calculator, seeing $37.5$, and reading the $5$ as the remainder. The decimal $0.5$ means half of a cycle, and half of $4$ lights is $2$ lights. The remainder is $150 - 4 \cdot 37 = 2$.',
         micro=dict(q=r'The remainder when $58$ is divided by $7$ is', accept=['2'],
                    exp=r'$58 = 7 \cdot 8 + 2$, so the remainder is $2$.')),
]
LAST_STARRED_STEP_INDEX = 5

# ───────────────────────── Tab 3: Skill Practice ─────────────────────────
FLUENCY = [
    dict(sec='A. Factors, multiples and primes', items=[
        dict(q=r'The number of positive factors of $40$ is', accept=['8'],
             exp=r'The factor pairs are $1 \cdot 40$, $2 \cdot 20$, $4 \cdot 10$ and $5 \cdot 8$, which gives $8$ factors.'),
        dict(q=r'The number of multiples of $8$ from $1$ through $100$ is', accept=['12'],
             exp=r'$8 \cdot 12 = 96$ and $8 \cdot 13 = 104$, so there are $12$ multiples.'),
        dict(mc=True, q='Which of these numbers is prime?',
             opts=['$51$', '$57$', '$59$', '$63$'], correct=2,
             exp=r'$59$ is not divisible by $2$, $3$, $5$ or $7$, and $11^2 = 121$ is larger than $59$, so $59$ is prime. The others are composite: $51 = 3 \cdot 17$, $57 = 3 \cdot 19$ and $63 = 7 \cdot 9$.'),
        dict(q=r'The sum of the different prime factors of $70$ is', accept=['14'],
             exp=r'$70 = 2 \cdot 5 \cdot 7$, and $2 + 5 + 7 = 14$.'),
    ]),
    dict(sec='B. GCF and LCM', items=[
        dict(q=r'The greatest common factor of $36$ and $54$ is', accept=['18'],
             exp=r'$36 = 2^2 \cdot 3^2$ and $54 = 2 \cdot 3^3$. The shared primes with their smaller exponents give $2 \cdot 3^2 = 18$.'),
        dict(q=r'The least common multiple of $10$ and $15$ is', accept=['30'],
             exp=r'$10 = 2 \cdot 5$ and $15 = 3 \cdot 5$, so the LCM is $2 \cdot 3 \cdot 5 = 30$.'),
        dict(q=r'When $\dfrac{45}{75}$ is written in lowest terms, its denominator is', accept=['5'],
             exp=r'The GCF of $45$ and $75$ is $15$. Dividing the top and the bottom by $15$ gives $\dfrac{3}{5}$.'),
        dict(q=r'A bell rings every $8$ minutes and a light flashes every $14$ minutes. Both happen together now. The number of minutes until they next happen together is', accept=['56'],
             exp=r'$8 = 2^3$ and $14 = 2 \cdot 7$, so the LCM is $2^3 \cdot 7 = 56$.'),
    ]),
    dict(sec='C. Even and odd, rational and irrational', items=[
        dict(mc=True, q=r'If $n$ is an integer, which expression is odd for every value of $n$?',
             opts=['$2n$', '$2n + 1$', '$n + 1$', '$3n$'], correct=1,
             exp=r'$2n$ is even for every integer $n$, so $2n + 1$ is odd. The values of $n + 1$ and $3n$ can be even or odd, depending on $n$.'),
        dict(mc=True, q=r'The integer $a$ is even and the integer $b$ is odd. Which of these is odd?',
             opts=['$a + 2b$', '$ab$', '$a + b$', '$2b$'], correct=2,
             exp=r'Even plus odd is odd, so $a + b$ is odd. The other three are even: $ab$ and $2b$ each have an even factor, and $a + 2b$ is even plus even.'),
        dict(mc=True, q='Which of these numbers is irrational?',
             opts=[r'$\sqrt{121}$', r'$0.\overline{45}$', r'$\sqrt{0.25}$', r'$\sqrt{27}$'], correct=3,
             exp=r'$27$ is not a perfect square, so $\sqrt{27} = 3\sqrt{3}$ is irrational. The others are rational: $\sqrt{121} = 11$, $\sqrt{0.25} = 0.5$, and $0.\overline{45}$ is a repeating decimal.'),
        dict(q=r'$\sqrt{12} \cdot \sqrt{3} =$', accept=['6'],
             exp=r'$\sqrt{12} \cdot \sqrt{3} = \sqrt{36} = 6$. Two irrational numbers can have a rational product.'),
    ]),
    dict(sec='D. Consecutive integers', items=[
        dict(q=r'The sum of three consecutive integers is $63$. The largest of the three is', accept=['22'],
             exp=r'The middle integer is $63 \div 3 = 21$, so the integers are $20$, $21$ and $22$.'),
        dict(q=r'The sum of two consecutive odd integers is $48$. The smaller one is', accept=['23'],
             exp=r'$n + (n + 2) = 48$ gives $2n = 46$, so $n = 23$. The integers are $23$ and $25$.'),
        dict(q=r'The number of integers from $25$ through $80$, counting both ends, is', accept=['56'],
             exp=r'$80 - 25 + 1 = 56$.'),
        dict(q=r'The sum of the integers from $1$ through $30$ is', accept=['465'],
             exp=r'$\dfrac{(1 + 30) \cdot 30}{2} = 465$.'),
    ]),
    dict(sec='E. Defined operations and remainders', items=[
        dict(q=r'If $a \star b = 2a + b^2$, then $3 \star 4 =$', accept=['22'],
             exp=r'$3 \star 4 = 2(3) + 4^2 = 22$.'),
        dict(q=r'If $x \odot y = \dfrac{x + y}{x - y}$, then $7 \odot 3 =$', accept=['5/2', '2.5'],
             exp=r'$7 \odot 3 = \dfrac{7 + 3}{7 - 3} = \dfrac{10}{4} = \dfrac{5}{2}$.'),
        dict(q=r'The remainder when $100$ is divided by $9$ is', accept=['1'],
             exp=r'$100 = 9 \cdot 11 + 1$, so the remainder is $1$.'),
        dict(q=r'The units digit of $3^{10}$ is', accept=['9'],
             exp=r'The powers $3^1 = 3$, $3^2 = 9$, $3^3 = 27$ and $3^4 = 81$ end in $3$, $9$, $7$ and $1$, and then the cycle repeats. Since $10 = 4 \cdot 2 + 2$, the units digit is the second one in the cycle, $9$.'),
    ]),
]

# ───────────────────────── Tab 4: ACT-Style Practice ─────────────────────────
GAUNTLET = [
    dict(ess=True, type='mc', diff='Easy',
         stem=r'How many prime numbers are there between $20$ and $40$?',
         options=['$3$', '$4$', '$5$', '$6$'], correct=1,
         sol=r'<strong>Given:</strong> the integers from $21$ through $39$.<br><br><strong>Leave out the even numbers and the multiples of $5$:</strong> that leaves $21$, $23$, $27$, $29$, $31$, $33$, $37$ and $39$.<br><strong>Leave out the multiples of $3$:</strong> $21$, $27$, $33$ and $39$.<br><strong>Check what is left:</strong> $23$, $29$, $31$ and $37$ are not divisible by $2$, $3$ or $5$, and $7^2 = 49$ is larger than each of them. There are $4$ primes.',
         trap=r'Choice C counts one composite number as a prime, often $39 = 3 \cdot 13$ or $27 = 3 \cdot 9$. Choice D counts two of them. Choice A leaves out a prime, often $37$ or $23$.'),
    dict(ess=True, type='mc', diff='Easy',
         stem=r'What is the least common multiple of $6$, $8$ and $12$?',
         options=['$2$', '$12$', '$24$', '$576$'], correct=2,
         sol=r'<strong>Given:</strong> $6 = 2 \cdot 3$, &nbsp; $8 = 2^3$ &nbsp; and &nbsp; $12 = 2^2 \cdot 3$.<br><br><strong>Use every prime with its largest exponent:</strong> $2^3 \cdot 3 = 24$.<br><strong>Check:</strong> $24 = 6 \cdot 4$, &nbsp; $24 = 8 \cdot 3$ &nbsp; and &nbsp; $24 = 12 \cdot 2$. ✓',
         trap=r'Choice A is the greatest common factor of the three numbers. Choice B is a multiple of $6$ and of $12$, but not of $8$. Choice D is the product $6 \cdot 8 \cdot 12$, which is a common multiple but not the least one.'),
    dict(ess=True, type='mc', diff='Easy to medium',
         stem=r'If $x$ is an even integer and $y$ is an odd integer, which of the following must be an odd integer?',
         options=['$x^2 + y$', '$xy$', '$x + 2y$', '$2x + 2y$'], correct=0,
         sol=r'<strong>Given:</strong> $x$ is even and $y$ is odd.<br><br><strong>Label each part:</strong> $x^2$ is even, because a power of an even integer is even.<br><strong>Combine:</strong> even plus odd is odd, so $x^2 + y$ is odd.<br><strong>Check with $x = 2$ and $y = 3$:</strong> $2^2 + 3 = 7$. ✓',
         trap=r'Choice B is a product with an even factor, so it is even. Choice C is even plus even, because $2y$ is even even though $y$ is odd. Choice D is $2(x + y)$, a multiple of $2$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'Which of the following is a rational number?',
         options=[r'$\sqrt{2} + \sqrt{2}$', r'$\dfrac{\sqrt{2}}{2}$', r'$\sqrt{20}$', r'$\sqrt{2} \cdot \sqrt{18}$'], correct=3,
         sol=r'<strong>Given:</strong> four expressions with square roots.<br><br><strong>Multiply under one root sign:</strong> $\sqrt{2} \cdot \sqrt{18} = \sqrt{36}$.<br><strong>Simplify:</strong> $\sqrt{36} = 6$, which is an integer, so it is rational.',
         trap=r'Choice A is $2\sqrt{2}$, and choice B is half of $\sqrt{2}$. A nonzero rational number times an irrational number is irrational. Choice C is $\sqrt{20} = 2\sqrt{5}$, and $20$ is not a perfect square.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'The sum of $3$ consecutive odd integers is $111$. What is the greatest of the $3$ integers?',
         options=['$35$', '$37$', '$39$', '$41$'], correct=2,
         sol=r'<strong>Given:</strong> $3$ consecutive odd integers with a sum of $111$. Let $n$ be the smallest.<br><br><strong>Write the sum:</strong> $n + (n + 2) + (n + 4) = 111$.<br><strong>Solve:</strong> $3n + 6 = 111$, so $3n = 105$ and $n = 35$.<br><strong>Answer the question:</strong> the integers are $35$, $37$ and $39$, and the greatest is $39$.',
         trap=r'Choice A is the smallest of the three integers, and choice B is the middle one, $111 \div 3$. The question asks for the greatest. Choice D adds $6$ to the smallest integer, but the third odd integer is $n + 4$.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'A teacher has $105$ pencils and $75$ pens. She wants to make identical supply kits that use all of the pencils and all of the pens. What is the greatest number of kits she can make?',
         options=['$5$', '$15$', '$35$', '$525$'], correct=1,
         sol=r'<strong>Given:</strong> $105$ pencils and $75$ pens, split into equal groups with nothing left over. That calls for the greatest common factor.<br><br><strong>Factor both numbers:</strong> $105 = 3 \cdot 5 \cdot 7$ and $75 = 3 \cdot 5^2$.<br><strong>Use the shared primes with their smaller exponents:</strong> $3 \cdot 5 = 15$.<br><strong>Check:</strong> $15$ kits, each with $7$ pencils and $5$ pens.',
         trap=r'Choice A is a common factor of $105$ and $75$, but not the greatest one. Choice C is a factor of $105$ that does not divide $75$. Choice D is the least common multiple of the two numbers.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'How many positive integers are factors of $144$?',
         options=['$6$', '$8$', '$15$', '$16$'], correct=2,
         sol=r'<strong>Given:</strong> the number $144$.<br><br><strong>Find the prime factorization:</strong> $144 = 12 \cdot 12 = 2^4 \cdot 3^2$.<br><strong>Add $1$ to each exponent and multiply:</strong> $(4 + 1)(2 + 1) = 15$.<br><strong>Check with pairs:</strong> there are eight pairs, from $1 \cdot 144$ to $12 \cdot 12$, and the pair $12 \cdot 12$ gives only one factor: $2 \cdot 8 - 1 = 15$. ✓',
         trap=r'Choice D counts $12$ twice, once for each place in the pair $12 \cdot 12$. Choice B multiplies the exponents, $4 \cdot 2$, without adding $1$ to each. Choice A adds the exponents.'),
    dict(ess=True, type='mc', diff='Medium',
         stem=r'How many of the integers from $1$ through $200$ are multiples of both $6$ and $10$?',
         options=['$3$', '$6$', '$20$', '$33$'], correct=1,
         sol=r'<strong>Given:</strong> the integers from $1$ through $200$.<br><br><strong>Find the least common multiple:</strong> $6 = 2 \cdot 3$ and $10 = 2 \cdot 5$, so the LCM is $2 \cdot 3 \cdot 5 = 30$. A number is a multiple of both $6$ and $10$ when it is a multiple of $30$.<br><strong>Count the multiples of $30$:</strong> $30 \cdot 6 = 180$ and $30 \cdot 7 = 210$, so there are $6$.',
         trap=r'Choice A counts the multiples of $60$, the product of the two numbers. The multiples of $30$ are also multiples of both. Choice C counts the multiples of $10$ alone, and choice D counts the multiples of $6$ alone.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'The operation $\otimes$ is defined for all real numbers $a$ and $b$ by $a \otimes b = a^2 - 3b$. What is the value of $(4 \otimes 2) \otimes 5$?',
         options=['$10$', '$49$', '$70$', '$85$'], correct=3,
         sol=r'<strong>Given:</strong> $a \otimes b = a^2 - 3b$.<br><br><strong>Work inside the parentheses first:</strong> $4 \otimes 2 = 4^2 - 3(2) = 10$.<br><strong>Use that result as the first number:</strong> $10 \otimes 5 = 10^2 - 3(5) = 85$.',
         trap=r'Choice A stops after the first step. Choice B groups the other way and finds $4 \otimes (2 \otimes 5)$. Choice C uses $10$ in both positions in the second step, $10^2 - 3(10)$.'),
    dict(ess=False, type='mc', diff='Medium-hard',
         stem=r'The decimal form of $\dfrac{3}{7}$ is $0.\overline{428571}$, in which the six digits $428571$ repeat without end. What is the $50$th digit to the right of the decimal point?',
         options=['$1$', '$2$', '$4$', '$8$'], correct=1,
         sol=r'<strong>Given:</strong> a cycle of $6$ digits: $4$, $2$, $8$, $5$, $7$, $1$.<br><br><strong>Divide the position by the length of the cycle:</strong> $50 = 6 \cdot 8 + 2$.<br><strong>Count into the cycle:</strong> eight full cycles end at digit $48$, and the remainder of $2$ points to the second digit of the cycle, which is $2$.',
         trap=r'Choice C is the first digit of the cycle, which is digit $49$. Choice D is the third digit, which is digit $51$. Choice A is the last digit of the cycle. It would be correct for a position that is a multiple of $6$, such as $48$.'),
]

# ───────────────────────── Tab 5: Challenge ─────────────────────────
CHALLENGE = [
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The greatest common factor of two positive integers is $6$, and their least common multiple is $180$. One of the integers is $36$. What is the other integer?',
         options=['$30$', '$60$', '$90$', r'$1{,}080$'], correct=0,
         sol=r'<strong>Given:</strong> a GCF of $6$, an LCM of $180$, and one integer equal to $36$. Let $m$ be the other integer.<br><br><strong>Step 1: use the product check.</strong> For two positive integers, the GCF times the LCM equals the product of the integers: $6 \cdot 180 = 36m$.<br><strong>Step 2: solve.</strong> $1{,}080 = 36m$, so $m = 30$.<br><strong>Check:</strong> $30 = 2 \cdot 3 \cdot 5$ and $36 = 2^2 \cdot 3^2$. The GCF is $2 \cdot 3 = 6$ and the LCM is $2^2 \cdot 3^2 \cdot 5 = 180$. ✓',
         trap=r'When a question gives the GCF and the LCM, multiply them to get the product of the two integers. Choices B and C each have an LCM of $180$ with $36$, but the GCF is $12$ for choice B and $18$ for choice C. Choice D is the product $6 \cdot 180$ before dividing by $36$.'),
    dict(ess=True, type='mc', diff='Medium-hard',
         stem=r'The integers $m$ and $n$ have a sum, $m + n$, that is odd. Which of the following must be even?',
         options=['$m - n$', '$mn$', '$m^2 + n^2$', '$2m + n$'], correct=1,
         sol=r'<strong>Given:</strong> $m + n$ is odd.<br><br><strong>Step 1: read the given fact.</strong> A sum of two integers is odd only when one is even and the other is odd.<br><strong>Step 2: use it.</strong> One of $m$ and $n$ is even, so the product $mn$ has an even factor and is even.<br><strong>Check with $m = 2$ and $n = 5$:</strong> $2 \cdot 5 = 10$. ✓',
         trap=r'A fact about a sum can tell you about each part. Choice A has the same parity as $m + n$, so it is odd. Choice C is an even square plus an odd square, which is odd. Choice D depends on $n$: it is odd when $n$ is odd and even when $n$ is even.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'The sum of $6$ consecutive integers is $135$. What is the largest of the $6$ integers?',
         options=['$20$', '$22$', '$23$', '$25$'], correct=3,
         sol=r'<strong>Given:</strong> $6$ consecutive integers with a sum of $135$. Let $n$ be the smallest.<br><br><strong>Step 1: write the sum.</strong> The integers are $n$ through $n + 5$, and $0 + 1 + 2 + 3 + 4 + 5 = 15$, so the sum is $6n + 15$.<br><strong>Step 2: solve.</strong> $6n + 15 = 135$ gives $6n = 120$, so $n = 20$.<br><strong>Step 3: answer the question.</strong> The largest integer is $n + 5 = 25$.<br><strong>Check:</strong> $20 + 21 + 22$ ${} + 23 + 24 + 25 = 135$. ✓',
         trap=r'With an even number of consecutive integers, there is no middle integer. Here $135 \div 6 = 22.5$, which falls between the two middle integers. Choices B and C are those two integers, $22$ and $23$. Choice A is the smallest integer.'),
    dict(ess=True, type='mc', diff='Hard',
         stem=r'What is the smallest positive integer $k$ for which $\sqrt{150k}$ is an integer?',
         options=['$2$', '$3$', '$6$', '$150$'], correct=2,
         sol=r'<strong>Given:</strong> $\sqrt{150k}$ is an integer, so $150k$ is a perfect square.<br><br><strong>Step 1: factor.</strong> $150 = 2 \cdot 3 \cdot 5^2$.<br><strong>Step 2: make every exponent even.</strong> In a perfect square, every prime has an even exponent. The $5$ already does. The $2$ and the $3$ each need one more factor, so $k = 2 \cdot 3 = 6$.<br><strong>Check:</strong> $150 \cdot 6 = 900$ and $\sqrt{900} = 30$. ✓',
         trap=r'A square root of an integer is rational only when every prime under the root sign has an even exponent. Choice A fixes the exponent of $2$ but not of $3$, and choice B does the reverse. Choice D gives a perfect square, $150^2$, but it is not the smallest value that works.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'The operation $\nabla$ is defined for all real numbers $a$ and $b$ by $a \nabla b = a^2 - ab$. If $x \nabla 2 = 15$ and $x$ is positive, what is the value of $x$?',
         options=['$3$', '$5$', '$7.5$', '$17$'], correct=1,
         sol=r'<strong>Given:</strong> $a \nabla b = a^2 - ab$, with $x$ in the first position and $2$ in the second.<br><br><strong>Step 1: write out the definition.</strong> $x \nabla 2 = x^2 - 2x$.<br><strong>Step 2: set it equal to $15$.</strong> $x^2 - 2x = 15$, so $x^2 - 2x - 15 = 0$.<br><strong>Step 3: factor.</strong> $(x - 5)(x + 3) = 0$, so $x = 5$ or $x = -3$.<br><strong>Step 4: use the condition.</strong> $x$ is positive, so $x = 5$.<br><strong>Check:</strong> $5^2 - 2(5) = 15$. ✓',
         trap=r'A defined operation can lead to an equation of any kind, and here it is a quadratic. Choice A switches the signs in the factors. Choice C drops the $x^2$ term and solves $2x = 15$. Choice D reads the symbol as subtraction and solves $x - 2 = 15$.'),
    dict(ess=False, type='mc', diff='Hard',
         stem=r'What is the smallest positive integer that leaves a remainder of $2$ when it is divided by $5$ and a remainder of $3$ when it is divided by $7$?',
         options=['$12$', '$17$', '$23$', '$37$'], correct=1,
         sol=r'<strong>Given:</strong> a remainder of $2$ on division by $5$, and a remainder of $3$ on division by $7$.<br><br><strong>Step 1: list the numbers that fit the second condition.</strong> They are $3$ more than a multiple of $7$: $3$, $10$, $17$, $24$ and so on.<br><strong>Step 2: test each one against the first condition.</strong> $3$ leaves a remainder of $3$ and $10$ leaves a remainder of $0$. Then $17 = 5 \cdot 3 + 2$, which fits.<br><strong>Check:</strong> $17 = 7 \cdot 2 + 3$. ✓',
         trap=r'With two remainder conditions, list the numbers for one condition and test them against the other. Choice A fits the first condition only, since $12 = 7 \cdot 1 + 5$. Choice C switches the two remainders. Choice D leaves a remainder of $2$ on both divisions.'),
]

# ───────────────────────── Tab 6: Exit ticket ─────────────────────────
EXIT = [
    dict(q=r'What is the least common multiple of $12$ and $16$?',
         opts=['$4$', '$48$', '$96$', '$192$'], correct=1,
         exp=r'$12 = 2^2 \cdot 3$ and $16 = 2^4$, so the LCM is $2^4 \cdot 3 = 48$. The value $4$ is the greatest common factor, and $192$ is the product of the two numbers.'),
    dict(q=r'If $n$ is an odd integer, which of the following must be even?',
         opts=['$n + 2$', '$n^2$', '$3n$', '$5n + 1$'], correct=3,
         exp=r'$5n$ is odd times odd, which is odd, and an odd integer plus $1$ is even. The other three are odd whenever $n$ is odd.'),
    dict(q=r'The operation $\bullet$ is defined by $a \bullet b = 3a - 2b$. What is the value of $5 \bullet (-4)$?',
         opts=['$7$', '$12$', '$23$', '$31$'], correct=2,
         exp=r'$5 \bullet (-4) = 3(5) - 2(-4) = 23$. Subtracting a negative number adds: $15 + 8$. The value $7$ comes from $15 - 8$, which drops the negative sign.'),
]

# ───────────────────────── Figures ─────────────────────────
def R3(v):
    return round(v, 3)


def is_prime(v):
    return v > 1 and all(v % d for d in range(2, int(v ** 0.5) + 1))


def tree_value(t):
    return t if isinstance(t, int) else t[0]


def tree_leaves(t):
    """The primes at the ends of a factor tree, from left to right."""
    return [t] if isinstance(t, int) else [p for part in t[1:] for p in tree_leaves(part)]


def factor_tree(spec):
    """A factor tree drawn from its splits. The primes at the ends of the branches are spaced evenly from left to right and circled;
    each number that is split sits above the middle of its two parts, one row up."""
    DX, DY, RAD = 1.3, 1.25, 0.36
    nodes, segs = [], []
    leaf_x = [0]

    def depth(t):
        return 0 if isinstance(t, int) else 1 + max(depth(p) for p in t[1:])

    def place(t, level):
        if isinstance(t, int):
            x = leaf_x[0] * DX
            leaf_x[0] += 1
            nodes.append((t, x, -level * DY, True))
            return x
        xs = [place(p, level + 1) for p in t[1:]]
        x = sum(xs) / len(xs)
        nodes.append((t[0], x, -level * DY, False))
        for cx in xs:
            dx, dy = cx - x, -DY
            L = math.hypot(dx, dy)
            segs.append(dict(a=[R3(x + dx / L * 0.47), R3(-level * DY + dy / L * 0.47)],
                             b=[R3(cx - dx / L * 0.44), R3(-(level + 1) * DY - dy / L * 0.44)], cls='thin'))
        return x

    place(spec, 0)
    width, height = (leaf_x[0] - 1) * DX, depth(spec) * DY
    return dict(box=[-0.5, -height - 0.5, width + 0.5, 0.5], w=int(round(40 * (width + 1) + 44)), h=int(round(40 * (height + 1) + 44)),
                segs=segs, circles=[dict(c=[R3(x), R3(y)], r=RAD) for v, x, y, leaf in nodes if leaf],
                texts=[dict(at=[R3(x), R3(y)], t=str(v), cls='g') for v, x, y, leaf in nodes])


def tree_alt(spec):
    def lines(t):
        if isinstance(t, int):
            return []
        return ['%d splits into %s' % (t[0], ' and '.join(str(tree_value(p)) for p in t[1:]))] + [s for p in t[1:] for s in lines(p)]
    return 'a factor tree: ' + '; '.join(lines(spec)) + '; the branches end in the circled primes ' + ', '.join(str(p) for p in tree_leaves(spec))


FIGS = {}

# --- Rule 2: the factor tree of 84
FIGS['r_tree'] = factor_tree(TREE_84)
FIGS['r_tree']['alt'] = tree_alt(TREE_84)

# --- Step 2: the factor tree of 180
FIGS['s2'] = factor_tree(TREE_180)
FIGS['s2']['alt'] = tree_alt(TREE_180)

# --- Rule 5: the kinds of real numbers. Each region is a rectangle (left, bottom, right, top) with its name and a few members;
# a member is written here with the region it belongs in, and the checker confirms that it is drawn inside that region and no smaller one.
SETS = dict(
    real=dict(name='Real numbers', rect=(0.1, 0.1, 9.9, 5.9), label=(5.0, 5.45), members=[]),
    rational=dict(name='Rational', rect=(0.4, 0.4, 6.6, 5.0), label=(1.5, 4.4), members=[('3/8', (3.2, 4.4)), ('0.75', (4.5, 4.4)), ('−5/2', (5.8, 2.9)), ('1/3', (5.8, 1.6))]),
    integers=dict(name='Integers', rect=(0.7, 0.7, 5.0, 3.8), label=(1.7, 3.2), members=[('−4', (3.3, 3.2)), ('−19', (4.2, 3.2))]),
    whole=dict(name='Whole numbers', rect=(0.95, 0.95, 4.75, 2.6), label=(2.85, 2.15), members=[('0', (1.9, 1.45)), ('7', (2.85, 1.45)), ('25', (3.8, 1.45))]),
    irrational=dict(name='Irrational', rect=(6.9, 0.4, 9.6, 5.0), label=(8.25, 4.4), members=[('√2', (8.25, 3.3)), ('π', (8.25, 2.4)), ('−√5', (8.25, 1.5))]),
)


def _rect(r):
    return [[r[0], r[1]], [r[2], r[1]], [r[2], r[3]], [r[0], r[3]]]


FIGS['r_sets'] = dict(box=[0, 0, 10, 6], w=340, h=222,
    alt=('a diagram of the real numbers as a large box with two boxes inside it: the rational numbers, which hold the integers, which hold the whole numbers; '
         'and, separate from them, the irrational numbers. Examples: 0, 7 and 25 are whole numbers; -4 and -19 are integers; 3/8, 0.75, -5/2 and 1/3 are rational; '
         'the square root of 2, pi and the opposite of the square root of 5 are irrational'),
    polys=[dict(pts=_rect(SETS[k]['rect']), cls='tile') for k in ('real', 'rational', 'integers', 'whole', 'irrational')],
    texts=[dict(at=list(SETS[k]['label']), t=SETS[k]['name'], cls='note') for k in ('real', 'rational', 'integers', 'whole', 'irrational')]
          + [dict(at=list(at), t=t, cls='g') for k in ('rational', 'integers', 'whole', 'irrational') for t, at in SETS[k]['members']])


# extra cases for the browser test of the typed-answer grader
TEST = dict(grader=[
    ('5/2', ['5/2', '2.5'], True), ('2.5', ['5/2', '2.5'], True), ('10/4', ['5/2', '2.5'], True), ('2.50', ['5/2', '2.5'], True),
    ('2/5', ['5/2', '2.5'], False), ('2', ['5/2', '2.5'], False), ('25', ['5/2', '2.5'], False), ('0.4', ['5/2', '2.5'], False),
    ('465', ['465'], True), ('465.0', ['465'], True), ('456', ['465'], False), ('466', ['465'], False),
    ('22', ['22'], True), ('+22', ['22'], True), ('-22', ['22'], False), ('21', ['22'], False),
], not_accepted=[('f0_0', '4'), ('f1_0', '108'), ('f3_2', '55'), ('f4_1', '0.4'), ('f4_3', '3')])


# ───────────────────────── Page text around the content ─────────────────────────
PAGE = dict(
    heading='Rules for number properties',
    chip='NUMBER PROPERTIES',
    main_idea=(r'<p>The main idea behind these rules is simple: <strong>every integer greater than $1$ is a product of prime numbers, and that product answers most questions about the integer.</strong> '
               r'The prime factorization $60 = 2^2 \cdot 3 \cdot 5$ shows the factors of $60$ and the numbers that $60$ divides. '
               r'It shows what $60$ shares with another number, and it shows that $60$ is even and that its square root is not an integer. '
               r'The last three rules look at integers in a different way, by their position: in a row of consecutive integers, in a definition, or in a repeating cycle. '
               r'Each question asks you to decide which of these views fits.</p>'),
    note3='There is no time limit here. Most answers are whole numbers. Four questions are multiple choice, because their answers are expressions or kinds of numbers.',
    ask='Before you compute, note what the question asks for: a factor or a multiple, the greatest or the least, the smallest integer or the largest. '
        'Then decide whether to list, to factor or to test small numbers.',
    calc='These questions can be worked by hand, and the calculator can help you check a product, a quotient or a square root.',
    second_ideas='a missing number found from a GCF and an LCM, a fact about a sum, an even number of consecutive integers, a perfect square built from prime factors, '
                 'a definition that leads to a quadratic, two remainder conditions at once',
    shape='When a question asks about factors or multiples of a number, I ______ first.',
    next_time='a question about factors, primes or kinds of numbers shows up',
    links=[
        'For more practice with consecutive integers in equations, see ' + link('test-prep/sat/SAT-Math-12-Radical-and-Rational-Equations.html', 'SAT Math: Radical and Rational Equations'),
        'For exponents and square roots, see ' + link('test-prep/act/ACT-Math-Exponents-Radicals-and-Logarithms.html', 'ACT Math: Exponents, Radicals and Logarithms')
        + '. For complex numbers, see ' + link('test-prep/act/ACT-Math-Complex-Numbers-Matrices-and-Vectors.html', 'ACT Math: Complex Numbers, Matrices and Vectors')
        + '. For counting and probability, see ' + link('test-prep/act/ACT-Math-Probability-and-Counting.html', 'ACT Math: Probability and Counting'),
    ],
    # keeps two stacked fractions on neighbouring lines from touching (a margin below a formula would lift it off the line of text)
    page_css='\nmjx-container[jax="SVG"] > svg { margin-top: 4px; }',
    report_css='mjx-container[jax="SVG"] > svg{margin-top:4px}',
    gone=('Similar Figures', 'Ratios, Rates', 'Official extra reps'),
)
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


def count_words(n, one, many):
    return '%s %s' % ({1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six'}[n], one if n == 1 else many)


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

    # sheet-specific changes to the shell's scripts and styles (figure renderers, phone layout)
    for old, new in PAGE.get('swaps', []):
        swap(old, new)

    # the tutor report has no style for the axes of a coordinate figure or for the second line color,
    # and it sets a small table beside the text of its question where the page sets it on its own line
    swap('.fig .circ{fill:none;stroke:#21442B;stroke-width:2}',
         '.fig .circ{fill:none;stroke:#21442B;stroke-width:2}.fig .ax{stroke:#2D2D2D;stroke-width:1.4}.fig .ln2{stroke:#BC6C26;stroke-width:2;fill:none}'
         'body table.vtab{display:table;margin:8px 0}' + PAGE.get('report_css', ''))

    # Skill Practice items can carry a figure: it sits between the question and the answer row, and goes into the tutor report
    swap("""html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>';""",
         """html += '<div class="drill"><div class="drill-q">' + n + '. &nbsp;' + it.q + '</div>' + (it.fig ? fig(it.fig) : '');""")
    swap(": it.accept[0], q: it.q }); }", ": it.accept[0], q: it.q + (it.fig ? fig(it.fig) : '') }); }")

    # tutor report: a multiple-choice answer is the sheet's own option text, so it is printed as it is, the way the report
    # already prints the correct answer; only an answer the student typed is escaped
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

    # on a phone, tighter cells let a table with several columns fit the screen
    swap('.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }',
         '.tbl-wrap { overflow-x: auto; margin: 6px 0 14px; }\n@media (max-width: 480px) { .tbl-wrap table.cases th { padding: 8px 5px; letter-spacing: 0.2px; font-size: 10.5px; } '
         '.tbl-wrap table.cases td { padding: 9px 5px; font-size: 14px; } table.vtab { font-size: 16px; } table.vtab th, table.vtab td { padding: 4px 6px; } }' + PAGE.get('page_css', ''))

    # tab 1
    sub(r'<div class="ref-page">\n.*?\n</div>\n    </div>\n\n    <!-- ============ TAB 2',
        '<div class="ref-page">\n' + RULES + '</div>\n    </div>\n\n    <!-- ============ TAB 2')
    swap('<h2>Triangle rules</h2>', '<h2>%s</h2>' % PAGE['heading'])
    swap('>1. Triangle Rules</button>', '>1. The Rules</button>')

    # titles, header, footer, storage key
    swap('SAT Math: Triangles', TITLE, 2)
    swap('CONCEPT + DRILLS &bull; TRIANGLES', 'CONCEPT + DRILLS &bull; ' + PAGE['chip'])
    swap('SAT MATH SERIES', 'ACT MATH')
    swap('&bull; SAT Math Series: Triangles', '&bull; ' + TITLE)
    swap('sat-triangles-sheet:rule', KEY, 5)
    swap('4. SAT-Style Practice</button>', '4. ACT-Style Practice</button>')

    # tab 2 intro and stepper hint
    sub(r'<p>The main idea behind these rules is simple:.*?</p>', nw(PAGE['main_idea']))
    n_extra = len(STEPS) - 1 - LAST_STARRED_STEP_INDEX
    assert all(s['ess'] for s in STEPS[:LAST_STARRED_STEP_INDEX + 1]) and not any(s['ess'] for s in STEPS[LAST_STARRED_STEP_INDEX + 1:])
    swap("(i === 5 ? 'That was the last starred step. The next three cover rules that come up less often.' : '')",
         "(i === %d ? 'That was the last starred step. The next %s cover rules that come up less often.' : '')"
         % (LAST_STARRED_STEP_INDEX, {1: 'one', 2: 'two', 3: 'three', 4: 'four'}[n_extra]) if n_extra != 1 else
         "(i === %d ? 'That was the last starred step. The next one covers a rule that comes up less often.' : '')" % LAST_STARRED_STEP_INDEX)
    swap('Step 1 of 9', 'Step 1 of %d' % len(STEPS))

    # tab 3 note
    swap('There is no time limit here. Sketch a quick figure when a question does not give one. Enter angle measures as numbers, without the degree symbol.',
         PAGE['note3'])

    # tab 4
    swap('<h2>SAT-Style Practice: Choose Your Approach</h2>', '<h2>ACT-Style Practice: Choose Your Approach</h2>')
    n_figs = sum(1 for q in GAUNTLET if q.get('fig'))
    n_tabs = sum(1 for q in GAUNTLET if '<table' in q['stem'])
    parts = ([count_words(n_figs, 'includes a figure', 'include a figure')] if n_figs else []) + ([count_words(n_tabs, 'includes a table', 'include a table')] if n_tabs else [])
    assert len(GAUNTLET) == 10 and len(CHALLENGE) == 6
    sub(r'<p>Ten SAT-style questions in the two digital-test formats:.*?</p>',
        nw('<p>Ten ACT-style questions, each with four answer choices. They move from easier questions to medium-hard at the end'
           + (', and ' + ' and '.join(parts) if parts else '') + '. A <strong>&#9733; starred rule</strong> chip means the question uses one of the starred rules from tab 1. '
           + PAGE['ask'] + ' '
           'A calculator is permitted on the ACT Math test, so the Desmos button is available here. ' + PAGE['calc'] + ' '
           'Once you feel comfortable, turn on the timer and aim for a steady pace of about one minute per question.</p>'))
    swap("var dirs = { mc: 'Select one answer choice.'", "var dirs = { mc: 'Choose the best answer.'")
    swap('/* ================= Gauntlet (digital SAT formats) ================= */', '/* ================= Practice set (ACT format: all multiple choice) ================= */')
    swap('/* SAT-style tolerance: a decimal truncated or rounded to 3 places counts */', '/* tolerance: a decimal truncated or rounded to 3 places counts */')

    # tab 5
    sub(r'<p>These eight questions build on the practice set,.*?</p>',
        nw('<p>These six questions build on the practice set, with medium-hard to hard examples similar to ones you may encounter in the later part of the ACT Math test. '
           'Each is a rule you already have, paired with a second idea (' + PAGE['second_ideas'] + '). Work each one, then check it right away. '
           'Focus on understanding why each approach works, even when your first attempt needs adjusting. Questions marked <strong>&#9733; starred rule</strong> use the essential rules; '
           'the ones marked <em>extra</em> lean on the unstarred rules or on a note.</p>'))

    # tab 6
    sub(r'\(Shape: “When a right triangle has.*?”\)', '(Shape: “%s”)' % PAGE['shape'])
    swap('the next time a triangle shows up', 'the next time ' + PAGE['next_time'])
    sub(r'<h3 [^>]*>Official extra reps</h3>.*?</div>\n    </div>\n</div>\n\n<div class="footer">',
        '<h3 style="font-family:\'Switzer\',\'Space Grotesk\',sans-serif; color:var(--brown-dark); margin-bottom:6px;">Where to practice next</h3>\n'
        '            <p style="font-size:14px;"><strong>Start with official ACT practice.</strong> ACT publishes free practice tests and sample questions. '
        'This sheet builds the strategies; an official practice test is where you meet the real questions. '
        '<a href="https://www.act.org/content/act/en/products-and-services/the-act/test-preparation.html" ' + LINK + '>Open ACT test prep &#8594;</a></p>\n'
        + ''.join('            <p style="font-size:14px; margin-top:10px;">%s</p>\n' % p for p in PAGE['links'])
        + '        </div>\n    </div>\n</div>\n\n<div class="footer">')

    # nothing from the triangles sheet should survive
    body = re.sub(r'data:image[^"]*', '', html)
    for word in ('Triangle rules', 'Bluebook', 'College Board', 'Khan', 'transversal', 'triangle inequality', 'SAT-style', 'SAT-Style',
                 'SAT Math Series', 'digital-test', 'degree symbol') + tuple(PAGE.get('gone', ('Similar Figures', 'Ratios, Rates'))):
        if word in PAGE.get('allowed', ()):          # a sheet about triangles uses some of the shell's own words
            continue
        assert word not in body, 'shell text survived: ' + word
    assert chr(8212) not in body, 'em dash in output'
    return html


if __name__ == '__main__':
    shell_path, out_path = sys.argv[1], sys.argv[2]
    out = build(open(shell_path, encoding='utf-8').read())
    open(out_path, 'w', encoding='utf-8').write(out)
    print('wrote', out_path, len(out), 'bytes;', len(STEPS), 'steps,', sum(len(s['items']) for s in FLUENCY), 'skill practice,',
          len(GAUNTLET), 'practice,', len(CHALLENGE), 'challenge,', len(EXIT), 'exit,', len(FIGS), 'figures')
